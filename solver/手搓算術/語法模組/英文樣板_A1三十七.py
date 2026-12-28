# -*- coding: utf-8 -*-
import re
import sys
from fractions import Fraction
import 規則語言 as _規語
import 英文樣板_A1三十五 as A35
import 英文讀解_分數基準 as _基
import 英文樣板_A1三十六 as A36
正規, _數, _F, _K, _K數, _同, _句, _單數 = (A35.正規, A35._數, A35._F, A35._K, A35._K數, A35._同, A35._句, A35._單數)
_R, _解一, _sp = (A36._R, A36._解一, A36._sp)
N = '(\\d+(?:\\.\\d+)?)'
_KX = A35._KRX

def _開(x):
    return '--不要A1三十七樣板' not in sys.argv and f'--不要A1三十七{x}' not in sys.argv
_ok = A36._ok

def _二分另(a):
    try:
        import 英文讀解 as ER
        對 = ER._二分對(a.lower())
    except Exception:
        return None
    if not 對:
        return None
    return set(對[1])
_限 = '(?:the |his |her |their |a |an )'

def _名(w):
    w = re.sub('(?i)^(?:the|his|her|their|a|an) ', '', w.strip())
    w = re.sub('(?i)\\s+collection$', '', w)
    w = re.sub("(?i)'s (?:amount|scholarship)$", '', w)
    ws = w.lower().split()
    if ws:
        ws[-1] = _單數(ws[-1])
    return ' '.join(ws)

def _關係網補38(子, v, var, eqs, 物):
    try:
        import 英文樣板_A1三十八 as A38
        return A38.關係網補(子, v, var, eqs, 物)
    except ImportError:
        return None

def _關係問補38(問, var, 物):
    try:
        import 英文樣板_A1三十八 as A38
        return A38.關係問補(問, var, 物)
    except ImportError:
        return None

