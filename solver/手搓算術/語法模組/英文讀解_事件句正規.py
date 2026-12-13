# -*- coding: utf-8 -*-
import os
import re
import sys
import 規則語言 as _R
import 數詞 as _數詞表
_名們 = ('歸屬長度', 'also併句', '子集分割')

def _取(鍵):
    try:
        import 引擎請求開關 as _請求
        return _請求.取(鍵)
    except Exception:
        return os.environ.get(鍵)

def 開(名=None):
    if '--不要讀解_事件句正規' in sys.argv or str(_取('事件句正規')) in ('0', 'False', 'false'):
        return False
    if 名 is None:
        return True
    return f'--不要讀解_事件句正規_{名}' not in sys.argv and str(_取(f'事件句正規_{名}')) not in ('0', 'False', 'false')
_長單 = '(?:inches|inch|centimeters|cm|millimeters|mm|feet|foot|meters)'
_歸屬RE = re.compile("\\b[A-Z][a-z]+'s (?P<物>[a-z]+) (?:was|is) (?P<n>\\d+) (?P<u>" + _長單 + ')\\b')

def _歸屬長度(q):
    m = _歸屬RE.search(q)
    if not m:
        return q
    u = m.group('u')

    def _換(k):
        代 = k.group('p')
        所 = 'his' if 代.lower() == 'he' else 'her'
        所 = 所.capitalize() if 代[0].isupper() else 所
        return f"{所} {m.group('物')} {k.group('v')}"
    後 = re.sub('\\b(?P<p>[Hh]e|[Ss]he) (?P<v>grew|grows)(?= (?:by )?\\d+ (?:more )?' + re.escape(u) + '\\b)', _換, q[m.end():])
    return q[:m.end()] + 後
_also句RE = re.compile('(?:(?<=^)|(?<=[.?!] ))(?P<s>The [a-z]+(?: [a-z]+)? (?P<v>has|had) (?P<n>\\d+) (?P<x>[a-z]+))\\. There (?:are|is|were|was) also (?P<n2>\\d+) (?P<y>[a-z]+)\\.')

def _also併句(q):

    def _換(m):
        if m.group('x') == m.group('y'):
            return m.group(0)
        return f"{m.group('s')} and {m.group('n2')} {m.group('y')}."
    return _also句RE.sub(_換, q)
_分割RE = re.compile('(?:(?<=^)|(?<=[.?!] ))(?:If )?(?P<n>\\d+) of (?:those|them|these) (?:are|were) (?P<a>[a-z]+)(?:,? and the rest (?:are|were) (?P<b>[a-z]+))?\\. ?')

def _子集分割(q):
    m = _分割RE.search(q)
    if not m:
        return q
    前 = q[:m.start()].rstrip()
    句們 = re.split('(?<=[.?!]) ', 前)
    上 = 句們[-1] if 句們 else ''
    數們 = list(re.finditer('\\b(?P<m>\\d+) (?P<x>[a-z]+)\\b', 上))
    if len(數們) != 1:
        return q
    k = 數們[0]
    M, N, x = (int(k.group('m')), int(m.group('n')), k.group('x'))
    if N > M:
        return q
    問 = q[m.end():].lower()
    if re.search('\\b' + re.escape(m.group('a')) + ' ' + re.escape(x) + '\\b', 問):
        新 = f"{N} {m.group('a')} {x}"
    elif m.group('b') and re.search('\\b' + re.escape(m.group('b')) + ' ' + re.escape(x) + '\\b', 問):
        新 = f"{M - N} {m.group('b')} {x}"
    else:
        return q
    上新 = 上[:k.start()] + 新 + 上[k.end():]
    前新 = ' '.join(句們[:-1] + [上新])
    return 前新 + ' ' + q[m.end():].lstrip()
_觸RE = re.compile('ed [a-z ]+? earning (?:\\$ ?\\d|\\d+(?:\\.\\d+)? dollars)|the first (?:two|2) days\\b|\\bsold for \\$[\\d,]+ (?:less|more) than |, which (?:is|was) \\d+(?:\\.\\d+)?% (?:less|more) than what |\\b(?:Among|Of|From) the (?:remaining|rest of the) [a-z]+ (?:who|that) |\\b(?:[Hh]e|[Ss]he) (?:grew|grows) |There (?:are|is|were|was) also \\d|\\d+ of (?:those|them|these) (?:are|were) ')

def 觸發(q):
    return bool(q and _觸RE.search(q))

def 觸發其餘母(q):
    return bool(q and (re.search('(?i)\\b(?:remaining|rest of (?:the|them))\\b', q) and re.search('%|percent|\\d/\\d|half|third|quarter|fifth', q) or re.search('(?i)\\b(?:combined|total) number of [a-z]+ (?:who|that)\\b', q)))

def 補註(q, r):
    if not isinstance(r, dict) or r.get('status') != 'ok' or (not 開()):
        return r
    try:
        七 = 七任註(q or '')
    except Exception:
        七 = []
    if 七:
        r = dict(r, 過程=[*r.get('過程', []), *七])
    if not _步開('子集分割'):
        return r
    m = _分割RE.search(q or '')
    if not m:
        return r
    try:
        q2 = _子集分割(q)
    except Exception:
        return r
    if q2 == q:
        return r
    句們 = re.split('(?<=[.?!]) ', q[:m.start()].rstrip())
    k = re.search('\\b(\\d+) ([a-z]+)\\b', 句們[-1] if 句們 else '')
    if not k or f"{m.group('n')} {m.group('a')} {k.group(2)}" not in q2:
        return r
    行 = f"【未用：子集分割的總數 {k.group(1)} {k.group(2)}（問句只問分割後的一類，{m.group('n')} of those 已給該類）】"
    return dict(r, 過程=[*r.get('過程', []), 行])
_其餘重述RE = re.compile("\\b(?P<p>Among|Of|From) the (?P<r>remaining|rest of the) (?P<x>[a-z]+) (?:who|that) (?:don't|do not|didn't|did not|are not|aren't|were not|weren't) [^,.]+, ")
_其餘前置RE = re.compile('\\bFrom (?P<p>his|her|their|the) remaining (?P<x>[a-z]+), (?P<s>he|she|they) (?P<v>[a-z]+) (?P<f>half|a third|a quarter|a fifth|\\d+/\\d+|\\d+%) of (?:his|her|their|the|them|those)(?: (?P=x))?(?=[ .,])')

def _其餘指涉(q, 名):
    if 名 == '其餘重述':
        return _其餘重述RE.sub(lambda m: f"Of the {m.group('r')} {m.group('x')}, ", q)
    return _其餘前置RE.sub(lambda m: f"{m.group('s').capitalize()} {m.group('v')} {m.group('f')} of {m.group('p')} remaining {m.group('x')}", q)
_售A = re.compile('\\b(?:it|the [a-z]+) sold for \\$(?P<x>[\\d,]+) (?P<d>less|more) than (?P<k>[a-z]+|\\d+) times (?:more )?than (?:he|she|they) (?:had )?made (?:on|for) (?:his|her|their) previous (?P<n>[a-z]+)\\.')
_售V = 'If (?:he|she|they) received \\$(?P<v>[\\d,]+) for the sale of (?:his|her|their) (?:most )?recent {n}, how much[^?]*?previous {n}\\?'
_百A = re.compile('(?P<s>[A-Z][a-z]+|he|she|they) (?P<v>[a-z]+) (?P<n>\\d+(?:\\.\\d+)?) (?P<u>[a-z]+) of (?P<x>[a-z]+), which (?:is|was) (?P<p>\\d+(?:\\.\\d+)?)% (?P<d>less|more) than what (?:he|she|they|[A-Z][a-z]+) (?P=v) (?P<t>[a-z][a-z ]*?)\\. ')

