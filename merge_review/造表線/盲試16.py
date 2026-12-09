# -*- coding: utf-8 -*-
import sys, os, collections
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('主詞', 'The gardener planted 18 tulips and 7 roses. How many flowers did the gardener plant?', 25), ('主詞', 'A village had 80 huts. A hurricane destroyed 25 huts. How many huts does the village have left?', 55), ('主詞', 'The dentist saw 9 patients on Monday. She saw 6 patients on Tuesday. How many patients did the dentist see?', 15), ('主詞', 'Kim had 14 crayons. Her cousin took 5 crayons. How many crayons does Kim have left?', 9), ('主詞', 'There were 45 birds in the tree at first. 12 birds flew away. How many birds are in the tree?', 33), ('主詞', 'Lee is 140 cm tall. His sister is 15 cm taller. How tall is his sister?', 155), ('反例', 'Mo has 25 shells. A wave washed 6 crabs onto the beach. How many shells does Mo have?', 25), ('反例', 'A city has 90 bridges. A town has 20 bridges. An earthquake damaged 8 bridges. How many bridges does the city have?', 82), ('反例', 'Ned is 10 years old. Oz is 8 years old. Pia is 3 years older. How old is Pia?', 13), ('反例', 'The waiter has 12 plates. The cashier dropped 3 plates. How many plates does the waiter have?', 12), ('回歸', 'Quinn has 16 stamps and 3 times as many coins. How many coins does Quinn have?', 48), ('回歸', 'A shirt costs $15. Rex buys 4 shirts. How much does Rex spend?', 60), ('回歸', 'Sue had 50 beads. She used 18 beads and gave 7 beads to Tom. How many beads does Sue have left?', 25), ('回歸', 'Uma walks 3 miles every day. How many miles does Uma walk in 6 days?', 18)]
幹 = collections.defaultdict(lambda: [0, 0, 0])
for k, q, a in 題:
    v, t = Z2.解(q)
    ok = v is not None and float(v) == a
    幹[k][0 if ok else 1 if v is None else 2] += 1
    print('對' if ok else '棄' if v is None else '錯', v, a, '|', k, q[:66], '' if ok else '| ' + t.split(chr(10))[0][:60])
print({k: dict(zip(('對', '棄', '錯'), v)) for k, v in 幹.items()})
