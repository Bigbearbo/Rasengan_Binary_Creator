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
P = [('Tom had some marbles. He found 5 more marbles. How many marbles does Tom have now?', None), ('Tom had some marbles. He found 5 marbles. How many marbles did Tom find?', 5), ('A baker puts 14 cookies on a plate and gives a few cookies to a friend. How many cookies are left on the plate?', None), ('Tom has 12 apples. He gives some apples to Ann. How many apples does Tom have?', None), ('Tom has 12 apples. He gives some apples to Ann. Then he buys 5 apples. How many apples did Tom buy?', 5), ('Lisa has 12 pencils. She lost some pencils. Now she has 7 pencils. How many pencils did Lisa lose?', 5), ('A jar contained a number of buttons, and a tailor dropped 8 more buttons into the jar. How many buttons are in the jar?', None), ('Tom had 9 marbles. He found 6 marbles. Now he has 20 marbles. How many marbles does Tom have?', None), ('Mia had some stickers. She gave 4 stickers to Leo. Now she has 10 stickers. How many stickers did Mia have at first?', 14), ('Lisa has 12 pencils. She lost 5 pencils. Now she has 7 pencils. How many pencils does Lisa have now?', 7), ('Lisa has 12 pencils. She lost some pencils. Now she has 7 pencils. How many pencils does Lisa have now?', 7), ('Ana had 20 stickers. She gave several stickers to Ben. She has 8 stickers left. How many stickers did Ana give to Ben?', 12), ('Ben has 30 cards. He gives some cards to Al. He has 18 cards left. How many cards did Ben give to Al?', 12), ('Sam buys some pens for $2 each. He pays $10. How many pens does Sam buy?', 5), ('Ann has 6 red pens. She has 4 blue pens. How many pens does Ann have?', 10), ('Joe had 15 coins. He spent 5 coins. He has 3 pockets. How many coins does Joe have?', 10)]
c = [0, 0, 0]
for q, a in P:
    try:
        v, _ = Z.解(q)
    except Exception:
        v = None
    k = 1 if v is None else 0 if a is not None and F(str(v)) == F(a) else 2
    c[k] += 1
    if k == 2:
        print('錯', v, '標', a, '|', q)
print({'對': c[0], '棄': c[1], '錯': c[2]})
