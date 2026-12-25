# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 螺旋語 as 語
from 概念 import 字條
我 = '問兩樣'
_問 = re.compile('(?i)(how many) ((?:[a-z][a-z-]* ){0,2}?[a-z][a-z-]*(?:, (?:[a-z][a-z-]* ){0,2}?[a-z][a-z-]*)*,?) and ((?:[a-z][a-z-]* ){0,2}?[a-z][a-z-]*) ((?:do|does|did|are|were|is|was|has|have|had) .+)\\?')
_不只加 = {'each', 'every', 'per', 'more', 'fewer', 'less', 'than', 'average', 'respectively', 'both', 'of'}

def 答(描述: list, 問句: str, 行們: list, 回條們=()):
    m = _問.fullmatch(問句)
    if not m or 語.取欄(行們, '未定') or _不只加 & {*re.findall('[a-z]+', 問句.lower())}:
        return None
    樣們 = [*(x.strip() for x in m[2].rstrip(',').split(',')), m[3]]
    from 大類小類 import _是一種
    頭 = [x.split()[-1] for x in 樣們]
    if any((a == b or _是一種(a, b) for i, a in enumerate(頭) for j, b in enumerate(頭) if i != j)):
        return None
    夾, 句們 = (字條.夾(我, 回條們), [f'{m[1]} {x} {m[4]}?' for x in 樣們])
    夾.先問(句們, '原來那句')
    得 = [夾.問(句, '原來那句') for 句 in 句們]
    if any((v is None for v, _ in 得)):
        return None
    return {'判': '答', '答': sum((F(v) for v, _ in 得)), '因': '', '選': [語.行('選', '合起來', '＋'.join((v for v, _ in 得)), '；'.join((f'{句} → {v}' for 句, (v, _) in zip(句們, 得))), 我)], '表': '', '問行們': []}
