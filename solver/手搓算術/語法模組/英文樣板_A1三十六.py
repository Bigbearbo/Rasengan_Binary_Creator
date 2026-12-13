# -*- coding: utf-8 -*-
import math
import re
import sys
from fractions import Fraction
import 英文樣板_A1三十五 as A35
import 規則語言 as _規語
正規, _數, _F, _K, _K數, _同, _句 = (A35.正規, A35._數, A35._F, A35._K, A35._K數, A35._同, A35._句)
N = '(\\d+(?:\\.\\d+)?)'
_KX = '(?:half|twice|double|triple|thrice|a third|one-third|a quarter|one-quarter|\\d+/\\d+|\\d+(?:\\.\\d+)? times|\\d+(?:\\.\\d+)? ?(?:%|percent))'

def _開(x):
    return '--不要A1三十六樣板' not in sys.argv and f'--不要A1三十六{x}' not in sys.argv

def _ok(v, 過程, 標=None):
    r = {'status': 'ok', '路由': '英文讀解', 'value': Fraction(v), '推測': False, '拒因': '', '過程': list(過程) + [f'答：{v}']}
    if 標:
        r['標記'] = [標]
        r['過程'].insert(-1, 標)
    return r

def _sp():
    import sympy
    return sympy

def _R(x):
    sp = _sp()
    x = Fraction(x)
    return sp.Rational(x.numerator, x.denominator)

def _解一(eqs, 目標, syms):
    sp = _sp()
    try:
        sol = sp.solve(eqs, syms, dict=True)
    except Exception:
        return None
    if len(sol) != 1:
        return None
    v = sp.sympify(目標).subs(sol[0])
    if v.free_symbols or not v.is_number:
        return None
    try:
        return Fraction(str(sp.nsimplify(v)))
    except Exception:
        return None

def _旁(q, 來源, f):
    if __import__('os').environ.get('概念子檔旁路') == '0':
        return
    try:
        import 事實旁路 as 旁
        表 = f(旁)
        if 表:
            旁.吐(q, 來源, 表)
    except Exception:
        pass
_期序 = {'yesterday': 0, 'today': 1, 'tomorrow': 2, 'morning': 0, 'afternoon': 1, 'evening': 2}

def _物行(s, 預設='量'):
    m = re.search('(?i)\\bhow (many|much) ([a-z]+)', s)
    if m and m.group(1).lower() == 'many' and (m.group(2).lower() not in ('more', 'less', 'fewer', 'times')):
        return __import__('事實旁路').名行('物1', _單數(m.group(2).lower()), '可數 不可分')
    return __import__('事實旁路').名行('物1', 'dollar' if re.search('(?i)[$]|money|dollar', s) else 預設, '可分')

def _期段表(旁, s, var, eqs):
    鍵 = list(var)

    def 序(k):
        k2 = re.sub('^the ', '', k)
        if k2 in _期序:
            return _期序[k2]
        if k2.capitalize() in _月名:
            return _月名.index(k2.capitalize())
        return None
    if all((序(k) is not None for k in 鍵)):
        鍵 = sorted(鍵, key=序)
    名 = {var[k]: ('量', f'q{i + 1}') for i, k in enumerate(鍵)}
    值 = {}
    關 = []
    末 = f't{len(鍵)}'
    for e in eqs:
        r = 旁.關係行(e.lhs - e.rhs, 名, 末, '物1', 先=e.lhs if e.lhs in 名 else None)
        if r is None:
            return None
        if r[0] == '值':
            值[r[1]] = r[2]
        else:
            關.append(r[1])
    行 = ['# 來源：A1三十六 期間鏈合計（樣板旁路，求解前吐表）', '# 期段鏈：每期一個時點、一筆移轉進帳；所求合計＝帳末 − 帳起', '名 人1 = 帳主 ; 人', _物行(s)]
    行 += [f"量 q{i + 1} = {(旁.字(值[f'q{i + 1}']) if f'q{i + 1}' in 值 else '?')} ; {k}" for i, k in enumerate(鍵)]
    行 += [f't{i + 1} 移轉(外 -> 人1, 物1, q{i + 1})   # {k}' for i, k in enumerate(鍵)]
    行 += 關 + [f'問 人1.物1@{末} - 人1.物1@t0']
    return '\n'.join(行) + '\n'

def _軸表(旁, A, 目, 額外, tq, b):
    sp = A.sp
    時們 = A.__dict__.get('eq時', [])
    當 = A.__dict__.get('當時') if 額外 and __import__('os').environ.get('時間段量差', '1') != '0' else None
    if not A.齡 or (額外 and 當 is None) or len(時們) != len(A.eqs) - (1 if 當 else 0):
        return None
    偏 = sorted({Fraction(0), Fraction(tq)} | {Fraction(t) for t in 時們})
    號 = {t: f't{i}' for i, t in enumerate(偏)}
    人們 = list(A.var)
    碼 = {p: f'人{i + 1}' for i, p in enumerate(人們)}
    C = {p: sp.Symbol(f'C_{i}') for i, p in enumerate(人們)}
    名 = {C[p]: ('格', 碼[p], '年齡') for p in 人們}
    行 = ['# 來源：A1三十六 時間軸量（樣板旁路，求解前吐表）', '# 每個時間偏移一個時點；相鄰時點 經過(Δ, 年齡)（每人同加）']
    行 += [f'名 {碼[p]} = {p} ; 人' for p in 人們] + ['名 年齡 = age ; 屬性 可數 不可分']
    事 = [(i, 0, f"{號[偏[i]]} 經過({旁.字(偏[i] - 偏[i - 1])}, 年齡)   # {('+' if 偏[i] >= 0 else '')}{偏[i]} 年") for i in range(1, len(偏))]
    for e, tc in zip(A.eqs, 時們):
        tc = Fraction(tc)
        換 = {A.var[p]: C[p] - _R(tc) for p in 人們}
        左 = next((C[p] for p in 人們 if A.var[p] in e.lhs.free_symbols), None)
        r = 旁.關係行((e.lhs - e.rhs).subs(換, simultaneous=True), 名, 號[tc], '年齡', 先=左)
        if r is None or r[0] != '行':
            return None
        事.append((偏.index(tc), 1, r[1]))
    問時 = 號[Fraction(tq)]
    if 當:
        a, n = 當
        if a not in 碼:
            return None
        問時 = f't{len(偏)}'
        行.append(f'量 d1 = ? ; 時間段＝量差（到 {a} 是 {旁.字(n)} 歲那時）')
        事.append((len(偏), 0, f'{問時} 經過(d1, 年齡)   # 時間段＝量差：when {a} is {旁.字(n)}'))
        事.append((len(偏), 1, f'{問時} 量({碼[a]}, 年齡, {旁.字(n)})'))
    行 += [x[2] for x in sorted(事, key=lambda x: (x[0], x[1]))]
    行.append(f'問 {碼[b]}.年齡@{問時}')
    return '\n'.join(行) + '\n'

def _週表(旁, s, n, p, sg, d1, d2, d, X):
    天 = [w.capitalize() for w in _週[d1:d2 + 1]]
    前, 後 = (天[:d - d1], 天[d - d1 + 1:])
    行 = ['# 來源：A1三十六 週日均高（樣板旁路，求解前吐表）', '# 平常日＝重複(天數, 移轉)；特別那天另一筆移轉＋比較', '名 人1 = 帳主 ; 人', 旁.名行('物1', _單數(X.lower()), '可數 不可分'), f'量 x1 = {旁.字(n)} ; 平常每天（daily average）']
    if 前:
        行.append(f"量 n1 = {len(前)} ; 平常日 {'、'.join(前)}（{天[0]}～{天[-1]} 列舉，去掉 {天[d - d1]}）")
    if 後:
        行.append(f"量 n2 = {len(後)} ; 平常日 {'、'.join(後)}")
    行 += [f"量 z1 = ? ; {天[d - d1]} 比平常{('多' if sg > 0 else '少')}的量", f'量 y1 = ? ; {天[d - d1]} 的量']
    t = 0
    if 前:
        t += 1
        行.append(f"t{t} 重複(n1, 移轉(外 -> 人1, 物1, x1))   # {'、'.join(前)}")
    t += 1
    行 += [f't{t} 移轉(外 -> 人1, 物1, y1)   # {天[d - d1]}', f't{t} 比較(z1, x1, 物1, 倍 {旁.字(p * 100)}%)', f"t{t} 比較({('y1, x1' if sg > 0 else 'x1, y1')}, 物1, 差 z1)"]
    if 後:
        t += 1
        行.append(f"t{t} 重複(n2, 移轉(外 -> 人1, 物1, x1))   # {'、'.join(後)}")
    行.append(f'問 人1.物1@t{t} - 人1.物1@t0')
    return '\n'.join(行) + '\n'

