# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_檔 = '年齡推移比較鏈與序數盒組_主線插槽.jsonl'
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
        簿.數格[i, 起] = {'格': g, '值': 值, '文': 文, '主': '', '物': '數', '角色': '齡序鏈'}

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
    m_pa = 規['過去年齡句'].search(原文)
    m_pq = 規['過去年齡問'].search(原文)
    if m_pa and m_pq:
        年差 = Fraction(m_pa.group(1))
        人名 = m_pa.group(2).lower()
        昔齡 = Fraction(m_pa.group(3))
        問名 = (m_pq.group(1) or m_pq.group(2) or '').lower()
        if not 問名 or 問名 == 人名:
            return ('過去推現齡', (昔齡, 年差))
    m_base = 規['現齡基準'].search(原文)
    m_links = list(規['齡差鏈'].finditer(原文))
    m_fq1 = 規['未來齡問1'].search(原文)
    m_fq2 = 規['未來齡問2'].search(原文)
    if m_base and m_links and (m_fq1 or m_fq2):
        基人 = m_base.group(1).lower()
        基齡 = Fraction(m_base.group(2))
        if m_fq1:
            問人 = m_fq1.group(1).lower()
            未來年 = Fraction(m_fq1.group(2))
        else:
            未來年 = Fraction(m_fq2.group(1))
            問人 = (m_fq2.group(2) or m_fq2.group(3) or '').lower()
        鏈 = []
        for lk in m_links:
            方向 = 1 if 規['較多詞'].match(lk.group(3)) else -1
            鏈.append((lk.group(1).lower(), 方向, Fraction(lk.group(2)), lk.group(4).lower()))
        已知 = {基人}
        for _ in range(len(鏈) + 1):
            for 甲, _, _, 乙 in 鏈:
                if 乙 in 已知:
                    已知.add(甲)
        if 問人 in 已知:
            return ('年齡比較鏈', (基人, 基齡, 鏈, 問人, 未來年))
    m_b1 = 規['首盒句'].search(原文)
    m_b2 = 規['次盒句'].search(原文)
    m_b3 = 規['三盒句'].search(原文)
    if m_b1 and m_b2 and m_b3 and 規['三盒總問'].search(原文):
        v1 = Fraction(m_b1.group(1))
        d2 = Fraction(m_b2.group(1))
        s2 = 1 if 規['較多詞'].match(m_b2.group(2)) else -1
        d3 = Fraction(m_b3.group(1))
        s3 = 1 if 規['較多詞'].match(m_b3.group(2)) else -1
        r3 = 1 if 規['首參詞'].match(m_b3.group(3)) else 2
        return ('三盒鏈', (v1, d2, s2, d3, s3, r3))
    m_mq1 = 規['倍數問1'].search(原文)
    m_mq2 = 規['倍數問2'].search(原文)
    if m_mq1 or m_mq2:
        if m_mq1:
            分母詞 = _詞正(m_mq1.group(1))
            分子詞 = _詞正(m_mq1.group(2))
        else:
            分子詞 = _詞正(m_mq2.group(1))
            分母詞 = _詞正(m_mq2.group(2))
        for mp in 規['倍數題雙項'].finditer(原文):
            v1, k1 = (Fraction(mp.group(1)), _詞正(mp.group(2)))
            v2, k2 = (Fraction(mp.group(3)), _詞正(mp.group(4)))
            if k1 == 分子詞 and k2 == 分母詞 and (v2 > 0):
                return ('集合倍數', (v1, v2))
            if k2 == 分子詞 and k1 == 分母詞 and (v1 > 0):
                return ('集合倍數', (v2, v1))
    m_sq = 規['比較求和問'].search(原文)
    if m_sq:
        q1, q2 = (_詞正(m_sq.group(1)), _詞正(m_sq.group(2)))
        問對 = {q1, q2}
        m_c2 = 規['比較求和句2'].search(原文)
        if m_c2:
            v_a, k_a = (Fraction(m_c2.group(1)), _詞正(m_c2.group(2)))
            diff = Fraction(m_c2.group(3))
            sgn = 1 if 規['較多詞'].match(m_c2.group(4)) else -1
            k_b = _詞正(m_c2.group(5))
            if {k_a, k_b} == 問對:
                return ('比較求和', (v_a, diff, sgn))
        m_c1 = 規['比較求和句1'].search(原文)
        m_ck = 規['比較求和已知'].search(原文)
        if m_c1 and m_ck:
            diff = Fraction(m_c1.group(1))
            sgn = 1 if 規['較多詞'].match(m_c1.group(2)) else -1
            k_a, k_b = (_詞正(m_c1.group(3)), _詞正(m_c1.group(4)))
            v_k, k_k = (Fraction(m_ck.group(1)), _詞正(m_ck.group(2)))
            if {k_a, k_b} == 問對:
                if k_k == k_a:
                    return ('比較求和', (v_k, diff, sgn))
                if k_k == k_b:
                    return ('比較求和', (v_k, diff, -sgn))
    return None

