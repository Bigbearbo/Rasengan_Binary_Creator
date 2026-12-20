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
    p = _找檔案('比例百分比與單句式_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '不規則': {}, '主句們': [], '問殼們': [], '單句們': []}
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
            elif 組 == '主句':
                規['主句們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '問殼':
                規['問殼們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '單句式':
                規['單句們'].append((項['型'], re.compile(項['正則'])))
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
    while (i, 位) in 簿.數格:
        位 += 1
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

def _建空狀態() -> Dict[str, Any]:
    return {'總量': None, '原價': None, '折扣百': None, '子類比': {}, '已讀句序': set(), '已用格': set()}

def _取狀態(讀者: Any) -> Dict[str, Any]:
    st = getattr(讀者, '比例百分', None)
    if st is None:
        st = _建空狀態()
        讀者.比例百分 = st
    return st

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
        if 型 in ('總量句', '原有總量'):
            g = _登數格(簿, i, m.start(1), m.group(1), Fraction(m.group(1)), '總量', st['已用格'])
            st['總量'] = (g, _幹(m.group(2), 規))
            st['已讀句序'].add(i)
            return True
        if 型 == '原價句':
            g = _登數格(簿, i, m.start(2), m.group(2), Fraction(m.group(2)), '原價', st['已用格'])
            st['原價'] = (g, _幹(m.group(1), 規))
            st['已讀句序'].add(i)
            return True
        if 型 == '折扣句':
            g = _登數格(簿, i, m.start(1), m.group(1), Fraction(m.group(1)), '折扣百', st['已用格'])
            st['折扣百'] = g
            st['已讀句序'].add(i)
            return True
        if 型 == '百分子類':
            g = _登數格(簿, i, m.start(1), m.group(1), Fraction(m.group(1)), '子百分', st['已用格'])
            st['子類比'][_幹(m.group(2), 規)] = ('百', g, '')
            st['已讀句序'].add(i)
            return True
        if 型 == '分數子類':
            num_s, den_s = m.group(1).split('/')
            _併 = False
            try:
                import 每句出事實 as _M
                _併 = len(_M._數們('3/8')) == 1
            except Exception:
                _併 = False
            if _併:
                gn = _登數格(簿, i, m.start(1), m.group(1), Fraction(m.group(1)), '子分子', st['已用格'])
                gd = 簿.新量名('q')
                簿.量名[gd] = Fraction(1)
            else:
                gn = _登數格(簿, i, m.start(1), num_s, Fraction(num_s), '子分子', st['已用格'])
                gd = _登數格(簿, i, m.start(1) + len(num_s) + 1, den_s, Fraction(den_s), '子分母', st['已用格'])
            st['子類比'][_幹(m.group(2), 規)] = ('分', gn, gd)
            st['已讀句序'].add(i)
            return True
    return False

def 比例百分比句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '比例百分句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '比例百分句：含模糊量詞'
    if _讀一敘述(讀者, i, s, 規):
        return None
    return '比例百分句：非比例百分句型'

def 比例百分比問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '比例百分問：空問句'
    原文 = getattr(讀者, '原文', '') or 問句
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '比例百分問：含模糊量詞'
    問型, 命中 = ('', None)
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型, 命中 = (型, m)
            break
    if 命中 is None:
        return '比例百分問：非比例百分問句'
    前句們 = (getattr(讀者, '句們', None) or [])[:-1]
    if not 前句們:
        return '比例百分問：缺少前置敘述'
    讀者.比例百分 = _建空狀態()
    for idx, s in enumerate(前句們):
        _讀一敘述(讀者, idx, s, 規)
    st = _取狀態(讀者)
    for idx, s in enumerate(前句們):
        if re.search('\\d', s or '') and idx not in st['已讀句序']:
            return '比例百分問：有未處理含數句，不猜'
    簿 = 讀者.簿

    def _備簿() -> str:
        簿.事實.clear()
        讀者.t = 0
        if isinstance(getattr(讀者, '未接', None), set):
            讀者.未接.clear()
        物號 = 簿.物號('數')
        簿.物註[物號] = '可分'
        return 物號
    if 問型 in ('問折後價', '問折扣額'):
        if not st['原價'] or not st['折扣百']:
            return '比例百分問：缺原價或折扣'
        if 問型 == '問折後價' and _幹(命中.group(1), 規) != st['原價'][1]:
            return '比例百分問：品名不符'
        物號 = _備簿()
        百格 = _新常數(簿, Fraction(100))
        率格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, st['折扣百'], 百格, 物號, '倍', 率格))
        折額 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 折額, st['原價'][0], 物號, '倍', 率格))
        if 問型 == '問折扣額':
            簿.問 = 折額
            return None
        現價 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, st['原價'][0], [現價, 折額]))
        簿.問 = 現價
        return None
    if 問型 == '問子類數':
        子 = _幹(命中.group(1), 規)
        if not st['總量'] or 子 not in st['子類比']:
            return '比例百分問：缺總量或子類比'
        物號 = _備簿()
        類, g1, g2 = st['子類比'][子]
        if 類 == '百':
            百格 = _新常數(簿, Fraction(100))
            率格 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g1, 百格, 物號, '倍', 率格))
        else:
            率格 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g1, g2, 物號, '倍', 率格))
        子數 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 子數, st['總量'][0], 物號, '倍', 率格))
        簿.問 = 子數
        return None
    return '比例百分問：未支援問型'

