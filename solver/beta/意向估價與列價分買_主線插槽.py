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
    p = _找檔案('意向估價與列價分買_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '停用代詞': set(), '尾規': [], '不規則': {}, '機構加': set(), '機構減': set(), '意列句': {}, '問殼們': []}
    if p is not None:
        for 行 in p.read_text(encoding='utf-8').splitlines():
            行 = 行.strip()
            if not 行:
                continue
            項 = json.loads(行)
            組 = 項.get('組別')
            if 組 == '模糊量詞':
                規['模糊式'] = re.compile(項['正則'])
            elif 組 == '停用代詞':
                規['停用代詞'] = {w.lower() for w in 項.get('詞表') or []}
            elif 組 == '尾規':
                規['尾規'] = 項.get('規則') or []
            elif 組 == '不規則複數':
                規['不規則'] = {k.lower(): v.lower() for k, v in (項.get('對照') or {}).items()}
            elif 組 == '機構加詞':
                規['機構加'] = {w.lower() for w in 項.get('詞表') or []}
            elif 組 == '機構減詞':
                規['機構減'] = {w.lower() for w in 項.get('詞表') or []}
            elif 組 == '意列句':
                規['意列句'][項['型']] = re.compile(項['正則'])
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
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '意列'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)

def _可承接句(sc: str, 規: Dict[str, Any]) -> bool:
    式表 = 規['意列句']
    if 式表['意向數'].match(sc) or 式表['每件價'].match(sc) or 式表['條件假設賣'].match(sc):
        return True
    if len(list(式表['列價條目'].finditer(sc))) >= 1:
        return True
    if 式表['分人買'].match(sc):
        return True
    m_buy = 式表['人買多品'].match(sc)
    if m_buy and m_buy.group(1).strip().lower() not in 規['停用代詞']:
        return True
    if 式表['機構起'].match(sc) or 式表['被動單句'].match(sc) or 式表['物自飛走'].match(sc):
        return True
    m = 式表['外人增減'].match(sc)
    if m and (m.group(1).strip().lower() in 規['機構加'] or m.group(1).strip().lower() in 規['機構減']):
        return True
    if 式表['無關擁有'].match(sc):
        return True
    return False

def 意列句(讀者: Any, i: int, 句: str) -> Optional[str]:
    規 = _載入規則()
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '意列句：原文含模糊量詞'
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '意列句：句數不足'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '意列句：問句不屬本模組'
    sc = (句 or '').strip()
    if not sc or (規['模糊式'] and 規['模糊式'].search(sc)):
        return '意列句：跳過'
    if not _可承接句(sc, 規):
        return '意列句：不符'
    _登記數格(讀者, i, sc)
    return None

