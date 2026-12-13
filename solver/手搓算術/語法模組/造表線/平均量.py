# -*- coding: utf-8 -*-
import sys, os, json, re
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z
from fractions import Fraction as F
Q = [json.loads(l) for l in open('GPT開發題.jsonl', encoding='utf8') if l.strip()]
c = {'對': 0, '錯': 0, '拒': 0}
for d in Q:
    q = re.sub('\\s+', ' ', d['題目'])
    if not re.search('\\b(average|mean)\\b', q, re.I):
        continue
    try:
        v, t = Z.解(q)
    except Exception as e:
        v, t = (None, repr(e))
    k = '拒' if v is None else '對' if F(str(v)) == F(d['標答']) else '錯'
    c[k] += 1
    if k == '錯' or (k == '拒' and '看' in sys.argv):
        print(k, v, d['標答'], '|', q[:200], '|', str(t).split('\n')[0][:50])
print(c)
