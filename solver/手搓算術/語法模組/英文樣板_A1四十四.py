# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
import 英文樣板_A1四十二 as A42

def 全關():
    return '--不要A1四十四' in sys.argv or os.environ.get('A1四十四') == '0'
_句首動 = re.compile("^(?:['’]s\\b|,|\\s+(?:(?:[a-z]+ly|then|also|just|and|or)\\s+)?(?:[a-z]+(?:s|ed)|has|had|is|was|are|were|can|cannot|could|will|would|did|does|do|bought|gave|took|made|ate|sold|got|spent|ran|went|saw|read|wrote|drove|rode|paid|left|lost|found|kept|sent|built|grew|drew|threw|caught|won|swam|began|brought|came|chose|cut|dug|fed|flew|forgot|hid|hung|knew|led|lent|met|put|quit|rang|sang|sat|shot|slept|spun|stood|stole|swept|taught|told|thought|tore|wore|wove|and|,)\\b)")

def 名位(q):
    out = []
    句首們 = {0} | {m.end() for m in re.finditer('[.!?]\\s+|[\\"“]\\s*', q)}
    toks = [m for m in re.finditer('\\b[A-Z][a-z]+\\b', q) if not (_句成.不是人名(m.group(0), A42._非名 | _非人, q, m.start()) or (m.group(0).endswith('ly') and q[m.end():m.end() + 1] == ','))]
    i = 0
    while i < len(toks):
        j = i
        while j + 1 < len(toks) and re.fullmatch(' ', q[toks[j].end():toks[j + 1].start()]):
            j += 1
        a, b = (toks[i].start(), toks[j].end())
        i = j + 1
        首 = a in 句首們 or (a < 3 and re.fullmatch('\\W*', q[:a]) is not None)
        if 首 and (not _句首動.match(q[b:b + 40])):
            continue
        out.append((q[a:b], a, b))
    return out

def 名計(q):
    計 = {}
    for w, _, _ in 名位(q):
        計[w] = 計.get(w, 0) + 1
    return 計
_親 = '(?:friends?|sisters?|brothers?|cousins?|nephews?|nieces?|sons?|daughters?|children|kids|classmates?|teammates?|neighbou?rs?|parents?|mother|father|mom|dad|aunt|uncle|grandmother|grandfather|grandma|grandpa|wife|husband|partner|coworkers?|colleagues?|roommates?|boss|coach|teacher|students?|employees?|workers?|helpers?)'

def _清單帳(q, a, b):
    if re.search('[A-Z][a-z]+,? and\\s+$', q[max(0, a - 30):a]) or re.match(',? and [A-Z][a-z]+', q[b:]):
        return False
    if re.match('\\s+(?:(?:[a-z]+ly|also|then|just)\\s+)?(?:[a-z]+(?:s|ed)|has|had|is|was|got|spent|ran|ate|sold|made|gave|took|bought|paid|won|read|drove|rode|swam|caught|found|lost|kept|sent|grew|drew|threw)\\b', q[b:]):
        子 = re.split('[,;.?!]|\\s+(?:and|but|while|whereas)\\s+', q[b:])[0]
        return _有數.search(子) is not None
    return False

def _免(q, w, a, b, 多人):
    前 = q[max(0, a - 60):a]
    if re.search(f'(?i)\\b{_親}(?: [A-Z][a-z]+)?(?:,? (?:and )?[A-Z][a-z]+)*,? (?:and )?$', 前) or re.search(f'(?i)\\b{_親},? $', 前):
        return True
    m人 = re.search('\\b([a-z]{3,})\\s+(?:[A-Z][a-z]+,?\\s+(?:and\\s+)?)*$', 前)
    if m人 and _人類(m人.group(1)):
        return True
    if re.search('(?i)\\b(?:to|by|with|from|for)\\s+$', 前):
        return True
    句頭 = max(q.rfind('. ', 0, a), q.rfind('? ', 0, a), -1)
    if re.search('(?i)\\bratio of\\b(?:(?!\\b(?:is|was|are|were)\\b).)*$', q[句頭 + 1:a]):
        return True
    return bool(多人 and _清單帳(q, a, b))
