# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '等差數列_主線插槽.jsonl'
_快取規則: Optional[Dict[str, Any]] = None

def _找檔案(檔名: str) -> Optional[Path]:
    目前 = Path(__file__).resolve().parent
    候選 = [目前 / 檔名, 目前 / '英文階梯' / '概念表_分' / 檔名]
    for 上 in 目前.parents:
        候選.append(上 / '英文階梯' / '概念表_分' / 檔名)
    for p in 候選:
        if p.is_file():
            return p
    return None

def _載入規則() -> Dict[str, Any]:
    global _快取規則
    if _快取規則 is not None:
        return _快取規則
    徑 = _找檔案(_規則檔名)
    if 徑 is None:
        raise FileNotFoundError(f'找不到 {_規則檔名}')
    模糊式 = None
    序數詞表: Dict[str, str] = {}
    方向詞表: Dict[str, str] = {}
    敘述式們: List[Tuple[str, re.Pattern]] = []
    問殼們: List[Tuple[str, re.Pattern]] = []
    with 徑.open('r', encoding='utf-8') as f:
        for 行 in f:
            行 = 行.strip()
            if not 行:
                continue
            d = json.loads(行)
            g = d.get('組別')
            if g == '模糊量詞':
                模糊式 = re.compile(d['正則'])
            elif g == '序數詞表':
                序數詞表 = dict(d['對照'])
            elif g == '方向詞表':
                方向詞表 = dict(d['對照'])
            elif g == '敘述式':
                敘述式們.append((d['型'], re.compile(d['正則'])))
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
    _快取規則 = {'模糊式': 模糊式, '序數詞表': 序數詞表, '方向詞表': 方向詞表, '敘述式們': 敘述式們, '問殼們': 問殼們}
    return _快取規則

def _轉正數(s: Optional[str]) -> Optional[Fraction]:
    if not s:
        return None
    try:
        v = Fraction(s.replace(',', '').strip())
        return v if v > 0 else None
    except Exception:
        return None

def _轉非負數(s: Optional[str]) -> Optional[Fraction]:
    if not s:
        return None
    try:
        v = Fraction(s.replace(',', '').strip())
        return v if v >= 0 else None
    except Exception:
        return None

def _取狀態(讀者: Any) -> Dict[str, Any]:
    狀態 = getattr(讀者, '等差數列', None)
    if 狀態 is None:
        狀態 = {'首格': None, '差格': None, '項格': None, '末格': None, '方向': '增', '已讀句': set(), '已收格': set()}
        讀者.等差數列 = 狀態
    return 狀態

def _找已登格(簿: Any, i: Optional[int], 標值: Fraction, 已收: set, 角色: str) -> Optional[str]:
    if i is None or i < 0:
        return None
    for (句序, _位), c in 簿.數格.items():
        if 句序 != i:
            continue
        格 = c.get('格')
        if not 格 or 格 in 已收:
            continue
        if 簿.量名.get(格) == 標值 or c.get('值') == 標值:
            if 簿.量名.get(格) is None:
                簿.量名[格] = 標值
            c['角色'] = 角色
            已收.add(格)
            return 格
    return None

def _登數格(簿: Any, 狀態: Dict[str, Any], i: Optional[int], 位: int, 文: str, 值: Fraction, 角色: str) -> str:
    已 = _找已登格(簿, i, 值, 狀態['已收格'], 角色)
    if 已 is not None:
        return 已
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    if i is not None and i >= 0:
        該位已有 = any((k[0] == i and abs(k[1] - 位) <= 2 for k in 簿.數格))
        if not 該位已有:
            簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}
    狀態['已收格'].add(名)
    return 名

def _登序數標記(簿: Any, i: int, s: str, 狀態: Dict[str, Any]) -> None:
    if i < 0:
        return
    for m in re.finditer('(?<!\\d)1(?!\\d)', s):
        位 = m.start()
        if any((k[0] == i and abs(k[1] - 位) <= 1 for k in 簿.數格)):
            continue
        名 = 簿.新量名('q')
        簿.量名[名] = Fraction(1)
        簿.數格[i, 位] = {'格': 名, '值': Fraction(1), '文': m.group(0), '主': '', '物': '數', '角色': '等差序號'}
        狀態['已收格'].add(名)

