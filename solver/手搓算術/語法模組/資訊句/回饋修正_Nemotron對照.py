# -*- coding: utf-8 -*-
import json
import pickle
import random
import re
import sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 回饋修正 as F
NEMO = {'次': 0, '上限': 500, '失敗': 0, '錯誤': Counter()}
MODEL = 'nvidia/nemotron-3-ultra-550b-a55b:free'

def nemotron(prompt):
    if NEMO['次'] >= NEMO['上限']:
        raise F.超過上限('Nemotron 呼叫數到上限')
    sys.path.insert(0, '__internal__/openrouter-worker')
    import worker
    NEMO['次'] += 1
    try:
        rec, _ = worker.run({'messages': [{'role': 'user', 'content': prompt}], 'max_tokens': 1600, 'model': MODEL, 'data_classification': 'public_or_synthetic'})
    except (RuntimeError, ValueError) as e:
        NEMO['失敗'] += 1
        NEMO['錯誤'][str(e)[:60]] += 1
        if any((w in str(e) for w in ('limit', 'reserve', 'quota', 'Another worker'))):
            raise F.超過上限(str(e))
        return ''
    if not rec.get('success'):
        NEMO['失敗'] += 1
        NEMO['錯誤'][str(rec.get('error'))[:60]] += 1
        return ''
    ch = (rec.get('response') or {}).get('choices') or [{}]
    t = (ch[0].get('message') or {}).get('content') or ''
    return re.sub('<think>.*?</think>', '', t, flags=re.S).strip()

