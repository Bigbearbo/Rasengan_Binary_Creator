# -*- coding: utf-8 -*-
import collections, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
名 = sys.argv[1] if len(sys.argv) > 1 else 'P三新判句'
rows = [json.loads(l) for l in open(HERE / f'逐句_{名}.jsonl', encoding='utf-8')]
g = collections.defaultdict(lambda: [collections.Counter(), collections.Counter()])
for r in rows:
    k = '其他動詞' if r['群'].startswith('其他動詞') else r['群']
    for i, f in enumerate(('舊判', '判')):
        g[k][i][r[f]] += 1
        g['合計'][i][r[f]] += 1
for k, (a, b) in sorted(g.items(), key=lambda kv: -sum(kv[1][0].values())):
    n = sum(a.values())

    def p(c, x):
        return f'{100 * c[x] / n:4.1f}'
    print(f"{k:10s} {n:5d} 一致 {p(a, '一致')}→{p(b, '一致')} 部分 {p(a, '部分')}→{p(b, '部分')} 讀錯 {p(a, '讀錯')}→{p(b, '讀錯')} 沒讀 {p(a, '沒讀')}→{p(b, '沒讀')}  (一致 {a['一致']}→{b['一致']}, 讀錯 {a['讀錯']}→{b['讀錯']})")
