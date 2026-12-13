# -*- coding: utf-8 -*-
import os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get('語法模組') or os.path.dirname(HERE))
sys.path.insert(0, HERE)
import 英文讀解_省略還原, 造表2 as Z
題 = [('A ferry travels 48 kilometers in 4 hours at a steady speed. How many kilometers does it travel in 7 hours at that same speed?', 84), ('Kato walks 15 kilometers in 5 hours at a steady speed. How many kilometers does he walk in 2 hours at that same speed?', 6), ('A toy train travels 72 meters in 8 minutes at a constant speed. How many meters does it travel per minute?', 9), ('A laminator seals 156 cards in 12 minutes at a constant rate. How many cards does it seal per minute?', 13), ('An aquarium pump moves water at a steady rate. It moves 54 liters in 6 minutes. How many liters does it move in 14 minutes?', 126), ('Mei walks 42 meters each minute at a steady pace. How many minutes does she take to walk 294 meters?', 7), ('Suri cycles 36 kilometers at a steady speed of 12 kilometers per hour. She does not stop along the way. How many hours does the ride take?', 3), ('A ferry travels 84 kilometers at a steady speed of 21 kilometers per hour. What is the travel time in minutes?', 240), ('A conveyor belt moves at a steady rate of 7 meters per minute. How many minutes does a package on the belt take to travel 91 meters?', 13), ('A conveyor belt carries 18 parcels past a scanner each minute. At that rate, how many minutes will it take for 126 parcels to pass the scanner?', 7), ('A pump moves water into a pool at a constant rate of 16 liters per minute. How many minutes does it take to pump 96 liters into the pool?', 6), ('A ferry travels 48 kilometers in 4 hours at a steady speed. How many kilometers does it travel in 7 minutes at that same speed?', None), ('A ferry travels 48 kilometers in 4 hours at a steady speed. How many miles does it travel in 7 hours at that same speed?', None), ('A ferry travels 48 kilometers in 4 hours at a steady speed. Then it rests for 2 hours. How many kilometers does it travel in 7 hours at that same speed?', None), ('Mei walks 42 meters each minute at a steady pace. How many minutes does she take to walk 294 feet?', None), ('Mei walks 42 meters each minute and Ana walks 50 meters each minute. How many minutes does Mei take to walk 294 meters?', None), ('A ferry travels 84 kilometers at a steady speed of 21 kilometers per hour. What is the travel time in seconds?', None)]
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
