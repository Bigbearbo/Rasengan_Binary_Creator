# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_檔 = '聯立門票階梯時數與容量餘數_主線插槽.jsonl'
_快: Optional[Dict[str, Any]] = None

def _找(檔名: str) -> Optional[Path]:
    根 = Path(__file__).resolve().parent
    for 候 in (根 / 檔名, 根 / '英文階梯' / '概念表_分' / 檔名):
        if 候.is_file():
            return 候
    for 上 in 根.parents:
        p = 上 / '英文階梯' / '概念表_分' / 檔名
        if p.is_file():
            return p
    return None

def _載() -> Dict[str, Any]:
    global _快
    if _快 is not None:
        return _快
    徑 = _找(_檔)
    if 徑 is None:
        raise FileNotFoundError(_檔)
    表: Dict[str, Any] = {}
    with 徑.open('r', encoding='utf-8') as f:
        for 行 in f:
            行 = 行.strip()
            if not 行:
                continue
            d = json.loads(行)
            if '式' in d:
                表[d['名']] = re.compile(d['式'])
    _快 = 表
    return 表

def _取全文(讀者: Any) -> str:
    原文 = getattr(讀者, '原文', '') or ''
    if 原文.strip():
        return 原文.strip()
    句們 = getattr(讀者, '句們', None) or []
    return ' '.join((x.strip() for x in 句們 if x and x.strip()))

def _登數(簿: Any, i: int, s: str) -> None:
    import 每句出事實 as M
    for k in list(簿.數格.keys()):
        if isinstance(k, tuple) and len(k) == 2 and (k[0] == i):
            del 簿.數格[k]
    for _項目 in M._數們(s):
        起, 迄, 值, 文 = (_項目[0], _項目[1], _項目[2], _項目[3])
        g = 簿.新量名('n')
        簿.量名[g] = 值
        簿.數格[i, 起] = {'格': g, '值': 值, '文': 文, '主': '', '物': '數', '角色': '聯階容'}

def _清帳(讀者: Any) -> None:
    簿 = 讀者.簿
    簿.事實.clear()
    簿.行角色.clear()
    for 欄 in ('帳', '各主物', '物格', '現格', '容器', '率表', '人', '主', '物', '人別名', '主別名', '物別名'):
        v = getattr(簿, 欄, None)
        if isinstance(v, (dict, list, set)):
            v.clear()
    if hasattr(讀者, '未接') and isinstance(讀者.未接, set):
        讀者.未接.clear()

def _常(簿: Any, 值: Fraction) -> str:
    g = 簿.新量名('c')
    簿.量名[g] = 值
    return g

def _未(簿: Any) -> str:
    g = 簿.新量名('q')
    簿.量名[g] = None
    return g

def _加和(簿: Any, 總: str, 項們: List[str], 角色: str) -> None:
    序 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 序, 0, 總, 項們))
    簿.行角色[序] = 角色

def _加倍(簿: Any, 數號: str, 左: str, 右: str, 倍格: str, 角色: str) -> None:
    序 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 序, 0, 左, 右, 數號, '倍', 倍格))
    簿.行角色[序] = 角色

def _配整題(原文: str, 規: Dict[str, Any]) -> Optional[Tuple[str, Tuple[Any, ...]]]:
    if not 原文 or 規['模糊詞'].search(原文):
        return None
    m_p = 規['門票價'].search(原文)
    m_t = 規['門票總'].search(原文)
    if m_p and m_t:
        if 規['門票問成'].search(原文):
            return ('門票成', (Fraction(m_p.group(1)), Fraction(m_p.group(2)), Fraction(m_t.group(1)), Fraction(m_t.group(2))))
        if 規['門票問童'].search(原文):
            return ('門票童', (Fraction(m_p.group(1)), Fraction(m_p.group(2)), Fraction(m_t.group(1)), Fraction(m_t.group(2))))
    if 規['基費問'].search(原文):
        m_b = 規['基費句'].search(原文) or 規['基費句2'].search(原文)
        m_tot = 規['基費總'].search(原文)
        if m_b and m_tot:
            return ('基費時', (Fraction(m_b.group(1)), Fraction(m_b.group(2)), Fraction(m_tot.group(1))))
    if 規['尺分問'].search(原文):
        m = 規['尺分句1'].search(原文)
        if m:
            return ('尺分和', (Fraction(m.group(1)), Fraction(m.group(2))))
    if 規['升毫分問'].search(原文):
        m = 規['升毫分句'].search(原文)
        if m:
            return ('升毫分', (Fraction(m.group(1)), Fraction(m.group(2))))
    if 規['升毫和問'].search(原文):
        m = 規['升毫句1'].search(原文)
        if m:
            return ('升毫和', (Fraction(m.group(1)), Fraction(m.group(2))))
    if 規['餘包問'].search(原文):
        m = 規['餘包句1'].search(原文)
        if m:
            k_str = m.group(2) or m.group(3) or m.group(4)
            if k_str:
                return ('餘包', (Fraction(m.group(1)), Fraction(k_str)))
    if 規['進箱問'].search(原文) and len(re.findall('\\d+(?:\\.\\d+)?', 原文)) == 2:
        m = 規['進箱句1'].search(原文)
        if m and Fraction(m.group(1)) > 0:
            return ('進箱', (Fraction(m.group(2)), Fraction(m.group(1))))
        m = 規['進箱句2'].search(原文)
        if m and Fraction(m.group(2)) > 0:
            return ('進箱', (Fraction(m.group(1)), Fraction(m.group(2))))
    if 規['斤克減問'].search(原文) and len(re.findall('\\d+(?:\\.\\d+)?', 原文)) == 2:
        m = 規['斤克減句'].search(原文) or 規['斤克減被動'].search(原文)
        if m:
            return ('斤克減', (Fraction(m.group(1)), Fraction(m.group(2))))
    if 規['工休問'].search(原文):
        m_r = 規['工休率'].search(原文)
        m_d = 規['工休期'].search(原文)
        if m_r and m_d:
            return ('工休', (Fraction(m_r.group(1)), Fraction(m_d.group(1)), Fraction(m_d.group(2))))
    return None

