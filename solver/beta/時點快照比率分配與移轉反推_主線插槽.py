# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_檔 = '時點快照比率分配與移轉反推_主線插槽.jsonl'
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
        簿.數格[i, 起] = {'格': g, '值': 值, '文': 文, '主': '', '物': '數', '角色': '時比移'}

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

def _詞幹(w: str, 規: Dict[str, Any]) -> str:
    s = w.strip().lower()
    if len(s) > 3:
        s = 規['單複去尾'].sub('', s)
    return s

def _動詞性(v: str, 規: Dict[str, Any]) -> Optional[str]:
    s = ' '.join(v.strip().lower().split())
    if 規['增動詞'].match(s):
        return '增'
    if 規['減動詞'].match(s):
        return '減'
    return None

def _讀倍詞(文: str, 規: Dict[str, Any]) -> Optional[Fraction]:
    s = ' '.join(文.strip().lower().split())
    表 = 規['倍詞對照']
    if s in 表:
        return Fraction(表[s])
    頭 = s.split()[0]
    if 頭.isdigit():
        v = Fraction(int(頭))
        if v > 0:
            return v
    return None

def _配整題(原文: str, 規: Dict[str, Any]) -> Optional[Tuple[str, Tuple[Any, ...]]]:
    if not 原文 or 規['模糊詞'].search(原文) or 規['禁詞分數'].search(原文):
        return None
    m_i = 規['快照初句'].search(原文)
    m_s = 規['快照增轉句'].search(原文)
    m_q = 規['快照問'].search(原文)
    if m_i and m_s and m_q:
        人0, 初, 物0 = (m_i.group(1).lower(), Fraction(m_i.group(2)), _詞幹(m_i.group(3), 規))
        性1, 量1, 性2, 量2 = (_動詞性(m_s.group(1), 規), Fraction(m_s.group(2)), _動詞性(m_s.group(3), 規), Fraction(m_s.group(4)))
        問物, 問人, 問動性, 問量2, 問物2 = (_詞幹(m_q.group(1), 規), m_q.group(2).lower(), _動詞性(m_q.group(3), 規), Fraction(m_q.group(4)), _詞幹(m_q.group(5), 規))
        if 人0 == 問人 and 物0 == 問物 == 問物2 and (性1 is not None) and (性2 is not None) and (性2 == 問動性) and (量2 == 問量2):
            if 性1 == '減' and 初 < 量1:
                return None
            return ('時點快照', (初, 性1, 量1))
    m_r = 規['比率句'].search(原文)
    m_t = 規['比率總句'].search(原文)
    if m_r and m_t:
        甲名, 乙名 = (_詞幹(m_r.group(1), 規), _詞幹(m_r.group(2), 規))
        r1, r2 = (Fraction(m_r.group(3)), Fraction(m_r.group(4)))
        總 = Fraction(m_t.group(1))
        if r1 > 0 and r2 > 0 and (總 > 0) and (甲名 != 乙名):
            m_qd = 規['比率問差'].search(原文)
            if m_qd:
                q1, q2 = (_詞幹(m_qd.group(1), 規), _詞幹(m_qd.group(2), 規))
                if q1 == 甲名 and q2 == 乙名 and (r1 >= r2):
                    return ('比率差', (r1, r2, 總, '甲減乙'))
                if q1 == 乙名 and q2 == 甲名 and (r2 >= r1):
                    return ('比率差', (r1, r2, 總, '乙減甲'))
            m_qs = 規['比率問單'].search(原文)
            if m_qs:
                q1 = _詞幹(m_qs.group(1), 規)
                if q1 == 甲名:
                    return ('比率單', (r1, r2, 總, '甲'))
                if q1 == 乙名:
                    return ('比率單', (r1, r2, 總, '乙'))
    m_mul = 規['倍數句'].search(原文)
    m_tr = 規['移轉句'].search(原文)
    m_fin = 規['終步句'].search(原文)
    if m_mul and m_tr and m_fin:
        p1, 倍文, 物m, p2 = (m_mul.group(1).lower(), m_mul.group(2), _詞幹(m_mul.group(3), 規), m_mul.group(4).lower())
        倍 = _讀倍詞(倍文, 規)
        轉出, 轉量, 物t, 轉入 = (m_tr.group(1).lower(), Fraction(m_tr.group(2)), _詞幹(m_tr.group(3), 規), m_tr.group(4).lower())
        終人, 終動, 終步量, 物f1, 終值, 物f2 = (m_fin.group(1).lower(), _動詞性(m_fin.group(2), 規), Fraction(m_fin.group(3)), _詞幹(m_fin.group(4), 規), Fraction(m_fin.group(5)), _詞幹(m_fin.group(6), 規))
        if 倍 is not None and p1 != p2 and (物m == 物t == 物f1 == 物f2) and ({轉出, 轉入} == {p1, p2}) and (終人 in (p1, p2)) and (終動 is not None):
            轉向 = '甲給乙' if 轉出 == p1 else '乙給甲'
            終角 = '甲' if 終人 == p1 else '乙'
            m_mqd = 規['移轉問差'].search(原文)
            if m_mqd:
                物q, qa, qb = (_詞幹(m_mqd.group(1), 規), m_mqd.group(2).lower(), m_mqd.group(3).lower())
                if 物q == 物m and {qa, qb} == {p1, p2}:
                    問向 = '甲減乙' if qa == p1 else '乙減甲'
                    return ('倍數移轉', (倍, 轉向, 轉量, 終角, 終動, 終步量, 終值, 問向))
            m_mqs = 規['移轉問單'].search(原文)
            if m_mqs:
                物q, qa = (_詞幹(m_mqs.group(1), 規), m_mqs.group(2).lower())
                if 物q == 物m and qa in (p1, p2):
                    問向 = '甲' if qa == p1 else '乙'
                    return ('倍數移轉', (倍, 轉向, 轉量, 終角, 終動, 終步量, 終值, 問向))
    m_ri = 規['逆推初句'].search(原文)
    m_rf = 規['逆推終句'].search(原文)
    m_rq = 規['逆推問'].search(原文)
    if m_ri and m_rf and m_rq:
        人0, 物0 = (m_ri.group(1).lower(), _詞幹(m_ri.group(2), 規))
        終值, 終物 = (Fraction(m_rf.group(1)), _詞幹(m_rf.group(2), 規))
        問物, 問人 = (_詞幹(m_rq.group(1), 規), m_rq.group(2).lower())
        if 人0 == 問人 and 物0 == 終物 == 問物:
            句們 = 規['切句標點'].split(原文)
            步驟們: List[Tuple[str, Fraction]] = []
            for 句 in 句們:
                if 規['逆推初句'].search(句) or 規['逆推終句'].search(句) or 規['逆推問'].search(句) or 規['無關標記'].search(句):
                    continue
                找到 = list(規['逆推事件子句'].finditer(句))
                if not 找到:
                    continue
                本句物們 = [_詞幹(m.group(3), 規) for m in 找到 if m.group(3)]
                if 本句物們 and all((w != 物0 for w in 本句物們)):
                    continue
                if any((w != 物0 for w in 本句物們)):
                    return None
                for m in 找到:
                    性 = _動詞性(m.group(1), 規)
                    if 性 is None:
                        return None
                    步驟們.append((性, Fraction(m.group(2))))
            if 步驟們:
                return ('多步逆推', (tuple(步驟們), 終值))
    if m_i and 規['無關標記'].search(原文):
        m_fq = 規['移轉問單'].search(原文)
        if m_fq:
            人0, 初, 物0 = (m_i.group(1).lower(), Fraction(m_i.group(2)), _詞幹(m_i.group(3), 規))
            問物, 問人 = (_詞幹(m_fq.group(1), 規), m_fq.group(2).lower())
            if 人0 == 問人 and 物0 == 問物:
                句們 = 規['切句標點'].split(原文)
                步驟們 = []
                for 句 in 句們:
                    if 規['快照初句'].search(句) or 規['移轉問單'].search(句) or 規['無關標記'].search(句):
                        continue
                    找到 = list(規['逆推事件子句'].finditer(句))
                    if not 找到:
                        continue
                    本句物們 = [_詞幹(m.group(3), 規) for m in 找到 if m.group(3)]
                    if 本句物們 and all((w != 物0 for w in 本句物們)):
                        continue
                    if any((w != 物0 for w in 本句物們)):
                        return None
                    for m in 找到:
                        性 = _動詞性(m.group(1), 規)
                        if 性 is None:
                            return None
                        步驟們.append((性, Fraction(m.group(2))))
                if 步驟們:
                    return ('干擾正推', (初, tuple(步驟們)))
    return None

