# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
_詞 = json.loads((Path(__file__).resolve().parent / '尺寸圖.json').read_text(encoding='utf-8'))
_屬維 = {'塊數': 0, '外面積': 2, '面積': 2, '表面積': 2, '體積': 3, '水量': 3, '空': 3, '剩': 2}
_公式 = {'長方': ['面積=長*寬', '周長=2*(長+寬)', '體積=面積*高', '水量=面積*水深', '外長=長+2*環寬', '外寬=寬+2*環寬', '外面積=外長*外寬'], '正方': ['面積=邊*邊', '周長=4*邊', '體積=面積*高'], '正方體': ['體積=邊*邊*邊', '表面積=6*邊*邊'], '圓': ['面積=π*半徑*半徑', '周長=2*π*半徑', '直徑=2*半徑'], '三角': ['面積=底*高/2'], '箱': ['表面積=2*(長*寬+長*高+寬*高)', '稜和=4*(長+寬+高)', '底周=2*(長+寬)'], '塊': [], '線': []}
_分字 = {'half': F(1, 2), 'third': F(1, 3), 'thirds': F(1, 3), 'quarter': F(1, 4), 'quarters': F(1, 4), 'fourth': F(1, 4), 'fourths': F(1, 4), 'fifth': F(1, 5), 'fifths': F(1, 5), 'sixth': F(1, 6), 'sixths': F(1, 6), 'eighth': F(1, 8), 'eighths': F(1, 8), 'tenth': F(1, 10), 'tenths': F(1, 10)}
_數字 = {w: i for i, w in enumerate('one two three four five six seven eight nine ten eleven twelve'.split(), 1)}
_數字 |= {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}
_be = ('is', 'are', 'was', 'were')

class 不懂(Exception):
    pass

class 條件不夠(Exception):
    pass

@lru_cache(None)
def _單位(w, 冪字=''):
    import 圖形
    if w in ('liter', 'liters', 'litre', 'litres', 'l', 'L'):
        return None if 冪字 else ('liter', F(100), 圖形._長度mm('cm')[1], 3)
    if w in ('milliliter', 'milliliters', 'millilitres', 'ml', 'mL'):
        return None if 冪字 else ('milliliter', F(10), 圖形._長度mm('cm')[1], 3)
    if not w or (w in ('in', 'square', 'cubic', 'm') and w != 'm') or (not (x := 圖形._長度mm(w))):
        return None
    return (圖形._單位(w).canon, F(x[0]), x[1], {'square': 2, 'cubic': 3}.get(冪字, 1))

def _切(s):
    s = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', s.strip())
    s = re.sub('[’`]', "'", s)
    s = re.sub('\\b([A-Za-z]+)(?:\\^2|²)', 'square \\1', s)
    s = re.sub('\\b([A-Za-z]+)(?:\\^3|³)', 'cubic \\1', s)
    s = re.sub('(?i)\\bsq\\.? (?=[a-z])', 'square ', s)
    s = re.sub('(?i)\\bcu\\.? (?=[a-z])', 'cubic ', s)
    s = re.sub('(?<=\\d)-(?=[a-z])', ' ', s)
    s = re.sub('(?<=\\d)(?=(?:cm|mm|km|m|ft|mL|ml|L)\\b)', ' ', s)
    s = re.sub('[.?!]+\\s*$', '', s)
    s = re.sub('\\b(Mrs?|Ms|Dr)\\.', '\\1', s)
    for w in _詞['東西的量']:
        s = re.sub(f'(?i)\\b{w}\\b', w.split()[-1], s)
    s = re.sub('(?i)\\b(one|two|three|four|five|seven|nine)-(half|halves|thirds?|fourths?|fifths?|sixths?|eighths?|tenths?|quarters?)\\b', '\\1 \\2', s)
    return re.findall("\\d+/\\d+|\\d+(?:\\.\\d+)?|'s\\b|¿|[A-Za-z]+(?:-[A-Za-z]+)*|[^\\s\\w]", s)

def _記號(s):
    字 = _切(s)
    低 = [w.lower() for w in 字]
    出, i = ([], 0)

    def 位(k):
        return 低[k] if k < len(低) else ''

    def 單(k):
        if 位(k) in ('square', 'cubic'):
            u = _單位(位(k + 1), 位(k))
            return (2, u) if u else None
        if 位(k) in ('in', 'yard', 'yards') and (位(k) == 'in' or 位(k + 1) == "'s"):
            return None
        u = _單位(位(k))
        return (1, u) if u else None
    while i < len(低):
        w = 低[i]
        if w == '¿':
            if (u := 單(i + 1)):
                出.append(('量', None, u[1]))
                i += 1 + u[0]
            else:
                出.append(('量', None, None))
                i += 1
            continue
        n, k = (None, 1)
        if w[0].isdigit():
            n = F(w)
        elif w in _數字:
            n = F(_數字[w])
        elif w in ('a', 'an') and (位(i + 1) in _分字 or 位(i + 1) == 'half'):
            n = F(1)
        elif w == 'half':
            出.append(('分', F(1, 2)))
            i += 1 + (位(i + 1) == 'of')
            continue
        if n is not None:
            if 位(i + 1) in _分字:
                出.append(('分', n * _分字[位(i + 1)]))
                i += 2 + (位(i + 2) == 'of')
                continue
            if 位(i + 1) in ('%', 'percent'):
                出.append(('分', n / 100))
                i += 2 + (位(i + 2) == 'of')
                continue
            if '/' in w and (not 單(i + 1)):
                出.append(('分', n))
                i += 1 + (位(i + 1) == 'of')
                continue
            if (u := 單(i + k)):
                出.append(('量', n, u[1]))
                i += k + u[0]
                continue
            出.append(('數', n))
            i += 1
            continue
        if w in _詞['略詞']:
            i += 1
            continue
        出.append(('字', w))
        i += 1
    return 出
_體面 = set(_詞['體']) | set(_詞['面'])
_圖形名 = {**{w: '圓' for w in _詞['圓']}, **{w: '三角' for w in _詞['三角']}, **{w: '正方' for w in _詞['正方']}, **{w: '正方體' for w in _詞['正方體']}}

def _單數(w):
    if w.endswith('ies'):
        return w[:-3] + 'y'
    return w[:-1] if w.endswith('s') and (not w.endswith(('ss', 'grass'))) else w

def _是名(w):
    return next((x for x in (w, _單數(w)) if x in _體面 or x in _詞['塊'] or x in _圖形名 or (x in _詞['線'])), None)

def v0(量們):
    return 1 <= len(量們) <= 2 and all((x[1][1] is not None and x[1][2] and (x[1][2][3] == 1) for x in 量們)) and (len({(x[1][1], x[1][2]) for x in 量們}) == 1)

