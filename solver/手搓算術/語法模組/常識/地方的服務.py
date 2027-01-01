# -*- coding: utf-8 -*-
from __future__ import annotations

def _那一列(地方: str) -> tuple:
    import 載入
    字 = 地方.lower().split()
    對上 = lambda 列: [叫 for 叫 in (*列['叫'], *列.get('那裡的錢叫', ())) if 字[-len(叫.split()):] == 叫.split()]
    列們 = [(名, 列) for 名, 列 in 載入.表('常識/地方的服務.json')['地方'].items() if 對上(列)]
    return max(列們, key=lambda x: max((len(叫.split()) for 叫 in 對上(x[1]))), default=('', {}))

def 服務(地方: str, 東西: str='') -> dict:
    import 文法部件
    名, 列 = _那一列(地方)
    if not 列 or any((地方.lower().endswith(x) for x in 列.get('不是', ()))):
        return {}
    if 東西 and (字 := 東西.lower().split()[-1]) not in 列.get('也收', ()):
        型 = {*文法部件.型別(字)}
        if not 型 & {*列['收']} and (not ('東西' in 列['收'] and '車' not in 型 and (not (型 and 型 <= {'人', '地方', '時間'})))):
            return {}
    return {'名': 名, **{k: 列[k] for k in ('可以負', '在身上', '限領')}}
