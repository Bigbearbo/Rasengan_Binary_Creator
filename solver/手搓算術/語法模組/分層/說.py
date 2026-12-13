# -*- coding: utf-8 -*-
from . import 對應
未知 = ('？', '?')
空 = ('—', '-', '', None)

def _概(x):
    return x.get('概念') if isinstance(x, dict) else None

def 原樣(x):
    if isinstance(x, dict):
        return f"{x.get('概念')}({', '.join((原樣(q) for q in x.get('參數', [])))})"
    if isinstance(x, list):
        return '[' + ', '.join(map(原樣, x)) + ']'
    return str(x)

def 時說(t, 語):
    if t in 空:
        return ''
    en = {'起': ' at the start', '現在': ' now'}
    zh = {'起': '一開始', '現在': '現在'}
    return en.get(t, f' ({t})') if 語 == 'en' else zh.get(t, f'（{t}）')

def 式說(x, 語='en'):
    c = _概(x)
    if c is None:
        return 原樣(x)
    r = 對應.問('說式', x, 語, 式說)
    if r is not None:
        return r
    p = x.get('參數', [])
    if c in ('擁有', '指代'):
        o, i = (p[0], p[1])
        t = (p + ['—'] * 4)[3] if c == '擁有' else (p + ['—'])[2]
        v = p[2] if c == '擁有' and len(p) > 2 else '？'
        if v not in 未知:
            return 式說(v, 語)
        return f'the number of {i} that {o} has{時說(t, 語)}' if 語 == 'en' else f'{o}{時說(t, 語)}的{i}數量'
    詞 = {'加': (' plus ', '加'), '減': (' minus ', '減'), '乘': (' times ', '乘以'), '除': (' divided by ', '除以')}
    if c in 詞 and len(p) >= 2:
        return '(' + 詞[c][0 if 語 == 'en' else 1].join((式說(q, 語) for q in p)) + ')'
    if c == '負' and p:
        return ('minus ' if 語 == 'en' else '負的') + 式說(p[0], 語)
    if c == '遺失' and len(p) >= 2:
        return f'how many {p[1]} {p[0]} no longer has' if 語 == 'en' else f'{p[0]}一共少了多少{p[1]}'
    return 原樣(x)

def 句說(s, 語='en'):
    r = 對應.問('說', s, 語)
    if r is not None:
        return r
    c, p = (_概(s), s.get('參數', []))
    if c == '擁有' and len(p) >= 3:
        o, i, v, t = (p + ['—'])[:4]
        if v in 未知:
            return f'{o} has some {i} (amount not given)' if 語 == 'en' else f'{o}有一些{i}（沒說多少）'
        return f'{o} has {式說(v, 語)} {i}{時說(t, 語)}' if 語 == 'en' else f'{o}{時說(t, 語)}有 {式說(v, 語)} {i}'
    if c == '變化' and len(p) >= 3:
        o, i, v = p[:3]
        減 = _概(v) == '負' or (isinstance(v, str) and v.strip().startswith('-'))
        量 = 式說(v['參數'][0], 語) if _概(v) == '負' else str(v).lstrip('+-') if isinstance(v, str) else 式說(v, 語)
        from . import 概念庫 as 庫, 守恆層 as _K
        記, 詞 = 庫.找(s.get('原文'), ('流出', '變狀態') if 減 else ('流入',), 語)
        if 記 is not None:
            return f'{o} {詞} {量} {i}' if 語 == 'en' else f'{o}{詞} {量} {i}'
        if 語 == 'en':
            return f"{o}'s {i} go {('down' if 減 else 'up')} by {量}"
        return f"{o}的{i}{('少' if 減 else '多')}了 {量}"
    if c == '移轉' and len(p) >= 4:
        a, b, i, v = p[:4]
        return f'{a} gives {式說(v, 語)} {i} to {b}' if 語 == 'en' else f'{a}給{b} {式說(v, 語)} {i}'
    if c == '方程' and len(p) == 2:
        return f'{式說(p[0], 語)} equals {式說(p[1], 語)}' if 語 == 'en' else f'{式說(p[0], 語)} 等於 {式說(p[1], 語)}'
    if c == '問題' and p:
        return 'The question asks for ' + 式說(p[0], 語) if 語 == 'en' else '題目問的是：' + 式說(p[0], 語)
    return 原樣(s)

def 讀法(parsed, 語='en'):
    return [(s.get('句號'), 句說(s, 語), s.get('原文')) for s in sorted(parsed, key=lambda s: s.get('句號') or 0)]
