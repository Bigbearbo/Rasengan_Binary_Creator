# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '設備槽位常識_主線插槽.jsonl'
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
    否定式 = None
    結構詞規則們: List[Dict[str, Any]] = []
    槽位本體: List[Dict[str, Any]] = []
    狀態詞表: Dict[str, set] = {'已佔槽位': set(), '空置槽位': set(), '入槽狀態': set(), '非槽狀態': set()}
    句式們: List[Tuple[str, re.Pattern]] = []
    問式們: List[Tuple[str, re.Pattern]] = []
    with 徑.open('r', encoding='utf-8') as f:
        for 行 in f:
            行 = 行.strip()
            if not 行:
                continue
            d = json.loads(行)
            g = d.get('組別')
            if g == '模糊量詞':
                模糊式 = re.compile(d['正則'])
            elif g == '否定詞':
                否定式 = re.compile(d['正則'])
            elif g == '結構詞規則':
                結構詞規則們.append({'類型': d.get('類型', ''), '正則': re.compile(d['正則'])})
            elif g == '設備槽位本體':
                槽位本體.append({'槽類': d['槽類'], '比率': int(d.get('比率', 1)), '槽詞': {w.lower() for w in d.get('槽詞', [])}, '個體詞': {w.lower() for w in d.get('個體詞', [])}, '非槽狀態': {w.lower() for w in d.get('非槽狀態', [])}})
            elif g == '狀態詞':
                類 = d.get('類', '')
                if 類 in 狀態詞表:
                    狀態詞表[類].update((w.lower() for w in d.get('詞', [])))
            elif g == '句式':
                句式們.append((d['型'], re.compile(d['正則'])))
            elif g == '問式':
                問式們.append((d['型'], re.compile(d['正則'])))
    _快取規則 = {'模糊式': 模糊式, '否定式': 否定式, '結構詞規則們': 結構詞規則們, '槽位本體': 槽位本體, '狀態詞表': 狀態詞表, '句式們': 句式們, '問式們': 問式們}
    return _快取規則

def _先處理結構詞(s: str, 規: Dict[str, Any]) -> Tuple[str, List[Dict[str, str]]]:
    餘 = (s or '').strip()
    已處理: List[Dict[str, str]] = []
    規則們 = 規.get('結構詞規則們') or []
    while 規則們:
        命中 = None
        命中類 = ''
        for 項 in 規則們:
            m = 項['正則'].match(餘)
            if m:
                命中 = m
                命中類 = 項['類型']
                break
        if 命中 is None:
            break
        已處理.append({'詞': 命中.group(1).strip().lower(), '類型': 命中類})
        餘 = 餘[命中.end():].strip()
    return (餘, 已處理)

def _規整詞(w: str) -> str:
    return re.sub('\\s+', ' ', (w or '').strip().lower())

