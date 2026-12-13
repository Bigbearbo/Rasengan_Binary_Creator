# -*- coding: utf-8 -*-
import os
import re
import 規則語言
import 句子成分
_關 = ('0', 'false', 'False')

def 開():
    return os.environ.get('讀英文十八倒裝', '1') not in _關

def _介():
    return 規則語言.編譯('句構·倒裝前置介詞', 不分大小寫=True)

def 二九():
    return os.environ.get('讀英文二十九拆句') not in _關

def 三十():
    return os.environ.get('讀英文三十句構') not in _關

def 三二():
    return os.environ.get('讀英文三十二句構') not in _關

def _是動(w):
    return _說詞(w).get('詞性') in ('v', '助')

def 三三():
    return os.environ.get('讀英文三十三句構') not in _關

def _關係尾(s):
    m = re.fullmatch('(?P<a>.+ (?P<np>(?:his|her|their|the) [a-z]+|[A-Z][a-z]+)),? (?:who|which) (?P<r>[^,]+)\\.', s)
    if not m or not 二九():
        return [s]
    np, 首 = (f"{m['np'][0].upper()}{m['np'][1:]}", m['r'].split()[0])
    if re.fullmatch('is|are|was|were', 首) or (三三() and re.fullmatch(規則語言.編譯('量·持有動詞'), 首)):
        return [f"{np} {m['r']}.", m['a'] + '.']
    if 三三() and re.match(f"(?:{規則語言.編譯('時序·全')}) [a-z]+", m['r']) and _是動(m['r'].split()[1]):
        return [m['a'] + '.', f"{np} {m['r']}."]
    return [s]

def 主詞同位(q):

    def f(s):
        m = re.fullmatch(f'(?:(?P<pp>(?i:{_介()}) (?:an?|the) [^,]+), )?(?P<s>[A-Z][a-z]+|(?:His|Her|Their|The) [a-z]+), (?:who|which) (?P<r>[^,]+(?:, (?:who|which) [^,]+)?), (?P<vp>[a-z][^,]*?(?:, (?:who|which) [^,]+)?)(?P<e>[.?])', s)
        if not m or not _是動(m['r'].split()[0]) or (not (二九() or m['pp'])) or (',' in m['vp'] and (m['pp'] or not 三三())):
            return ' '.join(_關係尾(s)) if s.endswith('.') else s
        pp = f" {m['pp'][0].lower()}{m['pp'][1:]}" if m['pp'] else ''
        尾 = f"{m['s']} {m['vp']}{pp}{m['e']}"
        return ' '.join(_關係尾(f"{m['s']} {m['r']}.") + (_關係尾(尾) if m['e'] == '.' else [尾]))
    return _逐句(q, f)

def 部分整體(q):
    m = re.match(f"\\s*(?:{規則語言.編譯('句構·倒裝部分整體', 不分大小寫=True)}) the (?P<n>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+) (?:that|which) (?P<s>[A-Z][a-z]+) (?P<v>[a-z]+), (?P<m>\\d+(?:\\.\\d+)?)(?: (?P<x2>[a-z]+)| of (?:them|those|these))? (?:was|were) (?P<pp>[a-z]+)(?P<rest>[^.?!]*)\\.", q)
    if not m or (m['x2'] and m['x2'] != m['x']) or float(m['m']) > float(m['n']) or (not _分詞(m['pp'])):
        return q
    import 說法正規化 as _說
    新 = f"{m['s']} {m['v']} {m['n']} {m['x']}. {m['s']} {_說._過去(_分詞(m['pp']))} {m['m']} {m['x']}{m['rest']}."
    return q[:m.start()] + 新 + q[m.end():]

def 片語回句尾(句):
    mf = re.fullmatch(f'((?:{_介()})(?: of)?) (the (?:[a-z\\-]+ ){{0,2}}?[a-z\\-]+|\\d+(?:\\.\\d+)? [a-z]+), (.+)', 句, re.I)
    if not mf or not 句[:1].isupper():
        return None
    主句 = mf.group(3)
    return 主句[:1].upper() + 主句[1:] + f' {mf.group(1).lower()} {mf.group(2)}'

