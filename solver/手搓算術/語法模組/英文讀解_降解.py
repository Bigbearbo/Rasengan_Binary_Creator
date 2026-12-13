# -*- coding: utf-8 -*-
import json
import os
import re
from functools import lru_cache
from pathlib import Path
import 數詞 as _數詞表
G = Path(__file__).resolve().parent
字典檔 = G / '知識庫' / '降解字典.json'
目標形 = {'buy': ('buys', 'bought', 'bought', 'buying'), 'get': ('gets', 'got', 'got', 'getting'), 'give': ('gives', 'gave', 'given', 'giving'), 'give away': ('gives away', 'gave away', 'given away', 'giving away'), 'make': ('makes', 'made', 'made', 'making'), 'lose': ('loses', 'lost', 'lost', 'losing'), 'eat': ('eats', 'ate', 'eaten', 'eating'), 'use': ('uses', 'used', 'used', 'using'), 'spend': ('spends', 'spent', 'spent', 'spending'), 'sell': ('sells', 'sold', 'sold', 'selling'), 'pay': ('pays', 'paid', 'paid', 'paying'), 'have': ('has', 'had', 'had', 'having'), 'take': ('takes', 'took', 'taken', 'taking'), 'cost': ('costs', 'cost', 'cost', 'costing'), 'need': ('needs', 'needed', 'needed', 'needing')}
不規則來源 = {'drink': ('drinks', 'drank', 'drunk', 'drinking'), 'break': ('breaks', 'broke', 'broken', 'breaking'), 'throw': ('throws', 'threw', 'thrown', 'throwing'), 'find': ('finds', 'found', 'found', 'finding'), 'win': ('wins', 'won', 'won', 'winning'), 'catch': ('catches', 'caught', 'caught', 'catching'), 'draw': ('draws', 'drew', 'drawn', 'drawing'), 'write': ('writes', 'wrote', 'written', 'writing'), 'build': ('builds', 'built', 'built', 'building'), 'grow': ('grows', 'grew', 'grown', 'growing'), 'lend': ('lends', 'lent', 'lent', 'lending'), 'send': ('sends', 'sent', 'sent', 'sending'), 'sew': ('sews', 'sewed', 'sewn', 'sewing'), 'hand': ('hands', 'handed', 'handed', 'handing'), 'earn': ('earns', 'earned', 'earned', 'earning'), 'bake': ('bakes', 'baked', 'baked', 'baking'), 'run': ('runs', 'ran', 'run', 'running'), 'pick': ('picks', 'picked', 'picked', 'picking'), 'gain': ('gains', 'gained', 'gained', 'gaining'), 'get': ('gets', 'got', 'got', 'getting'), 'bring': ('brings', 'brought', 'brought', 'bringing'), 'collect': ('collects', 'collected', 'collected', 'collecting'), 'gather': ('gathers', 'gathered', 'gathered', 'gathering')}

def 規則形(v):
    if v in 不規則來源:
        return 不規則來源[v]
    if v.endswith('e'):
        return (v + 's', v + 'd', v + 'd', v[:-1] + 'ing')
    if v.endswith(('ch', 'sh', 's', 'x', 'z')):
        return (v + 'es', v + 'ed', v + 'ed', v + 'ing')
    if len(v) > 2 and v.endswith('y') and (v[-2] not in 'aeiou'):
        return (v[:-1] + 'ies', v[:-1] + 'ied', v[:-1] + 'ied', v + 'ing')
    if re.search('[^aeiou][aeiou][bdgmnpt]$', v) and len(v) <= 4:
        return (v + 's', v + v[-1] + 'ed', v + v[-1] + 'ed', v + v[-1] + 'ing')
    return (v + 's', v + 'ed', v + 'ed', v + 'ing')
非主詞字 = {'the', 'a', 'an', 'his', 'her', 'their', 'our', 'my', 'its', 'your', 'some', 'these', 'those', 'many', 'more', 'all', 'of', 'school', 'office', 'art', 'any', 'no', 'each', 'every', 'new', 'first', 'last', 'next', 'other', 'such', 'to', 'for', 'in', 'on', 'at', 'by', 'with', 'from', 'and', 'or', 'than', 'as', 'that', 'this', 'total', 'daily', 'weekly', 'monthly', 'online', 'big', 'small', 'large', 'same', 'own', 'only', 'also', 'even'}
助動詞 = '(?:has|have|had|having|was|were|is|are|be|been|being|get|gets|got)'
後接物 = '(?=\\s+(?:[\\$\\d]|an?\\b|the\\b|another\\b|some\\b|all\\b|half\\b|twice\\b|one\\b|two\\b|three\\b|four\\b|five\\b|six\\b|seven\\b|eight\\b|nine\\b|ten\\b|eleven\\b|twelve\\b|more\\b|them\\b|it\\b|his\\b|her\\b|their\\b|\\d))'

def 動詞模式(原, 後接='物'):
    s3, ps, pp, ing = 規則形(原)
    形們 = {原: 'b', s3: 's', ing: 'g'}
    if ps == pp:
        形們[ps] = 'p'
    else:
        形們[ps] = 'p'
        形們[pp] = 'pp'
    alts = sorted(形們, key=len, reverse=True)
    pat = '\\b(' + '|'.join((re.escape(a) for a in alts)) + ')\\b' + (後接物 if 後接 == '物' else '')
    return (pat, 形們, ps == pp)

def _首大寫(新, 舊):
    return 新[:1].upper() + 新[1:] if 舊[:1].isupper() else 新

