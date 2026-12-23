# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名 = _表['名']
_正 = {k: re.compile(v) for k, v in _表['正則'].items()}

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

def 讀(讀者, 句號: int, 句: str):
    import 教材
    import 子表
    表 = 子表.取(讀者.簿)
    if 表.展開過('容器層級', '已吃'):
        return None
    if 句號 != 0:
        return '不歸'
    body, q = _拆原文(讀者)
    if not body:
        return '不歸'
    簿 = 讀者.簿
    t = 讀者.t + 1
    物 = 簿.物號('個')
    新增ID = []
    問標 = []
    登量 = None
    m_lb = _正['散裝整箱'].search(body)
    m_op = _正['開箱'].search(body)
    if m_lb and m_op:
        loose, boxes, per_box, opened = (F(m_lb.group('loose')), F(m_lb.group('boxes')), F(m_lb.group('per')), F(m_op.group('opened')))
        if loose < 0 or boxes < 0 or per_box <= 0 or (opened < 0) or (opened > boxes):
            return '【規則守門】開箱數不可超過現有箱數或為負'
        讀者.t = t
        原散, 原箱, 開箱 = (簿.新量名('原散裝'), 簿.新量名('原箱數'), 簿.新量名('開箱數'))
        箱總, 拆出, 現散, 全總 = (簿.新量名('原箱內總量'), 簿.新量名('拆出量'), 簿.新量名('現散裝'), 簿.新量名('全部總量'))
        簿.量名[原散], 簿.量名[原箱], 簿.量名[開箱] = (loose, boxes, opened)
        for nm in (箱總, 拆出, 現散, 全總):
            簿.量名[nm] = None
        id1, id2, id3, id4 = (f'CT{句號}bt', f'CT{句號}op', f'CT{句號}ls', f'CT{句號}all')
        簿.事實.append(('比較', id1, t, 箱總, 原箱, 物, '倍', per_box))
        簿.事實.append(('比較', id2, t, 拆出, 開箱, 物, '倍', per_box))
        簿.事實.append(('加總', id3, t, 現散, [原散, 拆出]))
        簿.事實.append(('加總', id4, t, 全總, [原散, 箱總]))
        新增ID.extend([id1, id2, id3, id4])
        問標.append({'問型': _表['問型']['問散裝'], '量': 現散})
        問標.append({'問型': _表['問型']['問總數'], '量': 全總})
        登量 = 現散 if _是否問(q, '問散裝') else 全總
    if 登量 is None:
        m_sh = _正['層級簡寫'].search(body)
        if m_sh:
            c1, c2, c3 = (F(m_sh.group('c1')), F(m_sh.group('c2')), F(m_sh.group('c3')))
        else:
            m1, m2, m3 = (_正['層級分句箱'].search(body), _正['層級分句盒'].search(body), _正['層級分句件'].search(body))
            if m1 and m2 and m3:
                c1, c2, c3 = (F(m1.group('c1')), F(m2.group('c2')), F(m3.group('c3')))
            else:
                c1 = c2 = c3 = None
        if c1 is not None:
            if c1 < 0 or c2 <= 0 or c3 <= 0:
                return '【規則守門】層級容器數量須合法'
            m_init = _正['初量'].search(body)
            m_out = _正['流出'].search(body)
            init = F(m_init.group('init')) if m_init else F(0)
            out = F(m_out.group('out')) if m_out else None
            if init < 0 or (out is not None and out < 0):
                return '【規則守門】初量或流出量不可為負'
            import 每句出事實 as M
            身句 = (getattr(讀者, '句們', None) or [])[:-1]
            用 = 3 + (m_init is not None) + (m_out is not None)
            if sum((len(M._數們(x)) for x in 身句)) > 用:
                return '不歸'
            讀者.t = t
            初 = 簿.新量名('原有量')
            箱, 每箱盒, 每盒件 = (簿.新量名('外箱數'), 簿.新量名('每箱盒數'), 簿.新量名('每盒件數'))
            總盒, 進貨, 進後 = (簿.新量名('總盒數'), 簿.新量名('進貨量'), 簿.新量名('進貨後量'))
            簿.量名[初], 簿.量名[箱], 簿.量名[每箱盒], 簿.量名[每盒件] = (init, c1, c2, c3)
            簿.量名[總盒], 簿.量名[進貨], 簿.量名[進後] = (None, None, None)
            id1, id2, id3 = (f'CT{句號}b', f'CT{句號}i', f'CT{句號}t')
            簿.事實.append(('比較', id1, t, 總盒, 箱, 物, '倍', 每箱盒))
            簿.事實.append(('比較', id2, t, 進貨, 總盒, 物, '倍', 每盒件))
            簿.事實.append(('加總', id3, t, 進後, [初, 進貨]))
            新增ID.extend([id1, id2, id3])
            if out is not None:
                售, 剩 = (簿.新量名('流出量'), 簿.新量名('剩餘量'))
                簿.量名[售], 簿.量名[剩] = (out, None)
                id4 = f'CT{句號}r'
                簿.事實.append(('加總', id4, t, 進後, [剩, 售]))
                新增ID.append(id4)
                問標.append({'問型': _表['問型']['問剩餘'], '量': 剩})
                問標.append({'問型': _表['問型']['問總數'], '量': 進後})
                登量 = 剩 if _是否問(q, '問剩餘') else 進後
            else:
                問標.append({'問型': _表['問型']['問總數'], '量': 進後})
                登量 = 進後
    if not 新增ID:
        m_c0 = _正['層級初箱'].search(body)
        if m_c0:
            c0, c2, c3 = (F(m_c0.group('c0')), F(m_c0.group('c2')), F(m_c0.group('c3')))
            m_cin = _正['層級進箱'].search(body)
            m_cout = _正['層級出箱'].search(body)
            cin = F(m_cin.group('cin')) if m_cin else F(0)
            cout = F(m_cout.group('cout')) if m_cout else F(0)
            if c0 < 0 or c2 <= 0 or c3 <= 0 or (cin < 0) or (cout < 0) or (cout > c0 + cin):
                return '【規則守門】送出箱數超過現有箱數或數值不合法'
            讀者.t = t
            箱初, 箱進, 箱合, 箱出, 箱剩 = (簿.新量名('原外箱'), 簿.新量名('進外箱'), 簿.新量名('合外箱'), 簿.新量名('出外箱'), 簿.新量名('剩外箱'))
            每箱盒, 每盒件, 總盒, 總件 = (簿.新量名('每箱盒數'), 簿.新量名('每盒件數'), 簿.新量名('剩總盒數'), 簿.新量名('剩總件數'))
            簿.量名[箱初], 簿.量名[箱進], 簿.量名[箱出] = (c0, cin, cout)
            簿.量名[每箱盒], 簿.量名[每盒件] = (c2, c3)
            for nm in (箱合, 箱剩, 總盒, 總件):
                簿.量名[nm] = None
            id1, id2, id3, id4 = (f'CT{句號}ca', f'CT{句號}cr', f'CT{句號}cb', f'CT{句號}ci')
            簿.事實.append(('加總', id1, t, 箱合, [箱初, 箱進]))
            簿.事實.append(('加總', id2, t, 箱合, [箱剩, 箱出]))
            簿.事實.append(('比較', id3, t, 總盒, 箱剩, 物, '倍', 每箱盒))
            簿.事實.append(('比較', id4, t, 總件, 總盒, 物, '倍', 每盒件))
            新增ID.extend([id1, id2, id3, id4])
            問標.append({'問型': ['(?i)^how\\s+many\\s+'], '量': 總件})
            登量 = 總件
    if not 新增ID:
        mg = _正['群組每人收支'].match(body)
        if mg and re.search('(?i)\\b(?:altogether|in\\s+total|total|have)\\b', q):
            import 每句出事實 as M
            數表 = _表.get('數詞表') or {}
            n_raw = mg.group('n').strip().lower()
            n = F(數表[n_raw]) if n_raw in 數表 else F(n_raw)
            a1, a2 = (F(mg.group('a1')), F(mg.group('a2')))
            if n <= 0 or a1 < 0 or a2 < 0 or (a2 > a1):
                return '【規則守門】每人給出數量超過收到數量或數值不合法'
            物 = 簿.物號(M._幹(mg.group('item')))
            收, 給, 餘, 總 = (簿.新量名('每人收'), 簿.新量名('每人給'), 簿.新量名('每人餘'), 簿.新量名('群組總計'))
            簿.量名[收], 簿.量名[給], 簿.量名[餘], 簿.量名[總] = (a1, a2, None, None)
            id1, id2 = (f'CN{句號}g1', f'CN{句號}g2')
            簿.事實.append(('加總', id1, t, 收, [給, 餘]))
            簿.事實.append(('比較', id2, t, 總, 餘, 物, '倍', n))
            新增ID.extend([id1, id2])
            問標.append({'問型': ['(?i)^how\\s+many\\s+'], '量': 總})
            登量 = 總
        else:
            return '不歸'
    for fid in 新增ID:
        教材.註(簿, fid, _名)
    讀者.教材問標 = list(getattr(讀者, '教材問標', None) or []) + 問標
    表.標展開('容器層級', '已吃')
    _登全數(讀者, 登量, '個', '容器層級數')
    return None
