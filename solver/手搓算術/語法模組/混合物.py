# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '混合物.json').read_text(encoding='utf-8'))
_單位表 = {'ml': ('容', F(1)), 'milliliter': ('容', F(1)), 'millilitre': ('容', F(1)), 'l': ('容', F(1000)), 'liter': ('容', F(1000)), 'litre': ('容', F(1000)), 'gram': ('重', F(1)), 'g': ('重', F(1)), 'kilogram': ('重', F(1000)), 'kg': ('重', F(1000)), 'gallon': ('加', F(1)), 'cup': ('杯', F(1)), 'ounce': ('盎', F(1)), 'pint': ('品', F(1)), 'quart': ('夸', F(1)), 'pound': ('磅', F(1)), 'ton': ('噸', F(1))}
_單 = '(?:milliliters?|millilitres?|ml|liters?|litres?|l|grams?|g|kilograms?|kg|gallons?|cups?|ounces?|pints?|quarts?|pounds?|tons?)'
_量 = re.compile(f'(?<![\\w./])(?P<n>\\d+(?:\\.\\d+)?|\\d+/\\d+|x)[ -]?(?P<u>{_單}|amt)\\b(?! \\d)', re.I)
_英分 = {'half': F(1, 2), 'one half': F(1, 2), 'one third': F(1, 3), 'a third': F(1, 3), 'two thirds': F(2, 3), 'a quarter': F(1, 4), 'one quarter': F(1, 4), 'three quarters': F(3, 4), 'one fourth': F(1, 4), 'a fourth': F(1, 4), 'three fourths': F(3, 4), 'one fifth': F(1, 5), 'a fifth': F(1, 5), 'two fifths': F(2, 5), 'three fifths': F(3, 5), 'four fifths': F(4, 5), 'one tenth': F(1, 10), 'a tenth': F(1, 10)}
_成 = '(?:x%|\\d+(?:\\.\\d+)?(?: ?%| percent)|\\d+/\\d+|' + '|'.join(sorted(_英分, key=len, reverse=True)) + ')'
_其餘 = '*'

class _不懂(Exception):
    pass

def _比(s: str):
    s = s.lower().strip()
    if s == 'x%':
        return None
    if (m := re.match('(\\d+(?:\\.\\d+)?) ?(?:%|percent)', s)):
        return F(m[1]) / 100
    return _英分[s] if s in _英分 else F(s)

@lru_cache(maxsize=None)
def _動(名: str) -> re.Pattern:
    import 概念詞
    出 = set()
    特 = {'put': ['put'], 'drink': ['drank', 'drunk'], 'take': ['took', 'taken'], 'eat': ['ate', 'eaten'], 'spill': ['spilt', 'spilled', 'spills', 'spilling'], 'drain': ['drained'], 'boil': ['boiled'], 'draw': ['drew', 'drawn'], 'give': ['gave', 'given'], 'throw': ['threw', 'thrown'], 'sell': ['sold'], 'lose': ['lost', 'loses', 'losing'], 'hold': ['held'], 'have': ['has', 'had'], 'be': ['is', 'are', 'was', 'were'], 'begin': ['began'], 'make': ['made', 'makes'], 'buy': ['bought'], 'dry': ['dries', 'dried']}
    for v in _表[名]:
        頭, _, 尾 = v.partition(' ')
        for w in {頭, *概念詞.詞形(頭), *特.get(頭, [])}:
            if 尾 in ('in', 'out', 'off', 'away', 'up', 'into'):
                出.add(f'{re.escape(w)}(?: [a-z0-9%.]+){{0,6}} {尾}' if 尾 != 'into' else f'{re.escape(w)}(?: [a-z0-9%.]+){{0,6}} (?:in)?to')
            else:
                出.add(re.escape(f'{w} {尾}'.strip()))
    return re.compile('\\b(?:' + '|'.join(sorted(出, key=len, reverse=True)) + ')\\b')

@lru_cache(maxsize=1)
def _動詞頭() -> frozenset:
    import 概念詞
    return frozenset((w for k in ('加進', '倒出', '蒸發', '合起來', '裝著') for v in _表[k] for w in {v.split()[0], *概念詞.詞形(v.split()[0])})) | {'spilt', 'drank', 'drawn', 'drew', 'threw', 'gave', 'took', 'sold', 'lost', 'puts', 'pours', 'putting', 'pouring', 'is', 'are', 'was', 'were', 'has', 'had'}

def _名(s: str) -> str | None:
    詞 = []
    for w in re.findall('[a-z]+|[^a-z ]', s.lower()):
        if not w.isalpha() or w in _表['不是成分'] or w in _停 or (w in _表['混在一起的']) or (w in _表['容器']):
            break
        if w in _表['修飾'] and (not 詞):
            continue
        詞.append(w)
        if len(詞) == 2:
            break
    if not 詞 or 詞[0] in _動詞頭():
        return None
    if len(詞) == 2 and 詞[1] in _動詞頭():
        詞 = 詞[:1]
    return ' '.join(詞)
