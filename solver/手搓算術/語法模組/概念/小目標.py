# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語
from . import 傳行
最多幾層, 最多幾次 = (3, 12)
_正在問: list = []
_問過: list = []

def 新的一題() -> None:
    _問過.clear()

def 正在問() -> bool:
    return bool(_正在問)

def 補(缺, 問, 再算) -> dict | None:
    if 缺.問 in _正在問 or len(_正在問) >= 最多幾層 or len(_問過) >= 最多幾次:
        return None
    _正在問.append(缺.問)
    _問過.append(缺.問)
    try:
        with 傳行.這一題():
            小 = {'判': '答', '答': 缺.已知} if 缺.已知 else 問(缺.問)
        if 小['判'] != '答':
            return None
        句 = 缺.說.format(小['答'])
        with 傳行.這一題():
            果 = 再算(句)
    except 傳行.超時:
        return None
    finally:
        _正在問.pop()
    return {**果, '選': [*小.get('選', []), 語.行('選', '小目標', 句, f'先問 {缺.問}', '讀者指揮'), *果.get('選', [])]} if 果['判'] == '答' else None