def _比較逆求(q):

    def _句首(i):
        k = max(q.rfind('. ', 0, i), q.rfind('? ', 0, i), q.rfind('! ', 0, i))
        return 0 if k < 0 else k + 2
    m = _售A.search(q)
    if m:
        mv = re.search(_售V.format(n=re.escape(m.group('n'))), q[m.end():])
        if mv:
            n = m.group('n')
            a = f"The price of the recent {n} was ${m.group('x')} {m.group('d')} than {m.group('k')} times the price of the previous {n}."
            b = f"The price of the recent {n} was ${mv.group('v')}. What was the price of the previous {n}?"
            return (q[:_句首(m.start())].rstrip() + ' ' + a + ' ' + b + q[m.end() + mv.end():]).strip()
    m = _百A.search(q)
    if m:
        後 = q[m.end():]
        if re.match('(?i)how (?:much|many)\\b[^?]*\\b' + re.escape(m.group('t')) + '\\s*\\?\\s*$', 後) and (not re.search('\\d', q[:m.start()])):
            from fractions import Fraction
            f = 1 - Fraction(m.group('p')) / 100 if m.group('d') == 'less' else 1 + Fraction(m.group('p')) / 100
            fs = format(float(f), 'g')
            x = m.group('x')
            return f"The price of the recent {x} was {fs} times the price of the previous {x}. The price of the recent {x} was {m.group('n')}. What was the price of the previous {x}?"
    return q
_前兩天RE = re.compile('^(?P<S>[A-Z][a-z]+) (?P<v>found|collected|picked|caught|gathered) (?P<a>\\d+) (?P<x>[a-z]+)(?P<地> [^.]*)?\\. The next day, (?P<代>he|she|they) (?P=v) another (?P<b>\\d+)(?: (?P=x))?, and the following day, (?:(?:he|she|they) (?P=v) (?P<k1>' + _R.編譯('運算·倍·字', 位置='倍數.事件句正規.前兩天k1') + '|\\d+ times) the number (?:he|she|they) (?:got|found|collected|picked|caught|gathered) (?:from|on|in|over|during) the first (?:two|2) days|(?:he|she|they) (?P=v) (?P<k>' + _R.編譯('運算·倍·字', 位置='倍數.事件句正規.前兩天k') + '|\\d+ times) as many(?: (?P=x))? as (?:he|she|they) (?:had|already had|had collected)|(?:his|her|their) (?:collection|pile|number of (?P=x)) (?P<k2>doubled|tripled|quadrupled))\\. ')
_倍增k = {**_R.值('運算·倍·字', '倍'), **{w: v - 1 for w, v in _R.值('運算·倍', '倍').items() if w in ('doubled', 'tripled', 'quadrupled')}}
_賺錢RE = re.compile('\\b(?P<S>[A-Z][a-z]+) (?P<a>[a-z]+ed [a-z ]+?) earning (?P<n>\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars) and (?P<b>[a-z]+ed [a-z ]+?) earning (?P<m>\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars)\\.')

def _分詞賺錢(q):

    def _換(m):
        return f"{m.group('S')} earned {m.group('n')}. {m.group('S')} earned {m.group('m')}."
    return _賺錢RE.sub(_換, q)

def _前兩天(q, 名):
    m = _前兩天RE.search(q)
    if not m or ('前兩天合計' if m.group('k1') else '前兩天倍增') != 名:
        return q
    w = m.group('k1') or m.group('k') or m.group('k2')
    k = _倍增k.get(w) or int(w.split()[0])
    S, x, 代 = (m.group('S'), m.group('x'), m.group('代'))
    return f"{S} had {m.group('a')} {x}. {代.capitalize()} found {m.group('b')} more {x}. Then {代} found {k} times the number of {x} {代} had. " + q[m.end():]
標記 = {'total綁定': ('通用', '整體與部分（合計＝部分和；問另一部分＝合計−已知部分）'), 'and雙意': ('通用', '整體與部分＋爭議（沒 total 的 N on A and B：合計／各自 兩讀）'), '前兩天倍增': ('單句型', '整體與部分（前面合計當基準）＋倍數比較'), '報名存在句': ('單句型', '集合宣告（N X 做了某事＝有 N X 的群體）'), '並列子集': ('單句型', '整體與部分（There were N1 A and N2 B＋The rest＝上一句群體的子集）'), '條件附加費': ('單句型', '價格組成（單價×件＋率×時間）'), '等分無量刪': ('單句型', '資訊省略偵測（只說等分沒給量＝不進帳）'), '每件折扣': ('單句型', '量改變：打折＝原價−折扣（ 利息／打折同一概念）'), '異類並列刪': ('單句型', '所求過濾：and 並列賓語中不是所問名詞的那份＝干擾'), '率無時刪': ('單句型', '速率（移動的率；題目沒給時間＝不參與）→ 不進帳的描述'), '離開問句': ('單句型', 'left 雙義（離開／剩下）：題身有 some left 事件 → 問句 left＝離開的量'), '上限句刪': ('單句型', '比較／上限（約束不是事件；問現在量時不參與）→ 不進帳的描述'), '錯字過去式': ('單句型', '構詞修復（不規則動詞誤加 ed：giveed→gave）')}
_量 = '(?P<n>\\d+(?:\\.\\d+)?)'
_花動 = '(?P<v>spends|spent|uses|used|pays|paid)'
_and項 = '(?P<A>[a-z]+(?: [a-z]+)?) and (?P<B>[a-z]+(?: [a-z]+)?)'
_總們 = (re.compile('(?P<S>\\b[A-Z][a-z]+|\\b[Hh]e|\\b[Ss]he) ' + _花動 + ' (?:a total of|a combined) ' + _量 + ' (?P<u>[a-z]+) (?:on|for) ' + _and項 + '(?P<尾>(?: every ?day| each day| per day)?)\\.'), re.compile('(?P<S>\\b[A-Z][a-z]+|\\b[Hh]e|\\b[Ss]he) ' + _花動 + ' ' + _量 + ' (?P<u>[a-z]+) (?:in total|in all|total|altogether) (?:on|for) ' + _and項 + '(?P<尾>(?: every ?day| each day| per day)?)\\.'), re.compile('(?P<S>\\b[A-Z][a-z]+|\\b[Hh]e|\\b[Ss]he) ' + _花動 + ' ' + _量 + ' (?P<u>[a-z]+) (?:on|for) ' + _and項 + ' (?:in total|in all|altogether)(?P<尾>(?: every ?day| each day| per day)?)\\.'))
_無總 = re.compile('(?P<S>\\b[A-Z][a-z]+|\\b[Hh]e|\\b[Ss]he) ' + _花動 + ' ' + _量 + ' (?P<u>[a-z]+) (?:on|for) ' + _and項 + '(?P<尾>(?: every ?day| each day| per day)?)\\.')

def _尾詞(x):
    return x.split()[-1].lower()

