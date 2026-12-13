# -*- coding: utf-8 -*-
import json, os, sys, re, time, collections
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
import 英文讀解_省略還原
import 造表2 as Z, 說話
哪 = sys.argv[1]
秒 = float(sys.argv[2]) if len(sys.argv) > 2 else 150
if 哪 == '卡':
    題 = [(d['id'], d['question'], str(d.get('answer'))) for d in json.load(open(os.path.join(M, '工具', '合併回歸卡_題.json'), encoding='utf-8'))['cards']]
else:
    舊 = {json.loads(l)['題號']: json.loads(l) for l in open(os.path.join(HERE, f'掛接對照_{哪}.jsonl'))}
    if 哪 == 'gpt':
        Q = {d['題號']: d['題目'] for d in (json.loads(l) for l in open(os.path.join(HERE, 'GPT開發題.jsonl'), encoding='utf-8') if l.strip())}
    else:
        全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
        Q = {k: 全[int(k.split('-')[1])]['question'] for k in 舊}
    題 = [(k, Q[k], 舊[k]['金']) for k in 舊]
出 = os.path.join(HERE, f'往返量_{哪}.jsonl')
做 = {json.loads(l)['題號'] for l in open(出)} if os.path.exists(出) else set()
f = open(出, 'a')
t0 = time.time()
for k, q, 金 in 題:
    if k in 做:
        continue
    if time.time() - t0 > 秒:
        break
    q = re.sub('\\s+', ' ', q).strip()
    try:
        r = 說話.往返(q)
    except Exception as e:
        r = {'原答': None, '簡文': None, '回答': None, '同': None, '例外': repr(e)[:80]}
    f.write(json.dumps({'題號': k, '金': 金, '原答': None if r['原答'] is None else str(r['原答']), '簡文': r['簡文'], '回答': None if r['回答'] is None else str(r['回答']), '同': r['同']}, ensure_ascii=False) + '\n')
    f.flush()
f.close()
R = [json.loads(l) for l in open(出)]
c = collections.Counter()
for r in R:
    if r['原答'] is None:
        c['樹拒'] += 1
    elif r['簡文'] is None:
        c['有答·表還說不成簡單英文'] += 1
    elif r['同']:
        c['往返同答'] += 1
    elif r['回答'] is None:
        c['往返讀不回來'] += 1
    else:
        c['往返不同答'] += 1
print(哪, len(R), '/', len(題), dict(c))
for r in R:
    if r['簡文'] and (not r['同']):
        print(' ', r['題號'], '原', r['原答'], '回', r['回答'], '|', r['簡文'][:200])
