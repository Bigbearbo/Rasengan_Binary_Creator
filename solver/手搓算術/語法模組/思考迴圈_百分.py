# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
from fractions import Fraction as F

def 開():
    return os.environ.get('思考迴圈_百分', '1') not in ('0', 'false', 'False')

def _T():
    import 思考迴圈 as T
    return T
_P = '(?P<p>\\d+(?:\\.\\d+)?)%'
_上 = {'more', 'longer', 'higher', 'bigger', 'faster', 'taller', 'heavier', 'larger', 'older', 'greater', 'more expensive', 'pricier', 'wider', 'deeper'}
_下 = {'less', 'fewer', 'shorter', 'lower', 'cheaper', 'smaller', 'slower', 'younger', 'less expensive', 'lighter', 'narrower'}
_比字 = '|'.join(sorted(_上 | _下, key=len, reverse=True))
_增 = 'increas\\w*|rais\\w*|rose|rises?|risen|grew|grows?|grown|went up|goes up|go up|gone up|jumped|jumps?|marked up|marks? up|hiked?'
_減 = 'decreas\\w*|reduc\\w*|dropp?\\w*|fell|falls?|fallen|went down|goes down|go down|lowered|lowers?|discount\\w*|marked down|marks? down|cut|cuts|slashed'
_名增 = 'increase|raise|markup|mark-up|rise|hike|price increase|pay raise|salary increase|price hike|gain'
_名減 = 'decrease|discount|reduction|price cut|cut|drop|price drop|markdown|mark-down|sale|decline'
問原樣 = re.compile('\\b(?:original(?:ly)?|before|regular|usual(?:ly)?|initial(?:ly)?|at first|full price|normal(?:ly)?|list price|last year|previous(?:ly)?|old price|beginning|start)\\b', re.I)

def 正規(q):
    if not 開():
        return q
    T = _T()
    數詞 = '|'.join(sorted(T._數詞, key=len, reverse=True))
    q = re.sub('\\b(' + 數詞 + ')(?:[ \\-](one|two|three|four|five|six|seven|eight|nine))? percent\\b', lambda m: str(T._數詞[m.group(1).lower()] + (T._數詞[m.group(2).lower()] if m.group(2) else 0)) + '%', q, flags=re.I)
    q = re.sub('(\\d+(?:\\.\\d+)?)\\s*(?:percent|per cent|pct)\\b', '\\1%', q, flags=re.I)

    def 分(m):
        v = F(m.group(1)) / 100
        if not 0 < v < 1:
            return m.group(0)
        return f'{v.numerator}/{v.denominator} of'
    return re.sub('(?<![\\w.])(\\d+(?:\\.\\d+)?)% of(?= (?:them|it|those|these|the rest|the remainder|the remaining|what|his|her|their|its|the (?!\\$?\\d)[a-z]))', 分, q, flags=re.I)

