# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
import 載入
import 詞形
_字表 = json.loads(載入.檔('概念/字表_比例.json').read_text(encoding='utf-8'))
_混好 = '|'.join(_字表['混好的'])
_n = '\\d+(?:\\.\\d+)?'
_料 = '(?!(?:pure|plain|at|with)\\b)[a-z]+(?: (?!(?:by|at|that|which|with|and|are|is|costing|worth|priced|to|into|in|for|selling|together|then|makes?|per)\\b)[a-z]+){0,3}'
_份 = [('價', re.compile(f'(?P<n>{_n}) (?P<u>[a-z]+) of (?P<料>{_料})(?:,? (?:that |which )?(?:costs?|costing|at|worth|priced at|for|selling (?:at|for)|sells? (?:at|for)|valued at))+ (?:\\$(?P<p>{_n})|(?P<p2>{_n}) dollars) (?:per|a|an|for each|each) (?P<u2>[a-z]+)')), ('價', re.compile(f'(?P<n>{_n}) (?P<u>[a-z]+) of \\$(?P<p>{_n})(?:-(?:per|a)-[a-z]+)? (?P<料>{_料})')), ('成', re.compile(f'(?P<n>{_n})[- ](?P<u>[a-z]+) of (?P<料0>[a-z]+(?: [a-z]+)?) (?:that|which) is (?P<p>{_n}) ?(?:%|percent) (?P<料>{_料})')), ('成', re.compile(f'(?P<n>{_n})[- ](?P<u>[a-z]+) of (?:an? )?(?P<p>{_n}) ?(?:%|percent) (?P<料>{_料})')), ('光', re.compile(f'(?P<n>{_n}) (?P<u>[a-z]+) of (?:the )?(?P<純>(?:pure|plain|fresh|clean) )?(?P<料>{_料})'))]
_誰 = '(?:[A-Z][a-z]+|(?:An?|The) [a-z]+(?: [a-z]+)?)'

@lru_cache(None)
def _是混(w: str) -> bool:
    return (詞形.動詞原形(w.lower()) or w.lower()) in _字表['混在一起']

def 是混好的(字: str, 文: str) -> bool:
    return _單(字) in _字表['混好的'] and any((_是混(w) for w in re.findall('[A-Za-z]+', 文)))
from 詞形 import 單 as _單

def _份們(句: str) -> tuple:
    中 = []
    for 種, 式 in _份:
        for m in 式.finditer(句):
            if any((m.start() < b and a < m.end() for a, b, _ in 中)):
                continue
            d = m.groupdict()
            if d.get('u2') and _單(d['u2']) != _單(d['u']):
                return (句, [])
            中.append((m.start(), m.end(), {'種': 種, 'n': d['n'], 'u': d['u'], 'p': d.get('p') or d.get('p2'), '料': d['料'], '純': bool(d.get('純'))}))
    中.sort(key=lambda x: x[0])
    出, i = ('', 0)
    for a, b, _ in 中:
        出, i = (出 + 句[i:a] + '§', b)
    return (出 + 句[i:], [d for _, _, d in 中])
_末 = '(?: together)?(?:,? to (?:make|create|form|get) [a-z ]+)?'
_器 = '(?:(?:An?|The) [a-z]+(?: [a-z]+)?)'

def _混了(骨: list) -> bool:
    s = ' '.join(骨)
    動 = '(?P<動>[A-Za-z]+)'
    式們 = [f'{_誰} {動} § (?:with|and|to|into|in) §{_末}\\.', f'(?:(?:In|At|On|Inside) [a-z ]+, )?§ (?:is|are|was|were) (?:then )?{動} (?:with|to|into|in|together with) (?:an? [a-z]+ (?:of|holding|containing|with|that (?:holds|contains)) )?§(?: by [A-Z][a-z]+)?{_末}\\.', f'§ and § (?:is|are|was|were) {動}{_末}\\.', f'{動} § (?:with|and|to|into) §{_末}\\.', f'{動} § (?:with|and|to|into) § (?:makes|gives|creates|produces) [a-z ]+\\.', f'{_器} (?:is made (?:of|from|by mixing)|contains|has|combines) § and §\\.', f'{_器} (?:has|holds|contains|had|held) §\\. (?:Then,? )?§ (?:is|are|was|were) (?:then )?{動}(?: (?:to|into) (?:it|the [a-z]+)| in)?\\.', f'{_器} (?:has|holds|contains|had|held) §\\. (?:Then,? )?{_誰} (?:then )?{動}(?: in)? §(?: (?:to|into) (?:it|the [a-z]+)| in)?\\.']
    for 式 in 式們:
        if (m := re.fullmatch(式, s)):
            if '動' not in m.groupdict():
                return any((re.search(f'\\b{x}\\b', s) for x in _字表['混好的'])) or 'combines' in s
            if _是混(m['動']):
                return True
    return False
