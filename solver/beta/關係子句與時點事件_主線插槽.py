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
    p = _找檔案('關係子句與時點事件_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '代詞表': set(), '倍數表': {}, '誰句型': [], '時句型': [], '問殼們': []}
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
            elif 組 == '倍數表':
                規['倍數表'] = {k.lower(): int(v) for k, v in (項.get('對照') or {}).items()}
            elif 組 == '誰句型':
                規['誰句型'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '時句型':
                規['時句型'].append((項['型'], re.compile(項['正則'])))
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

def _寫倍(簿: Any, t: int, 源格: str, 倍值: Fraction, 物號: str) -> str:
    目格 = _新未知(簿)
    編 = f'M.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 目格, 源格, 物號, '倍', _新常數(簿, 倍值)))
    return 目格

def 關時句(讀者: Any, i: int, 句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '關時句：句數不足'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '關時句：問句不屬本模組'
    sc = (句 or '').strip()
    if not sc or (規['模糊式'] and 規['模糊式'].search(sc)):
        return '關時句：跳過'
    全式 = 規['誰句型'] + 規['時句型']
    if not any((式.match(sc) for _, 式 in 全式)):
        return '關時句：不符'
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
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '關時'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)
    if not 有數 and hasattr(讀者, '未接'):
        名 = _新未知(簿)
        讀者.未接.add(名)
    return None

def 關時問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    問 = (問句 or '').strip()
    if 規['模糊式'] and 規['模糊式'].search(問):
        return '關時問：問句含模糊量詞'
    問型 = ''
    m_問 = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            問型 = 型
            m_問 = m
            break
    if not 問型 or m_問 is None:
        return '關時問：問句不符'
    簿 = 讀者.簿
    t = 1
    if 問型 == '問單句用餘':
        用數, 用位, 容數, 容位, 問位 = m_問.groups()
        if _幹(用位, 規) != _幹(容位, 規) or _幹(用位, 規) != _幹(問位, 規):
            return '關時問：單句用餘單位不符'
        _清帳(讀者)
        簿.問 = _寫減(簿, t, _新常數(簿, Fraction(容數)), _新常數(簿, Fraction(用數)))
        return None
    身們 = [(s or '').strip() for s in 句們[:-1] if (s or '').strip()]
    if not 身們 or any((規['模糊式'] and 規['模糊式'].search(s) for s in 身們)):
        return '關時問：題身無效或含模糊量詞'
    解析們: List[tuple] = []
    for s in 身們:
        對上 = False
        for 型, 式 in 規['誰句型'] + 規['時句型']:
            m = 式.match(s)
            if m:
                解析們.append((型, m))
                對上 = True
                break
        if not 對上:
            return '關時問：含非支援句型'
    型列 = [x[0] for x in 解析們]
    if 問型 == '問親齡':
        if 型列 == ['齡差起', '齡現今']:
            m1, m2 = (解析們[0][1], 解析們[1][1])
            if m1.group(1).lower() == m2.group(1).lower() and _幹(m1.group(3), 規) == _幹(m_問.group(1), 規):
                a, b, c = (Fraction(m1.group(2)), Fraction(m1.group(4)), Fraction(m2.group(2)))
                _清帳(讀者)
                ag, bg, cg = (_新常數(簿, a), _新常數(簿, b), _新常數(簿, c))
                簿.問 = _寫加(簿, t, [cg, _寫減(簿, t, bg, ag)]) if b >= a else _寫減(簿, t, cg, _寫減(簿, t, ag, bg))
                return None
        if 型列 == ['人昔齡', '親昔齡', '齡現今']:
            m1, m2, m3 = (解析們[0][1], 解析們[1][1], 解析們[2][1])
            if m1.group(1).lower() == m3.group(1).lower() and _幹(m2.group(1), 規) == _幹(m_問.group(1), 規):
                a, b, c = (Fraction(m1.group(2)), Fraction(m2.group(2)), Fraction(m3.group(2)))
                _清帳(讀者)
                ag, bg, cg = (_新常數(簿, a), _新常數(簿, b), _新常數(簿, c))
                簿.問 = _寫加(簿, t, [cg, _寫減(簿, t, bg, ag)]) if b >= a else _寫減(簿, t, cg, _寫減(簿, t, ag, bg))
                return None
        return '關時問：齡差句型不符'
    if len(解析們) == 1 and 問型 == '問人現':
        型, m = 解析們[0]
        問物 = _幹(m_問.group(1), 規)
        問人 = m_問.group(2).lower()
        if 型 in ('誰有減', '誰買替'):
            人 = m.group(1).lower()
            物1, 物2 = (_幹(m.group(3), 規), _幹(m.group(5), 規))
            if 物1 == 物2 == 問物 and (問人 in 規['代詞表'] or 問人 == 人):
                _清帳(讀者)
                簿.問 = _寫減(簿, t, _新常數(簿, Fraction(m.group(2))), _新常數(簿, Fraction(m.group(4))))
                return None
        if 型 == '給誰原':
            物1, 物2 = (_幹(m.group(3), 規), _幹(m.group(6), 規))
            收 = m.group(4).lower()
            if 物1 == 物2 == 問物 and (問人 in 規['代詞表'] or 問人 == 收):
                _清帳(讀者)
                簿.問 = _寫加(簿, t, [_新常數(簿, Fraction(m.group(2))), _新常數(簿, Fraction(m.group(5)))])
                return None
        if 型 == '倍誰有':
            主 = m.group(1).lower()
            倍值 = 規['倍數表'].get(' '.join(m.group(2).lower().split()))
            物1, 物2 = (_幹(m.group(3), 規), _幹(m.group(6), 規))
            if 倍值 and 物1 == 物2 == 問物 and (問人 in 規['代詞表'] or 問人 == 主):
                _清帳(讀者)
                簿.問 = _寫倍(簿, t, _新常數(簿, Fraction(m.group(5))), Fraction(倍值), 簿.物號(問物 or '件'))
                return None
    if len(解析們) == 2:
        (型1, m1), (型2, m2) = 解析們
        if 問型 == '問人現':
            問物 = _幹(m_問.group(1), 規)
            問人 = m_問.group(2).lower()
            if 型1 == '誰起' and 型2 == '無主減':
                人, 數1, 物1 = (m1.group(1).lower(), Fraction(m1.group(2)), _幹(m1.group(3), 規))
                數2, 物2 = (Fraction(m2.group(1)), _幹(m2.group(2), 規))
                if 物1 == 物2 == 問物 and (問人 in 規['代詞表'] or 問人 == 人):
                    _清帳(讀者)
                    簿.問 = _寫減(簿, t, _新常數(簿, 數1), _新常數(簿, 數2))
                    return None
            if 型1 == '人初有' and 型2 == '買替':
                人, 數1, 物1 = (m1.group(1).lower(), Fraction(m1.group(2)), _幹(m1.group(3), 規))
                人2, 數2, 物2 = (m2.group(1).lower(), Fraction(m2.group(2)), _幹(m2.group(3), 規))
                if 物1 == 物2 == 問物 and (人2 in 規['代詞表'] or 人2 == 人) and (問人 in 規['代詞表'] or 問人 == 人):
                    _清帳(讀者)
                    簿.問 = _寫減(簿, t, _新常數(簿, 數1), _新常數(簿, 數2))
                    return None
            if 型1 == '人初有' and 型2 == '給誰失':
                人1, 數1, 物1 = (m1.group(1).lower(), Fraction(m1.group(2)), _幹(m1.group(3), 規))
                收, 給數, 失數 = (m2.group(4).lower(), Fraction(m2.group(2)), Fraction(m2.group(5)))
                if 物1 == _幹(m2.group(3), 規) == _幹(m2.group(6), 規) == 問物 and 收 == 人1 and (問人 in 規['代詞表'] or 問人 == 收):
                    _清帳(讀者)
                    後 = _寫加(簿, t, [_新常數(簿, 數1), _新常數(簿, 給數)])
                    簿.問 = _寫減(簿, t, 後, _新常數(簿, 失數))
                    return None
            if 型1 == '人初有' and 型2 == '遇誰給':
                人1, 數1, 物1 = (m1.group(1).lower(), Fraction(m1.group(2)), _幹(m1.group(3), 規))
                給數, 物2 = (Fraction(m2.group(3)), _幹(m2.group(4), 規))
                if 人1 == m2.group(1).lower() and 物1 == 物2 == 問物 and (問人 in 規['代詞表'] or 問人 == 人1):
                    _清帳(讀者)
                    簿.問 = _寫加(簿, t, [_新常數(簿, 數1), _新常數(簿, 給數)])
                    return None
            if 型1 == '人初有' and 型2 == '給誰原':
                收, 給數, 原數 = (m2.group(4).lower(), Fraction(m2.group(2)), Fraction(m2.group(5)))
                if _幹(m2.group(3), 規) == _幹(m2.group(6), 規) == 問物 and (問人 in 規['代詞表'] or 問人 == 收):
                    _清帳(讀者)
                    簿.問 = _寫加(簿, t, [_新常數(簿, 原數), _新常數(簿, 給數)])
                    return None
            if 型1 == '給後同' and 型2 == '人初有':
                送, 給數, 收 = (m1.group(1).lower(), Fraction(m1.group(2)), m1.group(4).lower())
                人2, 數2, 物2 = (m2.group(1).lower(), Fraction(m2.group(2)), _幹(m2.group(3), 規))
                if 收 == 人2 and 物2 == _幹(m1.group(3), 規) == _幹(m1.group(5), 規) == 問物 and (問人 in 規['代詞表'] or 問人 == 送):
                    _清帳(讀者)
                    給格 = _新常數(簿, 給數)
                    同格 = _寫加(簿, t, [_新常數(簿, 數2), 給格])
                    簿.問 = _寫加(簿, t, [同格, 給格])
                    return None
            if 型1 == '人初有' and 型2 == '得後給半':
                人1, 數1, 物1 = (m1.group(1).lower(), Fraction(m1.group(2)), _幹(m1.group(3), 規))
                得數 = Fraction(m2.group(2))
                if 人1 == m2.group(1).lower() and 物1 == _幹(m2.group(3), 規) == _幹(m2.group(4), 規) == 問物 and (問人 in 規['代詞表'] or 問人 == 人1):
                    _清帳(讀者)
                    合 = _寫加(簿, t, [_新常數(簿, 數1), _新常數(簿, 得數)])
                    簿.問 = _寫倍(簿, t, 合, Fraction(1, 2), 簿.物號('ml'))
                    return None
        if 問型 == '問人給' and 型1 == '人初有' and (型2 == '遇誰給'):
            問物, 問送, 問收 = (_幹(m_問.group(1), 規), m_問.group(2).lower(), m_問.group(3).lower())
            if 問送 == m2.group(2).lower() and 問收 == m2.group(1).lower() and (問物 == _幹(m2.group(4), 規)):
                _清帳(讀者)
                簿.問 = _寫加(簿, t, [_新常數(簿, Fraction(m2.group(3))), _新常數(簿, Fraction(0))])
                return None
        if 問型 == '問人前' and 型1 == '人初有' and (型2 == '一給現'):
            問物, 問人 = (_幹(m_問.group(1), 規), m_問.group(2).lower())
            給數, 收, 現人, 現數 = (Fraction(m2.group(2)), m2.group(4).lower(), m2.group(5).lower(), Fraction(m2.group(6)))
            if 收 == 現人 == 問人 and 問物 == _幹(m2.group(3), 規) == _幹(m2.group(7), 規):
                _清帳(讀者)
                簿.問 = _寫減(簿, t, _新常數(簿, 現數), _新常數(簿, 給數))
                return None
    if len(解析們) == 3:
        m1, m2, m3 = (解析們[0][1], 解析們[1][1], 解析們[2][1])
        if 問型 == '問人現':
            問物 = _幹(m_問.group(1), 規)
            問人 = m_問.group(2).lower()
            if 型列 == ['人給人', '將同數', '人初有']:
                送, 給數, 收 = (m1.group(1).lower(), Fraction(m1.group(2)), m1.group(4).lower())
                人3, 數3, 物3 = (m3.group(1).lower(), Fraction(m3.group(2)), _幹(m3.group(3), 規))
                if 收 == 人3 and 物3 == _幹(m1.group(3), 規) == _幹(m2.group(1), 規) == 問物 and (問人 in 規['代詞表'] or 問人 == 送):
                    _清帳(讀者)
                    給格 = _新常數(簿, 給數)
                    同格 = _寫加(簿, t, [_新常數(簿, 數3), 給格])
                    簿.問 = _寫加(簿, t, [同格, 給格])
                    return None
            if 型列 == ['人初有', '人得', '人給半']:
                人1, 數1, 物1 = (m1.group(1).lower(), Fraction(m1.group(2)), _幹(m1.group(3), 規))
                人2, 得數, 物2 = (m2.group(1).lower(), Fraction(m2.group(2)), _幹(m2.group(3), 規))
                物3 = _幹(m3.group(2), 規)
                if (人2 in 規['代詞表'] or 人2 == 人1) and 物1 == 物2 == 物3 == 問物 and (問人 in 規['代詞表'] or 問人 == 人1):
                    _清帳(讀者)
                    合 = _寫加(簿, t, [_新常數(簿, 數1), _新常數(簿, 得數)])
                    簿.問 = _寫倍(簿, t, 合, Fraction(1, 2), 簿.物號('ml'))
                    return None
        if 問型 == '問人前' and 型列 == ['人初有', '人給人', '人初有']:
            問物, 問人 = (_幹(m_問.group(1), 規), m_問.group(2).lower())
            給數, 收 = (Fraction(m2.group(2)), m2.group(4).lower())
            現人, 現數 = (m3.group(1).lower(), Fraction(m3.group(2)))
            if 收 == 現人 == 問人 and 問物 == _幹(m2.group(3), 規) == _幹(m3.group(3), 規):
                _清帳(讀者)
                簿.問 = _寫減(簿, t, _新常數(簿, 現數), _新常數(簿, 給數))
                return None
    return '關時問：組合不符'
