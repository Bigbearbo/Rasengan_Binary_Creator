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
P = [('Talia hung 39 pennants. Soren hung 16 more pennants than Talia, and Ivy hung 7 fewer than Soren. How many pennants did Ivy hang?', 48), ('Cleo picked 37 apricots, which was 8 fewer than Mina picked. How many apricots did Mina pick?', 45), ('Mei collected 39 pinecones, which is 18 fewer than Tova collected. How many pinecones did Tova collect?', 57), ('At the school concert, the front section has 46 seats, which is 17 fewer than the back section has. How many seats are in the back section?', 63), ('Della makes 48 paper rosettes, which is 13 fewer than Jun makes. How many paper rosettes does Jun make?', 61), ('Ana made 20 cards, which is 5 more than Ben made. How many cards did Ben make?', 15), ('Ana made 20 cards, which is 5 more than Ben made. How many cards did they make in total?', 35), ('Ana made 20 cards. Ben made 5 fewer cards than Cy. How many cards did Ben make?', None), ('Ana made 20 cards, which is 5 more than Ben made. Ben made 30 cards. How many cards did Ana make?', None), ('Ana has 20 cards, which is more than Ben has. How many cards does Ben have?', None), ('Ana made 20 cards. Ana made 5 fewer cards than Ben. Ben gave 3 cards to Cy. How many cards does Ben have left?', 22)]
c = [0, 0, 0]
for q, a in P:
    try:
        v, t = Z.解(q)
    except Exception as e:
        v, t = (None, repr(e))
    k = 1 if v is None else 0 if a is not None and F(str(v)) == F(a) else 2
    c[k] += 1
    if k == 2 or (k == 1 and len(sys.argv) > 1 and (a is not None)):
        print('錯' if k == 2 else '拒', v, '標', a, '|', q[:110], '|', str(t).split('\n')[0][:70])
print({'對': c[0], '棄': c[1], '錯': c[2]})
