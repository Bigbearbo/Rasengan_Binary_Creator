# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
from fractions import Fraction
_分數 = {'half': Fraction(1, 2), 'a half': Fraction(1, 2), 'one half': Fraction(1, 2), 'a third': Fraction(1, 3), 'one third': Fraction(1, 3), 'two thirds': Fraction(2, 3), 'a quarter': Fraction(1, 4), 'one quarter': Fraction(1, 4), 'one fourth': Fraction(1, 4), 'a fourth': Fraction(1, 4), 'three quarters': Fraction(3, 4), 'three fourths': Fraction(3, 4), 'one fifth': Fraction(1, 5), 'two fifths': Fraction(2, 5)}
_狀態反 = {'unopened': 'opened', 'opened': 'unopened', 'damaged': 'undamaged', 'undamaged': 'damaged', 'broken': 'unbroken', 'unbroken': 'broken', 'unused': 'used', 'used': 'unused', 'unsold': 'sold', 'sold': 'unsold'}

def 開():
    return os.environ.get('吸附_集合鏈', '1') != '0'

def _單(w):
    w = w.lower()
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if w.endswith(('ches', 'shes', 'xes', 'sses')):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w

def _數表():
    try:
        import 吸附
        吸附._詞典()
        return {k: Fraction(str(v)) for k, v in (吸附._快.get('數') or {}).items() if k not in ('both', 'pair')}
    except Exception:
        return {}

def _份(s, 數):
    s = s.strip().lower()
    if s in _分數:
        return _分數[s]
    if re.fullmatch('\\d+', s):
        return int(s)
    if re.fullmatch('\\d+/\\d+', s):
        return Fraction(s)
    if s in 數:
        return int(數[s])
    return None
_份P = '(half|a half|one half|a third|one third|two thirds|a quarter|one quarter|one fourth|a fourth|three quarters|three fourths|one fifth|two fifths|\\d+/\\d+|\\d+|[a-z]+)'

