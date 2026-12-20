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
    p = _找檔案('材料消耗與場所歸屬_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '代詞表': set(), '數詞表': {}, '減動詞': set(), '增動詞': set(), '材所句': [], '意願句': [], '問殼們': []}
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
            elif 組 == '代詞表':
                規['代詞表'] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '數詞表':
                規['數詞表'] = {k.lower(): int(v) for k, v in (項.get('對照') or {}).items()}
            elif 組 == '減動詞':
                規['減動詞'] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '增動詞':
                規['增動詞'] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '材所句':
                規['材所句'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '意願句':
                規['意願句'].append((項['型'], re.compile(項['正則'])))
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

def _數值(s: str, 規: Dict[str, Any]) -> Optional[Fraction]:
    sc = ' '.join((s or '').strip().lower().split())
    if sc in 規['數詞表']:
        return Fraction(規['數詞表'][sc])
    try:
        return Fraction(sc)
    except Exception:
        return None

def _新未知(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _新常數(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _清帳(讀者: Any) -> None:
    簿 = 讀者.簿
    簿.事實.clear()
    if hasattr(簿, '率量') and isinstance(簿.率量, dict):
        簿.率量.clear()
    if hasattr(讀者, '未接'):
        讀者.未接 = set()

def _寫加(簿: Any, t: int, 格列: List[str]) -> str:
    和格 = _新未知(簿)
    編 = f'A.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, t, 和格, 格列))
    return 和格

def _寫減(簿: Any, t: int, 總格: str, 減格: str) -> str:
    餘格 = _新未知(簿)
    編 = f'S.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, t, 總格, [減格, 餘格]))
    return 餘格

def _寫乘(簿: Any, t: int, 甲格: str, 乙格: str, 物號: str) -> str:
    積格 = _新未知(簿)
    編 = f'M.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 積格, 甲格, 物號, '倍', 乙格))
    return 積格

def 材所句(讀者: Any, i: int, 句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '材所句：句數不足'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '材所句：問句不屬本模組'
    sc = (句 or '').strip()
    if not sc or (規['模糊式'] and 規['模糊式'].search(sc)):
        return '材所句：跳過'
    全式 = 規['材所句'] + 規['意願句']
    if not any((式.match(sc) for _, 式 in 全式)):
        return '材所句：不符'
    簿 = 讀者.簿
    有數 = False
    for nm in re.finditer('\\b(\\d+(?:\\.\\d+)?)\\b', sc):
        有數 = True
        位 = nm.start(1)
        if any((si == i and abs(sp - 位) <= 1 for si, sp in 簿.數格)):
            continue
        名 = 簿.新量名('q')
        值 = Fraction(nm.group(1))
        簿.量名[名] = 值
        while (i, 位) in 簿.數格:
            位 += 1
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '材所'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)
    if not 有數 and hasattr(讀者, '未接'):
        名 = _新未知(簿)
        讀者.未接.add(名)
    return None

def _解意願買產(讀者: Any, 身們: List[str], 問型: str, m_問: re.Match, 規: Dict[str, Any]) -> Optional[str]:
    意主 = ''
    意量: Optional[Fraction] = None
    意物 = ''
    意副物 = ''
    每價量: Optional[Fraction] = None
    每價物 = ''
    每產物 = ''
    折數: Optional[Fraction] = None
    for s in 身們:
        命中 = False
        for 型, 式 in 規['意願句']:
            m = 式.match(s)
            if not m:
                continue
            命中 = True
            if 型 == '意圖量':
                意主 = m.group(1).lower()
                意量 = _數值(m.group(2), 規)
                意物 = _幹(m.group(3), 規)
                意副物 = _幹(m.group(4), 規) if m.group(4) else ''
            elif 型 == '每件價量':
                每價物 = _幹(m.group(1), 規)
                每價量 = Fraction(m.group(2))
                每產物 = _幹(m.group(3), 規) if m.group(3) else ''
            elif 型 == '原價折扣':
                每價物 = _幹(m.group(1), 規)
                每價量 = Fraction(m.group(2))
                折數 = Fraction(m.group(3))
            elif 型 == '原價段':
                每價物 = _幹(m.group(1), 規)
                每價量 = Fraction(m.group(2))
            elif 型 == '折扣段':
                折數 = Fraction(m.group(1))
            elif 型 in ('無關擁有', '未遂承諾'):
                pass
            else:
                return '材所問：意願句含非預期動作'
            break
        if not 命中:
            return '材所問：意願題含非支援句型'
    if not 意主 or 意量 is None or 每價量 is None:
        return '材所問：意願條件不全'
    if 每價物 and 每價物 != 意物:
        return '材所問：每件品名與意願品名不符'
    簿 = 讀者.簿
    t = 1
    物號 = 簿.物號('ml')
    if 問型 == '問將付':
        問人 = m_問.group(1).lower()
        問物 = _幹(m_問.group(2), 規) if m_問.group(2) else ''
        if 問人 not in 規['代詞表'] and 問人 != 意主:
            return '材所問：付款人不符'
        if 問物 and 問物 != 意物:
            return '材所問：付款品名不符'
        _清帳(讀者)
        總 = _寫乘(簿, t, _新常數(簿, 意量), _新常數(簿, 每價量), 物號)
        if 折數 is not None:
            折率 = _寫減(簿, t, _新常數(簿, Fraction(100)), _新常數(簿, 折數))
            折額 = _寫乘(簿, t, 總, 折率, 物號)
            簿.問 = _寫乘(簿, t, 折額, _新常數(簿, Fraction(1, 100)), 物號)
        else:
            簿.問 = 總
        return None
    if 問型 == '問將產':
        問物 = _幹(m_問.group(1), 規)
        問人 = m_問.group(2).lower()
        if 問人 not in 規['代詞表'] and 問人 != 意主:
            return '材所問：產出人不符'
        if 問物 != 每產物 and 問物 != 意副物:
            return '材所問：產出品名不符'
        _清帳(讀者)
        簿.問 = _寫乘(簿, t, _新常數(簿, 意量), _新常數(簿, 每價量), 物號)
        return None
    return '材所問：意願問型不符'

def 材所問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '材所問：句數不足'
    問 = (問句 or '').strip()
    if 規['模糊式'] and 規['模糊式'].search(問):
        return '材所問：問句含模糊量詞'
    問型 = ''
    m_問 = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            問型 = 型
            m_問 = m
            break
    if not 問型 or m_問 is None:
        return '材所問：問句不符'
    身們 = [(s or '').strip() for s in 句們[:-1] if (s or '').strip()]
    if not 身們 or any((規['模糊式'] and 規['模糊式'].search(s) for s in 身們)):
        return '材所問：題身無效或含模糊量詞'
    if 問型 in ('問將付', '問將產'):
        return _解意願買產(讀者, 身們, 問型, m_問, 規)
    初主 = ''
    初數: Optional[Fraction] = None
    初物 = ''
    操作們: List[tuple] = []
    for idx, s in enumerate(身們):
        命中 = False
        for 型, 式 in 規['材所句'] + 規['意願句']:
            m = 式.match(s)
            if not m:
                continue
            命中 = True
            if idx == 0 and 型 in ('機材初有', '人材初有'):
                初主 = _幹(m.group(1), 規)
                初數 = Fraction(m.group(2))
                初物 = _幹(m.group(3), 規)
            elif 型 == '材料補加':
                if _幹(m.group(2), 規) != 初物:
                    return '材所問：補加品名不符'
                操作們.append(('加', Fraction(m.group(1))))
            elif 型 == '機耗率時':
                if _幹(m.group(2), 規) != 初物 or _幹(m.group(3), 規) != _幹(m.group(5), 規):
                    return '材所問：耗率單位不符'
                操作們.append(('減積', Fraction(m.group(1)), Fraction(m.group(4))))
            elif 型 == '機耗單量':
                if _幹(m.group(2), 規) != 初物:
                    return '材所問：耗量品名不符'
                操作們.append(('減', Fraction(m.group(1))))
            elif 型 == '人耗製物':
                if _幹(m.group(3), 規) != 初物:
                    return '材所問：製物品名不符'
                操作們.append(('減', Fraction(m.group(2))))
            elif 型 == '異主同場增':
                if _幹(m.group(2), 規) == 初物 and _幹(m.group(3), 規) == 初主:
                    操作們.append(('加', Fraction(m.group(1))))
            elif 型 == '異主同場減':
                if _幹(m.group(2), 規) != 初物:
                    return '材所問：同場減品名不符'
                指定場 = _幹(m.group(3), 規) if m.group(3) else ''
                if not 指定場 or 指定場 == 初主:
                    操作們.append(('減', Fraction(m.group(1))))
            elif 型 == '異主他場':
                他場 = _幹(m.group(3), 規) if m.group(3) else ''
                if 他場 and 他場 == 初主 and (_幹(m.group(2), 規) == 初物):
                    操作們.append(('加', Fraction(m.group(1))))
            elif 型 == '實作增減':
                動 = m.group(2).lower()
                if _幹(m.group(4), 規) != 初物:
                    return '材所問：實作品名不符'
                if 動 in 規['減動詞']:
                    操作們.append(('減', Fraction(m.group(3))))
                elif 動 in 規['增動詞']:
                    操作們.append(('加', Fraction(m.group(3))))
                else:
                    return '材所問：未知實作動詞'
            elif 型 in ('無關速率', '異主無變', '未遂承諾'):
                pass
            elif 型 == '無關擁有':
                pass
            else:
                return '材所問：含非預期句型位置'
            break
        if not 命中:
            return '材所問：含非支援句型'
    if 初數 is None:
        return '材所問：缺初始量'
    問物 = _幹(m_問.group(1), 規)
    if 問物 != 初物:
        return '材所問：問物與初物不符'
    if 問型 == '問場所現':
        問場 = _幹(m_問.group(2) or m_問.group(3) or '', 規)
        if 問場 and 問場 != 初主:
            return '材所問：問場所不符'
    elif 問型 == '問人現':
        問人 = m_問.group(2).lower()
        if 問人 not in 規['代詞表'] and _幹(問人, 規) != 初主:
            return '材所問：問人不符'
    簿 = 讀者.簿
    t = 1
    物號 = 簿.物號(初物 or '件')
    _清帳(讀者)
    現格 = _新常數(簿, 初數)
    if not 操作們:
        簿.問 = _寫加(簿, t, [現格, _新常數(簿, Fraction(0))])
        return None
    for 項 in 操作們:
        if 項[0] == '加':
            現格 = _寫加(簿, t, [現格, _新常數(簿, 項[1])])
        elif 項[0] == '減':
            現格 = _寫減(簿, t, 現格, _新常數(簿, 項[1]))
        elif 項[0] == '減積':
            耗格 = _寫乘(簿, t, _新常數(簿, 項[1]), _新常數(簿, 項[2]), 物號)
            現格 = _寫減(簿, t, 現格, 耗格)
    簿.問 = 現格
    return None
