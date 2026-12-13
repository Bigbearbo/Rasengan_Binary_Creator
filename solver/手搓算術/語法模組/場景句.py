# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_NUM = '(\\d+(?:\\.\\d+)?)'
_數詞 = '(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|dozens?|half|halves|third|thirds|quarter|quarters|fourth|fourths|fifth|fifths|twice|thrice|double|triple|single|pair|couple)'
_份量 = '(?:rest|remaining|remainder|left|each|every|per|more|less|fewer|times|all|both|same|as many|as much|percent|total|some|none|nothing|empty|full|only|another|extra|whole|entire|average|twice|half|most|least|several|few|many|much)'
_ADJ = '(?:[a-z$\\d.-]+ ){0,2}?'
_減 = 'spent|spends|spend|paid|pays|pay|gave away|gives away|lost|loses|ate|eats|used|uses|donated|donates|threw away|throws away'
_加 = 'got|gets|received|receives|found|finds|earned|earns|won|wins|collected|collects|picked|picks|caught|catches|gained|gains|saved|saves'
_PRON = {'he', 'she'}
價格並列強制 = None

def 價格並列開():
    if 價格並列強制 is not None:
        return 價格並列強制
    try:
        import sys as _s
        _s.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get('價格並列_開', 0)))
    except Exception:
        return False
_錢詞 = re.compile('(?i)^(?:dollars?|cents?|bucks?|euros?|pounds?|money|pennies|penny|nickels?|dimes?|quarters?)$')

def _存不明(t, q, x):
    import os
    if os.environ.get('英文讀解_六六', '1') == '0' or os.environ.get('英文讀解_六六_存', '1') == '0':
        return False
    if not x or _錢詞.match(x):
        return False
    i = q.find(t)
    前 = q[:i] if i > 0 else ''
    頭 = re.escape(x[:-1] if x.lower().endswith('s') and len(x) > 3 else x)
    return bool(re.search('(?i)\\b\\d+(?:\\.\\d+)? (?:[a-z]+ ){0,2}' + 頭, 前))

def _單(w):
    import 逐句多路 as M
    return M._sing(w)

def _數個數(s):
    return len(re.findall('\\d+(?:\\.\\d+)?', s)) + len(re.findall('\\b' + _數詞 + '\\b', s, re.I))

def _物(m_num, m_x):
    return ('usd', m_num) if m_x is None else (_單(m_x), m_num)

def _像人名(w, q):
    return bool(re.search('[a-z,;] ' + re.escape(w) + '\\b', q) or re.search('\\b' + re.escape(w) + "'s\\b", q))

def _主詞(w, q, 主體):
    if w.lower() in _PRON:
        return 主體
    if re.fullmatch('[A-Z][a-z]+', w) and len(re.findall('\\b' + w + '\\b', q)) >= 1:
        return w.lower()
    return None
_買動 = {'buys': 'buy', 'bought': 'buy', 'purchases': 'buy', 'purchased': 'buy', 'orders': 'buy', 'ordered': 'buy'}

def _品(w):
    ws = w.lower().split()
    if 'of' in ws:
        k = ws.index('of')
        ws[k - 1] = _單(ws[k - 1])
    else:
        ws[-1] = _單(ws[-1])
    return ' '.join(ws)

