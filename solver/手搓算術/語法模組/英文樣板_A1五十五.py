# -*- coding: utf-8 -*-
import math
import os
import re
import 句子成分 as _句成
from fractions import Fraction
from functools import reduce
import 英文樣板_A1四十九 as C
import 英文樣板_A1五十一 as E
import 英文樣板_A1五十二 as F
import 英文樣板_A1五十四 as H
_我 = 'A1線第六十四任'
_ok = C._ok
_N = E._N
_數RX = F._數RX

def 全關64():
    return os.environ.get('A1六十四') == '0' or H.全關63()

def _數們(t):
    return [(m.start(), m.end(), Fraction(m.group(0))) for m in re.finditer(_數RX, t)]

def _句們(t):
    return [s for s in _句成.切句(t.strip(), '舊前瞻大寫零九') if s]

def _式(v):
    return str(v) if isinstance(v, Fraction) and v.denominator != 1 else str(int(v))
_同詞 = '(?i)\\b(?:same|equal(?:ly)?|equal quantities|both|again|side by side|another day)\\b'
_小問 = '(?i)\\b(?:smallest|least|minimum|shortest|lowest)\\b'
_大問 = '(?i)\\b(?:greatest|largest|widest|longest|maximum|biggest|as (?:wide|long|large|big) as possible)\\b'
_方數RX = '(?i)\\b(?P<n>2|two)\\s+(?:of (?:his|her|their) )?(?:[a-z]+ )?(?:persons|people|employees|workers|bikers|riders|runners|pieces|kinds|types|colors|businesses|stores|companies|friends|boys|girls|children|kids|sisters|brothers|bells|lights|buses|trains|cars|items)\\b'
_週RX = ['(?i)\\bevery (?P<n>\\d+)(?:st|nd|rd|th)\\b', '(?i)\\b(?:in |into |of |by )?(?:packs?|packages?|boxes|bags|loads|groups|blocks|tables|containers|lengths|bundles|sets|rows|piles|shifts|cartons|cases) of (?P<n>\\d+)\\b', '(?i)\\b(?P<n>\\d+) (?:to a|in a|per) (?:package|pack|box|bag)\\b', '(?i)\\b(?P<n>\\d+)-(?:inch|foot|feet|meter|liter|litre|cm|centimeter|yard|ounce|pound)\\b', '(?i)\\b(?:completes?|finishes|runs?|goes around|makes?) (?:a|one|the) (?:round|lap|loop|track|circuit)[a-z ]{0,10} in (?P<n>\\d+) (?:seconds|minutes|hours|days)\\b', '(?i)\\b(?:measure|measures|measuring) (?P<n>\\d+) ?(?:cm|m|inches|feet|meters|centimeters)\\b', '(?i)\\bdivisible by (?:both )?(?P<n>\\d+)\\b', '(?i)\\bby both \\d+ and (?P<n>\\d+)\\b', '(?i)\\band (?P<n>\\d+)(?= respectively| are\\b|\\?|\\.|,)', '(?i)\\b(?P<n>\\d+) (?:inches|feet|cm|meters|m) (?:wide|long)\\b', '(?i)\\b(?:pieces|strips|lengths|tracks?|track pieces)(?: of [a-z ]+?)? that are (?P<n>\\d+) (?:inches|feet|cm|meters|m) (?:wide|long)\\b', '(?i)\\b(?:wins?|won|earns?|gets?|scores?) (?P<n>\\d+) [a-z]+ (?:from|in|for) (?:every|each) [a-z]+\\b', '(?i)\\b(?:spends?|spend|pays?) (?P<n>\\d+)(?: dollars)?\\b(?=[^.]*\\beach time\\b)|\\beach time [^.]*?\\b(?:spend|pay|pays|spends) (?P<n2>\\d+)', '(?i)\\bcontainers of (?P<n>\\d+) (?:liters?|litres?)\\b', '(?i)\\b(?P<n>\\d+) (?:\\w+ )?(?:in|of) (?:a |each )?(?:package|pack|box|bag)\\b', '(?i)\\bloads of (?P<n>\\d+) packages\\b', '(?i)\\bblocks of (?P<n>\\d+) hours\\b', '(?i)\\b(?P<n>\\d+) (?:chunks|slices|pieces|boys|girls|roses|daisies|marigolds|apples|oranges) (?:of [a-z]+ )?(?=,|and\\b|\\.|\\?)', '(?i)\\bin (?P<n>\\d+) seconds\\b', '(?i)\\btables of (?P<n>\\d+)\\b', '(?i)\\bmeasures? \\d+ ?(?:cm|m|inches|feet|meters)?,? and (?P<n>\\d+)\\b', '(?i)\\b(?P<n>\\d+) or \\d+ (?:inches|feet|cm|meters) (?:wide|long)\\b', '(?i)\\b(?P<n>\\d+) or (?P<n2>\\d+) (?:inches|feet|cm|meters) (?:wide|long)\\b', '(?i)\\b(?P<n>\\d+) (?:[a-z]+ )?[a-z]+s(?: of [a-z]+)?(?=\\s*(?:,|and\\b|\\.|\\?|in rows\\b|$))']

def _週數(t):
    out = {}
    for rx in _週RX:
        for m in re.finditer(rx, t):
            for g in ('n', 'n2'):
                if g in m.re.groupindex and m.group(g):
                    out[m.start(g)] = Fraction(m.group(g))
    return out