def _查槽類(名詞: str, 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    低 = _規整詞(名詞)
    for 項 in 規['槽位本體']:
        if 低 in 項['槽詞']:
            return 項
    return None

def _是相容個體(名詞: str, 槽項: Dict[str, Any]) -> bool:
    return _規整詞(名詞) in 槽項['個體詞']

def _判狀態類(狀態詞: str, 規: Dict[str, Any]) -> Optional[str]:
    低 = _規整詞(狀態詞)
    for 類, 集 in 規['狀態詞表'].items():
        if 低 in 集:
            return 類
    return None

def _解析單句(s: str, 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    s_淨, 結構紀錄 = _先處理結構詞(s, 規)
    if not s_淨:
        return None
    if 規['否定式'] and 規['否定式'].search(s_淨):
        return None
    for 型, 式 in 規['句式們']:
        m = 式.match(s_淨)
        if not m:
            continue
        if 型 == '容器容量':
            return {'型': 型, '容器': _規整詞(m.group(1)), '值': Fraction(int(m.group(2))), '名詞': _規整詞(m.group(3)), '結構': 結構紀錄}
        if 型 == '存在容量':
            return {'型': 型, '值': Fraction(int(m.group(1))), '名詞': _規整詞(m.group(2)), '容器': _規整詞(m.group(3)), '結構': 結構紀錄}
        if 型 == '狀態數量句':
            狀態類 = _判狀態類(m.group(3), 規)
            if not 狀態類:
                return None
            return {'型': 型, '值': Fraction(int(m.group(1))), '名詞': _規整詞(m.group(2)), '狀態類': 狀態類, '狀態詞': _規整詞(m.group(3)), '容器': _規整詞(m.group(4)) if m.group(4) else None, '結構': 結構紀錄}
        if 型 == '全滿句':
            return {'型': 型, '名詞': _規整詞(m.group(1)), '結構': 結構紀錄}
        if 型 == '全空句':
            return {'型': 型, '名詞': _規整詞(m.group(1)), '結構': 結構紀錄}
        if 型 == '容器內個體總數':
            return {'型': 型, '值': Fraction(int(m.group(1))), '名詞': _規整詞(m.group(2)), '容器': _規整詞(m.group(3)), '結構': 結構紀錄}
    return None

def _解析整題模型(句們: List[str], 規: Dict[str, Any]) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    解析列: List[Dict[str, Any]] = []
    for s in 句們:
        項 = _解析單句(s, 規)
        if 項 is None:
            return (None, '設備槽位常識：含非槽位世界模型敘述句')
        解析列.append(項)
    if not 解析列:
        return (None, '設備槽位常識：無敘述句')
    槽項: Optional[Dict[str, Any]] = None
    容器: Optional[str] = None
    for 項 in 解析列:
        c = _查槽類(項['名詞'], 規)
        if c is not None:
            if 槽項 is None:
                槽項 = c
            elif 槽項['槽類'] != c['槽類']:
                return (None, '設備槽位常識：出現多種不相容設備槽位')
        if 項.get('容器'):
            if 容器 is None:
                容器 = 項['容器']
            elif 容器 != 項['容器']:
                return (None, '設備槽位常識：場館容器不一致')
    if 槽項 is None:
        return (None, '設備槽位常識：未找到設備槽位本體')
    模型: Dict[str, Any] = {'槽項': 槽項, '容器': 容器, '總槽位': None, '已佔槽位': None, '空槽位': None, '入槽個體': None, '非槽個體': None, '總個體': None, '全滿': False, '全空': False}
    for 項 in 解析列:
        型 = 項['型']
        名 = 項['名詞']
        是槽 = _查槽類(名, 規) is not None
        是個體 = _是相容個體(名, 槽項)
        if 型 in ('容器容量', '存在容量'):
            if 是槽:
                if 模型['總槽位'] is not None:
                    return (None, '設備槽位常識：重複總槽位')
                模型['總槽位'] = 項['值']
            elif 是個體:
                if 模型['總個體'] is not None:
                    return (None, '設備槽位常識：重複總個體')
                模型['總個體'] = 項['值']
            else:
                return (None, '設備槽位常識：名詞不屬於槽位或相容個體')
        elif 型 == '容器內個體總數':
            if 是個體:
                if 模型['總個體'] is not None:
                    return (None, '設備槽位常識：重複總個體')
                模型['總個體'] = 項['值']
            elif 是槽:
                if 模型['總槽位'] is not None:
                    return (None, '設備槽位常識：重複總槽位')
                模型['總槽位'] = 項['值']
            else:
                return (None, '設備槽位常識：名詞不屬於槽位或相容個體')
        elif 型 == '狀態數量句':
            類 = 項['狀態類']
            if 類 == '已佔槽位':
                if not 是槽:
                    return (None, '設備槽位常識：已佔狀態未配設備槽位')
                if 模型['已佔槽位'] is not None:
                    return (None, '設備槽位常識：重複已佔槽位')
                模型['已佔槽位'] = 項['值']
            elif 類 == '空置槽位':
                if not 是槽:
                    return (None, '設備槽位常識：空置狀態未配設備槽位')
                if 模型['空槽位'] is not None:
                    return (None, '設備槽位常識：重複空槽位')
                模型['空槽位'] = 項['值']
            elif 類 == '入槽狀態':
                if not 是個體:
                    return (None, '設備槽位常識：入槽狀態未配相容個體')
                if 模型['入槽個體'] is not None:
                    return (None, '設備槽位常識：重複入槽個體')
                模型['入槽個體'] = 項['值']
            elif 類 == '非槽狀態':
                if not 是個體:
                    return (None, '設備槽位常識：非槽狀態未配相容個體')
                if 項['狀態詞'] not in 槽項['非槽狀態']:
                    return (None, '設備槽位常識：非槽狀態與此槽位本體不相容')
                if 模型['非槽個體'] is not None:
                    return (None, '設備槽位常識：重複非槽個體')
                模型['非槽個體'] = 項['值']
        elif 型 == '全滿句':
            if not 是槽:
                return (None, '設備槽位常識：全滿句未配設備槽位')
            模型['全滿'] = True
            模型['空槽位'] = Fraction(0)
        elif 型 == '全空句':
            if not 是槽:
                return (None, '設備槽位常識：全空句未配設備槽位')
            模型['全空'] = True
            模型['已佔槽位'] = Fraction(0)
    if 模型['總槽位'] is not None and 模型['已佔槽位'] is not None and (模型['已佔槽位'] > 模型['總槽位']):
        return (None, '設備槽位常識：已佔槽位大於總槽位（物理矛盾）')
    if 模型['總槽位'] is not None and 模型['空槽位'] is not None and (模型['空槽位'] > 模型['總槽位']):
        return (None, '設備槽位常識：空槽位大於總槽位（物理矛盾）')
    if 模型['總槽位'] is not None and 模型['入槽個體'] is not None and (模型['入槽個體'] > 模型['總槽位']):
        return (None, '設備槽位常識：入槽個體超過總槽位容量（物理矛盾）')
    if 模型['總個體'] is not None and 模型['入槽個體'] is not None and (模型['入槽個體'] > 模型['總個體']):
        return (None, '設備槽位常識：入槽個體超過總個體數（物理矛盾）')
    if 模型['總個體'] is not None and 模型['非槽個體'] is not None and (模型['非槽個體'] > 模型['總個體']):
        return (None, '設備槽位常識：非槽個體超過總個體數（物理矛盾）')
    return (模型, None)

def _新量(簿: Any, 值: Optional[Fraction]=None) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _寫入因果模型(簿: Any, 讀者: Any, 模型: Dict[str, Any], 問型: str) -> Optional[str]:
    數號 = 簿.物號('數')
    簿.物註[數號] = '可分'
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        未接.clear()
    總槽格 = _新量(簿, 模型['總槽位'])
    已佔格 = _新量(簿, 模型['已佔槽位'])
    空槽格 = _新量(簿, 模型['空槽位'])
    入槽格 = _新量(簿, 模型['入槽個體'])
    非槽格 = _新量(簿, 模型['非槽個體'])
    總個格 = _新量(簿, 模型['總個體'])
    比率格 = _新量(簿, Fraction(模型['槽項']['比率']))
    拍 = getattr(讀者, 't', 0)
    編1 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編1, 拍, 總槽格, [已佔格, 空槽格]))
    簿.行角色[編1] = '設備槽位守恆：總槽位 = 已佔 + 空置'
    編2 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編2, 拍, 入槽格, 已佔格, 數號, '倍', 比率格))
    簿.行角色[編2] = '設備槽位常識：一人佔據一個槽位'
    if 模型['非槽個體'] is not None or 模型['總個體'] is not None or 問型 in ('問總個體', '問非槽個體', '問入槽非槽差'):
        編3 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('加總', 編3, 拍, 總個格, [入槽格, 非槽格]))
        簿.行角色[編3] = '容器搭乘模式守恆：總個體 = 入槽個體 + 非槽個體'
    if 問型 == '問空槽位':
        簿.問 = 空槽格
        return None
    if 問型 == '問已佔槽位':
        簿.問 = 已佔格
        return None
    if 問型 == '問總槽位':
        簿.問 = 總槽格
        return None
    if 問型 == '問入槽個體':
        簿.問 = 入槽格
        return None
    if 問型 == '問非槽個體':
        簿.問 = 非槽格
        return None
    if 問型 == '問總個體':
        簿.問 = 總個格
        return None
    if 問型 == '問入槽非槽差':
        差格 = _新量(簿, None)
        編4 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編4, 拍, 入槽格, 非槽格, 數號, '差', 差格))
        簿.行角色[編4] = '入槽個體與非槽個體差'
        簿.問 = 差格
        return None
    return '設備槽位常識：未支援問型'