def _合計部分(q, m):
    句首 = max(q.rfind('. ', 0, m.start()), q.rfind('? ', 0, m.start()))
    句首 = 0 if 句首 < 0 else 句首 + 2
    前 = q[:句首]
    後 = q[m.end():].strip()
    A, B, u = (_尾詞(m.group('A')), _尾詞(m.group('B')), m.group('u'))
    mk = re.match('(?:If )?(?:[Hh]e|[Ss]he|they|[A-Z][a-z]+) (?:spends|spent|uses|used|pays|paid) ' + '(?P<k>\\d+(?:\\.\\d+)?) ' + re.escape(u) + ' (?:on|for) (?P<X>[a-z]+(?: (?!every|each\\b|per\\b)[a-z]+)?)(?: every ?day| each day| per day)?\\.\\s*', 後)
    if not mk:
        return None
    已 = _尾詞(mk.group('X'))
    if 已 not in (A, B):
        return None
    另 = B if 已 == A else A
    問 = 後[mk.end():]
    if not re.match('(?i)how (?:many|much)\\b[^?]*\\b(?:on|for) (?:[a-z]+ )?' + re.escape(另) + '\\b[^?]*\\?\\s*$', 問):
        return None
    S = m.group('S')
    if S.lower() in ('he', 'she'):
        人 = re.findall('\\b([A-Z][a-z]+)\\b', 前)
        S = 人[-1] if 人 and 人[-1] not in ('Every', 'Each', 'If', 'The') else S.capitalize()
    v = 'spent' if u.startswith('dollar') else 'used'
    新 = f"{S} had {m.group('n')} {u}. {S} {v} {mk.group('k')} {u}. How many {u} did {S} have left?"
    註 = f"【讀法：{m.group('n')} {u} on {m.group('A')} and {m.group('B')}＝{A}、{B} 合計 {m.group('n')}；{已} {mk.group('k')} → {另}＝合計−{已}（{A}+{B}={m.group('n')}）】"
    return ((前 + 新).strip(), 註)

def _合計綁定(q, 名):
    m = next((m for R in _總們 if (m := R.search(q))), None)
    if (m is not None) != (名 == 'total綁定'):
        return q
    m = m or _無總.search(q)
    r = _合計部分(q, m) if m else None
    return r[0] if r else q

def 雙意讀法(q):
    if not q or any((R.search(q) for R in _總們)):
        return None
    m = _無總.search(q)
    if not m:
        return None
    r = _合計部分(q, m)
    if not r:
        return None
    return (r[0], m.group('n'))
_報名RE = re.compile('(?:(?<=^)|(?<=[.?!] ))(?P<n>\\d+) (?P<x>[a-z]+) (?:signed up|enrolled|registered) (?:for|in) (?P<y>[a-z]+(?: [a-z]+){0,2})\\. ')

def _報名存在句(q):
    m = _報名RE.search(q)
    if not m or not re.search('\\b[Tt]he rest of the ' + re.escape(m.group('x')) + '\\b', q[m.end():]):
        return q
    return q[:m.start()] + f"There were {m.group('n')} {m.group('x')} in {m.group('y')}. " + q[m.end():]
_並列子集RE = re.compile('(?P<上>There (?:were|are) (?P<N>\\d+) (?P<x>[a-z]+)[^.]*\\. )There (?:were|are) (?P<a>\\d+) (?P<A>[a-z]+(?: [a-z]+)?) and (?P<b>\\d+) (?P<B>[a-z]+(?: [a-z]+)?)\\. (?=The rest of the (?P=x)\\b)')

def _並列子集(q):

    def _換(m):
        if int(m.group('a')) + int(m.group('b')) > int(m.group('N')):
            return m.group(0)
        return m.group('上') + f"{m.group('a')} of them were {m.group('A')} and {m.group('b')} of them were {m.group('B')}. "
    return _並列子集RE.sub(_換, q)
_附加費RE = re.compile('(?:(?<=^)|(?<=[.?!] ))[A-Z][^.]*? (?:offering|offered|having|had) a (?:special|deal|sale) on (?P<x>[a-z]+(?: [a-z]+)?) for \\$(?P<p>\\d+(?:\\.\\d+)?) each\\. But only if you (?:spent|spend|pay|paid) (?:\\$(?P<r1>\\d+(?:\\.\\d+)?)|(?P<r2>\\d+(?:\\.\\d+)?) dollars) a (?P<t>month|week|year) for (?P<k>\\d+) (?P=t)s\\. How much would it (?:end up )?cost(?:ing)? you(?: in)? total if you (?:bought|buy) (?P<q>\\d+) (?:[a-z]+ )?(?:phone|phones|[a-z]+)\\?\\s*$')

def _條件附加費(q):
    m = _附加費RE.search(q)
    if not m:
        return q
    x = m.group('x').split()[-1]
    單 = x[:-1] if x.endswith('s') else x
    r = m.group('r1') or m.group('r2')
    t = m.group('t')
    return q[:m.start()] + f"There are {m.group('q')} {單}-items. Each {單}-item costs ${m.group('p')}. There are {m.group('k')} {t}-items. Each {t}-item costs ${r}. How much money is spent?"
_等分無量RE = re.compile(', each with the same number of [a-z]+(?=\\.)')

def _等分無量刪(q):
    m = re.search('\\b(?P<x>[a-z]+?)s?, each with the same number of [a-z]+(?=\\.)', q)
    if not m:
        return q
    問 = re.split('(?<=[.!]) ', q)[-1]
    if re.search('(?i)\\b(?:each|per|every|one) ' + re.escape(m.group('x')), 問):
        return q
    return _等分無量RE.sub('', q)
_折扣RE = re.compile('(?P<前>Each (?P<x>[a-z]+(?: of [a-z]+)?) costs )(?P<p>\\d+(?:\\.\\d+)?)(?P<u> dollars)\\. If there is a discount of (?P<d>\\d+(?:\\.\\d+)?) dollars on each (?P<y>[a-z]+)\\. ')

def _每件折扣(q):

    def _換(m):
        vs = m.group('x').startswith(m.group('y')) and _減價(m.group('p'), m.group('d'))
        return f"{m.group('前')}{vs}{m.group('u')}. " if vs else m.group(0)
    return _折扣RE.sub(_換, q)
_異類並列RE = re.compile('(?P<前>\\b(?:found|collected|got|picked|bought) (?P<a>\\d+) more (?P<c>[a-z]+) of (?P<X>[a-z]+)) and (?P<b>\\d+) (?:more )?(?P=c) of (?P<Y>[a-z]+)\\.')

def _異類並列刪(q):
    問 = re.split('(?<=[.!]) ', q)[-1]

    def _換(m):
        if m.group('X') == m.group('Y') or not re.search('\\b' + re.escape(m.group('c')) + ' of ' + re.escape(m.group('X')) + '\\b', 問) or re.search('\\b' + re.escape(m.group('Y')) + '\\b', 問):
            return m.group(0)
        return m.group('前') + '.'
    return _異類並列RE.sub(_換, q)
_率無時RE = re.compile('(?:(?<=^)|(?<=[.?!] ))(?:If )?(?:they|he|she|it|[A-Z][a-z]+) (?:are|is|were|was) (?:travelling|traveling|moving|walking|driving|going|climbing) at (?:a )?speed of \\d+(?:\\.\\d+)?(?: [a-z]+(?: per [a-z]+)?)?\\. ?')

def _率無時刪(q):
    m = _率無時RE.search(q)
    if not m or re.search('(?i)\\b(?:hours?|minutes?|seconds?|days?|time|long|when)\\b', q[:m.start()] + q[m.end():]):
        return q
    return (q[:m.start()] + q[m.end():]).strip()

def _離開問句(q):
    if not re.search('\\bsome (?:of them |[a-z]+ )?left\\b', q):
        return q
    return re.sub('(?<=[.?!] )How many (?P<x>[a-z]+) left\\?\\s*$', lambda m: f"How many {m.group('x')} had left?", q)
_上限RE = re.compile("(?:(?<=^)|(?<=[.?!] ))Each [a-z]+ (?:can not|cannot|can't) (?:have|hold|carry|take) more than \\d+ [a-z]+\\. ?")