_停 = {'with', 'from', 'into', 'for', 'then', 'so', 'until', 'when', 'after', 'before', 'altogether', 'left', 'remain', 'remains', 'does', 'do', 'did', 'must', 'should', 'will', 'can', 'now', 'there', 'it', 'they', 'at', 'all', 'both', 'would', 'need', 'needs', 'has', 'have', 'if', 'per', 'out', 'away', 'be', 'been', 'being', 'its', 'his', 'her', 'their', 'he', 'she', 'you', 'we', 'makes', 'make', 'while', 'but', 'evenly', 'thoroughly', 'together', 'inside', 'again', 'first', 'second', 'other', 'another', 'same', 'only', 'also', 'concentration', 'percentage', 'content', 'amount', 'amounts', 'through'}

def _去底(x: str) -> str:
    頭, _, 尾 = x.partition(' ')
    return 頭 if 尾 in _表['底'] else x

def _合(名: str, 有: dict) -> list:
    if 名 in 有:
        return [名]
    if _去底(名) in 有:
        return [_去底(名)]
    return [k for k in 有 if k != _其餘 and ' ' not in 名 and (k.split()[-1] == 名)]

def _份們(s: str) -> list:
    ms = list(_量.finditer(s))
    出 = []
    for i, m in enumerate(ms):
        後 = s[m.end():ms[i + 1].start() if i + 1 < len(ms) else len(s)]
        u = m['u'].lower()
        d = {'V': None if m['n'] == 'x' else F(m['n']), '單': re.sub('s$', '', u) if len(u) > 1 else u, '比': {}, '純': None, '用': 0}
        for p in re.finditer(f'(?<![\\w/])(?P<p>{_成})(?: of (?:it|the [a-z]+|this [a-z]+) (?:is|was|are))?(?: (?:pure|fresh))?[ -](?P<x>[a-z][a-z ]*)', 後):
            x = _名(p['x'])
            if not x:
                raise _不懂
            d['比'][_去底(x)] = _比(p['p'])
            d['用'] += 1
        if not d['比'] and (k := (re.match(' of (?P<x>[a-z][a-z ]*)', 後) or re.match(' (?P<x>[a-z][a-z ]*)', 後))):
            d['純'] = _名(k['x'])
        出.append(d)
    return 出

class _簿:

    def __init__(self):
        self.名, self.行, self.比名, self.要正, self.要非負 = ({}, [], [], [], [])

    def 點(self, 字: str) -> str:
        k = f'n{len(self.名) + 1}'
        self.名[k] = re.sub('\\W+', '_', '其餘' if 字 == _其餘 else 字)
        return k

    def 定(self, a, v: F):
        self.行.append(f't0 量({a}, 液, {v})')

    def 倍(self, a, b, k):
        self.行.append(f't0 比較({a}, {b}, 液, 倍 {k})')

    def 和(self, 整, 部):
        self.行.append(f"t0 加總({', '.join((f'{x}.液' for x in [整, *部]))})")

    def 幾成(self) -> str:
        self.比名.append(f'k{len(self.比名) + 1}')
        return self.比名[-1]

    def 表(self, 問們) -> str:
        return '\n'.join([f'名 {k} = {字} ; 量' for k, 字 in self.名.items()] + ['名 液 = 液體 ; 物'] + [f'量 {k} = ?' for k in self.比名] + self.行 + [f'問 {x}' for x in 問們])

def _占(s: str, 整名=()):
    if re.search('\\bequal', s):
        if (m := (re.search('\\bamounts? of ([a-z ]+?) and ([a-z ]+?) (?:is|are|become|be)\\b', s) or re.search('\\b([a-z]+) and ([a-z]+) (?:amounts? )?(?:is|are|become|be) equal', s))):
            return [('等', _名(m[1]), _名(m[2]))]
        if (m := re.search('\\bequal (?:to )?(?:the )?(?:amount of ([a-z ]+)|([a-z ]+?) amount)', s)):
            return [('等', None, _名(m[1] or m[2]))]
        raise _不懂
    ps = list(re.finditer(f'(?<![\\w/]){_成}(?![\\w/])', s))
    if not ps:
        raise _不懂
    出 = []
    混 = '|'.join([*_表['混在一起的'], *_表['容器'], *整名])
    for i, q in enumerate(ps):
        p, 後, 前 = (_比(q[0]), s[q.end():ps[i + 1].start() if i + 1 < len(ps) else len(s)], s[ps[i - 1].end() if i else 0:q.start()])
        x = None
        if (m := re.match(' of (?:it|(?:the|this|its) (?:[a-z]+ ){0,2}?[a-z]+) (?:is|be|are|was|will be) (?:now )?(?:made up of )?([a-z ]+?)$', 後.rstrip(' ,').removesuffix(' and'))):
            x = _名(m[1])
        elif (m := re.match(' of (?:it|(?:the|this|its) (?:[a-z]+ ){0,2}?[a-z]+) (?:does|do|will) ([a-z ]+?) make up', 後)):
            x = _名(m[1])
        elif re.match(f' of (?:the |its |this )?(?:[a-z]+ )?(?:{混})\\b', 後) or not re.match('[ -][a-z]', 後):
            if (m := (re.search('([a-z]+(?: [a-z]+)?) (?:is|be|are|makes? up|making up|to be|equals?|content is|concentration is|reaches)(?: only| exactly| now)? $', 前) or re.search('(?:make|get|have|bring|raise|reduce|lower) (?:the )?([a-z]+(?: [a-z]+)?) (?:to |content to |concentration to )?$', 前))):
                x = _名(re.sub('^(?:the|that|until|so) ', '', m[1]))
            if re.search('\\bit (?:makes? up|making up) $', 前):
                出.append(('it', p))
                continue
            if not x:
                if re.search('\\b(?:it|mixture|solution|drink|concentration)\\b[^.]*$', 前) and (not re.match('[ -][a-z]', 後)):
                    出.append((None, p))
                    continue
                raise _不懂
        else:
            x = _名(re.sub('^(?:is|are|will be) (?:now )?', '', 後.lstrip(' -')))
        if not x:
            raise _不懂
        出.append((x, p))
    return 出
