# -*- coding: utf-8 -*-
import json, os, sys, re, time, collections
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, '.')
import 補丁, 造表2 as Z
from 歸類 import 類
哪 = sys.argv[1]
出 = sys.argv[2] if len(sys.argv) > 2 else f'差一步_{哪}.jsonl'
if 哪 == 'gpt':
    R = [(d['題號'], d['題目']) for d in (json.loads(l) for l in open('GPT開發題.jsonl', encoding='utf-8') if l.strip())]
else:
    全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
    R = [(r['題號'], 全[int(r['題號'].split('-')[1])]['question']) for r in (json.loads(l) for l in open('句級結果.jsonl'))]
做過 = {json.loads(l)['題號'] for l in open(出)} if os.path.exists(出) else set()
f = open(出, 'a')
t0 = time.time()
for k, q in R:
    if k in 做過:
        continue
    if time.time() - t0 > 150:
        break
    q = re.sub('\\s+', ' ', q).strip()
    Z.追蹤 = []
    try:
        r = Z.造(q)
    except Exception as e:
        r = (None, '例外')
    tr = Z.追蹤
    Z.追蹤 = None
    壞 = [(s, 因) for s, 行, b0, b1, 因, 名 in tr if 因]
    問因 = '' if r and r[0] is not None else r[1] if r else '例外'
    try:
        v, _ = Z.解(q)
    except Exception:
        v = None
    f.write(json.dumps({'題號': k, '句數': len(tr), '壞句': [[s[:110], c[:60]] for s, c in 壞], '問因': (問因 or '')[:60], '正常有答': v is not None}, ensure_ascii=False) + '\n')
    f.flush()
f.close()
L = [json.loads(l) for l in open(出)]
print(哪, len(L), '/', len(R))
if len(L) == len(R):

    def 卡(x):
        return len(x['壞句']) + (1 if x['問因'] else 0)
    c = collections.Counter((min(卡(x), 5) for x in L if not x['正常有答']))
    print('沒答的題卡幾處：', sorted(c.items()))
    一 = [x for x in L if not x['正常有答'] and 卡(x) == 1]
    因們 = [x['壞句'][0][1] if x['壞句'] else x['問因'] for x in 一]
    格 = collections.Counter((類(c_)[0] for c_ in 因們))
    細 = collections.Counter((('句:' if x['壞句'] else '問:') + re.sub('[：（].*', '', x['壞句'][0][1] if x['壞句'] else x['問因']) for x in 一))
    print('只卡一處', len(一), '｜依格子', 格.most_common())
    for k, v in 細.most_common(16):
        print('  ', v, k)
