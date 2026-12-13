# -*- coding: utf-8 -*-
import os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get('語法模組') or os.path.dirname(HERE))
sys.path.insert(0, HERE)
import 英文讀解_省略還原, 造表2 as Z
題 = [('A puppet show starts at 10:35 a.m. and ends at 11:12 a.m. How many minutes does the show last?', 37), ('A puppet show starts at 2:15 p.m. and ends at 2:50 p.m. How many minutes does the show last?', 35), ('A pottery workshop started at 9:35 a.m. and ended at 11:10 a.m. How many minutes passed between the start and the end of the workshop?', 95), ('Wells starts a weaving lesson at 2:35 p.m. and finishes it at 3:20 p.m. How many minutes does the lesson last?', 45), ('A pottery class starts at 2:18 p.m. and ends at 2:56 p.m. How many minutes long is the class?', 38), ('A hike starts at 11:40 a.m. and ends at 1:15 p.m. How many minutes does the hike last?', 95), ('A puppet show starts at 10:35 a.m. and ends at 11:12 a.m. with a 5-minute break. How many minutes does the show last?', None), ('A puppet show starts at 10:35 and ends at 11:12. How many minutes does the show last?', None), ('A puppet show starts at 11:35 p.m. and ends at 1:12 a.m. How many minutes does the show last?', None), ('A puppet show starts at 10:35 a.m. and ends at 12:12 p.m. How many minutes does the show last?', None), ('A puppet show starts at 10:35 a.m. and ends at 11:12 a.m. How many minutes before noon does the show end?', None), ('A puppet show starts at 10:35 a.m. and ends at 11:12 a.m. How many hours does the show last?', None), ('A puppet show ends at 11:12 a.m. It started 40 minutes earlier. How many minutes after 10:00 a.m. did it start?', None)]
c = {'對': 0, '棄': 0, '錯': 0, '該拒而拒': 0}
for q, 金 in 題:
    try:
        v, t = Z.解(q)
    except Exception as e:
        v, t = (None, repr(e)[:60])
    if v is None:
        k = '該拒而拒' if 金 is None else '棄'
    elif 金 is not None and F(v) == F(金):
        k = '對'
    else:
        k = '錯'
    c[k] += 1
    if k in ('錯', '棄') or '看' in sys.argv:
        print(k, v, '標', 金, '|', str(t).split('\n')[0][:60] if v is None else '', '|', q[:90])
print(c)