def _常數格(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _補量(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _數號(簿: Any) -> str:
    號 = 簿.物號('數')
    簿.物註[號] = '可分'
    return 號

def _加倍(簿: Any, t: int, 號: str, 左: str, 右: str, 倍格: str) -> None:
    簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', t, 左, 右, 號, '倍', 倍格))

def _加差(簿: Any, t: int, 號: str, 大: str, 小: str, 差格: str) -> None:
    簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', t, 大, 小, 號, '差', 差格))

def _加總(簿: Any, t: int, 總格: str, 項們: List[str]) -> None:
    簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', t, 總格, 項們))

def _判方向(句: str, 方向詞: Optional[str], 方向詞表: Dict[str, str]) -> str:
    if 方向詞 and 方向詞.strip().lower() in 方向詞表:
        return 方向詞表[方向詞.strip().lower()]
    小 = 句.lower()
    for 詞, 向 in 方向詞表.items():
        if re.search(f'\\b{re.escape(詞)}\\b', 小):
            return 向
    return '增'

def 等差數列句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '等差數列句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '等差數列句：含模糊量詞'
    狀態 = _取狀態(讀者)
    if i >= 0 and i in 狀態['已讀句']:
        return None
    簿 = 讀者.簿
    for 型, 式 in 規['敘述式們']:
        m = 式.search(s)
        if not m:
            continue
        if 型 == '明確首末項數':
            a1 = _轉非負數(m.group(1))
            an = _轉非負數(m.group(2))
            n = _轉正數(m.group(3))
            if None in (a1, an, n):
                return '等差數列句：首末項數無效'
            狀態['首格'] = _登數格(簿, 狀態, i, m.start(1), m.group(1), a1, '等差首項')
            狀態['末格'] = _登數格(簿, 狀態, i, m.start(2), m.group(2), an, '等差末項')
            狀態['項格'] = _登數格(簿, 狀態, i, m.start(3), m.group(3), n, '等差項數')
            狀態['方向'] = '減' if an < a1 else '增'
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
        if 型 == '明確首公差末':
            a1 = _轉非負數(m.group(1))
            d = _轉正數(m.group(2))
            an = _轉非負數(m.group(3))
            if None in (a1, d, an):
                return '等差數列句：首公差末無效'
            狀態['首格'] = _登數格(簿, 狀態, i, m.start(1), m.group(1), a1, '等差首項')
            狀態['差格'] = _登數格(簿, 狀態, i, m.start(2), m.group(2), d, '等差公差')
            狀態['末格'] = _登數格(簿, 狀態, i, m.start(3), m.group(3), an, '等差末項')
            狀態['方向'] = '減' if an < a1 else '增'
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
        if 型 == '明確首項公差':
            a1 = _轉非負數(m.group(1))
            d = _轉正數(m.group(2))
            if None in (a1, d):
                return '等差數列句：首項公差無效'
            狀態['首格'] = _登數格(簿, 狀態, i, m.start(1), m.group(1), a1, '等差首項')
            狀態['差格'] = _登數格(簿, 狀態, i, m.start(2), m.group(2), d, '等差公差')
            狀態['方向'] = _判方向(s, None, 規['方向詞表'])
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
        if 型 == '情境首項':
            組號 = 1 if m.group(1) else 2
            a1 = _轉非負數(m.group(組號))
            if a1 is None:
                return '等差數列句：情境首項無效'
            狀態['首格'] = _登數格(簿, 狀態, i, m.start(組號), m.group(組號), a1, '等差首項')
            _登序數標記(簿, i, s, 狀態)
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
        if 型 == '情境公差':
            d = _轉正數(m.group(1))
            if d is None:
                return '等差數列句：情境公差無效'
            狀態['差格'] = _登數格(簿, 狀態, i, m.start(1), m.group(1), d, '等差公差')
            狀態['方向'] = _判方向(s, m.group(2), 規['方向詞表'])
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
        if 型 == '補末項':
            if 狀態['首格'] is None:
                return '等差數列句：補末項缺少首項'
            an = _轉非負數(m.group(1))
            if an is None:
                return '等差數列句：補末項數值無效'
            狀態['末格'] = _登數格(簿, 狀態, i, m.start(1), m.group(1), an, '等差末項')
            a1值 = 簿.量名.get(狀態['首格'])
            if a1值 is not None and an < a1值:
                狀態['方向'] = '減'
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
    return '等差數列句：非等差數列句型'

def _建第N項鏈(簿: Any, t: int, 號: str, 首格: str, 差格: str, 項格: str, 末格: str, 方向: str) -> None:
    常1 = _常數格(簿, Fraction(1))
    步 = _補量(簿)
    總變 = _補量(簿)
    _加差(簿, t, 號, 項格, 步, 常1)
    _加倍(簿, t, 號, 總變, 步, 差格)
    if 方向 == '減':
        _加總(簿, t, 首格, [末格, 總變])
    else:
        _加總(簿, t, 末格, [首格, 總變])

def _建總和鏈(簿: Any, t: int, 號: str, 首格: str, 末格: str, 項格: str) -> str:
    常2 = _常數格(簿, Fraction(2))
    首末和 = _補量(簿)
    倍和 = _補量(簿)
    總和 = _補量(簿)
    _加總(簿, t, 首末和, [首格, 末格])
    _加倍(簿, t, 號, 倍和, 首末和, 項格)
    _加倍(簿, t, 號, 倍和, 總和, 常2)
    return 總和

def 等差數列問(讀者: Any, q: str) -> Optional[str]:
    規 = _載入規則()
    if 規['模糊式'] and 規['模糊式'].search(q):
        return '等差數列問：含模糊量詞'
    命中問 = any((式.search(q) for _型, 式 in 規['問殼們']))
    if not 命中問:
        return '等差數列問：非等差數列問型'
    狀態 = _取狀態(讀者)
    句們 = getattr(讀者, '句們', []) or []
    for idx, 句 in enumerate(句們[:-1]):
        if idx not in 狀態['已讀句']:
            等差數列句(讀者, idx, 句)
    if 狀態['首格'] is None:
        return '等差數列問：缺少首項'
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        未接.difference_update(狀態['已收格'])
        if len(句們) >= 2 and len(狀態['已讀句']) == len(句們) - 1:
            未接.clear()
    簿 = 讀者.簿
    t = 讀者.t
    號 = _數號(簿)
    for 型, 式 in 規['問殼們']:
        m = 式.search(q)
        if not m:
            continue
        if 型 == '問第N項':
            if 狀態['差格'] is None:
                return '等差數列問：缺少公差'
            n文 = m.group(1) or m.group(2) or m.group(3)
            n = _轉正數(n文)
            if n is None:
                return '等差數列問：項數無效'
            項格 = _常數格(簿, n)
            末格 = _補量(簿)
            _建第N項鏈(簿, t, 號, 狀態['首格'], 狀態['差格'], 項格, 末格, 狀態['方向'])
            簿.問 = 末格
            return None
        if 型 == '問前N項和':
            if 狀態['差格'] is None:
                return '等差數列問：缺少公差'
            n文 = m.group(1) or m.group(2) or m.group(3)
            n = _轉正數(n文)
            if n is None:
                return '等差數列問：項數無效'
            項格 = _常數格(簿, n)
            末格 = _補量(簿)
            _建第N項鏈(簿, t, 號, 狀態['首格'], 狀態['差格'], 項格, 末格, 狀態['方向'])
            總和 = _建總和鏈(簿, t, 號, 狀態['首格'], 末格, 項格)
            簿.問 = 總和
            return None
        if 型 == '問全部總和':
            if 狀態['末格'] is None or 狀態['項格'] is None:
                return '等差數列問：缺少末項或項數'
            總和 = _建總和鏈(簿, t, 號, 狀態['首格'], 狀態['末格'], 狀態['項格'])
            簿.問 = 總和
            return None
        if 型 == '問公差':
            if 狀態['末格'] is None or 狀態['項格'] is None:
                return '等差數列問：缺少末項或項數'
            差格 = _補量(簿)
            _建第N項鏈(簿, t, 號, 狀態['首格'], 差格, 狀態['項格'], 狀態['末格'], 狀態['方向'])
            簿.問 = 差格
            return None
        if 型 == '問項數':
            if 狀態['差格'] is None or 狀態['末格'] is None:
                return '等差數列問：缺少公差或末項'
            項格 = _補量(簿)
            _建第N項鏈(簿, t, 號, 狀態['首格'], 狀態['差格'], 項格, 狀態['末格'], 狀態['方向'])
            簿.問 = 項格
            return None
        if 型 == '問反推項數值':
            if 狀態['差格'] is None:
                return '等差數列問：缺少公差'
            目標值 = _轉非負數(m.group(1))
            if 目標值 is None:
                return '等差數列問：目標值無效'
            末格 = _常數格(簿, 目標值)
            項格 = _補量(簿)
            _建第N項鏈(簿, t, 號, 狀態['首格'], 狀態['差格'], 項格, 末格, 狀態['方向'])
            簿.問 = 項格
            return None
    return '等差數列問：非等差數列問型'
