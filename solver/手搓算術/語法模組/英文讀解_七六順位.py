# -*- coding: utf-8 -*-
import os
import re
from fractions import Fraction
_序詞 = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10, 'eleventh': 11, 'twelfth': 12, 'thirteenth': 13, 'fourteenth': 14, 'fifteenth': 15, 'sixteenth': 16, 'seventeenth': 17, 'eighteenth': 18, 'nineteenth': 19, 'twentieth': 20}
_詞數 = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
_對 = {'left': 'right', 'right': 'left', 'front': 'back', 'back': 'front', 'top': 'bottom', 'bottom': 'top'}
_軸 = {'left': 0, 'right': 0, 'front': 1, 'back': 1, 'top': 2, 'bottom': 2}

def 概念開():
    return os.environ.get('量概念_順位', '1') != '0'
if 概念開():
    try:
        import 規則語言 as _規語
        _序詞 = {w: int(v) for w, v in _規語.值('量·順位·序詞', '序').items()} or _序詞
        _軸 = {w: int(v) for w, v in _規語.值('量·順位·端', '軸').items()} or _軸
        _對 = _規語.值('量·順位·端', '對端') or _對
        _序式 = re.compile('(?i)\\b(?P<k>' + _規語.編譯('量·順位·序數字') + '|' + _規語.編譯('量·順位·序詞') + ')(?: (?:place|position))? from the (?P<s>' + _規語.編譯('量·順位·端') + ')(?: (?:end|side|floor))?\\b')
    except Exception:
        _序式 = None
if not 概念開() or _序式 is None:
    _序式 = re.compile('(?i)\\b(?P<k>\\d+(?:st|nd|rd|th)|' + '|'.join(_序詞) + ')(?: (?:place|position))? from the (?P<s>left|right|front|back|top|bottom)(?: (?:end|side|floor))?\\b')

def 開():
    return os.environ.get('英文讀解_七六順位', '1') == '1'

def 適用(q):
    return bool(_序式.search(q)) or (概念開() and _序名式() is not None and bool(re.search('(?i)\\b' + _序名式() + '\\b', q)))
_數字詞 = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}

def _序名式():
    try:
        import 規則語言 as _規語
        return '(?:' + _規語.編譯('量·順位·序數字') + '|' + _規語.編譯('量·順位·序詞') + '|' + _規語.編譯('量·順位·末') + ')'
    except Exception:
        return None

def _序值(t, N=None):
    t = t.lower()
    if re.match('\\d', t):
        return int(re.match('\\d+', t).group(0))
    if t in _序詞:
        return _序詞[t]
    return N

def _整數(t):
    t = t.lower().replace(',', '')
    return int(t) if t.isdigit() else _數字詞.get(t)
_數式 = '(?:\\d[\\d,]*|zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty)'

def _項值(q, 問):
    序 = _序名式()
    m問 = re.search('[^.?!]*\\?\\s*$', q.strip())
    身 = q.strip()[:m問.start()] if m問 else q
    項 = {}
    末值 = None
    for m in re.finditer('(?i)\\bthe (?P<k>' + 序 + ')(?: [a-z]+)?,? (?:one )?(?:was|is|had|has|weighed|weighs|cost|costs|contained|contains|held|holds|measured|measures|scored|took|takes)(?: [a-z]+)? (?P<v>\\d+(?:\\.\\d+)?)\\b', 身):
        k = _序值(m.group('k'))
        v = Fraction(m.group('v'))
        if re.search('\\d', re.split('[.!?]', 身[m.end():], maxsplit=1)[0]):
            return None
        if k is None:
            if 末值 is not None:
                return None
            末值 = v
        else:
            if k in 項:
                return None
            項[k] = v
    if len(項) + (末值 is not None) < 2:
        return None
    if 末值 is not None:
        if sorted(項) != list(range(1, len(項) + 1)):
            return None
        項[len(項) + 1] = 末值
    N = max(項)
    問序 = [_序值(x, N) for x in re.findall('(?i)\\bthe (' + 序 + ')\\b', 問)]
    if not 問序 or any((k is None or k not in 項 for k in 問序)):
        return None
    if re.search('(?i)\\bdifference\\b|\\bhow much (?:more|less|heavier|lighter)\\b|\\bhow many more\\b', 問) and len(問序) == 2:
        v = abs(項[問序[0]] - 項[問序[1]])
        return (v, f'順位表 { {k: str(v) for k, v in sorted(項.items())}}（last＝第 {N} 個）→ 第 {問序[0]} 與第 {問序[1]} 差 {v}')
    if re.search('(?i)\\b(?:total|altogether|in all|combined|sum)\\b', 問) and len(問序) >= 2:
        v = sum((項[k] for k in 問序))
        return (v, f"順位表 { {k: str(v) for k, v in sorted(項.items())}} → 第 {'、'.join(map(str, 問序))} 個合計 {v}")
    if len(問序) == 1:
        return (項[問序[0]], f'順位表 { {k: str(v) for k, v in sorted(項.items())}}（last＝第 {N} 個）→ 第 {問序[0]} 個＝{項[問序[0]]}')
    return None

