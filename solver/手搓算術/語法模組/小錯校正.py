# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import 共用前處理 as P
import 說法正規化 as SN
import 語法排序
_R = P._還原()
_單 = {w: n for w, n in P.基數.items() if n < 20}
_十 = {w: n for w, n in P.基數.items() if n >= 20}
_數詞re = '(?:(?:' + '|'.join(sorted(_十, key=len, reverse=True)) + ')(?:-(?:' + '|'.join(sorted(_單, key=len, reverse=True)) + '))?|' + '|'.join(sorted(_單, key=len, reverse=True)) + ')'
_分母 = {k: v for k, v in P.分母.items()}
_副詞 = '(?:originally|initially|already|currently|still|exactly|only|now|just|also|then|first|altogether)'
_週期 = {'daily': 'day', 'weekly': 'week', 'hourly': 'hour', 'monthly': 'month', 'yearly': 'year', 'annually': 'year', 'nightly': 'night'}
_時間詞 = '(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|Today|Yesterday|Last week|Last month|This week|This month|Last year|In the morning|In the afternoon|In the evening)'

def _值(tok):
    t = tok.replace(',', '').replace('$', '')
    try:
        if t.endswith('%'):
            return ('%', float(t[:-1]))
        if '/' in t:
            a, b = t.split('/')
            return float(a) / float(b)
        return float(t)
    except ValueError:
        return None

def _數字化(s):
    s = re.sub('\\b(' + _數詞re + ')(?: (hundred|thousand))?\\b', lambda m: str(_數詞值(m.group(1)) * {'hundred': 100, 'thousand': 1000}.get(m.group(2) or '', 1)), s, flags=re.I)
    s = re.sub('\\b(\\d+)[ -](' + '|'.join(_分母) + ')\\b', lambda m: f'{m.group(1)}/{_分母[m.group(2).lower()]}', s, flags=re.I)
    s = re.sub('\\b[Hh]alf\\b', '1/2', s)
    s = re.sub('\\b(\\d+(?:\\.\\d+)?) percent\\b', '\\1%', s)
    return s

def _數詞值(w):
    w = w.lower()
    if '-' in w:
        a, b = w.split('-')
        return P.基數[a] + P.基數[b]
    return P.基數[w]
_虛詞 = {'of', 'more', 'fewer', 'less', 'times', 'to', 'and', 'for', 'each', 'per', 'a', 'an', 'in', 'from', 'on', 'at', 'with', 'by', 'into', 'as', 'than', 'if', 'so', 'the', 'is', 'are', 'was', 'were', 'left', 'every', 'in', 'apiece'}
_時單位 = '(?:day|week|month|year|hour|minute|second|night|person|piece|pound|kilogram|kg|gallon|mile|liter|dozen|lap|game|trip)'
_數tok = re.compile('\\$?\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?%?')

def 數與單位(句):
    s = _數字化(句)
    out = []
    ms = list(_數tok.finditer(s))
    for i, m in enumerate(ms):
        v = _值(m.group(0))
        尾 = s[m.end():ms[i + 1].start() if i + 1 < len(ms) else len(s)]
        w = re.match('\\s*(?:-\\s*)?([A-Za-z]+)(?:\\s+([A-Za-z]+))?', 尾)
        名 = w.group(1).lower() if w else ''
        錢 = m.group(0).startswith('$') or 名 in ('dollar', 'dollars')
        if 名 in ('dollar', 'dollars'):
            名 = (w.group(2) or '').lower()
        if 名 in _虛詞:
            名 = ''
        名 = P.原形(名) if 名 else ''
        r = re.search('\\b(?:for )?(?:per|every|each) ([a-z]+)\\b', 尾) or re.search('\\ban? (' + _時單位 + ')\\b', 尾)
        if r:
            每 = P.原形(r.group(1))
        else:
            r = re.search('\\b(' + '|'.join(_週期) + ')\\b', 尾)
            每 = _週期[r.group(1)] if r else None
        剩 = re.sub('\\b(?:for )?(?:per|every|each) [a-z]+\\b', '', 句, flags=re.I) if r else 句
        各 = bool(re.search('\\b(?:each|apiece)\\b', 剩, flags=re.I))
        子 = '$' + 名 if 錢 else 名
        out.append((v, ((子, 每), 各)))
    return out

