# -*- coding: utf-8 -*-
import json, os, sys, re, collections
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
try:
    import 概念詞 as _C
    _掃一次 = _C._掃()
    _C._掃 = lambda: _掃一次
except Exception:
    pass
if '舊守' in sys.argv:
    Z.點名通報 = '過去事件'
p = os.path.join(M, '工具', '合併回歸卡_題.json')
if not os.path.exists(p):
    p = os.path.join(HERE, '合併回歸卡_題.json')
C = json.load(open(p, encoding='utf-8'))['cards']
c = collections.defaultdict(collections.Counter)
錯 = []
拒 = []
for d in C:
    try:
        v, t = Z.解(d['question'])
    except Exception as e:
        v, t = (None, '例外 ' + repr(e)[:60])
    a = d.get('answer')

    def 數(x):
        try:
            return F(str(x).replace(',', '').replace('%', ''))
        except Exception:
            return None
    if v is None:
        k = '該拒而拒' if a is None or 數(a) is None else '拒'
    elif a is not None and 數(a) is not None and (F(str(v)) == 數(a)):
        k = '對'
    else:
        k = '錯'
    c[d['group']][k] += 1
    if k == '錯':
        錯.append((d['id'], str(v), a, d['question'][:150]))
    if k == '拒':
        拒.append((d['id'], a, str(t).split('\n')[0][:60], d['question'][:110]))
for g, x in c.items():
    print(g, dict(x))
print('合計', dict(sum((collections.Counter(x) for x in c.values()), collections.Counter())))
for x in 錯:
    print('錯', x)
if '看' in sys.argv:
    for x in 拒:
        print('拒', x)
