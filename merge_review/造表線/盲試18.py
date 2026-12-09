# -*- coding: utf-8 -*-
import sys, os, collections
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('時間', 'Rafa works 9 hours on Monday. Rafa works 6 hours on Tuesday. How many hours does Rafa work?', 15), ('時間', 'Wendy spent 25 minutes at the gym. Wendy spent 35 minutes at the pool. How many minutes did Wendy spend?', 60), ('時間', 'On Friday Carl practiced for 40 minutes. On Saturday Carl practiced for 55 minutes. How many minutes did Carl practice?', 95), ('時間', 'The first song is 3 minutes long. The second song is 4 minutes long. How many minutes are the songs in total?', 7), ('時間', 'An album has 12 tracks. Each track is 4 minutes long. How many minutes is the album?', 48), ('時間', 'Nora hiked for 2 hours and 15 minutes. How many minutes did Nora hike?', 135), ('反例', 'Peter reads 1 book in 18 hours. How many hours does Peter read?', 18), ('反例', 'A cougar sleeps for 4 hours. A zebra sleeps for 2 hours more. How many hours does the zebra sleep?', 6), ('反例', 'Otis swam for 30 minutes. Otis swam 12 laps. How many laps did Otis swim?', 12), ('反例', 'Pat drove for 3 hours. Pat drove for 20 minutes. How many minutes did Pat drive?', 200), ('回歸', 'Quin has 18 cards. Quin gives 5 cards to Rae. How many cards does Quin have left?', 13), ('回歸', 'A school has 8 classes, with 25 students in each class. How many students does the school have?', 200), ('回歸', 'Sol is 14 years old. His sister is 3 years younger. How old is his sister?', 11), ('回歸', 'Tia bought 4 notebooks for $3 each. How much did Tia spend?', 12)]
幹 = collections.defaultdict(lambda: [0, 0, 0])
for k, q, a in 題:
    v, t = Z2.解(q)
    ok = v is not None and float(v) == a
    幹[k][0 if ok else 1 if v is None else 2] += 1
    print('對' if ok else '棄' if v is None else '錯', v, a, '|', k, q[:66], '' if ok else '| ' + t.split(chr(10))[0][:60])
print({k: dict(zip(('對', '棄', '錯'), v)) for k, v in 幹.items()})
