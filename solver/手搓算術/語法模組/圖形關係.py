# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '圖形關係.json').read_text(encoding='utf-8'))
_先換 = [(re.compile(a, re.I), b) for a, b in _表['先換']]
_文法詞 = set(_表['文法詞']) | set(_表['可略詞']) | set(_表['大']) | set(_表['小'])
_維 = {'面積': 2}
_快 = {}
_單位值 = {}

class 不懂(Exception):
    pass

def _屬性維(x):
    return _維.get(x, 1)

def _詞():
    if not _快:
        import 圖形
        import 概念詞
        圖詞, 點 = 圖形._圖形們()
        公 = {}
        for n in set(圖詞.values()):
            槽 = 點[n].get('槽位對應') or {}
            if str(槽.get('維')) == '2' and (not 槽.get('要π')):
                公[n] = {求: 槽[求] for 求 in ('面積', '周長') if 槽.get(求)}
        _快['圖詞'] = {w: n for w, n in 圖詞.items() if n in 公 and ' ' not in w}
        _快['公式'] = 公
        _快['邊屬'] = {n: {x for 式 in 公[n].values() for x in re.findall('[^\\s+\\-*/()\\d.]+', 式)} for n in 公}
        _快['屬性'] = {n: set(公[n]) | _快['邊屬'][n] for n in 公}
        名, 形 = ({}, {})
        for d in 概念詞._說法行('量·圖形屬性'):
            槽 = d.get('槽位對應') or {}
            if ',' not in 槽['屬性']:
                (名 if 槽['形'] == '名詞' else 形)[d['詞'].lower()] = 槽['屬性']
        for w, 求 in 概念詞.值表('量·圖形所求', '所求').items():
            if 求 in ('面積', '周長'):
                名[w.lower()] = 名[w.lower() + 's'] = 求
        名.update({w + 's': 名[w] for w in _表['複數屬性']})
        名.update(_表['多屬性'])
        _快['名'], _快['形'] = (名, 形)
    return _快

class _圖:

    def __init__(self):
        self.件, self.事, self.主 = ([], [], None)

    def 影(self):
        g = _圖()
        g.件, g.事, g.主 = ([dict(x) for x in self.件], list(self.事), self.主)
        return g

    def 有(self, e, x):
        return x in _詞()['屬性'][self.件[e]['形']]

    def 加(self, 形, 名, 號):
        self.件.append({'形': 形, '名': 名, '號': 號})
        return len(self.件) - 1

    def 找(self, 冠, 序, 形, 名, 號):
        同 = [i for i, d in enumerate(self.件) if 形 is None or d['形'] == 形]
        if 號:
            準 = [i for i in 同 if self.件[i]['號'] == 號]
            return 準[0] if 準 else self.加(形, 名, 號)
        if 冠 in _表['不定冠']:
            return self.加(形, 名, None)
        if 冠 not in _表['定冠']:
            raise 不懂('圖形前面沒有冠詞')
        if 序 is not None:
            n = _表['序'][序]
            if n and len(同) >= n:
                return 同[n - 1]
            if n and len(同) == n - 1 and (形 is not None):
                return self.加(形, 名, None)
            if not n and len(同) == 2 and (self.主 in 同):
                return next((i for i in 同 if i != self.主))
            raise 不懂('第幾個指不出')
        if 名:
            準 = [i for i in 同 if self.件[i]['名'] == 名]
            if not 準 and 形 is not None and any((self.件[i]['名'] is None for i in 同)):
                raise 不懂('同形狀、換了名稱')
            同 = 準
        if len(同) == 1:
            return 同[0]
        if not 同 and 形 is not None:
            return self.加(形, 名, None)
        raise 不懂('指不出是哪一個圖形')

def _切字(s: str) -> list[str]:
    s = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', s.strip())
    s = re.sub('[’`]', "'", s)
    s = re.sub('(?i)\\b([a-z]+)(?:\\^2|²)', 'square \\1', s)
    s = re.sub('(?i)\\bsq\\.? (?=[a-z])', 'square ', s)
    s = re.sub('(?<=\\d)-(?=[a-z])', ' ', s)
    s = re.sub('(?<=\\d) by-(?=\\d)', ' by ', s)
    for 式, 換 in _先換:
        s = 式.sub(換, s)
    s = re.sub('[.?!]+\\s*$', '', s)
    return re.findall("\\d+/\\d+|\\d+(?:\\.\\d+)?|'s\\b|[A-Za-z]+(?:-[A-Za-z]+)*|\\S", s)

