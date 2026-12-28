# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 單位換算
_花 = re.compile('(?i)\\b(?:spen[dt]|pa(?:y|id))\\b')
_賺 = re.compile('(?i)\\b(?:earn(?:ed)?|ma[dk]e|receive[sd]?|collect(?:ed)?|saved?|raised?|take in|get)\\b')
_價 = re.compile('(?i)\\$ ?\\d|\\d (?:dollars?|cents?)\\b')
_幾個 = re.compile('(?i)(?<![\\d.$])\\b\\d+ (?!dollars?\\b|cents?\\b)((?:[a-z]+ ){0,2}?[a-z]+s|people|children)\\b')
_每期 = re.compile('(?i)\\b([a-z]+?)(?:s|ed)? (?:\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars?) (?:every|each|per|an?) (day|week|month|year)\\b')
_不行 = {'花': {'有', '拿到', '交出去', '用錢換出去', '做出', '用掉'}, '賺': {'有', '拿到', '交出去', '用錢換進來', '用掉'}}

def _幹(w: str) -> str:
    import 詞形
    return 詞形.幹(w.lower()) or w.lower()

def _動們(句: str) -> set:
    import 詞形
    頭 = re.split('\\d', 句)[0].lower()
    return {原 for w in re.findall('[a-z]+', 頭) if (原 := 詞形.動詞原形(w)) and 原 not in ('be', 'do', 'will', 'can', 'pay', 'spend', 'cost', 'rent', 'charge', 'total') and 詞形.查動詞(w)}

def 對不上(前們: list, 問: str) -> bool:
    import 文法部件
    問哪 = '花' if _花.search(問) else '賺' if _賺.search(問) and (not re.search('(?i)\\b(?:profit|change)\\b', 問)) else ''
    if not 問哪:
        return False
    標價的 = {_幹(w) for 句 in 前們 if _價.search(句) for w in re.findall('[a-z]+', 句.lower())}
    for 句 in 前們:
        們 = [m for m in _幾個.finditer(句) if _幹(m[1].split()[-1]) in 標價的 and (not 單位換算.單位(m[1].split()[-1])) and (m[1].split()[-1].lower() not in ('yrs', 'hrs', 'mins'))]
        if not 們 or re.match('(?i)(?:each|every)\\b', 句):
            continue
        動 = _動們(句[:們[0].end()])
        型 = {文法部件.動型(v)[0] for v in 動}
        買賣 = {'用錢換進來', '用錢換出去'} & 型
        if 買賣:
            if len(買賣) == 1 and 買賣 <= _不行[問哪] and (not (問哪 == '花' and re.search('(?i)\\b(?:customers?|buyers?|shoppers?|clients?)\\b', 問))):
                return True
        elif 型 & _不行[問哪] and (not 動 & {'eat', 'use', 'drink', 'need', 'get', 'take', 'pick'}) or (動 and 動 <= {'see', 'count', 'want', 'notice', 'spot'}):
            return True
    if (m := _每期.search(' '.join(前們))) and (文法部件.動向(m[1].lower()) == '得' or m[1].lower() in ('save', 'make', 'mak', 'sav')):
        import 詞形
        賺的 = 詞形.動詞原形(m[1].lower()) or m[1].lower()
        for 句 in 前們:
            if re.search(f'(?i)\\bfor \\d+ {m[2]}s?\\b', 句) and (not _價.search(句)) and (動 := _動們(句)) and (not 動 & {賺的, 'work', 'keep', 'continue'}):
                return True
    return False
