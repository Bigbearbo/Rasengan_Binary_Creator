# -*- coding: utf-8 -*-
import os, re, sys
from fractions import Fraction
import 英文樣板_A1四十九 as C
_我 = 'A1線第六十任'
_ok, _拒 = (C._ok, C._拒)

def 全關60():
    return os.environ.get('A1六十') == '0'

def _同(a, b):

    def f(w):
        w = w.lower()
        return w[:-3] + 'f' if w.endswith('ves') and len(w) > 4 else w
    return C._同(a, b) or C._同(f(a), f(b))
_N = '\\d+(?:\\.\\d+)?(?:/\\d+)?'
_代 = {'he', 'she', 'they', 'it', 'we', 'i', 'you'}
_人群 = {'children', 'kids', 'people', 'students', 'persons', 'customers', 'visitors', 'guests', 'passengers', 'friends', 'players', 'kid', 'child', 'person', 'student', 'customer', 'visitor', 'guest', 'passenger'}
_人子 = {'girls', 'boys', 'men', 'women', 'adults', 'kids', 'children', 'people', 'girl', 'boy', 'adult', 'kid', 'child'}
_增 = {'found': 'find', 'finds': 'find', 'find': 'find', 'got': 'get', 'gets': 'get', 'get': 'get', 'bought': 'buy', 'buys': 'buy', 'buy': 'buy', 'received': 'receive', 'receives': 'receive', 'receive': 'receive', 'picked': 'pick', 'picks': 'pick', 'pick': 'pick', 'earned': 'earn', 'earns': 'earn', 'earn': 'earn', 'won': 'win', 'wins': 'win', 'win': 'win', 'collected': 'collect', 'collects': 'collect', 'collect': 'collect', 'added': 'add', 'adds': 'add', 'add': 'add', 'stacked': 'stack', 'stacks': 'stack', 'stack': 'stack', 'stored': 'store', 'stores': 'store', 'store': 'store', 'arrived': 'arrive', 'arrive': 'arrive', 'arrives': 'arrive', 'joined': 'join', 'join': 'join', 'joins': 'join', 'came in': 'come in', 'come in': 'come in', 'got on': 'get on', 'get on': 'get on'}
_減 = {'lost': 'lose', 'loses': 'lose', 'lose': 'lose', 'gave away': 'give', 'gives away': 'give', 'give away': 'give', 'gave': 'give', 'gives': 'give', 'give': 'give', 'sold': 'sell', 'sells': 'sell', 'sell': 'sell', 'spent': 'spend', 'spends': 'spend', 'spend': 'spend', 'ate': 'eat', 'eats': 'eat', 'eat': 'eat', 'used': 'use', 'uses': 'use', 'use': 'use', 'threw away': 'throw', 'throws away': 'throw', 'throw away': 'throw', 'donated': 'donate', 'donates': 'donate', 'donate': 'donate', 'deleted': 'delete', 'deletes': 'delete', 'delete': 'delete', 'broke': 'break', 'breaks': 'break', 'break': 'break', 'left': 'leave', 'leave': 'leave', 'got off': 'get off', 'get off': 'get off', 'drank': 'drink', 'drinks': 'drink', 'drink': 'drink', 'got rid of': 'rid', 'get rid of': 'rid', 'got rid': 'rid', 'get rid': 'rid', 'disappeared': 'disappear', 'disappear': 'disappear', 'removed': 'remove', 'remove': 'remove', 'took out': 'take out', 'take out': 'take out', 'cut off': 'cut off', 'cuts off': 'cut off'}
_問動 = dict(_增, **{'cut': 'cut', 'cuts': 'cut', 'sell': 'sell'})
_動RX = '|'.join(sorted({*map(re.escape, _增), *map(re.escape, _減), 'cut', 'cuts'}, key=len, reverse=True))
_動單 = {w for k in (*_增, *_減) for w in [k.split()[0]]} | {'came', 'went', 'were', 'was', 'brought', 'cut', 'is', 'are'}
_起標 = 'at first|to begin with|to start with|in the beginning|at the beginning|originally|initially|at the start|earlier|before'
_末標 = 'after that|in the end|at the end|now|left|still|then|altogether|after|ended'

def _正(q):
    t = re.sub('\\$\\s?(\\d[\\d,]*(?:\\.\\d+)?)', '\\1 dollars', q)
    t = C._t(t)
    t = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', t)
    t = re.sub('(?<=\\d), (?=\\d{3}\\b)', '', t)
    t = re.sub('\\s+', ' ', t).strip()
    return t

class _帳:

    def __init__(self):
        self.起 = None
        self.步 = []
        self.末 = None
        self.物 = None
        self.主 = None
        self.地 = None
        self.用 = []
_停 = {'in', 'on', 'at', 'to', 'for', 'from', 'of', 'with', 'that', 'and', 'but', 'the', 'a', 'an', 'his', 'her', 'their', 'left', 'after', 'now', 'still', 'today', 'yesterday', 'this', 'last', 'into', 'when', 'while', 'if', 'so', 'as', 'then', 'before', 'during', 'by', 'away', 'initially', 'earlier', 'originally', 'first', 'altogether', 'total', 'totally', 'did', 'does', 'do', 'were', 'was', 'are', 'is', 'had', 'has', 'have', 'will', 'would', 'there', 'he', 'she', 'they', 'it', 'more', 'new', 'extra', 'some', 'them', 'him', 'back', 'home', 'up', 'down', 'out', 'off', 'each', 'every', 'can', 'could', 'should', 'must', 'might', 'may', 'be', 'been', 'i', 'you', 'we', 'need', 'needed', 'plus', 'will', 'would', "isn't", 'not'}

def _頭(s):
    w = []
    for x in re.findall('[a-z]+|[^a-z\\s]', (s or '').lower()):
        if not re.fullmatch('[a-z]+', x) or x in _停 or x in _動單 or (w and x.endswith('ing') and (len(x) > 5)):
            break
        w.append(x)
    return w[-1] if w and len(w) <= 3 else None

def _物合(x, 帳物):
    if x:
        x = x.split()[-1]
    if x and x.lower() in _停:
        return True
    if not x or not 帳物:
        return True
    if _同(x, 帳物):
        return True
    return x.lower() in {'of', 'them', 'more', 'new', 'in', 'from', 'to', 'at', 'on', 'for', 'pieces', 'piece', 'away'}
_主RX = "(?P<s>[A-Z][a-z]+(?:'s [a-z]+)?|[Aa]n? [a-z]+|[Hh]e|[Ss]he|[Tt]hey|[Ii]t|[Ww]e|I|[Yy]ou|[Tt]he [a-z]+|[Hh]is [a-z]+|[Hh]er [a-z]+|[Tt]heir [a-z]+|[a-z]+'s [a-z]+)"

def _是主(s, 帳):
    if not s:
        return True
    sl = s.lower()
    if sl in _代 or sl in ('the team', 'the group', 'the class', 'the store', 'the shop', 'the bakery'):
        return True
    if 帳.主 and sl == 帳.主:
        return True
    if 帳.主 in _代 or 帳.主 is None:
        return bool(re.fullmatch('[a-z]+', sl)) and s[0].isupper()
    return False

def _他人(s, 帳):
    return bool(s) and bool(re.fullmatch("(?:his|her|their|[a-z]+'s) (?:dad|father|mom|mother|son|daughter|brother|sister|friend|grandma|grandpa|aunt|uncle|cousin|neighbor|teacher)", s.lower()))

def _量(m, 全, 偏):
    a = m.group('amt')
    if a is None:
        return None
    a = re.sub('^another ', '', a.strip().lower())
    if re.fullmatch('(?:some|some more|more|several|a few|some of the [a-z]+|some of them)', a):
        return 'x'
    mm = re.fullmatch(f'({_N}) that amount', a)
    if mm:
        return ('前', Fraction(mm.group(1)))
    mm = re.fullmatch(f'({_N}) of (?:his|her|their|its|the|them|it)(?: [a-z]+(?: [a-z]+)?)?', a)
    if mm and '/' in mm.group(1):
        return ('分', Fraction(mm.group(1)))
    mm = re.fullmatch(f'({_N})(?: more| of them| of the [a-z]+| of (?:his|her|their) [a-z]+)?', a)
    if mm:
        return Fraction(mm.group(1))
    return None

