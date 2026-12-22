# -*- coding: utf-8 -*-
from __future__ import annotations
import re

def 讀問(讀者, 問句: str, 只優先: bool=False):
    標們 = getattr(讀者, '教材問標', None)
    if not 標們:
        return '不歸'
    q = (問句 or '').strip()
    for 項 in 標們:
        if 只優先 and (not 項.get('優先')):
            continue
        if callable(項.get('選')):
            r = 項['選'](q)
            if isinstance(r, tuple):
                讀者.簿.問 = r[1]
                return None
            if r:
                return r
            continue
        型們 = 項.get('問型') or []
        if any((re.search(p, q, re.I) for p in 型們)):
            拒因 = 項.get('拒因')
            if 拒因:
                return 拒因
            量 = 項.get('量')
            if 量:
                讀者.簿.問 = 量
                return None
    return '不歸'
