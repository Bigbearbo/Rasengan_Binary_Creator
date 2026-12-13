# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
from fractions import Fraction as F

def 開():
    return os.environ.get('思考迴圈_分數積木', '1') not in ('0', 'false', 'False')
_基 = {'one': 1, 'a': 1, 'an': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11}
_分母 = {'half': 2, 'halves': 2, 'third': 3, 'thirds': 3, 'quarter': 4, 'quarters': 4, 'fourth': 4, 'fourths': 4, 'fifth': 5, 'fifths': 5, 'sixth': 6, 'sixths': 6, 'seventh': 7, 'sevenths': 7, 'eighth': 8, 'eighths': 8, 'ninth': 9, 'ninths': 9, 'tenth': 10, 'tenths': 10, 'twelfth': 12, 'twelfths': 12}
_整詞 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12}
_單位 = '(?:liters?|litres?|milliliters?|meters?|centimeters?|kilometers?|kilograms?|grams?|cups?|pints?|quarts?|gallons?|miles?|feet|foot|inches|inch|yards?|pounds?|ounces?|hours?|teaspoons?|tablespoons?)'
_出動 = re.compile('\\b(?:poured out|pours out|(?:poured|pours) [^.;]{0,40}?(?:into|onto) (?:a|another|his|her|their) (?:cup|glass|bowl|bottle|mug|pot|vase|pitcher|jar|pan)|uses?|used|drank|drinks|ate|eats|gave|gives|cut off|cuts off|spilled|spills|removed?|removes|took|takes|sold|sells|lost|loses|leaked|leaks|drained|drains|served|serves|evaporated|threw away|throws away|gave away)\\b', re.I)
_入動 = re.compile('\\b(?:added|adds|poured in|pours in|more|another|filled|fills|bought|buys|got|gets|received|receives|collected)\\b', re.I)
_不規則 = {'drank': 'drink', 'drinks': 'drink', 'ate': 'eat', 'eats': 'eat', 'gave': 'give', 'gives': 'give', 'took': 'take', 'takes': 'take', 'sold': 'sell', 'sells': 'sell', 'lost': 'lose', 'loses': 'lose', 'threw': 'throw', 'throws': 'throw', 'used': 'use', 'uses': 'use', 'served': 'serve', 'serves': 'serve', 'removed': 'remove', 'removes': 'remove'}

def _原(w):
    w = w.lower().split()[0]
    if w in _不規則:
        return _不規則[w]
    for suf in ('ed', 'es', 's'):
        if w.endswith(suf) and len(w) > len(suf) + 2:
            b = w[:-len(suf)]
            return b[:-1] if suf == 'ed' and len(b) > 2 and (b[-1] == b[-2]) else b
    return w

def 問動(問):
    m = re.search('\\b(?:did|does|do|will|has|have|had)\\s+(?:[A-Z]?[a-z]+\\s+){1,3}?(drink|eat|use|pour|give|take|sell|spill|cut|lose|serve|remove|drain|leak|throw)\\b', 問, re.I)
    return m.group(1).lower() if m else None

def 分數正規(q):
    說 = []

    def 換(m):
        n = _基.get(m.group(1).lower())
        d = _分母.get(m.group(2).lower())
        if not n or not d or (n > 1 and (not m.group(2).lower().endswith('s')) and (d != 2)):
            return m.group(0)
        說.append(m.group(0))
        return f'{n}/{d}'
    q = re.sub('\\b(one|a|an|two|three|four|five|six|seven|eight|nine|ten|eleven)[ -](halves|half|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?|twelfths?)\\b', 換, q, flags=re.I)

    def 半(m):
        說.append(m.group(0))
        return '1/2 of '
    q = re.sub('\\bhalf (?:of )?(?=the\\b|its\\b|his\\b|her\\b|their\\b|this\\b|that\\b)', 半, q, flags=re.I)
    return (q, 說)

