# -*- coding: utf-8 -*-
import re
from fractions import Fraction
import 數詞 as N
import 概念詞 as K
from functools import lru_cache
_字 = {**N.個, **N.十}
_位 = '|'.join((k for k, v in N.個.items() if v < 10))
_詞 = '|'.join(_字)
_整 = f'(?:{_詞})(?:[ -](?:{_位}))?(?:\\s+hundred(?:\\s+(?:and\\s+)?(?:{_詞})(?:[ -](?:{_位}))?)?)?'
_點 = f'point\\s+(?:{_位})(?:\\s+(?:{_位}))*'
_部分 = re.compile('^\\s*(?:of\\b|off\\b|discount\\b|decrease\\b|reduction\\b|(?:are|is|were|was)\\b)', re.I)
_減 = re.compile('\\b(?:decreas(?:e[ds]?|ing)|reduc(?:e[ds]?|ing)|fell|drop(?:s|ped)?|spent|spends?|lost|loses?|gave away|gives? away|discount(?:ed)?|down)(?:\\s+by)?\\s*$', re.I)

@lru_cache(maxsize=1)
def _數量式(版):
    分數詞 = set(K.說法('吸附·分數詞'))
    半 = '|'.join((re.escape(w) for w, v in K.值表('吸附·倍字', '倍').items() if w and w in 分數詞 and (v == Fraction(1, 2)))) or '(?!)'
    _量 = re.compile(f'(?<![\\w./,+-])(?=[\\w.−-])(?P<負>[-−]\\s*|minus\\s+|negative\\s+)?(?P<整>{_整}|\\d{{1,3}}(?:,\\d{{3}})+|\\d+|(?=\\.\\d|point\\s))(?P<點>\\s+{_點}|(?<!\\w){_點}|\\.\\d+|(?P<加半>[ -]and[ -]a[ -](?:{半})\\b)|[ \\t]+(?P<分子>\\d+)/(?P<分母>\\d+)(?![./]\\d))?(?P<百分>\\s*(?:[%％]|percent\\b))?(?!\\w)', re.I)
    return _量

def _小整(s):
    if s in _字:
        return _字[s]
    a, *b = s.replace('-', ' ').split()
    if a in N.十 and len(b) == 1 and (0 < N.個.get(b[0], 99) < 10):
        return N.十[a] + N.個[b[0]]
    raise ValueError(s)

def _整值(s):
    if not s:
        return '0'
    s = s.replace(',', '')
    if s.isdecimal():
        return s
    a, sep, b = ' '.join(s.lower().split()).partition(' hundred')
    if not sep:
        return str(_小整(a))
    if not 0 < N.個.get(a, 99) < 10:
        raise ValueError(s)
    return str(N.個[a] * 100 + (_小整(b.strip().removeprefix('and ')) if b else 0))

def _帶分值(m):
    if max((len(m[k]) for k in ('整', '分子', '分母'))) > 64:
        raise ValueError('帶分數過長')
    a, b = (int(m['分子']), int(m['分母']))
    if not 0 < a < b:
        raise ValueError('帶分數需要正真分數')
    digits = []
    while a and len(digits) < 64:
        digit, a = divmod(10 * a, b)
        digits.append(str(digit))
    if a:
        return None
    return str(int(m['整'])) + '.' + ''.join(digits)

