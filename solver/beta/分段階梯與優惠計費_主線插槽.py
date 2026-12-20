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

def _解數(s: Optional[str], 規: Dict[str, Any]) -> Optional[Fraction]:
    if not s:
        return None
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
        if 句列:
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
        角色 = '比較倍' if 規['後接倍'].match(s[尾:]) else '分段計費'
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
    if not 規['問金額'].search(問句):
        return None
    m1 = 規['首段超額費1'].search(前文)
    mt = 規['總時數問'].search(問句)
    if m1 and mt:
        base = _解數(m1.group('base'), 規)
        first = _解數(m1.group('first'), 規)
        rate = _解數(m1.group('rate'), 規)
        tot = _解數(mt.group('tot'), 規)
        if None not in (base, first, rate, tot) and first > 0 and (tot >= 0):
            return {'型': '首段超額', 'base': base, 'first': first, 'rate': rate, 'tot': tot}
    m2 = 規['階梯時薪1'].search(前文) or 規['階梯時薪2'].search(前文)
    mw = 規['工時問'].search(問句)
    if m2 and mw:
        r1 = _解數(m2.group('r1'), 規)
        h0 = _解數(m2.group('h0'), 規)
        r2 = _解數(m2.group('r2'), 規)
        tot = _解數(mw.group('t1') or mw.group('t2') or mw.group('t3'), 規)
        if None not in (r1, h0, r2, tot) and h0 > 0 and (tot >= 0):
            return {'型': '階梯加班', 'r1': r1, 'h0': h0, 'r2': r2, 'tot': tot}
    mb = 規['買送詞'].search(全文)
    if mb:
        mp = 規['買送單價'].search(全文)
        mn = 規['買送總數'].search(全文)
        if mp and mn:
            m = _解數(mb.group('m'), 規)
            g = _解數(mb.group('g'), 規)
            p = _解數(mp.group('p'), 規)
            tot = _解數(mn.group('tot'), 規)
            if None not in (m, g, p, tot) and m > 0 and (g > 0) and (tot > 0):
                return {'型': '買M送G', 'm': m, 'g': g, 'p': p, 'tot': tot}
    mp = 規['滿額單價'].search(全文)
    md = 規['滿額門檻1'].search(全文)
    mn = 規['滿額數量'].search(全文)
    if mp and md and mn:
        p = _解數(mp.group('p'), 規)
        d = _解數(md.group('d1') or md.group('d2') or md.group('d3'), 規)
        th = _解數(md.group('th1') or md.group('th2') or md.group('th3'), 規)
        n = _解數(mn.group('n'), 規)
        if None not in (p, d, th, n) and p > 0 and (n > 0):
            return {'型': '滿額折抵', 'p': p, 'd': d, 'th': th, 'n': n}
    return None

def 分階計句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    if _解析整題(句列, 規) is None:
        return '分階計句：非本模組題型'
    _清帳(讀者)
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 分階計問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    案 = _解析整題(句列, 規)
    if 案 is None:
        return '分階計問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or 句列)[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登本句數格(簿, idx, s, 規)
    _清帳(讀者)
    數號 = 簿.物號('數')
    型 = 案['型']
    if 型 == '首段超額':
        if 案['tot'] <= 案['first']:
            簿.問 = _常(簿, 案['base'])
            return None
        超時 = _未(簿)
        超費 = _未(簿)
        答格 = _未(簿)
        _加和(簿, _常(簿, 案['tot']), [_常(簿, 案['first']), 超時], '超額時數 = 總時 - 首段時')
        _加倍(簿, 數號, 超費, 超時, _常(簿, 案['rate']), '超額費 = 超額時 × 超額率')
        _加和(簿, 答格, [_常(簿, 案['base']), 超費], '總費 = 首段費 + 超額費')
        簿.問 = 答格
        return None
    if 型 == '階梯加班':
        if 案['tot'] <= 案['h0']:
            答格 = _未(簿)
            _加倍(簿, 數號, 答格, _常(簿, 案['tot']), _常(簿, 案['r1']), '常規總薪')
            簿.問 = 答格
            return None
        加時 = _未(簿)
        常薪 = _未(簿)
        加薪 = _未(簿)
        答格 = _未(簿)
        _加和(簿, _常(簿, 案['tot']), [_常(簿, 案['h0']), 加時], '加班時數 = 總時 - 常規時')
        _加倍(簿, 數號, 常薪, _常(簿, 案['h0']), _常(簿, 案['r1']), '常規薪資')
        _加倍(簿, 數號, 加薪, 加時, _常(簿, 案['r2']), '加班薪資')
        _加和(簿, 答格, [常薪, 加薪], '總薪資 = 常規薪 + 加班薪')
        簿.問 = 答格
        return None
    if 型 == '買M送G':
        組大小 = _未(簿)
        商格 = _未(簿)
        餘格 = _未(簿)
        進格 = _未(簿)
        組付數 = _未(簿)
        實付數 = _未(簿)
        答格 = _未(簿)
        _加和(簿, 組大小, [_常(簿, 案['m']), _常(簿, 案['g'])], '每組件數 = 買M + 送G')
        序 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('整除', 序, 0, _常(簿, 案['tot']), 組大小, 商格, 餘格, 進格, False))
        簿.行角色[序] = '買送分組整除'
        _加倍(簿, 數號, 組付數, 商格, _常(簿, 案['m']), '整組計費件數')
        _加和(簿, 實付數, [組付數, 餘格], '實付件數 = 整組計費 + 餘件')
        _加倍(簿, 數號, 答格, 實付數, _常(簿, 案['p']), '總價 = 實付件數 × 單價')
        簿.問 = 答格
        return None
    if 型 == '滿額折抵':
        原總 = _未(簿)
        _加倍(簿, 數號, 原總, _常(簿, 案['n']), _常(簿, 案['p']), '原總價 = 數量 × 單價')
        if 案['n'] * 案['p'] >= 案['th']:
            答格 = _未(簿)
            _加和(簿, 原總, [答格, _常(簿, 案['d'])], '實付 = 原總價 - 滿額折扣')
            簿.問 = 答格
        else:
            簿.問 = 原總
        return None
    return '分階計問：未支援題型'
