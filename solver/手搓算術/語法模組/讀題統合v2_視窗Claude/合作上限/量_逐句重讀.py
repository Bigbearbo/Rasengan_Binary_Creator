# -*- coding: utf-8 -*-
import sys, os, json, collections, copy, re
sys.dont_write_bytecode = True
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
GM = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [GM, os.path.join(GM, '資訊句'), HERE]
import 解析 as J
from 分層 import 閱讀測驗 as T, 轉換層 as C
from 夥伴 import 假夥伴, 正
P = {d['id']: d for d in json.load(open(sys.argv[1], encoding='utf-8'))}
g = json.load(open(sys.argv[2], encoding='utf-8'))
金 = {}
for f in ('正版卡_共用.jsonl', '批次1_寫手A.jsonl'):
    for l in open(os.path.join(GM, '正版卡', f), encoding='utf-8'):
        if l.strip():
            x = json.loads(l)
            金.setdefault(x['題號'], x['卡'])

def 判(r, k):
    return '拒' if r['status'] != 'ok' else '對' if F(r['value']) == F(str(g[k]).replace(',', '')) else '錯'

def 算(卡):
    return C.答(卡, 開=C.全功能, 行守門=C.層守門(卡))

def 挑(卡, 句們, 寫過):
    r = 算(卡)
    why = str(r.get('reason') or '')
    m = re.search('第 (\\d+) 句', why)
    序 = ([int(m.group(1))] if m else []) + [s.get('句號') for s in 卡 if s.get('概念') == '未讀'] + [s.get('句號') for s in 卡 if s.get('概念') == '問題'] + 句們
    return next((n for n in 序 if n in 句們 and n not in 寫過), None)

def 修(舊, 正版, 停法):
    卡, 寫過 = (copy.deepcopy(舊), [])
    句們 = sorted({s.get('句號') for s in 舊 + 正版 if isinstance(s.get('句號'), int) and s.get('句號') > 0})
    常 = [s for s in 正版 if s.get('出處') == '常識']
    for _ in range(len(句們) + 1):
        r = 算(卡)
        if r['status'] == 'ok' and (停法 == 'A' or (假夥伴(正版).全同(卡) and 正([s for s in 卡 if s.get('概念') == '問題'][0]['參數']) == 正([s for s in 正版 if s.get('概念') == '問題'][0]['參數']))):
            break
        n = 挑(卡, 句們, 寫過)
        if n is None:
            break
        寫過.append(n)
        卡 = [s for s in 卡 if s.get('句號') != n] + [copy.deepcopy(s) for s in 正版 if s.get('句號') == n]
        if len(寫過) == 1:
            卡 += [copy.deepcopy(s) for s in 常 if s not in 卡]
        卡.sort(key=lambda s: (s.get('概念') == '問題', s.get('句號') or 0))
    return (卡, 寫過, len(句們))
for 停法 in ('A', 'B'):
    統 = collections.Counter()
    寫 = []
    全 = []
    逐 = []
    for k, 卡行 in sorted(金.items()):
        d = P.get(k)
        if not d or not (d['reads'].get('A') or {}).get('lines'):
            continue
        try:
            舊 = J.parse(d['reads']['A']['lines'])
            正版 = C.常識行(J.parse(卡行))
        except Exception:
            continue
        前 = 判(算(舊), k)
        卡, 寫過, 句數 = 修(舊, 正版, 停法)
        後 = 判(算(卡), k)
        統[前, 後] += 1
        寫.append(len(寫過))
        全.append(句數)
        逐.append({'題號': k, '前': 前, '後': 後, '重寫句數': len(寫過), '題目句數': 句數})
    n = len(逐)
    print(f"停法 {停法}｜{n} 題｜前 {dict(collections.Counter((x['前'] for x in 逐)))} → 後 {dict(collections.Counter((x['後'] for x in 逐)))}")
    print(f'   平均重寫 {sum(寫) / n:.2f} 句／題目平均 {sum(全) / n:.2f} 句（整張重寫＝{sum(全)} 句，實際重寫 {sum(寫)} 句＝{100 * sum(寫) / sum(全):.0f}%）｜一句都不用重寫 {sum((1 for x in 寫 if x == 0))} 題、重寫 1 句 {sum((1 for x in 寫 if x == 1))}、2 句 {sum((1 for x in 寫 if x == 2))}、全部重寫 {sum((1 for a, b in zip(寫, 全) if a >= b))}')
    json.dump({'停法': 停法, '逐題': 逐}, open(os.path.join(HERE, f'result_逐句重讀_{停法}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
正卡 = collections.Counter()
for k, 卡行 in sorted(金.items()):
    if k in P and (P[k]['reads'].get('A') or {}).get('lines'):
        try:
            正卡[判(算(C.常識行(J.parse(卡行))), k)] += 1
        except Exception:
            pass
print('對照：整張都用正版卡 →', dict(正卡))
