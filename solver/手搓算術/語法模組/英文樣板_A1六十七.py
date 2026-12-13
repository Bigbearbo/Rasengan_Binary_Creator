# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
from fractions import Fraction as F
import 數詞 as _數詞表
_數詞 = {**_數詞表.一到(12), 'twenty': 20, 'fifty': 50, 'hundred': 100}
_分詞 = {'half': F(1, 2), 'a half': F(1, 2), 'one half': F(1, 2), 'a third': F(1, 3), 'one third': F(1, 3), 'one-third': F(1, 3), 'a quarter': F(1, 4), 'one quarter': F(1, 4), 'one-quarter': F(1, 4), 'a fourth': F(1, 4), 'one fourth': F(1, 4), 'one-fourth': F(1, 4), 'a fifth': F(1, 5), 'one fifth': F(1, 5), 'one-fifth': F(1, 5)}
_倍詞 = {'twice': F(2), 'double': F(2), 'doubled': F(2), 'doubles': F(2), 'triple': F(3), 'tripled': F(3), 'triples': F(3), 'thrice': F(3), 'quadruple': F(4), 'quadrupled': F(4), 'quadruples': F(4)}
_照抄行 = re.compile('^\\s*(?:（|說法|改寫|輸入標準化|短句：.*[a-z]{3,} [a-z]{3,} [a-z]{3,})')
_比較 = '(?:more|greater|larger|bigger|heavier|longer|taller|older|higher|faster|richer|further|farther)'

def _開(條):
    return os.environ.get('A1六十七', '1') != '0' and f'--不要A1六十七{條}' not in sys.argv

def _陳述(q):
    out = []
    for s in _句成.切句(q.strip()):
        if s.endswith('?'):
            m = re.match('(?i)\\s*if\\b(.*?),\\s*(?:what|how|who|which|when)\\b', s)
            if m:
                out.append(m.group(1))
            continue
        out.append(s)
    return ' '.join(out)

def _算式行(r):
    return [str(x) for x in r.get('過程') or [] if not _照抄行.search(str(x))]

def _數(t):
    t = t.lower()
    if t in _數詞:
        return F(_數詞[t])
    try:
        return F(t)
    except (ValueError, ZeroDivisionError):
        return None

def _因子們(文):
    out = []
    低 = 文.lower()
    for m in re.finditer(f"\\b(\\d+(?:\\.\\d+)?|{'|'.join(_數詞)}|{'|'.join(sorted(_分詞, key=len, reverse=True))})[ -](?:times|fold)\\b(?=\\s+(?:as|more|less|fewer|larger|bigger|greater|the|that|what|his|her|their|its|this|my|{_比較[3:-1]})\\b)", 低):
        w = m.group(1)
        f = _分詞.get(w) or _數(w)
        if not f:
            continue
        後 = 低[m.end():m.end() + 40]
        if f < 1 and re.match(f'\\s+{_比較}\\b', 後):
            out.append((m.group(0), {f + 1}))
        elif re.match(f'\\s+{_比較}\\b', 後):
            out.append((m.group(0), {f, f + 1}))
        else:
            out.append((m.group(0), {f}))
    for w, f in _倍詞.items():
        if re.search(f'\\b{w}\\b', 低):
            out.append((w, {f}))
    for m in re.finditer('\\b(?:a|one)[ -](?:third|quarter|fourth|fifth) of\\b|\\bhalf\\b', 低):
        w = m.group(0)
        前 = 低[max(0, m.start() - 12):m.start()]
        後 = 低[m.end():m.end() + 12]
        if w == 'half' and (re.search('\\band a $|\\b(?:a|one)[ -]?$|\\d[ -]?$', 前) or re.match('[ -](?:an? |past|hour|dozen|price|time|way|mile|year|day|cup|pound|gallon|inch|foot|liter)', 後)):
            continue
        if re.search(f"\\b(?:\\d+|{'|'.join(_數詞)})[ -]?(?:times|fold)\\s*$", 前):
            continue
        if w == 'half' and re.search('\\btimes\\s*$', 前):
            continue
        f = _分詞.get(w.replace(' of', '')) if w != 'half' else F(1, 2)
        if f:
            out.append((w, {f}))
    return out

def _有算子(f, 行文):

    def 寫法(x):
        s = {str(x)}
        if x.denominator != 1:
            s.add(f'{x.numerator}/{x.denominator}')
            d = float(x)
            if abs(d * 1000 - round(d * 1000)) < 1e-09:
                s.add('%g' % d)
                s.add(('%g' % d).lstrip('0'))
        return {re.escape(t) for t in s}
    樣 = []
    for t in 寫法(f):
        樣 += [f'[×*x]\\s*\\(?{t}(?![\\d./])', f'(?<![\\d./]){t}\\)?\\s*[×*x(]', f'(?<![\\d./]){t}\\s*times\\b']
    if f.denominator == 1 or f.numerator == 1:
        k = f.numerator if f.denominator == 1 else f.denominator
        樣 += [f'[÷/]\\s*{k}(?![\\d.])']
        if f.numerator == 1 and f.denominator != 1:
            樣 += [f'(?<![\\d./])1\\s*/\\s*{k}(?![\\d.])', f'{round(100 / k)}\\s*%']
    if f > 1 and f.denominator != 1:
        k = f.denominator
        樣 += [f'\\+[^；;=＝]*[/÷]\\s*{k}(?![\\d.])']
    return any((re.search(p, 行文) for p in 樣))
_變算 = re.compile('[a-z]{2,}\\s*(?:[+−*/×÷]|\\s-\\s?|-(?=\\d))|(?:[+−*/×÷]|\\s-\\s?)\\s*\\(?[a-z]{2,}')

