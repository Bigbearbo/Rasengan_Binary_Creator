# -*- coding: utf-8 -*-
import collections
import json
import re
from pathlib import Path
d = json.loads((Path(__file__).resolve().parent / 'result_階梯.json').read_text(encoding='utf-8'))['逐題']
nw = '\\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|dozen|half)\\b'
for n, l in d.items():
    S = [s for x in l for s in x['句']]

    def r(f):
        a = [s for s in S if f(s['原句'])]
        return (len(a), round(100 * sum((s['判'] == '讀出' for s in a)) / max(1, len(a)), 1))
    print(n, '有阿拉伯數', r(lambda s: re.search('\\d', s)), '只有數字詞', r(lambda s: not re.search('\\d', s) and re.search(nw, s, re.I)), '稱謂Mr/Mrs', r(lambda s: re.search('\\b(Mrs|Mr|Ms|Dr)\\.', s)), '無數字', r(lambda s: not re.search('\\d', s) and (not re.search(nw, s, re.I))))
    c = collections.Counter()
    for x in l:
        if x['判'] == '拒':
            full = x['句'] and all((s['判'] == '讀出' for s in x['句']))
            c['每句讀出但仍拒' if full else '有句沒讀出'] += 1
    print('   拒題分', dict(c))
for x in d['MAWPS']:
    if any(('gave him' in s['原句'] and s['判'] != '讀出' for s in x['句'])):
        print(x['題'], [(s['原句'], s['判']) for s in x['句']], x['標答'], x['拒因'])
        break
