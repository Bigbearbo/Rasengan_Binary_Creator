# -*- coding: utf-8 -*-
import json, os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
import 英文讀解_省略還原
import 造表2 as Z
c = {'對': 0, '拒': 0, '該拒而拒': 0, '錯': 0}
for d in json.load(open(os.path.join(HERE, 'g16g17_題.json'), encoding='utf-8'))['題']:
    try:
        v, t = Z.解(d['problem'])
    except Exception as e:
        v, t = (None, '例外 ' + repr(e)[:50])
    a = d['answer']
    if v is None:
        k = '該拒而拒' if a == 'REFUSE' else '拒'
    else:
        k = '對' if a != 'REFUSE' and F(str(v)) == F(a) else '錯'
    c[k] += 1
    if k in ('錯', '拒') or '看' in sys.argv:
        print(k, d['id'], v, '標', a, '|', str(t).split('\n')[0][:70] if v is None else '', '|', d['problem'][:110])
print(c)
