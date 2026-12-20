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
    p = _找檔案('雙人雙率合計與差額_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '時間單位': {}, '速率句們': [], '時間句們': [], '問殼們': []}
    if p is not None:
        for 行 in p.read_text(encoding='utf-8').splitlines():
            行 = 行.strip()
            if not 行:
                continue
            項 = json.loads(行)
            組 = 項.get('組別')
            if 組 == '模糊量詞':
                規['模糊式'] = re.compile(項['正則'])
            elif 組 == '時間單位':
                規['時間單位'] = {k.lower(): int(v) for k, v in (項.get('對照') or {}).items()}
            elif 組 == '速率句':
                規['速率句們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '時間句':
                規['時間句們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '問殼':
                規['問殼們'].append((項['型'], re.compile(項['正則'])))
    _快取規則 = 規
    return 規

def _幹(w: str) -> str:
    w = (w or '').strip().lower()
    if len(w) > 2 and w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w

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

def _新常數(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _新未知(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _取狀態(讀者: Any) -> Dict[str, Any]:
    st = getattr(讀者, '雙人雙率', None)
    if st is None:
        st = {'速率': {}, '時間': {}, '人序': [], '共時': None, '已讀句序': set(), '已用格': set()}
        讀者.雙人雙率 = st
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
    單位表 = 規['時間單位']
    for _, 式 in 規['速率句們']:
        m = 式.match(t)
        if not m:
            continue
        人 = m.group(1).strip().lower()
        值 = Fraction(m.group(3))
        物 = _幹(m.group(4))
        單 = 單位表.get(m.group(5).strip().lower())
        if 值 <= 0 or not 單:
            return False
        g = _登數格(簿, i, m.start(3), m.group(3), 值, '速率', 已用)
        if 人 not in st['速率']:
            st['人序'].append(人)
        st['速率'][人] = (g, 物, 單)
        st['已讀句序'].add(i)
        return True
    for 型, 式 in 規['時間句們']:
        m = 式.match(t)
        if not m:
            continue
        if 型 == '雙人共時':
            值 = Fraction(m.group(2))
            單 = 單位表.get(m.group(3).strip().lower())
            if 值 <= 0 or not 單:
                return False
            g = _登數格(簿, i, m.start(2), m.group(2), 值, '時間', 已用)
            st['共時'] = (g, 單)
            st['已讀句序'].add(i)
            return True
        if 型 == '單人時長':
            人 = m.group(1).strip().lower()
            值 = Fraction(m.group(3))
            單 = 單位表.get(m.group(4).strip().lower())
            if 值 <= 0 or not 單:
                return False
            g = _登數格(簿, i, m.start(3), m.group(3), 值, '時間', 已用)
            st['時間'][人] = (g, 單)
            st['已讀句序'].add(i)
            return True
    return False

def _建單人總量(讀者: Any, 簿: Any, 物號: str, st: Dict[str, Any], 人: str, 目標物: str) -> Optional[str]:
    if 人 not in st['速率']:
        return None
    g率, 物, 率單 = st['速率'][人]
    if 物 != 目標物:
        return None
    時資訊 = st['時間'].get(人) or st['共時']
    if not 時資訊:
        return None
    g時, 時單 = 時資訊
    if 時單 == 率單:
        實時格 = g時
    else:
        g時單 = _新常數(簿, Fraction(時單))
        g率單 = _新常數(簿, Fraction(率單))
        分格 = _新未知(簿)
        實時格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 分格, g時, 物號, '倍', g時單))
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 分格, g率單, 物號, '倍', 實時格))
    總格 = _新未知(簿)
    讀者.t += 1
    簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 總格, g率, 物號, '倍', 實時格))
    return 總格

def 雙人雙率句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '雙人雙率句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '雙人雙率句：含模糊量詞'
    if _讀一敘述(讀者, i, s, 規):
        return None
    return '雙人雙率句：非雙人雙率句型'

def 雙人雙率問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '雙人雙率問：空問句'
    原文 = getattr(讀者, '原文', '') or 問句
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '雙人雙率問：含模糊量詞'
    問型, 命中 = ('', None)
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型, 命中 = (型, m)
            break
    if 命中 is None:
        return '雙人雙率問：非雙人雙率問句'
    前句們 = (getattr(讀者, '句們', None) or [])[:-1]
    if not 前句們:
        return '雙人雙率問：缺少前置敘述'
    for idx, s in enumerate(前句們):
        _讀一敘述(讀者, idx, s, 規)
    st = _取狀態(讀者)
    if len(st['速率']) < 2:
        return '雙人雙率問：少於兩人速率不接手'
    for idx, s in enumerate(前句們):
        if re.search('\\d', s or '') and idx not in st['已讀句序']:
            return '雙人雙率問：有未處理含數句，不猜'
    簿 = 讀者.簿
    物號 = 簿.物號('數')
    簿.物註[物號] = '可分'
    目標物 = _幹(命中.group(1))
    if 問型 == '問單人':
        p1 = 命中.group(2).strip().lower()
        if p1 not in st['速率']:
            return '雙人雙率問：問句人物無速率紀錄'
        簿.事實.clear()
        讀者.t = 0
        if isinstance(getattr(讀者, '未接', None), set):
            讀者.未接.clear()
        g1 = _建單人總量(讀者, 簿, 物號, st, p1, 目標物)
        if not g1:
            return '雙人雙率問：無法建立單人總量'
        簿.問 = g1
        return None
    if 問型 == '問合計':
        p1 = 命中.group(2).strip().lower()
        p2 = 命中.group(3).strip().lower()
        if p1 not in st['速率'] or p2 not in st['速率']:
            return '雙人雙率問：問句人物缺少速率'
        簿.事實.clear()
        讀者.t = 0
        if isinstance(getattr(讀者, '未接', None), set):
            讀者.未接.clear()
        g1 = _建單人總量(讀者, 簿, 物號, st, p1, 目標物)
        g2 = _建單人總量(讀者, 簿, 物號, st, p2, 目標物)
        if not g1 or not g2:
            return '雙人雙率問：缺少時間或物品不符'
        總格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總格, [g1, g2]))
        簿.問 = 總格
        return None
    if 問型 == '問多差':
        p1 = 命中.group(2).strip().lower()
        p2 = 命中.group(4).strip().lower()
        if p1 not in st['速率'] or p2 not in st['速率']:
            return '雙人雙率問：比較人物缺少速率'
        簿.事實.clear()
        讀者.t = 0
        if isinstance(getattr(讀者, '未接', None), set):
            讀者.未接.clear()
        g1 = _建單人總量(讀者, 簿, 物號, st, p1, 目標物)
        g2 = _建單人總量(讀者, 簿, 物號, st, p2, 目標物)
        if not g1 or not g2:
            return '雙人雙率問：缺少時間或物品不符'
        差格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, g1, [g2, 差格]))
        簿.問 = 差格
        return None
    return '雙人雙率問：未支援問型'
