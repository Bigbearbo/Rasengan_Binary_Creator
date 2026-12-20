# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional
_規快: Optional[Dict[str, Any]] = None

def _載規() -> Dict[str, Any]:
    global _規快
    if _規快 is not None:
        return _規快
    檔 = Path(__file__).with_suffix(Path(__file__).suffix.replace('py', 'jsonl'))
    規: Dict[str, Any] = {}
    with 檔.open('r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            o = json.loads(line)
            名 = o['名']
            if '式' in o:
                規[名] = re.compile(o['式'], re.I)
            else:
                規[名] = o['表']
    _規快 = 規
    return 規

def _解數(s: str, 規: Dict[str, Any]) -> Optional[Fraction]:
    t = s.strip().lower()
    if t in 規['英語數詞']:
        return Fraction(規['英語數詞'][t])
    try:
        return Fraction(t)
    except Exception:
        return None

def _取原句列(讀者: Any) -> List[str]:
    原文 = getattr(讀者, '原文', '') or ''
    if 原文.strip():
        句列 = [x.strip() for x in re.split('(?<=[.?!])\\s+', 原文.strip()) if x.strip()]
        if len(句列) >= 2:
            return 句列
    return [x.strip() for x in getattr(讀者, '句們', None) or [] if x and x.strip()]

def _登本句數格(簿: Any, i: int, s: str, 規: Dict[str, Any]) -> None:
    數格 = getattr(簿, '數格', None)
    if not isinstance(數格, dict):
        return
    try:
        import 每句出事實 as _M
        項們 = [(x[0], x[1], x[2], x[3]) for x in _M._數們(s)]
    except Exception:
        項們 = [(m.start(), m.end(), Fraction(m.group(0)), m.group(0)) for m in re.finditer('\\d+(?:\\.\\d+)?', s)]
    for 位, 尾, 值, 文 in 項們:
        if any((si == i and sp == 位 for si, sp in 數格)):
            continue
        角色 = '比較倍' if 規['後接倍'].match(s[尾:]) else '比餘'
        名 = 簿.新量名('q')
        簿.量名[名] = 值
        數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}

def _常(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _未(簿: Any) -> str:
    名 = 簿.新量名('x')
    簿.量名[名] = None
    return 名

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

def _加和(簿: Any, 總: str, 項們: List[str], 角色: str) -> None:
    序 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 序, 0, 總, 項們))
    簿.行角色[序] = 角色

def _加倍(簿: Any, 數號: str, 左: str, 右: str, 倍格: str, 角色: str) -> None:
    序 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 序, 0, 左, 右, 數號, '倍', 倍格))
    簿.行角色[序] = 角色

