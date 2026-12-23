# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_檔 = '頭腳聯立追及分段與等分連鎖_主線插槽.jsonl'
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
        簿.數格[i, 起] = {'格': g, '值': 值, '文': 文, '主': '', '物': '數', '角色': '頭追分'}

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
    m_cr = 規['雞兔句'].search(原文)
    if m_cr:
        if 規['雞兔問兔'].search(原文):
            return ('雞兔', (Fraction(m_cr.group(1)), Fraction(m_cr.group(2)), '兔'))
        if 規['雞兔問雞'].search(原文):
            return ('雞兔', (Fraction(m_cr.group(1)), Fraction(m_cr.group(2)), '雞'))
    m_cd = 規['追及距離'].search(原文)
    m_cv = 規['追及雙速'].search(原文)
    m_cq = 規['追及問'].search(原文)
    if m_cd and m_cv and m_cq:
        領先, 追者, 距 = (m_cd.group(1).lower(), m_cd.group(2).lower(), Fraction(m_cd.group(3)))
        速表 = {m_cv.group(1).lower(): Fraction(m_cv.group(2)), m_cv.group(3).lower(): Fraction(m_cv.group(4))}
        q追, q領 = (m_cq.group(1).lower(), m_cq.group(2).lower())
        if q追 == 追者 and q領 == 領先 and (追者 in 速表) and (領先 in 速表):
            if 速表[追者] > 速表[領先]:
                return ('追及', (距, 速表[追者], 速表[領先]))
    m_pk = 規['首段超額句'].search(原文)
    m_pq = 規['首段超額問'].search(原文)
    if m_pk and m_pq:
        return ('首段超額', (Fraction(m_pk.group(1)), Fraction(m_pk.group(2)), Fraction(m_pk.group(3)), Fraction(m_pq.group(1))))
    m_sp = 規['單整體平分句'].search(原文)
    if m_sp and 規['單整體平分問'].search(原文):
        n = Fraction(m_sp.group(1))
        if n > 0:
            return ('單體平分', (n,))
    m_fp = 規['分數再平分句'].search(原文)
    if m_fp and 規['分數再平分問'].search(原文):
        den, k = (Fraction(m_fp.group(2)), Fraction(m_fp.group(3)))
        if den > 0 and k > 0:
            return ('分數再平分', (Fraction(int(m_fp.group(1)), int(m_fp.group(2))), k))
    m_fi = 規['分數連鎖初'].search(原文)
    m_ft = 規['分數連鎖轉'].search(原文)
    m_fq = 規['分數連鎖問'].search(原文)
    if m_fi and m_ft and m_fq:
        終人 = m_ft.group(6).lower()
        問人 = m_fq.group(1).lower()
        d1, d2 = (Fraction(m_ft.group(2)), Fraction(m_ft.group(5)))
        if 問人 == 終人 and d1 > 0 and (d2 > 0):
            return ('分數連鎖', (Fraction(m_fi.group(2)), Fraction(m_ft.group(1)), d1, Fraction(m_ft.group(4)), d2))
    m_tv = 規['雙車速率句'].search(原文)
    m_tq = 規['雙車距差問'].search(原文)
    if m_tv and m_tq:
        車表 = {m_tv.group(1).lower(): (Fraction(m_tv.group(2)), Fraction(m_tv.group(3))), m_tv.group(4).lower(): (Fraction(m_tv.group(5)), Fraction(m_tv.group(6)))}
        v_a, v_b = (m_tq.group(1).lower(), m_tq.group(3).lower())
        T = Fraction(m_tq.group(2))
        if v_a in 車表 and v_b in 車表 and (車表[v_a][1] > 0) and (車表[v_b][1] > 0):
            return ('雙車距差', (車表[v_a][0], 車表[v_a][1], 車表[v_b][0], 車表[v_b][1], T))
    return None

def 頭追分句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載()
    原文 = _取全文(讀者)
    if _配整題(原文, 規) is None:
        return '頭追分句：非本模組題型'
    _清帳(讀者)
    _登數(讀者.簿, i, s)
    if hasattr(讀者, '未接') and isinstance(讀者.未接, set):
        讀者.未接.add('__頭追分__')
    return None

