# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_正 = {k: re.compile(v) for k, v in _表['正則'].items()}
_數詞 = _表['數詞表']

def _拆原文(讀者):
    orig = (getattr(讀者, '原文', '') or '').strip()
    if not orig:
        句們 = getattr(讀者, '句們', None) or []
        orig = ' '.join(句們)
    mq = re.search('(?:^|[.!?]\\s+)([^?!.]*\\?)\\s*$', orig)
    if mq:
        body = orig[:mq.start(1)].strip()
        q = mq.group(1).strip()
    else:
        句們 = getattr(讀者, '句們', None) or []
        body = ' '.join(句們[:-1])
        q = 句們[-1] if 句們 else ''
    return (body, q)

def _讀數(raw: str):
    s = raw.strip().lower()
    if s in _數詞:
        return F(_數詞[s])
    return F(s)

def _登全數(讀者, 量名: str, 物: str, 角色: str):
    import 每句出事實 as M
    句們 = getattr(讀者, '句們', None) or []
    for idx in range(len(句們) - 1):
        for x in M._數們(句們[idx]):
            讀者.登記(idx, x, 量名, '', 物, 角色, '')

def 讀(讀者, 句號: int, 句: str):
    import 教材
    import 每句出事實 as M
    if getattr(讀者, '_雙流合作已吃', False):
        return None
    if 句號 != 0:
        return '不歸'
    body, q_full = _拆原文(讀者)
    if not body:
        return '不歸'
    模擬函 = 教材.模擬('雙流合作')
    if 模擬函 is None:
        return '不歸：模擬教材 雙流合作 沒上線'
    結構 = None
    m_c1 = _正['追及首速'].search(body)
    m_c2 = _正['追及次速'].search(body)
    if m_c1 and m_c2 and re.search('(?i)\\bcatch\\s+up\\b', q_full):
        ud1, ud2 = (M._幹(m_c1.group('ud1')), M._幹(m_c2.group('ud2')))
        ut1, ut2, uht = (M._幹(m_c1.group('ut1')), M._幹(m_c2.group('ut2')), M._幹(m_c2.group('uht')))
        if not (ud1 == ud2 and ut1 == ut2 == uht):
            return '【規則守門】追及題的距離或時間單位不一致'
        結構 = {'型': '同向追及', 'v1': F(m_c1.group('v1')), 'v2': F(m_c2.group('v2')), 'ht': _讀數(m_c2.group('ht')), 'unit': ud1, 't_unit': ut1}
    if 結構 is None:
        m_in = _正['進水句'].search(body)
        m_out = _正['排水句'].search(body)
        if m_in and m_out and (not re.search('(?i)\\b(?:initially\\s+contains?|starts?\\s+with|already\\s+(?:has|contains?))\\b', body)):
            u1, u2 = (M._幹(m_in.group('u1')), M._幹(m_out.group('u2')))
            ut1, ut2 = (M._幹(m_in.group('ut1')), M._幹(m_out.group('ut2')))
            if not (u1 == u2 and ut1 == ut2):
                return '【規則守門】進排水管的容量或時間單位不一致'
            m_vol = _正['進排目標量問'].search(q_full)
            m_dur = _正['進排給時'].search(body)
            if m_vol:
                if M._幹(m_vol.group('uv')) != u1:
                    return '【規則守門】目標水量單位與進排水單位不一致'
                結構 = {'型': '進排求時', 'r1': F(m_in.group('r1')), 'r2': F(m_out.group('r2')), 'vol': F(m_vol.group('vol')), 'unit': u1, 't_unit': ut1}
            elif m_dur:
                if M._幹(m_dur.group('ud')) != ut1:
                    return '【規則守門】運作時間單位與進排水時間單位不一致'
                結構 = {'型': '進排求量', 'r1': F(m_in.group('r1')), 'r2': F(m_out.group('r2')), 'dur': F(m_dur.group('dur')), 'unit': u1, 't_unit': ut1}
            else:
                return '【規則守門】進排水題缺少目標水量或運作時間'
    if 結構 is None:
        m_m1 = _正['雙機甲'].search(body)
        m_m2 = _正['雙機乙'].search(body)
        if m_m1 and m_m2:
            i1, i2 = (M._幹(m_m1.group('item1')), M._幹(m_m2.group('item2')))
            ut1, ut2 = (M._幹(m_m1.group('ut1')), M._幹(m_m2.group('ut2')))
            if not (i1 == i2 and ut1 == ut2):
                return '【規則守門】兩台機器的產出物件或時間單位不一致'
            m_dur = _正['雙機同作時'].search(body)
            m_qty = _正['雙機目標量問'].search(q_full)
            if m_dur:
                if M._幹(m_dur.group('ud')) != ut1:
                    return '【規則守門】合作時間單位與機器產率時間單位不一致'
                結構 = {'型': '雙機求量', 'r1': F(m_m1.group('r1')), 'r2': F(m_m2.group('r2')), 'dur': F(m_dur.group('dur')), 'unit': i1, 't_unit': ut1}
            elif m_qty:
                if M._幹(m_qty.group('itemq')) != i1:
                    return '【規則守門】目標產出物件與機器產出不一致'
                結構 = {'型': '雙機求時', 'r1': F(m_m1.group('r1')), 'r2': F(m_m2.group('r2')), 'qty': F(m_qty.group('qty')), 'unit': i1, 't_unit': ut1}
            else:
                return '【規則守門】雙機合作題缺少合作時間或目標產量'
    if 結構 is None:
        m_av = _正['兩段均速'].search(body)
        if m_av and re.search('(?i)\\baverage\\s+speed\\b', q_full):
            ud1, ud2 = (M._幹(m_av.group('ud1')), M._幹(m_av.group('ud2')))
            ut1, ut2 = (M._幹(m_av.group('ut1')), M._幹(m_av.group('ut2')))
            u1, u2 = (M._幹(m_av.group('u1')), M._幹(m_av.group('u2')))
            if not (ud1 == ud2 and ut1 == ut2 == u1 == u2):
                return '【規則守門】兩段行程的距離或時間單位不一致'
            結構 = {'型': '兩段均速', 'v1': F(m_av.group('v1')), 't1': F(m_av.group('t1')), 'v2': F(m_av.group('v2')), 't2': F(m_av.group('t2')), 'unit': ud1, 't_unit': ut1}
    if 結構 is None:
        return '不歸'
    結構['問型'] = _表['問型']
    結構['問全文'] = q_full
    因 = 模擬函(讀者, 句號, 句, 結構)
    if 因:
        return 因
    讀者._雙流合作已吃 = True
    _登全數(讀者, 結構.get('_登量') or '目標量', 結構['unit'], '雙流合作數')
    return None
