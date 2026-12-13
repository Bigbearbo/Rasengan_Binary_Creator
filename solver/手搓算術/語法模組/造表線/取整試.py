# -*- coding: utf-8 -*-
import os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get('語法模組') or os.path.dirname(HERE))
sys.path.insert(0, HERE)
import 英文讀解_省略還原, 造表2 as Z
題 = [('A club needs to take 58 children to a pond in one trip. Each van can carry at most 8 children, not counting the driver. What is the smallest number of vans the club needs?', 8), ('A music club needs to take 67 students to a concert in a single trip. Each van can carry at most 9 students. What is the fewest number of vans the club needs?', 8), ('All 67 campers need to ride to the nature center at the same time. Each van has room for 12 campers, not counting the driver. What is the fewest number of vans needed?', 6), ('A camp needs to take 53 children to a nature center in one trip. Each van has 8 seats for children. What is the smallest number of vans the camp needs?', 7), ('Inez has 89 chalk sticks. A full box holds 12 sticks. What is the greatest number of boxes she can fill completely?', 7), ('Ayla has 125 enamel pins to put on display boards. Each board can hold at most 20 pins. What is the fewest number of boards she needs to display all the pins?', 7), ('A field trip has 53 students. Each van can carry at most 8 students in addition to its driver. What is the fewest number of vans needed to carry all the students in one trip?', 7), ('A club needs to take 56 children to a pond in one trip. Each van can carry at most 8 children. What is the smallest number of vans the club needs?', 7), ('Inez has 96 chalk sticks. A full box holds 12 sticks. What is the greatest number of boxes she can fill completely?', 8), ('A club needs to take 58 children to a pond in one trip. Each van can carry at most 8 children. What is the smallest number of buses the club needs?', None), ('A club needs to take 58 children and 6 adults to a pond in one trip. Each van can carry at most 8 children. What is the smallest number of vans the club needs?', None), ('A club needs to take 58 children to a pond in one trip. Each van can carry at most 8 children. Each bus can carry at most 30 children. What is the smallest number of vans the club needs?', None), ('A club needs to take 58 children to a pond in two trips. Each van can carry at most 8 children. What is the smallest number of vans the club needs?', None), ('A club needs to take 58 children to a pond in one trip. Each van can carry at most 8 children. What is the smallest number of children in a van?', None)]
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
    if 記 == '錯' or '-v' in sys.argv:
        print(記, v, 金, '|', q[:110])
print(c)
