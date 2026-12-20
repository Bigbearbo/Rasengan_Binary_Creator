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
    p = _找檔案('均分帳單與席位統計_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '水果總稱': '', '水果集': set(), '均席句': [], '問殼們': []}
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
            elif 組 == '水果表':
                規['水果總稱'] = (項.get('總稱') or '').lower()
                規['水果集'] = {w.lower() for w in 項.get('對照') or []}
            elif 組 == '均席句':
                規['均席句'].append((項['型'], re.compile(項['正則'])))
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

def 均席句(讀者: Any, i: int, 句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '均席句：句數不足'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '均席句：問句不屬本模組'
    sc = (句 or '').strip()
    if not sc or (規['模糊式'] and 規['模糊式'].search(sc)):
        return '均席句：跳過'
    if not any((式.match(sc) for _, 式 in 規['均席句'])):
        return '均席句：不符'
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
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '均席'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)
    return None

def _品相容(物們: List[str], 問物: str, 規: Dict[str, Any]) -> bool:
    if not 物們:
        return False
    if all((w == 問物 for w in 物們)):
        return True
    if 規['水果總稱'] and 問物 == 規['水果總稱'] and all((w in 規['水果集'] for w in 物們)):
        return True
    return False

def 均席問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '均席問：句數不足'
    問 = (問句 or '').strip()
    if 規['模糊式'] and 規['模糊式'].search(問):
        return '均席問：問句含模糊量詞'
    問型 = ''
    m_問 = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            問型 = 型
            m_問 = m
            break
    if not 問型 or m_問 is None:
        return '均席問：問句不符'
    身們 = [(s or '').strip() for s in 句們[:-1] if (s or '').strip()]
    if not 身們 or any((規['模糊式'] and 規['模糊式'].search(s) for s in 身們)):
        return '均席問：題身含模糊量詞'
    簿 = 讀者.簿
    t = 1
    物號 = 簿.物號('ml')
    if 問型 == '問場所空席':
        席表: Dict[str, Fraction] = {}
        佔表: Dict[str, Fraction] = {}
        for s in 身們:
            命中 = False
            for 型, 式 in 規['均席句']:
                if 型 not in ('場所席數句', '佔席句'):
                    continue
                m = 式.match(s)
                if not m:
                    continue
                命中 = True
                if 型 == '場所席數句':
                    場 = ' '.join((m.group(1) or m.group(2)).lower().split())
                    席表[場] = Fraction(m.group(3))
                elif 型 == '佔席句':
                    場 = ' '.join((m.group(2) or m.group(3)).lower().split())
                    佔表[場] = Fraction(m.group(1))
                break
            if not 命中:
                return '均席問：含非席位句型'
        問場 = ' '.join((m_問.group(1) or m_問.group(2)).lower().split())
        if 問場 not in 席表 or 問場 not in 佔表:
            return '均席問：場所席位條件不全'
        _清帳(讀者)
        簿.問 = _寫減(簿, t, _新常數(簿, 席表[問場]), _新常數(簿, 佔表[問場]))
        return None
    if 問型 in ('問每人付多少', '問數人付多少'):
        帳額: Optional[Fraction] = None
        分人數: Optional[Fraction] = None
        for s in 身們:
            命中 = False
            for 型, 式 in 規['均席句']:
                if 型 not in ('帳單句', '均分帳單句'):
                    continue
                m = 式.match(s)
                if not m:
                    continue
                命中 = True
                if 型 == '帳單句':
                    帳額 = Fraction(m.group(1))
                elif 型 == '均分帳單句':
                    分人數 = Fraction(m.group(1))
                break
            if not 命中:
                return '均席問：含非帳單均分句'
        if 帳額 is None or 分人數 is None or 分人數 <= 0:
            return '均席問：帳單均分條件不全'
        _清帳(讀者)
        單份 = _寫除(簿, t, _新常數(簿, 帳額), _新常數(簿, 分人數), 物號)
        if 問型 == '問每人付多少':
            簿.問 = 單份
        else:
            取數 = Fraction(m_問.group(1))
            簿.問 = _寫乘(簿, t, 單份, _新常數(簿, 取數), 物號)
        return None
    量們: List[Tuple[Fraction, str]] = []
    持有人數 = 0
    除數: Optional[Fraction] = None
    容器名 = ''
    折半 = False
    含自己 = False
    for s in 身們:
        命中 = False
        for 型, 式 in 規['均席句']:
            if 型 not in ('存雙色句', '存單物句', '雙人有合句', '單人有句', '均裝箱句', '均分物句', '共分半句', '共分自含句'):
                continue
            m = 式.match(s)
            if not m:
                continue
            命中 = True
            if 型 == '存雙色句':
                量們.append((Fraction(m.group(1)), _幹(m.group(2), 規)))
                量們.append((Fraction(m.group(3)), _幹(m.group(4), 規)))
            elif 型 == '存單物句':
                量們.append((Fraction(m.group(1)), _幹(m.group(2), 規)))
            elif 型 == '雙人有合句':
                量們.append((Fraction(m.group(2)), _幹(m.group(3), 規)))
                量們.append((Fraction(m.group(5)), _幹(m.group(6), 規)))
                持有人數 += 2
            elif 型 == '單人有句':
                量們.append((Fraction(m.group(2)), _幹(m.group(3), 規)))
                持有人數 += 1
            elif 型 == '均裝箱句':
                除數 = Fraction(m.group(1))
                容器名 = _幹(m.group(2), 規)
            elif 型 == '均分物句':
                除數 = Fraction(m.group(1))
            elif 型 == '共分半句':
                除數 = Fraction(m.group(2))
                折半 = True
            elif 型 == '共分自含句':
                除數 = Fraction(m.group(2))
                含自己 = True
            break
        if not 命中:
            return '均席問：含非等分句型'
    問物 = _幹(m_問.group(1), 規)
    if not 量們 or 除數 is None or 除數 <= 0:
        return '均席問：等分條件不全'
    if not _品相容([w for _, w in 量們], 問物, 規):
        return '均席問：等分品名不符'
    if 問型 == '問每箱幾件' and 容器名 != _幹(m_問.group(2), 規):
        return '均席問：容器名不符'
    if 含自己 and 持有人數 <= 0:
        return '均席問：無持有人數'
    _清帳(讀者)
    項格們 = [_新常數(簿, v) for v, _ in 量們]
    總格 = 項格們[0] if len(項格們) == 1 else _寫加(簿, t, 項格們)
    if 折半:
        總格 = _寫除(簿, t, 總格, _新常數(簿, Fraction(2)), 物號)
    總份 = _寫加(簿, t, [_新常數(簿, Fraction(持有人數)), _新常數(簿, 除數)]) if 含自己 else _新常數(簿, 除數)
    商格 = _寫除(簿, t, 總格, 總份, 物號)
    實主 = 簿.人號('每份')
    實物 = 簿.物號(問物)
    簿.事實.append(('量', f'Q.{len(簿.事實) + 1}', t, 實主, 實物, 商格))
    簿.問 = 商格
    return None
