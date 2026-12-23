# -*- coding: utf-8 -*-
from 交模擬算 import 轉成分數

def 比兩路的答(事: dict, 路: dict) -> str:
    a = 事.get('答') if 事.get('判') == '答' else None
    b = 轉成分數(路.get('答')) if 路.get('欄') == '主' and 路.get('答') is not None else None
    if a is not None and b is not None:
        return '同答' if a == b else '答案不同'
    if a is not None:
        return '只事實表答'
    if b is not None:
        return '只路線答'
    return '都拒'

def 兩路同答率(計) -> str:
    雙 = 計.get('同答', 0) + 計.get('答案不同', 0)
    return '無法計算' if 雙 == 0 else f"{計.get('同答', 0)}/{雙}（{100 * 計.get('同答', 0) / 雙:.1f}%）"
