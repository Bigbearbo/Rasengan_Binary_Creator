# -*- coding: utf-8 -*-
from __future__ import annotations
import copy
import itertools
import json
import re
import sys
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_REPAIR_FORCE = {'R1': 1, 'R2': 0, 'R3': 1, 'R4': 0, 'R5': 0}
順序 = ('R2', 'R5', 'R4', 'R1', 'R3')

def _r5_預設():
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return int(團隊參數.get('讀法修補R5單位猜測', 0))
    except Exception:
        return 0
_REPAIR_FORCE['R5'] = _r5_預設()
分支上限 = 8
OUTD = HERE / '讀法修補'
WHO = 'Claude子代理（#350 讀法修補器）'
S = R = B = None

def setup():
    global S, R, B
    import 缺一塊全掃 as _S
    if _S.R is None:
        _S.setup()
    S, R, B = (_S, _S.R, _S.B)
    return S

def 讀行(body):
    P = R.解析
    b = (body or '').strip().strip('`').strip()
    if not b:
        return None
    k = P._body_end(b)
    try:
        s, rest = P._expr(P._en_to_zh_punct(b[:k]), True)
    except Exception:
        return None
    if rest.strip() or not isinstance(s, dict):
        return None
    return s

def 寫行(s):
    return R.解析._one(s, True) + '.'

def 完整(s):
    t = copy.deepcopy(s)
    try:
        return None if R.解析.check(t) else t
    except Exception:
        return None

def W(x):
    return B.word(x) if isinstance(x, str) and x not in B.NONE and (x != '？') and (B.num(x) is None) else None

def _atoms(x, out):
    if isinstance(x, dict):
        for y in x.get('參數', []):
            _atoms(y, out)
    elif isinstance(x, list):
        for y in x:
            _atoms(y, out)
    elif isinstance(x, str):
        w = W(x)
        if w and x not in ('起', '現在', '全部'):
            out.add(w)
    return out

def _lits(x):
    return R.literals(x)
_評快取 = {}

def 評(sents, lines):
    key = (tuple(sents), tuple(lines))
    if key in _評快取:
        return _評快取[key]
    reply = '\n'.join((f'#{n}: {b}' for n, b in lines))
    try:
        objs, rows = R.build(sents, reply)
        e = S.evaluate(sents, objs)
    except RecursionError:
        e, rows = ({'status': 'refused', 'value': None, '拒答原因': '例外：解析遞迴', 'lines': [], 'objs': []}, [])
    e = {'status': e['status'], 'value': e.get('value'), '拒答原因': e.get('拒答原因'), 'lines': e.get('lines') or []}
    if len(_評快取) > 30000:
        _評快取.clear()
    _評快取[key] = e
    return e
_過守門快取 = {}

def 過守門(sents, n, body):
    key = (tuple(sents), n, body)
    if key not in _過守門快取:
        try:
            _, rows = R.build(sents, f'#{n}: {body}')
            _過守門快取[key] = bool(rows) and (not rows[0].get('守門'))
        except RecursionError:
            _過守門快取[key] = False
    return _過守門快取[key]

def 事實(sents, lines):
    out = []
    for i, (n, b) in enumerate(lines):
        if not 1 <= n <= len(sents):
            continue
        s = 讀行(b)
        if not s or s['概念'] in ('問題', '未讀'):
            continue
        f = 完整(s)
        if f and 過守門(sents, n, b):
            out.append((i, n, f))
    return out

def _換(s, path, new):
    t = copy.deepcopy(s)
    x = t
    for k in path[:-1]:
        x = x['參數'][k] if isinstance(x, dict) else x[k]
    if isinstance(x, dict):
        x['參數'][path[-1]] = new
    else:
        x[path[-1]] = new
    return t

def _走(x, path=()):
    if isinstance(x, dict):
        yield (path, x)
        for k, y in enumerate(x.get('參數', [])):
            yield from _走(y, path + (k,))
    elif isinstance(x, list):
        for k, y in enumerate(x):
            yield from _走(y, path + (k,))

