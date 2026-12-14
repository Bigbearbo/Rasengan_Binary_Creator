# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
from fractions import Fraction
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

def 開():
    return os.environ.get('A1七九', '1') != '0' and '--不要A1七九' not in sys.argv
N = '\\d+(?:\\.\\d+)?'
_分 = {'half': Fraction(1, 2), 'a half': Fraction(1, 2), 'one half': Fraction(1, 2), 'a third': Fraction(1, 3), 'one third': Fraction(1, 3), 'one-third': Fraction(1, 3), 'a quarter': Fraction(1, 4), 'one quarter': Fraction(1, 4), 'one-quarter': Fraction(1, 4), 'a fourth': Fraction(1, 4), 'one fourth': Fraction(1, 4), 'one-fourth': Fraction(1, 4), 'a fifth': Fraction(1, 5), 'one fifth': Fraction(1, 5), 'one-fifth': Fraction(1, 5), 'two thirds': Fraction(2, 3), 'two-thirds': Fraction(2, 3), 'three quarters': Fraction(3, 4), 'three-quarters': Fraction(3, 4)}
_倍 = {'twice': Fraction(2), '2 times': Fraction(2), '3 times': Fraction(3), '4 times': Fraction(4), '5 times': Fraction(5), 'thrice': Fraction(3)}
_分式 = '|'.join(sorted((re.escape(k) for k in _分), key=len, reverse=True))
_倍式 = '|'.join(sorted((re.escape(k) for k in _倍), key=len, reverse=True))
_分倍 = {**_分, **_倍}
_分倍式 = _分式 + '|' + _倍式

def _單(w):
    w = (w or '').lower().strip()
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if re.search('(?:ches|shes|sses|xes|oes)$', w):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        return w[:-1]
    return w

def _頭(片):
    ws = re.findall('[a-z]+', (片 or '').lower())
    return _單(ws[-1]) if ws else ''

def _物鍵(片):
    m = re.search('\\b([a-z]+) of ([a-z]+)\\s*$', (片 or '').lower())
    return _單(m.group(1)) + ':' + _單(m.group(2)) if m else _頭(片)

def _名鍵(片):
    ws = [w for w in re.findall('[a-z]+', (片 or '').lower()) if w not in ('a', 'an', 'the', 'of', 'her', 'his', 'their')]
    return ' '.join(ws[:-1] + [_單(ws[-1])]) if ws else ''

def _F(x):
    return Fraction(str(x))

def _正規(q):
    s = re.sub('\\s+', ' ', q.strip()).replace('’', "'").replace('“', '"').replace('”', '"')
    s = re.sub('(?i)\\b(?:a|one)[ -]hundred\\b', '100', s)
    import 英文樣板_A1三十五 as A35
    s = A35.正規(s)
    s = re.sub('(?i)\\b(?:a|1) dozen\\b', '12', s)
    s = re.sub('\\b(\\d+) dozen\\b', lambda m: str(int(m.group(1)) * 12), s)
    s = re.sub('\\$\\.(\\d)', '$0.\\1', s)
    s = re.sub('(?i)\\b(\\d+)[- ]dollar bills?\\b', lambda m: f'${m.group(1)} bill', s)
    s = re.sub('\\b1 \\$(' + N + ') bill\\b', 'a $\\1 bill', s)
    return s

def _句(s):
    s = re.sub('\\b(Mr|Mrs|Ms|Dr|St)\\. ', '\\1 ', s.strip())
    return [x for x in _句成.切句(s, '舊前瞻錢數引號') if x]

def _數們(s):
    return re.findall('(?<![\\w.])\\$?(' + N + ')(?![\\w.]*\\d)', s)
_找零問 = re.compile('(?i)^how much (?:money )?(?:in )?change\\b|\\bhow much (?:money )?(?:should|will|would|does|did) [a-z ]+ (?:get|receive) (?:back )?in change\\b')
_剩問 = re.compile('(?i)^how (many|much)(?: ([a-z][a-z -]*?))? (?:(?:does|do|did|will|would|is|are|was|were) .*?)?\\b(?:left(?: over)?|remain(?:s|ing)?|left with)\\b')
_差問 = re.compile('(?i)^how (many|much) more(?: ([a-z][a-z -]*?))? (?:does|do|did|will|would|should|must) .*?\\b(?:need|have to|must)\\b|^how (many|much)(?: ([a-z][a-z -]*?))? (?:does|do|will|would) [a-z ]*?\\bstill need\\b')
_問擋 = re.compile('(?i)\\b(?:than|each|per|average|can|could|percent|%|times|if they|together|altogether|in all)\\b')

