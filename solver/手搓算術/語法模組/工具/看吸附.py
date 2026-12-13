# -*- coding: utf-8 -*-
import os
import sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import 吸附 as J

def 印(q):
    r = J.讀(q)
    print('── 吸附過程')
    for i, x in enumerate(r['過程'], 1):
        print(f'{i:>3}. {x}')
    if r['未讀']:
        print('── 未讀修飾（待寫概念）')
        for x in r['未讀']:
            print('    ', x)
    print('── 關係物件')
    for g in r['關係']:
        參 = '，'.join((f'{k} {v}' for k, v in g['槽'].items()))
        標 = ''.join((f'〔{k}〕' for k in ('每', '合計', '未實現') if g.get(k)))
        print(f"    {g['概念']}（{參}）{標}@{g['來源']}" + ('  ← 問' if g.get('問') else ''))
    for ID, d in r['集合'].items():
        print(f"    集合 {ID}：成員 {d['成員'] or '未定'}，基數 {d['基數']}")
    a = J.解(q)
    print('── 答', '不答（缺主幹或算不出，交下一條路）' if a is None else f"整題標拒：{a['拒']}" if a.get('拒') else a['值'])
    if a:
        print('   ', a['過程'][0])
if __name__ == '__main__':
    印(' '.join(sys.argv[1:]) if len(sys.argv) > 1 else 'Box A and Box B together hold 30 crayons. Box A contains 12 crayons. Later, Mia puts 6 more crayons into Box B. How many crayons are in Box B now?')
