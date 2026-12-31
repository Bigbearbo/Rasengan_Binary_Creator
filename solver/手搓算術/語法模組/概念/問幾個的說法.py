# -*- coding: utf-8 -*-
from __future__ import annotations
import 詞形
import 螺旋語 as 語

def _數的東西(句: str) -> str:
    import 接基本行
    行 = 接基本行.基本行(句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞') if d['位']}
    們 = {詞[n['跟']]['原字'] for n in 語.取欄(行, '數') if n['跟'] in 詞 and n['值'].replace('.', '', 1).replace('/', '', 1).isdigit() and (詞[n['跟']]['單複'] == '多') and (n['怎麼跟'] == '幾個')}
    return 們.pop() if len(們) == 1 else ''

def _原動(句: str, 主: str) -> str:
    import 接基本行
    動 = [d['原形'] for d in 語.取欄(接基本行.基本行(句), '動') if d['情形'] == '發生']
    return 主 if 動 == [主] else ''

def _換(問: str, 前: str) -> str:
    字 = 問.rstrip('?.').split()
    低 = [w.lower() for w in 字]
    from 基本.共用 import 表
    在 = 表()['在的介詞']
    for 頭 in (['find', 'the', 'number'], ['what', 'is', 'the', 'number'], ['determine', 'the', 'number'], ['give', 'the', 'number']):
        if 低[:len(頭)] == 頭 and len(低) > len(頭) + 1 and (低[len(頭)] in 在) and (物 := _數的東西(前)):
            return f"How many {物} are {' '.join(字[len(頭):])}?"
    if 低[:2] == ['what', 'is'] and len(低) >= 6 and (低[-2] == 'total') and 低[-3].endswith("'s") and (物 := _數的東西(前)) and _原動(前, 低[-1]):
        return f"How many {物} does {' '.join(字[2:-2])[:-2]} {低[-1]} in total?"
    if 低[:2] in (['how', 'far'], ['how', 'long']) and len(低) > 5 and (低[-2] == 'in') and (低[2] in ('does', 'did', 'do')) and 詞形.幹(低[-1]):
        import 單位換算
        u = 單位換算.單位(低[-1])
        if u and u.dim.startswith('長' if 低[1] == 'far' else '時'):
            return f"How many {低[-1]} {' '.join(字[2:-2])}?"
    return ''

def 照題(題: str) -> str:
    import 題文正規
    if not 題.isascii():
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    return ' '.join([*身, 新]) if 身 and (新 := _換(問, 身[-1])) else 題