def 容量進位(q):
    if not _開('容量進位'):
        return None
    s = 正規(q)
    m = re.search(f'(?i)\\b(?:the capacity of (?:a|an|one|each) ([a-z]+) is |(?:each|one|a|an) ([a-z]+) (?:can )?(?:holds?|contains?) (?:up to )?){N} ([a-z]+)\\b', s)
    if not m:
        return None
    X, cap, U = (m.group(1) or m.group(2), _F(m.group(3)), m.group(4))
    if cap == 0:
        return None
    餘 = s[:m.start()] + ' ' + s[m.end():]
    if len(_數(餘)) != 1:
        return None
    mm = re.search(f'(?<![\\w.]){N} ([a-z]+)\\b', 餘)
    if not mm or not _同(mm.group(2), U):
        return None
    mq = re.search(f'(?i)\\bhow many ([a-z]+) (?:are|will be|would be|is) needed\\b[^?]*\\?$|\\bhow many ([a-z]+) (?:does|do|will|would) (?:it|they|he|she|the [a-z]+) need\\b[^?]*\\?$', s)
    Xq = mq.group(1) or mq.group(2) if mq else ''
    if not mq or not (_同(Xq, X) or Xq.lower() == X.lower() + 'es'):
        return None
    tot = _F(mm.group(1))
    v = Fraction(math.ceil(tot / cap))
    return _ok(v, [f'短句：每個 {X} 容量＝{cap} {U}', f'短句：總量＝{tot} {U}', f'所求：需要幾個 {X}＝ceil({tot}÷{cap})'], '【進位】')
_親 = '(?:mom|mother|dad|father|brother|sister|son|daughter|grandmother|grandfather|grandma|grandpa|aunt|uncle|cousin|wife|husband|friend)'
_P = f"(?:[A-Z][a-z]+'s {_親}|(?:[Hh]is|[Hh]er|[Tt]heir) {_親}(?: [A-Z][a-z]+)?|[A-Z][a-z]+|[Hh]e|[Ss]he|her|him)"
_非名 = {'When', 'In', 'How', 'What', 'The', 'If', 'His', 'Her', 'He', 'She', 'Their', 'They', 'Now', 'After', 'Before', 'Calculate', 'Currently', 'Today', 'Then', 'And', 'But', 'So', 'Find', 'Determine', 'Four', 'Two', 'Three', 'Five', 'Mr', 'Mrs', 'Ms', 'Dr'}
_同親 = {'mother': 'mom', 'dad': 'father', 'grandma': 'grandmother', 'grandpa': 'grandfather'}
_時RX = '(?:in (\\d+) years?|(\\d+) years? from now|(\\d+) years? ago|now|today|currently|right now|then)'
_現在 = ('is', 'are', 'owns', 'own', 'has', 'have')
_過去 = ('was', 'were', 'had', 'owned')
_將來 = ('will be', 'would be', 'is going to be', 'will have', 'will own')

def _時值(m):
    t = (m if isinstance(m, str) else m.group(0)).lower().strip().rstrip(',')
    mm = re.fullmatch('in (\\d+) years?|(\\d+) years? from now', t)
    if mm:
        return _F(mm.group(1) or mm.group(2))
    mm = re.fullmatch('(\\d+) years? ago', t)
    if mm:
        return -_F(mm.group(1))
    if t == 'then':
        return None
    return Fraction(0)

def _時態合(v, t):
    if t is None:
        return True
    v = v.lower()
    if v in _現在:
        return t == 0
    if v in _過去:
        return t < 0
    if v in _將來:
        return t > 0
    return False

class _軸:

    def __init__(self, 齡):
        self.sp = _sp()
        self.齡 = 齡
        self.var = {}
        self.eqs = []
        self.最近 = None
        self.主 = None
        self.用 = 0

    def 人(self, w, 主詞=False):
        w = w.strip()
        if w.lower() in ('he', 'she', 'him', 'her'):
            if 主詞:
                return self.主 or self.最近
            if self.最近 and self.最近 != getattr(self, '當主', None):
                return self.最近
            return getattr(self, '當主', None) or self.最近
        m = re.fullmatch(f'(?i:his|her|their) ({_親})(?: ([A-Z][a-z]+))?', w)
        if m:
            if m.group(2):
                return m.group(2)
            名 = getattr(self, '最近名', None)
            if not 名:
                return None
            return f"{名}'s {_同親.get(m.group(1).lower(), m.group(1).lower())}"
        m = re.fullmatch(f"([A-Z][a-z]+)'s ({_親})", w)
        if m:
            return f"{m.group(1)}'s {_同親.get(m.group(2).lower(), m.group(2).lower())}"
        if re.fullmatch('[A-Z][a-z]+', w) and w not in _非名:
            return w
        return None

    def 值(self, p, t):
        sp = self.sp
        if self.齡:
            if p not in self.var:
                self.var[p] = sp.Symbol('age_' + re.sub('\\W', '_', p))
            return self.var[p] + (t if not isinstance(t, Fraction) else _R(t))
        k = (p, t)
        if k not in self.var:
            self.var[k] = sp.Symbol(f"q_{re.sub('[^A-Za-z]', '_', p)}_{len(self.var)}")
        return self.var[k]

def _軸式(A, R, t, X):
    R = re.sub('(?i)^(?:only|just|currently|now) ', '', R.strip())
    單 = '(?: years?(?: old)?| years? of age)?' if A.齡 else f'(?: {X})?' if X else ''
    m = re.fullmatch(f'{N}{單}', R)
    if m:
        return (_R(_F(m.group(1))), 1)
    m = re.fullmatch(f'({_KX}) {N}{單}', R)
    if m and _K(m.group(1)) is not None:
        return (_R(_K(m.group(1)) * _F(m.group(2))), 1 + _K數(m.group(1)))
    m = re.fullmatch(f'{N} (?:years? )?(?:{X} )?(older|younger|more|fewer|less) (?:{X} )?than (.+)', R) if X else re.fullmatch(f'{N} (?:years? )?(older|younger|more|fewer|less) than (.+)', R)
    if m:
        r = _軸式(A, m.group(3), t, X) or _軸參(A, m.group(3), t)
        if not r:
            return None
        sg = 1 if m.group(2).lower() in ('older', 'more') else -1
        return (r[0] + sg * _R(_F(m.group(1))), r[1] + 1)
    m = re.fullmatch(f'({_KX}) as (?:old|many {X}|much) as (.+)', R) if X else re.fullmatch(f'({_KX}) as old as (.+)', R)
    if m and _K(m.group(1)) is not None:
        r = _軸參(A, m.group(2), t)
        if not r:
            return None
        return (_R(_K(m.group(1))) * r[0], r[1] + _K數(m.group(1)))
    m = re.fullmatch('the same age as (.+)', R)
    if m and A.齡:
        return _軸參(A, m.group(1), t)
    m = re.fullmatch(f"({_KX})(?: of)? (?:the age of (.+)|(.+)'s age)", R)
    if m and A.齡 and (_K(m.group(1)) is not None):
        r = _軸參(A, m.group(2) or m.group(3), t)
        if not r:
            return None
        return (_R(_K(m.group(1))) * r[0], r[1] + _K數(m.group(1)))
    return None

def _軸參(A, R, t):
    R = R.strip()
    R = re.sub('^the number (?:of [a-z]+ )?(?:that )?', '', R)
    m = re.fullmatch(f'({_P})(?: (is|was|will be|is going to be|had|has|owns|owned|will have|does|did))?(?: ({_時RX}))?', R)
    if not m:
        return None
    p = A.人(m.group(1))
    if not p:
        return None
    tt, 用 = (t, 0)
    if m.group(3):
        mt = re.fullmatch(_時RX, m.group(3))
        v = _時值(mt)
        if v is not None:
            if m.group(2) and (not _時態合(m.group(2), v)):
                return None
            tt = v
            用 = 1 if v != 0 else 0
    elif m.group(2) and m.group(2) not in ('does', 'did') and (not isinstance(t, Fraction)):
        pass
    return (A.值(p, tt), 用)

