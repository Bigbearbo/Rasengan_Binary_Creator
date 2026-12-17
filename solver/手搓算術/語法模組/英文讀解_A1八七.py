# -*- coding: utf-8 -*-
import itertools
import os
import re
import sys
from fractions import Fraction
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
中 = []

def 開():
    return os.environ.get('A1八七', '1') != '0' and '--不要A1八七' not in sys.argv
NUM = '\\d+(?:\\.\\d+)?(?:/\\d+)?'
_不規則 = {'people': 'person', 'persons': 'person', 'children': 'child', 'men': 'man', 'women': 'woman', 'feet': 'foot', 'teeth': 'tooth', 'mice': 'mouse', 'geese': 'goose', 'lbs': 'pound', 'lb': 'pound', 'oz': 'ounce', 'hrs': 'hour', 'hr': 'hour', 'mins': 'minute', 'min': 'minute', 'secs': 'second', 'sec': 'second', 'ft': 'foot', 'dollars': 'dollar', 'bucks': 'dollar', 'cents': 'cent', 'kids': 'kid', 'fish': 'fish', 'sheep': 'sheep', 'deer': 'deer', 'series': 'series', 'glasses': 'glass', 'inches': 'inch', 'boxes': 'box', 'dishes': 'dish', 'classes': 'class', 'buses': 'bus', 'sandwiches': 'sandwich', 'peaches': 'peach', 'potatoes': 'potato', 'tomatoes': 'tomato', 'leaves': 'leaf', 'loaves': 'loaf', 'knives': 'knife', 'shelves': 'shelf', 'wolves': 'wolf', 'halves': 'half', 'pieces': 'piece', 'slices': 'slice', 'pages': 'page', 'minutes': 'minute', 'houses': 'house', 'horses': 'horse', 'cookies': 'cookie', 'pies': 'pie', 'ties': 'tie', 'movies': 'movie', 'brownies': 'brownie'}
_時 = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year'}
_副詞期 = {'daily': 'day', 'nightly': 'day', 'weekly': 'week', 'hourly': 'hour', 'monthly': 'month', 'yearly': 'year', 'annually': 'year'}
_時段日 = {'morning', 'evening', 'night', 'afternoon', 'weekday'}
_星期 = {'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'}
_換算 = [('week', 'day', 7), ('hour', 'minute', 60), ('minute', 'second', 60), ('year', 'month', 12), ('year', 'week', 52), ('foot', 'inch', 12), ('yard', 'foot', 3), ('dollar', 'cent', 100), ('pound', 'ounce', 16), ('dozen', 'item', 12), ('gallon', 'quart', 4), ('quart', 'pint', 2), ('meter', 'centimeter', 100), ('kilogram', 'gram', 1000)]
_上位表 = {'person': {'person', 'kid', 'child', 'boy', 'girl', 'man', 'woman', 'adult', 'student', 'teacher', 'guest', 'parent', 'player', 'worker', 'employee', 'member', 'friend', 'teenager', 'senior', 'visitor', 'customer', 'camper', 'attendee'}, 'animal': {'animal', 'pet', 'cat', 'dog', 'bird', 'fish', 'hamster', 'rabbit', 'cow', 'horse', 'pig', 'chicken', 'goat', 'sheep', 'duck', 'parrot', 'turtle', 'puppy', 'kitten', 'snake', 'lizard'}, 'fruit': {'fruit', 'apple', 'orange', 'banana', 'pear', 'peach', 'plum', 'mango', 'grape', 'lemon', 'kiwi', 'strawberry', 'cherry'}, 'flower': {'flower', 'rose', 'tulip', 'daisy', 'lily', 'sunflower', 'carnation', 'orchid', 'daffodil'}, 'vegetable': {'vegetable', 'carrot', 'potato', 'tomato', 'cucumber', 'pepper', 'onion', 'eggplant', 'zucchini', 'lettuce', 'cabbage'}}
_上位詞 = {'person': {'person', 'student', 'guest', 'attendee'}, 'animal': {'animal', 'pet'}, 'fruit': {'fruit'}, 'flower': {'flower'}, 'vegetable': {'vegetable'}}
_長度 = {'inch', 'foot', 'yard', 'meter', 'centimeter', 'mile', 'kilometer'}
_名停 = set('of in on at for per each every a an the and or to with that which who whom from by but than as if before after while when\nleft more less fewer this these those it them he she they his her their its our my your is are was were be been being will would can could\nhas have had does do did into out up down about over under within during total altogether all both then so not no until since through\naround away back there here apiece instead also too just only still each other another some any many much how what why where whose\nshall should must may might cost costs charge charges make makes made take takes took give gives gave get gets got sell sells sold buy\nbuys bought need needs eat eats ate pay pays paid spend spends spent earn earns earned use uses used weigh weighs hold holds contain\ncontains produce produces brew brews last lasts run runs ran walk walks drive drives read reads write writes save saves saved\nworth plus minus times twice half thereafter respectively later earlier ago tall long wide high deep old big large small'.split())
_量詞 = set('cup pair pack box bag piece slice pound ounce gallon liter bottle can jar dozen set bunch sheet carton crate basket bucket\ntray loaf bar roll package packet case handful stack row bundle batch plate bowl glass spoonful teaspoon tablespoon quart pint'.split())
_擋全 = re.compile('(?i)%|\\bor \\$|\\bmore\\b|\\bless\\b|\\bfewer\\b|\\bpercent|\\btwice\\b|\\bhalf\\b|\\bhalves\\b|\\bdouble[ds]?\\b|\\btriple[ds]?\\b|\\bthrice\\b|\\btimes (?:as|more|less|bigger|larger|longer|faster|older|the)\\b|\\bthan\\b|\\baverage\\b|\\bprofit|\\bgain\\b|\\bdiscount|\\b\\d+ off\\b|\\boff (?:of|the)\\b|\\btax\\b|\\btip\\b|\\binterest\\b|\\bolder\\b|\\byounger\\b|\\byears? old\\b|\\bage\\b|\\bfraction\\b|\\bratio\\b|\\bremainder\\b|\\bquarter\\b|\\bthird\\b|\\bfourth\\b|\\bfifth\\b|\\bprobab|\\blikely\\b|\\bchance\\b|\\bodd(?:s)?\\b|\\bincrease|\\bdecrease|\\bpercentage\\b|\\bevery other\\b|\\bbreak[- ]even\\b|\\bsplit\\b|\\bshare(?:s|d)? (?:equally|evenly)|\\bequally\\b|\\bevenly\\b|\\btogether\\b|\\bcombined\\b|\\bfirst\\b|\\bsecond half\\b|\\blast (?:week|month|year|time|night|day)\\b|\\bnext\\b|\\bprevious\\b|\\bremaining\\b|\\bthe rest\\b|\\bthe others?\\b|\\bof them\\b|\\bof (?:the|his|her|their|its) [a-z]+(?: [a-z]+)? (?:are|were|is|was)\\b|\\b\\d+(?:\\.\\d+)? [a-z]+ (?:early|earlier|late|later|ahead|behind|too (?:early|late|soon))\\b')
_問擋 = re.compile('(?i)\\b(?:whole|full|complete|left|remain(?:s|ing)?|more|fewer|less|than|still|change|difference|differ|except|not|neither|nor|longer|shorter|older|younger|faster|slower|further|farther|extra|lose|lost|short|owe|need to (?:save|earn|make)|after|exceeds?|surpass(?:es)?|outnumbers?|how far|how fast|how old|what time|when|which|who|percent|ratio|fraction|average|each of the)\\b|%')
_移除字 = re.compile('ate|eaten|gave|give|given|sold|lost|lose|loses|broke|broken|spent|spend|used|took|threw|donated?|missed|returned?|removed?|removes|subtracted|minus|leaks?|drains?|leaves|leave|still|without|but|away|left|remaining|fewer|less')
_移除 = re.compile("(?i)\\b(?:ate|eats?|eaten|gave|gives?|given|sold|sells?|lost|loses?|broke|breaks?|used|uses?|spent|spends?|took|takes?|threw|throws?|donated?|missed|misses|returned?|remov\\w*|subtract\\w*|paid|pays?|minus|without|but)\\b(?: (?:away|back|up|out))?(?: [a-z']+){0,2} \\$?\\d|\\b\\d+(?: [a-z]+){0,3} (?:left|away|were (?:eaten|broken|lost|sold|given))\\b")

