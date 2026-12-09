# -*- coding: utf-8 -*-
import sys, os, collections
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('率', 'Dan paints 4 fences a day. How many fences does Dan paint in 9 days?', 36), ('率', 'A machine makes 120 bolts in 4 minutes. How many bolts does the machine make in 10 minutes?', 300), ('率', 'Eve earns $18 per hour. She works 5 hours. How much money does Eve earn?', 90), ('率', 'Every week for 6 weeks Finn saves $25. How much money does Finn have?', 150), ('率', 'Gus has 12 cows. Each cow gives 5 liters of milk a day. How many liters of milk does Gus get in 3 days?', 180), ('率', 'Hana jogs 2 miles every morning. How many miles does Hana jog in 3 weeks?', 42), ('率', 'A bus drives 180 miles in 3 hours. How many miles does the bus drive in 7 hours?', 420), ('其他', 'Ivy has 50 beads. She gives 12 beads to Jo. How many beads does Ivy have left?', 38), ('其他', 'Kai is 9 years old. Lee is 4 years older than Kai. How old is Lee?', 13), ('其他', 'Mo bought 4 hats for $7 each. How much did Mo spend?', 28), ('其他', 'Each shelf holds 14 books. Nan has 6 shelves. How many books does Nan have?', 84), ('其他', 'There are 60 nuts in a jar. Oz takes 15 nuts. Pam takes 20 nuts. How many nuts are left in the jar?', 25), ('其他', 'Quin has 8 bags with 6 oranges in each bag. How many oranges does Quin have?', 48), ('其他', 'Ron has 30 cards. Sue has twice as many cards as Ron. How many cards do they have in total?', 90)]
幹 = collections.defaultdict(lambda: [0, 0, 0])
for k, q, a in 題:
    v, t = Z2.解(q)
    ok = v is not None and float(v) == a
    幹[k][0 if ok else 1 if v is None else 2] += 1
    print('對' if ok else '棄' if v is None else '錯', v, a, '|', k, q[:64], '' if ok else '| ' + t.split(chr(10))[0][:64])
print({k: dict(zip(('對', '棄', '錯'), v)) for k, v in 幹.items()})
