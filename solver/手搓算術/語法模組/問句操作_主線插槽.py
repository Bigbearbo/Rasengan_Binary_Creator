# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import 問句操作
import 集合類型
_規則檔 = Path(__file__).resolve().parent / '英文階梯' / '概念表_分' / '問句操作_主線插槽.jsonl'
_快取規則: Optional[Dict[str, Any]] = None
_靜態事實類 = frozenset({'量', '初始', '等於', '加總'})

def _載入規則() -> Dict[str, Any]:
    global _快取規則
    if _快取規則 is not None:
        return _快取規則
    徑 = _規則檔
    停用: set = set()
    量後式 = None
    上位問式 = None
    尾語式 = None
    殘餘式 = None
    with 徑.open('r', encoding='utf-8') as f:
        for 行 in f:
            行 = 行.strip()
            if not 行:
                continue
            d = json.loads(行)
            g = d.get('組別')
            if g == '尾詞停用':
                停用.update((c.lower() for c in d['詞形']))
            elif g == '量後名詞式':
                量後式 = re.compile(d['正則'], re.I)
            elif g == '上位總計問':
                上位問式 = re.compile(d['正則'])
            elif g == '尾語修剪式':
                尾語式 = re.compile(d['正則'])
            elif g == '殘餘問式':
                殘餘式 = re.compile(d['正則'])
    _快取規則 = {'停用': 停用, '量後式': 量後式, '上位問式': 上位問式, '尾語式': 尾語式, '殘餘式': 殘餘式}
    return _快取規則

def _問操():
    return 問句操作

def _集類():
    return 集合類型

def _單複數候選(詞: str) -> List[str]:
    k = (詞 or '').strip().lower()
    if not k:
        return []
    out = [k]
    if k[-1] == 's' and len(k) > 1:
        out.append(k[:-1])
    else:
        out.append(k + 's')
    return out

def _正規物名(原片語: str) -> str:
    詞們 = (原片語 or '').strip().lower().split()
    if not 詞們:
        return ''
    末 = 詞們[-1]
    if len(末) > 2 and 末[-1] == 's' and (末[-2] != 's'):
        末 = 末[:-1]
    return ' '.join(詞們[:-1] + [末])

def _題身有動態演變(讀者: Any) -> bool:
    if getattr(讀者, 't', 0) > 0:
        return True
    簿 = getattr(讀者, '簿', None)
    for 事 in getattr(簿, '事實', []) or []:
        if isinstance(事, tuple) and 事 and (事[0] not in _靜態事實類):
            return True
    return False

def _抽主線簿條目(讀者: Any) -> List[Dict[str, Any]]:
    集類 = _集類()
    規 = _載入規則()
    簿 = 讀者.簿
    條目們: List[Dict[str, Any]] = []
    已收格: set = set()
    for 主, 物 in sorted(getattr(讀者, '見', set())):
        物低 = str(物).strip().lower()
        格名 = f'{簿.人號(主)}.{簿.物號(物)}@t{讀者.t}'
        if 格名 not in 已收格:
            已收格.add(格名)
            條目們.append({'格名': 格名, '物名': _正規物名(物低), '擁有者': str(主), '來源': '見', '句號': -1, '語義': 集類.判集合(物低, 擁有者=str(主))})
    句們 = getattr(讀者, '句們', []) or []
    for (句號, 位), 資 in sorted(getattr(簿, '數格', {}).items()):
        格 = str(資.get('格') or '').strip()
        if not 格 or 格 in 已收格 or 格 not in getattr(簿, '量名', {}):
            continue
        物名 = str(資.get('物') or '').strip().lower()
        if isinstance(句號, int) and 0 <= 句號 < len(句們) and isinstance(位, int) and 規['量後式']:
            m = 規['量後式'].match(句們[句號][位:])
            if m:
                詞們 = m.group(1).strip().lower().split()
                while len(詞們) > 1 and 詞們[-1] in 規['停用']:
                    詞們.pop()
                if 詞們:
                    物名 = ' '.join(詞們)
        if not 物名:
            continue
        已收格.add(格)
        條目們.append({'格名': 格, '物名': _正規物名(物名), '擁有者': str(資.get('主') or ''), '來源': '數格', '句號': 句號 if isinstance(句號, int) else -1, '語義': 集類.判集合(物名)})
    return 條目們

def _清問句片語(片語: str) -> str:
    規 = _載入規則()
    s = (片語 or '').strip()
    if 規.get('尾語式'):
        s = 規['尾語式'].sub('', s).strip()
    return s

def _找主線條目(條目們: List[Dict[str, Any]], 目標片語: str) -> List[Dict[str, Any]]:
    集類 = _集類()
    目標 = _清問句片語(目標片語).lower()
    if not 目標:
        return []
    候選 = set(_單複數候選(目標)) | set(_單複數候選(_正規物名(目標)))
    精確 = [x for x in 條目們 if x['物名'] in 候選 or _正規物名(x['物名']) in 候選]
    if 精確:
        return 精確
    目標語義 = 集類.判集合(目標)
    目標詞們 = 目標.split()
    目標上層 = str(目標語義['標籤']['上層集合'] or '').lower()
    目標規 = str(目標語義['規範名'] or '').lower()
    問上層 = bool(目標上層) and (目標 == 目標上層 or 目標規 == 目標上層 or (目標上層.endswith('s') and 目標規 == 目標上層[:-1]))
    命中: List[Dict[str, Any]] = []
    for x in 條目們:
        物詞們 = x['物名'].split()
        if len(目標詞們) >= 2 and len(物詞們) == 1:
            continue
        if len(目標詞們) == 1 and len(物詞們) >= 2 and (物詞們[-1] in 候選):
            命中.append(x)
            continue
        語義 = x['語義']
        if 語義['集合大類'] == '未知集合':
            continue
        if 問上層:
            if 語義['集合大類'] == 目標語義['集合大類'] and str(語義['標籤']['上層集合'] or '').lower() == 目標上層:
                命中.append(x)
        elif 目標規 and 語義['規範名'] == 目標規 and (len(目標詞們) == len(物詞們)):
            if len(目標詞們) < 2 or set(目標詞們[:-1]) == set(物詞們[:-1]):
                命中.append(x)
    return 命中

