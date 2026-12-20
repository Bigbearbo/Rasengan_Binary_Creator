# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '速率庫存與連續分取_主線插槽.jsonl'
_快取規則: Optional[Dict[str, Any]] = None

def _找檔案(檔名: str) -> Optional[Path]:
    目前 = Path(__file__).resolve().parent
    候選 = [目前 / 檔名, 目前 / '英文階梯' / '概念表_分' / 檔名]
    for 上 in 目前.parents:
        候選.append(上 / '英文階梯' / '概念表_分' / 檔名)
    for p in 候選:
        if p.is_file():
            return p
    return None

def _載入規則() -> Dict[str, Any]:
    global _快取規則
    if _快取規則 is not None:
        return _快取規則
    徑 = _找檔案(_規則檔名)
    if 徑 is None:
        raise FileNotFoundError(f'找不到 {_規則檔名}')
    模糊式 = None
    單位表: Dict[str, str] = {}
    句型們: Dict[str, re.Pattern] = {}
    問殼們: List[Tuple[str, re.Pattern]] = []
    with 徑.open('r', encoding='utf-8') as f:
        for 行 in f:
            行 = 行.strip()
            if not 行:
                continue
            d = json.loads(行)
            g = d.get('組別')
            if g == '模糊量詞':
                模糊式 = re.compile(d['正則'])
            elif g == '單位對照':
                單位表 = {k.lower(): v.lower() for k, v in d.get('對照', {}).items()}
            elif g == '句型':
                句型們[d['型']] = re.compile(d['正則'])
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
    _快取規則 = {'模糊式': 模糊式, '單位表': 單位表, '句型們': 句型們, '問殼們': 問殼們}
    return _快取規則

def _幹(詞: str, 單位表: Dict[str, str]) -> str:
    w = (詞 or '').lower().strip()
    if w in 單位表:
        return 單位表[w]
    if len(w) > 3 and w.endswith('s'):
        return w[:-1]
    return w

