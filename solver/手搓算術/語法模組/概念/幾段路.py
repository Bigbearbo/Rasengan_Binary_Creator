# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語

def 第幾(角色: str) -> str:
    return next((r for r in 角色.split('·') if r[:1] == '第' and r[-1:] == '段' and r[1:-1].isdigit()), '')

def 配(趟們: list, 組: list, 主: str, 新: dict, 速, 開, 事們: list, 角色) -> list:
    角們 = {r for _, 角 in 組 for r in 角}
    同 = lambda t: t.主 == 主 or '無' in (t.主, 主)
    if (段 := 第幾('·'.join(角們))):
        候 = [t for t in 趟們 if f'第{t.段}段' == 段 and 同(t) and (not {*新} & {*t.量}) and (not (速 and t.速))]
        沒標 = [t for t in 趟們 if t.類 == '走' and 同(t) and ('長' in t.量)]
        候 = 候 or ([t for t in 沒標[int(段[1:-1]) - 1:][:1] if not t.速 and (not t.段)] if 速 and (not 新) and (len(沒標) == 2) else [])
        t = 候[-1] if 候 else 開(主, '走')
        t.段, t.回程, t.接 = (int(段[1:-1]), t.回程 or '回程' in 角們, True)
        if t.主 == '無':
            t.主 = 主
        動 = 組[0][0][4].lower()
        t.動 |= set() if 動 in ('is', 'are', 'was', 'were', 'has', 'have', 'had', 'makes', 'made') else {動}
        return [t]
    還沒 = [t for t in 趟們 if t.段 and (not t.速) and 同(t)]
    if not 速 or 新 or (not 還沒):
        return []
    if '回程' in 角們:
        return [t for t in 還沒 if t.回程 or t.段 == 2][-1:]
    有回來的 = any((f[0] == '做率' and '回程' in 角色(f).split('·') for f in 事們))
    return 還沒[:1] if 有回來的 and '每一段' not in 角們 else 還沒

def 問多久(趟們: list, 要: list, 角: list, 倍, 事們: list, 看, 名):
    from 事實_做量 import 是一趟
    from 基本.查 import 字的用處
    字 = 看.叫(要[3]).lower().split() if 要[3] in 看.提過 else []
    有 = lambda *們: any(({*們} & {*字的用處(w)} for w in 字))
    趟名 = bool(字) and 是一趟(字[-1])
    問句們 = [w for d in 語.取欄(看.帳.行們, '問法') for w in d['原問句'].lower().rstrip('?').split()]
    if any(({'在跟別的比', '比多少'} & {*字的用處(w)} or w in ('more', 'longer', 'less', 'fewer', 'average') for w in 問句們)):
        return None
    if 看.哪天(要) and '整趟' not in 角:
        return None
    問回 = any(({'回來', '回來的那趟', '回家', '自己就是回來'} & {*字的用處(w)} for w in 問句們)) and (not any(('來回' in 字的用處(w) for w in 問句們)))
    走 = [t for t in 趟們 if t.類 == '走']
    停 = [t for t in 趟們 if t.類 == '停']
    if len(走) < 2 or len({t.主 for t in 走} - {'無'}) > 1 or len(走) + len(停) != len(趟們) or (not (趟名 or '無' in (要[3], 走[0].主) or 要[3] == 走[0].主)):
        return None
    if not all(('時' in t.量 or (t.速 and '長' in t.量) for t in 走)) or any((t.加 for t in 趟們)):
        return None
    加 = lambda 們: ('(' + ' + '.join((名(t, '時') for t in 們)) + f') / ({倍})', '')
    if 問回:
        們 = [t for t in 走 if t.回程] or [t for t in 走 if t.段 == 2]
    elif 趟名 and 有('去的那趟'):
        們 = [走[0]] if len(走) == 2 and (走[1].回程 or 走[1].段 == 2) else []
    elif '整趟' in 角:
        return 加(走 if '在動' in 角 else [*走, *停])
    elif 趟名 and 有('來回', '全部') or (not 停 and all((t.接 for t in 走[1:])) and (趟名 and len(字) == 1 or (角 == ['走'] and all((not t.動 or 要[4].lower() in t.動 for t in 走))))):
        return 加([*走, *停])
    else:
        return None
    if len(們) != 1:
        return None
    用 = {f[1] for f in 事們 if f[1] in 們[0].哪幾筆}
    for f in 事們:
        if f[0] == '做率' and f[1] not in 用:
            看.記下(str(f[7]), '問的是另一段，用不到')
    式 = 加(們)
    看.各份 = [*getattr(看, '各份', []), 加(走)[0]]
    return 式