def 幾分之幾(q: str) -> str:
    低 = q.lower()
    if ' over ' not in 低 and (not any((w in 低 for w in ('th', 'ird', 'cond', 'irst')))) or re.search('(?i)\\b(?:digit|place|nearest|round(?:ed)?)\\b', q):
        return q
    幾 = f"(?:\\d{{1,3}}|(?:{'|'.join(N.十)})[ -](?:{_位})|(?:{_詞}))"
    前 = f'(?i)(?<![\\w./-])(?:(?P<整>{幾}) and )?'

    def 換(m):
        甲 = m['分子'].lower()
        子 = 1 if 甲 in ('a', 'an') else int(_整值(甲))
        尾 = m.groupdict().get('分母字')
        母 = N.大分母值[尾.lower().replace(' ', '-')] if 尾 else int(_整值(m['分母']))
        if 尾 and bool(m['複']) != (子 > 1) or not 0 < 子 < 母:
            return m[0]
        if not m['整'] and re.search('\\d\\s+$', q[:m.start()]):
            return f', {子}/{母}'
        if m['整'] and re.search('(?i)\\b(?:between|(?:sum|product|difference|ratio|quotient|average|mean) of)\\s+$', q[:m.start()]) and (not re.match('(?i)[^.!?;]*\\band\\b', q[m.end():])):
            return m[0][:m.start('分子') - m.start()] + f'{子}/{母}'
        return (_整值(m['整'].lower()) + ' ' if m['整'] else '') + f'{子}/{母}'
    字們 = '|'.join(sorted((w.replace('-', '[- ]') for w in N.大分母值), key=len, reverse=True))
    q = re.sub('(?<=\\d)\\s+(?=, \\d+/\\d+)', '', re.sub(f'{前}(?P<分子>{幾}|an?(?= [a-z -]+? of\\b))[ -](?P<分母字>{字們})(?P<複>s?)\\b(?!-)', 換, q))
    return re.sub(f'{前}(?P<分子>{幾}) over (?P<分母>{幾})(?= of\\b)', 換, q)

def 修格式(q: str) -> str:
    import unicodedata
    if any((unicodedata.category(c) == 'No' and '⁄' in unicodedata.normalize('NFKC', c) for c in q)):
        q = re.sub('(\\d?)([\\u00bc-\\u00be\\u2150-\\u215e])', lambda m: (m[1] + ' ' if m[1] else '') + unicodedata.normalize('NFKC', m[2]).replace('⁄', '/'), q)
    if '$' in q:
        from 基本 import 換寫
        for 起, 迄, 段們 in reversed(換寫.錢號在後(q)):
            q = q[:起] + ''.join((x for x, _ in 段們)) + q[迄:]
    if q.isupper() and len(re.findall('[A-Z]{2,}', q)) > 5:
        q = re.sub('(?:^|(?<=[.?!] ))[a-z]|\\bi\\b', lambda m: m[0].upper(), q.lower())
    return q

def 只說了哪一年(q: str) -> str:
    import 題文正規
    句們 = 題文正規.切句(q)
    那年 = '(?i)(?<![a-z])in ((?:1[5-9]|20)\\d\\d)(?=[.?!,]|$)'
    年們 = [re.findall(那年, s) for s in 句們]
    全 = [int(y) for x in 年們 for y in x]
    if not 全 or 全 != sorted(全) or 年們[-1] or any((len(x) > 1 for x in 年們)) or re.search('(?i)\\b(?:years?|old|age|born|when)\\b', q):
        return q
    新 = [re.sub(那年 + '(?:(?<=\\d), ?)?', '', s).strip() for s in 句們]
    return ' '.join(((s[:1].upper() + s[1:]).replace(' .', '.') for s in 新))

def 開場白(q: str) -> str:
    import 文法部件
    m = re.match('(?:One|On (?:a|an|one)(?: [a-z]+)?) ([a-z]+),? (?=[A-Za-z0-9])', q)
    if not m or ',' not in m[0] or '時間' not in 文法部件.型別(m[1].lower()) or re.search(f'(?i)\\b{m[1]}s?\\b', q[m.end():]):
        return q
    return q[m.end()].upper() + q[m.end() + 1:]

def 另一種寫法(q: str) -> list:
    import 英文拆接
    import 數詞
    字 = {str(v): w for w, v in 數詞.整數詞(百=False, 打=False).items() if 2 <= v <= 10}
    名 = lambda m: m['前'] + (字[m['數']] if m['前'].strip()[-1:].isalpha() else 字[m['數']].capitalize()) + ' '
    數 = f"(?P<數>{'|'.join(sorted(字, key=len, reverse=True))}) (?=(?!and |or |to )[a-z])"
    放正 = re.sub(f'(?P<前>^|[.?!] ){數}', 名, q)
    放正 = re.sub(f'(?i)(?P<前>\\b(?:the|these|those|all|other|its|their) ){數}', 名, 放正)
    return [x for x in dict.fromkeys((放正, 英文拆接.大數字(q, 起=2), 只說了哪一年(q), 開場白(q))) if x != q]

