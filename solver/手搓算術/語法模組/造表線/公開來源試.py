# -*- coding: utf-8 -*-
import os, sys, json, re, collections, time
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get('語法模組') or os.path.dirname(HERE))
sys.path.insert(0, HERE)
import 英文讀解_省略還原, 造表2 as Z
D = json.load(open(os.path.join(HERE, '公開來源題.json'), encoding='utf-8'))
c = collections.Counter()
出 = {}
t0 = time.time()
for k, d in D.items():
    if time.time() - t0 > 160:
        print('沒跑完', len(出))
        break
    q = re.sub('\\s+', ' ', d['題目']).strip()
    a = d['標答']
    try:
        v, t = Z.解(q)
    except Exception as e:
        v, t = (None, '例外')
    try:
        金 = F(str(a))
    except Exception:
        金 = None
    if v is None:
        判 = '該拒而拒' if 金 is None else '拒'
    else:
        try:
            判 = '對' if 金 is not None and F(str(v)) == 金 else '錯'
        except Exception:
            判 = '錯'
    c[判] += 1
    出[k] = {'樹': None if v is None else str(v), '標': str(a), '判': 判, '因': str(t).split('\n')[0][:60] if v is None else ''}
    if 判 == '錯' or ('看' in sys.argv and 判 == '拒'):
        print(判, k, v, '標', a, '|', q[:150])
json.dump(出, open(os.path.join(HERE, '公開來源_樹.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print(dict(c))