def _補量(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _常數格(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _清空舊事實(讀者: Any, 簿: Any) -> None:
    簿.事實.clear()
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        未接.clear()

def 速率庫存與連續分取問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '速率庫存問：空問句'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '速率庫存問：含模糊量詞'
    問型, 命中 = ('', None)
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型, 命中 = (型, m)
            break
    if not 問型 or 命中 is None:
        return '速率庫存問：非支援問句'
    句們 = [(s or '').strip() for s in (getattr(讀者, '句們', None) or [])[:-1]]
    句式 = 規['句型們']
    單位表 = 規['單位表']
    簿 = 讀者.簿
    if 問型 == '剩餘量問':
        問單位 = _幹(命中.group(1), 單位表)
        初值, 初單位 = (None, '')
        速率, 率單位, 率底, 歷時, 時單位 = (None, '', '', None, '')
        事件們: List[Tuple[str, Fraction]] = []
        for s in 句們:
            m1 = 句式['初值容量句'].match(s)
            if m1 and 初值 is None:
                初值 = Fraction(m1.group(2))
                初單位 = _幹(m1.group(3), 單位表)
                continue
            m2 = 句式['速率耗損歷時句'].match(s)
            if m2 and 速率 is None:
                速率 = Fraction(m2.group(1))
                率單位 = _幹(m2.group(2), 單位表)
                率底 = _幹(m2.group(3), 單位表)
                歷時 = Fraction(m2.group(4))
                時單位 = _幹(m2.group(5), 單位表)
                continue
            m3 = 句式['被動補入句'].match(s)
            if m3 and _幹(m3.group(2), 單位表) == 問單位:
                事件們.append(('補', Fraction(m3.group(1))))
                continue
            m4 = 句式.get('被動耗損句').match(s) if 句式.get('被動耗損句') else None
            if m4 and _幹(m4.group(2), 單位表) == 問單位:
                事件們.append(('耗', Fraction(m4.group(1))))
                continue
            if re.search('\\d', s):
                return '剩餘量問：存在未讀懂的含數句'
        if 初值 is None or 速率 is None or 歷時 is None:
            return '剩餘量問：缺少初值或速率耗損資訊'
        if 初單位 != 問單位 or 率單位 != 問單位 or 率底 != 時單位:
            return '剩餘量問：單位不一致'
        _清空舊事實(讀者, 簿)
        物號 = 簿.物號(問單位)
        簿.物註[物號] = '可分'
        主號 = 簿.人號('容器')
        初格 = _常數格(簿, 初值)
        時格 = _常數格(簿, 歷時)
        耗格 = _補量(簿)
        讀者.t += 1
        簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 主號, 物號, 初格))
        簿.事實.append(('率', f'S0.{len(簿.事實) + 1}', 讀者.t, 耗格, 時格, 物號, 速率))
        讀者.t += 1
        簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 主號, '外', 物號, 耗格))
        for 型, 量值 in 事件們:
            量格 = _常數格(簿, 量值)
            讀者.t += 1
            if 型 == '補':
                簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, '外', 主號, 物號, 量格))
            else:
                簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 主號, '外', 物號, 量格))
        簿.問 = f'{主號}.{物號}'
        return None
    if 問型 == '此前累計問':
        問物 = _幹(命中.group(1), 單位表)
        問天數 = Fraction(命中.group(2))
        問時單位 = _幹(命中.group(3), 單位表)
        速率, 率物, 率底 = (None, '', '')
        歷時, 歷時單位, 總量, 總物 = (None, '', None, '')
        for s in 句們:
            m1 = 句式['固定速率句'].match(s)
            if m1 and 速率 is None:
                速率 = Fraction(m1.group(2))
                率物 = _幹(m1.group(3), 單位表)
                率底 = _幹(m1.group(4), 單位表)
                continue
            m2 = 句式['歷時累計總量句'].match(s)
            if m2 and 總量 is None:
                歷時 = Fraction(m2.group(1))
                歷時單位 = _幹(m2.group(2), 單位表)
                總量 = Fraction(m2.group(3))
                總物 = _幹(m2.group(4), 單位表)
        if 速率 is None or 歷時 is None or 總量 is None:
            return '此前累計問：缺少速率或累計總量資訊'
        if 率物 != 問物 or 總物 != 問物 or 率底 != 歷時單位 or (歷時單位 != 問時單位) or (歷時 != 問天數):
            return '此前累計問：物品或時間區間不一致'
        _清空舊事實(讀者, 簿)
        物號 = 簿.物號(問物)
        時格 = _常數格(簿, 歷時)
        期間格 = _補量(簿)
        總格 = _常數格(簿, 總量)
        期初格 = _補量(簿)
        簿.事實.append(('率', f'S0.{len(簿.事實) + 1}', 讀者.t, 期間格, 時格, 物號, 速率))
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總格, [期初格, 期間格]))
        簿.問 = 期初格
        return None
    if 問型 == '速率總產量問':
        問物 = _幹(命中.group(1), 單位表)
        速率, 率物, 率底 = (None, '', '')
        運時, 運單位, 停時, 停單位 = (None, '', None, '')
        for s in 句們:
            m1 = 句式['固定速率句'].match(s)
            if m1 and 速率 is None:
                速率 = Fraction(m1.group(2))
                率物 = _幹(m1.group(3), 單位表)
                率底 = _幹(m1.group(4), 單位表)
                continue
            m2 = 句式['運行暫停句'].match(s)
            if m2 and 運時 is None:
                運時 = Fraction(m2.group(1))
                運單位 = _幹(m2.group(2), 單位表)
                停時 = Fraction(m2.group(3))
                停單位 = _幹(m2.group(4), 單位表)
        if 速率 is None or 運時 is None or 停時 is None:
            return '速率總產量問：缺少速率或運行暫停時間'
        if 率物 != 問物 or 率底 != 運單位 or 運單位 != 停單位:
            return '速率總產量問：物品或時間單位不一致'
        _清空舊事實(讀者, 簿)
        物號 = 簿.物號(問物)
        運格 = _常數格(簿, 運時)
        停格 = _常數格(簿, 停時)
        淨時格 = _補量(簿)
        總產格 = _補量(簿)
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 運格, [淨時格, 停格]))
        簿.事實.append(('率', f'S0.{len(簿.事實) + 1}', 讀者.t, 總產格, 淨時格, 物號, 速率))
        簿.問 = 總產格
        return None
    if 問型 == '終端收受問':
        問物 = _幹(命中.group(1), 單位表)
        問人 = 命中.group(2).lower()
        初人, 初值, 初物 = ('', None, '')
        分取鏈: List[Tuple[str, Fraction, str]] = []
        for s in 句們:
            m1 = 句式['人物初值句'].match(s)
            if m1 and 初值 is None:
                初人 = m1.group(1).lower()
                初值 = Fraction(m1.group(2))
                初物 = _幹(m1.group(3), 單位表)
                continue
            m2 = 句式['分取給人句'].match(s)
            if m2:
                給人 = m2.group(1).lower()
                比例 = Fraction(int(m2.group(2)), int(m2.group(3)))
                收人 = m2.group(4).lower()
                if 比例 <= 0 or 比例 >= 1:
                    return '終端收受問：分取比例無效'
                分取鏈.append((給人, 比例, 收人))
        if 初值 is None or len(分取鏈) < 2 or 初物 != 問物:
            return '終端收受問：缺少連環分取鏈'
        if 分取鏈[-1][2] != 問人:
            return '終端收受問：終端收受者與問人不符'
        for k in range(1, len(分取鏈)):
            if 分取鏈[k][0] != 分取鏈[k - 1][2]:
                return '終端收受問：連環分取人名未銜接'
        _清空舊事實(讀者, 簿)
        數號 = 簿.物號('數')
        簿.物註[數號] = '可分'
        現格 = _常數格(簿, 初值)
        for _, 比例, _ in 分取鏈:
            下格 = _補量(簿)
            倒倍格 = _常數格(簿, Fraction(1, 比例))
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 現格, 下格, 數號, '倍', 倒倍格))
            現格 = 下格
        簿.問 = 現格
        return None
    return '速率庫存問：未支援問型'
