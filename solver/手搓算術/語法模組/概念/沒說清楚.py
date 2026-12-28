# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from .只有一堆 import 往哪, 同一種, 整個名字

def 照中文(題: str) -> str:
    from 基本.中文 import 斷
    字 = 斷.表['沒說清楚']
    段們 = [x.strip() for x in re.split('[，。；！？]', 題) if x.strip()]
    if len(段們) < 3:
        return ''
    *身, 問 = 段們
    if not (m := re.search('(?:幾|多少) ?([^\\d\\s，。])([^\\d]*)$', 問)):
        return ''
    if any((w in x for i, x in enumerate(身) if i for w in 字['裝滿'] if not re.search('\\d', x))) and any((往哪(斷.切(x)) == '減' for x in 身)) and (not any((w in 問 for w in 字['裝滿']))):
        return '裝滿是多少，題目沒說'
    空段 = [x for x in 身 if not re.search('\\d', x)]
    if len(re.findall('\\d+', 題)) == 1 and 空段 and re.search('\\d', 身[0]) and any((w in 問 for w in 字['剩'])) and (not re.search('[一兩二三四五六七八九十半倍每]', ''.join(身[1:]))):
        if all((往哪(斷.切(x)) in ('', '?') and (not any((w in x for w in 斷.表['先放一邊']['不能丟的字'] if w != '回'))) for x in 空段)):
            return '後來少了幾個，題目沒說'
    量, 物 = (m[1], 整個名字(斷.切(m[2].strip())) if m[2].strip() else '')
    if 物 and (not any((w in 題 for w in 字['合起來']))):
        說過 = [整個名字(斷.切(re.split('[和跟、]', y)[0])) for x in 身 for y in re.findall(f'\\d+ ?{re.escape(量)}([^\\d，。]+)', x)]
        說過 = {w for w in 說過 if w}
        只說量 = [x for x in 身 if re.search(f'有 ?\\d+ ?{re.escape(量)}$', x)]
        if 只說量 and len(說過) >= 2 and (not all((同一種(物, w) for w in 說過))) and any((w and w in 問 for w in {x[:x.index('有')].strip() for x in 只說量})):
            return f'{只說量[0]}，是哪一種題目沒說'
    return ''