def main(a):
    F.setup()
    S, R = (F.S, F.R)
    NEMO['上限'] = a.上限
    prog = F.OUTD / '逐題_nemotron.json'
    done = json.loads(prog.read_text(encoding='utf-8')) if prog.exists() else {}
    batches = {'B': F._載B(), 'A': F._載A(a.A題)}
    todo, base = ([], {})
    for b, items in batches.items():
        for p, it in items.items():
            sents, lines = (it[0], it[1])
            e, rows, fix = F._評全(sents, lines)
            base[b, p] = (e['status'], e.get('value'))
            if e['status'] != 'ok' and f'{b}|{p}' not in done:
                todo.append((b, p, sents, lines, e, rows))
    print(f'N=0 仍拒、待跑 {len(todo)} 題（已完成 {len(done)}）', flush=True)
    stop = False
    for k, (b, p, sents, lines, e, rows) in enumerate(todo, 1):
        items = F.指正(sents, lines, e, rows)
        h = {'回合': 1}
        if not items:
            h.update(status='refused', 拒答原因='產生不出指正')
        else:
            prompt = F.指正文字(sents, lines, items)
            try:
                reply = nemotron(prompt)
            except F.超過上限 as x:
                print('停：', x, flush=True)
                stop = True
                break
            new, extra = F.套回(lines, reply, {d['n'] for d in items})
            h.update(指正=items, 回覆=reply, 越界行=extra)
            if new is None:
                h.update(status='refused', value=None, 拒答原因='模型沒回可用的行')
            else:
                e2, _, fix = F._評全(sents, new)
                h.update(status=e2['status'], value=e2.get('value'), 拒答原因=e2.get('拒答原因'), 修補=fix, lines=new)
        done[f'{b}|{p}'] = h
        if k % 20 == 0:
            prog.write_text(json.dumps(done, ensure_ascii=False, default=str), encoding='utf-8')
            print(f"{k}/{len(todo)} Nemotron 呼叫 {NEMO['次']} 失敗 {NEMO['失敗']} {dict(NEMO['錯誤'])}", flush=True)
    prog.write_text(json.dumps(done, ensure_ascii=False, default=str), encoding='utf-8')
    if stop and (not a.判):
        return
    gold = S.X.load_gold()
    glm = json.loads((F.OUTD / '逐題.json').read_text(encoding='utf-8'))
    res = json.loads((F.OUTD / 'result.json').read_text(encoding='utf-8'))
    out = {'說明': f'修正模型換成 OpenRouter {MODEL}（worker.run 單次呼叫，序列 6 秒一次），來回 1、只跑 N=0 仍拒的題；判分同主量測口徑。glm 欄＝主量測同題 N=1。', '批': {}}
    resc = []
    for b in batches:
        c, cg = (Counter(), Counter())
        diff = {'N救': set(), 'G救': set(), 'N錯': set(), 'G錯': set()}
        for p in batches[b]:
            st, val = base[b, p]
            j0 = S.judge(val, gold[p]) if st == 'ok' else '拒'
            h = done.get(f'{b}|{p}')
            jn = (S.judge(h['value'], gold[p]) if h and h.get('status') == 'ok' else '拒') if j0 == '拒' else j0
            hs = [x for x in glm.get(f'{b}|{p}', []) if x['回合'] <= 1]
            hg = next((x for x in reversed(hs) if x.get('status') == 'ok'), None)
            jg = (S.judge(hg['value'], gold[p]) if hg else '拒') if j0 == '拒' else j0
            c[jn] += 1
            cg[jg] += 1
            if j0 == '拒':
                if jn == '對':
                    diff['N救'].add(p)
                    resc.append((b, p, h))
                if jg == '對':
                    diff['G救'].add(p)
                if jn == '錯':
                    diff['N錯'].add(p)
                if jg == '錯':
                    diff['G錯'].add(p)
        out['批'][b] = {'題數': len(batches[b]), 'Nemotron_N=1': dict(c), 'glm_N=1': dict(cg), '救_只Nemotron': sorted(diff['N救'] - diff['G救']), '救_只glm': sorted(diff['G救'] - diff['N救']), '救_兩者': sorted(diff['N救'] & diff['G救']), '新錯_只Nemotron': sorted(diff['N錯'] - diff['G錯']), '新錯_只glm': sorted(diff['G錯'] - diff['N錯']), '新錯_兩者': sorted(diff['N錯'] & diff['G錯'])}
    NEMO['上限'] = NEMO['次'] + a.變形上限
    PR = pickle.loads(S.PKL.read_bytes())
    rng = random.Random(a.種子)
    var = []
    for b, p, h in resc:
        P = PR[p]
        ref = F._評全(P['句'], [(int(n), x) for n, x in h['lines']])[0].get('lines') or []
        for i in range(a.份):
            v = F.變形(P['q'], ref, rng) if ref else {'失敗': '沒有參考讀法'}
            if '失敗' in v:
                var.append({'批': b, '題號': p, '型': f'變形{i + 1}', '判': '換不出', '原因': v['失敗']})
                if v['失敗'].startswith('題目沒有'):
                    break
                continue
            try:
                sents2 = R.sentences(v['q'])
                lines2, _ = F.模型讀題(sents2)
                r2 = F.回饋修正(sents2, lines2, 來回次數=1, 模型=nemotron)
            except F.超過上限:
                var.append({'批': b, '題號': p, '型': f'變形{i + 1}', '判': '額度用完'})
                continue
            per = {}
            for kk in (0, 1):
                st, val = F.第k回合(r2, kk)
                per[f'N={kk}'] = S.judge(val, v['標答']) if st == 'ok' else '拒'
            var.append({'批': b, '題號': p, '型': f'變形{i + 1}', 'q': v['q'], '標答': v['標答'], '新答': r2['value'], '部分換': v['部分換'], '每回合': per, '判': per['N=1'], '回合': [{kk: x.get(kk) for kk in ('回合', 'status', 'value', '拒答原因', '回覆')} for x in r2['回合']]})
    vv = [x for x in var if '每回合' in x]
    byp = {}
    for x in vv:
        byp.setdefault(x['題號'], []).append(x['判'] == '對')
    out['換數字'] = {'說明': '救回的題各 3 個程式換數字變形；讀者 glm 從零讀 v7，修正 Nemotron，來回 1', '救回題數': len(resc), '統計': dict(Counter((x['判'] for x in var))), '每回合': {f'N={k}': dict(Counter((x['每回合'][f'N={k}'] for x in vv))) for k in (0, 1)}, '換數字還對比例（變形件）': f"{sum((x['判'] == '對' for x in vv))}/{len(vv)}", '至少一個變形對的題': f'{sum((any(v) for v in byp.values()))}/{len(byp)}', '題': var}
    out['例'] = [{'批': b, '題號': p, '原文': PR[p]['q'], '原讀法': [x for _, x in batches[b][p][1]], '程式指正': h.get('指正'), 'Nemotron改後': h.get('回覆'), '程式腦答': h.get('value'), '標答': gold[p], '判': S.judge(h.get('value'), gold[p])} for b, p, h in resc[:3]]
    out['Nemotron呼叫'] = {'次': NEMO['次'], '失敗': NEMO['失敗'], '錯誤': dict(NEMO['錯誤'])}
    out['glm讀變形呼叫'] = F.呼叫['次']
    res['Nemotron 對照'] = out
    (F.OUTD / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k != '例'}, ensure_ascii=False, default=str)[:6000])
if __name__ == '__main__':
    import argparse
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--上限', type=int, default=500)
    ap.add_argument('--變形上限', type=int, default=200)
    ap.add_argument('--A題', type=int, default=300)
    ap.add_argument('--份', type=int, default=3)
    ap.add_argument('--種子', type=int, default=20261127)
    ap.add_argument('--判', action='store_true')
    main(ap.parse_args())
