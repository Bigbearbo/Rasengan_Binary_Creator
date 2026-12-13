# -*- coding: utf-8 -*-
import re
WORDNUM = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'fifteen': 15, 'twenty': 20, 'a': 1, 'an': 1}
TIME_UNITS = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year'}
SHIFT_RE = re.compile('\\b(?:in|after)\\s+(\\d+|[a-z]+)\\s+(years?)\\b(?!\\s+(?:ago|old|before))|\\b(\\d+|[a-z]+)\\s+(years?)\\s+(?:from now|later|ago)\\b', re.I)
CHECK_TIMES_MORE = False
TIMES_MORE_RE = re.compile('\\b(\\d+|[a-z]+)\\s+times\\s+(more|less|fewer|older|younger|bigger|larger|smaller|taller|longer)\\s+than\\b|\\b(\\d+|[a-z]+)\\s+times\\s+more\\b|\\btwice\\s+more\\b', re.I)
WH_RE = re.compile('\\b(how|what|which|when)\\b', re.I)

def _num(w):
    w = w.lower()
    if w.isdigit():
        return int(w)
    return WORDNUM.get(w)

def _question(sents):
    q = [s for s in sents if '?' in s] or sents[-1:]
    s = q[-1]
    m = list(WH_RE.finditer(s))
    return s[m[0].start():] if m else s

def _ask(lines):
    a = [l for l in lines if l.lstrip().startswith('ask(')]
    return a[-1].split(' "')[0] if a else ''

def 守門(sents, lines):
    out = []
    q = _question(sents)
    ask = _ask(lines or [])
    if not ask:
        return out
    nums = {int(x) for x in re.findall('(?<![\\w.])(\\d+)(?![\\w.])', ask)}
    is_age = re.search('\\b(old|older|younger|age|ages)\\b', q, re.I) or any((', year,' in l for l in lines or []))
    for m in SHIFT_RE.finditer(q) if is_age else []:
        w = m.group(1) or m.group(3)
        n = _num(w) if w else None
        if n is not None and n not in nums:
            out.append(f'語意：所求時點沒寫進 ask（問句「{m.group(0)}」）')
            break
    if re.search('\\bbefore\\s+(he|she|they|we|i)\\b', q, re.I) and re.search('have\\([^()]*,\\s*now\\)\\)*\\.?$', ask) and ('ref(' not in ask):
        out.append('語意：問 before 的量，ask 卻是現在的量')
    full = ' '.join(sents)
    if CHECK_TIMES_MORE and TIMES_MORE_RE.search(full):
        out.append('語意：N times more 多義（N 倍／N＋1 倍）')
    mq = re.search('\\bhow many (seconds?|minutes?|hours?|days?|weeks?|months?|years?)\\b', q, re.I)
    if mq:
        u = mq.group(1).lower().rstrip('s')
        conv = re.findall('convert\\(.*?,\\s*(\\w+),\\s*(\\w+)\\)', ask)
        tgt = [b for a, b in conv if b in TIME_UNITS]
        if tgt and u not in tgt:
            out.append(f'語意：問句問 {u}，ask 換成 {tgt[-1]}')
    if USE_V2:
        out += 守門2(sents, lines or [])
    if 所求人物覆核開():
        out += 所求人物覆核(sents, lines or [])
    return out
USE_V2 = True
LEN_UNIT = {'inch': 'inch', 'inches': 'inch', 'foot': 'foot', 'feet': 'foot', 'yard': 'yard', 'yards': 'yard', 'meter': 'meter', 'meters': 'meter', 'm': 'meter', 'cm': 'cm', 'centimeter': 'cm', 'centimeters': 'cm', 'mile': 'mile', 'miles': 'mile', 'km': 'km'}
TIME_WORD_RE = re.compile('\\b(used to|originally|initially|at first|previously|last year|before)\\b', re.I)

def _body(l):
    return l.split(' "')[0].strip().rstrip('.')

def _src(l):
    m = re.search('"(.*)"', l)
    return m.group(1) if m else ''

def parse_expr(t):
    pos = [0]

    def ws():
        while pos[0] < len(t) and t[pos[0]] == ' ':
            pos[0] += 1

    def node():
        ws()
        if pos[0] < len(t) and t[pos[0]] == '[':
            pos[0] += 1
            items = []
            while pos[0] < len(t):
                ws()
                if t[pos[0]] == ']':
                    pos[0] += 1
                    break
                items.append(node())
                ws()
                if pos[0] < len(t) and t[pos[0]] == ',':
                    pos[0] += 1
            return ('list', items)
        w = re.match('[^(),\\[\\]]*', t[pos[0]:]).group(0)
        pos[0] += len(w)
        if pos[0] < len(t) and t[pos[0]] == '(':
            pos[0] += 1
            args = []
            while pos[0] < len(t):
                ws()
                if t[pos[0]] == ')':
                    pos[0] += 1
                    break
                args.append(node())
                ws()
                if pos[0] < len(t) and t[pos[0]] == ',':
                    pos[0] += 1
            return (w.strip(), args)
        return w.strip()
    return node()

