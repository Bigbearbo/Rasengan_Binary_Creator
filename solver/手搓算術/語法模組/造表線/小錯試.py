# -*- coding: utf-8 -*-
import os, sys
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, sys.argv[1])
os.chdir(sys.argv[1])
import 造表2 as Z2
題 = [('Peter buys 4 mugs. They cost $3 each. How much did Peter spend?', 12), ('Ann has $50. She buys 3 books. They cost $8 each. How much money does Ann have left?', 26), ("Tom's dog has 4 toys. Tom has 6 toys. How many toys does Tom have?", None), ("Mia's sister has 8 stickers. Mia has 5 stickers. How many stickers does Mia have?", None), ('Ann receives 60 letters and 20 packages per day. How many letters does Ann receive in 5 days?', None), ('Tom makes $12 per hour. How much money does Tom make in 5 hours?', 60), ('Mia can chop 12 eggplants in a day. How many eggplants does Mia chop in 3 days?', 36), ('Leo can read 30 pages in a day. How many pages does Leo read in 4 days?', 120), ('Ben has $20. He buys 8 small ones and leaves with $1 in change. How much did Ben spend?', None), ('Ann has $30. She buys 2 hats for $5 each and leaves with $20. How much did Ann spend?', None), ('Stacy has 100 problems. Stacy assigns 45 problems. How many problems does Stacy have left?', None), ('Martin has 10 bells. Martin is casting 3 bells. How many bells does Martin have left?', None)]
if __name__ == '__main__':
    n = 0
    for q, a in 題:
        try:
            v, t = Z2.解(q)
        except Exception as e:
            v, t = (None, 'EXC ' + repr(e)[:60])
        ok = v is None and a is None or (v is not None and a is not None and (float(v) == a))
        n += ok
        print('對' if ok else '錯', v, a, '|', q[:80], '|', t.split('\n')[0][:50] if v is None else '')
    print(n, '/', len(題))