class _句:

    def __init__(self, 記, 已有=(), 人名=()):
        self.單句 = 已有 is None
        self.圍對 = None
        self.記, self.已有, self.人名 = (記, set(已有 or ()), set(人名))

    def 名(self, w):
        return _是名(w) or (self.單句 and next((x for x in (w, _單數(w)) if x in _詞['環物']), None)) or next((x for x in (w, _單數(w)) if x in self.已有), None)

    def 字(self, p):
        return self.記[p][1] if p < len(self.記) and self.記[p][0] == '字' else None

    def 類(self, p):
        return self.記[p][0] if p < len(self.記) else None

    def 是(self, p, *詞們):
        return self.字(p) in 詞們

    def 串(self, p, 詞們):
        for w in sorted(詞們, key=lambda x: -len(x.split())):
            ws = w.split()
            if all((self.字(p + j) == x for j, x in enumerate(ws))):
                return (p + len(ws), w)
        return None

    def 物(self, p):
        if self.是(p, 'it', 'they'):
            yield (p + 1, {'冠': 'it', '件': 1, '形': None, '名': None, '性': ()})
            return
        冠, 件, q = (None, 1, p)
        if self.是(q, 'a', 'an', 'the', 'this', 'that', 'another', 'its', 'your', 'his', 'her', 'their', 'our'):
            冠, q = (self.字(q), q + 1)
        elif self.類(q) == '數':
            冠, 件, q = ('數', int(self.記[q][1]), q + 1)
        前性 = ()
        if 冠 and self.類(q) == '量':
            for r, 性 in self.尺寸(q):
                if len(性) >= 2 and all((self.類(k) != '字' or self.是(k, 'by') for k in range(q, r))):
                    前性, q = (tuple(性), r)
                    break
            else:
                if self.記[q][2] and self.記[q][2][3] == 2:
                    前性, q = ((('屬', '面積', self.記[q]),), q + 1)
        形 = None
        while self.字(q):
            w = self.字(q)
            次 = self.字(q + 1)
            if w in _詞['形容'] and 次 and (_是名(次) or 次 in _詞['略形容'] or 次 in _詞['形容']):
                形 = _詞['形容'][w]
                q += 1
                continue
            if w in _詞['略形容'] and 次 and (_是名(次) or 次 in _詞['略形容'] or 次 in _詞['形容']):
                q += 1
                continue
            break
        w = self.字(q)
        名 = w and self.名(w)
        if not 名 and w and (形 == '長方') and re.fullmatch('[a-z]{3,}', w) and (w not in _詞['黏字']['通']) and (w not in _詞['體類別']):
            名 = _單數(w)
        if not 名 or (冠 is None and w == 名):
            return
        if 前性 and (_圖形名.get(名) or 形) == '正方':
            if len(前性) != 2 or 前性[0][2][1] != 前性[1][2][1]:
                return
            前性 = (('屬', '邊', 前性[0][2]),)
        if self.是(q + 1, "'s"):
            yield (q + 1, {'冠': 冠, '件': 件, '形': 形, '名': 名, '性': 前性})
            return
        本 = {'冠': 冠, '件': 件, '形': 形, '名': 名, '性': 前性}
        yield (q + 1, 本)
        for r, 性 in self.飾(q + 1):
            yield (r, {**本, '性': 前性 + tuple(性)})

    def 飾(self, p):
        q = p + self.是(p, ',')
        if self.是(q, 'with', 'having'):
            yield from self.性們(q + 1)
            yield from self.尺寸(q + 1)
        elif self.是(q, 'of'):
            yield from self.一性(q + 1)
        elif self.是(q, 'that', 'which') and self.是(q + 1, *_be, 'measures', 'has'):
            yield from (self.性們 if self.是(q + 1, 'has') else self.尺寸)(q + 2)
        elif self.是(q, 'measuring'):
            yield from self.尺寸(q + 1)
        else:
            yield from self.尺寸(q)

    def 屬名(self, p):
        if self.是(p, 'area', 'perimeter') and self.是(p + 1, 'of') and self.是(p + 2, 'the', 'its') and self.是(p + 3, 'base', 'bottom'):
            yield (p + 4, '底面積' if self.是(p, 'area') else '底周')
        if (z := self.串(p, ['total length of all its edges', 'total length of all the edges', 'total length of its edges', 'total length of the edges', 'sum of the lengths of all its edges', 'sum of the lengths of its edges', 'sum of the lengths of all the edges', 'combined length of its edges', 'combined length of all its edges'])):
            yield (z[0], '稜和')
        if (z := self.串(p, _詞['屬'])):
            yield (z[0], _詞['屬'][z[1]])

    def 尺寸(self, p):

        def 量(k):
            return self.類(k) == '量' and (self.記[k][2] is None or self.記[k][2][3] == 1)
        if (量(p) or self.類(p) == '數') and self.是(p + 1, 'by') and 量(p + 2):
            件, q = ([self.記[p], self.記[p + 2]], p + 3)
            while self.是(q, 'by') and 量(q + 1):
                件.append(self.記[q + 1])
                q += 2
            if len(件) <= 3:
                末 = 件[-1][2]
                件 = [('量', x[1], 末) if x[0] == '數' else x for x in 件]
                yield (q, [('屬', x, v) for x, v in zip(('長', '寬', '高'), 件)])
            return
        出, q = ([], p)
        while 量(q):
            v = self.記[q]
            if self.字(q + 1) in _詞['形']:
                x, r = (_詞['形'][self.字(q + 1)], q + 2)
            elif self.是(q + 1, 'in') and (z := next(self.屬名(q + 2), None)):
                r, x = z
            else:
                return
            出 = 出 + [('屬', x, v)]
            yield (r, 出)
            q = r + self.是(r, ',')
            q += self.是(q, 'and')
            if q == r:
                return

    def 一性(self, p):
        q = p + self.是(p, 'a', 'an', 'the')
        if self.類(q) == '量':
            for t, 性 in self.尺寸(q):
                if len(性) == 2 and self.是(t, 'base', 'bottom'):
                    yield (t + 1, 性)
        for r, x in self.屬名(q):
            r += self.是(r, 'of', 'measuring')
            if self.類(r) == '量':
                yield (r + 1, [('屬', x, self.記[r])])
            if x in ('底', '底面積', '面積'):
                for t, 性 in self.尺寸(r):
                    if len(性) == 2:
                        yield (t, 性)

    def 性們(self, p):
        for q, 性 in self.一性(p):
            yield (q, 性)
            r = q + self.是(q, ',')
            r += self.是(r, 'and')
            if r > q:
                for t, 性2 in self.性們(r + self.是(r, 'has', 'with')):
                    yield (t, 性 + 性2)

    def 格(self, p):
        冠 = self.字(p) if self.是(p, 'the', 'its', 'a', 'an', 'their', 'each') else None
        q = p + (冠 is not None)
        它 = {'冠': 'it', '件': 1, '形': None, '名': None, '性': ()} if 冠 in ('its', 'their') else None
        for r, 誰 in self.物(p):
            if self.是(r, "'s"):
                for t, x in self.屬名(r + 1):
                    yield (t, (誰, x))
        剩, k = (self.是(q, *_詞['剩']), q)
        k += 剩
        if self.是(k, 'total') and (self.是(k + 1, 'area', 'surface') or self.是(k + 2, 'area')):
            k += 1
        種 = None
        if self.字(k) and self.字(k + 1) and next(self.屬名(k + 1), None) and (self.字(k) in _詞['鋪'] or self.字(k) + 's' in _詞['鋪'] or _單數(self.字(k)) in _詞['塊'] or _是名(self.字(k))) and (not next(self.屬名(k), None)):
            種, k = (self.字(k), k + 1)
        for r, x in self.屬名(k):
            if 剩:
                if x == '面積':
                    yield (r, (它 or ({'冠': 'the', '件': 1, '形': None, '名': _是名(種), '性': ()} if 種 and _是名(種) else None), '剩'))
                elif x == '體積':
                    yield (r, (它, '空'))
                continue
            if 種:
                yield (r, (('種', 種), x))
                if x == '面積' and _是名(種):
                    yield from self.扣(r, {'冠': 'the', '件': 1, '形': None, '名': _是名(種), '性': ()})
                continue
            if x == '面積' and self.是(r, 'without', 'excluding', 'outside', 'besides'):
                for t, 種2 in self.種類(r + 1):
                    yield (t, (它, ('剩', 種2)))
            if x == '面積' and self.是(r, 'of') and self.是(r + 1, 'the') and self.是(r + 2, 'rest', 'remainder') and self.是(r + 3, 'of'):
                for t, 誰 in self.物(r + 4):
                    yield (t, (誰, '剩'))
            if 它 is None and self.是(r, 'of'):
                for t, 誰 in self.物(r + 1):
                    yield (t, (誰, x))
                    if x == '面積' and self.是(t, 'now'):
                        yield (t + 1, (誰, '剩'))
                    if x == '面積':
                        yield from self.扣(t, 誰)
            elif 它 is not None or 冠 == 'the' or (冠 == 'each' and x == '邊'):
                yield (r, (它, x))
                if x == '面積' and self.是(r, *_詞['剩']):
                    yield (r + 1, (它, '剩'))

    def 扣(self, p, 誰):
        q = p + (2 if self.是(p, 'that', 'which') and self.是(p + 1, *_be) else 0)
        if self.是(q, *_詞['扣']):
            r = q + 1
            if self.是(q, 'not') and (z := self.串(r, _詞['用於'])):
                r = z[0]
            for t, 種 in self.種類(r):
                yield (t, (誰, ('剩', 種)))
        elif self.是(q, *_詞['剩']):
            yield (q + 1, (誰, '剩'))

    def 種類(self, p):
        q = p + self.是(p, 'a', 'an', 'the')
        while self.字(q) and self.字(q + 1) and (_單數(self.字(q)) not in self.已有) and (self.字(q) in _詞['略形容'] or self.字(q) in _詞['形容']):
            q += 1
        w = self.字(q)
        if w and (_單數(w) in self.已有 or w in _詞['鋪'] or w + 's' in _詞['鋪'] or (_單數(w) in _詞['塊']) or (w in _詞['塊'])):
            yield (q + 1, _單數(w))

    def 多少(self, p):
        if self.類(p) == '量' and (self.記[p][2] is None or self.記[p][2][3] == 2):
            yield (p + 1, self.記[p], None)
            if self.是(p + 1, 'of'):
                for t, 誰 in self.物(p + 2):
                    yield (t, self.記[p], 誰)
        elif self.類(p) == '分':
            for t, 誰 in self.物(p + 1):
                yield (t, self.記[p], 誰)
            for t, (誰, x) in self.格(p + 1):
                if x in ('面積', '剩') and (not isinstance(誰, tuple)):
                    yield (t, self.記[p], '剩' if x == '剩' else 誰)
            if self.是(p + 1, 'the') and self.是(p + 2, 'rest', 'remainder'):
                yield (p + 3, self.記[p], '剩')
            if self.是(p + 1, *_be):
                yield (p + 1, self.記[p], None)

    def 當什麼(self, p):
        非 = self.是(p, *_詞['扣'])
        q = p + 非
        if (z := self.串(q, _詞['用於'])):
            for t, 種 in self.種類(z[0]):
                yield (t, ('剩' if 非 else '種', 種))
        for t, 種 in self.種類(q):
            yield (t, ('剩' if 非 else '種', 種))
        if 非 and self.是(q, 'covered', 'used', 'planted', 'painted', 'occupied') and self.是(p, 'not') and (q + 1 == len(self.記)):
            yield (q + 1, ('剩', None))
        if not 非 and self.是(q, *_詞['剩']):
            yield (q + 1, ('剩', None))
            if self.是(q + 1, 'for') and self.字(q + 2) and (q + 3 == len(self.記)):
                yield (q + 3, ('剩', None))

    def 黏(self):
        字們 = [x[1] for x in self.記 if x[0] == '字']
        量們 = [(k, x) for k, x in enumerate(self.記) if x[0] == '量']
        集 = set(字們)
        通 = set(_詞['黏字']['通'])

        def 認得(類, 另=()):
            可 = 通 | set(_詞['黏字'][類]) | set(另) | {',', '-'}
            return all((w in 可 or w in self.人名 or (_是名(w) if self.單句 else _是名(w) in self.已有) or (w in _詞['人']) or (w in _詞['略形容']) or (w in _詞['形容']) for w in 字們))
        if not 量們 and 集 & {'side', 'sides'} and ('no' in 集 and 集 & {'fence', 'fencing'} or (集 & {'along', 'against'} and 集 & {'wall', 'river', 'house', 'barn', 'building', 'road', 'garage'})):
            yield ('圍', 'fence', True, None)
            return
        if any((x[0] in ('數', '分') for x in self.記)):
            return
        if len(量們) == 1:
            k, v = 量們[0]
            維 = v[2][3] if v[2] else None
            缺 = [w for w in _詞['缺口'] if w in 集]
            if v[1] is not None and 維 == 1 and 缺 and 認得('缺口') and (not 集 & {'long', 'from', 'each'}):
                if self.字(k + 1) in 缺 or (self.是(k + 1, 'wide') and (k >= 2 and any((self.字(j) in 缺 for j in (k - 2, k - 3))))) or (self.是(k - 1, 'occupies', 'up') and self.字(k + 1) == 'of' and ('boundary' in 集)):
                    yield ('缺口', v)
            環 = [w for w in _詞['環物'] if w in 集]
            if v[1] is not None and 維 == 1 and (len(環) == 1) and 集 & {'around', 'surrounds'} and (not 集 & {'inside', 'long', 'half'}) and 認得('環', 環) and (self.是(k + 1, 'wide', 'thick') or self.字(k + 1) == 環[0]):
                yield ('環', 環[0], v)
            if v[1] is not None and 維 == 1 and ('water' in 集) and 認得('水深') and (self.是(k + 1, 'deep') or (self.是(k + 1, 'high') and 集 & {'water'} and ('until' in 集)) or (self.是(k - 1, 'of') and self.是(k - 2, 'depth', 'height')) or (self.是(k - 1, 'to') and 'level' in 集)):
                yield ('述', None, (('屬', '水深', v),))
        塊 = [w for w in _詞['小塊'] if w in 集]
        if 塊 and v0(量們) and 認得('切', 塊) and (集 & {'cut', 'cuts', 'divided', 'divides'} or (集 & {'cover', 'covers'} and 集 & {'tiles', 'tile'})):
            名 = 'cubes' if 'cubes' in 塊 else 'squares' if 'squares' in 塊 or 'square' in 集 else None
            if 名:
                yield ('切', next((w for w in 塊 if w not in ('square', 'squares')), 名), 名, 量們[0][1])
        圍 = [w for w in _詞['圍物'] if w in 集]
        if len(圍) >= 1 and (不滿 := self.圍哪裡(字們)) is not None:
            空 = 量們[0][1] if len(量們) == 1 and 量們[0][1][1] is None else None
            if not 量們 or (空 and (空[2] is None or 空[2][3] == 1)):
                if 不滿 or 認得('圍', [*圍, self.圍對]):
                    yield ('圍', 圍[0], 不滿, 空, self.圍對)

    def 圍哪裡(self, 字們):
        if not set(字們) & {'around', 'along', 'surrounds', 'enclose', 'encloses'}:
            return False if set(字們) & {'needed', 'need', 'needs', 'buy', 'use', 'used', 'required', 'is', 'uses', 'fence'} else None
        k = max((i for i, w in enumerate(字們) if w in ('around', 'along', 'surrounds', 'enclose', 'encloses')))
        if 字們[k] == 'along' or set(字們[max(0, k - 4):k]) & {'nearly', 'almost', 'partly', 'halfway', 'most', 'part', 'half'}:
            return True
        後 = [w for w in 字們[k + 1:] if w not in ('the', 'a', 'an', 'entire', 'whole', 'outside', 'edge', 'edges', 'of', 'perimeter', 'border', 'all', 'his', 'her', 'their', 'its', ',', 'rectangular', 'square', 'completely')]
        if not 後 or (後[0] == 'it' and len(後) == 1):
            return False
        if 後[0] == 'rest' and len(後) == 2:
            後 = 後[1:]
        if self.單句 and len(後) == 1:
            self.圍對 = _單數(後[0])
            return False
        return not (_是名(後[0]) in self.已有 and len(後) == 1)

    def 圖上(self, p):
        if self.是(p, 'on') and self.是(p + 1, 'the', 'a', 'this') and self.是(p + 2, 'map'):
            return p + 3
        return None

    def 句(self):
        n = len(self.記)
        出 = [事 for q, 事 in self._句(0) if q == n] or list(self.人做()) or list(self.黏())
        yield from 出

    def 人做(self):
        n = len(self.記)
        for p in range(1, n):
            if any((x[0] != '字' for x in self.記[:p])):
                break
            if not any((self.串(p - len(w.split()), [w]) for w in _詞['做出'] if p >= len(w.split()))):
                continue
            頭 = [x[1] for x in self.記[:p]]
            if set(頭) & {'not', 'never', 'if', 'than', 'half', 'twice'} or not self.是(p, 'a', 'an', 'his', 'her', 'their', 'the'):
                continue
            for q, 誰 in self.物(p):
                if q == n and 誰['名'] and 誰['性']:
                    yield ('述', {**誰, '冠': 'a', '性': ()}, 誰['性'])
        for p in range(1, n):
            if self.是(p - 1, 'filled', 'fills', 'fill') and (not {x[1] for x in self.記[:p]} & {'half', 'partly', 'not'}) and all((x[0] == '字' for x in self.記)):
                for q, 誰 in self.物(p):
                    if self.是(q, 'with') and self.字(q + 1) in _詞['裝的'] and (q + 2 == n) and 誰['名']:
                        yield ('滿', 誰, F(1))
        for p in range(1, n):
            if self.是(p - 1, 'cuts', 'cut', 'makes', 'made'):
                for q, 誰 in self.物(p):
                    if 誰['性'] and 誰['名'] in ('hole', 'square', 'window') and self.串(q, ['in it', 'out of it', 'from it', 'out of the middle', 'in the middle', 'in the middle of it', 'in the center']) and (self.串(q, ['in it', 'out of it', 'from it', 'out of the middle', 'in the middle', 'in the middle of it', 'in the center'])[0] == n):
                        yield ('含', None, 誰)
        for q, 誰 in self.物(0):
            if 誰['性'] and 誰['名'] and (z := self.串(q, _詞['放著'])) and (z[0] == n):
                yield ('述', {**誰, '性': ()}, 誰['性'])

    def _句(self, p):
        q = p
        if (t := self.圖上(p)) is not None:
            q = t + self.是(t, ',')
        if self.是(p, 'a', 'the', 'this') and self.是(p + 1, 'map'):
            r = p + 2
            z = self.串(r, ['has a scale of', 'has scale', 'uses a scale of', 'uses the scale', 'is drawn to a scale of', 'is drawn at a scale of', 'scale is', "'s scale is", 'uses', 'has a scale where', 'has a scale in which', 'shows'])
            if z:
                yield from self.比例(z[0])
        if self.是(p, 'the') and (z := self.串(p + 1, ['scale of the map is', 'scale of a map is', 'map scale is', 'scale is', 'scale on the map is'])):
            yield from self.比例(z[0])
        yield from self.比例(q)
        for r, 誰 in [*self.物(q), *self.兩點(q)]:
            if 誰['名'] in _詞['線'] or 誰['名'] in ('點', None):
                圖 = q > p
                if (t := self.圖上(r)) is not None:
                    圖, r = (True, t)
                if self.是(r, *_詞['量']) and self.類(r + 1) == '量':
                    t = r + 2
                    if self.是(t, 'long', 'apart'):
                        t += 1
                    elif not self.是(r, 'measures', 'measure'):
                        continue
                    實 = False
                    if (u := self.圖上(t)) is not None:
                        圖, t = (True, u)
                    elif (z := self.串(t, ['in reality', 'in real life', 'on the ground'])):
                        實, t = (True, z[0])
                    if not (圖 and 實):
                        yield (t, ('線', 誰, '圖長' if 圖 else '實長', self.記[r + 1]))
        if (z := self.線格(q)):
            t, 誰, x = z
            if self.是(t, 'is') and self.類(t + 1) == '量':
                u = self.圖上(t + 2)
                yield (u if u is not None else t + 2, ('線', 誰, '圖長' if q > p or u is not None else x, self.記[t + 1]))
        if self.是(p, 'use', 'using', 'take', 'let') and self.是(p + 1, 'pi') and self.是(p + 2, '=', 'as', 'equal') and (self.類(p + 3) == '數'):
            yield (p + 4, ('π', self.記[p + 3][1]))
        if self.是(p, 'use') and self.類(p + 1) == '數' and self.是(p + 2, 'for', 'as') and self.是(p + 3, 'pi'):
            yield (p + 4, ('π', self.記[p + 1][1]))
        q = p + self.是(p, 'use')
        if self.類(q) == '量' and self.是(q + 1, 'equals', 'equal', '=', 'is') and (self.類(q + 2) == '量'):
            yield (q + 3, ('換算', self.記[q], self.記[q + 2]))
        for r, 誰 in self.物(p):
            if (z := self.串(r, [*_詞['裝'], 'is filled with', 'has'])):
                t = z[0]
                if self.類(t) == '量' and self.是(t + 1, 'of') and (self.字(t + 2) in _詞['裝的']):
                    yield (t + 3, ('述', 誰, (('屬', '水量', self.記[t]),)))
                if self.是(t, 'water') and self.類(t + 1) == '量' and self.是(t + 2, 'deep'):
                    yield (t + 3, ('述', 誰, (('屬', '水深', self.記[t + 1]),)))
                if z[1] in _詞['裝']:
                    for u, 塊 in self.物(t):
                        if 塊['冠'] in ('a', 'an', '數'):
                            yield (u, ('含', 誰, 塊))
            if self.是(r, 'is') and (z := self.串(r + 1, _詞['在裡面'])) and (誰['冠'] in ('a', 'an')):
                for u, 整 in self.物(z[0]):
                    yield (u, ('含', 整, 誰))
            if (z := self.串(r, _詞['在裡面'])) and 誰['冠'] in ('a', 'an'):
                for u, 整 in self.物(z[0]):
                    if self.是(u, 'has'):
                        for v, 性 in self.性們(u + 1):
                            yield (v, ('含', 整, {**誰, '性': 誰['性'] + tuple(性)}))
            if r == len(self.記) and 誰['性']:
                yield (r, ('述', {**誰, '性': ()}, tuple(誰['性'])))
        if self.是(p, 'the') and self.是(p + 1, 'water'):
            for r, 誰 in [(p + 2, None), *(self.物(p + 3) if self.是(p + 2, 'in') else ())]:
                if self.是(r, 'is') and self.類(r + 1) == '量' and self.是(r + 2, 'deep'):
                    yield (r + 3, ('述', 誰, (('屬', '水深', self.記[r + 1]),)))
        for r, 誰 in self.物(p):
            if self.是(r, 'has', 'have'):
                for t, 性 in self.性們(r + 1):
                    yield (t, ('述', 誰, tuple(性)))
                    if self.是(t, 'and'):
                        if self.是(t + 1, 'water') and self.類(t + 2) == '量' and self.是(t + 3, 'deep'):
                            yield (t + 4, ('述', 誰, (*性, ('屬', '水深', self.記[t + 2]))))
                        for u, 他 in self.物(t + 1):
                            if self.是(u, 'has'):
                                for v, 性2 in self.性們(u + 1):
                                    yield (v, ('兩', ('述', 誰, tuple(性)), ('述', 他, tuple(性2))))
            if self.是(r, 'is', 'are', 'measures', 'measure'):
                for t, 性 in self.尺寸(r + 1):
                    yield (t, ('述', 誰, tuple(性)))
                    if self.是(t, 'inside'):
                        yield (t + 1, ('述', 誰, tuple(性)))
        for r, 誰 in self.物(p):
            if (z := self.串(r, _詞['蓋'])) and self.類(z[0]) == '量' and (單 := self.記[z[0]][2]) and (單[3] in (2, 3)):
                yield (z[0] + 1, ('自大', 誰, self.記[z[0]]))
        if self.類(p) == '量':
            q = p + 1 + (2 if self.是(p + 1, 'of') and self.字(p + 2) in _詞['裝的'] else 0)
            if self.是(q, 'fill', 'fills'):
                for r, 誰 in self.物(q + 1):
                    yield (r, ('述', 誰, (('屬', '體積', self.記[p]),)))
        for r, 誰 in self.物(p):
            if (z := self.串(r, ['can hold', 'could hold', 'will hold', 'holds up to', 'can contain'])) and self.類(z[0]) == '量':
                t = z[0] + 1
                yield (t + 2 if self.是(t, 'of') and self.字(t + 1) in _詞['裝的'] else t, ('述', 誰, (('屬', '體積', self.記[z[0]]),)))
        if self.類(p) == '量':
            q = p + 1 + (2 if self.是(p + 1, 'of') and self.字(p + 2) in _詞['裝的'] else 0)
            if q > p + 1 and self.是(q, *_be) and self.是(q + 1, 'in', 'inside'):
                for r, 誰 in self.物(q + 2):
                    yield (r, ('述', 誰, (('屬', '水量', self.記[p]),)))
            if self.是(q, *_be) and self.記[p][2] and (self.記[p][2][3] == 3) and self.是(q + 1, 'filled', 'full', 'empty'):
                yield (q + 2, ('述', None, (('屬', '空' if self.是(q + 1, 'empty') else '水量', self.記[p]),)))
        if self.是(p, 'it') and self.是(p + 1, 'is') and (self.類(p + 2) == '量') and self.是(p + 3, 'around'):
            for r, 誰 in self.物(p + 4):
                yield (r, ('述', 誰, (('屬', '周長', self.記[p + 2]),)))
        if (z := self.串(p, _詞['一圈'])) and self.類(z[0]) == '量':
            yield (z[0] + 1, ('述', {'冠': 'it', '件': 1, '形': None, '名': None, '性': ()}, (('屬', '周長', self.記[z[0]]),)))
        for r, (誰, x) in self.格(p):
            if self.是(r, 'is', 'are', 'measures', 'equals'):
                後 = [(r + 2, [('屬', x, self.記[r + 1])])] if self.類(r + 1) == '量' else []
                if x == '底':
                    後 += [(t, 性) for t, 性 in self.尺寸(r + 1) if len(性) == 2]
                for t, 性 in 後:
                    yield (t, ('述', 誰, tuple(性)))
                    if self.是(t, 'and'):
                        for u, y in self.屬名(t + 1 + self.是(t + 1, 'its', 'the')):
                            u += self.是(u, 'is')
                            if self.類(u) == '量':
                                yield (u + 1, ('述', 誰, (*性, ('屬', y, self.記[u]))))
        if self.是(p, 'the') and self.是(p + 1, 'rest', 'remainder') and self.是(p + 2, *_be):
            for t, 種 in self.種類(p + 3 + self.是(p + 3, 'for')):
                yield (t, ('餘', 種))
            if self.是(p + 3, 'for') and p + 5 == len(self.記):
                yield (p + 5, ('餘', self.字(p + 4)))
        if self.類(p) == '量' and self.記[p][1] is None and (self.記[p][2] is None) and (self.字(p + 1) in _詞['小塊']):
            if all((x[0] == '字' and x[1] in _詞['塊數後'] for x in self.記[p + 2:])):
                yield (len(self.記), ('塊數', self.字(p + 1)))
        件 = int(self.記[p][1]) if self.類(p) == '數' else 1
        for r, 種 in self.種類(p + (件 > 1)):
            r += self.是(r, 'each')
            if (z := self.串(r, _詞['蓋'])):
                for t, 多, 底 in self.多少(z[0]):
                    yield (t, ('佔', 種, 件, 多, 底))
                    if (y := self.串(t, _詞['在裡面'])) and 底 is None:
                        for u, 整 in self.物(y[0]):
                            yield (u, ('佔', 種, 件, 多, 整 if 整['名'] else None))
                    if self.是(t, ',') and self.是(t + 1, 'or'):
                        for u, 多2, 底2 in self.多少(t + 2):
                            yield (u, ('兩', ('佔', 種, 件, 多, 底), ('同佔', 種, 多2, 底2)))
        for r, 多, 底 in self.多少(p):
            if self.是(r, *_be):
                for t, 什 in self.當什麼(r + 1):
                    yield (t, ('佔', 什[1], 1, 多, 底) if 什[0] == '種' else ('剩', 什[1], 多, 底))
            if self.是(r, 'remains', 'remain'):
                yield (r + 1, ('剩', None, 多, 底))
        if self.類(p) == '分' and (z := self.串(p + 1, ['its volume is filled', 'the volume is filled', 'the box is filled', 'the tank is filled', 'it is filled', 'its volume is full'])):
            yield (z[0], ('滿', None, self.記[p][1]))
        for r, 誰 in self.物(p):
            if self.是(r, 'is') and self.類(r + 1) == '分' and self.是(r + 2, 'full'):
                yield (r + 3, ('滿', 誰, self.記[r + 1][1]))
        for r, 誰 in self.物(p):
            if 誰['性'] and self.是(r, *_be) and (z := self.串(r + 1, ['laid without overlap', 'laid on it without overlap', 'placed on it without overlap', 'laid on it', 'placed in it', 'cut out', 'cut out of it', 'cut out of its center', 'cut from it', 'cut out of the middle', 'cut from its center', 'removed from it', 'removed'])):
                yield (z[0], ('含', None, 誰))

    def 比例(self, p):
        if self.類(p) == '數' and self.是(p + 1, ':', 'to') and (self.類(p + 2) == '數') and (self.記[p][1] > 0):
            yield (p + 3, ('比例', self.記[p + 2][1] / self.記[p][1]))
        甲後 = self.圖上(p + 1) or p + 1
        if self.類(p) == '量' and self.記[p][1] and (z := self.串(甲後, ['to', 'represents', 'represent', 'stands for', 'for every', 'for each', 'for', '=', 'equals', 'means', 'shows', 'is', 'corresponds to'])) and (self.類(z[0]) == '量'):
            甲, 乙 = (self.記[p], self.記[z[0]])
            if 乙[1] and 甲[2][3] == 乙[2][3] == 1 and (甲[2][2] == 乙[2][2]):
                t = z[0] + 1
                if (u := self.串(t, ['in reality', 'in real life', 'on the ground', 'of actual distance', 'of real distance'])):
                    t = u[0]
                yield (t, ('比例', 乙[1] * 乙[2][1] / (甲[1] * 甲[2][1]), 乙[2], 甲[2]))

    def 兩點(self, p):
        q = p + (self.類(p) == '數' and self.記[p][1] == 2) + self.是(p, 'the')
        q += self.是(p, 'the') and self.類(q) == '數'
        if q > p and self.字(q) in _詞['點']:
            yield (q + 1, {'冠': 'a' if self.類(p) == '數' else 'the', '件': 1, '形': None, '名': '點', '性': ()})

    def 線格(self, p):
        if not self.是(p, 'the', 'its', 'their'):
            return None
        它 = {'冠': 'it', '件': 1, '形': None, '名': None, '性': ()} if not self.是(p, 'the') else None
        q, 實 = (p + 1, None)
        while self.是(q, 'actual', 'real', 'true', 'map'):
            實, q = ('圖長' if self.是(q, 'map') else '實長', q + 1)
        誰 = 它
        if self.字(q) in _詞['線'] and self.是(q + 1, "'s", 'length', 'distance'):
            誰, q = ({'冠': 'the', '件': 1, '形': None, '名': self.字(q), '性': ()}, q + 1 + self.是(q + 1, "'s"))
            while self.是(q, 'actual', 'real'):
                實, q = ('實長', q + 1)
        if not self.是(q, 'length', 'distance'):
            return None
        q += 1
        if self.是(q, 'of') or self.是(q, 'between'):
            for t, 物 in [*self.物(q + 1), *self.兩點(q + 1)]:
                if 物['名'] in _詞['線'] or 物['名'] in ('點', None):
                    誰, q = (物, t)
                    break
            else:
                return None
        if (t := self.圖上(q)) is not None:
            return (t, 誰, '圖長')
        return (q, 誰, 實) if 實 else None

