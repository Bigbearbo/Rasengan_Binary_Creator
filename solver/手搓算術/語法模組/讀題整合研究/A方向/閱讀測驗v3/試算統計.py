# -*- coding: utf-8 -*-
import sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import 程式出題 as G
名 = sys.argv[1] if len(sys.argv) > 1 else '格50'
印 = '印' in sys.argv
c = Counter()
for g in G.載格(名):
    q = G.出(g)
    for o in q['選']:
        k = '有值' if o['試'] not in ('算不了', '沒卡行', '不能代', '算不通', '全不通保留') else str(o['試'])
        c[q['角色'], k] += 1
        if 印 and k != '有值':
            print(g['id'], q['角色'], k, o['文'], '⟨', o['代'], '⟩')
tot = Counter()
for (r, k), n in c.items():
    tot[k] += n
print(名, dict(tot))
for (r, k), n in sorted(c.items()):
    print('  ', r, k, n)
