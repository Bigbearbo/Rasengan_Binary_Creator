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
            elif g == '數值位式':
                數值式 = re.compile(d['正則'])
    _快取規則 = {'複利式': 複利式, '模糊式': 模糊式, '敘述式們': 敘述式們, '問殼們': 問殼們, '數值式': 數值式}
    return _快取規則

def _轉精確數(s: str) -> Optional[Fraction]:
    try:
        return Fraction(s.replace(',', '').strip())
    except Exception:
        return None

def 單利句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '單利句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['複利式'] and 規['複利式'].search(原文):
        return '單利句：複利或非年計息不歸單利'
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '單利句：含模糊量詞'
    命中 = None
    for _, 式 in 規['敘述式們']:
        m = 式.search(s)
        if m:
            命中 = m
            break
    if 命中 is None:
        return '單利句：非單利敘述句'
    if 規['數值式'] and len(規['數值式'].findall(s)) != 3:
        return '單利句：句中數字個數非三個'
    本值 = _轉精確數(命中.group(1))
    率百分 = _轉精確數(命中.group(2))
    年值 = _轉精確數(命中.group(3))
    if 本值 is None or 率百分 is None or 年值 is None:
        return '單利句：數值無法解析'
    if 本值 <= 0 or 率百分 <= 0 or 率百分 > Fraction(100) or (年值 <= 0):
        return '單利句：本金、利率或年數超出合法範圍'
    簿 = 讀者.簿
    本名 = 簿.新量名('q')
    百分名 = 簿.新量名('q')
    年名 = 簿.新量名('q')
    簿.量名[本名] = 本值
    簿.量名[百分名] = 率百分
    簿.量名[年名] = 年值
    簿.數格[i, 命中.start(1)] = {'格': 本名, '值': 本值, '文': 命中.group(1), '主': '', '物': '元', '角色': '單利本金'}
    簿.數格[i, 命中.start(2)] = {'格': 百分名, '值': 率百分, '文': 命中.group(2), '主': '', '物': '百分率', '角色': '單利利率'}
    簿.數格[i, 命中.start(3)] = {'格': 年名, '值': 年值, '文': 命中.group(3), '主': '', '物': '年', '角色': '單利年數'}
    百名 = 簿.新量名('q')
    簿.量名[百名] = Fraction(100)
    率名 = 簿.新量名('q')
    簿.量名[率名] = None
    比號 = 簿.物號('比率')
    簿.物註[比號] = '可分'
    編1 = f'S{i}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編1, 讀者.t, 百分名, 百名, 比號, '倍', 率名))
    元號 = 簿.物號('元')
    簿.物註[元號] = '可分'
    年息名 = 簿.新量名('q')
    簿.量名[年息名] = None
    編2 = f'S{i}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編2, 讀者.t, 年息名, 本名, 元號, '倍', 率名))
    總息名 = 簿.新量名('q')
    簿.量名[總息名] = None
    編3 = f'S{i}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編3, 讀者.t, 總息名, 年息名, 元號, '倍', 年名))
    讀者.單利 = {'本': 本名, '息': 總息名, '年': 年值, '元號': 元號}
    return None

def 單利問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    單利 = getattr(讀者, '單利', None)
    if not isinstance(單利, dict):
        return '單利問：前文無單利記錄'
    if not 問句 or not isinstance(問句, str):
        return '單利問：空問句'
    if 規['複利式'] and 規['複利式'].search(問句):
        return '單利問：問句含複利禁詞'
    if 規['模糊式'] and 規['模糊式'].search(問句):
        return '單利問：問句含模糊量詞'
    if 規['數值式']:
        問數們 = [_轉精確數(x) for x in 規['數值式'].findall(問句)]
        for 數 in 問數們:
            if 數 is not None and 數 != 單利['年']:
                return '單利問：問句年數與題身不一致'
    命中型 = ''
    for 型, 式 in 規['問殼們']:
        if 式.search(問句.strip()):
            命中型 = 型
            break
    if not 命中型:
        return '單利問：非支援單利問句'
    簿 = 讀者.簿
    if 命中型 == '利息':
        簿.問 = 單利['息']
        return None
    if 命中型 == '本利和':
        總名 = 簿.新量名('q')
        簿.量名[總名] = None
        編 = f'Q.{len(簿.事實) + 1}'
        簿.事實.append(('加總', 編, 讀者.t, 總名, [單利['本'], 單利['息']]))
        簿.問 = 總名
        return None
    return '單利問：未知問型'