def _單(w):
    w = (w or '').lower().strip(".'")
    if w in _不規則:
        return _不規則[w]
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if re.search('(?:ches|shes|sses|xes|zzes)$', w):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (not w.endswith('us')) and (len(w) > 3):
        return w[:-1]
    return w

def _數值(t):
    if '/' in t:
        a, b = t.split('/')
        return Fraction(int(a), int(b)) if int(b) else None
    return Fraction(t)

def _正規(q):
    import 英文讀解_A1七九 as A79
    s = A79._正規(q)
    s = re.sub('(?i)\\blbs?\\.(?=\\s)', 'pounds', s)
    s = re.sub('(?i)\\boz\\.(?=\\s)', 'ounces', s)
    s = re.sub('(\\d)(?:st|nd|rd|th)\\b', '\\1', s)
    s = re.sub('(?i)\\b(\\d+)\\s*(?:\'\'|\\"|”)', '\\1 inches', s)
    s = re.sub("(?i)\\b(\\d+)\\s*'(?=\\s|[,.?])", '\\1 feet', s)
    s = re.sub('(?i)\\ba single\\b', '1', s)
    return s
from 英文讀解_A1七九 import _句

def _U(*分子, 分母=()):
    d = {}
    for u in 分子:
        d[u] = d.get(u, 0) + 1
    for u in 分母:
        d[u] = d.get(u, 0) - 1
    return frozenset(((k, v) for k, v in d.items() if v))

def _乘(a, b, 號=1):
    d = dict(a)
    for k, v in b:
        d[k] = d.get(k, 0) + 號 * v
    return frozenset(((k, v) for k, v in d.items() if v))

def _印(u):
    上 = [k + ('^%d' % v if v > 1 else '') for k, v in sorted(u) if v > 0]
    下 = [k + ('^%d' % -v if v < -1 else '') for k, v in sorted(u) if v < 0]
    return ('·'.join(上) or '1') + ('/' + '·'.join(下) if 下 else '')

def _時段(w):
    w = w.lower()
    if w in _星期:
        return 'week'
    if w in _時段日:
        return 'day'
    w = _單(w)
    return w

def _片語(字們, i):
    取 = []
    j = i
    while j < len(字們) and len(取) < 4:
        w = 字們[j]
        wl = w.lower()
        if not re.fullmatch("[A-Za-z][A-Za-z'-]*", w) or wl in _名停 or (re.search('(?:ed|ing|ly)$', wl) and 取):
            break
        if wl.endswith("'s"):
            break
        取.append(wl)
        j += 1
        if wl in _不規則 or (wl.endswith('s') and (not wl.endswith('ss')) and (len(wl) > 2)):
            break
    if not 取:
        return (None, i)
    return (_單(取[-1]), j)

def _字化(s):
    s = re.sub('(\\$)\\s*', '\\1', s)
    s = re.sub('(\\d)/(?=[A-Za-z])', '\\1 / ', s)
    return re.findall("\\$?\\d+(?:\\.\\d+)?(?:/\\d+)?|[A-Za-z][A-Za-z'-]*|[/,;:]", s)
_虛 = set('someone something everyone people person they them their there here what when which where how many much'.split())

def _幹(w):
    w = w.lower()
    for suf in ('ing', 'ed', 'es', 's'):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[:-len(suf)]
    return w
_子號 = itertools.count()

class _拒(Exception):
    pass

def _被動出(窗):
    import 規則語言
    m = re.match('(?:' + 規則語言.編譯('句構·被動助動') + ') ([a-z]+)\\b', ' '.join(窗))
    if not m or os.environ.get('八七被動方向', '1') in ('0', 'false', 'False'):
        return False
    from nltk.corpus import wordnet as wn
    import 事件框架, 英文讀解_六三 as 六三
    return 六三.被動方向(事件框架.動詞概念(wn.morphy(m.group(1), 'v') or m.group(1))[0]) == '-'

