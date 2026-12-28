# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path

@lru_cache(1)
def _表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(段: str, 說法: str) -> bool:
    return all((any((w in 段 for w in 一個.split('|'))) for 一個 in 說法.split()))

def _哪一格(段: str, 角色: dict) -> str:
    return next((名 for 名, 說法們 in 角色.items() if any((_有(段, x) for x in 說法們))), '')

def _認(題: str, 情形: dict):
    單 = '|'.join(sorted(情形['單位'].split(), key=len, reverse=True))
    段們 = [x for x in re.split('[，。；！？]', 題) if x.strip()]
    *身, 問 = 段們
    m = re.search(f'(?:幾|多少) ?({單})', 問)
    數 = [(x, n) for x in 身 for n in re.finditer(f'(\\d+) ?({單})', x)]
    if not m or not 2 <= len(數) <= 4 or {n[2] for _, n in 數} != {m[1]}:
        return None
    格, 用過 = ({}, len(數))
    for 段, n in 數:
        名, 幾個 = (_哪一格(段, 情形['角色']), 1)
        各 = re.search(f"(\\d+) ?[^\\d\\s](?:[^\\d]*?)(?:{_表()['各'].replace(' ', '|')})[^\\d]*{re.escape(n[0])}", 段)
        if 各 and 情形.get('好幾個'):
            名, 幾個, 用過 = (情形['好幾個'], int(各[1]), 用過 + 1)
        if not 名 or (名 in 格 and 名 != 情形.get('好幾個')) or 幾個 > 4:
            return None
        格[名] = 格.get(名, []) + [n[1]] * 幾個
    問格 = _哪一格(問, 情形['角色'])
    這邊, 那邊 = 情形['加起來'] if 問格 in 情形['加起來'][1] else 情形['加起來'][::-1]
    要有 = {*這邊, *那邊} - {問格} - {情形.get('可以沒有', '')}
    另一塊 = 問格 == 情形.get('好幾個') and _有(問, _表()['另一塊'])
    if not 問格 or (問格 in 格 and (not 另一塊)) or (not 要有 <= {*格}) or (用過 != len(re.findall('\\d+', re.sub(情形.get('不管', '$^'), '', 題)))):
        return None
    加, 減 = ([v for k in 邊 if k != 問格 for v in 格.get(k, [])] for 邊 in (這邊, 那邊))
    減 += 格.get(問格, []) if 另一塊 else []
    return (加, 減) if 加 and sum(map(int, 加)) >= sum(map(int, 減)) else None

def 照中文(題: str) -> str:
    表 = _表()
    出 = {x for 情形 in 表.values() if isinstance(情形, dict) and re.search(情形['叫起'], 題) and (not any((w in 題 for w in 情形.get('不算', 表['不算']).split()))) and (y := _認(題, 情形)) for x in [(tuple(y[0]), tuple(y[1]))]}
    if len(出) != 1:
        return 題
    (加, 減), (有, 買, 用, 問) = (出.pop(), 表['說'])
    return '，'.join([有.format(加[0]), *(買.format(v) for v in 加[1:]), *(用.format(v) for v in 減), 問])