_有數 = re.compile('(?i)(?:\\d|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|dozen|half|twice|double|triple|thrice|quarter|third)\\b)')

def 核認(陳, 問):
    if 全關():
        return None
    句們 = [s for st in 陳 + [問] for s in re.split('(?<=[;:])\\s+|,\\s+(?:while|but|and|whereas)\\s+', st)]
    計 = 名計(' '.join(陳) + ' ' + 問)
    if len(計) < 2:
        return None
    缺 = sorted((n for n in 計 if not any((re.search(f'\\b{n}\\b', s) and _有數.search(s) for s in 句們))))
    if 缺 and '--不要讀解_二九旁觀名' not in sys.argv:
        全 = ' '.join(陳) + ' ' + 問

        def _旁觀(n):
            ms = list(re.finditer(f'\\b{n}\\b', 全))
            return bool(ms) and all((re.search('\\b(?:to|with|at)\\s+$', 全[max(0, m.start() - 6):m.start()]) for m in ms)) and (not any((re.search(f'\\b{n}\\b', s) and _有數.search(s) for s in 句們)))
        缺 = [n for n in 缺 if not _旁觀(n)]
    return f"名沒認：{'、'.join(缺)} 沒有自己的帳（出現的子句都沒有數）" if 缺 else None
_數詞 = '(?:\\d+(?:[.,]\\d+)*(?:/\\d+)?%?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|hundred|thousand|dozen)'
_虛 = set('are is was were be been being will would can could did does do have has had them it they him her he she us we you i\nits this that these those there both each who which before after into onto from about'.split())

def 核零(陳, 問):
    if 全關():
        return None
    X = A42.問物(問)
    全 = ' '.join(陳) + ' ' + 問
    詞 = [A42._單(w) for w in re.findall('[A-Za-z]+', 全)]
    計 = {}
    for w in 詞:
        計[w] = 計.get(w, 0) + 1
    名詞 = {x for st in 陳 + [問] for a in A42.物們(st, 含境=True) for x in a}
    名詞 |= {A42._單(w) for w in re.findall('(?i)\\b(?:the|his|her|their|a|an|each|every|per|of|some|all|other|many|much) ([a-z]{3,})', 全)}
    for st in 陳:
        ms = [m for m in re.finditer(f'(?i)(?<![\\w$.]){_數詞}\\s+((?:[a-z]+[\\s-]+){{0,2}}[a-z]+)\\b', st) if '%' not in m.group(0).split()[0] and (not re.match(',? (?:and )?\\d', st[m.start(1) + len(m.group(1).split()[0]):])) and (not re.search('\\d+ [a-z]+,? (?:and )?$', st[:m.start()]))]
        ms += list(re.finditer('(?i)\\b\\d+(?:\\.\\d+)?%\\s+(?:of (?:them|the [a-z]+) )?(?:are|were)\\s+([a-z]+s)\\b', st))
        for m in ms:
            片 = []
            for w in re.split('[\\s-]+', m.group(1).lower()):
                if w in A42._停 or w in _虛:
                    break
                if re.fullmatch(_數詞, w):
                    continue
                片.append(A42._單(w))
            片 = [w for w in 片 if w not in A42._非物 and len(w) > 2]
            if not 片 or any((w in A42._錢 or A42._量綱.get(A42._不規則.get(w, w)) for w in 片)):
                continue
            if any((A42._同快查(w, 'person') for w in 片)):
                continue
            if any((計.get(w, 0) >= 2 for w in 片)):
                continue
            if X and any((w == X or A42._同快查(w, X) or A42._同快查(X, w) for w in 片)):
                continue
            別 = {w for w in 名詞 if w not in 片}
            if any((A42._同快查(x, w) or A42._同快查(w, x) for x in 片 for w in 別)):
                continue
            return f"零物：{'/'.join(片)} 整題只出現一次、沒綁上所求 {X or '（無）'} 或別的名詞"
    return None
_非人 = set('No Yes Okay Christmas Halloween Easter Thanksgiving Valentine Water Art History Music Math Science English Spanish French\nChinese German Japanese Biology Chemistry Physics Geography Earth Moon Sun God Internet Grade Level Room Building Street Avenue Road\nPark Lake River Ocean Sea Mount Mountain Island Day Week Month Year Team Club Company Store Shop Inc Co'.split())

