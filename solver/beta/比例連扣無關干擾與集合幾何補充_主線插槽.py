# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_檔 = '比例連扣無關干擾與集合幾何補充_主線插槽.jsonl'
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
        簿.數格[i, 起] = {'格': g, '值': 值, '文': 文, '主': '', '物': '數', '角色': '比干集'}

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

def _詞正(s: str) -> str:
    return ' '.join(s.strip().lower().split())

def _配整題(原文: str, 規: Dict[str, Any]) -> Optional[Tuple[str, Tuple[Any, ...]]]:
    if not 原文 or 規['模糊詞'].search(原文):
        return None
    m_i = 規['比扣起始'].search(原文)
    m_d = 規['比扣雙扣'].search(原文)
    if m_i and m_d and 規['比扣剩問'].search(原文):
        p_str = m_d.group(1) or m_d.group(3)
        c_str = m_d.group(2) or m_d.group(4)
        p_val = Fraction(p_str)
        if 0 <= p_val <= 100:
            return ('比扣連減', (Fraction(m_i.group(1)), p_val, Fraction(c_str)))
    m_eo = 規['二選一句'].search(原文)
    m_tot = 規['總數句'].search(原文)
    m_part = 規['部分句'].search(原文)
    m_sq = 規['單項問'].search(原文)
    if m_eo and m_tot and m_part and m_sq:
        a, b = (_詞正(m_eo.group(1)), _詞正(m_eo.group(2)))
        pk = _詞正(m_part.group(2))
        qk = _詞正(m_sq.group(1))
        if {pk, qk} == {a, b} and pk != qk:
            return ('二選一補數', (Fraction(m_tot.group(1)), Fraction(m_part.group(1))))
    m_g2 = 規['兩組合計句'].search(原文)
    if m_g2 and 規['總數問'].search(原文):
        return ('兩組合計', (Fraction(m_g2.group(1)), Fraction(m_g2.group(2))))
    m_df = 規['差值問'].search(原文)
    if m_df:
        q1, q2 = (_詞正(m_df.group(1)), _詞正(m_df.group(2)))
        for m_pair in 規['兩項並存句'].finditer(原文):
            v1, k1 = (Fraction(m_pair.group(1)), _詞正(m_pair.group(2)))
            v2, k2 = (Fraction(m_pair.group(3)), _詞正(m_pair.group(4)))
            if {k1, k2} == {q1, q2}:
                大, 小 = (v1, v2) if v1 >= v2 else (v2, v1)
                return ('集合差', (大, 小))
    m_r = 規['長方句'].search(原文)
    m_s = 規['正方句'].search(原文)
    if m_r and m_s:
        if 規['面積差正先問'].search(原文):
            return ('方長差正先', (Fraction(m_s.group(1)), Fraction(m_r.group(1)), Fraction(m_r.group(2))))
        if 規['面積差長先問'].search(原文):
            return ('方長差長先', (Fraction(m_s.group(1)), Fraction(m_r.group(1)), Fraction(m_r.group(2))))
    m_eq = 規['等分總塊'].search(原文)
    m_f2 = 規['雙人分數取'].search(原文)
    if m_eq and m_f2 and 規['剩塊問'].search(原文):
        d1, d2 = (Fraction(m_f2.group(2)), Fraction(m_f2.group(4)))
        if d1 > 0 and d2 > 0:
            return ('雙人分塊', (Fraction(m_eq.group(1)), Fraction(m_f2.group(1)), d1, Fraction(m_f2.group(3)), d2))
    m_l2 = 規['連失兩步'].search(原文)
    if m_eq and m_l2 and 規['剩餘分數問'].search(原文):
        tot = Fraction(m_eq.group(1))
        if tot > 0:
            return ('連失分數', (tot, Fraction(m_l2.group(1)), Fraction(m_l2.group(2))))
    m_up = 規['單價句'].search(原文)
    m_py = 規['大鈔付多件'].search(原文)
    if m_up and m_py and 規['找零問'].search(原文):
        return ('大鈔找零', (Fraction(m_up.group(1)), Fraction(m_py.group(1)), Fraction(m_py.group(2))))
    return None

