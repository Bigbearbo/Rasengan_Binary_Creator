# -*- coding: utf-8 -*-
import json
import re
import sys
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句', MOD / '工具'):
    sys.path.insert(0, str(_p))
sys.stdout.reconfigure(encoding='utf-8')
import 訂正四任 as 四
import 思考迴圈 as T
列 = [json.loads(l) for l in open(MOD / '英文階梯' / '概念表.jsonl', encoding='utf-8') if l.strip()]
標 = [d for d in 列 if d.get('標準句')]
節 = 四.概念節點們()
好 = 0
for d in 標:
    名 = f"{d['概念']}·{d['細類']}"
    看見 = 名 in 節
    題, _, 期 = d['例'].partition('→')
    算 = None
    if '?' in 題 and 期.strip():
        x = T.想(題.strip())
        算 = x['答']
    try:
        例對 = 算 is not None and F(str(算)) == F(re.findall('-?\\d+(?:\\.\\d+)?', 期)[0])
    except Exception:
        例對 = False
    if '?' not in 題:
        例對 = True
    ok = 看見 and 例對
    好 += ok
    print(f"[{('對' if ok else '不對')}] {名}｜節點看得到 {看見}｜例 {題.strip()[:60]} → 期 {期.strip()} 得 {算}")
print(f'標準句 {len(標)} 列，過 {好}')
訂 = 四.解析概念('概念: head toward one another => 速率·相遇')
print('解析：', 訂)