def 時長回句尾(q):
    return _逐句(q, lambda s: 片語回句尾(s[:-1]) + '.' if re.match('In \\d', s) and s.endswith('.') and 片語回句尾(s[:-1]) else s)

def 就地疑問(q):
    if os.environ.get('讀英文二十二就地疑問') in _關:
        return q
    持 = 規則語言.編譯('量·持有動詞')
    句們 = re.split('(?<=[.!])\\s+', q.strip())
    m = re.fullmatch('(?P<s>[A-Z][a-z]+|(?:His|Her|Their|The) [a-z]+) (?P<a>(?:will|would|can|could) be|is|was|are|were) how (?P<w>old|many [a-z]+|much(?: [a-z]+)?)(?P<r>[^?]*)\\?', 句們[-1])
    if m and 二九():
        s, a = (m['s'] if not m['s'].startswith(('His ', 'Her ', 'Their ', 'The ')) else m['s'][0].lower() + m['s'][1:], m['a'].split())
        return ' '.join(句們[:-1] + [f"How {m['w']} {a[0]} {s}{(' be' if len(a) > 1 else '')}{m['r']}?"])
    m = re.fullmatch(f'(?P<s>[A-Z][a-z]+|[Tt]he [a-z]+) (?P<v>{持}) how (?P<hm>many|much) (?P<x>[a-z]+(?: [a-z]+)?)(?: (?:if|when|given that) (?P<c>.+?))?\\?', 句們[-1])
    if not m:
        return q
    from 英文讀解 import _lem
    v, 原 = (m.group('v'), _lem(m.group('v')))
    助 = 'does' if v.endswith('s') else 'do' if v == 原 else 'did'
    新 = []
    c = m.group('c')
    if c:
        mc = re.fullmatch(f'(?P<a>(?P<s2>[A-Z][a-z]+|[Tt]he [a-z]+) (?P<v2>{持}) (?P<n>\\d+(?:\\.\\d+)?) (?P<x2>[a-z]+(?: [a-z]+)?)),? which is (?P<r>.+?)(?: (?:{持}|does|did|do))?', c)
        if mc:
            r = mc.group('r')
            r2 = re.sub(f"\\b({規則語言.編譯('比較·差')}|as many|as much)\\b", f"\\1 {mc.group('x2')}", r, count=1)
            if r2 == r:
                return q
            新 += [mc.group('a')[0].upper() + mc.group('a')[1:] + '.', f"{mc.group('s2')} {mc.group('v2')} {r2}."]
        else:
            新.append(c[0].upper() + c[1:] + '.')
    s = m.group('s')
    新.append(f"How {m.group('hm')} {m.group('x')} {助} {(s if not s.startswith('The ') else s.lower())} {原}?")
    return ' '.join(句們[:-1] + 新)

def _逐句(q, f):
    片 = re.split('(?<=[.!?])\\s+', q.strip())
    新 = [f(s) for s in 片]
    return ' '.join(新) if 新 != 片 else q

def _說詞(w):
    import 說法正規化 as _說
    return _說._詞(w) or {}

def _過去動(w):
    r = _說詞(w)
    return r.get('詞性') in ('v', '助') and r.get('形') in ('過去', '過去或過去分詞')

def _分詞(w):
    r = _說詞(w)
    return r.get('原形') if r.get('詞性') == 'v' and r.get('形') in ('過去', '過去分詞', '過去或過去分詞') else None

def _動詞(w):
    r = _說詞(w)
    return r.get('詞性') == 'v' or any((x.get('詞性') == 'v' for x in r.get('兩可') or ()))

def _首大(s):
    return s if re.match('[A-Z][a-z]+ [a-z]+', s) and _過去動(s.split()[1]) else s[:1].upper() + s[1:]

def 分號問句(q):
    return re.sub(f";\\s*({規則語言.編譯('句構·分號問句')})\\b", lambda m: '. ' + m.group(1).capitalize(), q)

