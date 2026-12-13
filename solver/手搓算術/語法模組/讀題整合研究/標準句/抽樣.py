# -*- coding: utf-8 -*-
import json, random, sys, collections
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 工具 as T
import 取題
JL = HERE.parent / 'P線' / '逐句_P三新判句時點.jsonl'
random.seed(355)
rows = [json.loads(l) for l in open(JL, encoding='utf-8')]
rows = [r for r in rows if r['判'] in ('沒讀', '讀錯') and (not 取題.是保留(r['題']))]
by = collections.defaultdict(list)
for r in rows:
    g = r['群']
    g = '其他動詞' if g.startswith('其他動詞') else g
    by[g].append(r)
tot = len(rows)
目標 = 200
配額 = {}
for g, v in by.items():
    配額[g] = max(8, round(目標 * len(v) / tot))
while sum(配額.values()) > 目標:
    g = max(配額, key=配額.get)
    配額[g] -= 1
while sum(配額.values()) < 目標:
    g = max(by, key=lambda x: len(by[x]) - 配額[x])
    配額[g] += 1
pick = []
for g, q in 配額.items():
    v = by[g]
    讀錯 = [r for r in v if r['判'] == '讀錯']
    沒讀 = [r for r in v if r['判'] == '沒讀']
    random.shuffle(讀錯)
    random.shuffle(沒讀)
    k1 = min(len(讀錯), max(1, round(q * 0.35)))
    k0 = min(len(沒讀), q - k1)
    k1 = min(len(讀錯), q - k0)
    pick += 讀錯[:k1] + 沒讀[:k0]
已 = {(r['題'], r['句號']) for r in pick}
剩 = [r for r in rows if (r['題'], r['句號']) not in 已 and r['群'] in ('have', 'rate', 'buy', 'price', 'change／移轉')]
random.shuffle(剩)
pick += 剩[:目標 - len(pick)]
pairs, _, _, _ = T.Q.對照()
idx = {(p['題'], p['句號']): p for p in pairs}
out = []
for r in pick:
    p = idx.get((r['題'], r['句號']))
    if not p:
        continue
    out.append({'id': f"{r['題']}#{r['句號']}", '題': r['題'], '句號': r['句號'], '原句': r['原句'], '卡行': r['卡行'], '群': r['群'], '原判': r['判'], '原讀出': r['讀出'], '前文': p['全句'][max(0, r['句號'] - 3):r['句號'] - 1], '全句': p['全句']})
random.shuffle(out)
(HERE / '樣本_200.jsonl').write_text('\n'.join((json.dumps(x, ensure_ascii=False) for x in out)), encoding='utf-8')
print(len(out), dict(collections.Counter(('其他動詞' if x['群'].startswith('其他動詞') else x['群'] for x in out))), dict(collections.Counter((x['原判'] for x in out))))
