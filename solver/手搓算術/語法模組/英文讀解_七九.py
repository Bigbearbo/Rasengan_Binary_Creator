# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
import 句子成分 as _句成
_預設 = '1'

def 開(型=''):
    if os.environ.get('讀英七九', _預設) in ('0', '', 'false', 'False'):
        return False
    return not 型 or os.environ.get(f'讀英七九_{型}', '1') not in ('0', '', 'false', 'False')
_時 = '(?:second|minute|hour|day|night|week|month|year|morning|evening|afternoon|weekday|weekend)'
_時s = '(?:seconds?|minutes?|hours?|days?|nights?|weeks?|months?|years?)'
_數 = '\\d+(?:,\\d{3})*(?:\\.\\d+)?'

def _錢時率(s):
    s2 = re.sub('\\$\\s?(' + _數 + ') ?(?:/ ?|(?:a|an|per|each|every) )(' + _時 + ')\\b(?! of| ago| later| before| after| earlier)', lambda m: f'{_淨數(m.group(1))} dollars per {m.group(2)}', s)
    return s2

def _淨數(n):
    n = n.replace(',', '')
    return n[:-3] if n.endswith('.00') else n
import 規則語言 as _R
_頻 = {w: f"{v} time{('s' if v != 1 else '')}" for w, v in _R.值('週期·次數·字', '次').items()}

def _頻次(s):
    return re.sub('\\b(' + _R.編譯('週期·次數·字') + ') (?:a|an|per|each|every) (' + _時 + ')\\b', lambda m: f'{_頻[m.group(1).lower()]} a {m.group(2)}', s, flags=re.I)

def _隔期(s):
    s2 = re.sub('\\bevery after (\\d)', 'every \\1', s)
    s2 = re.sub('\\bfor the (?:next|following) (\\d+ ' + _時s + ')\\b', 'for \\1', s2)
    s2 = re.sub('\\bevery other (day|week|month|year|hour|minute)\\b', 'every 2 \\1s', s2)
    s2 = re.sub('\\b(' + _數 + ' (?:[a-z][a-z\\-]* ){0,3}?(?:of [a-z][a-z\\-]* )?)every (\\d+) (' + _時s + ')\\b', lambda m: f'{m.group(1)}in {m.group(2)} {m.group(3)}' if float(m.group(2)) >= 2 else m.group(0), s2)
    return s2
_錢動 = '(?:earns?|earned|makes?|made|gets?|got|charges?|charged|pays?|paid|receives?|received|spends?|spent|costs?)'
_件 = '(?P<a>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?(?: of [a-z][a-z\\-]*)?)(?: (?:picked|sold|used|made|bought))?'
_用動 = {'use': 'uses', 'uses': 'uses', 'used': 'uses', 'need': 'needs', 'needs': 'needs', 'needed': 'needs', 'take': 'takes', 'takes': 'takes', 'took': 'takes', 'eat': 'eats', 'eats': 'eats', 'ate': 'eats'}
_主 = '(?:[A-Z][a-z]+(?: [A-Z][a-z]+)?|He|She|They|It|We|I|You|The [a-z]+(?: [a-z]+)?)'

