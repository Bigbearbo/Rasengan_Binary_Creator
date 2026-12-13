# -*- coding: utf-8 -*-
import os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get('語法模組') or os.path.dirname(HERE))
sys.path.insert(0, HERE)
import 英文讀解_省略還原, 造表2 as Z
題 = [('On a nature walk, Priya spotted 12 snails near the pond, 8 under the footbridge, and 7 beside the stone wall. How many snails did she spot altogether?', 27), ('Cato made 15 cards, Esme made 27, Tavi made 13, and Zadie made 21. How many cards did they make in all?', 76), ('Priya spotted 12 snails near the pond and 8 under the footbridge. How many snails did she spot altogether?', 20), ('Priya spotted 12 snails near the pond, 8 frogs under the footbridge, and 7 beside the stone wall. How many snails did she spot altogether?', None), ('Priya bought 12 snails for 8 dollars and 7 for 5 dollars. How many snails did she buy?', 19), ('Priya spotted 12 snails near 8 ponds and 7 beside the wall. How many snails did she spot altogether?', 19), ('Priya spotted 12 snails in 3 minutes, 8 in the pond. How many snails did she spot altogether?', 20), ('Priya spotted 12 snails near the pond, 8 under the footbridge, and 7 turtles. How many snails did she spot altogether?', 20), ('Priya spotted 12 snails near the pond, 8 under the footbridge, and 7 turtles. How many animals did she spot altogether?', 27)]
c = {'對': 0, '棄': 0, '錯': 0, '該拒而拒': 0}
for q, 金 in 題:
    try:
        v, t = Z.解(q)
    except Exception as e:
        v, t = (None, repr(e)[:60])
    if v is None:
        k = '該拒而拒' if 金 is None else '棄'
    elif 金 is not None and F(v) == F(金):
        k = '對'
    else:
        k = '錯'
    c[k] += 1
    if k in ('錯', '棄') or '看' in sys.argv:
        print(k, v, '標', 金, '|', str(t).split('\n')[0][:70] if v is None else '', '|', q[:100])
print(c)