def 守門(原, 新):
    a, b = (數與單位(原), 數與單位(新))
    va, vb = (sorted(map(repr, (x[0] for x in a))), sorted(map(repr, (x[0] for x in b))))
    if va != vb:
        return f'數字多重集合不同：{va} → {vb}'
    ua = sorted((repr(x) for x in a))
    ub = sorted((repr(x) for x in b))
    if ua != ub:
        少 = [x for x in ua if x not in ub]
        return '單位種類不同：' + '；'.join(少)[:160]
    return None

def _記(改, 原, 後, 規則, **kw):
    if 原 != 後:
        改.append(dict(原字=原, 改後=後, 規則=規則, **kw))

def _sub(改, 規則, pat, rep, s, flags=0, **kw):

    def f(m):
        r = rep(m) if callable(rep) else m.expand(rep)
        _記(改, m.group(0), r, 規則, **kw)
        return r
    return re.sub(pat, f, s, flags=flags)

def _主詞複數(主):
    w = 主.split()
    if not w:
        return False
    if 主.lower() in ('they', 'we', 'you', 'i') or ' and ' in 主:
        return True
    if len(w) == 1 and w[0][:1].isupper():
        return False
    r = _R.還原(w[-1])
    return bool(r) and r[0].get('數') == '複'

def _三單(base, 複):
    if base == 'be':
        return 'are' if 複 else 'is'
    if 複:
        return base
    return {'have': 'has', 'do': 'does', 'go': 'goes'}.get(base) or SN._三單(base)

def _時態(s, 改):
    m = re.match('(?:(?:How (?:many|much)(?: [a-z]+)*?) )?(did|was|were)\\b', s)
    q = re.match('(How (?:many|much)\\b.*?\\b)(did) ((?:[A-Z][\\w.]*(?: [A-Z][\\w.]*)*|the [a-z]+(?: [a-z]+)?|he|she|they|it|each [a-z]+|one [a-z]+))\\b', s)
    if q:
        複 = _主詞複數(q.group(3))
        新 = 'do' if 複 else 'does'
        _記(改, 'did', 新, '問句時態', 原時態='過去')
        return s[:q.start(2)] + 新 + s[q.end(2):]
    主 = re.match("((?:(?:The|A|An|Each|Every) )?(?:[A-Z][\\w.']*|[a-z][\\w-]*)(?: (?:[A-Z][\\w.']*|[a-z][\\w-]*)){0,3}?) ([a-z]+)\\b", s)
    if not 主 or s.startswith(('How ', 'What ', 'There ')):
        m2 = re.match('(There) (was|were)\\b', s)
        if m2:
            新 = 'is' if m2.group(2) == 'was' else 'are'
            _記(改, m2.group(2), 新, '過去式', 原時態='過去')
            return s[:m2.start(2)] + 新 + s[m2.end(2):]
        return s
    w = 主.group(2)
    rec = _R.還原(w)
    if not rec:
        return s
    r = rec[0]
    if w in ('was', 'were'):
        base = 'be'
    elif w == 'had':
        base = 'have'
    elif r['詞性'] == 'v' and r.get('形') in ('過去', '過去或過去分詞'):
        base = r['原形']
    else:
        return s
    後 = s[主.end(2):]
    if re.match(' (?:been|[a-z]+ed)\\b', 後) and base in ('have', 'be'):
        return s
    新 = _三單(base, _主詞複數(主.group(1)))
    _記(改, w, 新, '過去式', 原時態='過去')
    return s[:主.start(2)] + 新 + 後

