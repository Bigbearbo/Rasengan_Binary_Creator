# -*- coding: utf-8 -*-
import os
import re
from 分層.詞形 import 詞組單數 as _單
import 題文正規

def _開(名, 預設):
    v = __import__('引擎請求開關').取(f'句面正規_{名}')
    return 預設 if v is None else str(v) not in ('0', 'false', 'False')
_NUM = '(?:\\$?\\d[\\d,]*(?:\\.\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|several|many|some)'
_複 = re.compile('\\b' + _NUM + ' (?:[a-z\\-]+ )?([a-z][a-z\\-]*s)\\b', re.I)
_非物 = {'hours', 'minutes', 'days', 'weeks', 'years', 'months', 'dollars', 'cents', 'times', 'miles', 'pounds'}

def 回指(句們):
    新, 報, 末物 = ([], [], None)
    for t in 句們:
        m = re.match('^(Each|Every)(?: one| of these| of those)?(?= (?:[a-z]+s|has|had|is|was|can|will|[a-z]+ed) )(?! of\\b)', t)
        m1 = re.match('^(Each|Every) one\\b', t)
        if (m1 or (m and m.group(0) in ('Each', 'Every') and re.match('^(?:Each|Every) (?:has|had|holds|contains|can|will|is|was|costs|weighs|[a-z]+s) ' + _NUM + '\\b', t))) and 末物:
            t = f'Each {末物}' + t[len((m1 or m).group(0)):]
            報.append('回指')
        物 = [x for x in _複.findall(t) if x.lower() not in _非物]
        if 物 and (not t.endswith('?')):
            末物 = _單(物[-1].lower())
        新.append(t)
    return (新, 報)
_付 = '(?:buys?|bought|pays?|paid|spends?|spent|orders?|ordered|purchases?|purchased)'

def 問句(句們):
    if not 句們 or not 句們[-1].endswith('?'):
        return (句們, [])
    前, 問 = (' '.join(句們[:-1]), 句們[-1])
    m = re.match('^How much ([a-z]+) (?:is|are|was|will be)(?: there)? (in|inside|left in) (the [a-z ]+?)(?: now| in total| altogether)?\\?$', 問)
    if m:
        u = re.findall('\\b\\d[\\d,.]* ([a-z]+) of ' + re.escape(m.group(1)) + '\\b', 前)
        if u and len(set(u)) == 1:
            return (句們[:-1] + [f"How many {u[0]} are {('left in' if m.group(2) == 'left in' else 'in')} {m.group(3)}?"], ['問量'])
    if re.match('^(?:What (?:is|was|will be) the (?:total |final |overall )?(?:cost|price|bill|amount(?: of money)?)(?: (?:paid|spent|due|owed))?(?: (?:that )?(?:[A-Z][a-z]+|he|she|they) (?:pays?|paid|spends?|spent|has to pay|must pay))?|How much (?:does|did|will) (?:it|everything|the (?:order|purchase|total)) (?:all )?cost(?: altogether| in total| in all)?)\\?$', 問):
        主們 = set(re.findall('\\b([A-Z][a-z]+) ' + _付 + '\\b', 前))
        if len(主們) == 1:
            return (句們[:-1] + [f'How much does {主們.pop()} pay in total?'], ['問錢'])
    return (句們, [])
_主 = "(?P<S>(?:[A-Z][a-z]+(?:'s [a-z]+)?|An? [a-z]+(?: [a-z]+)?|The [a-z]+(?: [a-z]+)?|He|She|They|It))"
_不規 = 'bought|sold|made|ate|gave|took|found|lost|won|paid|spent|got|ran|drove|rode|put|set'
_頭 = re.compile('^' + _主 + ' (?P<V>[a-z]+(?:s|ed)|' + _不規 + '|had|has|have)\\b')
_非動 = {'is', 'has', 'was', 'as', 'plus', 'less', 'minus', 'times', 'this', 'his', 'its', 'hours', 'miles', 'dollars', 'cents', 'pounds', 'minutes', 'days', 'weeks'}
_數頭 = '(?:\\$?\\d[\\d,.]*|a|an|the|all|half|some|each|every|his|her|their|\\d+%)'
_接 = re.compile('(?:,| and|, and)(?: then)? (?=(?!then\\b)(?P<w>[a-z]+)\\b (?:(?:aside|away|up|out|off|back) )?' + _數頭 + '\\b)|, then (?=[a-z]+ )| and then (?=\\S)| and (?=\\$?\\d)| and (?=[A-Z][a-z]+ [a-z]+(?:s|ed)\\b)|,? and (?=(?:he|she|they|it) [a-z]+\\b)')

