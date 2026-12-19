# -*- coding: utf-8 -*-
import json, re, sys, glob
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parents[2]
sys.path.insert(0, str(MOD))
PH = '⟨⟩'
PHD = '⟨向⟩'

def 清行(l):
    l = re.sub('"[^"]*"', ' ', str(l))
    l = re.sub('#\\s*\\S*\\s*$', '', l.strip())
    l = re.sub('\\s*常識\\s*$', '', l)
    return l.strip().rstrip('.').strip()

def parse(s):
    s = s.strip()
    i = [0]

    def item():
        start = i[0]
        depth = 0
        while i[0] < len(s):
            c = s[i[0]]
            if c in '([':
                if depth == 0 and c == '(':
                    name = s[start:i[0]].strip()
                    i[0] += 1
                    args = lst(')')
                    return (name, args)
                if depth == 0 and c == '[':
                    i[0] += 1
                    args = lst(']')
                    return ('[]', args)
                depth += 1
            elif c in ')]':
                if depth == 0:
                    break
                depth -= 1
            elif c == ',' and depth == 0:
                break
            i[0] += 1
        return s[start:i[0]].strip()

    def lst(close):
        out = []
        while i[0] < len(s):
            while i[0] < len(s) and s[i[0]] == ' ':
                i[0] += 1
            if i[0] < len(s) and s[i[0]] == close:
                i[0] += 1
                return out
            out.append(item())
            while i[0] < len(s) and s[i[0]] not in ',)]':
                i[0] += 1
            if i[0] < len(s) and s[i[0]] == ',':
                i[0] += 1
        return out
    return item()

def show(n):
    if isinstance(n, tuple):
        f, a = n
        if f == '[]':
            return '[' + ', '.join((show(x) for x in a)) + ']'
        return f + '(' + ', '.join((show(x) for x in a)) + ')'
    return str(n)

def norm(x):
    return re.sub('\\s+', ' ', str(x).strip().lower())