def 時序子句(q):
    後 = 規則語言.編譯('時點·之後')
    詞 = 後 + '|' + 規則語言.編譯('時點·同時')
    子 = '(?P<x>(?P<s>[A-Z][a-z]+|\\d+ [a-z]+|some more) (?P<v>[a-z]+)\\b[^,;?]*?)'
    物 = re.search('\\b(?:had|has|have) \\d+ ([a-z]+s)\\b', q)

    def f(s):
        m = re.fullmatch(f'(?P<y>[A-Z][^,;?]*?) (?:{後}) {子}\\.', s) or re.fullmatch(f'(?i:{詞}) {子}(?:,|(?= (?:he|she|they) ))(?P<y> [^?]+)\\.', s)
        問 = None if m else re.fullmatch(f'(?i:{後}) {子}, (?P<y>(?i:how|what)\\b[^?]*\\?)', s)
        if 問 and (_動詞(問['v']) or (問['s'][0].isdigit() and _是動(問['v']))) and (問['s'][0].isupper() or (問['s'][0].isdigit() and 三二())) and (' of the ' not in 問['x']):
            return f"{問['x']}. {_首大(問['y'])}"
        if not m or not _過去動(m['v']) or (m['s'] == 'some more' and (not 物)):
            return s
        if m['s'] == 'some more':
            return f"Some more {物.group(1)}{m['x'][9:]}. Then {m['y'].strip()}."
        return f"{_首大(m['x'])}. {_首大(m['y'].strip())}."
    return _逐句(q, f)

def 部分來源(q):
    來 = 規則語言.編譯('句構·部分來源')

    def f(s):
        m = re.fullmatch(f'(?P<s>[A-Z][a-z]+) (?P<v>[a-z]+(?: away| up| out)?) (?P<f>[a-z\\d/\\- ]+?) {來} (?P<q>(?:\\d+ [a-z]+ of )?(?P<n>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+))(?P<r>[^.?!]*)\\.', s)
        if not m or _說詞(m['v'].split()[0]).get('詞性') != 'v' or len(re.findall(f"(?<![\\d.]){m['n']}(?![\\d.])", q)) > 1:
            return s
        return f"{m['s']} had {m['q']}. {m['s']} {m['v']} {m['f']} of the {m['x']}{m['r']}."
    return _逐句(q, f)

def 分詞持有(q):
    持 = 規則語言.編譯('句構·分詞持有')

    def f(s):
        p = f'\\b(?P<a>[Aa]n?|[Tt]he) (?P<c>(?:[a-z]+ )?[a-z]+) (?:{持}) (?P<q>\\d+(?:\\.\\d+)? [a-z]+(?: of [a-z]+)?)'
        m = re.match(p + '(?= (?P<v>[a-z]+))', s)
        m = m if m and (_動詞(m['v']) or _過去動(m['v'])) else re.search(p + '(?=[,.])', s)
        if not m or s.endswith('?') or 規則語言.例外('句構·分詞持有', s):
            return s
        s2 = s[:m.start()] + 'the ' + m['c'] + s[m.end():]
        s3 = 片語回句尾(s2.rstrip('.'))
        return f"{m['a'].capitalize()} {m['c']} has {m['q']}. " + (s3 + '.' if s3 else _首大(s2))

    def g(s):
        m = re.search(f"\\bthe (?P<q>(?P<n>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+)(?: of (?P<y>[a-z]+))?) (?P<p>{規則語言.編譯('句構·後置場所持有')}) (?P<a>an?|the) (?P<c>[a-z]+(?: [a-z]+)?)\\b", s)
        if not m or s.endswith('?') or len(re.findall(f"(?<![\\d.]){m['n']}(?![\\d.])", q)) > 1:
            return s
        c = m['c'] if all((_說詞(w).get('詞性') == 'n' for w in m['c'].split())) else m['c'].split()[0]
        if _說詞(c.split()[-1]).get('詞性') != 'n':
            return s
        尾 = s[m.start('c') + len(c):]
        return f"{m['a'].capitalize()} {c} has {m['q']}. " + _首大(s[:m.start()] + f"the {m['y'] or m['x']} {m['p']} the {c}" + 尾)
    q = _逐句(q, f)
    return _逐句(q, g) if 三十() else q

