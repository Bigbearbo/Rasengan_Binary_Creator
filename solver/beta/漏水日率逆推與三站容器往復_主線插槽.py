# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_檔 = '漏水日率逆推與三站容器往復_主線插槽.jsonl'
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
        簿.數格[i, 起] = {'格': g, '值': 值, '文': 文, '主': '', '物': '數', '角色': '漏站容'}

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
    m_wi = 規['水起始'].search(原文)
    m_wl = 規['漏水率時'].search(原文)
    m_wa = 規['後補水量'].search(原文)
    if m_wi and m_wl and m_wa and 規['水現問'].search(原文):
        return ('先率後補', (Fraction(m_wi.group(1)), Fraction(m_wl.group(1)), Fraction(m_wl.group(2)), Fraction(m_wa.group(1))))
    m_wr = 規['漏水單率'].search(原文)
    m_wq = 規['漏水反推問'].search(原文)
    if m_wi and m_wr and m_wq:
        率 = Fraction(m_wr.group(1))
        if 率 > 0:
            return ('漏水反推時', (Fraction(m_wi.group(1)), 率, Fraction(m_wq.group(1))))
    m_dr = 規['日率句1'].search(原文) or 規['日率句2'].search(原文)
    m_dt = 規['日後總量'].search(原文)
    m_dq = 規['日前原問'].search(原文)
    if m_dr and m_dt and m_dq:
        d1, d2 = (Fraction(m_dt.group(1)), Fraction(m_dq.group(1)))
        if d1 == d2:
            return ('日率逆推', (Fraction(m_dr.group(1)), d1, Fraction(m_dt.group(2))))
    m_bi = 規['公車起始'].search(原文)
    if m_bi and 規['公車剩問'].search(原文):
        初 = Fraction(m_bi.group(1) or m_bi.group(2))
        步們 = list(規['站步1'].finditer(原文))
        if len(步們) < 2:
            步們 = list(規['站步2'].finditer(原文))
        if len(步們) >= 2:
            上項: List[Fraction] = []
            下項: List[Fraction] = []
            for st in 步們:
                v = Fraction(st.group(1))
                if 規['上車詞'].match(st.group(2)):
                    上項.append(v)
                else:
                    下項.append(v)
            return ('多站事件', (初, 上項, 下項))
    m_c = 規['容器每份1'].search(原文) or 規['容器每份2'].search(原文)
    m_ca = 規['先失後補'].search(原文)
    if m_c and m_ca and 規['容器總問'].search(原文):
        return ('容器先失後補', (Fraction(m_c.group(1)), Fraction(m_c.group(3)), Fraction(m_ca.group(1)), Fraction(m_ca.group(2))))
    m_ri = 規['往復起始'].search(原文)
    m_rm = 規['往復移出歸還'].search(原文)
    if m_ri and m_rm and 規['往復現問'].search(原文):
        初 = Fraction(m_ri.group(1) or m_ri.group(2))
        出 = Fraction(m_rm.group(1))
        回 = Fraction(m_rm.group(2))
        if 回 <= 出:
            return ('往復歸還', (初, 出, 回))
    return None

def 漏站容句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載()
    原文 = _取全文(讀者)
    if _配整題(原文, 規) is None:
        return '漏站容句：非本模組題型'
    _清帳(讀者)
    _登數(讀者.簿, i, s)
    if hasattr(讀者, '未接') and isinstance(讀者.未接, set):
        讀者.未接.add('__漏站容__')
    return None

def 漏站容問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載()
    原文 = _取全文(讀者)
    配 = _配整題(原文, 規)
    if 配 is None:
        return '漏站容問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or [])[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登數(簿, idx, s)
    _清帳(讀者)
    數號 = 簿.物號('數')
    型, 參 = 配
    if 型 == '先率後補':
        初, 率, 時, 補 = 參
        g漏 = _未(簿)
        g入總 = _未(簿)
        答 = _未(簿)
        _加倍(簿, 數號, g漏, _常(簿, 率), _常(簿, 時), '總漏水量')
        _加和(簿, g入總, [_常(簿, 初), _常(簿, 補)], '初始加補水')
        _加和(簿, g入總, [g漏, 答], '現有水量')
        簿.問 = 答
        return None
    if 型 == '漏水反推時':
        初, 率, 餘 = 參
        g漏 = _未(簿)
        答 = _未(簿)
        簿.物註[數號] = '可分'
        _加和(簿, _常(簿, 初), [_常(簿, 餘), g漏], '總漏水量')
        _加倍(簿, 數號, g漏, _常(簿, 率), 答, '耗時')
        簿.問 = 答
        return None
    if 型 == '日率逆推':
        日率, 天數, 總量 = 參
        g增 = _未(簿)
        答 = _未(簿)
        _加倍(簿, 數號, g增, _常(簿, 日率), _常(簿, 天數), '期間累積')
        _加和(簿, _常(簿, 總量), [g增, 答], '原有量')
        簿.問 = 答
        return None
    if 型 == '多站事件':
        初, 上項, 下項 = 參
        g入總 = _未(簿)
        答 = _未(簿)
        入列 = [_常(簿, 初)] + [_常(簿, x) for x in 上項]
        出列 = [_常(簿, x) for x in 下項] + [答]
        _加和(簿, g入總, 入列, '總上車含起始')
        _加和(簿, g入總, 出列, '車上餘員')
        簿.問 = 答
        return None
    if 型 == '容器先失後補':
        箱數, 每箱, 失去, 補入 = 參
        g初總 = _未(簿)
        g入總 = _未(簿)
        答 = _未(簿)
        _加倍(簿, 數號, g初總, _常(簿, 箱數), _常(簿, 每箱), '初始總數')
        _加和(簿, g入總, [g初總, _常(簿, 補入)], '初始加補入')
        _加和(簿, g入總, [_常(簿, 失去), 答], '現有總數')
        簿.問 = 答
        return None
    if 型 == '往復歸還':
        初, 出, 回 = 參
        g入總 = _未(簿)
        答 = _未(簿)
        _加和(簿, g入總, [_常(簿, 初), _常(簿, 回)], '起始加歸還')
        _加和(簿, g入總, [_常(簿, 出), 答], '原處現有')
        簿.問 = 答
        return None
    return '漏站容問：未支援型'
