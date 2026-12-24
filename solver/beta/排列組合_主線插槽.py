# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '排列組合_主線插槽.jsonl'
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
    數值式 = None
    角色詞們: List[str] = []
    雙倍詞: set = set()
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
            elif g == '數值式':
                數值式 = re.compile(d['正則'])
            elif g == '角色計數詞':
                角色詞們 = [w.lower() for w in d['詞形']]
            elif g == '雙倍詞':
                雙倍詞 = {w.lower() for w in d['詞形']}
            elif g == '敘述式':
                敘述式們.append((d['型'], re.compile(d['正則'])))
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
    _快取規則 = {'模糊式': 模糊式, '數值式': 數值式, '角色詞們': 角色詞們, '雙倍詞': 雙倍詞, '敘述式們': 敘述式們, '問殼們': 問殼們}
    return _快取規則

def _轉正整數(s: Optional[str]) -> Optional[int]:
    if not s:
        return None
    try:
        v = int(s.replace(',', '').strip())
        return v if v > 0 else None
    except Exception:
        return None

def _取狀態(讀者: Any) -> Dict[str, Any]:
    狀態 = getattr(讀者, '排列組合', None)
    if 狀態 is None:
        狀態 = {'選配格們': [], '主數格': None, '主數值': None, '互配倍': None, '已讀句': set(), '已收格': set()}
        讀者.排列組合 = 狀態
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

def _建下降乘積鏈(簿: Any, t: int, 號: str, 起始格: str, 步數: int) -> str:
    if 步數 <= 1:
        return 起始格
    常1 = _常數格(簿, Fraction(1))
    當因 = 起始格
    當積 = 起始格
    for _ in range(步數 - 1):
        下因 = _補量(簿)
        _加差(簿, t, 號, 當因, 下因, 常1)
        下積 = _補量(簿)
        _加倍(簿, t, 號, 下積, 當積, 下因)
        當因 = 下因
        當積 = 下積
    return 當積

def 排列組合句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '排列組合句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '排列組合句：含模糊量詞'
    狀態 = _取狀態(讀者)
    if i >= 0 and i in 狀態['已讀句']:
        return None
    簿 = 讀者.簿
    for 型, 式 in 規['敘述式們']:
        m = 式.search(s)
        if not m:
            continue
        if 型 == '多類選配':
            格們 = []
            for 組 in range(1, (m.lastindex or 0) + 1):
                文 = m.group(組)
                if not 文:
                    continue
                v = _轉正整數(文)
                if v is None:
                    return '排列組合句：選配數無效'
                格們.append(_登數格(簿, 狀態, i, m.start(組), 文, Fraction(v), '計數選配'))
            if len(格們) >= 2:
                狀態['選配格們'].extend(格們)
                if i >= 0:
                    狀態['已讀句'].add(i)
                return None
        if 型 == '互握互賽事件':
            次詞 = (m.group(1) or '').strip().lower()
            狀態['互配倍'] = 2 if 次詞 in 規['雙倍詞'] else 1
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
        if 型 in ('兩兩配對句', '物件數'):
            v = _轉正整數(m.group(1))
            if v is None:
                return '排列組合句：主數無效'
            狀態['主數格'] = _登數格(簿, 狀態, i, m.start(1), m.group(1), Fraction(v), '計數總數')
            狀態['主數值'] = v
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
    return '排列組合句：非排列組合句型'

def _數角色數(q: str, 角色詞們: List[str]) -> int:
    低 = q.lower()
    計 = 0
    for 詞 in sorted(角色詞們, key=len, reverse=True):
        if re.search(f'\\b{re.escape(詞)}\\b', 低):
            計 += 1
            低 = re.sub(f'\\b{re.escape(詞)}\\b', ' ', 低)
    return 計

def 排列組合問(讀者: Any, q: str) -> Optional[str]:
    規 = _載入規則()
    if 規['模糊式'] and 規['模糊式'].search(q):
        return '排列組合問：含模糊量詞'
    命中問 = any((式.search(q) for _型, 式 in 規['問殼們']))
    if not 命中問:
        return '排列組合問：非排列組合問型'
    狀態 = _取狀態(讀者)
    句們 = getattr(讀者, '句們', []) or []
    for idx, 句 in enumerate(句們[:-1]):
        if idx not in 狀態['已讀句']:
            排列組合句(讀者, idx, 句)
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
        if 型 == '問乘法選配':
            if len(狀態['選配格們']) < 2:
                return '排列組合問：缺少選配類別'
            當積 = 狀態['選配格們'][0]
            for 格 in 狀態['選配格們'][1:]:
                下積 = _補量(簿)
                _加倍(簿, t, 號, 下積, 當積, 格)
                當積 = 下積
            簿.問 = 當積
            return None
        if 型 == '問握手對賽':
            if 狀態['主數格'] is None or 狀態['互配倍'] is None:
                return '排列組合問：缺少人數或互配條件'
            積 = _建下降乘積鏈(簿, t, 號, 狀態['主數格'], 2)
            if 狀態['互配倍'] == 2:
                簿.問 = 積
            else:
                常2 = _常數格(簿, Fraction(2))
                答 = _補量(簿)
                _加倍(簿, t, 號, 積, 答, 常2)
                簿.問 = 答
            return None
        if 型 == '問選組合作':
            if 狀態['主數格'] is None:
                return '排列組合問：缺少總數'
            k = _轉正整數(m.group(1))
            if k is None:
                return '排列組合問：選取數無效'
            if k > 20:
                return '排列組合問：展開步數過大'
            分子 = _建下降乘積鏈(簿, t, 號, 狀態['主數格'], k)
            k格 = _常數格(簿, Fraction(k))
            分母 = _建下降乘積鏈(簿, t, 號, k格, k)
            答 = _補量(簿)
            _加倍(簿, t, 號, 分子, 答, 分母)
            簿.問 = 答
            return None
        if 型 == '問選角色排列':
            if 狀態['主數格'] is None:
                return '排列組合問：缺少總數'
            k = _數角色數(q, 規['角色詞們'])
            if k < 2:
                return '排列組合問：角色數不足'
            簿.問 = _建下降乘積鏈(簿, t, 號, 狀態['主數格'], k)
            return None
        if 型 == '問選K排列':
            if 狀態['主數格'] is None:
                return '排列組合問：缺少總數'
            k = _轉正整數(m.group(1))
            if k is None or k > 20:
                return '排列組合問：排列數無效'
            簿.問 = _建下降乘積鏈(簿, t, 號, 狀態['主數格'], k)
            return None
        if 型 == '問全排列':
            if 狀態['主數格'] is None or 狀態['主數值'] is None:
                return '排列組合問：缺少總數'
            n = 狀態['主數值']
            if n > 20:
                return '排列組合問：展開步數過大'
            簿.問 = _建下降乘積鏈(簿, t, 號, 狀態['主數格'], n)
            return None
    return '排列組合問：非排列組合問型'
