# -*- coding: utf-8 -*-
import os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get('語法模組') or os.path.dirname(HERE))
sys.path.insert(0, HERE)
import 英文讀解_省略還原, 造表2 as Z
題 = [('A strip of green fabric is 3 meters and 47 centimeters long. What is its total length in centimeters?', 347), ('A roll of mesh is 6 meters and 35 centimeters long. How long is it in centimeters?', 635), ('A length of ribbon measures 4 meters and 35 centimeters. What is its total length in centimeters?', 435), ('A walking trail is 6 kilometers and 240 meters long. What is its length in meters?', 6240), ('A sack contains 3 kilograms and 250 grams of birdseed. What is the total mass of the birdseed in grams?', 3250), ('A spool holds 6 meters and 45 centimeters of cord. What is the total length of the cord in centimeters?', 645), ('A box of modeling clay weighs 4 kilograms. A bag of modeling clay weighs 650 grams. What is their combined weight in grams?', 4650), ('A bag of potting soil has a mass of 3750 grams. What is its mass in grams?', 3750), ('A red banner is 345 centimeters long. A blue banner is 200 centimeters long. What is its length in centimeters?', None), ('A strip of fabric is 347 centimeters long. A strip of paper is 20 centimeters long. How long is the strip of fabric in centimeters?', None), ('A banner is 345 centimeters long. What is its width in centimeters?', None), ('A banner is 345 centimeters long. Tom cuts 45 centimeters off the banner. What is its length in centimeters?', 300), ('A rope is 5 meters long. What is its length in kilometers?', None), ('A ribbon that is 3 meters long is joined to a ribbon that is 45 centimeters long. What is their combined length in centimeters?', 345), ('A banner is 345 centimeters long. What is the total length of the rope in centimeters?', None), ('A spool holds 600 centimeters of cord and 45 centimeters of wire. What is the total length of the cord in centimeters?', 600), ('A trail is 6240 meters long. What is its length in kilometers and meters?', None)]
c = {'對': 0, '棄': 0, '錯': 0}
for q, 金 in 題:
    try:
        v, _ = Z.解(q)
    except Exception:
        v = None
    if v is None:
        c['棄' if True else ''] += 1
        記 = '棄' if 金 is not None else '該拒而拒'
    elif 金 is not None and F(v) == F(金):
        c['對'] += 1
        記 = '對'
    else:
        c['錯'] += 1
        記 = '錯'
    if 記 in ('錯',) or '-v' in sys.argv:
        print(記, v, 金, '|', q[:90])
print(c)
