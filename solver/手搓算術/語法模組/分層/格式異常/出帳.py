# -*- coding: utf-8 -*-
import json, collections, random
from pathlib import Path
H = Path(__file__).resolve().parent
LAY = H.parent
可修 = {'連字號後空格', '空格在標點前', '連續空格', '標點重複', '標點後無空格', '符號前後空格異常', '數字單位黏連', '小寫句首'}
cand = {}
for l in open(H / '候選.jsonl', encoding='utf-8'):
    d = json.loads(l)
    cand[d['題號']] = d
rows = [json.loads(l) for l in open(H / '模型判讀.jsonl', encoding='utf-8')]
with open(LAY / '格式異常帳.jsonl', 'w', encoding='utf-8') as f:
    for r in rows:
        f.write(json.dumps({'題號': r['題號'], '類型': r['類型'], '原片段': r['原片段'], '建議片段': r['fixed'], '模型判斷': ('是格式錯誤:' if r['error'] else '非錯誤:') + str(r['kind']), '程式規則能不能修': r['類型'] in 可修}, ensure_ascii=False) + '\n')
tot = collections.Counter()
真 = collections.Counter()
ex = collections.defaultdict(list)
for k, d in cand.items():
    for n, _ in d['候選']:
        tot[n] += 1
sent = collections.Counter()
for r in rows:
    sent[r['類型']] += 1
    if r['error']:
        真[r['類型']] += 1
        ex[r['類型']].append(r)
random.seed(1)
L = ['# 格式異常摘要（格式異常掃描第一任，只列清單，未改任何引擎／題庫）', '', f'程式掃 train＋外池共 14766 題，{len(cand)} 題有候選；NIM 判讀 {len(rows)} 個片段（解析成功者）。', '', '| 類型 | 程式候選次數 | NIM 判了 | 判為真錯 | 程式能修 |', '|---|---|---|---|---|']
for n, c in tot.most_common():
    L.append(f"| {n} | {c} | {sent[n]} | {真[n]} | {('能' if n in 可修 else '否')} |")
L.append('')
for n in tot:
    L.append(f'## {n}')
    for r in random.sample(ex[n], min(2, len(ex[n]))):
        L.append(f"- {r['題號']}：`{r['原片段']}` -> `{r['fixed']}`")
    if not ex[n]:
        L.append('- （NIM 沒判為真錯的例子）')
L += ['', '## 建議加正規化的類型', '依真錯率與題量排序，見上表；純空白／標點類（連字號後空格、空格在標點前、連續空格、標點重複）程式可安全正規化，數字單位黏連要另判。']
Path('__internal__/格式異常摘要.md').write_text('\n'.join(L), encoding='utf-8')
print('\n'.join(L))