def _是等式行(x):
    for 段 in re.split('[；;]', x.lower()):
        m = re.search('[=＝]', 段)
        if m and _變算.search(re.sub('\\btimes\\b', ' ', 段[m.end():])):
            return True
    return False

def _數集(s):
    out = set()
    for t in re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?(?:/\\d+)?', s.replace(',', '')):
        try:
            out.add(F(t))
        except (ValueError, ZeroDivisionError):
            pass
    return out

def _值用到(f, 題, 過):
    基 = 題 | 過
    基 = 基 | {x - y for x in 基 for y in 基 if x > y} | {x + y for x in 基 for y in 基}
    for b in 基:
        候 = {f * b, b / f} | {f * b + c for c in 題} | {f * b - c for c in 題}
        if 候 & 過 - {b}:
            return True
    return False

def _倍數算子(q, r):
    文 = _陳述(q)
    因們 = _因子們(文)
    if not 因們:
        return None
    if any((re.match('\\s*(?:改寫後重讀|說法改寫)', str(x)) for x in r.get('過程') or [])):
        return None
    行們 = _算式行(r)
    行文 = ' '.join(行們).lower()
    有等式 = any((_是等式行(x) for x in 行們))
    if not 有等式:
        題 = _數集(q) | {F(v) for w, v in _數詞.items() if re.search(f'\\b{w}\\b', q.lower())}
        過 = _數集(re.sub('答：.*', '', 行文))
        for w, fs in 因們:
            if re.search(f'(?<![a-z]){re.escape(w)}(?![a-z])', 行文):
                continue
            if not any((_值用到(f, 題, 過) or _有算子(f, 行文) for f in fs)):
                return f"倍數詞未用：陳述句「{w}」，過程數值找不到 {'／'.join(('×' + str(f) for f in sorted(fs)))} 的結果"
        return None
    for w, fs in 因們:
        需加一 = any((f > 1 and f.denominator != 1 for f in fs))
        if not 需加一 and re.search(f'(?<![a-z]){re.escape(w)}(?![a-z])', 行文):
            continue
        if not any((_有算子(f, 行文) for f in fs)):
            return f"倍數詞未當算子：陳述句「{w}」，算式行找不到 {'／'.join(('×' + str(f) for f in sorted(fs)))}"
    return None
_尺寸 = re.compile('(?<![\\w.])(\\d+(?:\\.\\d+)?)[ -]?(?:-?(?:foot|feet|ft|inch|inches|in|meters?|m|cm|centimeters?|yards?|yd|miles?|km|units?)\\b[ -]?)?\\s*(?:by|x|×)\\s*(\\d+(?:\\.\\d+)?)(?![\\d.])', re.I)

def _尺寸積(q, r):
    文 = _陳述(q)
    行們 = _算式行(r)
    行文 = ' '.join(行們).lower()
    for m in _尺寸.finditer(文):
        前 = 文[max(0, m.start() - 30):m.start()].lower()
        if re.search('\\b(?:divid\\w*|multipl\\w*|increas\\w*|decreas\\w*|reduc\\w*|rais\\w*|cut|split|drop\\w*|grow\\w*|went (?:up|down)|rose|fell)\\s+(?:\\S+\\s+){0,3}$', 前):
            continue
        中 = 文[m.start():m.end()].lower()
        if ' by ' not in f' {中} ' and 'x' not in 中 and ('×' not in 中):
            continue
        a, b = (F(m.group(1)), F(m.group(2)))
        積 = a * b
        if re.search(f'(?<![\\d./]){re.escape(m.group(1))}\\s*[×*x]\\s*{re.escape(m.group(2))}(?![\\d.])|(?<![\\d./]){re.escape(m.group(2))}\\s*[×*x]\\s*{re.escape(m.group(1))}(?![\\d.])', 行文):
            continue
        數們 = set()
        for t in re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?(?:/\\d+)?', 行文.replace(',', '')):
            try:
                數們.add(F(t))
            except (ValueError, ZeroDivisionError):
                pass
        if 積 in 數們:
            continue
        return f'尺寸積未算：陳述句「{m.group(0)}」，過程沒有 {m.group(1)}×{m.group(2)}＝{積}'
    return None

def _部分轉類(q, r):
    文 = _陳述(q)
    m = re.search("\\bsome of (?:them|these|those|the \\w+)\\b[^.?!;]*?\\b(?:turned out to be|were actually|are actually|were really|are really|were in fact|were not|weren't)\\b", 文, re.I)
    if not m:
        return None
    行文 = ' '.join(_算式行(r))
    if re.search('[+\\-−＋－]', re.sub('答：.*', '', 行文)):
        return None
    return f'部分轉類：陳述句「{m.group(0)[:60]}」＝原數是總數，算式行沒有分開兩類的加減'
_條們 = (('倍數算子', _倍數算子), ('尺寸積', _尺寸積), ('部分轉類', _部分轉類))

def 拒因(q, r, *, 記錄=False):
    if not isinstance(r, dict) or r.get('status') != 'ok' or os.environ.get('A1六十七', '1') == '0':
        return None
    for 名, f in _條們:
        if not _開(名):
            continue
        try:
            x = f(q, r)
        except Exception:
            x = None
        if x:
            if 記錄:
                import 規則事件 as _規事
                _規事.記('A1六十七 ' + 名, f, {'答': str(r.get('value'))}, {'A1候選答': None, '拒因': str(x)})
            return x
    return None

def 出口(q, 名, r):
    if 拒因(q, r, 記錄=True):
        return None
    return (名, r)
if __name__ == '__main__':
    for x in sys.argv[1:]:
        if not x.startswith('--'):
            print(_因子們(_陳述(x)))
