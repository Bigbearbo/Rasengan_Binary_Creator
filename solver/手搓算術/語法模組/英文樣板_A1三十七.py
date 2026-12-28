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

def 部分補集(q):
    if not _開('部分補集'):
        return None
    s = 正規(q)
    句 = _句(s)
    if len(句) < 2:
        return None
    問 = 句[-1]
    事 = 句[:-1]
    mc = re.fullmatch('(?i)(?:if )?(.+?), (how many\\b.+)', 問)
    if mc:
        事 = 事 + [mc.group(1)]
        問 = mc.group(2)
    子們 = []
    for st in 事:
        子們 += [x.strip() for x in re.split('(?i),? and (?=(?:\\d|the rest|[A-Z]))|\\. ', st.rstrip('.')) if x.strip()]
    全, X = (None, None)
    部 = {}
    父 = {}
    用 = 0
    sp = _sp()
    T = sp.Symbol('T')
    剩名 = None
    for 子 in 子們:
        m = re.search(f'(?i)(?:to|invited|of (?:her|his|their|the)|had|has) {N} ([a-z]+)\\b', 子) if 全 is None else None
        m = m or (re.fullmatch(f'(?i)(?:if )?the total number of ([a-z]+) (?:were|was|is|are) {N}', 子) if 全 is None else None)
        m = m or (re.fullmatch(f'(?i){N} ([a-z]+) live in [a-z ]+', 子) if 全 is None else None)
        if m and (not re.search('(?i)%|percent|/\\d', 子)):
            g = m.groups()
            if g[0].replace('.', '').isdigit():
                全, X = (_F(g[0]), g[1])
            else:
                全, X = (_F(g[1]), g[0])
            用 += 1
            continue
        if 全 is None:
            if re.search('\\d', 子):
                return None
            continue
        m = re.fullmatch(f'(?i)(?:if )?({_KX}) (?:of (?:the|them|these|those) ?([a-z]+ )?(?:population )?)?(?:were|are|was|is) ([a-z]+)(?: ([a-z]+))?', 子)
        if m and _K(m.group(1)) is not None:
            p = _R(_K(m.group(1)))
            if m.group(2) and m.group(2).strip() not in (X, _單數(X)) and (m.group(2).strip() not in 部) and (_單數(m.group(2).strip()) not in 部):
                return None
            源 = (m.group(2) or '').strip()
            源 = 源 if 源 in 部 else _單數(源) if _單數(源) in 部 else None
            名 = m.group(3).lower()
            if m.group(4) and (not (_同(m.group(4), X) or m.group(4).lower() in ('ones',))):
                return None
            部[名] = p * (部[源] if 源 else T)
            父[名] = 源
            用 += _K數(m.group(1))
            continue
        m = re.fullmatch(f'(?i)(?:if )?({_KX}) of the ([a-z]+) ([a-z]+) (?:with|by) (?:a|an) ([a-z]+) response', 子)
        if m and _K(m.group(1)) is not None and _同(m.group(2), X):
            部[m.group(4).lower()] = _R(_K(m.group(1))) * T
            父[m.group(4).lower()] = None
            用 += _K數(m.group(1))
            continue
        m = re.fullmatch(f'(?i){N} ([a-z]+) live in [a-z ]+', 子)
        if m:
            部[_單數(m.group(2))] = _R(_F(m.group(1)))
            父[_單數(m.group(2))] = None
            用 += 1
            continue
        m = re.fullmatch('(?i)the rest of the (?:population|[a-z]+) (?:are|were) ([a-z]+)', 子)
        if m:
            剩名 = _單數(m.group(1))
            部[剩名] = T - sum((部[k] for k in 部 if 父[k] is None))
            父[剩名] = None
            continue
        m = re.fullmatch(f'(?i)({_KX}) of the ([a-z]+) population (?:wears?|has|have|owns?) ([a-z]+)', 子)
        if m and _K(m.group(1)) is not None and (_單數(m.group(2)) in 部):
            名 = _單數(m.group(2)) + '+' + m.group(3).lower()
            部[名] = _R(_K(m.group(1))) * 部[_單數(m.group(2))]
            父[名] = _單數(m.group(2))
            用 += _K數(m.group(1))
            continue
        return None
    if 全 is None or not 部:
        return None
    問 = 問.strip()
    標 = None
    目 = None
    m = re.fullmatch('(?i)how many (?:of the [a-z]+ [a-z]+ )?(?:([a-z]+) )?([a-z]+ )?(?:were|are|attended(?: the [a-z]+)?)( [a-z]+)?\\?', 問)
    if m:
        if m.group(3):
            b = m.group(3).strip().lower()
        elif m.group(1):
            b = m.group(1).lower()
            if not m.group(2) or not _同(m.group(2).strip(), X):
                return None
        else:
            return None
        if b in 部:
            目 = 部[b]
        else:
            for k in [k for k in 部 if 父[k] is None]:
                另 = _二分另(k)
                if 另 and (b in 另 or _單數(b) in {_單數(x) for x in 另}):
                    if len([kk for kk in 部 if 父[kk] is None]) != 1:
                        return None
                    目 = T - 部[k]
                    標 = f'二分屬性補集：{b}＝全體−{k}（查 知識庫\\二分屬性.json）'
                    break
    m = m or re.fullmatch('(?i)how many ([a-z]+) did not ([a-z]+) at all\\?', 問)
    if 目 is None and m and (m.lastindex == 2) and _同(m.group(1), X):
        頂 = [k for k in 部 if 父[k] is None]
        if len(頂) < 2:
            return None
        目 = T - sum((部[k] for k in 頂))
        標 = 'did not V at all＝全體−列出的子集（補集）'
    m2 = re.fullmatch('(?i)how many ([a-z]+) (wears?|has|have|owns?) ([a-z]+)\\?', 問)
    if 目 is None and m2:
        k = _單數(m2.group(1)) + '+' + m2.group(3).lower()
        if k in 部:
            目 = 部[k]
    if 目 is None:
        return None
    if 用 != len(_數(s)):
        return None
    v = Fraction(str(sp.nsimplify(目.subs(T, _R(全)))))
    if v < 0 or v.denominator != 1:
        return None
    return _ok(v, [f'短句：全體 {X}＝{全}', '短句：子集 ' + '；'.join((f'{k}＝{部[k]}' for k in 部)), f'所求：{目}'] + ([標] if 標 else []))