def _記號(s: str, 圖: _圖):
    import 圖形
    詞, 字 = (_詞(), _切字(s))

    def 位(k):
        return 字[k].lower() if k < len(字) else ''

    def 串(k, n):
        return ' '.join((位(j) for j in range(k, k + n)))

    def 單(k):
        冪 = {'square': 2, 'cubic': 3}.get(位(k), 1)
        w = 位(k + (冪 > 1))
        if w in _文法詞 or not w or (not 圖形._長度mm(w)):
            return None
        名 = 圖形._單位(w).canon
        _單位值[名] = 圖形._長度mm(w)
        return (1 + (冪 > 1), 名, 冪)
    出, i = ([], 0)
    while i < len(字):
        w = 位(i)
        if w[0].isdecimal():
            n = F(w)
            if 位(i + 1) == 'times':
                出.append(('倍', n))
                i += 2
            elif 位(i + 1) in ('%', 'percent'):
                出.append(('百', n / 100))
                i += 2
            elif (u := 單(i + 1)):
                出.append(('量', n, u[1], u[2]))
                i += 1 + u[0]
            elif 位(i + 1) in {*_表['大'], *_表['小']} and (u := 單(i + 2)):
                出 += [('量', n, u[1], u[2]), ('詞', 位(i + 1))]
                i += 2 + u[0]
            else:
                出.append(('倍', n) if '/' in w else ('量', n, None, 1))
                i += 1
            continue
        if w in _表['可略詞']:
            i += 1
            continue
        k, 冠, 序 = (i, None, None)
        if w in _表['不定冠'] or w in _表['定冠']:
            冠, k = (w, i + 1)
            while 位(k) in _表['序'] or 位(k) in _表['又一'] or 位(k) in _表['修飾詞']:
                if 位(k) in _表['序'] and 冠 in _表['定冠']:
                    序 = 位(k)
                k += 1
        if 位(k) in 詞['圖詞'] and (not 單(k)):
            形, k, 號, 名 = (詞['圖詞'][位(k)], k + 1, None, None)
            if k < len(字) and re.fullmatch('[A-Z]', 字[k]):
                號, k = (字[k], k + 1)
            else:
                while k < len(字) and re.fullmatch('[a-z]+', 字[k]) and (not any((字[k] in t for t in (_文法詞, 詞['名'], 詞['形'], _表['倍'])))):
                    名, k = (字[k], k + 1)
            出.append(('件', 圖.找(冠, 序, 形, 名, 號)))
            i = k
            continue
        if 冠 in _表['定冠'] and any((d['名'] and d['名'] == 位(k) for d in 圖.件)):
            出.append(('件', 圖.找(冠, 序, None, 位(k), None)))
            i = k + 1
            continue
        if (n := next((n for n in (5, 4, 3, 2, 1) if 串(i, n) in 詞['名']), 0)):
            出.append(('屬', 詞['名'][串(i, n)]))
            i += n
        elif (n := next((n for n in (2, 1) if 串(i, n) in _表['倍']), 0)):
            出.append(('倍', F(_表['倍'][串(i, n)])))
            i += n
        elif (u := 單(i)):
            出.append(('單', u[1], u[2]))
            i += u[0]
        else:
            出.append(('形', 詞['形'][w], w) if w in 詞['形'] else ("'s",) if w == "'s" else ('詞', w))
            i += 1
    return 出

