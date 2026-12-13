# -*- coding: utf-8 -*-
import sys, os, re
from fractions import Fraction
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
t = open(sys.argv[1], encoding='utf-8').read()
P = re.findall('\\*\\*題目\\*\\*：`(.+?)`\\s*\\n\\s*- \\*\\*預期正解\\*\\*：`([^`]+)`', t)
c = [0, 0, 0]
for q, a in P:
    v, tt = Z2.解(q)
    a2 = re.sub('[^\\d./\\-]', '', a.split()[0]) if a else ''
    try:
        ok = v is not None and Fraction(str(v)) == Fraction(a2)
    except Exception:
        ok = False
    k = 0 if ok else 1 if v is None else 2
    c[k] += 1
    if k == 2:
        print('錯 答', v, '標', a, '|', q[:170])
print(len(P), '對', c[0], '棄', c[1], '錯', c[2])
