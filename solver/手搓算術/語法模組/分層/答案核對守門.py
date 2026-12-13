# -*- coding: utf-8 -*-
import ast
import itertools
import re
import sys as _sys
from fractions import Fraction
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
螺旋宣告 = [{'名': '合計名單核對', '檔': '分層\\答案核對守門.py', '階': 1, '吃': ['擁有', '單價'], '禁': [], '寫': ['拒（查錯：答案用到問句點名以外的兄弟）'], '來源洞': ['變形-獵1202d-053', '變形-獵1202d-047', '變形-獵1202d-134', '變形-獵1202d-155', '變形-獵1202d-167', '變形-獵1202d-114', '變形-獵1202d-028', '變形-獵1202d-036', '變形-獵1202d-086', '變形-獵1202d-096', '變形-獵1202d-149', '變形-獵1202d-161'], '前綴': '守門·合計名單', '開關': '--不要A1十七合計名單', '守': ['答案式展開成單項式、葉對回事實行；某單項式用到一組兄弟名字卻沒有問句點名的那幾個 → 拒（讀錯）'], '入口': '量_正版卡全部 跑()（所有欄）／答案核對守門.守結果', '註': 'A1 第十七任；外層答案自我核對，不動各塊本體'}, {'名': '主人有量核對', '檔': '分層\\答案核對守門.py', '階': 1, '吃': ['擁有'], '禁': [], '寫': ['拒（查錯：問的人卡上沒有量）'], '來源洞': ['變形-獵1202d-027', '變形-獵1202d-083', '變形-獵1202d-090', '變形-獵1202d-059', '變形-獵1202d-130'], '前綴': '守門·主人有量', '開關': '--不要A1十七主人有量', '守': ["問 her／X's friend 等描述式主人、卡上沒有那個詞；或所求人名只出現在沒數字的關係行 → 拒（缺資訊）"], '入口': '量_正版卡全部 跑()（所有欄）／答案核對守門.守結果', '註': 'A1 第十七任；補 所求主人守門 擋不到的說法'}, {'名': '問差所求核對', '檔': '分層\\答案核對守門.py', '階': 1, '吃': ['比較'], '禁': [], '寫': ['拒（查錯：問差答成其中一邊）'], '來源洞': ['變形-獵1202d-069'], '前綴': '守門·問差所求', '開關': '--不要A1十七問差所求', '守': ['問句主句問比較差、帳欄 ask 是單一量、答案是程式腦前綴式 → 拒（讀錯）'], '入口': '量_正版卡全部 跑()（所有欄）／答案核對守門.守結果', '註': 'A1 第十七任；補 問差守門 跳過前綴式的洞'}]
開名單 = '--不要A1十七合計名單' not in _sys.argv
開主人 = '--不要A1十七主人有量' not in _sys.argv
開問差 = '--不要A1十七問差所求' not in _sys.argv
開數品項 = '--不要A1十八數品項' not in _sys.argv
_算 = {'add', 'sub', 'mul', 'div', '加', '減', '乘', '除', '負號', 'neg'}
_非名 = {'-', '—', '?', '？', '', 'x', 'each', 'total', 'start', 'end', 'now', 'before', 'after', 'left', 'maximum', 'minimum'}

def _數(s):
    s = str(s).strip().replace(',', '').replace('$', '')
    if not re.fullmatch('-?\\d+(?:\\.\\d+)?(?:/\\d+)?', s):
        return None
    try:
        return Fraction(s)
    except (ValueError, ZeroDivisionError):
        return None

def _名(s):
    s = str(s).strip().lower().replace('_', ' ')
    return ' '.join((Z.單數(w) for w in re.findall('[a-z]+', s)))

def _詞(s):
    return {Z.單數(w) for w in re.findall('[a-z]+', str(s).lower())}

def _問句(lines):
    for l in lines:
        s = str(l).strip()
        if s.startswith('ask(') and '"' in s:
            return s.split('"', 1)[1].rsplit('"', 1)[0]
    return ''

