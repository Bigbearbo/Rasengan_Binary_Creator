# -*- coding: utf-8 -*-
from __future__ import annotations

def 拆(句: str) -> list:
    if 句.rstrip().endswith('?'):
        return [句]
    import 描述入口
    return [x.文 for x in 描述入口.拆開的(句)] or [句]

def 寫(句: str, *每句) -> list:
    import 數詞
    from 補省略 import 段
    數字 = 數詞.整數詞(百=False, 打=False)
    出 = []
    for 塊們 in 每句:
        片 = [(句[x[0]:x[1]], x[0]) if isinstance(x, tuple) else (x, None) for x in 塊們 if x]
        片 = [(字, 位) for 字, 位 in 片 if 字]
        while 片 and (not 片[0][0].strip()):
            片.pop(0)
        if not 片:
            raise ValueError(f'有一句是空的：{句}')
        字, 位 = 片[0]
        空 = len(字) - len(字.lstrip())
        字, 位 = (字[空:], 位 if 位 is None else 位 + 空)
        片 = [(字, 位)] + [(t[0].lower() + t[1:] if p == 0 and t[:1].strip() and (t.split()[0].lower() in 數字) else t, p) for t, p in 片[1:]]
        片[0:1] = [(字[0] if 字.split()[:1] == ['x'] else 字[0].upper(), 位), (字[1:], 位 if 位 is None else 位 + 1)]
        尾 = 片[-1][0].rstrip(' ,;.')
        片[-1:] = [(尾, 片[-1][1]), ('.', None)]
        出.append((段([x for x in 片 if x[0]]), []))
    return 出
