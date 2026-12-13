# -*- coding: utf-8 -*-
import re
from fractions import Fraction
_數 = '(\\d+(?:\\.\\d+)?)'
_長單 = '(?:millimet(?:er|re)s?|centimet(?:er|re)s?|met(?:er|re)s?|inch(?:es)?|feet|foot|yards?|mm|cm|m|in\\.|ft)'
_方 = {'north': (0, 1), 'south': (0, -1), 'east': (1, 0), 'west': (-1, 0)}
_面向 = {'front': (0, -1, 0), 'back': (0, 1, 0), 'right': (1, 0, 0), 'left': (-1, 0, 0), 'top': (0, 0, 1), 'bottom': (0, 0, -1)}
_面名 = {v: k for k, v in _面向.items()}

def _F(s):
    return Fraction(s)

class 盒:

    def __init__(self, dx, dy, dz, x=0, y=0, z=0):
        self.d = [Fraction(dx), Fraction(dy), Fraction(dz)]
        self.p = [Fraction(x), Fraction(y), Fraction(z)]
        self.標 = {}

    def 轉z(self, 順):
        self.d[0], self.d[1] = (self.d[1], self.d[0])
        for k, (x, y, z) in self.標.items():
            self.標[k] = (y, -x, z) if 順 else (-y, x, z)

    def 翻(self):
        for k, (x, y, z) in self.標.items():
            self.標[k] = (x, -y, -z)

    def 立起(self):
        i = max(range(3), key=lambda k: self.d[k])
        if i != 2:
            餘 = [self.d[k] for k in range(3) if k != i]
            self.d = [餘[0], 餘[1], self.d[i]]
            self.標 = {}
        return True

    def 放倒在(self, a, b):
        邊 = list(self.d)
        for v in (a, b):
            if v not in 邊:
                return False
            邊.remove(v)
        self.d = [Fraction(a), Fraction(b), 邊[0]]
        self.平面不定 = Fraction(a) != Fraction(b)
        self.標 = {}
        return True

    def 面積(self, 面):
        dx, dy, dz = self.d
        if 面 in ('front', 'back'):
            return dx * dz
        if 面 in ('left', 'right'):
            return dy * dz
        return dx * dy

    def 頂(self):
        return self.p[2] + self.d[2]

def _句們(q):
    return [s.strip() for s in re.split('(?<=[.?!])\\s+(?=[A-Z])', q.strip()) if s.strip()]

def _盒說(s):
    低 = s.lower()
    單們 = {re.sub('(?:es|s|\\.)$', '', u).replace('centimetre', 'centimeter').replace('centimeter', 'cm').replace('inch', 'in').replace('millimeter', 'mm').replace('meter', 'm') for u in re.findall('\\d\\s*(' + _長單 + ')\\b', 低)}
    if len(單們) > 1:
        return None
    軸 = {}
    for m in re.finditer(_數 + '\\s*' + _長單 + '?\\s*(?:from\\s+)?(?P<w>long|wide|high|tall|deep|left to right|side to side|front to back|top to bottom|bottom to top)\\b', 低):
        w = m.group('w')
        k = 0 if w in ('long', 'left to right', 'side to side') else 1 if w in ('wide', 'deep', 'front to back') else 2
        軸[k] = _F(m.group(1))
    if len(軸) == 3:
        return [軸[0], 軸[1], 軸[2]]
    m = re.search(_數 + '\\s*' + _長單 + '?\\s*(?:by|x|×)\\s*' + _數 + '\\s*' + _長單 + '?\\s*(?:by|x|×)\\s*' + _數, 低)
    if m:
        return [_F(m.group(1)), _F(m.group(2)), _F(m.group(3))]
    return None

