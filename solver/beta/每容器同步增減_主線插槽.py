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
    p = _找檔案('每容器同步增減_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '數詞': {}, '不規則': {}, '切割式': None, '合寫式': None, '容器數式': None, '每容初量式': None, '每容事件們': [], '總體事件們': [], '問殼們': []}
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
            elif 組 == '子句切割':
                規['切割式'] = re.compile(項['正則'])
            elif 組 == '合寫容器句':
                規['合寫式'] = re.compile(項['正則'])
            elif 組 == '容器數句':
                規['容器數式'] = re.compile(項['正則'])
            elif 組 == '每容初量句':
                規['每容初量式'] = re.compile(項['正則'])
            elif 組 == '每容事件句':
                規['每容事件們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '總體事件句':
                規['總體事件們'].append((項['型'], re.compile(項['正則'])))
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

def _解數(文: str, 規: Dict[str, Any]) -> Optional[Fraction]:
    s = (文 or '').strip().lower()
    if s in 規['數詞']:
        return Fraction(規['數詞'][s])
    try:
        return Fraction(s)
    except Exception:
        return None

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

def _清舊率(簿: Any) -> None:
    簿.事實[:] = [f for f in 簿.事實 if not (isinstance(f, tuple) and f and (f[0] == '率'))]

def _建空狀態() -> Dict[str, Any]:
    return {'容器數': None, '每容初量': None, '多容器': False, '每容事件': [], '總體事件': [], '已讀句序': set(), '已用格': set()}

def _取狀態(讀者: Any) -> Dict[str, Any]:
    st = getattr(讀者, '每容器同步', None)
    if st is None:
        st = _建空狀態()
        讀者.每容器同步 = st
    return st

def _讀一子句(簿: Any, st: Dict[str, Any], i: int, 偏移: int, 子: str, 規: Dict[str, Any]) -> bool:
    t = (子 or '').strip()
    if not t:
        return False
    m = 規['合寫式'].match(t) if 規['合寫式'] else None
    if m:
        v1, v2 = (_解數(m.group(1), 規), _解數(m.group(3), 規))
        c1, w, c2 = (_幹(m.group(2), 規), _幹(m.group(4), 規), _幹(m.group(5), 規))
        if v1 is not None and v2 is not None and (c1 == c2):
            if st['容器數'] is not None and st['容器數'][1] != c1:
                st['多容器'] = True
            g1 = _登數格(簿, i, 偏移 + m.start(1), m.group(1), v1, '容器數', st['已用格'])
            g2 = _登數格(簿, i, 偏移 + m.start(3), m.group(3), v2, '每容初量', st['已用格'])
            st['容器數'] = (g1, c1)
            st['每容初量'] = (g2, c1, w)
            return True
    m = 規['容器數式'].match(t) if 規['容器數式'] else None
    if m:
        值 = _解數(m.group(1), 規)
        if 值 is not None:
            c = _幹(m.group(2), 規)
            if st['容器數'] is not None and st['容器數'][1] != c:
                st['多容器'] = True
            格 = _登數格(簿, i, 偏移 + m.start(1), m.group(1), 值, '容器數', st['已用格'])
            st['容器數'] = (格, c)
            return True
    m = 規['每容初量式'].match(t) if 規['每容初量式'] else None
    if m:
        值 = _解數(m.group(2), 規)
        if 值 is not None:
            c, w = (_幹(m.group(1), 規), _幹(m.group(3), 規))
            if st['每容初量'] is not None and st['每容初量'][1] != c:
                st['多容器'] = True
            格 = _登數格(簿, i, 偏移 + m.start(2), m.group(2), 值, '每容初量', st['已用格'])
            st['每容初量'] = (格, c, w)
            return True
    for 型, 式 in 規['每容事件們']:
        m = 式.match(t)
        if not m:
            continue
        if 型 in ('每容失', '每容得', '每容人得', '每容率得'):
            數文, 數位, 物文, 容文 = (m.group(1), m.start(1), m.group(2), m.group(3))
            向 = '失' if 型 == '每容失' else '得'
        else:
            容文, 數文, 數位, 物文 = (m.group(1), m.group(2), m.start(2), m.group(3))
            向 = '失' if 型 == '每容失主' else '得'
        值 = _解數(數文, 規)
        if 值 is not None:
            格 = _登數格(簿, i, 偏移 + 數位, 數文, 值, '每容事件', st['已用格'])
            st['每容事件'].append((向, 格, _幹(容文, 規), _幹(物文, 規)))
            _清舊率(簿)
            return True
    for 型, 式 in 規['總體事件們']:
        m = 式.match(t)
        if not m:
            continue
        值 = _解數(m.group(1), 規)
        if 值 is not None:
            向 = '失' if 型 == '總失' else '得'
            格 = _登數格(簿, i, 偏移 + m.start(1), m.group(1), 值, '總體事件', st['已用格'])
            st['總體事件'].append((向, 格, _幹(m.group(2), 規)))
            _清舊率(簿)
            return True
    return False

def _讀一敘述(讀者: Any, i: int, s: str, 規: Dict[str, Any]) -> bool:
    st = _取狀態(讀者)
    if i in st['已讀句序']:
        return True
    t = (s or '').strip()
    if not t:
        return False
    簿 = 讀者.簿
    if _讀一子句(簿, st, i, 0, t, 規):
        st['已讀句序'].add(i)
        return True
    if 規['切割式'] and 規['切割式'].search(t):
        段們 = 規['切割式'].split(t)
        if len(段們) >= 2:
            暫位 = 0
            全成 = True
            快照每 = list(st['每容事件'])
            快照總 = list(st['總體事件'])
            for 段 in 段們:
                if not _讀一子句(簿, st, i, 暫位, 段, 規):
                    全成 = False
                    break
                暫位 += len(段) + 5
            if 全成:
                st['已讀句序'].add(i)
                return True
            st['每容事件'] = 快照每
            st['總體事件'] = 快照總
    return False

def 每容器同步增減句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '每容器同步增減句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '每容器同步增減句：含模糊量詞'
    if _讀一敘述(讀者, i, s, 規):
        return None
    return '每容器同步增減句：非每容器同步增減句型'

def 每容器同步增減問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '每容器同步增減問：空問句'
    原文 = getattr(讀者, '原文', '') or 問句
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '每容器同步增減問：含模糊量詞'
    問型, 命中 = ('', None)
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型, 命中 = (型, m)
            break
    if 命中 is None:
        return '每容器同步增減問：非每容器同步增減問句'
    前句們 = (getattr(讀者, '句們', None) or [])[:-1]
    if not 前句們:
        return '每容器同步增減問：缺少前置敘述'
    讀者.每容器同步 = _建空狀態()
    for idx, s in enumerate(前句們):
        _讀一敘述(讀者, idx, s, 規)
    st = _取狀態(讀者)
    if st['多容器']:
        return '每容器同步增減問：多容器異質結構不接手'
    if st['容器數'] is None:
        return '每容器同步增減問：缺少容器數'
    if not st['每容事件'] and (not st['總體事件']):
        return '每容器同步增減問：沒有同步增減事件，不搶主線'
    if not st['每容事件'] and st['總體事件'] and all((向 == '得' for 向, _, _ in st['總體事件'])) and (問型 == '問餘剩'):
        return '每容器同步增減問：僅總體增加卻問剩餘，拒答'
    for idx, s in enumerate(前句們):
        if re.search('\\d', s or '') and idx not in st['已讀句序']:
            return '每容器同步增減問：有未處理含數句，不猜'
    容數格, 容幹 = st['容器數']
    目標物 = _幹(命中.group(1), 規)
    if st['每容初量'] is not None:
        初格, 初容幹, 初物幹 = st['每容初量']
        if 初容幹 != 容幹 or 初物幹 != 目標物:
            return '每容器同步增減問：初量容器或物品不符'
    else:
        初格 = None
    for 向, 格, 事容幹, 事物幹 in st['每容事件']:
        if 事容幹 != 容幹 or 事物幹 != 目標物:
            return '每容器同步增減問：每容事件容器或物品不符'
    for 向, 格, 事物幹 in st['總體事件']:
        if 事物幹 != 目標物:
            return '每容器同步增減問：總體事件物品不符'
    簿 = 讀者.簿
    簿.事實.clear()
    讀者.t = 0
    if isinstance(getattr(讀者, '未接', None), set):
        讀者.未接.clear()
    物號 = 簿.物號(目標物)
    單容 = 簿.人號('單容器')
    外部 = 簿.人號('外')
    總體 = 簿.人號('總體')
    if 問型 == '問失總':
        失每容 = [格 for 向, 格, _, _ in st['每容事件'] if 向 == '失']
        失總體 = [格 for 向, 格, _ in st['總體事件'] if 向 == '失']
        if not 失每容 and (not 失總體):
            return '每容器同步增減問：問失總但無減少事件'
        if 初格 is not None and 失每容:
            讀者.t += 1
            簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 單容, 物號, 初格))
            for 格 in 失每容:
                讀者.t += 1
                簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 單容, 外部, 物號, 格))
            單餘 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 單容, 物號, 單餘))
        各失項: List[str] = []
        for 格 in 失每容:
            乘格 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 乘格, 格, 物號, '倍', 容數格))
            各失項.append(乘格)
        各失項.extend(失總體)
        if len(各失項) == 1:
            簿.問 = 各失項[0]
        else:
            總失格 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總失格, 各失項))
            簿.問 = 總失格
        return None
    if 初格 is None:
        return '每容器同步增減問：問餘量但缺少每容初量'
    讀者.t += 1
    簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 單容, 物號, 初格))
    for 向, 格, _, _ in st['每容事件']:
        讀者.t += 1
        if 向 == '失':
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 單容, 外部, 物號, 格))
        else:
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 外部, 單容, 物號, 格))
    單餘格 = _新未知(簿)
    讀者.t += 1
    簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 單容, 物號, 單餘格))
    全容格 = _新未知(簿)
    讀者.t += 1
    簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 全容格, 單餘格, 物號, '倍', 容數格))
    if not st['總體事件']:
        簿.問 = 全容格
        return None
    讀者.t += 1
    簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 總體, 物號, 全容格))
    for 向, 格, _ in st['總體事件']:
        讀者.t += 1
        if 向 == '失':
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 總體, 外部, 物號, 格))
        else:
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 外部, 總體, 物號, 格))
    終格 = _新未知(簿)
    讀者.t += 1
    簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 總體, 物號, 終格))
    簿.問 = 終格
    return None
