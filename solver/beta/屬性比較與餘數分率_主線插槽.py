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
    p = _找檔案('屬性比較與餘數分率_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '比較極性': {}, '分率詞表': {}, '屬比句': [], '問殼們': []}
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
            elif 組 == '比較極性':
                規['比較極性'] = {k.lower(): int(v) for k, v in (項.get('對照') or {}).items()}
            elif 組 == '分率詞表':
                規['分率詞表'] = {k.lower(): (Fraction(v[0]), Fraction(v[1])) for k, v in (項.get('對照') or {}).items()}
            elif 組 == '屬比句':
                規['屬比句'].append((項['型'], re.compile(項['正則'])))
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

def _解分率(s: str, 規: Dict[str, Any]) -> Optional[Tuple[Fraction, Fraction]]:
    sc = ' '.join((s or '').strip().lower().split())
    if sc in 規['分率詞表']:
        return 規['分率詞表'][sc]
    if '/' in sc:
        段 = sc.split('/', 1)
        try:
            子, 母 = (Fraction(段[0].strip()), Fraction(段[1].strip()))
            if 母 > 0 and 子 > 0:
                return (子, 母)
        except Exception:
            return None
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

def 屬比句(讀者: Any, i: int, 句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '屬比句：句數不足'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '屬比句：問句不屬本模組'
    sc = (句 or '').strip()
    if not sc or (規['模糊式'] and 規['模糊式'].search(sc)):
        return '屬比句：跳過'
    if not any((式.match(sc) for _, 式 in 規['屬比句'])):
        return '屬比句：不符'
    簿 = 讀者.簿
    try:
        import 每句出事實 as _M
        _項們 = [(x[0], x[2], x[3]) for x in _M._數們(句)]
    except Exception:
        _項們 = [(nm.start(1), Fraction(nm.group(1)), nm.group(1)) for nm in re.finditer('\\b(\\d+(?:\\.\\d+)?)\\b', sc)]
    for 位, 值, 文 in _項們:
        if any((si == i and abs(sp - 位) <= 1 for si, sp in 簿.數格)):
            continue
        名 = 簿.新量名('q')
        簿.量名[名] = 值
        while (i, 位) in 簿.數格:
            位 += 1
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': '屬比'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)
    return None

def 屬比問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '屬比問：句數不足'
    問 = (問句 or '').strip()
    if 規['模糊式'] and 規['模糊式'].search(問):
        return '屬比問：問句含模糊量詞'
    問型 = ''
    m_問 = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            問型 = 型
            m_問 = m
            break
    if not 問型 or m_問 is None:
        return '屬比問：問句不符'
    身們 = [(s or '').strip() for s in 句們[:-1] if (s or '').strip()]
    if not 身們 or any((規['模糊式'] and 規['模糊式'].search(s) for s in 身們)):
        return '屬比問：題身含模糊量詞'
    簿 = 讀者.簿
    t = 1
    物號 = 簿.物號('ml')
    if 問型 in ('問兩屬和', '問單屬值', '問兩屬差'):
        屬值表: Dict[Tuple[str, str], Tuple[Fraction, str]] = {}
        屬差們: List[Tuple[Tuple[str, str], Tuple[str, str], Fraction, str, int]] = []
        for s in 身們:
            命中 = False
            for 型, 式 in 規['屬比句']:
                if 型 not in ('屬值句', '屬差句'):
                    continue
                m = 式.match(s)
                if not m:
                    continue
                命中 = True
                if 型 == '屬值句':
                    鍵 = (m.group(1).lower(), _幹(m.group(2), 規))
                    屬值表[鍵] = (Fraction(m.group(3)), _幹(m.group(4), 規))
                elif 型 == '屬差句':
                    左 = (m.group(1).lower(), _幹(m.group(2), 規))
                    差 = Fraction(m.group(3))
                    單 = _幹(m.group(4), 規)
                    極 = 規['比較極性'].get(m.group(5).lower(), 0)
                    右 = (m.group(6).lower(), _幹(m.group(7), 規))
                    屬差們.append((左, 右, 差, 單, 極))
                break
            if not 命中:
                return '屬比問：含非屬性比較句'
        if not 屬值表 or not 屬差們:
            return '屬比問：屬性條件不足'
        _清帳(讀者)
        格表: Dict[Tuple[str, str], str] = {}
        單表: Dict[Tuple[str, str], str] = {}
        for 鍵, (值, 單) in 屬值表.items():
            格表[鍵] = _新常數(簿, 值)
            單表[鍵] = 單
        for 左, 右, 差, 單, 極 in 屬差們:
            if 極 == 0 or 右 not in 格表 or 單表[右] != 單:
                return '屬比問：屬性單位或基準不符'
            差格 = _新常數(簿, 差)
            格表[左] = _寫加(簿, t, [格表[右], 差格]) if 極 > 0 else _寫減(簿, t, 格表[右], 差格)
            單表[左] = 單
        if 問型 == '問兩屬和':
            問名 = _幹(m_問.group(1) or m_問.group(2), 規)
            同類格 = [格 for (修, 名), 格 in 格表.items() if 名 == 問名]
            if len(同類格) != 2:
                return '屬比問：非雙物件之和'
            簿.問 = _寫加(簿, t, 同類格)
            return None
        if 問型 == '問單屬值':
            修 = (m_問.group(1) or m_問.group(3)).lower()
            名 = _幹(m_問.group(2) or m_問.group(4), 規)
            if (修, 名) not in 格表:
                return '屬比問：查無目標物件'
            簿.問 = 格表[修, 名]
            return None
        if 問型 == '問兩屬差':
            極 = 規['比較極性'].get(m_問.group(1).lower(), 0)
            甲 = (m_問.group(2).lower(), _幹(m_問.group(3), 規))
            乙 = (m_問.group(4).lower(), _幹(m_問.group(5), 規))
            if 極 == 0 or 甲 not in 格表 or 乙 not in 格表 or (單表[甲] != 單表[乙]):
                return '屬比問：差量目標不符'
            簿.問 = _寫減(簿, t, 格表[甲], 格表[乙]) if 極 > 0 else _寫減(簿, t, 格表[乙], 格表[甲])
            return None
    if 問型 in ('問餘分給人', '問餘分狀態'):
        初量: Optional[Fraction] = None
        初物 = ''
        先減: Optional[Fraction] = None
        分率: Optional[Tuple[Fraction, Fraction]] = None
        受人 = ''
        狀態 = ''
        for s in 身們:
            命中 = False
            for 型, 式 in 規['屬比句']:
                if 型 not in ('持有初句', '先減後餘分合句', '先減子句', '餘分率子句'):
                    continue
                m = 式.match(s)
                if not m:
                    continue
                命中 = True
                if 型 == '持有初句':
                    初量 = Fraction(m.group(3))
                    初物 = _幹(m.group(4), 規)
                elif 型 == '先減後餘分合句':
                    減文 = m.group(1) or m.group(3)
                    減物 = m.group(2) or m.group(4) or ''
                    if 減物 and 初物 and (_幹(減物, 規) != 初物):
                        return '屬比問：先減品名不符'
                    先減 = Fraction(減文)
                    分率 = _解分率(m.group(5), 規)
                    受人 = (m.group(6) or '').lower()
                    狀態 = (m.group(7) or '').lower()
                elif 型 == '先減子句':
                    減文 = m.group(1) or m.group(3)
                    減物 = m.group(2) or m.group(4) or ''
                    if 減物 and 初物 and (_幹(減物, 規) != 初物):
                        return '屬比問：先減品名不符'
                    先減 = Fraction(減文)
                elif 型 == '餘分率子句':
                    分率 = _解分率(m.group(1), 規)
                    受人 = (m.group(2) or '').lower()
                    狀態 = (m.group(3) or '').lower()
                break
            if not 命中:
                return '屬比問：含非餘數分率句'
        if 初量 is None or 先減 is None or 分率 is None:
            return '屬比問：餘數分率條件不全'
        問物 = _幹(m_問.group(1), 規)
        if 問物 != 初物:
            return '屬比問：餘數分率品名不符'
        if 問型 == '問餘分給人':
            問人 = (m_問.group(2) or m_問.group(3) or m_問.group(4) or '').lower()
            if not 受人 or 問人 != 受人:
                return '屬比問：受讓人不符'
        else:
            問態 = m_問.group(2).lower()
            if not 狀態 or 問態 != 狀態:
                return '屬比問：狀態不符'
        _清帳(讀者)
        餘格 = _寫減(簿, t, _新常數(簿, 初量), _新常數(簿, 先減))
        子, 母 = 分率
        積格 = _寫乘(簿, t, 餘格, _新常數(簿, 子), 物號)
        簿.問 = _寫除(簿, t, 積格, _新常數(簿, 母), 物號)
        return None
    if 問型 == '問除餘全量':
        初量 = None
        初物 = ''
        留量: Optional[Fraction] = None
        for s in 身們:
            命中 = False
            for 型, 式 in 規['屬比句']:
                if 型 not in ('持有初句', '除餘全句'):
                    continue
                m = 式.match(s)
                if not m:
                    continue
                命中 = True
                if 型 == '持有初句':
                    初量 = Fraction(m.group(3))
                    初物 = _幹(m.group(4), 規)
                elif 型 == '除餘全句':
                    留物 = m.group(3) or m.group(4) or ''
                    if 留物 and 初物 and (_幹(留物, 規) != 初物):
                        return '屬比問：除餘品名不符'
                    留量 = Fraction(m.group(2))
                break
            if not 命中:
                return '屬比問：含非除餘全量句'
        if 初量 is None or 留量 is None or _幹(m_問.group(1), 規) != 初物:
            return '屬比問：除餘全量條件不全'
        _清帳(讀者)
        簿.問 = _寫減(簿, t, _新常數(簿, 初量), _新常數(簿, 留量))
        return None
    return '屬比問：不支援'
