# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import 共用 as C
τ們 = (-0.05, -0.1, -0.2, -0.3)

def main(od):
    od = Path(od)
    preds = [json.loads(x) for x in (od / 'eval_pred.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
    ext = json.loads((C.HERE / '外部167.json').read_text(encoding='utf-8'))
    gen = {t['id']: t for t in json.loads((C.HERE / '產題.json').read_text(encoding='utf-8'))['題']}
    rt = json.loads((C.HERE / '真題配對.json').read_text(encoding='utf-8'))['題']
    by = defaultdict(list)
    for p in preds:
        by[p['set'], p['key']].append(p)
    R = {}
    for (st, key), ps in by.items():
        sents = ext[key]['句'] if st == '外部167' else gen[key]['句'] if st == '產題test' else rt[key]['句']
        ps.sort(key=lambda p: p['n'])
        a = C.評(sents, [(p['n'], b) for p in ps for b in C.拆行(p['greedy'])])
        b = C.評(sents, [(p['n'], b) for p in ps for b in C.拆行(p['sample'])])
        R[st, key] = {'A': a, 'B': b, 'conf': min((p['conf'] for p in ps)), '讀': [[p['n'], p['greedy']] for p in ps]}
    G = C.gold()
    tal = defaultdict(Counter)
    錯 = defaultdict(list)
    per = {}

    def gold_of(st, key):
        if st == '外部167':
            e = ext[key]
            return e['標答'] if e['批'] == '變形' else G[key]
        return gen[key]['答'] if st == '產題test' else G[key]

    def bucket(st, key):
        if st == '外部167':
            return '外部變形17' if ext[key]['批'] == '變形' else '外部原題150'
        return st
    for (st, key), r in R.items():
        g = gold_of(st, key)
        A, B = (r['A'], r['B'])
        same = A[0] == 'ok' and B[0] == 'ok' and (Fraction(A[1]) == Fraction(B[1]))
        modes = {'一讀': A[0] == 'ok', '雙讀': same}
        for t in τ們:
            modes[f'信心≥{t}'] = A[0] == 'ok' and r['conf'] >= t
            modes[f'雙讀＋信心≥{t}'] = same and r['conf'] >= t
        bk = bucket(st, key)
        for m, use in modes.items():
            j = C.judge('ok', A[1], g) if use else '拒'
            tal[bk, m][j] += 1
            if j == '錯':
                錯[bk, m].append(key)
        per[f'{st}|{key}'] = {'一讀': [A[0], A[1], A[2]], '二讀': [B[0], B[1]], '信心min': round(r['conf'], 4), '判一讀': C.judge(A[0], A[1], g), '讀': r['讀']}
    out = {}
    for (bk, m), c in sorted(tal.items()):
        out.setdefault(m, {})[bk] = {'對': c['對'], '錯': c['錯'], '拒': c['拒'], '錯題': sorted(錯[bk, m])}
    log = json.loads((od / 'log.json').read_text(encoding='utf-8')) if (od / 'log.json').exists() else {}
    doc = {'作者': C.WHO, 'kernel': 'linhuijang/reader354-lora', 'kernel_log': log, '整題（對錯拒）': out, '逐題': per}
    (HERE / '結果_kaggle.json').write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding='utf-8')
    for m, d in out.items():
        print(m, {k: (v['對'], v['錯'], v['拒']) for k, v in d.items()})
    print('一讀錯題', {k: v['錯題'] for k, v in out['一讀'].items()})
if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else str(HERE / '輸出'))
