# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
from contextvars import ContextVar
from fractions import Fraction
import 數詞 as _數詞表
import 題文正規
HERE = os.path.dirname(os.path.abspath(__file__))
_我 = 'A1線第四十七任'

def 全關():
    return '--不要A1四十七樣板' in sys.argv or os.environ.get('A1四十七') == '0'

def _A46():
    import 英文樣板_A1四十六 as A46
    return A46
_因 = []

def _拒(因):
    if os.environ.get('A47調試'):
        _因.append(因)
    return None

def _ok(v, 過程):
    return {'status': 'ok', '路由': '英文讀解', 'value': Fraction(v), '推測': False, '拒因': '', '過程': list(過程) + [f'答：{v}']}
_個 = {**_數詞表.一到(19, 含零=True)}
_十 = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}
_分 = {'half': '1/2', 'a half': '1/2', 'one-half': '1/2', 'one half': '1/2', 'a third': '1/3', 'one-third': '1/3', 'one third': '1/3', 'a quarter': '1/4', 'one-quarter': '1/4', 'one quarter': '1/4', 'a fourth': '1/4', 'one-fourth': '1/4', 'one fourth': '1/4', 'a fifth': '1/5', 'one-fifth': '1/5', 'two-thirds': '2/3', 'two thirds': '2/3', 'three-quarters': '3/4', 'three-fourths': '3/4', 'three quarters': '3/4', 'one-sixth': '1/6', 'a sixth': '1/6', 'an eighth': '1/8', 'one-eighth': '1/8', 'a tenth': '1/10', 'one-tenth': '1/10'}

def _詞轉數(t):
    十RX = '|'.join(_十)
    個RX = '|'.join((k for k in _個 if k != 'one'))
    t = re.sub(f'(?i)\\b(?:({個RX}|one|a) )?hundred(?: (?:and )?(?:({十RX})(?:[- ]({個RX}|one))?|({個RX}|one)))?\\b', lambda m: str(_個.get((m.group(1) or 'one').lower().replace('a', 'one') if (m.group(1) or 'a').lower() == 'a' else m.group(1).lower(), 1) * 100 + (_十[m.group(2).lower()] if m.group(2) else 0) + (_個[m.group(3).lower()] if m.group(3) else 0) + (_個[m.group(4).lower()] if m.group(4) else 0)), t)
    t = re.sub(f'(?i)\\b({十RX})[- ]({個RX}|one)\\b', lambda m: str(_十[m.group(1).lower()] + _個[m.group(2).lower()]), t)
    t = re.sub(f'(?i)\\b({十RX})\\b', lambda m: str(_十[m.group(1).lower()]), t)
    t = re.sub(f'(?i)\\b({個RX})\\b(?!-)', lambda m: str(_個[m.group(1).lower()]), t)
    return t

def 正(q):
    t = q.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    t = re.sub('\\s+', ' ', t).strip()
    t = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', t)
    t = re.sub('\\$\\s?(\\d)', '\\1', t)
    t = re.sub('(?i)\\bone and (?:a )?half\\b', '1.5', t)
    t = _詞轉數(t)
    t = re.sub('(?i)\\b(\\d+) dozen\\b', lambda m: str(int(m.group(1)) * 12), t)
    for k in sorted(_分, key=len, reverse=True):
        t = re.sub(f'(?i)\\b{re.escape(k)}\\b', _分[k], t)
    if 殘句量詞('twice'):
        t = re.sub('(?i)\\b(\\d+)[- ](halves|thirds|quarters|fourths|fifths|sixths|sevenths|eighths|ninths|tenths)\\b', lambda m: f'{m.group(1)}/{_分母49[m.group(2).lower()]}', t)
    t = re.sub('(?i)\\btwice\\b', '2 times', t)
    t = re.sub('(?i)\\bthrice\\b', '3 times', t)
    t = re.sub('(?i)\\b(?:double|doubled)\\b(?= (?:the|that|what|as|his|her|their))', '2 times', t)
    t = re.sub('(?i)\\btriple\\b(?= (?:the|that|what|as|his|her|their))', '3 times', t)
    t = re.sub('(?i)\\bquadruple\\b(?= (?:the|that|what|as|his|her|their))', '4 times', t)
    t = re.sub('(?<![\\w/])(\\d+/\\d+) (?=as |the |of |that |what |his |her |their )', '\\1 times ', t)
    t = re.sub('(\\d+/\\d+) times of ', '\\1 times ', t)
    t = re.sub('(?<![\\w.])(\\d+(?:\\.\\d+)?)% (?=as |of |the )', lambda m: f'{Fraction(m.group(1)) / 100} times ', t)
    return t

def _數們(s):
    return re.findall('(?<![\\w./])\\d+(?:\\.\\d+)?(?:/\\d+)?(?![\\w/])', s)

def _去名數(s):
    return re.sub('\\b((?:District|Jar|Box|Room|Team|Group|Bus|Building|Floor|Level|Grade|Section|Class|Field|Tank|Store|Farm)s?) \\d+(?: ?(?:-|to|and) ?\\d+)?\\b', '\\1 X', s)

def _F(w):
    return Fraction(w)

def _拆題(q):
    p = _A46()._拆(q)
    if p:
        return p
    s = [x for x in 題文正規.切句(q.strip(), '舊前瞻錢數') if x]
    if len(s) < 2:
        return None
    m = re.fullmatch('(?i)if (.+?), ((?:calculate|find|determine|compute|what|how)\\b.+)', s[-1].strip())
    if m:
        return ([x.strip() for x in s[:-1]] + [m.group(1)], m.group(2).strip())
    return None

def _單(w):
    try:
        return _A46()._單(w)
    except Exception:
        return w.lower().rstrip('s')
_比詞 = 'more|less|fewer|older|younger|taller|shorter|longer|heavier|lighter|higher|lower|deeper|bigger|smaller|farther|further'
_負詞 = {'less', 'fewer', 'younger', 'shorter', 'lighter', 'lower', 'smaller'}
_量形 = '(?:many|much|old|long|tall|far|big|large|heavy|high|deep|fast|often|wide)'
_代 = {'he', 'she', 'they', 'it', 'him', 'her', 'them', 'his', 'their', 'its', 'hers', 'theirs'}
_單位 = {'year', 'inch', 'foot', 'feet', 'pound', 'kilogram', 'kg', 'ounce', 'gram', 'cm', 'centimeter', 'meter', 'mile', 'minute', 'hour', 'second', 'day', 'dollar', 'cent', 'point', 'vote', 'time', 'lb', 'unit', 'gallon', 'cup', 'liter'}
_期 = '(?:yesterday|today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday|january|february|march|april|may|june|july|august|september|october|november|december)'
_停名 = {'if', 'the', 'how', 'what', 'on', 'in', 'there', 'he', 'she', 'they', 'it', 'her', 'his', 'their', 'its', 'a', 'an', 'after', 'before', 'when', 'by', 'then', 'and', 'but', 'also', 'each', 'every', 'calculate', 'find', 'determine', 'considering', 'since', 'while', 'of', 'at', 'during', 'today', 'finally', 'next', 'this', 'that', 'together', 'altogether', 'both', 'another', 'all', 'currently', 'now', 'so', 'for', 'to', 'with', 'mr', 'mrs', 'ms', 'dr', 'starting', 'assuming', 'given'}
_動 = '(?:has|have|had|is|are|was|were|will be|would be|will have|got|gets|caught|catches|sold|sells|made|makes|scored|scores|weighs|weighed|won|wins|owns|collected|collects|earned|earns|ate|eats|picked|picks|bought|buys|received|receives|uses|used|found|finds|counted|counts|reads|drew|draws|ran|runs|swam|swims|walked|walks|fell down|fell|spent|spends|saw|sees|takes|took|brought|brings|baked|bakes|planted|plants|wrote|writes|played|plays|kept|keeps|drank|drinks|contains|contained|holds|held|stalls|stalled|lasted|lasts|travels|traveled|travelled|drove|drives|carried|carries|grew|grows|climbed|climbs|jumped|jumps|threw|throws|cooked|cooks|weigh|measures|measured|lifted|lifts|invited|invites|needs|served|serves|did|does|worked|works|raised|raises|recorded|records|cut|cuts|lost|loses|visited|visits)'

def _頭(np_):
    w = re.sub('(?i)^(?:the|a|an|his|her|their|its|my|our|all|only|of|those|these)\\s+', '', np_.strip().strip(',.'))
    w = re.sub('(?i)^(?:the|a|an|his|her|their|its)\\s+', '', w)
    w = re.sub('(?i)^(?:pairs?|pieces?|cans?|boxes|box|bags?|cups?|crates?) of ', '', w)
    ws = [x for x in w.lower().split() if x]
    if not ws or len(ws) > 3:
        return None
    ws[-1] = _單(ws[-1])
    if ws[-1] in _單位 and len(ws) == 1:
        return None
    return ' '.join(ws)
_名RX = '(?-i:[A-Z][a-z]+(?: (?:[A-Z][a-z]+|[A-Z]|\\d+))*)'

class _網:

    def __init__(s, q):
        s.事 = []
        s.用 = 0
        s.上主 = None
        s.上原 = None
        s.上物 = None
        s.主角 = None
        s.總 = []
        s.名鍵 = set()
        s.上錨 = None
        s.上參 = None
        s.計數 = None
        s.原文 = q
        s.類主 = set()

def _主(t, 網):
    t = t.strip().strip(',')
    t = re.sub('(?i)^(?:if|considering|given that|assuming|by the time|when|after|so|but|and|also|then|finally|meanwhile|currently,|now,|today,)\\s+', '', t)
    mp = re.match('(?i)(?:on|in|during|by) (?:the )?(' + _期 + '|(?:first|second|third|fourth|fifth|last|next|following) (?:week|day|month|year|game|round))\\b,? ?(?:he|she|they|it|[A-Z][a-z]+)?$', t)
    if mp:
        return ('期:' + mp.group(1).lower(), None)
    t = re.sub('(?i)^(?:on|in|during|by) (?:the )?((?:first|second|third|fourth|fifth|last|next|following) (?:week|day|month|year|game|round)|' + _期 + ')(?: [a-z]+)*?,\\s*', lambda m: '@' + m.group(1).lower() + '@ ', t)
    期 = re.match('@([^@]+)@\\s*(.*)', t)
    if 期:
        return ('期:' + 期.group(1), None)
    t = re.sub('(?i)^(?:in|at|on|during|for|from|over) [^,]+,\\s*', '', t)
    t = re.sub(f'^({_名RX}), (?:their|his|her|its|a|an|the) [a-z]+(?: [a-z]+)?$', '\\1', t)
    tl = t.lower()
    if tl in _代 or tl in ('who', 'which'):
        return ('代', None)
    m = re.fullmatch('(?i)there', t)
    if m:
        return (None, None)
    m = re.fullmatch(f"(?:the )?({_名RX})'s? ([a-z]+(?: [a-z]+)?)", t)
    if m and m.group(1).lower() not in _停名:
        n = m.group(2).lower()
        if n.split()[-1] in ('age', 'height', 'weight', 'score', 'share', 'collection', 'pool', 'salary', 'allowance', 'amount', 'total'):
            return (m.group(1).lower(), None)
        return (m.group(1).lower() + "'s " + _單(n.split()[-1]), None)
    m = re.fullmatch('(?i)(?:his|her|their|its) ([a-z]+(?: [a-z]+)?)(?:,? ([A-Z][a-z]+))?', t)
    if m:
        if m.group(2):
            網.名鍵.add(m.group(2).lower())
            return (m.group(2).lower(), None)
        if 網.主角:
            return (網.主角 + "'s " + _單(m.group(1).split()[-1]), None)
        return ('壞', None)
    if tl in 網.名鍵:
        return (tl, None)
    m = re.fullmatch('(?:the )?([A-Z][a-z]+ (?:city|town|island|school|county|lake|river|park|street|woods|forest|farm|zoo|team|district|village|state))', t)
    if m:
        網.名鍵.add(m.group(1).lower())
        return (m.group(1).lower(), None)
    m = re.fullmatch(f'({_名RX}) the [a-z]+', t)
    if m and m.group(1).split()[0].lower() not in _停名:
        網.名鍵.add(m.group(1).lower())
        return (m.group(1).lower(), None)
    m = re.fullmatch(f'(?:(?:Governor|President|Coach|Mr\\.?|Mrs\\.?|Ms\\.?|Dr\\.?|Uncle|Aunt|Grandma|Grandpa) )?(?:[Tt]he |a |an )?({_名RX})', t)
    if m and m.group(1).split()[0].lower() not in _停名:
        網.名鍵.add(m.group(1).lower())
        return (m.group(1).lower(), None)
    m = re.fullmatch('(?i)(?:the |a |an )?((?:first|second|third|fourth|last|other|middle|next|highest|lowest|shortest|tallest|biggest|smallest) [a-z]+)', t)
    if m:
        w = m.group(1).lower().split()
        return (w[0] + ' ' + (w[1] if w[1] in ('bus', 'class', 'glass', 'box') else _單(w[1])), None)
    t = re.sub('(?i)^(?:the )?(?:number|amount) of ', '', t)
    m = re.fullmatch('(?i)(?:the |a |an )?([a-z]+(?: [a-z]+){0,2})', t)
    if m and (not set(m.group(1).lower().split()) & {'this', 'that', 'means', 'there', 'it', 'which', 'who', 'what', 'one', 'some', 'each', 'every'}) and (not (_讀修() and set(m.group(1).lower().split()) & {'them', 'they', 'those', 'these'})):
        return (None, _頭(m.group(1)))
    return ('壞', None)

def _參(t, 網, 主):
    t = t.strip().strip(',')
    mp = re.search('(?i)\\b(?:on|in|during) (?:the )?(' + _期 + '|(?:first|second|third|fourth|previous) (?:week|day|month|year))\\b', t)
    if mp and re.fullmatch('(?i)(?:(?:he|she|they|it|[A-Z][a-z]+) (?:did|does|do|sold|sells|made|makes|had|has|got|gets|[a-z]+s|[a-z]+ed) )?(?:on|in|during) .+|the (?:number|amount) .+|(?:she|he|they) [a-z]+ .+', t.strip()):
        return [(1, ('期:' + mp.group(1).lower(), None))]
    t = re.sub('(?i)^(?:did|does|do|there are|there were|there is|that of|those of|the one|what)\\s+', '', t)
    t = re.sub('(?i)^(?:the )?(?:catches|times|votes|points|falls|games|number of (?:times|catches|votes|points|games)) (?:that )?', '', t)
    t = re.sub('(?i)^the (?:combined|total|sum of the|combined total) (?:number|amount|height|age|weight) of (?:[a-z]+ )?(?:both )?(?=[A-Z])', '', t)
    t = re.sub('(?i)^the (?:combined|total|sum of the) (?:number|amount|height|age|weight) of ', '', t)
    t = re.sub('(?i)^the (?:people|population|residents|number of people) (?:of|in) ', '', t)
    t = re.sub('^(?:[Tt]he )?(?:number|amount) of [a-z]+(?: [a-z]+)? (?:that )?(?=[A-Z])', '', t)
    t = re.sub('(?i)^the (?:number|amount|age|height|weight|size|length|score|value|distance|price) of (?:the )?', '', t)
    t = re.sub('(?i)\\s+(?:combined|together|put together)$', '', t)
    t = re.sub('(?i)\\s+(?:did|does|do|has|had|have|is|was|were|are|got|gets|caught|sold|sells|made|makes|scored|won|weighs|eats|uses|used|receives|received|traveled|travelled|will be|would be|caught|catches|currently|now|right now|currently does)\\b.*$', '', t)
    t = re.sub('(?i)\\s+(?:in|on|at|for|during|per|each|from|this|last|to|after|before|when|while)\\b.*$', '', t).strip()
    if not t:
        return None
    mb = re.fullmatch(f"({_名RX})'s", t.strip())
    if mb:
        同 = {k for k in 網.名鍵 | {e[1][0] for e in 網.事 if e[0] == '等' and e[1][0]} if str(k).startswith(mb.group(1).lower() + "'s ")}
        if len(同) == 1:
            return [(1, (同.pop(), None))]
        t = mb.group(1)
    mn = re.fullmatch(f'({_名RX})((?: [a-z]+)+)', t)
    if mn and mn.group(1).split()[0].lower() not in _停名 and (not re.search('\\band\\b', t)) and (mn.group(2).split()[0] not in ('city', 'town', 'island', 'school', 'county', 'lake', 'river', 'park', 'street', 'woods', 'forest', 'farm', 'zoo', 'team', 'district', 'village', 'state')):
        t = mn.group(1)
    t = re.sub('(?i)^(?:the )?(first|second|third|fourth) and (first|second|third|fourth|last) ([a-z]+?)s$', 'the \\1 \\3 and the \\2 \\3', t)
    if re.search('\\band\\b', t):
        out = []
        for x in re.split(',? and |, ', t):
            r = _參(x, 網, 主)
            if r is None or len(r) != 1:
                return None
            out += r
        return out
    tl = t.lower()
    if tl in ('he', 'she', 'him', 'her', 'it'):
        return [(1, (網.上主, None))] if 網.上主 and 網.上主 != 主 else None
    if tl in ('that', 'this', 'that amount', 'that number', 'that long', 'that much', 'it'):
        return [(1, 網.上原)] if 網.上原 else None
    m = re.fullmatch('(?i)(?:on )?(?:the )?(' + _期 + '|(?:first|second|third|previous) (?:week|day|month|year))', t)
    if m:
        return [(1, ('期:' + m.group(1).lower(), None))]
    s, 物 = _主(t, 網)
    if s == '代' or s == '壞':
        return None
    if s is None and 物 is None:
        return None
    網.上參 = (s, 物)
    return [(1, (s, 物))]

def _讀修():
    return os.environ.get('關係網讀句', '1') not in ('0', '', 'false', 'False')

def _子句們(陳):
    out = []
    for s in 陳:
        s = s.strip().rstrip('.')
        片 = re.split('(, and |,? and |,? while |, but | but (?=(?:has|have|had|is|was|are|were) )|; |, whereas |,? (?=who |which )|, (?=\\d+(?:/\\d+)?(?:\\.\\d+)? (?:times|more|fewer|less)\\b|\\d+(?:\\.\\d+)? [a-z]+ [a-z]+ than\\b))', s)
        cur = 片[0]
        for i in range(1, len(片), 2):
            sep, 右 = (片[i], 片[i + 1])
            if _讀修() and 'and' in sep and (re.search("\\b(?:sum|total) of (?:the )?[A-Z][a-z]+(?:'s)?$", cur) or re.fullmatch(f'{_名RX} (?:have|has|had|own|owned|did|do|got|bought)(?: (?:combined|together|altogether|in total))?', 右) or re.fullmatch('[a-z]+(?: [a-z]+)? (?:combined|together|altogether|in total)', 右) or re.fullmatch(f'[a-z]+(?: [a-z]+)? {_名RX} (?:bought|has|had|have|got|made|sold|owns|owned)', 右)):
                cur += sep + 右
                continue
            if 'and' in sep and (not re.search(f'\\b(?:{_動}|wants|needs)\\b|\\d', cur)):
                cur += sep + 右
                continue
            if 'and' in sep and (not re.match(f"(?:(?:[A-Za-z']+|\\d+) ){{0,4}}?(?:{_動})\\b|(?:{_比詞}) than |there|\\d+(?:/\\d+)?(?:\\.\\d+)? (?:times|more|fewer|less)\\b|(?:\\d+(?:\\.\\d+)? )(?:[a-z]+ )?(?:more|fewer|less|[a-z]+s?\\b(?! of\\b))", 右)):
                cur += sep + 右
                continue
            out.append(cur.strip().strip(','))
            cur = 右
        if cur.strip().strip(','):
            out.append(cur.strip().strip(','))
    return out

def _述(述, 網):
    述 = re.sub('(?i)\\b(?:only|about|exactly|already|currently|now|just|still|also|right now)\\b ?', '', 述).strip().rstrip('.')
    述 = re.sub('(?i)\\b(?:in total|total|altogether|in all)$', '', 述).strip()
    m = re.fullmatch('(\\d+(?:\\.\\d+)?) times', 述)
    if m:
        return (None, [], _F(m.group(1)), 1)
    m = re.fullmatch(f'(\\d+(?:\\.\\d+)?(?:/\\d+)?)(?: ([a-z]+(?: [a-z]+){{0,4}}))?', 述)
    if m and (not re.search(f'\\b(?:{_比詞}|times|than)\\b', 述)):
        rest = m.group(2) or ''
        rest = re.sub('(?i)\\s+(?:in|on|at|for|during|from|over|with|to|across|this|last|that|which|who)\\b.*$', '', rest)
        物 = _頭(rest) if rest else None
        return (物, [], _F(m.group(1)), 1)
    外 = 0
    n = 0
    if _讀修() and re.search('\\b(?:for|to|on|at) (?:the|his|her|their|a|an|its) [a-z]+(?: [a-z]+){0,3} as (?:it|he|she|they|[A-Z][a-z]+) (?:did|does|do|[a-z]+ed|bought|sold|made|spent|gave)\\b', 述):
        return None
    m = re.fullmatch(f'(\\d+(?:\\.\\d+)?)(?:%| percent) (more|less|fewer|higher|lower|bigger|smaller)(?: ([a-z]+(?: [a-z]+)?))? than (.+)', 述) if _讀修() else None
    if m:
        r = _參(m.group(4), 網, None)
        if r is None:
            return None
        K = 1 + (-1 if m.group(2) in ('less', 'fewer', 'lower', 'smaller') else 1) * _F(m.group(1)) / 100
        return (_頭(m.group(3)) if m.group(3) else None, [(K * c, a) for c, a in r], 0, 1)
    m = re.fullmatch(f'(\\d+(?:\\.\\d+)?)% (more|less|fewer|higher|lower|bigger|smaller) than (.+)', 述)
    if m:
        r = _參(m.group(3), 網, None)
        if r is None:
            return None
        K = 1 + (-1 if m.group(2) in ('less', 'fewer', 'lower', 'smaller') else 1) * _F(m.group(1)) / 100
        return (None, [(K * c, a) for c, a in r], 0, 1)
    m = re.fullmatch('(\\d+(?:\\.\\d+)?) ([a-z]+(?: [a-z]+)?) for (?:every|each) ([a-z]+(?: [a-z]+)??)(?: (?:he|she|they) (?:had|has|have|owned|owns))?', 述)
    if m:
        return (_頭(m.group(2)), [(_F(m.group(1)), (None, _頭(m.group(3))))], 0, 1)
    m = re.fullmatch('a number of ([a-z]+(?: [a-z]+)?) equal to (.+)', 述)
    if m:
        r = _述(m.group(2), 網)
        return None if r is None else (_頭(m.group(1)),) + tuple(r[1:])
    m = re.fullmatch(f'(\\d+(?:\\.\\d+)?)(?: ([a-z]+(?: [a-z]+)?))? ({_比詞})(?: ([a-z]+(?: [a-z]+)?))? than (.+)', 述)
    if m and (not re.search('\\btimes\\b', 述[:m.start(5)])):
        外 = (-1 if m.group(3) in _負詞 else 1) * _F(m.group(1))
        物 = _頭(m.group(4)) if m.group(4) else _頭(m.group(2)) if m.group(2) else None
        述 = m.group(5)
        n = 1
    else:
        物 = None
        m = re.fullmatch(f'({_比詞}) than (.+?) by (\\d+(?:\\.\\d+)?)(?: [a-z]+)?', 述)
        if m:
            r = _參(m.group(2), 網, None)
            return None if r is None else (None, r, (-1 if m.group(1) in _負詞 else 1) * _F(m.group(3)), 1)
        m = re.fullmatch(f'(.+?\\btimes\\b.+?) (less|minus|plus|more) (\\d+(?:\\.\\d+)?)(?: [a-z]+)?', 述)
        if m:
            外 = (-1 if m.group(2) in ('less', 'minus') else 1) * _F(m.group(3))
            述 = m.group(1)
            n = 1
    m = re.fullmatch(f'(\\d+(?:\\.\\d+)?(?:/\\d+)?) times (.+)', 述)
    if m:
        K = _F(m.group(1))
        rest = m.group(2)
        mm = re.fullmatch(f'(?:(more|less|fewer|younger|older|smaller|bigger|larger|longer|farther|further|higher|taller)) (?:([a-z]+(?: [a-z]+){{0,3}}) )?than (.+)', rest)
        if mm:
            if _讀修() and K < 1 and (mm.group(1) not in ('less', 'fewer', 'younger', 'smaller')):
                K = 1 + K
            elif mm.group(1) in ('less', 'fewer', 'younger', 'smaller'):
                K = 1 / K
            物 = 物 or (_頭(mm.group(2)) if mm.group(2) else None)
            r = _參(mm.group(3), 網, None)
        else:
            mm = re.fullmatch(f'as {_量形}(?: ([a-z]+(?: [a-z]+){{0,2}}))? as (.+)', rest)
            if mm:
                物 = 物 or (_頭(mm.group(1)) if mm.group(1) else None)
                r = _參(mm.group(2), 網, None)
            else:
                mm = re.fullmatch(f'as {_量形}(?: ([a-z]+(?: [a-z]+)?))?', rest)
                if mm:
                    物 = 物 or (_頭(mm.group(1)) if mm.group(1) else None)
                    r = [(1, ('前錨', None))]
                else:
                    mm = re.fullmatch('(?:the |that |what )?(?:number|amount) of ([a-z]+(?: [a-z]+)?)(?: (?:on|in) it)? (?:as|than|that) (.+)', rest)
                    if mm:
                        物 = 物 or _頭(mm.group(1))
                        r = _參(mm.group(2), 網, None)
                    else:
                        mm = re.fullmatch("(?:the )?(?:age|height|weight|size|length|score|distance) of (.+)|(.+?)'s? (?:age|height|weight|score|share(?: of the [a-z]+)?|money|amount|total|number)", rest)
                        if mm:
                            r = _參(mm.group(1) or mm.group(2), 網, None)
                        else:
                            r = _參(rest, 網, None)
        if r is None:
            return None
        return (物, [(K * c, a) for c, a in r], 外, n + 1)
    if n:
        mm = re.fullmatch('(?:the )?(?:number|amount) of ([a-z]+(?: [a-z]+)?) (?:as|than|that) (.+)', 述)
        r = _參(mm.group(2), 網, None) if mm else _參(述, 網, None)
        if r is None:
            return None
        return (物, r, 外, n)
    m = re.fullmatch('(?:the same(?: number| amount| age| height)?(?: of ([a-z]+(?: [a-z]+)?))? as|equal to) (.+)', 述)
    if m:
        r = _參(m.group(2), 網, None)
        return None if r is None else (_頭(m.group(1)) if m.group(1) else None, r, 0, 0)
    return None

def _讀子句(子, 網):
    子 = re.sub('(?i)\\byears? old\\b', 'years', 子)
    子 = re.sub('(?i)^(?:in|at|on|inside) [^,]+?,? (?=there (?:are|were|is)\\b)', '', 子)
    子 = re.sub('(?i)^(yesterday|today|tomorrow),? ', 'On \\1, ', 子)
    子 = re.sub('(?i)\\b(has|had|have|owns) a (?:collection|set|stack|pile|bag|box) of (?=\\d)', '\\1 ', 子)
    數 = _數們(子)
    if _讀修():
        if re.match('(?i)it takes \\d', 子):
            return None
        m = re.fullmatch('(?i)(?:.*? )?(\\d+(?:\\.\\d+)?) ([a-z]+(?: [a-z]+)?) and ([a-z]+(?: [a-z]+)?) (?:combined|together|altogether|in total)', 子)
        if m and (not re.search(f'\\b(?:{_比詞}|times|than)\\b', 子)):
            a, b = (_頭(m.group(2)), _頭(m.group(3)))
            if not a or not b or a == b:
                return None
            網.事.append(('合', [(1, (None, a)), (1, (None, b))], _F(m.group(1))))
            網.用 += 1
            return '合'
        m = re.fullmatch('(?i)(\\d+(?:/\\d+)?) times the (?:sum|total) of (.+?) (?:is|was|equals|is equal to) (.+)', 子)
        if m:
            左 = _參(m.group(2), 網, None)
            r = _述(m.group(3), 網)
            if not 左 or len(左) < 2 or r is None or (not r[1]):
                return None
            K = _F(m.group(1))
            網.事.append(('式', [(K * c, a) for c, a in 左], r[1], r[2]))
            網.用 += 1 + r[3]
            return '關'
    m = re.fullmatch(f'(?i)(?:together,? )?(.+?,? and [^,]+?) (?:{_動}|have|together have|weigh) (?:a (?:total|combined|sum)(?: [a-z]+)? of |a combined [a-z]+ of )?(\\d+(?:\\.\\d+)?)(?: [a-z]+(?: [a-z]+)?)?(?: (?:in total|together|combined|altogether|in all|in their [a-z]+))?', 子)
    if m and re.search('(?i)\\b(?:total|together|combined|altogether|in all|sum)\\b', 子):
        r = _參(m.group(1), 網, None)
        if r is None or len(r) < 2:
            return None
        網.事.append(('合', r, _F(m.group(2))))
        網.用 += 1
        return '合'
    m = re.fullmatch(f'(?i)(?:together,? )?(?:they|both of them|the \\d+ of them|the \\d+ [a-z]+) (?:together )?(?:{_動}|have|weigh)(?: a total of)? (\\d+(?:\\.\\d+)?)(?: [a-z]+)?(?: (?:together|in total|combined|altogether|in all))?', 子)
    if m and re.search('(?i)\\b(?:total|together|combined|altogether|in all|both)\\b', 子):
        網.事.append(('全合', None, _F(m.group(1))))
        網.用 += 1
        return '合'
    m = re.fullmatch(f'(?i).*?\\b(?:(\\d+) [a-z]+ whose )?(?:ages|heights|weights|scores) (?:add up to|sum to|total) (\\d+)(?: [a-z]+)?', 子)
    if m:
        網.事.append(('全合', None, _F(m.group(2))))
        網.用 += 1 + (1 if m.group(1) else 0)
        if m.group(1):
            網.計數 = int(m.group(1)) + (1 if re.match('(?i)[A-Z][a-z]+ has', 子) and False else 0)
        return '合'
    m = re.fullmatch(f'(?i)the (?:sum|total) of (?:the )?(?:ages|heights|weights|scores|number of [a-z]+) of (.+?) (?:is|was|are|were) (\\d+)(?: [a-z]+)?', 子)
    if m:
        r = _參(m.group(1), 網, None)
        if r is None or len(r) < 2:
            return None
        網.事.append(('合', r, _F(m.group(2))))
        網.用 += 1
        return '合'
    m = re.fullmatch('(?i)the total (?:amount|number) of ([a-z]+(?: [a-z]+)?) (?:is|was) (\\d+(?:\\.\\d+)?)', 子)
    if m:
        網.事.append(('全合', None, _F(m.group(2))))
        網.用 += 1
        return '合'
    m = re.fullmatch('(\\d+) ([a-z]+) (?:were|are|was) [a-z]+ (?:to|for|in|on)\\b[^\\d]*', 子)
    if m:
        網.計數 = int(m.group(1))
        網.計數物 = _單(m.group(2).lower()) if m.group(2).lower() != 'buses' else 'bus'
        網.用 += 1
        return '略'
    mc = re.fullmatch('(?i).*?\\b(?:construct|build|built|has|have|had|owns|bought|made|planted|ordered) (\\d+) ([a-z]+?)s(?: [^\\d]*)?', 子)
    if mc and len(數) == 1 and (not re.search(f'\\b(?:{_比詞}|times|than|as)\\b', 子)) and re.search(f'(?i)\\b(?:first|second|third|fourth|last) {mc.group(2)}\\b', 網.原文):
        網.計數 = int(mc.group(1))
        網.計數物 = _單(mc.group(2).lower())
        網.用 += 1
        return '略'
    m = re.fullmatch('(?i)there (?:are|were|is) (.+)', 子)
    m0 = re.fullmatch(f'(?:(?:{_動}) |(?=(?:{_比詞}) ))(.+)', 子)
    mw = re.fullmatch(f'(who|which) (?:{_動}) (.+)', 子)
    if mw:
        原 = 網.上參 if mw.group(1) == 'who' else 網.上原
        if not 原 or not 原[0]:
            return None
        if mw.group(1) == 'which' and (not (網.事 and 網.事[-1][0] == '等' and (not 網.事[-1][2]))):
            return None
        r = _述(mw.group(2), 網)
        if r is None:
            return None
        物, 右, 常, n = r
        網.事.append(('等', (原[0], 物 or 原[1]), 右, 常))
        網.用 += n
        if not 右:
            網.上錨 = (原[0], 物 or 原[1])
        return '關'
    m1 = re.fullmatch('(?i)there (?:are|were) (\\d+(?:\\.\\d+)?) ([a-z]+(?: [a-z]+)?) (?:in|on|at) ((?:the )?[A-Z][A-Za-z]*(?: (?:[A-Z][a-z]*|\\d+))*)', 子)
    if m1:
        主文, 述 = (m1.group(3), m1.group(1) + ' ' + m1.group(2))
    elif m:
        主文, 述 = ('there', m.group(1))
    elif m0:
        主文, 述 = ('代', m0.group(1))
    else:
        m = re.fullmatch(f'(.+?) (?:(?:{_動})|(?:wants|wanted|needs|needed|plans|planned|decided|decides|has|had|have|is going|was going)(?: [a-z]+ed)? to [a-z]+|(?:can|could|will|would)(?: only)? [a-z]+)(?: (?:to|up|down|out|for|in|on|about|with|off|away|back))?(?: (?:[a-z]+ed|[a-z]+ing))?(?: (?:for|to|in|on|at|up|of))?(?: the [a-z]+| [a-z]+s(?: for| of)?)? ((?:\\d|the same|equal|as (?:many|much)).+)', 子)
        if not m:
            m = re.fullmatch(f'((?:(?:On|In|During|on|in|during) [^,]+?,? )?(?:he|she|they|it|He|She|They|It|{_名RX}))(?:(?: (?:was|were) able to| could(?: only)?| would| managed to) [a-z]+| (?:[a-z]+(?:ed|s)|ran|swam|ate|drew|grew|threw|wrote|rode|sold|made|did|took)) (?:(?:up|down|out|for|of|in|on) )?((?:\\d|the same|equal|as (?:many|much)|(?:\\d+/\\d+) times).+)', 子)
        if not m:
            m = re.fullmatch(f'(.+?) (?:{_動})(?: to)? (.+)', 子)
        if not m:
            if re.match('\\d+(?:\\.\\d+)?(?:/\\d+)? (?:times|more|fewer|less)\\b|\\d+(?:\\.\\d+)? [a-z]+', 子):
                主文, 述 = ('代', 子)
            else:
                return None if 數 or re.search('\\b(?:times|than)\\b', 子) else '略'
        else:
            主文, 述 = (m.group(1), m.group(2))
    if 主文 == '代':
        s, 物h = ('代', None)
    elif 主文 == 'there':
        s, 物h = (None, None)
    else:
        s, 物h = _主(主文, 網)
    if s == '壞':
        return None if 數 else '略'
    代主 = s == '代'
    if s == '代':
        if 網.上原:
            s, 物h = 網.上原
        else:
            s = 網.上主 if 網.上主 is not None else 網.首名 or '情境'
    if not re.search(f'\\d|\\b(?:{_比詞}|times|same|equal)\\b', 述):
        return '略'
    if s and (not s.startswith('期:')) and (s != '情境'):
        網.主角 = 網.主角 or s.split("'s ")[0]
    r = _述(述, 網)
    if r is None:
        return None
    物, 右, 常, n = r
    if s is None and 物h and 物 and (物h != 物) and (主文 not in ('代', 'there')) and (not 代主):
        if 右 and all((a[0] is None and a[1] and (a[1] != 物) for _, a in 右)):
            s, 物 = (物h, None)
            右 = [(c, (a[1], None)) for c, a in 右]
            網.類主.add(s)
            網.類主 |= {a[0] for _, a in 右}
        elif not 右 and 物h in 網.類主:
            s, 物 = (物h, None)
    物 = 物 or 物h
    if 主文 == 'there' and 物 is None:
        return None
    左 = (s, 物)
    if not 右:
        mt = re.search('(?i)\\btotal\\b', 子)
        if mt and s is not None and (s in (網.主角, '情境')):
            網.總.append((常, 物))
        elif 物 in _泛 and 網.上錨 is None and (s is None) and (主文 not in ('代', 'there')):
            網.總.append((常, 物))
            網.泛主 = s
        else:
            網.事.append(('等', 左, [], 常))
            網.上錨 = 左
    else:
        錨 = 網.上錨
        madd = re.fullmatch('(?:additional|extra|more|new) ([a-z]+(?: [a-z]+)?)', 物 or '') if _讀修() else None
        if madd and any((a == ('前錨', None) for _, a in 右)):
            同 = {e[1] for e in 網.事 if e[0] == '等' and e[1][1] == madd.group(1) and (e[1][0] == s)}
            if len(同) != 1:
                return None
            錨 = 同.pop()
        右 = [(c, a if a != ('前錨', None) else 錨) for c, a in 右]
        if any((a is None for _, a in 右)):
            return None
        網.事.append(('等', 左, 右, 常))
    網.用 += n
    網.上主 = s if s not in (None,) else 網.上主
    網.上原 = 左
    網.上物 = 物 or 網.上物
    return '關' if 右 else '錨'