def _讀子句(子, 前物, 句首每):
    字們 = _字化(子)
    低 = [w.lower() for w in 字們]
    子鍵 = frozenset([_幹(_單(w)) for w in 字們 if re.fullmatch("[a-z][a-z'-]+", w) and w not in _名停 and (w not in _虛)] + [f'#子句{next(_子號)}'])
    量們 = []
    i = 0
    待率 = []
    while i < len(字們):
        w = 字們[i]
        if not re.fullmatch('\\$?\\d+(?:\\.\\d+)?(?:/\\d+)?', w):
            if (低[i] == 'in' and i + 2 < len(字們) and (低[i + 1] == 'the') and (低[i + 2] in ('morning', 'evening', 'afternoon')) or (低[i] == 'at' and i + 1 < len(字們) and (低[i + 1] == 'night'))) and 待率:
                for q in 待率:
                    if not any((k == 'day' for k, v in q[1] if v < 0)):
                        q[1] = _乘(q[1], _U(分母=('day',)))
                待率 = []
                i += 3 if 低[i] == 'in' else 2
                continue
            if 低[i] in _副詞期 and 待率:
                t = _副詞期[低[i]]
                for q in 待率:
                    if not any((k == t for k, v in q[1] if v < 0)):
                        q[1] = _乘(q[1], _U(分母=(t,)))
                待率 = []
                i += 1
                continue
            if 低[i] in ('every', 'each', 'per', 'a', 'an') and i + 1 < len(字們) and (_時段(字們[i + 1]) in _時 or 低[i + 1] in _星期 or 低[i + 1] in _時段日):
                前 = 低[i - 1] if i else ''
                if 前 not in ('for', 'in', 'over', 'during', 'within', 'of', 'than'):
                    t = _時段(字們[i + 1])
                    for q in 待率:
                        if not any((k == t for k, v in q[1] if v < 0)):
                            q[1] = _乘(q[1], _U(分母=(t,)))
                    待率 = []
                    i += 2
                    continue
                elif 低[i] in ('a', 'an') and 前 in ('for', 'in', 'over', 'during', 'within'):
                    t = _時段(字們[i + 1])
                    量們.append([Fraction(1), _U(t), f'{前} a {t}', 子鍵])
                    i += 2
                    continue
            m = re.fullmatch("[A-Za-z][A-Za-z'-]*", w)
            if m and 低[i] not in _名停:
                前物.append(_單(低[i]))
            i += 1
            continue
        錢 = w.startswith('$')
        值 = _數值(w.lstrip('$'))
        if 值 is None:
            raise _拒('數字壞')
        j = i + 1
        if 錢:
            單 = _U('dollar')
            說 = w
        else:
            square = j < len(字們) and 低[j] in ('square', 'sq')
            if square:
                raise _拒('N square U（面積或見方，說法不定）')
            頭, j2 = _片語(字們, j)
            if 頭 is None:
                raise _拒(f'數字 {w} 後面沒有物')
            if 頭 == 'dollar':
                單 = _U('dollar')
            elif 頭 == 'cent':
                單 = _U('cent')
            else:
                單 = _U(頭, 頭) if square else _U(頭)
            說 = f'{w} {頭}'
            j = j2
            if 頭 in _長度 and os.environ.get('讀英文十三尺寸', '1') != '0':
                次 = 1
                while j + 1 < len(字們) and 低[j] == 'by' and re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', 字們[j + 1]):
                    頭2, j3 = _片語(字們, j + 2)
                    if 頭2 != 頭:
                        raise _拒('A U by B V 單位不同')
                    值 = 值 * _數值(字們[j + 1])
                    說 += f' by {字們[j + 1]} {頭2}'
                    次 += 1
                    j = j3
                if 次 > 1:
                    單 = _U(*[頭] * 次)
            前物.append(頭)
            if j + 1 < len(字們) and 低[j] == 'of' and (頭 in _量詞):
                _, j = _片語(字們, j + 1)
        率 = False
        while j < len(字們):
            if 低[j] == '/' and j + 1 < len(字們):
                d, j = _片語(字們, j + 1)
                if not d:
                    break
                單 = _乘(單, _U(分母=(_時段(d),)))
                率 = True
                continue
            if 低[j] in ('for', 'in', 'on') and j + 1 < len(字們) and (低[j + 1] in ('each', 'every', 'a', 'an', 'one', '1')) and (低[j] != 'on' or 低[j + 1] in ('each', 'every')):
                if 低[j + 1] in ('a', 'an', 'one', '1') and (j + 2 < len(字們) and _時段(字們[j + 2]) in _時):
                    break
                d, j2 = _片語(字們, j + 2)
                if not d:
                    break
                if 低[j] == 'in' and 低[j + 1] in ('a', 'an', 'one', '1') and (_時段(字們[j2 - 1]) in _時):
                    break
                單 = _乘(單, _U(分母=(_時段(d),)))
                j = j2
                率 = True
                continue
            if 低[j] in ('per', 'every', 'each', 'a', 'an') and j + 1 < len(字們) and re.fullmatch("[A-Za-z][A-Za-z'-]*", 字們[j + 1]) and (低[j + 1] not in _名停):
                if 低[j] in ('a', 'an') and (not (錢 or 率 or _時段(字們[j + 1]) in _時 or (低[j + 1] in _時段日) or (低[j + 1] in _星期))):
                    break
                d, j2 = _片語(字們, j + 1)
                if not d:
                    break
                單 = _乘(單, _U(分母=(_時段(d),)))
                if 低[j + 1] in ('square', 'sq') and d in _長度 and (os.environ.get('讀英文十三尺寸', '1') != '0'):
                    單 = _乘(單, _U(分母=(d,)))
                if _時段(d) in _時:
                    for q0 in 待率:
                        if not any((k == _時段(d) for k, v in q0[1] if v < 0)):
                            q0[1] = _乘(q0[1], _U(分母=(_時段(d),)))
                    待率 = []
                j = j2
                率 = True
                continue
            if 低[j] == 'each' and 錢:
                物 = [x for x in 前物 if x not in ('dollar', 'cent')]
                if not 物:
                    raise _拒('$N each 找不到物')
                單 = _乘(單, _U(分母=(物[-1],)))
                j += 1
                率 = True
                continue
            if 錢 and 低[j] == 'for' and (j + 1 < len(字們)) and re.fullmatch('\\d+(?:\\.\\d+)?', 字們[j + 1]):
                n = _數值(字們[j + 1])
                d, j2 = _片語(字們, j + 2)
                if not d or not n:
                    raise _拒('$M for N 壞')
                值 = 值 / n
                單 = _乘(單, _U(分母=(d,)))
                說 = f'{w} for {字們[j + 1]} {d}'
                j = j2
                率 = True
                continue
            if not 錢 and 低[j] == 'for' and (j + 1 < len(字們)) and 字們[j + 1].startswith('$'):
                m_ = _數值(字們[j + 1].lstrip('$'))
                值 = m_ / 值
                單 = _乘(_U('dollar'), 單, -1)
                說 = f'{w} for {字們[j + 1]}'
                j += 2
                率 = True
                continue
            if 錢 and 低[j] == 'for' and (j + 1 < len(字們)) and re.fullmatch('[A-Za-z]+', 字們[j + 1]) and (低[j + 1] not in _名停):
                d, j2 = _片語(字們, j + 1)
                if d and 字們[j2 - 1].lower().endswith('s') and (d not in _時):
                    單 = _乘(單, _U(分母=(d,)))
                    j = j2
                    率 = True
                    continue
            break
        每們 = 句首每 if isinstance(句首每, tuple) else (句首每,)
        if 句首每 and (not any((k in 每們 for k, v in 單 if v < 0))) and (not any((k in 每們 for k, v in 單 if v > 0))):
            單 = _乘(單, _U(分母=每們))
            率 = True
        後窗 = 低[j:j + 4]
        if any((_移除字.fullmatch(x) for x in 低[:i])) or _被動出(後窗) or any((x in ('back', 'change', 'refund', 'away', 'out', 'off', 'left', 'remaining', 'leftover') and (not (x == 'left' and 後窗[n + 1:n + 2] == ['to'])) for n, x in enumerate(後窗))):
            說 += ' [移]'
        q = [值, 單, 說, 子鍵]
        量們.append(q)
        if not 率 and (not 錢):
            待率.append(q)
        i = j
    return 量們

