# -*- coding: utf-8 -*-
from __future__ import annotations
import 拆兩句
import 接基本行
import 螺旋語 as 語
from 基本.查 import 用處的字

def 拆(句: str) -> list:
    if 句.rstrip().endswith('?') or not 用處的字('沒說幾個的一堆') & set(句.lower().split()):
        return []
    行們 = 接基本行.基本行(句)
    詞 = {d['號']: d for d in 語.取欄(行們, '詞') if d['位']}
    數們 = [d for d in 語.取欄(行們, '數') if d['位']]
    角 = 語.取欄(行們, '角')
    動 = {d['號'] for d in 語.取欄(行們, '動') if d['情形'] == '發生' and d['時態'] == '過去'}
    if any((d['原字'].lower() not in ('a', 'an') for d in 數們)):
        return []
    堆們 = [(d, 詞[r['誰']]) for r in 角 if r['角色'] == '內' and r['誰'] in 詞 and (詞[r['誰']]['單複'] == '多') and (d := 詞.get(r['號'])) and (d['單複'] == '單') and (d['原形'] in 用處的字('沒說幾個的一堆')) and any((q['角色'] == '受' and q['誰'] == r['號'] and (q['號'] in 動) for q in 角))]
    if len(堆們) != 1:
        return []
    堆, 物 = 堆們[0]
    一 = next((int(d['位']) for d in 數們 if d['跟'] == 堆['號']), None)
    if 一 is None:
        return []
    中 = 句[int(堆['位']) + len(堆['原字']):int(物['位'])].split()
    return 拆兩句.寫(句, [(0, 一), 'some ', (int(物['位']) - len(' '.join(中[1:])) - bool(中[1:]), len(句))]) if 中[:1] == ['of'] else []