def _deg(e, u):
    if not isinstance(e, tuple):
        return 0
    f, a = e
    if f == 'have' and len(a) >= 2:
        return 1 if LEN_UNIT.get(a[1]) == u else 0
    if f == 'rate' and len(a) >= 4:
        return int(LEN_UNIT.get(a[1]) == u) - int(LEN_UNIT.get(a[3]) == u)
    if f == 'mul':
        return sum((_deg(x, u) for x in a))
    if f == 'div' and len(a) == 2:
        return _deg(a[0], u) - _deg(a[1], u)
    if f in ('add', 'sub'):
        return max((_deg(x, u) for x in a), default=0)
    if f == 'convert' and len(a) == 3 and (LEN_UNIT.get(a[2]) == u):
        return _deg(a[0], LEN_UNIT.get(a[1]))
    return 0

def area_linear_convert(lines):

    def walk(e):
        if not isinstance(e, tuple):
            return False
        f, a = e
        if f == 'convert' and len(a) == 3 and isinstance(a[1], str) and isinstance(a[2], str) and LEN_UNIT.get(a[1]) and LEN_UNIT.get(a[2]) and (_deg(a[0], LEN_UNIT[a[1]]) >= 2):
            return True
        return any((walk(x) for x in a if isinstance(x, tuple)))
    for l in lines:
        try:
            if walk(parse_expr(_body(l))):
                return True
        except Exception:
            pass
    return False

def _changes(lines):
    ch = {}
    for l in lines:
        m = re.match('change\\(([^,]+), ([^,]+), (.*), ([^,()]+)\\)$', _body(l))
        if m:
            ch.setdefault((m.group(1).strip(), m.group(2).strip()), []).append((m.group(4).strip(), m.group(3)))
    return ch

def change_ref_ambiguous(lines):
    ch = _changes(lines)
    for (e, u), lst in ch.items():
        for t, amt in lst:
            if 'share(' in amt:
                continue
            for r in re.finditer('ref\\(([^,]+), ([^,]+), ([^,()]+)\\)', amt):
                key, rt = ((r.group(1).strip(), r.group(2).strip()), r.group(3).strip())
                if key not in ch:
                    continue
                times = [x[0] for x in ch[key]]
                if key != (e, u) and (rt == 'now' or rt in times):
                    return '語意：變化量引到別的量變化後的狀態（增量／累計不明）'
                if rt not in ('start', 'now', '-') and rt in times:
                    return '語意：變化量引到某時點的累計（增量／累計不明）'
    return None

def 守門2(sents, lines):
    out = []
    full = ' '.join(sents)
    q = _question(sents)
    if re.search('\\b\\d[\\d,]*\\s*(B\\.?C\\.?E?|BCE)\\b', full):
        out.append('語意：西元前年份（BC）的先後與數值方向相反')
    if area_linear_convert(lines):
        out.append('語意：面積（長度×長度）只用長度換算')
    if re.search('\\btwice\\s+more\\b', full, re.I):
        out.append('語意：twice more 多義（2 倍／3 倍）')
    tp = {}
    for l in lines:
        m = re.match('have\\(([^,]+), ([^,]+), .*, (start|now)\\)$', _body(l))
        if m:
            tp.setdefault((m.group(1).strip(), m.group(2).strip()), set()).add(m.group(3))
    for l in lines:
        m = re.match('(times|differ)\\(([^,()]+), ([^,()]+), ([^,()]+),', _body(l))
        if m and TIME_WORD_RE.search(_src(l)) and (len(tp.get((m.group(3).strip(), m.group(4).strip()), ())) >= 2):
            out.append('語意：比較句有時間詞，被比的量有兩個時點')
            break
    g = change_ref_ambiguous(lines)
    if g:
        out.append(g)
    if re.search('\\b(deep|depth|underground|below|beneath)\\b', full, re.I) and any((_body(l).startswith('differ(') and re.search('\\b(higher|shallower|above)\\b', _src(l), re.I) for l in lines)):
        out.append('語意：深度題的 higher／shallower（方向相反）')
    if re.search('\\bweekdays?\\b', full, re.I) and re.search('\\bweek\\b', q, re.I) and (not any((re.search('(?<![\\w.])5(?![\\w.])', _body(l)) for l in lines))) and (not re.search('\\bfive\\b', full, re.I)):
        out.append('語意：weekdays＝5 天，問每週卻沒乘 5')
    return out
