# -*- coding: utf-8 -*-
import re
import 載入

def 先換(題: str, 問一題) -> str:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題):
        return ''
    *身, 問 = 題文正規.切句(題) or ['']
    倍 = 載入.表('概念/問幾倍.json')['幾倍']
    m = re.fullmatch(f"(?P<頭>What (?:is|was) )(?P<倍>{'|'.join(sorted(倍, key=len, reverse=True))}) (?P<那>(?:the|his|her|its|their) [^?\\d]+)\\?", 問)
    if not 身 or not m:
        return ''
    果 = 問一題(' '.join([*身, f"{m['頭']}{m['那']}?"]))
    return f"What is {果['答']} times {倍[m['倍']]}?" if 果['判'] == '答' else ''