_目標頭 = re.compile('\\b(?:so that|so the|in order to|to (?=make|get|reduce|raise|equal|produce|form|have|bring|lower|increase|obtain|create|become|dilute|be\\b)|until|such that|for (?=the [a-z]+ to be))')

def _事件切(句: str) -> list:
    if (m := re.match('(?:after|when|once|as) ([^,]+), (.+)$', 句)):
        return _事件切(m[1]) + _事件切(m[2])
    if _動('加進').search(句) and _動('倒出').search(句) and re.search(' and (?=\\d)', 句):
        頭, 尾 = re.split(',? and (?=\\d)', 句, maxsplit=1)
        if not _動('加進').search(頭) or not _動('倒出').search(頭):
            return _事件切(頭) + _事件切(尾)
    動 = '|'.join((_動(k).pattern for k in ('加進', '倒出', '蒸發')))
    return [x.strip(' ,') for x in re.split(f',? (?:and )?then |,? and (?=the (?:rest|remainder)\\b)|,? (?:is|are) (?:heated|boiled|simmered|left)(?: [a-z ]+?)? until |, and (?=(?:{動}))| and (?=(?:{動}))|; |, (?=(?:mix|stir|shake|assuming)\\b)|(?<=mix), ', 句) if x.strip(' ,')]