def _帳本(段們):
    量們 = []
    for 句號, 句 in enumerate(段們):
        前物 = []
        句首每 = None
        for 子 in re.split('\\s*[,;:]\\s*|\\s+(?=\\band (?:if |then |each |every ))|\\s+(?=\\band (?!the |a |an |his |her |their |its )[a-z]+ \\$?\\d)', 句.rstrip('.!?')):
            子 = re.sub('(?i)^(?:and |then |if |so |but )+', '', 子.strip())
            m = re.match("(?i)^(?:each|every) ([a-z][a-z'-]*(?: [a-z][a-z'-]*){0,2}?)\\b(?= (?:of|is|are|was|were|has|had|have|costs?|weighs?|holds?|contains?|gives?|takes?|makes?|brews?|needs?|uses?|sells?|will|can|would|requires?|produces?|lays?|yields?|earns?|pays?|charges?|grows?|eats?)\\b)", 子)
            if m:
                頭, _ = _片語(m.group(1).split(), 0)
                句首每 = 頭
                if re.match('(?i)(?:square|sq)\\b', m.group(1)) and 頭 in _長度 and (os.environ.get('讀英文十三尺寸', '1') != '0'):
                    句首每 = (頭, 頭)
            elif 句首每 and re.match('(?i)^(?:if )?(?:each|every)\\b', 子):
                句首每 = None
            for q in _讀子句(子, 前物, 句首每 if m or 句首每 else None):
                q.append(句號)
                量們.append(q)
            if not m:
                句首每 = None
    for a in 量們:
        if len(a[1]) == 1 and next(iter(a[1]))[1] == 1:
            u = next(iter(a[1]))[0]
            for b in 量們:
                if b is not a and b[4] == a[4] and (dict(b[1]).get(u) == 1) and any((k in _時 and v < 0 for k, v in b[1])) and (not a[2].startswith(('for a', 'in a'))):
                    raise _拒(f'同句 {a[2]} 沒帶率、{b[2]} 帶率')
    return 量們
_停問 = '(?:do|does|did|will|would|can|could|should|must|is|are|was|were|has|have|had|in|of|per|each|every|for|on|at|to|that|it|there|he|she|they|we|you|i|sat|ate|went|came|got|made|took|saw|ran|fit|fits|go|come|get|make|take|need|needs|remain|left|[a-z]+ed)'

def _所求(問):
    import 所求 as _求
    if _求.共用():
        return _求.單位(問)
    p = 問.strip().rstrip('?.').strip()
    低 = p.lower()
    單, 吃 = (None, '')
    m = re.search("(?i)\\bhow many ((?:[a-z][a-z'-]* ){0,3}?)([a-z][a-z'-]*)(?= " + _停問 + '\\b|(?-i: [A-Z])|$)', p)
    m2 = re.search("(?i)\\b(?:what is|what's|find|calculate|determine|compute)(?: the)? total (?:number|amount|count) of ((?:[a-z]+ ){0,2}?)([a-z]+)\\b", p)
    m3 = re.search("(?i)\\bhow much (?:money|cash)\\b|\\bhow many dollars\\b|\\b(?:total|amount of) (?:money|cost|price|bill|earnings)\\b|\\bhow much (?:(?:will|would|does|did|do|is|are|was|were|should|must|can|could) )[a-z' ]*?\\b(?:cost|pay|earn|make|spend|charge|raise|collect|receive|get paid|be worth|worth|save|owe|bring in)\\b|\\bhow much (?:does|do|did|will|would) (?:it|they|that|this|each) cost\\b|\\bwhat is the (?:total )?(?:cost|price)\\b|\\bhow much (?:is|are|was|were) [a-z' ]+ worth\\b", p)
    m4 = re.search('(?i)\\bhow long\\b|\\bhow much time\\b', p)
    if m3:
        單, 吃 = (_U('dollar'), m3.group(0))
    elif m2:
        單, 吃 = (_U(_單(m2.group(2))), m2.group(0))
    elif m:
        頭 = m.group(2).lower()
        if 頭 in ('more', 'fewer', 'less', 'times', 'total', 'in', 'of'):
            return None
        if 頭 == 'of' or 頭 in _名停:
            return None
        單, 吃 = (_U(_單(頭)), m.group(0))
        mm = re.search('(?i)\\bhow many ([a-z]+) of\\b', p)
        if mm and _單(mm.group(1)) in _量詞:
            單 = _U(_單(mm.group(1)))
        if re.search('(?i)\\bhow many (?:square|sq) ', p):
            單 = _U(_單(頭), _單(頭))
        elif re.search('(?i)\\bhow many (?:cubic) ', p):
            return None
    elif m4:
        mu = re.search('(?i)\\(?\\bin (seconds|minutes|hours|days|weeks|months|years)\\b\\)?', p)
        if mu:
            return (_U(_單(mu.group(1))), m4.group(0) + '|' + mu.group(0), False)
        return (None, m4.group(0), True)
    else:
        return None
    後 = p[p.find(吃.split('|')[0]) + len(吃.split('|')[0]):] if 吃 else p
    md = re.search('(?i)\\b(?:per|each|every|a|an)\\s+(second|minute|hour|day|week|month|year|monday|tuesday|wednesday|thursday|friday|saturday|sunday|evening|morning|night)\\b(?!s)', 後)
    if md and (not re.search('(?i)\\b(?:for|in|over|during|within)\\s+(?:a|an)\\s+' + md.group(1), 後)):
        單 = _乘(單, _U(分母=(_時段(md.group(1)),)))
        吃 += '|' + md.group(0)
    else:
        me = re.search('(?i)\\b(?:at|on|in|to|for) each ([a-z]+)\\b|\\b(?:does|do|did|will|would|can|could|should) each ([a-z]+)\\b|\\bper ([a-z]+)\\b', 後)
        if me:
            d = _單(me.group(1) or me.group(2) or me.group(3))
            單 = _乘(單, _U(分母=(d,)))
            吃 += '|' + me.group(0)
    return (單, 吃, False)

