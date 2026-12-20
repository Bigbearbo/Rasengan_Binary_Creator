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
    p = _找檔案('前後時序與折半給餘_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '幣別': '', '停用': set(), '時折句': [], '問殼們': []}
    if p is not None:
        for 行 in p.read_text(encoding='utf-8').splitlines():
            行 = 行.strip()
            if not 行:
                continue
            項 = json.loads(行)
            組 = 項.get('組別')
            if 組 == '嚴格模糊詞':
                規['模糊式'] = re.compile(項['正則'])
            elif 組 == '尾規':
                規['尾規'] = 項.get('規則') or []
            elif 組 == '不規則複數':
                規['不規則'] = {k.lower(): v.lower() for k, v in (項.get('對照') or {}).items()}
            elif 組 == '幣別':
                規['幣別'] = (項.get('詞') or '').lower()
            elif 組 == '停用主詞':
                規['停用'] = {w.lower() for w in 項.get('詞表') or []}
            elif 組 == '時折句':
                規['時折句'].append((項['型'], re.compile(項['正則'])))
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

def _登記數格(讀者: Any, i: int, sc: str) -> None:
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
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '時折'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)

def _配句型(sc: str, 規: Dict[str, Any]) -> Optional[tuple]:
    for 型, 式 in 規['時折句']:
        m = 式.match(sc)
        if not m:
            continue
        if 型 == '人有' and m.group(1).strip().lower() in 規['停用']:
            continue
        return (型, m)
    return None

def 時折句(讀者: Any, i: int, 句: str) -> Optional[str]:
    規 = _載入規則()
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '時折句：原文含模糊量詞'
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '時折句：句數不足'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '時折句：問句不屬本模組'
    sc = (句 or '').strip()
    if not sc or (規['模糊式'] and 規['模糊式'].search(sc)):
        return '時折句：跳過'
    if _配句型(sc, 規) is None:
        return '時折句：不符'
    _登記數格(讀者, i, sc)
    return None