def _觀察題(句們):
    人, 朝, 物 = (None, None, {})
    位 = {}
    for s in 句們[:-1]:
        m = re.fullmatch('([A-Z][a-z]+) (?:is facing|faces|is looking|looks) (north|south|east|west)\\.', s)
        if m:
            人, 朝 = (m.group(1), _方[m.group(2)])
            位.setdefault(人, (0, 0))
            continue
        m = re.fullmatch('(?:A|An|The) ([a-z]+) is (?:directly |due )?(?:to the )?(north|south|east|west) of ([A-Z][a-z]+)\\.', s)
        if m and m.group(3) in 位:
            px, py = 位[m.group(3)]
            dx, dy = _方[m.group(2)]
            物[m.group(1)] = (px + dx * 10, py + dy * 10)
            continue
        m = re.fullmatch('([A-Z][a-z]+) (?:then )?turns (right|left|around)\\.', s)
        if m and m.group(1) == 人 and 朝:
            x, y = 朝
            朝 = (y, -x) if m.group(2) == 'right' else (-y, x) if m.group(2) == 'left' else (-x, -y)
            continue
        m = re.fullmatch('([A-Z][a-z]+) (?:then )?(?:takes|steps|moves) (?:a|one|\\d+) steps? (?:to (?:his|her) (right|left)|(forward|backward))\\.', s)
        if m and m.group(1) == 人 and 朝:
            x, y = 朝
            v = {'right': (y, -x), 'left': (-y, x), 'forward': (x, y), 'backward': (-x, -y)}[m.group(2) or m.group(3)]
            px, py = 位[人]
            位[人] = (px + v[0], py + v[1])
            continue
        return None
    if not 人 or not 朝:
        return None
    q = 句們[-1]
    m = re.fullmatch("(?:Is the ([a-z]+) (?:now )?(?:to|on) ([A-Z][a-z]+)'s left or (?:on |to )?(?:his |her )?right|Where is the ([a-z]+) (?:now )?(?:relative to|compared to|from) ([A-Z][a-z]+)(?:'s point of view)?)\\?", q)
    if m:
        y名, 觀 = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
        if 觀 != 人 or y名 not in 物:
            return None
        ox, oy = 位[人]
        tx, ty = 物[y名]
        dx, dy = (tx - ox, ty - oy)
        fx, fy = 朝
        前, 右 = (dx * fx + dy * fy, dx * fy - dy * fx)
        if 前 != 0 and 右 != 0:
            if abs(前) == abs(右):
                return None
        if abs(右) >= abs(前):
            答 = 'right' if 右 > 0 else 'left'
        else:
            答 = 'in front' if 前 > 0 else 'behind'
        if m.group(1) and 答 not in ('left', 'right'):
            return None
        return {'文字答': 答, '過程': [f'短句：（空間模擬·觀察者）{人} 在 {位[人]}、面向 {朝}；{y名} 在 {物[y名]}；前 {前}、右 {右} → {答}']}
    m = re.fullmatch('Which direction is ([A-Z][a-z]+) (?:now )?facing(?: now)?\\?', q)
    if m and m.group(1) == 人:
        答 = next((k for k, v in _方.items() if v == 朝))
        return {'文字答': 答, '過程': [f'短句：（空間模擬·觀察者）{人} 面向 {答}']}
    return None