def _上限句刪(q):
    m = _上限RE.search(q)
    if not m:
        return q
    問 = re.split('(?<=[.!]) ', q)[-1]
    if not re.search('(?i)\\b(?:now|in all|altogether|total)\\b', 問) or re.search('(?i)\\b(?:more can|can|fit|need|needed|full|room)\\b', 問):
        return q
    return (q[:m.start()] + q[m.end():]).strip()
_錯字過去 = {'giveed': 'gave', 'taked': 'took', 'buyed': 'bought', 'eated': 'ate', 'finded': 'found', 'getted': 'got', 'maked': 'made', 'selled': 'sold'}

def _錯字過去式(q):
    return re.sub('\\b(' + '|'.join(_錯字過去) + ')\\b', lambda m: _錯字過去[m.group(1)], q)

def _分數詞同義(q):
    return re.sub('(?<!remaining )\\b([Aa]|[Oo]ne) fourth\\b(?= of (?:his|her|their) [a-z]+)', lambda m: ('A' if m.group(1)[0].isupper() else 'a') + ' quarter', q)
_近義RE = re.compile('(?:Knowing|Given) that there (?:are|were) (?P<n>\\d+) (?P<x>[a-z]+)s(?P<地> in [A-Z][A-Za-z ]+?)? and that each (?P<y>[a-z]+) (?P<v>will have|has|had|gets|will get) (?P<m>\\d+) (?P<z>[a-z ]+?)(?: bought by [a-z ]+)?, (?P<問>how many [^?]+\\?)\\s*$')

def _近義回指(q):
    m = _近義RE.search(q)
    if not m or m.group('x') == m.group('y') or len(re.findall('\\b' + re.escape(m.group('y')) + 's?\\b', q)) != 1:
        return q
    z = m.group('z').split()[-1]
    mb = re.search('\\bbought (?P<N>\\d+) ' + re.escape(z) + '\\b', q[:m.start()])
    if not mb:
        return q
    return f"The council had {mb.group('N')} {z}. It gave {m.group('m')} {z} to each of the {m.group('n')} {m.group('x')}s. How many {z} are left?"
_關係修飾RE = re.compile('(?:\\b(?P<S>[Hh]e|[Ss]he)| and) dollops each [a-z]+ with some (?P<x>[a-z ]+?) that costs \\$(?P<p>\\d+(?:\\.\\d+)?) and then the \\$(?P<p2>\\d+(?:\\.\\d+)?) (?P<y>[a-z]+)\\.')

def _關係修飾(q):
    人 = re.findall('\\b(?!For\\b|He\\b|She\\b|The\\b|This\\b)([A-Z][a-z]+) (?:is|was|buys|bought)\\b', q)

    def _換(m):
        S = 人[0] if 人 else (m.group('S') or 'He').capitalize()
        return (f"{S} buys the {m.group('x')} for ${m.group('p')}. " if m.group('S') else f". {S} buys the {m.group('x')} for ${m.group('p')}. ") + f"{S} buys the {m.group('y')} for ${m.group('p2')}."
    return _關係修飾RE.sub(_換, q)
_each分配RE = re.compile("^(?P<A>[A-Z][a-z]+) and (?P<B>[A-Z][a-z]+) each (?P<v>eat|eats|drink|drinks|buy|buys|read|reads) (?P<清>(?:\\d+ [a-z]+(?: [a-z' ]+?)?, )+and \\d+ [a-z]+(?: [a-z' ]+?)?)\\. (?P<問>What is the total number of [^?]+? the two (?:consume|eat|drink|buy|read)(?: in a day)?\\?)\\s*$")

def _each分配(q):
    m = _each分配RE.search(q)
    if not m:
        return q
    項 = re.findall('(\\d+) ([a-z]+)', m.group('清'))
    v = m.group('v') if m.group('v').endswith('s') else m.group('v') + 's'
    清 = ', '.join((f'{n} {x}' for n, x in 項[:-1])) + f', and {項[-1][0]} {項[-1][1]}'
    return f"{m.group('A')} {v} {清}. {m.group('B')} {v} {清}. How many foods do they {m.group('v').rstrip('s')} in total?"
標記.update({'分數詞同義': ('通用', '數字詞正規（分數詞表統一；a fourth＝a quarter）'), '其餘前置': ('單句型', '整體與部分（of the remaining＝上一層剩下；同六任 其餘重述）'), '近義回指': ('單句型', '近義指涉（park／square 指同一組地點；應接代指段）'), '關係修飾': ('單句型', '關係子句修飾對象（that costs 修飾最近的名詞，不是 each 的那個）'), 'each分配': ('單句型', 'each 的作用域（作用到並列清單每一項＋群組每一人；接群組名合計）'), '活動泛化': ('單句型', '所求過濾的反面：問句沒限定活動＝同動詞的事件全算（played tag／played cards → played）')})

def _活動泛化(q):
    問 = re.split('(?<=[.!]) ', q)[-1]
    if not re.search('(?i)\\bhow many [a-z]+ did (?:he|she|they|[A-Z][a-z]+) play with\\b', 問):
        return q
    前 = q[:len(q) - len(問)]
    活 = set(re.findall('\\bplayed ([a-z]+) with \\d+\\b', 前))
    if len(活) < 2:
        return q
    return re.sub('\\bplayed [a-z]+ with (?=\\d+\\b)', 'played with ', 前) + 問
_數詞 = {**_數詞表.冠, **_數詞表.一到(12)}
_分母詞 = {'half': 2, 'halves': 2, 'third': 3, 'fourth': 4, 'quarter': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10}
_分P = '(?:(?P<w1>an?|one|two|three|four|five|six|seven|eight|nine)[- ](?P<w2>halves|half|thirds?|fourths?|quarters?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)|(?P<h>half)|(?P<a>\\d+)/(?P<b>\\d+)|(?P<p>\\d+(?:\\.\\d+)?)(?:%| percent)|(?P<n>\\d+|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve))'
_繫 = '(?:are|were|is|was|will be|have been|had been|are being|were being)'
_子句RE = re.compile('(?i)^' + _分P + '(?: of (?P<基>the remaining(?: [a-z]+)?|the rest(?: of (?:the [a-z]+|them))?|the remainder|them|those|these|the [a-z]+|(?:his|her|their) [a-z]+))? ' + _繫 + " (?P<謂>[a-z][a-z' -]*)$")
_其餘RE = re.compile('(?i)^(?:the rest|the remainder|the remaining(?: ones)?|the other(?: [a-z]+)?)(?: of (?:the [a-z]+|them))? ' + _繫 + " (?P<謂>[a-z][a-z' -]*)$")
_切子句 = re.compile('(?i)(?:,? and |, |,? while )(?=(?:\\d|half\\b|an?\\b|one\\b|two\\b|three\\b|four\\b|five\\b|six\\b|seven\\b|eight\\b|nine\\b|ten\\b|the rest\\b|the remain|the other\\b))')
_虛 = {'are', 'were', 'is', 'was', 'will', 'be', 'been', 'the', 'a', 'an', 'of', 'in', 'to', 'for', 'with', 'and', 'currently', 'fully', 'all', 'only', 'still', 'being', 'have', 'had', 'not', 'yet', 'next', 'by', 'on', 'at', 'from'}
_二分 = {'boys': 'girls', 'girls': 'boys', 'men': 'women', 'women': 'men', 'adults': 'children', 'children': 'adults', 'male': 'female', 'female': 'male', 'males': 'females', 'females': 'males'}

def _分數字(m):
    if m.group('w1'):
        w = m.group('w2').lower().rstrip('s')
        w = 'half' if w.startswith('hal') else w
        return (f"{_數詞[m.group('w1').lower()]}/{_分母詞[w]}", True)
    if m.group('h'):
        return ('1/2', True)
    if m.group('a'):
        return (f"{m.group('a')}/{m.group('b')}", True)
    if m.group('p'):
        return (f"{m.group('p')}/100", True)
    n = m.group('n').lower()
    return (str(_數詞.get(n, n)), False)

