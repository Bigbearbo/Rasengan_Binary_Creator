# -*- coding: utf-8 -*-
import json, sys, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
a = {(r['題'], r['句號']): r for r in map(json.loads, open(HERE / f'逐句_{sys.argv[1]}.jsonl', encoding='utf-8'))}
b = {(r['題'], r['句號']): r for r in map(json.loads, open(HERE / f'逐句_{sys.argv[2]}.jsonl', encoding='utf-8'))}
c = collections.Counter((f"{a[k]['判']}→{b[k]['判']}" for k in a if k in b))
print(dict(c))
for k in a:
    if k in b and (a[k]['判'] != b[k]['判'] or a[k]['讀出'] != b[k]['讀出']):
        卡 = [x.split('. "')[0] for x in b[k]['卡行']]
        print(f"{k[0]}#{k[1]} {a[k]['判']}→{b[k]['判']} | {b[k]['原句'][:110]}\n   讀 {b[k]['讀出'][:4]}\n   卡 {卡}")