def _格或加總(讀者: Any, 項們: List[Dict[str, Any]]) -> Optional[Tuple[str, Dict[str, Any]]]:
    if not 項們:
        return None
    集類 = _集類()
    首語義 = 項們[0]['語義']
    if 首語義['集合大類'] == '未知集合':
        return None
    if len(項們) > 1:
        含散格 = any((x['來源'] == '數格' or not x['擁有者'] for x in 項們))
        鍵集 = set()
        for x in 項們:
            區分鍵 = x['物名'] if 含散格 else (x['物名'], x['擁有者'])
            if 區分鍵 in 鍵集:
                return None
            鍵集.add(區分鍵)
            if x['語義']['集合大類'] == '未知集合' or not 集類.可相加(首語義, x['語義'])['相容']:
                return None
    格們 = [x['格名'] for x in 項們]
    if len(格們) == 1:
        return (格們[0], 首語義)
    簿 = 讀者.簿
    總名 = 簿.新量名('q')
    簿.量名[總名] = None
    編 = f'Q.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, 讀者.t, 總名, 格們))
    return (總名, 首語義)

def 集合操作問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if 規.get('殘餘式') and 規['殘餘式'].search(問句 or ''):
        return '集合操作問：殘餘問句不走靜態集合操作'
    if _題身有動態演變(讀者):
        return '集合操作問：動態演變題身不走靜態集合操作'
    條目們 = _抽主線簿條目(讀者)
    if not 條目們:
        return '集合操作問：主線簿無可用條目'
    簿 = 讀者.簿
    集類 = _集類()
    意圖 = _問操().解析問句(問句)
    if not 意圖:
        qm = 規['上位問式'].match((問句 or '').strip()) if 規['上位問式'] else None
        if not qm:
            return '集合操作問：非支援問句殼'
        意圖 = {'操作': '總計', '方向': '單項', 'A': {'鍵': qm.group(1).strip()}, 'B': None}
    操作 = 意圖['操作']
    方向 = 意圖['方向']
    if 操作 in ('總計', '合計'):
        目標 = 意圖['A']['鍵'] if 意圖.get('A') else ''
        項們 = _找主線條目(條目們, 目標)
        if len(項們) < 2:
            return '集合操作問：合計不足兩項'
        建 = _格或加總(讀者, 項們)
        if 建 is None:
            return '集合操作問：跨類或同物名重複不可合計'
        總名, _ = 建
        簿.問 = 總名
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        return None
    if 操作 not in ('差', '倍', '分數', '百分比'):
        return f'集合操作問：不處理操作 {操作}'
    鍵A = 意圖['A']['鍵'] if 意圖.get('A') else ''
    鍵B = 意圖['B']['鍵'] if 意圖.get('B') else ''
    項A們 = _找主線條目(條目們, 鍵A)
    if not 項A們 and 操作 in ('分數', '百分比') and 鍵A and 鍵B:
        項A們 = _找主線條目(條目們, f'{_清問句片語(鍵A)} {_清問句片語(鍵B)}')
    項B們 = _找主線條目(條目們, 鍵B)
    if not 項A們 or not 項B們:
        return '集合操作問：主線簿找不到對應集合'
    建A = _格或加總(讀者, 項A們)
    建B = _格或加總(讀者, 項B們)
    if 建A is None or 建B is None:
        return '集合操作問：子集跨類或重複不可聚合'
    格A, 語義A = 建A
    格B, 語義B = 建B
    if not 集類.可相加(語義A, 語義B)['相容']:
        return '集合操作問：跨類集合不可比較'
    答名 = 簿.新量名('q')
    簿.量名[答名] = None
    if 操作 == '差':
        甲, 乙 = (格B, 格A) if 方向 == 'B-A' else (格A, 格B)
        物號 = 簿.物號(項A們[0]['物名'])
        編 = f'Q.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編, 讀者.t, 甲, 乙, 物號, '差', 答名))
    elif 操作 in ('倍', '分數'):
        比號 = 簿.物號('比率')
        簿.物註[比號] = '可分'
        編 = f'Q.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編, 讀者.t, 格A, 格B, 比號, '倍', 答名))
    elif 操作 == '百分比':
        比號 = 簿.物號('比率')
        簿.物註[比號] = '可分'
        率名 = 簿.新量名('q')
        簿.量名[率名] = None
        編1 = f'Q.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編1, 讀者.t, 格A, 格B, 比號, '倍', 率名))
        編2 = f'Q.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編2, 讀者.t, 答名, 率名, 比號, '倍', Fraction(100)))
    簿.問 = 答名
    if hasattr(讀者, '未接'):
        讀者.未接 = set()
    return None