def _主句(問):
    q = 問.strip()
    m = re.match('(?i)(?:if|when|given|assuming|after|since)\\b[^?]*?,\\s*(?=(?:how|what|which|who|calculate|find|determine)\\b)', q)
    if m:
        q = q[m.end():]
    return re.split(',?\\s+\\b(?:if|given|when|assuming|knowing)\\b', q, maxsplit=1, flags=re.I)[0]

def _事實行(lines):
    return [(i, t, raw) for i, t, raw in Z.讀行(list(lines)) if t.名 not in ('ask', '參考算法') and '#常識' not in raw.replace(' ', '')]

def _名格(t):
    出 = []
    for p, a in enumerate(t):
        if isinstance(a, EQ.呼):
            continue
        s = str(a).strip()
        if _數(s) is not None or s.lower() in _非名 or (not re.search('[a-z]', s.lower())):
            continue
        出.append((p, _名(s)))
    return 出

def _呼們(t, 祖=()):
    出 = [(t, 祖)]
    for a in t:
        if isinstance(a, EQ.呼):
            出 += _呼們(a, 祖 + (t.名,))
    return 出

class _卡:

    def __init__(self, lines):
        self.行 = _事實行(lines)
        self.實 = {}
        self.組 = {}
        self.數 = {}
        self.呼 = []
        for i, t, raw in self.行:
            for c, 祖 in _呼們(t):
                if c.名 in _算 or c.名 == 'equation':
                    continue
                格 = _名格(c)
                names = tuple((n for _, n in 格))
                self.呼.append((i, names))
                for p, n in 格:
                    鍵 = (c.名, p, tuple((m for q, m in 格 if q != p)))
                    self.組.setdefault(鍵, set()).add(n)
                    if c is t:
                        self.實.setdefault(i, set()).add((鍵, n))
            for c, _ in _呼們(t):
                for a in c:
                    if not isinstance(a, EQ.呼) and (v := _數(a)) is not None:
                        self.數.setdefault(v, set()).add(i)

    def 數行(self, v):
        行們 = self.數.get(v, set())
        if not 行們:
            return None
        實們 = {frozenset(self.實.get(i, ())) for i in 行們}
        return next(iter(行們)) if len(實們) == 1 and frozenset() not in 實們 else None

    def 名行(self, names):
        names = tuple((n for n in (_名(x) for x in names) if n and n not in _非名 and (_數(n) is None)))
        if not names:
            return set()
        return {i for i, ns in self.呼 if ns[:len(names)] == names and i in self.實}

class _葉:
    __slots__ = ('數', '名')

    def __init__(self, 數=None, 名=None):
        self.數, self.名 = (數, 名)

def _乘(A, B):
    return [(s1 * s2, l1 + l2) for (s1, l1), (s2, l2) in itertools.product(A, B)]

def _展(n):
    if isinstance(n, _葉):
        return [(1, [n])]
    op, ks = n
    if op == 'neg':
        return [(-s, l) for s, l in _展(ks[0])]
    if op == '+':
        return [m for k in ks for m in _展(k)]
    if op == '-':
        出 = list(_展(ks[0]))
        for k in ks[1:]:
            出 += [(-s, l) for s, l in _展(k)]
        return 出
    if op == '*':
        出 = [(1, [])]
        for k in ks:
            出 = _乘(出, _展(k))
            if len(出) > 300:
                raise ValueError('太大')
        return 出
    if op == '/':
        出 = _展(ks[0])
        for k in ks[1:]:
            分母 = [葉 for _, l in _展(k) for 葉 in l]
            出 = [(s, l + 分母) for s, l in 出]
        return 出
    if op == '葉們':
        return [(1, [葉 for k in ks for _, l in _展(k) for 葉 in l])]
    raise ValueError(op)

def _前綴(s):
    t = s.split()
    if not t or not all((w in ('加', '減', '乘', '除', '負號') or _數(w) is not None for w in t)) or (not any((w in ('加', '減', '乘', '除') for w in t))):
        return None
    i = [0]

    def 讀():
        w = t[i[0]]
        i[0] += 1
        if w == '負號':
            return ('neg', [讀()])
        if w in ('加', '減', '乘', '除'):
            a = 讀()
            b = 讀()
            return ({'加': '+', '減': '-', '乘': '*', '除': '/'}[w], [a, b])
        return _葉(數=_數(w))
    樹 = 讀()
    return 樹 if i[0] == len(t) else None