def _軸子句(A, c, X):
    c = c.strip().rstrip('.').strip()
    c = re.sub('(?i)^(?:and|if|so|then)\\s+', '', c)
    t0 = None
    m = re.match(f'(?i)^({_時RX}),?\\s+', c)
    if m:
        t0 = _時值(m)
        A.用 += 1 if t0 else 0
        c = c[m.end():]
    m = re.fullmatch(f'({_P}) (is|was|will be|would be|is going to be|owns|has|had|will have|owned)(?: currently| now)? (.+)', c)
    if not m:
        return False
    p = A.人(m.group(1), 主詞=True)
    if not p:
        return False
    動, R = (m.group(2), m.group(3))
    A.當主 = p
    if A.齡 and 動 in ('owns', 'has', 'had', 'will have', 'owned'):
        return False
    if not A.齡 and 動 not in ('owns', 'has', 'had', 'will have', 'owned'):
        return False
    候 = []
    ms = re.search(f'\\s({_時RX})$', R)
    if ms and t0 is None:
        v = _時值(re.fullmatch(_時RX, ms.group(1)))
        前 = R[:ms.start()]
        候.append((R, None))
        if v is not None and _時態合(動, v):
            候.append((前, v))
    else:
        候.append((R, t0))
    for RR, tc in 候:
        if tc is None:
            if 動 in _現在 or re.search('(?i)\\bcurrently\\b', c):
                tc = Fraction(0)
            else:
                continue
        if not _時態合(動, tc):
            continue
        存 = (list(A.eqs), A.用)
        r = _軸式(A, RR, tc, X)
        if not r:
            A.eqs, A.用 = 存
            continue
        A.eqs.append(A.sp.Eq(A.值(p, tc), r[0]))
        A.__dict__.setdefault('eq時', []).append(tc)
        A.用 += r[1] + (1 if RR is not R and tc != 0 else 0)
        A.最近 = p
        if "'" not in p:
            A.最近名 = p
        if A.主 is None:
            A.主 = p
        return True
    return False

def 時間軸量(q):
    if not _開('時間軸量'):
        return None
    if not re.search('(?i)\\b(?:old|age|owns|has|had)\\b', q):
        return None
    s = 正規(q)
    s = re.sub('(?i)\\bas old as (he|she) is\\b', 'as old as \\1', s)
    齡 = bool(re.search('(?i)\\b(?:old|age)\\b', s))
    X = None
    if not 齡:
        mx = re.search('(?i)\\b(?:owns|has|had) \\d+ (?:fewer |more )?([a-z]+)\\b', s)
        if not mx:
            return None
        X = mx.group(1)
        if X in ('years', 'times', 'more', 'fewer'):
            return None
    句 = _句(s)
    if len(句) < 2:
        return None
    A = _軸(齡)
    問 = 句[-1]
    事 = 句[:-1]
    mc = re.fullmatch('(?i)if (.+?), ((?:how|what|calculate|find|determine)\\b.+)', 問)
    if mc:
        事 = 事 + [mc.group(1)]
        問 = mc.group(2)
    for st in 事:
        子們 = re.split(',? while |, and (?=[A-Z])', st.rstrip('.'))
        for 子 in 子們:
            if not _軸子句(A, 子, X):
                return None
    問 = 問.strip()
    tq = Fraction(0)
    額外 = []
    mq0 = re.match('(?i)^(?:currently|now|today),?\\s+', 問)
    if mq0:
        問 = 問[mq0.end():]
    τ = None
    if 齡:
        m = re.fullmatch(f'(?i:how old) (?:is|will) ({_P})(?: (?:be|is going to be|going to be))? when ({_P}) (?:is|turns|will be) {N}(?: years?(?: old)?)?\\?', 問) or re.fullmatch(f'(?i:how old) is ({_P}) going to be when ({_P}) (?:is|turns|will be) {N}(?: years?(?: old)?)?\\?', 問)
        mw = re.fullmatch(f'(?i:when) ({_P}) (?:is|turns|will be) {N}(?: years?(?: old)?)?, how old will ({_P}) be\\?', 問)
        if m or mw:
            if m:
                b, a, n = (m.group(1), m.group(2), m.group(3))
            else:
                a, n, b = (mw.group(1), mw.group(2), mw.group(3))
            a2, b2 = (A.人(a), A.人(b))
            if not a2 or not b2 or a2 not in A.var or (b2 not in A.var):
                return None
            τ = A.sp.Symbol('tau')
            A.當時 = (a2, _F(n))
            A.eqs.append(A.sp.Eq(A.var[a2] + τ, _R(_F(n))))
            A.用 += 1
            目 = A.var[b2] + τ
            額外 = [τ]
        else:
            m = re.fullmatch(f'(?i:how old) (?:is|was|will) ({_P})(?: be)?(?: ({_時RX}))?(?: now| currently| today)?\\?', 問) or re.fullmatch(f'(?i:how many years old) (?:is|was|will) ({_P})(?: be)?(?: ({_時RX}))?\\?', 問) or re.fullmatch(f"(?i:what is) ({_P})'s age(?: ({_時RX}))?\\?", 問)
            if not m:
                return None
            b = A.人(m.group(1))
            if m.group(2):
                tq = _時值(re.fullmatch(_時RX, m.group(2))) or Fraction(0)
                A.用 += 1 if tq != 0 else 0
            if not b or b not in A.var:
                return None
            目 = A.值(b, tq)
    else:
        m = re.fullmatch(f'(?i:(?:calculate|find|determine) the (?:total )?number of {X} |how many {X} (?:will|does|did) )({_P}) (?:will have|have|has|had|own|owns)(?: ({_時RX}))?\\??\\.?', 問)
        if not m:
            return None
        b = A.人(m.group(1), 主詞=True)
        if m.group(2):
            tq = _時值(re.fullmatch(_時RX, m.group(2))) or Fraction(0)
            A.用 += 1 if tq != 0 else 0
        if not b:
            return None
        if (b, tq) not in A.var:
            return None
        目 = A.var[b, tq]
    if A.用 != len(_數(s)):
        return None
    _旁(q, 'A1三十六:時間軸量', lambda 旁: _軸表(旁, A, 目, 額外, tq, b))
    v = _解一(A.eqs, 目, list(A.var.values()) + 額外)
    if v is None or v <= 0 or v.denominator != 1:
        return None
    式 = '；'.join((str(e).replace('Eq(', '').replace(')', '').replace(', ', ' = ') for e in A.eqs))
    頭 = '時間點：現在＝0，In N years＝+N，N years ago＝−N；' + ('age(人,t)＝age(人,0)+t（每人同加）' if 齡 else f'量(人,t) 每個時間點一個變數（{X}）')
    return _ok(v, [頭, f'等式：{式}', f'所求：{目}'])
_月 = '(?:January|February|March|April|May|June|July|August|September|October|November|December)'
_點 = f'(?:(?:mid|early|late)-{_月}|the (?:beginning|middle|end) of {_月}|{_月})'

def 時點屬性(q):
    if not _開('時點屬性'):
        return None
    s = 正規(q)
    if len(re.findall(_點, s)) < 3:
        return None
    sp = _sp()
    句 = _句(s)
    問 = 句[-1]
    事 = 句[:-1]
    mc = re.fullmatch('(?i)if (.+?), (how .+)', 問)
    if mc:
        事 = 事 + [mc.group(1)]
        問 = mc.group(2)
    var, eqs, 用 = ({}, [], 0)
    主 = [None]

    def v(t):
        t = t.lower()
        if t not in var:
            var[t] = sp.Symbol('x' + str(len(var)))
        return var[t]
    for st in 事:
        st = st.rstrip('.')
        m = re.fullmatch(f'(?i:in|by|at) ({_點}), the ([a-z]+(?: of a [a-z]+)?)(?: in [A-Z][a-z]+)? is measured', st)
        if m:
            v(m.group(1))
            主[0] = m.group(2).split()[-1]
            continue
        m = re.fullmatch(f'(?i:in|by|at) ({_點}), the ([a-z]+) is (?:{N} ([a-z]+) ([a-z]+er)|({_KX}) ([a-z]+er)) than (?:in |at |it was in )?({_點})', st)
        if m and 主[0] and (m.group(2) == 主[0]):
            if m.group(3) and m.group(4) == 'times':
                k = _F(m.group(3))
                eqs.append(sp.Eq(v(m.group(1)), _R(k) * v(m.group(8))))
                用 += 1
            elif m.group(3):
                eqs.append(sp.Eq(v(m.group(1)), v(m.group(8)) + _R(_F(m.group(3)))))
                用 += 1
            else:
                k = _K(m.group(6))
                if k is None:
                    return None
                eqs.append(sp.Eq(v(m.group(1)), _R(k) * v(m.group(8))))
                用 += _K數(m.group(6))
            continue
        m = re.fullmatch(f'the ([a-z]+) is {N} ([a-z]+) ([a-z]+) (?:in|by|at) ({_點})', st)
        if m and m.group(1) == 主[0]:
            eqs.append(sp.Eq(v(m.group(5)), _R(_F(m.group(2)))))
            用 += 1
            continue
        return None
    m = re.fullmatch(f'(?i:how many) ([a-z]+) ([a-z]+) (?:was|is|will be) the ([a-z]+) (?:in|by|at) ({_點})\\?', 問)
    if not m or m.group(3) != 主[0] or m.group(4).lower() not in var:
        return None
    if 用 != len(_數(s)):
        return None
    r = _解一(eqs, var[m.group(4).lower()], list(var.values()))
    if r is None or r <= 0:
        return None
    return _ok(r, [f'短句：{主[0]} 在各時點的量 x(時點)', '等式：' + '；'.join((str(e) for e in eqs)), f'所求：x({m.group(4)})'])