def 核名(陳, 問):
    if 全關():
        return None
    q = ' '.join(陳) + ' ' + 問
    位 = 名位(q)
    計 = 名計(q)
    if len(計) < 2:
        return None
    清 = sum((1 for w, a, b in 位 if 計[w] == 1 and _清單帳(q, a, b)))
    單 = [(w, a, b) for w, a, b in 位 if 計[w] == 1 and (not _免(q, w, a, b, 清 >= 2))]
    if len(單) == 1 and 單[0][1] < 3 and all((w == 單[0][0] or 計[w] > 1 or _免(q, w, a, b, False) for w, a, b in 位)) and any((re.search(f'(?i)\\b{_親}\\b', q[max(0, a - 40):a]) for w, a, b in 位 if w != 單[0][0])):
        單 = []
    單 = sorted({w for w, a, b in 單})
    return f"名沒綁：{'、'.join(單)} 整題只出現一次（帳沒有主人認領，或被點名的人沒有帳）" if 單 else None

def 核排(q):
    if 全關():
        return None
    p = A42.拆(q)
    if not p:
        return None
    問 = p[1]
    m = re.search('(?i)\\bin ((?:square |cubic )?[a-z]+),?\\s+(?:and |but )?(?:not|rather than|instead of) (?:in )?((?:square |cubic )?[a-z]+)\\b', 問)
    if not m:
        return None
    try:
        import 英文樣板_A1四十 as A40
        單位 = {a for pair in A40._換算圖() for a in pair}
    except Exception:
        單位 = set()
    if A40._u(m.group(2).split()[-1]) in 單位:
        return f'所求單位有排除語：{m.group(0)}（族沒宣告會處理 → 拒，不准預設）'
    return None
_排可 = {'A1三十三:A1三十九:速度面積'}

def 排核對(q, 族):
    if 族 in _排可:
        return None
    return 核排(q)

def 已內核(族):
    return not 全關() and 族.endswith(':說法重讀')

def 掛上():
    A42.核們.setdefault('名', 核名)
    A42.核們.setdefault('認', 核認)
    A42.核們.setdefault('零', 核零)
項 = ('名', '認', '零')
from fractions import Fraction
import 題文正規
_N = '(\\d+(?:\\.\\d+)?)'
_場 = "(?:(?:At|In|On|During|For) (?:a |an |the |his |her |their )?[A-Za-z' -]+?, )?"

def _ok(v, 過程):
    return {'status': 'ok', '路由': '英文讀解', 'value': Fraction(v), '推測': False, '拒因': '', '過程': list(過程) + [f'答：{v}']}

def _同詞(a, b):
    a, b = (A42._單(a.lower()), A42._單(b.lower()))
    return a == b or (len(a) > 4 and len(b) > 4 and (a[:5] == b[:5]))

def _人類(w):
    try:
        return A42._同快查(A42._單(w.lower()), 'person')
    except Exception:
        return False

