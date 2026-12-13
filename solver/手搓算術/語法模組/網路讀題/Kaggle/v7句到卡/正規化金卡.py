# -*- coding: utf-8 -*-
import re
時同 = {'currently': 'now', 'current': 'now', 'today': 'now', 'present': 'now', 'initially': 'start', 'originally': 'start', 'at first': 'start', 'initial': 'start', 'beginning': 'start', 'at the start': 'start', 'finally': 'end', 'at the end': 'end'}
量述 = ('age', 'weight', 'weigh', 'height', 'length', 'score')
時同v8 = {**{k: 'end' if v in ('now', 'end') else v for k, v in 時同.items()}, 'now': 'end', 'left': 'end', 'remaining': 'end', 'after': 'end', 'final': 'end', 'in the end': 'end', 'end': 'end'}
起始詞 = re.compile('\\b(initial\\w*|originally|at first|at the (?:start|beginning)|start\\w*|began|begin\\w*|used to)\\b|\\bhad\\b.*\\bbefore\\b', re.I)
_模式 = {'v8': False, '句': ''}

def _切參(s, i):
    d, cur, out, j = (0, '', [], i + 1)
    while j < len(s):
        ch = s[j]
        if ch == '(':
            d += 1
        elif ch == ')':
            if d == 0:
                out.append(cur.strip())
                return (out, j)
            d -= 1
        elif ch == ',' and d == 0:
            out.append(cur.strip())
            cur = ''
            j += 1
            continue
        cur += ch
        j += 1
    return (None, None)

def _時(t):
    if _模式['v8']:
        k = t.strip().lower()
        if k == 'start' and (not 起始詞.search(_模式['句'])):
            return '-'
        return 時同v8.get(k, t)
    return 時同.get(t.strip().lower(), t)
_倍 = re.compile('^-?\\d+(?:\\.\\d+)?(?:/\\d+)?$')

def _v8改(名, a):
    if 名 == 'buy' and len(a) == 3:
        return ('buy', a + ['-'])
    if 名 == 'have' and len(a) == 4:
        m = re.match('^(mul|div)\\((.*)\\)$', a[2])
        if m:
            x, _ = _切參(a[2], a[2].index('('))
            if x and len(x) == 2:
                k, ref = (x[0], x[1]) if _倍.match(x[0]) else (x[1], x[0])
                r = re.match('^have\\(', ref)
                if _倍.match(k) and r:
                    b, _ = _切參(ref, ref.index('('))
                    if b and len(b) == 4 and (b[2] == '?') and (b[1] == a[1]):
                        if m.group(1) == 'div':
                            if ref != x[0]:
                                return None
                            k = f'1/{k}'
                        return ('times', [a[0], b[0], a[1], k])
    return None

def _改(名, a):
    if 名 == 'rate' and len(a) == 4:
        if a[3] == 'each':
            return ('rate', ['-', a[1], a[2], a[0]])
        if _模式.get('深', 0) > 0:
            return None
        return ('rate', ['-', a[1], a[2], a[3]])
    if 名 == 'have' and len(a) == 4:
        return ('have', [a[0], a[1], a[2], _時(a[3])])
    if 名 in 量述:
        if len(a) == 4:
            return ('have', [a[0], a[1], a[2], _時(a[3])])
        if len(a) == 3:
            return ('have', [a[0], a[1], a[2], '-'])
        if len(a) == 2 and 名 == 'age':
            return ('have', [a[0], 'year', a[1], '-'])
    if 名 == 'speed' and len(a) == 3 and (a[1] in ('mph', 'miles per hour')):
        return ('rate', ['-', 'mile', a[2], 'hour'])
    if 名 == 'goal' and len(a) == 3:
        return ('want', a)
    return None

def 正規式(s):
    out, i = ('', 0)
    for m in re.finditer('[A-Za-z_][\\w\\-]*\\(', s):
        pass
    while i < len(s):
        m = re.compile('([A-Za-z_][\\w\\-]*)\\(').search(s, i)
        if not m:
            out += s[i:]
            break
        out += s[i:m.start()]
        名 = m.group(1)
        a, j = _切參(s, m.end() - 1)
        if a is None:
            out += s[m.start():]
            break
        _模式['深'] = _模式.get('深', 0) + 1
        try:
            a = [正規式(x) for x in a]
        finally:
            _模式['深'] -= 1
        r = _改(名, a)
        if r:
            名, a = r
        if _模式['v8']:
            r = _v8改(名, a)
            if r:
                名, a = r
        out += f"{名}({', '.join(a)})"
        i = j + 1
    return out

def 正規一行(l):
    m = re.match('^(.*?\\))(\\s*\\.?\\s*(?:".*)?)$', l.strip())
    if not m:
        return l
    return 正規式(m.group(1)) + m.group(2)

def 正規(lines):
    return [正規一行(l) for l in lines]

def 正規v8(lines, 句):
    _模式.update(v8=True, 句=句 or '')
    try:
        return [正規一行(l) for l in lines]
    finally:
        _模式.update(v8=False, 句='')
if __name__ == '__main__':
    for t, s in [('have(rex, week, 6, after)', 'After 6 weeks'), ('have(roof, seagull, 36, start)', 'There are 36 seagulls on the roof.'), ('have(race, racer, 50, start)', 'at the beginning of the race'), ('have(x, apple, 3, left)', '3 left'), ('have(mike, year, 16, now)', 'Mike is 16'), ('buy(john, pack, 10)', 'John buys 10 packs'), ('have(rommel, year, mul(3, have(tim, year, ?, -)), -)', 'thrice as old'), ('have(a, cookie, div(have(b, cookie, ?, -), 2), -)', 'half as many'), ('have(wanda, pound, add(have(yola, pound, ?, currently), 30), currently)', 'currently'), ('have(rex, week, 6, already)', 'already')]:
        print('v8', t, '→', 正規v8([t], s)[0])
    for t in ['rate(pack, card, 20, pack)', 'rate(bag, book, 5, each).', 'have(wanda, pound, add(have(yola, pound, ?, currently), 30), currently)', 'age(jenny, year, add(age(rommel, year, ?, now), 2), now)', 'speed(joan, mph, 60).', 'rate(-, card, 20, pack). "Each pack has 20 cards." #2', 'have(rex, week, 6, already)', 'goal(rex, hour-long lesson, 40)']:
        print(t, '→', 正規一行(t))
