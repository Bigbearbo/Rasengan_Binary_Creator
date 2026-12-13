# -*- coding: utf-8 -*-
import collections, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
a = {d['id']: d for d in json.load(open(HERE / '驗_200.json', encoding='utf-8'))}
b = json.load(open(HERE / '驗_變形20.json', encoding='utf-8'))
ct = collections.Counter()
for d in b:
    o = a[d['id'].replace('~變', '')]
    r0, r1 = (o['結果'].split('：')[0], d['結果'].split('：')[0])
    ct[r0, r1] += 1
    print(f"{d['id']:16s} {r0}→{r1}")
    print('   原:', o['原句'][:90], '|', o.get('標準句'))
    print('   變:', d['原句'][:90], '|', d.get('標準句'), '→', d.get('標準句讀'))
print(dict(ct))
同 = sum((v for (x, y), v in ct.items() if x == y))
print('結果類別同', 同, '/', sum(ct.values()))
好 = [d for d in b if d['結果'] == '讀對']
print('變形後讀對', len(好))
