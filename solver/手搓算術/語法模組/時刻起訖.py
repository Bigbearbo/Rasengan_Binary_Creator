# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
_詞 = json.loads((Path(__file__).resolve().parent / '時刻起訖.json').read_text(encoding='utf-8'))
_鐘 = '(?:\\d{1,2}(?::\\d\\d)? ?(?:[ap]\\.m\\.|[ap]m\\b)|(?:12:00 )?noon\\b|(?:12:00 )?midnight\\b)'
_日 = '(?: (?:on )?(?:the )?(?:next|following|same) (?:day|morning))'
_選 = lambda ws: '|'.join(sorted(map(re.escape, ws), key=len, reverse=True))

def _正鐘(題):
    t = re.sub('(?<=\\d)( ?)([AaPp])\\.?[Mm]\\b\\.?(?= [A-Z]|$)', lambda m: f' {m[2].lower()}.m.\x00', 題)
    t = re.sub('(?<=\\d) ?([AaPp])\\.?[Mm]\\b\\.?', lambda m: f' {m[1].lower()}.m.', t).replace('\x00', '')

    def 補(m):
        a, b = (int(m[2].split(':')[0]), int(m[4].split(':')[0]))
        return f'{m[1]} {m[2]} {m[5]} {m[3]} {m[4]} {m[5]}' if a < b < 12 else m[0]
    return re.sub('\\b(from|between) (\\d{1,2}(?::\\d\\d)?) (to|until|till|and) (\\d{1,2}(?::\\d\\d)?) ([ap]\\.m\\.)', 補, t)

def _切(題):
    return [s for s in re.split('(?<=[.!?])\\s+(?=[A-Z])', 題.strip()) if s]

def _鐘字(t):
    t = t.strip()
    t = '12:00 p.m.' if 'noon' in t else '12:00 a.m.' if 'midnight' in t else t
    return re.sub('^(\\d+) ', '\\1:00 ', t)

def _問長(問主線, a, b, 日, 單='minutes'):
    隔 = ' the next day' if re.search('next|following', 日 or '') else ''
    if 'midnight' in b and (not 隔):
        隔 = ' the next day'
    r = 問主線(f"A trip starts at {_鐘字(a)} and ends at {_鐘字(b)}{(隔 if 隔 else '')}{('.' if 隔 else '')} How many {單} does the trip take?")
    if not isinstance(r, dict) or r.get('判') != '答':
        return (None, None)
    try:
        v = Fraction(str(r.get('答')))
    except (ValueError, ZeroDivisionError):
        return (None, None)
    return (v, r) if 0 < v <= 2880 else (None, None)

def _動原(w):
    import 詞形
    return 詞形.動詞原形(w) or 詞形.幹(w) or w

def _起訖(句):
    m = re.search(f'\\b(?:from|between) ({_鐘})(?: (?:to|until|till|and)) ({_鐘})({_日})?', 句)
    if m:
        return (句[:m.start()].strip(), m[1], m[2], m[3] or '', 句[m.end():].strip(' .'), None)
    m = re.match(f"^(.+?) ({_選(_詞['起'])})((?: [a-z]+){{0,4}}?) at ({_鐘})(?: and|\\.? (?:He|She|It|They|he|she|it|they)(?: then)?) ({_選(_詞['止'])})((?: [a-z]+){{0,4}}?) at ({_鐘})({_日})?\\.?$", 句)
    if not m:
        return None
    ing = re.match('^ (?:to )?([a-z]+?)(?:ing)?$', m[3] or '')
    動 = None
    if ing:
        for k in _詞['做事']:
            if ing[1] in (k, k.rstrip('e'), k + k[-1]):
                動 = k
    return (m[1] + (f' {動}s' if 動 else ''), m[4], m[7], m[8] or '', '', 動)