def 關係網(q):
    if not _開('關係網'):
        return None
    s = 正規(q)
    猜 = []
    s2 = re.sub('(?i)\\b(the [a-z]+ [a-z]+) in (\\d+ (?:inches|feet|cm|meters) tall)\\b', '\\1 is \\2', s)
    if s2 != s:
        猜.append('【猜：拼字】in → is（條件句照 A is N U tall 讀）')
        s = s2
    sp = _sp()
    var = {}

    def v(w):
        k = _名(w)
        if not k or k in ('he', 'she', 'they', 'it'):
            return None
        if k not in var:
            同 = [kk for kk in var if kk.split()[-1] == k.split()[-1] and len(k.split()) > 1 and (set(k.split()) < set(kk.split()))]
            if len(同) == 1:
                別名.append(f'【同指】{k} ＝ {同[0]}')
                return var[同[0]]
            var[k] = sp.Symbol('v%d' % len(var))
        return var[k]
    別名 = []
    句 = _句(s)
    問 = 句[-1]
    事 = 句[:-1]
    mc = re.fullmatch('(?i)(.+?) if (.+?)\\?', 問)
    if mc and (not re.match('(?i)if ', 問)):
        事 = 事 + [mc.group(2)]
        問 = mc.group(1) + '?'
    mc = re.fullmatch('(?i)if (.+?), ((?:how|what|find)\\b.+)', 問)
    if mc:
        事 = 事 + [mc.group(1)]
        問 = mc.group(2)
    mc = re.fullmatch('(?i)if (.+?), (calculate\\b.+)', 問) if '--不要A1三十八關係網補' not in sys.argv and '--不要A1三十八樣板' not in sys.argv else None
    if mc:
        事 = 事 + [mc.group(1)]
        問 = mc.group(2)
    eqs, 用 = ([], 0)
    物 = [None]
    上人 = [None]
    集 = [None]
    E = '((?:[A-Z][a-z]+)|(?:(?:the|his|her|their) )?[A-Za-z]+(?: [A-Za-z]+){0,3}?)'
    for st in 事:
        st = re.sub(f'^(?i:if )?([A-Z][a-z]+) (weighs {N} [a-z]+) and is ', '\\1 \\2. \\1 is ', st)
        if __import__('os').environ.get('A1四十六') != '0':
            mt = re.fullmatch(f'(?i:if )?(?:(?i:together|combined|altogether),? )?([A-Z][a-z]+) and ([A-Z][a-z]+) (?:have|has|own|owns|collected|had) {N} ([a-z]+(?: [a-z]+)??)(,? (?:together|in total|combined|altogether|in all))?\\.?', st.strip())
            if mt and (re.match('(?i)(?:if )?(?:together|combined|altogether)\\b', st.strip()) or mt.group(5)):
                if 物[0] and (not _同(物[0].split()[-1], mt.group(4).split()[-1])):
                    return None
                物[0] = 物[0] or mt.group(4)
                eqs.append(sp.Eq(v(mt.group(1)) + v(mt.group(2)), _R(_F(mt.group(3)))))
                用 += 1
                continue
            if re.search('(?i)\\b(?:together|combined|altogether|in total)\\b', st) and re.search('\\b[A-Z][a-z]+ and [A-Z][a-z]+ (?:have|own|collected|had)\\b', st):
                return None
        for 子 in re.split('(?i)\\. |,? and (?=the |his |her )|,? and (?=[A-Z][a-z]+ (?:has|owns|have)\\b)', st.rstrip('.')):
            子 = re.sub('(?i)^if ', '', 子.strip())
            m = re.fullmatch(f'(?i){E} is {N} ([a-z]+) (taller|shorter|older|younger|longer|heavier|lighter) than {E}', 子)
            if m:
                a, b = (v(m.group(1)), v(m.group(5)))
                if a is None or b is None:
                    return None
                sg = 1 if m.group(4).lower() in ('taller', 'older', 'longer', 'heavier') else -1
                eqs.append(sp.Eq(a, b + sg * _R(_F(m.group(2)))))
                用 += 1
                continue
            m = re.fullmatch(f'([A-Z][a-z]+) weighs {N} (?:pounds|kg|kilograms|ounces)', 子) or re.fullmatch(f'((?:[A-Z][a-z]+ )?[A-Z]) has {N} people in it', 子)
            if m:
                eqs.append(sp.Eq(v(m.group(1)), _R(_F(m.group(2)))))
                用 += 1
                continue
            m = re.fullmatch(f'((?:[A-Z][a-z]+ )?[A-Z][a-z]*) is (?:also )?({_KX}) (?:as (?:big|large) as|the size of) ((?:[A-Z][a-z]+ )?[A-Z][a-z]*)', 子)
            if m and _K(m.group(2)) is not None:
                eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(2))) * v(m.group(3))))
                用 += _K數(m.group(2))
                continue
            if re.search('\\bcan [a-z]+', 子):
                n1 = len(re.findall('(?i)\\bin 1 hour\\b', 子))
                子c = re.sub('(?i)\\s*\\bin 1 hour\\b', '', 子)
                VV = 'can [a-z]+(?: [a-z]+)?(?: for)?'
                m = re.fullmatch(f'([A-Z][a-z]+) {VV} {N} ([a-z]+)', 子c)
                if m:
                    eqs.append(sp.Eq(v(m.group(1)), _R(_F(m.group(2)))))
                    物[0] = 物[0] or m.group(3)
                    用 += 1 + n1
                    continue
                m = re.fullmatch(f'([A-Z][a-z]+) {VV} {N} ([a-z]+) (less|fewer|more|longer|shorter) than ([A-Z][a-z]+)', 子c) or re.fullmatch(f'([A-Z][a-z]+) can [a-z]+ {N} (more|fewer) ([a-z]+) than ([A-Z][a-z]+)', 子c)
                if m:
                    g = m.groups()
                    方 = g[3] if g[3] in ('less', 'fewer', 'more', 'longer', 'shorter') else g[2]
                    sg = 1 if 方 in ('more', 'longer') else -1
                    eqs.append(sp.Eq(v(g[0]), v(g[4]) + sg * _R(_F(g[1]))))
                    用 += 1 + n1
                    continue
                m = re.fullmatch(f'([A-Z][a-z]+) {VV} ({_KX}) as (?:long|much|many [a-z]+) as ([A-Z][a-z]+)', 子c)
                if m and _K(m.group(2)) is not None:
                    eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(2))) * v(m.group(3))))
                    用 += _K數(m.group(2)) + n1
                    continue
                return None
            m = re.fullmatch(f'(?i){E} is ({_KX}) the (?:height|size|length|weight) of {E}', 子)
            if m and _K(m.group(2)) is not None and (v(m.group(1)) is not None) and (v(m.group(3)) is not None):
                eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(2))) * v(m.group(3))))
                用 += _K數(m.group(2))
                continue
            m = re.fullmatch(f'(?i)there are {N} ([a-z]+)(?: in [a-z ]+)?', 子)
            if m:
                集[0] = (_F(m.group(1)), _單數(m.group(2)))
                用 += 1
                continue
            m = re.fullmatch(f'(?i){E} is {N} ([a-z]+) (?:tall|old|long)', 子)
            if m and v(m.group(1)) is not None:
                eqs.append(sp.Eq(v(m.group(1)), _R(_F(m.group(2)))))
                用 += 1
                continue
            子 = re.sub('(?i)\\s+in (?:his|her|their) [a-z]+$', '', 子)
            m = re.fullmatch(f'(?:(?:[Hh]er|[Hh]is|[Tt]heir) [a-z]+ )?([A-Z][a-z]+) (?:owns|has|have|collected) {N} ([a-z]+(?: [a-z]+)?)', 子)
            if m and m.group(1) not in ('He', 'She', 'They', 'His', 'Her'):
                if 物[0] and (not _同(物[0].split()[-1], m.group(3).split()[-1])):
                    return None
                物[0] = 物[0] or m.group(3)
                eqs.append(sp.Eq(v(m.group(1)), _R(_F(m.group(2)))))
                上人[0] = m.group(1)
                用 += 1
                continue
            m = re.fullmatch(f'(?:(?:[Hh]er|[Hh]is|[Tt]heir) [a-z]+ )?([A-Z][a-z]+) (?:owns|has|have) ({_KX}) as many(?: ([a-z]+(?: [a-z]+)?))?(?: as ([A-Z][a-z]+))?(?:,? (plus|minus) {N})?', 子)
            if m and _K(m.group(2)) is not None and (m.group(3) is None or 物[0] is None or _同(物[0].split()[-1], m.group(3).split()[-1])) and (m.group(4) or 上人[0]):
                sg = {'plus': 1, 'minus': -1}.get(m.group(5), 0)
                參 = m.group(4) or 上人[0]
                eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(2))) * v(參) + (sg * _R(_F(m.group(6))) if sg else 0)))
                用 += _K數(m.group(2)) + (1 if sg else 0)
                上人[0] = m.group(1)
                continue
            m = re.fullmatch(f'([A-Z][a-z]+) (?:owns|has|have) {N} (less|fewer|more) ([a-z]+(?: [a-z]+)?) than ([A-Z][a-z]+)', 子)
            if m:
                sg = 1 if m.group(3) == 'more' else -1
                eqs.append(sp.Eq(v(m.group(1)), v(m.group(5)) + sg * _R(_F(m.group(2)))))
                用 += 1
                continue
            m = re.fullmatch(f'(?i)(?:he|she|they|[A-Z][a-z]+) (?:has|have|owns?) ({_KX}) as many ([A-Za-z ]+?) as ([A-Za-z ]+)', 子)
            if m and _K(m.group(1)) is not None:
                eqs.append(sp.Eq(v(m.group(2)), _R(_K(m.group(1))) * v(m.group(3))))
                用 += _K數(m.group(1))
                continue
            m = re.fullmatch(f'(?i)((?:his|her|their) [A-Za-z ]+?) is the (?:largest|biggest|smallest) at {N} ([a-z]+), ({_KX}) the size of ((?:his|her|their) [A-Za-z ]+)', 子)
            if m and _K(m.group(4)) is not None:
                a = v(m.group(1))
                eqs.append(sp.Eq(a, _R(_F(m.group(2)))))
                eqs.append(sp.Eq(a, _R(_K(m.group(4))) * v(m.group(5))))
                用 += 1 + _K數(m.group(4))
                continue
            m = re.fullmatch(f"(?i)([A-Z][a-z]+) (?:has )?received a [a-z]+ worth \\$?{N} (less|more) than ([A-Z][a-z]+)'s amount", 子)
            if m:
                sg = 1 if m.group(3).lower() == 'more' else -1
                eqs.append(sp.Eq(v(m.group(1)), v(m.group(4)) + sg * _R(_F(m.group(2)))))
                用 += 1
                continue
            m = re.fullmatch(f'(?i)([A-Z][a-z]+) (?:has )?received a [a-z]+ worth ({_KX}) the amount ([A-Z][a-z]+) received', 子)
            if m and _K(m.group(2)) is not None:
                eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(2))) * v(m.group(3))))
                用 += _K數(m.group(2))
                continue
            m = re.fullmatch(f'(?i)([A-Z][a-z]+) (?:has )?received a [a-z]+ worth \\$?{N}', 子)
            if m:
                eqs.append(sp.Eq(v(m.group(1)), _R(_F(m.group(2)))))
                用 += 1
                continue
            a38 = _關係網補38(子, v, var, eqs, 物)
            if a38 is not None:
                用 += a38
                continue
            if re.search('\\d', 子) or re.search('(?i)\\b(?:than|as many|times)\\b', 子):
                return None
    if not eqs:
        return None
    問 = 問.strip()
    m = re.fullmatch(f'(?i)how tall is {E}(?: in [a-z]+)?\\?', 問) or re.fullmatch('(?i)find the weight of ([A-Z][a-z]+)\\.?\\??', 問) or re.fullmatch('how long can ([A-Z][a-z]+) [a-z]+(?: [a-z]+)?\\?', 問[0].lower() + 問[1:]) or re.fullmatch('how many [a-z]+ can ([A-Z][a-z]+) [a-z]+(?: in 1 hour)?\\?', 問[0].lower() + 問[1:]) or re.fullmatch('how many people are in ((?:[A-Z][a-z]+ )?[A-Z][a-z]*)\\?', 問[0].lower() + 問[1:]) or re.fullmatch('(?i)how many ([A-Za-z ]+?) does (?:he|she|they|[A-Z][a-z]+) have\\?', 問)
    if m:
        k = _名(m.group(1))
        if k not in var:
            return None
        目 = var[k]
    elif re.fullmatch('(?i)how much money did they receive in [a-z]+ together\\?', 問):
        目 = sum(var.values())
    elif re.fullmatch("by how many ([a-z]+(?: [a-z]+)?) does ([A-Z][a-z]+)'s collection exceed ([A-Z][a-z]+)'s\\?", 問[0].lower() + 問[1:]) or re.fullmatch('how many more ([a-z]+(?: [a-z]+)?) does ([A-Z][a-z]+) have than ([A-Z][a-z]+)\\?', 問[0].lower() + 問[1:]):
        mm = re.fullmatch("(?i)(?:by )?how many (?:more )?([a-z]+(?: [a-z]+)?) does ([A-Z][a-z]+)(?:'s collection exceed| have than) ([A-Z][a-z]+)(?:'s)?\\?", 問)
        a, b = (_名(mm.group(2)), _名(mm.group(3)))
        if a not in var or b not in var or (not 物[0]) or (not _同(物[0].split()[-1], mm.group(1).split()[-1])):
            return None
        目 = var[a] - var[b]
    elif re.fullmatch('(?i)how many ([a-z]+) do the (?:boys|girls|kids|children|friends) have in total\\?', 問):
        mm = re.fullmatch('(?i)how many ([a-z]+) do', 問[:問.index(' do') + 3])
        if not 物[0] or not _同(物[0].split()[-1], mm.group(1)):
            return None
        目 = sum(var.values())
    elif _關係問補38(問, var, 物) is not None:
        目, 問用 = _關係問補38(問, var, 物)
        用 += 問用
    else:
        return None
    用 += len(re.findall('(?i)\\bin 1 hour\\b', 問))
    mu = re.match('(?i)how many ([a-z]+) can ', 問)
    if mu and (not 物[0] or not _同(物[0].split()[-1], mu.group(1))):
        return None
    if 集[0] and (集[0][0] != len(var) or any((k.split()[-1] != 集[0][1] for k in var))):
        return None
    if 用 != len(_數(s)):
        return None
    r = _解一(eqs, 目, list(var.values()))
    if r is None or r <= 0:
        return None
    if _開('整數守門') and __import__('os').environ.get('A1五十') != '0':
        量物 = (物[0] or '').split()[-1].lower() if 物[0] else ''
        不可數 = re.search('\\$|\\bdollars?\\b|\\bcents?\\b|\\bmoney\\b|\\d\\.\\d|\\d/\\d', s) or re.fullmatch('(?:dollar|cent|money|inch|inche|foot|feet|yard|mile|meter|centimeter|kilometer|cm|km|m|hour|minute|second|day|week|month|year|pound|ounce|gram|kilogram|kg|liter|litre|gallon|cup|quart|pint|ml|mile|acre|degree|percent)s?', 量物)
        if not 不可數:
            try:
                import sympy as _符
                解們 = _符.solve(eqs, list(var.values()), dict=True)
                非整 = Fraction(r).denominator != 1 or any((not _符.sympify(x).subs(解們[0]).is_integer for x in var.values())) if len(解們) == 1 else Fraction(r).denominator != 1
            except Exception:
                非整 = Fraction(r).denominator != 1
            if 非整:
                return {'status': '拒', '路由': '英文讀解', 'value': None, '推測': False, '拒因': '可數物件解出非整數', '通報': ['可數物件解出非整數（' + (量物 or '物') + f'＝{r}；題目數字互相矛盾）'], '過程': ['可數物件解出非整數 → 拒答']}
    名表 = {str(x): k for k, x in var.items()}
    式 = '；'.join((re.sub('v\\d+', lambda mm: 名表.get(mm.group(0), mm.group(0)), str(e)) for e in eqs))
    未用 = _關係網未用63(eqs, 目, var, 名表)
    return _ok(r, 未用 + 猜 + 別名 + ['短句：每個東西一個變數', f'等式：{式}', f"所求：{re.sub('v[0-9]+', lambda mm: 名表.get(mm.group(0), mm.group(0)), str(目))}"])

