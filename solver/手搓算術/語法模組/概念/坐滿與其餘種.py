# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from 詞形 import 單 as _單
_坐滿句 = re.compile('^(?:Every|Each|All) (?P<座>seats?)(?: in (?P<幾>\\d+) (?P<排>[a-z]+))? (?:is|are|was|were) (?:occupied|taken|filled|full)\\.$', re.I)
_排句 = re.compile('(?:has|had|are|were|contains?) (?P<幾>\\d+) (?P<排>[a-z]+) (?:of|with) (?P<每>\\d+) (?P<座>seats?)\\b', re.I)
_坐人問 = re.compile('^How many (?P<人>[a-z]+) (?:are|were) (?:seated|sitting|there)(?: now| in all| in total| altogether)?\\?$', re.I)
_其餘種句 = re.compile('^(?P<幾>[\\w-]+) (?P<物>[a-z]+) (?:in|on|from|of) (?:each|every) (?P<盒>[a-z]+) (?P<係>is|are|was|were) (?:an? )?(?P<甲>[a-z]+),? and (?:every|each|all the|the) other (?:[a-z]+) (?:is|are|was|were) (?:an? )?(?P<乙>[a-z]+)\\.$', re.I)
_問某種 = re.compile('^How many (?:(?P<總>[a-z]+) (?:are|were) (?!there\\b)(?=[a-z]+\\?))?(?P<問物>[a-z]+)(?: are there| were there| do they have)?(?: in all| in total| altogether)?\\?$', re.I)

def _是人(字: str) -> bool:
    import 文法部件
    return bool({'人', '一群人'} & {*文法部件.型別(_單(字.lower())), *文法部件.型別(字.lower())})

def 換(描述們: list, 問: str) -> tuple:
    滿 = [(i, m) for i, s in enumerate(描述們) if (m := _坐滿句.match(s))]
    if len(滿) == 1 and (人 := _坐人問.match(問)) and _是人(人['人']):
        idx, m = 滿[0]
        排們 = [(i, pm) for i, s in enumerate(描述們) if i != idx and (pm := _排句.search(s)) and (_單(pm['座'].lower()) == _單(m['座'].lower()))]
        if len(排們) == 1 and (m['幾'] is None or (_單(排們[0][1]['排'].lower()) == _單(m['排'].lower()) and int(m['幾']) <= int(排們[0][1]['幾']))):
            i, pm = 排們[0]
            新 = list(描述們)
            新[i] = f"{新[i][:pm.start('幾')]}{m['幾'] or pm['幾']}{新[i][pm.end('幾'):]}"
            return ([s for k, s in enumerate(新) if k != idx], 'How many seats are there?', '坐滿等於座位數')
    分 = [(i, m) for i, s in enumerate(描述們) if (m := _其餘種句.match(s))]
    qm = _問某種.match(問)
    if len(分) == 1 and qm:
        idx, m = 分[0]
        甲, 乙, 問單 = (_單(m['甲'].lower()), _單(m['乙'].lower()), _單(qm['問物'].lower()))
        if 問單 == 乙 and 甲 != 乙 and (not qm['總'] or _單(qm['總'].lower()) == _單(m['物'].lower())):
            新 = list(描述們)
            新[idx] = f"{m['幾']} {m['物']} in each {m['盒']} {m['係']} {m['甲']}."
            物複 = m['物'] if m['物'].endswith('s') else f"{m['物']}s"
            return (新, f"How many {物複} are not {m['甲']}?", '其餘都是另一種')
    return (描述們, 問, '')