def _詞(謂):
    return {w for w in re.findall('[a-z]+', 謂.lower()) if w not in _虛}
_所有格分數RE = re.compile('(?:(?<=^)|(?<=[.?!] ))(?P<S>[A-Z][a-z]+) (?P<v>gives|gave|sells|sold|donates|donated|lends|lent) (?P<R>[A-Z][a-z]+ )?(?P<F>' + _分P + ') of (?:her|his|their) (?P<N>\\d+) (?P<X>[a-z]+)(?P<尾> to [A-Z][a-z]+)?\\.')

def _所有格分數(q):
    from fractions import Fraction

    def _換(m):
        f, 是 = _分數字(m)
        k = Fraction(f) * int(m.group('N'))
        if not 是 or k.denominator != 1 or (not 0 < k < int(m.group('N'))):
            return m.group(0)
        問 = re.split('(?<=[.!?])\\s+', q.strip())[-1]
        頭 = f"{m.group('S')} has {m.group('N')} {m.group('X')}. "
        頭 = 頭 if re.search('\\b' + m.group('S') + '\\b', 問) and 頭.strip() not in q else ''
        return f"{頭}{m.group('S')} {m.group('v')} {m.group('R') or ''}{k.numerator} {m.group('X')}{m.group('尾') or ''}."
    return _所有格分數RE.sub(_換, q)
_整體人RE = re.compile('^(?P<S>(?!There\\b|The\\b|In\\b|At\\b|On\\b|A\\b|An\\b|If\\b|For\\b)[A-Z][a-z]+) (?:has|had|have|picked|collected|bought|made|ordered|baked|caught|received|got|owns|owned|put) ')

def _子集分數(q):
    句們 = re.split('(?<=[.?!])\\s+', q.strip())
    if len(句們) < 3 or not 句們[-1].lower().startswith('how many ') or (not 句們[-1].endswith('?')):
        return q
    for i in range(1, len(句們) - 1):
        鏈 = []
        j = i
        while j < len(句們) - 1:
            s = 句們[j].rstrip('.')
            if not 句們[j].endswith('.'):
                break
            部們 = _切子句.split(s)
            解們 = []
            for 部 in 部們:
                m = _子句RE.match(部.strip())
                if m and (not re.search('\\d', m.group('謂'))):
                    解們.append(('部', m))
                    continue
                k = _其餘RE.match(部.strip())
                if k and (not re.search('\\d', k.group('謂'))):
                    解們.append(('餘', k))
                    continue
                解們 = None
                break
            if not 解們:
                break
            鏈.append(解們)
            j += 1
        if not 鏈 or not any((t == '部' and _分數字(m)[1] for 解們 in 鏈 for t, m in 解們)):
            continue
        break
    else:
        return q
    前句, 後句們, 問 = (句們[i - 1], 句們[j:-1], 句們[-1])
    人 = _整體人RE.match(前句)
    if 人:
        主, 新前 = (人.group('S'), 前句)
        新前 = re.sub('\\b(?P<N>\\d+) (?P<A>[a-z]+)s that (?:are|were) each (?P<v>cut|divided|sliced) into (?P<M>\\d+) (?P<B>[a-z]+)\\.$', lambda k: f"{k.group('N')} {k.group('A')}s. Each {k.group('A')} has {k.group('M')} {k.group('B')}.", 新前)
        ms = re.findall('\\b\\d+ (?:[a-z-]+ ){0,2}?([a-z]+)(?=[ ,.]|$)', 前句)
        X們 = set(ms)
    else:
        ms = list(re.finditer('\\b(?P<N>\\d+) (?:[a-z-]+ ){0,2}?(?P<X>[a-z]+)(?= (?:in|on|at|that|who|which|for|to)\\b|[,.]|$)', 前句))
        if len(ms) != 1 or re.search('\\d', 前句[:ms[0].start()] + 前句[ms[0].end():]) or 後句們:
            return q
        主, X們 = ('The group', {ms[0].group('X')})
        新前 = f"The group had {ms[0].group('N')} {ms[0].group('X')}."
    if 後句們 and (not 人):
        return q
    帳們, 部謂, 餘謂, X = ([], set(), None, None)
    for 解們 in 鏈:
        for t, m in 解們:
            if t == '餘':
                if 餘謂 is not None:
                    return q
                餘謂 = _詞(m.group('謂'))
                continue
            if 餘謂 is not None:
                return q
            基 = (m.group('基') or '').lower()
            w = 基.split()[-1] if 基 else ''
            if 基.startswith('the ') and w not in ('remaining', 'rest', 'remainder', 'them') and (not 基.startswith('the rest of')):
                if w not in X們:
                    return q
                X = w
            elif 基.startswith(('his ', 'her ', 'their ')):
                if w not in X們:
                    return q
                X = w
            elif 基.startswith('the remaining ') and w != 'remaining':
                if w not in X們 and w != 'ones':
                    return q
                X = X or (w if w != 'ones' else None)
            餘 = 基.startswith(('the remaining', 'the rest', 'the remainder'))
            f, 是分 = _分數字(m)
            部謂 |= _詞(m.group('謂'))
            帳們.append((f, 是分, 餘))
    if X is None:
        X = next(iter(X們)) if len(X們) == 1 else None
    if not X or not 帳們:
        return q
    問低 = 問.lower()
    問詞 = set(re.findall('[a-z]+', 問低))
    if 問詞 & 部謂 - ({X} | (餘謂 or set())):
        return q
    問餘 = bool(餘謂 and 問詞 & 餘謂 - {X}) or bool(re.search('\\b(?:left|remain|remaining)\\b', 問低))
    if not 問餘 and len(帳們) == 1 and (not 餘謂):
        對 = {_二分[w] for w in 部謂 if w in _二分}
        問餘 = bool(對 & 問詞)
        if 問餘 and os.environ.get('讀英文十八子集二分', '1') != '0':
            return q
    if not 問餘:
        return q
    整塊 = [(f, 是分) for f, 是分, 餘 in 帳們 if not 餘]
    if any((not 餘 for _, _, 餘 in 帳們[len(整塊):])):
        return q
    句 = []
    if 整塊:
        句.append(f'{主} gave away ' + ' and '.join((f'{f} of the {X}' if 是分 else f'{f} {X}' for f, 是分 in 整塊)) + '.')
    for f, 是分, 餘 in 帳們[len(整塊):]:
        句.append(f'{主} gave away {f} of the remaining {X}.' if 是分 else f'{主} gave away {f} {X}.')
    新問 = f'How many {X} are left?'
    前 = ' '.join(句們[:i - 1])
    if not 人 and re.search('\\d', 前):
        return q
    新 = ' '.join((x for x in (前, 新前, ' '.join(句), ' '.join(後句們), 新問) if x))
    if 新前 != 前句:
        try:
            import 英文讀解_六四 as _六四
            x = _六四.率展開(re.split('(?<=[.?!])\\s+', 新))
            if x:
                新 = ' '.join(x[0])
        except Exception:
            pass
    return 新