def 單句比例算式解(題文: str, 主線模組: Any, 模擬模組: Any) -> Optional[str]:
    規 = _載入規則()
    t = (題文 or '').strip()
    if not t:
        return None
    if 規['模糊式'] and 規['模糊式'].search(t):
        return None
    型別, 命中 = ('', None)
    for 型, 式 in 規['單句們']:
        m = 式.match(t)
        if m:
            型別, 命中 = (型, m)
            break
    if 命中 is None:
        return None
    讀者 = 主線模組._讀者()
    簿 = 讀者.簿
    物號 = 簿.物號('數')
    簿.物註[物號] = '可分'
    步 = 0

    def _加常(值: Fraction) -> str:
        名 = 簿.新量名('q')
        簿.量名[名] = 值
        return 名

    def _加未() -> str:
        名 = 簿.新量名('q')
        簿.量名[名] = None
        return 名
    try:
        if 型別 == '百分之一':
            g_p = _加常(Fraction(命中.group(1)))
            g_tot = _加常(Fraction(命中.group(2)))
            g_100 = _加常(Fraction(100))
            g_r = _加未()
            步 += 1
            簿.事實.append(('比較', f'S0.{步}', 步, g_p, g_100, 物號, '倍', g_r))
            g_ans = _加未()
            步 += 1
            簿.事實.append(('比較', f'S0.{步}', 步, g_ans, g_tot, 物號, '倍', g_r))
            簿.問 = g_ans
        elif 型別 == '分數之一':
            g_f = _加常(Fraction(命中.group(1)))
            g_tot = _加常(Fraction(命中.group(2)))
            g_ans = _加未()
            步 += 1
            簿.事實.append(('比較', f'S0.{步}', 步, g_ans, g_tot, 物號, '倍', g_f))
            簿.問 = g_ans
        elif 型別 in ('占幾百分一', '占幾百分二'):
            if 型別 == '占幾百分一':
                g_tot = _加常(Fraction(命中.group(1)))
                g_part = _加常(Fraction(命中.group(2)))
            else:
                g_part = _加常(Fraction(命中.group(1)))
                g_tot = _加常(Fraction(命中.group(2)))
            if 簿.量名[g_tot] == 0:
                return None
            g_r = _加未()
            步 += 1
            簿.事實.append(('比較', f'S0.{步}', 步, g_part, g_tot, 物號, '倍', g_r))
            g_100 = _加常(Fraction(100))
            g_ans = _加未()
            步 += 1
            簿.事實.append(('比較', f'S0.{步}', 步, g_ans, g_r, 物號, '倍', g_100))
            簿.問 = g_ans
        elif 型別 == '轉分數':
            g_v = _加常(Fraction(命中.group(1)))
            簿.問 = g_v
        elif 型別 == '轉百分':
            g_v = _加常(Fraction(命中.group(1)))
            g_100 = _加常(Fraction(100))
            g_ans = _加未()
            步 += 1
            簿.事實.append(('比較', f'S0.{步}', 步, g_ans, g_v, 物號, '倍', g_100))
            簿.問 = g_ans
        elif 型別 in ('雙數和詞', '雙數加'):
            g1 = _加常(Fraction(命中.group(1)))
            g2 = _加常(Fraction(命中.group(2)))
            g_ans = _加未()
            步 += 1
            簿.事實.append(('加總', f'S0.{步}', 步, g_ans, [g1, g2]))
            簿.問 = g_ans
        elif 型別 == '雙數減':
            g1 = _加常(Fraction(命中.group(1)))
            g2 = _加常(Fraction(命中.group(2)))
            g_ans = _加未()
            步 += 1
            簿.事實.append(('加總', f'S0.{步}', 步, g1, [g2, g_ans]))
            簿.問 = g_ans
        elif 型別 in ('雙數積詞', '雙數乘'):
            g1 = _加常(Fraction(命中.group(1)))
            g2 = _加常(Fraction(命中.group(2)))
            g_ans = _加未()
            步 += 1
            簿.事實.append(('比較', f'S0.{步}', 步, g_ans, g1, 物號, '倍', g2))
            簿.問 = g_ans
        elif 型別 == '雙數除':
            g1 = _加常(Fraction(命中.group(1)))
            g2 = _加常(Fraction(命中.group(2)))
            if 簿.量名[g2] == 0:
                return None
            g_ans = _加未()
            步 += 1
            簿.事實.append(('比較', f'S0.{步}', 步, g1, g2, 物號, '倍', g_ans))
            簿.問 = g_ans
        else:
            return None
        _, 表 = 簿.輸出(None)
        res = 模擬模組.模擬(表)
        if not res or res[0].get('判') != '答':
            return None
        return str(res[0].get('值'))
    except Exception:
        return None
