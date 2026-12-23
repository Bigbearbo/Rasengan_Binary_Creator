# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_問 = re.compile('^How many (?P<物>[a-z]+(?: [a-z]+)?) (?:were|was|have been) (?P<動>[a-z]+)(?: (?P<副>out|away|off))? ?(?P<尾>in total|altogether|in all)\\?$')
_主 = re.compile('^(?:(?:Then|Later|Today|Yesterday|After that),? |On [A-Z][a-z]+,? )?(?P<主>He|She|It|They|(?:(?:The|A|An) )?[A-Za-z]+(?: [a-z]+)?) (?P<動>[a-z]+)\\b')

def 照題(題: str) -> str:
    import 詞形
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) < 2 or not (m := _問.match(句們[-1])):
        return 題
    原 = 詞形.動詞還原(m['動'])
    if not 原 or 原[1] not in ('分', '過'):
        return 題
    有原來 = re.search(f"\\b(?:had|has|have) [\\d,]+ (?:[a-z]+ )?{m['物'].split()[-1]}\\b", ' '.join(句們[:-1]))
    主們 = []
    for s in 句們[:-1]:
        同 = [w for w in re.findall('[a-z]+', s) if (r := 詞形.動詞還原(w)) and r[0] == 原[0]]
        if not 同:
            continue
        n = _主.match(s)
        if len(同) != 1 or not n or n['動'] != 同[0] or re.search('\\b(?:not|never|by|back)\\b', s):
            return 題
        主們.append(re.sub('^(?:A|An|The) ', 'the ', n['主']))
    if len(句們) == 3 and len(set(主們)) == 2 and (not m['副']) and all((re.match('the [a-z]+$|[A-Z][a-z]+$', x) and x not in ('He', 'She', 'It', 'They') for x in 主們)) and any((x.startswith('the ') for x in 主們)) and all((re.fullmatch(f".*? \\d+ {m['物']}\\.", s) for s in 句們[:-1])):
        return ' '.join([*句們[:-1], f"How many {m['物']} did {主們[0]} and {主們[1]} {原[0]} {m['尾']}?"])
    if len(set(主們)) != 1 or not 有原來:
        return 題
    主 = 主們[0].lower() if 主們[0] in ('He', 'She', 'It', 'They') else 主們[0]
    副 = f" {m['副']}" if m['副'] else ''
    return ' '.join([*句們[:-1], f"How many {m['物']} did {主} {原[0]}{副} {m['尾']}?"])