_加 = '(?:joined|arrived|came|purchased|bought|received|found|got|added|picked|baked|made)'
_減 = '(?:ate|gave|sold|lost|used|donated|dropped|took|gave away|threw away|broke)'

def 時序帳(q):
    if not _開('時序帳'):
        return None
    s = 正規(q)
    sp = _sp()
    句 = _句(s)
    if len(句) < 2:
        return None
    問 = 句[-1]
    事 = 句[:-1]
    mc = re.fullmatch('(?i)if (.+?), ((?:how|what)\\b.+)', 問)
    if mc:
        事 = 事 + [mc.group(1)]
        問 = mc.group(2)
    x = sp.Symbol('x')
    帳 = [x]
    起已定 = []
    eqs, 用 = ([], 0)
    上筆 = [None]
    給 = {}
    換 = {}
    完成 = [None]
    主詞們 = set()
    事件們 = []
    帳句, 帳長, 帳主 = ([], [0, '', None], set())
    for st in 事:
        st = st.rstrip('.').strip()
        st = re.sub('(?i)^' + _規語.編譯('時序·全', 位置='時序.A1三十六.時序帳句首') + ',?\\s+', '', st)
        st = re.sub(f'(?i)^(?:after|after another|in) {N} (?:minutes?|hours?|days?|weeks?),\\s*', lambda m: '\x01', st)
        if st.startswith('\x01'):
            用 += 1
            st = st[1:]
        mt = re.search(f'(?i)\\s+after another {N} (?:minutes?|hours?|days?)$', st)
        if mt:
            用 += 1
            st = st[:mt.start()]
        st = re.sub('(?i)^(?:last year|this year|today|yesterday|at first),\\s*', '', st)
        st = re.sub('(?i)^(?:the following year|the next year|this morning|after that|in (?:her|his|their) final year),?\\s*', '', st)
        st = re.sub('^(He|She|They) then ', '\\1 ', st)
        子們 = re.split(',? and (?=(?:ate|gave|sold|lost|used|donated|arrived|joined|came|bought|purchased|each one|each)\\b)|,? and (?=(?:he|she|they) [a-z]+ \\d)|,? while |,? but ', st)
        主詞 = None
        人數 = 1
        for i, 子 in enumerate(子們):
            if len(事件們) > 帳長[0]:
                帳句.append(帳長[1])
                帳主.add(帳長[2] or '')
            帳長[0] = len(事件們)
            子 = 子.strip()
            ms = re.match(f'^((?:[Hh]er|[Hh]is|[Tt]heir) (?:(\\d+) )?(?:other |first |second )?([a-z]+)(?: [A-Z][a-z]+)?|[A-Z][a-z]+|[Ss]he|[Hh]e|[Tt]hey|[Ii]t|(?:[Tt]he|[Aa]) (?:[a-z]+ )?[a-z]+?)\\s+(?=(?:prepared|ate|gave|has|had|have|is|was|purchased|bought|arrived|sold|joined|received|got|bakes|baked|made|makes|forgot|lost|started|asked)\\b)', 子) if i == 0 or re.match('(?:he|she|they) ', 子) else None
            if ms and (not re.match('(?i)^(?:there|the total|each|only)\\b', 子)):
                主詞 = ms.group(1)
                人數 = int(ms.group(2)) if ms.group(2) else 1
                if ms.group(2):
                    用 += 1
                主詞們.add(主詞.lower())
                子 = 子[ms.end():]
            帳長[1], 帳長[2] = (子, 主詞)
            m = re.fullmatch(f'(?i)(?:has|have) {N} ([a-z]+)(?: of [a-z]+)? left', 子)
            if m and 事件們:
                事件們.append(('末', _R(_F(m.group(1)))))
                用 += 1
                continue
            m = re.fullmatch(f'(?i)(?:started (?:the day|the week|out) with|began with) {N} ([a-z]+)', 子)
            if m and (not 事件們):
                事件們.append(('起', _R(_F(m.group(1)))))
                用 += 1
                continue
            m = re.fullmatch(f'(?i)gave (?:him|her|them) ({_KX}) that amount(?: of [a-z]+)?', 子)
            if m and 事件們 and (_K(m.group(1)) is not None):
                事件們.append(('乘', _R(1 + _K(m.group(1)))))
                用 += _K數(m.group(1))
                continue
            m = re.fullmatch(f"(?i)(?:asked if (?:he|she|they) could have|took|gave away) ({_KX}) of (?:[A-Z][a-z]+'s|his|her|their|the remaining|the) ?([a-z]+)?", 子)
            if m and 事件們 and (_K(m.group(1)) is not None) and (_K(m.group(1)) < 1):
                事件們.append(('乘', _R(1 - _K(m.group(1)))))
                用 += _K數(m.group(1))
                continue
            m = re.fullmatch('(?i)(?:gave|gives) (?:a|an|1) ([a-z]+) to (?:his|her|their) [a-z]+', 子)
            if m and 事件們:
                事件們.append(('減', _R(1)))
                用 += 1 if re.search('\\b1\\b', 子) else 0
                continue
            m = re.fullmatch('(?i)bought some (?:[a-z]+ of )?([a-z]+)', 子)
            if m and (not 事件們):
                事件們.append(('起', None))
                continue
            m = re.fullmatch(f'(?i)there (?:were|are|was) {N} ([a-z]+)(?: [a-z ]+?)?(?: at the (?:beginning|start)(?: of the [a-z]+)?)?', 子)
            if m and (not 事件們):
                事件們.append(('起', _R(_F(m.group(1)))))
                用 += 1
                continue
            m = re.fullmatch(f'(?i)(?:has|had) {N} boxes of ([a-z]+) with {N} \\2 in each box', 子)
            if m and (not 事件們):
                事件們.append(('起', _R(_F(m.group(1)) * _F(m.group(3)))))
                用 += 2
                continue
            m = re.fullmatch(f'(?i)(?:has|have|had) {N} ([a-z]+)(?: (?:on|in) the [a-z]+| in (?:her|his|their) (?:\\d+(?:th|st|nd|rd)-grade )?[a-z]+)?', 子)
            if m and (not 事件們):
                事件們.append(('起', _R(_F(m.group(1)))))
                用 += len(_數(子))
                continue
            m = re.fullmatch('(?i)(?:prepared|baked|made|is baking|bought|cooked) ([a-z]+)(?: for [a-z ]+)?', 子)
            if m and (not 事件們):
                事件們.append(('起', None))
                continue
            m = re.fullmatch('(?i)has invited (\\d+) ([a-z]+)', 子)
            if m:
                人數 = int(m.group(1))
                用 += 1
                continue
            m = re.fullmatch('(?i)each(?: one| 1)? will want (\\d+) ([a-z]+)(?: of [a-z]+)?', 子)
            if m:
                事件們.append(('減', _R(_F(m.group(1)) * 人數)))
                用 += 2 if re.match('(?i)each 1\\b', 子) else 1
                continue
            m = re.fullmatch(f'(?i)(?:only )?{N} more (?:are|were) (?:still )?(?:in|on) the [a-z]+', 子)
            if m:
                事件們.append(('加', _R(_F(m.group(1)))))
                用 += 1
                continue
            m = re.fullmatch(f'(?i){N} more ([a-z]+) (?:joined|joins|join|arrived|arrive|came|come)(?: the [a-z]+)?', 子)
            if m:
                事件們.append(('加', _R(_F(m.group(1)))))
                上筆[0] = _R(_F(m.group(1)))
                用 += 1
                continue
            m = re.fullmatch('(?i)(?:the total number of [a-z]+|the number of [a-z]+|it) (doubled|tripled)', 子)
            if m:
                事件們.append(('乘', _R(2 if m.group(1).lower() == 'doubled' else 3)))
                continue
            m = re.fullmatch('(?i)arrived|came(?: over)?|came home|forgot to [a-z ]+', 子)
            if m:
                continue
            m = re.fullmatch(f'(?i){N} ([a-z]+) left(?: the [a-z]+)?', 子)
            if m and 事件們:
                事件們.append(('減', _R(_F(m.group(1)))))
                用 += 1
                continue
            m = re.fullmatch(f'(?i)({_KX}) of (?:his|her|their|the) ([a-z]+) (?:died|left|ran away|escaped)(?: [a-z ]+)?', 子)
            if m and 事件們 and (_K(m.group(1)) is not None) and (_K(m.group(1)) < 1):
                事件們.append(('乘', _R(1 - _K(m.group(1)))))
                用 += _K數(m.group(1))
                continue
            m = re.fullmatch(f'(?i)(?:purchased|bought|received|got|added) {N} (?:new )?([a-z]+)', 子)
            if m:
                事件們.append(('加', _R(_F(m.group(1)))))
                上筆[0] = _R(_F(m.group(1)))
                用 += 1
                continue
            m = re.fullmatch(f'(?i)(?:purchased|bought|received|got|added) ({_KX}) as many(?: [a-z]+)?', 子)
            if m and 上筆[0] is not None and (_K(m.group(1)) is not None):
                事件們.append(('加', _R(_K(m.group(1))) * 上筆[0]))
                用 += _K數(m.group(1))
                continue
            m = re.fullmatch(f'(?i)(?:the [a-z ]+ )?(?:had|has) {N} ([a-z]+) before (?:it|he|she|they) (?:purchased|bought|received|got) (?:new )?\\2 last year', 子)
            if m:
                事件們.insert(0, ('起', _R(_F(m.group(1)))))
                用 += 1
                continue
            m = re.fullmatch(f'(?i)(?:has |had )?(?:ate|eats|sold|sells|lost|used|eat|eats) {N} ([a-z]+)(?: from the [a-z]+| each| herself| himself| themselves)*', 子)
            if m:
                k = 人數 if re.search('\\beach\\b', 子) else 1
                事件們.append(('減', _R(_F(m.group(1)) * k)))
                用 += 1
                continue
            m = re.fullmatch(f'(?i)(?:gave|gives) {N} ([a-z]+) to ((?:her|his|their) [a-z]+|[A-Z][a-z]+)', 子)
            if m:
                k = m.group(3).lower()
                if k in 給:
                    eqs.append(sp.Eq(給[k], _R(_F(m.group(1)))))
                else:
                    給[k] = _R(_F(m.group(1)))
                    事件們.append(('減', 給[k]))
                用 += 1
                continue
            m = re.fullmatch(f'(?i)gave ([A-Z][a-z]+) {N} more ([a-z]+) than (?:he|she|they) gave to ([A-Z][a-z]+)', 子)
            if m:
                a, b = (m.group(1).lower(), m.group(4).lower())
                for w in (a, b):
                    if w not in 給:
                        給[w] = sp.Symbol('g_' + w)
                        事件們.append(('減', 給[w]))
                eqs.append(sp.Eq(給[a], 給[b] + _R(_F(m.group(2)))))
                用 += 1
                continue
            m = re.fullmatch(f'(?i)each ([a-z]+) makes {N} ([a-z]+)', 子)
            if m:
                換[_單數(m.group(1))] = _R(_F(m.group(2)))
                帳句.append(子)
                用 += 1
                continue
            m = re.fullmatch(f'(?i)(?:bakes|makes|baked|made) {N} ([a-z]+)', 子)
            if m and _單數(m.group(2)) in 換:
                事件們.append(('加', _R(_F(m.group(1))) * 換[_單數(m.group(2))]))
                用 += 1
                continue
            m = re.fullmatch(f'(?i)there (?:were|are|was) {N} ([a-z]+) left', 子)
            if m:
                事件們.append(('末', _R(_F(m.group(1)))))
                用 += 1
                continue
            m = re.fullmatch(f'(?i)at the end of the [a-z]+ only {N} [a-z]+ finished(?: the [a-z]+)?', 子) or re.fullmatch(f'(?i)only {N} [a-z]+ finished(?: the [a-z]+)? at the end(?: of the [a-z]+)?', 子)
            if m:
                完成[0] = _R(_F(m.group(1)))
                用 += 1
                continue
            a38 = _時序帳補38(子, 事件們, 上筆)
            if a38 is not None:
                事件們.extend(a38[0])
                用 += a38[1]
                continue
            return None
    if not 事件們:
        return None
    if len(事件們) > 帳長[0]:
        帳句.append(帳長[1])
        帳主.add(帳長[2] or '')
    mi = re.search('(?i),? if (?:she|he|they) (?:eats|eat|uses|use|gives away) (\\d+)(?: [a-z]+)?(?: herself| himself| themselves)?\\?$', 問)
    if mi:
        事件們.append(('減', _R(_F(mi.group(1)))))
        用 += 1
        問 = 問[:mi.start()] + '?'
    try:
        import 英文樣板_A1四十三 as A43
        if A43.帳物核(問, 帳句, 換) or A43.帳人(問, 帳主, 帳句):
            return None
    except ImportError:
        pass
    if 用 != len(_數(s)):
        return None
    cur = x
    起 = False
    末們 = []
    for i, (k, val) in enumerate(事件們):
        if k == '起':
            if i != 0:
                return None
            起 = True
            if val is not None:
                eqs.append(sp.Eq(x, val))
        elif k == '加':
            cur = cur + val
        elif k == '減':
            cur = cur - val
        elif k == '乘':
            cur = cur * val
        elif k == '末':
            末們.append(cur)
            eqs.append(sp.Eq(cur, val))
    if 末們 and len(末們) != 1:
        return None
    問 = 問.strip()
    if re.fullmatch('(?i)how many [a-z]+ (?:did|does) (?:she|he|they|[A-Z][a-z]+) (?:prepare|bake|make|cook|buy|have at first|start with)(?: in the first place| at first| initially)?\\?', 問):
        目 = x
    elif re.fullmatch("(?i)(?:what's|what is) the total number of [a-z]+ who dropped (?:out )?before finishing(?: the [a-z]+)?\\?", 問) and 完成[0] is not None:
        目 = cur - 完成[0]
    elif 完成[0] is None and (not 末們) and (re.fullmatch('(?i)how many (?:more )?[a-z]+ (?:are|is|will be|were) (?:left|remaining|in the [a-z]+ now|left over)(?: to be [a-z]+| over| at the end)*\\?', 問) or re.fullmatch('(?i)how many [a-z]+ (?:does|do|will) (?:she|he|they|[A-Z][a-z]+) have left\\?', 問) or re.fullmatch('(?i)how many [a-z]+ did (?:she|he|they|[A-Z][a-z]+) have in (?:her|his|their) [a-z]+ at the end of (?:her|his|their) [a-z]+ year\\?', 問) or re.fullmatch('(?i)how many [a-z]+ did (?:she|he|they|[A-Z][a-z]+) end up with\\?', 問)):
        目 = cur
    elif _問補38(問, 末們, 完成[0]) is not None:
        目 = x if _問補38(問, 末們, 完成[0]) == '起' else cur
    else:
        return None
    syms = [x] + [w for w in 給.values() if isinstance(w, sp.Symbol)]
    if not any((e.has(x) for e in eqs)):
        if 目 is x:
            return None
        eqs.append(sp.Eq(x, 0))
    r = _解一(eqs, 目, syms)
    if r is None or r < 0 or r.denominator != 1:
        return None
    步 = []
    for k, val in 事件們:
        步.append({'起': '起點', '加': '+', '減': '−', '乘': '×', '末': '剩＝'}[k] + ('x' if val is None else str(val)))
    return _ok(r, ['短句：依句序（before 改序）入帳 ' + ' '.join(步), '等式：' + '；'.join((str(e) for e in eqs)), f'所求：{目}'])

