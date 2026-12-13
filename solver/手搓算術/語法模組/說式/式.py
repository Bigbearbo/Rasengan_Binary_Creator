# -*- coding: utf-8 -*-
import os
import re
import subprocess
import sys
from fractions import Fraction as F
詞層 = '__internal__/詞層'
if 詞層 not in sys.path:
    sys.path.insert(0, 詞層)
_MINGW = '__internal__/bin'
if os.path.isdir(_MINGW) and _MINGW.lower() not in os.environ.get('PATH', '').lower():
    os.environ['PATH'] = _MINGW + os.pathsep + os.environ.get('PATH', '')
import 詞表 as W
import 參考
EXE = os.path.join(詞層, 'word_run.exe')
二元詞 = {'加': '式加', '減': '式減', '乘': '式乘', '除': '式除'}
一元詞 = {'四捨五入': '式四捨五入', '捨去': '式捨去', '進位': '式進位'}

class 解析不了(Exception):
    pass

class 沒有詞(解析不了):
    pass

def 展開表():
    return W.展開表()
交值號 = W.詞號['交值']

def 編(樹):
    程式, 格, 常, 說 = ([], [], [], [])
    空 = []
    常號 = {}

    def 新格():
        if 空:
            return 空.pop()
        格.append(f'暫存{len(格)}')
        return len(格) - 1

    def k(v):
        if v not in 常號:
            常.append(v)
            常號[v] = len(常) - 1
        return 常號[v]

    def 走(n):
        op = n[0]
        if op == '數':
            c = 新格()
            程式.append([W.詞號['式常'], c, k(F(n[1]))])
            說.append(f"式常（{n[1]}{('，' + 出處字(n[2]) if n[2] else '')}）")
            return c
        if op == '數名':
            c = 新格()
            程式.append([W.詞號['式常'], c, k(F(0))])
            for 名 in n[1]:
                格.append(f'名:{名}')
                程式.append([W.詞號['數名'], c, len(格) - 1, k(F(1))])
            說.append(f"數名（{', '.join(n[1])}，{出處字(n[2])}）")
            return c
        if op == '負':
            零 = 新格()
            程式.append([W.詞號['式常'], 零, k(F(0))])
            x = 走(n[1])
            程式.append([W.詞號['式減'], 零, 零, x])
            空.append(x)
            return 零
        if op in 一元詞:
            if len(n) != 2:
                raise 解析不了(f'{op} 要一個參數')
            x = 走(n[1])
            程式.append([W.詞號[一元詞[op]], x, x])
            return x
        if op in 二元詞:
            if len(n) < 3:
                raise 解析不了(f'{op} 參數不夠')
            左 = 走(n[1])
            for kid in n[2:]:
                右 = 走(kid)
                程式.append([W.詞號[二元詞[op]], 左, 左, 右])
                空.append(右)
            return 左
        raise 沒有詞(f'詞表沒有 {op}')
    c = 走(樹)
    程式.append([交值號, c])
    return {'程式': 程式, '格': 格, '常數': 常, '說': 說}

def 出處字(o):
    if isinstance(o, dict):
        if '行' in o:
            return f"卡第{o['行']}行 {o.get('格', '')}".strip()
        if '常' in o:
            return f"常數：{o['常']}"
    return str(o)

def 包(編果):
    表 = 展開表()
    L = [f'WORDS {len(表)}']
    for w in 表:
        L.append(f"{w['槽數']} {len(w['步'])} " + ' '.join((f'{len(s)} ' + ' '.join(map(str, s)) for s in w['步'])))
    L.append(f"CELLS {len(編果['格'])}")
    L.append(f"CONSTS {len(編果['常數'])} " + ' '.join((f'{v.numerator}/{v.denominator}' for v in 編果['常數'])))
    flat = []
    for ins in 編果['程式']:
        flat += [len(ins)] + ins
    if any((v >= 64 or v < 0 for v in flat)):
        return None
    L.append(f'PROG {len(flat)} ' + ' '.join(map(str, flat)))
    return '\n'.join(L) + '\n'

def 跑(樹, 只參考=False):
    e = 編(樹)
    p = None if 只參考 else 包(e)
    if p is not None and os.path.exists(EXE):
        out = subprocess.run([EXE], input=p, capture_output=True, text=True, encoding='utf-8').stdout.strip()
        m = re.match('(ANS|REFUSE) (.+?) STEPS (\\d+)', out)
        if m:
            return {'判': m.group(1), '值': m.group(2), '步': int(m.group(3)), 'VM': 'exe', '程式': e}
        return {'判': 'ERR', '值': out[:80], '步': None, 'VM': 'exe', '程式': e}
    r = 參考.跑(e, 表=展開表())
    return {'判': r['判'], '值': r['值'], '步': r['步'], 'VM': '參考', '程式': e}

def 值(樹, **kw):
    r = 跑(樹, **kw)
    if r['判'] != 'ANS':
        raise VM拒(r['值'])
    return F(r['值'])

class VM拒(Exception):
    pass
_記號 = re.compile('\\s*(?:(?P<數>(?<![\\d.])\\d+/\\d+(?![\\d.])|\\d{1,3}(?:,\\d{3})+(?:\\.\\d+)?|\\d+\\.\\d+|\\d+|\\.\\d+)(?P<百>%?)|(?P<符>//|[-+−＋×*÷/()（）,，⌊⌋⌈⌉])|(?P<名>[A-Za-z_\\u4e00-\\u9fff][A-Za-z_0-9\\u4e00-\\u9fff]*))')
_函 = {'add': '加', 'sub': '減', 'mul': '乘', 'div': '除', 'neg': '負', 'round': '四捨五入', '四捨五入': '四捨五入', 'floor': '捨去', '無條件捨去': '捨去', 'ceil': '進位', '無條件進位': '進位'}
_沒詞函 = {'abs', 'mod', 'max', 'min', 'sqrt', 'pow', '取餘', '整除'}