_泛 = {'member', 'people', 'person', 'student', 'animal', 'item', 'employee', 'worker', 'guest', 'vehicle', 'utensil', 'writing utensil'}

def _讀問(問, 網):
    q = 問.strip().rstrip('?.').strip()
    q = re.sub("(?i)^(?:calculate|find|determine|compute|what is|what's|what was|what will be)\\s+", '', q)
    q = re.sub('(?i)\\byears? old\\b', 'years', q)
    q = re.sub('(?i),? in (?:pounds|dollars|inches|feet|years|minutes|hours|cm|kilograms|kg|miles),?', '', q)
    ql = q.lower()
    數 = len(_數們(_去名數(q)))
    m = re.fullmatch("(?i)how (?:many|much)(?: [a-z]+)*? (more|older|taller|longer|heavier|bigger|fewer|less|younger|shorter)(?: [a-z]+)*? (?:does|did|is|was|will|do|are|were|can) ((?:[A-Za-z]+'s [a-z]+)|.+?)(?: [a-z]+){0,4}? than (.+)", q)
    if m:
        A, B = (_參(m.group(2), 網, None), _參(m.group(3), 網, None))
        if A and B and (len(A) == 1) and (len(B) == 1):
            if m.group(1).lower() in ('fewer', 'less', 'younger', 'shorter'):
                return (('差', B[0][1], A[0][1]), 數)
            return (('差', A[0][1], B[0][1]), 數)
        return None
    m = re.fullmatch('(?i)how (?:many|much) more ([a-z]+(?: [a-z]+)?) than ([a-z]+(?: [a-z]+)?) (?:did|does|do) .+', q)
    if m:
        return (('差', (None, _頭(m.group(1))), (None, _頭(m.group(2)))), 數)
    m = re.fullmatch('(?i)how many more [a-z]+(?: [a-z]+)? (?:should|do|does|must|would|will) (?:they|the \\d+ of them) (?:collect|need|get|buy|gather)(?: [a-z]+)? (?:so that|in order for|to make sure|so) (?:all (\\d+) of them|they|the \\d+ of them) (?:will |would |can )?have a (?:total|combined total) of (\\d+)(?: [a-z]+)?', q)
    if m:
        return (('目標差', int(m.group(1)) if m.group(1) else None, _F(m.group(2))), 數)
    m = re.fullmatch('(?i)what (?:percentage|percent) of (her|his|their|the) ([a-z]+(?: [a-z]+)?) (?:are|were|is|was) ([a-z]+(?: [a-z]+)?)(, rounded to the nearest (?:percent|integer|whole number))?', q)
    if m:
        return (('百分', _頭(m.group(3)), _頭(m.group(2)), bool(m.group(4)), m.group(1).lower() != 'the'), 0)
    if re.search('\\baverage\\b', ql):
        mm = re.search('\\b(?:the|all|these) (\\d+)\\b', ql)
        return (('平均', int(mm.group(1)) if mm else None), 1 if mm else 0)
    if _讀修():
        m = re.fullmatch(f'(?i)how (?:many|much)(?: ([a-z]+(?: [a-z]+)?))? (?:do|did|does|will) ({_名RX}) and ({_名RX}) (?:have|has|had|own|get|got|make|earn|collect|deposit)(?: [a-z ]+)?', q)
        if m:
            return (('合', None, _頭(m.group(1)) if m.group(1) else None), 數)
        m = re.fullmatch('(?i)how (?:many|much) ([a-z]+(?: [a-z]+)?) and ([a-z]+(?: [a-z]+)?) (?:in total |in all |altogether |together |combined )?(?:are|were|is|was|do|does|did|will|have|has|had)\\b.*', q)
        if m and m.group(1).split()[-1].lower() not in ('more', 'fewer', 'less') and (not re.search(f'\\b(?:{_比詞})\\b', m.group(0).split(' and ')[0])):
            a, b = (_頭(m.group(1)), _頭(m.group(2)))
            if a and b and (a != b):
                return (('合', None, None, a, b), 數)
    mt = re.search('\\b(?:total|altogether|in all|together|combined|sum|in total|all \\d+|the \\d+ of them|all of them|both|these \\d+ days|the \\d+ days)\\b', ql)
    if mt:
        mm = re.search('\\b(?:the|all|these|for the|over the) (\\d+)\\b', ql)
        物 = None
        m2 = re.match('(?i)how (?:many|much) (?:total )?([a-z]+(?: [a-z]+)??) (?=in all|in total|altogether|total|together|combined|are|were|do|does|did|is|was|will|have|has|had|can|could|would|should)', q)
        if m2 and m2.group(1).lower() not in ('money', 'time', 'more', 'in', 'total', 'do', 'does', 'did', 'is', 'are', 'were', 'will'):
            物 = _頭(m2.group(1))
        return (('合', int(mm.group(1)) if mm else None, 物), 1 if mm else 0)
    pats = ["(?i)how (?:many|much)(?: ([a-z]+(?: [a-z]+){0,2}?))? (?:does|did|do|is|was|are|were|will|would|can|could|has|have|had) ((?:[A-Za-z]+'s [a-z]+)|(?:the )?" + _名RX + '|.+?)(?: (?:[a-z]+|in [a-z ]+|on [a-z ]+|at [a-z ]+))*', '(?i)how (?:old|tall|long|far|heavy|deep|high|big) (?:is|was|will|would|does|did|are) (.+?)(?: (?:be|now|currently|today|tall|long|weigh|go|travel|run|grow|in [a-z ]+))*', '(?i)how (?:many|much) ([a-z]+(?: [a-z]+){0,2}?) (?:are|were|is|was|live|lives|work|works) (?:there )?(?:on|in|at) (.+)', '(?i)how (?:many|much) ([a-z]+(?: [a-z]+){0,2}?) (?:are|were|is|was|will be) there', '(?i)(?:the )?(?:age|height|weight|score|year) (?:of|that) (.+?)(?: (?:was|is) [a-z]+)?', "(?i)(.+?)'s (?:age|height|weight|score|share)(?: now| currently)?", '(?:the )?(?:total )?number of [a-z]+(?: [a-z]+)? (?:that )?([A-Z].+)']
    for i, pt in enumerate(pats):
        m = re.fullmatch(pt, q)
        if not m:
            continue
        g = m.groups()
        if i == 0:
            物 = _頭(g[0]) if g[0] else None
            if re.match('(?:on|in|at|there)\\b', g[1]):
                continue
            if g[1].lower() in ('he', 'she', 'they', 'it'):
                return (('一', ('人代', 物), 物), 數)
            if 物 and re.fullmatch('[a-z]+', g[1]) and (g[1] not in _代) and (g[1] not in ('there', 'left', 'now', 'on', 'in', 'at', 'with', 'for', 'there', 'remaining', 'needed', 'total', 'altogether')):
                return (('一', (None, g[1] + ' ' + 物), None), 數)
            r = _參(g[1], 網, None)
            if r is None or len(r) != 1:
                continue
            a = r[0][1]
            return (('一', (a[0], a[1] or 物), 物), 數)
        if i in (2,):
            r = _參(g[1], 網, None)
            if r is None or len(r) != 1:
                continue
            a = r[0][1]
            return (('一', (a[0], _頭(g[0])), _頭(g[0])), 數)
        if i == 3:
            return (('一', (None, _頭(g[0])), _頭(g[0])), 數)
        r = _參(g[0], 網, None)
        if r is None or len(r) != 1:
            continue
        return (('一', r[0][1], None), 數)
    return None

def _群組名開():
    return os.environ.get('群組名合計', '1') not in ('0', 'false', 'False')

def _量詞歸名(陳, 問):
    全 = ' '.join(陳) + ' ' + 問
    xs = {m.group(1).lower() for m in re.finditer('(?i)\\bpieces? of ([a-z]+)\\b', 全)}
    if len(xs) != 1:
        return (陳, 問)
    x = xs.pop()
    if any((_單(w.lower()) == _單(x) for w in re.findall('\\d+(?:\\.\\d+)? (?:[a-z]+ )?([a-z]+)', 全))):
        return (陳, 問)
    換 = lambda s: re.sub('(?i)\\bpieces?(?: of ' + x + ')?\\b', x, s)
    return ([換(s) for s in 陳], 換(問))

def _關係交回(q, 句事, 問):
    if os.environ.get('讀英文二十二關係交回') == '0':
        return None
    import 英文讀解 as _ER
    交 = _ER.逐句可讀(q, [s for s, _, _ in 句事])
    if all(交):
        return None
    qm = re.search('(?i)\\bhow many ([a-z]+)\\b', 問)
    if not qm or qm.group(1).lower() in ('more', 'fewer', 'less', 'times', 'total', 'in'):
        return None
    X = qm.group(1).lower()

    def 名(a):
        p, y = a
        if not p or p == '情境' or str(p).startswith('期:') or ("'s " in str(p)) or (not re.fullmatch('[a-z]+', str(p))):
            return None
        if y and _單(y.split()[-1]) != _單(X):
            return None
        return str(p).capitalize()

    def 數(f):
        if f <= 0:
            return None
        return str(f.numerator) if f.denominator == 1 else str(float(f)) if 100 % f.denominator == 0 else None

    def 倍(c):
        if c.denominator == 1 and c > 1:
            return f'{c.numerator} times'
        return 'half' if c == Fraction(1, 2) else None
    新, 改 = ([], [])
    for (s, 事們, 有總), 讀到 in zip(句事, 交):
        if 讀到:
            新.append(s.strip().rstrip('.') + '.')
            continue
        if 有總 or not 事們:
            return None
        行 = []
        for e in 事們:
            if e[0] != '等':
                return None
            A, 右, 常 = (名(e[1]), e[2], e[3])
            if A is None:
                return None
            if not 右:
                n = 數(常)
                行.append(f'{A} has {n} {X}.' if n else None)
                continue
            if len(右) != 1:
                return None
            c, b = 右[0]
            B = 名(b)
            if B is None:
                return None
            if c == 1 and 常 != 0:
                n = 數(abs(常))
                行.append(f"{A} has {n} {('more' if 常 > 0 else 'fewer')} {X} than {B}." if n else None)
            elif c != 1 and 常 == 0:
                k = 倍(c)
                行.append(f'{A} has {k} as many {X} as {B}.' if k else None)
            elif c != 1 and 常 > 0:
                k, n = (倍(c), 數(常))
                行.append(f'{A} has {n} more than {k} as many {X} as {B}.' if k and n else None)
            else:
                return None
        if None in 行:
            return None
        新 += 行
        改.append(f"補讀：{s.strip()} → {' '.join(行)}")
    題2 = ' '.join(新) + ' ' + 問.strip()
    r = _ER._解0(題2)
    if r.get('status') != 'ok':
        return None
    return dict(r, 過程=['短句：關係網（A1四十七 只補讀讀帳本讀不出的句，整題交回讀帳本）'] + 改 + [f'交回：{題2}'] + list(r.get('過程', [])))

def 關係網通用(q):
    if os.environ.get('A1六十四') != '0':
        try:
            import 英文樣板_A1五十五 as _A55
            if _A55.偵測人屬性(q):
                r = _A55.人屬性網(q)
                return r if r is not None else _拒('同一人兩種屬性（weight／lift），要用 人.屬性 變數，讀不全')
        except Exception:
            pass
    p = _拆題(q)
    if not p:
        return None
    陳, 問 = p
    陳 = [re.sub('(?i),? with the ([a-z]+ [a-z]+) being ', '. The \\1 is ', 正(x)) for x in 陳]
    陳 = [y for x in 陳 for y in re.split('(?<=\\.) (?=The )', x)]
    if os.environ.get('A1五十三') != '0':
        親 = '(?:friend|brother|sister|cousin|neighbor|classmate|teammate|roommate|mother|father|mom|dad|son|daughter|aunt|uncle|grandma|grandpa|partner|wife|husband)'
        陳 = [re.sub(f'\\b(?:[Hh]er|[Hh]is|[Tt]heir) (?:[a-z]+ )?{親},? ([A-Z][a-z]+)\\b,?', '\\1', x) for x in 陳]
        陳 = [re.sub('\\b[Tt]he (?:number|amount|count) (?:of [a-z]+ )?(?:that )?([A-Z][a-z]+) (?:saw|counted|spotted|found|had|has|got|collected|picked|caught|made|did|scored|read|bought|sold|owned|owns)\\b', '\\1', x) for x in 陳]
    問 = 正(問)
    m = re.fullmatch('(?i)((?:calculate|find|determine|what is|how)\\b.+?) if (.+?)[.?]?', 問)
    if m:
        陳 = 陳 + [m.group(2)]
        問 = m.group(1) + '?'
    if _群組名開():
        陳, 問 = _量詞歸名(陳, 問)
    全 = ' '.join(陳) + ' ' + 問
    import 英文讀解_A1九六 as _96
    if _96.擋打(全):
        return _拒(_96.擋打(全))
    for a, b in (('feet|foot', 'inch'), ('hour', 'minute'), ('pound', 'ounce'), ('meter', 'centimeter'), ('yard', 'feet|foot'), ('dollar|\\$', 'cent'), ('week', 'day'), ('gallon', 'quart|cup'), ('kilogram|kg', 'gram'), ('mile', 'kilometer|km\\b')):
        if re.search(f'(?i)\\b(?:{a})', 全) and re.search(f'(?i)\\b(?:{b})', 全):
            return _拒('單位要換算')
    if re.search('(?i)\\b(?:in|after) \\d+ (?:years?|months?|weeks?|days?)\\b|\\bago\\b|\\b(?:this|last|next) (?:year|month|week)\\b', 全):
        return _拒('時點另族')
    if _讀修():
        if re.search('(?i)\\bwhen (?:[A-Z][a-z]+|he|she|they) (?:is|was|turns|will be|becomes|gets) \\d', 全):
            return _拒('時點另族（when X is N）')
        if re.search('(?i)\\b(?:some|part|rest|all) of them (?:turned out|were actually|are actually)\\b|\\bturned out to be\\b', 全):
            return _拒('集合分割另族')
        if re.search('(?i)\\b(?:borrows|borrowed|lends|lent)\\b', ' '.join(陳)):
            return _拒('事件句另族')
    if re.search('(?i)\\d+-(?:hour|day|week|minute)|\\bfor (?:a|an|\\d+) (?:hours?|days?|weeks?|workday|months?)\\b|\\bin (?:\\d+) (?:hours|days|weeks|months)\\b', 問):
        return _拒('率另族')
    if re.search('(?i)\\bhow many more\\b(?!.*\\b(?:than|so that|total)\\b)|\\bneeds?\\b(?! to)', 問):
        return _拒('缺口另族')
    if re.search('(?i)\\bafter (?:growing|adding|getting|buying|giving|losing|eating|selling|receiving|\\d)', 問):
        return _拒('問句帶事件')
    if re.search('(?i)\\b(?:as long|as far|as fast)\\b', 全):
        return _拒('時長／速率比較另族')
    if os.environ.get('A1五十一') != '0' and re.search('(?i)\\b(?:\\d+|once|twice|thrice) times? (?:a|an|per|each|every) (?:day|week|month|year|hour|minute|morning|night|weekend)\\b|\\b(?:once|twice|thrice) (?:a|an|per|each|every) (?:day|week|month|year)\\b|\\b(?:\\d+) times? (?:daily|weekly|monthly|yearly)\\b', 全):
        return _拒('頻率句另族')
    陳全 = ' '.join(陳)
    for w in re.findall('\\b([A-Z][a-z]+)\\b', 問):
        if w.lower() not in _停名 and (not re.search(f'\\b{w}', 陳全)) and (not re.search(f'\\b{w[:-1]}\\b', 陳全)):
            return _拒(f'問句的人沒出現：{w}')
    mqn = re.match('(?i)how many ([a-z]+)', 問)
    if mqn and (not re.search('(?i)\\b(?:total|altogether|in all|together|combined)\\b', 問)) and (mqn.group(1).lower() not in ('more', 'fewer', 'less', 'times', 'total', 'years', 'people', 'in')) and (not re.search(f'(?i)\\b{re.escape(_單(mqn.group(1).lower()))}', 陳全)):
        A42 = _A46()._A42()
        名詞們 = {_單(w.lower()) for w in re.findall('\\b\\d+(?:\\.\\d+)? ([a-z]+)', 陳全)}
        if not any((A42._同快查(n, _單(mqn.group(1).lower())) for n in 名詞們)):
            return _拒(f'問句的物沒出現：{mqn.group(1)}')
    if re.search('(?i)\\b(?:loses|lost|gives|gave|give|spent|spends|ate|dropped|broke|traded|took|withdrew|donated|threw|left with|kept|returned|sold \\d+ of|used \\d+ of|uses \\d+ of)\\b', ' '.join(陳)):
        return _拒('事件句另族')
    if re.search('(?i)\\b(?:on|in|during) (?:the )?(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|first|second|third)\\b', 全) and len({w for w in re.findall('\\b[A-Z][a-z]+\\b', ' '.join(陳)) if w.lower() not in _停名 and (not re.fullmatch(_期, w.lower()))}) >= 2:
        return _拒('期段×多人')
    網 = _網(q)
    mf = re.match('([A-Z][a-z]+) ', 陳[0]) if 陳 else None
    網.首名 = mf.group(1).lower() if mf and mf.group(1).lower() not in _停名 else None
    句事 = []
    for s in 陳:
        n0, 總0 = (len(網.事), len(網.總))
        for 子 in _子句們([s]):
            子 = re.sub('(?i)^(?:if|considering|given that|assuming|also|so|then|finally)\\s+', '', 子).strip()
            r = _讀子句(子, 網)
            if r is None:
                return _拒('子句讀不懂：' + 子)
        句事.append((s, 網.事[n0:], len(網.總) != 總0))
    if not any((e[0] == '等' and e[2] or e[0] == '式' for e in 網.事)):
        return _拒('沒有關係句')
    目 = _讀問(問, 網)
    if 目 is None:
        return _拒('問句讀不懂：' + 問)
    目, 問用 = 目
    if 網.用 + 問用 != len(_數們(_去名數(' '.join(陳) + ' ' + 問))):
        return _拒(f"數字沒吃完 {網.用}+{問用}≠{len(_數們(_去名數(' '.join(陳) + ' ' + 問)))}")
    r交 = _關係交回(q, 句事, 問)
    return r交 if r交 is not None else _拒('關係網交回讀帳本沒答（合計／比較句交 事件框架 線性帳）')
_加動 = 'received|receives|got|gets|found|finds|earned|earns|added|adds|put in|puts in|deposited|deposits|collected|collects|picked|picks|won|wins|gained|gains|got on|get on|got in|joined|join|came|arrived|enrolled|bought|buys|caught|catches|harvested|signed up|added|baked|made|grew|planted|brings|brought'
_減動 = 'spent|spends|lost|loses|dropped|drops|ate|eats|withdrew|withdraws|sold|sells|used|uses|took out|takes out|took|takes|got off|get off|removed|removes|paid|pays|donated|donates|threw away|throws away|broke|gave away|gives away|gave|gives|left|dropped out|borrowed|quit|quits|drank|drinks|mailed|spilled|burned|melted|wilted|popped|died|ran away|flew away|swam away'

def 單帳流水(q):
    p = _A46()._拆(q)
    if not p:
        return None
    陳, 問 = p
    import 英文讀解 as _ER
    陳原, 問原 = (list(陳), 問)
    交 = _ER.逐句可讀(q, 陳原)
    if os.environ.get('帳本逐份受領守門', '1') != '0' and any((not 可讀 and _ER.逐份受領尾(s) for s, 可讀 in zip(陳原, 交))):
        return _拒('逐份受領的數量不能改寫為單筆流出')
    if all(交):
        return _拒('陳述全由讀帳本讀得出（交回基本讀法）')
    陳 = [正(x) for x in 陳]
    問 = 正(問)
    import sympy as sp
    x = sp.Symbol('x')
    補 = [[] for _ in 陳]
    錢 = bool(re.search('(?i)\\bmoney\\b|\\$|\\bdollars?\\b|\\bcents?\\b|how much (?:did|does|will|is|was|has|of)', q)) and (not re.search('(?i)how many', 問))
    qm = re.search('(?i)\\bhow many (?:(?:pieces|cups|pairs|cans|bags|boxes|bottles|slices) of )?([a-z]+(?: (?!(?:are|is|was|were|do|does|did|will|can|could|remain|remained|has|have|had|left|now|in|on|at)\\b)[a-z]+)?)', 問)
    物 = _頭(qm.group(1)) if qm else None
    主 = None
    mq = re.search(f'(?i)\\b(?:does|did|do|will|would) ({_名RX}|he|she|they|it|the [a-z]+)\\b', 問)
    if mq:
        主 = mq.group(1).lower()
    if os.environ.get('A1六十一') != '0' and re.search('(?i)\\b(?:does|did|do|will|would|can|could)\\s+(?:his|her|their)\\s+[a-z]+\\b', 問):
        return None
    帳 = None
    用 = 0
    上額 = {}
    未知 = 0
    價 = {}
    for s in 陳:
        for 子 in re.split(',? and (?=each )|, ', s.strip().rstrip('.')):
            子 = re.sub('(?i)^(?:if|and) ', '', 子.strip())
            m = re.fullmatch('(?i)each ([a-z]+(?: [a-z]+){0,3}) (?:costs?|is|was) (\\d+(?:\\.\\d+)?)(?: each)?', 子) or re.fullmatch('(?i)(?:the |a )?[a-z]+(?: [a-z]+){0,3} (?:sells|sold|offers) ([a-z]+(?: [a-z]+)?) (?:for|at) (\\d+(?:\\.\\d+)?)(?: each| apiece)?', 子) or re.fullmatch('(?i)(?:the )?([a-z]+(?: [a-z]+)?) costs? (\\d+(?:\\.\\d+)?) each', 子)
            if m and 錢:
                價[_頭(m.group(1).split(' of ')[-1]) if ' of ' in m.group(1) else _頭(m.group(1))] = _F(m.group(2))
                if ' of ' in m.group(1):
                    價[_頭(m.group(1).split(' of ')[0])] = _F(m.group(2))
    mw = re.search('(?i),? when (?:he|she|they) had (\\d+(?:\\.\\d+)?) at the beginning\\??$', 問)
    if mw:
        陳 = [f'She had {mw.group(1)}'] + 陳
        問 = 問[:mw.start()] + '?'
        陳原, 交, 補, 問原 = ([陳[0]] + 陳原, [False] + 交, [[]] + 補, 問)
    動RX = '|'.join(sorted(set((_加動 + '|' + _減動).split('|')), key=len, reverse=True))
    陳文 = ' '.join(陳)
    if re.search('(?i)\\b(?:traded|trades|trade|swapped|exchanged|shared|lent)\\b', 陳文):
        return _拒('交換方向不明')
    if os.environ.get('借用留原處', '1') not in ('0', 'false', 'False') and re.search('(?i)\\b(?:borrows?|borrowed|borrowing)\\b[^.;?]*?\\b(?:but|yet|and)\\s+(?:then\\s+)?(?:leaves?|left|keeps?|kept)\\s+(?:them|it|those|these|the [a-z]+)\\s+(?:in|at|on|inside)\\b', 陳文):
        return _拒('借用但物留原處（屬於改變、位置沒變）')
    if re.search('(?i)\\bthan\\b', 陳文):
        return _拒('比較句不是帳')
    if re.search('(?i)\\b(?:customers|shoppers|visitors|buyers|guests|tourists|people|someone)\\b (?:bought|buy|buys|took|purchased|ate)\\b', 陳文):
        return _拒('外人買走（店帳另族）')
    人名們 = {w for w in re.findall("(?<!\\bto )(?<!\\bin )(?<!\\bat )(?<!\\bfrom )(?<!\\bof )\\b([A-Z][a-z]+)(?:'s)? [a-z]", 陳文) if w.lower() not in _停名 and (not re.fullmatch(_期, w.lower()))}
    if len(人名們) >= 2 and re.search('(?i)(?:^|[.,;] |\\band |\\bthen )(?:he|she|they)\\b', 陳文):
        return _拒('代名詞候選不只一個（：往前找到段首）')
    if re.search('(?i)\\b(?:[A-Z][a-z]+|they|both) (?:have|had|has) \\d+(?:\\.\\d+)? [a-z]+(?: [a-z]+)? each\\b', 陳文):
        return _拒('各有 N（多主）')
    if not 全關49():
        擋 = _帳容器擋49(陳文, 問, 物)
        if 擋:
            return _拒(擋)
    帳主 = 主片 = None
    for i, s in enumerate(陳):
        s = s.strip().rstrip('.')
        片 = re.split(f'(,? and then |, then |\\. Then |,? and (?=(?:he|she|they|[A-Z][a-z]+) [a-z]+)|,? and (?=\\d+ [a-z]+ (?:{動RX})\\b)|,? and (?=(?:gave|gives|spent|spends)\\b)|,? and (?=\\d+(?:/\\d+)?(?:\\.\\d+)? times (?:that|it)\\b)|,? so |, but |; )', s)
        子們 = [片[0]]
        for i in range(1, len(片), 2):
            if 'and' in 片[i] and (not re.search(f'\\b(?:{動RX}|has|have|had|is|are|was|were)\\b|\\d', 子們[-1])):
                子們[-1] += 片[i] + 片[i + 1]
            else:
                子們.append(片[i + 1])
        for 子 in 子們:
            子 = re.sub('(?i)^(?:if|then|after that|later|finally|next|also|on the way|after the party|by evening|by lunchtime|in the evening|however|at checkout),? ', '', 子.strip()).strip()
            子 = re.sub('(?i)^(?:at|on|in|during|by) (?:the|her|his|its|a) (?:first|second|third|fourth|fifth|next|last|certain) [a-z]+,? ', '', 子)
            子 = re.sub('(?i)^(?:the )?(?:next|following|previous) (?:day|week|month|year),? ', '', 子)
            子 = re.sub('(?i)\\b(?:has|had) saved(?: up)?\\b', 'had', 子)
            子 = re.sub('(?i)\\ba (?:bouquet|bag|box|jar|pile|basket|collection) of (?=\\d)', '', 子)
            子 = re.sub('(?i)\\b(\\d+) dozen\\b', lambda mm: str(int(mm.group(1)) * 12), 子)
            期數 = 1
            mp = re.match('(?i)(?:during|for|in|over) the next (\\d+) [a-z]+,? (.+?)(?: each time| every time| each [a-z]+)$', 子)
            if mp:
                期數 = int(mp.group(1))
                子 = mp.group(2)
                用 += 1
            ns = _數們(子)
            m = re.fullmatch('(?i)(?:if )?each ([a-z]+(?: [a-z]+){0,3}) (?:costs?|is|was) (\\d+(?:\\.\\d+)?)(?: each)?(?:,? and each [a-z]+(?: [a-z]+){0,3} (?:costs?|is|was) (\\d+(?:\\.\\d+)?))?', 子) or re.fullmatch('(?i)(?:if )?(?:the )?([a-z]+(?: [a-z]+)?) costs? (\\d+(?:\\.\\d+)?) each', 子)
            m = m or re.fullmatch('(?i)(?:the |a )?[a-z]+(?: [a-z]+){0,3} (?:sells|sold|offers) ([a-z]+(?: [a-z]+)?) (?:for|at) (\\d+(?:\\.\\d+)?)(?: each| apiece)?', 子)
            if m and 錢:
                價.setdefault(_頭(m.group(1)), _F(m.group(2)))
                用 += 1 + (1 if m.lastindex and m.lastindex >= 3 and m.group(3) else 0)
                continue
            m = re.fullmatch(f'(?i)(?:{_名RX}|he|she|they|it|the [a-z]+) (?:has|had|have|is left with|was left with|ends up with|ended up with) (\\d+(?:\\.\\d+)?)(?: [a-z]+)*? (?:left|remaining|left over)(?: by [a-z ]+| at the end[a-z ]*)?', 子)
            if m and 帳 is not None:
                用 += 1
                補[i].append(('終', sp.Rational(m.group(1))))
                continue
            m = re.fullmatch('(?i)(?:in [a-z ]+, )?(\\d+) ([a-z]+) (?:have|has|had|own|brought) (\\d+) ([a-z]+(?: [a-z]+)?) each', 子)
            if m and 帳 is None:
                if 物 and (not _同物(m.group(4), 物)):
                    return _拒('起點的物不是所問')
                帳 = sp.Integer(int(m.group(1)) * int(m.group(3)))
                用 += 2
                補[i].append(('起', 帳))
                continue
            m = re.fullmatch(f"(?i)(?:there (?:were|are|was) |(?:{_名RX}|he|she|they|it|(?:the|a|an) [a-z]+(?: [a-z]+)?|.+? and {_名RX})(?: (?:neatly|initially|originally|first|already))? (?:had|has|have|held|holds|contained|contains|saved|started with|starts with|start with|brought|collected|baked|made|bought|picked|got|arranges|arranged|placed|put|puts|filled|stocked|stacked)(?: a total of| neatly| initially| originally)? )(\\d+(?:\\.\\d+)?|some|a number of|a few)(?: ([a-z]+(?: [a-z]+){{0,3}}?))?(?: (?:in|on|at|to|with|for|into) [a-z0-9' ]+)?", 子)
            if m and 帳 is None:
                if not 錢 and 物 and m.group(2) and (not _同物(m.group(2), 物)):
                    return _拒('起點的物不是所問')
                if m.group(1).isdigit() or re.fullmatch('\\d+\\.\\d+', m.group(1)):
                    帳 = sp.Integer(0) + sp.Rational(str(m.group(1)))
                    用 += 1
                else:
                    帳 = x
                    未知 += 1
                ms = re.match(f'({_名RX})\\b', 子)
                帳主 = ms.group(1).lower() if ms and ms.group(1).lower() not in _停名 else '容器'
                if re.match('(?i)(?:he|she|they)\\b', 子):
                    帳主 = '代'
                mz = re.match(f'(?i)(?:the|a|an) [a-z]+|{_名RX}|he|she|they', 子)
                主片 = mz.group(0) if mz else None
                補[i].append(('起', 帳))
                continue
            m = re.fullmatch(f"(?i)(?:((?:{_名RX})'s [a-z]+|his [a-z]+|her [a-z]+|{_名RX}) )?(?:gave|gives|handed|sent) (him|her|them|{_名RX}) (?:another |an extra )?(\\d+(?:\\.\\d+)?)(?: (?!times\\b|than\\b|as\\b)[a-z]+)*", 子)
            if m and m.group(1) and (m.group(1).lower() in ('he', 'she', 'they', 帳主 or '', 主 or '')):
                if m.group(2).lower() in ('him', 'her', 'them') and len(人名們) <= 1:
                    return _拒('受方代名詞沒有前指：' + 子)
                m = None
            if m and (m.group(2).lower() in ('him', 'her', 'them') or m.group(2).lower() == 主):
                m = re.match('.*?(\\d+(?:\\.\\d+)?)', 子)
                帳 = (帳 if 帳 is not None else sp.Integer(0)) + sp.Rational(m.group(1))
                用 += 1
                上額['gave'] = sp.Rational(m.group(1))
                補[i].append(('入', sp.Rational(m.group(1))))
                continue
            mp2 = re.fullmatch(f'(?i)(a certain number|some|a number|\\d+(?: more)?)(?: of)? ([a-z]+(?: [a-z]+)?) (?:had been|have been|has been|were|was|got) ({動RX})', 子)
            me = re.match('(?i)(\\d+(?:/\\d+)?(?:\\.\\d+)?) times (?:that|it|that amount)\\b', 子)
            mf = re.fullmatch(f'(?i)(\\d+/\\d+|\\d+(?:\\.\\d+)?%) (?:times )?(?:of )?(?:the|them|these|those|her|his)(?: [a-z]+)*? (?:were|was|had been|have been|got) ({動RX})', 子)
            if mf and 帳 is not None:
                w = mf.group(1)
                f = sp.Rational(w[:-1]) / 100 if w.endswith('%') else sp.Rational(w)
                v, 出 = (f * 帳, bool(re.fullmatch(_減動, mf.group(2).lower())))
                帳, 用 = (帳 - v if 出 else 帳 + v, 用 + 1)
                補[i].append(('出' if 出 else '入', v))
                continue
            if mp2:
                動 = mp2.group(3).lower()
                量文 = mp2.group(1) + ' ' + mp2.group(2)
            elif me and 上額:
                動 = list(上額)[-1]
                量文 = me.group(0)
            else:
                m = re.fullmatch(f'(?i)(?:(?:{_名RX}|he|she|they|it|(?:the|their|his|her) [a-z]+|\\d+ (?:new |more )?(?:people|students|passengers|kids|children|members)(?: more)?)(?: (?:also|then|only|accidentally|immediately))? )?({動RX})(?: (?:him|her|them))?(?: (.+))?', 子)
                if not m:
                    if ns:
                        return _拒('子句讀不懂：' + 子)
                    continue
                動, 量文 = (m.group(1).lower(), m.group(2) or '')
                主詞 = 子[:m.start(1)].strip()
                if 主詞 and (not re.fullmatch('(?i)(?:he|she|they|it)(?: (?:also|then|only|accidentally|immediately))?|\\d+ .*', 主詞)):
                    名 = re.match(f'({_名RX})', 主詞)
                    if 帳主 is None and 主:
                        帳主 = 主
                    if 帳主 == '容器':
                        if not (名 and re.fullmatch('took|takes|ate|eats|borrowed|removed|removes|picked|spent|spends|used|uses', 動)):
                            if not re.fullmatch('(?i)(?:the|a|an) [a-z]+', 主詞):
                                return _拒('容器帳的別人動作：' + 子)
                    elif not (名 and 名.group(1).lower() == 帳主):
                        return _拒('別人的動作：' + 子)
                mn = re.match('(\\d+) (?:new |more )?(?:people|students|passengers|kids|children|members)', 子)
                if mn:
                    量文 = mn.group(1) + ' ' + 量文
            加 = bool(re.fullmatch(_加動, 動)) and (not re.fullmatch(_減動, 動))
            if 動 in ('bought', 'buys') and 錢:
                加 = False
            倍 = 1
            mr = re.fullmatch('(?i)(?:(?:her|his|their) )?([a-z]+) and ([a-z]+) (.+) each', 量文)
            if mr:
                倍 = 2
                量文 = mr.group(3)
            量文 = re.sub('(?i)^the remaining ', '', 量文)
            量文 = re.sub('(?i)\\s+the (?:week|day|month|year|next day) after(?: that)?$|\\s+(?:the next|that) (?:week|day|month|year)$', '', 量文)
            量文 = re.sub('(?i)\\s+(?:out|away|off|back|up|down|over|in)$', '', 量文)
            amt = _額(量文, 帳, 上額, 價, 錢, 物, x)
            if amt is None:
                return _拒('量讀不懂：' + 子)
            v, n, 未 = amt
            v = v * 倍 * 期數
            if 帳 is None:
                帳 = sp.Integer(0)
            帳 = 帳 + (v if 加 else -v)
            用 += n
            未知 += 未
            上額[動] = v
            補[i].append(('入' if 加 else '出', v))
    if 帳 is None or not any(補):
        return _拒('沒有帳')
    if os.environ.get('單帳問主', '1') not in ('0', 'false', 'False') and 主 and (主 not in ('he', 'she', 'they', 'it')) and (not 主.startswith('the ')) and (帳主 not in (None, '代')) and (主 != 帳主):
        return _拒(f'問的人 {主} 不是帳主 {帳主}')
    if 用 != len(_數們(' '.join(陳) + ' ' + 問)) - len(_數們(問)) or _數們(問):
        return _拒(f'數字沒吃完 {用}')
    if 未知 > 1:
        return _拒('未知太多')
    名 = 帳主 if 帳主 not in (None, '代', '容器') else next(iter(人名們)).lower() if len(人名們) == 1 else None
    mc = re.search('(?i)\\b(?:in|on|at) (the [a-z]+(?: [a-z]+)?)\\??$', 問)
    S = 名 or ('the ' + mc.group(1).split()[-1] if 帳主 in ('容器', None) and mc else None) or (主片 if 主片 and 主片.lower() != 'there' else None)
    if not S:
        return _拒('補讀：帳主說不出')
    S = S[:1].upper() + S[1:]
    s小 = S if re.match(f'{_名RX}$', S) and (not S.lower().startswith(('the ', 'a '))) else S.lower()
    X = 'dollars' if 錢 else qm.group(1) if qm else ''
    標問 = f'How much money does {s小} have left?' if 錢 else f'How many {X} does {s小} have left?'
    import 概念詞
    if re.search(f"(?i)\\b{概念詞.正規('起點')}\\b", 問):
        標問 = f'How many {X} did {s小} have at first?' if not 錢 else f'How much money did {s小} have at first?'
    r = None
    依賴 = any((not 筆 and _數們(正(s0)) for s0, 筆 in zip(陳原, 補)))
    試們 = ((False, False), (False, True), (True, False), (True, True))[2 * 依賴:]
    for 全改, 用標問 in 試們:
        新, 改 = ([], [])
        for s0, 讀到, 筆 in zip(陳原, 交, 補):
            if 讀到 and (not 全改):
                新.append(s0.strip().rstrip('.') + '.')
                continue
            行 = [_標準句47(種, v, S, X, x) for 種, v in 筆]
            if None in 行:
                return _拒('補讀改寫不了：' + s0)
            if 行 and os.environ.get('讀英文三十三物名') not in ('0', 'false', 'False') and any((not re.search(f'(?i)\\b{re.escape(w)}\\b', s0) for w in X.split()[:-1])):
                return _拒(f'補讀：原句沒有所求物的修飾（{X}）：' + s0)
            新 += 行
            改.append(f"補讀：{s0.strip()} → {' '.join(行) or '（量已併進別句）'}")
        題2 = ' '.join(新) + ' ' + (標問 if 用標問 else 問原.strip())
        r = _ER._解0(題2)
        if r.get('status') == 'ok':
            return dict(r, 過程=['短句：一本帳（A1四十七 只補讀讀帳本讀不出的句，整題交回讀帳本）'] + 改 + [f'交回：{題2}'] + list(r.get('過程', [])))
    return _拒('交回讀帳本沒答：' + str(r.get('拒因')))