def _切(q):
    q = re.sub('\\b(Mr|Mrs|Ms|Dr|St|Jr)\\.\\s+', '\\1 ', q.strip())
    m = re.search('([^.!?]*\\?)\\s*$', q)
    return (q, '') if not m else (q[:m.start()].strip(), m.group(1).strip())

def _句(本, pos):
    界 = [0] + [m.end() for m in re.finditer('[.!;]\\s+', 本)] + [len(本)]
    for a, b in zip(界, 界[1:]):
        if a <= pos < b:
            return (a, b, 本[a:b])
    return (0, len(本), 本)

def _單一(u):
    u = u.lower()
    if u in ('feet', 'foot'):
        return 'foot'
    if u in ('inches', 'inch'):
        return 'inch'
    return u[:-1] if u.endswith('s') else u

def _名一(w):
    w = w.lower()
    return w[:-2] if w.endswith(('ches', 'shes', 'xes')) else w[:-1] if w.endswith('s') and (not w.endswith('ss')) else w

def _讀(本):
    out = []
    for m in re.finditer('(?<![\\w/])(\\d+)/(\\d+)(?![\\w/])', 本):
        v = F(int(m.group(1)), int(m.group(2)))
        後 = 本[m.end():m.end() + 60]
        mu = re.match('\\s+(?:of\\s+(?:a|an|one)\\s+)?(' + _單位 + ')\\b', 後, re.I)
        if mu:
            out.append((m.start(), v, '量', _單一(mu.group(1))))
            continue
        mp = re.match("\\s+of\\s+(?:all\\s+)?(?:the|its|his|her|their|a|an|this|that|these|those|the same|the whole|the entire|its full|the full)\\s+(?:(?:same|whole|entire|full|equal-sized|equal)\\s+)?((?:[a-z'-]+\\s+){0,2}?[a-z-]+)(?=\\s*(?:[,.;?!]|\\b(?:is|are|was|were|in|on|at|by|without|and|to|that|for|with)\\b|$))", 後, re.I)
        if mp:
            out.append((m.start(), v, '部', _名一(mp.group(1).split()[-1])))
            continue
        return None
    遮 = re.sub('\\d+/\\d+', lambda m: '#' * len(m.group(0)), 本)
    for m in re.finditer('(?<![\\w#])(\\d+)(?![\\w#/])|\\b(' + '|'.join(_整詞) + ')\\b', 遮, re.I):
        v = F(int(m.group(1))) if m.group(1) else F(_整詞[m.group(2).lower()])
        mn = re.match('\\s+(?:(?:[a-z-]+)\\s+){0,2}?([a-z-]+?)(?=\\s*(?:[,.;?!]|\\b(?:of|in|on|at|were|was|are|is|and|for|to|that|with)\\b|$))', 本[m.end():m.end() + 50], re.I)
        out.append((m.start(), v, '整', _名一(mn.group(1)) if mn else ''))
    return sorted(out)