class _表:

    def __init__(self):
        self.件, self.值, self.倍, self.和, self.佔 = ([], {}, [], [], {})
        self.比例, self.比單, self.π, self.主, self.單們, self.制 = (None, None, None, None, [], None)
        self.缺, self.圍, self.切 = ([], None, None)
        self.所求 = None
        self.給 = []

    def 找(self, 誰, 屬=None):
        if 誰 is None:
            有 = [i for i, d in enumerate(self.件) if 屬 is None or self.會(i, 屬)]
            if len(有) > 1 and 屬 in ('面積', '剩'):
                有 = [i for i in 有 if not self.是塊(i)]
            if len(有) != 1:
                raise 不懂('沒說是誰的')
            return 有[0]
        if 誰['冠'] == 'it':
            if self.主 is None:
                raise 不懂('it 是誰')
            return self.主
        if 誰.get('件', 1) != 1:
            raise 不懂('好幾件')
        同 = [i for i, d in enumerate(self.件) if d['名'] == 誰['名']]
        if not 同 and 誰['名'] == 'floor' and (誰['冠'] == 'the'):
            同 = [i for i, d in enumerate(self.件) if d['名'] in _詞['有地板']]
        if 誰['冠'] in ('a', 'an', 'another', '數', None):
            if self.所求 == '問' and len(同) == 1:
                return 同[0]
            if 同 and self.所求 != '問':
                raise 不懂('又一個同名的')
            return self.新(誰)
        if len(同) == 1:
            return 同[0]
        if 同:
            raise 不懂('哪一個')
        if self.所求 == '問':
            raise 不懂('問的東西沒說過')
        return self.新(誰)

    def 是塊(self, i):
        return any((j == i for 佔 in self.佔.values() for j, *_ in 佔))

    def 新(self, 誰):
        名, 形 = (誰['名'], 誰['形'])
        類 = _圖形名.get(名) or 形 or ('線' if 名 in _詞['線'] and 名 not in _體面 or 名 == '點' else '長方' if 名 in _體面 else '塊')
        if 名 in _詞['體'] and 類 in ('圓', '三角'):
            raise 不懂('圓柱這種不會')
        self.件.append({'名': 名, '類': 類, '體': 名 in _詞['體'], '平': 名 in _詞['平的體']})
        return len(self.件) - 1

    def 會(self, i, x):
        類 = self.件[i]['類']
        if x in ('底面積', '底周', '表面積', '稜和', '空', '水深', '水量') and 類 == '長方':
            return self.件[i]['體'] or x == '水深' or x == '水量'
        if x == '稜和':
            return 類 == '正方體'
        if x == '周長' and self.件[i]['體'] and (not self.件[i].get('平')):
            return False
        if x in ('剩',):
            return 類 not in ('線', '正方體')
        if x in ('空', '水深', '水量'):
            return self.件[i]['體'] or 類 == '長方'
        if x in ('圖長', '實長'):
            return 類 == '線'
        return any((x in re.findall('[^\\s=+\\-*/()\\d.π]+', 式) for 式 in _公式[類])) or (類 == '塊' and x == '面積')

    def 記(self, i, x, v):
        x = '面積' if x == '底面積' else x
        名, d = (v[1], self.件[i])
        if x == '底' and d['類'] == '長方':
            raise 不懂('底是什麼')
        if x == '面積' and v[2] and (v[2][3] != 2) or (not self.會(i, x) and x != '剩'):
            if d['類'] == '塊' and x in ('長', '寬'):
                d['類'] = '長方'
            else:
                raise 不懂(f"{d['名']} 沒有 {x}")
        if v[2] and v[2][3] != _屬維.get(x, 1):
            raise 不懂('單位對不上')
        self.放((i, x), v)

    def 放(self, 格, v):
        單 = v[2]
        if v[1] is None:
            if not isinstance(self.所求, str):
                raise 不懂('描述句沒有空格')
            self.所求 = (格, 單)
            return
        if v[1] <= 0:
            raise 不懂('不是正數')
        self.看單位(單)
        w = v[1] * 單[1] ** 單[3]
        if self.值.get(格, w) != w:
            raise 不懂('同一格兩個數')
        self.值[格] = w
        self.給.append(格)

    def 看單位(self, 單):
        if self.制 not in (None, 單[2]):
            raise 不懂('公制英制混用')
        self.制 = 單[2]
        self.單們.append(單)

    def 剩格(self, i):
        份 = self.佔.get(i, [])
        if not 份:
            raise 不懂('還沒有東西佔掉')
        格 = (i, f'剩{len(份)}')
        if not any((z[1][0] == 格 for z in self.和)):
            self.和.append(((i, '面積'), [格, *[self.總塊(j, 件) for j, 件, _ in 份]]))
        return 格

    def 總塊(self, j, 件):
        if 件 == 1:
            return (j, '面積')
        格 = (j, '全部')
        if not any((z[0] == 格 for z in self.倍)):
            self.倍.append((格, (j, '面積'), F(件)))
        return 格

    def 整塊(self, 底):
        if isinstance(底, dict):
            return self.找(底)
        有 = [i for i, d in enumerate(self.件) if d['類'] in ('長方', '正方', '圓', '三角') and (not d['體'] or d.get('平')) and (not self.是塊(i))]
        if len(有) != 1:
            raise 不懂('佔的是哪一塊')
        return 有[0]

    def 收(self, 事):
        類 = 事[0]
        if 類 == '兩':
            self.收(事[1])
            self.收(事[2])
        elif 類 == '述':
            self.述(事[1], 事[2])
        elif 類 == '比例':
            if self.比例 is not None or 事[1] <= 0 or 事[1] == 1:
                raise 不懂('兩個比例')
            self.比例, self.比單 = (事[1], dict(zip(('實長', '圖長'), 事[2:])))
        elif 類 == 'π':
            self.π = 事[1]
        elif 類 == '換算':
            甲, 乙 = (事[1], 事[2])
            if 甲[1] is None or 乙[1] is None or 甲[1] * 甲[2][1] ** 甲[2][3] != 乙[1] * 乙[2][1] ** 乙[2][3]:
                raise 不懂('換算對不上')
        elif 類 == '線':
            _, 誰, x, v = 事
            if v[2] and v[2][3] != 1:
                raise 不懂('單位對不上')
            線們 = [i for i, d in enumerate(self.件) if d['類'] == '線']
            if 誰 is None or 誰['冠'] == 'it':
                if len(線們) != 1:
                    raise 不懂('哪一條')
                i = 線們[0]
            else:
                i = self.找(誰)
            if self.件[i]['類'] != '線':
                raise 不懂('不是一條線')
            self.主 = i
            self.放((i, x), v)
        elif 類 == '佔':
            self.佔地(*事[1:])
        elif 類 == '同佔':
            _, 種, 多, 底 = 事
            j = next((i for i, d in enumerate(self.件) if d['名'] == 種))
            整 = self.找(底) if isinstance(底, dict) else self.整塊(None)
            if self.佔.get(整):
                raise 不懂('佔兩次')
            self.佔[整] = [(j, 1, 種)]
            self.倍.append(((j, '面積'), (整, '面積'), 多[1]))
            self.給.append(('倍', len(self.倍) - 1))
        elif 類 == '自大':
            _, 誰, v = 事
            if any((d['類'] != '線' and d['名'] != 誰['名'] for d in self.件)):
                raise 不懂('佔別人的')
            self.述(誰, (('屬', '面積' if v[2][3] == 2 else '體積', v),))
        elif 類 == '剩':
            _, 種, 多, 底 = 事
            if 多[0] != '量':
                raise 不懂('剩下幾分之幾')
            self.放(self.剩問(None if 底 == '剩' else 底, 種), 多)
        elif 類 == '含':
            _, 整, 塊 = 事
            i = self.整塊(整)
            if self.件[i]['體']:
                raise 不懂('箱子裡的東西')
            k = self.主
            j = self.新(塊)
            if self.件[j]['類'] == '線':
                self.件[j]['類'] = '塊'
            for z in 塊['性']:
                self.記(j, z[1], z[2])
            self.佔.setdefault(i, []).append((j, 塊['件'], self.件[j]['名']))
            self.主 = i if k is None else k
        elif 類 == '滿':
            i = self.找(事[1]) if 事[1] else self.找(None, '空') if self.主 is None else self.主
            if not self.件[i]['體'] or not 0 < 事[2] <= 1:
                raise 不懂('幾分滿')
            self.倍.append(((i, '水量'), (i, '體積'), 事[2]))
            self.給.append(('倍', len(self.倍) - 1))
        elif 類 == '缺口':
            i = self.整塊(None)
            self.缺.append((格 := (i, f'缺{len(self.缺)}')))
            self.放(格, 事[1])
        elif 類 == '環':
            i = self.整塊(None)
            if (i, '環寬') in self.值 or self.件[i]['類'] != '長方':
                raise 不懂('兩圈')
            self.件.append({'名': 事[1], '類': '塊', '體': False})
            j = len(self.件) - 1
            self.放((i, '環寬'), 事[2])
            self.和.append(((i, '外面積'), [(i, '面積'), (j, '面積')]))
        elif 類 == '切':
            _, 名, 形, v = 事
            i = self.整塊(None) if 形 == 'squares' else self.找(None, '體積')
            if self.切 or any((d['名'] == _單數(名) for d in self.件)):
                raise 不懂('切兩次')
            self.件.append({'名': _單數(名), '類': '正方' if 形 == 'squares' else '正方體', '體': False})
            j = len(self.件) - 1
            self.放((j, '邊'), v)
            self.切 = (i, j, '面積' if 形 == 'squares' else '體積')
        elif 類 == '圍':
            _, 物, 不滿, 空, *_x = 事
            i = self.整塊(None)
            if 不滿:
                self.圍 = '不滿'
            elif self.圍 is None:
                self.圍 = 物
            if 空:
                if self.圍 == '不滿':
                    raise 條件不夠('圍的不是整塊')
                if 物 not in ('fence', 'fencing', self.圍):
                    raise 不懂('沒有拿它圍')
                self.放((i, '圍長'), 空)
        elif 類 == '塊數':
            if not self.切 or self.件[self.切[1]]['名'] != _單數(事[1]):
                raise 不懂('沒有切')
            self.所求 = ((self.切[1], '塊數'), None)
        elif 類 == '餘':
            i = self.整塊(None)
            if not self.佔.get(i):
                raise 不懂('還沒有東西佔掉')
            格 = self.剩格(i)
            self.件.append({'名': 事[1], '類': '塊', '體': False})
            j = len(self.件) - 1
            self.倍.append(((j, '面積'), 格, F(1)))
            self.佔[i].append((j, 1, 事[1]))
        else:
            raise 不懂(類)

    def 剩問(self, 誰, 種):
        i = self.整塊(誰 if isinstance(誰, dict) else None)
        份 = self.佔.get(i, [])
        if 種 and [z[2] for z in 份] != [種]:
            raise 不懂('扣掉哪一塊')
        return self.剩格(i)

    def 述(self, 誰, 性):
        if isinstance(誰, tuple):
            種 = _單數(誰[1])
            有 = [i for i, d in enumerate(self.件) if d['名'] == 種]
            if len(有) != 1:
                raise 不懂('沒有這一塊')
            i = 有[0]
        else:
            屬 = 性[0][1]
            i = self.找(誰, 屬 if not isinstance(屬, tuple) else '剩')
        if 誰 is not None and (not isinstance(誰, tuple)):
            for z in 誰['性']:
                self.記(i, z[1], z[2])
        for _, x, v in 性:
            if isinstance(x, tuple) or x == '剩':
                self.放(self.剩問({'冠': 'the', '名': self.件[i]['名'], '形': None}, x[1] if isinstance(x, tuple) else None), v)
            elif x == '空':
                if v[2] and v[2][3] != 3:
                    raise 不懂('單位對不上')
                self.和.append(((i, '體積'), [(i, '空'), (i, '水量')]))
                self.放((i, '空'), v)
            else:
                if x == '面積' and self.件[i]['體'] and (not self.件[i].get('平')):
                    raise 不懂('箱子的面積是哪一面')
                self.記(i, x, v)
        if not self.是塊(i) or self.主 is None:
            self.主 = i

    def 佔地(self, 種, 件, 多, 底):
        if 多[0] == '量' and 多[1] is None:
            有 = [i for i, d in enumerate(self.件) if d['名'] == 種 and self.是塊(i)]
            if len(有) != 1 or 件 != 1:
                raise 不懂('沒有這一塊')
            self.放((有[0], '面積'), 多)
            return
        同 = [i for i, d in enumerate(self.件) if d['名'] == 種]
        if 同:
            raise 不懂('又佔一次')
        整 = None
        if not isinstance(底, dict) and 多[0] == '量' and (not any((d['類'] in ('長方', '正方', '圓', '三角') for d in self.件))):
            pass
        else:
            整 = self.整塊(底 if isinstance(底, dict) else None)
        self.件.append({'名': 種, '類': '塊', '體': False})
        j = len(self.件) - 1
        if 多[0] == '量':
            if 多[2] and 多[2][3] != 2:
                raise 不懂('單位對不上')
            self.放((j, '面積'), 多)
        else:
            if not 0 < 多[1] <= 1 or 件 != 1:
                raise 不懂('佔的比例')
            右 = self.剩格(整) if 底 == '剩' else (整, '面積')
            self.倍.append(((j, '面積'), 右, 多[1]))
            self.給.append(('倍', len(self.倍) - 1))
        if 整 is not None:
            self.佔.setdefault(整, []).append((j, 件, 種))

    def 關係(self):
        出 = []
        for i, d in enumerate(self.件):
            有 = {x for e, x in [*self.值, *[z for r in self.倍 for z in r[:2]], *[z for r in self.和 for z in (r[0], *r[1])], self.所求[0]] if e == i}
            if d['名'] in _詞['直立'] and (not d['體']) and (d['類'] == '長方') and ('高' in 有) and ('長' not in 有) and (not {'體積', '水深', '水量'} & 有):
                出.append(('式', i, '面積=高*寬'))
                出.append(('式', i, '周長=2*(高+寬)'))
                continue
            for 式 in _公式[d['類']] + (_公式['箱'] if d['體'] and d['類'] == '長方' else ['稜和=12*邊'] if d['類'] == '正方體' else []):
                if d['體'] and (not d.get('平')) and 式.startswith('周長'):
                    continue
                if 'π' in 式:
                    if self.π is None:
                        continue
                    式 = 式.replace('π', str(self.π) if self.π.denominator == 1 else f'({self.π.numerator}/{self.π.denominator})')
                出.append(('式', i, 式))
            if d['類'] == '線' and self.比例:
                出.append(('倍', (i, '實長'), (i, '圖長'), self.比例))
            if i == self.所求[0][0] and self.所求[0][1] == '圍長':
                出.append(('和', (i, '周長'), [(i, '圍長'), *[z for z in self.缺 if z[0] == i]]))
        if self.切:
            i, j, x = self.切
            出.append(('積', (i, x), (j, x), (j, '塊數')))
        出 += [('倍', *z) for z in self.倍]
        出 += [('和', *z) for z in self.和]
        return 出

