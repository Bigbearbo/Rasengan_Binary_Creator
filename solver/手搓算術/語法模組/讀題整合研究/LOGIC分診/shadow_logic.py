# -*- coding: utf-8 -*-
import sys, re, json, collections
from fractions import Fraction as F
G, DEP, RES, OUT = sys.argv[1:5]
sys.path.insert(0, G)
import 取題
src = open(DEP, encoding='utf-8').read()
seg = src[src.index('class Refusal'):src.index('def _lit')]
NS = {'F': F}
exec(seg, NS)
Basis = NS['Basis']
d = json.load(open(RES, encoding='utf-8'))['結果']
big = [k for k, v in d.items() if len(v.get('逐題（不含批次2）', {})) > 1000]
主 = d[big[-1]]['逐題（不含批次2）']

def split_args(s):
    out, dep, cur = ([], 0, '')
    for ch in s:
        if ch in '([':
            dep += 1
        elif ch in ')]':
            dep -= 1
        if ch == ',' and dep == 0:
            out.append(cur.strip())
            cur = ''
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out

def parse(s):
    s = s.strip()
    m = re.match('^([A-Za-z_]\\w*)\\((.*)\\)$', s, re.S)
    if m:
        return (m.group(1), [parse(a) for a in split_args(m.group(2))])
    if s.startswith('[') and s.endswith(']'):
        return ('list', [parse(a) for a in split_args(s[1:-1])])
    return s

def num(x):
    if isinstance(x, str) and re.fullmatch('-?\\d+(\\.\\d+)?(/\\d+(\\.\\d+)?)?', x.replace(',', '')):
        x = x.replace(',', '')
        if '/' in x:
            a, b = x.split('/')
            return F(a) / F(b)
        return F(x)
    return None
OPS = {'add', 'sub', 'mul', 'div', 'neg'}

def is_val(a):
    return a == '?' or num(a) is not None or (isinstance(a, tuple) and a[0] in OPS)

def atom_key(t):
    h, args = t
    vi = next((i for i, a in enumerate(args) if is_val(a)), None)
    key = (h,) + tuple((json.dumps(a, ensure_ascii=False) if not isinstance(a, str) else a.lower() for i, a in enumerate(args) if i != vi))
    return (key, args[vi] if vi is not None else None)

class NL(Exception):
    pass

def lin(t, known):
    n = num(t)
    if n is not None:
        return ({}, n)
    if isinstance(t, str):
        raise NL('word')
    h, args = t
    if h == 'add':
        c, k = ({}, F(0))
        for a in args:
            c2, k2 = lin(a, known)
            c = NS['add'](c, c2)
            k += k2
        return (c, k)
    if h == 'sub':
        c1, k1 = lin(args[0], known)
        for a in args[1:]:
            c2, k2 = lin(a, known)
            c1 = NS['add'](c1, c2, F(-1))
            k1 -= k2
        return (c1, k1)
    if h == 'neg':
        c, k = lin(args[0], known)
        return (NS['scale'](c, F(-1)), -k)
    if h == 'mul':
        c, k = ({}, F(1))
        for a in args:
            c2, k2 = lin(a, known)
            if c and c2:
                raise NL('var*var')
            if c2:
                c = NS['scale'](c2, k)
                k = k * k2
            else:
                c = NS['scale'](c, k2)
                k = k * k2
        return (c, k)
    if h == 'div':
        c1, k1 = lin(args[0], known)
        c2, k2 = lin(args[1], known)
        if c2 or k2 == 0:
            raise NL('div by var')
        return (NS['scale'](c1, 1 / k2), k1 / k2)
    if h in ('list',):
        raise NL('list')
    key, v = atom_key(t)
    if key in known:
        return ({}, known[key])
    if v is None or v == '?':
        return ({key: F(1)}, F(0))
    n = num(v)
    if n is not None:
        return ({}, n)
    raise NL('nested def in atom')

def _mul_rest(c, kc, rest, known):
    for a in rest:
        c2, k2 = lin(a, known)
        if c2:
            raise NL('var*var')
        c = NS['scale'](c, k2)
        kc *= k2
    return (c, kc)

def solve_card(lines, known0):
    known = dict(known0)
    val = None
    for _ in range(6):
        rows, i = ({}, 0)
        for kind, t in lines:
            try:
                if kind == 'fact':
                    key, v = atom_key(t)
                    vc, vk = lin(v, known)
                    a = NS['add']({key: F(1)} if key not in known else {}, vc, F(-1))
                    b = vk - (known[key] if key in known else 0)
                elif kind == 'eq':
                    c1, k1 = lin(t[1][0], known)
                    c2, k2 = lin(t[1][1], known)
                    a = NS['add'](c1, c2, F(-1))
                    b = k2 - k1
                elif kind == 'ratio':
                    names, parts = (t[1][0][1], t[1][1][1])
                    item = t[1][2] if len(t[1]) > 2 else None
                    if item is None:
                        continue
                    ks = [('have', n.lower(), item.lower(), '-') for n in names]
                    ps = [num(p) for p in parts]
                    if None in ps:
                        continue
                    for j in range(len(ks) - 1):
                        a = NS['add']({ks[j]: ps[j + 1]}, {ks[j + 1]: ps[j]}, F(-1))
                        a = {k: v for k, v in a.items() if k not in known} if not any((k in known for k in a)) else None
                        if a:
                            rows[f'r{i}'] = (a, F(0))
                            i += 1
                    continue
                else:
                    continue
            except NL:
                continue
            if a:
                rows[f'r{i}'] = (a, b)
                i += 1
        if not rows:
            break
        Bz = Basis(rows)
        if Bz.conflict:
            return ('conflict', None)
        new = 0
        for p, (u, v, w) in Bz.basis.items():
            if len(u) == 1 and p not in known:
                known[p] = v
                new += 1
        if not new:
            break
    return ('ok', known)