def _標準句47(種, v, S, X, x):
    if v == x:
        n = 'some'
    elif getattr(v, 'free_symbols', None):
        return None
    else:
        f = Fraction(str(v))
        n = str(f.numerator) if f.denominator == 1 else str(float(f)) if 100 % f.denominator == 0 else str(f)
    動 = {'起': 'had', '入': 'got', '出': 'lost', '終': 'has'}[種]
    return f'{S} {動} {n} {X}'.rstrip() + (' left.' if 種 == '終' else '.')

def _同物(a, b):
    a, b = (_頭(a) or a, _頭(b) or b)
    if a == b or a.split()[-1] == b.split()[-1] or _單(a.split()[0]) == b.split()[-1]:
        return True
    try:
        A42 = _A46()._A42()
        return bool(A42._同快查(a.split()[-1], b.split()[-1]))
    except Exception:
        return False

def _額(t, 帳, 上額, 價, 錢, 物, x):
    import sympy as sp
    t = t.strip()
    m = re.fullmatch('(?i)(\\d+|an?) ([a-z]+(?: [a-z]+){0,3}?)(?:,? (?:each of which|which each|that each|each|that|which) (?:costs?|was|were|is) |,? (?:for|at) )(\\d+(?:\\.\\d+)?)(?: each| apiece)?', t)
    if m and 錢:
        n = 1 if m.group(1).lower() in ('a', 'an') else int(m.group(1))
        if n > 1 and (not re.search('(?i)\\beach|apiece\\b', t)):
            return None
        return (n * sp.Rational(m.group(3)), 2 if m.group(1)[0].isdigit() else 1, 0)
    m = re.fullmatch('(?i)(\\d+(?:/\\d+)?(?:\\.\\d+)?) times as much(?: money)? as ([A-Z][a-z]+)', t)
    if m and 上額:
        return (sp.Rational(m.group(1)) * list(上額.values())[-1], 1, 0)
    t = re.sub('(?i)\\s+(?:to|for|from|at|on|in|into|with|during|while|because|so|buying|to buy)\\b.*$', '', t) if not re.match('(?i)\\d+(?:\\.\\d+)? on ', t) else t
    m = re.fullmatch('(?i)(?:another |an extra |a further )?(\\d+(?:\\.\\d+)?)(?: more)?(?: ([a-z]+(?: [a-z]+){0,3}))?', t)
    if m:
        if 物 and m.group(2) and (not 錢) and (not _同物(m.group(2), 物)) and (not re.match('(?i)of (?:them|it)', m.group(2))):
            if not re.fullmatch('(?:people|person|passengers?|students?|kids?|children|pieces?|cups?|loads?)', m.group(2).split()[0]):
                return None
        n = sp.Rational(m.group(1))
        if 錢 and m.group(2) and 價:
            k = _頭(m.group(2))
            if k in 價:
                return (n * sp.Rational(str(價[k])), 1, 0)
            return None
        return (n, 1, 0)
    ps = re.findall('(\\d+(?:\\.\\d+)?) on [a-z]+(?: [a-z]+)?', t)
    if ps and re.fullmatch('(?:\\d+(?:\\.\\d+)? on [a-z]+(?: [a-z]+)?(?:,? and |, )?)+', t):
        return (sum((sp.Rational(p) for p in ps)), len(ps), 0)
    m = re.fullmatch('(?i)(\\d+(?:/\\d+)?(?:\\.\\d+)?) times (?:that|that amount|that number|what (?:he|she|they) [a-z]+|as much(?: money)? as (?:he|she|they) [a-z]+)', t)
    if m:
        動 = re.search('(?:what|as) (?:\\w+ )*?(?:he|she|they) ([a-z]+)$', t)
        base = 上額.get(動.group(1)) if 動 else list(上額.values())[-1] if 上額 else None
        if base is None:
            return None
        return (sp.Rational(m.group(1)) * base, 1, 0)
    m = re.fullmatch('(?i)(\\d+/\\d+|\\d+(?:\\.\\d+)?%) (?:times )?(?:of )?(?:them|it|her [a-z]+|his [a-z]+|the [a-z]+|what (?:was|is) left|the rest|the remaining(?: [a-z]+)?)', t)
    if m and 帳 is not None:
        w = m.group(1)
        f = sp.Rational(w[:-1]) / 100 if w.endswith('%') else sp.Rational(w)
        return (f * 帳, 1, 0)
    m = re.fullmatch('(?i)(\\d+/\\d+)(?: times)?', t)
    if m and 帳 is not None:
        return (sp.Rational(m.group(1)) * 帳, 1, 0)
    m = re.fullmatch("(?i)(\\d+(?:/\\d+)?) times (?:the amount|what|the number(?: of [a-z]+)?) (?:that )?(?:she|he|they|it) (?:already )?(?:had|has|have)(?: [a-z0-9' ]+)?", t)
    if m and 帳 is not None:
        return (sp.Rational(m.group(1)) * 帳, 1, 0)
    if re.fullmatch('(?i)(?:the rest|the remaining(?: [a-z]+)?|all of (?:them|it)|everything)', t) and 帳 is not None:
        return (帳, 0, 0)
    if 錢 and 價:
        W = '[a-z]+(?: of [a-z]+(?: (?!and\\b)[a-z]+)?| (?!and\\b)[a-z]+)?'
        items = re.findall(f'(\\d+) ({W})', t)
        if items and re.fullmatch(f'(?:\\d+ {W}(?:,? and |, )?)+', t):
            tot = 0
            for n, w in items:
                k = _頭(w.split(' of ')[-1]) if ' of ' in w else _頭(w)
                k2 = _頭(w.split(' of ')[0]) if ' of ' in w else None
                if k in 價:
                    tot += int(n) * sp.Rational(str(價[k])) if False else int(n) * sp.Rational(str(價[k]))
                elif k2 and k2 in 價:
                    tot += int(n) * sp.Rational(str(價[k2]))
                else:
                    return None
            return (tot, len(items), 0)
    return None
_人詞 = '(?:people|persons?|friends?|kids?|children|students?|daughters?|sons?|nephews?|nieces?|guests?|members?|brothers?|sisters?|cousins?|players?|workers?)'
_我48 = 'A1線第四十八任'

def 全關48():
    return '--不要A1四十八樣板' in sys.argv or os.environ.get('A1四十八') == '0'
_序48 = {'half': 2, 'halve': 2, 'third': 3, 'fourth': 4, 'quarter': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10, 'twelfth': 12}
_月48 = {'january': 31, 'february': 28, 'march': 31, 'april': 30, 'may': 31, 'june': 30, 'july': 31, 'august': 31, 'september': 30, 'october': 31, 'november': 30, 'december': 31}
_週48 = '(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)s?'
_不規則48 = {'gave': 'give', 'broke': 'break', 'ate': 'eat', 'took': 'take', 'sold': 'sell', 'lost': 'lose', 'found': 'find', 'threw': 'throw', 'spent': 'spend', 'drank': 'drink', 'made': 'make', 'got': 'get', 'read': 'read', 'saw': 'see', 'bought': 'buy', 'kept': 'keep', 'lent': 'lend', 'won': 'win', 'paid': 'pay', 'drew': 'draw', 'wrote': 'write'}

def 正48(q):
    t = q.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    t = re.sub('\\s+', ' ', t).strip()
    t = re.sub('\\b(Mr|Mrs|Ms|Dr)\\. (?=[A-Z])', '\\1 ', t)
    t = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', t)
    t = re.sub('\\$\\s?(\\d)', '\\1', t)
    t = re.sub('(?i)\\bone and (?:a )?half\\b', '1.5', t)
    t = _詞轉數(t)
    t = re.sub('(?i)\\b(\\d+) dozen\\b', lambda m: str(int(m.group(1)) * 12), t)
    t = re.sub('(?i)\\ba dozen\\b', '12', t)
    t = re.sub(f"(?i)\\b(a|an|one|{'|'.join((k for k in _個 if k != 'one'))})[- ](?=(?:thirds?|fourths?|quarters?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?|twelfths?)\\b)", lambda m: m.group(0) if m.group(1).lower() in ('a', 'an', 'one') else f'{_個[m.group(1).lower()]} ', t)
    t = re.sub('(?i)\\b(a|an|one|\\d+)[- ](half|halves|thirds?|fourths?|quarters?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?|twelfths?)\\b', lambda m: f"{(1 if m.group(1).lower() in ('a', 'an', 'one') else m.group(1))}/{_序48[m.group(2).lower()[:-1] if m.group(2).lower().endswith('s') else m.group(2).lower()]}", t)
    t = re.sub('(?i)\\bhalf\\b', '1/2', t)
    t = re.sub('(?i)(\\d+(?:\\.\\d+)?) ?(?:percent|per cent)\\b', '\\1%', t)
    return t

def _幹(w):
    w = w.lower().strip('.,?!\'"')
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if w.endswith(('ches', 'shes', 'xes', 'sses')):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        return w[:-1]
    return w

def _詞們(s):
    return [_幹(x) for x in re.findall("[A-Za-z][A-Za-z\\-']*", s)]

def _動幹(w):
    w = w.lower()
    if w in _不規則48:
        return _不規則48[w]
    for suf in ('ed', 'es', 's', 'ing'):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[:-len(suf)]
            break
    if len(w) >= 4 and w[-1] == w[-2] and (w[-1] not in 'ls'):
        w = w[:-1]
    return w

def _數48(s):
    return [_F(x) for x in _數們(s)]

def _問48(t):
    s = [x.strip() for x in 題文正規.切句(t, '舊前瞻大寫數') if x.strip()]
    if len(s) < 2:
        return None
    q = s[-1]
    if not (q.endswith('?') or re.match('(?i)(?:how|what|find|calculate|determine|compute)\\b', q)):
        return None
    陳 = s[:-1]
    m = re.match('(?i)(?:if|given that|assuming) (.+?), ((?:how|what|find|calculate|determine)\\b.+)', q)
    if m:
        陳 = 陳 + [m.group(1)]
        q = m.group(2)
    return (陳, q)

def _整(v):
    return v > 0 and v.denominator == 1
_停48 = {'the', 'a', 'an', 'of', 'his', 'her', 'their', 'its', 'between', 'in', 'on', 'with', 'and', 'into', 'at', 'so', 'that', 'for', 'by', 'to', 'while', 'during', 'when', 'if', 'there', 'is', 'are', 'was', 'were', 'share', 'split', 'divide', 'shared', 'divided', 'who', 'which', 'whose'}

def _兩方48(句, 比位):
    m = re.search("(?i)\\bratio of (?:the )?([a-z][\\w\\-']*(?: [a-z][\\w\\-']*)?) to (?:the )?([a-z][\\w\\-']*(?: [a-z][\\w\\-']*)?)\\b", 句)
    if m:
        q = [w for w in m.group(2).split() if w.lower() not in _停48]
        p = [w for w in m.group(1).split() if w.lower() not in _停48]
        return (' '.join(p), ' '.join(q)) if p and q else None
    左 = 句[:比位]
    i = 左.rfind(' and ')
    if i < 0:
        return None
    前 = 左[:i].split()
    後 = 左[i + 5:].split()
    if not 前 or not 後:
        return None
    if 後[0][:1].isupper():
        q = []
        for w in 後:
            if w[:1].isupper():
                q.append(w.strip(",'"))
            else:
                break
    else:
        q = []
        for w in 後:
            if w.lower() in _停48 or w.lower().endswith('ed') or re.match('\\d', w):
                break
            q.append(w.strip(','))
            if len(q) == 2:
                break
    if 前[-1][:1].isupper():
        p = [前[-1].strip(',')]
    else:
        p = []
        for w in reversed(前):
            if w.lower() in _停48 or w.lower().endswith('ed') or re.match('\\d', w) or w[:1].isupper():
                break
            p.insert(0, w.strip(','))
            if len(p) == 2:
                break
    if not p or not q:
        return None
    return (' '.join(p), ' '.join(q))

def 比例分配(q):
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = ' '.join(陳) + ' ' + 問
    rs = list(re.finditer('(?<![\\d:./])(\\d+):(\\d+)(?![\\d:])', 全))
    if len(rs) != 1:
        return _拒('比例不是恰一個')
    a, b = (_F(rs[0].group(1)), _F(rs[0].group(2)))
    比句 = next((s for s in 陳 + [問] if rs[0].group(0) in s), None)
    if 比句 is None:
        return None
    方 = _兩方48(比句, 比句.find(rs[0].group(0)))
    份數 = None
    if 方 is None:
        mp = re.search('(?i)\\binto (2) (?:sections|pieces|parts|segments|portions|groups|lengths)\\b', 比句)
        if not mp:
            return _拒('比例兩方讀不出')
        份數 = 2
    else:
        P, Q = 方
        wp, wq = (set(_詞們(P)), set(_詞們(Q)))
        kp, kq = (wp - wq, wq - wp)
        if not kp or not kq:
            return _拒('兩方分不開')
    其他 = []
    for m in re.finditer('(?<![\\w./:])(\\d+(?:\\.\\d+)?)(?![\\w/:])', 全):
        if rs[0].start() <= m.start() < rs[0].end():
            continue
        if 份數 and m.group(1) == '2' and re.match(' (?:sections|pieces|parts|segments|portions|groups|lengths)\\b', 全[m.end():]):
            continue
        其他.append(m)
    if len(其他) != 1 or re.search('(?i)\\btimes\\b|%|\\d/\\d|\\btwice\\b|\\bdouble\\b|\\bdonat|\\bgave\\b|\\bsold\\b|\\blost\\b', 全):
        return _拒('比例題數字不合')
    m = 其他[0]
    N = _F(m.group(1))
    後詞 = set(_詞們(' '.join(re.split('[.?!,;]', 全[m.end():])[0].split()[:3])))
    所在 = next((s for s in 陳 + [問] if m.group(0) in s and 全.find(s) <= m.start() < 全.find(s) + len(s) + 1))
    角 = '總'
    差每 = None
    if 方 and os.environ.get('A1五十九') != '0':
        m差 = re.search(f'(?<![\\w.]){re.escape(m.group(1))} (more|fewer|less) ([^.?!,]+?) than ([^.?!,]+)', 所在)
        if m差:
            前, 後 = (set(_詞們(m差.group(2))), set(_詞們(m差.group(3))))
            if 前 & kp and 後 & kq and (not 前 & kq) and (not 後 & kp):
                大 = 'P' if m差.group(1) == 'more' else 'Q'
            elif 前 & kq and 後 & kp and (not 前 & kp) and (not 後 & kq):
                大 = 'Q' if m差.group(1) == 'more' else 'P'
            else:
                return _拒('比例差句的兩方對不上')
            if 大 == 'P' and a <= b or (大 == 'Q' and b <= a):
                return _拒('差的方向跟比例對不上')
            差每 = N / abs(a - b)
    if 方:
        if 差每 is not None:
            角 = '差'
        elif 後詞 & kp and (not 後詞 & kq):
            角 = 'P'
        elif 後詞 & kq and (not 後詞 & kp):
            角 = 'Q'
        else:
            句詞 = set(_詞們(所在)) | {w.lower() for w in re.findall('[A-Z][a-z]+', 所在)}
            if 所在 is not 比句 and (句詞 & kp or 句詞 & kq):
                return _拒('總量句點名了一方')
            if not re.search('(?i)\\b(?:total|in all|altogether|contains?|holds?|there (?:are|were|is)|of)\\b', 所在):
                return _拒('總量說法不明')
            物 = [w for w in _詞們(' '.join(全[m.end():].split()[:2])) if w not in _停48]
            if 物 and (not re.search('(?i)\\btotal\\b', 所在)) and (物[0] not in set(_詞們(比句)) | set(_詞們(問))):
                return _拒('總量的物對不上')
            共48 = (wp & wq) - _停48
            if os.environ.get('A1五十五') != '0' and 物 and 共48 and (物[0] not in 共48) and (物[0] not in {'total', 'all', 'altogether', 'them', 'item', 'thing', 'in'}):
                return _拒('總量的物不是比例那一類')
        份 = {'P': a, 'Q': b}
        if 角 == '差':
            每 = 差每
        elif 角 == '總':
            每 = N / (a + b)
        else:
            每 = N / 份[角]
        值 = {'P': a * 每, 'Q': b * 每}
        qw = set(_詞們(問)) | {w.lower() for w in re.findall('[A-Z][a-z]+', 問)}
        qs = 問.lower()
        hp, hq = (qw & kp, qw & kq)
        步 = [f'短句：{P}:{Q}＝{a}:{b}', f"{('總量' if 角 == '總' else P if 角 == 'P' else Q)}＝{N}", f'每份＝{每}']
        if re.search('\\b(?:more|exceed|exceeds|difference|surpass|larger than|greater than)\\b', qs) and hp and hq:
            ip = min((qs.find(w) for w in hp if qs.find(w) >= 0)) if any((qs.find(w) >= 0 for w in hp)) else 99
            iq = min((qs.find(w) for w in hq if qs.find(w) >= 0)) if any((qs.find(w) >= 0 for w in hq)) else 99
            v = 值['P'] - 值['Q'] if ip < iq else 值['Q'] - 值['P']
            if 'difference' in qs:
                v = abs(v)
            if v <= 0:
                return _拒('差為負')
            return _ok(v, 步 + [f'所求：差＝{v}'])
        if hp and (not hq) and (角 != 'P'):
            return _ok(值['P'], 步 + [f"所求：{P}＝{a}×{每}＝{值['P']}"])
        if hq and (not hp) and (角 != 'Q'):
            return _ok(值['Q'], 步 + [f"所求：{Q}＝{b}×{每}＝{值['Q']}"])
        return _拒('比例問句不合')
    if not re.search('(?i)\\b(?:of|a|an) \\d+(?:\\.\\d+)? ?(?:cm|centimeters?|inch|inches|meters?|feet|foot|yards?|m|mm|km|miles?)\\b|\\b\\d+(?:\\.\\d+)?[- ](?:cm|centimeter|inch|meter|foot|yard)\\b', 比句):
        return _拒('無名兩段 總量不是長度')
    每 = N / (a + b)
    qs = 問.lower()
    if re.search('\\b(?:larger|longer|bigger|greater)\\b', qs):
        v = max(a, b) * 每
    elif re.search('\\b(?:smaller|shorter)\\b', qs):
        v = min(a, b) * 每
    else:
        return _拒('問句不是較大／較小')
    return _ok(v, [f'短句：{N} 分成 {a}:{b}', f'每份＝{每}', f'所求＝{v}'])
_減48 = 'gave|give|gives|donated|donates|handed|hands|paid|pays|spent|spends|sold|sells|lost|loses|drops|dropped|misplaced|ate|eats|took|takes|grabbed|grabs|picked up|picks up|removed|removes|peeled off|melted|cleared|drank|drinks|threw|used|uses|bought|buys|claimed|claims|withdrew|gave away'
_加48 = 'added|adding|adds|received|receives|found|finds|earned|earns|got|gets|fell'
_分母49 = {'halves': 2, 'thirds': 3, 'quarters': 4, 'fourths': 4, 'fifths': 5, 'sixths': 6, 'sevenths': 7, 'eighths': 8, 'ninths': 9, 'tenths': 10}

def 殘句量詞(c):
    import os
    if os.environ.get('殘句量詞拒', '1') == '0':
        return False
    return bool(re.search('(?i)\\b(?:half|halves|thirds?|quarters?|fourths?|fifths?|twice|double|doubled|triple|tripled|thrice|times as (?:many|much)|percent)\\b|%', c))

def _帳鏈48(陳, 起=None):
    import sympy as sp
    x = sp.Symbol('x', positive=True)
    cur = x if 起 is None else 起
    終 = None
    步 = []
    上 = None
    陳 = [re.sub(f'(?i)\\b({_減48}|{_加48}) (?:one|an?) (?=[a-z]+ (?:to|for|from|with|away|back)\\b|[a-z]+$|[a-z]+,)', '\\1 1 ', s) for s in 陳]
    for s in 陳:
        if re.search(f'(?i)\\b(?:{_減48}|{_加48})\\b (?:away |off |out |up )?(?:some|several|a few|a number|part|a portion|more)\\b', s):
            return '中途有未知量（some）'
    數總 = len(_數們(' '.join(陳)))
    吃 = 0
    子們 = []
    for s in 陳:
        for c in re.split('(?i),? (?:and )?then (?!\\d+(?:\\.\\d+)? (?:extra|more|additional)\\b)|; |, and (?=(?:he|she|they|[A-Z][a-z]+) )|\\. ', s.rstrip('.')):
            if c.strip():
                子們.append(c.strip())
    for c in 子們:
        cl = c.lower()
        nums = _數們(c)
        mfin = re.search('(?i)\\b(?:has|had|have|having|ended up with|was left with|were left with|is left with)\\b(?: only)? (\\d+(?:\\.\\d+)?)\\b(?: [a-z]+)* ?(?:left|remaining|left over|remain)\\b|\\b(\\d+(?:\\.\\d+)?)(?: [a-z]+)? (?:left|remaining)\\b$', c)
        mlast = re.search(f'(?i)\\b(?:{_減48})\\b.*?\\bthe (?:last |final )?(\\d+)(?: [a-z]+)*? (?:that (?:were|was) left|that remained|left|remaining|still in [a-z ]+)\\b|\\b(?:{_減48})\\b.*?\\bthe last (\\d+)\\b', c)
        mlast1 = re.search(f'(?i)\\b(?:{_減48})\\b (?:up |down )?the last ([a-z]+)\\b(?! \\d)', c)
        if mlast1 and (not nums) and (not mlast1.group(1).lower().endswith('s')):
            if 終 is not None:
                return '終態不只一個'
            終 = sp.Eq(cur, 1)
            步.append(f'拿走最後 1 → {cur}＝1')
            continue
        m除 = re.search(f'(?i)\\b(\\d+(?:\\.\\d+)?) of (?:the|her|his|their) [a-z]+ and (?:{_減48}|removes|removed|deletes|deleted) them\\b', c)
        if m除 and len(nums) == 1:
            cur = cur - _F(m除.group(1))
            吃 += 1
            步.append(f'拿掉 {m除.group(1)} → {sp.simplify(cur)}')
            continue
        if mlast:
            k = _F(mlast.group(1) or mlast.group(2))
            if 終 is not None or len(nums) != 1:
                return '終態不只一個'
            終 = sp.Eq(cur, k)
            步.append(f'拿走最後 {k} → {cur}＝{k}')
            吃 += 1
            continue
        if mfin and (not re.search(f'(?i)\\b(?:{_減48}|{_加48})\\b', c)):
            k = _F(mfin.group(1) or mfin.group(2))
            if 終 is not None or len(nums) != 1:
                return '終態不只一個'
            終 = sp.Eq(cur, k)
            步.append(f'剩 {k} → {cur}＝{k}')
            吃 += 1
            continue
        mpv = re.match('(?i)^(?:after that,? |then,? |the next day,? |later,? )?(?:(\\d+/\\d+)|(\\d+(?:\\.\\d+)?)%) of (?:the |her |his |their |its )?(?:[a-z]+ ){0,4}?(?:were |was |got |had )?(wilted|exploded|erupted|died|broke|melted|spoiled|rotted|escaped|wandered off|flew away|ran away|disappeared)\\b(.*)$', c)
        if mpv:
            if _數們(mpv.group(4)):
                return f'讀不懂：{c}'
            f = _F(mpv.group(1)) if mpv.group(1) else _F(mpv.group(2)) / 100
            cur = cur * (1 - f)
            吃 += 1
            上 = None
            步.append(f'{mpv.group(3)} {f} → {sp.simplify(cur)}')
            continue
        mv = re.search(f'(?i)\\b({_減48}|{_加48})\\b(.*)$', c)
        if not mv:
            if nums:
                return f'讀不懂：{c}'
            if 殘句量詞(c):
                return f'量詞句讀不懂：{c}'
            continue
        動 = mv.group(1).lower()
        rest = mv.group(2)
        減 = re.fullmatch(_減48, 動, flags=re.I) is not None
        if 減 and os.environ.get('逐份受領舊帳守門', '1') != '0':
            from 英文讀解 import 逐份受領尾
            if 逐份受領尾(rest):
                return '逐份受領不能記成單筆流出'
        if 減 and re.search('(?i)\\b(?:bought|buys|paid|pays|spent|spends)\\b', 動) and re.search('\\d+/\\d+|%', rest):
            return '買東西用分數'
        if 動 in ('bought', 'buys') and (not re.search('(?i)\\bfor \\d', rest)):
            減 = False
        of餘 = re.search('(?i)^(?:of (?:the )?[a-z ]*?(?:still with (?:her|him|them)|she kept|he kept|remaining|left|that remained|she had left|he had left|she still had|he still had)),', c)
        mf = re.match('(?i)\\s*(?:away |off |up )?(?:(?:of )?(?:it|them|the [a-z]+|her [a-z]+|his [a-z]+|their [a-z]+|its [a-z]+) )?(?:(\\d+/\\d+)|(\\d+(?:\\.\\d+)?)%)(?: of)?\\b(?! that\\b| as\\b)(.*)$', rest)
        if mf:
            f = _F(mf.group(1)) if mf.group(1) else _F(mf.group(2)) / 100
            吃 += 1
            新 = cur * (1 - f) if 減 else cur * (1 + f)
            尾 = mf.group(3)
            if re.search('(?i)^\\s*(?:of )?(?:his|her|their|its|the) (?:original|initial|starting)\\b', 尾):
                初 = x if 起 is None else 起
                新 = cur - f * 初 if 減 else cur + f * 初
            mx = re.search('(?i)\\b(?:plus|and then|and|along with|with)\\b (\\d+(?:\\.\\d+)?) (?:extra|additional|more)\\b|\\b(\\d+(?:\\.\\d+)?) (?:more )?besides\\b|\\band (\\d+(?:\\.\\d+)?) more\\b', 尾)
            if mx:
                k = _F(next((g for g in mx.groups() if g)))
                新 = 新 - k if 減 else 新 + k
                吃 += 1
            elif _數們(尾):
                return f'分數步多數字：{c}'
            步.append(f"{動} {f}{('' if not mx else ' 再 ' + str(k))} → {sp.simplify(新)}")
            上 = None
            cur = 新
            continue
        mtw = re.match('(?i)\\s*(twice|double|triple|(\\d+) times) the (?:amount|number)(?: of [a-z]+)? (?:she|he|they|it) (?:already )?(?:had|has|have)\\b(.*)$', rest)
        if mtw and (not _數們(mtw.group(3))):
            K = {'twice': 2, 'double': 2, 'triple': 3}.get(mtw.group(1).lower()) or _F(mtw.group(2))
            if mtw.group(2):
                吃 += 1
            cur = cur - K * cur if 減 else cur + K * cur
            步.append(f'{動} {K} 倍目前量 → {sp.simplify(cur)}')
            continue
        mt = re.match('(?i)\\s*(?:away |off |up |another )?(?:1/2 that amount|1/2 that|1/2 as many)\\b(.*)$', rest)
        if mt and 上 is not None:
            k = 上 / 2
            吃 += 1
            cur = cur - k if 減 else cur + k
            步.append(f'{動} 前一筆的一半 {k} → {sp.simplify(cur)}')
            上 = k
            continue
        mas = None if 全關49() else re.match('(?i)\\s*(?:another |up |away |out )?(?:(twice|double|triple)|(\\d+(?:\\.\\d+)?(?:/\\d+)?) times) (?:as (?:many|much)(?: [a-z]+)?|that(?: amount| many| much| number)?)\\s*$', rest)
        if mas:
            if 上 is None and 步:
                return 'K 倍指回不明（前一步是分數步）'
            K = {'twice': 2, 'double': 2, 'triple': 3}.get((mas.group(1) or '').lower()) or _F(mas.group(2))
            if mas.group(2):
                吃 += 1
            k = K * (上 if 上 is not None else cur)
            cur = cur - k if 減 else cur + k
            步.append(f"{動} {K} 倍{('前一步' if 上 is not None else '目前量')} {sp.simplify(k)} → {sp.simplify(cur)}")
            上 = k
            continue
        if not 全關49() and re.search('(?i)\\b(?:times|twice|double|triple|as many|as much)\\b', rest):
            return f'倍數指回讀不懂：{c}'
        mk = re.match('(?i)\\s*(?:away |off |up |another |out )?(?:a [a-z ]+? for |[a-z ]*?for )?(\\d+(?:\\.\\d+)?)\\b(.*)$', rest)
        if mk and len(nums) == 1:
            k = _F(mk.group(1))
            cur = cur - k if 減 else cur + k
            吃 += 1
            上 = k
            步.append(f'{動} {k} → {sp.simplify(cur)}')
            continue
        if nums:
            return f'讀不懂：{c}'
    return (x, cur, 終, 步, 吃, 數總)

