# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '單利_主線插槽.jsonl'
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
    複利式 = None
    模糊式 = None
    問句年式 = None
    敘述式們: List[Tuple[str, re.Pattern]] = []
    問殼們: List[Tuple[str, re.Pattern]] = []
    數值式 = None
    with 徑.open('r', encoding='utf-8') as f:
        for 行 in f:
            行 = 行.strip()
            if not 行:
                continue
            d = json.loads(行)
            g = d.get('組別')
            if g == '複利禁詞':
                複利式 = re.compile(d['正則'])
            elif g == '模糊量詞':
                模糊式 = re.compile(d['正則'])
            elif g == '單利敘述式':
                敘述式們.append((d['型'], re.compile(d['正則'])))
            elif g == '單利問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
            elif g == '問句年式':
                問句年式 = re.compile(d['正則'])
            elif g == '數值位式':
                數值式 = re.compile(d['正則'])
    _快取規則 = {'複利式': 複利式, '模糊式': 模糊式, '敘述式們': 敘述式們, '問殼們': 問殼們, '問句年式': 問句年式, '數值式': 數值式}
    return _快取規則

def _轉精確數(s: str) -> Optional[Fraction]:
    try:
        return Fraction(s.replace(',', '').strip())
    except Exception:
        return None

def _寫年息事實(簿: Any, i: int, t: int, 本名: str, 百分名: str) -> Tuple[str, str]:
    百名 = 簿.新量名('q')
    簿.量名[百名] = Fraction(100)
    率名 = 簿.新量名('q')
    簿.量名[率名] = None
    比號 = 簿.物號('比率')
    簿.物註[比號] = '可分'
    編1 = f'S{i}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編1, t, 百分名, 百名, 比號, '倍', 率名))
    元號 = 簿.物號('元')
    簿.物註[元號] = '可分'
    年息名 = 簿.新量名('q')
    簿.量名[年息名] = None
    編2 = f'S{i}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編2, t, 年息名, 本名, 元號, '倍', 率名))
    return (年息名, 元號)

def _找前文本金格(讀者: Any) -> Optional[str]:
    簿 = 讀者.簿
    候選: List[str] = []
    for k, c in sorted(簿.數格.items()):
        if k[0] < 0 or not c.get('格'):
            continue
        格 = c['格']
        值 = 簿.量名.get(格)
        if 值 is None:
            值 = c.get('值')
        if 值 is not None and 值 > 0:
            候選.append(格)
    if len(候選) != 1:
        return None
    格 = 候選[0]
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        未接.discard(格)
    return 格

def 單利句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '單利句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['複利式'] and 規['複利式'].search(原文):
        return '單利句：複利或非年計息不歸單利'
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '單利句：含模糊量詞'
    命中型 = ''
    命中 = None
    for 型, 式 in 規['敘述式們']:
        m = 式.search(s)
        if m:
            命中型 = 型
            命中 = m
            break
    if 命中 is None:
        return '單利句：非單利敘述句'
    數數 = len(規['數值式'].findall(s)) if 規['數值式'] else 0
    簿 = 讀者.簿
    if 命中型 == '本率年':
        if 數數 != 3:
            return '單利句：句中數字個數非三個'
        本值 = _轉精確數(命中.group(1))
        率百分 = _轉精確數(命中.group(2))
        年值 = _轉精確數(命中.group(3))
        if 本值 is None or 率百分 is None or 年值 is None:
            return '單利句：數值無法解析'
        if 本值 <= 0 or 率百分 <= 0 or 率百分 > Fraction(100) or (年值 <= 0):
            return '單利句：本金、利率或年數超出合法範圍'
        本名 = 簿.新量名('q')
        百分名 = 簿.新量名('q')
        年名 = 簿.新量名('q')
        簿.量名[本名] = 本值
        簿.量名[百分名] = 率百分
        簿.量名[年名] = 年值
        簿.數格[i, 命中.start(1)] = {'格': 本名, '值': 本值, '文': 命中.group(1), '主': '', '物': '元', '角色': '單利本金'}
        簿.數格[i, 命中.start(2)] = {'格': 百分名, '值': 率百分, '文': 命中.group(2), '主': '', '物': '百分率', '角色': '單利利率'}
        簿.數格[i, 命中.start(3)] = {'格': 年名, '值': 年值, '文': 命中.group(3), '主': '', '物': '年', '角色': '單利年數'}
        年息名, 元號 = _寫年息事實(簿, i, 讀者.t, 本名, 百分名)
        總息名 = 簿.新量名('q')
        簿.量名[總息名] = None
        編3 = f'S{i}.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編3, 讀者.t, 總息名, 年息名, 元號, '倍', 年名))
        讀者.單利 = {'本': 本名, '年息': 年息名, '息': 總息名, '年': 年值, '元號': 元號}
        return None
    if 命中型 == '本率無年':
        if 數數 != 2:
            return '單利句：本率無年句中數字個數非二個'
        本值 = _轉精確數(命中.group(1))
        率百分 = _轉精確數(命中.group(2))
        if 本值 is None or 率百分 is None:
            return '單利句：數值無法解析'
        if 本值 <= 0 or 率百分 <= 0 or 率百分 > Fraction(100):
            return '單利句：本金或利率超出合法範圍'
        本名 = 簿.新量名('q')
        百分名 = 簿.新量名('q')
        簿.量名[本名] = 本值
        簿.量名[百分名] = 率百分
        簿.數格[i, 命中.start(1)] = {'格': 本名, '值': 本值, '文': 命中.group(1), '主': '', '物': '元', '角色': '單利本金'}
        簿.數格[i, 命中.start(2)] = {'格': 百分名, '值': 率百分, '文': 命中.group(2), '主': '', '物': '百分率', '角色': '單利利率'}
        年息名, 元號 = _寫年息事實(簿, i, 讀者.t, 本名, 百分名)
        讀者.單利 = {'本': 本名, '年息': 年息名, '息': None, '年': None, '元號': 元號}
        return None
    if 命中型 == '利率句':
        if 數數 != 1:
            return '單利句：利率句中數字個數非一個'
        率百分 = _轉精確數(命中.group(1))
        if 率百分 is None or 率百分 <= 0 or 率百分 > Fraction(100):
            return '單利句：利率超出合法範圍'
        本名 = _找前文本金格(讀者)
        if not 本名:
            return '單利句：前文無唯一本金格'
        百分名 = 簿.新量名('q')
        簿.量名[百分名] = 率百分
        簿.數格[i, 命中.start(1)] = {'格': 百分名, '值': 率百分, '文': 命中.group(1), '主': '', '物': '百分率', '角色': '單利利率'}
        年息名, 元號 = _寫年息事實(簿, i, 讀者.t, 本名, 百分名)
        讀者.單利 = {'本': 本名, '年息': 年息名, '息': None, '年': None, '元號': 元號}
        return None
    return '單利句：未知敘述型'