def _休息(句):
    if not set(re.findall('[a-z]+', 句.lower())) & set(_詞['休息']):
        return None
    import 數詞
    句 = re.sub('[A-Za-z]+', lambda w: str(數詞.個[w[0].lower()]) if w[0].lower() in 數詞.個 else w[0], 句)
    m = re.search('\\b(\\d+) breaks? of (\\d+)[- ](minute|hour)s?(?: each)\\b', 句) or re.search('\\b(\\d+) (\\d+)-(minute|hour) breaks\\b', 句)
    if m:
        return int(m[1]) * int(m[2]) * (60 if m[3] == 'hour' else 1)
    ns = re.findall('\\d+(?:\\.\\d+)?', 句)
    m = re.search('\\b(?:a |an |one )?(\\d+)[- ](minute|hour)s?\\b', 句)
    if m and len(ns) == 1 and (not re.search('\\b(?:every|each|breaks|or|if|not|paid)\\b', 句)):
        return int(m[1]) * (60 if m[2] == 'hour' else 1)
    return -1

def _問的是整段(問, 身, 動):
    m = re.match('^How many (minutes|hours)\\b([^,?]*)\\?$', 問)
    if not m or re.search('\\d', 問) or re.search('\\b(?:more|less|longer|each|per|every|week|month|before|after|left)\\b', m[2]):
        return None
    身幹 = {_動原(w) for w in re.findall('[a-z]+', 身.lower())} | set(re.findall('[a-z]+', 身.lower()))
    for w in re.findall('[A-Za-z]+', m[2]):
        if w[0].isupper():
            if w not in 身:
                return None
            continue
        if w == 'sleep' and re.search('\\b(?:bed|asleep)\\b', 身):
            continue
        if w not in _詞['虛'] and w not in _詞['整段'] and (w not in 身幹) and (_動原(w) not in 身幹):
            return None
    return m[1]

def _標(r, 說):
    return dict(r, 因=f'（時刻起訖，問主線）{說}')

def 可信(題, r) -> bool:
    if not isinstance(r, dict) or r.get('判') != '答':
        return False
    import 指揮前置
    import 每句出事實
    if not 每句出事實.讀不出的句(題):
        return True
    import 數詞
    字數 = set(數詞.整數詞(百=True, 千=True, 打=True)) | set(數詞.成組詞) | set(數詞.倍數詞) | set(數詞.分母值) | {x + 's' for x in 數詞.分母值}
    身 = ' '.join(_切(題)[:-1]).lower()
    return not set(re.findall('[a-z]+', 身)) & 字數 and 指揮前置.回退全消費(題, r).get('判') == '答'