def _件率句(t):
    m = re.fullmatch(_主 + ' (?:can |could |will |would )?(?:also |only |normally |usually )?' + _錢動 + ' \\$\\s?(?P<n>' + _數 + ') (?:per|for each|for every|a|an) ' + _件 + '(?: for (?:a|an|each) [a-z][a-z\\-]*)?', t)
    if not m:
        m = re.fullmatch(_主 + ' (?:can |could |will |would )?(?:also |only |normally |usually )?(?:sells?|sold|buys?|bought) (?:each|every) ' + _件 + ' for \\$\\s?(?P<n>' + _數 + ')', t)
    if m and (not re.fullmatch(_時 + 's?', m.group('a').split()[0])) and (not re.search('\\b(?:and|than|more|less)\\b', m.group('a'))):
        return f"Each {m.group('a')} is ${_淨數(m.group('n'))}"
    m = re.fullmatch(_主 + ' (?:can |could |will |would )?(?:also |only |normally |usually )?(?P<v>use|uses|used|need|needs|needed|take|takes|took|eat|eats|ate) (?P<n>' + _數 + ') (?P<x>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*){0,2}) (?:per|for each|for every|for one|in each) (?P<a>[a-z][a-z\\-]*)', t)
    if m and (not re.fullmatch(_時 + 's?', m.group('a'))) and (not re.search('\\b(?:per|for|each|every|and|than)\\b', m.group('x'))):
        return f"Each {m.group('a')} {_用動[m.group('v')]} {m.group('n')} {m.group('x')}"
    m = re.fullmatch('(?:The |His |Her |Their )?(?P<x>[a-z][a-z\\- ]*?) (?:come|comes|came) (?:in packs of )?(?P<n>' + _數 + ')(?: (?P<x2>[a-z][a-z\\-]*))? (?:per|to a|in a|in each|in every|to each) (?P<a>[a-z][a-z\\-]*)', t, re.I)
    if m:
        x = m.group('x2') or m.group('x').lower()
        return f"Each {m.group('a')} has {m.group('n')} {x}"
    return None

def _件率(s):
    句們 = _句成.切句(s, '舊留空白')
    out = []
    for p in 句們:
        if not p.strip():
            out.append(p)
            continue
        尾 = re.search('[.!?]*$', p).group(0)
        核 = p[:len(p) - len(尾)] if 尾 else p
        if '?' in 尾:
            out.append(p)
            continue
        r = _件率句(核)
        out.append(r + 尾 if r else p)
    return ''.join(out)

def _件含句(t):
    m = re.fullmatch('(?P<s>' + _主 + ') (?P<v>(?:also )?(?:has|have|had|owns|owned|bought|buys|gets|got|collected|collects|made|makes|baked|bakes)) (?P<n>' + _數 + ') (?P<a>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?) (?:with|containing|holding) (?P<m>' + _數 + ') (?P<b>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?) (?:each|apiece|in each)', t)
    if not m or re.search('\\b(?:and|of|than|more|less)\\b', m.group('a') + ' ' + m.group('b')):
        return None
    a = m.group('a')
    單 = a[:-3] + 'x' if a.endswith('xes') else a[:-1] if a.endswith('s') and (not a.endswith('ss')) else a
    return f"{m.group('s')} {m.group('v')} {m.group('n')} {a}. Each {單} has {m.group('m')} {m.group('b')}"

def _件含(s):
    句們 = _句成.切句(s, '舊留空白')
    out = []
    for p in 句們:
        尾 = re.search('[.!?]*$', p).group(0)
        核 = p[:len(p) - len(尾)] if 尾 else p
        r = None if not p.strip() or '?' in 尾 else _件含句(核)
        out.append(r + 尾 if r else p)
    return ''.join(out)
_黏單 = '(?:km|kg|mg|ml|cm|mm|lbs?|oz|mph|kph|g|m|l)'

def _雜訊(s):
    s2 = re.sub('\\ban average of (\\d)', '\\1', s)
    s2 = re.sub('\\$\\.(\\d)', '$0.\\1', s2)
    s2 = re.sub('(?<=[\\s(])\\.(\\d)', '0.\\1', s2)
    s2 = re.sub('\\b(\\d+(?:\\.\\d+)?)(' + _黏單 + ')\\b', '\\1 \\2', s2)
    return s2
_型們 = (('雜訊', _雜訊), ('錢時率', _錢時率), ('頻次', _頻次), ('隔期', _隔期), ('件率', _件率), ('件含', _件含))

def 前寫(s):
    if not 開():
        return (s, [])
    改 = []
    for 名, f in _型們:
        if not 開(名):
            continue
        s2 = f(s)
        if s2 != s:
            改.append(名)
            s = s2
    return (s, 改)