def 百分比補集寬(q):
    p = A42.拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = ' '.join(陳)
    if len(A42._數們(文 + ' ' + 問)) != 2:
        return None
    m = re.search(f'(?i)\\b{_N}% of the ([a-z]+) (?:are|were) ([a-z]+)\\b', 文)
    if not m:
        return None
    P, G, A = (Fraction(m.group(1)) / 100, m.group(2), m.group(3))
    後 = 文[m.end():]
    mb = re.search(f'(?i)^,? and (?:there (?:are|were) )?{_N} (?:([a-z]+) (?:are|were) )?([a-z]+)\\.?\\s*$', 後) or re.search(f'(?i)^\\.\\s*(?:If )?there (?:are|were) {_N} ()([a-z]+)\\b[^.]*\\.?,?\\s*$', 後) or re.search(f'(?i)^\\.\\s*If {_N} ([a-z]+) (?:are|were) ([a-z]+),?\\s*$', 後)
    if not mb or not 0 < P < 1:
        return None
    N, G2, B = (Fraction(mb.group(1)), mb.group(2), mb.group(3))
    if G2 and (not _同詞(G2, G)):
        return None
    if _同詞(A, B) or _同詞(B, G):
        return None
    if not G2:
        a, b, g = (A42._單(w.lower()) for w in (A, B, G))
        if not (_人類(a) and _人類(b) or (A42._同快查(a, g) and A42._同快查(b, g))):
            return None
    T = N / (1 - P)
    問 = 問.strip()
    mq = re.fullmatch('(?i)how many ([a-z]+) (?:are|were) (?:there|(?:in|on|at) the [a-z ]+)\\?', 問)
    if mq and _同詞(mq.group(1), A):
        v, 求 = (T * P, A)
    else:
        mq = re.fullmatch('(?i)how many ([a-z]+) (?:does|do|did) the [a-z ]+ have(?: in total| altogether| in all)?\\?', 問) or re.fullmatch('(?i)how many ([a-z]+) (?:are|were) (?:there )?(?:in|on|at) the [a-z ]+ (?:in total|altogether|in all)\\?', 問) or re.fullmatch('(?i)what is the total number of ([a-z]+)(?: (?:at|in|on) the [a-z ]+)?\\?', 問)
        if not mq or not _同詞(mq.group(1), G):
            return None
        v, 求 = (T, G)
    if T.denominator != 1 or v.denominator != 1:
        return None
    return _ok(v, [f'短句：{G} 只分 {A}／{B} 兩類（補集）；{A}＝{P}×T；{B}＝{N}', f'等式：(1−{P})×T＝{N} → T＝{T}', f'所求：{求}＝{v}'])

def 正確率反推(q):
    p = A42.拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = ' '.join(陳)
    if len(A42._數們(文 + ' ' + 問)) != 2:
        return None
    m = re.search(f'(?i)\\b(?:answered|got|solved) {_N} ([a-z]+) (?:correctly|right|correct)\\b', 文)
    mp = re.search(f'(?i)\\b(?:got|scored|earned) (?:a )?{_N}%|\\bscore was {_N}%', 文)
    if not (m and mp):
        return None
    N, X = (Fraction(m.group(1)), m.group(2))
    P = Fraction(mp.group(1) or mp.group(2)) / 100
    mq = re.fullmatch('(?i)what (?:was|is) the total number of ([a-z]+)(?: on the [a-z]+)?\\?', 問.strip()) or re.fullmatch('(?i)how many ([a-z]+)(?: in total| total)? (?:were|are) (?:there )?on the [a-z]+(?: in total)?\\?', 問.strip())
    if not mq or not _同詞(mq.group(1), X) or (not 0 < P <= 1):
        return None
    v = N / P
    if v.denominator != 1:
        return None
    return _ok(v, [f'短句：答對 {X}＝{N}；答對率＝{P}', f'等式：{P}×T＝{N} → T＝{v}'])

def 百分比分割差寬(q):
    p = A42.拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = ' '.join(陳)
    if len(A42._數們(文 + ' ' + 問)) != 3:
        return None
    m = re.search(f'(?i)\\b{_N}% of the ([a-z]+) are ([a-z]+), {_N}% are ([a-z]+),? and the (?:rest|remainder|remaining(?: [a-z]+)?) (?:are|were) ([a-z]+)\\b', 文)
    if not m:
        return None
    G = m.group(2)
    mw = re.match(f'(?i)with {_N} ([a-z]+) in total, ', 問.strip())
    if mw:
        文, 問 = (文 + ' ' + mw.group(0).rstrip(', ') + '.', 問.strip()[mw.end():])
    mt = re.search(f'(?i)\\bthere (?:are|were) {_N} ([a-z]+)\\b', 文) or re.search(f'(?i)\\bwith {_N} ([a-z]+) in total\\b', 文) or re.search(f'(?i)\\bif {_N} ([a-z]+) (?:attended|came|showed up|visited|went)\\b', 文)
    if not mt:
        return None
    G2 = mt.group(2)
    if not (_同詞(G2, G) or (G2.lower() == 'people' and _人類(G))):
        return None
    T = Fraction(mt.group(1))
    組 = {m.group(3).lower(): Fraction(m.group(1)) / 100, m.group(5).lower(): Fraction(m.group(4)) / 100}
    組[m.group(6).lower()] = 1 - sum(組.values())
    if 組[m.group(6).lower()] < 0:
        return None
    mq = re.fullmatch('(?i)how many (more|fewer) ([a-z]+) are there than ([a-z]+)\\?', 問.strip())
    if not mq:
        return None
    a = next((k for k in 組 if _同詞(k, mq.group(2))), None)
    b = next((k for k in 組 if _同詞(k, mq.group(3))), None)
    if not a or not b or a == b:
        return None
    v = (組[a] - 組[b]) * T * (1 if mq.group(1).lower() == 'more' else -1)
    if v <= 0 or v.denominator != 1:
        return None
    return _ok(v, [f'短句：{k}＝{p}×{T}＝{p * T}' for k, p in 組.items()] + [f'所求：{a}−{b}＝{v}'])