def _大家都知道的換算(q: str) -> str:
    import 單位換算
    from fractions import Fraction

    def 看(m):
        件們 = [re.fullmatch('\\s*(\\d+) ([a-z]+) = (\\d+(?:\\.\\d+)?) ([a-z]+)\\s*', x) for x in re.split(',|;| and ', m[1])]
        return '' if all((k and (倍 := 單位換算.倍(k[2], k[4])) is not None and (Fraction(k[1]) * 倍 == Fraction(k[3])) for k in 件們)) else m[0]
    return re.sub(' ?\\(([^()]*=[^()]*)\\)', 看, q)

def 點幾(q: str) -> str:
    q = 幾分之幾(修格式(_大家都知道的換算(q)))
    if not re.search(f'(?i)\\b{_點}\\b', q):
        return q
    新, _, 拒因 = 正規(q)
    return q if 拒因 else 新
_半元 = re.compile('\\b(?:half a dollar|a half[- ]dollar|half[- ]a[- ]dollar)\\b(?! coins?\\b)', re.I)
_時點 = re.compile('\\b(?:at|by|from|to|until|till|before|after)\\s+one\\s+point\\b', re.I)
_名點 = re.compile('\\b(?:at|by|from|to|near|past|beyond|until|till|before|after|around|towards?|in|into|on|onto|across|through|behind|beside|outside|inside)\\s+(?:the|a|an|this|that|some|any|every|each|another|my|his|her|its|our|their)\\s+(?:[a-z]+(?:-[a-z]+)?\\s+)?point\\b|\\b(?:the|a|an|this|that|some|any|every|each|another|my|his|her|its|our|their)\\s+(?:[a-z]+ing\\s+)?point\\b', re.I)

def _後面是東西(後: str) -> bool:
    import 單位換算
    if not (字 := re.match('\\s+(?:(?:square|cubic|fluid)\\s+)?([A-Za-z]+)', 後)):
        return False
    from 文法部件 import 型別
    import 詞形
    w = 字[1].lower()
    if w in ('times', 'point', 'points'):
        return False
    return not 單位換算.單位(w) and bool(詞形.單(w) != w or 型別(詞形.單(w)))

def 正規(q):
    _量 = _數量式(K.版())
    時段 = [m.span() for m in _時點.finditer(q)]
    名段 = [m.span() for m in _名點.finditer(q)]
    來源, 拒因 = ([], [])

    def 記錄(m):
        點, 比 = (m['點'], m['百分'])
        if not 比 and (not 點 or (點.startswith('.') and m['整'])):
            return
        if 點 and (not 點.startswith('.')) and (not m['加半']) and (not m['分子']):
            if any((a < m.end() and m.start() < b for a, b in 時段)):
                return
            if not m['整'] and (not m['負']) and (any((a < m.end() and m.start() < b for a, b in 名段)) or (not 比 and _後面是東西(q[m.end():]))):
                return
        try:
            新 = _整值(m['整'])
        except ValueError:
            return
        if m['分子']:
            if not m['整'].isdecimal():
                return
            try:
                新 = _帶分值(m)
            except ValueError as exc:
                拒因.append(str(exc))
                return
            if 新 is None:
                return
        elif m['加半']:
            新 += '.5'
        elif 點:
            新 += 點 if 點.startswith('.') else '.' + ''.join((str(N.個[x]) for x in 點.lower().split()[1:]))
        if m['負']:
            新 = '-' + 新
        if 比:
            後, 前 = (q[m.end():], q[:m.start()])
            if len(新) > 128:
                拒因.append('百分數過長')
                return
            比較 = re.search('\\b(?:increased|grew|rose|up)\\s+to\\s*$', 前, re.I) or re.match('^\\s+of\\s+(?:\\$?\\d|(?:that|this)\\b|(?:its |the )?(?:original|previous|last year)\\b)', 後, re.I)
            if (_減.search(前) or (_部分.match(後) and (not 比較))) and (not 0 <= Fraction(新) <= 100):
                拒因.append('部分、折扣或減少的百分比須在 0～100')
            新 += '%'
        來源.append((m.start(), m.end(), m[0], 新))
    for m in _量.finditer(q):
        記錄(m)
    for m in _半元.finditer(q):
        來源.append((m.start(), m.end(), m[0], '50 cents'))
    out, i = ([], 0)
    來源.sort()
    for a, b, old, new in 來源:
        out.extend([q[i:a], new])
        i = b
    return (''.join(out) + q[i:], 來源, next(iter(拒因), None))
