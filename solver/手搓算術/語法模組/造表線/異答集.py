# -*- coding: utf-8 -*-
import json, os, sys, re, time, collections
from fractions import Fraction as F
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, '.')
import 補丁, 造表2 as Z, 英文讀解 as ER
哪 = sys.argv[1]
if 哪 == '公開來源':
    題 = {k: (v['題目'], v['標答']) for k, v in json.load(open('公開來源題.json')).items()}
else:
    題 = {}
    for g in ('g11', 'g12', 'g13', 'g14', 'g15'):
        d = json.load(open(f'{g}_題.json'))
        L = d.get('題') or d.get('題們') or [v for v in d.values() if isinstance(v, list)][0]
        for x in L:
            if isinstance(x, dict):
                題[str(x.get('題號') or x.get('號') or x.get('id'))] = (x.get('problem') or x.get('題目'), x.get('answer', x.get('gold', x.get('標答', x.get('標')))))
            else:
                題[f'{g}-{len(題)}'] = (x[0], x[1])
出 = f'異答集_{哪}.jsonl'
做過 = {json.loads(l)['題號'] for l in open(出)} if os.path.exists(出) else set()

def n(x):
    try:
        return F(str(x).replace(',', '').replace('$', '').strip())
    except Exception:
        return None
f = open(出, 'a')
t0 = time.time()
for k, (q, 金) in 題.items():
    if k in 做過:
        continue
    if time.time() - t0 > 150:
        break
    q = re.sub('\\s+', ' ', q).strip()
    try:
        v, t = Z.解(q)
    except Exception:
        v, t = (None, '')
    try:
        r = ER.解(q)
    except Exception:
        r = {}
    m = r.get('value') if r.get('status') == 'ok' else None
    f.write(json.dumps({'題號': k, '題': q, '標': str(金), '樹': str(v) if v is not None else None, '主': str(m) if m is not None else None, '主讀法': r.get('讀法'), '主過程': [str(x)[:200] for x in r.get('過程') or []][:12], '主通報': [str(x)[:120] for x in r.get('通報') or []], '樹表': t if v is not None else None}, ensure_ascii=False) + '\n')
f.close()
L = [json.loads(l) for l in open(出)]
c = collections.Counter()
for x in L:
    g, a, b = (n(x['標']), n(x['樹']) if x['樹'] else None, n(x['主']) if x['主'] else None)
    if a is not None and b is not None and (a != b):
        c['異·' + ('樹對' if a == g else '主對' if b == g else '都錯')] += 1
    elif a is not None and b is not None:
        c['同'] += 1
    else:
        c[('樹' if a is not None else '') + ('主' if b is not None else '') + '單答' if a is not None or b is not None else '都拒'] += 1
print(len(L), '/', len(題), dict(c))
