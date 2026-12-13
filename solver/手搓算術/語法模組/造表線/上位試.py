# -*- coding: utf-8 -*-
import os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get('語法模組') or os.path.dirname(HERE))
sys.path.insert(0, HERE)
import 英文讀解_省略還原, 造表2 as Z
題 = [('James buys 40 toy soldiers. He buys 20 toy cars. How many total toys does he buy?', 60), ('James buys twice as many toy soldiers as toy cars. He buys 20 toy cars. How many total toys does he buy?', 60), ('There are 43 dogs and 34 cats at the farm. How many pets are at the farm?', 77), ('Tom has 5 apples and 7 oranges. How many fruits does Tom have?', 12), ('Lola baked 13 mini cupcakes, 10 pop tarts, and 8 blueberry pies. How many pastries has Lola made altogether?', None), ('Tom has 5 apples and 7 marbles. How many fruits does Tom have?', 5), ('Tom has 5 apples. How many fruits does Tom have?', 5), ('Tom has 5 apples and 7 oranges. How many vegetables does Tom have?', None), ('Tom has 5 toy cars and 7 dolls. Ann has 3 toy cars. How many toys does Tom have?', 12), ('Tom has 5 quarters and 7 dimes. How many dollars does Tom have?', '39/20'), ('There are 45 children in a classroom. One-third of them are girls. How many boys are in the classroom?', 30), ('A class has 40 students. 25 percent of the students are boys. How many girls are in the class?', 30), ('There are 45 children in a classroom. One-third of them are tall. How many boys are in the classroom?', None), ('There are 45 children in a classroom. One-third of them are girls. How many teachers are in the classroom?', None), ('There were 133 people at a camp. There were 33 more boys than girls. How many girls were at the camp?', 50), ('There were 133 people at a camp. There were 33 more dogs than cats. How many cats were at the camp?', None), ('There were 133 people at a camp. There were 33 more boys than girls. There were 10 adults. How many girls were at the camp?', None)]
c = {'對': 0, '棄': 0, '錯': 0}
for q, 金 in 題:
    try:
        v, _ = Z.解(q)
    except Exception:
        v = None
    if v is None:
        c['棄'] += 1
        記 = '棄' if 金 is not None else '該拒而拒'
    elif 金 is not None and F(v) == F(金):
        c['對'] += 1
        記 = '對'
    else:
        c['錯'] += 1
        記 = '錯'
    if 記 in ('錯', '棄') or '-v' in sys.argv:
        print(記, v, 金, '|', q[:120])
print(c)
