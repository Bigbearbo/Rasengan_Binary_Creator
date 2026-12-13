# -*- coding: utf-8 -*-
import os, sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent.parent
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', MOD / '讀題整合研究', MOD / '分層', MOD / '正版卡' / '老實卡', Path('__internal__/團隊系統')):
    sys.path.insert(0, str(p))
from 排程守門 import 守門
守門('P六', '變形攤平 開關各一次', mb=900, 分=10)
import 考v2_程式讀題 as X
題們 = [('Penny has $20. Penny buys 4 pairs of socks for $2 a pair and a hat for $7. How much money does Penny have left?', 5), ('Kenneth has $50 to go to the store. Kenneth bought 2 baguettes and 2 bottles of water. Each baguette cost $2 and each bottle of water cost $1. How much money does Kenneth have left?', 44), ('Penny has $30. Penny buys 6 pairs of socks for $3 a pair and a hat for $5. How much money does Penny have left?', 7), ('Kenneth has $90. Kenneth bought 5 baguettes and 3 bottles of water. Each baguette cost $4 and each bottle of water cost $2. How much money does Kenneth have left?', 64), ('Maria has $20. Maria buys 4 pairs of socks for $2 a pair and a hat for $7. How much money does Maria have left?', 5), ('Omar has $50. Omar bought 2 baguettes and 2 bottles of water. Each baguette cost $2 and each bottle of water cost $1. How much money does Omar have left?', 44), ('Penny has $40. Penny buys 3 packs of gloves for $5 a pack and a scarf for $9. How much money does Penny have left?', 16), ('Kenneth has $60. Kenneth bought 4 apples and 2 melons. Each apple cost $3 and each melon cost $5. How much money does Kenneth have left?', 38), ('Tom has 10 apples. Tom bought apples and ate 3. How many apples does Tom have now?', None), ('Tom has $20. Tom bought 5 apples and ate 3. Each apple cost $2. How much money does Tom have left?', None), ('Tom has $50. Tom bought a shirt and a hat for $30. How much money does Tom have left?', 20), ('Tom has $50. Tom bought 3 apples and a hat for $7. How much money does Tom have left?', None), ('Amy has 3 apples and Bob has 4 pears. How many fruits do they have together?', 7), ('Ann has $40. Ann bought 3 pens and 2 pencils together for $10. How much money does Ann have left?', None)]
out = []
for arm in ('0', '1'):
    os.environ['並列攤平'] = arm
    res = []
    for q, g in 題們:
        try:
            r = X.主線(q)
        except Exception as e:
            r = {'status': 'error', 'value': None}
        res.append((r.get('status'), r.get('value')))
    out.append(res)
for (q, g), a, b in zip(題們, out[0], out[1]):
    print('關=%s 開=%s 期望=%s %s | %s' % (a[1], b[1], g, '' if a == b else '<<差>>', q[:90]))
