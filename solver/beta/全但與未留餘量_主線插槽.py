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
    p = _找檔案('全但與未留餘量_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '數詞': {}, '不規則': {}, '初量們': [], '補集們': [], '續得式': None, '但前式': None, '但後式': None, '連接詞': '', '問殼們': []}
    if p is not None:
        for 行 in p.read_text(encoding='utf-8').splitlines():
            行 = 行.strip()
            if not 行:
                continue
            項 = json.loads(行)
            組 = 項.get('組別')
            if 組 == '模糊量詞':
                規['模糊式'] = re.compile(項['正則'])
            elif 組 == '數詞對照':
                規['數詞'] = {k.lower(): int(v) for k, v in (項.get('對照') or {}).items()}
            elif 組 == '不規則複數':
                規['不規則'] = {k.lower(): v.lower() for k, v in (項.get('對照') or {}).items()}
            elif 組 == '初量句':
                規['初量們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '補集句':
                規['補集們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '續得句':
                規['續得式'] = re.compile(項['正則'])
            elif 組 == '但前段':
                規['但前式'] = re.compile(項['正則'])
            elif 組 == '但後段':
                規['但後式'] = re.compile(項['正則'])
            elif 組 == '連接詞':
                規['連接詞'] = 項['詞']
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

def _建空狀態() -> Dict[str, Any]:
    return {'初量': None, '干擾初': None, '補集': None, '續得': [], '通報': [], '已讀句序': set(), '已用格': set()}

def _取狀態(讀者: Any) -> Dict[str, Any]:
    st = getattr(讀者, '全但未留', None)
    if st is None:
        st = _建空狀態()
        讀者.全但未留 = st
    return st

def _讀一敘述(讀者: Any, i: int, s: str, 規: Dict[str, Any]) -> bool:
    st = _取狀態(讀者)
    if i in st['已讀句序']:
        return True
    t = (s or '').strip()
    if not t:
        return False
    簿 = 讀者.簿
    for 型, 式 in 規['初量們']:
        m = 式.match(t)
        if not m:
            continue
        數文, 數位, 物幹 = (m.group(1), m.start(1), _幹(m.group(2), 規))
        格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '初量', st['已用格'])
        st['初量'] = (格, 物幹)
        if 型 == '機構初' and m.group(3) and m.group(4):
            數2, 位2, 物2 = (m.group(3), m.start(3), _幹(m.group(4), 規))
            格2 = _登數格(簿, i, 位2, 數2, Fraction(數2), '他物初量', st['已用格'])
            st['干擾初'] = (格2, 物2)
            st['通報'].append(f'句{i + 1}他物初量未用（{數2}）')
        st['已讀句序'].add(i)
        return True
    for 型, 式 in 規['補集們']:
        m = 式.match(t)
        if not m:
            continue
        if 型 == '詞數失':
            數詞 = m.group(1).strip().lower()
            值 = Fraction(規['數詞'][數詞])
            格 = _登數格(簿, i, m.start(1), m.group(1), 值, '詞數失', st['已用格'])
            st['補集'] = ('失為K', 格, None)
            st['已讀句序'].add(i)
            return True
        數文, 數位 = (m.group(1), m.start(1))
        格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '補集數', st['已用格'])
        物幹 = None
        for g_idx in range(2, len(m.groups()) + 1):
            gv = m.group(g_idx)
            if gv and gv.isalpha():
                物幹 = _幹(gv, 規)
                break
        st['補集'] = (型, 格, 物幹)
        last_idx = len(m.groups())
        if last_idx >= 4 and m.group(last_idx) and m.group(last_idx).isdigit():
            得文 = m.group(last_idx)
            得格 = _登數格(簿, i, m.start(last_idx), 得文, Fraction(得文), '續得數', st['已用格'])
            st['續得'].append((得格, None))
        st['已讀句序'].add(i)
        return True
    if 規['續得式']:
        m = 規['續得式'].match(t)
        if m:
            數文, 數位 = (m.group(1), m.start(1))
            物幹 = _幹(m.group(2), 規) if m.group(2) else None
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '續得數', st['已用格'])
            st['續得'].append((格, 物幹))
            st['已讀句序'].add(i)
            return True
    return False

