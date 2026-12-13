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
import 填表期間覆蓋 as PC
import 填表_取題100_v10 as V10
import 填表_取題100_v7 as V7
import 填表_取題100_v6 as V6
import 填表_取題100_v5 as V5
D = T.OUTD
OUT = D / 'result_取題100v11.json'
基準 = D / 'result_取題100v10.json'
開關 = {'第十一輪表意': T, '第十一輪換單位': T, '門檻扣除': PC}

def _設定(關=()):
    V10._設定()
    for k, m in 開關.items():
        setattr(m, k, k not in 關)
    T._TAB.clear()

def cmd_判(*args):
    import 讀法修補 as Mx
    import 取題
    關 = args[args.index('關') + 1:] if '關' in args else ()
    S = Mx.setup()
    _設定(關)
    if '集合' in args:
        import 填表_集合屬於實跑 as JS
        rep = JS._載()
        old = json.loads(JS.OUT.read_text(encoding='utf-8'))['逐題']
        r = {}
        for k, q in JS.題們():
            x = rep.get(k)
            if not x:
                continue
            a = x.get('重填') or x.get('reply')
            t = T.出表(q)
            rows = T.解析表(a) if a else []
            g = 取題.取(k, 標答=True)['標答']
            y = V6._跑(t, rows) if rows else {'status': '格式錯'}
            j = '拒' if y['status'] != 'ok' else '對' if S.judge(y['value'], g) == '對' else '錯'
            r[k] = {'判': j, '標答': g, 'value': y.get('value'), 'status': y['status'], '拒答原因': y.get('拒答原因')}
        變 = {k: f"{old[k]['判']}→{x['判']}" for k, x in r.items() if k in old and old[k]['判'] != x['判']}
        print(json.dumps({'統計': dict(Counter((x['判'] for x in r.values()))), '比實跑': 變, '變的拒因': {k: (r[k]['拒答原因'] or r[k]['status'])[:120] for k in 變}}, ensure_ascii=False, indent=1))
        return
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
    d = {'作者': 'Claude子代理-D線線長第九任（#352 第十一輪）', '時間': time.strftime('%Y-%m-%d %H:%M'), '關': list(關), '統計': {k: dict(v) for k, v in c.items()}, '比第十輪': dict(Counter(變.values())), '比第十輪逐題': 變, '拒因': dict(拒因), '逐題': {k: {x: v for x, v in y.items() if x not in ('lines', '行列', '依賴圖')} for k, y in r.items()}}
    if not 關:
        OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: d[k] for k in ('統計', '比第十輪', '比第十輪逐題', '拒因')}, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'判': cmd_判}[sys.argv[1]](*sys.argv[2:])
