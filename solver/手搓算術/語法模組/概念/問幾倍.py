# -*- coding: utf-8 -*-
import re
import 拔問
import 數詞

def 先換(題: str, 問一題) -> str:
    import 接基本行
    import 題文正規
    from 讀者寫行 import 數們
    if 接基本行.中文題(題):
        return ''
    *身, 問 = 題文正規.切句(題) or ['']
    m = re.fullmatch(f"(?P<頭>What (?:is|was) |(?i:{拔問.命令式()}) )(?P<倍>{'|'.join(數詞.倍數詞)}|(?:[a-z]+|\\d+) times)(?: of)? (?P<那>(?:the|his|her|its|their) [^?.\\d]+)[.?]", 問)
    倍 = m and (數詞.倍數詞.get(m['倍']) or next((d.值 for d in 數們(m['倍'])), None))
    if not 身 or not 倍:
        return ''
    頭 = m['頭'] if m['頭'].startswith('What ') else 'What is '
    果 = 問一題(' '.join([*身, f"{頭}{m['那']}?"]))
    return f"What is {果['答']} times {倍}?" if 果['判'] == '答' else ''
