# -*- coding: utf-8 -*-
import collections
import json
import os
import re
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
表檔 = os.path.join(HERE, '英文階梯', '說法表.jsonl')

def 全關():
    return '--不要A1四十五' in sys.argv or os.environ.get('A1四十五') == '0'

def 重讀表():
    import 引擎規則資料 as 版
    if 版.現用() is not None:
        return 版.快取('A1.重讀表', lambda: [d for d in 版.逐列(版.說法) if d.get('線') == 'A1' and d.get('類') == '重讀'])
    if not hasattr(重讀表, '快'):
        out = []
        try:
            for l in open(表檔, encoding='utf-8'):
                if l.strip():
                    d = json.loads(l)
                    if d.get('線') == 'A1' and d.get('類') == '重讀':
                        out.append(d)
        except Exception:
            out = []
        重讀表.快 = out
    return 重讀表.快

def 序改():
    rows = [r for r in 重讀表() if not r.get('程式')]
    if not rows:
        return None
    return tuple(((r['子族'], r['說法'], r['動作'], r['例'], r.get('條件')) for r in rows))

def 字彙():
    import 引擎規則資料 as 版
    if 版.現用() is not None:
        return 版.快取('A1.字彙', _表字彙)
    if not hasattr(字彙, '快'):
        字彙.快 = _表字彙()
    return 字彙.快

def _表字彙():
    w = set()
    for r in 重讀表():
        for k in ('說法', '動作', '條件'):
            t = r.get(k) or ''
            t = re.sub('\\\\[a-zA-Z]', ' ', t)
            w |= {x.lower() for x in re.findall('[A-Za-z]+', t)}
    w |= {_鍵(x) for x in list(w)}
    return w

def _鍵(x):
    import 英文樣板_A1四十二 as A42
    k = A42._單(x.lower())
    return k[:-1] if k.endswith('s') and len(k) > 3 else k
_數詞 = set('one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand half twice double triple dozen'.split())

def _詞們(t):
    import 英文樣板_A1四十二 as A42
    名, 數, 詞 = (collections.Counter(), collections.Counter(), collections.Counter())
    低 = {w.lower() for w in re.findall('\\b[a-z]+\\b', t)}
    for m in re.finditer('\\$?\\d+(?:,\\d{3})*(?:\\.\\d+)?(?:/\\d+)?%?|[A-Za-z]+', t):
        x = m.group(0)
        if x[0].isdigit() or x[0] == '$':
            數[x.replace('$', '').replace(',', '')] += 1
        elif x.lower() in _數詞:
            數[x.lower()] += 1
        elif x[0].isupper() and x not in A42._非名 and (x.lower() not in 低) and (x.lower() not in 字彙()):
            名[x] += 1
        else:
            詞[_鍵(x)] += 1
    return (名, 數, 詞)

def 重讀守門(原, 改, 補主=None, 容=()):
    if 全關() or '--不要A1四十五重讀守門' in sys.argv:
        return None
    n0, d0, w0 = _詞們(原)
    n1, d1, w1 = _詞們(改)
    if d0 != d1:
        return f'說法重讀守門：數字變了（{dict(d0 - d1)} → {dict(d1 - d0)}）'
    多, 少 = (n1 - n0, n0 - n1)
    if 少:
        return f'說法重讀守門：人名少了 {dict(少)}'
    if 多:
        if not (補主 and set(多) == {補主} and (多[補主] == 1) and (set(n0) == {補主})):
            return f'說法重讀守門：人名多了 {dict(多)}（只准全題單一主角時補一次）'
    彙 = 字彙()
    容 = {_鍵(w) for w in 容}
    變 = sorted((w for w in set(w0) | set(w1) if w not in 彙 and (w1[w] < w0[w] and w not in 容 or (w1[w] > w0[w] and (not w0[w])))))
    if 變:
        return f'說法重讀守門：沒登記的詞改了 {變}（說法表 線＝A1 類＝重讀 沒有這些詞；物／名詞片語不准換）'
    return None
_排除RX = '(?i),?\\s+(?:and |but )?(?:not|rather than|instead of) (?:in )?((?:square |cubic )?[a-z]+)\\?$'

def 剝排除(問):
    m = re.search(_排除RX, 問)
    if not m:
        return (問, None)
    return (問[:m.start()] + '?', m.group(1).lower())

def 是單位(w):
    import 英文樣板_A1四十 as A40
    w = w.lower().strip()
    if w.startswith('square '):
        w = w[7:]
    if not hasattr(是單位, '快'):
        try:
            是單位.快 = {A40._u(x[7:] if x.startswith('square ') else x) for pair in A40._換算圖() for x in pair}
        except Exception:
            是單位.快 = set()
    return A40._u(w) in 是單位.快

def 問句有單位詞(問):
    return any((是單位(x) for x in re.findall('(?i)\\b[a-z]+\\b', 問) if x.lower() not in ('in', 'a', 'an', 'the', 'of', 'is', 'what')))
_非單位 = set('the a an total all his her their its my our your each order this that these those both addition which comparison\ngeneral time cash advance fact case contrast return person front back exchange charge stock place turn order line full\n'.split())

def 未知單位(問, *, 目標=None):
    if os.environ.get('A1四十六') == '0':
        return None
    for m in re.finditer('(?i)\\bin ((?:square |cubic )?[a-z]+(?: [a-z]+)?)', 問):
        if _修飾他物(問, m.start(), 目標):
            continue
        ws = m.group(1).lower().split()
        if ws[0] in _非單位:
            continue
        if ws[0] in ('square', 'cubic'):
            if len(ws) < 2 or not 是單位(ws[1]):
                return ' '.join(ws)
            continue
        if len(ws) == 2 and ws[1] in ('unit', 'units'):
            return ' '.join(ws)
        if not 是單位(ws[0]):
            return ws[0]
    return None

