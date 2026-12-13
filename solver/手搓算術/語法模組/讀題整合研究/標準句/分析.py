# -*- coding: utf-8 -*-
import collections, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
res = json.load(open(HERE / sys.argv[1], encoding='utf-8'))
k = int(next((a for a in sys.argv[2:] if a.isdigit()), 3))
人名守門 = '--人名守門' in sys.argv
rows_by_id = {}
for f in ('樣本_200.jsonl', '變形_20.jsonl'):
    p = HERE / f
    if p.exists():
        for l in open(p, encoding='utf-8'):
            r = json.loads(l)
            rows_by_id[r['id']] = r
停 = {'There', 'Each', 'The', 'A', 'An', 'How', 'He', 'She', 'They', 'It', 'His', 'Her', 'Their', 'I', 'We', 'If', 'When', 'On', 'In'}

def 新名字(d):
    r = rows_by_id.get(d['id'])
    if not r or not d.get('標準句'):
        return []
    原 = set(re.findall('\\b[A-Z][a-z]+\\b', ' '.join(r['前文']) + ' ' + r['原句']))
    原 |= {w.lower() for w in 原}
    新 = set(re.findall('\\b[A-Z][a-z]+\\b', ' '.join(d['標準句']))) - 停
    return sorted((n for n in 新 if n not in 原 and n.lower() not in 原))

def 結(d):
    j = d['結果'].split('：')[0]
    if 人名守門 and j in ('讀對', '部分', '讀錯', '沒讀') and 新名字(d):
        return '擋'
    return j
print('總計', len(res), dict(collections.Counter((結(d) for d in res))), '（人名守門）' if 人名守門 else '')
print('原判 × 結果')
ct = collections.defaultdict(collections.Counter)
for d in res:
    ct[d['原判']][結(d)] += 1
for o, v in ct.items():
    print(' ', o, sum(v.values()), dict(v))
by = collections.defaultdict(collections.Counter)
for d in res:
    by['其他動詞' if d['群'].startswith('其他動詞') else d['群']][結(d)] += 1
print('依群（句型）')
for g, v in sorted(by.items(), key=lambda kv: -sum(kv[1].values())):
    print(f'  {g:10s} {sum(v.values()):3d} {dict(v)}')
byp = collections.defaultdict(collections.Counter)
for d in res:
    if d.get('型'):
        for p in set((str(x) for x in d['型'])):
            byp[p][結(d)] += 1
print('依標準句型（每句可含多型）')
for p, v in sorted(byp.items(), key=lambda kv: -sum(kv[1].values())):
    print(f'  p{p:>3s} {sum(v.values()):3d} {dict(v)}')
print('\n例（每類 %d）' % k)
shown = collections.Counter()
for d in res:
    r = 結(d)
    if shown[r] >= k:
        continue
    shown[r] += 1
    print(f"[{r}] {d['id']} 群={d['群']} 原判={d['原判']}")
    print('   原句:', d['原句'])
    print('   標準句:', d.get('標準句'), '型', d.get('型'), '多出數字', d.get('多出數字'), '新名字', 新名字(d))
    print('   讀出:', d.get('標準句讀'), '→', d.get('標準句判'))
    print('   卡行:', [c.split('. "')[0] for c in d['卡行']])
    print('   原句直接讀:', d['原句讀'][:3], '→', d['原句讀判'])
