# -*- coding: utf-8 -*-
from __future__ import annotations
from collections import Counter, defaultdict
from fractions import Fraction
import json
from pathlib import Path
import sys
import time
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 缺口推薦v2 as G
import 錯答守門重放 as W
OUT = HERE / '放寬放行_重放_20261126.json'
OUT_註記 = HERE / '放寬放行_重放_註記_20261126.json'
OUT_句註記 = HERE / '放寬放行_重放_句註記_20261126.json'
MODE = ['拒']
等級 = ('嚴', '中', '寬')

def _cost(r):
    return float(((r or {}).get('rec') or {}).get('cost') or 0.0)

def replay_single(R, X, V7G, ids, qs, prompt):
    R.use_prompt(prompt)
    R.ABLATE = True
    orig = R.read_once_ext

    def read_once_ext(pid, variant, sents, *a, **k):
        r = orig(pid, variant, sents, *a, **k)
        if r['status'] == 'ok':
            g = X.語意守門(sents, r['objs']) + V7G.守門(sents, r.get('lines') or [])
            if g:
                r = dict(r, status='refused', value=None, 拒答原因=g[0])
        return r
    R.read_once_ext = read_once_ext
    out = {}
    try:
        for k, pid in enumerate(ids, 1):
            r = R.read_problem(pid, qs[pid], early_stop=False, 放行='嚴', 未用資訊=MODE[0])
            out[pid] = {v: {'variant': v, 'status': r[v]['status'], 'value': r[v].get('value'), 'prefix': r[v].get('prefix'), '拒答原因': r[v].get('拒答原因'), 'lines': r[v].get('lines') or [], 'cost': _cost(r[v])} for v in 'AB'}
            if k % 500 == 0:
                print(f'{prompt} {k}/{len(ids)}', flush=True)
    finally:
        R.read_once_ext = orig
    return out

def replay_mixed(R):
    import 混合入口 as H
    import 混合入口_守門 as MG
    import 補缺口
    import 探索模式 as X
    codex = json.loads(MG.CODEX_SHADOW.read_text(encoding='utf-8'))
    ids = [r['id'] for r in codex['rows']]
    stored = json.loads(MG.STORED.read_text(encoding='utf-8'))['題']
    probs = {json.loads(x)['id']: json.loads(x)['question'] for x in X.UNSOLVED.read_text(encoding='utf-8').split('\n') if x.strip()}
    sysmap = {}
    for v in 'AB':
        sysmap[R.PROMPTS_V5[v]] = v
        sysmap[補缺口.PROMPTS_FILL[v]] = v
    out = {lv: {} for lv in 等級}
    for i in ids:
        row = stored[i]
        q = probs[i]
        packet = row['接頭']
        rep = {a['變體']: a['補'].get('回覆') or '' for a in row['混合']['讀']}
        cost = {a['變體']: float(a['補'].get('原花費') or a['補'].get('花費') or 0) for a in row['混合']['讀']}
        for lv in 等級:
            seen = []

            def call(system, user):
                v = sysmap[system]
                seen.append(v)
                if v not in rep:
                    raise RuntimeError('沒有已存回覆')
                return rep[v]
            h = H.入口(packet, 題目=q, 呼叫=call, 放行=lv, 未用資訊=MODE[0])
            rd = {x['變體']: x for x in h.get('讀') or []}
            out[lv][i] = {'final': h['final'], '路由': h['路由'], '讀了': [x['變體'] for x in h.get('讀') or []], 'B成本': cost.get('B', 0.0), '讀': {v: {'status': x['status'], 'value': x.get('value'), '拒答原因': x.get('拒答原因'), 'lines': [y['行'] for y in x.get('資訊句') or []]} for v, x in rd.items()}}
    return out

def judge(v, g):
    try:
        return '對' if Fraction(str(v)) == Fraction(str(g).replace(',', '')) else '錯'
    except Exception:
        return '錯'

def 拒類(why):
    import re
    w = re.sub('^(讀題[AB]|補讀[AB])：', '', why or '?')
    return re.split('[：:（(]', w)[0].strip() or '?'