def 頭追分問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載()
    原文 = _取全文(讀者)
    配 = _配整題(原文, 規)
    if 配 is None:
        return '頭追分問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or [])[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登數(簿, idx, s)
    _清帳(讀者)
    數號 = 簿.物號('數')
    型, 參 = 配
    if 型 == '雞兔':
        頭, 腳, 問 = 參
        g雞 = _未(簿)
        g兔 = _未(簿)
        g雞腳 = _未(簿)
        g兔腳 = _未(簿)
        g腳偶商 = _未(簿)
        g腳偶進 = _未(簿)
        序 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('整除', 序, 0, _常(簿, 腳), _常(簿, Fraction(2)), g腳偶商, _常(簿, Fraction(0)), g腳偶進, False))
        簿.行角色[序] = '總腳數必為偶數'
        _加和(簿, _常(簿, 頭), [g雞, g兔], '動物總數')
        _加倍(簿, 數號, g雞腳, g雞, _常(簿, Fraction(2)), '雞腳數')
        _加倍(簿, 數號, g兔腳, g兔, _常(簿, Fraction(4)), '兔腳數')
        _加和(簿, _常(簿, 腳), [g雞腳, g兔腳], '腳總數')
        簿.問 = g兔 if 問 == '兔' else g雞
        return None
    if 型 == '追及':
        距, 快, 慢 = 參
        簿.物註[數號] = '可分'
        g差速 = _未(簿)
        答 = _未(簿)
        _加和(簿, _常(簿, 快), [_常(簿, 慢), g差速], '相對速度')
        _加倍(簿, 數號, _常(簿, 距), g差速, 答, '追及時間')
        簿.問 = 答
        return None
    if 型 == '首段超額':
        基費, 首時, 超率, 總時 = 參
        if 總時 <= 首時:
            簿.問 = _常(簿, 基費)
            return None
        g超時 = _未(簿)
        g超費 = _未(簿)
        答 = _未(簿)
        _加和(簿, _常(簿, 總時), [_常(簿, 首時), g超時], '超額時數')
        _加倍(簿, 數號, g超費, g超時, _常(簿, 超率), '超額費')
        _加和(簿, 答, [_常(簿, 基費), g超費], '總費')
        簿.問 = 答
        return None
    if 型 == '單體平分':
        n, = 參
        簿.物註[數號] = '可分'
        答 = _未(簿)
        _加倍(簿, 數號, _常(簿, Fraction(1)), _常(簿, n), 答, '每人分數')
        簿.問 = 答
        return None
    if 型 == '分數再平分':
        總分, k = 參
        簿.物註[數號] = '可分'
        答 = _未(簿)
        _加倍(簿, 數號, _常(簿, 總分), _常(簿, k), 答, '每杯分數')
        簿.問 = 答
        return None
    if 型 == '分數連鎖':
        初, n1, d1, n2, d2 = 參
        簿.物註[數號] = '可分'
        u1 = _未(簿)
        t1 = _未(簿)
        u2 = _未(簿)
        答 = _未(簿)
        _加倍(簿, 數號, _常(簿, 初), _常(簿, d1), u1, '第一段每份')
        _加倍(簿, 數號, t1, u1, _常(簿, n1), '第一段轉出')
        _加倍(簿, 數號, t1, _常(簿, d2), u2, '第二段每份')
        _加倍(簿, 數號, 答, u2, _常(簿, n2), '第二段轉出')
        簿.問 = 答
        return None
    if 型 == '雙車距差':
        d1, t1, d2, t2, T = 參
        簿.物註[數號] = '可分'
        v1 = _未(簿)
        v2 = _未(簿)
        s1 = _未(簿)
        s2 = _未(簿)
        答 = _未(簿)
        _加倍(簿, 數號, _常(簿, d1), _常(簿, t1), v1, '甲車時速')
        _加倍(簿, 數號, _常(簿, d2), _常(簿, t2), v2, '乙車時速')
        _加倍(簿, 數號, s1, v1, _常(簿, T), '甲車距離')
        _加倍(簿, 數號, s2, v2, _常(簿, T), '乙車距離')
        _加和(簿, s1, [s2, 答], '距離差')
        簿.問 = 答
        return None
    return '頭追分問：未支援型'
