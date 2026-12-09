# -*- coding: utf-8 -*-
import os, sys
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, sys.argv[1])
os.chdir(sys.argv[1])
import 造表2 as Z2
題 = [('Tom travels 270 miles in 3 hours. How many miles does Tom travel in 5 hours?', 450), ('Ann produces 220 toys in a year. How many toys does Ann produce in 3 years?', 660), ('Every day for 30 days Tom picks 4 apples. How many apples does Tom pick?', 120), ('Each day Ann collects 10 shells. How many shells does Ann collect in 5 days?', 50), ('Ann produces 220 toys in a year. How many toys does Ann produce?', 220), ('Tom works 8 hours a day, 5 days a week. How many hours does Tom work in 3 weeks?', 120), ('Tom works 8 hours a day for 5 days a week. How many hours does Tom work in 2 weeks?', 80), ('Ann receives 60 letters and 20 packages per day. How many letters does Ann receive in 5 days?', None), ('Each chicken gives him 6 eggs a week. He has 4 chickens. How many eggs does he get in 2 weeks?', None), ('Tom has 12 cats and dogs. How many cats does Tom have?', None), ('Ann has 30 such postcards. Ann buys 5 more. How many postcards does Ann have?', 35), ('Her room is 12 feet by 10 feet. How many feet is her room?', None), ('An earthquake caused 4 buildings to collapse. How many buildings collapsed?', None), ('Each day Ben reads 5 pages. How many pages does Ben read in 4 days?', 20), ('Ann works at a shop. Her hourly pay rate is $10. How much money does Ann make in 5 hours?', 50), ('A case of water contains 24 bottles. Ann buys 3 cases of water. How many bottles does Ann have?', 72), ('A bushel of corn weighs 56 pounds. Tom has 3 bushels of corn. How many pounds does Tom have?', 168), ('Grandma orders 5 backpacks for each of her grandchildren. How many backpacks does Grandma order?', None), ('Sam buys 4 pens for each of his friends. How many pens does Sam buy?', None), ('The neighbor took 12 eggs. How many eggs did the neighbor take?', 12), ('A jealous king stole 3 jewels. The king stole 4 more jewels. How many jewels did the king steal?', 7)]
if __name__ == '__main__':
    n = 0
    for q, a in 題:
        try:
            v, t = Z2.解(q)
        except Exception as e:
            v, t = (None, 'EXC ' + repr(e)[:60])
        ok = v is None and a is None or (v is not None and a is not None and (float(v) == a))
        n += ok
        print('對' if ok else '錯', v, a, '|', q[:84], '|', t.split('\n')[0][:50] if v is None else '')
    print(n, '/', len(題))
