# -*- coding: utf-8 -*-
from __future__ import annotations

def 支們() -> list:
    return []

def _補來源(行: list, 名: str) -> list:
    有 = {x.split()[1] for x in 行 if x.startswith('(源 ')}
    出 = []
    for x in 行:
        出.append(x)
        if x.startswith('(') and (not x.startswith('(源 ')) and ((號 := x[1:].split()[1]) not in 有):
            出.append(f"(源 {號} {名} 句{號[1:].split('.')[0]} 問 _)")
    return 出

def 讀(問的基本行: list, 行們: list) -> tuple:
    說們 = [(m.__name__, 行) for m in 支們() if (行 := m.讀(list(問的基本行), list(行們)))]
    事實 = [tuple((x for x in 行 if not x.startswith('(源 '))) for _, 行 in 說們]
    if len(set(事實)) != 1:
        return ([], '', [f"{名}：{' '.join(x)}" for (名, _), x in zip(說們, 事實)])
    return (_補來源(說們[0][1], 說們[0][0]), '、'.join((名 for 名, _ in 說們)), [])