def 省略問句(q):

    def f(s):
        m = re.fullmatch('What is the (?:total )?number of (?P<x>[a-z]+) (?:that )?(?P<s>[A-Za-z]+) (?P<m>[a-z]+) (?P<r>[a-z][^?]*)\\?', s)
        if m and 三十() and (_說詞(m['m']).get('依據', '').split(':')[-1] in ('情態', '條件', '未來')):
            return f"How many {m['x']} {m['m']} {m['s']} {m['r']}?"
        m = re.fullmatch(f"How (many|much) ([a-z]+(?: [a-z]+)?)((?: {規則語言.編譯('均分·合計狀語')})?)\\?", s)
        if not m or _說詞(m.group(2).split()[-1]).get('詞性') != 'n':
            return s
        return f"How {m.group(1)} {m.group(2)} {('are' if m.group(1) == 'many' else 'is')} there{m.group(3)}?"
    return _逐句(q, f)

def _片(q):
    return re.split('(?<=[.!?])\\s+', q.strip())

def 並列倍數(q):
    持, K = (規則語言.編譯('量·持有動詞'), 規則語言.編譯('比較·倍·K'))
    主 = '(?P<s>(?:A|An|The) [a-z]+|[A-Z][a-z]+)'
    起 = f'(?P<v>{持}) (?P<n>\\d+(?:\\.\\d+)?) (?P<y>[a-z]+(?: [a-z]+)?)'
    基 = ' as (?:(?:his|her|their|its|the) )?(?P<y2>[a-z]+(?: [a-z]+)?)(?P<r>[^.?!]*)\\.'
    式們 = (f'{主} {起},? and (?P<k>{K}) as (?P<mm>many|much) (?P<x>[a-z]+(?: [a-z]+)?)' + 基, f'{主} (?:who|that) {起},? (?P<v2>{持}) (?P<k>{K}) as (?P<mm>many|much) (?P<x>[a-z]+(?: [a-z]+)?)' + 基, f"{主} {起},? and (?:his|her|their|its) (?P<x>[a-z]+(?: [a-z]+)?) (?:{規則語言.編譯('句構·數量謂語')}) (?P<k>{K}) as (?P<mm>many|much)" + 基)

    def f(s):
        for i, p in enumerate(式們):
            m = re.fullmatch(p, s)
            if m and m['y2'] == m['y']:
                v2 = (m['v'], m['v2'] if i == 1 else '', 'has')[i]
                return f"{m['s']} {m['v']} {m['n']} {m['y']}. {re.sub('^(?:A|An) ', 'The ', m['s'])} {v2} {m['k']} as {m['mm']} {m['x']} as {m['y']}{m['r']}."
        return s
    return _逐句(q, f) if 三二() else q

def 並列子句(q):
    if not 三二():
        return q

    def f(s):
        m = re.fullmatch('(?P<a>[A-Z][^?]*?), and (?P<p>[A-Z][a-z]+) (?P<v>[a-z]+)(?P<r>[^?]*\\.)', s)
        if not m or not 句子成分.是人名(m['p'], s) or (not (_動詞(m['v']) or _過去動(m['v']))) or (not re.search('\\d', m['a'])):
            return s
        return f"{m['a']}. {m['p']} {m['v']}{m['r']}"
    return _逐句(q, f)

def 問句副詞(q):
    if not 三二():
        return q
    副 = 規則語言.編譯('時序·全') + '|' + 規則語言.編譯('時點·現在')
    片 = _片(q)
    m = re.search(f'\\b(?P<h>does|do|did|will|would|can) (?P<s>(?:the|his|her|their) [a-z]+|[A-Z][a-z]+|he|she|they) (?P<a>{副}) (?P<v>[a-z]+)(?P<r>[^?]*)\\?$', 片[-1])
    if not m or not _是動(m['v']):
        return q
    片[-1] = 片[-1][:m.start()] + f"{m['h']} {m['s']} {m['v']}{m['r']} {m['a']}?"
    return ' '.join(片)
入口原題 = {}

def 原題():
    try:
        return 入口原題.get(len(__import__('英文讀解')._引擎層))
    except Exception:
        return None

def 問句已知(q):
    try:
        入口原題[len(__import__('英文讀解')._引擎層)] = q
    except Exception:
        pass
    return _問句已知(q)