class _帳:

    def __init__(self):
        self.簿, self.杯們, self.基, self.標, self.見, self.整名 = (_簿(), [], {}, set(), set(), set())
        self.事 = []
        self.未知 = None
        self.所求 = None

    @property
    def 杯(self):
        if len(self.杯們) != 1 or not self.杯們[0]['分']:
            raise _不懂
        return self.杯們[0]

    def 做(self, d: dict) -> dict:
        總 = self.簿.點(d['純'] or '一份')
        if d['V'] is not None:
            類, 倍 = _單位表[d['單']]
            if self.基.setdefault('類', 類) != 類:
                raise _不懂
            self.基['單們'] = self.基.get('單們', set()) | {d['單']}
            self.簿.定(總, d['V'] * 倍)
        else:
            self.要正(總)
        杯 = {'總': 總, '分': {}}
        if d['比']:
            self.分成(杯, list(d['比'].items()))
        elif d['純']:
            杯['分'] = {d['純']: 總}
        return 杯

    def 要正(self, a):
        self.簿.要正.append(a)

    def 分成(self, 杯, 比們, 原=_其餘):
        if any((p is None for _, p in 比們)) or (和 := sum((p for _, p in 比們))) > 1:
            raise _不懂
        for x, p in 比們:
            if not x:
                raise _不懂
            杯['分'][x] = self.簿.點(x)
            self.簿.倍(杯['分'][x], 杯['總'], p)
            self.標.add(x)
        if 和 < 1:
            杯['分'][_其餘 if 原 in 杯['分'] else 原] = self.簿.點(原)
        self.簿.和(杯['總'], list(杯['分'].values()))

    def 併(self, 甲, 乙) -> dict:
        新 = {'總': self.簿.點('合起來'), '分': dict(甲['分'])}
        if not 甲['分'] or not 乙['分']:
            raise _不懂
        self.簿.和(新['總'], [甲['總'], 乙['總']])
        for k, v in 乙['分'].items():
            if k not in 新['分'] and _去底(k) in 新['分']:
                k = _去底(k)
            if k in 新['分']:
                n = self.簿.點(k)
                self.簿.和(n, [新['分'][k], v])
                新['分'][k] = n
            elif k != _其餘 and any((x.split()[-1] == k or k.split()[-1] == x for x in 新['分'])):
                raise _不懂
            else:
                新['分'][k] = v
        return 新

    def 拿(self, 出總, 名=None, 倍=None) -> dict:
        杯, 簿 = (self.杯, self.簿)
        新 = {'總': 簿.點('剩下'), '分': dict(杯['分'])}
        簿.要非負.append(新['總'])
        簿.和(杯['總'], [新['總'], 出總])
        if 名:
            ks = _合(名, 杯['分'])
            if not ks and 名 == 'water' and (len(杯['分']) == 2) and (_其餘 in 杯['分']):
                ks = [_其餘]
            if len(ks) != 1:
                raise _不懂
            新['分'][ks[0]] = 簿.點(ks[0])
            簿.要非負.append(新['分'][ks[0]])
            簿.和(杯['分'][ks[0]], [新['分'][ks[0]], 出總])
            份 = {'總': 出總, '分': {ks[0]: 出總}}
        else:
            k = 倍 if 倍 is not None else 簿.幾成()
            if 倍 is None:
                簿.倍(出總, 杯['總'], k)
            份 = {'總': 出總, '分': {}}
            for c, a in 杯['分'].items():
                份['分'][c], 新['分'][c] = (簿.點(c), 簿.點(c))
                簿.要非負.append(新['分'][c])
                簿.倍(份['分'][c], a, k)
                簿.和(a, [新['分'][c], 份['分'][c]])
        self.杯們 = [新]
        self.事.append(('拿', 份))
        return 份

    def 加(self, 份):
        self.杯們 = [self.併(self.杯, 份)]
        self.事.append(('加', 份))

    def 量在(self, 名, 杯) -> str:
        ks = _合(名, 杯['分']) if 名 else []
        if not ks:
            raise _不懂
        return ' + '.join((f"{杯['分'][k]}.液" for k in ks)) if len(ks) == 1 else '(' + ' + '.join((f"{杯['分'][k]}.液" for k in ks)) + ')'

    def 一點(self, 名, 杯) -> str:
        ks = _合(名, 杯['分']) if 名 else []
        if not ks:
            raise _不懂
        if len(ks) == 1:
            return 杯['分'][ks[0]]
        n = self.簿.點(名)
        self.簿.和(n, [杯['分'][k] for k in ks])
        return n

    def 關係(self, s: str):
        杯 = self.杯
        for r in _占(s, self.整名):
            if r[0] == '等':
                甲 = r[1] or next(iter(self.未知['分']), None) if self.未知 else r[1]
                self.收(lambda 甲=甲, 乙=r[2]: self.簿.倍(self.一點(甲, 杯), self.一點(乙, 杯), 1))
                continue
            X, p = r
            if X == 'it':
                X = next(iter(self.未知['分'])) if self.未知 and len(self.未知['分']) == 1 else None
                if not X:
                    raise _不懂
            if X is None:
                if len(self.標) != 1:
                    raise _不懂
                X = next(iter(self.標))
            if p is None:
                self.問(f"100 * {self.量在(X, 杯)} / {杯['總']}.液", '%', f'{X} 占的')
            else:
                self.收(lambda X=X, p=p: self.簿.倍(self.一點(X, 杯), 杯['總'], p))

    def 收(self, 寫):
        if self.未知 is None:
            raise _不懂
        寫()
        self.未知 = None

    def 問(self, 式, 單, 說):
        if self.所求:
            raise _不懂
        self.所求 = (式, 單, 說)

    def 一句(self, s: str):
        s = s.strip(' .,')
        問 = re.search('(?<!\\w)x(?: ?(?:%|amt\\b)| [a-z]+\\b)', s) is not None and re.search('(?<!\\w)x\\b|(?<!\\w)x%', s) is not None
        目 = _目標頭.search(s)
        if 目:
            頭, 尾 = (s[:目.start()].strip(' ,'), s[目.end():])
            if re.search('\\b(?:poured|removed|added|taken|boiled|evaporated|mixed|drained|add|remove|evaporate|evaporates|need|needed|adds|removes|pour|pours|drain|mix|leak|leaks)\\b', 頭) is None and (not any((_動(k).search(頭) for k in ('加進', '倒出', '蒸發')))):
                raise _不懂
            self.事件(頭, 有關係=True, 問=問)
            if self.未知 is None:
                raise _不懂
            return self.關係(尾)
        數 = 問 or re.search(f'\\d|(?<![\\w]){_成}(?!\\w)', s)
        if not 數:
            return self.沒數(s)
        入, 出, 蒸, 合 = (_動(k).search(s) for k in ('加進', '倒出', '蒸發', '合起來'))
        if re.search('\\breplace\\w*\\b', s) or 入 or 出 or 蒸 or (合 and (self.杯們 or len(_份們(s)) > 1) and (not re.search('(?<!\\w)x%', s)) and (not (問 and _動('裝著').search(s)))):
            return self.事件(s, 問=問)
        self.狀態(s, 問)

    def 沒數(self, s):
        入, 出, 蒸, 合 = (_動(k).search(s) for k in ('加進', '倒出', '蒸發', '合起來'))
        if re.search('\\brest\\b|\\bremainder\\b', s):
            if (m := re.search('\\b(?:rest|remainder)(?: of (?:it|the [a-z]+))? (?:is|was) ([a-z ]+)$', s)) and (x := _名(m[1])) and (len(self.杯們) == 1) and (_其餘 in self.杯們[0]['分']):
                self.杯們[0]['分'][x] = self.杯們[0]['分'].pop(_其餘)
                return
            raise _不懂
        if len(self.杯們) > 1 and 合:
            杯 = self.杯們[0]
            for 乙 in self.杯們[1:]:
                杯 = self.併(杯, 乙)
            self.杯們 = [杯]
            return
        if re.search('\\bvolumes? (?:are |is )?add|^(?:assum|suppos)', s) or (合 and (not 入) and (not 出)) or (any((re.match(f'(?:[a-z]+ )*{w}', s) for w in _表['沒事的句'])) and (not (入 or 出 or 蒸))):
            return
        if (入 or 出 or 蒸) and (not re.search('\\b(?:all|any|enough|another|more|half)\\b', s)):
            return self.事件(s)
        if 入 or 出 or 蒸 or re.search('\\b(?:some|all|any|more|enough|another|replace\\w*)\\b', s):
            raise _不懂

    def 事件(self, s, 有關係=False, 問=False):
        s = s.strip(' ,')
        入, 出, 蒸, 合 = (_動(k).search(s) for k in ('加進', '倒出', '蒸發', '合起來'))
        if re.search('\\b(?:another|second|third|other|different|separate|empty) (?:' + '|'.join(_表['容器'][:-1]) + ')s?\\b', s):
            raise _不懂
        份們 = _份們(s)
        self.標 |= {x for d in 份們 for x in d['比']}
        if re.search('\\breplace\\w*\\b', s):
            m = re.search('\\breplaced? (?:it )?(?:by|with) (?:pure |plain |fresh )?([a-z]+)$|\\breplac\\w+ [^.]*? (?:by|with) (?:pure |plain |fresh )?([a-z]+)$', s)
            if not m or len(份們) != 1 or 份們[0]['比'] or 份們[0]['純'] or 問 or (not (x := _名(m[1] or m[2]))):
                raise _不懂
            self.查用完(s, 份們)
            出份 = self.做(份們[0])
            self.拿(出份['總'])
            return self.加({'總': 出份['總'], '分': {x: 出份['總']}})
        if not 份們 and (not re.search(f'\\d|(?<!\\w){_成}(?!\\w)', s)):
            份們 = [{'V': None, '單': 'amt', '比': {}, '純': self.動的(s), '用': 0}]
        x們 = [d for d in 份們 if d['V'] is None]
        if len(x們) > 1 or (x們 and len(份們) > 1):
            raise _不懂
        if x們 and 問 and (not 有關係):
            return self.回頭問(s, x們[0], '加' if 入 or not (出 or 蒸) else '拿')
        if x們 and self.未知 is not None:
            raise _不懂
        if x們 and 問:
            self.問(None, x們[0]['單'], '那一份')
        if 合 and len(份們) >= 2 and (not self.杯們):
            self.查用完(s, 份們)
            杯 = self.做(份們[0])
            for d in 份們[1:]:
                杯 = self.併(杯, self.做(d))
            self.杯們 = [杯]
            return
        if (入 or (合 and self.杯們 and (len(份們) == 1)) or (有關係 and (not (出 or 蒸)))) and (not (出 and (not 有關係))):
            if not 份們 or 出 or 蒸 or any((not (d['比'] or d['純']) for d in 份們)):
                raise _不懂
            self.查用完(s, 份們)
            if (k := re.search('\\b(?:to|into|onto|on) (?:the |his |her |its |their |a |an )?(?:[a-z]+ )?([a-z]+)$', s)) and k[1] not in _表['容器'] + _表['混在一起的'] and (k[1] not in self.見) and (k[1] not in _動詞頭()):
                raise _不懂
            for d in 份們:
                self.加(self.做(d))
            return self.記未知(x們)
        if 入 and 出:
            raise _不懂
        self.倒(s, 份們, bool(蒸), 有關係, x們)

    def 記未知(self, x們):
        if x們:
            self.未知 = self.事[-1][1]
            if self.所求 and self.所求[0] is None:
                self.所求 = (f"{self.未知['總']}.液", *self.所求[1:])

    def 倒(self, s, 份們, 蒸, 有關係, x們):
        杯 = self.杯
        整份 = lambda 名: 名 and (not _合(名, 杯['分'])) and (名 in self.見) and re.search(f'\\bof (?:the|this|his|her) {名}\\b', s)
        倍 = None
        if len(份們) == 1 and (not 份們[0]['比']):
            self.查用完(s, 份們)
            名 = None if 整份(份們[0]['純']) else 份們[0]['純']
            if 名 and (not 蒸) and (not 有關係) and (not re.search('\\b(?:pure|only|just|without)\\b', s)):
                raise _不懂
            出總 = self.做({**份們[0], '純': None})['總']
        elif not 份們 and len((ps := list(re.finditer(f'(?<![\\w/]){_成}(?![\\w/])', s)))) == 1 and (not re.search('\\d', s[:ps[0].start()] + s[ps[0].end():])):
            f = _比(ps[0][0])
            m = re.match(' of (?:the |its |his |her )?([a-z ]+)', s[ps[0].end():])
            名 = _名(m[1]) if m else None
            名 = None if 整份(名) else 名
            出總 = self.簿.點('拿走')
            if f is None:
                raise _不懂
            if 名:
                self.簿.倍(出總, self.一點(名, 杯), f)
            else:
                self.簿.倍(出總, 杯['總'], f)
                倍 = f
        else:
            raise _不懂
        if 蒸 and (not 名):
            raise _不懂
        self.拿(出總, 名, 倍)
        self.記未知(x們)

    def 回頭問(self, s, d, 向):
        事們 = [份 for k, 份 in self.事 if k == 向]
        if len(事們) != 1 or not d['純']:
            raise _不懂
        self.問(self.量在(d['純'], 事們[0]), d['單'], '那次' + 向 + '的')

    def 動的(self, s):
        s = re.sub('^(?:then|next|later|after that|now|some|enough) ', '', s.strip())
        動 = _動('加進').search(s) or _動('倒出').search(s) or _動('蒸發').search(s)
        if not 動 or re.search('\\band\\b', s):
            raise _不懂
        前, 後 = (s[:動.start()], s[動.end():])
        if _動('蒸發').search(s) and (名 := _名(後.strip())):
            return 名
        if re.search('\\b(?:is|are|was|were|be) $', 前) or _動('蒸發').search(s):
            名 = _名(re.sub(' (?:is|are|was|were|must be|be) ?$', '', 前.strip() + ' ').strip())
        else:
            名 = _名(re.sub('^ ?(?:some|enough) ', '', 後).strip())
        if not 名:
            raise _不懂
        return 名

    def 查用完(self, s, 份們):
        幾成 = len(re.findall(f'(?<![\\w/]){_成}(?![\\w/])', s))
        數 = len(re.findall('(?<![\\w./])\\d+(?:\\.\\d+)?(?:/\\d+)?', re.sub(_成, ' ', s) if 幾成 else s))
        if 幾成 != sum((d['用'] for d in 份們)) or 數 != sum((d['V'] is not None for d in 份們)):
            raise _不懂

    def 狀態(self, s, 問):
        末 = self.杯們[-1] if self.杯們 else None
        if not self.事:
            self.見 |= set(re.findall('[a-z]+', s))
        份們 = _份們(s)
        if not 份們:
            if re.search('\\d', re.sub(_成, '', s)):
                raise _不懂
            if not 末:
                if 問 or not re.search('\\b(?:' + '|'.join(_表['混在一起的']) + ')\\b', s):
                    raise _不懂
                self.杯們.append({'總': self.簿.點('整份'), '分': {}})
                末 = self.杯們[-1]
            if len(末['分']) <= 1 and (not self.事) and (not 問):
                原 = next(iter(末['分']), _其餘)
                末['分'] = {}
                return self.分成(末, _占(s, self.整名), 原)
            return self.關係(s)
        x們 = [d for d in 份們 if d['V'] is None]
        if x們:
            return self.問量(s, x們, [d for d in 份們 if d['V'] is not None])
        self.查用完(s, 份們)
        self.標 |= {x for d in 份們 for x in d['比']}
        if len(份們) == 1 and 份們[0]['比'] and (m := re.search(f'{_單}(?: [a-z]+)? of (?:an? |the )?([a-z]+)(?: (?:that|which|is)\\b|,)', s)):
            self.整名.add(m[1])
        if len(份們) >= 2 and (not 份們[0]['比']) and (not 份們[0]['純']):
            self.杯們.append(self.做(份們[0]))
            末, 份們 = (self.杯們[-1], 份們[1:])
        if 末 and (not 末['分']) and all((d['純'] and (not d['比']) for d in 份們)):
            for d in 份們:
                if d['純'] in 末['分']:
                    raise _不懂
                末['分'][d['純']] = self.做(d)['總']
            末['分'][_其餘] = self.簿.點(_其餘)
            return self.簿.和(末['總'], list(末['分'].values()))
        if 末 and (not self.事) and (len(self.杯們) == 1) and (len(份們) == 1) and re.match('(?:it|the [a-z]+|there) ', s) and (份們[0]['純'] in 末['分']) and self.標:
            a, d = (末['分'][份們[0]['純']], self.做(份們[0]))
            return self.簿.倍(a, d['總'], 1)
        if 末 and (not 末['分']) or (any((d['比'] for d in 份們)) and len(份們) > 1):
            raise _不懂
        if len(份們) == 1 and (not (份們[0]['比'] or 份們[0]['純'])) and (not re.search('\\b(?:' + '|'.join(_表['混在一起的']) + ')\\b', s)):
            raise _不懂
        if len(份們) == 1:
            self.杯們.append(self.做(份們[0]))
            return
        杯 = {'總': self.簿.點('整份'), '分': {}}
        for d in 份們:
            if d['純'] in 杯['分'] or not d['純']:
                raise _不懂
            杯['分'][d['純']] = self.做(d)['總']
        self.簿.和(杯['總'], list(杯['分'].values()))
        self.杯們.append(杯)

    def 問量(self, s, x們, 份們):
        if len(x們) != 1 or x們[0]['比'] or re.search('\\b(?:more|less|difference|original\\w*|at first|initial\\w*|before|beginning|start|another|second|other|different|first|empty|not|besides|without)\\b', s):
            raise _不懂
        名, 單 = (x們[0]['純'], x們[0]['單'])
        if 份們:
            if len(份們) != 1 or not 份們[0]['比'] or (not re.search('\\bwould\\b|\\bin (?:a )?\\d', s)):
                raise _不懂
            self.查用完(s, 份們)
            return self.問(self.量在(名, self.做(份們[0])), 單, '問的那份')
        if re.search('\\b(?:portion|sample)\\b', s):
            出們 = [份 for k, 份 in self.事 if k == '拿']
            if len(出們) != 1:
                raise _不懂
            return self.問(self.量在(名, 出們[0]), 單, '倒出來的那份')
        if 名 and (not (名 in self.整名 and (not _合(名, self.杯['分'])))):
            return self.問(self.量在(名, self.杯), 單, f'{名} 的量')
        if re.search('\\bx (?:amt|[a-z]+)(?: of)? (?:the )?(?:total )?(?:' + '|'.join(_表['混在一起的']) + ')\\b', s) or ((單 != 'amt' or 名) and (not set(re.findall('[a-z]+', s)[3:]) - _停 - set(_表['混在一起的']) - set(_表['容器']) - self.整名 - {'is', 'are', 'the', 'a', 'in', 'of', 'to', 'contain', 'hold', 'remaining', 'total', 'x', 'this', 'still', 'volume'})):
            return self.問(f"{self.杯['總']}.液", 單, '全部')
        raise _不懂