def 解(q):
    if not 開() or not q:
        return None
    try:
        import 集合表
    except Exception:
        return None
    數 = _數表()
    句們 = [x.strip() for x in re.split('(?<=[.?!])\\s+', q.strip()) if x.strip()]
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    陳 = []
    for s in 句們[:-1]:
        陳 += [c.strip(' ,.') for c in re.split(',\\s*and\\s+(?=all the others|the others|the rest|the remaining)', s.rstrip('.'))]
    問 = 句們[-1].rstrip('?').strip()
    t = 集合表.表()
    名 = {}
    根 = 根物 = None
    每 = {}
    末 = None
    巢 = None
    行 = []
    for c in 陳:
        低 = c.lower()
        m = re.match('^(?:(?:a|an|the) [a-z ]+? (?:contains|has|holds|had|have|held)|there (?:are|were|is|was)) (\\d+|[a-z]+) ([a-z]+)$', 低)
        if m and 根 is None and (_份(m.group(1), 數) is not None) and isinstance(_份(m.group(1), 數), int):
            根物 = _單(m.group(2))
            根 = t.新('物', _份(m.group(1), 數), [], c, 根物)
            行.append(f'集 {根} = {根物} ; 基數 {_份(m.group(1), 數)}')
            continue
        m = re.match('^(?:a|an|the) [a-z ]+? received (\\d+|[a-z]+) ([a-z]+)(?: [a-z ]+?)? and (\\d+|[a-z]+) more(?: [a-z ]+)?$', 低)
        if m and 根 is None and isinstance(_份(m.group(1), 數), int) and isinstance(_份(m.group(3), 數), int):
            根物 = _單(m.group(2))
            n = _份(m.group(1), 數) + _份(m.group(3), 數)
            根 = t.新('物', n, [], c, 根物)
            行.append(f'集 {根} = {根物} ; 基數 {n}（{m.group(1)}＋{m.group(3)}）')
            continue
        m = re.match('^of the (\\d+|[a-z]+) ([a-z]+)(?: in [a-z ]+)?,? ' + _份P + ' (?:of them )?(joined|like|liked|chose|play|played|have|had|are|were) (?:the )?([a-z ]+)$', 低)
        if m and 根 is None and isinstance(_份(m.group(1), 數), int) and (_份(m.group(3), 數) is not None):
            根物 = _單(m.group(2))
            根 = t.新('物', _份(m.group(1), 數), [], c, 根物)
            子名 = m.group(5).strip()
            名[子名] = t.取(根, _份(m.group(3), 數), c, 子名)
            末 = (根, 名[子名])
            行 += [f'集 {根} = {根物} ; 基數 {_份(m.group(1), 數)}', f'集 {名[子名]} = 取({根}, {_份(m.group(3), 數)}) ; {子名}']
            continue
        if 根 is None:
            return None
        m = re.match('^each ([a-z]+) (?:contains|has|holds) (\\d+|[a-z]+) ([a-z]+)$', 低)
        if m and isinstance(_份(m.group(2), 數), int):
            每[_單(m.group(1))] = (_單(m.group(3)), _份(m.group(2), 數))
            行.append(f'每份 {_單(m.group(1))} = {_份(m.group(2), 數)} {_單(m.group(3))}')
            continue
        m = re.match('^' + _份P + ' of (?:them|the ([a-z]+))(?: (?:that|which) (?:are|is|were) not ([a-z]+))? (?:are|is|were) ([a-z]+)$', 低)
        if m and _份(m.group(1), 數) is not None and (m.group(2) is None or _單(m.group(2)) == 根物):
            母 = 根
            if m.group(3):
                if m.group(3) not in 名:
                    return None
                母 = t.差(根, 名[m.group(3)], c, f'not {m.group(3)}')
                行.append(f'集 {母} = 差({根}, {名[m.group(3)]}) ; not {m.group(3)}')
            名[m.group(4)] = t.取(母, _份(m.group(1), 數), c, m.group(4))
            末 = (母, 名[m.group(4)])
            行.append(f'集 {名[m.group(4)]} = 取({母}, {_份(m.group(1), 數)}) ; {m.group(4)}')
            continue
        m = re.match('^' + _份P + ' of the ([a-z]+) who (?:joined|like|liked|chose|played|had) (?:the )?([a-z ]+?) also (?:joined|like|liked|chose|played|had) (?:the )?([a-z ]+)$', 低)
        if m and _份(m.group(1), 數) is not None and (m.group(3).strip() in 名):
            母 = 名[m.group(3).strip()]
            巢 = t.取(母, _份(m.group(1), 數), c, f'{m.group(3).strip()} 且 {m.group(4).strip()}')
            名[m.group(4).strip()] = None
            末 = (母, 巢)
            行.append(f'集 {巢} = 取({母}, {_份(m.group(1), 數)}) ; {m.group(3).strip()} 且 {m.group(4).strip()}')
            continue
        m = re.match('^(?:all )?the (?:others|rest|remaining(?: [a-z]+)?|remainder)(?: of (?:the|them) [a-z]+)? (?:are|is|were) ([a-z]+)$', 低)
        if m and 末 is not None:
            名[m.group(1)] = t.差(末[0], 末[1], c, m.group(1))
            行.append(f'集 {名[m.group(1)]} = 差({末[0]}, {末[1]}) ; {m.group(1)}')
            continue
        m = re.match('^(\\d+|[a-z]+) of the ([a-z]+) (?:are|is|were) (?:still )?([a-z]+)$', 低)
        if m and isinstance(_份(m.group(1), 數), int) and (_單(m.group(2)) == 根物) and (m.group(3) in _狀態反):
            名[m.group(3)] = t.取(根, _份(m.group(1), 數), c, m.group(3))
            行.append(f'集 {名[m.group(3)]} = 取({根}, {_份(m.group(1), 數)}) ; 狀態 {m.group(3)}')
            continue
        return None
    低問 = 問.lower()
    if not 低問.startswith('how many'):
        return None
    詞 = re.findall('[a-z]+', 低問)
    目 = None
    if 'both' in 詞 and 巢 is not None:
        目 = 巢
    else:
        for w in 詞:
            if w in 名 and 名[w] is not None:
                目 = 名[w]
                break
            if w in _狀態反 and _狀態反[w] in 名 and (名[_狀態反[w]] is not None):
                目 = t.補(根, 名[_狀態反[w]], 問, w)
                行.append(f'集 {目} = 補({根}, {名[_狀態反[w]]}) ; 狀態 {w}')
                break
        else:
            for k, v in 名.items():
                if v is not None and k in 低問 and (' ' in k):
                    目 = v
                    break
    if 目 is None:
        return None
    n = t.數(目)
    if n is None:
        return None
    問物 = _單(詞[2]) if len(詞) > 2 else ''
    if 問物 != 根物 and 根物 in 每 and (每[根物][0] == 問物):
        n = n * 每[根物][1]
        行.append(f'問 {目} × 每份 {每[根物][1]}')
    elif 問物 and 問物 != 根物 and (問物 not in ('of', 'are', 'is', 'were', 'did', 'do', 'does')) and (not any((問物 == _單(k) for k in 名))):
        if not (目 == 巢 or 問物 in ('student', 'people', 'person')):
            return None
    n = Fraction(n)
    if n < 0 or n.denominator != 1:
        return None
    行.append(f'問 {目}')
    return {'值': n, '過程': ['短句：（吸附·集合鏈）' + '；'.join(行) + f'＝{n}'], '表行': 行}
