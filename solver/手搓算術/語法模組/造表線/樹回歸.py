# -*- coding: utf-8 -*-
import json, os, sys, re, time
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
try:
    import 補丁
except Exception:
    pass
import 英文讀解_省略還原
import 造表2 as Z
try:
    import 概念詞 as _C
    _掃一次 = _C._掃()
    _C._掃 = lambda: _掃一次
except Exception:
    pass
哪 = sys.argv[1]
出 = f'樹回歸_{哪}.jsonl'
舊 = {json.loads(l)['題號']: json.loads(l) for l in open(f'掛接對照_{哪}.jsonl')}
if 哪 == 'gpt':
    Q = {d['題號']: d['題目'] for d in (json.loads(l) for l in open('GPT開發題.jsonl', encoding='utf-8') if l.strip())}
else:
    全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
    Q = {k: 全[int(k.split('-')[1])]['question'] for k in 舊}
做 = {json.loads(l)['題號'] for l in open(出)} if os.path.exists(出) else set()
f = open(出, 'a')
t0 = time.time()
for k in 舊:
    if k in 做:
        continue
    if time.time() - t0 > float(os.environ.get('樹回歸_秒', '150')):
        break
    try:
        v, _ = Z.解(re.sub('\\s+', ' ', Q[k]).strip())
    except Exception:
        v = None
    f.write(json.dumps({'題號': k, '樹答': str(v)}, ensure_ascii=False) + '\n')
    f.flush()
f.close()
R = [json.loads(l) for l in open(出)]
異 = [(x['題號'], 舊[x['題號']]['樹答'], x['樹答'], 舊[x['題號']]['金']) for x in R if x['樹答'] != 舊[x['題號']]['樹答']]
print(哪, len(R), '/', len(舊), '樹答不同', len(異))
[print('  ', x) for x in 異[:15]]