def _中綴(s):
    s2 = s.replace('×', '*').replace('÷', '/').replace('−', '-').replace('＋', '+').replace('·', '*')
    具名 = {}

    def 換(m):
        k = f'9{len(具名) + 1:03d}7531'
        參 = [a.strip() for a in m.group(2).split(',') if a.strip()]
        具名[Fraction(k)] = tuple(參 + [m.group(1).strip()])
        return k
    s2 = re.sub("([a-z][a-z _'’]*)\\(([^()]*)\\)", 換, s2)
    if not re.fullmatch('[\\d\\s.+\\-*/()]+', s2) or not re.search('[+\\-*/]', s2):
        return None
    try:
        tree = ast.parse(s2.strip(), mode='eval').body
    except SyntaxError:
        return None

    def 轉(n):
        if isinstance(n, ast.BinOp):
            op = {ast.Add: '+', ast.Sub: '-', ast.Mult: '*', ast.Div: '/'}.get(type(n.op))
            if op is None:
                raise ValueError('op')
            if op == '/' and isinstance(n.left, ast.Constant) and isinstance(n.right, ast.Constant):
                return _葉(數=Fraction(str(n.left.value)) / Fraction(str(n.right.value)))
            return (op, [轉(n.left), 轉(n.right)])
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            return ('neg', [轉(n.operand)])
        if isinstance(n, ast.Constant):
            v = Fraction(str(n.value))
            return _葉(名=具名[v]) if v in 具名 else _葉(數=v)
        raise ValueError('node')
    return 轉(tree)

def _呼叫解析(s):
    i = [0]

    def 讀():
        j = i[0]
        while i[0] < len(s) and s[i[0]] not in '(),':
            i[0] += 1
        頭 = s[j:i[0]].strip()
        if i[0] < len(s) and s[i[0]] == '(':
            i[0] += 1
            參 = []
            while True:
                參.append(讀())
                if i[0] >= len(s):
                    raise ValueError('括號')
                if s[i[0]] == ',':
                    i[0] += 1
                    continue
                if s[i[0]] == ')':
                    i[0] += 1
                    break
            return ('呼', 頭, 參)
        return 頭
    v = 讀()
    if s[i[0]:].strip():
        raise ValueError('尾')
    return v

def _呼叫樹(v):
    if isinstance(v, str):
        x = _數(v)
        return _葉(數=x) if x is not None else None
    _, 名, 參 = v
    名 = 名.strip()
    if 名 in ('add', 'sub', 'mul', 'div'):
        子 = [_呼叫樹(a) for a in 參]
        if any((k is None for k in 子)):
            raise ValueError('葉')
        return ({'add': '+', 'sub': '-', 'mul': '*', 'div': '/'}[名], 子)
    if 名 in ('ceil', 'floor', 'round', 'max', 'min', 'abs'):
        子 = [k for k in (_呼叫樹(a) for a in 參) if k is not None]
        return ('葉們', 子)
    names = [a for a in 參 if isinstance(a, str) and _數(a) is None]
    數 = next((_數(a) for a in 參 if isinstance(a, str) and _數(a) is not None), None)
    return _葉(數=數, 名=tuple(names))

def _量綱鏈樹(式):
    try:
        segs = ast.literal_eval(式)
    except (ValueError, SyntaxError):
        return None
    if not isinstance(segs, list) or not all((isinstance(g, list) for g in segs)):
        return None

    def 名葉(s):
        s = str(s)
        m = re.match('合計\\((.*)\\)$', s)
        if m:
            return ('+', [名葉(p) for p in re.split('\\+(?=[^\\[\\]]*(?:\\[|$))', m.group(1))])
        m = re.match('[^\\[]*\\[(.*)\\]$', s)
        if not m:
            raise ValueError('名')
        try:
            parts = ast.literal_eval('[' + m.group(1) + ']')
        except (ValueError, SyntaxError):
            raise ValueError('名')
        names = [p for p in parts if _數(p) is None]
        數 = next((_數(p) for p in parts if _數(p) is not None), None)
        return _葉(數=數, 名=tuple(names))
    項 = []
    for g in segs:
        乘 = []
        除 = []
        for 名, e in g:
            (乘 if e > 0 else 除).append(名葉(名))
        k = ('*', 乘) if 乘 else _葉()
        項.append(('/', [k] + 除) if 除 else k)
    return ('+', 項)