_均問們 = (re.compile('(?i)how much (?:will|does|did|would|do) (?:this|the) [a-z ]+? cost per person\\?\\s*$'), re.compile('(?i)how much (?:will|does|did|would|do) each (?:person|friend|of them) (?:have to |need to |needs to )?(?:pay|contribute|owe)(?: [^?]*)?\\?\\s*$'), re.compile("(?i)how much will each (?:person|friend)(?:'s|’s) share be\\?\\s*$"))
_均動 = '(?:will |all )?(?:plan (?:on|to) )?(?:split|splitting|share|sharing|divide|dividing)'
_均條RE = re.compile('(?i)(?:,? if (?:they|we) ' + _均動 + ' the (?:bill|cost|costs|total) (?:equally|evenly)(?=\\?)|\\bif (?:they|we) ' + _均動 + ' the (?:bill|cost|costs|total) (?:equally|evenly), )')
_均句RE = re.compile('(?:(?<=^)|(?<=[.?!] ))(?:They|We) (?:all )?(?:decide|decided|agree|agreed) to (?:split|share|divide) the [a-z]+(?: of the [a-z]+)? (?:equally|evenly)\\. ?')
_供RE = re.compile('(?:(?<=^)|(?<=[.?!] ))(?:This|The) [a-z ]+? (?:will serve|serves|is enough for|feeds) (?P<n>\\d+) people\\. ?')

def _人數(q):
    if (m := re.search('\\b[A-Z][a-z]+ and (?P<n>\\d+|' + '|'.join(_數詞) + ') of (?:his|her|their) friends\\b', q)):
        n = m.group('n').lower()
        return int(_數詞.get(n, n)) + 1
    if re.search('^[A-Z][a-z]+ and (?:his|her) (?:best )?friend [A-Z][a-z]+\\b', q):
        return 2
    if (m := re.match('^(?P<名>(?:[A-Z][a-z]+, )+[A-Z][a-z]+,? and [A-Z][a-z]+|[A-Z][a-z]+ and [A-Z][a-z]+) (?!of\\b)[a-z]+', q)):
        return len(re.findall('[A-Z][a-z]+', m.group('名')))
    if (m := re.match('(?i)^(?P<n>\\d+|two|three|four|five|six|seven|eight|nine|ten) (?:friends|people|coworkers|classmates)\\b', q)):
        n = m.group('n').lower()
        return int(_數詞.get(n, n))
    if len((m := re.findall('\\bfor (\\d+) people\\b', q))) == 1:
        return int(m[0])
    return None
_星期 = ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')
_週間RE = re.compile('(?i)\\bfor (?P<n>\\d+) days from (?P<d1>' + '|'.join(_星期) + ') to (?P<d2>' + '|'.join(_星期) + ')\\b')
_平日價RE = re.compile('(?:(?<=^)|(?<=[.?!] ))The (?:[a-z]+ )?rate for weekdays is \\$(?P<p>\\d+(?:\\.\\d+)?) per day\\. ?')
_週末價RE = re.compile('(?:(?<=^)|(?<=[.?!] ))The weekend (?:[a-z]+ )?rate is \\$(?P<p>\\d+(?:\\.\\d+)?) per day\\. ?|(?:(?<=^)|(?<=[.?!] ))The (?:[a-z]+ )?rate for weekends is \\$(?P<p2>\\d+(?:\\.\\d+)?) per day\\. ?')
_人數句RE = re.compile('(?:(?<=^)|(?<=[.?!] ))[A-Z][a-z]+ (?:is|was|are|were) planning (?:a|an) [a-z ]+? for \\d+ people\\. ?')
_計畫花費RE = re.compile('(?:(?<=^)|(?<=[.?!] ))(?:They|He|She|[A-Z][a-z]+) (?:also )?plans? (?:on|to) (?:renting|rent|buying|buy|getting|get) (?:a|an|the) (?P<x>[a-z]+(?: [a-z]+)?) that (?:will cost|costs|cost) \\$(?P<p>\\d+(?:\\.\\d+)?)\\.')
_清單RE = re.compile('(?:(?<=^)|(?<=[.?!] ))[^.?!]*? ordered the following: (?P<列>[^.?!]+(?:\\.\\d+[^.?!]*)*)\\.')
_清單項RE = re.compile('^(?:and )?(?P<n>a|an|\\d+) (?P<x>[a-z]+)(?: of [^,]+?)? that (?:cost|costs) \\$(?P<p>\\d+(?:\\.\\d+)?)(?P<each> each)?$')
_折價券RE = re.compile('(?:(?<=^)|(?<=[.?!] ))The total (?:price|cost|bill) of the (?P<x>[a-z]+) (?:comes to|is|was|came to) \\$(?P<t>\\d+(?:\\.\\d+)?) and (?:they|we|he|she) (?:have|has|had|used|use) a coupon for \\$(?P<d>\\d+(?:\\.\\d+)?)\\.')

def _減價(p, d):
    from fractions import Fraction
    v = Fraction(p) - Fraction(d)
    return None if v <= 0 else str(v.numerator) if v.denominator == 1 else format(float(v), 'g')

def _複(x):
    return x + ('es' if re.search('(?:s|sh|ch|x|z)$', x) else 's')

def _價目句(主, 動, n, 物, p):
    return f'{主} {動} {n} {物} for ${p} each.'

def _週間計價(身):
    m, m平, m末 = (_週間RE.search(身), _平日價RE.search(身), _週末價RE.search(身))
    if not (m and m平 and m末):
        return 身
    i, j = (_星期.index(m.group('d1').lower()), _星期.index(m.group('d2').lower()))
    天 = [_星期[(i + k) % 7] for k in range((j - i) % 7 + 1)]
    末 = sum((d in ('saturday', 'sunday') for d in 天))
    if len(天) != int(m.group('n')):
        return 身
    s0, s1 = (身.rfind('. ', 0, m.start()) + 1, 身.find('. ', m.end()))
    s1 = len(身) if s1 < 0 else s1 + 2
    句 = ([_價目句('They', 'rented', len(天) - 末, 'weekdays', m平.group('p'))] if len(天) - 末 else []) + ([_價目句('They', 'rented', 末, 'weekend days', m末.group('p') or m末.group('p2'))] if 末 else [])
    return _平日價RE.sub('', _週末價RE.sub('', 身[:s0] + (' ' if s0 else '') + ' '.join(句) + ' ' + 身[s1:]))

def _計畫花費(身):
    if not _計畫花費RE.search(身):
        return 身
    return _人數句RE.sub('', _計畫花費RE.sub(lambda k: f"The {k.group('x')} costs ${k.group('p')}.", 身))

def _清單計價(身):
    m = _清單RE.search(身)
    項們 = [_清單項RE.match(x.strip()) for x in re.split(',\\s*', m.group('列'))] if m else []
    if not (項們 and all(項們) and (len(項們) >= 2) and any((k.group('each') for k in 項們))):
        return 身
    句 = [_價目句('They', 'bought', 1 if k.group('n') in ('a', 'an') else k.group('n'), k.group('x'), k.group('p')) for k in 項們]
    return 身[:m.start()] + ' '.join(句) + 身[m.end():]

def _折價券(身):
    m = _折價券RE.search(身)
    v = m and _減價(m.group('t'), m.group('d'))
    return 身[:m.start()] + f"They paid ${v} for the {m.group('x')}." + 身[m.end():] if v else 身
_總額步 = (('週間計價', _週間計價), ('計畫花費', _計畫花費), ('清單計價', _清單計價), ('折價券', _折價券))

def _總額正規(身):
    名們 = []
    for 名, f in _總額步:
        if _步開(名) and (身2 := f(身)) != 身:
            身 = 身2
            名們.append(名)
    return (re.sub('\\s+', ' ', 身).strip(), 名們)