def _格已除百(簿: Any, 格: str) -> bool:
    for f in getattr(簿, '事實', []) or []:
        if isinstance(f, tuple) and len(f) >= 5 and (f[0] == '加總') and (f[3] == 格):
            return True
    return False

def _借已登格(讀者: Any, 值: Fraction, 已收: set) -> Optional[Tuple[str, bool]]:
    簿 = 讀者.簿
    for k, c in sorted(簿.數格.items()):
        if k[0] < 0 or not c.get('格'):
            continue
        格 = c['格']
        if 格 in 已收:
            continue
        已換 = _格已除百(簿, 格)
        實值 = 簿.量名.get(格)
        if 實值 == 值 or c.get('值') == 值 or (已換 and c.get('值') == 值):
            if 實值 is None and (not 已換):
                簿.量名[格] = 值
            已收.add(格)
            未接 = getattr(讀者, '未接', None)
            if isinstance(未接, set):
                未接.discard(格)
            return (格, 已換)
    return None

def _寫年息由已除百率(簿: Any, i: int, t: int, 本名: str, 率名: str) -> Tuple[str, str]:
    元號 = 簿.物號('元')
    簿.物註[元號] = '可分'
    年息名 = 簿.新量名('q')
    簿.量名[年息名] = None
    編 = f'S{i}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 年息名, 本名, 元號, '倍', 率名))
    return (年息名, 元號)

