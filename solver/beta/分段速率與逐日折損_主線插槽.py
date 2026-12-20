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
    p = _找檔案('分段速率與逐日折損_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '百分式': None, '尾規': [], '不規則': {}, '童總稱': '', '童集': set(), '段折句': [], '問殼們': []}
    if p is not None:
        for 行 in p.read_text(encoding='utf-8').splitlines():
            行 = 行.strip()
            if not 行:
                continue
            項 = json.loads(行)
            組 = 項.get('組別')
            if 組 == '模糊量詞':
                規['模糊式'] = re.compile(項['正則'])
            elif 組 == '百分式':
                規['百分式'] = re.compile(項['正則'])
            elif 組 == '尾規':
                規['尾規'] = 項.get('規則') or []
            elif 組 == '不規則複數':
                規['不規則'] = {k.lower(): v.lower() for k, v in (項.get('對照') or {}).items()}
            elif 組 == '童集':
                規['童總稱'] = (項.get('總稱') or '').lower()
                規['童集'] = {w.lower() for w in 項.get('對照') or []}
            elif 組 == '段折句':
                規['段折句'].append((項['型'], re.compile(項['正則'])))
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

def _解比率(s: str, 規: Dict[str, Any]) -> Optional[Tuple[Fraction, Fraction]]:
    sc = (s or '').strip().lower()
    if '/' in sc:
        段 = sc.split('/', 1)
        try:
            子, 母 = (Fraction(段[0].strip()), Fraction(段[1].strip()))
            if 母 > 0 and 0 < 子 <= 母:
                return (子, 母)
        except Exception:
            return None
    if 規['百分式']:
        m = 規['百分式'].match(sc)
        if m:
            子 = Fraction(m.group(1))
            if 0 < 子 <= 100:
                return (子, Fraction(100))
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

def _寫除(簿: Any, t: int, 總格: str, 除格: str, 物號: str) -> str:
    商格 = _新未知(簿)
    編 = f'D.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 總格, 商格, 物號, '倍', 除格))
    return 商格

def 段折句(讀者: Any, i: int, 句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '段折句：句數不足'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '段折句：問句不屬本模組'
    sc = (句 or '').strip()
    if not sc or (規['模糊式'] and 規['模糊式'].search(sc)):
        return '段折句：跳過'
    if not any((式.match(sc) for _, 式 in 規['段折句'])):
        return '段折句：不符'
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
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '段折'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)
    return None

def 段折問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '段折問：句數不足'
    問 = (問句 or '').strip()
    if 規['模糊式'] and 規['模糊式'].search(問):
        return '段折問：問句含模糊量詞'
    問型 = ''
    m_問 = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            問型 = 型
            m_問 = m
            break
    if not 問型 or m_問 is None:
        return '段折問：問句不符'
    身們 = [(s or '').strip() for s in 句們[:-1] if (s or '').strip()]
    if not 身們 or any((規['模糊式'] and 規['模糊式'].search(s) for s in 身們)):
        return '段折問：題身含模糊量詞'
    簿 = 讀者.簿
    t = 1
    物號 = 簿.物號('ml')
    if 問型 == '問雙人讀總':
        人速: Dict[str, Tuple[Fraction, str, str]] = {}
        共時: Optional[Tuple[Fraction, str]] = None
        加時: List[Tuple[str, Fraction, str]] = []
        for s in 身們:
            命中 = False
            for 型, 式 in 規['段折句']:
                if 型 not in ('人速句', '各時句', '共並加時句', '另加時子句'):
                    continue
                m = 式.match(s)
                if not m:
                    continue
                命中 = True
                if 型 == '人速句':
                    人速[m.group(1).lower()] = (Fraction(m.group(2)), _幹(m.group(3), 規), _幹(m.group(4), 規))
                elif 型 == '各時句':
                    共時 = (Fraction(m.group(1)), _幹(m.group(2), 規))
                elif 型 == '共並加時句':
                    共時 = (Fraction(m.group(1)), _幹(m.group(2), 規))
                    加時.append((m.group(3).lower(), Fraction(m.group(4)), _幹(m.group(5), 規)))
                elif 型 == '另加時子句':
                    加時.append((m.group(1).lower(), Fraction(m.group(2)), _幹(m.group(3), 規)))
                break
            if not 命中:
                return '段折問：含非雙人速率句'
        問物 = _幹(m_問.group(1), 規)
        if len(人速) != 2 or 共時 is None:
            return '段折問：雙人速率條件不全'
        _清帳(讀者)
        項格們: List[str] = []
        for 人, (速, 物, 單) in 人速.items():
            if 物 != 問物 or 單 != 共時[1]:
                return '段折問：品名或時間單位不符'
            時格 = _新常數(簿, 共時[0])
            for 加人, 加數, 加單 in 加時:
                if 加人 == 人:
                    if 加單 != 單:
                        return '段折問：加時單位不符'
                    時格 = _寫加(簿, t, [時格, _新常數(簿, 加數)])
            項格們.append(_寫乘(簿, t, _新常數(簿, 速), 時格, 物號))
        簿.問 = _寫加(簿, t, 項格們)
        return None
    if 問型 == '問雙段總程':
        段們: List[Tuple[Fraction, Fraction, str]] = []
        for s in 身們:
            命中 = False
            for 型, 式 in 規['段折句']:
                if 型 != '雙段行句':
                    continue
                m = 式.match(s)
                if m:
                    命中 = True
                    if _幹(m.group(3), 規) != _幹(m.group(5), 規) or _幹(m.group(8), 規) != _幹(m.group(10), 規):
                        return '段折問：分段時間單位不符'
                    段們.append((Fraction(m.group(1)), Fraction(m.group(4)), _幹(m.group(2), 規)))
                    段們.append((Fraction(m.group(6)), Fraction(m.group(9)), _幹(m.group(7), 規)))
                    break
            if not 命中:
                return '段折問：含非雙段行句'
        問物 = _幹(m_問.group(1), 規)
        if not 段們 or any((w != 問物 for _, _, w in 段們)):
            return '段折問：雙段品名不符'
        _清帳(讀者)
        簿.問 = _寫加(簿, t, [_寫乘(簿, t, _新常數(簿, v), _新常數(簿, h), 物號) for v, h, _ in 段們])
        return None
    if 問型 == '問原速率':
        for s in 身們:
            for 型, 式 in 規['段折句']:
                if 型 != '單段速句':
                    continue
                m = 式.match(s)
                if m:
                    if _幹(m.group(2), 規) != _幹(m_問.group(1), 規) or _幹(m.group(3), 規) != _幹(m_問.group(2), 規):
                        return '段折問：原速率單位不符'
                    _清帳(讀者)
                    簿.問 = _新常數(簿, Fraction(m.group(1)))
                    return None
        return '段折問：查無單段速句'
    if 問型 == '問逐日餘量':
        初量: Optional[Fraction] = None
        初物 = ''
        折率們: List[Tuple[Fraction, Fraction]] = []
        for s in 身們:
            命中 = False
            for 型, 式 in 規['段折句']:
                if 型 not in ('逐日初句', '逐日雙折合句', '逐日折句'):
                    continue
                m = 式.match(s)
                if not m:
                    continue
                命中 = True
                if 型 == '逐日初句':
                    初量 = Fraction(m.group(1) or m.group(3))
                    初物 = _幹(m.group(2) or m.group(4), 規)
                elif 型 == '逐日雙折合句':
                    r1, r2 = (_解比率(m.group(1), 規), _解比率(m.group(2), 規))
                    if r1 is None or r2 is None:
                        return '段折問：折率無效'
                    折率們.extend([r1, r2])
                elif 型 == '逐日折句':
                    r1 = _解比率(m.group(1), 規)
                    if r1 is None:
                        return '段折問：折率無效'
                    折率們.append(r1)
                break
            if not 命中:
                return '段折問：含非逐日折損句'
        if 初量 is None or not 折率們 or _幹(m_問.group(1), 規) != 初物:
            return '段折問：逐日折損條件不全'
        _清帳(讀者)
        現格 = _新常數(簿, 初量)
        for 子, 母 in 折率們:
            損格 = _寫除(簿, t, _寫乘(簿, t, 現格, _新常數(簿, 子), 物號), _新常數(簿, 母), 物號)
            現格 = _寫減(簿, t, 現格, 損格)
        簿.問 = 現格
        return None
    if 問型 == '問倍數比':
        物表: Dict[str, Fraction] = {}
        人 = ''
        for s in 身們:
            命中 = False
            for 型, 式 in 規['段折句']:
                if 型 not in ('人有雙物句', '人有單物句', '存單類句'):
                    continue
                m = 式.match(s)
                if not m:
                    continue
                命中 = True
                if 型 == '人有雙物句':
                    人 = m.group(1).lower()
                    物表[_幹(m.group(3), 規)] = Fraction(m.group(2))
                    物表[_幹(m.group(5), 規)] = Fraction(m.group(4))
                elif 型 == '人有單物句':
                    if 人 and m.group(1).lower() != 人:
                        return '段折問：倍比人名不符'
                    人 = m.group(1).lower()
                    物表[_幹(m.group(3), 規)] = Fraction(m.group(2))
                elif 型 == '存單類句':
                    物表[_幹(m.group(2), 規)] = Fraction(m.group(1))
                break
            if not 命中:
                return '段折問：含非倍比句型'
        甲, 乙, 問人 = (_幹(m_問.group(1), 規), _幹(m_問.group(2), 規), m_問.group(3).lower())
        if 問人 != 人 or 甲 not in 物表 or 乙 not in 物表 or (物表[乙] <= 0):
            return '段折問：倍比條件不符'
        _清帳(讀者)
        簿.問 = _寫除(簿, t, _新常數(簿, 物表[甲]), _新常數(簿, 物表[乙]), 物號)
        return None
    if 問型 == '問雙類總數':
        類項: List[Tuple[Fraction, str]] = []
        for s in 身們:
            命中 = False
            for 型, 式 in 規['段折句']:
                if 型 not in ('存雙類句', '存單類句'):
                    continue
                m = 式.match(s)
                if not m:
                    continue
                命中 = True
                if 型 == '存雙類句':
                    類項.append((Fraction(m.group(1)), _幹(m.group(2), 規)))
                    類項.append((Fraction(m.group(3)), _幹(m.group(4), 規)))
                elif 型 == '存單類句':
                    類項.append((Fraction(m.group(1)), _幹(m.group(2), 規)))
                break
            if not 命中:
                return '段折問：含非存類句型'
        問類 = _幹(m_問.group(1), 規)
        if len(類項) != 2 or not (規['童總稱'] and 問類 == 規['童總稱'] and all((w in 規['童集'] for _, w in 類項))):
            return '段折問：非同類集合'
        _清帳(讀者)
        簿.問 = _寫加(簿, t, [_新常數(簿, v) for v, _ in 類項])
        return None
    if 問型 in ('問全買花費', '問全買找零'):
        單價們: List[Fraction] = []
        全買 = False
        另買: List[Fraction] = []
        付款: Optional[Fraction] = None
        for s in 身們:
            命中 = False
            for 型, 式 in 規['段折句']:
                if 型 not in ('全買單價句', '全買動作句', '另買定價句', '付款句'):
                    continue
                m = 式.match(s)
                if not m:
                    continue
                命中 = True
                if 型 == '全買單價句':
                    單價們.append(Fraction(m.group(2)))
                elif 型 == '全買動作句':
                    全買 = True
                elif 型 == '另買定價句':
                    另買.append(Fraction(m.group(2)))
                elif 型 == '付款句':
                    付款 = Fraction(m.group(1))
                break
            if not 命中:
                return '段折問：含非全買句型'
        if not 全買 or len(單價們) < 2:
            return '段折問：全買條件不全'
        if 問型 == '問全買找零' and 付款 is None:
            return '段折問：全買找零無付款額'
        _清帳(讀者)
        總費 = _寫加(簿, t, [_新常數(簿, v) for v in 單價們 + 另買])
        簿.問 = 總費 if 問型 == '問全買花費' else _寫減(簿, t, _新常數(簿, 付款), 總費)
        return None
    return '段折問：不支援'
