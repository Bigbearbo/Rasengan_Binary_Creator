# -*- coding: utf-8 -*-
import json, os, sys, re, time, collections
from fractions import Fraction as F
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, '.')
import 補丁, 造表2 as Z
import 事件框架 as EF
出 = '框架量.jsonl'
全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
R = [(r['題號'], 全[int(r['題號'].split('-')[1])]) for r in (json.loads(l) for l in open('句級結果.jsonl'))]
做過 = {json.loads(l)['題號'] for l in open(出)} if os.path.exists(出) else set()

def 判(v, 金):
    if v is None:
        return '拒'
    try:
        return '對' if abs(F(str(v)) - 金) < F(1, 1000) else '錯'
    except Exception:
        return '錯'
f = open(出, 'a')
t0 = time.time()
for k, d in R:
    if k in 做過:
        continue
    if time.time() - t0 > 140:
        break
    q = re.sub('\\s+', ' ', d['question']).strip()
    金 = F(d['answer'].split('####')[-1].strip().replace(',', ''))
    try:
        r = EF.讀(q)
    except Exception as e:
        r = {'答': None, '拒因': '例外 ' + repr(e)[:40]}
    try:
        v, _ = Z.解(q)
    except Exception:
        v = None
    f.write(json.dumps({'題號': k, '框': 判(r.get('答'), 金), '框拒因': str(r.get('拒因') or '')[:60], '事件數': len(r.get('事件們') or []), '造': 判(v, 金)}, ensure_ascii=False) + '\n')
    f.flush()
f.close()
L = [json.loads(l) for l in open(出)]
print(len(L), '/', len(R))
print('事件框架', sorted(collections.Counter((x['框'] for x in L)).items()), '造表線', sorted(collections.Counter((x['造'] for x in L)).items()))
print('交叉(框,造)', sorted(collections.Counter(((x['框'], x['造']) for x in L)).items()))
print(collections.Counter((re.sub('[：:（(].*', '', x['框拒因'])[:16] for x in L if x['框'] == '拒')).most_common(8))
