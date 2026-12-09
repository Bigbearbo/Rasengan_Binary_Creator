# -*- coding: utf-8 -*-
import sys, os, collections
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('each', 'A parking lot has 7 rows, with 12 cars in each row. How many cars are in the parking lot?', 84), ('each', 'Mona, Lee and Raj each have 9 stickers. How many stickers do they have in total?', 27), ('each', 'Gus has 50 coins. Gus gives 8 coins to each of his 3 nephews. How many coins does Gus have left?', 26), ('each', 'Ivy bought 5 packs that are 12 crayons each. How many crayons did Ivy buy?', 60), ('each', 'The 6 crates weigh 15 kilograms each. How many kilograms do the crates weigh in total?', 90), ('each', 'A hotel has 9 floors; each floor has 14 rooms. How many rooms does the hotel have?', 126), ('反例', 'Hal has 20 mints. Hal gives 3 mints each to his classmates. How many mints does Hal have left?', -1), ('反例', 'Jo and Kai have 5 kites each. Len has 2 kites. How many kites does Len have?', 2), ('反例', 'A barn has 4 stalls, with 3 horses in each stall. A shed has 10 tools. How many tools does the shed have?', 10), ('反例', 'Mae has 2 aunts and 3 uncles. Mae sends 4 cards to each of them. How many cards does Mae send?', 20), ('回歸', 'Ned had 45 stamps. He gave 12 stamps to Olga. How many stamps does Ned have left?', 33), ('回歸', 'Pia is 9 years old. Quin is 3 times as old as Pia. How old is Quin?', 27), ('回歸', 'A mug costs $7. Rosa buys 5 mugs. How much does Rosa spend?', 35), ('回歸', 'Tess has 14 red beads and 6 blue ones. How many beads does Tess have?', 20)]
幹 = collections.defaultdict(lambda: [0, 0, 0])
for k, q, a in 題:
    v, t = Z2.解(q)
    ok = v is not None and float(v) == a
    幹[k][0 if ok else 1 if v is None else 2] += 1
    print('對' if ok else '棄' if v is None else '錯', v, a, '|', k, q[:66], '' if ok else '| ' + t.split(chr(10))[0][:60])
print({k: dict(zip(('對', '棄', '錯'), v)) for k, v in 幹.items()})
