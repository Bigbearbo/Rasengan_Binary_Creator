# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 數詞 as _數詞表
旁路 = []

def 吐(題, 來源, 表):
    旁路.append({'題': 題, '來源': 來源, '表': 表})
    del 旁路[:-50]
改寫註 = []

def 註(原題, 值, 行們, 式):
    改寫註.append({'原題': 原題, '值': F(值), '行們': list(行們), '式': 式})
    del 改寫註[:-20]
_數字詞 = {**_數詞表.一到(12), 'fifteen': 15, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'hundred': 100, 'a dozen': 12, 'dozen': 12, 'half': F(1, 2), 'a third': F(1, 3), 'a quarter': F(1, 4)}
_數字詞.update(__import__('規則語言').值('運算·倍·字', '倍', 位置='倍數.事實旁路.數字詞'))

def 數集(s):
    out = {F(x.replace(',', '')) for x in re.findall('\\d[\\d,]*(?:\\.\\d+)?', s)}
    低 = s.lower()
    for w, v in _數字詞.items():
        if re.search(f'\\b{w}\\b', 低):
            out.add(F(v))
    return out

def 改寫可收(改題, 原題):
    if re.sub('\\s+', ' ', 改題).strip() == re.sub('\\s+', ' ', 原題).strip():
        return (True, [])
    原 = 數集(原題)
    用註 = []
    for v in 數集(改題) - 原:
        n = [z for z in 改寫註 if z['值'] == v]
        if len(n) != 1:
            return (False, [])
        用註.append(n[0])
    return (True, 用註)

def 寫死標(名詞, 標):
    try:
        from 常識 import 常識預設 as D
        return D.寫死標(名詞, 標)
    except Exception:
        return 標

def 名行(碼, 名詞, 標):
    t = 寫死標(名詞, 標)
    return f'名 {碼} = {名詞}' + (f' ; {t}' if t else '')