def 規則後端(句):
    改 = []
    s = 句.strip()
    尾號 = s[-1] if s and s[-1] in '.?!' else ''
    s = s.rstrip('.?!').strip()
    範圍 = []
    log = []
    s = _sub(改, '分數詞', '\\b(' + _數詞re + ')[ -](' + '|'.join(_分母) + ')\\b', lambda m: f'{_數詞值(m.group(1))}/{_分母[m.group(2).lower()]}', s, flags=re.I)
    s2 = SN._數字(s, log)
    if s2 != s:
        _記(改, s, s2, '數字詞')
        s = s2
    if not re.match('One [a-z]', s):
        s = _sub(改, '數字詞', '\\b(' + _數詞re + ')\\b(?=\\s*$|\\s+(?:more|fewer|times|of the|percent)\\b)', lambda m: str(_數詞值(m.group(1))), s, flags=re.I)
    s = _sub(改, '百分比', '\\b(\\d+(?:\\.\\d+)?) percent\\b', '\\1%', s)
    s = _sub(改, '量詞', '\\b(\\d+(?:\\.\\d+)?) dozens(?: of)?\\b', '\\1 dozen', s)
    s = _sub(改, '分數詞', '\\b([Hh]alf) (?:of )?(?:these|those|the) ([a-z]+)', lambda m: f'1/2 of the {m.group(2)}', s)
    s = _sub(改, '分數詞', '(?<![\\w$])(\\d+/\\d+) as (many|much)\\b', '\\1 times as \\2', s)
    s = _sub(改, '每單位', '(\\d[\\w.,/%]*(?: [a-z]+){0,3}?) (?:a|an|every) (day|week|month|year|hour|minute|night|person)\\b', '\\1 per \\2', s)
    s = _sub(改, '每單位', '(\\d[\\w.,/%]*(?: [a-z]+){0,3}?) (' + '|'.join(_週期) + ')\\b', lambda m: f'{m.group(1)} per {_週期[m.group(2)]}', s)

    def 低(名, f):
        nonlocal s
        前 = len(改)
        新 = f(s)
        因 = 語法排序.守鎖(s, 新) if 新 != s else None
        if 因:
            del 改[前:]
            改.append({'原字': s, '改後': 新, '規則': '鎖定退回', '原因': f'{名}：{因}'})
            新 = s
        s = 新
    低('價錢說法', lambda t: _sub(改, '價錢說法', '\\b(?:is|are) priced at\\b', 'costs', _sub(改, '價錢說法', '\\b(?:has|have) (?:a|an) (?:[a-z]+ )?price of\\b', 'costs', t)))

    def 降(t):
        n = SN._詞彙(t, [])
        _記(改, t, n, '口語降級')
        return n
    低('口語降級', 降)

    def 副(t):

        def g(m):
            範圍.append(m.group(1).strip())
            _記(改, m.group(0), ' ', '副詞', 範圍=m.group(1).strip())
            return ' '
        t = re.sub('\\s+', ' ', re.sub('(?i)(?:^|\\s)(' + _副詞 + ')(?=\\s)', g, t)).strip()
        return t[0].upper() + t[1:] if t else t
    低('副詞', 副)

    def 時(t):
        m = re.match('(?:On |In )?(' + _時間詞 + '),? ', t)
        if not m:
            return t
        範圍.append(m.group(0).strip().rstrip(','))
        _記(改, m.group(0), '', '範圍', 範圍=m.group(0).strip().rstrip(','))
        t = t[m.end():]
        return t[0].upper() + t[1:]
    低('句首時間', 時)
    低('時態', lambda t: _時態(t, 改))
    低('轉手', lambda t: _sub(改, '轉手', '^([A-Z][\\w.]*(?: [A-Z][\\w.]*)*) (?:gets|receives) (\\$?\\d[\\d.,]*(?: [a-z]+)?) from ([A-Z][\\w.]*(?: [A-Z][\\w.]*)*)$', '\\3 gives \\2 to \\1', t))

    def 尾(t):
        if t.startswith(('How ', 'What ')):
            return t
        m = re.search("(?<=[a-z]) ((?:in|on) (?:his|her|their|its|the|this|that|[A-Z][\\w']*'s?)(?: [A-Za-z'’-]+){0,3}|of all kinds)$", t)
        if m and re.search('\\d', t[:m.start()]) and (not re.search('\\b(?:per|each|every|times|than|price|cost|rate|discount|sale|total|all|change)\\b', m.group(1))):
            範圍.append(m.group(1))
            _記(改, m.group(1), '', '範圍', 範圍=m.group(1))
            return t[:m.start()]
        return t
    低('範圍', 尾)
    s = re.sub('\\s+', ' ', s).strip()
    return (s + 尾號, 改, 範圍)