def _層移動(q, 問):
    import 規則語言 as _規語
    序 = _序名式()
    if not re.search('(?i)\\bhow many floors\\b', 問):
        return None
    m0 = re.search('(?i)\\b(?:started|starts|start|began|begins|was) (?:on|at|from) the (?P<k>' + 序 + ') floor\\b', q)
    if not m0:
        return None
    p = _序值(m0.group('k'))
    if p is None:
        return None
    向 = {w: int(v) for w, v in _規語.值('量·順位·升降', '正負').items()}
    步們 = []
    for m in re.finditer('(?i)\\b(?:(?:went|goes|go|moved|moves|took the elevator|rode the elevator|climbed)\\s+)?(?P<d>' + _規語.編譯('量·順位·升降') + ') (?:another )?(?P<n>' + _數式 + ') (?:more )?floors?\\b', q[m0.end():]):
        n = _整數(m.group('n'))
        if n is None:
            return None
        步們.append(向[m.group('d').lower()] * n)
    if not 步們:
        return None
    頂 = re.search('(?i)\\b(?P<n>' + _數式 + ') floors? (?:away )?from the top\\b|\\b(?P<n2>' + _數式 + ') floors? below the top\\b', q)
    if not 頂:
        return None
    n = _整數(頂.group('n') or 頂.group('n2'))
    位 = p + sum(步們)
    if n is None or 位 < 1:
        return None
    v = 位 + n
    return (v, f"從第 {p} 層 {'、'.join((f'{s:+d}' for s in 步們))} → 第 {位} 層；離頂 {n} 層 → 共 {v} 層")

def _概念三型(q):
    if not 概念開() or _序名式() is None:
        return None
    m問 = re.search('[^.?!]*\\?\\s*$', q.strip())
    問 = m問.group(0) if m問 else ''
    if not 問:
        return None
    for f in (_項值, _層移動):
        try:
            x = f(q, 問)
        except Exception:
            x = None
        if x is not None:
            return x
    return None

def 前後(q):
    if not 概念開() or not 開():
        return None
    import 規則語言 as _規
    m問 = re.search('[^.?!]*\\?\\s*$', q.strip())
    if not m問:
        return None
    問, 身 = (m問.group(0), q.strip()[:m問.start()])
    身 = re.sub('(?i)\\b(' + '|'.join((k for k in _詞數 if k != 'zero')) + ')\\b', lambda m: str(_詞數[m[1].lower()]), 身)
    前, 後 = (_規.編譯('量·順位·前方'), _規.編譯('量·順位·後方'))
    a = re.findall(f'\\b(\\d+) ([a-z]+)\\b(?:(?!\\b(?:{後})\\b)[^.,;])*?\\b(?:{前}) ([A-Z][a-z]+|him|her|them)\\b', 身)
    b = re.findall(f'\\b(\\d+)\\b(?:(?!\\b(?:{前})\\b)[^.,;])*?\\b(?:{後}) ([A-Z][a-z]+|him|her|them)\\b', 身)
    if len(a) != 1 or len(b) != 1 or len(re.findall('\\d+', 身)) != 2 or re.search(f'(?i)\\b(?:{前}|{後})\\b', 問):
        return None
    (n, x, p), (k, p2) = (a[0], b[0])
    if p[0].islower():
        return None
    if p2 != p and p2[0].isupper():
        return (None, f'前後順位不是同一人（{p}／{p2}）：兩段不在同一條線上，不能相加')
    if not re.search(f"(?i)\\bhow many {re.escape(x[:-1] if x.endswith('s') else x)}", 問) or not re.search('(?i)\\b(?:in total|total|in all|altogether|are there|in the (?:race|line|queue|row))\\b', 問):
        return None
    v = int(n) + 1 + int(k)
    return (v, f'{p} 前面 {n}＋{p} 自己 1＋後面 {k}＝{v}')