def main():
    t0 = time.time()
    G.load_brain('工作區')
    R, X = (G.R, G.X)
    W._block_net(R)
    import 讀題_提示v7 as V7
    import v7守門 as V7G
    V7.install(R)
    import 探索模式_全量 as F
    qs = dict(F.all_problems())
    v5 = {t['id']: t for t in json.loads(W.V5F.read_text(encoding='utf-8'))['題']}
    v7 = {t['id']: t for t in json.loads(W.V7F.read_text(encoding='utf-8'))['題']}
    ids5 = [i for i in v5 if i not in set(R.V5_EXAMPLE_IDS) and i in qs]
    ids7 = [i for i in v7 if i in qs]
    raw = {'v5': replay_single(R, X, V7G, ids5, qs, 'v5'), 'v7': replay_single(R, X, V7G, ids7, qs, 'v7')}
    print(f'單讀重放完 {time.time() - t0:.0f}s', flush=True)
    R.use_prompt('v5')
    mixed = replay_mixed(R)
    print(f'混合重放完 {time.time() - t0:.0f}s', flush=True)
    res = {}
    for src in ('v5', 'v7'):
        res[src] = {lv: {} for lv in 等級}
        for pid, ab in raw[src].items():
            a, b = (ab['A'], ab['B'])
            for lv in 等級:
                bb = b if R.要讀B(a, lv) else None
                use, tag, code = R.放行裁定(a, bb, lv)
                other = None
                if use is not None and tag != '兩讀同值':
                    other = bb if use is a else a
                res[src][lv][pid] = {'status': 'ok' if use else 'refused', 'value': use['value'] if use else None, '放行': tag, '讀B': bb is not None, '另一讀拒因': f"讀題{other['variant']}：{other['拒答原因']}" if other else None}
    res['955混合'] = {lv: {i: {'status': h['final']['status'], 'value': h['final'].get('value'), '放行': h['final'].get('放行') or ('兩讀同值' if h['final']['status'] == 'ok' else None), '讀B': 'B' in h['讀了'], '另一讀拒因': h['final'].get('另一讀拒因'), '路由': h['路由']} for i, h in mixed[lv].items()} for lv in 等級}
    gold = X.load_gold()
    S = {'作者': 'Claude子代理（放寬放行）', '程式腦': G.brain_id('工作區'), 'api_calls': 0, '未用資訊': MODE[0]}
    錯題庫 = []
    for src in ('v5', 'v7', '955混合'):
        S[src] = {}
        base = res[src]['嚴']
        avgB = None
        if src in ('v5', 'v7'):
            bc = [ab['B']['cost'] for ab in raw[src].values() if ab['B']['cost'] > 0]
            avgB = sum(bc) / len(bc) if bc else 0.0
        for lv in 等級:
            c = Counter()
            for pid, f in res[src][lv].items():
                f['判'] = judge(f['value'], gold[pid]) if f['status'] == 'ok' else '拒'
                c[f['判']] += 1
            new_ok = sum((1 for p, f in res[src][lv].items() if f['判'] == '對' and base[p]['判'] != '對')) if lv != '嚴' else 0
            new_bad = sum((1 for p, f in res[src][lv].items() if f['判'] == '錯' and base[p]['判'] != '錯')) if lv != '嚴' else 0
            lost = sum((1 for p, f in res[src][lv].items() if f['判'] != '對' and base[p]['判'] == '對')) if lv != '嚴' else 0
            extra = [p for p, f in res[src][lv].items() if f['讀B'] and (not base[p]['讀B'])]
            if src in ('v5', 'v7'):
                ex_cost = sum((raw[src][p]['B']['cost'] or avgB for p in extra))
                miss = sum((1 for p in extra if raw[src][p]['B']['status'] != 'ok' and str(raw[src][p]['B']['拒答原因'] or '').startswith('LLM 失敗')))
            else:
                ex_cost = sum((mixed[lv][p]['B成本'] for p in extra))
                miss = 0
            by_tag = Counter(((f['放行'], f['判']) for f in res[src][lv].values() if f['status'] == 'ok'))
            S[src][lv] = {'對': c['對'], '錯': c['錯'], '拒': c['拒'], '相對嚴淨增對': new_ok - lost, '新對': new_ok, '新錯': new_bad, '對變不對': lost, '放行標籤': {f'{t}/{j}': n for (t, j), n in sorted(by_tag.items(), key=str)}, '多出B呼叫': len(extra), '多出B成本美元': round(ex_cost, 4), '多出B裡快取沒有': miss}
        for p, f in res[src]['寬'].items():
            if f['判'] == '錯' and base[p]['判'] != '錯':
                if src in ('v5', 'v7'):
                    ab = raw[src][p]
                    reads = {v: {'status': ab[v]['status'], 'value': ab[v]['value'], '拒答原因': ab[v]['拒答原因'], '資訊句': ab[v]['lines']} for v in 'AB'}
                else:
                    reads = {v: {'status': x['status'], 'value': x['value'], '拒答原因': x['拒答原因'], '資訊句': x['lines']} for v, x in mixed['寬'][p]['讀'].items()}
                錯題庫.append({'批': src, '題號': p, '候選': f['value'], '標答': gold[p], '放行': f['放行'], '另一讀拒因': f['另一讀拒因'], '另一讀拒類': 拒類(f['另一讀拒因']), '中也錯': res[src]['中'][p]['判'] == '錯', '讀': reads})
    明細 = []
    for src in ('v5', 'v7', '955混合'):
        for p, f in res[src]['寬'].items():
            if f['status'] == 'ok' and f['放行'] != '兩讀同值':
                if src in ('v5', 'v7'):
                    ab = raw[src][p]
                    ok = next((x for x in (ab['A'], ab['B']) if x['status'] == 'ok'))
                    ln = ok['lines']
                else:
                    ok = next((x for x in mixed['寬'][p]['讀'].values() if x['status'] == 'ok'))
                    ln = ok['lines']
                明細.append({'批': src, '題號': p, '判': f['判'], '放行': f['放行'], '另一讀拒因': f['另一讀拒因'], '答出那讀資訊句': ln, '前綴': ok.get('prefix')})
    grp = defaultdict(Counter)
    for src in ('v5', 'v7', '955混合'):
        for p, f in res[src]['寬'].items():
            if f['status'] == 'ok' and f['放行'] != '兩讀同值' and (res[src]['嚴'][p]['判'] == '拒'):
                grp[拒類(f['另一讀拒因'])][f['判']] += 1
    S['寬_單讀放行_依另一讀拒類'] = {k: dict(v) for k, v in sorted(grp.items(), key=lambda kv: -sum(kv[1].values()))}
    S['寬新錯數'] = len(錯題庫)
    S['秒'] = round(time.time() - t0, 1)
    錯讀 = {}
    for src in ('v5', 'v7', '955混合'):
        錯讀[src] = {}
        for p in {p for lv in 等級 for p, f in res[src][lv].items() if f['判'] == '錯'}:
            if src in ('v5', 'v7'):
                ab = raw[src][p]
                錯讀[src][p] = {v: {'status': ab[v]['status'], 'value': ab[v]['value'], '拒答原因': ab[v]['拒答原因'], '資訊句': ab[v]['lines']} for v in 'AB'}
            else:
                錯讀[src][p] = {v: {'status': x['status'], 'value': x['value'], '拒答原因': x['拒答原因'], '資訊句': x['lines']} for v, x in mixed['寬'][p]['讀'].items()}
    {'拒': OUT, '註記': OUT_註記, '句註記': OUT_句註記}[MODE[0]].write_text(json.dumps({'統計': S, '錯題庫': 錯題庫, '單讀放行明細': 明細, '錯讀': 錯讀, '標答': {src: {p: gold[p] for p in 錯讀[src]} for src in 錯讀}, '題': {src: {lv: res[src][lv] for lv in 等級} for src in res}}, ensure_ascii=False, indent=0, default=str), encoding='utf-8')
    print(json.dumps(S, ensure_ascii=False, indent=1, default=str))

