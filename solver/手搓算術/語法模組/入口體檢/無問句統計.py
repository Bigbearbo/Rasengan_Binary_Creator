# -*- coding: utf-8 -*-
import json
import re
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(MOD))
import 題文正規

def is_q(s):
    return s.strip().endswith('?') or bool(re.match('(?i)\\s*(how|what|calculate|find|determine|compute)\\b', s))
d = json.loads((MOD / '英文階梯' / 'result_階梯.json').read_text(encoding='utf-8'))
for 階, 資 in d['逐題'].items():
    無 = [x for x in 資 if not any((is_q(s) for s in 題文正規.切句(x['題'], '縮寫合併')))]
    print(階, '題', len(資), '無問句', len(無), '其中現在答對', sum((x['判'] == '對' for x in 無)), '答錯', sum((x['判'] == '錯' for x in 無)))
    for x in 無[:2]:
        print('    例：', x['題'][-110:])
try:
    import 取題
    dev = 取題.開發題(標答=True)
    無 = [x for x in dev if not any((is_q(s) for s in 題文正規.切句(x['題目'], '縮寫合併')))]
    print('開發集', len(dev), '題；無問句', len(無))
    for x in 無[:3]:
        print('    例：', x['題目'][-110:])
except Exception as e:
    print('開發集統計略過', type(e).__name__, e)