def _拆問(問):
    條 = []
    m = re.match('(?i)^if ([^,?]+), (how .*)$', 問)
    if m:
        條.append(m.group(1))
        問 = m.group(2)
    m = re.match('(?i)^(how .*?) if ([^,?]+)\\?$', 問)
    if m:
        問 = m.group(1) + '?'
        條.append(m.group(2))
    return (問[0].upper() + 問[1:], 條)
_錢整 = [re.compile('(?i)\\bpays?(?: for [^,]*?)? with (?:a|1|(\\d+)) \\$(' + N + ') bills?\\b'), re.compile('(?i)\\bpaid(?: for [^,]*?)? with (?:a|1|(\\d+)) \\$(' + N + ') bills?\\b'), re.compile('(?i)\\b(?:gives?|gave|hands?|handed)(?: the [a-z]+)? (?:a|1|(\\d+)) \\$(' + N + ') bills?(?: and \\$(' + N + ') in (?:loose )?(?:coins|change))?'), re.compile('(?i)\\b(?:has|had|have|takes|took|brings?|brought)(?: only)? (?:a|1|(\\d+)) \\$(' + N + ') bills?\\b'), re.compile('(?i)\\b(?:has|had|have|takes|took|brings?|brought)(?: only)? \\$(' + N + ')(?! [a-z]+ bills?)(?: with (?:her|him|them))?\\b'), re.compile('(?i)\\b(?:amounted to|was worth) \\$(' + N + ')\\b')]
_目整 = [re.compile('(?i)\\bneeds? (?:to (?:have|raise|collect|sell|get|make|recruit|find) )?(?:a total of )?(\\$?' + N + ')(?: ([a-z][a-z-]*(?: of [a-z]+)?))?'), re.compile('(?i)\\b(?:must|has to|have to|should) (?:raise|collect|sell|have|get|make) (?:a total of )?(\\$?' + N + ')(?: ([a-z][a-z-]*(?: of [a-z]+)?))?'), re.compile('(?i)\\bfree (?:shipping|delivery) (?:when you (?:spend|spent)|for (?:a )?minimum purchase of|on orders? (?:of|over)) (\\$' + N + ')()'), re.compile('(?i)\\bminimum purchase of (\\$' + N + ')()')]
_起動 = '(?:has|had|have|bakes|baked|made|makes|bought|buys|collected|picked|caught|harvested|got|received|ordered|baked)'

def _主詞(t):
    m = re.match('^(?:(?:Then|After that|Later|Also|So|And),? )?((?:[Hh]er|[Hh]is|[Tt]heir) (?:(?:friend|sister|brother|cousin|neighbor) [A-Z][a-z]+|[a-z]+)|[A-Z][a-z]+(?: [A-Z][a-z]+)?|[Hh]e|[Ss]he|They|[Tt]he [a-z]+)\\b', t.strip())
    return m.group(1) if m else ''
_減動 = '(?:ate|eats?|sold|sells?|buys?|bought|gave|gives?|spent|spends?|used|uses?|took|takes?|lost|loses?|paid|pays?|ordered|orders?|drank|drinks?|donated|donates?|snagged|shared|shares?|removed|removes?|threw|throws?|broke|breaks?|picks?|picked)'
_貢動 = '(?:volunteered|raised|collected|collects?|saved|saves?|has|have|had|ordered|orders?|spent|spends?|bought|buys?|sold|sells?|got|gets?|received|receives?|found|finds?|earned|earns?|made|makes?|read|wrote|donated|gave|gives?)'
_增 = '(?i)\\b(?:buys?|bought|bakes?|baked|makes?|made|gets?|got|receives?|received|finds?|found|earns?|earned|wins?|won|picks?|picked|collects?|collected)\\b'
_取動 = '(?:buys?|bought|ate|eats?|took|takes?|snagged|drank|drinks?|borrowed|borrows?)'
_非名 = {'both', 'each', 'every', 'all', 'the', 'a', 'an', 'there', 'if', 'at', 'in', 'on', 'during', 'after', 'before', 'when', 'then', 'they', 'he', 'she', 'his', 'her', 'their', 'it', 'we', 'you', 'i', 'mr', 'mrs', 'ms', 'dr', 'classroom', 'this', 'that', 'one', 'some', 'many'}

