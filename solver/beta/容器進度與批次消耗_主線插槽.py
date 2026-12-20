# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '容器進度與批次消耗_主線插槽.jsonl'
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
    鍵們 = ('模糊量詞', '結構詞規則', '進度總量句', '進度完成句', '問待完成', '容器數句', '每容器量句', '被動消耗句', '問剩餘物')
    規: Dict[str, Any] = {k: None for k in 鍵們}
    with 徑.open('r', encoding='utf-8') as f:
        for 行 in f:
            行 = 行.strip()
            if not 行:
                continue
            d = json.loads(行)
            g = d.get('組別')
            if g in 規:
                規[g] = re.compile(d['正則'])
    _快取規則 = 規
    return _快取規則

def _剝結構詞(s: str, 規: Dict[str, Any]) -> str:
    餘 = (s or '').strip()
    式 = 規.get('結構詞規則')
    while 式:
        m = 式.match(餘)
        if not m:
            break
        餘 = 餘[m.end():].strip()
    return 餘

def _詞幹(w: str) -> str:
    低 = (w or '').strip().lower()
    if len(低) > 3 and (低.endswith('es') and len(低) > 3 and (低[-3] == 'i')):
        return 低[:-3] + 'y'
    if len(低) > 2 and 低.endswith('es') and (低[-3] in ('s', 'x', 'z') or 低[-4:-2] in ('ch', 'sh')):
        return 低[:-2]
    if len(低) > 2 and 低.endswith('s') and (not 低.endswith('ss')):
        return 低[:-1]
    return 低

def _解析進度(句們: List[str], 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if len(句們) != 2:
        return None
    m總 = 規['進度總量句'].match(_剝結構詞(句們[0], 規))
    m完 = 規['進度完成句'].match(_剝結構詞(句們[1], 規))
    if not m總 or not m完:
        return None
    物1 = _詞幹(m總.group(2))
    物2 = _詞幹(m完.group(3))
    if 物1 != 物2:
        return None
    總值 = Fraction(int(m總.group(1)))
    完值 = Fraction(int(m完.group(2)))
    if 完值 > 總值:
        return None
    return {'型': '進度', '物': 物1, '總': 總值, '完': 完值}

def _解析批次消耗(句們: List[str], 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if len(句們) != 3:
        return None
    m容 = 規['容器數句'].match(_剝結構詞(句們[0], 規))
    m每 = 規['每容器量句'].match(_剝結構詞(句們[1], 規))
    m消 = 規['被動消耗句'].match(_剝結構詞(句們[2], 規))
    if not m容 or not m每 or (not m消):
        return None
    if _詞幹(m容.group(2)) != _詞幹(m每.group(1)):
        return None
    物1 = _詞幹(m每.group(3))
    物2 = _詞幹(m消.group(2))
    if 物1 != 物2:
        return None
    容數 = Fraction(int(m容.group(1)))
    每量 = Fraction(int(m每.group(2)))
    消量 = Fraction(int(m消.group(1)))
    return {'型': '批次消耗', '物': 物1, '容數': 容數, '每量': 每量, '消量': 消量}

def 容進句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '容進句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊量詞'] and 規['模糊量詞'].search(原文):
        return '容進句：含模糊詞'
    句們 = list(getattr(讀者, '句們', None) or [])
    if len(句們) < 3:
        return '容進句：句數不足'
    if _解析進度(句們[:-1], 規) or _解析批次消耗(句們[:-1], 規):
        return None
    return '容進句：非進度或批次消耗句'

def 容進問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '容進問：空問句'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊量詞'] and 規['模糊量詞'].search(原文):
        return '容進問：含模糊詞'
    句們 = list(getattr(讀者, '句們', None) or [])
    if len(句們) < 3:
        return '容進問：句數不足'
    問淨 = 問句.strip()
    簿 = 讀者.簿
    拍 = getattr(讀者, 't', 0)
    m待 = 規['問待完成'].match(問淨)
    if m待:
        模 = _解析進度(句們[:-1], 規)
        if not 模 or _詞幹(m待.group(1)) != 模['物']:
            return '容進問：進度問句不符'
        未接 = getattr(讀者, '未接', None)
        if isinstance(未接, set):
            未接.clear()
        簿.事實.clear()
        簿.量名.clear()
        簿.行角色.clear()
        總格 = 簿.新量名('q')
        簿.量名[總格] = 模['總']
        完格 = 簿.新量名('q')
        簿.量名[完格] = 模['完']
        待格 = 簿.新量名('q')
        簿.量名[待格] = None
        簿.事實.append(('加總', 'S0.1', 拍, 總格, [完格, 待格]))
        簿.行角色['S0.1'] = '任務進度守恆：總量 = 已完成 + 待完成'
        簿.問 = 待格
        return None
    m剩 = 規['問剩餘物'].match(問淨)
    if m剩:
        模 = _解析批次消耗(句們[:-1], 規)
        if not 模 or _詞幹(m剩.group(1)) != 模['物']:
            return '容進問：批次消耗問句不符'
        未接 = getattr(讀者, '未接', None)
        if isinstance(未接, set):
            未接.clear()
        簿.事實.clear()
        簿.量名.clear()
        簿.行角色.clear()
        數號 = 簿.物號('數')
        簿.物註[數號] = '可分'
        容格 = 簿.新量名('q')
        簿.量名[容格] = 模['容數']
        每格 = 簿.新量名('q')
        簿.量名[每格] = 模['每量']
        總格 = 簿.新量名('q')
        簿.量名[總格] = None
        消格 = 簿.新量名('q')
        簿.量名[消格] = 模['消量']
        剩格 = 簿.新量名('q')
        簿.量名[剩格] = None
        簿.事實.append(('比較', 'S0.1', 拍, 總格, 容格, 數號, '倍', 每格))
        簿.行角色['S0.1'] = '容器批次總量：總物量 = 容器數 × 每容器量'
        簿.事實.append(('加總', 'S0.2', 拍, 總格, [消格, 剩格]))
        簿.行角色['S0.2'] = '批次消耗守恆：總物量 = 已消耗 + 剩餘'
        簿.問 = 剩格
        return None
    return '容進問：非支援問句'
