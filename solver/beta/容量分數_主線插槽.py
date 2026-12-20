# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '容量分數_主線插槽.jsonl'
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
            elif g == '敘述式':
                敘述式們.append((d['型'], int(d['數數']), re.compile(d['正則'])))
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
    _快取規則 = {'模糊式': 模糊式, '數值式': 數值式, '分子表': 分子表, '分母表': 分母表, '純分數表': 純分數表, '敘述式們': 敘述式們, '問殼們': 問殼們}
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
    簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '容量', '角色': 角色}
    return 名

def _開容量(讀者: Any, i: int, 位: int, 文: str, 容值: Fraction) -> Dict[str, Any]:
    簿 = 讀者.簿
    容號 = 簿.物號('容量')
    簿.物註[容號] = '可分'
    容名 = _登數格(簿, i, 位, 文, 容值, '容器總量')
    狀態 = {'容': 容名, '容號': 容號, '現': None, '剩': None, '已滿度': False}
    讀者.容量分數 = 狀態
    return 狀態

def _接滿度(讀者: Any, 狀態: Dict[str, Any], i: int, 分子名: str, 分母名: str) -> None:
    簿 = 讀者.簿
    比號 = 簿.物號('比率')
    簿.物註[比號] = '可分'
    率名 = 簿.新量名('q')
    簿.量名[率名] = None
    編1 = f'S{i}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編1, 讀者.t, 分子名, 分母名, 比號, '倍', 率名))
    現名 = 簿.新量名('q')
    簿.量名[現名] = None
    編2 = f'S{i}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編2, 讀者.t, 現名, 狀態['容'], 狀態['容號'], '倍', 率名))
    剩名 = 簿.新量名('q')
    簿.量名[剩名] = None
    編3 = f'S{i}.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編3, 讀者.t, 狀態['容'], [現名, 剩名]))
    狀態['現'] = 現名
    狀態['剩'] = 剩名
    狀態['已滿度'] = True

def _找已登格(簿: Any, 值: Fraction, 排除: Optional[str]=None) -> Optional[str]:
    for k, c in 簿.數格.items():
        if k[0] >= 0 and c.get('值') == 值 and c.get('格') and (c.get('格') != 排除):
            return c['格']
    return None

