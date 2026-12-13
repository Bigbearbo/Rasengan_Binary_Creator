# -*- coding: utf-8 -*-
import os, sys, re, json
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
try:
    import 補丁
except Exception:
    pass
import 造表2 as Z
if len(sys.argv) > 1:
    Z.點名通報 = '全部'
P = [json.loads(l) for l in open(os.path.join(HERE, '雙子反例四_題.md'), encoding='utf-8') if l.startswith('{"id"')]
c = {'對': 0, '棄': 0, '錯': 0, '該拒而拒': 0}
for d in P:
    try:
        v, _ = Z.解(d['problem'])
    except Exception:
        v = None
    a = d['answer']
    if v is None:
        c['該拒而拒' if a == 'REFUSE' else '棄'] += 1
    elif a != 'REFUSE' and F(str(v)) == F(str(a)):
        c['對'] += 1
    else:
        c['錯'] += 1
        print('錯', d['id'], v, '標', a, '|', d['problem'][:110])
print(len(P), c)
