# -*- coding: utf-8 -*-
import sys, os, collections
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('無', 'Wes has 32 cards. He gives 7 cards to his friend. How many cards does Wes have left?', 25), ('無', 'There are 18 ducks in the pond. 6 more ducks arrive. How many ducks are in the pond now?', 24), ('無', 'Xia has 9 dolls. Yan has 4 times as many dolls as Xia. How many dolls do they have in total?', 45), ('無', 'Zed buys 6 pencils for $2 each. How much did Zed spend?', 12), ('無', 'Each tray holds 8 cupcakes. Ada has 5 trays. How many cupcakes does Ada have?', 40), ('無', 'Bo is 20 years old. Cy is 6 years younger than Bo. How old is Cy?', 14), ('無', 'Dee read 25 pages on Monday. She read 30 pages on Tuesday. How many pages did Dee read?', 55), ('干擾', 'Eli has 15 pens. Fay has 40 erasers. Eli buys 5 pens. How many pens does Eli have?', 20), ('干擾', 'There are 30 apples in a basket. There are 12 chairs in the room. Gus takes 8 apples from the basket. How many apples are in the basket?', 22), ('干擾', 'Hal is 35 years old. Ivy is 5 years older than Hal. Jon is 60 years old. How old is Ivy?', 40), ('干擾', 'Kai bought 4 books for $10 each. Kai is 12 years old. How much did Kai spend?', 40), ('干擾', 'Each bag holds 6 oranges. Lou has 3 bags. Lou also has 10 stamps. How many oranges does Lou have?', 18), ('干擾', 'Moe weighs 150 pounds. Ned weighs 20 pounds less than Moe. Moe is 70 inches tall. How much does Ned weigh?', 130), ('干擾', 'Ola has 50 beads. She lost 8 beads. Her sister has 100 beads. How many beads does Ola have left?', 42)]
幹 = collections.defaultdict(lambda: [0, 0, 0])
for k, q, a in 題:
    v, t = Z2.解(q)
    ok = v is not None and float(v) == a
    幹[k][0 if ok else 1 if v is None else 2] += 1
    print('對' if ok else '棄' if v is None else '錯', v, a, '|', k, q[:66], '' if ok else '| ' + t.split(chr(10))[0][:60])
print({k: dict(zip(('對', '棄', '錯'), v)) for k, v in 幹.items()})