def 清單合計(q):
    if not _開('清單合計'):
        return None
    if not re.search('(?i) each\\b', q):
        return None
    s = 正規(q)
    項 = re.findall(f'(?i)\\b{N} ((?:[a-z-]+ ){{0,3}}?[a-z]+) (?:for|at|that cost|costing) \\$(\\d+(?:\\.\\d+)?) each\\b', s)
    if len(項) < 2:
        return None
    Σ = sum((_F(n) * _F(p) for n, _, p in 項))
    用 = 2 * len(項)
    過 = [f'短句：{n} {x} × ${p}' for n, x, p in 項]
    句 = _句(s)
    問 = 句[-1]
    mm = re.search(f'(?i)\\bfree [a-z]+ for a minimum purchase of \\$(\\d+(?:\\.\\d+)?)', s)
    if mm and re.fullmatch('(?i)how much more (?:worth of [a-z]+ )?(?:should|does|do|must|will) (?:he|she|they|[A-Z][a-z]+) (?:order|buy|spend)\\b.*\\?', 問):
        用 += 1
        if 用 != len(_數(s)):
            return None
        v = max(Fraction(0), _F(mm.group(1)) - Σ)
        return _ok(v, 過 + [f'已買 Σ＝{Σ}', f'所求：門檻 {mm.group(1)} − {Σ}'])
    mf = re.search(f'(?i)\\bFor \\$(\\d+(?:\\.\\d+)?),? (?:they|we|the store) will\\b', s)
    if mf and re.fullmatch('(?i)if (?:she|he|they|[A-Z][a-z]+) agrees? to (?:this|the) service, how much will (?:her|his|their) (?:entire|whole|total) order cost\\?', 問):
        用 += 1
        if 用 != len(_數(s)):
            return None
        v = Σ + _F(mf.group(1))
        return _ok(v, 過 + [f'短句：服務費一次 ${mf.group(1)}（If agrees → 加入）', f'所求：Σ＋服務費＝{v}'])
    return None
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