def _時序帳補38(子, 事件們, 上筆):
    try:
        import 英文樣板_A1三十八 as A38
        return A38.時序帳補(子, 事件們, 上筆)
    except ImportError:
        return None

def _問補38(問, 末們, 完成):
    try:
        import 英文樣板_A1三十八 as A38
        return A38.時序帳問補(問, 末們, 完成)
    except ImportError:
        return None

def _剩餘鏈補38(s, mh, mr):
    try:
        import 英文樣板_A1三十八 as A38
        return A38.剩餘鏈分項補(s, mh, mr)
    except ImportError:
        return None

def _期間補38(st, v, var, eqs, 上):
    try:
        import 英文樣板_A1三十八 as A38
        return A38.期間補(st, v, var, eqs, 上)
    except ImportError:
        return None

def _期間問補38(問, var):
    try:
        import 英文樣板_A1三十八 as A38
        return A38.期間問補(問, var)
    except ImportError:
        return False

def _單數(w):
    return A35._單數(w)

def 剩餘鏈分項(q):
    if not _開('剩餘鏈分項'):
        return None
    剩餘鏈分項.拒因 = ''
    s = 正規(q)
    mh = re.search('(?i)\\bhaving (\\d+) employees\\b|\\bhas (\\d+) employees\\b', s)
    mr = re.search(f'(?i)\\bmakes a revenue of \\${N} a (month|year|week)\\b, (?:paying|spending) (.+?)\\.', s)
    if not mh or not mr:
        return None
    項 = re.split(', and |, ', mr.group(3))
    R = _F(mr.group(1))
    鏈 = []
    for i, x in enumerate(項):
        m = re.fullmatch(f'{N}% (?:(of the remaining(?: amount)?) )?(?:in|on) ([a-z ]+)', x.strip())
        if not m or (i > 0) != bool(m.group(2)):
            return _剩餘鏈補38(s, mh, mr)
        鏈.append((_F(m.group(1)) / 100, m.group(3)))
    if len(鏈) < 2 or not re.search('wages?$', 鏈[-1][1]):
        return _剩餘鏈補38(s, mh, mr)
    if not re.search('(?i)\\beach employee receives the same wage\\b.*\\bamount of money each employee is paid\\b', s):
        return _剩餘鏈補38(s, mh, mr)
    if len(_數(s)) != 2 + len(鏈):
        return None
    人 = _F(mh.group(1) or mh.group(2))
    if 人 == 0:
        剩餘鏈分項.拒因 = '人數為 0，不能平分'
        return None
    rem = R
    for p, _ in 鏈[:-1]:
        rem = rem * (1 - p)
    v = rem * 鏈[-1][0] / 人
    if (v * 100).denominator != 1:
        return None
    return _ok(v, [f'短句：收入 R＝{R}', '短句：依序扣 ' + '、'.join((f'{p}×剩下（{a}）' for p, a in 鏈)), f'所求：wages＝{鏈[-1][0]}×剩下 ÷ 人數 {mh.group(1) or mh.group(2)}'])

