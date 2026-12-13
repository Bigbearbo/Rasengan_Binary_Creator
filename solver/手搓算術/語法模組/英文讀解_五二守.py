# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
from fractions import Fraction as _F

def _開(名=''):
    if os.environ.get('英文讀解_五二無') == '1':
        return False
    return not 名 or f'--不要讀解_五二{名}' not in sys.argv
_照抄行 = re.compile('^（|說法|改寫|輸入標準化')

def _過程(r):
    return [str(x) for x in r.get('過程', []) if not _照抄行.search(str(x))]

def _句(q):
    return [s for s in _句成.切句(q.strip()) if s]

def _數們(s):
    out = set()
    for x in re.findall('(?<![\\d.])\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?', s):
        try:
            out.add(_F(x.replace(',', '')))
        except (ValueError, ZeroDivisionError):
            pass
    return out
_面額RE = re.compile('\\$(\\d+)(?:-dollar)? (?:bills?|notes?)\\b|\\b(\\d+)[- ]dollar (?:bills?|notes?)\\b', re.I)

def _面額相加(q, r):
    面 = {m.group(1) or m.group(2) for m in _面額RE.finditer(q)}
    if not 面:
        return None
    文 = ' '.join(_過程(r))
    for d in 面:
        if re.search(f'(?<![\\d.]){d}(?![\\d.])\\s*[＋+]|[＋+]\\s*\\$?{d}(?![\\d.])', 文):
            return f'面額相加：{d} 是一張的面額，過程拿它當加數'
    return None
_時根 = {'second': 'second', 'minute': 'minute', 'hour': 'hour', 'day': 'day', 'week': 'week', 'month': 'month', 'year': 'year'}
_換 = {frozenset({'year', 'month'}): 12, frozenset({'week', 'day'}): 7, frozenset({'year', 'week'}): 52, frozenset({'year', 'day'}): 365, frozenset({'day', 'hour'}): 24, frozenset({'hour', 'minute'}): 60, frozenset({'minute', 'second'}): 60, frozenset({'month', 'day'}): 30, frozenset({'month', 'week'}): 4}
_時U = '(seconds?|minutes?|hours?|days?|weeks?|months?|years?)'

def _根(u):
    return u.lower().rstrip('s')

def _每單位錯配(q, r):
    問 = _句(q)[-1] if _句(q) else ''
    m = re.search('\\b(?:per|each|every|a)\\s+' + _時U + '\\b', 問, re.I)
    if not m:
        m = re.search('\\b(month|week|year|dai|hour)ly\\b', 問, re.I)
        if not m:
            return None
        U = {'dai': 'day'}.get(m.group(1).lower(), m.group(1).lower())
    else:
        U = _根(m.group(1))
    行 = _過程(r)
    文 = ' '.join(行)
    過 = set().union(*(_數們(x) for x in 行)) if 行 else set()
    for d in re.finditer('÷\\s*[\\d.,/]+\\s*' + _時U, 文):
        V = _根(d.group(1))
        if V == U:
            continue
        f = _換.get(frozenset({U, V}))
        if f is None or _F(f) not in 過:
            return f"每單位錯配：問每 {U}，過程卻 ÷ {V}（沒有換算 {f or '?'}）"
    return None
_分字 = '(?:\\d+/\\d+|half|one[- ]half|a third|one[- ]third|a quarter|one[- ]quarter|a fourth|one[- ]fourth|a fifth|one[- ]fifth|two[- ]thirds|three[- ]fourths|three[- ]quarters)'
_分倍RE = re.compile('(?<![\\d.])' + _分字 + '\\s+times\\s+(?:fewer|less|smaller|shorter|lower)\\b', re.I)

def _分數倍比較(q, r):
    m = _分倍RE.search(q)
    return f'分數倍比較：「{m.group(0)}」讀法不定（×分數？少這個分數？）' if m else None
_分底RE = re.compile('(?<![\\w/])' + _分字 + '\\s+of\\s+(?:his|her|their|its|my|our)\\s+([a-z]+)', re.I)

def _分數連用底不明(q, r):
    名句 = {}
    for k, s in enumerate(_句(q)[:-1]):
        for m in _分底RE.finditer(s):
            前 = s[max(0, m.start() - 30):m.start()].lower()
            if re.search('\\b(?:remaining|rest|left|remainder)\\b', m.group(0) + ' ' + 前):
                continue
            名句.setdefault(m.group(1).lower(), set()).add(k)
    if not any((len(v) >= 2 for v in 名句.values())):
        return None
    名 = next((k for k, v in 名句.items() if len(v) >= 2))
    return f'分數連用底不明：兩句都寫「分數 of his {名}」，底是原量還是剩量不定'
_守們 = [('面額相加', _面額相加), ('每單位錯配', _每單位錯配), ('分數倍比較', _分數倍比較), ('分數連用底不明', _分數連用底不明)]

def 守(q, r):
    if not isinstance(r, dict) or r.get('status') != 'ok' or (not _開()):
        return r
    for 名, f in _守們:
        if not _開(名):
            continue
        try:
            因 = f(q, r)
        except Exception:
            因 = None
        if 因:
            因 = f'讀英文五二守門·{因}'
            return {'status': 'refuse', '路由': r.get('路由', '英文讀解'), 'value': None, '推測': False, '拒因': 因, '過程': [*[x for x in r.get('過程', []) if not str(x).startswith('答：')], f"沒答：{因}（原答 {r.get('value')}）"]}
    return r
