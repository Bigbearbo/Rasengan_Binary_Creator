# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
import 數詞 as _數詞表
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
中 = []

def 開():
    return os.environ.get('A1八一', '0') != '0' and '--不要A1八一' not in sys.argv
N = '\\d+(?:\\.\\d+)?'
_字數 = {**_數詞表.一到(12)}
_字式 = '|'.join(_字數)
_不名 = {'hour', 'hours', 'minute', 'minutes', 'second', 'seconds', 'day', 'days', 'week', 'weeks', 'month', 'months', 'year', 'years', 'time', 'times', 'dollar', 'dollars', 'cent', 'cents', 'percent', 'more', 'less', 'fewer', 'other', 'others', 'each', 'of', 'and', 'to', 'the', 'a', 'an'}
_項 = '(?:' + N + ') (?:[a-z]+)'
_清單 = f'{_項}(?:(?:, and |, | and ){_項})*'
_期標 = '(?:(?:in|on) (?:a|one|an|the same)|a|per|each|every) (?P<p>day|week|month)'
_清單句 = re.compile(f"(?i)^(?:[A-Za-z']+ ){{1,6}}?(?P<清單>{_清單}) {_期標}(?P<尾>(?: for (?:the next )?(?:{N}|{_字式}) (?:day|week|month|year)s?)?)$")
_句首期 = re.compile('(?i)^in (?:a|one|a single) (?P<p>day|week|month),? (?P<體>.+)$')
_期數式 = [(False, re.compile(f'(?i)\\b(?:for|in|over|during|within|to account for|across)(?: the (?:next|following))? (?P<k>{N}|{_字式}) (?P<u>day|week|month|year)s?\\b')), (True, re.compile(f'(?i)\\b(?P<k>{N}|{_字式}) times (?:a|per|each|every) (?P<u>week|month|year)\\b'))]
_問擋 = re.compile('(?i)\\b(?:each|per|average|mean|than|left|remain(?:s|ing)?|more|fewer|less|if|rate|ratio|percent|first|last|most|least|only|never|except)\\b|%')
_子集 = re.compile('(?i)\\b(?:on (?:mon|tues|wednes|thurs|fri|satur|sun)day|in the (?:morning|afternoon|evening)|at night|yesterday|today)\\b')
_虛字 = {'many', 'much', 'total', 'does', 'will', 'would', 'could', 'have', 'that', 'they', 'with', 'this', 'there', 'their', 'from', 'when'}

def _單(w):
    w = w.lower()
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if re.search('(?:ches|shes|sses|xes|oes)$', w):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        return w[:-1]
    return w
from 英文讀解_A1七九 import _正規, _句

def _數字們(s):
    return re.findall('(?<![\\w.])(' + N + ')(?![\\w.]*\\d)', s)

def _項們(txt):
    out = []
    for n, x in re.findall('(' + N + ') ([a-z]+)', txt):
        if x.lower() in _不名:
            return None
        out.append((n, _單(x)))
    return out or None

def 算(q):
    s = _正規(q)
    句們 = _句(s)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    問 = 句們[-1]
    陳 = 句們[:-1]
    候 = []
    for i, t in enumerate(陳):
        t0 = t.rstrip('.!')
        m = _清單句.match(t0)
        if m:
            項 = _項們(m.group('清單'))
            if 項:
                候.append((i, 項, m.group('p').lower()))
            continue
        m = _句首期.match(t0)
        if m:
            段 = [x.strip() for x in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+', m.group('體')) if x.strip()]
            項 = []
            for x in 段:
                mm = re.fullmatch(f"(?:[A-Za-z']+ ){{1,4}}?({N}) ([a-z]+)", x)
                if not mm or mm.group(2).lower() in _不名:
                    項 = None
                    break
                項.append((mm.group(1), _單(mm.group(2))))
            if 項 and len(項) >= 2:
                候.append((i, 項, m.group('p').lower()))
    if len(候) != 1:
        return None
    位, 項, 期1 = 候[0]
    句 = 陳[位]
    k, k字 = (None, None)
    for j, t in enumerate(陳 + [問]):
        if j == 位:
            mt = _清單句.match(t.rstrip('.!'))
            t = (mt.group('尾') if mt else '') or ''
        for 次數式, P in _期數式:
            for mm in P.finditer(t):
                if k is not None:
                    return None
                kk = Fraction(_字數[mm.group('k').lower()]) if mm.group('k').lower() in _字數 else Fraction(mm.group('k'))
                u = mm.group('u').lower()
                if 次數式:
                    if 期1 != 'day' or u != 'week':
                        return None
                    k = kk
                elif u == 期1:
                    k = kk
                elif 期1 == 'day' and u == 'week':
                    k = kk * 7
                elif 期1 == 'month' and u == 'year':
                    k = kk * 12
                else:
                    return None
                k字 = mm.group('k') if mm.group('k').lower() not in _字數 else None
    if k is None or k <= 0 or k.denominator != 1:
        return None
    需 = sorted([n for n, _ in 項] + ([k字] if k字 else []))
    if sorted(_數字們(s)) != 需:
        return None
    問 = 問.rstrip('?').strip()
    mh = re.search('(?i)\\bhow (?:many|much)\\b', 問)
    if not mh:
        return None
    問 = 問[mh.start():]
    if _問擋.search(問) or _子集.search(問):
        return None
    mq = re.search('(?i)\\bhow (?:many|much) (?:total |different )?([a-z]+)\\b', 問)
    if not mq:
        return None
    名 = _單(mq.group(1))
    if 名 in _不名:
        return None
    量 = [(Fraction(n), x) for n, x in 項]
    同 = [n for n, x in 量 if x == 名]
    if 同:
        合 = sum(同)
    else:
        if len({x for _, x in 量}) < 2:
            return None
        字 = lambda t: set(re.findall('[a-z]{4,}', t.lower()))
        if not (字(問[mq.end():]) & 字(句)) - _虛字 - {x for _, x in 量} - {x + 's' for _, x in 量}:
            return None
        合 = sum((n for n, _ in 量))
    值 = 合 * k
    if 值 <= 0 or 值.denominator != 1:
        return None
    說 = f"每期合計×期數：每{期1}（{'＋'.join((n for n, _ in 項))}）→ 所問 {合}，期數 {k}，共 {值}"
    return (值, 說)

def 解(q):
    if 中:
        return None
    try:
        x = 算(q)
    except Exception:
        return None
    if not x:
        return None
    值, 說 = x
    return {'status': 'ok', '路由': '英文讀解', 'value': int(值), '推測': False, '過程': [f'（A1八一 {說}）', f'答：{int(值)}']}
if __name__ == '__main__':
    for q in sys.argv[1:]:
        if not q.startswith('--'):
            print(解(q))