class _讀:

    def __init__(self, 記, 圖: _圖):
        self.記, self.圖, self.前主, self.左主 = (記, 圖, 圖.主, None)

    def 是(self, p, *詞們):
        return p < len(self.記) and self.記[p][0] == '詞' and (self.記[p][1] in 詞們)

    def 類(self, p, 類):
        return p < len(self.記) and self.記[p][0] == 類

    def 件(self, p, x=None):
        if not self.類(p, '件') or (x is not None and (not self.圖.有(self.記[p][1], x))):
            return None
        return self.記[p][1]

    def 屬(self, p):
        return self.記[p][1] if self.類(p, '屬') else None

    def 代(self, p, x, 冠):
        有 = [e for e in range(len(self.圖.件)) if self.圖.有(e, x)]
        if len(有) == 1:
            return 有[0]
        if 冠 != 'its':
            return self.左主 if self.左主 in 有 else None
        句中 = {r[1] for r in self.記[:p] if r[0] == '件'}
        誰 = (句中 or {self.前主}).pop() if len(句中) < 2 else None
        return 誰 if 誰 in 有 else None

    def 另一個(self, e, x):
        別 = [i for i in range(len(self.圖.件)) if i != e]
        return 別[0] if len(別) == 1 and self.圖.有(別[0], x) else None

    def 名(self, p):
        if self.類(p, '件'):
            x = self.屬(p + 2)
            if self.類(p + 1, "'s") and x and (self.件(p, x) is not None):
                yield (p + 3, (self.件(p), x), [])
            return
        冠 = self.記[p][1] if self.是(p, 'the', 'its', 'a', 'an') else None
        q = p + (冠 is not None)
        x = self.屬(q)
        if x is None:
            return
        if self.是(q + 1, 'of') and self.類(q + 2, '件') and (冠 != 'its'):
            e = self.件(q + 2, x)
            if e is not None:
                for r, 事 in self.飾(q + 3, e):
                    yield (r, (e, x), 事)
            return
        if 冠 in ('its', 'the') and (e := self.代(p, x, 冠)) is not None:
            yield (q + 1, (e, x), [])

    def 比誰(self, p, x):
        if self.是(p, 'that') and self.是(p + 1, 'of') and ((e := self.件(p + 2, x)) is not None):
            for r, 事 in self.飾(p + 3, e):
                yield (r, (e, x), 事)
        if (e := self.件(p, x)) is not None and self.類(p + 1, "'s") and (self.屬(p + 2) is None):
            yield (p + 2, (e, x), [])
        yield from self.名(p)

    def 大小(self, p):
        if not self.是(p + 1, 'than'):
            return None
        return (1, p + 2) if self.是(p, *_表['大']) else (-1, p + 2) if self.是(p, *_表['小']) else None

    def 值(self, p, 左):
        x = 左[1]
        if self.是(p, 'equal') and self.是(p + 1, 'to'):
            p += 2
        if self.類(p, '量'):
            _, n, u, 冪 = self.記[p]
            if u and 冪 == _屬性維(x):
                yield (p + 1, [('值', 左, n, u, 冪)])
                if (向 := self.大小(p + 1)):
                    for q, 右, 事 in self.比誰(向[1], x):
                        if 右 != 左 and _屬性維(右[1]) == 冪:
                            yield (q, 事 + [('差', 左, 右, 向[0] * n, u, 冪)])
            return
        k = F(1)
        if self.類(p, '百'):
            k = self.記[p][1]
            if (向 := self.大小(p + 1)):
                k, p = (1 + 向[0] * k, 向[1])
            elif self.是(p + 1, 'of'):
                p += 2
            else:
                return
        elif self.類(p, '倍'):
            k, p = (self.記[p][1], p + 1)
            if self.是(p, 'as') and (self.是(p + 1, *_表['倍形']) or self.類(p + 1, '形')) and self.是(p + 2, 'as'):
                p += 3
            elif self.是(p, 'of'):
                p += 1
        if k <= 0:
            return
        for q, 右, 事 in self.比誰(p, x):
            if _屬性維(右[1]) == _屬性維(x) and 右 != 左:
                yield (q, 事 + [('比', 左, 右, k)])

    def 尺寸(self, p, e):
        p += self.是(p, 'dimensions')
        if self.類(p, '量') and self.是(p + 1, 'by') and self.類(p + 2, '量'):
            甲, 乙 = (self.記[p], self.記[p + 2])
            if 乙[2] and 甲[2] in (None, 乙[2]) and (甲[3] == 乙[3] == 1) and self.圖.有(e, '長') and self.圖.有(e, '寬'):
                yield (p + 3, [('值', (e, '長'), 甲[1], 乙[2], 1), ('值', (e, '寬'), 乙[1], 乙[2], 1)])
            return
        事, q = ([], p)
        while self.類(q, '量') and self.記[q][2] and (self.記[q][3] == 1):
            _, n, u, _ = self.記[q]
            if self.類(q + 1, '形'):
                x, r = (self.記[q + 1][1], q + 2)
            elif self.是(q + 1, 'in') and self.屬(q + 2):
                x, r = (self.屬(q + 2), q + 3)
            else:
                return
            if not self.圖.有(e, x):
                return
            事 = 事 + [('值', (e, x), n, u, 1)]
            yield (r, 事)
            q = r + self.是(r, ',')
            q += self.是(q, 'and')
            if q == r:
                return

    def 一性(self, p, e):
        q = p + self.是(p, 'a', 'an', 'the')
        if self.是(q, 'same') and (x := self.屬(q + 1)):
            if not self.圖.有(e, x):
                return
            r = q + 2
            if self.是(r, 'as'):
                候 = list(self.比誰(r + 1, x))
                if (o := self.件(r + 1, x)) is not None and (not self.類(r + 2, "'s")):
                    候 += [(t, (o, x), 事) for t, 事 in self.飾(r + 2, o)]
                if self.是(r + 1, 'it') and (o := self.另一個(e, x)) is not None:
                    候 += [(r + 2, (o, x), [])]
                for t, 右, 事 in 候:
                    if 右 != (e, x) and 右[1] == x:
                        yield (t, 事 + [('比', (e, x), 右, F(1))])
            elif (o := self.另一個(e, x)) is not None:
                yield (r, [('比', (e, x), (o, x), F(1))])
            return
        if (x := self.屬(q)):
            if self.圖.有(e, x):
                r = q + 1 + self.是(q + 1, 'of')
                yield from self.值(r + 2 if self.是(r, 'that', 'which') and self.是(r + 1, 'is') else r, (e, x))
            return
        if self.類(p, '倍') or self.類(p, '百'):
            for t, 右, 事 in self.名(p + 1 + self.是(p + 1, 'of')):
                if 右[0] != e and self.圖.有(e, 右[1]) and (self.記[p][1] > 0):
                    yield (t, 事 + [('比', (e, 右[1]), 右, self.記[p][1])])

    def 性們(self, p, e):
        for q, 事 in self.一性(p, e):
            yield (q, 事)
            r = q + self.是(q, ',')
            r += self.是(r, 'and')
            if r > q:
                for t, 事2 in self.性們(r + self.是(r, 'has', 'with'), e):
                    yield (t, 事 + 事2)

    def 飾(self, p, e):
        yield (p, [])
        q = p + self.是(p, ',')
        候 = []
        if self.是(q, 'with', 'having'):
            候 = [*self.性們(q + 1, e), *self.尺寸(q + 1, e)]
        elif self.是(q, 'that', 'which') and self.是(q + 1, 'has', 'is', 'measures'):
            候 = list(self.謂(q + 1, e))
        elif self.是(q, 'measuring'):
            候 = list(self.尺寸(q + 1, e))
        elif self.是(q, 'of') and (x := self.屬(q + 1)) and self.類(q + 2, '量') and self.圖.有(e, x):
            候 = list(self.值(q + 2, (e, x)))
        elif self.是(q, 'whose'):
            候 = list(self.屬句們(q + 1, e))
        else:
            候 = list(self.尺寸(q, e))
        for r, 事 in 候:
            if q == p or r == len(self.記):
                yield (r, 事)
            if self.是(r, ','):
                yield (r + 1, 事)

    def 屬句們(self, p, e):
        q = p + self.是(p, 'whose')
        x = self.屬(q)
        if x and self.圖.有(e, x) and self.是(q + 1, 'is', 'are', 'measures'):
            for r, 事 in self.值(q + 2, (e, x)):
                yield (r, 事)
                if self.是(r, 'and'):
                    for t, 事2 in self.屬句們(r + 1, e):
                        yield (t, 事 + 事2)

    def 謂(self, p, e):
        if self.是(p, 'has'):
            yield from self.性們(p + 1, e)
            yield from self.尺寸(p + 1, e)
        elif self.是(p, 'is', 'measures'):
            yield from self.尺寸(p + 1, e)
            x = self.屬(p + 3)
            if self.是(p + 1, 'equal') and self.是(p + 2, 'in') and x and self.是(p + 4, 'to') and self.圖.有(e, x):
                o = self.件(p + 5, x)
                if o is not None and o != e:
                    for r, 事 in self.飾(p + 6, o):
                        yield (r, 事 + [('比', (e, x), (o, x), F(1))])

    def 兩同(self, p):
        p += self.是(p, 'both')
        if self.是(p, 'have'):
            q = p + 1 + self.是(p + 1, 'the', 'an')
            if self.是(q, 'same', 'equal') and self.屬(q + 1):
                yield (q + 2, self.屬(q + 1))
        if self.是(p, 'are') and self.是(p + 1, 'equal') and self.是(p + 2, 'in') and self.屬(p + 3):
            yield (p + 4, self.屬(p + 3))

    def 一句(self, p):
        e = self.件(p)
        if e is not None and (not self.類(p + 1, "'s")):
            for q, 事 in self.飾(p + 1, e):
                for r, 事2 in self.謂(q, e):
                    yield (r, 事 + 事2, e)
                o = self.件(q + 1)
                if self.是(q, 'and') and o is not None and (o != e):
                    for r, 事2 in self.飾(q + 2, o):
                        for t, x in self.兩同(r):
                            if self.圖.有(e, x) and self.圖.有(o, x):
                                yield (t, 事 + 事2 + [('比', (e, x), (o, x), F(1))], None)
        if self.是(p, 'it') and self.前主 is not None and (not any((r[0] == '件' for r in self.記[:p]))):
            for r, 事 in self.謂(p + 1, self.前主):
                yield (r, 事, self.前主)
        q = p + self.是(p, 'the')
        x = self.屬(q)
        if x and self.是(q + 1, 'of') and self.是(q + 3, 'and') and self.是(q + 5, 'are'):
            e, o = (self.件(q + 2, x), self.件(q + 4, x))
            同 = q + 7 if self.是(q + 6, 'equal') else q + 8 if self.是(q + 6, 'the') and self.是(q + 7, 'same') else None
            if 同 and e is not None and (o is not None) and (e != o):
                yield (同, [('比', (e, x), (o, x), F(1))], None)
        for q, 左, 事 in self.名(p):
            if self.是(q, 'is', 'are', 'measures'):
                舊, self.左主 = (self.左主, 左[0])
                候 = list(self.值(q + 1, 左))
                self.左主 = 舊
                for r, 事2 in 候:
                    只 = all((z[0] == '值' or z[2][0] == 左[0] for z in 事2))
                    yield (r, 事 + 事2, 左[0] if 只 else None)

    def 句們(self, p, 止=False):
        for q, 事, 主 in self.一句(p):
            if q == len(self.記) or (止 and self.是(q, ',')):
                yield (q, 事, 主)
            for 連 in _表['連句']:
                if all((self.是(q + j, w) for j, w in enumerate(連))):
                    r = q + len(連)
                    舊, self.左主 = (self.左主, 主)
                    後們 = list(self.句們(r, 止))
                    self.左主 = 舊
                    for t, 事2, _ in 後們:
                        yield (t, 事 + 事2, None)
                    if 主 is not None and 連 != [',']:
                        for t, 事2 in self.謂(r, 主):
                            if t == len(self.記) or (止 and self.是(t, ',')):
                                yield (t, 事 + 事2, 主)

    def 尾單(self, p):
        q = p + self.是(p, ',')
        if self.是(q, 'in') and self.類(q + 1, '單') and (q + 2 == len(self.記)):
            return [self.記[q + 1][1:]]
        return [None] if p == len(self.記) else []

    def 問(self, p=0):
        if self.是(p, 'if', 'suppose'):
            for q, 事, _ in self.句們(p + 1, True):
                if self.是(q, ','):
                    for 所, 單, 事2 in self.問(q + 1):
                        yield (所, 單, 事 + 事2)
            return
        q = p + 1 if self.是(p, *_表['祈使']) else p + 2 if self.是(p, 'what') and (self.是(p + 1, 'is', 'are', 'was') or self.類(p + 1, "'s")) else None
        if q is not None:
            for r, 所, 事 in self.名(q):
                for 單 in self.尾單(r):
                    yield (所, 單, 事)
            h = q + self.是(q, 'the')
            r = h + 1 + self.是(h + 1, ',')
            if (x := self.屬(h)) and self.是(r, 'in') and self.類(r + 1, '單'):
                t = r + 2 + self.是(r + 2, ',')
                if self.是(t, 'of') and (e := self.件(t + 1, x)) is not None:
                    for z, 事 in self.飾(t + 2, e):
                        if z == len(self.記):
                            yield ((e, x), self.記[r + 1][1:], 事)
        if self.是(p, 'how') and self.類(p + 1, '形') and self.是(p + 2, 'is', 'are'):
            _, x, w = self.記[p + 1]
            if (e := self.件(p + 3, x)) is not None:
                for r, 事 in self.飾(p + 4, e):
                    for 單 in self.尾單(r):
                        yield ((e, x), 單, 事)
            if w == 'long':
                for r, 所, 事 in self.名(p + 3):
                    if _屬性維(所[1]) == 1:
                        for 單 in self.尾單(r):
                            yield (所, 單, 事)

