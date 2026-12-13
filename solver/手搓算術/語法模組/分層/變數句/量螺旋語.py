# -*- coding: utf-8 -*-
import json
import re
import sys
import collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
G = HERE.parent.parent
sys.path.insert(0, str(G))
sys.path.insert(0, str(HERE))
import 卡行 as K
import 變數句 as V
import 螺旋語互轉 as S
from 量圓回 import 開發
計, 卡計, 因, 因例 = (collections.Counter(), collections.Counter(), collections.Counter(), {})
概念計 = collections.Counter()
螺卡們, 對照, 例 = ([], [], [])
for k, x in 開發.items():
    卡 = list(x['卡'])
    try:
        對 = S.卡逐行轉資訊句(卡)
    except Exception as e:
        卡計['翻譯例外'] += 1
        因['翻譯例外'] += 1
        因例.setdefault('翻譯例外', (k, str(e)[:120]))
        continue
    全 = True
    新卡 = []
    for o, l, 尾 in 對:
        本 = l.strip()[:S.J._body_end(l.strip())]
        if l.lstrip().startswith('參考算法('):
            計['參考算法行（不是資訊句，另計）'] += 1
            新卡.append(本 + 尾)
            continue
        計['行'] += 1
        if o is None:
            q = S.J.parse_one(l)
            why = str(q['參數'][1]) if len(q['參數']) > 1 else '未讀'
            m = re.search('不認得的概念 (\\S+?)[）)]|(\\S+) 允許 \\[[\\d, ]*\\] 個參數，收到 (\\d+)', why)
            r = '不認得：' + m.group(1) if m and m.group(1) else f'參數數：{m.group(2)}/{m.group(3)}' if m else why[:30]
            計['缺口'] += 1
            因[r] += 1
            因例.setdefault(r, (k, l[:140]))
            全 = False
            新卡.append(本 + 尾)
            continue
        try:
            句 = S.物件轉變數句(o)
            中 = S.J._one(o, False) + '。'
            o2 = S.變數句轉物件(句)
            中2 = S.J._one(o2, False) + '。'
            句2 = S.物件轉變數句(S.J.parse_one(中2))
        except Exception as e:
            計['互轉失敗'] += 1
            r = '互轉失敗：' + type(e).__name__ + '：' + re.sub('[:：（(].*', '', str(e))[:30]
            因[r] += 1
            因例.setdefault(r, (k, l[:100] + ' ｜ ' + str(e)[:80]))
            全 = False
            新卡.append(本 + 尾)
            continue
        if 中2 == 中 and 句2 == 句:
            計['圓回'] += 1
            概念計[o['概念']] += 1
        else:
            計['不一致'] += 1
            r = '不一致：' + o['概念']
            因[r] += 1
            因例.setdefault(r, (k, 中[:80] + ' ⇒ ' + 句[:80] + ' ⇒ ' + 中2[:80]))
            全 = False
        英 = S.J._one(o2, True)
        dl, de = (K.剖(本 + '.'), K.剖(英 + '.'))
        if dl and de and (K.正規(dl) == K.正規(de)) and (K.行字(dl) != K.行字(de)):
            計['卡行照寫手參數個數'] += 1
            英 = K.行字(dl)
        新卡.append(英 + 尾)
        if len(對照) < 600:
            對照.append({'題號': k, '卡': next((c for c in 卡 if c.strip().startswith(l.split('(')[0])), '')[:200], '英文式': S.J._one(o, True) + '.', '中文式': 中, '變數句': 句})
    卡計['全進螺旋語' if 全 else '有缺口行'] += 1
    螺卡們.append({'題號': k, '卡': 新卡})
    if 全 and len(例) < 20:
        例.append({'題號': k, '原卡': 卡, '中文式': [S.J._one(o, False) + '。' for o, *_ in 對 if o], '變數句': [S.物件轉變數句(o) for o, *_ in 對 if o]})
輸出 = HERE / '結果'
輸出.mkdir(exist_ok=True)
with open(輸出 / '讀回卡_螺旋語.jsonl', 'w', encoding='utf-8') as fo:
    for r in 螺卡們:
        fo.write(json.dumps(r, ensure_ascii=False) + '\n')
json.dump(對照, open(輸出 / '四種寫法對照.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(例, open(輸出 / '螺旋語例.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
總 = {'行': dict(計), '卡': dict(卡計), '概念（圓回的行）': 概念計.most_common(), '缺口': 因.most_common(60), '缺口例': {k: 因例[k] for k, _ in 因.most_common(60)}}
json.dump(總, open(輸出 / '螺旋語互轉.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({'行': dict(計), '卡': dict(卡計)}, ensure_ascii=False))
print('概念', 概念計.most_common(30))
for r, n in 因.most_common(30):
    print(' ', n, r, '|', 因例[r][0], 因例[r][1][:150])
