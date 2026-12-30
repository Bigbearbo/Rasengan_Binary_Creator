# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
import 題文正規
from 讀者寫行 import 字表

def 照題(題: str) -> str:
    from 概念 import 也一樣, 能做幾個, 說話的人
    題 = 能做幾個.照題(也一樣.照題(題))
    if (新 := 說話的人.照題(題)) != 題:
        return 新
    表 = 字表()['代名詞']
    if re.search('\\bI\\b', 題) and '"' not in 題 and (not re.search('(?i)\\byou(?:r|rs)?\\b', 題)):
        換 = {'I': 'you', 'my': 'your', 'My': 'Your', 'me': 'you', 'mine': 'yours', 'myself': 'yourself'}
        題 = re.sub('\\bI am\\b', 'you are', re.sub('\\bI was\\b', 'you were', re.sub('\\bam I\\b', 'are you', 題)))
        題 = re.sub('\\b(?:I|my|My|me|mine|myself)\\b', lambda m: 換[m[0]], 題)
        return re.sub('(^|[.?!] )you\\b', '\\1You', 題)
    if re.search('\\bwe\\b', 題, re.I) and '"' not in 題 and (not re.search('\\b(?:they|them|their|he|she|his|her|him|you|your|my|me)\\b', 題, re.I)) and (not _有別的人(題)):
        換 = {'we': 'they', 'our': 'their', 'us': 'them', 'ours': 'theirs'}
        首 = re.search('\\b[Ww]e\\b', 題)
        代 = lambda t: re.sub('\\b(?:we|our|us|ours)\\b', lambda m: 換[m[0].lower()].capitalize() if m[0][0].isupper() else 換[m[0].lower()], t, flags=re.I)
        群 = 字表()['沒有名字的叫']['他們']
        return 代(題[:首.start()]) + (群 if 首[0][0] == 'W' else 群[0].lower() + 群[1:]) + 代(題[首.end():])
    頭 = re.match('[A-Za-z]+', 題)
    性 = 表.get(頭[0].lower(), {}).get('性別') if 頭 else None
    們 = bool(頭) and 頭[0] == 'They'
    if not (性 or 們) or (們 and re.search('(?i)\\b(?:he|she|his|her|him|we|us|our)\\b', 題)) or (not 們 and any((d.get('性別', 性) != 性 for w in re.findall('[a-z]+', 題.lower()) if (d := 表.get(w)) and '人' in d.get('類', ())))):
        return 題
    if _有別的人(題):
        return 題
    return 字表()['沒有名字的叫']['他們' if 們 else 性] + 題[頭.end():]

def _有別的人(題: str) -> bool:
    import 基本
    for 句 in 題文正規.切句(題):
        for d in 語.取欄(基本.讀(句), '詞'):
            if d['型別'] in ('人', '一群人') and (not (d['位'] and re.search('\\bfor (?:the|their|our|a|an) (?:[a-z]+ )?$', 句[:int(d['位'])]))):
                return True
    return False