def _格們(r):
    if r[0] == '式':
        return [(r[1], x) for x in dict.fromkeys(re.findall('[^\\s=+\\-*/()\\d.]+', r[2]))]
    if r[0] == '倍':
        return [r[1], r[2]]
    if r[0] == '積':
        return [r[1], r[2], r[3]]
    return [r[1], *r[2]]

def _驗(r, 值):
    if r[0] == '倍':
        return 值[r[1]] == 值[r[2]] * r[3]
    if r[0] == '和':
        return 值[r[1]] == sum((值[z] for z in r[2]))
    if r[0] == '積':
        return 值[r[1]] == 值[r[2]] * 值[r[3]]
    左, 右 = r[2].split('=')
    return 值[r[1], 左] == _算(右, r[1], 值)

def _算(式, i, 值):
    import ast

    def 走(n):
        if isinstance(n, ast.Constant):
            return F(str(n.value))
        if isinstance(n, ast.Name):
            return 值[i, n.id]
        a, b = (走(n.left), 走(n.right))
        return a + b if isinstance(n.op, ast.Add) else a - b if isinstance(n.op, ast.Sub) else a * b if isinstance(n.op, ast.Mult) else a / b
    return 走(ast.parse(式, mode='eval').body)

def _推(r, 缺, 值):
    if r[0] == '倍':
        return 值[r[2]] * r[3] if 缺 == r[1] else 值[r[1]] / r[3]
    if r[0] == '積':
        return 值[r[2]] * 值[r[3]] if 缺 == r[1] else 值[r[1]] / 值[r[3] if 缺 == r[2] else r[2]]
    if r[0] == '和':
        return sum((值[z] for z in r[2])) if 缺 == r[1] else 值[r[1]] - sum((值[z] for z in r[2] if z != 缺))
    左, 右 = r[2].split('=')
    if 缺[1] == 左:
        return _算(右, r[1], 值)
    目 = 值[r[1], 左]
    f = lambda v: _算(右, r[1], {**值, 缺: F(v)})
    次 = len(re.findall(f'(?<![^\\s=+\\-*/()\\d.]){缺[1]}(?![^\\s=+\\-*/()\\d.])', 右)) if '+' not in 右 else 1
    if 次 == 1:
        b = f(0)
        k = f(1) - b
        return (目 - b) / k if k else None
    k = 目 / f(1)
    for 根 in (round(float(k) ** (1 / 次) * 1000),):
        if F(根, 1000) ** 次 == k:
            return F(根, 1000)
    return None