def 反推起點(q):
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    if not re.search('(?i)\\b(?:originally|at first|initially|to begin with|at the start|start(?:ed)? (?:out )?with|begin with|in the beginning|did (?:he|she|they|[A-Z][a-z]+) (?:receive|win|collect|bring|get|make|have)|were (?:there|in [a-z ]+) (?:originally|initially|at first))\\b', 問):
        return None
    if not re.match('(?i)how (?:many|much)\\b', 問) or _數們(問):
        return None
    r = _帳鏈48(陳)
    if isinstance(r, str):
        return _拒(r)
    x, cur, 終, 步, 吃, 數總 = r
    import sympy as sp
    if 終 is None or 吃 != 數總:
        return _拒(f'沒終態或數字沒吃完 {吃}≠{數總}')
    if cur == x:
        return _拒('沒有任何步驟')
    sol = sp.solve(終, x)
    if len(sol) != 1:
        return _拒('解不唯一')
    v = Fraction(str(sp.nsimplify(sol[0])))
    if v <= 0 or (v.denominator != 1 and '$' not in q):
        return _拒('解不合理')
    return _ok(v, ['短句：起點＝x'] + 步 + [f'所求：x＝{v}'])
_序號48 = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'final': None, 'last': None, 'next': '+1'}
_週序48 = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
_泛詞48 = {'she', 'he', 'they', 'it', 'did', 'does', 'do', 'done', 'time', 'number', 'amount', 'many', 'much', 'as', 'the', 'a', 'an', 'of', 'that', 'this', 'than', 'his', 'her', 'their', 'its', 'was', 'were', 'is', 'are', 'had', 'has', 'have', 'been', 'be', 'in', 'on', 'at', 'for', 'with', 'to', 'by', 'from', 'and', 'also', 'only', 'could', 'can', 'would', 'will', 'long', 'far', 'more', 'less', 'fewer', 'time', 'times', 'alone', 'spent', 'spend', 'spends', 'got', 'get', 'made', 'make', 'all', 'total', 'what', 'how', 'farther', 'further', 'higher', 'longer', 'as', 'same', 'there', 'then', 'when', 'while', 'it', 'them', 'him', 'doe', 'wa'}

def _序列標48(s, 前):
    sl = s.lower()
    週 = None
    mw = re.search('\\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday|morning|afternoon|evening|night)\\b', sl)
    if mw and (not re.search('\\b(?:than|as|of|from)\\b[^,]*\\b' + mw.group(1), sl)):
        週 = mw.group(1)
    elif re.search('\\bthe next day\\b|\\bthe following day\\b', sl) and 前 and (前['週'] in _週序48):
        週 = _週序48[(_週序48.index(前['週']) + 1) % 7]
    序 = None
    mo = re.search('\\b(first|second|third|fourth|fifth|sixth|seventh|next|final|last) (?:hour|day|week|month|year|lock|round|game|time|level|quarter|half)\\b', sl)
    md = re.search('\\bday #?(\\d+|one)\\b', sl)
    if mo and (not re.search('\\b(?:than|as|of|from)\\b[^,]*\\b' + mo.group(1) + ' ', sl)):
        k = _序號48[mo.group(1)]
        序 = (前['序'] + 1 if 前 and 前['序'] else None) if k == '+1' else k
    elif md:
        mds = [x for x in re.finditer('\\bday #?(\\d+|one)\\b', sl) if not re.search('\\b(?:from|than|as|of)\\b[^,]*$', sl[:x.start()])]
        if mds:
            序 = 1 if mds[-1].group(1) == 'one' else int(mds[-1].group(1))
    return (週, 序)

def 序列鏈(q):
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    t2 = re.sub('(?i)\\btwice\\b', '2 times', ' '.join(陳))
    t2 = re.sub('(?i)\\b(?:double|doubled|doubles)\\b', '2 times', t2)
    t2 = re.sub('(?i)\\b(?:triple|tripled|triples)\\b', '3 times', t2)
    t2 = re.sub('(?i)\\b(?:quadruple|quadrupled|quadruples)\\b', '4 times', t2)
    t2 = re.sub('(?i)\\bthree times\\b', '3 times', t2)
    if re.search('(?i)\\b(?:each|per|every|ratio|left|remain\\w*|daily|weekly|monthly|a day|a week|a month|a year|together|combined|in total|a total of|in all|altogether|both of them|both [a-z]+ (?:have|had|has)|they both|divides?|divided|split|equally|share[sd]?|dozen|now|wants?|needs?|plans?|enough|ago|old|age|years? old|in \\d+ years|tall|height|percent)\\b', t2) or '%' in t2:
        return None
    if re.search('(?i)\\b(?:gave|gives|give|donated|sold|sells|lost|loses|ate|eats|threw|dropped|misplaced|removed|knocked over|melted|took away|used|uses|saved|came|joined|received|bought|paid)\\b', t2):
        return None
    if re.search('(?i)\\b(?:rest|remainder|nickels?|dimes?|quarters?|pennies|penny|half-dollars?|cents?)\\b|\\$', t2 + ' ' + q):
        return None
    if re.match('(?i)^(?:[A-Z][a-z]+|an? [a-z]+|the [a-z]+) and (?:[A-Z][a-z]+|an? [a-z]+|the [a-z]+)\\b', 陳[0]):
        return _拒('兩人合併主詞（合計句）')
    if not re.match('(?i)(?:how (?:many|much|long|far)\\b|what (?:is|was) the total\\b)', 問):
        return None
    ql0 = re.sub('\\b(?:in|over|after|during) the (?:first |last |past )?\\d+ (?:days|hours|weeks|months|years)\\b', ' ', 問.lower())
    for u in re.findall('\\bin (feet|inches|hours|minutes|meters|yards|pounds|ounces|dollars|cents|kilograms|grams|miles|seconds)\\b', ql0):
        if re.search(f'(?i)\\b{u}\\b', t2):
            ql0 = ql0.replace('in ' + u, ' ')
    if os.environ.get('A1五十二') != '0' and re.search('\\b(?:additional|extra)\\b.*\\b(?:must|have to|has to)\\b', ql0):
        return None
    if _數們(ql0) or re.search('\\b(?:more|fewer|less|than|times|each|left|remain\\w*|after|before|split|per|average|percent|half|now|not|exceed\\w*|surpass\\w*|outnumber\\w*|difference|larger|smaller|bigger|older|younger|taller|shorter|in (?:feet|inches|hours|minutes|meters|yards|pounds|ounces|dollars|cents|kilograms|grams|miles|seconds))\\b', ql0):
        return None
    問名 = set(re.findall('\\b[A-Z][a-z]+\\b', 問)) - {'How', 'What', 'Find', 'Calculate', 'Determine', 'If', 'In', 'On'} - {w.capitalize() for w in _週序48}
    if 問名 - set(re.findall('\\b[A-Z][a-z]+\\b', ' '.join(陳))):
        return _拒('問句的人前文沒出現')
    標數 = 0
    mc = re.search('(?i)\\bfor (\\d+) (hours|days|weeks)\\b', t2)
    if mc:
        標數 = 1
    t3 = re.sub('(?i)\\bday (\\d+)\\b', lambda m: 'day #' + m.group(1), t2)
    段們 = []
    for s in 題文正規.切句(t3, '舊'):
        for c in re.split(',? and (?=(?:\\d|1/\\d|the |on |in |a |an |she |he |it |her |his |\\d+/\\d+ ))|, (?=(?:\\d|on |in |and |the next|then ))|; |,? (?:while|but|whereas) ', s.rstrip('.')):
            c = c.strip(' ,')
            if c:
                段們.append(c)
    項 = []
    用 = 標數
    _首 = re.match('([A-Z][a-z]+)\\b', 陳[0])
    首名 = _首.group(1) if _首 and _首.group(1) not in ('The', 'A', 'An', 'In', 'On', 'It', 'There', 'During', 'After', 'Before', 'When', 'If') else None
    for c in 段們:
        cl = c.lower()
        if mc and mc.group(0).lower() in cl and (len(_數們(c)) == 1) and (not re.search('\\btimes\\b', cl)):
            continue
        有倍 = re.search('(?i)(?<![\\w./#])(\\d+(?:\\.\\d+)?(?:/\\d+)?) times\\b(?= (?:as|more|less|that|the|his|her|their|what|longer|farther|further|higher|faster|bigger|larger)\\b)|(?<![\\w./#])(\\d+/\\d+)(?= (?:as|the|of|that|his|her|their)\\b)', c)
        nums = [x for x in _數們(re.sub('day #\\d+', 'day', c))]
        if not nums and (not 有倍):
            continue
        前 = 項[-1] if 項 else None
        週, 序 = _序列標48(c, 前)
        _非名 = {'He', 'She', 'They', 'It', 'The', 'On', 'In', 'Then', 'Finally', 'Also', 'When', 'During', 'After', 'Before', 'His', 'Her', 'Their', 'Its', 'A', 'An', 'By', 'For', 'At', 'This', 'That', 'Next', 'Day', 'And', 'But', 'Over', 'Starting'}
        頭 = re.sub('(?i)^(?:(?:on|in|during|by|for|finally|then|also|and|but|the next day|next|later),? (?:the )?(?:[a-z]+ )?(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|morning|afternoon|evening|day|hour|week|month|year|lock)?,? )+', '', c)
        名c = [w for w in re.findall('\\b[A-Z][a-z]+\\b', ' '.join(頭.split()[:2])) if w not in _非名 and w.lower() not in _週序48 and (w.lower() not in _月48)]
        主人 = 名c[0] if 名c else 前['主'] if 前 else 首名
        if 序 is None and 前 is not None and 前['序'] and re.search('(?i)\\bthe next\\b', c):
            序 = 前['序'] + 1
        D = Fraction(0)
        ref = None
        K = None
        if 有倍:
            K = _F(有倍.group(1) or 有倍.group(2))
            用 += 1
            後 = c[有倍.end():]
            前文 = c[:有倍.start()]
            md = re.search('(?i)(?<![\\w./])(\\d+(?:\\.\\d+)?) (?:[a-z]+ ){0,2}?(more|less|fewer|farther|longer|higher)(?: [a-z]+){0,3}? than\\s*$', 前文)
            if md:
                D = _F(md.group(1)) * (-1 if md.group(2).lower() in ('less', 'fewer') else 1)
                用 += 1
            mp = re.search('(?i)\\b(plus|minus) (\\d+(?:\\.\\d+)?)\\b', 後)
            if mp:
                D += _F(mp.group(2)) * (1 if mp.group(1).lower() == 'plus' else -1)
                用 += 1
            if len(nums) != 1 + (1 if md else 0) + (1 if mp else 0):
                return _拒(f'序列段數字多：{c}')
            ref = re.sub('(?i)\\b(?:plus|minus) \\d+(?:\\.\\d+)?(?: [a-z]+)*', '', 後)
        else:
            mr = re.search('(?i)(?<![\\w./])(\\d+(?:\\.\\d+)?) (?:[a-z]+ ){0,3}?(more|less|fewer)\\b(.*?)\\bthan\\b(.*)$', c)
            if mr and len(nums) == 1:
                D = _F(mr.group(1)) * (-1 if mr.group(2).lower() in ('less', 'fewer') else 1)
                用 += 1
                ref = mr.group(4)
                K = Fraction(1)
            elif re.search('(?i)\\bas (?:many|much|long|far)(?: [a-z]+)? as\\b', c) and len(nums) <= 1:
                ma = re.search('(?i)\\bas (?:many|much|long|far)(?: [a-z]+)? as\\b(.*)$', c)
                ref = ma.group(1)
                K = Fraction(1)
                mpd = re.search('(?i)\\bthe previous (\\d+) (?:days|hours|weeks)\\b', ref)
                if nums and (not (mpd and int(mpd.group(1)) == len(項))):
                    return _拒(f'比較段數字不合：{c}')
                if nums:
                    用 += 1
            elif len(nums) == 1:
                if re.search('(?i)\\b(?:than|as many|as much|as long|as far|fewer|less|times)\\b', c):
                    return _拒(f'比較段讀不懂：{c}')
                項.append({'值': _F(nums[0]), '週': 週, '序': 序 or (1 if not 項 else None), '序默': not 序 and (not 項), '詞': set(_詞們(c)) - _泛詞48, '文': c, '主': 主人})
                用 += 1
                continue
            else:
                return _拒(f'序列段讀不懂：{c}')
        rl = re.sub('\\bfor (?:the )?(?:(?:first|second|third|fourth|fifth|next|final|last) (?:hour|day|week|month|year|lock|round|game)|day #\\d+)\\b', '', (ref or '').lower())
        參名 = [w for w in re.findall('\\b[A-Z][a-z]+\\b', ref or '') if w not in _非名 and w.lower() not in _週序48 and (w.lower() not in _月48)]
        if re.search('\\b(?:number|amount) of [a-z]+ (?:in|on) (?:his|her|their|the) [a-z]+', rl):
            return _拒('指回的是存量（in his garden），不是前一段')
        if re.match('\\s*that\\b', rl) and 項:
            基 = 項[-1]['值']
        elif 參名:
            候 = [x for x in 項 if x['主'] in 參名]
            if len(候) != 1 or len(set(參名)) != 1:
                return _拒(f'指回的人不是恰一段：{c}')
            基 = 候[0]['值']
        elif re.search('\\btotal\\b', rl) and re.search('\\b(?:already|previous|so far|that week|before)\\b', rl):
            基 = sum((x['值'] for x in 項))
        elif re.search('\\bthat\\b|\\bthe day before\\b|\\bthe previous (?:day|week|hour|month|year)\\b|\\b(?:his|her|their|the) (?:[a-z]+ ){0,2}(?:rate|pace|speed)\\b(?! from)|^\\s*(?:the [a-z]+)?\\s*(?:for|on|in) (?:day|the)\\b', rl) and 項 and (not re.search('\\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|first|second|third|day #)\\b', rl)):
            基 = 項[-1]['值']
        else:
            mrw = re.search('\\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday|morning|afternoon|evening|night)\\b', rl)
            rw = mrw.group(1) if mrw else None
            mo = re.search('\\b(first|second|third|fourth|fifth)(?: [a-z]+)?\\b', rl)
            mdn = re.search('\\bday #(\\d+)\\b|\\bday (one)\\b', rl)
            候 = []
            if rw:
                候 = [x for x in 項 if x['週'] == rw]
            elif mdn:
                n = 1 if mdn.group(2) else int(mdn.group(1))
                用 += 0
                候 = [x for x in 項 if x['序'] == n]
            elif mo:
                候 = [x for x in 項 if x['序'] == _序號48[mo.group(1)]]
                if os.environ.get('A1六十五') != '0' and len(候) == 1 and 候[0].get('序默') and any((x is not 候[0] and re.search(f'\\b{mo.group(1)}\\b', x['文'].lower()) for x in 項)):
                    return _拒(f'指回序號落在預設序號段、別段也寫了 {mo.group(1)}：{c}')
            else:
                rt = set(_詞們(rl)) - _泛詞48
                if not rt:
                    if 項 and re.fullmatch('\\s*(?:as (?:many|much|long|far)(?: [a-z]+)?|the (?:[a-z]+ )?(?:miles|amount|number))?\\s*', rl):
                        候 = [項[-1]]
                else:
                    分 = [(len(rt & x['詞']), i) for i, x in enumerate(項)]
                    最 = max((s for s, _ in 分), default=0)
                    if 最 > 0 and sum((1 for s, _ in 分 if s == 最)) == 1:
                        cand = 項[next((i for s, i in 分 if s == 最))]
                        rtok = [w for w in _詞們(rl)]
                        ctok = _詞們(cand['文'])
                        衝 = False
                        for i in range(1, len(rtok)):
                            a, b = (rtok[i - 1], rtok[i])
                            if b in cand['詞'] and a not in cand['詞'] and (a not in _泛詞48):
                                if any((ctok[j] == b and ctok[j - 1] not in _泛詞48 and (ctok[j - 1] != a) for j in range(1, len(ctok)))):
                                    衝 = True
                        if not 衝:
                            候 = [cand]
            if len(候) != 1:
                return _拒(f'指回不唯一：{c}')
            基 = 候[0]['值']
        v = K * 基 + D
        if v <= 0:
            return _拒('段值不合理')
        mth = re.match('(?i)\\s*that(?: long| amount(?: of time)?| much| number| many| far)?\\b', ref or '')
        去 = mth.group(0) if mth else ref or ''
        項.append({'值': v, '週': 週, '序': 序, '詞': set(_詞們(c.replace(去, ' ') if 去.strip() else c)) - _泛詞48, '文': c, '主': 主人})
    if len(項) < 2:
        return None
    數 = len(_數們(t3.replace('#', '')))
    標 = len(re.findall('day #\\d+', t3))
    if 用 + 標 != 數:
        return _拒(f'序列：數字沒吃完 {用}+{標}≠{數}')
    ql = 問.lower()
    if len({x['主'] for x in 項 if x['主']}) <= 1:
        問名 = set()
    if 問名 and any((x['主'] is None for x in 項)):
        return _拒('問句點名人但有段沒有主人')
    if 問名:
        項問 = [x for x in 項 if x['主'] in 問名]
        if any((sum((1 for x in 項 if x['主'] == n)) != 1 for n in 問名)) and len(問名) > 1:
            return _拒('點名的人不是各一段')
    _試關 = os.environ.get('A48試關', '')
    if re.search('\\b(?:total|altogether|in all|combined|these activities|that week|in the (?:first )?\\d+ (?:days|hours|weeks)|over the \\d+ days|both)\\b', ql):
        if '合' in _試關:
            return None
        if 問名 and len({x['主'] for x in 項}) > 1:
            if len(問名) < 2:
                return _拒('合計只點名一人')
            v = sum((x['值'] for x in 項問))
            return _ok(v, ['短句：' + '；'.join((f"{x['主']} {x['值']}" for x in 項)), f"所求：{'＋'.join(sorted(問名))}＝{v}"])
        mn = re.search('\\b(?:the |first )(\\d+) (?:days|hours|weeks)\\b', ql)
        if mn and int(mn.group(1)) != len(項):
            return _拒('問的段數對不上')
        if mc and int(mc.group(1)) != len(項):
            return _拒('段數標籤對不上')
        v = sum((x['值'] for x in 項))
        return _ok(v, ['短句：' + '；'.join((f"{x['週'] or x['序'] or ''} {x['值']}" for x in 項)), f'所求：合計＝{v}'])
    mw = re.search('\\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday|morning|afternoon|evening|night)\\b', ql)
    mo = re.search('\\b(first|second|third|fourth|fifth)\\b', ql)
    if re.search('\\bstill\\b', ql):
        return _拒('問 still（狀態題）')
    if 問名 and len({x['主'] for x in 項}) > 1:
        候 = 項問 if len(問名) == 1 else []
    elif mw:
        候 = [x for x in 項 if x['週'] == mw.group(1)]
    elif mo:
        候 = [x for x in 項 if x['序'] == _序號48[mo.group(1)]]
    elif re.fullmatch('how (?:long|far|much|many)(?: [a-z]+)? (?:is|was) that\\?', ql):
        候 = [項[-1]]
    elif re.match('how many ', ql) and (not re.match('how many (?:minutes|hours|seconds|days|weeks|months|years|feet|inches|miles|meters|pounds|dollars)\\b', ql)):
        候 = []
    else:
        候 = []
        for mt in re.finditer('\\bthe ([a-z]+)\\b', ql):
            w = _幹(mt.group(1))
            if w in _泛詞48:
                continue
            含 = [x for x in 項 if w in x['詞']]
            if len(含) == 1:
                候 = 含
                break
    if len(候) != 1:
        return _拒('問句點名不唯一')
    路 = '人' if 問名 and len({x['主'] for x in 項}) > 1 else '週' if mw else '序' if mo else '那' if 候[0] is 項[-1] and ql.endswith('that?') else '多' if re.match('how many ', ql) and (not re.match('how many (?:minutes|hours|seconds|days|weeks|months|years|feet|inches|miles|meters|pounds|dollars)\\b', ql)) else '名'
    if 路 in _試關:
        return None
    v = 候[0]['值']
    return _ok(v, ['短句：' + '；'.join((f"{x['週'] or x['序'] or ''} {x['值']}" for x in 項)), f'所求＝{v}'])

def _日數48(片):
    import 英文樣板_使用者規則一 as U
    return U.星期天數(片)
族們48 = (('比例分配', 比例分配), ('反推起點', 反推起點), ('序列鏈', 序列鏈))
族們 = (('關係網通用', 關係網通用),)
觸發詞 = {'關係網通用': {'times', 'twice', 'thrice', 'half', 'than', 'older', 'younger', 'taller', 'shorter', 'heavier', 'longer', 'double', 'same', 'triple', 'quadruple', 'as many', 'as much', '%'}, '單帳流水': {'left', 'remain', 'remaining', 'now', 'still', 'at first', 'initially', 'originally', 'had been', 'altogether', 'in all'}, '總量分配': {'each', 'equally', 'need', 'make', 'fit', 'hold', 'holds', 'cover', 'using'}, '比例分配': {'ratio'}, '缺項補足': {'need', 'needs', 'want', 'wants', 'plan', 'plans', 'preparing', 'goal', 'aims', 'hopes'}, '分數加入': {'more', 'extra', 'additional'}, '百分比補集': {'%', 'percent'}, '留下平分': {'remaining', 'rest', 'leftover', 'remainder'}, '每期日量': {'every day', 'each day', 'daily', 'a day', 'per day', 'each evening', 'every evening', 'each morning', 'every morning', 'each night', 'every night'}, '時數單價': {'hour'}, '工時件數': {'hours', 'hour'}, '包內分數': {'each'}, '部分免費': {'free', 'no cost', 'no charge', 'complimentary'}, '同率比例': {'rate'}, '注到分數': {'full', 'capacity', 'maximum'}, '分鐘換小時': {'minutes'}, '分數預算': {'income', 'earns', 'earnings', 'stipend', 'allowance', 'salary', 'paycheck'}, '每日倍增': {'day before'}, '兩事件差': {'than'}, '反推起點': {'originally', 'at first', 'initially', 'begin', 'start', 'receive', 'win', 'collect', 'bring'}, '前推剩餘': {'left', 'remain', 'remains', 'remained', 'remaining', 'now', 'still'}, '序列鏈': {'times', 'twice', 'double', 'doubled', 'doubles', 'triple', 'tripled', 'quadruple', 'half', 'than'}, '分數套分數': {'of the', 'of those', 'of these'}, '逐一發放': {'each of the'}, '增幅反推': {'increased', 'raised', 'grew'}, '加權平均': {'average'}, '每對比例反推': {'for every'}, '總減其餘': {'the first'}, '和的倍數': {'sum of', 'total of'}, '淨利反推': {'profit', 'net'}, '週排程產量': {'weeks', 'week'}}
_源 = {'誰': _我, '時間': '12-04 05:xx', '實作': _我}
族來源 = {'關係網通用': dict(_源, 依據='#381 繼承缺口：舊卡族 正版卡所求／have、方程反推、問句合計、家族合計、R8K、正版卡所求／total（舊卡 have(A, mul(K, have(B)))／equation(add(...), N)）'), '總量分配': dict(_源, 依據='#381 繼承缺口：舊卡族 容器取整、問句每份（舊卡 have(全部, U, add(…)) → ceil(div(…, 容量))／div(…, 人數)）'), '單帳流水': dict(_源, 依據='#381 繼承缺口：舊卡族 守恆帳本、正版卡所求／have（舊卡 have(S, 物, N, start)＋change(S, 物, ±N)＋give(A, S, 物, N) → ask(have(S, 物, ?, now))）')}
_源48 = {'誰': _我48, '時間': '12-04 06:xx', '實作': _我48}
族來源.update({'比例分配': dict(_源48, 依據='NIM 第四輪 A1 拒答：A1四十一-比例分配補／A1四十四-綁定-比例分配（share in the ratio a:b、ratio of P to Q）'), '缺項補足': dict(_源48, 依據='NIM 第四輪 A1 拒答：A1四十一-缺項補足（needs N；has a 甲、b 乙；how many 丙）'), '分數加入': dict(_源48, 依據='NIM 第四輪 A1 拒答：A1四十一-分數加入（f of the X are 甲；k more 甲）'), '百分比補集': dict(_源48, 依據='NIM 第四輪 A1 拒答：A1三十七-部分補集、A1四十四-百分比補集寬、A1四十三-百分比補集'), '留下平分': dict(_源48, 依據='NIM 第四輪 A1 拒答：A1三十六-留下平分（set aside k, divided the rest equally among m）'), '每期日量': dict(_源48, 依據='NIM 第四輪 A1 拒答：A1四十三-每期模擬（every day × 月天數）、A1四十-量綱鏈-反時點（every Monday and Tuesday × N weeks）'), '時數單價': dict(_源48, 依據='NIM 第四輪 A1 拒答：A1三十六-租時日價、A1四十-單率多段（$r per hour × 時數）'), '工時件數': dict(_源48, 依據='NIM 第四輪 A1 拒答：A1四十一-工時件數（h-hour shifts；t hours to make k）'), '包內分數': dict(_源48, 依據='NIM 第四輪 A1 拒答：A1四十一-包內分數（n packs × m each, f of them are 甲 → 非甲）'), '部分免費': dict(_源48, 依據='NIM 第四輪 A1 拒答：A1四十三-部分免費寬（n at $p, k free）'), '同率比例': dict(_源48, 依據='NIM 第四輪 A1 拒答：A1三十九-同率比例（$a for h hours, same rate → $b）'), '注到分數': dict(_源48, 依據='NIM 第四輪 A1 拒答：A1三十九-填到分數（容量 C、每分 r、到 f 滿）'), '分鐘換小時': dict(_源48, 依據='NIM 第四輪 A1 拒答：A1四十二-求速率換單位、A1四十二-件數乘長換單位'), '分數預算': dict(_源48, 依據='NIM 第四輪 A1 拒答：A1三十九-分數預算其餘（income M；f for 甲）'), '每日倍增': dict(_源48, 依據='NIM 第四輪 A1 拒答：A1三十七-每日倍增（k times as many as the day before）'), '兩事件差': dict(_源48, 依據='NIM 第四輪 A1 拒答：A1四十一-時序帳收窄-反1／反3（V1 a、V2 b → how many more V2 than V1）'), '反推起點': dict(_源48, 依據='NIM 第四輪 A1 拒答：A1四十三-反推起始、A1三十八-時序帳補、A1四十-剩餘鏈；#381 繼承缺口 正版卡所求／have（倒推起點）'), '分數套分數': dict(_源48, 依據='錯題公開區 train-767（of the tubers 1/2 → 分數鏈）；#381 繼承缺口 正版卡所求／have train-7222'), '逐一發放': dict(_源48, 依據='錯題公開區 train-647（gave a cupcake to each of the K ＋ 列名各一）'), '增幅反推': dict(_源48, 依據='錯題公開區 train-2844（加 k 個＝增 p%）'), '加權平均': dict(_源48, 依據='錯題公開區 train-6106（兩組平均合併）'), '淨利反推': dict(_源48, 依據='錯題公開區 train-1989（ :47 手拆：淨利＝毛收入＋其他收入−支出）'), '週排程產量': dict(_源48, 依據='錯題公開區 train-2732（ :47 手拆：in one oven × 爐數；From Monday to Friday＝5 天、Saturday and Sunday＝2 天；延伸 週＝7 天）'), '和的倍數': dict(_源48, 依據='#381 繼承缺口：舊卡族 正版卡所求／have train-3024、train-3476（have(X, mul(K, add(…)))）'), '總減其餘': dict(_源48, 依據='#381 繼承缺口：舊卡族 正版卡所求／have train-2284（have(全部, 376)＋have(第一, 110)… → ask(第三)）'), '每對比例反推': dict(_源48, 依據='錯題公開區 train-1346（for every 甲 there are K 乙；f of 乙 are 丙）'), '序列鏈': dict(_源48, 依據='#381 繼承缺口：舊卡族 正版卡所求／其他謂詞、時段推算合計、正版卡所求／have（舊卡 have(期N, mul(K, have(期M)))＋ask(add(...))）；NIM A1三十九-倍量合計、A1三十六-期間鏈合計'), '前推剩餘': dict(_源48, 依據='#381 繼承缺口：舊卡族 正版卡所求／have、守恆帳本（舊卡 have(S, 物, N, start)＋change(S, 物, −f·have) → ask(have(S, 物, ?, now))）')})

def 觸發(名, q):
    t = q.lower()
    return any((w in t if ' ' in w or not w.isalpha() else re.search(f'\\b{w}\\b', t) for w in 觸發詞.get(名, ())))
_我49 = 'A1線第四十九任'

def 全關49():
    return '--不要A1四十九樣板' in sys.argv or os.environ.get('A1四十九') == '0'
