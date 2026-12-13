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
from 取題 import 開發題
卡夾 = G / '正版卡'
開發 = {題['題號']: 題 for 題 in 開發題()}
來源 = {}
for k, 題 in 開發.items():
    批 = 題['批次']
    來源[k] = f'{批}_寫手A' if 批.startswith('批次') else Path(批).stem
sys.path.insert(0, str(卡夾))
import 所求覆寫 as _覆
import 事實補行 as _補
for _k, _新 in _覆.載入().items():
    if _k in 開發:
        開發[_k] = dict(開發[_k], 卡=list(_新))
for _k, _新 in _補.載入(開發, 來源).items():
    開發[_k] = dict(開發[_k], 卡=list(_新))
if '--不要假設情境' not in sys.argv:
    import 假設情境 as _假
    for _k, _新 in _假.載入().items():
        if _k in 開發:
            開發[_k] = dict(開發[_k], 卡=list(_新))
所有 = [d for x in 開發.values() for d in (K.剖(l) for l in x['卡']) if d]
V.學參數數(所有)

def 比(a, b):
    return K.正規({'謂': a['謂'], '參': a['參']}) == K.正規({'謂': b['謂'], '參': b['參']})
if __name__ == '__main__':
    行計, 卡計, 因, 因例, 讀回卡, 例 = (collections.Counter(), collections.Counter(), collections.Counter(), {}, [], [])
    內聯數 = 0
    for k, x in 開發.items():
        卡 = list(x['卡'])
        try:
            句們, n, 標準 = V.說卡(卡, 簡潔=True)
        except V.說不出 as e:
            卡計['說不出'] += 1
            r = re.sub('[:：].*', '', str(e))
            因[r] += 1
            因例.setdefault(r, (k, str(e)[:120]))
            continue
        內聯數 += n
        ok卡, 新卡 = (True, [])
        for (句, 引, 標, i), d in zip(句們, 標準):
            行計['行'] += 1
            try:
                b = V.補尾(V.讀句(句))
            except Exception as e:
                ok卡 = False
                r = '讀不懂：' + re.sub('[:：].*', '', str(e))[:30]
                因[r] += 1
                因例.setdefault(r, (k, 句[:140]))
                continue
            if 比(d, b):
                行計['圓回'] += 1
                if K.行字(d) == K.行字(b):
                    行計['逐字相同（含尾端 -）'] += 1
                else:
                    因例.setdefault('尾端 - 不同', (k, K.行字(d)[:100] + ' vs ' + K.行字(b)[:100]))
                    因['尾端 - 不同'] += 1
            else:
                ok卡 = False
                r = f"不一致：{d['謂']}"
                因[r] += 1
                因例.setdefault(r, (k, 句[:100] + ' ⇒ ' + K.行字(b)[:100] + ' vs ' + K.行字(d)[:100]))
            尾 = (f' "{引}"' if 引 is not None else '') + (f' {標}' if 標 else '')
            新卡.append(K.行字(b) + '.' + 尾)
        卡計['圓回' if ok卡 else '不一致'] += 1
        讀回卡.append({'題號': k, '卡': 新卡})
        if len(例) < 30 and ok卡:
            例.append({'題號': k, '原卡': 卡, '句': [s for s, *_ in 句們], '讀回': 新卡})
    輸出 = HERE / '結果'
    輸出.mkdir(exist_ok=True)
    with open(輸出 / '讀回卡.jsonl', 'w', encoding='utf-8') as fo:
        for r in 讀回卡:
            fo.write(json.dumps(r, ensure_ascii=False) + '\n')
    總 = {'開發卡': len(開發), '卡': dict(卡計), '行': dict(行計), '內聯衍生行': 內聯數, '原因': 因.most_common(20), '原因例': {k: 因例[k] for k, _ in 因.most_common(20)}}
    json.dump(總, open(輸出 / '圓回.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(例, open(輸出 / '例.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({k: 總[k] for k in ('開發卡', '卡', '行', '內聯衍生行')}, ensure_ascii=False))
    for r, n in 因.most_common(12):
        print(n, r, '|', 因例[r][0], 因例[r][1][:200])