def _讀子句(c, 帳, 第一, 標, 問起=False):
    c = c.strip(' ,.;')
    c = re.sub('^(?:[Ii]f|[Tt]hen|[Ss]o|[Aa]nd|[Bb]ut|[Nn]ow,?|[Tt]oday|[Yy]esterday)\\s+', '', c)
    c = re.sub('^(?:[Ii]f|[Tt]hen)\\s+', '', c)
    有數 = bool(re.search(f'(?<![\\w/]){_N}(?![\\w/])', c))
    起動 = 'had|has|have|started with|starts with|had made|had grown|had saved' + ('' if 問起 else '|made|raised|grew|planted|collected|memorized|bought|baked|picked|received|was given')
    m = re.fullmatch(f'{_主RX} (?:only |still |now )?(?:{起動}) (?P<amt>{_N}|some|several|a lot of|a large collection of|many|a box of {_N}|a bag of {_N}) (?:(?:new|old|extra|fresh) )?(?P<x>[a-z]+)(?P<r>.*)', c)
    if m and (not re.search(f"\\b(?:{_末標.replace('altogether|', '')})\\b", m.group('r') + ' ' + 標.replace('altogether', ''))) and (第一 or re.search(f'\\b(?:{_起標})\\b', m.group('r'))):
        if 帳.起 is not None:
            return False
        if re.search(f'\\b(?:{_動RX})\\b', m.group('r')) or re.search('\\band\\b.*\\d', m.group('r')):
            return False
        if m.group('s').lower() in ('the team',) or not re.fullmatch('(?:\\s(?:in|on|at|for|from|to|of)\\b[^\\d]*)?(?:\\s(?:' + _起標 + '))?\\s*', m.group('r') or ''):
            if re.search('\\d', m.group('r')):
                return False
        a = m.group('amt').replace('a box of ', '').replace('a bag of ', '')
        帳.起 = Fraction(a) if re.fullmatch(_N, a) else 'x'
        帳.物 = _頭(m.group('x') + m.group('r')) or m.group('x')
        if 帳.主 is None:
            帳.主 = m.group('s').lower()
        return True
    m = re.fullmatch(f'[Tt]here (?:are|were|was|is) (?P<amt>{_N}|some) (?:(?:new|old) )?(?P<x>[a-z]+(?: [a-z]+)?)(?: of [a-z]+)?(?: (?:in|on|at) (?:the |a |his |her )?(?P<l>[a-z]+(?: [a-z]+)?))?(?: totally| in total| total)?', c)
    if m and 第一 and (not re.search('\\b(?:now|left)\\b', c + ' ' + 標)):
        if 帳.起 is not None:
            return False
        帳.起 = Fraction(m.group('amt')) if m.group('amt') != 'some' else 'x'
        帳.物, 帳.地, 帳.主 = (m.group('x').split()[-1], m.group('l'), m.group('l') or 'there')
        return True
    m = re.fullmatch(f"(?:[Aa]|[Tt]he|[Hh]is|[Hh]er|[A-Z][a-z]+'s) (?P<x>[a-z]+) (?:was|is) (?P<amt>{_N}) (?P<u>[a-z]+) long(?P<init> initially| at first| originally)?", c)
    if m and (第一 or m.group('init')) and (帳.起 is None):
        帳.起, 帳.物, 帳.主 = (Fraction(m.group('amt')), m.group('u'), 帳.主 or 'it')
        帳.地 = m.group('x')
        return True
    m = re.fullmatch('[Aa] group (?:was|were) (?:sitting|standing|waiting) (?:at|in|on) (?:a |the )?[a-z ]+', c)
    if m and 第一:
        帳.起, 帳.物, 帳.主 = ('x', 'people', 'they')
        return True
    末 = None
    for rx in (f'{_主RX}? ?(?:only |still |now |then )*(?:had|has|have|ended (?:up )?with|was left with|is left with|ends with) (?:only )?(?P<amt>{_N})(?: (?:new )?(?P<x>[a-z]+(?: [a-z]+)?))?(?: of [a-z]+)?(?: (?:left|after that|in the end|at the end|now|in (?:his|her|their) [a-z]+|at (?:the|his|her) [a-z]+(?: [a-z]+)?|to take back home))*', f'[Tt]here (?:are|were|was|is) (?:now |only |still )?(?P<amt>{_N})(?: (?P<x>[a-z]+(?: [a-z]+)?))?(?: of [a-z]+)?(?: (?:left|now|altogether|in the end))*(?: (?:in|on|at) (?:the |a )?[a-z]+(?: [a-z]+)?)?(?: now| in the end| at the end)?', f'leaving (?:him|her|them|it) with (?P<amt>{_N})(?: (?P<x>[a-z]+))?', f'{_主RX}? ?kept (?P<amt>{_N})(?: (?P<x>[a-z]+))? for (?:himself|herself|themselves)', f'(?P<amt>{_N}) of them (?:remain|remained|are left|were left)', f'(?:[Tt]he|[Hh]is|[Hh]er) (?P<x0>[a-z]+) (?:is|was) (?:now )?(?P<amt>{_N}) (?P<x>[a-z]+) long(?: now)?'):
        m = re.fullmatch(rx, c)
        if m and (帳.起 is not None or 帳.步):
            if 's' in m.groupdict() and m.group('s') and (not _是主(m.group('s'), 帳)) and (m.group('s').lower() != 'there'):
                return False
            if not _物合(m.groupdict().get('x'), 帳.物):
                return False
            末 = Fraction(m.group('amt'))
            帳.末物 = m.groupdict().get('x')
            break
    if 末 is not None:
        if 帳.末 is not None:
            return False
        帳.末 = 末
        return True
    amtRX = f'(?P<amt>{_N} that amount|{_N}/\\d+ of (?:his|her|their|its|the|them|it)(?: [a-z]+(?: [a-z]+)?)?|{_N} of (?:his|her|their|its|the|them|it)(?: [a-z]+(?: [a-z]+)?)?|another {_N}|{_N}(?: more)?|some(?: more)?(?: of (?:the [a-z]+|them))?|more|several|a few)(?![a-z%])(?! percent)'
    m = re.fullmatch(f'(?:{_主RX} )?(?:also |then |only |just )?(?P<v>{_動RX}|cut|cuts|brought|brings)(?: away)? (?P<him>him |her |them )?{amtRX}(?P<x>(?: [a-z]+(?: [a-z]+)?)?)(?P<r>.*)', c)
    if m is None:
        m = re.fullmatch(f'{amtRX}(?: (?:new |more )?(?P<x>[a-z]+))? (?P<v>came in|got on|arrived|joined|left|got off)(?P<r>.*)', c)
        if m and (not _物合(m.group('x'), 帳.物)):
            return False
    if m is None:
        return None if not 有數 and (not re.search(f'\\b(?:some|more|several)\\b', c)) else None if not re.search(f'\\b(?:{_動RX})\\b', c) and (not 有數) else False
    gd = m.groupdict()
    v = m.group('v')
    s = gd.get('s')
    if os.environ.get('逐份受領舊帳守門', '1') != '0':
        from 英文讀解 import 逐份受領尾
        if 逐份受領尾(r):
            return False
    r = c[m.end('amt'):]
    if re.search(f'(?<![\\w/]){_N}(?![\\w/])', r):
        return False
    if v in ('brought', 'brings'):
        if not _他人(s, 帳):
            return False
        號 = +1
    elif v in ('cut', 'cuts'):
        if not re.search('\\bfrom\\b', r):
            return False
        號 = +1
    else:
        號 = +1 if v in _增 else -1
    if 帳.末 is not None:
        return False
    if gd.get('him') and _是主(s, 帳) and (not _他人(s, 帳)) and re.search('\\bmore\\b', m.group('amt')):
        return False
    if gd.get('him'):
        if _他人(s, 帳) and v in ('gave', 'gives') or (s and (not _是主(s, 帳)) and (v in ('gave', 'gives'))):
            號 = +1
        elif not _是主(s, 帳):
            return False
    elif s and (not _是主(s, 帳)):
        if 帳.地 and (re.search(f'\\b{re.escape(帳.地.split()[-1])}\\b', r) or v in ('cut', 'cuts')):
            pass
        elif 號 == +1 and re.search('\\bfrom (?:him|her|them)\\b', r):
            號 = -1
        elif _他人(s, 帳) and v == 'brought' and (not re.search('\\bto [A-Z]', r)):
            號 = +1
        else:
            return False
    if 帳.物 and (not _物合(_頭(c[m.end('amt'):]), 帳.物)):
        return False
    if 帳.主 is None and s:
        帳.主 = s.lower()
    a = _量(m, c, 0)
    if a is None:
        return False
    if isinstance(a, tuple) and a[0] == '分':
        帳.步.append(('×', 1 - a[1] if 號 < 0 else 1 + a[1], v, c))
        return True
    帳.步.append((號, a, v, c))
    return True