def _從主線已登數格補純詞滿度(讀者: Any, 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    原文 = getattr(讀者, '原文', '') or ''
    if not 原文 or (規['模糊式'] and 規['模糊式'].search(原文)):
        return None
    式表 = {型: 式 for 型, _, 式 in 規['敘述式們']}
    句們 = [s.strip() for s in re.split('[.?!]+', 原文) if s.strip()]
    簿 = 讀者.簿
    未接 = getattr(讀者, '未接', None)
    純詞式 = 式表.get('容併純詞分數')
    if 純詞式 is not None:
        for 句 in 句們:
            m = 純詞式.match(句)
            if not m:
                continue
            容值 = _轉精確數(m.group(1))
            鍵 = re.sub('\\s+', ' ', m.group(2).strip().lower())
            對 = 規['純分數表'].get(鍵)
            if 容值 is None or 容值 <= 0 or (not 對):
                return None
            容格 = _找已登格(簿, 容值)
            if not 容格:
                return None
            if isinstance(未接, set):
                未接.discard(容格)
            容號 = 簿.物號('容量')
            簿.物註[容號] = '可分'
            狀態 = {'容': 容格, '容號': 容號, '現': None, '剩': None, '已滿度': False}
            分子名 = 簿.新量名('q')
            簿.量名[分子名] = Fraction(對[0])
            分母名 = 簿.新量名('q')
            簿.量名[分母名] = Fraction(對[1])
            _接滿度(讀者, 狀態, 0, 分子名, 分母名)
            讀者.容量分數 = 狀態
            return 狀態
    起式 = 式表.get('容量起句')
    續百式 = 式表.get('續百分')
    續分式 = 式表.get('續數字分數')
    if 起式 is None:
        return None
    容值 = None
    for 句 in 句們:
        m = 起式.match(句)
        if m:
            容值 = _轉精確數(m.group(1))
            break
    if 容值 is None or 容值 <= 0:
        return None
    容格 = _找已登格(簿, 容值)
    if not 容格:
        return None
    for 句 in 句們:
        if 續百式:
            mb = 續百式.match(句)
            if mb:
                百分值 = _轉精確數(mb.group(1))
                if 百分值 is None or 百分值 <= 0 or 百分值 > Fraction(100):
                    return None
                百格 = _找已登格(簿, 百分值, 排除=容格)
                if not 百格:
                    return None
                if isinstance(未接, set):
                    未接.discard(容格)
                    未接.discard(百格)
                容號 = 簿.物號('容量')
                簿.物註[容號] = '可分'
                狀態 = {'容': 容格, '容號': 容號, '現': None, '剩': None, '已滿度': False}
                分母名 = 簿.新量名('q')
                簿.量名[分母名] = Fraction(1) if 簿.量名.get(百格) != 百分值 else Fraction(100)
                _接滿度(讀者, 狀態, 1, 百格, 分母名)
                讀者.容量分數 = 狀態
                return 狀態
        if 續分式:
            mf = 續分式.match(句)
            if mf:
                分子值 = _轉精確數(mf.group(1))
                分母值 = _轉精確數(mf.group(2))
                if 分子值 is None or 分母值 is None or 分子值 <= 0 or (分母值 <= 0) or (分子值 > 分母值):
                    return None
                分格 = _找已登格(簿, 分子值, 排除=容格)
                母格 = _找已登格(簿, 分母值, 排除=分格)
                if not 分格 or not 母格:
                    return None
                if isinstance(未接, set):
                    未接.discard(容格)
                    未接.discard(分格)
                    未接.discard(母格)
                容號 = 簿.物號('容量')
                簿.物註[容號] = '可分'
                狀態 = {'容': 容格, '容號': 容號, '現': None, '剩': None, '已滿度': False}
                _接滿度(讀者, 狀態, 1, 分格, 母格)
                讀者.容量分數 = 狀態
                return 狀態
    return None

def _借主線容量狀態(讀者: Any, 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    原文 = getattr(讀者, '原文', '') or ''
    if not 原文:
        return None
    起式 = None
    for 型, _, 式 in 規['敘述式們']:
        if 型 == '容量起句':
            起式 = 式
            break
    if 起式 is None:
        return None
    簿 = 讀者.簿
    for 句 in re.split('[.?!]+', 原文):
        句 = 句.strip()
        if not 句:
            continue
        m = 起式.match(句)
        if not m:
            continue
        容值 = _轉精確數(m.group(1))
        if 容值 is None or 容值 <= 0:
            return None
        候選格 = [c['格'] for k, c in 簿.數格.items() if k[0] >= 0 and c.get('值') == 容值 and c.get('格')]
        if not 候選格:
            return None
        if isinstance(getattr(讀者, '未接', None), set):
            讀者.未接.discard(候選格[0])
        容號 = 簿.物號('容量')
        簿.物註[容號] = '可分'
        狀態 = {'容': 候選格[0], '容號': 容號, '現': None, '剩': None, '已滿度': False}
        讀者.容量分數 = 狀態
        return 狀態
    return None

def 容量分數句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '容量分數句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '容量分數句：含模糊量詞'
    現狀態 = getattr(讀者, '容量分數', None)
    if isinstance(現狀態, dict) and 現狀態.get('已滿度'):
        return '容量分數句：已有完整容量與滿度'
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
        return '容量分數句：非容量分數句型'
    簿 = 讀者.簿
    if 命中型 not in ('容併數詞分數', '容併純詞分數', '續數詞分數') and 規['數值式']:
        if len(規['數值式'].findall(s)) != 預期數數:
            return '容量分數句：句中數字個數不符'
    if 命中型 == '容併數字分數':
        if 現狀態 is not None:
            return '容量分數句：重複開啟容量狀態'
        容值 = _轉精確數(命中.group(1))
        分子值 = _轉精確數(命中.group(2))
        分母值 = _轉精確數(命中.group(3))
        if 容值 is None or 分子值 is None or 分母值 is None:
            return '容量分數句：數值無法解析'
        if 容值 <= 0 or 分子值 <= 0 or 分母值 <= 0 or (分子值 > 分母值):
            return '容量分數句：容量或分數超出合法範圍'
        狀態 = _開容量(讀者, i, 命中.start(1), 命中.group(1), 容值)
        分子名, 分母名 = _登分數對(簿, i, 命中.start(2), 命中.group(2), 分子值, 命中.start(3), 命中.group(3), 分母值, '滿度分子', '滿度分母')
        _接滿度(讀者, 狀態, i, 分子名, 分母名)
        return None
    if 命中型 == '容併百分':
        if 現狀態 is not None:
            return '容量分數句：重複開啟容量狀態'
        容值 = _轉精確數(命中.group(1))
        百分值 = _轉精確數(命中.group(2))
        if 容值 is None or 百分值 is None:
            return '容量分數句：數值無法解析'
        if 容值 <= 0 or 百分值 <= 0 or 百分值 > Fraction(100):
            return '容量分數句：容量或百分比超出合法範圍'
        狀態 = _開容量(讀者, i, 命中.start(1), 命中.group(1), 容值)
        百分名 = _登數格(簿, i, 命中.start(2), 命中.group(2), 百分值, '滿度百分')
        百名 = 簿.新量名('q')
        簿.量名[百名] = Fraction(100)
        _接滿度(讀者, 狀態, i, 百分名, 百名)
        return None
    if 命中型 == '容併數詞分數':
        if 現狀態 is not None:
            return '容量分數句：重複開啟容量狀態'
        if 規['數值式'] and len(規['數值式'].findall(s)) != 1:
            return '容量分數句：句中數字個數不符'
        容值 = _轉精確數(命中.group(1))
        分子整 = 規['分子表'].get(命中.group(2).lower())
        分母整 = 規['分母表'].get(命中.group(3).lower())
        if 容值 is None or not 分子整 or (not 分母整):
            return '容量分數句：數詞分數無法解析'
        if 容值 <= 0 or 分子整 <= 0 or 分母整 <= 0 or (分子整 > 分母整):
            return '容量分數句：容量或分數超出合法範圍'
        狀態 = _開容量(讀者, i, 命中.start(1), 命中.group(1), 容值)
        分子名 = _登數格(簿, i, 命中.start(2), 命中.group(2), Fraction(分子整), '滿度分子')
        分母名 = 簿.新量名('q')
        簿.量名[分母名] = Fraction(分母整)
        _接滿度(讀者, 狀態, i, 分子名, 分母名)
        return None
    if 命中型 == '容併純詞分數':
        if 現狀態 is not None:
            return '容量分數句：重複開啟容量狀態'
        if 規['數值式'] and len(規['數值式'].findall(s)) != 1:
            return '容量分數句：句中數字個數不符'
        容值 = _轉精確數(命中.group(1))
        鍵 = re.sub('\\s+', ' ', 命中.group(2).strip().lower())
        對 = 規['純分數表'].get(鍵)
        if 容值 is None or not 對 or 容值 <= 0:
            return '容量分數句：純詞分數或容量不合法'
        狀態 = _開容量(讀者, i, 命中.start(1), 命中.group(1), 容值)
        分子名 = 簿.新量名('q')
        簿.量名[分子名] = Fraction(對[0])
        分母名 = 簿.新量名('q')
        簿.量名[分母名] = Fraction(對[1])
        _接滿度(讀者, 狀態, i, 分子名, 分母名)
        return None
    if 命中型 == '容量起句':
        if 現狀態 is not None:
            return '容量分數句：重複開啟容量狀態'
        容值 = _轉精確數(命中.group(1))
        if 容值 is None or 容值 <= 0:
            return '容量分數句：容量非正數'
        _開容量(讀者, i, 命中.start(1), 命中.group(1), 容值)
        return None
    if 命中型 == '續數字分數':
        if not isinstance(現狀態, dict):
            現狀態 = _借主線容量狀態(讀者, 規)
        if not isinstance(現狀態, dict):
            return '容量分數句：無前文容量狀態'
        分子值 = _轉精確數(命中.group(1))
        分母值 = _轉精確數(命中.group(2))
        if 分子值 is None or 分母值 is None or 分子值 <= 0 or (分母值 <= 0) or (分子值 > 分母值):
            return '容量分數句：分數超出合法範圍'
        分子名, 分母名 = _登分數對(簿, i, 命中.start(1), 命中.group(1), 分子值, 命中.start(2), 命中.group(2), 分母值, '滿度分子', '滿度分母')
        _接滿度(讀者, 現狀態, i, 分子名, 分母名)
        return None
    if 命中型 == '續百分':
        if not isinstance(現狀態, dict):
            現狀態 = _借主線容量狀態(讀者, 規)
        if not isinstance(現狀態, dict):
            return '容量分數句：無前文容量狀態'
        百分值 = _轉精確數(命中.group(1))
        if 百分值 is None or 百分值 <= 0 or 百分值 > Fraction(100):
            return '容量分數句：百分比超出合法範圍'
        百分名 = _登數格(簿, i, 命中.start(1), 命中.group(1), 百分值, '滿度百分')
        百名 = 簿.新量名('q')
        簿.量名[百名] = Fraction(100)
        _接滿度(讀者, 現狀態, i, 百分名, 百名)
        return None
    if 命中型 == '續數詞分數':
        if not isinstance(現狀態, dict):
            現狀態 = _借主線容量狀態(讀者, 規)
        if not isinstance(現狀態, dict):
            return '容量分數句：無前文容量狀態'
        if 規['數值式'] and len(規['數值式'].findall(s)) != 0:
            return '容量分數句：續數詞分數句含多餘數字'
        分子整 = 規['分子表'].get(命中.group(1).lower())
        分母整 = 規['分母表'].get(命中.group(2).lower())
        if not 分子整 or not 分母整 or 分子整 <= 0 or (分母整 <= 0) or (分子整 > 分母整):
            return '容量分數句：數詞分數超出合法範圍'
        分子名 = _登數格(簿, i, 命中.start(1), 命中.group(1), Fraction(分子整), '滿度分子')
        分母名 = 簿.新量名('q')
        簿.量名[分母名] = Fraction(分母整)
        _接滿度(讀者, 現狀態, i, 分子名, 分母名)
        return None
    return '容量分數句：未知句型'

def 容量分數問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    狀態 = getattr(讀者, '容量分數', None)
    if not isinstance(狀態, dict) or not 狀態.get('已滿度'):
        狀態 = _從主線已登數格補純詞滿度(讀者, 規)
    if not isinstance(狀態, dict) or not 狀態.get('已滿度'):
        return '容量分數問：前文無完整容量分數記錄'
    if not 問句 or not isinstance(問句, str):
        return '容量分數問：空問句'
    if 規['模糊式'] and 規['模糊式'].search(問句):
        return '容量分數問：問句含模糊量詞'
    命中型 = ''
    for 型, 式 in 規['問殼們']:
        if 式.search(問句.strip()):
            命中型 = 型
            break
    if not 命中型:
        return '容量分數問：非支援容量分數問句'
    if 命中型 == '剩餘':
        讀者.簿.問 = 狀態['剩']
        return None
    if 命中型 == '現量':
        讀者.簿.問 = 狀態['現']
        return None
    return '容量分數問：未知問型'
