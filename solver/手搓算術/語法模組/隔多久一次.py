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
_鐘式 = '(?:\\d{1,2}:\\d\\d(?: ?[ap]\\.?m\\.?)?|\\d{1,2} ?[ap]\\.?m\\.?|noon|midnight)'
_序詞 = {w: k for k, w in enumerate(__import__('數詞').第幾字) if w}
_第幾禁 = re.compile('(?i)\\b(?:not|never|except|delay(?:s|ed)?|late|early|cancel(?:s|ed|led)?|skip(?:s|ped)?|double|twice|half|percent|extra|different|another|both)\\b|[%$]')

def _正規鐘(s: str) -> str:
    s = s.strip().rstrip('.')
    lo = s.lower()
    if lo == 'noon':
        return '12:00 PM'
    if lo == 'midnight':
        return '12:00 AM'
    m = re.fullmatch('(\\d{1,2})(?::(\\d\\d))? ?([ap])\\.?m\\.?', lo)
    if not m:
        m2 = re.fullmatch('(\\d{1,2}):(\\d\\d)', lo)
        if not m2 or not (0 <= int(m2[1]) <= 23 and 0 <= int(m2[2]) <= 59):
            return ''
        return f'{int(m2[1])}:{m2[2]}'
    h, mn = (int(m[1]), int(m[2] or '0'))
    if not (1 <= h <= 12 and 0 <= mn <= 59):
        return ''
    return f'{h}:{mn:02d} {m[3].upper()}M'

