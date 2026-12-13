# -*- coding: utf-8 -*-
import sys, os, json
sys.dont_write_bytecode = True
from fractions import Fraction as F
G = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path[:0] = [G, os.path.join(G, '資訊句')]
import 解析 as J
from 分層 import 轉換層 as C
out = []
for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '中文卡_17.jsonl'), encoding='utf-8'):
    x = json.loads(l)
    ps = J.parse(x['卡'])
    守 = C.層守門(ps)
    row = {'題號': x['題號'], '種類': x['種類'], '標答': x['標答']}
    for 模, 開 in (('嚴', None), ('寬', C.寬)):
        r = C.答(ps, 開=開, 行守門=守)
        row[模] = ('對' if F(r['value']) == F(x['標答']) else f"錯（{r['value']}）") if r['status'] == 'ok' else '拒：' + str(r.get('reason'))[:40]
    out.append(row)
    print(row['題號'], row['種類'], '｜嚴', row['嚴'], '｜寬', row['寬'])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'result_中文試跑.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