def _從前文補單利(讀者: Any, 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    原文 = getattr(讀者, '原文', '') or ''
    if 規['複利式'] and 規['複利式'].search(原文):
        return None
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return None
    句們 = (getattr(讀者, '句們', None) or [])[:-1]
    if not 句們:
        return None
    簿 = 讀者.簿
    已收: set = set()
    for idx, s in enumerate(句們):
        st = (s or '').strip()
        if not st:
            continue
        for 型, 式 in 規['敘述式們']:
            m = 式.search(st)
            if not m:
                continue
            if 型 == '本率年':
                本值 = _轉精確數(m.group(1))
                率百分 = _轉精確數(m.group(2))
                年值 = _轉精確數(m.group(3))
                if not (本值 and 率百分 and 年值 and (本值 > 0) and (0 < 率百分 <= Fraction(100)) and (年值 > 0)):
                    return None
                r本 = _借已登格(讀者, 本值, 已收)
                r率 = _借已登格(讀者, 率百分, 已收)
                r年 = _借已登格(讀者, 年值, 已收)
                if not (r本 and r率 and r年):
                    return None
                本名, _ = r本
                百分名, 率已換 = r率
                年名, _ = r年
                年息名, 元號 = _寫年息由已除百率(簿, idx, 讀者.t, 本名, 百分名) if 率已換 else _寫年息事實(簿, idx, 讀者.t, 本名, 百分名)
                總息名 = 簿.新量名('q')
                簿.量名[總息名] = None
                簿.事實.append(('比較', f'S{idx}.{len(簿.事實) + 1}', 讀者.t, 總息名, 年息名, 元號, '倍', 年名))
                讀者.單利 = {'本': 本名, '年息': 年息名, '息': 總息名, '年': 年值, '元號': 元號}
                return 讀者.單利
            if 型 == '本率無年':
                本值 = _轉精確數(m.group(1))
                率百分 = _轉精確數(m.group(2))
                if not (本值 and 率百分 and (本值 > 0) and (0 < 率百分 <= Fraction(100))):
                    return None
                r本 = _借已登格(讀者, 本值, 已收)
                r率 = _借已登格(讀者, 率百分, 已收)
                if not (r本 and r率):
                    return None
                本名, _ = r本
                百分名, 率已換 = r率
                年息名, 元號 = _寫年息由已除百率(簿, idx, 讀者.t, 本名, 百分名) if 率已換 else _寫年息事實(簿, idx, 讀者.t, 本名, 百分名)
                讀者.單利 = {'本': 本名, '年息': 年息名, '息': None, '年': None, '元號': 元號}
                return 讀者.單利
            if 型 == '利率句':
                率百分 = _轉精確數(m.group(1))
                if not (率百分 and 0 < 率百分 <= Fraction(100)):
                    return None
                r率 = _借已登格(讀者, 率百分, 已收)
                if not r率:
                    return None
                百分名, 率已換 = r率
                候選 = []
                for k, c in sorted(簿.數格.items()):
                    if k[0] < 0 or not c.get('格') or c['格'] in 已收:
                        continue
                    v = 簿.量名.get(c['格']) or c.get('值')
                    if v is not None and v > 0:
                        候選.append(c['格'])
                if len(候選) != 1:
                    return None
                本名 = 候選[0]
                已收.add(本名)
                未接 = getattr(讀者, '未接', None)
                if isinstance(未接, set):
                    未接.discard(本名)
                年息名, 元號 = _寫年息由已除百率(簿, idx, 讀者.t, 本名, 百分名) if 率已換 else _寫年息事實(簿, idx, 讀者.t, 本名, 百分名)
                讀者.單利 = {'本': 本名, '年息': 年息名, '息': None, '年': None, '元號': 元號}
                return 讀者.單利
    return None

def 單利問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    單利 = getattr(讀者, '單利', None)
    if not isinstance(單利, dict):
        單利 = _從前文補單利(讀者, 規)
    if not isinstance(單利, dict):
        return '單利問：前文無單利記錄'
    if not 問句 or not isinstance(問句, str):
        return '單利問：空問句'
    if 規['複利式'] and 規['複利式'].search(問句):
        return '單利問：問句含複利禁詞'
    if 規['模糊式'] and 規['模糊式'].search(問句):
        return '單利問：問句含模糊量詞'
    命中型 = ''
    for 型, 式 in 規['問殼們']:
        if 式.search(問句.strip()):
            命中型 = 型
            break
    if not 命中型:
        return '單利問：非支援單利問句'
    簿 = 讀者.簿
    總息名 = 單利.get('息')
    if 總息名 is None:
        if not 規['問句年式']:
            return '單利問：缺問句年式'
        m年 = 規['問句年式'].search(問句)
        if not m年:
            return '單利問：題身與問句皆缺年數'
        年值 = _轉精確數(m年.group(1))
        if 年值 is None or 年值 <= 0:
            return '單利問：問句年數非法'
        年名 = 簿.新量名('q')
        簿.量名[年名] = 年值
        總息名 = 簿.新量名('q')
        簿.量名[總息名] = None
        編 = f'Q.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編, 讀者.t, 總息名, 單利['年息'], 單利['元號'], '倍', 年名))
        單利['息'] = 總息名
        單利['年'] = 年值
    elif 規['數值式']:
        問數們 = [_轉精確數(x) for x in 規['數值式'].findall(問句)]
        for 數 in 問數們:
            if 數 is not None and 數 != 單利['年']:
                return '單利問：問句年數與題身不一致'
    if 命中型 == '利息':
        簿.問 = 總息名
        return None
    if 命中型 == '本利和':
        總名 = 簿.新量名('q')
        簿.量名[總名] = None
        編 = f'Q.{len(簿.事實) + 1}'
        簿.事實.append(('加總', 編, 讀者.t, 總名, [單利['本'], 總息名]))
        簿.問 = 總名
        return None
    return '單利問：未知問型'
