# -*- coding: utf-8 -*-
import calendar
import json
import os
import re
from fractions import Fraction as F
這裡 = os.path.dirname(os.path.abspath(__file__))
_開 = {'日曆': True, '換算表': True, 'pint': True, '數詞表': True, '小表': True, 'WordNet': True}

def 單數(w):
    w = str(w).strip().lower()
    for a, b in (('ies', 'y'), ('ches', 'ch'), ('shes', 'sh'), ('sses', 'ss'), ('ses', 's'), ('s', '')):
        if w.endswith(a) and len(w) > len(a) + 1 and (not w.endswith('ss')):
            return w[:-len(a)] + b
    return w
_月 = {m.lower(): i for i, m in enumerate(calendar.month_name) if m}
_週 = [d.lower() for d in calendar.day_name]

def 日曆(甲, 乙):
    a, b = (甲.strip().lower(), 單數(乙))
    if a in _月 and b == 'day' and (a != 'february'):
        return F(calendar.monthrange(2025, _月[a])[1])
    m = re.fullmatch('(\\w+)\\s+(?:to|through|thru|-)?\\s*(\\w+)', a)
    if m and m.group(1) in _週 and (m.group(2) in _週) and (b == 'day'):
        i, j = (_週.index(m.group(1)), _週.index(m.group(2)))
        return F((j - i) % 7 + 1)
    m = re.fullmatch('(\\w+)\\s+(?:to|through|thru)\\s+(\\w+)', a)
    if m and m.group(1) in _月 and (m.group(2) in _月) and (b == 'month'):
        return F(_月[m.group(2)] - _月[m.group(1)] + 1)
    if a == 'weekend' and b == 'day':
        return F(2)
    if a == 'week' and b in ('weekday', 'weeknight', 'school day', 'workday'):
        return F(5)
    if a in _週 and b == 'day':
        return F(1)
    if a == 'year' and b == 'month':
        return F(12)
    return None
_跳過乙 = {'score'}
定義常數 = {('percent', 'whole'): 100, ('whole', 'percent'): 100, ('whole', 'part'): 1, ('whole', 'whole'): 1, ('percentage', 'percent'): 100, ('percent', 'percent'): 100}
_庫 = None

def _知識庫():
    global _庫
    if _庫 is None:
        p = os.path.join(os.path.dirname(這裡), '知識庫', '換算.json')
        try:
            _庫 = json.load(open(p, encoding='utf-8'))['換算']
        except Exception:
            _庫 = []
    return _庫

def 換算表(甲, 乙):
    a, b = (單數(甲), 單數(乙))
    if (a, b) in 定義常數:
        return F(定義常數[a, b])
    if b in _跳過乙 or a in _跳過乙:
        return None
    if a == b:
        return None
    try:
        from 分層 import 轉換層
        for x, y in ((甲, 乙), (a, b)):
            try:
                return F(轉換層.換算率(x, y))
            except Exception:
                pass
    except Exception:
        pass
    try:
        from 分層 import 產出層
        n = 產出層.組大小(a)
        if n is not None and b not in ('time', 'times', 'part'):
            return F(n)
    except Exception:
        pass
    值們 = set()
    for e in _知識庫():
        c = e.get('換算', {})
        if a not in [單數(w) for w in e.get('詞', [])] and a != c.get('每'):
            continue
        if '值' in c and 單數(c.get('單位', '')) == b:
            值們.add(F(c['值']))
    if len(值們) == 1:
        return 值們.pop()
    return None
_U = []

def pint庫(甲, 乙):
    if not _U:
        try:
            import pint
            _U.append(pint.UnitRegistry())
        except Exception:
            _U.append(None)
    U = _U[0]
    if U is None:
        return None
    a, b = (單數(甲), 單數(乙))
    if b in _跳過乙 or a == b:
        return None
    try:
        r = (1 * U(a)).to(b).magnitude
    except Exception:
        return None
    r = F(r).limit_denominator(10000)
    if r <= 0 or not (r.denominator == 1 or r.numerator == 1):
        return None
    return r
_數詞 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'twenty': 20, 'hundred': 100, 'thousand': 1000, 'million': 1000000, 'billion': 10 ** 9, 'single': 1, 'pair': 2, 'double': 2, 'twice': 2, 'triple': 3, 'thrice': 3, 'quadruple': 4, 'half': F(1, 2)}
_來回 = re.compile('^(round trip|to and from|there and back|back and forth|forth and back|to and back|trip out from and back|to \\w+ and back|\\w+ and back)$')

def 數詞表(甲, 乙):
    a = 甲.strip().lower()
    if _來回.match(a) and 單數(乙) in ('way', 'trip', 'leg'):
        return F(2)
    if a in ('half', 'quarter', 'third') and 單數(乙) in ('part', 'whole'):
        return {'half': F(1, 2), 'quarter': F(1, 4), 'third': F(1, 3)}[a]
    if a in _數詞 and (單數(乙) in ('time', '-', '') or a in ('million', 'billion', 'thousand', 'hundred')):
        return F(_數詞[a])
    m = re.fullmatch('(one|two|three|four|five|six|seven|eight|nine|ten) (\\w+)', a)
    if m and 單數(m.group(2)) == 單數(乙):
        return F(_數詞[m.group(1)])
    return None
