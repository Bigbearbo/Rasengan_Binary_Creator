# -*- coding: utf-8 -*-
import sys, os, collections
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('物名', 'Nora owns 14 hardcover books and 9 e-books. How many books does Nora own?', 23), ('物名', 'A shop has 6 crates of oranges. Each crate holds 20 oranges. How many oranges does the shop have?', 120), ('物名', 'Omar collected 35 Pokemon cards and 12 baseball cards. How many cards did Omar collect?', 47), ('物名', 'Tina has 8 large jars and 5 small ones. How many jars does Tina have?', 13), ('物名', 'Greg bought 3 DVDs and 4 CDs. Each DVD costs $10 and each CD costs $5. How much did Greg spend?', 50), ('物名', 'A farmer picked 40 pounds of cherries. He sold 15 pounds of cherries. How many pounds of cherries does the farmer have left?', 25), ('反例', 'Mia has 12 cats and dogs. 5 of them are cats. How many dogs does Mia have?', 7), ('反例', 'A rug is 4 feet by 6 feet. What is the area of the rug?', 24), ('反例', "Leo has 9 marbles. His sister has 2 weeks' worth of chores. How many marbles does Leo have?", 9), ('反例', 'Pam has 10 stickers. Kim lives 3 floors above Pam. How many stickers does Pam have?', 10), ('回歸', 'Sam is 12 years old. His brother is 4 years older. How old is his brother?', 16), ('回歸', 'Ivy had 30 beads. She gave 8 beads to Lou. How many beads does Ivy have left?', 22), ('回歸', 'A pen costs $2. Dan buys 6 pens. How much does Dan pay?', 12), ('回歸', 'Ray reads 15 pages a day. How many pages does Ray read in 4 days?', 60)]
幹 = collections.defaultdict(lambda: [0, 0, 0])
for k, q, a in 題:
    v, t = Z2.解(q)
    ok = v is not None and float(v) == a
    幹[k][0 if ok else 1 if v is None else 2] += 1
    print('對' if ok else '棄' if v is None else '錯', v, a, '|', k, q[:66], '' if ok else '| ' + t.split(chr(10))[0][:60])
print({k: dict(zip(('對', '棄', '錯'), v)) for k, v in 幹.items()})
