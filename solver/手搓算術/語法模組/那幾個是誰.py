# -*- coding: utf-8 -*-
from __future__ import annotations
import re

def 是哪幾個(事實們: list, 提過: dict) -> dict:
    import 數詞
    import 詞形
    頭 = lambda 字: 詞形.幹(字.lower().split()[-1]) or 字.lower().split()[-1]
    出 = {}
    for g in 事實們:
        if g[0] != '量' or not re.fullmatch('[2-9]', str(g[5])) or g[4] not in 提過 or (not any((f[0] == '做量' and f[3] == g[4] for f in 事實們))):
            continue
        名 = 提過[g[4]].字
        那些 = {n: h for h, x in 提過.items() if h != g[4] and len((字 := x.字.lower().split())) == 2 and (n := 數詞.第幾.get(字[0])) and (頭(x.字) == 頭(名))}
        if ' ' not in 名 and sorted(那些) == [*range(1, int(g[5]) + 1)] and all((any((f[3] == h for f in 事實們 if f[0].startswith('做'))) for h in 那些.values())):
            出[g[4]] = '+'.join((那些[n] for n in sorted(那些)))
    return 出

def 換(行們: list, 是: dict) -> list:

    def 一格(字: str) -> str:
        們 = [y for x in 字.split('+') for y in 是.get(x, x).split('+')]
        return '+'.join(dict.fromkeys(們))
    出 = []
    for x in 行們:
        if x.startswith('填｜'):
            出.append('｜'.join((一格(k) if '+' in k and any((g in k.split('+') for g in 是)) else k for k in x.split('｜'))))
        elif x.startswith('(') and (not x.startswith(('(源 ', '(量 '))):
            出.append(re.sub('|'.join(map(re.escape, 是)) + '(?![A-Z0-9])', lambda m: 是[m[0]], x))
        else:
            出.append(x)
    return 出

def 填他們(行們: list, 問行們: list, 填: dict, 是: dict) -> list:
    import 螺旋語 as 語
    if len(是) != 1:
        return []
    return [語.行('填', d['代號'], next(iter(是.values())), '前面說的那幾個', '', '讀者指揮') for d in 語.取欄([*行們, *問行們], '空') if d['代號'] not in 填 and d['原字'].rpartition('@')[0].lower() == 'they']