def 子集生產(q):
    if not _開('子集生產'):
        return None
    s = 正規(q)
    m = re.search(f'(?i)\\bhad {N} ([a-z]+)\\b.*?\\b({_KX}) of them are ([a-z]+), and ({_KX}) of the \\4s? (?:gives?|gave) birth to {N} ([a-z]+) each\\b', s)
    if not m:
        return None
    k1, k2 = (_K(m.group(3)), _K(m.group(5)))
    if k1 is None or k2 is None or k1 >= 1 or (k2 >= 1):
        return None
    v = _F(m.group(1)) * k1 * k2 * _F(m.group(6))
    用 = 2 + _K數(m.group(3)) + _K數(m.group(5))
    Y = m.group(7)
    md = re.search(f'(?i)\\b(?:remains with|is left with|has left) after (?:donating|giving away|selling) {N} {Y} ', s + ' ')
    mq = re.search(f'(?i)\\b(?:total number of|how many) {Y}\\b', s)
    if not mq:
        return None
    if md:
        v -= _F(md.group(1))
        用 += 1
    if 用 != len(_數(s)) or v < 0 or v.denominator != 1:
        return None
    return _ok(v, [f'短句：{m.group(2)}＝{m.group(1)}', f'短句：{m.group(4)}＝{k1}×{m.group(2)}', f'短句：生 {Y} 的＝{k2}×{m.group(4)}，每隻 {m.group(6)}'] + ([f'短句：送出 {md.group(1)}'] if md else []))

def 失敗其餘賣(q):
    if not _開('失敗其餘賣'):
        return None
    s = 正規(q)
    m = re.search(f'(?i)\\bhas {N} ([a-z]+) of {N} ([a-z]+) each\\. {N}% of them fail to become ([a-z]+), but the rest (?:become|do)(?: [a-z]+)?\\. (?:He|She|They) sells? the \\6 for \\${N} each\\. How much money does (?:he|she|they) make\\?$', s)
    if not m:
        return None
    if len(_數(s)) != 4:
        return None
    n = _F(m.group(1)) * _F(m.group(3))
    v = n * (1 - _F(m.group(5)) / 100) * _F(m.group(7))
    return _ok(v, [f'短句：{m.group(4)}＝{m.group(1)}×{m.group(3)}＝{n}', f'短句：成 {m.group(6)}＝其餘＝(1−{m.group(5)}%)×{n}', f'所求：錢＝成數×{m.group(7)}'])

def 關係平均(q):
    if not _開('關係平均'):
        return None
    s = 正規(q)
    sp = _sp()
    句 = _句(s)
    問 = 句[-1]
    mq = re.fullmatch("(?i)if ([A-Z][a-z]+) (bought|has|had|collected|caught|picked|made) (\\d+) ([a-z]+), (?:what's|what is) the average number of \\4 the (2|3|4) \\2\\?", 問)
    if not mq:
        return None
    V, X = (mq.group(2), mq.group(4))
    var = {}

    def v(n):
        if n not in var:
            var[n] = sp.Symbol('n_' + n)
        return var[n]
    eqs = [sp.Eq(v(mq.group(1)), _R(_F(mq.group(3))))]
    用 = 1
    for st in 句[1:-1]:
        for 子 in re.split(', while |, and ', st.rstrip('.')):
            m = re.fullmatch(f'([A-Z][a-z]+) {V} ({_KX}) the number of {X} that ([A-Z][a-z]+) {V}', 子)
            if m and _K(m.group(2)) is not None:
                eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(2))) * v(m.group(3))))
                用 += _K數(m.group(2))
                continue
            m = re.fullmatch(f'([A-Z][a-z]+) {V} {N} (fewer|more|less) {X} than ([A-Z][a-z]+)', 子)
            if m:
                sg = 1 if m.group(3) == 'more' else -1
                eqs.append(sp.Eq(v(m.group(1)), v(m.group(4)) + sg * _R(_F(m.group(2)))))
                用 += 1
                continue
            return None
    k = int(mq.group(5))
    if len(var) != k or 用 + 1 != len(_數(s)):
        return None
    名們 = re.findall('\\b[A-Z][a-z]+\\b', 句[0])
    if not set(var) <= set(名們):
        return None
    r = _解一(eqs, sum(var.values()) / k, list(var.values()))
    if r is None or r <= 0:
        return None
    return _ok(r, ['等式：' + '；'.join((str(e) for e in eqs)), f'所求：平均＝Σ÷{k}'])

def 關係鏈問一(q):
    if not _開('關係鏈問一'):
        return None
    s = 正規(q)
    sp = _sp()
    句 = _句(s)
    mq = re.fullmatch('(?i)if ([A-Z][a-z]+) ([a-z]+) (\\d+) ([a-z]+), how many \\4 did ([A-Z][a-z]+) ([a-z]+)\\?', 句[-1])
    if not mq:
        return None
    V, X = (mq.group(2), mq.group(4))
    var = {}

    def v(n):
        if n not in var:
            var[n] = sp.Symbol('n_' + n)
        return var[n]
    eqs = [sp.Eq(v(mq.group(1)), _R(_F(mq.group(3))))]
    用 = 1
    for st in 句[:-1]:
        for 子 in re.split(', and |, while |, ', st.rstrip('.')):
            子 = re.sub(" in (?:their|the|his|her) [A-Za-z' ]+$", '', 子)
            m = re.fullmatch(f'([A-Z][a-z]+) {V} ({_KX}) as many {X} as ([A-Z][a-z]+)', 子) or re.fullmatch(f'([A-Z][a-z]+) {V} ({_KX}) the number of {X} that ([A-Z][a-z]+) {V}', 子)
            if m and _K(m.group(2)) is not None:
                eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(2))) * v(m.group(3))))
                用 += _K數(m.group(2))
                continue
            m = re.fullmatch(f'([A-Z][a-z]+) {V} {N} (more|fewer) {X} than ([A-Z][a-z]+)(?: did)?', 子)
            if m:
                sg = 1 if m.group(3) == 'more' else -1
                eqs.append(sp.Eq(v(m.group(1)), v(m.group(4)) + sg * _R(_F(m.group(2)))))
                用 += 1
                continue
            return None
    if mq.group(6) not in (V, {'read': 'read'}.get(V)) and (not (V.endswith('ed') and mq.group(6) == V[:-2])):
        return None
    if mq.group(5) not in var or 用 != len(_數(s)) or len(eqs) < 3:
        return None
    r = _解一(eqs, var[mq.group(5)], list(var.values()))
    if r is None or r <= 0 or r.denominator != 1:
        return None
    return _ok(r, ['等式：' + '；'.join((str(e) for e in eqs)), f'所求：{mq.group(5)}'])
_月名 = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
_期 = '(?:yesterday|today|tomorrow|in the (?:morning|afternoon|evening)|(?:in |on )?(?:' + '|'.join(_月名) + '))'

