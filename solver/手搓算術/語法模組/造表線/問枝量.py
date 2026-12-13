# -*- coding: utf-8 -*-
import json, os, sys, re, time, collections
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
import 英文讀解_省略還原
import 造表2 as Z, 掛接
哪 = sys.argv[1]
枝們 = sys.argv[2].split(',')
秒 = float(sys.argv[3]) if len(sys.argv) > 3 else 150
舊 = {json.loads(l)['題號']: json.loads(l) for l in open(os.path.join(HERE, f'掛接對照_{哪}.jsonl'))}
今 = {json.loads(l)['題號']: json.loads(l) for l in open(os.path.join(HERE, f'樹回歸_{哪}.jsonl'))}
if 哪 == 'gpt':
    Q = {d['題號']: d['題目'] for d in (json.loads(l) for l in open(os.path.join(HERE, 'GPT開發題.jsonl'), encoding='utf-8') if l.strip())}
else:
    全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
    Q = {k: 全[int(k.split('-')[1])]['question'] for k in 舊}
c = collections.defaultdict(collections.Counter)
例 = collections.defaultdict(list)
t0 = time.time()
n = 0
for k in 今:
    if 今[k]['樹答'] != 'None':
        continue
    if time.time() - t0 > 秒:
        print('沒跑完', n)
        break
    n += 1
    q = re.sub('\\s+', ' ', Q[k]).strip()
    金 = F(舊[k]['金'])
    for 名 in 枝們:
        q2 = 掛接.改寫(名, q)
        if not q2:
            continue
        c[名]['改到'] += 1
        try:
            v, _ = Z.解(q2)
        except Exception:
            v = None
        if v is None:
            continue
        kk = '拒→對' if F(v) == 金 else '拒→錯'
        c[名][kk] += 1
        if len(例[名, kk]) < 6:
            例[名, kk].append((k, str(v), str(金), q2[-150:]))
print(哪, n, {a: dict(b) for a, b in c.items()})
for (名, kk), L in 例.items():
    if kk == '拒→錯' or '-v' in sys.argv:
        for x in L:
            print('  ', 名, kk, x)
