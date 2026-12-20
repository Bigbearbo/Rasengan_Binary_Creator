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
    p = _找檔案('同容器分類比較_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '同類組們': [], '不規則複數': {}, '敘述句們': [], '問殼們': []}
    if p is not None:
        for 行 in p.read_text(encoding='utf-8').splitlines():
            行 = 行.strip()
            if not 行:
                continue
            項 = json.loads(行)
            組 = 項.get('組別')
            if 組 == '模糊量詞':
                規['模糊式'] = re.compile(項['正則'])
            elif 組 == '不規則複數':
                規['不規則複數'] = {k.lower(): v.lower() for k, v in (項.get('對照') or {}).items()}
            elif 組 == '同類組':
                規['同類組們'] = [set((x.lower() for x in g)) for g in 項.get('組們') or []]
            elif 組 == '敘述句':
                規['敘述句們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '問殼':
                規['問殼們'].append((項['型'], re.compile(項['正則'])))
    _快取規則 = 規
    return 規

def _幹詞(w: str) -> str:
    w = (w or '').strip().lower()
    規 = _載入規則()
    if w in 規['不規則複數']:
        return 規['不規則複數'][w]
    if len(w) > 3 and w.endswith('ies'):
        return w[:-3] + 'y'
    if len(w) > 3 and w.endswith('es') and (w.endswith('ches') or w.endswith('shes') or w.endswith('xes') or w.endswith('ses')):
        return w[:-2]
    if len(w) > 2 and w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w

def _規整片語(s: str) -> Tuple[str, str]:
    toks = [_幹詞(x) for x in (s or '').strip().lower().split() if x]
    if not toks:
        return ('', '')
    return (' '.join(toks), toks[-1])

def _同大類(h1: str, h2: str, 同類組們: List[Set[str]]) -> bool:
    if not h1 or not h2:
        return False
    if h1 == h2:
        return True
    for g in 同類組們:
        if h1 in g and h2 in g:
            return True
    return False

def _登數格(簿: Any, i: int, 位: int, 文: str, 值: Fraction, 角色: str, 已用格: Set[str]) -> str:
    候選: List[Tuple[int, str]] = []
    for (si, sp), c in 簿.數格.items():
        g0 = c.get('格')
        if si == i and c.get('值') == 值 and g0 and (g0 not in 已用格):
            候選.append((abs(sp - 位), g0))
    if 候選:
        候選.sort(key=lambda x: x[0])
        格名 = 候選[0][1]
        已用格.add(格名)
        if '@' in 格名 or 格名 not in 簿.量名:
            名 = 簿.新量名('q')
            簿.量名[名] = 值
            return 名
        if 簿.量名.get(格名) is None:
            簿.量名[格名] = 值
        return 格名
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}
    已用格.add(名)
    return 名

def _新未知格(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _取狀態(讀者: Any) -> Dict[str, Any]:
    st = getattr(讀者, '同容器分類', None)
    if st is None:
        st = {'項們': {}, '項序': [], '位置項': {}, '已讀句序': set(), '已用格': set()}
        讀者.同容器分類 = st
    return st

def _讀一敘述(讀者: Any, i: int, s: str, 規: Dict[str, Any]) -> bool:
    st = _取狀態(讀者)
    if i in st['已讀句序']:
        return True
    t = (s or '').strip()
    if not t:
        return False
    簿 = 讀者.簿
    已用 = st['已用格']
    for 型, 式 in 規['敘述句們']:
        m = 式.match(t)
        if not m:
            continue
        if 型 == '同容器雙類含模糊':
            v1 = Fraction(m.group(1))
            p1, h1 = _規整片語(m.group(2))
            p2, h2 = _規整片語(m.group(3))
            g1 = _登數格(簿, i, m.start(1), m.group(1), v1, '分類數', 已用)
            st['項們'][p1] = (g1, h1)
            st['項們'][p2] = (None, h2)
            st['項序'] = [p1, p2]
            st['已讀句序'].add(i)
            return True
        if 型 == '同物兩處':
            v1 = Fraction(m.group(1))
            _, h1 = _規整片語(m.group(2))
            loc1 = _幹詞(m.group(3))
            v2 = Fraction(m.group(4))
            _, h2 = _規整片語(m.group(5))
            loc2 = _幹詞(m.group(6))
            if h1 != h2 or loc1 == loc2:
                return False
            g1 = _登數格(簿, i, m.start(1), m.group(1), v1, '位置數', 已用)
            g2 = _登數格(簿, i, m.start(4), m.group(4), v2, '位置數', 已用)
            st['位置項'][loc1] = (g1, h1)
            st['位置項'][loc2] = (g2, h2)
            st['已讀句序'].add(i)
            return True
        if 型 == '同容器雙類':
            v1 = Fraction(m.group(1))
            p1, h1 = _規整片語(m.group(2))
            v2 = Fraction(m.group(3))
            p2, h2 = _規整片語(m.group(4))
            g1 = _登數格(簿, i, m.start(1), m.group(1), v1, '分類數', 已用)
            g2 = _登數格(簿, i, m.start(3), m.group(3), v2, '分類數', 已用)
            st['項們'][p1] = (g1, h1)
            st['項們'][p2] = (g2, h2)
            st['項序'] = [p1, p2]
            st['已讀句序'].add(i)
            return True
    return False

def _找項(目標: str, st: Dict[str, Any]) -> Optional[Tuple[Optional[str], str]]:
    p, h = _規整片語(目標)
    if p in st['項們']:
        return st['項們'][p]
    候選 = [v for k, v in st['項們'].items() if k.split()[0] == p]
    if len(候選) == 1:
        return 候選[0]
    return None

def 同容器分類句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '同容器分類句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '同容器分類句：含模糊量詞'
    if _讀一敘述(讀者, i, s, 規):
        return None
    return '同容器分類句：非同容器分類句型'

def 同容器分類問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '同容器分類問：空問句'
    原文 = getattr(讀者, '原文', '') or 問句
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '同容器分類問：含模糊量詞'
    問型, 命中 = ('', None)
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型, 命中 = (型, m)
            break
    if 命中 is None:
        return '同容器分類問：非分類比較問句'
    前句們 = (getattr(讀者, '句們', None) or [])[:-1]
    if not 前句們:
        return '同容器分類問：缺少前置敘述'
    for idx, s in enumerate(前句們):
        _讀一敘述(讀者, idx, s, 規)
    st = _取狀態(讀者)
    for idx, s in enumerate(前句們):
        if re.search('\\d', s or '') and idx not in st['已讀句序']:
            return '同容器分類問：有未處理含數句，不猜'
    簿 = 讀者.簿
    物號 = 簿.物號('數')
    簿.物註[物號] = '可分'
    同組 = 規['同類組們']
    if 問型 == '問兩處多差':
        _, hq = _規整片語(命中.group(1))
        loc1 = _幹詞(命中.group(2))
        loc2 = _幹詞(命中.group(3))
        if loc1 not in st['位置項'] or loc2 not in st['位置項']:
            return '同容器分類問：位置不在紀錄中'
        g1, h1 = st['位置項'][loc1]
        g2, h2 = st['位置項'][loc2]
        if hq != h1 or h1 != h2:
            return '同容器分類問：兩處物品不符'
        簿.事實.clear()
        讀者.t = 0
        if isinstance(getattr(讀者, '未接', None), set):
            讀者.未接.clear()
        差格 = _新未知格(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, g1, [g2, 差格]))
        簿.問 = 差格
        return None
    if len(st['項序']) != 2:
        return '同容器分類問：缺少雙類紀錄'
    p1, p2 = st['項序']
    g1, h1 = st['項們'][p1]
    g2, h2 = st['項們'][p2]
    if 問型 == '問合計':
        目標 = 命中.group(1)
        單項 = _找項(目標, st)
        if 單項 is not None:
            if 單項[0] is None:
                return '同容器分類問：所問類別數值未知'
            簿.事實.clear()
            讀者.t = 0
            if isinstance(getattr(讀者, '未接', None), set):
                讀者.未接.clear()
            簿.問 = 單項[0]
            return None
        if g1 is None or g2 is None:
            return '同容器分類問：含未知類無法合計'
        _, hq = _規整片語(目標)
        if not (_同大類(h1, h2, 同組) and _同大類(hq, h1, 同組)):
            return '同容器分類問：跨類不可合計'
        簿.事實.clear()
        讀者.t = 0
        if isinstance(getattr(讀者, '未接', None), set):
            讀者.未接.clear()
        總格 = _新未知格(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總格, [g1, g2]))
        簿.問 = 總格
        return None
    if g1 is None or g2 is None:
        return '同容器分類問：含未知類無法比較'
    if not _同大類(h1, h2, 同組):
        return '同容器分類問：不同大類不可比較'
    if 問型 in ('問多差', '問超出'):
        a = _找項(命中.group(1), st)
        b = _找項(命中.group(2), st)
        if not a or not b or a[0] is None or (b[0] is None):
            return '同容器分類問：比較對象不在紀錄'
        簿.事實.clear()
        讀者.t = 0
        if isinstance(getattr(讀者, '未接', None), set):
            讀者.未接.clear()
        差格 = _新未知格(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, a[0], [b[0], 差格]))
        簿.問 = 差格
        return None
    if 問型 == '問少差':
        small = _找項(命中.group(1), st)
        big = _找項(命中.group(2), st)
        if not small or not big or small[0] is None or (big[0] is None):
            return '同容器分類問：比較對象不在紀錄'
        簿.事實.clear()
        讀者.t = 0
        if isinstance(getattr(讀者, '未接', None), set):
            讀者.未接.clear()
        差格 = _新未知格(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, big[0], [small[0], 差格]))
        簿.問 = 差格
        return None
    if 問型 in ('問幾倍A', '問幾倍B'):
        a = _找項(命中.group(1), st)
        b = _找項(命中.group(2), st)
        if not a or not b or a[0] is None or (b[0] is None):
            return '同容器分類問：倍數對象不在紀錄'
        簿.事實.clear()
        讀者.t = 0
        if isinstance(getattr(讀者, '未接', None), set):
            讀者.未接.clear()
        倍格 = _新未知格(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, a[0], b[0], 物號, '倍', 倍格))
        簿.問 = 倍格
        return None
    if 問型 in ('問分數', '問百分比'):
        _, h_tot = _規整片語(命中.group(1))
        part = _找項(命中.group(2), st)
        if not part or part[0] is None or (not _同大類(h_tot, h1, 同組)):
            return '同容器分類問：占比對象不符'
        簿.事實.clear()
        讀者.t = 0
        if isinstance(getattr(讀者, '未接', None), set):
            讀者.未接.clear()
        總格 = _新未知格(簿)
        比格 = _新未知格(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總格, [g1, g2]))
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, part[0], 總格, 物號, '倍', 比格))
        if 問型 == '問分數':
            簿.問 = 比格
            return None
        g100 = 簿.新量名('q')
        簿.量名[g100] = Fraction(100)
        答格 = _新未知格(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 答格, g100, 物號, '倍', 比格))
        簿.問 = 答格
        return None
    return '同容器分類問：未支援問型'
