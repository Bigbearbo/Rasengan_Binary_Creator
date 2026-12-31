# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_錢 = '(?:\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? (?:dollars?|cents?))'
_不同 = re.compile("(?i)\\b(?:(?:have|has|had|at|with|are) (?:different|various|varying) (?:prices|costs)|(?:prices|costs) (?:are|is|were) (?:different|not (?:all )?(?:the same|equal))|(?:prices?|costs?) var(?:y|ies)|(?:do|does|did|may|might) (?:not )?(?:all )?cost (?:the same|different(?: amounts| prices)?)|(?:do not|don't) (?:all )?cost the same|priced differently)\\b")
_兩種 = re.compile(f'(?i)\\bsome\\b[^.]*\\bcosts? {_錢}[^.]*\\b(?:others|some|the others|the rest)\\b[^.]*{_錢}|{_錢}(?: each)?,? or {_錢} (?:each|apiece)')
_問共 = re.compile('(?i)\\b(?:how much|what|how many (?:dollars|cents))\\b.*\\b(?:costs?|pays?|spends?|total|price)\\b')
_花在 = re.compile(f'(?i){_錢} (?:worth )?(?:of|on) (?P<物>[a-z]+)\\b')
_單價 = re.compile('(?i)\\b(?:per|each|apiece|a|an|one|every) (?:pound|kilogram|kg|gram|ounce|liter|gallon|bag|box|cup|quart|pint|bunch|pack|bottle|yard|meter|foot)\\b|\\bcosts?\\b|\\bpriced\\b')

def 買了多少沒說(文: str, 問: str) -> str:
    花 = [m['物'].lower() for m in _花在.finditer(文)]
    物 = re.search('(?i)\\bhow (?:much|many (?:[a-z]+ of)) (?P<物>[a-z]+) (?:does|do|did|is|was|has|have|will)\\b', 問)
    return 物['物'].lower() if 物 and 物['物'].lower() in 花 and (物['物'].lower() not in ('money', 'change')) and (not _單價.search(文)) else ''

def 照題(題: str) -> str:
    import 題文正規
    from 事實種類 import 分不清
    import 標準問 as 標
    if not 題.isascii():
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    if (物 := 買了多少沒說(' '.join(身), 問)):
        raise 分不清(f'花多少錢買 {物} 說了，買到多少 {物} 沒說')
    if not re.search('(?i)\\b(?:prices?|costs?|priced)\\b', 題):
        return 題
    文 = ' '.join(標.句們(題))
    個們 = [d for d in 標.數們(re.sub(_錢, '◯', 文)) if d['名'] and d['值'] != '1']
    if not _問共.search(問) or len(個們) != 1 or re.search('(?i)\\b(?:average|cheapest|most expensive|least|at least|at most|more expensive|cheaper|or more|or fewer|store|shop|day|week|month)\\b', 文):
        return 題
    if _兩種.search(文):
        raise 分不清('兩種價錢各買幾個，題目沒說')
    if _不同.search(文) and len(re.findall(_錢, 文)) == 1:
        raise 分不清('價錢不一樣，別的多少錢題目沒說')
    return 題