def 比干集句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載()
    原文 = _取全文(讀者)
    if _配整題(原文, 規) is None:
        return '比干集句：非本模組題型'
    _清帳(讀者)
    _登數(讀者.簿, i, s)
    if hasattr(讀者, '未接') and isinstance(讀者.未接, set):
        讀者.未接.add('__比干集__')
    return None

def 比干集問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載()
    原文 = _取全文(讀者)
    配 = _配整題(原文, 規)
    if 配 is None:
        return '比干集問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or [])[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登數(簿, idx, s)
    _清帳(讀者)
    數號 = 簿.物號('數')
    型, 參 = 配
    if 型 == '比扣連減':
        初, 百分, 定額 = 參
        g初 = _常(簿, 初)
        g積 = _未(簿)
        g扣一 = _未(簿)
        簿.物註[數號] = '可分'
        答 = _未(簿)
        _加倍(簿, 數號, g積, g初, _常(簿, 百分), '初始乘百分')
        _加倍(簿, 數號, g積, _常(簿, Fraction(100)), g扣一, '首扣量')
        _加和(簿, g初, [g扣一, _常(簿, 定額), 答], '連扣餘量')
        簿.問 = 答
        return None
    if 型 == '二選一補數':
        總, 分 = 參
        答 = _未(簿)
        _加和(簿, _常(簿, 總), [_常(簿, 分), 答], '補數')
        簿.問 = 答
        return None
    if 型 == '兩組合計':
        a, b = 參
        答 = _未(簿)
        _加和(簿, 答, [_常(簿, a), _常(簿, b)], '兩組合計')
        簿.問 = 答
        return None
    if 型 == '集合差':
        大, 小 = 參
        答 = _未(簿)
        _加和(簿, _常(簿, 大), [_常(簿, 小), 答], '集合差')
        簿.問 = 答
        return None
    if 型 in ('方長差正先', '方長差長先'):
        s, w, h = 參
        g正 = _未(簿)
        g長 = _未(簿)
        答 = _未(簿)
        _加倍(簿, 數號, g正, _常(簿, s), _常(簿, s), '正方形面積')
        _加倍(簿, 數號, g長, _常(簿, w), _常(簿, h), '長方形面積')
        if 型 == '方長差正先':
            _加和(簿, g正, [g長, 答], '正減長面積差')
        else:
            _加和(簿, g長, [g正, 答], '長減正面積差')
        簿.問 = 答
        return None
    if 型 == '雙人分塊':
        總, n1, d1, n2, d2 = 參
        g總 = _常(簿, 總)
        u1 = _未(簿)
        u2 = _未(簿)
        t1 = _未(簿)
        t2 = _未(簿)
        簿.物註[數號] = '可分'
        答 = _未(簿)
        _加倍(簿, 數號, g總, _常(簿, d1), u1, '每份一')
        _加倍(簿, 數號, t1, u1, _常(簿, n1), '第一人取量')
        _加倍(簿, 數號, g總, _常(簿, d2), u2, '每份二')
        _加倍(簿, 數號, t2, u2, _常(簿, n2), '第二人取量')
        _加和(簿, g總, [t1, t2, 答], '剩餘塊數')
        簿.問 = 答
        return None
    if 型 == '連失分數':
        總, e1, e2 = 參
        g餘 = _未(簿)
        答 = _未(簿)
        簿.物註[數號] = '可分'
        _加和(簿, _常(簿, 總), [_常(簿, e1), _常(簿, e2), g餘], '剩餘份數')
        _加倍(簿, 數號, g餘, _常(簿, 總), 答, '剩餘分數')
        簿.問 = 答
        return None
    if 型 == '大鈔找零':
        單價, 付款, 件數 = 參
        g花費 = _未(簿)
        答 = _未(簿)
        _加倍(簿, 數號, g花費, _常(簿, 單價), _常(簿, 件數), '總花費')
        _加和(簿, _常(簿, 付款), [g花費, 答], '找零')
        簿.問 = 答
        return None
    return '比干集問：未支援型'
