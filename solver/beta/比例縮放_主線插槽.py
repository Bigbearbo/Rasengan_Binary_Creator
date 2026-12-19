# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '比例縮放_主線插槽.jsonl'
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
    語境式 = None
    模糊式 = None
    異類式 = None
    量後式 = None
    停用: set = set()
    連接詞 = ''
    問殼們: List[Tuple[str, re.Pattern]] = []
    連續單位: set = set()
    單複對照: Dict[str, str] = {}
    with 徑.open('r', encoding='utf-8') as f:
        for 行 in f:
            行 = 行.strip()
            if not 行:
                continue
            d = json.loads(行)
            g = d.get('組別')
            if g == '配方語境式':
                語境式 = re.compile(d['正則'])
            elif g == '模糊量詞':
                模糊式 = re.compile(d['正則'])
            elif g == '異類單位':
                異類式 = re.compile(d['正則'])
            elif g == '量後片語式':
                量後式 = re.compile(d['正則'], re.I)
            elif g == '尾詞停用':
                停用.update((c.lower() for c in d['詞形']))
            elif g == '連接詞':
                連接詞 = d['詞']
            elif g == '比例問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
            elif g == '連續單位':
                連續單位.update((c.lower() for c in d['詞形']))
            elif g == '單複對照':
                單複對照.update({k.lower(): v.lower() for k, v in d['對照'].items()})
    _快取規則 = {'語境式': 語境式, '模糊式': 模糊式, '異類式': 異類式, '量後式': 量後式, '停用': 停用, '連接詞': 連接詞, '問殼們': 問殼們, '連續單位': 連續單位, '單複對照': 單複對照}
    return _快取規則

def _正規詞(詞: str, 規: Dict[str, Any]) -> str:
    低 = (詞 or '').strip().lower()
    if not 低:
        return ''
    if 低 in 規['單複對照']:
        return 規['單複對照'][低]
    if len(低) > 2 and 低[-1] == 's' and (低[-2] != 's'):
        單 = 低[:-1]
        return 規['單複對照'].get(單, 單)
    return 低

def _拆單位材料(原片語: str, 規: Dict[str, Any]) -> Tuple[str, str]:
    低 = ' '.join((原片語 or '').strip().lower().split())
    if not 低:
        return ('', '')
    連 = 規['連接詞']
    if 連 and 連 in 低:
        左, 右 = 低.split(連, 1)
        左詞們 = [c for c in 左.split() if c not in 規['停用']]
        右詞們 = [c for c in 右.split() if c not in 規['停用']]
        單位 = _正規詞(左詞們[-1], 規) if 左詞們 else ''
        材料 = _正規詞(右詞們[-1], 規) if 右詞們 else ''
        return (單位, 材料)
    詞們 = 低.split()
    while len(詞們) > 1 and 詞們[-1] in 規['停用']:
        詞們.pop()
    while len(詞們) > 1 and 詞們[0] in 規['停用']:
        詞們.pop(0)
    if not 詞們:
        return ('', '')
    return (_正規詞(' '.join(詞們), 規), '')

def _題身有動態演變(讀者: Any) -> bool:
    if getattr(讀者, 't', 0) > 0:
        return True
    簿 = getattr(讀者, '簿', None)
    for 事 in getattr(簿, '事實', []) or []:
        if isinstance(事, tuple) and 事 and (事[0] not in _靜態事實類):
            return True
    return False