def 齡序鏈句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載()
    原文 = _取全文(讀者)
    if _配整題(原文, 規) is None:
        return '齡序鏈句：非本模組題型'
    _清帳(讀者)
    _登數(讀者.簿, i, s)
    return None

def 齡序鏈問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載()
    原文 = _取全文(讀者)
    配 = _配整題(原文, 規)
    if 配 is None:
        return '齡序鏈問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or [])[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登數(簿, idx, s)
    _清帳(讀者)
    數號 = 簿.物號('數')
    型, 參 = 配
    if 型 == '過去推現齡':
        昔齡, 年差 = 參
        答 = _未(簿)
        _加和(簿, 答, [_常(簿, 昔齡), _常(簿, 年差)], '現齡')
        簿.問 = 答
        return None
    if 型 == '年齡比較鏈':
        基人, 基齡, 鏈, 問人, 未來年 = 參
        格表: Dict[str, str] = {基人: _常(簿, 基齡)}
        for _ in range(len(鏈) + 1):
            for 甲, 方向, 差, 乙 in 鏈:
                if 乙 in 格表 and 甲 not in 格表:
                    g甲 = _未(簿)
                    格表[甲] = g甲
                    if 方向 > 0:
                        _加和(簿, g甲, [格表[乙], _常(簿, 差)], '年長')
                    else:
                        _加和(簿, 格表[乙], [g甲, _常(簿, 差)], '年幼')
        if 問人 not in 格表:
            return '齡序鏈問：問人未入鏈'
        答 = _未(簿)
        _加和(簿, 答, [格表[問人], _常(簿, 未來年)], '未來年齡')
        簿.問 = 答
        return None
    if 型 == '三盒鏈':
        v1, d2, s2, d3, s3, r3 = 參
        g1 = _常(簿, v1)
        g2 = _未(簿)
        if s2 > 0:
            _加和(簿, g2, [g1, _常(簿, d2)], '第二盒較多')
        else:
            _加和(簿, g1, [g2, _常(簿, d2)], '第二盒較少')
        ref = g1 if r3 == 1 else g2
        g3 = _未(簿)
        if s3 > 0:
            _加和(簿, g3, [ref, _常(簿, d3)], '第三盒較多')
        else:
            _加和(簿, ref, [g3, _常(簿, d3)], '第三盒較少')
        答 = _未(簿)
        _加和(簿, 答, [g1, g2, g3], '三盒總和')
        簿.問 = 答
        return None
    if 型 == '集合倍數':
        分子, 分母 = 參
        答 = _未(簿)
        簿.物註[數號] = '可分'
        _加倍(簿, 數號, _常(簿, 分子), _常(簿, 分母), 答, '集合倍數')
        簿.問 = 答
        return None
    if 型 == '比較求和':
        v_k, diff, sgn = 參
        g_k = _常(簿, v_k)
        g_o = _未(簿)
        if sgn > 0:
            _加和(簿, g_k, [g_o, _常(簿, diff)], '已知較多')
        else:
            _加和(簿, g_o, [g_k, _常(簿, diff)], '已知較少')
        答 = _未(簿)
        _加和(簿, 答, [g_k, g_o], '兩類總和')
        簿.問 = 答
        return None
    return '齡序鏈問：未支援型'
