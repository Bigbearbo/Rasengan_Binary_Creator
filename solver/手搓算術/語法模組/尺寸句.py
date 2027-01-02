# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 數詞
_詞 = json.loads((Path(__file__).resolve().parent / '尺寸圖.json').read_text(encoding='utf-8'))
_分字 = {w + s: F(1, n) for w, n in 數詞.分母值.items() for s in ('', 's')}
_數字 = {**數詞.一到(12), **數詞.十}
_詞['多邊'] = {w: int(e['換算']['值']) for e in json.loads((Path(__file__).resolve().parent / '知識庫' / '換算.json').read_text(encoding='utf-8'))['換算'] if e.get('語境') == '邊數' for w in e['詞'] if not w.endswith('s') and w not in ('square', 'rectangle')}
_be = ('is', 'are', 'was', 'were')

class 不懂(Exception):
    pass

class 條件不夠(Exception):
    pass

@lru_cache(None)
def 說尺寸的字(哪種: str):
    return _詞[哪種]

def 有大小的(原形: str) -> bool:
    return 原形 in _體面
_每邊幾長 = re.compile('(?i)(?P<方>\\bsquare(?: [a-z]+){0,4}?),? (?:measuring|that measures|that is|which is|which measures) (?P<量>\\d[\\d.]* [a-z]+)(?: long| wide)? (?:on|along) (?:each|every|a) (?:side|edge)(?=[,.]| (?:into|is|was|and)\\b)')

def 每邊說成邊長(題: str) -> str:
    return _每邊幾長.sub('\\g<方> with sides of \\g<量>', 題) if 'square' in 題.lower() else 題

def 圖形是哪種(原形: str) -> str:
    return _圖形名.get(原形) or _詞['形容'].get(原形) or ''

def 說多大的字(小的: bool) -> set:
    return {w for w, 性 in _詞['比大小'].items() if 性 == 'area' and (w in _詞['比較小']) is 小的}

def 是缺口(字: str) -> bool:
    return 字 in _詞['缺口']

def 是圍物(字: str) -> bool:
    return 字 in _詞['圍物']

def 圍名禁詞() -> tuple[str, ...]:
    return tuple(_詞.get('圍名禁', ()))

def _單位(w, 冪字=''):
    import 圖形
    if w in ('liter', 'liters', 'litre', 'litres', 'l', 'L'):
        return None if 冪字 else ('liter', F(100), 圖形._長度mm('cm')[1], 3)
    if w in ('milliliter', 'milliliters', 'millilitres', 'ml', 'mL'):
        return None if 冪字 else ('milliliter', F(10), 圖形._長度mm('cm')[1], 3)
    if w in ('unit', 'units'):
        return ('unit', F(1), '沒說單位', {'square': 2, 'cubic': 3}.get(冪字, 1))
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
    s = re.sub("\\b[A-Z][a-z]+'s (?=[a-z])", lambda m: 'the ' if m.start() else 'A ', s)
    s = re.sub(f'(?i)\\b(?:sheet|piece|slab|strip|block|tray|pan) of ([a-z]+)\\b', '\\1', s)
    s = re.sub('(?i)\\b(an?|the|his|her|this) ([a-z]+(?: [a-z]+)?) (?:that is |which is )?(?:shaped like an?|in the shape of an?) (rectangle|square|circle|triangle)\\b', lambda m: f"{m[1]} { {'rectangle': 'rectangular', 'circle': 'circular', 'triangle': 'triangular'}.get(m[3].lower(), m[3])} {m[2]}", s)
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
_別當名 = {w for k, v in _詞.items() if k not in ('體', '面', '塊', '鋪', '線', '圓', '三角', '正方', '正方體') for x in [*v, *(v.values() if isinstance(v, dict) else ())] for w in ([x] if isinstance(x, str) else x if isinstance(x, list) else [])}

@lru_cache(None)
def _型別(w):
    if not re.fullmatch('[a-z]{3,}', w) or w in _別當名 or w in _數字 or _單位(w):
        return ''
    from 詞網帳 import wn
    義 = wn.synsets(w, 'n')[:1]
    上 = {x.name() for s in 義 for p in s.hypernym_paths() for x in p}
    if any((x.name() in ('food.n.01', 'food.n.02') for s in wn.synsets(w, 'n')[:3] for p in s.hypernym_paths() for x in p)) and (not 上 & {'person.n.01', 'animal.n.01', 'plant.n.02', 'vegetable.n.01', 'container.n.01'}):
        return '面'
    if not 上 or 上 & {'person.n.01', 'animal.n.01', 'body_part.n.01', 'line.n.18', 'line.n.04'} or (wn.synsets(w, 'v') and (not 上 & {'container.n.01', 'plant.n.02', 'structure.n.01', 'building_material.n.01'})):
        return ''
    return '體' if 'container.n.01' in 上 else '鋪' if 上 & {'plant.n.02', 'vegetable.n.01', 'building_material.n.01'} else '面' if 上 & {'artifact.n.01', 'food.n.02', 'food.n.01', 'land.n.04', 'location.n.01', 'biome.n.01'} else ''