def gen_R1(sents, lines):
    facts = 事實(sents, lines)
    durs = [(n, f) for _, n, f in facts if f['概念'] == '時段']
    out = []
    for i, (n, b) in enumerate(lines):
        if not 1 <= n <= len(sents):
            continue
        s = 讀行(b)
        if not s or s['概念'] != '問題' or (not s.get('參數')):
            continue
        q = 完整(s)
        if not q:
            continue
        fixes = []

        def inspect(node):
            if not isinstance(node, dict):
                return (node, None)
            c, a = (node['概念'], node.get('參數', []))
            if c == '時段':
                if len(a) != 4:
                    return (node, None)
                who, act, length, unit = a
                if unit == '？':
                    if node.get('變種') == 3 and act in B.NONE:
                        act, length = (length, '？')
                    if length != '？' or not all((isinstance(x, str) and x not in B.NONE and (B.num(x) is None) and (not B.is_unknown(x)) for x in (who, act))):
                        return (node, None)
                    hits = [(fn, f) for fn, f in durs if (B.word(f['參數'][0]), B.word(f['參數'][1])) == (B.word(who), B.word(act))]
                    if len(hits) != 1:
                        return (node, None)
                    fn, f = hits[0]
                    u = B.word(f['參數'][3]) if isinstance(f['參數'][3], str) else None
                    if u not in B.TIME_UNITS:
                        return (node, None)
                    fixes.append({'引用': f'duration({who}, …, ?)', '補單位': u, '依據事實': 寫行(f), '事實句號': fn, '原文': sents[fn - 1]})
                    nn = {'概念': '時段', '參數': [who, act, '？', u]}
                    return (nn, u)
                u = B.word(unit) if isinstance(unit, str) else None
                return (node, u if u in B.TIME_UNITS else None)
            if c == '換算' and len(a) == 3:
                child, u = inspect(a[0])
                frm, dest = a[1:]
                if u and isinstance(frm, str) and isinstance(dest, str) and B.same_unit(u, frm) and (B.word(dest) in B.TIME_UNITS):
                    return (dict(node, 參數=[child, frm, dest]), B.word(dest))
                return (dict(node, 參數=[child, frm, dest]), None)
            if c in ('加', '減') and len(a) >= 2:
                children, units = zip(*(inspect(t) for t in a))
                if units[0] and all((x and B.same_unit(x, units[0]) for x in units)):
                    return (dict(node, 參數=list(children)), units[0])
                return (dict(node, 參數=list(children)), None)
            return (node, None)
        fixed, unit = inspect(q['參數'][0])
        if not fixes or not unit:
            continue
        text = (sents[n - 1] or '').lower()
        asked = {B.word(m) for m in re.findall('\\b(?:how many|in)\\s+([a-z]+)\\b', text) if B.word(m) in B.TIME_UNITS}
        if len(asked) != 1 or not B.same_unit(unit, next(iter(asked))):
            continue
        new = {'概念': '問題', '參數': [fixed]}
        L = list(lines)
        L[i] = (n, 寫行(new))
        out.append((L, {'動作': 'R1', '句號': n, '原行': b, '新行': L[i][1], '證據': fixes, '問句單位': next(iter(asked))}))
    return out
_NUMW = {k: v for k, v in {'a': 1, 'an': 1, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'half': Fraction(1, 2)}.items()}
_PAIR = re.compile('(\\$?)(\\d[\\d,]*(?:\\.\\d+)?|\\b(?:a|an|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|half)\\b)[\\s-]*(?:and a half\\s+)?([A-Za-z]+)', re.I)
_FILL = {'of', 'more', 'less', 'fewer', 'times', 'and', 'to', 'in', 'on', 'at', 'for', 'per', 'each', 'the', 'a', 'an', 'than'}

def 原文數單位(src):
    out = []
    for m in _PAIR.finditer(src):
        g = m.group(2)
        try:
            v = Fraction(g.replace(',', '')) if g[0].isdigit() else Fraction(_NUMW[g.lower()])
        except Exception:
            continue
        noun = 'dollar' if m.group(1) else m.group(3).lower()
        if noun in _FILL:
            continue
        out.append((v, B.word(noun), m.group(0)))
    return out

def _因子(frm, to):
    try:
        f = Fraction(B.gm.units.convert(1, frm, to, B._uctx())['value'])
        return f if f not in (0, 1) else None
    except Exception:
        return None

