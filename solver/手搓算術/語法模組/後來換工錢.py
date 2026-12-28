# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 標準問 as 標
_錢 = '(?:\\$ ?(\\d+(?:\\.\\d+)?)|(\\d+(?:\\.\\d+)?) dollars?)'
_前段 = re.compile(f'(?i){_錢} (?:an|per|each|every|a) hour,? (?:for|during|in) (?:the|his|her|their) first (?P<前>\\d+) hours\\b')
_後段 = re.compile(f'(?i)\\b(?:(?P<倍>double|twice|2 times|triple|3 times) (?:that|the|his|her|their|this)(?: [a-z]+)? (?:rate|pay|wage|amount)|(?P<倍二>double time|double pay)|(?P<半>time[- ]and[- ]a[- ]half|(?:one and a half|1\\.5|1 1/2) times (?:that|the|his|her) (?:[a-z]+ )?(?:rate|pay|wage)))\\b|{_錢} more (?:an|per|each|every|a) hour\\b')
_之後 = re.compile('(?i)\\b(?:thereafter|after that|after the first|beyond|overtime|(?:any|each|every|all) (?:additional|extra|other|remaining)|from then on|the rest)\\b')

def 先算(題: str, 問一題) -> str:
    if not 題.isascii() or not _之後.search(題) or re.search('(?i)\\b(?:tax|tip|bonus|left|days?|percent)\\b|%', 題):
        return ''
    文 = ' '.join(標.句們(re.sub('(?i)\\btime[- ]and[- ]a[- ]half\\b', 'time-and-a-half', 題)))
    甲, 乙 = (_前段.search(文), _後段.search(文))
    if not 甲 or not 乙 or 乙.start() < 甲.end() or (not re.search('(?i)\\bhow much\\b|\\bwhat (?:is|are|was|were)\\b', 文[乙.end():])):
        return ''
    價, 前 = (甲[1] or 甲[2], 甲['前'])
    餘 = [d for d in 標.數們(re.sub('(?i)(?<=\\d)-(?=hour)', ' ', 文[:甲.start()] + '◯' + 文[甲.end():乙.start()] + '◯' + 文[乙.end():]))]
    if len(餘) != 1 or 餘[0]['名'] != 'hour':
        return ''
    共 = 餘[0]['值']
    問數 = lambda 句: 標.問數(問一題, 句)
    if F(共) <= F(前):
        return 標.積(共, 價)
    if 乙['倍'] or 乙['倍二']:
        後價 = 問數(標.積('3' if (乙['倍'] or '').lower() in ('triple', '3 times') else '2', 價))
    elif 乙['半']:
        一半 = 問數(標.商(價, '2'))
        後價 = 問數(標.和(價, 一半)) if 一半 else ''
    else:
        後價 = 問數(標.和(價, 乙[4] or 乙[5]))
    多, 前錢 = (問數(標.差(共, 前)), 問數(標.積(前, 價)))
    後錢 = 問數(標.積(多, 後價)) if 多 and 後價 else ''
    return 標.和(前錢, 後錢) if 前錢 and 後錢 else ''
