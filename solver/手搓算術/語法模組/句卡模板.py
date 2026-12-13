# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re
import sys
from fractions import Fraction
from pathlib import Path
import 數詞 as _數詞表
HERE = Path(__file__).resolve().parent
表檔 = HERE / '句卡模板表.json'
for _a in sys.argv:
    if _a.startswith('--句卡表='):
        表檔 = HERE / _a.split('=', 1)[1]

def 開():
    if '--不要句卡模板' in sys.argv:
        return False
    if os.environ.get('句卡模板') == '1':
        return True
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get('句卡模板_開', 0)))
    except Exception:
        return False
_TOK = re.compile("\\d+/\\d+|\\$?\\d[\\d,]*(?:\\.\\d+)?%?|[A-Za-z]+(?:-[A-Za-z]+)*|['’]s\\b|[,;:]")
_數詞 = {**_數詞表.一到(19), **_數詞表.十, 'hundred': 100, 'thousand': 1000}
_量詞 = {'half': Fraction(1, 2), 'twice': Fraction(2), 'double': Fraction(2), 'thrice': Fraction(3), 'triple': Fraction(3), 'quarter': Fraction(1, 4), 'third': Fraction(1, 3), 'once': Fraction(1)}
_代 = {'he', 'she', 'him', 'her', 'his', 'hers', 'himself', 'herself'}
_不規則 = {'bought': 'buy', 'sold': 'sell', 'gave': 'give', 'spent': 'spend', 'paid': 'pay', 'ate': 'eat', 'made': 'make', 'took': 'take', 'got': 'get', 'had': 'have', 'has': 'have', 'is': 'be', 'are': 'be', 'was': 'be', 'were': 'be', 'am': 'be', 'found': 'find', 'lost': 'lose', 'won': 'win', 'drank': 'drink', 'grew': 'grow', 'kept': 'keep', 'brought': 'bring', 'began': 'begin', 'ran': 'run', 'rode': 'ride', 'drove': 'drive', 'wrote': 'write', 'read': 'read', 'sent': 'send', 'caught': 'catch', 'threw': 'throw', 'flew': 'fly', 'swam': 'swim', 'saw': 'see', 'went': 'go', 'came': 'come', 'left': 'leave', 'put': 'put', 'cut': 'cut', 'built': 'build', 'taught': 'teach', 'earned': 'earn', 'does': 'do', 'did': 'do', 'an': 'DET', 'a': 'DET', 'the': 'DET', '’s': "'s", 'his': 'POSS', 'their': 'POSS', 'its': 'POSS', 'my': 'POSS', 'our': 'POSS'}
_句首常字 = set('how what which who whom whose when where why after before then now one two three four five six seven eight nine ten\nhis her their our my its these those some all both half there here today tomorrow yesterday during while since once\nunfortunately however also finally next later first second third meanwhile together altogether instead if in on at for\neach every the a an this that it he she they we i you mr mrs ms dr so but and or as by with from of to'.split())
_X禁 = set('than more less fewer as and or but if when each per every how many much what is are was were be been being has have had\ndo does did will would can could should to from for on in at by with his her their its my our he she they it we i you that this\nthese those which who whom then so not no all some only also just very twice half times there here'.split())
_虛字 = {'also', 'just', 'really', 'actually', 'even', 'still', 'currently', 'already'}

def 切(s):
    out = []
    for m in _TOK.finditer(s):
        t = m.group(0)
        lw = t.lower()
        if lw in _虛字:
            continue
        if re.match('\\d+/\\d+$', t):
            a, b = t.split('/')
            out.append((t, 'N', {Fraction(int(a), int(b))}))
        elif re.match('\\$?\\d', t):
            x = t.lstrip('$').rstrip('%').replace(',', '')
            try:
                v = Fraction(x)
            except Exception:
                out.append((t, 'W', None))
                continue
            out.append((t, 'N', {v / 100, v} if t.endswith('%') else {v}))
        elif lw in _數詞:
            out.append((t, 'N', {Fraction(_數詞[lw])}))
        elif t[:1].isupper() and len(out) > 0 or (t[:1].isupper() and lw not in _句首常字):
            out.append((t, 'C', None))
        elif t in ',;:':
            out.append((t, 'S', None))
        else:
            out.append((t, 'W', None))
    return out