def _解析整題(句列: List[str], 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if len(句列) < 2:
        return None
    全文 = ' '.join(句列)
    前文 = ' '.join(句列[:-1])
    問句 = 句列[-1]
    if 規['模糊詞'].search(全文):
        return None
    mr = 規['比例句'].search(前文) or 規['比例句_簡'].search(前文)
    if mr:
        名1 = mr.group('名1').strip().lower()
        名2 = mr.group('名2').strip().lower()
        r1 = _解數(mr.group('r1'), 規)
        r2 = _解數(mr.group('r2'), 規)
        if r1 is not None and r2 is not None and (r1 > 0) and (r2 > 0):
            ql = 問句.lower()
            問1 = 名1 in ql
            問2 = 名2 in ql
            問總 = bool(規['問總數'].search(問句)) and (not 問1) and (not 問2)
            for mk in 規['比例已知一項'].finditer(全文):
                物 = (mk.group('物1') or mk.group('物2') or '').strip().lower()
                值 = _解數(mk.group('值1') or mk.group('值2'), 規)
                if 值 is not None and (物 == 名1 or 物 == 名2):
                    if 物 == 名1:
                        if 問2:
                            return {'型': '比單求他', '知': 值, '知份': r1, '求份': r2}
                        if 問總:
                            return {'型': '比單求總', '知': 值, '知份': r1, '另份': r2}
                    else:
                        if 問1:
                            return {'型': '比單求他', '知': 值, '知份': r2, '求份': r1}
                        if 問總:
                            return {'型': '比單求總', '知': 值, '知份': r2, '另份': r1}
            mt = 規['比例總數'].search(前文)
            if mt and 問1 ^ 問2:
                總 = _解數(mt.group('總1') or mt.group('總2') or mt.group('總3'), 規)
                if 總 is not None:
                    return {'型': '比總求單', '總': 總, 'r1': r1, 'r2': r2, '求': r1 if 問1 else r2}
    m = 規['容斥求交集'].search(前文)
    if m and 規['問兩者皆'].search(問句):
        u, a, b = (_解數(m.group('u'), 規), _解數(m.group('a'), 規), _解數(m.group('b'), 規))
        if None not in (u, a, b):
            return {'型': '容斥交', 'u': u, 'a': a, 'b': b}
    m = 規['容斥求聯集'].search(前文)
    if m and 規['問至少一'].search(問句):
        a, b, ab = (_解數(m.group('a'), 規), _解數(m.group('b'), 規), _解數(m.group('ab'), 規))
        if None not in (a, b, ab):
            return {'型': '容斥聯', 'a': a, 'b': b, 'ab': ab}
    if 規['問餘數'].search(問句):
        for 鍵 in ('餘數均分', '餘數滿盒'):
            m = 規[鍵].search(前文)
            if m:
                總 = _解數(m.group('總'), 規)
                除 = _解數(m.group('除'), 規)
                if 總 is not None and 除 is not None and (除 > 0):
                    return {'型': '取餘', '總': 總, '除': 除}
        m = 規['合資找零'].search(前文)
        if m:
            人詞 = m.group('人').strip()
            if ',' in 人詞:
                人 = Fraction(3)
            else:
                人 = _解數(人詞, 規)
            每 = _解數(m.group('每'), 規)
            價 = _解數(m.group('價'), 規)
            if None not in (人, 每, 價):
                return {'型': '合資餘', '人': 人, '每': 每, '價': 價}
    m = 規['進位存錢'].search(前文)
    if m and 規['問最少週數'].search(問句):
        總 = _解數(m.group('總'), 規)
        除 = _解數(m.group('除'), 規)
        if 總 is not None and 除 is not None and (除 > 0):
            return {'型': '進位', '總': 總, '除': 除}
    m = 規['進位搭車'].search(前文)
    mq = 規['問需幾車'].search(問句)
    if m and mq:
        總 = _解數(mq.group('總'), 規)
        除 = _解數(m.group('除'), 規)
        if 總 is not None and 除 is not None and (除 > 0):
            return {'型': '進位', '總': 總, '除': 除}
    return None

def 比餘容斥句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    if _解析整題(句列, 規) is None:
        return '比餘容斥句：非本模組題型'
    _清帳(讀者)
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 比餘容斥問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    案 = _解析整題(句列, 規)
    if 案 is None:
        return '比餘容斥問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or 句列)[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登本句數格(簿, idx, s, 規)
    _清帳(讀者)
    數號 = 簿.物號('數')
    型 = 案['型']
    if 型 == '比總求單':
        份和 = _未(簿)
        單份 = _未(簿)
        答格 = _未(簿)
        _加和(簿, 份和, [_常(簿, 案['r1']), _常(簿, 案['r2'])], '比例總份數')
        _加倍(簿, 數號, _常(簿, 案['總']), 份和, 單份, '每份實量')
        _加倍(簿, 數號, 答格, 單份, _常(簿, 案['求']), '所求項實量')
        簿.問 = 答格
        return None
    if 型 == '比單求他':
        單份 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, _常(簿, 案['知']), _常(簿, 案['知份']), 單份, '由已知項求單份')
        _加倍(簿, 數號, 答格, 單份, _常(簿, 案['求份']), '求另一項實量')
        簿.問 = 答格
        return None
    if 型 == '比單求總':
        單份 = _未(簿)
        份和 = _未(簿)
        答格 = _未(簿)
        知份格 = _常(簿, 案['知份'])
        _加倍(簿, 數號, _常(簿, 案['知']), 知份格, 單份, '由已知項求單份')
        _加和(簿, 份和, [知份格, _常(簿, 案['另份'])], '比例總份數')
        _加倍(簿, 數號, 答格, 單份, 份和, '求總量')
        簿.問 = 答格
        return None
    if 型 == '容斥聯':
        合格 = _未(簿)
        答格 = _未(簿)
        _加和(簿, 合格, [_常(簿, 案['a']), _常(簿, 案['b'])], '兩集合人數相加')
        _加和(簿, 合格, [_常(簿, 案['ab']), 答格], '容斥原理求聯集')
        簿.問 = 答格
        return None
    if 型 == '容斥交':
        合格 = _未(簿)
        答格 = _未(簿)
        _加和(簿, 合格, [_常(簿, 案['a']), _常(簿, 案['b'])], '兩集合人數相加')
        _加和(簿, 合格, [_常(簿, 案['u']), 答格], '容斥原理求交集')
        簿.問 = 答格
        return None
    if 型 in ('取餘', '進位'):
        商格 = _未(簿)
        餘格 = _未(簿)
        進格 = _未(簿)
        序 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('整除', 序, 0, _常(簿, 案['總']), _常(簿, 案['除']), 商格, 餘格, 進格, False))
        簿.行角色[序] = '整除餘數與進位'
        簿.問 = 餘格 if 型 == '取餘' else 進格
        return None
    if 型 == '合資餘':
        總格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 總格, _常(簿, 案['人']), _常(簿, 案['每']), '合資總額')
        _加和(簿, 總格, [_常(簿, 案['價']), 答格], '合資購物餘款')
        簿.問 = 答格
        return None
    return '比餘容斥問：未支援子型'