def 每日倍增(q):
    if not _開('每日倍增'):
        return None
    s = 正規(q)
    m1 = re.search(f'(?i)on the first day, (?:he|she|they|[A-Z][a-z]+) [a-z]+ {N} ([a-z]+)', s)
    m2 = re.search(f'(?i)each day,? (?:he|she|they|[A-Z][a-z]+) [a-z]+ ({_KX}) as many(?: [a-z]+)? as (?:he|she|they|[A-Z][a-z]+) [a-z]+ the day before', s)
    m3 = re.search(f'(?i)if (?:he|she|they|[A-Z][a-z]+) [a-z]+ for {N} days, how many ([a-z]+) will (?:he|she|they|[A-Z][a-z]+) have [a-z]+ in total\\?$', s)
    if not (m1 and m2 and m3) or _K(m2.group(1)) is None or (not _同(m1.group(2), m3.group(2))):
        return None
    if 2 + _K數(m2.group(1)) != len(_數(s)):
        return None
    a, k, d = (_F(m1.group(1)), _K(m2.group(1)), int(_F(m3.group(1))))
    量 = [a * k ** i for i in range(d)]
    return _ok(sum(量), [f'時間軸：day1＝{a}；day(t)＝{k}×day(t−1)', '逐日：' + '、'.join((str(x) for x in 量)), f'所求：Σ day1..day{d}'], '【時間軸模擬】')

def 乘積速率(q):
    if not _開('乘積速率'):
        return None
    s = 正規(q)
    m = re.search(f'(?i)\\b{N} (rows|boxes|bags|crates|packs|trays|shelves) of ([a-z]+) with {N} ([a-z]+) in each (?:row|box|bag|crate|pack|tray|shelf)\\b', s)
    mt = re.search(f'(?i)\\bit took (?:him|her|them) {N} (hours|minutes|days)\\b', s)
    mq = re.search('(?i)how many ([a-z]+) did (?:he|she|they|[A-Z][a-z]+) [a-z]+ (?:each|per|every) (hour|minute|day)\\?$', s)
    if not (m and mt and mq) or not mt.group(2).startswith(mq.group(2)):
        return None
    if not (_同(mq.group(1), m.group(3)) or _同(mq.group(1), m.group(5))):
        return None
    if len(_數(s)) != 3:
        return None
    tot = _F(m.group(1)) * _F(m.group(4))
    h = _F(mt.group(1))
    if h == 0:
        return None
    v = tot / h
    return _ok(v, [f'短句：總量＝{m.group(1)}×{m.group(4)}＝{tot}', f'短句：時長＝{h} {mt.group(2)}', f'所求：每{mq.group(2)}＝{tot}÷{h}'])

def 等量分送(q):
    if not _開('等量分送'):
        return None
    s = 正規(q)
    m0 = re.search('(?i)\\bhad an equal number of ([a-z]+) and ([a-z]+)\\b', s)
    m1 = re.search(f'(?i)\\bhad {N} ([a-z]+) and gave {N} ([a-z]+) and {N} ([a-z]+) to each of (?:her|his|their) {N} friends\\b', s)
    mq = re.search('(?i)how many ([a-z]+) and ([a-z]+) did (?:she|he|they) have left\\?$', s)
    if not (m0 and m1 and mq):
        return None
    A, B = (_單數(m0.group(1)), _單數(m0.group(2)))
    if {_單數(m1.group(2))} != {_單數(m1.group(4))} - set() or {_單數(m1.group(4)), _單數(m1.group(6))} != {A, B}:
        if not ({_單數(m1.group(4)), _單數(m1.group(6))} == {A, B} and _單數(m1.group(2)) in (A, B)):
            return None
    if {_單數(mq.group(1)), _單數(mq.group(2))} != {A, B}:
        return None
    if len(_數(s)) != 4:
        return None
    n, k = (_F(m1.group(1)), _F(m1.group(7)))
    每 = _F(m1.group(3)) + _F(m1.group(5))
    v = 2 * n - k * 每
    if v < 0:
        return None
    return _ok(v, [f'短句：{A}＝{B}＝{n}（equal number）', f'短句：each of {k} friends 各給 {m1.group(3)}＋{m1.group(5)}', f'所求：({n}+{n}) − {k}×{每}'])

def 繞圈合計(q):
    if not _開('繞圈合計'):
        return None
    s = 正規(q)
    m = re.search(f'(?i)\\b(?:circuit|track|loop|lap|trail) that is {N} (meters|miles|kilometers|feet|yards) long\\b', s)
    m2 = re.search(f'(?i)\\bruns (?:the [a-z]+|it) {N} times in the morning and runs it {N} times in the afternoon\\b', s)
    mq = re.search('(?i)how many (meters|miles|kilometers|feet|yards) does (?:he|she|[A-Z][a-z]+) run (?:during|in) (?:a|one) (week|day)\\?$', s)
    if not (m and m2 and mq) or m.group(2) != mq.group(1) or len(_數(s)) != 3:
        return None
    天 = 7 if mq.group(2).lower() == 'week' else 1
    日 = (_F(m2.group(1)) + _F(m2.group(2))) * _F(m.group(1))
    return _ok(日 * 天, [f'短句：一天＝({m2.group(1)}+{m2.group(2)})×{m.group(1)}＝{日}', f'所求：{mq.group(2)}＝{天} 天×{日}'])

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

