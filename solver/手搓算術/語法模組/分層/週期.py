# -*- coding: utf-8 -*-
import re
import sys
開 = '--不要A2週期' not in sys.argv
時間單位 = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year'}
_每主 = re.compile('\\bhave\\(\\s*every\\s*,\\s*([a-z]+?)s?\\s*,\\s*(\\d+(?:\\.\\d+)?|\\?)\\s*,\\s*-\\s*\\)', re.I)
_週期行 = re.compile('^\\s*have\\(\\s*period\\s*,\\s*([a-z]+?)s?\\s*,\\s*\\d', re.I)
每個開 = '--不要A2週期每個' not in sys.argv
_每個 = re.compile('\\bhave\\(\\s*名值\\s*,\\s*every·([^·(),]+)·([^·(),]+)·([^·(),]+)\\s*,\\s*(\\d+(?:\\.\\d+)?|\\?)\\s*,\\s*-\\s*\\)')
_每次 = re.compile('\\bhave\\(\\s*([^(),]+?)\\s*,\\s*([^(),]+?)\\s*,\\s*([^(),]+?)\\s*,\\s*(?:each|every) time\\s*\\)', re.I)
週期率開 = '--不要A2週期率' not in sys.argv
_率每 = re.compile('\\bevery\\(\\s*([a-z]+?)s?\\s*,\\s*(\\d+(?:\\.\\d+)?|\\?)\\s*\\)', re.I)

def 改(行們):
    行們 = list(行們)
    if not 開:
        return (行們, [])
    記 = []
    全 = '\n'.join(map(str, 行們))
    if not re.search('\\bperiod\\b', 全, re.I):
        單 = {m.group(1).lower() for l in 行們 for m in _每主.finditer(str(l))}
        有數 = any((m.group(2) != '?' for l in 行們 for m in _每主.finditer(str(l))))
        if 單 and 單 <= 時間單位 and 有數:
            行們 = [_每主.sub(lambda m: f'have(period, {m.group(1)}, {m.group(2)}, -)', str(l)) for l in 行們]
            記.append('every→period')
    if 週期率開 and (not re.search('\\bperiod\\b', '\n'.join(map(str, 行們)), re.I)):
        對 = {(m.group(1).lower(), m.group(2)) for l in 行們 for m in _率每.finditer(str(l))}
        單 = {u for u, _ in 對}
        數 = {n for _, n in 對 if n != '?'}
        if len(單) == 1 and 單 <= 時間單位 and (len(數) == 1):
            u, n = (next(iter(單)), next(iter(數)))
            新 = []
            for l in 行們:
                s = str(l)
                if _率每.search(s) and (not s.lstrip().startswith('ask(')):
                    尾 = re.search('\\)\\s*\\.?\\s*(\\".*)?$', s)
                    新.append(f"have(period, {u}, {n}, -). {(尾.group(1) or '' if 尾 else '')}".rstrip())
                    s = re.sub('\\brate\\(([^()]*?),\\s*every\\(\\s*[a-z]+\\s*,\\s*[^()]*\\)\\s*\\)', 'rate(\\1, period)', s, flags=re.I)
                else:
                    s = re.sub('\\brate\\(([^()]*?),\\s*every\\(\\s*[a-z]+\\s*,\\s*\\?\\s*\\)\\s*\\)', 'rate(\\1, period)', s, flags=re.I)
                    s = _率每.sub(lambda m: f'have(period, {u}, {m.group(2)}, -)', s)
                新.append(s)
            if 新 != 行們:
                行們 = 新
                記.append('rate(…, every(U,n))→period')
    if 每個開:
        新 = [_每個.sub(lambda m: f'rate({m.group(1)}, {m.group(3)}, {m.group(4)}, {m.group(2)})', str(l)) if m0 and m0.group(3).lower().rstrip('s') in 時間單位 else str(l) for l in 行們 for m0 in [_每個.search(str(l))]]
        if 新 != 行們:
            行們 = 新
            記.append('every(S,X,n,U)→rate(S,U,n,X)')
    if any((_週期行.match(str(l)) and _週期行.match(str(l)).group(1).lower() in 時間單位 for l in 行們)):
        新 = [_每次.sub(lambda m: f'rate({m.group(1)}, {m.group(2)}, {m.group(3)}, period)', str(l)) for l in 行們]
        if 新 != 行們:
            行們 = 新
            記.append('each time→rate per period')
    return (行們, 記)