def _前字(s, 位):
    m = re.search("([A-Za-z']+)[\\s,]*$", s[:位])
    return m.group(1).lower() if m else ''

def _前有助(s, 位):
    return bool(re.search('\\b' + 助動詞 + '\\s+(?:\\w+ly\\s+)?$', s[:位], re.I))

def 套動詞(規則, 題):
    原, 降 = (規則['原'], 規則['降'])
    pat, 形們, 同形 = 動詞模式(原, 規則.get('後接', '物'))
    t = 目標形[降]
    目 = {'b': 降, 's': t[0], 'p': t[1], 'pp': t[2], 'g': t[3]}

    def f(m):
        舊 = m.group(1)
        形 = 形們.get(舊.lower())
        if 形 is None:
            return 舊
        前 = _前字(題, m.start())
        if 形 in ('s', 'b', 'p', 'pp', 'g') and 前 in 非主詞字 and (形 != 'g'):
            return 舊
        if 形 == 'p' and 同形 and _前有助(題, m.start()):
            新 = 目['pp']
        elif 形 == 'pp' or (形 == 'p' and (not 同形) and _前有助(題, m.start())):
            新 = 目['pp']
        else:
            新 = 目[形]
        return _首大寫(新, 舊)
    return re.sub(pat, f, 題, flags=re.I)
_數詞 = {**_數詞表.冠, **_數詞表.一到(12)}

def _打(m, 原題=None):
    w = m.group(1).lower()
    n = _數詞.get(w)
    if n is None:
        try:
            n = float(w)
        except ValueError:
            return m.group(0)
    return str(int(n * 12) if float(n * 12).is_integer() else n * 12)

def _半打(m):
    return '6'
_分母 = {'half': 2, 'halves': 2, 'third': 3, 'thirds': 3, 'quarter': 4, 'quarters': 4, 'fourth': 4, 'fourths': 4, 'fifth': 5, 'fifths': 5, 'sixth': 6, 'sixths': 6, 'eighth': 8, 'eighths': 8, 'tenth': 10, 'tenths': 10}
_十 = {'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}

def _分數(m):
    n = {'a': 1, 'an': 1, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5}.get(m.group(1).lower())
    d = _分母.get(m.group(2).lower())
    return f'{n}/{d}' if n and d else m.group(0)

def _倍(m):
    w = m.group(1).lower()
    n = _數詞.get(w)
    if n is None:
        try:
            n = float(w)
        except ValueError:
            return m.group(0)
    k = {'hundred': 100, 'thousand': 1000, 'million': 1000000}[m.group(2).lower()]
    v = n * k
    return str(int(v)) if float(v).is_integer() else str(v)

def _數詞轉(m):
    w = m.group(1).lower()
    n = _數詞.get(w) or _十.get(w)
    return str(n) if n else m.group(0)

def _學生(m):
    return 'students' if m.group(0).lower().endswith('s') else 'student'
函式表 = {'dozen': _打, 'half_dozen': _半打, 'frac': _分數, 'scale': _倍, 'numword': _數詞轉}

def 套片語(規則, 題):
    flags = 0 if 規則.get('分大小寫') else re.I
    降 = 規則['降']
    fn = 函式表.get(規則.get('函式'))
    映 = 規則.get('映射組')
    if 規則.get('保留複數'):
        fn = _學生

    def f(m):
        if fn:
            新 = fn(m)
        elif 映:
            gs = {str(i + 1): g or '' for i, g in enumerate(m.groups())}
            for k, tbl in 映.items():
                gs[k] = tbl.get(gs.get(k, '').lower(), gs.get(k, ''))
            新 = re.sub('\\{(\\d)\\}', lambda x: gs.get(x.group(1), ''), 降)
        else:
            新 = m.expand(降)
        return _首大寫(新, m.group(0))
    return re.sub(規則['模式'], f, 題, flags=flags)

def 套(規則, 題):
    if 規則['型'] == '動詞':
        return 套動詞(規則, 題)
    return 套片語(規則, 題)

@lru_cache(maxsize=1)
def 載入(只可用=True, 最少救題=1):
    if not 字典檔.exists():
        return ()
    d = json.load(open(字典檔, encoding='utf-8'))
    out = []
    for r in d.get('規則', []):
        if 只可用 and r.get('狀態') != '可用':
            continue
        if r.get('救題', 0) < 最少救題:
            continue
        out.append(r)
    return tuple(out)

def 開():
    v = os.environ.get('降解字典')
    if v is not None:
        return v.strip() not in ('', '0', 'false', 'False')
    try:
        import sys
        m = sys.modules.get('團隊參數')
        if m is None:
            import importlib.util as _u
            p = G.parent.parent / '團隊系統' / '團隊參數.py'
            if p.exists():
                s = _u.spec_from_file_location('團隊參數', str(p))
                m = _u.module_from_spec(s)
                sys.modules['團隊參數'] = m
                s.loader.exec_module(m)
        if m is not None:
            return bool(m.get('降解字典', 0))
    except Exception:
        pass
    return False
句型檔 = G / '知識庫' / '降解字典_句型.json'

def 句型條目(最少救題=0):
    if not 句型檔.exists():
        return []
    d = json.load(open(句型檔, encoding='utf-8'))
    return [x for x in d['條目'] if x.get('救題', 0) >= 最少救題]

def 降解(題, 規則們=None):
    用到 = []
    for r in 載入() if 規則們 is None else 規則們:
        新 = 套(r, 題)
        if 新 != 題:
            用到.append(r['id'])
            題 = 新
    return (題, 用到)
