# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
from fractions import Fraction
import 規則語言 as _R
import 數詞 as _數詞表
HERE = os.path.dirname(os.path.abspath(__file__))

def 全關():
    return '--不要A1四十六樣板' in sys.argv or os.environ.get('A1四十六') == '0'

def _A42():
    import 英文樣板_A1四十二 as A42
    return A42

def _拆(q):
    p = _A42().拆(q)
    if not p:
        s = [x for x in _句成.切句(q.strip(), '舊前瞻錢數') if x]
        if len(s) >= 2 and '?' not in q and re.match('(?:Find|Determine|Calculate|Compute|Work out) ', s[-1]):
            return ([x.strip() for x in s[:-1]], s[-1].strip())
        return None
    return ([x.strip() for x in p[0]], p[1].strip())

def _ok(v, 過程):
    return {'status': 'ok', '路由': '英文讀解', 'value': Fraction(v), '推測': False, '拒因': '', '過程': list(過程) + [f'答：{v}']}

def _單(w):
    return _A42()._單(w.lower())

def _同(a, b):
    if not a or not b:
        return False
    a, b = (_單(a), _單(b))
    return a == b or a.rstrip('s') == b.rstrip('s')

def _名們(t):
    import 英文樣板_A1四十四 as A44
    out = []
    for w, a, b in A44.名位(t):
        if w.endswith('ing') and ' ' not in w:
            continue
        if w not in out:
            out.append(w)
    return out
_詞數 = {**_數詞表.一到(12), 'fifteen': 15, 'twenty': 20}
_數詞RX = '|'.join(_詞數)
_N = '(\\d+(?:\\.\\d+)?)'

def _值(w):
    w = w.lower().replace(',', '').lstrip('$')
    if w in _詞數:
        return Fraction(_詞數[w])
    try:
        return Fraction(w)
    except Exception:
        return None

def _數位(s):
    out = []
    for m in re.finditer(f'(?<![\\w./])\\$?(\\d+(?:,\\d{{3}})*(?:\\.\\d+)?(?:/\\d+)?)%?(?![\\w/])|(?<![\\w-])({_數詞RX})(?![\\w-])(?! (?:night|day|morning|afternoon|evening|weekend|time|years? ago|months? ago|weeks? ago|seasons? ago)\\b)', s, re.I):
        out.append((m.group(1) or m.group(2), m.start(), m.end()))
    return out
_分詞 = {'half': Fraction(1, 2), 'a half': Fraction(1, 2), 'one-half': Fraction(1, 2), 'a third': Fraction(1, 3), 'one-third': Fraction(1, 3), 'a quarter': Fraction(1, 4), 'one-quarter': Fraction(1, 4), 'one-fourth': Fraction(1, 4), 'a fourth': Fraction(1, 4), 'one-fifth': Fraction(1, 5), 'two-thirds': Fraction(2, 3), 'three-quarters': Fraction(3, 4), 'three-fourths': Fraction(3, 4), 'two-fifths': Fraction(2, 5), 'three-fifths': Fraction(3, 5), 'four-fifths': Fraction(4, 5), 'three-eighths': Fraction(3, 8), 'one-sixth': Fraction(1, 6), 'one-eighth': Fraction(1, 8), 'one-tenth': Fraction(1, 10)}
_倍詞 = _R.值('運算·倍·字', '倍')
_分RX = '\\d+/\\d+|' + '|'.join(sorted(map(re.escape, _分詞), key=len, reverse=True))
_倍RX = f"(?:{_R.編譯('運算·倍·字', 位置='倍數.A1四十六.倍RX')}|(?:\\d+|{_數詞RX}) times|{_分RX})"

def _倍值(w):
    w = w.lower().strip()
    if w in _倍詞:
        return Fraction(_倍詞[w])
    if w in _分詞:
        return _分詞[w]
    m = re.fullmatch(f'(\\d+|{_數詞RX}) times', w)
    if m:
        return _值(m.group(1))
    if re.fullmatch('\\d+/\\d+', w):
        return Fraction(w)
    return None
_總RX = '\\b(?:in total|in all|altogether|total|combined|together|all together|so far|over the (?:two|three|four|both|\\d+) [a-z]+|over the (?:weekend|summer)|across (?:both|the (?:two|three|four|\\d+)) [a-z]+|over both [a-z]+|that day)\\b'
_月們 = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december']
_期RX = '\\b(?:(?:on|in|during) )?(?:(?:the|her|his|their|its) )?(?P<L>monday|tuesday|wednesday|thursday|friday|saturday|sunday|' + '|'.join(_月們) + '|morning|afternoon|evening|yesterday|today|before lunch|after lunch|(?:first|second|third|fourth) (?:week|day|month|year)|(?:following|next|previous|prior) (?:week|day|month|year)|(?:week|day|month|year) after(?: that)?|(?:week|day|month|year) before|(?:last|this) (?:year|season|month|week)|(?:a|one|two|three) (?:years?|months?|weeks?|seasons?) ago)\\b'
_序詞 = re.compile('^(?:following|next) |^(?:week|day|month|year) after')
_前詞 = re.compile('^(?:previous|prior) |^(?:week|day|month|year) before')

def _期名(s):
    m = re.search(_期RX, s, re.I)
    return (m.group('L').lower(), m) if m else (None, None)

def _期段合計表(序, 值, 關, 原值):
    import 事實旁路 as 旁
    碼 = {x: f'p{i}' for i, x in enumerate(序, 1)}
    行 = ['# 來源：A1四十六 期段鏈合計（樣板旁路；期段量＋比較＋加總）']
    行 += [f"量 {碼[x]} = {(旁.字(原值[x]) if x in 原值 else '?')} ; 期段 {x}" for x in 序]
    行.append('量 T1 = ? ; 合計')
    for a, b, 種, c in 關:
        行.append(f"t0 比較({碼[a]}, {碼[b]}, 數量, {('差' if 種 == '加' else '倍')} {旁.字(c)})")
    行 += [f"t0 加總(T1, {', '.join((碼[x] for x in 序))})", '問 T1']
    return '\n'.join(行) + '\n'