標準樣子 = ['A has N X', 'There are N X', 'A has N times as many X as B', 'A has N more X than B', 'A has N fewer X than B', 'A gets N X', 'A loses N X', 'A buys N X', 'A sells N X', 'A earns N X', 'A spends N X', 'A gives N X to B', 'Each C has N X', 'A makes N X per U', 'A earns N X per U', 'One X costs N dollars', 'Each X costs N dollars', 'N of the X are Y', 'The rest are Y', 'A is N years old', 'A is N years older than B', 'How many X does A have', 'How many X are left', 'How many X do A and B have in total', 'How many more X does A have than B', 'How many X does A make in all', 'How many dollars does A spend', 'How old is A']

def _抽象(句):
    toks = re.findall("\\$?\\d[\\d,./%]*|[A-Za-z][\\w.'’-]*", 句)
    out, 槽 = ([], {})
    i = 0
    while i < len(toks):
        t = toks[i]
        prev = out[-1] if out else ''
        if re.match('\\$?\\d', t):
            out.append('N')
            槽.setdefault('N', []).append(t)
            if t.startswith('$') and (i + 1 >= len(toks) or toks[i + 1] not in ('dollars', 'dollar')):
                toks.insert(i + 1, 'dollars')
        elif prev == 'N' and t.islower() and (t not in ('of', 'more', 'fewer', 'times', 'to', 'per', 'each', 'in')):
            out.append('X')
            槽.setdefault('X', []).append(t)
        elif prev in ('Each', 'One') and t.islower():
            out.append('C' if 'N' not in out and prev == 'Each' and any((re.match('\\$?\\d', x) for x in toks[i:])) and (toks[-1] not in ('dollars',)) else 'X')
            槽.setdefault(out[-1], []).append(t)
        elif prev == 'per' and t.islower():
            out.append('U')
            槽.setdefault('U', []).append(t)
        elif t[:1].isupper() and t not in ('How', 'What', 'Each', 'One', 'There', 'The', 'A', 'An'):
            k = 'A' if 'A' not in 槽 else 'B'
            if prev in ('A', 'B'):
                槽[prev][-1] += ' ' + t
                i += 1
                continue
            out.append(k)
            槽.setdefault(k, []).append(t)
        else:
            w = t
            r = _R.還原(t.lower()) if t.islower() else None
            if r and r[0]['詞性'] == 'v' and (r[0].get('形') in ('過去', '過去或過去分詞')) and (t not in ('left',)):
                w = _三單(r[0]['原形'], False)
            out.append(w)
        i += 1
    return (out, 槽)

def _距(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = (d[0], i)
        for j, y in enumerate(b, 1):
            p, d[j] = (d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y)))
    return d[len(b)]

def 距離後端(句, 門檻=2):
    改 = []
    s = 句.strip()
    尾號 = s[-1] if s and s[-1] in '.?!' else ''
    seq, 槽 = _抽象(s.rstrip('.?!'))
    best = None
    for t in 標準樣子:
        ts = t.split()
        d = _距(seq, ts)
        if best is None or d < best[0]:
            best = (d, t)
    if best is None or best[0] == 0 or best[0] > 門檻:
        return (句, 改, [])
    ts = best[1].split()
    need = {k: ts.count(k) for k in 'ANXBCUY' if k in ts}
    if any((len(槽.get(k, [])) != n for k, n in need.items())) or sum((len(v) for k, v in 槽.items() if k not in need)):
        return (句, 改, [])
    實 = [w for w in ts if w not in 'ANXBCUY' and w not in ('of', 'the', 'to', 'as', 'than', 'in', 'all', 'total', 'and', 'per', 'many', 'more', 'fewer', 'How', 'Each', 'One', 'There', 'The', 'rest', 'times', 'years', 'old', 'older', 'dollars', 'left')]
    if any((w not in seq for w in 實)):
        return (句, 改, [])
    用 = {k: list(v) for k, v in 槽.items()}
    新 = ' '.join((用[w].pop(0) if w in 用 and w in need else w for w in ts))
    新 = re.sub('(\\$\\d[\\d.,]*) dollars\\b', '\\1', 新) + 尾號
    _記(改, 句, 新, '距離', 樣子=best[1], 距離=best[0])
    return (新, 改, [])
