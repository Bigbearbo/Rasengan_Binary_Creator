# -*- coding: utf-8 -*-
import itertools
import re
import sys
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
_代號 = re.compile('(人物|物品|容器|動物|地點)([A-Z])')
_代數 = re.compile('代數([A-Za-z]\\d?)')
_字 = {'人物': (['Tom', 'Mia', 'Leo', 'Sue'], ['Ben', 'Ann', 'Sam', 'Nora']), '物品': (['pen', 'book', 'cup'], ['sticker', 'card', 'hat']), '容器': (['box', 'bag'], ['basket', 'jar']), '動物': (['cat', 'dog'], ['horse', 'cow']), '地點': (['garden', 'park'], ['yard', 'field'])}
_替身 = ((97, 13, 19, 23, 29), (79, 11, 17, 31, 37), (13, 97, 19, 23, 29), (11, 79, 17, 31, 37), (29, 19, 13, 23, 97), (37, 17, 11, 31, 79))
_時刻 = {23: ((13, 19), (7, 17)), 11: ((5, 11), (3, 7))}
_數 = re.compile('(?<![\\w.,/:$])\\$?(\\d+)(?![\\w/:%]|[.,]\\d| percent)')
數字 = _數

class 沒辦法(Exception):
    pass

class 跟著算:
    算 = {'__add__': '+', '__radd__': '+', '__sub__': '-', '__rsub__': '-', '__mul__': '*', '__rmul__': '*', '__truediv__': '/', '__rtruediv__': '/', '__floordiv__': '//', '__mod__': '%', '__ceil__': '上', '__floor__': '下'}

    def __init__(self, 值: dict, 題: str=''):
        self.記 = {F(x): 名 for 名, x in 值.items()} | {F(-x): ('-', (F(0), False), (F(x), True)) for x in 值.values()}
        self.寫的 = {F(x) for x in re.findall('\\d+', 題)} | {F(0), F(1)}

    def __enter__(self):
        self.原 = {k: getattr(F, k) for k in self.算}
        for k, 原 in self.原.items():
            setattr(F, k, self._包(k, 原))
        return self

    def __exit__(self, *_):
        for k, 原 in self.原.items():
            setattr(F, k, 原)

    def _包(self, k: str, 原):
        記 = self.記

        def 做(a, *b):
            c = 原(a, *b)
            號 = '/' if k == '__floordiv__' and c is not NotImplemented and (c * b[0] == a) else self.算[k]
            if c is not NotImplemented and (a in 記 or (b and isinstance(b[0], (int, F)) and (b[0] in 記))) and (c not in 記) and (c not in self.寫的):
                對 = (a, *b)[::-1] if k.startswith('__r') else (a, *b)
                記[c if isinstance(c, F) else F(c)] = (號, *((F(n), F(n) in 記) for n in 對))
            return c
        return 做

    def _固定(self, n):
        import sympy
        大 = next((x for x, 來 in self.記.items() if isinstance(來, str) and x >= 1000 and n and (n not in self.寫的) and ((n / x).denominator == 1)), None)
        return sympy.Rational(n.numerator, n.denominator) if 大 is None else sympy.Symbol(self.記[大], positive=True) * int(n / 大)

    def 式(self, v):
        import sympy
        來 = self.記.get(v)
        if 來 is None:
            return None
        if isinstance(來, str):
            return sympy.Symbol(來, positive=True)
        x, *y = [self.式(n) if 記過 else self._固定(n) for n, 記過 in 來[1:]]
        return {'+': lambda: x + y[0], '-': lambda: x - y[0], '*': lambda: x * y[0], '/': lambda: x / y[0], '//': lambda: sympy.floor(x / y[0]), '%': lambda: sympy.Mod(x, y[0]), '上': lambda: sympy.ceiling(x), '下': lambda: sympy.floor(x)}[來[0]]()

def 換成代數(題: str) -> str:
    if _代數.search(題):
        return 題
    字 = iter('abcdefghjk')
    try:
        return _數.sub(lambda m: m[0].replace(m[1], f'代數{next(字)}'), 題)
    except StopIteration:
        raise 沒辦法('超過十個數') from None

