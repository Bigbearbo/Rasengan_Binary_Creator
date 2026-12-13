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
P = [('Emma has $50. She almost spent $20 on a toy. How much money does Emma have?', 50), ('Tom has 12 apples. He decided not to give 4 apples to Ann. How many apples does Tom have?', 12), ('Tom has 12 apples. He did not give 4 apples to Ann. He gave 3 apples to Ben. How many apples does Tom have?', 9), ('Mia had 30 stickers. She nearly lost 6 stickers. Then she gave 5 stickers to Leo. How many stickers does Mia have left?', 25), ('Sam has $40. He decided not to buy a book for $15. How much money does Sam have left?', 40), ('Ann had 10 cookies. She never ate 2 cookies. How many cookies does Ann have?', 10), ('Tom has 12 apples. He gave 4 apples to Ann. How many apples does Tom have?', 8), ('Ann had 10 cookies. She did not eat 3 cookies. She ate the rest. How many cookies did Ann eat?', 7), ('Tom has 12 apples. He did not give 4 apples to Ann but gave 6 apples to Ben. How many apples does Tom have?', 6), ('Lily has 9 pens. She did not have 3 pencils. How many pens does Lily have?', None), ('Ben had 20 marbles. He almost lost all 20 marbles. How many marbles does Ben have?', 20), ('Kim has 15 stamps. She failed to sell 5 stamps. She sold the other 10 stamps. How many stamps does Kim have?', 5), ('Joe had 8 toys. He did not keep 3 toys. How many toys does Joe have?', 5), ("Eva has 14 beads. She doesn't need 4 beads. How many beads does Eva have?", 14), ("Max had 25 cards. He didn't lose 5 cards, he lost 8 cards. How many cards does Max have?", 17), ('Daniel has 90 dollars. He wants to buy a book for 25 dollars, but the store is closed. He buys food for 18 dollars instead. How much money does Daniel have left?', 72), ('Daniel has 90 dollars. He wants to buy a book for 25 dollars. He buys food for 18 dollars. How much money does Daniel have left?', 72), ('Daniel has 90 dollars. He wants to buy a book for 25 dollars. How much money will Daniel have left?', 65), ('Daniel has 90 dollars. He buys a book for 25 dollars. How much money does Daniel have left?', 65), ('Amy has 10 apples. She planned to give 3 apples to Bo. She gave 5 apples to Cy instead. How many apples does Amy have?', 5), ('Amy has $30. She buys a hat for $12 instead of a scarf for $20. How much money does Amy have left?', 18)]
c = [0, 0, 0]
for q, a in P:
    try:
        v, _ = Z.解(q)
    except Exception:
        v = None
    if v is None:
        k = 1
    elif a is not None and F(str(v)) == F(a):
        k = 0
    else:
        k = 2
    c[k] += 1
    if k == 2:
        print('錯', v, '標', a, '|', q)
print({'對': c[0], '棄': c[1], '錯': c[2]})
