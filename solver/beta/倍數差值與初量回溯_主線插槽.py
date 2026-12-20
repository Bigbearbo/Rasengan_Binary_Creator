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
    p = _找檔案('倍數差值與初量回溯_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '不規則': {}, '水果表': set(), '買動': set(), '吃動': set(), '模糊詞': set(), '學生總詞': set(), '學生組詞': set(), '主句們': [], '問殼們': []}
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
            elif 組 in ('水果表', '買動', '吃動', '模糊詞', '學生總詞', '學生組詞'):
                規[組] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '主句':
                規['主句們'].append((項['型'], re.compile(項['正則'])))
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

def _新常數(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _建空狀態() -> Dict[str, Any]:
    return {'人初': {}, '事件': [], '轉移': [], '被動': {}, '機構總': None, '分組': {}, '色物': {}, '籃物': {}, '有原本標記': False, '已讀句序': set(), '已用格': set()}

def _取狀態(讀者: Any) -> Dict[str, Any]:
    st = getattr(讀者, '倍數初量', None)
    if st is None:
        st = _建空狀態()
        讀者.倍數初量 = st
    return st

def _問句屬本模組(讀者: Any, 規: Dict[str, Any]) -> bool:
    句們 = getattr(讀者, '句們', None) or []
    if not 句們:
        return False
    問 = (句們[-1] or '').strip()
    return any((式.match(問) for _, 式 in 規['問殼們']))

def _讀一敘述(讀者: Any, i: int, s: str, 規: Dict[str, Any]) -> bool:
    st = _取狀態(讀者)
    if i in st['已讀句序']:
        return True
    t = (s or '').strip()
    if not t:
        return False
    簿 = 讀者.簿
    for 型, 式 in 規['主句們']:
        m = 式.match(t)
        if not m:
            continue
        if 型 == '雙人並有':
            p1, n1, w1 = (m.group(1).strip().lower(), m.group(2).strip().lower(), _幹(m.group(3), 規))
            p2, n2, w2 = (m.group(4).strip().lower(), m.group(5).strip().lower(), _幹(m.group(6), 規))
            g1 = None if n1 in 規['模糊詞'] else _登數格(簿, i, m.start(2), m.group(2), Fraction(n1), '人初量', st['已用格'])
            g2 = None if n2 in 規['模糊詞'] else _登數格(簿, i, m.start(5), m.group(5), Fraction(n2), '人初量', st['已用格'])
            st['人初'][p1] = (g1, w1)
            st['人初'][p2] = (g2, w2)
            st['已讀句序'].add(i)
            return True
        if 型 == '單人初有':
            p1, n1, w1 = (m.group(1).strip().lower(), m.group(2).strip().lower(), _幹(m.group(3), 規))
            g1 = None if n1 in 規['模糊詞'] else _登數格(簿, i, m.start(2), m.group(2), Fraction(n1), '人初量', st['已用格'])
            st['人初'][p1] = (g1, w1)
            st['已讀句序'].add(i)
            return True
        if 型 == '單人買吃':
            動 = m.group(1).strip().lower()
            數文, 物幹 = (m.group(2).strip().lower(), _幹(m.group(3), 規))
            類 = '買' if 動 in 規['買動'] else '吃' if 動 in 規['吃動'] else '失'
            if 數文 in 規['模糊詞']:
                st['事件'].append((類, None, 物幹))
            else:
                g = _登數格(簿, i, m.start(2), m.group(2), Fraction(數文), '事件數', st['已用格'])
                st['事件'].append((類, g, 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '轉移事件':
            p1, 數文, w1, p2 = (m.group(1).strip().lower(), m.group(2).strip().lower(), _幹(m.group(3), 規), m.group(4).strip().lower())
            g = None if 數文 in 規['模糊詞'] else _登數格(簿, i, m.start(2), m.group(2), Fraction(數文), '轉移數', st['已用格'])
            st['轉移'].append((p1, g, w1, p2))
            st['已讀句序'].add(i)
            return True
        if 型 == '機構總量':
            n1, w1 = (m.group(1), _幹(m.group(2), 規))
            g1 = _登數格(簿, i, m.start(1), n1, Fraction(n1), '機構總量', st['已用格'])
            st['機構總'] = (g1, w1)
            st['已讀句序'].add(i)
            return True
        if 型 == '容器雙色物':
            n1, c1, w1 = (m.group(1).strip().lower(), m.group(2).strip().lower(), _幹(m.group(3), 規))
            n2, c2, w2 = (m.group(4).strip().lower(), m.group(5).strip().lower(), _幹(m.group(6), 規))
            g1 = None if n1 in 規['模糊詞'] else _登數格(簿, i, m.start(1), m.group(1), Fraction(n1), '色物數', st['已用格'])
            g2 = None if n2 in 規['模糊詞'] else _登數格(簿, i, m.start(4), m.group(4), Fraction(n2), '色物數', st['已用格'])
            st['色物'][c1, w1] = g1
            st['色物'][c2, w2] = g2
            st['已讀句序'].add(i)
            return True
        if 型 == '場所雙組':
            n1, w1 = (m.group(1).strip().lower(), _幹(m.group(2), 規))
            n2, w2 = (m.group(3).strip().lower(), _幹(m.group(4), 規))
            g1 = None if n1 in 規['模糊詞'] else _登數格(簿, i, m.start(1), m.group(1), Fraction(n1), '分組數', st['已用格'])
            g2 = None if n2 in 規['模糊詞'] else _登數格(簿, i, m.start(3), m.group(3), Fraction(n2), '分組數', st['已用格'])
            st['分組'][w1] = g1
            st['分組'][w2] = g2
            st['已讀句序'].add(i)
            return True
        if 型 == '機構單組':
            n1, w1 = (m.group(1).strip().lower(), _幹(m.group(2), 規))
            g1 = None if n1 in 規['模糊詞'] else _登數格(簿, i, m.start(1), m.group(1), Fraction(n1), '分組數', st['已用格'])
            st['分組'][w1] = g1
            st['已讀句序'].add(i)
            return True
        if 型 == '籃內三物':
            for gi, wi in ((1, 2), (3, 4), (5, 6)):
                nv, wv = (m.group(gi).strip().lower(), _幹(m.group(wi), 規))
                gv = None if nv in 規['模糊詞'] else _登數格(簿, i, m.start(gi), m.group(gi), Fraction(nv), '籃物數', st['已用格'])
                st['籃物'][wv] = gv
            st['已讀句序'].add(i)
            return True
        if 型 == '被動事件':
            nv, wv, 動 = (m.group(1).strip().lower(), _幹(m.group(2), 規), m.group(3).strip().lower())
            gv = None if nv in 規['模糊詞'] else _登數格(簿, i, m.start(1), m.group(1), Fraction(nv), '被動數', st['已用格'])
            st['被動'][wv, 動] = gv
            st['已讀句序'].add(i)
            return True
        if 型 == '原本標記':
            st['有原本標記'] = True
            st['已讀句序'].add(i)
            return True
    return False

def 倍數初量句(讀者: Any, i: int, s: str) -> Optional[str]:
    if 'returned' in (s or '').lower():
        return '倍數初量：歸還事件不吞'
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '倍數初量句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '倍數初量句：含模糊量詞'
    詞們 = {x.lower() for x in re.findall('[A-Za-z]+', s)}
    if 詞們 & 規['模糊詞'] and (not _問句屬本模組(讀者, 規)):
        return '倍數初量句：含模糊詞且非本模組問句'
    if _讀一敘述(讀者, i, s, 規):
        return None
    return '倍數初量句：非倍數初量句型'

def 倍數初量問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '倍數初量問：空問句'
    原文 = getattr(讀者, '原文', '') or 問句
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '倍數初量問：含模糊量詞'
    問型, 命中 = ('', None)
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型, 命中 = (型, m)
            break
    if 命中 is None:
        return '倍數初量問：非倍數初量問句'
    前句們 = (getattr(讀者, '句們', None) or [])[:-1]
    if not 前句們:
        return '倍數初量問：缺少前置敘述'
    讀者.倍數初量 = _建空狀態()
    for idx, s in enumerate(前句們):
        _讀一敘述(讀者, idx, s, 規)
    st = _取狀態(讀者)
    for idx, s in enumerate(前句們):
        if re.search('\\d', s or '') and idx not in st['已讀句序']:
            return '倍數初量問：有未處理含數句，不猜'
    簿 = 讀者.簿

    def _備簿(可分: bool=True) -> str:
        簿.事實.clear()
        讀者.t = 0
        if isinstance(getattr(讀者, '未接', None), set):
            讀者.未接.clear()
        物號 = 簿.物號('數')
        if 可分:
            簿.物註[物號] = '可分'
        return 物號
    if 問型 == '問幾倍雙人':
        物 = _幹(命中.group(1), 規)
        p1, p2 = (命中.group(2).strip().lower(), 命中.group(3).strip().lower())
        if p1 not in st['人初'] or p2 not in st['人初']:
            return '倍數初量問：雙人缺初量'
        g1, w1 = st['人初'][p1]
        g2, w2 = st['人初'][p2]
        if w1 != 物 or w2 != 物 or g1 is None or (g2 is None):
            return '倍數初量問：物品不符或量模糊'
        if st['轉移'] and (not st['有原本標記']):
            return '倍數初量問：有轉移非原本問'
        物號 = _備簿(True)
        倍格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g1, g2, 物號, '倍', 倍格))
        簿.問 = 倍格
        return None
    if 問型 == '問雙色倍':
        c1, w1 = (命中.group(1).strip().lower(), _幹(命中.group(2), 規))
        c2, w2 = (命中.group(3).strip().lower(), _幹(命中.group(4), 規))
        g1, g2 = (st['色物'].get((c1, w1)), st['色物'].get((c2, w2)))
        if not g1 or not g2:
            return '倍數初量問：缺雙色量'
        物號 = _備簿(True)
        倍格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g1, g2, 物號, '倍', 倍格))
        簿.問 = 倍格
        return None
    if 問型 == '問色佔比':
        物, 色 = (_幹(命中.group(1), 規), 命中.group(2).strip().lower())
        同物 = [g for (_, w), g in st['色物'].items() if w == 物]
        標 = st['色物'].get((色, 物))
        if not 標 or not 同物 or any((g is None for g in 同物)):
            return '倍數初量問：缺色物或有模糊'
        物號 = _備簿(True)
        總格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總格, 同物))
        比格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 標, 總格, 物號, '倍', 比格))
        簿.問 = 比格
        return None
    if 問型 == '問組勝出':
        w1, w2 = (_幹(命中.group(1), 規), _幹(命中.group(2), 規))
        g1, g2 = (st['分組'].get(w1), st['分組'].get(w2))
        if not g1 or not g2:
            return '倍數初量問：缺兩組量'
        _備簿(False)
        差格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, g1, [g2, 差格]))
        簿.問 = 差格
        return None
    if 問型 == '問組幾倍':
        w1, w2 = (_幹(命中.group(1), 規), _幹(命中.group(2), 規))
        g1, g2 = (st['分組'].get(w1), st['分組'].get(w2))
        if not g1 or not g2:
            return '倍數初量問：缺兩組量'
        物號 = _備簿(True)
        倍格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g1, g2, 物號, '倍', 倍格))
        簿.問 = 倍格
        return None
    if 問型 == '問雙物合計':
        w1, w2 = (_幹(命中.group(1), 規), _幹(命中.group(2), 規))
        格們 = [g for g, w in st['人初'].values() if w in (w1, w2) and g is not None]
        if len(格們) < 2:
            return '倍數初量問：雙物合計缺項'
        _備簿(False)
        總格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總格, 格們))
        簿.問 = 總格
        return None
    if 問型 == '問雙人轉移總':
        物 = _幹(命中.group(1), 規)
        p1, p2 = (命中.group(2).strip().lower(), 命中.group(3).strip().lower())
        if p1 not in st['人初'] or p2 not in st['人初']:
            return '倍數初量問：雙人缺初量'
        g1, w1 = st['人初'][p1]
        g2, w2 = st['人初'][p2]
        if w1 != 物 or w2 != 物 or g1 is None or (g2 is None):
            return '倍數初量問：物品不符或初量模糊'
        for 給, _, tw, 受 in st['轉移']:
            if tw != 物 or 給 not in (p1, p2) or 受 not in (p1, p2):
                return '倍數初量問：非內部轉移'
        _備簿(False)
        總格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總格, [g1, g2]))
        簿.問 = 總格
        return None
    if 問型 == '問原本':
        物 = _幹(命中.group(1), 規)
        人 = (命中.group(2) or '').strip().lower()
        if 人:
            if 人 not in st['人初'] or st['人初'][人][1] != 物 or st['人初'][人][0] is None:
                return '倍數初量問：回溯對象或物品不符'
            g1 = st['人初'][人][0]
        else:
            if not st['機構總'] or st['機構總'][1] != 物:
                return '倍數初量問：回溯機構初量不符'
            g1 = st['機構總'][0]
        _備簿(False)
        簿.問 = g1
        return None
    if 問型 == '問買量':
        物 = _幹(命中.group(1), 規)
        候 = [g for _, g, w in st['事件'] if w == 物 and g is not None]
        if len(候) != 1:
            return '倍數初量問：無明確事件量'
        _備簿(False)
        簿.問 = 候[0]
        return None
    if 問型 in ('問餘比吃倍', '問餘比吃多', '問吃佔比'):
        物 = _幹(命中.group(1), 規)
        if len(st['人初']) != 1 or len(st['事件']) != 1:
            return '倍數初量問：非單人初量加單事件'
        初格, 初物 = next(iter(st['人初'].values()))
        _, 吃格, 事物 = st['事件'][0]
        if 初物 != 物 or 事物 != 物 or 初格 is None or (吃格 is None):
            return '倍數初量問：物品不符或吃量模糊'
        物號 = _備簿(True)
        if 問型 == '問吃佔比':
            比格 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 吃格, 初格, 物號, '倍', 比格))
            簿.問 = 比格
            return None
        餘格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 初格, [餘格, 吃格]))
        if 問型 == '問餘比吃倍':
            倍格 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 餘格, 吃格, 物號, '倍', 倍格))
            簿.問 = 倍格
            return None
        差格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 餘格, [吃格, 差格]))
        簿.問 = 差格
        return None
    if 問型 == '問原物百分':
        物, 動 = (_幹(命中.group(1), 規), 命中.group(2).strip().lower())
        g_ev = st['被動'].get((物, 動))
        if not st['機構總'] or st['機構總'][1] != 物 or g_ev is None:
            return '倍數初量問：缺機構原量或被動事件量'
        物號 = _備簿(True)
        比格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g_ev, st['機構總'][0], 物號, '倍', 比格))
        百格 = _新常數(簿, Fraction(100))
        百分格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 百分格, 比格, 物號, '倍', 百格))
        簿.問 = 百分格
        return None
    if 問型 == '問雙被動差':
        物 = _幹(命中.group(1), 規)
        d1, d2 = (命中.group(2).strip().lower(), 命中.group(3).strip().lower())
        g1, g2 = (st['被動'].get((物, d1)), st['被動'].get((物, d2)))
        if not g1 or not g2:
            return '倍數初量問：缺兩被動事件量'
        _備簿(False)
        差格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, g1, [g2, 差格]))
        簿.問 = 差格
        return None
    if 問型 == '問其餘人數':
        總物 = _幹(命中.group(1), 規)
        if not st['機構總'] or st['機構總'][1] != 總物 or (not st['分組']):
            return '倍數初量問：缺機構總量或分組'
        if any((g is None for g in st['分組'].values())):
            return '倍數初量問：分組含模糊量'
        _備簿(False)
        其餘 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, st['機構總'][0], list(st['分組'].values()) + [其餘]))
        簿.問 = 其餘
        return None
    if 問型 == '問兩組總數':
        w1, w2 = (_幹(命中.group(1), 規), _幹(命中.group(2), 規))
        g1, g2 = (st['分組'].get(w1), st['分組'].get(w2))
        if not g1 or not g2:
            return '倍數初量問：缺兩組明確數'
        _備簿(False)
        總格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總格, [g1, g2]))
        簿.問 = 總格
        return None
    if 問型 == '問兩組差':
        w1, w2 = (_幹(命中.group(1), 規), _幹(命中.group(2), 規))
        if (w1 in 規['水果表']) != (w2 in 規['水果表']):
            return '倍數初量問：水果與非水果不比'
        g1, g2 = (st['分組'].get(w1), st['分組'].get(w2))
        if not g1 or not g2:
            return '倍數初量問：缺兩組數'
        _備簿(False)
        差格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, g1, [g2, 差格]))
        簿.問 = 差格
        return None
    if 問型 == '問兩物差':
        w1, w2 = (_幹(命中.group(1), 規), _幹(命中.group(2), 規))
        if w1 not in 規['水果表'] or w2 not in 規['水果表']:
            return '倍數初量問：非同類水果不比'
        g1, g2 = (st['籃物'].get(w1), st['籃物'].get(w2))
        if not g1 or not g2:
            return '倍數初量問：缺兩水果數'
        _備簿(False)
        差格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, g1, [g2, 差格]))
        簿.問 = 差格
        return None
    if 問型 == '問組百分比':
        總物, 組物 = (_幹(命中.group(1), 規), _幹(命中.group(2), 規))
        組格 = st['分組'].get(組物)
        if not 組格:
            return '倍數初量問：缺組量'
        物號 = _備簿(True)
        if st['機構總'] and st['機構總'][1] == 總物:
            總格 = st['機構總'][0]
        elif 總物 in 規['學生總詞'] and set(st['分組'].keys()).issubset(規['學生組詞']) and (len(st['分組']) == 2) and all((v is not None for v in st['分組'].values())):
            總格 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總格, list(st['分組'].values())))
        else:
            return '倍數初量問：缺總量或總組不符'
        比格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 組格, 總格, 物號, '倍', 比格))
        百格 = _新常數(簿, Fraction(100))
        百分格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 百分格, 比格, 物號, '倍', 百格))
        簿.問 = 百分格
        return None
    if 問型 == '問單組數':
        組物 = _幹(命中.group(1), 規)
        if not st['分組'].get(組物):
            return '倍數初量問：缺單組數'
        _備簿(False)
        簿.問 = st['分組'][組物]
        return None
    if 問型 == '問水果總數':
        if any((g is None for w, g in st['籃物'].items() if w in 規['水果表'])):
            return '倍數初量問：籃內水果含模糊量'
        果格 = [g for w, g in st['籃物'].items() if w in 規['水果表'] and g is not None]
        if not 果格:
            return '倍數初量問：籃內無水果'
        _備簿(False)
        總格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總格, 果格))
        簿.問 = 總格
        return None
    if 問型 == '問水果佔比':
        標果 = _幹(命中.group(1), 規)
        if any((g is None for w, g in st['籃物'].items() if w in 規['水果表'])):
            return '倍數初量問：籃內水果含模糊量'
        果格 = [g for w, g in st['籃物'].items() if w in 規['水果表'] and g is not None]
        if 標果 not in st['籃物'] or st['籃物'][標果] is None or (not 果格):
            return '倍數初量問：缺水果數'
        物號 = _備簿(True)
        果總 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 果總, 果格))
        比格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, st['籃物'][標果], 果總, 物號, '倍', 比格))
        簿.問 = 比格
        return None
    if 問型 == '問籃單物':
        物 = _幹(命中.group(1), 規)
        if not st['籃物'].get(物):
            return '倍數初量問：籃內缺該物'
        _備簿(False)
        簿.問 = st['籃物'][物]
        return None
    return '倍數初量問：未支援問型'
