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
P = [('Ann has 12 cookies. She gives 5 cookies to her mother. How many cookies does Ann have?', 7), ('Ann has 12 cookies. Her mother gives Ann 5 cookies. How many cookies does Ann have?', 17), ('Ann has 12 cookies. Her mother gives her 5 cookies. How many cookies does Ann have?', 17), ('Hanae had 48 bookmarks. Her aunt gave her 23 more bookmarks. How many bookmarks does Hanae have now?', 71), ('Ann has 12 cookies. She gets 5 cookies from her mother. How many cookies does Ann have?', 17), ('Ann has 12 cookies. Her brother Alan took 3 cookies. How many cookies does Ann have left?', 9), ('Phil had 50 quarters. His parents gave him 20 quarters. How many quarters does Phil have?', 70), ('Mary had $40. Her brother gave her $100. How much money does Mary have now?', 140), ('Tom has 9 pens. Ann has 8 pens. Tom gives 2 pens to his brother. Ann gives 3 pens to her brother. How many pens does Ann have?', 5), ('Tom has 9 pens. He gives 2 pens to his brother. His brother gives 1 pen to Tom. How many pens does Tom have?', 8), ('Ann has 12 cookies. She gives 5 cookies to her mother. How many cookies does her mother have?', 5), ("Ann has 12 cookies. She gives 5 cookies to her mother. How many cookies does Ann's mother have?", 5), ('Zora has 30 cards. Zora then gives 12 cards to her cousin. How many cards does Zora have?', 18), ('John had $80. He gave 3/8 of his money to his mother. How much money does John have left?', 50), ('Ren has 20 toy boats. He gives 14 toy boats to his cousins. How many toy boats does Ren have left?', 6), ('Sam has 10 marbles. His friend has 4 marbles. How many marbles do they have in total?', 14), ('Sam has 10 marbles. His friend has twice as many marbles as Sam. How many marbles does his friend have?', 20), ('Tom has 9 pens. Ann has 8 pens. Tom gives 2 pens to his brother. Ann gives 3 pens to her brother. How many pens does his brother have?', 2), ('Maya has 8 stickers. Sara has 5 stickers. Ben gives 3 stickers to her. How many stickers does Sara have?', None), ('Ann has 12 cookies. Bea has 4 cookies. Her mother gives her 5 cookies. How many cookies does Ann have?', None), ('Tom has 9 pens. His brother has 4 pens. His sister has 3 pens. How many pens does his brother have?', 4)]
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