def 單價清單(q):
    if not _開('單價清單'):
        return None
    s = 正規(q)
    問 = _句(s)[-1]
    m = re.search('(?i)\\bunit cost of \\$(\\d+(?:\\.\\d+)?), \\$(\\d+(?:\\.\\d+)?),? and \\$(\\d+(?:\\.\\d+)?) respectively\\b', s)
    mb = re.search(f'(?i)\\bbuys {N} [a-z]+, {N} [a-z]+,? and {N} [a-z ]+?\\?$', s)
    if m and mb and re.match('(?i)how much does (?:she|he|they) spend\\b', 問) and (len(_數(s)) == 6):
        v = sum((_F(m.group(i)) * _F(mb.group(i)) for i in (1, 2, 3)))
        return _ok(v, [f'短句：單價 {m.group(1)}、{m.group(2)}、{m.group(3)}（respectively 對位）', f'短句：數量 {mb.group(1)}、{mb.group(2)}、{mb.group(3)}', f'所求：Σ＝{v}'])
    價 = re.findall('(?i)\\b(?:the )?([a-z]+(?: [a-z]+)?) (?:CDs |books? )?(?:are|is|that costs?) \\$(\\d+(?:\\.\\d+)?)(?: each)?\\b', s)
    if len(價) >= 2:
        Σ = sum((_F(p) for _, p in 價))
        mk = re.search(f'(?i)\\bwants to buy {N} of each, but (?:she|he|they) only (?:has|have) \\$?{N}(?: dollars)?\\b', s)
        if mk and re.fullmatch('(?i)how much money is (?:she|he|they) short\\?', 問) and (len(_數(s)) == len(價) + 2):
            v = _F(mk.group(1)) * Σ - _F(mk.group(2))
            if v > 0:
                __import__('事實旁路').吐表(q, 'A1三十七:單價清單', lambda: _短缺表(價, _F(mk.group(1)), _F(mk.group(2))))
                return _ok(v, [f'短句：每種 {mk.group(1)} 個，單價 Σ＝{Σ}', f'短句：有 {mk.group(2)}', f'所求：短缺＝{mk.group(1)}×{Σ}−{mk.group(2)}'])
        mh = re.search(f'(?i)\\b(?:has|have) saved \\${N}\\b', s)
        if mh and re.fullmatch('(?i)how much more money does [A-Z][a-z]+ need to buy all (?:\\d+ )?(?:the )?[a-z]+\\?', 問):
            n = re.search('(?i)all (\\d+)', 問)
            if n and int(n.group(1)) != len(價):
                return None
            if len(_數(s)) == len(價) + 1 + (1 if n else 0):
                v = Σ - _F(mh.group(1))
                if v > 0:
                    return _ok(v, [f'短句：清單 Σ＝{Σ}', f'短句：有 {mh.group(1)}', f'所求：還差＝{Σ}−{mh.group(1)}'])
    return None

def _短缺表(價, n, 有):
    import 事實旁路 as 旁
    行 = ['# 來源：A1三十七 單價清單·短缺（樣板旁路；種類屬性：每件價）', '名 屬1 = dollar ; 屬性']
    for i, (x, p) in enumerate(價, 1):
        行 += [f'名 物{i} = {x} ; 可數 不可分 種類', f't0 量(物{i}, 屬1, {旁.字(_F(p))})']
    行 += [f'量 n1 = {旁.字(n)} ; 每種買幾個（of each）', f'量 m1 = {旁.字(有)} ; 手上的錢']
    行.append('問 ' + ' + '.join((f'n1 * 物{i}.屬1' for i in range(1, len(價) + 1))) + ' - m1')
    return '\n'.join(行) + '\n'