族群49 = (('關係網通用', ('關係網通用',)), ('單帳鏈', ('單帳流水', '反推起點', '前推剩餘', '逐一發放', '淨利反推')), ('總量分配', ('總量分配', '留下平分', '倍數總額平分')), ('比例', ('比例分配', '每對比例反推')), ('合計句', ('缺項補足', '總減其餘', '和的倍數', '價表合計', '其餘分割')), ('部分比例', ('分數加入', '百分比補集', '包內分數', '分數套分數', '分數預算', '增幅反推', '分數鏈')), ('序列鏈', ('序列鏈', '每日倍增')), ('率乘量', ('每期日量', '時數單價', '工時件數', '同率比例', '注到分數', '分鐘換小時', '週排程產量', '部分免費', '硬幣帳')), ('兩事件差', ('兩事件差',)), ('加權平均', ('加權平均',)))
_說法族49 = {說: 族 for 族, 說們 in 族群49 for 說 in 說們}
觸發詞['倍數總額平分'] = {'making the total'}
觸發詞['硬幣帳'] = {'nickel', 'nickels', 'dime', 'dimes', 'quarters', 'pennies', 'penny'}
觸發詞['價表合計'] = {'%', 'percent', 'tax', 'discount', 'left over', 'change', 'to spend', 'budget'}
觸發詞['其餘分割'] = {'the rest', 'the remainder', 'the remaining', 'the others'}
觸發詞['分數鏈'] = {'%', 'percent', 'half', 'third', 'quarter', 'fourth', 'fifth', '/'}
for _族, _說們 in 族群49:
    觸發詞.setdefault(_族, set().union(*(觸發詞[x] for x in _說們)))
_源49 = {'誰': _我49, '時間': '12-04 10:xx', '實作': _我49}
族來源.update({'單帳鏈': dict(_源49, 依據='合併：單帳流水／反推起點／前推剩餘／兩段求後段／逐一發放／淨利反推（同一概念：單帳 起點＋流入流出＝終點）；泛化依 NIM 變形（A1四十六-單人帳模擬、期段鏈合計-反出）：K 倍最近量、帳主視角、起點在 If 子句'), '比例': dict(_源49, 依據='合併：比例分配／每對比例反推（a:b、for every）'), '合計句': dict(_源49, 依據='合併：缺項補足／總減其餘／和的倍數（合計＝各部分之和）'), '部分比例': dict(_源49, 依據='合併：分數加入／百分比補集／包內分數／分數套分數／分數預算／增幅反推（部分＝f×整體）'), '率乘量': dict(_源49, 依據='合併：每期日量／時數單價／工時件數／同率比例／注到分數／分鐘換小時／週排程產量／部分免費（率×量）')})
for _族, _說們 in 族群49:
    if _族 in _說們 and _族 in 族來源:
        族來源[_族] = dict(族來源[_族], 說法=list(_說們))
    elif _族 in 族來源:
        族來源[_族]['說法'] = list(_說們)
_容器49 = '(?:bags?|packs?|packets?|packages?|boxes|box|cartons?|cases?|crates?|bundles?|sets?|jars?|cans?|bottles?|baskets?|bunch(?:es)?|trays?|rolls?|dozens?)'

def _帳容器擋49(陳文, 問, 物):
    for m in re.finditer(f'(?i)(?<![\\w./])\\d+(?:\\.\\d+)? ({_容器49}) of (?:\\d+(?:\\.\\d+)? )?([a-z]+)', 陳文):
        容, 內 = (_頭(m.group(1)), _頭(m.group(2)))
        if 物 and _頭(物) == 內 and (容 != _頭(物)):
            return '包數不是件數（N bags of X：每包幾個要另外算）'
    if re.search('(?i)\\b(?:did|does|do|will)\\b.*\\b(?:use|used|give|gave|eat|ate|spend|spent|sell|sold|lose|lost|buy|bought|take|took)\\b.*\\b(?:and|in total|altogether)\\b', 問) and (not re.search('(?i)\\b(?:left|remain\\w*|now|still|have|has|had)\\b', 問)):
        return '問的是事件量（用掉＋給出），不是帳'
    return None

def _起點前置49(陳):
    if re.match('(?i)^(?:[^.]*?)\\b(?:has|had|have|owns|owned|starts? with|started with|began with)\\b (?:only )?\\d', 陳[0]):
        return 陳
    for j in range(len(陳) - 1, 0, -1):
        m = re.match('(?i)^(.*?\\b(?:had|has|owned|kept)\\b (?:only )?\\d+(?:\\.\\d+)? [a-z]+(?: [a-z]+)?)\\s+(?:before|at the (?:start|beginning) of) (?:last|this|the) [a-z]+\\.?$', 陳[j].strip())
        if m:
            return [m.group(1)] + 陳[:j] + 陳[j + 1:]
    return 陳
_前綴49 = '(?:after that|afterwards?|then|later|next|the next day|the following day|(?:last|this|that|the next|the following) (?:month|week|year|morning|afternoon|evening|night)|yesterday|today)'

def _帳主視角49(陳2, 主詞片):
    主詞 = 主詞片.strip()
    名們 = re.findall('\\b[A-Z][a-z]+\\b', 主詞)
    mnp = re.fullmatch('(?i)(?:the|a|an) ([a-z]+(?: [a-z]+)?)', 主詞)
    給者 = '(?:(?:[Hh]er|[Hh]is|[Tt]heir) [a-z]+(?: [A-Z][a-z]+)?|(?!He\\b|She\\b|It\\b|They\\b)[A-Z][a-z]+)'
    出 = []
    for s in 陳2:
        s0 = s.strip().rstrip('.')
        s0 = re.sub(f'(?i)^(?:{_前綴49},?\\s+)+', '', s0)
        if mnp:
            s0 = re.sub(f'(?i)\\b(?:the|a|an) {re.escape(mnp.group(1))}\\b', 'it', s0)
        對象 = '(?:her|him|them' + ''.join(('|' + re.escape(n) for n in 名們)) + ')'
        mg = re.match(f'^({給者}) (?:gave|gives|handed|hands|sent|sends) {對象} (.+)$', s0)
        if mg and (not set(re.findall('\\b[A-Z][a-z]+\\b', mg.group(1))) & set(名們)):
            s0 = 'received ' + mg.group(2)
        elif 名們:
            mt = re.match(f"^({給者}) (?:took|takes|ate|eats|grabbed|grabs) (.+?) of {re.escape(名們[0])}'s [a-z]+$", s0)
            if mt and (not set(re.findall('\\b[A-Z][a-z]+\\b', mt.group(1))) & set(名們)):
                s0 = 'lost ' + mt.group(2) + ' of them'
        出.append(s0 + '.')
    return 出
_價泛49 = {'item', 'items', 'everything', 'all', 'thing', 'things', 'purchase', 'purchases', 'price', 'prices', 'store', 'bill', 'order', 'merchandise', 'total', 'cost', 'costs', 'meal', 'goods', 'the', 'of', 'on', 'in', 'she', 'he', 'they', 'her', 'his', 'their', 'it', 'that', 'which', 'who', 'purchased', 'bought', 'for', 'today', 'whole', 'entire', 'every', 'sale'}

def _品頭49(片):
    ws = [w for w in re.findall('[a-z]+', 片.lower()) if w not in ('a', 'an', 'the', 'new', 'pair', 'pairs', 'of', 'set', 'sets', 'each', 'his', 'her', 'their')]
    return _幹(ws[-1]) if ws else None

def 價表合計(q):
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    m = re.match('(?i)^(.*?),? if (.+?)\\?$', 問)
    if m and re.match('(?i)how\\b', 問):
        陳, 問 = (陳 + [m.group(2)], m.group(1) + '?')
    if _數們(問):
        return None
    要剩 = re.search('(?i)\\b(?:left|left over|remain\\w*|change)\\b', 問)
    要付 = re.search('(?i)\\b(?:pay|pays|paid|spend|spent|bring|cost|costs|total|final)\\b', 問)
    if not (要剩 or 要付) or re.search('(?i)\\b(?:each|per|how many|profit|tip|save|saved|discount|tax)\\b', 問):
        return None
    全 = ' '.join(陳)
    if re.search('(?i)\\b(?:each of|split|share|per person|every month|a month|a week|a day|per hour|an hour|profit|sell|sells|sold|coupon|tip|service charge|half|1/2|twice|times|more than|less than|returned?|refund)\\b', 全):
        return _拒('價表：有分攤／週期／賣出／倍數')
    pcts = re.findall('(?<![\\w.])(\\d+(?:\\.\\d+)?)%', 全)
    if len(pcts) > 1:
        return _拒('價表：百分比不只一個')
    for s in 題文正規.切句(全, '舊'):
        if re.search('(?i)\\b(?:discounts?|off|coupons?|rebates?|less|save[sd]?|savings?|cheaper|reduced|deducted?|refund)\\b', s) and (not re.search('(?<![\\w.])\\d+(?:\\.\\d+)?%', s)):
            return _拒('價表：有固定金額的折扣／扣款（方向要扣，本說法只收整單百分比）')
    率 = Fraction(1)
    吃 = 0
    句們 = [x.strip() for x in 題文正規.切句(全, '舊') if x.strip()]
    買方 = {m.group(1) for s in 句們 for m in [re.match('([A-Z][a-z]+) (?:buys|bought|orders|ordered|purchases|purchased|gets|got)\\b', s)] if m}
    if len(買方) > 1:
        return _拒(f'價表：買方不只一人 {sorted(買方)}')
    for s in 句們:
        mp = re.search('(?<![\\w.])(\\d+(?:\\.\\d+)?)%', s)
        if not mp:
            continue
        r = _F(mp.group(1)) / 100
        if re.search('(?i)\\b(?:discount|off|reduced|cheaper|on sale)\\b', s):
            率 = 1 - r
        elif re.search('(?i)\\btax\\b', s):
            率 = 1 + r
        else:
            return _拒('價表：百分比不是折扣／稅')
        if not re.search('(?i)\\b(?:all|everything|every|whole|entire|items|purchase|order|bill)\\b', s) and (not re.search('(?i)^(?:the )?(?:sales )?tax is \\d+(?:\\.\\d+)?%\\.?$|\\bthere is a discount of \\d+(?:\\.\\d+)?%\\.?$|^(?:the )?discount is \\d+(?:\\.\\d+)?%\\.?$', s)):
            return _拒('價表：百分比句沒說套全部')
        吃 += 1
    線 = []
    價 = {}
    量 = []
    單數 = set()
    預算 = None
    for s in 句們:
        s2 = re.sub('(?<![\\w.])\\d+(?:\\.\\d+)?%', ' ', s)
        mb = re.search('(?i)\\b(?:has|had|with) (?:a total of |only )?(\\d+(?:\\.\\d+)?)(?: dollars)? to spend\\b|\\bbudget of (\\d+(?:\\.\\d+)?)\\b|\\bgave (?:her|him|them) an? (\\d+(?:\\.\\d+)?) bill\\b|\\bfrom (?:his|her|their) (\\d+(?:\\.\\d+)?)\\b|\\bpays? with an? (\\d+(?:\\.\\d+)?)(?: dollar)? bill\\b', s2)
        if mb:
            if 預算 is not None:
                return _拒('價表：預算不只一個')
            預算 = _F(next((g for g in mb.groups() if g)))
            吃 += 1
            s2 = s2[:mb.start()] + ' ' + s2[mb.end():]
        for c in re.split('(?i),? and (?=(?:a|an|the|\\d|everything|there)\\b)|, (?=(?:a|an|the|\\d)\\b)|; | and (?=[a-z ]+ (?:costs?|is|are|was|were) \\d)', s2):
            c = c.strip(' .,')
            if not _數們(c):
                continue
            m1 = re.search('(?i)(?<![\\w.])(\\d+) ([a-z][a-z \\-]*?) (?:at|for|priced at|costing) (\\d+(?:\\.\\d+)?)(?: each| apiece| per [a-z]+)?$', c)
            m2 = re.search('(?i)\\b(?:a|an|one) (\\d+(?:\\.\\d+)?) ((?:pair of |set of )?[a-z][a-z \\-]*)$', c)
            m3 = re.search('(?i)^(?:(?:[A-Z][a-z]+ )?(?:found out that |saw that )?)?(?:the |a |an )?(?:price of (?:a |an |the )?)?([a-z][a-z \\-]*?)(?: (?:she|he|they) wanted)? (?:costs?|is|are|was|were|is priced at|are priced at|priced at|sells? for) (?:only )?(\\d+(?:\\.\\d+)?)(?: each| apiece| per [a-z]+)?$', c)
            m4 = re.search('(?i)\\bhas a combined cost of (\\d+(?:\\.\\d+)?)$', c)
            m5 = re.search('(?i)\\b(?:buy|buys|bought|need|needs|order|orders|purchase|purchases|purchased|get|gets)(?: to buy)? (\\d+) ([a-z][a-z \\-]*)$|^(\\d+) ([a-z][a-z \\-]*)$', c)
            if m1 and len(_數們(c)) == 2:
                線.append((_F(m1.group(1)) * _F(m1.group(3)), _品頭49(m1.group(2))))
                吃 += 2
            elif m4 and len(_數們(c)) == 1:
                線.append((_F(m4.group(1)), '其他'))
                吃 += 1
            elif m2 and len(_數們(c)) == 1:
                線.append((_F(m2.group(1)), _品頭49(m2.group(2))))
                吃 += 1
            elif m3 and len(_數們(c)) == 1:
                if re.fullmatch('(?i)(?:original |regular |full |sticker )?(?:price|cost)', m3.group(1).strip()):
                    品 = '_單件'
                else:
                    品 = _品頭49(m3.group(1))
                if not 品 or 品 in _價泛49 or 品 in 價:
                    return _拒(f'價表：單價品名不清：{c}')
                價[品] = _F(m3.group(2))
                if 品 != '_單件' and (not re.search('[a-z]s$|\\bpairs? of\\b', m3.group(1).strip().lower())):
                    單數.add(品)
                吃 += 1
            elif m5 and len(_數們(c)) == 1:
                量.append((_F(m5.group(1) or m5.group(3)), _品頭49(m5.group(2) or m5.group(4))))
                吃 += 1
            else:
                return _拒(f'價表：讀不懂：{c}')
    if 吃 != len(_數們(全)):
        return _拒(f'價表：數字沒吃完 {吃}≠{len(_數們(全))}')
    用 = set()
    for n, 品 in 量:
        if 品 not in 價:
            return _拒(f'價表：{品} 沒有單價')
        線.append((n * 價[品], 品))
        用.add(品)
    if 量 and set(價) - 用:
        return _拒('價表：有單價沒用到')
    if not 量 and 價:
        if len(價) == 1 and (not 線):
            (品, v0), = 價.items()
            if 品 != '_單件' and (not re.search(f'(?i)\\b{re.escape(品)}', 問)) and (not re.search('(?i)\\b(?:final|it)\\b', 問)):
                return _拒('價表：問句沒點名這件')
            線.append((v0, 品))
        elif set(價) == 單數:
            線 += [(v, 品) for 品, v in 價.items()]
        else:
            return _拒('價表：單價沒有數量')
    if not 線 or (len(線) < 2 and 率 == 1):
        return _拒('價表：項目太少')
    if len(線) > 1 and any((x[1] and re.search(f'(?i)\\b{re.escape(x[1])}', 問) for x in 線)) and (not re.search('(?i)\\b(?:everything|all)\\b', 問)):
        return _拒('價表：問句只點名其中一項')
    小 = sum((x[0] for x in 線))
    合 = 小 * 率
    步 = ['短句：' + '＋'.join((f'{x[1]} {x[0]}' for x in 線)) + f'＝{小}'] + ([f'×{率}＝{合}'] if 率 != 1 else [])
    if 要剩:
        if 預算 is None:
            return _拒('價表：問剩下但沒有預算')
        v = 預算 - 合
        if v < 0:
            return _拒('價表：錢不夠')
        return _ok(v, 步 + [f'所求：{預算}−{合}＝{v}'])
    if 預算 is not None:
        return _拒('價表：有預算但問付多少')
    return _ok(合, 步 + [f'所求＝{合}'])

def 合計句吐表開():
    return os.environ.get('合計句吐表', '1') not in ('0', 'false', 'False')

def _吐其餘(q, T, T物, 部, 找, 等分):
    if not 合計句吐表開():
        return None
    try:
        import 事實旁路 as FB
        名 = {n: f'a{i + 1}' for i, (n, _) in enumerate(部)}
        行 = ['# 來源：A1四十七 合計句·其餘分割（整體＝各部分＋其餘；求解前吐表，計算交因果模擬）', f"量 T1 = {FB.字(T)} ; 整體 {T物 or ''}".rstrip()]
        關 = []
        for n, v in 部:
            標 = '/'.join(sorted(n))
            if v[0] == '數':
                行.append(f'量 {名[n]} = {FB.字(v[1])} ; {標}')
                continue
            行.append(f'量 {名[n]} = ? ; {標}')
            if v[0] == '分':
                關.append(f't0 比較({名[n]}, T1, 數量, 倍 {FB.字(v[1])})')
            elif v[0] in ('加', '倍'):
                關.append(f"t0 比較({名[n]}, {名[找(v[1])]}, 數量, {('差' if v[0] == '加' else '倍')} {FB.字(v[2])})")
            elif v[0] == '和':
                關.append(f't0 加總({名[n]}, {名[找(v[1])]}, {名[找(v[2])]})')
        行 += 關 + ['量 r1 = ? ; 其餘', 't0 加總(T1, ' + ', '.join((名[n] for n, _ in 部)) + ', r1)']
        if 等分:
            行 += ['量 e1 = ? ; 其餘平分兩類的一類', 't0 比較(r1, e1, 數量, 倍 2)', '問 e1']
        else:
            行.append('問 r1')
        表 = '\n'.join(行) + '\n'
        FB.吐(q, 'A1四十七:其餘分割', 表)
        return 表
    except Exception:
        return None
_餘停49 = _停48 | {'are', 'were', 'is', 'was', 'will', 'be', 'been', 'them', 'it', 'of', 'that', 'pair', 'piece', 'number', 'total', 'how', 'many', 'much', 'do', 'does', 'did', 'use', 'uses', 'used', 'she', 'he', 'they', 'there', 'have', 'has', 'had', 'make', 'made', 'makes', 'rest', 'remainder', 'remaining', 'other', 'others', 'combined', 'same', 'as', 'than', 'more', 'fewer', 'less', 'time', 'times', 'twice', 'either', 'or', 'this', 'those', 'these', 'its', 'all', 'each', 'both', 'also', 'then', 'if', 'in', 'today', 'were', 'doe', 'wa', 'ha', 'can', 'could', 'would', 'should'}

def 部分含子群(全):
    if os.environ.get('其餘分割子群讓位', '1') == '0':
        return None
    片們 = []
    for m in re.finditer('(?<![\\w./])\\d+ ((?:[a-z\\-]+ ){0,2}[a-z]+)', 全):
        ws = []
        for w in m.group(1).lower().split():
            if w in ('and', 'or', 'are', 'is', 'were', 'was', 'in', 'on', 'at', 'of', 'the', 'there', 'with', 'while', 'but', 'to', 'for', 'that', 'which'):
                break
            ws.append(w)
        if ws:
            片們.append(' '.join(ws))
    單位 = {'minute', 'hour', 'second', 'day', 'week', 'month', 'year', 'dollar', 'cent', 'meter', 'centimeter', 'kilometer', 'mile', 'foot', 'feet', 'inch', 'yard', 'liter', 'milliliter', 'gallon', 'cup', 'gram', 'kilogram', 'pound', 'ounce', 'point', 'percent', 'mph', 'kg', 'km', 'cm', 'ml'}
    頭們 = [(_幹(x.split()[-1]), x) for x in 片們[1:] if _幹(x.split()[-1]) not in 單位]
    try:
        import 分層.圈 as _圈
    except Exception:
        _圈 = None
    for i, (h1, x1) in enumerate(頭們):
        for h2, x2 in 頭們[i + 1:]:
            w1, w2 = (set(x1.split()[:-1]), set(x2.split()[:-1]))
            if h1 == h2 and (w1 <= w2 or w2 <= w1) or (_圈 and h1 != h2 and (_圈.是子集(h1, h2) or _圈.是子集(h2, h1))):
                return (x1, x2)
    return None

def 其餘分割(q):
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = ' '.join(陳)
    if not re.search('(?i)\\b(?:the rest|the remainder|the remaining|the others)\\b', 全) or _數們(問):
        return None
    if not re.match('(?i)how many\\b', 問) or re.search('(?i)\\b(?:more|than|percent|percentage|each|left|now|average)\\b', 問):
        return None
    if re.search('(?i)\\b(?:left|gave|ate|sold|lost|broke|joined|arrived|went home|per|every|average|price|cost|\\$)\\b', 全.replace('will be sold', '')):
        return _拒('其餘：有事件／率')
    子群 = 部分含子群(全)
    if 子群:
        return _拒(f'其餘：部分之間有子群（{子群[0]}／{子群[1]}），子群不能再從總數扣')
    子們 = []
    for s in 題文正規.切句(全, '舊'):
        for c in re.split('(?i),? and (?=the rest|the remainder|(?:the |a )?\\d|\\d+/\\d|[a-z]+ \\d|[A-Z][a-z]+ [a-z]+ the (?:rest|remainder)\\b)|, (?=\\d|the rest|and )|; |,? while ', s.strip().rstrip('.')):
            c = re.sub('(?i)^(?:and|then|finally|next|also|if|but)\\s+', '', c.strip(' ,'))
            if c:
                子們.append(c)

    def 標(片):
        return frozenset((w for w in _詞們(片) if w not in _餘停49 and (not re.match('\\d', w))))
    T = None
    T物 = None
    部 = []
    餘標 = None
    等分 = None
    吃 = 0
    T句 = None
    分物76 = []
    餘物76 = None
    for c in 子們:
        nums = _數們(c)
        if T is None and (not re.search('(?i)\\b(?:rest|remainder|remaining|others|more|fewer|less|times|twice|than|same)\\b|%|/', c)):
            m1 = re.search('(?i)\\b(\\d+) [a-z]+(?: [a-z]+)? with (\\d+) ([a-z]+(?: of [a-z]+)?) each\\b', c)
            if m1 and len(nums) == 2:
                T = _F(m1.group(1)) * _F(m1.group(2))
                T物 = _幹(m1.group(3).split()[-1])
                吃 += 2
                T句 = c
                continue
            m0 = re.search('(?i)(?<![\\w./])(\\d+) (?:pairs of |pieces of )?([a-z]+)', c)
            if m0 and len(nums) == 1:
                T = _F(m0.group(1))
                T物 = _幹(m0.group(2))
                吃 += 1
                T句 = c
                continue
        if re.search('(?i)\\b(?:the rest|the remainder|the remaining|the others)\\b', c):
            if nums or 餘標 is not None:
                return _拒(f'其餘：其餘句不合：{c}')
            mro = re.search('(?i)\\bthe (?:rest|remainder) of (?:the |her |his |their )?([a-z]+)', c)
            餘物76 = _幹(mro.group(1)) if mro else None
            me = re.search('(?i)\\beither ([a-z]+) or ([a-z]+)\\b', c)
            if me:
                等分 = (_幹(me.group(1)), _幹(me.group(2)))
                餘標 = frozenset(等分)
            else:
                mr = re.match('(?i)^(.*?)\\b(?:picked|took|got|ate|made|has|have|received) the (?:rest|remainder)$', c)
                餘標 = 標(mr.group(1)) if mr else 標(re.sub('(?i)^.*?\\bthe (?:rest|remainder|remaining|others)\\b(?: of (?:the |her |his )?[a-z]+(?: (?:she|he|they) [a-z]+)?)?', '', c))
            if not 餘標:
                return _拒('其餘：其餘的名字讀不出')
            continue
        if 等分 and re.search('(?i)\\bequal to\\b|\\bthe same as\\b', c) and (not nums):
            if not set(等分) <= set(_詞們(c)):
                return _拒('其餘：等分句不合')
            continue
        mf = re.match('(?i)^(?:.*?\\b)?(\\d+/\\d+|\\d+(?:\\.\\d+)?%)(?: of (?:the |them|its |her |his |their )?([a-z]+)?)? (.+)$', c)
        if mf and len(nums) == 1:
            f = _F(mf.group(1).rstrip('%')) / 100 if mf.group(1).endswith('%') else _F(mf.group(1))
            部.append((標(mf.group(3)), ('分', f)))
            吃 += 1
            if mf.group(2) and os.environ.get('A1七六') != '0' and (mf.group(2).lower() not in _餘停49):
                分物76.append((len(部) - 1, _幹(mf.group(2).lower()), mf.group(1) + ' of ' + mf.group(2)))
            continue
        md = re.search('(?i)\\b(\\d+) (more|fewer|less) ([a-z\\-]+(?: [a-z\\-]+)?) than (?:the )?([a-z\\-]+(?: [a-z\\-]+)?)$', c)
        if md and len(nums) == 1:
            D = _F(md.group(1)) * (-1 if md.group(2).lower() != 'more' else 1)
            部.append((標(md.group(3)), ('加', 標(md.group(4)), D)))
            吃 += 1
            continue
        mk = re.search('(?i)\\b(?:(\\d+(?:\\.\\d+)?) times|twice) as many ([a-z]+(?: [a-z]+)?) as (?:the )?([a-z]+(?: [a-z]+)?)$', c)
        mk2 = re.search('(?i)^(?:(\\d+(?:\\.\\d+)?) times|twice) the number of ([a-z]+(?: [a-z]+)?) (?:were|are) ([a-z]+(?: [a-z]+)?)$', c)
        if mk and len(nums) <= 1:
            部.append((標(mk.group(2)), ('倍', 標(mk.group(3)), _F(mk.group(1) or 2))))
            吃 += 1 if mk.group(1) else 0
            continue
        if mk2 and len(nums) <= 1:
            部.append((標(mk2.group(3)), ('倍', 標(mk2.group(2)), _F(mk2.group(1) or 2))))
            吃 += 1 if mk2.group(1) else 0
            continue
        ms = re.search('(?i)\\bthe same number of ([a-z]+(?: [a-z]+)?) as the ([a-z]+) and (?:the )?([a-z]+)(?: [a-z]+)? combined$', c)
        if ms and (not nums):
            部.append((標(ms.group(1)), ('和', 標(ms.group(2)), 標(ms.group(3)))))
            continue
        mo = re.search('(?i)\\b(\\d+) on each of (\\d+) ([a-z]+)$', c)
        if mo and len(nums) == 2:
            部.append((標(c[:mo.start()]), ('數', _F(mo.group(1)) * _F(mo.group(2)))))
            吃 += 2
            continue
        if re.search('(?i)\\beach\\b|\\bcouples?\\b|\\bfamil(?:y|ies)\\b|\\bteams?\\b|\\bboxes\\b|\\bbags\\b|\\bpacks?\\b|\\bdozens?\\b', c) or (re.search('(?i)\\bpairs?\\b', c) and T物 != 'pair' and (not re.search('(?i)\\bpairs\\b', 子們[0] + ' ' + 全[:60]))):
            return _拒(f'其餘：部分句有每／組（要乘）：{c}')
        mn = re.match('(?i)^(.*?)(?<![\\w./])(\\d+) (.*)$', c)
        if mn and len(nums) == 1 and re.search('(?i)\\b(?:times|twice|more|fewer|less|than)\\b', c):
            return _拒(f'其餘：比較句沒讀成關係：{c}')
        if mn and len(nums) == 1:
            名 = 標(mn.group(3)) or 標(mn.group(1))
            部.append((名, ('數', _F(mn.group(2)))))
            吃 += 1
            continue
        if nums or re.search('(?i)\\b(?:times|twice|more|fewer|less|than)\\b', c):
            return _拒(f'其餘：讀不懂：{c}')
    if T is None or 餘標 is None or (not 部) or (吃 != len(_數們(全))):
        return _拒(f'其餘：缺總量／其餘／數字沒吃完 {吃}≠{len(_數們(全))}')
    未用76 = []
    異76 = [(i, w, 片) for i, w, 片 in 分物76 if T物 and w != T物]
    if 異76 and 餘物76 is not None and (餘物76 != T物):
        return _拒('其餘：其餘寫的物名不是總量物')
    if 異76 and 餘物76 == T物:
        try:
            from 常識 import 集合 as _集76

            def _變76(x):
                return [x] + ([x[:-1] + 'ie'] if x.endswith('y') else [])

            def _否76(w):
                值們 = [(_集76.屬於(a, b) or {}).get('值') for a in _變76(w) for b in _變76(T物)]
                return 0 in 值們 and 1 not in 值們
            if not all((_否76(w) for _, w, _ in 異76)):
                return _拒('其餘：別物可能是總量物的一類（pear→fruit）')
        except Exception:
            return _拒('其餘：別物查不到集合')
        丟 = {i for i, _, _ in 異76}
        部 = [x for i, x in enumerate(部) if i not in 丟]
        未用76 = [f'【未用：別物（{片}）】' for _, _, 片 in 異76]
        if not 部:
            return _拒('其餘：同物部分為空')
    T標 = {T物} if T物 else set()
    if T句 and any((set(標(T句)) - T標 & set(n) - T標 for n, _ in 部)):
        return _拒('其餘：唯一的整數是某一部分（N X have/are 某部分），不是整體')
    部 = [(frozenset(set(n) - T標), v) for n, v in 部]
    if any((not n for n, _ in 部)) or len({n for n, _ in 部}) != len(部):
        return _拒('其餘：部分名字重複或空')
    值 = {}

    def 找(標0):
        標0 = frozenset(set(標0) - T標)
        候 = [n for n, _ in 部 if n == 標0] or [n for n, _ in 部 if 標0 and 標0 <= n]
        return 候[0] if len(候) == 1 else None
    for _ in range(len(部) + 1):
        for n, v in 部:
            if n in 值:
                continue
            if v[0] == '數':
                值[n] = v[1]
            elif v[0] == '分':
                值[n] = v[1] * T
            elif v[0] in ('加', '倍'):
                r = 找(v[1])
                if r is None:
                    return _拒('其餘：指回不唯一')
                if r in 值:
                    值[n] = 值[r] + v[2] if v[0] == '加' else 值[r] * v[2]
            elif v[0] == '和':
                a, b = (找(v[1]), 找(v[2]))
                if a is None or b is None:
                    return _拒('其餘：和的指回不唯一')
                if a in 值 and b in 值:
                    值[n] = 值[a] + 值[b]
    if len(值) != len(部):
        return _拒('其餘：解不出')
    餘 = T - sum(值.values())
    if 餘 <= 0:
        return _拒('其餘：不合理')
    qw = set(_詞們(問)) - _餘停49 - T標
    全詞 = set(_詞們(全))
    if T句 is not None and os.environ.get('讀英文十五問總', '1') != '0':
        qw總 = qw - {'altogether', 'together', 'total', 'all', 'combined', 'whole', 'entire', 'overall'}
        if qw總 <= 標(T句) | T標 and (not qw總 & set(餘標)) and (not any((qw總 & set(n) for n in 值))) and _整(T):
            _吐其餘(q, T, T物, 部, 找, 等分)
            return _ok(T, 未用76 + [f'短句：總 {T}', '部分：' + '、'.join((f"{'/'.join(sorted(n))} {x}" for n, x in 值.items())), f'其餘＝{T}−{sum(值.values())}＝{餘}', f'問整體＝{T}（部分已含在總量內，不再相加）', f'所求＝{T}'] + _所求物44(T, T句, None, 問))
    if any((w not in 全詞 and _動幹(w) not in {_動幹(x) for x in 全詞} for w in qw)):
        return _拒('其餘：問句有前文沒出現的詞（換容器／換物）')
    中餘 = len(qw & set(餘標))
    中部 = [n for n in 值 if len(qw & set(n)) >= 中餘]
    if 中餘 and (not 中部):
        v = 餘 / 2 if 等分 else 餘
        if 等分 and len(qw & set(等分)) != 1:
            return _拒('其餘：等分問句不合')
    else:
        return _拒('其餘：問句點名不是其餘')
    if not _整(v):
        return _拒('其餘：不整')
    _吐其餘(q, T, T物, 部, 找, 等分)
    return _ok(v, 未用76 + [f'短句：總 {T}', '部分：' + '、'.join((f"{'/'.join(sorted(n))} {x}" for n, x in 值.items())), f'其餘＝{T}−{sum(值.values())}＝{餘}' + ('，平分兩類' if 等分 else ''), f'所求＝{v}'] + _所求物44(T, T句, 餘物76, 問))

def _所求物44(T, T句, 餘物, 問):
    m = re.search(f'\\b{re.escape(str(T))}\\s+(?:[a-z\\-]+\\s+){{0,2}}?([a-z\\-]+s)\\b', T句 or '')
    物 = 餘物 or (_幹(m.group(1)) if m else None)
    return [f"所求物：{物}（{('其餘寫的物' if 餘物 else '總量句的頭名詞')}）"] if 物 and 物 in {_幹(w) for w in _詞們(問)} else []

def 分數鏈其餘母開():
    if '--不要讀解_分數鏈其餘母' in sys.argv:
        return False
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('分數鏈其餘母')
    except Exception:
        v = os.environ.get('分數鏈其餘母')
    return str(v) not in ('0', 'False', 'false')