class _名單(frozenset):
    類們 = ()

    def __new__(cls, 字們, *類們):
        我 = super().__new__(cls, 字們)
        我.類們 = 類們
        return 我

    def __contains__(self, w):
        return super().__contains__(w) or (isinstance(w, str) and bool(self.類們) and (w not in _原表) and (_型別(w) in self.類們))
_原表 = frozenset((w for k in ('體', '面', '塊', '鋪', '線', '圓', '三角', '正方', '正方體') for w in _詞[k]))
_體面 = _名單([*_詞['體'], *_詞['面']], '體', '面')
_詞['體'], _詞['塊'], _詞['鋪'] = (_名單(_詞['體'], '體'), _名單(_詞['塊']), _名單(_詞['鋪'], '鋪'))
_圖形名 = {**{w: '圓' for w in _詞['圓']}, **{w: '三角' for w in _詞['三角']}, **{w: '正方' for w in _詞['正方']}, **{w: '正方體' for w in _詞['正方體']}}

def _單數(w):
    if w.endswith(('ches', 'shes', 'xes', 'sses')):
        return w[:-2]
    if w.endswith(('okies', 'ownies', 'ovies')):
        return w[:-1]
    if w.endswith('ies'):
        return w[:-3] + 'y'
    return w[:-1] if len(w) > 1 and w.endswith('s') and (not w.endswith(('ss', 'grass'))) else w

def _是名(w):
    return w and next((x for x in (w, _單數(w)) if x in _體面 or x in _詞['塊'] or x in _圖形名 or (x in _詞['線'])), None)

def 單位單數(w):
    return _單數(w)

def v0(量們):
    return 1 <= len(量們) <= 2 and all((x[1][1] is not None and x[1][2] and (x[1][2][3] == 1) for x in 量們)) and (len({(x[1][1], x[1][2]) for x in 量們}) == 1)

