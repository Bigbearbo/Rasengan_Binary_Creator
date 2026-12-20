# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional
_快取規則: Optional[Dict[str, Any]] = None

def _找檔案(檔名: str) -> Optional[Path]:
    起點 = Path(__file__).resolve().parent
    for 目錄 in (起點, 起點.parent, Path.cwd()):
        p = 目錄 / 檔名
        if p.is_file():
            return p
    return None

def _載入規則() -> Dict[str, Any]:
    global _快取規則
    if _快取規則 is not None:
        return _快取規則
    p = _找檔案('時間流率與容器每失_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '液單位': {}, '時單位': {}, '流增詞': set(), '流減詞': set(), '另容拒': None, '缺時拒': None, '流句型': [], '容句型': [], '工句型': [], '問殼們': []}
    if p is not None:
        for 行 in p.read_text(encoding='utf-8').splitlines():
            行 = 行.strip()
            if not 行:
                continue
            項 = json.loads(行)
            組 = 項.get('組別')
            if 組 == '模糊量詞':
                規['模糊式'] = re.compile(項['正則'])
            elif 組 == '尾規':
                規['尾規'] = 項.get('規則') or []
            elif 組 == '不規則複數':
                規['不規則'] = {k.lower(): v.lower() for k, v in (項.get('對照') or {}).items()}
            elif 組 == '液體單位':
                規['液單位'] = {k.lower(): v.lower() for k, v in (項.get('對照') or {}).items()}
            elif 組 == '時間單位':
                規['時單位'] = {k.lower(): v.lower() for k, v in (項.get('對照') or {}).items()}
            elif 組 == '流增詞':
                規['流增詞'] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '流減詞':
                規['流減詞'] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '另容拒':
                規['另容拒'] = re.compile(項['正則'])
            elif 組 == '缺時拒':
                規['缺時拒'] = re.compile(項['正則'])
            elif 組 == '流句型':
                規['流句型'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '容句型':
                規['容句型'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '工句型':
                規['工句型'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '問殼':
                規['問殼們'].append((項['型'], re.compile(項['正則'])))
    _快取規則 = 規
    return 規

def _幹(w: str, 規: Dict[str, Any]) -> str:
    w = ' '.join((w or '').strip().lower().split())
    if w in 規['不規則']:
        return 規['不規則'][w]
    for 尾, 切, 補 in 規['尾規']:
        if len(w) > 切 + 1 and w.endswith(尾):
            if 尾 == 's' and len(w) >= 2 and (w[-2] == 's'):
                continue
            return w[:-切] + 補
    return w

def _新未知(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _新常數(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _寫乘(簿: Any, t: int, 甲格: str, 乙格: str, 物號: str) -> str:
    積格 = _新未知(簿)
    編 = f'M.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 積格, 甲格, 物號, '倍', 乙格))
    return 積格

def _寫除(簿: Any, t: int, 總格: str, 除數: int, 物號: str) -> str:
    商格 = _新未知(簿)
    倍格 = _新常數(簿, Fraction(除數))
    編 = f'D.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 總格, 商格, 物號, '倍', 倍格))
    return 商格

def _寫差(簿: Any, t: int, 大格: str, 小格: str, 物號: str) -> str:
    差格 = _新未知(簿)
    編 = f'S.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 大格, 小格, 物號, '差', 差格))
    return 差格

def _寫和(簿: Any, t: int, 格列: List[str]) -> str:
    if len(格列) == 1:
        return 格列[0]
    和格 = _新未知(簿)
    編 = f'A.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, t, 和格, 格列))
    return 和格

def _換算液體(簿: Any, t: int, 格: str, 源位: str, 標位: str, 物號: str) -> Optional[str]:
    if 源位 == 標位:
        return 格
    if 源位 == 'l' and 標位 == 'ml':
        return _寫乘(簿, t, 格, _新常數(簿, Fraction(1000)), 物號)
    if 源位 == 'ml' and 標位 == 'l':
        return _寫除(簿, t, 格, 1000, 物號)
    return None

def _解流率(讀者: Any, 句們: List[str], 命中型: str, m_hit: re.Match, 規: Dict[str, Any]) -> Optional[str]:
    標位 = 規['液單位'].get(m_hit.group(1).lower(), '')
    if not 標位:
        return '流率容器問：未知液體單位'
    解析們: List[tuple] = []
    for s in 句們[:-1]:
        sc = (s or '').strip()
        if not sc:
            continue
        if 規['模糊式'] and 規['模糊式'].search(sc):
            return '流率容器問：含模糊量詞'
        if 規['另容拒'] and 規['另容拒'].match(sc):
            return '流率容器問：不同容器流率拒答'
        if 規['缺時拒'] and 規['缺時拒'].search(sc):
            return '流率容器問：缺持續時間拒答'
        對上 = False
        for 型, 式 in 規['流句型']:
            m = 式.match(sc)
            if not m:
                continue
            對上 = True
            if 型 == '時間流':
                主 = m.group(1).strip()
                if 規['另容拒'] and 規['另容拒'].match(主):
                    return '流率容器問：不同容器流率拒答'
                時1 = 規['時單位'].get(m.group(5).lower(), '')
                時2 = 規['時單位'].get(m.group(7).lower(), '')
                if not 時1 or 時1 != 時2:
                    return '流率容器問：時間單位不符'
            解析們.append((型, m))
            break
        if not 對上:
            return '流率容器問：流率題含非支援句型'
    if not any((x[0] in ('液初有', '液初在') for x in 解析們)) or not any((x[0] == '時間流' for x in 解析們)):
        return '流率容器問：缺初始量或流率'
    簿 = 讀者.簿
    簿.事實.clear()
    t = 1
    物號 = 簿.物號(m_hit.group(1).lower())
    初始格: Optional[str] = None
    增列: List[str] = []
    減列: List[str] = []
    流格列: List[str] = []
    for 型, m in 解析們:
        if 型 == '液初有':
            源位 = 規['液單位'].get(m.group(3).lower(), '')
            格 = _換算液體(簿, t, _新常數(簿, Fraction(m.group(2))), 源位, 標位, 物號)
            if not 格:
                return '流率容器問：液體單位不相容'
            初始格 = 格
        elif 型 == '液初在':
            源位 = 規['液單位'].get(m.group(2).lower(), '')
            格 = _換算液體(簿, t, _新常數(簿, Fraction(m.group(1))), 源位, 標位, 物號)
            if not 格:
                return '流率容器問：液體單位不相容'
            初始格 = 格
        elif 型 == '時間流':
            動 = ' '.join(m.group(2).lower().split())
            率格 = _新常數(簿, Fraction(m.group(3)))
            源位 = 規['液單位'].get(m.group(4).lower(), '')
            時格 = _新常數(簿, Fraction(m.group(6)))
            總量格 = _寫乘(簿, t, 率格, 時格, 物號)
            總量格 = _換算液體(簿, t, 總量格, 源位, 標位, 物號)
            if not 總量格:
                return '流率容器問：流率單位不相容'
            流格列.append(總量格)
            if 動 in 規['流增詞']:
                增列.append(總量格)
            elif 動 in 規['流減詞']:
                減列.append(總量格)
            else:
                return '流率容器問：未知流動詞'
        elif 型 == '單次流':
            源位 = 規['液單位'].get(m.group(2).lower(), '')
            動 = ' '.join(m.group(3).lower().split())
            格 = _換算液體(簿, t, _新常數(簿, Fraction(m.group(1))), 源位, 標位, 物號)
            if not 格:
                return '流率容器問：單次流單位不相容'
            if 動 in 規['流增詞']:
                增列.append(格)
            else:
                減列.append(格)
    if 命中型 == '問液流':
        簿.問 = _寫和(簿, t, 流格列)
    else:
        現 = 初始格
        if 增列:
            現 = _寫和(簿, t, [現] + 增列)
        if 減列:
            現 = _寫差(簿, t, 現, _寫和(簿, t, 減列), 物號)
        簿.問 = 現
    if hasattr(讀者, '未接'):
        讀者.未接 = set()
    return None

def _解容器(讀者: Any, 句們: List[str], m_hit: re.Match, 規: Dict[str, Any]) -> Optional[str]:
    問物 = _幹(m_hit.group(1), 規)
    解析們: List[tuple] = []
    容名 = ''
    物名 = ''
    有事件 = False
    for s in 句們[:-1]:
        sc = (s or '').strip()
        if not sc:
            continue
        if 規['模糊式'] and 規['模糊式'].search(sc):
            return '流率容器問：含模糊量詞'
        對上 = False
        for 型, 式 in 規['容句型']:
            if 型 == '全體增':
                continue
            m = 式.match(sc)
            if not m:
                continue
            對上 = True
            if 型 == '容數':
                容名 = _幹(m.group(2), 規)
            elif 型 == '每容初':
                if 容名 and _幹(m.group(1), 規) != 容名:
                    return '流率容器問：容器名不符'
                物名 = _幹(m.group(3), 規)
            elif 型 in ('每容失前', '每容失中', '每容失首', '每容主失', '每容增'):
                有事件 = True
                事容位 = 3 if 型 in ('每容失前', '每容增') else 4 if 型 == '每容失中' else 1
                if 容名 and _幹(m.group(事容位), 規) != 容名:
                    return '流率容器問：每容事件容器不符'
            elif 型 == '全體失':
                有事件 = True
                事物 = _幹(m.group(2), 規)
                if 物名 and 容名 and (事物 not in (物名, 容名)):
                    return '流率容器問：全體流失物不相容'
            解析們.append((型, m))
            break
        if not 對上:
            return '流率容器問：容器題含非支援句型'
    if not 容名 or not 物名 or (not 有事件) or (物名 != 問物):
        return '流率容器問：缺容器初始量或物名不符'
    簿 = 讀者.簿
    簿.事實.clear()
    t = 1
    物號 = 簿.物號(問物 or '件')
    容數格: Optional[str] = None
    每容初格: Optional[str] = None
    增列: List[str] = []
    減列: List[str] = []
    for 型, m in 解析們:
        if 型 == '容數':
            容數格 = _新常數(簿, Fraction(m.group(1)))
        elif 型 == '每容初':
            每容初格 = _新常數(簿, Fraction(m.group(2)))
        elif 型 in ('每容失前', '每容失中'):
            if _幹(m.group(2), 規) == 物名 and 容數格:
                減列.append(_寫乘(簿, t, 容數格, _新常數(簿, Fraction(m.group(1))), 物號))
        elif 型 in ('每容失首', '每容主失'):
            if _幹(m.group(3), 規) == 物名 and 容數格:
                減列.append(_寫乘(簿, t, 容數格, _新常數(簿, Fraction(m.group(2))), 物號))
        elif 型 == '每容增':
            if _幹(m.group(2), 規) == 物名 and 容數格:
                增列.append(_寫乘(簿, t, 容數格, _新常數(簿, Fraction(m.group(1))), 物號))
        elif 型 == '全體失':
            事物 = _幹(m.group(2), 規)
            if 事物 == 物名:
                減列.append(_新常數(簿, Fraction(m.group(1))))
            elif 事物 == 容名 and 容數格:
                容數格 = _寫差(簿, t, 容數格, _新常數(簿, Fraction(m.group(1))), 物號)
    if not 容數格 or not 每容初格:
        return '流率容器問：缺容器數或每容初'
    現 = _寫乘(簿, t, 容數格, 每容初格, 物號)
    if 增列:
        現 = _寫和(簿, t, [現] + 增列)
    if 減列:
        現 = _寫差(簿, t, 現, _寫和(簿, t, 減列), 物號)
    簿.問 = 現
    if hasattr(讀者, '未接'):
        讀者.未接 = set()
    return None

def _解產出(讀者: Any, 句們: List[str], m_hit: re.Match, 規: Dict[str, Any]) -> Optional[str]:
    問物 = _幹(m_hit.group(1), 規)
    身們 = [(s or '').strip() for s in 句們[:-1] if (s or '').strip()]
    if len(身們) != 1:
        return '流率容器問：單句工停句數不符'
    sc = 身們[0]
    if 規['模糊式'] and 規['模糊式'].search(sc):
        return '流率容器問：含模糊量詞'
    命中 = None
    for 型, 式 in 規['工句型']:
        m = 式.match(sc)
        if m:
            命中 = m
            break
    if not 命中:
        return '流率容器問：非單句工停句型'
    率數, 物詞, 位1, 總時數, 位2, 停時數, 位3 = 命中.groups()
    if _幹(物詞, 規) != 問物:
        return '流率容器問：產出物名不符'
    u1 = 規['時單位'].get(位1.lower(), 位1.lower())
    u2 = 規['時單位'].get(位2.lower(), 位2.lower())
    u3 = 規['時單位'].get(位3.lower(), 位3.lower())
    if not (u1 and u1 == u2 == u3):
        return '流率容器問：工停時間單位不符'
    簿 = 讀者.簿
    for nm in re.finditer('\\b(\\d+(?:\\.\\d+)?)\\b', sc):
        位 = nm.start(1)
        if any((si == 0 and abs(sp - 位) <= 1 for si, sp in 簿.數格)):
            continue
        名 = 簿.新量名('q')
        值 = Fraction(nm.group(1))
        簿.量名[名] = 值
        while (0, 位) in 簿.數格:
            位 += 1
        簿.數格[0, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '工停'}
    簿.事實.clear()
    t = 1
    物號 = 簿.物號(問物 or '件')
    淨時 = _寫差(簿, t, _新常數(簿, Fraction(總時數)), _新常數(簿, Fraction(停時數)), 物號)
    總量 = _寫乘(簿, t, _新常數(簿, Fraction(率數)), 淨時, 物號)
    簿.問 = 總量
    if hasattr(讀者, '未接'):
        讀者.未接 = set()
    return None

def 流率容器問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '流率容器問：句數不足'
    問 = (問句 or '').strip()
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if not m:
            continue
        if 型 in ('問液流', '問液餘'):
            return _解流率(讀者, 句們, 型, m, 規)
        if 型 == '問容餘':
            return _解容器(讀者, 句們, m, 規)
        if 型 == '問產出':
            return _解產出(讀者, 句們, m, 規)
    return '流率容器問：問句不符'