def 找(b, 句0, i, 已用, 名, 主):
    if not 開():
        return []
    T = _T()
    out = []
    人 = {w for _, w in 名}

    def 佔(m):
        if any((p in 已用 for p in range(m.start('p'), m.end('p') + 1))):
            return False
        已用.update(range(m.start('p'), m.end('p') + 1))
        return True

    def 後數(st):
        mm = re.search('(?<![\\w.])(?P<pre>\\bfrom |\\bto |\\bfor |\\bat |\\bcosts? |\\bis |\\bwas |\\bnow |\\bbe |\\bpays? |\\bpaid )?(?P<n>\\$?\\d[\\d,]*(?:\\.\\d+)?)(?!%|\\d)', 句0[st:])
        if not mm:
            return None
        return ('前' if (mm['pre'] or '').strip() == 'from' else '後', st + mm.start('n'))

    def 人比(m, k, 種='倍'):
        y = m.groupdict().get('y') or ''
        nm = y.split()[0] if y else ''
        if nm and (nm in 人 or (nm[:1].isupper() and nm not in T._非名)) and 佔(m):
            nm = re.sub("'s?$", '', nm)
            a = T._比較主(句0, 名, m.start()) or 主
            if a == nm:
                已用.difference_update(range(m.start('p'), m.end('p') + 1))
                return False
            b.關係.append({'種': 種, 'a': a, 'b': nm, '單': None, '維': None, 'k': k, 'c': F(0), '句': i, '百': m['p']})
            b.數.append({'句': i, '字': m['p'] + '%', '關': len(b.關係) - 1})
            return True
        return False

    def 加(m, k, 種, **kw):
        if not 佔(m):
            return
        p = F(m['p'])
        out.append(dict({'種': 種, 'k': k, 'c': F(0), '起': m.start('p'), '止': m.end('p') + 1, '字': m['p'] + '%', 'u': [], 'y': [], 't': False, 'w': '', '百': p}, **kw))
    for m in re.finditer(_P + ' of (?:the |his |her |their |its |a |an |all )?(?=\\$?\\d)', 句0):
        st = m.end()
        n = re.match('\\$?\\d[\\d,]*(?:\\.\\d+)?', 句0[st:])
        if n:
            加(m, F(m['p']) / 100, '百', 錨位=st, 說種='of')
    for m in re.finditer(_P + " as (?:much|many)(?P<u>(?: (?!as\\b)[a-z\\-]+){0,2}) as (?:the |his |her |their |a |an )?(?P<y>[A-Za-z][\\w'\\-]*(?: [a-z\\-]+)?)", 句0):
        k = F(m['p']) / 100
        if 人比(m, k):
            continue
        加(m, k, 'as', y=m['y'].split(), 說種='as')
    for m in re.finditer(_P + ' (?P<d>' + _比字 + ")(?P<u>(?: (?!than\\b)[a-z\\-]+){0,2})(?: than (?:the |his |her |their |a |an |what |that of |those of )?(?P<y>[A-Za-z][\\w'\\-]*(?: [a-z\\-]+)?))?(?=[ ,.;!?]|$)", 句0):
        up = m['d'].lower() in _上
        p = F(m['p']) / 100
        k = 1 + p if up else 1 - p
        if k <= 0:
            continue
        if m['y'] and 人比(m, k):
            continue
        if m['y'] and m['y'].split()[0].lower() in ('he', 'she', 'they', 'it', 'i', 'we', 'you', 'on', 'in', 'at', 'last', 'yesterday', 'before'):
            continue
        加(m, k, 'as' if m['y'] else 'that', y=(m['y'] or '').split(), u=(m['u'] or '').split(), 說種='比', 上=up)
    樣 = [('\\b(?P<v>' + _增 + ")(?: (?!by\\b)[a-z']+){0,3} by " + _P, True), ('\\b(?P<v>' + _減 + ")(?: (?!by\\b)[a-z']+){0,3} by " + _P, False), ('\\b(?:a|an|the|its|his|her|their)\\s+' + _P + '(?: price| pay| salary| rent)? (?P<v>' + _名增 + ')\\b', True), ('\\b(?:a|an|the|its|his|her|their)\\s+' + _P + '(?: price)? (?P<v>' + _名減 + ')\\b', False), (_P + ' (?P<v>off)\\b', False), ('\\b(?P<v>discount|reduction|markup|increase|decrease) of ' + _P, None)]
    for 樣式, up in 樣:
        for m in re.finditer(樣式, 句0, re.I):
            u2 = up
            if u2 is None:
                u2 = m['v'].lower() in ('markup', 'increase')
            p = F(m['p']) / 100
            k = 1 + p if u2 else 1 - p
            if k <= 0:
                continue
            後 = 後數(m.end())
            前句 = 句0[:m.start()]
            有前數 = re.search('\\$?\\d', 前句) is not None
            if 後 and 後[0] == '前':
                加(m, k, '百', 錨位=後[1], 說種='變', 上=u2, 取代=True)
            elif 後 and (not 有前數):
                加(m, k, '百', 錨位=後[1], 說種='變', 上=u2, 取代=True, 反=True)
            elif 後 and 有前數:
                continue
            else:
                加(m, k, 'that', 說種='變', 上=u2, 取代=True)
    return out

def 說(b, nk):
    T = _T()
    c = b.格[nk]
    ak = c['倍'][1]
    a = b.格[ak]
    種 = c.get('百種', '')
    p = c.get('百')
    ps = f'{T._數字串(p)}%'
    U = nk[1]
    if 種 == 'of':
        return f"{ps} of {T._量說(a['值'], ak[1])} is {T._數字串(p)}/100 × {T._數字串(a['值'])} = {T._量說(c['值'], U)}."
    if 種 == 'as':
        return f"{ps} of the earlier {T._量說(a['值'], ak[1])} is {T._數字串(p / 100)} × {T._數字串(a['值'])} = {T._量說(c['值'], U)}."
    k = c['倍'][0]
    if c.get('百反'):
        orig = c['值']
        return f"After a {ps} {('increase' if c.get('百上') else 'decrease')} the value is {T._量說(a['值'], ak[1])}, which is {T._數字串(1 / k)} of the value before, so before it was {T._數字串(a['值'])} ÷ {T._數字串(1 / k)} = {T._量說(orig, U)}."
    詞 = 'more' if c.get('百上') else 'less'
    return f"{ps} {詞} than {T._量說(a['值'], ak[1])} is {T._數字串(a['值'])} × (1 {('+' if c.get('百上') else '−')} {T._數字串(p / 100)}) = {T._數字串(a['值'])} × {T._數字串(k)} = {T._量說(c['值'], U)}."