def _槽單位(node, k):
    for vi, ui in R.VALUE_UNIT.get(node['概念'], []):
        if vi == k:
            if ui == '$':
                return 'dollar'
            a = node.get('參數', [])
            return a[ui] if ui < len(a) and isinstance(a[ui], str) else None
    return None

def gen_R2(sents, lines):
    return _還原(sents, lines, 'R2', 無槽猜=False)

def R5單位表():
    sys.path.insert(0, str(HERE.parent))
    import 單位換算
    return ('month', 'year', *單位換算.英文單位們())
R5確認 = None

def _r5_問():
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(團隊參數.get('R5問小模型確認', 0))
    except Exception:
        return False

def 確認提示(src, ev):
    g = '; '.join((f"{e['原文詞']} = {e['數']} {e['目標單位']}" for e in ev))
    return f'Sentence: "{src}"\nA reader wrote a number that is not in the sentence. The program guesses it is a unit conversion: {g}. Is that conversion what the sentence means (same amount, only the unit changed)? Answer only yes or no.'
R5確認紀錄 = []

def gen_R5(sents, lines):
    out = _還原(sents, lines, 'R5', 無槽猜=True)
    if not out or not (R5確認 and _r5_問()):
        return out
    keep = []
    for L, ev in out:
        ok = True
        for e in ev['行']:
            p = 確認提示(e['原文'], e['證據'])
            try:
                a = (R5確認(p) or '').strip().lower()
            except Exception as x:
                a = f'錯誤 {type(x).__name__}'
            R5確認紀錄.append({'句': e['原文'], '猜': e['證據'], '回': a[:40]})
            e['確認'] = a[:20]
            if not a.startswith('yes'):
                ok = False
        if ok:
            keep.append((L, ev))
    return keep

def _還原(sents, lines, 動作, 無槽猜):
    out_alts = []
    for i, (n, b) in enumerate(lines):
        if not 1 <= n <= len(sents):
            continue
        if 過守門(sents, n, b):
            continue
        s = 讀行(b)
        if not s or s['概念'] in ('未讀',):
            continue
        f = 完整(s)
        if not f:
            continue
        src = sents[n - 1]
        allow = R.allowed_numbers(src)
        pairs = 原文數單位(src)
        bad = []
        for path, node in _走(f):
            for k, y in enumerate(node.get('參數', [])):
                if isinstance(y, str) and B.num(y) is not None and (B.num(y) not in allow):
                    bad.append((path + (k,), B.num(y), _槽單位(node, k)))
        if not bad:
            continue
        per = []
        for path, x, su in bad:
            alts = set()
            tos = [B.word(su)] if su and W(su) else []
            if 無槽猜 and (not tos):
                low = ' '.join(sents).lower()
                tos = [u for u in R5單位表() if re.search(f'\\b{u}', low)]
            for y, frm, raw in pairs:
                if not frm or y not in allow:
                    continue
                for to in dict.fromkeys(tos):
                    if not to or B.same_unit(frm, to):
                        continue
                    fac = _因子(frm, to)
                    if fac is not None and y * fac == x:
                        alts.add((str(y), frm, to, raw.strip()))
            if not alts:
                per = None
                break
            per.append([(path, x, a) for a in sorted(alts)])
        if not per:
            continue
        for combo in itertools.islice(itertools.product(*per), 分支上限):
            t = f
            ev = []
            for path, x, (y, frm, to, raw) in combo:
                t = _換(t, path, {'概念': '換算', '參數': [y, frm, to]})
                ev.append({'數': str(x), '還原': f'convert({y}, {frm}, {to})', '原文詞': raw, '因子': str(_因子(frm, to)), '目標單位': to, '程式猜': f'單位換算 {y} {frm}→{x} {to}'})
            L = list(lines)
            L[i] = (n, 寫行(t))
            out_alts.append((i, L[i], {'動作': 動作, '句號': n, '原行': b, '新行': L[i][1], '證據': ev, '原文': src}))
    if not out_alts:
        return []
    by_line = {}
    for i, ln, ev in out_alts:
        by_line.setdefault(i, []).append((ln, ev))
    res = []
    keys = sorted(by_line)
    for combo in itertools.islice(itertools.product(*[by_line[k] for k in keys]), 分支上限):
        L = list(lines)
        evs = []
        for k, (ln, ev) in zip(keys, combo):
            L[k] = ln
            evs.append(ev)
        res.append((L, {'動作': 動作, '行': evs}))
    return res
