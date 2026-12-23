# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_誰 = '(?:[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|[Tt]he [a-z]+)'
_時 = '(?:today|yesterday|this morning|on (?:mon|tues|wednes|thurs|fri|satur|sun)day)'

def _去時間(句: str) -> str:
    s = re.sub(f'(?i)^{_時},? (?=\\S)', '', 句.rstrip('.').strip())
    return re.sub(f'(?i),? {_時}$', '', s)
_原有 = re.compile(f'^(?P<誰>{_誰}|It|it|I|We) (?:had|started with|began with) (?P<n>\\$?\\d[\\d,]*(?:\\.\\d+)?)(?P<物> [a-z]+(?: [a-z]+)?)?(?: (?:at first|before|before that|originally|to start with|to begin with|in the beginning))?$')
_那之前 = re.compile('^Before (?:that|this|it|then|[a-z]+ing(?: (?:it|this|them|(?:the|this|that|his|her|their|these|those) [a-z]+))?), (?P<誰>[A-Z][a-z]+) had (?P<餘>\\$?\\d[\\d,]*(?:\\.\\d+)?(?: [a-z]+){0,2})\\.$')

def _那之前有(句們: list):
    for i, 句 in enumerate(句們[1:-1], 1):
        m = _那之前.match(句)
        if m and len(re.findall(f"\\b{m['誰']}\\b", ' '.join(句們[:i]))) == 1 and (not re.search(f"\\b{m['誰']} (?:has|had|started|began)\\b", ' '.join(句們[:i]))):
            return [f"{m['誰']} had {m['餘']}.", *句們[:i], *句們[i + 1:]]
    return None

def _排(句們: list):
    import 每句出事實
    if len(句們) < 3:
        return None
    向 = 每句出事實._方向()
    for i, 句 in enumerate(句們[1:-1], 1):
        if re.match('(?i)^(?:then|now|after|afterwards|later|so|finally)\\b', 句) or not (m := _原有.match(_去時間(句))):
            continue
        if re.fullmatch('[A-Z][a-z]+', m['誰']) and m['誰'] not in ('He', 'She', 'It', 'They', 'We') and m['物'] and (not any((re.search('\\b(?:has|had)\\b', x) for x in 句們[:i]))) and all((re.match(f"^[A-Z][a-z]+ (?:gives|gave|sends|sent|hands|handed) (?:{m['誰']} \\d+ {m['物'].strip()}|\\d+ {m['物'].strip()} to {m['誰']})\\.$", x) for x in 句們[:i])):
            return [句們[i], *句們[:i], *句們[i + 1:]]
        頭 = re.match('^(?P<主>[A-Z][a-z]+|(?:A|An|The) [a-z]+) (?P<動>[a-z]+) (?:away |out )?.*?\\$?\\d', 句們[0])
        if not 頭 or 頭['主'].lower() in ('there', 'each', 'every'):
            return None
        主 = 頭['主']
        定 = re.sub('^An? ', 'The ', 主)
        if m['誰'].lower() not in ('he', 'she', 'it', 'they') and m['誰'].lower() not in (主.lower(), 定.lower()):
            return None
        for k, 前 in enumerate(句們[:i]):
            f = re.match(f'^(?:{re.escape(主)}|{re.escape(定)}|He|She|It|They) (?P<動>[a-z]+) (?P<餘>.*\\d.*)\\.$', 前)
            if not f or 向.get(f['動']) != '失' or (m['物'] and (not re.search(f"\\b{re.escape(m['物'].split()[-1].rstrip('s'))}", f['餘']))) or re.search('\\b(?:each|every|per|for \\$|%|percent)\\b', 前):
                return None
        if any((re.search('\\b(?:has|had)\\b', s) for k, s in enumerate(句們[:-1]) if k != i)):
            return None
        return [f"{主} had {m['n']}{m['物'] or ''}.", 定 + 句們[0][len(主):], *句們[1:i], *句們[i + 1:]]
    return None

def 排回(題: str) -> str:
    句們 = re.split('(?<=[.!?])\\s+', 題.strip())
    出 = _那之前有(句們) or _排(句們)
    return ' '.join(出) if 出 else 題
