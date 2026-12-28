# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_正 = {k: re.compile(v) for k, v in _表['正則'].items()}
_分表 = _表['分數詞表']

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

def _解分數(raw: str):
    s = re.sub('\\s+', ' ', raw.strip().lower())
    if s in _分表:
        return F(_分表[s])
    m = re.match('^(\\d+)/(\\d+)$', s)
    if m and int(m.group(2)) != 0:
        return F(int(m.group(1)), int(m.group(2)))
    return None

def _登全數(讀者, 量名: str, 物: str, 角色: str):
    import 每句出事實 as M
    句們 = getattr(讀者, '句們', None) or []
    for idx in range(len(句們) - 1):
        for x in M._數們(句們[idx]):
            讀者.登記(idx, x, 量名, '', 物, 角色, '')

def 讀(讀者, 句號: int, 句: str):
    import 教材
    if getattr(讀者, '_幾何應用已吃', False):
        return None
    if 句號 != 0:
        return '不歸'
    body, q_full = _拆原文(讀者)
    if not body:
        return '不歸'
    模擬函 = 教材.模擬('幾何應用')
    if 模擬函 is None:
        return '不歸：模擬教材 幾何應用 沒上線'
    結構 = None
    m_sc = _正['邊長縮放'].search(body)
    if m_sc:
        m_p = _正['正方周'].search(body)
        m_a = _正['正方面'].search(body)
        if m_p or m_a:
            m_f = _正['圍籬單價'].search(body)
            結構 = {'型': '正方縮放', 'perim': F(m_p.group('perim')) if m_p else None, 'area': F(m_a.group('area')) if m_a else None, 'dir': m_sc.group('dir').lower(), 'pct': F(m_sc.group('pct')), 'fence_price': F(m_f.group('price')) if m_f else None, 'unit': 'meter'}
    if 結構 is None:
        m_box = _正['長方體公分'].search(body)
        if m_box and (_正['分數滿水'].search(body) or _正['進水排水'].search(body) or re.search('(?i)\\bvolume\\s+in\\s+liters\\b', q_full)):
            m_fr = _正['分數滿水'].search(body) or (_正['分數滿'].search(body) if '分數滿' in _正 else None)
            m_td = _正['進水排水'].search(body)
            frac = None
            if m_fr:
                frac = _解分數(m_fr.group('frac'))
                if frac is None:
                    return '【規則守門】水箱滿水分數無法解析'
            結構 = {'型': '水箱公升', 'l': F(m_box.group('l')), 'w': F(m_box.group('w')), 'h': F(m_box.group('h')), 'frac': frac, 'r_in': F(m_td.group('r_in')) if m_td else None, 'r_out': F(m_td.group('r_out')) if m_td else None, 'unit': 'liter', '空': bool('空箱' in _正 and _正['空箱'].search(body)), '有初始詞': bool('初始狀態詞' in _正 and _正['初始狀態詞'].search(body))}
    if 結構 is None:
        m_rect = _正['矩形長寬'].search(body)
        m_f = _正['圍籬單價'].search(body)
        if m_rect and m_f:
            m_g = _正['門寬'].search(body)
            結構 = {'型': '矩形圍籬', 'l': F(m_rect.group('l')), 'w': F(m_rect.group('w')), 'price': F(m_f.group('price')), 'gate': F(m_g.group('gate')) if m_g else F(0), 'unit': 'meter'}
    if 結構 is None:
        m_a = _正['正方面'].search(body)
        m_t = _正['方磚公分'].search(body)
        if m_a and m_t and re.search('(?i)\\bmeters?\\b', m_a.group('u_len')):
            結構 = {'型': '鋪磚換算', 'area_m2': F(m_a.group('area')), 'tile_cm': F(m_t.group('tile')), 'unit': 'meter'}
    if 結構 is None:
        return '不歸'
    結構['問型'] = _表['問型']
    結構['問全文'] = q_full
    因 = 模擬函(讀者, 句號, 句, 結構)
    if 因:
        return 因
    讀者._幾何應用已吃 = True
    _登全數(讀者, 結構.get('_登量') or '目標量', 結構['unit'], '幾何應用數')
    return None