def _名(x):
    x = (x or '').strip().lower()
    w = x.split()
    if not w or (w[0] in _非名 and (not (w[0] in ('mr', 'mrs', 'ms', 'dr') and len(w) > 1))):
        return ''
    return x

def _同主(誰, 主, 型, 錢題, 片, 整物):
    主 = _名(主)
    if not 主:
        return True
    誰 = (誰 or '').strip().lower()
    if not 誰 or 誰 in ('he', 'she', 'they') or 誰 == 主 or (誰.split()[-1] == 主.split()[-1]) or (主.split()[-1] in 誰.split()):
        return True
    if 型 == '剩' and (not 錢題) and re.search('(?i)\\b' + _取動 + '\\b', 片):
        return True
    return False

class _拒(Exception):
    pass

def _拆子句(t):
    t = t.strip().rstrip('.!')
    t = re.sub(',? and then ', ', ', t)
    t = re.sub(',? while ', ', ', t)
    片 = re.split(',\\s*(?:and\\s+)?|\\s+and\\s+(?=(?:[Hh]er|[Hh]is|[A-Z][a-z]+|[Hh]e|[Ss]he|\\$?\\d+|an? )\\b)|\\s+and\\s+(?=' + _減動 + '|' + _貢動 + '\\b)', t)
    return [x.strip() for x in 片 if x and x.strip()]

def _關係數(片):
    return len(re.findall('(?i)\\b(?:(?:' + _分倍式 + ') as (?:many|much)|' + _分倍式 + '|as many|as much|more than|less than|fewer than)\\b', 片))

def _參照(字, 部們, 整):
    字 = (字 or '').strip().lower()
    字 = re.sub('^(?:the|her|his|their)\\s+', '', 字)
    字 = re.sub("'s?$", '', 字)
    if 字 and 字.split()[-1] not in ('she', 'he', 'they'):
        字 = ' '.join(字.split()[:-1] + [_單(字.split()[-1])]) if not any((字 == p['誰'] for p in 部們)) else 字
    if re.fullmatch('what (?:she|he|they) (?:needed|need|needs)', 字) and 整 is not None:
        return 整
    中 = [p for p in 部們 if 字 and (字 == p['誰'] or 字 == p['物頭'] or (字.split() and 字.split()[-1] == p['誰']))]
    if len(中) != 1:
        raise _拒(f'參照不唯一：{字}')
    return 中[0]['值']

