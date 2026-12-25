# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
from 常識 import 中文數
from 基本.中文 import 詞庫
_表們 = json.loads(Path(__file__).with_name('選類.json').read_text(encoding='utf-8'))['列']
_斷句 = re.compile('[，。；？！]')

@lru_cache(None)
def _字們(路: str) -> frozenset:
    from 基本.中文 import 斷
    格 = 斷.表
    for k in 路.split('.'):
        格 = 格[k]
    return frozenset(格.split() if isinstance(格, str) else 格)

def _合(件: dict, 塊) -> bool:
    型 = lambda: (詞庫.查(塊.字)['型別'] or [''])[0]
    return ('字' not in 件 or any((塊.字 in _字們(p) for p in 件['字']))) and ('字不在' not in 件 or not any((塊.字 in _字們(p) for p in 件['字不在']))) and ('是' not in 件 or 塊.是(*件['是'])) and ('不是' not in 件 or not 塊.是(*件['不是'])) and ('只是' not in 件 or 塊.類 == set(件['只是'])) and (not 件.get('有型') or bool(詞庫.查(塊.字)['型別'])) and ('值' not in 件 or 中文數.值(塊.字) == 件['值']) and ('尾字' not in 件 or 塊.字.endswith(tuple(_字們(件['尾字'])))) and ('型' not in 件 or 型() in 件['型']) and ('任一' not in 件 or any((_合(x, 塊) for x in 件['任一'])))

def _旁邊(件: dict, 出: list, n: int, 句: str) -> bool:
    t, 前, 後 = (出[n], 出[n - 1] if n else None, 出[n + 1] if n + 1 < len(出) else None)
    貼 = lambda a, b: a is not None and b is not None and (a.位 + len(a.字) == b.位)
    斷開 = lambda a, b: a is None or b is None or bool(_斷句.search(句[a.位:b.位]))
    邊 = lambda 許, 別, 開: 開 or (許 is not True and 別.是(*許))
    return (not 件.get('緊') or 貼(前, t)) and ('句頭' not in 件 or 邊(件['句頭'], 前, 斷開(前, t))) and ('句尾' not in 件 or 邊(件['句尾'], 後, 斷開(t, 後))) and (not (貼(前, t) and any((_合(x, 前) for x in 件.get('前緊接不是', ()))))) and (not (貼(t, 後) and any((_合(x, 後) for x in 件.get('後緊接不是', ()))))) and (not (前 is not None and any((_合(x, 前) for x in 件.get('前不是', ()))))) and (not (後 is not None and any((_合(x, 後) for x in 件.get('後不是', ()))))) and (not any((_合(x, y) and (not 斷開(y, t)) for x in 件.get('這小句前面沒有', ()) for y in 出[:n])))

def _對上(看: list, 出: list, n: int, 句: str):
    到 = []
    for 件 in 看:
        while '跳過' in 件 and n < len(出) and (出[n].字 in _字們(件['跳過'])):
            n += 1
        if n >= len(出) or not _合(件, 出[n]) or (not _旁邊(件, 出, n, 句)):
            return None
        到.append(n)
        n += 1
    return 到

def 照(名: str):
    列們 = [r for r in _表們 if r['名'] == 名]
    assert 列們, 名

    def 做(出, 句):
        for r in 列們:
            for n in range(len(出)):
                if (到 := _對上(r['看'], 出, n, 句)) is not None:
                    for k, 件 in zip(到, r['看']):
                        if '變' in 件:
                            出[k].類 = frozenset(件['變'])
    做.__name__, 做.__doc__ = ('_' + 名, 列們[0]['例'])
    return 做
