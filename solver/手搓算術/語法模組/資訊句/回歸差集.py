# -*- coding: utf-8 -*-
import argparse
import ast
import hashlib
import json
import os
import pickle
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
等級 = ('嚴', '中', '收斂', '寬')

def _require(ok, message):
    if not ok:
        raise ValueError(message)

def _hash(data):
    return hashlib.sha256(data).hexdigest()

def _fingerprint(data):
    return _hash(json.dumps(data, ensure_ascii=False, sort_keys=True).encode())

def _receipt(path):
    return Path(str(path) + '.開關.json')

def _switch_snapshot(brain, source, requested):
    nodes = list(ast.walk(ast.parse(source)))
    literals = {node.value for node in nodes if isinstance(node, ast.Constant) and isinstance(node.value, str)}
    direct = {node.args[0].value for node in nodes if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and (node.func.attr == 'get') and isinstance(node.func.value, ast.Name) and (node.func.value.id == '_RULE_FORCE') and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)}
    registry = brain._rules() if hasattr(brain, '_rules') else {}
    _require(not requested or hasattr(brain, '_RULE_FORCE'), '指定版本沒有開關介面')
    effective = {}
    for rule, want in requested.items():
        entry = registry.get(rule, {})
        dynamic = entry.get('類型') == '知識' and (entry.get('內容') or {}).get('種類') == '選義'
        _require(rule in direct or (entry and (rule in literals or (dynamic and hasattr(brain, '_rule_pick')))), f'指定版本沒有開關：{rule}')
        _require(not want or not str(entry.get('狀態', '')).startswith('撤'), f'已撤回的規則不能開啟：{rule}')
        _require(brain._RULE_FORCE.get(rule) == want, f'要求的開關未保留：{rule}')
        value = brain._RULE_FORCE[rule] if rule in direct else brain.rule_on(rule)
        _require(bool(value) == want, f'規則依賴未生效：{rule}')
        effective[rule] = bool(value)
    return {'實際': effective, 'force': dict(getattr(brain, '_RULE_FORCE', {})), '程式腦SHA256': _hash(source.encode()), '登記表SHA256': _fingerprint(registry)}

def _input_snapshot(scan):
    import 探索模式_全量 as F
    import 範圍守門 as scope
    questions = dict(scope.過濾(F.all_problems()))
    v5, v7 = (json.loads(p.read_text(encoding='utf-8'))['題'] for p in (scan.W.V5F, scan.W.V7F))
    ids5 = {row['id'] for row in v5} - set(scan.R.V5_EXAMPLE_IDS)
    ids7 = {row['id'] for row in v7}
    ds = [(pack, i, pid, text) for pack, i, pid, text in scan.G.ds_packs() if text.strip() and pid in questions]
    expected = {pid: _hash(questions[pid].encode()) for pid in sorted((ids5 | ids7 | {row[2] for row in ds}) & questions.keys())}
    _require(expected, '沒有可驗收的開發題')
    files = (scan.W.V5F, scan.W.V7F, scan.R.CACHE, scan.R.REPAIR_CACHE)
    signature = _fingerprint(([_hash(p.read_bytes()) if p.is_file() else None for p in files], ds, scan.G.ds_deformula()))
    return {'題面': expected, '來源SHA256': signature}

