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
    p = _找檔案('分數連鎖與分日餘量_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '代詞': set(), '初句型': [], '轉句型': [], '餘句型': [], '問殼們': []}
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
            elif 組 == '代詞':
                規['代詞'] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '初句型':
                規['初句型'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '轉句型':
                規['轉句型'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '餘句型':
                規['餘句型'].append((項['型'], re.compile(項['正則'])))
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

def _寫分數倍(簿: Any, t: int, 源格: str, 分子: int, 分母: int, 物號: str) -> str:
    倍格 = _新常數(簿, Fraction(分子, 分母))
    目格 = _新未知(簿)
    編 = f'F.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 目格, 源格, 物號, '倍', 倍格))
    return 目格

def _寫扣去(簿: Any, t: int, 總格: str, 用格: str) -> str:
    餘格 = _新未知(簿)
    編 = f'R.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, t, 總格, [用格, 餘格]))
    return 餘格

def _解連鎖轉(讀者: Any, 句們: List[str], m_hit: re.Match, 規: Dict[str, Any]) -> Optional[str]:
    問物 = _幹(m_hit.group(1), 規)
    問人 = m_hit.group(2).strip().lower()
    身們 = [(s or '').strip() for s in 句們[:-1] if (s or '').strip()]
    if len(身們) < 2:
        return '分數連鎖問：句數不足'
    初句 = 身們[0]
    if 規['模糊式'] and 規['模糊式'].search(初句):
        return '分數連鎖問：含模糊量詞'
    初配 = None
    for _, 式 in 規['初句型']:
        m = 式.match(初句)
        if m:
            初配 = m
            break
    if not 初配:
        return '分數連鎖問：首句非初始持有'
    起人 = 初配.group(1).strip().lower()
    初數 = 初配.group(2)
    初物 = _幹(初配.group(3), 規)
    if 初物 != 問物:
        return '分數連鎖問：物名不符'
    轉們: List[tuple] = []
    前主 = 起人
    for sc in 身們[1:]:
        if 規['模糊式'] and 規['模糊式'].search(sc):
            return '分數連鎖問：含模糊量詞'
        配 = None
        for _, 式 in 規['轉句型']:
            m = 式.match(sc)
            if m:
                配 = m
                break
        if not 配:
            return '分數連鎖問：含非支援分數轉移句'
        送人 = 配.group(1).strip().lower()
        分 = int(配.group(2))
        母 = int(配.group(3))
        收人 = 配.group(4).strip().lower()
        if 母 <= 0 or 分 <= 0 or 分 >= 母:
            return '分數連鎖問：分數範圍不合法'
        if 送人 in 規['代詞']:
            送人 = 前主
        轉們.append((送人, 分, 母, 收人))
        前主 = 收人
    簿 = 讀者.簿
    簿.事實.clear()
    t = 1
    物號 = 簿.物號('ml')
    持有: Dict[str, str] = {起人: _新常數(簿, Fraction(初數))}
    for 送人, 分, 母, 收人 in 轉們:
        if 送人 not in 持有:
            return '分數連鎖問：轉出者無上游持有量'
        得格 = _寫分數倍(簿, t, 持有[送人], 分, 母, 物號)
        持有[收人] = 得格
    if 問人 not in 持有:
        return '分數連鎖問：問句對象未收受'
    簿.問 = 持有[問人]
    if hasattr(讀者, '未接'):
        讀者.未接 = set()
    return None

def _解分日餘(讀者: Any, 句們: List[str], m_hit: re.Match, 規: Dict[str, Any]) -> Optional[str]:
    問物 = _幹(m_hit.group(1), 規)
    身們 = [(s or '').strip() for s in 句們[:-1] if (s or '').strip()]
    if len(身們) < 2:
        return '分數連鎖問：分日餘量句數不足'
    初句 = 身們[0]
    if 規['模糊式'] and 規['模糊式'].search(初句):
        return '分數連鎖問：含模糊量詞'
    初配 = None
    for _, 式 in 規['初句型']:
        m = 式.match(初句)
        if m:
            初配 = m
            break
    if not 初配:
        return '分數連鎖問：首句非初始持有'
    初數 = 初配.group(2)
    初物 = _幹(初配.group(3), 規)
    if 初物 != 問物:
        return '分數連鎖問：物名不符'
    分數列: List[tuple] = []
    for idx, sc in enumerate(身們[1:]):
        if 規['模糊式'] and 規['模糊式'].search(sc):
            return '分數連鎖問：含模糊量詞'
        對上 = False
        for 型, 式 in 規['餘句型']:
            m = 式.match(sc)
            if not m:
                continue
            if 型 == '併句餘分':
                f1, d1, f2, d2 = (int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5)))
                if d1 <= 0 or d2 <= 0 or f1 <= 0 or (f2 <= 0) or (f1 >= d1) or (f2 >= d2):
                    return '分數連鎖問：分數範圍不合法'
                分數列.append((f1, d1))
                分數列.append((f2, d2))
                對上 = True
                break
            if 型 == '單句初分' and idx == 0:
                f1, d1 = (int(m.group(2)), int(m.group(3)))
                if d1 <= 0 or f1 <= 0 or f1 >= d1:
                    return '分數連鎖問：分數範圍不合法'
                分數列.append((f1, d1))
                對上 = True
                break
            if 型 == '單句餘分' and idx >= 1:
                f2, d2 = (int(m.group(2)), int(m.group(3)))
                if d2 <= 0 or f2 <= 0 or f2 >= d2:
                    return '分數連鎖問：分數範圍不合法'
                分數列.append((f2, d2))
                對上 = True
                break
        if not 對上:
            return '分數連鎖問：含非支援剩餘分數句'
    if len(分數列) < 2:
        return '分數連鎖問：剩餘分數步數不足'
    簿 = 讀者.簿
    簿.事實.clear()
    t = 1
    物號 = 簿.物號('ml')
    現 = _新常數(簿, Fraction(初數))
    for 分, 母 in 分數列:
        用格 = _寫分數倍(簿, t, 現, 分, 母, 物號)
        現 = _寫扣去(簿, t, 現, 用格)
    簿.問 = 現
    if hasattr(讀者, '未接'):
        讀者.未接 = set()
    return None

def 分數連鎖句(讀者: Any, i: int, 句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 3:
        return '分數連鎖句：句數不足'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '分數連鎖句：問句不屬本模組'
    sc = (句 or '').strip()
    if not sc or (規['模糊式'] and 規['模糊式'].search(sc)):
        return '分數連鎖句：跳過'
    命中 = False
    for _, 式 in 規['轉句型'] + 規['餘句型']:
        if 式.match(sc):
            命中 = True
            break
    if not 命中:
        return '分數連鎖句：不符'
    簿 = 讀者.簿
    try:
        import 每句出事實 as _M
        _項們 = [(x[0], x[2], x[3]) for x in _M._數們(sc)]
    except Exception:
        _項們 = [(nm.start(1), Fraction(nm.group(1)), nm.group(1)) for nm in re.finditer('\\b(\\d+(?:\\.\\d+)?)\\b', sc)]
    for 位, 值, 文 in _項們:
        if any((si == i and abs(sp - 位) <= 1 for si, sp in 簿.數格)):
            continue
        名 = 簿.新量名('q')
        簿.量名[名] = 值
        while (i, 位) in 簿.數格:
            位 += 1
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': '分鏈'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)
    return None

def 分數連鎖問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 3:
        return '分數連鎖問：句數不足'
    問 = (問句 or '').strip()
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if not m:
            continue
        if 型 == '問人得':
            return _解連鎖轉(讀者, 句們, m, 規)
        if 型 == '問剩餘':
            return _解分日餘(讀者, 句們, m, 規)
    return '分數連鎖問：問句不符'