def _單(x):
    x = x.lower()
    if len(x) > 4 and x.endswith('ies'):
        return x[:-3] + 'y'
    if len(x) > 5 and x.endswith('ves'):
        return x[:-3] + 'f'
    if len(x) > 4 and x.endswith(('sses', 'xes', 'ches', 'shes', 'zes', 'oes')):
        return x[:-2]
    if len(x) > 3 and x.endswith('s') and (not x.endswith(('ss', 'us', 'is'))):
        return x[:-1]
    return x
_概念表 = None

def _概念():
    global _概念表
    if _概念表 is None:
        m = {}
        try:
            d = json.loads((HERE / '知識庫' / '概念說法.json').read_text(encoding='utf-8'))
            for c in d.get('概念', []):
                for w in (c.get('說法') or {}).get('en', []):
                    if ' ' not in w:
                        m.setdefault(_原形0(w), set()).add(c['概念'])
        except Exception:
            pass
        _概念表 = {w: next(iter(cs)) for w, cs in m.items() if len(cs) == 1 and w not in ('be', 'DET', 'POSS')}
    return _概念表

def 原形(w):
    x = _原形0(w)
    c = _概念().get(x)
    return f'〈{c}〉' if c else x

def _原形0(w):
    lw = w.lower()
    if lw in _不規則:
        return _不規則[lw]
    if len(lw) > 4 and lw.endswith('ing'):
        return lw[:-3]
    if len(lw) > 3 and lw.endswith('ied'):
        return lw[:-3] + 'y'
    if len(lw) > 3 and lw.endswith('ed'):
        return lw[:-2] if not lw.endswith('eed') else lw[:-1]
    return _單(lw)
_格 = re.compile('(?<=[(,\\[·])(\\s*)([^(),\\[\\]·]+?)(\\s*)(?=[),\\]·])')

def 卡本體(line):
    b = re.sub('\\s*"(?:[^"\\\\]|\\\\.)*"\\s*(#\\s*\\S+)?\\s*$', '', str(line).strip())
    b = re.sub('\\s*#\\s*\\S+\\s*$', '', b)
    return b.rstrip('. ').strip()

def _是數(a):
    return re.fullmatch('-?\\d+(?:\\.\\d+)?(?:/\\d+)?', a.strip()) is not None

def _值(a):
    try:
        return Fraction(a.strip())
    except Exception:
        return None

def 主體(全句, 句號):
    for k in range(句號 - 1, 0, -1):
        for t, kind, _ in 切(全句[k - 1]):
            if kind == 'C' and t.lower() not in _句首常字 and (not t.isupper()):
                return t.lower()
    return None

def _找片(ws, toks, 用):
    n = len(ws)
    key = [_單(w) for w in ws]
    for i in range(len(toks) - n + 1):
        if any(用[i:i + n]):
            continue
        if all((toks[i + k][1] in ('W', 'C') and _單(toks[i + k][0]) == key[k] for k in range(n))):
            return (i, i + n)
    return None
卡字面 = set()
通配 = True
_留字 = _X禁 | {'there', 'be', 'DET', 'POSS', 'time', 'times', 'each', 'per', 'every', 'than', 'more', 'less', 'fewer', 'many', 'much', 'twice', 'half', 'of', 'in', 'on', 'for', 'to', 'from', 'with', 'at', 'by', 'and', 'or', 'but', 'if', 'when', 'after', 'before', 'then', 'now', 'left', 'total', 'not', 'no', 'never', 'only', 'rest', 'remain', 'remaining', 'first', 'second', 'third', 'last', 'next', 'day', 'week', 'month', 'year', 'hour', 'minute', "'s", ',', ';', ':', 'cost', 'price', 'sell', 'buy', 'pay', 'spend', 'earn', 'give', 'get', 'take', 'lose', 'save', 'need', 'want', 'make', 'use', 'eat', 'start', 'end', 'same', 'old', 'young', 'tall', 'short', 'long', 'heavy', 'light', 'fast', 'slow', 'far', 'big', 'small', 'wide', 'high', 'low', 'deep', 'expensive', 'cheap', 'away', 'late', 'early', 'double', 'triple', 'thrice', 'quarter', 'percent', 'dozen', 'pair'}