def _worker(out, requested, rev):
    import 缺一塊全掃 as S
    original = S.setup
    G = S.G
    source = G.load_brain(rev)
    brain = G.B
    failures = []
    calls = 0

    def check_active():
        _require(S.B is G.B is brain and S.R.程式腦 is brain, '掃描用的程式腦被換掉')

    def protect(fn):

        def guarded(*args, **kwargs):
            nonlocal calls
            try:
                check_active()
                _require(dict(getattr(brain, '_RULE_FORCE', {})) == before['force'], '掃描中開關被重設')
            except ValueError as exc:
                if not failures:
                    failures.append(str(exc))
                raise
            calls += 1
            return fn(*args, **kwargs)
        return guarded

    def setup(online=False):
        nonlocal before, inputs
        _require(not online, '差集只使用存檔讀題')
        loader = G.load_brain
        G.load_brain = lambda rev='HEAD': None
        try:
            original(False)
        finally:
            G.load_brain = loader
        check_active()
        if requested:
            _require(hasattr(brain, '_RULE_FORCE'), '指定版本沒有開關介面')
            brain._RULE_FORCE.update(requested)
        before = _switch_snapshot(brain, source, requested)
        inputs = _input_snapshot(S)
        brain.solve = protect(brain.solve)
        if hasattr(brain, 'solve_trace'):
            brain.solve_trace = protect(brain.solve_trace)
    before = inputs = None
    S.setup = setup
    S.PKL, S.GAPS = (out, Path(str(out) + '.gaps.json'))
    S.cmd_scan(object())
    _require(calls and (not failures), f'掃描開關未驗證：{failures}')
    check_active()
    _require(before == _switch_snapshot(brain, source, requested), '掃描前後開關或登記表改變')
    _require(inputs == _input_snapshot(S), '掃描前後讀題來源改變')
    raw = out.read_bytes()
    rows = pickle.loads(raw)
    _require(inputs['題面'] == {pid: _hash(row['q'].encode()) for pid, row in rows.items()}, '掃描題號或題面有缺漏')
    evidence = {'版本': rev, '開關': before, '輸入': inputs, '結果SHA256': _hash(raw), '求解呼叫': calls}
    _receipt(out).write_text(json.dumps(evidence, ensure_ascii=False), encoding='utf-8')

def _scan(out_pkl, switches, rev):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONIOENCODING='utf-8')
    r = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(Path(__file__).resolve()), '--掃描工', str(out_pkl), json.dumps(switches), rev], cwd=HERE, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        raise SystemExit(f'掃失敗（{switches}）：{r.stderr[-1600:]}')

def _judge(S, gold, x, pid):
    if x['status'] != 'ok':
        return '拒'
    return S.judge(x['value'], gold[pid])

def _read_scan(path):
    raw = Path(path).read_bytes()
    proof_path = _receipt(path)
    proof = json.loads(proof_path.read_text(encoding='utf-8')) if proof_path.exists() else None
    if proof and '輸入' in proof:
        _require(proof.get('求解呼叫', 0) > 0 and proof['結果SHA256'] == _hash(raw), '掃描收據與檔案不符')
    else:
        proof = None
    rows = pickle.loads(raw)
    if proof:
        _require(proof['輸入']['題面'] == {pid: _hash(row['q'].encode()) for pid, row in rows.items()}, '掃描題面與收據不符')
    return (rows, proof)

def _validate_pair(old_proof, new_proof, switches):
    _require(not switches or (old_proof and new_proof), '開關差集需要前、後兩份有效掃描收據')
    if not old_proof or not new_proof:
        return
    _require(old_proof['輸入'] == new_proof['輸入'], '前後題面、題號或讀題來源不同')
    old, new = (p['開關'] for p in (old_proof, new_proof))
    _require(old['實際'] == dict.fromkeys(switches, False) and new['實際'] == dict.fromkeys(switches, True), '前後開關未分別驗證為關、開')
    baseline_force = lambda state: {k: v for k, v in state['force'].items() if k not in switches}
    _require(baseline_force(old) == baseline_force(new), '前後另有開關被改動')
    _require(old['登記表SHA256'] == new['登記表SHA256'], '掃描前後用到不同知識規則登記表')
    if old_proof['版本'] == new_proof['版本']:
        _require(old['程式腦SHA256'] == new['程式腦SHA256'], '同版本前後程式腦指紋不同')