def 挖空(問: str) -> list[str]:
    問 = re.sub('[?.!\\s]+$', '', 問.strip())
    問 = re.sub('(?i), (in [a-z ]+),', ' \\1', 問)
    U = '(?:(?:square|cubic) )?[a-zA-Z]+'
    單 = ''
    if (m := re.search(f'(?i),? in ({U})$', 問)):
        if _記號(f'¿ {m[1]}') == [('量', None, None)] or (len(_記號(f'¿ {m[1]}')) == 1 and _記號(f'¿ {m[1]}')[0][2]):
            單, 問 = (' ' + m[1], 問[:m.start()])
    出 = []
    if (m := re.match("(?i)^(?:find|calculate|compute|determine|work out|what is|what's|what are|what was) (.+)$", 問)):
        出.append(f'{m[1]} is ¿{單}')
        if (n := re.match(f'(?i)^(.+? (?:length|distance|area|volume|height|depth|width)) in ({U}) (of .+|between .+|on .+)$', m[1])):
            出.append(f'{n[1]} {n[3]} is ¿ {n[2]}')
        if (n := re.match('(?i)^(the (?:area|length|distance)) (?:that is |which is )?(on the map|left|remaining|.*)$', m[1])):
            出.append(f'¿ {n[2]}' if n[2].lower() in ('left', 'remaining') else f'¿{單} is {n[2]}')
        if (n := re.match('(?i)^(the .+?) (on the map)$', m[1])):
            出.append(f'{n[1]} is ¿{單} {n[2]}')
    if (m := re.match('(?i)^how (long|wide|high|tall|deep|far apart) (?:is|are|was|were) (it|they|(?:the|its|a) .+?)( on the map| in reality| in real life)?$', 問)):
        形 = m[1].lower().replace('far ', '')
        出.append(f"{m[2]} {('are' if 形 == 'apart' else 'is')} ¿{單} {形}{m[3] or ''}")
    if (m := re.match(f'(?i)^how (?:far|long) is (it around .+|one (?:edge|side)|(?:one|a|each) (?:full |complete )?(?:lap|trip|side|edge)\\b.*)$', 問)):
        出.append(m[1].replace('it around', f'it is ¿{單} around', 1) if m[1].startswith('it') else f'its side is ¿{單}' if re.search('(?:edge|side)$', m[1]) else re.sub('(?i)^one', 'a', m[1]) + f' is ¿{單}')
    if (m := re.match(f'(?i)^how many ({U})(?: of ([a-z]+))? (fills? .+|(?:can|could|will) (it|the [a-z]+) hold(?: when full)?)$', 問)):
        尾 = f' of {m[2]}' if m[2] else ''
        出.append(f'{m[4]} can hold ¿ {m[1]}{尾}' if m[4] else f'¿ {m[1]}{尾} {m[3]}')
    if (m := re.match(f'(?i)^how many ({U}) (long|wide|high|tall|deep|apart) (?:is|are) (it|they|(?:the|its) .+?)( on the map| in reality)?$', 問)):
        出.append(f"{m[3]} is ¿ {m[1]} {m[2]}{m[4] or ''}")
    if (m := re.match(f'(?i)^how many ({U})(?: of ([a-z ]+?))? (is|are|remains?|do|does|can) (.+)$', 問)):
        空, 種, 動, 後 = (f'¿ {m[1]}', m[2], m[3].lower(), m[4])
        if 動 in ('do', 'does', 'can') and (not (動 == 'can' and re.search('(?i)\\b(?:hold|contain)$', 後))):
            if (n := re.match('(?i)^((?:the|it|its|they)\\b.*?) (cover|take up|occupy|hold|contain|have)$', 後)):
                出.append(f'{n[1]} {n[2]} {空}' + (f' of {種}' if 種 else ''))
        else:
            頭 = f'{空} of {種}' if 種 and 種.split()[0].lower() in ('the', 'it', 'its') else 空
            出.append(f'{頭} {動} {後}')
            if 種 and 種.lower() in _詞['裝的']:
                出.append(f'{空} of {種} {動} {後}')
    if (m := re.match('(?i)^(?:how much|what)(?: of the)?(?: [a-z]+)? (?:area|space|land)(?: of (?:the )?[a-z]+)? (is|are|was|remains?)(?: (.+))?$', 問)):
        出.append(f"¿{單} {('is' if m[1].startswith('remain') and m[2] else m[1])} {m[2] or ''}".strip())
    塊 = '|'.join(_詞['小塊'])
    if (m := re.match(f'(?i)^how many ({塊}) (.+)$', 問)):
        出.append(f'¿ {m[1]} {m[2]}')
    if (m := re.match(f'(?i)^how many (?:such |small |square )?({塊}) (.+)$', 問)):
        出.append(f'¿ {m[1]} {m[2]}')
    if (m := re.match(f"(?i)^how (?:many ({U}) of|much|many) ({'|'.join(_詞['圍物'])}) (.+)$", 問)):
        出.append(f"¿ {m[1] or ''} of {m[2]} {m[3]}" if m[1] else f'¿{單} of {m[2]} {m[3]}')
    if (m := re.match(f"(?i)^how long is the ({'|'.join(_詞['圍物'])})( around .+)?$", 問)):
        出.append(f"¿{單} of {m[1]} needed{m[2] or ''}")
    if (m := re.match(f"(?i)^(?:what is the )?(?:total )?length of (?:the )?({'|'.join(_詞['圍物'])})( .+)?$", 問)):
        出.append(f"¿{單} of {m[1]} needed{m[2] or ''}")
    if (m := re.match(f'(?i)^how many ({U}) is ((?:its|the) (?:volume|area|perimeter)(?: of the [a-z]+)?)$', 問)):
        出.append(f'{m[2]} is ¿ {m[1]}')
    if (m := re.match(f'(?i)^how many ({U}) of ([a-z]+) (?:did (?:he|she|they) (?:use|pour in|need)|were (?:poured in|used|needed)|is that)$', 問)):
        出.append(f'it contains ¿ {m[1]} of {m[2]}')
    if (m := re.match('(?i)^how much space does (it|(?:a|the) [a-z ]+?) take up$', 問)):
        出.append(f'its volume is ¿{單}' if m[1].lower() == 'it' else f'the volume of {m[1]} is ¿{單}')
    if (m := re.match('(?i)^how much of ((?:the|its) [a-z]+) (is|are|was|remains?)(?: (.+))?$', 問)):
        出.append(f"¿{單} of {m[1]} {('is' if m[2].startswith('remain') else m[2])} {m[3] or 'left'}")
    if (m := re.match('(?i)^(?:how much|what)(?: [a-z]+)? area (?:does|do|will) (.+?) (cover|take up|occupy)$', 問)):
        出.append(f'{m[1]} {m[2]} ¿{單}')
    if (m := re.match('(?i)^how much (water|space) (?:is|are) (?:in (?:it|the [a-z]+))$', 問)):
        出.append(f'it contains ¿{單} of {m[1]}')
    return 出

