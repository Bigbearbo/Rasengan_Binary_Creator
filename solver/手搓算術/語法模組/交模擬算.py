# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F

def 轉成分數(x):
    try:
        return F(str(x))
    except (ValueError, TypeError, ZeroDivisionError):
        return None

def 算一張表(表):
    import 因果模擬
    try:
        結們 = 因果模擬.模擬(表)
    except Exception as e:
        return {'判': '例外', '拒因': type(e).__name__}
    if len(結們) > 1:
        壞 = next((r for r in 結們 if r.get('判') != '答' or 轉成分數(r.get('值')) is None), None)
        if 壞:
            return 壞
        return {'判': '答', '值': ', '.join((str(轉成分數(r['值'])) for r in 結們)), '多值': True}
    return 結們[0]

def 逐組試算候選配法(簿):
    import 世界事實 as _W
    事0, 名0 = (list(簿.事實), dict(簿.量名))
    解們 = []
    try:
        for i, g in enumerate(簿.候選組們):
            簿.事實, 簿.量名 = (事0 + list(g.get('事實') or []), {**名0, **(g.get('量名') or {})})
            表 = 簿.輸出(None)[1]
            r = 算一張表(表)
            v = 轉成分數(r.get('值')) if r.get('判') == '答' else None
            if v is not None and _W._範圍(g.get('答範圍'), F(str(v))):
                解們.append((i, 表, v, g.get('來源') or ''))
    finally:
        簿.事實, 簿.量名 = (事0, 名0)
    n = len(簿.候選組們)
    值們 = {v for _, _, v, _ in 解們}
    if len(值們) == 1:
        i, 表, v, 源 = 解們[0]
        return (f'世界事實·候選組 {i + 1}/{n}', 表, {'判': '答', '值': v})
    if len(值們) > 1:
        return ('世界事實·候選組', 解們[0][1], {'判': '拒', '拒因': '【關係讀錯】配法不唯一：' + '；'.join((f'{s[:40]}={v}' for _, _, v, s in 解們))})
    return ('世界事實·候選組', '', {'判': '拒', '拒因': '【表對但解不出】候選組都解不出'})

def _只說裝得下(句: str, 問還能: bool) -> bool:
    import 基本
    import 螺旋語 as 語
    from 概念 import 容量
    return any((d['哪種'] == '上限' or 問還能 for d in 語.取欄(容量.看行(基本.讀(句)), '容量')))