def _拔問(問: str) -> str:
    問 = re.sub('^(?:now|then|next),? ', '', 問.strip(' ?'))
    成 = 'percent(?:age)?'
    規 = [(f'^how many ({_單})\\b(?: of)? ?', 'x \\1 of '), ('^how much ', 'x amt of '), ('^what is the (?:new |final |total |resulting )*(?:volume|amount)(?: of (?:it|(?:the |this )?(?:new |final |resulting )?(?:' + '|'.join(_表['混在一起的']) + ')))?(?= (?:is|are|now)\\b|$)', 'x amt of total'), ('^what is the (?:new |final |total |resulting )*(?:volume|amount) of ', 'x amt of '), (f'^what {成}(?= of\\b| (?:is|are|will)\\b)', 'x%'), (f'^what {成} ', 'x% '), (f'^what is the {成} of ([a-z]+(?: [a-z]+)?)(?: in .*)?$', 'x% \\1'), (f'^what is the (?:new |final |resulting )?([a-z]+(?: [a-z]+)?) (?:{成}|concentration)\\b.*$', 'x% \\1'), ('^what is the concentration of ([a-z]+) in\\b.*$', 'x% \\1'), ('^what is the (?:new |final |resulting )?concentration\\b.*$', 'concentration is x%')]
    for 式, 換 in 規:
        if re.search(式, 問):
            s = re.sub(式, 換, 問)
            s = re.sub('^(x [a-z]+ of )(?:drink|blend|mix)\\b', '\\1mixture', s)
            return re.sub('^x% (is|are|will be) ', 'x% ', s)
    raise _不懂

