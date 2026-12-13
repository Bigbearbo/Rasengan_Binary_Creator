# -*- coding: utf-8 -*-
import os
import re
import 規則語言 as 規語

def 開():
    return os.environ.get('事件框架句構', '1') != '0'

def _句們(q):
    return [s for s in re.split('(?<=[.?!])\\s+(?=[A-Z$\\d])', q.strip()) if s.strip()]

def _首大(s):
    return s[:1].upper() + s[1:]

def 問句接詞(問):
    return _首大(re.sub(f"^(?:{規語.編譯('句構·問句接詞', 不分大小寫=True)}),? (?=(?i:how|what)\\b)", '', 問))

def 問句條件(前, 問):
    條 = 規語.編譯('句構·問句條件', 不分大小寫=True)
    m = re.fullmatch(f'(?:{條}) (?P<c>[^,?]+), (?P<q>(?i:how|what)\\b[^?]*\\?)', 問)
    if m and (not 規語.例外('句構·問句條件', m['c'])):
        return (前 + [_首大(m['c']) + '.'], _首大(m['q']))
    m = re.fullmatch(f'(?P<q>(?:How|What)\\b[^?]*?),? (?:{條}) (?P<c>[^,?]+?(?P<t> (?:at first|originally|initially|in the beginning|to begin with)))\\?', 問)
    if m and (not 規語.例外('句構·問句條件', m['c'])):
        return ([_首大(m['c'][:-len(m['t'])]) + '.'] + 前, m['q'] + '?')
    return (前, 問)

def 問句前事件(前, 問):
    import 說法正規化 as 說
    m = re.fullmatch(f"(?:{規語.編譯('句構·問句前事件', 不分大小寫=True)}) (?P<g>[a-z]+ing)\\b(?P<r>[^,?]*), (?P<q>(?:how|what)\\b[^?]*\\?)", 問)
    if not m:
        return (前, 問)
    d = 說._詞(m['g']) or {}
    ms = re.search('\\b(?:does|did|do|is|was|are|were|has|have) (?P<s>[A-Z][a-z]+|he|she|they|it)\\b', m['q'])
    from 事件框架 import _停名
    人們 = {w for s in 前 for w in re.findall('\\b[A-Z][a-z]+\\b', s) if w not in _停名}
    if d.get('詞性') != 'v' or not ms or len(人們) > 1:
        return (前, 問)
    return (前 + [f"{_首大(ms['s'])} {說._過去(d['原形'])}{m['r']}."], _首大(m['q']))
_主RE = '(?P<subj>(?:A|An|The) [a-z]+|[A-Z][a-z]+|There (?:are|is|were|was))'

def 每件容器(句, 問=''):
    m = re.fullmatch(_主RE + f"(?P<s>.*?) with (?P<n>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+) (?:{規語.編譯('句構·每件容器')}) (?P<c>[a-z]+)(?P<r>[^.!]*)\\.", 句)
    if not m:
        return [句]
    _單 = __import__('英文讀解')._單
    y = re.fullmatch('(?P<p>.* )(?P<k>\\d+) (?P<cs>[a-z]+) of (?P<y>[a-z]+(?: [a-z]+)?)', m['s'])
    if y and (not m['r'].strip()) and (_單(y['cs']) == _單(m['c'])) and (__import__('英文讀解')._是下位(_單(y['y'].split()[-1]), _單(m['x'])) or re.search(f"\\b{y['y']}\\b", 問, re.I)):
        return [f"{m['subj']}{y['p']}{int(y['k']) * float(m['n']):g} {y['y']}."]
    out = [f"{m['subj']}{m['s']}.", f"Each {m['c']} contains {m['n']} {m['x']}."]
    r = re.sub('^,?\\s*(?:and\\s+)?', '', m['r']).strip()
    if r:
        if m['subj'].startswith('There'):
            return [句]
        out.append(f"{re.sub('^(?:A|An) ', 'The ', m['subj'])} {r}.")
    return out

def 每個之中(句):
    m = re.fullmatch(f'Each of the (?P<k>\\d+) (?P<cs>[a-z]+) (?P<v>[a-z]+) (?P<r>\\d+(?:\\.\\d+)? [a-z]+[^.]*)\\.', 句)
    if not m:
        return [句]
    from 事件框架 import _單
    return [f"There are {m['k']} {m['cs']}.", f"Each {_單(m['cs'])} {m['v']} {m['r']}."]