def _唯一(候):
    異 = {}
    for x in 候:
        異.setdefault((repr(x[0]), *sorted(set(map(repr, x[1])))), x)
    if len(異) != 1:
        raise 不懂('讀不出' if not 異 else '有兩種讀法')
    return next(iter(異.values()))

def _讀敘(s, 圖):
    新 = 圖.影()
    讀 = _讀(_記號(s, 新), 新)
    _, 事, 主 = _唯一([('', 事, 主) for q, 事, 主 in 讀.句們(0) if q == len(讀.記)])
    新.事 += 事
    新.主 = 主
    return 新

def _讀問(s, 圖):
    新 = 圖.影()
    讀 = _讀(_記號(s, 新), 新)
    (所, 單), 事, _ = _唯一([((所, 單), 事, None) for 所, 單, 事 in 讀.問()])
    新.事 += 事
    return (新, 所, 單)

def _跨(圖):
    return any((z[0] != '值' and z[1][0] != z[2][0] for z in 圖.事))

def _由面積反推(圖, 問):
    算 = lambda e, x: x not in _詞()['邊屬'][圖.件[e]['形']]
    return bool(問 and 圖.事 and (len(圖.件) == 1) and all((z[0] == '值' and 算(*z[1]) for z in 圖.事)) and 算(*問[0]) and (圖.事[0][1] != 問[0]))