def 切一句(t):
    c = t.rstrip('.!')
    m0 = _頭.match(c)
    if not m0:
        return [t]
    S, V = (m0.group('S'), m0.group('V'))
    out, a = ([], 0)
    for m in _接.finditer(c):
        右 = c[m.end():]
        w = 右.split(' ')[0]
        if re.match('(he|she|they|it) [a-z]+', 右):
            out += [c[a:m.start()], '原']
            a = m.end()
        elif re.match('[A-Z]', 右):
            if (m1 := _頭.match(右)):
                out.append(c[a:m.start()])
                a, S, V = (m.end(), m1.group('S'), m1.group('V'))
        elif re.match('\\$?\\d', 右):
            mu = re.match('\\$?\\d[\\d,.]* ([a-z]+)', 右)
            if mu and re.search('\\b' + re.escape(mu.group(1)) + '\\b', c[a:m.start()]):
                out += [c[a:m.start()], None]
                a = m.end()
        elif (re.fullmatch('[a-z]+(?:s|ed)', w) or re.fullmatch(_不規, w)) and w not in _非動:
            out += [c[a:m.start()], '主']
            a = m.end()
    if not out:
        return [t]
    out.append(c[a:])
    句, 補, V0 = ([], None, V)
    for x in out:
        if x is None or x in ('主', '原'):
            補 = x or '主動'
            continue
        x = x.strip().rstrip(',')
        if 補 == '原':
            句.append(x[0].upper() + x[1:] + '.')
            補 = None
            continue
        if 補 == '主':
            x = f'{S} {x}'
        elif 補 == '主動':
            x = f'{S} {V0} {x}'
        mm = _頭.match(x)
        V0 = mm.group('V') if mm else V0
        補 = None
        句.append(x + '.')
    return 句
_字數 = '(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|a dozen|a hundred)'
_N = '(?:\\d[\\d,]*(?:\\.\\d+)?|' + _字數 + '(?:[- ]' + _字數 + ')?)'
_X = '(?P<X>(?:[a-z][a-z\\-]* )?[a-z][a-z\\-]*)'
_Y = '(?P<Y>(?:[a-z][a-z\\-]* ){0,2}[a-z][a-z\\-]*?)'
_非名 = {'of', 'with', 'each', 'every', 'more', 'than', 'times', 'and', 'or', 'for', 'per', 'in', 'on', 'to', 'at', 'as', 'many', 'much', 'from', 'by', 'about', 'over', 'under', 'into', 'percent', 'dollars', 'cents', 'hours', 'minutes', 'days', 'weeks', 'years', 'miles', 'pounds', 'feet', 'inches'}
_前 = '(?<![$\\d.,])\\b(?P<N>' + _N + ') ' + _X
_型 = (('甲', re.compile(_前 + '(?P<of> of [a-z][a-z\\- ]*?)? (?:with|containing|holding|and|of) (?P<M>' + _N + ') ' + _Y + ' (?:in|on|per|inside|to|for|at) (?:each|every|one|a|an) (?P<X2>[a-z][a-z\\-]*)\\b', re.I)), ('乙', re.compile(_前 + ' (?:with|of|containing|holding) (?P<M>' + _N + ') ' + _Y + ' (?:each|apiece)\\b(?! (?:other|[a-z]+ (?:in|on) ))', re.I)), ('丙', re.compile(_前 + ',? each (?:one )?(?:holding|containing|with|having|carrying|of|has|have|holds|contains) (?P<M>' + _N + ') ' + _Y + '(?=[.,;?!]| and | that | which |$)', re.I)), ('丁', re.compile(_前 + ' (?:that|which) (?:each )?(?:hold|contain|carry|ha(?:ve|s))s? (?P<M>' + _N + ') ' + _Y + '(?: each)?(?=[.,;?!]| and |$)', re.I)), ('戊', re.compile(_前 + ' of (?P<M>' + _N + ') ' + _Y + '(?=[.!]?$)', re.I)))
_量詞 = {'cups', 'liters', 'litres', 'gallons', 'grams', 'kilograms', 'ounces', 'quarts', 'pints', 'dozen', 'dozens', 'pieces', 'kinds', 'types', 'sets', 'pairs', 'groups', 'teams', 'packets', 'percent'}
_全稱 = re.compile('^(?:All|all) (?:of )?(?:the )?(?P<x>[a-z]+s) (?:also )?(?P<v>have|contain|hold) (?P<n>' + _N + ') (?P<y>[a-z]+(?: [a-z]+)?)(?P<尾>[.!]?)$')

