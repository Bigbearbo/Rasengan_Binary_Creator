# -*- coding: utf-8 -*-
import collections
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
新 = json.loads((HERE / 'result_修後.json').read_text(encoding='utf-8'))
舊 = json.loads((HERE / 'result_基線逐句讀.json').read_text(encoding='utf-8'))
P = [json.loads(x) for x in (HERE / '探針.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
cats = list(dict.fromkeys((p['類'] for p in P)))
n = {c: sum((1 for p in P if p['類'] == c)) for c in cats}

def 格(t):
    return '/'.join((f'{k}{v}' for k, v in sorted(t.items(), key=lambda kv: kv[0]))) if t else '-'
ents = ['主線', '逐句多路', '構式', '正規句', '規則先答']
print('| 類別（條數） | ' + ' | '.join(ents) + ' | 逐句讀·修前 | 逐句讀·修後 |')
print('|---|' + '---|' * (len(ents) + 2))
for c in cats:
    row = [格(新['表'][e][c]) for e in ents] + [格(舊['表']['逐句讀'][c]), 格(新['表']['逐句讀'][c])]
    print(f'| {c}（{n[c]}） | ' + ' | '.join(row) + ' |')
tot = lambda e: collections.Counter((r['狀態'] for r in 新['明細'][e].values()))
print('| **合計 91** | ' + ' | '.join((格(tot(e)) for e in ents)) + f" | {格(collections.Counter((r['狀態'] for r in 舊['明細']['逐句讀'].values())))} | {格(tot('逐句讀'))} |")
print()
print('拒因（各入口前 3，統一把數字去掉）')
for e in ents:
    c = collections.Counter((str(r['原因'])[:70] for r in 新['明細'][e].values() if r['狀態'] == '拒'))
    print(f'- {e}：' + '；'.join((f'{k}（{v}）' for k, v in c.most_common(3))))
print()
print('逐句讀 成績：修前', 舊['逐句讀成績']['過'], '/', 舊['探針數'], '｜修後', 新['逐句讀成績']['過'], '/', 新['探針數'], '｜單句題答案：', 新['逐句讀成績']['單句題答對'], '答對、答拒', 新['逐句讀成績']['單句題答拒'])