def _第幾班(題: str, 問一題) -> str:
    import 標準問 as 標
    import 題文正規
    import 換成問的單位
    from 詞形 import 單 as _單
    if not 題.isascii() or _第幾禁.search(題):
        return ''
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    if not 2 <= len(句們) <= 4 or any((x.endswith('?') for x in 句們[:-1])):
        return ''
    身, 問 = (' '.join(句們[:-1]), 句們[-1])
    if re.match('(?i)^(?:at )?what(?: clock)? time\\b|^when\\b', 問):
        return ''
    m隔 = re.search('(?i)\\b(?:every|each) (\\d+(?:\\.\\d+)?) (minute|hour|second)s?\\b', 身) or re.search('(?i)\\bintervals? of (\\d+(?:\\.\\d+)?) (minute|hour|second)s?\\b', 身) or re.search('(?i)\\b(?:at )?(\\d+(?:\\.\\d+)?)-(minute|hour|second) intervals?\\b', 身) or re.search('(?i)\\b(?:each (?:successive|following|next)|every (?:successive|following|next)|the next) [^.;]*?\\b(\\d+(?:\\.\\d+)?) (minute|hour|second)s? (?:after|later than) the (?:previous|last|prior|preceding)\\b', 身) or re.search('(?i)\\b(?:separated|spaced) by (\\d+(?:\\.\\d+)?) (minute|hour|second)s?\\b', 身)
    if not m隔:
        return ''
    隔值, 隔單 = (m隔[1], _單(m隔[2].lower()))
    m問單 = re.search('(?i)\\b(minutes?|hours?|seconds?)\\b', 問)
    if not m問單 or not re.search('(?i)\\b(?:after|since|from|past)\\b', 問):
        return ''
    問單 = _單(m問單[1].lower())
    倍 = 換成問的單位.倍(隔單, 問單)
    if 倍 is None:
        return ''
    身鐘 = [_正規鐘(x) for x in re.findall(_鐘式, 身, re.I)]
    問鐘 = [_正規鐘(x) for x in re.findall(_鐘式, 問, re.I)]
    if len(身鐘) > 1 or len(問鐘) > 1 or '' in 身鐘 or ('' in 問鐘):
        return ''
    if 問鐘:
        if not 身鐘 or 身鐘[0] != 問鐘[0]:
            return ''
    elif not re.search('(?i)\\b(?:after|since|from) the (?:first|1st|initial|starting|start|beginning)\\b', 問):
        return ''
    問標 = re.sub('(?i)\\b(?:after|since|from) the (?:first|1st|initial|starting|start|beginning)(?:\\s+[a-z]+)?\\b', '', 問)
    m序 = re.search('(?i)\\b(?:the )?(\\d+)(?:st|nd|rd|th)\\s+[a-z]+\\b', 問標) or re.search(f"(?i)\\b(?:the )?({'|'.join(_序詞)})\\s+[a-z]+\\b", 問標) or re.search('(?i)\\b[a-z]+\\s+(?:number|no\\.?|#)\\s*(\\d+)\\b', 問標)
    if not m序:
        return ''
    原序 = m序[1].lower()
    第 = int(原序) if 原序.isdigit() else _序詞.get(原序, 0)
    if 第 < 1:
        return ''
    去身 = re.sub(_鐘式, '', 身, flags=re.I)
    去身 = 去身[:m隔.start()] + 去身[m隔.end():] if len(去身) == len(身) else re.sub(f'\\b{re.escape(隔值)}\\b', '', 去身, count=1)
    if re.search('(?<!\\w)\\d+(?:\\.\\d+)?(?!\\w)', re.sub('(?i)\\b1st\\b|\\bnumber 1\\b', '', 去身)):
        return ''
    去問 = re.sub(_鐘式, '', 問, flags=re.I)
    去問 = re.sub(f'(?i)\\b{第}(?:st|nd|rd|th)?\\b', '', 去問, count=1)
    if re.search('(?<!\\w)\\d+(?:\\.\\d+)?(?!\\w)', re.sub('(?i)\\b1st\\b', '', 去問)):
        return ''
    if 第 == 1:
        return 標.差('1', '1')
    次 = 標.問數(問一題, 標.差(str(第), '1'))
    if not 次:
        return ''
    if 倍 == 1:
        算式 = 標.積(次, 隔值)
    elif 倍.denominator == 1:
        每段 = 標.問數(問一題, 標.積(隔值, str(倍.numerator)))
        算式 = 標.積(次, 每段) if 每段 else ''
    else:
        總原 = 標.問數(問一題, 標.積(次, 隔值))
        if not 總原:
            return ''
        if 倍.numerator != 1:
            總原 = 標.問數(問一題, 標.積(總原, str(倍.numerator)))
            if not 總原:
                return ''
        算式 = 標.商(總原, str(倍.denominator))
    if not 算式:
        return ''
    if 身鐘 and (not 問鐘) and (問單 in ('minute', 'hour')):
        總 = 標.問數(問一題, 算式)
        if 總 and 總.replace('.', '', 1).isdigit() and (float(總) * (60 if 問單 == 'hour' else 1) <= 720):
            果終 = 問一題(f'The event starts at {身鐘[0]} and lasts {總} {問單}s. What time does the event end?')
            if 果終['判'] == '答' and 果終['答']:
                return f"The event starts at {身鐘[0]} and ends at {果終['答']}. How many {問單}s does the event last?"
    return 算式

def 先換(題: str, 問一題) -> str:
    import 題文正規
    import 換成問的單位
    from 比例的說法 import _寫成數字, _單
    from 和差的認字 import 問成平句
    if not _一起.search(題):
        return _第幾班(題, 問一題)
    if not re.search('\\b(?:every|each|intervals?)\\b', 題):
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

def _說得出(題: str, 句: str) -> str:
    import 題文正規
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    if len(句們) < 2:
        return ''
    問 = 句們[-1]
    if re.search('(?i)\\b(?:after|since|from) the (?:first|1st|initial|starting|start|beginning)\\b', 問) and re.search(_鐘式, 句, re.I) and (not re.search('(?i)\\b(?:every|each|intervals?|after the (?:previous|last|prior|preceding)|separated|spaced)\\b', 句)):
        return '只問距首班經過多久，首班鐘點不影響間隔乘積'
    return ''
先換.說得出 = _說得出
if __name__ == '__main__':
    import sys
    from 描述入口 import 解
    for q in sys.argv[1:]:
        print(先換(q, 解) or '（不換）')