_還有事 = re.compile('\\b(?:then|after|before|later|remov\\w*|drain\\w*|evaporat\\w*|spill\\w*|drinks?|drank|half|twice|each|every|equal|same|left|remaining|some|sells?|sold|replac\\w*|if|until|not|another|again|out|off|away|from)\\b', re.I)

def _看字混了(骨: list) -> bool:
    s = ' '.join(骨)
    return not _還有事.search(re.sub('(?i)^to make [a-z ]+, |,? to (?:make|create|form|get) [a-z ]+(?=[.,])', '', s)) and s.count('§') == 2 and (any(map(_是混, re.findall('[A-Za-z]+', s))) or re.search('\\bpours?\\b.*§.*\\b(?:into|with|to)\\b.*§|\\btogether\\b', s) is not None)

def _問什麼(q: str, u: str) -> tuple:
    單 = _單(u)
    s = q.rstrip('?.')
    s = re.sub('(?i),?\\s*(?:assuming|taking)\\s+(?:the\\s+)?volumes?\\s+(?:add(?:\\s+exactly)?|as\\s+additive)\\s*$', '', s).strip()
    s = re.sub('(?i)\\s+by\\s+(?:volume|weight|mass)\\s*$', '', s).strip()
    每 = re.search(f'\\b(?:per|a|an|each|one|1|every) {單}\\b', s) is not None
    if re.search('\\b(?:prices?|costs?|worth|value|valued|dollars)\\b', s):
        return ('單價' if 每 else '總價', '')
    現 = '(?: now| after mixing)?'
    混 = f'(?:the|this|its|that) (?:(?:new|final|resulting|combined|total|whole|green|[a-z]+) )?(?:{_混好}|volume|[a-z]+)'
    for 式 in (f'What (?:percent|percentage|fraction) of {混} is (?:pure )?(?P<y>(?!now\\b)[a-z]+(?: [a-z]+)?){現}', f'What (?:percent|percentage) (?P<y>[a-z]+) is {混}{現}', f"What is the (?:(?:new|final|resulting) )*(?P<y>[a-z]+(?: [a-z]+)?)(?:'s)? (?:percentage|concentration|percent|content|share|portion|proportion)(?: (?:of|in) {混})?(?: as a percent(?:age)?)?{現}", f'What is the (?:(?:new|final|resulting) )*(?:percentage|concentration|percent|share) of (?P<y>[a-z]+(?: [a-z]+)?) in {混}(?: as a percent(?:age)?)?{現}', f"(?i){__import__('拔問').命令式()} (?:the )?(?P<y>[a-z]+(?: [a-z]+)?)(?:'s)? (?:share|portion|proportion|percentage|concentration) (?:of|in) {混}(?: as a percent(?:age)?)?{現}"):
        if (m := re.fullmatch(式, s)) and m['y'].lower() not in ('new', 'final', 'resulting', 'average'):
            return ('幾成', m['y'].lower())
    if re.fullmatch(f'What is the (?:(?:new|final|resulting) )*(?:strength|concentration|percentage) of {混}(?: as a percent(?:age)?)?', s):
        return ('幾成', '')
    if (m := re.fullmatch(f'How (?:much|many {u} of) (?:pure )?(?P<y>[a-z]+) (?:is|are) (?:there )?in (?:{混}|it)(?: [a-z]+)?{現}', s)):
        return ('裡面多少', m['y'])
    if re.match(f'How many {u}\\b', s):
        m = re.match(f'How many {u} of (?P<y>.+?) (?:is|are|does|do|will|did)\\b', s)
        return ('總量', m['y'] if m else '')
    return ('', '')

def _幾成的(份: dict, y: str):
    同 = _字表['同一種東西']
    料 = {同.get(w, _單(w)) for w in 份['料'].split()}
    y詞 = {同.get(w, _單(w)) for w in y.split()}
    if 份['種'] == '成':
        return 份['p'] if y詞 <= 料 else None
    if 份['種'] == '光':
        if 料 == y詞 or (len(y詞) == 1 and y詞 <= 料 and ('water' not in 料)):
            return '100'
        if 'water' in 料 and 'water' not in y詞 and (len(料) == 1):
            return '0'
        return None
    return None