def _子句們(s):
    s = s.strip().rstrip('.')
    out = []
    m = re.match(f'(?i)^(?:after|as|when|while|by) (.+?)(?:,\\s*| (?=(?:he|she|they|[a-z]+) (?:had|has|still|only|got|now)\\b))(.+)$', s)
    if m:
        前 = m.group(1)
        mm = re.match('(?i)(finding|collecting|buying|selling|losing|eating|using|picking|deleting) (.+)', 前)
        if mm:
            字 = {'finding': 'found', 'collecting': 'collected', 'buying': 'bought', 'selling': 'sold', 'losing': 'lost', 'eating': 'ate', 'using': 'used', 'picking': 'picked', 'deleting': 'deleted'}[mm.group(1).lower()]
            前 = f'{字} {mm.group(2)}'
        elif re.fullmatch('(?i)(?:finishing|the sale|that|a while|lunch|dinner|the game|they were [a-z ]+|[a-z]+ing [a-z ]*)', 前) and (not re.search('\\d|\\bsome\\b', 前)):
            前 = ''
        out += ([前] if 前 else []) + _子句們(m.group(2))
        return out
    parts = re.split(f',? (?:and then|and|but|then|,) (?=(?:(?:he|she|they|it|his \\w+|her \\w+|[A-Z][a-z]+) )?(?:also |then |only )?(?:{_動RX}|cut|cuts|brought|there|had|has|was|were)\\b|{_N} [a-z]+ (?:came in|got on|arrived|joined|left|got off)\\b)|,? (?=leaving (?:him|her|them|it) with)', s)
    return [p for p in parts if p and p.strip()]

def _讀問(問, 帳):
    q = re.sub('\\s+\\?$', '?', 問.strip())
    if re.search('(?i)\\b(?:about|approximately|more .* than|difference|each|per|every)\\b', q):
        return None
    if re.search(f'(?<![\\w/]){_N}(?![\\w/])', q):
        return None
    if not re.match('(?i)(?:how|what)\\b', q):
        return None
    物 = _頭(re.sub('(?i)^how (?:many|much) (?:(?:new|more|whole) )?', '', q)) if re.match('(?i)how (?:many|much) ', q) else None
    if 物 and 帳 is not None and (not _物合(物, 帳.物)) and (not (帳.地 and _同(物, 帳.地.split()[-1]))):
        return None
    名 = re.search('\\b(?:did|does|do|will|would|can|could) ([A-Z][a-z]+)\\b', q)
    if 名 and 帳 is not None and (not _是主(名.group(1), 帳)) and (not (帳.主 or '').startswith(('a ', 'an ', 'the '))):
        return None
    if re.search('(?i)\\b(?:to start with|to begin with|at first|originally|initially|in the beginning|at the start|(?:did|does|do) (?:[A-Z][a-z]+|he|she|they) (?:begin|start) with|started with)\\b', q):
        return ('起',)
    if re.match('(?i)what (?:is|was) (?:his|her|their) (?:weekly |monthly |daily )?(?:allowance|budget|salary)\\b', q):
        return ('起',)
    mx = re.match(f'(?i)how (?:many|much)(?: [a-z]+){{0,3}}? (?:did|does|do|will|would|had|has|have)(?: (?P<s>[A-Z][a-z]+(?: and [A-Z][a-z]+)?|he|she|they|it|the [a-z]+))? (?P<v>{_動RX}|cut|store|stack)\\b(?P<r>.*)\\?$', q)
    if mx is None:
        mx = re.match(f'(?i)how many(?: (?!are\\b|were\\b|is\\b|was\\b)[a-z]+){{0,2}}? (?P<v>came in|got on|arrived|joined|left|got off|disappeared|were (?:lost|sold|eaten|used))\\b(?P<r>.*)\\?$', q)
    if mx:
        v = mx.group('v').lower().replace('were ', '')
        if v in ('cut', 'store', 'stack', 'stored', 'stacked'):
            return ('步', +1)
        if v in _增:
            return ('步', +1)
        if v in _減:
            return ('步', -1)
        return None
    if re.match('(?i)how (?:many|much)(?: [a-z]+){0,3}? (?:does|did|will|would|do) (?:[A-Z][a-z]+|he|she|they|the [a-z]+) (?:still )?have(?: now| left| in the end)?\\?$', q) or re.match('(?i)how long is (?:his|her|the) [a-z]+ now\\?$', q) or re.match('(?i)how many(?: [a-z]+)? (?:are|were) (?:there )?(?:left|now)(?: in the [a-z]+)?\\?$', q):
        return ('末',)
    return None

def _解(帳, 問型):
    α, β = (Fraction(1), Fraction(0)) if 帳.起 == 'x' else (Fraction(0), 帳.起)
    未 = 1 if 帳.起 == 'x' else 0
    前量 = None
    過程 = [f"起點 {('x' if 帳.起 == 'x' else 帳.起)}"]
    隱 = None
    for 號, a, v, c in 帳.步:
        if 號 == '×':
            α, β = (α * a, β * a)
            過程.append(f'{v} → ×{a}')
            前量 = None
            continue
        if isinstance(a, tuple):
            if 前量 is None or 前量 == 'x':
                return None
            a = 前量 * a[1]
        if a == 'x':
            未 += 1
            隱 = 號
            α += 號
            過程.append(f"{v} {('+' if 號 > 0 else '−')}x")
        else:
            β += 號 * a
            過程.append(f"{v} {('+' if 號 > 0 else '−')}{a}")
        前量 = a
    if 問型[0] == '末':
        if 未 or 帳.末 is not None or 帳.起 is None:
            return None
        v = β
    else:
        if 帳.末 is None:
            return None
        if 未 == 0 and 問型[0] == '步' and (帳.起 != 'x'):
            if 帳.步:
                return None
            差 = 帳.末 - β
            if (差 > 0) != (問型[1] > 0) or 差 == 0:
                return None
            過程.append(f'隱含一步 ＝ |{帳.末}−{β}|')
            return (abs(差), 過程)
        if 未 != 1 or α == 0:
            return None
        if 問型[0] == '起' and 帳.起 != 'x':
            return None
        if 問型[0] == '步' and (帳.起 == 'x' or 隱 != 問型[1]):
            return None
        x = (帳.末 - β) / α
        過程.append(f'末量 {帳.末} ＝ {α}·x＋{β} → x＝{x}')
        v = x
    if v <= 0:
        return None
    x值 = v if 問型[0] != '末' else None
    cur = x值 if 帳.起 == 'x' else 帳.起
    前 = None
    for 號, a, _, _ in 帳.步 if cur is not None else []:
        if 號 == '×':
            cur = cur * a
        else:
            if isinstance(a, tuple):
                a = 前 * a[1]
            a = x值 if a == 'x' else a
            cur = cur + 號 * a
            前 = a
        if cur < 0:
            return None
    return (v, 過程)
_非名60 = {'The', 'A', 'An', 'There', 'If', 'After', 'As', 'When', 'While', 'Then', 'Now', 'He', 'She', 'They', 'It', 'We', 'I', 'You', 'His', 'Her', 'Their', 'Its', 'Our', 'My', 'On', 'In', 'At', 'During', 'Before', 'Today', 'Yesterday', 'Later', 'So', 'But', 'And', 'How', 'What', 'Mr', 'Mrs', 'Ms', 'Dr', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'One', 'Some', 'All', 'Each', 'Every', 'Lake', 'Christmas', 'Halloween', 'Easter', 'Facebook', 'This', 'That', 'These', 'Those', 'Of', 'For', 'With', 'By', 'To', 'From', 'Mom', 'Dad'}

