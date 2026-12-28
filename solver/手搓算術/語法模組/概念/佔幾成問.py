# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from . import 認角色
_問 = re.compile('(?i)^what (?:percent|percentage) of (?:the|all|all the) (?P<物>[a-z]+(?: [a-z]+)?) (?P<後>(?P<助>was|were|did|does|do|came|went|arrived|left|visited)\\b.*?)\\s*\\?$')

def _兩問(問: str, 物: str) -> tuple:
    m = _問.match(問.strip())
    if not m or not (段 := re.search('(?i) (?:in|on|during|at) (?:the )?[a-z]+(?: [a-z]+)?$', m['後'])):
        return ()
    物 = 物 if m['物'].lower() in ('total', 'whole') else m['物']
    後 = re.sub('(?i)^was\\b', 'were', m['後'])
    return (f'How many {物} {後}?', f'How many {物} {後[:len(後) - len(段[0])]} in total?')

def 答(題: str, 問一次) -> tuple:
    if not 題.isascii():
        return (None, '')
    句們, 們, _ = 認角色.讀數(題)
    if len(句們) < 2 or not 句們[-1].lower().startswith('what percent') or len(們) < 2 or any((x.句 == len(句們) - 1 for x in 們)):
        return (None, '')
    物們 = {x.名 for x in 們 if x.名}
    if len(物們) != 1 or not (兩 := _兩問(句們[-1], next(iter(物們)) + 's')):
        return (None, '')
    部, 全 = (問一次(' '.join([*句們[:-1], q])) for q in 兩)
    if 部 is None or 全 is None or F(全) != sum((x.值 for x in 們)) or (F(部) not in {x.值 for x in 們}):
        return (None, '')
    得 = F(部) * 100 / F(全)
    return (str(得), f'佔幾成：{部} 是 {全} 的 {得}%') if 得.denominator == 1 else (None, '')
