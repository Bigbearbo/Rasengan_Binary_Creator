# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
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
    p = _找檔案('實購找零與被動進出_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '數詞表': {}, '實送句': [], '問殼們': []}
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
            elif 組 == '數詞表':
                規['數詞表'] = {k.lower(): Fraction(v) for k, v in (項.get('對照') or {}).items()}
            elif 組 == '實送句':
                規['實送句'].append((項['型'], re.compile(項['正則'])))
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
        return 規['數詞表'][sc]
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

def 實送句(讀者: Any, i: int, 句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '實送句：句數不足'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '實送句：問句不屬本模組'
    sc = (句 or '').strip()
    if not sc or (規['模糊式'] and 規['模糊式'].search(sc)):
        return '實送句：跳過'
    if not any((式.match(sc) for _, 式 in 規['實送句'])):
        return '實送句：不符'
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
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '實送'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)
    return None

def 實送問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '實送問：句數不足'
    問 = (問句 or '').strip()
    if 規['模糊式'] and 規['模糊式'].search(問):
        return '實送問：問句含模糊量詞'
    問型 = ''
    m_問 = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            問型 = 型
            m_問 = m
            break
    if not 問型 or m_問 is None:
        return '實送問：問句不符'
    身們 = [(s or '').strip() for s in 句們[:-1] if (s or '').strip()]
    if not 身們 or any((規['模糊式'] and 規['模糊式'].search(s) for s in 身們)):
        return '實送問：題身含模糊量詞'
    簿 = 讀者.簿
    t = 1
    物號 = 簿.物號('ml')
    if 問型 in ('問實購花費', '問實購找零'):
        單價表: Dict[str, Fraction] = {}
        單價序: List[str] = []
        購買項: List[Tuple[str, Fraction]] = []
        付款: Optional[Fraction] = None
        for s in 身們:
            命中 = False
            for 型, 式 in 規['實送句']:
                if 型 not in ('雙價合句', '單價句', '買雙並找句', '買雙句', '買單句', '找零干擾子句', '付款句'):
                    continue
                m = 式.match(s)
                if not m:
                    continue
                命中 = True
                if 型 == '雙價合句':
                    品1, 價1 = (_幹(m.group(1), 規), Fraction(m.group(2)))
                    品2, 價2 = (_幹(m.group(3), 規), Fraction(m.group(4)))
                    單價表[品1] = 價1
                    單價表[品2] = 價2
                    for 品 in (品1, 品2):
                        if 品 not in 單價序:
                            單價序.append(品)
                elif 型 == '單價句':
                    品, 價 = (_幹(m.group(1), 規), Fraction(m.group(2)))
                    單價表[品] = 價
                    if 品 not in 單價序:
                        單價序.append(品)
                elif 型 in ('買雙並找句', '買雙句'):
                    if len(單價序) != 2:
                        return '實送問：買雙時商品非二項'
                    購買項.append((單價序[0], Fraction(1)))
                    購買項.append((單價序[1], Fraction(1)))
                elif 型 == '買單句':
                    數 = _數值(m.group(1), 規)
                    品 = _幹(m.group(2), 規)
                    if 數 is None:
                        return '實送問：數量無效'
                    購買項.append((品, 數))
                elif 型 == '找零干擾子句':
                    pass
                elif 型 == '付款句':
                    付款 = Fraction(m.group(1))
                break
            if not 命中:
                return '實送問：含非實購句型'
        if not 購買項 or any((品 not in 單價表 for 品, _ in 購買項)):
            return '實送問：購買品項無單價'
        if 問型 == '問實購找零' and 付款 is None:
            return '實送問：無付款金額'
        _清帳(讀者)
        項格們: List[str] = []
        for 品, 數 in 購買項:
            項格們.append(_寫乘(簿, t, _新常數(簿, 數), _新常數(簿, 單價表[品]), 物號))
        總費格 = 項格們[0] if len(項格們) == 1 else _寫加(簿, t, 項格們)
        if 問型 == '問實購花費':
            簿.問 = 總費格
        else:
            簿.問 = _寫減(簿, t, _新常數(簿, 付款), 總費格)
        return None
    if 問型 in ('問每箱餘量', '問每箱損量'):
        箱數: Optional[Fraction] = None
        箱名 = ''
        每箱容: Optional[Fraction] = None
        物名 = ''
        每箱損: Optional[Fraction] = None
        for s in 身們:
            命中 = False
            for 型, 式 in 規['實送句']:
                if 型 not in ('箱數句', '每箱容句', '每箱損句'):
                    continue
                m = 式.match(s)
                if not m:
                    continue
                命中 = True
                if 型 == '箱數句':
                    箱數 = Fraction(m.group(1))
                    箱名 = _幹(m.group(2), 規)
                elif 型 == '每箱容句':
                    if 箱名 and _幹(m.group(1), 規) != 箱名:
                        return '實送問：箱名不符'
                    每箱容 = Fraction(m.group(2))
                    物名 = _幹(m.group(3), 規)
                elif 型 == '每箱損句':
                    損數 = _數值(m.group(1), 規)
                    if 損數 is None or (物名 and _幹(m.group(2), 規) != 物名) or (箱名 and _幹(m.group(3), 規) != 箱名):
                        return '實送問：每箱損品名或箱名不符'
                    每箱損 = 損數
                break
            if not 命中:
                return '實送問：含非每箱損句型'
        問物 = _幹(m_問.group(1), 規)
        if 箱數 is None or 每箱容 is None or 每箱損 is None or (問物 != 物名):
            return '實送問：每箱損條件不全'
        _清帳(讀者)
        單箱餘 = _寫減(簿, t, _新常數(簿, 每箱容), _新常數(簿, 每箱損))
        if 問型 == '問每箱餘量':
            簿.問 = _寫乘(簿, t, _新常數(簿, 箱數), 單箱餘, 物號)
        else:
            簿.問 = _寫乘(簿, t, _新常數(簿, 箱數), _新常數(簿, 每箱損), 物號)
        return None
    if 問型 == '問場所餘量':
        初場 = ''
        初量: Optional[Fraction] = None
        初物 = ''
        變動們: List[Tuple[int, Fraction]] = []
        for s in 身們:
            命中 = False
            for 型, 式 in 規['實送句']:
                if 型 not in ('場所初句', '被動雙向合句', '被動進出句'):
                    continue
                m = 式.match(s)
                if not m:
                    continue
                命中 = True
                if 型 == '場所初句':
                    初場 = _幹(m.group(1), 規)
                    初量 = Fraction(m.group(2))
                    初物 = _幹(m.group(3), 規)
                elif 型 == '被動雙向合句':
                    for 組 in ((1, 2, 4), (5, 6, 8)):
                        量 = Fraction(m.group(組[0]))
                        物 = _幹(m.group(組[1]), 規)
                        目場 = _幹(m.group(組[2]), 規)
                        if 初物 and 物 != 初物:
                            return '實送問：被動進出品名不符'
                        變動們.append((1 if 目場 == 初場 else -1, 量))
                elif 型 == '被動進出句':
                    量 = Fraction(m.group(1))
                    物 = _幹(m.group(2), 規)
                    目場 = _幹(m.group(4), 規)
                    if 初物 and 物 != 初物:
                        return '實送問：被動進出品名不符'
                    變動們.append((1 if 目場 == 初場 else -1, 量))
                break
            if not 命中:
                return '實送問：含非被動進出句型'
        問物 = _幹(m_問.group(1), 規)
        問場 = _幹(m_問.group(2) or m_問.group(3), 規)
        if 初量 is None or not 變動們 or 問物 != 初物 or (問場 != 初場):
            return '實送問：場所進出條件不全'
        _清帳(讀者)
        現格 = _新常數(簿, 初量)
        for 向, 量 in 變動們:
            現格 = _寫加(簿, t, [現格, _新常數(簿, 量)]) if 向 > 0 else _寫減(簿, t, 現格, _新常數(簿, 量))
        簿.問 = 現格
        return None
    return '實送問：不支援'