def _上位(u):
    if len(u) != 1:
        return None
    (k, v), = tuple(u)
    if v != 1:
        return None
    for 群, 成 in _上位表.items():
        if k in 成:
            return 群
    return None

def _加(u1, u2):
    if u1 == u2:
        return u1
    g1, g2 = (_上位(u1), _上位(u2))
    if g1 and g1 == g2:
        return _U(g1)
    return None

def _可乘(u1, u2):
    if not u1 or not u2:
        return True
    d1, d2 = (dict(u1), dict(u2))
    if any((d1[k] * d2[k] < 0 for k in d1 if k in d2)):
        return True
    if len(u1) == 1 and len(u2) == 1:
        (a, x), = tuple(u1)
        (b, y), = tuple(u2)
        if x == 1 and y == 1 and (a == b) and (a in _長度):
            return True
    return False

def _正名(u):
    out = {}
    for k, v in u:
        for 群, 詞 in _上位詞.items():
            if k in 詞:
                k = 群
                break
        out[k] = out.get(k, 0) + v
    return frozenset(((k, v) for k, v in out.items() if v))

def _合理(u):
    正 = [(k, v) for k, v in u if v > 0]
    負 = sum((-v for _, v in u if v < 0))
    if len(正) != 1 or 負 > 2 or any((v < -1 for _, v in u)):
        return False
    k, v = 正[0]
    return v == 1 or (v == 2 and k in _長度)
_上限 = 4000

def _唯一兩槽乘積(量們, 選們, 目標, 准加):
    if len(量們) != 2 or 選們 or 准加 or any((len(x) < 5 for x in 量們)):
        return False
    a, b = (x[1] for x in 量們)
    if {len(a), len(b)} != {1, 2} or len(目標) != 1:
        return False
    if not (_可乘(a, b) and _乘(a, b) == 目標 and _合理(目標)):
        return False
    目 = _正名(目標)
    return all((u is None or _正名(u) != 目 for u in (_加(a, b), _乘(a, b, -1), _乘(b, a, -1))))

def _對位(量們, 選們, 目標, 准加=False):
    全 = 量們 + 選們
    n, k = (len(量們), len(選們))
    if n + k > 9:
        raise _拒('量太多')
    表 = {}
    基 = {x[1] for x in 量們}
    for i, x in enumerate(全):
        v, u, 說 = (x[0], x[1], x[2])
        鍵 = x[3] - {_幹(_單(k)) for k, _ in u} - {_幹(k) for k in _時} - {_幹(k) for k in _副詞期} - _時段日 - _星期 if len(x) > 3 else None
        表[1 << i] = {(u, v): (說, False, 鍵, '基' if i < n else '換')}
    for mask in range(1, 1 << n + k):
        if mask in 表:
            continue
        結 = {}
        sub = mask - 1 & mask
        while sub:
            a, b = (sub, mask ^ sub)
            if a in 表 and b in 表 and 表[a] and 表[b]:
                for (u1, v1), (s1, p1, k1, t1) in 表[a].items():
                    for (u2, v2), (s2, p2, k2, t2) in 表[b].items():
                        if a < b:
                            uu = _加(u1, u2)
                            if uu is not None:
                                if k1 is not None and k2 is not None:
                                    if k1 & k2 or 准加:
                                        結.setdefault((uu, v1 + v2), (f'({s1}+{s2})', True, k1 | k2, '+'))
                                elif k1 is None and k2 is None and ('換' not in (t1, t2)):
                                    結.setdefault((uu, v1 + v2), (f'({s1}+{s2})', True, None, '+c'))
                            if _可乘(u1, u2):
                                uu = _乘(u1, u2)
                                if _合理(uu):
                                    結.setdefault((uu, v1 * v2), (f'{s1}×{s2}', p1 or p2, None, '×'))
                        消 = _可乘(u1, _乘(frozenset(), u2, -1))
                        if v2 and (消 or not {x for x, y in u2 if y > 0} & {'dollar', 'cent'}):
                            uu = _乘(u1, u2, -1)
                            if _合理(uu) and (消 or (uu not in 基 and (not 准加))):
                                結.setdefault((uu, v1 / v2), (f'{s1}÷({s2})', p1 or p2, None, '÷'))
                        if len(結) > _上限:
                            raise _拒('組合太多')
            sub = sub - 1 & mask
        表[mask] = 結
    滿 = (1 << n) - 1
    答 = {}
    用加 = False
    for r in range(k + 1):
        for 選 in itertools.combinations(range(k), r):
            mask = 滿 | sum((1 << n + j for j in 選))
            for (u, v), (s, p, kk, t) in 表.get(mask, {}).items():
                if t in (('換',) if 准加 else ('+', '基', '換')):
                    continue
                if u == 目標 or _正名(u) == _正名(目標):
                    答.setdefault(v, []).append(s)
                    用加 = 用加 or p
    return (答, 用加)

def _換算們(量們, 目標, 有星期=False):
    出現 = set()
    for x in 量們:
        出現 |= {k for k, _v in x[1]}
    出現 |= {k for k, _v in 目標}
    選 = []
    for 大, 小, 倍 in _換算:
        if (大, 小) == ('week', 'day') and 有星期:
            continue
        if 大 in 出現 and 小 in 出現:
            選.append((Fraction(倍), _U(小, 分母=(大,)), f'{倍}{小}/{大}'))
    return 選
_所求補開 = os.environ.get('A1九二_所求', '1') != '0' and '--不要A1九二_所求' not in sys.argv
_錢名 = '(?:cost|price|income|revenue|earnings|bill|salary|budget|expense|expenses|fee|fare)'
_重量 = {'pound', 'ounce', 'kilogram', 'kg', 'gram', 'ton'}

