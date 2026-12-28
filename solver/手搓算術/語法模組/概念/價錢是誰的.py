# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語
_泛 = frozenset({'item', 'one', 'piece', 'unit', 'thing', 'product', 'article', 'good', 'each'})
_換錢 = ('用錢換出去', '用錢換進來', '交出去', '拿到')

def 叫什麼(底: list, 號: str) -> str:
    詞 = next((d for d in 語.取欄(底, '詞') if d['號'] == 號), None)
    if not 詞 or 詞['型別'] in ('人', '錢'):
        return ''
    修 = [d['修'] for d in 語.取欄(底, '修') if d['號'] == 號]
    return ' '.join([*(x.lower() for x in 修), 詞['原形'].lower()])

def _數的詞(底: list, 位: int) -> str:
    return next((d['跟'] for d in 語.取欄(底, '數') if d['位'].isdigit() and 0 <= 位 - int(d['位']) <= 1), '')

def 幾個什麼(底: list, 位: int) -> str:
    號 = _數的詞(底 or [], 位)
    幾 = next((d['值'] for d in 語.取欄(底 or [], '數') if d['跟'] == 號), '1')
    return 叫什麼(底, 號) if any((d['號'] == 號 and int(d['位']) > 位 and (幾 == '1' or d['單複'] == '多') for d in 語.取欄(底 or [], '詞'))) else ''

def 誰的價(底: list, 位: int) -> str:
    底 = 底 or []
    錢, 角們 = (_數的詞(底, 位), 語.取欄(底, '角'))
    動 = next((d['號'] for d in 角們 if d['誰'] == 錢 and d['角色'] in ('受', '樣', '價')), '')
    if not 錢 or not 動:
        return ''
    格 = {d['角色']: d['誰'] for d in 角們 if d['號'] == 動 and d['誰'] != 錢}
    類 = next((d['類'] for d in 語.取欄(底, '類') if d['號'] == 動), '')
    號 = 格.get('受' if 類 in _換錢 else '主', '')
    號 = next((d['誰'] for d in 角們 if d['號'] == 號 and d['角色'] == '內'), 號)
    return 叫什麼(底, 號)

def 同一樣(甲: str, 乙: str) -> bool:
    甲們, 乙們 = (甲.split(), 乙.split())
    if not 甲們 or not 乙們 or {甲們[-1], 乙們[-1]} & _泛:
        return True
    return 甲們[-1] == 乙們[-1] and (set(甲們) <= set(乙們) or set(乙們) <= set(甲們))