def 均分(q):
    if not q or not 開('均分問句'):
        return None
    q = q.strip()
    問句 = re.split('(?<=[.!?])\\s+', q)[-1]
    if not any((R.search(問句) for R in _均問們)):
        return None
    m供 = _供RE.search(q)
    條 = _均條RE.search(q) or _均句RE.search(q)
    if m供:
        n, 身 = (int(m供.group('n')), q[:m供.start()] + q[m供.end():])
    elif 條:
        n = _人數(q)
        身 = q[:條.start()] + (' ' if 條.group(0).endswith(', ') else '') + q[條.end():] if 條.re is _均條RE else q[:條.start()] + q[條.end():]
    else:
        return None
    if not n or n < 2:
        return None
    身 = re.sub('\\s+', ' ', 身).strip()
    句們 = re.split('(?<=[.!?])\\s+', 身)
    問 = 句們[-1]
    九名 = []
    if 開('價格組成'):
        if (mi := re.match('(?i)^if (?P<c>[^?]+?), (?:then )?how much\\b', 問)):
            句們 = 句們[:-1] + [mi.group('c')[0].upper() + mi.group('c')[1:] + '.', 問]
        身2, 九名 = _總額正規(' '.join(句們[:-1]))
        if 九名:
            句們 = [s for s in re.split('(?<=[.!?])\\s+(?=[A-Z])', 身2) if re.search('\\d', s)] + [問]
    名 = re.findall('\\b(?!For\\b|If\\b|The\\b|This\\b|Each\\b|How\\b)([A-Z][a-z]+) (?:is|was|buys|bought)\\b', 身)
    總問 = f'How much did {名[0]} spend in total?' if m供 and 名 else 'How much did they pay in total?'
    總 = ' '.join(句們[:-1] + [總問])
    九 = f"（價格組成：{'／'.join(九名)}）" if 九名 else ''
    return (總, n, f'【讀法：每人分攤＝總額÷{n} 人（{(m供 or 條).group(0).strip()}）；總額題{九}：{總}】')

def _無主合計(q):
    m = re.search('(?:(?<=^)|(?<=[.!] ))How many (?P<x>[a-z]+) (?:are|were) left\\?\\s*$', q)
    if not m:
        return q
    x = m.group('x')
    身 = q[:m.start()]
    人 = set(re.findall('\\b([A-Z][a-z]+) (?:also )?(?:baked|made|bought|picked|collected|caught|cooked|got|has|had) \\d+ (?:[a-z]+ )?' + re.escape(x) + '\\b', 身))
    if len(人) < 2 or re.search('\\b(?:gave|gives|give|lent|lends|shared|traded|sold)\\b|\\b(?:to|from) [A-Z][a-z]+\\b', 身):
        return q
    return 身 + f'How many {x} do they have left altogether?'
_服務RE = re.compile('(?:(?<=^)|(?<=[.!] ))(?:[A-Z][a-z]+|He|She|They) (?:charges|charged|charge) \\$(?P<p>\\d+(?:\\.\\d+)?) to (?P<做>[a-z][a-z ]*?)\\.\\s*')
_需求RE = re.compile('(?:(?<=^)|(?<=[.!] ))(?:The customer|[A-Z][a-z]+|He|She|They) (?:has |have )?(?:also )?(?:wants|wanted|asked for|asks for|requested|requests|needs) (?:the entire |all |the )?(?P<n>\\d+) (?:[a-z]+ ){0,2}?(?P<做>[a-z]+ed\\b[a-z ]*?)\\.\\s*')

def _詞幹(w):
    w = w.lower()
    for 尾 in ('ed', 'es', 'e', 's'):
        if w.endswith(尾) and len(w) - len(尾) >= 3:
            w = w[:-len(尾)]
            break
    return w[:-1] if len(w) > 3 and w[-1] == w[-2] else w

def _需求計價(q):
    原 = q
    q = re.sub('\\s{2,}', ' ', q.strip())
    問 = re.split('(?<=[.!])\\s+', q.strip())[-1]
    if not re.match('(?i)how much (?:will|does|did|would) (?:he|she|they|[a-z]+) charge\\b[^?]*\\?$', 問):
        return 原
    服們 = list(_服務RE.finditer(q))
    需們 = list(_需求RE.finditer(q))
    if len(服們) < 2 or not 需們:
        return 原
    物 = re.search('\\beach ([a-z]+)\\b', 服們[0].group('做'))
    人 = re.search('\\b(?!The\\b|He\\b|She\\b|They\\b|How\\b)([A-Z][a-z]+) (?:charges|charged|charge)\\b', q)
    if not 物 or not 人:
        return 原
    物, 人 = (物.group(1), 人.group(1))
    物們 = _複(物)
    服詞 = [{_詞幹(w) for w in re.findall('[a-z]+', m.group('做')) if w not in _虛 and w not in ('each', 'it', 'them', 'into')} for m in 服們]
    句 = []
    for k in 需們:
        需 = {_詞幹(w) for w in re.findall('[a-z]+', k.group('做')) if w not in _虛 and w not in ('into',)}
        分 = [len(需 & s) for s in 服詞]
        最 = max(分)
        if 最 == 0 or 分.count(最) > 1:
            return 原
        i = 分.index(最)
        分詞 = k.group('做').split()[0]
        原形 = 分詞[:-1] if 分詞[:-1] in 服們[i].group('做').split() else 分詞[:-2]
        原形 = 原形[:-1] if len(原形) > 3 and 原形[-1] == 原形[-2] else 原形
        句.append(_價目句(人, _複(原形), k.group('n'), 物們, 服們[i].group('p')))
    if len({s.split()[1] for s in 句}) != len(句):
        return 原
    頭 = q[:min((m.start() for m in 服們))].strip()
    return (頭 + ' ' if 頭 else '') + ' '.join(句) + ' ' + 問

def _背景句刪(q):
    句們 = re.split('(?<=[.!?])\\s+', q.strip())
    if len(句們) < 3 or not 句們[0].startswith('Being ') or ',' not in 句們[0]:
        return q
    數們 = re.findall('\\b\\d+(?:\\.\\d+)? ([a-z]+)', 句們[0])
    if not 數們:
        return q
    其他 = ' '.join(句們[1:]).lower()
    if any((re.search('\\b' + re.escape(x.rstrip('s')) + '(?:s|es)?\\b', 其他) for x in 數們)):
        return q
    return ' '.join(句們[1:])
_等分有量RE = re.compile('(?P<前>\\b(?:had|has|have|contains|contained) (?P<n>\\d+) (?P<x>[a-z]+)), each with the same number of (?P<y>[a-z]+)\\. (?P<總>(?:It|They|The [a-z]+) (?:has|had|have) a total of \\d+ (?P=y)\\.)')

def _等分有量(q):
    m = _等分有量RE.search(q)
    if not m:
        return q
    x1 = m.group('x')[:-1] if m.group('x').endswith('s') else m.group('x')
    return q[:m.start()] + f"{m.group('前')}. {m.group('總')} Each {x1} has the same number of {m.group('y')}." + q[m.end():]
_八任 = (('背景句刪', _背景句刪), ('等分有量', _等分有量))
標記['等分有量'] = ('單句型', '整體與部分的反向（等分：each with the same number of Y＋a total of T Y → 每份＝T÷N）')
_整體與部分步 = (('total綁定', lambda q: _合計綁定(q, 'total綁定')), ('and雙意', lambda q: _合計綁定(q, 'and雙意')), ('前兩天合計', lambda q: _前兩天(q, '前兩天合計')), ('前兩天倍增', lambda q: _前兩天(q, '前兩天倍增')), ('其餘重述', lambda q: _其餘指涉(q, '其餘重述')), ('其餘前置', lambda q: _其餘指涉(q, '其餘前置')), ('子集分割', _子集分割), ('並列子集', _並列子集), ('子集分數', _子集分數), ('無主合計', _無主合計), ('所有格分數', _所有格分數))
_六任名 = {'歸屬長度', 'also併句', '子集分割', '其餘重述', '比較逆求', '前兩天合計', '分詞賺錢'}
標記['背景句刪'] = ('單句型', '所求相關性過濾（B 組 不進帳的描述句：分詞句首背景句的數跟題目其他句沒連結＝干擾）')
標記['需求計價'] = ('單句型', '價格組成（需求句 wants N X V-ed＝件數；×服務單價；同 C 組 條件附加費）')
_重讀們 = (('需求計價', _需求計價),)

