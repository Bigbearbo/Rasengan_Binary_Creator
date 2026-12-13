# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
os.environ.setdefault('英文讀解_不印缺套件', '1')
import 英文讀解 as ER
import 事實旁路 as FB
import 概念詞
_抓 = []
_世們 = []
_舊init = ER.世界.__init__
_舊解交 = ER._解交

def _init(self, *a, **k):
    _舊init(self, *a, **k)
    _世們.append(self)
_停 = [False]

def _解交(eqs, 延後, 目):
    w = None
    for x in reversed(_世們):
        if x.eqs and eqs and (eqs[0] is x.eqs[0]):
            w = x
            break
    if _停[0]:
        _抓.append({'w': w, 'eqs': [dict(e) for e in eqs], '延後': list(延後), '目': 目, '解': {}, '值': None})
        return {}
    解 = _舊解交(eqs, 延後, 目)
    try:
        v = ER._求(目, 解)
    except Exception:
        v = None
    _抓.append({'w': w, 'eqs': [dict(e) for e in eqs], '延後': list(延後), '目': 目, '解': dict(解), '值': v})
    return 解
ER.世界.__init__ = _init
ER._解交 = _解交
import sympy as _sp
_sp抓 = []
_舊solve = _sp.solve

def _solve(*a, **k):
    _sp抓.append(a)
    try:
        _求解前吐(sys._getframe(1), a)
    except Exception:
        pass
    if _停[0]:
        return []
    return _舊solve(*a, **k)
_sp.solve = _solve
_A47 = '英文樣板_A1四十七'

def _旁開():
    return os.environ.get('概念子檔旁路') != '0'

def _求解前吐(f, a):
    if not _旁開() or f.f_code.co_name != '關係網通用' or (not f.f_code.co_filename.endswith(_A47 + '.py')):
        return
    L = f.f_locals
    if not a or a[0] is not L.get('eqs') or 'var' not in L or ('目式' not in L):
        return
    if not _網吃完(L):
        return
    表 = _關係網前表(L['var'], L['eqs'], L['目式'])
    q0 = str(L.get('q', ''))
    if 表 and os.environ.get('關係網讀句') != '0' and (not re.search('\\$|\\bdollars?\\b|\\bcents?\\b', q0)) and (not re.search('\\d\\.\\d|\\d/\\d', q0)):
        表 = re.sub('(?m)^(量 \\S+ = \\?)$', '\\1 ; 可數不可分', 表)
    if 表:
        FB.吐(L.get('q', ''), 'A1四十七:關係網通用', 表)

def _網吃完(L):
    if os.environ.get('關係網吐表守門') != '1':
        return True
    try:
        原 = set()
        for e in list(L['eqs']) + [_sp.sympify(L['目式'])]:
            for a in e.atoms(_sp.Number):
                原.add(abs(F(str(a))))
        有 = 原 | {1 / v for v in 原 if v} | {F(1)}
        for m in re.finditer('(\\d+(?:,\\d{3})*(?:\\.\\d+)?(?:/\\d+)?)(\\s*(?:%|percent))?', str(L.get('q', ''))):
            n = F(m.group(1).replace(',', ''))
            if n in 有 or (m.group(2) and n / 100 in 有):
                continue
            return False
    except Exception:
        return True
    return True

def _關係網前表(var, eqs, 目式):
    名表 = {str(s): k for k, s in var.items()}
    線們 = [_線(e.lhs - e.rhs, str) for e in eqs]
    目 = _線(_sp.sympify(目式), str)
    if 目 is None or any((d is None for d in 線們)):
        return None
    表, _ = _轉({'w': None, 'eqs': 線們, '延後': [], '目': 目}).轉()
    if not 表:
        return None
    return '# 來源：A1四十七 關係網通用（求解前吐表：讀到的關係＋所求式，未解）\n' + '\n'.join((f'# {k} = {v}' for k, v in sorted(名表.items()))) + '\n' + 表
_A47掛 = [False]

def _掛A47():
    if _A47掛[0]:
        return
    mod = sys.modules.get(_A47)
    if mod is None:
        try:
            mod = __import__(_A47)
        except Exception:
            return
    _A47掛[0] = True
    舊 = mod._數們

    def _數們(s):
        try:
            f = sys._getframe(1)
            if _旁開() and f.f_code.co_name == '單帳流水' and f.f_code.co_filename.endswith(_A47 + '.py'):
                L = f.f_locals
                if L.get('步') and s == ' '.join(L.get('陳') or []) + ' ' + str(L.get('問')) and _單帳吃完(L, s, 舊):
                    表 = _單帳前表(L)
                    if 表:
                        FB.吐(L.get('q', ''), 'A1四十七:單帳流水', 表)
        except Exception:
            pass
        return 舊(s)
    mod._數們 = _數們

