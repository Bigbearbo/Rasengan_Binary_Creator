# -*- coding: utf-8 -*-
import sys, os, collections
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('指回', 'A farm has 14 cows and three times as many sheep. How many sheep does the farm have?', 42), ('指回', 'Lia has 9 red beads and the same number of blue beads. How many beads does Lia have in total?', 18), ('指回', 'Max has 16 marbles. Ned has half as many. How many marbles does Ned have?', 8), ('指回', 'A shop has 30 chairs and twice as many tables. How many tables does the shop have?', 60), ('指回', 'Ola picked 12 apples. Pam picked 4 times as many. How many apples did Pam pick?', 48), ('反例', 'Quin has 25 stickers. Rae found 7 stickers. How many stickers does Quin have?', 25), ('反例', 'There are 60 books in the library. Sam donated 15 books to the school. How many books are in the library?', 60), ('反例', 'Tia has 18 pens. Tia has 6 pencils and twice as many erasers. How many pens does Tia have?', 18), ('反例', 'Uma has 10 dolls. Val gave Wes 3 dolls. How many dolls does Uma have?', 10), ('反例', 'Xia has 8 liters of milk. Xia poured 2 liters of water into a pot. How many liters of milk does Xia have?', 8), ('回歸', 'Yan is 12 years old. Zed is 5 years older than Yan. How old is Zed?', 17), ('回歸', 'Amy bought 3 bags for $8 each. How much did Amy spend?', 24), ('回歸', 'There are 70 pens in a box. Ben takes 20 pens. Cal takes 15 pens. How many pens are left in the box?', 35), ('回歸', 'Dee baked 20 pies, sold 6, and gave 4 to her mom. How many pies does Dee have left?', 10)]
幹 = collections.defaultdict(lambda: [0, 0, 0])
for k, q, a in 題:
    v, t = Z2.解(q)
    ok = v is not None and float(v) == a
    幹[k][0 if ok else 1 if v is None else 2] += 1
    print('對' if ok else '棄' if v is None else '錯', v, a, '|', k, q[:66], '' if ok else '| ' + t.split(chr(10))[0][:60])
print({k: dict(zip(('對', '棄', '錯'), v)) for k, v in 幹.items()})