def compare(old_pkl, new_pkl, switches=()):
    sys.path.insert(0, str(HERE))
    import 缺一塊全掃 as S
    import 範圍守門
    old, old_proof = _read_scan(old_pkl)
    new, new_proof = _read_scan(new_pkl)
    _validate_pair(old_proof, new_proof, switches)

    def scoped(rows):
        _require(all((pid.startswith('train-') and pid[6:].isdigit() and isinstance(row.get('q'), str) for pid, row in rows.items())), '只接受附原題面的 train 存檔')
        return {pid: row for pid, row in rows.items() if 範圍守門.可用(pid, row['q'])}
    eligible_old, eligible_new = (scoped(old), scoped(new))
    removed = set(old) - set(eligible_old) | set(new) - set(eligible_new)
    if removed:
        _require(set(old) == set(eligible_old) or not old_proof, '前掃描範圍含保留題')
        _require(set(new) == set(eligible_new) or not new_proof, '後掃描範圍含保留題')
        print(f'範圍守門：剔除 {len(removed)} 題保留／固定驗收題')
    old, new = (eligible_old, eligible_new)
    _require(new and set(old) == set(new), f'前後題號不齊：前獨有 {len(set(old) - set(new))}、後獨有 {len(set(new) - set(old))}')
    _require(all((old[pid]['q'] == row['q'] for pid, row in new.items())), '前後同題號的原文不同')
    S.setup()
    gold = S.X.load_gold()
    _require(set(new) <= set(gold), f'驗收題缺標答：{len(set(new) - set(gold))} 題')
    res = {}
    for lv in 等級:
        c, rows = (Counter(), [])
        for pid in new:
            jo, jn = (_judge(S, gold, old[pid]['基準'][lv], pid), _judge(S, gold, new[pid]['基準'][lv], pid))
            if jo == jn and (jo != '錯' or old[pid]['基準'][lv].get('value') == new[pid]['基準'][lv].get('value')):
                continue
            k = {('拒', '對'): '救', ('拒', '錯'): '新錯', ('對', '錯'): '退步:對→錯', ('對', '拒'): '退步:對→拒', ('錯', '對'): '錯→對', ('錯', '拒'): '擋下舊錯'}.get((jo, jn), f'{jo}→{jn}')
            c[k] += 1
            rows.append({'題': pid, '變化': k, '前': old[pid]['基準'][lv].get('value'), '後': new[pid]['基準'][lv].get('value'), '標答': gold[pid]})
        rows.sort(key=lambda r: (not r['變化'].startswith('退步'), r['變化'], r['題']))
        res[lv] = {'計數': dict(c), '題': rows}
    return res

def 摘要(res, lv='收斂'):
    c = res[lv]['計數']
    wrong = c.get('退步:對→錯', 0)
    refused = c.get('退步:對→拒', 0)
    good = c.get('救', 0) + c.get('錯→對', 0)
    return f"[{lv}] 救 {good}、新錯 {c.get('新錯', 0)}、舊正答變錯 {wrong}、舊正答變拒 {refused}；擋下舊錯 {c.get('擋下舊錯', 0)}，淨正答 {good - wrong - refused:+d}"

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--開關', action='append', default=[])
    ap.add_argument('--基準')
    ap.add_argument('--全列', action='store_true')
    ap.add_argument('--版本', default='工作區', help='程式腦版本：工作區（預設，含未提交的改動）／HEAD／commit')
    ap.add_argument('--前版本', help='跟 --版本 比的另一個版本（例 HEAD）；不給就用同版本、只切 --開關')
    ap.add_argument('--掃描工', nargs=3, help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.掃描工:
        out, switches, rev = a.掃描工
        _worker(Path(out), json.loads(switches), rev)
        return
    tmp = Path(tempfile.mkdtemp(prefix='回歸差集_'))
    if a.基準:
        old_p = Path(a.基準)
        if a.開關:
            _, proof = _read_scan(old_p)
            _require(proof and proof['開關']['實際'] == dict.fromkeys(a.開關, False), '指定基準缺少已驗證的關閉側收據')
    elif a.開關 or a.前版本:
        old_p = tmp / 'off.pkl'
        _scan(old_p, dict.fromkeys(a.開關, False), a.前版本 or a.版本)
    else:
        raise SystemExit('要給 --開關 <規則id>、--前版本 <rev> 或 --基準 <舊 掃.pkl>')
    new_p = tmp / 'on.pkl'
    _scan(new_p, dict.fromkeys(a.開關, True), a.版本)
    res = compare(old_p, new_p, a.開關)
    receipt_paths = {side: str(_receipt(path)) for side, path in (('前', old_p), ('後', new_p)) if _receipt(path).is_file()}
    result = {'開關': a.開關, '基準': a.基準, '掃描收據': receipt_paths, '結果': res}
    (HERE / '回歸差集_最近.json').write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding='utf-8')
    for lv in ('嚴', '收斂'):
        print(摘要(res, lv))
    rows = res['收斂']['題']
    alerts = {'退步:對→錯', '退步:對→拒', '新錯', '錯→錯'}
    show = rows if a.全列 else [r for r in rows if r['變化'] in alerts]
    for r in show:
        print(f"  {r['題']}  {r['變化']}  {r['前']} → {r['後']}（標答 {r['標答']}）")
if __name__ == '__main__':
    try:
        main()
    except ValueError as exc:
        raise SystemExit(str(exc)) from None