def 期間鏈合計(q):
    if not _開('期間鏈合計'):
        return None
    s = 正規(q)
    sp = _sp()
    句 = _句(s)
    var, eqs, 用 = ({}, [], 0)
    上 = [None]

    def v(p):
        p = re.sub('(?i)^(?:in|on) ', '', p).lower()
        if p not in var:
            var[p] = sp.Symbol('p' + str(len(var)))
        上[0] = p
        return var[p]
    動 = '(?:listened to|read|made|earned|ate|walked|ran|sold|saved|collected|picked|baked|wrote|spent|drank|swam|biked|drove)'
    動原 = '(?:listen to|read|make|earn|eat|walk|run|sell|save|collect|pick|bake|write|spend|drink|swim|bike|drive)'
    子們 = []
    for st in 句[:-1]:
        st = re.sub('(?i),? however,?', '', st.rstrip('.'))
        子們 += re.split(' and (?=\\d+ (?:more|fewer|less) )', st)
    if len(句) < 2:
        return None
    for st in 子們:
        m = re.fullmatch(f'(?:(?:[A-Z][a-z]+|[Hh]e|[Ss]he) {動} )?{N} (fewer|more|less) ([a-z]+ )?({_期}) than ({_期})', st)
        if m:
            sg = 1 if m.group(2) == 'more' else -1
            eqs.append(sp.Eq(v(m.group(4)), v(m.group(5)) + sg * _R(_F(m.group(1)))))
            用 += 1
            continue
        m = re.fullmatch(f'(?i:({_期}),? )?(?:[A-Z][a-z]+|[Hh]e|[Ss]he) {動} (\\$?){N}(?: [a-z]+)?(?: ({_期}))?', st)
        if m and bool(m.group(1)) != bool(m.group(4)):
            eqs.append(sp.Eq(v(m.group(1) or m.group(4)), _R(_F(m.group(3)))))
            用 += 1
            continue
        m = re.fullmatch(f'(?i:the next month),? (?:[A-Z][a-z]+|[Hh]e|[Ss]he) {動} ({_KX}) as much', st)
        if m and 上[0] in [x.lower() for x in _月名[:-1]] and (_K(m.group(1)) is not None):
            prev = 上[0]
            nxt = _月名[[x.lower() for x in _月名].index(prev) + 1]
            eqs.append(sp.Eq(v(nxt), _R(_K(m.group(1))) * var[prev]))
            用 += _K數(m.group(1))
            continue
        m = re.fullmatch(f'(?i:({_期}),? )(?:[A-Z][a-z]+|[Hh]e|[Ss]he) {動} \\$?{N} (less|more) than (?:in )?({_期})', st)
        if m:
            sg = 1 if m.group(3).lower() == 'more' else -1
            if re.sub('(?i)^(?:in|on) ', '', m.group(4)).lower() not in var:
                return None
            eqs.append(sp.Eq(v(m.group(1)), v(m.group(4)) + sg * _R(_F(m.group(2)))))
            用 += 1
            continue
        a38 = _期間補38(st, v, var, eqs, 上)
        if a38 is not None:
            用 += a38
            continue
        return None
    問 = 句[-1]
    m = re.fullmatch(f'(?i)how (?:many [a-z]+|much(?: money)?) (?:did|has|have) (?:[A-Z][a-z]+|he|she) (?:{動}|{動原}) in {N} days\\?', 問)
    if m:
        if int(_F(m.group(1))) != len(var):
            return None
        用 += 1
    elif not re.fullmatch(f'(?i)how much (?:money )?(?:has|did) (?:[A-Z][a-z]+|he|she) {動} (?:so far this year|in total|altogether)\\?', 問) and (not (re.fullmatch(f'(?i)how many [a-z]+ did (?:[A-Z][a-z]+|he|she) {動原}(?: in total| altogether)?\\?', 問) and all((k.startswith('the ') for k in var)))) and (not _期間問補38(問, var)):
        return None
    if 用 != len(_數(s)) or len(var) < 2:
        return None
    _旁(q, 'A1三十六:期間鏈合計', lambda 旁: _期段表(旁, s, var, eqs))
    r = _解一(eqs, sum(var.values()), list(var.values()))
    if r is None or r <= 0:
        return None
    return _ok(r, [f'短句：每個期間一個變數 {list(var)}', '等式：' + '；'.join((str(e) for e in eqs)), '所求：Σ 各期'])

def 留下平分(q):
    if not _開('留下平分'):
        return None
    s = 正規(q)
    m = re.fullmatch(f"([A-Z][a-z]+) (?:had|has) {N} ([a-z]+)\\. (?:He|She) kept {N} \\3 and (?:shared|divided|split) the rest (?:evenly |equally )?(?:among|between) (?:his|her) {N} ([a-z]+)\\. How many \\3 did each (?:{_單數('x')}|[a-z]+) get\\?", s)
    if not m or not _同(m.group(6), re.search('each ([a-z]+) get\\?$', s).group(1)):
        return None
    v = (_F(m.group(2)) - _F(m.group(4))) / _F(m.group(5))
    if v <= 0 or v.denominator != 1:
        return None
    return _ok(v, [f'短句：其餘＝{m.group(2)}−{m.group(4)}', f'所求：每人＝其餘÷{m.group(5)}'])

def 部分免費(q):
    if not _開('部分免費'):
        return None
    s = 正規(q)
    m = re.fullmatch(f'([A-Z][a-z]+) (?:decides to take|takes|buys|decides to buy) {N} ([a-z ]+?) that cost \\${N} each, but (?:he|she) gets {N} of them for free\\. How much does (?:he|she) pay\\?', s)
    if not m or _F(m.group(5)) > _F(m.group(2)):
        return None
    v = (_F(m.group(2)) - _F(m.group(5))) * _F(m.group(4))
    return _ok(v, [f'短句：付費的＝{m.group(2)}−{m.group(5)}', f'所求：付費的×{m.group(4)}'])

def 單重合計(q):
    if not _開('單重合計'):
        return None
    s = 正規(q)
    m = re.search(f'(?<![\\w.])(?:One|1) ([a-z]+)(?: of [a-z]+)? weighs {N} ([a-z]+) and (?:one|1) ([a-z]+) {N} \\3\\. How much will a load of {N} \\1s,? and {N} \\4s(?: of [a-z]+)? weigh\\?$', s)
    if not m or len(_數(s)) != 6:
        return None
    v = _F(m.group(6)) * _F(m.group(2)) + _F(m.group(7)) * _F(m.group(5))
    return _ok(v, [f'短句：{m.group(1)}＝{m.group(2)} {m.group(3)}；{m.group(4)}＝{m.group(5)}', f'所求：{m.group(6)}×{m.group(2)}＋{m.group(7)}×{m.group(5)}'])

def 週次時長合計(q):
    if not _開('週次時長合計'):
        return None
    s = 正規(q)
    if not re.search('(?i)\\bhow many hours a week does (?:she|he|[A-Z][a-z]+) (?:train|practice|work|exercise|spend)\\b[^?]*\\?$', s):
        return None
    項 = []
    for m in re.finditer(f'(?i)\\b{N} hours? [^.]*?\\b{N} times a week\\b', s):
        項.append((_F(m.group(1)), _F(m.group(2))))
    for m in re.finditer(f'(?i)\\b{N} times a week for {N} hours?\\b', s):
        項.append((_F(m.group(2)), _F(m.group(1))))
    if len(項) < 2 or 2 * len(項) != len(_數(s)):
        return None
    v = sum((h * k for h, k in 項))
    return _ok(v, [f'短句：每週 {k} 次 × {h} 小時' for h, k in 項] + ['所求：Σ'])

def 每種多N(q):
    if not _開('每種多N'):
        return None
    s = 正規(q)
    m = re.fullmatch(f'([A-Z][a-z]+) has {N} (more|fewer) of each ([a-z]+) than ([A-Z][a-z]+)\\. If \\5 has (.+?), how many \\4s does \\1 have\\?', s)
    if not m:
        return None
    項 = re.split(',? and |, ', m.group(6))
    值 = []
    for x in 項:
        mm = re.fullmatch(f"(\\d+|{'|'.join(A35._個)}) [a-z]+", x.strip())
        if not mm:
            return None
        值.append(_F(A35._個.get(mm.group(1), mm.group(1))))
    if len(值) < 2 or len(_數(s)) != 1 + sum((1 for x in 項 if re.match('\\s*\\d', x))):
        return None
    sg = 1 if m.group(3) == 'more' else -1
    v = sum(值) + sg * _F(m.group(2)) * len(值)
    if v <= 0:
        return None
    return _ok(v, [f'短句：{m.group(6)} 共 {sum(值)}（{len(值)} 種）', f"短句：每種 {('+' if sg > 0 else '−')}{m.group(2)}", '所求：Σ'])