def 倍重複(句):
    倍字 = 規語.值('運算·倍·字', '倍')
    m = re.fullmatch(_主RE + f" (?P<v>[a-z]+) (?P<n>\\d+) (?P<x>[a-z]+)(?P<t1>[^,.]*?),? and (?:(?P<w>{'|'.join(倍字)})|(?P<k>\\d+) times) as many(?P<t2>[^.]*)\\.", 句)
    if not m:
        return [句]
    k = 倍字.get(m['w']) if m['w'] else int(m['k'])
    if not isinstance(k, int):
        return [句]
    t2 = re.sub(f"^ {m['x']}\\b", '', m['t2'])
    主 = re.sub('^(?:A|An) ', 'The ', m['subj'])
    return [f"{m['subj']} {m['v']} {m['n']} {m['x']}{m['t1']}.", f"{主} {m['v']} {int(m['n']) * k} {m['x']}{t2}."]

def 並列買(句):
    件 = '\\d+(?:\\.\\d+)? [a-z]+ (?:at|for) \\$?\\d+(?:\\.\\d+)?(?: dollars?)? (?:each|apiece)'
    m = re.fullmatch(_主RE + f' (?P<v>[a-z]+) (?P<a>{件}),? and (?P<b>{件})\\.', 句)
    return [f"{m['subj']} {m['v']} {m['a']}.", f"{m['subj']} {m['v']} {m['b']}."] if m else [句]

def 代詞狀態(s):
    return re.sub(',? and (?=\\d+ of (?:them|the [a-z]+) (?:are|were|is|was)\\b)', '. ', re.sub(規語.編譯('句構·代詞狀態'), '', s))

def 期間重複(s):
    率, 數 = (規語.編譯('率·每'), '\\d+(?:\\.\\d+)?')

    def 量(r, t):
        v = float(r) * float(t)
        return str(int(v)) if v == int(v) else str(v)
    s = re.sub('\\b(\\d+) ([a-z]+) every [a-z]+ for (\\d+) [a-z]+\\b', lambda m: f'{int(m.group(1)) * int(m.group(3))} {m.group(2)}', s)
    s = re.sub(f'\\b(?:at )?({數}) ([a-z]+) (?:{率}) ([a-z]+) for ({數}) \\3s?\\b', lambda m: f'{量(m.group(1), m.group(4))} {m.group(2)}', s)
    m = re.search(f"\\b(?P<v>{規語.編譯('率·工時動詞')}) (?P<t>{數} (?P<u>[a-z]+?)s?\\b.*?) at (?P<r>{數}) (?P<x>[a-z]+) (?:{率}) (?P=u)\\b", s)
    if m:
        時 = sum((float(t) for t in re.findall(f"({數}) {m['u']}s?\\b", m['t'])))
        s = s[:m.start()] + ('earned' if m['v'].endswith('ed') else 'earns') + f" {量(m['r'], 時)} {m['x']}" + s[m.end():]
    費 = 規語.編譯('量·費用')
    return re.sub(f'\\ba ({數})-(dollar|cent)s? (?:{費})\\b|\\ba (?:{費}) of ({數}) (dollars?|cents?)\\b', lambda m: f"{m.group(1) or m.group(3)} {(m.group(2) or m.group(4)).rstrip('s')}s", s)

def 分詞修飾(s):
    s = re.sub('(\\d+ [a-z]+) [a-z]+ing (?:on|to|in|at|with)? ?(?:a|an|the|it|them)(?: [a-z]+)?(?=\\.)', '\\1', s)
    return re.sub('^Each ([a-z]+) (?:is|was) [a-z]+ed by (\\d+ [a-z]+)\\.$', 'Each \\1 has \\2.', s)

def 比前多(句們):
    out = []
    for s in 句們:
        m = re.fullmatch(_主RE + f" (?P<v>[a-z]+) (?P<d>\\d+) (?P<c>{規語.編譯('比較·差')}) (?P<x>[a-z]+) (?P<t2>on [A-Za-z]+) than (?P<t1>on [A-Za-z]+)\\.", s)
        前 = [re.search(f"\\b{m['v']} (\\d+) {m['x']} {m['t1']}\\b", p) for p in out] if m else []
        前 = [p for p in 前 if p]
        if m and len(前) == 1:
            號 = int(規語.值('運算·差', '正負').get(m['c'], 1))
            s = f"{m['subj']} {m['v']} {int(前[0].group(1)) + 號 * int(m['d'])} {m['x']} {m['t2']}."
        out.append(s)
    return out

def 序數段(s):
    return _首大(re.sub(規語.編譯('句構·序數段'), '', s))