def 部分補集寬(q):
    p = A42.拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = ' '.join(陳)
    if len(A42._數們(文 + ' ' + 問)) != 2:
        return None
    m = re.search('(?i)\\bout of the (\\d+) ([a-z]+) (?:who|that) (showed up|attended|came|arrived)\\b[^,.]*, (\\d+/\\d+|\\d+(?:\\.\\d+)?%) (?:of them )?(?:were|are) ([a-z]+(?: [a-z]+)?)\\.', 文)
    if not m:
        return None
    N, X = (Fraction(m.group(1)), m.group(2))
    k = m.group(4)
    K = Fraction(k[:-1]) / 100 if k.endswith('%') else Fraction(k)
    A = m.group(5).lower()
    mq = re.fullmatch('(?i)how many ([a-z]+) (?:were|are) not ([a-z]+(?: [a-z]+)?)\\?', 問.strip())
    if not mq or mq.group(2).lower() != A or (not 0 < K < 1):
        return None
    Y = mq.group(1)
    if not (_同詞(Y, X) or (_人類(X) and Y.lower() in ('attendees', 'attendee', 'guests', 'people') and m.group(3))):
        return None
    v = N * (1 - K)
    if v.denominator != 1:
        return None
    return _ok(v, [f'短句：{X}（{m.group(3)}）＝{N}；{A}＝{K}×{N}', f'所求：不是 {A}＝{N}×(1−{K})＝{v}（{Y}＝{m.group(3)} 的人）'])
