# -*- coding: utf-8 -*-
import sys, os, json, glob, re, collections
from fractions import Fraction as F
G = os.path.expanduser('~/mnt/Agent共用/專案/手搓算術/語法模組')
sys.path[:0] = [G, G + '/資訊句']
from 分層 import 轉換層 as C, 方言 as D
官 = {}
for i, l in enumerate(open(G + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8')):
    官[f'train-{i}'] = json.loads(l)['answer'].split('####')[-1].strip().replace(',', '')
c = collections.Counter()
因 = collections.Counter()
out = {}
for b in range(16, 33):
    for l in open(G + f'/正版卡/批次{b}_寫手A.jsonl', encoding='utf-8'):
        if not l.strip():
            continue
        x = json.loads(l)
        k = x['題號']
        卡 = [str(y) for y in x['卡']]
        參 = [y for y in 卡 if y.lstrip().startswith('參考算法')]
        if not 參:
            c['沒有參考算法'] += 1
            continue
        m = re.match('\\s*參考算法\\((.*)\\)\\s*(#\\d+)?\\s*\\.?\\s*$', 參[0].split(' "')[0].strip())
        if not m:
            c['參考算法讀不出'] += 1
            continue
        新 = [y for y in 卡 if not y.lstrip().startswith(('參考算法', 'ask('))] + [f'ask({m.group(1)}). #9']
        try:
            ps = D.讀卡(新)
            r = C.答(ps, 開=C.全功能, 行守門=C.層守門(ps))
        except Exception as e:
            r = {'status': '炸', 'reason': repr(e)[:50]}
        if r['status'] != 'ok':
            v = '拒'
            因[re.sub('[：（].*', '', str(r.get('reason')))[:14]] += 1
        else:
            try:
                v = '對' if F(r['value']) == F(官[k]) else '錯'
            except Exception:
                v = '錯'
        c[v] += 1
        out[k] = v
print(dict(c))
print(因.most_common(10))
json.dump(out, open('/tmp/g1w/照參結果.json', 'w'))
