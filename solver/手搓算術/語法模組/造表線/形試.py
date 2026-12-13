# -*- coding: utf-8 -*-
import os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get('語法模組') or os.path.dirname(HERE))
sys.path.insert(0, HERE)
import 英文讀解_省略還原, 造表2 as Z
題 = [('A rectangular rug is 9 feet long and 6 feet wide. What is its area in square feet?', 54), ('A rectangular rabbit pen is 14 meters long and 9 meters wide. What is the perimeter of the pen in meters?', 46), ('Mateo wants to put a border all the way around a rectangular noticeboard that is 17 decimeters long and 9 decimeters wide. How many decimeters of border does he need?', 52), ('A rectangular mat has an area of 108 square centimeters and a width of 9 centimeters. What is its perimeter in centimeters?', 42), ('A rectangular picnic area has a perimeter of 58 meters. Its length is 18 meters. What is its width in meters?', 11), ('A rectangular rug is 9 meters long and 6 meters wide. A platform covers a rectangular section of the rug that is 4 meters long and 2 meters wide. How many square meters of the rug are not covered by the platform?', 46), ('A rectangular tabletop is 14 decimeters long and 6 decimeters wide. A square mat with sides of 4 decimeters lies entirely on the tabletop. How many square decimeters of the tabletop are not covered by the mat?', 68), ("A rectangular noticeboard is 90 centimeters wide and 60 centimeters tall. A poster that is 50 centimeters wide and 40 centimeters tall lies flat entirely within the board's edges. How many square centimeters of the noticeboard are not covered by the poster?", 3400), ('The perimeter of a square game board is 36 inches. What is the area of the board in square inches?', 81), ('A rectangular rug is 9 feet long and 6 feet wide. What is its area in square meters?', None), ('A rectangular rug is 9 feet long and 6 feet wide. What is its perimeter in square feet?', None), ('A rectangular rug is 9 feet long and 6 feet wide. Carpet costs 3 dollars per square foot. What is its area in square feet?', None), ('A rectangular rug is 9 feet long and 6 feet wide. There are 3 such rugs. What is their total area in square feet?', None), ('A rectangular rug is 9 feet long and 6 feet wide. A rectangular mat is 4 feet long and 2 feet wide. How many square feet of rug are left?', None), ('A rectangular pen is 9 meters long and 600 centimeters wide. What is its perimeter in meters?', None), ('A rectangular garden is 9 meters long and 6 meters wide. How many meters of hose does Tom need?', None), ('A rectangular garden is 9 meters long and 6 meters wide. A fence goes around three sides. How many meters of fencing are needed?', None)]
c = {'對': 0, '棄': 0, '錯': 0}
for q, 金 in 題:
    try:
        v, _ = Z.解(q)
    except Exception:
        v = None
    if v is None:
        c['棄'] += 1
        記 = '棄' if 金 is not None else '該拒而拒'
    elif 金 is not None and F(v) == F(金):
        c['對'] += 1
        記 = '對'
    else:
        c['錯'] += 1
        記 = '錯'
    if 記 in ('錯', '棄') or '-v' in sys.argv:
        print(記, v, 金, '|', q[:120])
print(c)