def _抽主線條目(讀者: Any, 規: Dict[str, Any]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    簿 = 讀者.簿
    句們 = getattr(讀者, '句們', []) or []
    未接 = set(getattr(讀者, '未接', set()) or set())
    比例們: List[Dict[str, Any]] = []
    額外們: List[Dict[str, Any]] = []
    已收格: set = set()
    for (句號, 位), 資 in sorted(getattr(簿, '數格', {}).items()):
        格 = str(資.get('格') or '').strip()
        if not 格 or 格 in 已收格:
            continue
        原物 = str(資.get('物') or '').strip().lower()
        片語 = 原物
        if isinstance(句號, int) and 0 <= 句號 < len(句們) and isinstance(位, int) and 規['量後式']:
            m = 規['量後式'].match(句們[句號][位:])
            if m:
                片語 = m.group(1).strip()
        單位, 材料 = _拆單位材料(片語, 規)
        if not 單位 and 原物:
            單位 = _正規詞(原物, 規)
        if not 單位:
            continue
        已收格.add(格)
        物名 = f'{單位} {材料}'.strip() if 材料 else 單位
        項 = {'格名': 格, '單位': 單位, '材料': 材料, '物名': 物名, '角色': str(資.get('角色') or '')}
        if 格 in 未接 or 項['角色'] == '率的量':
            if 格 in getattr(簿, '量名', {}):
                比例們.append(項)
        else:
            額外們.append(項)
    return (比例們, 額外們)

def _匹配單項(條目們: List[Dict[str, Any]], 問單位: str, 問材料: str) -> List[Dict[str, Any]]:
    if not 問單位:
        return []
    命中 = []
    for x in 條目們:
        if 問材料 and x['材料']:
            if 問單位 == x['單位'] and 問材料 == x['材料']:
                命中.append(x)
        elif 問材料 and (not x['材料']):
            continue
        elif not 問材料 and x['材料']:
            if 問單位 == x['單位']:
                命中.append(x)
        elif 問單位 == x['單位']:
            命中.append(x)
    return 命中

def 比例縮放問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '比例縮放問：空問句'
    原文 = getattr(讀者, '原文', '') or ''
    if not (規['語境式'] and 規['語境式'].search(原文)):
        return '比例縮放問：非配方比例語境'
    if _題身有動態演變(讀者):
        return '比例縮放問：動態演變題身不走靜態比例'
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '比例縮放問：含模糊量詞'
    if 規['異類式'] and 規['異類式'].search(問句):
        return '比例縮放問：問句含異類單位'
    命中型 = ''
    所求片語 = ''
    已知數串 = ''
    已知片語 = ''
    for 型, 式 in 規['問殼們']:
        m = 式.search(問句.strip())
        if m:
            命中型 = 型
            if 型 == '標準':
                所求片語, 已知數串, 已知片語 = (m.group(1), m.group(2), m.group(3))
            else:
                所求片語 = m.group(1)
            break
    if not 命中型 or not 所求片語:
        return '比例縮放問：非支援比例縮放問句'
    比例們, 額外們 = _抽主線條目(讀者, 規)
    if len(比例們) != 2:
        return '比例縮放問：主線簿非單一二元比例對'
    簿 = 讀者.簿
    問求單位, 問求材料 = _拆單位材料(所求片語, 規)
    配求 = _匹配單項(比例們, 問求單位, 問求材料)
    if len(配求) != 1:
        return '比例縮放問：所求單位或材料無法唯一對應主線簿'
    求項 = 配求[0]
    if 命中型 == '標準':
        if 額外們:
            return '比例縮放問：題身尚有額外量，不走單純二元縮放'
        try:
            已知值 = Fraction(已知數串)
        except Exception:
            return '比例縮放問：已知數無法解析'
        if 已知值 <= 0:
            return '比例縮放問：已知數非正'
        問知單位, 問知材料 = _拆單位材料(已知片語, 規)
        配知 = _匹配單項(比例們, 問知單位, 問知材料)
        if len(配知) != 1:
            return '比例縮放問：已知單位或材料無法唯一對應主線簿'
        知項 = 配知[0]
        if 求項['格名'] == 知項['格名']:
            return '比例縮放問：所求與已知指向同一格'
        已知格 = 簿.新量名('q')
        簿.量名[已知格] = 已知值
    else:
        if len(額外們) != 1:
            return '比例縮放問：短問句缺少唯一前句持有量'
        持有項 = 額外們[0]
        配知 = _匹配單項(比例們, 持有項['單位'], 持有項['材料'])
        if len(配知) != 1:
            return '比例縮放問：前句持有量無法唯一對應比例對'
        知項 = 配知[0]
        if 求項['格名'] == 知項['格名']:
            return '比例縮放問：所求與前句持有量指向同一格'
        已知格 = 持有項['格名']
    比號 = 簿.物號('比率')
    簿.物註[比號] = '可分'
    倍名 = 簿.新量名('q')
    簿.量名[倍名] = None
    編1 = f'Q.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編1, 讀者.t, 已知格, 知項['格名'], 比號, '倍', 倍名))
    答物號 = 簿.物號(求項['物名'])
    if 求項['單位'] in 規['連續單位'] or 求項['材料'] in 規['連續單位']:
        簿.物註[答物號] = '可分'
    答名 = 簿.新量名('q')
    簿.量名[答名] = None
    編2 = f'Q.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編2, 讀者.t, 答名, 求項['格名'], 答物號, '倍', 倍名))
    簿.問 = 答名
    if hasattr(讀者, '未接'):
        讀者.未接 = set()
    return None
