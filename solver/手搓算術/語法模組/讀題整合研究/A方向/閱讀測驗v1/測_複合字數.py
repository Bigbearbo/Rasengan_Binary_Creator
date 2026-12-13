# -*- coding: utf-8 -*-
import sys
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import 逐句閱讀測驗 as T
案 = [('After buying a yoyo he had thirty-two tickets left.', [(32, 'thirty-two', 'tickets left')]), ('She has twenty-one pens.', [(21, 'twenty-one', 'pen')]), ('There were ninety-nine cards.', [(99, 'ninety-nine', 'card')]), ('He had forty two toys.', [(42, 'forty two', 'toy')]), ('She bought one hundred and five apples.', [(105, 'one hundred and five', 'apple')]), ('She had twenty cats and 7 dogs.', [(20, 'twenty', 'cat'), (7, '7', 'dog')]), ('He ate twenty-five cookies and three pies.', [(25, 'twenty-five', 'cookie'), (3, 'three', 'pie')])]
壞 = 0
for 句, 要 in 案:
    got = [(int(x['值']), x['字'], x['物']) for x in T.抽數(句)]
    ok = got == [(a, b, c) for a, b, c in 要]
    壞 += not ok
    print('OK ' if ok else '壞 ', 句, '->', got)
print('全過' if not 壞 else f'{壞} 項失敗')
sys.exit(1 if 壞 else 0)
