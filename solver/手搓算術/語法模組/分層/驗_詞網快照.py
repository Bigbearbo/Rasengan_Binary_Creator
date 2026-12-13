# -*- coding: utf-8 -*-
import json
from 分層 import 詞網快照 as Q, 圈, 名稱對齊 as N, 常識工具 as T
現查 = {'上位': lambda k: 圈._上位現查(k), '連': lambda k: 圈._連現查(*k.split('\x1f')), '食物義': lambda k: N._有食物義現查(k), '第一義在': lambda k: N._第一義在現查(*k.split('\x1f')), '定義數': lambda k: T._定義數現查(*k.split('\x1f'))}
d = json.loads(Q._檔.read_text(encoding='utf-8'))
總 = 錯 = 0
for 類, 桶 in d['查'].items():
    for k, v in 桶.items():
        總 += 1
        if Q._解(v) != 現查[類](k):
            錯 += 1
            if 錯 <= 5:
                print('不同', 類, repr(k), v)
print(f"快照 {總} 筆，和 WordNet 現查不同 {錯} 筆；版本 {d.get('WordNet版本')}")