def _讀進(表, s):
    import copy
    好 = {}
    人名 = {w.lower() for w in re.findall('(?<=[a-z,] )[A-Z][a-z]+', s)}
    if (m := re.match(f"(?:Mrs? |Ms |Dr |Uncle |Aunt |Coach )?([A-Z][a-z]+) (?:{'|'.join(_詞['人的動作'])})\\b", s.replace('.', '', 1) if re.match('(?:Mrs?|Ms|Dr)\\.', s) else s)):
        人名 |= {m[1].lower(), 'mr', 'mrs', 'ms', 'dr', 'coach'}
    for 事 in _句(_記號(s), [d['名'] for d in 表.件], 人名).句():
        新 = copy.deepcopy(表)
        try:
            新.收(事)
        except 不懂:
            continue
        好.setdefault(repr((新.件, sorted(新.值.items(), key=repr), 新.倍, 新.和, 新.比例, 新.π, 新.所求)), 新)
    if len(好) != 1:
        raise 不懂(('讀不出：' if not 好 else '有兩種讀法：') + s[:60])
    return next(iter(好.values()))

def _讀描述(表, s):
    try:
        return _讀進(表, s)
    except 不懂 as e:
        因 = e
    if (m := re.match('(?i)^(.+ ([a-z]+)), (?:which|that) ((?:is|has|measures) .+?)$', s)):
        try:
            return _讀描述(_讀描述(表, f'The {m[2]} {m[3]}.'), m[1])
        except 不懂:
            pass
    if (m := re.match('(?i)^(.+ around (?:a|an|the|his|her|their) (?:[a-z]+ )*?([a-z]+)) (?:which|that) ((?:is|has|measures) .+?)$', s)):
        try:
            return _讀描述(_讀描述(表, f'The {m[2]} {m[3]}.'), m[1])
        except 不懂:
            pass
    for m in re.finditer('(?i),? (?:and|but|while)(?: then)? |, |; ', s):
        try:
            return _讀描述(_讀描述(表, s[:m.start()]), s[m.end():])
        except 不懂:
            continue
    raise 因