def _總額反解樹(式):
    segs = ast.literal_eval(式)
    if not isinstance(segs, list) or len(segs) < 3 or (not all((isinstance(g, list) for g in segs))):
        return None

    def 鏈(g):
        乘, 除 = ([], [])
        for 名, e in g:
            m = re.match('[^\\[]*\\[(.*)\\]$', str(名))
            if not m:
                raise ValueError('名')
            parts = ast.literal_eval('[' + m.group(1) + ']')
            葉 = _葉(數=next((_數(p) for p in parts if _數(p) is not None), None), 名=tuple((p for p in parts if _數(p) is None)))
            (乘 if e > 0 else 除).append(葉)
        k = ('*', 乘) if 乘 else _葉()
        return ('/', [k] + 除) if 除 else k
    T, 段們, C = (鏈(segs[0]), [鏈(g) for g in segs[1:-1]], 鏈(segs[-1]))
    return ('/', [('-', [T] + 段們), C])
開總額反解 = '--不要守bug修總額反解' not in _sys.argv

def 單項式(式, 總額反解=False):
    if isinstance(式, (list, tuple)) and 式 and all((isinstance(g, (list, tuple)) for g in 式)):
        式 = repr([[tuple(x) for x in g] for g in 式])
    if not isinstance(式, str):
        return None
    s = 式.strip()
    if not s or s == 'None':
        return None
    try:
        if s.startswith('[['):
            樹 = _總額反解樹(s) if 總額反解 and 開總額反解 else None
            if 樹 is None:
                樹 = _量綱鏈樹(s)
        else:
            樹 = _前綴(s)
            if 樹 is None:
                末 = s.split('：')[-1].strip()
                樹 = _中綴(末)
                if 樹 is None and re.match('[a-z]+\\(', 末):
                    樹 = _呼叫樹(_呼叫解析(末))
        return _展(樹) if 樹 is not None and (not isinstance(樹, str)) else None
    except (ValueError, IndexError, RecursionError, ZeroDivisionError, SyntaxError):
        return None

def _是前綴(式):
    return isinstance(式, str) and _前綴(式.strip()) is not None

def _單項實(卡, l):
    實 = set()
    沒對 = []
    for 葉 in l:
        if 葉.名:
            行們 = 卡.名行(葉.名)
            if 行們:
                for i in 行們:
                    實 |= 卡.實.get(i, set())
                continue
        if 葉.數 is not None and 葉.數 != 1:
            i = 卡.數行(葉.數)
            if i is not None:
                實 |= 卡.實.get(i, set())
            else:
                沒對.append(葉.數)
    if len(沒對) >= 2:
        p = Fraction(1)
        for v in 沒對:
            p *= v
        for v in (p, 1 / p if p else None):
            i = 卡.數行(v) if v else None
            if i is not None:
                實 |= 卡.實.get(i, set())
                break
    return 實

def _加引用(卡, S):
    出 = set()
    for i, t, raw in 卡.行:
        頂名 = {n for _, n in 卡.實.get(i, set())}
        if not 頂名 & S:
            continue
        for c, 祖 in _呼們(t):
            if c is t or c.名 in _算 or c.名 == 'equation':
                continue
            if any((a in ('add', 'sub') for a in 祖)) and (not any((a in ('mul', 'div') for a in 祖))):
                出 |= {n for _, n in _名格(c)}
    return 出
_數字 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}