def _放替身(題: str, 值: dict, 哪組: int) -> str:
    import 詞形通用
    用 = {}

    def 換字(m):
        字 = 哪個字(m)
        return 字[0].upper() + 字[1:] if re.search('(?:^|[.?!] )$', 題[:m.start()]) else 字

    def 哪個字(m):
        名 = 用.setdefault(m[0], next((w for w in _字[m[1]][哪組] if w not in 用.values())))
        if m[1] == '人物':
            return 名
        前 = re.search('([A-Za-z]+) $', 題[:m.start()])
        return 名 if 前 and 前[1].lower() in ('a', 'an', 'each', 'every', 'one', 'per') else 詞形通用.生(名, 'n', '複') or 名 + 's'
    return _代數.sub(lambda m: str(值[m[0]]), _代號.sub(換字, 題))

def _方程(表: str) -> tuple:
    import 因果模擬
    import 通用求解
    收, 原 = ([], 通用求解.核對)
    通用求解.核對 = lambda 方, 目, *a, **k: (收.append((方, 目)), 原(方, 目, *a, **k))[1]
    try:
        果 = 因果模擬.模擬('\n'.join((x for x in 表.split('\n') if re.match('名 |量 |t\\d+(?:\\.\\d+)? |問 ', x))))
    except 因果模擬.拒 as e:
        raise 沒辦法(f'事實表不能重算：{e}') from None
    finally:
        通用求解.核對 = 原
    if not 收:
        raise 沒辦法('事實表沒有方程')
    return (*收[-1], 果)

def _認(v, 值: dict, 跟: 跟著算=None):
    import sympy
    v = F(v)
    for 名, x in 值.items():
        if v == x:
            return (sympy.Symbol(名, positive=True), 0)
    if 跟 and (式 := 跟.式(v)) is not None and 式.free_symbols:
        return (式, 1)
    式, 餘, 有 = (sympy.Integer(1), v, 0)
    for 名, x in 值.items():
        if x < 12:
            continue
        while 餘.numerator % x == 0 and 餘:
            餘, 式, 有 = (餘 / x, 式 * sympy.Symbol(名, positive=True), 2)
        while 餘.denominator % x == 0:
            餘, 式, 有 = (餘 * x, 式 / sympy.Symbol(名, positive=True), 2)
    return (式 * sympy.Rational(餘.numerator, 餘.denominator), 有)

def _解(表: str, 值: dict, 跟: 跟著算=None) -> tuple:
    import sympy
    方們, 目, _ = _方程(表)
    符, 先算 = ({}, [])

    def 轉(n):
        if n[0] == '數':
            式, 有 = _認(n[1], 值, 跟)
            先算.append(有)
            return 式
        if n[0] == '變':
            return 符.setdefault(n[1], sympy.Symbol(f'v{len(符)}'))
        if n[0] == '負':
            return -轉(n[1])
        if n[0] == '/' and n[1][0] == n[2][0] == '數':
            return 轉(('數', F(n[1][1]) / F(n[2][1])))
        a, b = (轉(n[1]), 轉(n[2]))
        return {'+': a + b, '-': a - b, '*': a * b}[n[0]] if n[0] != '/' else a / b
    式們 = [sympy.numer(sympy.together(轉(x))) for x in 方們]
    目 = 轉(目)
    式們 = [e for e in 式們 if e != 0]
    if any((not e.free_symbols & set(符.values()) for e in 式們)):
        raise 沒辦法('題目給的數互相綁住，不能隨便換')
    解們 = sympy.solve(式們, list(符.values()), dict=True) if 式們 else [{}]
    if len(解們) != 1:
        raise 沒辦法('解不只一個' if 解們 else '解不出來')
    答 = sympy.simplify(目.subs(解們[0]))
    if 答.free_symbols & set(符.values()):
        raise 沒辦法('還缺數')
    格們 = [(名, sympy.simplify(解們[0].get(s, s))) for 名, s in 符.items()]
    return (答, [(名, e) for 名, e in 格們 if not e.free_symbols & set(符.values())], max(先算, default=0))

def _表樣(表: str, 值: dict, 跟: 跟著算) -> str:
    出 = []
    for 行 in 表.split('\n'):
        if re.match('t\\d+ |問 |量 ', 行):
            出.append(re.sub('(?<![\\w@])\\d+(?:/\\d+)?', lambda m: str(_認(m[0], 值, 跟)[0]), 行))
    return '\n'.join(出)