def _序(t):
    t = t.lower()
    return int(re.match('\\d+', t).group(0)) if t[0].isdigit() else _序詞[t]

def _收(v, 說):
    return {'status': 'ok', '路由': '英文讀解', 'value': int(v) if Fraction(v).denominator == 1 else float(v), '推測': False, '過程': [f'短句：（讀英文七六 順位）{說}', f'答：{v}']}

def 算(q):
    m問 = re.search('[^.?!]*\\?\\s*$', q.strip())
    問 = m問.group(0) if m問 else q.strip().split('. ')[-1]
    序們 = [(_序(m.group('k')), m.group('s').lower(), m.start(), m.end()) for m in _序式.finditer(q)]
    if not 序們:
        return _概念三型(q)
    去序 = _序式.sub(' ', q)
    去序 = re.sub('(?i)the number of [a-z ]+ in each [a-z]+ is the same', ' ', 去序)
    數們 = [int(x) for x in re.findall('(?<![\\w.])\\d+(?![\\w.])', 去序)]
    去序 = re.sub('(?i)\\b(?:the|these|those) two\\b|\\bone (?:floor|row|side|of)\\b', ' ', 去序)
    數們 += [_詞數[w.lower()] for w in re.findall('(?i)\\b(?:' + '|'.join((k for k in _詞數 if k != 'zero')) + ')\\b(?! of\\b)', 去序)]
    if re.search('(?i)\\bbetween\\b', 問):
        if len(序們) != 2 or len(數們) > 1:
            return None
        (a, sa, *_), (b, sb, *_) = 序們
        if _軸[sa] != _軸[sb]:
            return None
        if sa == sb:
            if 數們 and 數們[0] < max(a, b):
                return None
            v = abs(a - b) - 1
            說 = f'同一端數 {a}、{b} → 中間 {v}'
        else:
            if len(數們) != 1:
                return None
            N = 數們[0]
            p1, p2 = (a, N - b + 1)
            if not (1 <= p2 <= N and a <= N):
                return None
            v = abs(p1 - p2) - 1
            說 = f'{N} 個一排：{a}th from the {sa}＝位置 {p1}；{b}th from the {sb}＝位置 {p2} → 中間 {v}'
        return (v, 說) if v >= 0 else None
    if not re.search('(?i)\\b(?:total|how many|in all|altogether|in totality)\\b', 問) or 數們:
        return None
    if os.environ.get('英文讀解_七六順位_同人', '1') != '0':
        主們 = set()
        for _k, _s, st, _e in 序們:
            頭 = re.split('[.;!?]|,\\s*(?:and\\s+)?|\\band\\b', q[:st])[-1]
            m主 = re.match('(?i)\\s*(?:in [^,]*?,\\s*)?(?P<n>.+?)\\s+(?:is|was|are|were|stands?|stood|sits?|sat|ranks?|ranked|finished|came|placed|lives?|lived|parks?|parked)\\b', 頭)
            if not m主:
                continue
            n = re.sub('(?i)^(?:the|a|an)\\s+', '', m主.group('n').strip()).lower()
            if n in ('he', 'she', 'it', 'they', 'i', 'we', 'you', 'this', 'that'):
                continue
            主們.add(n)
        if len(主們) > 1:
            return None
    軸們 = {}
    for k, s, *_ in 序們:
        軸們.setdefault(_軸[s], {}).setdefault(s, []).append(k)
    v, 說們 = (1, [])
    for 軸, d in 軸們.items():
        if len(d) != 2 or any((len(x) != 1 for x in d.values())):
            return None
        (s1, (k1,)), (s2, (k2,)) = d.items()
        n = k1 + k2 - 1
        v *= n
        說們.append(f'{k1}th from the {s1}＋{k2}th from the {s2}−1＝{n}')
    return (v, '；'.join(說們) + (f' → 相乘 {v}' if len(軸們) > 1 else ''))

def 解(q):
    try:
        x = 算(q)
    except Exception:
        return None
    if x is None or x[0] <= 0:
        return None
    return _收(x[0], x[1])
