# -*- coding: utf-8 -*-
import sys, json, time
from pathlib import Path
sys.path.insert(0, '__internal__/資訊句')
sys.path.insert(0, '__internal__/團隊系統')
import 回歸差集 as D, 團隊參數 as T
PS = ['補缺_多所求_開', '補缺_遺失累計_開', '補缺_成本反推_開']
WHO = 'Claude 分身-#355程式腦模擬補缺'
sp = Path(sys.argv[1])
sp.mkdir(parents=True, exist_ok=True)
t = time.time()
for p in PS:
    print(T.改(p, 0, 誰=WHO))
D._scan(sp / 'off.pkl', {}, '工作區')
print('off', round(time.time() - t))
for p in PS:
    print(T.改(p, 1, 誰=WHO))
D._scan(sp / 'on.pkl', {}, '工作區')
print('on', round(time.time() - t))
res = D.compare(sp / 'off.pkl', sp / 'on.pkl', ())
json.dump(res, open(sp / '955差集.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for lv in D.等級:
    print(D.摘要(res, lv))
    for r in res[lv]['題']:
        print('   ', r)