def _單帳吃完(L, s, 舊):
    if os.environ.get('單帳吐表守門') == '0':
        return True
    問 = str(L.get('問', ''))
    if 舊(問):
        return False
    if L.get('用') != len(舊(s)) - len(舊(問)):
        return False
    return (L.get('未知') or 0) <= 1

def _單帳前表(L):
    步, 終, 未知, 未事 = (list(L['步']), L.get('終'), L.get('未知', 0), L.get('未事'))
    ql = str(L.get('問', '')).lower()
    if 未事 and 未知 == 1:
        if 終 is None or not re.search(f'\\b{re.escape(未事)}\\b', ql):
            return None
        求 = '那一筆'
    elif re.search('\\b' + 概念詞.正規('起點·問句', 位置='因果模擬轉接.問起點') + '\\b', ql):
        if 未知 != 1 or 終 is None:
            return None
        求 = '起點'
    else:
        if 終 is not None or 未知:
            return None
        if not re.search('\\b(?:left|now|remain|remaining|remained|end|still|after|altogether|in all|in total)\\b', ql):
            return None
        求 = '剩'
    過程 = 步 + ([f'終態＝{終}'] if 終 is not None else []) + [f'所求：{求}']
    表, _ = _單帳表(過程, None if L.get('錢') else L.get('物'))
    return 表 and 表.replace('（樣板路線）', '（求解前吐表：讀到的流水＋所求，未取帳值）', 1)

def _代回(表, 註們):
    行們 = 表.splitlines()
    for z in 註們:
        v = FB.字(z['值'])
        中 = [i for i, l in enumerate(行們) if re.match(f'^t\\d+ 移轉\\(.*, {re.escape(v)}\\)\\s*$', l)]
        if len(中) != 1:
            return None
        行們[中[0]] = re.sub(f', {re.escape(v)}\\)\\s*$', f", {z['式']})", 行們[中[0]])
        首 = next((i for i, l in enumerate(行們) if re.match('^(?:t\\d|問 )', l)))
        行們[首:首] = [l for l in z['行們'] if l.startswith('量 ')] + [l for l in z['行們'] if not l.startswith('量 ')]
    return '\n'.join(行們) + '\n'

def _收旁(題文, 來源們=None):
    out = []
    for d in FB.旁路:
        if 來源們 and d['來源'] not in 來源們:
            continue
        可, 註們 = FB.改寫可收(str(d['題']), 題文)
        if not 可:
            continue
        表 = _代回(d['表'], 註們) if 註們 else d['表']
        if 表:
            out.append((d['來源'], 表))
    return out