def _關係網未用63(eqs, 目, var, 名表):
    if __import__('os').environ.get('A1六十三') == '0':
        return []
    out = []
    try:
        sp = _sp()
        T = sp.Symbol('T_未用63')
        syms = list(var.values())
        for i, e in enumerate(eqs):
            if not isinstance(e, sp.Equality):
                continue
            v, n = (e.lhs, e.rhs) if e.rhs.is_number else (e.rhs, e.lhs) if e.lhs.is_number else (None, None)
            if v is None or v not in syms:
                continue
            sol = sp.solve(eqs[:i] + [sp.Eq(v, T)] + eqs[i + 1:], syms, dict=True)
            if len(sol) == 1 and T not in sp.sympify(目).subs(sol[0]).free_symbols:
                out.append(f'【未用：干擾】{sp.nsimplify(n)}（{名表.get(str(v), str(v))} 的量只定起點；所求是差，代任何值都一樣）')
    except Exception:
        return []
    return out

def 剩餘比例鏈(q):
    if not _開('剩餘比例鏈'):
        return None
    s = re.sub(', (How|What) ', '. \\1 ', 正規(q))
    句 = _句(s)
    if len(句) < 2:
        return None
    問 = 句[-1]
    用 = 0
    起 = None
    m = re.search(f'(?i)\\b(?:had|has|bought|have) {N} dozens? of ([a-z]+)\\b', 句[0])
    if m:
        起, X = (_F(m.group(1)) * 12, m.group(2))
        用 += 1
    m = m or re.search(f'(?i)\\bbought {N} boxes of ([a-z]+)\\b', 句[0])
    if 起 is None and m:
        m2 = re.fullmatch(f'(?i)each box contained {N} ([a-z]+)\\.', 句[1]) if len(句) > 2 else None
        if not m2 or not _同(m2.group(2), m.group(2)):
            return None
        起, X = (_F(m.group(1)) * _F(m2.group(1)), m.group(2))
        用 += 2
        句 = [句[0]] + 句[2:]
    if 起 is None:
        m = re.search(f'(?i)\\b(?:has|had) {N} (bars of [a-z]+|[a-z]+)\\b', 句[0]) or re.search(f'(?i)\\b(?:monthly )?(salary) is \\$?{N}\\b', 句[0])
        if not m:
            return None
        if m.group(1).replace('.', '').isdigit():
            起, X = (_F(m.group(1)), m.group(2))
        else:
            起, X = (_F(m.group(2)), m.group(1))
        用 += 1
    if len(_數(句[0])) != (1 if 用 == 1 or (用 == 2 and len(_數(句[0])) == 1) else 用):
        if len(_數(句[0])) != 1:
            return None
    cur = 起
    步 = [f'起點＝{起} {X}']
    事 = ' '.join(句[1:-1]) + (' ' + 句[0] if False else '')
    文 = 句[0] + ' ' + 事 if len(_數(句[0])) == 1 and re.search('(?i)\\b(?:uses|sold|gave|goes|spent)\\b', 句[0]) else 事
    if len(_數(句[0])) == 1 and re.search('(?i)\\b(?:uses|sold|gave|goes|spent)\\b', 句[0]):
        文 = 句[0][re.search(f'\\b{N}\\b', 句[0]).end():]
    子們 = [x.strip() for x in re.split('(?i)[.,]? (?:and then|then|and|also,)\\s+|\\. |, ', 文.strip().rstrip('.')) if x.strip()]
    for 子 in 子們:
        子 = re.sub('(?i)^(?:also|then|he|she|they|it|and)\\s+', '', 子.strip())
        子 = re.sub('(?i)^(?:he|she|they)\\s+', '', 子)
        m = re.match(f'(?i)(?:uses|used|sold|sells|gave|gives|loses|lost|spent|spends)?\\s*({_KX}) (?:of )?({_基.片語()})?', 子)
        if not m or _K(m.group(1)) is None or _K(m.group(1)) >= 1:
            if re.search('\\d|half|third|quarter|fourth|fifth', 子):
                return None
            continue
        p = _K(m.group(1))
        of = (m.group(2) or '').lower()
        rest = 子[m.end():]
        if re.search('\\d', rest):
            return None
        if _基.判(of) == '現' or re.match(f"(?i)\\s*of {_基.片語(('現',))}", rest):
            base = cur
            步.append(f'− {p}×現帳({cur})')
        else:
            base = 起
            步.append(f'− {p}×起點({起})')
        cur -= p * base
        用 += _K數(m.group(1))
    if 用 != len(_數(s)) or len(步) < 3:
        return None
    if not re.fullmatch('(?i)how (?:many|much) (?:[a-z]+ )*?(?:are|is|were|does|do|did) (?:[a-z]+ )*?(?:left|have left|have after the deductions and [a-z ]+|remaining)(?: to be [a-z]+ [a-z]+| for [A-Z][a-z]+)?\\?', 問):
        return None
    if cur < 0 or (cur.denominator != 1 and X != 'salary'):
        return None
    __import__('事實旁路').吐帳鏈(q, 'A1三十七:剩餘比例鏈', 步, 原題=q)
    return _ok(cur, ['短句：' + '；'.join(步), f'所求：帳尾＝{cur}'])

def _短缺表(價, n, 有):
    import 事實旁路 as 旁
    行 = ['# 來源：A1三十七 單價清單·短缺（樣板旁路；種類屬性：每件價）', '名 屬1 = dollar ; 屬性']
    for i, (x, p) in enumerate(價, 1):
        行 += [f'名 物{i} = {x} ; 可數 不可分 種類', f't0 量(物{i}, 屬1, {旁.字(_F(p))})']
    行 += [f'量 n1 = {旁.字(n)} ; 每種買幾個（of each）', f'量 m1 = {旁.字(有)} ; 手上的錢']
    行.append('問 ' + ' + '.join((f'n1 * 物{i}.屬1' for i in range(1, len(價) + 1))) + ' - m1')
    return '\n'.join(行) + '\n'
族們 = (('剩餘比例鏈', 剩餘比例鏈),)
觸發詞 = {'每日倍增': {'on the first day, '}, '清單合計': {' each'}}

def 試(q):
    if '--不要A1三十七樣板' in sys.argv or __import__('os').environ.get('A1三十七') == '0':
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
