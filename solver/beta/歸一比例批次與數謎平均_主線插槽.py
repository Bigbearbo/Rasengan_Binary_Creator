# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_檔 = '歸一比例批次與數謎平均_主線插槽.jsonl'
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
        簿.數格[i, 起] = {'格': g, '值': 值, '文': 文, '主': '', '物': '數', '角色': '歸批謎'}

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
    m_u = 規['歸一單價句'].search(原文)
    m_uq = 規['歸一單價問'].search(原文)
    if m_u and m_uq:
        n1 = Fraction(m_u.group(1))
        if n1 > 0:
            return ('歸一正比', (Fraction(m_u.group(3)), n1, Fraction(m_uq.group(1))))
    m_r = 規['速率歸一句'].search(原文)
    m_rq = 規['速率歸一問'].search(原文)
    if m_r and m_rq:
        t1 = Fraction(m_r.group(2))
        if t1 > 0:
            return ('歸一正比', (Fraction(m_r.group(1)), t1, Fraction(m_rq.group(1))))
    m_s = 規['比例縮放句'].search(原文)
    m_sq = 規['比例縮放問'].search(原文)
    if m_s and m_sq:
        b1 = Fraction(m_s.group(2))
        if b1 > 0:
            return ('歸一正比', (Fraction(m_s.group(1)), b1, Fraction(m_sq.group(1))))
    m_b = 規['週期批次句'].search(原文)
    m_bq = 規['週期批次問'].search(原文)
    if m_b and m_bq:
        per = Fraction(m_b.group(2))
        if per > 0:
            return ('歸一正比', (Fraction(m_b.group(1)), per, Fraction(m_bq.group(1))))
    m_p = 規['數謎句'].search(原文)
    if m_p and 規['數謎問'].search(原文):
        k = Fraction(m_p.group(1))
        b = Fraction(m_p.group(2))
        is_sub = bool(規['數謎減詞'].search(m_p.group(3)))
        res = Fraction(m_p.group(4))
        if k > 0:
            return ('數謎兩步', (k, b, is_sub, res))
    m_a = 規['平均求總句'].search(原文)
    m_aq = 規['平均求總問'].search(原文)
    if m_a and m_aq:
        n1, n2 = (Fraction(m_a.group(1)), Fraction(m_aq.group(1)))
        if n1 == n2 and n1 > 0:
            return ('平均求總', (n1, Fraction(m_a.group(2))))
    m_c = 規['容量滿度句'].search(原文)
    if m_c and 規['容量補滿問'].search(原文):
        cap = Fraction(m_c.group(1))
        num, den = (Fraction(m_c.group(2)), Fraction(m_c.group(3)))
        if den > 0 and num <= den:
            return ('容量餘空', (cap, num, den))
    return None

def 歸批謎句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載()
    原文 = _取全文(讀者)
    if _配整題(原文, 規) is None:
        return '歸批謎句：非本模組題型'
    _清帳(讀者)
    _登數(讀者.簿, i, s)
    if hasattr(讀者, '未接') and isinstance(讀者.未接, set):
        讀者.未接.add('__歸批謎__')
    return None

def 歸批謎問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載()
    原文 = _取全文(讀者)
    配 = _配整題(原文, 規)
    if 配 is None:
        return '歸批謎問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or [])[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登數(簿, idx, s)
    _清帳(讀者)
    數號 = 簿.物號('數')
    型, 參 = 配
    if 型 == '歸一正比':
        總1, 底1, 底2 = 參
        簿.物註[數號] = '可分'
        g單 = _未(簿)
        答 = _未(簿)
        _加倍(簿, 數號, _常(簿, 總1), _常(簿, 底1), g單, '單位率')
        _加倍(簿, 數號, 答, g單, _常(簿, 底2), '目標總量')
        簿.問 = 答
        return None
    if 型 == '數謎兩步':
        k, b, is_sub, res = 參
        g乘 = _未(簿)
        答 = _未(簿)
        _加倍(簿, 數號, g乘, 答, _常(簿, k), '倍數項')
        if is_sub:
            _加和(簿, g乘, [_常(簿, b), _常(簿, res)], '減後結果')
        else:
            _加和(簿, _常(簿, res), [g乘, _常(簿, b)], '加後結果')
        簿.問 = 答
        return None
    if 型 == '平均求總':
        n, avg = 參
        答 = _未(簿)
        _加倍(簿, 數號, 答, _常(簿, n), _常(簿, avg), '平均總和')
        簿.問 = 答
        return None
    if 型 == '容量餘空':
        cap, num, den = 參
        簿.物註[數號] = '可分'
        g份 = _未(簿)
        g現 = _未(簿)
        答 = _未(簿)
        _加倍(簿, 數號, _常(簿, cap), _常(簿, den), g份, '每份容量')
        _加倍(簿, 數號, g現, g份, _常(簿, num), '現有容量')
        _加和(簿, _常(簿, cap), [g現, 答], '尚需補滿')
        簿.問 = 答
        return None
    return '歸批謎問：未支援型'