def 量帳(q):
    if 全關60():
        return None
    t = _正(q)
    句們 = C._句(t)
    if len(句們) < 2:
        return None
    問 = 句們[-1]
    陳句 = 句們[:-1]
    m = re.match('(?i)(?:if|after) (.+?),\\s*((?:then )?(?:how|what)\\b.+)$', 問)
    if m:
        陳句 = 陳句 + [m.group(1)]
        問 = m.group(2)
    m = re.match('(?i)((?:how|what)\\b.+?),? if (.+?)\\?$', 問)
    if m:
        陳句 = 陳句 + [m.group(2)]
        問 = m.group(1) + '?'
    m = re.match('(?i)(.+?), (how (?:many|much)\\b.+)$', 問)
    if m and (not re.match('(?i)how\\b', 問)):
        陳句 = 陳句 + [m.group(1)]
        問 = m.group(2)
    if not 問.endswith('?') and (not re.match('(?i)(?:how|what)\\b', 問)):
        return None
    if re.search('(?i)\\band\\b.*\\band\\b', 問):
        return None
    帳 = _帳()
    子們 = []
    for s in 陳句:
        標 = ' '.join(re.findall(f'(?i)\\b(?:{_末標})\\b', s))
        for c in _子句們(s):
            子們.append((c, 標))
    起標子 = [i for i, (c, _) in enumerate(子們) if re.search(f'(?i)\\b(?:initially|earlier|at first|originally|in the beginning)\\b', c)]
    順 = 起標子 + [i for i in range(len(子們)) if i not in 起標子]
    第一 = True
    讀了 = 0
    問起 = _讀問(問, None) == ('起',)
    for i in 順:
        c, 標 = 子們[i]
        r = _讀子句(c, 帳, 第一 and 帳.起 is None, 標, 問起)
        if os.environ.get('A60除錯'):
            print('  子句', repr(c), '→', r, '| 起', 帳.起, '步', [(a, b) for a, b, _, _ in 帳.步], '末', 帳.末, '主', 帳.主, '物', 帳.物, '| 問', 問)
        if r is False:
            return None
        if r:
            讀了 += 1
            if 帳.起 is not None:
                第一 = False
        elif r is None and 帳.起 is None and re.search('\\d', c):
            return None
    問型 = _讀問(問, 帳)
    if not 問型:
        return None
    陳文 = ' '.join(陳句)
    問頭 = _頭(re.sub('(?i)^how (?:many|much) (?:(?:new|more) )?', '', 問)) if re.match('(?i)how (?:many|much) ', 問) else None
    if 問頭 and (not re.search(f"(?i)\\b{re.escape(問頭.rstrip('s'))}", 陳文)):
        return None
    末物 = getattr(帳, '末物', None)
    if 問頭 and 末物 and _頭(末物) and (_頭(末物).lower() not in _停) and (not _同(_頭(末物), 問頭)):
        return None
    if re.search('(?i)\\b(?:bought|got|buys|gets|made|picked) [^.]*\\bfor (?:his|her|their|a|the) [a-z]+\\b', 陳文) or re.search('(?i)\\b[a-z]+ed and [a-z]+ed \\d', 陳文) or re.search('(?i)\\b(?:bought|sold) and (?:bought|sold)\\b', 陳文):
        return None
    if re.search('(?i)\\bafter some\\b', 陳文):
        return None
    人名 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', 陳文) if w not in _非名60}
    if len(人名) >= 2 and re.search('\\b(?:[Hh]e|[Ss]he|[Hh]im|[Hh]er|[Hh]is)\\b', 陳文 + ' ' + 問):
        return None
    if 帳.起 is None and 問型 == ('起',) and 帳.步 and (帳.末 is not None):
        帳.起 = 'x'
    if 帳.起 is None or 讀了 < 2:
        return None
    帳數 = (0 if 帳.起 == 'x' else 1) + (帳.末 is not None) + sum((1 for 號, a, _, _ in 帳.步 if not a == 'x' and (not (號 == '×' and False))))
    陳數 = len(re.findall(f'(?<![\\w/]){_N}(?![\\w/])', ' '.join(陳句)))
    if 陳數 != 帳數:
        return None
    r = _解(帳, 問型)
    if not r:
        return None
    v, 過程 = r
    if v.denominator != 1 and (帳.物 or '').lower() not in ('inches', 'feet', 'meters', 'pounds', 'lbs', 'dollars', 'gallons', 'ounces', 'miles', 'allowance'):
        return None
    return _ok(v, [f"量帳（{帳.主 or ''}／{帳.物 or ''}）"] + 過程 + [f'問{問型[0]} ＝ {v}'])
_容 = 'packs?|packages?|boxes|box|bags?|groups?|rows?|piles?|cases?|loads?|sets?|teams?|bundles?|cartons?|crates?|trays?|shelves|shelf|stacks?'

def _每份(t):
    out = []
    R = [(f'\\b(?:each|every|one|a single) (?P<y>[a-z]+(?:-[a-z]+)?(?: (?!can\\b|could\\b|will\\b|is\\b|should\\b|would\\b|has\\b|have\\b|holds?\\b|gets?\\b|got\\b|takes?\\b|needs?\\b|needed\\b|uses?\\b|carry\\b|carries\\b|fits?\\b|had\\b|contains?\\b|serves?\\b)[a-z]+)?)(?: (?:in|on|at|of) (?:a|the) [a-z]+(?: [a-z]+)?)? (?:can |could |will |is to |should |would )?(?:has|have|holds?|held|contains?|contained|gets?|got|takes?|took|needs?|needed|uses?|used|carry|carries|fits?|hold|take|get|receive[sd]?|seats?|serves?|serve|had|has room for|has a capacity of|is (?:to )?(?:contain|hold)) (?:exactly |only |up to |a maximum of |at most )?(?P<k>{_N})(?: (?P<x>[a-z]+))?', '每Y有K'), (f'\\b(?:each|every|one) (?P<y>[a-z]+) is (?P<k>{_N}) (?P<x>[a-z]+) long\\b', '每Y長K'), (f'\\b[Tt]he capacity of (?:a|an|each|the|one) (?P<y>[a-z]+) is (?P<k>{_N})(?: (?P<x>[a-z]+))?', '容量K'), (f'\\b(?:each|every|per) (?P<y>[a-z]+),? (?:you|he|she|they|we|I) (?:get|gets|got|use|uses|used|need|needs) (?P<k>{_N})(?: (?P<x>[a-z]+))?', '每Y得K'), (f'\\b(?P<k>{_N}) (?P<x>[a-z]+)(?: [a-z]+){{0,3}}? (?:is |are )?(?:(?:in|on|for|to|into) (?:each|every)|per) (?P<y>[a-z]+)\\b', 'K件每Y'), (f'\\b(?P<k>{_N}) (?P<x>[a-z]+) to a (?P<y>{_容})\\b', 'K件一箱'), (f'\\b(?P<k>{_N}) (?P<x>[a-z]+)? ?(?:in|on|into|for|to) each(?: one)?\\b', 'K件每個'), (f'\\b(?P<k>{_N}) (?:each|every|a|per) (?P<y>day|week|hour|minute)\\b', '每時K0'), (f'\\bcharges? (?P<k2>{_N}) (?P<x>dollars|cents) (?:to [a-z]+|for|per) (?:a|an|each|one|every)? ?(?P<y>[a-z]+)\\b', '收費K'), (f'\\b(?:come|comes|are sold|is sold|sold|can be purchased|are purchased|packed|are packed|only came|came|are|is) in (?P<y>{_容}) of (?P<k>{_N})\\b', '裝K'), (f'\\b(?:into|in) (?P<y>{_容}|pieces|piles) (?:of|with) (?P<k>{_N})(?: (?P<x>[a-z]+))?(?: (?:in )?each)?\\b', '分K'), (f'\\bwith (?P<k>{_N})(?: (?P<x>[a-z]+))? (?:in|on) each(?: (?P<y>[a-z]+))?\\b', '每份K'), (f'\\b[Ii]t takes (?P<k>{_N}) (?:(?:grams?|ounces?|feet|pounds?|cups?|kilograms?) of )?(?P<x>[a-z]+)(?: [a-z]+)? to (?:make|build|fill) (?:a|an|one) (?P<y>[a-z]+(?:-[a-z]+)?)\\b', '做一個要K'), (f'\\b(?:a|an|each|every) (?:new )?(?P<y>[a-z]+(?: (?!he\\b|she\\b|they\\b|it\\b|you\\b|we\\b|i\\b)[a-z]+){{0,2}}?) (?:needs|requires|takes|uses) (?P<k>{_N})(?: (?P<x>[a-z]+))?', '一個要K'), (f'\\b(?:a|an|the|each) (?P<y>[a-z]+(?:-[a-z]+)?(?: (?!can\\b|could\\b)[a-z]+)?) (?:can|could) (?:only )?(?:hold|take|carry|transport|fit|seat) (?:up to |a maximum of |at most )?(?P<k>{_N})(?: (?P<x>[a-z]+))?', '容K'), (f'\\b(?:could|can) only carry (?P<k>{_N}) (?P<x>[a-z]+) at a time\\b', '一趟K'), (f'\\b(?:each|one|a|every) (?P<y>[a-z]+(?:-[a-z]+)?) (?:costs?|is) (?:\\$ ?(?P<k>{_N})|(?P<k2>{_N}) (?P<x>dollars|cents|tickets|quarters))\\b', '單價'), (f'\\b(?P<y>[a-z]+) that cost (?:\\$ ?(?P<k>{_N})|(?P<k2>{_N}) (?P<x>dollars|cents|tickets)) (?:each|a piece|apiece)\\b', '單價2'), (f'\\bcost (?:\\$ ?(?P<k>{_N})|(?P<k2>{_N}) (?P<x>dollars|cents|tickets|quarters)) (?:each|a piece|apiece|for each (?P<y>[a-z]+))\\b', '單價3'), (f'\\b(?P<k>{_N}) (?P<x>[a-z]+)(?: of [a-z]+)? (?:in a|a|per|each) (?P<y>day|week|hour|minute|round)\\b', '每時K'), (f'\\b(?:sit|seat|put|place) (?P<k>{_N}) (?P<x>[a-z]+) (?:in|on) (?:every|each) (?P<y>[a-z]+)\\b', '每Y坐K')]
    for rx, 名 in R:
        for m in re.finditer(rx, t, re.I):
            gd = m.groupdict()
            k = gd.get('k') or gd.get('k2')
            if not k:
                continue
            x = gd.get('x')
            x = None if not x or x.lower() in _停 or x.lower() in _動單 else x.lower()
            y = gd.get('y')
            y = y.split()[-1].lower() if y else None
            if y in _停:
                y = None
            out.append((Fraction(k), x, _包(y), (m.start('k') if gd.get('k') else m.start('k2'), m.end('k') if gd.get('k') else m.end('k2')), 名))
    return out

