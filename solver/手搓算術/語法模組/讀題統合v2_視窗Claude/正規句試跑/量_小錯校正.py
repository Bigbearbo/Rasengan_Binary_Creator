# -*- coding: utf-8 -*-
import sys, os, json, re, collections, random
from fractions import Fraction as F
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GM = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [GM, os.path.join(GM, '資訊句')]
from 分層 import 正規句 as N, 轉換層 as C
import 小錯校正 as K
d = json.load(open(os.path.join(GM, '讀題整合研究', 'result_標準說法改寫_A.json'), encoding='utf-8'))

def 切(t):
    return [x.strip().replace('§', '.') for x in re.findall('[^.?!]+(?:\\.(?=\\d)[^.?!]+)*[.?!]', re.sub('\\b(Mr|Mrs|Ms|Dr|St)\\.', '\\1§', t))]

def 判(句們, g):
    卡 = N.讀(句們)
    未 = {s['句號'] for s in 卡 if s['概念'] == '未讀'}
    try:
        r = C.答(卡, 開=C.寬, 行守門=C.層守門(卡))
    except Exception as e:
        return ('拒', 未, None)
    if r['status'] != 'ok':
        return ('拒', 未, None)
    try:
        ok = F(r['value']) == F(str(g).replace(',', ''))
    except Exception:
        ok = False
    return ('對' if ok else '錯', 未, r['value'])
結果 = {}
for 後端 in ('無', '規則', '距離'):
    統 = collections.Counter()
    壞統 = collections.Counter()
    救句 = []
    退 = []
    逐 = []
    剩 = collections.Counter()
    for k, v in d['逐題'].items():
        試 = [x for x in (v.get('改寫器') or {}).get('試', []) if x.get('改寫')]
        if not 試:
            continue
        rs = []
        for x in 試:
            原 = 切(x['改寫'])
            if 後端 == '無':
                新, 改們 = (原, [[] for _ in 原])
            else:
                新, 改們 = K.校正全部(原, 後端)
            r = 判(新, v['標答'])
            r0 = 判(原, v['標答'])
            for i, (a, b, c) in enumerate(zip(原, 新, 改們), 1):
                if i in r0[1] and i not in r[1]:
                    救句.append({'題': k, '原': a, '新': b, '規則': [y['規則'] for y in c]})
                if c and c[0]['規則'] == '守門退回':
                    退.append({'題': k, '原': a, '建議': c[0]['改後'], '原因': c[0]['原因']})
            rs.append((r, x))
        剩[min((len(r[0][1]) for r in rs))] += 1
        好 = [r for r in rs if not r[1].get('拒因')] or rs
        最 = next((r for r in 好 if r[0][0] == '對'), None) or next((r for r in 好 if r[0][0] == '錯'), None) or 好[0]
        壞 = not str(最[1].get('拒因')).startswith('程式讀不出：第')
        (壞統 if 壞 else 統)[最[0][0]] += 1
        逐.append({'題': k, '判': 最[0][0], '值': 最[0][2], '改壞': 壞})
    自改 = sum((1 for x in 救句 if x['規則']))
    print(後端, '｜每題最好一份還剩幾句未讀', sorted(剩.items()), '｜讀進去的句裡本句有改', 自改, '、前句改了連帶讀進', len(救句) - 自改)
    結果[後端] = {'剩未讀分布': dict(剩), '讀進去_本句有改': 自改, '沒讀出50': dict(統), '改壞18': dict(壞統), '讀進去的句數': len(救句), '守門退回句數': len(退), '救句': 救句, '退回': 退, '逐題': 逐}
    print(後端, '｜沒讀出組', dict(統), '｜改壞組', dict(壞統), '｜原未讀→讀進去句', len(救句), '｜守門退回句', len(退))
json.dump(結果, open(os.path.join(HERE, 'result_小錯校正_A.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
