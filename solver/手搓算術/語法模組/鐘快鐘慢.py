# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 標準問 as 標
_鐘 = re.compile('(?i)\\b(?:clock|wristwatch|watch|timer|alarm)\\b')
_鐘點 = '(?:\\d{1,2}:\\d\\d(?: ?[ap]\\.?m\\.?)?|\\d{1,2} ?[ap]\\.?m\\.?|noon|midnight)'
_快 = '(?:gain(?:s|ed)?|fast|ahead)'
_慢 = '(?:los(?:es?|t)|slow|behind)'
_每 = '(?:each|every|a|an|per)'
_對準 = re.compile('(?i)\\b(?:(?:set|adjusted) (?:correctly|to the (?:right|correct|exact) time)|(?:was|is|were) (?:right|correct|set|exact|accurate)\\b|(?:starts?|started|begins?|began) (?:at|with|on) the (?:right|correct|exact) time|shows? the (?:right|correct) time)')
_不碰 = re.compile('(?i)\\b(?:another (?:clock|watch|timer|alarm|one)|both|twice|half|percent|two clocks|other|stops?|stopped|then|if not|except)\\b|[%$]')

def _往(文: str) -> str:
    快, 慢 = (bool(re.search(f'(?i)\\b{_快}\\b', 文)), bool(re.search(f'(?i)\\b{_慢}\\b', 文)))
    return '' if 快 == 慢 else '快' if 快 else '慢'

def _解分鐘(s: str):
    lo = s.strip().rstrip('.').lower()
    if lo == 'noon':
        return (True, 720)
    if lo == 'midnight':
        return (True, 0)
    m = re.fullmatch('(\\d{1,2})(?::(\\d\\d))? ?([ap])\\.?m\\.?', lo)
    if not m:
        return None
    h, mn = (int(m[1]), int(m[2] or '0'))
    if not (1 <= h <= 12 and 0 <= mn <= 59):
        return None
    h24 = (0 if h == 12 else h) + (12 if m[3] == 'p' else 0)
    return (True, h24 * 60 + mn)

def _偏差算實際(文: str, 問一題) -> str:
    m問 = re.search(f'(?i)\\b(?:how many|number of|express[^.]*?)\\s+(?:the\\s+(?:actual|true|correct|real)\\s+time\\s+as\\s+)?minutes?\\s+(?:after|past|since)\\s+({_鐘點})', 文)
    if not m問:
        return ''
    if re.search('(?i)\\b(?:gains?|loses?|per|every|each|intervals?)\\b', 文):
        return ''
    if not re.search('(?i)\\b(?:actual|true|correct|real)\\s+time\\b', 文[m問.start():]):
        if not re.search('(?i)\\b(?:actual|true|correct|real)\\s+time\\b', 文[:m問.start()]):
            return ''
    基準 = _解分鐘(m問[1])
    if 基準 is None:
        return ''
    身 = 文[:m問.start()]
    全鐘 = list(re.finditer(_鐘點, 身, re.I))
    if len(全鐘) != 1:
        return ''
    顯示 = _解分鐘(全鐘[0][0])
    if 顯示 is None:
        return ''
    m偏 = re.search(f'(?i)\\b(\\d+(?:\\.\\d+)?)\\s+minutes?\\s+({_快}|{_慢})\\b', 身)
    if not m偏:
        return ''
    向 = _往(m偏[2])
    if not 向:
        return ''
    去 = 身[:全鐘[0].start()] + '◯' + 身[全鐘[0].end():]
    去 = re.sub(f'\\b{re.escape(m偏[1])}\\b', '◯', 去, count=1)
    if re.search('(?<!\\w)\\d+(?:\\.\\d+)?(?!\\w)', 去):
        return ''
    差 = 顯示[1] - 基準[1]
    if 差 < 0:
        差 += 1440
    if 差 > 720:
        return ''
    偏 = m偏[1]
    if 向 == '快':
        if 差 < float(偏):
            return ''
        return 標.差(str(差), 偏)
    return 標.和(str(差), 偏)

