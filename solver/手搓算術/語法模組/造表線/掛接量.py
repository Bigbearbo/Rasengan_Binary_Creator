# -*- coding: utf-8 -*-
import json, os, sys, re, time, collections
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
import 英文讀解_省略還原
import 造表2 as Z, 掛接
try:
    import 概念詞 as _C
    _掃一次 = _C._掃()
    _C._掃 = lambda: _掃一次
except Exception:
    pass
哪 = sys.argv[1]
秒 = float(sys.argv[2]) if len(sys.argv) > 2 else 150
舊 = {json.loads(l)['題號']: json.loads(l) for l in open(os.path.join(HERE, f'掛接對照_{哪}.jsonl'))}
if 哪 == 'gpt':
    Q = {d['題號']: d['題目'] for d in (json.loads(l) for l in open(os.path.join(HERE, 'GPT開發題.jsonl'), encoding='utf-8') if l.strip())}
else:
    全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
    Q = {k: 全[int(k.split('-')[1])]['question'] for k in 舊}
出 = os.path.join(HERE, f'掛接量_{哪}.jsonl')
做 = {json.loads(l)['題號'] for l in open(出)} if os.path.exists(出) else set()
f = open(出, 'a')
t0 = time.time()

def 樹(q):
    try:
        v, _ = Z.解(q)
    except Exception:
        v = None
    return v
for k in 舊:
    if k in 做:
        continue
    if time.time() - t0 > 秒:
        break
    q = re.sub('\\s+', ' ', Q[k]).strip()
    r = {'題號': k, '樹': None, '枝': {}}
    v = 樹(q)
    if v is not None:
        r['樹'] = str(v)
    else:
        for 名, q2 in 掛接.改寫們(q, 全部=True):
            v2 = 樹(q2)
            r['枝'][名] = None if v2 is None else str(v2)
    f.write(json.dumps(r, ensure_ascii=False) + '\n')
    f.flush()
f.close()
R = [json.loads(l) for l in open(出)]
c = collections.defaultdict(collections.Counter)
錯例 = collections.defaultdict(list)
for r in R:
    if r['樹'] is not None:
        continue
    金 = F(舊[r['題號']]['金'])
    for 名, v in r['枝'].items():
        c[名]['改到'] += 1
        if v is None:
            continue
        try:
            對 = F(v) == 金
        except Exception:
            對 = False
        c[名]['拒→對' if 對 else '拒→錯'] += 1
        if not 對:
            錯例[名].append(r['題號'])
print(哪, '做了', len(R), '/', len(舊), '其中樹拒', sum((1 for r in R if r['樹'] is None)))
for 名, _m, _f, 類, _d in 掛接.還原枝:
    print(f"  {名:14s} {類}  改到 {c[名]['改到']:4d}  拒→對 {c[名]['拒→對']:3d}  拒→錯 {c[名]['拒→錯']:3d}  {錯例[名][:4]}")
