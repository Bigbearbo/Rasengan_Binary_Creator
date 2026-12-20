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
        角色 = '比較倍' if 規['後接倍'].match(s[尾:]) else '工流複稀'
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
    if not 句列:
        return None
    全文 = ' '.join(句列)
    問句 = 句列[-1]
    if 規['模糊詞'].search(全文):
        return None
    if 規['反比同率詞'].search(全文):
        m1 = 規['反比一組'].search(全文)
        m2 = 規['反比二組'].search(問句)
        if m1 and m2:
            w1 = _解數(m1.group('w1'), 規)
            t1 = _解數(m1.group('t1'), 規)
            w2 = _解數(m2.group('w2'), 規)
            if None not in (w1, t1, w2) and w1 > 0 and (t1 > 0) and (w2 > 0):
                return {'型': '反比工時', 'w1': w1, 't1': t1, 'w2': w2}
    if 規['合作同詞'].search(全文):
        mc = 規['合作雙時'].search(全文)
        if mc:
            a = _解數(mc.group('a'), 規)
            b = _解數(mc.group('b'), 規)
            if None not in (a, b) and a > 0 and (b > 0):
                return {'型': '合作工率', 'a': a, 'b': b}
    if 規['雙管問滿'].search(問句):
        mcap = 規['雙管容量'].search(全文)
        mrin = 規['雙管進率'].search(全文)
        mrout = 規['雙管排率'].search(全文)
        if mcap and mrin and mrout:
            cap = _解數(mcap.group('cap'), 規)
            rin = _解數(mrin.group('rin'), 規)
            rout = _解數(mrout.group('rout'), 規)
            if None not in (cap, rin, rout) and cap > 0 and (rin > rout):
                return {'型': '雙管注排', 'cap': cap, 'rin': rin, 'rout': rout}
    if 規['稀釋問濃'].search(問句):
        mv = 規['稀釋原液'].search(全文)
        mw = 規['稀釋純水'].search(全文)
        if mv and mw:
            v = _解數(mv.group('v'), 規)
            c = _解數(mv.group('c'), 規)
            w = _解數(mw.group('w1') or mw.group('w2'), 規)
            if None not in (v, c, w) and v > 0 and (w >= 0) and (c >= 0):
                return {'型': '濃度稀釋', 'v': v, 'c': c, 'w': w}
    if 規['複利詞'].search(全文) and 規['複利兩年'].search(問句):
        mp = 規['複利本金'].search(全文)
        mr = 規['複利利率'].search(全文)
        if mp and mr:
            p = _解數(mp.group('p'), 規)
            r = _解數(mr.group('r'), 規)
            if None not in (p, r) and p > 0 and (r >= 0):
                return {'型': '複利兩年', 'p': p, 'r': r}
    if 規['儲蓄問週'].search(問句):
        mi = 規['儲蓄初量'].search(全文)
        mr = 規['儲蓄週率'].search(全文)
        mg = 規['儲蓄目標'].search(全文)
        if mi and mr and mg:
            init = _解數(mi.group('init'), 規)
            rate = _解數(mr.group('rate'), 規)
            goal = _解數(mg.group('goal'), 規)
            if None not in (init, rate, goal) and rate > 0 and (goal >= init):
                return {'型': '儲蓄週數', 'init': init, 'rate': rate, 'goal': goal}
    return None

def 工流複句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    if _解析整題(句列, 規) is None:
        return '工流複句：非本模組題型'
    _清帳(讀者)
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 工流複問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    案 = _解析整題(句列, 規)
    if 案 is None:
        return '工流複問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or 句列)[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登本句數格(簿, idx, s, 規)
    _清帳(讀者)
    數號 = 簿.物號('數')
    型 = 案['型']
    if 型 == '反比工時':
        總工 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 總工, _常(簿, 案['w1']), _常(簿, 案['t1']), '總工作量 = 原人數 × 原天數')
        _加倍(簿, 數號, 總工, _常(簿, 案['w2']), 答格, '新天數 = 總工作量 ÷ 新人數')
        簿.問 = 答格
        return None
    if 型 == '合作工率':
        積格 = _未(簿)
        和格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 積格, _常(簿, 案['a']), _常(簿, 案['b']), '時間乘積')
        _加和(簿, 和格, [_常(簿, 案['a']), _常(簿, 案['b'])], '時間總和')
        _加倍(簿, 數號, 積格, 答格, 和格, '合作時間 = ab ÷ (a+b)')
        簿.問 = 答格
        return None
    if 型 == '雙管注排':
        淨率 = _未(簿)
        答格 = _未(簿)
        _加和(簿, _常(簿, 案['rin']), [_常(簿, 案['rout']), 淨率], '淨進水率 = 進率 - 排率')
        _加倍(簿, 數號, _常(簿, 案['cap']), 答格, 淨率, '注滿時間 = 容量 ÷ 淨率')
        簿.問 = 答格
        return None
    if 型 == '濃度稀釋':
        溶質 = _未(簿)
        新量 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 溶質, _常(簿, 案['v']), _常(簿, 案['c']), '溶質守恆 = 原液量 × 原濃度')
        _加和(簿, 新量, [_常(簿, 案['v']), _常(簿, 案['w'])], '新總液量 = 原液量 + 加水量')
        _加倍(簿, 數號, 溶質, 新量, 答格, '新濃度 = 溶質 ÷ 新總液量')
        簿.問 = 答格
        return None
    if 型 == '複利兩年':
        百格 = _常(簿, Fraction(100))
        率格 = _未(簿)
        年一倍 = _未(簿)
        年一 = _未(簿)
        年二倍 = _未(簿)
        答格 = _未(簿)
        _加和(簿, 率格, [百格, _常(簿, 案['r'])], '年成長倍分子 = 100 + r')
        _加倍(簿, 數號, 年一倍, _常(簿, 案['p']), 率格, '第一年×100')
        _加倍(簿, 數號, 年一倍, 年一, 百格, '第一年本利和')
        _加倍(簿, 數號, 年二倍, 年一, 率格, '第二年×100')
        _加倍(簿, 數號, 年二倍, 答格, 百格, '第二年本利和')
        簿.問 = 答格
        return None
    if 型 == '儲蓄週數':
        差額 = _未(簿)
        答格 = _未(簿)
        _加和(簿, _常(簿, 案['goal']), [_常(簿, 案['init']), 差額], '尚需儲蓄 = 目標 - 初始')
        _加倍(簿, 數號, 差額, 答格, _常(簿, 案['rate']), '所需週數 = 尚需儲蓄 ÷ 週儲蓄')
        簿.問 = 答格
        return None
    return '工流複問：未支援題型'
