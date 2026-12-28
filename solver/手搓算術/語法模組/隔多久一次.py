# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_一起 = re.compile('\\b(?:together|same (?:time|instant|second|minute)|simultaneous(?:ly)?|coincide[sd]?|at once|same moment|side by side)\\b|\\bboth\\b[^.?]*\\b(?:today|just|now)\\b', re.I)
_隔 = re.compile('\\b(?:every|each) (\\d+)(?: (?!and\\b)([a-z]+))?(?:,? and(?: every)? (\\d+))?(?: ([a-z]+))?|\\bintervals? of (\\d+)(?: [a-z]+)? and (\\d+) ([a-z]+)', re.I)

def _隔們(文: str) -> tuple:
    數, 單 = ([], set())
    from 比例的說法 import _單 as 單位的
    import 換成問的單位
    for m in _隔.finditer(文):
        數 += [int(x) for x in (m[1], m[3], m[5], m[6]) if x]
        單 |= {單位的(w) for w in (m[2], m[4], m[7]) if w and 換成問的單位.倍(w, 'minute') is not None}
    return (數, 單.pop()) if len(數) == 2 and len(單) == 1 and (0 not in 數) else ()

def _誰的(文: str, 問: str) -> list:
    from 比例的說法 import _單
    們 = []
    for 段 in re.split(',? (?:and|while) |[.,;:] ', 文):
        if (m := re.search('\\b(?:every|each) (\\d+)\\b', 段)):
            們.append((int(m[1]), {_單(w) for w in re.findall('[a-z]+', 段[:m.start()].lower())}))
    問字 = {_單(w) for w in re.findall('[a-z]+', 問.lower())}
    共 = set.intersection(*(z for _, z in 們)) if len(們) == 2 else set()
    return [(n, z - 共 & 問字 - {'the', 'a', 'an', 'one', 'other', 'and', 'in', 'at', 'of'}) for n, z in 們]

def 先換(題: str, 問一題) -> str:
    import 題文正規
    import 換成問的單位
    from 比例的說法 import _寫成數字, _單
    from 和差的認字 import 問成平句
    if not _一起.search(題) or not re.search('\\b(?:every|each|intervals?)\\b', 題):
        return ''
    句們 = [_寫成數字(x.strip()) for x in 題文正規.切句(題) if x.strip()]
    if not 2 <= len(句們) <= 5 or any((x.endswith('?') for x in 句們[:-1])):
        return ''
    問 = 句們[-1]
    if (m := (re.match('^((?:Starting|Beginning|Suppose|If|After|From|Not|Excluding|Leaving|Having|Without)\\b[^?]*?), ([a-z]+ .+)$', 問, re.I) if not re.match('(?:[Aa]fter|[Ii]n) how\\b', 問) else None)):
        身, 問 = ([*句們[:-1], m[1] + '.'], m[2][:1].upper() + m[2][1:])
    else:
        身 = 句們[:-1]
    問 = 問成平句(問)
    文 = ' '.join(身)
    if not _一起.search(文) or not (讀 := _隔們(文)) or re.search("\\b(?:not|never|except|minutes? (?:after|before) the|o'clock|a\\.m|p\\.m|for \\d)\\b|\\d:\\d", re.sub('\\b(?:but )?not (?=(?:counting|including|the|this|time|now)\\b)', '', 題, flags=re.I)):
        return ''
    (甲, 乙), 單 = 讀
    if 甲 == 乙 or len([1 for m in re.finditer('\\b\\d+ ([a-z]+)', 文) if 換成問的單位.倍(m[1], 'minute') is not None]) > 2 or [x for x in re.findall('\\d+', 文) if x not in ('1', '2', str(甲), str(乙))]:
        return ''
    又 = f'Two bells ring together now. One bell rings every {甲} minutes and another bell rings every {乙} minutes. After how many minutes will they next ring together?'
    期 = re.search('\\b(?:in|during|within|over) (?:the )?(?:next |following |first )?(\\d+) ([a-z]+)', 問)
    if not 期:
        if re.search('\\d', 問) or not re.search(_一起.pattern + '|\\b(?:shared|both|their next)\\b', 問, re.I) or (not re.search('\\b(?:next|again|until|before)\\b', 問)) or re.search('\\bhow many times\\b', 問, re.I):
            return ''
        問單 = [w for w in re.findall('[a-z]+', 問) if 換成問的單位.倍(w, 'minute') is not None]
        return 又 if all((_單(w) == 單 for w in 問單)) else ''
    if not re.match('How many times\\b', 問) or (re.search('\\b(?:including|counting) (?:the |this )?(?:[a-z]+ )?(?:now|at the start|at time|first)\\b', 問) and (not re.search('\\b(?:not|excluding)\\b', 問))):
        return ''
    倍 = 換成問的單位.倍(期[2], 單)
    if 倍 is None or (長 := (int(期[1]) * 倍)).denominator != 1:
        return ''
    問 = re.sub('\\bnow\\b', '', 問)
    if re.search(_一起.pattern + '', re.sub('\\b(?:including|excluding|not counting|not including|but not)\\b.*$', '', 問), re.I):
        果 = 問一題(又)
        if 果['判'] != '答':
            return ''
        隔 = 果['答']
    elif re.search('\\bfirst\\b', 問):
        隔 = 甲
    elif re.search('\\b(?:second|other)\\b', 問):
        隔 = 乙
    elif len((中 := [x for x, 字 in _誰的(文, 問) if 字])) == 1:
        隔 = 中[0]
    else:
        return ''
    return f'Tom has {長} marbles. Each bag holds {隔} marbles. How many bags can he fill?'
if __name__ == '__main__':
    import sys
    from 描述入口 import 解
    for q in sys.argv[1:]:
        print(先換(q, 解) or '（不換）')
