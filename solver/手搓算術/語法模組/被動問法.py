# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_問 = re.compile('^How many (?P<物>[a-z]+(?: [a-z]+)?) (?:were|was|have been) (?P<動>[a-z]+)(?: (?P<副>out|away|off))? ?(?P<尾>in total|altogether|in all)\\?$')
_主 = re.compile('^(?:(?:Then|Later|Today|Yesterday|After that),? |On [A-Z][a-z]+,? )?(?P<主>He|She|It|They|(?:(?:The|A|An) )?[A-Za-z]+(?: [a-z]+)?) (?P<動>[a-z]+)\\b')
_一筆 = re.compile('(?:^|, |\\band |\\bbut |\\bwhile )(?P<誰>(?:[Aa]|[Aa]n|[Tt]he) [a-z]+|[A-Z][a-z]+) (?P<動>[a-z]+) \\d+ (?P<物>[a-z]+)\\b')

def _別人做別的(身: list, 物: str, 原: str) -> list:
    import 每句出事實
    import 詞形
    文 = ' '.join(身)
    筆 = [(m['誰'], 詞形.動詞原形(m['動'])) for s in 身 for m in _一筆.finditer(s) if m['物'] == 物.split()[-1]]
    動們 = {v for _, v in 筆}
    if 'make' in 動們 and all((每句出事實._方向().get(v) == '得' for v in 動們)) or not (len(筆) >= 2 and len(筆) == len(re.findall('\\d+', 文)) and ([v for _, v in 筆].count(原) == 1) and (len({w for w, _ in 筆}) == len(筆))):
        return []
    return [x[0].upper() + x[1:].rstrip('.') + '.' for s in 身 for x in re.split(',? (?:and|but|while) (?=(?:(?:an?|the) )?[A-Za-z]+ [a-z]+ \\d)', s)]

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
    分 = [] if 有原來 or m['副'] else _別人做別的(句們[:-1], m['物'], 原[0])
    主們 = []
    for s in 分 or 句們[:-1]:
        同 = [w for w in re.findall('[a-z]+', s) if (r := 詞形.動詞還原(w)) and r[0] == 原[0]]
        if not 同:
            continue
        n = _主.match(s)
        if len(同) != 1 or not n or n['動'] != 同[0] or re.search('\\b(?:not|never|by|back)\\b', s):
            return 題
        主們.append(re.sub('^(?:A|An|The) ', 'the ', n['主']))
    if len(句們) == 3 and len(set(主們)) == 2 and (not m['副']) and all((re.match('the [a-z]+$|[A-Z][a-z]+$', x) and x not in ('He', 'She', 'It', 'They') for x in 主們)) and any((x.startswith('the ') for x in 主們)) and all((re.fullmatch(f".*? \\d+ {m['物']}\\.", s) for s in 句們[:-1])):
        return ' '.join([*句們[:-1], f"How many {m['物']} did {主們[0]} and {主們[1]} {原[0]} {m['尾']}?"])
    if len(set(主們)) == 1 and 分:
        return ' '.join([*分, f"How many {m['物']} did {主們[0]} {原[0]}?"])
    if len(set(主們)) != 1 or not 有原來:
        return 題
    主 = 主們[0].lower() if 主們[0] in ('He', 'She', 'It', 'They') else 主們[0]
    副 = f" {m['副']}" if m['副'] else ''
    return ' '.join([*句們[:-1], f"How many {m['物']} did {主} {原[0]}{副} {m['尾']}?"])
