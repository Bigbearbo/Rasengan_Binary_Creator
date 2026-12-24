# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path

@lru_cache(None)
def _式() -> dict:
    d = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
    return {k: re.compile('\\b(?:' + '|'.join(sorted(map(re.escape, v), key=len, reverse=True)) + ')\\b', re.I) for k, v in d.items() if k != '說明'}

def 看(問句: str, 是量: bool=False) -> str:
    if 是量 or re.search("\\bcannot\\b|n't\\b|\\bnot\\b", 問句):
        return ''
    有 = [k for k, 式 in _式().items() if 式.search(問句)]
    if '往上' in 有 and '往下' in 有:
        return ''
    return 有[0] if 有 else ''

def 取(值, 怎: str):
    v = F(值)
    if v.denominator == 1:
        return int(v)
    return {'往上': -(-v.numerator // v.denominator), '往下': v.numerator // v.denominator}.get(怎)