def 記號們(s):
    out, i = ([], 0)
    s = str(s)
    while i < len(s):
        if s[i].isspace():
            i += 1
            continue
        m = _記號.match(s, i)
        if not m or m.end() == i:
            raise 解析不了(f'不認得的字元「{s[i]}」')
        if m.group('數'):
            out.append(('數', F(m.group('數').replace(',', '')) / (100 if m.group('百') else 1)))
        elif m.group('符'):
            c = m.group('符')
            out.append(('符', {'（': '(', '）': ')', '，': ',', '−': '-', '＋': '+', '*': '×'}.get(c, c)))
        else:
            out.append(('名', m.group('名')))
        i = m.end()
    return out
_波蘭 = {'加': ('加', 2), '減': ('減', 2), '乘': ('乘', 2), '除': ('除', 2), '負號': ('負', 1)}
_事實 = re.compile('\\b[a-z_]+\\(([^()]*)\\)')

def _事實行化數(s):

    def 換(m):
        項 = [x.strip() for x in m.group(1).split(',')]
        數 = [x for x in 項 if re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', x)]
        if len(數) == 1 and (not any(('?' in x for x in 項))):
            return 數[0]
        return m.group(0)
    prev = None
    while prev != s:
        prev, s = (s, _事實.sub(換, s))
    return s

def _讀波蘭(t):
    位 = [0]

    def 走():
        if 位[0] >= len(t):
            raise 解析不了('前綴式不完整')
        種, v = t[位[0]]
        位[0] += 1
        if 種 == '數':
            return ('數', v, None)
        op, n = _波蘭[v]
        return (op,) + tuple((走() for _ in range(n)))
    n = 走()
    if 位[0] != len(t):
        raise 解析不了('前綴式後面還有東西')
    return n

def 讀式(s):
    s = _事實行化數(str(s))
    t = 記號們(s)
    if not t:
        raise 解析不了('空的')
    if all((x[0] == '數' or (x[0] == '名' and x[1] in _波蘭) for x in t)):
        return _讀波蘭(t)
    位 = [0]

    def 看():
        return t[位[0]] if 位[0] < len(t) else (None, None)

    def 吃(種=None, 值=None):
        x = 看()
        if x[0] is None or (種 and x[0] != 種) or (值 and x[1] != 值):
            raise 解析不了(f'要 {值 or 種}，看到 {x[1]}')
        位[0] += 1
        return x

    def 式():
        n = 項()
        while 看() in (('符', '+'), ('符', '-')):
            op = '加' if 吃()[1] == '+' else '減'
            n = (op, n, 項())
        return n

    def 項():
        n = 一元()
        while 看()[0] in ('符', '名') and 看()[1] in ('×', '÷', '/', '//', 'mod'):
            o = 吃()[1]
            if o in ('//', 'mod'):
                raise 沒有詞(f'詞表沒有 {o}')
            n = ('乘' if o == '×' else '除', n, 一元())
        return n

    def 一元():
        if 看() == ('符', '-'):
            吃()
            x = 一元()
            return ('數', -x[1], None) if x[0] == '數' else ('負', x)
        if 看() == ('符', '+'):
            吃()
            return 一元()
        return 原子()

    def 原子():
        種, v = 看()
        if 種 == '數':
            吃()
            return ('數', v, None)
        if 種 == '符' and v == '(':
            吃()
            n = 式()
            吃('符', ')')
            return n
        if 種 == '符' and v in ('⌊', '⌈'):
            吃()
            n = 式()
            吃('符', '⌋' if v == '⌊' else '⌉')
            return ('捨去' if v == '⌊' else '進位', n)
        if 種 == '名':
            吃()
            if v in _沒詞函:
                raise 沒有詞(f'詞表沒有 {v}')
            if v not in _函:
                raise 解析不了(f'不是運算：{v}')
            op = _函[v]
            if 看() == ('符', '('):
                吃()
                args = [式()]
                while 看() == ('符', ','):
                    吃()
                    args.append(式())
                吃('符', ')')
            elif op in 一元詞:
                args = [式()]
            else:
                raise 解析不了(f'{v} 後面沒有括號')
            if op in ('負',) + tuple(一元詞):
                if len(args) != 1:
                    raise 解析不了(f'{v} 要一個參數')
                return (op, args[0])
            if len(args) == 1 and op in ('加', '乘'):
                return args[0]
            if len(args) < 2:
                raise 解析不了(f'{v} 參數不夠')
            return (op,) + tuple(args)
        raise 解析不了(f'看到 {v}')
    n = 式()
    if 位[0] != len(t):
        raise 解析不了(f'後面還有東西：{t[位[0]][1]}')
    return n

def 樹字(n):
    if n[0] == '數':
        return 出處葉字(n)
    if n[0] == '數名':
        return f"數名({', '.join(n[1])})"
    return f'{n[0]}(' + ', '.join((樹字(x) for x in n[1:])) + ')'

def 出處葉字(n):
    o = n[2]
    v = n[1]
    s = str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'
    if isinstance(o, dict) and '格' in o:
        return f"格({o['格']})"
    if isinstance(o, dict) and '常' in o:
        return f"常({s}, {o['常']})"
    return s
