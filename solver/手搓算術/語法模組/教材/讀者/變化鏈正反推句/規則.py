# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名 = _表['名']
_正 = {k: re.compile(v) for k, v in _表['正則'].items()}
_增詞 = set(_表['增動詞'])
_減詞 = set(_表['減動詞'])
_有號域 = _表['有號領域']

def _方向(tok: str) -> str:
    s = re.sub('\\s+', ' ', (tok or '').strip().lower())
    if s in _減詞:
        return '減'
    return '增'

def _拆原文(讀者):
    orig = (getattr(讀者, '原文', '') or '').strip()
    if orig:
        mq = re.search('(?:^|[.!?]\\s+)([^?!.]*\\?)\\s*$', orig)
        if mq:
            return (orig[:mq.start(1)].strip(), mq.group(1).strip())
        return (orig, '')
    句們 = getattr(讀者, '句們', None) or []
    return (' '.join(句們[:-1]), 句們[-1] if 句們 else '')

def _登全數(讀者, 量名: str, 物: str, 角色: str):
    import 每句出事實 as M
    句們 = getattr(讀者, '句們', None) or []
    for idx in range(len(句們) - 1):
        for x in M._數們(句們[idx]):
            讀者.登記(idx, x, 量名, '', 物, 角色, '')

def _是否問(q: str, 問型名: str) -> bool:
    return any((re.search(p, q) for p in _表['問型'][問型名]))

def _建鏈(讀者, 句號: int, 初值, 終值, 事件們: list, 可負: bool, unit: str, 問類: str):
    import 教材
    import 子表
    簿 = 讀者.簿
    表 = 子表.取(簿)
    t = 讀者.t + 1
    讀者.t = t
    物 = 簿.物號(unit)
    新增ID = []
    態們 = [簿.新量名('初態')]
    簿.量名[態們[0]] = 初值
    if 可負:
        簿.量註[態們[0]] = '可負'
    步額表 = {}
    for i, ev in enumerate(事件們, 1):
        前 = 態們[-1]
        後 = 簿.新量名(f'態{i}')
        簿.量名[後] = 終值 if i == len(事件們) and 終值 is not None else None
        if 可負:
            簿.量註[後] = '可負'
        種, 方向, 數 = (ev[0], ev[1], ev[2])
        標 = ev[3] if len(ev) > 3 else ''
        if 種 == 'pct':
            if 數 < 0 or (方向 == '減' and 數 >= F(100)):
                return '【規則守門】變化百分比不合法'
            百 = 簿.新量名(f'變百{i}')
            額 = 簿.新量名(f'變額{i}')
            簿.量名[百], 簿.量名[額] = (None, None)
            id1, id2, id3 = (f'CC{句號}p{i}a', f'CC{句號}p{i}b', f'CC{句號}p{i}c')
            簿.事實.append(('比較', id1, t, 百, 前, 物, '倍', 數))
            簿.事實.append(('比較', id2, t, 百, 額, 物, '倍', F(100)))
            if 方向 == '增':
                簿.事實.append(('加總', id3, t, 後, [前, 額]))
            else:
                簿.事實.append(('加總', id3, t, 前, [後, 額]))
            新增ID.extend([id1, id2, id3])
            if 標:
                步額表[標] = 額
        elif 種 == 'add':
            if 數 < 0:
                return '【規則守門】變化量不可為負'
            額 = 簿.新量名(f'定額{i}')
            簿.量名[額] = 數
            id1 = f'CC{句號}a{i}'
            if 方向 == '增':
                簿.事實.append(('加總', id1, t, 後, [前, 額]))
            else:
                簿.事實.append(('加總', id1, t, 前, [後, 額]))
            新增ID.append(id1)
            if 標:
                步額表[標] = 額
        態們.append(後)
    if 問類 == '問差額':
        差 = 簿.新量名('狀態差額')
        簿.量名[差] = None
        if 可負:
            簿.量註[差] = '可負'
        終態 = 簿.新量名('終態')
        簿.量名[終態] = 終值
        if 可負:
            簿.量註[終態] = '可負'
        idd = f'CC{句號}df'
        簿.事實.append(('加總', idd, t, 終態, [態們[0], 差]))
        新增ID.append(idd)
        目標 = 差
        問標 = [{'問型': _表['問型']['問差額'], '量': 差}]
    elif 問類 == '問稅額' and 'tax' in 步額表:
        目標 = 步額表['tax']
        問標 = [{'問型': _表['問型']['問稅額'], '量': 目標}]
    elif 問類 in ('問淨降率', '問淨升率'):
        比物 = 簿.物號('percent')
        淨差 = 簿.新量名('淨差額')
        淨百 = 簿.新量名('淨差百')
        淨率 = 簿.新量名('淨變率')
        簿.量名[淨差], 簿.量名[淨百], 簿.量名[淨率] = (None, None, None)
        idn1, idn2, idn3 = (f'CC{句號}nd', f'CC{句號}nb', f'CC{句號}nr')
        if 問類 == '問淨降率':
            簿.事實.append(('加總', idn1, t, 態們[0], [態們[-1], 淨差]))
        else:
            簿.事實.append(('加總', idn1, t, 態們[-1], [態們[0], 淨差]))
        簿.事實.append(('比較', idn2, t, 淨百, 淨差, 比物, '倍', F(100)))
        簿.事實.append(('比較', idn3, t, 淨百, 態們[0], 比物, '倍', 淨率))
        新增ID.extend([idn1, idn2, idn3])
        目標 = 淨率
        問標 = [{'問型': _表['問型']['問淨變率'], '量': 淨率}]
    else:
        目標 = 態們[0] if 問類 == '問原態' else 態們[-1]
        問標 = [{'問型': _表['問型']['問原態'], '量': 態們[0]}, {'問型': _表['問型']['問終態'], '量': 態們[-1]}]
    for fid in 新增ID:
        教材.註(簿, fid, _名)
    讀者.教材問標 = list(getattr(讀者, '教材問標', None) or []) + 問標
    表.標展開('變化鏈', '已吃')
    _登全數(讀者, 目標, unit, '變化鏈數')
    return None

