# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import random
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for p in (str(HERE), str(MOD), '__internal__/ai-call'):
    if p not in sys.path:
        sys.path.insert(0, p)
import 填表讀題 as T
import 填表_取題30_v4 as V4
import 填表_取題30_v2 as V2
import 填表_取題30 as V1
import 取題
D = T.OUTD
REP = D / '取題100_回覆.jsonl'
OUT = D / 'result_取題100.json'
題數 = 100

def 抽題():
    ids = [d['題號'] for d in 取題.開發題()]
    random.Random(V1.種子).shuffle(ids)
    return ids[:題數]

def _題們():
    items = [(k, 取題.取(k)['題目']) for k in 抽題()]
    return items + [x for x in V4._題們() if '~' in x[0]]

def _種():
    src = REP if REP.exists() else V4.REP
    if not src.exists():
        return
    keep = [ln for ln in src.read_text(encoding='utf-8').splitlines() if ln.strip() and json.loads(ln).get('reply')]
    REP.write_text(''.join((ln + '\n' for ln in keep)), encoding='utf-8')

def cmd_讀():
    _種()
    V4._設定()
    V2.REP = REP
    V2._設定 = V4._設定
    V2._題們 = _題們
    V2.查表 = V4._查表
    V2.cmd_讀()
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'讀': cmd_讀, '判': lambda: V4._判(REP, OUT, f'取題 {題數} 題（種子 {V1.種子}）＋變形：第四輪編譯器／選單', _題們)}[sys.argv[1]]()