def _寫(讀者, 圖):
    import 圖形
    簿 = 讀者.簿
    單們 = {z[-2] for z in 圖.事 if z[0] != '比'}
    if len({_單位值[u][1] for u in 單們}) > 1:
        return '【規則守門】圖形之間的單位不同制'
    基 = next(iter(單們)) if len(單們) == 1 else None
    物 = 簿.物號('長')
    表 = {}
    for e, d in enumerate(圖.件):
        名 = 表[e] = {}
        for 求, 式 in _詞()['公式'][d['形']].items():
            舊 = 簿.問
            if not 圖形._交_圖形(簿, {'式': 式, '值': {}, 'π': None, '後倍': F(1), '求': 求, '量表': 名, '未知': _詞()['邊屬'][d['形']]}, None):
                return '【規則守門】圖形的公式寫不進簿'
            名[求], 簿.問 = (簿.問, 舊)

    def 記(甲, 乙, 種, v):
        簿.事實.append(('比較', f'R{len(簿.事實)}', 0, 甲, 乙, 物, 種, v))
    for z in dict.fromkeys(圖.事):
        甲 = 表[z[1][0]][z[1][1]]
        if z[0] == '比':
            記(甲, 表[z[2][0]][z[2][1]], '倍', z[3])
            continue
        v = z[-3] * (F(1) if 基 else F(_單位值[z[-2]][0])) ** z[-1]
        if z[0] == '差':
            乙 = 表[z[2][0]][z[2][1]]
            記(*((甲, 乙) if v > 0 else (乙, 甲)), '差', abs(v))
        elif 簿.量名.get(甲) in (None, v):
            簿.量名[甲] = v
        else:
            return '【規則守門】同一個圖形的同一個量說了兩個數'
    return (表, 基)