def 交叉():
    A = json.loads(OUT.read_text(encoding='utf-8'))
    B = json.loads(OUT_註記.read_text(encoding='utf-8'))
    C = json.loads(OUT_句註記.read_text(encoding='utf-8')) if OUT_句註記.exists() else None
    T, 庫 = ({}, [])
    for src in ('v5', 'v7', '955混合'):
        base = A['題'][src]['嚴']
        T[src] = {}
        for mode, D in (('拒', A), ('註記', B)) + ((('句註記', C),) if C else ()):
            for lv in 等級:
                cur = D['題'][src][lv]
                c = Counter((f['判'] for f in cur.values()))
                no = sum((1 for p, f in cur.items() if f['判'] == '對' and base[p]['判'] != '對'))
                nb = sum((1 for p, f in cur.items() if f['判'] == '錯' and base[p]['判'] != '錯'))
                lost = sum((1 for p, f in cur.items() if f['判'] != '對' and base[p]['判'] == '對'))
                T[src][f'{mode}·{lv}'] = {'對': c['對'], '錯': c['錯'], '拒': c['拒'], '新對': no, '新錯': nb, '對變不對': lost, '淨增對': no - lost}
        for mode, D in (('句註記', C), ('註記', B)):
            if D is None:
                continue
            for p, f in D['題'][src]['中'].items():
                if f['判'] == '錯' and A['題'][src]['中'][p]['判'] != '錯':
                    rd = (D.get('錯讀') or {}).get(src, {}).get(p)
                    庫.append({'批': src, '模式': f'{mode}·中', '題號': p, '候選': f['value'], '標答': (D.get('標答') or {}).get(src, {}).get(p), '拒模式判': A['題'][src]['中'][p]['判'], '分群標籤': f"未用資訊改註記｜{mode}｜放行:{f['放行']}", '讀': rd})
    S = {'作者': 'Claude子代理（放寬放行）', '交叉': T, '未用資訊新錯_相對拒中': dict(Counter((f"{x['模式']}|{x['批']}" for x in 庫)))}
    (HERE / '放寬放行_未用資訊交叉_20261126.json').write_text(json.dumps({'統計': S, '註記新錯': 庫}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(S, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else '拒'
    if arg == '交叉':
        交叉()
    else:
        MODE[0] = arg
        main()