def _位(問, n):
    pat = '\\b' + '\\s+'.join((re.escape(w) + "(?:e?s|'s|’s)?" for w in n.split())) + '\\b'
    m = re.search(pat, 問, re.I)
    return (m.start(), m.end()) if m else None

def _列舉(問, 名們):
    位們 = sorted(((p, n) for n in 名們 if (p := _位(問, n))))
    串, 最好 = ([], [])
    for p, n in 位們:
        if 串 and re.fullmatch('\\s*(?:,|and|, and|,and)\\s*(?:the\\s+|her\\s+|his\\s+)?', 問[串[-1][0][1]:p[0]], re.I):
            串.append((p, n))
        else:
            串 = [(p, n)]
        if len(串) > len(最好):
            最好 = list(串)
    return {n for _, n in 最好} if len(最好) >= 2 else set()

def _連(卡, a, b):
    for _, t, _raw in 卡.行:
        ns = {n for c, _ in _呼們(t) for _, n in _名格(c)}
        if a in ns and b in ns:
            return True
    return False

def _上下位(a, b):
    A, B = (set(a.split()), set(b.split()))
    return A <= B or B <= A
開別名 = '--不要A3三十別名名單' not in _sys.argv
_數詞式 = 'two|three|four|five|six|seven|eight|nine|ten|\\d+'

def _單項行(卡, l):
    行 = set()
    for 葉 in l:
        if 葉.名 and (rs := 卡.名行(葉.名)):
            行 |= rs
        elif 葉.數 is not None and 葉.數 != 1 and ((i := 卡.數行(葉.數)) is not None):
            行.add(i)
    return 行

def _查別名名單(卡, 問, 單):
    謂 = {i: t.名 for i, t, _ in 卡.行}
    項 = []
    for m in re.finditer(f'\\b({_數詞式})\\s+((?:[a-z]+\\s+){{0,2}}[a-z]+s)\\b', 問, re.I):
        N = _數字.get(m.group(1).lower()) or int(m.group(1))
        片 = m.group(0).lower()
        行們 = [i for i, t, raw in 卡.行 if 片 in raw.lower() and any((not isinstance(a, EQ.呼) and _數(a) == N for a in t))]
        if len(行們) == 1:
            項.append((m.start(), m.end(), {行們[0]}, True))
    if not 項:
        return None
    名們 = {n for ns in 卡.組.values() for n in ns if n and len(n) >= 3}
    for n in 名們:
        if (p := _位(問, n)) and (not any((a <= p[0] < b for a, b, _, _ in 項))):
            行 = {i for i, s in 卡.實.items() if any((x == n for _, x in s))}
            if 行:
                項.append((p[0], p[1], 行, False))
    項.sort(key=lambda x: x[0])
    串, 最好 = ([], [])
    for x in 項:
        if 串 and re.fullmatch('\\s*(?:,|and|, and|,and)\\s*(?:the\\s+|her\\s+|his\\s+|their\\s+)?', 問[串[-1][1]:x[0]], re.I):
            串.append(x)
        else:
            串 = [x]
        if len(串) > len(最好):
            最好 = list(串)
    if len(最好) < 2 or not any((x[3] for x in 最好)):
        return None
    點行 = set().union(*(x[2] for x in 最好))
    P = {謂[i] for i in 點行 if i in 謂}
    例外 = _加引用(卡, {n for i in 點行 for _, n in 卡.實.get(i, set())})
    for _, l in 單:
        用 = {i for i in _單項行(卡, l) if 謂.get(i) in P}
        if 用 and (not 用 & 點行):
            外名 = {n for i in 用 for _, n in 卡.實.get(i, set())}
            if 外名 <= 例外:
                continue
            return f'合計名單核對：問句點名 {問[最好[0][0]:最好[-1][1]][:50]}，答案的式有一項用到沒點名的行（{sorted(外名)[:3]}）［讀錯：合計名單外的兄弟］'
    return None
_錢問 = re.compile('\\b(?:cost|costs|spend|spent|pay|paid|revenue|sales|earn|earned|charge|total)\\b', re.I)

