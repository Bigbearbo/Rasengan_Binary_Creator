# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
_快取規則: Optional[Dict[str, Any]] = None

def _找檔案(檔名: str) -> Optional[Path]:
    起點 = Path(__file__).resolve().parent
    for 目錄 in (起點, 起點.parent, Path.cwd()):
        p = 目錄 / 檔名
        if p.is_file():
            return p
    return None

def _載入規則() -> Dict[str, Any]:
    global _快取規則
    if _快取規則 is not None:
        return _快取規則
    p = _找檔案('分數重量容量加減_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '代詞集': set(), '計量單位': {}, '持有句們': [], '事件句們': [], '問殼們': []}
    if p is not None:
        for 行 in p.read_text(encoding='utf-8').splitlines():
            行 = 行.strip()
            if not 行:
                continue
            項 = json.loads(行)
            組 = 項.get('組別')
            if 組 == '模糊量詞':
                規['模糊式'] = re.compile(項['正則'])
            elif 組 == '代詞表':
                規['代詞集'] = set((x.lower() for x in 項.get('詞') or []))
            elif 組 == '計量單位':
                規['計量單位'] = {k.lower(): v for k, v in (項.get('對照') or {}).items()}
            elif 組 == '持有句':
                規['持有句們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '事件句':
                規['事件句們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '問殼':
                規['問殼們'].append((項['型'], re.compile(項['正則'])))
    _快取規則 = 規
    return 規

def _幹(w: str) -> str:
    w = (w or '').strip().lower()
    if len(w) > 2 and w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w

def _解數(文: str) -> Optional[Fraction]:
    s = (文 or '').strip()
    if not s:
        return None
    parts = s.split()
    try:
        if len(parts) == 2 and '/' in parts[1]:
            整 = Fraction(parts[0])
            分 = Fraction(parts[1])
            return 整 + 分
        return Fraction(s)
    except Exception:
        return None

def _補數格(簿: Any, i: int, s: str, 角色: str) -> None:
    已有位 = {sp for si, sp in 簿.數格.keys() if si == i}
    for m in re.finditer('\\d+(?:\\.\\d+)?', s):
        if any((abs(m.start() - p0) <= 1 for p0 in 已有位)):
            continue
        名 = 簿.新量名('q')
        v = Fraction(m.group(0))
        簿.量名[名] = v
        簿.數格[i, m.start()] = {'格': 名, '值': v, '文': m.group(0), '主': '', '物': '數', '角色': 角色}
        已有位.add(m.start())

def _建量格(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _取狀態(讀者: Any) -> Dict[str, Any]:
    st = getattr(讀者, '分數計量', None)
    if st is None:
        st = {'主體': '', '預設物': '', '事件們': [], '物單位': {}, '已讀句序': set()}
        讀者.分數計量 = st
    return st

def _解析人(raw: str, 預設: str, 代詞集: Set[str]) -> str:
    w = (raw or '').strip().lower()
    if w in 代詞集:
        return 預設
    return w

def _讀一敘述(讀者: Any, i: int, s: str, 規: Dict[str, Any]) -> bool:
    st = _取狀態(讀者)
    if i in st['已讀句序']:
        return True
    t = (s or '').strip()
    if not t:
        return False
    簿 = 讀者.簿
    單表 = 規['計量單位']
    代詞 = 規['代詞集']
    for 型, 式 in 規['持有句們']:
        m = 式.match(t)
        if not m:
            continue
        人 = _解析人(m.group(1), st['主體'], 代詞)
        if not 人:
            return False
        st['主體'] = st['主體'] or 人
        if 型 == '持雙物':
            v1, u1, it1 = (_解數(m.group(2)), 單表.get(m.group(3).lower()), _幹(m.group(4)))
            v2, u2, it2 = (_解數(m.group(5)), 單表.get(m.group(6).lower()), _幹(m.group(7)))
            if v1 is None or v2 is None or (not u1) or (not u2) or (v1 < 0) or (v2 < 0):
                return False
            _補數格(簿, i, t, '計量持值')
            st['事件們'].append(('量', 人, it1, u1, v1))
            st['事件們'].append(('量', 人, it2, u2, v2))
            st['物單位'][it1] = u1
            st['物單位'][it2] = u2
            st['預設物'] = ''
            st['已讀句序'].add(i)
            return True
        if 型 == '持單物':
            v1, u1, it1 = (_解數(m.group(2)), 單表.get(m.group(3).lower()), _幹(m.group(4)))
            if v1 is None or not u1 or v1 < 0:
                return False
            _補數格(簿, i, t, '計量持值')
            st['事件們'].append(('量', 人, it1, u1, v1))
            st['物單位'][it1] = u1
            st['預設物'] = st['預設物'] or it1
            st['已讀句序'].add(i)
            return True
    for 型, 式 in 規['事件句們']:
        m = 式.match(t)
        if not m:
            continue
        人 = _解析人(m.group(1), st['主體'], 代詞)
        if not 人:
            return False
        v = _解數(m.group(2))
        u = 單表.get(m.group(3).lower())
        it_raw = m.group(4)
        it = _幹(it_raw) if it_raw else st['預設物']
        if v is None or not u or (not it) or (v < 0):
            return False
        if it in st['物單位'] and st['物單位'][it] != u:
            return False
        st['物單位'][it] = u
        _補數格(簿, i, t, '計量變動')
        if 型 == '移轉給人':
            人2 = m.group(5).strip().lower()
            st['事件們'].append(('轉', 人, 人2, it, u, v))
        elif 型 == '消耗減少':
            st['事件們'].append(('出', 人, it, u, v))
        elif 型 == '購入增加':
            st['事件們'].append(('入', 人, it, u, v))
        st['已讀句序'].add(i)
        return True
    return False

def 分數計量句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '分數計量句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '分數計量句：含模糊量詞'
    if _讀一敘述(讀者, i, s, 規):
        return None
    return '分數計量句：非分數計量句型'

def 分數計量問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '分數計量問：空問句'
    原文 = getattr(讀者, '原文', '') or 問句
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '分數計量問：含模糊量詞'
    命中 = None
    for _, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            命中 = m
            break
    if 命中 is None:
        return '分數計量問：非分數計量問句'
    前句們 = (getattr(讀者, '句們', None) or [])[:-1]
    if not 前句們:
        return '分數計量問：缺少前置敘述'
    for idx, s in enumerate(前句們):
        _讀一敘述(讀者, idx, s, 規)
    st = _取狀態(讀者)
    if not st['事件們']:
        return '分數計量問：沒有計量事件'
    for idx, s in enumerate(前句們):
        if re.search('\\d', s or '') and idx not in st['已讀句序']:
            return '分數計量問：有未處理含數句，不猜'
    單表 = 規['計量單位']
    代詞 = 規['代詞集']
    if 命中.group(1):
        問物 = _幹(命中.group(1))
        問單 = None
    else:
        問單 = 單表.get((命中.group(2) or '').lower())
        問物 = _幹(命中.group(3) or '')
    問人 = _解析人(命中.group(4) or '', st['主體'], 代詞)
    if not 問物 or not 問人 or 問物 not in st['物單位']:
        return '分數計量問：問句物品或人物不在紀錄'
    if 問單 and 問單 != st['物單位'][問物]:
        return '分數計量問：問句單位與題幹不符'
    簿 = 讀者.簿
    簿.事實.clear()
    讀者.t = 0
    if isinstance(getattr(讀者, '未接', None), set):
        讀者.未接.clear()
    人表: Dict[str, str] = {}
    物表: Dict[str, str] = {}
    已初值: Set[Tuple[str, str]] = set()

    def 取人(p: str) -> str:
        if p not in 人表:
            人表[p] = 簿.人號(p)
        return 人表[p]

    def 取物(it: str) -> str:
        if it not in 物表:
            號 = 簿.物號(it)
            簿.物註[號] = '可分'
            物表[it] = 號
        return 物表[it]
    for ev in st['事件們']:
        類 = ev[0]
        if 類 == '量':
            _, p, it, _, v = ev
            ph, ih = (取人(p), 取物(it))
            g = _建量格(簿, v)
            讀者.t += 1
            簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, ph, ih, g))
            已初值.add((p, it))
        elif 類 == '出':
            _, p, it, _, v = ev
            ph, ih = (取人(p), 取物(it))
            if (p, it) not in 已初值:
                g0 = _建量格(簿, Fraction(0))
                讀者.t += 1
                簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, ph, ih, g0))
                已初值.add((p, it))
            g = _建量格(簿, v)
            讀者.t += 1
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, ph, '外', ih, g))
        elif 類 == '入':
            _, p, it, _, v = ev
            ph, ih = (取人(p), 取物(it))
            if (p, it) not in 已初值:
                g0 = _建量格(簿, Fraction(0))
                讀者.t += 1
                簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, ph, ih, g0))
                已初值.add((p, it))
            g = _建量格(簿, v)
            讀者.t += 1
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, '外', ph, ih, g))
        elif 類 == '轉':
            _, p1, p2, it, _, v = ev
            p1h, p2h, ih = (取人(p1), 取人(p2), 取物(it))
            for px, pxh in ((p1, p1h), (p2, p2h)):
                if (px, it) not in 已初值:
                    g0 = _建量格(簿, Fraction(0))
                    讀者.t += 1
                    簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, pxh, ih, g0))
                    已初值.add((px, it))
            g = _建量格(簿, v)
            讀者.t += 1
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, p1h, p2h, ih, g))
    if 問人 not in 人表 or 問物 not in 物表:
        return '分數計量問：目標無帳'
    簿.問 = f'{人表[問人]}.{物表[問物]}'
    return None
