# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '速率中斷與有效工時_主線插槽.jsonl'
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
    模糊式 = 結構式 = 速率式 = 中斷式 = 問產式 = None
    with 徑.open('r', encoding='utf-8') as f:
        for 行 in f:
            行 = 行.strip()
            if not 行:
                continue
            d = json.loads(行)
            g = d.get('組別')
            if g == '模糊量詞':
                模糊式 = re.compile(d['正則'])
            elif g == '結構詞規則':
                結構式 = re.compile(d['正則'])
            elif g == '速率句':
                速率式 = re.compile(d['正則'])
            elif g == '工時中斷句':
                中斷式 = re.compile(d['正則'])
            elif g == '問產量':
                問產式 = re.compile(d['正則'])
    _快取規則 = {'模糊式': 模糊式, '結構式': 結構式, '速率式': 速率式, '中斷式': 中斷式, '問產式': 問產式}
    return _快取規則

def _剝結構詞(s: str, 規: Dict[str, Any]) -> str:
    餘 = (s or '').strip()
    式 = 規.get('結構式')
    while 式:
        m = 式.match(餘)
        if not m:
            break
        餘 = 餘[m.end():].strip()
    return 餘

def _詞幹(w: str) -> str:
    低 = (w or '').strip().lower()
    if len(低) > 2 and 低.endswith('s') and (not 低.endswith('ss')):
        return 低[:-1]
    return 低

def _解析全題(句們: List[str], 規: Dict[str, Any]) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    if len(句們) != 2:
        return (None, '速率中斷：僅收兩句式速率與中斷工時')
    s0 = _剝結構詞(句們[0], 規)
    s1 = _剝結構詞(句們[1], 規)
    m率 = 規['速率式'].match(s0)
    m斷 = 規['中斷式'].match(s1)
    if not m率 or not m斷:
        return (None, '速率中斷：句型不符')
    速率值 = Fraction(int(m率.group(1)))
    產物 = _詞幹(m率.group(2))
    率單位 = _詞幹(m率.group(3))
    計畫時 = Fraction(int(m斷.group(1)))
    計單位 = _詞幹(m斷.group(2))
    中斷時 = Fraction(int(m斷.group(3)))
    斷單位 = _詞幹(m斷.group(4))
    if not 率單位 == 計單位 == 斷單位:
        return (None, '速率中斷：時間單位不一致')
    if 中斷時 > 計畫時:
        return (None, '速率中斷：中斷時間大於計畫時間（物理矛盾）')
    return ({'速率': 速率值, '產物': 產物, '計畫時': 計畫時, '中斷時': 中斷時}, None)

def 速率中斷句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '速率中斷句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '速率中斷句：含模糊詞'
    句們 = list(getattr(讀者, '句們', None) or [])
    if len(句們) != 3:
        return '速率中斷句：句數不符'
    模型, 錯 = _解析全題(句們[:-1], 規)
    if 錯 is not None or 模型 is None:
        return 錯 or '速率中斷句：非速率中斷句'
    return None

def 速率中斷問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '速率中斷問：空問句'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '速率中斷問：含模糊詞'
    m問 = 規['問產式'].match(問句.strip())
    if not m問:
        return '速率中斷問：非產量問句'
    句們 = list(getattr(讀者, '句們', None) or [])
    if len(句們) != 3:
        return '速率中斷問：句數不符'
    模型, 錯 = _解析全題(句們[:-1], 規)
    if 錯 is not None or 模型 is None:
        return 錯 or '速率中斷問：無法建立模型'
    if _詞幹(m問.group(1)) != 模型['產物']:
        return '速率中斷問：問句產物與速率產物不符'
    簿 = 讀者.簿
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        未接.clear()
    數號 = 簿.物號('數')
    簿.物註[數號] = '可分'
    拍 = getattr(讀者, 't', 0)
    計格 = 簿.新量名('q')
    簿.量名[計格] = 模型['計畫時']
    斷格 = 簿.新量名('q')
    簿.量名[斷格] = 模型['中斷時']
    效格 = 簿.新量名('q')
    簿.量名[效格] = None
    率格 = 簿.新量名('q')
    簿.量名[率格] = 模型['速率']
    產格 = 簿.新量名('q')
    簿.量名[產格] = None
    編1 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編1, 拍, 計格, [效格, 斷格]))
    簿.行角色[編1] = '有效工時守恆：計畫時間 = 有效工時 + 中斷時間'
    編2 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編2, 拍, 產格, 效格, 數號, '倍', 率格))
    簿.行角色[編2] = '速率產量律：總產量 = 有效工時 × 單位速率'
    簿.問 = 產格
    return None