def _讀一次(代題: str, 名們: list, 哪組: int) -> tuple:
    import 指揮
    鐘 = [n for n in 名們 if 幾點(代題, n)]
    別, 最後 = ([n for n in 名們 if n not in 鐘], '')

    def 排法():
        for 組 in _替身[哪組::2]:
            n = len(別)
            for 排 in [組[:n], (組[0] * 組[1], *組[1:n]), (組[0] * 組[1], *組[n - 1:0:-1]), (組[-1], 組[-1] * 組[0], *組[1:n - 1])] if n > 1 else [組[:n], (組[1] * 12,)] if n else [()]:
                yield {**dict(zip(別, 排)), **dict(zip(鐘, _時刻[幾點(代題, 鐘[0])][哪組] if 鐘 else ()))}
    待, 倍過 = (list(排法()), False)
    while 待:
        值 = 待.pop(0)
        題 = _放替身(代題, 值, 哪組)
        with 跟著算(值, 題) as 跟:
            r = 指揮.解一題(題)
        if r.get('判') == '答':
            return (值, r, 題, 跟)
        最後 = str(r.get('因') or '')
        if not 倍過 and (m := re.search('解出 \\d+/(\\d+) 不是整數', 最後)):
            倍過 = True
            待 = [{**值, n: 值[n] * int(m[1])} for n in 別] + 待
    raise 沒辦法('讀不懂：' + 最後[:80])

def 幾點(代題: str, 名: str) -> int:
    return 23 if re.search(re.escape(名) + ':\\d\\d(?! ?[ap]\\.?m)', 代題) else 11 if re.search(re.escape(名) + "(?::\\d\\d)? ?(?:[ap]\\.?m\\b|o'clock)", 代題) else 0

