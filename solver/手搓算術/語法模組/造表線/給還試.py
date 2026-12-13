# -*- coding: utf-8 -*-
import os, sys, json, re
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get('語法模組') or os.path.dirname(HERE))
sys.path.insert(0, HERE)
import 英文讀解_省略還原, 造表2 as Z
題 = []
for k, d in json.load(open(os.path.join(HERE, '公開集新錯9.json'), encoding='utf-8')).items():
    a = d.get('標答')
    題.append((re.sub('\\s+', ' ', d['題目']).strip(), None if str(a) in ('拒', 'REFUSE', 'None') else a, k))
題 += [('Emma had 75 apples. She gave 18 apples to Lucy. How many apples does Emma have now?', 57, 'a1'), ('Emma had 75 apples. Lucy had 10 apples. Lucy gave Emma back 7 apples. How many apples does Emma have now?', 82, 'a2'), ('Alice has 30 beads, and Bob has some beads. Alice gives 8 beads to Bob. How many beads does Bob have now?', None, 'a3'), ('Alice has 30 beads. Bob has 5 beads. 8 beads were given to Bob by Alice. How many beads does Bob have now?', 13, 'a4'), ('Alice has 24 marbles, and Bob has 10 marbles. Alice gives Bob 6 of hers. How many marbles does Alice have now?', 18, 'a5')]
c = {'對': 0, '棄': 0, '錯': 0}
for q, 金, k in 題:
    try:
        v, _ = Z.解(q)
    except Exception:
        v = None
    if v is None:
        c['棄'] += 1
        記 = '棄' if 金 is not None else '該拒而拒'
    elif 金 is not None and F(str(v)) == F(str(金)):
        c['對'] += 1
        記 = '對'
    else:
        c['錯'] += 1
        記 = '錯'
    if 記 in ('錯', '棄') or '-v' in sys.argv:
        print(記, k, v, 金, '|', q[:110])
print(c)