def _要留(x):
    if x.startswith('〈') or x.startswith('{'):
        return True
    return any((a in _留字 or (a.endswith('er') and len(a) > 3) or a.endswith('est') for a in x.split('|')))

def 卡上沒寫的字(句, 卡行):
    toks = 切(句)
    out = set()
    for line in 卡行:
        for m in _格.finditer(卡本體(line)):
            a = m.group(2).strip()
            if not a or a in ('-', '?', '？', '—', '名值') or _是數(a):
                continue
            ws = re.findall('[A-Za-z]+(?:-[A-Za-z]+)*', a)
            if ws and (not _找片(ws, toks, [None] * len(toks))):
                out.add(a.lower())
    return out

def 前文主(前文行):
    for ln in reversed(前文行 or []):
        m = re.match('\\s*(?:\\d+\\.\\s*)?[a-zA-Z_]+\\(\\s*([^(),]+?)\\s*,', str(ln))
        if m and m.group(1) not in ('-', '名值', '?'):
            return m.group(1).lower()
    return None
_物停 = _X禁 | {'each', 'per', 'every', 'apiece', 'a', 'an', 'the', 'of', 'more', 'less', 'fewer', 'times', 'time', 'percent', 'dollar', 'dollars', 'cent', 'cents', 'buck', 'bucks', 'year', 'years', 'old'}
_物快取 = {}
前文物開 = True
_不規則複數 = {'feet': 'foot', 'teeth': 'tooth', 'children': 'child', 'people': 'person', 'men': 'man', 'women': 'woman', 'mice': 'mouse', 'geese': 'goose'}

def _單2(w):
    w = w.lower()
    return _不規則複數.get(w) or _單(w)

def _片(ws):
    return ' '.join(ws[:-1] + [_單2(ws[-1])]) if ws else ''

def 計數名(s):
    s = str(s)
    if s in _物快取:
        return _物快取[s]
    toks = 切(s.rstrip(' .?!'))
    out = []
    for i, (t, k, _) in enumerate(toks):
        if k != 'N' or t.startswith('$'):
            continue
        run = []
        for t2, k2, _ in toks[i + 1:i + 4]:
            if k2 != 'W' or t2.lower() in _物停:
                break
            run.append(t2.lower())
        if not run:
            continue
        d = {'頭': _單2(run[-1]), '片': _片(run)}
        j = i + 1 + len(run)
        if j + 1 < len(toks) and toks[j][0].lower() == 'of':
            r2 = []
            for t2, k2, _ in toks[j + 1:j + 4]:
                if k2 != 'W' or t2.lower() in _物停:
                    break
                r2.append(t2.lower())
            if r2:
                d['尾'] = _片(r2)
                d['全'] = d['片'] + ' of ' + d['尾']
        if all((d != x for x in out)):
            out.append(d)
    _物快取[s] = out
    return out

def 前文物(全句, 句號, 句=None):
    c = []
    for k in range(1, 句號):
        if k - 1 < len(全句 or []):
            for d in 計數名(全句[k - 1]):
                if all((d.get('全', d['片']) != x.get('全', x['片']) for x in c)):
                    c.append(d)
    if 句:
        這 = {_單2(t) for t, k, _ in 切(句) if k in ('W', 'C')}
        c = [d for d in c if d['頭'] not in 這 and d.get('尾', '').split(' ')[-1] not in 這]
    return c

def _物式(a, 候):
    x = _片(a.lower().split())
    return [(f, i) for i, d in enumerate(候) for f in ('全', '片', '尾', '頭') if d.get(f) == x]