_表 = {('car', 'tire'): 4, ('car', 'wheel'): 4, ('motorcycle', 'tire'): 2, ('bicycle', 'tire'): 2, ('bicycle', 'wheel'): 2, ('bike', 'wheel'): 2, ('bike', 'tire'): 2, ('tricycle', 'tire'): 3, ('tricycle', 'wheel'): 3, ('unicycle', 'tire'): 1, ('unicycle', 'wheel'): 1, ('person', 'leg'): 2, ('person', 'hand'): 2, ('dog', 'leg'): 4, ('dog', 'foot'): 4, ('dog', 'back leg'): 2, ('parrot', 'leg'): 2, ('chicken', 'leg'): 2, ('emu', 'leg'): 2, ('horse', 'horseshoe'): 4, ('horse', 'leg'): 4, ('cat', 'leg'): 4, ('spider', 'leg'): 8, ('emu', 'head'): 1, ('rectangle', 'pair of sides'): 2, ('rectangle', 'side pair'): 2, ('rectangular plot', 'pair of sides'): 2, ('rectangle', 'side'): 4, ('square', 'side'): 4, ('triangle', 'side'): 3, ('road', 'opposite side'): 2, ('parent', 'person'): 2, ('parents', 'person'): 2, ('parents', 'parent'): 2, ('both', '-'): 2, ('typical earth day', 'hour'): 24, ('sandwich', 'slice of bread'): 2, ('egg', 'yolk'): 1, ('three-pointer', 'point'): 3}
_時點標籤 = {'start', 'end', 'now', 'before', 'after', 'left', 'initial', 'final', 'begin', 'beginning'}
_個體乙 = {'person', 'people', 'self', 'himself', 'herself', 'share', 'part', 'whole', 'count'}
_非個體 = {'they', 'both', 'all', 'parents', 'parent', 'couple', 'team', 'half', 'quarter', 'third', 'fourth', 'fifth', 'fold', 'twice', 'double', 'triple', 'dozen', 'pair', 'percent', 'percentage'}

def 小表(甲, 乙):
    a, b = (甲.strip().lower(), 單數(乙))
    for k in ((a, b), (單數(a), b), (a, 乙.strip().lower())):
        if k in _表:
            return F(_表[k])
    if re.fullmatch('(a|an|one|each|the|his|her|their|last|first)\\s+(.+)', a):
        tail = re.fullmatch('(?:a|an|one|each|the|his|her|their|last|first)\\s+(.+)', a).group(1)
        if 單數(tail) == b or 單數(tail.split()[-1]) == b:
            return F(1)
    if ' and ' in a and b in _個體乙 | {'neighbor', 'color', 'test', 'week'}:
        項 = [x for x in re.split(',|\\band\\b', a) if x.strip()]
        if 2 <= len(項) <= 6:
            return F(len(項))
    if b in _個體乙 and ' ' not in a and (a not in _非個體):
        return F(1)
    return None
_wn = []

def WordNet(甲, 乙):
    b = 單數(乙)
    if b in ('dollar', 'cent', 'usd', 'penny', 'dime', 'nickel', 'quarter'):
        return None
    pint庫('1', '1')
    if _U and _U[0] is not None:
        try:
            _U[0](b)
            return None
        except Exception:
            pass
    from 分層 import 詞網快照 as Q
    return Q.查('定義數', Q.鍵(甲.strip().lower(), b), lambda: _定義數現查(甲, b))

def _定義數現查(甲, b):
    if not _wn:
        try:
            from 詞網帳 import wn
            wn.synsets('dog')
            _wn.append(wn)
        except Exception:
            _wn.append(None)
    wn = _wn[0]
    if wn is None:
        return None
    值們, 名 = (set(), None)
    for s in wn.synsets(甲.strip().lower().replace(' ', '_'), pos='n')[:3]:
        g = s.definition().lower()
        for m in re.finditer('\\b(one|two|three|four|five|six|seven|eight|nine|ten|twelve|\\d+)\\s+(?:([a-z-]+)\\s+)?([a-z]+)', g):
            if m.group(2) and (m.group(2) in _數詞 or m.group(2).endswith('th')):
                continue
            if 單數(m.group(3)) == b:
                k = m.group(1)
                值們.add(F(int(k)) if k.isdigit() else F(_數詞[k]))
                名 = 名 or s.name()
    if len(值們) == 1:
        return (值們.pop(), 名)
    return None

def 查(甲, 乙, 第四格='-'):
    甲, 乙, 四 = (str(甲).strip(), str(乙).strip(), str(第四格 or '-').strip())
    if 甲 in ('-', '') and 四 not in ('-', ''):
        甲 = 四
    if _開['日曆'] and 四 not in ('-', ''):
        r = 日曆(四, 乙)
        if r is not None and 單數(乙) == 'day' and (單數(甲) in ('week', 'school week', 'work week')):
            return (r, '日曆（第四格區間）')
    for 名, f in (('日曆', 日曆), ('換算表', 換算表), ('pint', pint庫), ('數詞表', 數詞表), ('小表', 小表)):
        if not _開[名]:
            continue
        if 名 == '小表' and 四.lower() in _時點標籤:
            continue
        r = f(甲, 乙)
        if r is not None:
            return (r, 名)
    if _開['WordNet']:
        r = WordNet(甲, 乙)
        if r is not None:
            return (r[0], f'WordNet：{r[1]}')
    return None
行式 = re.compile('^\\s*\\w+\\(\\s*([^,()]+?)\\s*,\\s*([^,()]+?)\\s*,\\s*(\\?|-?[\\d./]+)\\s*(?:,\\s*([^()]*?))?\\s*\\)')

def 解析(行):
    m = 行式.match(str(行).split('"')[0])
    if not m:
        return None
    return (m.group(1), m.group(2), m.group(3), m.group(4) or '-')

def 查行(行):
    p = 解析(行)
    if p is None:
        return None
    return 查(p[0], p[1], p[3])