def _所求補(主, 題身):
    import 所求 as _求
    if _求.共用():
        return _求.單位補(主, 題身)
    p = 主.strip().rstrip('?.').strip()
    m = re.search("(?i)\\b(?:what(?:'s| is| was| will be| would be)|calculate|find|determine|compute|how much is)\\s+(?:the |his |her |their |its |this |that )?(?:total )?(?:" + _錢名 + '\\b|amount\\b(?! of (?!this|that|the order|the bill|money)))', p)
    if m:
        單, 吃 = (_U('dollar'), m.group(0))
    else:
        m = re.search("(?i)\\bhow much ((?:[a-z][a-z'-]* ){0,2}?)([a-z][a-z'-]*) (?=(?:does|do|did|will|would|is|are|was|were|can|could|should|must|has|have|had)\\b)", p)
        w = re.search("(?i)\\b(?:what(?:'s| is| was| will be| would be)|calculate|find|determine)\\s+(?:the )?total weight of\\b", p)
        if m:
            頭 = m.group(2).lower()
            if 頭 in ('money', 'cash', 'time', 'more', 'less', 'longer') or 頭 in _名停:
                return None
            if re.search('(?i)(?<![\\w.])\\d+(?:\\.\\d+)?\\s*' + re.escape(m.group(2)) + '\\b', 題身):
                單 = _U(_單(頭))
            else:
                us = {_單(x.lower()) for x in re.findall('(?i)(?<![\\w.])\\d+(?:\\.\\d+)?\\s+([a-z]+) of (?:[a-z]+ ){0,2}?' + re.escape(_單(頭)), 題身)}
                if len(us) != 1:
                    return None
                單 = _U(us.pop())
            吃 = m.group(0)
        elif w:
            us = {_單(x.lower()) for x in re.findall('(?i)(?<![\\w.])\\d+(?:\\.\\d+)?\\s*([a-z]+)\\b', 題身)} & (_重量 | {'kilo', 'kgs'})
            us = {'kilogram' if x in ('kg', 'kgs', 'kilo') else x for x in us}
            if len(us) != 1:
                return None
            單, 吃 = (_U(us.pop()), w.group(0))
        else:
            return None
    後 = p[p.find(吃) + len(吃):]
    md = re.search('(?i)\\b(?:per|each|every|a|an)\\s+(second|minute|hour|day|week|month|year)\\b(?!s)', 後)
    if md and (not re.search('(?i)\\b(?:for|in|over|during|within)\\s+(?:a|an)\\s+' + md.group(1), 後)):
        單 = _乘(單, _U(分母=(_時段(md.group(1)),)))
        吃 += '|' + md.group(0)
    else:
        me = re.search('(?i)\\b(?:at|on|in|to|for) each ([a-z]+)\\b|\\bper ([a-z]+)\\b', 後)
        if me:
            單 = _乘(單, _U(分母=(_單(me.group(1) or me.group(2)),)))
            吃 += '|' + me.group(0)
    return (單, 吃, False)

def _自消(式, 量們):
    for x in 量們:
        if '÷(' + x[2] + ')' not in 式:
            continue
        for y in 量們:
            餘 = 式.replace('÷(' + x[2] + ')', '', 1)
            if y is not x and y[1] == x[1] and (餘.count(y[2]) > 餘.count('÷(' + y[2] + ')')):
                return True
    return False
_人守寬 = os.environ.get('A1九二_人名', '1') != '0' and '--不要A1九二_人名' not in sys.argv
_量上限 = 7
_主語寬 = False
_非人大寫 = set('Then Today Yesterday Tomorrow Tonight Overall About This That These Those After Before During When While Later Now\nAlso However So But And With Without Once Last Next First Finally Meanwhile His Her Their Its We You Our My Your Since Because\nAlthough Even All Some Both Half One Two Three Four Five Six Seven Eight Nine Ten Not No Unfortunately Luckily Additionally\nAltogether Together Afterward Afterwards Next Lastly Second Third Instead Initially Originally Currently Recently Every Each\nJanuary February March April May June July August September October November December\nMondays Tuesdays Wednesdays Thursdays Fridays Saturdays Sundays Monday Tuesday Wednesday Thursday Friday Saturday Sunday\nMr Mrs Ms Dr Miss'.split())