def 重讀(q):
    if not q or not 開():
        return None
    for 名, f in _重讀們:
        if not _步開(名):
            continue
        try:
            q2 = f(q)
        except Exception:
            continue
        if q2 != q:
            類, 上 = 標記[名]
            return (q2, f'【讀法：{名} 改寫後整題重讀：{q2}】（事件句正規 {名}［{類}；候選上位：{上}］）')
    return None
八任名們 = ('子集分數', '無主合計', '背景句刪', '等分有量')
標記['整體與部分'] = ('通用', '整體與部分（上位；total綁定／and雙意／前兩天／其餘指涉／子集分割／並列子集／子集分數／無主合計 的聯集）')
標記['子集分數'] = ('通用', '整體與部分（子集＝整體×分數，掛整體帳；of the remaining／the rest＝上一層剩下）')
標記['所有格分數'] = ('通用', '整體與部分（子集＝整體×分數；F of her N X＝N×F，九任 train-4406）')
標記['無主合計'] = ('單句型', '整體與部分（沒主人的問句＝各人帳的合計；群組名合計，同 each分配）')
標記['均分問句'] = ('通用', '整體與部分的反向（每人一份＝總額÷人數）')
_七任 = (('活動泛化', _活動泛化), ('錯字過去式', _錯字過去式), ('分數詞同義', _分數詞同義), ('近義回指', _近義回指), ('關係修飾', _關係修飾), ('each分配', _each分配), ('報名存在句', _報名存在句), *_整體與部分步, ('條件附加費', _條件附加費), ('等分無量刪', _等分無量刪), ('每件折扣', _每件折扣), ('異類並列刪', _異類並列刪), ('率無時刪', _率無時刪), ('離開問句', _離開問句), ('上限句刪', _上限句刪))
七任名們 = ('活動泛化', '錯字過去式', '分數詞同義', '其餘前置', '近義回指', '關係修飾', 'each分配', 'total綁定', 'and雙意', '前兩天倍增', '報名存在句', '並列子集', '條件附加費', '等分無量刪', '每件折扣', '異類並列刪', '率無時刪', '離開問句', '上限句刪')
_整體名 = {n for n, _ in _整體與部分步}
_全步 = (('歸屬長度', _歸屬長度), ('also併句', _also併句), ('比較逆求', _比較逆求), ('分詞賺錢', _分詞賺錢)) + _七任 + _八任

def _倒裝部分整體(q):
    import 英文讀解_倒裝 as _倒
    return _倒.部分整體(q)

def _比較參照帶量(q):

    def 換(m):
        冠 = m['冠']
        return f"{冠[0].upper() + 冠[1:]} {m['y']} {m['v']} {m['量']}. {m['頭']}{冠} {m['y']}."
    return re.sub('(?P<頭>(?:(?<=^)|(?<=[.!?] ))[^.?!]*?\\b(?:than|as) )(?P<冠>a|an|the|one) (?P<y>[a-z]+(?: of [a-z]+)?), which (?P<v>costs|cost|weighs|weigh|is|was|has|had|holds|held|contains|contained) (?P<量>\\$?\\d+(?:\\.\\d+)?(?: [a-z]+)?)\\.', 換, q.strip())

def _句尾too(q):
    return re.sub('\\b([A-Z][a-z]+) (has|have|had|owns|owned|keeps|kept|holds|held) (some|several|many|a few|\\d+(?:\\.\\d+)?) ([a-z]+(?: [a-z]+)?),? too\\.', '\\1 also \\2 \\3 \\4.', q)
_全步 = _全步 + (('倒裝部分整體', _倒裝部分整體), ('比較參照帶量', _比較參照帶量), ('句尾too', _句尾too))
標記['句尾too'] = ('通用', '並列（持有句句尾 too＝also）')
標記['比較參照帶量'] = ('通用', '比較（參照物的關係子句給量 → 先陳述參照物；than a Y, which costs N）')
標記['倒裝部分整體'] = ('通用', '整體與部分（句首倒裝 Of the N X that S had, M were V-ed → S had N X. S V-ed M X）')
_價格名 = {'每件折扣', '條件附加費', '需求計價'} | {n for n, _ in _總額步}
標記['價格組成'] = ('通用', '價格組成（上位；原價−定額／件數×單價／附加費 → 總額； 利息、打折同一個比例概念）')
for _n in ('週間計價', '計畫花費', '清單計價', '折價券'):
    標記[_n] = ('單句型', '價格組成（均分的總額題：' + _n + '）')

def _步開(名):
    return 開(名) and (名 not in _整體名 or 開('整體與部分')) and (名 not in _價格名 or 開('價格組成'))

def 七任註(q):
    行們 = []
    for 名, f in _全步:
        if 名 in _六任名 or not _步開(名):
            continue
        try:
            q2 = f(q)
        except Exception:
            continue
        if q2 == q:
            continue
        類, 上 = 標記[名]
        if 名 in ('total綁定', 'and雙意'):
            for R in _總們 if 名 == 'total綁定' else (_無總,):
                m = R.search(q)
                if m:
                    r = _合計部分(q, m)
                    if r:
                        行們.append(r[1] + ('【爭議：沒 total＝雙意（），各自讀法＝' + m.group('n') + '；見雙解欄】' if 名 == 'and雙意' else ''))
                    break
        elif 名 == '每件折扣':
            m = _折扣RE.search(q)
            行們.append(f"短句：每 {m.group('y')} 折扣後單價＝{m.group('p')}−{m.group('d')}（{上}）")
        elif 名 == '所有格分數':
            行們.append(f'【讀法：所有格分數 F of her N X＝N×F 件（整體與部分）；改寫 {q2}】')
        elif 名 == '子集分數':
            行們.append(f'【讀法：子集分數 F of the Y are …＝整體 Y×F 的一塊，扣掉後剩下＝the rest；改寫 {q2}】')
        else:
            少 = [x for x in re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?(?![\\w])', q) if x not in re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?(?![\\w])', q2)]
            if 少:
                行們.append(f"【未用：干擾】{'、'.join(少)}（{名}：{上}）")
        行們.append(f'（事件句正規 {名}［{類}；候選上位：{上}］）')
        q = q2
    return 行們

def 正規(q):
    if not q or not 開():
        return (q, [])
    修們 = []
    for 名, f in _全步:
        if not _步開(名):
            continue
        try:
            q2 = f(q)
        except Exception:
            q2 = q
        if q2 != q:
            修們.append(名)
            q = q2
    return (q, 修們)
if __name__ == '__main__':
    for t in ("Robin's hair was 19 inches long. If he grew 18 more inches. How long is his hair now?", 'The music room has 27 violins. There are also 15 flutes. 18 students are in the school band. How many instruments are in the music room?', 'Rachel picked 2 ripe apples from her tree. Now the tree has 7 apples still on it. If 6 of those are ripe and the rest are unripe. How many ripe apples did the tree have to begin with?', 'Rachel picked 7 ripe apples from her tree. Now the tree has 5 apples still on it. If 3 of those are ripe and the rest are unripe. How many unripe apples does the tree have now?', 'Steve is 5\'6".  He grows 6 inches.  How tall is he in inches?'):
        print(正規(t))
