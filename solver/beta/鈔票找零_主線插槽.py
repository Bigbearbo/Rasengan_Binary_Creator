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
    p = _找檔案('鈔票找零_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '英文數詞': {}, '鈔票句們': [], '購物句們': [], '定價句們': [], '全買句們': [], '問殼們': []}
    if p is not None:
        for 行 in p.read_text(encoding='utf-8').splitlines():
            行 = 行.strip()
            if not 行:
                continue
            項 = json.loads(行)
            組 = 項.get('組別')
            if 組 == '模糊量詞':
                規['模糊式'] = re.compile(項['正則'])
            elif 組 == '英文數詞':
                規['英文數詞'] = dict(項.get('對照') or {})
            elif 組 == '鈔票句':
                規['鈔票句們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '購物句':
                規['購物句們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '定價句':
                規['定價句們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '全買句':
                規['全買句們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '問殼':
                規['問殼們'].append((項['型'], re.compile(項['正則'])))
    _快取規則 = 規
    return 規

def _取數與位(m: re.Match, g1: int, g2: Optional[int], 數詞表: Optional[Dict[str, int]]=None) -> Optional[Tuple[Fraction, int, str]]:
    for g in (g1, g2):
        if g is None:
            continue
        raw = m.group(g)
        if not raw:
            continue
        low = raw.strip().lower()
        if 數詞表 and low in 數詞表:
            return (Fraction(數詞表[low]), m.start(g), raw)
        try:
            return (Fraction(raw), m.start(g), raw)
        except Exception:
            continue
    return None

def _登數格(簿: Any, i: int, 位: int, 文: str, 值: Fraction, 角色: str, 已用格: Set[str]) -> str:
    候選: List[Tuple[int, str]] = []
    for (si, sp), c in 簿.數格.items():
        if si == i and c.get('值') == 值 and (c.get('格') not in 已用格):
            候選.append((abs(sp - 位), c['格']))
    if 候選:
        候選.sort(key=lambda x: x[0])
        格名 = 候選[0][1]
        if 簿.量名.get(格名) is None:
            簿.量名[格名] = 值
        已用格.add(格名)
        return 格名
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '錢', '角色': 角色}
    已用格.add(名)
    return 名

def _新未知格(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _取狀態(讀者: Any) -> Dict[str, Any]:
    st = getattr(讀者, '鈔票找零', None)
    if st is None:
        st = {'鈔項們': [], '花項們': [], '定價們': [], '已全買': False, '已讀句序': set(), '已用格': set()}
        讀者.鈔票找零 = st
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
    數詞 = 規['英文數詞']
    for 型, 式 in 規['鈔票句們']:
        m = 式.match(t)
        if not m:
            continue
        if 型 == '持多張鈔':
            張 = _取數與位(m, 1, None, 數詞)
            面 = _取數與位(m, 2, 3)
            if not 張 or not 面 or 張[0] <= 0 or (面[0] <= 0):
                return False
            g張 = _登數格(簿, i, 張[1], 張[2], 張[0], '鈔票張數', 已用)
            g面 = _登數格(簿, i, 面[1], 面[2], 面[0], '鈔票面額', 已用)
            st['鈔項們'].append(('乘', g張, g面))
            st['已讀句序'].add(i)
            return True
        if 型 == '持雙鈔':
            c1 = _取數與位(m, 1, 2)
            c2 = _取數與位(m, 3, 4)
            if not c1 or not c2 or c1[0] <= 0 or (c2[0] <= 0):
                return False
            g1 = _登數格(簿, i, c1[1], c1[2], c1[0], '鈔票面額', 已用)
            g2 = _登數格(簿, i, c2[1], c2[2], c2[0], '鈔票面額', 已用)
            st['鈔項們'].append(('單', g1, None))
            st['鈔項們'].append(('單', g2, None))
            st['已讀句序'].add(i)
            return True
        if 型 == '持鈔併單購':
            鈔 = _取數與位(m, 2, 3)
            價 = _取數與位(m, 4, 5)
            if not 鈔 or not 價 or 鈔[0] <= 0 or (價[0] <= 0):
                return False
            g鈔 = _登數格(簿, i, 鈔[1], 鈔[2], 鈔[0], '鈔票面額', 已用)
            g價 = _登數格(簿, i, 價[1], 價[2], 價[0], '單品價', 已用)
            st['鈔項們'].append(('單', g鈔, None))
            st['花項們'].append(('單', g價, None))
            st['已讀句序'].add(i)
            return True
        if 型 == '買多件併付鈔':
            cnt = _取數與位(m, 1, None)
            unit = _取數與位(m, 2, 3)
            鈔 = _取數與位(m, 4, 5)
            if not cnt or not unit or (not 鈔) or (cnt[0] <= 0) or (unit[0] <= 0) or (鈔[0] <= 0):
                return False
            gc = _登數格(簿, i, cnt[1], cnt[2], cnt[0], '購買件數', 已用)
            gu = _登數格(簿, i, unit[1], unit[2], unit[0], '單價', 已用)
            g鈔 = _登數格(簿, i, 鈔[1], 鈔[2], 鈔[0], '鈔票面額', 已用)
            st['花項們'].append(('乘', gc, gu))
            st['鈔項們'].append(('單', g鈔, None))
            st['已讀句序'].add(i)
            return True
        if 型 == '遞鈔付定價':
            鈔 = _取數與位(m, 1, 2)
            價 = _取數與位(m, 3, 4)
            if not 鈔 or not 價 or 鈔[0] <= 0 or (價[0] <= 0):
                return False
            g鈔 = _登數格(簿, i, 鈔[1], 鈔[2], 鈔[0], '鈔票面額', 已用)
            g價 = _登數格(簿, i, 價[1], 價[2], 價[0], '單品價', 已用)
            st['鈔項們'].append(('單', g鈔, None))
            st['花項們'].append(('單', g價, None))
            st['已讀句序'].add(i)
            return True
        if 型 == '以鈔付單品':
            價 = _取數與位(m, 1, 2)
            鈔 = _取數與位(m, 3, 4)
            if not 鈔 or not 價 or 鈔[0] <= 0 or (價[0] <= 0):
                return False
            g價 = _登數格(簿, i, 價[1], 價[2], 價[0], '單品價', 已用)
            g鈔 = _登數格(簿, i, 鈔[1], 鈔[2], 鈔[0], '鈔票面額', 已用)
            st['鈔項們'].append(('單', g鈔, None))
            st['花項們'].append(('單', g價, None))
            st['已讀句序'].add(i)
            return True
        if 型 == '持鈔句':
            鈔 = _取數與位(m, 1, 2)
            if not 鈔 or 鈔[0] <= 0:
                return False
            g鈔 = _登數格(簿, i, 鈔[1], 鈔[2], 鈔[0], '鈔票面額', 已用)
            st['鈔項們'].append(('單', g鈔, None))
            st['已讀句序'].add(i)
            return True
    for 型, 式 in 規['購物句們']:
        m = 式.match(t)
        if not m:
            continue
        if 型 in ('買雙品前價', '買雙品後價'):
            p1 = _取數與位(m, 1, 2)
            p2 = _取數與位(m, 3, 4)
            if not p1 or not p2 or p1[0] <= 0 or (p2[0] <= 0):
                return False
            g1 = _登數格(簿, i, p1[1], p1[2], p1[0], '單品價', 已用)
            g2 = _登數格(簿, i, p2[1], p2[2], p2[0], '單品價', 已用)
            st['花項們'].append(('單', g1, None))
            st['花項們'].append(('單', g2, None))
            st['已讀句序'].add(i)
            return True
        if 型 == '買多件各價':
            cnt = _取數與位(m, 1, None)
            unit = _取數與位(m, 2, 3)
            if not cnt or not unit or cnt[0] <= 0 or (unit[0] <= 0):
                return False
            gc = _登數格(簿, i, cnt[1], cnt[2], cnt[0], '購買件數', 已用)
            gu = _登數格(簿, i, unit[1], unit[2], unit[0], '單價', 已用)
            st['花項們'].append(('乘', gc, gu))
            st['已讀句序'].add(i)
            return True
        if 型 in ('買單品前價', '買單品後價'):
            p1 = _取數與位(m, 1, 2)
            if not p1 or p1[0] <= 0:
                return False
            g1 = _登數格(簿, i, p1[1], p1[2], p1[0], '單品價', 已用)
            st['花項們'].append(('單', g1, None))
            st['已讀句序'].add(i)
            return True
    for 型, 式 in 規['定價句們']:
        m = 式.match(t)
        if not m:
            continue
        if 型 == '定價雙品':
            p1 = _取數與位(m, 1, 2)
            p2 = _取數與位(m, 3, 4)
            if not p1 or not p2 or p1[0] <= 0 or (p2[0] <= 0):
                return False
            g1 = _登數格(簿, i, p1[1], p1[2], p1[0], '單品價', 已用)
            g2 = _登數格(簿, i, p2[1], p2[2], p2[0], '單品價', 已用)
            st['定價們'].append(g1)
            st['定價們'].append(g2)
            st['已讀句序'].add(i)
            return True
        p1 = _取數與位(m, 1, 2)
        if not p1 or p1[0] <= 0:
            return False
        g1 = _登數格(簿, i, p1[1], p1[2], p1[0], '單品價', 已用)
        st['定價們'].append(g1)
        st['已讀句序'].add(i)
        return True
    for 型, 式 in 規['全買句們']:
        if 式.match(t):
            前句們 = (getattr(讀者, '句們', None) or [])[:i]
            for prev_i, prev_s in enumerate(前句們):
                if prev_i not in st['已讀句序']:
                    _讀一敘述(讀者, prev_i, prev_s, 規)
            if len(st['定價們']) < 2:
                return False
            st['已全買'] = True
            st['已讀句序'].add(i)
            return True
    return False

def 鈔票找零句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '鈔票找零句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '鈔票找零句：含模糊量詞'
    if _讀一敘述(讀者, i, s, 規):
        return None
    return '鈔票找零句：非鈔票找零句型'

def 鈔票找零問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '鈔票找零問：空問句'
    原文 = getattr(讀者, '原文', '') or 問句
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '鈔票找零問：含模糊量詞'
    問型 = ''
    for 型, 式 in 規['問殼們']:
        if 式.match(問句.strip()):
            問型 = 型
            break
    if not 問型:
        return '鈔票找零問：非花費或找零問句'
    前句們 = (getattr(讀者, '句們', None) or [])[:-1]
    if not 前句們:
        return '鈔票找零問：缺少前置敘述'
    for idx, s in enumerate(前句們):
        _讀一敘述(讀者, idx, s, 規)
    st = _取狀態(讀者)
    花項們 = list(st['花項們'])
    if st['已全買']:
        if len(st['定價們']) < 2:
            return '鈔票找零問：全買卻不足兩項定價，不猜'
        for g in st['定價們']:
            花項們.append(('單', g, None))
    if not st['鈔項們'] or not 花項們:
        return '鈔票找零問：缺少鈔票或購物紀錄'
    for idx, s in enumerate(前句們):
        if re.search('\\d', s or '') and idx not in st['已讀句序']:
            return '鈔票找零問：有未處理含數句，不猜'
    簿 = 讀者.簿
    主號 = 簿.人號('購客')
    錢號 = 簿.物號('錢')
    簿.事實.clear()
    讀者.t = 0
    if isinstance(getattr(讀者, '未接', None), set):
        讀者.未接.clear()
    花格們: List[str] = []
    for 類, ga, gb in 花項們:
        if 類 == '單':
            花格們.append(ga)
        else:
            g_sub = _新未知格(簿)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g_sub, gb, 錢號, '倍', ga))
            花格們.append(g_sub)
    if len(花格們) == 1:
        總花格 = 花格們[0]
    else:
        總花格 = _新未知格(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總花格, 花格們))
    鈔格們: List[str] = []
    for 類, ga, gb in st['鈔項們']:
        if 類 == '單':
            鈔格們.append(ga)
        else:
            g_sub = _新未知格(簿)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g_sub, gb, 錢號, '倍', ga))
            鈔格們.append(g_sub)
    if len(鈔格們) == 1:
        總鈔格 = 鈔格們[0]
    else:
        總鈔格 = _新未知格(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總鈔格, 鈔格們))
    讀者.t += 1
    簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 主號, 錢號, 總鈔格))
    讀者.t += 1
    簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 主號, '外', 錢號, 總花格))
    if 問型 == '問花費':
        簿.問 = 總花格
    else:
        簿.問 = f'{主號}.{錢號}'
    return None