def 查名單(lines, r):
    卡 = _卡(lines)
    問 = _主句(_問句(lines))
    if not 問 or not 卡.組:
        return None
    單 = 單項式(r.get('式'), bool(r.get('總額反解')))
    if not 單:
        return None
    問字 = _詞(問)
    S = {n for ns in 卡.組.values() for n in ns if n and len(n) >= 3 and (' and ' not in f' {n} ') and all((w in 問字 for w in n.split()))}
    項實 = [_單項實(卡, l) for _, l in 單]
    列 = _列舉(問, S)
    例外 = _加引用(卡, 列)
    for 鍵, 成員 in 卡.組.items():
        if len(成員) < 2:
            continue
        點 = 成員 & 列
        if not 點 or 點 == 成員 or (len(點) < 2 and (not any((k[:2] == 鍵[:2] and len(v & 列) >= 2 for k, v in 卡.組.items())))):
            continue
        for 實 in 項實:
            用 = {n for k, n in 實 if k == 鍵}
            外們 = {n for n in 用 - 點 if ' and ' not in f' {n} ' and (not any((_上下位(n, s) for s in 點)))}
            if 外們 and (not 用 & 點) and (not 外們 <= 例外):
                外 = sorted(外們)[0]
                return f'合計名單核對：問句點名 {sorted(點)}，答案的式有一項用到 {外}（同組 {鍵[0]}，不在問句裡）［讀錯：合計名單外的兄弟］'
    數品 = None
    if 開數品項 and (not _錢問.search(問)) and (mm := re.search('\\bhow many\\s+', 問, re.I)) and (not any((k[0] in ('price', 'cost', 'pay', 'spend', 'rate') or 'dollar' in n for 實 in 項實 for k, n in 實))):
        數品 = mm.end()
    if 開名單 and len(單) >= 2 and (_錢問.search(問) or 數品 is not None) and (not re.search('\\band\\b|,', 問)):
        for 鍵, 成員 in 卡.組.items():
            點 = 成員 & S
            if len(成員) < 2 or len(點) != 1 or (鍵[0] not in ('price', 'cost') and 鍵[1] == 0):
                continue
            s = next(iter(點))
            if 數品 is not None and ((p := _位(問, s)) is None or p[0] != 數品):
                continue
            用們 = [{n for k, n in 實 if k == 鍵} for 實 in 項實]
            if not any((s in 用 for 用 in 用們)):
                continue
            for (號, _), 用 in zip(單, 用們):
                外們 = {n for n in 用 - 點 if ' and ' not in f' {n} ' and (not _上下位(n, s)) and (not _連(卡, n, s))}
                if 號 > 0 and 外們 and (s not in 用):
                    return f'合計名單核對：問句只問 {s}，答案的和有一項用到 {sorted(外們)[0]}（同組 {鍵[0]}，跟 {s} 沒關係）［讀錯：問品項答成總額］'
    if 開別名 and (因 := _查別名名單(卡, 問, 單)):
        return 因
    m = re.search('\\bthe (two|three|four|five|six|seven|eight|nine|ten|\\d+) ([a-z]+s)\\b', 問, re.I)
    if m:
        N = _數字.get(m.group(1).lower()) or int(m.group(1))
        for 鍵, 成員 in 卡.組.items():
            if len(成員) <= N or 鍵[1] != 0:
                continue
            用 = {n for 實 in 項實 for k, n in 實 if k == 鍵}
            名詞 = Z.單數(m.group(2).lower())
            if any((名詞 in n.split() for n in 成員)):
                用 = {n for n in 用 if 名詞 in n.split()}
            if len(用) > N:
                return f'合計名單核對：問句說 the {m.group(1)} {m.group(2)}，答案的式用到 {len(用)} 個（{sorted(用)}）［讀錯：合計名單外的兄弟］'
    return None
