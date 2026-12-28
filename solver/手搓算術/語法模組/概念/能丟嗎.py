# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語

def _動詞類(原: str) -> str:
    import 數詞
    import 移轉字
    from . import 動作
    from 基本.查 import 動作類, 變哪邊
    if 原 in 移轉字.字['還']:
        return '還回去'
    if 原 in 數詞.倍數詞:
        return '倍數'
    if 移轉字.得失(原) or 原 in 移轉字.字['看介詞']:
        return '變多變少'
    if 動作.看(原).自己 or any((原 in 移轉字.地方字(k) for k in ('拿出去', '放進來'))):
        return '進出'
    if 變哪邊(原):
        return '變大變小'
    return {'不明': '不知道'}.get(動作類(原), '')

def 說道的(句: str) -> bool:
    return bool(re.search('\\badd(?:s|ed|ing)?\\s+that\\b', 句.lower()))

def 哪幾個(句: str, 底: list) -> list:
    import re
    import 移轉字
    from 基本.查 import 字的用處
    講多少 = {'其餘', '每一個', '比多少', '又一份', '全部', '一半'}
    角們 = 語.取欄(底, '角')
    _補充說道 = lambda d: d['原形'] == 'add' and (not any((r['號'] == d['號'] and r['角色'] in ('受', '量', '到', '處') for r in 角們))) and 說道的(句)
    出 = [(d['原形'], 類) for d in 語.取欄(底, '動') if d['情形'] not in ('沒做', '還沒') and d['原形'] not in ('be', 'have', 'do') and (not _補充說道(d)) and (類 := _動詞類(d['原形']))]
    for w in re.findall('[a-z]+', 句.lower()):
        if w in 移轉字.字['一筆'] and (not any((w == a for a, _ in 出))):
            出.append((w, '一筆錢或一批東西'))
        elif 講多少 & 字的用處(w):
            出.append((w, '講多少'))
    return 出
