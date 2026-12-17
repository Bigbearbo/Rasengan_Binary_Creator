# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
from fractions import Fraction as F

def 開():
    return os.environ.get('思考迴圈_餘數', '1') not in ('0', 'false', 'False')
_平分 = re.compile('\\b(?:equal(?:ly)?|evenly|even(?= (?:groups|piles|shares|parts))|(?:the )?same (?:number|amount)|as many(?: [a-z]+){0,2} as (?:possible|(?:s?he|they|we|you|I|it|[A-Z][a-z]+) (?:could|can|is able to|was able to))|(?:in|on|into) each [a-z]+|(?:must|has to|have to) be full|full (?:rows?|boxes|bags|groups|crates))\\b')
_問剩 = re.compile('\\b(?:left|leftover|remain(?:s|ing|ed)?|extra)\\b', re.I)
_問排 = re.compile('\\b(?:each|every|per|more|need|needs|needed|how long|percent|fraction)\\b', re.I)
_擋 = re.compile('\\b(?:dozens?|half|halves|twice|double|triple|thrice|percent|quarter|third)\\b|%|\\d/\\d', re.I)
_one習 = re.compile('\\b(?:no one|each one|every one|one another|one at a time|one by one|one of (?:them|us))\\b', re.I)
_每 = re.compile('\\b(?:each|per|every|apiece|a piece)\\b', re.I)

def _數詞():
    import 思考迴圈 as T
    return T._數詞

def _單數(w):
    w = (w or '').lower()
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if w.endswith(('ches', 'shes', 'xes', 'sses')):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w
_形 = {'red', 'blue', 'green', 'small', 'big', 'large', 'new', 'colorful', 'more', 'of', 'his', 'her', 'their', 'the', 'its', 'sweet-tooth', 'equal', 'different', 'whole', 'full', 'extra'}

def _後名(q, 尾, 原=False):
    s = q[尾:]
    m = re.match('-([a-z]+)', s)
    if m:
        return m.group(1) if 原 else _單數(m.group(1))
    ws = re.findall("[A-Za-z][A-Za-z'-]*", s)[:5]
    for i, w in enumerate(ws):
        if w.lower() in _形:
            continue
        if i + 1 < len(ws) and re.fullmatch('[a-z]+s', ws[i + 1]) and (not w.endswith('s')) and (ws[i + 1] not in ('is', 'was', 'has', 'does', 'as', 'this', 'its', 'his', 'us')) and re.match('\\s*' + re.escape(w) + '\\s+' + re.escape(ws[i + 1]), s[s.find(w):]):
            return f'{w} {ws[i + 1]}' if 原 else _單數(ws[i + 1])
        return w if 原 else _單數(w)
    return ''

def _數們(q):
    詞 = _數詞()
    out = []
    for m in re.finditer('(?<![\\w.])(\\d[\\d,]*(?:\\.\\d+)?)', q):
        t = m.group(1).rstrip(',')
        out.append((m.start(), m.start() + len(t), F(t.replace(',', '')), t))
    遮 = _one習.sub(lambda m: '#' * len(m.group(0)), q)
    for m in re.finditer('\\b(' + '|'.join(sorted(詞, key=len, reverse=True)) + ')\\b', 遮, re.I):
        out.append((m.start(), m.end(), F(詞[m.group(1).lower()]), m.group(1)))
    return sorted(out)

def _切問(q):
    q = re.sub('\\b(Mr|Mrs|Ms|Dr|St|Jr)\\.\\s+', '\\1 ', q)
    m = re.search('([^.!?]*\\?)\\s*$', q)
    if not m:
        m = re.search('((?:how many|how much)[^.!?]*)[.!]?\\s*$', q, re.I)
    return m.group(1) if m else ''

def _數字串(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else str(float(v))

def 求(q):
    if not 開() or not q:
        return None
    try:
        from 句子成分 import 複合數詞正規
        q2, 修們 = 複合數詞正規(q)
    except Exception:
        q2, 修們 = (q, [])
    q = q2
    問 = _切問(q)
    hm = re.search('\\bhow (?:many|much)\\b.*', 問, re.I)
    if not hm or not _問剩.search(hm.group(0)) or _問排.search(hm.group(0)):
        return None
    if not _平分.search(q) or _擋.search(q) or re.search('\\b(?:hundred|thousand|million)\\b', q, re.I):
        return None
    if re.search('\\b(?:among|between|into|across)\\s+(?:several|some|a few|many|a number of|multiple)\\b', q, re.I):
        return None
    數 = _數們(q)
    if len(數) != 2 or any((v.denominator != 1 for _, _, v, _ in 數)):
        return None
    (a0, a1, va, ta), (b0, b1, vb, tb) = 數
    if va == vb:
        return None
    (n0, n1, N, tn), (m0, m1, M, tm) = ((a0, a1, va, ta), (b0, b1, vb, tb)) if va > vb else ((b0, b1, vb, tb), (a0, a1, va, ta))
    if M < 2:
        return None
    if re.match('\\s+(?:[a-z\\-]+ ){1,4}?(?:in|on|inside|per|for) (?:each|every)\\b', q[n1:]):
        return None
    名N, 名M = (_後名(q, n1), _後名(q, m1))
    窗 = q[max(0, m0 - 45):m1 + 25]
    每份 = bool(_每.search(窗)) and 名M == 名N or bool(re.search('\\b(?:cost|costs|priced at|sells? for)\\s+\\$?$', q[max(0, m0 - 20):m0]))
    if 名M == 名N and (not 每份):
        return None
    if 名N == 'dollar' and (not 每份) and re.search('\\b(?:cost|costs|price|each)\\b', q[m1:m1 + 25]):
        每份 = True
    qm = re.search('\\bhow many ([a-z]+(?: [a-z]+)?)', hm.group(0), re.I)
    if qm:
        問名 = [_單數(w) for w in qm.group(1).split()]
        if 名M and 名M != 名N and (名M in 問名) and (名N not in 問名):
            return None
    k, r = divmod(int(N), int(M))
    用 = k * int(M)
    原N = _後名(q, n1, True) or 'units'
    原M = _後名(q, m1, True) or 'shares'
    if 原N.lower() == 'of' or 原N.lower() in _形:
        原N = 'units'
    單N = 原N if 原N.endswith('s') or 原N.lower() == 'money' else 原N + 's'
    物N = 單N if r != 1 else _單數(原N) if 原N != 'units' else 'unit'
    錢 = 名N == 'dollar'
    步 = [f'{o} is {n}.' for o, n in 修們]
    if 每份:
        步.append(f"Each one takes {int(M)} {單N}, so {_數字串(N)} ÷ {int(M)} = {k} at most ({k} × {int(M)} = {用} {單N}{(' spent' if 錢 else ' used')}).")
    else:
        步.append(f'Sharing {_數字串(N)} {單N} equally among {int(M)} {原M}: {_數字串(N)} ÷ {int(M)} = {k} each, which uses {k} × {int(M)} = {用}.')
    步.append(f"{_數字串(N)} − {用} = {r} {物N} {('is' if r == 1 else 'are')} left (the remainder).")
    return {'答': F(r), '步': 步, '工具': ['取餘數（整除後剩下）'], 'N': N, 'M': M, '每份': 每份}
if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    x = 求(' '.join(sys.argv[1:]))
    print(x)