def 字(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'

def 線(expr):
    import sympy as sp
    expr = sp.expand(expr)
    syms = sorted(expr.free_symbols, key=str)
    if syms:
        try:
            if sp.Poly(expr, *syms).total_degree() > 1:
                return None
        except Exception:
            return None
    d = {}
    for s in syms:
        c = expr.coeff(s)
        if c.free_symbols:
            return None
        if c != 0:
            d[s] = F(str(c))
    k = expr.subs({s: 0 for s in syms})
    if k != 0:
        d[1] = F(str(k))
    return d

def _項(名, s):
    x = 名[s]
    return f'{x[1]}.{x[2]}' if x[0] == '格' else x[1]

def _式(名, d):
    out = ''
    for s, c in d.items():
        if s == 1:
            continue
        t = _項(名, s)
        a = abs(c)
        u = t if a == 1 else f'{字(a)} * {t}'
        out += (' - ' if c < 0 else ' + ') + u if out else ('-' if c < 0 else '') + u
    k = d.get(1, F(0))
    if k or not out:
        out += (' - ' if k < 0 else ' + ') + 字(abs(k)) if out else 字(k)
    return out

def 吐開():
    return __import__('os').environ.get('樣板吐表', '1') != '0'
_可分詞 = {'$', 'dollar', 'dollars', 'money', 'salary', 'meter', 'meters', 'liter', 'liters', 'gallon', 'gallons', 'pound', 'pounds', 'kilogram', 'kilograms', 'ton', 'tons', 'foot', 'feet', 'ounce', 'ounces', 'pizza', 'pie', 'cake'}

def _比字(p, 題):
    if 題:
        c = F(p) * 100
        if c.denominator == 1 and re.search(f'(?<![\\d.]){c.numerator}\\s*(?:%|percent\\b)', 題):
            return f'{c.numerator} / 100'
    return 字(F(p))

def 帳鏈表(步們, 來源, 主=None, 末=None, 問起=False, 原題=None, 起拆=None):
    m = re.match('^起點＝(\\S+) (.+)$', 步們[0])
    if not m:
        return None
    起, 物 = (m.group(1), m.group(2).strip())
    行 = [f'# 來源：{來源}（樣板旁路；帳鏈：一個時點一筆移轉）', f"名 人1 = {主 or '帳主'} ; 人", 名行('物1', 物, '可分' if 物.lower() in _可分詞 or 物.lower().split()[-1] in _可分詞 else '可數 不可分')]
    if 起拆 and 起 != 'S' and (F(起拆[0]) * F(起拆[1]) == F(起)):
        行 += [名行('物0', 起拆[2], '可數 不可分'), f't0 量(人1, 物0, {字(F(起拆[0]))})', f't0 比較(人1.物1@t0, 人1.物0@t0, 量, 倍 {字(F(起拆[1]))})   # 關=每份']
    elif 起 != 'S':
        行.append(f't0 量(人1, 物1, {字(F(起))})')
    elif 末 is None:
        return None
    k = 0
    for x in 步們[1:]:
        x = x.strip()
        k += 1
        前 = f'人1.物1@t{k - 1}'
        if (mm := re.match('^＋ ([\\d./]+)(?:（.*）)?$', x)):
            行.append(f't{k} 移轉(外 -> 人1, 物1, {字(F(mm.group(1)))})')
        elif (mm := re.match('^− ([\\d./]+)×([\\d./]+)＝[\\d./]+（each）$', x)):
            行.append(f't{k} 移轉(人1 -> 外, 物1, {字(F(mm.group(1)))} * {字(F(mm.group(2)))})')
        elif (mm := re.match('^− ([\\d./]+)×(起點|現帳)(?:\\([\\d./]+\\))?$', x)):
            基 = '人1.物1@t0' if mm.group(2) == '起點' else 前
            行.append(f't{k} 移轉(人1 -> 外, 物1, {_比字(mm.group(1), 原題)} * {基})')
        elif (mm := re.match('^− ([\\d./]+)$', x)):
            行.append(f't{k} 移轉(人1 -> 外, 物1, {字(F(mm.group(1)))})')
        else:
            return None
    if 末 is not None:
        行.append(f't{k} 量(人1, 物1, {字(F(末))})')
    行.append(f"問 人1.物1@{('t0' if 問起 else f't{k}')}")
    return '\n'.join(行) + '\n'

def 吐帳鏈(*a, **kw):
    try:
        if not 吐開():
            return
        題, 來源, 步們 = a[:3]
        表 = 帳鏈表(步們, 來源, **kw)
        if 表:
            吐(題, 來源, 表)
    except Exception:
        pass

def _拆量開():
    import os
    return os.environ.get('拆量旁路', '1') != '0'

def _拆量值(字串):
    s = str(字串).strip().lower().lstrip('$').replace(',', '')
    if re.fullmatch('\\d+(?:\\.\\d+)?', s):
        return F(s)
    v = _數字詞.get(s)
    return F(v) if isinstance(v, (int, F)) else None

def _拆量根(字):
    w = str(字 or '').strip().lower().split()
    w = w[-1] if w else ''
    if len(w) > 3 and w.endswith('ies'):
        return w[:-3] + 'y'
    if len(w) > 4 and w.endswith(('ches', 'shes', 'xes', 'sses')):
        return w[:-2]
    return w[:-1] if len(w) > 3 and w.endswith('s') and (not w.endswith('ss')) else w

def 拆量列們(題文):
    import 子句拆 as _子
    import 拆量 as _量
    out = []
    for s in re.split('(?<=[.!])\\s+', str(題文).strip()):
        s = s.strip()
        if not s or s.endswith('?'):
            continue
        for c in _子.拆(s)[0]:
            短, 記 = _量.拆(c)
            if 記:
                out += 記
                continue
            R = _量.G.讀句(c.strip().rstrip('.'))
            動 = next((i for i, r in enumerate(R) if r['詞性'] in ('v', '助')), None)
            if 動 is None:
                continue
            主 = ' '.join((r['原字'] for r in R[:動] if not _量._是數(r)))
            for 始, _b, 值, 物, 尾 in _量._組們(R, 0, len(R)):
                out.append({'主': 主 if 始 > 動 else '', '動': R[動]['原字'], '值': 值, '物': 物 or ('dollar' if 值.startswith('$') else ''), '尾': 尾})
    return out

def 拆量表(題文):
    if not _拆量開():
        return None
    import 關係列
    if 關係列.開():
        return 關係列.表(題文)[0]
    import 概念詞
    q = re.sub('\\s+', ' ', str(題文)).strip()
    句們 = re.split('(?<=[.!?])\\s+', q)
    問句 = next((s for s in reversed(句們) if s.endswith('?') or re.match('(?i)(?:how|what)\\b', s)), None)
    if not 問句:
        return None
    if re.search(f"\\b(?:{概念詞.正規('比較·差')}|{概念詞.正規('運算·每')})\\b", 問句, re.I):
        return None
    列們 = [r for r in 拆量列們(' '.join((s for s in 句們 if s != 問句))) if _拆量值(r['值']) is not None and r['物']]
    if not 列們:
        return None
    m = re.search('(?i)\\bhow (?:many|much)\\s+((?:[a-z\\-]+\\s+){0,2}?[a-z\\-]+?)(?=\\s+(?:do|does|did|is|are|was|were|will|can|could|would|should|has|have|had|in|of|on|at|for)\\b|\\?|$)', 問句)
    目 = _拆量根(m.group(1)) if m else None
    錢 = (not 目 or 目 in ('money', 'dollar')) and re.search('(?i)\\bmoney\\b|\\bdollars?\\b|\\bspen[dt]|\\bcosts?\\b|\\bpa(?:y|ys|id)\\b|\\bhow much\\b', 問句)
    中 = [i for i, r in enumerate(列們) if (r['值'].startswith('$') or _拆量根(r['物']) in ('dollar', 'cent') if 錢 else 目 and _拆量根(r['物']) == 目)]
    if not 中:
        return None
    用 = [_拆量值(r['值']) for r in 列們]
    if any((v not in 用 for v in 數集(q))):
        return None
    主號, 物號, 行, 格們, 見 = ({}, {}, ['# 來源：拆量旁路（十七任；子句拆／拆量 列 → 量；只量不動答）'], [], set())
    代 = {'he', 'she', 'they', 'it', 'his', 'her', 'their', 'its'}
    前主 = ''
    for i, r in enumerate(列們):
        主 = r['主'].strip() or 前主 or '帳主'
        if 主.lower() in 代:
            主 = 前主 or '帳主'
        前主 = 主
        物 = _拆量根(r['物']) or 'dollar'
        if 物 not in 物號:
            物號[物] = f'物{len(物號) + 1}'
            行.append(f"名 {物號[物]} = {r['物'] or 物} ; 可數 不可分")
        鍵 = 主.lower()
        while (鍵, 物) in 見:
            鍵 += "'"
        見.add((鍵, 物))
        主號[鍵] = f'人{len(主號) + 1}'
        行.append(f'名 {主號[鍵]} = {主} ; 物體')
        行.append(f"t0 量({主號[鍵]}, {物號[物]}, {字(_拆量值(r['值']))})")
        if i in 中:
            格們.append(f'{主號[鍵]}.{物號[物]}@t0')
    行.append('問 ' + ' + '.join(格們))
    return '\n'.join(行) + '\n'

def 吐表(*a, **kw):
    try:
        if not 吐開():
            return
        題, 來源, f = a[:3]
        表 = f()
        if 表:
            吐(題, 來源, 表)
    except Exception:
        pass

def 關係行(expr, 名, 時, 什麼, 先=None):
    d = 線(expr)
    if d is None:
        return None
    vs = [s for s in d if s != 1]
    k = d.get(1, F(0))
    if not vs:
        return None
    if len(vs) == 1:
        s = vs[0]
        v = -k / d[s]
        x = 名[s]
        if x[0] == '量':
            return ('值', x[1], v)
        return ('行', f'{時} 量({x[1]}, {x[2]}, {字(v)})')
    if len(vs) == 2:
        a, b = vs
        if 先 is not None and b == 先:
            a, b = (b, a)
        ca, cb = (d[a], d[b])

        def 側(s):
            x = 名[s]
            return x[1] if x[0] == '格' and x[2] == 什麼 else _項(名, s)
        if k == 0 and -cb / ca > 0:
            return ('行', f'{時} 比較({側(a)}, {側(b)}, {什麼}, 倍 {字(-cb / ca)})')
        if ca == -cb:
            return ('行', f'{時} 比較({側(a)}, {側(b)}, {什麼}, 差 {字(-k / ca)})')
    正 = {s: c for s, c in d.items() if c > 0}
    負 = {s: -c for s, c in d.items() if c < 0}
    if not 正:
        正, 負 = (負, 正)
    if not 負:
        return ('行', f'{時} 加總(0, {_式(名, 正)})')
    return ('行', f"{時} 加總({_式(名, 正)}, {', '.join((_式(名, {s: c}) for s, c in 負.items()))})")