def 問句時點(問, 前):
    問 = re.sub(f" (?:{規語.編譯('時點·現在')})(?=\\?)", '', 問)
    if not any((re.search('\\b(?:every|per|each) (?:minute|hour|day|week|month|second|year)\\b', s, re.I) for s in 前)):
        問 = re.sub(' after \\d+ (?:minutes?|hours?|days?|weeks?|months?|years?)(?=\\?)', '', 問)
    if 前 and (m := re.search(' after the ([a-z]+)(?=\\?)', 問)) and (re.fullmatch(規語.編譯('量·費用'), m.group(1)) or re.search(f'\\b{m.group(1)}s?\\b', 前[-1])):
        問 = 問[:m.start()] + 問[m.end():]
    問 = re.sub(f"^What (?:are|is) ([A-Z][a-z]+)'s (?:{規語.編譯('量·所得')})\\?$", 'How much money does \\1 have?', 問)
    if re.fullmatch(f"What is the total (?:{規語.編譯('量·距離')})(?: [a-z]+)?\\?", 問):
        from 單位 import 表 as 單位表
        import 說法正規化 as 說
        量們 = {m.groups() for s in 前 if (m := re.match('([A-Z][a-z]+) ([a-z]+) \\d+(?:\\.\\d+)? ([a-z]+)\\b', s))}
        單 = 單位表.fixed_table().lookup(next(iter(量們))[2]) if len(量們) == 1 else None
        if 單 and 單.dim.startswith('長度'):
            a, v, u = 量們.pop()
            問 = f"How many {u} does {a} {(說._詞(v) or {}).get('原形', v)} in total?"
    return 問

def 批量進貨(s, 問):
    頭 = f"(^|, |^(?:{規語.編譯('時序·全', 不分大小寫=True)}),? )(?:[Aa]n?|[Aa]nother) (?:{規語.編譯('量·批量名詞')}) of "
    s = re.sub(頭 + '(\\d+(?:\\.\\d+)? [a-z ]+?) (?:was|is) ([a-z]+ed)\\b', '\\1\\2 were \\3', s)
    s = re.sub(頭 + '(?=\\d)', '\\1', s)
    形 = 規語.編譯('量·添加形容')
    return _首大(re.sub(f'\\b(\\d+(?:\\.\\d+)?) ((?:{形}) )(?=[a-z]+\\b)', lambda m: m.group(0) if re.search(f'\\b{m.group(2).strip()}\\b', 問, re.I) else m.group(1) + ' ', s))

def 批量倍前(句們):
    from fractions import Fraction
    from 事件框架 import _分數詞
    倍字, 分 = (規語.值('運算·倍·字', '倍'), dict(_分數詞))
    out = []
    for s in 句們:
        m = re.search(f"\\b(?:[Aa]n?|[Aa]nother) (?:{規語.編譯('量·批量名詞')}) of (?:(?P<k>\\d+(?:\\.\\d+)?) times|(?P<w>[a-z]+(?:[- ][a-z]+)?)) as many (?P<x>[a-z]+(?: [a-z]+)?) as (?:were|was) [a-z]+ (?P<t0>(?:on [A-Z][a-z]+|in the [a-z]+) )?(?P<t>on [A-Z][a-z]+|in the [a-z]+)\\b", s)
        k = m and (Fraction(m['k']) if m['k'] else 倍字.get(m['w']) or (Fraction(分[m['w']]) if m['w'] in 分 else None))
        n = [x for p in out if k and re.search(f"\\b{m['t']}\\b", p, re.I) for x in [re.search(f"\\b(\\d+) {m['x']}\\b", p)] if x]
        if k and len(n) == 1 and ((Fraction(n[0].group(1)) * k).denominator == 1):
            s = s[:m.start()] + f"{Fraction(n[0].group(1)) * k} {m['x']}" + (' ' + m['t0'].strip() if m['t0'] else '') + s[m.end():]
        out.append(s)
    return out

def 所有格場所(前, 問):
    m = re.match("([A-Z][a-z]+)'s (?:[a-z]+ )?([a-z]+) ", 前[0]) if 前 else None
    後 = ' '.join(前[1:] + [問])
    if m and re.search(f'\\bthe (?:[a-z]+ )?{m[2]}\\b', 後, re.I) and (not re.search(f'\\b{m[1]}\\b', 後)):
        前 = ['The ' + 前[0][len(m[1]) + 3:]] + 前[1:]
    return (前, 問)

def 同批限定(s):
    return re.sub(規語.編譯('句構·同批限定'), '', s)

def 正規(q):
    if not 開() or not q:
        return q
    句們 = _句們(q)
    if not 句們 or not 句們[-1].endswith('?'):
        return q
    前, 問 = (句們[:-1], 問句接詞(句們[-1]))
    前, 問 = 問句條件(前, 問)
    前, 問 = 所有格場所(*問句前事件(前, 問))
    前 = [w for s0 in 前 for y in 每件容器(代詞狀態(同批限定(分詞修飾(期間重複(批量進貨(序數段(s0), 問))))), 問) for x in 每個之中(y) for z in 倍重複(x) for w in 並列買(z)]
    前 = 批量倍前(比前多(前))
    return ' '.join(前 + [問句時點(同批限定(問), 前)])
