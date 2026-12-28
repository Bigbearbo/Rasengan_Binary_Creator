# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
_成 = '(?P<成>half|\\d+/\\d+|(?:one|two|three|four)[- ](?:third|half|quarter|fourth|fifth|sixth|eighth|tenth)s?|an? (?:third|quarter|fifth)|\\d+(?:%| percent))'
_滿 = re.compile(f"(?i)\\b(?:only |exactly |now |currently )?{_成}[- ](?:of the way )?(?P<邊>full|filled|empty)\\b|\\b{_成.replace('成', '成二')} of (?:the|it|its|this|that)(?: [a-z]+)? (?:is|has been|was) (?P<邊二>full|filled|empty)\\b")
_裝得下 = re.compile('(?i)\\b(?:(?:can |could )?holds?|has (?:room|space) for|room for|capacity (?:of|is)|fits|when full,? (?:it |a [a-z]+ |the [a-z]+ )?(?:holds|contains)|full (?:[a-z]+ )?(?:holds|contains|has))\\b')
_裡面 = re.compile('(?i)\\b(?:contains?|there (?:is|are)|has|inside|in it)\\b')
_不碰 = re.compile('(?i)\\b(?:adds?|added|puts?|takes?|took|removes?|removed|eats?|ate|gives?|gave|sells?|sold|then|after|another|other|both|two|each|every|if|at least|at most|about|liters?|gallons?|water|juice|milk|ounces?|costs?|weighs?|fills? (?:it|the))\\b|\\$')

def 先算(題: str, 問一題) -> str:
    import 標準問 as 標
    from 比例的說法 import _寫成數字
    if not 題.isascii() or not (m := _滿.search(題)) or (_不碰.search(題.replace('fill it', '')) and (not re.search('(?i)\\bto fill (?:it|the)\\b', 題))):
        return ''
    餘 = 題[:m.start()] + '◯' + 題[m.end():]
    句們 = 標.句們(餘)
    if len(_滿.findall(題)) != 1 or (not 2 <= len(句們) <= 3 and (not len(句們) == 1)):
        return ''
    *身, 問 = 句們
    數 = [(d, x) for x in 身 for d in 標.數們(x) if d['值'] != '1']
    if len(數) != 1 or [d for d in 標.數們(問) if d['值'] != '1']:
        return ''
    d, 句 = 數[0]
    if not d['名'] or 標.單位名(d['名']):
        return ''
    寫 = _寫成數字(re.sub('(?i)^an? (?=third|quarter|fifth)', 'one ', (m['成'] or m['成二']).lower().replace('half', '1/2')))
    成 = 寫.replace(' percent', '%')
    值 = F(成.rstrip('%')) / (100 if 成.endswith('%') else 1) if re.fullmatch('\\d+(?:/\\d+)?%?', 成) else F(0)
    if not 0 < 值 < 1:
        return ''
    反 = f'{1 - 值}'
    空 = (m['邊'] or m['邊二']).lower() == 'empty'
    前 = 句[:d['起']]
    說裝 = bool(_裝得下.search(前)) and (not re.search('(?i)◯(?:[- ][a-z]+)* (?:holds|contains|has) $', 前))
    問東西 = d['名'] in [__import__('詞形').幹(w) for w in re.findall('[a-z]+', 問)]
    if not 問東西:
        return ''
    問裝 = bool(re.search("(?i)\\b(?:when (?:it is |it's )?(?:completely )?full|(?:can|could|does|will) (?:it|the [a-z]+|a full [a-z]+) hold|capacity|full [a-z]+ hold)\\b", 問))
    問空 = bool(re.search('(?i)\\b(?:how many more|still (?:fit|go)|to fill|to be full)\\b', 問))
    if 說裝:
        if 問裝 or not (問空 or re.search('(?i)\\b(?:in|inside|contain|have|has)\\b', 問)):
            return ''
        要 = 反 if 空 != 問空 else str(值)
        return f"Tom has {d['值']} marbles. {要} of the marbles are red. How many marbles are red?" if F(d['值']) * F(要) % 1 == 0 else ''
    if not _裡面.search(句) or 問空 or (not 問裝):
        return ''
    佔 = 反 if 空 else str(值)
    return f"{佔} of the marbles in a bag are red. There are {d['值']} red marbles. How many marbles are in the bag?" if F(d['值']) / F(佔) % 1 == 0 else ''
