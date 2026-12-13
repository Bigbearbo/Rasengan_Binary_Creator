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
for p in (str(HERE), str(MOD), '__internal__/ai-call'):
    if p not in sys.path:
        sys.path.insert(0, p)
import 填表讀題 as T
import 填表_取題100_v7 as V7
import 填表_取題100_v6 as V6
import 填表_取題100_v5 as V5
D = T.OUTD
OUT = D / 'result_取題100v8.json'
基準 = D / 'result_取題100v7.json'

def _設定():
    V7._設定()
    T.第八輪計數重述 = True
    T.第八輪恆零 = True
    T._TAB.clear()

def cmd_判():
    import 讀法修補 as Mx
    import 取題
    S = Mx.setup()
    _設定()
    items = V6._題們()
    rep = V7._載()
    gold = V5._標答([x for x in items if not x[0].endswith('~方向')])
    gold |= {k: 取題.取(k.split('~')[0], 標答=True)['標答'] for k, _ in items if k.endswith('~方向')}
    r = V6._判一輪(rep, items, gold, S.judge)
    c = {}
    for k in r:
        c.setdefault(V6._grp(k), Counter())[r[k]['判']] += 1
    old = json.loads(基準.read_text(encoding='utf-8'))['逐題']
    變 = {k: f"{old[k]['判']}→{x['判']}" for k, x in r.items() if k in old and old[k]['判'] != x['判']}
    拒因 = Counter((x['status'] for x in r.values() if x['判'] == '拒'))
    d = {'作者': 'Claude子代理-D線線長第六任（#352 第八輪）', '時間': time.strftime('%Y-%m-%d %H:%M'), '統計': {k: dict(v) for k, v in c.items()}, '比第七輪': dict(Counter(變.values())), '比第七輪逐題': 變, '拒因': dict(拒因), '逐題': {k: {x: v for x, v in y.items() if x not in ('lines', '行列', '依賴圖')} for k, y in r.items()}}
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: d[k] for k in ('統計', '比第七輪', '比第七輪逐題', '拒因')}, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'判': cmd_判}[sys.argv[1]]()
