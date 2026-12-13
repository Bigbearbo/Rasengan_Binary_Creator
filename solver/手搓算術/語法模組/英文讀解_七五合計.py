# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
from fractions import Fraction
_數 = '\\d[\\d,]*(?:\\.\\d+)?'
_合計們 = [re.compile('(?i)\\b(?:a|the)\\s+(?:combined\\s+|grand\\s+)?total\\s+of\\s+\\$?(?P<n>' + _數 + ')'), re.compile('(?i)\\btotal\\b[^.?!;]*?\\b(?:is|was|were|are|came to|comes to|equals?|amounted to)\\s+\\$?(?P<n>' + _數 + ')')]
_度量 = {'ton', 'mile', 'pound', 'kilogram', 'kg', 'gram', 'gallon', 'liter', 'litre', 'hour', 'minute', 'meter', 'metre', 'foot', 'feet', 'inch', 'yard', 'ounce', 'kilometer', 'km', 'cup', 'dollar', 'year', 'age'}
_關係詞 = re.compile('(?i)\\b(?:same|equal|as many|as much|twice|thrice|half|times|more|less|fewer|older|younger|longer|shorter)\\b')
_虛主 = {'there', 'they', 'the', 'a', 'an', 'it', 'he', 'she', 'we', 'on', 'in', 'during', 'last', 'this'}

def 開():
    return os.environ.get('英文讀解_七五合計', '1') != '0' and '--不要讀解_七五合計' not in sys.argv

def 適用(q):
    return bool(re.search('(?i)\\btotal\\b', q))

def _原形(w):
    import 共用前處理 as 共
    return 共.原形(w.lower())

def _單(w):
    w = w.lower()
    return 'foot' if w == 'feet' else _原形(w)

def _句(q):
    t = re.sub('\\s+', ' ', q.strip())
    return [s for s in _句成.切句(t, '舊前瞻大寫') if s]

def _過去(動, 身):
    for w in re.findall('[a-z]+', ' '.join(身)):
        if w != 動 and _原形(w) == 動:
            return w
    return 動 + ('d' if 動.endswith('e') else 'ed')

def _拆並列(cond):
    片 = re.split(',\\s*(?:and\\s+)?|\\s+and\\s+(?=[A-Z])', cond)
    m0 = re.match('^(?P<主>.+?)\\s+(?P<動>is|was|are|were|has|had|have|ran|received|sold|bought|got|earned|scored)\\b', 片[0])
    if not m0:
        return [cond.rstrip('.') + '.']
    動 = m0.group('動')
    out = []
    for s in 片:
        s = s.strip()
        if not s:
            continue
        if not re.search('\\b(?:is|was|are|were|has|had|have|' + 動 + ')\\b|\\b[a-z]+(?:ed)\\b', s):
            m = re.match("^(?P<主>(?:[A-Z][a-z]+(?:'s|’s)\\s+[a-z]+|[A-Z][a-z]+|[Tt]he\\s+[a-z]+))\\s+(?P<餘>(?:\\d|[a-z]).*)$", s)
            if m and (not re.match('^' + 動 + '\\b', m.group('餘'))):
                s = f"{m.group('主')} {動} {m.group('餘')}"
        out.append(s[0].upper() + s[1:].rstrip('.') + '.')
    return out

def _問份(問, 身):
    m = re.match('(?i)^how old (?:is|was) (?P<p>.+?)(?: now)?\\?$', 問)
    if m:
        P = m.group('p')
        return ('age', f'{P} is {{V}} years old.', ['What is their total age?', 'What is the sum of their ages?'], P)
    m = re.match('(?i)^how many (?P<x>[a-z]+(?: of [a-z]+)?) (?:did|does|do) (?P<p>.+?) (?P<v>[a-z]+)(?P<r>(?: (?:on|in|during|last|this|for|at) [^?]*)?)\\?$', 問)
    if m:
        P, X, 動 = (m.group('p'), m.group('x'), m.group('v'))
        if P.lower() in _虛主:
            return None
        過 = _過去(動, 身)
        return (X, f"{P} {過} {{V}} {X}{m.group('r')}.", [f'How many {X} were there in total?', f'How many {X} did they {動} in total?'], P)
    m = re.match('(?i)^how many (?P<x>[a-z]+(?: of [a-z]+)?) (?:were|was) there(?P<r> [^?]*)?\\?$', 問)
    if m:
        X, r = (m.group('x'), m.group('r') or '')
        if not r.strip():
            return None
        return (X, f'There were {{V}} {X}{r}.', [f'How many {X} were there in total?'], r.strip())
    m = re.match('(?i)^how many (?P<x>[a-z]+(?: of [a-z]+)?) (?:were|was) (?P<v>[a-z]+ed|sold|made|bought|built|grown|eaten|given|taken)(?P<r> [^?]*)\\?$', 問)
    if m:
        X, r = (m.group('x'), m.group('r'))
        return (X, f"There were {{V}} {X} {m.group('v')}{r}.", [f'How many {X} were there in total?'], r.strip())
    return None