def _數字串(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'

def 求(q):
    if not 開():
        return None
    q2, 說 = 分數正規(q)
    本, 問 = _切(q2)
    if not 問 or re.search('%|\\bpercent\\b|\\$|\\bdollars?\\b', q2, re.I):
        return None
    if re.search('\\d', 問):
        return None
    if re.search('\\b(?:half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?|twice|double|triple|times)\\b', 本, re.I) or re.search("\\d+/\\d+\\s+of\\s+(?:all\\s+)?(?:the|its|his|her|their|what)\\s+(?:remaining|rest|leftover|left|others?)\\b|\\bwhat(?:'s| is| was) left\\b", 本, re.I):
        return None
    數 = _讀(本)
    if not 數:
        return None
    量 = [x for x in 數 if x[2] == '量']
    部 = [x for x in 數 if x[2] == '部']
    整 = [x for x in 數 if x[2] == '整']
    問剩 = bool(re.search('\\b(?:left|remain\\w*|still|rest|not|unpainted|uncleaned|empty|unused)\\b', 問, re.I))
    問合 = bool(re.search('\\b(?:in all|altogether|in total|total|together|combined|that day|by the end|so far)\\b', 問, re.I))
    if 量 and (not 部) and (not 整) and (len(量) >= 2):
        if len({x[3] for x in 量}) != 1:
            return None
        u = 量[0][3]
        if not re.search('\\b(?:how many|how much)\\b', 問, re.I):
            return None
        段們 = []
        for i, x in enumerate(量):
            a, b, s = _句(本, x[0])
            起 = max(a, 量[i - 1][0] + 1) if i else a
            迄 = min(b, 量[i + 1][0]) if i + 1 < len(量) else b
            段們.append(本[起:迄])
        if 問剩 and (not 問合):
            for 段 in 段們[1:]:
                if not _出動.search(段) or _入動.search(段):
                    return None
            v = 量[0][1] - sum((x[1] for x in 量[1:]))
            if v <= 0:
                return None
            步 = [f'Start with {_數字串(量[0][1])} {u}.', f"Take away {' + '.join((_數字串(x[1]) for x in 量[1:]))}: {_數字串(量[0][1])} − {' − '.join((_數字串(x[1]) for x in 量[1:]))} = {_數字串(v)} {u}."]
            return {'答': v, '步': 步, '工具': ['分數讀數', '剩＝全體－部分（分數）']}
        if 問合 and (not 問剩):
            首出 = bool(_出動.search(段們[0]))
            if any((bool(_出動.search(s)) != 首出 and _出動.search(s) for s in 段們[1:])) or any((_入動.search(s) and 首出 for s in 段們[1:])):
                return None
            動們 = {_原(m.group(0)) for s in 段們 for m in _出動.finditer(s)}
            if len(動們) > 1 or (動們 and 問動(問) and (問動(問) != next(iter(動們)))):
                return None
            v = sum((x[1] for x in 量))
            return {'答': v, '步': [f"Together {' + '.join((_數字串(x[1]) for x in 量))} = {_數字串(v)} {u}."], '工具': ['分數讀數', '合計（分數）']}
        return None
    if len(量) == 1 and len(部) == 1 and (not 整) and (部[0][0] > 量[0][0]):
        a, b, s量 = _句(本, 量[0][0])
        if not re.search('\\b' + re.escape(部[0][3]) + 's?\\b', s量, re.I):
            return None
        u = 量[0][3]
        if not re.search('\\b(?:how many|how much)\\b', 問, re.I) or not re.search('\\b' + re.escape(u) + 's?\\b', 問, re.I):
            return None
        _, _, s部 = _句(本, 部[0][0])
        if 問剩:
            if not _出動.search(s部):
                return None
            v = 量[0][1] * (1 - 部[0][1])
            步 = [f'{_數字串(部[0][1])} of {_數字串(量[0][1])} {u} is used, so 1 − {_數字串(部[0][1])} = {_數字串(1 - 部[0][1])} is left: {_數字串(量[0][1])} × {_數字串(1 - 部[0][1])} = {_數字串(v)} {u}.']
        else:
            動 = _出動.search(s部)
            if 動 and (not re.search('\\b' + re.escape(動.group(0).split()[0][:3]), 問, re.I)):
                return None
            v = 量[0][1] * 部[0][1]
            步 = [f'{_數字串(部[0][1])} of {_數字串(量[0][1])} {u} is {_數字串(量[0][1])} × {_數字串(部[0][1])} = {_數字串(v)} {u}.']
        return {'答': v, '步': 步, '工具': ['分數讀數', '部分＝分數×基準']}
    if len(部) >= 2 and (not 量) and (not 整):
        if len({x[3] for x in 部}) != 1 or not re.search('\\bwhat fraction\\b', 問, re.I):
            return None
        反 = [bool(re.search('\\b(?:leaked|leaks|drained|drains|removed?|removes|poured out|spilled|evaporated|erased|took out|lost)\\b', _句(本, x[0])[2], re.I)) for x in 部]
        if any(反):
            return None
        合 = sum((x[1] for x in 部))
        if 合 > 1:
            return None
        if 問剩:
            v = 1 - 合
            步 = [f"Parts of the same whole: {' + '.join((_數字串(x[1]) for x in 部))} = {_數字串(合)}.", f'Left: 1 − {_數字串(合)} = {_數字串(v)}.']
        else:
            v = 合
            步 = [f"Parts of the same whole add up: {' + '.join((_數字串(x[1]) for x in 部))} = {_數字串(v)}."]
        if v <= 0:
            return None
        return {'答': v, '步': 步, '工具': ['分數讀數', '組成（部分合計）']}
    if len(整) == 1 and len(部) == 1 and (not 量) and (整[0][0] < 部[0][0]):
        N, f = (整[0][1], 部[0][1])
        if 整[0][3] != 部[0][3] or not re.search('\\bhow many\\b', 問, re.I) or re.search('\\bwhat fraction\\b', 問, re.I):
            return None
        if not re.search('\\b' + re.escape(部[0][3]) + 's?\\b', 問, re.I):
            return None
        a, b, s部 = _句(本, 部[0][0])
        尾 = re.sub('^.*?\\d+/\\d+\\s+of\\s+(?:all\\s+)?\\S+\\s+\\S+\\s*', '', s部).strip(' .')
        if not 尾:
            return None
        尾詞 = [w for w in re.findall('[a-z]+', 尾.lower()) if w not in ('are', 'is', 'were', 'was', 'the', 'a', 'an')]
        if not 尾詞 or not all((re.search('\\b' + w, 問, re.I) for w in 尾詞[:2])):
            return None
        部分 = N * f
        if 部分.denominator != 1:
            return None
        if re.search('\\b(?:not|left|rest|remain\\w*|other)\\b', 問, re.I):
            v = N - 部分
            步 = [f'{_數字串(f)} of {_數字串(N)} is {_數字串(N)} × {_數字串(f)} = {_數字串(部分)}.', f'The others: {_數字串(N)} − {_數字串(部分)} = {_數字串(v)}.']
        else:
            v = 部分
            步 = [f'{_數字串(f)} of {_數字串(N)} is {_數字串(N)} ÷ {f.denominator} × {f.numerator} = {_數字串(v)}.']
        return {'答': v, '步': 步, '工具': ['分數讀數', '部分＝分數×基準']}
    if len(整) == 2 and (not 量) and (not 部) and re.search('\\bwhat fraction\\b', 問, re.I):
        m = re.search('\\b(?:cut|cuts|divided|divides|split|splits|sliced|slices)\\s+(?:[a-z]+\\s+){0,3}?into\\s+(\\d+|' + '|'.join(_整詞) + ')\\s+(?:equal(?:-sized)?\\s+)?([a-z]+)', 本, re.I)
        if not m:
            return None
        N = F(int(m.group(1))) if m.group(1).isdigit() else F(_整詞[m.group(1).lower()])
        K = [x for x in 整 if x[0] != m.start(1)]
        if len(K) != 1 or K[0][3] != _名一(m.group(2)) or (not 0 < K[0][1] < N):
            return None
        _, _, sK = _句(本, K[0][0])
        if not _出動.search(sK) or _入動.search(sK):
            return None
        if 問剩:
            v = (N - K[0][1]) / N
            步 = [f'{_數字串(N)} equal {m.group(2)} make the whole; {_數字串(K[0][1])} were taken, so {_數字串(N)} − {_數字串(K[0][1])} = {_數字串(N - K[0][1])} are left.', f'Fraction left: {_數字串(N - K[0][1])}/{_數字串(N)} = {_數字串(v)}.']
        else:
            動 = _出動.search(sK).group(0).split()[0][:4]
            if not re.search('\\b' + re.escape(動), 問, re.I):
                return None
            v = K[0][1] / N
            步 = [f'{_數字串(K[0][1])} of {_數字串(N)} equal {m.group(2)}: {_數字串(K[0][1])}/{_數字串(N)} = {_數字串(v)}.']
        return {'答': v, '步': 步, '工具': ['分數讀數', '等分計數']}
    return None
if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    print(求(' '.join(sys.argv[1:])))
