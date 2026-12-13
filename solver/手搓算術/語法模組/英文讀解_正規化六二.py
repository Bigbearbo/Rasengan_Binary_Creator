# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
from fractions import Fraction

def 開():
    return os.environ.get('英文讀解_六二群', '1') != '0' and '--不要讀解_六二群' not in sys.argv

def _子(k):
    return f'--不要讀解_六二群_{k}' not in sys.argv
_數詞 = 'two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split()
_數 = '(?:\\d[\\d,]*(?:\\.\\d+)?|' + '|'.join(_數詞) + ')'
_不規複 = {'children': 'child', 'people': 'person', 'men': 'man', 'women': 'woman', 'geese': 'goose', 'mice': 'mouse', 'puppies': 'puppy', 'babies': 'baby', 'ponies': 'pony', 'families': 'family', 'cities': 'city', 'countries': 'country', 'parties': 'party'}
_不規過 = {'gave', 'had', 'made', 'got', 'bought', 'sold', 'ate', 'took', 'brought', 'drank', 'ran', 'rode', 'wrote', 'drew', 'found', 'kept', 'spent', 'paid', 'caught', 'laid', 'grew', 'won', 'lost', 'read', 'sent', 'built', 'fed', 'held', 'sang', 'swam'}
_es尾 = ('s', 'x', 'z', 'ch', 'sh', 'o')

def _單(y):
    y = y.lower()
    if y in _不規複:
        return _不規複[y]
    if y.endswith('ies') and len(y) > 4:
        return y[:-3] + 'y'
    if re.search('(?:ss|x|ch|sh)es$', y):
        return y[:-2]
    return y[:-1] if y.endswith('s') and (not y.endswith('ss')) else y

def _三單(v):
    lv = v.lower()
    if lv.endswith('ed') or lv in _不規過:
        return v
    if lv == 'have':
        return 'has'
    if lv == 'do':
        return 'does'
    if lv == 'go':
        return 'goes'
    if re.search('[^aeiou]y$', lv):
        return v[:-1] + 'ies'
    if lv.endswith(_es尾):
        return v + 'es'
    return v + 's'

def _句們(q):
    return [x for x in _句成.切句(q.strip()) if x]
_群 = re.compile('\\b(?P<n>' + _數 + ') (?:(?:[a-z]+) )?(?P<y>[a-z]+(?:s|children|people|men|geese|mice))\\b', re.I)
_他們每 = re.compile('^(?P<s>They|The (?P<y>[a-z]+s)) each (?P<v>[a-z]+)\\b', re.I)

def _一(身):
    用 = False
    新 = list(身)
    for i, s in enumerate(身):
        m = _他們每.match(s)
        if not m:
            continue
        if m.group('y'):
            y = _單(m.group('y'))
        else:
            if i == 0:
                continue
            群們 = {_單(g.group('y')) for g in _群.finditer(身[i - 1])}
            群們 = {g for g in 群們 if g not in ('dollar', 'cent', 'minute', 'hour', 'day', 'week', 'month', 'year', 'time', 'mile', 'pound')}
            if len(群們) != 1:
                continue
            y = 群們.pop()
        新[i] = f"Each {y} {_三單(m.group('v'))}" + s[m.end():]
        用 = True
    return (新, 用)
_全 = re.compile('\\b[Aa]ll (?:of )?(?:the )?(?P<y>[a-z]+s)(?P<loc> (?:in|on|at) (?:his|her|their|the|its|my|our) [a-z]+(?: [a-z]+)?)? (?:also )?(?P<v>have|cost|weigh|contain|hold|need|take) (?P<n>' + _數 + ')\\b')

def _二(身):
    用 = False
    新 = []
    for s in 身:
        s2 = _全.sub(lambda m: f"each {_單(m.group('y'))}{m.group('loc') or ''} {_三單(m.group('v'))} {m.group('n')}", s)
        if s2 != s:
            s2 = s2[:1].upper() + s2[1:]
            用 = True
        新.append(s2)
    return (新, 用)

def _三(身):
    用 = False
    新 = []
    for s in 身:
        s2 = re.sub('\\b(give|gives|gave|giving) birth to\\b', lambda m: {'give': 'have', 'gives': 'has', 'gave': 'had', 'giving': 'having'}[m.group(1)], s)
        用 |= s2 != s
        新.append(s2)
    return (新, 用)
_如問 = re.compile('^If (?P<c>[^?]+?),\\s*(?:then )?(?P<q>(?:how|what)\\b[^?]*\\?)$', re.I)