def 讀描述(句們: list) -> _帳:
    帳 = _帳()
    _接著讀(帳, 句們)
    return 帳

def _接著讀(帳: _帳, 句們: list):
    for s in 句們:
        for x in _事件切(s.strip(' .!')):
            帳.一句(re.sub('^(?:and|then|next|later|finally|now|after that|afterwards?|first),? ', '', x))

def _讀(題: str):
    低 = re.sub('\\s+', ' ', re.sub('(?<=\\d),(?=\\d{3}\\b)', '', 題.strip())).lower()
    低 = re.sub('\\bper ?cent\\b', 'percent', 低)
    低 = re.sub(f'\\b((?:a|an|the|this|that|one|another|new|final|of|it|{_單[3:-1]})(?: (?:mixed|sweet|fruit|sports|energy|cold|new|final|resulting|whole))?)[ -](?:drink|blend)\\b', '\\1 mixture', 低)
    if not 低.endswith('?') or not re.search(f'\\d[ -]?{_單}\\b', 低) or re.search(_表['不碰'], 低) or re.search('\\bx\\b', 低):
        return None
    句們 = [s for s in re.split('(?<=[.?!]) ', 低) if s]
    if sum((s.endswith('?') for s in 句們)) != 1:
        return None
    問, 描述 = (句們[-1], 句們[:-1])
    if re.search('\\b(?:will|would|could|might|should|tomorrow|yesterday)\\b', ' '.join(描述)):
        return None
    帳 = 讀描述(描述)
    前文 = []
    if (m := re.match('(?:if|when|after|once|assuming|suppose) (.+?), (?=(?:how|what)\\b)', 問)):
        前文.append(m[1])
        問 = 問[m.end():]
    if (m := re.search('[ ,]+(?:after|if|when|once|assuming) (?=.+\\?$)', 問)) and re.match('(?:how|what)\\b', 問):
        if not re.search('\\b(?:it|this|that)\\?$', 問[m.end():]) or re.search('\\d', 問[m.end():]):
            前文.append(問[m.end():].strip(' ?'))
        問 = 問[:m.start()] + '?'
    if not re.search('\\d', ' '.join(描述 + 前文)) and (m := re.search(' (?:to|from) (?:a |an )?(?=\\d)(?P<底>.+?) (?=to (?:make|get|obtain|create|reduce|raise|have|produce|form)\\b|so that\\b)', 問)):
        前文.append('there are ' + m['底'])
        問 = 問[:m.start()] + ' ' + 問[m.end():]
    if re.search('\\b(?:fraction|lost|increase|decrease|change)\\b', 問):
        return None
    _接著讀(帳, 前文)
    多 = max((len(杯['分']) for 杯 in 帳.杯們), default=9)
    帳.一句(_拔問(問))
    if not 帳.所求 or 帳.所求[0] is None or 帳.未知 is not None or (not 帳.標 and 多 < 2):
        return None
    return 帳

