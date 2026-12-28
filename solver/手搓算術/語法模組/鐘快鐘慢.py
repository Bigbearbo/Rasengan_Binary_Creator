# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 標準問 as 標
_鐘 = re.compile('(?i)\\b(?:clock|watch|timer|alarm)\\b')
_快 = '(?:gain(?:s|ed)?|fast|ahead)'
_慢 = '(?:los(?:es?|t)|slow|behind)'
_每 = '(?:each|every|a|an|per)'
_對準 = re.compile('(?i)\\b(?:(?:set|adjusted) (?:correctly|to the (?:right|correct|exact) time)|(?:was|is|were) (?:right|correct|set|exact|accurate)\\b|(?:starts?|started|begins?|began) (?:at|with|on) the (?:right|correct|exact) time|shows? the (?:right|correct) time)')
_不碰 = re.compile('(?i)\\b(?:another|both|twice|half|percent|two clocks|other|stops?|stopped|then|if not|except)\\b|[%$]')

def _往(文: str) -> str:
    快, 慢 = (bool(re.search(f'(?i)\\b{_快}\\b', 文)), bool(re.search(f'(?i)\\b{_慢}\\b', 文)))
    return '' if 快 == 慢 else '快' if 快 else '慢'

def 先算(題: str, 問一題) -> str:
    if not 題.isascii() or not _鐘.search(題) or _不碰.search(題):
        return ''
    import 單位換算
    文 = ' '.join(標.句們(題))
    問起 = re.search('(?i)\\b(?:how (?:many|long|much|fast|slow|far)|(?:after|in) how many)\\b', 文)
    if not 問起:
        return ''
    if not (率 := re.search(f'(?i)(?<![\\w.])(\\d+(?:\\.\\d+)?) (minute|second)s?(?: (?:fast|slow|ahead|behind))? {_每} (hour|day|week)\\b', 文)) or 率.start() > 問起.start():
        return ''
    向 = _往(文[max(0, 率.start() - 25):率.end()])
    問 = 文[問起.start():]
    if not 向 or not re.search('(?i)\\b(?:fast|slow|ahead|behind)\\b', 問) or _往(re.sub('(?i)\\b(?:gains?|loses?)\\b', '', 問)) != 向:
        return ''
    餘 = 文[:率.start()] + '◯' + 文[率.end():]
    餘 = re.sub('(?i)\\bone (?=week|day|hour)', '1 ', 餘)
    先快 = re.search(f'(?i)\\bis (\\d+(?:\\.\\d+)?) {率[2]}s? ({_快}|{_慢})\\b', 餘[:餘.lower().rfind('how')] if 'how' in 餘.lower() else 餘)
    數 = [d for d in 標.數們(餘) if not (先快 and d['起'] == 先快.start(1))]
    if len(數) != 1 or bool(先快) == bool(_對準.search(文)) or (先快 and _往(先快[2]) != 向):
        return ''
    問數 = lambda 句: 標.問數(問一題, 句)
    d = 數[0]
    if d['名'] == 率[2].lower():
        if not re.search('(?i)\\bhow (?:many (?:hours|days|weeks)|long)\\b', 問):
            return ''
        到 = 問數(標.差(d['值'], 先快[1])) if 先快 else d['值']
        return 標.商(到, 率[1]) if 到 else ''
    if not re.search(f'(?i)\\bhow (?:many {率[2]}s?|much|far)\\b', 問) or not (每 := 單位換算.單位(率[3])) or (not (單 := 單位換算.單位(d['名']))) or (單.dim != '時間'):
        return ''
    倍 = 單.factor / 每.factor
    if 倍.denominator != 1:
        return ''
    次 = d['值'] if 倍 == 1 else 問數(標.積(d['值'], str(倍)))
    if not 次:
        return ''
    return 標.積(次, 率[1]) if not 先快 else 標.和(先快[1], 問數(標.積(次, 率[1])))
