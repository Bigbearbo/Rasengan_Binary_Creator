# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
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
    p = _找檔案('直接算式_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '多運算式': None, '運算表': {}, '問殼們': []}
    if p is not None:
        for 行 in p.read_text(encoding='utf-8').splitlines():
            行 = 行.strip()
            if not 行:
                continue
            項 = json.loads(行)
            組 = 項.get('組別')
            if 組 == '模糊量詞':
                規['模糊式'] = re.compile(項['正則'])
            elif 組 == '多步拒答':
                規['多運算式'] = re.compile(項['正則'])
            elif 組 == '運算對照':
                規['運算表'] = dict(項.get('對照') or {})
            elif 組 == '問殼':
                規['問殼們'].append((項['型'], re.compile(項['正則'])))
    _快取規則 = 規
    return 規

def _轉數(文: str) -> Optional[Fraction]:
    s = (文 or '').strip()
    if not s:
        return None
    try:
        return Fraction(s)
    except Exception:
        return None

def _新常數格(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _新未知格(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def 直接算式問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '直接算式問：空問句'
    句們 = getattr(讀者, '句們', None) or []
    if len(句們) > 1:
        return '直接算式問：含前置敘述句，非純算式題'
    原文 = (getattr(讀者, '原文', None) or 問句).strip()
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '直接算式問：含模糊量詞'
    if 規['多運算式'] and 規['多運算式'].search(原文):
        return '直接算式問：多步連續運算，不猜'
    問型, 命中 = ('', None)
    for 型, 式 in 規['問殼們']:
        m = 式.match(原文)
        if m:
            問型, 命中 = (型, m)
            break
    if 命中 is None:
        return '直接算式問：非支援算式問型'
    簿 = 讀者.簿
    物號 = 簿.物號('數')
    簿.物註[物號] = '可分'
    答格 = _新未知格(簿)
    if 問型 == '小數轉分數':
        v = _轉數(命中.group(1))
        if v is None:
            return '直接算式問：數值無效'
        源格 = _新常數格(簿, v)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 答格, [源格]))
        簿.問 = 答格
        return None
    if 問型 == '分數約分':
        a, b = (_轉數(命中.group(1)), _轉數(命中.group(2)))
        if a is None or b is None or b == 0:
            return '直接算式問：除數不得為零'
        ga, gb = (_新常數格(簿, a), _新常數格(簿, b))
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, ga, gb, 物號, '倍', 答格))
        簿.問 = 答格
        return None
    if 問型 == '百分數問':
        p, base = (_轉數(命中.group(1)), _轉數(命中.group(2)))
        if p is None or base is None:
            return '直接算式問：數值無效'
        gp, g100, gbase = (_新常數格(簿, p), _新常數格(簿, Fraction(100)), _新常數格(簿, base))
        率格 = _新未知格(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, gp, g100, 物號, '倍', 率格))
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 答格, gbase, 物號, '倍', 率格))
        簿.問 = 答格
        return None
    if 問型 in ('百分占問A', '百分占問B'):
        if 問型 == '百分占問A':
            base, part = (_轉數(命中.group(1)), _轉數(命中.group(2)))
        else:
            part, base = (_轉數(命中.group(1)), _轉數(命中.group(2)))
        if part is None or base is None or base == 0:
            return '直接算式問：基準不得為零'
        gpart, gbase, g100 = (_新常數格(簿, part), _新常數格(簿, base), _新常數格(簿, Fraction(100)))
        比格 = _新未知格(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, gpart, gbase, 物號, '倍', 比格))
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 答格, g100, 物號, '倍', 比格))
        簿.問 = 答格
        return None
    if 問型 == '分數倍問':
        num, den, base = (_轉數(命中.group(1)), _轉數(命中.group(2)), _轉數(命中.group(3)))
        if num is None or den is None or base is None or (den == 0):
            return '直接算式問：分母不得為零'
        gn, gd, gbase = (_新常數格(簿, num), _新常數格(簿, den), _新常數格(簿, base))
        比格 = _新未知格(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, gn, gd, 物號, '倍', 比格))
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 答格, gbase, 物號, '倍', 比格))
        簿.問 = 答格
        return None
    if 問型 == '分數轉百分':
        num, den = (_轉數(命中.group(1)), _轉數(命中.group(2)))
        if num is None or den is None or den == 0:
            return '直接算式問：分母不得為零'
        gn, gd, g100 = (_新常數格(簿, num), _新常數格(簿, den), _新常數格(簿, Fraction(100)))
        比格 = _新未知格(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, gn, gd, 物號, '倍', 比格))
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 答格, g100, 物號, '倍', 比格))
        簿.問 = 答格
        return None
    if 問型 == '和差積商問':
        op = 規['運算表'].get(命中.group(1).strip().lower())
        a, b = (_轉數(命中.group(2)), _轉數(命中.group(3)))
        if a is None or b is None or (not op) or (op == '除' and b == 0):
            return '直接算式問：數值或運算無效'
        ga, gb = (_新常數格(簿, a), _新常數格(簿, b))
        讀者.t += 1
        if op == '加':
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 答格, [ga, gb]))
        elif op == '減':
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, ga, [答格, gb]))
        elif op == '乘':
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 答格, ga, 物號, '倍', gb))
        elif op == '除':
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, ga, gb, 物號, '倍', 答格))
        簿.問 = 答格
        return None
    if 問型 == '二元算式':
        a = _轉數(命中.group(1))
        op_raw = re.sub('\\s+', ' ', 命中.group(2).strip().lower())
        b = _轉數(命中.group(3))
        op = 規['運算表'].get(op_raw)
        if a is None or b is None or (not op):
            return '直接算式問：運算或數值無效'
        if op == '除' and b == 0:
            return '直接算式問：除數不得為零'
        ga, gb = (_新常數格(簿, a), _新常數格(簿, b))
        if op == '加':
            讀者.t += 1
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 答格, [ga, gb]))
        elif op == '減':
            讀者.t += 1
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, ga, [答格, gb]))
        elif op == '乘':
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 答格, ga, 物號, '倍', gb))
        elif op == '除':
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, ga, gb, 物號, '倍', 答格))
        簿.問 = 答格
        return None
    return '直接算式問：未支援算式型'

def 直接算式單句解(題文: str, 主線模組: Any, 模擬模組: Any) -> Tuple[Optional[str], Optional[str]]:
    if not 題文 or not isinstance(題文, str):
        return (None, '直接算式單句解：空題文')
    句們 = 主線模組._句們(題文)
    if len(句們) != 1:
        return (None, '直接算式單句解：非單句題')
    讀者 = 主線模組._讀者()
    讀者.原文 = 題文
    讀者.句們 = 句們
    錯 = 直接算式問(讀者, 句們[0])
    if 錯:
        return (None, 錯)
    _, 表 = 讀者.簿.輸出(None)
    結果 = 模擬模組.模擬(表)
    if not 結果 or 結果[0].get('判') != '答':
        return (None, 結果[0].get('拒因') if 結果 else '直接算式單句解：因果模擬未定')
    return (str(結果[0].get('值')), None)
