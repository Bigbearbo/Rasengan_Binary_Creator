# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '數字謎_主線插槽.jsonl'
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
    分子表: Dict[str, int] = {}
    分母表: Dict[str, int] = {}
    純分數表: Dict[str, List[int]] = {}
    加減表: Dict[str, str] = {}
    乘除表: Dict[str, str] = {}
    敘述式們: List[Tuple[str, int, re.Pattern]] = []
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
            elif g == '分子詞表':
                分子表 = d['映射']
            elif g == '分母詞表':
                分母表 = d['映射']
            elif g == '純詞分數表':
                純分數表 = d['映射']
            elif g == '加減詞表':
                加減表 = d['映射']
            elif g == '乘除詞表':
                乘除表 = d['映射']
            elif g == '敘述式':
                敘述式們.append((d['型'], int(d['數數']), re.compile(d['正則'])))
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
    _快取規則 = {'模糊式': 模糊式, '數值式': 數值式, '分子表': 分子表, '分母表': 分母表, '純分數表': 純分數表, '加減表': 加減表, '乘除表': 乘除表, '敘述式們': 敘述式們, '問殼們': 問殼們}
    return _快取規則

def _轉精確數(s: str) -> Optional[Fraction]:
    try:
        return Fraction(s.replace(',', '').strip())
    except Exception:
        return None

def _分數併格() -> bool:
    try:
        import 每句出事實 as _M
        return len(_M._數們('3/8')) == 1
    except Exception:
        return False

def _登分數對(簿: Any, i: int, 位1: int, 文1: str, 值1: Fraction, 位2: int, 文2: str, 值2: Fraction, 角色1: str, 角色2: str) -> Tuple[str, str]:
    if _分數併格():
        分名 = _登數格(簿, i, 位1, f'{文1}/{文2}', Fraction(f'{文1}/{文2}'), 角色1)
        一名 = 簿.新量名('q')
        簿.量名[一名] = Fraction(1)
        return (分名, 一名)
    return (_登數格(簿, i, 位1, 文1, 值1, 角色1), _登數格(簿, i, 位2, 文2, 值2, 角色2))

def _登數格(簿: Any, i: int, 位: int, 文: str, 值: Fraction, 角色: str) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}
    return 名

def _開數謎(讀者: Any) -> Dict[str, Any]:
    簿 = 讀者.簿
    數號 = 簿.物號('數')
    簿.物註[數號] = '可分'
    原名 = 簿.新量名('q')
    簿.量名[原名] = None
    狀態 = {'原': 原名, '現': 原名, '數號': 數號, '已封': False}
    讀者.數謎 = 狀態
    return 狀態

def _接乘除(讀者: Any, 狀態: Dict[str, Any], i: int, 運算: str, 係數名: str) -> None:
    簿 = 讀者.簿
    次名 = 簿.新量名('q')
    簿.量名[次名] = None
    編 = f'S{i}.{len(簿.事實) + 1}'
    if 運算 == '乘':
        簿.事實.append(('比較', 編, 讀者.t, 次名, 狀態['現'], 狀態['數號'], '倍', 係數名))
    else:
        簿.事實.append(('比較', 編, 讀者.t, 狀態['現'], 次名, 狀態['數號'], '倍', 係數名))
    狀態['現'] = 次名

def _接加減(讀者: Any, 狀態: Dict[str, Any], i: int, 運算: str, 差名: str, 結果值: Optional[Tuple[int, str, Fraction]]=None) -> None:
    簿 = 讀者.簿
    if 結果值 is not None:
        位, 文, 值 = 結果值
        次名 = _登數格(簿, i, 位, 文, 值, '數謎結果')
        狀態['已封'] = True
    else:
        次名 = 簿.新量名('q')
        簿.量名[次名] = None
    編 = f'S{i}.{len(簿.事實) + 1}'
    if 運算 == '加':
        簿.事實.append(('加總', 編, 讀者.t, 次名, [狀態['現'], 差名]))
    else:
        簿.事實.append(('加總', 編, 讀者.t, 狀態['現'], [次名, 差名]))
    狀態['現'] = 次名

def _封分數謎(讀者: Any, i: int, 分子名: str, 分母名: str, 果位: int, 果文: str, 果值: Fraction) -> None:
    簿 = 讀者.簿
    狀態 = _開數謎(讀者)
    比號 = 簿.物號('比率')
    簿.物註[比號] = '可分'
    率名 = 簿.新量名('q')
    簿.量名[率名] = None
    編1 = f'S{i}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編1, 讀者.t, 分子名, 分母名, 比號, '倍', 率名))
    果名 = _登數格(簿, i, 果位, 果文, 果值, '數謎結果')
    編2 = f'S{i}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編2, 讀者.t, 果名, 狀態['原'], 狀態['數號'], '倍', 率名))
    狀態['現'] = 果名
    狀態['已封'] = True

