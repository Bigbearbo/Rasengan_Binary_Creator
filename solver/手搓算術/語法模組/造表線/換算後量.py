# -*- coding: utf-8 -*-
import sys, os, json, re
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z, 單位換算
from fractions import Fraction as F
Q = {json.loads(l)['題號']: json.loads(l) for l in open('GPT開發題.jsonl', encoding='utf8') if l.strip()}
R = {json.loads(l)['題號']: json.loads(l)['樹答'] for l in open('樹回歸_gpt.jsonl')}
表 = [json.loads(l) for l in open('換字表.jsonl', encoding='utf8') if l.strip()]
if len(sys.argv) > 1:
    表 += [json.loads(l) for l in open(sys.argv[1], encoding='utf8') if l.strip()]
Z.解._換表 = 表
c = {'改到': 0, '對': 0, '錯': 0}
走 = __import__('collections').Counter()
for i, v in R.items():
    if v != 'None':
        continue
    q = re.sub('\\s+', ' ', Q[i]['題目']).strip()
    try:
        q2 = 單位換算.改寫(q)
        q2 = q2 if isinstance(q2, str) else next((x for x in q2 or () if isinstance(x, str)), None)
    except Exception:
        q2 = None
    if not q2 or ' '.join(q2.split()) == q:
        continue
    c['改到'] += 1
    try:
        v2, _ = Z.解(q2)
    except Exception:
        v2 = None
    if v2 is None:
        if '看' in sys.argv:
            print('拒', Q[i]['標答'], '|', q2[:200], '|', str(_).split('\n')[0][:50])
        continue
    ok = F(str(v2)) == F(Q[i]['標答'])
    c['對' if ok else '錯'] += 1
    for a, b in Z.走過:
        if a == '換字':
            走[b] += 1
    if not ok:
        print('錯', i, v2, Q[i]['標答'], '|', q2[:220])
print(c, dict(走))