def 先算(題: str, 問一題) -> str:
    if not 題.isascii() or not _鐘.search(題) or _不碰.search(題):
        return ''
    import 單位換算
    文 = ' '.join(標.句們(題))
    if (靜 := _偏差算實際(文, 問一題)):
        return 靜
    問起 = re.search('(?i)\\b(?:how (?:many|long|much|fast|slow|far)|(?:after|in) how many)\\b', 文)
    if not 問起:
        return ''
    if not (率 := re.search(f'(?i)(?<![\\w.])(?:(?:another|additional|extra|further) )?(\\d+(?:\\.\\d+)?) (?:(?:additional|extra|more|further) )?(minute|second)s?(?: (?:fast|slow|ahead|behind))? {_每} (?:(?:real|actual) )?(minute|hour|day|week)\\b', 文)) or 率.start() > 問起.start():
        return ''
    向 = _往(文[max(0, 率.start() - 25):率.end()])
    問 = 文[問起.start():]
    if not 向 or not re.search('(?i)\\b(?:fast|slow|ahead|behind)\\b', 問) or _往(re.sub('(?i)\\b(?:gains?|loses?)\\b', '', 問)) != 向:
        return ''
    餘 = 文[:率.start()] + '◯' + 文[率.end():]
    餘 = re.sub('(?i)\\bone (?=week|day|hour)', '1 ', 餘)
    餘去鐘 = re.sub(f'(?i)\\bat {_鐘點}\\b', '', 餘)
    if len(re.findall(f'(?i)\\bat {_鐘點}\\b', 餘)) > 1 or re.search(f'(?i)\\b{_鐘點}\\b', 餘去鐘):
        return ''
    餘 = 餘去鐘
    問頭 = 餘.lower().rfind('how')
    前半 = 餘[:問頭] if 問頭 >= 0 else 餘
    先快 = re.search(f'(?i)\\bis (\\d+(?:\\.\\d+)?) {率[2]}s? ({_快}|{_慢})\\b', 前半) or re.search(f'(?i)\\b({_快}|{_慢}) (?:of )?(?:the )?(?:correct|true|actual|real|right) time by (\\d+(?:\\.\\d+)?) {率[2]}s?\\b', 前半)
    if 先快:
        if 先快.lastindex == 2 and 先快[1].lower().isalpha():
            先值, 先向, 先起 = (先快[2], _往(先快[1]), 先快.start(2))
        else:
            先值, 先向, 先起 = (先快[1], _往(先快[2]), 先快.start(1))
    else:
        先值 = 先向 = ''
        先起 = -1
    數 = [d for d in 標.數們(餘) if not (先快 and d['起'] == 先起)]
    if len(數) != 1 or bool(先快) == bool(_對準.search(文)) or (先快 and 先向 != 向):
        return ''
    問數 = lambda 句: 標.問數(問一題, 句)
    d = 數[0]
    if d['名'] == 率[2].lower():
        if not re.search('(?i)\\bhow (?:many (?:hours|days|weeks)|long)\\b', 問):
            return ''
        到 = 問數(標.差(d['值'], 先值)) if 先快 else d['值']
        return 標.商(到, 率[1]) if 到 else ''
    if not re.search(f'(?i)\\bhow (?:many {率[2]}s?|much|far)\\b', 問) or not (每 := 單位換算.單位(率[3])) or (not (單 := 單位換算.單位(d['名']))) or (單.dim != '時間'):
        return ''
    倍 = 單.factor / 每.factor
    if 倍.denominator != 1:
        return ''
    次 = d['值'] if 倍 == 1 else 問數(標.積(d['值'], str(倍)))
    if not 次:
        return ''
    return 標.積(次, 率[1]) if not 先快 else 標.和(先值, 問數(標.積(次, 率[1])))

def _說得出(題: str, 句: str) -> str:
    if re.search(f'(?i)\\bat {_鐘點}\\b', 句) and re.search('(?i)\\b(?:gains?|loses?)\\b', 題):
        return '起始基準鐘點只標記起點，不影響累計快慢分鐘數'
    return ''
先算.說得出 = _說得出