WORDNUM = {'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100, 'dozen': 12}

def num(a):
    if not isinstance(a, str):
        return None
    t = a.strip().lower().replace('$', '').replace(',', '')
    if t.startswith('+'):
        t = t[1:]
    if t in WORDNUM:
        return F(WORDNUM[t])
    try:
        return F(t)
    except Exception:
        return None
OPS = {'add', 'sub', 'mul', 'div', 'count', 'percent', 'ceil', 'floor', 'mod', 'min', 'max', 'less', 'more_than'}

def has_q(n):
    if isinstance(n, tuple):
        return any((has_q(x) for x in n[1]))
    return str(n).strip() in ('?', 'x')

def has_ph(n):
    if isinstance(n, tuple):
        return n[0] == PHD or any((has_ph(x) for x in n[1]))
    return PH in str(n)

def 值位(fact, ph值=True):
    f, a = fact
    for i, x in enumerate(a):
        if i == 0 and len(a) > 1:
            continue
        if isinstance(x, tuple) and (x[0] in OPS or x[0] == PHD or has_q(x)):
            return i
        if isinstance(x, str) and (num(x) is not None or x.strip() in ('?', 'x') or (ph值 and PH in x)):
            return i
    return None

class 卡:

    def __init__(self, lines):
        self.facts, self.ask = ([], None)
        ref = None
        for l in lines:
            t = 清行(l)
            if not t:
                continue
            if t.startswith('參考算法'):
                m = re.match('參考算法\\((.*)\\)\\s*$', t)
                if m:
                    ref = parse(m.group(1))
                continue
            n = parse(t)
            if not isinstance(n, tuple):
                continue
            if n[0] == 'ask':
                self.ask = n[1][0] if n[1] else None
                continue
            self.facts.append(n)
        if ref is not None:
            self.ask = ref

    def 找(self, r):
        f, a = r
        qs = [i for i, x in enumerate(a) if str(x).strip() == '?']
        if not qs:
            return None
        p = qs[0]
        for relax in (False, True):
            for fact in self.facts:
                if fact[0] != f or len(fact[1]) != len(a) or 值位(fact) != p:
                    continue
                ok = True
                for i, (x, y) in enumerate(zip(a, fact[1])):
                    if i == p or (relax and i == len(a) - 1):
                        continue
                    if norm(show(x)) != norm(show(y)):
                        ok = False
                        break
                if ok:
                    return fact[1][p]
        return None

    def 算(self, n, stack=()):
        if isinstance(n, str):
            v = num(n)
            if v is None:
                raise ValueError('不是數：' + n)
            return v
        f, a = n
        if f == 'count':
            return F(len(a))
        if f in OPS:
            vs = [self.算(x, stack) for x in a]
            if f == 'add':
                return sum(vs, F(0))
            if f == 'sub':
                r = vs[0]
                for v in vs[1:]:
                    r -= v
                if r < 0:
                    raise ValueError('負數')
                return r
            if f == 'mul':
                r = F(1)
                for v in vs:
                    r *= v
                return r
            if f == 'div':
                r = vs[0]
                for v in vs[1:]:
                    r /= v
                return r
            if f == 'percent':
                return vs[0] / 100 * vs[1]
            if f == 'ceil':
                return F(-(-vs[0].numerator // vs[0].denominator))
            if f == 'floor':
                return F(vs[0].numerator // vs[0].denominator)
            if f == 'mod':
                return vs[0] % vs[1]
            if f == 'min':
                return min(vs)
            if f == 'max':
                return max(vs)
            raise ValueError('不支援 ' + f)
        if has_q(n):
            key = norm(show(n))
            if key in stack:
                raise ValueError('循環')
            v = self.找(n)
            if v is None:
                raise ValueError('找不到 ' + show(n))
            return self.算(v, stack + (key,))
        p = 值位(n)
        if p is not None:
            return self.算(a[p], stack)
        raise ValueError('算不了 ' + show(n))

    def 答(self):
        if self.ask is None:
            raise ValueError('沒有 ask')
        return self.算(self.ask)

    def 線性答(self):
        if self.ask is None:
            raise ValueError('沒有 ask')

        def K(n, 去尾=False):
            f, a = n
            qs = [i for i, x in enumerate(a) if str(x).strip() == '?']
            p = qs[0] if qs else 值位(n)
            if p is None:
                return None
            b = list(a)
            b[p] = '?'
            if 去尾:
                b = b[:-1]
            return norm(show((f, b)))
        fk = {}
        for fct in self.facts:
            if fct[0] == 'equation':
                continue
            k = K(fct)
            if k:
                fk.setdefault(k, []).append(fct)
        尾 = {}
        for k, fs in fk.items():
            尾.setdefault(K(fs[0], True), set()).add(k)

        def sym(n):
            k = K(n)
            if k is None:
                raise ValueError('算不了 ' + show(n))
            if k not in fk:
                s = 尾.get(K(n, True), set())
                if len(s) == 1:
                    k = next(iter(s))
            return ('q', k)

        def add(x, y, c=F(1)):
            r = dict(x)
            for kk, v in y.items():
                r[kk] = r.get(kk, F(0)) + c * v
            return r

        def const(d):
            return all((kk is None or v == 0 for kk, v in d.items()))

        def lin(n):
            if isinstance(n, str):
                s = n.strip()
                v = num(s)
                if v is not None:
                    return {None: v}
                if re.match('^[a-z]$', s):
                    return {('var', s): F(1)}
                raise ValueError('不是數：' + s)
            f, a = n
            if f in OPS:
                ls = [lin(x) for x in a]
                if f == 'add':
                    r = {}
                    for x in ls:
                        r = add(r, x)
                    return r
                if f == 'sub':
                    r = ls[0]
                    for x in ls[1:]:
                        r = add(r, x, F(-1))
                    return r
                if f == 'mul':
                    r = {None: F(1)}
                    for x in ls:
                        if const(r):
                            r = {kk: v * r.get(None, F(0)) for kk, v in x.items()}
                        elif const(x):
                            r = {kk: v * x.get(None, F(0)) for kk, v in r.items()}
                        else:
                            raise ValueError('非線性')
                    return r
                if f == 'div':
                    r = ls[0]
                    for x in ls[1:]:
                        if not const(x) or x.get(None, F(0)) == 0:
                            raise ValueError('非線性')
                        r = {kk: v / x[None] for kk, v in r.items()}
                    return r
                if f == 'percent' and const(ls[0]):
                    return {kk: v * ls[0].get(None, F(0)) / 100 for kk, v in ls[1].items()}
                if all((const(x) for x in ls)):
                    return {None: self.算((f, [str(x.get(None, F(0))) for x in ls]))}
                raise ValueError('非線性')
            if has_q(n):
                return {sym(n): F(1)}
            p = 值位(n)
            if p is not None:
                return lin(a[p])
            raise ValueError('算不了 ' + show(n))
        rows = []
        for fct in self.facts:
            f, a = fct
            if f == 'equation' and len(a) == 2:
                try:
                    rows.append(add(lin(a[0]), lin(a[1]), F(-1)))
                except ValueError:
                    pass
                continue
            k = K(fct)
            p = 值位(fct)
            if k is None or p is None:
                continue
            try:
                rows.append(add({sym(fct): F(1)}, lin(a[p]), F(-1)))
            except ValueError:
                pass
        target = lin(self.ask)
        vs = sorted({kk for r in rows for kk in r if kk is not None} | {kk for kk in target if kk is not None}, key=str)
        rows = [dict(r) for r in rows]
        piv = {}
        for v in vs:
            pr = next((r for r in rows if r.get(v, 0) != 0 and all((r is not q for q in piv.values()))), None)
            if pr is None:
                continue
            c = pr[v]
            for kk in list(pr):
                pr[kk] = pr[kk] / c
            for r in rows:
                if r is not pr and r.get(v, 0) != 0:
                    d = r[v]
                    for kk, x in pr.items():
                        r[kk] = r.get(kk, F(0)) - d * x
            piv[v] = pr
        for r in rows:
            if all((v == 0 for kk, v in r.items() if kk is not None)) and r.get(None, 0) != 0:
                raise ValueError('矛盾')
        val = {}
        for v, pr in piv.items():
            if all((x == 0 for kk, x in pr.items() if kk not in (None, v))):
                val[v] = -pr.get(None, F(0))
        tot = target.get(None, F(0))
        for kk, c in target.items():
            if kk is None or c == 0:
                continue
            if kk not in val:
                raise ValueError('未定')
            tot += c * val[kk]
        for kk, x in val.items():
            if x < 0 and (not (kk[0] == 'q' and kk[1].startswith('change('))):
                raise ValueError('負數')
        return tot
_卡快 = {}

def 正版卡(k):
    if not _卡快:
        for f in [MOD / '正版卡' / '正版卡_共用.jsonl'] + sorted(map(Path, glob.glob(str(MOD / '正版卡' / '批次*_寫手A.jsonl')))):
            for l in f.read_text(encoding='utf-8').splitlines():
                if l.strip():
                    x = json.loads(l)
                    _卡快.setdefault(x['題號'], x['卡'])
    return _卡快.get(k)

def 句們(k):
    from 取題 import 取
    import 共用前處理 as P
    import 題文正規
    return 題文正規.切句(取(k)['題目'], '縮寫合併')

def 句號(l):
    m = re.search('#\\s*(\\d+)\\s*$', str(l).strip())
    return int(m.group(1)) if m else None

def 格行模(行):
    t = norm(行)
    parts = re.split('⟨向⟩|⟨⟩', t)
    return re.compile('^' + '(.+?)'.join((re.escape(p) for p in parts)) + '$')

def 卡行號(card, 行):
    m = 格行模(行)
    for i, l in enumerate(card):
        if m.match(norm(清行(l))):
            return i
    return None
不變 = {'sheep', 'fish', 'deer', 'm', 'km', 'oz', 'kg', 'mph', 'mb', 'cm', 'ml', 'lb', 'lbs', 'ft', 'usd', 'silverware', 'money', 'furniture', 'water', 'data', 'people', 'children', 'men', 'women', 'feet', 'mice', 'teeth'}
特複 = {'foot': 'feet', 'person': 'people', 'mouse': 'mice', 'child': 'children', 'man': 'men', 'woman': 'women', 'tooth': 'teeth', 'goose': 'geese', 'leaf': 'leaves', 'knife': 'knives', 'loaf': 'loaves'}

def 複(x):
    x = str(x).strip()
    if ' of ' in x:
        h, t = x.split(' of ', 1)
        return 複(h) + ' of ' + t
    ws = x.split(' ')
    w = ws[-1]
    lw = w.lower()
    if lw in 不變 or (lw.endswith('s') and (not lw.endswith('ss'))):
        p = w
    elif lw in 特複:
        p = 特複[lw]
    elif re.search('(s|sh|ch|x|z)$', lw):
        p = w + 'es'
    elif re.search('[^aeiou]y$', lw):
        p = w[:-1] + 'ies'
    else:
        p = w + 's'
    return ' '.join(ws[:-1] + [p])

def 單(w):
    w = w.lower()
    for k, v in 特複.items():
        if w == v:
            return k
    if w.endswith('ies'):
        return w[:-3] + 'y'
    if re.search('(ches|shes|xes|sses)$', w):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w

def fmt(v):
    v = F(v)
    if v.denominator == 1:
        return str(v.numerator)
    if v.denominator in (2, 4, 5, 8, 10, 20, 25, 100) and abs(v) >= 1:
        s = f'{float(v):.4f}'.rstrip('0').rstrip('.')
        return s
    return f'{v.numerator}/{v.denominator}'

def 分(v):
    v = F(v)
    return f'{v.numerator}/{v.denominator}' if v.denominator != 1 else str(v.numerator)
代名 = {'he', 'she', 'they', 'him', 'her', 'his', 'them', 'it', 'its', 'their', 'i', 'we', 'you'}
非名 = {'the', 'a', 'an', 'in', 'on', 'at', 'if', 'after', 'before', 'each', 'every', 'one', 'two', 'three', 'he', 'she', 'they', 'his', 'her', 'it', 'there', 'this', 'that', 'then', 'however', 'during', 'over', 'what', 'how', 'when', 'while', 'for', 'with', 'of', 'and', 'but', 'so', 'as', 'by', 'to', 'from', "she's", "he's", 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'today', 'yesterday', 'last', 'next', 'later', 'also', 'since', 'some', 'all', 'both', 'most', 'half', 'twenty', 'ten', 'five', 'four', 'six', 'seven', 'eight', 'nine', 'once', 'twice', 'january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december', 'planet', 'us'}

class 文:

    def __init__(self, ss):
        self.ss = ss
        self.text = ' '.join(ss)

    def 主角(self):
        for s in self.ss:
            for m in re.finditer('\\b([A-Z][a-z]+)\\b', s):
                w = m.group(1)
                if w.lower() not in 非名:
                    return w
        return None

    def 原樣(self, x):
        m = re.search('(?<![A-Za-z])' + re.escape(x) + '(?![A-Za-z])', self.text, re.I)
        return m.group(0) if m else None

    def _大寫名(self, w):
        seen = False
        for m in re.finditer('(?<![A-Za-z])' + re.escape(w) + '(?![A-Za-z])', self.text, re.I):
            g = m.group(0)
            if not g[0].isupper():
                return False
            seen = True
            before = self.text[:m.start()].rstrip()
            if before and before[-1] not in '.!?':
                return True
        return None if seen else False

    def 是人(self, x):
        x = str(x).strip()
        if x.lower() in 代名:
            return True
        ws = x.split(' ')
        w = ws[0]
        if w.lower() in 非名:
            return False
        r = self._大寫名(w)
        if r is None:
            return len(ws) == 1 or (len(ws) == 2 and ws[1] in ('sprained',))
        return bool(r)

    def 名(self, x, the=True):
        x = str(x).strip()
        if x in ('-', ''):
            return ''
        if x.lower() in 代名:
            return self.主角() or 'the person'
        ws = x.split(' ')
        o = self.原樣(x)
        if re.match("^[a-z]+'s? ", x) and o:
            return o
        if self.是人(x):
            o1 = self.原樣(ws[0])
            if o and len(ws) > 1 and all((self._大寫名(w) or w.lower() in ('and',) for w in ws)):
                return o
            rest = ' '.join(ws[1:])
            return o1 + (f' ({rest})' if rest else '')
        if o and any((c.isupper() for c in o[1:])) or (o and o[0].isupper() and (len(ws) > 1) and all((w[:1].isupper() for w in o.split(' ') if w not in ('of', 'the')))):
            return ('the ' if the else '') + o
        return ('the ' if the else '') + (o or x)

    def 所有(self, x):
        n = self.名(x)
        if not n:
            return ''
        return n + ("'" if n.endswith('s') else "'s")

    def 動詞(self, 句, 預設='gets'):
        return 動詞(句, 預設)
IRR = {'spent': 'spend', 'drove': 'drive', 'ate': 'eat', 'drank': 'drink', 'wrote': 'write', 'made': 'make', 'paid': 'pay', 'sold': 'sell', 'bought': 'buy', 'took': 'take', 'gave': 'give', 'went': 'go', 'kept': 'keep', 'got': 'get', 'ran': 'run', 'rode': 'ride', 'read': 'read', 'found': 'find', 'had': 'have', 'won': 'win', 'lost': 'lose', 'spends': 'spend', 'uses': 'use', 'needs': 'need'}
VERBS = ['spend', 'drive', 'eat', 'drink', 'write', 'make', 'pay', 'sell', 'buy', 'take', 'give', 'go', 'keep', 'get', 'earn', 'need', 'use', 'hunt', 'type', 'cost', 'charge', 'read', 'work', 'train', 'add', 'increase', 'weigh', 'wash', 'mow', 'plant', 'listen', 'travel', 'score', 'receive', 'share', 'fill', 'bake', 'frost', 'save', 'collect', 'pick', 'run', 'ride', 'walk', 'swim', 'sleep', 'play', 'watch', 'jog', 'practice', 'study', 'sew', 'knit', 'paint', 'build', 'grow', 'feed', 'serve', 'deliver', 'ship', 'download', 'print', 'lose', 'win', 'find']

def 三單(v):
    if v == 'have':
        return 'has'
    if v in ('go', 'do'):
        return v + 'es'
    if re.search('(s|sh|ch|x|z)$', v):
        return v + 'es'
    if re.search('[^aeiou]y$', v):
        return v[:-1] + 'ies'
    return v + 's'

def 動詞(句, 預設='gets'):
    for w in re.findall('[A-Za-z]+', 句):
        lw = w.lower()
        if lw in IRR:
            return 三單(IRR[lw])
        for v in VERBS:
            if lw in (v, v + 's', v + 'es', v + 'ed', v + 'd', v[:-1] + 'ied' if v.endswith('y') else '#', v + v[-1] + 'ed', v + 'ing'):
                return 三單(v)
    return 預設
時間單位 = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year', 'morning', 'night', 'evening', 'afternoon'}
錢 = {'dollar', 'cent', 'usd', 'dime', 'quarter', 'nickel', 'penny'}
重 = {'pound', 'kilogram', 'ton', 'ounce', 'gram', 'kg', 'lb'}

def 每(per):
    p = str(per).strip()
    if PH in p:
        return 'every ___'
    return f'each {p}' if 單(p.split(' ')[-1]) in 時間單位 else f'for each {p}'
NUMW = '(\\d+(?:\\.\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty)'
倍字 = {'twice': 2, 'double': 2, 'doubled': 2, 'thrice': 3, 'triple': 3, 'tripled': 3, 'half': F(1, 2), 'quadruple': 4}
分字 = {'half': F(1, 2), 'third': F(1, 3), 'quarter': F(1, 4), 'fourth': F(1, 4), 'fifth': F(1, 5), 'sixth': F(1, 6), 'tenth': F(1, 10)}

def 抽數(句):
    out = []
    for m in re.finditer('\\$?\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?%?|\\b(?:' + '|'.join(WORDNUM) + ')\\b(?:-(?:' + '|'.join(分字) + ')s?)?', 句, re.I):
        t = m.group(0).lower()
        if t == 'dozen' and 句[max(0, m.start() - 2):m.start()].lower() != 'a ':
            pass
        v = None
        mm = re.match('(\\w+)-(\\w+?)s?$', t)
        if mm and mm.group(1) in WORDNUM and (mm.group(2) in 分字):
            v = WORDNUM[mm.group(1)] * 分字[mm.group(2)]
        else:
            pc = t.endswith('%')
            v = num(t.rstrip('%'))
            if v is None:
                continue
            if pc:
                v = v / 100
        後 = 句[m.end():m.end() + 40]
        if re.match('-\\w', 後) and (not mm):
            後 = 後[1:]
        out.append((F(v), m.start(), m.end(), 後.strip()))
    for m in re.finditer('\\b(half|a third|a quarter|a fifth)\\b(?! of an hour)', 句, re.I):
        w = m.group(1).lower().split(' ')[-1]
        out.append((分字[w], m.start(), m.end(), 句[m.end():m.end() + 40].strip()))
    out.sort(key=lambda x: x[1])
    return out

def 數後名(後):
    t = re.sub('^[-\\s]*(percent|%)?\\s*', '', 後)
    停 = {'of', 'in', 'on', 'at', 'for', 'per', 'to', 'and', 'that', 'each', 'a', 'an', 'which', 'from', 'with', 'is', 'are', 'was', 'were', 'had', 'has', 'have', 'will', 'would', 'can', 'could', 'did', 'do', 'does', 'took', 'take', 'takes', 'were', 'be', 'been', 'than', 'but', 'so', 'or', 'she', 'he', 'they', 'it'}
    out = []
    for w in re.findall("[A-Za-z'-]+|[,.;]", t):
        if w in ',.;' or w.lower() in 停 or len(out) >= 3:
            break
        out.append(w)
    return ' '.join(out)

def 對單位(後, x):
    if not x:
        return False
    xs = {單(w) for w in re.findall('[a-z]+', str(x).lower())} - {'of', 'the', 'a'}
    ws = [單(w) for w in re.findall('[a-z]+', 後.lower())[:4]]
    if not ws:
        return False
    head = re.findall('[a-z]+', str(x).lower())
    h = 單(head[0]) if head else ''
    if h in ws[:3]:
        return True
    if xs & set(ws[:2]):
        return True
    同義 = {'usd': 'dollar', 'dollar': 'usd', 'oz': 'ounce', 'ounce': 'oz', 'm': 'meter', 'kg': 'kilogram'}
    return 同義.get(h) in ws[:3]

class 候:

    def __init__(self, 文字, 代, 值=None, 分數=0.0, 來由='', 可代=True):
        self.文, self.代, self.值, self.分, self.由 = (文字, 代, F(值) if 值 is not None else None, 分數, 來由)
        self.可代 = 可代 and '@' not in str(代)
        self.試 = None

    def __repr__(self):
        return f'<{self.文}｜{self.代}｜{self.值}｜{self.分}>'

def _去重(cs):
    out, seen = ([], set())
    for c in sorted(cs, key=lambda c: -c.分):
        k = ('v', c.值) if c.值 is not None and (not re.match('^[a-z].*@', str(c.代))) else ('d', norm(c.代))
        if k in seen or norm(c.文) in {norm(o.文) for o in out}:
            continue
        seen.add(k)
        out.append(c)
    return out

class 出題:

    def __init__(self, 格):
        self.g = 格
        self.k = 格['題']
        self.ss = 句們(self.k)
        self.T = 文(self.ss)
        self.n = 格['句號']
        self.句 = self.ss[self.n - 1]
        self.card = 正版卡(self.k) or []
        self.ln = 卡行號(self.card, 格['行'])
        self.ctx = [l for i, l in enumerate(self.card) if i != self.ln]
        self.C = 卡(self.ctx)
        self.行 = parse(格['行'].replace(PHD + '(', 'PHDIR('))
        self.行 = self._還原(self.行)
        self.facts = [f for f in self.C.facts]
        self.前句facts = [parse(清行(l)) for l in self.ctx if (句號(l) or 0) <= self.n and isinstance(parse(清行(l)), tuple)]

    def _還原(self, n):
        if isinstance(n, tuple):
            return (PHD if n[0] == 'PHDIR' else n[0], [self._還原(x) for x in n[1]])
        return n

    def 位(self, n=None, path=()):
        n = self.行 if n is None else n
        if isinstance(n, tuple):
            if n[0] == PHD:
                return path
            for i, x in enumerate(n[1]):
                r = self.位(x, path + (i,))
                if r is not None:
                    return r
        elif PH in str(n):
            return path
        return None

    def 取(self, path, n=None):
        n = self.行 if n is None else n
        for i in path:
            n = n[1][i]
        return n

    def 換(self, path, new, n=None):
        n = self.行 if n is None else n
        if not path:
            return new
        f, a = n
        a = list(a)
        a[path[0]] = self.換(path[1:], new, a[path[0]])
        return (f, a)

    def 角色(self):
        p = self.位()
        top = self.行
        vp = 值位(top, self.g['槽類'] != '參') if isinstance(top, tuple) else None
        if self.g['槽類'] == '向':
            return ('向', p)
        if len(p) == 1:
            if p[0] == vp or (top[0] == 'equation' and p[0] == 1):
                return ('值', p)
            if p[0] == 0 and top[0] in ('subset', 'discount', 'quit', 'walk out', 'rest', 'split'):
                return ('基名', p)
            if p[0] == len(top[1]) - 1 and top[0] not in ('spend',) and (len(top[1]) >= 3):
                return ('時', p)
            return ('物', p)
        parent = self.取(p[:-1])
        i = p[-1]
        if parent[0] == 'mul' and i == 0:
            return ('倍', p)
        if parent[0] in OPS:
            if parent[0] == 'div' and i == 1:
                return ('除數', p)
            return ('基', p)
        if i == len(parent[1]) - 1 and len(parent[1]) >= 3:
            return ('引時', p)
        return ('引名', p)

    def 題(self):
        role, p = self.角色()
        fn = getattr(self, '候_' + role)
        cs = fn(p)
        if role in ('時', '物'):
            for c in cs:
                c.可代 = False
        if any((c.分 >= 5 and c.由 != '句裡的數' for c in cs)):
            for c in cs:
                if c.由 == '句裡的數':
                    c.分 -= 3
        cs = _去重(cs)
        if len(cs) < 2 and role == '值':
            cs = _去重(cs + self._鄰數())
        if cs:
            top = max((c.分 for c in cs))
            cs = [c for c in cs if c.分 > 0 and c.分 >= top - 4] or cs[:1]
        cs = self.試算(cs, p)
        kept = [c for c in cs if c.試 != '算不通']
        if len(kept) >= 1:
            cs_show = kept[:3]
        else:
            cs_show = cs[:3]
        空句 = self.空句(role, p, cs_show)
        形 = '選' if len(cs_show) >= 1 else '填'
        return {'id': self.g['id'], '題': self.k, '句號': self.n, '角色': role, '空句': 空句, '形': 形, '選': [{'文': c.文, '代': c.代, '值': None if c.值 is None else str(c.值), '試': c.試} for c in cs_show], '刪': [{'文': c.文, '代': c.代, '試': c.試} for c in cs if c.試 == '算不通'], '卡行號': self.ln}

    def 試算(self, cs, p):
        巢 = None
        if self.ln is None:
            巢 = self._巢()
            if 巢 is None:
                for c in cs:
                    c.試 = '沒卡行'
                return cs
        q = self.T.text.split('?')[0][-200:] + (self.ss[-1] if self.ss else '')
        money = bool(re.search('\\$|dollar|money|cent|cost|spend|earn|pay|price', self.ss[-1], re.I))
        結果 = []
        for c in cs:
            try:
                new = parse(c.代) if re.match('^[\\w ]+\\(', str(c.代)) else str(c.代)
            except Exception:
                new = None
            if not c.可代 or new is None or (isinstance(new, str) and self.g['槽類'] == '值' and (num(new) is None)):
                c.試 = '不能代'
                continue
            if self.g['槽類'] == '向':
                f, a = self.取(p)
                line = self.換(p, (c.代, a))
            else:
                line = self.換(p, new)
            if self._自引(line):
                c.試 = '算不通'
                c.由 += '；引用到自己'
                continue
            lines = list(self.card)
            if 巢 is None:
                lines[self.ln] = show(line) + ' #' + str(self.n)
            else:
                i0, tree0, sub0 = 巢
                lines[i0] = show(self._換子(tree0, sub0, line)) + ' #' + str(句號(self.card[i0]) or self.n)
            try:
                try:
                    v = 卡(lines).答()
                except ValueError as e0:
                    if str(e0) in ('負數', '循環') or not re.match('找不到|不是數|算不了', str(e0)):
                        raise
                    v = 卡(lines).線性答()
                c.試 = '算不通' if v <= 0 else v
                if v <= 0:
                    c.由 += '；答案不是正數'
            except ValueError as e:
                c.試 = '算不通' if str(e) in ('負數', '循環') else '算不了'
                if c.試 == '算不通':
                    c.由 += '；' + str(e)
            except Exception:
                c.試 = '算不了'
            結果.append(c)
        nums = [c for c in cs if isinstance(c.試, F)]
        if not money and any((c.試.denominator == 1 for c in nums)):
            for c in nums:
                if c.試.denominator != 1:
                    c.試 = '算不通'
                    c.由 += '；答案不是整數'
        if cs and all((c.試 == '算不通' for c in cs)):
            for c in cs:
                c.試 = '全不通保留'
        return cs

    def _巢(self):
        m = 格行模(self.g['行'])
        for i, l in enumerate(self.card):
            t = parse(清行(l))
            if not isinstance(t, tuple):
                continue
            found = []

            def walk(n):
                if isinstance(n, tuple):
                    if n is not t and m.match(norm(show(n))):
                        found.append(n)
                    for x in n[1]:
                        walk(x)
            walk(t)
            if found:
                return (i, t, found[0])
        return None

    def _換子(self, t, sub, new):
        if t is sub:
            return new
        if isinstance(t, tuple):
            return (t[0], [self._換子(x, sub, new) for x in t[1]])
        return t

    def _自引(self, line):
        f, a = line
        if not a:
            return False
        own = norm(show(a[0]))
        own_x = norm(show(a[1])) if len(a) > 1 else ''

        def walk(n):
            if isinstance(n, tuple):
                if n[0] == f and has_q(n) and n[1] and (norm(show(n[1][0])) == own) and (len(n[1]) < 2 or norm(show(n[1][1])) == own_x) and (len(n[1]) < 4 or len(a) < 4 or norm(show(n[1][-1])) == norm(show(a[-1]))):
                    return True
                return any((walk(x) for x in n[1]))
            return False
        vp = 值位(line)
        return vp is not None and walk(a[vp])

    def 量們(self, 只前=False):
        out = []
        for l in self.ctx:
            n = 句號(l)
            t = 清行(l)
            if not t or t.startswith('ask') or t.startswith('參考算法'):
                continue
            fact = parse(t)
            if not isinstance(fact, tuple) or fact[0] in ('equation', 'rest', 'same', 'is', 'job', 'offer', 'default'):
                continue
            if 只前 and n is not None and (n > self.n):
                continue
            p = 值位(fact)
            v = None
            if p is not None:
                try:
                    v = self.C.算(fact[1][p])
                except Exception:
                    v = None
            out.append((fact, v, n if n is not None else 0))
        return out

    def 引(self, fact):
        p = 值位(fact)
        if p is None:
            return show(fact)
        a = list(fact[1])
        a[p] = '?'
        return show((fact[0], a))

    def 量名(self, fact, v=None, 帶數=True):
        f, a = fact
        p = 值位(fact)
        T = self.T
        vs = f'{fmt(v)} ' if v is not None and 帶數 else ''
        if f == 'price':
            return f'the {T.原樣(a[0]) or a[0]} ({fmt(v)} dollars)' if v is not None else f'the {a[0]}'
        if len(a) >= 3 and p == 2:
            owner, x = (a[0], a[1])
            xs = 複(x) if v is None or v != 1 else x
            if owner in ('-',):
                return f'the {vs}{xs}'
            if T.是人(owner) or owner.lower() in 代名:
                return f'{T.所有(owner)} {vs}{xs}'
            return f'the {vs}{xs} in the {owner}' if f == 'have' else f'the {vs}{xs} ({owner})'
        if len(a) >= 3 and p in (1, 3):
            x = a[p - 1] if p == 3 else a[0]
            return f'the {vs}{複(x)}'
        return show(fact)

    def 候_值(self, p):
        top = self.行
        f, a = top
        x = a[1] if len(a) > 2 else a[0] if a else ''
        if f == 'price':
            x = 'dollar' if not (len(a) > 2 and a[1] not in (PH,) and (num(a[1]) is None) and (a[1] != PH) and (a[1] in 錢 | {'dime'})) else a[1]
            if len(a) > 2 and str(a[1]).strip() in 錢 | {'dime', 'quarter'}:
                x = a[1]
        if f == 'equation':
            return self.候_式(top[1][0], p)
        per = a[3] if f == 'rate' and len(a) > 3 else None
        s = self.句
        ns = 抽數(s)
        cs = []
        for v, st, en, 後 in ns:
            sc = 1.0
            if 對單位(後, x):
                sc += 3
            if per and 對單位(後, per) and (not 對單位(後, x)):
                sc -= 3
            if v == 1 and re.match('(a|an|one)\\b', s[st:en], re.I):
                sc -= 2
            pre = s[max(0, st - 12):st].lower()
            if per and re.search('(per|each|every|a)\\s*$', pre):
                sc -= 1
            if s[st:st + 1] == '$' and 單(str(x).split(' ')[-1]) in 錢:
                sc = max(sc, 1.0) + 3.5
            cs.append(候(fmt(v), fmt(v), v, sc, '句裡的數'))
        same = [(v, 後) for v, st, en, 後 in ns if 對單位(後, x) or (x and 單(數後名(後).split(' ')[-1] if 數後名(後) else '') == 單(str(x).split(' ')[-1]))]
        if len(same) >= 2 and re.search('\\band\\b|\\balso\\b', s):
            tot = sum((v for v, _ in same))
            cs.append(候(f"{fmt(tot)} ({' + '.join((fmt(v) for v, _ in same))})", 'add(' + ', '.join((fmt(v) for v, _ in same)) + ')', tot, 3.5, '同單位相加'))
        conv = self._換算(s, x)
        cs += conv
        for (v1, s1, e1, _), (v2, s2, e2, _) in zip(ns, ns[1:]):
            gap = s[e1:s2]
            if v1 != 1 and v2 != 1 and (len(gap.split()) <= 4) and re.search('^\\s*$|^-|\\bof\\b|\\bfor\\b|-\\s*$|\\btimes\\b', gap) and (v1 * v2 not in [c.值 for c in cs]):
                cs.append(候(f'{fmt(v1 * v2)} ({fmt(v1)} × {fmt(v2)})', f'mul({fmt(v1)}, {fmt(v2)})', v1 * v2, 0.4, '乘積干擾'))
                break
        if re.search('\\beach\\b', s) and re.search('combined|together|both', s):
            for v, st, en, 後 in ns:
                if re.match('\\s*each\\b', s[en:en + 8]):
                    cs.append(候(f'{fmt(v * 2)} ({fmt(v)} + {fmt(v)})', f'mul({fmt(v)}, 2)', v * 2, 0.6, 'each 合計'))
                    cs.append(候(f'{fmt(v / 2)} ({fmt(v)} ÷ 2)', f'div({fmt(v)}, 2)', v / 2, 0.5, 'each 平分'))
        m = re.search('\\b(one|a|an|1)\\s+[a-z]+\\s+every\\s+(\\w+)\\s+([a-z]+)', s, re.I)
        if m and per and (單(m.group(3)) == 單(str(per).split(' ')[-1])):
            N = num(m.group(2))
            if N:
                cs.append(候(f'{分(1 / N)} (1 every {fmt(N)} {m.group(3)})', f'div(1, {fmt(N)})', 1 / N, 4.5, 'every N'))
                cs.append(候(fmt(N), fmt(N), N, 1.2, 'every N 反'))
        cs += self._倍多(s, x)
        m = re.search('(\\d+)%\\s+more', s)
        if m:
            pc = F(int(m.group(1)), 100)
            base = [v for v, st, en, 後 in ns if v != pc and st < m.start()]
            if base:
                b = base[-1]
                cs.append(候(f'{fmt(b + pc * b)} ({fmt(b)} + {m.group(1)}% of {fmt(b)})', f'add({fmt(b)}, mul({分(pc)}, {fmt(b)}))', b + pc * b, 4.5, 'N% more'))
                cs.append(候(f'{fmt(pc * b)} ({m.group(1)}% of {fmt(b)})', f'mul({分(pc)}, {fmt(b)})', pc * b, 1.5, 'N% more 反'))
        cs += self._比倍式(s, x)
        cs += self._百分少(s)
        cs += self._扣掉(s, ns, x)
        cs += self._名帶倍(a, x)
        if re.search('(more|less|fewer)\\s+than\\s+(twice|double|triple|thrice|\\w+\\s+times)', s, re.I) and (not any((c.由.startswith('比倍式') for c in cs))):
            own = list(a)
            own[p[0]] = '?'
            cs += self.候_式((f, own), p)
        for v, st, en, 後 in ns:
            if v < 1 and v > 0 and (對單位(後, x) or re.match('\\s*(a|an)\\s', s[en:en + 4]) or re.match('(a\\s)?(' + '|'.join(分字) + ')', s[st:en], re.I)):
                for c in cs:
                    if c.值 == v:
                        c.分 += 2
        return cs

    def _鄰數(self):
        f, a = self.行
        x = a[1] if len(a) > 2 else ''
        if f == 'price':
            x = 'price'
        out = []
        for fact, v, n in self.量們():
            if v is None or n == 0:
                continue
            fa = fact[1]
            hx = lambda z: 單(str(z).split(' of ')[0].split(' ')[-1])
            same = fact[0] == 'price' and f == 'price' or (len(fa) > 1 and hx(fa[1]) == hx(x))
            if same:
                out.append(候(fmt(v), fmt(v), v, 0.3 - abs(n - self.n) * 0.05, '鄰句同單位'))
        return out

    def _換算(self, s, x):
        cs = []
        常識 = {('ton', 'pound'): 2000, ('nickel', 'cent'): 5, ('dime', 'cent'): 10, ('quarter', 'cent'): 25, ('dollar', 'cent'): 100, ('dozen', '-'): 12, ('week', 'day'): 7, ('hour', 'minute'): 60, ('foot', 'inch'): 12, ('yard', 'foot'): 3, ('pound', 'ounce'): 16, ('gallon', 'pint'): 8, ('gallon', 'quart'): 4}
        xh = 單(str(x).split(' ')[-1]) if x else ''
        ns = 抽數(s)
        m = re.search('an?\\s+([a-z]+)\\s+is\\s+([\\d,]+)\\s+([a-z]+)', s, re.I)
        if m and 單(m.group(3)) == xh:
            k = num(m.group(2))
            for v, st, en, 後 in ns:
                if 單(數後名(後).split(' ')[0] if 數後名(後) else '') == 單(m.group(1)):
                    cs.append(候(f'{fmt(v * k)} ({fmt(v)} {複(m.group(1))} × {fmt(k)})', f'mul({fmt(v)}, {fmt(k)})', v * k, 5, '句內換算'))
        for v, st, en, 後 in ns:
            u = 單(數後名(後).split(' ')[0]) if 數後名(後) else ''
            if (u, xh) in 常識 and u != xh:
                k = 常識[u, xh]
                cs.append(候(f'{fmt(v * k)} ({fmt(v)} {複(u)} × {k})', f'mul({fmt(v)}, {k})', v * k, 2.5, '常識換算'))
            mm = re.match('[a-z]+\\s+in\\s+([a-z]+)', 後, re.I)
            if mm and (單(mm.group(1)), u) in 常識:
                k = 常識[單(mm.group(1)), u]
                cs.append(候(f'{fmt(v / k)} ({fmt(v)} ÷ {k})', f'div({fmt(v)}, {k})', v / k, 0.6, '換算干擾'))
        return cs

    def _倍多(self, s, x):
        cs = []
        m = re.search('(\\w+)\\s+times\\s+as\\s+many\\s+(.+?)\\s+as\\s+(?:it\\s+does\\s+|there\\s+are\\s+)?(.+?)(?:\\s+to\\b|[,.]|$)', s, re.I)
        if not m:
            return cs
        k = num(m.group(1)) or 倍字.get(m.group(1).lower())
        if not k:
            return cs
        A, B = (m.group(2), m.group(3))
        if not (x and 單(str(x).split(' ')[-1]) in {單(w) for w in re.findall('[a-z]+', B.lower())}):
            return cs
        Ah = 單(A.split(' ')[-1])
        for v, st, en, 後 in 抽數(s):
            if st < m.start() and Ah in {單(w) for w in re.findall('[a-z]+', 後.lower())[:4]}:
                cs.append(候(f'{分(v / k)} ({fmt(v)} {(複(A) if v != 1 else A)} ÷ {fmt(k)})', f'div({fmt(v)}, {fmt(k)})', v / k, 5, 'k 倍反推'))
                cs.append(候(f'{fmt(v * k)} ({fmt(v)} {(複(A) if v != 1 else A)} × {fmt(k)})', f'mul({fmt(v)}, {fmt(k)})', v * k, 4, 'k 倍順推'))
                break
        return cs

    def _乙(self, s, after):
        t = after.lower()
        if re.match('\\s*(that|it|this)\\b', t):
            prev = [v for v, st, en, 後 in 抽數(s[:len(s) - len(after)])]
            prev = [v for v in prev if v not in (1,)]
            return (prev[-1], fmt(prev[-1])) if prev else (None, None)
        t = re.split('[,;]', t)[0]
        words = {單(w) for w in re.findall('[a-z]+', t)} - {'the', 'number', 'of', 'in', 'a', 'on', 'an', 'us', 'and', 'for'}
        best = None
        own = norm(str(self.行[1][0])) if isinstance(self.行, tuple) and self.行[1] else None
        for fact, v, n in self.量們():
            if v is None:
                continue
            if own and fact[1] and (norm(str(fact[1][0])) == own):
                continue
            names = {單(w) for w in re.findall('[a-z]+', show(fact).lower())}
            sc = len(words & names)
            if sc and (best is None or sc > best[0]):
                best = (sc, v)
        if best:
            return (best[1], fmt(best[1]))
        return (None, None)

    def _比倍式(self, s, x):
        cs = []
        m = re.search(NUMW + '\\s+(?:[a-z]+\\s+){0,2}(less|more|fewer)\\s+than\\s+(twice|double|triple|thrice|half|(\\w+)\\s+times)\\s+(?:of\\s+|as\\s+many\\s+as\\s+|the\\s+amount\\s+of\\s+)?(.*)', s, re.I)
        if not m:
            return cs
        N = num(m.group(1))
        k = 倍字.get(m.group(3).lower()) or (num(m.group(4)) if m.group(4) else None)
        if N is None or not k:
            return cs
        if re.match('\\s*(?:as\\s+)?(?:old|many|much)?\\s*as\\s+[A-Z]|\\s*(?:the number of\\s+)?[a-z]+\\s+than\\b', m.group(5)) or re.search('as old as|than\\s+[a-z]+s\\b', m.group(0)):
            return cs
        B, Bs = self._乙(s, m.group(5))
        if B is None:
            return cs
        op = '−' if m.group(2).lower() in ('less', 'fewer') else '+'
        f = 'sub' if op == '−' else 'add'
        v1 = k * B - N if op == '−' else k * B + N
        v2 = k * (B - N) if op == '−' else k * (B + N)
        ks = 分(k)
        cs.append(候(f'{ks} × {Bs} {op} {fmt(N)} = {fmt(v1)}', f'{f}(mul({ks}, {Bs}), {fmt(N)})', v1, 6, '比倍式'))
        cs.append(候(f'{ks} × ({Bs} {op} {fmt(N)}) = {fmt(v2)}', f'mul({ks}, {f}({Bs}, {fmt(N)}))', v2, 3, '比倍式反'))
        return cs

    def _百分少(self, s):
        cs = []
        m = re.search('(\\d+)%\\s+(less|fewer|more)\\s+than\\s+(?:the\\s+number\\s+of\\s+)?([a-z ]+?)(?:[,.]|$)', s, re.I)
        if not m:
            return cs
        pc = m.group(1)
        X = m.group(3).strip()
        ref = self._找引(X)
        if not ref:
            return cs
        Xs = f"the number of {複(單(X.split(' ')[-1]))}"
        if m.group(2).lower() == 'more':
            cs.append(候(f'{Xs} plus {pc}% of {Xs}', f'mul(add(1, {pc}/100), {ref})', None, 5, 'N% more than'))
        else:
            cs.append(候(f'{Xs} minus {pc}% of {Xs}', f'mul(sub(1, {pc}/100), {ref})', None, 5, 'N% less'))
        cs.append(候(f'{pc}% of {Xs}', f'mul({pc}/100, {ref})', None, 2, 'N% 反'))
        cs.append(候(f'{Xs} minus {pc}', f'sub({ref}, {pc})', None, 1.5, 'N 減'))
        return cs

    def _找引(self, X):
        h = 單(X.split(' ')[-1])
        found = []

        def walk(n):
            if isinstance(n, tuple):
                if has_q(n) and n[0] not in OPS and any((單(w) == h for w in re.findall('[a-z]+', show(n).lower()))):
                    found.append(show(n))
                for y in n[1]:
                    walk(y)
        for fact in self.C.facts:
            walk(fact)
            if any((單(w) == h for w in re.findall('[a-z]+', ' '.join(map(show, fact[1][:2])).lower()))):
                found.append(self.引(fact))
        return found[0] if found else None

    def _扣掉(self, s, ns, x):
        cs = []
        if not re.search('\\b(free|broken|off|lost|left over|spoiled|except|but)\\b', s, re.I):
            return cs
        xw = {單(w) for w in re.findall('[a-z]+', str(x).lower())}
        if not xw & {'paid', 'left', 'remaining', 'good', 'working', 'kept', 'rest'}:
            return cs
        vs = [v for v, st, en, 後 in ns]
        big = [v for v, st, en, 後 in ns if 對單位(後, x)]
        if len(vs) >= 2:
            a = big[0] if big else vs[0]
            for b in vs:
                if b < a and b != a:
                    m = re.search('(free|broken|off|lost|spoiled)', s, re.I).group(1) if re.search('(free|broken|off|lost|spoiled)', s, re.I) else 'taken out'
                    cs.append(候(f'{fmt(a - b)} ({fmt(a)} minus the {fmt(b)} {m} ones)', f'sub({fmt(a)}, {fmt(b)})', a - b, 6, '扣掉'))
        return cs

    def _名帶倍(self, a, x):
        cs = []
        for w, k in (('half', F(1, 2)), ('double', 2), ('twice', 2)):
            if a and w in str(a[0]).lower():
                for fact, v, n in self.量們():
                    if v is None:
                        continue
                    fa = fact[1]
                    if len(fa) > 1 and 單(str(fa[1]).split(' ')[-1]) == 單(str(x).split(' ')[-1]):
                        cs.append(候(f'{fmt(k * v)} ({分(k)} × {fmt(v)})', f'mul({分(k)}, {fmt(v)})', k * v, 6, '名帶倍'))
                        cs.append(候(fmt(v), fmt(v), v, 2, '名帶倍 原數'))
                        return cs
        return cs

    def 候_式(self, lhs, p):
        s = self.句
        cs = []
        m = re.search(NUMW + '\\s+(?:[a-z]+\\s+){0,2}(more|less|fewer)\\s+than\\s+(twice|double|triple|thrice|(\\w+)\\s+times)\\b\\s*(.*)', s, re.I)
        if m:
            N = num(m.group(1))
            k = 倍字.get(m.group(3).lower()) or num(m.group(4) or '')
            rest = m.group(5)
            ref = self._式引(rest, lhs)
            if N and k and ref:
                Xs = self._引文(ref)
                op, f = ('plus', 'add') if m.group(2).lower() == 'more' else ('minus', 'sub')
                cs.append(候(f'{fmt(k)} times {Xs}, {op} {fmt(N)}', f'{f}(mul({fmt(k)}, {ref}), {fmt(N)})', None, 6, '式'))
                cs.append(候(f'{fmt(k)} times ({Xs} {op} {fmt(N)})', f'mul({fmt(k)}, {f}({ref}, {fmt(N)}))', None, 3, '式反'))
                cs.append(候(f'{fmt(N)} times {Xs}, {op} {fmt(k)}', f'{f}(mul({fmt(N)}, {ref}), {fmt(k)})', None, 2, '式換'))
        for c in cs:
            try:
                c.值 = self.C.算(parse(c.代))
                c.文 += f' (= {fmt(c.值)})' if False else ''
            except Exception:
                pass
        return cs

    def _式引(self, rest, lhs):
        own = {norm(show(x)) for x in (lhs[1] if isinstance(lhs, tuple) else [])}
        words = [單(w) for w in re.findall('[a-z]+', rest.lower())]
        cand = []

        def walk(n):
            if isinstance(n, tuple):
                if has_q(n) and n[0] not in OPS:
                    cand.append(n)
                for y in n[1]:
                    walk(y)
        for fact in self.C.facts:
            walk(fact)
            if 值位(fact) is not None:
                cand.append(parse(self.引(fact)))
        lw = lhs if isinstance(lhs, tuple) else None
        for w in reversed(words):
            for n in cand:
                a = n[1]
                if lw and norm(show(n)) == norm(show(lw)):
                    continue
                if len(a) > 1 and (單(str(a[0]).split(' ')[-1]) == w or 單(str(a[1]).split(' ')[-1]) == w) and (not (lw and norm(a[0]) == norm(lw[1][0]) and (norm(a[1]) == norm(lw[1][1])))):
                    return show(n)
        return None

    def _引文(self, ref):
        n = parse(ref) if isinstance(ref, str) else ref
        f, a = n
        T = self.T
        if f == 'age':
            return f'{T.所有(a[0])} age'
        if len(a) > 1 and T.是人(a[0]):
            if f == 'have':
                return f'the number of {複(a[1])}'
            return f'{T.所有(a[0])} {複(a[1])}'
        return f'the number of {複(a[1] if len(a) > 1 else a[0])}'

    def 候_向(self, p):
        node = self.取(p)
        _, a = node
        n = a[1] if len(a) > 1 else '?'
        x = self.行[1][1] if len(self.行[1]) > 1 else ''
        年 = 單(str(x).split(' ')[-1]) in ('year', 'age')
        if 年:
            return [候(f'{n} more than', 'add', None, 1), 候(f'{n} less than', 'sub', None, 1)]
        return [候(f'{n} fewer', 'sub', None, 1), 候(f'{n} more', 'add', None, 1)]

    def 候_倍(self, p):
        s = self.句
        cs = []
        ks = []
        for m in re.finditer('\\b(twice|double|thrice|triple|half)\\b|(\\d+(?:\\.\\d+)?|\\w+)\\s+times\\b|(\\d+)/(\\d+)|\\b(one|a)[- ](third|fourth|fifth|quarter|tenth)\\b|(\\d+)%', s, re.I):
            if m.group(1):
                ks.append((倍字[m.group(1).lower()], m))
            elif m.group(2):
                v = num(m.group(2))
                if v:
                    ks.append((v, m))
            elif m.group(3):
                ks.append((F(int(m.group(3)), int(m.group(4))), m))
            elif m.group(5):
                ks.append((分字[m.group(6).lower()], m))
            elif m.group(7):
                ks.append((F(int(m.group(7)), 100), m))
        frame_times = self._倍框() == 'times'
        if len(ks) > 1:
            names = []
            for x in self.行[1]:
                if isinstance(x, str) and x.strip() not in ('-', '?', '') and (PH not in x) and (num(x) is None):
                    names += [w for w in re.findall('[a-z]{3,}', x.lower()) if w not in ('now', 'start', 'dollar', 'money')]
            pos = [mm.start() for w in set(names) for mm in re.finditer('\\b' + re.escape(w[:max(3, len(w) - 1)]), s, re.I)]
            if pos:
                ks.sort(key=lambda km: min((abs(km[1].start() - q) for q in pos)))
        if not ks:
            seen = set()
            for v, st, en, 後 in 抽數(s):
                if v in seen or v <= 0:
                    continue
                seen.add(v)
                cs.append(候(f'{fmt(v)} times' if frame_times else f'{fmt(v)} times', 分(v), v, 1.5 + (0.5 if re.match('dozen', 後, re.I) else 0), '句裡的數'))
        for ki, (k, m) in enumerate(ks[:3]):
            more = re.match('\\s+more\\b', s[m.end():m.end() + 6])
            if ki > 0:
                cs.append(候(f'{fmt(k)} times' if k >= 1 or frame_times else f'{分(k)} of', 分(k), k, 2.4 - ki * 0.3, '別的倍數'))
                continue
            if frame_times:
                cs.append(候(fmt(k), 分(k), k, 3, '倍'))
                if more:
                    cs.append(候(fmt(k + 1), 分(k + 1), k + 1, 2, 'k times more＝k+1'))
                if k < 1:
                    cs.append(候(fmt(1 / k), 分(1 / k), 1 / k, 2, '倒數'))
                elif not more:
                    cs.append(候(分(1 / k), 分(1 / k), 1 / k, 1, '倒數'))
            elif k < 1:
                cs.append(候(f'{分(k)} of', 分(k), k, 3, '倍'))
                cs.append(候(f'{fmt(1 / k)} times', 分(1 / k), 1 / k, 2, '倒數'))
            else:
                cs.append(候(f'{fmt(k)} times', 分(k), k, 3, '倍'))
                cs.append(候(f'{分(1 / k)} of', 分(1 / k), 1 / k, 2, '倒數'))
                if more:
                    cs.append(候(f'{fmt(k + 1)} times', 分(k + 1), k + 1, 1.5, 'k times more＝k+1'))
        return cs

    def _倍框(self):
        f, a = self.行
        if f == 'equation' and isinstance(a[0], tuple) and (a[0][0] == 'rate'):
            return 'times'
        return 'of'

    def 候_基(self, p):
        s = self.句
        parent = self.取(p[:-1])
        x = self.行[1][1] if len(self.行[1]) > 1 else ''
        cs = []
        qs = self.量們()
        xh = 單(str(x).split(' ')[-1])
        same = [(fact, v, n) for fact, v, n in qs if len(fact[1]) > 1 and 單(str(fact[1][1]).split(' ')[-1]) == xh and (fact != self.行)]
        m = re.search('each of the (\\w+) ([a-z]+)', s, re.I)
        if m:
            N = num(m.group(1))
            for fact, v, n in same:
                if v is not None and N and (v > N):
                    cs.append(候(f'{fmt(v / N)} ({fmt(v)} ÷ {fmt(N)}, {self._誰的(fact)} {(單(xh) if False else 複(xh))} per {單(m.group(2))})', f'div({self.引(fact)}, {fmt(N)})', v / N, 6, 'each of the N'))
                    cs.append(候(f'{fmt(v)} ({self._誰的(fact)} total {複(xh)})', self.引(fact), v, 3, '總數'))
                    break
        if re.search('\\b(remaining|rest|remainder|left)\\b', s, re.I):
            cs += self._剩餘(same, x)
        if re.search('\\b(total|doubled|tripled|combined)\\b', s, re.I) and parent[0] == 'mul':
            run = self._累計(same)
            if run:
                cs.append(run)
        if re.search('\\b(combined|both|together|total|sum)\\b', s, re.I):
            cs += self._加總人(s, x)
        for fact, v, n in same:
            if n <= self.n:
                cs.append(候(self.量名(fact, v), self.引(fact), v, 1.5 + (1 if n == self.n else 0) + (0.5 if n < self.n else 0), '單筆'))
        own = self.行[1][0]
        sib = [(fact, v, n) for fact, v, n in qs if len(fact[1]) > 2 and norm(fact[1][0]) == norm(own) and (v is not None) and ((fact, v, n) not in same)]
        for fact, v, n in sib:
            cs.append(候(self.量名(fact, v), self.引(fact), v, 1.0, '同主人他物'))
        if len(sib) >= 1 and same:
            tot = sum((v for _, v, _ in same if v is not None)) + sum((v for _, v, _ in sib))
            names = 複('item') if False else 'items'
            cs.append(候(f'all {fmt(tot)} of {self.T.所有(own)} {names}', 'add(' + ', '.join((self.引(f) for f, _, _ in same + sib)) + ')', tot, 0.8, '全部'))
        if not cs or self.g['槽類'] == '值':
            seen = set()
            for v, st, en, 後 in 抽數(s):
                if v in seen or v <= 0:
                    continue
                seen.add(v)
                dz = 'a dozen' if v == 12 and re.search('dozen', s[st:en + 8], re.I) else ''
                adj = bool(re.match('\\s*(more|fewer|less|extra|additional)\\b', s[en:en + 12], re.I) or re.search('(additional|extra|another)\\s+\\$?$', s[max(0, st - 14):st], re.I))
                cs.append(候(fmt(v) + (f' ({dz})' if dz else ''), fmt(v), v, (1.5 if not cs else 0.9) + (1 if 對單位(後, x) or dz else 0) + (2.5 if adj else 0), '句裡的數'))
        if self.g['槽類'] == '值' and parent[0] in ('add', 'sub'):
            for sx in parent[1]:
                if isinstance(sx, str) and num(sx) is not None and (num(sx) > 0):
                    cs.append(候(fmt(num(sx)), fmt(num(sx)), num(sx), 1.6, '同式兄弟數'))
        if self.g['槽類'] == '參':
            for m in re.finditer('\\b(?:half|a third|a quarter|a fifth|twice|double|\\d+%|\\w+ times|\\d+/\\d+)(?:\\s+(?:as many|as much))?\\s+(?:of\\s+)?(?:the\\s+)?([a-z]{3,}(?:\\s+(?:he|she|they|I|we|it)\\s+[a-z]+)?)', s, re.I):
                ws = m.group(1).split(' ')
                if ws[0].lower() in ('the', 'many', 'much', 'that', 'amount', 'what'):
                    continue
                t = 'the ' + m.group(1).lower()
                cs.append(候(t, ' '.join([單(ws[0].lower())] + [w.lower() for w in ws[1:]]), None, 2.6, '句裡的基名詞'))
            for fact, v, n in qs:
                if len(fact[1]) > 1 and isinstance(fact[1][1], str) and (fact[1][1] not in ('-', '?')):
                    nm = fact[1][1]
                    cs.append(候(f'the {複(nm)}', norm(nm), None, 1.2 + (0.5 if n <= self.n else 0), '上下文的物'))
        return cs

    def _誰的(self, fact):
        o = fact[1][0]
        return self.T.所有(o) if self.T.是人(o) or o.lower() in 代名 else f"the {o}'s"

    def _剩餘(self, same, x):
        cs = []
        start = [(f, v, n) for f, v, n in same if v is not None and (len(f[1]) < 4 or norm(f[1][-1]) in ('start', '-', 'begin', 'beginning'))]
        kept = [(f, v, n) for f, v, n in same if v is not None and len(f[1]) >= 4 and re.search('kept|keep|left|spent|sold|eaten|used', norm(f[1][-1]))]
        kept += [(f, v, n) for f, v, n in self.量們() if v is not None and re.search('\\bkept\\b', show(f)) and ((f, v, n) not in kept)]
        tot_sym = None
        if start and kept:
            (sf, sv, _), (kf, kv, _) = (start[0], kept[0])
            if sv > kv:
                cs.append(候(f'{fmt(sv - kv)} (the {fmt(sv)} minus the {fmt(kv)} kept)', f'sub({self.引(sf)}, {self.引(kf)})', sv - kv, 6, '剩餘'))
                cs.append(候(f'all {fmt(sv)} {複(self._x顯(x))}', self.引(sf), sv, 2.5, '全部'))
                cs.append(候(f'the {fmt(kv)} {複(self._x顯(x))} that are kept', self.引(kf), kv, 1.5, '留下的'))
                return cs
        if kept:
            kf, kv, _ = kept[0]
            who = self.T.名(kf[1][0]) or 'the person'
            whose = self.T.所有(kf[1][0])
            X = 複(self._x顯(x))
            cs.append(候(f'all of {whose} {X} minus the {fmt(kv)} kept', f'sub(all, {self.引(kf)})', None, 6, '剩餘（總數未知）'))
            box = [(f, v, n) for f, v, n in self.量們() if v is not None and f[0] == 'have' and (norm(f[1][0]) not in (norm(kf[1][0]),)) and self.T.是人(f[1][0]) and (f != kf)]
            if box:
                bf = box[0][0]
                cs.append(候(f'one {bf[1][1]} of {X} minus the {fmt(kv)} kept', f'sub(one {bf[1][1]}, {self.引(kf)})', None, 2, '剩餘（一盒）'))
            cs.append(候(f'the {fmt(kv)} {X} that are kept', self.引(kf), kv, 1.5, '留下的'))
        return cs

    def _x顯(self, x):
        x = str(x)
        for w in ('kept ', 'safe moon '):
            pass
        return x

    def _累計(self, same):
        tot, parts, refs = (F(0), [], [])
        for f, v, n in sorted(same, key=lambda t: t[2]):
            if v is None or n >= self.n:
                continue
            tot += v
            parts.append(fmt(v))
            refs.append(self.引(f))
        if len(parts) >= 2:
            return 候(f"{fmt(tot)} ({' + '.join(parts)}, the number just before)", 'add(' + ', '.join(refs) + ')', tot, 6, '累計')
        return None

    def _加總人(self, s, x):
        cs = []
        xh = 單(str(x).split(' ')[-1])
        refs = []

        def walk(n):
            if isinstance(n, tuple):
                vp = 值位(n)
                if n[0] not in OPS and vp is not None and (str(n[1][vp]).strip() == '?') and (len(n[1]) > 1) and (單(str(n[1][1]).split(' ')[-1]) == xh):
                    if norm(show(n)) not in {norm(r) for r in refs}:
                        refs.append(show(n))
                for y in n[1]:
                    walk(y)
        for fact in self.C.facts:
            if 值位(fact) is not None and len(fact[1]) > 1 and (單(str(fact[1][1]).split(' ')[-1]) == xh):
                r = self.引(fact)
                if norm(r) not in {norm(q) for q in refs}:
                    refs.append(r)
            walk(fact)
        own = norm(self.行[1][0])
        named = []
        for r in refs:
            o = parse(r)[1][0]
            if norm(o) != own and self.T.原樣(o) and re.search('\\b' + re.escape(o) + '\\b', s, re.I):
                named.append(r)
        if len(named) >= 2:
            ns = [self.T.所有(parse(r)[1][0]) for r in named[:2]]
            cs.append(候(f'the sum of {ns[0]} and {ns[1]} {複(xh)}', f'add({named[0]}, {named[1]})', None, 6, '加總'))
            for r, nm in zip(named[:2], ns):
                cs.append(候(f'{nm} {複(xh)} only', r, None, 2, '單人'))
        return cs

    def 候_除數(self, p):
        s = self.句
        cs = []
        m = re.search('(?:with|among|between)\\s+(?:their|his|her|the)?\\s*(\\w+)\\s+(other\\s+)?([a-z]+)', s, re.I)
        if m:
            N = num(m.group(1))
            if N:
                who = self.T.ss[0]
                names = []
                for w in re.findall('\\b([A-Z][a-z]+)\\b', ' '.join(self.ss[:self.n])):
                    if w.lower() not in 非名 and w not in names:
                        names.append(w)
                if m.group(2) or re.match('\\s*they\\b', s, re.I):
                    k = len(names) if names else 1
                    nm = ', '.join(names)
                    cs.append(候(f'{fmt(N + k)} ({nm} and the {fmt(N)} {m.group(3)})', fmt(N + k), N + k, 5, '連自己'))
                    cs.append(候(f'{fmt(N)} (only the {m.group(3)})', fmt(N), N, 3, '只朋友'))
                    if k >= 2:
                        cs.append(候(f'{k} (only {nm})', str(k), F(k), 1, '只自己'))
                else:
                    cs.append(候(fmt(N), fmt(N), N, 3, '除數'))
        if not cs:
            per = self.行[1][3] if self.行[0] == 'rate' and len(self.行[1]) > 3 else None
            for v, st, en, 後 in 抽數(s):
                sc = 3 if per and 對單位(後, per) else 1
                if v == 1 and re.match('(a|an|one)\\b', s[st:en], re.I):
                    sc -= 2
                cs.append(候(fmt(v), fmt(v), v, sc, '句裡的數'))
        return cs

    def 候_基名(self, p):
        s = self.句
        cs = []
        qs = self.量們()
        if re.search('\\b(everything|all|total|whole)\\b', s, re.I):
            prices = [(f, v, n) for f, v, n in qs if f[0] == 'price' and v is not None]
            if len(prices) >= 2:
                tot = sum((v for _, v, _ in prices))
                names = ', '.join((self.T.原樣(f[1][0]) or f[1][0] for f, _, _ in prices))
                cs.append(候(f'{fmt(tot)} dollars (the {names} together)', 'all@add(' + ', '.join((self.引(f) for f, _, _ in prices)) + ')', tot, 6, '全部價'))
                for f, v, n in prices:
                    cs.append(候(f'{fmt(v)} dollars (only the {self.T.原樣(f[1][0]) or f[1][0]})', f'{f[1][0]}@{self.引(f)}', v, 2 if re.search('every|all', str(f[1][0])) else 1, '單價'))
        if re.search('\\b(remainder|remaining|rest|left)\\b', s, re.I):
            ev = [(f, v, n) for f, v, n in qs if n < self.n and re.search('walk out|quit|leave|left|sell|sold|eat|give|use|out|percent', show(f))]
            whole = [(f, v, n) for f, v, n in qs if f[0] not in ('price',) and num(show(f[1][1])) is not None and (n != self.n)] + [(f, v, n) for f, v, n in qs if v is not None and f not in [e[0] for e in ev] and (n != self.n)]
            if ev:
                e = ev[0][0]
                who = 複(e[1][0])
                pc = next((show(y) for y in e[1] if num(show(y)) is not None), '')
                cs.append(候(f'the {who} still there after {pc}% {e[0]}', f'remain@{show(e)}', None, 6, '剩下的'))
                for f, v, n in whole:
                    vv = v if v is not None else num(show(f[1][1]))
                    if vv is not None:
                        cs.append(候(f'all {fmt(vv)} {who}', f'all@{show(f)}', vv, 3, '全部'))
                        break
        chains = self._連乘(qs)
        for c in chains:
            cs.append(c)
        for f, v, n in qs:
            if f[0] in ('have', 'change', 'buy') and v is not None and (len(f[1]) > 2):
                sc = 2 + (1 if n < self.n else 0) - (0.5 if n > self.n else 0)
                x = f[1][1]
                cs.append(候(self.量名(f, v), f"{單(str(x).split(' ')[-1])}@{self.引(f)}", v, sc, '前面的量'))
        for f, v, n in qs:
            if f[0] == 'price' and n > self.n:
                cs.append(候(f'the {複(f[1][0])}', f'{單(str(f[1][0]))}@{self.引(f)}', None, 0.5, '後面的名詞'))
        return cs

    def _連乘(self, qs):
        cs = []
        for f1, v1, n1 in qs:
            for f2, v2, n2 in qs:
                if f1 is f2 or v1 is None or v2 is None or (f1[0] != 'have') or (f2[0] != 'have'):
                    continue
                if len(f1[1]) > 2 and len(f2[1]) > 2 and (單(norm(f1[1][1])) == 單(norm(f2[1][0]))) and (n2 <= self.n):
                    who = self.T.所有(f1[1][0])
                    Y = 複(f2[1][1])
                    cs.append(候(f'{who} {Y} ({fmt(v1)} {複(f1[1][1])} × {fmt(v2)} = {fmt(v1 * v2)})', f'{單(f2[1][1])}@mul({self.引(f1)}, {self.引(f2)})', v1 * v2, 4.5, '連乘'))
        return cs

    def 候_物(self, p):
        s = self.句
        f, a = self.行
        cs = []
        vp = 值位(self.行, False)
        v = num(a[vp]) if vp is not None and isinstance(a[vp], str) else None
        if re.search('\\b(additional|other|another|more|extra)\\b', s, re.I) and v is not None and (f == 'change'):
            X = None
            for vv, st, en, 後 in 抽數(s):
                if vv == v:
                    X = 數後名(後)
                    X = re.sub('^(additional|other|more|extra)\\s+', '', X)
                    break
            X = X or 'ones'
            prev = [(ff, vv, n) for ff, vv, n in self.量們() if n < self.n and ff[0] == 'subset']
            prv = f'the {分(F(prev[0][0][1][2]) if num(prev[0][0][1][2]) else 1)}' if prev and num(str(prev[0][0][1][2])) else 'the ones counted before'
            if prev and num(str(prev[0][0][1][2])):
                prv = f'the {分(num(str(prev[0][0][1][2])))}'
            cs.append(候(f'{fmt(v)} other {X}, not in {prv}', 'new', None, 3, '新的'))
            cs.append(候(f'{fmt(v)} of the same {X} in {prv}', 'same', None, 2, '同一批'))
            return cs
        if f == 'spend':
            m = re.search('\\bon\\s+(.+?)(?:[,.]|$)', s)
            items = []

            def walk(n):
                if isinstance(n, tuple):
                    if n[0] == 'spend' and len(n[1]) > 3 and (norm(n[1][0]) == norm(a[0])) and (PH not in show(n[1][3])) and (norm(show(n[1][3])) not in [norm(i) for i in items]):
                        items.append(show(n[1][3]))
                    for y in n[1]:
                        walk(y)
            for ff in self.C.facts:
                walk(ff)
            if m and items:
                ph = m.group(1)
                lst = ', '.join((self.T.原樣(i) or i for i in items[:-1])) + (' and ' if len(items) > 1 else '') + (self.T.原樣(items[-1]) or items[-1])
                cs.append(候(f'{ph}, including the {lst}', '含', None, 3, '含'))
                cs.append(候(f'{ph}, not counting the {lst}', '不含', None, 2, '不含'))
                return cs
        if v is not None:
            for vv, st, en, 後 in 抽數(s):
                if vv == v:
                    m = re.match('([a-z]+)\\s+and\\s+([a-z]+)', 後, re.I)
                    if m:
                        A, B = (m.group(1), m.group(2))
                        cs.append(候(A, 單(A) if A not in 不變 else A, None, 3, '只前者'))
                        cs.append(候(f'{A} and {B} together', f'{(單(A) if A not in 不變 else A)} and {B}', None, 2.5, '合起來'))
                        cs.append(候(B, 單(B) if B not in 不變 else B, None, 1, '只後者'))
                    else:
                        X = 數後名(後)
                        if X:
                            xw = X.split(' ')
                            cs.append(候(X, ' '.join([單(xw[0])] + xw[1:]), None, 3, '數後名詞'))
                    break
        if not cs:
            own = [norm(show(x)) for x in a[:2] if isinstance(x, str)]
            for m in re.finditer('(\\d+(?:\\.\\d+)?)%', s):
                near = s[max(0, m.start() - 14):m.end() + 16].lower()
                hit = any((o and o.split(' ')[0] in near for o in own))
                cs.append(候(m.group(0), m.group(0), None, 2.0 + (1.5 if hit else 0), '句裡的百分數'))
            cs += [c for c in self._句標籤() if c.由 in ('句裡的時點', 'for a 名詞片語', '數後單位')]
            seen = set()
            for fact, vv, n in self.量們():
                if len(fact[1]) > 1 and isinstance(fact[1][1], str) and (fact[1][1] not in ('-', '?')) and (norm(fact[1][1]) not in seen) and (norm(fact[1][1]) not in [norm(show(x)) for x in a[:1]]) and (fact[0] not in ('price', 'rate')) and (not re.search('\\d', fact[1][1])):
                    seen.add(norm(fact[1][1]))
                    nm = fact[1][1]
                    cs.append(候(複(nm), norm(nm), None, 1.2 + (1.3 if re.search('\\b' + re.escape(單(nm.split(' ')[-1])), s, re.I) else 0), '上下文的物'))
        return cs

    def 候_時(self, p):
        s = self.句
        f, a = self.行
        cs = []
        if re.search('\\b(continue|continues|continued|then|again|more|another)\\b', s, re.I):
            prev = [(ff, vv, n) for ff, vv, n in self.量們() if ff[0] == f and norm(ff[1][0]) == norm(a[0]) and (n < self.n) and (vv is not None)]
            if prev:
                ff, vv, n = prev[0]
                cs.append(候(f'after the first {fmt(vv)} {複(ff[1][1])} (in addition to them)', 'after', None, 3, '接著'))
                cs.append(候(f'instead of the first {fmt(vv)} {複(ff[1][1])}', 'instead', None, 2, '取代'))
                return cs
        m = re.search('\\b(?:every|each|per)\\s+((?:(?:\\d+|' + '|'.join(WORDNUM) + ')\\s+)?[a-z]+)', s, re.I)
        if m and f == 'rate':
            ph = m.group(1).strip()
            ws = ph.split(' ')
            N = num(ws[0]) if len(ws) > 1 else None
            if N:
                u = 單(ws[-1])
                conv = {'week': 7, 'day': 24, 'year': 12, 'hour': 60}
                cs.append(候(f'{ph}' + (f" ({fmt(N * conv[u])} {('days' if u == 'week' else 'units')})" if u == 'week' else ''), ph, None, 3, '原片語'))
                cs.append(候(u, u, None, 1.5, '單一單位'))
                cs.append(候(f'{ws[0]} days' if u != 'day' else f'{ws[0]} weeks', f'{ws[0]} days', None, 1, '換單位'))
            else:
                cs.append(候(ph, ph, None, 3, '原片語'))
            return cs
        if f == 'rate' and PH in str(a[-1]):
            pers = []

            def wk(n):
                if isinstance(n, tuple):
                    if n[0] == 'rate' and len(n[1]) >= 4 and (PH not in show(n[1][3])) and (show(n[1][3]) not in ('-', '?')):
                        pers.append(show(n[1][3]))
                    for y in n[1]:
                        wk(y)
            wk(self.行)
            for fact in self.C.facts:
                if fact[0] == 'rate' and len(fact[1]) >= 4 and (norm(show(fact[1][0])) == norm(show(a[0]))):
                    pers.append(show(fact[1][3]))
            for i, u in enumerate(dict.fromkeys(pers)):
                if i < 3:
                    cs.append(候(u, u, None, 2.5 - i * 0.5, '同事實的單位'))
            if cs:
                return cs
        m = re.search('\\b(?:on|in|at|by)\\s+(the\\s+[a-z]+\\s+(?:day|week|month|year|night|morning))', s, re.I)
        if m:
            d = m.group(1)
            extra = ', after eating' if re.search('\\b(left|remain)', s, re.I) and re.search('eat|ate', self.T.text, re.I) else ''
            cs.append(候(f'at the end of {d}{extra}', f'end of {d}', None, 3, '那天結束'))
            cs.append(候(f'at the start of {d}', f'start of {d}', None, 2, '那天開始'))
        if not cs:
            tags = []

            def wk(n):
                if isinstance(n, tuple):
                    if len(n[1]) >= 4 and len(a) >= 4 and (norm(show(n[1][1])) == norm(show(a[1]))) and (norm(show(n[1][0])) == norm(show(a[0]))):
                        tags.append(show(n[1][-1]))
                    for y in n[1]:
                        wk(y)
            for fact in self.C.facts:
                wk(fact)
            for l in self.ctx:
                if 清行(l).startswith('ask'):
                    wk(parse(清行(l)))
            seen = set()
            for t in tags:
                if t in ('-', '?', 'x') or PH in t or norm(t) in seen:
                    continue
                seen.add(norm(t))
                sc = 2.0 + (1.5 if re.search('\\b' + re.escape(t) + '\\b', s, re.I) else 0)
                cs.append(候(f'{t}', norm(t), None, sc, '同單位事實的時點'))
            for m in re.finditer('\\b(before|after|during|in the|at the|on the|later on that|that)\\s+((?:the\\s+)?[a-z]+(?:\\s+(?:day|week|year|month|night))?)', s, re.I):
                w = m.group(2).lower().replace('the ', '')
                if w in ('is', 'was', 'to', 'of', 'a', 'and') or len(w) < 3:
                    continue
                key = norm(m.group(1).split(' ')[0] if m.group(1).lower() in ('before', 'after', 'during') else w)
                if key in seen:
                    continue
                seen.add(key)
                cs.append(候(m.group(0).lower(), key, None, 3.0, '句裡的時間片語'))
        have = {norm(c.文) for c in cs}
        for c in self._句標籤():
            if norm(c.文) not in have:
                have.add(norm(c.文))
                cs.append(c)
        return cs

    def _句標籤(self, 含時=True):
        s = self.句
        cs = []
        NUM = '(?:\\d+|' + '|'.join(WORDNUM) + '|a)'
        for m in re.finditer('\\b(?:(?:on|in|during|by|after|before|until|since)\\s+)?(?:(?:last|next|this)\\s+\\w+|(?:mon|tues|wednes|thurs|fri|satur|sun)day|january|february|march|april|may|june|july|august|september|october|november|december|' + NUM + '\\s+(?:years?|months?|weeks?|days?|hours?|minutes?)(?:\\s+(?:ago|later|from now))?|yesterday|today|tomorrow|(?:the\\s+)?(?:morning|evening|afternoon|night|weekend))\\b', s, re.I):
            t = m.group(0).strip()
            if re.match('(in|after|before|by|during) ', t, re.I) is None and re.match('(?:\\d+|' + '|'.join(WORDNUM) + '|a)\\s+', t, re.I) and (not re.search('ago|later|from now', t, re.I)):
                continue
            cs.append(候(t.lower(), norm(t), None, 2.6, '句裡的時點'))
        if re.search('\\bat a time\\b', s, re.I):
            cs.append(候('at a time', 'time at a time', None, 2.8, 'at a time'))
        for m in re.finditer('\\b(?:is|are|was|were)\\s+((?:(?:completely|already|only|still|just|all|fully|almost)\\s+)?[a-z]{3,}(?:\\s+(?:and|or)\\s+[a-z]{3,})?)\\s*(?:[,.;]|$)', s, re.I):
            w = m.group(1).lower()
            if w.split(' ')[-1] in ('there', 'here', 'many', 'much', 'also', 'done', 'left', 'years', 'old'):
                continue
            cs.append(候(w, norm(w), None, 2.2, '句裡的狀態'))
        for m in re.finditer('\\b(?:who|that|which)\\s+((?:was\\s+|were\\s+)?[a-z]{3,}ed)\\b', s, re.I):
            cs.append(候(m.group(1).lower(), norm(m.group(1)), None, 2.2, 'who-動詞'))
        for m in re.finditer('\\b(?:for|of|with)\\s+an?\\s+((?:[a-z]+\\s+)?[a-z]{4,})\\b(?=\\s+(?:of|to|for|that|when)\\b|[,.])', s, re.I):
            w = m.group(1).lower()
            cs.append(候(w, norm(w), None, 2.0, 'for a 名詞片語'))
        if '%' in s or re.search('\\bpercent\\b', s, re.I):
            cs.append(候('percent', 'percent', None, 2.0, '百分'))
        vp = 值位(self.行, False)
        for x in self.行[1]:
            if isinstance(x, str) and num(x) is not None:
                if re.search('\\$\\s?' + re.escape(x.strip()) + '\\b|\\b' + re.escape(x.strip()) + '\\s+(?:dollars?|bucks)\\b', s, re.I):
                    cs.append(候('dollars', 'dollar', None, 2.4, '錢'))
                for v, st, en, 後 in 抽數(s):
                    if v == num(x):
                        ws = re.findall('[A-Za-z]+', 後)[:2]
                        if len(ws) > 1 and ws[1].lower() in ('who', 'at', 'that', 'which', 'in', 'on', 'for', 'per', 'each', 'and', 'of', 'to', 'from', 'with', 'is', 'are', 'was', 'were', 'has', 'have', 'had', 'will', 'so', 'but', 'or'):
                            ws = ws[:1]
                        if ws and ws[0].lower() not in 非名 and (ws[0].lower() not in ('and', 'of', 'to', 'times', 'more', 'less')):
                            cs.append(候(' '.join(ws), 單(ws[0]) + (' ' + ' '.join(ws[1:]) if len(ws) > 1 else ''), None, 2.0, '數後單位'))
                        break
        return cs

    def 候_引時(self, p):
        s = self.句
        ref = self.取(p[:-1])
        f = ref[0]
        own_t = norm(show(self.行[1][-1]))
        vals = []

        def add(v):
            v = str(v).strip()
            if v and PH not in v and (norm(v) not in [norm(x) for x in vals]) and (v not in ('-', '?')):
                vals.append(v)
        for m in re.finditer('\\b(now|currently|today|in \\d+ years|(?:mon|tues|wednes|thurs|fri|satur|sun)day)\\b', s, re.I):
            add(m.group(1).lower().replace('currently', 'now'))
        for fact in self.C.facts:
            if fact[0] == f and len(fact[1]) == len(ref[1]) and (norm(fact[1][0]) == norm(ref[1][0])):
                add(show(fact[1][-1]))

        def walk(n):
            if isinstance(n, tuple):
                if n[0] == f and len(n[1]) == len(ref[1]):
                    add(show(n[1][-1]))
                for y in n[1]:
                    walk(y)
        for fact in self.C.facts:
            walk(fact)
        if f in ('spend', 'pay', 'buy'):
            for fact in self.C.facts:
                if norm(show(fact[1][0])) == norm(ref[1][0]) and fact[0] in ('sell', 'buy') and (len(fact[1]) > 1):
                    add(show(fact[1][1]))
        cs = []
        for i, v in enumerate(vals[:3]):
            sc = 3 - i * 0.5 + (2 if re.search('\\b' + re.escape(v) + '\\b', s, re.I) else 0)
            t = self.T.原樣(v) or v
            if re.match('(now|in \\d)', t, re.I):
                t = t.lower()
            elif not t[0].isupper():
                t = 'the ' + (複(t) if f in ('spend', 'pay', 'buy') and t in [show(x[1][1]) for x in self.C.facts if x[0] in ('sell',)] else t)
            cs.append(候(t, norm(v), None, sc, '時點／對象'))
        have = {norm(c.文) for c in cs}
        extra = [c for c in self._句標籤() if c.由 == '句裡的時點']
        m = re.search('\\b(remaining|rest|left over|leftover|remainder)\\b', s, re.I)
        if m:
            extra.append(候('the ' + m.group(1).lower(), norm(m.group(1)), None, 3.2, '剩下'))
            for fact, v, n in self.量們():
                if fact[0] == self.行[0] and fact != self.行 and (n < self.n) and (len(fact[1]) > 2) and (norm(show(fact[1][0])) == norm(show(self.行[1][0]))) and isinstance(fact[1][1], str) and (fact[1][1] not in ('-', '?')):
                    extra.append(候(f'what was left after the {fact[1][1]} got theirs', 'after ' + norm(fact[1][1]), None, 3.0, '前一事件之後'))
                    break
        for c in extra:
            if norm(c.文) not in have:
                have.add(norm(c.文))
                cs.append(c)
        return cs

    def 候_引名(self, p):
        s = self.句
        ref = self.取(p[:-1])
        i = p[-1]
        f = ref[0]
        own = norm(self.行[1][0])
        own_x = norm(self.行[1][1]) if len(self.行[1]) > 1 else ''
        vals = []
        ro = norm(show(ref[1][0])) if PH not in show(ref[1][0]) else None
        rx = norm(show(ref[1][1])) if len(ref[1]) > 1 and PH not in show(ref[1][1]) else None
        ownok = {0: rx is not None and rx != own_x or (len(ref[1]) > 3 and norm(show(ref[1][-1])) != norm(show(self.行[1][-1]))), 1: ro is not None and (ro != own or (len(ref[1]) > 3 and norm(show(ref[1][-1])) != norm(show(self.行[1][-1]))))}.get(i, False)

        def add(v, sc):
            v = str(v).strip()
            if not v or v in ('-', '?') or PH in v:
                return
            if i == 0 and norm(v) == own and (not ownok):
                return
            if i == 1 and norm(v) == own_x and (not ownok):
                return
            for x in vals:
                if norm(x[0]) == norm(v):
                    x[1] = max(x[1], sc)
                    return
            vals.append([v, sc])

        def walk(n, depth=0):
            if isinstance(n, tuple):
                if n[0] == f and len(n[1]) == len(ref[1]) and all((norm(show(n[1][j])) == norm(show(ref[1][j])) for j in range(len(ref[1])) if j != i and j < 2 and (PH not in show(ref[1][j])) and (show(ref[1][j]) not in ('?', 'x')))):
                    add(show(n[1][i]), 2)
                for y in n[1]:
                    walk(y, depth + 1)
        for fact in self.C.facts:
            walk(fact)
        if ownok:
            add(show(self.行[1][i]), 2.5)
        for fact in self.C.facts:
            a = fact[1]
            if len(a) <= max(i, 1):
                continue
            if i == 0 and len(ref[1]) > 1 and (norm(show(a[1])) == norm(show(ref[1][1]))):
                add(show(a[0]), 1.5)
            if i == 1 and norm(show(a[0])) == norm(show(ref[1][0])):
                add(show(a[1]), 1.5)
        for v in vals:
            if re.search('\\b' + re.escape(v[0].split(' ')[0]) + '\\w*', s, re.I):
                v[1] += 3
        vals.sort(key=lambda v: -v[1])
        cs = []
        for v, sc in vals[:3]:
            t = self.T.名(v) if i == 0 else 複(v)
            if ' and ' in v and i == 0:
                t = ' and '.join((self.T.名(w) for w in v.split(' and '))) + ' together'
            cs.append(候(t, norm(v), None, sc, '引用對象'))
        return cs

    def 空句(self, role, p, cs):
        try:
            s = self._句(self.行, role, p, cs)
        except Exception as e:
            s = None
        if not s or not self._句好(s):
            return self._安全網()
        s = re.sub('\\s+', ' ', s).strip()
        s = s[0].upper() + s[1:]
        s = re.sub(', (The|Each|There|A|One|For) ', lambda m: ', ' + m.group(1).lower() + ' ', s)
        s = s.replace(' .', '.')
        return s

    def _原片(self, cs):
        return None

    def _句好(self, s):
        if s.count('___') != 1 or re.search('[⟨⟩?]|\\b(mul|add|sub|div|have|rate)\\(|\\bOn -|\\bserveed\\b|\\bmuled\\b', s):
            return False
        if re.search('\\b(\\w+) \\1\\b', s, re.I):
            return False
        if re.search('\\b(a|an|the|of|on|in|than)\\s*[.,]', s):
            return False
        return True

    def _安全網(self):

        def 轉(n):
            if isinstance(n, str):
                return '___' if PH in n else n
            f, a = n
            if f == PHD:
                return '(more / fewer)(' + ', '.join((轉(x) for x in a)) + ')'
            return f + '(' + ', '.join((轉(x) for x in a)) + ')'
        try:
            rec = 轉(self.行)
        except Exception:
            rec = show(self.行).replace(PH, '___')
        if rec.count('___') != 1 and '(more / fewer)' not in rec:
            rec = rec.replace(PH, '___')
        return f'Complete this fact from the sentence (read it as an item(owner, thing, amount, when) record): {rec}'

    def _值文(self, n, x=None, role=None):
        if isinstance(n, str):
            if PH in n:
                return '___'
            v = num(n)
            return fmt(v) if v is not None else n
        f, a = n
        if f == PHD:
            return '___'
        if f == 'mul' and len(a) == 2:
            k = a[0]
            if isinstance(k, str) and PH in k:
                return f'___ {self._引文顯(a[1])}'
            kv = num(show(k)) if isinstance(k, str) else None
            inner = self._值文(a[1], x)
            if kv is not None and kv < 1:
                return f'{分(kv)} of {inner}'
            return f'{(fmt(kv) if kv is not None else self._值文(k))} times {inner}'
        if f == 'sub' and len(a) == 2:
            return f'{self._值文(a[1])} fewer than {self._值文(a[0], x)}'
        if f == 'add' and len(a) == 2 and isinstance(a[1], str) and (num(a[1]) is not None):
            return f'{self._值文(a[1])} more than {self._值文(a[0], x)}'
        if f == 'div':
            return f'{self._值文(a[0], x)} divided by {self._值文(a[1], x)}'
        if has_q(n) or has_ph(n):
            return self._引文顯(n)
        return show(n)

    def _引文顯(self, n):
        if isinstance(n, str):
            return '___' if PH in n else n
        f, a = n
        T = self.T
        if has_ph(n) and (not has_q(n)):
            return '___'
        if f == 'age':
            return f'{T.所有(a[0])} age'
        if len(a) >= 3:
            o, x = (a[0], a[1])
            if PH in str(o):
                return f'the {複(x)} of ___'
            if PH in str(x):
                return f'{T.所有(o)} ___'
            return f'{T.所有(o)} {複(x)}'
        if len(a) == 2:
            return f'{T.所有(a[0])} {複(a[1])}' if PH not in str(a[0]) else '___'
        return show(n)

    def _時前(self, t):
        t = str(t).strip()
        if t in ('-', 'start', 'now', '', 'allowance', 'nickels', 'plan', 'shared', 'for sale', 'each', 'made', 'previous', 'previous games', 'yesterday', 'end', 'goal', 'sold'):
            return ''
        if PH in t:
            return ''
        if re.match('(mon|tues|wednes|thurs|fri|satur|sun)day$', t):
            return f'On {t.capitalize()}, '
        if t in ('week', 'day', 'month', 'year', 'hour'):
            return f'In a {t}, '
        if re.search('\\bday$', t):
            return f'On the {t}, '
        if re.match('(in|on|at|after|before|during|last|this|that|every|each)\\b', t):
            return t[0].upper() + t[1:] + ', '
        if not re.search('\\b(day|week|month|year|morning|afternoon|evening|night|game|round|race|season|hour|minute|summer|winter|spring|fall|weekend|holiday|trip|first|second|third|fourth|fifth|end|beginning)s?\\b', t):
            return ''
        return f'In the {t}, '

    def _介(self, t):
        t = str(t).strip()
        if re.match('(mon|tues|wednes|thurs|fri|satur|sun)day$', t, re.I):
            return 'on ' + t
        if re.match('(this|last|next|that|the|every|each|in|on|at|during|after|before)\\b', t, re.I):
            return t[0].lower() + t[1:]
        if re.search('(year|week|month|season|summer|winter|spring|fall|weekend)$', t, re.I):
            return 'in ' + t
        return 'on ' + t

    def _句(self, line, role, p, cs):
        f, a = line
        T = self.T
        V = lambda i: self._值文(a[i], a[1] if len(a) > 1 else None, role)
        S = lambda o: T.名(o)
        if f == 'equation' and len(a) == 2:
            L, R = a
            if isinstance(R, str) and PH in R:
                return f'The number of {複(L[1][1])} {T.名(L[1][0])} has is ___.' if len(L[1]) > 1 else None
            if isinstance(R, tuple) and R[0] == 'mul' and isinstance(L, tuple):
                k, ref = R[1]
                kt = '___' if PH in str(k) else self._值文(k)
                if L[0] == 'rate' and ref[0] == 'rate':
                    vb = 動詞(self.句, 'goes').replace('gets', 'goes')
                    return f'{S(L[1][0])} {vb} {kt} times as often as {S(ref[1][0])}.'
                if norm(L[1][0]) == norm(ref[1][0]) and len(L[1]) > 3:
                    who = S(L[1][0])
                    X = 複(L[1][1])
                    if PH in str(k):
                        return f'The {X} {who} spends on {T.原樣(L[1][3]) or L[1][3]} is ___ the {X} on {T.原樣(ref[1][3]) or ref[1][3]}.'
                    return f'The {X} {who} spends on {T.原樣(L[1][3]) or L[1][3]} is {kt} times the {X} on {T.原樣(ref[1][3]) or ref[1][3]}.'
                kk = num(show(k))
                tail = 複(ref[1][1]) if len(ref[1]) > 1 else ''
                return f'{T.名(L[1][0]).capitalize()} has {kt} times as many {複(L[1][1])} as {T.名(ref[1][0])} has {tail}.'
            return None
        pre = ''
        if len(a) >= 4 and f not in ('spend', 'quit', 'rate', 'take', 'drive', 'travel', 'walk out'):
            pre = self._時前(show(a[-1]))
        if f == 'rate' and len(a) >= 5:
            pre = self._時前(show(a[4]))
        if f == 'have' and len(a) >= 3:
            o, x, v = (a[0], a[1], a[2])
            xs = str(x)
            sub = S(o)
            if isinstance(v, tuple) and v[0] == 'mul' and (len(v[1]) == 2) and isinstance(v[1][1], tuple) and has_q(v[1][1]) or (isinstance(v, tuple) and v[0] == 'mul' and has_ph(v[1][1]) and isinstance(v[1][1], tuple)):
                k, ref = v[1]
                kt = '___' if PH in str(k) else self._值文(k)
                kv = num(show(k)) if isinstance(k, str) else None
                ra = ref[1]
                if len(ra) > 1 and norm(show(ra[1])) == norm(xs) and (PH not in str(k)):
                    whom = '___' if PH in str(ra[0]) else S(ra[0])
                    if kv is not None and kv < 1:
                        return f"{pre}{sub[0].upper() + sub[1:]} has {分(kv)} of {(T.所有(ra[0]) if PH not in str(ra[0]) else '___')} {複(xs)}."
                    return f'{pre}{sub[0].upper() + sub[1:]} has {kt} times as many {複(xs)} as {whom}.'
                if len(ra) > 1 and norm(show(ra[0])) == norm(o):
                    thing = '___' if PH in str(ra[1]) else 複(ra[1])
                    return f'{pre}{sub[0].upper() + sub[1:]} has {kt} times as many {複(xs)} as {thing}.'
                if len(ra) > 1 and PH in str(ra[0]) and (PH not in str(k)):
                    return f'{pre}{sub[0].upper() + sub[1:]} has {kt} times as many {複(xs)} as ___ has {複(ra[1])}.'
                if len(ra) > 1 and PH in str(ra[1]) and (PH not in str(k)):
                    if 單(xs.split(' ')[-1]) in ('year', 'age'):
                        return f'{pre}{T.所有(o)[0].upper() + T.所有(o)[1:]} {xs} is {kt} times {T.所有(ra[0])} ___.'
                    return f'{pre}{sub[0].upper() + sub[1:]} has {kt} times as many {複(xs)} as {S(ra[0])} has ___.'
                if PH in str(k):
                    return f'{pre}{T.所有(o)[0].upper() + T.所有(o)[1:]} {複(xs)} are ___ {self._引文顯(ref)}.'
            if isinstance(v, tuple) and v[0] == PHD:
                ref, n = v[1]
                if 單(xs.split(' ')[-1]) in ('year', 'age'):
                    return f'{pre}{T.所有(o)[0].upper() + T.所有(o)[1:]} {xs} is ___ {T.所有(ref[1][0])} {xs}.'
                if len(ref[1]) > 1 and norm(show(ref[1][0])) == norm(o) and (norm(show(ref[1][1])) != norm(xs)):
                    if T.是人(o) or o == '-':
                        return f'{pre}{sub[0].upper() + sub[1:]} has ___ {複(xs)} than {複(ref[1][1])}.' if o != '-' else f'{pre}There are ___ {複(xs)} than {複(ref[1][1])}.'
                    return f'{pre}There are ___ {複(xs)} than {複(ref[1][1])}.'
                return f'{pre}{sub[0].upper() + sub[1:]} has ___ {複(xs)} than {S(ref[1][0])}.'
            vt = V(2)
            if len(a) >= 4 and PH in str(a[3]) and (PH not in str(v)):
                left = ' left' if re.search('\\b(left|remaining|remain)\\b', self.句, re.I) else ''
                return f"{sub[0].upper() + sub[1:]} has {vt} {(複(xs) if vt != '1' else xs)}{left} ___."
            if re.match('foot (deep|long|wide|tall|high)', xs):
                return f"{pre}{sub[0].upper() + sub[1:]} is {vt} feet {xs.split(' ')[1]}."
            if o == '-':
                return f"{pre}There are {vt} {(複(xs) if xs not in ('purple', 'yellow', 'green', 'red', 'blue') else xs + ' ones')}."
            u = 單(xs.split(' ')[-1])
            if u in ('mile',) and (not T.是人(o)) and re.search('street|road|path|trail', o):
                return f'{pre}Each {o} is {vt} miles long.'
            if u in 重:
                head = f'Each {o}' if self._可數(o) else sub[0].upper() + sub[1:]
                return f'{pre}{head} weighs {vt} {複(xs)}.'
            if not (T.是人(o) or o.lower() in 代名) and self._可數(o):
                return f"{pre}Each {o} has {vt} {(複(xs) if vt != '1' else xs)}."
            if PH in str(x):
                return f'{pre}{sub[0].upper() + sub[1:]} has {vt} ___.'
            return f"{pre}{sub[0].upper() + sub[1:]} has {vt} {(複(xs) if vt != '1' else xs)}."
        if f == 'rate' and len(a) >= 4:
            o, x, v, per = (a[0], a[1], a[2], a[3])
            vt = V(2)
            xs = 複(x) if vt not in ('1',) else x
            if isinstance(v, tuple) and v[0] == 'div':
                n0, d0 = v[1]
                if isinstance(n0, str) and num(n0) == 1 and (PH in str(d0)):
                    return f'1 {x} of {o} is needed for each ___ {per}.'
                if PH in str(n0):
                    try:
                        dv = fmt(self.C.算(d0))
                    except Exception:
                        dv = 'the'
                    return f'___ {複(x)} are shared equally among the {dv} {複(per)}.'
                if PH in str(d0):
                    return f'The {複(x)} are shared equally among ___ {複(per)}.'
            if isinstance(v, tuple) and v[0] == 'mul' and (len(v[1]) == 2) and isinstance(v[1][1], tuple) and (v[1][1][0] == 'rate') and (PH not in str(v[1][0])) and (len(v[1][1][1]) > 1):
                k, ref = v[1]
                return f'{pre}{S(o)[0].upper() + S(o)[1:]} {動詞(self.句)} {self._值文(k)} times as many {複(x)} {每(per)} as {S(ref[1][0])} does.'
            if 單(str(x).split(' ')[-1]) in ('allowance', 'salary', 'wage', 'tip', 'pay'):
                xs = f'dollars of {x}'
            if o == '-' or norm(o) == norm(per):
                vb = 動詞(self.句, 'has')
                if vb not in ('needs', 'uses', 'takes', 'eats'):
                    vb = 'has'
                return f'{pre}Each {per} {vb} {vt} {xs}.'
            if T.是人(o) or o.lower() in 代名:
                vb = 動詞(self.句)
                return f'{pre}{S(o)} {vb} {vt} {xs} {每(per)}.'
            u = 單(str(per).split(' ')[-1])
            if u in {'gallon', 'quart', 'liter', 'pound', 'kilogram', 'cup', 'ounce'}:
                return f'For each {per} of {o}, there are {vt} {xs}.'
            if re.search('season|day|morning|night|time', o):
                vb = 'are sold' if re.search('\\bsold\\b', self.句) else ''
                return f"In the {o}, {vt} {xs} {(vb + ' ' if vb else '')}{每(per)}."
            if 單(str(x).split(' ')[-1]) in 錢:
                return f'The {o} costs {vt} {xs} {每(per)}.'
            vb = 動詞(self.句, 'has')
            if re.search('\\bhalf\\b|full', str(o)):
                return f'A {o} has {vt} {xs}.'
            head = f'Each {o}' if self._可數(o) else f'The {o}'
            return f'{head} {vb} {vt} {xs} {每(per)}.'
        if f == 'price':
            x = a[0]
            if len(a) >= 3 and str(a[1]).strip() in 錢 | {'dime', 'quarter'}:
                vt, u = (V(2), 複(a[1]))
            else:
                vt, u = (V(1), 複(a[2]) if len(a) >= 3 and str(a[2]).strip() in 錢 else 'dollars')
            return f'One {x} costs {vt} {u}.'
        if f == 'subset':
            fr = num(show(a[2]))
            frt = (f'{fmt(fr * 100)}%' if fr is not None and fr.denominator in (100,) else 分(fr)) if fr is not None else show(a[2])
            raw = show(a[2])
            if re.match('\\d+/100$', raw):
                frt = raw.split('/')[0] + '%'
            B = '___' if PH in str(a[0]) else 'the ' + 複(a[0])
            P = str(a[1])
            ws = P.split(' ')
            if len(ws) >= 2 and re.search('(ed|en|wn)$', ws[1]) and (not re.match('(fail|become|get|go|have)', ws[0])):
                P = 'had their ' + P
            return f'{frt} of {B} {P}.'
        if f == 'discount':
            fr = num(show(a[1]))
            return f'There is a {fmt(fr * 100)}% discount on ___.'
        if f in ('quit', 'walk out') and len(a) >= 3:
            B = '___' if PH in str(a[0]) else 'the ' + 複(a[0])
            return f'{show(a[1])}% of {B} {f} {show(a[-1])}.'
        if f == 'spend' and len(a) >= 4 and (not (isinstance(a[2], tuple) and a[2][0] == 'mul')):
            o, u, v, on = a
            if PH in str(on):
                return f'{S(o)} spends {V(2)} {複(u)} on ___.'
            return f'{S(o)} spends {V(2)} {複(u)} on {T.原樣(on) or on}.'
        if f == 'change' and len(a) == 3 and (PH in str(a[2])):
            return f'The change in the number of {複(a[1])} ({a[0]}) is ___.'
        if f == 'change' and len(a) >= 4:
            o, x, v, t = a
            if PH in str(x):
                return f"{self._時前(t) or ''}___ had their {o}."
            return f'{self._時前(t)}{V(2)} {複(x)} ({o}).'
        if f == 'age' and len(a) >= 4:
            o, _, v, t = a
            if isinstance(v, tuple) and v[0] == 'mul':
                k, ref = v[1]
                tt = '___' if PH in show(ref[1][-1]) else show(ref[1][-1])
                return f'{T.所有(o)[0].upper() + T.所有(o)[1:]} age {t} is {self._值文(k)} times {T.所有(ref[1][0])} age {tt}.'
            return f'{T.所有(o)[0].upper() + T.所有(o)[1:]} age {t} is {V(2)}.'
        if f == 'scholarship' and len(a) >= 3:
            o, u, v = (a[0], a[1], a[2])
            if isinstance(v, tuple) and v[0] == PHD:
                return f'{S(o)} has ___ {複(u)} than {S(v[1][0][1][0])}.'
            if isinstance(v, tuple) and v[0] == 'mul':
                k, ref = v[1]
                whom = '___' if PH in str(ref[1][0]) else S(ref[1][0])
                return f'{S(o)} has {self._值文(k)} times as many {複(u)} as {whom}.'
            return f'{S(o)} has {V(2)} {複(u)}.'
        if f in ('spend', 'wash', 'drink', 'drive', 'travel', 'take', 'sell', 'make', 'pay', 'eat', 'read', 'buy', 'ride', 'serve', 'hunt', 'use', 'work', 'earn', 'save', 'collect', 'pick', 'run', 'walk', 'swim', 'sleep', 'play', 'watch', 'jog', 'practice', 'study', 'feed', 'deliver', 'ship', 'download', 'print', 'lose', 'win', 'find', 'score', 'receive', 'share', 'fill', 'bake', 'plant', 'mow', 'listen', 'type', 'write', 'need', 'get', 'grow', 'paint', 'build', 'sew') and len(a) >= 3:
            o = a[0]
            vp = 值位(line)
            if f == 'pay':
                v = a[2]
                return f'{S(o)[0].upper() + S(o)[1:]} pays {S(a[3])} {self._值付(v)}.'
            if isinstance(a[vp], tuple) and a[vp][0] == 'mul':
                k, ref = a[vp][1]
                kv = num(show(k))
                if isinstance(ref, str):
                    who0 = S(o)[0].upper() + S(o)[1:]
                    pre0 = self._時前(show(a[-1])) if len(a) >= 4 else ''
                    if kv is not None and kv < 1:
                        return f'{pre0}{who0} {三單(f)} {分(kv)} of ___.'
                    return f'{pre0}{who0} {三單(f)} {(fmt(kv) if kv else show(k))} times ___.'
                if len(a) == 3 and isinstance(ref, tuple) and (len(ref[1]) >= 2):
                    who1 = S(o)[0].upper() + S(o)[1:]
                    kt1 = '___' if PH in str(k) else self._值文(k)
                    if PH in str(ref[1][1]):
                        return f'{who1} {三單(f)} {kt1} times as many {複(a[1])} as ___.'
                    if PH in str(ref[1][0]):
                        return f'{who1} {三單(f)} {kt1} times as many {複(a[1])} as ___ {三單(f)} {複(ref[1][1])}.'
                tt = 'on ___' if PH in show(ref[1][-1]) else self._介(T.原樣(show(ref[1][-1])) or show(ref[1][-1]))
                t0 = T.原樣(show(a[-1])) or show(a[-1]) if len(a) >= 4 else None
                vb = 三單(f)
                if t0 in ('-', ''):
                    t0 = None
                past = {'spend': 'spent', 'wash': 'washed', 'drink': 'drank', 'drive': 'drove', 'make': 'made', 'eat': 'ate', 'sell': 'sold', 'read': 'read', 'buy': 'bought', 'ride': 'rode', 'write': 'wrote', 'get': 'got', 'win': 'won', 'lose': 'lost', 'find': 'found', 'run': 'ran', 'swim': 'swam', 'sleep': 'slept', 'grow': 'grew', 'take': 'took', 'bake': 'baked', 'use': 'used', 'save': 'saved', 'type': 'typed', 'mow': 'mowed', 'share': 'shared', 'score': 'scored'}.get(f, f + 'ed')
                who = S(o)
                on0 = self._介(t0)[0].upper() + self._介(t0)[1:] + ', ' if t0 else ''
                if kv is not None and kv < 1:
                    return f'{on0}{who} {vb} {分(kv)} of the {複(a[1])} that {who} {past} {tt}.'
                return f'{on0}{who} {vb} {(fmt(kv) if kv else show(k))} times the {複(a[1])} that {who} {past} {tt}.'
            vb = 三單(f)
            x = a[1]
            vt = V(vp)
            if f in ('drive',) and PH in show(a[-1]):
                return f'{S(o)} {vb} {vt} more {複(x)} at {self._速(line)} ___.'
            t = show(a[-1]) if len(a) >= 4 else ''
            tail = ''
            if t and t not in ('-',) and (PH not in t):
                tt = T.原樣(t) or t
                tail = f' ({tt})' if f not in ('take',) else f' for {tt}'
                if f == 'travel':
                    tail = f', {tt}'
            pre2 = ''
            if f == 'drink' and t in ('yesterday',):
                tail = ' yesterday'
            if f == 'sell' and isinstance(a[vp], tuple):
                return f'{S(o)} sells {self._值文(a[vp])}.'
            return f"{pre2}{S(o)[0].upper() + S(o)[1:]} {vb} {vt} {(複(x) if vt != '1' else x)}{tail}."
        if f == 'sell':
            return None
        return None

    def _值付(self, v):
        if isinstance(v, tuple) and v[0] == 'mul':
            k, ref = v[1]
            rf, ra = ref
            who = self.T.名(ra[0])
            on = '___' if PH in show(ra[-1]) else show(ra[-1])
            past = {'spend': 'spent'}.get(rf, rf + 'ed')
            return f'{fmt(num(show(k)))} times the {複(ra[1])} {who} {past} on {on}'
        return self._值文(v)

    def _速(self, line):
        for f in self.C.facts:
            if f[0] == 'rate' and len(f[1]) >= 5 and (norm(f[1][0]) == norm(line[1][0])):
                pass
        m = re.search('at (\\d+) (mph|miles per hour|km/h)', self.句)
        return f'{m.group(1)} {m.group(2)}' if m else 'that speed'

    def _可數(self, o):
        o = str(o)
        if self.T.是人(o) or o in ('-',):
            return False
        for fact in self.C.facts:
            a = fact[1]
            if len(a) > 1 and norm(show(a[1])) == norm(o) and (值位(fact) is not None):
                return True
            if fact[0] in ('buy', 'change') and len(a) > 1 and (norm(show(a[1])) == norm(o)):
                return True
        if re.search('\\b(one|each|every|per)\\s+' + re.escape(o) + '\\b', self.T.text, re.I):
            return True
        return False

def 出(格):
    return 出題(格).題()

def 載格(名):
    f = HERE / (名 + '.json')
    return json.loads(f.read_text(encoding='utf-8'))['格']
if __name__ == '__main__':
    名 = sys.argv[1] if len(sys.argv) > 1 else '格50'
    only = set(sys.argv[2:])
    for g in 載格(名):
        if only and g['id'] not in only:
            continue
        try:
            q = 出(g)
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(g['id'], '例外', e)
            continue
        print(f"{g['id']} [{q['角色']}/{q['形']}] {q['空句']}")
        for o in q['選']:
            print(f"     - {o['文']}   ⟨{o['代']}⟩ 試={o['試']}")
        for o in q['刪']:
            print(f"     x {o['文']}   ⟨{o['代']}⟩ 試={o['試']}")
