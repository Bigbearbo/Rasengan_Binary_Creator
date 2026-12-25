# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
import 題文正規
from 讀者寫行 import 字表

def 照題(題: str) -> str:
    表 = 字表()['代名詞']
    頭 = re.match('[A-Za-z]+', 題)
    性 = 表.get(頭[0].lower(), {}).get('性別') if 頭 else None
    if not 性 or any((d.get('性別', 性) != 性 for w in re.findall('[a-z]+', 題.lower()) if (d := 表.get(w)) and '人' in d.get('類', ()))):
        return 題
    import 基本
    for 句 in 題文正規.切句(題):
        if any((d['型別'] in ('人', '一群人') for d in 語.取欄(基本.讀(句), '詞'))):
            return 題
    return 字表()['沒有名字的叫'][性] + 題[頭.end():]