def 分數鏈(q):
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = ' '.join(陳)
    if 分數鏈其餘母開() and (not _數們(問)):
        mc = re.match('(?i)(?:calculate|find|what is|determine|how many are)?\\s*the (?:combined|total) number of ([a-z]+) (?:who|that) ([a-z]+) (.+?) and (.+?)[.?]?$', 問) or re.match('(?i)how many ([a-z]+) ([a-z]+) (.+?) (?:or|and) (.+?)\\??$', 問)
        if mc:
            前 = re.match('(?i)(the color |the )', mc.group(3))
            B = mc.group(4) if not 前 or mc.group(4).lower().startswith(前.group(1).lower()) else 前.group(1) + mc.group(4)
            子 = [分數鏈(全 + f' How many {mc.group(1)} {mc.group(2)} {x}?') for x in (mc.group(3), B)]
            if all(子) and 子[0]['過程'][-2] != 子[1]['過程'][-2]:
                v = 子[0]['value'] + 子[1]['value']
                return _ok(v, 子[0]['過程'][:-1] + 子[1]['過程'][-2:-1] + [f"所求：兩層合計 {子[0]['value']}＋{子[1]['value']}＝{v}"])
    if _數們(問) or not re.match('(?i)how many\\b', 問):
        return None
    if re.search('(?i)\\b(?:more|than|times|twice|each|per|every|left|gave|sold|ate|lost|added|another|additional|then|after|before|average|cost|price)\\b|\\$', 全 + ' ' + 問):
        return None
    import 字組
    if re.search('(?i)\\b' + 字組.選('簡單帳·倍') + '\\b', 全):
        return None
    if re.search('(?i)\\bas (?:many|much)\\b', 全):
        return None
    數 = _數們(全)
    整 = [x for x in 數 if '/' not in x and (not re.search(f'(?<![\\w./]){re.escape(x)}%', 全))]
    分s = [x for x in 數 if x not in 整]
    if len(整) != 1 or not 分s or len(數) != len(整) + len(分s):
        return None
    N = _F(整[0])
    mN = re.search(f'(?<![\\w./]){re.escape(整[0])} ([a-z]+)', 全)
    if not mN:
        return None
    根物 = _幹(mN.group(1))
    if re.search(f'(?i)(?<![\\w./]){re.escape(整[0])} [a-z]+ (?:are|were|is|was)\\b', 全):
        return _拒('分數鏈：唯一的整數是某一部分（20 students are girls），不是整體')
    for mp in re.finditer('(?i)(?:\\d+/\\d+|\\d+(?:\\.\\d+)?%) of (?:the |all the |all )?([a-z]+)\\b[^.,;]*? (?:are|were|is|was) ([a-z]+(?: [a-z]+)?)', 全):
        if re.search(f'(?<![\\w./]){re.escape(整[0])}\\b', mp.group(0)) or mp.group(1).lower() in ('the', 'a', 'an'):
            continue
        if _幹(mp.group(1)) != 根物 and 根物 in {_幹(w) for w in mp.group(2).split()}:
            return _拒('分數鏈：唯一的整數是某一部分（F of the X are Y＋N Y），不是整體')
    for mp in re.finditer('(?i)\\b(?:the rest|the others|the remaining(?: [a-z]+)?|all the others)(?: of (?:the |them)[a-z]*)? (?:are|were|is|was) ([a-z]+(?: [a-z]+)?)', 全):
        if 根物 in {_幹(w) for w in mp.group(1).split()}:
            return _拒('分數鏈：唯一的整數是補集那一部分（the rest are Z＋N Z），不是整體')
    if re.search("(?i)\\b(?:not|never|no|none)\\b|n't\\b", 全):
        return _拒("分數鏈：陳述裡有否定（don't come），正反不收")
    if os.environ.get('A1五十三') != '0':
        if re.search("(?i)(?:\\d+/\\d+|\\d+(?:\\.\\d+)?%)\\s+(?:of\\s+)?(?:the\\s+[a-z]+\\s+(?:that|which)\\s+[A-Z][a-z]+|[A-Z][a-z]+'s\\b)", 全):
            return _拒('分數鏈：分數指的是別人的量（關係），不是整體的一部分')
        if re.search('(?i)\\b(?:some|a few|several|a portion|a number|part|others?|the rest)\\b[^.]*\\b(?:tie|ties|tied|draw|draws|drawn|stalemate|stalemates)\\b', 全):
            return _拒('分數鏈：有數量沒給的部分（平手），整體扣不出')
    停 = _餘停49 | {'doe', 'how', 'many', 'field', 'class', 'jar', 'team', 'all', 'kind', 'kinds', 'both', 'number', 'assuming', 'proportion', 'correct', 'exactly', 'in', 'the', 'a', 'an'}

    def 詞(片):
        return {w for w in _詞們(片) if w not in 停 and (not re.match('\\d', w))}
    節 = [{'母': None, 'f': Fraction(1), '詞': {根物}, '名': '整體'}]
    整句 = next((s for s in 陳 if re.search(f'(?<![\\w./]){re.escape(整[0])}\\b', s)), '')
    子們 = []
    for s in 陳:
        for c in re.split('(?i),? and (?=(?:the rest|the other|\\d|1/\\d))|, (?=\\d)|; ', s.strip().rstrip('.')):
            if not c.strip():
                continue
            if 子們 and re.match('(?i)^of (?:the |those |these )?[a-z ]+$', 子們[-1]) and re.match('\\d', c.strip()):
                子們[-1] += ', ' + c.strip()
            else:
                子們.append(c.strip())

    def 找節(片):
        w = 詞(片)
        if not w or w <= {根物} or re.search(f'(?<![\\w./]){re.escape(整[0])}\\b', 片):
            return 0
        候 = [i for i, x in enumerate(節) if i and x['詞'] and x['詞'] & w]
        if not 候 and 根物 in w and (w <= set(_詞們(整句))):
            return 0
        return 候[0] if len(候) == 1 else None

    def 餘母(片):
        if not 分數鏈其餘母開() or not re.match('(?i)^(?:the )?(?:remaining|rest of (?:the|them)|others?)\\b', 片.strip()) or len(節) < 2:
            return None
        兄 = 節[-1]
        f餘 = 1 - sum((x['f'] for x in 節 if x['母'] == 兄['母']))
        if f餘 <= 0:
            return None
        節.append({'母': 兄['母'], 'f': f餘, '詞': {'remaining'}, '名': '其餘（上一層剩下）', '餘': True})
        return len(節) - 1
    for c in 子們:
        mpre = re.match('(?i)^of (?:the |those |these )?(.+?), (?=\\d)', c)
        前母 = None
        if mpre:
            前母 = 餘母(mpre.group(1))
            if 前母 is None and re.match('(?i)^of (?:those|these)\\b', c) and (len(節) > 1) and (os.environ.get('分數鏈那些指上層', '1') != '0'):
                前母 = len(節) - 1
            if 前母 is None:
                前母 = 找節(mpre.group(1))
            if 前母 is None:
                return _拒(f'分數鏈：前置 of 指回不明：{c}')
            c = c[mpre.end():]
        mf = re.search('(?<![\\w.])(\\d+/\\d+|\\d+(?:\\.\\d+)?%)', c)
        mr = re.search('(?i)\\b(?:the rest|the remainder|the other(?: 1/2| ones)?)\\b(?: (?:are|were|is|was))? (.+)$', c)
        if mr and (not mf or re.search('(?i)\\bthe other (?:1/2|\\d+/\\d+|\\d+(?:\\.\\d+)?%)', c)):
            if len(節) < 2:
                return _拒('分數鏈：其餘前面沒有分數')
            兄 = 節[-1]
            同母 = [x for x in 節 if x['母'] == 兄['母']]
            節.append({'母': 兄['母'], 'f': 1 - sum((x['f'] for x in 同母)), '詞': 詞(mr.group(1)), '名': mr.group(1), '餘': True})
            continue
        if not mf:
            if _數們(c):
                continue
            continue
        f = _F(mf.group(1).rstrip('%')) / 100 if mf.group(1).endswith('%') else _F(mf.group(1))
        if not 0 < f < 1:
            return _拒('分數鏈：分數不在 0～1')
        後 = c[mf.end():]
        mo = re.match('(?i)\\s*(?:of )?(these|those|them|that number|this number)\\b(.*)$', 後)
        mo2 = re.match('(?i)\\s*(?:of )?(?:the |all |all the |a [a-z]+ of \\d+ )?([a-z]+(?: [a-z]+){0,2}?) (are|were|is|was|have|had|took|came|got|went|did|play|plays|played|like|liked)\\b(.*)$', 後)
        if mo:
            if mo.group(1).lower() in ('these', 'those') and len(節) > 1:
                母 = len(節) - 1
            else:
                母 = 0
            屬 = mo.group(2)
        elif mo2:
            母 = 餘母(mo2.group(1))
            if 母 is None:
                母 = 找節(mo2.group(1))
            if 母 is None:
                return _拒(f'分數鏈：指回不明：{c}')
            if 母 == 0 and len(節) > 1 and re.search('(?i)\\b(?:who|that|which)\\b', mo2.group(1) + ' ' + 後[:60]) and (os.environ.get('分數鏈那些指上層', '1') != '0'):
                return _拒(f'分數鏈：關係子句（the students who …）指回哪一層讀不準：{c}')
            屬 = mo2.group(2) + mo2.group(3)
        else:
            if len(節) > 1 and 前母 is None and (not re.search('(?i)\\b(?:is|are|was|were)\\s*$', c[:mf.start()])):
                return _拒(f'分數鏈：第二層以後沒寫指回誰：{c}')
            母 = 0
            屬 = 後
        if 前母 is not None:
            if mo or mo2:
                return _拒(f'分數鏈：前置 of 又有 of：{c}')
            母 = 前母
        w = 詞(屬) - 節[母]['詞']
        if not w:
            return _拒(f'分數鏈：屬性讀不出：{c}')
        節.append({'母': 母, 'f': f, '詞': w, '名': 屬.strip()})
    if len(節) < 2:
        return None
    for i, x in enumerate(節):
        if i and x['f'] <= 0:
            return _拒('分數鏈：其餘不合理')

    def 值(i):
        v = N
        while i:
            v *= 節[i]['f']
            i = 節[i]['母']
        return v

    def 路詞(i):
        s = set()
        while i:
            s |= 節[i]['詞']
            i = 節[i]['母']
        return s
    否 = bool(re.search("(?i)\\b(?:not|n't|non)\\b|\\bnon-", 問))
    qw = 詞(問) - {'not', 'non', 'did', 'do'}
    if not qw:
        return _拒('分數鏈：問句沒點名')
    分 = [(len(qw & 路詞(i)), -len(路詞(i) - qw), i) for i in range(1, len(節))]
    最 = max(分)
    if 最[0] == 0 or sum((1 for x in 分 if x[:2] == 最[:2])) != 1:
        return _拒('分數鏈：問句對不到唯一一層')
    i = 最[2]
    其他層詞 = set().union(*(x['詞'] for j, x in enumerate(節) if j and j != i)) - 路詞(i)
    if any((w not in set(_詞們(全)) or w in 其他層詞 for w in qw - 路詞(i) - {根物})):
        return _拒('分數鏈：問句有沒讀到的詞')
    v = 值(i)
    if 否:
        兄弟 = [j for j in range(1, len(節)) if 節[j]['母'] == 節[i]['母']]
        if len(兄弟) != 1:
            return _拒('分數鏈：補集有兄弟層')
        v = 值(節[i]['母']) - v if 節[i]['母'] else N - v
    if not _整(v):
        return _拒('分數鏈：不整')
    r = _ok(v, [f'短句：整體 {N} {根物}'] + [f"{x['名']}：占上一層 {x['f']}" for x in 節[1:]] + [f"所求：{('不是 ' if 否 else '')}{節[i]['名']}＝{v}"])
    r['分數鏈樹'] = {'整體': N, '根物': 根物, '節': [(x['名'], x['f'], x['母'], bool(x.get('餘'))) for x in 節[1:]], '問': i, '否': 否}
    return r
_時背49 = '(?<![\\w./])\\d+ (?:weeks?|days?|months?|years?|hours?) (?:after|before|ago|later|earlier)\\b'

def 倍數總額平分(q):
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = ' '.join(陳)
    mk = re.search('(?i)\\bmaking the (?:total|whole|entire)(?: [a-z]+)? (?:(\\d+(?:\\.\\d+)?) times|twice|triple) (?:as much as|what|the amount) ([A-Z][a-z]+) (?:contributed|added|gave|put in|donated|paid)\\b', 全)
    if not mk:
        return None
    X = mk.group(2)
    ma = re.search(f'\\b{X} (?:added|contributed|gave|put in|donated|paid|chipped in) (\\d+(?:\\.\\d+)?)\\b', 全)
    mN = re.search('(?i)\\b(\\d+) ([a-z]+) (?:decided to |agreed to |each |all )?(?:contribute|chip in|pay|donate|give|put in)[^.]*?\\bequal(?:ly| amount| share)?\\b', 全)
    if not ma or not mN:
        return _拒('倍數總額：讀不出 X 出的錢或平分人數')
    if not re.search('(?i)\\beach\\b', 問) or _數們(問):
        return _拒('倍數總額：問句不是每人')
    if _幹(mN.group(2)) not in {_幹(w) for w in re.findall('[a-z]+', 問.lower())}:
        return _拒('倍數總額：問句的人對不上')
    背 = len(re.findall(_時背49, 全))
    K = _F(mk.group(1)) if mk.group(1) else 2 if 'twice' in mk.group(0).lower() else 3
    用 = 2 + (1 if mk.group(1) else 0) + 背
    if 用 != len(_數們(全)):
        return _拒(f'倍數總額：數字沒吃完 {用}≠{len(_數們(全))}')
    a, N = (_F(ma.group(1)), _F(mN.group(1)))
    總 = K * a
    v = (總 - a) / N
    if v <= 0:
        return _拒('倍數總額：不合理')
    return _ok(v, [f'短句：總額＝{K}×{a}（{X} 出的）＝{總}', f'其他人合計＝{總}−{a}＝{總 - a}', f'所求：每人＝{總 - a}÷{N}＝{v}'])

def _幣值49():
    try:
        import json as _json
        d = _json.load(open(os.path.join(HERE, '知識庫', '換算.json'), encoding='utf-8'))
    except Exception:
        return {}
    表 = d if isinstance(d, list) else next((v for v in d.values() if isinstance(v, list)), [])
    out = {}
    for x in 表:
        if not isinstance(x, dict):
            continue
        詞 = [w.lower() for w in x.get('詞', [])]
        換 = x.get('換算', {})
        if 換.get('單位') == 'cent' and any((w in ('penny', 'nickel', 'dime', 'quarter') for w in 詞)):
            for w in 詞:
                out[_幹(w) if w != 'pennies' else 'penny'] = _F(換['值'])
    return out

def 硬幣帳(q):
    import sympy as sp
    幣 = _幣值49()
    if not 幣:
        return None
    t = 正48(q)
    t = re.sub('(?i)\\btwice\\b', '2 times', t)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    if not re.search('(?i)\\b(?:value|how much money|worth|in dollars|in cents)\\b', 問):
        return None
    全文 = ' '.join((s.strip().rstrip('.') + '.' for s in 陳)) + ' ' + 問
    句們 = [s.strip(' ,.?') for s in re.split('(?<=[.?])\\s+|,\\s*(?=if\\b|and takes\\b|what\\b|how\\b)', 全文) if s.strip(' ,.?')]
    符 = {}

    def 號(w):
        k = _幹(w)
        if k == 'pennie':
            k = 'penny'
        if k not in 幣:
            return None
        符.setdefault(k, sp.Symbol(k, positive=True))
        return k
    關 = []
    錨 = []
    事 = []
    問句 = None
    吃 = 0
    for s in 句們:
        if re.match('(?i)^(?:what|how)\\b', s):
            問句 = s
            continue
        m = re.search('(?i)\\bhas (\\d+(?:\\.\\d+)?) times as many ([a-z]+) as ([a-z]+)$', s)
        if m and 號(m.group(2)) and 號(m.group(3)):
            關.append((號(m.group(2)), _F(m.group(1)), 號(m.group(3))))
            吃 += 1
            continue
        m = re.search('(?i)\\b(?:had|has) (\\d+) ([a-z]+)(?: before .+)?$', s)
        if m and 號(m.group(2)):
            錨.append((號(m.group(2)), _F(m.group(1))))
            吃 += 1
            continue
        m = re.search('(?i)\\b(?:finds|found|gets|got|receives|received|is given|was given) (\\d+(?:\\.\\d+)?) times as many ([a-z]+) as (?:she|he|they) (?:has|had|have)\\b', s)
        if m and 號(m.group(2)):
            事.append((號(m.group(2)), '倍', _F(m.group(1))))
            吃 += 1
            continue
        m = re.search('(?i)\\b(?:finds|found|gets|got|receives|received) (\\d+) (?:more )?([a-z]+)\\b', s)
        if m and 號(m.group(2)):
            事.append((號(m.group(2)), '加', _F(m.group(1))))
            吃 += 1
            continue
        if re.search('(?i)^and takes them\\b|^takes them\\b', s) and (not _數們(s)):
            continue
        if _數們(s) or re.search('(?i)\\b(?:gave|gives|spent|spends|lost|loses|used|uses|ate|sold|buys|bought)\\b', s):
            return _拒(f'硬幣帳：讀不懂：{s}')
    if 問句 is None or 吃 != len(_數們(全文)) or (not 錨):
        return _拒('硬幣帳：數字沒吃完或沒有錨點')
    eqs = [sp.Eq(符[a], K * 符[b]) for a, K, b in 關] + [sp.Eq(符[c], n) for c, n in 錨]
    sol = sp.solve(eqs, list(符.values()), dict=True)
    if len(sol) != 1 or len(sol[0]) != len(符):
        return _拒('硬幣帳：解不唯一')
    量 = {k: Fraction(str(sol[0][s])) for k, s in 符.items()}
    步 = ['起：' + '、'.join((f'{k} {v}' for k, v in 量.items()))]
    for c, 型, k in 事:
        加 = k * 量[c] if 型 == '倍' else k
        量[c] += 加
        步.append(f'{c} ＋{加} → {量[c]}')
    分 = sum((量[c] * 幣[c] for c in 量))
    if re.search('(?i)\\bdollars?\\b', 問句):
        v = 分 / 100
    elif re.search('(?i)\\bcents?\\b', 問句):
        v = 分
    else:
        return _拒('硬幣帳：問句沒說單位')
    return _ok(v, ['短句：' + '；'.join(步), '值：' + '＋'.join((f'{量[c]}×{幣[c]}' for c in 量)) + f'＝{分} 分', f'所求＝{v}'])
_深50 = ContextVar('_深50', default=False)

def 全關50():
    return '--不要A1五十樣板' in sys.argv or os.environ.get('A1五十') == '0'

def _句們50(q):
    return [x.strip() for x in 題文正規.切句(q.strip(), '舊前瞻錢數') if x.strip()]

def _子解50(q2):
    if _深50.get():
        return None
    token = _深50.set(True)
    try:
        import 英文讀解 as E
        存 = list(getattr(E, '_末w', []) or [])
        try:
            r = E.解(q2)
        except Exception:
            r = None
        finally:
            if hasattr(E, '_末w'):
                E._末w[:] = 存
    finally:
        _深50.reset(token)
    if not r or r.get('status') != 'ok' or r.get('推測') or (r.get('value') is None):
        return None
    return r

def _名們50(s):
    return [m.group(0) for m in re.finditer('\\b[A-Z][a-z]+\\b', s) if not _句成.不是人名(m.group(0).lower(), _停名, s, m.start()) and (not re.fullmatch(_期, m.group(0).lower()))]
_出動50 = 'handed|gave|sold|lent|passed|mailed|sent|donated|loaned|shipped'

def _去所有格50(t):
    t = t.strip()
    t = re.sub('(?i)^(?:the )', '', t)
    m = re.fullmatch("([A-Z][a-z]+)(?:'s?(?: [a-z]+){0,2})?", t)
    return m.group(1) if m else None

def _同位50(t):
    return re.sub('\\b(?:[Hh]is|[Hh]er|[Tt]heir) (?:sister|brother|cousin|friend|assistant|neighbor|mother|father|mom|dad|son|daughter|uncle|aunt|classmate|teammate|coworker|colleague|roommate|partner|wife|husband|grandmother|grandfather|grandma|grandpa) ([A-Z][a-z]+)\\b', '\\1', t)
_時50 = {'second': Fraction(1, 3600), 'minute': Fraction(1, 60), 'hour': Fraction(1), 'day': Fraction(24)}

def _時單50(w):
    w = w.lower().rstrip('s')
    return w if w in _時50 else None
_帳說法50 = (('(?i)\\b(?:began (?:his|their)|(?:begins|started|starts) (?:her|his|their)) collection with\\b', 'had'), ('(?i)\\b(?:started|starts) out with\\b|\\balready (?:owned|had|owns|has)\\b|\\bstarted with\\b', 'had'), ('(?i)\\b(?:mailed|sent|handed|presented) (her|him|them)(?: with)?\\b', 'gave \\1'), ('(?i)\\b(?:picked up|purchased|bought|found|got) (\\d+) (?:more|additional|extra)(?: ones)?\\b', 'found \\1 more'))

def _帳句正50(st):
    t = st
    for a, b in _帳說法50:
        t = re.sub(a, b, t)
    t = re.sub('(?i)(\\d+(?: [a-z]+){0,2}?(?: more)?) (?:as|at|for|during|from|in) (?:a |an |the |his |her |their )?[a-z]+(?: [a-z]+){0,2}(?=,|\\.|$)', '\\1', t)
    t = re.sub('(?i)^(?:During|At|On|For) [a-z ]+, ([a-z])', lambda m: m.group(1).upper(), t)
    return t
_說法們50 = ()
for _名, _族 in (('帳外句濾除', '單帳鏈'), ('對戰合計', '合計句'), ('未做補集', '部分比例'), ('包內件數', '單帳鏈'), ('價表換單位', '合計句'), ('關係流出', '單帳鏈'), ('問差說法', '關係網通用'), ('指回代換', '關係網通用'), ('共同時段', '關係網通用'), ('帳後每件', '率乘量'), ('率日時數', '率乘量'), ('百分比分割差', '部分比例'), ('百分比問部分', '部分比例'), ('總額反推單價', '合計句')):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault('說法', []).append(_名)
觸發詞['帳外句濾除'] = {'left', 'remain', 'remaining', 'still', 'now', 'are there', 'how many'}
觸發詞['關係流出'] = {'more', 'fewer'}
觸發詞['問差說法'] = {'surpass', 'exceed', 'larger', 'bigger', 'greater', 'outnumber', 'go beyond'}
觸發詞['指回代換'] = {'than she', 'than he', 'than him', 'than her', 'one', 'brother', 'sister', 'cousin', 'friend', 'there are', 'there were'}
觸發詞['對戰合計'] = {'played'}
觸發詞['未做補集'] = {'not', "didn't", "don't", "weren't", "haven't"}
觸發詞['包內件數'] = {'in each', 'each'}
觸發詞['價表換單位'] = {' to a ', ' to an ', ' to one ', ' is worth '}
觸發詞['共同時段'] = {'same'}
觸發詞['帳後每件'] = {'whole', 'entire', 'every', 'all', 'complete'}
觸發詞['率日時數'] = {'per', 'every', 'an hour', 'a minute', 'a second'}
觸發詞['百分比分割差'] = {'%', 'percent'}
觸發詞['百分比問部分'] = {'percentage', 'percent'}
觸發詞['總額反推單價'] = {'identical', 'matching', 'same price', 'priced equally', 'equally priced', 'same-priced'}

def 全關51():
    return os.environ.get('A1五十一') == '0'
_名詞51 = '(?:[A-Z][a-z]+|[Tt]he [A-Z][a-z]+)'

def _值51(w):
    w = w.lower().strip()
    if w in _個:
        return Fraction(_個[w])
    try:
        return Fraction(w)
    except (ValueError, ZeroDivisionError):
        return None

def 和差(q):
    s = _句們50(q)
    if len(s) < 3:
        return None
    問 = s[-1]
    全 = ' '.join(s[:-1])
    ns = re.findall('(?<![\\w./])(\\d+(?:\\.\\d+)?)(?![\\w/])', 全)
    if not 1 <= len(ns) <= 2 or re.search('\\d', 問):
        return None
    mt = re.search('(?i)\\b(?:combined|in all|in total|altogether|together|a total of|total)\\b', 全)
    mr = re.search(f"({_名詞51}) (?:[a-z]+ed|scored|read|ran|won|got|had|has|made|ate|sold|drew|wrote|grew|caught|took|found) (\\d+|{'|'.join(_個)}) (more|fewer) (?:[a-z]+ ){{0,2}}than ({_名詞51})(?: did)?\\b", 全)
    if not mt or not mr:
        return None
    X, Y = (mr.group(1).replace('the ', 'The '), mr.group(4).replace('the ', 'The '))
    if X == Y or re.search('\\b(?:times|half|twice|percent|%)\\b', 全):
        return None
    合句 = next((x for x in s[:-1] if mt.group(0) in x), '')
    if not (X.split()[-1] in 合句 and Y.split()[-1] in 合句 or (re.search('(?i)\\b(?:they|the two|both)\\b', 合句) and X.split()[-1] in s[0] and (Y.split()[-1] in s[0]))):
        return None
    D = _值51(mr.group(2))
    mN = re.findall('(?<![\\w./])(\\d+(?:\\.\\d+)?)(?![\\w/])', 合句)
    if len(mN) != 1 or len(ns) != (2 if mr.group(2)[0].isdigit() else 1) or D is None:
        return None
    N = Fraction(mN[0])
    mq = re.match(f'[Hh]ow (?:many|much) [a-z ]*?(?:did|does|do|were|was) ({_名詞51})\\b', 問)
    if not mq:
        return None
    Z = mq.group(1).replace('the ', 'The ')
    大 = (N + D) / 2 if mr.group(3) == 'more' else (N - D) / 2
    小 = N - 大
    if Z.split()[-1] == X.split()[-1]:
        v = 大
    elif Z.split()[-1] == Y.split()[-1]:
        v = 小
    else:
        return None
    if v <= 0 or 小 <= 0 or 大 <= 0 or (v.denominator != 1):
        return _拒('和差：解出非正整數')
    return _ok(v, [f"短句：{X}＋{Y}＝{N}；{X}＝{Y}{('＋' if mr.group(3) == 'more' else '−')}{D}", f'{X}＝{大}、{Y}＝{小}', f'所求：{Z}＝{v}'])

def _子解51(q2):
    if _深50.get():
        return None
    token = _深50.set(True)
    try:
        import 英文讀解 as E
        存 = list(getattr(E, '_末w', []) or [])
        try:
            r = E.解(q2)
        except Exception:
            r = None
        finally:
            if hasattr(E, '_末w'):
                E._末w[:] = 存
    finally:
        _深50.reset(token)
    if not r or r.get('status') != 'ok' or r.get('value') is None:
        return None
    if r.get('推測'):
        推 = [str(x) for x in r.get('過程', []) if '推測' in str(x)]
        if not 推 or not all(('生字四類' in x and '各類答案相同' in x for x in 推)):
            return None
    return r
_時詞51 = '\\b(?:tonight|today|yesterday|this morning|this afternoon|this evening|last night|this week|last week)\\b'
_十51 = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}

def _數字化51(t):
    t = re.sub('(?i)\\b(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:-(one|two|three|four|five|six|seven|eight|nine))?\\b', lambda m: str(_十51[m.group(1).lower()] + (_個[m.group(2).lower()] if m.group(2) else 0)), t)
    t = re.sub('(?i)\\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen)\\b(?=\\s+(?:pieces|pounds|bags|boxes|dollars|[a-z]+s)\\b)', lambda m: str(_個[m.group(1).lower()]), t)
    return re.sub('(?<=\\d),(?=\\d{3}\\b)', '', t)
_整單字73 = '(?:purchases?|orders?|total|bill|everything|items?|things?|it|them|that|this|entire|whole|price|cost|sale|goods|merchandise|shopping|groceries|stuff|products?|subtotal|meal|food)'

def _折對象73(後文):
    mo = re.match("(?i)\\s*(?:off|discount|tax|sales tax)?\\s*(?:on|for|off) (?:the |all |all the |his |her |their |its |each |every |any |a |an )?([a-z][a-z'\\-]*)", 後文)
    if not mo:
        return None
    w = mo.group(1).lower()
    return '整' if re.fullmatch(_整單字73, w) else w

def _含稅73(t, m):
    前 = t[max(0, m.start() - 50):m.start()]
    錢 = '(?:\\$\\d[\\d,.]*|\\b\\d[\\d,.]* dollars?\\b)'
    return bool(re.search('(?i)' + 錢 + '[^.?!$]{0,30}?\\b(?:including|inclusive of)\\s+(?:an?\\s+|the\\s+)?$', 前) or (re.match('(?i)\\s*(?:sales )?(?:tax|tip|gratuity)?\\s*(?:included|inclusive)\\b', t[m.end():]) and re.search('(?i)' + 錢 + '[^.?!$]{0,40}$', 前)))
_容器51 = '(?:packs?|packets?|bags?|boxes|box|sheets?|cartons?|cases?|crates?|jars?|bundles?|rolls?|sets?|bottles?|cans?|bunches|bunch|baskets?|trays?|buckets?)'
缺量標記 = '【缺量：每包幾個】'