def 公倍公因(q):
    if 全關64():
        return None
    t = E._正(q)
    句 = _句們(t)
    if len(句) < 2:
        return None
    問 = 句[-1]
    if not 問.rstrip().endswith('?') and (not re.match('(?i)(?:what|how|find)\\b', 問)):
        return None
    if re.search('(?i)\\b(?:percent|ratio|fraction|half|twice|\\d+ times|times (?:as|more|less)|average|left over|remainder of|less than \\d|more than \\d|dozen)\\b|%', t):
        return None
    數 = [(m.start(1), m.end(1), Fraction(m.group(1))) for m in re.finditer('(?<![\\w.])(\\d+(?:\\.\\d+)?)(?:st|nd|rd|th)?(?![\\w])', t)]
    方 = set()
    for m in re.finditer(_方數RX, t):
        方.add(m.start('n'))
    週 = _週數(t)
    週值 = []
    總 = None
    容 = {m.group(1).lower()[:4] for m in re.finditer('(?i)\\b(packages?|packs?|box(?:es)?|bags?|cases?|cartons?|containers?|bundles?|loads?) of \\d+', t)} | {m.group(1).lower()[:4] for m in re.finditer('(?i)\\b\\d+ to a (package|pack|box|bag)\\b', t)}
    mq = re.search('(?i)\\b(?:number of|how many) (packages?|packs?|box(?:es)?|bags?|cases?|cartons?|containers?|bundles?|loads?)\\b', 問)
    if mq and (mq.group(1).lower()[:4] in 容 or not 容):
        return None
    for s, e, v in 數:
        if s in 方:
            continue
        elif s in 週:
            週值.append((s, v))
        elif 總 is None and re.match('(?i) (?:customers|people|callers|visitors|guests) (?:came|called|visited|attended)\\b', t[e:e + 30]):
            總 = (s, v)
        else:
            return None
    if len(週值) not in (2, 3) or any((v <= 1 or v.denominator != 1 for _, v in 週值)):
        return None
    if len({v for _, v in 週值}) < 2:
        return None
    vs = [int(v) for _, v in 週值]
    同 = re.search(_同詞, t)
    小 = re.search(_小問, 問)
    大 = re.search(_大問, 問)
    if not 大 and re.match('(?i)how (?:wide|long|large|big)\\b', 問):
        大 = re.search('(?i)\\bas (?:wide|long|large|big) as possible\\b', t)
    if 小 and 大:
        return None
    if 總 is not None:
        if len(vs) != 2 or not re.search('(?i)\\bhow many (?:people|customers|callers|visitors|guests)\\b[^?]*\\bboth\\b', 問) or len(re.findall('(?i)\\bevery \\d+(?:st|nd|rd|th)\\b', t)) != 2:
            return None
        mb = re.search('(?i)\\bboth (?:free |of the )?([a-z]+)', 問)
        if not mb or not (mb.group(1).lower() in ('items', 'things', 'prizes') or re.search(f'(?i)\\b{mb.group(1)[:-1]}', t[:t.rfind(問)])):
            return None
        L = reduce(lambda a, b: a * b // math.gcd(a, b), vs)
        v = 總[1] // L
        return _ok(Fraction(v), [f'公倍公因（{_我}）：every {vs[0]}th、every {vs[1]}th → 兩樣都拿到＝每 lcm＝{L} 人一次', f'總人數 {總[1]}：⌊{總[1]}÷{L}⌋＝{v}'])
    if 小 or re.search('(?i)\\bafter how many (?:seconds|minutes|hours|days)\\b[^?]*\\b(?:again|side by side|meet)\\b|\\bwhat number caller\\b|\\bhow many callers must call before\\b[^?]*\\bboth\\b', 問):
        if not 同 and (not re.search('(?i)\\bevery \\d+(?:st|nd|rd|th)\\b[^.]*\\bevery \\d+(?:st|nd|rd|th)\\b|\\bboth\\b', t)):
            return None
        if len(vs) != 2 and (not re.search('(?i)\\b(?:counted|at a time)\\b', t)):
            return None
        L = reduce(lambda a, b: a * b // math.gcd(a, b), vs)
        mo = re.search('(?i)\\bnumber of (games|times|rounds|visits|trips) (?:that )?([A-Z][a-z]+)?', 問)
        if mo:
            誰 = mo.group(2)
            if not 誰:
                return None
            mine = [v for s, v in 週值 if re.search(f'\\b{誰}\\b[^.?!]*$', t[:s]) and (not re.search('(?i)\\b(?:and|while)\\b(?:(?!\\b' + 誰 + '\\b).)*$', t[t[:s].rfind(誰):s]))]
            if len(mine) != 1:
                return None
            v = Fraction(L) / mine[0]
            return _ok(v, [f"公倍公因（{_我}）：週期 {'、'.join(map(str, vs))}（{(同.group(0) if 同 else 'both')}）→ 最小公倍 {L}", f'問 {誰} 的{mo.group(1)}：{L}÷{mine[0]}＝{_式(v)}'])
        if re.search('(?i)\\bhow many (?:packages|packs|boxes|bags)\\b', 問):
            return None
        return _ok(Fraction(L), [f"公倍公因（{_我}）：週期／組大小 {'、'.join(map(str, vs))}（{(同.group(0) if 同 else 'both')}；問 {(小.group(0) if 小 else '再相遇')}）", f"所求：最小公倍數 lcm({', '.join(map(str, vs))})＝{L}"])
    if 大:
        if not (同 or re.search('(?i)\\b(?:using all|use all|without wasting|no [a-z]+ left|none left|only [a-z]+ or [a-z]+)\\b', t)):
            return None
        if re.search('(?i)\\bhow many (?:packages|packs|boxes)\\b', 問):
            return None
        G = reduce(math.gcd, vs)
        if G <= 1:
            return None
        return _ok(Fraction(G), [f"公倍公因（{_我}）：量 {'、'.join(map(str, vs))} 要分成相同大小（{(同.group(0) if 同 else '用完')}；問 {大.group(0)}）", f"所求：最大公因數 gcd({', '.join(map(str, vs))})＝{G}"])
    return None
_量詞 = {'pieces', 'piece', 'portions', 'portion', 'glasses', 'glass', 'cups', 'cup', 'plates', 'plate', 'packs', 'pack', 'packets', 'bags', 'boxes', 'species', 'kinds', 'types', 'bottles', 'cans', 'sacks', 'pairs', 'slices', 'servings', 'bowls', 'jars', 'cartons', 'baskets', 'trays', 'sets'}
_禁數句 = "(?i)\\b(?:each|per|every|times|twice|double|triple|thrice|half|quarter|than|percent|remain\\w*|rest|except|instead|average|fewer|less|didn't|did not|not|n't|ratio|equal(?:ly)?|split|divided?|some|several|a few|\\d+ more|more than|now|altogether|in all|already|still|o'clock|lost|gave|sold|ate|spent|used|broke|threw|missed|minus|away|off)\\b|%|\\d+/\\d+|\\d+\\.\\d+|(?<!and )(?<!then )\\banother\\b|(?<!a )\\btotal\\b(?! of \\d)|(?<!the )\\bleft\\b(?! side)"
_禁背景 = '(?i)\\b(?:half|twice|double|triple|thrice|times|each|every|per|remainder|than|percent|fraction|dozen|gave|lost|sold|ate|spent|broke|threw|fewer|more)\\b|%'
_禁問 = "(?i)\\b(?:more|less|fewer|than|left|remain\\w*|each|per|every|difference|need\\w*|still|average|times|half|percent|rest|other|others|else|except|not|n't|only|first|second|third|last|extra|change|before|after|initially|start|originally|cost|price|without|instead|another|could|should|lost|gave|sold|ate|spent|longer|shorter|older|farther|far|long|old|tall|wide|high|deep|heavy)\\b"
_合問 = '(?i)\\b(?:in total|total|altogether|in all|all together|together|combined|both|are there|were there|would there be|would that be|is that)\\b'

def _物(片):
    ws = re.findall('[a-z]+(?:-[a-z]+)*', (片 or '').lower())
    h = E._頭(片)
    if h in _量詞 and 'of' in ws[ws.index(h):][:2]:
        後 = 片[re.search('(?i)\\bof\\b', 片[片.lower().find(h):]).end() + 片.lower().find(h):]
        return (h, E._頭(後))
    return (None, h)

def _屬(a, b):
    if not a or not b:
        return False
    if C._同(a, b) or a == b:
        return True
    try:
        from 分層 import 圈
        return bool(圈.是子集(C._幹(a) if hasattr(C, '_幹') else a, C._幹(b) if hasattr(C, '_幹') else b) or 圈.是子集(a, b))
    except Exception:
        return False

def _七十三關():
    return os.environ.get('A1七十三上位') == '0' or '--不要A1七十三上位' in __import__('sys').argv

def _集是73(w, qw):
    if _七十三關() or not w or (not qw):
        return False
    try:
        from 常識 import 集合 as _集
        幹 = C._幹 if hasattr(C, '_幹') else lambda x: x
        return (_集.屬於(幹(w), 幹(qw)) or {}).get('值') == 1
    except Exception:
        return False

def _成員准73(份物, qw, 全屬):
    if _七十三關():
        return True
    try:
        from 常識 import 集合 as _集
        from 分層 import 圈 as _圈
    except Exception:
        return True
    幹 = C._幹 if hasattr(C, '_幹') else lambda x: x
    for (m, w), 片 in 份物:
        if not w or C._同(w, qw) or w == qw or re.search(f'(?i)\\b{re.escape(qw[:max(4, len(qw) - 2)])}', 片):
            continue
        a, b = (幹(w), 幹(qw))
        try:
            r = _集.屬於(a, b) or {}
        except Exception:
            r = {}
        if r.get('種') == '疑' and str(r.get('句', '')).startswith('(疑 屬於'):
            return False
        try:
            依 = _圈.是子集(a, b) or ''
            狹 = _圈.詞組單數(b) in _圈.泛稱 and _圈.詞組單數(b) not in _圈._整類詞
        except Exception:
            依, 狹 = ('', False)
        if 依.startswith('學過的類別') and 狹 and (r.get('值') != 1):
            return False
    return True

def 背景列舉合計(q):
    if 全關64():
        return None
    t0 = E._正(q)
    if re.search('(?i)\\bhow many times\\b', t0) and (not re.search('(?i)\\b(?:as many|times as|times more|times less|times the)\\b', t0)) and (len(re.findall(f'(?<![\\w/:.]){_N} times\\b', t0)) == len(re.findall(_數RX, t0)) >= 2):
        q = re.sub('(?i)\\btimes\\b', 'visits', t0)
    r = F._拆問(q)
    if not r:
        return None
    陳們, 問 = r
    if not re.match('(?i)how many\\b', 問) or re.search(_禁問, 問):
        return None
    if re.search('(?i)\\b(?:pattern|continues?|sequence|trend)\\b', q) or re.search('(?i)\\b(?:next|fifth|sixth|seventh|eighth|ninth|tenth|monday|tuesday|wednesday|thursday|friday|saturday|sunday|week|month|year|rate|speed|perimeter|area|length|width|long|wide|tall|average)\\b', 問 + ' ' + ' '.join((s for s in 陳們 if re.search(_數RX, s)))):
        return None
    陳字 = ' '.join(陳們)
    for w in re.findall('\\b[A-Z][a-z]+\\b', 問[1:]):
        if w not in E._非名60 and (not re.search(f'\\b{w}\\b', 陳字)):
            return None
    數句 = [s for s in 陳們 if re.search(_數RX, s)]
    背景 = [s for s in 陳們 if not re.search(_數RX, s)]
    if not 數句:
        return None
    主 = [s for s in 數句 if len(re.findall(_數RX, s)) >= 2]
    if len(主) != 1:
        return None
    主 = 主0 = 主[0]
    if re.search(_禁數句, 主):
        return None
    if re.search('\\$|\\bdollars?\\b|\\bcents?\\b', ' '.join(陳們)):
        return None
    for s in 背景:
        if re.search(_禁背景, s):
            return None
        if re.search('(?i)\\bleft\\b', s) and (not re.match('(?i)\\s*after [^,]+ left,', s)):
            return None
    if re.search('(?i)\\bleft\\b', ' '.join(背景)) and (not re.match('(?i)\\s*after [^,]+ left,', ' '.join(背景))):
        return None
    主 = re.sub('(?i)\\b(?:a total of|a total) (?=\\d)', '', 主)
    主 = re.sub('(?i),? then (?:another )?(?=\\d)', ', ', 主)
    主 = re.sub('(?i)\\band another (?=\\d)', 'and ', 主)
    份 = F._份帳([主])
    if not 份 or len(份) < 2 or len(份) != len(re.findall(_數RX, 主)):
        return None
    if any((h is None for _, h, _ in 份)):
        return None
    n份 = len(份)
    未用 = []
    for s in 數句:
        if s is 主0:
            continue
        ns = list(re.finditer(_數RX, s))
        if len(ns) != 1 or Fraction(ns[0].group(0)) != n份:
            return None
        後 = s[ns[0].end():]
        頭 = E._頭(後)
        if not (re.match('\\s+(?:different |main |)(?:species|kinds|types|colors|friends|people|kids|children|lakes|groups|teams|of them)\\b', 後) or (頭 and len(re.findall(f"(?i)\\b{re.escape(re.sub('(?:es|s)$', '', 頭))}\\b", 主)) >= n份)):
            return None
        未用.append(f'【未用：份數】{ns[0].group(0)}（{s.strip()[:40]}…＝列舉 {n份} 份）')
    for m in re.finditer(_數RX, 問):
        if Fraction(m.group(0)) != n份:
            return None
        未用.append(f'【未用：份數】問句 {m.group(0)}＝列舉 {n份} 份')
    共前 = 主[:re.search(_數RX, 主).start()]
    份物 = []
    for v, h, c in 份:
        片 = c[re.search(_數RX, c).end():]
        mw = _物(片)
        if 份物 and (mw[1] is None or mw[1].endswith('ing')):
            mw = 份物[-1][0]
        份物.append((mw, 片))
    單 = {(m or '', w) for (m, w), _ in 份物 if w in F._單位}
    if 單 and len({w for _, w in 單}) > 1:
        return None
    q後 = re.sub('(?i)^how many ', '', 問)
    qm, qw = _物(q後)
    if not qw:
        return None
    全同 = all((C._同(w, qw) or w == qw for (m, w), _ in 份物))
    全屬 = all((_屬(w, qw) or re.search(f'(?i)\\b{re.escape(qw[:max(4, len(qw) - 2)])}', 片) or _集是73(w, qw) for (m, w), 片 in 份物))
    部分 = any((C._同(w, qw) or w == qw for (m, w), _ in 份物))
    背景字 = ' '.join(背景 + [s for s in 數句 if s is not 主0]) + ' ' + 共前
    撐 = bool(re.search(f'(?i)\\b{re.escape(qw[:max(4, len(qw) - 2)])}', 背景字))
    if not _成員准73(份物, qw, 全屬):
        return None
    if 全同 or 全屬:
        依據 = '每份同物' if 全同 else '每份都屬於問的物'
    elif not 部分 and 撐:
        依據 = '背景句講過的上位詞'
    else:
        return None
    if qm and qm not in ('pieces', 'piece', 'portions', 'portion', 'species', 'kinds', 'types') and (not all((m and C._同(m, qm) for (m, w), _ in 份物))):
        return None
    份字 = [' '.join(re.findall("[A-Za-z']+", c[re.search(_數RX, c).start():])) for _, _, c in 份]
    份字[0] = ' '.join(re.findall("[A-Za-z']+", 份[0][2][len(共前):] if 份[0][2].startswith(共前) else 份[0][2]))
    for w in re.findall("[A-Za-z']+", 問):
        wl = w.lower()
        if wl in F._泛 or len(wl) < 3 or wl == qw:
            continue
        中 = sum((1 for s in 份字 if F._同字(wl, s)))
        if 0 < 中 < n份 and (not F._同字(wl, 共前)):
            return None
    名們 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', ' '.join((c for _, _, c in 份))) if w not in E._非名60}
    問名 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', 問) if w not in E._非名60 and w != 'How'}
    背景名 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', 背景字) if w not in E._非名60}
    if 問名 and (not 問名 <= 名們 | 背景名):
        return None
    if len(名們 - 背景名) >= 2 and (len(問名) == 1 or re.search('(?i)\\b(?:he|she|i|you)\\b', 問)):
        return None
    主名 = {m.group(1) for _, _, c in 份 for m in [re.match('\\s*(?:,|and|while|but)?\\s*([A-Z][a-z]+) (?:[a-z]+ed|has|had|have|won|bought|got|made|ate|took|is|was)\\b', c)] if m and m.group(1) not in E._非名60}
    if len(主名) >= 2 and (len(問名) == 1 or re.search('(?i)\\b(?:he|she|i|you)\\b', 問)):
        return None
    背景前 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', ' '.join(背景)) if w not in E._非名60}
    if 背景前 and 主名 - 背景前 - set(re.findall('\\b[A-Z][a-z]+\\b', 共前)):
        return None
    動陳 = {F._詞幹(w) for w in re.findall("[a-z']+", 主.lower())}
    動問 = {F._詞幹(w) for w in re.findall("[a-z']+", 問.lower())} - {F._詞幹(w) for w in F._泛} - {'how', 'many', qw, F._詞幹(qw)}
    同動 = any((v in 動陳 for v in 動問 if len(v) >= 3 and v not in {F._詞幹(w) for (m, w), _ in 份物}))
    if not (re.search(_合問, 問) or 同動 or re.match('(?i)how many [a-z ]+? (?:are|were) (?:on|in|at)\\b', 問)):
        return None
    v = sum((x for x, _, _ in 份))
    return _ok(v, [f'背景列舉合計（{_我}）：' + '＋'.join((f'{_式(x)}（{w}）' for (x, _, _), ((m, w), _) in zip(份, 份物))) + f'＝{_式(v)}', f'問的物 {qw}：{依據}'] + 未用)
_基 = {'second': ('時', 1), 'minute': ('時', 60), 'hour': ('時', 3600), 'day': ('時', 86400), 'week': ('時', 604800), 'inch': ('長', 1), 'foot': ('長', 12), 'feet': ('長', 12), 'yard': ('長', 36), 'ounce': ('重', 1), 'pound': ('重', 16)}

def _單(w):
    w = w.lower()
    if w in ('feet', 'foot'):
        return 'foot'
    if w == 'inches':
        return 'inch'
    return w[:-1] if w.endswith('s') and w[:-1] in _基 else w

def 單量換單位(q):
    if 全關64():
        return None
    t = E._正(q)
    句 = _句們(t)
    if len(句) < 2:
        return None
    問 = 句[-1]
    if re.search('(?i)\\b(?:each|per|every|times|twice|half|rate|speed|average|more|less|than|left|total|altogether|in all|dollars?|cents?)\\b|\\$|%', t):
        return None
    if os.environ.get('讀英文十三期率', '1') != '0' and (re.search('(?i)\\b\\d+(?:\\.\\d+)? [a-z]+(?: [a-z]+){0,3} (?:a|an) (?:second|minute|hour|day|week|month|year)\\b', t) or re.search('(?i)\\b(?:a|an|one) (?:second|minute|hour|day|week|month|year)\\b|\\b(?:daily|weekly|monthly|yearly)\\b', 問)):
        return None
    mq = re.search('(?i)\\bhow many (seconds|minutes|hours|days|weeks|inches|feet|yards|ounces|pounds)\\b', 問)
    if not mq:
        return None
    U2 = _單(mq.group(1))
    數 = list(re.finditer(f'(?<![\\w/:.])({_N}) ([a-z]+)', t))
    if len(re.findall(_數RX, t)) != len(數):
        return None
    率 = None
    量 = []
    for m in 數:
        u = _單(m.group(2))
        if u not in _基:
            return None
        前 = t[max(0, m.start() - 60):m.start()]
        if re.search('(?i)\\b(?:an?|one|1) (?:hour|minute|day|week|foot|yard|pound) (?:is composed of|is made up of|has|is equal to|equals|=|is)\\s*$', 前):
            率 = (m, u)
            continue
        量.append((m, u))
    if len(量) != 1:
        return None
    m, U1 = 量[0]
    if U1 == U2 or _基[U1][0] != _基[U2][0]:
        return None
    k = Fraction(_基[U1][1], _基[U2][1])
    過 = []
    if 率 is not None:
        rm, ru = 率
        if ru != U2:
            return None
        單位前 = re.search('(?i)\\b(hour|minute|day|week|foot|yard|pound)\\b[^.]*$', t[:rm.start()])
        if not 單位前 or _單(單位前.group(1)) != U1 or Fraction(rm.group(1)) != k:
            return None
        過.append(f'【換算率】{rm.group(0)}（題中寫明，與常識 1 {U1}＝{_式(k)} {U2} 一致）')
    N = Fraction(m.group(1))
    v = N * k
    if v.denominator != 1 and k.denominator != 1:
        return None
    return _ok(v, [f'單量換單位（{_我}）：唯一的量 {m.group(0)}；問 {mq.group(1)}', f'1 {U1}＝{_式(k)} {U2}'] + 過 + [f'所求：{_式(N)}×{_式(k)}＝{_式(v)}'])

def 數謎差和(q):
    if 全關64():
        return None
    t = E._正(q)
    句 = _句們(t)
    if len(句) < 1:
        return None
    數 = re.findall(_數RX, t)
    問 = 句[-1]
    m = re.search(f'(?i)\\bis the difference between ({_N}) and ({_N})\\b', t)
    if m and len(數) == 2 and re.match('(?i)how many|what is|find', 問):
        a, b = (Fraction(m.group(1)), Fraction(m.group(2)))
        v = abs(a - b)
        return _ok(v, [f'數謎差和（{_我}）：{m.group(0)} → |{_式(a)}−{_式(b)}|＝{_式(v)}'])
    md = re.search(f'(?i)\\bthe difference (?:between|of) (?:the )?(two|2) numbers is ({_N})\\b', t)
    if md and len(數) == 2 + (md.group(1) == '2'):
        md = re.search(f'(?i)\\bthe difference (?:between|of) (?:the )?(?:two|2) numbers is ({_N})\\b', t)
        D = Fraction(md.group(1))
        ms = re.search(f'(?i)\\bthe smaller (?:number|one) is ({_N})\\b', t)
        ml = re.search(f'(?i)\\bthe (?:larger|bigger|greater) (?:number|one) is ({_N})\\b', t)
        mo = re.search(f'(?i)\\bone of the numbers is ({_N})\\b', t)
        if ms and re.search('(?i)\\b(?:larger|bigger|greater|other)\\b', 問):
            S = Fraction(ms.group(1))
            return _ok(S + D, [f'數謎差和（{_我}）：差 {_式(D)}、小數 {_式(S)} → 大數＝{_式(S)}＋{_式(D)}＝{_式(S + D)}'])
        if ml and re.search('(?i)\\b(?:smaller|other)\\b', 問) and (Fraction(ml.group(1)) > D):
            L = Fraction(ml.group(1))
            return _ok(L - D, [f'數謎差和（{_我}）：差 {_式(D)}、大數 {_式(L)} → 小數＝{_式(L - D)}'])
        if mo and re.search('(?i)\\bother number\\b', 問) and (Fraction(mo.group(1)) <= D):
            N = Fraction(mo.group(1))
            return _ok(N + D, [f'數謎差和（{_我}）：差 {_式(D)}、一數 {_式(N)}（≤ 差，另一數不能是 {_式(N)}−{_式(D)}）→ {_式(N + D)}'])
        return None
    ma = re.search(f'(?i)\\bif you add ({_N}) to (?:a|the) (?:mystery|secret|unknown) number,? you (?:will )?get ({_N})\\b', t)
    if ma and len(數) == 2 and re.search('(?i)\\b(?:mystery|secret|unknown) number\\b', 問):
        A, B = (Fraction(ma.group(1)), Fraction(ma.group(2)))
        if B <= A:
            return None
        return _ok(B - A, [f'數謎差和（{_我}）：x＋{_式(A)}＝{_式(B)} → x＝{_式(B - A)}'])
    return None

def 所有權守門(q):
    if 全關64():
        return None
    t = E._正(q)
    句 = _句們(t)
    if len(句) < 2:
        return None
    問 = 句[-1]
    陳 = ' '.join(句[:-1])
    ml = re.search(f'(?i)\\b(?:lends?|lent|lending|borrows?|borrowed) (?:{_N} of )?(?:(?:those|these|the|his|her|some) )?(?:{_N} )?([a-z]+)', 陳)
    mq = re.search('(?i)\\bhow many ([a-z]+)\\b[^?]*\\b(?:own|owns|belong|belongs)\\b', 問)
    if ml and mq and (C._同(ml.group(1), mq.group(1)) or ml.group(1) == mq.group(1)):
        return '拒'
    m = re.match(f'(?i)([A-Z][a-z]+) and ([A-Z][a-z]+) (?:have|had|has) ({_N}) ([a-z]+) (?:in total|altogether|together|combined)\\b', 句[0])
    if not m:
        return None
    A, B, N, X = (m.group(1), m.group(2), Fraction(m.group(3)), m.group(4))
    事 = 句[1:-1]
    if not 事:
        return None
    for s in 事:
        if not re.fullmatch(f'(?:{A}|{B}) (?:gives|gave|hands|handed|passes|passed|sends|sent) {_N} {X} to (?:{A}|{B})\\.?', s.strip()) or re.match(f'({A}|{B}) \\w+ {_N} {X} to \\1\\b', s.strip()):
            return None
    if re.search(f'(?i)\\bhow many {X} do {A} and {B} have (?:in total|altogether|together|combined)(?: now)?\\?', 問):
        未用 = [f'【未用：內部移轉】{x}（{s.strip()}）' for s in 事 for x in re.findall(_數RX, s)]
        return _ok(N, [f'封閉集合（{_我}）：{A}＋{B}＝{_式(N)}（{句[0]}）', f'轉移都在 {A}、{B} 之間 → 合計不變', f'所求：{_式(N)}'] + 未用)
    return '拒'
_我65 = 'A1線第六十五任'
_移動 = 'moves?|moved|puts?|placed|places|transfers?|transferred|stores?|stored'
_借動 = 'lends?|lent|loans?|loaned'

def 兩本帳(q):
    if 全關64() or os.environ.get('A1六十五') == '0':
        return None
    t = E._正(q)
    句 = _句們(t)
    if len(句) < 3:
        return None
    if __import__('引擎請求開關').取('英文讀解_歸屬與存放') not in (False, '0', 'false'):
        from 英文讀解_歸屬與存放 import 分組移位
        if (r := 分組移位(句)):
            return _ok(*r)
    問 = 句[-1].strip()
    權, 位, 過, 動 = ({}, {}, [], [])
    物 = None
    代 = '(?:his|her|their)'
    for s in 句[:-1]:
        s = s.strip().rstrip('.')
        m = re.fullmatch(f'([A-Z][a-z]+) owns ({_N}) ([a-z]+)', s)
        if m:
            p, n, x = (m.group(1), Fraction(m.group(2)), m.group(3))
            if p in 權 or (物 and x != 物):
                return None
            物 = 物 or x
            權[p] = n
            過.append(f'期初所有權：{p} 擁有 {_式(n)} {x}（{s}）')
            continue
        m = re.fullmatch(f'([A-Z][a-z]+) has ({_N}) ([a-z]+) in {代} ([a-z]+)', s)
        if m:
            p, n, x, L = (m.group(1), Fraction(m.group(2)), m.group(3), m.group(4).lower())
            if (p, L) in 位 or (物 and x != 物):
                return None
            物 = 物 or x
            位[p, L] = n
            過.append(f'期初位置：{p} 的 {L} 裡 {_式(n)} {x}（{s}）')
            continue
        m = re.fullmatch(f'([A-Z][a-z]+) (?:{_移動}) ({_N}) (?:of ({代}) own )?([a-z]+)(?: from {代} ([a-z]+))? (?:to|into|in) (?:{代}|a|the) ([a-z]+)', s)
        if m:
            p, k, own, x, L1, L2 = (m.group(1), Fraction(m.group(2)), m.group(3), m.group(4), (m.group(5) or '').lower(), m.group(6).lower())
            if 物 and x != 物:
                return None
            物 = 物 or x
            if not own:
                動.append(('物主待核', p))
            if L1:
                位[p, L1] = 位[p, L1] - k if isinstance(位.get((p, L1)), Fraction) else '未知'
            位[p, L2] = 位[p, L2] + k if isinstance(位.get((p, L2)), Fraction) else '未知'
            過.append(f'移位置：{p} 把 {_式(k)} {x} ' + (f'從 {L1} ' if L1 else '') + f'放到 {L2}（{s}）→ 位置帳變、所有權帳不變（物主仍是 {p}）')
            動.append(('移', k))
            continue
        m = re.fullmatch(f'([A-Z][a-z]+) (?:{_借動}) ({_N}) (?:of (?:those|these|the|{代}) )?([a-z]+) to ([A-Z][a-z]+)', s)
        if m:
            p, k, x, qn = (m.group(1), Fraction(m.group(2)), m.group(3), m.group(4))
            if 物 and x != 物 or p == qn:
                return None
            物 = 物 or x
            過.append(f'借出：{p} 借 {_式(k)} {x} 給 {qn}（{s}）→ 保管人變、所有權帳不變（{p} 仍是物主，{qn} 不取得所有權）')
            動.append(('借', k))
            continue
        m = re.fullmatch(f'([A-Z][a-z]+) still owns (?:those|these|the|all (?:of )?{代}) ([a-z]+)', s)
        if m and 物 and (m.group(2) == 物):
            過.append(f'聲明：{s}（所有權不變）')
            continue
        return None
    if any((a == '物主待核' and set(權) != {k} for a, k in 動)):
        return None
    動 = [x for x in 動 if x[0] != '物主待核']
    if not 動 or not 物:
        return None
    mo = re.fullmatch('(?i)how many ([a-z]+) does ([A-Z][a-z]+) own(?: now)?\\?', 問)
    ml = re.fullmatch("(?i)how many ([a-z]+) are (?:there )?in ([A-Z][a-z]+)'s ([a-z]+)(?: now)?\\?", 問)
    if mo:
        x, p = (mo.group(1), mo.group(2))
        if x != 物 or p not in 權:
            return '拒'
        v = 權[p]
        所 = f'所求：{p} 擁有＝{_式(v)}（所有權帳，期初後沒有任何所有權轉移）'
        標 = [f"【未用：所有權不變】{_式(k)}（{('移位置' if a == '移' else '借出')}）" for a, k in 動]
    elif ml:
        x, p, L = (ml.group(1), ml.group(2), ml.group(3).lower())
        v = 位.get((p, L))
        if x != 物 or not isinstance(v, Fraction) or any((a == '借' for a, _ in 動)):
            return '拒'
        所 = f'所求：{p} 的 {L} 裡＝{_式(v)}（位置帳）'
        標 = [f'【未用：只動位置帳】{_式(n)}（{p} 擁有）' for p, n in 權.items()]
    else:
        return None
    return _ok(v, [f'所有權／位置兩本帳（{_我65}）'] + 過 + [所] + 標)
_屬動 = {'weight': 'weighs?|weighed', 'lift': '(?:can|could) lift(?: off the ground)?|lifts?(?: off the ground)?', 'height': '(?:is|was) [^.]*?\\btall'}
_倍 = '(?P<k>\\d+(?:\\.\\d+)?(?:/\\d+)?|twice|thrice|half|double|triple) (?:times )?'

def _倍值(w):
    return {'twice': Fraction(2), 'double': Fraction(2), 'thrice': Fraction(3), 'triple': Fraction(3), 'half': Fraction(1, 2)}.get(w.lower()) or Fraction(w)

def 偵測人屬性(q):
    t = E._正(q)
    return bool(re.search('(?i)\\b(?:his|her|their) (?:own )?(?:body )?weight\\b|\\bas much as (?:he|she|they) weighs?\\b', t)) or len({a for a, rx in _屬動.items() if re.search(f'(?i)\\b(?:{rx})\\b', t)}) >= 2

def 人屬性網(q):
    if 全關64():
        return None
    import sympy as sp
    t = E._正(q)
    t = re.sub('(?i)\\b(\\d+(?:\\.\\d+)?) times more than\\b', '\\1 times as much as', t)
    句 = _句們(t)
    if len(句) < 2:
        return None
    問 = 句[-1]
    var, eqs, 過 = ({}, [], [])
    人們 = []

    def V(p, a):
        if (p, a) not in var:
            var[p, a] = sp.Symbol(f'{p}_{a}')
        if p not in 人們:
            人們.append(p)
        return var[p, a]
    用 = 0
    上人 = None
    for s in 句[:-1]:
        s = s.strip().rstrip('.')
        ms = re.match("([A-Z][a-z]+)(?:'s [a-z]+)? ", s)
        if ms and ms.group(1) not in ('He', 'She', 'They', 'If', 'The'):
            p = ms.group(1)
        elif re.match('(?:He|She) ', s) and 上人:
            p = 上人
        else:
            return None
        上人 = p
        子 = s[ms.end():] if ms and ms.group(1) == p else s.split(' ', 1)[1]
        讀到 = False
        for a, rx in _屬動.items():
            if a == 'height':
                continue
            m = re.fullmatch(f'(?i)(?:{rx}) (?:off the ground )?{_倍}(?:(?:his|her|their) (?:own )?(?:body )?weight|as much as (?:he|she|they) weighs?)(?: off the ground)?', 子)
            if m and a == 'lift':
                k = _倍值(m.group('k'))
                eqs.append(sp.Eq(V(p, 'lift'), sp.Rational(k.numerator, k.denominator) * V(p, 'weight')))
                過.append(f'{p}.lift＝{_式(k)}×{p}.weight（{s}）')
                用 += 1 if re.match('\\d', m.group('k')) else 0
                讀到 = True
                break
            m = re.fullmatch(f'(?i)(?:{rx}) {_倍}as much as ([A-Z][a-z]+)(?: does| can| weighs)?', 子)
            if m:
                k = _倍值(m.group('k'))
                Q = m.group(m.lastindex)
                eqs.append(sp.Eq(V(p, a), sp.Rational(k.numerator, k.denominator) * V(Q, a)))
                過.append(f'{p}.{a}＝{_式(k)}×{Q}.{a}（{s}）')
                用 += 1 if re.match('\\d', m.group('k')) else 0
                讀到 = True
                break
            m = re.fullmatch(f'(?i)(?:{rx}) (?P<n>\\d+(?:\\.\\d+)?) (?:pounds|lbs|kilograms|kg)(?: off the ground)?', 子)
            if m:
                n = Fraction(m.group('n'))
                eqs.append(sp.Eq(V(p, a), sp.Rational(n.numerator, n.denominator)))
                過.append(f'{p}.{a}＝{_式(n)}（{s}）')
                用 += 1
                讀到 = True
                break
        if not 讀到:
            return None
    if 用 != len(re.findall(_數RX, ' '.join(句[:-1]))) or re.search(_數RX, 問):
        return None
    mq = re.fullmatch('(?i)how (?:many pounds|much(?: weight)?) (?:can|could) ([A-Z][a-z]+) lift(?: off the ground)?(?:,? in pounds)?\\?', 問)
    if mq:
        目, 目名 = (V(mq.group(1), 'lift'), f'{mq.group(1)}.lift')
    else:
        mq = re.fullmatch('(?i)how (?:much|many pounds) does ([A-Z][a-z]+) weigh(?:,? in pounds)?\\?', 問)
        if mq:
            目, 目名 = (V(mq.group(1), 'weight'), f'{mq.group(1)}.weight')
        else:
            mq = re.fullmatch('(?i)what is the sum of the weights that ([A-Z][a-z]+) and ([A-Z][a-z]+) can each lift(?:,? in pounds)?\\?', 問)
            if not mq:
                return None
            目, 目名 = (V(mq.group(1), 'lift') + V(mq.group(2), 'lift'), f'{mq.group(1)}.lift＋{mq.group(2)}.lift')
    vs = list(var.values())
    try:
        解 = sp.solve(eqs, vs, dict=True)
    except Exception:
        return None
    if len(解) != 1:
        return None
    值 = sp.sympify(目).subs(解[0])
    if 值.free_symbols:
        return None
    未用 = []
    for i in range(len(eqs)):
        try:
            r2 = sp.solve(eqs[:i] + eqs[i + 1:], vs, dict=True)
        except Exception:
            continue
        if len(r2) == 1 and (not sp.sympify(目).subs(r2[0]).free_symbols):
            未用.append(f'【未用：別屬性的關係】{過[i]}')
    v = Fraction(str(sp.nsimplify(值)))
    if v <= 0:
        return None
    return _ok(v, [f'人屬性倍率網（{_我}）：變數＝(人, 屬性)'] + 過 + [f'所求：{目名}＝{_式(v)}'] + 未用)
說法們 = (('公倍公因', 公倍公因), ('背景列舉合計', 背景列舉合計), ('單量換單位', 單量換單位), ('數謎差和', 數謎差和))
族 = {'公倍公因': '週期', '背景列舉合計': '部分和帳', '單量換單位': '單位換算', '數謎差和': '數謎'}
觸發 = {'公倍公因': {'same', 'equal', 'both', 'again', 'side by side', 'smallest', 'least', 'greatest', 'widest', 'possible', 'minimum'}, '背景列舉合計': {'how many'}, '數謎差和': {'difference', 'mystery', 'secret', 'unknown number'}, '單量換單位': {'seconds', 'minutes', 'hours', 'days', 'weeks', 'inches', 'feet', 'yards', 'ounces', 'pounds'}}
if not any((n == 說法們[0][0] for n, _ in E.說法們)):
    E.說法們 = E.說法們 + 說法們
    E.族.update(族)
    E.觸發.update(觸發)
