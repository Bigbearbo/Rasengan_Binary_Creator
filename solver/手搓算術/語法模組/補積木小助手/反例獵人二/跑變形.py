# -*- coding: utf-8 -*-
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['排程誰'] = 'Claude子代理-反例獵人第二輪'
sys.path.insert(0, '__internal__/分層')
import 量跑
卡檔 = os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else '候選卡_1202.jsonl')
ids = [json.loads(l)['題號'] for l in open(卡檔, encoding='utf-8') if l.strip()]
路, d = 量跑.跑(['--只問未知', '--方言', '--卡檔=' + 卡檔, '--只題=' + ','.join(ids), '--標籤=反例獵人1202'], 逾時秒=1500)
print('結果檔', 路)
json.dump(d, open(os.path.join(HERE, '主鏈結果_1202.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