def 抽(句, 卡行, 全句, 句號, 整題, 前文行=None):
    toks = 切(句.rstrip(' .?!'))
    物候 = 前文物(全句, 句號, 句)
    用 = [None] * len(toks)
    槽, 卡模 = ({}, [])
    nN = nX = 0
    整小 = 整題.lower()
    pro = 主體(全句, 句號)
    前主 = 前文主(前文行)
    有代 = any((t.lower() in _代 for t, _, _ in toks))
    for line in 卡行:
        body = 卡本體(line)
        out, last = ([], 0)
        for m in _格.finditer(body):
            a = m.group(2).strip()
            out.append(body[last:m.start(2)])
            last = m.end(2)
            if a in ('-', '?', '？', '—', '') or a == '名值':
                out.append(a)
                continue
            if _是數(a):
                v = _值(a)
                if v is None:
                    return (None, '數怪')
                neg = v < 0
                av = -v if neg else v
                hit = next((i for i, (t, k, vs) in enumerate(toks) if k == 'N' and 用[i] is None and (av in vs)), None)
                if hit is None:
                    hit = next((i for i, (t, k, vs) in enumerate(toks) if k == 'N' and av in (vs or ())), None)
                if hit is None:
                    if any((t.lower() in _量詞 and _量詞[t.lower()] == av for t, _, _ in toks)):
                        out.append(a)
                        continue
                    return (None, '數找不到')
                if 用[hit] is None:
                    nm = f'N{nN}'
                    nN += 1
                    用[hit] = nm
                    t = toks[hit][0]
                    fmt = 'pct' if t.endswith('%') and a.endswith('/100') else 'pctv' if t.endswith('%') and av < 1 else 'v'
                    槽[nm] = {'種': 'N', '格式': fmt}
                nm = 用[hit]
                out.append(('-' if neg else '') + '{' + nm + '}')
                continue
            ws = re.findall("[A-Za-z]+(?:-[A-Za-z]+)*|['’]s", a)
            if not ws or (len(ws) != len(a.split()) and "'" not in a):
                return (None, '格有怪字')
            same = next((n for n, d in 槽.items() if d.get('字') == a.lower()), None)
            if same:
                out.append('{' + same + '}')
                continue
            sp = _找片(ws, toks, 用)
            if sp:
                i, j = sp
                kind = 'P' if all((toks[x][1] == 'C' for x in range(i, j))) else 'X'
                nm = f'{kind}{nX}'
                nX += 1
                for x in range(i, j):
                    用[x] = nm
                槽[nm] = {'種': kind, '字': a.lower(), '來源': '這句'}
                out.append('{' + nm + '}')
                continue
            if pro and a.lower() == pro and 有代 or (前主 and a.lower() == 前主):
                槽['R'] = {'種': 'R', '字': a.lower(), '來源': '前文'}
                out.append('{R}')
                continue
            if a.lower() in 卡字面:
                out.append(a)
                continue
            if 前文物開 and (式 := _物式(a, 物候)):
                if len(物候) != 1:
                    return (None, '前文物多候選')
                if 'O' in 槽 and 槽['O']['式'] != 式[0][0]:
                    return (None, '前文物兩種寫法')
                槽['O'] = {'種': 'O', '字': a.lower(), '式': 式[0][0], '來源': '前文'}
                out.append('{O}')
                continue
            if re.search('\\b' + re.escape(a.lower()) + '\\b', 整小) or any((len(w) > 3 and re.search('\\b' + re.escape(_單(w)), 整小) for w in a.lower().split())):
                return (None, '格靠前文的物')
            out.append(a)
        out.append(body[last:])
        卡模.append(''.join(out))
    句模 = []
    prev = None
    for i, (t, k, _) in enumerate(toks):
        if 用[i]:
            if 用[i] != prev:
                句模.append('{' + 用[i] + '}')
            prev = 用[i]
            continue
        prev = None
        if k == 'N':
            return (None, '句裡有數沒用到')
        句模.append(t.lower() if k == 'S' else 原形(t))
    if not any((x.startswith('{') for x in 句模)):
        return (None, '沒有槽')
    if 通配:
        g = []
        for x in 句模:
            y = x if x.startswith('{') or _要留(x) else '*'
            if not (y == '*' and g and (g[-1] == '*')):
                g.append(y)
        句模 = g
    return ((tuple(句模), tuple(卡模), {n: d.get('來源', '這句') for n, d in 槽.items()}, {n: d for n, d in 槽.items()}), None)

