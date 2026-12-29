# -*- coding: utf-8 -*-
import re
import 尺寸句 as 法
_屬 = {'areas': 'area', 'perimeters': 'perimeter', 'volumes': 'volume', 'lengths': 'length', 'widths': 'width', 'heights': 'height'}

def _東西(段: str) -> str:
    段 = re.sub('^(?:the (?:[a-z]+ )?|that |those )of (?=(?:the|a|his|her|[A-Z]))', '', re.sub(f"^the (?:{'|'.join([*_屬, *_屬.values()])}) of ", '', 段.strip()))
    return re.sub(f"'s (?:{'|'.join([*_屬, *_屬.values()])})$", '', 段)

def 換(問句: str) -> list:
    問 = re.sub('\\s+', ' ', 問句.strip().rstrip('?').strip())
    字們, 比 = (re.findall('[a-z]+', 問.lower()), 法._詞['比大小'])
    量 = next((_屬.get(w, w) for w in 字們 if w in _屬 or w in _屬.values()), None)
    if (m := re.fullmatch('(?i)what is the difference (?:between|in) (?:their (?P<甲>[a-z]+)|(?:the )?[a-z]+ (?:of|between) (?P<乙>.+))', 問)):
        二 = (m['乙'] or '').split(' and ')
        return [f"the difference in {量} between {(' and '.join(二) if len(二) == 2 else 'the two things')} is ¿"] if 量 and (m['甲'] or len(二) == 2 or re.match('(?i)(?:the )?(?:two|both) ', m['乙'])) else []
    m = re.fullmatch('(?i)how (?:much|many (?P<單>(?:square |cubic )?[a-z]+)) (?P<比>[a-z]+)(?: in (?P<量>[a-z]+))? (?:is|are) (?P<甲>.+?)(?: than (?P<乙>.+?))?(?: in (?P<單二>(?:square |cubic )?[a-z]+))?', 問) or re.fullmatch('(?i)how many (?P<比>more|less|fewer|greater) (?P<單>(?:square |cubic )?[a-z]+) (?:is|are) (?P<甲>.+?)(?: than (?P<乙>.+?))?', 問)
    if not m or m['比'].lower() not in 比:
        return []
    單 = m['單'] or m.groupdict().get('單二') or ''
    量 = 量 or 比[m['比'].lower()] or ('area' if 單.lower().startswith('square ') else 'volume' if 單.lower().startswith('cubic ') else '')
    if not 量:
        return []
    甲, 乙 = (_東西(m['甲']), _東西(m['乙']) if m['乙'] else '')
    if not 乙:
        if not re.match('(?i)the (?:larger|bigger|smaller|longer|shorter|wider|taller|first|second|other) [a-z ]+$', 甲):
            return []
        兩 = 'the two things'
    else:
        兩 = f'{甲} and {乙}'
    return [f"the difference in {量} between {兩} is ¿{(' ' + 單 if 單 else '')}"]

def 方向(問句: str) -> int:
    m = re.match('(?i)how (?:much|many (?:square |cubic )?[a-z]+) ([a-z]+)\\b.* than |how many (more|less|fewer|greater) (?:square |cubic )?[a-z]+\\b.* than ', re.sub('\\s+', ' ', 問句.strip()))
    if not m:
        return 0
    g = (m[1] or m[2]).lower()
    if g not in 法._詞['比大小']:
        return 0
    return -1 if g in 法._詞['比較小'] else 1