def _包(y):
    if not y:
        return y
    return {'packages': 'packs', 'package': 'pack'}.get(y, y)

def _均分(t):
    out = []
    for m in re.finditer(f'\\b(?:divide[sd]?|split|splits|splitting|share[sd]?|sharing|distribute[sd]?|distributing|arrange[sd]?|placing|place[sd]?|give|gives|giving|sort(?:ed|s)?|serve)\\b[^.?]*?\\b(?:equally |evenly |the same amount |an equal number )?(?:among|between|into|to|in|for) (?:the |her |his |their |all )?(?P<k>{_N})(?: (?:[a-z]+-)?(?P<y>[a-z]+))?', t, re.I):
        out.append((Fraction(m.group('k')), m.group('y'), m.span('k')))
    for m in re.finditer(f'\\b(?:live|lives|are|were|stay|stays|sit|sits) (?:in|among|between) (?P<k>{_N}) (?P<y>[a-z]+(?:-[a-z]+)?) (?:equally|evenly)\\b', t, re.I):
        if all((m.span('k') != o[2] for o in out)):
            out.append((Fraction(m.group('k')), m.group('y'), m.span('k')))
    return out

def _問分(q):
    q = re.sub('\\s+\\?$', '?', q.strip())
    if re.search('(?i)\\b(?:about|approximately|estimate|round|average|percent|fraction)\\b', q):
        return None
    if re.search(f'(?<![\\w/]){_N}(?![\\w/])', q) or re.search('(?i)\\bplus\\b|\\band\\b|,', q):
        return None
    ql = q.lower()
    頭 = _包(_頭(re.sub('^how (?:many|much) (?:(?:extra|more|full|whole|entire|complete) )?(?:of (?:the|his|her|their|these|those) )?(?:pieces of |kinds of )?', '', ql)))
    if re.search("\\b(?:left over|leftover|left|extra|remain(?:ing|s)?|not (?:be )?full|isn't full|is not full|not fully (?:occupied|loaded|filled)|isn't fully (?:occupied|loaded|filled)|unconsumed|last day|not be on|won't be on|will not be)\\b", ql) and (not re.search('\\bhow many (?:' + _容 + '|[a-z]+s) (?:can|could|will|would|did|does|are|were)\\b.*\\b(?:left|extra)\\b.*\\b(?:make|fill)\\b', ql)):
        return ('餘', 頭)
    if re.match('how many (?:will|can|could|did|does|would) (?:each|every)\\b', ql) or re.match('how many(?: [a-z]+)? (?:can|could|will|would|did|does) each\\b', ql):
        return ('每份', None)
    m = re.match('how many (?:(?:full|whole|entire|complete) )?(?:[a-z]+ ){0,2}?([a-z]+(?:-[a-z]+)?)\\b(.*)', ql)
    if m and 頭:
        r = ql[len('how many '):]
        if re.search('\\b(?:are|is|will be|would be) (?:needed|required)\\b|\\b(?:need|needs|needed) to\\b|\\b(?:should|must) (?:be )?(?:rented|bought|used)\\b|\\bmust\\b|\\bdo(?:es)? (?:he|she|they|it|[a-z]+) need\\b|\\bwill (?:he|she|they|it|the [a-z]+|[a-z]+) need\\b|\\bneed(?: in all)?\\??$|\\bneeded\\??$', r) or 頭 in ('trips',):
            return ('進', 頭)
        if re.search('\\b(?:can|could)\\b|\\bwould (?:the [a-z]+|that|this|it|they|he|she) (?:fill(?: up)?|cover|last)\\b|\\bwould they last\\b|\\bwill be (?:filled|full)\\b', r) or re.match('how many (?:full|whole|entire|complete) ', ql):
            return ('商', 頭)
        if re.search('\\beach\\b', r):
            return ('每份', 頭)
        if re.search('\\b(?:will|would) there be\\b|\\b(?:will|would|did|does) (?:she|he|they|it|[a-z]+) (?:have|make|fill|get|play|buy|prepare|use|bake|need)\\b', r):
            return ('整', 頭)
    return None