def 時折問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '時折問：原文含模糊量詞'
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '時折問：句數不足'
    問 = (問句 or '').strip()
    問型 = ''
    m_問 = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            問型 = 型
            m_問 = m
            break
    if not 問型 or m_問 is None:
        return '時折問：問句不符'
    身們 = [(s or '').strip() for s in 句們[:-1] if (s or '').strip()]
    if not 身們:
        return '時折問：無題身'
    槽用: Optional[tuple] = None
    人有: Dict[tuple, Fraction] = {}
    人錢: Dict[str, Fraction] = {}
    人花: Dict[str, List[Fraction]] = {}
    人剩錢: Dict[str, Fraction] = {}
    人變: List[tuple] = []
    給餘: Optional[tuple] = None
    未知起: Optional[tuple] = None
    變後現: Optional[tuple] = None
    末人: Optional[str] = None
    首人: Optional[str] = None
    for s in 身們:
        hit = _配句型(s, 規)
        if hit is None:
            return '時折問：含非本模組句型'
        型, m = hit
        if 型 == '槽用去':
            u1, 槽, u2 = (_幹(m.group(2), 規), m.group(3).strip().lower(), _幹(m.group(5), 規))
            if u1 != u2:
                return '時折問：槽單位不符'
            槽用 = (槽, u1, Fraction(m.group(4)), Fraction(m.group(1)))
        elif 型 == '人有':
            人 = m.group(1).strip().lower()
            物 = _幹(m.group(3), 規)
            值 = Fraction(m.group(2))
            人有[人, 物] = 值
            if 規['幣別'] and 物 == 規['幣別']:
                人錢[人] = 值
            if 首人 is None:
                首人 = 人
            末人 = 人
        elif 型 == '人花錢' or 型 == '人買元物':
            人 = m.group(1).strip().lower()
            if 人 in 規['停用']:
                人 = 首人 or 末人 or 人
            else:
                if 首人 is None:
                    首人 = 人
                末人 = 人
            人花.setdefault(人, []).append(Fraction(m.group(2)))
        elif 型 == '人剩錢':
            人 = m.group(1).strip().lower()
            if 人 in 規['停用']:
                人 = 末人 or 首人 or 人
            人剩錢[人] = Fraction(m.group(2))
        elif 型 == '人撿到':
            人 = m.group(1).strip().lower()
            if 人 in 規['停用']:
                人 = 末人 or 首人 or 人
            人變.append((人, _幹(m.group(3), 規), 1, Fraction(m.group(2))))
        elif 型 == '人給人':
            人 = m.group(1).strip().lower()
            if 人 in 規['停用']:
                人 = 末人 or 首人 or 人
            人變.append((人, _幹(m.group(3), 規), -1, Fraction(m.group(2))))
        elif 型 == '給出餘額':
            給者 = m.group(1).strip().lower()
            if 給者 in 規['停用']:
                給者 = 首人 or 末人 or 給者
            受者 = m.group(2).strip().lower()
            給餘 = (給者, 受者)
        elif 型 == '未知起始':
            未知起 = (_幹(m.group(1), 規), m.group(2).strip().lower())
        elif 型 == '來了現有':
            w1, w2 = (_幹(m.group(2), 規), _幹(m.group(4), 規))
            if w1 != w2:
                return '時折問：未知起始物不符'
            變後現 = (w1, 1, Fraction(m.group(1)), Fraction(m.group(3)))
        elif 型 == '走了現有':
            w1, w2 = (_幹(m.group(2), 規), _幹(m.group(4), 規))
            if w1 != w2:
                return '時折問：未知起始物不符'
            變後現 = (w1, -1, Fraction(m.group(1)), Fraction(m.group(3)))
    簿 = 讀者.簿
    t = 1
    if 問型 == '槽剩量':
        if 槽用 is None:
            return '時折問：無槽用去句'
        問單位 = _幹(m_問.group(1), 規)
        問槽 = m_問.group(2).strip().lower()
        if 槽用[0] != 問槽 or 槽用[1] != 問單位:
            return '時折問：槽或單位不符'
        _清帳(讀者)
        簿.問 = _寫減(簿, t, _新常數(簿, 槽用[2]), _新常數(簿, 槽用[3]))
        return None
    if 問型 == '原有多少錢':
        人 = m_問.group(1).strip().lower()
        花列 = 人花.get(人) or []
        if 人 not in 人剩錢 or not 花列:
            return '時折問：原有錢條件不全'
        _清帳(讀者)
        格列 = [_新常數(簿, 人剩錢[人])] + [_新常數(簿, v) for v in 花列]
        簿.問 = _寫加(簿, t, 格列)
        return None
    if 問型 == '原有幾物':
        問物 = _幹(m_問.group(1), 規)
        問場 = m_問.group(2).strip().lower()
        if 未知起 is None or 變後現 is None:
            return '時折問：未知起點條件不全'
        if 未知起[0] != 問物 or 未知起[1] != 問場 or 變後現[0] != 問物:
            return '時折問：未知起點物或場不符'
        _清帳(讀者)
        if 變後現[1] > 0:
            簿.問 = _寫減(簿, t, _新常數(簿, 變後現[3]), _新常數(簿, 變後現[2]))
        else:
            簿.問 = _寫加(簿, t, [_新常數(簿, 變後現[3]), _新常數(簿, 變後現[2])])
        return None
    if 問型 == '人現有錢':
        人 = m_問.group(1).strip().lower()
        if 給餘 is None or 給餘[1] != 人:
            return '時折問：無給出餘額條件'
        給者 = 給餘[0]
        if 給者 not in 人錢 or 人 not in 人錢 or (not 人花.get(給者)):
            return '時折問：給出餘額金額不全'
        _清帳(讀者)
        餘 = _新常數(簿, 人錢[給者])
        for v in 人花[給者]:
            餘 = _寫減(簿, t, 餘, _新常數(簿, v))
        簿.問 = _寫加(簿, t, [_新常數(簿, 人錢[人]), 餘])
        return None
    if 問型 == '人現有物':
        問物 = _幹(m_問.group(1), 規)
        人 = m_問.group(2).strip().lower()
        if (人, 問物) not in 人有:
            return '時折問：找不到人起始物'
        變列 = [(s, v) for p, w, s, v in 人變 if p == 人 and w == 問物]
        if len(變列) < 2:
            return '時折問：人變動不足'
        _清帳(讀者)
        現 = _新常數(簿, 人有[人, 問物])
        for 號, 值 in 變列:
            if 號 > 0:
                現 = _寫加(簿, t, [現, _新常數(簿, 值)])
            else:
                現 = _寫減(簿, t, 現, _新常數(簿, 值))
        簿.問 = 現
        return None
    return '時折問：未命中'
