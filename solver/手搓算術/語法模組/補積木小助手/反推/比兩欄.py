# -*- coding: utf-8 -*-
import sys, json, re, collections
from pathlib import Path
G = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(G))
from 取題 import 是保留
from 抽題 import 載帳本

def 主欄(d):
    ks = [k for k in d['結果'] if not k.endswith('（拆不了另報）')]
    return (ks[-1], ks[-2])
d1 = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
開名, 前名 = 主欄(d1)
開 = d1['結果'][開名]
if len(sys.argv) > 2:
    d2 = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8'))
    關名 = 主欄(d2)[0]
    關 = d2['結果'][關名]
else:
    關名 = 前名
    關 = d1['結果'][前名]
保留批 = {名 for 名, 塊 in 載帳本()['塊'].items() if 塊['用途'] == '保留'}

def 保留總數(欄):
    out = {}
    for b, v in 欄['各批'].items():
        m = re.fullmatch('批次([0-9]+)(?:_寫手A)?', b)
        批 = f'批次{int(m[1])}' if m else b
        if 批 in 保留批:
            out[b] = v
    return out
print('開欄', 開名[-12:], 開['統計'], '｜關欄', 關名[-12:], 關['統計'])
print('保留集各批（只看總數）：開', 保留總數(開))
print('                         關', 保留總數(關))
變 = collections.Counter()
a, b = (開['逐題（不含批次2）'], 關['逐題（不含批次2）'])
for k in a:
    if k not in b:
        continue
    x, y = (b[k]['判'], a[k]['判'])
    if x != y:
        hold = 是保留(k.removesuffix('#猜'))
        變[x, y, '保留' if hold else '開發'] += 1
        if not hold:
            print(f"  {k}: {x}→{y} 值 {a[k]['值']} 標 {a[k]['標']}  {str(a[k].get('拒因') or '')[:90]}")
print('變化', dict(變))