強制 = None
子規則 = {'人物': True, '群體': True, '重複': True, '抵銷': True}
_非人名 = {'how', 'what', 'which', 'when', 'who', 'whom', 'whose', 'where', 'why', 'if', 'the', 'a', 'an', 'in', 'on', 'at', 'for', 'and', 'but', 'so', 'then', 'mr', 'mrs', 'ms', 'dr', 'i', 'is', 'are', 'was', 'were', 'does', 'did', 'do', 'will', 'would', 'can', 'could', 'after', 'before', 'each', 'every', 'all', 'both', 'there', 'this', 'that', 'it', 'january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'christmas', 'halloween', 'easter', 'thanksgiving', 'us', 'usd', 'am', 'pm'}
_群數 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}
_群_RE = re.compile('\\b(?:the|all|all of the|all the|each of the|these|those)\\s+(two|three|four|five|six|seven|eight|nine|ten)\\b(?!\\s+(?:times|percent|%|dollars?|cents?|hours?|minutes?|seconds?|days?|weeks?|months?|years?|more|less|fewer|of them each))', re.I)
_比_RE = re.compile('\\b(?:twice|thrice|half|\\w+ times|\\d+ times)\\s+as\\s+\\w+(?:\\s+\\w+)?\\s+as\\b|\\bas\\s+\\w+\\s+as\\b|\\btwice\\b|\\bthrice\\b|\\bhalf\\b|\\b\\w+ times\\b|\\b(?:more|less|fewer|older|younger|taller|shorter|longer|heavier)\\s+than\\b', re.I)

def 所求人物覆核開():
    if 強制 is not None:
        return bool(強制)
    try:
        import sys as _sys
        if '__internal__/團隊系統' not in _sys.path:
            _sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get('所求人物覆核_開', 0)))
    except Exception:
        return False

def _toks(s):
    return set(re.findall('[a-z]+', s.lower()))

def _sn(l):
    m = re.search('#(\\d+)\\s*$', l.strip())
    return int(m.group(1)) if m else None

def _canon(e):
    return repr(e)

def _self_cancel(e):
    if not isinstance(e, tuple):
        return False
    f, a = e
    if f == 'div' and len(a) == 2 and isinstance(a[0], tuple) and (a[0][0] == 'mul'):
        fac = {_canon(x) for x in a[0][1]}
        if _canon(a[1]) in fac:
            return True
    return any((_self_cancel(x) for x in a if isinstance(x, tuple)))

def 所求人物覆核(sents, lines):
    out = []
    asks = [l for l in lines if l.lstrip().startswith('ask(')]
    if not asks:
        return out
    ask = _body(asks[-1])
    facts = [l for l in lines if not l.lstrip().startswith('ask(')]
    q = _question(sents)
    at, ft = (_toks(ask), set().union(*[_toks(_body(l)) for l in facts]) if facts else set())
    if 子規則['人物']:
        names = []
        for w in re.findall("\\b([A-Z][a-z]+)(?:'s)?\\b", q):
            lw = w.lower()
            if lw not in _非人名 and lw not in names:
                names.append(lw)
        known = [n for n in names if n in ft]
        miss = [n for n in known if n not in at]
        allnames = {w.lower() for s_ in sents for w in re.findall('\\b([A-Z][a-z]+)\\b', s_)} - _非人名
        at_out = _toks(re.sub('\\[[^\\[\\]]*\\]', ' ', ask))
        qfull = next((s_ for s_ in reversed(sents) if '?' in s_), q)
        inq = {w.lower() for w in re.findall('\\b([A-Z][a-z]+)\\b', qfull)}
        other = [n for n in allnames if n in at_out and n not in known and (n not in inq)]
        if known and len(miss) == len(known) and other:
            out.append(f'所求：問句問 {miss[0]}，ask 卻是 {other[0]}')
    if 子規則['群體']:
        want = None
        m = _群_RE.search(q)
        if m:
            want = _群數[m.group(1).lower()]
        elif re.search('\\bboth\\b(?!\\s+(?:\\d|in\\b|on\\b|years?|days?|weeks?|months?|times|of the (?:days|years|weeks)))', q, re.I):
            want = 2
        _nm = {w.lower() for s_ in sents for w in re.findall('\\b([A-Z][a-z]+)\\b', s_)} - _非人名
        lists = [L for L in re.findall('\\[([^\\[\\]]*)\\]', ask) if [x for x in L.split(',') if x.strip()] and all((x.strip() in _nm for x in L.split(',') if x.strip()))]
        if want and lists and all((len([x for x in L.split(',') if x.strip()]) != want for L in lists)):
            out.append(f"所求：問句說 {(m.group(0) if m else 'both')}（{want}），ask 名單人數不符")
    if 子規則['重複']:
        from collections import Counter as _C
        by = {}
        for l in facts:
            n = _sn(l)
            if n is not None:
                by.setdefault(n, []).append(_body(l))
        for n, bs in by.items():
            dup = [b for b, c in _C(bs).items() if c >= 2]
            if dup and 1 <= n <= len(sents) and (len(_比_RE.findall(sents[n - 1])) >= 2):
                out.append(f'所求：第 {n} 句兩個說法讀成同一行（{dup[0]}）')
                break
    if 子規則['抵銷']:
        try:
            if _self_cancel(parse_expr(ask)):
                out.append('所求：ask 除以自己的乘數（自我抵銷）')
        except Exception:
            pass
    return out