def _問句已知(q):
    if os.environ.get('讀英文三十四句構') in _關:
        return q
    import 單位換算 as _U
    換, 原, q0 = ({}, _片(q), q)

    def 率(m):
        u, t = (_U.單位(_U.數後單位(m['u'])), _U.單位(m['t']))
        if not (u and t and (t.dim == '時間') and (u.dim != '時間')):
            return m.group(0)
        換[m['u']] = u.english[1]
        return f"{m['n']} {u.english[1]} per {t.english[0]}"
    q = re.sub('\\b(?P<n>\\d+(?:\\.\\d+)?) ?(?P<u>[A-Za-z]+)/(?P<t>[a-z]+)\\b', 率, q)
    for a, b in 換.items():
        q = re.sub(f'\\b(\\d+(?:\\.\\d+)?) ?{re.escape(a)}\\b(?!/)', f'\\1 {b}', q)
    時 = 規則語言.編譯('時點·之後') + '|' + 規則語言.編譯('時點·之前')
    q2 = re.sub("\\b(?P<a>[A-Z][a-z]+)'s number of (?P<x>[a-z]+) is multiplied by (?P<k>\\d+) to (?:find|get) (?P<b>[A-Z][a-z]+)'s number of (?P=x)\\b", lambda m: f"{m['b']} has {m['k']} times as many {m['x']} as {m['a']}", q)
    片 = [re.sub(f'^(?P<s>[A-Z][a-z]+), (?P<t>(?i:{時}) [^,]+), ', lambda m: f"{m['t'][0].upper()}{m['t'][1:]}, {m['s']} ", x) for x in _片(q2)]
    m = re.fullmatch('If (?:their|the) (?:total|combined total) is (?P<n>\\d+(?:\\.\\d+)? [a-z]+), (?P<q>(?:how|what)\\b[^?]*\\?)', 片[-1])
    if m:
        片[-1:] = [f"Together, they have {m['n']}.", m['q']]
    m = re.fullmatch('(?P<a>An?|The) (?P<n>[a-z]+) (?:that|which) (?P<r>[^?]+?),? (?P<v>[a-z]+) (?P<q>how (?:many|much) [^?]+)\\?', 片[0])
    if len(片) == 1 and m and _說詞(m['v']).get('原形'):
        v = _說詞(m['v'])['原形']
        片 = [f"{m['a']} {m['n']} {m['r']}.", f"H{m['q'][1:]} " + ('are there?' if v == 'have' else f"does the {m['n']} {v}?")]
    m = re.search(f"\\b(?:does|do|did|will|would|can) (?P<s>the [a-z]+|[A-Z][a-z]+) (?P<v>[a-z]+),? (?:{規則語言.編譯('起點·問句起量')}) (?P<n>\\d+(?:\\.\\d+)? [a-z]+)\\?$", 片[-1])
    if m and _是動(m['v']):
        import 說法正規化 as _說
        片 = [f"{m['s'][0].upper()}{m['s'][1:]} {_說._三單(m['v'])} {m['n']}."] + 片[:-1] + [片[-1][:m.end('v')] + '?']
    片[-1] = _首大(片[-1])
    return ' '.join(片) if 片 != 原 else q0

def 問句後置(q):
    片 = _片(q)
    問 = [k for k, s in enumerate(片) if s.endswith('?')]
    if len(問) != 1 or 問[0] == len(片) - 1 or re.match('(?i)if\\b', 片[問[0] + 1]):
        return q
    return ' '.join(片[:問[0]] + 片[問[0] + 1:] + [片[問[0]]])

def 基準後補(q):
    片, 持 = (_片(q), 規則語言.編譯('量·持有動詞'))
    for i, s in enumerate(片):
        m = re.fullmatch('(?P<f>[A-Z][a-z]+(?:-[a-z]+)?|\\d+/\\d+) of the (?P<x>[a-z]+) (?P<in>(?:in|at|on) (?:a|an|the) (?P<c>[a-z]+)) (?P<r>(?:are|is|were|was) [a-z]+[^.?!]*)\\.', s)
        if not m or any((re.search(f"\\b{m['c']}\\b", p, re.I) for p in 片[:i])):
            continue
        後 = [j for j in range(i + 1, len(片)) if re.fullmatch(f"The {m['c']} (?:{持}) \\d[^?]*\\.", 片[j])]
        if len(後) == 1:
            j = 後[0]
            return ' '.join(片[:i] + [片[j], s.replace(' ' + m['in'], '', 1)] + 片[i + 1:j] + 片[j + 1:])
    return q

