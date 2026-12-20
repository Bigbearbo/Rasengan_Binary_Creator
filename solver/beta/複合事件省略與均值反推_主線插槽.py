# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional
規則檔名 = '複合事件省略與均值反推_主線插槽.jsonl'
_快取: Optional[Dict[str, Any]] = None

def _找檔案(檔名: str) -> Optional[Path]:
    起 = Path(__file__).resolve().parent
    for 候 in (起 / 檔名, Path.cwd() / 檔名):
        if 候.is_file():
            return 候
    return None

def _載入規則() -> Dict[str, Any]:
    global _快取
    if _快取 is not None:
        return _快取
    路徑 = _找檔案(規則檔名)
    if 路徑 is None:
        raise FileNotFoundError(規則檔名)
    規: Dict[str, Any] = {'正則': {}, '加詞': set()}
    for 行 in 路徑.read_text(encoding='utf-8').splitlines():
        行 = 行.strip()
        if not 行:
            continue
        筆 = json.loads(行)
        if 筆.get('類') == '正則':
            規['正則'][筆['鍵']] = re.compile(筆['式'], re.I)
        elif 筆.get('類') == '加詞':
            規['加詞'] = {x.lower() for x in 筆.get('詞', [])}
    _快取 = 規
    return 規

def _詞幹(w: str) -> str:
    w = w.strip().lower()
    if len(w) > 3 and w.endswith('es') and (w[-3] in ('s', 'x', 'z', 'h')):
        return w[:-2]
    if len(w) > 2 and w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w

def _取原句列(讀者: Any, 規: Dict[str, Any]) -> List[str]:
    原文 = (getattr(讀者, '原文', '') or '').strip()
    if 原文:
        return [x.strip() for x in 規['正則']['切句'].split(原文) if x.strip()]
    return [x.strip() for x in getattr(讀者, '句們', None) or [] if x.strip()]

def _補全數格(讀者: Any, 規: Dict[str, Any]) -> None:
    數格 = getattr(讀者.簿, '數格', None)
    if not isinstance(數格, dict):
        return
    句們 = list(getattr(讀者, '句們', None) or [])
    取數 = 規['正則']['取數']
    for i, 句 in enumerate(句們[:-1]):
        for m in 取數.finditer(句):
            鍵 = (i, m.start())
            if 鍵 not in 數格:
                數格[鍵] = {'角色': '量', '值': m.group(0)}

def _登本句數格(簿: Any, i: int, s: str, 規: Dict[str, Any]) -> None:
    數格 = getattr(簿, '數格', None)
    if not isinstance(數格, dict):
        return
    for m in 規['正則']['取數'].finditer(s):
        鍵 = (i, m.start())
        if 鍵 not in 數格:
            數格[鍵] = {'角色': '量', '值': m.group(0)}