def 分裝帳(q):
    if 全關60():
        return None
    import math
    t = _正(q)
    句們 = C._句(t)
    if len(句們) < 2 and (not re.search(',\\s*how\\b', t, re.I)):
        if not re.match('(?i)if\\b', t):
            return None
    m = re.search('(?i)(?:^|(?<=[.?!] )|, |\\bknow |\\bfind out )((?:how|what)\\b[^.?!]*\\?)\\s*$', t)
    if not m:
        return None
    問 = m.group(1)
    陳 = t[:m.start(1)]
    m2 = re.match('(?i)(how\\b.+?),? if (.+?)\\?$', 問)
    if m2:
        陳 = 陳 + ' ' + m2.group(2) + '.'
        問 = m2.group(1) + '?'
    m2 = re.match(f'(?i)(how many [a-z ]+?) with (?:them|(?P<w>{_N} [a-z]+(?: of [a-z]+)?))\\?$', 問)
    if m2:
        if m2.group('w'):
            陳 = 陳 + ' She has ' + m2.group('w') + '.'
        問 = m2.group(1) + '?'
    m2 = re.match(f'(?i)how many ({_容}) of ({_N}) (.+)$', 問)
    if m2:
        陳 = 陳 + f' They are in {m2.group(1)} of {m2.group(2)}.'
        問 = f'how many {m2.group(1)} {m2.group(3)}'
    pq = _問分(問)
    if not pq:
        return None
    型, 問物 = pq
    if re.search('(?i)\\b(?:and|including) (?:herself|himself|themselves|me|myself|him|her)\\b|\\bincluding\\b|\\bthe (?:rest|remainder)\\b', 陳 + 問) or (__import__('os').environ.get('讀英文四七剩餘', '1') != '0' and re.search("(?i)\\bthe (?:remaining|leftover|unused|others?)\\b|\\bwhat(?: is|'s) left\\b", 陳 + 問)):
        return None
    if 型 == '餘' and (re.search('(?i)\\bneed|\\bmore\\b|\\bshort\\b', 問) or re.search('(?i)\\bsome (?:full |of the )?(?:' + _容 + '|boxes)\\b|\\bstops?\\b|\\bstopped\\b', 陳)):
        return None
    if 型 == '餘' and (not re.search("(?i)\\b(?:extra|left ?over|not full|isn't full|not fully|isn't fully|last day|unconsumed|not be on|will not be|won't be)\\b", 問)) and (not re.search('(?i)\\b(?:put|puts|putting|pack|packs|packed|packing|split|splits|splitting|divide[sd]?|share[sd]?|as many|fill|filled|make|made|got|get|gets|each|every)\\b', 陳)):
        return None
    if 型 == '餘' and (not re.search("(?i)\\b(?:extra|left ?over|not full|isn't full|not fully|isn't fully|last day|unconsumed|not be on|will not be|won't be)\\b", 問)) and (not re.search('(?i)\\b(?:full|as many|equally|evenly|same number|each)\\b', 陳)):
        return None
    if re.search('(?i)\\b(?:a|an|one) [a-z]+ with \\d', 問):
        return None
    每物 = re.search('(?i)\\beach ([a-z]+)', 問)
    if 型 == '每份' and 每物 and (每物.group(1).lower() not in _停) and (not re.search(f"(?i)\\b{re.escape(每物.group(1).rstrip('s'))}", 陳)):
        return None
    for u in re.findall('(?i)\\b(grams?|milliliters?|millilitres?|centimeters?|meters?|kilograms?|liters?|minutes?|seconds?|hours?|inches|feet|ounces?|pounds?|cups?|quarts?|gallons?|cents?|dollars?)\\b', 問):
        if not re.search(f"(?i)\\b{u.rstrip('s')}", 陳):
            return None
    率們 = _每份(陳)
    均們 = _均分(陳)
    數們 = [(Fraction(x.group(0)), x.span()) for x in re.finditer(f'(?<![\\w/$]){_N}(?![\\w/])|(?<=\\$){_N}(?![\\w/])|(?<=\\$ ){_N}(?![\\w/])', 陳)]
    if len(數們) != 2:
        return None
    if 型 == '每份' or (型 == '餘' and (not 率們) and (len(均們) == 1)):
        if len(均們) != 1 or 率們:
            return None
        if 型 == '餘':
            K, Y, sp = 均們[0]
            總 = [(v, s) for v, s in 數們 if s != sp]
            if len(總) != 1 or K.denominator != 1 or 總[0][0].denominator != 1:
                return None
            v = 總[0][0] % K
            return _ok(Fraction(v), [f'分裝帳：{總[0][0]} 平分成 {K} 份', f'餘 {總[0][0]} mod {K}＝{v}']) if v > 0 else None
        K, Y, sp = 均們[0]
        總 = [(v, s) for v, s in 數們 if s != sp]
        if len(總) != 1:
            return None
        N = 總[0][0]
        if K <= 0 or N.denominator != 1 or K.denominator != 1 or N % K:
            return None
        v = N // K
        return _ok(Fraction(v), [f'分裝帳：{N} 平分成 {K} 份', f'每份 ⌊{N}/{K}⌋＝{v}']) if v > 0 else None
    率們 = [r for r in 率們 if r[0] > 0]
    sps = {r[3] for r in 率們}
    if len(sps) != 1:
        return None
    K, X, Y, sp, 名 = 率們[0]
    if 型 == '餘' and __import__('os').environ.get('帳本逐份受領守門', '1') != '0' and (not re.search("(?i)\\b(?:as many .+? as (?:possible|(?:he|she|they) (?:can|could))|until [^.!?]+?\\b(?:cannot|can't|could not|couldn't) give (?:another|a) (?:full|complete) (?:share|portion))", 陳)):
        from 英文讀解 import 逐份受領尾
        率前 = re.split('(?<=[.!?])\\s+', 陳[:sp[0]])[-1]
        率後 = re.split('(?<=[.!?])\\s+', 陳[sp[1]:], maxsplit=1)[0]
        率句 = 率前 + 陳[sp[0]:sp[1]] + 率後
        if 逐份受領尾(率句):
            return None
    for r in 率們[1:]:
        X = X or r[1]
        Y = Y or r[2]
    總 = [(v, s) for v, s in 數們 if s != sp]
    if len(總) != 1:
        return None
    N, ns = 總[0]
    後 = 陳[ns[1]:]
    if re.match('(?i)^(?: [a-z]+){0,2} (?:out of|from|of|in|for|to) each\\b', 後) and os.environ.get('五一總非每份', '1') != '0':
        return None
    總物 = _頭(re.sub('^ (?:(?:pieces|kilograms?|grams?|pounds?|feet|ounces?|cups?) of )', ' ', 後))
    首 = re.match(' ([a-z]+)', 後)
    總物2 = 總物
    if X and 首 and _同(X, 首.group(1)):
        總物 = X
    if X and 總物 and (not _同(X, 總物)) and (X not in ('dollars', 'cents', 'tickets')) and (總物 not in ('dollars', 'cents')):
        if not (X.lower() in _人子 | _人群 and 總物.lower() in _人子 | _人群):
            return None
    if 名.startswith('單價') and (not re.search('\\$|dollars?|cents?|tickets?|quarters?', 陳[ns[0] - 2:ns[1] + 12])):
        return None
    if K.denominator != 1 or N.denominator != 1 or K <= 0 or (N <= 0):
        return None
    if 型 == '整':
        if N % K:
            return None
        型 = '商'
    if 型 in ('商', '進'):
        if 問物 and Y and (not _同(問物, Y)) and (not 問物 in ('trips',)) and (not (Y in ('day', 'week', 'hour', 'minute') and 問物 in (Y + 's',))):
            return None
        if 問物 and (not Y):
            return None
        v = N // K if 型 == '商' else -(-N // K)
        if 型 == '商' and re.search('(?i)\\bto (?:beat|exceed|pass)\\b', 陳 + 問):
            return None
    else:
        if 問物 and X and (not _同(問物, X)) and (not (總物2 and _同(問物, 總物2))) and (問物 not in ('money', 'more', 'pieces', 'will', 'would', 'did', 'does', 'can', 'is', 'are')) and (not (問物 in ('money',) and X in ('dollars', 'cents'))):
            if not 問物 in ('pieces',):
                return None
        if 問物 and Y and _同(問物, Y):
            return None
        v = N % K
    if v <= 0:
        return None
    式63 = [] if os.environ.get('A1六十三') == '0' else [f'所求：{N} mod {K}＝{v}' if 型 == '餘' else f'所求：⌊{N}÷{K}⌋＝{v}' if 型 == '商' else f'所求：⌈{N}÷{K}⌉＝{v}' if 型 == '進' else f'所求：{型}（{N}、{K}）＝{v}']
    return _ok(Fraction(v), [f"分裝帳：總 {N}（{總物 or ''}）｜每份 {K}（{名}：{X or ''}／{Y or ''}）", f'{型} ＝ {v}'] + 式63)
_乘位 = 'dollars|cents|points|tickets|bucks|minutes|hours|cups|ounces|pounds|songs|seeds|books|biscuits|stickers|marbles|pieces|slices|items|cookies|apples'