def 起點指稱(q):
    原 = 規則語言.編譯('句構·起點指稱', 不分大小寫=True)
    片 = _片(q)
    if not re.fullmatch(f'What (?:was|is) {原}\\?', 片[-1]):
        return q
    for i, s in enumerate(片[:-1]):
        m = re.fullmatch(f'From {原}, (?P<s>[A-Z][a-z]+) (?P<r>[^.]*?\\b\\d+(?:\\.\\d+)? (?P<x>[a-z]+)\\b[^.]*)\\.', s)
        if m:
            片[i] = f"{m['s']} " + re.sub('\\b(\\d+(?:\\.\\d+)?)(?=$| left\\b)', f"\\1 {m['x']}", m['r']) + '.'
            return ' '.join(片[:-1] + [f"How many {m['x']} did {m['s']} have at first?"])
    return q

def 被動分數主語(q):
    代 = 'her' if re.search('\\bshe\\b', q) else 'his'

    def f(s):
        m = re.search("(?:^|(?<=, and ))(?P<f>[A-Z][a-z]+(?:-[a-z]+)?|\\d+/\\d+|\\d+) of (?:(?:a|an|the) (?P<p>[a-z]+)|(?P<n>[A-Z][a-z]+))'s (?P<x>[a-z]+) (?P<be>were|was|are|is)(?P<t> then)? (?P<pp>[a-z]+)(?P<r>[^.?!]*)\\.$", s)
        if not m or not _分詞(m['pp']) or (not 二九() and (m['n'] or m['t'] or m['be'] in ('are', 'is') or m['f'].isdigit() or m.start())):
            return s
        import 說法正規化 as _說
        v = (_說._過去 if m['be'] in ('were', 'was') else _說._三單)(_分詞(m['pp']))
        主 = m['n'] or ('the ' if m.start() else 'The ') + m['p']
        return s[:m.start()] + f"{主}{m['t'] or ''} {v} {m['f'].lower()} of {('the' if m['n'] else 代)} {m['x']}{m['r']}."

    def g(s):
        m = re.fullmatch('(?P<f>[A-Z][a-z]+(?:-[a-z]+)?|\\d+/\\d+) of the (?P<x>[a-z]+(?: [a-z]+)*?) (?P<be>were|was|are|is) (?P<pp>[a-z]+) by (?P<s>[A-Z][a-z]+)(?P<r>[^.?!]*)\\.', s)
        if not m or not _分詞(m['pp']) or (not 句子成分.是人名(m['s'], s)):
            return s
        import 說法正規化 as _說
        v = (_說._過去 if m['be'] in ('were', 'was') else _說._三單)(_分詞(m['pp']))
        return f"{m['s']} {v} {m['f'].lower()} of the {m['x']}{m['r']}."
    q = _逐句(q, f)
    return _逐句(q, g) if 三十() else q

def 被動還原(q):
    被, 原 = (規則語言.編譯('句構·被動還原'), _分詞)
    import 說法正規化 as _說

    def f(s):
        m = re.fullmatch(f"(?P<q>\\d+(?:\\.\\d+)? [a-z]+) (?P<m>{被}|was|were) (?P<pp>[a-z]+)(?P<y>(?: (?:to|from|for) [a-z' ]+?)?) by (?P<s>[a-z]+ [a-z]+|[A-Z][a-z]+)(?P<r>[^.?!]*)\\.", s)
        if m and 原(m['pp']) and (not m['s'][0].isupper() or 句子成分.是人名(m['s'], s)):
            v = f"{m['m'].split()[0]} {原(m['pp'])}" if m['m'] not in ('was', 'were') else _說._過去(原(m['pp']))
            return f"{m['s'][0].upper() + m['s'][1:]} {v} {m['q']}{m['y']}{m['r']}."
        m = re.fullmatch('(?P<s>The [a-z]+|[A-Z][a-z]+) (?:had|has) (?P<q>\\d+(?:\\.\\d+)? [a-z]+) (?P<pp>[a-z]+)(?P<r>[^.?!]*)\\.', s)
        if m and 原(m['pp']) and (m['pp'] != m['q'].split()[1]):
            import 事件框架 as 框
            import 英文讀解_六三 as 六三
            方 = 六三.被動方向(框.動詞概念(原(m['pp']))[0])
            if 方:
                return f"{m['q']} were {m['pp']} {('from' if 方 == '-' else 'to')} {(m['s'][0].lower() + m['s'][1:] if m['s'].startswith('The ') else m['s'])}{m['r']}."
        m = re.search(f'\\b(?P<h>how many [a-z]+) (?P<m>{被}) (?P<pp>[a-z]+) by (?P<s>[a-z]+ [a-z]+)(?=[ ?])', s)
        if m and 原(m['pp']):
            return s[:m.start()] + f"{m['h']} {m['m'].split()[0]} {m['s']} {原(m['pp'])}" + s[m.end():]
        return s
    return _逐句(q, f)

