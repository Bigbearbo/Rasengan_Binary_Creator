# -*- coding: utf-8 -*-
import json, os, sys, re, time, collections
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
try:
    import 補丁
except Exception:
    pass
import 入口, 事實表
哪 = sys.argv[1]
出 = f'事實量_{哪}.jsonl'
有 = [json.loads(l)['題號'] for l in open(f'掛接對照_{哪}.jsonl') if json.loads(l)['樹'] != '拒']
if 哪 == 'gpt':
    Q = {d['題號']: d['題目'] for d in (json.loads(l) for l in open('GPT開發題.jsonl', encoding='utf-8') if l.strip())}
else:
    全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
    Q = {k: 全[int(k.split('-')[1])]['question'] for k in 有}
做 = {json.loads(l)['題號'] for l in open(出)} if os.path.exists(出) else set()
f = open(出, 'a')
t0 = time.time()
for k in 有:
    if k in 做:
        continue
    if time.time() - t0 > float(os.environ.get('事實量_秒', '150')):
        break
    q = re.sub('\\s+', ' ', Q[k]).strip()
    t = 入口._樹(q)
    if not t['表']:
        f.write(json.dumps({'題號': k, '無表': 1}) + '\n')
        continue
    事 = 入口.事實(q, t)
    帶 = [r for r in 事 if r['類'] not in ('名', '問', '未知') and r['實現'] != '預設' and (r['值'] is not None)]
    f.write(json.dumps({'題號': k, '往返': 事實表.文(事) == t['表'], '角色': collections.Counter((r['角色'] for r in 帶)), '帶數列': len(帶), '有句號': sum((1 for r in 帶 if r['句號'] is not None or (r['行'] is None and r['子句']))), '問題': 事實表.查角色(事), '預期': sum((1 for r in 事 if r['實現'].startswith('預期'))), '怪': sum((1 for r in 事 if r['類'] == '?'))}, ensure_ascii=False) + '\n')
    f.flush()
f.close()
R = [json.loads(l) for l in open(出)]
R2 = [x for x in R if not x.get('無表')]
print(哪, len(R), '/', len(有), '｜往返相同', sum((x['往返'] for x in R2)), '/', len(R2))
c = collections.Counter()
for x in R2:
    c.update(x['角色'])
n = sum((x['帶數列'] for x in R2))
print('  帶數字的列', n, '｜有原句位置', sum((x['有句號'] for x in R2)), '｜認不得的列', sum((x['怪'] for x in R2)), '｜預期事件列', sum((x['預期'] for x in R2)))
print('  角色', c.most_common())
print('  角色檢查有話說的題', sum((1 for x in R2 if x['問題'])), [(x['題號'], x['問題'][0][:60]) for x in R2 if x['問題']][:5])