def 全稱(句們):
    新, 報 = ([], [])
    for k, t in enumerate(句們):
        m = _全稱.match(t)
        別 = ' '.join(句們[:k] + 句們[k + 1:])
        if m and re.search('\\b' + _N + ' (?:[a-z]+ )?' + re.escape(m['x']) + '\\b', 別):
            t = f"Each {_單(m['x'])} { {'have': 'has'}.get(m['v'], m['v'] + 's')} {m['n']} {m['y']}{m['尾'] or '.'}"
            報.append('全稱')
        新.append(t)
    return (新, 報)
_給 = '(?:gives|gave|hands|handed|passes|passed|sends|sent)'
_收 = '(?:receives|received|gets|got|accepts|accepted|takes|took)'
_人 = '[A-Z][a-z]+'

def 對向(句們):
    新, 報 = ([], [])
    for t in 句們:
        m = re.match(f'^(?P<B>{_人}) {_收} (?:the |those |these |all )?(?P<n>\\d[\\d,]*) (?P<x>[a-z]+(?: [a-z]+)?) from (?P<A>{_人})\\.$', t)
        if m and 新:
            n, x, A, B = (re.escape(m[k]) for k in ('n', 'x', 'A', 'B'))
            if re.search(f'\\b{A} {_給} (?:{n} {x} to {B}|{B} {n} {x})\\b', 新[-1]):
                報.append('對向重述')
                continue
        新.append(t)
    return (新, 報)
_問句重述問 = re.compile('^After (?P<v>[a-z]+ing) (?P<n>\\$?\\d[\\d,]*(?:\\.\\d+)?) (?P<x>[a-z]+(?: [a-z]+)?), (?P<q>(?:how|what)\\b.*\\?)$', re.I)

def 問句重述(句們):
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return (句們, [])
    m = _問句重述問.fullmatch(句們[-1])
    if not m:
        return (句們, [])
    lem = __import__('英文讀解')._lem
    相合 = _問句重述事件(句們[:-1], m, lem)
    if len(相合) != 1:
        return (句們, [])
    return (句們[:相合[0] + 1] + [m['q'][0].upper() + m['q'][1:]], ['問句重述'])

def 問句重述歧義(q):
    if not isinstance(q, str) or not _開('問句重述', True) or (not re.search('(?i)\\bafter [a-z]+ing\\b', q)):
        return None
    句們 = 題文正規.切句(re.sub('\\s+', ' ', q).strip(), '舊')
    m = _問句重述問.fullmatch(句們[-1])
    if m:
        相合 = _問句重述事件(句們[:-1], m, __import__('英文讀解')._lem)
        if len(相合) > 1:
            return f'所求時點有 {len(相合)} 個相符的完成事件，需要指定哪一次。'
    return None

def _問句重述事件(句們, m, lem):
    主 = re.fullmatch(f'(?i:how many|how much|what) .+? (?:does|do|did) (?P<s>{_人}|he|she|they) [a-z]+(?: [a-z]+)*\\?', m['q'])
    if not 主:
        return []
    v = lem(m['v'])
    物量 = re.escape(m['n'] + ' ' + m['x'])
    事 = re.compile('(?:(?:Later|Then),? )?(' + _人 + '|he|she|they) ([a-z]+) ' + 物量 + '\\.?')
    相合 = []
    代 = {'he', 'she', 'they'}
    人們 = {x for t in 句們 for x in re.findall('\\b[A-Z][a-z]+\\b', t) if x.lower() not in 代 | {'later', 'then', 'after', 'the', 'a', 'an'}}
    for i, t in enumerate(句們):
        w = 事.fullmatch(t)
        if w and lem(w[2]) == v:
            if w[1].lower() == 主['s'].lower() or (w[1].lower() in 代 and 人們 == {主['s']}):
                相合.append(i)
            elif w[1].lower() in {'he', 'she', 'they'} or 主['s'].lower() in {'he', 'she', 'they'}:
                return []
        elif re.search('\\b' + 物量 + '\\b', t) and any((lem(word) == v for word in re.findall('[a-z]+', t.lower()))):
            return []
    return 相合
_反倍 = re.compile('^(?P<S>' + _人 + ') (?P<h>has|had) (?P<k>\\d+|two|three|four|five|six|seven|eight|nine|ten) times (?:as (?:few|little) (?P<x>[a-z]+(?: [a-z]+)?) as|(?:fewer|less) (?P<x2>[a-z]+(?: [a-z]+)?) than) (?P<T>' + _人 + ')\\.$')