def 接(題: str) -> dict | None:
    try:
        帳 = _讀(題)
        if not 帳:
            return None
        式, 單, 說 = 帳.所求
        if 單 not in ('%', 'amt'):
            類, 倍 = _單位表[re.sub('s$', '', 單) if len(單) > 1 else 單]
            if 類 != 帳.基.get('類', 類):
                return None
        elif 單 == 'amt':
            if len(帳.基.get('單們', ())) != 1:
                return None
            倍 = _單位表[next(iter(帳.基['單們']))][1]
        else:
            倍 = 1
    except (_不懂, KeyError, IndexError):
        return None
    import 交模擬算
    import 共用線
    import 因果模擬
    問 = f'{式} / {倍}' if 倍 != 1 else 式
    表 = 帳.簿.表([問])
    果 = 交模擬算.算一張表(表)
    值 = 交模擬算.轉成分數(果.get('值')) if 果.get('判') == '答' else None
    if 值 is None or 值 < 0:
        return None
    for r in 因果模擬.模擬(帳.簿.表([f'{a}.液' for a in 帳.簿.要正])) if 帳.簿.要正 else []:
        if r.get('判') != '答' or F(str(r['值'])) <= 0:
            return None
    for r in 因果模擬.模擬(帳.簿.表([f'{a}.液' for a in 帳.簿.要非負])) if 帳.簿.要非負 else []:
        if r.get('判') != '答' or F(str(r['值'])) < 0:
            return None
    return 共用線._成({'判': '答', '類': '答', '因': '', '表': 表}, 值, '混合物', 說)