def 數字謎句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '數字謎句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '數字謎句：含模糊量詞'
    現狀態 = getattr(讀者, '數謎', None)
    if isinstance(現狀態, dict) and 現狀態.get('已封'):
        return '數字謎句：數字謎已封口'
    命中型 = ''
    預期數數 = 0
    命中 = None
    for 型, 數數, 式 in 規['敘述式們']:
        m = 式.match(s)
        if m:
            命中型 = 型
            預期數數 = 數數
            命中 = m
            break
    if 命中 is None:
        return '數字謎句：非數字謎句型'
    簿 = 讀者.簿
    if 命中型 not in ('數詞分數果', '純詞分數果') and 規['數值式']:
        if len(規['數值式'].findall(s)) != 預期數數:
            return '數字謎句：句中數字個數不符'
    if 命中型 == '起乘除加減果':
        if 現狀態 is not None:
            return '數字謎句：重複開啟數字謎'
        乘除詞 = 規['乘除表'].get(命中.group(1).lower())
        係值 = _轉精確數(命中.group(2))
        加減詞 = 規['加減表'].get(命中.group(3).lower())
        差值 = _轉精確數(命中.group(4))
        果值 = _轉精確數(命中.group(5))
        if not 乘除詞 or not 加減詞 or 係值 is None or (差值 is None) or (果值 is None):
            return '數字謎句：數值或運算詞無法解析'
        if 係值 == 0:
            return '數字謎句：乘數或除數不得為零'
        狀態 = _開數謎(讀者)
        係名 = _登數格(簿, i, 命中.start(2), 命中.group(2), 係值, '數謎係數')
        _接乘除(讀者, 狀態, i, 乘除詞, 係名)
        差名 = _登數格(簿, i, 命中.start(4), 命中.group(4), 差值, '數謎加減數')
        _接加減(讀者, 狀態, i, 加減詞, 差名, (命中.start(5), 命中.group(5), 果值))
        return None
    if 命中型 == '起乘除步加減':
        if 現狀態 is not None:
            return '數字謎句：重複開啟數字謎'
        乘除詞 = 規['乘除表'].get(命中.group(1).lower())
        係值 = _轉精確數(命中.group(2))
        差值 = _轉精確數(命中.group(3))
        加減詞 = 規['加減表'].get(命中.group(4).lower())
        if not 乘除詞 or not 加減詞 or 係值 is None or (差值 is None):
            return '數字謎句：數值或運算詞無法解析'
        if 係值 == 0:
            return '數字謎句：乘數或除數不得為零'
        狀態 = _開數謎(讀者)
        係名 = _登數格(簿, i, 命中.start(2), 命中.group(2), 係值, '數謎係數')
        _接乘除(讀者, 狀態, i, 乘除詞, 係名)
        差名 = _登數格(簿, i, 命中.start(3), 命中.group(3), 差值, '數謎加減數')
        _接加減(讀者, 狀態, i, 加減詞, 差名)
        return None
    if 命中型 == '起乘除':
        if 現狀態 is not None:
            return '數字謎句：重複開啟數字謎'
        if 命中.group(1) is not None:
            詞 = 命中.group(1).lower()
            係文, 係位 = (命中.group(2), 命中.start(2))
        else:
            詞 = 命中.group(3).lower()
            係文, 係位 = (命中.group(4), 命中.start(4))
        乘除詞 = 規['乘除表'].get(詞)
        係值 = _轉精確數(係文)
        if not 乘除詞 or 係值 is None or 係值 == 0:
            return '數字謎句：係數不合法'
        狀態 = _開數謎(讀者)
        係名 = _登數格(簿, i, 係位, 係文, 係值, '數謎係數')
        _接乘除(讀者, 狀態, i, 乘除詞, 係名)
        return None
    if 命中型 == '步加減果':
        if not isinstance(現狀態, dict):
            return '數字謎句：無前文數字謎狀態'
        if 命中.group(1) is not None:
            差文, 差位, 詞 = (命中.group(1), 命中.start(1), 命中.group(2).lower())
        else:
            詞, 差文, 差位 = (命中.group(3).lower(), 命中.group(4), 命中.start(4))
        果文, 果位 = (命中.group(5), 命中.start(5))
        加減詞 = 規['加減表'].get(詞)
        差值 = _轉精確數(差文)
        果值 = _轉精確數(果文)
        if not 加減詞 or 差值 is None or 果值 is None:
            return '數字謎句：加減或結果數值不合法'
        差名 = _登數格(簿, i, 差位, 差文, 差值, '數謎加減數')
        _接加減(讀者, 現狀態, i, 加減詞, 差名, (果位, 果文, 果值))
        return None
    if 命中型 == '步加減':
        if not isinstance(現狀態, dict):
            return '數字謎句：無前文數字謎狀態'
        if 命中.group(1) is not None:
            差文, 差位, 詞 = (命中.group(1), 命中.start(1), 命中.group(2).lower())
        else:
            詞, 差文, 差位 = (命中.group(3).lower(), 命中.group(4), 命中.start(4))
        加減詞 = 規['加減表'].get(詞)
        差值 = _轉精確數(差文)
        if not 加減詞 or 差值 is None:
            return '數字謎句：加減數值不合法'
        差名 = _登數格(簿, i, 差位, 差文, 差值, '數謎加減數')
        _接加減(讀者, 現狀態, i, 加減詞, 差名)
        return None
    if 命中型 == '結果':
        if not isinstance(現狀態, dict):
            return '數字謎句：無前文數字謎狀態'
        果文, 果位 = (命中.group(1), 命中.start(1))
        果值 = _轉精確數(果文)
        if 果值 is None:
            return '數字謎句：結果數值不合法'
        現名 = 現狀態['現']
        簿.量名[現名] = 果值
        簿.數格[i, 果位] = {'格': 現名, '值': 果值, '文': 果文, '主': '', '物': '數', '角色': '數謎結果'}
        現狀態['已封'] = True
        return None
    if 命中型 == '數字分數果':
        if 現狀態 is not None:
            return '數字謎句：重複開啟數字謎'
        分子值 = _轉精確數(命中.group(1))
        分母值 = _轉精確數(命中.group(2))
        果值 = _轉精確數(命中.group(3))
        if 分子值 is None or 分母值 is None or 果值 is None:
            return '數字謎句：分數數值無法解析'
        if 分子值 == 0 or 分母值 == 0:
            return '數字謎句：分數分子或分母不得為零'
        分子名, 分母名 = _登分數對(簿, i, 命中.start(1), 命中.group(1), 分子值, 命中.start(2), 命中.group(2), 分母值, '分數分子', '分數分母')
        _封分數謎(讀者, i, 分子名, 分母名, 命中.start(3), 命中.group(3), 果值)
        return None
    if 命中型 == '數詞分數果':
        if 現狀態 is not None:
            return '數字謎句：重複開啟數字謎'
        分子整 = 規['分子表'].get(命中.group(1).lower())
        分母整 = 規['分母表'].get(命中.group(2).lower())
        果值 = _轉精確數(命中.group(3))
        if not 分子整 or not 分母整 or 果值 is None:
            return '數字謎句：數詞分數無法解析'
        if 規['數值式'] and len(規['數值式'].findall(s)) != 1:
            return '數字謎句：數詞分數句含多餘數字'
        分子名 = _登數格(簿, i, 命中.start(1), 命中.group(1), Fraction(分子整), '分數分子')
        分母名 = 簿.新量名('q')
        簿.量名[分母名] = Fraction(分母整)
        _封分數謎(讀者, i, 分子名, 分母名, 命中.start(3), 命中.group(3), 果值)
        return None
    if 命中型 == '純詞分數果':
        if 現狀態 is not None:
            return '數字謎句：重複開啟數字謎'
        鍵 = re.sub('\\s+', ' ', 命中.group(1).strip().lower())
        對 = 規['純分數表'].get(鍵)
        果值 = _轉精確數(命中.group(2))
        if not 對 or 果值 is None:
            return '數字謎句：純詞分數無法解析'
        if 規['數值式'] and len(規['數值式'].findall(s)) != 1:
            return '數字謎句：純詞分數句含多餘數字'
        分子名 = 簿.新量名('q')
        簿.量名[分子名] = Fraction(對[0])
        分母名 = 簿.新量名('q')
        簿.量名[分母名] = Fraction(對[1])
        _封分數謎(讀者, i, 分子名, 分母名, 命中.start(2), 命中.group(2), 果值)
        return None
    return '數字謎句：未知句型'

def 數字謎問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    狀態 = getattr(讀者, '數謎', None)
    if not isinstance(狀態, dict):
        return '數字謎問：前文無數字謎記錄'
    if not 狀態.get('已封'):
        return '數字謎問：前文缺少結果值'
    if not 問句 or not isinstance(問句, str):
        return '數字謎問：空問句'
    if 規['模糊式'] and 規['模糊式'].search(問句):
        return '數字謎問：問句含模糊量詞'
    命中 = False
    for _, 式 in 規['問殼們']:
        if 式.match(問句.strip()):
            命中 = True
            break
    if not 命中:
        return '數字謎問：非支援數字謎問句'
    讀者.簿.問 = 狀態['原']
    return None