def _對(模, toks, i=0, k=0, env=None, out=None, 上限=8):
    env = env or {}
    if out is None:
        out = []
    if len(out) >= 上限:
        return out
    if k == len(模):
        if i == len(toks):
            out.append(dict(env))
        return out
    el = 模[k]
    if el == '*':
        for n in range(0, 4):
            if n and (i + n > len(toks) or toks[i + n - 1][1] in ('N', 'S') or _要留(原形(toks[i + n - 1][0]))):
                break
            _對(模, toks, i + n, k + 1, env, out, 上限)
        return out
    if el.startswith('{') and el.endswith('}') and (len(el) > 2):
        nm = el[1:-1]
        kind = nm[0]
        if nm in env:
            st, en = (env[nm][1], env[nm][2])
            w = [t[0].lower() for t in toks[st:en]]
            n = en - st
            if [t[0].lower() for t in toks[i:i + n]] == w:
                _對(模, toks, i + n, k + 1, env, out, 上限)
            return out
        if kind == 'N':
            if i < len(toks) and toks[i][1] == 'N':
                env[nm] = (toks[i], i, i + 1)
                _對(模, toks, i + 1, k + 1, env, out, 上限)
                del env[nm]
            return out
        maxw = 3 if kind == 'P' else 5
        for n in range(1, maxw + 1):
            if i + n > len(toks):
                break
            seg = toks[i:i + n]
            if kind == 'P':
                if not all((t[1] == 'C' for t in seg)):
                    break
            else:
                if not all((t[1] in ('W',) for t in seg)):
                    break
                if seg[0][0].lower() in _X禁 or seg[-1][0].lower() in _X禁 or any((t[0].lower() in _X禁 and t[0].lower() not in ('of',) for t in seg)):
                    break
            env[nm] = (seg, i, i + n)
            _對(模, toks, i + n, k + 1, env, out, 上限)
            del env[nm]
        return out
    if i < len(toks):
        t, kd, _ = toks[i]
        w = t.lower() if kd == 'S' else 原形(t)
        if kd != 'N' and (w == el or ('|' in el and w in el.split('|'))):
            _對(模, toks, i + 1, k + 1, env, out, 上限)
    return out

def _數字(v):
    v = Fraction(v)
    return str(v.numerator) if v.denominator == 1 else f'{float(v):g}' if (v * 100).denominator == 1 else f'{v.numerator}/{v.denominator}'

def _填(卡模, 槽, env, r字, o候=None):
    vals = {}
    for nm, d in 槽.items():
        if nm == 'R':
            if not r字:
                return None
            vals[nm] = r字
            continue
        if nm == 'O':
            if not o候 or len(o候) != 1 or (not o候[0].get(d.get('式', '頭'))):
                return None
            vals[nm] = o候[0][d.get('式', '頭')]
            continue
        if nm not in env:
            return None
        x = env[nm][0]
        if d['種'] == 'N':
            t, _, vs = x
            if d['格式'] == 'pct':
                raw = t.lstrip('$').rstrip('%').replace(',', '')
                vals[nm] = f'{_數字(Fraction(raw))}/100'
            elif d['格式'] == 'pctv':
                vals[nm] = _數字(min(vs))
            else:
                vals[nm] = _數字(max(vs)) if t.endswith('%') else _數字(next(iter(vs)))
        else:
            ws = [t[0] for t in x]
            if d['種'] == 'X':
                ws = ws[:-1] + [_單(ws[-1])] if not re.search('\\bof\\b', ' '.join(ws)) else [_單(w) if j == [y.lower() for y in ws].index('of') - 1 else w for j, w in enumerate(ws)]
            vals[nm] = ' '.join((w.lower() for w in ws))
    try:
        return [re.sub('\\{(\\w+)\\}', lambda m: vals[m.group(1)], c) for c in 卡模]
    except KeyError:
        return None
_K = None

