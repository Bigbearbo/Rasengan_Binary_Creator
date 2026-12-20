# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名 = _表['名']

def _拆人名(s: str) -> list[str]:
    part = re.sub(',?\\s+and\\s+', ',', s.strip())
    return [p.strip() for p in part.split(',') if p.strip()]

def _判動詞向(verb: str) -> str | None:
    v = verb.lower()
    vt = _表['動詞表']
    for 向 in ('持', '得', '失'):
        if v in vt[向]:
            return 向
    return None

def _寫並列合計(讀者, 句號: int, 句: str, 人名們: list[str], item_raw: str):
    import 教材
    import 每句出事實 as M
    數們 = M._數們(句)
    if len(數們) != 1:
        return '不歸：並列合計要恰好一個題給數'
    if len(人名們) < 2:
        return '不歸：並列合計至少兩人'
    物幹 = M._幹(item_raw)
    簿 = 讀者.簿
    物號 = 簿.物號(物幹)
    x = 數們[0]
    for p in 人名們:
        if (p, 物幹) not in 讀者.見:
            讀者.見.add((p, 物幹))
            xm = 簿.新量名('x')
            簿.量名[xm] = None
            id0 = f'S{句號}.{len(簿.事實) + 1}'
            簿.事實.append(('量', id0, 0, 簿.人號(p), 物號, xm))
            簿.量角色[xm] = {'句': 句號, '文': '', '角色': '起始', '由': []}
            教材.註(簿, id0, _名)
    g = 簿.新量名('g')
    簿.量名[g] = x[2]
    ID = f'S{句號}.{len(簿.事實) + 1}'
    部 = [f'{簿.人號(p)}.{物號}' for p in 人名們]
    簿.事實.append(('加總', ID, 讀者.t, g, 部))
    讀者.登記(句號, x, g, 人名們[0], 物幹, '合計', ID)
    教材.註(簿, ID, _名)
    讀者.物最近 = 物幹
    return None

def _讀並列各自(讀者, 句號: int, 句: str, m):
    import 教材
    import 每句出事實 as M
    數們 = M._數們(句)
    if len(數們) != 1:
        return '不歸：並列各自要恰好一個題給數'
    人名們 = _拆人名(m.group('names'))
    dist = m.group('dist').lower()
    if dist == 'both' and len(人名們) != 2:
        return '【規則守門】both 只能搭配兩個人，不能用於超過兩人的並列主詞'
    verb = m.group('verb').lower()
    向 = _判動詞向(verb)
    if not 向:
        return f'不歸：未收錄的並列動詞（{verb}）'
    物幹 = M._幹(m.group('item'))
    x = 數們[0]
    簿 = 讀者.簿
    過去持 = set(_表.get('過去持動詞') or [])
    for p in 人名們:
        if 向 == '持':
            讀者.量(句號, x, p, 物幹, '持有', t=0 if verb in 過去持 else None)
            教材.註(簿, 簿.事實[-1][1], _名)
        elif 向 == '得':
            讀者.移轉(句號, x, '外', p, 物幹, '收到')
            教材.註(簿, 簿.事實[-1][1], _名)
        else:
            讀者.移轉(句號, x, p, '外', 物幹, '給出')
            教材.註(簿, 簿.事實[-1][1], _名)
    return None

def 讀句(讀者, 句號: int, 句: str):
    s = 句.strip()
    正則 = _表['正則']
    m1 = re.match(正則['並列合計'], s)
    if m1:
        return _寫並列合計(讀者, 句號, s, _拆人名(m1.group('names')), m1.group('item'))
    m_rem = re.match(正則['殘段合計'], s)
    if m_rem and 句號 > 0:
        句們 = getattr(讀者, '句們', None) or []
        if 句號 - 1 < len(句們):
            prev = 句們[句號 - 1].strip()
            mp = re.match(正則['純人名句'], prev)
            if mp:
                人名們 = [p.strip() for p in mp.group('names').split(',') if p.strip()] + [m_rem.group('last')]
                return _寫並列合計(讀者, 句號, s, 人名們, m_rem.group('item'))
    m2 = re.match(正則['並列各自'], s)
    if m2:
        return _讀並列各自(讀者, 句號, s, m2)
    m3 = re.match(正則['並列缺數守門'], s)
    if m3 and _判動詞向(m3.group('verb')):
        return '【規則守門】並列主詞動作缺少數量，不猜數值'
    m4 = re.match(正則['代詞並列守門'], s)
    if m4 and _判動詞向(m4.group('verb')):
        已有 = sorted({p for p, _ in getattr(讀者, '見', set())})
        if len(已有) < 2:
            return '【規則守門】並列代詞找不到先前提到的成員，不猜主詞'
    return '不歸：不是並列集合句型'