def _字(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'

class _轉:

    def __init__(self, cap):
        self.cap = cap
        self.w = cap['w']
        self.名 = {}
        self.行 = []
        self.對照 = {}
        self.量名 = {}

    def 碼(self, 字, 類):
        k = (類, 字)
        if k not in self.名:
            n = sum((1 for c, _ in self.名 if c == 類)) + 1
            self.名[k] = f"{('人' if 類 == '人' else '物')}{n}"
        return self.名[k]

    def 量(self, v):
        if v not in self.量名:
            self.量名[v] = v if re.fullmatch('[A-Za-z][A-Za-z0-9_]*', str(v)) else f'q{len(self.量名) + 1}'
        return self.量名[v]

    def 項(self, v):
        return self.對照.get(v) or self.量(v)

    def 式(self, e):
        ts = []
        for x, c in e.items():
            if x == 1:
                continue
            t = self.項(x)
            ts.append((c, t))
        k = e.get(1, F(0))
        out = ''
        for c, t in ts:
            a = abs(c)
            s = t if a == 1 else f'{_字(a)} * {t}'
            out += (' - ' if c < 0 else ' + ') + s if out else ('-' if c < 0 else '') + s
        if k or not out:
            out += (' - ' if k < 0 else ' + ') + _字(abs(k)) if out else _字(k)
        return out

    def 轉(self):
        cap, w = (self.cap, self.w)
        eqs = cap['eqs']
        字 = dict(getattr(w, '字', {}) or {})
        B = getattr(w, '帳', None)
        初 = {}
        if B is not None:
            for (主, 物), e in B.初.items():
                for v in e:
                    if v != 1:
                        初[v] = (主, 物)
        現 = {k: v for v, k in 初.items()}
        帳變 = {v: (k, 0) for v, k in 初.items()}
        事件 = []
        用掉 = set()
        t = 0
        定義 = []
        for i, e in enumerate(eqs):
            新們 = [x for x in e if x != 1 and str(x).startswith('s') and (x not in 帳變) and (e[x] == 1)]
            if len(新們) != 1:
                continue
            v = 新們[0]
            前們 = [(x, k) for k, x in 現.items() if x in e and e[x] == -1 and (x != v)]
            if len(前們) != 1:
                continue
            p, k = 前們[0]
            rest = {x: c for x, c in e.items() if x not in (v, p)}
            if rest and all((c < 0 for x, c in rest.items())):
                號, 量 = (1, {x: -c for x, c in rest.items()})
            elif rest and all((c > 0 for x, c in rest.items())):
                號, 量 = (-1, dict(rest))
            else:
                continue
            定義.append((i, v, k, 號, 量))
            現[k] = v
            帳變[v] = (k, None)
        j = 0
        while j < len(定義):
            i, v, k, 號, 量 = 定義[j]
            t += 1
            if j + 1 < len(定義):
                i2, v2, k2, 號2, 量2 = 定義[j + 1]
                if 號 != 號2 and k[1] == k2[1] and (量 == 量2) and (k != k2):
                    事件.append((t, [(k, 號, 量, v), (k2, 號2, 量2, v2)]))
                    用掉 |= {i, i2}
                    帳變[v] = (k, t)
                    帳變[v2] = (k2, t)
                    j += 2
                    continue
            事件.append((t, [(k, 號, 量, v)]))
            用掉.add(i)
            帳變[v] = (k, t)
            j += 1
        for v, (k, tt) in 帳變.items():
            self.對照[v] = f"{self.碼(k[0], '人')}.{self.碼(k[1], '物')}@t{tt}"
        起0 = {物 for _, 主, 物 in getattr(w, '未起', None) or []}
        全變 = []
        for e in eqs:
            for x in e:
                if x != 1 and x not in 全變:
                    全變.append(x)
        for x, y, _ in cap['延後']:
            for z in (x, y):
                if z not in 全變:
                    全變.append(z)
        for x in ER._目變(cap['目']):
            if x not in 全變:
                全變.append(x)
        量行, 已值 = ([], set())
        for x in 全變:
            if x in self.對照:
                continue
            if x in 字:
                量行.append(f'量 {self.量(x)} = {_字(字[x])} ; 命名數字')
                已值.add(x)
        關行 = []
        末t = max([t] + [0])
        for i, e in enumerate(eqs):
            if i in 用掉:
                continue
            vs = [x for x in e if x != 1]
            if len(vs) == 1 and vs[0] in 字 and (e[vs[0]] * 字[vs[0]] + e.get(1, 0) == 0):
                continue
            if len(vs) == 1 and vs[0] not in self.對照 and (vs[0] not in 已值) and (e[vs[0]] == 1):
                量行.append(f'量 {self.量(vs[0])} = {_字(-e.get(1, F(0)))}')
                已值.add(vs[0])
                continue
            if len(vs) == 1 and vs[0] in self.對照:
                k, tt = 帳變[vs[0]]
                val = -e.get(1, F(0)) / e[vs[0]]
                關行.append(f"t{tt} 量({self.碼(k[0], '人')}, {self.碼(k[1], '物')}, {_字(val)})   # 等式{i}")
                continue
            k0 = e.get(1, F(0))
            if len(vs) == 2:
                a, b = vs
                ca, cb = (e[a], e[b])
                if k0 == 0:
                    關行.append(f't{末t} 比較({self.項(a)}, {self.項(b)}, 量, 倍 {_字(-cb / ca)})   # 等式{i}')
                    continue
                if ca == -cb:
                    關行.append(f't{末t} 比較({self.項(a)}, {self.項(b)}, 量, 差 {_字(-k0 / ca)})   # 等式{i}')
                    continue
            正 = {x: c for x, c in e.items() if x == 1 and c > 0 or (x != 1 and c > 0)}
            負 = {x: -c for x, c in e.items() if x == 1 and c < 0 or (x != 1 and c < 0)}
            if not 正:
                正, 負 = (負, 正)
            if not 負:
                關行.append(f't{末t} 加總(0, {self.式(正)})   # 等式{i}')
                continue
            部 = [self.式({x: c}) for x, c in 負.items()]
            關行.append(f"t{末t} 加總({self.式(正)}, {', '.join(部)})   # 等式{i}")
        for x, y, 積 in cap['延後']:
            關行.append(f't{末t} 比較({_字(積)}, {self.項(x)}, 量, 倍 {self.項(y)})   # 延後 x×y＝積')
        for x in 全變:
            if x not in self.對照 and x not in 已值:
                量行.insert(0, f'量 {self.量(x)} = ?')
        移行 = []
        for tt, 邊們 in 事件:
            if len(邊們) == 2:
                (k1, h1, q1, _), (k2, h2, _, _) = 邊們
                甲, 乙 = (k1, k2) if h1 < 0 else (k2, k1)
                移行.append(f"t{tt} 移轉({self.碼(甲[0], '人')} -> {self.碼(乙[0], '人')}, {self.碼(甲[1], '物')}, {self.式(q1)})")
            else:
                k, h, q, _ = 邊們[0]
                端 = f"外 -> {self.碼(k[0], '人')}" if h > 0 else f"{self.碼(k[0], '人')} -> 外"
                移行.append(f"t{tt} 移轉({端}, {self.碼(k[1], '物')}, {self.式(q)})")
        目 = cap['目']

        def 目式(m):
            if isinstance(m, dict):
                return self.式(m)
            if isinstance(m, tuple) and m[0] in ('積', '和', '減'):
                a, b = (目式(m[1]), 目式(m[2]))
                if a is None or b is None:
                    return None
                return f"({a}) {('*' if m[0] == '積' else '+' if m[0] == '和' else '-')} ({b})"
            return None
        問 = 目式(目)
        if 問 is None:
            return (None, f'所求型未轉：{(目[0] if isinstance(目, tuple) else type(目).__name__)}')
        名行 = []
        for (類, 字串), c in sorted(self.名.items(), key=lambda x: (x[0][0], int(re.sub('\\D', '', x[1])))):
            標 = '人' if 類 == '人' else _寫死標(字串, '可分' + (' 起始0' if 字串 in 起0 else ''))
            名行.append(f'名 {c} = {字串} ; {標}')
        self.行 = 名行 + 量行 + 移行 + 關行 + [f'問 {問}']
        return ('\n'.join(self.行) + '\n', None)

def _線(expr, 名):
    expr = _sp.expand(expr)
    syms = sorted(expr.free_symbols, key=str)
    if syms:
        try:
            P = _sp.Poly(expr, *syms)
        except Exception:
            return None
        if P.total_degree() > 1:
            return None
    d = {}
    for s in syms:
        c = expr.coeff(s)
        if c.free_symbols:
            return None
        d[名(s)] = F(str(c))
    k = expr.subs({s: 0 for s in syms})
    if k != 0:
        d[1] = F(str(k))
    return {x: c for x, c in d.items() if c != 0}

def _關係網表(過程):
    等 = next((x for x in 過程 if str(x).startswith('等式：')), None)
    求 = next((x for x in 過程 if str(x).startswith('所求：')), None)
    if not 等 or not 求:
        return (None, None, '關係網：過程沒有等式／所求行')
    段們 = 等[3:].split('；')
    cand = [a for a in _sp抓 if a and isinstance(a[0], (list, tuple)) and (len(a[0]) == len(段們)) and all((isinstance(e, _sp.Equality) for e in a[0]))]
    if not cand:
        return (None, None, '關係網：等式對不上 solve 紀錄')
    eqs = cand[-1][0]
    名表 = {}
    for e, 段 in zip(eqs, 段們):
        s = f'{e.lhs} = {e.rhs}'
        部 = re.split('(x\\d+)', s)
        pat, 組 = ('', [])
        for p in 部:
            if re.fullmatch('x\\d+', p):
                if p in 組:
                    pat += f'(?P={p})'
                else:
                    組.append(p)
                    pat += f'(?P<{p}>.+?)'
            else:
                pat += re.escape(p)
        m = re.fullmatch(pat, 段.strip())
        if not m:
            return (None, None, '關係網：名字對不回')
        for p in 組:
            if 名表.setdefault(p, m.group(p)) != m.group(p):
                return (None, None, '關係網：同一變數兩個名字')
    反 = {v: k for k, v in 名表.items()}
    目名 = 求[3:].strip()
    if 目名 in 反:
        目 = {反[目名]: F(1)}
    elif 目名.startswith('合計 ') and all((n in 反 for n in 目名[3:].split('＋'))):
        目 = {反[n]: F(1) for n in 目名[3:].split('＋')}
    elif '−' in 目名 and all((n in 反 for n in 目名.split('−', 1))):
        a, b = 目名.split('−', 1)
        目 = {反[a]: F(1), 反[b]: F(-1)}
    else:
        return (None, None, f'關係網：所求型未轉（{目名[:20]}）')
    線們 = []
    for e in eqs:
        d = _線(e.lhs - e.rhs, str)
        if d is None:
            return (None, None, '關係網：非一次等式')
        線們.append(d)
    cap = {'w': None, 'eqs': 線們, '延後': [], '目': 目}
    tr = _轉(cap)
    表, 因 = tr.轉()
    if 表:
        註 = [f'# {k} = {v}' for k, v in sorted(名表.items())]
        表 = '# 來源：A1四十七 關係網通用（樣板路線）\n' + '\n'.join(註) + '\n' + 表
    return (表, tr if 表 else None, 因)

def _寫死標(字, 標):
    try:
        from 常識 import 常識預設 as D
        return D.寫死標(字, 標)
    except Exception:
        return 標

def _單帳表(過程, 物=None):
    行們, t, 未 = ([], 0, set())

    def 值(s):
        s = s.strip()
        m = re.fullmatch('(\\d+(?:\\.\\d+)?%|\\d+/\\d+|\\d+(?:\\.\\d+)?)×當下(?:＝.*)?', s)
        if m:
            w = m.group(1)
            return f"{(_字(F(w[:-1]) / 100) if w.endswith('%') else w)} * 人1.物1"
        m = re.fullmatch('(\\d+(?:\\.\\d+)?)×(\\d+(?:\\.\\d+)?)(?:＝.*)?', s)
        if m:
            return f'{m.group(1)} * {m.group(2)}'
        s = s.split('＝')[-1].strip()
        if re.fullmatch('-?\\d+(?:\\.\\d+)?(?:/\\d+)?', s):
            return _字(F(s))
        try:
            e = _sp.sympify(s)
        except Exception:
            return None
        for z in e.free_symbols:
            未.add(str(z))
        return str(e).replace('**', '^') if '**' not in str(e) else None
    起 = None
    終 = None
    求 = None
    for x in 過程:
        x = str(x)
        if x.startswith('起點＝'):
            起 = 值(x[3:])
        elif x.startswith(('流入 ', '流出 ')):
            v = 值(re.sub('^流[入出] [+−]?', '', x))
            if v is None:
                return (None, '單帳：流量讀不回')
            t += 1
            行們.append(f"t{t} 移轉({('外 -> 人1' if x.startswith('流入') else '人1 -> 外')}, 物1, {v})")
        elif x.startswith('終態＝'):
            終 = 值(x[3:])
        elif x.startswith('所求：'):
            求 = x[3:]
    if 起 is None and (not any(('起點(x)' in str(x) for x in 過程))):
        return (None, '單帳：沒有起點')
    if any(('起點(x)' in str(x) for x in 過程)):
        起 = 'x'
        未.add('x')
    物行 = '名 物1 = 帳上的物 ; 可分'
    if 物 and os.environ.get('名詞屬性查表', '1') == '1':
        標 = _寫死標(物, '可分')
        if 標 != '可分':
            物行 = f'名 物1 = {物}' + (f' ; {標}' if 標 else '')
    頭 = ['# 來源：A1四十七 單帳流水（樣板路線）', '名 人1 = 帳主 ; 人', 物行] + [f'量 {z} = ?' for z in sorted(未)]
    頭.append(f't0 量(人1, 物1, {起})')
    if 終 is not None:
        行們.append(f't{t} 量(人1, 物1, {終})')
    if 求 is None:
        return (None, '單帳：沒有所求')
    if 求.startswith('剩'):
        問 = f'問 人1.物1@t{t}'
    elif 求.startswith('起點'):
        問 = '問 人1.物1@t0'
    elif 求.startswith('那一筆') and len(未) == 1:
        問 = f'問 {next(iter(未))}'
    else:
        return (None, f'單帳：所求型未轉（{求[:10]}）')
    return ('\n'.join(頭 + 行們 + [問]) + '\n', None)

def _正規(s):
    return re.sub('\\s+', ' ', str(s)).strip()

def _樣板旁路(過程, 主, 題文):
    if 主.get('status') != 'ok':
        return None
    if any((x.startswith('（A1三十一：關係量 樣板）') for x in 過程)):
        mod = sys.modules.get('英文樣板_A1三十一')
        們 = list(dict.fromkeys((d['表'] for d in getattr(mod, '事實旁路', None) or [] if _正規(d['題']) == _正規(題文))))
        if not 們:
            return ('A1關係量', None, '關係量旁路：樣板沒對原題文吐事實表')
        if len(們) > 1:
            return ('A1關係量', None, f'關係量旁路：同題文 {len(們)} 張候選表（ID 0～{len(們) - 1}），待概念／守門裁定')
        return ('A1關係量', 們[0], None)
    族 = next((k for k in ('A1三十六:期間鏈合計', 'A1三十六:時間軸量', 'A1三十六:週日均高', 'A1倍數表:倍數組合') if any((k in x for x in 過程))), None)
    if 族:
        們 = list(dict.fromkeys((d['表'] for d in FB.旁路 if d['來源'] == 族 and _正規(d['題']) == _正規(題文))))
        源 = '組成分堆' if 族 == 'A1倍數表:倍數組合' else 'A1期段鏈'
        if not 們:
            return (源, None, f'{族} 旁路：樣板沒對原題文吐事實表')
        if len(們) > 1:
            return (源, None, f'{族} 旁路：同題文 {len(們)} 張候選表，待概念／守門裁定')
        return (源, 們[0], None)
    串 = '\n'.join(過程).replace('：', ':')
    for 族 in dict.fromkeys((d['來源'] for d in FB.旁路)):
        if ':' in 族 and 族 in 串:
            們 = list(dict.fromkeys((d['表'] for d in FB.旁路 if d['來源'] == 族 and _正規(d['題']) == _正規(題文)))) or list(dict.fromkeys((t for _, t in _收旁(題文, {族}))))
            if not 們:
                continue
            if len(們) > 1:
                return (族, None, f'{族} 旁路：同題文 {len(們)} 張候選表，待概念／守門裁定')
            return (族, 們[0], None)
    return None

def _停解候選(題文, caps):
    們 = []
    mod = sys.modules.get('英文樣板_A1三十一')
    for d in getattr(mod, '事實旁路', None) or []:
        if _正規(d['題']) == _正規(題文):
            們.append(('A1關係量', d['表']))
    源名 = {'A1四十七:關係網通用': 'A1關係網', 'A1四十七:單帳流水': 'A1單帳', '移轉接頭': '移轉接頭', 'A1四十九:全距倍最低': 'A1全距', '省略基準倍': '省略基準倍', '位置帳': '位置帳', '種類改變': '組成分堆', 'A1倍數表:倍數組合': '組成分堆', '比率表': '組成分堆', 'A1八七:通用問句': 'A1八七', 'A1四十七:其餘分割': '組成分堆', 'A1四十七:量綱鏈54': 'A1量綱鏈', 'A1四十七:價量帳': '組成分堆'}
    for 源, 表 in _收旁(題文):
        們.append((源名.get(源, 'A1期段鏈'), 表))
    caps = [c for c in caps if c['w'] is not None]
    if caps:
        w = caps[-1]['w']
        字 = dict(getattr(w, '字', {}) or {})

        def 原值(c):
            有 = {k for e in c['eqs'] for k in e if k != 1 and len(e) <= 2 and (k in 字) and (e[k] * 字[k] + e.get(1, 0) == 0)}
            return 有 == {k for k in 字 if any((k in e for e in c['eqs']))}
        本們 = [c for c in caps if c['w'] is w and 原值(c)] or [c for c in caps if c['w'] is w]
        丟 = [x for x in getattr(w, '過程', None) or [] if str(x).startswith(('【丟失】', '沒答：問句的條件讀不出'))]
        if not 丟:
            try:
                表, _ = _轉(本們[0]).轉()
            except Exception:
                表 = None
            if 表:
                們.append(('主讀法帳本', 表))
    out, 見 = ([], set())
    for 源, 表 in 們:
        if 表 not in 見:
            見.add(表)
            out.append((源, 表))
    return out

def _關係標開():
    return os.environ.get('比較關係標', '1') != '0'
_比較行 = re.compile('^(t\\d+(?:\\.\\d+)?\\s+比較\\((\\w+)\\.(\\w+)@t\\d+,\\s*(\\w+)\\.(\\w+)@t\\d+,\\s*[^,]+,\\s*倍\\s+([^)]+)\\))(.*)$')

def _詞根(字):
    字 = str(字 or '').strip().lower().split()[-1] if str(字 or '').strip() else ''
    if len(字) > 4:
        字 = 字[:-2] if 字.endswith(('ies', 'es')) else 字[:-1]
    return re.escape(字)

def _關係詞():
    P = 概念詞.正規
    含 = 概念詞.說法('量·含量')
    百 = '(?:' + '|'.join((re.escape(w) for w in 含 if w in ('%', 'percent'))) + ')'
    return ('(?:as|so)\\s+(?:many|much)', f"(?:{P('運算·比例')}|{P('量·順位·序詞')})", P('句構·倒裝部分整體'), 百, f"(?:{P('運算·每')}|{P('單位·一')})", P('運算·每'))

def 標關係(表, 題文):
    if not 表 or not 題文 or (not _關係標開()):
        return 表
    比, 分, 之, 百, 每前, 每後 = _關係詞()
    名 = {}
    for s in 表.splitlines():
        m = re.match('^名\\s+(\\w+)\\s*=\\s*([^;#]+)', s.strip())
        if m:
            名[m.group(1)] = m.group(2).strip()
    q = re.sub('\\s+', ' ', str(題文))
    out = []
    for s in 表.splitlines():
        m = _比較行.match(s.strip())
        if not m or '關=' in s or m.group(3) == m.group(5):
            out.append(s)
            continue
        甲, 乙 = (_詞根(名.get(m.group(3))), _詞根(名.get(m.group(5))))
        關 = None
        if 甲 and 乙:
            if re.search(f'\\b{比}\\s+(?:\\w+\\s+){{0,2}}?{甲}\\w*\\s+(?:\\w+\\s+){{0,2}}?as\\s+(?:\\w+\\s+){{0,3}}?{乙}', q, re.I):
                關 = '比較'
            elif re.search(f'\\b{分}s?\\s+{之}\\s+(?:\\w+\\s+){{0,2}}?{乙}|{百}\\s+{之}\\s+(?:\\w+\\s+){{0,2}}?{乙}', q, re.I):
                關 = '部分'
            elif re.search(f'\\b{每前}\\s+(?:\\w+\\s+)?{乙}|{乙}\\w*\\s+{每後}\\b', q, re.I):
                關 = '每份'
        out.append(f'{s}   # 關={關}' if 關 else s)
    return '\n'.join(out) + ('\n' if 表.endswith('\n') else '')

def 讀(題文, 停求解=False):
    out = _讀(題文, 停求解)
    if out.get('表'):
        try:
            out['表'] = 標關係(out['表'], 題文)
        except Exception:
            pass
    return out

def _讀(題文, 停求解=False):
    _抓.clear()
    _世們.clear()
    _sp抓.clear()
    FB.旁路.clear()
    FB.改寫註.clear()
    _掛A47()
    for _m in ('英文樣板_A1三十一',):
        _l = getattr(sys.modules.get(_m), '事實旁路', None)
        if _l is not None:
            _l.clear()
    _停[0] = bool(停求解)
    try:
        主 = ER.解(題文)
    except Exception as ex:
        主 = {'status': 'refuse', 'value': None, '拒因': f'例外 {type(ex).__name__}'}
    finally:
        _停[0] = False
    out = {'主': 主, '表': None, '未轉因': None, '主值': None, '對照': {}, '主解': {}, '來源': None}
    if 停求解:
        import 因果模擬 as CS
        移轉 = None
        try:
            import 事實表移轉 as _移
            移轉 = _移.吐(題文)
            out['移轉結'] = 移轉['結']
        except Exception:
            pass
        try:
            import 事實表句型 as _句
            _句.吐(題文)
        except Exception:
            pass
        try:
            import 事實表移轉 as _移
            if _移.位置帳開():
                _移.吐位置(題文)
        except Exception:
            pass
        候 = _停解候選(題文, list(_抓))
        判們 = []
        for 源, 表 in 候:
            try:
                r = CS.模擬(表)[0]
                判們.append((源, r['判'], r['值']))
            except Exception as ex:
                判們.append((源, '拒', None))
        值們 = list(dict.fromkeys((v for _, j, v in 判們 if j == '答')))
        out['停解候選'] = [(s, j, None if v is None else str(v)) for s, j, v in 判們]
        if 移轉 is not None and 移轉['結'] == '庫存矛盾':
            out.update(來源='移轉接頭', 表=移轉['表'], 未轉因=None)
            return out
        if len(值們) == 1:
            i = next((i for i, (_, j, v) in enumerate(判們) if j == '答' and v == 值們[0]))
            out.update(來源=候[i][0], 表=候[i][1])
        elif len(值們) > 1:
            out['未轉因'] = f'停求解：{len(值們)} 張候選表答案不同（歧義，不選）'
        elif 候:
            out.update(來源=候[0][0], 表=候[0][1])
        else:
            out['未轉因'] = '停求解：沒有求解前吐的表'
        return out
    過程 = [str(x) for x in 主.get('過程') or []]
    旁 = _樣板旁路(過程, 主, 題文)
    if 旁 is not None:
        out.update(來源=旁[0], 表=旁[1], 未轉因=旁[2], 主值=主.get('value'))
        return out
    for 標, 源, 名 in (('A1四十七:關係網通用', 'A1四十七:關係網通用', 'A1關係網'), ('A1四十七:單帳鏈·單帳流水', 'A1四十七:單帳流水', 'A1單帳')):
        if 主.get('status') == 'ok' and any((標 in x for x in 過程)):
            們 = list(dict.fromkeys((t for _, t in _收旁(題文, {源}))))
            if len(們) == 1:
                out.update(表=們[0], 未轉因=None, 來源=名, 主值=主.get('value'))
                return out
    if 主.get('status') == 'ok' and any(('A1四十七:關係網通用' in x for x in 過程)):
        try:
            表, tr, 因 = _關係網表(過程)
        except Exception as ex:
            表, tr, 因 = (None, None, f'關係網轉接例外 {type(ex).__name__}: {ex}')
        out.update(表=表, 未轉因=因, 來源='A1關係網', 主值=主.get('value'))
        if tr is not None:
            out['對照'] = {k: tr.量(k) for k in tr.量名}
        return out
    if 主.get('status') == 'ok' and any(('A1四十七:單帳鏈·單帳流水' in x for x in 過程)):
        表, 因 = _單帳表(過程)
        out.update(表=表, 未轉因=因, 來源='A1單帳', 主值=主.get('value'))
        return out
    caps = [c for c in _抓 if c['w'] is not None]
    if not caps:
        out['未轉因'] = '沒有帳本（主讀法沒走 _解交：樣板／族路線或讀不出）'
        return out
    out['來源'] = '主讀法帳本'
    w = caps[-1]['w']
    字 = dict(getattr(w, '字', {}) or {})

    def 原值(c):
        有 = {k for e in c['eqs'] for k in e if k != 1 and len(e) <= 2 and (k in 字) and (e[k] * 字[k] + e.get(1, 0) == 0)}
        return 有 == {k for k in 字 if any((k in e for e in c['eqs']))}
    本們 = [c for c in caps if c['w'] is w and 原值(c)] or [c for c in caps if c['w'] is w]
    cap = 本們[0]
    最後 = 本們[-1]
    out['主值'] = 最後['值']
    out['主解'] = {k: ER.值(e, 最後['解']) for k, e in 最後['解'].items()}
    if 主.get('status') == 'ok' and (最後['值'] is None or F(最後['值']) != F(str(主.get('value')))):
        out['未轉因'] = '帳本不是原答出處（原答出自別條路：' + next((x[:40] for x in reversed(過程) if x.startswith('（')), '?') + '）'
        return out
    try:
        tr = _轉(cap)
        表, 因 = tr.轉()
    except Exception as ex:
        表, 因 = (None, f'轉接例外 {type(ex).__name__}: {ex}')
        tr = None
    丟 = [x for x in 過程 if x.startswith('【丟失】') or x.startswith('沒答：問句的條件讀不出')]
    if 表 and 丟:
        表 = 表.replace('\n問 ', '\n' + '\n'.join(('背 ' + re.sub('\\s+', ' ', x)[:150] for x in 丟)) + '\n問 ', 1)
        out['丟失'] = 丟
    out['表'], out['未轉因'] = (表, 因)
    if tr is not None:
        out['對照'] = {**{k: tr.量(k) for k in tr.量名}, **tr.對照}
    return out