def 讀(讀者, 句號: int, 句: str):
    import 子表
    表 = 子表.取(讀者.簿)
    if 表.展開過('變化鏈', '已吃'):
        return None
    if 句號 != 0:
        return '不歸'
    body, q = _拆原文(讀者)
    if not body:
        return '不歸'
    low = (body + ' ' + q).lower()
    可負 = any((k in low for k in _有號域))
    m = _正['逆推折券稅'].search(body)
    if m and _是否問(q, '問原態'):
        evs = [('pct', _方向(m.group('k1')), F(m.group('p1')), 'discount'), ('add', '減', F(m.group('c2')), 'coupon'), ('pct', _方向(m.group('k3')), F(m.group('p3')), 'tax')]
        return _建鏈(讀者, 句號, None, F(m.group('v')), evs, False, 'dollar', '問原態')
    m_i0 = _正['初態價'].search(body)
    m_3 = _正['正推折券稅'].search(body)
    if m_i0 and m_3:
        evs = [('pct', _方向(m_3.group('k1')), F(m_3.group('p1')), 'discount'), ('add', '減', F(m_3.group('c2')), 'coupon'), ('pct', _方向(m_3.group('k3')), F(m_3.group('p3')), 'tax')]
        if _是否問(q, '問稅額'):
            return _建鏈(讀者, 句號, F(m_i0.group('v')), None, evs, False, 'dollar', '問稅額')
        m_nr = re.search(_表['問型']['問淨變率'][0], q)
        if m_nr:
            wk = '問淨降率' if m_nr.group('dir').lower() in ('lower', 'less', 'cheaper') else '問淨升率'
            return _建鏈(讀者, 句號, F(m_i0.group('v')), None, evs, False, 'dollar', wk)
        if _是否問(q, '問終態'):
            return _建鏈(讀者, 句號, F(m_i0.group('v')), None, evs, False, 'dollar', '問終態')
    m_2 = _正['正推折稅'].search(body)
    if m_i0 and m_2:
        evs = [('pct', _方向(m_2.group('k1')), F(m_2.group('p1')), 'discount'), ('pct', _方向(m_2.group('k2')), F(m_2.group('p2')), 'tax')]
        if _是否問(q, '問稅額'):
            return _建鏈(讀者, 句號, F(m_i0.group('v')), None, evs, False, 'dollar', '問稅額')
        m_nr = re.search(_表['問型']['問淨變率'][0], q)
        if m_nr:
            wk = '問淨降率' if m_nr.group('dir').lower() in ('lower', 'less', 'cheaper') else '問淨升率'
            return _建鏈(讀者, 句號, F(m_i0.group('v')), None, evs, False, 'dollar', wk)
        if _是否問(q, '問終態'):
            return _建鏈(讀者, 句號, F(m_i0.group('v')), None, evs, False, 'dollar', '問終態')
    m = _正['終態折稅逆推'].search(body)
    if m and _是否問(q, '問原態'):
        evs = [('pct', _方向(m.group('k1')), F(m.group('p1'))), ('pct', _方向(m.group('k2')), F(m.group('p2')))]
        return _建鏈(讀者, 句號, None, F(m.group('v')), evs, False, 'dollar', '問原態')
    m = _正['終態單稅逆推'].search(body)
    if m and _是否問(q, '問原態'):
        evs = [('pct', _方向(m.group('k1')), F(m.group('p1')))]
        return _建鏈(讀者, 句號, None, F(m.group('v')), evs, False, 'dollar', '問原態')
    m = _正['終態數值逆推'].search(body)
    if m and _是否問(q, '問原態'):
        evs = [('pct', _方向(m.group('d1')), F(m.group('p1'))), ('add', _方向(m.group('d2')), F(m.group('c2')))]
        return _建鏈(讀者, 句號, None, F(m.group('v')), evs, False, 'liter', '問原態')
    m_i = _正['初態價'].search(body)
    m_b = _正['單步前加稅'].search(body)
    if m_i and m_b and _是否問(q, '問終態'):
        evs = [('pct', _方向(m_b.group('k1')), F(m_b.group('p1')))]
        return _建鏈(讀者, 句號, F(m_i.group('v')), None, evs, False, 'dollar', '問終態')
    m_d2 = _正['雙步百分變化'].search(body)
    if m_i and m_d2 and _是否問(q, '問終態'):
        evs = [('pct', _方向(m_d2.group('d1')), F(m_d2.group('p1'))), ('pct', _方向(m_d2.group('d2')), F(m_d2.group('p2')))]
        return _建鏈(讀者, 句號, F(m_i.group('v')), None, evs, False, 'dollar', '問終態')
    m_d = _正['單步降價'].search(body)
    if m_i and m_d and _是否問(q, '問終態') and (not re.search('(?i)\\band\\s+then\\b', body)):
        evs = [('pct', _方向(m_d.group('d1')), F(m_d.group('p1')))]
        return _建鏈(讀者, 句號, F(m_i.group('v')), None, evs, False, 'dollar', '問終態')
    m_ev = _正['有號雙變'].search(body)
    if 可負 and m_ev and _是否問(q, '問終態'):
        初 = None
        unit = 'liter'
        m_nt = _正['初態負溫'].search(body)
        m_pt = _正['初態正負溫'].search(body)
        m_el = _正['初態海下'].search(body)
        m_ba = _正['初態帳戶'].search(body)
        if m_nt:
            初 = -F(m_nt.group('v'))
        elif m_el:
            初, unit = (-F(m_el.group('v')), 'meter')
        elif m_ba:
            初, unit = (F(m_ba.group('v')), 'dollar')
        elif m_pt:
            初 = F(m_pt.group('v'))
        if 初 is not None:
            evs = [('add', _方向(m_ev.group('v1')), F(m_ev.group('n1'))), ('add', _方向(m_ev.group('v2')), F(m_ev.group('n2')))]
            return _建鏈(讀者, 句號, 初, None, evs, True, unit, '問終態')
    m_t0 = _正['初態正負溫'].search(body)
    m_t1 = _正['末態正負溫'].search(body)
    if 可負 and m_t0 and m_t1 and _是否問(q, '問差額'):
        return _建鏈(讀者, 句號, F(m_t0.group('v')), F(m_t1.group('v')), [], True, 'liter', '問差額')
    return '不歸'
