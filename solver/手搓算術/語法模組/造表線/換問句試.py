# -*- coding: utf-8 -*-
import os, sys, re
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
try:
    import 補丁
except Exception:
    pass
import 英文讀解_省略還原
import 造表2 as Z
組 = [('John has 30 apples. Mary has 20 apples. John gives 10 apples to Mary. ', [('How many apples does John have now?', 20), ('How many apples does Mary have now?', 30), ('How many apples do they have in total?', 50), ('How many apples did John give away?', 10), ('How many apples does John have left?', 20)]), ('Mia had 24 stickers. She used 1/3 of her stickers. ', [('How many stickers does Mia have left?', 16), ('How many stickers does Mia have?', 16), ('How many stickers did Mia use?', 8)]), ('Mia had 24 stickers. She sorted 1/3 of her stickers. ', [('How many stickers does Mia have left?', None), ('How many stickers does Mia have?', None)]), ('Tom had some marbles. He found 5 marbles. ', [('How many marbles does Tom have now?', None), ('How many marbles did Tom find?', 5)]), ('Lisa has 12 pencils. She lost some pencils. Now she has 7 pencils. ', [('How many pencils does Lisa have now?', 7), ('How many pencils did Lisa lose?', 5)]), ('Keira starts with 58 cards. She hands 16 cards to her teacher. ', [('How many cards does she have left?', 42), ('How many cards does Keira have?', 42)])]
錯 = 不一 = 0
for 陳, 問們 in 組:
    事們 = []
    for 問, a in 問們:
        q = 陳 + 問
        try:
            表, 說 = Z.造(q)
        except Exception as e:
            表, 說 = (None, repr(e))
        事 = tuple((L.split('#')[0].strip() for L in (表 or '').splitlines() if re.match('^(?:t\\d+ (?:量|移轉|移動|重複)|量 )', L) and '預設' not in L)) if 表 else None
        try:
            v, _ = Z.解(q)
        except Exception:
            v = None
        狀 = '拒' if v is None else '對' if a is not None and F(str(v)) == F(a) else '錯'
        if 狀 == '錯':
            錯 += 1
        事們.append(事)
        print(f"  {狀} {('' if v is None else v)} 標 {a} | {問}")
    有 = [x for x in 事們 if x is not None]
    一致 = len(set(有)) <= 1
    if not 一致:
        不一 += 1
    print(('事實列一致' if 一致 else '事實列不一致 ←') + f'（{len(有)}/{len(事們)} 個問句寫得出表）｜' + 陳[:60])
print({'錯答': 錯, '事實列不一致的組': 不一})