def _條件句(c, 問, 時):
    名 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', 問) if 句子成分.是人名(w, 問)}
    m = re.search('(?:^|(?<= ))(?:he|she)\\b(?= [a-z]+)', c)
    if m and len(名) == 1:
        頭 = c[:m.start()].rstrip()
        c = (頭 + (', ' if re.match(f'(?i:{時}) ', 頭) else ' ') if 頭 else '') + 名.pop() + c[m.end():]
    return c[0].upper() + c[1:] + '.'

def 問句拆讀(q):
    if len(_片(q)) != 1 or not q.rstrip().endswith('?'):
        return q
    後, 之前 = (規則語言.編譯('時點·之後'), 規則語言.編譯('時點·之前'))
    s, 前 = (q.strip(), [])
    if 二九():
        m = re.fullmatch('For (?P<a>an?) (?P<n>[a-z]+(?: [a-z]+)?) (?:that|which) (?P<r>[^?]+?), (?P<q>(?:how|what)\\b[^?]*\\?)', s)
        if m:
            前.append(f"{m['a'].capitalize()} {m['n']} {m['r']}.")
            s = _首大(m['q'])
        m = re.fullmatch('(?P<q>(?:[^,?]+, )?(?i:how|what)\\b[^?]*?),? if (?P<c>[^?]+)\\?', s)
        if m:
            前.append(_條件句(m['c'], m['q'], 後 + '|' + 之前))
            s = m['q'] + '?'
        m = re.fullmatch(f'(?P<t>(?i:{之前}) [^,?]+), (?P<q>(?i:how|what)\\b[^?]*)\\?', s)
        if m:
            s = _首大(m['q']) + f" {m['t'][0].lower()}{m['t'][1:]}?"
    m = re.fullmatch(f'(?i:{後}) (?P<np>(?:an?|the) [^,?]+), (?P<q>.+\\?)', s) or re.fullmatch(f'(?P<q>.+?) (?:{後}) (?P<np>(?:an?|the) [^,?]+)\\?', s)
    if m and (not any((_過去動(w) for w in m['np'].split()))):
        前.append(f"There is {m['np']}.")
        s = _首大(m['q'].rstrip('?') + '?')
    m = re.search('\\bfor (?P<a>an?) (?P<n>[a-z]+)(?P<adv> [a-z]+ly)? (?P<v>[a-z]+ing) (?P<x>\\$?\\d+(?:\\.\\d+)?(?: [a-z]+)?)(?=\\?)', s)
    if m and _說詞(m['v']).get('詞性') == 'v' and _說詞(m['v']).get('原形'):
        import 說法正規化 as _說
        前.insert(0, f"{m['a'].capitalize()} {m['n']}{m['adv'] or ''} {_說._三單(_說詞(m['v'])['原形'])} {m['x']}.")
        s = s[:m.start()] + f"for the {m['n']}" + s[m.end():]
    return ' '.join(前 + [s]) if 前 else q

def 正規(q):
    if not 開() or not q:
        return q
    if os.environ.get('讀英文二十五句構') not in _關:
        二七 = os.environ.get('讀英文二十七倒置') not in _關
        q = 問句後置(q) if 二七 else q
        q = 時長回句尾(問句拆讀(q)) if os.environ.get('讀英文二十八問句拆讀') not in _關 else q
        q = _問句已知(問句副詞(省略問句(分詞持有(部分來源(時序子句(並列子句(並列倍數(分號問句(q)))))))))
        q = 被動還原(被動分數主語(起點指稱(基準後補(q)))) if 二七 else q
    return 就地疑問(部分整體(主詞同位(q)))