def _讀片(片, 誰, 部們, 整, 價表, 錢題):
    x = 片
    m = re.search('(?i)\\b(' + N + ') (more|less|fewer) (?:[a-z]+ )?than (' + _分倍式 + ') (?:of )?(?:the [a-z]+ (?:[a-z]+ed by |of )|what )?([A-Za-z]+(?: [a-z]+)?)', x)
    if m:
        基 = _分倍[m.group(3).lower()] * _參照(m.group(4), 部們, 整)
        v = 基 + _F(m.group(1)) if m.group(2).lower() == 'more' else 基 - _F(m.group(1))
        return [(v, '', [m.group(1)])]
    m = re.search('(?i)\\b(' + _分倍式 + ') as (?:many|much)(?: [a-z]+)? as (?:on |in )?((?:the |her |his )?[A-Za-z]+)(?: did| does| had)?(?: [a-z]+)?$', x)
    if m:
        return [(_分倍[m.group(1).lower()] * _參照(m.group(2), 部們, 整), '', [])]
    m = re.search('(?i)\\b(' + N + ') (more|less|fewer)(?: [a-z]+)? than ((?:the |her |his )?[A-Za-z]+)(?: did| does)?$', x)
    if m:
        r = _參照(m.group(3), 部們, 整)
        v = r + _F(m.group(1)) if m.group(2).lower() == 'more' else r - _F(m.group(1))
        return [(v, '', [m.group(1)])]
    m = re.search('(?i)\\$(' + N + ') (less|more) (?:on|for) (?:an? |the )?([a-z ]+)$', x)
    if m:
        if not 部們:
            raise _拒('less on 沒前項')
        r = 部們[-1]['值']
        v = r - _F(m.group(1)) if m.group(2).lower() == 'less' else r + _F(m.group(1))
        return [(v, _頭(m.group(3)), [m.group(1)])]
    m = re.search('(?i)\\b(' + _分式 + ') of what (?:she|he|they|[A-Z][a-z]+) (?:needed|needs?)\\b', x)
    if m and (not re.search('\\d', x)) and (整 is not None):
        return [(_分[m.group(1).lower()] * 整, '', [])]
    m = re.search('(?i)\\b(' + _分式 + ') of (?:the (?:price|cost) of )?(?:the |her |his |their )?([a-z]+(?: [a-z]+)?)(?: (?:for|on) (?:an? )?([a-z ]+))?$', x)
    if m and (not re.search('\\d', x)):
        f = _分[m.group(1).lower()]
        return [(f * _參照(m.group(2), 部們, 整), _頭(m.group(3) or ''), [])]
    m = re.search('(?i)\\$(' + N + ') from each of (\\d+) ([a-z]+)', x)
    if m:
        return [(_F(m.group(1)) * int(m.group(2)), '', [m.group(1), m.group(2)])]
    m = re.search("(?i)\\b(\\d+) ([a-z]+) from each of (?:the [a-z']+(?: [a-z']+)? )?(\\d+) ([a-z ]+)", x)
    if m:
        return [(_F(m.group(1)) * int(m.group(3)), _頭(m.group(2)), [m.group(1), m.group(3)])]
    m = re.search('(?i)\\b(\\d+) ([a-z][a-z -]*?) (?:(?:that|which) (?:each )?costs?|(?:at|for)) \\$(' + N + ')(?: each| apiece| a [a-z]+| per [a-z]+| each [a-z]+)?$', x)
    if m:
        return [(_F(m.group(1)) * _F(m.group(3)), _頭(m.group(2)), [m.group(1), m.group(3)])]
    m = re.search('(?i)\\b([a-z]+) and ([a-z]+) (?:that|which) each costs? \\$(' + N + ')(?: each| a [a-z]+| per [a-z]+)?$', x)
    if m:
        return [(2 * _F(m.group(3)), '', [m.group(3)])]
    m = re.search('(?i)\\b(?:an? |1 |the )?([a-z][a-z -]*?) (?:that|which) costs? \\$(' + N + ')$', x)
    if m and (not re.search('(?i)\\b\\d+ ' + re.escape(m.group(1)), x)):
        return [(_F(m.group(2)), _頭(m.group(1)), [m.group(2)])]
    m = re.search('(?i)\\b(?:an? )?\\$(' + N + ') tip\\b', x)
    if m:
        return [(_F(m.group(1)), 'tip', [m.group(1)])]
    m = re.search('(?i)\\$(' + N + ')(?: (?:on|for) (?:an? |the |his |her )?([a-z][a-z -]*))?$', x)
    if m:
        return [(_F(m.group(1)), _頭(m.group(2) or ''), [m.group(1)])]
    if 價表:
        hits = re.findall('(?i)\\b(\\d+) ([a-z][a-z -]*?)(?=$| for\\b| to\\b)', x)
        if hits:
            out = []
            for n, 名 in hits:
                h = _名鍵(名)
                中 = [k for k in 價表 if k == h] or [k for k in 價表 if k.endswith(' ' + h) or h.endswith(' ' + k)]
                if len(中) != 1:
                    return None
                h = 中[0]
                價表[h][1] = True
                out.append((int(n) * 價表[h][0], h, [n]))
            return out
    m = re.search('(?i)\\b(\\d+) (?:of (?:the |them|her |his )?)?([a-z][a-z-]*(?: of [a-z]+)?)?', x)
    if m and len(_數們(x)) == 1 and (not 錢題):
        return [(_F(m.group(1)), _物鍵(m.group(2) or ''), [m.group(1)])]
    return None
_價句 = re.compile('^(?:[Aa]n? |[Tt]he )?((?:(?!that |which |and )[a-z][a-z-]* ?){1,5}?) (?:is|are|costs?|sells? for|at) \\$(' + N + ')(?: each| apiece| per [a-z]+| a [a-z]+)?$')

