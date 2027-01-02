# -*- coding: utf-8 -*-
import re
import 拆兩句
import 接基本行
import 螺旋語 as 語
from 基本.共用 import 表
_說時段的點 = re.compile("(?i)\\b(?:at|from|until|till|before|after|by) (?P<時>\\d{1,2})(?P<分>:\\d\\d)?(?: o'clock)? (?:in the|at) (?P<段>[a-z]+)\\b")
_光寫幾點 = re.compile('(?i)\\bat (?P<時>\\d{1,2})(?=[.,]| and [a-z]+ at |$)')

def 拆(句: str) -> list:
    午 = 表()['時段是上午還是下午']
    換 = []
    if not _說時段的點.search(句):
        return []
    東西們 = {int(d['位']) for d in 語.取欄(接基本行.基本行(句), '詞') if d['位'] and d['型別'] != '人'}
    for m in _說時段的點.finditer(句):
        段 = m['段'].lower()
        if 段 in 午 and 1 <= int(m['時']) <= 11 and (not (段 == 'night' and int(m['時']) < 6)) and (m.end() + 1 not in 東西們):
            換.append((m.end('分') if m['分'] else m.end('時'), m.end(), f"{('' if m['分'] else ':00')} {午[段]}"))
    if not 換:
        return []
    換 += [(m.end('時'), m.end('時'), ':00') for m in _光寫幾點.finditer(句) if 1 <= int(m['時']) <= 12]
    塊, 到 = ([], 0)
    for 起, 止, 字 in sorted(換):
        塊 += [(到, 起), 字]
        到 = 止
    return 拆兩句.寫(句, [*塊, (到, len(句))] if 句[到:].strip(' .') else 塊)