def 接(題: str, 問主線, 拒因: str=''):
    if '\n' in 題.strip() or not re.search(f'(?i)\\d ?[ap]\\.?m\\b|\\bnoon\\b|\\bmidnight\\b', 題) or (not 題.strip().endswith('?')):
        return None
    題 = re.sub('\\ba break\\b(?= of \\d)', '1 break', _正鐘(題.strip())).replace('1 break of', 'a break of')
    句們 = _切(題)
    if len(句們) < 2:
        return None
    身們, 問 = (句們[:-1], 句們[-1])
    if re.search(_鐘, 問):
        return None
    身 = ' '.join(身們)
    鐘們 = re.findall(_鐘, 身)
    m = re.match(f'^(.+?) (lasts|lasted) ([^.]*?(?:minutes?|hours?))(?:\\. It| and) (starts|started|begins|began|ends|ended) at ({_鐘})\\.?$', 身)
    if m and re.match('^(?:What time|When) (?:does|did|will) (?:it|the [a-z]+) (?:end|finish|start|begin)\\?$', 問):
        新 = f'{m[1]} {m[4]} at {m[5]} and {m[2]} {m[3]}. {問}'
        if 新 != 題:
            r = 問主線(新)
            return _標(r, 新) if isinstance(r, dict) and r.get('判') == '答' else None
    if len(鐘們) == 2 and re.match('^How many (minutes|hours) (?:are|is) (?:there )?between [a-z0-9 ]+\\?$', 問):
        單 = re.match('^How many (\\w+)', 問)[1]
        餘 = re.sub(_鐘, '', 身)
        if re.search('\\d', 餘) or len(身們) > 2 or re.search(f"next day|following|{_選(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'])}", 餘):
            return None
        _, r = _問長(問主線, 鐘們[0], 鐘們[1], '', 單)
        return _標(r, f'{鐘們[0]} 到 {鐘們[1]}') if r else None
    段們 = []
    i = 0
    新身 = []
    while i < len(身們):
        x = _起訖(身們[i])
        if not x and i + 1 < len(身們) and (x := _起訖(身們[i] + ' ' + 身們[i + 1])) and (len(re.findall(_鐘, 身們[i])) == 1):
            i += 1
        段們 += [(len(新身), x)] if x else []
        新身.append(x if x else 身們[i])
        i += 1
    if not 段們 or len(鐘們) != 2 * len(段們):
        return None
    if len(段們) == 1:
        號, (前, a, b, 日, 後, 動) = 段們[0]
        旁 = [s for k, s in enumerate(新身) if k != 號]
        休 = [_休息(s) for s in 旁]
        單 = _問的是整段(問, 身 + (f' {動}' if 動 else ''), 動)
        if 單 and (not re.search('\\d', 前 + 後)) and (not re.search('\\b(?:every|each|daily|and|except)\\b', 後)):
            if all((x is None and (not re.search('\\d', s)) for x, s in zip(休, 旁))):
                _, r = _問長(問主線, a, b, 日, 單)
                return _標(r, f'{a} 到 {b}') if r else None
            扣 = [x for x in 休 if x is not None]
            做 = any((re.search(f'\\b{k}\\b', 問) for k in _詞['做事']))
            if 扣 and -1 not in 扣 and 做 and all((x is not None or not re.search('\\d', s) for x, s in zip(休, 旁))):
                長, _ = _問長(問主線, a, b, 日)
                if 長 is None or 長 <= sum(扣):
                    return None
                話 = f"There are {長} minutes. {' '.join((f'{x} minutes are used.' for x in 扣))} How many minutes are left?"
                r = 問主線(話)
                if not isinstance(r, dict) or r.get('判') != '答':
                    return None
                return _標(r, 話)
    if any((_休息(s) is not None for s in 新身 if isinstance(s, str))) or re.search('\\b(?:what time|when)\\b', 問, re.I):
        return None
    if re.search(f"\\b(?:days?|weeks?|months?|years?|weekdays?|weekends?|daily|weekly|nightly|{_選(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'])})\\b", re.sub(_日, '', 題)):
        return None
    if re.match('^How many (?:minutes|hours)\\b', 問) and (not _問的是整段(問, 身, None)):
        return None
    出 = []
    for s in 新身:
        if isinstance(s, str):
            出.append(s)
            continue
        前, a, b, 日, 後, 動 = s
        if re.search(f"\\b(?:{_選(_詞['起'])})\\b", 前) or not 前:
            return None
        長, _ = _問長(問主線, a, b, 日)
        if 長 is None:
            return None
        時 = 長 / 60
        多 = f"{時} hour{('s' if 時 != 1 else '')}" if 時.denominator == 1 else f'{float(時)} hours' if 時.denominator in (2, 4) else f'{長} minutes'
        出.append(f"{前} for {多}{(' ' + 後 if 後 and 後[0] not in ',.' else 後)}.")
    新 = ' '.join(出 + [問])
    r = 問主線(新)
    return _標(r, 新) if 可信(新, r) else None

def 填時長(題: str, 問主線) -> str:
    收 = []

    def 聽(x):
        if x.startswith('A trip starts at '):
            return 問主線(x)
        收.append(x)
        return {'判': '拒'}
    接(題, 聽)
    return 收[-1] if len(收) == 1 and 收[0].endswith(_切(_正鐘(題))[-1]) else 題
