# -*- coding: utf-8 -*-
import sys, json, re, collections, os
from fractions import Fraction as F
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, '.')
import 補丁, 識字幹 as G, 因果模擬 as CS

def n(x):
    try:
        return F(str(x).replace(',', '').replace('$', '').strip())
    except Exception:
        return None
P = []
for k, v in json.load(open('公開來源題.json')).items():
    P.append((k, v['題目'], v['標答']))
for g in ('g11', 'g12', 'g13', 'g14', 'g15', 'g16g17'):
    for x in json.load(open(f'{g}_題.json'))['題']:
        P.append((x['id'], x['problem'], x.get('answer')))
全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
for l in open('樹回歸_gsm.jsonl'):
    k = json.loads(l)['題號']
    d = 全[int(k.split('-')[1])]
    P.append((k, d['question'], d['answer'].split('####')[-1].strip().replace(',', '')))
for x in json.load(open('錯答集.json')):
    P.append(('錯答集', x['題'], x['標']))
c = collections.Counter()
for k, q, g in P:
    q = re.sub('\\s+', ' ', q).strip()
    句 = re.split('(?<=[.?!]) (?=[A-Z$\\d])', q)
    try:
        r = G.寫(句)
    except Exception as e:
        c['例外'] += 1
        continue
    if not r:
        continue
    try:
        R = CS.模擬(r[0])
        v = R[0].get('值') if R and R[0].get('判') == '答' else None
    except Exception:
        v = None
    if v is None:
        continue
    ok = n(g) is not None and n(v) == n(g)
    c['對' if ok else '錯'] += 1
    if not ok:
        print('!!', k, v, g, q[:230], '|', r[1])
print(len(P), dict(c))