def 每項率合計(q):
    if not _開('每項率合計'):
        return None
    s = 正規(q)
    m = re.search(f"(?i)\\bit takes [A-Z][a-z]+ {N} hours to [a-z]+ an? ([a-z' ]+?) and {N} hours to [a-z]+ an? ([a-z' ]+?), how long does it take (?:him|her|them) to [a-z]+ {N} ([a-z' ]+?) and (?:{N}|one|1) ([a-z' ]+?)\\?$", s)
    if m:
        a1, a2, b1, b2 = (m.group(2), m.group(4), m.group(6), m.group(8))
        if not (_同(a1.split()[-1], b1.split()[-1]) and a1.split()[0] == b1.split()[0] and (a2.split()[0] == b2.split()[0])):
            return None
        n2 = _F(m.group(7)) if m.group(7) else Fraction(1)
        if len(_數(s)) != 4 + (1 if m.group(7) else 0):
            return None
        v = _F(m.group(1)) * _F(m.group(5)) + _F(m.group(3)) * n2
        return _ok(v, [f'短句：每個 {a1}＝{m.group(1)} h；每個 {a2}＝{m.group(3)} h', f'所求：{m.group(5)}×{m.group(1)}＋{n2}×{m.group(3)}'])
    率 = re.findall(f'(?i)\\bcan [a-z]+ {N} ([a-z ]+?) in an hour\\b', s)
    mh = re.search(f'(?i)\\bspends {N} hours [a-z]+ ([a-z ]+?) and {N} hours [a-z]+ ([a-z ]+?), how many pieces of [a-z]+ has (?:he|she) [a-z]+\\?$', s)
    if len(率) == 2 and mh and (len(_數(s)) == 4):
        if not (_同(率[0][1].split()[-1], mh.group(2).split()[-1]) and _同(率[1][1].split()[-1], mh.group(4).split()[-1])):
            return None
        v = _F(率[0][0]) * _F(mh.group(1)) + _F(率[1][0]) * _F(mh.group(3))
        return _ok(v, [f'短句：{率[0][1]} {率[0][0]}/h × {mh.group(1)} h', f'短句：{率[1][1]} {率[1][0]}/h × {mh.group(3)} h', f'所求：Σ＝{v}'])
    次 = _規語.值('週期·次數·字', '次')
    sh = re.findall(f"(?i)\\b{N}-point shots ({N} times|{_規語.編譯('週期·次數·字')})", s)
    if sh and re.search('(?i)how many points did (?:he|she) score\\b', s):
        tot, 用 = (Fraction(0), 0)
        for k, t, n in sh:
            c = _F(n) if n else Fraction(次[t.lower()])
            tot += _F(k) * c
            用 += 2 if n else 1
        if len(sh) >= 2 and 用 == len(_數(s)):
            return _ok(tot, ['短句：' + '；'.join((f'{k} 分×{t}' for k, t, _ in sh)), f'所求：Σ＝{tot}'])
    return None

def 乘積鏈(q):
    if not _開('乘積鏈'):
        return None
    s = 正規(q)
    m = re.search(f"(?i)\\bhad {N} ([a-z]+)\\b[^.]*\\. In each ([a-z]+), (?:he|she|they) [a-z]+ {N} ([a-z]+), each with {N} ([a-z]+)\\. What's the total number of ([a-z]+)\\b", s)
    if m and _同(m.group(2), m.group(3)) and _同(m.group(7), m.group(8)) and (len(_數(s)) == 3):
        v = _F(m.group(1)) * _F(m.group(4)) * _F(m.group(6))
        return _ok(v, [f'短句：each 全稱：{m.group(1)} {m.group(2)} × {m.group(4)} {m.group(5)} × {m.group(6)} {m.group(7)}', f'所求：{v}'])
    m = re.search(f'(?i)\\b[a-z]+ {N} (pounds|kg|kilograms) for {N} reps and does {N} sets\\. How much total weight\\b', s)
    if m and len(_數(s)) == 3:
        v = _F(m.group(1)) * _F(m.group(3)) * _F(m.group(4))
        return _ok(v, [f'短句：每下 {m.group(1)} {m.group(2)} × {m.group(3)} reps × {m.group(4)} sets', f'所求：{v}'])
    return None
族們 = (('部分補集', 部分補集), ('清單合計', 清單合計), ('關係網', 關係網), ('每日倍增', 每日倍增), ('乘積速率', 乘積速率), ('等量分送', 等量分送), ('繞圈合計', 繞圈合計), ('剩餘比例鏈', 剩餘比例鏈), ('單價清單', 單價清單), ('每項率合計', 每項率合計), ('乘積鏈', 乘積鏈))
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