def 除一例外(q):
    if not _開('除一例外'):
        return None
    s = 正規(q)
    m = re.search(f'(?i)\\b(?:containing|contains|has|have|with) {N} ([a-z]+), except for (?:1|one) ([a-z]+) that (?:has|contains) {N} \\2\\b', s)
    if not m:
        return None
    mk = re.search(f'(?i)\\bthere are {N} {m.group(3)}s\\b', s)
    mq = re.search(f'(?i)\\bhow many {m.group(2)} are there\\?$', s)
    if not mk or not mq:
        return None
    if len(_數(s)) != 4:
        return None
    k = _F(mk.group(1))
    v = (k - 1) * _F(m.group(1)) + _F(m.group(4))
    return _ok(v, [f'短句：{k} 個 {m.group(3)}，每個 {m.group(1)} {m.group(2)}，例外 1 個 {m.group(4)}', '所求：(K−1)×N＋M'])

def 租時日價(q):
    if not _開('租時日價'):
        return None
    s = 正規(q)
    m = re.fullmatch(f'([A-Z][a-z]+) rents an? ([a-z]+) for {N} hours? a day for {N} days\\. It costs? \\${N} an hour to rent\\. How much did (?:he|she) pay\\?', s)
    if not m:
        return None
    v = _F(m.group(3)) * _F(m.group(4)) * _F(m.group(5))
    return _ok(v, [f'短句：時數＝{m.group(3)}×{m.group(4)}', f'所求：時數×{m.group(5)}'])
_週 = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']

def 週日均高(q):
    if not _開('週日均高'):
        return None
    s = 正規(q)
    m = re.search(f'(?i)\\ban average of {N} ([a-z]+) every day\\. Every ([A-Z][a-z]+), [^.]*?\\b(?:about )?{N}% (higher|lower|more|less) than the daily average\\.', s)
    mq = re.search('(?i)\\bhow many [a-z]+ does (?:he|she|[A-Z][a-z]+) [a-z]+ in a week if [^?]* open from ([A-Z][a-z]+) to ([A-Z][a-z]+)\\?$', s)
    if not m or not mq or len(_數(s)) != 2:
        return None
    import 英文樣板_A1四十五 as A45
    mQ, _排, _ = A45.所求單位(s, 後=' does')
    if __import__('os').environ.get('A1四十三') != '0' and (not mQ or _單數(m.group(2)) != _單數(mQ)):
        return None
    try:
        d1, d2, d = (_週.index(mq.group(1).lower()), _週.index(mq.group(2).lower()), _週.index(m.group(3).lower()))
    except ValueError:
        return None
    if not d1 <= d <= d2:
        return None
    n, p = (_F(m.group(1)), _F(m.group(4)) / 100)
    sg = 1 if m.group(5).lower() in ('higher', 'more') else -1
    _旁(q, 'A1三十六:週日均高', lambda 旁: _週表(旁, s, n, p, sg, d1, d2, d, m.group(2)))
    v = (d2 - d1) * n + n * (1 + sg * p)
    if v.denominator != 1:
        return None
    return _ok(v, [f'短句：{mq.group(1)}～{mq.group(2)} 共 {d2 - d1 + 1} 天，平常每天 {n}', f"短句：{m.group(3)}＝{n}×(1{('+' if sg > 0 else '−')}{p})", '所求：Σ'])

def 關係總和反推(q):
    if not _開('關係總和反推'):
        return None
    if not re.search('(?i)\\b(?:combined|total)\\b', q):
        return None
    s = 正規(q)
    sp = _sp()
    var, eqs, 用 = ({}, [], 0)

    def v(n):
        n = _單數(n.strip())
        if n not in var:
            var[n] = sp.Symbol('v_' + re.sub('\\W', '_', n))
        return var[n]
    句 = _句(s)
    問 = 句[-1]
    mi = re.fullmatch('(?i)if (.+?), (how .+)', 問)
    事 = 句[:-1] + ([mi.group(1)] if mi else [])
    問 = mi.group(2) if mi else 問
    總 = None
    for i, st in enumerate(事):
        st = st.rstrip('.')
        if i == 0 and len(事) > 2 and (not re.search(f'\\d|{_KX}|\\bas many\\b', st)):
            continue
        m = re.fullmatch(f'(?i)an? ([a-z ]+?), ([a-z ]+?),? and ([a-z ]+?) weigh a combined weight of {N} pounds', st)
        if m:
            總 = (_F(m.group(4)), [m.group(1), m.group(2), m.group(3)])
            用 += 1
            continue
        m = re.fullmatch(f'the ([a-z ]+?) has {N} ([a-z]+) total', st) or re.fullmatch(f'the ([a-z ]+?) has {N} ([a-z]+) in total', st)
        if m:
            總 = (_F(m.group(2)), None)
            用 += 1
            continue
        m = re.fullmatch(f'The ([a-z ]+?) weighs ({_KX}) as much as the ([a-z ]+)', st)
        if m and _K(m.group(2)) is not None:
            eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(2))) * v(m.group(3))))
            用 += _K數(m.group(2))
            continue
        m = re.fullmatch(f'The ([a-z ]+?) weighs {N} (more|less|fewer) pounds than ({_KX}) the ([a-z ]+)', st)
        if m and _K(m.group(4)) is not None:
            sg = 1 if m.group(3) == 'more' else -1
            eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(4))) * v(m.group(5)) + sg * _R(_F(m.group(2)))))
            用 += 1 + _K數(m.group(4))
            continue
        m = re.fullmatch(f'(?:He|She|They) ([a-z-]+) some ([a-z]+) and ({_KX}) as many ([a-z]+)', st)
        if m and _K(m.group(3)) is not None:
            eqs.append(sp.Eq(v(m.group(4)), _R(_K(m.group(3))) * v(m.group(2))))
            用 += _K數(m.group(3))
            continue
        m = re.fullmatch(f'(?:he|she|they) [a-z-]+ {N} ([a-z]+) (?:in )?total', st)
        if m:
            總 = (_F(m.group(1)), None)
            用 += 1
            continue
        m = re.fullmatch(f'An? ([a-z]+) has ({_KX}) as many ([a-z]+) as ([a-z]+), and {N} (more|fewer) ([a-z]+) than ([a-z]+)', st)
        if m and _K(m.group(2)) is not None and _同(m.group(4), m.group(7)):
            eqs.append(sp.Eq(v(m.group(3)), _R(_K(m.group(2))) * v(m.group(4))))
            sg = 1 if m.group(6) == 'more' else -1
            eqs.append(sp.Eq(v(m.group(7)), v(m.group(8)) + sg * _R(_F(m.group(5)))))
            用 += 1 + _K數(m.group(2))
            continue
        return None
    if not 總 or not eqs:
        return None
    if 總[1]:
        if {_單數(x.strip()) for x in 總[1]} != set(var):
            return None
    eqs.append(sp.Eq(sum(var.values()), _R(總[0])))
    mq = re.fullmatch('(?i)how much does the ([a-z ]+?) weigh\\?', 問) or re.fullmatch('(?i)how many ([a-z]+) does (?:he|she|it|they) have\\?', 問) or re.fullmatch('(?i)how many ([a-z]+) (?:does|did) (?:he|she|they) [a-z-]+\\?', 問)
    if not mq or _單數(mq.group(1)) not in var:
        return None
    if 用 != len(_數(s)):
        return None
    r = _解一(eqs, var[_單數(mq.group(1))], list(var.values()))
    if r is None or r <= 0 or r.denominator != 1:
        return None
    return _ok(r, ['等式：' + '；'.join((str(e) for e in eqs)), f'所求：{mq.group(1)}'])
族們 = (('容量進位', 容量進位), ('時間軸量', 時間軸量), ('時點屬性', 時點屬性), ('時序帳', 時序帳), ('剩餘鏈分項', 剩餘鏈分項), ('子集生產', 子集生產), ('失敗其餘賣', 失敗其餘賣), ('關係平均', 關係平均), ('期間鏈合計', 期間鏈合計), ('週次時長合計', 週次時長合計), ('每種多N', 每種多N), ('除一例外', 除一例外), ('租時日價', 租時日價), ('週日均高', 週日均高), ('關係總和反推', 關係總和反推), ('留下平分', 留下平分), ('部分免費', 部分免費), ('單重合計', 單重合計), ('關係鏈問一', 關係鏈問一))
觸發詞 = {'容量進位': {'contain', 'contains', 'hold', 'holds', 'the capacity of '}, '除一例外': {', except for '}, '每種多N': {' of each '}, '時間軸量': {'age', 'had', 'has', 'old', 'owns'}, '關係總和反推': {'combined', 'total'}}

def 試(q):
    if '--不要A1三十六樣板' in sys.argv:
        return None
    for 名, f in 族們:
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
