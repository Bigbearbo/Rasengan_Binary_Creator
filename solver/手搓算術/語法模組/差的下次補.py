# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 標準問 as 標
_差 = re.compile('(?i)(?:\\b(?:falls?|fell|is|was|comes?|came) short by|\\bmissing|\\bmissed by|\\bshort by|\\bshort of (?:it|the (?:target|goal)) by) (?P<甲>\\d+)\\b|(?:\\b(?:falls?|fell|is|was|comes?|came)) (?P<乙>\\d+) (?:[a-z]+ )?short\\b|(?<![\\w.])(?P<丙>\\d+) (?:more [a-z]+|[a-z]+ more|more) (?:are|were|is) (?:still )?needed\\b')
_倍 = re.compile('(?i)\\b(?P<倍>twice|double|triple|\\d+ times) (?:as many (?:[a-z]+ )?as (?:were|was|are|is) (?:missing|needed|short|lacking)|(?:that|the|this) (?:shortfall|shortage|deficit|gap|missing (?:number|amount)|(?:number|amount) (?:still |that (?:was|were|is|are) (?:still )?)?(?:needed|missing|short)))\\b')
_問多 = re.compile('(?i)\\b(?:exceed\\w*|surpass\\w*|beyond|above|over|excess|extra|more than|difference)\\b')
_問全 = re.compile('(?i)\\bhow many [a-z]+ (?:are|were|is|was|does|do|did)\\b[^?]*\\b(?:received|delivered|in all|in total|altogether)\\b')

def 先算(題: str, 問一題) -> str:
    if not 題.isascii() or not _倍.search(題) or re.search('(?i)\\b(?:third|percent|each|every|half)\\b|%', 題):
        return ''
    *身, 問 = 標.句們(題) or ['']
    文 = ' '.join(身)
    差, 倍 = (_差.search(文), _倍.search(文))
    數 = [d['值'] for d in 標.數們(文)]
    if not 差 or not 倍 or 標.數們(問):
        return ''
    k = 差['甲'] or 差['乙'] or 差['丙']
    n = {'twice': '2', 'double': '2', 'triple': '3'}.get(倍['倍'].lower()) or 倍['倍'].split()[0]
    剩 = list(數)
    for x in (k, *([n] if 倍['倍'][0].isdigit() else [])):
        if x not in 剩:
            return ''
        剩.remove(x)
    if len(剩) != 1 or int(k) >= float(剩[0]):
        return ''
    送 = 標.問數(問一題, 標.積(n, k))
    if not 送:
        return ''
    if _問多.search(問):
        return 標.差(送, k)
    if _問全.search(問):
        多 = 標.問數(問一題, 標.差(送, k))
        return 標.和(剩[0], 多) if 多 else ''
    return ''
