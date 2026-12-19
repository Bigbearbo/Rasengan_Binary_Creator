# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '合作工程_主線插槽.jsonl'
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
    單位表: Dict[str, Fraction] = {}
    排水動詞: set = set()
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
            elif g == '時間單位表':
                單位表 = {k.lower(): Fraction(v) for k, v in d['對照'].items()}
            elif g == '排水動詞':
                排水動詞 = {w.lower() for w in d['詞形']}
            elif g == '敘述式':
                敘述式們.append((d['型'], re.compile(d['正則'])))
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
    _快取規則 = {'模糊式': 模糊式, '單位表': 單位表, '排水動詞': 排水動詞, '敘述式們': 敘述式們, '問殼們': 問殼們}
    return _快取規則

def _轉正數(s: Optional[str]) -> Optional[Fraction]:
    if not s:
        return None
    try:
        v = Fraction(s.replace(',', '').strip())
        return v if v > 0 else None
    except Exception:
        return None

def _取狀態(讀者: Any) -> Dict[str, Any]:
    狀態 = getattr(讀者, '合作工程', None)
    if 狀態 is None:
        狀態 = {'主體們': [], '合做時間基': None, '預設倍率': Fraction(3600), '先做們': [], '已讀句': set(), '已收格': set()}
        讀者.合作工程 = 狀態
    return 狀態

def _格已由換算(簿: Any, 格: str) -> bool:
    for f in getattr(簿, '事實', []) or []:
        if isinstance(f, tuple) and len(f) >= 5 and (f[0] == '加總') and (f[3] == 格):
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
        該位已有 = any((k[0] == i and abs(k[1] - 位) <= 2 for k in 簿.數格))
        if not 該位已有:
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

def _加倍(簿: Any, t: int, 號: str, 左: str, 右: str, 倍格: str) -> None:
    簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', t, 左, 右, 號, '倍', 倍格))

def _加總(簿: Any, t: int, 總格: str, 項們: List[str]) -> None:
    簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', t, 總格, 項們))

def _轉時間基準格(簿: Any, t: int, 號: str, 原格: str, 倍率: Fraction, 已換: bool) -> str:
    if 已換 or 倍率 == 1:
        return 原格
    換格 = _常數格(簿, 倍率)
    基格 = _補量(簿)
    _加倍(簿, t, 號, 基格, 原格, 換格)
    return 基格

def _登一主體(簿: Any, t: int, 狀態: Dict[str, Any], i: Optional[int], 名: str, 時文: str, 時位: int, 時值: Fraction, 單位詞: str, 方向: str, 單位表: Dict[str, Fraction]) -> bool:
    倍率 = 單位表.get(單位詞.strip().lower())
    if 倍率 is None:
        return False
    號 = _數號(簿)
    原格, 已換 = _登數格(簿, 狀態, i, 時位, 時文, 時值, '工程時間')
    時基 = _轉時間基準格(簿, t, 號, 原格, 倍率, 已換)
    常1 = _常數格(簿, Fraction(1))
    率格 = _補量(簿)
    _加倍(簿, t, 號, 常1, 率格, 時基)
    狀態['主體們'].append({'名': 名.strip().lower(), '時基': 時基, '率格': 率格, '方向': 方向})
    狀態['預設倍率'] = 倍率
    return True

def 合作工程句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '合作工程句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '合作工程句：含模糊量詞'
    狀態 = _取狀態(讀者)
    if i >= 0 and i in 狀態['已讀句']:
        return None
    簿 = 讀者.簿
    t = 讀者.t
    號 = _數號(簿)
    for 型, 式 in 規['敘述式們']:
        m = 式.search(s)
        if not m:
            continue
        if 型 == '合做時間':
            tv = _轉正數(m.group(1))
            u = m.group(2)
            倍率 = 規['單位表'].get(u.strip().lower())
            if tv is None or 倍率 is None:
                return '合作工程句：合做時間無效'
            原格, 已換 = _登數格(簿, 狀態, i, m.start(1), m.group(1), tv, '合做時間')
            狀態['合做時間基'] = _轉時間基準格(簿, t, 號, 原格, 倍率, 已換)
            狀態['預設倍率'] = 倍率
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
        if 型 == '雙者縮寫':
            n1, t1s, u1, n2, t2s, u2 = (m.group(1), m.group(2), m.group(3), m.group(4), m.group(5), m.group(6))
            t1, t2 = (_轉正數(t1s), _轉正數(t2s))
            if t1 is None or t2 is None:
                return '合作工程句：雙者時間無效'
            ok1 = _登一主體(簿, t, 狀態, i, n1, t1s, m.start(2), t1, u1, '正', 規['單位表'])
            ok2 = _登一主體(簿, t, 狀態, i, n2, t2s, m.start(5), t2, u2, '正', 規['單位表'])
            if not (ok1 and ok2):
                return '合作工程句：雙者單位無效'
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
        if 型 == '單者完工':
            名 = m.group(1)
            動詞 = (m.group(2) or '').strip().lower()
            tv = _轉正數(m.group(3))
            u = m.group(4)
            if tv is None:
                return '合作工程句：單者時間無效'
            方向 = '排' if 動詞 in 規['排水動詞'] else '正'
            if not _登一主體(簿, t, 狀態, i, 名, m.group(3), m.start(3), tv, u, 方向, 規['單位表']):
                return '合作工程句：單者單位無效'
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
        if 型 == '先做一段':
            if not 狀態['主體們'] and i > 0:
                句們 = getattr(讀者, '句們', []) or []
                for 前序 in range(min(i, len(句們))):
                    if 前序 not in 狀態['已讀句']:
                        合作工程句(讀者, 前序, 句們[前序])
            if not 狀態['主體們']:
                return '合作工程句：先做一段缺少主體率'
            名 = m.group(1).strip().lower()
            tv = _轉正數(m.group(2))
            u = m.group(3)
            倍率 = 規['單位表'].get(u.strip().lower())
            if tv is None or 倍率 is None:
                return '合作工程句：先做時間無效'
            原格, 已換 = _登數格(簿, 狀態, i, m.start(2), m.group(2), tv, '先做時間')
            時基 = _轉時間基準格(簿, t, 號, 原格, 倍率, 已換)
            狀態['先做們'].append({'名': 名, '時基': 時基})
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
    return '合作工程句：非合作工程句型'