def 聯階容句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載()
    配 = _配整題(_取全文(讀者), 規)
    if not 配:
        return '聯階容句：不符'
    _清帳(讀者)
    _登數(讀者.簿, i, s)
    return None

def 聯階容問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載()
    配 = _配整題(_取全文(讀者), 規)
    if not 配:
        return '聯階容問：無資料'
    型, 參 = 配
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or [])[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登數(簿, idx, s)
    _清帳(讀者)
    數號 = 簿.物號('數')
    if 型 in ('門票成', '門票童'):
        p1, p2, tot, rev = 參
        gp1, gp2, gt, gr = (_常(簿, p1), _常(簿, p2), _常(簿, tot), _常(簿, rev))
        成數, 童數, 成總, 童總 = (_未(簿), _未(簿), _未(簿), _未(簿))
        _加和(簿, gt, [成數, 童數], '總張數')
        _加倍(簿, 數號, 成總, 成數, gp1, '成人票總額')
        _加倍(簿, 數號, 童總, 童數, gp2, '兒童票總額')
        _加和(簿, gr, [成總, 童總], '總票款')
        簿.問 = 成數 if 型 == '門票成' else 童數
        return None
    if 型 == '基費時':
        base, rate, tot = 參
        簿.物註[數號] = '可分'
        gb, gr, gt = (_常(簿, base), _常(簿, rate), _常(簿, tot))
        變費, 答 = (_未(簿), _未(簿))
        _加和(簿, gt, [gb, 變費], '總帳單')
        _加倍(簿, 數號, 變費, 答, gr, '時數費')
        簿.問 = 答
        return None
    if 型 == '尺分和':
        m_val, cm_val = 參
        簿.物註[數號] = '可分'
        gm, gcm, 百 = (_常(簿, m_val), _常(簿, cm_val), _常(簿, Fraction(100)))
        轉, 答 = (_未(簿), _未(簿))
        _加倍(簿, 數號, 轉, gm, 百, '公尺轉公分')
        _加和(簿, 答, [轉, gcm], '總長度公分')
        簿.問 = 答
        return None
    if 型 == '升毫和':
        l_val, ml_val = 參
        簿.物註[數號] = '可分'
        gl, gml, 千 = (_常(簿, l_val), _常(簿, ml_val), _常(簿, Fraction(1000)))
        轉, 答 = (_未(簿), _未(簿))
        _加倍(簿, 數號, 轉, gl, 千, '公升轉毫升')
        _加和(簿, 答, [轉, gml], '總容量毫升')
        簿.問 = 答
        return None
    if 型 == '升毫分':
        l_val, cup_val = 參
        gl, gc, 千 = (_常(簿, l_val), _常(簿, cup_val), _常(簿, Fraction(1000)))
        轉, 答 = (_未(簿), _未(簿))
        _加倍(簿, 數號, 轉, gl, 千, '公升轉毫升')
        _加倍(簿, 數號, 轉, gc, 答, '可裝杯數')
        簿.問 = 答
        return None
    if 型 == '餘包':
        tot, per = 參
        gt, gp = (_常(簿, tot), _常(簿, per))
        商, 餘, 進 = (_未(簿), _未(簿), _未(簿))
        序 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('整除', 序, 0, gt, gp, 商, 餘, 進, False))
        簿.行角色[序] = '滿箱餘數'
        簿.問 = 餘
        return None
    if 型 == '進箱':
        tot, per = 參
        gt, gp = (_常(簿, tot), _常(簿, per))
        商, 餘, 進 = (_未(簿), _未(簿), _未(簿))
        序 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('整除', 序, 0, gt, gp, 商, 餘, 進, False))
        簿.行角色[序] = '進位箱數'
        簿.問 = 進
        return None
    if 型 == '斤克減':
        kg_val, g_val = 參
        簿.物註[數號] = '可分'
        gkg, gg, 千 = (_常(簿, kg_val), _常(簿, g_val), _常(簿, Fraction(1000)))
        轉, 答 = (_未(簿), _未(簿))
        _加倍(簿, 數號, 轉, gkg, 千, '公斤轉公克')
        _加和(簿, 轉, [答, gg], '剩餘公克數')
        簿.問 = 答
        return None
    if 型 == '工休':
        rate, days, off = 參
        gr, gd, go = (_常(簿, rate), _常(簿, days), _常(簿, off))
        實工, 答 = (_未(簿), _未(簿))
        _加和(簿, gd, [實工, go], '實際工作天數')
        _加倍(簿, 數號, 答, 實工, gr, '工作總產出')
        簿.問 = 答
        return None
    return '聯階容問：未知型別'