def 建表(句們) -> _表:
    表 = _表()
    for s in 句們:
        表 = _讀描述(表, s)
    return 表

def 問表(表, 問) -> _表:
    import copy
    底 = copy.deepcopy(表)
    底.所求 = '問'
    好 = {}
    for s in 挖空(問):
        try:
            新 = _讀進(底, s)
        except 不懂:
            continue
        if isinstance(新.所求, tuple) and len(新.件) == len(表.件) and (新.值 == 表.值):
            好.setdefault(repr(新.所求[0]), 新)
    if len(好) != 1:
        raise 不懂('問句讀不出' if not 好 else '問句兩種讀法')
    return next(iter(好.values()))

def 連(表):
    求 = 表.所求[0]
    值, 源 = (dict(表.值), {})
    剩 = 表.關係()
    動 = True
    while 動:
        動 = False
        for r in list(剩):
            缺 = [z for z in dict.fromkeys(_格們(r)) if z not in 值]
            if len(缺) > 1:
                continue
            剩.remove(r)
            動 = True
            if not 缺:
                if not _驗(r, 值):
                    raise 不懂('數字對不起來')
                continue
            v = _推(r, 缺[0], 值)
            if v is None:
                raise 不懂('開不盡')
            if v <= 0:
                raise 不懂('佔的比整塊大')
            值[缺[0]] = v
            源[缺[0]] = r
    if 求 not in 值:
        raise 不懂('推不到所求')
    if 表.切:
        i, j, x = 表.切
        邊們 = [值.get((i, y)) for y in (('長', '寬') if x == '面積' else ('長', '寬', '高'))]
        if 表.件[i]['類'] != '長方':
            邊們 = [值.get((i, '邊'))]
        if None in 邊們 or any(((b / 值[j, '邊']).denominator != 1 for b in 邊們)):
            raise 不懂('切不剛好')
    到, 堆, 關 = (set(), [求], [])
    while 堆:
        z = 堆.pop()
        if z in 到:
            continue
        到.add(z)
        if z in 源 and 源[z] not in 關:
            關.append(源[z])
            堆 += [y for y in _格們(源[z]) if y != z]
    群 = {求[0]}
    動 = True
    while 動:
        加 = {z[0] for r in 表.關係() if {z[0] for z in _格們(r)} & 群 for z in _格們(r)} - 群
        if 表.切 and {*表.切[:2]} & 群:
            加 |= {*表.切[:2]} - 群
        加 |= {k for i, 份 in 表.佔.items() for k in (i, *(z[0] for z in 份)) if ({i} | {z[0] for z in 份}) & 群} - 群
        動 = bool(加)
        群 |= 加
    for g in 表.給:
        件們 = {z[0] for z in 表.倍[g[1]][:2]} if g[0] == '倍' else {g[0]}
        if not 件們 & 群:
            raise 不懂('有數跟所求沒關係')
    if 表.比例 and 表.件[求[0]]['類'] != '線':
        raise 不懂('有數沒用到')
    return 關

