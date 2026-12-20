# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_檔 = '幾何統計濃度與被動逆推補充_主線插槽.jsonl'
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
        簿.數格[i, 起] = {'格': g, '值': 值, '文': 文, '主': '', '物': '數', '角色': '幾統濃'}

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
    m_py = 規['畢氏句'].search(原文)
    if m_py and 規['畢氏問'].search(原文):
        return ('畢氏斜邊', (Fraction(m_py.group(1)), Fraction(m_py.group(2))))
    m_md = 規['中位數三句'].search(原文)
    if m_md and 規['中位數問'].search(原文):
        數們 = sorted([Fraction(m_md.group(1)), Fraction(m_md.group(2)), Fraction(m_md.group(3))])
        return ('中位數', (數們[1],))
    m_rg = 規['極差四句'].search(原文)
    if m_rg and 規['極差問'].search(原文):
        數們 = [Fraction(m_rg.group(i)) for i in (1, 2, 3, 4)]
        return ('極差', (max(數們), min(數們)))
    m_mx = 規['雙液混合句'].search(原文)
    if m_mx and 規['雙液混合問'].search(原文):
        v1, p1 = (Fraction(m_mx.group(1)), Fraction(m_mx.group(2)))
        v2, p2 = (Fraction(m_mx.group(3)), Fraction(m_mx.group(4)))
        if v1 > 0 and v2 > 0 and (0 <= p1 <= 100) and (0 <= p2 <= 100):
            return ('雙液混合', (v1, p1, v2, p2))
    m_dl = 規['純水稀釋句'].search(原文)
    if m_dl and 規['純水稀釋問'].search(原文):
        vw, v0, p0 = (Fraction(m_dl.group(1)), Fraction(m_dl.group(2)), Fraction(m_dl.group(3)))
        if vw >= 0 and v0 > 0 and (0 <= p0 <= 100):
            return ('純水稀釋', (vw, v0, p0))
    m_pi = 規['被動連失初'].search(原文)
    m_ps = 規['被動連失步'].search(原文)
    m_pq = 規['被動連失問'].search(原文)
    if m_pi and m_ps and m_pq:
        w0 = m_pi.group(2).lower()
        if m_ps.group(2).lower() == w0 and m_ps.group(4).lower() == w0 and (m_pq.group(1).lower() == w0):
            return ('被動連失', (Fraction(m_pi.group(1)), Fraction(m_ps.group(1)), Fraction(m_ps.group(3))))
    m_rv = 規['逆推失去剩餘句'].search(原文)
    m_rq = 規['逆推原問'].search(原文)
    if m_rv and m_rq:
        w0 = m_rv.group(1).lower()
        if m_rv.group(3).lower() == w0 and m_rv.group(5).lower() == w0 and (m_rq.group(1).lower() == w0):
            return ('逆推原有', (Fraction(m_rv.group(2)), Fraction(m_rv.group(4))))
    m_rc = 規['關係子句轉出'].search(原文)
    m_rcq = 規['關係子句問'].search(原文)
    if m_rc and m_rcq:
        甲, 初, 物, 轉, 乙 = (m_rc.group(1).lower(), Fraction(m_rc.group(2)), m_rc.group(3).lower(), Fraction(m_rc.group(4)), m_rc.group(5).lower())
        if m_rcq.group(1).lower() == 物 and m_rcq.group(2).lower() == 甲:
            return ('關係轉出', (初, 轉))
    return None

def 幾統濃句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載()
    原文 = _取全文(讀者)
    if _配整題(原文, 規) is None:
        return '幾統濃句：非本模組題型'
    _清帳(讀者)
    _登數(讀者.簿, i, s)
    if hasattr(讀者, '未接') and isinstance(讀者.未接, set):
        讀者.未接.add('__幾統濃__')
    return None

def 幾統濃問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載()
    原文 = _取全文(讀者)
    配 = _配整題(原文, 規)
    if 配 is None:
        return '幾統濃問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or [])[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登數(簿, idx, s)
    _清帳(讀者)
    數號 = 簿.物號('數')
    型, 參 = 配
    if 型 == '畢氏斜邊':
        a, b = 參
        ga2 = _未(簿)
        gb2 = _未(簿)
        gc2 = _未(簿)
        答 = _未(簿)
        _加倍(簿, 數號, ga2, _常(簿, a), _常(簿, a), '股一平方')
        _加倍(簿, 數號, gb2, _常(簿, b), _常(簿, b), '股二平方')
        _加和(簿, gc2, [ga2, gb2], '斜邊平方')
        _加倍(簿, 數號, gc2, 答, 答, '斜邊開方')
        簿.問 = 答
        return None
    if 型 == '中位數':
        mid, = 參
        簿.問 = _常(簿, mid)
        return None
    if 型 == '極差':
        大, 小 = 參
        答 = _未(簿)
        _加和(簿, _常(簿, 大), [_常(簿, 小), 答], '全距')
        簿.問 = 答
        return None
    if 型 == '雙液混合':
        v1, p1, v2, p2 = 參
        簿.物註[數號] = '可分'
        s1 = _未(簿)
        s2 = _未(簿)
        s總 = _未(簿)
        v總 = _未(簿)
        答 = _未(簿)
        _加倍(簿, 數號, s1, _常(簿, v1), _常(簿, p1), '甲溶質權')
        _加倍(簿, 數號, s2, _常(簿, v2), _常(簿, p2), '乙溶質權')
        _加和(簿, s總, [s1, s2], '總溶質權')
        _加和(簿, v總, [_常(簿, v1), _常(簿, v2)], '總體積')
        _加倍(簿, 數號, s總, v總, 答, '混合濃度')
        簿.問 = 答
        return None
    if 型 == '純水稀釋':
        vw, v0, p0 = 參
        簿.物註[數號] = '可分'
        s0 = _未(簿)
        v新 = _未(簿)
        答 = _未(簿)
        _加倍(簿, 數號, s0, _常(簿, v0), _常(簿, p0), '原溶質權')
        _加和(簿, v新, [_常(簿, v0), _常(簿, vw)], '稀釋後總體積')
        _加倍(簿, 數號, s0, v新, 答, '新濃度')
        簿.問 = 答
        return None
    if 型 == '被動連失':
        初, 失1, 失2 = 參
        答 = _未(簿)
        _加和(簿, _常(簿, 初), [_常(簿, 失1), _常(簿, 失2), 答], '連失餘量')
        簿.問 = 答
        return None
    if 型 == '逆推原有':
        取, 餘 = 參
        答 = _未(簿)
        _加和(簿, 答, [_常(簿, 取), _常(簿, 餘)], '原有量')
        簿.問 = 答
        return None
    if 型 == '關係轉出':
        初, 轉 = 參
        答 = _未(簿)
        _加和(簿, _常(簿, 初), [_常(簿, 轉), 答], '轉出餘量')
        簿.問 = 答
        return None
    return '幾統濃問：未支援型'