def 算(q):
    s = _正規(q)
    句 = _句(s)
    if len(句) < 2 or not 句[-1].endswith('?'):
        return None
    問, 條 = _拆問(句[-1])
    if _問擋.search(問):
        return None
    if _找零問.search(問):
        型, 錢題, 問物 = ('找零', True, '')
    else:
        m = _差問.search(問) or None
        型 = '還差' if m else None
        if not m:
            m = _剩問.search(問)
            型 = '剩' if m else None
        if not m:
            return None
        g = [x for x in m.groups()]
        多 = g[0] or g[2] if len(g) > 2 else g[0]
        問物 = (g[1] or g[3] if len(g) > 2 else g[1]) or ''
        問物 = 問物.strip()
        錢題 = 多.lower() == 'much' and (問物 in ('', 'money') or 問物.startswith('money'))
        if 多.lower() == 'much' and (not 錢題):
            return None
        if not 錢題 and (not 問物):
            return None
        if 錢題 and '$' not in s:
            return None
    陳 = 句[:-1] + [c[0].upper() + c[1:] + '.' for c in 條]
    整 = 整物 = 整句 = None
    整用 = []
    主 = ''
    for i, t in enumerate(陳):
        cand = []
        if 型 == '找零' or (型 == '剩' and 錢題):
            for p in _錢整:
                for m in p.finditer(t):
                    g = m.groups()
                    if len(g) == 1:
                        cand.append((_F(g[0]), '$', [g[0]]))
                    elif len(g) == 2:
                        k = int(g[0]) if g[0] else 1
                        cand.append((k * _F(g[1]), '$', [x for x in g if x]))
                    else:
                        k = int(g[0]) if g[0] else 1
                        v = k * _F(g[1]) + (_F(g[2]) if g[2] else 0)
                        cand.append((v, '$', [x for x in g if x]))
            if not cand and 型 == '剩' and (i == 0):
                m = re.match('^(.+?) ' + _起動 + ' \\$(' + N + ')\\b', t)
                if m and len(_數們(t)) == 1:
                    cand.append((_F(m.group(2)), '$', [m.group(2)]))
        elif 型 == '還差':
            for p in _目整:
                for m in p.finditer(t):
                    v, 物 = (m.group(1), m.group(2) or '')
                    if 錢題 != v.startswith('$'):
                        continue
                    cand.append((_F(v.lstrip('$')), _物鍵(物) if not 錢題 else '$', [v.lstrip('$')]))
        else:
            m = re.match('^(.+?) ' + _起動 + ' (\\d+) ([a-z][a-z -]*?)(?=$|[.,]| for\\b| to\\b| in\\b| on\\b| from\\b| at\\b| with\\b)', t) if i == 0 else None
            if m and (not re.search('(?i)\\b(?:each|per|every)\\b', t)):
                cand.append((_F(m.group(2)), _頭(m.group(3)), [m.group(2)]))
                主 = m.group(1)
            m = re.match('(?i)^there (?:are|were|is|was) (\\d+) ([a-z][a-z -]*?)(?=$|[.,]| on\\b| in\\b| at\\b)', t) if i == 0 else None
            if m:
                cand.append((_F(m.group(1)), _頭(m.group(2)), [m.group(1)]))
            m = re.match('(?i)^(?:during [^,]+, )?(\\d+) ([a-z][a-z -]*?) (?:were|was) (?:served|delivered|baked|made|bought)\\b', t) if i == 0 else None
            if m:
                cand.append((_F(m.group(1)), _頭(m.group(2)), [m.group(1)]))
            m = re.search('(?i)\\b(?:s?he|they|[A-Z][a-z]+) (?:made|baked|bought|had) (\\d+) ([a-z]+) in total\\b', t)
            if m:
                cand.append((_F(m.group(1)), _頭(m.group(2)), [m.group(1)]))
        if cand:
            if 整 is not None or len(cand) != 1:
                return None
            整, 整物, 整用 = cand[0]
            整句 = i
            if not 主:
                主 = _主詞(t)
    if 整 is None:
        return None
    if not _名(主) and (not re.match('(?i)^(?:both|each|every|all|there|they)\\b', 主 or '')):
        for t in 陳:
            x = _名(_主詞(t))
            if x:
                主 = x
                break
    if not 錢題:
        首 = _單(re.findall('[a-z]+', 問物.lower())[0]) if re.findall('[a-z]+', 問物.lower()) else ''
        if not 整物 or 整物 not in (_物鍵(問物), 首):
            return None
    價表 = {}
    陳二 = []
    for i, t in enumerate(陳):
        if i == 整句:
            rest = t
            for v in 整用:
                rest = rest.replace(v, '', 1)
            if _數們(rest) or re.search('(?i)\\b(?:' + _分倍式 + '|as many|as much|more than|less than|fewer than)\\b', rest):
                片們 = [p for p in _拆子句(t) if not any((re.search('(?<![\\d.])' + re.escape(v) + '(?![\\d.])', p) for v in 整用))]
                陳二.append((i, ', '.join(片們) + '.', True))
            continue
        body = re.sub('(?i)^(?:at|in) the [a-z ]+, ', '', t.rstrip('.'))
        body = re.sub('(?i)^an? [a-z ]+ (?:sells|offers|charges) ', '', body)
        片 = _拆子句(body)
        if 片 and all((_價句.match(p) for p in 片)):
            for p in 片:
                m = _價句.match(p)
                價表[_名鍵(m.group(1))] = [_F(m.group(2)), False]
            continue
        陳二.append((i, t, False))
    部們 = []
    try:
        for i, t, 半 in 陳二:
            if not _數們(t) and (not re.search('(?i)\\b(?:' + _分倍式 + '|as many|as much|more than|less than|fewer than|times)\\b', t)):
                continue
            誰0 = _主詞(t).lower()
            動式 = _減動 if 型 != '還差' else _貢動
            if not re.search('(?i)\\b' + 動式 + '\\b', t):
                return None
            if 型 == '剩' and (not 錢題):
                if re.search(_增, t) and (誰0 in ('he', 'she', 'they') or 誰0 == 主.lower()):
                    return None
            if re.search('(?i)\\b(?:each day|per day|a day|every day|a week|per week|each week|every|percent|%)\\b', t):
                return None
            if 型 == '剩' and os.environ.get('逐份受領舊帳守門', '1') != '0':
                from 英文讀解 import 逐份受領尾
                if 逐份受領尾(t):
                    return None
            for 片 in _拆子句(t):
                if re.search('(?i)\\b(?:the same (?:amount|number)|the rest|the remaining|all of (?:them|it|his|her))\\b', 片):
                    return None
                if not _數們(片) and (not re.search('(?i)\\b(?:' + _分倍式 + ')\\b', 片)):
                    if re.search('(?i)\\b' + 動式 + '\\b', 片) and (not re.search('(?i)\\b' + 動式 + '$', 片.strip())):
                        return None
                    continue
                誰 = (_主詞(片) or 誰0).lower()
                誰 = re.sub('^(?:her|his|their) (?:friend |sister |brother )?', '', 誰)
                if 誰 in ('he', 'she', 'they', 'her', 'his'):
                    誰 = 誰0
                if not _同主(誰, 主, 型, 錢題, 片, 整物):
                    return None
                if _關係數(片) > 1 and (not re.search('(?i)\\b' + N + ' (?:more|less|fewer) (?:[a-z]+ )?than (?:' + _分倍式 + ')\\b', 片)):
                    return None
                r = _讀片(片, 誰, 部們, 整, 價表, 錢題)
                if r is None:
                    return None
                for v, 物, 用 in r:
                    部們.append({'值': v, '物頭': 物, '誰': 誰, '用': 用, '片': 片})
    except _拒:
        return None
    if not 部們:
        return None
    全數 = sorted((_F(x) for t in 陳 for x in _數們(t)))
    用數 = sorted([_F(x) for x in 整用] + [_F(x) for p in 部們 for x in p['用']] + [v[0] for v in 價表.values()])
    if 全數 != 用數:
        return None
    if any((not v[1] for v in 價表.values())):
        return None
    if not 錢題:
        角色 = 型 == '還差' and 整物 in ('volunteer', 'helper', 'participant', 'member', 'people', 'person', 'worker')
        for p in 部們:
            if 角色 and re.search('(?i)\\b(?:volunteered|joined|signed up|helped)\\b', p['片']):
                continue
            if p['物頭'] and p['物頭'] != 整物:
                return None
    v = 整 - sum((p['值'] for p in 部們))
    if v <= 0 or (not 錢題 and v.denominator != 1) or (錢題 and (v * 100).denominator != 1):
        return None
    說 = f"{型}：整體 {整}{('' if 錢題 else ' ' + 整物)} − (" + '＋'.join((str(p['值']) for p in 部們)) + f')＝{v}'
    return (v, 說)

def _收(v, 說):
    值 = int(v) if v.denominator == 1 else float(v)
    return {'status': 'ok', '路由': '英文讀解', 'value': 值, '推測': False, '過程': [f'（A1七九 扣除補集：{說}）', f'答：{值}']}

def 解(q, 讀=None):
    try:
        x = 算(q)
    except Exception:
        return None
    return _收(*x) if x else None
if __name__ == '__main__':
    for q in sys.argv[1:]:
        if not q.startswith('--'):
            print(_正規(q))
            print(算(q))