def _乘率(t):
    R = [f'\\b(?:each|every|one|a single) (?:[a-z]+ ){{0,3}}?(?:costs?|was|is|were|are) (?P<k>{_N}) (?P<u>dollars|cents|points|tickets|bucks)\\b', f'\\b(?:costs?|cost|charges?|was|were|for|at) (?P<k>{_N}) (?P<u>dollars|cents|tickets|tokens|coins|credits|bucks|points) (?:each|a piece|apiece)\\b', f'\\beach (?:[a-z]+ ){{0,2}}?(?:defeated |destroyed )?(?:gives|gave|earns|earned|is worth|was worth) (?:you |him |her )?(?P<k>{_N}) (?P<u>points|dollars|tickets)\\b', f'\\bscores? (?P<k>{_N}) (?P<u>points) for each\\b', f'\\b(?P<k>{_N}) (?P<u>points|dollars|tickets) (?:for|from) (?:each|every) [a-z]+', f'\\b(?:spent|spends|spend|took|takes) (?:about )?(?P<k>{_N}) (?P<u>minutes|hours)(?: [a-z]+)? on each\\b', f'\\b(?:used|uses|use) (?P<k>{_N}) (?P<u>cups|ounces|pounds)(?: of [a-z]+)? (?:on|for|in) each\\b', f'\\b(?:got|gets|earned|earns) (?:\\w+ )?(?P<k>{_N}) (?P<u>dollars) each\\b', f'\\beach (?:[a-z]+ ){{0,3}}?(?:had|has|have|came with a [a-z ]+ and had|contained|contains) (?:exactly )?(?P<k>{_N}) (?P<u>{_乘位})\\b', f'\\beach (?:[a-z]+ ){{0,2}}?(?:costs?|was|is) (?P<k>{_N}) (?P<u>dollars|cents)\\b', f'\\b(?:meal|ticket|item|one|piece|flower|rose|necklace|game) (?:costs?|was|is) (?P<k>{_N}) (?P<u>dollars|cents)\\b']
    out = []
    for rx in R:
        for m in re.finditer(rx, t, re.I):
            sp = m.span('k')
            if all((sp != o[2] for o in out)):
                out.append((Fraction(m.group('k')), m.group('u').lower(), sp))
    return out

def _兩量(陳, 數們):
    (a, sa), (b, sb) = 數們
    中 = 陳[sa[1]:sb[0]]
    後 = 陳[sb[1]:sb[1] + 60]
    前b = 陳[max(0, sb[0] - 25):sb[0]]
    if re.match('(?i) (?:times|fewer|less|more [a-z]+ than|more than|as many)\\b', 後) or re.search('(?i)\\b(?:twice|half|times)\\s*$', 前b):
        return None
    if re.match("(?i)(?: of (?:them|the [a-z]+|those|these))? (?:wilted|died|didn't|did not|weren't|were not|couldn't|could not|broke|were broken|were rotten|were kids|went bad)\\b", 後) and re.search('(?i)\\bbut\\b|,|\\band\\b|\\bif\\b', 前b + ' '):
        return (a - b, f'{a}−{b}')
    if re.search('(?i)\\ball but $', 前b):
        return (a - b, f'{a}−{b}（all but）')
    if re.search('(?i)\\b(?:started with|bought|had|has)\\b[^.]*$', 陳[:sa[0]]) and re.match('(?i)(?: [a-z]+)? left\\b', 後) and re.search('(?i)\\b(?:had|has|have)(?: only)? $', 前b):
        return (a - b, f'{a}−{b}（剩 {b}）')
    if re.search('(?i)\\bneeded $', 前b) and re.match('(?i)(?: [a-z]+)? total\\b', 後):
        return (b - a, f'{b}−{a}（還差）')
    if re.search('(?i)\\b(?:another|more)\\b', 前b + 後[:12]) or re.match('(?i) more\\b', 後):
        if not re.search("(?i)\\b(?:but|left|needed|didn't|weren't|all but)\\b", 中):
            return (a + b, f'{a}＋{b}')
    if re.fullmatch("(?i) [a-z' -]{0,45}? and (?:[a-z]+ ){0,1}", 中) and (not re.search('(?i)\\b(?:but|left|needed|each|every|per|cost|costs)\\b', 中)) and (not any((w in _減 for w in re.findall('[a-z]+', 中.lower())))):
        return (a + b, f'{a}＋{b}')
    return None

def 合量帳(q):
    if 全關60():
        return None
    t = _正(q)
    m = re.search('(?i)(?:^|(?<=[.?!] )|, )((?:how|what)\\b[^.?!]*\\?)\\s*$', t)
    if not m:
        return None
    問 = m.group(1)
    陳 = t[:m.start(1)]
    m2 = re.match('(?i)(how\\b.+?),? if (.+?)\\?$', 問)
    if m2:
        陳 = 陳 + ' ' + m2.group(2) + '.'
        問 = m2.group(1) + '?'
    if re.search(f'(?<![\\w/]){_N}(?![\\w/])', 問) or re.search('(?i)\\b(?:about|approximately|more than|less than|difference|left|extra|each of|still have|still has|now have|now has)\\b', 問):
        return None
    數們 = [(Fraction(x.group(0)), x.span()) for x in re.finditer(f'(?<![\\w/]){_N}(?![\\w/])', 陳)]
    if len(數們) != 3:
        return None
    乘 = _乘率(陳)
    除 = [r for r in _每份(陳) if r[0] > 0]
    ql = 問.lower()
    if os.environ.get('新錯研究_相對率') != '0' and re.search(f'(?i)\\b(?:costs?|cost|is|are|was|were|sells? for|charges?)\\s+(?:half|twice|thrice|\\d+ times|(?:one|two|three|four|five|six|seven|eight|nine|ten) times)\\s+(?:as much|more|the price)\\b', 陳):
        return None
    if len(乘) == 1 and all((r[3] == 乘[0][2] for r in 除)) and (not re.match('(?i)how many (?!points|songs|minutes|hours|cups|ounces|pounds|tickets|dollars|cents)[a-z]+ (?:could|can)\\b|how many (?:could|can)\\b', 問)):
        K, u, sp = 乘[0]
        兩 = [(v, s) for v, s in 數們 if s != sp]
        if len(兩) != 2:
            return None
        r = _兩量(陳, 兩)
        if not r or r[0] <= 0:
            return None
        C, 說 = r
        名們 = [_頭(陳[s[1]:]) for _, s in 兩]
        if any((n and (_同(n, u) or n in ('points', 'dollars', 'cents', 'tickets', 'bucks', 'minutes', 'hours')) for n in 名們)):
            return None
        率物 = re.search('(?i)\\b(?:each|every|one|the|a) ([a-z]+) (?:costs?|was|is|were|are|gives|earned|earns)\\b[^.]*?' + re.escape(str(K).split('/')[0]), 陳)
        if 率物 and len({n for n in 名們 if n}) == 2 and (sum((1 for n in 名們 if n and _同(n, 率物.group(1)))) == 1):
            return None
        要 = {'dollars': 'how much(?: money)?\\b|\\bcost\\b|\\bspend\\b|\\bspent\\b|\\bbill\\b|\\bearn\\b|\\bpay\\b', 'cents': 'how much(?: money)?\\b|\\bcost\\b', 'bucks': 'how much(?: money)?\\b', 'points': '\\bpoints?\\b|\\bscore\\b', 'tickets': '\\btickets?\\b', 'minutes': '\\bminutes?\\b|how long', 'hours': '\\bhours?\\b|how long', 'cups': '\\bcups?\\b', 'ounces': '\\bounces?\\b', 'pounds': '\\bpounds?\\b'}.get(u, f"\\b{u}\\b|\\b{u.rstrip('s')}\\b")
        if not re.search(要, ql) or re.search('\\bhow many (?!points|songs|minutes|hours|cups|ounces|pounds|tickets|dollars|cents|books|biscuits|seeds|stickers|marbles|pieces|slices|items|cookies|apples)[a-z]+', ql):
            return None
        if re.search('\\b(?:kids|children) eat free\\b|\\bfree\\b', 陳.lower()) and (not re.search('\\bwere kids\\b|\\bwere children\\b', 陳.lower())):
            return None
        v = C * K
        return _ok(v, [f'合量帳：件數 {說}＝{C}', f'×{K} {u} ＝ {v}']) if v > 0 else None
    if len(乘) <= 1 and (len({r[3] for r in 除}) == 1 or (len(乘) == 1 and (not 除))):
        if 除:
            K, X, Y, sp, 名 = 除[0]
        else:
            K, u, sp = 乘[0]
            Y = None
        兩 = [(v, s) for v, s in 數們 if s != sp]
        if len(兩) != 2:
            return None
        r = _兩量(陳, 兩)
        if not r or r[0] <= 0:
            return None
        C, 說 = r
        名們 = [_頭(陳[s[1]:]) for _, s in 兩]
        if 除 and X and any((n and (not _同(n, X)) for n in 名們)):
            return None
        if not 除 and len({n for n in 名們 if n}) > 1:
            return None
        mq = re.match('how many(?: (?:of the |more )?([a-z]+))? (?:could|can|would)\\b.*\\b(?:buy|make|get|fill|have|purchase|afford|do)\\b|how many(?: ([a-z]+))? (?:could|can) (?:they|he|she|you|we) make\\b', ql)
        if not mq:
            return None
        頭 = _包(_頭(re.sub('^how many (?:of the )?', '', ql)))
        if Y and 頭 and (not _同(頭, Y)) and (not _包(頭) == Y):
            return None
        if K <= 0 or C.denominator != 1 or K.denominator != 1:
            return None
        v = C // K
        return _ok(Fraction(v), [f'合量帳：件數 {說}＝{C}', f'÷{K} 捨去 ＝ {v}']) if v > 0 else None
    return None
