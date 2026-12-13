# -*- coding: utf-8 -*-
import os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
import 英文讀解_省略還原
import 造表2 as Z
P = [('Salma divides 96 magnetic letters equally among 8 bins. How many letters go in each bin?', 12), ('Inez shares 96 felt patches equally among 8 campers, using all the patches. How many patches does each camper receive?', 12), ('Leena shares 84 seed packets equally among 6 garden clubs and gives away all the packets. How many seed packets does each club receive?', 14), ('Faye puts 108 seed packets into 12 baskets, with the same number in every basket and none left over. How many packets are in each basket?', 9), ('Minh shares 57 chestnuts equally among 3 bowls. All of the chestnuts go into the bowls. How many chestnuts does he put in each bowl?', 19), ('Odette puts 96 glass pebbles into 8 jars so that each jar gets the same number. How many pebbles go into each jar?', 12), ('Maren shares all 156 dried apricots equally among 13 snack bags. How many apricots go in each bag?', 12), ('Ansel pours all 108 cups of broth equally into 9 large containers. How many cups of broth go into each container?', 12), ('Ivo shares 72 apricots equally among 9 picnic bags, using all the apricots. How many go in each bag?', 8), ('Tom puts 12 apples into 3 baskets. How many apples are in each basket?', None), ('Alden shares 50 game tokens equally among 9 players. How many tokens does each player get?', None), ('Bryn shares 63 buttons equally among 9 students. Each student then gives 2 buttons back. How many buttons does each student have?', 5), ('Bryn shares 63 buttons equally among 9 students. How many buttons does each teacher get?', None), ('Bryn shares 63 buttons equally among 9 students. How many marbles does each student get?', None), ('Bryn shares 63 buttons equally among 9 students. How many students are there?', 9), ('Bryn has 70 buttons. She shares 63 buttons equally among 9 students. How many buttons does Bryn have left?', 7), ('Salma divides 96 letters equally among 8 bins. Then she adds 3 letters to each bin. How many letters are in each bin?', 15)]
c = [0, 0, 0]
for q, a in P:
    try:
        v, _ = Z.解(q)
    except Exception:
        v = None
    k = 1 if v is None else 0 if a is not None and F(str(v)) == F(a) else 2
    c[k] += 1
    if k:
        print('錯' if k == 2 else '棄', v, '標', a, '|', q[:120])
print({'對': c[0], '棄': c[1], '錯': c[2]})
