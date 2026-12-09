# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('Ana baked 20 cookies. Ben baked 15 cookies. Ben ate 3 cookies. How many cookies are left?', 32), ('There are 50 marbles in a bag. Cal takes 12 marbles. Dee takes 9 marbles. How many marbles are left in the bag?', 29), ('Grandma made 24 muffins. Her grandson took 5 muffins. Her neighbor took 4 muffins. How many muffins are left?', 15), ('Eve put 30 books on a shelf. Fox put 12 books on the shelf. How many books are on the shelf?', 42), ('A tank has 80 liters of water. Gil adds 15 liters of water. Hana uses 20 liters of water. How many liters of water are in the tank?', 75), ('Ian picked 18 apples. Jo picked 22 apples. They put 10 apples into a pie. How many apples are left?', 30), ('There were 60 chairs in the hall. Workers removed 25 chairs. Then they added 10 chairs. How many chairs are in the hall now?', 45), ('Kim has 3 boxes of crayons with 8 crayons in each box. She used 5 crayons. How many crayons does Kim have left?', 19), ('Leo had 40 stamps. His sister took 6 stamps. His brother took 9 stamps. How many stamps does Leo have left?', 25), ('Mia poured 12 cups of juice into a pitcher. Ned poured 8 cups of juice into the pitcher. Olga drank 5 cups of juice. How many cups of juice are left in the pitcher?', 15), ('Pat collected 14 shells. Quin collected 9 shells. Pat gave 4 shells to Quin. How many shells does Quin have?', 13), ('There are 25 students on the bus. 8 students get off. 5 students get on. How many students are on the bus?', 22)]
n = 棄 = 0
for q, a in 題:
    v, t = Z2.解(q)
    ok = v is not None and float(v) == a
    n += ok
    棄 += v is None
    print('對' if ok else '棄' if v is None else '錯', v, a, '|', q[:66], '' if ok else '| ' + t.split(chr(10))[0][:70])
print('對', n, '棄', 棄, '錯', len(題) - n - 棄, '/', len(題))
