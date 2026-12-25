# -*- coding: utf-8 -*-
import 螺旋語 as 語
from 基本.中文.本子 import _含, 表

def _算什麼(本, 數, 動們: set) -> str:
    角 = [d for d in 語.取欄(本.行, '角') if d['號'] in 動們]
    修 = {d['修'] for d in 語.取欄(本.行, '修') if d['號'] in 動們 | {數['跟']}}
    有 = lambda 色: any((d['角色'] == 色 for d in 角))
    if 數['怎麼跟'] == '倍':
        return '幾倍'
    if 數['怎麼跟'] == '程度':
        return '程度'
    if 修 & set(表['平均的字'].split()):
        return '平均'
    if 有('比') or any((d['角色'] == '樣' and d['依據'] in 表['相差'].split() for d in 角)):
        return '差多少'
    if 修 & set(表['還差']['前面'].split()) and any((_含(表['需要多少'] + ' ' + 表['還差']['差'], d['原字']) for d in 語.取欄(本.行, '動') if d['號'] in 動們)):
        return '還要多少'
    return '總共' if 有('共') else '幾個'

def _每什麼(本, 動們: set) -> str:
    每 = {d['跟'] for d in 語.取欄(本.行, '數') if d['值'] in ('each', 'every')}
    return next((d['誰'] for d in 語.取欄(本.行, '角') if d['號'] in 動們 and d['角色'] in ('每', '主', '處') and (d['角色'] == '每' or d['誰'] in 每)), '')

def 問什麼(本):
    if 本.句.rstrip()[-1:] not in ('？', '?'):
        return
    for i, 數 in enumerate([d for d in 語.取欄(本.行, '數') if d['值'] == 'x' and d['位']], 1):
        動們 = {d['號'] for d in 語.取欄(本.行, '角') if d['誰'] == 數['跟']}
        本.寫('問', f'問{i}', 數['跟'], _算什麼(本, 數, 動們), '數', _每什麼(本, 動們), '', 數['原字'], 數['位'], '問什麼')
