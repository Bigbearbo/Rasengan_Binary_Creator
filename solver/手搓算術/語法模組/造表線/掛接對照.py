# -*- coding: utf-8 -*-
import json, os, sys, re, time, collections
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
try:
    import 補丁
except Exception:
    pass
import 入口
哪 = sys.argv[1]
出 = sys.argv[2] if len(sys.argv) > 2 else f'掛接對照_{哪}.jsonl'
if 哪 == 'gpt':
    R = [(d['題號'], d['題目'], str(d['標答'])) for d in (json.loads(l) for l in open('GPT開發題.jsonl', encoding='utf-8') if l.strip())]
else:
    全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
    R = []
    for r in (json.loads(l) for l in open('句級結果.jsonl')):
        d = 全[int(r['題號'].split('-')[1])]
        R.append((r['題號'], d['question'], d['answer'].split('####')[-1].strip().replace(',', '')))
import hashlib
版 = hashlib.sha1(b''.join((open(os.path.join(HERE, f_), 'rb').read() for f_ in ('造表2.py', '省略還原.py', '入口.py', '造表.py') if os.path.exists(os.path.join(HERE, f_))))).hexdigest()[:10]
舊版 = {json.loads(l).get('版') for l in open(出)} if os.path.exists(出) else set()
if 舊版 and 舊版 != {版}:
    sys.exit(f'{出} 是別的版本（{sorted((str(x) for x in 舊版))}）跑的，現在是 {版}：請換出檔名或刪掉舊檔再跑，不要混在一起')
做過 = {json.loads(l)['題號'] for l in open(出)} if os.path.exists(出) else set()

def 判(v, 金):
    if v is None:
        return '拒'
    try:
        return '對' if abs(F(str(v)) - F(金)) < F(1, 1000) else '錯'
    except Exception:
        return '錯'
限 = float(os.environ.get('掛接對照_秒', '140'))
f = open(出, 'a')
t0 = time.time()
for k, q, 金 in R:
    if k in 做過:
        continue
    if time.time() - t0 > 限:
        break
    q = re.sub('\\s+', ' ', q).strip()
    r = 入口.解(q, 掛接='對照')
    f.write(json.dumps({'題號': k, '版': 版, '樹': 判(r['樹答'], 金), '主': 判(r['主答'], 金), '衝突': r['衝突'], '驗': (r.get('主驗') or {}).get('判'), '驗因': ((r.get('主驗') or {}).get('因') or '')[:70], '主路由': r.get('主路由'), '樹答': str(r['樹答']), '主答': str(r['主答']), '金': 金, '樹拒因': (r['樹拒因'] or '')[:50], '主拒因': (r['主拒因'] or '')[:50]}, ensure_ascii=False) + '\n')
    f.flush()
f.close()
L = [json.loads(l) for l in open(出)]
print(哪, len(L), '/', len(R))

def 檔(x, 先):
    a, b = (x['樹'], x['主']) if 先 == '樹' else (x['主'], x['樹'])
    return a if a != '拒' else b
for 名, fn in (('只樹', lambda x: x['樹']), ('只主線', lambda x: x['主']), ('樹先', lambda x: 檔(x, '樹')), ('主線先', lambda x: 檔(x, '主'))):
    c = collections.Counter((fn(x) for x in L))
    print(f"  {名}：對 {c['對']}／錯 {c['錯']}／拒 {c['拒']}")
衝 = [x for x in L if x['衝突']]
print('  衝突（兩邊都有答而不同）', len(衝), '｜樹對', sum((x['樹'] == '對' for x in 衝)), '｜主線對', sum((x['主'] == '對' for x in 衝)), '｜都錯', sum((x['樹'] != '對' and x['主'] != '對' for x in 衝)))
for x in 衝[:12]:
    print('   ', x['題號'], '樹', x['樹答'], x['樹'], '主', x['主答'], x['主'], '金', x['金'])
c = collections.Counter(((x['樹'], x.get('驗')) for x in L if x['樹'] != '拒'))
print('  主驗（樹有答的題）', sorted(c.items(), key=str))
print('  交叉(樹,主)', sorted(collections.Counter(((x['樹'], x['主']) for x in L)).items()))
