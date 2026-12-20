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
    p = _找檔案('多箱裝載與單體速率_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '箱句': [], '率句': [], '問殼們': []}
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
            elif 組 == '箱句':
                規['箱句'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '率句':
                規['率句'].append((項['型'], re.compile(項['正則'])))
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

def _寫除(簿: Any, t: int, 總格: str, 除格: str, 物號: str) -> str:
    商格 = _新未知(簿)
    編 = f'D.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 總格, 商格, 物號, '倍', 除格))
    return 商格

def 箱率句(讀者: Any, i: int, 句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '箱率句：句數不足'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '箱率句：問句不屬本模組'
    sc = (句 or '').strip()
    if not sc or (規['模糊式'] and 規['模糊式'].search(sc)):
        return '箱率句：跳過'
    if not any((式.match(sc) for _, 式 in 規['箱句'] + 規['率句'])):
        return '箱率句：不符'
    簿 = 讀者.簿
    for nm in re.finditer('\\b(\\d+(?:\\.\\d+)?)\\b', sc):
        位 = nm.start(1)
        if any((si == i and abs(sp - 位) <= 1 for si, sp in 簿.數格)):
            continue
        名 = 簿.新量名('q')
        值 = Fraction(nm.group(1))
        簿.量名[名] = 值
        while (i, 位) in 簿.數格:
            位 += 1
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '箱率'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)
    return None

def 箱率問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '箱率問：句數不足'
    問 = (問句 or '').strip()
    if 規['模糊式'] and 規['模糊式'].search(問):
        return '箱率問：問句含模糊量詞'
    問型 = ''
    m_問 = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            問型 = 型
            m_問 = m
            break
    if not 問型 or m_問 is None:
        return '箱率問：問句不符'
    身們 = [(s or '').strip() for s in 句們[:-1] if (s or '').strip()]
    if not 身們 or any((規['模糊式'] and 規['模糊式'].search(s) for s in 身們)):
        return '箱率問：題身含模糊量詞'
    簿 = 讀者.簿
    t = 1
    if 問型 == '問雙日合' and len(身們) == 1:
        m = 規['箱句'][4][1].match(身們[0])
        if m and _幹(m.group(2), 規) == _幹(m.group(4), 規) == _幹(m_問.group(1), 規):
            _清帳(讀者)
            簿.問 = _寫加(簿, t, [_新常數(簿, Fraction(m.group(1))), _新常數(簿, Fraction(m.group(3)))])
            return None
        return '箱率問：雙日句型不符'
    if 問型 == '問單體時':
        問時 = _幹(m_問.group(1), 規)
        問主 = ' '.join(m_問.group(2).lower().split())
        目量 = Fraction(m_問.group(3))
        問物 = _幹(m_問.group(4), 規)
        率表: Dict[str, tuple] = {}
        for s in 身們:
            m = 規['率句'][0][1].match(s)
            if not m:
                return '箱率問：含非速率句'
            主 = ' '.join(m.group(1).lower().split())
            率表[主] = (Fraction(m.group(2)), _幹(m.group(3), 規), _幹(m.group(4), 規))
        if 問主 not in 率表:
            return '箱率問：問主不在速率表中'
        率值, 率物, 率時 = 率表[問主]
        if 率物 != 問物 or 率時 != 問時 or 率值 <= 0:
            return '箱率問：速率物或時間單位不符'
        _清帳(讀者)
        簿.問 = _寫除(簿, t, _新常數(簿, 目量), _新常數(簿, 率值), 簿.物號('ml'))
        return None
    if 問型 == '問箱餘':
        箱數: Optional[Fraction] = None
        箱名 = ''
        每裝: Optional[Fraction] = None
        品名 = ''
        增減們: List[tuple] = []
        for s in 身們:
            命中 = False
            for 型, 式 in 規['箱句'][:4]:
                m = 式.match(s)
                if not m:
                    continue
                命中 = True
                if 型 == '有箱數':
                    箱數 = Fraction(m.group(1))
                    箱名 = _幹(m.group(2), 規)
                elif 型 == '每箱裝':
                    if 箱名 and _幹(m.group(1), 規) != 箱名:
                        return '箱率問：箱名不符'
                    每裝 = Fraction(m.group(2))
                    品名 = _幹(m.group(3), 規)
                elif 型 == '損耗減':
                    if 品名 and _幹(m.group(2), 規) != 品名:
                        return '箱率問：損耗品名不符'
                    增減們.append(('減', Fraction(m.group(1))))
                elif 型 == '補充加':
                    if 品名 and _幹(m.group(2), 規) != 品名:
                        return '箱率問：補充品名不符'
                    增減們.append(('加', Fraction(m.group(1))))
                break
            if not 命中:
                return '箱率問：含非箱裝句型'
        if 箱數 is None or 每裝 is None or _幹(m_問.group(1), 規) != 品名:
            return '箱率問：箱裝條件不全或品名不符'
        if m_問.group(2) and (not any((op == '減' for op, _ in 增減們))):
            return '箱率問：無扣減事件卻問剩餘'
        問箱 = _幹(m_問.group(3) or m_問.group(4) or '', 規)
        if 問箱 and 問箱 != 箱名:
            return '箱率問：問句箱名不符'
        _清帳(讀者)
        現格 = _寫乘(簿, t, _新常數(簿, 箱數), _新常數(簿, 每裝), 簿.物號(品名 or '件'))
        for op, val in 增減們:
            if op == '減':
                現格 = _寫減(簿, t, 現格, _新常數(簿, val))
            else:
                現格 = _寫加(簿, t, [現格, _新常數(簿, val)])
        簿.問 = 現格
        return None
    return '箱率問：不支援'
