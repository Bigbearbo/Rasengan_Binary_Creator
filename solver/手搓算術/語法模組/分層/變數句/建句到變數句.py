# -*- coding: utf-8 -*-
import json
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
源 = G / '讀題整合研究' / '讀題器資料' / 'v1' / '句到卡.jsonl'
出 = G / '讀題整合研究' / '讀題器資料' / 'v1' / '句到變數句.jsonl'
計 = collections.Counter()
with open(出, 'w', encoding='utf-8') as fo:
    for l in 源.read_text(encoding='utf-8').splitlines():
        x = json.loads(l)
        if not str(x.get('寫法', '')).startswith('正版卡'):
            continue
        計['正版卡寫法句'] += 1
        句們, 中們, ok = ([], [], True)
        for c in x['卡行']:
            d = K.剖(c if c.rstrip().endswith(('.', '"')) or '#' in c else c + '.')
            if d is None:
                ok = False
                break
            try:
                s = V.說行(d)
                b = V.補尾(V.讀句(s))
            except Exception:
                ok = False
                break
            if K.正規({'謂': d['謂'], '參': d['參']}) != K.正規({'謂': b['謂'], '參': b['參']}):
                ok = False
                break
            句們.append(s)
            try:
                對 = S.卡轉資訊句([K.行字(d) + '.'])
                中們.append(S.J._one(對[0][0], False) + '。' if 對 and 對[0][0] else None)
            except Exception:
                中們.append(None)
        if not ok:
            計['說不出或讀不回'] += 1
            continue
        計['收'] += 1
        計['收_' + x['切']] += 1
        fo.write(json.dumps({'題號': x['題號'], '句號': x['句號'], '英文句': x['英文句'], '變數句': 句們, '卡行': x['卡行'], '資訊句中文式': 中們, '切': x['切'], '來源': x.get('來源')}, ensure_ascii=False) + '\n')
print(dict(計))
