# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_檔 = '幾何畢氏體積與統計順序_主線插槽.jsonl'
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
            elif '表' in d:
                表[d['名']] = d['表']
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
        簿.數格[i, 起] = {'格': g, '值': 值, '文': 文, '主': '', '物': '數', '角色': '幾畢統'}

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
    單表 = 規['單位歸一']
    if 規['畢氏問'].search(原文):
        for 名 in ('畢氏句1', '畢氏句2', '畢氏句3'):
            m = 規[名].search(原文)
            if m:
                u1 = 單表.get(m.group(2).lower())
                u2 = 單表.get(m.group(4).lower())
                if u1 and u1 == u2:
                    return ('畢氏', (Fraction(m.group(1)), Fraction(m.group(3))))
    if 規['中位問'].search(原文):
        m = 規['中位句1'].search(原文)
        if m:
            return ('中位', (Fraction(m.group(1)), Fraction(m.group(2)), Fraction(m.group(3))))
    if 規['極差問'].search(原文):
        m = 規['極差句1'].search(原文)
        if m:
            return ('極差', (Fraction(m.group(1)), Fraction(m.group(2)), Fraction(m.group(3)), Fraction(m.group(4))))
    if 規['體積問'].search(原文):
        m = 規['體積句1'].search(原文)
        if m:
            u1 = 單表.get(m.group(2).lower())
            u2 = 單表.get(m.group(4).lower())
            u3 = 單表.get(m.group(6).lower())
            if u1 and u1 == u2 == u3:
                return ('體積', (Fraction(m.group(1)), Fraction(m.group(3)), Fraction(m.group(5))))
    if 規['鋪磚問'].search(原文):
        m1 = 規['鋪磚句1'].search(原文)
        m2 = 規['鋪磚磚1'].search(原文)
        if m1 and m2:
            u1 = 單表.get(m1.group(2).lower())
            u2 = 單表.get(m1.group(4).lower())
            a_str = m2.group(1) or m2.group(3)
            u3 = 單表.get((m2.group(2) or m2.group(4)).lower())
            if u1 and u1 == u2 == u3 and a_str:
                return ('鋪磚', (Fraction(m1.group(1)), Fraction(m1.group(3)), Fraction(a_str)))
    return None

def 幾畢統句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載()
    配 = _配整題(_取全文(讀者), 規)
    if not 配:
        return '幾畢統句：不符'
    _清帳(讀者)
    _登數(讀者.簿, i, s)
    return None

def 幾畢統問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載()
    配 = _配整題(_取全文(讀者), 規)
    if not 配:
        return '幾畢統問：無資料'
    型, 參 = 配
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or [])[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登數(簿, idx, s)
    _清帳(讀者)
    數號 = 簿.物號('數')
    if 型 == '畢氏':
        a, b = 參
        簿.物註[數號] = '可分'
        ga, gb = (_常(簿, a), _常(簿, b))
        ga2, gb2, gc2, 答 = (_未(簿), _未(簿), _未(簿), _未(簿))
        _加倍(簿, 數號, ga2, ga, ga, '甲股平方')
        _加倍(簿, 數號, gb2, gb, gb, '乙股平方')
        _加和(簿, gc2, [ga2, gb2], '斜邊平方和')
        _加倍(簿, 數號, gc2, 答, 答, '斜邊開方')
        簿.問 = 答
        return None
    if 型 == '中位':
        v1, v2, v3 = 參
        簿.物註[數號] = '可分'
        中值 = sorted([v1, v2, v3])[1]
        中格 = _常(簿, 中值)
        零 = _常(簿, Fraction(0))
        答 = _未(簿)
        _加和(簿, 答, [中格, 零], '三數中位數')
        簿.問 = 答
        return None
    if 型 == '極差':
        v1, v2, v3, v4 = 參
        簿.物註[數號] = '可分'
        排 = sorted([v1, v2, v3, v4])
        小格, 大格 = (_常(簿, 排[0]), _常(簿, 排[-1]))
        答 = _未(簿)
        _加和(簿, 大格, [小格, 答], '四數極差')
        簿.問 = 答
        return None
    if 型 == '體積':
        l, w, h = 參
        簿.物註[數號] = '可分'
        gl, gw, gh = (_常(簿, l), _常(簿, w), _常(簿, h))
        底, 答 = (_未(簿), _未(簿))
        _加倍(簿, 數號, 底, gl, gw, '長方體底面積')
        _加倍(簿, 數號, 答, 底, gh, '長方體體積')
        簿.問 = 答
        return None
    if 型 == '鋪磚':
        l, w, a = 參
        gl, gw, ga = (_常(簿, l), _常(簿, w), _常(簿, a))
        面, 答 = (_未(簿), _未(簿))
        _加倍(簿, 數號, 面, gl, gw, '地板面積')
        _加倍(簿, 數號, 面, ga, 答, '鋪磚塊數')
        簿.問 = 答
        return None
    return '幾畢統問：未知型別'
