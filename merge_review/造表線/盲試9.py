# -*- coding: utf-8 -*-
import sys, os, collections
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('堆', 'There are 45 candies in a bowl. Amy takes 10 candies. Bob takes 7 candies. Cy takes 3 candies. How many candies are left in the bowl?', 25), ('堆', 'Dad baked 36 cookies. His daughter took 8 cookies. His son took 6 cookies. How many cookies are left?', 22), ('堆', 'Eva had 28 pencils. Her friend borrowed 5 pencils. Her cousin borrowed 4 pencils. How many pencils does Eva have left?', 19), ('堆', 'Finn put 14 toys in a box. Gia put 9 toys in the box. Hal took 6 toys. How many toys are in the box?', 17), ('堆', 'There are 30 eggs in the fridge. Mom uses 4 eggs. Dad uses 6 eggs. How many eggs are left in the fridge?', 20), ('堆', 'Ida picked 16 flowers. Jay picked 11 flowers. They gave 7 flowers to their teacher. How many flowers are left?', 20), ('堆', 'A shelf has 52 books. Kit removes 12 books. Then Kit puts 5 books on the shelf. How many books are on the shelf?', 45), ('其他', 'Lia is 13 years old. Her dad is 3 times as old as Lia. How old is her dad?', 39), ('其他', 'Max bought 7 pens for $3 each. He paid with a $50 bill. How much change did Max get?', 29), ('其他', 'Nia has 6 bags with 5 apples in each bag. How many apples does Nia have?', 30), ('其他', 'Oz has 20 stickers. Pia has 8 more stickers than Oz. How many stickers do they have in total?', 48), ('其他', 'Each cake needs 3 eggs. Rae has 20 eggs. How many cakes can Rae make?', 6), ('其他', 'Sid ran 5 miles on Monday. He ran 7 miles on Tuesday. How many miles did Sid run?', 12), ('其他', 'Tom weighs 180 pounds. He lost 15 pounds. How much does Tom weigh now?', 165)]
幹 = collections.defaultdict(lambda: [0, 0, 0])
for k, q, a in 題:
    v, t = Z2.解(q)
    ok = v is not None and float(v) == a
    幹[k][0 if ok else 1 if v is None else 2] += 1
    print('對' if ok else '棄' if v is None else '錯', v, a, '|', k, q[:64], '' if ok else '| ' + t.split(chr(10))[0][:64])
print({k: dict(zip(('對', '棄', '錯'), v)) for k, v in 幹.items()})
