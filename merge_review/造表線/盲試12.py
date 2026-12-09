# -*- coding: utf-8 -*-
import sys, os, collections
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('代名', 'Lena has 18 beads. She gives 5 beads to Mona. Then she buys 10 beads. How many beads does Lena have?', 23), ('代名', 'Nick and Olga picked 30 berries. They ate 8 berries. How many berries are left?', 22), ('代名', 'The dog weighs 30 pounds. It gained 4 pounds. How much does the dog weigh now?', 34), ('代名', "Pia's brother is 12 years old. Pia is 3 years older than her brother. How old is Pia?", 15), ('代名', 'Quin has 20 cards. His sister has 6 more cards than him. How many cards does his sister have?', 26), ('代名', 'Rosa had 40 stamps. Her friend gave her 12 stamps. How many stamps does Rosa have now?', 52), ('代名', "Seth's mom is 40 years old. His dad is 2 years older than his mom. How old is his dad?", 42), ('其他', 'Tara bought 6 pens for $2 each. How much did Tara spend?', 12), ('其他', 'Each jar holds 15 candies. Uri has 4 jars. How many candies does Uri have?', 60), ('其他', 'Val has 9 red hats and 4 blue. How many hats does Val have in total?', 13), ('其他', 'There are 55 books on a shelf. Wes takes 12 books. Xia takes 8 books. How many books are left on the shelf?', 35), ('其他', 'Yan runs 4 miles a day. How many miles does Yan run in 5 days?', 20), ('其他', 'Zoe baked 18 muffins, ate 2, and gave 5 to her friend. How many muffins does Zoe have left?', 11), ('其他', 'Abe is 30 years old. Bea is half as old as Abe. How old is Bea?', 15)]
幹 = collections.defaultdict(lambda: [0, 0, 0])
for k, q, a in 題:
    v, t = Z2.解(q)
    ok = v is not None and float(v) == a
    幹[k][0 if ok else 1 if v is None else 2] += 1
    print('對' if ok else '棄' if v is None else '錯', v, a, '|', k, q[:64], '' if ok else '| ' + t.split(chr(10))[0][:64])
print({k: dict(zip(('對', '棄', '錯'), v)) for k, v in 幹.items()})
