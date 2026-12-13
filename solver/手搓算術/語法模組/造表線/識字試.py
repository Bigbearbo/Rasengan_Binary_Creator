# -*- coding: utf-8 -*-
import os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get('語法模組') or os.path.dirname(HERE))
sys.path.insert(0, HERE)
import 英文讀解_省略還原, 造表2 as Z
題 = [('A bin held 46 lanterns. Dorian added 17 lanterns. He removed 28 lanterns. How many lanterns are in the bin now?', 35), ("There were 46 paper lanterns in Dorian's cupboard. Another 17 were put in, and then 28 were taken out. How many paper lanterns remained in the cupboard?", 35), ("Suri's jump-rope inventory reads: 41 in the cabinet at opening, 29 delivered at noon, and 13 lent out in the afternoon. What was the number of jump ropes in the cabinet after the loans?", 57), ("A count of the wooden spools in Ansel's drawer showed 84. The count went down by 27 that morning and rose by 19 that afternoon. What was the final count?", 76), ('A supply cabinet held 92 notebooks. Anika took 27 out on Monday and 18 more on Tuesday. How many notebooks stayed in the cabinet?', 47), ('A tray held 34 clay beads. Idris added 18 beads to the tray, then moved 7 beads from the tray into a jar. How many beads were on the tray at the end?', 45), ('Kavi had 53 blank postcards. He mailed 18 of them, and his aunt gave him 24 more blank postcards. How many blank postcards does he have now?', 59), ('Salma divides 96 magnetic letters fairly among 8 bins. How many letters go in each bin?', 12), ('Salma shares 96 magnetic letters in equal shares among 8 bins. How many letters go in each bin?', 12), ('Salma hands out 96 magnetic letters evenly to 8 bins. How many letters go in each bin?', 12), ('Salma divides 96 magnetic letters among 8 bins. How many letters go in each bin?', None), ('A club needs to haul 58 children to a pond. Each van fits 8 children. What is the smallest number of vans the club needs?', 8), ('A club needs to bus 58 children to a pond. Each van can accommodate at most 8 children. What is the smallest number of vans the club needs?', 8), ('A club needs to juggle 58 children to a pond. Each van fits 8 children. What is the smallest number of vans the club needs?', None), ('A sketchbook costs $16. Una hands the vendor a $20 bill. How many dollars in change should she receive?', 4), ('Zuri bought a kite for 17 dollars and handed the barista a 20-dollar bill. How many dollars in change should Zuri get?', 3), ('Nell has 5 bags with 12 glass pebbles in each bag. She discards 18 pebbles and shares all the rest equally among 7 students. How many pebbles does each student get?', 6), ('A sketchbook costs $16. Una hands the dragon a $20 bill. How many dollars in change should she receive?', None), ('A bin held 46 lanterns. Dorian juggled 17 lanterns. How many lanterns are in the bin now?', None), ('A bin held 46 lanterns. Dorian added 17 lanterns. He removed 28 lanterns. How many lanterns were removed?', 28), ('There are 16 apples in the green crate. Rosa moves 7 apples from the green crate into the brown basket. How many apples are in the brown basket now?', None), ('Mary has 6 apples. Tom gives 4 apples to Mary. How many apples does Tom have left?', None), ('Lucy has 18 more stickers than Emma. Lucy gives 5 stickers to Emma. How many more stickers does Lucy have than Emma now?', None), ('A tray held 34 clay beads. Idris moved 7 beads from a box into a jar. How many beads were on the tray at the end?', None), ('A bin held 46 lanterns. Another bin held 20 lanterns. Dorian added 17 lanterns. How many lanterns are in the bin now?', None)]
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
        print(k, v, '標', 金, '|', str(t).split('\n')[0][:70] if v is None else '', '|', q[:100])
print(c)
