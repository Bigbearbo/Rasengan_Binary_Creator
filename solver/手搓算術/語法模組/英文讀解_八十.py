# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
from fractions import Fraction
_預設 = '1'

def 開(型=''):
    if os.environ.get('讀英八十比例', _預設) in ('0', '', 'false', 'False'):
        return False
    return not 型 or os.environ.get(f'讀英八十比例_{型}', '1') not in ('0', '', 'false', 'False')
_N = '\\d[\\d,]*(?:\\.\\d+)?'
_約 = re.compile('(?i)\\b(?:approximately|approx\\.?|about|nearly|around|roughly|almost)\\b')
_減 = '(?:reduc|decreas|cut|lower|drop|fell|fall|declin|shrank|shrink|discount|mark(?:ed|s)? down|markdown|sale|off\\b)'
_增 = '(?:increas|rais|rose|rise|grew|grow|went up|go(?:es)? up|mark(?:ed|s)? up|markup|hike|inflat|appreciat)'
_原問 = re.compile('(?i)\\b(?:original(?:ly)?|initial(?:ly)?|at first|in the beginning|at the (?:start|beginning)|before (?:the|it|its|that)|(?:regular|full|old|previous|former|usual) (?:price|cost|number|amount|value|salary|population)|used to)\\b')
_錢 = '(?:\\$|Rs\\.? ?|INR ?|USD ?|€|£)'

def _值(s):
    s = s.replace(',', '')
    v = Fraction(s)
    return Fraction(round(float(v), 6)).limit_denominator(10 ** 6) if len(s.split('.')[-1]) > 8 else v

def _數們(全):
    t = re.sub('(?i)\\b(?:p\\.\\s?a\\.|per annum)', ' ', 全)
    return [m.group(0) for m in re.finditer('(?<![\\w.])' + _N + '(?![\\w])', t)]

def _乾數(v, 約):
    if 約 and Fraction(v).denominator != 1:
        return Fraction(int(Fraction(v) + Fraction(1, 2)))
    return v
_by = re.compile('(?i)\\bby (?:approximately |approx\\.? |about |nearly |around |roughly |almost )?(?P<p>' + _N + ') ?(?:%|percent\\b)(?P<中>[^.?!]*?)\\bto (?:approximately |about |nearly |around |roughly )?(?P<cur>' + _錢 + ')?(?P<n>' + _N + ')(?![\\w%])')
_with = re.compile('(?i)\\b(?:for|to|at|is|costs?|sells? for|sold for|priced at) (?P<cur>' + _錢 + ')?(?P<n>' + _N + ')(?![\\w%])[^.?!]*?\\b(?:with|after) (?:an? )?(?P<p>' + _N + ') ?(?:%|percent\\b) (?P<d>[a-z]+(?: [a-z]+)?)')
_after = re.compile('(?i)\\bafter (?:an? )?(?P<p>' + _N + ') ?(?:%|percent\\b) (?P<d>[a-z]+(?: [a-z]+)?)[^.?!]*?\\b(?:is|was|costs?|cost|has|had|becomes?|became|sells? for|sold for|to|at|now) (?:only |just |now )?(?P<cur>' + _錢 + ')?(?P<n>' + _N + ')(?![\\w%])')

def _方向(片):
    減, 增 = (bool(re.search('(?i)' + _減, 片)), bool(re.search('(?i)' + _增, 片)))
    if 減 == 增:
        return None
    return -1 if 減 else 1

def 變化反推(句們):
    全 = ' '.join(句們)
    問 = 句們[-1]
    if not _原問.search(問) or len(_數們(全)) != 2:
        return None
    身 = ' '.join(句們[:-1])
    m = _by.search(身)
    if m:
        頭 = 身[max(0, m.start() - 60):m.start()]
        向 = _方向(頭 + ' ' + m.group('中'))
        if re.search('(?i)\\bfrom\\b', m.group('中')):
            return None
    else:
        m = _with.search(身) or _after.search(身)
        if not m:
            return None
        向 = _方向(m.group('d'))
    if 向 is None:
        return None
    p, n = (_值(m.group('p')) / 100, _值(m.group('n')))
    if 向 < 0 and p >= 1:
        return None
    原 = n / (1 + 向 * p)
    約 = bool(_約.search(全))
    v = _乾數(原, 約)
    return (v, '比例 變化反推', f"新量 {n}＝原量 ×（1 {('−' if 向 < 0 else '＋')} {p}）→ 原量 {原}" + ('（題說約 → 取整數）' if v != 原 else ''))