_每件價 = 'at \\$\\d+(?:\\.\\d+)? each'
_序改 = (('時序帳', '^([A-Z][a-z]+) (?:received|started with|starts with|began with|was given|owns|carries|holds|keeps|collected|gathered) (\\$\\d+(?:\\.\\d+)?|\\d+ [a-z]+(?: [a-z]+)?)(?: (?:in (?:his|her|their)|at the|on (?:his|her|the)|over the) [a-z]+)?\\.', '\\1 has \\2.', '起點說法（received／started with／owns／carries／collected…）→ has', None), ('時序帳', '\\bspent (\\d+/\\d+) of (?:the money|her money|his money|it) on ([a-z ]+?) and (?:then )?(?:paid|spent) (\\$\\d+(?:\\.\\d+)?) (?:for|on) ', 'spent \\1 of it on \\2 and another \\3 on ', 'spent K of the money on A and then paid $N for B → spent K of it on A and another $N on B', None), ('時序帳', 'How much money is left\\?$', 'How much money does {S} have left?', 'How much money is left? → How much money does S have left?', None), ('時序帳', '\\bdoes ([A-Z][a-z]+|he|she|they) (?:still own|have now)\\?$', 'does \\1 have?', 'still own／have now → have', None), ('時序帳', "How many ([a-z]+(?: [a-z]+)?) are in ([A-Z][a-z]+)['’]s [a-z]+\\?$", 'How many \\1 does \\2 have?', "are in S's pocket → does S have", None), ('錢買', '\\b(?:purchases|buys|orders) (\\d+ [a-z ]+?) (?:priced at|costing) \\$(\\d+(?:\\.\\d+)?) (?:apiece|each)\\b', 'buys \\1 that cost $\\2 each', 'purchases N X priced at $C apiece／costing $C each → buys N X that cost $C each', None), ('錢買', '\\b(He|She) also (?:adds|buys|gets|grabs) an? \\$(\\d+(?:\\.\\d+)?) ([a-z]+(?: [a-z]+)?)(?: to (?:his|her) cart)?\\.', '\\1 also buys $\\2 in \\3s.', 'He also adds a $C X (to his cart) → He also buys $C in Xs', None), ('錢買', 'What is the total (?:amount (?:he|she) spends|amount spent)\\?$', 'How much does {S} spend?', 'What is the total amount he spends／spent → How much does S spend?', '\\$\\d'), ('百分比餘集', '^(?:A|The) ([a-z]+) (?:owns|has|holds|contains) (\\d+) ([a-z]+)\\.', 'There are \\2 \\3 in the \\1.', 'A library owns N books → There are N books in the library', '(?i)\\b(?:the rest|all the remaining|the remaining) '), ('百分比餘集', '\\bAll the remaining ([a-z]+) are ', 'The rest of the \\1 are ', 'All the remaining X are → The rest of the X are', None), ('少比', '\\b([A-Z][a-z]+) (?:keeps|owns|holds) (twice|half|three times|four times|five times) the number of ([a-z]+) that ([A-Z][a-z]+) does\\b', '\\1 has \\2 as many \\3 as \\4', 'S keeps K the number of X that T does → S has K as many X as T', None), ('少比', '\\b([A-Z][a-z]+) counted (\\d+) ([a-z]+) in (?:his|her|their) [a-z]+, and ([A-Z][a-z]+) counted ((?:twice|\\w+ times) as many \\3) in (?:his|hers|theirs)\\.', '\\1 has \\2 \\3, and \\4 has \\5.', 'S counted N X in his P, and T counted K as many X in hers → has', None), ('少比', 'How many fewer ([a-z]+) did ([A-Z][a-z]+) count than ([A-Z][a-z]+)\\?$', 'How many fewer \\1 does \\2 have than \\3?', 'did S count → does S have', None), ('屬性個數', '(?:What is the total number of (?:animal )?legs(?: they have)?\\?|Count all the animal legs\\.|Find the total number of legs\\.)$', 'How many legs do they have?', 'total number of legs／Count all the legs → How many legs do they have?', None), ('清單單價合計', '\\b(She|He|They) (?:purchases|gets|picks up|grabs)\\b', '\\1 buys', 'purchases／gets／picks up … at $N each → buys', _每件價), ('清單單價合計', '(?:What is (?:her|his|their) total cost|How much money does (?:he|she) need altogether|What is the total amount (?:she|he) pays)\\?$', 'How much does {S} spend in all?', 'total cost／need altogether／total amount she pays → How much does S spend in all?', _每件價), ('式差問', "\\b([A-Z][a-z]+) (?:owns|holds|gathered|collected) (\\w+) more ([a-z]+) than half (?:the number of \\3 ([A-Z][a-z]+) (?:has|owns|holds|collected|gathered)|of ([A-Z][a-z]+)['’]s \\3)\\.", lambda m: f'{m.group(1)} has {m.group(2)} more {m.group(3)} than half the number of {m.group(3)} {m.group(4) or m.group(5)} has.', "S owns／holds K more X than half of T's X → S has K more X than half the number of X T has", None), ('式差問', "How many more ([a-z]+) does ([A-Z][a-z]+) have (?:than|compared to) half of ([A-Z][a-z]+)['’]s \\1\\?$", 'How many more \\1 does \\2 have than half the number of \\1 \\3 has?', "compared to half of T's X → than half the number of X T has", None), ('式差問', "By how many ([a-z]+) does ([A-Z][a-z]+)['’]s total exceed half of ([A-Z][a-z]+)['’]s total\\?$", 'How many more \\1 does \\2 have than half the number of \\1 \\3 has?', "By how many X does S's total exceed half of T's total → 式差問", None), ('式差問', 'What is the difference between the number of ([a-z]+) ([A-Z][a-z]+) (?:holds|has|owns) and half the number of \\1 ([A-Z][a-z]+) (?:owns|has|holds)\\?$', 'How many more \\1 does \\2 have than half the number of \\1 \\3 has?', "difference between S's X and half of T's X → 式差問", None))
_重入 = [0]