def _各多少錢(s: str) -> dict:
    出 = {}
    for x in re.split(',? (?:and|while) (?=[a-z ]+ (?:sells?|costs?|is|are)\\b)', s.rstrip('.')):
        m = re.fullmatch(f'([A-Za-z]+(?: [a-z]+){{0,3}}?) (?:sells? (?:for|at)|costs?|(?:is|are) (?:worth|priced at|sold (?:for|at))) \\$({_n}) (?:per|a|an) ([a-z]+)', x.strip())
        if not m:
            return {}
        出[m[1][:1].lower() + m[1][1:]] = (m[2], m[3])
    return 出 if len(出) == 2 else {}

def _先說價錢(身: list) -> list:
    if len(身) == 2 and (價表 := _各多少錢(身[0])):
        換 = lambda m: f'{m[0]} at ${價表[m[2]][0]} per {價表[m[2]][1]}' if _單(價表[m[2]][1]) == _單(m[1]) else m[0]
        return [re.sub(f"\\d+(?:\\.\\d+)? ([a-z]+) of ({'|'.join(sorted(價表, key=len, reverse=True))})\\b", 換, 身[1])]
    if len(身) != 2:
        return 身
    價 = f'([A-Za-z]+(?: [a-z]+)?) (?:that (?:is|costs)|costing|worth|at|selling for) \\$({_n}) (?:per|a) ([a-z]+)'
    a = re.fullmatch(f'(?:(?:An?|The) [a-z]+ (?:mixes|blends|combines) )?{價} (?:is mixed|are mixed|is blended|are blended|is combined)? ?(?:with|and) {價}\\.', 身[0])
    b = re.fullmatch(f'(?:There are|(?:He|She|It) uses|(?:An?|The) [a-z]+ uses) ({_n}) ([a-z]+) of (?:the )?first(?: [a-z]+)? and ({_n}) ([a-z]+) of (?:the )?second(?: [a-z]+)?\\.', 身[1])
    if not a or not b or len({_單(x) for x in (a[3], a[6], b[2], b[4])}) != 1:
        return 身
    return [f'{b[1]} {b[2]} of {a[1].lower()} at ${a[2]} per {a[3]} are mixed with {b[3]} {b[4]} of {a[4].lower()} at ${a[5]} per {a[6]}.']

def _只有一份(身: list, 問: str) -> str:
    if len(身) != 1:
        return ''
    s, q = (身[0].rstrip('.'), 問.rstrip('?'))
    式 = f'(?:is|contains) (?P<p>{_n}) ?(?:%|percent) (?P<y>[a-z]+)'
    if (m := re.fullmatch(f'(?:An?|The) (?P<n>{_n})-(?P<u>[a-z]+) (?P<器>[a-z]+)(?: of [a-z]+)? {式}', s)):
        u = m['u']
        if not re.fullmatch(f"How (?:many {u}s? of (?:the )?{m['器']} (?:are|is) (?:pure )?{m['y']}|many {u}s? of (?:pure )?{m['y']} (?:are|is) in the {m['器']}|much (?:pure )?{m['y']} is in the {m['器']})", q):
            return ''
        n, 器 = (m['n'], m['器'])
    elif (m := re.fullmatch(f'(?:An?|The) (?P<器>[a-z]+) {式}', s)) and (k := re.fullmatch(f"How (?:many (?P<u>[a-z]+) of|much) (?:pure )?{m['y']} (?:are|is) (?:there )?in (?P<n>{_n}) (?P<u2>[a-z]+) of (?:(?:the|this|that) )?{m['器']}", q)) and (not k['u'] or k['u'] == k['u2']):
        n, u, 器 = (k['n'], k['u2'], m['器'])
    else:
        return ''
    u = u if u.endswith('s') else u + 's'
    return f"A ring has {n} {u} of {m['p']}% {m['y']}. How many {u} of {m['y']} are in the ring?" if 器 else ''

def 照題(題: str) -> str:
    import unicodedata
    平 = ''.join((c for c in unicodedata.normalize('NFD', 題) if not unicodedata.combining(c))) if re.search('[à-ÿ]', 題) else 題
    平 = re.sub('(?<![\\w.$])(\\d+(?:\\.\\d+)?) dollars (?=(?:per|a|an|each) )', '$\\1 ', 平)
    平 = re.sub('\\b(\\d+(?:\\.\\d+)?)\\s*(?:mL|ml)\\s+of\\b', '\\1 milliliters of', 平)
    平 = re.sub('\\b(\\d+(?:\\.\\d+)?)\\s*L\\s+of\\b', '\\1 liters of', 平)
    return 新 if (新 := _照句型(平)) != 平 else 題

