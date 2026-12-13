# -*- coding: utf-8 -*-
import sys, json, time
from pathlib import Path
sys.path.insert(0, '__internal__/資訊句')
sys.path.insert(0, '__internal__/團隊系統')
import 回歸差集 as D, 團隊參數 as T
P = '價格並列_開'
sp = Path(sys.argv[1])
sp.mkdir(parents=True, exist_ok=True)
t = time.time()
print(T.改(P, 0, 誰='Claude 分身-#355價錢合計'))
D._scan(sp / 'off.pkl', {}, '工作區')
print('off', round(time.time() - t))
print(T.改(P, 1, 誰='Claude 分身-#355價錢合計'))
D._scan(sp / 'on.pkl', {}, '工作區')
print('on', round(time.time() - t))
res = D.compare(sp / 'off.pkl', sp / 'on.pkl', ())
json.dump(res, open(sp / '955差集.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for lv in D.等級:
    print(D.摘要(res, lv))
    for r in res[lv]['題']:
        print('   ', r)