_率 = re.compile('(?i)(?P<r>' + _N + ') ?(?:%|percent\\b)(?: (?:p\\.\\s?a\\.?|per annum|per year|a year|annually|yearly|each year|every year|annual(?:ly)?|compounded annually))?')
_年 = re.compile('(?i)\\b(?:for|in|after|over) (?:a period of )?(?P<n>\\d+) years?\\b')
_本問 = re.compile('(?i)\\b(?:principal|sum (?:invested|deposited|lent|borrowed)|initial (?:amount|investment|deposit|sum)|how much (?:money )?(?:was|did|does|should|must|has) [a-z ]*?(?:invest|deposit|lend|lent|borrow|put)|original (?:amount|sum|investment))')
_額問 = re.compile('(?i)\\b(?:amount|how much (?:money )?(?:will|would|does|did) [a-z ]*?(?:have|get|receive|be worth|grow|owe|pay back)|total (?:value|amount|money)|be worth|in (?:the|his|her|their) (?:account|bank))')
_息問 = re.compile('(?i)\\bhow much (?:simple |compound )?interest\\b|\\bwhat (?:is|was|will be) the (?:simple |compound )?interest\\b|\\binterest (?:earned|paid|received)\\b')

def 利息(句們):
    全 = ' '.join(句們)
    if not re.search('(?i)\\binterest\\b', 全):
        return None
    數 = _數們(全)
    r_, y_ = (_率.search(全), _年.search(全))
    if len(數) != 3 or not r_ or (not y_):
        return None
    r, n = (_值(r_.group('r')) / 100, int(y_.group('n')))
    剩 = [x for x in 數 if x not in (r_.group('r'), y_.group('n'))]
    if len(剩) != 1:
        return None
    x = _值(剩[0])
    複 = bool(re.search('(?i)\\bcompound(?:ed)?\\b', 全))
    單 = bool(re.search('(?i)\\bsimple interest\\b', 全))
    if 複 == 單 and n > 1:
        return None
    因 = (1 + r) ** n if 複 or n == 1 else 1 + r * n
    問 = 句們[-1]
    if _本問.search(問):
        return (x / 因, '比例 利息反推', f"本利和 {x}＝本金 ×{('（1＋' + str(r) + '）^' + str(n) if 複 else '（1＋' + str(r) + '×' + str(n) + '）')} → 本金 {x / 因}")
    if _息問.search(問):
        return (x * (因 - 1), '比例 利息', f'利息＝本金 {x} ×（{因} − 1）＝{x * (因 - 1)}')
    if _額問.search(問):
        return (x * 因, '比例 本利和', f'本利和＝本金 {x} × {因}＝{x * 因}')
    return None
_算們 = (('變化', 變化反推), ('利息', 利息))

def 算(句們):
    if not 開():
        return None
    if len(句們) == 1:
        句們 = [s for s in re.split('(?i)\\s*[.!]\\s+(?=(?:how|what|find|calculate|determine)\\b)', 句們[0]) if s.strip()]
    for 名, f in _算們:
        if 開(名):
            try:
                x = f(句們)
            except Exception:
                x = None
            if x and x[0] is not None and (x[0] > 0):
                return x
    return None

def 觸發(q):
    from 英文讀解_六三 import 切句
    old = os.environ.get('讀英八十比例')
    os.environ['讀英八十比例'] = '1'
    try:
        return 算(切句(q)) is not None
    finally:
        if old is None:
            os.environ.pop('讀英八十比例', None)
        else:
            os.environ['讀英八十比例'] = old