_親 = 'friend|brother|sister|mother|father|mom|dad|son|daughter|cousin|uncle|aunt|neighbou?r|classmate|teammate|coworker|colleague|boss|wife|husband|grandma|grandpa|grandmother|grandfather|partner|roommate|boyfriend|girlfriend|nephew|niece'
_描述 = re.compile("\\b(?:her|his|their|its|[A-Z][a-z]+'s|[A-Z][a-z]+’s)\\s+(?:(?:best|older|younger|little|big|new|old)\\s+)?(" + _親 + ')s?\\b')
開描述 = '--不要A1十八描述主人' not in _sys.argv
_職 = 'teacher|coach|waiter|waitress|clerk|cashier|chef|cook|driver|doctor|nurse|dentist|manager|principal|librarian|janitor|mailman|tutor|instructor|trainer|babysitter|plumber|mechanic|barber|baker|farmer|pilot|guide|referee|lifeguard|landlord|tenant|customer|shopkeeper|salesman|saleswoman|vendor|grandparent|stepmother|stepfather'
_描述二 = re.compile("\\b(?:the|her|his|their|its|[A-Z][a-z]+'s|[A-Z][a-z]+’s)\\s+(?:(?:best|older|younger|little|big|new|old)\\s+)?(" + _親 + '|' + _職 + ')s?\\b')

def _ask主格(ls):
    出 = set()
    for _, t, raw in Z.讀行(list(ls)):
        if t.名 != 'ask':
            continue
        for c, _ in _呼們(t):
            if c.名 in _算 or c.名 in ('ask', 'equation') or len(c) < 1 or isinstance(c[0], EQ.呼):
                continue
            if any((str(a).strip() in ('?', '？') for a in c)):
                出.add(Z.單數(str(c[0]).strip().lower()))
    return 出

def _換人(lines, 詞):
    物們 = set()
    for _, t, raw in Z.讀行(list(lines)):
        if t.名 != 'ask':
            continue
        for c, _ in _呼們(t):
            if c.名 in _算 or len(c) < 2 or isinstance(c[0], EQ.呼) or isinstance(c[1], EQ.呼):
                continue
            if Z.單數(str(c[0]).strip().lower()) == 詞 and any((str(a).strip() in ('?', '？') for a in c)):
                物們.add(_名(c[1]))
    for _, t, raw in _事實行(lines):
        if len(t) < 2 or isinstance(t[0], EQ.呼) or isinstance(t[1], EQ.呼):
            continue
        主 = str(t[0]).strip().lower()
        if _名(t[1]) in 物們 and re.fullmatch('[a-z]{3,}', 主) and (主 != 詞) and re.search('\\b' + 主.capitalize() + '\\b', raw):
            return True
    return False

def 查主人(lines, 帳=None):
    問 = _主句(_問句(lines))
    if not 問:
        return None
    行們 = _事實行(lines)
    m = _描述.search(問)
    if 開描述 and (not m) and (m2 := _描述二.search(問)):
        詞2 = Z.單數(m2.group(1).lower())
        主格 = set().union(*(_ask主格(ls) for ls in ((lines, 帳) if 帳 else (lines,))))
        if (詞2 in 主格 or any((詞2 in x.split() for x in 主格))) and _換人(lines, 詞2):
            m = m2
    if m:
        詞 = Z.單數(m.group(1).lower())
        全 = [raw.lower() for _, t, raw in Z.讀行(list(lines)) if t.名 != 'ask']
        if 開描述:
            問全 = ' '.join(_問句(lines).lower().split())

            def _去問(raw):
                if raw.count('"') < 2:
                    return raw
                頭, 引 = (raw.split('"', 1)[0], raw.split('"', 1)[1].rsplit('"', 1)[0])
                引 = ' '.join(引.split())
                return 頭 if 引 and (引 in 問全 or 問全 in 引) else raw
            全 = [_去問(raw) for raw in 全]
        if not any((詞 in raw for raw in 全)):
            return f'主人有量核對：問句問「{m.group(0)}」，卡上沒有任何一行提到 {詞}［缺資訊：描述式主人沒有量］'
    主們 = set()
    for ls in (帳, lines) if 帳 else (lines,):
        for i, t, raw in Z.讀行(list(ls)):
            if t.名 != 'ask':
                continue
            for c, _ in _呼們(t):
                if c.名 in _算 or c.名 in ('ask', 'equation') or len(c) < 2 or isinstance(c[0], EQ.呼):
                    continue
                if any((str(a).strip() in ('?', '？') for a in c)):
                    主們.add(str(c[0]).strip().lower())
    for 主 in 主們:
        if not re.fullmatch('[a-z]{3,}', 主) or not re.search('(?<=[a-z,] )' + 主.capitalize() + '\\b', 問):
            continue
        有 = [(t, raw) for _, t, raw in 行們 if 主 in _詞(raw.split('"')[0]) or 主.capitalize() in raw]
        if not 有:
            continue

        def 帶數(t):
            return any((not isinstance(a, EQ.呼) and _數(a) is not None for c, _ in _呼們(t) for a in c))
        關係 = all((re.search('\\b(?:person|name|' + _親 + ')s?\\b', raw.split('"')[0].lower()) for t, raw in 有))
        if 關係 and (not any((帶數(t) for t, _ in 有))):
            return f'主人有量核對：所求問 {主.capitalize()}，卡上提到他的行都沒有數量（{有[0][1].split(chr(34))[0][:40]}）［缺資訊：主人沒有量］'
    return None
