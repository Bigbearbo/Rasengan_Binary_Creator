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
修正 = {'train-2030-r1': '10.5', 'train-2030-r2': '7', 'train-4925-r2': '70', 'train-439-r1': '56'}
排除 = {'train-1153-r1', 'train-1153-r2'}

def 同(v, g):
    try:
        return Fraction(str(v)) == Fraction(str(g))
    except (ValueError, ZeroDivisionError):
        return str(v) == str(g)

def main(od, tag):
    題 = json.loads((HERE / '改寫' / '改寫題.json').read_text(encoding='utf-8'))
    preds = [json.loads(x) for x in (Path(od) / 'eval_pred.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
    by = defaultdict(list)
    for p in preds:
        if p['set'] == '改寫68':
            by[p['key']].append(p)
    R = {}
    for key, ps in by.items():
        sents = 題[key]['句']
        ps.sort(key=lambda p: p['n'])
        A = C.評(sents, [(p['n'], b) for p in ps for b in C.拆行(p['greedy'])])
        B = C.評(sents, [(p['n'], b) for p in ps for b in C.拆行(p['sample'])])
        R[key] = (A, B, min((p['conf'] for p in ps)), [[p['n'], p['greedy']] for p in ps])
    tal, 錯題, 不同 = (defaultdict(Counter), defaultdict(list), [])
    for key, (A, B, conf, rd) in sorted(R.items()):
        存 = 題[key]['新標答']
        if key in 排除:
            tal['（排除）']['排除'] += 1
            if A[0] == 'ok':
                不同.append({'題': key, '程式腦答': A[1], '存檔標答': 存, '修正標答': '排除（題意不成立）'})
            continue
        g = 修正.get(key, 存)
        if A[0] == 'ok' and (not 同(A[1], 存)):
            不同.append({'題': key, '程式腦答': A[1], '存檔標答': 存, '修正標答': g if key in 修正 else '（未修正）', '對修正標答': 同(A[1], g)})
        same = A[0] == 'ok' and B[0] == 'ok' and 同(A[1], B[1])
        modes = {'一讀': A[0] == 'ok', '雙讀': same}
        for t in τ們:
            modes[f'信心≥{t}'] = A[0] == 'ok' and conf >= t
            modes[f'雙讀＋信心≥{t}'] = same and conf >= t
        for m, use in modes.items():
            j = ('對' if 同(A[1], g) else '錯') if use else '拒'
            tal[m][j] += 1
            if j == '錯':
                錯題[m].append(key)
    out = {m: {'對': c['對'], '錯': c['錯'], '拒': c['拒'], '錯題': 錯題.get(m, [])} for m, c in tal.items() if m != '（排除）'}
    per = {k: {'一讀': list(v[0]), '二讀': list(v[1]), '信心min': round(v[2], 4), '讀': v[3]} for k, v in R.items()}
    doc = {'作者': C.WHO, '標籤': tag, '題數': len(R), '排除': sorted(排除), '標答修正': 修正, '整題（對錯拒）': out, '答案≠存檔標答': 不同, '逐題': per}
    (HERE / f'結果_改寫_{tag}.json').write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding='utf-8')
    for m, d in out.items():
        print(tag, m, (d['對'], d['錯'], d['拒']), d['錯題'])
    print('答案≠存檔標答', json.dumps(不同, ensure_ascii=False))
if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