def 算(q, 詳=False, 准加=False):
    s = _正規(q)
    if _擋全.search(re.sub('(?i)\\b(?:together|combined)\\b', ' ', s) if 准加 else s):
        raise _拒('題中有本件不處理的運算詞（%／倍／比較／平均／分數詞…）')
    句們 = _句(s)
    if len(句們) < 2:
        raise _拒('句數不足')
    問 = 句們[-1]
    if not (問.endswith('?') or re.match('(?i)^(?:calculate|find|determine|compute|what)\\b', 問)):
        raise _拒('最後一句不是問句')
    陳 = 句們[:-1]
    import 所求 as _求
    if _求.共用():
        析 = _求.解析(問, ' '.join(陳), 式='八七', 補=_所求補開)
        條, 主 = (list(析.條件), 析.主問)
        if '雙所求' in 析.提示:
            raise _拒('雙所求（一題問兩個量，答案格式不明）')
        if _問擋.search(主):
            raise _拒('所求有 剩／差／比較／平均 提示（本件不做）')
        求 = (析.單位, 析.吃, 析.時未定) if 析.單位 is not None or 析.時未定 else None
    else:
        條 = []
        主 = 問
        m = re.match('(?i)^(?:if|given that|assuming) (.+?),? (?:then )?((?:how|what|calculate|find|determine)\\b.*)$', 主)
        if m:
            條.append(m.group(1))
            主 = m.group(2)
        m = re.match('(?i)^(.*?\\b(?:how|what)\\b.*?)(?:,)? (?:if|when|assuming) (.+?)\\??$', 主)
        if m:
            條.append(m.group(2))
            主 = m.group(1)
        m = re.match('(?i)^(.+?), ((?:how|what|calculate|find)\\b.*)$', 主)
        if m and re.search('\\d', m.group(1)):
            條.append(m.group(1))
            主 = m.group(2)
        if _問擋.search(主):
            raise _拒('所求有 剩／差／比較／平均 提示（本件不做）')
        求 = _所求(主)
        if not 求 and _所求補開:
            求 = _所求補(主, ' '.join(陳 + 條))
    if not 求:
        raise _拒('問句讀不出所求單位')
    目標, 吃, 時未定 = 求
    餘 = 主
    for x in 吃.split('|'):
        if x:
            餘 = 餘.replace(x, ' ', 1)
    if re.search('\\b\\d', 餘) and (not re.search('(?i)\\b(?:in|for|over|during|within|after) \\d', 餘)):
        raise _拒('所求裡有數字（不是期間）')
    量們 = _帳本(陳 + 條 + [餘])
    if 條 and 目標 and (os.environ.get('A1八八_同事', '1') != '0'):
        陳幹 = {_幹(_單(w)) for w in re.findall('[a-z]+', ' '.join(陳).lower())}
        條幹 = {_幹(_單(w)) for w in re.findall('[a-z]+', ' '.join(條).lower())}
        問詞 = {_幹(_單(w)) for w in re.findall('[a-z]+', 餘.lower()) if w not in _名停 and w not in _虛 and (len(w) > 2)} - {_幹(k) for k in _時} - {_幹(_單(k)) for k, _ in 目標}
        只條 = 問詞 & 條幹 - 陳幹
        目正 = {k for k, v in 目標 if v > 0}
        條主 = [x for x in 量們 if len(陳) <= x[4] < len(陳) + len(條) and {k for k, v in x[1] if v > 0} & 目正]
        if 只條 and (not 條主):
            raise _拒(f'所求的動作／物件 {sorted(只條)} 只在條件裡、所求單位的量在題身（不同件事）')
    if not 量們:
        raise _拒('帳本沒有量')
    if len(量們) > _量上限:
        raise _拒('量太多')
    數總 = len(re.findall('(?<![\\w.])\\$?\\d+(?:\\.\\d+)?(?:/\\d+)?(?![\\w.]*\\d)', ' '.join(陳 + 條 + [餘])))
    n吃 = sum(((2 if ' for ' in x[2] and re.search('\\d.* for .*\\d', x[2]) else 1) + len(re.findall(' by \\d', x[2])) for x in 量們 if not x[2].startswith(('for a', 'in a'))))
    if n吃 != 數總:
        raise _拒(f'有數字沒讀成量（{數總} 個數、讀成 {n吃}）')
    if 時未定:
        時們 = {k for x in 量們 for k, v in x[1] if k in _時}
        if len(時們) != 1:
            raise _拒('how long 的單位不定')
        目標 = _U(時們.pop())
    人們 = set(re.findall('\\b([A-Z][a-z]+)\\b', ' '.join((t for t in 陳 if not 准加 or re.search('\\d', t)))))
    問人 = set(re.findall('(?<!^)\\b([A-Z][a-z]+)\\b', 主.strip())) - {'How', 'What', 'If', 'I'}
    if _人守寬:
        人們 = 人們 - _非人大寫
        問人 = 問人 - _非人大寫
    if 問人 and len(人們 - {'Each', 'Every', 'If', 'The', 'There', 'A', 'An', 'He', 'She', 'They', 'In', 'On', 'At', 'For', 'It'} - 問人 - set(re.findall('\\b(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day\\b', ' '.join(陳)))) > 0:
        raise _拒('問句點名一人、題中另有別人（本件不分主體）')
    物們 = {k for x in 量們 for k, v in x[1] if v > 0 and k not in _時 and (k not in ('dollar', 'cent'))}
    問字 = {_單(w) for w in re.findall('[a-z]+', 主.lower())} - {k for k, _ in 目標}
    if len(物們) >= 2 and 問字 & 物們:
        raise _拒(f'所求只點名部分物 {sorted(問字 & 物們)}')
    m = re.search('(?i)\\b(?:on|for) (?:the |his |her |their |all (?:the |of the )?)?([a-z]+)\\b', 餘)
    if m and _單(m.group(1)) not in _時 and (_單(m.group(1)) not in 物們) and (m.group(1).lower() not in _名停) and (not re.search('(?i)\\b' + re.escape(m.group(1)[:-1] if len(m.group(1)) > 4 else m.group(1)), ' '.join(陳 + 條))):
        raise _拒(f'所求點名題中沒有的物 {m.group(1)}')
    m = re.search('(?i)\\b(?:did|does|do|will|would|can|could|should|must) (?:the |a |an |his |her |their )([a-z]+)\\b', 主)
    if m and m.group(1).lower() not in ('total', 'whole', 'same') and (not re.search('(?i)\\b' + re.escape(_單(m.group(1))), ' '.join(陳))):
        raise _拒(f'所求主語 {m.group(1)} 題中沒有')
    條人 = {w for w in re.findall('\\b([A-Z][a-z]+)\\b', ' '.join([t for t in 條 if not 准加 or re.search('\\d', t)] + [主])) if w.lower() not in _名停 | {'with', 'given', 'assuming', 'calculate', 'find', 'determine', 'during', 'since'}} - {'How', 'What', 'If', 'I', 'Calculate', 'Find', 'Determine', 'Given', 'Assuming'}
    if 條人 - set(re.findall('\\b([A-Z][a-z]+)\\b', ' '.join(陳))) - {'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'} - (_非人大寫 | {'Knowing', 'Considering', 'Suppose', 'Supposing'} if _人守寬 else set()):
        raise _拒('問句／條件點名題身沒有的人')
    if re.search('(?i)\\b(?:today|yesterday|tomorrow|tonight|this morning|on (?:mon|tues|wednes|thurs|fri|satur|sun)day)\\b', 主):
        raise _拒('所求限定時段')
    if re.search('(?i)\\beach\\b', 餘):
        raise _拒('所求還有 each（每人／每份）沒吃到')
    if re.search('(?i)\\bhow many [a-z ]*\\band\\b', 主):
        raise _拒('所求是兩種物')
    頭 = next((k for k, v in 目標 if v > 0), '')
    mq = re.search('(?i)\\bhow many ((?:[a-z]+ ){1,3})' + re.escape(頭[:4]), 主)
    if mq or re.search('(?i)\\bhow many [a-z]+ of [a-z]+', 主):
        前字 = {w.lower() for w in re.findall('(?i)\\b([a-z]+) ' + re.escape(頭[:4]) + '[a-z]*\\b', ' '.join(陳 + 條))} - _名停
        of字 = {w.lower() for w in re.findall('(?i)\\b' + re.escape(頭[:4]) + '[a-z]* of ([a-z]+)', ' '.join(陳 + 條))}
        if len(前字) >= 2 or len(of字) >= 2:
            raise _拒('所求物有修飾、題中同物有不同修飾')
    if re.search('(?i)\\bhow many [a-z]+ of ([a-z]+)', 主):
        of們 = {_單(w) for w in re.findall('(?i)\\d+ (?:[a-z]+ )?[a-z]+ of ([a-z]+)', ' '.join(陳 + 條))}
        if len(of們) >= 2:
            raise _拒('所求 U of X、題中有多種 X')
    m = re.search('(?i)\\b(?:did|does|do|will|would|can|could|should|must) (?:the |a |an |his |her |their )?([a-z]+)\\b', 主)
    if m and _主語寬 and m.group(1)[:1].isupper() and ({w for w in re.findall('\\b([A-Z][a-z]+)\\b', ' '.join(陳)) if w not in _非人大寫 and w.lower() not in _名停 | _虛} == {m.group(1)}):
        m = None
    if m and m.group(1).lower() not in _名停 | _虛 | {'i', 'you', 'we', 'he', 'she', 'it', 'they', 'total', 'whole'}:
        含 = [t for t in 陳 + 條 if re.search('(?i)\\b' + re.escape(_單(m.group(1))), t)]
        if 含 and (not any((re.search('\\d', t) for t in 含))):
            raise _拒(f'所求主語 {m.group(1)} 在題中沒有帶數的句子')
    if 目標 == _U('dollar') and 'dollar' not in {k for x in 量們 for k, _ in x[1]}:
        raise _拒('問錢但題中只有 cents（單位不定）')
    有星期 = bool(re.search('(?i)\\b(?:mon|tues|wednes|thurs|fri|satur|sun)days?\\b|\\bweekdays?\\b|\\bweekends?\\b|\\bschool (?:week|day)s?\\b|\\bevery day that\\b|\\bdays? that (?:start|begin)', s))
    選們 = _換算們(量們, 目標, 有星期)
    import 引擎等價快取 as 快
    當題 = 快.當題()
    方案 = 當題.立案(q, 量們, 目標) if 當題 and (not 詳) and _唯一兩槽乘積(量們, 選們, 目標, 准加) else None
    舊 = 當題.取(方案) if 方案 else None
    if 舊 is not None:
        值, 式 = 方案.驗算(舊[0])
        答, 用加 = ({值: [式]}, False)
    else:
        答, 用加 = _對位(量們, 選們, 目標, 准加)
    if 詳:
        print('所求：', _印(目標), '｜條件：', 條)
        for x in 量們:
            print('  量：', x[2], '=', x[0], _印(x[1]))
        print('  可選換算：', [x[2] for x in 選們])
        for v, ss in 答.items():
            print('  路：', v, ss[:3])
    if not 答:
        raise _拒(f'帳本湊不出所求單位 {_印(目標)}')
    if len(答) > 1:
        raise _拒(f'多條路徑值不同 {sorted((float(x) for x in 答))[:4]}')
    值, 式們 = next(iter(答.items()))
    if _人守寬 and _自消(式們[0], 量們):
        raise _拒('路徑裡同單位題給量一乘一除自己抵掉')
    用到 = [x for x in 量們 if x[2] and x[2] in 式們[0]]
    加過 = lambda x: x[2] + '+' in 式們[0] or '+' + x[2] in 式們[0]
    if any((x is not y and x[1] == y[1] and (x[0] == y[0]) and (not 加過(x)) and (not 加過(y)) for i, x in enumerate(用到) for y in 用到[i + 1:])) and os.environ.get('A1八七_重述同批', '1') != '0':
        raise _拒('路徑用到兩個同值同單位的題給量（同一批重述），不是兩個量')
    for x in 量們:
        u, 說 = (x[1], x[2])
        if 說.endswith('[移]') and _合理(u) and all((e > 0 for _, e in u)) and (sum((1 for y in 量們 if y[1] == u or (_上位(u) and _上位(y[1]) == _上位(u)))) > 1):
            raise _拒(f'移除量 {說} 和存量同單位（要減，本件不做）')
    if 用加 and any((y[2].endswith('[移]') for y in 量們)):
        raise _拒('要相加但題中有移除動詞')
    if 值 <= 0:
        raise _拒('答不為正')
    錢時 = {'dollar', 'cent'} | _時 | _長度 | {'pound', 'ounce', 'gallon', 'cup', 'mile'}
    if not {k for k, v in 目標 if v > 0} & 錢時 and 值.denominator != 1:
        raise _拒('物件數不是整數')
    if (值 * 100).denominator != 1:
        raise _拒('答不是兩位小數')
    說 = f'所求 {_印(目標)}；{式們[0]} = {值}'
    _末[0] = (量們 + 選們, 式們[0], 目標)
    if 方案 and (not 用加):
        期值, 期式 = 方案.驗算(快.兩槽乘法)
        if 答 == {期值: [期式]}:
            當題.觀察(方案, f'（A1八七 通用問句：{說}）', 值, 舊)
    return (值, 說)
