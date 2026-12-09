# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('Caitlin has 120 beads. Each bracelet uses 12 beads. How many bracelets can Caitlin make?', 10), ('It takes 3 lemons to make a pie. Rosa has 24 lemons. How many pies can Rosa bake?', 8), ('Bruce has 5 sacks. Bruce can make 15 batches using a sack. How many batches can Bruce make?', 75), ('A farm has 8 dandelions. Each dandelion produces 300 seeds. How many seeds are there?', 2400), ('Mary has 30 eggs. Each cake needs 4 eggs. How many cakes can Mary make?', 7), ('Tomas ate 2 pounds of fudge. Katya ate 3 pounds of fudge. How many pounds of fudge did they eat in total?', 5), ('Sara read 30 pages on Monday. She read 45 pages on Tuesday. How many pages did Sara read?', 75), ('Ken has 10 apples. He ate 3 apples. How many apples does Ken have left?', 7), ('Mia walked 4 miles. Leo walked 3 more miles than Mia. How many miles did Leo walk?', 7), ('Sara read 30 pages. How many pages does Sara have?', None)]
if __name__ == '__main__':
    n = 0
    for q, a in 題:
        v, t = Z2.解(q)
        ok = v is None and a is None or (v is not None and a is not None and (float(v) == a))
        n += ok
        print('對' if ok else '錯', v, a, '|', q[:70])
    print(n, '/', len(題))