def _四(問):
    m = _如問.match(問)
    if not m or re.search('\\b(?:would|could|should|might|were to)\\b', m.group('c'), re.I) or re.search('\\bif\\b', m.group('q'), re.I):
        return None
    c = m.group('c').strip()
    return [c[:1].upper() + c[1:] + '.', m.group('q')[:1].upper() + m.group('q')[1:]]
_倍詞 = {'twice': Fraction(2), 'double': Fraction(2), 'thrice': Fraction(3), 'triple': Fraction(3), 'half': Fraction(1, 2), 'a third': Fraction(1, 3), 'one third': Fraction(1, 3), 'a quarter': Fraction(1, 4), 'one quarter': Fraction(1, 4), 'a fourth': Fraction(1, 4)}
_倍數詞 = {w: i + 2 for i, w in enumerate(_數詞)}
_名 = '(?:[a-z][a-z\\-]* ){0,2}[a-z][a-z\\-]*?(?:s|es)?'
_值 = '(?P<v>\\d[\\d,]*(?:\\.\\d+)?)'

def _數(s):
    s = s.lower().replace(',', '')
    if s in _倍數詞:
        return Fraction(_倍數詞[s])
    try:
        return Fraction(s)
    except ValueError:
        return None

def _寫數(v):
    if v.denominator == 1:
        return str(v.numerator)
    d = v.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    if d != 1:
        return None
    return format(float(v), 'f').rstrip('0').rstrip('.')

def _鍵(np):
    np = re.sub('^(?:the|his|her|their|its|my|our) ', '', np.strip().lower())
    np = re.sub('\\s+(?:in|on|at|for|from|to|each|every|per)$', '', np)
    return ' '.join((_單(w) if i == len(np.split()) - 1 else w for i, w in enumerate(np.split())))
_給 = re.compile('(?<![\\w$.])' + _值 + ' (?!(?:more|fewer|less|times|percent|of)\\b)(?P<np>(?:(?!and\\b|or\\b)[a-z][a-z\\-]* ){0,2}(?!and\\b|or\\b)[a-z][a-z\\-]*)\\b(?! (?:and|or) [a-z]+(?:s|es)\\b(?! as\\b| more\\b| than\\b))')
_比1 = re.compile('\\b(?P<k>twice|double|thrice|triple|half|a third|one third|a quarter|one quarter|a fourth|(?P<kn>\\d+(?:\\.\\d+)?|' + '|'.join(_數詞) + ') times) (?:as (?:many|much)|(?<=times )more) (?P<a>' + _名 + ') (?:as|than) (?:the |his |her |their )?(?P<b>' + _名 + ')(?=[ ,.;?]|$)', re.I)
_比2 = re.compile('(?<![\\w$.])(?P<n>\\d[\\d,]*(?:\\.\\d+)?)(?P<pct>%| percent)? (?P<d>more|fewer|less) (?P<a>' + _名 + ') than (?:the |his |her |their )?(?P<b>' + _名 + ')(?=[ ,.;?]|$)', re.I)
_隱1 = re.compile('\\b(?P<k>twice|double|thrice|triple|half|(?P<kn>\\d+(?:\\.\\d+)?|' + '|'.join(_數詞) + ') times) as (?:many|much) (?P<a>' + _名 + ')(?=\\s*(?:,|\\.|;|\\band\\b|$))(?! as\\b)(?! than\\b)', re.I)
_隱2 = re.compile('(?<![\\w$.])(?P<n>\\d[\\d,]*(?:\\.\\d+)?)(?P<pct>%| percent) (?P<d>more|fewer|less) (?P<a>' + _名 + ')(?=\\s*(?:,|\\.|;|\\band\\b|$))', re.I)

def _開47比單():
    try:
        return __import__('引擎請求開關').取('讀英文四七比單') not in (False, 0, '0', 'false')
    except Exception:
        return True