def _有生字動詞(q):
    try:
        import 英文讀解_子句解壓 as Z
    except Exception:
        return False
    for s in 題文正規.切句(q.strip(), '舊'):
        if s.rstrip().endswith('?'):
            continue
        字們 = set(re.findall('\\b[a-z]+ed\\b', s))
        m = re.match('\\s*(?:[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|I|[Ww]e)\\s+([a-z]+(?:ed|s))\\b', s)
        if m:
            字們.add(m.group(1))
        if any((Z._生字(w) for w in 字們)):
            return True
    return False

def 說法重讀(q):
    import 英文樣板_A1三十三 as A33
    if A33._深[0] or _重入[0]:
        return None
    t = re.sub('\\s+', ' ', q.strip())
    主 = re.match('^(?:[^.]*?\\b)?([A-Z][a-z]+) (?:is|has|had|received|started|bought|buys|purchases|orders|went|owns|carries|collected|gathered|attends|schedules)\\b', t)
    改 = []
    補主 = None
    import 英文樣板_A1四十五 as A45
    表 = (None if A45.全關() else A45.序改()) or _序改
    for 族, rx, to, 說, 條 in 表:
        if 條 and (not re.search(條, t)):
            continue
        if isinstance(to, str) and '{S}' in to:
            if not 主 or 主.group(1) in A42._非名:
                continue
            to = to.replace('{S}', 主.group(1))
            if re.search(rx, t):
                補主 = 主.group(1)
        t2 = re.sub(rx, to, t)
        if t2 != t:
            改.append(f'說法改寫〔{族}〕：{說}')
            t = t2
    mr = re.search('\\bThe rest of the ([a-z]+) are ([a-z]+(?: [a-z]+)?)\\.', t)
    mq = re.search('How many ([a-z]+(?: [a-z]+){0,2}) (?:does the ([a-z]+) (?:own|have)|are (?:there )?(?:on|in|at) the ([a-z]+))\\?$', t)
    容 = set()
    if mr and mq:
        X, Y, 問片 = (mr.group(1), mr.group(2), mq.group(1))
        if 問片 in (f'{Y} {X}', Y) or (Y.endswith(' ' + X) and 問片 == Y):
            Z = mq.group(2) or mq.group(3)
            if re.search(f'\\bThere are \\d+ {re.escape(X)} in the {re.escape(Z)}\\.', t):
                容.add(Z)
            t = t[:mq.start()] + f'How many {X} are {Y}?'
            改.append('說法改寫〔百分比餘集〕：How many Y X does the Z own → How many X are Y?')
    if not 改:
        return None
    import 英文讀解 as ER
    原們, 改們 = (題文正規.切句(x, '舊一格') for x in (re.sub('\\s+', ' ', q.strip()), t))
    if len(原們) == len(改們):
        t = ' '.join([a if r else b for a, b, r in zip(原們, 改們, ER.逐句可讀(q, 原們[:-1]))] + 改們[-1:])
        if t == ' '.join(原們):
            return None
    if A45.重讀守門(re.sub('\\s+', ' ', q.strip()), t, 補主, 容):
        return None
    _重入[0] = 1
    try:
        r = ER.解(t)
    finally:
        _重入[0] = 0
    if r.get('status') != 'ok':
        return None
    if os.environ.get('A1六十五') != '0' and _有生字動詞(q):
        return None
    if any(('Σ' in str(s) for s in r.get('過程', []))):
        try:
            import 英文樣板_A1五十二 as F61
            if F61.出動詞(q):
                return None
        except Exception:
            pass
    return dict(r, 過程=改 + [f'改寫後：{t}'] + list(r.get('過程', [])))
族們 = (('百分比補集寬', 百分比補集寬), ('正確率反推', 正確率反推), ('百分比分割差寬', 百分比分割差寬), ('部分補集寬', 部分補集寬), ('說法重讀', 說法重讀))

def 試(q):
    if '--不要A1四十四樣板' in sys.argv or 全關():
        return None
    for 名, f in 族們:
        if f'--不要A1四十四{名}' in sys.argv:
            continue
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return (名, r)
    return None
