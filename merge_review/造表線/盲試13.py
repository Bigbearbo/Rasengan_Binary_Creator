# -*- coding: utf-8 -*-
import sys, os, collections
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('Amy has 30 marbles. Ben won 6 marbles. How many marbles does Amy have?', 30), ('Cal has 12 cookies. Dee baked 8 cookies. How many cookies does Cal have?', 12), ('There are 25 cars in the lot. Eve washed 4 cars at home. How many cars are in the lot?', 25), ('Fay has 40 dollars. Gus spent 15 dollars. How many dollars does Fay have?', 40), ('Hal has 9 kites. Ivy gave 2 kites to Jo. How many kites does Hal have?', 9), ('There are 18 plates on the table. Kim put 5 plates in the cupboard. How many plates are on the table?', 18), ('Leo has 14 pencils. Leo gave 3 pencils to Mia. Ned gave Mia 2 pencils. How many pencils does Leo have?', 11), ('Olga has 22 stamps. Her brother collected 9 stamps. How many stamps does Olga have?', 22), ('Pat has 16 grapes. Pat ate 4 cherries. How many grapes does Pat have?', 16), ('There are 50 chairs in the hall. Quin carried 10 chairs to the gym from the storage room. How many chairs are in the hall?', 50), ('Rae has 7 dolls. Sam has 3 dolls. Sam lost 1 doll. How many dolls does Rae have?', 7), ('Tom has 20 beads. Uma took 5 beads from Val. How many beads does Tom have?', 20), ('Wes has 11 hats. Xia sold 4 hats. How many hats do Wes and Xia have in total?', None), ('Yan had 35 coins. Yan gave 10 coins to Zed. How many coins did Yan give?', 10)]
n = 棄 = 錯 = 0
for q, a in 題:
    v, t = Z2.解(q)
    if v is None:
        棄 += 1
        st = '棄'
    elif a is not None and float(v) == a:
        n += 1
        st = '對'
    else:
        錯 += 1
        st = '錯'
    print(st, v, a, '|', q[:80], '' if st == '對' else '| ' + t.split(chr(10))[0][:60])
print('對', n, '棄', 棄, '錯', 錯, '/', len(題))
