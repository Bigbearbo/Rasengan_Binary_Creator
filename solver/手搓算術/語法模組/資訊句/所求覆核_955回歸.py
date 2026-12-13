# -*- coding: utf-8 -*-
import sys, json, time
from pathlib import Path
sys.path.insert(0, '__internal__/資訊句')
sys.path.insert(0, '__internal__/團隊系統')
import 回歸差集 as D, 團隊參數 as T
sp = Path(sys.argv[1])
t = time.time()
print(T.改('所求人物覆核_開', 0, 誰='Claude子代理-所求覆核守門'))
D._scan(sp / 'off.pkl', {}, '工作區')
print('off', round(time.time() - t))
print(T.改('所求人物覆核_開', 1, 誰='Claude子代理-所求覆核守門'))
D._scan(sp / 'on.pkl', {}, '工作區')
print('on', round(time.time() - t))
res = D.compare(sp / 'off.pkl', sp / 'on.pkl', ())
json.dump(res, open(sp / '955差集.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for lv in D.等級:
    print(D.摘要(res, lv))
    for r in res[lv]['題']:
        print('   ', r)
