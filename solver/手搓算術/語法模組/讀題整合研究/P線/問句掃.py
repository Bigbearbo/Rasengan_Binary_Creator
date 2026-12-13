# -*- coding: utf-8 -*-
import json, re, sys, collections
from pathlib import Path
G = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(G))
from 取題 import 是保留
n = 0
c = collections.Counter()
ex = []
for l in open(G / '正版卡' / '老實卡' / '老實卡_v2.jsonl', encoding='utf-8'):
    r = json.loads(l)
    if 是保留(r['題號']):
        c['保留'] += 1
        continue
    a = [x for x in r.get('卡') or [] if x.lstrip().startswith('ask(')]
    if len(a) != 1:
        c['ask不是一行'] += 1
        continue
    m = re.match('\\s*ask\\((\\w+)\\((.*)\\)\\)\\.\\s*"([^"]+)"', a[0])
    if not m:
        c['形狀'] += 1
        ex.append(a[0])
        continue
    c[m.group(1)] += 1
print(c)
print(ex[:8])
