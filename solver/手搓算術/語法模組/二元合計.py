# -*- coding: utf-8 -*-
import re
from fractions import Fraction
_數詞 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}
_N = '(\\d[\\d,]*|one|two|three|four|five|six|seven|eight|nine|ten)'

def _數(s):
    s = s.lower()
    return Fraction(_數詞[s]) if s in _數詞 else Fraction(s.replace(',', ''))

def _單(w):
    w = w.lower().strip()
    for 尾, 換 in (('ies', 'y'), ('ches', 'ch'), ('shes', 'sh'), ('sses', 'ss'), ('xes', 'x'), ('s', '')):
        if w.endswith(尾) and len(w) > len(尾) + 1:
            return w[:-len(尾)] + 換
    return w

def _串(x):
    return str(x.numerator) if x.denominator == 1 else f'{x.numerator}/{x.denominator}'

def 事實表(q):
    低 = ' ' + re.sub('\\s+', ' ', q.strip()).lower() + ' '
    每 = re.findall('\\beach ([a-z][a-z\\-]*) (?:has|have|had|costs?|weighs?) ' + _N + '(?: ([a-z]+))?', 低)
    if len(每) < 2:
        return None
    (A, α, U1), (B, β, U2) = (每[0], 每[1])
    A, B = (_單(A), _單(B))
    U = _單(U1 or U2 or '')
    if A == B or not U or (U2 and _單(U2) != U):
        return None
    α, β = (_數(α), _數(β))
    if α == β:
        return None
    N = None
    for pat in ('\\b' + _N + ' [a-z\\-]+, all [a-z\\-]+ or [a-z\\-]+', '\\b' + _N + ' (?:[a-z\\-]+ )?[a-z\\-]+ and (?:[a-z\\-]+ )?[a-z\\-]+(?: altogether| in total| combined| in all)', '\\b(?:total of|are) ' + _N + ' [a-z\\-]+ and [a-z\\-]+'):
        m = re.search(pat, 低)
        if m:
            N = _數(m.group(1))
            break
    if N is None:
        return None
    T, 扣 = (None, Fraction(0))
    for m in re.finditer('\\b' + _N + ' ([a-z]+)(?:,? including (?:his|her|their|its) own ' + _N + ')?', 低):
        if _單(m.group(2)) == U and _數(m.group(1)) not in (α, β):
            後 = 低[m.end():m.end() + 30]
            前 = 低[max(0, m.start() - 30):m.start()]
            if re.search('\\b(?:in all|in total|altogether|total)\\b', 後 + 前) or re.search('\\bcounts?\\b|\\bcounted\\b|there are|a total of', 前) or m.group(3):
                T = _數(m.group(1))
                if m.group(3):
                    扣 = _數(m.group(3))
                break
    if T is None:
        return None
    問 = re.search('how many (?:more )?([a-z][a-z\\-]*)', 低)
    if not 問:
        return None
    w = _單(問.group(1))
    if w in (A, A.split()[-1]):
        問行 = '問 群.甲 @ t0'
    elif w in (B, B.split()[-1]):
        問行 = '問 群.乙 @ t0'
    elif w == U and re.search('how many more ' + 問.group(1) + ' do (?:the )?(\\w+) have than (?:the )?(\\w+)', 低):
        mm = re.search('how many more ' + 問.group(1) + ' do (?:the )?(\\w+) have than (?:the )?(\\w+)', 低)
        a1, b1 = (_單(mm.group(1)), _單(mm.group(2)))
        if {a1, b1} != {A, B}:
            return None
        問行 = '問 ub - ua' if a1 == B else '問 ua - ub'
    else:
        return None
    總行 = f't0 加總(x2={_串(T)}, ua, ub' + (f', x3={_串(扣)})' if 扣 else ')')
    表 = '\n'.join(['名 群 = group ; 群', f'名 甲 = {A} ; 可數 不可分', f'名 乙 = {B} ; 可數 不可分', f'名 單 = {U} ; 可數 不可分', '量 a = ?', '量 b = ?', '量 ua = ?', '量 ub = ?', 't0 量(群, 甲, a)', 't0 量(群, 乙, b)', f't0 加總(x1={_串(N)}, a, b)', f't0 比較(ua, a, 單, 倍 {_串(α)})', f't0 比較(ub, b, 單, 倍 {_串(β)})', 總行, 問行])
    return (表, f'{A}＋{B}＝{N}；每個 {A} {α} {U}、每個 {B} {β} {U}；{U} 共 {T}' + (f'（含自己的 {扣}）' if 扣 else ''))

def 解(q):
    r = 事實表(q)
    if not r:
        return None
    表, 說 = r
    import 因果模擬 as CS
    結 = CS.模擬(表)
    if len(結) != 1 or 結[0].get('判') != '答' or 結[0].get('值') is None:
        return None
    值 = Fraction(str(結[0]['值']))
    return {'值': 值, '過程': [f'短句：（二元合計·概念積木）{說}', '事實表（交 因果模擬 聯立）：' + '｜'.join(表.splitlines()[4:]), *[f'推導：{x}' for x in (結[0].get('鏈') or [])[:6]], f'答：{_串(值)}']}
