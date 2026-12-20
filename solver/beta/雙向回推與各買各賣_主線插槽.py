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
    p = _找檔案('雙向回推與各買各賣_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '代詞表': set(), '數詞表': {}, '切分切': None, '回各句': [], '問殼們': []}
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
            elif 組 == '切分切':
                規['切分切'] = re.compile(項['正則'])
            elif 組 == '回各句':
                規['回各句'].append((項['型'], re.compile(項['正則'])))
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
    sc = (s or '').strip().lower()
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

def 回各句(讀者: Any, i: int, 句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '回各句：句數不足'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '回各句：問句不屬本模組'
    sc = (句 or '').strip()
    if not sc or (規['模糊式'] and 規['模糊式'].search(sc)):
        return '回各句：跳過'
    命中型 = ''
    命中m = None
    for 型, 式 in 規['回各句']:
        m = 式.match(sc)
        if m:
            命中型 = 型
            命中m = m
            break
    if not 命中型 and 規['切分切']:
        段們 = [x.strip().rstrip('.') for x in 規['切分切'].split(sc.rstrip('.')) if x.strip()]
        價式 = next((式 for 型, 式 in 規['回各句'] if 型 == '單品價'), None)
        if 段們 and 價式 and all((價式.match(d) for d in 段們)):
            命中型 = '單品價'
    if not 命中型:
        return '回各句：不符'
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
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '回各'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)
    if not 有數 and 命中型 == '各買賣' and (命中m is not None):
        值 = _數值(命中m.group(3), 規)
        if 值 is not None:
            有數 = True
            名 = 簿.新量名('q')
            簿.量名[名] = 值
            位 = 命中m.start(3)
            while (i, 位) in 簿.數格:
                位 += 1
            簿.數格[i, 位] = {'格': 名, '值': 值, '文': 命中m.group(3), '主': '', '物': '數', '角色': '回各'}
            if hasattr(讀者, '未接'):
                讀者.未接.add(名)
    if not 有數 and hasattr(讀者, '未接'):
        名 = _新未知(簿)
        讀者.未接.add(名)
    return None

def 回各問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '回各問：句數不足'
    問 = (問句 or '').strip()
    if 規['模糊式'] and 規['模糊式'].search(問):
        return '回各問：問句含模糊量詞'
    問型 = ''
    m_問 = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            問型 = 型
            m_問 = m
            break
    if not 問型 or m_問 is None:
        return '回各問：問句不符'
    身們 = [(s or '').strip() for s in 句們[:-1] if (s or '').strip()]
    if not 身們 or any((規['模糊式'] and 規['模糊式'].search(s) for s in 身們)):
        return '回各問：題身含模糊量詞'
    解析們: List[tuple] = []
    價式 = next((式 for 型, 式 in 規['回各句'] if 型 == '單品價'), None)
    for s in 身們:
        對上 = False
        for 型, 式 in 規['回各句']:
            m = 式.match(s)
            if m:
                解析們.append((型, m))
                對上 = True
                break
        if not 對上 and 規['切分切'] and 價式:
            段們 = [x.strip().rstrip('.') for x in 規['切分切'].split(s.rstrip('.')) if x.strip()]
            if 段們 and all((價式.match(d) for d in 段們)):
                for d in 段們:
                    解析們.append(('單品價', 價式.match(d)))
                對上 = True
        if not 對上:
            return '回各問：含非支援句型'
    簿 = 讀者.簿
    t = 1
    if 問型 == '問事件前':
        問物 = _幹(m_問.group(1), 規)
        問人 = m_問.group(2).lower()
        出列: List[Fraction] = []
        進列: List[Fraction] = []
        終值: Optional[Fraction] = None
        主名 = ''
        for 型, m in 解析們:
            if 型 == '性補充':
                continue
            if 型 == '事出':
                人 = m.group(1).lower()
                if 人 not in 規['代詞表']:
                    主名 = 主名 or 人
                物 = _幹(m.group(3), 規) if m.group(3) else ''
                if 物 and 物 != 問物:
                    return '回各問：事出品名不符'
                出列.append(Fraction(m.group(2)))
            elif 型 == '事進':
                人 = m.group(1).lower()
                if 人 not in 規['代詞表']:
                    主名 = 主名 or 人
                物 = _幹(m.group(3) or m.group(4) or '', 規)
                if 物 and 物 != 問物:
                    return '回各問：事進品名不符'
                進列.append(Fraction(m.group(2)))
            elif 型 == '人持有':
                人 = m.group(1).lower()
                if 人 not in 規['代詞表']:
                    主名 = 主名 or 人
                if _幹(m.group(3), 規) != 問物:
                    return '回各問：持有品名不符'
                終值 = Fraction(m.group(2))
            else:
                return '回各問：回推含非事件句'
        if 終值 is None or (not 出列 and (not 進列)):
            return '回各問：回推條件不全'
        if 問人 not in 規['代詞表'] and 主名 and (問人 != 主名):
            return '回各問：回推主體不符'
        _清帳(讀者)
        現格 = _新常數(簿, 終值)
        for v in 出列:
            現格 = _寫加(簿, t, [現格, _新常數(簿, v)])
        for v in 進列:
            現格 = _寫減(簿, t, 現格, _新常數(簿, v))
        簿.問 = 現格
        return None
    if 問型 == '問花費':
        問人 = m_問.group(1).lower()
        價列: List[Fraction] = []
        買量: Optional[Fraction] = None
        買主 = ''
        for 型, m in 解析們:
            if 型 == '單品價':
                價列.append(Fraction(m.group(2)))
            elif 型 == '各買賣':
                買主 = m.group(1).lower()
                買量 = _數值(m.group(3), 規)
            else:
                return '回各問：各買題含非價句'
        if not 價列 or 買量 is None:
            return '回各問：各買條件不全'
        if 問人 not in 規['代詞表'] and 買主 and (問人 != 買主):
            return '回各問：買家不符'
        _清帳(讀者)
        價格列 = [_新常數(簿, p) for p in 價列]
        單組和 = 價格列[0] if len(價格列) == 1 else _寫加(簿, t, 價格列)
        簿.問 = _寫乘(簿, t, 單組和, _新常數(簿, 買量), 簿.物號('ml'))
        return None
    if 問型 == '問人現':
        問物 = _幹(m_問.group(1), 規)
        問人 = m_問.group(2).lower()
        if any((型 == '各買賣' for 型, _ in 解析們)):
            有表: Dict[str, Fraction] = {}
            賣量: Optional[Fraction] = None
            主名 = ''
            for 型, m in 解析們:
                if 型 == '人持有':
                    人 = m.group(1).lower()
                    if 人 not in 規['代詞表']:
                        主名 = 主名 or 人
                    有表[_幹(m.group(3), 規)] = Fraction(m.group(2))
                elif 型 == '各買賣':
                    賣量 = _數值(m.group(3), 規)
                else:
                    return '回各問：各賣題含非預期句'
            if 賣量 is None or 問物 not in 有表:
                return '回各問：各賣條件不全'
            if 問人 not in 規['代詞表'] and 主名 and (問人 != 主名):
                return '回各問：問人不符'
            _清帳(讀者)
            簿.問 = _寫減(簿, t, _新常數(簿, 有表[問物]), _新常數(簿, 賣量))
            return None
        if any((型 == '取半' for 型, _ in 解析們)):
            人有: Dict[str, Fraction] = {}
            取主 = ''
            被取 = ''
            取物 = ''
            for 型, m in 解析們:
                if 型 == '人持有':
                    if _幹(m.group(3), 規) != 問物:
                        return '回各問：取半品名不符'
                    人有[m.group(1).lower()] = Fraction(m.group(2))
                elif 型 == '取半':
                    取主, 被取, 取物 = (m.group(1).lower(), m.group(2).lower(), _幹(m.group(3), 規))
                else:
                    return '回各問：取半題含非預期句'
            if 取物 != 問物 or 被取 not in 人有:
                return '回各問：取半條件不全'
            _清帳(讀者)
            半格 = _寫乘(簿, t, _新常數(簿, 人有[被取]), _新常數(簿, Fraction(1, 2)), 簿.物號('ml'))
            if 問人 == 取主:
                原格 = _新常數(簿, 人有.get(取主, Fraction(0)))
                簿.問 = _寫加(簿, t, [原格, 半格])
                return None
            if 問人 == 被取:
                簿.問 = _寫減(簿, t, _新常數(簿, 人有[被取]), 半格)
                return None
    return '回各問：組合不符'
