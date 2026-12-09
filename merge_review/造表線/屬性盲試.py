# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('Lena is 12 years old. Her brother Paul is 3 years younger than Lena. How old is Paul?', 9), ("Nora's grandmother is 5 times as old as Nora. Nora is 13 years old. How old is Nora's grandmother?", 65), ('Victor is 8 years older than Wendy. Wendy is 3 times as old as Xavier. Xavier is 6. How old is Victor?', 26), ('The sum of the ages of Olga and Pete is 50. Olga is 6 years older than Pete. How old is Pete?', 22), ('In 4 years, Quinn will be 20 years old. Ruth is half as old as Quinn. How old is Ruth?', 8), ('Five years ago, Sam was 30 years old. Tina is 2 years younger than Sam. How old is Tina now?', 33), ('Uma weighs 120 pounds. Vera weighs 15 pounds less than Uma. How much does Vera weigh?', 105), ('A tree is 12 feet tall. A pole is twice as tall as the tree. How tall is the pole?', 24), ('Yara is 40 years old. Zane is half her age. How old is Zane?', 20), ('Bob had some coins. He found 7 coins. He spent 4 coins. Bob now has 15 coins. How many coins did Bob have in the beginning?', 12)]
n = 0
for q, a in 題:
    v, t = Z2.解(q)
    ok = v is not None and float(v) == a
    n += ok
    print('對' if ok else '棄' if v is None else '錯', v, a, '|', q[:70], '' if ok else '| ' + t.split(chr(10))[0][:70])
print(n, '/', len(題))