def _盒題(句們):
    b = None
    標名 = None
    疊們 = []
    for s in 句們[:-1]:
        低 = s.lower()
        if b is None:
            d = _盒說(s)
            if d:
                b = 盒(*d)
                continue
        if b is not None:
            m = re.search('\\bthe ([a-z]+) (?:face|side) (?:is )?(?:facing you|faces you|is in front|is on top|is on the (?:right|left))', 低)
            if m:
                標名 = m.group(1)
                面 = 'front' if 'facing you' in 低 or 'faces you' in 低 or 'in front' in 低 else 'top' if 'on top' in 低 else 'right' if 'right' in 低 else 'left'
                b.標[標名] = _面向[面]
                continue
            if re.search('\\b(?:rotate|rotates|rotated|turn|turns|turned|spin|spins|spun)\\b.*\\b(?:quarter turn|90 degrees|90°|a quarter)\\b', 低) and (not re.search('\\bupside\\b|\\bover\\b|\\bon its\\b', 低)):
                順 = not re.search('counter-?clockwise|anticlockwise|to the left', 低)
                if 'clockwise' not in 低 and 'to the right' not in 低 and 順 and b.標:
                    return None
                b.轉z(順)
                continue
            if re.search('\\bupside down\\b|\\bflip(?:s|ped)? it over\\b|\\bturn(?:s|ed)? it over\\b', 低):
                b.翻()
                continue
            if re.search('\\bstand(?:s)? it (?:up )?on (?:its|one) end\\b|\\blongest (?:edge|side) (?:is )?vertical\\b|\\bstand(?:s)? it upright\\b', 低):
                b.立起()
                continue
            m = re.search('\\blay(?:s)? it (?:down )?(?:flat )?on (?:its|the) ' + _數 + '\\s*' + _長單 + '?\\s*(?:by|x|×)\\s*' + _數 + '\\s*' + _長單 + '?\\s*(?:face|side)\\b', 低)
            if m:
                if not b.放倒在(_F(m.group(1)), _F(m.group(2))):
                    return None
                continue
            m = re.search('\\b(?:another|a second|a) box (?:that is )?' + _數 + '\\s*' + _長單 + '?\\s*(?:tall|high) is (?:placed|put|stacked|set) (?:on top of|on) (?:it|the first box)\\b', 低)
            if m:
                疊們.append(_F(m.group(1)))
                continue
        return None
    if b is None:
        return None
    q = 句們[-1].lower()
    首 = 句們[0].lower()
    for 名 in re.findall('\\b(?:the|its|this) ([a-z]+)\\b', q):
        if 名 not in ('face', 'side', 'edge', 'stack', 'tower', 'pile', 'table', 'front', 'back', 'top', 'bottom', 'right', 'left', 'height', 'area', 'volume', 'length', 'longest', 'shortest', 'longer', 'shorter', 'red', 'blue', 'green', 'first') and (not re.search('\\b' + 名 + '\\b', 首)):
            return None
    說 = [f'短句：（空間模擬·盒）三邊 左右 {b.d[0]}、前後 {b.d[1]}、上下 {b.d[2]}' + (f'；標記 {b.標}' if b.標 else '')]
    if 疊們:
        頂 = b.頂()
        for h in 疊們:
            頂 += h
        if re.search('\\bhow (?:tall|high) is the (?:stack|tower|pile)\\b|\\btotal height\\b', q):
            return {'值': 頂, '過程': 說 + [f'疊放：最高頂 z＝{頂}']}
        return None
    if re.search('\\b(?:longest|longer) (?:side|edge)\\b', q):
        return {'值': max(b.d), '過程': 說 + [f'長邊＝{max(b.d)}']}
    if re.search('\\b(?:shortest|shorter) (?:side|edge)\\b', q):
        return {'值': min(b.d), '過程': 說 + [f'短邊＝{min(b.d)}']}
    if re.search('\\bhow (?:tall|high) is (?:it|the [a-z]+)(?: now)?\\b|\\bwhat is (?:its|the) height now\\b', q):
        return {'值': b.d[2], '過程': 說 + [f'現在高＝dz＝{b.d[2]}']}
    if re.search('\\bvolume\\b', q):
        v = b.d[0] * b.d[1] * b.d[2]
        return {'值': v, '過程': 說 + [f'體積＝{v}（擺法不影響）']}
    m = re.search('\\barea of the (?:face|side) (facing you|in front|on (?:your|the) (?:right|left)|resting on the table|touching the table|on the bottom|on top)\\b|\\barea of the (front|back|top|bottom|right|left) (?:face|side)\\b', q)
    if m:
        w = m.group(1) or m.group(2)
        面 = 'front' if w in ('facing you', 'in front', 'front') else 'back' if w == 'back' else 'bottom' if w in ('resting on the table', 'touching the table', 'on the bottom', 'bottom') else 'top' if w in ('on top', 'top') else 'right' if 'right' in w else 'left'
        if 面 in ('front', 'back', 'left', 'right') and getattr(b, '平面不定', False):
            return None
        v = b.面積(面)
        return {'值': v, '過程': 說 + [f'{面} 面面積＝{v}']}
    m = re.search('\\bwhich (?:face|side) is (facing you|on top|on the bottom|on (?:your|the) right|on (?:your|the) left)(?: now)?\\b|\\bwhere is the ([a-z]+) (?:face|side) now\\b', q)
    if m and b.標:
        if m.group(2):
            if m.group(2) not in b.標:
                return None
            return {'文字答': _面名[b.標[m.group(2)]], '過程': 說 + [f'{m.group(2)} 面 → {_面名[b.標[m.group(2)]]}']}
        w = m.group(1)
        向 = _面向['front' if 'facing' in w else 'top' if 'top' in w else 'bottom' if 'bottom' in w else 'right' if 'right' in w else 'left']
        名 = [k for k, v in b.標.items() if v == 向]
        if len(名) != 1:
            return None
        return {'文字答': 名[0] + ' face', '過程': 說 + [f'朝 {向} 的標記面＝{名[0]}']}
    return None

def 解(q):
    句們 = _句們(q)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    if re.match('(?:It|He|She|They|This|That|Its)\\b', 句們[0]):
        return None
    return _觀察題(句們) or _盒題(句們)
方位詞表 = ('left', 'right', 'in front', 'behind')

def 解數(q):
    r = 解(q)
    if not r:
        return None
    if '值' in r:
        return r
    if r.get('文字答') in 方位詞表:
        return {'值': r['文字答'], '過程': r['過程'] + [f"文字答（方位詞表）：{r['文字答']}"]}
    return None
