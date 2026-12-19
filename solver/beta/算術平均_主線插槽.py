# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '算術平均_主線插槽.jsonl'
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
    比率排式 = None
    數值式 = None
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
            elif g == '比率排除':
                比率排式 = re.compile(d['正則'])
            elif g == '數值位式':
                數值式 = re.compile(d['正則'])
            elif g == '敘述式':
                敘述式們.append((d['型'], re.compile(d['正則'])))
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
    _快取規則 = {'模糊式': 模糊式, '比率排式': 比率排式, '數值式': 數值式, '敘述式們': 敘述式們, '問殼們': 問殼們}
    return _快取規則

def _轉精確數(s: str) -> Optional[Fraction]:
    try:
        return Fraction(s.replace(',', '').strip())
    except Exception:
        return None

def _是正整數(v: Optional[Fraction]) -> bool:
    return v is not None and v > 0 and (v.denominator == 1)

def _登數格(簿: Any, i: int, 位: int, 文: str, 值: Fraction, 角色: str) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}
    return 名

def _找已登格(簿: Any, 值: Fraction, 排除: Optional[str]=None) -> Optional[str]:
    for k, c in 簿.數格.items():
        if k[0] >= 0 and c.get('值') == 值 and c.get('格') and (c.get('格') != 排除):
            return c['格']
    return None

def _從主線已登數格補平均(讀者: Any, 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    原文 = getattr(讀者, '原文', '') or ''
    if not 原文 or (規['模糊式'] and 規['模糊式'].search(原文)):
        return None
    起式 = None
    for 型, 式 in 規['敘述式們']:
        if 型 == '平均起句':
            起式 = 式
            break
    if 起式 is None:
        return None
    簿 = 讀者.簿
    未接 = getattr(讀者, '未接', None)
    for 句 in re.split('[.?!]+', 原文):
        句 = 句.strip()
        if not 句:
            continue
        m = 起式.match(句)
        if not m:
            continue
        個數值 = _轉精確數(m.group(1))
        平均值 = _轉精確數(m.group(2))
        if not _是正整數(個數值) or 平均值 is None:
            return None
        個數格 = _找已登格(簿, 個數值)
        平均格 = _找已登格(簿, 平均值, 排除=個數格)
        if not 個數格 or not 平均格:
            return None
        if isinstance(未接, set):
            未接.discard(個數格)
            未接.discard(平均格)
        數號 = 簿.物號('數')
        簿.物註[數號] = '可分'
        總名 = 簿.新量名('q')
        簿.量名[總名] = None
        編 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編, 讀者.t, 總名, 平均格, 數號, '倍', 個數格))
        狀態 = {'數號': 數號, '個數': int(個數值), '平均': 平均格, '總': 總名, '缺': None, '來源': '主線'}
        讀者.算術平均 = 狀態
        return 狀態
    return None

