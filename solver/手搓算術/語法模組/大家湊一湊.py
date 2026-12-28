# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 標準問 as 標
_要 = re.compile('(?i)\\b(?:needs?|requires?|costs?|wants?|takes?)\\b')
_有 = re.compile('^(?P<人>[A-Z][a-z]+) (?:already )?(?:has|had|have|saved|collected|found|brought|brings) (?:\\$ ?)?\\d+(?:\\.\\d+)?(?: [a-z]+)?\\.?$')
_問 = re.compile('(?i)\\bhow (?:many|much) more\\b(?=.*\\b(?:they|together|both|the (?:two|2|three|3) of them)\\b)(?=.*\\b(?:needs?|collect|find|save|get|earn)\\b)')
_不碰 = re.compile('(?i)\\b(?:each|every|twice|half|percent|than|gives?|gave|spends?|spent|loses?|lost|if|another|some)\\b|%')

def 先算(題: str, 問一題) -> str:
    if not 題.isascii() or not 3 <= len((句們 := 標.句們(題))) <= 5 or _不碰.search(題) or (not _問.search(句們[-1])):
        return ''
    要的 = 標.數們(句們[0])
    if len(要的) != 1 or not _要.search(句們[0]) or 標.數們(句們[-1]):
        return ''
    段們 = [x.strip() for 句 in 句們[1:-1] for x in re.split(',? and (?=[A-Z])|, (?=[A-Z])', 句)]
    中 = [_有.match(x) for x in 段們]
    if len(中) < 2 or not all(中) or len({m['人'] for m in 中}) != len(中):
        return ''
    各 = [標.數們(x)[0] for x in 段們]
    if any((d['名'] != 要的[0]['名'] for d in 各)):
        return ''
    共 = 各[0]['值']
    for d in 各[1:]:
        共 = 共 and 標.問數(問一題, 標.和(共, d['值']))
    return 標.差(要的[0]['值'], 共) if 共 and F(共) < F(要的[0]['值']) else ''
