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
    p = _找檔案('未遂先發與留存補餘_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '初句型': [], '未遂句': [], '先發句': [], '留存句': [], '扣留': set(), '直留': set(), '問殼們': []}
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
            elif 組 == '初句型':
                規['初句型'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '未遂句':
                規['未遂句'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '先發句':
                規['先發句'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '留存句':
                規['留存句'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '留向詞':
                規['扣留'] = {x.lower() for x in 項.get('扣留') or []}
                規['直留'] = {x.lower() for x in 項.get('直留') or []}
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

def 未遂留存句(讀者: Any, i: int, 句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 3:
        return '未遂留存句：句數不足'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '未遂留存句：問句不屬本模組'
    sc = (句 or '').strip()
    if not sc or (規['模糊式'] and 規['模糊式'].search(sc)):
        return '未遂留存句：跳過'
    全式 = 規['未遂句'] + 規['先發句'] + 規['留存句']
    if not any((式.match(sc) for _, 式 in 全式)):
        return '未遂留存句：不符'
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
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '未留'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)
    return None

def 未遂留存問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) not in (3, 4):
        return '未遂留存問：句數不符'
    問 = (問句 or '').strip()
    問型 = ''
    問物 = ''
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            問型 = 型
            問物 = _幹(m.group(1), 規)
            break
    if not 問型:
        return '未遂留存問：問句不符'
    s1 = (句們[0] or '').strip()
    s2 = (句們[1] or '').strip() if len(句們) == 3 else (句們[1] or '').strip().rstrip('.') + ' ' + (句們[2] or '').strip()
    if 規['模糊式'] and (規['模糊式'].search(s1) or 規['模糊式'].search(s2)):
        return '未遂留存問：含模糊量詞'
    簿 = 讀者.簿
    t = 1
    m_先 = 規['先發句'][1][1].match(s1)
    m_現 = 規['先發句'][2][1].match(s2)
    if m_先 and m_現 and (問型 == '問原先'):
        if _幹(m_先.group(3), 規) != 問物 or _幹(m_現.group(2), 規) != 問物:
            return '未遂留存問：先耗現有物名不符'
        簿.事實.clear()
        簿.問 = _寫加(簿, t, [_新常數(簿, Fraction(m_現.group(1))), _新常數(簿, Fraction(m_先.group(2)))])
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        return None
    m_初 = 規['初句型'][0][1].match(s1)
    if not m_初:
        return '未遂留存問：首句非初始持有'
    初數 = m_初.group(2)
    初物 = _幹(m_初.group(3), 規)
    if 初物 != 問物:
        return '未遂留存問：物名不符'
    for 型, 式 in 規['未遂句']:
        m = 式.match(s2)
        if not m:
            continue
        if 問型 != '問現餘':
            return '未遂留存問：未遂題非問現餘'
        if _幹(m.group(2), 規) != 問物:
            return '未遂留存問：未遂物名不符'
        簿.事實.clear()
        初格 = _新常數(簿, Fraction(初數))
        if 型 == '未遂未減':
            簿.問 = _寫加(簿, t, [初格, _新常數(簿, Fraction(0))])
        else:
            if _幹(m.group(4), 規) != 問物:
                return '未遂留存問：實減物名不符'
            簿.問 = _寫減(簿, t, 初格, _新常數(簿, Fraction(m.group(3))))
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        return None
    m_已 = 規['先發句'][0][1].match(s2)
    if m_已:
        if _幹(m_已.group(2), 規) != 問物:
            return '未遂留存問：已發物名不符'
        簿.事實.clear()
        初格 = _新常數(簿, Fraction(初數))
        發格 = _新常數(簿, Fraction(m_已.group(1)))
        if 問型 == '問現餘':
            簿.問 = _寫加(簿, t, [初格, _新常數(簿, Fraction(0))])
        else:
            簿.問 = _寫加(簿, t, [初格, 發格])
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        return None
    m_留 = 規['留存句'][0][1].match(s2)
    if m_留 and 問型 == '問現餘':
        動詞 = ' '.join(m_留.group(1).lower().split())
        數2 = m_留.group(2)
        補數 = m_留.group(3)
        簿.事實.clear()
        初格 = _新常數(簿, Fraction(初數))
        二格 = _新常數(簿, Fraction(數2))
        if 動詞 in 規['扣留']:
            現 = _寫減(簿, t, 初格, 二格)
        elif 動詞 in 規['直留']:
            _寫減(簿, t, 初格, 二格)
            現 = _寫加(簿, t, [二格, _新常數(簿, Fraction(0))])
        else:
            return '未遂留存問：未知留向'
        if 補數:
            現 = _寫加(簿, t, [現, _新常數(簿, Fraction(補數))])
        簿.問 = 現
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        return None
    return '未遂留存問：次句不符'