def _湊(v, 值: dict) -> set:
    import sympy
    x = {n: sympy.Symbol(n, positive=True) for n in 值}
    return {sympy.ceiling(x[a] / x[b]) for a, b in itertools.permutations(值, 2) if v == -(-值[a] // 值[b])} | {倍 * sum((c * sympy.Symbol(n, positive=True) for c, n in zip(乘, 值)), sympy.Integer(加)) for 倍 in (1, 60) for 乘 in itertools.product((-1, 0, 1), repeat=len(值)) for 加 in (-1, 0, 1) if any(乘) and sum((c * x for c, x in zip(乘, 值.values()))) * 倍 + 加 * 倍 == v}

def 答(題: str) -> dict:
    import sympy
    try:
        代題 = 換成代數(題)
        名們 = list(dict.fromkeys((m[0] for m in _代數.finditer(代題))))
        if not 1 <= len(名們) <= 5:
            raise 沒辦法('沒有數字可以換' if not 名們 else '代數超過五個，替身不夠')
        兩次 = []
        for 哪組 in (0, 1):
            值, r, 換, 跟 = _讀一次(代題, 名們, 哪組)
            表 = str(r.get('表') or '')
            上整 = re.search('(?m)^問 上整 (.+)$', 表)
            try:
                式, 格們, 先算 = _解(re.sub('(?m)^問 上整 ', '問 ', 表), 值, 跟)
                if not 上整 and 式.subs({sympy.Symbol(k, positive=True): v for k, v in 值.items()}) != sympy.Rational(str(r.get('答')).split()[0].replace(',', '')):
                    raise 沒辦法('表算到一半，後面還有一步')
            except 沒辦法 as e:
                v = F(str(r.get('答')).split()[0].replace(',', ''))
                式, 先算 = _認(v, 值, 跟)
                格們 = []
                if not 先算 and (not 式.free_symbols):
                    式, 先算 = (_湊(v, 值), 2)
                    if not 式:
                        raise e
                先算 = max(先算, 1)
            if 上整:
                式 = sympy.ceiling(式)
            if not isinstance(式, set) and (not 式.free_symbols) and (not (式 := _湊(F(str(r.get('答')).split()[0].replace(',', '')), 值))):
                raise 沒辦法('答案裡看不到代數：數字在寫進表之前就算掉了')
            兩次.append((值, r, 換, 式, 格們, 先算, _表樣(表, 值, 跟)))
        if any((isinstance(x[3], set) for x in 兩次)):
            同 = set.intersection(*(x[3] if isinstance(x[3], set) else {x[3]} for x in 兩次))
            if len(同) != 1:
                raise 沒辦法('答案裡看不到代數：數字在寫進表之前就算掉了')
            兩次 = [(*x[:3], next(iter(同)), x[4], 2, x[6]) for x in 兩次]
        一, 二 = 兩次
        if sympy.simplify(一[3] - 二[3]) != 0:
            raise 沒辦法(f'換一組數字算式就變了：{一[3]}、{二[3]}')
        for 值, r, 換, 式, *_ in 兩次:
            代 = 式.subs({sympy.Symbol(k, positive=True): v for k, v in 值.items()})
            if str(代) != str(r.get('答')):
                raise 沒辦法(f"算式代回去是 {代}，程式答 {r.get('答')}")
    except 沒辦法 as e:
        return {'式': None, '因': str(e), '代題': 題 if '代題' not in locals() else 代題}
    條, 定點 = ([], '1000' not in 一[2] and '比較(1000, ' in str(一[1].get('表')))
    for 名, e in [*一[4], ('答案', 一[3])]:
        e = sympy.expand(e) if not e.has(sympy.ceiling) else e
        if 定點 and abs(e.as_coeff_Add()[0]) == 1000:
            continue
        if e.free_symbols and e.is_nonnegative is not True and (not any((sympy.simplify(e - x) == 0 for x, _ in 條))):
            條.append((e, 名))
    分母 = [e for e in [一[3], *(x for _, x in 一[4])] if not e.has(sympy.ceiling) and sympy.denom(sympy.together(e)) != 1]
    代 = lambda e, 值: e.subs({sympy.Symbol(k, positive=True): v for k, v in 值.items()})
    分母 = [e for e in 分母 if all((代(e, x[0]).is_integer for x in 兩次))]
    return {'式': 一[3], '代數': {n: {23: '0 到 23 的整數', 11: '1 到 11 的整數', 0: '正整數'}[幾點(代題, n)] for n in 名們}, '條件': [f'{e} >= 0' for e, _ in 條] + [f'{x} 是整數' for x in dict.fromkeys(分母)], '證': ('', '跟著算', '反推')[max(一[5], 二[5])] if 一[5] or 二[5] else '證明' if 一[6] == 二[6] else '兩次讀法不同', '因': '', '代題': 代題, '題': (一[2], 二[2])}

def _一組(名們: list, 原: list, 大: int, 質們=(13, 17, 23, 29, 37)) -> dict:
    小 = dict(zip(sorted(set(原)), 質們))
    底 = [小[x] for x in set(原) if x != 大] or [質們[0]]
    夠 = 12 * sum(底)
    for x in 底:
        夠 *= x
    值 = {n: 夠 if x == 大 else 小[x] for n, x in zip(名們, 原)}
    for n in 名們:
        while sum((v == 值[n] for v in 值.values())) > 1:
            值[n] += 24
    return 值

def _再驗(題: str, 新答, 式, 原: dict) -> bool:
    import sympy
    值 = _一組(list(原), list(原.values()), max(原.values()), (19, 31, 41, 43, 47))
    r = 新答(_放替身(換成代數(題), 值, 0))
    答 = str(r.get('答')).split()[0].replace(',', '') if r.get('判') == '答' else ''
    return bool(re.fullmatch('-?\\d+(?:/\\d+|\\.\\d+)?', 答)) and sympy.Rational(答) == 式.subs({sympy.Symbol(k, positive=True): x for k, x in 值.items()})

def 讀懂的算式(題: str, 新答) -> tuple:
    import sympy
    try:
        代題 = 換成代數(題)
    except 沒辦法:
        return (None, {})
    名們, 原 = (list(dict.fromkeys((m[0] for m in _代數.finditer(代題)))), [int(m[1]) for m in _數.finditer(題)])
    if 代題 == 題 or len(名們) != len(原) or (not 2 <= len(原) <= 5) or (max(原) < 2):
        return (None, {})
    if '沒讀懂' in str(新答(題).get('因')):
        return (None, {})
    for 大 in sorted(set(原), reverse=True):
        值 = _一組(名們, 原, 大)
        with 跟著算(值, _放替身(代題, 值, 0)) as 跟:
            r = 新答(_放替身(代題, 值, 0))
        if r.get('判') != '答':
            continue
        v = F(str(r['答']).split()[0].replace(',', '')) if re.fullmatch('-?[\\d,]+(?:/\\d+|\\.\\d+)?', str(r['答']).split()[0]) else None
        表 = '\n'.join([*map(str, r.get('行們') or []), str(r.get('表') or '')])
        for 找 in (lambda: _解(表, 值, 跟)[::2], lambda: _認(v, 值, 跟)):
            try:
                式, 級 = 找()
            except Exception:
                continue
            if 級 < 2 and 式.free_symbols and (式.subs({sympy.Symbol(k, positive=True): x for k, x in 值.items()}) == sympy.Rational(v.numerator, v.denominator)):
                return (式, dict(zip(名們, 原)))
    return (None, {})

def 核(題: str, r: dict, 新答) -> str:
    import sympy
    式, 原 = 讀懂的算式(題, 新答)
    if 式 is None:
        return ''
    代 = 式.subs({sympy.Symbol(k, positive=True): x for k, x in 原.items()})
    現 = re.fullmatch('-?\\d+(?:\\/\\d+|\\.\\d+)?', str(r.get('答')).split()[0].replace(',', '')) if r.get('答') is not None else None
    if not 代.is_Rational or (代 >= 0 and (代.is_integer or (現 and abs(sympy.Rational(現[0]) - 代) < 1))) or (代 < 0 and 現 and (sympy.Rational(現[0]) == -代)) or (not _再驗(題, 新答, 式, 原)):
        return ''
    寫 = str(式)
    for k, x in 原.items():
        寫 = 寫.replace(k, str(x))
    return f"照讀懂的算式是 {寫}，{('變成負的' if 代 < 0 else '不是整數')}"

def 隨機驗(r: dict, 幾題: int, 種子: int=0) -> tuple:
    import random
    from collections import Counter
    import sympy
    import 指揮
    鐘 = any((幾點(r['代題'], n) for n in r['代數']))
    骰, 算, 壞們, 試 = (random.Random(種子), Counter(), [], 0)
    符 = {n: sympy.Symbol(n, positive=True) for n in r['代數']}
    條 = [(sympy.sympify(re.sub(' >= 0$| 是整數$', '', c), locals=符), c.endswith('整數')) for c in r['條件']]
    while (算['合'] < 幾題 or (條 and 算['不合'] < 3)) and (試 := (試 + 1)) < 4000:
        值 = {n: 骰.randint(*map(int, re.findall('\\d+', t))) if t != '正整數' else 骰.choice([骰.randint(2, 30), 骰.randint(2, 400), 12 * 骰.randint(1, 30)]) for n, t in r['代數'].items()}
        代 = {符[n]: v for n, v in 值.items()}
        合 = all((c.subs(代).is_integer if 整 else c.subs(代) >= 0 for c, 整 in 條))
        if 算['合' if 合 else '不合'] >= (幾題 if 合 else 3):
            continue
        算['合' if 合 else '不合'] += 1
        果 = 指揮.解一題(_放替身(r['代題'], 值, 試 % 2))
        得, 該 = (果.get('答') if 果.get('判') == '答' else None, r['式'].subs(代))
        類 = ('合條件，不答' if 得 is None else '對' if F(re.sub('[,$]', '', str(得).split()[0])) == F(str(該)) else '合條件，答錯') if 合 else '不合條件，沒答' if 得 is None else '對' if 鐘 and F(str(得).split()[0]) - F(str(該)) in (720, 1440, 12, 24) else '不合條件，卻答'
        算[類] += 1
        if 類 not in ('對', '不合條件，沒答'):
            壞們.append((類, 值, 得, str(該), str(果.get('因'))[:60]))
    return (算, 壞們)
if __name__ == '__main__':
    for q in sys.argv[1:]:
        r = 答(q)
        print(r['代題'])
        if r['式'] is None:
            print('  換不成：', r['因'])
            continue
        print('  答 ＝', r['式'], '｜', '、'.join((f'{t}{n}' for n, t in r['代數'].items())), '｜', '；'.join(r['條件']) or '沒有別的條件', '｜', r['證'])
