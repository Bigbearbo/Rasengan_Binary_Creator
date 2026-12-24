# -*- coding: utf-8 -*-
from 讀者寫行 import 字表
少掉的說不清 = '少掉的那些'

def 題目沒說(因: str) -> bool:
    return 因.endswith('沒說') and (少掉的說不清 in 因 or ('拿到的那些' in 因 and '來的' in 因)) or '算不算進手上有的，沒說' in 因

def 小類(小: str, 大: str) -> bool:
    小, 大 = (小.lower(), 大.lower())
    return 小.endswith(' ' + 大) and (' of ' not in 小 or ' of ' in 大) or 小.startswith(大 + ' of ')

def 算在裡面(小號: str, 大號: str, 提過: dict) -> bool:
    from 大類小類 import _是一種
    if not {小號, 大號} <= {*提過} or ' of ' in 提過[小號].字 or ' of ' in 提過[大號].字:
        return False
    小, 大 = (詞頭(提過[小號].字), 詞頭(提過[大號].字))
    return 小 != 大 and (_是一種(小, 大) or (提過[小號].類 == '人' and 提過[小號].字[:1].isupper() and (大 in ('people', 'person', 'passenger'))))

def 說不準在不在裡面(小號: str, 大號: str, 提過: dict) -> bool:
    import 份與整體
    from 大類小類 import _是一種
    if not {小號, 大號} <= {*提過} or 提過[小號].類 in ('錢', '人', '時間', '單位'):
        return False
    可 = {*份與整體._詞['什麼都可能是']}
    小, 大 = (份與整體.根(詞頭(提過[x].字)) for x in (小號, 大號))
    return 大 in 可 and 小 not in 可 and (not _是一種(小, 大)) and (not (大 == 'toy' and _是一種(小, 'food')))

def 詞頭(名: str) -> str:
    return 名.lower().partition(' of ')[0].split()[-1]

def _手上的小類(人, 物, 提過, 有量) -> list:
    return [] if (人, 物) in 有量 or 物 not in 提過 else [o for q, o in 有量 if q == 人 and o in 提過 and 小類(提過[o].字, 提過[物].字)]

def 歸到(f, 提過, 有量):
    小 = _手上的小類(f[3], f[5], 提過, 有量)
    return 小[0] if len(小) == 1 else None

def 從哪拿(f: list, 表: list, 動詞: str, 提過: dict) -> list:
    if f[0] != '移轉' or f[4] != '外' or 動詞 not in 字表()['從地方拿的動作'] or (f[3] not in 提過):
        return f
    有 = {g[3] for g in 表 if g[0] == '量' and g[4] == f[5]} | {g[4] for g in 表 if g[0] == '移轉' and g[5] == f[5] and (g[1] != f[1])}
    處, = 有 if len(有) == 1 else (f[3],)
    return f if 處 == f[3] or 處 == '外' or (處 in 提過 and 提過[處].類 == '人') else [*f[:3], 處, *f[4:]]

def 說不清(問的: tuple, f: list, 事們: list, 提過: dict, 有量: set, 動詞: str, 兩頭=False):
    人, 物 = 問的
    if 物 not in 提過 or f[5] not in 提過 or 詞頭(提過[物].字) != 詞頭(提過[f[5]].字):
        return None
    if 人 in f[3:5] and _手上的小類(人, f[5], 提過, 有量):
        return f'{提過[f[5]].字} 是哪一種，沒說'
    if 人 in f[3:5] and (人, f[5]) not in 有量 and 小類(提過[物].字, 提過[f[5]].字):
        return f'{提過[f[5]].字} 是不是 {提過[物].字}，沒說'
    if 人 in f[3:5] and (人, f[5]) in 有量:
        return None
    if 人 in 提過 and 人 not in f[3:5] and 提過[人].稱 and any((p in 提過 and 提過[p].字 == 提過[人].稱 for p in f[3:5])):
        return f'{提過[人].稱} 是不是 {提過[人].字}，沒說'
    if f[3] == '外' and 人 in 提過 and (提過[人].類 != '人') and ((人, f[5]) in 有量) and (f[4] in 提過) and (提過[f[4]].類 == '人'):
        return f'{提過[f[4]].字} 拿到的那些 {提過[f[5]].字} 是不是從 {提過[人].字} 來的，沒說'
    手上 = {*有量, *((g[4], g[5]) for g in 事們 if g[0] in ('移轉', '取分') and g[3] == '外' and (g[4] in 提過) and 提過[g[4]].字[0].isupper())}
    if f[4] == '外' and 人 in 提過 and (提過[人].類 != '人') and ((人, f[5]) in 有量) and (f[3] in 提過) and (提過[f[3]].類 == '人') and ((f[3], f[5]) not in 手上):
        return f'{提過[f[3]].字} {少掉的說不清} {提過[f[5]].字} 是不是 {提過[人].字} 的，沒說'
    別人有 = [q for q, o in 手上 if o in 提過 and (o == f[5] or 小類(提過[o].字, 提過[f[5]].字))]
    動 = [p for p in f[3:5] if p in 提過]
    if 動 and (f[3] in 提過 and str(f[6]).startswith('k') or 動詞 in 字表()['從地方拿的動作']) and ((動[0], f[5]) not in 有量) and any((q != 動[0] for q in 別人有)):
        return f'{提過[動[0]].字} 動的那些 {提過[f[5]].字} 是從哪裡來的，沒說'
    for p in () if 兩頭 else 動:
        if 提過[p].字.islower() and (p, f[5]) not in 有量 and (p != 人 or 提過[p].字 in 字表()['泛稱的人']) and (人 not in f[3:5] or p == 人) and any((q != p and (o == f[5] or (o in 提過 and 小類(提過[f[5]].字, 提過[o].字))) for q, o in 手上)):
            return f'{提過[p].字} 那幾個 {提過[f[5]].字} 是誰的，沒說'
    return None
