# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '濃度混合_主線插槽.jsonl'
_快取規則: Optional[Dict[str, Any]] = None

def _找檔案(檔名: str) -> Optional[Path]:
    目前 = Path(__file__).resolve().parent
    候選 = [目前 / 檔名, 目前 / '英文階梯' / '概念表_分' / 檔名]
    for 上 in 目前.parents:
        候選.append(上 / '英文階梯' / '概念表_分' / 檔名)
    for p in 候選:
        if p.is_file():
            return p
    return None

def _載入規則() -> Dict[str, Any]:
    global _快取規則
    if _快取規則 is not None:
        return _快取規則
    徑 = _找檔案(_規則檔名)
    if 徑 is None:
        raise FileNotFoundError(f'找不到 {_規則檔名}')
    模糊式 = None
    數值式 = None
    單位表: Dict[str, Tuple[str, Fraction]] = {}
    敘述式們: List[Tuple[str, re.Pattern]] = []
    問殼們: List[Tuple[str, re.Pattern]] = []
    with 徑.open('r', encoding='utf-8') as f:
        for 行 in f:
            行 = 行.strip()
            if not 行:
                continue
            d = json.loads(行)
            g = d.get('組別')
            if g == '模糊量詞':
                模糊式 = re.compile(d['正則'])
            elif g == '數值位式':
                數值式 = re.compile(d['正則'])
            elif g == '單位表':
                for k, v in d['對照'].items():
                    單位表[k] = (v[0], Fraction(v[1]))
            elif g == '敘述式':
                敘述式們.append((d['型'], re.compile(d['正則'])))
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
    _快取規則 = {'模糊式': 模糊式, '數值式': 數值式, '單位表': 單位表, '敘述式們': 敘述式們, '問殼們': 問殼們}
    return _快取規則

def _轉非負數(s: Optional[str]) -> Optional[Fraction]:
    if not s:
        return None
    try:
        v = Fraction(s.replace(',', '').strip())
        return v if v >= 0 else None
    except Exception:
        return None

def _查單位(單位詞: Optional[str], 單位表: Dict[str, Tuple[str, Fraction]]) -> Optional[Tuple[str, Fraction]]:
    if not 單位詞:
        return None
    return 單位表.get(單位詞.strip().lower())

def _取狀態(讀者: Any) -> Dict[str, Any]:
    狀態 = getattr(讀者, '濃度混合', None)
    if 狀態 is None:
        狀態 = {'成分們': [], '模式': None, '維度': None, '拒': False, '已讀句': set(), '已收格': set()}
        讀者.濃度混合 = 狀態
    return 狀態

def _格已由換算(簿: Any, 格: str) -> bool:
    for f in getattr(簿, '事實', []) or []:
        if isinstance(f, tuple) and len(f) >= 5 and (f[0] == '加總') and (f[3] == 格):
            return True
    return False

def _格在率事實(簿: Any, 格: str) -> bool:
    for f in getattr(簿, '事實', []) or []:
        if isinstance(f, tuple) and len(f) >= 4 and (f[0] == '率') and (f[3] == 格):
            return True
    return False

def _找已登格(簿: Any, i: Optional[int], 標值: Fraction, 已收: set, 角色: str) -> Optional[Tuple[str, bool]]:
    if i is None or i < 0:
        return None
    for (句序, _位), c in 簿.數格.items():
        if 句序 != i:
            continue
        格 = c.get('格')
        if not 格 or 格 in 已收:
            continue
        if 簿.量名.get(格) == 標值 or c.get('值') == 標值:
            if 簿.量名.get(格) is None and _格在率事實(簿, 格):
                已收.add(格)
                continue
            已換 = _格已由換算(簿, 格)
            if 簿.量名.get(格) is None and (not 已換):
                簿.量名[格] = 標值
            c['角色'] = 角色
            已收.add(格)
            return (格, 已換)
    return None

def _登數格(簿: Any, 狀態: Dict[str, Any], i: Optional[int], 位: int, 文: str, 值: Fraction, 角色: str) -> Tuple[str, bool]:
    已 = _找已登格(簿, i, 值, 狀態['已收格'], 角色)
    if 已 is not None:
        return 已
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    if i is not None and i >= 0:
        該句已有 = any((k[0] == i and abs(k[1] - 位) <= 2 for k in 簿.數格))
        if not 該句已有:
            簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}
    狀態['已收格'].add(名)
    return (名, False)

