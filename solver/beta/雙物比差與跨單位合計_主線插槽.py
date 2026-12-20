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
    p = _找檔案('雙物比差與跨單位合計_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '加詞': set(), '減詞': set(), '單位表': {}, '句型們': [], '問殼們': []}
    if p is not None:
        for 行 in p.read_text(encoding='utf-8').splitlines():
            行 = 行.strip()
            if not 行:
                continue
            項 = json.loads(行)
            組 = 項.get('組別')
            if 組 == '模糊量詞':
                規['模糊式'] = re.compile(項['正則'])
            elif 組 == '尾規':
                規['尾規'] = 項.get('規則') or []
            elif 組 == '不規則複數':
                規['不規則'] = {k.lower(): v.lower() for k, v in (項.get('對照') or {}).items()}
            elif 組 == '方向詞':
                規['加詞'] = {x.lower() for x in 項.get('加') or []}
                規['減詞'] = {x.lower() for x in 項.get('減') or []}
            elif 組 == '單位換算':
                規['單位表'] = {k.lower(): (v[0], Fraction(v[1])) for k, v in (項.get('表') or {}).items()}
            elif 組 == '句型':
                規['句型們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '問殼':
                規['問殼們'].append((項['型'], re.compile(項['正則'])))
    _快取規則 = 規
    return 規

def _幹(w: str, 規: Dict[str, Any]) -> str:
    w = (w or '').strip().lower()
    if w in 規['不規則']:
        return 規['不規則'][w]
    for 尾, 切, 補 in 規['尾規']:
        if len(w) > 切 + 1 and w.endswith(尾):
            if 尾 == 's' and len(w) >= 2 and (w[-2] == 's'):
                continue
            return w[:-切] + 補
    return w

def _單位資訊(單位詞: str, 規: Dict[str, Any]) -> Tuple[str, Fraction]:
    u = (單位詞 or '').strip().lower()
    if u in 規['單位表']:
        return 規['單位表'][u]
    return ('個_' + _幹(u, 規), Fraction(1))

def _取或建量格(簿: Any, i: int, 位: int, 文: str, 值: Fraction, 角色: str, 已用格: Set[str]) -> str:
    for (si, sp), c in 簿.數格.items():
        g0 = c.get('格')
        if si == i and abs(sp - 位) <= 2 and g0 and (g0 not in 已用格):
            已用格.add(g0)
            if '@' not in g0 and g0 in 簿.量名 and (簿.量名.get(g0) == 值):
                return g0
            名 = 簿.新量名('q')
            簿.量名[名] = 值
            return 名
    名 = 簿.新量名('q')
    簿.量名[名] = 值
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

def _換成基準(簿: Any, t: int, 格: str, 倍率: Fraction, 物號: str) -> str:
    if 倍率 == Fraction(1):
        return 格
    基格 = _新未知(簿)
    倍格 = _新常數(簿, 倍率)
    編 = f'U.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 基格, 格, 物號, '倍', 倍格))
    return 基格

def _基準換目標(簿: Any, t: int, 基格: str, 倍率: Fraction, 物號: str) -> str:
    if 倍率 == Fraction(1):
        return 基格
    目格 = _新未知(簿)
    倍格 = _新常數(簿, 倍率)
    編 = f'U.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 基格, 目格, 物號, '倍', 倍格))
    return 目格

def _讀一題(讀者: Any, 規: Dict[str, Any]) -> Tuple[Optional[List[Dict[str, Any]]], Optional[str]]:
    句們 = getattr(讀者, '句們', []) or []
    簿 = 讀者.簿
    t = getattr(讀者, 't', 0)
    已用格: Set[str] = set()
    物列: List[Dict[str, Any]] = []
    物號 = 簿.物號('量')
    簿.物註[物號] = '可分'
    for i, s in enumerate(句們[:-1]):
        s_clean = (s or '').strip()
        if not s_clean:
            continue
        if 規['模糊式'] and 規['模糊式'].search(s_clean):
            return (None, '雙物比差：含模糊量詞')
        命中 = False
        for 型, 式 in 規['句型們']:
            m = 式.match(s_clean)
            if not m:
                continue
            命中 = True
            if 型 == '物量':
                物 = _幹(m.group(1), 規)
                數文 = m.group(2)
                單位詞 = m.group(3).lower()
                量綱, 倍率 = _單位資訊(單位詞, 規)
                數格 = _取或建量格(簿, i, m.start(2), 數文, Fraction(數文), '物量', 已用格)
                基格 = _換成基準(簿, t, 數格, 倍率, 物號)
                物列.append({'物': 物, '量綱': 量綱, '倍率': 倍率, '原格': 數格, '基格': 基格})
            elif 型 == '物比差':
                if not 物列:
                    return (None, '雙物比差：比差句前無基準物')
                物 = _幹(m.group(1), 規)
                數文 = m.group(2)
                單位詞 = m.group(3).lower()
                方向 = m.group(4).lower()
                量綱, 倍率 = _單位資訊(單位詞, 規)
                前 = 物列[-1]
                if 前['量綱'] != 量綱:
                    return (None, '雙物比差：比差單位量綱不一致')
                差原格 = _取或建量格(簿, i, m.start(2), 數文, Fraction(數文), '比差量', 已用格)
                差基格 = _換成基準(簿, t, 差原格, 倍率, 物號)
                新基格 = _新未知(簿)
                編 = f'D.{len(簿.事實) + 1}'
                if 方向 in 規['加詞']:
                    簿.事實.append(('比較', 編, t, 新基格, 前['基格'], 物號, '差', 差基格))
                elif 方向 in 規['減詞']:
                    簿.事實.append(('比較', 編, t, 前['基格'], 新基格, 物號, '差', 差基格))
                else:
                    return (None, '雙物比差：未知方向詞')
                物列.append({'物': 物, '量綱': 量綱, '倍率': 倍率, '原格': None, '基格': 新基格})
            break
        if not 命中:
            return (None, '雙物比差：含非本模組句型')
    if not 物列:
        return (None, '雙物比差：無物量紀錄')
    return (物列, None)

def 雙物比差句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if not 句們:
        return '雙物比差句：無問句'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '雙物比差句：問句不屬本模組'
    s_clean = (s or '').strip()
    if 規['模糊式'] and 規['模糊式'].search(s_clean):
        return '雙物比差句：含模糊量詞'
    for 型, 式 in 規['句型們']:
        m = 式.match(s_clean)
        if m:
            簿 = 讀者.簿
            數文 = m.group(2)
            位 = m.start(2)
            名 = 簿.新量名('q')
            簿.量名[名] = Fraction(數文)
            while (i, 位) in 簿.數格:
                位 += 1
            簿.數格[i, 位] = {'格': 名, '值': Fraction(數文), '文': 數文, '主': '', '物': '數', '角色': 型}
            return None
    return '雙物比差句：未對上句型'

def 雙物比差問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    問 = (問句 or '').strip()
    if not 問:
        return '雙物比差問：空問句'
    命中型 = None
    m_hit = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            命中型 = 型
            m_hit = m
            break
    if not 命中型 or m_hit is None:
        return '雙物比差問：非支援問殼'
    物列, 錯 = _讀一題(讀者, 規)
    if 錯 or not 物列:
        return 錯 or '雙物比差問：無法讀題'
    簿 = 讀者.簿
    t = getattr(讀者, 't', 0)
    物號 = 簿.物號('量')
    簿.物註[物號] = '可分'
    量綱集 = {x['量綱'] for x in 物列}
    if len(量綱集) != 1:
        return '雙物比差問：各物量綱不一致'
    唯一量綱 = next(iter(量綱集))
    物集 = {x['物'] for x in 物列}
    if 命中型 == '問首':
        問物 = _幹(m_hit.group(1), 規)
        if 問物 not in 物集:
            return '雙物比差問：問首物名不符'
        首 = 物列[0]
        簿.問 = _基準換目標(簿, t, 首['基格'], 首['倍率'], 物號)
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        return None
    if 命中型 == '多倍容量':
        if len(物列) != 1:
            return '雙物比差問：多倍容量僅限單一基準容器'
        目標單位 = m_hit.group(1).lower()
        倍數文 = m_hit.group(2)
        問物 = _幹(m_hit.group(3), 規)
        首 = 物列[0]
        if 首['物'] != 問物:
            return '雙物比差問：容器名不符'
        目量綱, 目倍率 = _單位資訊(目標單位, 規)
        if 目量綱 != 唯一量綱:
            return '雙物比差問：目標單位量綱不符'
        倍格 = _新常數(簿, Fraction(倍數文))
        總基格 = _新未知(簿)
        編 = f'M.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編, t, 總基格, 首['基格'], 物號, '倍', 倍格))
        簿.問 = _基準換目標(簿, t, 總基格, 目倍率, 物號)
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        return None
    if 命中型 == '首差次':
        if len(物列) != 2:
            return '雙物比差問：首差次需恰有兩物'
        目標單位 = m_hit.group(1).lower()
        問物 = _幹(m_hit.group(2), 規)
        if 物集 != {問物}:
            return '雙物比差問：兩物名稱不完全符合問句'
        目量綱, 目倍率 = _單位資訊(目標單位, 規)
        if 目量綱 != 唯一量綱:
            return '雙物比差問：目標單位量綱不符'
        差基格 = _新未知(簿)
        編 = f'C.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編, t, 物列[0]['基格'], 物列[1]['基格'], 物號, '差', 差基格))
        簿.問 = _基準換目標(簿, t, 差基格, 目倍率, 物號)
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        return None
    if 命中型 == '合計雙無單位':
        if len(物列) != 2:
            return '雙物比差問：問兩物但場上非兩物'
        問物 = _幹(m_hit.group(1), 規)
        if 物集 != {問物}:
            return '雙物比差問：兩物名稱不完全符合問句'
        倍率集 = {x['倍率'] for x in 物列}
        if len(倍率集) != 1:
            return '雙物比差問：無單位問句遇跨單位須明確指定單位'
        目倍率 = next(iter(倍率集))
        總基格 = _新未知(簿)
        編 = f'S.{len(簿.事實) + 1}'
        簿.事實.append(('加總', 編, t, 總基格, [x['基格'] for x in 物列]))
        簿.問 = _基準換目標(簿, t, 總基格, 目倍率, 物號)
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        return None
    if 命中型 in ('合計雙', '合計全'):
        if 命中型 == '合計雙' and len(物列) != 2:
            return '雙物比差問：問兩物但場上非兩物'
        if 命中型 == '合計全' and len(物列) < 2:
            return '雙物比差問：合計全至少需兩物'
        目標單位 = m_hit.group(1).lower()
        問物 = _幹(m_hit.group(2), 規)
        if 物集 != {問物}:
            return '雙物比差問：場上物件名稱不完全符合問句'
        目量綱, 目倍率 = _單位資訊(目標單位, 規)
        if 目量綱 != 唯一量綱:
            return '雙物比差問：目標單位量綱不符'
        總基格 = _新未知(簿)
        編 = f'S.{len(簿.事實) + 1}'
        簿.事實.append(('加總', 編, t, 總基格, [x['基格'] for x in 物列]))
        簿.問 = _基準換目標(簿, t, 總基格, 目倍率, 物號)
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        return None
    return '雙物比差問：未處理問型'
