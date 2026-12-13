# -*- coding: utf-8 -*-
import sys, os, json, glob, re, collections
from fractions import Fraction as F
G = os.path.expanduser('~/mnt/Agent共用/專案/手搓算術/語法模組')
sys.path[:0] = ['/tmp/g1w/pkg', G + '/資訊句', G]
from 分層 import 轉換層 as C, 方言 as D
lo, hi, 名 = (int(sys.argv[1]), int(sys.argv[2]), sys.argv[3])
官 = {}
for i, l in enumerate(open(G + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8')):
    官[f'train-{i}'] = json.loads(l)['answer'].split('####')[-1].strip().replace(',', '')
out = {}
for b in range(lo, hi + 1):
    for l in open(G + f'/正版卡/批次{b}_寫手A.jsonl', encoding='utf-8'):
        if not l.strip():
            continue
        x = json.loads(l)
        k = x['題號']
        try:
            ps = D.讀卡([str(y) for y in x['卡']])
            r = C.答(ps, 開=C.全功能, 行守門=C.層守門(ps))
        except Exception as e:
            r = {'status': '炸', 'reason': repr(e)[:60]}
        if r['status'] != 'ok':
            v = '拒'
        else:
            try:
                v = '對' if F(r['value']) == F(官[k]) else '錯'
            except Exception:
                v = '錯'
        out[k] = {'判': v, '答': r.get('value'), '標': 官.get(k), '因': str(r.get('reason') or '')[:60], '暫': [u['編號'] for u in r.get('暫定', [])]}
print(名, lo, hi, len(out), dict(collections.Counter((o['判'] for o in out.values()))))
p = f'/tmp/g1w/新_{名}_{lo}_{hi}.json'
基 = f'/tmp/g1w/新_基準_{lo}_{hi}.json'
if os.path.exists(基) and 名 != '基準':
    B = json.load(open(基))
    for k in out:
        if B[k]['判'] != out[k]['判']:
            print('  ', k, B[k]['判'], '→', out[k]['判'], out[k]['答'], out[k]['標'], out[k]['因'])
json.dump(out, open(p, 'w'), ensure_ascii=False)