def 算術平均句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '算術平均句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '算術平均句：含模糊量詞'
    現狀態 = getattr(讀者, '算術平均', None)
    命中型 = ''
    命中 = None
    for 型, 式 in 規['敘述式們']:
        m = 式.match(s)
        if m:
            命中型 = 型
            命中 = m
            break
    if 命中 is None:
        return '算術平均句：非算術平均句型'
    簿 = 讀者.簿
    數值式 = 規['數值式']
    if 命中型 == '平均起句':
        if 現狀態 is not None:
            return '算術平均句：重複開啟平均狀態'
        if 數值式 and len(數值式.findall(s)) != 2:
            return '算術平均句：句中數字個數不符'
        個數值 = _轉精確數(命中.group(1))
        平均值 = _轉精確數(命中.group(2))
        if not _是正整數(個數值) or 平均值 is None:
            return '算術平均句：個數非正整數或平均無法解析'
        數號 = 簿.物號('數')
        簿.物註[數號] = '可分'
        個名 = _登數格(簿, i, 命中.start(1), 命中.group(1), 個數值, '平均個數')
        均名 = _登數格(簿, i, 命中.start(2), 命中.group(2), 平均值, '算術平均')
        總名 = 簿.新量名('q')
        簿.量名[總名] = None
        編 = f'S{i}.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編, 讀者.t, 總名, 均名, 數號, '倍', 個名))
        讀者.算術平均 = {'數號': 數號, '個數': int(個數值), '平均': 均名, '總': 總名, '缺': None, '來源': '插槽'}
        return None
    if 命中型 == '人平均起句':
        if 現狀態 is not None:
            return '算術平均句：重複開啟平均狀態'
        if 數值式 and len(數值式.findall(s)) != 2:
            return '算術平均句：句中數字個數不符'
        平均值 = _轉精確數(命中.group(1))
        個數值 = _轉精確數(命中.group(2))
        if not _是正整數(個數值) or 平均值 is None:
            return '算術平均句：個數非正整數或平均無法解析'
        數號 = 簿.物號('數')
        簿.物註[數號] = '可分'
        均名 = _登數格(簿, i, 命中.start(1), 命中.group(1), 平均值, '算術平均')
        個名 = _登數格(簿, i, 命中.start(2), 命中.group(2), 個數值, '平均個數')
        總名 = 簿.新量名('q')
        簿.量名[總名] = None
        編 = f'S{i}.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編, 讀者.t, 總名, 均名, 數號, '倍', 個名))
        讀者.算術平均 = {'數號': 數號, '個數': int(個數值), '平均': 均名, '總': 總名, '缺': None, '來源': '插槽'}
        return None
    if 命中型 == '總和起句':
        if 現狀態 is not None:
            return '算術平均句：重複開啟平均狀態'
        if 規['比率排式'] and 規['比率排式'].search(原文):
            return '算術平均句：含比率詞交由比率分配'
        if 數值式 and len(數值式.findall(s)) != 2:
            return '算術平均句：句中數字個數不符'
        個數值 = _轉精確數(命中.group(1))
        總值 = _轉精確數(命中.group(2))
        if not _是正整數(個數值) or 總值 is None:
            return '算術平均句：個數非正整數或總和無法解析'
        數號 = 簿.物號('數')
        簿.物註[數號] = '可分'
        個名 = _登數格(簿, i, 命中.start(1), 命中.group(1), 個數值, '平均個數')
        總名 = _登數格(簿, i, 命中.start(2), 命中.group(2), 總值, '平均總和')
        均名 = 簿.新量名('q')
        簿.量名[均名] = None
        編 = f'S{i}.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編, 讀者.t, 總名, 均名, 數號, '倍', 個名))
        讀者.算術平均 = {'數號': 數號, '個數': int(個數值), '平均': 均名, '總': 總名, '缺': None, '來源': '插槽'}
        return None
    if 命中型 == '清單起句':
        if 現狀態 is not None:
            return '算術平均句：重複開啟平均狀態'
        清段 = 命中.group(1)
        清起 = 命中.start(1)
        個文 = 命中.group(2)
        個位 = 命中.start(2)
        個數值 = _轉精確數(個文)
        if not _是正整數(個數值) or 數值式 is None:
            return '算術平均句：個數非正整數'
        項配們 = list(數值式.finditer(清段))
        if len(項配們) != int(個數值):
            return '算術平均句：清單項數與題述個數不一致'
        if len(數值式.findall(s)) != len(項配們) + 1:
            return '算術平均句：句中含多餘數字'
        數號 = 簿.物號('數')
        簿.物註[數號] = '可分'
        項名們: List[str] = []
        for pm in 項配們:
            v = _轉精確數(pm.group(0))
            if v is None:
                return '算術平均句：清單數值無法解析'
            項名們.append(_登數格(簿, i, 清起 + pm.start(), pm.group(0), v, '清單項'))
        個名 = _登數格(簿, i, 個位, 個文, 個數值, '平均個數')
        總名 = 簿.新量名('q')
        簿.量名[總名] = None
        編1 = f'S{i}.{len(簿.事實) + 1}'
        簿.事實.append(('加總', 編1, 讀者.t, 總名, 項名們))
        均名 = 簿.新量名('q')
        簿.量名[均名] = None
        編2 = f'S{i}.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編2, 讀者.t, 總名, 均名, 數號, '倍', 個名))
        讀者.算術平均 = {'數號': 數號, '個數': int(個數值), '平均': 均名, '總': 總名, '缺': None, '來源': '插槽'}
        return None
    if 命中型 == '部分清單續句':
        if not isinstance(現狀態, dict) or 現狀態.get('缺') is not None:
            return '算術平均句：無前文平均狀態或已補過部分清單'
        部數值 = _轉精確數(命中.group(1))
        清段 = 命中.group(2)
        清起 = 命中.start(2)
        if not _是正整數(部數值) or 數值式 is None:
            return '算術平均句：部分個數非正整數'
        項配們 = list(數值式.finditer(清段))
        if len(項配們) != int(部數值):
            return '算術平均句：部分清單項數與個數不一致'
        if int(部數值) + 1 != 現狀態['個數']:
            return '算術平均句：缺少超過一數無法唯一求解'
        if len(數值式.findall(s)) != len(項配們) + 1:
            return '算術平均句：句中含多餘數字'
        _登數格(簿, i, 命中.start(1), 命中.group(1), 部數值, '部分個數')
        項名們 = []
        for pm in 項配們:
            v = _轉精確數(pm.group(0))
            if v is None:
                return '算術平均句：部分清單數值無法解析'
            項名們.append(_登數格(簿, i, 清起 + pm.start(), pm.group(0), v, '清單項'))
        缺名 = 簿.新量名('q')
        簿.量名[缺名] = None
        編 = f'S{i}.{len(簿.事實) + 1}'
        簿.事實.append(('加總', 編, 讀者.t, 現狀態['總'], 項名們 + [缺名]))
        現狀態['缺'] = 缺名
        return None
    return '算術平均句：未知句型'

def 算術平均問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    狀態 = getattr(讀者, '算術平均', None)
    if not isinstance(狀態, dict):
        狀態 = _從主線已登數格補平均(讀者, 規)
    if not isinstance(狀態, dict):
        return '算術平均問：前文無算術平均記錄'
    if not 問句 or not isinstance(問句, str):
        return '算術平均問：空問句'
    if 規['模糊式'] and 規['模糊式'].search(問句):
        return '算術平均問：問句含模糊量詞'
    _本卡角色 = {'平均個數', '算術平均', '平均總和', '清單項', '部分個數'}
    if 狀態.get('來源') == '插槽' and any((c.get('角色') not in _本卡角色 for k, c in 讀者.簿.數格.items() if k[0] >= 0)):
        return '算術平均問：題身含無關持有或移轉事件'
    if 規['數值式']:
        for tok in 規['數值式'].findall(問句):
            v = _轉精確數(tok)
            if v is not None and v != Fraction(狀態['個數']):
                return '算術平均問：問句個數與題身不一致'
    命中型 = ''
    for 型, 式 in 規['問殼們']:
        if 式.search(問句.strip()):
            命中型 = 型
            break
    if not 命中型:
        return '算術平均問：非支援算術平均問句'
    if 命中型 == '缺數':
        if not 狀態.get('缺'):
            return '算術平均問：前文無缺數反推條件'
        讀者.簿.問 = 狀態['缺']
        return None
    if 命中型 == '平均':
        讀者.簿.問 = 狀態['平均']
        return None
    if 命中型 == '總和':
        讀者.簿.問 = 狀態['總']
        return None
    return '算術平均問：未知問型'
