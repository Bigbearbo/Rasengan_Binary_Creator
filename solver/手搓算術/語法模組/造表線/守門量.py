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
if 哪 == '錯':
    題 = [(f'錯{i}', d['題'], str(d['標']), str(d['錯答'])) for i, d in enumerate(json.load(open(os.path.join(HERE, '錯答集.json'), encoding='utf-8')))]
elif 哪 == '卡':
    題 = [(d['id'], d['question'], str(d.get('answer')), None) for d in json.load(open(os.path.join(M, '工具', '合併回歸卡_題.json'), encoding='utf-8'))['cards']]
else:
    舊 = {json.loads(l)['題號']: json.loads(l) for l in open(os.path.join(HERE, f'掛接對照_{哪}.jsonl'))}
    if 哪 == 'gpt':
        Q = {d['題號']: d['題目'] for d in (json.loads(l) for l in open(os.path.join(HERE, 'GPT開發題.jsonl'), encoding='utf-8') if l.strip())}
    else:
        全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
        Q = {k: 全[int(k.split('-')[1])]['question'] for k in 舊}
    題 = [(k, Q[k], 舊[k]['金'], None) for k in 舊]
出 = os.path.join(HERE, f'守門量_{哪}.jsonl')
做 = {json.loads(l)['題號'] for l in open(出)} if os.path.exists(出) else set()
f = open(出, 'a')
t0 = time.time()
for k, q, 金, 錯答 in 題:
    if k in 做:
        continue
    if time.time() - t0 > 秒:
        break
    q = re.sub('\\s+', ' ', q).strip()
    r = {'題號': k, '金': 金, '樹': None, '擋': {}}
    if 錯答 is not None:
        v, 表 = (錯答, '')
    else:
        try:
            v, 表 = Z.解(q)
        except Exception:
            v, 表 = (None, '')
    if v is not None:
        r['樹'] = str(v)
        for 名, 因 in 掛接.守(q, v, 表, 全部=True):
            r['擋'][名] = 因
    f.write(json.dumps(r, ensure_ascii=False) + '\n')
    f.flush()
f.close()
R = [json.loads(l) for l in open(出)]
c = collections.defaultdict(collections.Counter)
例 = collections.defaultdict(list)
n對 = n錯 = 0
for r in R:
    if r['樹'] is None:
        continue
    try:
        對 = F(r['樹']) == F(str(r['金']).replace(',', ''))
    except Exception:
        對 = False
    n對 += 對
    n錯 += not 對
    for 名, 因 in r['擋'].items():
        c[名]['誤擋' if 對 else '擋對'] += 1
        if 對:
            例[名].append((r['題號'], 因[:50]))
print(哪, '做了', len(R), '/', len(題), '樹有答', n對 + n錯, '（對', n對, '錯', n錯, '）')
for 名, _m, _f, _k, _d in 掛接.守門枝:
    print(f"  {名:8s} 誤擋 {c[名]['誤擋']:3d}  擋對 {c[名]['擋對']:3d}  {例[名][:2]}")
