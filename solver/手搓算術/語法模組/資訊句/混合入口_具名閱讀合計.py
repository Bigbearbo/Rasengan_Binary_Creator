# -*- coding: utf-8 -*-
from fractions import Fraction
import re
import 共用前處理 as prep
from 分層 import 問句合計
PERSON = '[A-Z][a-z]+'
ITEM = '(?:books|pages|articles|chapters|stories)'
FIRST = re.compile(f'({PERSON}) has read ([1-9]\\d*) ({ITEM})(?: this year)?\\.')
SHARE = re.compile(f'({PERSON}) has read ([1-9]\\d*/[1-9]\\d*) the amount of ({ITEM}) that ({PERSON}) has read\\.')
MORE = re.compile(f'({PERSON}) has read ([1-9]\\d*) more than twice the number of ({ITEM}) that ({PERSON}) has read\\.')
NAMES = f'({PERSON}), ({PERSON}), and ({PERSON})'
TOTAL = re.compile(f'How many ({ITEM}) (?:total have {NAMES} read|have {NAMES} read in total)\\?')

def 可能(question):
    return len(question) <= 1200 and question.count('?') == 1 and (re.search('\\bhas\\s+read\\b', question) is not None)

def 讀(question):
    if not 可能(question):
        return None
    spans = prep.句位(question)
    if len(spans) != 4:
        return None
    first, share, more, ask = (pattern.fullmatch(sentence) for (sentence, _), pattern in zip(spans, (FIRST, SHARE, MORE, TOTAL), strict=True))
    if not all((first, share, more, ask)):
        return None
    a, count, item = first.groups()
    b, ratio, share_item, a_ref = share.groups()
    c, delta, more_item, b_ref = more.groups()
    ask_item, *names = ask.groups()
    named = {name for name in names if name is not None}
    if len({a, b, c}) != 3 or named != {a, b, c} or a != a_ref or (b != b_ref) or (not item == share_item == more_item == ask_item):
        return None
    part = Fraction(ratio)
    if not 0 < part < 1 or (int(count) * part).denominator != 1:
        return None
    a, b, c = (a.lower(), b.lower(), c.lower())
    unit = prep.原形(item)
    templates = [f'have({a}, {unit}, {count}, -)', f'have({b}, {unit}, mul({part}, have({a}, {unit}, ?, -)), -)', f'have({c}, {unit}, add({delta}, mul(2, have({b}, {unit}, ?, -))), -)', f'ask(have(-, {unit}, ?, -))']
    offsets = [prep.換題位(mapping, [0, len(sentence)]) for sentence, mapping in spans]
    if any((span is None for span in offsets)):
        return None
    rows = [f'{body}. "{sentence}" #{n}' for n, (body, (sentence, _)) in enumerate(zip(templates, spans), 1)]
    solved = 問句合計.答(rows)
    if solved['status'] != 'ok':
        return None
    return {'value': solved['value'], 'lines': rows, '跨度': offsets, '範圍': sorted(named)}