槽 = {'擁有': (0, (1,), 2), '時段': (0, (1, 3), 2), '成本': (0, (1,), 2), '目標': (0, (1,), 2), '進度': (0, (1,), 2), '數量': (None, (1, 2), 0)}
_帳概念 = {'擁有': [(0, 1)], '變化': [(0, 1)], '移轉': [(0, 2), (1, 2)], '購買': [(0, 1)], '賣出': [(0, 1)], '遺失': [(0, 1)], '目標': [(0, 1)], '進度': [(0, 1)]}
_標準時點 = ('起', '現在', '—', '-', None, '')

def _描述詞(f):
    c = f['概念']
    sp, ds, vp = 槽[c]
    a = f['參數']
    w = {W(a[k]) for k in ds if k < len(a)}
    if c == '擁有' and len(a) > 3 and (a[3] not in _標準時點):
        w.add(W(a[3]))
    return {x for x in w if x}

def _對得上(node, facts):
    c, a = (node['概念'], node['參數'])
    if c == '擁有':
        who, it = (W(a[0]), W(a[1]))
        for _, _, f in facts:
            for p, q in _帳概念.get(f['概念'], []):
                fa = f['參數']
                if (who is None or W(fa[p]) == who) and (it is None or W(fa[q]) == it):
                    return True
        return False
    sp, ds, vp = 槽[c]
    for _, _, f in facts:
        if f['概念'] != c:
            continue
        fa = f['參數']
        if sp is not None and W(a[sp]) and (W(fa[sp]) != W(a[sp])):
            continue
        if all((W(a[k]) is None or W(a[k]) == W(fa[k]) for k in ds if c != '時段' or k == 1)):
            return True
    return False

def gen_R3(sents, lines):
    facts = 事實(sents, lines)
    cands = [(n, f) for _, n, f in facts if f['概念'] in 槽]
    res = []
    for i, (n, b) in enumerate(lines):
        if not 1 <= n <= len(sents):
            continue
        s = 讀行(b)
        if not s or s['概念'] != '問題':
            continue
        q = 完整(s)
        if not q:
            continue
        cur = q
        evs = []
        for path, node in list(_走(q)):
            if node is q or node['概念'] not in 槽:
                continue
            c, a = (node['概念'], node['參數'])
            sp, ds, vp = 槽[c]
            if vp >= len(a) or a[vp] != '？' or _對得上(node, facts):
                continue
            who = W(a[sp]) if sp is not None else None
            if sp is not None and (not who):
                continue
            nw = {W(a[k]) for k in ds if k < len(a)} | ({W(a[3])} if c == '擁有' and len(a) > 3 and (a[3] not in _標準時點) else set())
            nw = {x for x in nw if x and x != who}
            if not nw:
                continue
            best, picks = (0, [])
            for fn, f in cands:
                fa = f['參數']
                fsp = 槽[f['概念']][0]
                if sp is not None and (fsp is None or W(fa[fsp]) != who):
                    continue
                if sp is None and fsp is not None:
                    continue
                sc = len(nw & _描述詞(f))
                if sc and sc > best:
                    best, picks = (sc, [(fn, f)])
                elif sc and sc == best:
                    picks.append((fn, f))
            if not picks:
                continue
            news = {}
            for fn, f in picks:
                fa = list(f['參數'])
                fvp = 槽[f['概念']][2]
                fa[fvp] = '？'
                if f['概念'] == '擁有':
                    fa[3] = a[3] if c == '擁有' and a[3] in _標準時點 else '—'
                nn = {'概念': f['概念'], '參數': fa}
                news.setdefault(寫行(nn), (nn, fn, f))
            if len(news) != 1:
                continue
            (txt, (nn, fn, f)), = news.items()
            if txt == 寫行({'概念': c, '參數': a}):
                continue
            cur = _換(cur, path, nn)
            evs.append({'引用': 寫行({'概念': c, '參數': a})[:-1], '改成': txt[:-1], '依據事實': 寫行(f)[:-1], '事實句號': fn, '重疊詞': sorted(nw & _描述詞(f)), '原文': sents[fn - 1]})
        if evs:
            L = list(lines)
            L[i] = (n, 寫行(cur))
            res.append((L, {'動作': 'R3', '句號': n, '原行': b, '新行': L[i][1], '證據': evs}))
    if len(res) > 1:
        L = list(lines)
        for Lx, ev in res:
            k = next((j for j, (x, y) in enumerate(lines) if y == ev['原行']))
            L[k] = Lx[k]
        return [(L, {'動作': 'R3', '行': [ev for _, ev in res]})]
    return res
