# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 標準問 as 標
_問剩 = re.compile('(?i)\\b(?:left|remains?|remaining|still (?:have|has|in))\\b')
_不碰 = re.compile('(?i)\\b(?:refills?|refuels?|fills? up|adds?|added|buys?|bought|stops?|another|twice|percent|empty|costs?|dollars?|at least|at most|about|then|leaks?)\\b|[%$]')
_每 = '(?:per|for every|for each|every|each|in every|in each|on every|on each)'
_用 = re.compile(f'(?i)(?<![\\w.])(?P<甲>\\d+(?:\\.\\d+)?)[- ](?P<甲名>[a-z]+)(?: of [a-z]+)?,? {_每} (?:(?P<乙>\\d+(?:\\.\\d+)?) )?(?P<乙名>[a-z]+)\\b')
_一個跑 = re.compile('(?i)(?<![\\w.])(?P<甲>\\d+(?:\\.\\d+)?) (?P<甲名>[a-z]+) (?:on|with|using) (?P<乙>1) (?P<乙名>[a-z]+)\\b')
_成 = re.compile('(?i)\\b(?:(half)|(\\d+/\\d+))[- ]full\\b|\\b(half) of (?:a |an )?(?=\\d)')

def _名(字: str) -> str:
    import 詞形
    return 標.單位名(字) or 詞形.幹(字) or 字.lower()

def 先算(題: str, 問一題) -> str:
    if not 題.isascii() or not _問剩.search(題) or _不碰.search(題) or (not 2 <= len((句們 := 標.句們(題))) <= 4) or (not _問剩.search(句們[-1])):
        return ''
    import 文法部件
    文 = ' '.join(句們)
    們 = [*_用.finditer(文), *_一個跑.finditer(文)]
    if len(們) != 1 or not (m := 們[0]):
        return ''
    if m.re is _一個跑 and _名(m['甲名']) not in ('mile', 'kilometer', 'meter') and (文法部件.主型(_名(m['甲名'])) != '時間'):
        return ''
    甲, 甲名, 乙, 乙名 = (m['甲'], _名(m['甲名']), m['乙'] or '1', _名(m['乙名']))
    剩 = 文[:m.start()] + ' ◯ ' + 文[m.end():]
    數 = [d for d in 標.數們(re.sub('\\d+/\\d+', '◯', 剩))]
    問的 = re.findall('[a-z]+', re.split('(?i)\\bhow (?:much|many)\\b', 句們[-1])[-1])[:2] if re.search('(?i)\\bhow (?:much|many)\\b', 句們[-1]) else []
    if len(數) != 2 or not 問的:
        return ''
    if {d['名'] for d in 數} != {甲名, 乙名} or 甲名 == 乙名:
        return ''
    遠 = lambda 名: 名 in ('mile', 'kilometer', 'meter') or 文法部件.主型(名) == '時間'
    用的 = 甲名 if _名(問的[0]) == 甲名 or (遠(乙名) and (not 遠(甲名)) and (_名(問的[0]) != 乙名)) else 乙名 if _名(問的[0]) == 乙名 or (遠(甲名) and (not 遠(乙名))) else ''
    if not 用的 or 遠(用的):
        return ''
    每用, 每走 = (甲, 乙) if 用的 == 甲名 else (乙, 甲)
    有 = next((d['值'] for d in 數 if d['名'] == 用的))
    走 = next((d['值'] for d in 數 if d['名'] != 用的))
    問數 = lambda 句: 標.問數(問一題, 句)
    if (c := _成.search(文)):
        有 = 問數(標.商(有, '2')) if c[1] or c[3] else ''
    次 = 問數(標.商(走, 每走))
    用掉 = 問數(標.積(次, 每用)) if 次 else ''
    return 標.差(有, 用掉) if 有 and 用掉 and (F(用掉) <= F(有)) else ''
