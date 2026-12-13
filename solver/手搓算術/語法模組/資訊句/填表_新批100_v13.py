# -*- coding: utf-8 -*-
from __future__ import annotations
import random
import sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import 填表_新批100_v11 as N1
import 填表_新批100_v12 as N2
種子 = 70417
第十四輪 = ('第十四輪合成數詞', '第十四輪價格吸收', '第十四輪表意', '第十四輪泛稱時間')
_v11題們 = N2._舊題們
_v12題們 = N2.題們

def 題們():
    import 取題
    import 填表_集合屬於實跑 as JS
    skip = {k.split('~')[0] for k, _ in N1.V6._題們()} | {k for k, _ in JS.題們()} | {k for k, _ in _v11題們()} | {k for k, _ in _v12題們()}
    ids = sorted((d['題號'] for d in 取題.開發題() if d['題號'] not in skip and d['題目']))
    random.Random(種子).shuffle(ids)
    return [(k, 取題.取(k)['題目']) for k in ids[:N1.題數]]

def _開(開=True):
    for k in 第十四輪:
        setattr(N1.T, k, 開)
    N1.T._TAB.clear()
N1.題們 = 題們
N1.REP = N1.D / '新批三100_回覆.jsonl'
N1.OUT = N1.D / 'result_新批三100v13.json'
_原設定 = N1.V11._設定

def _設定(關=()):
    _原設定(關)
    N1.T.第十二輪表意 = True
    _開('第十四輪' not in 關)
N1.V11._設定 = _設定

def _逐題(開):
    import 讀法修補 as Mx
    import 取題
    S = Mx.setup()
    _設定(() if 開 else ('第十四輪',))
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
        out[k] = (首['判'], 終['判'], 終.get('拒答原因') or 終['status'], 終.get('value'), g)
    return out

def cmd_兩臂():
    r = {'第十四輪關': _逐題(False), '第十四輪開': _逐題(True)}
    for n, d in r.items():
        print(n, '題數', len(d), '首填', dict(Counter((v[0] for v in d.values()))), '終稿', dict(Counter((v[1] for v in d.values()))), flush=True)
    a, b = (r['第十四輪關'], r['第十四輪開'])
    for 層, i in (('首填', 0), ('終稿', 1)):
        變 = {k: f'{a[k][i]}→{b[k][i]}' for k in a if a[k][i] != b[k][i]}
        print(f'第十四輪 {層} 變動：', dict(Counter(變.values())), flush=True)
        for k, v in sorted(變.items()):
            print('  ', k, v, '｜', str(b[k][2])[:160], flush=True)
    print('全開終稿錯：', {k: (v[3], v[4]) for k, v in b.items() if v[1] == '錯'}, flush=True)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    cmd = sys.argv[1]
    if cmd == '兩臂':
        cmd_兩臂()
    else:
        {'讀': N1.cmd_讀, '判': N1.cmd_判}[cmd](*sys.argv[2:])
