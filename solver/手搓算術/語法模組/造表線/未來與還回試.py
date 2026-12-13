# -*- coding: utf-8 -*-
import os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get('語法模組') or os.path.dirname(HERE))
sys.path.insert(0, HERE)
import 英文讀解_省略還原, 造表2 as Z
題 = [('Tom has 20 marbles. He will give 5 marbles to Ann tomorrow. How many marbles does Tom have now?', 20), ('Tom has 20 marbles. He plans to give 5 marbles to Ann. How many marbles does Tom have now?', 20), ('Tom has 20 marbles. He shall give 5 marbles to Ann. How many marbles does Tom have now?', 20), ('Tom has 20 marbles. He is about to give 5 marbles to Ann. How many marbles does Tom have now?', 20), ('Tom has 20 marbles. Tomorrow he will buy 6 more marbles. How many marbles does Tom have now?', 20), ('Tom had 20 marbles. He lent 8 marbles to Ann. Ann gave them back. How many marbles does Tom have now?', 20), ('Tom had 20 marbles. He gave 8 marbles to Ann. Ann gave 3 back. How many marbles does Tom have now?', 15), ('Tom had 20 marbles. He gave 8 marbles to Ann, who will give 3 back next week. How many marbles does Tom have now?', 12), ('Mia has 15 stickers. She is going to give 4 stickers to Leo. How many stickers does Mia have now?', 15), ('Tom has 20 marbles. He will give 5 marbles to Ann tomorrow. How many marbles will Tom have after that?', 15), ('Tom had 20 marbles. He gave 8 marbles to Ann. How many marbles does Tom have now?', 12)]
c = {'對': 0, '棄': 0, '錯': 0}
for q, 金 in 題:
    try:
        v, t = Z.解(q)
    except Exception as e:
        v, t = (None, repr(e)[:60])
    k = '棄' if v is None else '對' if F(v) == F(金) else '錯'
    c[k] += 1
    if k == '錯' or '看' in sys.argv:
        print(k, v, '標', 金, '|', str(t).split('\n')[0][:60] if v is None else '', '|', q[:100])
print(c)
