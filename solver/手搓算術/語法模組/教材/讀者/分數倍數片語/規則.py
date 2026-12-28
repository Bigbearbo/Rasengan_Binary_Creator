# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名 = _表['名']

def _解分數(raw: str) -> Fraction | None:
    s = re.sub('\\s+', ' ', raw.strip().lower())
    if s in _表['分數表']:
        return Fraction(_表['分數表'][s])
    m = re.match('^(\\d+)/(\\d+)$', s)
    if m and int(m.group(2)) != 0:
        return Fraction(int(m.group(1)), int(m.group(2)))
    return None

def _對齊物(讀者, raw_item: str) -> str:
    import 每句出事實 as M
    幹 = M._幹(raw_item)
    if 幹 == 'money':
        貨幣們 = set(_表.get('貨幣詞') or [])
        既有 = sorted({w for _, w in getattr(讀者, '見', set()) if w in 貨幣們})
        if len(既有) == 1:
            return 既有[0]
    if 幹 == 'pizza':
        if any((w == 'slice' for _, w in getattr(讀者, '見', set()))):
            return 'slice'
    if 幹 in set(_表.get('液體詞') or []):
        容們 = set(_表.get('容量單位') or [])
        既有 = sorted({w for _, w in getattr(讀者, '見', set()) if w in 容們})
        if len(既有) == 1:
            return 既有[0]
    return 幹

def _解主詞(讀者, raw_a: str, 物幹: str) -> str | None:
    if raw_a.lower() not in set(_表.get('代詞表') or []):
        return raw_a
    帳主 = []
    for f in 讀者.簿.事實:
        if f[0] in ('量', '移轉'):
            pass
    候 = [p for p, w in getattr(讀者, '見', set()) if w == 物幹 and p]
    if len(候) == 1:
        return 候[0]
    簿 = 讀者.簿
    物號 = 簿.物號(物幹)
    反人 = {v: k for k, v in 簿.人.items()}
    for f in 簿.事實:
        if f[0] == '量' and f[4] == 物號 and (f[3] in 反人):
            return 反人[f[3]]
    return None

def _補消費數(讀者, 句號: int, 句: str, 格: str, 主: str, 物幹: str, 角色: str, ID: str):
    import 每句出事實 as M
    數們 = M._數們(句)
    if 數們:
        for x in 數們:
            讀者.登記(句號, x, 格, 主, 物幹, 角色, ID)
    else:
        讀者.簿.行角色[ID] = f'角色={角色} 句{句號} "frac"'

def _寫分數移轉(讀者, 句號: int, 句: str, A: str, B: str, 物幹: str, fval: Fraction, 角色: str):
    import 教材
    簿 = 讀者.簿
    物號 = 簿.物號(物幹)
    人A = 簿.人號(A)
    if (A, 物幹) not in 讀者.見:
        return f'不歸：分數移出主體 {A} 尚未有 {物幹} 的帳，交主線處理'
    if B != '外' and (B, 物幹) not in 讀者.見:
        讀者.見.add((B, 物幹))
        提過 = re.search('\\b' + re.escape(B) + "\\b(?:'s [a-z]+)? (?:has|had|have|owns|owned|keeps|kept|holds|held|saved|starts? with|started with)\\b", re.sub('[^.!?]*\\?', '', getattr(讀者, '原文', '') or ''))
        xm = 簿.新量名('x')
        簿.量名[xm] = None
        id0 = f'S{句號}.{len(簿.事實) + 1}'
        簿.事實.append(('量', id0, 0, 簿.人號(B), 物號, xm))
        簿.量角色[xm] = {'句': 句號, '文': '', '角色': '起始', '由': [], '預設候選': not 提過}
        教材.註(簿, id0, _名)
    t_cur = 讀者.t
    g = 簿.新量名('g')
    簿.量名[g] = None
    id_cmp = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', id_cmp, t_cur, g, f'{人A}.{物號}@t{t_cur}', 物號, '倍', fval))
    _補消費數(讀者, 句號, 句, g, A, 物幹, '分數份量', id_cmp)
    教材.註(簿, id_cmp, _名)
    讀者.t += 1
    人B = '外' if B == '外' else 簿.人號(B)
    id_mv = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('移轉', id_mv, 讀者.t, 人A, 人B, 物號, g))
    簿.行角色[id_mv] = f'角色={角色} 句{句號} "{fval}"'
    教材.註(簿, id_mv, _名)
    讀者.物最近 = 物幹
    讀者.末事件 = getattr(讀者, '末事件', {}) | {A: {'物': 物幹, '值': g, '句': 句號, '向': '失'}}
    return None

def 讀句(讀者, 句號: int, 句: str):
    s = 句.strip()
    正則 = _表['正則']
    m = re.match(正則['分數給人'], s)
    if m:
        fval = _解分數(m.group('frac'))
        if fval is not None:
            物幹 = _對齊物(讀者, m.group('item'))
            A = _解主詞(讀者, m.group('a'), 物幹)
            if not A:
                return '【規則守門】分數給出句的代詞主詞無法對應唯一帳主'
            return _寫分數移轉(讀者, 句號, s, A, m.group('b'), 物幹, fval, '給出')
    m = re.match(正則['分數消耗'], s)
    if m:
        fval = _解分數(m.group('frac'))
        if fval is not None:
            物幹 = _對齊物(讀者, m.group('item'))
            A = _解主詞(讀者, m.group('a'), 物幹)
            if not A:
                return '【規則守門】分數消耗句的代詞主詞無法對應唯一帳主'
            return _寫分數移轉(讀者, 句號, s, A, '外', 物幹, fval, '給出')
    m = re.match(正則['分數被動'], s)
    if m:
        fval = _解分數(m.group('frac'))
        if fval is not None:
            物幹 = _對齊物(讀者, m.group('item'))
            候 = sorted({p for p, w in getattr(讀者, '見', set()) if w == 物幹 and p})
            if len(候) != 1:
                return f'【規則守門】分數被動移出句的「{物幹}」帳主數為 {len(候)}（非唯一），不猜帳主'
            sl = s.lower()
            if not any((kw in sl for kw in _表.get('被動觸發詞') or [])):
                return '不歸：單純分數被動交主線處理'
            if 物幹 in set(_表.get('容量單位') or []) and 'remaining' not in sl and ('leftover' not in sl):
                return '不歸：液體非剩餘分數被動交主線處理'
            return _寫分數移轉(讀者, 句號, s, 候[0], '外', 物幹, fval, '給出')
    m = re.match(正則['模糊分數守門'], s, re.I)
    if m:
        return '【規則守門】分數片語缺少明確比例（如 a fraction / part / some），不猜數值'
    return '不歸：不是分數倍數片語句型'