def 起始沒提到補零再算(q, 簿):
    import 每句出事實
    問帳 = str(簿.問 or '').split('@')[0]
    起帳 = {f[5]: f'{f[3]}.{f[4]}' for f in 簿.事實 if f[0] == '量' and len(f) > 5 and isinstance(f[5], str)}
    問帳們 = {問帳}
    if re.fullmatch('(?:\\d[\\d./]*|\\([\\d./*+ ]+\\)) - \\([^()\\s]+@t\\d+\\)|\\([^()\\s]+@t\\d+\\)(?: \\+ \\([^()\\s]+@t\\d+\\))+', (簿問 := str(簿.問 or ''))):
        問帳們 |= set(re.findall('\\(([^()\\s]+)@t\\d+\\)', 簿問))
    elif re.fullmatch('[^()\\s]+@t\\d+(?: \\+ [^()\\s]+@t\\d+)+', 簿問):
        問帳們 |= set(re.findall('([^()\\s]+)@t\\d+', 簿問))
    問帳們 |= {f'{f[3]}.{f[5]}' for f in 簿.事實 if f[0] == '移轉' and (str(f[6]) == 問帳 or re.fullmatch(f'\\({re.escape(str(f[6]))}\\) / \\d+', 問帳)) and (f[3] != '外')}
    問帳們 |= {f'{f[3]}.{f[5]}' for f in 簿.事實 if f[0] == '移轉' and f'{f[4]}.{f[5]}' == 問帳 and (f[3] != '外') and (not re.fullmatch('[\\d./]+', str(f[6])))}
    for f in 簿.事實:
        if f[0] == '移轉' and f[3] == '外' and (str(f[6]) == 問帳) and any((g[0] == '移轉' and (g[3], g[5]) == (f[4], f[5]) and (g[2] > f[2]) for g in 簿.事實)):
            問帳們.add(f'{f[4]}.{f[5]}')
    for f in 簿.事實:
        if f[0] == '比較' and str(f[4]).split('@')[0] == 問帳:
            問帳們.add(str(f[3]).split('@')[0])
    for f in 簿.事實:
        if f[0] == '加總' and str(f[3]).split('@')[0] in 問帳們:
            問帳們 |= {str(x).split('@')[0] for x in f[4]}
    問帳們 |= {m[1] for f in 簿.事實 if f[0] in ('比較', '取分') for 份 in [str(f[3])] if re.search(f'(?<!\\w){re.escape(份)}(?!\\w)', str(簿.問 or '')) for x in map(str, f[4:]) if (m := re.fullmatch('([^()\\s@]+\\.[^()\\s@]+)@t\\d+', x))}
    if (m := re.match('[上下]整 ([^()\\s]+)@t\\d+ ÷', str(簿.問 or ''))):
        問帳們.add(m[1])
    首事 = {}
    for f in sorted((f for f in 簿.事實 if f[0] == '移轉'), key=lambda f: f[2]):
        for 端, 向 in ((f[3], '給'), (f[4], '得')):
            if 端 != '外':
                首事.setdefault(str(端), 向)
    給方 = {k for k, v in 首事.items() if v == '給'}
    候 = [n for n, 角 in 簿.量角色.items() if 角.get('預設候選') and 簿.量名.get(n, 0) is None and (起帳.get(n) in 問帳們) and (起帳.get(n, '').split('.')[0] not in 給方)]
    人名 = {v: k for k, v in 簿.人.items()}
    文們 = 每句出事實._句們(q)[:-1]
    問還能 = bool(re.match('\\d[\\d./]* - ', str(簿.問 or '')))

    def 原第幾句(k):
        拆自 = getattr(簿, '拆自', None) or {}
        return k - sum((1 for i in range(1, k + 1) if i in 拆自 and 拆自.get(i - 1) == 拆自[i]))

    def 先提過(n):
        人 = 起帳.get(n, '').split('.')[0]
        名 = 人名.get(人)
        句 = [原第幾句(int(m[1])) for f in 簿.事實 if f[0] == '移轉' and 人 in (f[3], f[4]) and (m := re.match('S(\\d+)\\.', str(f[1])))]
        只說要的 = {原第幾句(k) for k in getattr(簿, '只說要的', ())}
        return bool(名 and 句 and any((re.search(f'\\b{re.escape(str(名))}\\b', s) and re.search('\\d', s) and (not _只說裝得下(s, 問還能)) for i, s in enumerate(文們[:min(句)]) if i not in 只說要的)))

    def 暗示有(n):
        人 = 起帳.get(n, '').split('.')[0]
        句 = [原第幾句(int(m[1])) for f in 簿.事實 if f[0] == '移轉' and 人 == f[4] and (m := re.match('S(\\d+)\\.', str(f[1])))]
        頭 = re.match('\\D*(?:\\d[\\d,./]*\\W+\\w+)?', 文們[min(句)])[0] if 句 and min(句) < len(文們) else ''
        return bool(re.search('\\b(?:more|(?<!\\bin )(?<!\\binto )(?<!\\bon )(?<!\\bonto )another|already|additional|extra)\\b', 頭, re.I))
    候 = [n for n in 候 if not 先提過(n) and (not 暗示有(n))]
    if not 候:
        return None
    問 = ' '.join(next((map(str, f[4]) for f in 簿.事實 if f[0] == '加總' and f[3] == 簿.問), [str(簿.問 or '')]))
    if (set(re.findall('@t(\\d+)', 問)) == {'0'} or 問 in 候) and any((re.search(f'(?<!\\w){re.escape(x)}(?!\\w)', 問) for n in 候 for x in (n, 起帳[n]))):
        return (簿.輸出(None)[1], {'判': '拒', '拒因': '題目沒說原本有幾個'})
    for n in 候:
        簿.量名[n] = 0
        簿.量角色[n] = dict(簿.量角色[n], 角色='起始·預設0（依 12-07 使用者決定）')
    表 = 簿.輸出(None)[1]
    r = 算一張表(表)
    return (表, r) if r.get('判') == '答' else None
