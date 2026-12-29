# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 標準問 as 標
_問人 = re.compile('(?i)\\bhow many (?P<大>people|persons|members|heroes)\\b')
_有幾種 = re.compile('(?P<甲數>\\d+) (?P<甲>[a-z]+),? and (?P<乙數>\\d+) (?P<乙>[a-z]+)\\b')
_換成 = ('men', 'women')

def 照題(題: str) -> str:
    題 = re.sub('(?i)(\\b(?:each|every)\\b[^.?]*?\\b(?:and|with|has|plus) )(?:an?|one) different (?=[a-z]+(?:[.?]|,? (?:in|on|at) each\\b))', '\\g<1>1 ', 題)
    題 = re.sub('(?i)(\\d+|[a-z]+) separate (?=[a-z]+ with\\b)', '\\1 ', 題)
    return re.sub('(?i)(\\bhow many [a-z]+) stayed (?=(?!in (?:all|total)\\b)(?:on|in|at|there)\\b[^?]*\\?$)', '\\1 are still ', 題)

def 先算(題: str, 問一題) -> str:
    import 文法部件
    import 詞形
    if not 題.isascii() or len((句們 := 標.句們(題))) != 3:
        return ''
    if not (問 := _問人.search(句們[2])) or not (有 := _有幾種.search(句們[0])) or len(標.數們(句們[0])) != 2 or (len(標.數們(句們[1])) != 1):
        return ''
    甲, 乙 = (詞形.幹(有['甲']), 詞形.幹(有['乙']))
    平常的 = {'man', 'woman', 'boy', 'girl', 'child', 'kid', 'adult', 'student', 'person'}
    if not 甲 or not 乙 or 甲 == 乙 or ({甲, 乙} <= 平常的) or (not all(('人' in 文法部件.型別(x) for x in (甲, 乙)))):
        return ''
    d = 標.數們(句們[1])[0]
    if d['名'] not in (甲, 乙, 'person', 'people', 'member'):
        return ''
    換 = {有['甲']: _換成[0], 有['乙']: _換成[1], 甲: 'man', 乙: 'woman', 'members': 'people', 'heroes': 'people'}
    文 = ' '.join([句們[0], 句們[1], 句們[2][:問.start('大')] + 'people' + 句們[2][問.end('大'):]])
    return re.sub('\\b[a-z]+\\b', lambda m: 換.get(m[0], m[0]), 文)
