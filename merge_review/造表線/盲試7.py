# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('Pam has 5 boxes with 8 crayons in each box. How many crayons does Pam have?', 40), ('Quinn bought 3 packs of gum with 10 pieces in each pack. He chewed 4 pieces. How many pieces does Quinn have left?', 26), ('Rex has 4 jars with 25 coins in each jar. Sue has 6 jars with 10 coins in each jar. How many more coins does Rex have?', 40), ('A farmer has 7 crates, each containing 12 apples. How many apples does the farmer have?', 84), ('Tia has 9 bags of marbles. Each bag has 6 marbles. She gives 10 marbles to Uma. How many marbles does Tia have left?', 44), ('There are 3 shelves. The top shelf has 12 books. The middle shelf has twice as many books as the top shelf. The bottom shelf has 5 books. How many books are there in total?', 41), ('One carton holds 12 eggs. Val buys 4 cartons. How many eggs does Val have?', 48), ('Wade has 6 packs of cards with 9 cards in each pack. Xena has 50 cards. How many cards do they have altogether?', 104), ('Yuri filled 8 baskets with 15 peaches each. How many peaches did Yuri pick?', 120), ('Zoe has 2 boxes of pens with 12 pens in each box. Abe has 3 boxes of pens with 10 pens in each box. How many pens do they have in total?', 54), ('Each row has 9 seats. There are 11 rows in the hall. How many seats are in the hall?', 99), ('Ben has 5 packs of stickers. Each pack has 20 stickers. Ben gave 2 packs to Cal. How many stickers does Ben have?', 60)]
n = 棄 = 0
for q, a in 題:
    v, t = Z2.解(q)
    ok = v is not None and float(v) == a
    n += ok
    棄 += v is None
    print('對' if ok else '棄' if v is None else '錯', v, a, '|', q[:66], '' if ok else '| ' + t.split(chr(10))[0][:70])
print('對', n, '棄', 棄, '錯', len(題) - n - 棄, '/', len(題))
