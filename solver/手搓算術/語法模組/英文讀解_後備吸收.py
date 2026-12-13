# -*- coding: utf-8 -*-
import math
import os
import re
import 句子成分 as _句成
import 單位換算
import sys
from fractions import Fraction
_HERE = os.path.dirname(os.path.abspath(__file__))

def 開():
    return os.environ.get('英文讀解_五七後備', '1') != '0' and '--不要讀解_五七後備' not in sys.argv

def _子(名):
    return f'--不要讀解_五七{名}' not in sys.argv
_數詞 = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
import 規則語言 as _R
_次 = _R.值('週期·次數·字', '次')
_數詞.update({'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, **_次})
_數 = '\\d[\\d,]*(?:\\.\\d+)?'
_找數 = re.compile('(?<![\\w.])\\$?(' + _數 + ')(?![\\d.]*\\w)')

def _值(s):
    s = str(s).replace(',', '').replace('$', '').strip().lower()
    if s in _數詞:
        return Fraction(_數詞[s])
    try:
        return Fraction(s)
    except (ValueError, ZeroDivisionError):
        return None

def _句(q):
    return [s for s in _句成.切句(q.strip(), '舊前瞻錢數引號') if s]

def _數們(s):
    return [_值(m.group(1)) for m in re.finditer('(?<![\\w.])\\$?(' + _數 + ')(?=\\b|-)', s)]

def _數字詞(s):
    return [_數詞[w.lower()] for w in re.findall('\\b(' + '|'.join((k for k in _數詞 if k not in _次)) + ')\\b', s, re.I)]
_WN動 = [None]

def _動詞原形集():
    if _WN動[0] is None:
        try:
            from nltk.corpus import wordnet as wn
            _WN動[0] = set(wn.all_lemma_names('v'))
        except Exception:
            _WN動[0] = set()
    return _WN動[0]

def _修eed(q):
    用 = []

    def 換(m):
        w = m.group(0)
        幹 = w[:-2]
        if len(幹) >= 5 and 幹.lower() in _動詞原形集() and (w.lower() not in _動詞原形集()):
            用.append(f'{w}→{幹}d')
            return 幹 + 'd'
        return w
    return (re.sub('\\b[A-Za-z]{4,}eed\\b', 換, q), 用)

def _provide(q):
    用 = []
    if re.search('\\bprovid\\w*\\b[^.?!]*\\bwith\\b|\\bprovided (?:that|for)\\b|\\bprovid\\w* for\\b', q, re.I):
        return (q, 用)
    q2 = re.sub('\\bprovided\\b(?= (?:him|her|them|me|us|[A-Z][a-z]+) )', 'gave', q)
    q2 = re.sub('\\bprovides\\b(?= (?:him|her|them|me|us|[A-Z][a-z]+) )', 'gives', q2)
    q2 = re.sub('\\b(did|does|do|will) ([A-Z][a-z]+|he|she|they) provide\\b', '\\1 \\2 give', q2)
    if q2 != q:
        用.append('provide→give')
    return (q2, 用)
_持 = '(?:had|has|have|owned|owns|collected|kept)'

def _while拆(q):
    用 = []
    pat = re.compile('(\\b(?:[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|I|We) ' + _持 + ' \\$?' + _數 + ' [a-z]+)\\s*,?\\s+while\\s+((?:[A-Z][a-z]+|he|she|they|his \\w+|her \\w+) ' + _持 + ' \\$?' + _數 + ' [a-z]+)')

    def 換(m):
        b = m.group(2)
        用.append('while 拆句')
        return m.group(1) + '. ' + b[0].upper() + b[1:]
    return (pat.sub(換, q), 用)

def _收方起點(q):
    s = _句(q)
    if len(s) < 3:
        return (q, [])
    問 = s[-1]
    m = re.match('How many (?:(\\w+) )?(?:of (?:his|her|their) \\w+ )?did ([A-Z][a-z]+) (?:give|hand|pass|send|lend) (?:to )?([A-Za-z]+)\\?', 問)
    if not m:
        return (q, [])
    物, 給, 收 = (m.group(1), m.group(2), m.group(3))
    收l = 收.lower()
    收句 = [i for i, t in enumerate(s[:-1]) if re.match(f'{收} (?:had|has|owned) \\$?{_數} \\w+\\.?$', t, re.I)]
    if len(收句) != 1:
        return (q, [])
    i = 收句[0]
    for j, t in enumerate(s[:-1]):
        if j == i:
            continue
        for mm in re.finditer(f'\\b{re.escape(收)}\\b', t, re.I):
            前 = t[:mm.start()].rstrip().lower()
            if not re.search('\\b(?:to|gave|give|gives|handed|sent)$', 前):
                return (q, [])
    其餘 = ' '.join((t for j, t in enumerate(s[:-1]) if j != i))
    if not re.search('\\b(?:had|has|owned)\\s+\\$?' + _數, 其餘) or not re.search('\\bnow (?:has|have)\\s+\\$?' + _數 + '[^.]*?(?:\\bleft\\b|\\.)', 其餘):
        return (q, [])
    if len([x for x in _數們(其餘) if x is not None]) != 2:
        return (q, [])
    if 物 and (not re.search(f'\\b{re.escape(物[:4])}', s[i], re.I)):
        return (q, [])
    return (' '.join((t for j, t in enumerate(s) if j != i)), [f'收方 {收} 起點句不相干（問 {給} 給出量）'])

def _分攤(q):
    用 = []
    pat = re.compile('(\\$?' + _數 + ' [a-z]+) (?:a|per|each|every) (?:week|day|month|year),? (?:which (?:are|is) )?(?:spread|divided|split|distributed) (?:equally|evenly) (?:over|across|among|between) (' + _數 + '|\\w+) ([a-z]+)', re.I)

    def 換(m):
        用.append('spread equally over → in')
        return f'{m.group(1)} in {m.group(2)} {m.group(3)}'
    return (pat.sub(換, q), 用)

def _群開(名=''):
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('英文讀解_後備群', '1')
    except Exception:
        v = os.environ.get('英文讀解_後備群', '1')
    if str(v) in ('0', 'False', 'false') or '--不要讀解_後備群' in sys.argv:
        return False
    return not 名 or f'--不要讀解_後備群{名}' not in sys.argv
_給同義 = {'supplied': 'gave', 'supplies': 'gives', 'supply': 'give', 'donated': 'gave', 'donates': 'gives', 'donate': 'give'}

def _群A給(q):
    if re.search('\\b(?:suppl|donat)\\w*\\b[^.?!]*\\bwith\\b|\\b(?:suppl|donat)\\w* (?:to|for)\\b', q, re.I):
        return (q, [])
    q2 = re.sub('\\b(supplied|supplies|donated|donates)\\b(?= (?:him|her|them|me|us|[A-Z][a-z]+) )', lambda m: _給同義[m.group(1)], q)
    q2 = re.sub('\\b(did|does|do|will) ([A-Z][a-z]+|he|she|they) (supply|donate)\\b', lambda m: f'{m.group(1)} {m.group(2)} {_給同義[m.group(3)]}', q2)
    return (q2, ['supply／donate→give']) if q2 != q else (q, [])

def _群A需(q):
    pat = re.compile('\\b((?:[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|I|[Ww]e|(?:[Tt]he|[Hh]is|[Hh]er|[Tt]heir) [a-z]+) (?:needed|wanted|required|need|needs|want|wants) (' + _數 + '|[a-z]+) ([a-z]+))\\s*,\\s*but\\s+([A-Z][a-z]+|he|she|they) (bought|got|made|baked|ordered|brought|picked|buys|gets|makes|bakes|orders|brings|picks) (' + _數 + '|[a-z]+) (?:extra|more)\\s*([.!])')
    用 = []

    def 換(m):
        n1, n2 = (m.group(2), m.group(6))
        if _值(n1) is None or _值(n2) is None:
            return m.group(0)
        用.append('need＋extra→more than that')
        主 = m.group(4)
        主 = 主[0].upper() + 主[1:]
        return f'{m.group(1)}. {主} {m.group(5)} {n2} more {m.group(3)} than that{m.group(7)}'
    return (pat.sub(換, q), 用)
_小數詞 = {'an': 1, 'a': 1, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5}

def _群B時(q):
    ss = _句(q)
    問 = ss[-1] if ss else ''
    用 = []

    def 值(w):
        return Fraction(_小數詞[w.lower()]) if w.lower() in _小數詞 else _值(w)

    def 換成(單):

        def 換(m):
            a, b = (值(m.group(1)), 值(m.group(2)))
            if a is None or b is None:
                return m.group(0)
            用.append(f'{m.group(0)}→{60 * a + b} {單}')
            return f'{60 * a + b} {單}'
        return 換
    if not re.search('\\bhours?\\b', 問, re.I):
        q = re.sub('\\b(' + _數 + '|an|one|two|three|four|five) hours? and (' + _數 + '|[a-z]+) minutes?\\b', 換成('minutes'), q, flags=re.I)
    if not re.search('\\bminutes?\\b', 問, re.I):
        q = re.sub('\\b(' + _數 + '|a|one|two|three) minutes? and (' + _數 + '|[a-z]+) seconds?\\b', 換成('seconds'), q, flags=re.I)
    return (q, 用)

def _群B每(q):
    用 = []

    def 換(m):
        n, x, x2, v, u = (_值(m.group(1)), m.group(2), m.group(3), _值(m.group(4)), m.group(5))
        if n is None or v is None or (not (x.lower().startswith(x2.lower()) or x2.lower().rstrip('y') == x.lower()[:-3])):
            return m.group(0)
        用.append(f'{m.group(0)}→{n * v} {u} of {x}')
        return f'{n * v} {u} of {x}'
    q2 = re.sub('\\b(' + _數 + '|[a-z]+) ([a-z]+s) with each ([a-z]+) (?:lasting|taking|being) (' + _數 + ') (minutes|hours|seconds)(?: long)?\\b', 換, q)
    return (q2, 用)

def _群B總(q):
    q = re.sub('\\b([Hh]ow many (?:minutes|hours|seconds)) total (do|does) (people|they|he|she|[A-Z][a-z]+) (spend[^?]*)\\?', lambda m: f"{m.group(1)} {m.group(2)} {('they' if m.group(3) == 'people' else m.group(3))} {m.group(4)} in total?", q)
    q = re.sub('(^|(?<=[.?!] ))According to (?:the|this) \\w+,\\s*([a-z])', lambda m: m.group(1) + m.group(2).upper(), q)
    q = re.sub('^A report said that (\\w)', lambda m: m.group(1).upper(), q)
    q = re.sub('\\bAdditionally,? they also\\b', 'They also', q)
    ss = _句(q)
    if ss and len(re.findall('\\b(?:each|every|per|a) (?:day|week|month|year)\\b', q, re.I)) == 1 and (not re.search('\\b(?:day|days|week|weeks|month|months|year|years|daily|weekly)\\b', ss[-1], re.I)):
        q = re.sub('\\b(?:[Ee]ach|[Ee]very) (?:day|week|month|year),?\\s+(the|a|an)\\b', lambda m: m.group(1).capitalize() if m.start() == 0 or q[m.start() - 2:m.start()] in ('. ', '? ') else m.group(1), q)
    m主 = re.match('(The(?: [a-zA-Z]+){1,3}?) ([a-z]+s)\\b', q)
    if m主 and (not m主.group(2).endswith('ss')):
        主 = m主.group(1)
        q2 = re.sub('\\bThey also ([a-z]+)\\b', lambda m: f"{主} also {m.group(1)}{('es' if m.group(1).endswith(('ch', 'sh', 'ss', 'x', 'o')) else 's')}", q)
        q2 = re.sub('\\b(How many \\w+) do they (spend|watch|use)\\b', lambda m: f'{m.group(1)} does {主[0].lower() + 主[1:]} {m.group(2)}', q2)
        if q2 != q and (not re.search('\\b(?:they|them|their|people)\\b', q2, re.I)):
            q = q2
    return q
_分動 = {'share': ('shares', 'shared'), 'split': ('splits', 'split'), 'divide': ('divides', 'divided'), 'distribute': ('distributes', 'distributed')}

def _群C分(q):

    def 換(m):
        現, 過 = _分動[m.group(2).lower()]
        return 過 if m.group(1).endswith('ed') or m.group(1) == 'had' else 現
    q2 = re.sub('\\b(needs|wants|has|plans|needed|wanted|had|planned) to (share|split|divide|distribute)\\b(?=(?:[^.?!]|\\.\\d)*\\b(?:equally|evenly)\\b)', 換, q)
    return (q2, ['needs to share→shares']) if q2 != q else (q, [])
_分數詞 = {'half': Fraction(1, 2), 'quarter': Fraction(1, 4), 'third': Fraction(1, 3), 'full': Fraction(1), 'whole': Fraction(1), 'one': Fraction(1)}

def _群D面(q):
    m率 = re.search('\\bper square (inch|foot|meter|centimeter|yard)', q, re.I)
    if not m率:
        return (q, [])
    單 = '(?:inches|inch|feet|foot|meters|meter|centimeters|centimeter|yards|yard)'
    m = re.search('(?:Each|A|One|The) ([a-z]+)(?: of (?:the|a|his|her) [a-z]+)? (?:measures|is|are) (' + _數 + ') ' + 單 + ' by (' + _數 + ') ' + 單 + '\\s*\\.\\s*', q)
    if not m:
        return (q, [])
    物 = m.group(1)
    a, b = (_值(m.group(2)), _值(m.group(3)))
    m件 = re.search('\\b(?:a|an) (half|quarter|third|full|whole|one)[- ]' + 物 + ' ([a-z]+)\\b', q)
    if not m件 or a is None or b is None:
        return (q, [])
    面 = a * b * _分數詞[m件.group(1)]
    if 面.denominator != 1:
        return (q, [])
    單位 = m率.group(1).lower()
    q2 = (q[:m.start()] + q[m.end():]).replace(m件.group(0), f'a {面} square {單位} {m件.group(2)}')
    return (q2.strip(), [f'{m.group(0).strip()}＋{m件.group(0)}→{面} square {單位}'])

def _群E價(q):
    s = _句(q)
    if len(s) < 3:
        return (q, [])
    問 = s[-1]
    mq = re.match('How many ([a-z]+(?: [a-z]+)?) ', 問)
    if not mq or re.search('\\$|dollars?|cents?|cost|price|spend|spent|pay|money', 問, re.I):
        return (q, [])
    物尾 = mq.group(1).split()[-1].rstrip('s')[:5]
    閒 = [i for i, t in enumerate(s[:-1]) if re.match('(?:The|These|Those|All the) (?:[a-z]+ )?' + re.escape(物尾) + '[a-z]* (?:cost|costs|cost a total of) \\$?' + _數 + '(?: dollars?| cents?)?\\s*\\.?$', t.strip(), re.I)]
    if len(閒) != 1:
        return (q, [])
    其餘 = ' '.join((t for j, t in enumerate(s[:-1]) if j != 閒[0]))
    if re.search('\\$|dollars?|cents?|cost|price|spend|spent|pay|paid|sell|sold|bought|buy|money', 其餘, re.I):
        return (q, [])
    return (' '.join((t for j, t in enumerate(s) if j != 閒[0])), [f'閒句：{s[閒[0]].strip()}'])

def 群改寫(q):
    用 = []
    q0 = q
    if not _群開():
        return (q, 用)
    for 名, f in (('A給', _群A給), ('A需', _群A需), ('B時', _群B時), ('B每', _群B每), ('C分', _群C分), ('D面', _群D面), ('E價', _群E價)):
        if _群開(名):
            q, u = f(q)
            用 += u
    if any(('minutes' in u or 'seconds' in u for u in 用)):
        q = _群B總(q)
        ss = _句(q)
        if any((' of ' in u for u in 用)) and ss and (re.search('\\b(?:each|every) (?:day|week|month|year)\\b', q, re.I) and (not re.search('\\b(?:day|days|week|weeks|month|months|year|years)\\b', ss[-1], re.I))):
            return (q0, [])
    return (q, 用)

def 改寫(q):
    用 = []
    if not _子('改寫'):
        return (q, 用)
    q, u = 群改寫(q)
    用 += u
    for f in (_修eed, _provide, _while拆, _分攤):
        q, u = f(q)
        用 += u
    q, u = _收方起點(q)
    用 += u
    if 用:
        import 英文讀解_問句 as _問54
        q2, u2 = _問54.改寫(q, 單外提=True)
        if q2 != q and u2 == ['外提']:
            q = q2
            用.append('If 外提')
    return (q, 用)
_人代 = '(?:[A-Z][a-z]+|he|she|they|He|She|They)'

def _目標錢(q):
    s = _句(q)
    if len(s) < 3:
        return None
    問 = s[-1]
    m問 = re.match('How many ([a-z]+(?: [a-z]+)?) (?:does|do|will|must|should) ' + _人代 + ' (?:need to |have to |still )?(sell|mow|wash|walk|make|bake|deliver|babysit|work)\\b(?: (?:to reach (?:his|her|their) goal|to (?:buy|afford|get|pay for) (?:it|the [a-z ]+|a [a-z ]+)|in order to [a-z ]+))?\\?$', 問)
    if not m問:
        return None
    物, 動 = (m問.group(1), m問.group(2))
    目標 = 價 = None
    收們 = []
    說 = []
    for t in s[:-1]:
        ns = [x for x in _數們(t) if x is not None]
        if _數字詞(t):
            return None
        if not ns:
            continue
        if re.search('\\b(?:wants?|needs?|plans?|hopes?|is saving|saves?) (?:to )?(?:save up for|save for|buy|get|purchase|afford)\\b', t) and re.search('\\b(?:costs?|priced at|for) \\$' + _數, t) and (len(ns) == 1) and (目標 is None):
            目標 = ns[0]
            說.append(f'目標 ${ns[0]}')
            continue
        if re.search('\\b(?:' + 動 + 's?|selling|sold)\\b', t) and re.search('\\bfor \\$' + _數 + ' (?:each|apiece|per \\w+)|\\$' + _數 + ' (?:each|per|for each)\\b', t) and (len(ns) == 1) and (價 is None):
            rest = t
            if 物.split()[-1][:4] not in rest.lower():
                return None
            價 = ns[0]
            說.append(f'每件 ${ns[0]}')
            continue
        if re.match(_人代 + ' (?:gets?|got|received?|receives|has|had|saved|earned|already has|was given)\\b', t) and all((re.search('\\$' + re.escape(str(m.group(1))), t) for m in re.finditer('(?<![\\w.$])(' + _數 + ')', t))) and (not re.search('\\b(?:each|per|every|a week|a day|an hour)\\b', t)):
            收們 += ns
            說.append('已有 ' + '＋'.join((f'${x}' for x in ns)))
            continue
        return None
    if 目標 is None or 價 is None or (not 收們) or (價 <= 0):
        return None
    差 = 目標 - sum(收們)
    if 差 <= 0:
        return None
    件 = math.ceil(差 / 價)
    return (Fraction(件), '；'.join(說) + f'；⌈({目標}−{sum(收們)})÷{價}⌉＝{件}')

def _長(字):
    if not 字:
        return None
    m = re.match('(\\w+)-(hour|minute)(?:-long)?$', 字, re.I)
    if m:
        v = _值(m.group(1))
        return None if v is None else v * 單位換算.倍(m.group(2), 'hour')
    m = re.match('(hour|minute)-long$', 字, re.I)
    if m:
        return 單位換算.倍(m.group(1), 'hour')
    return None

def _目標進度(q):
    s = _句(q)
    問 = s[-1]
    m問 = re.match('(?:After (\\w+) (weeks?|days?|months?), )?how many more (weeks|days|months) (?:will|does|do|would) ' + _人代 + " (?:need|have) to(?: [a-z']+)*\\?$", 問, re.I)
    if not m問:
        return None
    期 = m問.group(3).rstrip('s').lower()
    已期 = _值(m問.group(1)) if m問.group(1) else None
    if m問.group(2) and m問.group(2).rstrip('s').lower() != 期:
        return None
    目標 = 率 = None
    說 = []
    for t in s[:-1]:
        for 子 in re.split(',? and (?=decides|plans|chooses|will)', t):
            mg = re.search('\\bwants? to (?:take|do|complete|attend|have|finish) (\\w+) ((?:\\w+-)?(?:hour|minute)(?:-long)?|(?:\\w+-)?(?:hour|minute)) ([a-z]+s)\\b', 子)
            if mg and 目標 is None:
                n, 長 = (_值(mg.group(1)), _長(mg.group(2)))
                if n is None or 長 is None:
                    return None
                目標 = n * 長
                說.append(f'目標 {mg.group(1)} 個 {mg.group(2)} {mg.group(3)}＝{目標} 小時')
                continue
            mr = re.search('\\b(?:to have|to take|to do|has|takes|have|do) (\\w+-(?:hour|minute)(?:-long)?|(?:hour|minute)-long) ([a-z]+s) (once|twice|thrice|\\w+ times) (?:a|per|each|every) (week|day|month)\\b', 子)
            if mr and 率 is None:
                長 = _長(mr.group(1))
                次 = _值(mr.group(3).split()[0])
                if 長 is None or 次 is None or mr.group(4) != 期:
                    return None
                率 = 長 * 次
                說.append(f'每{期} {mr.group(3)}×{mr.group(1)}＝{率} 小時')
                continue
            if [x for x in _數們(子) if x is not None] or _數字詞(子):
                return None
    if 目標 is None or 率 is None or 率 <= 0:
        return None
    已 = 率 * (已期 or 0)
    剩 = 目標 - 已
    if 剩 <= 0:
        return None
    v = math.ceil(剩 / 率)
    return (Fraction(v), '；'.join(說) + (f'；已 {已期} {期}' if 已期 else '') + f'；⌈({目標}−{已})÷{率}⌉＝{v}')

def _分(u):
    return 單位換算.倍(u, 'minute')

def _休息(q):
    s = _句(q)
    if len(s) < 3:
        return None
    問 = s[-1]
    m問 = re.match('How many ([a-z]+) did ' + _人代 + ' (swim|run|walk|cycle|bike|row|jog|read|type|paddle)\\b[^?]*\\?$', 問)
    if not m問:
        return None
    單 = m問.group(1)
    總 = 率距 = 率時 = 週 = 休 = None
    說 = []
    for t in s[:-1]:
        段們 = re.split(',\\s*(?:but|and)\\s+|\\s+but\\s+', t)
        for 段 in 段們:
            m1 = re.search('\\bevery (' + _數 + ') ' + re.escape(單) + ' took (?:him|her|them) (' + _數 + ') (minutes?|hours?)\\b', 段) or re.search('\\b(?:swims?|runs?|walks?|cycles?|rows?|jogs?|reads?|types?) (' + _數 + ') ' + re.escape(單) + ' (?:every|in) (' + _數 + ') (minutes?|hours?)\\b', 段)
            if m1 and 率距 is None:
                率距, 率時 = (_值(m1.group(1)), _值(m1.group(2)) * _分(m1.group(3)))
                說.append(f'{率距} {單}／{率時} 分')
                continue
            m2 = re.search('\\bevery (' + _數 + ') (minutes?|hours?),? (?:he|she|they) (?:had|has|have|needs?|needed) to (?:take|make) an? (' + _數 + ')-(minute|hour) (?:pause|break|rest)\\b', 段)
            if m2 and 週 is None:
                週, 休 = (_值(m2.group(1)) * _分(m2.group(2)), _值(m2.group(3)) * _分(m2.group(4)))
                說.append(f'每 {週} 分休 {休} 分')
                continue
            m3 = re.search('\\b(?:went to|was at|stayed at|spent) [a-z ]*?\\bfor (' + _數 + ') (hours?|minutes?)\\b', 段) or re.search('\\bspent (' + _數 + ') (hours?|minutes?) (?:at|in) ', 段)
            if m3 and 總 is None:
                總 = _值(m3.group(1)) * _分(m3.group(2))
                說.append(f'總 {總} 分')
                continue
            if [x for x in _數們(段) if x is not None] or _數字詞(段):
                return None
    if None in (總, 率距, 率時, 週, 休) or 率時 <= 0 or 週 + 休 <= 0:
        return None
    圈 = 總 // (週 + 休)
    餘 = 總 - 圈 * (週 + 休)
    動 = 圈 * 週 + min(餘, 週)
    v = 動 / 率時 * 率距
    return (v, '；'.join(說) + f'；活動 {圈}×{週}＋{min(餘, 週)}＝{動} 分；{動}÷{率時}×{率距}＝{v}')
from 英文讀解_每份 import _乾淨

def _收(v, 說):
    值 = int(v) if v.denominator == 1 else float(v)
    return {'status': 'ok', '路由': '英文讀解', 'value': 值, '推測': False, '過程': [f'（讀英文五七 {說}）', f'答：{值}']}

def 解(q, 讀):
    q2, 用 = 改寫(q)
    if 用 and q2 != q:
        r = 讀(q2)
        if _乾淨(r):
            return dict(r, 過程=list(r['過程']) + [f"（讀英文五七 後備吸收改寫：{'、'.join(用)}｜{q2[-200:]}）"])
    if _子('目標'):
        for f, 名 in ((_目標錢, '目標差額'), (_目標進度, '目標進度')):
            x = f(q)
            if x:
                return _收(x[0], f'{名}：{x[1]}')
    if _子('休息'):
        x = _休息(q)
        if x and x[0] > 0:
            return _收(x[0], f'間歇休息：{x[1]}')
    return None
if __name__ == '__main__':
    sys.path.insert(0, _HERE)
    import 英文讀解 as ER
    for q in sys.argv[1:]:
        if q.startswith('--'):
            continue
        print('改寫：', 改寫(q))
        print('目標：', _目標錢(q), _目標進度(q), '休息：', _休息(q))
        r = 解(q, ER.解)
        print('答：', r and r['value'])
        for l in (r or {}).get('過程', [])[-4:]:
            print('  ', l)
