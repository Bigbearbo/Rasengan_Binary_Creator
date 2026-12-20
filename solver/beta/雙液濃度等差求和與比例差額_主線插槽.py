# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_檔 = '雙液濃度等差求和與比例差額_主線插槽.jsonl'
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
        簿.數格[i, 起] = {'格': g, '值': 值, '文': 文, '主': '', '物': '數', '角色': '濃等比'}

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
    容表 = 規['容量歸一']
    if 規['濃混問'].search(原文):
        m = 規['濃混句1'].search(原文)
        if m:
            u1 = 容表.get(m.group(2).lower())
            u2 = 容表.get(m.group(5).lower())
            if u1 and u1 == u2:
                return ('濃混', (Fraction(m.group(1)), Fraction(m.group(3)), Fraction(m.group(4)), Fraction(m.group(6))))
    mq = 規['等差和問'].search(原文)
    if mq:
        m = 規['等差和句1'].search(原文)
        if m:
            d_str = m.group(2) or m.group(3)
            if d_str:
                return ('等差和', (Fraction(m.group(1)), Fraction(d_str), Fraction(mq.group(1))))
    if 規['加權問'].search(原文):
        for 名 in ('加權句1', '加權句2'):
            m = 規[名].search(原文)
            if m:
                return ('加權', (Fraction(m.group(1)), Fraction(m.group(2)), Fraction(m.group(3)), Fraction(m.group(4))))
    if 規['比差問'].search(原文):
        m = 規['比差句1'].search(原文)
        if m:
            tot = m.group(1) or m.group(4)
            r1 = m.group(2) or m.group(5)
            r2 = m.group(3) or m.group(6)
            if tot and r1 and r2:
                return ('比差', (Fraction(tot), Fraction(r1), Fraction(r2)))
    mq = 規['大小箱問'].search(原文)
    if mq:
        m = 規['大小箱句1'].search(原文)
        if m:
            return ('大小箱', (Fraction(m.group(1)), Fraction(m.group(2)), Fraction(mq.group(1)), Fraction(mq.group(2))))
    return None

def 濃等比句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載()
    配 = _配整題(_取全文(讀者), 規)
    if not 配:
        return '濃等比句：不符'
    _清帳(讀者)
    _登數(讀者.簿, i, s)
    return None

def 濃等比問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載()
    配 = _配整題(_取全文(讀者), 規)
    if not 配:
        return '濃等比問：無資料'
    型, 參 = 配
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or [])[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登數(簿, idx, s)
    _清帳(讀者)
    數號 = 簿.物號('數')
    if 型 == '濃混':
        v1, c1, v2, c2 = 參
        簿.物註[數號] = '可分'
        gv1, gc1, gv2, gc2 = (_常(簿, v1), _常(簿, c1), _常(簿, v2), _常(簿, c2))
        s1, s2, 總溶, 總液, 答 = (_未(簿), _未(簿), _未(簿), _未(簿), _未(簿))
        _加倍(簿, 數號, s1, gv1, gc1, '液一溶質')
        _加倍(簿, 數號, s2, gv2, gc2, '液二溶質')
        _加和(簿, 總溶, [s1, s2], '總溶質')
        _加和(簿, 總液, [gv1, gv2], '總液體')
        _加倍(簿, 數號, 總溶, 總液, 答, '混合濃度')
        簿.問 = 答
        return None
    if 型 == '等差和':
        a1, d, n = 參
        簿.物註[數號] = '可分'
        ga1, gd, gn = (_常(簿, a1), _常(簿, d), _常(簿, n))
        常1, 常2 = (_常(簿, Fraction(1)), _常(簿, Fraction(2)))
        n減1, 總增, 末項, 首末, 二倍, 答 = (_未(簿), _未(簿), _未(簿), _未(簿), _未(簿), _未(簿))
        _加和(簿, gn, [常1, n減1], '間隔數')
        _加倍(簿, 數號, 總增, n減1, gd, '總增幅')
        _加和(簿, 末項, [ga1, 總增], '末項')
        _加和(簿, 首末, [ga1, 末項], '首末和')
        _加倍(簿, 數號, 二倍, 首末, gn, '二倍等差和')
        _加倍(簿, 數號, 二倍, 答, 常2, '等差總和')
        簿.問 = 答
        return None
    if 型 == '加權':
        n1, a1, n2, a2 = 參
        簿.物註[數號] = '可分'
        gn1, ga1, gn2, ga2 = (_常(簿, n1), _常(簿, a1), _常(簿, n2), _常(簿, a2))
        t1, t2, 總分, 總人, 答 = (_未(簿), _未(簿), _未(簿), _未(簿), _未(簿))
        _加倍(簿, 數號, t1, gn1, ga1, '組一總分')
        _加倍(簿, 數號, t2, gn2, ga2, '組二總分')
        _加和(簿, 總分, [t1, t2], '兩組總分')
        _加和(簿, 總人, [gn1, gn2], '兩組總人數')
        _加倍(簿, 數號, 總分, 總人, 答, '合併平均')
        簿.問 = 答
        return None
    if 型 == '比差':
        tot, r1, r2 = 參
        gt, gr1, gr2 = (_常(簿, tot), _常(簿, r1), _常(簿, r2))
        總份, 份值, 甲, 乙, 答 = (_未(簿), _未(簿), _未(簿), _未(簿), _未(簿))
        _加和(簿, 總份, [gr1, gr2], '比例總份')
        _加倍(簿, 數號, gt, 份值, 總份, '每份量')
        _加倍(簿, 數號, 甲, 份值, gr1, '甲群量')
        _加倍(簿, 數號, 乙, 份值, gr2, '乙群量')
        大, 小 = (甲, 乙) if r1 >= r2 else (乙, 甲)
        _加和(簿, 大, [小, 答], '兩群差額')
        簿.問 = 答
        return None
    if 型 == '大小箱':
        c1, c2, n1, n2 = 參
        gc1, gc2, gn1, gn2 = (_常(簿, c1), _常(簿, c2), _常(簿, n1), _常(簿, n2))
        大總, 小總, 答 = (_未(簿), _未(簿), _未(簿))
        _加倍(簿, 數號, 大總, gn1, gc1, '大箱總量')
        _加倍(簿, 數號, 小總, gn2, gc2, '小箱總量')
        _加和(簿, 答, [大總, 小總], '大小箱合計')
        簿.問 = 答
        return None
    return '濃等比問：未知型別'
