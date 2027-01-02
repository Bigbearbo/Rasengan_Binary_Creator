# -*- coding: utf-8 -*-
from __future__ import annotations
import re

def 照題(題: str) -> str:
    import 文法部件
    import 詞形
    import 題文正規
    句 = 題文正規.切句(題)
    原來 = [*句]
    if (m := next((m for s in 句 if (m := re.match('(?P<前>An? [^;]+); another (?P<後>[a-z]+ \\$?\\d[^;]*)$', s))), None)):
        k = 句.index(m[0])
        句[k:k + 1] = [f"{m['前']}.", f"Another {m['後']}"]
    if len(句) < 2 or re.search('[\\u4e00-\\u9fff]', 題):
        return 題
    for i, s in enumerate(句):
        前 = re.match('(?:An?|One|The first) ([a-z]+) ', 句[i - 1]) if i else None
        if 前 and (m := re.match('Another ([a-z]+)(?= \\$?\\d)', s)) and 詞形.動詞原形(m[1]) and (not re.match('Another ' + 前[1], s)):
            句[i] = f"Another {前[1]}{s[len('Another'):]}"
            if (裝 := re.search('(?<=\\d )([a-z]+)( of [a-z]+)\\.$', 句[i - 1])):
                句[i] = re.sub(f'(?<=\\d ){裝[1]}\\.$', f'{裝[1]}{裝[2]}.', 句[i])
                句[-1] = re.sub(f'(?i)^(how many {裝[1]}) (?!of\\b)', f'\\1{裝[2]} ', 句[-1])
    if (m := re.match('(?:Two|2) (?P<名>[a-z]+)(?P<的> of [a-z]+)? (?P<動>[a-z]+) (?P<甲>\\d[\\d.,]*) and (?P<乙>\\d[\\d.,]*) (?P<物>[a-z]+(?: of [a-z]+)?),? respectively\\.$', 句[0])):
        名, 動 = (詞形.幹(m['名']), m['動'])
        動 = 動 if 動 in ('had', 'held') else 'has' if re.fullmatch('has|have|hold|contain', 動) else f'{動}s'
        問 = re.sub('(?i)^what is their (?:combined|total) (?:volume|capacity|weight|mass|length)\\?$', f"How many {m['物']} are there altogether?", 句[-1])
        句[0:1] = [f"A {名}{m['的'] or ''} {動} {m['甲']} {m['物']}.", f"Another {名}{m['的'] or ''} {動} {m['乙']} {m['物']}."]
        句[-1] = 問
    主 = re.match('(?:An? (?P<名>[a-z]+)|(?P<人>[A-Z][a-z]+)) (?:has|had) ', 句[0])
    if 主 and (m := re.match('After (?P<動>[a-z]+ing) (?P<幾>\\d+ [a-z]+), (?P<問>how (?:many|much) [a-z]+(?: of [a-z]+)? (?:remain|remains|are left|is left|are left over)\\?)$', 句[-1])) and ('人' in 文法部件.型別(主['名']) if 主['名'] else 主['人'] not in ('The', 'There')) and (原 := 詞形.動詞原形(m['動'])):
        句[-1:] = [f"{('The ' + 主['名'] if 主['名'] else 主['人'])} {詞形.動詞變化(原)['三']} {m['幾']}.", m['問'][0].upper() + m['問'][1:]]
    return ' '.join(句) if 句 != 原來 else 題
