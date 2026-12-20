# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional
規則檔名 = '稅率小費與含稅價_主線插槽.jsonl'
_快取: Optional[Dict[str, Any]] = None

def _找檔案(檔名: str) -> Optional[Path]:
    起 = Path(__file__).resolve().parent
    for 候 in (起 / 檔名, Path.cwd() / 檔名):
        if 候.is_file():
            return 候
    return None

def _載入規則() -> Dict[str, Any]:
    global _快取
    if _快取 is not None:
        return _快取
    路徑 = _找檔案(規則檔名)
    if 路徑 is None:
        raise FileNotFoundError(規則檔名)
    規: Dict[str, Any] = {'正則': {}}
    for 行 in 路徑.read_text(encoding='utf-8').splitlines():
        行 = 行.strip()
        if not 行:
            continue
        筆 = json.loads(行)
        if 筆.get('類') == '正則':
            規['正則'][筆['鍵']] = re.compile(筆['式'], re.I)
    _快取 = 規
    return 規

def _詞幹(w: str) -> str:
    w = w.strip().lower()
    if len(w) > 2 and w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w

def _取原句列(讀者: Any, 規: Dict[str, Any]) -> List[str]:
    原文 = (getattr(讀者, '原文', '') or '').strip()
    if 原文:
        return [x.strip() for x in 規['正則']['切句'].split(原文) if x.strip()]
    return [x.strip() for x in getattr(讀者, '句們', None) or [] if x.strip()]

def _補全數格(讀者: Any, 規: Dict[str, Any]) -> None:
    數格 = getattr(讀者.簿, '數格', None)
    if not isinstance(數格, dict):
        return
    句們 = list(getattr(讀者, '句們', None) or [])
    取數 = 規['正則']['取數']
    for i, 句 in enumerate(句們[:-1]):
        for m in 取數.finditer(句):
            if not any((si == i and abs(sp - m.start()) <= 2 for si, sp in 數格)):
                數格[i, m.start()] = {'角色': '量', '值': m.group(0)}

def _登本句數格(簿: Any, i: int, s: str, 規: Dict[str, Any]) -> None:
    數格 = getattr(簿, '數格', None)
    if not isinstance(數格, dict):
        return
    for m in 規['正則']['取數'].finditer(s):
        if not any((si == i and abs(sp - m.start()) <= 2 for si, sp in 數格)):
            數格[i, m.start()] = {'角色': '量', '值': m.group(0)}

def _解析整題(句們: List[str], 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if len(句們) != 3:
        return None
    正 = 規['正則']
    m價 = 正['原價句'].match(句們[0].strip())
    m率 = 正['率句'].match(句們[1].strip())
    if not m價 or not m率:
        return None
    價 = m價.group('p1') or m價.group('p2')
    率 = m率.group('r1')
    項 = m率.group('k1').lower()
    物 = _詞幹(m價.group('o1'))
    問 = 句們[2].strip()
    m總 = 正['問含稅價'].match(問)
    if m總 and _詞幹(m總.group('oa')) == 物 and (m總.group('ka').lower() == 項):
        return {'型': '含稅總', '價': 價, '率': 率}
    m稅 = 正['問稅額'].match(問)
    if m稅 and m稅.group('ka').lower() == 項:
        return {'型': '僅稅額', '價': 價, '率': 率}
    return None

def 稅費句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    模 = _解析整題(_取原句列(讀者, 規), 規)
    if not 模:
        return '稅費句：非稅率小費題'
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 稅費問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    模 = _解析整題(_取原句列(讀者, 規), 規)
    if not 模:
        return '稅費問：非稅率小費題'
    _補全數格(讀者, 規)
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        未接.clear()
    簿 = 讀者.簿
    拍 = getattr(讀者, 't', 0)
    簿.事實.clear()
    簿.量名.clear()
    簿.行角色.clear()
    數號 = 簿.物號('數')
    簿.物註[數號] = '可分'
    價格 = 簿.新量名('q')
    簿.量名[價格] = Fraction(模['價'])
    率數格 = 簿.新量名('q')
    簿.量名[率數格] = Fraction(模['率'])
    百格 = 簿.新量名('q')
    簿.量名[百格] = Fraction(100)
    比率格 = 簿.新量名('q')
    簿.量名[比率格] = None
    稅額格 = 簿.新量名('q')
    簿.量名[稅額格] = None
    簿.事實.append(('比較', 'S0.1', 拍, 率數格, 比率格, 數號, '倍', 百格))
    簿.行角色['S0.1'] = '百分率定義：百分數 = 比率 × 100'
    簿.事實.append(('比較', 'S0.2', 拍, 稅額格, 價格, 數號, '倍', 比率格))
    簿.行角色['S0.2'] = '稅額計算：稅額 = 原價 × 比率'
    if 模['型'] == '僅稅額':
        簿.問 = 稅額格
        return None
    總格 = 簿.新量名('q')
    簿.量名[總格] = None
    簿.事實.append(('加總', 'S0.3', 拍, 總格, [價格, 稅額格]))
    簿.行角色['S0.3'] = '含稅總價守恆：含稅價 = 原價 + 稅額'
    簿.問 = 總格
    return None
