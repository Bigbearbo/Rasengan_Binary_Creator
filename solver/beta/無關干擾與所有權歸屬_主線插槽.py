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
    p = _找檔案('無關干擾與所有權歸屬_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '停用': set(), '無關動': set(), '干歸句': [], '問殼們': []}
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
            elif 組 == '停用主詞':
                規['停用'] = {w.lower() for w in 項.get('詞表') or []}
            elif 組 == '無關動詞':
                規['無關動'] = {w.lower() for w in 項.get('詞表') or []}
            elif 組 == '干歸句':
                規['干歸句'].append((項['型'], re.compile(項['正則'])))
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
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '干歸'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)

def _配句型(sc: str, 規: Dict[str, Any]) -> Optional[tuple]:
    for 型, 式 in 規['干歸句']:
        m = 式.match(sc)
        if not m:
            continue
        if 型 == '人有' and m.group(1).strip().lower() in 規['停用']:
            continue
        if 型 == '非轉移看管' and m.group(2).strip().lower() not in 規['無關動']:
            continue
        return (型, m)
    return None

def 干歸句(讀者: Any, i: int, 句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '干歸句：句數不足'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '干歸句：問句不屬本模組'
    sc = (句 or '').strip()
    if not sc or (規['模糊式'] and 規['模糊式'].search(sc)):
        return '干歸句：跳過'
    if _配句型(sc, 規) is None:
        return '干歸句：不符'
    _登記數格(讀者, i, sc)
    return None

def 干歸問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '干歸問：句數不足'
    問 = (問句 or '').strip()
    if 規['模糊式'] and 規['模糊式'].search(問):
        return '干歸問：問句含模糊量詞'
    問型 = ''
    m_問 = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            問型 = 型
            m_問 = m
            break
    if not 問型 or m_問 is None:
        return '干歸問：問句不符'
    身們 = [(s or '').strip() for s in 句們[:-1] if (s or '').strip()]
    if not 身們 or any((規['模糊式'] and 規['模糊式'].search(s) for s in 身們)):
        return '干歸問：題身含模糊量詞'
    場所: Dict[tuple, Fraction] = {}
    人有: List[tuple] = []
    色有: List[tuple] = []
    單色: List[tuple] = []
    色減: List[tuple] = []
    同吃: List[tuple] = []
    各吃: List[tuple] = []
    借出: List[tuple] = []
    場外干擾 = False
    非轉移 = False
    無關開頭 = False
    末人: Optional[str] = None
    for s in 身們:
        hit = _配句型(s, 規)
        if hit is None:
            return '干歸問：含非本模組句型'
        型, m = hit
        if 型 == '場所有':
            場 = ' '.join(m.group(1).strip().lower().split())
            物 = _幹(m.group(3), 規)
            場所[場, 物] = Fraction(m.group(2))
        elif 型 == '人有':
            人 = m.group(1).strip().lower()
            物 = _幹(m.group(3), 規)
            人有.append((人, 物, Fraction(m.group(2))))
            末人 = 人
        elif 型 == '人有色加模糊':
            人 = m.group(1).strip().lower()
            色1, 物1 = (m.group(3).strip().lower(), _幹(m.group(4), 規))
            色有.append((人, 色1, 物1, Fraction(m.group(2))))
            末人 = 人
        elif 型 == '單色有':
            單色.append((_幹(m.group(3), 規), Fraction(m.group(1))))
        elif 型 == '人吃色':
            人 = m.group(1).strip().lower()
            if 人 in 規['停用']:
                人 = 末人 or 人
            色, 物 = (m.group(3).strip().lower(), _幹(m.group(4), 規))
            色減.append((人, 色, 物, Fraction(m.group(2))))
        elif 型 == '場外買':
            場外干擾 = True
        elif 型 == '非轉移看管':
            非轉移 = True
        elif 型 == '同吃':
            同吃.append((_幹(m.group(2), 規), Fraction(m.group(1))))
        elif 型 == '各吃':
            各吃.append((_幹(m.group(2), 規), Fraction(m.group(1))))
        elif 型 == '借出':
            人 = m.group(1).strip().lower()
            if 人 in 規['停用']:
                人 = 末人 or 人
            借出.append((人, _幹(m.group(3), 規), Fraction(m.group(2))))
        elif 型 == '歸還':
            pass
        elif 型 == '無關模糊開頭':
            無關開頭 = True
    簿 = 讀者.簿
    t = 1
    if 問型 == '場現有':
        if not (場外干擾 or 非轉移):
            return '干歸問：無干擾或非轉移句'
        物 = _幹(m_問.group(1), 規)
        場 = ' '.join((m_問.group(2) or m_問.group(3) or '').strip().lower().split())
        if (場, 物) not in 場所:
            return '干歸問：找不到場所起始量'
        _清帳(讀者)
        簿.問 = _新常數(簿, 場所[場, 物])
        return None
    if 問型 == '合計現有':
        物 = _幹(m_問.group(1), 規)
        人列 = [(人, 值) for 人, w, 值 in 人有 if w == 物]
        同列 = [值 for w, 值 in 同吃 if w == 物]
        各列 = [值 for w, 值 in 各吃 if w == 物]
        if len(人列) != 2 or (not 同列 and (not 各列)):
            return '干歸問：合計條件不全'
        _清帳(讀者)
        總 = _寫加(簿, t, [_新常數(簿, 人列[0][1]), _新常數(簿, 人列[1][1])])
        for 值 in 同列:
            總 = _寫減(簿, t, 總, _新常數(簿, 值))
        for 值 in 各列:
            總 = _寫減(簿, t, 總, _寫加(簿, t, [_新常數(簿, 值), _新常數(簿, 值)]))
        簿.問 = 總
        return None
    if 問型 == '人現有':
        物 = _幹(m_問.group(1), 規)
        人 = m_問.group(2).strip().lower()
        各列 = [值 for w, 值 in 各吃 if w == 物]
        起列 = [值 for p, w, 值 in 人有 if p == 人 and w == 物]
        if not 各列 or len(起列) != 1:
            return '干歸問：人現有條件不全'
        _清帳(讀者)
        現 = _新常數(簿, 起列[0])
        for 值 in 各列:
            現 = _寫減(簿, t, 現, _新常數(簿, 值))
        簿.問 = 現
        return None
    if 問型 == '所有權':
        物 = _幹(m_問.group(1), 規)
        人 = (m_問.group(2) or m_問.group(3) or '').strip().lower()
        起列 = [值 for p, w, 值 in 人有 if p == 人 and w == 物]
        if not 借出 or len(起列) != 1:
            return '干歸問：所有權條件不全'
        _清帳(讀者)
        簿.問 = _新常數(簿, 起列[0])
        return None
    if 問型 == '色現有':
        色 = m_問.group(1).strip().lower()
        物 = _幹(m_問.group(2), 規)
        人 = m_問.group(3).strip().lower()
        if 人 in 規['停用']:
            人 = 末人 or 人
        起列 = [值 for p, c, w, 值 in 色有 if p == 人 and c == 色 and (w == 物)]
        if len(起列) != 1:
            return '干歸問：色別起始量不全'
        減列 = [值 for p, c, w, 值 in 色減 if p == 人 and c == 色 and (w == 物)]
        _清帳(讀者)
        現 = _新常數(簿, 起列[0])
        for 值 in 減列:
            現 = _寫減(簿, t, 現, _新常數(簿, 值))
        簿.問 = 現
        return None
    if 問型 == '總數有':
        物 = _幹(m_問.group(1), 規)
        值列 = [v for w, v in 單色 if w == 物]
        if not 無關開頭 or len(值列) < 2:
            return '干歸問：多色總數條件不全'
        _清帳(讀者)
        簿.問 = _寫加(簿, t, [_新常數(簿, v) for v in 值列])
        return None
    return '干歸問：未命中'
