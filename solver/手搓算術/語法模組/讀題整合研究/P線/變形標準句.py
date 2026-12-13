# -*- coding: utf-8 -*-
import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent.parent
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', MOD / '讀題整合研究', MOD / '分層', MOD / '正版卡' / '老實卡', Path('__internal__/團隊系統')):
    sys.path.insert(0, str(p))
from 排程守門 import 守門
守門('P七', '變形標準句 開關各一次', mb=900, 分=15)
import 考v2_程式讀題 as X
題們 = [('Chenny has $50. Chenny bought 9 plates at $2 each. How much money does Chenny have left?', 32), ('Bruno has $80. Bruno bought 12 plates at $3 each. How much money does Bruno have left?', 44), ('Mei has $40. Mei bought 7 mugs at $4 each. How much money does Mei have left?', 12), ('Jonah has $30. Jonah bought 6 pineapples for $3 each. How much money does Jonah have left?', 12), ('Priya has $100. Priya bought 5 pizzas that cost $7 each. How much money does Priya have left?', 65), ('Sam has $10. She buys 5 candy bars for 2 dimes each. How much money does she have left?', 9), ('Sam has $10. Sam bought 4 lollipops for 25 cents each. How much money does Sam have left?', 9), ('Sam has $10. Sam bought 3 candies for 50 cents. How much money does Sam have left?', None), ('John has $100. John buys 3 t-shirts that cost $20 each. How much money does John have left?', 40), ('Tom has $50. Tom bought 5 apples for $10. How much money does Tom have left?', None), ('Tom has 10 apples. Tom bought apples at $2 each. How many apples does Tom have now?', None), ('Anna knows that each dress takes 4 square meters of fabric and 3 hours to make. Anna made 5 dresses. How many hours did Anna spend?', 15), ('Anna knows that each dress takes 4 square meters of fabric and 3 hours to make. Anna made 5 dresses. How many square meters of fabric did Anna use?', 20), ('Omar knows that each chair takes 6 square feet of wood and 2 hours to make. Omar made 7 chairs. How many hours did Omar spend?', 14), ('Lena knows that each cake takes 3 cups of flour and 2 hours to bake. Lena made 8 cakes. How many cups of flour did Lena use?', 24), ('Each cake requires 3 cups of flour and 2 hours to bake. Lena made 8 cakes. How many hours did Lena spend?', 16), ('Each box needs three pieces of tape. Sam has 9 boxes. How many pieces of tape does Sam need?', 27), ('There are 20 apples in a pile. Each of the 4 boys takes 3 apples from the pile. How many apples are left?', None), ('Tom has 10 apples. Tom takes 3 apples from Ann. How many apples does Tom have now?', None), ('John has 87 cards. He decides to throw 34 of the cards in the trash. How many cards does John have left?', 53), ('Brenda picked 80 peaches. Brenda has to throw 15 away for being too small. How many peaches does Brenda have left?', 65), ('Mei has 45 stickers. Mei threw 12 away. How many stickers does Mei have left?', 33), ('Omar has 60 coins. He throws 25 of the coins away. How many coins does Omar have left?', 35), ('Tom has 10 balls. Tom threw 3 balls to Ann. How many balls does Tom have now?', None), ('Tom has 10 balls. Tom threw 3 balls at the wall. How many balls does Tom have now?', None)]
out = []
for arm in ('0', '1'):
    os.environ['標準句規則'] = arm
    res = []
    for q, g in 題們:
        try:
            r = X.主線(q)
        except Exception as e:
            r = {'status': 'error', 'value': None}
        res.append((r.get('status'), r.get('value')))
    out.append(res)
for (q, g), a, b in zip(題們, out[0], out[1]):
    print('關=%s 開=%s 期望=%s %s | %s' % (a[1], b[1], g, '' if a == b else '<<差>>', q[:100]))