後端們 = {'規則': 規則後端, '距離': 距離後端}

def 註冊後端(名, 函式):
    後端們[名] = 函式

def 校正(句, 後端='規則'):
    if 句 is None or not str(句).strip():
        return (句, [])
    新, 改, 範圍 = 後端們[後端](句)
    if 新 == 句:
        return (句, 改)
    因 = 守門(句, 新)
    if 因:
        return (句, [{'原字': 句, '改後': 新, '規則': '守門退回', '原因': 因, '後端': 後端}])
    for x in 改:
        x.setdefault('後端', 後端)
    return (新, 改)

def 校正全部(句們, 後端='規則'):
    新們, 改們 = ([], [])
    for s in 句們:
        n, c = 校正(s, 後端)
        新們.append(n)
        改們.append(c)
    return (新們, 改們)
if __name__ == '__main__':
    例 = [('Evan originally had $1.', 'Evan has $1.'), ('Carrie works thirty-five hours a week.', 'Carrie works 35 hours per week.'), ('Each batch has eighty engines.', 'Each batch has 80 engines.'), ('There are 25 students in his class.', 'There are 25 students.'), ('Tom buys three apples.', 'Tom buys 3 apples.'), ('David gave 12 dollars to Evan.', 'David gives $12 to Evan.'), ('The craft price is 12 dollars per craft.', 'The craft price is $12 per craft.'), ('One fourth of the engines are defective.', '1/4 of the engines are defective.'), ('How much did each barbell cost?', 'How much does each barbell cost?'), ('Evan received $12 from David.', 'David gives $12 to Evan.'), ('One balloon has a price of $0.5.', 'One balloon costs $0.5.'), ('The save count is three months.', 'The save count is 3 months.')]
    錯 = 0
    for a, b in 例:
        n, c = 校正(a)
        ok = n == b
        錯 += not ok
        print('✓' if ok else '✗', a, '→', n, [x['規則'] for x in c])
    因 = 守門('The craft price is 12 dollars per craft.', 'The craft price is 12 dollars.')
    print('守門 per craft：', 因)
    錯 += 因 is None
    因 = 守門('Lee earns 33 dollars per lawn.', 'Lee earns 33 dollars.')
    print('守門 per lawn：', 因)
    錯 += 因 is None
    因 = 守門('The craft price is 12 dollars per craft.', 'The craft price is 12 crafts per dollar.')
    print('守門 速率方向對調：', 因)
    錯 += 因 is None
    for a, b in [('The cost is 12 dollars for each craft.', 'The cost is 12 dollars per craft.'), ('Apples cost $3 a pound.', 'Apples cost $3 per pound.'), ('Each craft costs 12 dollars.', 'Each craft costs $12.'), ('Doughnuts are $2 each.', 'Doughnuts are $2 apiece.')]:
        因 = 守門(a, b)
        print('守門 每 同一種：', a, '→', b, '｜', 因 or '通過')
        錯 += 因 is not None
    因 = 守門('The cost is 12 dollars for each craft.', 'The cost is 12 crafts per dollar.')
    print('守門 for each 方向對調：', 因)
    錯 += 因 is None
    因 = 守門('Each pack costs $5.', 'Each pack costs 5 packs.')
    print('守門 $→名詞：', 因)
    錯 += 因 is None
    print('錯', 錯)
    sys.exit(1 if 錯 else 0)
