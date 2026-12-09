# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('a', 'Tom, Ann and Bo have 4 pens each. How many pens do they have in total?', 12), ('a', 'The 5 boxes weigh 3 pounds each. How many pounds do the boxes weigh in total?', 15), ('a', 'Sydney sends 5 texts each to Allison and Brittney. How many texts does Sydney send?', 10), ('a', 'Nat has 11 tickets. Nat gives 2 tickets each to his 3 friends. How many tickets does Nat have left?', 5), ('a', 'Nat has 11 tickets. Nat gives 2 tickets each to his best friends. How many tickets does Nat have left?', None), ('b', 'Ria has 40 candies. Ria gives 6 candies to each of her 4 cousins. How many candies does Ria have left?', 16), ('b', 'Lou has 3 kids. Lou gives 15 stickers to each of them. How many stickers does Lou give?', 45), ('b', 'Zack gave each of his 3 friends 20 marbles. How many marbles did Zack give?', 60), ('c', 'There are 10 cars, each with 4 wheels. How many wheels are there?', 40), ('c', 'A shelf holds 6 jars, each containing 25 beans. How many beans are on the shelf?', 150), ('d', 'A store has 30 customers. Each customer only makes 2 purchases. How many purchases are made?', 60), ('d', 'A farm has 8 hens. Each hen usually lays 3 eggs. How many eggs do the hens lay?', 24), ('e', 'A show has 4 seasons. Each season has 20 episodes. How many episodes does the show have?', 80), ('e', '4 seasons had 20 episodes each. How many episodes are there in total?', 80), ('a', 'The 3 shirts cost $12 each. How much do the shirts cost in total?', 36)]
if __name__ == '__main__':
    c = [0, 0, 0]
    for k, q, a in 題:
        v, t = Z2.解(q)
        ok = v is None and a is None or (v is not None and a is not None and (float(v) == a))
        c[0 if ok else 1 if v is None else 2] += 1
        print('對' if ok else '棄' if v is None else '錯', v, a, '|', k, q[:70], '' if ok else '| ' + t.split(chr(10))[0][:60])
    print('對', c[0], '棄', c[1], '錯', c[2], '/', len(題))
