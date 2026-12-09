# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('Rita is 48 inches tall. Last year she grew 4 inches. This year she grew 2 inches. How tall is Rita now?', 54), ('The puppy weighs 12 pounds. It gained 3 pounds. How much does the puppy weigh now?', 15), ('Owen weighed 200 pounds. He lost 25 pounds. How much does Owen weigh?', 175), ("Lily's mom is 36 years old. Lily is 28 years younger than her mom. How old is Lily?", 8), ('Jack is 11. His sister Jill is 4 years younger than Jack. How old is Jill?', 7), ('Sam grew 5 inches. Now Sam is 65 inches tall. How tall was Sam at first?', 60), ('The plant was 10 centimeters tall. It grew 6 centimeters. The fern is 3 centimeters taller than the plant. How tall is the fern?', 19), ('Kara weighs 140 pounds. She gained 10 pounds. Then she lost 4 pounds. Dave weighs 20 pounds more than Kara. How much does Dave weigh?', 166), ("Ned's father is 3 times as old as Ned. Ned is 12 years old. How old is his father?", 36), ('Tess is 9 years old. Her brother is twice her age. How old is her brother?', 18), ('A sapling is 2 feet tall. It grows 3 feet. How tall is the sapling now?', 5), ('Uma is 30. Val is 6 years older than Uma. What is the sum of their ages?', 66)]
n = 棄 = 0
for q, a in 題:
    v, t = Z2.解(q)
    ok = v is not None and float(v) == a
    n += ok
    棄 += v is None
    print('對' if ok else '棄' if v is None else '錯', v, a, '|', q[:70], '' if ok else '| ' + t.split(chr(10))[0][:70])
print('對', n, '棄', 棄, '錯', len(題) - n - 棄, '/', len(題))
