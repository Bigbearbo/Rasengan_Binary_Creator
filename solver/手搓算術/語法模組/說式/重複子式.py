# -*- coding: utf-8 -*-
import collections
import json
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from 說式 import 式 as S
交換 = {'加', '乘'}

def 攤(n):
    if n[0] == '數':
        return n
    kids = [攤(x) for x in n[1:]]
    if n[0] in 交換:
        flat = []
        for k in kids:
            flat += list(k[1:]) if k[0] == n[0] else [k]
        kids = flat
    return (n[0],) + tuple(kids)

def 形(n):
    if n[0] == '數':
        v = n[1]
        return ('1' if v == 1 else '100' if v == 100 else '?', 0)
    子 = [形(x) for x in n[1:]]
    運 = 1 + sum((c for _, c in 子))
    字們 = [s for s, _ in 子]
    if n[0] in 交換 and len(set(字們)) == 1 and (len(字們) >= 2) and (字們[0] not in ('1', '100')):
        return (('Σ' if n[0] == '加' else 'Π') + f'({字們[0]})', 運)
    if n[0] in 交換:
        字們 = sorted(字們)
    return (f'{n[0]}(' + ', '.join(字們) + ')', 運)

def 子們(n, out):
    if n[0] == '數':
        return
    out.append(n)
    for x in n[1:]:
        子們(x, out)

def main():
    前 = int(next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--前=')), '10'))
    d = json.load(open(os.path.join(HERE, '影子_結果.json'), encoding='utf-8'))
    塊們 = collections.defaultdict(set)
    次 = collections.Counter()
    例 = {}
    見 = set()
    for 路, r in d['路'].items():
        for k, x in r['逐題'].items():
            if (k, x['式']) in 見:
                continue
            見.add((k, x['式']))
            try:
                樹 = 攤(S.讀式(x['式']))
            except S.解析不了:
                continue
            ns = []
            子們(樹, ns)
            本題 = set()
            for n in ns:
                s, c = 形(n)
                if c < 2 or s in 本題:
                    continue
                本題.add(s)
                塊們[s].add(x['塊'])
                次[s] += 1
                例.setdefault(s, f"{k}（{x['塊']}）：{x['式'][:120]}")
    排 = sorted(次, key=lambda s: (-len(塊們[s]), -次[s], len(s)))
    out = [{'形': s, '塊數': len(塊們[s]), '次數': 次[s], '塊': sorted(塊們[s]), '例': 例[s]} for s in 排[:max(前, 30)]]
    with open(os.path.join(HERE, '重複子式.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    for i, x in enumerate(out[:前], 1):
        print(f"{i:>2}. {x['形']}  塊 {x['塊數']}、次 {x['次數']}：{'、'.join(x['塊'][:6])}")
if __name__ == '__main__':
    main()
