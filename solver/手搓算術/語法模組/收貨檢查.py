# -*- coding: utf-8 -*-
from __future__ import annotations
from collections import Counter

def 看(讀者, i: int, 句: str) -> list:
    import 每句出事實
    簿 = 讀者.簿
    格們 = [c for k, c in 簿.數格.items() if k[0] == i]
    餘 = Counter((c.get('值') for c in 格們))
    缺們 = []
    for x in 每句出事實._數們(句):
        if 餘[x[2]] > 0:
            餘[x[2]] -= 1
        else:
            缺們.append((x[3], '沒登記', None))
    在事實 = {str(v).split('@')[0] for f in 簿.事實 for x in f[3:] for v in (x if isinstance(x, (list, tuple)) else (x,))}
    懸 = {str(x) for x in getattr(讀者, '未接', None) or ()}
    for c in 格們:
        格 = str(c.get('格') or '')
        if 格 in 懸 and 格 not in 在事實 and (c.get('角色') != '幾何'):
            缺們.append((str(c.get('文') or c.get('值')), '有主人、沒寫成事' if c.get('主') else '沒主人', 格))
    return 缺們
