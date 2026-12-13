# -*- coding: utf-8 -*-
import collections, json, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(MOD / '資訊句'))
sys.path.insert(0, str(MOD / '句法讀題'))
import 混合入口_守門 as G
qs = {x['id']: x['q'] for x in json.loads((HERE / '考卷.json').read_text(encoding='utf-8'))}
raw = json.loads((MOD / '句法讀題' / '解壓' / '資料_1577_解壓.json').read_text(encoding='utf-8'))['題']
import 範圍守門 as RG
for p, d in raw.items():
    if RG.可用(p, d['q']):
        qs[p] = d['q']
if '全量' in sys.argv:
    qs = {}
    for i, x in enumerate(open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8')):
        q = json.loads(x)['question']
        if RG.可用(f'train-{i}', q):
            qs[f'train-{i}'] = q
pipeline = G._載入(None)[0]
cert, rel, qrel, ex, per = (collections.Counter(), collections.Counter(), collections.Counter(), {}, {})
t0 = time.time()
for k, q in qs.items():
    try:
        with G._換入():
            dec = pipeline.translate(q, domain='gsm')
    except Exception as e:
        cert['例外'] += 1
        continue
    st = dec.get('state_table') or {}
    if not st.get('facts'):
        cert['無 state_table'] += 1
        continue
    c = G.certificate(q, dec)
    cert[c] += 1
    for f in st['facts']:
        rel[f.get('relation')] += 1
        ex.setdefault(f.get('relation'), f)
    qq = st.get('query') or {}
    qrel[qq.get('relation')] += 1
    ex.setdefault('Q:' + str(qq.get('relation')), qq)
    per[k] = {'證書': c, 'facts': st['facts'], 'query': qq, 'plan': dec.get('program_plan')}
out = {'題數': len(qs), '證書': dict(cert), 'facts關係': dict(rel.most_common()), 'query關係': dict(qrel.most_common()), '例': ex, '秒': round(time.time() - t0)}
(HERE / ('W109關係普查_全量.json' if '全量' in sys.argv else 'W109關係普查.json')).write_text(json.dumps({**out, '逐題': per}, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
print(json.dumps({k: v for k, v in out.items() if k != '例'}, ensure_ascii=False))