def 全但與未留句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '全但與未留句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '全但與未留句：含模糊量詞'
    t = s.strip()
    if 規['但前式'] and 規['但前式'].match(t):
        _取狀態(讀者)['已讀句序'].add(i)
        return None
    句們 = getattr(讀者, '句們', None) or []

    def _同步至簿(讀者_: Any, 句序: int) -> None:
        st_ = _取狀態(讀者_)
        簿_ = 讀者_.簿
        主號, 物號 = (None, None)
        for f in 簿_.事實:
            if isinstance(f, tuple) and len(f) >= 6 and (f[0] == '量'):
                主號, 物號 = (f[3], f[4])
                break
        if not 主號 or not 物號:
            return
        if st_['補集'] is not None and (not st_.get('_已同步補')):
            補型, 補格, _ = st_['補集']
            if 補型 == '餘為K':
                現格 = _新未知(簿_)
                讀者_.t += 1
                簿_.事實.append(('量', f'S{句序}.1', 讀者_.t, 主號, 物號, 現格))
                失格 = _新未知(簿_)
                讀者_.t += 1
                簿_.事實.append(('加總', f'S{句序}.2', 讀者_.t, 現格, [失格, 補格]))
                讀者_.t += 1
                簿_.事實.append(('移轉', f'S{句序}.3', 讀者_.t, 主號, '外', 物號, 失格))
            else:
                讀者_.t += 1
                簿_.事實.append(('移轉', f'S{句序}.1', 讀者_.t, 主號, '外', 物號, 補格))
            st_['_已同步補'] = True
        已續 = st_.get('_已同步續', 0)
        for 得格, _ in st_['續得'][已續:]:
            讀者_.t += 1
            簿_.事實.append(('移轉', f'S{句序}.4', 讀者_.t, '外', 主號, 物號, 得格))
        st_['_已同步續'] = len(st_['續得'])
    if i > 0 and 規['但前式'] and 規['但後式'] and 規['但前式'].match((句們[i - 1] or '').strip()) and 規['但後式'].match(t):
        合句 = (句們[i - 1] or '').strip().rstrip('.') + 規['連接詞'] + t
        if _讀一敘述(讀者, i, 合句, 規):
            _同步至簿(讀者, i)
            return None
    if _讀一敘述(讀者, i, s, 規):
        _同步至簿(讀者, i)
        return None
    return '全但與未留句：非全但與未留句型'

def 全但與未留問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '全但與未留問：空問句'
    原文 = getattr(讀者, '原文', '') or 問句
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '全但與未留問：含模糊量詞'
    問型, 命中 = ('', None)
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型, 命中 = (型, m)
            break
    if 命中 is None:
        return '全但與未留問：非全但與未留問句'
    前句們 = (getattr(讀者, '句們', None) or [])[:-1]
    if not 前句們:
        return '全但與未留問：缺少前置敘述'
    讀者.全但未留 = _建空狀態()
    idx = 0
    while idx < len(前句們):
        cur = (前句們[idx] or '').strip()
        if idx + 1 < len(前句們) and 規['但前式'] and 規['但後式'] and 規['但前式'].match(cur) and 規['但後式'].match((前句們[idx + 1] or '').strip()):
            合句 = cur.rstrip('.') + 規['連接詞'] + (前句們[idx + 1] or '').strip()
            if _讀一敘述(讀者, idx + 1, 合句, 規):
                _取狀態(讀者)['已讀句序'].add(idx)
                idx += 2
                continue
        _讀一敘述(讀者, idx, cur, 規)
        idx += 1
    st = _取狀態(讀者)
    if st['初量'] is None or st['補集'] is None:
        return '全但與未留問：非全但或未留情境，不搶主線'
    for idx, s in enumerate(前句們):
        if re.search('\\d', s or '') and idx not in st['已讀句序']:
            return '全但與未留問：有未處理含數句，不猜'
    目標物 = _幹(命中.group(1), 規)
    初格, 初物 = st['初量']
    if 初物 != 目標物:
        return '全但與未留問：問句物品與初量不符'
    補型, 補格, 補物 = st['補集']
    if 補物 is not None and 補物 != 目標物:
        return '全但與未留問：補集物品不符'
    for _, w in st['續得']:
        if w is not None and w != 目標物:
            return '全但與未留問：續得物品不符'
    簿 = 讀者.簿
    簿.事實.clear()
    讀者.t = 0
    if isinstance(getattr(讀者, '未接', None), set):
        讀者.未接.clear()
    for 訊 in st['通報']:
        if hasattr(簿, '通報') and isinstance(簿.通報, list):
            簿.通報.append(訊)
    物號 = 簿.物號(目標物)
    主體 = 簿.人號('主體')
    外部 = 簿.人號('外')
    讀者.t += 1
    簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 主體, 物號, 初格))
    if 補型 == '餘為K':
        失格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 初格, [失格, 補格]))
        讀者.t += 1
        簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 主體, 外部, 物號, 失格))
    else:
        失格 = 補格
        讀者.t += 1
        簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 主體, 外部, 物號, 失格))
    for 得格, _ in st['續得']:
        讀者.t += 1
        簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 外部, 主體, 物號, 得格))
    if 問型 == '問失':
        簿.問 = 失格
        return None
    終格 = _新未知(簿)
    讀者.t += 1
    簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 主體, 物號, 終格))
    簿.問 = 終格
    return None
