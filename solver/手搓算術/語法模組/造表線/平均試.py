# -*- coding: utf-8 -*-
import os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
import 英文讀解_省略還原
import 造表2 as Z
題 = [('Three baskets contain 22, 31, and 34 apples. What is the average number of apples per basket?', '29'), ('Ivo made 34 stamps over two afternoons. What was the average number of stamps he made per afternoon?', '17'), ('Over 4 practice sessions, Beck scored an average of 18 points per session. How many points did he score across all 4 sessions?', '72'), ('Over three games, a team scored an average of 16 points per game. It scored 12 points in the first game and 17 points in the second game. How many points did it score in the third game?', '19'), ('Rhea practices the flute for 28 minutes on Saturday and 42 minutes on Sunday. What is her average practice time in minutes per day over the weekend?', '35'), ('Teo measured four reed stems. Their lengths were 18, 22, 25, and 27 centimeters. What was their average length in centimeters?', '23'), ('Three baskets contain 22, 31, and 34 apples. Then 2 apples are thrown away. What is the average number of apples per basket?', 'REFUSE'), ('Ivo made 34 stamps over two afternoons. He made 15 on the first afternoon. What was the average number of stamps he made per afternoon?', '17'), ('Tom scored 10 and 20 points in 2 games. He scored 30 points in a third game. What is his average score per game?', '20'), ('Over 4 days, Ann read an average of 10 pages per day. How many pages did she read on the last day?', 'REFUSE'), ('Five friends have an average of 8 marbles. One friend gives away 3 marbles. How many marbles do they have in total?', '37'), ("Runa's first three reading sessions averaged 19 minutes. Her next two sessions averaged 24 minutes. What was the average length in minutes of all five sessions?", '21'), ('A car drives 120 miles in 2 hours. What is its average speed in miles per hour?', '60'), ('Three jars hold 10, 20, and 30 beads. Each bead weighs 2 grams. What is the average number of beads per jar?', '20'), ('Mia scored 80, 90, and 100 on three tests. If she scores 70 on the next test, what is her average score per test?', '85'), ('Three baskets contain 22, 31, and 34 apples. What is the average number of apples per basket if the lowest basket is not counted?', '65/2'), ('Over 3 days, a shop sold an average of 20 mugs per day. It sold 25 mugs on the first day. How many mugs did it sell on the other days in total?', '35'), ('Four friends collected 12, 15, and 18 shells. What was the average number of shells per friend?', 'REFUSE')]
c = {'對': 0, '棄': 0, '錯': 0, '該拒而拒': 0}
for q, a in 題:
    try:
        v, t = Z.解(q)
    except Exception as e:
        v, t = (None, repr(e))
    if v is None:
        k = '該拒而拒' if a == 'REFUSE' else '棄'
    else:
        k = '對' if a != 'REFUSE' and F(str(v)) == F(a) else '錯'
    c[k] += 1
    if k == '錯' or '看' in sys.argv:
        print(k, v, '標', a, '|', q[:120])
print(c)
import 平均幹
import re
for 串, 期望 in [('-5, -2, -2 and 1', ['-5', '-2', '-2', '1']), ('59.5, -1.5 and 2', ['59.5', '-1.5', '2']), ('−2, 2 and 8', ['-2', '2', '8'])]:
    表, _ = 平均幹.寫(['The numbers are ' + 串 + '.', 'What is the mean?'])
    assert re.findall('量 q\\d+ = (\\S+)', 表) == 期望, 表
for 串 in ('1-5', '1–5', '5 - 2', 'minus 2', '- 3', '--2', 'A-5', 'negative two'):
    assert 平均幹.寫(['The numbers are ' + 串 + ', 2 and 8.', 'What is the mean?']) is None, 串
print('平均幹帶號數列 3、讓位 8 通過')
