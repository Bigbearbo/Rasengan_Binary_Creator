# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import sys
import time
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
倉鼠 = '__internal__/詞層'
for p in (str(HERE), str(MOD), '__internal__/ai-call', 倉鼠):
    if p not in sys.path:
        sys.path.insert(0, p)
import 填表讀題 as T
import 填表_取題100_v9 as V9
import 填表_取題100_v7 as V7
import 填表_取題100_v6 as V6
import 填表_取題100_v5 as V5
OUT = T.OUTD / 'result_倉鼠對照.json'

def 鼠答(bodies):
    import 組譯 as A
    import 參考 as R
    try:
        e = A.編任一(bodies)
    except Exception as ex:
        return {'判': 'REFUSE', '值': None, '因': str(ex)[:120], '階段': '組譯'}
    try:
        r = R.跑(e)
    except Exception as ex:
        return {'判': 'REFUSE', '值': None, '因': f'{type(ex).__name__}: {str(ex)[:100]}', '階段': '參考'}
    return {'判': r['判'], '值': r.get('值'), '因': str(r.get('因') or '')[:120], '階段': '參考', '模式': e.get('模式')}

def main():
    import 讀法修補 as Mx
    import 取題
    S = Mx.setup()
    V9._設定()
    items = V6._題們()
    rep = V7._載()
    gold = V5._標答([x for x in items if not x[0].endswith('~方向')])
    gold |= {k: 取題.取(k.split('~')[0], 標答=True)['標答'] for k, _ in items if k.endswith('~方向')}
    out, 表 = ({}, Counter())
    for k, q in items:
        a = V6._答(rep.get(k))
        if not a:
            continue
        t = T.出表(q)
        rows = T.解析表(a)
        if not rows:
            continue
        r = V6._跑(t, rows)
        腦 = '拒' if r['status'] != 'ok' else '對' if S.judge(r['value'], gold[k]) == '對' else '錯'
        c = T.編譯(t, rows)
        bodies = [b for _, b in c['lines']]
        if not any((b.startswith('ask(') for b in bodies)):
            m = {'判': 'REFUSE', '值': None, '因': '沒有 ask 行（填表編不出）', '階段': '填表'}
        else:
            m = 鼠答(bodies)
        鼠 = '拒' if m['判'] != 'ANS' else '對' if S.judge(m['值'], gold[k]) == '對' else '錯'
        群 = '程式腦拒' if r['status'] == 'refused' else '程式腦答' if r['status'] == 'ok' else '填表拒'
        表[V6._grp(k), 群, 腦, 鼠] += 1
        out[k] = {'群': 群, '腦': 腦, '腦值': r.get('value'), '腦拒因': r.get('拒答原因'), '鼠': 鼠, '鼠值': m['值'], '鼠因': m['因'], '鼠階段': m['階段'], '標答': gold[k], 'lines': bodies}
    彙 = {}
    for (g, 群, 腦, 鼠), n in sorted(表.items()):
        彙.setdefault(f'{g}｜{群}', {})[f'腦{腦}／鼠{鼠}'] = n
    d = {'作者': 'Claude子代理-D線線長第七任（#352 × #364 倉鼠對照，只量不接）', '時間': time.strftime('%Y-%m-%d %H:%M'), '說明': '填表 v9 編出的資訊句同時送 程式腦（主）與 倉鼠（組譯.編任一→參考.跑）；判分對 取題 標答', '對照': 彙, '逐題': out}
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps(彙, ensure_ascii=False, indent=1))
    for k, x in out.items():
        if x['群'] == '程式腦拒' and x['鼠'] != '拒':
            print(k, x['鼠'], x['鼠值'], '標', x['標答'], '｜腦拒因', str(x['腦拒因'])[:70])
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