_總標 = 'a total of|total of|in total|in all|altogether|all together|combined|together'

def 部分和帳(q):
    if 全關60():
        return None
    t = _正(q)
    m = re.search('(?i)(?:^|(?<=[.?!] )|, )((?:how|what)\\b[^.?!]*\\?)\\s*$', t)
    if not m:
        return None
    問 = m.group(1)
    陳 = t[:m.start(1)]
    m2 = re.match('(?i)(how\\b.+?),? if (.+?)\\?$', 問)
    if m2:
        陳 = 陳 + ' ' + m2.group(2) + '.'
        問 = m2.group(1) + '?'
    ql = 問.lower()
    if re.search(f'(?<![\\w/]){_N}(?![\\w/])', 問) or re.search('\\b(?:more|than|left|each|per|every|difference|about|after|now|lost|gave|sold|ate|used|spent|still)\\b', ql):
        return None
    mq = re.match('how (?:many|much)(?: ([a-z]+(?:-[a-z]+)?(?: [a-z]+)?))? (?:are|were|is|was|did|does|do|has|have|had)\\b', ql) or re.match('how old is ([A-Z][a-z]+|[a-z]+)\\b', 問)
    if not mq:
        return None
    數們 = list(re.finditer(f'(?<![\\w/]){_N}(?![\\w/])', 陳))
    if len(數們) < 3 or len(數們) > 5:
        return None
    總, 部 = (None, [])
    其餘句 = re.search('(?i)\\b(?:the rest|the remaining|the others?|all the rest)(?: of (?:the |them|the [a-z]+))?(?: [a-z]+)? (?:are|were|was|is)\\b', 陳)
    for x in 數們:
        前 = 陳[max(0, x.start() - 28):x.start()].lower()
        後 = 陳[x.end():x.end() + 40].lower()
        v = Fraction(x.group(0))
        if re.search(f'\\b(?:{_總標})\\s*$', 前) or re.match(f'(?: [a-z]+){{0,3}} (?:{_總標})\\b', 後) or re.search('\\btotal (?:was|is|of)\\s*$', 前) or re.search('\\btogether (?:they|we|he|she) [a-z]+\\s*$', 前):
            if 總 is not None:
                return None
            總 = (v, x)
            continue
        if re.search('\\b(?:the remaining|the rest|the other)\\s*$', 前):
            部.append((v, x, '其餘'))
            continue
        部.append((v, x, None))
    if 總 is None and 其餘句 and 部 and (部[0][1].start() < 其餘句.start()):
        總 = 部[0][:2]
        部 = 部[1:]
    if len(部) < 2:
        return None
    for v, x, 標 in 部:
        句 = 陳[max(0, 陳.rfind('.', 0, x.start()) + 1):陳.find('.', x.end()) if 陳.find('.', x.end()) > 0 else len(陳)]
        if re.search('(?i)\\b(?:' + '|'.join(sorted({w for w in _減 if ' ' not in w} - {'left'})) + ')\\b', 句) and (not re.search('(?i)\\b(?:of them|of the)\\b', 句)):
            return None
        後 = 陳[x.end():x.end() + 3]
        if re.match(' ?(?:%|percent|dollars|cents|years? old|minutes|hours|days|weeks)', 陳[x.end():x.end() + 12]) and (not re.match('how old', ql)):
            return None
    if 總 is None:
        return None
    if __import__('英文樣板_A1四十七').部分含子群(陳):
        return None
    if re.search('(?i)\\b(?:each|every|per|ratio|times|twice|half|than|as many|as much)\\b|\\d\\.\\d|/|\\d:\\d|\\d ?: ?\\d', 陳) or any((p[0].denominator != 1 for p in 部)) or 總[0].denominator != 1:
        return None
    if any((標 == '其餘' for _, _, 標 in 部)):
        return None
    問物 = (mq.group(1) or '').strip()
    if not 問物 or re.search('\\b(?:in all|altogether|total)\\b', ql):
        return None
    頭 = 問物.split()[0]
    for v, x, _ in 部:
        後 = 陳[x.end():x.end() + 40].lower()
        if re.match(f' (?:of them (?:are|were) |[a-z]+ ){{0,2}}{re.escape(頭)}\\b', 後) or re.match(f' {re.escape(頭)}\\b', 後):
            return None
    if re.match('how old is', 問, re.I):
        if not re.search('(?i)\\b(?:ages|age)\\b', 陳):
            return None
    v = 總[0] - sum((p[0] for p in 部))
    if v <= 0:
        return None
    return _ok(v, ['部分和帳：問沒給數的那一份', f'{總[0]}−(' + '＋'.join((str(p[0]) for p in 部)) + f')＝{v}'])
說法們 = (('量帳', 量帳), ('分裝帳', 分裝帳), ('合量帳', 合量帳), ('部分和帳', 部分和帳))
族 = {'量帳': '單帳鏈', '分裝帳': '總量分配', '合量帳': '率乘量', '部分和帳': '部分比例'}
觸發 = {'量帳': {'some', 'at first', 'begin', 'start', 'initially', 'originally', 'now', 'left', 'after', 'earlier', 'a lot of', 'allowance', 'more', 'kept'}, '分裝帳': {'each', 'every', 'per', 'of ', 'takes', 'hold', 'carry', 'transport', 'equal', 'split', 'divide', 'share', 'a day', 'at a time', 'cost'}, '合量帳': {'each', 'cost', 'costs', 'a piece', 'apiece', 'per'}, '部分和帳': {'total', 'in all', 'altogether', 'together', 'the rest', 'remaining', 'combined'}}
try:
    import 英文樣板_A1五十二 as _F61
    說法們 = 說法們 + _F61.說法們
    族.update(_F61.族)
    觸發.update(_F61.觸發)
except Exception:
    pass
try:
    import 英文樣板_A1五十三 as _F62
    if not any((n == _F62.說法們[0][0] for n, _ in 說法們)):
        說法們 = 說法們 + _F62.說法們
        族.update(_F62.族)
        觸發.update(_F62.觸發)
except Exception:
    pass
try:
    import 英文樣板_A1五十四 as _F63
    if not any((n == _F63.說法們[0][0] for n, _ in 說法們)):
        說法們 = 說法們 + _F63.說法們
        族.update(_F63.族)
        觸發.update(_F63.觸發)
except Exception:
    pass
try:
    import 英文樣板_A1五十五 as _F64
    if not any((n == _F64.說法們[0][0] for n, _ in 說法們)):
        說法們 = 說法們 + _F64.說法們
        族.update(_F64.族)
        觸發.update(_F64.觸發)
except Exception:
    pass
