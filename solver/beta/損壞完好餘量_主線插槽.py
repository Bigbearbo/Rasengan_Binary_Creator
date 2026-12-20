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
    p = _找檔案('損壞完好餘量_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '不規則': {}, '初量們': [], '給出式': None, '損壞式': None, '丟棄式': None, '問殼們': []}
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
                規['不規則'] = {k.lower(): v.lower() for k, v in (項.get('對照') or {}).items()}
            elif 組 == '初量句':
                規['初量們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '給出句':
                規['給出式'] = re.compile(項['正則'])
            elif 組 == '損壞句':
                規['損壞式'] = re.compile(項['正則'])
            elif 組 == '丟棄句':
                規['丟棄式'] = re.compile(項['正則'])
            elif 組 == '問殼':
                規['問殼們'].append((項['型'], re.compile(項['正則'])))
    _快取規則 = 規
    return 規

def _幹(w: str, 規: Dict[str, Any]) -> str:
    w = (w or '').strip().lower()
    if w in 規['不規則']:
        return 規['不規則'][w]
    if len(w) > 3 and w.endswith('ies'):
        return w[:-3] + 'y'
    if len(w) > 3 and (w.endswith('ches') or w.endswith('shes') or w.endswith('xes') or w.endswith('ses')):
        return w[:-2]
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
        if '@' in 格名 or 格名 not in 簿.量名 or 簿.量名.get(格名) != 值:
            名 = 簿.新量名('q')
            簿.量名[名] = 值
            return 名
        return 格名
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}
    已用格.add(名)
    return 名

def _新未知(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _取狀態(讀者: Any) -> Dict[str, Any]:
    st = getattr(讀者, '損壞完好', None)
    if st is None:
        st = {'初量': None, '每容初量': None, '給出': [], '損壞': [], '已丟': False, '已讀句序': set(), '已用格': set()}
        讀者.損壞完好 = st
    return st

def _讀一敘述(讀者: Any, i: int, s: str, 規: Dict[str, Any]) -> bool:
    st = _取狀態(讀者)
    if i in st['已讀句序']:
        return True
    t = (s or '').strip()
    if not t:
        return False
    簿 = 讀者.簿
    if 規['丟棄式'] and 規['丟棄式'].match(t):
        st['已丟'] = True
        st['已讀句序'].add(i)
        return True
    if 規['損壞式']:
        m = 規['損壞式'].match(t)
        if m:
            數文, 數位 = (m.group(1), m.start(1))
            物幹 = _幹(m.group(2), 規) if m.group(2) else None
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '損壞數', st['已用格'])
            st['損壞'].append((格, 物幹, 數文))
            if m.group(3):
                st['已丟'] = True
            簿.事實[:] = [f for f in 簿.事實 if not (isinstance(f, tuple) and f and (f[0] == '率'))]
            st['已讀句序'].add(i)
            return True
    if 規['給出式']:
        m = 規['給出式'].match(t)
        if m:
            數文, 數位, 物幹 = (m.group(1), m.start(1), _幹(m.group(2), 規))
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '給出數', st['已用格'])
            st['給出'].append((格, 物幹))
            st['已讀句序'].add(i)
            return True
    for 型, 式 in 規['初量們']:
        m = 式.match(t)
        if not m:
            continue
        if 型 == '每容初':
            容幹, 數文, 數位, 物幹 = (_幹(m.group(1), 規), m.group(2), m.start(2), _幹(m.group(3), 規))
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '每容初量', st['已用格'])
            st['每容初量'] = (格, 容幹, 物幹)
            st['已讀句序'].add(i)
            return True
        數文, 數位, 物幹 = (m.group(1), m.start(1), _幹(m.group(2), 規))
        格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '初量', st['已用格'])
        st['初量'] = (格, 物幹)
        st['已讀句序'].add(i)
        return True
    return False

def 損壞完好餘量句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '損壞完好餘量句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '損壞完好餘量句：含模糊量詞'
    if _讀一敘述(讀者, i, s, 規):
        return None
    return '損壞完好餘量句：非損壞完好句型'

def 損壞完好餘量問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '損壞完好餘量問：空問句'
    原文 = getattr(讀者, '原文', '') or 問句
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '損壞完好餘量問：含模糊量詞'
    問型, 命中 = ('', None)
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型, 命中 = (型, m)
            break
    if 命中 is None:
        return '損壞完好餘量問：非損壞完好問句'
    前句們 = (getattr(讀者, '句們', None) or [])[:-1]
    if not 前句們:
        return '損壞完好餘量問：缺少前置敘述'
    for idx, s in enumerate(前句們):
        _讀一敘述(讀者, idx, s, 規)
    st = _取狀態(讀者)
    if not st['損壞']:
        return '損壞完好餘量問：沒有損壞句，不搶主線'
    if st['初量'] is None:
        return '損壞完好餘量問：缺少初量'
    for idx, s in enumerate(前句們):
        if re.search('\\d', s or '') and idx not in st['已讀句序']:
            return '損壞完好餘量問：有未處理含數句，不猜'
    目標物 = _幹(命中.group(1), 規)
    if st['每容初量'] is not None:
        每格, 容幹, 物幹 = st['每容初量']
        容數格, 初名 = st['初量']
        if 初名 != 容幹 or 物幹 != 目標物:
            return '損壞完好餘量問：容器或物品不符'
    else:
        初格, 物幹 = st['初量']
        if 物幹 != 目標物:
            return '損壞完好餘量問：初量物品不符'
    for _, w in st['給出']:
        if w != 目標物:
            return '損壞完好餘量問：給出物品不符'
    for _, w, _ in st['損壞']:
        if w is not None and w != 目標物:
            return '損壞完好餘量問：損壞物品不符'
    if 問型 == '問餘' and (not st['已丟']):
        return '損壞完好餘量問：問剩餘但未說明丟棄或問完好，不猜'
    要扣損壞 = 問型 == '問完好' or (問型 == '問餘' and st['已丟'])
    簿 = 讀者.簿
    簿.事實.clear()
    讀者.t = 0
    if isinstance(getattr(讀者, '未接', None), set):
        讀者.未接.clear()
    物號 = 簿.物號(目標物)
    主體 = 簿.人號('主體')
    外部 = 簿.人號('外')
    if st['每容初量'] is not None:
        每格, _, _ = st['每容初量']
        容數格, _ = st['初量']
        總初格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 總初格, 每格, 物號, '倍', 容數格))
    else:
        總初格 = st['初量'][0]
    讀者.t += 1
    簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 主體, 物號, 總初格))
    for 給格, _ in st['給出']:
        讀者.t += 1
        簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 主體, 外部, 物號, 給格))
    if 要扣損壞:
        for 壞格, _, _ in st['損壞']:
            讀者.t += 1
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 主體, 外部, 物號, 壞格))
    else:
        for _, _, 原數 in st['損壞']:
            if hasattr(簿, '通報') and isinstance(簿.通報, list):
                簿.通報.append(f'損壞數未丟棄且問總量，保留未扣（{原數}）')
    終格 = _新未知(簿)
    讀者.t += 1
    簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 主體, 物號, 終格))
    簿.問 = 終格
    return None
