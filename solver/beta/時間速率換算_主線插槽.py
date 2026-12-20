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
    p = _找檔案('時間速率換算_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '免登數尾': None, '尾規': [], '不規則': {}, '時間表': {}, '數詞表': {}, '時速句': [], '問殼們': []}
    if p is not None:
        for 行 in p.read_text(encoding='utf-8').splitlines():
            行 = 行.strip()
            if not 行:
                continue
            項 = json.loads(行)
            組 = 項.get('組別')
            if 組 == '模糊量詞':
                規['模糊式'] = re.compile(項['正則'])
            elif 組 == '免登數尾':
                規['免登數尾'] = re.compile(項['正則'])
            elif 組 == '尾規':
                規['尾規'] = 項.get('規則') or []
            elif 組 == '不規則複數':
                規['不規則'] = {k.lower(): v.lower() for k, v in (項.get('對照') or {}).items()}
            elif 組 == '時間表':
                規['時間表'] = {k.lower(): Fraction(v) for k, v in (項.get('對照') or {}).items()}
            elif 組 == '數詞表':
                規['數詞表'] = {k.lower(): Fraction(v) for k, v in (項.get('對照') or {}).items()}
            elif 組 == '時速句':
                規['時速句'].append((項['型'], re.compile(項['正則'])))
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

def _清帳(讀者: Any, 規: Dict[str, Any]) -> None:
    簿 = 讀者.簿
    簿.事實.clear()
    if hasattr(簿, '率量') and isinstance(簿.率量, dict):
        簿.率量.clear()
    if hasattr(讀者, '未接'):
        讀者.未接 = set()
    免式 = 規.get('免登數尾')
    句們 = getattr(讀者, '句們', []) or []
    if 免式 and hasattr(簿, '數格') and isinstance(簿.數格, dict):
        刪鍵 = []
        for (si, sp), 格資 in 簿.數格.items():
            if 0 <= si < len(句們):
                文 = str(格資.get('文', ''))
                尾 = 句們[si][sp + len(文):]
                if 免式.match(尾):
                    刪鍵.append((si, sp))
        for k in 刪鍵:
            del 簿.數格[k]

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

def 時速句(讀者: Any, i: int, 句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '時速句：句數不足'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '時速句：問句不屬本模組'
    sc = (句 or '').strip()
    if not sc or (規['模糊式'] and 規['模糊式'].search(sc)):
        return '時速句：跳過'
    if not any((式.match(sc) for _, 式 in 規['時速句'])):
        return '時速句：不符'
    簿 = 讀者.簿
    for nm in re.finditer('\\b(\\d+(?:\\.\\d+)?)\\b', sc):
        if 規['免登數尾'] and 規['免登數尾'].match(sc[nm.end(1):]):
            continue
        位 = nm.start(1)
        if any((si == i and abs(sp - 位) <= 1 for si, sp in 簿.數格)):
            continue
        名 = 簿.新量名('q')
        值 = Fraction(nm.group(1))
        簿.量名[名] = 值
        while (i, 位) in 簿.數格:
            位 += 1
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '時速'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)
    return None

def 時速問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '時速問：句數不足'
    問 = (問句 or '').strip()
    if 規['模糊式'] and 規['模糊式'].search(問):
        return '時速問：問句含模糊量詞'
    問型 = ''
    m_問 = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            問型 = 型
            m_問 = m
            break
    if not 問型 or m_問 is None:
        return '時速問：問句不符'
    身們 = [(s or '').strip() for s in 句們[:-1] if (s or '').strip()]
    if not 身們 or any((規['模糊式'] and 規['模糊式'].search(s) for s in 身們)):
        return '時速問：題身含模糊量詞'
    單率們: List[tuple] = []
    工時們: List[tuple] = []
    人率表: Dict[str, tuple] = {}
    for s in 身們:
        命中 = False
        for 型, 式 in 規['時速句']:
            m = 式.match(s)
            if not m:
                continue
            命中 = True
            if 型 == '單率並工時':
                單率們.append((Fraction(m.group(1)), _幹(m.group(2), 規), 規['時間表'][m.group(3).lower()], False))
                工時們.append((Fraction(m.group(4)), 規['時間表'][m.group(5).lower()], 規['時間表'][m.group(6).lower()]))
            elif 型 in ('自然單率句', '單率句'):
                量, 物, 單秒 = (Fraction(m.group(2)), _幹(m.group(3), 規), 規['時間表'][m.group(4).lower()])
                單率們.append((量, 物, 單秒, 型 == '自然單率句'))
                if m.group(1):
                    人率表[m.group(1).lower()] = (量, 物, Fraction(1), 單秒)
            elif 型 == '時段率句':
                人 = m.group(1).lower()
                人率表[人] = (Fraction(m.group(2)), _幹(m.group(3), 規), Fraction(m.group(4)), 規['時間表'][m.group(5).lower()])
            elif 型 == '日工時句':
                工時們.append((Fraction(m.group(1)), 規['時間表'][m.group(2).lower()], 規['時間表'][m.group(3).lower()]))
            elif 型 == '無關書句':
                pass
            break
        if not 命中:
            return '時速問：含非支援句型'
    簿 = 讀者.簿
    t = 1
    物號 = 簿.物號('ml')
    if 問型 == '問單體時段量':
        問物 = _幹(m_問.group(1), 規)
        窗數 = _數值(m_問.group(2), 規)
        窗單 = m_問.group(3).lower()
        if not 單率們 or 窗數 is None or 窗單 not in 規['時間表']:
            return '時速問：單體時段條件不全'
        率量, 率物, 率秒, 自然續動 = 單率們[0]
        if 率物 != 問物:
            return '時速問：品名不符'
        窗秒 = 規['時間表'][窗單]
        if not 自然續動 and (not 工時們) and (窗秒 >= Fraction(86400)):
            return '時速問：營業作業跨日缺工時'
        _清帳(讀者, 規)
        if 工時們:
            工數, 工秒, 週秒 = 工時們[0]
            總窗秒 = _寫乘(簿, t, _新常數(簿, 窗數), _新常數(簿, 窗秒), 物號)
            週數 = _寫除(簿, t, 總窗秒, _新常數(簿, 週秒), 物號)
            實工秒 = _寫乘(簿, t, 週數, _寫乘(簿, t, _新常數(簿, 工數), _新常數(簿, 工秒), 物號), 物號)
            次數 = _寫除(簿, t, 實工秒, _新常數(簿, 率秒), 物號)
            簿.問 = _寫乘(簿, t, 次數, _新常數(簿, 率量), 物號)
            return None
        總窗秒 = _寫乘(簿, t, _新常數(簿, 窗數), _新常數(簿, 窗秒), 物號)
        次數 = _寫除(簿, t, 總窗秒, _新常數(簿, 率秒), 物號)
        簿.問 = _寫乘(簿, t, 次數, _新常數(簿, 率量), 物號)
        return None

    def _人窗量格(人: str, 問物: str, 總窗秒格: str) -> Optional[str]:
        if 人 not in 人率表:
            return None
        量, 物, 時數, 單秒 = 人率表[人]
        if 物 != 問物 or 時數 <= 0:
            return None
        週秒格 = _寫乘(簿, t, _新常數(簿, 時數), _新常數(簿, 單秒), 物號)
        次數 = _寫除(簿, t, 總窗秒格, 週秒格, 物號)
        return _寫乘(簿, t, 次數, _新常數(簿, 量), 物號)
    if 問型 in ('問兩人合量', '問兩人差量'):
        問物 = _幹(m_問.group(1), 規)
        人1, 人2 = (m_問.group(2).lower(), m_問.group(3).lower())
        窗數 = _數值(m_問.group(4), 規)
        窗單 = m_問.group(5).lower()
        if 窗數 is None or 窗單 not in 規['時間表'] or 人1 not in 人率表 or (人2 not in 人率表):
            return '時速問：雙人條件不全'
        if 人率表[人1][1] != 問物 or 人率表[人2][1] != 問物:
            return '時速問：雙人品名不符'
        _清帳(讀者, 規)
        總窗秒格 = _寫乘(簿, t, _新常數(簿, 窗數), _新常數(簿, 規['時間表'][窗單]), 物號)
        格1 = _人窗量格(人1, 問物, 總窗秒格)
        格2 = _人窗量格(人2, 問物, 總窗秒格)
        簿.問 = _寫加(簿, t, [格1, 格2]) if 問型 == '問兩人合量' else _寫減(簿, t, 格1, 格2)
        return None
    if 問型 == '問單體需時':
        問時 = m_問.group(1).lower()
        問人 = m_問.group(2).lower()
        目量 = Fraction(m_問.group(3))
        問物 = _幹(m_問.group(4), 規)
        if 問時 not in 規['時間表'] or 問人 not in 人率表:
            return '時速問：單體需時條件不全'
        量, 物, 時數, 單秒 = 人率表[問人]
        if 物 != 問物 or 量 <= 0:
            return '時速問：單體需時品名不符'
        _清帳(讀者, 規)
        段數 = _寫除(簿, t, _新常數(簿, 目量), _新常數(簿, 量), 物號)
        總秒 = _寫乘(簿, t, 段數, _寫乘(簿, t, _新常數(簿, 時數), _新常數(簿, 單秒), 物號), 物號)
        簿.問 = _寫除(簿, t, 總秒, _新常數(簿, 規['時間表'][問時]), 物號)
        return None
    return '時速問：不支援'
