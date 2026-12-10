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
P = [('Tom put 14 marbles in the blue box and 7 marbles in the red box. How many marbles are in the blue box?', 14), ('Tom put 14 marbles in the blue box and 7 marbles in the red box. How many marbles are in the red box?', 7), ('Tom put 14 marbles in the blue box and 7 marbles in the red box. How many marbles are in the box?', None), ('Tom put 14 marbles in the blue box and 7 marbles in the red box. Then he moved 3 marbles from the blue box to the red box. How many marbles are in the red box now?', 10), ('Tom put 14 marbles in the blue box and 7 marbles in the red box. Then he moved 3 marbles from the blue box to the red box. How many marbles are in the blue box now?', 11), ('Tom put 14 marbles in the blue box and 7 marbles in the red box. Then he took 3 marbles from the blue box. How many marbles are in the red box now?', 7), ('Tom put 14 marbles in the blue box and 7 marbles in the red box. Then he moved 3 marbles from the blue box to the green box. How many marbles are in the red box now?', 7), ('A bus has 48 passengers. At the first stop, 14 passengers get off and 6 passengers get on. At the second stop, half of the remaining passengers get off. How many passengers are left on the bus?', 20), ('A tank contains 300 liters of water. Water flows out at 10 liters per minute for 5 minutes. Then water flows into the tank at 8 liters per minute for 10 minutes. How much water is in the tank now?', 330), ('A bottle contains 750 milliliters of water. A jug contains 2 liters of water. All the water from the bottle is poured into the jug without spilling. How many milliliters of water are in the jug now?', 2750), ('A tank holds 200 liters of water. Water leaks out at 4 liters per minute for 10 minutes. How much water is left in the tank?', 160), ('A tank holds 200 liters of water. A pool holds 500 liters of water. Water flows out at 4 liters per minute for 10 minutes. How much water is left in the tank?', None), ('Tom has 3 liters of juice and 2 cups of juice. How much juice does Tom have?', None), ('A bottle contains 750 milliliters of water. A jug contains 2 liters of water. Half the water from the bottle is poured into the jug. How many milliliters of water are in the jug now?', 2375), ('A bottle contains 750 milliliters of water. All the water from the cup is poured into the bottle. How many milliliters of water are in the bottle now?', None), ('A tank contains 300 liters of water. Water flows at 10 liters per minute for 5 minutes. How much water is in the tank now?', None), ('A bus has 30 passengers. Half of the passengers get on. How many passengers are on the bus?', None)]
c = [0, 0, 0]
for q, a in P:
    try:
        v, _ = Z.解(q)
    except Exception:
        v = None
    k = 1 if v is None else 0 if a is not None and F(str(v)) == F(a) else 2
    c[k] += 1
    if k == 2:
        print('錯', v, '標', a, '|', q[:130])
print({'對': c[0], '棄': c[1], '錯': c[2]})