_起 = re.compile('\\b(originally|initially|at first|at the (?:start|beginning)|to begin with|in the beginning|started (?:out )?with|starts (?:out )?with|began with|begins with)\\b', re.I)
_今 = re.compile('\\b(now|(?:has|have|had|is|are|was|were|be) (?:\\w+ )?left|left over|leftover|remaining|remain|remains|still|currently|in the end)\\b', re.I)

def 時點線索(src):
    a, b = (bool(_起.search(src or '')), bool(_今.search(src or '')))
    if a == b:
        return (None, None)
    m = (_起 if a else _今).search(src)
    return ('起' if a else '現在', m.group(0))

def gen_R4(sents, lines):
    L = list(lines)
    evs = []
    for i, (n, b) in enumerate(lines):
        if not 1 <= n <= len(sents):
            continue
        s = 讀行(b)
        if not s:
            continue
        f = 完整(s)
        if not f or f['概念'] == '未讀':
            continue
        want, cue = 時點線索(sents[n - 1])
        if not want:
            continue
        cur, ch = (f, [])
        targets = [((), f)] if f['概念'] == '擁有' else [(p, x) for p, x in _走(f) if x['概念'] == '擁有' and f['概念'] == '問題' and (x is not f)]
        for p, x in targets:
            t = x['參數'][3] if len(x['參數']) > 3 else '—'
            if t in ('—', '-') or (t == '起' and want == '現在') or (t == '現在' and want == '起'):
                if t == want:
                    continue
                nx = dict(x, 參數=list(x['參數'][:3]) + [want])
                cur = nx if p == () else _換(cur, p, nx)
                ch.append({'引用': 寫行(x)[:-1], '時點': f"{t} → {('start' if want == '起' else 'now')}", '原文詞': cue})
        if ch:
            L[i] = (n, 寫行(cur))
            evs.append({'句號': n, '原行': b, '新行': L[i][1], '證據': ch, '原文': sents[n - 1]})
    return [(L, {'動作': 'R4', '行': evs})] if evs else []

def _名在(w, text):
    w = (w or '').lower()
    if not w:
        return False
    toks = [t for t in re.findall('[a-z]+', w) if len(t) > 2]
    low = text.lower()
    return any((re.search(f'\\b{re.escape(t[:5])}', low) for t in toks))

def gen_R6(sents, lines):
    L = list(lines)
    evs = []
    allow = [R.allowed_numbers(s) for s in sents]
    for i, (n, b) in enumerate(lines):
        if not 1 <= n <= len(sents) or 過守門(sents, n, b):
            continue
        s = 讀行(b)
        if not s or s['概念'] in ('未讀', '問題'):
            continue
        f = 完整(s)
        if not f:
            continue
        bad = [x for x in _lits(f) if x not in allow[n - 1]]
        if not bad:
            continue
        homes = None
        for x in bad:
            ms = {m for m in range(1, len(sents) + 1) if m != n and x in allow[m - 1]}
            homes = ms if homes is None else homes & ms
        if not homes or len(homes) != 1:
            continue
        m = next(iter(homes))
        near = ' '.join(sents[max(0, m - 2):m + 1])
        a = f.get('參數', [])
        names = [x for x in a[:2] if isinstance(x, str) and W(x)]
        if not names or not any((_名在(W(x), near) for x in names)):
            continue
        L[i] = (m, b)
        evs.append({'原句號': n, '新句號': m, '行': b, '數': [str(x) for x in bad], '原文': sents[m - 1], '名': [W(x) for x in names]})
    if not evs:
        return []
    L = sorted(L, key=lambda t: t[0])
    return [(L, {'動作': 'R6', '行': evs})]