def 意列問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '意列問：原文含模糊量詞'
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '意列問：句數不足'
    問 = (問句 or '').strip()
    if 規['模糊式'] and 規['模糊式'].search(問):
        return '意列問：問句含模糊量詞'
    問型 = ''
    m_問 = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            問型 = 型
            m_問 = m
            break
    if not 問型 or m_問 is None:
        return '意列問：問句不符'
    身們 = [(s or '').strip() for s in 句們[:-1] if (s or '').strip()]
    if not 身們 or any((規['模糊式'] and 規['模糊式'].search(s) for s in 身們)):
        return '意列問：題身含模糊量詞'
    式表 = 規['意列句']
    意向: Dict[tuple, Fraction] = {}
    單價: Dict[str, Fraction] = {}
    買單: Dict[str, List[tuple]] = {}
    機構起: Dict[tuple, Fraction] = {}
    機構變: List[tuple] = []
    被動項: Dict[tuple, Fraction] = {}
    條件物: Optional[str] = None
    for s in 身們:
        m = 式表['意向數'].match(s)
        if m:
            意向[m.group(1).strip().lower(), _幹(m.group(3), 規)] = Fraction(m.group(2))
            continue
        m = 式表['每件價'].match(s)
        if m:
            單價[_幹(m.group(1), 規)] = Fraction(m.group(2))
            continue
        m = 式表['條件假設賣'].match(s)
        if m:
            條件物 = _幹(m.group(1), 規)
            continue
        列配 = list(式表['列價條目'].finditer(s))
        if len(列配) >= 1:
            for hit in 列配:
                單價[_幹(hit.group(1), 規)] = Fraction(hit.group(2))
            continue
        m = 式表['分人買'].match(s)
        if m:
            人 = m.group(1).strip().lower()
            買單.setdefault(人, []).append((_幹(m.group(3), 規), Fraction(m.group(2))))
            continue
        m = 式表['人買多品'].match(s)
        if m and 單價:
            人 = m.group(1).strip().lower()
            if 人 in 規['停用代詞']:
                return '意列問：代詞指代不明'
            項列 = list(式表['買項'].finditer(m.group(2)))
            if 項列:
                for hit in 項列:
                    買單.setdefault(人, []).append((_幹(hit.group(2), 規), Fraction(hit.group(1))))
                continue
        m = 式表['機構起'].match(s)
        if m:
            場 = ' '.join(m.group(1).strip().lower().split())
            機構起[場, _幹(m.group(3), 規)] = Fraction(m.group(2))
            continue
        m = 式表['被動單句'].match(s)
        if m:
            物1, 動1 = (_幹(m.group(2), 規), m.group(3).strip().lower())
            v1 = Fraction(m.group(1))
            被動項[物1, 動1] = v1
            if 動1 in 規['機構加']:
                機構變.append((物1, 1, v1))
            elif 動1 in 規['機構減']:
                機構變.append((物1, -1, v1))
            continue
        m = 式表['物自飛走'].match(s)
        if m:
            機構變.append((_幹(m.group(2), 規), -1, Fraction(m.group(1))))
            continue
        m = 式表['外人增減'].match(s)
        if m:
            動 = m.group(1).strip().lower()
            物 = _幹(m.group(3), 規)
            if 動 in 規['機構加']:
                機構變.append((物, 1, Fraction(m.group(2))))
                continue
            if 動 in 規['機構減']:
                機構變.append((物, -1, Fraction(m.group(2))))
                continue
        if 式表['無關擁有'].match(s) and (意向 or 單價):
            continue
        return '意列問：含非本模組句型'
    簿 = 讀者.簿
    t = 1
    物號 = 簿.物號('ml')
    if 問型 == '意向總價':
        人 = (m_問.group(1) or m_問.group(4) or '').strip().lower()
        物 = _幹(m_問.group(2) or m_問.group(3) or 條件物 or '', 規)
        if (人, 物) not in 意向 or 物 not in 單價:
            return '意列問：意向或單價不全'
        _清帳(讀者)
        簿.問 = _寫乘(簿, t, _新常數(簿, 意向[人, 物]), _新常數(簿, 單價[物]), 物號)
        return None
    if 問型 == '人花費':
        人 = m_問.group(1).strip().lower()
        項列 = 買單.get(人) or []
        if not 項列 or any((物 not in 單價 for 物, _ in 項列)):
            return '意列問：購買單或單價不全'
        _清帳(讀者)
        小計們 = [_寫乘(簿, t, _新常數(簿, 數), _新常數(簿, 單價[物]), 物號) for 物, 數 in 項列]
        簿.問 = 小計們[0] if len(小計們) == 1 else _寫加(簿, t, 小計們)
        return None
    if 問型 == '機構現有':
        物 = _幹(m_問.group(1), 規)
        場 = ' '.join((m_問.group(2) or '').strip().lower().split())
        起列 = [(f, v) for (f, w), v in 機構起.items() if w == 物 and (not 場 or f == 場 or f.endswith(場))]
        變列 = [(s, v) for w, s, v in 機構變 if w == 物]
        if len(起列) != 1 or not 變列:
            return '意列問：機構現有條件不全'
        _清帳(讀者)
        現 = _新常數(簿, 起列[0][1])
        for 號, 值 in 變列:
            if 號 > 0:
                現 = _寫加(簿, t, [現, _新常數(簿, 值)])
            else:
                現 = _寫減(簿, t, 現, _新常數(簿, 值))
        簿.問 = 現
        return None
    if 問型 == '被動單項':
        物 = _幹(m_問.group(1), 規)
        動 = m_問.group(2).strip().lower()
        if (物, 動) not in 被動項:
            return '意列問：被動事件未找到'
        _清帳(讀者)
        簿.問 = _新常數(簿, 被動項[物, 動])
        return None
    return '意列問：未命中'
