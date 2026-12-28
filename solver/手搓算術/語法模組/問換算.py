# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction
import 螺旋語 as 語
from 基本.查 import 字式
我 = '問換算'
_一段 = '(?P<段>(?:\\S+ ){1,3}?[a-z]+)'
_問們 = [re.compile(f'(?i)how many (?P<問>[a-z]+) (?:are there|are|is|were there|does it take to make|make|equal|equals|do we have) (?:in |equal to )?{_一段}\\?'), re.compile(f'(?i){_一段} (?:is|are|equals?|is equal to|are equal to) how many (?P<問>[a-z]+)\\?'), re.compile(f'(?i)what (?:is|are) {_一段} (?:in|expressed in|converted to) (?P<問>[a-z]+)\\?')]

def 答(描述: list, 問句: str, 行們: list, 回條們=()):
    import 數
    import 單位換算
    m = next((m for 式 in _問們 if (m := 式.fullmatch(問句.strip()))), None) if not 描述 else None
    段 = 數.吃數(m['段']) if m else []
    if m and (not 段) and (一個 := re.match(f"(?i)({字式('一個')}) ", m['段'])):
        幾, 從 = (Fraction(1), m['段'][一個.end():])
    elif len(段) == 1 and (not 段[0].起) and (段[0].值 is not None):
        幾, 從 = (段[0].值, re.sub(f"(?i)^(?:{字式('一個')}) ", '', m['段'][段[0].迄:].strip(' -')))
    else:
        return None
    倍 = 單位換算.倍(從, m['問']) if re.fullmatch('[A-Za-z]+', 從) else None
    if 倍 is None:
        return None
    return {'判': '答', '答': 幾 * 倍, '因': '', '選': [語.行('選', '換單位', f"1 {從}＝{倍} {m['問']}", 問句, 我)], '表': '', '問行們': []}