def _r6_預設():
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return int(團隊參數.get('讀法修補R6跨句歸位', 0))
    except Exception:
        return 0
GEN = {'R1': gen_R1, 'R2': gen_R2, 'R3': gen_R3, 'R4': gen_R4, 'R5': gen_R5, 'R6': gen_R6}
順序 = ('R6', 'R2', 'R5', 'R4', 'R1', 'R3')
_REPAIR_FORCE['R6'] = _r6_預設()

def 沒新增(sents, old, new):
    oldset = set(old)
    old_atoms = set()
    for _, b in old:
        s = 讀行(b)
        if s:
            _atoms(s, old_atoms)
    text = ' '.join(sents).lower()
    for n, b in new:
        if (n, b) in oldset:
            continue
        s = 讀行(b)
        if not s:
            return '新行讀不懂'
        allow = R.allowed_numbers(sents[n - 1])
        bad = [x for x in _lits(s) if x not in allow]
        if bad:
            return f'新增原文沒有的數：{bad[0]}'
        for w in _atoms(s, set()) - old_atoms:
            if not re.search(f'\\b{re.escape(w)}', text):
                return f'新增原文沒有的詞：{w}'
    return None

def 修補(sents, lines, 開=None, base=None):
    sw = dict(_REPAIR_FORCE, **開 or {})
    on = [k for k in 順序 if sw.get(k)]
    lines = [(int(n), b) for n, b in lines if b]
    base = base or 評(sents, lines)
    if base['status'] == 'ok':
        return {'status': '未修', 'value': base['value'], '拒答原因': None, '修補': None, '候選': [], '基準': base}
    seen, cands = ({tuple(lines)}, [])
    for r in range(1, len(on) + 1):
        for sub in itertools.combinations(on, r):
            frontier = [(lines, [])]
            for act in sub:
                nxt = []
                for L, ev in frontier:
                    for L2, e2 in GEN[act](sents, L):
                        if L2 != L:
                            nxt.append((L2, ev + [e2]))
                frontier = nxt[:分支上限]
                if not frontier:
                    break
            for L, ev in frontier:
                if tuple(L) in seen:
                    continue
                seen.add(tuple(L))
                cands.append({'動作': list(sub), 'lines': L, '證據': ev})
    out = []
    for c in cands:
        why = 沒新增(sents, lines, c['lines'])
        if why:
            c.update(status='refused', value=None, 拒答原因=why)
        else:
            e = 評(sents, c['lines'])
            c.update(status=e['status'], value=e.get('value'), 拒答原因=e.get('拒答原因'), 資訊句=e.get('lines'))
        out.append(c)
    ok = [c for c in out if c['status'] == 'ok']
    if not ok:
        return {'status': 'refused', 'value': None, '拒答原因': base.get('拒答原因'), '修補': None, '候選': out, '基準': base}
    vals = {Fraction(str(c['value'])) for c in ok}
    if len(vals) > 1:
        return {'status': 'refused', 'value': None, '拒答原因': '修補多義：' + '／'.join(sorted((str(v) for v in vals))), '修補': None, '候選': out, '基準': base}
    use = min(ok, key=lambda c: len(c['動作']))
    return {'status': 'ok', 'value': str(vals.pop()), '拒答原因': None, '修補': use, '候選': out, '基準': base}

def 從rows(rows):
    return [(r['n'], r['行']) for r in rows or [] if r.get('行')]
模式 = {'全關': {k: 0 for k in 順序}, **{k: {j: int(j == k) for j in 順序} for k in 順序}, '全開': {k: 1 for k in 順序}}

def _分類(jo, jn):
    return {('拒', '對'): '救', ('拒', '錯'): '新錯', ('對', '錯'): '變錯', ('對', '拒'): '變拒', ('錯', '對'): '錯→對', ('錯', '拒'): '擋下舊錯', ('錯', '錯'): '錯→錯'}.get((jo, jn))

def _修一讀(sents, x):
    lines = 從rows(x.get('rows'))
    if x['status'] == 'ok':
        return {m: ('ok', x['value'], None) for m in 模式}
    base = 評(sents, lines)
    res = {}
    for m, sw in 模式.items():
        if m == '全關':
            res[m] = (base['status'], base.get('value'), None)
            continue
        r = 修補(sents, lines, sw, base)
        st = 'ok' if r['status'] in ('ok', '未修') else 'refused'
        res[m] = (st, r['value'] if st == 'ok' else None, r if r['status'] == 'ok' else {'多義': r['拒答原因']} if str(r['拒答原因'] or '').startswith('修補多義') else None)
    return res

