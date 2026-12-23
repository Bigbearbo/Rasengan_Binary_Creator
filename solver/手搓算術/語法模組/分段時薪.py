# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
_錢 = '\\$?(?P<{0}>\\d+(?:\\.\\d+)?)(?: dollars?)?'
_時 = '(?: (?:per|an|each|every|a) hour)'
_前段 = re.compile(_錢.format('率') + _時 + '(?:,? for (?:the|her|his) first| for up to| up to) (?P<界>\\d+) hours')
_後段 = [re.compile(x) for x in (_錢.format('率') + _時 + '(?: for)? (?:overtime|after that|thereafter|for (?:any |each |every )?(?:additional|extra|overtime) hours?(?: after that)?)', _錢.format('率') + ' (?:for|per) (?:each |every |any )?(?:additional|extra|overtime) hour', 'overtime (?:rate|pay) is ' + _錢.format('率') + _時)]
_做 = re.compile('\\b(?:works?|worked) (?:for )?(?P<時>\\d+(?:\\.\\d+)?) hours\\b')
_問 = re.compile('How much(?: money)? (?:does|did|will) (?:[Tt]he [a-z]+|[A-Z][a-z]+|he|she) (?:earn|make|get paid)(?: in total| altogether)?\\?')

def 答(題: str, 解) -> dict | None:
    import 共用線
    import 題文正規
    句們 = [s.strip() for s in 題文正規.切句(題.strip())]
    文 = ' '.join(句們[:-1])
    前 = _前段.search(文)
    後 = next((m for 式 in _後段 if (m := 式.search(文, 前.end()))), None) if 前 else None
    if not 後:
        return None
    做 = _做.search(文, 前.end())
    數 = re.findall('\\d+(?:\\.\\d+)?', 文)
    if not 做 or len(數) != 4 or (not _問.fullmatch(句們[-1])):
        return {'判': '拒', '答': None, '因': '【漏讀】分段時薪：除了兩段時薪、分界、做幾小時，還有別的數或別的問法', '表': '', '類': '漏讀', '來源': '分段時薪'}
    總, 界 = (F(做['時']), F(前['界']))
    段們 = [(min(總, 界), 前['率'])] + ([(總 - 界, 後['率'])] if 總 > 界 else [])
    得 = []
    for 時, 率 in 段們:
        r = 解(f'Tom earns {率} dollars per hour. Tom works {共用線._寫(時)} hours. How much money does Tom earn?') or {}
        if r.get('判') != '答':
            return {'判': '拒', '答': None, '因': '【漏讀】分段時薪：其中一段算不出', '表': '', '類': '漏讀', '來源': '分段時薪'}
        得.append((F(str(r['答'])), r))
    return 共用線._成(得[0][1], sum((x for x, _ in 得)), '分段時薪', '＋'.join((f'{共用線._寫(時)} 小時 × {率}' for 時, 率 in 段們)))
