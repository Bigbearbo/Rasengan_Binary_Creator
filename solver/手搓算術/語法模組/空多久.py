# -*- coding: utf-8 -*-
from __future__ import annotations
import re

def _分(m) -> int | None:
    時, 分, 半 = (int(m['時']), int(m['分'] or 0), (m['半'] or '').lower()[:1])
    return (時 % 12 + (12 if 半 == 'p' else 0)) * 60 + 分 if 半 and 時 <= 12 and (分 < 60) else None
_鐘 = re.compile('(?<![\\d:.])(?P<時>\\d{1,2})(?::(?P<分>\\d\\d))? ?(?P<半>[ap])\\.? ?m\\b\\.?', re.I)

def 照題(題: str) -> str:
    if re.search('[\\u4e00-\\u9fff%$]', 題) or len((鐘們 := [*_鐘.finditer(題)])) != 2:
        return 題
    import 長方水箱
    文 = _鐘.sub(lambda m: f"T{'AB'[m.start() != 鐘們[0].start()]}{('.' if m[0].endswith('.') and re.match('(?: [A-Z]|$)', 題[m.end():]) else '')}", 題)
    import 題文正規
    *句, 問 = 題文正規.切句(re.sub('\\s+', ' ', 文.strip()))
    if (m := re.match('(?i)(?:if|since) (?P<件>[^?]+?), (?P<問>how [^?]+\\?)$', 問)):
        句, 問 = ([*句, m['件']], m['問'])
    if not 句 or not 問.endswith('?') or re.search('\\bT[AB]\\b', ' '.join(句)) is None:
        return 題
    身 = 長方水箱.寫成數(re.sub('(?i)\\bhalf an hour\\b|\\ba half[- ]hour\\b', '30 minutes', re.sub('(?i)\\b(?:an|one) hour\\b', '1 hour', '. '.join((x.rstrip('. ') for x in 句)) + '.')))
    久 = [*re.finditer('(?<![\\w.])(?P<數>\\d+)[- ](?P<單>minute|hour|min)s?\\b', 身)]
    if len(久) > 3 or len(re.findall('(?<![\\w.])\\d', 身)) != len(久) or re.search('\\d', 問) or re.search('(?i)\\b(?:not|never|than|late[r]?|early|earlier|ago|each|every|per|half|twice|yesterday|tomorrow|next day)\\b', 身):
        return 題
    if not re.match('(?i)how (?:much (?:free |spare |more )?time|many (?:more )?(?:minutes|hours)|long)\\b', 問) or not re.search('(?i)\\b(?:between|until|till|before|left|to spare|free)\\b', 問):
        return 題
    if 久 and (re.search('(?i)\\bbetween (?:the )?(?:start|starting|beginning|leaving)\\b|\\b(?:did|does|will|is|was) [a-z ]*(?:last|take)\\b', 問) or not re.search('(?i)\\b(?:finish\\w*|end|ends|ending|done|over|gets?|getting|arriv\\w+|return\\w*|have|has|left|spare|free|leave|after)\\b', 問)):
        return 題
    甲, 乙 = (_分(m) for m in 鐘們)
    if 甲 is None or 乙 is None or 甲 == 乙:
        return 題
    起, 迄 = 鐘們 if 甲 < 乙 else 鐘們[::-1]
    用 = sum((int(m['數']) * (60 if m['單'] == 'hour' else 1) for m in 久))
    if 用 >= abs(乙 - 甲):
        return 題
    單 = 'hours' if re.match('(?i)how many (?:more )?hours\\b', 問) else 'minutes'
    寫 = lambda m: f"{int(m['時'])}:{m['分'] or '00'} {m['半'].lower()}.m."
    if not 久:
        return f'The event starts at {寫(起)} and ends at {寫(迄)} How many {單} does the event last?'
    歇 = ' '.join((f"Tom rests for {m['數']} {('hours' if m['單'] == 'hour' else 'minutes')}." for m in 久))
    return f'Tom works from {寫(起)} to {寫(迄)} {歇} How many {單} does Tom work?'
