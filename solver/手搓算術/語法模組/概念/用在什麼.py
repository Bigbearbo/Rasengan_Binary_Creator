# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語

def 用在(句: str) -> set:
    import 接基本行
    行 = 接基本行.基本行(句)
    詞, 角 = ({d['號']: d for d in 語.取欄(行, '詞')}, 語.取欄(行, '角'))
    有數 = {n['跟'] for n in 語.取欄(行, '數') if n['值'] != 'x' and n['原字'].lower() not in ('a', 'an')}
    付出的 = {r['號'] for r in 角 if r['角色'] in ('受', '量') and r['誰'] in 有數}
    買的 = {r['號'] for r in 角 if r['角色'] == '價' and 詞.get(r['誰'], {}).get('型別') == '錢'}
    return {詞[r['誰']]['原形'].lower() for r in 角 if (r['號'] in 付出的 and r['依據'] in ('on', 'for') or (r['號'] in 買的 and r['角色'] == '受')) and r['誰'] in 詞 and (詞[r['誰']]['型別'] not in ('錢', '時間', '人', '度量'))}

def 同一筆嗎(甲句: str, 乙句: str) -> str:
    from 常識 import 集合
    from 基本.查 import 字的用處
    甲們, 乙們 = (用在(甲句), 用在(乙句))
    if not 甲們 or not 乙們 or 甲們 & 乙們:
        return '同'
    包著 = lambda a, b: 集合.屬於(a, b, 用候選=False)['值'] == 1 or 集合.往上有(a, b)
    if any((包著(a, b) or 包著(b, a) for a in 甲們 for b in 乙們)):
        return '同'
    if any(('沒說裡面是什麼' in 字的用處(w) for w in 甲們 | 乙們)) or any(('grocery' in (a, b) and any((w == 'food' or 包著(w, 'food') for w in (a, b))) for a in 甲們 for b in 乙們)):
        return '疑'
    return '不同'

def _付了多少(句: str) -> set:
    import 接基本行
    行 = 接基本行.基本行(句)
    錢 = {d['號'] for d in 語.取欄(行, '詞') if d['型別'] == '錢'}
    return {n['值'] for n in 語.取欄(行, '數') if n['跟'] in 錢}

def 買的時候付過(f: list, 句: str, 舊: list, 文本: dict) -> tuple:
    同, 疑 = ({}, {})
    買 = f[0] == '移轉' and f[3] == '外' and 用在(句)
    數們 = _付了多少(句) if 買 else {str(f[6])} & _付了多少(句) if f[0] == '移轉' and f[4] == '外' or (f[0] == '率' and len(f) > 6) else set()
    付的 = f[4] if 買 else f[3]
    for g in 舊:
        原文 = 文本.get(g[1].split('.')[0], '')
        if g[0] == '移轉' and g[3] == '外' and (f[0] == '率' or g[4] == 付的) and 用在(原文) and 數們 & _付了多少(原文):
            {'同': 同, '疑': 疑}.get(同一筆嗎(句, 原文), {}).setdefault(g[1], g)
    return (list(同.values()), list(疑.values()))