def 包數缺量(q):
    if 全關51() or _深50.get():
        return None
    s = _句們50(q)
    if len(s) < 2 or '?' not in s[-1]:
        return None
    X = re.match('(?i)how many ([a-z]+)', s[-1])
    if not X:
        return None
    x = _幹(X.group(1).lower())
    全 = ' '.join(s)
    包們 = [m for m in re.finditer(f"(?i)\\b(\\d+|{'|'.join(_個)}) ({_容器51}) of ([a-z]+)\\b", 全) if _幹(m.group(3).lower()) == x]
    if not 包們:
        return None
    for m in 包們:
        容 = m.group(2).lower().rstrip('s')
        容 = 'box' if 容 in ('boxe', 'box') else 'bunch' if 容.startswith('bunche') else 容
        if re.search(f'(?i)\\b(?:each|every|per|a|one|1|the) {容}e?s? (?:of [a-z]+ )?(?:has|have|had|holds?|held|contains?|contained|comes? with|includes?)\\b|\\b\\d+ [a-z]+ (?:in|per) (?:each|every|a|one|1) {容}\\b|\\b{容}e?s? (?:of|with|holding|containing) \\d+\\b|\\b\\d+ [a-z]+ (?:each|apiece)\\b|\\b{容}e?s? (?:that|which) (?:hold|contain|have)\\b|\\bin each\\b|\\bper {容}\\b', 全):
            return None
        if os.environ.get('A1五十九') != '0':
            for mm in re.finditer(f'(?i)\\b\\d+ ([a-z]+) (?:in|on|inside|per) (?:each|every|a|one|1|the) {容}e?s?\\b|\\b\\d+ ([a-z]+) per {容}\\b', 全):
                if _幹((mm.group(1) or mm.group(2)).lower()) == x:
                    return None
    return (f'缺量·包數缺量', {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': f"{缺量標記}題目用「{包們[0].group(0)}」進出 {X.group(1)}，沒給每{包們[0].group(2).rstrip('s')}幾個（缺資訊，不交後備路）", '過程': [f"{缺量標記}{包們[0].group(0)}：每{包們[0].group(2).rstrip('s')}幾個沒給 → 缺資訊，拒答（不猜、不交後備路）"]})
_長寬53 = '(?i)\\b(?:length|width|lengthwise|widthwise|long way|short way|side to side|end to end)\\b'

def _速度旁觀53(t):
    s = _句們50(t)
    if len(s) < 4:
        return (t, [])
    主 = lambda st: (re.match('([A-Z][a-z]+)\\b', st) or [None, None])[1]
    m0 = re.match('(?:A [a-z ]+ (?:captained|driven|steered|rowed) by )?([A-Z][a-z]+)\\b', s[0])
    if not m0 or not re.search('(?i)\\d+(?:\\.\\d+)? (?:mph|miles? per hour|km/h)', s[0]):
        return (t, [])
    P = m0.group(1)
    if P in ('A', 'An', 'The', 'It', 'She', 'He'):
        return (t, [])
    拿, 旁人 = ([], set())
    for i, st in enumerate(s[:-1]):
        if i == 0:
            continue
        n = 主(st)
        if n and n != P and (n not in ('It', 'She', 'He', 'They', 'Sailing', 'Going', 'Crossing', 'Paddling', 'Rowing')) and re.fullmatch('(?i)[A-Z][a-z]+ [a-z]+(?: a [a-z]+)? at \\d+(?:\\.\\d+)? (?:mph|miles? per hour)\\.', st):
            拿.append(i)
            旁人.add(n)
            continue
        mi = re.fullmatch(f'{P} (?:waves|nods|smiles|signals|shouts|calls|winks|points|looks|glances|calls out|waved|nodded|smiled|signaled)(?: to| at)? ([A-Z][a-z]+)(?: [a-z ]+)?\\.', st)
        if mi:
            拿.append(i)
            旁人.add(mi.group(1))
    if not 拿 or not 旁人:
        return (t, [])
    for i in 拿:
        if re.search(_長寬53, s[i]):
            return (t, [])
    for i, st in enumerate(s):
        if i in 拿:
            continue
        if any((re.search(f'\\b{b}\\b', st) for b in 旁人)):
            return (t, [])
        if re.search(_長寬53, st) and i > 0:
            n = 主(st)
            if n == P:
                continue
            前 = s[i - 1]
            if i - 1 in 拿 and 主(前) != P:
                return (t, [])
    留 = [st for i, st in enumerate(s) if i not in 拿]
    return (' '.join(留), [s[i] for i in 拿])
_說法們51 = ()
觸發詞['速度面積改寫'] = {'lengthwise', 'widthwise', 'half an hour', 'an hour and a half', 'quarter of an hour', 'quarters of an hour', 'from one end', 'from one side', 'compute', 'find', 'calculate', 'determine', 'waves', 'nods', 'smiles', 'signals', 'shouts', 'winks', 'glances', 'points', 'mph'}
_說法族49['速度面積改寫'] = '率乘量'
觸發詞['面積塗層'] = {'square'}
_說法族49['面積塗層'] = '率乘量'
觸發詞['價表折稅'] = {'%'}
_說法族49['價表折稅'] = '合計句'
觸發詞['其餘帳'] = {'rest', 'remainder', 'left', 'remaining'}
for _名, _族 in (('和差', '合計句'), ('修飾改寫', '關係網通用'), ('式差問', '關係網通用'), ('百分比剩餘鏈', '部分比例'), ('其餘帳', '單帳鏈')):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault('說法', []).append(_名)
觸發詞['和差'] = {'more', 'fewer'}
觸發詞['修飾改寫'] = {'friend', 'brother', 'sister', 'cousin', 'classmate', 'neighbor', 'than she did', 'than he did', 'tonight', 'today', 'yesterday', ' of her ', ' of his ', ', '}
觸發詞['式差問'] = {'half', 'third', 'quarter', 'twice', 'times'}
觸發詞['百分比剩餘鏈'] = {'%', 'half', 'third', 'quarter', 'fourth', 'fifth', '/'}

def 全關52():
    return os.environ.get('A1五十二') == '0'
_倍詞52 = {'twice': 2, 'double': 2, 'triple': 3, 'thrice': 3}

def _幹52(w):
    w = w.lower()
    for suf in ('ing', 'ed', 'es', 'e', 's'):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[:-len(suf)]
    return w
_親52 = '(?:brother|sister|cousin|friend|neighbor|classmate|teammate|roommate)'

def 無名親屬(q):
    if _深50.get():
        return None
    ms = list(re.finditer(f'\\b(?:[Hh]is|[Hh]er|[Tt]heir) ({_親52})\\b(?! [A-Z][a-z]+)', q))
    if len(ms) < 2 or len({m.group(1) for m in ms}) != 1:
        return None
    if re.search(f'\\b{ms[0].group(1)}s\\b|\\b(?:[Hh]is|[Hh]er|[Tt]heir) (?:other|older|younger) {ms[0].group(1)}', q):
        return None
    名 = set(_名們50(q)) - {'How', 'What', 'His', 'Her', 'Their'}
    if len(名) != 1:
        return None
    if os.environ.get('A1五十三') != '0' and re.search('(?i)\\b(?:splits?|shares?|shared|divides?|divided|eating|ate|eats|gives?|gave|hands?|handed)\\b', q):
        return None
    代 = ms[0].group(1).capitalize()
    q2 = re.sub(f'\\b(?:[Hh]is|[Hh]er|[Tt]heir) {ms[0].group(1)}\\b(?! [A-Z][a-z]+)', 代, q)
    r = _子解51(q2)
    if r is None or Fraction(r['value']) <= 0:
        return _拒('無名親屬：改寫後重讀仍拒')
    return _ok(r['value'], [f'說法改寫〔無名親屬〕：his {ms[0].group(1)}＝同一個人 {代}', '改寫後重讀：' + q2] + [str(x) for x in r.get('過程', [])][-6:])
_K詞52 = {'twice': '2', 'double': '2', 'half': '1/2', 'one-half': '1/2', 'a third': '1/3', 'one-third': '1/3', 'one third': '1/3', 'a quarter': '1/4', 'one-quarter': '1/4', 'one-fourth': '1/4', 'three times': '3', 'four times': '4', 'five times': '5'}
_時換52 = {('hour', 'minute'): 60, ('minute', 'second'): 60, ('day', 'hour'): 24, ('week', 'day'): 7}

def _換52(a, b):
    a, b = (a.rstrip('s'), b.rstrip('s'))
    if a == b:
        return Fraction(1)
    if (a, b) in _時換52:
        return Fraction(_時換52[a, b])
    if (b, a) in _時換52:
        return Fraction(1, _時換52[b, a])
    return None
_週52 = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
_K詞改52 = {'double': 'twice', 'twice': 'twice', 'three times': 'three times', 'four times': 'four times', 'five times': 'five times'}
觸發詞['多人比較說法'] = {'each', 'too', 'as well', 'the amount', 'the number of', 'the remaining', 'and plus', 'asks for', 'years older in the future', 'is asked'}
_說法族49['多人比較說法'] = '關係網通用'
族來源.setdefault('關係網通用', {}).setdefault('說法', []).append('多人比較說法')
_說法們52 = (('無名親屬', 無名親屬),)
觸發詞['那倍合計'] = {'times that', 'twice that', 'double that'}
觸發詞['等分取部分'] = {'equal parts', 'equal pieces', 'equal portions', 'equal sections'}
觸發詞['其餘未知'] = {'the remaining'}
觸發詞['升到目標'] = {'degrees'}
for _名, _族 in (('那倍合計', '率乘量'), ('等分取部分', '總量分配'), ('其餘未知', '單帳鏈'), ('升到目標', '率乘量')):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault('說法', []).append(_名)
觸發詞['價格子句'] = {', which'}
_說法族49['價格子句'] = '合計句'
族來源.setdefault('合計句', {}).setdefault('說法', []).append('價格子句')
觸發詞['分項時數合計'] = {'spends'}
觸發詞['週日均高'] = {'average'}
觸發詞['長度比較'] = {'longer', 'shorter'}
for _名, _族 in (('分項時數合計', '合計句'), ('週日均高', '率乘量'), ('長度比較', '關係網通用')):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault('說法', []).append(_名)
觸發詞['問句情態'] = {' must '}
觸發詞['省略比較'] = {'as long'}
觸發詞['百分比其餘反推'] = {'%'}
觸發詞['線性增長'] = {'every', 'each'}
for _名, _族 in (('分裝箱寬', '總量分配'), ('兩段工時倍', '率乘量'), ('取走說法', '單帳鏈'), ('無名親屬', '關係網通用'), ('那量倍', '單帳鏈'), ('問句情態', '單帳鏈'), ('省略比較', '關係網通用'), ('百分比其餘反推', '部分比例'), ('線性增長', '率乘量')):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault('說法', []).append(_名)
觸發詞['分裝箱寬'] = {'in each', 'each'}
觸發詞['兩段工時倍'] = {'twice', 'double', 'triple', 'thrice', 'times'}
觸發詞['取走說法'] = {'at first', 'originally', 'at the start', 'at the beginning', 'in the beginning', 'to begin with', 'initially'}
觸發詞['無名親屬'] = {'brother', 'sister', 'cousin', 'friend', 'neighbor', 'classmate', 'teammate', 'roommate'}
觸發詞['那量倍'] = {'that amount', 'that number', 'that many', 'that quantity'}

def 全關53():
    return os.environ.get('A1五十三') == '0'

def 句型改寫53(q):
    if _深50.get() or _深53.get():
        return None
    s = _句們50(q)
    if len(s) < 2:
        return None
    改 = []
    新 = []
    人帳 = {}
    for i, st in enumerate(s):
        t = st
        尾 = i == len(s) - 1
        t2 = re.sub('^(?:However, then|However,|But then,?|And then,?) ([A-Za-z])', lambda m: m.group(1).upper(), t)
        if t2 != t:
            改.append('句首轉折詞')
            t = t2
        if not 尾 and re.match('If [a-z]+ ', t) and t.endswith('.') and (',' not in t):
            t = t[3].upper() + t[4:]
            改.append('If 陳述句')
        mt = re.fullmatch('It (?:grows|stands|is|measures) (\\d+(?:\\.\\d+)?) (feet|foot|inches|meters|centimeters|yards) (taller|shorter|longer|higher) than (the [A-Z][a-z]+(?: [A-Z][a-z]+)*)(?: (?:beside|next to|near) it)?\\.', t)
        if mt and 新 and (not re.search('\\d', 新[-1])):
            mp = re.match('(The [A-Z][a-z]+(?: [A-Z][a-z]+)*) is the [a-z]+est\\b', 新[-1])
            if mp:
                新.pop()
                t = f'{mp.group(1)} is {mt.group(1)} {mt.group(2)} {mt.group(3)} than {mt.group(4)}.'
                改.append('代稱比高')
        m = re.search('\\b(\\d+) ([a-z]+) ((?:in|at|on) (?:his|her|their|the) [a-z]+) and (\\d+) ((?:in|at|on) (?:his|her|their|the) [a-z]+)\\b', t)
        if m:
            X1 = m.group(2) if m.group(4) != '1' else _A46()._A42()._單(m.group(2))
            t = t[:m.start(4)] + f'{m.group(4)} {X1} ' + t[m.start(5):]
            改.append('省略物名')
        m = re.search('^If (?:they|these|those) (?:cost|costs|are) \\$(\\d+(?:\\.\\d+)?) each, ', t)
        物們 = {_A46()._A42()._單(x) for x in re.findall('\\b\\d+(?:\\.\\d+)? ([a-z]+)\\b', ' '.join(新))}
        if m and len(物們) == 1 and (not re.search('\\d', t[:m.start()])):
            X = next(iter(物們))
            t = f'If each {X} costs ${m.group(1)}, ' + t[m.end():]
            改.append('代稱單價')
        m = re.search('\\b(\\d+) ([a-z]+) about [a-z]+(?: [a-z]+)? and (\\d+) \\2 about [a-z]+(?: [a-z]+)?(?=[.,]| and )', t)
        if m and (not re.fullmatch('(?:cups?|pounds?|ounces?|grams?|kilograms?|liters?|gallons?|boxes|bags?|packs?|bottles?|cans?|jars?|pieces?|slices?|pairs?|dozens?)', m.group(2))):
            t = t[:m.start()] + f'{int(m.group(1)) + int(m.group(3))} {m.group(2)}' + t[m.end():]
            改.append('同物併計')
        mh = re.fullmatch('([A-Z][a-z]+) has (?:a collection of )?(\\d+) ([a-z]+(?: [a-z]+)?)\\.', t)
        if mh:
            人帳[mh.group(1)] = (int(mh.group(2)), mh.group(3).split()[-1])
        mr = re.fullmatch('([A-Z][a-z]+) has (\\d+) (more|fewer) ([a-z]+) than ([A-Z][a-z]+)(?: and ([A-Z][a-z]+)(?: combined| together)?)?\\.', t)
        if mr and (not 尾) and (i + 1 < len(s) - 1) and re.match(f'(?:However, then |Then |But then )?{mr.group(1)}\\b', s[i + 1]):
            錨 = [mr.group(5)] + ([mr.group(6)] if mr.group(6) else [])
            if all((a in 人帳 and _同51(人帳[a][1], mr.group(4)) for a in 錨)):
                N = sum((人帳[a][0] for a in 錨))
                v = N + int(mr.group(2)) if mr.group(3) == 'more' else N - int(mr.group(2))
                if v > 0:
                    t = f'{mr.group(1)} has {v} {mr.group(4)}.'
                    人帳[mr.group(1)] = (v, mr.group(4))
                    改.append('關係先解')
                    if all((not any((re.search(f'\\b{a}\\b', x) for x in s[i + 1:])) for a in 錨)):
                        新 = [x for x in 新 if not any((re.match(f'{a} has ', x) for a in 錨))]
        新.append(t)
    if not 改:
        return None
    t = ' '.join(新)
    r = _子解53(t)
    if r is None or Fraction(r['value']) <= 0:
        return None
    o = _ok(r['value'], [f"說法改寫〔{'／'.join(dict.fromkeys(改))}〕", '改寫後重讀：' + t] + [str(x) for x in r.get('過程', [])][-6:])
    if r.get('推測'):
        o['推測'] = r['推測']
    return o
_深53 = ContextVar('_深53', default=False)

def _子解53(q2):
    if _深53.get():
        return None
    token = _深53.set(True)
    try:
        import 英文讀解 as E
        存 = list(getattr(E, '_末w', []) or [])
        try:
            r = E.解(q2)
        except Exception:
            r = None
        finally:
            if hasattr(E, '_末w'):
                E._末w[:] = 存
    finally:
        _深53.reset(token)
    if not r or r.get('status') != 'ok' or r.get('value') is None:
        return None
    if r.get('推測'):
        推 = [str(x) for x in r.get('過程', []) if '推測' in str(x)]
        if not 推 or not all(('上位詞' in x or ('生字四類' in x and '各類答案相同' in x) for x in 推)):
            return None
    return r

def _同51(a, b):
    a, b = (a.lower().rstrip('s'), b.lower().rstrip('s'))
    return a == b or a.endswith(' ' + b) or b.endswith(' ' + a)
_全數53 = lambda t: re.findall('(?<![\\w./$])\\d+(?:\\.\\d+)?(?![\\w/])', t)
_實53 = '((?:[Bb]ucket|[Bb]ox|[Bb]asket|[Bb]ag|[Jj]ar|[Tt]eam|[Cc]lass|[Gg]roup|[Ss]helf|[Tt]ank) [A-Z]\\b|[A-Z][a-z]+)'

def 鏈式多少合計(q):
    t = _數字化51(re.sub('\\s+', ' ', q.strip()))
    s = _句們50(t)
    if len(s) < 2:
        return None
    問 = s[-1]
    mi = re.match('If ([^,]+), (how many .+\\?)$', 問)
    文 = ' '.join(s[:-1]) + (' ' + mi.group(1) + '.' if mi else '')
    問 = mi.group(2) if mi else 問
    mq = re.match('(?i)how many ((?:pieces of )?[a-z]+) (?:are|do|did|were) .*\\b(?:in all|altogether|in total|total|combined)\\b', 問)
    if not mq:
        return None
    單 = _A46()._A42()._單
    X = 單(mq.group(1).split()[-1])
    關 = [(m.group(1).lower(), Fraction(m.group(2)) * (1 if m.group(3) == 'more' else -1), 單(m.group(4).split()[-1]), m.group(5).lower()) for m in re.finditer(f'{_實53} has (\\d+) (more|fewer) ((?:pieces of )?[a-z]+) than {_實53}', 文)]
    錨 = [(m.group(1).lower(), Fraction(m.group(2)), 單(m.group(3).split()[-1])) for m in re.finditer(f'{_實53} has (\\d+) ((?:pieces of )?[a-z]+)\\b', 文) if m.group(3) not in ('more', 'fewer', 'less')]
    if len(關) < 2 or len(錨) != 1 or any((r[2] != X for r in 關)) or (錨[0][2] != X):
        return None
    實 = {r[0] for r in 關} | {r[3] for r in 關} | {錨[0][0]}
    開 = re.match('(\\d+) [a-z]+ (?:are|hold|contain|have)\\b', 文)
    if len(_全數53(文)) != len(關) + 1 + (1 if 開 and int(開.group(1)) == len(實) else 0):
        return None
    值 = {錨[0][0]: 錨[0][1]}
    for _ in range(len(關) + 1):
        for a, k, _x, b in 關:
            if b in 值 and a not in 值:
                值[a] = 值[b] + k
            elif a in 值 and b not in 值:
                值[b] = 值[a] - k
    實 = {r[0] for r in 關} | {r[3] for r in 關} | {錨[0][0]}
    if set(值) != 實 or any((v <= 0 for v in 值.values())):
        return None
    for a, k, _x, b in 關:
        if 值[a] - 值[b] != k:
            return None
    mn = re.search('\\b(?:all|the) (\\d+)\\b', 問)
    if mn and int(mn.group(1)) != len(實):
        return None
    v = sum(值.values())
    return _ok(v, ['短句：' + '；'.join((f'{k}＝{x}' for k, x in 值.items())), f'所求：合計＝{v}'])
_說法們53 = (('句型改寫53', 句型改寫53), ('鏈式多少合計', 鏈式多少合計))
觸發詞['鏈式多少合計'] = {'more', 'fewer'}
_說法族49['鏈式多少合計'] = '關係網通用'
族來源.setdefault('關係網通用', {}).setdefault('說法', []).append('鏈式多少合計')
觸發詞['包裝件數'] = {'packs of', 'boxes of', 'bags of', 'cases of', 'come in'}
觸發詞['量和除率'] = {'per minute', 'per hour', 'a minute', 'an hour', 'per day'}
觸發詞['產率天數'] = {'how many days'}
for _名, _族 in (('包裝件數', '合計句'), ('量和除率', '率乘量'), ('產率天數', '率乘量')):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault('說法', []).append(_名)
觸發詞['合力率'] = {'each round', 'per minute', 'per hour', 'a week', 'a day', 'per day', 'per week', 'an hour', 'a minute'}
觸發詞['目標差額'] = {'so far', 'already'}
for _名, _族 in (('合力率', '率乘量'), ('目標差額', '合計句')):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault('說法', []).append(_名)
觸發詞['句型改寫53'] = {'if ', 'however', ' and ', 'then', 'more', 'fewer', 'taller', 'shorter'}
觸發詞['日率日數'] = {'each day', 'every day', 'a day', 'per day'}
觸發詞['共耗天數'] = {'last'}
觸發詞['頻率倍'] = {'often'}
for _名, _族 in (('句型改寫53', '單帳鏈'), ('日率日數', '率乘量'), ('共耗天數', '率乘量'), ('頻率倍', '關係網通用')):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault('說法', []).append(_名)

def 全關54():
    return os.environ.get('A1五十四') == '0'
_深54 = ContextVar('_深54', default=False)

def _子解54(q2):
    if _深54.get():
        return None
    token = _深54.set(True)
    try:
        import 英文讀解 as E
        存 = list(getattr(E, '_末w', []) or [])
        try:
            r = E.解(q2)
        except Exception:
            r = None
        finally:
            if hasattr(E, '_末w'):
                E._末w[:] = 存
    finally:
        _深54.reset(token)
    if not r or r.get('status') != 'ok' or r.get('value') is None or r.get('推測'):
        return None
    return r
_量詞54 = {'twice': 2, 'double': 2, 'triple': 3, 'thrice': 3}
_長單54 = 'meters?|metres?|feet|foot|inches|inch|centimeters?|cm|yards?'
_序54 = {'first': 1, 'one': 1, 'second': 2, 'another': 2, 'third': 3, 'fourth': 4, 'fifth': 5}
_綱54 = {'second': ('時', Fraction(1, 60)), 'minute': ('時', Fraction(1)), 'hour': ('時', Fraction(60)), 'day': ('時', Fraction(1440)), 'week': ('時', Fraction(10080)), 'year': ('時', Fraction(10080 * 52)), 'inch': ('長', Fraction(1)), 'foot': ('長', Fraction(12)), 'yard': ('長', Fraction(36)), 'mile': ('長', Fraction(63360)), 'cup': ('容', Fraction(1)), 'pint': ('容', Fraction(2)), 'quart': ('容', Fraction(4)), 'gallon': ('容', Fraction(16)), 'gram': ('重', Fraction(1)), 'kilogram': ('重', Fraction(1000)), '$': ('錢', Fraction(1)), 'dollar': ('錢', Fraction(1)), 'cent': ('錢', Fraction(1, 100))}
_數54 = '(\\$?(?:\\d+/\\d+|\\d+(?:\\.\\d+)?|\\.\\d+))'
_助54 = {'do', 'does', 'did', 'are', 'is', 'were', 'was', 'will', 'would', 'can', 'could', 'has', 'have', 'had', 'should', 'must', 'of', 'in', 'to', 'per', 'a', 'an', 'each', 'for', 'on', 'at', 'from', 'every', 'and', 'with', 'by', 'there', 'he', 'she', 'they', 'it', 'we', 'you'}

def _值54(x):
    x = x.lstrip('$')
    try:
        return Fraction(x)
    except (ValueError, ZeroDivisionError):
        return None

def _詞54(w):
    w = w.lower().strip()
    if w in ('$', 'dollars', 'dollar'):
        return '$'
    w = _單(w)
    return {'feet': 'foot', 'hr': 'hour', 'hrs': 'hour', 'min': 'minute', 'mins': 'minute', 'kg': 'kilogram', 'lb': 'pound', 'cents': 'cent'}.get(w, w)

def _吐量綱(q, 量, 號, 倍, 歸, 目歸):
    if not 合計句吐表開():
        return None
    try:
        import 事實旁路 as FB
        k = Fraction(1)
        for (_值, u), e in zip(量, 號):
            k *= 歸(u)[0] ** e
        k = k / 目歸[0]
        行 = ['# 來源：A1四十七 率乘量·量綱鏈54（每個量帶單位，率相乘、單位消成所求；求解前吐表，計算交因果模擬）']
        乘, 除 = ([], [])
        格 = next((i for i, ((_v, u), e) in enumerate(zip(量, 號), 1) if e == 1 and len(u) == 1 and (list(u.values())[0] == 1)), None)
        for i, ((值, u), e) in enumerate(zip(量, 號), 1):
            if i == 格:
                行 += ['名 人1 = 帳主 ; 人', FB.名行('物1', next(iter(u)), '可分'), f't0 量(人1, 物1, {FB.字(值)})']
                乘.append('人1.物1@t0')
                continue
            行.append(f'量 q{i} = {FB.字(值)} ; ' + ' '.join((f'{w}^{p}' for w, p in u.items())))
            (乘 if e == 1 else 除).append(f'q{i}')
        for j, f in enumerate(倍, 1):
            行.append(f'量 f{j} = {FB.字(f)} ; 倍數（by a factor of）')
            乘.append(f'f{j}')
        if k != 1:
            行.append(f'量 k1 = {FB.字(k)} ; 單位換算（同量綱換成所求單位，常識單位表）')
            乘.append('k1')
        行.append('問 ' + ' * '.join(乘) + ''.join((f' / {x}' for x in 除)))
        表 = '\n'.join(行) + '\n'
        FB.吐(q, 'A1四十七:量綱鏈54', 表)
        return 表
    except Exception:
        return None

def 量綱鏈54(q):
    import itertools
    import 英文樣板_A1三十五 as A35
    t = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', A35.正規(q))
    s = _句們50(t)
    if len(s) < 2 or not ('?' in s[-1] or re.match('(?i)(?:if [^,]+, )?(?:calculate|find|determine|compute)\\b', s[-1])):
        return None
    問 = s[-1]
    全數 = [m for m in re.finditer('(?<![\\w/.])\\$?(?:\\d+/\\d+|\\d+(?:\\.\\d+)?|\\.\\d+)(?![\\w/])', t)]
    if not 2 <= len(全數) <= 5:
        return None
    用號 = set()
    量 = []

    def _號(pos):
        return next((i for i, x in enumerate(全數) if x.start() <= pos < x.end()), None)

    class _用集:

        def __contains__(self, pos):
            return _號(pos) in 用號

        def add(self, pos):
            i = _號(pos)
            if i is not None:
                用號.add(i)

        def update(self, ps):
            for p in ps:
                self.add(p)
    用 = _用集()

    def 取(m, gi):
        用.add(m.start(gi))

    def _物(a, b):
        if b and b.lower() not in ('of', 'in', 'to', 'per', 'a', 'an', 'each', 'for', 'on', 'at', 'from', 'every', 'and', 'with', 'by'):
            return b
        return a
    月天 = None
    for m in re.finditer(f'\\b{_數54}[- ]day months?\\b', t):
        月天 = _值54(m.group(1))
        取(m, 1)
    for m in re.finditer(f'(?i)\\bto (?:produce|make|bake|build|create) (?:1|one|a|an) (?:[a-z]+ )?([a-z]+), [^.?]*?\\bneeds? {_數54} ([a-z]+)\\b', t):
        量.append((_值54(m.group(2)), {_詞54(m.group(3)): 1, _詞54(m.group(1)): -1}))
        取(m, 2)
        用.update((x.start() for x in 全數 if m.start() <= x.start() < m.start(2)))
    for m in re.finditer(f'(?:^|(?<=[.?!] ))(?:Every|Each|During (?:1|one|an?)) ([a-z]+),? [^.?]*?{_數54} ([a-z]+)(?: ([a-z]+))?\\b', t):
        if m.start(2) in 用 or _詞54(m.group(1)) not in _綱54 or _綱54[_詞54(m.group(1))][0] != '時':
            continue
        量.append((_值54(m.group(2)), {_詞54(_物(m.group(3), m.group(4))): 1, _詞54(m.group(1)): -1}))
        取(m, 2)
        用.update((x.start() for x in 全數 if m.start() <= x.start() < m.start(2)))
    for m in re.finditer(f'(?:^|(?<=[.?!] ))(?:Every|Each) ([a-z]+) (?:has|have|contains|holds|is made up of|consists of|needs|requires|uses) {_數54} ([a-z]+)(?: ([a-z]+))?(?: ([a-z]+))?\\b', t):
        if m.start(2) in 用:
            continue
        物 = _物(m.group(3), m.group(4))
        if m.group(5) and m.group(4) and (m.group(5).lower() not in _助54) and (m.group(4).lower() not in _助54):
            物 = m.group(5)
        量.append((_值54(m.group(2)), {_詞54(物): 1, _詞54(m.group(1)): -1}))
        取(m, 2)
    for m in re.finditer(f'\\b{_數54} ([a-z]+)\\b[a-z ]*? every {_數54} ([a-z]+)\\b', t):
        if m.start(1) in 用 or m.start(3) in 用 or _詞54(m.group(4)) not in _綱54:
            continue
        v1, v2 = (_值54(m.group(1)), _值54(m.group(3)))
        量.append((v1 / v2, {_詞54(m.group(2)): 1, _詞54(m.group(4)): -1}))
        取(m, 1)
        取(m, 3)
    for m in re.finditer(f'(?i)\\beach ([a-z]+) is {_數54} ([a-z]+)\\b', t):
        if m.start(2) in 用:
            continue
        量.append((_值54(m.group(2)), {_詞54(m.group(3)): 1, _詞54(m.group(1)): -1}))
        取(m, 2)
    for m in re.finditer(f'\\b{_數54} ([a-z]+)(?: ([a-z]+))? per {_數54} ([a-z]+)\\b', t):
        if m.start(1) in 用 or m.start(4) in 用:
            continue
        量.append((_值54(m.group(1)) / _值54(m.group(4)), {_詞54(_物(m.group(2), m.group(3))): 1, _詞54(m.group(5)): -1}))
        取(m, 1)
        取(m, 4)
    for m in re.finditer(f'\\btakes? {_數54} ([a-z]+) to [a-z]+ {_數54} ([a-z]+)\\b', t):
        if m.start(1) in 用 or m.start(3) in 用 or _詞54(m.group(2)) not in _綱54:
            continue
        量.append((_值54(m.group(3)) / _值54(m.group(1)), {_詞54(m.group(4)): 1, _詞54(m.group(2)): -1}))
        取(m, 1)
        取(m, 3)
    for m in re.finditer(f'(?i)\\bthe population of (?:[A-Z][a-z]+ ?)+ (?:is|was) {_數54}\\b', t):
        if m.start(1) in 用:
            continue
        量.append((_值54(m.group(1)), {'person': 1}))
        取(m, 1)
    for m in re.finditer(f'\\b{_數54} ([a-z]+)(?: of [a-z]+)? (?:per|a|an|each) ([a-z]+)\\b', t):
        if m.start(1) in 用 or _詞54(m.group(3)) in ('lot', 'bit', 'few', 'total', 'couple'):
            continue
        X = '$' if m.group(1).startswith('$') else _詞54(m.group(2))
        if m.group(1).startswith('$'):
            量.append((_值54(m.group(1)), {'$': 1, _詞54(m.group(2)): -1}))
        else:
            量.append((_值54(m.group(1)), {X: 1, _詞54(m.group(3)): -1}))
        取(m, 1)
    for m in re.finditer('\\$((?:\\d+(?:\\.\\d+)?|\\.\\d+)) (?:per|a|an|each) ([a-z]+)\\b', t):
        if m.start(1) in 用:
            continue
        量.append((_值54(m.group(1)), {'$': 1, _詞54(m.group(2)): -1}))
        用.add(m.start(1))
    倍 = []
    for m in re.finditer(f'\\bby a factor of {_數54}\\b', t):
        倍.append(_值54(m.group(1)))
        取(m, 1)
    for m in re.finditer(f'\\b(?:for|in|during|over) {_數54} ([a-z]+)\\b', t):
        if m.start(1) in 用 or _詞54(m.group(2)) not in _綱54:
            continue
        量.append((_值54(m.group(1)), {_詞54(m.group(2)): 1}))
        取(m, 1)
    for m in re.finditer(f'\\b{_數54} ([a-z]+)(?: ([a-z]+))?\\b', t):
        if m.start(1) in 用 or m.group(2) in ('times', 'more', 'less', 'fewer', 'percent', 'of', 'and', 'or'):
            continue
        量.append((_值54(m.group(1)), {_詞54(_物(m.group(2), m.group(3)) if (m.group(3) or '').lower() not in _助54 else m.group(2)): 1}))
        取(m, 1)
    if len(用號) != len(全數) or not 量 or any((v is None or v <= 0 for v, _ in 量)):
        return None
    if len(量) == 1 and (not 倍) and (len(量[0][1]) != 2):
        return None
    if not any((len(u) == 2 for _, u in 量)):
        return None
    if re.search('(?i)\\b(?:half|third|thirds|fourth|fourths|quarter|fifth|percent|twice|double|triple|more|less|fewer|left|remain|remaining|rest|sold|gave|lost|ate|spent|total of)\\b|%', t):
        return None
    if len(set(_名們50(t)) - {'How', 'What', 'If', 'Each', 'Every', 'During', 'To', 'The', 'A', 'An', 'In', 'At', 'Making'}) > 1:
        return None
    for w in re.findall('(?i)\\b(?:every|each|per|a|an) (second|minute|hour|day|week|month|year)s?\\b', t):
        if not any((_詞54(w) in u for _, u in 量)) and _詞54(w) not in {_詞54(x) for x in re.findall('[a-z]+', 問.lower())}:
            return None
    mq = re.search('(?i)\\bhow many ([a-z]+(?: [a-z]+)?)(?: of [a-z]+)? .*?(?:\\b(?:a|per|each|an) ([a-z]+))?\\?$', 問) or re.search('(?i)\\btotal number of ([a-z]+(?: [a-z]+)?)\\b.*?(?:\\bin (?:a|an|one) ([a-z]+))?[.?]$', 問)
    if mq and mq.group(2) and (mq.group(2).lower() in ('lot', 'bit', 'few', 'total', 'couple', 'row')):
        return None
    if mq:
        w = mq.group(1).split()
        所物 = w[1] if len(w) == 2 and w[1].lower() not in _助54 and (w[1].lower() not in ('of',)) else w[0]
    錢問 = re.search('(?i)\\bhow much (?:money )?(?:does|did|will|would|can) (?:he|she|they|it|[A-Z][a-z]+) (?:make|earn|get|spend|pay)\\b.*?(?:\\b(?:a|per|each|an) ([a-z]+))?\\?$', 問)
    if mq:
        目 = {_詞54(所物): 1}
        if mq.group(2):
            目[_詞54(mq.group(2))] = 目.get(_詞54(mq.group(2)), 0) - 1
    elif 錢問:
        目 = {'$': 1}
        if 錢問.group(1):
            目[_詞54(錢問.group(1))] = -1
    else:
        return None
    有週 = any(('week' in u for _, u in 量))

    def 歸(u):
        k, d = (Fraction(1), {})
        for w, e in u.items():
            if w == 'month':
                if 月天:
                    kk = 月天 * 1440
                elif 有週:
                    kk = Fraction(4 * 10080)
                else:
                    return None
                k *= kk ** e
                d['時'] = d.get('時', 0) + e
            elif w in _綱54:
                g, kk = _綱54[w]
                k *= kk ** e
                d[g] = d.get(g, 0) + e
            else:
                d[w] = d.get(w, 0) + e
        return (k, {a: b for a, b in d.items() if b})
    目歸 = 歸(目)
    if 目歸 is None:
        return None
    同綱 = {_綱54[a][0] for a, ea in 目.items() for b, eb in 目.items() if a != b and ea * eb < 0 and (a in _綱54) and (b in _綱54) and (_綱54[a][0] == _綱54[b][0])} if os.environ.get('讀英文十三同綱率', '1') != '0' else set()

    def 同綱壞(號):
        for g in 同綱:
            正 = 負 = 0
            for (_, u), e in zip(量, 號):
                for w, x in u.items():
                    if w in _綱54 and _綱54[w][0] == g:
                        正 += max(0, x * e)
                        負 += max(0, -x * e)
            if 正 != sum((x for w, x in 目.items() if w in _綱54 and _綱54[w][0] == g and (x > 0))) or 負 != sum((-x for w, x in 目.items() if w in _綱54 and _綱54[w][0] == g and (x < 0))):
                return True
        return False
    解們 = []
    for 號 in itertools.product((1, -1), repeat=len(量)):
        k, d, v = (Fraction(1), {}, Fraction(1))
        壞 = False
        for (值, u), e in zip(量, 號):
            r = 歸(u)
            if r is None:
                壞 = True
                break
            v *= 值 ** e
            k *= r[0] ** e
            for a, b in r[1].items():
                d[a] = d.get(a, 0) + b * e
        if 壞:
            continue
        d = {a: b for a, b in d.items() if b}
        if d == 目歸[1] and (not (同綱 and 同綱壞(號))):
            解們.append((號, v * k / 目歸[0]))
        if all((e == 1 for e in 號)) and 解們:
            break
    if not 解們:
        return None
    if not all((e == 1 for e in 解們[0][0])) and len({x[1] for x in 解們}) != 1:
        return None
    號, v = 解們[0]
    for k in 倍:
        v *= k
    if v <= 0:
        return None
    _吐量綱(q, 量, 號, 倍, 歸, 目歸)
    return _ok(v, ['短句：' + '；'.join((f"{值}{' '.join((f'{w}^{e}' for w, e in u.items()))}" for 值, u in 量)) + (f"；倍 {'×'.join(map(str, 倍))}" if 倍 else ''), f"所求：單位消成 {目}（{('乘' if all((e == 1 for e in 號)) else '有倒除')}）＝{v}"])

def _是單位字(w):
    try:
        import 單位換算 as _U
        return _U.單位(w) is not None
    except Exception:
        return False

def 複合名詞簡稱(q):
    if _深54.get():
        return None
    t = q
    對 = re.findall('\\b(?:\\d+|more|fewer|many|of|the) ([a-z]+) ([a-z]+s)\\b', t)
    改 = []
    for 修, 頭 in dict.fromkeys(對):
        if 修 in ('more', 'fewer', 'many', 'of', 'the', 'less', 'other', 'extra', 'new', 'old', 'same', 'different') or (修.endswith('s') and (not 修.endswith('ss'))):
            continue
        if _是單位字(修):
            continue
        全 = re.findall(f'\\b([a-z]+) {頭}\\b', t)
        if len(全) < 2 or any((x != 修 for x in 全)) or re.search(f'(?<![a-z] ){頭}\\b', re.sub(f'\\b{修} {頭}\\b', '', t)):
            continue
        t = re.sub(f'\\b{修} {頭}\\b', 頭, t)
        改.append(f'{修} {頭}→{頭}')
    if not 改:
        return None
    r = _子解54(t)
    if r is None or Fraction(r['value']) <= 0:
        return None
    return _ok(r['value'], [f"說法改寫〔複合名詞簡稱〕：{'、'.join(改)}", '改寫後重讀：' + t] + [str(x) for x in r.get('過程', [])][-6:])

def _K詞54(w):
    w = w.lower().replace('-', ' ')
    表 = {'one half': Fraction(1, 2), 'a half': Fraction(1, 2), 'half': Fraction(1, 2), 'one third': Fraction(1, 3), 'a third': Fraction(1, 3), 'one fourth': Fraction(1, 4), 'a fourth': Fraction(1, 4), 'one quarter': Fraction(1, 4), 'a quarter': Fraction(1, 4), 'one fifth': Fraction(1, 5), 'a fifth': Fraction(1, 5), 'one sixth': Fraction(1, 6), 'a sixth': Fraction(1, 6), 'one eighth': Fraction(1, 8), 'an eighth': Fraction(1, 8), 'one tenth': Fraction(1, 10), 'a tenth': Fraction(1, 10)}
    if w in 表:
        return 表[w]
    try:
        return Fraction(w)
    except (ValueError, ZeroDivisionError):
        return None

def 產能缺口(q):
    s = _句們50(q)
    t = ' '.join(s)
    m1 = re.search('\\bcan ([a-z]+) (\\d+(?:\\.\\d+)?) ((?:[a-z]+ )?[a-z]+) (?:per|an|a|each|every) ([a-z]+)\\b', t)
    if not m1:
        return None
    m2 = re.search('(?i)\\bif (?:there are )?(\\d+(?:\\.\\d+)?) ((?:[a-z]+ )??[a-z]+) (?:that )?(?:are required|are needed|need [a-z]+ing|to be [a-z]+|must be [a-z]+)(?: [a-z]+)? (?:per|an|a|each|every) ([a-z]+)\\b', t)
    mq = re.search('(?i)\\bhow many ([a-z]+) (?:are|stay|remain|will be|will stay|will remain|would be|go) (?:left )?un([a-z]+) (?:each|per|every|an|a) ([a-z]+)\\?$', t)
    if not (m2 and mq):
        return None
    X1, X2, Xq = (_單(m1.group(3).split()[-1]), _單(m2.group(2).split()[-1]), _單(mq.group(1)))
    if not X1 == X2 == Xq or not _單(m1.group(4)) == _單(m2.group(3)) == _單(mq.group(3)):
        return None
    幹 = m1.group(1).lower()
    if not (mq.group(2).lower().startswith(幹[:4]) or 幹.startswith(mq.group(2).lower()[:4])):
        return None
    if len(re.findall('(?<![\\w./])\\d+(?:\\.\\d+)?(?![\\w/])', t)) != 2:
        return None
    v = Fraction(m2.group(1)) - Fraction(m1.group(2))
    if v <= 0:
        return None
    return _ok(v, [f'短句：每 {m1.group(4)} 做得出 {m1.group(2)} {X1}；要 {m2.group(1)} {X2}', f'所求：沒做到＝{m2.group(1)}−{m1.group(2)}＝{v}'])
_說法們54 = (('量綱鏈54', 量綱鏈54), ('複合名詞簡稱', 複合名詞簡稱))
觸發詞['硬幣合計'] = {'penny', 'pennies', 'nickel', 'nickels', 'dime', 'dimes', 'quarter', 'quarters'}
觸發詞['時長剩餘'] = {'remained', 'left', 'remaining', 'remain'}
觸發詞['定速變化到時點'] = {'weigh', 'weighs'}
觸發詞['分數容量箱數'] = {'needed'}
for _名, _族 in (('硬幣合計', '合計句'), ('時長剩餘', '單帳鏈'), ('定速變化到時點', '率乘量'), ('分數容量箱數', '率乘量')):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault('說法', []).append(_名)
觸發詞['複合名詞簡稱'] = {'more', 'fewer', 'times', 'number of'}
_說法族49['複合名詞簡稱'] = '關係網通用'
族來源.setdefault('關係網通用', {}).setdefault('說法', []).append('複合名詞簡稱')
觸發詞['產能缺口'] = {'can'}
觸發詞['時限剩餘'] = {'every'}
for _名, _族 in (('產能缺口', '率乘量'), ('時限剩餘', '率乘量')):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault('說法', []).append(_名)
觸發詞['量綱鏈54'] = {'per', 'every', 'each', 'a day', 'a week', 'a month', 'a year', 'an hour', 'a minute', 'factor', 'takes', 'population'}
_說法族49['量綱鏈54'] = '率乘量'
族來源.setdefault('率乘量', {}).setdefault('說法', []).append('量綱鏈54')
觸發詞['問句改寫54'] = {'age'}
觸發詞['硬幣差額'] = {'penny', 'pennies', 'nickel', 'nickels', 'dime', 'dimes', 'quarter', 'quarters'}
for _名, _族 in (('問句改寫54', '單帳鏈'), ('硬幣差額', '合計句')):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault('說法', []).append(_名)
觸發詞['名詞化問句'] = {'made', 'make', 'did', 'created', 'create', 'produced', 'completed', 'finished'}
觸發詞['屬性倍加'] = {'tall'}
觸發詞['序數容器'] = {'second', 'third'}
for _名, _族 in (('名詞化問句', '單帳鏈'), ('屬性倍加', '關係網通用'), ('序數容器', '關係網通用')):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault('說法', []).append(_名)

def 全關55():
    return os.environ.get('A1五十五') == '0'
_N55 = '\\d+(?:\\.\\d+)?'
_交易擋55 = '(?i)\\b(?:gave|give|gives|given|lost|lose|loses|ate|eats|eat|broke|threw|stole|left|remain\\w*|discount|off|tax|tip|change|saved?|refund\\w*)\\b|%'
_倍擋55 = '(?i)\\b(?:more|fewer|less|times|twice|half|double|triple|thrice)\\b|\\d/\\d'

def _數位55(s):
    return [m for m in re.finditer(f'(?<![\\w./]){_N55}(?![\\w/])', s)]
_價項RX55 = ((f'(?i)\\b({_N55}) ((?:[a-z]+ ){{0,3}}?[a-z]+) (?:that|which) costs? ({_N55}) each\\b', 1, 3), (f'(?i)\\b({_N55}) ((?:[a-z]+ ){{0,3}}?[a-z]+) (?:for|at) ({_N55}) each\\b', 1, 3), (f'(?i)\\bpays? ({_N55}) for each of (?:his|her|their|the|its) ({_N55}) ([a-z]+)\\b', 2, 1), (f'(?i)\\b(?:a|an|one) ({_N55}) (?:[a-z]+ )?fee\\b', None, 1), (f'(?i)\\b(?:a|an|one) (?:[a-z]+ )?fee of ({_N55})\\b', None, 1), (f'(?i)\\b(?:a|an|one) ((?:[a-z]+ ){{0,2}}[a-z]+) for ({_N55})\\b(?! each)', None, 2))

def _價項們55(s):
    out = []
    for rx, 量位, 價位 in _價項RX55:
        for m in re.finditer(rx, s):
            if any((not (m.end() <= a[3] or m.start() >= a[2]) for a in out)):
                continue
            量 = _F(m.group(量位)) if 量位 else Fraction(1)
            out.append((量, _F(m.group(價位)), m.start(), m.end()))
    return out

def _方名55(s):
    s = re.sub('(?i)^(?:the|a|an)\\s+', '', s.strip())
    return s.lower()
_時段55 = {'day': 'day', 'days': 'day', 'hour': 'hour', 'hours': 'hour', 'week': 'week', 'weeks': 'week', 'minute': 'minute', 'minutes': 'minute'}
_週日55 = '(?:Sunday|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|January|February|March|April|May|June|July|August|September|October|November|December)'
_序55 = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5}
_倍字55 = {'twice': Fraction(2), 'half': Fraction(1, 2), 'thrice': Fraction(3), 'double': Fraction(2), 'triple': Fraction(3)}

def _倍量55(s):
    m = re.search(f'(?i)\\b({_N55}(?:/\\d+)?|twice|half|thrice) (?:times )?(?:as many|the number of|as much)\\b', s)
    if not m:
        return None
    w = m.group(1).lower()
    return _倍字55.get(w) or Fraction(w)
_說法們55 = ()
觸發詞['每件多類合計'] = {'each'}
觸發詞['價項合計'] = {'total', 'altogether', 'in all'}
觸發詞['兩方帳差'] = {'how much more'}
觸發詞['多組率乘時'] = {'/day', 'per day', 'a day', 'each day', '/hour', 'per hour', 'an hour', '/week', 'per week', 'a week'}
觸發詞['目標剩餘'] = {'remaining', 'left', 'remain', 'still need'}
觸發詞['清單百分比補集'] = {'%', 'percent'}
觸發詞['倍量價合計'] = {'times more', 'times as many'}
觸發詞['序數鏈合計'] = {'the first', 'the second'}
觸發詞['起價加里程'] = {'fee', 'fare'}
觸發詞['分類倍量合計'] = {'as many', 'the number of'}
觸發詞['目標平均'] = {'average', 'averaging'}
觸發詞['序數平均'] = {'average'}
觸發詞['單價加運費每件'] = {'ship', 'shipping', 'deliver', 'delivery'}
for _名, _族 in (('每件多類合計', '合計句'), ('價項合計', '合計句'), ('兩方帳差', '合計句'), ('多組率乘時', '率乘量'), ('目標剩餘', '合計句'), ('清單百分比補集', '部分比例'), ('倍量價合計', '合計句'), ('序數鏈合計', '關係網通用'), ('起價加里程', '合計句'), ('分類倍量合計', '關係網通用'), ('目標平均', '加權平均'), ('序數平均', '加權平均'), ('單價加運費每件', '合計句')):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault('說法', []).append(_名)

def 全關56():
    return os.environ.get('A1五十六') == '0'
_停56 = {'if', 'and', 'the', 'a', 'an', 'one', 'her', 'his', 'their', 'its', 'of', 'to', 'each', 'every', 'per', 'she', 'he', 'they', 'it', 'also', 'only', 'buy', 'buys', 'bought', 'buying', 'purchase', 'purchases', 'purchased', 'purchasing', 'get', 'gets', 'got', 'order', 'orders', 'ordered', 'sell', 'sells', 'sold', 'selling', 'need', 'needs', 'needed', 'has', 'have', 'had', 'want', 'wants', 'wanted', 'spend', 'spent', 'pay', 'paid', 'cost', 'costs', 'are', 'is', 'was', 'were', 'for', 'at', 'on', 'in', 'with', 'which', 'that', 'then', 'so', 'but', 'new', 'some', 'all', 'going', 'will', 'would', 'can', 'could', 'plus', 'while', 'from', 'by', 'as', 'than', 'there', 'this', 'these', 'those', 'be', 'being', 'after', 'before', 'when', 'decides', 'decided', 'plans', 'planned', 'store', 'shop', 'market', 'price', 'prices', 'priced', 'dollars', 'dollar', 'costing', 'worth'}
_元56 = '(\\d+(?:\\.\\d+)?) dollars?\\b'
_詞56 = "[a-z][a-z'\\-]*"

def _正56(q):
    t = q.replace('’', "'").replace('‘', "'")
    t = re.sub('\\$\\s?(\\d{1,3}(?:,\\d{3})+(?:\\.\\d+)?|\\d+(?:\\.\\d+)?)', lambda m: m.group(1).replace(',', '') + ' dollars', t)
    t = 正48(t)
    t = re.sub('(\\d+(?:\\.\\d+)?) dollars? (?:and )?(\\d+) cents\\b', lambda m: str(_F(m.group(1)) + _F(m.group(2)) / 100) + ' dollars', t)
    return t

def _名鍵56(片, 後=False):
    ws = [w for w in re.findall("[a-z][a-z'\\-]*", 片.lower())]
    if 後:
        out = []
        for w in ws:
            if w in _停56 and (not (w == 'of' and out)):
                break
            out.append(w)
        while out and out[-1] == 'of':
            out.pop()
        ws = out
    else:
        i = max([k for k, w in enumerate(ws) if w in _停56] + [-1])
        ws = ws[i + 1:]
    ws = [w for w in ws if w not in ('new',)]
    return ' '.join((_幹56(w) for w in ws[-4:])) if ws else None
_ves56 = {'scarves': 'scarf', 'knives': 'knife', 'leaves': 'leaf', 'wolves': 'wolf', 'loaves': 'loaf', 'shelves': 'shelf', 'halves': 'half', 'wives': 'wife', 'lives': 'life', 'calves': 'calf', 'thieves': 'thief'}

def _幹56(w):
    return _ves56.get(w.lower()) or _幹(w)

def _鍵起56(片, 鍵):
    ws = list(re.finditer("[A-Za-z][A-Za-z'\\-]*", 片))
    n = len(鍵.split())
    return ws[-n].start() if len(ws) >= n else 0

def _配56(鍵, 表):
    if 鍵 is None:
        return None
    if 鍵 in 表:
        return 鍵
    候 = [k for k in 表 if k.endswith(' ' + 鍵) or 鍵.endswith(' ' + k)]
    if len(候) == 1:
        return 候[0]
    候 = [k for k in 表 if k.split()[-1] == 鍵.split()[-1]]
    if len(候) == 1:
        return 候[0]
    return None
_深56 = ContextVar('_深56', default=False)

def _子解56(q2):
    if _深56.get() or _深54.get() or _深53.get() or _深50.get():
        return None
    token = _深56.set(True)
    try:
        import 英文讀解 as E
        存 = list(getattr(E, '_末w', []) or [])
        try:
            r = E.解(q2)
        except Exception:
            r = None
        finally:
            if hasattr(E, '_末w'):
                E._末w[:] = 存
    finally:
        _深56.reset(token)
    if not r or r.get('status') != 'ok' or r.get('value') is None or r.get('推測'):
        return None
    return r
_頭銜56 = '(?:Governor|Senator|Mayor|President|Coach|Captain|Professor|Officer|Judge|Principal|Sergeant|General|Chef|Nurse|Pastor)'
_演說56 = '(?:commencement )?(?:addresses|address|speeches|speech|talks|talk|lectures|lecture|presentations|presentation|performances|performance|concerts|concert|sermons|sermon|interviews|interview)'
_流出56 = {'drained': 'drains', 'removed': 'removes', 'spilled': 'spills', 'poured out': 'pours out', 'leaked out': 'leaks out', 'taken out': 'takes out', 'used': 'uses', 'pumped out': 'pumps out'}

def 句型改寫56(q):
    if _深56.get() or _深54.get() or _深53.get() or _深50.get():
        return None
    s = _句們50(q.replace('’', "'"))
    if len(s) < 2:
        return None
    改 = []
    新 = []
    全 = ' '.join(s)
    for i, t0 in enumerate(s):
        t = t0
        尾 = i == len(s) - 1
        t2 = re.sub(f'\\b{_頭銜56} ([A-Z][a-z]+)\\b', '\\1', t)
        if t2 != t:
            改.append('頭銜')
            t = t2
        if not re.search('(?i)\\bto (?:the |a |an |her |his |their )?[A-Za-z]+\\b', t):
            t2 = re.sub(f'\\b(gave|give|gives)\\b(?=(?: [a-z0-9]+){{0,4}} {_演說56}\\b)', lambda m: {'gave': 'delivered', 'give': 'deliver', 'gives': 'delivers'}[m.group(1)], t)
            if t2 != t:
                改.append('演說 gave')
                t = t2
        t2 = re.sub('(?i),? in the same (?:amount of|period of|length of) time\\b', '', t)
        t2 = re.sub('^In (?:her|his|their) (?:first|second|third|last|final) (?:term|year|season|month), ', '', t2)
        if t2 != t:
            改.append('共用時段')
            t = t2[0].upper() + t2[1:]
        t2 = re.sub('^(?:Next|Finally|Then|After that|Later),? (?=[a-z])', '', t)
        t2 = re.sub('(?i)\\b(?:she|he|they|[A-Z][a-z]+) (?:then |next |finally |later )?(?:visited|went to|walked to|stopped by|reached|saw) (?:the |some |a |an )?[a-z ]+? and (?:learned|found out|found|noticed|saw|discovered) that (?:there )?', 'There ', t2) if re.search('(?i)and (?:learned|found out|found|noticed|saw|discovered) that there\\b', t2) else re.sub("(?i)\\b(she|he|they|[A-Z][a-z]+) (?:then |next |finally |later )?(?:visited|went to|walked to|stopped by|reached|saw) (?:the |some |a |an )?[a-z' ]+? and (?=(?:counted|saw|found|spotted|picked|caught|collected)\\b)", '\\1 ', t2)
        t2 = re.sub('\\b(as many|as much) ([a-z]+) as there (?:were|are|was|is) ([a-z]+)\\b', '\\1 \\2 as \\3', t2)
        t2 = re.sub('\\b(?:counted|saw|spotted) only (\\d)', lambda m: 'counted ' + m.group(1), t2)
        if t2 != t:
            改.append('場景子句')
            t = t2[0].upper() + t2[1:]
        m = re.fullmatch('(?i).*?\\bhas an? ([a-z]+) ([a-z]+) population (\\S+ times|twice|half) the size of (?:the |its |their )?([a-z]+) \\2 population\\.', t)
        if m:
            t = f'The number of {m.group(1)} {m.group(2)}s is {m.group(3)} the number of {m.group(4)} {m.group(2)}s.'
            改.append('population 倍')
        m = re.fullmatch('((?:After that|Then|Later|Next|Finally),? )?(\\d+(?:\\.\\d+)?) ([a-z]+) (?:are|is|were|was) (drained|removed|spilled|poured out|leaked out|taken out|pumped out)(?: from (?:the|it) [a-z]+)?\\.', t)
        if m and (not 尾):
            主 = sorted({w for w in re.findall('\\b([A-Z][a-z]+) (?:pours|poured|adds|added|fills|filled|puts|put)\\b', 全)})
            if len(主) == 1:
                t = f"{m.group(1) or ''}{主[0]} {_流出56[m.group(4)]} {m.group(2)} {m.group(3)}."
                改.append('被動流出')
        if 尾:
            m = re.fullmatch('What total ([a-z]+) (?:does|did|do) (?:[A-Z][a-z]+|she|he|they) [a-z]+(?: in all| altogether)?\\?', t)
            if m:
                t = f'What is the total {m.group(1)}?'
                改.append('問句 What total X does P V')
        m = re.fullmatch('([A-Z][a-z]+) is (\\d+|[a-z]+) years old,? and (?:(?:her|his|their) (?:[a-z]+ )?(?:brother|sister|friend|cousin|son|daughter|mother|father|mom|dad|husband|wife|neighbor),? )?([A-Z][a-z]+),? is (\\d+|[a-z]+) years? (younger|older)\\.', t)
        if m and (not 尾):
            t = f'{m.group(1)} is {m.group(2)} years old. {m.group(3)} is {m.group(4)} years {m.group(5)} than {m.group(1)}.'
            改.append('年齡比較省略對象')
        if 尾:
            m = re.fullmatch('How old will (?:the two of them|they|both of them|the two|they both) be (?:together|combined|altogether) (in \\d+ years|in [a-z]+ years)\\?', t)
            if m:
                t = f'What is their combined age {m.group(1)}?'
                改.append('問句 How old will the two of them be together')
        if not 尾 and re.fullmatch('If (?:there|they|he|she|it|[A-Z][a-z]+|the [a-z]+) [^,?]+\\.', t):
            t = t[3].upper() + t[4:]
            改.append('If 事實句')
        if 尾:
            m = re.fullmatch('If ([A-Z][a-z]+) (?:throws|gives|uses|eats|sells|spends|shares|donates|puts|tosses) all (\\d+) of (?:her|his|their) ([a-z]+(?: [a-z]+)?) (?:at|to|on|with|into) [^,]+, (how many [^,?]+?)(?:, which [^?]+)?\\?', t)
            if m:
                t = f'{m.group(1)} has {m.group(2)} {m.group(3)}. {m.group(4)[0].upper()}{m.group(4)[1:]}?'
                改.append('all N of her X＝持有')
        m = re.fullmatch('(.+?),? and (?:then )?(?:(their|the) (combined|total) ([a-z]+) (in \\d+ (?:years?|months?|weeks?|days?)) is asked|asks? for (their|the) (combined|total) ([a-z]+) (in \\d+ (?:years?|months?|weeks?|days?))' + ('' if os.environ.get('A1五十八') == '0' else '|asks? what (their|the) (combined|total) ([a-z]+) will be (in \\d+ (?:years?|months?|weeks?|days?))') + ')\\.', t)
        if m and (not 尾):
            g = [x for x in m.groups()[1:] if x]
            t = m.group(1) + '.'
            時 = g[3]
            改.append('後設問句')
            mq = re.fullmatch('What (?:is|will be) (?:their|the) (?:combined|total) ([a-z]+)(?: at that time| then' + ('' if os.environ.get('A1五十八') == '0' else '| (in \\d+ (?:years?|months?|weeks?|days?))') + ')?\\?', s[-1])
            if not mq or mq.group(1) != g[2] or (len(mq.groups()) > 1 and mq.group(2) and (mq.group(2) != 時)):
                return _拒('句型改寫56：後設問句和問句的所求不同')
            s[-1] = f'What is their combined {g[2]} {時}?'
        新.append(t)
    if not 改:
        return None
    t2 = ' '.join(新)
    if t2 == ' '.join(s) and '後設問句' not in 改:
        return None
    r = _子解56(t2)
    if r is None:
        return _拒('句型改寫56：改寫後重讀仍拒')
    return _ok(r['value'], ['說法改寫〔句型改寫56〕：' + '、'.join(dict.fromkeys(改)), '改寫後重讀：' + t2] + [str(x) for x in r.get('過程', [])][-6:])
_週頻56 = (('\\btwice (?:a|per|each|every) week\\b', 2), ('\\bonce (?:a|per|each|every) week\\b', 1), ('\\bthrice (?:a|per|each|every) week\\b', 3), ('\\b(\\d+) times (?:a|per|each|every) week\\b', None), ('\\b(?:on (?:the )?weekdays|every weekday|each weekday|on weekdays|every school day|each school day)\\b', 5), ('\\b(?:on (?:the )?weekends|every weekend day)\\b', 2))
_加班閾56 = '(?:over|more than|above|beyond|after|in excess of) (\\d+(?:\\.\\d+)?)(?: hours?)?(?: (?:in a|a|per|each) (week|shift|day))?'
_說法們56 = (('句型改寫56', 句型改寫56),)
觸發詞['兩組平均乘數'] = {'average of'}
觸發詞['追趕天數'] = {'same number', 'same amount'}
觸發詞['扣薪'] = {'docked', 'fined', 'deducted', 'penalized'}
觸發詞['每件屬性合計'] = {'each', 'with'}
觸發詞['週頻年量'] = {'year'}
觸發詞['加班分段'] = {'overtime'}
觸發詞['價量帳'] = {'$', 'dollar', 'dollars'}
觸發詞['句型改寫56'] = {'governor', 'senator', 'mayor', 'president', 'coach', 'captain', 'professor', 'officer', 'judge', 'principal', 'sergeant', 'general', 'chef', 'nurse', 'pastor', 'gave', 'give', 'gives', 'same amount of time', 'first term', 'visited', 'went to', 'walked to', 'stopped by', 'population', 'drained', 'removed', 'spilled', 'poured out', 'leaked out', 'taken out', 'pumped out', 'what total', 'is asked', 'asks for', 'ask for', 'asks what', 'next,', 'finally,', 'throws all', 'gives all', 'uses all', 'eats all', 'sells all', 'spends all', 'shares all', 'donates all', 'puts all', 'tosses all', '. if ', 'if there', 'be together', 'years younger.', 'years older.'}
for _名, _族 in (('價量帳', '合計句'), ('句型改寫56', '單帳鏈'), ('週頻年量', '率乘量'), ('加班分段', '率乘量'), ('每件屬性合計', '合計句'), ('兩組平均乘數', '加權平均'), ('追趕天數', '率乘量'), ('扣薪', '率乘量')):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault('說法', []).append(_名)

def _可數非整53(q, r):
    if os.environ.get('A1五十三') == '0' or not isinstance(r, dict) or r.get('status') != 'ok':
        return False
    try:
        v = Fraction(str(r.get('value')))
    except Exception:
        return False
    if v.denominator == 1:
        return False
    m = re.search('(?i)\\bhow many ([a-z]+)', q.split('. ')[-1] if '?' not in q else q[q.rfind('. ', 0, q.rfind('?')) + 1:])
    if not m:
        return False
    w = m.group(1).lower()
    if re.fullmatch('(?:more|fewer|less|times|percent|square|cubic|of|total|hours?|minutes?|seconds?|days?|weeks?|months?|years?|miles?|meters?|metres?|kilometers?|km|feet|foot|inch(?:es)?|yards?|pounds?|ounces?|grams?|kilograms?|kg|liters?|litres?|gallons?|quarts?|pints?|cups?|tablespoons?|teaspoons?|acres?|degrees?|dollars?|cents?|calories?|points?|laps?|ml|lbs?|oz)', w):
        return False
    return True
_時RX53 = 'today|yesterday|tomorrow|tonight|this (?:morning|afternoon|evening|week|month|year)|last (?:night|week|month|year)|next (?:week|month|year)'

def _問時不在53(q):
    if os.environ.get('A1五十三') == '0':
        return False
    s = _句們50(q)
    if len(s) < 2:
        return False
    問時 = set(re.findall(f'(?i)\\b(?:{_時RX53})\\b', s[-1].lower()))
    陳時 = set(re.findall(f'(?i)\\b(?:{_時RX53})\\b', ' '.join(s[:-1]).lower()))
    return bool(問時 and 陳時 and (not 問時 & 陳時))

def _說法們57():
    if os.environ.get('A1五十七') == '0':
        return ()
    try:
        import 英文樣板_A1四十八 as B
    except Exception:
        return ()
    for 名, _ in B.說法們:
        if 名 not in _說法族49:
            _說法族49[名] = B.族[名]
            觸發詞[名] = B.觸發[名]
            族來源.setdefault(B.族[名], {}).setdefault('說法', []).append(名)
    return B.說法們

def _說法們58():
    if os.environ.get('A1五十八') == '0':
        return ()
    try:
        import 英文樣板_A1四十九 as C
    except Exception:
        return ()
    for 名, _ in C.說法們:
        if 名 not in _說法族49:
            _說法族49[名] = C.族[名]
            觸發詞[名] = C.觸發[名]
            族來源.setdefault(C.族[名], {}).setdefault('說法', []).append(名)
    return C.說法們

def _說法們59():
    if os.environ.get('A1五十九') == '0':
        return ()
    try:
        import 英文樣板_A1五十 as D
    except Exception:
        return ()
    for 名, _ in D.說法們:
        if 名 not in _說法族49:
            _說法族49[名] = D.族[名]
            觸發詞[名] = D.觸發[名]
            族來源.setdefault(D.族[名], {}).setdefault('說法', []).append(名)
    return D.說法們

def _說法們60():
    if os.environ.get('A1六十') == '0':
        return ()
    try:
        import 英文樣板_A1五十一 as E
    except Exception:
        return ()
    for 名, _ in E.說法們:
        if 名 not in _說法族49:
            _說法族49[名] = E.族[名]
            觸發詞[名] = E.觸發[名]
            族來源.setdefault(E.族[名], {}).setdefault('說法', []).append(名)
    return E.說法們

def _問錢無錢59(q, 名=''):
    if os.environ.get('A1五十九') == '0':
        return False
    s = 題文正規.切句(q.strip(), '舊無問號')
    問 = s[-1]
    if not re.search('(?i)\\bhow much money\\b|\\bin dollars\\b|\\bin cents\\b', 問):
        return False
    陳 = re.sub('(?i)\\bhow much money\\b|\\bin dollars\\b|\\bin cents\\b', ' ', q)
    if re.search('(?i)\\$|\\b(?:dollars?|cents?|costs?|price[sd]?|pays?|paid|earn(?:s|ed)?|spen[dt]s?|sells?|sold|buys?|bought|worth|salary|wages?|money|allowance|bills?|purchases?|purchased|charges?|fee|tickets?)\\b|\\b(?:for|at) \\d+(?:\\.\\d+)? (?:each|apiece|a piece|per)\\b', 陳):
        return False
    if re.search('(?i)\\b(?:penn(?:y|ies)|nickels?|dimes?|quarters?|coins?)\\b', 陳):
        return '硬幣' not in 名
    return True

def _未實現47(q):
    try:
        import 英文讀解_不動帳 as 不
        if not 不.未開():
            return False
        return any((不.未實現(t) for t in 題文正規.切句(q.strip(), '舊')[:-1]))
    except Exception:
        return False

def 試(q):
    if 全關():
        return None
    地盤 = []
    if not 全關49():
        for 名, f in 族們 + (() if 全關48() else 族們48) + (('價表合計', 價表合計), ('其餘分割', 其餘分割), ('分數鏈', 分數鏈), ('倍數總額平分', 倍數總額平分), ('硬幣帳', 硬幣帳)) + (() if 全關50() else _說法們50) + (() if 全關51() else _說法們51) + (() if 全關52() else _說法們52) + (() if 全關53() else _說法們53) + (() if 全關54() else _說法們54) + (() if 全關55() else _說法們55) + (() if 全關56() else _說法們56) + _說法們57() + _說法們58() + _說法們59() + _說法們60():
            族 = _說法族49[名]
            if f'--不要A1四十七{名}' in sys.argv or f'--不要A1四十七{族}' in sys.argv or (not 觸發(名, q)):
                continue
            if 名 == '關係網通用':
                if not 地盤:
                    import 英文讀解 as _ER
                    地盤.append(_ER.陳述全可讀(q))
                if 地盤[0]:
                    continue
            try:
                r = f(q)
            except Exception:
                r = None
            if r is not None and r.get('status') == 'ok' and _問錢無錢59(q, 名):
                r = _拒('問錢，題目卻沒有錢的量（硬幣個數／物件數）→ 換不了，不答')
            if r is not None and _可數非整53(q, r):
                r = _拒('可數物算出非整數（關係／方程解出的量；判斷紀錄 12-04 11:0x 第 1 件）')
            if r is not None and r.get('status') == 'ok' and _問時不在53(q):
                r = _拒('問句的時段前文沒出現（換時點）')
            if r is not None and r.get('status') == 'ok' and _未實現47(q):
                r = _拒('題身有沒實現的事件（almost／was going to … but 沒做；讀英文四十七任）→ 不進帳也不答')
            if r is not None:
                __import__('英文樣板_吐表').吐(q, f'{族}·{名}', r)
                return (f'{族}·{名}', r)
        try:
            return 包數缺量(q)
        except Exception:
            return None
    for 名, f in 族們:
        if f'--不要A1四十七{名}' in sys.argv or not 觸發(名, q):
            continue
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return (名, r)
    if 全關48():
        return None
    for 名, f in 族們48:
        if f'--不要A1四十七{名}' in sys.argv or not 觸發(名, q):
            continue
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return (名, r)
    return None
if __name__ == '__main__':
    for x in sys.argv[1:]:
        if not x.startswith('--'):
            print(試(x))