def 認領(讀者, 句們):
    全 = ' '.join(句們)
    if len(句們) < 2 or not any((re.search(f'(?i)\\b{w}\\b', 全) for w in _詞()['圖詞'])):
        return set()
    import 每句出事實 as M
    圖, 吃, 沒 = (_圖(), set(), [])
    for i, s in enumerate(句們[:-1]):
        try:
            圖 = _讀敘(s, 圖)
            吃.add(i)
        except 不懂:
            圖.主 = None
            沒.append(s)
    問 = None
    try:
        圖2, *問 = _讀問(句們[-1], 圖)
    except 不懂:
        圖2 = 圖
    if not 吃:
        return set()
    形們 = lambda s: {n for w, n in _詞()['圖詞'].items() if re.search(f'(?i)\\b{w}\\b', s)}
    for s in [*沒, *([句們[-1]] if 問 is None and re.match('(?i)if\\b', 句們[-1]) else [])]:
        if len(形們(s)) > 1 and (not re.search('\\d', s)):
            return f'【規則守門】兩個圖形的關係讀不懂：{s[:60]}'
    if not _跨(圖2) and (not (not 沒 and _由面積反推(圖2, 問))):
        if 問 and 圖2.事:
            有數 = {z[1][0] for z in 圖2.事}
            形 = 圖2.件[問[0][0]]['形']
            if 問[0][0] not in 有數 and (not any((形 in 形們(s) and re.search('\\d', s) for s in 沒))):
                return '【規則守門】問的圖形跟有給數的圖形沒有關係'
            自己 = {z[1][1] for z in 圖2.事 if z[1][0] == 問[0][0]} - {問[0][1]}
            if len(有數) > 1 and (not 沒) and (len(自己) < len(_詞()['邊屬'][形])):
                return '【規則守門】兩個圖形都有給數，卻沒說它們的關係'
        return set()
    說到 = [*_詞()['圖詞'], *_詞()['名'], *[d['名'] for d in 圖2.件 if d['名']], 'it', 'its', 'they', 'their', 'both']
    for s in 沒:
        if not re.search('\\d', s) and re.search('(?i)\\b(?:' + '|'.join(map(re.escape, 說到)) + ')\\b', s):
            return f'【規則守門】有一句說到圖形卻讀不懂：{s[:60]}'
    寫 = _寫(讀者, 圖2)
    if isinstance(寫, str):
        return 寫
    讀者.形圖 = {'圖': 圖2, '寫': 寫, '問': 問}
    for i in 吃:
        for x in M._數們(句們[i]):
            讀者.簿.數格[i, x[0]] = {'格': '幾何', '值': x[2], '文': x[3], '主': '圖形', '物': x[5] or '', '角色': '幾何'}
    return 吃