def 拆法(s):
    出 = []
    if (m := re.match('(?i)^(.+ ([a-z]+)), (?:which|that) ((?:is|has|measures) .+?)$', s)):
        出.append((f'The {m[2]} {m[3]}.', m[1]))
    if (m := re.match('(?i)^(.+ around (?:a|an|the|his|her|their) (?:[a-z]+ )*?([a-z]+)) (?:which|that) ((?:is|has|measures) .+?)$', s)):
        出.append((f'The {m[2]} {m[3]}.', m[1]))
    if (m := re.match('^(.+?),? with (an? [\\d.]+[- ][a-z]+ (?:gate|opening|gap|entrance))\\.?$', s)):
        出.append((f'{m[1]}.', f'It has {m[2]}.'))
    if (m := re.match('^(?:[A-Z][a-z]+|(?:An?|The) [a-z]+|He|She|They) (?:cuts?|divides?) (an? (?:[\\d.]+[- ][a-z]+ by|rectangular|square) .+?),? into (.+)$', s)):
        出.append((f"A{(m[1][1:] if m[1][:2] != 'an' else m[1][1:])}.", f'It is cut into {m[2]}'))
    出 += [(s[:m.start()], s[m.end():]) for m in re.finditer('(?i),? (?:and|but|while)(?: then)? |, |; ', s)]
    return 出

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
            if w in ('rectangular', 'triangular') and 次 and re.fullmatch('[a-z]{3,}', 次) and (次 not in _詞['黏字']['通']) and (次 not in _詞['體類別']) and (not _是名(次)) and (次 not in _詞['略形容']) and (次 not in _詞['形容']):
                形 = _詞['形容'][w]
                q += 1 + bool(re.fullmatch('[a-z]{3,}', self.字(q + 2) or '') and self.字(q + 2) not in _詞['黏字']['通'] and (not self.是(q + 2, *_詞['量'], *_be, 'into', 'that', 'which', 'covers')))
                break
            if w in _詞['形容'] and 次 and (_是名(次) or 次 in _詞['略形容'] or 次 in _詞['形容']):
                形 = _詞['形容'][w]
                q += 1
                continue
            if w == 'sheet' and 次 == 'cake' or (_是名(w) and 次 and _是名(次) and (w not in _圖形名)):
                q += 1
                continue
            if w in _詞['略形容'] and 次 and (_是名(次) or 次 in _詞['略形容'] or 次 in _詞['形容']):
                q += 1
                continue
            break
        w = self.字(q)
        名 = w and self.名(w)
        if not 名 and w and (形 in ('長方', '三角') or len(前性) == 2) and re.fullmatch('[a-z]{3,}', w) and (w not in _詞['黏字']['通']) and (w not in _詞['體類別']):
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
                有 = {y for _, y, _ in 出}
                if self.是(q + 1, 'deep') and '高' in 有:
                    if len((餘 := ({'長', '寬'} - 有))) != 1:
                        return
                    x = 餘.pop()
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
        if len(self.記) > 2 and self.是(0, 'each', 'every', 'one') or self.記[:1] == [('數', F(1))]:
            件 = self.字(1)
            if 件 and self.是(2, 'is') and self.是(3, 'a') and (len(量們) == 1) and (量們[0][1][1] is not None) and 量們[0][1][2] and (量們[0][1][2][3] == 1):
                餘 = [x[1] for x in self.記[4:] if x[0] == '字']
                if 餘 and 'square' in 餘 and all((w in ('square', 'with', 'sides', 'side', 'of', 'a', 'length', 'edges', 'long') for w in 餘)):
                    yield ('切', 件, 'squares', 量們[0][1])
                    return
        if 集 & set(_詞['缺口']) and self.記[0][0] == '數' and (self.記[0][1] == 1):
            self.記 = [('字', 'a'), *self.記[1:]]
            yield from self.黏()
            return
        if any((x[0] in ('數', '分') for x in self.記)):
            return
        if len(量們) == 1:
            k, v = 量們[0]
            維 = v[2][3] if v[2] else None
            缺 = [w for w in _詞['缺口'] if w in 集]
            if v[1] is not None and 維 == 1 and 缺 and 認得('缺口') and (not 集 & {'long', 'from', 'each'}):
                if self.字(k + 1) in 缺 or (self.是(k + 1, 'wide') and self.字(k + 2) in 缺) or (self.是(k - 1, 'of', 'is') and self.字(k - 2) in 缺 and (k + 1 == len(self.記) or self.是(k + 1, 'wide', 'for'))) or (self.字(k - 1) in 缺 and self.是(k + 1, 'wide') and ('no' in 集)) or (self.是(k + 1, 'wide') and (k >= 2 and any((self.字(j) in 缺 for j in (k - 2, k - 3))))) or (self.是(k - 1, 'occupies', 'up') and self.字(k + 1) == 'of' and ('boundary' in 集)):
                    yield ('缺口', v)
            環 = [w for w in _詞['環物'] if w in 集]
            if v[1] is not None and 維 == 1 and (len(環) == 1) and (not 缺) and 集 & {'around', 'surrounds', 'surrounded'} and (not 集 & {'inside', 'long', 'half'}) and 認得('環', 環) and (self.是(k + 1, 'wide', 'thick') or self.字(k + 1) == 環[0]):
                yield ('環', 環[0], v)
            if v[1] is not None and 維 == 1 and ('water' in 集) and 認得('水深') and (self.是(k + 1, 'deep') or (self.是(k + 1, 'high') and 集 & {'water'} and ('until' in 集)) or (self.是(k - 1, 'of') and self.是(k - 2, 'depth', 'height')) or (self.是(k - 1, 'to', 'is') and 'level' in 集) or (self.是(k - 1, 'to') and 集 & {'fill', 'fills', 'filled'})):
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
            elif len(量們) == 1:
                k, v = 量們[0]
                長句 = self.是(k + 1, 'long') or (self.是(k + 1, 'in') and self.字(k + 2) in _詞.get('圍量長', ())) or self.字(k - 1) in _詞.get('圍量長', ()) or (self.是(k + 1, 'of') and self.字(k + 2) in 圍)
                if v[1] is not None and v[2] and (v[2][3] == 1) and 集 & {'around', 'surrounds', 'surrounded', 'enclose', 'encloses'} and (not 集 & set(_詞.get('圍禁', ()))) and 長句 and (不滿 or 認得('圍', [*圍, self.圍對, *_詞.get('圍量長', ())])):
                    yield ('圍', 圍[0], 不滿, v, self.圍對)

    def 圍哪裡(self, 字們):
        if not set(字們) & {'around', 'along', 'surrounds', 'enclose', 'encloses'}:
            return False if set(字們) & {'needed', 'need', 'needs', 'buy', 'bought', 'use', 'used', 'required', 'is', 'uses', 'fence'} else None
        k = max((i for i, w in enumerate(字們) if w in ('around', 'along', 'surrounds', 'enclose', 'encloses')))
        if 字們[k] == 'along' or set(字們[max(0, k - 4):k]) & {'nearly', 'almost', 'partly', 'halfway', 'most', 'part', 'half'}:
            return True
        斷 = set(_詞.get('圍斷', ()))
        尾 = 字們[k + 1:]
        止 = next((i for i, w in enumerate(尾) if w in 斷), len(尾))
        後 = [w for w in 尾[:止] if w not in ('the', 'a', 'an', 'entire', 'whole', 'outside', 'edge', 'edges', 'of', 'perimeter', 'border', 'all', 'his', 'her', 'their', 'its', ',', 'rectangular', 'square', 'completely')]
        if not 後 or (後[0] == 'it' and len(後) == 1):
            return False
        if 後[0] == 'rest' and len(後) == 2:
            後 = 後[1:]
        部分 = {'side', 'sides', 'half', 'part', 'section', 'portion', 'length', 'width', 'top', 'bottom'}
        整名 = 1 <= len(後) <= 3 and (not set(後) & 部分)
        if self.單句 and (len(後) == 1 or (整名 and any((x[0] != '字' for x in self.記)))):
            self.圍對 = _單數(後[-1])
            return False
        return not (整名 and _是名(後[-1]) in self.已有)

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
            if set(頭) & {'not', 'never', 'if', 'than', 'half', 'twice', 'each', 'every', 'without', 'except', 'unless', 'until', 'no'} or (self.是(p - 1, 'has') and _是名(頭[-2] if len(頭) > 1 else '')) or (not self.是(p, 'a', 'an', 'his', 'her', 'their', 'the')):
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
        是數 = lambda k: self.類(k) in ('數', '分')
        if (z := self.串(p, _詞['圓周率前'])) and 是數(z[0]):
            yield (z[0] + 1, ('π', self.記[z[0]][1]))
        if self.是(p, 'use', 'using', 'take') and 是數(p + 1) and (z := self.串(p + 2, _詞['圓周率後'])):
            yield (z[0], ('π', self.記[p + 1][1]))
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
        if self.是(p, 'the') and (z := self.串(p + 1, _詞['繞一圈多長'])):
            for r, 誰 in self.物(z[0]):
                if self.是(r, *_be) and self.類(r + 1) == '量':
                    yield (r + 2, ('述', 誰, (('屬', '周長', self.記[r + 1]),)))
        if self.是(p, 'it') and self.是(p + 1, 'is') and (self.類(p + 2) == '量') and self.是(p + 3, 'around'):
            for r, 誰 in self.物(p + 4):
                yield (r, ('述', 誰, (('屬', '周長', self.記[p + 2]),)))
        if (z := self.串(p, _詞['一圈'])) and self.類(z[0]) == '量':
            yield (z[0] + 1, ('述', {'冠': 'it', '件': 1, '形': None, '名': None, '性': ()}, (('屬', '周長', self.記[z[0]]),)))
        for r, 誰 in self.物(p):
            if self.是(r, 'is') and self.是(r + 1, 'a') and self.是(r + 2, 'rectangle', 'square'):
                for t, 性 in [*self.尺寸(r + 3), *(self.性們(r + 4) if self.是(r + 3, 'with') else ())]:
                    if len(性) == (2 if self.是(r + 2, 'rectangle') else 1):
                        yield (t, ('述', {**誰, '形': '長方' if self.是(r + 2, 'rectangle') else '正方'}, tuple(性)))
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
            pass
        z = p + 2
        if self.是(p, 'the') and self.是(p + 1, 'rest', 'remainder') and self.是(p + 2, 'of'):
            z = next((r for r, 誰 in self.物(p + 3) if self.是(r, *_be)), z)
        if self.是(p, 'the') and self.是(p + 1, 'rest', 'remainder') and self.是(z, *_be):
            p0, p = (p, z - 2)
            for t, 種 in self.種類(p + 3 + self.是(p + 3, 'for')):
                yield (t, ('餘', 種))
            if p + 4 == len(self.記) and _是名(self.字(p + 3)):
                yield (p + 4, ('餘', self.字(p + 3)))
            if self.是(p + 3, 'for') and p + 5 == len(self.記):
                yield (p + 5, ('餘', self.字(p + 4)))
            p = p0
        if self.類(p) == '量' and self.記[p][1] is None and (self.記[p][2] is None) and (self.字(p + 1) in _詞['小塊'] or _單數(self.字(p + 1) or '') in self.已有):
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
