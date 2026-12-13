# -*- coding: utf-8 -*-
import json, collections
from fractions import Fraction as F

def n(x):
    try:
        return F(str(x).replace(',', '').replace('$', '').strip())
    except Exception:
        return None
主, 標 = ({}, {})
for l in open('表對照.jsonl'):
    d = json.loads(l)
    主[d['題號']] = n(d['主答']) if d['主答'] not in (None, 'None') else None
    標[d['題號']] = n(d['標'])
樹 = {}
for l in open('樹回歸_gpt.jsonl'):
    d = json.loads(l)
    樹[d['題號']] = n(d['樹答']) if d['樹答'] != 'None' else None
c = collections.Counter()
合 = collections.Counter()
for i, g in 標.items():
    t, m = (樹.get(i), 主.get(i))
    c[('樹對' if t is not None and t == g else '樹錯' if t is not None else '樹拒') + '／' + ('主對' if m is not None and m == g else '主錯' if m is not None else '主拒')] += 1
    a = (t if t == m else None) if t is not None and m is not None else t if t is not None else m
    合['拒' if a is None else '對' if a == g else '錯'] += 1
for k, v in sorted(c.items(), key=lambda x: -x[1]):
    print(v, k)
print('合作', dict(合))
