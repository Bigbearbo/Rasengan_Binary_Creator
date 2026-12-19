# -*- coding: utf-8 -*-
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
try:
    import 補丁
except Exception:
    pass
import 省略還原 as U, 英文讀解_省略還原 as Mn
import 題文正規
P = [('Tom paid $3 for a pen. Then he paid 2 more.', ['2 more pen'], []), ('Ann bought 2 dozen eggs. She broke 3.', ['3 dozen', '3 dollars'], ['3 eggs']), ('Mia has 30 stamps. She sold 20 of her coins. 10 are copper.', ['10 stamps'], []), ('He packed 4 small boxes, 2 large, and 3 bags.', ['2 large bags'], []), ('She picked 6 apples and 2 pears. Then she picked 3 more.', ['3 more pears', '3 more apples'], []), ('The plant is 4 and 6 inches tall.', ['4 inches and'], []), ('He bought 3 mugs for 3 dollars. He tipped 2 more.', ['2 more mugs'], []), ('She has 5 ropes. He bought a 3-foot board and cut 1.', ['1 ropes', '1 rope'], []), ('She ate 1 orange and 2 apples.', ['1 orange apples'], []), ('He baked 3 more than twice as many chocolate cakes as Ann.', [], ['3 more chocolate cakes']), ('There are 3 teams with 5 players each. 2 left.', ['2 teams'], []), ('Sam had five stickers and 3 pens. He lost 2.', ['2 pens', '2 stickers'], []), ('He gave 12 cookies to his brother, 9 to his sister.', [], ['9 cookies']), ('She has 12 pink pens and 9 green.', [], ['9 green pens']), ('Amaya collected 17 bottle caps, Beck collected 24.', [], ['24 bottle caps']), ('A rectangular mat is 17 decimeters long and 9 decimeters wide.', ['wide decimeters'], []), ('Nola has 4 green trays with 6 clay beads on each tray.', ['beads trays'], []), ('He made 3 hot and 2 cold drinks.', [], ['3 hot drinks']), ('She baked 4 chocolate and 5 vanilla cupcakes.', [], ['4 chocolate cupcakes']), ('The bags weigh 2, 8, 5 and 9 pounds.', [], ['2 pounds']), ('Over 3 walks, Ludo spotted 14, 22, and 24 snails.', ['14 walks'], ['14 snails', '22 snails']), ("Nell had 73 seed packets. She gave 18 to a neighbor and 24 to her school's garden club.", [], ['18 seed packets', '24 seed packets']), ('The east garden has 47 tulip bulbs. The west garden has 9 fewer than the east garden.', [], ['9 fewer tulip bulbs']), ('Ansel made 12 paper kites. Leona made 3 times as many as Ansel, and Petra made 8 fewer than Leona.', [], ['8 fewer paper kites']), ('Sen collected 19 bottle caps. Dahlia collected 25 throughout the day.', [], ['25 bottle caps']), ('The instructor has 60 blank cards. He uses 28 for a demonstration and sets aside 12 for next week.', [], ['28 blank cards', '12 blank cards']), ('Yara had 96 craft sticks. She handed 27 to one group and 34 to another group.', [], ['27 craft sticks', '34 craft sticks']), ('Lisa had 12 stickers. She gave 5 stickers to Tom and then bought 3 more.', [], ['3 more stickers']), ('A family bought 2 adult tickets and 3 child tickets. Later they bought 1 more.', ['1 more adult', '1 more child'], ['1 more tickets']), ('Lisa had 12 stickers. She went to the store and bought 3.', ['3 stickers'], []), ('She baked 4 cupcakes. She sold 2, and 3 chocolate pies.', ['2 chocolate pies', '2 pies'], []), ('Ben has 5 ropes. He bought a 3-foot board and a saw and cut 1.', ['1 ropes'], []), ('Ann has 9 pens. She gave her brother 2 erasers and kept 4.', ['4 pens'], [])]
c = {'樹': [0, 0], '主': [0, 0]}
for q, 壞, 好 in P:
    for 名, f in (('樹', U.補物_樹), ('主', Mn.補物)):
        上 = None
        出 = []
        for s in [t.strip() for t in 題文正規.切句(q, '舊') if t.strip()]:
            新, 上, 記 = f(s, 上, 帶修飾=True) if 名 == '主' else f(s, 上)
            出.append(新)
        o = ' '.join(出)
        ok = not any((b in o for b in 壞)) and all((g in o for g in 好))
        c[名][0 if ok else 1] += 1
        if not ok:
            print(名, '✗', o)
print({k: {'合': v[0], '不合': v[1]} for k, v in c.items()})