_比 = '(?:more|fewer|less|greater|longer|shorter|older|younger|bigger|larger|smaller|heavier|lighter|taller|farther|further|higher|lower|faster|slower|cheaper)'
_差句 = re.compile('\\bhow (?:many|much)\\b[^?]*?\\b' + _比 + '\\b[^?]*?\\bthan\\b', re.I)

def 查問差(lines, r, 帳=None):
    if not 帳:
        return None
    問 = _主句(_問句(lines))
    if not 問 or not _差句.search(問):
        return None
    asks = [(t, raw) for _, t, raw in Z.讀行(list(帳)) if t.名 == 'ask']
    if len(asks) != 1:
        return None
    t, raw = asks[0]
    結構 = raw.split('"')[0].lower()
    if re.search('\\b(sub|diff|differ|difference|more|less|fewer|compare)\\b', 結構):
        return None
    if len(t) != 1 or not isinstance(t[0], EQ.呼) or t[0].名 in _算:
        return None
    if not _是前綴(r.get('式')):
        q = t[0]
        if isinstance(q[0], EQ.呼) or str(q[0]).strip().lower() in _非名 or str(q[0]).strip() in ('所求',):
            return None
        前 = re.split('\\bthan\\b', 問, maxsplit=1, flags=re.I)[0]
        m = re.search('\\b' + _比 + '\\s+([a-z]+)', 前, re.I)
        前字 = _詞(前[m.end():]) if m else set()
        前字 -= {Z.單數(m.group(1).lower())} if m else set()
        前字 = {w for w in 前字 if len(w) >= 4 and w not in ('does', 'have', 'there', 'will', 'would', 'could')}
        ask字 = {w for _, n in _名格(q) for w in n.split()}
        if not 前字 & ask字:
            return None
    return f'問差所求核對：問句問比較差（{_差句.search(問).group(0)[:40]}），帳欄 ask 是單一量（{結構[:50]}），答案是那個量本身［讀錯：問差答成其中一邊］'

def _記(名, 值, 因):
    from 分層 import 守門只報告 as _只報
    return _只報.放(名, 值, 因)

def 守結果(帳, lines, r):
    if not isinstance(r, dict) or r.get('status') != 'ok' or (not lines):
        return r
    lines = list(map(str, lines))
    帳 = list(map(str, 帳)) if 帳 else None
    from 分層 import 守門只報告 as _只報
    報 = []
    for 開, 名, f in ((開主人, '主人有量', lambda: 查主人(lines, 帳)), (開名單, '合計名單', lambda: 查名單(lines, r)), (開問差, '問差所求', lambda: 查問差(lines, r, 帳))):
        if not 開:
            continue
        try:
            因 = f()
        except Exception:
            因 = None
        if 因 is not None:
            if not _記(名, r.get('value'), 因):
                return {'status': '拒', 'reason': 因, '被擋值': r.get('value')}
            報.append(_只報.一筆(名, r.get('value'), 因))
    return _只報.附(r, 報)
