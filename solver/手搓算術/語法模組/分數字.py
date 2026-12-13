# -*- coding: utf-8 -*-
import re
import 共用前處理 as 共用
_特序 = {'one': 'first', 'two': 'second', 'three': 'third', 'five': 'fifth', 'eight': 'eighth', 'nine': 'ninth', 'twelve': 'twelfth'}

def _序(w):
    if w in _特序:
        return _特序[w]
    if w.endswith('ty'):
        return w[:-1] + 'ieth'
    return w + 'th'

def _分母表():
    表 = {}
    for w, n in 共用.基數.items():
        if isinstance(n, int) and 3 <= n <= 20 or n in (30, 40, 50, 60, 70, 80, 90):
            表[_序(w)] = n
    表['hundredth'] = 100
    return 表
_分母 = _分母表()
_分子式 = '(?P<n>' + '|'.join(sorted((w for w, n in 共用.基數.items() if isinstance(n, int) and 1 <= n <= 20), key=len, reverse=True)) + '|an?)'
_式 = re.compile('(?i)\\b' + _分子式 + '[- ](?P<d>' + '|'.join(sorted(_分母, key=len, reverse=True)) + ')(?P<s>s)?\\b(?P<of>\\s+of\\b)?')

def 換(s):

    def f(m):
        n = m.group('n').lower()
        v = 1 if n in ('a', 'an') else 共用.基數[n]
        複 = bool(m.group('s'))
        if not 複 and (not (v == 1 and m.group('of'))):
            return m.group(0)
        if 複 and v == 1:
            return m.group(0)
        if not 複 and _分母[m.group('d').lower()] <= 10:
            return m.group(0)
        return f"{v}/{_分母[m.group('d').lower()]}" + (m.group('of') or '')
    return _式.sub(f, s)

def 正規(句):
    新 = 換(句)
    return [新] if 新 != 句 else None
