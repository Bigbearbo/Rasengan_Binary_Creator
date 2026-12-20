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
    p = _找檔案('單位換算加減_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '代詞表': set(), '單位表': {}, '量句': [], '問殼們': []}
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
            elif 組 == '代詞表':
                規['代詞表'] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '單位表':
                規['單位表'] = {k.lower(): (v[0], Fraction(v[1])) for k, v in (項.get('對照') or {}).items()}
            elif 組 == '量句':
                規['量句'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '問殼':
                規['問殼們'].append((項['型'], re.compile(項['正則'])))
    _快取規則 = 規
    return 規

def _幹(w: str, 規: Dict[str, Any]) -> str:
    w = ' '.join((w or '').strip().lower().split())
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

def 單換句(讀者: Any, i: int, 句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '單換句：句數不足'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '單換句：問句不屬本模組'
    sc = (句 or '').strip()
    if not sc or (規['模糊式'] and 規['模糊式'].search(sc)):
        return '單換句：跳過'
    if not any((式.match(sc) for _, 式 in 規['量句'])):
        return '單換句：不符'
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
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '單換'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)
    return None

def 單換問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '單換問：句數不足'
    問 = (問句 or '').strip()
    if 規['模糊式'] and 規['模糊式'].search(問):
        return '單換問：問句含模糊量詞'
    問型 = ''
    m_問 = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            問型 = 型
            m_問 = m
            break
    if not 問型 or m_問 is None:
        return '單換問：問句不符'
    問單 = m_問.group(1).lower()
    if 問單 not in 規['單位表']:
        return '單換問：未知問句單位'
    目維, 目率 = 規['單位表'][問單]
    身們 = [(s or '').strip() for s in 句們[:-1] if (s or '').strip()]
    if not 身們 or any((規['模糊式'] and 規['模糊式'].search(s) for s in 身們)):
        return '單換問：題身含模糊量詞'
    加項們: List[tuple] = []
    減項們: List[tuple] = []
    主名 = ''
    容物 = ''
    for s in 身們:
        命中 = False
        for 型, 式 in 規['量句']:
            m = 式.match(s)
            if not m:
                continue
            命中 = True
            if 型 == '容器持':
                容 = _幹(m.group(1), 規)
                if not 容物:
                    容物 = 容
                elif 容 != 容物:
                    return '單換問：容器品類不一致'
                單 = m.group(3).lower()
                if 單 not in 規['單位表'] or 規['單位表'][單][0] != 目維:
                    return '單換問：單位維度不符'
                加項們.append((Fraction(m.group(2)), 規['單位表'][單][1]))
            elif 型 == '人持有':
                人 = m.group(1).lower()
                if 人 not in 規['代詞表']:
                    if not 主名:
                        主名 = 人
                    elif 人 != 主名:
                        return '單換問：主體不一致'
                單 = m.group(3).lower()
                if 單 not in 規['單位表'] or 規['單位表'][單][0] != 目維:
                    return '單換問：單位維度不符'
                加項們.append((Fraction(m.group(2)), 規['單位表'][單][1]))
            elif 型 == '人複持':
                人 = m.group(1).lower()
                if 人 not in 規['代詞表']:
                    if not 主名:
                        主名 = 人
                    elif 人 != 主名:
                        return '單換問：主體不一致'
                單1, 單2 = (m.group(3).lower(), m.group(5).lower())
                if 單1 not in 規['單位表'] or 單2 not in 規['單位表']:
                    return '單換問：未知單位'
                if 規['單位表'][單1][0] != 目維 or 規['單位表'][單2][0] != 目維:
                    return '單換問：單位維度不符'
                加項們.append((Fraction(m.group(2)), 規['單位表'][單1][1]))
                加項們.append((Fraction(m.group(4)), 規['單位表'][單2][1]))
            elif 型 in ('人花減', '人直減'):
                人 = m.group(1).lower()
                if 人 not in 規['代詞表'] and 主名 and (人 != 主名):
                    return '單換問：扣減主體不一致'
                單 = m.group(3).lower()
                if 單 not in 規['單位表'] or 規['單位表'][單][0] != 目維:
                    return '單換問：扣減維度不符'
                減項們.append((Fraction(m.group(2)), 規['單位表'][單][1]))
            break
        if not 命中:
            return '單換問：含非支援句型'
    if not 加項們:
        return '單換問：缺少初始量'
    if 問型 == '問容器合':
        if 容物 and _幹(m_問.group(2), 規) != 容物:
            return '單換問：問容器名不符'
    elif 問型 == '問人餘':
        問人 = m_問.group(2).lower()
        if 問人 not in 規['代詞表'] and 主名 and (問人 != 主名):
            return '單換問：問人不符'
    簿 = 讀者.簿
    t = 1
    物號 = 簿.物號('ml')
    _清帳(讀者)

    def _換底格(值: Fraction, 率: Fraction) -> str:
        格 = _新常數(簿, 值)
        if 率 == 1:
            return 格
        return _寫乘(簿, t, 格, _新常數(簿, 率), 物號)
    底加列 = [_換底格(v, r) for v, r in 加項們]
    現格 = 底加列[0] if len(底加列) == 1 else _寫加(簿, t, 底加列)
    for v, r in 減項們:
        現格 = _寫減(簿, t, 現格, _換底格(v, r))
    if 目率 == 1:
        簿.問 = 現格 if len(底加列) > 1 or 減項們 else _寫加(簿, t, [現格, _新常數(簿, Fraction(0))])
    else:
        簿.問 = _寫除(簿, t, 現格, _新常數(簿, 目率), 物號)
    return None