def _六(身):
    表, 重 = ({}, set())
    單位 = {}
    末給 = [None]

    def 記(np, v):
        k = _鍵(np)
        if not k or k in ('dollar', 'cent', 'minute', 'hour', 'day', 'week', 'month', 'year', 'time', 'percent'):
            return
        if k in 表 and 表[k] != v:
            重.add(k)
        表[k] = v
        末 = k.split()[-1]
        if 末 != k:
            if 末 in 表 and 表[末] != v and (末 not in 重):
                重.add(末)
            表.setdefault(末, v)
        m = re.match('(?:[a-z]+ )?(?P<u>(?:pounds?|ounces?|gallons?|liters?|cups?|kilograms?|grams?|feet|inch(?:es)?|miles?|meters?) of) (?P<x>[a-z]+)$', k)
        if m:
            表.setdefault(_單(m.group('x')), v)
            單位[_單(m.group('x'))] = re.sub('^pound of$', 'pounds of', m.group('u'))
        末給[0] = (np, v)

    def 查(np):
        k = _鍵(np)
        for c in (k, k.split()[-1] if k else ''):
            if c and c in 表 and (c not in 重):
                return 表[c]
        return None
    用 = False
    新 = []
    for s in 身:
        已 = 0
        末給[0] = None
        for _ in range(4):
            候 = [(x, k) for x, k in ((_比1.search(s), 1), (_比2.search(s), 2), (_隱1.search(s), 3), (_隱2.search(s), 4)) if x]
            if not 候:
                break
            m, kind = min(候, key=lambda t: (t[0].start(), t[1]))
            for g in _給.finditer(s[已:m.start()]):
                v0 = _數(g.group('v'))
                if v0 is not None:
                    記(g.group('np'), v0)
            已 = m.start()
            if kind in (3, 4):
                前 = s[:m.start()]
                if not 末給[0] or not re.search('(?:,|\\band)\\s*$', 前):
                    break
                bnp, b = 末給[0]
            else:
                bnp = m.group('b')
                b = 查(bnp)
                單比 = re.match('(?i)(?:a|an|one|each|every|a single) (?P<x>.+)$', bnp.strip())
                if 單比 and _開47比單():
                    xk = _鍵(單比.group('x'))
                    ak = _鍵(m.group('a'))
                    候b = set()
                    for s0 in 新 + [s[:m.start()]]:
                        for g0 in re.finditer('(?i)\\b(?:each|every|a|an|one|per) (?P<x>[a-z][a-z\\- ]*?) (?:has|have|had|weighs?|weighed|costs?|cost|holds?|held|contains?|contained|needs?|needed|gets?|got|eats?|ate|lays?|laid|carries|carry|carried) ' + _值 + ' (?P<np>(?:[a-z][a-z\\-]* ){0,2}[a-z][a-z\\-]*)', s0):
                            if _鍵(g0.group('x')) == xk and _鍵(g0.group('np')).split()[-1] == ak.split()[-1]:
                                候b.add(_數(g0.group('v')))
                    b = next(iter(候b)) if len(候b) == 1 else None
            if b is None or _鍵(m.group('a')) == _鍵(bnp):
                break
            if re.match('(?i)(?:on|in|at|for|to|by|than|as|from|with|during|each|every|per|the|this|that|those|these)\\b', m.group('a')) or re.match('\\s*(?:and|or|plus|combined|together|put together|altogether)\\b', s[m.end():], re.I):
                break
            if kind in (1, 3):
                k = _倍詞.get(m.group('k').lower()) if not m.group('kn') else _數(m.group('kn'))
                if k is None:
                    break
                v = k * b
            else:
                n = _數(m.group('n'))
                if n is None:
                    break
                if m.group('pct'):
                    n = b * n / 100
                v = b + n if m.group('d') == 'more' else b - n
            w = _寫數(v) if v is not None and v >= 0 else None
            if w is None:
                break
            a = m.group('a').lower()
            if ' of ' not in a:
                bk = _鍵(bnp)
                u = 單位.get(bk) or 單位.get(bk.split()[-1] if bk else '')
                if u is None:
                    mu = re.match('(?P<u>(?:pounds?|ounces?|gallons?|liters?|cups?|kilograms?|grams?|feet|inch(?:es)?|miles?|meters?) of) ', bnp.strip().lower())
                    u = mu.group('u') if mu else None
                if u:
                    a = f'{u} {a}'
            s = s[:m.start()] + f'{w} {a}' + s[m.end():]
            記(a, v)
            用 = True
        for g in _給.finditer(s):
            v = _數(g.group('v'))
            if v is not None:
                記(g.group('np'), v)
        新.append(s)
    return (新, 用)
_一個 = re.compile('(?:(?<=^)|(?<=\\. ))One (?P<y>[a-z]+) (?P<v>needs|takes|uses|requires|has|contains|holds|costs|weighs|makes)\\b')

def _八(身):
    用 = False
    新 = []
    全 = ' '.join(身)
    for s in 身:
        s2 = _一個.sub(lambda m: m.group(0) if re.search(f"(?i)\\b(?:the other|another|the second|the rest of the|the remaining|other) (?:{m.group('y')}|one)\\b", 全) else f"Each {m.group('y')} {m.group('v')}", s)
        用 |= s2 != s
        新.append(s2)
    return (新, 用)
_單率列 = re.compile('^(?P<h>Each (?P<y>[a-z]+) (?:takes|needs|uses|requires|contains|has|holds) )(?P<L>(?:\\d+ (?:[a-z]+ ){1,2}[a-z]+s?, )+(?:and )?\\d+ (?:[a-z]+ ){1,2}[a-z]+s?)\\.?$')