def _解析整題(句們: List[str], 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if len(句們) < 2:
        return None
    正 = 規['正則']
    問 = 句們[-1].strip()
    身 = [x.strip() for x in 句們[:-1] if x.strip()]
    if not 身:
        return None
    if len(身) == 3:
        m1 = 正['人有物句'].match(身[0])
        m2 = 正['人有省略句'].match(身[1])
        m3 = 正['人給省略句'].match(身[2])
        m問 = 正['問人現有'].match(問)
        if m1 and m2 and m3 and m問:
            物 = _詞幹(m1.group('o1'))
            o3 = m3.group('o3')
            if o3 and _詞幹(o3) != 物:
                return None
            if _詞幹(m問.group('oa')) != 物:
                return None
            p1, p2 = (m1.group('p1').lower(), m2.group('p2').lower())
            f1, t1, pa = (m3.group('f1').lower(), m3.group('t1').lower(), m問.group('pa').lower())
            if f1 in (p1, p2) and t1 in (p1, p2) and (f1 != t1) and (pa in (p1, p2)):
                初 = {p1: m1.group('q1'), p2: m2.group('q2')}
                if pa == t1:
                    return {'型': '加二', 'a': 初[pa], 'b': m3.group('q3')}
                return {'型': '減二', '總': 初[pa], '減': m3.group('q3')}
    if len(身) == 1:
        m子 = 正['子類雙容器'].match(身[0])
        m問子 = 正['問子類容器'].match(問)
        if m子 and m問子:
            a1, b1 = (m子.group('a1').lower(), m子.group('b1').lower())
            a2, b2 = (m子.group('a2').lower(), m子.group('b2').lower())
            aa = m問子.group('aa').lower()
            oa = _詞幹(m問子.group('oa'))
            ka = _詞幹(m問子.group('ka'))
            if a1 == b1 and a2 == b2 and (_詞幹(m子.group('k1')) == _詞幹(m子.group('m1'))) and (_詞幹(m子.group('k2')) == _詞幹(m子.group('m2'))):
                if aa == a1 and oa == _詞幹(m子.group('o1')) and (ka == _詞幹(m子.group('k1'))):
                    return {'型': '乘二', 'a': m子.group('c1'), 'b': m子.group('p1')}
                if aa == a2 and oa == _詞幹(m子.group('o2')) and (ka == _詞幹(m子.group('k2'))):
                    return {'型': '乘二', 'a': m子.group('c2'), 'b': m子.group('p2')}
        m偏 = 正['直接多於少於'].match(身[0])
        m問人 = 正['問人現有'].match(問)
        if m偏 and m問人:
            if m偏.group('p1').lower() == m問人.group('pa').lower() and _詞幹(m偏.group('o1')) == _詞幹(m問人.group('oa')):
                if m偏.group('op').lower() in 規['加詞']:
                    return {'型': '加二', 'a': m偏.group('b1'), 'b': m偏.group('d1')}
                return {'型': '減二', '總': m偏.group('b1'), '減': m偏.group('d1')}
        m均 = 正['均值句'].match(身[0])
        m總 = 正['問總和'].match(問)
        if m均 and m總:
            n2 = m總.group('n2')
            if n2 and n2 != m均.group('n1'):
                return None
            return {'型': '乘二', 'a': m均.group('n1'), 'b': m均.group('v1')}
    if len(身) == 2:
        m處 = 正['處所有物句'].match(身[0])
        m雙 = 正['雙日並失句'].match(身[1])
        m剩 = 正['問剩餘物'].match(問)
        if m處 and m雙 and m剩:
            o1 = _詞幹(m處.group('o1'))
            if o1 == _詞幹(m雙.group('o2')) == _詞幹(m雙.group('o3')) == _詞幹(m剩.group('oa')):
                return {'型': '雙減餘', '總': m處.group('q0'), '減1': m雙.group('q1'), '減2': m雙.group('q2')}
    return None

def 複事句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    模 = _解析整題(_取原句列(讀者, 規), 規)
    if not 模:
        return '複事句：非複合事件或均值題'
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 複事問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    模 = _解析整題(_取原句列(讀者, 規), 規)
    if not 模:
        return '複事問：非複合事件或均值題'
    _補全數格(讀者, 規)
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        未接.clear()
    簿 = 讀者.簿
    拍 = getattr(讀者, 't', 0)
    簿.事實.clear()
    簿.量名.clear()
    簿.行角色.clear()
    數號 = 簿.物號('數')
    簿.物註[數號] = '可分'
    型 = 模['型']
    if 型 == '加二':
        a格, b格, 答格 = (簿.新量名('q'), 簿.新量名('q'), 簿.新量名('q'))
        簿.量名[a格], 簿.量名[b格], 簿.量名[答格] = (Fraction(模['a']), Fraction(模['b']), None)
        簿.事實.append(('加總', 'S0.1', 拍, 答格, [a格, b格]))
        簿.行角色['S0.1'] = '合成守恆：目標量 = 基準量 + 增量'
        簿.問 = 答格
        return None
    if 型 == '減二':
        總格, 減格, 答格 = (簿.新量名('q'), 簿.新量名('q'), 簿.新量名('q'))
        簿.量名[總格], 簿.量名[減格], 簿.量名[答格] = (Fraction(模['總']), Fraction(模['減']), None)
        簿.事實.append(('加總', 'S0.1', 拍, 總格, [減格, 答格]))
        簿.行角色['S0.1'] = '減損守恆：基準量 = 減少量 + 目標量'
        簿.問 = 答格
        return None
    if 型 == '雙減餘':
        總格, 減1格, 減2格, 答格 = (簿.新量名('q'), 簿.新量名('q'), 簿.新量名('q'), 簿.新量名('q'))
        簿.量名[總格], 簿.量名[減1格], 簿.量名[減2格], 簿.量名[答格] = (Fraction(模['總']), Fraction(模['減1']), Fraction(模['減2']), None)
        簿.事實.append(('加總', 'S0.1', 拍, 總格, [減1格, 減2格, 答格]))
        簿.行角色['S0.1'] = '雙次損耗守恆：起始量 = 損失1 + 損失2 + 剩餘量'
        簿.問 = 答格
        return None
    if 型 == '乘二':
        a格, b格, 答格 = (簿.新量名('q'), 簿.新量名('q'), 簿.新量名('q'))
        簿.量名[a格], 簿.量名[b格], 簿.量名[答格] = (Fraction(模['a']), Fraction(模['b']), None)
        簿.事實.append(('比較', 'S0.1', 拍, 答格, a格, 數號, '倍', b格))
        簿.行角色['S0.1'] = '倍積關係：總量 = 份數 × 每份量'
        簿.問 = 答格
        return None
    if 型 == '每失加額':
        容格, 每格, 每失格, 每餘格 = (簿.新量名('q'), 簿.新量名('q'), 簿.新量名('q'), 簿.新量名('q'))
        中總格, 額失格, 答格 = (簿.新量名('q'), 簿.新量名('q'), 簿.新量名('q'))
        簿.量名[容格] = Fraction(模['容數'])
        簿.量名[每格] = Fraction(模['每量'])
        簿.量名[每失格] = Fraction(模['每失'])
        簿.量名[每餘格] = None
        簿.量名[中總格] = None
        簿.量名[額失格] = Fraction(模['額失'])
        簿.量名[答格] = None
        簿.事實.append(('加總', 'S0.1', 拍, 每格, [每失格, 每餘格]))
        簿.行角色['S0.1'] = '單容器餘量：每容原量 = 每容移出 + 每容餘量'
        簿.事實.append(('比較', 'S0.2', 拍, 中總格, 容格, 數號, '倍', 每餘格))
        簿.行角色['S0.2'] = '每容餘量加總：階段總量 = 容器數 × 每容餘量'
        簿.事實.append(('加總', 'S0.3', 拍, 中總格, [額失格, 答格]))
        簿.行角色['S0.3'] = '額外損耗守恆：階段總量 = 額外損耗 + 最終剩餘'
        簿.問 = 答格
        return None
    if 型 == '直留':
        零格, 值格, 答格 = (簿.新量名('q'), 簿.新量名('q'), 簿.新量名('q'))
        簿.量名[零格], 簿.量名[值格], 簿.量名[答格] = (Fraction(0), Fraction(模['值']), None)
        簿.事實.append(('加總', 'S0.1', 拍, 答格, [值格, 零格]))
        簿.行角色['S0.1'] = '直接留存量：現有量 = 未給出留存量'
        簿.問 = 答格
        return None
    return '複事問：未匹配'