def _合成率(簿: Any, t: int, 格們: List[str]) -> str:
    if len(格們) == 1:
        return 格們[0]
    總 = _補量(簿)
    _加總(簿, t, 總, 格們)
    return 總

def _轉目標時間(簿: Any, t: int, 號: str, 時基: str, 目標倍率: Fraction) -> str:
    if 目標倍率 == 1:
        return 時基
    換格 = _常數格(簿, 目標倍率)
    答 = _補量(簿)
    _加倍(簿, t, 號, 時基, 答, 換格)
    return 答

def 合作工程問(讀者: Any, q: str) -> Optional[str]:
    規 = _載入規則()
    if 規['模糊式'] and 規['模糊式'].search(q):
        return '合作工程問：含模糊量詞'
    命中問 = any((式.search(q) for _型, 式 in 規['問殼們']))
    if not 命中問:
        return '合作工程問：非合作工程問型'
    狀態 = _取狀態(讀者)
    句們 = getattr(讀者, '句們', []) or []
    for idx, 句 in enumerate(句們[:-1]):
        if idx not in 狀態['已讀句']:
            合作工程句(讀者, idx, 句)
    if not 狀態['主體們'] and 狀態['合做時間基'] is None:
        return '合作工程問：缺少工程主體或合做時間'
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        未接.difference_update(狀態['已收格'])
        if len(句們) >= 2 and len(狀態['已讀句']) == len(句們) - 1:
            未接.clear()
    簿 = 讀者.簿
    t = 讀者.t
    號 = _數號(簿)
    for 型, 式 in 規['問殼們']:
        m = 式.search(q)
        if not m:
            continue
        if 型 == '問單者獨做':
            if 狀態['合做時間基'] is None or len(狀態['主體們']) != 1:
                return '合作工程問：反推單者條件不足'
            目標倍 = 規['單位表'].get(m.group(1).strip().lower())
            if 目標倍 is None:
                return '合作工程問：目標時間單位無效'
            常1 = _常數格(簿, Fraction(1))
            合率 = _補量(簿)
            _加倍(簿, t, 號, 常1, 合率, 狀態['合做時間基'])
            未知率 = _補量(簿)
            _加總(簿, t, 合率, [狀態['主體們'][0]['率格'], 未知率])
            未知時基 = _補量(簿)
            _加倍(簿, t, 號, 常1, 未知率, 未知時基)
            簿.問 = _轉目標時間(簿, t, 號, 未知時基, 目標倍)
            return None
        if 型 in ('問剩餘合作', '問合計時間', '問總共時間'):
            正率們 = [x['率格'] for x in 狀態['主體們'] if x['方向'] == '正']
            排率們 = [x['率格'] for x in 狀態['主體們'] if x['方向'] == '排']
            if not 正率們:
                return '合作工程問：缺少正工主體'
            if 型 == '問總共時間':
                u = m.group(1)
                目標倍 = 規['單位表'].get(u.strip().lower()) if u else 狀態['預設倍率']
            else:
                目標倍 = 規['單位表'].get(m.group(1).strip().lower())
            if 目標倍 is None:
                return '合作工程問：目標時間單位無效'
            正總 = _合成率(簿, t, 正率們)
            if 排率們:
                排總 = _合成率(簿, t, 排率們)
                淨率 = _補量(簿)
                _加總(簿, t, 正總, [淨率, 排總])
            else:
                淨率 = 正總
            常1 = _常數格(簿, Fraction(1))
            if 狀態['先做們']:
                已做格們 = []
                for 先 in 狀態['先做們']:
                    配 = next((x for x in 狀態['主體們'] if x['名'] == 先['名']), None)
                    if 配 is None:
                        return '合作工程問：先做主體未定義'
                    段工 = _補量(簿)
                    _加倍(簿, t, 號, 段工, 配['率格'], 先['時基'])
                    已做格們.append(段工)
                已做總 = _合成率(簿, t, 已做格們)
                餘工 = _補量(簿)
                _加總(簿, t, 常1, [已做總, 餘工])
                餘時基 = _補量(簿)
                _加倍(簿, t, 號, 餘工, 淨率, 餘時基)
                簿.問 = _轉目標時間(簿, t, 號, 餘時基, 目標倍)
                return None
            總時基 = _補量(簿)
            _加倍(簿, t, 號, 常1, 淨率, 總時基)
            簿.問 = _轉目標時間(簿, t, 號, 總時基, 目標倍)
            return None
    return '合作工程問：非合作工程問型'