def 改寫(q):
    句 = _句(q)
    if len(句) < 2 or not 句[-1].endswith('?'):
        return None
    問, 身 = (句[-1], 句[:-1])
    mi = re.match('(?i)^if (?P<c>.+?),\\s*(?P<q>(?:how|what)\\b[^?]*\\?)$', 問)
    if mi:
        問 = mi.group('q')[0].upper() + mi.group('q')[1:]
        身 = 身 + _拆並列(mi.group('c'))
    總們 = []
    for i, s in enumerate(身):
        for pat in _合計們:
            m = pat.search(s)
            if m:
                總們.append((i, m))
                break
    if len(總們) != 1:
        return None
    i, m = 總們[0]
    T = Fraction(m.group('n').replace(',', ''))
    總句 = 身[i]
    他數 = [n for n in re.findall('(?<![\\d.])' + _數, 總句) if n != m.group('n')]
    if any(('.' in n or Fraction(n.replace(',', '')) > 12 for n in 他數)):
        return None
    if re.search('\\$\\s*' + _數, 總句) and (not re.search('\\$\\s*' + re.escape(m.group('n')), 總句)):
        return None
    身 = 身[:i] + 身[i + 1:]
    份 = _問份(問, 身)
    if not 份:
        return None
    X, 事實, 合問們, P = 份
    主 = _單(X.split()[0]) if X != 'age' else 'age'
    總詞 = {_單(w) for w in re.findall('[A-Za-z]+', 總句)}
    if 主 not in 總詞 and (not (X == 'age' and 'age' in 總詞)):
        return None
    Pp = re.escape(P) + "(?!['’]s\\b)"
    if any((re.search('(?i)\\b' + Pp + '\\b[^.?!]*\\d', s) or re.search('(?i)\\d[^.?!]*\\b' + Pp + '\\b', s) for s in 身)):
        return None
    新身 = []
    for s in 身:
        ms = re.match('^(?P<名們>[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+) (?:all |each |both )?(?P<v>[a-z]+) the same (?:distance|amount|number(?: of [a-z]+)?)\\b[^.?!]*\\.$', s)
        if ms:
            名們 = re.split(',\\s*(?:and\\s+)?|\\s+and\\s+', ms.group('名們'))
            if P not in 名們:
                return None
            新身 += [f"{n} {ms.group('v')} {{V}} {X}." for n in 名們 if n != P]
            continue
        新身.append(s)
    for s in 新身:
        if '{V}' not in s and (not re.search('\\d', s)) and _關係詞.search(s):
            return None
    if not any((re.search('\\d', s) for s in 新身)):
        return None
    _字數 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12}
    mk = re.search('(?i)\\b(?P<k>\\d+|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve) (?!(?:' + re.escape(X.split()[0]) + ')\\b)[a-z]+s\\b', 總句)
    if mk:
        K = int(_字數.get(mk.group('k').lower(), mk.group('k')) if not mk.group('k').isdigit() else mk.group('k'))
        份 = sum((len(re.findall('\\{V\\}|\\d+ \\d+/\\d+|\\d+/\\d+|\\d+(?:\\.\\d+)?', s)) for s in 新身 + [事實]))
        if 份 != K:
            return None
    可數 = 主 not in _度量
    樣們 = [' '.join(新身 + [事實, 合問]) for 合問 in 合問們]
    精身 = [s for s in 新身 if re.search('\\d|\\{V\\}', s)]
    if len(精身) < len(新身):
        樣們 += [' '.join(精身 + [事實, 合問]) for 合問 in 合問們]
    return (樣們, T, 可數, f'合計句「{總句}」→ T＝{T}；所求那一份 {P} 代未知量')
中 = []

def 解(q, 前推解):
    if 中 or not 開():
        return None
    中.append(1)
    try:
        return _解(q, 前推解)
    except Exception:
        return None
    finally:
        中.pop()

def _解(q, 前推解):
    x = 改寫(q)
    if not x:
        return None
    樣們, T, 可數, 說 = x
    已 = set(re.findall('\\d+', q))
    代 = [v for v in (7, 11, 13, 17, 19, 23, 29, 31) if str(v) not in 已][:3]
    for 樣 in 樣們:
        點 = []
        for v in 代:
            r = 前推解(樣.replace('{V}', str(v)))
            if not r or r.get('status') != 'ok':
                break
            點.append((v, Fraction(str(r.get('value')))))
        if len(點) < 3:
            continue
        (x0, y0), (x1, y1), (x2, y2) = 點
        k = (y1 - y0) / (x1 - x0)
        if k <= 0 or y2 != y0 + k * (x2 - x0):
            continue
        ans = x0 + (T - y0) / k
        if ans <= 0 or (可數 and ans.denominator != 1):
            return None
        值 = int(ans) if ans.denominator == 1 else float(ans)
        return {'status': 'ok', '路由': '英文讀解', 'value': 值, '推測': False, '拒因': '', '過程': [f'讀英文七五 合計反求：{說}', f'前推題：{樣}', f'代入 {[(a, str(b)) for a, b in 點]} → 斜率 {k} → 合計 {T} 時 所求＝{值}']}
    return None
if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import 英文讀解 as Y
    print(改寫(sys.argv[1]))
    print(解(sys.argv[1], Y.解))
