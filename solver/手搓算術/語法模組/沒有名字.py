# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
import 題文正規
from 讀者寫行 import 字表

def 照題(題: str) -> str:
    表 = 字表()['代名詞']
    if re.search('\\bI\\b', 題) and '"' not in 題 and (not re.search('(?i)\\byou(?:r|rs)?\\b', 題)):
        換 = {'I': 'you', 'my': 'your', 'My': 'Your', 'me': 'you', 'mine': 'yours', 'myself': 'yourself'}
        題 = re.sub('\\bI am\\b', 'you are', re.sub('\\bI was\\b', 'you were', re.sub('\\bam I\\b', 'are you', 題)))
        題 = re.sub('\\b(?:I|my|My|me|mine|myself)\\b', lambda m: 換[m[0]], 題)
        return re.sub('(^|[.?!] )you\\b', '\\1You', 題)
    頭 = re.match('[A-Za-z]+', 題)
    性 = 表.get(頭[0].lower(), {}).get('性別') if 頭 else None
    們 = bool(頭) and 頭[0] == 'They'
    if not (性 or 們) or (們 and re.search('(?i)\\b(?:he|she|his|her|him|we|us|our)\\b', 題)) or (not 們 and any((d.get('性別', 性) != 性 for w in re.findall('[a-z]+', 題.lower()) if (d := 表.get(w)) and '人' in d.get('類', ())))):
        return 題
    import 基本
    for 句 in 題文正規.切句(題):
        if any((d['型別'] in ('人', '一群人') for d in 語.取欄(基本.讀(句), '詞'))):
            return 題
    return 字表()['沒有名字的叫']['他們' if 們 else 性] + 題[頭.end():]