def _買取句(t, q, 主體):
    try:
        import 並列攤平 as B
        if not B.開():
            return None
    except Exception:
        return None
    _詞 = {'two': '2', 'three': '3', 'four': '4', 'five': '5', 'six': '6', 'seven': '7', 'eight': '8', 'nine': '9', 'ten': '10', 'eleven': '11', 'twelve': '12', 'one': '1'}
    t = re.sub('\\b(' + '|'.join(_詞) + ')\\b', lambda mm: _詞[mm.group(1)], t, flags=re.I) if re.match('[A-Z][a-z]+ \\w+ \\w+', t) else t
    m = re.fullmatch('([A-Z][a-z]+(?: [A-Z][a-z]+)?|He|She) (buys|bought|purchases|purchased|orders|ordered) (\\d+(?:\\.\\d+)?) ([a-z]+(?: of [a-z]+(?: [a-z]+)?|(?: [a-z]+)?)?)(?: (?:for|at) (?:\\$(\\d+(?:\\.\\d+)?)|(\\d+) ([a-z]+))(?: (each|apiece|a [a-z]+|per [a-z]+))?)?', t)
    if not m:
        m2 = re.fullmatch('([A-Z][a-z]+(?: [A-Z][a-z]+)?|He|She) (buys|bought) (a|an) ([a-z]+(?: [a-z]+)?)(?: (?:for|at) \\$(\\d+(?:\\.\\d+)?))?', t)
        if not m2:
            return None
        who0, v, _a, x, p = m2.groups()
        who = _主詞(who0.split()[0], q, 主體) if ' ' not in who0 else who0.lower()
        if not who or re.fullmatch(_份量, x.split()[0], re.I):
            return None
        out = [f'{_買動[v]}({who}, {_品(x)}, 1, ?)']
        if p:
            out.append(f'price({_品(x)}, {p})')
        return out
    who0, v, a, x, dol, mnum, unit, per = m.groups()
    who = _主詞(who0, q, 主體) if ' ' not in who0 else who0.lower()
    if not who or re.fullmatch(_份量, x.split()[0], re.I) or re.fullmatch(_數詞, x.split()[0], re.I):
        return None
    xx = _品(x)
    out = [f'{_買動[v]}({who}, {xx}, {a}, ?)']
    if mnum:
        try:
            import 標準句規則 as SR
            d2 = SR.幣值(mnum, unit) if SR.開('幣值') else None
        except Exception:
            d2 = None
        if d2 is None:
            return None
        dol = d2
    if dol:
        if per is None and a != '1':
            return None
        if per and per.startswith(('a ', 'per ')):
            pu = per.split(' ', 1)[1]
            out.append(f'price({xx}, {dol}, {_單(pu)})')
        else:
            out.append(f'price({xx}, {dol})')
    return out

