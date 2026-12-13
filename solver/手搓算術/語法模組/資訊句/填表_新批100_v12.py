# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import random
import sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import 填表_新批100_v11 as N1
種子 = 51893
三開關 = ('第十一輪表意', '第十一輪換單位', '門檻扣除')
_舊題們 = N1.題們

def 題們():
    import 取題
    import 填表_集合屬於實跑 as JS
    skip = {k.split('~')[0] for k, _ in N1.V6._題們()} | {k for k, _ in JS.題們()} | {k for k, _ in _舊題們()}
    ids = sorted((d['題號'] for d in 取題.開發題() if d['題號'] not in skip and d['題目']))
    random.Random(種子).shuffle(ids)
    return [(k, 取題.取(k)['題目']) for k in ids[:N1.題數]]
N1.題們 = 題們
N1.REP = N1.D / '新批二100_回覆.jsonl'
N1.OUT = N1.D / 'result_新批二100v12.json'

def _逐題(關):
    import 讀法修補 as Mx
    import 取題
    S = Mx.setup()
    N1.V11._設定(關)
    N1.T.第十二輪表意 = '第十二輪表意' not in 關
    N1.T._TAB.clear()
    rep = N1._載()
    out = {}
    for k, q in 題們():
        x = rep.get(k)
        if not x:
            continue
        t = N1.T.出表(q)
        g = 取題.取(k, 標答=True)['標答']
        首 = N1._判一(t, x.get('reply'), g, S.judge)
        終 = N1._判一(t, x.get('重填') or x.get('reply'), g, S.judge)
        out[k] = (首['判'], 終['判'], 終.get('拒答原因') or 終['status'])
    return out

def cmd_三臂():
    臂 = {'全關': 三開關 + ('第十二輪表意',), '三開關': ('第十二輪表意',), '+第十二輪': ()}
    r = {n: _逐題(關) for n, 關 in 臂.items()}
    for n, d in r.items():
        print(n, '題數', len(d), '首填', dict(Counter((v[0] for v in d.values()))), '終稿', dict(Counter((v[1] for v in d.values()))), flush=True)
    a, b = (r['三開關'], r['+第十二輪'])
    for 層, i in (('首填', 0), ('終稿', 1)):
        變 = {k: f'{a[k][i]}→{b[k][i]}' for k in a if a[k][i] != b[k][i]}
        print(f'第十二輪 {層} 變動：', dict(Counter(變.values())), flush=True)
        for k, v in sorted(變.items()):
            print('  ', k, v, '｜', str(b[k][2])[:160], flush=True)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    cmd = sys.argv[1]
    if cmd == '三臂':
        cmd_三臂()
    else:
        {'讀': N1.cmd_讀, '判': N1.cmd_判}[cmd](*sys.argv[2:])