def _例(pid, q, x, r, gold):
    u = r['修補']
    return {'題號': pid, '原文': q, '模型資訊句': [b for _, b in 從rows(x.get('rows'))], '拒因': r['基準'].get('拒答原因'), '修補動作': u['動作'], '證據': u['證據'], '修補後資訊句': [b for _, b in u['lines']], '程式腦答': r['value'], '標答': gold, '判': S.judge(r['value'], gold)}

def 量A():
    import pickle
    import 範圍守門
    PR = pickle.loads(S.PKL.read_bytes())
    ids = [p for p, P in PR.items() if 範圍守門.可用(p, P['q'])]
    target = {p for p in ids if PR[p]['基準']['寬']['status'] != 'ok'}
    final = {}
    ev = {}
    for k, p in enumerate(sorted(ids, key=lambda s: int(s.split('-')[-1])), 1):
        P = PR[p]
        reads = {}
        for src, s in P['源'].items():
            for v in ('A', 'B'):
                x = s.get(v)
                if x is not None and S.real(x):
                    reads[src, v] = _修一讀(P['句'], x)
        per = {}
        for m in 模式:
            P2 = {'源': {}}
            for src, s in P['源'].items():
                d = {}
                for v in ('A', 'B'):
                    x = s.get(v)
                    if x is None:
                        d[v] = None
                    elif (src, v) in reads:
                        st, val, _ = reads[src, v][m]
                        d[v] = dict(x, status=st, value=val, 拒答原因=x.get('拒答原因') if st != 'ok' else None)
                    else:
                        d[v] = x
                P2['源'][src] = d
            f = S.problem_final(P2, '寬')
            per[m] = (f['status'], f.get('value'))
        final[p] = per
        ev[p] = {kk: vv for kk, vv in reads.items()}
        if k % 1000 == 0:
            print(f'A {k}/{len(ids)}', flush=True)
    return (final, ev, target, {p: PR[p]['q'] for p in ids}, {p: PR[p] for p in ids})

def 量B():
    import pickle
    import ZeroGPU讀題對照 as Z
    import shutil
    import tempfile
    R0 = Z.setup()
    tmp = Path(tempfile.mkdtemp(prefix='讀法修補_qwen_')) / '快取.jsonl'
    src_cache = HERE / 'ZeroGPU讀題對照_快取.jsonl'
    if src_cache.exists():
        shutil.copy(src_cache, tmp)
    R0.CACHE, R0._cache = (tmp, None)
    PR = pickle.loads(S.PKL.read_bytes())
    ids = Z.pick(R0, PR, 600)
    Z.load_replies()
    out = {}
    for p in ids:
        P = PR[p]
        if Z.prompt_of(R0, P) not in Z.REPLIES:
            continue
        try:
            x = S.slim(R0.read_once_ext(p, 'A', P['句']))
        except RecursionError:
            continue
        out[p] = (P['句'], x, P['q'])
    return out
_數詞 = re.compile('\\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|hundred|dozen|twice|double|triple|thrice|half|third|quarter|fourth|fifth)\\b', re.I)

