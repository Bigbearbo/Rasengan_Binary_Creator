# -*- coding: utf-8 -*-
import json, os, sys, re, collections
from fractions import Fraction as F
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, '.')
import 補丁, 識字幹, 因果模擬 as CS

def n(x):
    try:
        return F(str(x).replace(',', '').replace('$', '').strip())
    except Exception:
        return None
樹 = {json.loads(l)['題號']: json.loads(l)['樹答'] for l in open('樹回歸_gpt.jsonl')}
c = collections.Counter()
out = []
for l in open('GPT開發題.jsonl', encoding='utf-8'):
    if not l.strip():
        continue
    d = json.loads(l)
    q = re.sub('\\s+', ' ', d['題目']).strip()
    句 = re.split('(?<=[.?!]) (?=[A-Z$\\d])', q)
    try:
        r = 識字幹.寫(句)
    except Exception as e:
        r = None
        c['例外'] += 1
    if not r:
        continue
    try:
        R = CS.模擬(r[0])
        v = R[0].get('值') if R and R[0].get('判') == '答' else None
    except Exception:
        v = None
    if v is None:
        c['寫了表但模擬不答'] += 1
        continue
    ok = n(v) == n(d['標答'])
    t = 樹[d['題號']]
    c[('對' if ok else '錯') + ('·樹拒' if t == 'None' else '·樹同' if n(t) == n(v) else '·樹異')] += 1
    out.append({'題號': d['題號'], '值': str(v), '標': d['標答'], '樹': t, '題': q, '說': r[1]})
    if not ok or (t != 'None' and n(t) != n(v)):
        print('!!', d['題號'], v, d['標答'], t, q[:200], '|', r[1])
json.dump(out, open('識字量.json', 'w'), ensure_ascii=False, indent=0)
print(dict(c))