def 期段鏈合計(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    if len(_名們(' '.join(陳) + ' ' + 問)) > 1:
        return None
    段們 = []
    for s in 陳:
        for x in re.split(',? (?:and|but|while) (?=(?:\\$?\\d|' + _數詞RX + ')\\b)', s):
            段們.append(x.strip())
    值 = {}
    關 = []
    序 = []
    匿 = 0
    物 = None
    錢 = None
    基 = None
    基物 = set()
    for s in 段們:
        數 = _數位(s)
        ht = re.split('\\bthan\\b', s, maxsplit=1)
        頭, 尾 = (ht[0], ht[1] if len(ht) > 1 else '')
        mm = re.search(f'\\b({_倍RX}) (?:that (?:amount|many|number|much)|as (?:much|many)|the (?:amount|number))\\b', 頭, re.I)
        if not 數 and (not mm):
            if _期名(s)[0] and re.search('\\d', s):
                return None
            continue
        if '%' in s or re.search('(?i)\\b(?:increased|decreased|rose|fell|grew|dropped|went up|went down) by\\b', s):
            return None
        if mm and re.search('(?i)\\b(?:more|fewer|less|lower|higher)\\b', s):
            return None
        if len(數) == 1 and (not mm) and (not 尾) and re.search('\\b(?:had|owned|offered|kept|held|already had)\\b', s) and re.search('\\bbefore (?!lunch)', s):
            if 基 is not None:
                return None
            基 = _值(數[0][0])
            基物 = set(re.findall('[a-z]+', s[數[0][2]:數[0][2] + 30])[:3])
            continue
        L, mL = _期名(頭)
        if L is None:
            if not 序 and (not mm) and (len(數) == 1):
                L = '起'
            else:
                return None
        前 = 序[-1] if 序 else None
        if _序詞.search(L):
            if 前 in _月們 and L.endswith('month'):
                L = _月們[(_月們.index(前) + 1) % 12]
            else:
                匿 += 1
                L = f'匿{匿}'
        elif _前詞.search(L):
            return None
        if L in 序:
            pass
        else:
            序.append(L)

        def 參照(t):
            R, _ = _期名(t)
            if R is None or _前詞.search(R) or (re.search('\\b(?:previous|prior|before)\\b', t) and R is None):
                return 前
            if R not in 序 or R == L:
                if R != L and 前 and 前.startswith('匿'):
                    return 前
                if R != L and R not in 序:
                    序.append(R)
                    return R
                return None
            return R
        if mm:
            k = _倍值(mm.group(1))
            if k is None:
                return None
            if len(數) != (1 if re.match('\\d|' + _數詞RX, mm.group(1), re.I) else 0):
                return None
            mas = re.search('(?i)\\bas (?:much|many)(?: [a-z]+)? as (.+)$', 頭)
            if mas:
                R = 參照(mas.group(1))
            else:
                R = 參照(尾) if 尾 else 前
            if R is None or R == L:
                return None
            關.append((L, R, '乘', k))
            continue
        if len(數) != 1:
            return None
        n, a, b = 數[0]
        v = _值(n)
        if v is None:
            return None
        後 = s[b:b + 40]
        if 錢 is None:
            錢 = '$' in s[max(0, a - 1):b]
        elif 錢 != ('$' in s[max(0, a - 1):b]):
            return None
        md = re.match('\\s*(?:([a-z]+(?: [a-z]+)?) )?(more|fewer|less|lower|higher|greater|extra)\\b', 後, re.I)
        if 尾:
            if not md:
                return None
            R = 參照(尾)
            if R is None or R == L:
                return None
            sg = -1 if md.group(2).lower() in ('fewer', 'less', 'lower') else 1
            關.append((L, R, '加', sg * v))
            if md.group(1) and (not 錢) and (物 is None):
                物 = md.group(1).split()
            continue
        if md:
            return None
        if L in 值 and 值[L] != v:
            return None
        值[L] = v
        if not 錢 and 物 is None:
            物 = re.findall('[a-z]+', 後)[:3]
    if len(序) < 2 or not 關:
        return None
    原值 = dict(值)
    for _ in range(len(關) + 2):
        for a, b, 種, c in 關:
            if b in 值 and a not in 值:
                值[a] = 值[b] + c if 種 == '加' else 值[b] * c
            elif a in 值 and b not in 值:
                值[b] = 值[a] - c if 種 == '加' else 值[a] / c
    for a, b, 種, c in 關:
        if a not in 值 or b not in 值:
            return None
        if 值[a] != (值[b] + c if 種 == '加' else 值[b] * c):
            return None
    if any((x not in 值 or 值[x] < 0 for x in 序)):
        return None
    ql = 問.lower()
    mq = re.match('(?i)how many ([a-z]+(?: [a-z]+)?) (?:did|does|do|were|was|has|have|had|are|is)\\b', 問) or re.match('(?i)what is the total number of ([a-z]+(?: [a-z]+)?) (?=[A-Z]|he |she |they )', 問)
    if mq:
        if 錢:
            return None
        w = mq.group(1).split()
        if not 物 or not any((_同(a, b) for a in w for b in 物)):
            return None
        if 基 is not None and (not any((_同(a, b) for a in w for b in 基物))):
            return None
    elif re.search('\\b(?:how much|amount|earned|made|taken in|take in|how many dollars)\\b', ql):
        if not 錢:
            return None
    else:
        return None
    if 基 is not None:
        if not re.search('\\bnow\\b', ql) or re.search('\\b(?:more|fewer|less|than)\\b', ql):
            return None
        for s in 段們:
            if re.search('\\bbefore (?!lunch)', s):
                continue
            if re.search('\\b(?:sold|lost|gave|removed|donated|spent|used|ate|broke|threw|retired|discarded)\\b', s):
                return None
            if (_數位(s) or re.search(_倍RX, s)) and (not re.search('\\b(?:added|adds|planted|bought|introduced|got|received|acquired|built|made|collected|displayed|purchased)\\b', s)):
                return None
        v = 基 + sum((值[x] for x in 序))
        return _ok(v, [f'短句：起始 {基}；' + '；'.join((f'{x} 加 {值[x]}' for x in 序)), f"所求：{基}＋{'＋'.join((str(值[x]) for x in 序))}＝{v}"])
    if re.search(_總RX, ql):
        mk = re.search('\\b(?:over|across) (?:the )?(two|three|four|both|\\d+) ', ql)
        if mk:
            k = {'both': 2}.get(mk.group(1)) or _值(mk.group(1))
            if k != len(序):
                return None
        if 'weekend' in ql and len(序) != 2:
            return None
        v = sum((值[x] for x in 序))
        __import__('事實旁路').吐表(q, 'A1四十六:期段鏈合計', lambda: _期段合計表(序, 值, 關, 原值))
        return _ok(v, ['短句：' + '；'.join((f'{x}＝{值[x]}' for x in 序)), '等式：' + '；'.join((f"{a}＝{b}{('＋' if 種 == '加' and c >= 0 else '−' if 種 == '加' else '×')}{(abs(c) if 種 == '加' else c)}" for a, b, 種, c in 關)), f"所求：合計＝{'＋'.join((str(值[x]) for x in 序))}＝{v}"])
    Q, _ = _期名(問)
    if Q and Q in 值 and (not re.search('\\b(?:more|fewer|less|than|difference)\\b', ql)):
        return _ok(值[Q], ['短句：' + '；'.join((f'{x}＝{值[x]}' for x in 序)), f'所求：{Q}＝{值[Q]}'])
    return None
_停 = {'each', 'apiece', 'in', 'per', 'and', 'into', 'inside', 'plus', 'to', 'on', 'at', 'for', 'that', 'which'}
_泛物 = {'item', 'thing', 'object'}

def 盒裝合計寬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = ' '.join(陳)
    mq = re.match('(?i)how many ((?:[a-z]+ ){0,2}?[a-z]+) (?:are|does|did|is|do|were|will|has|have|can)\\b', 問)
    if not mq or not re.search('(?i)\\b(?:in all|altogether|in total|total|together|have|now|combined)\\b', 問):
        return None
    if re.search('(?i)\\b(?:more|fewer|less|than|difference)\\b', 問):
        return None
    Y = mq.group(1).split()[-1]
    if re.match('(?i)how many [a-z]+ and [a-z]+\\b', 問):
        return None
    組 = []
    用 = set()
    for m in re.finditer(f'\\b(\\d+|a single|one|a|an) ((?:[a-z]+ ){{0,2}}?)([a-z]+) (?:of [a-z]+(?: [a-z]+)? )?(?:(?:that|which) (?:each )?)?(?:with|containing|holding|carrying|carry|carries|contain|contains|hold|holds|having|of) (\\d+) ', 文):
        n = m.group(1)
        C = m.group(3)
        if C in ('of', 'with') or re.fullmatch('\\d+', C):
            continue
        k = Fraction(m.group(4))
        rest = 文[m.end():]
        ws = []
        for w in re.findall('[a-z-]+|[^a-z\\s-]', rest[:60]):
            if w in _停 or not re.fullmatch('[a-z-]+', w) or len(ws) >= 3:
                break
            ws.append(w)
        if not ws:
            continue
        X = ws[-1]
        after = rest[len(' '.join(ws)):].strip()
        單 = n in ('a single', 'one', 'a', 'an', '1')
        每 = re.match('(?:each|apiece|per [a-z]+|in each|in every)\\b', after) or re.search('\\b(?:that|which) each\\b', m.group(0)) or re.search('\\beach (?:carry|contain|hold|have)', m.group(0))
        if not (單 or 每):
            continue
        N = Fraction(1) if 單 and (not re.fullmatch('\\d+', n)) else Fraction(n)
        if not 單 and N == 1:
            pass
        組.append((N, C, k, X))
        if re.fullmatch('\\d+', n):
            用.add(m.start(1))
        用.add(m.start(4))
    for m in re.finditer('\\b(\\d+) ((?:[a-z]+ ){0,2}?)([a-z]+) (?:into|in) (?:a single|one|a|an) (?:[a-z]+ )?[a-z]+\\b', 文):
        if m.start(1) in 用:
            continue
        組.append((Fraction(1), '單', Fraction(m.group(1)), m.group(3)))
        用.add(m.start(1))
    if len(組) < 2:
        return None
    for n, a, b in _數位(文):
        if a not in 用:
            return None
    if any((_同(C, Y) for N, C, k, X in 組)):
        return None
    同字 = any((_同(X, Y) for N, C, k, X in 組))
    for N, C, k, X in 組:
        if not (_同(X, Y) or (not 同字 and (_單(Y) in _泛物 or _A42()._同快查(_單(X), _單(Y)))) or (not 同字 and ' ' in mq.group(1) and (os.environ.get('A1五十三') != '0') and (_A42()._同快查(_單(X), mq.group(1).lower()) or _A42()._同快查(X.lower(), mq.group(1).lower())))):
            return None
    v = sum((N * k for N, C, k, X in 組))
    return _ok(v, ['短句：' + '；'.join((f'{N} {C}×{k} {X}' for N, C, k, X in 組)), f"所求：{'＋'.join((str(N * k) for N, C, k, X in 組))}＝{v}"])

def 總量減每份寬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = ' '.join(陳)
    if len(_數位(文)) != 3 or _數位(問):
        return None
    m1 = re.search(f'\\b(?:has|have|had|bought|collected|got|received|owns|purchased) (\\d+) ([a-z]+)(?: of ((?:wrapping |gift |masking |duct |sticky )?[a-z]+))?\\b([^.]*?)\\b(?:among|to|across|between|for|into|on)(?: (?:tie|make|decorate|wrap|fill|cover|share with|give to))? (\\d+) (?:[a-z]+ )?([a-z]+)\\b', 文)
    if not m1 or not re.search('\\b(?:equally|evenly)\\b', m1.group(4)):
        return None
    N, U, X, K, C = (Fraction(m1.group(1)), m1.group(2), m1.group(3), Fraction(m1.group(5)), m1.group(6))
    m2 = re.search('\\b(?:each|every) ([a-z]+) (?:will )?(?:uses?|needs?|takes?|requires?|is supposed to get|gets?|get|should get|is to get|will get|use|need|take|require) (\\d+) ([a-z]+)\\b', 文)
    if not m2 or not _同(m2.group(1), C) or (not _同(m2.group(3), U)):
        return None
    M = Fraction(m2.group(2))
    mq = re.match(f'(?i)how many ([a-z]+)(?: of ((?:[a-z]+ )?[a-z]+))? (?:will|would|are|is|does|do)\\b[^?]*\\b(?:left|remain|remaining|unused|left over|leftover)\\b', 問)
    if not mq or not _同(mq.group(1), U) or (mq.group(2) and (not (X and _同(mq.group(2).split()[-1], X.split()[-1])))):
        return None
    v = N - K * M
    if v < 0:
        return None
    return _ok(v, [f'短句：{U} 有 {N}；{K} {C}，每 {C} {M}', f'所求：{N}−{K}×{M}＝{v}'])
_免RX = '\\b(?:free of charge|for free|complimentary|cost (?:(?:her|him|them|me|us) )?nothing|at no (?:cost|charge)|no charge|free|waives? the fee)\\b'

def 部分免費寬二(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = ' '.join(陳)
    數 = _數位(文)
    if len(數) != 3 or _數位(問):
        return None
    m = re.search('\\b(\\d+) ((?:[a-z-]+ ){0,2}?)([a-z]+) (?:that cost|which cost|costing|priced at|at|for|cost) \\$(\\d+(?:\\.\\d+)?)(?: (?:per [a-z]+|each|apiece|a [a-z]+))?', 文)
    if not m:
        return None
    if len(_名們(文 + ' ' + 問)) > 1:
        return None
    N, X, P = (Fraction(m.group(1)), m.group(3), Fraction(m.group(4)))
    mper = re.search('per ([a-z]+)', m.group(0))
    if mper and (not _同(mper.group(1), X)):
        return None
    後 = 文[m.end():]
    if not re.search(_免RX, 後, re.I):
        return None
    mk = re.search('\\b(\\d+)\\b', 後)
    if not mk:
        return None
    K = Fraction(mk.group(1))
    句 = 後[mk.start():]
    句 = re.split('[.;]', 句)[0]
    mw = re.search('\\bwaives? the fee for (\\d+)\\b', 後)
    if not (re.search(_免RX, 句, re.I) or mw):
        return None
    if mw and Fraction(mw.group(1)) != K:
        return None
    kx = re.match('\\d+ (?:of (?:them|those|the|these)\\b(?: ([a-z]+))?|([a-z]+))', 句)
    kw = kx and (kx.group(1) if kx.group(1) not in (None, 'are', 'is', 'were', 'come', 'cost', 'given') else None) or (kx and kx.group(2))
    if not kx or (kw and (not _同(kw, X))):
        return None
    if not re.search('(?i)\\b(?:pay|pays|paid|spend|spends|spent|cost|owe|owes|payment|total amount|how many dollars)\\b', 問):
        return None
    if not 0 < K < N:
        return None
    v = (N - K) * P
    return _ok(v, [f'短句：{N} {X}，每 {P}；{K} 免費', f'所求：({N}−{K})×{P}＝{v}'])
_減RX = '\\b(?:shorter|reduced|shortened|decrease|decreased|removed|cut (?:down|off)?|trimmed|less)\\b'
_長單 = '(?:inches|inch|feet|foot|yards?|meters?|metres?|centimeters?|millimeters?|kilometers?|miles?|cm|m)'

def 縮短百分比寬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = ' '.join(陳)
    全 = 文 + ' ' + 問
    數 = _數位(全)
    if len(數) != 2:
        return None
    mp = re.search('(\\d+(?:\\.\\d+)?)%', 全)
    mn = re.search(f'(?<![\\d.])(\\d+(?:\\.\\d+)?) ({_長單})\\b', 全)
    if not mp or not mn:
        return None
    if not re.search(_減RX, 全, re.I):
        return None
    if re.search('\\b(?:longer|increased|extended|grew|stretched)\\b', 全, re.I):
        return None
    P = Fraction(mp.group(1)) / 100
    N = Fraction(mn.group(1))
    if not 0 < P < 1:
        return None
    ql = 問.lower()
    if mn.start() >= len(文):
        return None
    if re.search('(?i)\\bbefore (?:that|this|then)\\b|\\bearlier\\b', 文):
        return None
    for w in re.findall("(?i)\\bthe ([a-z]+)(?:'s| now| after| is| was)\\b|\\bof the (?:remaining )?([a-z]+)\\b", 問):
        w = (w[0] or w[1]).lower()
        if w in ('length', 'cut', 'alteration', 'modification', 'change'):
            continue
        if not re.search(f"(?i)\\b{re.escape(w.rstrip('s'))}", 文):
            return None
    for u in re.findall(f'(?i)\\b({_長單})\\b', 問):
        if not _同(u, mn.group(2)):
            return None
    問原 = re.search('\\b(?:originally|original|initial|initially|before|prior|at first|at the start|used to be)\\b', ql)
    問今 = re.search('\\b(?:now|final|after|remaining|currently|left|new length)\\b', ql)
    前文 = 文[max(0, mn.start() - 60):mn.start()]
    後文 = 文[mn.end():mn.end() + 30]
    N是今 = re.search('\\b(?:now|currently|current)\\b', 前文 + ' ' + 後文) or re.search('(?i)\\b(?:after|following)\\b', 文[:mn.start()])
    N是原 = re.search('\\b(?:initially|originally|original|measuring|was|measured|had|spanned)\\b', 前文 + ' ' + 後文) and (not N是今)
    if 問原 and (not 問今) and N是今:
        v = N / (1 - P)
        return _ok(v, [f'短句：現在 {N}；減了 {P}', f'等式：原本×(1−{P})＝{N} → 原本＝{v}'])
    if 問今 and (not 問原) and N是原:
        v = N * (1 - P)
        return _ok(v, [f'短句：原本 {N}；減 {P}', f'所求：{N}×(1−{P})＝{v}'])
    if re.search("\\b(?:how long is|what is the [a-z]+'s length|length of the remaining)\\b", ql) and N是原 and (not 問原):
        v = N * (1 - P)
        return _ok(v, [f'短句：原本 {N}；減 {P}', f'所求：{N}×(1−{P})＝{v}'])
    return None

def 錢分數再花(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = ' '.join(陳)
    if len(_名們(文 + ' ' + 問)) > 1:
        return None
    數 = _數位(文)
    if len(數) != 3 or _數位(問):
        return None
    m0 = re.search('\\b(?:had|has|started with|started out with|earned|got|received|was given|saved|made|began with) \\$(\\d+(?:\\.\\d+)?)', 文)
    mf = re.search(f'\\b(?:spent|used|donated|gave|bought [a-z ]+? for|purchased [a-z ]+? with|paid) ({_分RX}) of (?:it|that money|the money|that|(?:her|his|their) (?:money|earnings|savings|allowance|gift|cash|paycheck|salary|wages))\\b', 文)
    mk = re.search('\\b(?:then|afterwards?|later|after that)\\b[^.]*?(?:\\b(?:spent|paid|used|gave) (?:another )?|(?<=then) )\\$(\\d+(?:\\.\\d+)?)', 文)
    if not (m0 and mf and mk) or not m0.start() < mf.start() < mk.start():
        return None
    if not re.search('(?i)\\b(?:how much|what amount|how many dollars|amount)\\b', 問) or not re.search('(?i)\\b(?:left|remain|remaining|still|now)\\b', 問):
        return None
    N, F, K = (Fraction(m0.group(1)), _倍值(mf.group(1)), Fraction(mk.group(1)))
    if F is None or not 0 < F < 1:
        return None
    v = N - F * N - K
    if v < 0:
        return None
    return _ok(v, [f'短句：起 {N}；用 {F}×{N}＝{F * N}；再付 {K}', f'所求：{N}−{F * N}−{K}＝{v}'])

def 倍後加(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = ' '.join(陳)
    if len(_數位(文)) != 1 or len(_數位(問)) != 1:
        return None
    m = re.search(f"\\b([A-Z][a-z]+)'s (age|height) is ({_倍RX})(?: (?:of|that of))? ([A-Z][a-z]+)'s \\2\\b", 文, re.I)
    if m:
        A, 屬, k, B = (m.group(1), m.group(2).lower(), _倍值(m.group(3)), m.group(4))
        if 屬 == 'age':
            mn = re.search(f'\\b(?:If |if )?{B} is (\\d+) years? old\\b', 文)
            mq = re.match(f'(?i)how old will {A} be in (\\d+) years\\?$', 問)
        else:
            mn = re.search(f'\\b(?:If |if )?{B} is (\\d+(?:\\.\\d+)?) ([a-z]+) tall\\b', 文)
            mq = re.match(f'(?i)how tall will {A} be after growing (\\d+(?:\\.\\d+)?) more ([a-z]+)\\?$', 問)
            if mn and mq and (not _同(mn.group(2), mq.group(2))):
                return None
        if not (mn and mq) or k is None:
            return None
        N, K = (Fraction(mn.group(1)), Fraction(mq.group(1)))
        v = k * N + K
        return _ok(v, [f'短句：{A}＝{k}×{B}；{B}＝{N}', f'所求：{k}×{N}＋{K}＝{v}'])
    m = re.search(f'\\b(?:has|have|uses|use|grows|holds) ({_倍RX}) as (?:many|much) ([a-z]+) as ([a-z]+)\\b', 文)
    if not m:
        return None
    k, Ax, Bx = (_倍值(m.group(1)), m.group(2), m.group(3))
    mn = re.search(f'\\b(?:there are|calls for|has|uses|needs) (\\d+) (?:([a-z]+) of )?([a-z]+)\\b', 文[m.end():])
    if not mn or not _同(mn.group(3), Bx) or k is None:
        return None
    mq = re.match(f'(?i)how many (?:([a-z]+) of )?([a-z]+)\\b[^?]*\\bafter (?:planting|adding|buying|getting|putting in|growing) (\\d+) (?:more|extra)(?: ([a-z]+))?(?: of ([a-z]+))?\\b[^?]*\\?$', 問)
    if not mq or not _同(mq.group(2), Ax):
        return None
    if mq.group(4) and (not (_同(mq.group(4), Ax) or (mn.group(2) and _同(mq.group(4), mn.group(2))))):
        return None
    if (mq.group(1) or mn.group(2)) and (not (mq.group(1) and mn.group(2) and _同(mq.group(1), mn.group(2)))):
        return None
    N, K = (Fraction(mn.group(1)), Fraction(mq.group(3)))
    v = k * N + K
    return _ok(v, [f'短句：{Ax}＝{k}×{Bx}；{Bx}＝{N}', f'所求：{k}×{N}＋{K}＝{v}'])
_入動 = '(?:gave|gives|handed|hands|passed|sent|brought)'
_出動 = '(?:carried off|took|takes|dropped|lost|loses|rolled|wandered off|ran away|ruined|rotten|borrowed|borrow|keep|take|ate|eaten|broke|broken|spoiled|stolen|gave|gives|sold|donated|used|flew away|escaped|went missing|melted|popped|spilled)'

def 單人帳模擬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    if len(陳) < 3:
        return None
    名 = _名們(' '.join(陳))
    m0 = re.match(f'(?:[A-Z][a-z]+ ){{0,1}}?([A-Z][a-z]+) (?:keeps|has|had|began the day with|began with|started out with|started with|started (?:a|her|his) [a-z]+ with|collects|collected|picked|opened (?:her|his) collection with|owns|owned) (\\d+) ((?:[a-z]+ ){{0,2}}?[a-z]+?)(?:\\b(?: (?:on|in|from|at)\\b.*)?)\\.?$', 陳[0])
    if not m0 or m0.group(1) not in 名:
        return None
    S, 帳, X = (m0.group(1), Fraction(m0.group(2)), m0.group(3).split()[-1])
    起 = 帳
    過程 = [f'短句：{S} 起始 {帳} {X}']
    代 = '(?:him|her|them)'
    for s in 陳[1:]:
        數 = _數位(s)
        mf = re.search(f"\\b(half|{_分RX}) of (?:{S}'s|her|his|their|the) (?:remaining )?([a-z]+)(?: (?:that remained|(?:he|she|they) had left|left))?\\b", s, re.I)
        mk = re.search(f'\\b({_倍RX}) (?:that number of|that many|the amount (?:she|he|they) (?:began|started) with|as many [a-z ]+? as {S} already (?:owned|had)|what (?:she|he) had)\\b', s, re.I)
        主語 = re.match(f'(?:[A-Z][a-z]+(?: [a-z]+){{0,3}}, )?(?:His|Her|Their|A|An|The|One night a|{S}|He|She|They|[A-Z][a-z]+)\\b', s)
        if mf:
            F = _倍值(mf.group(1))
            if F is None or not 0 < F < 1 or (not _同(mf.group(2), X) and mf.group(2) not in ('cards', 'books')):
                if F is None or not 0 < F < 1:
                    return None
            if len(數) != (1 if re.match('\\d', mf.group(1)) else 0):
                return None
            if not re.search(f'\\b{_出動}\\b', s):
                return None
            減 = 帳 * F
            過程.append(f'短句：{mf.group(0)} → 帳 {帳}−{F}×{帳}＝{帳 - 減}')
            帳 -= 減
            continue
        if mk:
            k = _倍值(re.sub('\\s+', ' ', mk.group(1)))
            if k is None or len(數) != (1 if re.match('\\d|' + _數詞RX, mk.group(1), re.I) else 0):
                return None
            if not re.search(f'\\b{_入動} (?:{代}|{S})\\b', s) or re.match(f'(?:{S}|He|She)\\b', s):
                return None
            base = 起 if re.search('began|started|already', mk.group(0)) else 帳
            if re.search('that number|that many', mk.group(0)):
                base = 帳
            過程.append(f'短句：收到 {k}×{base}＝{k * base} → 帳 {帳 + k * base}')
            帳 += k * base
            continue
        mg = re.search(f"\\b({_分RX}) of (?:her|his|their|[A-Z][a-z]+'s) (\\d+) ", s, re.I) if os.environ.get('新錯研究_分數所有格') != '0' else None
        if mg and len(數) == 1 + bool(re.match('\\d', mg.group(1))) and re.search(f'\\b{_入動} (?:{代}|{S})\\b', s) and (not re.match(f'(?:{S}|He|She)\\b', s)):
            F = _倍值(mg.group(1))
            if F is None or not 0 < F < 1:
                return None
            收 = F * Fraction(mg.group(2))
            if 收.denominator != 1:
                return None
            帳 += 收
            過程.append(f'短句：收到 {mg.group(1)} of {mg.group(2)}＝{F}×{mg.group(2)}＝{收} → 帳 {帳}')
            continue
        if len(數) != 1:
            return None
        K = _值(數[0][0])
        if os.environ.get('A1五十九') != '0':
            m末 = re.search('\\b(?:(?:only |just )?(?:had|has|have) \\d+(?: ([a-z]+))? left|(?:was|is|were) left with \\d+(?: ([a-z]+))?|(?:only |just )?(?:had|has) \\d+(?: ([a-z]+))? remaining)\\b', s)
            if m末:
                物末 = m末.group(1) or m末.group(2) or m末.group(3)
                if 物末 and (not _同(物末, X)) and (物末 not in ('of', 'in', 'on', 'at', 'after', 'now', 'and')):
                    return None
                帳 = K
                過程.append(f'短句：末量句 → 帳＝{K}（之後同物事件從這裡往下接）')
                continue
        後 = s[數[0][2]:數[0][2] + 30]
        if not re.match(f'\\s*(?:of them|(?:[a-z]+ ){{0,2}}?{(re.escape(X[:-1]) if len(X) > 3 else X)})', 後):
            return None
        if re.search(f'\\b{_入動} (?:{代}|{S})\\b', s) and (not re.match(f'(?:{S}|He|She)\\b', s)):
            帳 += K
            過程.append(f'短句：收到 {K} → 帳 {帳}')
        elif re.search(f'\\b{_出動}\\b', s):
            if os.environ.get('A1五十一') != '0' and re.search('\\b(?:gave|gives|handed|hands|passed|sent|sold|donated)\\b', s) and (not re.match(f'(?:[A-Z][a-z]+(?: [a-z]+){{0,3}}, )?(?:{S}|He|She|They|Then (?:he|she|they|{S}))\\b', s)):
                return None
            帳 -= K
            過程.append(f'短句：失去 {K} → 帳 {帳}')
        else:
            return None
    mq = re.match(f'(?i)how many (?:(?:good|undamaged|unbroken|healthy|fresh) )?((?:[a-z]+ )?[a-z]+) does ({S}|he|she) (?:still )?(?:have|own|finish with|end up with|keep)(?: (?:now|left|in the end|remaining|at the end))?\\?$', 問)
    if not mq or not _同(mq.group(1).split()[-1], X):
        return None
    if 帳 < 0 or 帳.denominator != 1:
        return None
    return _ok(帳, 過程 + [f'所求：{S} 的 {X}＝{帳}'])

def 兩處減賣(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = ' '.join(陳)
    if len(_數位(文)) != 3:
        return None
    m = re.search('\\bhas (\\d+) ((?:[a-z]+ )?[a-z]+) (on|in|at) the ((?:[a-z]+ )?[a-z]+),? (?:while|and) (\\d+) (?:more )?(?:are|is) still (?:on|in|at) the ((?:[a-z]+ )?[a-z]+)\\b', 文)
    ms = re.search('\\bhas sold (\\d+) (?:((?:[a-z]+ )?[a-z]+) )?from the ((?:[a-z]+ )?[a-z]+)\\b', 文)
    if not m or not ms or ms.group(3) != m.group(4) or (ms.group(2) and (not _同(ms.group(2).split()[-1], m.group(2).split()[-1]))):
        return None
    mq = re.match('(?i)how many more ((?:[a-z]+ )?[a-z]+) are left to be sold\\?$', 問)
    if not mq or not _同(mq.group(1).split()[-1], m.group(2).split()[-1]):
        return None
    N, M, K = (Fraction(m.group(1)), Fraction(m.group(5)), Fraction(ms.group(1)))
    if K > N:
        return None
    v = N + M - K
    return _ok(v, [f'短句：{m.group(4)} {N}＋{m.group(6)} {M}；賣 {K}', f'所求：{N}＋{M}−{K}＝{v}'])

def 倍關係合計(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = ' '.join(陳)
    ql = 問.lower()
    if not re.search('\\b(?:both|altogether|combined|in total|total|together|in all|these (?:two )?(?:activities|tasks|jobs)|(?:entire|whole|complete) job)\\b', ql):
        return None
    if len(_數位(文)) != (1 if not re.search('\\b(?:\\d+|' + _數詞RX + ') times\\b', 文) else 2) or _數位(re.sub('\\b(?:the )?two\\b', '', 問)):
        return None
    if len(re.findall(f'(?i)\\b{_倍RX}\\b', 文)) != 1:
        return None
    if re.search('(?i)\\b(?:this|last|next) (?:year|season|month|week)\\b|\\b(?:today|yesterday)\\b', 文):
        return None
    m = re.search(f'\\b(?:takes|needs|spends|requires|took|needed|spent|required) (\\d+) (minutes|hours|days|seconds)\\b[^.]*?\\band (?:(?:needs|takes|spends|requires) )?({_倍RX}) (?:that (?:amount of time|long|time|amount|many [a-z]+)|as long|as much time)\\b', 文)
    if not m and len(陳) == 2:
        m = re.search(f'\\b(?:in|takes|needs|spends|requires|takes [a-z]+) (\\d+) (minutes|hours|days|seconds)\\b', 陳[0])
        m2 = re.search(f'\\b(?:takes|requires|needs)(?: (?:him|her|them))? ({_倍RX}) (?:as long|as much time|that amount of time|the [a-z]+ time)\\b', 陳[1])
        if m and m2 and (not _數位(陳[1])) and (len(_數位(陳[0])) == 1):
            U = m.group(2)
            if not re.match(f'(?i)(?:how many {U}|what is the total number of {U}|how long does the (?:entire|whole|complete) job)\\b', 問):
                return None
            N, k = (Fraction(m.group(1)), _倍值(m2.group(1)))
            if k is None:
                return None
            v = N + k * N
            return _ok(v, [f'短句：第一件 {N} {U}；第二件 {k}×{N}', f'所求：{N}＋{k * N}＝{v}'])
        m = None
    if m:
        U = m.group(2)
        mq = re.match(f'(?i)(?:how many {U}|what is the combined time|in total, how much time|how much time)\\b', 問)
        if not mq:
            return None
        N, k = (Fraction(m.group(1)), _倍值(m.group(3)))
        if k is None:
            return None
        v = N + k * N
        return _ok(v, [f'短句：第一件 {N} {U}；第二件 {k}×{N}', f'所求：{N}＋{k * N}＝{v}'])
    m = re.search(f'\\b([A-Z][a-z]+(?: [A-Z][a-z]+)*) (?:contains|has|holds) ({_倍RX}) the number of ([a-z]+) (?:as|that) ([A-Z][a-z]+(?: [A-Z][a-z]+)*)\\b', 文)
    if not m:
        return None
    mn = re.search(f'\\b{m.group(4)} (?:has|contains|holds) (\\d+) ([a-z]+)\\b', 文)
    if not mn or not _同(mn.group(2), m.group(3)):
        return None
    mq = re.match(f'(?i)how many ([a-z]+)\\b[^?]*\\b(?:in total|altogether|combined|in all)\\b[^?]*\\b(?:two|both)\\b', 問)
    if not mq or not _同(mq.group(1), m.group(3)):
        return None
    N, k = (Fraction(mn.group(1)), _倍值(m.group(2)))
    if k is None:
        return None
    v = N + k * N
    return _ok(v, [f'短句：{m.group(4)}＝{N}；{m.group(1)}＝{k}×{N}', f'所求：{N}＋{k * N}＝{v}'])

def 單價加一件(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = ' '.join(陳)
    if len(_數位(文)) != 3 or _數位(問) or len(_名們(文 + ' ' + 問)) > 1:
        return None
    m = re.search('\\b(\\d+) ((?:[a-z-]+ ){0,2}?)([a-z]+) (?:that cost|which cost|costing|priced at|at|for) \\$(\\d+(?:\\.\\d+)?) ?(?:each|apiece|per [a-z]+|a piece)\\b', 文)
    if not m:
        return None
    m2 = re.search('\\b(?:an?|one) \\$(\\d+(?:\\.\\d+)?) ([a-z]+)\\b', 文[m.end():])
    if not m2:
        return None
    if re.search('\\b(?:discount|off|refund|returned|change|left|remain|coupon|sale|profit|earn|earned|sell|sells|sold|revenue|each)\\b', 文[:m.start()] + ' ' + 文[m.end():] + ' ' + 問, re.I):
        return None
    if not re.search('(?i)\\b(?:spend|spent|pay|pays|paid|total cost|total amount|cost|how much money)\\b', 問):
        return None
    N, P, Q = (Fraction(m.group(1)), Fraction(m.group(4)), Fraction(m2.group(1)))
    v = N * P + Q
    return _ok(v, [f'短句：{N} {m.group(3)}×{P}；{m2.group(2)} {Q}', f'所求：{N}×{P}＋{Q}＝{v}'])

def 速度面積寬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = ' '.join(陳)
    if os.environ.get('A1五十三') != '0':
        文 = re.sub('\\b(\\d+|an?|one) hours? and (\\d+) minutes?\\b', lambda m: f'{(1 if not m.group(1).isdigit() else int(m.group(1))) * 60 + int(m.group(2))} minutes', 文)
        文 = re.sub('\\bthe long way\\b', 'the length', 文)
        文 = re.sub('\\bthe short way\\b', 'the width', 文)
        for m in list(re.finditer('\\bthe ([a-z]+) ([a-z]+)\\b', 文)):
            A, B = (m.group(1), m.group(2))
            if A not in ('length', 'width', 'area', 'long', 'short', 'full', 'entire', 'whole') and len(re.findall(f"\\bthe {B}\\b|\\b{B}'s\\b", 文 + ' ' + 問)) >= 1 and (not re.search(f'\\bthe (?!{A}\\b)[a-z]+ {B}\\b', 文 + ' ' + 問)):
                文 = re.sub(f'\\bthe {A} {B}\\b', f'the {B}', 文)
    if len(_數位(文)) != 3 or _數位(問):
        return None
    mv = re.search('\\b(\\d+(?:\\.\\d+)?) (?:mph|miles per hour|miles an hour)\\b', 文)
    if not mv:
        return None
    新53 = os.environ.get('A1五十三') != '0'
    if not re.search('(?i)\\b(?:area|square miles)\\b', 問) and (not (新53 and re.search('(?i)\\bhow many acres (?:does|is|will) the [a-z]+ (?:cover|measure|span)\\b', 問))):
        return None
    import 英文樣板_A1四十五 as A45
    英畝 = os.environ.get('A1五十三') != '0' and re.search('(?i)\\bacres?\\b', 問)
    if not 英畝:
        if A45.未知單位(問):
            return None
        for m in re.finditer('(?i)\\b(?:in|how many) ((?:square |cubic )?[a-z]+)', 問):
            x = m.group(1).lower()
            if x.split()[0] in A45._非單位:
                continue
            if x != 'square miles':
                return None
        if any((A45.是單位(w) for w in re.findall('(?i)\\b[a-z]+\\b', 問) if len(w) > 2 and w.lower() not in ('square', 'miles', 'mile', 'area', 'the', 'what'))):
            return None
    if len(_名們(文)) > 1 or re.search('(?i)\\b(?:takes over|took over|another|instead|visitor|friend|guest|stranger|someone|arrives)\\b', 文):
        return None
    物們 = set()
    for m in re.finditer("(?i)\\b(?:length|width|area) of the ([a-z]+)\\b|\\bthe ([a-z]+)'s (?:length|width|area)\\b|\\b(?:does|is) the ([a-z]+) (?:cover|measure)\\b|\\bthe ([a-z]+) (?:lengthwise|widthwise)\\b|\\b(?:crossing|across|cross|along) the (?!length\\b|width\\b|full\\b|entire\\b|whole\\b)([a-z]+)\\b", 文 + ' ' + 問):
        w = next((g for g in m.groups() if g))
        if w.lower() in ('length', 'width', 'full', 'long', 'short', 'entire', 'whole'):
            continue
        物們.add(_單(w))
    if len(物們) != 1:
        return None
    換 = None
    if 英畝:
        物 = next(iter(物們))
        u, 排, _ = A45.所求單位(問, ('in尾', 'in任', 'how many'), 平方=True, 剝=True, 目標=物)
        if 排 == '多' or not u or A45.未知單位(問, 目標=物) or (not re.fullmatch('(?i)acres?', u)):
            return None
        import 英文樣板_A1四十 as A40
        面 = [(b, val) for (a, b), val in A40._換算圖().items() if a == A40._u(u) and b.startswith('square ')]
        if len(面) != 1:
            return None
        k = A40._比值('mile', 面[0][0][7:])
        if k is None:
            return None
        換 = (k * k / 面[0][1], f'短句：1 mile＝{k} {面[0][0][7:]}；1 acre＝{面[0][1]} {面[0][0]}（知識庫 換算）→ 1 平方哩＝{k * k / 面[0][1]} acres')
    時 = {}
    if os.environ.get('A1四十九') != '0':
        文 = re.sub('\\bbreadth\\b', 'width', 文)
    for s in re.split('(?<=[.;])\\s+|,\\s*(?:but|while|whereas|and)\\s+|\\band\\b', 文):
        for m in re.finditer('\\b(\\d+(?:\\.\\d+)?) (hours?|minutes?)\\b', s):
            邊 = re.findall('\\b(length|width)\\b', s)
            if len(set(邊)) != 1:
                後 = re.search('\\b(length|width)\\b', s[m.end():])
                if not 後:
                    return None
                邊 = [後.group(1)]
            e = 邊[0]
            if e in 時:
                return None
            t = Fraction(m.group(1)) / (60 if m.group(2).startswith('minute') else 1)
            時[e] = t
    if set(時) != {'length', 'width'}:
        return None
    v = Fraction(mv.group(1))
    a = v * 時['length'] * v * 時['width']
    if 換:
        return _ok(a * 換[0], [f"短句：速度 {v} 哩／時；長 {v}×{時['length']}＝{v * 時['length']}；寬 {v}×{時['width']}＝{v * 時['width']}", f'短句：面積＝{a} 平方哩', 換[1], f'所求：{a}×{換[0]}＝{a * 換[0]} acres'])
    return _ok(a, [f"短句：速度 {v} 哩／時；長 {v}×{時['length']}＝{v * 時['length']}；寬 {v}×{時['width']}＝{v * 時['width']}", f'所求：面積＝{a}'])

def 清單加計(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    if len(陳) != 2:
        return None
    ml = re.findall('\\b(\\d+) ((?:[a-z]+ ){0,2}?[a-z]+?)(?=,|\\.| and | in | on | at |$)', 陳[0])
    if len(ml) < 2 or len(_數位(陳[0])) != len(ml):
        return None
    類 = [w.split()[-1] for n, w in ml]
    if not re.search('\\b(?:plans? to|intends? to|expects? to|anticipates?|wants? to|is going to|will)\\b', 陳[1]):
        return None
    ma = re.findall('\\b(\\d+) (?:more |additional |extra )?((?:[a-z]+ ){0,2}?[a-z]+?)(?=,|\\.| and | in | on | to | will |$)', 陳[1])
    if not ma or len(_數位(陳[1])) != len(ma):
        return None
    for n, w in ma:
        if not any((_同(w.split()[-1], c) for c in 類)):
            return None
    mq = re.match('(?i)(?:how many ((?:[a-z]+ ){0,1}[a-z]+) will|what will be the total number of ((?:[a-z]+ ){0,1}[a-z]+))\\b', 問)
    if not mq:
        return None
    新53 = os.environ.get('A1五十三') != '0'
    Yf = (mq.group(1) or (mq.group(2) if 新53 else mq.group(3))).lower()
    Y = Yf.split()[-1]
    if not (_單(Y) in _泛物 or all((_同(c, Y) or _A42()._同快查(_單(c), _單(Y)) for c in 類)) or (re.search(f'\\b{re.escape(Y)}\\b', 陳[0]) and len(set(類)) == 1) or (新53 and all((_同(w.split()[-1], Y) or _A42()._同快查(w.lower(), Yf) for n, w in ml)))):
        if not all((_同(c, Y) for c in 類)):
            return None
    v = sum((Fraction(n) for n, w in ml)) + sum((Fraction(n) for n, w in ma))
    return _ok(v, [f"短句：原有 {'＋'.join((n for n, w in ml))}；加 {'＋'.join((n for n, w in ma))}", f'所求：{v}'])

def 免運差額(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = ' '.join(陳)
    mt = re.search('\\b(?:at least|minimum purchase of|once (?:a|the) cart reaches|orders of|reaches|spend(?:ing)? at least) \\$(\\d+(?:\\.\\d+)?)|\\ba \\$(\\d+(?:\\.\\d+)?) minimum\\b', 文)
    if not mt:
        return None
    T = Fraction(mt.group(1) or mt.group(2))
    項 = re.findall('\\b(\\d+) (?:[a-z]+ ){0,3}?[a-z]+ (?:priced at|at|for|costing|that cost|which cost) \\$(\\d+(?:\\.\\d+)?) ?(?:each|apiece)?', 文)
    if len(項) < 1:
        return None
    數 = _數位(文 + ' ' + 問)
    if len(數) != 1 + 2 * len(項) + (1 if re.search('\\$\\d', 問) else 0):
        return None
    mq = re.search('(?i)\\bhow (?:much|many) more\\b', 問)
    if not mq or (re.search('\\$(\\d+(?:\\.\\d+)?)', 問) and Fraction(re.search('\\$(\\d+(?:\\.\\d+)?)', 問).group(1)) != T):
        return None
    s = sum((Fraction(n) * Fraction(pr) for n, pr in 項))
    v = T - s
    if v <= 0:
        return None
    return _ok(v, [f"短句：門檻 {T}；已買 {'＋'.join((f'{n}×{pr}' for n, pr in 項))}＝{s}", f'所求：{T}−{s}＝{v}'])
_題物 = {'question', 'problem', 'item', 'exercise', 'word', 'answer'}

def 正確率反推寬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = ' '.join(陳)
    if len(_數位(文)) != 2 or _數位(問):
        return None
    m = re.search('\\b(\\d+) ([a-z]+)(?: [a-z]+){0,3}? (?:right|correctly)\\b|\\bcorrectly (?:solving|answering|spelling) (\\d+) ([a-z]+)\\b', 文)
    mp = re.search('\\b(\\d+(?:\\.\\d+)?)%', 文)
    if not m or not mp:
        return None
    N, X = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
    if _單(X) not in _題物:
        return None
    if not re.search('\\b(?:score|scored|grade|mark|points|achieved|earned|got)\\b', 文):
        return None
    mq = re.search('(?i)\\b(?:how many ([a-z]+)\\b[^?]*\\b(?:on|in|did|does|were|was)\\b|total number of ([a-z]+))', 問)
    if not mq or _單(mq.group(1) or mq.group(2)) not in _題物:
        return None
    P = Fraction(mp.group(1)) / 100
    if not 0 < P <= 1:
        return None
    v = Fraction(N) / P
    if v.denominator != 1:
        return None
    return _ok(v, [f'短句：對 {N}＝總數×{P}', f'所求：{N}÷{P}＝{v}'])

def 比例部分寬(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = ' '.join(陳)
    if len(_數位(文)) != 2 or _數位(問):
        return None
    mp = re.search('\\b(\\d+(?:\\.\\d+)?%|\\d+/\\d+) of (?:the |those )?((?:[a-z]+ )?[a-z]+?)(?: who [a-z ]+?)?,? (were|was|said|had|chose|wore|took|[a-z]{2,}ed) ([a-z][a-z -]*?)\\.?$', 文)
    if not mp:
        mp = re.search('\\b(\\d+(?:\\.\\d+)?%|\\d+/\\d+) of (?:the |those )?((?:[a-z]+ )?[a-z]+?)(?: who [a-z ]+?)?,? (were|was|said|had|chose|wore|took|[a-z]{2,}ed) ([a-z][a-z -]*?)(?=\\.)', 文)
    if not mp:
        mo = re.search('\\b(?:Of|Out of|of|out of) the (\\d+) ((?:[a-z]+ )?[a-z]+?)(?: who [a-z ]+?)?, (\\d+(?:\\.\\d+)?%|\\d+/\\d+) (were|was|said|had|chose|wore|took|[a-z]{2,}ed) ([a-z][a-z -]*?)(?=\\.)', 文)
        if not mo:
            return None
        mp = type('M', (), {})()
        _g = {1: mo.group(3), 2: mo.group(2), 3: mo.group(4), 4: mo.group(5)}
        mp.group = lambda i, _g=_g: _g[i]
    P = Fraction(mp.group(1).rstrip('%')) / (100 if mp.group(1).endswith('%') else 1)
    if not 0 < P < 1:
        return None
    X = mp.group(2).split()[-1]
    mn = None
    for m in re.finditer('\\b(\\d+) ((?:[a-z]+ ){0,2}?)([a-z]+)\\b', 文):
        if m.group(0).startswith(mp.group(1)):
            continue
        if _同(m.group(3), X):
            mn = m
            break
    if not mn:
        return None
    N = Fraction(mn.group(1))
    動, 述 = (mp.group(3), mp.group(4).strip())
    ql = 問
    m1 = re.match(f"(?i)how many (?:[a-z]+ )?([a-z]+) (?:were not|was not|weren't|did not|didn't) ([a-z][a-z -]*?)\\?$", ql)
    m2 = re.match('(?i)how many (?:of the )?(?:[a-z]+ )?([a-z]+) (were|was|said|had|chose|wore|took|[a-z]{2,}ed) ([a-z][a-z -]*?)\\?$', ql)
    if m1 and _同(m1.group(1), X):
        qw = m1.group(2).split()
        sw = 述.split()
        if 動 in ('were', 'was'):
            if not re.match("(?i)how many [a-z ]+ (?:were not|was not|weren't)", ql) or qw != sw:
                return None
        elif not (qw and 動.startswith(qw[0][:4]) and (qw[1:] == sw)):
            return None
        v = N * (1 - P)
        if v.denominator != 1:
            return None
        return _ok(v, [f'短句：{X} {N}；{P} {動} {述}', f'所求：不是的＝{N}×(1−{P})＝{v}'])
    if m2 and _同(m2.group(1), X) and (m2.group(2) == 動) and (m2.group(3).strip() == 述):
        v = N * P
        if v.denominator != 1:
            return None
        return _ok(v, [f'短句：{X} {N}；{P} {動} {述}', f'所求：{N}×{P}＝{v}'])
    return None

def 缺席百分比(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = ' '.join(陳)
    if len(_數位(文)) != 2 or _數位(問):
        return None
    mn = re.search('\\b(?:sent out|reserved|booked|prepared for|invited|ordered|expects?|planned for|set up) (\\d+) ([a-z]+)\\b', 文)
    mp = re.search("\\b(\\d+(?:\\.\\d+)?)% of (?:the |those )?[a-z ]+? (?:(?:won't|will not|don't|do not|never|typically|usually) )?(?:show up|stay away|cancel|arrive|come|attend)\\b|(\\d+(?:\\.\\d+)?)% of [a-z ]+? (?:stay away|cancel)\\b", 文)
    if not mn or not mp:
        return None
    seg = 文[mp.start():mp.end() + 5]
    if not re.search("\\b(?:won't|will not|don't|do not|never|stay away|cancel|no-show)\\b", seg):
        return None
    if not re.search('(?i)\\b(?:expect|likely|probably|actually|will (?:come|attend|show)|turn up|show up)\\b', 問):
        return None
    P = Fraction(mp.group(1) or mp.group(2)) / 100
    N = Fraction(mn.group(1))
    v = N * (1 - P)
    if v.denominator != 1 or not 0 < P < 1:
        return None
    return _ok(v, [f'短句：{N}；不來 {P}', f'所求：{N}×(1−{P})＝{v}'])

def 多項單價合計(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = ' '.join(陳)
    if _數位(問) or len(_名們(文 + ' ' + 問)) > 1:
        return None
    if re.search('(?i)\\b(?:discount|off|refund|change|left|remain|coupon|sale|profit|sell|sells|sold|tax|tip|budget|save|saved)\\b', 文 + ' ' + 問):
        return None
    項 = list(re.finditer('\\b(\\d+) ((?:[a-z-]+ ){0,3}?)([a-z]+) (?:at|for|costing|priced at) \\$(\\d+(?:\\.\\d+)?) ?(?:each|apiece|a piece|per [a-z]+)\\b', 文))
    if len(項) < 2:
        return None
    for m in 項:
        mper = re.search('per ([a-z]+)', m.group(0))
        if mper and (not (_同(mper.group(1), m.group(3)) or mper.group(1) in ('bundle', 'box', 'item', 'piece'))):
            return None
    吃 = {m.start(1) for m in 項} | {m.start(4) - 1 for m in 項} | {m.start(4) for m in 項}
    for n, a, b in _數位(文):
        if a not in 吃:
            return None
    if not re.search('(?i)\\bhow much\\b[^?]*\\b(?:worth|cost|spend|spent|pay|paid|total)\\b|\\bwhat is the total (?:cost|value)\\b', 問):
        return None
    mo = re.search('(?i)\\b(?:spend|spends|spent|pay|pays|paid)\\b[^?]*?\\b(?:on|for) (?:the |his |her |their |these |those |all (?:the )?)?((?:[a-z-]+ ){0,2}?[a-z]+)\\s*(?:altogether|in total|in all)?\\?', 問)
    if os.environ.get('A1五十一') != '0' and mo and (not re.search('(?i)\\b(?:more|less|fewer|than|difference|greater)\\b', 問)):
        X = mo.group(1).split()[-1]
        中 = [m for m in 項 if _同(m.group(3), X) or _同((m.group(2) + m.group(3)).replace(' ', ''), X)]
        if 中 and len(中) < len(項):
            v = sum((Fraction(m.group(1)) * Fraction(m.group(4)) for m in 中))
            return _ok(v, ['短句：' + '；'.join((f'{m.group(1)} {m.group(3)}×{m.group(4)}' for m in 項)), f'問 spend on {X}＝只算這一項', f'所求：{v}'])
        try:
            上 = all((_A42().同物(_單(m.group(3)), _單(X)) for m in 項))
        except Exception:
            上 = False
        if not 中 and 上:
            v = sum((Fraction(m.group(1)) * Fraction(m.group(4)) for m in 項))
            return _ok(v, ['短句：' + '；'.join((f'{m.group(1)} {m.group(3)}×{m.group(4)}' for m in 項)), f'{X}＝各項的上位詞 → 全部加總', f'所求：Σ＝{v}'])
        return None
    if os.environ.get('A1四十九') != '0':
        if re.search('(?i)\\b(?:more|less|fewer|than|difference)\\b', 問):
            return None
        if any((re.search(f"(?i)\\b{re.escape(m.group(3)[:-1] if m.group(3).endswith('s') else m.group(3))}", 問) for m in 項)) and (not re.search('(?i)\\b(?:all|everything|altogether|in all|together)\\b', 問)):
            return None
    v = sum((Fraction(m.group(1)) * Fraction(m.group(4)) for m in 項))
    return _ok(v, ['短句：' + '；'.join((f'{m.group(1)} {m.group(3)}×{m.group(4)}' for m in 項)), f'所求：Σ＝{v}'])
_類K = f'(?:twice|double|triple|thrice|half|(?:\\d+|{_數詞RX}) times)'

def _類鍵(np):
    ws = re.sub('(?i)^(?:the|a|an|his|her|its|their)\\s+', '', np.strip()).lower().split()
    if not ws:
        return None
    ws[-1] = _單(ws[-1])
    return ' '.join(ws)

def 多類關係網(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    if _名們(' '.join(陳) + ' ' + 問):
        return None
    文 = ' '.join(陳)
    文 = re.sub(f'(?<=\\. )It ((?:\\d+|{_數詞RX}) times the number of)', 'It has \\1', 文)
    值, 關, 序 = ({}, [], [])
    用 = 0
    前類 = None
    NP = '((?:the )?[a-z]+(?: [a-z]+)?)'

    def 記(k):
        if k and k not in 序:
            序.append(k)
        return k
    for s in re.split('(?<=\\.)\\s+', 文):
        s = s.rstrip('.')
        子們 = re.split(',? and (?=(?:there are|the number of|' + _類K + '|\\d|' + _數詞RX + ')\\b)|, (?=there are)', s)
        主 = None
        for 子 in 子們:
            子 = 子.strip()
            m = re.fullmatch('(?:A|An|The) [a-z]+(?: [a-z]+)? (?:has|have|had) (\\d+) ([a-z]+(?: [a-z]+)?)', 子)
            if m:
                k = 記(_類鍵(m.group(2)))
                值[k] = Fraction(m.group(1))
                用 += 1
                前類 = k
                continue
            m = re.fullmatch(f'({_類K}) as many ([a-z]+(?: [a-z]+)?)(?: as {NP})?', 子)
            if m and 前類:
                K = _倍值(m.group(1))
                if K is None:
                    return None
                k = 記(_類鍵(m.group(2)))
                R = 記(_類鍵(m.group(3))) if m.group(3) else 前類
                關.append((k, '乘', (R, K)))
                用 += len(_數位(m.group(1)))
                前類 = k
                continue
            m = re.fullmatch(f'(?:It (?:has|have) )?({_類K}) the number of ([a-z]+(?: [a-z]+)?) (?:than|as) {NP}', 子)
            if m:
                K = _倍值(m.group(1))
                if K is None:
                    return None
                k = 記(_類鍵(m.group(2)))
                R = 記(_類鍵(m.group(3)))
                關.append((k, '乘', (R, K)))
                用 += len(_數位(m.group(1)))
                前類 = k
                continue
            m = re.fullmatch('[Tt]he number of ([a-z]+(?: [a-z]+)?) is (.+)', 子)
            if m:
                主 = 記(_類鍵(m.group(1)))
                子 = m.group(2)
            elif 子.startswith('there are'):
                主 = None
            if 主 is None:
                m = re.fullmatch(f'there are (\\d+|{_數詞RX}) (fewer|more|less) ([a-z]+(?: [a-z]+)?) than {NP}', 子)
                if m:
                    k = 記(_類鍵(m.group(3)))
                    R = 記(_類鍵(m.group(4)))
                    D = _值(m.group(1)) * (-1 if m.group(2) != 'more' else 1)
                    關.append((k, '加', (R, D)))
                    用 += 1
                    continue
                return None
            m = re.fullmatch(f'(\\d+|{_數詞RX}) (more|fewer|less) than {NP}', 子)
            if m:
                R = 記(_類鍵(m.group(3)))
                D = _值(m.group(1)) * (-1 if m.group(2) != 'more' else 1)
                關.append((主, '加', (R, D)))
                用 += 1
                continue
            m = re.fullmatch(f'({_類K}) (?:more than|as many as|the number of) {NP}', 子)
            if m:
                K = _倍值(m.group(1))
                if K is None:
                    return None
                R = 記(_類鍵(m.group(2)))
                關.append((主, '乘', (R, K)))
                用 += len(_數位(m.group(1)))
                continue
            m = re.fullmatch(f'half (?:of )?the number of {NP} and {NP} (?:added up|combined|together)', 子)
            if m:
                A_, B_ = (記(_類鍵(m.group(1))), 記(_類鍵(m.group(2))))
                關.append((主, '半和', (A_, B_)))
                continue
            return None
    if len(_數位(文)) != 用 or not 關:
        return None
    for _ in range(len(關) * 2 + 2):
        for k, 種, 參 in 關:
            if 種 == '乘':
                R, K = 參
                if R in 值 and k not in 值:
                    值[k] = 值[R] * K
                elif k in 值 and R not in 值:
                    值[R] = 值[k] / K
            elif 種 == '加':
                R, D = 參
                if R in 值 and k not in 值:
                    值[k] = 值[R] + D
                elif k in 值 and R not in 值:
                    值[R] = 值[k] - D
            else:
                A_, B_ = 參
                if A_ in 值 and B_ in 值 and (k not in 值):
                    值[k] = (值[A_] + 值[B_]) / 2
    if any((x not in 值 or 值[x] < 0 or 值[x].denominator != 1 for x in 序)):
        return None
    for k, 種, 參 in 關:
        if 種 == '乘' and 值[k] != 值[參[0]] * 參[1]:
            return None
        if 種 == '加' and 值[k] != 值[參[0]] + 參[1]:
            return None
        if 種 == '半和' and 值[k] != (值[參[0]] + 值[參[1]]) / 2:
            return None
    步 = ['短句：' + '；'.join((f'{x}＝{值[x]}' for x in 序))]
    md = re.match('(?i)what is the difference in (?:the )?number between (?:the )?([a-z]+(?: [a-z]+)?) and (?:the )?([a-z]+(?: [a-z]+)?)\\?$', 問)
    if md:
        a, b = (_類鍵(md.group(1)), _類鍵(md.group(2)))
        if a not in 值 or b not in 值:
            return None
        v = abs(值[a] - 值[b])
        return _ok(v, 步 + [f'所求：|{a}−{b}|＝{v}'])
    mq = re.match('(?i)how many ([a-z]+(?: [a-z]+)?) (?:are there|does (?:the|it) [a-z]+ have|are in (?:the|it)|in total)\\b', 問)
    if not mq:
        return None
    V = _類鍵(mq.group(1))
    if V in 值:
        return _ok(值[V], 步 + [f'所求：{V}＝{值[V]}'])
    if all((_A42()._同快查(x, V.split()[-1]) or _A42()._同快查(x.split()[-1], V.split()[-1]) for x in 序)):
        v = sum((值[x] for x in 序))
        return _ok(v, 步 + [f'所求：{V} 是每類的上位詞 → 全部加總＝{v}'])
    return None
_鏈分 = f'(\\d+/\\d+|\\d+(?:\\.\\d+)?%|{_分RX})'

def _鏈值(w):
    w = w.lower()
    if w.endswith('%'):
        return Fraction(w[:-1]) / 100
    return _倍值(w)

def _幹(w):
    return w.lower().rstrip('s')[:6]

def 子集分數鏈(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    m0 = re.match(f'^Of the (\\d+) ([a-z]+)(?: [^,]+)?, {_鏈分} (?:were|are) ([A-Za-z-]+)\\.$', 陳[0]) if 陳 else None
    if not m0 or len(陳) < 2:
        return None
    v = Fraction(m0.group(1)) * _鏈值(m0.group(3))
    標 = [m0.group(4)]
    步 = [f'短句：{m0.group(2)} {m0.group(1)}；{m0.group(3)} 是 {m0.group(4)} → {v}']
    述 = None
    for s in 陳[1:]:
        if 述 is not None:
            return None
        ma = re.match(f'^Of the {_鏈分} of the ([A-Za-z-]+) who were (?:also )?([A-Za-z-]+), {_鏈分} (got|were|had|took|chose|wore|sat|bought|ordered) ([a-z ]+?)\\.$', s)
        mb = re.match(f'^Of the ([A-Za-z-]+)(?: who [^,]+)?, {_鏈分} (were|are) ([A-Za-z-]+)\\.$', s)
        mc = re.match(f'^Of the ([A-Za-z-]+)(?: who [^,]+)?, {_鏈分} (got|had|took|chose|wore|sat|bought|ordered) ([a-z ]+?)\\.$', s)
        if ma:
            if _幹(ma.group(2)) != _幹(標[-1]):
                return None
            f1, f2 = (_鏈值(ma.group(1)), _鏈值(ma.group(4)))
            if f1 is None or f2 is None:
                return None
            v = v * f1
            標.append(ma.group(3))
            步.append(f'短句：{ma.group(1)} 的 {標[-2]} 也是 {標[-1]} → {v}')
            v = v * f2
            述 = ma.group(5) + ' ' + ma.group(6)
            步.append(f'短句：其中 {ma.group(4)} {述} → {v}')
        elif mb or mc:
            m = mb or mc
            if _幹(m.group(1)) != _幹(標[-1]):
                return None
            f = _鏈值(m.group(2))
            if f is None:
                return None
            v = v * f
            if mb:
                標.append(mb.group(4))
                步.append(f'短句：其中 {mb.group(2)} 是 {標[-1]} → {v}')
            else:
                述 = mc.group(3) + ' ' + mc.group(4)
                步.append(f'短句：其中 {mc.group(2)} {述} → {v}')
        else:
            return None
    mq = re.match("(?i)(?:what(?:'s| is) the number of|how many) ([A-Za-z -]+?)(?: who| that|\\?| were| are| did)(.*)$", 問)
    if not mq:
        return None
    詞 = [_幹(w) for w in mq.group(1).split()]
    if not all((_幹(x) in 詞 for x in 標)):
        return None
    if 述 is not None:
        實 = {_幹(w) for w in re.findall('[a-z]{4,}', 述)}
        if not 實 & {_幹(w) for w in re.findall('[a-z]{4,}', mq.group(2).lower())}:
            return None
    if v.denominator != 1 or v < 0:
        return None
    return _ok(v, 步 + [f'所求：最後一層＝{v}'])
族們 = (('期段鏈合計', 期段鏈合計), ('盒裝合計寬', 盒裝合計寬), ('總量減每份寬', 總量減每份寬), ('部分免費寬二', 部分免費寬二), ('縮短百分比寬', 縮短百分比寬), ('錢分數再花', 錢分數再花), ('倍後加', 倍後加), ('單人帳模擬', 單人帳模擬), ('兩處減賣', 兩處減賣), ('倍關係合計', 倍關係合計), ('單價加一件', 單價加一件), ('速度面積寬', 速度面積寬), ('清單加計', 清單加計), ('免運差額', 免運差額), ('正確率反推寬', 正確率反推寬), ('比例部分寬', 比例部分寬), ('缺席百分比', 缺席百分比), ('子集分數鏈', 子集分數鏈), ('多項單價合計', 多項單價合計), ('多類關係網', 多類關係網))
觸發詞 = {'期段鏈合計': {'than', 'twice', 'times', 'double', 'previous'}, '盒裝合計寬': {'each', 'apiece', 'per', 'single'}, '總量減每份寬': {'equally', 'evenly'}, '部分免費寬二': {'free', 'complimentary', 'nothing', 'no charge', 'waive', 'waives'}, '縮短百分比寬': {'shorter', 'reduced', 'shortened', 'decrease', 'removed', 'cut', 'trimmed'}, '錢分數再花': {'/', 'half', 'third', 'quarter', 'fourth', 'fifth'}, '倍後加': {'years', 'after growing', 'after planting', 'after adding', 'after buying', 'after getting'}, '單人帳模擬': {'half', '/', 'times', 'twice', 'double', 'of them', 'remaining', 'remained', 'left'}, '兩處減賣': {'sold', 'still'}, '倍關係合計': {'twice', 'double', 'times', 'triple'}, '單價加一件': {'each', 'apiece', 'per'}, '速度面積寬': {'mph', 'miles per hour', 'miles an hour'}, '清單加計': {'plan', 'plans', 'intends', 'expects', 'anticipates', 'wants', 'will'}, '免運差額': {'free shipping', 'free delivery', 'minimum', 'delivery fee', 'complimentary delivery', 'threshold', 'at least'}, '正確率反推寬': {'right', 'correctly'}, '比例部分寬': {'%', '/'}, '缺席百分比': {'show up', 'stay away', 'cancel', 'never arrive', "won't"}, '子集分數鏈': {'of', 'who', 'were'}, '多項單價合計': {'each', 'apiece', 'per'}, '多類關係網': {'as many', 'the number of', 'times', 'twice', 'half', 'fewer', 'more'}}
_我 = 'A1線第四十六任'
_NIM = {'誰': _我, '時間': '12-03 22:3x', '依據': 'NIM 第四輪（NIM候選_1203.jsonl 第 439 列起）A1 種子拒答 依族統計', '實作': _我}
族來源 = {名: dict(_NIM) for 名, _ in 族們}
族來源['速度面積寬'] = {'誰': _我, '時間': '12-03 22:5x；12-04 00:0x 加所求單位護欄', '依據': 'NIM 第四輪 速度面積-2／3；護欄＝GPT 面積審查 23:10（急件）', '實作': _我}
族來源['子集分數鏈'] = {'誰': '', '時間': '12-04 01:0x', '依據': '47 手拆 train-791（Of the … 子集分數鏈）', '實作': _我}
族來源['多項單價合計'] = {'誰': _我, '時間': '12-04 02:5x', '依據': 'GSM8K 開發半拒答抽 20 手拆 train-6936', '實作': _我}
族來源['多類關係網'] = {'誰': '', '時間': '12-04 03:5x', '依據': '47 手拆 train-2548、train-783（錯題公開區）；seven times more＝7 倍（ 裁定）', '實作': _我}
族來源['面積所求單位護欄'] = {'誰': '', '時間': '12-04 00:0x', '依據': 'GPT 面積審查 23:10（splorch units／hectares 頂替、map in acres 誤取）；程式在 A1四十五.未知單位／所求單位(目標=)、A1三十九.速度面積', '實作': _我}

def 觸發(名, q):
    t = q.lower()
    return any((w in t if ' ' in w or not w.isalpha() else re.search(f'\\b{w}\\b', t) for w in 觸發詞.get(名, ())))

def 試(q):
    if 全關():
        return None
    多時點 = len({m.lower() for m in re.findall('(?i)\\b(?:last|this|next) (?:year|month|week|season)\\b|\\b(?:yesterday|today|tomorrow)\\b', q)}) >= 2
    p = _拆(q)
    if p:
        陳文 = ' '.join(p[0])
        問名 = [x for w in _名們(p[1]) for x in w.split() if x not in ('What', 'How', 'Find', 'Determine', 'Calculate', 'Compute', 'In')]
        if any((not re.search(f"\\b{re.escape(w[:-1] if w.endswith('s') else w)}", 陳文) for w in 問名)):
            return None
    for 名, f in 族們:
        if f'--不要A1四十六{名}' in sys.argv or not 觸發(名, q):
            continue
        if 多時點 and 名 != '期段鏈合計':
            continue
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return (名, r)
    return None
if __name__ == '__main__':
    for x in sys.argv[1:]:
        if not x.startswith('--'):
            print(試(x))
