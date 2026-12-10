# -*- coding: utf-8 -*-
import os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
try:
    import 補丁
except Exception:
    pass
import 英文讀解_省略還原
import 造表2 as Z
P = [('There are 12 creatures called dravins and 8 creatures called melkins. Each dravin has 4 eyes. Each melkin has twice as many eyes as a dravin. How many eyes do all the creatures have in total?', 112), ('There are 10 creatures called tavins. Each tavin has 4 legs. There are 6 creatures called relnors. Each relnor has 2 more legs than a tavin. How many legs do all the creatures have in total?', 76), ('Each creature called a zelin has 3 eyes. Each creature called a morvin has twice as many eyes as a zelin. There are 10 zelins and 6 morvins. How many eyes do all the creatures have in total?', 66), ('There are 9 creatures called norvaks. Each norvak has 5 legs. There are 7 creatures called belmors. Each belmor has twice as many legs as a norvak. How many legs do all the creatures have altogether?', 115), ('There are 10 tavins. Each tavin has 4 legs. How many legs do the tavins have in total?', 40), ('There are 5 robots and 3 drones. Each robot has 6 wheels. Each drone has 2 fewer wheels than a robot. How many wheels are there in total?', 42), ('There are 12 dravins and 8 melkins. Each dravin has 4 eyes. Each melkin has twice as many eyes as a zorp. How many eyes are there in total?', None), ('There are 12 dravins. Each dravin has 4 eyes. There are twice as many melkins as dravins. Each melkin has 3 eyes. How many eyes are there in total?', 120), ('There are 10 tavins and 6 relnors. Each tavin has 4 legs. Each relnor has 2 more legs than a tavin. How many legs do the relnors have in total?', 36), ('There are 10 tavins and 6 relnors. Each tavin has 4 legs. Each relnor has 2 more legs than a tavin. How many legs do the tavins have in total?', 40), ('There are 4 creatures called zibs. Each zib has 3 horns. There are 5 birds. Each bird has 2 wings. How many horns do all the creatures have in total?', 12), ('Each melkin has 10 fewer eyes than a dravin. Each dravin has 4 eyes. There are 3 melkins. How many eyes are there?', None)]
c = [0, 0, 0]
for q, a in P:
    try:
        v, _ = Z.解(q)
    except Exception:
        v = None
    k = 1 if v is None else 0 if a is not None and F(str(v)) == F(a) else 2
    c[k] += 1
    if k:
        print('錯' if k == 2 else '棄', v, '標', a, '|', q[:120])
print({'對': c[0], '棄': c[1], '錯': c[2]})
