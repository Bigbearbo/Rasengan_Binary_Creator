# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '簡單機率_主線插槽.jsonl'
_快取規則: Optional[Dict[str, Any]] = None
_靜態事實類 = frozenset({'量', '初始', '等於', '加總'})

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
    停用: set = set()
    量後式 = None
    問殼們: List[Tuple[str, re.Pattern]] = []
    禁詞式 = None
    模糊式 = None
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
            elif g == '機率問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
            elif g == '禁詞守門':
                禁詞式 = re.compile(d['正則'])
            elif g == '模糊量詞':
                模糊式 = re.compile(d['正則'])
    _快取規則 = {'停用': 停用, '量後式': 量後式, '問殼們': 問殼們, '禁詞式': 禁詞式, '模糊式': 模糊式}
    return _快取規則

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
    規 = _載入規則()
    簿 = 讀者.簿
    條目們: List[Dict[str, Any]] = []
    已收格: set = set()
    for 主, 物 in sorted(getattr(讀者, '見', set())):
        物低 = str(物).strip().lower()
        格名 = f'{簿.人號(主)}.{簿.物號(物)}@t{讀者.t}'
        if 格名 not in 已收格:
            已收格.add(格名)
            正規 = _正規物名(物低)
            詞列 = 正規.split()
            條目們.append({'格名': 格名, '物名': 正規, '頭詞': 詞列[-1] if 詞列 else '', '修飾': ' '.join(詞列[:-1]), '擁有者': str(主), '來源': '見'})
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
        正規 = _正規物名(物名)
        詞列 = 正規.split()
        條目們.append({'格名': 格, '物名': 正規, '頭詞': 詞列[-1] if 詞列 else '', '修飾': ' '.join(詞列[:-1]), '擁有者': str(資.get('主') or ''), '來源': '數格'})
    return 條目們

def _匹配目標條目(條目們: List[Dict[str, Any]], 目標片語: str) -> List[Dict[str, Any]]:
    規名 = _正規物名(目標片語)
    if not 規名:
        return []
    精確 = [x for x in 條目們 if x['物名'] == 規名]
    if 精確:
        return 精確
    詞們 = 規名.split()
    if len(詞們) == 1:
        修配 = [x for x in 條目們 if x['修飾'] == 規名]
        if 修配:
            return 修配
    return []

def _寫加總(讀者: Any, 格們: List[str]) -> str:
    if len(格們) == 1:
        return 格們[0]
    簿 = 讀者.簿
    總名 = 簿.新量名('q')
    簿.量名[總名] = None
    編 = f'Q.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, 讀者.t, 總名, 格們))
    return 總名

def 機率問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '機率問：空問句'
    if 規['禁詞式'] and 規['禁詞式'].search(問句):
        return '機率問：命中複次抽樣或條件機率禁詞'
    if _題身有動態演變(讀者):
        return '機率問：動態演變題身不走靜態機率'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '機率問：題身含模糊量詞'
    命中型 = None
    目標們: List[str] = []
    for 型, 式 in 規['問殼們']:
        m = 式.search(問句.strip())
        if m:
            命中型 = 型
            目標們 = [g.strip() for g in m.groups() if g and g.strip()]
            break
    if not 命中型 or not 目標們:
        return '機率問：非支援機率問句'
    條目們 = _抽主線簿條目(讀者)
    if len(條目們) < 2:
        return '機率問：主線簿集合不足兩項'
    if len({x['物名'] for x in 條目們}) != len(條目們):
        return '機率問：主線簿有重複物名'
    頭詞集 = {x['頭詞'] for x in 條目們 if x['頭詞']}
    if len(頭詞集) != 1:
        return '機率問：樣本空間跨類不單一'
    目標們 = [re.sub('\\bones?$', next(iter(頭詞集)), 目) for 目 in 目標們]
    if 命中型 == '聯' and len(目標們) == 2:
        a_詞 = _正規物名(目標們[0]).split()
        b_詞 = _正規物名(目標們[1]).split()
        if len(a_詞) == 1 and len(b_詞) >= 2:
            目標們[0] = f'{a_詞[0]} {b_詞[-1]}'
    選中格們: List[str] = []
    for 目 in 目標們:
        配 = _匹配目標條目(條目們, 目)
        if len(配) != 1:
            return '機率問：找不到唯一目標子集'
        if 配[0]['格名'] not in 選中格們:
            選中格們.append(配[0]['格名'])
    全格們 = [x['格名'] for x in 條目們]
    if 命中型 == '補':
        分子格們 = [g for g in 全格們 if g not in 選中格們]
        if not 分子格們:
            return '機率問：補集為空'
    else:
        分子格們 = 選中格們
    分子格 = _寫加總(讀者, 分子格們)
    總格 = _寫加總(讀者, 全格們)
    簿 = 讀者.簿
    比號 = 簿.物號('比率')
    簿.物註[比號] = '可分'
    答名 = 簿.新量名('q')
    簿.量名[答名] = None
    編 = f'Q.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, 讀者.t, 分子格, 總格, 比號, '倍', 答名))
    簿.問 = 答名
    if hasattr(讀者, '未接'):
        讀者.未接 = set()
    return None
