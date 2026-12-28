# -*- coding: utf-8 -*-
import re
from 補省略 import 段
_原來 = 'what (?:he|she|it|they|[A-Z][a-z]+) (?:started with|began with|(?:originally |first |initially )?had(?: at first| originally| in the beginning| at the start| to start with| to begin with| before)?|started out with)'
_名 = '(?P<主>[A-Z][a-z]+|(?:The|the) [a-z]+)'
_量 = '(?:\\$(?P<元>\\d+(?:\\.\\d+)?)|(?P<數>\\d+(?:\\.\\d+)?) (?P<物>(?:[a-z]+ )?[a-z]+))'

def 照句(句: str) -> list:
    if ' left' not in 句:
        return []
    from 概念 import 塗掉幾成
    塗, 們 = 塗掉幾成.塗(句)
    if len(們) != 1 or not 0 < 們[0][0] < 1:
        return []
    是, 成 = ('(?:is|are|was|were) (?:only |exactly |just )?', 塗掉幾成.記號)
    m = re.match(f'^(?:The|the) {_量} (?:that )?{_名} (?:has|have|had) left {是}{成} of {_原來}\\.$', 塗, re.I) or re.match(f'^{_名} (?:has|have|had) {_量} left, (?:which|and (?:this|that|it)) {是}{成} of {_原來}\\.$', 塗, re.I)
    值, 字, 位 = 們[0]
    走, 記 = (_寫法(1 - 值, 字), [('剩幾成', str(值), 位)])
    if m:
        物, 數, 數位 = (m['物'], m['數'], m.start('數')) if m['數'] else ('dollars', m['元'], m.start('元'))
        主 = m['主'][:1].upper() + m['主'][1:]
        return [(段([(主, m.start('主')), (_走(物), None), (走, 位), (f' of the {物}.', None)]), 記), (段([(主, m.start('主')), (' has ', None), (數, 數位), (f' {物} left.', None)]), [])]
    m = re.match(f'^{_名} (?:has|have|had) (?:only |exactly |just )?{成} of (?P<物>(?:his|her|its|their|the) [a-z]+(?: [a-z]+)?) left\\.$', 塗, re.I)
    return [(段([(m['主'], 0), (_走(m['物']), None), (走, 位), (' of ', None), (m['物'], m.start('物')), ('.', None)]), 記)] if m else []
_說兩次 = re.compile('(?P<頭>(?P<誰>[A-Z][a-z]+|(?:The|His|Her) [a-z]+) (?P<動>(?:(?:has|have|had) )?[a-z]+) (?:\\$\\d[\\d,.]*|\\d[\\d,.]*(?: (?!of\\b)[a-z]+){1,2})), (?:or )?(?:about )?(?P<成>\\d+(?:\\.\\d+)?%|\\d+/\\d+|half|an? (?:third|quarter|fourth|fifth|sixth|eighth|tenth)|(?:one|two|three|four|five|six|seven)[- ](?:third|quarter|fourth|fifth|sixth|seventh|eighth|ninth|tenth)s?) of (?P<全>(?:the|his|her|their|its) (?:[a-z]+ )?[a-z]+)\\.')

def 又說一次(句: str) -> list:
    if not (m := _說兩次.fullmatch(句)):
        return []
    抄 = lambda k: (m[k], m.start(k))
    return [(段([抄('頭'), ('.', None)]), []), (段([(m['誰'], None), (' ', None), (m['動'], None), (' ', None), 抄('成'), (' of ', None), 抄('全'), ('.', None)]), [])]

def _走(物: str) -> str:
    import 文法部件
    return ' spent ' if '錢' in 文法部件.型別(物.lower().split()[-1]) else ' lost '

def _寫法(值, 原字: str) -> str:
    百 = 值 * 100
    return f'{百}%' if '%' in 原字 and 百.denominator == 1 else f'{值.numerator}/{值.denominator}'