def 讀(s, q, 主體=None):
    s = s.strip()
    if not s or s.endswith('?'):
        return None
    t = s.rstrip('.!').strip()
    n = _數個數(t)
    if n == 0:
        if re.search('\\b' + _份量 + '\\b', t, re.I) or '%' in t or '$' in t:
            return None
        return []
    m = re.fullmatch('(?:A|An|Each|Every|One) ' + _ADJ + '([a-z]+) (?:has|contains|holds|includes|comes with) ' + _NUM + ' ([a-z]+) (?:with|of) ' + _NUM + ' ([a-z]+) (?:each|apiece|in each)', t)
    if m:
        y, a, z, b, x = m.groups()
        return [f'rate(-, {_單(z)}, {a}, {_單(y)})', f'rate(-, {_單(x)}, {b}, {_單(z)})']
    m = re.fullmatch('There (?:is|are|was|were) ' + _NUM + ' ([a-z]+) of ' + _NUM + ' ([a-z]+) (?:each|apiece)', t, re.I)
    if m:
        a, y, b, x = m.groups()
        return [f'have(-, {_單(y)}, {a}, -)', f'rate(-, {_單(x)}, {b}, {_單(y)})']
    m = 價格並列開() and re.fullmatch('(?:The |the )?([a-z]+|[A-Z][a-z]+) (?:consists of|is made up of|includes|has|have) ' + _NUM + ' ([a-z]+),? and ' + _NUM + ' ([a-z]+)', t)
    if m:
        who, a, x, b, y = m.groups()
        who = _主詞(who, q, 主體) if who[0].isupper() else who
        _人 = {'children': 'child', 'kids': 'kid', 'adults': 'adult', 'people': 'person', 'men': 'man', 'women': 'woman'}
        if who and (not (re.fullmatch(_份量, x, re.I) or re.fullmatch(_份量, y, re.I))):
            return [f'have({who}, {_人.get(x, _單(x))}, {a}, start)', f'have({who}, {_人.get(y, _單(y))}, {b}, start)']
        return None
    m = 價格並列開() and re.fullmatch('([A-Z][a-z]+|He|She|he|she) (?:buys|bought|purchases|purchased) ' + _NUM + ' ([a-z]+)(?:,? and ' + _NUM + ' ([a-z]+))?', t)
    if m:
        who = _主詞(m.group(1), q, 主體)
        xs = [(m.group(2), m.group(3))] + ([(m.group(4), m.group(5))] if m.group(4) else [])
        if not who or any((re.fullmatch(_份量, x, re.I) for _, x in xs)) or (len(xs) == 2 and _單(xs[0][1]) == _單(xs[1][1])):
            return None
        return [f'buy({who}, {_單(x)}, {a}, ?)' for a, x in xs]
    if n != 1:
        return None
    m = re.fullmatch('(?:Each|Every|A|An|One) ' + _ADJ + '([a-z]+) (?:has|contains|holds|includes|comes with) ' + _NUM + ' ([a-z]+)(?: (?:each|apiece|inside|in it))?', t)
    if m:
        y, a, x = m.groups()
        return [f'rate(-, {_單(x)}, {a}, {_單(y)})']
    m = re.fullmatch('The ' + _ADJ + '([a-z]+s) (?:contain|hold|include|have) ' + _NUM + ' ([a-z]+)(?: each)?', t)
    if m:
        y, a, x = m.groups()
        return [f'rate(-, {_單(x)}, {a}, {_單(y)})']
    m = re.fullmatch('There (?:is|are|was|were) (?:a total of )?' + _NUM + " ([a-z]+)(?: in total| in all| altogether)?(?: (?:in|at|on|inside) (?:the |a |an |his |her |their )?[a-z' ]+)?", t, re.I)
    if m:
        a, x = m.groups()
        return [f'have(-, {_單(x)}, {a}, -)']
    m = 價格並列開() and re.fullmatch('(?:(?:The|the|A|An|Each|Every|One) )?(?:([a-z]+) )?([A-Za-z][a-z]+) (?:costs?|is|are|was|were|sells? for|is priced at|are priced at) \\$' + _NUM + '(?: (?:each|apiece|a piece|per ([a-z]+)|for admission|for entry|for entrance|for each one))?', t)
    if not m and 價格並列開():
        m2 = re.fullmatch('(?:The |the )?([a-z]+) (?:for|of) ([a-z]+) (?:costs?|is|are|was|were) \\$' + _NUM + '(?: (?:each|apiece|a piece|for admission|for entry))?', t)
        if m2:
            x, y, a = m2.groups()
            if re.fullmatch(_份量, y, re.I) or re.fullmatch(_數詞, y, re.I):
                return None
            yy = {'children': 'child', 'kids': 'kid', 'adults': 'adult', 'students': 'student', 'seniors': 'senior'}.get(y, _單(y))
            u = _單(x)
            return [f'price({yy} {u}, {a}, {u})']
    if m:
        adj, x, a, per = m.groups()
        if adj and (re.fullmatch(_數詞, adj, re.I) or re.fullmatch(_份量, adj, re.I) or adj in ('of', 'for', 'and', 'his', 'her', 'their')):
            return None
        if re.fullmatch(_份量, x, re.I) or (x[0].isupper() and (not (t.startswith(x + ' ') and x.lower().endswith('s') and (not _像人名(x, q))))):
            return None
        u = _單(x.lower())
        if per and _單(per) != u:
            return None
        return [f"price({(adj + ' ' + u if adj else u)}, {a}, {u})"]
    m = re.fullmatch('([A-Z][a-z]+|He|She|he|she) (began|started) with (?:\\$' + _NUM + '|' + _NUM + ' ([a-z]+))', t)
    if m:
        who = _主詞(m.group(1), q, 主體)
        if who:
            u, a = ('usd', m.group(3)) if m.group(3) else (_單(m.group(5)), m.group(4))
            return [f'have({who}, {u}, {a}, start)']
        return None
    m = re.fullmatch('([A-Z][a-z]+|He|She|he|she) (' + _減 + '|' + _加 + ') (?:\\$' + _NUM + '|' + _NUM + " ([a-z]+))((?: (?:on|for|to|at|in|from|during|while|with|of|by) [a-z' ]+)?)", t)
    if m:
        who = _主詞(m.group(1), q, 主體)
        if not who:
            return None
        if m.group(3):
            u, a = ('usd', m.group(3))
        else:
            u, a = (_單(m.group(5)), m.group(4))
            if re.search('\\b(for|on)\\b', m.group(6) or '') and m.group(2) not in ('caught', 'catches', 'picked', 'picks', 'collected', 'collects', 'found', 'finds'):
                return None
        if m.group(2) in ('saved', 'saves') and u != 'usd' and _存不明(t, q, m.group(5)):
            return None
        sgn = '-' if re.fullmatch(_減, m.group(2)) else ''
        return [f'change({who}, {u}, {sgn}{a}, -)']
    return None