自測例 = [('A 400 mL drink is 25% juice. Another 100 mL of pure juice is added. What percentage of the drink is juice now?', '40'), ('A 500 mL drink contains 40% juice. How much pure juice must be added to make it 50% juice?', '100'), ('A uniform 600 mL mixture is 30% juice. A 200 mL portion is poured out. How much juice remains in the container?', '120'), ('A 200 mL drink that is 20% juice is mixed with a 300 mL drink that is 40% juice. What percentage of the mixture is juice?', '32'), ('A tank contains 240 mL of syrup and 360 mL of water. How much pure water must be removed to make syrup 60% of the total?', '200'), ('A tank holds 500 liters and is 40% full. How much water must be added to make it 50% full?', None), ('A 400 mL drink is 25% juice. Another 100 mL of liquid is added. What percentage of the drink is juice now?', None), ('An 8 liter drink contains 2 liters of juice. How much water must be added so that juice makes up 20% of the mixture?', '2'), ('An 8 liter drink contains 2 liters of juice. Water is added until juice makes up 20% of the mixture. How much water was added?', '2'), ('An 8 liter drink contains 2 liters of juice. Water is added. What is the total volume once juice makes up 20% of the mixture?', '10'), ('A tank contains 500 liters of water. The amount of water would drop by 1/5 without the lid. The lid is on. How many liters of water are in the tank now?', None), ('A 500 mL drink contains 40% juice. Ana adds some water. How much water did she add?', None), ('A 500 mL drink contains 40% juice. Ana adds 100 mL of juice to her cereal. What percentage of the drink is juice?', None), ('A bucket holds 40 liters of water. Ana removes 10 liters. How much water remains?', None), ('A tank has 200 liters of a 3% salt solution. 80 liters are removed and 80 liters of fresh water are added. What percentage is salt now?', '9/5'), ('A 400 mL drink is 25% juice. How much milk is in it?', None)]
if __name__ == '__main__':
    壞 = 0
    for q, 期 in 自測例:
        r = 接(q)
        if (r['答'] if r else None) != 期:
            壞 += 1
            print('✗', 期, r and r['答'], q)
    print(f'混合物 {len(自測例) - 壞}/{len(自測例)}')
    raise SystemExit(1 if 壞 else 0)