def _出單位(表):
    格, 單 = 表.所求
    if 格[1] == '塊數':
        return ('', F(1), None, 0)
    維 = _屬維.get('剩' if 格[1].startswith('剩') else 格[1], 1)
    if 單 is not None:
        if 單[3] != 維 or (表.制 not in (None, 單[2]) and 單[2] != 表.制):
            raise 不懂('問的單位對不上')
        return 單
    if 格[1] in (表.比單 or ()):
        return 表.比單[格[1]]
    候 = {u[:3] for u in 表.單們 if u[3] == 維} or {u[:3] for u in 表.單們}
    if len(候) != 1:
        raise 不懂('沒說用什麼單位')
    u = next(iter(候))
    return (*u, 維)

def 讀(讀者, 句們) -> str | None:
    句們 = list(句們)
    尾 = []
    while len(句們) > 2 and re.match('(?i)^use\\b', 句們[-1]) and (not 句們[-1].endswith('?')):
        尾.append(句們.pop())
    問 = 句們.pop() if 句們 else ''
    if (m := re.match('(?i)^(using pi = [\\d.]+), (.+)$', 問)):
        尾.append(m[1])
        問 = m[2]
    文 = ' '.join(句們)
    if not re.search('\\d', 文 + 問) or not any((_單位(w.lower()) for w in re.findall('[A-Za-z]+', 文 + ' ' + 問))):
        return '不歸'
    讀者.尺寸因 = None
    try:
        表 = 問表(建表([*句們, *尾]), 問)
        關 = 連(表)
        單 = _出單位(表)
    except 條件不夠 as e:
        讀者.尺寸因 = str(e)
        return f'【規則守門】都讀懂了，條件不夠（{e}）'
    except 不懂 as e:
        讀者.尺寸因 = str(e)
        return '不歸'
    return _寫(讀者, 表, 關, 單)

def _寫(讀者, 表, 關, 單):
    import 圖形
    簿 = 讀者.簿
    物 = 簿.物號('長')
    格號 = {}

    def 號(z):
        if z not in 格號:
            格號[z] = n = 簿.新量名('屬')
            簿.量名[n] = 表.值.get(z)
        return 格號[z]
    for r in 關:
        for z in _格們(r):
            號(z)
        if r[0] == '倍':
            簿.事實.append(('比較', f'R{len(簿.事實)}', 0, 號(r[1]), 號(r[2]), 物, '倍', r[3]))
        elif r[0] == '積':
            簿.事實.append(('比較', f'R{len(簿.事實)}', 0, 號(r[1]), 號(r[2]), 物, '倍', 號(r[3])))
        elif r[0] == '和':
            簿.事實.append(('加總', f'R{len(簿.事實)}', 0, 號(r[1]), [號(z) for z in r[2]]))
        else:
            左, 右 = r[2].split('=')
            名 = {z[1]: 號(z) for z in _格們(r)}
            舊 = 簿.問
            if not 圖形._交_圖形(簿, {'式': 右, '值': {}, 'π': None, '後倍': F(1), '求': 左, '量表': 名, '未知': list(名)}, None):
                return '不歸'
            簿.事實.append(('比較', f'R{len(簿.事實)}', 0, 名[左], 簿.問, 物, '倍', F(1)))
            簿.問 = 舊
    簿.量名['圖形所求'] = None
    簿.事實.append(('比較', 'W幾何問', 0, '圖形所求', 號(表.所求[0]), 物, '倍', 1 / 單[1] ** 單[3]))
    簿.問 = '圖形所求'
    return None

def 接(題: str, 因們: list | None=None) -> dict | None:
    import 描述搬到前面
    import 題文正規
    import 每句出事實
    from 交模擬算 import 算一張表, 轉成分數
    if len(題) > 700:
        return None
    讀者 = 每句出事實._讀者()
    句們 = [x for x in 題文正規.切句(描述搬到前面.照題(re.sub('(?i)((?:^|(?<=[.!?]) )(?:find|calculate|determine) [^.?!]*(?:\\.\\d[^.?!]*)*)\\.$', '\\1?', re.sub('\\s+', ' ', 題.strip())))) if x]
    for k in range(len(句們) - 1, 0, -1):
        if re.search('\\b(?:Mrs?|Ms|Dr)\\.$', 句們[k - 1]):
            句們[k - 1:k + 1] = [句們[k - 1] + ' ' + 句們[k]]
    因 = 讀(讀者, 句們) if 句們 else '不歸'
    if 因 and 因 != '不歸':
        return {'判': '拒', '答': None, '因': 因, '表': '', '來源': '尺寸圖', '類': '規則守門', '單位': None}
    if 因:
        if 因們 is not None:
            因們.append(getattr(讀者, '尺寸因', None))
        return None
    表 = 讀者.簿.輸出(None)[1] + '\n# 題給的量都讀進來了：' + ' '.join(re.findall('\\d+(?:\\.\\d+)?(?:/\\d+)?', 題.replace(',', '')))
    果 = 算一張表(表)
    值 = 轉成分數(果.get('值')) if 果.get('判') == '答' else None
    if 值 is None or 值 <= 0:
        return None
    import 共用線
    return {'判': '答', '答': 共用線._寫(值), '因': '', '表': 表, '來源': '尺寸圖', '類': '答', '共用線': '尺寸圖', '單位': None}
if __name__ == '__main__':
    import sys
    for 題 in sys.argv[1:]:
        因 = []
        z = 接(題, 因)
        print(題, '\n→', (z or {}).get('答'), 因)