八七來源 = 'A1八七:通用問句'
_末 = [None]

def _吐表(q, 全, 式, 目標):
    if os.environ.get('八七吐表', '1') in ('0', 'false', 'False'):
        return None
    try:
        import 事實旁路 as FB
        名 = {}
        for i, x in sorted(enumerate(全), key=lambda p: -len(p[1][2])):
            if x[2] in 名.values() or not x[2] or x[2] not in 式:
                continue
            名[f'q{i + 1}'] = x[2]
        e = 式
        for k, s in sorted(名.items(), key=lambda p: -len(p[1])):
            e = e.replace(s, f' {k} ')
        e = e.replace('×', ' * ').replace('÷', ' / ')
        if not re.fullmatch('[\\s()*/+]*', re.sub('\\bq\\d+\\b', '', e)) or not re.search('q\\d', e):
            return None
        用 = set(re.findall('q\\d+', e))
        行 = ['# 來源：A1八七 通用問句（唯一路徑：量之間的 ＋×÷，求解前吐表）', f'# 所求單位：{_印(目標)}']
        行 += [f'量 {k} = {FB.字(Fraction(全[int(k[1:]) - 1][0]))} ; {名[k]}' for k in sorted(用, key=lambda k: int(k[1:]))]
        行.append('問 ' + re.sub('\\s+', ' ', e).strip())
        表 = '\n'.join(行) + '\n'
        FB.吐(q, 八七來源, 表)
        return 表
    except Exception:
        return None

def 解(q):
    if 中:
        return None
    _末[0] = None
    try:
        值, 說 = 算(q)
    except _拒:
        return None
    except Exception:
        return None
    if _末[0]:
        _吐表(q, *_末[0])
    v = int(值) if 值.denominator == 1 else float(值)
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '過程': [f'（A1八七 通用問句：{說}）', f'答：{v}']}

def 拒因法(算法, 拒類):

    def 拒因(q):
        try:
            算法(q)
            return None
        except 拒類 as e:
            return str(e)
        except Exception as e:
            return f'例外 {type(e).__name__}: {e}'
    return 拒因
拒因 = 拒因法(算, _拒)
if __name__ == '__main__':
    for q in sys.argv[1:]:
        if not q.startswith('--'):
            try:
                print(算(q, 詳=True))
            except _拒 as e:
                print('拒：', e)