def 子集(b, 有):
    (k1, c1), (k2, c2) = 有
    for (ka, ca), (kb, cb) in (((k1, c1), (k2, c2)), ((k2, c2), (k1, c1))):
        if cb.get('百種') == 'of' and cb.get('倍') and (cb['倍'][1] == ka):
            T = _T()
            句 = b.句文.get(cb['句'], '').lower()
            if re.search('\\b(?:the rest|remaining|remainder|the others?|while)\\b', 句):
                return 有
            後 = re.split(',|;|\\.|\\bwhile\\b|\\band\\b', 句[ca.get('位') or 0:])[0]
            詞 = [w for w in re.findall('[a-z]{3,}', b.問文.lower()) if w not in T._停 and w not in T._助 and (w not in ('many', 'much', 'how')) and (T._單(w) != ka[1])]
            if 詞 and any((re.search('\\b' + re.escape(w[:max(3, len(w) - 2)]), 後) for w in 詞)):
                return [(kb, cb)]
            return 有
    return 有

def 問百分(low):
    return bool(re.search('\\bwhat (?:is the |was the )?(?:percent(?:age)?)\\b|\\bby what percent(?:age)?\\b|\\bhow many percent\\b|\\bwhat percent(?:age)?\\b|\\b(?:percent(?:age)?) (?:of|did|does|is|was|increase|decrease|change)\\b.*\\?$', low))

def _候_百分比(b, 目):
    T = _T()
    主, 單 = 目
    if 單 != 'percent' or not 開():
        return
    q = b.問文.lower()
    題格 = [(k, c) for k, c in b.格.items() if c['來源'] == '題' and k[1] != '分' and ('/' not in k[1])]
    單們 = {k[1] for k, _ in 題格}
    if len(題格) != 2 or len(單們) != 1:
        return
    (k1, c1), (k2, c2) = sorted(題格, key=lambda kc: (kc[1]['句'], kc[1].get('位', 0)))
    if re.search('\\bdifference\\b', q):
        return
    增 = re.search('\\b(?:increase|grow|grew|growth|rise|rose|profit|markup|raise|more|gain)\\b', q)
    減 = re.search('\\b(?:decrease|drop|dropp?ed|fell|fall|discount|loss|lose|loses|lost|losing|reduc\\w*|less|cheaper|off|cut|save[ds]?)\\b', q)
    if 增 or 減 or re.search('\\bchange\\b', q):
        if 增 and 減:
            return
        舊k, 新k = (k1, k2)
        原 = [k for k in (k1, k2) if 問原樣.search(b.句文.get(b.格[k]['句'], '')) or re.search('\\bused to\\b', b.格[k].get('片', ''))]
        if len(原) == 1:
            舊k = 原[0]
            新k = k2 if 舊k == k1 else k1
        if 減 and b.格[舊k]['值'] < b.格[新k]['值'] or (增 and b.格[舊k]['值'] > b.格[新k]['值']):
            舊k, 新k = (新k, 舊k)
        舊, 新 = (b.格[舊k]['值'], b.格[新k]['值'])
        if 舊 == 0:
            return
        yield {'需格': [舊k, 新k], '需': [], '百': ('變', 舊k, 新k), '單': 'percent', '算': lambda 值們, 舊=舊, 新=新: abs(新 - 舊) / 舊 * 100}
        return
    全, 部 = (k1, k2) if c1['值'] >= c2['值'] else (k2, k1)
    if b.格[全]['值'] == 0 or b.格[全]['值'] == b.格[部]['值']:
        return
    yield {'需格': [全, 部], '需': [], '百': ('占', 全, 部), '單': 'percent', '算': lambda 值們, 全=全, 部=部: b.格[部]['值'] / b.格[全]['值'] * 100}

def 說百分比(b, 候, 值):
    T = _T()
    種, x, y = 候['百']
    if 種 == '變':
        舊, 新 = (b.格[x]['值'], b.格[y]['值'])
        return (f'It went from {T._量說(舊, x[1])} to {T._量說(新, y[1])}, a change of {T._數字串(abs(新 - 舊))}; {T._數字串(abs(新 - 舊))} ÷ {T._數字串(舊)} × 100 = {T._數字串(值)}%.', None, 值)
    全, 部 = (b.格[x]['值'], b.格[y]['值'])
    return (f'{T._量說(部, y[1])} out of {T._量說(全, x[1])} is {T._數字串(部)} ÷ {T._數字串(全)} × 100 = {T._數字串(值)}%.', None, 值)
