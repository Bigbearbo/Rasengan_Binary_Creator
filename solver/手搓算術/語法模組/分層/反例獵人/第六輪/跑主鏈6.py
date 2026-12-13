# -*- coding: utf-8 -*-
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
語法 = '__internal__/語法模組'
sys.path.insert(0, '__internal__/團隊系統')
sys.path.insert(0, os.path.join(語法, '分層'))
from 排程守門 import 守門
守門('獵人六', '反例獵人六 主鏈（原題＋變形，--只題 局部）', mb=450, 分=1, 重=False)
import 量跑
卡檔 = os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else '變形卡_6.jsonl')
出 = os.path.join(HERE, sys.argv[2] if len(sys.argv) > 2 else '主鏈結果_6.json')
卡 = [json.loads(l) for l in open(卡檔, encoding='utf-8') if l.strip()]
原 = sorted({x['原題'] for x in 卡})
ids = 原 + [x['題號'] for x in 卡]
路, 資料 = 量跑.跑(['--只問未知', '--方言', '--只題=' + ','.join(ids), '--卡檔=' + 卡檔, '--標籤=獵人六'], 逾時秒=3000)
json.dump(資料, open(出, 'w', encoding='utf-8'), ensure_ascii=False)
print('結果檔', 路, '→', 出)
