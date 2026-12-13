# -*- coding: utf-8 -*-
import json
import os
import sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
sys.stdout.reconfigure(encoding='utf-8')
sys.argv += ['--尺', '外池,train拒']
import 思考迴圈_量 as 量
os.environ['思考迴圈'] = '0'
import 引擎
import 思考迴圈 as T
列 = [json.loads(l) for l in open(sys.argv[1], encoding='utf-8')]
答出 = {(x['尺'], x['題號']): x for x in 列 if x['答'] is not None}
題文 = {}
for 名 in {k[0] for k in 答出}:
    題文.update({(名, 號): q for 號, q, g in 量.題們(名)})
c = Counter()
for k, x in 答出.items():
    r = 引擎.解(題文[k])
    if T.通報可進(r):
        c[x['判']] += 1
        print(f"[通報→{x['判']}] {k[0]} {k[1]} 想答={x['答']} 標={x['標']} 通報答={r.get('答')}")
print('通報重想進場：', dict(c))