def 拆(句):
    global _K
    s = str(句).strip()
    m = re.match('\\s*(?:if|when|given that|assuming)\\s+(.+?),\\s*(?:how|what|which|who)\\b', s, flags=re.I)
    if m:
        return [m.group(1).strip() + '.']
    if s.rstrip().endswith('?'):
        return [s]
    try:
        if _K is None:
            import 構式讀題 as K
            _K = K
        return _K.atomize(s) or [s]
    except Exception:
        return [s]

def 有量(子句):
    return any((k == 'N' or t.lower() in _量詞 for t, k, _ in 切(子句)))

def 配行(子們, 卡行):
    if len(子們) == 1:
        return [list(卡行)]
    vals = [set().union(*([vs for _, k, vs in 切(z) if k == 'N'] or [set()])) for z in 子們]
    out = [[] for _ in 子們]
    last = None
    for line in 卡行:
        body = 卡本體(line)
        ns = [abs(v) for a in re.findall('(?<![\\w.])-?\\d+(?:\\.\\d+)?(?:/\\d+)?(?![\\w])', body) if (v := _值(a)) is not None]
        ns = [v for v in ns if v not in (0, 1)]
        if not ns:
            if last is None:
                return None
            out[last].append(line)
            continue
        hit = [i for i, vs in enumerate(vals) if all((v in vs for v in ns))]
        if len(hit) != 1:
            return None
        out[hit[0]].append(line)
        last = hit[0]
    return out
_表 = None

def 表():
    global _表
    if _表 is None:
        _表 = json.loads(表檔.read_text(encoding='utf-8'))['模板'] if 表檔.exists() else []
    return _表

def 讀詳(句, 全句, 句號, 模板們=None, 前文行=None, 拆開=True):
    d = _讀一(句, 全句, 句號, 模板們, 前文行)
    if d is not None or not 拆開:
        return d
    子們 = 拆(句)
    if len(子們) == 1 and 子們[0].rstrip(' .') == str(句).strip().rstrip(' .?!'):
        return None
    行, 模, 來 = ([], [], {})
    for z in 子們:
        if not 有量(z):
            continue
        dz = _讀一(z, 全句, 句號, 模板們, 前文行)
        if not dz or '行' not in dz:
            return None
        行 += dz['行']
        模.append(dz['模板'])
        來.update(dz['來源'])
    if not 行:
        return None
    return {'行': 行, '模板': ' ／ '.join(模), '來源': 來, '子句': 子們}
_保留字 = re.compile("\\b(not|never|won't|wouldn't|will|would|might|could|should|unless|suppose|supposed)\\b|n't\\b", re.I)

def _讀一(句, 全句, 句號, 模板們=None, 前文行=None):
    if _保留字.search(str(句)):
        return None
    toks = 切(str(句).rstrip(' .?!'))
    r字 = 前文主(前文行) or (主體(全句, 句號) if 全句 else None)
    o候 = 前文物(全句, 句號, str(句)) if 全句 else []
    got = []
    for tp in 模板們 if 模板們 is not None else 表():
        envs = _對(tp['句'], toks)
        if not envs:
            continue
        outs = {tuple(o) for e in envs if (o := _填(tp['卡'], tp['槽'], e, r字, o候)) is not None}
        if len(outs) != 1:
            continue
        got.append((tp, list(next(iter(outs)))))
    if not got:
        return None
    if len({tuple(g[1]) for g in got}) > 1:
        return {'衝突': [g[1] for g in got]}
    tp, lines = got[0]
    來源 = dict(tp.get('來源', {}))
    if 'R' in 來源:
        來源['R'] = f'前文（{r字}）'
    if 'O' in 來源:
        來源['O'] = f"前文（{o候[0].get(tp['槽']['O'].get('式', '頭'))}）"
    return {'行': lines, '模板': ' '.join(tp['句']), '來源': 來源}

def 讀(句, 全句=None, 句號=1, 模板們=None, 前文行=None):
    d = 讀詳(句, 全句 or [句], 句號, 模板們, 前文行)
    if not d or '行' not in d:
        return None
    return d['行']