def 量C():
    F = HERE / '變形題'
    rows = {json.loads(l)['id']: json.loads(l) for l in (F / '變形題.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()}
    done = json.loads((F / 'ds讀結果.json').read_text(encoding='utf-8'))
    out, drop = ({}, [])
    for i, d in done.items():
        r = rows[i]
        if d.get('err'):
            continue
        if r['型'] == 'a' and [m.lower() for m in _數詞.findall(r['q'])] != [m.lower() for m in _數詞.findall(r['原q'])]:
            drop.append(i)
            continue
        out[i] = (R.sentences(r['q']), d, r['q'], r['答'], r['型'])
    return (out, drop)

def _單讀表(items, gold_of):
    cnt = {m: {} for m in 模式}
    exs = []
    for pid, it in items.items():
        sents, x = (it[0], it[1])
        res = _修一讀(sents, x)
        g = gold_of(pid)
        jo = S.judge(res['全關'][1], g) if res['全關'][0] == 'ok' else '拒'
        for m in 模式:
            if m == '全關':
                continue
            st, val, ev = res[m]
            jn = S.judge(val, g) if st == 'ok' else '拒'
            k = _分類(jo, jn)
            if k and (jo != jn or (jo == '錯' and val != res['全關'][1])):
                cnt[m].setdefault(k, []).append(pid)
            if m == '全開' and ev and ('動作' in (ev.get('修補') or {})) and (jo == '拒'):
                exs.append(_例(pid, it[2], x, ev, g))
        cnt['全關'].setdefault('基準' + jo, []).append(pid)
    return (cnt, exs)

def cmd_量(a):
    setup()
    OUTD.mkdir(exist_ok=True)
    result = {'作者': WHO, '日期': '2026-11-27', '說明': '每批：修補全關 vs 逐條開 vs 全開；救＝拒→對、新錯＝拒→錯、變錯＝對→錯、變拒＝對→拒（題號列在各格）。A 用 寬 放行合兩讀（v5／v7／視窗 DeepSeek），B、C 單讀。', '批': {}}
    exs = {}
    if 'A' in a.批:
        final, ev, target, qs, PRs = 量A()
        gold = S.X.load_gold()
        tab = {m: {} for m in 模式}
        allreg = {m: {} for m in 模式}
        exA = []
        for p, per in final.items():
            jo = S.judge(per['全關'][1], gold[p]) if per['全關'][0] == 'ok' else '拒'
            tab['全關'].setdefault('基準' + jo, []).append(p) if p in target else None
            for m in 模式:
                if m == '全關':
                    continue
                st, val = per[m]
                jn = S.judge(val, gold[p]) if st == 'ok' else '拒'
                k = _分類(jo, jn)
                if k and (jo != jn or (jo == '錯' and str(val) != str(per['全關'][1]))):
                    (tab if p in target else allreg)[m].setdefault(k, []).append(p)
                if m == '全開' and jo == '拒' and (jn in ('對', '錯')) and (len(exA) < 12):
                    for key, rr in ev[p].items():
                        e = rr['全開'][2]
                        if e and '動作' in (e.get('修補') or {}):
                            x = PRs[p]['源'][key[0]][key[1]]
                            exA.append(dict(_例(p, qs[p], x, e, gold[p]), 來源=f'{key[0]}/{key[1]}'))
                            break
        result['批']['A_寬仍拒開發題'] = {'題數': len(target), '表': _計(tab), '其餘題回歸（寬已答的 %d 題）' % (len(final) - len(target)): _計(allreg)}
        exs['A'] = exA
    if 'B' in a.批:
        items = 量B()
        gold = S.X.load_gold()
        cnt, ex = _單讀表(items, lambda p: gold[p])
        result['批']['B_Qwen3-8B_168題'] = {'題數': len(items), '表': _計(cnt)}
        exs['B'] = ex[:8]
    if 'C' in a.批:
        items, drop = 量C()
        cnt, ex = _單讀表(items, lambda i: items[i][3])
        result['批']['C_變形題'] = {'題數': len(items), '扣掉a型數字詞被改': len(drop), '扣掉題號': drop, '表': _計(cnt), '依型': {t: _計(_單讀表({k: v for k, v in items.items() if v[4] == t}, lambda i: items[i][3])[0]) for t in 'ab'}}
        exs['C'] = ex[:8]
    result['例'] = exs
    p = OUTD / ('result.json' if set(a.批) == {'A', 'B', 'C'} else f"result_{''.join(a.批)}.json")
    p.write_text(json.dumps(result, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    for b, v in result['批'].items():
        print(b, v['題數'])
        for m, t in v['表'].items():
            print('  ', m, {k: x['數'] for k, x in t.items()})
    print('寫', p)

def _計(tab):
    return {m: {k: {'數': len(v), '題號': sorted(v)} for k, v in t.items()} for m, t in tab.items()}
if __name__ == '__main__':
    import argparse
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    q = sp.add_parser('量')
    q.add_argument('--批', nargs='+', default=['A', 'B', 'C'])
    a = ap.parse_args()
    cmd_量(a)