def 時比移句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載()
    原文 = _取全文(讀者)
    配 = _配整題(原文, 規)
    if 配 is None:
        return '時比移句：非本模組題型'
    _清帳(讀者)
    _登數(讀者.簿, i, s)
    if hasattr(讀者, '未接') and isinstance(讀者.未接, set):
        讀者.未接.add('__時比移__')
    return None

def 時比移問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載()
    原文 = _取全文(讀者)
    配 = _配整題(原文, 規)
    if 配 is None:
        return '時比移問：非本模組題型'
    簿 = 讀者.簿
    _清帳(讀者)
    數號 = 簿.物號('數')
    類, 參 = 配
    if 類 == '時點快照':
        初, 性1, 量1 = 參
        答 = _未(簿)
        初格, 變格 = (_常(簿, 初), _常(簿, 量1))
        if 性1 == '增':
            _加和(簿, 答, [初格, 變格], '時比移·時點快照')
        else:
            _加和(簿, 初格, [答, 變格], '時比移·時點快照')
        簿.問 = 答
        return None
    if 類 in ('比率單', '比率差'):
        r1, r2, 總, 目標 = 參
        簿.物註[數號] = '可分'
        r1格, r2格, 總格 = (_常(簿, r1), _常(簿, r2), _常(簿, 總))
        r和 = _未(簿)
        單位 = _未(簿)
        甲格 = _未(簿)
        乙格 = _未(簿)
        _加和(簿, r和, [r1格, r2格], '時比移·比率份總')
        _加倍(簿, 數號, 總格, 單位, r和, '時比移·比率單位')
        _加倍(簿, 數號, 甲格, 單位, r1格, '時比移·比率甲')
        _加倍(簿, 數號, 乙格, 單位, r2格, '時比移·比率乙')
        if 目標 == '甲':
            簿.問 = 甲格
        elif 目標 == '乙':
            簿.問 = 乙格
        elif 目標 == '甲減乙':
            答 = _未(簿)
            _加和(簿, 甲格, [乙格, 答], '時比移·比率差')
            簿.問 = 答
        else:
            答 = _未(簿)
            _加和(簿, 乙格, [甲格, 答], '時比移·比率差')
            簿.問 = 答
        return None
    if 類 == '倍數移轉':
        倍, 轉向, 轉量, 終角, 終動, 終步量, 終值, 問向 = 參
        甲0, 乙0 = (_未(簿), _未(簿))
        甲1, 乙1 = (_未(簿), _未(簿))
        倍格, 轉格 = (_常(簿, 倍), _常(簿, 轉量))
        _加倍(簿, 數號, 甲0, 乙0, 倍格, '時比移·初倍')
        if 轉向 == '甲給乙':
            _加和(簿, 甲0, [甲1, 轉格], '時比移·轉出')
            _加和(簿, 乙1, [乙0, 轉格], '時比移·轉入')
        else:
            _加和(簿, 乙0, [乙1, 轉格], '時比移·轉出')
            _加和(簿, 甲1, [甲0, 轉格], '時比移·轉入')
        步格, 終格 = (_常(簿, 終步量), _常(簿, 終值))
        if 終角 == '乙':
            if 終動 == '增':
                _加和(簿, 終格, [乙1, 步格], '時比移·終步')
            else:
                _加和(簿, 乙1, [終格, 步格], '時比移·終步')
            甲終, 乙終 = (甲1, 終格)
        else:
            if 終動 == '增':
                _加和(簿, 終格, [甲1, 步格], '時比移·終步')
            else:
                _加和(簿, 甲1, [終格, 步格], '時比移·終步')
            甲終, 乙終 = (終格, 乙1)
        if 問向 == '甲':
            簿.問 = 甲終
        elif 問向 == '乙':
            簿.問 = 乙終
        elif 問向 == '甲減乙':
            答 = _未(簿)
            _加和(簿, 甲終, [乙終, 答], '時比移·終差')
            簿.問 = 答
        else:
            答 = _未(簿)
            _加和(簿, 乙終, [甲終, 答], '時比移·終差')
            簿.問 = 答
        return None
    if 類 == '多步逆推':
        步驟們, 終值 = 參
        初格 = _未(簿)
        當前 = 初格
        終格 = _常(簿, 終值)
        共 = len(步驟們)
        for idx, (性, 量) in enumerate(步驟們):
            下一 = 終格 if idx == 共 - 1 else _未(簿)
            量格 = _常(簿, 量)
            if 性 == '增':
                _加和(簿, 下一, [當前, 量格], '時比移·逆推增')
            else:
                _加和(簿, 當前, [下一, 量格], '時比移·逆推減')
            當前 = 下一
        簿.問 = 初格
        return None
    if 類 == '干擾正推':
        初, 步驟們 = 參
        當前 = _常(簿, 初)
        for 性, 量 in 步驟們:
            下一 = _未(簿)
            量格 = _常(簿, 量)
            if 性 == '增':
                _加和(簿, 下一, [當前, 量格], '時比移·干擾正推增')
            else:
                _加和(簿, 當前, [下一, 量格], '時比移·干擾正推減')
            當前 = 下一
        簿.問 = 當前
        return None
    return '時比移問：非本模組題型'