def 設備槽位常識句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '設備槽位常識句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '設備槽位常識句：含模糊或假設詞'
    if 規['否定式'] and 規['否定式'].search(原文):
        return '設備槽位常識句：含否定詞'
    項 = _解析單句(s, 規)
    if 項 is None:
        return '設備槽位常識句：非設備槽位句'
    句們 = list(getattr(讀者, '句們', None) or [s])
    有槽 = any((_解析單句(x, 規) is not None and _查槽類(_解析單句(x, 規)['名詞'], 規) is not None for x in 句們))
    if not 有槽:
        return '設備槽位常識句：全題無設備槽位本體'
    狀態 = getattr(讀者, '設備槽位狀態', None)
    if 狀態 is None:
        狀態 = {'已收句': []}
        讀者.設備槽位狀態 = 狀態
    狀態['已收句'].append(項)
    return None

def 設備槽位常識問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '設備槽位常識問：空問句'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '設備槽位常識問：含模糊或假設詞'
    if 規['否定式'] and 規['否定式'].search(原文):
        return '設備槽位常識問：含否定詞'
    問淨 = 問句.strip()
    問型 = ''
    問名 = ''
    for 型, 式 in 規['問式們']:
        m = 式.match(問淨)
        if m:
            問型 = 型
            問名 = _規整詞(m.group(1) or (m.group(2) if m.lastindex and m.lastindex >= 2 else ''))
            break
    if not 問型:
        return '設備槽位常識問：非設備槽位問句'
    句們 = list(getattr(讀者, '句們', None) or [])
    if len(句們) < 2:
        return '設備槽位常識問：缺少敘述句'
    敘述句們 = 句們[:-1]
    模型, 錯 = _解析整題模型(敘述句們, 規)
    if 錯 is not None or 模型 is None:
        return 錯 or '設備槽位常識問：模型解析失敗'
    槽項 = 模型['槽項']
    if 問型 in ('問空槽位', '問已佔槽位', '問總槽位'):
        問槽 = _查槽類(問名, 規)
        if 問槽 is None or 問槽['槽類'] != 槽項['槽類']:
            return '設備槽位常識問：問句槽位名詞不相符'
    elif not _是相容個體(問名, 槽項):
        return '設備槽位常識問：問句個體名詞與槽位不相容'
    if 問型 == '問總個體' and 模型['總個體'] is None and (模型['非槽個體'] is None):
        return '設備槽位常識問：未說明非槽位人數，不臆測站立人數為零'
    return _寫入因果模型(讀者.簿, 讀者, 模型, 問型)
