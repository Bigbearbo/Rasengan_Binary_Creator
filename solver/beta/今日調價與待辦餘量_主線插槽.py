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
    p = _找檔案('今日調價與待辦餘量_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '句型們': [], '問殼們': []}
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
            elif 組 == '句型':
                規['句型們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '問殼':
                規['問殼們'].append((項['型'], re.compile(項['正則'])))
    _快取規則 = 規
    return 規

def _幹(w: str, 規: Dict[str, Any]) -> str:
    w = (w or '').strip().lower()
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

def _寫乘(簿: Any, t: int, 甲格: str, 乙格: str, 物號: str) -> str:
    積格 = _新未知(簿)
    編 = f'M.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 積格, 甲格, 物號, '倍', 乙格))
    return 積格

def _寫除(簿: Any, t: int, 被除格: str, 除數格: str, 物號: str) -> str:
    商格 = _新未知(簿)
    編 = f'D.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 被除格, 商格, 物號, '倍', 除數格))
    return 商格

def _寫差(簿: Any, t: int, 大格: str, 小格: str, 物號: str) -> str:
    差格 = _新未知(簿)
    編 = f'S.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 大格, 小格, 物號, '差', 差格))
    return 差格

def _寫和(簿: Any, t: int, 格列: List[str]) -> str:
    if len(格列) == 1:
        return 格列[0]
    和格 = _新未知(簿)
    編 = f'A.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, t, 和格, 格列))
    return 和格

def 調價待辦句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if not 句們:
        return '調價待辦句：無問句'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '調價待辦句：問句不屬本模組'
    s_clean = (s or '').strip()
    if 規['模糊式'] and 規['模糊式'].search(s_clean):
        return '調價待辦句：含模糊量詞'
    for 型, 式 in 規['句型們']:
        if 式.match(s_clean):
            簿 = 讀者.簿
            for nm in re.finditer('\\b(\\d+(?:\\.\\d+)?)\\b', s_clean):
                位 = nm.start(1)
                if any((si == i and abs(sp - 位) <= 1 for si, sp in 簿.數格)):
                    continue
                名 = 簿.新量名('q')
                值 = Fraction(nm.group(1))
                簿.量名[名] = 值
                while (i, 位) in 簿.數格:
                    位 += 1
                簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': 型}
            return None
    return '調價待辦句：未對上句型'

def 調價待辦問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    問 = (問句 or '').strip()
    if not 問:
        return '調價待辦問：空問句'
    命中型 = None
    m_hit = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            命中型 = 型
            m_hit = m
            break
    if not 命中型 or m_hit is None:
        return '調價待辦問：非支援問殼'
    句們 = getattr(讀者, '句們', []) or []
    簿 = 讀者.簿
    t = getattr(讀者, 't', 0)
    物號 = 簿.物號('量')
    簿.物註[物號] = '可分'
    if 命中型 in ('問多件價', '問單件價'):
        品名: Optional[str] = None
        現價格: Optional[str] = None
        for s in 句們[:-1]:
            s_clean = (s or '').strip()
            if not s_clean:
                continue
            if 規['模糊式'] and 規['模糊式'].search(s_clean):
                return '調價待辦問：含模糊量詞'
            命中 = False
            for 型, 式 in 規['句型們']:
                if 型 not in ('單價', '降價額', '漲價額', '降價率', '漲價率'):
                    continue
                m = 式.match(s_clean)
                if not m:
                    continue
                命中 = True
                if 型 == '單價':
                    品名 = _幹(m.group(1), 規)
                    現價格 = _新常數(簿, Fraction(m.group(2)))
                elif 型 == '降價額' and 現價格:
                    減格 = _新常數(簿, Fraction(m.group(1)))
                    現價格 = _寫差(簿, t, 現價格, 減格, 物號)
                elif 型 == '漲價額' and 現價格:
                    加文 = m.group(1) or m.group(2)
                    加格 = _新常數(簿, Fraction(加文))
                    現價格 = _寫和(簿, t, [現價格, 加格])
                elif 型 == '降價率' and 現價格:
                    率文 = m.group(1) or m.group(2)
                    百格 = _新常數(簿, Fraction(100))
                    率格 = _新常數(簿, Fraction(率文))
                    折額 = _寫除(簿, t, _寫乘(簿, t, 現價格, 率格, 物號), 百格, 物號)
                    現價格 = _寫差(簿, t, 現價格, 折額, 物號)
                elif 型 == '漲價率' and 現價格:
                    百格 = _新常數(簿, Fraction(100))
                    率格 = _新常數(簿, Fraction(m.group(1)))
                    漲額 = _寫除(簿, t, _寫乘(簿, t, 現價格, 率格, 物號), 百格, 物號)
                    現價格 = _寫和(簿, t, [現價格, 漲額])
                break
            if not 命中:
                return '調價待辦問：調價題含非支援句型'
        if not 品名 or not 現價格:
            return '調價待辦問：缺少原單價'
        if 命中型 == '問多件價':
            件格 = _新常數(簿, Fraction(m_hit.group(2)))
            問品 = _幹(m_hit.group(3), 規)
            if 問品 != 品名:
                return '調價待辦問：問品與定價品不符'
            簿.問 = _寫乘(簿, t, 現價格, 件格, 物號)
        else:
            問品 = _幹(m_hit.group(2), 規)
            if 問品 != 品名:
                return '調價待辦問：單件問品與定價品不符'
            簿.問 = 現價格
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        return None
    if 命中型 == '問待辦餘':
        問物 = _幹(m_hit.group(1), 規)
        總物: Optional[str] = None
        總格: Optional[str] = None
        已完成列: List[str] = []
        for s in 句們[:-1]:
            s_clean = (s or '').strip()
            if not s_clean:
                continue
            if 規['模糊式'] and 規['模糊式'].search(s_clean):
                return '調價待辦問：含模糊量詞'
            命中 = False
            for 型, 式 in 規['句型們']:
                if 型 not in ('待辦總', '完成雙', '完成單'):
                    continue
                m = 式.match(s_clean)
                if not m:
                    continue
                命中 = True
                if 型 == '待辦總':
                    總格 = _新常數(簿, Fraction(m.group(2)))
                    總物 = _幹(m.group(3), 規)
                elif 型 == '完成雙':
                    if _幹(m.group(2), 規) != 總物 or _幹(m.group(4), 規) != 總物:
                        return '調價待辦問：完成物名與待辦物不符'
                    已完成列.append(_新常數(簿, Fraction(m.group(1))))
                    已完成列.append(_新常數(簿, Fraction(m.group(3))))
                elif 型 == '完成單':
                    if _幹(m.group(2), 規) != 總物:
                        return '調價待辦問：完成物名與待辦物不符'
                    已完成列.append(_新常數(簿, Fraction(m.group(1))))
                break
            if not 命中:
                return '調價待辦問：待辦題含非支援句型'
        if not 總格 or not 總物 or (not 已完成列) or (問物 != 總物):
            return '調價待辦問：待辦餘量條件不足或物名不符'
        完成和 = _寫和(簿, t, 已完成列)
        簿.問 = _寫差(簿, t, 總格, 完成和, 物號)
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        return None
    return '調價待辦問：未處理問型'
