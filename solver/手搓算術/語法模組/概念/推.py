# -*- coding: utf-8 -*-
from __future__ import annotations
from collections import namedtuple
import 螺旋語 as 語
_提 = namedtuple('_提', '號 類 字 位 多 稱', defaults=('',))

def 提到們(基本們: list) -> list:
    from .傳行 import 登記
    大類, 號們, 出 = (登記()['型別對大類'], {}, [])
    for k, 行們 in enumerate(基本們, 1):
        修 = {}
        for d in 語.取欄(行們, '修'):
            修.setdefault(d['號'], []).append(d['修'].lower())
        們 = []
        for d in 語.取欄(行們, '詞'):
            字 = ' '.join([*修.get(d['號'], []), d['原形']])
            們.append(_提(號們.setdefault(字.lower(), f"{d['號']}@{k}"), 大類.get(d['型別'], '未定'), 字, d['位'], d['單複'] == '多'))
        出.insert(0, (k, 們))
    return 出

def 補(空行: str, k: int, 桌) -> list:
    import 補空格
    d = 語.拆(空行)[1]
    if not 語.版本表()['缺'].get(d['缺']):
        return []
    們 = 提到們(桌.基本[:k or None])
    提過 = {x.號: x for _, xs in reversed(們) for x in xs}
    候 = 補空格.找東西([], 們) if d['缺'] == '東西' else 補空格.找人(們, 缺=d['缺'])
    return 補空格.分類別(d, 候, 提過)