def _常數格(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _補量(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _數號(簿: Any) -> str:
    號 = 簿.物號('數')
    簿.物註[號] = '可分'
    return 號

def _加倍事實(簿: Any, t: int, 數號: str, 左: str, 右: str, 倍格: str) -> None:
    簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', t, 左, 右, 數號, '倍', 倍格))

def _加總事實(簿: Any, t: int, 總格: str, 項們: List[str]) -> None:
    簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', t, 總格, 項們))

def _換成基準量格(簿: Any, t: int, 數號: str, 原格: str, 倍率: Fraction) -> str:
    if 倍率 == 1:
        return 原格
    換格 = _常數格(簿, 倍率)
    基格 = _補量(簿)
    _加倍事實(簿, t, 數號, 基格, 原格, 換格)
    return 基格

def _換成基準單價格(簿: Any, t: int, 數號: str, 原格: str, 倍率: Fraction) -> str:
    if 倍率 == 1:
        return 原格
    換格 = _常數格(簿, 倍率)
    基格 = _補量(簿)
    _加倍事實(簿, t, 數號, 原格, 基格, 換格)
    return 基格

def _基準轉目標量(簿: Any, t: int, 數號: str, 基格: str, 目標倍率: Fraction) -> str:
    if 目標倍率 == 1:
        return 基格
    換格 = _常數格(簿, 目標倍率)
    答格 = _補量(簿)
    _加倍事實(簿, t, 數號, 基格, 答格, 換格)
    return 答格

def _登一成分濃度(簿: Any, t: int, 狀態: Dict[str, Any], i: Optional[int], 量文: Optional[str], 量位: int, 量值: Optional[Fraction], 單位詞: str, 濃文: Optional[str], 濃位: int, 濃度值: Fraction, 單位表: Dict[str, Tuple[str, Fraction]]) -> Optional[Tuple[str, str]]:
    查 = _查單位(單位詞, 單位表)
    if 查 is None:
        return None
    維度, 倍率 = 查
    if 狀態['維度'] is None:
        狀態['維度'] = 維度
    elif 狀態['維度'] != 維度:
        狀態['拒'] = True
        return None
    號 = _數號(簿)
    if 量值 is None:
        量基 = _補量(簿)
    else:
        原量格, 已換量 = _登數格(簿, 狀態, i, 量位, 量文 or str(量值), 量值, '混合成分量')
        量基 = 原量格 if 已換量 else _換成基準量格(簿, t, 號, 原量格, 倍率)
    if 濃文 is not None and i is not None and (i >= 0):
        濃格, _ = _登數格(簿, 狀態, i, 濃位, 濃文, 濃度值, '混合濃度')
    else:
        濃格 = _常數格(簿, 濃度值)
    質百格 = _補量(簿)
    _加倍事實(簿, t, 號, 質百格, 量基, 濃格)
    狀態['成分們'].append({'量基': 量基, '濃格': 濃格, '質百格': 質百格, '倍率': 倍率})
    return (量基, 質百格)

def _登一成分單價(簿: Any, t: int, 狀態: Dict[str, Any], i: Optional[int], 量文: Optional[str], 量位: int, 量值: Optional[Fraction], 量單位詞: str, 價文: Optional[str], 價位: int, 單價: Fraction, 價單位詞: str, 單位表: Dict[str, Tuple[str, Fraction]]) -> Optional[Tuple[str, str]]:
    查量 = _查單位(量單位詞, 單位表)
    查價 = _查單位(價單位詞, 單位表)
    if 查量 is None or 查價 is None:
        return None
    維量, 倍量 = 查量
    維價, 倍價 = 查價
    if 維量 != 維價:
        狀態['拒'] = True
        return None
    if 狀態['維度'] is None:
        狀態['維度'] = 維量
    elif 狀態['維度'] != 維量:
        狀態['拒'] = True
        return None
    號 = _數號(簿)
    if 量值 is None:
        量基 = _補量(簿)
    else:
        原量格, 已換量 = _登數格(簿, 狀態, i, 量位, 量文 or str(量值), 量值, '混合品項量')
        量基 = 原量格 if 已換量 else _換成基準量格(簿, t, 號, 原量格, 倍量)
    if 價文 is not None and i is not None and (i >= 0):
        原價格, _ = _登數格(簿, 狀態, i, 價位, 價文, 單價, '混合單價')
    else:
        原價格 = _常數格(簿, 單價)
    價基 = _換成基準單價格(簿, t, 號, 原價格, 倍價)
    總價格 = _補量(簿)
    _加倍事實(簿, t, 號, 總價格, 量基, 價基)
    狀態['成分們'].append({'量基': 量基, '價基': 價基, '總價格': 總價格, '倍率': 倍量})
    return (量基, 總價格)

def 濃度混合句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '濃度混合句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '濃度混合句：含模糊量詞'
    狀態 = _取狀態(讀者)
    if i >= 0 and i in 狀態['已讀句']:
        return None
    簿 = 讀者.簿
    t = 讀者.t
    for 型, 式 in 規['敘述式們']:
        m = 式.search(s)
        if not m:
            continue
        if 型 == '加水稀釋單句':
            qw = _轉非負數(m.group(1))
            q2 = _轉非負數(m.group(3))
            c2 = _轉非負數(m.group(5))
            if None in (qw, q2, c2):
                return '濃度混合句：加水稀釋數值無效'
            狀態['模式'] = '濃度'
            r1 = _登一成分濃度(簿, t, 狀態, i, m.group(1), m.start(1), qw, m.group(2), None, -1, Fraction(0), 規['單位表'])
            r2 = _登一成分濃度(簿, t, 狀態, i, m.group(3), m.start(3), q2, m.group(4), m.group(5), m.start(5), c2, 規['單位表'])
            if r1 is None or r2 is None:
                return '濃度混合句：加水稀釋維度不相容'
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
        if 型 == '雙溶液混合':
            q1 = _轉非負數(m.group(1))
            c1 = _轉非負數(m.group(3))
            q2 = _轉非負數(m.group(4))
            c2 = _轉非負數(m.group(6))
            if None in (q1, c1, q2, c2):
                return '濃度混合句：雙溶液數值無效'
            狀態['模式'] = '濃度'
            r1 = _登一成分濃度(簿, t, 狀態, i, m.group(1), m.start(1), q1, m.group(2), m.group(3), m.start(3), c1, 規['單位表'])
            r2 = _登一成分濃度(簿, t, 狀態, i, m.group(4), m.start(4), q2, m.group(5), m.group(6), m.start(6), c2, 規['單位表'])
            if r1 is None or r2 is None:
                return '濃度混合句：雙溶液維度不相容'
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
        if 型 == '雙單價混合':
            q1 = _轉非負數(m.group(1))
            p1 = _轉非負數(m.group(3))
            q2 = _轉非負數(m.group(5))
            p2 = _轉非負數(m.group(7))
            if None in (q1, p1, q2, p2):
                return '濃度混合句：雙單價數值無效'
            狀態['模式'] = '單價'
            r1 = _登一成分單價(簿, t, 狀態, i, m.group(1), m.start(1), q1, m.group(2), m.group(3), m.start(3), p1, m.group(4), 規['單位表'])
            r2 = _登一成分單價(簿, t, 狀態, i, m.group(5), m.start(5), q2, m.group(6), m.group(7), m.start(7), p2, m.group(8), 規['單位表'])
            if r1 is None or r2 is None:
                return '濃度混合句：雙單價維度不相容'
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
        if 型 == '單品項單價':
            q1 = _轉非負數(m.group(1))
            p1 = _轉非負數(m.group(3))
            if None in (q1, p1):
                return '濃度混合句：單品項數值無效'
            狀態['模式'] = '單價'
            r1 = _登一成分單價(簿, t, 狀態, i, m.group(1), m.start(1), q1, m.group(2), m.group(3), m.start(3), p1, m.group(4), 規['單位表'])
            if r1 is None:
                return '濃度混合句：單品項維度不相容'
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
        if 型 in ('單溶液', '單溶液是'):
            q1 = _轉非負數(m.group(1))
            c1 = _轉非負數(m.group(3))
            if None in (q1, c1):
                return '濃度混合句：單溶液數值無效'
            狀態['模式'] = '濃度'
            r1 = _登一成分濃度(簿, t, 狀態, i, m.group(1), m.start(1), q1, m.group(2), m.group(3), m.start(3), c1, 規['單位表'])
            if r1 is None:
                return '濃度混合句：單溶液維度不相容'
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
        if 型 == '加純水':
            if 狀態['模式'] != '濃度' and (not 狀態['成分們']):
                return '濃度混合句：加純水缺少基底溶液'
            組號 = 1 if m.group(1) else 3
            q1 = _轉非負數(m.group(組號))
            u1 = m.group(組號 + 1)
            if q1 is None or not u1:
                return '濃度混合句：加純水數值無效'
            狀態['模式'] = '濃度'
            r1 = _登一成分濃度(簿, t, 狀態, i, m.group(組號), m.start(組號), q1, u1, None, -1, Fraction(0), 規['單位表'])
            if r1 is None:
                return '濃度混合句：加純水維度不相容'
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
        if 型 == '加純溶質':
            if 狀態['模式'] != '濃度' and (not 狀態['成分們']):
                return '濃度混合句：加純溶質缺少基底溶液'
            組號 = 1 if m.group(1) else 3
            q1 = _轉非負數(m.group(組號))
            u1 = m.group(組號 + 1)
            if q1 is None or not u1:
                return '濃度混合句：加純溶質數值無效'
            狀態['模式'] = '濃度'
            r1 = _登一成分濃度(簿, t, 狀態, i, m.group(組號), m.start(組號), q1, u1, None, -1, Fraction(100), 規['單位表'])
            if r1 is None:
                return '濃度混合句：加純溶質維度不相容'
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
    return '濃度混合句：非濃度混合句型'

def _建總和(簿: Any, t: int, 格們: List[str]) -> str:
    if len(格們) == 1:
        return 格們[0]
    總格 = _補量(簿)
    _加總事實(簿, t, 總格, 格們)
    return 總格

def 濃度混合問(讀者: Any, q: str) -> Optional[str]:
    規 = _載入規則()
    if 規['模糊式'] and 規['模糊式'].search(q):
        return '濃度混合問：含模糊量詞'
    命中問 = any((式.search(q) for _型, 式 in 規['問殼們']))
    if not 命中問:
        return '濃度混合問：非濃度混合問型'
    狀態 = _取狀態(讀者)
    if 狀態['拒']:
        return '濃度混合問：前文維度不相容'
    句們 = getattr(讀者, '句們', []) or []
    for idx, 句 in enumerate(句們[:-1]):
        if idx not in 狀態['已讀句']:
            濃度混合句(讀者, idx, 句)
            if 狀態['拒']:
                return '濃度混合問：前文補收維度不相容'
    if not 狀態['成分們']:
        return '濃度混合問：缺少前文混合成分'
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        未接.difference_update(狀態['已收格'])
    簿 = 讀者.簿
    t = 讀者.t
    號 = _數號(簿)
    if ',' in q:
        前段 = q.split(',', 1)[0]
        濃度混合句(讀者, -1, 前段)
        if 狀態['拒']:
            return '濃度混合問：條件子句維度不相容'
    for 型, 式 in 規['問殼們']:
        m = 式.search(q)
        if not m:
            continue
        if 型 == '反推加配濃度':
            if 狀態['模式'] != '濃度':
                return '濃度混合問：前文非濃度模式'
            ua = m.group(1)
            c1 = _轉非負數(m.group(2))
            ct = _轉非負數(m.group(3))
            查答 = _查單位(ua, 規['單位表'])
            if c1 is None or ct is None or 查答 is None:
                return '濃度混合問：反推濃度參數無效'
            r1 = _登一成分濃度(簿, t, 狀態, None, None, -1, None, ua, None, -1, c1, 規['單位表'])
            if r1 is None:
                return '濃度混合問：反推濃度維度不相容'
            量總 = _建總和(簿, t, [c['量基'] for c in 狀態['成分們']])
            質百總 = _建總和(簿, t, [c['質百格'] for c in 狀態['成分們']])
            濃總 = _常數格(簿, ct)
            _加倍事實(簿, t, 號, 質百總, 量總, 濃總)
            答格 = _基準轉目標量(簿, t, 號, r1[0], 查答[1])
            簿.問 = 答格
            return None
        if 型 == '反推加純水':
            if 狀態['模式'] != '濃度':
                return '濃度混合問：前文非濃度模式'
            ua = m.group(1)
            ct = _轉非負數(m.group(2))
            查答 = _查單位(ua, 規['單位表'])
            if ct is None or 查答 is None:
                return '濃度混合問：反推純水參數無效'
            r1 = _登一成分濃度(簿, t, 狀態, None, None, -1, None, ua, None, -1, Fraction(0), 規['單位表'])
            if r1 is None:
                return '濃度混合問：反推純水維度不相容'
            量總 = _建總和(簿, t, [c['量基'] for c in 狀態['成分們']])
            質百總 = _建總和(簿, t, [c['質百格'] for c in 狀態['成分們']])
            濃總 = _常數格(簿, ct)
            _加倍事實(簿, t, 號, 質百總, 量總, 濃總)
            答格 = _基準轉目標量(簿, t, 號, r1[0], 查答[1])
            簿.問 = 答格
            return None
        if 型 == '反推加配單價':
            if 狀態['模式'] != '單價':
                return '濃度混合問：前文非單價模式'
            ua = m.group(1)
            p1 = _轉非負數(m.group(2))
            up1 = m.group(3)
            pt = _轉非負數(m.group(4))
            upt = m.group(5)
            查答 = _查單位(ua, 規['單位表'])
            查標 = _查單位(upt, 規['單位表'])
            if p1 is None or pt is None or 查答 is None or (查標 is None) or (查標[0] != 狀態['維度']):
                return '濃度混合問：反推單價參數無效'
            r1 = _登一成分單價(簿, t, 狀態, None, None, -1, None, ua, None, -1, p1, up1, 規['單位表'])
            if r1 is None:
                return '濃度混合問：反推單價維度不相容'
            量總 = _建總和(簿, t, [c['量基'] for c in 狀態['成分們']])
            總價總 = _建總和(簿, t, [c['總價格'] for c in 狀態['成分們']])
            原標價 = _常數格(簿, pt)
            均價基 = _換成基準單價格(簿, t, 號, 原標價, 查標[1])
            _加倍事實(簿, t, 號, 總價總, 量總, 均價基)
            答格 = _基準轉目標量(簿, t, 號, r1[0], 查答[1])
            簿.問 = 答格
            return None
        if 型 == '問濃度':
            if 狀態['模式'] != '濃度':
                return '濃度混合問：非濃度模式'
            量總 = _建總和(簿, t, [c['量基'] for c in 狀態['成分們']])
            質百總 = _建總和(簿, t, [c['質百格'] for c in 狀態['成分們']])
            濃總 = _補量(簿)
            _加倍事實(簿, t, 號, 質百總, 量總, 濃總)
            簿.問 = 濃總
            return None
        if 型 == '問溶質量':
            if 狀態['模式'] != '濃度':
                return '濃度混合問：非濃度模式'
            ua = m.group(1)
            查答 = _查單位(ua, 規['單位表'])
            if 查答 is None or 查答[0] != 狀態['維度']:
                return '濃度混合問：溶質量單位不相容'
            質百總 = _建總和(簿, t, [c['質百格'] for c in 狀態['成分們']])
            百格 = _常數格(簿, Fraction(100))
            溶質基 = _補量(簿)
            _加倍事實(簿, t, 號, 質百總, 溶質基, 百格)
            答格 = _基準轉目標量(簿, t, 號, 溶質基, 查答[1])
            簿.問 = 答格
            return None
        if 型 == '問混合單價':
            if 狀態['模式'] != '單價':
                return '濃度混合問：非單價模式'
            ua = m.group(1)
            查答 = _查單位(ua, 規['單位表'])
            if 查答 is None or 查答[0] != 狀態['維度']:
                return '濃度混合問：混合單價單位不相容'
            量總 = _建總和(簿, t, [c['量基'] for c in 狀態['成分們']])
            總價總 = _建總和(簿, t, [c['總價格'] for c in 狀態['成分們']])
            均價基 = _補量(簿)
            _加倍事實(簿, t, 號, 總價總, 量總, 均價基)
            if 查答[1] == 1:
                簿.問 = 均價基
            else:
                換格 = _常數格(簿, 查答[1])
                答價 = _補量(簿)
                _加倍事實(簿, t, 號, 答價, 均價基, 換格)
                簿.問 = 答價
            return None
        if 型 == '問總量':
            ua = m.group(1)
            量總 = _建總和(簿, t, [c['量基'] for c in 狀態['成分們']])
            if ua:
                查答 = _查單位(ua, 規['單位表'])
                if 查答 is None or 查答[0] != 狀態['維度']:
                    return '濃度混合問：總量單位不相容'
                答格 = _基準轉目標量(簿, t, 號, 量總, 查答[1])
            else:
                答格 = _基準轉目標量(簿, t, 號, 量總, 狀態['成分們'][0]['倍率'])
            簿.問 = 答格
            return None
    return '濃度混合問：非濃度混合問型'
