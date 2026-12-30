# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction
from functools import lru_cache
import 載入
_括號分數 = re.compile('(?:(?<![\\d./])(\\d+) ?)?[(（] ?(\\d+) ?/ ?([1-9]\\d*) ?[)）]')

@lru_cache(1)
def _字表() -> tuple:
    表 = 載入.表('基本/中文/簡繁.json')
    看: dict = {}
    for 簡, 繁, 前, 後 in 表['看前後']:
        看.setdefault(簡, []).append((繁, re.compile(f'(?:{前})' if 前 else ''), re.compile(後)))
    return (re.compile('|'.join([f"[{表['標誌']}]", *表['看得出是簡體']])), str.maketrans(表['簡'], 表['繁']), 看)

def 簡轉繁(文: str) -> str:
    標誌, 換, 看 = _字表()
    if not 標誌.search(文):
        return 文
    出 = list(文.translate(換))
    for i, c in enumerate(文):
        for 繁, 前, 後 in 看.get(c, ()):
            if (not 前.pattern or 前.search(文[:i])) and 後.match(文, i + 1):
                出[i] = 繁
                break
    return ''.join(出)

def _分數(m) -> str:
    整, 子, 母 = m.groups()
    值 = Fraction(int(子), int(母)) + int(整 or 0)
    return f'{子}/{母}' if not 整 else f'{值.numerator}/{值.denominator}' if 值.denominator > 1 else str(值)

@lru_cache(1)
def _單位() -> tuple:
    表 = 載入.表('基本/中文/簡繁.json')
    叫 = dict(表['單位'])
    return (re.compile(f"({表['單位前面']})({'|'.join(叫)})(?!{表['單位後面不是']})"), 叫)

def 單位說法(文: str) -> str:
    找, 叫 = _單位()
    return 找.sub(lambda m: m[1] + 叫[m[2]], 文)

def 照中文(題: str) -> str:
    return 單位說法(_括號分數.sub(_分數, 簡轉繁(題))) if re.search('[一-鿿]', 題) else 題
