# -*- coding: utf-8 -*-
import re
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
_空 = {'-', '', '—'}

def _原形():
    import 共用前處理 as P
    return P.原形_語形

def _段(句):
    ms = list(re.finditer('\\b(what|how|which)\\b', 句, re.I))
    return 句[ms[-1].start():] if ms else 句

def 篩(lines, 結):
    行們 = []
    for l in lines:
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
            t = EQ._切(raw[:k])
        except Exception:
            t = None
        行們.append((raw, t if isinstance(t, EQ.呼) else None, raw[k:] if t is not None else ''))
    asks = [(t, 尾) for _, t, 尾 in 行們 if t is not None and t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1:
        return None
    Q = asks[0][0][0]
    if not isinstance(Q, EQ.呼) or Q.名 not in ('have', 'rate') or len(Q) < 3 or (str(Q[2]).strip() != '?'):
        return None
    m = re.search('"([^"]*)"', asks[0][1])
    if not m:
        return None
    原 = _原形()
    詞 = {原(w) for w in re.findall('[a-z]+', _段(m.group(1)).lower())}
    U = EQ._格(Q[1])
    份 = []
    for i, (raw, t, _) in enumerate(行們):
        if t is None or t.名 != 'have' or EQ._事實位(t) != 2 or (len(t) < 4) or (EQ._格(t[1]) != U):
            continue
        份.append((i, EQ._格(t[3]).lower(), EQ._鍵(t, 2)))
    標們 = {tg for _, tg, _ in 份}
    if len(標們) < 2:
        return None
    點 = [tg for tg in 標們 if tg not in _空 and ' ' not in tg and (tg in 詞)]
    if len(點) != 1:
        return None
    留 = [x for x in 份 if x[1] == 點[0]]
    if len(留) != 1:
        return None
    用 = set(結.get('解', {})) | set(結.get('方程用到', set()))
    丟 = [x for x in 份 if x[1] != 點[0]]
    if any((kk not in 用 for _, _, kk in 丟)):
        return None
    丟號 = {i for i, _, _ in 丟}
    出 = []
    for i, (raw, t, _) in enumerate(行們):
        if i in 丟號:
            continue
        if t is not None and t.名 == 'ask':
            raw = re.sub('"[^"]*"', lambda m: re.sub('[A-Za-z]+', lambda w: '' if 原(w.group(0).lower()) == 點[0] else w.group(0), m.group(0)), raw, count=1)
        出.append(raw)
    return 出
