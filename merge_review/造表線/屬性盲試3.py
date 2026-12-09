# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('The giraffe is 16 feet tall. The elephant is 6 feet shorter than the giraffe. How tall is the elephant?', 10), ('A watermelon weighs 9 pounds. A pumpkin weighs 3 times as much as the watermelon. How much does the pumpkin weigh?', 27), ("Carl's dad is 42 years old. Carl is 30 years younger than his dad. How old is Carl?", 12), ('The river is 120 miles long. The canal is half as long as the river. How long is the canal?', 60), ('Mia is 14. Her cousin Noah is 5 years older than Mia. How old is Noah?', 19), ('Two years ago, the horse was 7 years old. The donkey is 3 years older than the horse. How old is the donkey?', 12), ('The total of their ages is 60. Pam is twice as old as Ray. How old is Ray?', 20), ('The bookshelf is 72 inches tall. The desk is 42 inches shorter than the bookshelf. The lamp is 20 inches taller than the desk. How tall is the lamp?', 50), ('Eva weighs 55 kilograms. Her father weighs 30 kilograms more than Eva. What is their combined weight?', 140), ('In 10 years, Leo will be 3 times as old as Max is now. Max is 9 years old. How old is Leo?', 17), ('The blue ribbon is 15 inches long. The red ribbon is 4 inches longer than the blue ribbon. How long is the red ribbon?', 19), ('Grandpa is 80 years old. Dad is half his age. Tim is 30 years younger than Dad. How old will Tim be in 6 years?', 16)]
n = 棄 = 0
for q, a in 題:
    v, t = Z2.解(q)
    ok = v is not None and float(v) == a
    n += ok
    棄 += v is None
    print('對' if ok else '棄' if v is None else '錯', v, a, '|', q[:70], '' if ok else '| ' + t.split(chr(10))[0][:70])
print('對', n, '棄', 棄, '錯', len(題) - n - 棄, '/', len(題))
