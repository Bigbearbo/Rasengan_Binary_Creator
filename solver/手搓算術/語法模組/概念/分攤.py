# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語

def _幾位(底: list, 號們: list) -> int:
    詞 = {d['號']: d for d in 語.取欄(底, '詞')}
    數 = {d['跟']: d['值'] for d in 語.取欄(底, '數') if d['值'].isdigit()}
    共 = 0
    名位 = {int(詞[h]['位']) for h in 號們 if 詞[h]['單複'] == '單'}
    號們 = [h for h in 號們 if h in 數 or 詞[h]['單複'] != '多' or int(詞[h]['位']) + len(詞[h]['原字']) + 1 not in 名位]
    for 號 in dict.fromkeys(號們):
        if 詞[號]['單複'] == '多' and 號 not in 數:
            return -1
        共 += int(數.get(號, '1'))
    return 共

def _誰(底: list, 動號: str, 角色: str) -> list:
    人 = {d['號'] for d in 語.取欄(底, '詞') if d['型別'] in ('人', '一群人')}
    return [r['誰'] for r in 語.取欄(底, '角') if r['號'] == 動號 and r['角色'] == 角色 and (r['誰'] in 人)]

def _連著說的(底: list) -> list:
    人 = sorted((d for d in 語.取欄(底, '詞') if d['型別'] == '人'), key=lambda d: int(d['位']))
    組們 = [[人[0]]] if 人 else []
    for 前, 後 in zip(人, 人[1:]):
        if int(後['位']) - int(前['位']) - len(前['原字']) <= len(', and '):
            組們[-1].append(後)
        else:
            組們.append([後])
    組們 = [x for x in 組們 if len(x) > 1]
    return [d['號'] for d in 組們[0]] if len(組們) == 1 else []

def 幾個人(底: list):
    from 基本.查 import 字的用處
    動們 = [d for d in 語.取欄(底, '動') if '大家分' in 字的用處(d['原形'])]
    if not 動們:
        return 0
    號 = 動們[0]['號']
    if any((r['號'] == 號 and r['角色'] == '受' and any((d['號'] == r['誰'] and d['型別'] in ('東西', '食物', '動物', '容器') and (d['單複'] == '多') for d in 語.取欄(底, '詞'))) for r in 語.取欄(底, '角'))):
        return 0
    主, 帶 = (_誰(底, 號, '主'), _誰(底, 號, '帶'))
    if not 主 and (not 帶) and ((n := _幾位(底, _誰(底, 號, '到'))) > 1):
        return n
    if not 主 and (連 := _連著說的(底)):
        主 = 連
    if not 主 and (not 帶) and (們 := [h for h in _誰(底, 號, '到') if any((d['跟'] == h and d['值'].isdigit() for d in 語.取欄(底, '數')))]) and ((n := _幾位(底, 們[:1])) > 1):
        return n
    if not 主:
        return '他們' if any((r['號'] == 號 and r['角色'] == '主' and any((d['號'] == r['誰'] for d in 語.取欄(底, '代'))) for r in 語.取欄(底, '角'))) and (not 帶) else -1
    n = _幾位(底, 主 + 帶)
    return n if n > 1 else -1

def 各買各的(底: list) -> bool:
    動們 = 語.取欄(底, '動')
    return bool(動們) and bool(_誰(底, 動們[0]['號'], '主')) and any((d['哪種'] == '每一個' and int(d['位']) < int(動們[0]['位']) for d in 語.取欄(底, '用處')))

def 一起的(底: list) -> int:
    動們 = 語.取欄(底, '動')
    if not 動們 or 各買各的(底):
        return 0
    n = _幾位(底, _誰(底, 動們[0]['號'], '主'))
    return n if n > 1 else 0

def 問一個人的(底: list) -> str:
    from 基本.查 import 字的用處
    if any(('合起來' in 字的用處(d['原字'].lower()) or d['哪種'] == '合起來' for d in 語.取欄(底, '用處'))):
        return ''
    人 = {d['號']: d for d in 語.取欄(底, '詞') if d['型別'] in ('人', '一群人')}
    主 = {r['誰'] for r in 語.取欄(底, '角') if r['角色'] == '主' and (r['誰'] in 人 or any((d['號'] == r['誰'] for d in 語.取欄(底, '代'))))}
    if any((d['跟'] in 主 and d['值'] in ('each', 'every') for d in 語.取欄(底, '數'))):
        return '每人'
    主 &= {*人}
    return '一人' if len(主) == 1 and 人[next(iter(主))]['單複'] == '單' else ''