def _九(身, 問):
    用 = False
    新 = []
    for s in 身:
        m = _單率列.match(s.strip())
        if m:
            項 = [re.match('(?P<n>\\d+) (?P<np>(?:[a-z]+ )*[a-z]+)$', x.strip()) for x in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+', m.group('L'))]
            if all(項) and len(項) >= 2:
                頭們 = {_單(x.group('np').split()[-1]) for x in 項}
                修們 = [' '.join(x.group('np').split()[:-1]) for x in 項]
                if len(頭們) == 1 and all(修們) and (len(set(修們)) == len(修們)):
                    X = 項[0].group('np').split()[-1]
                    問l = 問.lower()
                    if re.search('\\bhow many ' + re.escape(X.lower()) + '\\b', 問l) and (not any((re.search('\\b' + re.escape(c) + '\\b', 問l) for c in 修們))):
                        s = m.group('h') + f"{sum((int(x.group('n')) for x in 項))} {X}."
                        用 = True
        新.append(s)
    return (新, 用)
_做N = re.compile('^How many (?P<x>[a-z ]+?) (?:does|do|will|would) (?P<s>[A-Za-z]+(?: [a-z]+)?) need(?: to (?:make|build|bake|cook|knit|sew|weave|prepare|feed|serve|fill))? (?:for )?(?P<n>\\d+) (?P<y>[a-z]+)\\?$')

def _七(問):
    m = _做N.match(問.strip())
    if not m:
        return None
    return f"How many {m.group('x')} are needed for {m.group('n')} {m.group('y')}?"

def 改寫(q):
    s = _句們(re.sub('[ \\t]+', ' ', q))
    if len(s) < 2 or not s[-1].rstrip().endswith('?'):
        return (q, [])
    身, 問 = (s[:-1], s[-1])
    用們 = []
    if _子('一'):
        身, u = _一(身)
        if u:
            用們.append('一 they each')
    if _子('二'):
        身, u = _二(身)
        if u:
            用們.append('二 all Xs')
    if _子('三'):
        身, u = _三(身)
        if u:
            用們.append('三 give birth')
    if _子('六'):
        身2, u = _六(身)
        if u and re.search('(?i)\\bas (?:many|much)\\b|\\btimes (?:as|more)\\b|\\b(?:more|fewer|less) than\\b|\\btwice\\b|\\bhalf as\\b|\\bthrice\\b|\\bdouble\\b|%\\s*(?:more|less|fewer)|\\b\\d+ (?:more|fewer|less)\\b', ' '.join(身2)):
            u = False
        if u:
            身名 = set(re.findall('\\b[A-Z][a-z]+\\b', ' '.join(身)))
            問名 = set(re.findall('(?<!^)\\b[A-Z][a-z]+\\b', 問.strip())) - {'How', 'What', 'I'}
            if 問名 - 身名:
                u = False
            elif re.search('(?i)^how (?:many|much) (?:[a-z]+ ){1,2}(?:does|do|did|is|are|was|were|will|would|can)\\b', 問.strip()) and (not re.search('(?i)^how (?:many|much) (?:pounds of |cups of |gallons of )?[a-z]+ (?:does|do|did|is|are|was|were|will|would|can)\\b', 問.strip())):
                u = False
        if u:
            身 = 身2
            用們.append('六 比較代入')
    if _子('八'):
        身, u = _八(身)
        if u:
            用們.append('八 One Y')
    if _子('九'):
        身, u = _九(身, 問)
        if u:
            用們.append('九 先合再乘')
    if _子('七'):
        t7 = _七(問)
        if t7:
            問 = t7
            用們.append('七 問句件數')
    問們 = [問]
    if _子('五'):
        問2 = re.sub('\\s*\\((combined|in total|altogether|total)\\)', ' \\1', 問)
        if 問2 != 問:
            問們 = [問2]
            用們.append('五 括號')
    if _子('四'):
        t = _四(問們[-1])
        if t:
            問們 = t
            用們.append('四 If 外提')
    if not 用們:
        return (q, [])
    if all((u.startswith(('四', '五')) for u in 用們)) and os.environ.get('英文讀解_六二群_單外提', '0') != '1':
        return (q, [])
    return (' '.join(身 + 問們), 用們)
from 英文讀解_六三 import _乾淨

def 解(q, 讀):
    q2, 用 = 改寫(q)
    if not 用 or q2 == q:
        return None
    r = 讀(q2)
    if _乾淨(r):
        return dict(r, 過程=list(r['過程']) + [f"（讀英文六二 零件正規化：{'、'.join(用)}｜{q2[-200:]}）"])
    return None
if __name__ == '__main__':
    for q in sys.argv[1:]:
        print(改寫(q))