Q = collections.defaultdict(lambda: collections.Counter())
hits = collections.defaultdict(list)
REL_WORDS = re.compile('\\b(either|only if|unless|exactly one|neither|if he|if she|if they|whichever)\\b', re.I)
examples = []
n = 0
for c in 取題.開發題(標答=True):
    n += 1
    tid = c['題號']
    m = 主.get(tid, {}).get('判', '缺')
    raw = [l.split(' "')[0].rstrip('. ').strip() for l in c['卡'] if isinstance(l, str)]
    raw = [l for l in raw if not l.startswith('參考算法')]
    heads = [re.match('(\\w+)\\(', l).group(1) if re.match('(\\w+)\\(', l) else '' for l in raw]
    conds = {'L12-L17 聯立/比例反推(equation/ratio)': any((h in ('equation', 'ratio') for h in heads)), 'L18/L48-L55 範圍門檻(threshold/goal)': any((h in ('threshold', 'goal') for h in heads)), 'L19-L22 離散取整(ceil/floor)': any((re.search('\\b(ceil|floor)\\(', l) for l in raw)), 'L36-L43 集合占格(subset)': any((h == 'subset' for h in heads)), 'L27-L35/L72 條件排他(題文條件詞)': bool(REL_WORDS.search(c['題目']))}
    for k, v in conds.items():
        if v:
            Q[k][m] += 1
    if conds['L12-L17 聯立/比例反推(equation/ratio)']:
        lines, ask = ([], None)
        try:
            for l in raw:
                t = parse(l)
                if not isinstance(t, tuple):
                    continue
                if t[0] == 'ask':
                    ask = t[1][0]
                elif t[0] == 'equation' and len(t[1]) == 2:
                    lines.append(('eq', t))
                elif t[0] == 'ratio' and len(t[1]) >= 2:
                    lines.append(('ratio', t))
                elif t[0] not in ('same', 'list') and isinstance(t[1], list):
                    _, v = atom_key(t)
                    if v is not None and v != '?':
                        lines.append(('fact', t))
            st, known = solve_card(lines, {})
            ans = None
            if st == 'ok' and ask is not None:
                try:
                    c1, k1 = lin(ask, known)
                    if not c1:
                        ans = k1
                except NL:
                    pass
        except Exception as e:
            st, ans = (f'err:{type(e).__name__}', None)
        std = c.get('標答')
        ok = None
        if ans is not None and std is not None:
            try:
                ok = F(std) == ans
            except Exception:
                ok = None
        r = {'題號': tid, '主鏈': m, 'Basis值': str(ans) if ans is not None else None, '標答對': ok}
        hits['聯立'].append(r)
        if m == '拒' and ok:
            examples.append({**r, '題目': c['題目'], '卡': raw})
fin = {'開發卡': n, '條件命中×主鏈': {k: dict(v) for k, v in Q.items()}, '聯立實跑': {'命中': len(hits['聯立']), 'Basis推出值': sum((1 for r in hits['聯立'] if r['Basis值'] is not None)), '主鏈拒且Basis對': sum((1 for r in hits['聯立'] if r['主鏈'] == '拒' and r['標答對'])), '主鏈拒且Basis錯': sum((1 for r in hits['聯立'] if r['主鏈'] == '拒' and r['標答對'] is False)), '主鏈對且Basis錯': sum((1 for r in hits['聯立'] if r['主鏈'] == '對' and r['標答對'] is False)), '主鏈錯且Basis對': sum((1 for r in hits['聯立'] if r['主鏈'] == '錯' and r['標答對'])), '主鏈對且Basis對': sum((1 for r in hits['聯立'] if r['主鏈'] == '對' and r['標答對'])), '逐題': hits['聯立']}, '例_主鏈拒Basis對': examples[:8]}
json.dump(fin, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in fin.items() if k != '例_主鏈拒Basis對'} | {'聯立實跑': {k: v for k, v in fin['聯立實跑'].items() if k != '逐題'}}, ensure_ascii=False, indent=1))
print('例數', len(examples))
for e in examples[:4]:
    print(e['題號'], e['Basis值'], e['題目'][:200])
    print('  ' + '\n  '.join(e['卡']))
