# -*- coding: utf-8 -*-
import os, sys, json, re
from fractions import Fraction as F
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, '.')
import 補丁, 造表2 as Z
詞 = sys.argv[1] if len(sys.argv) > 1 else '\\b(?:twice|thrice|double|triple|half as|times as)\\b'
D = [d for d in (json.loads(l) for l in open('GPT開發題.jsonl', encoding='utf-8') if l.strip()) if re.search(詞, d['題目'], re.I)]
c = {'對': 0, '拒': 0, '錯': 0}
for d in D:
    Z.追蹤 = []
    r = Z.造(d['題目'])
    tr = Z.追蹤
    Z.追蹤 = None
    try:
        v, t = Z.解(d['題目'])
    except Exception as e:
        v, t = (None, repr(e))
    k = '拒' if v is None else '對' if F(str(v)) == F(d['標答']) else '錯'
    c[k] += 1
    if k != '對' and len(sys.argv) > 2:
        print(k, d['題號'], '標', d['標答'], '|', d['題目'][:230])
        print('     因:', str(t).split('\n')[0][:90])
        for s, 行, b0, b1, 因, 名 in tr:
            if 因:
                print('     壞句:', s[:90], '|', 因[:60])
print(len(D), c)