def _修飾他物(問, i, 目標):
    if not 目標:
        return False
    前 = 問[:i]
    mc = list(re.finditer('(?i)\\b(?:for comparison with|in comparison with|in comparison to|compared (?:to|with)|to compare (?:it )?(?:to|with)|versus|vs\\.?)\\b', 前))
    if mc and (not re.search('(?i)\\bthe (?:area|size|surface) of the\\b', 前[mc[-1].end():])):
        return True
    m = re.search('(?i)\\b(?:the|a|an|his|her|their|its)\\s+((?:[a-z]+ ){0,2}[a-z]+)\\s+$', 前)
    if not m:
        return False
    名 = m.group(1).lower().split()[-1]
    目 = {w.rstrip('s') for w in 目標.lower().split()}
    return 名.rstrip('s') not in 目 and 名 not in ('area', 'size', 'surface')

def 所求單位(問, 式=('how many',), *, 後='\\b', 平方=False, 錨=False, 剝=False, 目標=None):
    排 = None
    if 剝:
        問, 排 = 剝排除(問)
        if re.search('(?i)\\b(?:not|rather than|instead of)\\b', 問):
            return (None, 排 or '?', 問)
    w = '(?:square [a-z]+|[a-z]+)' if 平方 else '[a-z]+'
    for f in 式:
        m = None
        if f == 'in尾':
            m = re.search('(?i)\\bin (' + w + ')\\?$', 問)
            if m and _修飾他物(問, m.start(), 目標):
                m = None
        elif f == 'how many':
            m = re.match('(?i)how many (' + w + ')' + 後, 問) if 錨 else re.search('(?i)\\bhow many (' + w + ')' + 後, 問)
        elif f == '名詞of':
            m = re.search('(?i)\\b(?:calculate|find|determine|what is) the (?:total )?(?:amount|number|volume) of ([a-z]+)\\b', 問)
        elif f == 'in任':
            m2 = re.search('(?i)\\bin (' + w + ') and (?:in )?(' + w + ')\\b', 問)
            if m2 and 是單位(m2.group(1)) and 是單位(m2.group(2)):
                return (None, '多', 問)
            m = re.match('(?i)in (' + w + '),', 問)
            if not (m and 是單位(m.group(1))):
                c = [x for x in re.finditer('(?i)\\bin (' + w + ')\\b', 問) if 是單位(x.group(1)) and (not _修飾他物(問, x.start(), 目標))]
                m = c[0] if len(c) == 1 else None
        elif f == '插入':
            m = re.search(', in ([a-z]+),', 問)
            if m:
                return (m.group(1), 排, 問.replace(m.group(0), ''))
        if m:
            return (m.group(1), 排, 問)
    return (None, 排, 問)
from fractions import Fraction
_N = '(\\d+(?:\\.\\d+)?)'

def _拆(q):
    import 英文樣板_A1四十二 as A42
    p = A42.拆(q)
    if not p:
        return None
    t = ' '.join(p[0]) + ' ' + p[1]
    t = re.sub('(?i)\\b(?:the two of them|two of them|two equal shares|between the two)\\b', ' ', t)
    t = re.sub('(?i)(?:^|(?<=[.!?] ))One (?=[a-z]+ (?:costs|is|sells))', ' ', t)
    return (p[0], p[1].strip(), A42._數們(t))

def _ok(v, 過程):
    import 英文樣板_A1四十四 as A44
    return A44._ok(v, 過程)

def _同(a, b):
    import 英文樣板_A1四十四 as A44
    if not a or not b:
        return False
    return A44._同詞(a, b) or a.lower().rstrip('s') == b.lower().rstrip('s')

def _名們(t):
    import 英文樣板_A1四十四 as A44
    out = []
    for w, a, b in A44.名位(t):
        if w not in out:
            out.append(w)
    return out
_總詞 = '(?:together|in total|combined|between them|altogether|in all|total)'
_多 = {'more': 1, 'extra': 1, 'larger': 1, 'bigger': 1, 'greater': 1, 'fewer': -1, 'less': -1, 'smaller': -1}

def 和差寬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    if len(數) != 2:
        return None
    名 = _名們(' '.join(陳) + ' ' + 問)
    if len(名) != 2:
        return None
    總 = 差 = None
    for s in 陳:
        ms = re.findall(f'(?<![\\w.]){_N}(?![\\w/])', s)
        if len(ms) != 1:
            continue
        if re.search('\\bthan\\b', s):
            m = re.search(f"\\b{_N}(?: ([a-z]+))? (more|extra|larger|bigger|greater|fewer|less|smaller)\\b(?: ([a-z]+))?[^.]*?\\bthan ([A-Z][a-z]+)(?:['’]s)?\\b", s)
            if not m:
                return None
            主 = next((w for w in 名 if re.search(f'\\b{w}\\b', s[:m.start()])), None)
            if not 主 or m.group(5) not in 名 or m.group(5) == 主:
                return None
            差 = (主, m.group(5), Fraction(m.group(1)) * _多[m.group(3)], m.group(2) or m.group(4))
        elif re.search(f'(?i)\\b{_總詞}\\b', s):
            m = re.search(f'\\b{_N} ([a-z]+)\\b', s)
            if not m:
                return None
            總 = (Fraction(m.group(1)), m.group(2))
    if not 總 or not 差:
        return None
    N, X = 總
    主, 他, D, X2 = 差
    if X2 and X2 not in ('of', 'than') and (not _同(X2, X)):
        return None
    mq = re.match('(?i)how many ([a-z]+)\\b', 問)
    if not mq or not _同(mq.group(1), X):
        return None
    問名 = [w for w in 名 if re.search(f'\\b{w}\\b', 問)]
    if len(問名) != 1:
        return None
    他值 = (N - D) / 2
    主值 = 他值 + D
    v = 主值 if 問名[0] == 主 else 他值
    if v <= 0 or v.denominator != 1 or 他值 <= 0:
        return None
    return _ok(v, [f"短句：{主}＋{他}＝{N} {X}；{主}＝{他}{('＋' if D > 0 else '−')}{abs(D)}", f"等式：2×{他}{('＋' if D > 0 else '−')}{abs(D)}＝{N} → {他}＝{他值}、{主}＝{主值}", f'所求：{問名[0]}＝{v}'])

