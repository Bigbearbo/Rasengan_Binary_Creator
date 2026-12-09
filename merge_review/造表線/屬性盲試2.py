# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('The oak tree is 30 feet tall. The pine tree is 12 feet taller than the oak tree. How tall is the pine tree?', 42), ('A rope is 18 meters long. A cable is 3 times as long as the rope. How long is the cable?', 54), ('The dog weighs 40 pounds. The cat weighs 28 pounds less than the dog. How much does the cat weigh?', 12), ('My uncle is 45 years old. My aunt is 4 years younger than my uncle. How old is my aunt?', 41), ('Her sister Kim is 9 years old. Dana is twice as old as Kim. How old is Dana?', 18), ('The tower is 4 times as tall as the house. The house is 25 feet tall. How tall is the tower?', 100), ('Greg is 50 years old. Hana is half his age. Ivan is 5 years older than Hana. How old is Ivan?', 30), ('In 3 years, the puppy will be 5 years old. The kitten is 1 year younger than the puppy. How old is the kitten?', 1), ('The red box weighs 6 kilograms. The blue box is twice as heavy as the red box. What is their combined weight?', 18), ('A fence is 40 feet long. A wall is 15 feet shorter than the fence. How long is the wall?', 25)]
n = 0
for q, a in 題:
    v, t = Z2.解(q)
    ok = v is not None and float(v) == a
    n += ok
    print('對' if ok else '棄' if v is None else '錯', v, a, '|', q[:70], '' if ok else '| ' + t.split(chr(10))[0][:70])
print(n, '/', len(題))
