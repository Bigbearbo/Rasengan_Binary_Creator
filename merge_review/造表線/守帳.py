# -*- coding: utf-8 -*-
import json, os, sys, re, time, collections
from fractions import Fraction
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, '.')
import 補丁, 造表2 as Z
模 = sys.argv[1]
Z.模式 = 模
全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
R = [json.loads(l) for l in open('句級結果.jsonl')]
出 = '守帳_' + 模 + '.jsonl'
做過 = {json.loads(l)['題號'] for l in open(出)} if os.path.exists(出) else set()
f = open(出, 'a')
t0 = time.time()
for r in R:
    if r['題號'] in 做過:
        continue
    if time.time() - t0 > 160:
        break
    d = 全[int(r['題號'].split('-')[1])]
    q = re.sub('\\s+', ' ', d['question']).strip()
    g = d['answer'].split('####')[-1].strip().replace(',', '')
    v, t = Z.解(q)
    if v is None:
        st = '棄'
    else:
        try:
            st = '對' if Fraction(str(v)) == Fraction(g) else '錯'
        except Exception:
            st = '錯'
    f.write(json.dumps({'題號': r['題號'], '原': r['前']['st'], '造': st, '放過': list(Z.放過記), '因': t.split('\n')[0][:40] if v is None else ''}, ensure_ascii=False) + '\n')
f.close()
L = [json.loads(l) for l in open(出)]
print(模, len(L), '/', len(R), dict(collections.Counter((x['造'] for x in L))))
if len(L) == len(R) and 模 != '正常':
    帳 = collections.defaultdict(collections.Counter)
    for x in L:
        for k in set(x['放過']):
            帳[k][x['造']] += 1
    for k, c in sorted(帳.items(), key=lambda kv: -sum(kv[1].values())):
        print(f"  {k[:34]:36s} 放過後 對 {c['對']:3d} 錯 {c['錯']:3d} 仍棄 {c['棄']:4d}")
    淨 = [x for x in L if x['造'] != '棄' and (not x['放過'])]
    print('  沒有任何守門員介入就答的', len(淨), dict(collections.Counter((x['造'] for x in 淨))))
