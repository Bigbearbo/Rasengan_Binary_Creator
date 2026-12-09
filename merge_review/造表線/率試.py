# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('Luke catches 2 fish every day for 30 days. How many fish does Luke have?', 60), ('Jamie earns $10 an hour. Jamie works 6 hours. How much money does Jamie earn?', 60), ('A factory produces 90 fridges per hour. How many fridges does the factory produce in 5 hours?', 450), ('A train travels 270 miles in 3 hours. How many miles does the train travel in 5 hours?', 450), ('Tom reads 20 pages a day. How many pages does Tom read in 7 days?', 140), ('Every day for 30 days Sam picks 4 apples. How many apples does Sam have?', 120), ('A farmer has 46 chickens. Each chicken gives 6 eggs a week. How many eggs does the farmer get in 8 weeks?', 2208), ('Ann saves $15 each week. How much money does Ann save in 4 weeks?', 60), ('Bo types 300 words in 5 minutes. How many words does Bo type in 20 minutes?', 1200), ('Cy walks 3 miles a day. How many miles does Cy walk in 2 weeks?', 42)]
if __name__ == '__main__':
    n = 0
    for q, a in 題:
        v, t = Z2.解(q)
        ok = v is not None and float(v) == a
        n += ok
        print('對' if ok else '棄' if v is None else '錯', v, a, '|', q[:70], '' if ok else '| ' + t.split(chr(10))[0][:80])
    print(n, '/', len(題))