def 反倍(句們):
    新, 報 = ([], [])
    for t in 句們:
        m = _反倍.match(t)
        if m:
            t = f"{m['T']} {m['h']} {m['k']} times as many {m['x'] or m['x2']} as {m['S']}."
            報.append('反向倍數')
        新.append(t)
    return (新, 報)
_數詞 = {'two': 2, 'three': 3, 'four': 4, 'five': 5}
_分列 = re.compile('^(?P<pre>.*?\\b(?:has|have|had|owns|own|owned|carries|carried|keeps|kept)) (?P<N>two|three|four|five|\\d) (?P<C>[a-z]+s) (?:containing|holding|with|that (?:contain|hold|have)|which (?:contain|hold|have)) (?P<L>\\d+(?:, \\d+)*,? and \\d+) (?P<Y>[a-z][a-z\\- ]*?)\\.$')

def 分列(句們):
    新, 報 = ([], [])
    for t in 句們:
        m = _分列.match(t)
        if m:
            數 = re.findall('\\d+', m['L'])
            n = _數詞.get(m['N'].lower()) or int(m['N'])
            if len(數) == n and (not re.search('\\b(?:each|every|of)\\b', m['Y'])):
                c = _單(m['C'])
                片 = [f"{數[0]} {m['Y']} in one {c}"] + [f"{x} {m['Y']} in another {c}" for x in 數[1:]]
                t = f"{m['pre']} " + (' and '.join(片) if n == 2 else ', '.join(片[:-1]) + ', and ' + 片[-1]) + '.'
                報.append('分列')
        新.append(t)
    return (新, 報)

def 組量(t, 全):
    for 名, R in _型:
        m = R.search(t)
        if not m:
            continue
        if os.environ.get('事件框架_句內分組受領', '1') != '0':
            from 規則語言 import 編譯
            每 = 編譯('運算·每')
            if 每 and re.search('(?i)\\bto\\s+(?:' + 每 + ')\\s+[a-z-]+\\s+in\\s+$', t[:m.start()]):
                continue
        X, Y = (m.group('X'), m.group('Y'))
        if X.split(' ')[-1].lower() in _非名 or Y.split(' ')[-1].lower() in _非名 or X.split(' ')[0].lower() in _非名:
            continue
        x1 = _單(X).split(' ')[-1]
        if t[m.end():].strip(' .!'):
            continue
        if len(re.findall('\\b' + re.escape(X.split(' ')[-1]) + '\\b', 全, re.I)) >= 2:
            continue
        if 名 == '甲' and _單(m.group('X2')) != x1:
            continue
        if 名 == '戊' and (X.split(' ')[-1].lower() in _量詞 or Y.split(' ')[0].lower() in _量詞 | _非名):
            continue
        主 = (t[:m.start()] + m.group('N') + ' ' + X + (m.groupdict().get('of') or '') + t[m.end():]).rstrip()
        尾 = 主[-1] if 主[-1] in '.!' else '.'
        Y = re.sub(' (?:left|remaining|leftover)$', '', Y)
        return (主.rstrip('.!').rstrip(',') + 尾 + f" Each {x1} has {m.group('M')} {Y}.", 名)
    return (t, None)

def 正規(q):
    if not isinstance(q, str) or not q.strip():
        return (q, [])
    句們 = 題文正規.切句(re.sub('\\s+', ' ', q).strip(), '舊')
    報 = []
    if _開('回指', True):
        句們, r = 回指(句們)
        報 += r
    if _開('問句', False):
        句們, r = 問句(句們)
        報 += r
    for 名, f in (('全稱', 全稱), ('對向', 對向), ('問句重述', 問句重述), ('反倍', 反倍), ('分列', 分列)):
        if _開(名, True):
            句們, r = f(句們)
            報 += r
    if _開('切', False):
        新 = [y for t in 句們 for y in ([t] if t.endswith('?') else 切一句(t))]
        if 新 != 句們:
            句們, 報 = (新, 報 + ['切'])
    if _開('組量', True):
        全 = ' '.join(句們)
        新 = []
        for t in 句們:
            t2, 名 = (t, None) if t.endswith('?') else 組量(t, 全)
            新.append(t2)
            報 += [名] if 名 else []
        句們 = 新
    return (' '.join(句們), 報) if 報 else (q, [])