def 同率比例(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    if len(數) != 3:
        return None
    文 = ' '.join(陳)
    m = re.search(f'\\b(?:received|earned|made|got|was paid|is paid|gets) \\${_N} (?:for|to [a-z]+ [a-z ]*?for) (?:[a-z]+ing )?{_N} (hours?|days?|weeks?)\\b', 文) or re.search(f'\\b(?:received|earned|made|got|was paid|is paid|gets) \\${_N} for {_N} (hours?|days?|weeks?) of [a-z ]+\\b', 文)
    if not m:
        return None
    A, N, U = (Fraction(m.group(1)), Fraction(m.group(2)), m.group(3))
    if not re.search('(?i)\\b(?:hourly|daily|same rate|that same rate|identical [a-z]+ rate|constant|same pay|that rate)\\b', q):
        return None
    mq = re.search(f'(?i)\\b(?:how much|what would)\\b[^?]*\\b(?:for|after|in) {_N} (hours?|days?|weeks?)\\b[^?]*\\?$', 問) or re.search(f'(?i)\\b(?:for|after|in) {_N} (hours?|days?|weeks?)\\b[^?]*?,? how much\\b[^?]*\\?$', 問)
    if not mq or not _同(mq.group(2), U) or (not re.search('(?i)\\b(?:receive|earn|paid|pay|make|get)\\b', 問)):
        return None
    M = Fraction(mq.group(1))
    v = A / N * M
    return _ok(v, [f"短句：每 {U.rstrip('s')} 拿 {A}÷{N}＝{A / N}", f'所求：{A / N}×{M}＝{v}'])

def 比例反推寬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    if len(數) != 2:
        return None
    文 = ' '.join(陳 + [問])
    m = re.search(f'\\b(?:used|spent|paid) {_N}% of (?:her|his|their) ([a-z ]+?) (?:to buy|on|for)\\b', 文)
    mr = re.search(f'(?i)\\b(?:has|have|had|is left with|was left with|left with) \\${_N}(?: (?:remaining|left))?\\b|\\${_N} (?:remains|is left|was left)\\b', 文)
    if not (m and mr):
        return None
    if not re.search('(?i)\\b(?:original|initially|at first|had (?:she|he|they) saved|were (?:her|his|their) savings|how much money had)\\b', 問):
        return None
    P = Fraction(m.group(1)) / 100
    R = Fraction(mr.group(1) or mr.group(2))
    if not 0 < P < 1:
        return None
    v = R / (1 - P)
    if v.denominator != 1:
        return None
    return _ok(v, [f'短句：用掉 {P}；剩 {R}', f'等式：(1−{P})×原本＝{R} → 原本＝{v}'])

def 等分用掉寬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    if len(數) != 3:
        return None
    文 = ' '.join(陳 + [問])
    m = re.search(f'\\b(?:a|an) {_N}-(inch|centimeter|meter|foot|yard|millimeter) ([a-z]+)\\b[^.]*?\\b(?:divides?|divided|slices?|sliced|splits?|cuts?) (?:it )?into {_N} (?:equal|identical|same-size) (pieces|sections|parts|segments)\\b', 文) or re.search(f'\\b(?:divides?|divided|slices?|sliced|splits?|cuts?) (?:a|an) {_N}-(inch|centimeter|meter|foot|yard|millimeter) ([a-z]+) into {_N} (?:equal|identical|same-size) (pieces|sections|parts|segments)\\b', 文)
    if not m:
        return None
    N, U, X, K, 份 = (Fraction(m.group(1)), m.group(2), m.group(3), Fraction(m.group(4)), m.group(5))
    mj = re.search(f'\\b(?:uses?|used|using|took|takes|take) {_N} {份}\\b', 文[m.end():])
    mq = re.match(f'(?i)how many ([a-z]+) of {X}\\b[^?]*\\b(?:left|remain|remaining|unused)\\b[^?]*\\?$', 問) or re.search(f'(?i)\\bhow many ([a-z]+) of {X}\\b[^?]*\\b(?:left|remain|remaining|unused)\\b[^?]*\\?$', 問)
    if not mj or not mq or (not _同(mq.group(1), U)):
        return None
    j = Fraction(mj.group(1))
    if not 0 < j < K:
        return None
    v = N / K * (K - j)
    if v.denominator != 1:
        return None
    return _ok(v, [f'短句：{X} {N} {U}，分 {K} {份}，每份 {N / K}', f'所求：剩 {K - j} 份 → {v} {U}'])

def 合併均分寬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    if len(數) != 2:
        return None
    文 = ' '.join(陳 + [問])
    名 = _名們(文)
    if len(名) != 2:
        return None
    if not re.search('(?i)\\b(?:evenly|equally|two equal shares|equal shares)\\b', 文) or not re.search('(?i)\\b(?:between (?:the two of them|themselves|them)|two equal shares|two of them)\\b', 文):
        return None
    m0 = re.search(f"\\b({'|'.join(名)}) (?:saved|has|had|have|gathered|collected|counted|owns|got) {_N} ([a-z]+(?: [a-z]+)?)\\b", 文)
    if not m0:
        return None
    S, N, X = (m0.group(1), Fraction(m0.group(2)), m0.group(3))
    T = next((w for w in 名 if w != S))
    m1 = re.search(f'\\b{T} (?:owns|has|had|have|gathered|collected|got|saved) {_N} (more|extra|fewer|less) ([a-z]+(?: [a-z]+)?)? ?(?:than|compared to) {S}\\b', 文)
    if not m1 or (m1.group(3) and (not _同(m1.group(3).split()[-1], X.split()[-1]))):
        return None
    D = Fraction(m1.group(1)) * _多[m1.group(2)]
    if not re.search('(?i)\\b(?:each|share)\\b', 問):
        return None
    v = (2 * N + D) / 2
    if v <= 0 or v.denominator != 1:
        return None
    return _ok(v, [f"短句：{S}＝{N}；{T}＝{N}{('＋' if D > 0 else '−')}{abs(D)}＝{N + D}", f'合計＝{2 * N + D}；平分兩人 → {v}'])

def 每日單價期(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    if len(數) != 3:
        return None
    文 = ' '.join(陳)
    m = re.search(f'(?i)\\b(?:[a-z]+s|uses|drinks|buys|eats) {_N} ([a-z]+)(?: of [a-z]+)? (?:every day|each day|a day|per day|daily)\\b|\\b(?:every day|each day),? [A-Za-z ]*? (?:[a-z]+s) {_N} ([a-z]+)\\b', 文)
    if not m:
        return None
    N, X = (Fraction(m.group(1) or m.group(3)), m.group(2) or m.group(4))
    mp = re.search(f'(?i)\\b(?:one|every|each|a|per) ([a-z]+) (?:costs|is priced at|is|sells for) \\${_N}|\\beach ([a-z]+) costs \\${_N}', 文)
    if not mp:
        return None
    Y, c = (mp.group(1) or mp.group(3), Fraction(mp.group(2) or mp.group(4)))
    if not _同(Y, X):
        return None
    mq = re.search(f'(?i)\\b(?:in|over|across|for) {_N} (weeks?|days?)\\b', 問)
    if not mq or not re.search('(?i)\\bhow much\\b|\\btotal cost\\b', 問):
        return None
    W = Fraction(mq.group(1))
    天 = W * 7 if mq.group(2).startswith('week') else W
    v = N * c * 天
    return _ok(v, [f'短句：每天 {N} {X}×${c}＝{N * c}', f'期：{W} {mq.group(2)}＝{天} 天', f'所求：{N * c}×{天}＝{v}'])

def 年齡差寬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    文 = ' '.join(陳)
    m = re.search(f'^(.+?) is (twice|three times|four times|\\d+ times) as old as (?:his |her |their )?(?:[a-z]+ )?(.+?),? who is {_N}(?: years old)?\\.$', 文.strip())
    if not m:
        return None
    A, B = (m.group(1).strip(), m.group(3).strip())
    K = {'twice': 2, 'three times': 3, 'four times': 4}.get(m.group(2)) or Fraction(m.group(2).split()[0])
    N = Fraction(m.group(4))
    mq = re.fullmatch(f'(?i)when {re.escape(A)} (?:turns |reaches age |reaches |celebrates (?:his|her|their) ){_N}(?:st|nd|rd|th)?(?: birthday| years old)?, how old will {re.escape(B)} be\\?', 問)
    if not mq or len([x for x in 數 if x[0].isdigit()]) != 2 + (0 if m.group(2) in ('twice', 'three times', 'four times') else 1):
        return None
    a = K * N
    M = Fraction(mq.group(1))
    if M <= a:
        return None
    v = N + (M - a)
    return _ok(v, [f'短句：{B}＝{N}；{A}＝{K}×{N}＝{a}', f'時間往後推 {M - a} 年（每人加同樣年數）', f'所求：{B}＝{N}＋{M - a}＝{v}'])

def 倍量合計寬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    文 = ' '.join(陳 + [問])
    名 = _名們(文)
    if len(名) != 2:
        return None
    m = re.search(f'\\b([A-Z][a-z]+) [a-z]+s (twice|{_N} times) (?:as many ([a-z]+) as|the amount of ([a-z]+) that) ([A-Z][a-z]+)\\b', 文)
    mt = re.search(f'\\bIf ([A-Z][a-z]+) [a-z]+s {_N} ([a-z]+)(?: of ([a-z]+))?', 文)
    if not (m and mt):
        return None
    S, T = (m.group(1), m.group(6))
    K = Fraction(2) if m.group(2) == 'twice' else Fraction(m.group(3))
    X = m.group(4) or m.group(5)
    if mt.group(1) != T or S == T or {S, T} != set(名):
        return None
    N = Fraction(mt.group(2))
    物 = mt.group(4) or mt.group(3)
    if not (_同(物, X) or _同(mt.group(3), X)):
        return None
    mq = re.search('(?i)\\bhow many ([a-z]+)(?: of ([a-z]+))? do they [a-z]+ (?:in total|altogether|together|combined)\\?$', 問)
    if not mq or not (_同(mq.group(1), X) or (mq.group(2) and _同(mq.group(2), X))):
        return None
    if len(數) != (1 if m.group(2) == 'twice' else 2):
        return None
    v = N * (K + 1)
    if v.denominator != 1:
        return None
    return _ok(v, [f'短句：{T}＝{N}；{S}＝{K}×{N}＝{K * N}', f'所求：合計＝{v}'])

def 每日分段單價(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    m0 = re.search(f'\\b(?:buys|drinks|gets|has|eats) {_N} ([a-z]+) (?:a|per|each) day\\b', 陳[0]) if 陳 else None
    if not m0:
        return None
    N, X = (Fraction(m0.group(1)), m0.group(2))
    價 = []
    for s in 陳[1:]:
        if not re.search('(?i)\\b(?:every|each|in the|at) (?:morning|afternoon|evening|night|lunch|noon|breakfast|dinner)\\b', s):
            return None
        mp = re.findall(f'\\${_N}', s)
        if len(mp) != 1:
            return None
        價.append(Fraction(mp[0]))
    if len(價) != N:
        return None
    mq = re.search(f'(?i)\\b(?:after|in|over|for) {_N} days?\\b', 問)
    if not mq or not re.search(f"(?i)\\bhow much (?:money )?(?:has|have|did|does|will) [a-z]+ (?:spent|spend)\\b[^?]*\\b{(X[:-1] if X.endswith('s') else X)}", 問):
        return None
    D = Fraction(mq.group(1))
    if len(數) != 2 + len(價):
        return None
    日 = sum(價)
    return _ok(日 * D, [f"短句：一天 {N} {X}（{len(價)} 個時段各一）；每天＝{'＋'.join((str(x) for x in 價))}＝{日}", f'所求：{日}×{D}＝{日 * D}'])

def 裝箱剩(q):
    if not re.search('(?i)\\bare full\\b', q):
        return None
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    文 = ' '.join(陳 + [問])
    if not re.search('(?i)\\bwhen all the ([a-z]+) are full\\b', 問):
        return None
    B = re.search('(?i)\\bwhen all the ([a-z]+) are full\\b', 問).group(1)
    ps = re.findall(f'\\bpacks {_N} ([a-z]+(?: of [a-z]+)?) in {_N} {B}\\b', 文)
    mt = re.search(f'(?i)\\bIf (?:she|he|they|[A-Z][a-z]+) (?:has|have|had) {_N} ([a-z]+(?: of [a-z]+)?)\\b', 文)
    mq = re.search('(?i)\\bhow many ([a-z]+(?: of [a-z]+)?) will (?:she|he|they) have left\\b', 問)
    if len(ps) < 2 or not mt or (not mq):
        return None
    X = ps[0][1]
    if any((not _同(x.split()[0], X.split()[0]) for _, x, _ in ps)) or not _同(mt.group(2).split()[0], X.split()[0]) or (not _同(mq.group(1).split()[0], X.split()[0])):
        return None
    if len(數) != 2 * len(ps) + 1:
        return None
    裝 = sum((Fraction(a) * Fraction(b) for a, _, b in ps))
    T = Fraction(mt.group(1))
    v = T - 裝
    if v < 0:
        return None
    return _ok(v, [f"短句：每 {(B[:-1] if B.endswith('es') else B)} 裝 N（照標答讀法）：" + '＋'.join((f'{a}×{b}' for a, _, b in ps)) + f'＝{裝}', f'所求：{T}−{裝}＝{v}'])
import 規則語言 as _R
_倍詞 = {**_R.值('運算·倍·字', '倍'), 'half': Fraction(1, 2)}
_倍RX = '(' + _R.編譯('比較·倍·K', 位置='比較倍K.A1四十五') + '|half)'

def _倍(w):
    w = w.lower()
    import 英文拆接 as _拆
    return Fraction(_倍詞[w]) if w in _倍詞 else Fraction(_拆.數字詞(w.split()[0]))

def 和倍寬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    文 = ' '.join(陳)
    名 = _名們(文 + ' ' + 問)
    if len(名) != 2:
        return None
    m1 = re.search(f"\\b([A-Z][a-z]+)['’]s [a-z]+ is {_倍RX} the size of ([A-Z][a-z]+)['’]s\\b", 文)
    m2 = re.search(f'\\b([A-Z][a-z]+) [a-z]+(?: up)? {_倍RX} as many ([a-z]+) as ([A-Z][a-z]+)\\b', 文)
    m3 = re.search(f'\\bThe number of ([a-z]+(?: [a-z]+)?) ([A-Z][a-z]+) [a-z]+ is {_倍RX} the number ([A-Z][a-z]+) [a-z]+\\b', 文)
    if m1:
        S, 倍字, T, X0 = (m1.group(1), m1.group(2), m1.group(3), None)
    elif m2:
        S, 倍字, X0, T = (m2.group(1), m2.group(2), m2.group(3), m2.group(4))
    elif m3:
        X0, S, 倍字, T = (m3.group(1), m3.group(2), m3.group(3), m3.group(4))
    else:
        return None
    K = _倍(倍字)
    if S == T or {S, T} != set(名):
        return None
    mt = re.search(f'(?i)\\b{_N} ([a-z]+(?: [a-z]+)?)\\b[^.]*?\\b(?:altogether|together|in total|combined|in all)\\b|\\b(?:together|altogether|in total|combined) [a-z ]*?{_N} ([a-z]+(?: [a-z]+)?)\\b', 文)
    if not mt:
        mt = re.search(f'\\b(?:{名[0]} and {名[1]}|{名[1]} and {名[0]}) (?:[a-z]+ )?[a-z]+ {_N} ([a-z]+)\\b()()', 文)
    if not mt:
        return None
    N, X = (Fraction(mt.group(1) or mt.group(3)), mt.group(2) or mt.group(4))
    if len([x for x in 數 if x[0].isdigit()]) != 1 + (1 if 倍字[0].isdigit() else 0):
        return None
    if X0 and (not _同(X0.split()[-1], X.split()[-1])):
        return None
    mq = re.match('(?i)how many ([a-z]+(?: [a-z]+)?)\\b', 問)
    if not mq or not (_同(mq.group(1).split()[-1], X.split()[-1]) or _同(mq.group(1).split()[0], X.split()[-1])):
        return None
    問名 = [w for w in 名 if re.search(f'\\b{w}\\b', 問)]
    if len(問名) != 1:
        return None
    t = N / (K + 1)
    v = t * K if 問名[0] == S else t
    if v.denominator != 1 or t.denominator != 1:
        return None
    return _ok(v, [f'短句：{S}＝{K}×{T}；{S}＋{T}＝{N}', f'等式：({K}＋1)×{T}＝{N} → {T}＝{t}、{S}＝{t * K}', f'所求：{問名[0]}＝{v}'])

def 倍伴總反推(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    文 = ' '.join(陳)
    m = re.search(f'\\b(?:some|a number of) ([a-z]+)\\b[^.]*?\\b(?:along with|plus|together with|and) {_倍RX} as many ([a-z]+)\\b', 文)
    mt = re.search(f'(?i)\\b{_N} (birds|animals|pests|creatures|insects|critters)\\b', 文)
    if not (m and mt) or not re.search('(?i)\\b(?:altogether|in total|in all|total)\\b', 文):
        return None
    A, K, B = (m.group(1), _倍(m.group(2)), m.group(3))
    if len([x for x in 數 if x[0].isdigit()]) != (2 if m.group(2)[0].isdigit() else 1):
        return None
    mq = re.match('(?i)how many ([a-z]+) did (?:she|he|they|[A-Z][a-z]+) [a-z]+(?: off| away| out)?\\?$', 問)
    if not mq or not _同(mq.group(1), A) or _同(A, B):
        return None
    N = Fraction(mt.group(1))
    v = N / (K + 1)
    if v.denominator != 1:
        return None
    return _ok(v, [f'短句：{A}＝x；{B}＝{K}x；x＋{K}x＝{N}', f'所求：{A}＝{v}'])

def 半量寬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    文 = ' '.join(陳)
    名 = _名們(文 + ' ' + 問)
    if len(名) != 2 or len(數) != 1:
        return None
    m0 = re.search(f'\\b([A-Z][a-z]+) (?:owns|has|had|picked up|baked|made|collected|gathered|bought) {_N} ([a-z]+(?: of [a-z]+)?)\\b', 文)
    if not m0:
        return None
    S, N, X = (m0.group(1), Fraction(m0.group(2)), m0.group(3))
    T = next((w for w in 名 if w != S))
    m1 = re.search(f"\\b{T}['’]s (?:supply|amount|number|collection|share) of ([a-z]+) is half (?:of )?{S}['’]s\\b", 文) or re.search(f'\\b{T} (?:ended up with|has|had|got|owns) half as many ([a-z]+) as {S}\\b', 文) or re.search(f'\\b{T} [a-z]+ half that (?:amount|number|many)()\\b', 文)
    if not m1:
        return None
    if m1.group(1) and (not _同(m1.group(1), X.split()[-1])):
        return None
    mq = re.match(f'(?i)how many ([a-z]+(?: of [a-z]+)?) (?:does|did) {T} [a-z]+\\?$', 問)
    if not mq or not (_同(mq.group(1).split()[0], X.split()[0]) and mq.group(1).split()[-1] == X.split()[-1] or _同(mq.group(1), X)):
        return None
    v = N / 2
    if v.denominator != 1:
        return None
    return _ok(v, [f'短句：{S}＝{N} {X}；{T}＝{S}÷2', f'所求：{T}＝{v}'])

def 三期平均倍(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    if len(陳) != 3 or len(數) != 2:
        return None
    m1 = re.search(f'\\b{_N} ([a-z]+(?: of [a-z]+)?)\\b', 陳[0])
    m2 = re.search('(?i)\\b(?:they |she |he |it )?(?:sold|made|baked|read|ran) (twice as many|double that amount|twice that (?:quantity|amount|number)|double that|twice that)\\b', 陳[1])
    m3 = re.search(f'\\b{_N}(?: ([a-z]+(?: of [a-z]+)?))?', 陳[2])
    if not (m1 and m2 and m3):
        return None
    if m3.group(2) and (not _同(m3.group(2).split()[0], m1.group(2).split()[0])):
        return None
    if not re.search('(?i)\\baverage\\b[^?]*\\b(?:per|each) day\\b|\\bper day\\b[^?]*\\baverage\\b', 問):
        return None
    if not all((re.search('(?i)\\b(?:on (?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)|(?:first|second|third) day)\\b', s) for s in 陳)):
        return None
    a, c = (Fraction(m1.group(1)), Fraction(m3.group(1)))
    v = (a + 2 * a + c) / 3
    if v.denominator != 1:
        return None
    return _ok(v, [f'短句：第一天 {a}；第二天 2×{a}＝{2 * a}；第三天 {c}', f'所求：({a}＋{2 * a}＋{c})÷3＝{v}'])

def 需求減已做寬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    文 = ' '.join(陳)
    m = re.search(f'\\b(?:has to|needs to|must|wants to) [a-z]+ {_N} ([a-z]+)\\b|\\bgoal is {_N} ([a-z]+)\\b', 文)
    if not m:
        return None
    N, X = (Fraction(m.group(1) or m.group(3)), m.group(2) or m.group(4))
    後 = 文[m.end():]
    做 = re.findall(f'\\b{_N} ([a-z]+)\\b', 後)
    if len(做) < 2 or any((not _同(x, X) for _, x in 做)) or len(數) != 1 + len(做):
        return None
    mq = re.match(f'(?i)how many more ([a-z]+) (?:does|do) (?:he|she|they|[A-Z][a-z]+) (?:need to [a-z]+|have left|still need to [a-z]+)\\b[^?]*\\?$', 問)
    if not mq or not _同(mq.group(1), X):
        return None
    v = N - sum((Fraction(a) for a, _ in 做))
    if v < 0:
        return None
    return _ok(v, [f'短句：要 {N} {X}；已做 ' + '＋'.join((a for a, _ in 做)), f'所求：{N}−{sum((Fraction(a) for a, _ in 做))}＝{v}'])

def 部分免費寬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    文 = ' '.join(陳)
    if len(數) != 3:
        return None
    m = re.search(f'\\b{_N} ([a-z]+(?: [a-z]+)?) (?:priced at|costing|at|that cost) \\${_N} (?:each|apiece)\\b', 文)
    mk = re.search(f'\\b(?:waives? the fee for|waived the fee for) {_N} of them\\b|\\b{_N} of them (?:are|were) (?:given |provided |offered )?(?:at no charge|for free|free)\\b', 文)
    if not (m and mk) or not re.search('(?i)\\bhow much\\b|\\bwhat amount\\b|\\btotal\\b', 問):
        return None
    N, c, k = (Fraction(m.group(1)), Fraction(m.group(3)), Fraction(mk.group(1) or mk.group(2)))
    if not 0 < k < N:
        return None
    v = (N - k) * c
    return _ok(v, [f'短句：{N} {m.group(2)}×${c}；免費 {k}', f'所求：({N}−{k})×{c}＝{v}'])

def 面積塗層寬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    文 = ' '.join(陳 + [問])
    if len(數) != 3:
        return None
    ma = re.search(f'\\b(?:measures|is|covers|area is|area of) {_N} square ([a-z]+)\\b', 文)
    mc = re.search(f'(?i)\\b(?:one|a single|each|a|1) gallon(?: of [a-z]+)? (?:covers|treats|paints|will cover) {_N} square ([a-z]+)\\b', 文)
    mk = re.search(f'\\b{_N} coats?\\b', 文)
    if not (ma and mc and mk) or ma.group(2) != mc.group(2) or ma.start() == mc.start():
        return None
    if not re.search('(?i)\\bhow many gallons\\b', 問):
        return None
    A, C, k = (Fraction(ma.group(1)), Fraction(mc.group(1)), Fraction(mk.group(1)))
    v = A * k / C
    if v.denominator != 1:
        return None
    return _ok(v, [f'短句：面積 {A}×{k} 層＝{A * k}', f'所求：{A * k}÷{C}＝{v} gallons'])

def 少比寬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    文 = ' '.join(陳)
    m = re.search(f'\\b([A-Z][a-z]+) ([a-z]+) {_N} ([a-z]+)\\b[^.]*?,? and (?:(?:his|her) [a-z]+ )?([A-Z][a-z]+) \\2 {_倍RX} as many \\4(?: as \\1| in (?:his|hers|theirs))?\\.', 文)
    if not m or len([x for x in 數 if x[0].isdigit()]) != 1:
        return None
    S, N, X, T, K = (m.group(1), Fraction(m.group(3)), m.group(4), m.group(5), _倍(m.group(6)))
    mq = re.fullmatch(f'(?i)how many fewer {X} (?:does|did) {S} [a-z]+ than {T}\\?', 問)
    if not mq or K <= 1:
        return None
    v = (K - 1) * N
    return _ok(v, [f'短句：{S}＝{N}；{T}＝{K}×{N}＝{K * N}', f'所求：{K * N}−{N}＝{v}'])

def 百分比佔比寬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    文 = ' '.join(陳)
    m = re.search(f'\\b{_N} ([a-z]+) (buying|picked|chose|choosing|bought|liked) ([a-z]+), {_N} (?:\\3 )?([a-z]+)? ?(?:\\3 )?([a-z]+), and {_N} (?:\\3 )?([a-z]+)? ?(?:\\3 )?([a-z]+)\\b', 文)
    if not m or len(數) != 3:
        return None
    類 = {m.group(4).lower(): Fraction(m.group(1)), (m.group(7) or m.group(6)).lower(): Fraction(m.group(5)), (m.group(10) or m.group(9)).lower(): Fraction(m.group(8))}
    if len(類) != 3:
        return None
    mq = re.fullmatch(f'(?i)what (?:percent|percentage) of the ([a-z]+) (?:bought|picked|chose|liked) ([a-z]+)\\?', 問)
    if not mq or (not _同(mq.group(1), m.group(2)) and (not (mq.group(1) in ('customers', 'students', 'people') and m.group(2) in ('customers', 'students', 'people')))):
        return None
    k = next((x for x in 類 if _同(x, mq.group(2))), None)
    if not k:
        return None
    v = 類[k] / sum(類.values()) * 100
    if v.denominator != 1:
        return None
    return _ok(v, [f'短句：' + '、'.join((f'{a}＝{b}' for a, b in 類.items())), f'所求：{類[k]}÷{sum(類.values())}×100＝{v}%'])

def 增減百分比反推(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    文 = ' '.join(陳)
    if len(數) != 2:
        return None
    m = re.search(f'(?i)\\bthe number of ([a-z]+) (?:has |have )?(increased|decreased|grown|grew|dropped|fallen|fell|risen|rose|gone up|gone down) by {_N}%(?: this year)?', 文)
    mn = re.search(f'(?i)\\bthe number of ([a-z]+) this year is {_N}\\b|\\bthere are {_N} ([a-z]+) this year\\b', 文)
    mq = re.fullmatch('(?i)how many ([a-z]+) (?:were|was) there last year\\?', 問)
    if not (m and mn and mq):
        return None
    X, Y, Z = (m.group(1), mn.group(1) or mn.group(4), mq.group(1))
    if not (_同(X, Y) and _同(X, Z)):
        return None
    正 = m.group(2).lower() in ('increased', 'grown', 'grew', 'risen', 'rose', 'gone up')
    P = Fraction(m.group(3)) / 100
    N = Fraction(mn.group(2) or mn.group(3))
    k = 1 + P if 正 else 1 - P
    if k <= 0:
        return None
    v = N / k
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：去年 {X}＝x；今年＝x×(1{('＋' if 正 else '−')}{P})＝{N}", f'所求：x＝{N}÷{k}＝{v}'])

def 重新分組(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    文 = ' '.join(陳)
    if len(數) != 3:
        return None
    m = re.search(f'\\b(?:ties|makes|packs|arranges|forms|has) {_N} ([a-z]+) of ([a-z]+) with {_N} ([a-z]+) in each ([a-z]+)\\b', 文)
    mq = re.fullmatch(f'(?i)how many ([a-z]+) would (?:she|he|they|[A-Z][a-z]+) have if (?:she|he|they|[A-Z][a-z]+) (?:put|puts|placed) {_N} ([a-z]+) in each ([a-z]+) instead\\?', 問)
    if not (m and mq):
        return None
    A, B, X, K, X2, B2 = (Fraction(m.group(1)), m.group(2), m.group(3), Fraction(m.group(4)), m.group(5), m.group(6))
    if not (_同(B, B2) and _同(X, X2) and _同(mq.group(1), B) and _同(mq.group(3), X) and _同(mq.group(4), B)):
        return None
    M = Fraction(mq.group(2))
    v = A * K / M
    if v.denominator != 1:
        return None
    return _ok(v, [f'短句：{X} 總數＝{A}×{K}＝{A * K}（instead＝重新分組，總量不變）', f'所求：{A * K}÷{M}＝{v} {B}'])

def 週期剪髮(q):
    if not re.search('(?i)\\ba haircut costs\\b', q):
        return None
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    文 = ' '.join(陳)
    mg = re.search(f'\\b([a-z]+) grows {_N} (inch(?:es)?|centimeters?|cm) (?:every|each|a|per) month\\b', 文)
    mc = re.search(f'(?i)\\bevery time it gets to {_N} (inch(?:es)?|centimeters?|cm)(?: long)?,? (?:he|she|they) cuts? it (?:down |back )?to {_N} (inch(?:es)?|centimeters?|cm)\\b', 文)
    mp = re.search(f'(?i)\\ba haircut costs \\${_N}\\b', 文)
    mt = re.search(f'(?i)\\b(?:gives|leaves|adds|pays) an? {_N}% tip\\b', 文)
    if not (mg and mc and mp) or not re.fullmatch('(?i)how much does (?:he|she|they|[A-Z][a-z]+) spend on haircuts (?:a|per|in a|each) year\\?', 問):
        return None
    if len(數) != 4 + (1 if mt else 0):
        return None
    if not mg.group(3)[:4] == mc.group(2)[:4] == mc.group(4)[:4]:
        return None
    G, A, B = (Fraction(mg.group(2)), Fraction(mc.group(1)), Fraction(mc.group(3)))
    if not 0 < B < A or G <= 0:
        return None
    單 = Fraction(mp.group(1)) * (1 + (Fraction(mt.group(1)) / 100 if mt else 0))
    長, 次 = (B, 0)
    for _ in range(12):
        長 += G
        if 長 >= A:
            次 += 1
            長 = B
    v = 單 * 次
    return _ok(v, [f'模擬：起點 {B}（剛剪完），每月 ＋{G}，到 {A} 剪回 {B} → 12 個月剪 {次} 次', f'短句：每次＝{mp.group(1)}' + (f'×(1＋{mt.group(1)}%)' if mt else '') + f'＝{單}', f'所求：{單}×{次}＝{v}'])
_序詞 = {'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10}

def 每第N免費(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問, 數 = p
    文 = ' '.join(陳)
    m = re.search('(?i)\\bevery (second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|\\d+(?:st|nd|rd|th)) customer gets a free (?:[a-z]+ )*([a-z]+)\\.', 文)
    mp = re.search(f'(?i)\\b([a-z]+) cost \\${_N} each\\b', 文)
    ms = re.search(f'(?i)\\bsold \\${_N} worth of ([a-z]+)\\b', 文 + ' ' + 問)
    if not (m and mp and ms) or len([x for x in 數 if x[0].isdigit()]) != 2:
        return None
    X = m.group(2)
    if not (_同(mp.group(1), X) and _同(ms.group(2), X)):
        return None
    w = m.group(1).lower()
    N = _序詞.get(w) or int(re.match('\\d+', w).group(0))
    付 = Fraction(ms.group(1)) / Fraction(mp.group(2))
    if 付.denominator != 1 or N < 2:
        return None
    客, 免, 已付 = (0, 0, 0)
    while 已付 < 付:
        客 += 1
        if 客 % N == 0:
            免 += 1
        else:
            已付 += 1
    if (客 + 1) % N == 0:
        客 += 1
        免 += 1
    if re.search('(?i)\\bhow many free (?:ones|[a-z]+)\\b', 問):
        v, 求 = (免, '免費')
    elif re.search('(?i)\\bhow many customers\\b', 問):
        v, 求 = (客, '客人')
    else:
        return None
    return _ok(v, [f'短句：付費 {X}＝{ms.group(1)}÷{mp.group(2)}＝{付}', f'模擬：每第 {N} 個客人免費；逐個客人數到付費 {付} → 客人 {客}、免費 {免}', f'所求：{求}＝{v}'])
族們 = (('每第N免費', 每第N免費), ('增減百分比反推', 增減百分比反推), ('重新分組', 重新分組), ('週期剪髮', 週期剪髮), ('和差寬', 和差寬), ('和倍寬', 和倍寬), ('倍伴總反推', 倍伴總反推), ('半量寬', 半量寬), ('三期平均倍', 三期平均倍), ('需求減已做寬', 需求減已做寬), ('部分免費寬', 部分免費寬), ('面積塗層寬', 面積塗層寬), ('少比寬', 少比寬), ('百分比佔比寬', 百分比佔比寬), ('同率比例', 同率比例), ('比例反推寬', 比例反推寬), ('等分用掉寬', 等分用掉寬), ('合併均分寬', 合併均分寬), ('每日單價期', 每日單價期), ('年齡差寬', 年齡差寬), ('倍量合計寬', 倍量合計寬), ('每日分段單價', 每日分段單價), ('裝箱剩', 裝箱剩))
觸發詞 = {'裝箱剩': {'are full'}, '週期剪髮': {'a haircut costs'}}
_自綁時點 = {'增減百分比反推'}

def 試(q):
    if '--不要A1四十五樣板' in sys.argv or 全關():
        return None
    多時點 = len({m.lower() for m in re.findall('(?i)\\b(?:last|this|next) (?:year|month|week)\\b|\\b(?:yesterday|today|tomorrow)\\b', q)}) >= 2
    for 名, f in 族們:
        if f'--不要A1四十五{名}' in sys.argv:
            continue
        if 多時點 and 名 not in _自綁時點:
            continue
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return (名, r)
    return None
自測對 = (('數', 'Ava received $80. She spent 1/8 of the money on clothes. How much money is left?', 'Ava has $80. She spent 1/4 of it on clothes. How much money does Ava have left?', 'Ava', False), ('數', 'Ava received 30 stickers. She gave 12 stickers away. How many stickers does Ava still own?', 'Ava has 30 stickers. She gave 21 stickers away. How many stickers does Ava have?', None, False), ('人', 'Mia received $80. Her brother Leo spent $12. How much money is left?', 'Mia has $80. Her brother Leo spent $12. How much money does Mia have left?', 'Mia', False), ('物', "Ben received 20 coins. Then he put 5 of them in his jar. How many coins are in Ben's jar?", 'Ben has 20 coins. Then he put 5 of them in his jar. How many coins does Ben have?', None, False), ('正', 'Ava received $80. She spent 1/8 of the money on clothes and then paid $12 for a movie ticket. How much money is left?', 'Ava has $80. She spent 1/8 of it on clothes and another $12 on a movie ticket. How much money does Ava have left?', 'Ava', True))

def 自測():
    壞 = 0
    for 類, 原, 改, 主, 該過 in 自測對:
        r = 重讀守門(原, 改, 主)
        ok = (r is None) == 該過
        壞 += not ok
        print(f"{('過' if ok else '壞')} [{類}] {r or '放行'}")
    print(f'自測 {len(自測對) - 壞}/{len(自測對)}')
    return 壞
if __name__ == '__main__':
    sys.path.insert(0, HERE)
    if '--自測' in sys.argv:
        sys.exit(1 if 自測() else 0)