def _照句型(題: str) -> str:
    import 題文正規
    from 比例的說法 import _寫成數字
    if re.search(f'\\d ?(?:%|percent)', 題) and (新 := _只有一份([_寫成數字(x.strip()) for x in 題文正規.切句(題)][:-1], 題文正規.切句(題)[-1].strip())):
        return 新
    if not re.search('\\d', 題) or (not any((_是混(w) for w in re.findall('[A-Za-z]+', 題))) and (not re.search(f'\\b(?:{_混好})\\b', 題))):
        return 題
    句們 = [_寫成數字(x.strip()) for x in 題文正規.切句(題) if x.strip()]
    if not 2 <= len(句們) <= 3 and (not (len(句們) == 1 and ', ' in 句們[0])):
        return 題
    問 = 句們[-1]
    身 = 句們[:-1]
    if (m := re.match('^(?:If|When) ([^?]+), ((?:what|how) .+\\?)$', 問)):
        身, 問 = ([*身, m[1][:1].upper() + m[1][1:] + '.'], m[2][:1].upper() + m[2][1:])
    問 = re.sub('^Find (the .+)\\.$', 'What is \\1?', 問)
    if not 身 or re.search('\\d', re.sub('\\b1 [a-z]+ of\\b', '', 問)):
        return 題
    骨, 份 = ([], [])
    for s in _先說價錢(身):
        x, 們 = _份們(s)
        骨.append(x)
        份 += 們
    骨 = [re.sub('§, §,? and §', '§ and §', x) for x in 骨]
    if not (len(份) == 2 or (len(份) == 3 and {d['種'] for d in 份} in ({'價'}, {'光'}))) or len({_單(d['u']) for d in 份}) != 1 or re.search('\\d', ' '.join(骨)) or (not (_混了(骨) or _看字混了(骨))):
        return 題
    u = max((d['u'] for d in 份), key=len)
    種, y = _問什麼(re.sub('\\b1 (?=[a-z]+ of\\b)', 'one ', 問), u)
    a, b = 份[:2]
    if 種 in ('單價', '總價'):
        if any((d['種'] != '價' for d in 份)):
            return 題
        買 = ' '.join((f"{('Tom' if i == 0 else 'He')} buys {d['n']} {u} for {d['p']} dollars each." for i, d in enumerate(份)))
        return f'{買} ' + (f'What is the average price he paid per {_單(u)}?' if 種 == '單價' else 'How many dollars does he spend in all?')
    if 種 in ('幾成', '裡面多少') and (any((d['種'] == '成' for d in 份)) or (種 == '幾成' and len(份) == 2 and all((d['種'] == '光' for d in 份)))):
        if not y:
            們 = [{_單(w) for w in d['料'].split()} for d in 份]
            y = 'salt' if 們[0] == 們[1] and {d['種'] for d in 份} == {'成'} else ''
            p = [d['p'] for d in 份]
        else:
            p = [_幾成的(d, y) for d in 份]
        if not y or None in p:
            return 題
        y名 = y.split()[-1]
        混 = f"Mix {a['n']} {u} of {p[0]}% {y名} with {b['n']} {u} of {p[1]}% {y名}."
        return f'{混} ' + (f"What {('fraction' if re.search('^What fraction', 問) else 'percentage')} of the mixture is {y名}?" if 種 == '幾成' else f'How many {u} of {y名} are in the mixture?')
    if 種 == '總量':
        料們 = [d['料'] for d in 份]
        if y and any((_單(y.split()[-1]) == _單(x.split()[-1]) and (y == x or ' ' not in y or ' ' not in x) for x in 料們)) or (any((d['種'] == '成' for d in 份)) and y):
            return 題
        名 = y.split()[-1] if y and (not re.search(f'\\b(?:{_混好})\\b', y)) else 'sand'
        return f"Tom has {a['n']} {u} of {名}. " + ' '.join((f"He gets {d['n']} more {u} of {名}." for d in 份[1:])) + f' How many {u} of {名} does he have?'
    return 題
if __name__ == '__main__':
    import sys
    for q in sys.argv[1:]:
        print(照題(q))