def 讀(讀者, 句們):
    讀者.句們 = 句們
    吃 = 認領(讀者, 句們)
    if isinstance(吃, str):
        return 吃
    if len(吃) != len(句們) - 1 or not 吃 or (not 讀者.形圖['問']):
        return '不歸'
    return 問(讀者, 句們[-1], '圖形所求')

def _連到(圖, e):
    到 = {e}
    while True:
        加 = {z[i][0] for z in 圖.事 if z[0] != '值' and {z[1][0], z[2][0]} & 到 for i in (1, 2)} - 到
        if not 加:
            return 到
        到 |= 加

def 問(讀者, 問句, 前='答'):
    形 = getattr(讀者, '形圖', None)
    if not 形:
        return '不歸'
    圖, (表, 基) = (形['圖'], 形['寫'])
    if 形['問'] and 問句 == 讀者.句們[-1]:
        (e, x), 單 = 形['問']
    else:
        try:
            新, (e, x), 單 = _讀問(問句, 圖)
        except 不懂 as 因:
            return f'世界事實·幾何：圖形關係題的問句讀不出（{因}）'
        if len(新.件) != len(圖.件) or len(新.事) != len(圖.事):
            return '世界事實·幾何：問句多了一個圖形'
    到 = _連到(圖, e)
    if any((z[1][0] not in 到 for z in 圖.事)):
        return '【規則守門】有圖形的數跟問的圖形沒有關係'
    if 單 is None and 基 is None:
        return '【規則守門】題目用了兩種單位，問句沒說用哪個'
    倍 = F(1)
    if 單 is not None:
        if 單[1] != _屬性維(x):
            return '【規則守門】問的量和單位對不上（面積要平方單位）'
        新單 = _單位值[單[0]]
        制 = {_單位值[z[-2]][1] for z in 圖.事 if z[0] != '比'}
        if 制 and 制 != {新單[1]}:
            return '【規則守門】問句的單位不同制'
        倍 = (F(_單位值[基][0] if 基 else 1) / F(新單[0])) ** 單[1]
    簿 = 讀者.簿
    簿.量名[前] = None
    物 = 簿.物號('長')
    簿.事實.append(('比較', 'W幾何問', 讀者.t, 前, 表[e][x], 物, '倍', 倍))
    簿.問 = 前
    return None
