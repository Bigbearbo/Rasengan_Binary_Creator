# -*- coding: utf-8 -*-
from __future__ import annotations
from collections import OrderedDict
from fractions import Fraction
import importlib.util
import json
from pathlib import Path
import re
from pathlib import Path as _語法模組路
import sys as _語法模組sys
if str(_語法模組路(__file__).resolve().parents[1]) not in _語法模組sys.path:
    _語法模組sys.path.append(str(_語法模組路(__file__).resolve().parents[1]))
import 題文正規
import sys
import threading
HERE = Path(__file__).resolve().parent
GM_DIR = HERE.parent
ENGINE_PATH = GM_DIR.parent / '規則樹' / 'engine.py'
_LOAD_LOCK = threading.RLock()
_DONE = {}

def _load(name, path):
    mod = _DONE.get(name)
    if mod is not None:
        return mod
    with _LOAD_LOCK:
        if name in _DONE:
            return _DONE[name]
        if name in sys.modules:
            mod = sys.modules[name]
            if not getattr(mod, '__b4_loading__', False):
                _DONE[name] = mod
            return mod
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        mod.__b4_loading__ = True
        sys.modules[name] = mod
        try:
            spec.loader.exec_module(mod)
        except BaseException:
            sys.modules.pop(name, None)
            raise
        mod.__b4_loading__ = False
        _DONE[name] = mod
        return mod
gm = _load('語法模組', GM_DIR / 'api.py')
_ENGINE = None
ENABLE_BOUND_RATIO_CONVERSION = True
_TL = threading.local()

def _uctx():
    pu = getattr(_TL, 'pu', None)
    return gm.units.UnitContext(pu) if pu is not None and pu.defs else gm.units.UnitContext()

def engine_value(prefix):
    global _ENGINE
    eng = _ENGINE
    if eng is None:
        with _LOAD_LOCK:
            if _ENGINE is None:
                _ENGINE = _load('規則樹_engine', ENGINE_PATH)
            eng = _ENGINE
    return eng.value(prefix)

class Refuse(Exception):

    def __init__(self, reason, detail=''):
        super().__init__(f'{reason}: {detail}' if detail else reason)
        self.reason, self.detail = (reason, detail)
NONE = (None, '', '—', '-')
IMPERATIVE_Q = re.compile('(?:^|[.!?;:]\\s+)(?:please\\s+)?(?:find|write|calculate|compute|determine|figure|work|tell|give|choose|select|count|express|round|list|name)(?:\\s+out)?\\b', re.I)
END_T = ('現在', 'now', '末', 'end')
HYP_OK = {'變化', '移轉', '購買', '擁有', '數量', '時段', '速率', '單價', '比較差', '比較倍', '比例份', '部分整體'}
HYP_EQ_EVENTS = {'變化', '移轉', '購買'}
HYP_EQ_THEN = {'擁有', '比較倍', '比較差', '方程'}
AGE_ITEMS = {'age', '年齡', 'year old', 'years old', 'years of age', 'age in year'}
AGE_SHIFT_RE = re.compile('\\b(ago|last year|next year|years? from now|in (?:\\d+|[a-z]+) years?|years? later|years? earlier|years? before|years? after|will be|would be|when)\\b', re.I)
REMAIN_RE = re.compile('\\b(remaining|remainder|rest|left|leftover|what was left|what is left|total|current|new total|now has)\\b')
ORIGINAL_RE = re.compile('\\b(started with|starts with|start with|began with|begins with|originally|original|initially|initial|at first|at the start|at the beginning|in the beginning|to begin with)\\b')
NUM_RE = re.compile('^[+\\-−]?\\d+(\\.\\d+)?(/\\d+)?$')
AND_THEN_RE = re.compile('\\band then\\b[^.?!]*?\\bof (?:what|all that) (?:she|he|they|it|we|i) (?:had|has|have)\\b(?!\\s+(?:last|before|earlier|originally|initially|at first|in the beginning|yesterday|\\w+\\s+ago|\\w+\\s+\\w+\\s+ago))')
ROUNDTRIP_RE = re.compile('\\b(to and from|from and to|back and forth|round[- ]trips?|there and back|both ways|and back)\\b')
MULT_CUE_RE = re.compile("\\b(apiece|(?:a|one|1) (?:\\w+ )?(?:gift|present|card|item)s? (?:for|to) (?:each|every)|(?:a|one|1) (?:\\w+ )?(?:gift|present|card|item)s? (?:each|per)|each (?:\\w+)(?:'s|’s) (?:gift|present)|per (?:friend|person|child|kid|student|guest|recipient))\\b")
MULT_WORD_RE = re.compile('\\b(double|twice|triple|thrice|half)\\s+(?:the|as many|as much)\\b')
ARITH = {'加': 'add', '減': 'sub', '乘': 'mul', '除': 'div'}
IRREG = {'children': 'child', 'people': 'person', 'men': 'man', 'women': 'woman', 'feet': 'foot', 'teeth': 'tooth', 'mice': 'mouse', 'geese': 'goose', 'dice': 'die', 'leaves': 'leaf', 'shelves': 'shelf', 'loaves': 'loaf', 'knives': 'knife', 'wolves': 'wolf'}
UNIT_ALIAS = {'usd': 'dollar', 'dollars': 'dollar', '$': 'dollar', 'money': 'dollar', 'cents': 'cent', 'pts': 'point', 'points': 'point'}

def num(x):
    if isinstance(x, bool):
        return None
    if isinstance(x, (int, Fraction)):
        return Fraction(x)
    if isinstance(x, float):
        return Fraction(str(x))
    if not isinstance(x, str):
        return None
    t = x.strip().replace('−', '-').replace('＋', '+').lstrip('+')
    if NUM_RE.match(t):
        if '/' in t:
            a, b = t.split('/')
            return Fraction(Fraction(a), Fraction(b))
        return Fraction(t)
    m = re.match('^小 (負號 )?(\\d+) (\\d+)$', t)
    if m:
        v = Fraction(int(m.group(2)), 10 ** int(m.group(3)))
        return -v if m.group(1) else v
    return None

def word(w):
    if w in NONE:
        return None
    w = str(w).strip().lower()
    w = re.sub('^(the|a|an|his|her|their|its)\\s+', '', w)
    w = re.sub("'s$", '', w)
    parts = w.split()
    if not parts:
        return None
    last = parts[-1]
    if last in IRREG:
        last = IRREG[last]
    elif len(last) > 3 and last.endswith('ies'):
        last = last[:-3] + 'y'
    elif len(last) > 3 and last.endswith(('ches', 'shes', 'sses', 'xes')):
        last = last[:-2]
    elif len(last) > 3 and last.endswith('s') and (not last.endswith(('ss', 'us', 'is'))):
        last = last[:-1]
    parts[-1] = last
    w = ' '.join(parts)
    return UNIT_ALIAS.get(w, w)
_MONTH_NAMES = 'january february march april may june july august september october november december'.split()
_MONTH_ORDINAL = {month: i for i, month in enumerate(_MONTH_NAMES, 1)}
_MONTH_RX = '|'.join(_MONTH_NAMES)
_MONTH_SPAN = re.compile(f'\\b(?:per|each) month from (?P<start>{_MONTH_RX}) (?:to|through) (?P<end>{_MONTH_RX})\\b', re.I)

def month_count(start, stop, source):
    raw = source.get('原文', '') if source else ''
    ranges = list(_MONTH_SPAN.finditer(raw))
    if len(ranges) != 1 or source.get('出處') == '無' or re.search('\\b(?:next|last|previous|following) year\\b', raw, re.I):
        raise Refuse('月份區間出處不足')
    start, stop = (word(start), word(stop))
    literal_start, literal_stop = (ranges[0]['start'].casefold(), ranges[0]['end'].casefold())
    if (start, stop) != (literal_start, literal_stop) or _MONTH_ORDINAL[stop] < _MONTH_ORDINAL[start]:
        raise Refuse('月份區間不符')
    return str(_MONTH_ORDINAL[stop] - _MONTH_ORDINAL[start] + 1)

def is_unknown(x):
    return isinstance(x, str) and x.startswith('？')

def asked_name(x):
    return x[1:] if is_unknown(x) and len(x) > 1 else None
WORDNUM = {'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100, 'thousand': 1000, 'million': 1000000, 'dozen': 12, 'dozens': 12, 'score': 20, 'pair': 2, 'pairs': 2, 'couple': 2, 'twice': 2, 'double': 2, 'doubled': 2, 'doubles': 2, 'triple': 3, 'tripled': 3, 'thrice': 3, 'quadruple': 4, 'once': 1, 'a': 1, 'an': 1, 'single': 1, 'both': 2}
ORDINAL = {'half': 2, 'halves': 2, 'third': 3, 'thirds': 3, 'quarter': 4, 'quarters': 4, 'fourth': 4, 'fourths': 4, 'fifth': 5, 'fifths': 5, 'sixth': 6, 'sixths': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10, 'tenths': 10}
try:
    import 共用前處理 as _共
except ImportError:
    try:
        _sp = importlib.util.spec_from_file_location('共用前處理', Path(__file__).resolve().parent.parent / '共用前處理.py')
        _共 = importlib.util.module_from_spec(_sp)
        _sp.loader.exec_module(_共)
        sys.modules.setdefault('共用前處理', _共)
    except Exception:
        _共 = None
if _共 is not None and '--不要A2共用分數詞' not in sys.argv:
    ORDINAL = {**ORDINAL, **_共.分母}
TIME_SLOT = {'擁有': 3, '變化': 3, '移轉': 4}

def allowed_numbers(text):
    t = (text or '').lower().replace(',', '')
    base = {Fraction(0), Fraction(1)}
    for m in re.finditer('(\\d+(?:\\.\\d+)?)\\s*/\\s*(\\d+)', t):
        if Fraction(m.group(2)):
            base.add(Fraction(Fraction(m.group(1)), Fraction(m.group(2))))
    tn = re.sub('(\\d+(?:\\.\\d+)?)\\s*/\\s*(\\d+)', ' ', t)
    nums = [Fraction(x) for x in re.findall('\\d+(?:\\.\\d+)?', tn)]
    nums += [Fraction('0' + x) for x in re.findall('(?<![\\d])\\.\\d+', tn)]
    words = re.findall('[a-z]+', t)
    for i, w in enumerate(words):
        if w in WORDNUM:
            nums.append(Fraction(WORDNUM[w]))
        if w in ORDINAL:
            d = ORDINAL[w]
            base.add(Fraction(1, d))
            if w not in ('half', 'halves', 'quarter', 'quarters'):
                base.add(Fraction(d))
            if i and words[i - 1] in WORDNUM:
                base.add(Fraction(WORDNUM[words[i - 1]], d))
    for m in re.finditer('\\b(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)[- ](one|two|three|four|five|six|seven|eight|nine)\\b', t):
        nums.append(Fraction(WORDNUM[m.group(1)] + WORDNUM[m.group(2)]))
    for m in re.finditer('(\\d+(?:\\.\\d+)?)\\s*(%|percent)', t):
        p = Fraction(m.group(1)) / 100
        base |= {p, 1 + p, 1 - p}
    for m in re.finditer('\\b(?:(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)[- ])?([a-z]+) percent\\b', t):
        if m.group(2) in WORDNUM:
            p = Fraction(WORDNUM[m.group(2)] + (WORDNUM[m.group(1)] if m.group(1) else 0), 100)
            base |= {p, 1 + p, 1 - p}
    if re.search('\\bhalf a dozen\\b', t):
        nums.append(Fraction(6))
    if re.search('\\bevery other\\b', t):
        base.add(Fraction(1, 2))
    for m in re.finditer('(\\d+(?:\\.\\d+)?)\\s*(cents?|¢)', t):
        base.add(Fraction(m.group(1)) / 100)
    for m in re.finditer('(\\d+(?:\\.\\d+)?)\\s*(million|thousand|hundred|dozens?|score|pairs?)\\b', t):
        nums.append(Fraction(m.group(1)) * WORDNUM[m.group(2)])
    base |= set(nums)
    base |= {1 / n for n in nums if n}
    return base | {-x for x in base}

def literal_values(p, out=None, skip_time=True):
    out = [] if out is None else out
    if isinstance(p, dict):
        a = p.get('參數', [])
        c = p.get('概念')
        if c == '換算' and len(a) == 3 and (num(a[0]) is not None):
            try:
                r = gm.units.convert(1, a[1], a[2], _uctx())
                out.append(('換', num(a[0]), num(a[0]) * Fraction(r['value'])))
                return out
            except Exception:
                pass
        if c in ARITH and len(a) == 2 and all((isinstance(x, str) and num(x) is not None for x in a)):
            try:
                v = _eval([ARITH[c], str(num(a[0])), str(num(a[1]))])
            except Exception:
                v = None
            if v is not None:
                out.append(('式', v, [num(a[0]), num(a[1])]))
                return out
        ts = TIME_SLOT.get(c) if skip_time else None
        for i, x in enumerate(a):
            if i != ts:
                literal_values(x, out, skip_time)
    elif isinstance(p, list):
        for x in p:
            literal_values(x, out, skip_time)
    elif isinstance(p, str):
        n = num(p)
        if n is not None:
            out.append(n)
    return out
PAIR_RE = re.compile('(\\$)?(\\d[\\d,]*(?:\\.\\d+)?|\\.\\d+)(\\s*%| percent)?(?:[\\s-]+(?:of\\s+)?([A-Za-z]+))?')
FILLER = {'a', 'an', 'the', 'of', 'more', 'less', 'fewer', 'each', 'per', 'times', 'and', 'to', 'in', 'on', 'at', 'for', 'every', 'than', 'as', 'is', 'are', 'was', 'were', 'his', 'her', 'their', 'its'}

def number_pairs(text):
    out = []
    for m in PAIR_RE.finditer(text or ''):
        try:
            v = Fraction(m.group(2).replace(',', '') if not m.group(2).startswith('.') else '0' + m.group(2))
        except (ValueError, ZeroDivisionError):
            continue
        if m.group(3):
            continue
        noun = 'dollar' if m.group(1) else (m.group(4) or '').lower()
        if noun in FILLER or noun.isdigit():
            noun = ''
        out.append((v, word(noun) if noun else None))
    for m in re.finditer('\\b(' + '|'.join((k for k in WORDNUM if k not in ('a', 'an', 'once', 'twice', 'both'))) + ')[\\s-]+([A-Za-z]+)', text or '', re.I):
        noun = m.group(2).lower()
        if noun not in FILLER:
            out.append((Fraction(WORDNUM[m.group(1).lower()]), word(noun)))
    return out

def unit_match(a, b):
    a, b = (word(a), word(b))
    if not a or not b:
        return False
    return a == b or head(a) == head(b) or a in b.split() or (b in a.split())
VALUE_UNIT = {'擁有': [(2, 1)], '變化': [(2, 1)], '移轉': [(3, 2)], '數量': [(0, 1)], '時段': [(2, 3)], '速率': [(2, 1)], '單價': [(1, '$')], '目標': [(2, 1)], '進度': [(2, 1)], '比較差': [(3, 2)], '賣出': [(2, 1), (3, '$')], '成本': [(2, '$')], '分配': [(2, 1)]}
EARN_RE = re.compile('\\b(earn|earns|earned|earning|earnings|revenue|revenues|income|collect|collects|collected|take in|takes in|took in|sales)\\b', re.I)
PROFIT_RE = re.compile('\\b(profit|profits)\\b', re.I)

def value_unit_pairs(o, out=None):
    out = [] if out is None else out
    if isinstance(o, list):
        for x in o:
            value_unit_pairs(x, out)
        return out
    if not isinstance(o, dict):
        return out
    a = o.get('參數', [])
    for vi, ui in VALUE_UNIT.get(o.get('概念'), []):
        if vi < len(a) and isinstance(a[vi], str) and (num(a[vi]) is not None):
            u = 'dollar' if ui == '$' else a[ui] if ui < len(a) and isinstance(a[ui], str) else None
            if u and u not in NONE:
                out.append((abs(num(a[vi])), u))
    for x in a:
        if isinstance(x, (dict, list)):
            value_unit_pairs(x, out)
    return out

def unit_swapped(src, o):
    pairs = number_pairs(src)
    for v, u in value_unit_pairs(o):
        if v in (0, 1):
            continue
        mine = [n for x, n in pairs if x == v and n]
        if not mine or any((unit_match(u, n) for n in mine)):
            continue
        if any((x != v and n and unit_match(u, n) for x, n in pairs)):
            return (v, u)
    return None

def rate_den_bound(src, o):
    pv = None
    if o.get('概念') == '單價' and len(o.get('參數', [])) >= 3:
        pv = num(o['參數'][1]) if isinstance(o['參數'][1], str) else None
        den = o['參數'][2]
        if isinstance(den, str) and den not in NONE:
            m = re.match('^\\s*(\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?)\\s+(\\S.*)$', den)
            if m:
                if Fraction(m.group(1).replace(',', '')) != 1:
                    return den
                den = m.group(2)
            if same_unit(den, o['參數'][0]) or re.search('\\b(each|apiece)\\b', (src or '').lower()):
                return None
            o = {'概念': '速率', '參數': [None, None, None, den]}
    if o.get('概念') != '速率' or len(o.get('參數', [])) < 4:
        return None
    den = o['參數'][3]
    if not isinstance(den, str) or den in NONE:
        return None
    m = re.match('^\\s*(\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?)\\s+\\S', den)
    if m and Fraction(m.group(1).replace(',', '')) != 1:
        return den
    text = (src or '').lower()
    a_ = o.get('參數', [])
    if _RULE_FORCE.get('B16-所求單位鏈', B16_預設) and len(a_) >= 3 and isinstance(a_[1], str) and isinstance(a_[2], str) and word(a_[1]) and re.search(f'\\b{re.escape(a_[2])}\\s+{re.escape(word(a_[1]))}\\w*\\s+(?:each|apiece)\\b', text):
        return None
    text = re.sub('(?<=\\d)\\s*/\\s*(?=[a-z])', ' per ', text)
    toks = re.findall('\\$?\\d[\\d,]*(?:\\.\\d+)?|[a-z]+', text.replace('-', ' '))
    hits = []
    for i, w in enumerate(toks):
        if unit_match(w, den):
            pw = toks[i - 1] if i else ''
            n = None
            if re.match('^\\$?\\d', pw):
                n = Fraction(pw.lstrip('$').replace(',', ''))
            elif pw in WORDNUM and pw not in ('a', 'an', 'once', 'single'):
                n = Fraction(WORDNUM[pw])
            hits.append(n)
    if hits and all((n is not None and n != 1 and (pv is None or n != pv) for n in hits)):
        return den
    return None
B15_ID = 'B15-速率單位出處'
B15_預設 = False
B17_ID = 'B17-速率指代唯一化'
B17_預設 = True
B18_ID = 'B18-速率時間換算'
B18_預設 = True
B18_時間 = {'second', 'minute', 'hour', 'day', 'week'}
B16_預設 = True
B15_別寫 = {'dollar': ('$', 'dollar', 'buck', 'usd'), 'cent': ('cent', '¢', 'penny', 'pennies'), 'hour': ('hour', 'hourly', 'mph', 'hr'), 'mile': ('mile', 'mph'), 'day': ('day', 'daily'), 'week': ('week', 'weekly'), 'month': ('month', 'monthly'), 'year': ('year', 'yearly', 'annual'), 'minute': ('minute', 'min'), 'second': ('second', 'sec'), 'kg': ('kg', 'kilo'), 'kilogram': ('kg', 'kilo'), 'pound': ('lb', 'pound'), 'ounce': ('oz', 'ounce')}

def rate_unit_unbound(o, text):
    if o.get('概念') != '速率' or not text:
        return None
    a = o.get('參數', [])
    if len(a) < 4:
        return None
    low = text.lower().replace('’', "'")
    toks = re.findall("[a-z][a-z'\\-]*", low)
    toks += [p for t in toks for p in re.split("[-']", t) if p]

    def forms(t):
        out = {t, word(t) or t}
        if t.endswith('s') and len(t) > 3:
            out |= {t[:-1], t[:-2] if t.endswith('es') else t[:-1]}
        if t.endswith('ves') and len(t) > 4:
            out |= {t[:-3] + 'f', t[:-3] + 'fe'}
        return out
    words = set().union(*(forms(t) for t in toks)) if toks else set()
    stems = {t[:6] for t in toks if len(t) >= 6}
    for u in (a[3],):
        if not isinstance(u, str) or u in NONE or u in ('？', '?', '—', '-') or is_unknown(u):
            continue
        u2 = re.sub('^\\s*\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?\\s+', '', u).lower()
        u2 = re.sub('\\d+$', '', u2).strip()
        w = word(u2)
        if not w or w in GENERIC_ITEM:
            continue
        parts = [p for p in re.split("[\\s\\-']+", u2) if p]
        cands = {w, head(w), u2} | set(w.split()) | set(parts) | set().union(*(forms(p) for p in parts))
        if cands & words:
            continue
        if any((len(p) >= 6 and p[:6] in stems for p in parts)):
            continue
        if any((k in low for x in cands for k in B15_別寫.get(x, ()))):
            continue
        return u
    return None
LABEL_WORDS = {'labeled', 'labelled', 'numbered', 'number', 'no', 'code', 'room', 'page', 'id', 'model', 'version', 'level', 'grade', 'channel', 'route', 'bus', 'gate', 'seat', 'track', 'lane', 'aisle', 'row', 'floor', 'apartment', 'house', 'locker', 'table', 'box', 'chapter', 'lesson', 'station', 'platform', 'card', 'ticket', 'jersey', 'player', 'door', 'step', 'exhibit', 'display', 'marked', 'tagged', 'sign', 'signed'}
ACTION_WORDS = re.compile('\\b(give|gives|gave|giving|given|spend|spends|spent|buy|buys|bought|sell|sells|sold|lose|loses|lost|eat|eats|ate|use|uses|used|receive|receives|received|get|gets|got|add|adds|added|take|takes|took|pay|pays|paid|earn|earns|earned|donate|donates|donated|throw|throws|threw|break|breaks|broke|find|finds|found|collect|collects|collected|pick|picks|picked|make|makes|made|send|sends|sent|lend|lends|lent|borrow|borrows|borrowed|return|returns|returned|share|shares|shared|keep|keeps|kept|save|saves|saved|remove|removes|removed|drink|drinks|drank|plant|plants|planted|win|wins|won|bake|bakes|baked|cut|cuts|has|have|had|owns|own)\\b')
EVENT_SLOTS = {'變化': (0, 1, 2), '移轉': (0, 2, 3), '購買': (0, 1, 2), '擁有': (0, 1, 2)}

def cond_clause(text):
    m = re.search(',\\s*(?:then\\s+)?(how|what|who|which|when|where)\\b', text or '', re.I)
    return text[:m.start()] if m else text or ''

def cond_clause_eq(text):
    m = re.search(",\\s*(?:then\\s+)?(?:[\\w'’]+\\s+){0,4}?(?:will|would|'ll|’ll|'d|’d)\\b", text or '', re.I)
    return text[:m.start()] if m else cond_clause(text)

def _then_owners(p, out):
    if isinstance(p, list):
        for x in p:
            _then_owners(x, out)
    elif isinstance(p, dict):
        c, a = (p.get('概念'), p.get('參數', []))
        slots = (0, 1) if c in ('比較倍', '比較差') else (0,) if c in ('擁有', '年齡', '價值', '變化') else ()
        for i in slots:
            if len(a) > i and isinstance(a[i], str):
                w = word(asked_name(a[i]) if is_unknown(a[i]) else a[i])
                if w:
                    out.add(w)
        for x in a:
            if isinstance(x, (dict, list)):
                _then_owners(x, out)
    return out

def hyp_source_check(c, clause):
    slots = EVENT_SLOTS.get(c.get('概念'))
    if not slots:
        return None
    a = c.get('參數', [])
    if len(a) <= max(slots):
        return '假設事件缺欄位'
    subj, item, amt = (a[slots[0]], a[slots[1]], a[slots[2]])
    if isinstance(amt, dict) and amt.get('概念') == '負' and amt.get('參數'):
        amt = amt['參數'][0]
    v = num(amt) if isinstance(amt, str) else None
    if v is None:
        return None if amt in NONE or amt == '？' or isinstance(amt, dict) else '假設量不是字面數'
    v = abs(v)
    low = clause.lower()
    toks = re.findall('\\$?\\d[\\d,]*(?:\\.\\d+)?|[a-z]+', low.replace('-', ' '))
    if c.get('概念') != '擁有' and (not ACTION_WORDS.search(low)):
        return '條件子句沒有動作詞'
    ok = False
    for i, t in enumerate(toks):
        tv = None
        if re.match('^\\$?\\d', t):
            try:
                tv = Fraction(t.lstrip('$').replace(',', ''))
            except (ValueError, ZeroDivisionError):
                continue
        elif t in WORDNUM and t not in ('a', 'an'):
            tv = Fraction(WORDNUM[t])
        if tv != v:
            continue
        prev = toks[i - 1] if i else ''
        if prev in LABEL_WORDS:
            continue
        nxt = toks[i + 1:i + 4]
        money = t.startswith('$') or any((w in ('dollar', 'dollars', 'cents', 'cent') for w in nxt[:1]))
        if money and word(item) in ('dollar', 'cent'):
            ok = True
            break
        if any((unit_match(w, item) for w in nxt)):
            ok = True
            break
        if nxt[:1] and nxt[0] in ('more', 'fewer', 'less', 'extra') and any((unit_match(w, item) for w in toks)):
            ok = True
            break
    if not ok:
        return f'量 {v} 在條件子句裡沒有接著 {item}（或是編號用法）'
    sw = word(subj) if isinstance(subj, str) and subj not in NONE and (subj not in ('外', '？')) else None
    if sw and sw not in {word(w) for w in toks} and (not set(toks) & PRONOUN):
        return f'條件子句沒有主體 {sw}'
    return None

def provenance_check(s, problem_allow=None, problem_text=None):
    src = s.get('原文')
    if not src or s.get('出處') == '無' or s.get('概念') in ('未讀', '問題', '輸出格式', '定義'):
        return None
    allow = allowed_numbers(src) | (problem_allow or set())

    def ok(x):
        if not isinstance(x, tuple):
            return x in allow
        if x[0] == '換':
            return x[1] in allow or x[2] in allow
        return x[1] in allow or all((y in allow for y in x[2]))
    bad = [x if not isinstance(x, tuple) else x[1] for x in literal_values(s) if not ok(x)]
    if bad:
        return f"數字無出處：{', '.join((str(x) for x in bad[:3]))}"
    sw = unit_swapped(src, s)
    if sw:
        return f'數字與單位不符：{sw[0]} {sw[1]}'
    den = rate_den_bound(src, s)
    if den:
        return f'速率分母不是每 1：{den}'
    if _RULE_FORCE.get('B15-速率單位出處', B15_預設):
        u = rate_unit_unbound(s, problem_text or src)
        if u:
            return f'速率單位對不回原文：{u}'
    return None
ROLE_SLOTS = {'擁有': (0,), '變化': (0,), '移轉': (0, 1), '購買': (0,), '賣出': (0,), '成本': (0,), '比較差': (0, 1), '比較倍': (0, 1), '目標': (0,), '進度': (0,), '年齡': (0,), '遺失': (0,), '價值': (0,)}
REF_OWNER = {'擁有': (0,), '指代': (0,), '比較倍': (0, 1), '比較差': (0, 1), '年齡': (0,), '價值': (0,), '營收': (0,), '利潤': (0,), '產出': (0,), '成本': (0,), '目標': (0,), '時段': (0,), '遺失': (0,), '速率': (0,), '還差': (0,)}
PRON_SING = {'he', 'she', 'him', 'her', 'his', 'hers', 'himself', 'herself'}
PRON_ALL = PRON_SING | {'they', 'them', 'their', 'theirs', 'themselves', 'we', 'us', 'our', 'ours', 'i', 'me', 'my', 'mine', 'you', 'your', 'it', 'its'}

def _role_tokens(x, names):
    if not isinstance(x, str) or x in NONE or x in ('外', '？', 'outside') or is_unknown(x) or (num(x) is not None):
        return []
    return [t for t in (word(p) for p in re.split('[\\s:]+', x) if p) if t in names]

def _ref_owners(p, out):
    if isinstance(p, dict):
        a = p.get('參數', [])
        for i in REF_OWNER.get(p.get('概念'), ()):
            if i < len(a):
                out.append(a[i])
        for x in a:
            _ref_owners(x, out)
    elif isinstance(p, list):
        for x in p:
            _ref_owners(x, out)
    return out
ROLE_OPENER = {'however', 'meanwhile', 'later', 'also', 'now', 'soon', 'once', 'besides', 'instead', 'still', 'yet', 'therefore', 'thus', 'plus', 'overall', 'together', 'altogether', 'sometimes', 'only', 'just', 'even', 'most', 'many', 'much', 'several', 'few', 'other', 'another', 'because', 'although', 'though', 'unless', 'whether', 'within', 'without', 'there', 'here', 'every', 'some', 'next', 'last'}

def _role_names(text):
    out = set()
    for w in re.findall("(?<![A-Za-z])[A-Z][a-z]+(?:'s)?", TITLE_RE.sub('', text or '')):
        w = re.sub("'s$", '', w)
        if w.lower() not in NAME_STOP:
            out.add(word(w))
    return out

def _fact_words(p, out):
    if isinstance(p, dict):
        for x in p.get('參數', []):
            _fact_words(x, out)
    elif isinstance(p, list):
        for x in p:
            _fact_words(x, out)
    elif isinstance(p, str) and p not in NONE:
        out |= {word(t) for t in re.split('[\\s:]+', p) if t}
    return out

def role_check(s, whole, before=None):
    src = s.get('原文')
    c = s.get('概念')
    if not src or s.get('出處') == '無' or c not in ROLE_SLOTS:
        return None
    names = _role_names(whole or src) | _role_names(src)
    if not names:
        return None
    raw = set(re.findall('[a-z]+', src.lower()))
    toks = {word(w) for w in re.findall("[A-Za-z][A-Za-z'\\-]*", src)} | raw
    prior = _role_names(before) if before is not None else None
    a = s.get('參數', [])
    slots = ROLE_SLOTS[c]
    fw = _fact_words(a, set())

    def near(n, pool):
        return any((len(n) >= 5 and p and (p[0] == n[0]) and _edit1(n, p) for p in pool))
    sn = _role_names(src)
    toks |= {t for t in names if near(t, sn)}
    others = sorted((n for n in sn if n not in fw and (not near(n, fw)) and (n not in ROLE_OPENER) and (not (len(n) > 6 and n.endswith('ly')))))
    roles = [t for i in slots for t in _role_tokens(a[i] if i < len(a) else None, names)]
    named = any((t in toks for t in roles))
    own = set()
    for i in slots:
        for t in _role_tokens(a[i] if i < len(a) else None, names):
            own.add(t)
            if t in toks:
                continue
            if others and (not named):
                return f'角色無出處：{t}（這句講的是 {others[0]}）'
            if prior is not None and t not in prior:
                return f'角色無出處：{t}（前文沒出現）'
    for x in _ref_owners([y for i, y in enumerate(a) if i not in slots], []):
        for t in _role_tokens(x, names):
            if t in toks or t in own or (raw & PRON_SING and (prior is None or t in prior)):
                continue
            return f'引用的角色無出處：{t}'
    return None
NOW_CUE_RE = re.compile('\\b(at the time|at that time|by then|at that point|currently|now has|now have|then has|then had)\\b')
_KB_DEF = None

def _kb_defaults():
    global _KB_DEF
    if _KB_DEF is None:
        out = []
        try:
            d = json.loads((KB_DIR / '換算.json').read_text(encoding='utf-8'))
            out = [e for e in d.get('換算', []) if '預設值' in (e.get('語境') or '') and isinstance(e.get('換算'), dict)]
        except Exception:
            pass
        _KB_DEF = out
    return _KB_DEF
KB_DEFAULT_ANTI = re.compile('\\b(octopus|octopuses|robot|robots|alien|aliens|starfish|monster|monsters|statue|statues)\\b', re.I)

def _kb_default(inner, text):
    if not isinstance(inner, dict):
        return None
    c, a = (inner.get('概念'), inner.get('參數', []))
    if c == '擁有' and len(a) >= 3:
        it, v, per = (word(a[1]), num(a[2]), None)
    elif c == '速率' and len(a) >= 4:
        it, v, per = (word(a[1]), num(a[2]), word(a[3]))
    else:
        return None
    if it is None or v is None:
        return None
    t = text or ''
    if KB_DEFAULT_ANTI.search(t) or any((n and same_unit(n, it) for _, n in number_pairs(t))):
        return None
    for e in _kb_defaults():
        cv = e['換算']
        if it in {word(w) for w in e.get('詞', [])} and num(str(cv.get('值'))) == v and (per is None or same_unit(per, cv.get('每') or '')):
            return f"#{e.get('id')} {e.get('語境', '').split('｜')[0]}"
    return None
OWNER_SUBJ_RE = re.compile('^(?:the|a|an)\\s+([a-z]+)\\s+(?:now\\s+|still\\s+|then\\s+)?(?:has|have|had|owns|contains|holds)\\b')

def _owner_noun(s, whole=''):
    if s.get('概念') != '擁有' or s.get('出處') == '無':
        return None
    a = s.get('參數', [])
    src = (s.get('原文') or '').strip().lower()
    if len(a) < 3 or num(a[2]) is None or (not src) or (not isinstance(a[0], str)) or is_unknown(a[0]):
        return None
    m = OWNER_SUBJ_RE.match(src)
    own = word(re.sub('^[^:：]*[:：]', '', a[0]))
    if not m or not own or own in NONE:
        return None
    subj = word(m.group(1))
    toks = {word(w) for w in re.findall("[a-z][a-z'\\-]*", src)}
    if subj == own or subj in PRON_ALL or any((t in toks for t in own.split())):
        return None
    common = [w for w in re.findall("\\b[a-z][a-z'\\-]*\\b", whole or '') if word(w) == own.split()[-1]]
    if not common:
        return None
    return f'角色無出處：{own}（這句講的是 {subj}）'

def _is_tag(t):
    return isinstance(t, str) and t not in NONE and (t not in ('起', 'start', '？')) and (t not in END_T) and (num(t) is None)

def _all_time_tags(sentences):
    out = set()

    def walk(x):
        if isinstance(x, dict):
            c, a = (x.get('概念'), x.get('參數', []))
            ts = TIME_SLOT.get(c)
            if ts is not None and len(a) > ts and isinstance(a[ts], str) and (a[ts] not in NONE) and (a[ts] not in ('起', 'start', '？')) and (a[ts] not in END_T) and (num(a[ts]) is None):
                out.add(word(a[ts]))
            for y in a:
                walk(y)
        elif isinstance(x, list):
            for y in x:
                walk(y)
    for s in sentences:
        walk(s)
    return out

def _b11_after(b, eqs, need, r, q_raw, val):
    plain = [{'left': e['left'], 'right': e['right']} for e in eqs]
    vals = {st['variable']: Fraction(st['value']) for st in r.get('steps') or [] if 'variable' in st}

    def value(v):
        if v in vals:
            return vals[v]
        try:
            return Fraction(gm.comparison.solve(plain, {}, v)['value'])
        except gm.Refusal:
            return None
    for vs, u, s in b.ratios:
        if u not in need and (not any((v in need for v in vs))):
            continue
        x = value(u)
        if x is not None and x <= 0:
            raise Refuse('比例差方向顛倒', f"每份 = {x}（{s.get('原文') or ''}）")
        for v in vs:
            y = value(v)
            if y is not None and y.denominator != 1:
                raise Refuse('比例份數不整', f'{b.label.get(v, v)} = {y}')
    q = b.query[0] if b.query else None
    if isinstance(q, dict) and q.get('概念') == '比較差' and (val < 0):
        raise Refuse('比較方向顛倒', f'目標−基準 = {val}')
    seen = {}
    for feat, g in b.subset_uses:
        if g in seen and seen[g] != feat:
            raise Refuse('子集互斥不明', f'同一群 {g} 扣了 {seen[g]} 和 {feat}，原文沒說兩類不重疊')
        seen.setdefault(g, feat)
PERIODIC_RE = re.compile('\\b(?:each|every|per)\\s+(?:day|week|month|year|hour|minute|night|morning|evening|afternoon|weekend|weekday|season|semester)s?\\b|\\b(?:daily|weekly|monthly|yearly|annually|nightly|hourly)\\b', re.I)
TIME_UNITS = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year', 'night', 'weekend', 'season', 'semester'}

def _pure_scale(e):
    if isinstance(e, list):
        if e[0] == 'mul':
            return _pure_scale(e[1]) and _pure_scale(e[2])
        if e[0] == 'div':
            return _pure_scale(e[1]) and (not _free(e[2]))
        return False
    return True

def periodic_once(s):
    src = s.get('原文') if s else None
    if not src or s.get('出處') == '無':
        return None
    m = PERIODIC_RE.search(src)
    return m.group(0) if m else None

def fraction_amount(d, s, item):
    src = s.get('原文') if s else None
    if not src or s.get('出處') == '無' or word(item) in ('dollar', 'cent'):
        return None
    x = d['參數'][0] if isinstance(d, dict) and d.get('概念') == '負' and d.get('參數') else d
    v = num(x) if isinstance(x, str) else None
    if v is None or not 0 < abs(v) < 1:
        return None
    m = re.search(f'(?<![\\d.]){abs(v).numerator}\\s*/\\s*{abs(v).denominator}(?![\\d])', src)
    return m.group(0) if m else None

class _Raw:
    __slots__ = ('p', 's')

    def __init__(self, p, s):
        self.p, self.s = (p, s)

def _mentions_rate(p):
    if isinstance(p, dict):
        return p.get('概念') == '速率' or any((_mentions_rate(x) for x in p.get('參數', [])))
    if isinstance(p, (list, tuple)):
        return any((_mentions_rate(x) for x in p))
    return False

def _b17_key(a):
    return (None if a[0] in NONE or a[0] == '？' else word(a[0]), word(a[1]), word(a[3]))

def _b17_refcount(sentences):
    c = {}

    def walk(p):
        if isinstance(p, dict):
            a = p.get('參數', [])
            if p.get('概念') == '速率' and len(a) >= 4 and (num(a[2]) is None) and (not isinstance(a[2], dict)):
                k = _b17_key(a)
                c[k] = c.get(k, 0) + 1
            walk(a)
        elif isinstance(p, (list, tuple)):
            for x in p:
                walk(x)
    for s in sentences:
        if s.get('概念') != '速率':
            walk(s.get('參數', []))
    return c

def _b17_derived(rv, others):
    cov = rv.covers & others
    e = rv.e
    if not isinstance(e, list) or not e:
        return False
    if e[0] == 'mul' and len(e) == 3 and (len(cov) == 1):
        return True
    if e[0] == 'add' and len(cov) >= 2 and (len(e) - 1 == len(cov) == len(rv.covers)):
        return True
    return False

class _E:
    __slots__ = ('e', 'covers')

    def __init__(self, e, covers):
        self.e, self.covers = (e, set(covers))

def _rv(rv):
    return rv.e if isinstance(rv, _E) else str(rv)
REF_START = {'start', '起', '原本', 'original', 'originally', 'previous', 'before', 'at first', 'initial', 'old'}
REF_NOW = {'now', '現在', '剩下', 'rest', 'the rest', 'remaining', 'left', 'current', 'that many', '那個數量', '那麼多', 'this many', 'new', 'after'}
GENERIC_ITEM = {'item', 'thing', '物品', '東西', 'all', '全部', 'piece of clothing', 'clothing', 'clothe'}
OTHERWISE = {'otherwise', '否則', 'else'}
PERCENT_Q = re.compile('\\b(percent|percentage)\\b|%', re.I)
IS_A = {w: 'person' for w in ('patient', 'student', 'child', 'kid', 'adult', 'worker', 'employee', 'guest', 'customer', 'man', 'woman', 'boy', 'girl', 'teacher', 'member', 'visitor', 'passenger', 'player', 'people', 'resident', 'client', 'participant', 'attendee')}
B12_COLLECTIVE = {'animal', 'bird', 'pet', 'kid', 'child', 'fruit', 'vegetable', 'student', 'vehicle', 'firework', 'flower', 'toy', 'fish', 'creature', 'insect', 'plant', 'tree', 'dessert', 'snack', 'drink'}
B12_TOTAL_RE = re.compile('\\b(total|in all|altogether|all together|combined|together|in sum)\\b', re.I)
B12_NARROW = {'pet', 'flower'}

def _a74_off(key):
    return __import__('os').environ.get(key) == '0' or f'--不要{key}' in sys.argv

def _a74_member_sig(it, U):
    try:
        from 常識 import 集合 as _集
        r = _集.屬於(it, U) or {}
    except Exception:
        return 'other'
    if r.get('值') == 1:
        return 'yes'
    if r.get('種') == '疑' and str(r.get('句', '')).startswith('(疑 屬於'):
        return 'doubt'
    return 'other'
A74_ANCHOR_NOUN_RE = re.compile('\\b(?:after|before) the (?:(?:first|second|third|fourth|fifth|sixth|1st|2nd|3rd|4th|5th|6th|last|final|next|previous) )?(?:transfer|exchange|trade|swap|gift|transaction|handoff|hand-off)s?\\b', re.I)
A74_ANCHOR_CLAUSE_RE = re.compile('\\b(?:[Aa]fter|[Bb]efore) (?:he|she|they|[A-Z][a-z]+) (?:gave|sold|lent|handed|passed|traded|paid|returned) (?:[A-Z][a-z]+|him|her|them) (?:\\$?\\d[\\d,.]*|a|an|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve) ')

def _measure_unit(u):
    u = word(u)
    if not u:
        return False
    for base in ('dollar', 'second', 'meter', 'gram', 'liter', 'square meter'):
        try:
            if same_unit(u, base) or gm.units.convert(1, u, base, _uctx()).get('value') is not None:
                return True
        except Exception:
            continue
    return False
TIMES_MORE_RE = re.compile('\\b(\\d+(?:\\.\\d+)?|' + '|'.join((k for k in WORDNUM if k not in ('a', 'an', 'once', 'both'))) + ')\\s+times\\s+(?:more|as\\s+(?:many|much)\\s+more)\\b', re.I)

def _has_lit(p, n):
    if isinstance(p, dict):
        return _has_lit(p.get('參數', []), n)
    if isinstance(p, list):
        return any((_has_lit(x, n) for x in p))
    return num(p) == n

def _times_more(s):
    m = TIMES_MORE_RE.search(s.get('原文') or '')
    if not m:
        return None
    g = m.group(1).lower()
    n = num(g) if num(g) is not None else Fraction(WORDNUM[g]) if g in WORDNUM else None
    if n is None:
        return None
    if s.get('概念') == '比較倍' or _has_lit(s.get('參數', []), n):
        return f'倍數多義：原文「{m.group(0)}」可讀成 {n} 倍或 {n + 1} 倍'
    return None

def _is_people(it):
    it = word(it)
    return bool(it) and (it in ('person', 'people') or head(it) in ('person', 'people') or IS_A.get(it) == 'person' or (IS_A.get(head(it)) == 'person'))
B13_EACH_RE = re.compile('\\b(each|apiece|per)\\b', re.I)
B13_SPLIT_RE = re.compile('\\b(split|splits|splitting|share|shares|shared|sharing|divide|divides|divided|dividing|distribute|distributes|distributed|equally|evenly|gives? each|for each|budget for each|same amount)\\b')
B13_SPLIT_NOT_RE = re.compile('\\b(not equally|not evenly|unequally|some of the (rest|remaining|money|remainder))\\b')
B13_EQUAL_RE = re.compile('\\b(equal|same amount|same pay|same earnings|as much(?: money)? as|match)\\b', re.I)
_NUMTOK = '\\$?(\\d+(?:,\\d{3})*(?:\\.\\d+)?)'
B13_BOUND_RE = re.compile('\\b(?:at least|at most|no more than|no less than|not more than|not less than|no fewer than|not fewer than|a minimum of|a maximum of|minimum of|maximum of|up to)\\s+' + _NUMTOK + '|' + _NUMTOK + '\\s+(?:\\w+\\s+){0,2}or (?:more|less|fewer)\\b', re.I)
B13_BOUND_Q_RE = re.compile('\\b(minimum|maximum|at least|at most|least|most|fewest|smallest|largest|greatest|no more than|no less than|up to)\\b', re.I)
_B13_DEN_ALT = {'hour': 'hours?|hrs?|hourly', 'minute': 'minutes?|mins?', 'day': 'days?|daily', 'week': 'weeks?|weekly', 'month': 'months?|monthly', 'year': 'years?|yearly|annually'}
_B13_FACTOR = {'twice': 2, 'double': 2, 'thrice': 3, 'triple': 3, 'half': Fraction(1, 2), 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}
B13_CMP_NOT_RE = re.compile("\\b(avoid|avoids|avoiding|avoided|not|never|without|less|more|fewer|fail|fails|stop|n't|cannot|can't)\\b[\\w\\s']*$", re.I)
B13_FACTOR_RE = re.compile('\\b(twice|double|thrice|triple|half|(\\d+(?:\\.\\d+)?|two|three|four|five|six|seven|eight|nine|ten)\\s+times)\\s*$', re.I)
B13_PLAN_RE = re.compile('\\b(thinking (?:about|of)|thinks (?:about|of)|thought (?:about|of)|considering|considers|considered|might|may|could|whether|if|deciding|undecided)\\b', re.I)
B13_BUY_RE = re.compile('\\b(buy|buys|bought|buying|purchase|purchases|purchased|purchasing|pays? for|paid for|spends?|spent|orders?|ordered|gets?|got)\\b', re.I)
B13_CLAUSE_RE = re.compile('\\b(?:while|whereas|but|although|though)\\b|;', re.I)

def _b13_wage_at(seg, val, den):
    alt = _B13_DEN_ALT.get(word(den) or '', re.escape(word(den) or str(den)) + 's?')
    for g in re.finditer('(\\$\\s*)?(\\d+(?:,\\d{3})*(?:\\.\\d+)?)(\\s*dollars?)?', seg, re.I):
        if not (g.group(1) or g.group(3)) or num(g.group(2).replace(',', '')) != val:
            continue
        tail, head_ = (seg[g.end():g.end() + 40], seg[max(0, g.start() - 40):g.start()])
        if re.match(f'\\s*(?:(?:per|an|a|each|every|for (?:each|every|an|a|one|1))\\s+|/\\s*)(?:1\\s+)?(?:{alt})\\b', tail, re.I) or re.search(f'\\b(?:{alt})\\s+(?:wage|rate|pay)\\s+(?:of|is|was)?\\s*$', head_, re.I):
            return True
    return False

def _b13_factor(pre):
    clause = re.split('\\b(?:to|so that|in order to)\\b|,', pre)[-1] if re.search('\\b(?:to|so that|in order to)\\b|,', pre) else pre
    if B13_CMP_NOT_RE.search(clause):
        return None
    g = B13_FACTOR_RE.search(pre)
    if not g:
        return Fraction(1)
    w = (g.group(2) or g.group(1)).lower()
    v = _B13_FACTOR.get(w)
    return Fraction(v) if v is not None else num(w)

def _b13_purchase(text, item):
    stem = re.escape((word(item) or str(item)).split()[-1])
    pat = f'\\b{stem}(?:s|es)?\\b'
    found = False
    for sent in 題文正規.切句(text or '', '舊'):
        for cl in B13_CLAUSE_RE.split(sent):
            g = re.search(pat, cl, re.I)
            if not g:
                continue
            found = True
            if B13_BUY_RE.search(cl) and (not B13_PLAN_RE.search(cl)):
                return None
    return '找不到' if not found else f'「{item}」沒有已實現的購買（只是考慮／待售／別人的）'

def _b13_skey(s):
    return (s.get('原文'), s.get('句號'), json.dumps(s.get('參數'), ensure_ascii=False, default=str))

def _b13_subtrahends(pre):
    toks = str(pre or '').split()
    ar = {'加': 2, '減': 2, '乘': 2, '除': 2, '負號': 1}
    out, pos = (set(), [0])

    def node(neg):
        if pos[0] >= len(toks):
            return
        t = toks[pos[0]]
        pos[0] += 1
        if t == '小' and pos[0] + 1 < len(toks) + 1:
            d, sc = toks[pos[0]:pos[0] + 2]
            pos[0] += 2
            v = num(d)
            if neg and v is not None and (num(sc) is not None):
                out.add(v / Fraction(10) ** int(num(sc)))
            return
        if t in ar:
            if t == '減':
                node(neg)
                node(True)
            elif t == '負號':
                node(True)
            else:
                for _ in range(ar[t]):
                    node(neg)
            return
        v = num(t)
        if neg and v is not None:
            out.add(v)
    try:
        while pos[0] < len(toks):
            node(False)
    except Exception:
        return {num(t) for t in toks} - {None}
    return out
B13_LOWER_RE = re.compile('\\b(at least|no less than|not less than|no fewer than|not fewer than|a minimum of|minimum of|or more)\\b', re.I)
B13_DIVISIBLE_RE = re.compile('\\b(sub-?divided|divisible|can be (?:split|divided|cut|broken up))\\b', re.I)
B13_MAXQ_RE = re.compile('\\b(at most|maximum|most|largest|greatest|biggest|highest|up to|no more than)\\b', re.I)
B13_MINQ_RE = re.compile('\\b(at least|minimum|least|fewest|smallest|lowest|no less than|no fewer than)\\b', re.I)
B13_CAN_RE = re.compile('\\b(can|could|able to|fit)\\b', re.I)
B13_MUST_RE = re.compile('\\b(have to|has to|had to|must|need|needs|needed|required|requires|require)\\b', re.I)
_B13_AR = {'加': 2, '減': 2, '乘': 2, '除': 2, '負號': 1}

def _b13_tree(pre):
    toks = str(pre or '').split()
    pos = [0]

    def node():
        t = toks[pos[0]]
        pos[0] += 1
        if t == '小':
            d, sc = toks[pos[0]:pos[0] + 2]
            pos[0] += 2
            return ('數', num(d) / Fraction(10) ** int(num(sc)))
        if t in _B13_AR:
            return (t,) + tuple((node() for _ in range(_B13_AR[t])))
        v = num(t)
        if v is None:
            raise ValueError(t)
        return ('數', v)
    try:
        tr = node()
    except Exception:
        return None
    return tr if pos[0] == len(toks) else None

def _b13_mark(tr, n):
    if tr[0] == '數':
        return ('X',) if tr[1] == n else tr
    return (tr[0],) + tuple((_b13_mark(c, n) for c in tr[1:]))

def _b13_subst(tr, x):
    if tr[0] == 'X':
        return ('數', Fraction(x))
    if tr[0] == '數':
        return tr
    return (tr[0],) + tuple((_b13_subst(c, x) for c in tr[1:]))

def _b13_prefix(tr):
    if tr[0] == '數':
        v = Fraction(tr[1])
        return str(v.numerator) if v.denominator == 1 else f'除 {v.numerator} {v.denominator}'
    return ' '.join([tr[0]] + [_b13_prefix(c) for c in tr[1:]])

def _b13_eval(tr, x, subs=None):
    if tr[0] == '數':
        return (tr[1], False)
    if tr[0] == 'X':
        return (x, True)
    vals = [_b13_eval(c, x, subs) for c in tr[1:]]
    if any((v is None for v, _ in vals)):
        return (None, True)
    dep = any((d for _, d in vals))
    a = vals[0][0]
    if tr[0] == '負號':
        v = -a
    else:
        bb = vals[1][0]
        if tr[0] == '除' and bb == 0:
            return (None, True)
        v = a + bb if tr[0] == '加' else a - bb if tr[0] == '減' else a * bb if tr[0] == '乘' else a / bb
    if dep and subs is not None:
        subs.append((tr, v))
    return (v, dep)

def _b13_feasible(tr, x, whole):
    if x < 0 or (whole and x.denominator != 1):
        return None
    subs = []
    v, _dep = _b13_eval(tr, x, subs)
    if v is None:
        return None
    for t, s in subs:
        if s < 0 and t[0] != '負號' or (whole and s.denominator != 1):
            return None
    return v

def _b13_range(tr, n, sense, whole, cap=5000):
    n = Fraction(n)
    f0 = _b13_feasible(tr, n, whole)
    if f0 is None and (not whole):
        return None
    t_end = n if sense < 0 else None
    ss = []
    for k in range(3):
        ss.append([])
        _b13_eval(tr, n + k * sense, ss[-1])
    if len(ss[0]) == len(ss[1]) == len(ss[2]):
        for (t0, g0), (_b, g1), (_c, g2) in zip(*ss):
            if t0[0] == '負號' or None in (g0, g1, g2) or g2 - g1 != g1 - g0:
                continue
            if g1 < g0:
                te = g0 / (g0 - g1)
                t_end = te if t_end is None else min(t_end, te)
    if whole:
        lim = cap if t_end is None else min(int(t_end), cap)
        pts = [(n + sense * t, v) for t in range(lim + 1) for v in [_b13_feasible(tr, n + sense * t, True)] if v is not None]
    else:
        pts = [(n, f0)]
        if t_end is None:
            for t in (1, 10, 1000):
                v = _b13_feasible(tr, n + sense * t, False)
                if v is not None:
                    pts.append((n + sense * t, v))
        elif t_end > 0:
            for xe in (n + sense * t_end, n + sense * t_end / 2):
                v = _b13_feasible(tr, xe, False)
                if v is not None:
                    pts.append((xe, v))
                    break
    if not pts:
        return None
    vs = [v for _x, v in pts]
    lo, hi = (min(vs), max(vs))
    if t_end is None or (whole and t_end > cap):
        if vs[-1] > vs[0]:
            hi = None
        elif vs[-1] < vs[0]:
            lo = None
    return {'端': f0, '低': lo, '高': hi, '唯一': len(set(vs)) == 1 and lo is not None and (hi is not None), '世界': [min(pts, key=lambda p: p[1]), max(pts, key=lambda p: p[1])]}

def _b13_target(qt, m):
    main = qt[m.start():] if m else qt
    main = re.split(',?\\s+\\bif\\b', main, maxsplit=1, flags=re.I)[0]
    if m and re.search('\\b(at least|minimum)\\s+$', qt[:m.start()], re.I):
        return '最小'
    if m and re.search('\\b(at most|maximum)\\s+$', qt[:m.start()], re.I):
        return '最大'
    for rx_pair in ((B13_MAXQ_RE, B13_MINQ_RE), (B13_CAN_RE, B13_MUST_RE)):
        hx, lx = (r.search(main) for r in rx_pair)
        if hx or lx:
            return '最大' if hx and (not lx or hx.start() < lx.start()) else '最小'
    return '精確'

def _b13_names_limit(src, at, qt):
    ws = re.findall("[A-Za-z']+", src[:at])[-3:]
    if len(ws) < 3 or not any((len(w) >= 4 for w in ws)):
        return False
    return bool(re.search('\\b' + '\\s+'.join(map(re.escape, ws)) + '\\b', qt, re.I))

def _b13_unrelated_wages(b, sentences, pre):
    if not b.query:
        return
    qt = b.query[1].get('原文') or ''
    qn = names_in(qt) & set(b.names)
    if len(qn) != 1:
        return
    X = next(iter(qn))
    wage = lambda i: b.rates[i][1] is not None and b.rates[i][0] and _rel_unit(b.rates[i][0], 'dollar') and b.rates[i][2] and _measure_unit(b.rates[i][2]) and (not _rel_unit(b.rates[i][2], 'dollar'))
    if not any((wage(i) and b.rates[i][3] == X for i in range(len(b.rates)))):
        return
    toks = {num(t) for t in str(pre or '').split()} - {None}
    for i, r in enumerate(b.rates):
        P = r[3]
        if not wage(i) or P in (None, '*', X) or P not in b.names or (P in names_in(qt)) or (r[1] in toks):
            continue
        if not b._b13_src_ok(b.rate_src[i], P, r[1], den=r[2]):
            continue
        refs = [s for s in sentences if re.search(f'\\b{re.escape(P)}\\b', json.dumps(s.get('參數'), ensure_ascii=False, default=str).lower())]
        if len(refs) != 1:
            continue
        b.b13_free_literals = list(getattr(b, 'b13_free_literals', [])) + [r[1]]
        b.notes.append(f'B13 無關工資：{P} 的時薪 {_fmt(r[1])} 不在問句、沒有別的卡相依 → 不用')

def _b13_bound_guard(b, eqs, pre, sentences, val=None):
    qs = b.query[1] if b.query else {}
    qt = qs.get('原文') or ''
    m = re.search('\\b(how many|how much|what|which|find|calculate)\\b', qt, re.I)
    toks = _b13_subtrahends(pre)
    if not toks:
        return
    target = _b13_target(qt, m)
    used = {_b13_skey(e['句']) for e in eqs if isinstance(e, dict) and isinstance(e.get('句'), dict)}
    cards = [s for s in sentences if s.get('概念') not in ('未讀', '定義')]
    bound = []
    for s in cards:
        src = s.get('原文') or ''
        if src == qt and m:
            src = src[:m.start()]
        for g in B13_BOUND_RE.finditer(src):
            n = num((g.group(1) or g.group(2) or '').replace(',', ''))
            if n is not None and (_has_lit(s, n) or _has_lit(s, -n)):
                bound.append((n, s, g.group(0), +1 if B13_LOWER_RE.search(g.group(0)) else -1, src, g.start()))
    text = ' '.join(getattr(b, 'problem_text_sents', None) or [])
    val = Fraction(val) if val is not None else None
    for n, s, phrase, sense, src, at in bound:
        if n not in toks:
            continue
        hit = _b13_skey(s) in used or s.get('概念') == '問題'
        if not hit:
            hit = not any(((_has_lit(o, n) or _has_lit(o, -n)) and (not any((o is x[1] and x[0] == n for x in bound))) for o in cards))
        if not hit:
            continue
        if _b13_names_limit(src, at, qt[m.start():] if m else qt):
            b.notes.append(f'界限可行範圍：問句指界限本身（「{phrase}」）→ 取界限值 {_fmt(n)}')
            continue
        tr = _b13_tree(pre)
        rg = None
        if tr is not None and val is not None:
            whole = not (B13_DIVISIBLE_RE.search(text) or any((isinstance(x, str) and x not in NONE and (_measure_unit(x) or word(x) in ('foot', 'feet', 'inch', 'yard', 'mile', 'ft')) for x in (s.get('參數') or [])[:3])))
            rg = _b13_range(_b13_mark(tr, n), n, sense, whole)
            if rg is None:
                raise Refuse('只給界限', f'原文「{phrase}」：沒有同時符合前提的分配（條件矛盾）')
        if rg is not None and rg['端'] is None and whole and (target != '精確'):
            want = rg['高'] if target == '最大' else rg['低']
            wx = next((x for x, v in rg['世界'] if v == want), None) if want is not None else None
            if wx is not None:
                wpre = _b13_prefix(_b13_subst(_b13_mark(tr, n), wx))
                b.notes.append(f'界限可行範圍：問{target}，「{phrase}」整物端點 {_fmt(n)} 不可行，最優見證 X＝{_fmt(wx)} → {_fmt(want)}')
                b.b13_free_literals = list(getattr(b, 'b13_free_literals', [])) + [n]
                return (want, wpre)
        if rg is None or rg['端'] is None or rg['端'] != val:
            raise Refuse('只給界限', f'原文「{phrase}」只給界限，答案卻當成確定值 {_fmt(n)}（可行範圍判不了）')
        lo = '−∞' if rg['低'] is None else _fmt(rg['低'])
        hi = '∞' if rg['高'] is None else _fmt(rg['高'])
        kind = '整物' if whole else '可分'
        if target == '精確':
            if rg['唯一']:
                b.notes.append(f'界限可行範圍：「{phrase}」{kind}可行世界只剩一個值 {_fmt(val)} → 答')
                continue
            raise Refuse('只給界限', f'原文「{phrase}」只給界限，所求可在 {lo}～{hi}（問精確值沒有唯一值；問最大才 {hi}、問最小才 {lo}）')
        want = rg['高'] if target == '最大' else rg['低']
        if want is not None and want == val:
            b.notes.append(f'界限可行範圍：問{target}，「{phrase}」那端取到 {_fmt(val)}（{kind}，範圍 {lo}～{hi}）')
            continue
        raise Refuse('只給界限', f'原文「{phrase}」：問{target}，但答案 {_fmt(val)} 不是{target}（範圍 {lo}～{hi}）')

def _b12_unit_guard(q):
    leaves = []

    def walk(p):
        if not isinstance(p, dict):
            leaves.append(None)
            return
        c, a = (p.get('概念'), p.get('參數', []))
        if c in ('加', '減'):
            for x in a:
                walk(x)
        elif c in ('擁有', '指代') and len(a) > 1 and isinstance(a[1], str) and (a[1] not in NONE):
            leaves.append(word(a[1]))
        else:
            leaves.append(None)
    walk(q)
    if None in leaves or len(leaves) < 2:
        return
    y = leaves[0]
    for x in leaves[1:]:
        if same_unit(x, y):
            continue
        mx, my = (_measure_unit(x), _measure_unit(y))
        if _is_people(x) != _is_people(y) or mx != my or (mx and my and (not _rel_unit(x, y))):
            raise Refuse('單位不符', f'所求式把 {y} 跟 {x} 直接相加減')
TITLE_RE = re.compile('\\b(Doctor|Dr|Professor|Prof|Captain|Coach|Officer|Nurse|Aunt|Uncle|Grandma|Grandpa|Mr|Mrs|Ms|Miss|Sir)\\.?\\s+(?=[A-Z][a-z])')

def _one_line(p):
    try:
        import 解析 as _p
        return _p._one(p, False)
    except Exception:
        return str(p)

def _edit1(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum((x != y for x, y in zip(a, b))) == 1
    s, t = (a, b) if len(a) < len(b) else (b, a)
    return any((t[:i] + t[i + 1:] == s for i in range(len(t))))

def _group_item(p):
    if isinstance(p, str):
        return None
    if not isinstance(p, dict):
        return None
    c, a = (p.get('概念'), p.get('參數', []))
    if c in ('擁有', '指代'):
        return word(a[1]) if len(a) > 1 and a[1] not in NONE and (a[1] != '？') else None
    if c == '數量':
        return word(a[1]) if len(a) > 1 and a[1] not in NONE else None
    if c in ('加', '減', '乘', '除'):
        items = []
        for x in a:
            if isinstance(x, str) and num(x) is not None:
                continue
            g = _group_item(x)
            if g is None:
                return None
            items.append(g)
        if not items:
            return None
        if c in ('乘', '除') and (len(items) != 1 or (c == '除' and (not (isinstance(a[-1], str) and num(a[-1]) is not None)))):
            return None
        if any((not same_unit(items[0], g) for g in items[1:])):
            return None
        return items[0]
    return None
NO_LEFTOVER_RE = re.compile('\\bno (?:\\w+ ){0,3}?(?:left ?over|leftovers|remainders?|left)\\b|\\bnone (?:are |is |will be )?left\\b|\\bwithout (?:any )?(?:left ?over|leftovers|remainders?)\\b|\\bnothing (?:is |will be )?left\\b|\\bmust (?:all )?be (?:shared|split|divided) (?:equally|evenly) with nothing\\b', re.I)
SPLIT_LEFT_Q = re.compile('\\b(remain|remains|remaining|remainder|left|leftover|left over)\\b', re.I)
SPLIT_EACH_Q = re.compile('\\b(each|per|every)\\b', re.I)

def _near(text, n, w, gap=1):
    toks = re.findall('\\d[\\d,]*(?:\\.\\d+)?|[A-Za-z]+', text or '')
    w = word(w)
    if not w:
        return False
    for i, t in enumerate(toks):
        v = None
        if t[0].isdigit():
            try:
                v = Fraction(t.replace(',', ''))
            except (ValueError, ZeroDivisionError):
                continue
        elif t.lower() in WORDNUM and t.lower() not in ('a', 'an', 'once', 'both'):
            v = Fraction(WORDNUM[t.lower()])
        if v != n:
            continue
        for j in range(i + 1, min(i + 2 + gap, len(toks))):
            t2 = toks[j].lower()
            if word(t2) == w or t2 in (w, w + 's', w + 'es'):
                return True
            if toks[j][0].isdigit():
                break
    return False

def _split_source(text, qtext, tot, cnt, item, grp, kind):
    if not _near(text, tot, item):
        return f'總量 {tot} 在原文沒有緊接 {item}'
    if not _near(text, cnt, grp):
        return f'份數 {cnt} 在原文沒有緊接 {grp}'
    q = qtext or text
    m = re.search('\\b(how many|how much|what)\\b', q, re.I)
    q = q[m.start():] if m else q
    left = bool(SPLIT_LEFT_Q.search(q))
    if kind == '餘量' and (not left):
        return '問法不是問剩下幾件'
    if kind == '每人' and (left or not SPLIT_EACH_Q.search(q)):
        return '問法不是問每份幾件'
    return None

class Brain:

    def __init__(self):
        self.eqs = []
        self.n = 0
        self.label = {}
        self.ledger = OrderedDict()
        self.initial = set()
        self.price = {}
        self.goal = {}
        self.progress = {}
        self.asked = []
        self.unread = []
        self.quantities = []
        self.rates = []
        self.query = None
        self.rate_src, self.qty_src, self.asked_src = ([], [], [])
        self.names = set()
        self.query_generic = False
        self.query_unit = None
        self.notes = []
        self.events = []
        self.final_obs = []
        self.event_at = {}
        self.goals_raw = []
        self.problem_allow = set()
        self.hyp = None
        self.real = None
        self.hyp_ledger = None
        self.hyp_eq_books = []
        self.unread_src = []
        self._cur_s = None
        self.sells = []
        self.costs = []
        self.price_given = OrderedDict()
        self.bought = False
        self.have_q = []
        self.b12_expr_have = []
        self.subsets = []
        self.lost_keys = set()
        self.dec_keys, self.inc_keys = (set(), set())
        self.lost_pairs = []
        self.chance_def = {}
        self.steppings = {}
        self.defaults = []
        self.name_by_n = {}
        self._cover = set()
        self._rstack = ()
        self._b17_refs = {}
        self.punits = gm.units.ProblemUnits()
        self.partition_plan = None
        self.problem_text = ''
        self.problem_text_sents = []
        self.durations = []
        self.roundtrips = []
        self.areas = set()
        self.time_tags = OrderedDict()
        self.all_tags = set()
        self.ratios = []
        self.subset_uses = []
        self.dur_refs = []

    def var(self, label):
        self.n += 1
        v = f'v{self.n}'
        self.label[v] = label
        return v

    def eq(self, left, right, src):
        self.eqs.append({'left': left, 'right': right, '句': src})

    def find(self, s, i, create=True):
        s, i = (word(s), word(i))
        if i in AGE_ITEMS:
            i = 'year'
        if (s, i) in self.ledger:
            return (s, i)
        cands = [k for k in self.ledger if (s is None or k[0] == s) and (i is None or k[1] == i)]
        if not cands and s is not None and (i is not None):
            cands = [k for k in self.ledger if k[0] == s and k[1] is None]
            if not cands:
                cands = [k for k in self.ledger if k[0] == s and k[1] and (k[1].startswith(i + ' ') or i.startswith(k[1] + ' '))]
        if not cands and s is None and (i is not None):
            cands = [k for k in self.ledger if k[1] and (k[1].endswith(i) or i.endswith(k[1]))]
        if len(cands) == 1:
            return cands[0]
        if len(cands) > 1:
            init = [k for k in cands if k in self.initial]
            if len(init) == 1:
                return init[0]
            raise Refuse('指稱不明', f'{s}/{i} 對到 {cands}')
        if not create:
            raise Refuse('找不到量', f'{s}/{i}')
        key = (s, i)
        self.ledger[key] = [self.var(f'{s}/{i}@0')]
        return key

    def cur(self, s, i, create=True):
        return self.ledger[self.find(s, i, create)][-1]

    def first(self, s, i):
        return self.ledger[self.find(s, i)][0]

    def bump(self, key):
        v = self.var(f'{key[0]}/{key[1]}@{len(self.ledger[key])}')
        self.ledger[key].append(v)
        self.event_at.setdefault(key, []).append((getattr(self, '_k', 0), getattr(self, '_cur_n', None)))
        return v

    def expr(self, p, item=None, src=None):
        n = num(p)
        if n is not None:
            return str(n)
        if p == '？' and rule_on(R_UNKNOWN):
            return self.var(f"未給的量#{getattr(self, '_cur_n', None)}")
        if p in NONE or p == '？':
            raise Refuse('缺值', str(p))
        if isinstance(p, str):
            if is_unknown(p):
                key = self.find(asked_name(p), item)
                v = self.ledger[key][-1]
                if v not in self.asked:
                    self.asked.append(v)
                return v
            return self.cur(p, item)
        if isinstance(p, list):
            raise Refuse('清單不能當單值', str(p))
        c, a = (p['概念'], p.get('參數', []))
        if c == '月數':
            return month_count(a[0], a[1], src)
        if c == '還差':
            subj, item = (word(a[0]), word(a[1]))
            keys = [k for k in self.goal if (subj is None or k[0] == subj) and (item is None or k[1] == item)]
            if len(keys) != 1:
                raise Refuse('找不到目標', f'{subj}/{item}（目標的物要跟所求的單位一樣）')
            key = keys[0]
            gs = self.goal[key]
            out = gs[0]
            for g in gs[1:]:
                out = ['add', out, g]
            for x in self.progress.get(key, []):
                out = ['sub', out, x]
            return out
        if c in ARITH:
            xs = [self.expr(x, item, src) for x in a]
            out = xs[0]
            for x in xs[1:]:
                out = self.binop(ARITH[c], out, x, src)
            return out
        if c == '取整':
            if not _取整開():
                raise Refuse('取整關閉', '--不要程式腦_取整')
            how = _不等式正本().取整(a[1] if len(a) > 1 else '大')
            r, z = (self.var('取整前'), self.var(f'取整後（{how}）'))
            self.eq(r, self.expr(a[0], item, src), src)
            if not hasattr(self, 'rounds'):
                self.rounds = []
            self.rounds.append((r, z, how))
            return z
        if c == '比較倍':
            return ['mul', self.expr(a[3]), self.expr(a[1], a[2] if a[2] not in NONE else item, src)]
        if c == '比較差':
            return ['add', self.expr(a[1], a[2] if a[2] not in NONE else item, src), self.expr(a[3])]
        if c == '擁有':
            s, i, t = (a[0], a[1], a[3] if len(a) > 3 else None)
            if getattr(self, '_in_query', False) and isinstance(i, str) and (word(i) in TIME_UNITS):
                self.dur_refs.append(word(i))
            if t in ('起', 'start'):
                return self.first(s, i)
            return self.cur(s, i)
        if c == '年齡':
            v = self.cur(a[0], 'year')
            t = a[1] if len(a) > 1 else '0'
            if t in NONE:
                t = '0'
            if isinstance(t, dict) and t['概念'] == '當':
                return ['add', v, ['sub', self.expr(t['參數'][1]), self.cur(t['參數'][0], 'year')]]
            return ['add', v, self.expr(t)]
        if c == '比例份':
            if a[0] in ('起', '現在', '原有'):
                if not getattr(self, 'base', None):
                    raise Refuse('比例份基準不明', a[0])
                return ['mul', self.expr(a[2]), self.base[{'起': 0, '現在': 1, '原有': 2}[a[0]]]]
            return ['mul', self.expr(a[2]), self.expr(a[0], item, src)]
        if c == '負':
            return ['mul', '-1', self.expr(a[0], item, src)]
        if c == '換算':
            if isinstance(a[0], dict) and a[0].get('概念') in ('速率', '單價'):
                if _RULE_FORCE.get('B18-速率時間換算', B18_預設) and a[0]['概念'] == '速率':
                    e18 = self.b18_rate_time(a, item, src)
                    if e18 is not None:
                        return e18
                if not ENABLE_BOUND_RATIO_CONVERSION or a[0]['概念'] != '速率' or (not all((isinstance(x, str) and x.count('/') == 1 for x in a[1:3]))):
                    raise Refuse('換算速率方向不明', f'convert 裡是速率：{a[1]}→{a[2]}')
                return self.ratio_convert(a, item, src)
            if isinstance(a[0], dict) and a[0].get('概念') in ('擁有', '指代') and (len(a[0].get('參數', [])) > 1) and isinstance(a[0]['參數'][1], str) and (not same_unit(a[0]['參數'][1], a[1])):
                raise Refuse('換算單位不符', f"被換算的量是 {a[0]['參數'][1]}，不是 {a[1]}")
            r = gm.units.convert(1, a[1], a[2], _uctx())
            return ['mul', self.expr(a[0], item, src), str(Fraction(r['value']))]
        if c == '價值':
            own = word(f'{a[0]}:{a[1]}')
            if a[1] in NONE:
                own = word(a[0])
            pv = self.price[own] if own in self.price else self.price_var(a[1] if a[1] not in NONE else a[0])
            return ['mul', self.cur(a[0], a[1]), pv]
        if c == '單價':
            return self.price_var(a[0])
        if c == '營收':
            return self.revenue(a[0], a[1] if len(a) > 1 else None, src)
        if c == '利潤':
            return ['sub', self.revenue(a[0], a[1] if len(a) > 1 else None, src), self.cost_total(a[0])]
        if c == '產出':
            trace = []
            self.materialize_rates()
            known = self.known_names()
            e = _unit_chain(self.quantities, self.rates, word(a[1]), trace, who=word(a[0]), known=known, qsrc=self.qty_src)
            if e is None:
                raise Refuse('產出鏈不明', f'{a[0]}/{a[1]}')
            return e
        if c == '指代':
            return self.ref(a, item)
        if c == '速率':
            if num(a[2]) is not None:
                return str(num(a[2]))
            return self.rate_ref(a)
        if c == '子集比例':
            return self.subset_count(a, src)
        if c == '均分':
            return self.split_query(a, src)
        if c == '遺失':
            return self.lost_amount(a)
        if c == '機率':
            return self.chance(a, src)
        if c == '門檻速率':
            st = self.steppings.get(word(a[0]), [])
            if len(a) > 1 and a[1] not in NONE and (a[1] != '？'):
                return self.stepping_value(a, src)
            if len(st) != 1:
                raise Refuse('門檻速率不明', str(a[0]))
            return self.stepping_value(*st[0])
        if c == '預設值':
            inner, why = (a[0], a[1] if len(a) > 1 else '—')
            if num(inner) not in (0, 1):
                raise Refuse('預設值只收 0／1', str(inner))
            self.defaults.append(str(why) if why not in NONE else str(inner))
            return str(num(inner))
        if c in ('時段', '數量', '部分整體', '面積', '成本', '目標', '分配'):
            return self.block_ref(c, a, item, src)
        if c == '個數':
            return self.count_list(a)
        if c == '字母數':
            return self.letter_count(a, src)
        raise Refuse('式子概念未支援', c)

    def letter_count(self, a, src):
        s = a[0] if a else None
        if not isinstance(s, str) or s in NONE or s == '？' or (num(s) is not None) or (not re.search('[A-Za-z]', s)):
            raise Refuse('字母數字串無出處', str(s))
        text = ' '.join((x for x in ((src or {}).get('原文') if isinstance(src, dict) else None, self.problem_text) if x))
        if not re.search(f'(?<![A-Za-z]){re.escape(s.strip())}(?![A-Za-z])', text):
            raise Refuse('字母數字串無出處', f'「{s}」不在原文')
        n = sum((ch.isascii() and ch.isalpha() for ch in s))
        self.notes.append(f'字母數：{s.strip()}＝{n}（程式從原文字串數）')
        return str(n)

    def block_ref(self, c, a, item, src):

        def opt(i):
            x = a[i] if len(a) > i else None
            return word(x) if isinstance(x, str) and x not in NONE and (x != '？') and (not is_unknown(x)) else None

        def pick(hits, what):
            if len(hits) != 1:
                raise Refuse('指代不唯一' if hits else '指代找不到', f'{what} 對到 {len(hits)} 句')
            return hits[0]

        def total(xs):
            out = xs[0]
            for x in xs[1:]:
                out = ['add', out, x]
            return out
        if c == '時段':
            want = a[3] if len(a) > 3 and isinstance(a[3], str) and (a[3] not in NONE) else None
            if len(a) > 2 and num(a[2]) is not None:
                return str(num(a[2]))
            who, act = (opt(0), opt(1))
            d = pick([d for d in self.durations if (who is None or d['主體'] in (who, None)) and (act is None or d['活動'] == act)], f'時段 {who}/{act}')
            self.dur_refs.append(d['單位'])
            return self.unit_to(self.duration_var(d), d['單位'], want)
        if c == '數量':
            if a and is_unknown(a[0]) and asked_name(a[0]):
                return self.expr(a[0], a[1] if len(a) > 1 else item, src)
            if a and num(a[0]) is not None:
                return str(num(a[0]))
            unit, what = (opt(1), opt(2))
            q = pick([q for q, s in zip(self.quantities, self.qty_src) if s.get('概念') == '數量' and unit and q[1] and same_unit(q[1], unit) and (what is None or q[3] == what)], f'數量 {unit}/{what}')
            if q[0] is None:
                raise Refuse('缺值', f'數量 {unit}/{what}')
            return str(q[0])
        if c == '部分整體':
            parts = a[1] if len(a) > 1 else None
            it = a[2] if len(a) > 2 and a[2] not in NONE else item
            if parts in ('全部', 'all'):
                keys = [k for k in self.ledger if it and k[1] == word(it)]
                if not keys:
                    raise Refuse('所求加總找不到量', str(it))
                return total([self.ledger[k][-1] for k in keys])
            if not isinstance(parts, list) or not parts:
                raise Refuse('清單不能當單值', str(parts))
            return total([self.cur(p, it, create=False) if isinstance(p, str) and num(p) is None and (not is_unknown(p)) else self.expr(p, it, src) for p in parts])
        if c == '面積':
            sides = a[1] if len(a) > 1 else None
            if isinstance(sides, list) and len(sides) == 2 and all((num(x) is not None for x in sides)):
                return ['mul', str(num(sides[0])), str(num(sides[1]))]
            reg, unit = (opt(0), opt(2))
            k = pick([k for k in self.areas if k[0] == reg and (unit is None or same_unit(k[1], unit))], f'面積 {reg}')
            return self.ledger[k][0]
        if c == '成本':
            who, it = (opt(0), opt(1))
            x = pick([x for x in self.costs if (who is None or x['主體'] in (who, None)) and (it is None or x['物'] == it)], f'成本 {who}/{it}')
            return x['金額']
        if c == '目標':
            who, it = (opt(0), opt(1))
            k = pick([k for k in self.goal if (who is None or k[0] == who) and (it is None or k[1] == it)], f'目標 {who}/{it}')
            return total(self.goal[k])
        per, it = (opt(0), opt(1))
        i = pick([i for i, r in enumerate(self.rates) if r[3] == '*' and r[1] is not None and (self.rate_src[i].get('概念') in ('分配', '均分')) and (per is None or r[2] == per) and (it is None or r[0] == it)], f'分配 {per}/{it}')
        return str(self.rates[i][1])

    def per_unit_guard(self):
        if not self.dur_refs or not self.query:
            return
        qtext = (self.query[1].get('原文') or '').lower()
        m = re.search('\\b(how many|how much|how long|what)\\b', qtext)
        qtext = qtext[m.start():] if m else qtext
        for u in dict.fromkeys(self.dur_refs):
            if u and re.search(f'\\b(?:a|an|per|each|every)\\s+{re.escape(u)}s?\\b', qtext):
                raise Refuse('所求是每單位', f'問每 1 {u}，式子卻引用了 {u} 的時段長度')

    def duration_var(self, d):
        if d.get('var') is None:
            if d.get('busy'):
                raise Refuse('指代循環', f"時段 {d['主體']}/{d['活動']}")
            d['busy'] = True
            try:
                e = self.expr(d['長度'], None, d['s'])
            finally:
                d['busy'] = False
            d['var'] = self.var(f"{d['主體'] or '—'}/{d['活動'] or '時段'}@時段")
            self.eq(d['var'], e, d['s'])
        return d['var']

    def unit_to(self, v, frm, to):
        if not to or not frm or same_unit(frm, to):
            return v
        try:
            r = gm.units.convert(1, frm, to, _uctx())
        except Exception:
            raise Refuse('單位不符', f'{frm} → {to}')
        return ['mul', v, str(Fraction(r['value']))]

    def b18_rate_time(self, a, item, src):
        z = a[0].get('參數', [])
        if len(z) != 4 or not all((isinstance(x, str) for x in (a[1], a[2], z[3]))):
            return None
        d1, d2 = (word(a[1]), word(a[2]))
        if d1 not in B18_時間 or d2 not in B18_時間 or d1 == d2 or (not same_unit(z[3], d1)):
            return None
        qtext = (self.query[1].get('原文') or '' if self.query else '').lower()
        if not re.search(f'\\b{d2}s?\\b', qtext):
            return None
        if isinstance(z[1], str):
            for w in sorted(set(re.findall('[a-z]+', qtext))):
                if len(w) < 3 or same_unit(w, z[1]) or w in B18_時間 or (w.rstrip('s') in B18_時間):
                    continue
                try:
                    if gm.units.convert(1, z[1], w, _uctx()).get('value') is not None:
                        return None
                except Exception:
                    pass
        try:
            r = gm.units.convert(1, d2, d1, _uctx())
        except Exception:
            return None
        if r.get('value') is None:
            return None
        self.notes.append(f"B18 速率時間換算：每 {d1} → 每 {d2}（×{Fraction(r['value'])}）")
        return ['mul', self.expr(a[0], item, src), str(Fraction(r['value']))]

    def ratio_convert(self, a, item, src):
        from 比率單位 import parts, key, scoped_context
        z = a[0]['參數']
        if len(z) != 4 or z[0] in NONE or is_unknown(z[0]) or (z[2] != '？'):
            raise Refuse('換算速率缺明確引用', str(z))
        try:
            units = (*parts(a[1]), *parts(a[2]), z[1], z[3])
            uctx = scoped_context(_uctx(), units)
            pair = tuple((key(x, uctx) for x in parts(a[1])))
            if pair != tuple((key(x, uctx) for x in (z[1], z[3]))):
                raise Refuse('換算速率來源單位不符', str(z))
            self.materialize_rates()
            hits = [r for r in self.rates if r[3] == word(z[0]) and same_unit(r[0], z[1]) and same_unit(r[2], z[3]) and (r[1] is not None)]
            if len(hits) != 1 or pair != tuple((key(x, uctx) for x in (hits[0][0], hits[0][2]))):
                raise Refuse('換算速率引用不唯一或單位不符', str(z))
            tgt = tuple((key(x, uctx) for x in parts(a[2])))
            r = gm.units.convert_ratio(1, a[1], a[2], _uctx())
        except gm.Refusal as exc:
            raise Refuse('比率單位換算拒答', f'{exc.reason}: {a[1]}→{a[2]}')
        qtext = (self.query[1].get('原文') or '' if self.query else '').lower()
        said = set()
        for w in re.findall('[a-z]+', qtext):
            try:
                said.add(key(w, uctx))
            except Exception:
                pass
        if not all((t in said for t in tgt)):
            raise Refuse('換算目標單位問句沒寫', f'{a[2]} 不在問句：{qtext[:80]}')
        e = self.expr(a[0], item, src)
        for step in r['steps']:
            e = self.binop('mul' if step['axis'] == 'numerator' else 'div', e, str(Fraction(step['times'])), src)
        return e

    def binop(self, op, x, y, src):
        if op == 'div' and isinstance(y, str) and (num(y) == 0):
            raise Refuse('除以零')
        return [op, x, y]

    def lower(self, e, src=None):
        if not isinstance(e, list):
            return e
        x, y = (self.lower(e[1], src), self.lower(e[2], src))
        if e[0] != 'div':
            return [e[0], x, y]
        d = num(y) if isinstance(y, str) else None
        if d is not None:
            if d == 0:
                raise Refuse('除以零')
            return ['mul', x, str(1 / d)]
        w = self.var('商')
        self.eqs.append({'left': ['mul', w, y], 'right': x, '句': src})
        return w

    def lower_all(self, q):
        n = len(self.eqs)
        for i in range(n):
            e = self.eqs[i]
            e['left'], e['right'] = (self.lower(e['left'], e.get('句')), self.lower(e['right'], e.get('句')))
        return self.lower(q)

    def price_var(self, item):
        i = word(item)
        if i not in self.price:
            hits = [k for k in self.price if k and i and (k.endswith(i) or i.endswith(k))]
            if len(hits) == 1:
                return self.price[hits[0]]
            self.price[i] = self.var(f'單價/{i}')
        return self.price[i]

    def add(self, s):
        c, a = (s['概念'], s.get('參數', []))
        self._cur_s = s
        f = getattr(self, 'c_' + c, None)
        if f is None:
            raise Refuse('概念未支援', c)
        nm = names_in(s.get('原文') or '')
        self.names |= nm
        self.name_by_n.setdefault(s.get('句號'), set()).update(nm)
        why = provenance_check(s, self.problem_allow, self.problem_text)
        if why and c == '預設值' and a and _kb_default(a[0], self.problem_text):
            why = None
        full = re.search('[.?!][\\"\'”’)\\]]*\\s*$', s.get('原文') or '')
        role = None if why or not full else role_check(s, self.problem_text)
        role = role or (None if why else _owner_noun(s, self.problem_text))
        tm = None if why or role else _times_more(s)
        if tm:
            self.notes.append(f'多義（照 N 倍算）：{tm}')
        why = why or role
        if why:
            self.notes.append(f'出處守門：{why}')
            self.unread.append({'原文': s.get('原文'), '理由': why, '提及': []})
            if role:
                self.unread[-1]['守門提及'] = sorted({w for w in (word(x) for x in a[:3] if isinstance(x, str)) if w})
            self.unread_src.append((s, '守門'))
            return
        self._k = getattr(self, '_k', 0) + 1
        self._cur_n = s.get('句號')
        if c in ('變化', '移轉') and self.alias_event(c, a, s):
            return
        n0 = len(self.asked)
        f(a, s)
        self.tag_time(c, a)
        if len(self.asked) > n0:
            self.asked_src.append(s)

    def effects(self, c, a):

        def amt(x):
            n = num(x)
            if n is not None:
                return ('+' if n >= 0 else '-', str(abs(n)))
            if isinstance(x, dict) and x.get('概念') == '負' and x.get('參數'):
                inner = amt(x['參數'][0])
                return None if inner is None else ('-' if inner[0] == '+' else '+', inner[1])
            if x in NONE or x == '？' or (isinstance(x, str) and is_unknown(x)):
                return None
            return ('+', repr(x))
        if c == '變化':
            if len(a) < 3 or a[1] in NONE or a[1] == '？':
                return None
            d = amt(a[2])
            return None if d is None else frozenset({(word(a[0]), word(a[1]), d[0], d[1])})
        if len(a) < 4 or a[2] in NONE or a[2] == '？':
            return None
        d = amt(a[3])
        if d is None:
            return None
        flip = '-' if d[0] == '+' else '+'
        out = set()
        for who, sign in ((a[0], flip), (a[1], d[0])):
            if who in NONE or who in ('外', '？'):
                continue
            out.add((word(who), word(a[2]), sign, d[1]))
        return frozenset(out)

    def alias_event(self, c, a, s):
        src = s.get('原文')
        eff = self.effects(c, a)
        if not src or not eff:
            if src is not None and eff is not None:
                self.events.append((src, s.get('句號'), eff, c, a))
            return False
        for psrc, pn, peff, pc, pa in self.events:
            if psrc != src or pn != s.get('句號'):
                continue
            amounts = {e[3] for e in eff | peff}
            if len(amounts) != 1:
                continue
            v = next(iter(amounts))
            try:
                times = sum((1 for x, _ in number_pairs(src) if x == Fraction(v))) or sum((1 for w in re.findall('[a-z]+', src.lower()) if WORDNUM.get(w) == Fraction(v)))
            except (ValueError, ZeroDivisionError):
                continue
            if times != 1:
                continue
            if not eff & peff:
                continue
            if eff <= peff:
                self.notes.append(f'別名事件只算一次：{src}')
                return True
            if peff < eff and c == '移轉':
                extra = eff - peff
                g, r = (a[0], a[1])
                keep_g = any((e[0] == word(g) for e in extra))
                keep_r = any((e[0] == word(r) for e in extra))
                self.c_移轉([g if keep_g else '外', r if keep_r else '外'] + list(a[2:]), s)
                self.events.append((src, s.get('句號'), eff, c, a))
                self.notes.append(f'別名事件補另一方：{src}')
                return True
            raise Refuse('事件身份不明', f'同一句兩張事件卡部分重疊：{src}')
        self.events.append((src, s.get('句號'), eff, c, a))
        return False

    def c_擁有(self, a, s):
        subj, item, val = (a[0], a[1], a[2])
        t = a[3] if len(a) > 3 else None
        if is_unknown(subj):
            subj = asked_name(subj)
        key = self.find(subj, item)
        if t in ('起', 'start') or len(self.ledger[key]) == 1:
            v = self.ledger[key][0]
            self.initial.add(key)
        else:
            v = self.ledger[key][-1]
        end = t in END_T
        if is_unknown(a[0]) or val == '？':
            if is_unknown(a[0]) and v not in self.asked:
                self.asked.append(v)
                if end:
                    self.final_obs.append({'key': key, 'v': v, 'asked': True, 's': s, 'k': self._k})
            return
        e = self.expr(val, item, s)
        if t not in ('起', 'start') and v in _free(e):
            p = periodic_once(s)
            if p:
                raise Refuse('週期事件只算一次', f"原文「{p}」：{s.get('原文')}")
            v = self.bump(key)
            self.notes.append(f'指代：{key} 新值引用原本的量 → 開新版')
        elif _is_tag(t) and (key, word(t)) not in self.time_tags and any((x['left'] == v for x in self.eqs)):
            v = self.bump(key)
            self.notes.append(f'時點 {t}：{key} 開新版')
        self.eq(v, e, s)
        if not end and num(val) is not None and (v == self.ledger[key][0]):
            self.have_q.append((num(val), key[1], key, s, key[0]))
        elif not end and v == self.ledger[key][0]:
            self.b12_expr_have.append((key[1], key, s, key[0]))
        if end:
            self.final_obs.append({'key': key, 'v': v, 'eq': self.eqs[-1], 's': s, 'k': self._k})

    def finalize(self):
        for o in self.final_obs:
            key, n = (o['key'], o['s'].get('句號'))
            after = [(k2, n2) for k2, n2 in self.event_at.get(key, []) if k2 > o['k']]
            if not after or n is None or any((n2 is None for _, n2 in after)):
                continue
            if not any((n2 < n for _, n2 in after)):
                continue
            if not all((n2 < n for _, n2 in after)):
                raise Refuse('期末觀察時點不明', f'{key} 的觀察句 #{n} 前後都有事件')
            last = self.ledger[key][-1]
            if o.get('asked'):
                self.asked[self.asked.index(o['v'])] = last
            else:
                o['eq']['left'] = last
            self.notes.append(f'期末觀察綁到最後一版：{key}')

    def c_數量(self, a, s):
        val, unit = (a[0], a[1])
        what = a[2] if len(a) > 2 else None
        n = num(val)
        self.quantities.append((n, word(unit), what, word(what) if isinstance(what, str) and what not in NONE else None))
        self.qty_src.append(s)
        if what not in NONE and (not isinstance(what, (dict, list))):
            key = self.find(what, unit)
            if n is not None:
                self.eq(self.ledger[key][0], str(n), s)
                self.initial.add(key)

    def c_變化(self, a, s):
        subj, item, d = (a[0], a[1], a[2])
        if item in NONE or item == '？':
            keys = [k for k in self.ledger if subj in NONE or subj == '？' or k[0] == word(subj)]
            for k in keys:
                self.bump(k)
            self.notes.append(f'變化物不明：{subj}')
            return
        key = self.find(subj, item)
        before = self.ledger[key][-1]
        if d == '？' or d in NONE:
            self.bump(key)
            return
        self.event_guard(d, s, item)
        self.mult_word_guard(d, s, key)
        vs = self.ledger[key]
        d = self.share_basis(d, key, s)
        self.base = (vs[0], before, vs[1] if len(vs) > 1 else vs[0])
        try:
            delta = self.expr(d, item, s)
        finally:
            self.base = None
        after = self.bump(key)
        if isinstance(d, dict) and d['概念'] == '負':
            self.eq(after, ['sub', before, delta[2]], s)
            self.dec_keys.add(key)
        else:
            self.eq(after, ['add', before, delta], s)
            nd = num(d) if not isinstance(d, dict) else None
            (self.dec_keys if nd is not None and nd < 0 else self.inc_keys).add(key)

    def event_guard(self, d, s, item):
        p = periodic_once(s)
        if p:
            raise Refuse('週期事件只算一次', f"原文「{p}」：{s.get('原文')}")
        f = fraction_amount(d, s, item)
        if f:
            raise Refuse('分數是量還是比例不明', f"原文「{f}」：{s.get('原文')}")

    def mult_word_guard(self, d, s, key):
        m = MULT_WORD_RE.search((s.get('原文') or '').lower())
        p = d.get('參數', []) if isinstance(d, dict) else []
        if m and isinstance(d, dict) and (d.get('概念') in ('擁有', '指代')) and (len(p) > 1) and (word(p[0]) == key[0]) and (word(p[1]) == key[1]):
            raise Refuse('倍數詞沒寫進變化', f"原文「{m.group(0)}」，變化量只引用舊量：{s.get('原文')}")

    def share_basis(self, d, key, s):

        def has_now_share(x):
            if isinstance(x, dict):
                if x.get('概念') == '比例份' and x.get('參數') and (x['參數'][0] in ('現在', 'now')):
                    return True
                return any((has_now_share(y) for y in x.get('參數', [])))
            return isinstance(x, list) and any((has_now_share(y) for y in x))

        def to_start(x):
            if isinstance(x, dict):
                a = [to_start(y) for y in x.get('參數', [])]
                if x.get('概念') == '比例份' and a and (a[0] in ('現在', 'now')):
                    a[0] = '起'
                return dict(x, 參數=a)
            return [to_start(y) for y in x] if isinstance(x, list) else x
        text = (s.get('原文') or '').lower()
        if not has_now_share(d) or not text or len(self.ledger[key]) <= 1:
            return d
        if REMAIN_RE.search(text):
            return d
        if ORIGINAL_RE.search(text):
            self.notes.append('比例份基準：原文指原本的量 → 起')
            return to_start(d)
        if AND_THEN_RE.search(text):
            self.notes.append('比例份基準：and then … of what she had＝前一事件之後的當下 → 現在')
            return d
        if re.search('\\bof (the|his|her|their|its)\\b', text) and self.only_decreases(key):
            self.notes.append('比例份基準：定指且之前只有減少 → 起')
            return to_start(d)
        raise Refuse('比例份基準不明', f"{key} 之前已有事件，原文沒說是剩下的還是原本的：{s.get('原文')}")

    def only_decreases(self, key):
        vs = self.ledger[key]
        for e in self.eqs:
            if e['left'] in vs[1:]:
                r = e['right']
                dec = isinstance(r, list) and (r[0] == 'sub' or (r[0] == 'add' and isinstance(r[2], str) and (num(r[2]) is not None) and (num(r[2]) < 0)))
                if not dec:
                    return False
        return len(vs) > 1

    def basis_ref(self, p, item, s, side):
        if not isinstance(p, str) or is_unknown(p) or num(p) is not None or (p in NONE):
            return None
        text = (s.get('原文') or '').lower()
        m = ORIGINAL_RE.search(text)
        if not m:
            return None
        cmp_ = [x.start() for x in re.finditer('\\b(than|as)\\b', text)]
        if not cmp_:
            return None
        after = m.start() > cmp_[-1] if side == 'base' else m.start() < cmp_[0]
        if not after:
            return None
        key = self.find(p, item)
        if len(self.ledger[key]) <= 1:
            return None
        self.notes.append(f'比較基準綁起始版：{p}')
        return self.ledger[key][0]

    def c_移轉(self, a, s):
        g, r, item, val = (a[0], a[1], a[2], a[3])
        if item in NONE or item == '？':
            for k in [k for k in self.ledger if k[0] in (word(g), word(r))]:
                self.bump(k)
            return
        if val != '？' and val not in NONE:
            self.event_guard(val, s, item)
        amount = None if val == '？' else self.expr(val, item, s)
        for who, op in ((g, 'sub'), (r, 'add')):
            if who in NONE or who in ('外', '？'):
                continue
            key = self.find(who, item)
            before = self.ledger[key][-1]
            after = self.bump(key)
            if amount is not None:
                self.eq(after, [op, before, amount], s)

    def c_比較差(self, a, s):
        tgt, base, item, d = (a[0], a[1], a[2], a[3])
        if d == '？':
            return
        self.age_shift_guard(a, s)
        t = self.basis_ref(tgt, item, s, 'target') or (self.expr(tgt, item, s) if isinstance(tgt, dict) else self.target(tgt, item))
        bv = self.basis_ref(base, item, s, 'base') or self.expr(base, item, s)
        de = self.expr(d)
        if _free(de) & _free(bv) and (not _pure_scale(de)):
            raise Refuse('比較差的差又引用基準', f"{s.get('原文') or ''}")
        self.eq(t, ['add', bv, de], s)

    def c_比較倍(self, a, s):
        tgt, base, item, k = (a[0], a[1], a[2], a[3])
        self.age_shift_guard(a, s)
        t = self.basis_ref(tgt, item, s, 'target') or (self.expr(tgt, item, s) if isinstance(tgt, dict) else self.target(tgt, item))
        bv = self.basis_ref(base, item, s, 'base') or self.expr(base, item, s)
        ke = self.expr(k)
        if _free(ke) & _free(bv):
            raise Refuse('比較倍的倍又引用基準', f"{s.get('原文') or ''}")
        self.eq(t, ['mul', ke, bv], s)

    def target(self, name, item):
        if is_unknown(name):
            v = self.cur(asked_name(name), item)
            if v not in self.asked:
                self.asked.append(v)
            return v
        return self.cur(name, item)

    def c_部分整體(self, a, s):
        whole, parts, item = (a[0], a[1], a[2] if len(a) > 2 else None)
        w = self.target(whole, item) if isinstance(whole, str) and num(whole) is None else self.expr(whole, item, s)
        xs = [self.target(p, item) if isinstance(p, str) and num(p) is None else self.expr(p, item, s) for p in parts]
        tot = xs[0]
        for x in xs[1:]:
            tot = ['add', tot, x]
        self.eq(w, tot, s)

    def c_比例份(self, a, s):
        whole, part, f = (a[0], a[1], a[2])
        p = self.target(part, None)
        self.eq(p, ['mul', self.expr(f), self.expr(whole, None, s)], s)

    def c_每組(self, a, s):
        cont, item, per = (a[0], a[1], a[2])
        ck = [k for k in self.ledger if k[0] == word(cont) and k[1] != word(item)]
        if len(ck) != 1:
            if not ck and num(per) is not None:
                self.rates.append((word(item), num(per), word(cont), '*'))
                self.rate_src.append(s)
                self.notes.append(f'每組當共用速率：{item}／{cont}')
                return
            raise Refuse('每組容器數不明', str(cont))
        key = self.find(cont, item)
        self.eq(self.ledger[key][-1], ['mul', self.expr(per), self.ledger[ck[0]][-1]], s)

    def c_單價(self, a, s):
        item, p = (a[0], a[1])
        if p == '？':
            self.price_var(item)
            return
        self.eq(self.price_var(item), self.expr(p, None, s), s)
        self.rates.append((None, num(p), word(item), None))
        self.rate_src.append(s)
        per = a[2] if len(a) > 2 else None
        if per in NONE or same_unit(per, item) or _rel_unit(per, 'dollar'):
            it = word(item)
            self.price_given[it] = None if it in self.price_given else s

    def c_購買(self, a, s):
        buyer, item, cnt, price = (a[0], a[1], a[2], a[3])
        self.bought = True
        money = self.find(buyer, 'dollar')
        before = self.ledger[money][-1]
        after = self.bump(money)
        pv = self.price_var(item)
        if isinstance(price, dict) and price['概念'] == '單價':
            price = price['參數'][1]
        if price != '？':
            self.eq(pv, self.expr(price, None, s), s)
        if cnt == '？':
            return
        c = self.expr(cnt, None, s)
        self.eq(after, ['sub', before, ['mul', c, pv]], s)
        spent = self.find(buyer, '花費')
        sb = self.ledger[spent][-1]
        if len(self.ledger[spent]) == 1 and spent not in self.initial:
            self.eq(sb, '0', s)
            self.initial.add(spent)
        sa = self.bump(spent)
        self.eq(sa, ['add', sb, ['mul', c, pv]], s)

    def c_賣出(self, a, s):
        subj, item, cnt, price = (a[0], a[1], a[2], a[3])
        if isinstance(price, dict) and price.get('概念') == '單價':
            price = price['參數'][1]
        pe = None if price in NONE or price == '？' else self.expr(price, None, s)
        ce = None if cnt in NONE or cnt == '？' else self.expr(cnt, item, s)
        who = None if subj in NONE or subj == '？' else word(subj)
        self.sells.append({'主體': who, '物': word(item), '數量': ce, '單價': pe, 's': s})
        if who is not None:
            money = self.find(who, 'dollar')
            before = self.ledger[money][-1]
            after = self.bump(money)
            if ce is not None and pe is not None:
                self.eq(after, ['add', before, ['mul', ce, pe]], s)

    def c_成本(self, a, s):
        subj, item, amt = (a[0], a[1], a[2])
        if (amt in NONE or amt == '？') and 補缺開('補缺_成本反推_開') and (subj not in NONE) and (subj != '？') and (item not in NONE):
            who = word(subj)
            v = self.var(f'成本/{who}/{word(item)}')
            self.costs.append({'主體': who, '物': word(item), '金額': v, 's': s})
            money = self.find(who, 'dollar')
            before = self.ledger[money][-1]
            after = self.bump(money)
            self.eq(after, ['sub', before, v], s)
            self.notes.append(f'補缺_成本反推：{who}/{word(item)} 的金額由帳反推')
            return
        if amt in NONE or amt == '？':
            raise Refuse('缺值', '成本金額')
        who = None if subj in NONE or subj == '？' else word(subj)
        e = self.expr(amt, None, s)
        self.costs.append({'主體': who, '物': word(item) if item not in NONE else None, '金額': e, 's': s})
        if who is not None:
            money = self.find(who, 'dollar')
            before = self.ledger[money][-1]
            after = self.bump(money)
            self.eq(after, ['sub', before, e], s)

    def c_分配(self, a, s):
        each, item, n = (a[0], a[1], a[2])
        self.rates.append((word(item), num(n), word(each), '*'))
        self.rate_src.append(s)
    SPLIT_EACH = {'每人', 'each', 'share', 'per', '每份', '商'}
    SPLIT_LEFT = {'餘量', 'remainder', 'leftover', 'left', 'remain', '餘', '剩下'}

    def c_均分(self, a, s):
        if len(a) > 4 and a[4] not in NONE:
            raise Refuse('均分所求只用在問題', str(a[4]))
        tot, cnt = (num(a[0]), num(a[1]) if len(a) > 1 else None)
        if tot is None or cnt is None:
            raise Refuse('均分要字面數', f"{a[0]}／{(a[1] if len(a) > 1 else '—')}")
        if cnt <= 0:
            raise Refuse('除以零')
        per = tot / cnt
        if per.denominator != 1:
            raise Refuse('均分不整除', f'{tot}÷{cnt}（物品能不能切，事實句看不出來；要問整件請用問題（均分（…，每人／餘量）））')
        item = a[2] if len(a) > 2 else None
        grp = a[3] if len(a) > 3 and a[3] not in NONE else '份'
        if item in NONE:
            raise Refuse('均分物不明')
        self.c_分配([grp, item, str(per)], s)

    def split_query(self, a, src):
        if len(a) < 5 or a[4] in NONE:
            tot, cnt = (self.expr(a[0], None, src), self.expr(a[1], None, src))
            t, c = (num(tot) if isinstance(tot, str) else None, num(cnt) if isinstance(cnt, str) else None)
            if t is not None and c is not None and c and ((t / c).denominator != 1):
                raise Refuse('均分不整除', f'{t}÷{c}（沒寫所求：每人／餘量）')
            return self.binop('div', tot, cnt, src)
        tot, cnt, item, grp, want = (num(a[0]), num(a[1]), a[2], a[3], str(a[4]).strip().lower())
        if tot is None or cnt is None or tot.denominator != 1 or (cnt.denominator != 1) or (tot < 0) or (cnt <= 0):
            raise Refuse('均分要正整數字面', f'{a[0]}／{a[1]}')
        kind = '每人' if want in self.SPLIT_EACH else '餘量' if want in self.SPLIT_LEFT else None
        if kind is None:
            raise Refuse('均分所求不認得', want)
        text = self.problem_text
        if not text or (src or {}).get('出處') == '無':
            raise Refuse('均分出處不足', '整件分配要有原文')
        why = _split_source(text, (src or {}).get('原文') or '', tot, cnt, item, grp, kind)
        if why:
            raise Refuse('均分出處不符', why)
        T, N = (int(tot), int(cnt))
        q, r = divmod(T, N)
        if kind == '每人' and r and NO_LEFTOVER_RE.search(text):
            raise Refuse('均分不整除', f'{T}÷{N}：原文說要分完、不能留餘')
        self.partition_plan = {'kind': 'control', 'rows': [['除' if kind == '每人' else '餘', '甲', T, N], ['輸出', '甲']], 'output_scale': '1'}
        self.notes.append(f'整件分配：{T} {item} 分給 {N} {grp}，所求{kind}（商 {q} 餘 {r}）')
        if kind == '每人':
            return ['div', str(T), str(N)] if r == 0 else ['div', ['sub', str(T), str(r)], str(N)]
        return ['sub', str(T), ['mul', str(N), str(q)]]

    def c_題內單位(self, a, s):
        unit, val, base = (a[0], num(a[1]) if len(a) > 1 else None, a[2] if len(a) > 2 else None)
        if unit in NONE or base in NONE or val is None or (val <= 0):
            raise Refuse('缺值', '題內單位')
        try:
            self.punits.define(str(unit), val, str(base), evidence=s.get('原文') or s.get('出處') or '')
        except gm.Refusal as e:
            raise Refuse('條件矛盾', f'題內單位 {unit}：{e.reason}')
        nus = [word(base)] + [word(x) for x in s.get('_計數物', [])]
        for nu in dict.fromkeys(nus):
            self.rates.append((nu, val, word(unit), '*'))
            self.rate_src.append(s)

    def c_子集比例(self, a, s):
        univ, feat, ratio = (a[0], a[1], a[2])
        if ratio in NONE or ratio == '？' or feat in NONE:
            raise Refuse('缺值', '子集比例')
        self.subsets.append((univ, word(feat), ratio, s))

    def subset_count(self, a, src):
        group, feat = (a[0], word(a[1]))
        hits = [x for x in self.subsets if x[1] == feat or same_unit(x[1], feat)]
        if len(hits) != 1:
            raise Refuse('子集比例不明', f'特徵 {feat} 有 {len(hits)} 句比例')
        univ, _, ratio, s = hits[0]
        if not isinstance(group, dict):
            raise Refuse('子集比例缺群', f'{group}：要指到一個有人數的量')
        gi = _group_item(group)
        if gi is None:
            raise Refuse('子集群量綱不明', _one_line(group))
        u = word(univ) if isinstance(univ, str) else None
        if u and (not (same_unit(u, gi) or IS_A.get(word(gi)) == u)):
            raise Refuse('子集宇集不符', f'比例講 {u}，群是 {gi}')
        self.subset_uses.append((feat, _one_line(group)))
        return ['mul', self.expr(group, None, src), self.expr(ratio, None, s)]

    def ref(self, a, item=None):
        subj = None if a[0] in NONE or a[0] == '？' else a[0]
        it = a[1] if len(a) > 1 and a[1] not in NONE else item
        how = str(a[2]).strip().lower() if len(a) > 2 and a[2] not in NONE else 'now'
        if subj is None:
            cands = [k for k in self.ledger if it and k[1] and same_unit(k[1], it)]
            if len(cands) != 1:
                raise Refuse('指代不唯一', f'{it} 對到 {cands}')
            key = cands[0]
        else:
            try:
                key = self.find(subj, it, create=False)
            except Refuse as e:
                raise Refuse('指代不唯一' if e.reason == '指稱不明' else '指代找不到', e.detail)
        if how in REF_START:
            return self.ref_guard(key, 'start', self.ledger[key][0])
        if how in REF_NOW:
            return self.ref_guard(key, 'now', self.ledger[key][-1])
        lab = word(how)
        if (key, lab) in self.time_tags:
            return self.ref_guard(key, lab, self.time_tags[key, lab])
        if lab in self.all_tags:
            raise Refuse('倍率引用未來時點', f'{key} 的時點 {lab} 還沒發生（指向後面的事件）')
        raise Refuse('指代詞不認得', how)

    def tag_time(self, c, a):
        ts = TIME_SLOT.get(c)
        if ts is None or len(a) <= ts:
            return
        lab = a[ts]
        if not isinstance(lab, str) or lab in NONE or lab in ('起', 'start', '？') or (lab in END_T) or (num(lab) is not None):
            return
        lab = word(lab)
        whos = [a[0], a[1]] if c == '移轉' else [a[0]]
        item = a[2] if c == '移轉' else a[1]
        for who in whos:
            if who in NONE or who in ('外', '？') or item in NONE:
                continue
            try:
                key = self.find(asked_name(who) if is_unknown(who) else who, item, create=False)
            except Refuse:
                continue
            self.time_tags[key, lab] = self.ledger[key][-1]

    def ref_guard(self, key, kind, v):
        src = self.query[1] if getattr(self, '_in_query', False) and self.query else self._cur_s
        text = ((src or {}).get('原文') or '').lower()
        if not text:
            return v
        named = {lab: x for (k, lab), x in self.time_tags.items() if k == key and lab and re.search(f'\\b{re.escape(lab)}\\b', text)}
        if named and v not in named.values():
            raise Refuse('倍率基準與原文不符', f"原文指 {sorted(named)} 那一刻，指代卻是 {kind}：{src.get('原文')}")
        now_cue = NOW_CUE_RE.search(text) or REMAIN_RE.search(text)
        if kind == 'start' and now_cue and (not ORIGINAL_RE.search(text)) and (len(self.ledger[key]) > 1):
            raise Refuse('倍率基準與原文不符', f"原文說「{now_cue.group(0)}」（當時的量），指代卻是起始量：{src.get('原文')}")
        if kind == 'now' and ORIGINAL_RE.search(text) and (not now_cue) and (len(self.ledger[key]) > 1):
            raise Refuse('倍率基準與原文不符', f"原文說原本的量，指代卻是目前量：{src.get('原文')}")
        return v

    def c_比例(self, a, s):
        groups, weights, item = (a[0], a[1], a[2] if len(a) > 2 else None)
        if not isinstance(groups, list) or not isinstance(weights, list) or len(groups) != len(weights) or (len(groups) < 2):
            raise Refuse('比例格式', '群與份要一樣多、至少兩群')
        ws = [num(w) for w in weights]
        if any((w is None or w <= 0 for w in ws)):
            raise Refuse('比例份要正字面數', str(weights))
        gs = [word(g) for g in groups]
        if None in gs or len(set(gs)) != len(gs):
            raise Refuse('比例群重複或不明', str(groups))
        u = self.var(f"每份/{word(item) or '份'}")
        vs = []
        for g, w in zip(groups, ws):
            v = self.target(g, item)
            self.eq(v, ['mul', str(w), u], s)
            vs.append(v)
        self.ratios.append((vs, u, s))

    def count_list(self, a):
        xs = a[0] if a else None
        if not isinstance(xs, list) or len(xs) < 2 or (not all((isinstance(x, str) and x not in NONE for x in xs))):
            raise Refuse('列舉格式', str(xs))
        ws = [word(x) for x in xs]
        if len(set(ws)) != len(ws):
            raise Refuse('列舉重複', str(xs))
        toks = {word(t) for t in re.findall('[a-z][a-z\\-]*', self.problem_text.lower())}
        low = self.problem_text.lower()
        miss = [x for x, w in zip(xs, ws) if w not in toks and (not re.search(f'\\b{re.escape(str(x).lower())}\\b', low))]
        if miss:
            raise Refuse('列舉無出處', f'{miss[0]} 不在原文')
        return str(len(ws))

    def b14_inverse_rate(self, subj, unit, start=False):
        U = word(unit)
        if not U or U in GENERIC_ITEM or start or (_RULE_FORCE.get('B14-反向速率') == 0):
            return None
        who = word(subj) if subj not in NONE and subj != '？' else None
        if any((k[1] == U for k in self.ledger)):
            return None
        self.materialize_rates()
        cand = [(i, r) for i, r in enumerate(self.rates) if r[2] and word(r[2]) == U and r[0] and (r[1] not in (None, 0)) and (r[3] in (None, '*') or who is None or r[3] == who)]
        if len({(word(r[0]), repr(r[1])) for _, r in cand}) != 1:
            return None
        rate_index, rate = cand[0]
        nu, k = (word(rate[0]), rate[1])
        k = _rv(k)
        keys = [kk for kk in self.ledger if kk[1] == nu and (who is None or kk[0] == who)]
        if len(keys) == 1:
            x = self.ledger[keys[0]][-1]
        elif not keys:
            x, _, _ = self.chain_for(nu, who, exclude_rates=(rate_index,))
            if x is None:
                return None
        else:
            return None
        self.notes.append(f"反向速率：{U}＝{nu}÷每 {U} {(k if isinstance(k, str) else '（式子）')} {nu}")
        return ['div', x, k]

    def b16_ask_chain(self, subj, unit, start=False):
        U = word(unit)
        if start or not U or U in GENERIC_ITEM or (not _RULE_FORCE.get('B16-所求單位鏈', B16_預設)):
            return None
        if any((k[1] == U for k in self.ledger)) or self.asked:
            return None
        who = word(subj) if subj not in NONE and subj != '？' else None
        try:
            x, srcs, subs = self.chain_for(U, who)
            if x is None or not any((s_ is not None and s_.get('概念') in ('速率', '單價', '分配', '均分') for s_ in srcs)):
                return None
            self.check_owner(srcs, subs)
        except Refuse:
            return None
        self.notes.append(f'B16 所求單位鏈：{U} 由速率鏈組出')
        return x

    def b12_spent_for_pay(self, key, t):
        try:
            import 場景句 as _SC
            if not _SC.價格並列開():
                return None
        except Exception:
            return None
        if t not in ('現在', 'now', None) or not key or (not _rel_unit(key[1], 'dollar')) or (key in self.initial):
            return None
        qtext = (self.query[1].get('原文') or '' if self.query else '').lower()
        if not re.search('\\b(pay|pays|paid|spend|spends|spent|cost|costs)\\b', qtext) or re.search('\\b(left|remain|remaining|change|still|have now|has now)\\b', qtext):
            return None
        sk = (key[0], '花費')
        if sk not in self.ledger or len(self.ledger[sk]) < 2:
            return None
        if len(self.ledger[key]) != len(self.ledger[sk]):
            return None
        alltext = (qtext + ' ' + str(getattr(self, 'problem_text', '') or '')).lower()
        if re.search('\\b(split|splits|share|shares|shared|half off|off|discount|discounts|coupon|tip|tips|tax|taxes|refund|percent|free|sale|change)\\b|%', alltext):
            return None
        self.notes.append('付了多少：錢帳無起始值，答購買花費')
        return self.ledger[sk][-1]

    def b12_price_sum(self, who):
        try:
            import 場景句 as _SC
            if not _SC.價格並列開():
                return None
        except Exception:
            return None
        qtext = (self.query[1].get('原文') or '' if self.query else '').lower()
        if not re.search('\\b(total|pay|pays|paid|spend|spends|spent|cost|costs|price)\\b', qtext):
            return None
        prices = [word(r[2]) for r, src in zip(self.rates, self.rate_src) if r[0] is None and r[2] and (r[1] is not None) and isinstance(src, dict) and (src.get('概念') == '單價')]
        if len(prices) < 2 or len(set(prices)) != len(prices):
            return None
        money = {'dollar', 'usd', '花費', 'money', 'cent'}
        keys = [k for k in self.ledger if k[1] and k[1] not in money and (not _measure_unit(k[1])) and (who is None or k[0] == who)]
        if not keys or (who is None and len({k[0] for k in keys}) != 1):
            return None

        def match(x):
            return [p for p in prices if p == x or same_unit(p, x) or p.split()[0] == x]
        terms, used = ([], [])
        for k in keys:
            m = match(k[1])
            if len(m) != 1:
                return None
            used.append(m[0])
            terms.append(['mul', self.ledger[k][-1], self.price_var(m[0])])
        if len(terms) < 2 or sorted(used) != sorted(prices):
            return None
        out = terms[0]
        for t in terms[1:]:
            out = ['add', out, t]
        self.notes.append('價錢合計：Σ 數量×單價（' + '、'.join((f'{k[1]}×{p}' for k, p in zip(keys, used))) + '）')
        return out

    def b12_total(self, subj, unit, start=False):
        U = word(unit)
        subj = word(subj) if subj not in NONE and subj != '？' else None
        if not U or U in GENERIC_ITEM:
            return None
        if any((k[1] == U and (subj is None or k[0] == subj) for k in self.ledger)):
            return None
        qtext = (self.query[1].get('原文') or '' if self.query else '').lower()
        total_cue = bool(B12_TOTAL_RE.search(qtext))
        coll = U in B12_COLLECTIVE
        dens = {word(r[2]) for r in self.rates if r[2]}
        how = set()
        bad = []

        def member(it):
            if not it or it == U or it in dens or (it in GENERIC_ITEM):
                return False
            if head(it) == U:
                how.add('中心詞')
                return True
            if IS_A.get(it) == U or IS_A.get(head(it)) == U:
                how.add('知識庫')
                return True
            if coll and (not _measure_unit(it)):
                if not _a74_off('A1七十四B12成員'):
                    sig = _a74_member_sig(it, U)
                    if sig == 'doubt' or (U in B12_NARROW and sig != 'yes'):
                        bad.append(it)
                        return False
                how.add('類別詞')
                return True
            return False
        terms, owners = ([], [])
        for k, vs in self.ledger.items():
            if (subj is None or k[0] == subj) and k[0] not in ('外',) and member(k[1]):
                terms.append(vs[0] if start else vs[-1])
                owners.append(k[0])
        pairs = []
        for nu, rv, den, who in self.rates:
            w = None if who in (None, '*') else who
            if rv is None or not nu or (subj is not None and w not in (None, subj)):
                continue
            if member(word(nu)) or (same_unit(nu, U) and total_cue):
                if any((k[1] == word(nu) and (w is None or k[0] == w) for k in self.ledger)):
                    continue
                if (word(nu), w) not in pairs:
                    pairs.append((word(nu), w))
        if start and pairs:
            return None
        if any((p[0] == U for p in pairs)):
            if len({p[1] for p in pairs if p[0] == U}) < 2:
                return None
            how.add('各鏈加總')
        for nu, w in pairs:
            e, _, _ = self.chain_for(nu, w or subj)
            if e is None:
                return None
            terms.append(e)
            owners.append(w)
        if bad:
            self.notes.append(f"B12 類別加總不答：{'、'.join(dict.fromkeys(bad))} 是不是 {U} 沒確定（A1七十四）")
            return None
        if len(terms) < 2:
            return None
        if not (total_cue or how & {'中心詞', '知識庫', '類別詞'}):
            return None
        if subj is None and self.query:
            qn = self.query_key()[0]
            named = {o for o in owners if o and o in self.names}
            if qn and named - qn:
                return None
        out = terms[0]
        for t in terms[1:]:
            out = ['add', out, t]
        self.notes.append(f"B12 類別加總：{U} ＝ {len(terms)} 項（{'、'.join(sorted(how))}）")
        return out

    def b12_rest(self, subj, unit, start=False):
        Q = word(unit)
        subj = word(subj) if subj not in NONE and subj != '？' else None
        ws = (Q or '').split()
        if len(ws) < 2 or any((k[1] == Q for k in self.ledger)):
            return None
        mod, W = (ws[0], ' '.join(ws[1:]))
        wholes = [k for k in self.ledger if k[1] == W and (subj is None or k[0] == subj)]
        if len(wholes) != 1:
            return None
        o = wholes[0][0]
        parts = [k for k in self.ledger if k[0] == o and k[1] and (k[1] != W) and k[1].endswith(' ' + W)]
        qtext = (self.query[1].get('原文') or '' if self.query else '').lower()
        if not parts or not re.search(f'\\b{re.escape(mod)}', qtext):
            return None
        at = (lambda k: self.ledger[k][0]) if start else lambda k: self.ledger[k][-1]
        out = at(wholes[0])
        for k in parts:
            out = ['sub', out, at(k)]
        self.notes.append(f"B12 其餘：{Q} ＝ {W} − {'、'.join((k[1] for k in parts))}")
        return out

    def b12_changed_haves(self, who):
        out = []
        for n, it, key, s, owner in self.have_q:
            vs = self.ledger.get(key, [])
            if len(vs) > 1 and (who is None or owner == who) and (not any((x[1] == it and x[3] == owner for x in out))):
                out.append((vs[-1], it, s, owner))
        for it, key, s, owner in self.b12_expr_have:
            vs = self.ledger.get(key, [])
            if vs and (who is None or owner == who) and (not any((x[1] == it and x[3] == owner for x in out))):
                out.append((vs[-1], it, s, owner))
        return out

    def _b13_src_ok(self, s, who, val, den=None):
        src = s.get('原文') or ''
        if who not in names_in(src) and (not re.search(f'\\b{re.escape(who)}\\b', src.lower())):
            return False
        if val is None:
            return True
        low = src.lower()
        others = [w for w in names_in(src) if w != who]
        m = re.search(f'\\b{re.escape(who)}\\b', low)
        seg = src
        if others and m:
            nxt = [x.start() for w in others for x in re.finditer(f'\\b{re.escape(w)}\\b', low) if x.start() > m.start()]
            seg = src[m.start():min(nxt) if nxt else len(src)]
        if val not in allowed_numbers(seg):
            return False
        return den is None or _b13_wage_at(seg, val, den)

    def b13_equal_pay(self, unit):
        if not unit or not self.query:
            return None
        qtext = self.query[1].get('原文') or ''
        meq = B13_EQUAL_RE.search(qtext)
        if not meq:
            return None
        pays = [i for i, r in enumerate(self.rates) if r[1] is not None and r[0] and _rel_unit(r[0], 'dollar') and r[2] and _measure_unit(r[2]) and (not _rel_unit(r[2], 'dollar'))]
        if len(pays) < 2 or not any((same_unit(self.rates[i][2], unit) for i in pays)):
            return None
        owners = [self.rates[i][3] for i in pays]
        if len(pays) != 2 or len(set(owners)) != 2 or any((o in (None, '*') or o not in self.names for o in owners)):
            raise Refuse('等收入綁定不符', f'時薪要剛好兩句、各綁原文具名的一人：{owners}')
        for i in pays:
            if not isinstance(self.rates[i][1], Fraction) or not self._b13_src_ok(self.rate_src[i], self.rates[i][3], self.rates[i][1], den=self.rates[i][2]):
                raise Refuse('等收入綁定不符', f'{self.rates[i][3]} 的時薪 {self.rates[i][1]} 不在點名他的那句原文寫成工資（幣值＋每{self.rates[i][2]}）')
        qn, xsub, _ = self.query_key()
        qn = set(qn) | names_in(qtext) & set(owners)
        if xsub not in owners or set(owners) - qn:
            raise Refuse('等收入綁定不符', f'問句要點名兩人、主詞是目標人：問 {sorted(qn)}，主詞 {xsub}')
        tgt = pays[owners.index(xsub)]
        srcr = pays[1 - owners.index(xsub)]
        A, B = (self.rates[srcr][3], xsub)
        if not same_unit(self.rates[tgt][2], unit):
            raise Refuse('等收入綁定不符', f'目標人時薪分母 {self.rates[tgt][2]} ≠ 所求 {unit}')
        k = _b13_factor(qtext[:meq.start()])
        if k is None or k <= 0:
            raise Refuse('等收入比較不唯一', f'問句的比較不是等額或明確倍數：{qtext}')
        den_alt = _B13_DEN_ALT.get(word(self.rates[srcr][2]) or '', re.escape(word(self.rates[srcr][2]) or '') + 's?')
        mref = re.search(f'\\b(?:for|in|over)\\s+{_NUMTOK}\\s+(?:{den_alt})\\b', qtext[meq.start():], re.I)
        if any((q[3] == B and q[1] and same_unit(q[1], unit) for q in self.quantities)):
            raise Refuse('等收入綁定不符', f'目標人 {B} 不能已有工時')
        same = [q for q in self.quantities if q[3] == A and q[0] is not None and q[1] and same_unit(q[1], self.rates[srcr][2])]
        if mref and (len(same) != 1 or same[0][0] == num(mref.group(1).replace(',', ''))):
            mref = None
        if mref:
            ref = num(mref.group(1).replace(',', ''))
            self.b13_free_literals = [q[0] for q in self.quantities if q[3] == A and q[0] is not None and (q[0] != ref) and q[1] and same_unit(q[1], self.rates[srcr][2])]
            hours = ref
        else:
            durs = [k2 for k2, q in enumerate(self.quantities) if q[3] == A and q[0] is not None and q[1] and same_unit(q[1], self.rates[srcr][2])]
            if len(durs) != 1:
                raise Refuse('等收入綁定不符', f'來源人 {A} 要剛好一段工時、目標人 {B} 不能已有工時')
            d = durs[0]
            if not self._b13_src_ok(self.qty_src[d], A, self.quantities[d][0]):
                raise Refuse('等收入綁定不符', f'{A} 的工時 {self.quantities[d][0]} 不在點名他的那句原文')
            hours = self.quantities[d][0]
        earn = ['mul', hours, self.rates[srcr][1]]
        if k != 1:
            earn = ['mul', earn, k]
        self.notes.append(f'B13 等收入反求工時：{A} 工時×{A} 時薪' + (f'×{_fmt(k)}' if k != 1 else '') + f' ÷ {B} 時薪' + ('（參考工時照問句）' if mref else ''))
        return ['div', earn, self.rates[tgt][1]]

    def b13_multiplicity_guard(self, X, srcs):
        for sr in srcs:
            if not isinstance(sr, dict):
                continue
            c, p = (sr.get('概念'), sr.get('參數', []))
            num_item, den = (p[1], p[3]) if c == '速率' and len(p) > 3 else (p[1], p[0]) if c == '分配' and len(p) > 2 else (None, None)
            if num_item is None or not isinstance(num_item, str) or (not same_unit(word(num_item), X)) or (not isinstance(den, str)) or (den in NONE) or _measure_unit(word(den)):
                continue
            if not MULT_CUE_RE.search(self.problem_text.lower()):
                raise Refuse('每人份數未綁定', f'gift_multiplicity_unbound：每 {den} 幾份 {X} 原文沒說（只靠補的預設）')

    def b13_budget_split(self, unit, who):
        self._b13_budget_fail = None
        U = word(unit)
        if not U or not _rel_unit(U, 'dollar') or (not self.query):
            return None
        qtext = (self.query[1].get('原文') or '').lower()
        if not B13_EACH_RE.search(qtext):
            return None
        money = [k for k in self.ledger if k[1] == U]
        prices = [i for i, r in enumerate(self.rates) if r[1] is not None and (r[0] is None or r[0] == U) and r[2] and (not _measure_unit(r[2])) and (self.rate_src[i].get('概念') == '單價')]
        if len(money) != 1 or not prices:
            return None
        fail = lambda why: setattr(self, '_b13_budget_fail', why)
        body = self.problem_text.lower()
        if not B13_SPLIT_RE.search(body) or B13_SPLIT_NOT_RE.search(body):
            raise Refuse('均分未實現', f'原文沒有完整均分（split／share／divide／give each…）：{self.problem_text[:160]}')
        S = money[0][0]
        if len(self.ledger[money[0]]) != 1 or S not in self.names or (who is not None and who != S):
            return fail(f'預算要是原文具名主體 {S} 一筆沒動過的錢')
        dens = {self.rates[i][2] for i in range(len(self.rates)) if self.rates[i][2]}
        cands = []
        for it, key, s, owner in self.b12_expr_have:
            p = s.get('參數', [])
            v = p[2] if len(p) > 2 else None
            if owner == S and isinstance(v, dict) and (v.get('概念') == '個數') and (it not in dens):
                ms = v['參數'][0] if v.get('參數') and isinstance(v['參數'][0], list) else []
                if ms and all((re.search(f'\\b{re.escape(str(m).lower())}', qtext) for m in ms)):
                    cands.append(key)
        for n, it, key, s, owner in self.have_q:
            if owner == S and key != money[0] and (it not in dens) and _is_people(it) or (owner == S and key != money[0] and (it not in dens) and re.search(f'\\b{re.escape(it)}', qtext)):
                if n in allowed_numbers(s.get('原文') or '') and len(self.ledger.get(key, [])) == 1:
                    cands.append(key)
        cands = list(dict.fromkeys(cands))
        if len(cands) != 1:
            return fail(f'均分對象要剛好一群、在原文列出或可數、問句點名：{[k[1] for k in cands]}')
        G = cands[0]
        spend = None
        for i in prices:
            X = self.rates[i][2]
            e, srcs, subs = self.chain_for(X, S)
            if e is None or any((sr is not None and sr.get('參數', [None, None])[1:2] == [G[1]] for sr in srcs)):
                return fail(f'買的 {X} 份數接不上（或用到均分對象 {G[1]}）')
            if any((x not in (None, S) for x in subs)):
                return fail(f'買的 {X} 份數用到別人的帳：{subs}')
            self.b13_multiplicity_guard(X, srcs)
            why = _b13_purchase(self.problem_text, X)
            if why == '找不到':
                return fail(f'買的 {X} 原文找不到')
            if why:
                raise Refuse('購買未實現', why)
            t = ['mul', e, self.rate_value(i)]
            spend = t if spend is None else ['add', spend, t]
        self.notes.append(f'B13 預算扣支出再均分：{S} 的錢 − 支出，÷ {G[1]}')
        self._b13_cents = True
        return ['div', ['sub', self.ledger[money[0]][0], spend], self.ledger[G][-1]]

    def rate_ref(self, a):
        who = None if a[0] in NONE or a[0] == '？' else word(a[0])
        hits = [i for i, r in enumerate(self.rates) if same_unit(r[0], a[1]) and same_unit(r[2], a[3]) and (who is None or r[3] == who) and (r[1] is not None)]
        if len(hits) > 1 and _RULE_FORCE.get('B17-速率指代唯一化', B17_預設):
            hits = [i for i in hits if i not in self._rstack] or hits
            if len(hits) > 1 and (not self._rstack) and (self._b17_refs.get(_b17_key(a), 0) < 2):
                for j in hits:
                    try:
                        self.rate_value(j)
                    except Refuse:
                        pass
                hs = set(hits)
                der = [i for i in hits if isinstance(self.rates[i][1], _E) and _b17_derived(self.rates[i][1], hs - {i})]
                if len(der) == 1:
                    self.notes.append(f'B17 速率指代：{a[1]}/{a[3]} 取推導出的那句（第 {der[0]} 條）')
                    hits = der
        if len(hits) != 1:
            raise Refuse('指代不唯一' if hits else '指代找不到', f'速率 {a[0]}/{a[1]}/{a[3]} 對到 {len(hits)} 句')
        i = hits[0]
        self._cover.add(i)
        e = self.rate_value(i)
        if isinstance(self.rates[i][1], _E):
            self._cover |= self.rates[i][1].covers
        return e

    def rate_value(self, i):
        nu, rv, den, who = self.rates[i]
        if isinstance(rv, _Raw):
            if i in self._rstack:
                raise Refuse('指代循環', f'速率 {nu}/{den}')
            saved, self._cover, stack = (self._cover, set(), self._rstack)
            self._rstack = stack + (i,)
            try:
                e = self.expr(rv.p, None, rv.s)
            finally:
                cov, self._cover, self._rstack = (self._cover, saved, stack)
            self.rates[i] = (nu, _E(e, cov), den, who)
            return e
        if isinstance(rv, _E):
            return rv.e
        return str(rv)

    def materialize_rates(self):
        for i in range(len(self.rates)):
            if isinstance(self.rates[i][1], _Raw):
                try:
                    self.rate_value(i)
                except Refuse as e:
                    nu, _, den, who = self.rates[i]
                    self.rates[i] = (nu, None, den, who)
                    self.notes.append(f'速率指代展開不了：{e}')

    def c_遺失(self, a, s):
        subj, item, val = (a[0], a[1], a[2] if len(a) > 2 else '？')
        if item in NONE or word(item) in GENERIC_ITEM:
            if val not in NONE and val != '？':
                raise Refuse('遺失物不明', '有量卻沒寫物')
            keys = [k for k in self.ledger if k[0] == word(subj)]
            if not keys:
                raise Refuse('遺失找不到量', str(subj))
            for k in keys:
                self.bump(k)
                self.lost_keys.add(k)
            return
        key = self.find(subj, item)
        before = self.ledger[key][-1]
        after = self.bump(key)
        self.lost_keys.add(key)
        if val not in NONE and val != '？':
            self.eq(after, ['sub', before, self.expr(val, item, s)], s)

    def lost_amount(self, a):
        subj = None if a[0] in NONE or a[0] == '？' else word(a[0])
        item = a[1] if len(a) > 1 else None
        keys = [k for k in self.ledger if k in self.lost_keys and (subj is None or k[0] == subj) and (item in NONE or word(item) in GENERIC_ITEM or same_unit(k[1], item))]
        if not keys and 補缺開('補缺_遺失累計_開'):
            if subj is not None and item not in NONE and (word(item) not in GENERIC_ITEM):
                keys = [k for k in self.ledger if k in self.dec_keys and k not in self.inc_keys and (k[0] == subj) and same_unit(k[1], item)]
                if keys:
                    self.notes.append(f'補缺_遺失累計：{subj}/{item} 的減少量＝起－終')
        if not keys:
            raise Refuse('遺失找不到量', f'{subj}/{item}')
        if subj is None and len({k[0] for k in keys}) > 1:
            raise Refuse('指代不唯一', f'遺失的主體 {sorted({k[0] for k in keys})}')
        out = None
        for k in keys:
            self.lost_pairs.append((self.ledger[k][0], self.ledger[k][-1], k))
            t = ['sub', self.ledger[k][0], self.ledger[k][-1]]
            out = t if out is None else ['add', out, t]
        return out

    def c_意外動作(self, a, s):
        self.chance_def.setdefault(word(a[1]), []).append((word(a[0]), a[2], s))

    def c_分支(self, a, s):
        pre, res, p = (word(a[0]), word(a[1]), a[2])
        other = a[3] if len(a) > 3 and a[3] not in NONE else None
        if isinstance(p, str) and p.strip().lower() in OTHERWISE:
            p = ('否則', None)
        self.chance_def.setdefault(res, []).append((pre, p, s))
        if other is not None:
            self.chance_def.setdefault(word(other), []).append((pre, ('否則', res), s))

    def chance(self, a, src):
        ev = word(a[0])
        if ev not in self.chance_def:
            raise Refuse('機率找不到事件', str(a[0]))
        out, cur, seen = (None, ev, set())
        while cur in self.chance_def:
            if cur in seen:
                raise Refuse('指代循環', f'機率 {cur}')
            seen.add(cur)
            defs = self.chance_def[cur]
            if len(defs) != 1:
                raise Refuse('機率不唯一', f'{cur} 有 {len(defs)} 句')
            pre, p, s = defs[0]
            f = self.prob_expr(cur, pre, p, s)
            out = f if out is None else ['mul', out, f]
            cur = pre
        st = self.steppings.get(cur, [])
        if len(st) > 1:
            raise Refuse('機率不唯一', f'{cur} 有 {len(st)} 句門檻速率')
        if len(st) == 1:
            out = ['mul', out, self.stepping_value(*st[0])]
        style = a[1] if len(a) > 1 and a[1] not in NONE and (a[1] != '數') else None
        qtext = self.query[1].get('原文') or '' if self.query else ''
        if style and str(style).lower() in ('percent', '百分比', '%') or (style is None and PERCENT_Q.search(qtext)):
            out = ['mul', out, '100']
        return out

    def prob_expr(self, ev, pre, p, s):
        if isinstance(p, tuple):
            sib = [(k, d) for k, ds in self.chance_def.items() for d in ds if k != ev and d[0] == pre and (not isinstance(d[1], tuple))]
            if not sib:
                raise Refuse('否則沒有對照', f'{ev}（前事件 {pre}）')
            rest = None
            for k, d in sib:
                e = self.prob_expr(k, pre, d[1], d[2])
                rest = e if rest is None else ['add', rest, e]
            return ['sub', '1', rest]
        if p in NONE or p == '？':
            st = self.steppings.get(ev, [])
            if len(st) != 1:
                raise Refuse('機率缺值', f'{ev}：沒有唯一的門檻速率')
            return self.stepping_value(*st[0])
        return self.expr(p, None, s)

    def c_門檻速率(self, a, s):
        self.steppings.setdefault(word(a[0]), []).append((a, s))

    def stepping_value(self, a, s):
        per, step, thr, way, inp = (a[1], a[2], a[3], a[4], a[5])
        base = a[6] if len(a) > 6 and a[6] not in NONE else None
        x = self.stepping_input(inp, s)
        try:
            xv, tv, sv = (_eval(x), _eval(self.expr(thr, None, s)), _eval(self.expr(step, None, s)))
        except Refuse:
            raise Refuse('門檻速率缺值', '輸入、門檻、步長要是已知數')
        w = str(way).strip().lower()
        if w in ('below', '低於', 'under', 'drop', 'drops', 'less'):
            diff = ['sub', self.expr(thr, None, s), x]
            d = tv - xv
        elif w in ('above', '高於', 'over', 'more', 'rise', 'rises'):
            diff = ['sub', x, self.expr(thr, None, s)]
            d = xv - tv
        else:
            raise Refuse('門檻速率方向不明', str(way))
        if base is None:
            self.defaults.append(f'{a[0]} 在門檻 {thr} 時的基準量＝0')
            be = None
        else:
            be = self.expr(base, None, s)
        if d <= 0:
            return be if be is not None else '0'
        if sv == 0 or d % sv != 0:
            raise Refuse('門檻速率不整除', f'差 {d} ÷ 步長 {sv}')
        inc = ['mul', ['div', diff, self.expr(step, None, s)], self.expr(per, None, s)]
        return inc if be is None else ['add', be, inc]

    def stepping_input(self, inp, s):
        if isinstance(inp, dict) or num(inp) is not None:
            return self.expr(inp, None, s)
        nm = word(inp)
        qs = [q for q in self.quantities if q[0] is not None and (same_unit(q[1], nm) or (isinstance(q[2], str) and word(q[2]) == nm))]
        hv = [h for h in self.have_q if same_unit(h[1], nm) and len(self.ledger.get(h[2], [])) == 1]
        if len(qs) + len(hv) != 1:
            raise Refuse('門檻速率缺值', f'輸入 {inp} 對到 {len(qs) + len(hv)} 個量')
        return str(qs[0][0] if qs else hv[0][0])

    def c_預設值(self, a, s):
        inner, why = (a[0], a[1] if len(a) > 1 else '—')
        bad = [x for x in literal_values(inner) if not isinstance(x, tuple) and x not in (0, 1)]
        kb = _kb_default(inner, self.problem_text) if bad else None
        if bad and (not kb):
            raise Refuse('預設值只收 0／1', f'{bad[0]}（知識庫沒有這個預設值）')
        self.defaults.append((str(why) if why not in NONE else _one_line(inner)) + (f'（知識庫：{kb}）' if kb else ''))
        if isinstance(inner, dict):
            if kb or provenance_check(dict(inner, 原文=s.get('原文'), 出處=s.get('出處')), self.problem_allow):
                self.add(dict(inner, 原文=None, 句號=s.get('句號'), 出處='無'))
            else:
                self.add(dict(inner, **{k: s.get(k) for k in ('原文', '句號', '出處')}))

    def c_事件分層(self, a, s):
        self.notes.append(f'事件分層：{a[0]} {a[1]}')

    def live_haves(self):
        return [(n, it, s, who) for n, it, key, s, who in self.have_q if len(self.ledger.get(key, [])) == 1]

    def chain_for(self, unit, who, extra=(), *, exclude_rates=()):
        self.materialize_rates()
        qs = list(self.quantities) + [x[0] for x in extra]
        qsrc = list(self.qty_src) + [x[1] for x in extra]
        haves = self.live_haves()
        known = self.known_names()
        for w in [who, None] if who is not None else [None]:
            trace = []
            e = _unit_chain(qs, self.rates, unit, trace, who=w, known=known, qsrc=qsrc, haves=haves, exclude_rates=exclude_rates)
            if e is None:
                continue
            pick = {'r': lambda i: (self.rate_src[i], self.rates[i][3]), 'q': lambda i: (qsrc[i], qs[i][3]), 'h': lambda i: (haves[i][2], haves[i][3])}
            srcs = [pick[k](i)[0] for k, i in trace]
            subs = [pick[k](i)[1] for k, i in trace]
            subs = [None if x == '*' or (k == 'q' and qsrc[i].get('概念') == '數量' and (x not in known)) else x for (k, i), x in zip(trace, subs)]
            return (e, srcs, subs)
        return (None, [], [])

    def revenue(self, subj, period, s):
        who = None if subj in NONE or subj == '？' else word(subj)
        sells = list(self.sells)
        if not sells:
            if self.bought:
                raise Refuse('概念未支援', '營收：題中有購買，單價分不出是賣價還是成本（請寫 賣出／成本）')
            if any((v is None for v in self.price_given.values())):
                raise Refuse('營收缺賣出', '同一物有兩個單價')
            sells = [{'主體': None, '物': it, '數量': None, '單價': self.price[it], 's': src} for it, src in self.price_given.items()]
        if not sells:
            raise Refuse('營收缺賣出', '沒有賣出句，也沒有單價句')
        sellers = {x['主體'] for x in sells if x['主體']}
        mine = [x for x in sells if who is None or x['主體'] in (None, who)]
        if who is not None and (not mine):
            raise Refuse('所求主體不符', f'問 {who}，賣出的是 {sorted(sellers)}')
        if who is None and len(sellers) > 1:
            raise Refuse('所求主體不明', f'賣方有 {sorted(sellers)}')
        extra = []
        if isinstance(period, dict) and period.get('概念') in ('數量', '時段'):
            p = period['參數']
            extra = [((num(p[0]), word(p[1]), p[2] if len(p) > 2 else None, None), dict(s, 概念='數量'))] if period['概念'] == '數量' else [((num(p[2]), word(p[3]), p[1], word(p[0])), dict(s, 概念='時段'))]
        total = None
        for x in mine:
            if x['單價'] is None:
                raise Refuse('營收缺單價', f"{x['物']}")
            ce = x['數量']
            if ce is None:
                e, srcs, subs = self.chain_for(x['物'], who or x['主體'], extra)
                if e is None:
                    raise Refuse('營收缺數量', f"{x['物']} 賣出幾個：沒有數量，也接不上速率鏈")
                bound = who or x['主體']
                if bound and any((u not in (None, bound) for u in subs)):
                    raise Refuse('所求主體與已綁定主體不符', f'賣方 {bound}，數量鏈用到 {sorted({u for u in subs if u})}')
                self.check_owner(srcs + ([x['s']] if x['s'].get('概念') == '賣出' else []), subs + [x['主體']])
                ce = e
            term = ['mul', ce, x['單價']]
            total = term if total is None else ['add', total, term]
        return total

    def cost_total(self, subj):
        who = None if subj in NONE or subj == '？' else word(subj)
        terms = [c['金額'] for c in self.costs if who is None or c['主體'] in (None, who)]
        terms += [self.ledger[k][-1] for k in self.ledger if k[1] == '花費' and (who is None or k[0] == who) and (len(self.ledger[k]) > 1)]
        if not terms:
            raise Refuse('利潤缺成本', f"{who or '—'}：沒有成本句、也沒有購買")
        out = terms[0]
        for t in terms[1:]:
            out = ['add', out, t]
        return out

    def c_目標(self, a, s):
        key = (word(a[0]), word(a[1]))
        v = self.var(f'{key[0]}/{key[1]}@目標{len(self.goal.get(key, [])) + 1}')
        self.goal.setdefault(key, []).append(v)
        self.eq(v, self.expr(a[2], None, s), s)
        if num(a[2]) is not None:
            self.goals_raw.append((key[1], num(a[2]), key[0], s))

    def c_進度(self, a, s):
        key = (word(a[0]), word(a[1]))
        self.progress.setdefault(key, []).append(self.expr(a[2], None, s))

    def c_方程(self, a, s):
        self.eq(self.expr(a[0], None, s), self.expr(a[1], None, s), s)

    def c_年齡(self, a, s):
        t = a[1] if len(a) > 1 else None
        text = s.get('原文') or ''
        why = None
        if not isinstance(t, str) or num(t) is None or t.strip()[:1] in '+-−＋' or (num(t) <= 0):
            why = '年齡事實沒有寫歲數（±t 是時間位移）'
        elif text and s.get('出處') != '無' and (num(t) not in allowed_numbers(text)):
            why = f'數字無出處：{t}'
        elif AGE_SHIFT_RE.search(text):
            why = '年齡時點不明（原文有時間位移詞）'
        if why:
            self.unread.append({'原文': text or None, '理由': why, '提及': [word(a[0])] if isinstance(a[0], str) else []})
            self.unread_src.append((s, '結構'))
            return
        self.c_擁有([a[0], 'year', t], s)

    def age_shift_guard(self, a, s):
        item = word(a[2]) if len(a) > 2 and isinstance(a[2], str) else None
        if item not in AGE_ITEMS | {'year'} or not AGE_SHIFT_RE.search(s.get('原文') or ''):
            return
        if any((isinstance(x, dict) for x in a[:2])):
            return
        raise Refuse('年齡時點不明', f"原文有時間位移詞、卡上沒寫位移：{s.get('原文')}")

    def c_速率(self, a, s):
        v = num(a[2])
        if v is None and isinstance(a[2], dict):
            v = _Raw(a[2], s)
        self.rates.append((word(a[1]), v, word(a[3]), word(a[0])))
        self.rate_src.append(s)

    def c_面積(self, a, s):
        region, sides, unit = (a[0], a[1], a[2])
        if not isinstance(sides, list) or len(sides) != 2:
            raise Refuse('面積只收長方形兩邊', str(sides))
        src = s.get('原文')
        if src and s.get('出處') != '無' and any((isinstance(x, str) and num(x) == 1 for x in sides)) and (not re.search('(?<![\\d.])1(?![\\d.])|\\bone\\b', src.lower())):
            raise Refuse('面積邊無出處', f'{sides}：{src}')
        key = self.find(region, unit)
        self.initial.add(key)
        self.areas.add(key)
        self.eq(self.ledger[key][0], ['mul', self.expr(sides[0]), self.expr(sides[1])], s)

    def c_時段(self, a, s):
        self.quantities.append((num(a[2]), word(a[3]), a[1], word(a[0])))
        self.qty_src.append(s)
        self.durations.append({'主體': word(a[0]), '活動': word(a[1]), '長度': a[2], '單位': word(a[3]) if len(a) > 3 else None, 's': s})

    def c_往返(self, a, s):
        text = (s.get('原文') or '').lower()
        if not ROUNDTRIP_RE.search(text):
            raise Refuse('往返無出處', f"原文沒有來回（to and from／back and forth／round trip）：{s.get('原文')}")
        who, act = (word(a[0]) if a[0] not in NONE else None, word(a[1]) if a[1] not in NONE else None)
        hits = [d for d in self.durations if (who is None or d['主體'] in (who, None)) and d['活動'] == act]
        if len(hits) != 1:
            raise Refuse('指代不唯一' if hits else '指代找不到', f'往返的去程 {who}/{act} 對到 {len(hits)} 句時段')
        d = hits[0]
        go = self.duration_var(d)
        back = self.var(f"{who or '—'}/{act}@回程")
        self.eq(back, go, s)
        n = self.expr(a[2], None, s) if len(a) > 2 and a[2] not in NONE and (a[2] != '？') else None
        if n is None:
            raise Refuse('缺值', f'往返次數 {who}/{act}')
        self.roundtrips.append({'主體': who, '單位': d['單位'], '總': ['mul', n, ['add', go, back]], 's': s})
        self.notes.append(f'往返：{act} 去程＋回程（回程＝去程，距離相等）×{a[2]}')

    def roundtrip_total(self, unit, who):
        rts = [r for r in self.roundtrips if who is None or r['主體'] in (who, None)]
        if not rts or not unit or (not all((r['單位'] and same_unit(r['單位'], unit) for r in rts))):
            return None
        out = rts[0]['總']
        for r in rts[1:]:
            out = ['add', out, r['總']]
        self.notes.append('往返加總')
        return out

    def c_條件(self, a, s):
        cond, then = (a[0] if a else None, a[1] if len(a) > 1 else None)
        conds = cond if isinstance(cond, list) else [cond]
        if isinstance(then, dict) and then.get('概念') in HYP_EQ_THEN and conds and all((isinstance(c, dict) and c.get('概念') in HYP_EQ_EVENTS for c in conds)):
            self.hyp_equation(conds, then, s)
            return
        if not isinstance(then, dict) or then.get('概念') != '問題' or (not then.get('參數')) or (not all((isinstance(c, dict) for c in conds))):
            self.unread.append({'原文': s.get('原文'), '理由': '條件的則不是問題', '提及': []})
            self.unread_src.append((s, '結構'))
            return
        bad = [c.get('概念') for c in conds if c.get('概念') not in HYP_OK]
        if bad:
            raise Refuse('概念未支援', f'條件裡的 {bad[0]}')
        if self.hyp is not None:
            raise Refuse('條件句不只一個')
        self.hyp = (conds, s)
        self.c_問題(then['參數'], s)
    HYP_EQ_STATE = ('ledger', 'quantities', 'qty_src', 'rates', 'rate_src', 'goals_raw', 'progress', 'initial', 'event_at', 'have_q', 'b12_expr_have', 'final_obs', 'time_tags', 'base')

    def hyp_equation(self, conds, then, s):
        text = s.get('原文') or ''
        meta = {k: s.get(k) for k in ('原文', '句號', '出處')}
        if text and s.get('出處') != '無':
            clause = cond_clause_eq(text)
            for c in conds:
                why = hyp_source_check(c, clause)
                if why:
                    raise Refuse('假設事件出處不符', f'{why}：{text}')
        keep = {n: getattr(self, n, None) for n in self.HYP_EQ_STATE}
        self.ledger = OrderedDict(((k, list(v)) for k, v in self.ledger.items()))
        for n in ('quantities', 'qty_src', 'rates', 'rate_src', 'goals_raw', 'have_q', 'b12_expr_have', 'final_obs'):
            setattr(self, n, list(keep[n]))
        self.progress = {k: list(v) for k, v in keep['progress'].items()}
        self.event_at = {k: list(v) for k, v in keep['event_at'].items()}
        self.initial, self.time_tags = (set(keep['initial']), OrderedDict(keep['time_tags']))
        nu, nq = (len(self.unread), len(self.eqs))
        try:
            before = {k: v[-1] for k, v in self.ledger.items()}
            for c in conds:
                self.add(dict(c, **meta))
                if len(self.unread) > nu:
                    raise Refuse('假設事件出處不符', f"假設事件被守門拿掉（{self.unread[-1].get('理由')}）：{text}")
            touched = {k for k, v in self.ledger.items() if before.get(k) != v[-1]}
            owners = _then_owners(then, set())
            if not touched or not {k[0] for k in touched} & owners:
                del self.eqs[nq:]
                self.unread.append({'原文': text or None, '理由': '條件規則（假設事件沒改到則的量）', '提及': sorted(owners)})
                self.unread_src.append((s, '結構'))
                return
            rel = dict(then, **meta)
            ta = then.get('參數', [])
            if then['概念'] == '擁有':
                if len(ta) < 3 or ta[2] in NONE or ta[2] == '？':
                    raise Refuse('假設結果缺值', text)
                self.eq(self.target(ta[0], ta[1]), self.expr(ta[2], ta[1], rel), rel)
            else:
                getattr(self, 'c_' + then['概念'])(ta, rel)
            for k, vs in self.ledger.items():
                if k not in keep['ledger']:
                    keep['ledger'][k] = [vs[0]]
            hyp_vs = {k: [v for v in vs if v not in set(keep['ledger'].get(k, []))] for k, vs in self.ledger.items()}
            self.hyp_eq_books += [(k, vs) for k, vs in hyp_vs.items() if vs]
            self.notes.append(f"假設轉等式：套用 {len(conds)} 個假設事件，則＝{then['概念']}（現實帳不動）")
        finally:
            for n, v in keep.items():
                setattr(self, n, v)

    def enter_hyp(self):
        if self.hyp is None:
            return
        conds, s = self.hyp
        self.real = (self.ledger, list(self.quantities), list(self.qty_src), list(self.rates), list(self.rate_src), list(self.goals_raw), {k: list(v) for k, v in self.progress.items()}, set(self.initial))
        self.ledger = OrderedDict(((k, list(v)) for k, v in self.ledger.items()))
        meta = {k: s.get(k) for k in ('原文', '句號', '出處')}
        clause = cond_clause(s.get('原文') or '')
        for c in conds:
            why = hyp_source_check(c, clause) if s.get('原文') and s.get('出處') != '無' else None
            if why:
                raise Refuse('假設事件出處不符', f"{why}：{s.get('原文')}")
            self.add(dict(c, **meta))
        self.notes.append(f'假設帳：套用 {len(conds)} 個假設事件')

    def leave_hyp(self):
        if self.hyp is None or self.real is None:
            return
        self.hyp_ledger = self.ledger
        self.ledger, self.quantities, self.qty_src, self.rates, self.rate_src, self.goals_raw, self.progress, self.initial = self.real
        self.real = None

    def c_換算(self, a, s):
        self.notes.append('換算句')

    def c_未讀(self, a, s):
        self.unread.append({'原文': a[0] if a else None, '理由': a[1] if len(a) > 1 else None, '提及': a[2] if len(a) > 2 else []})
        if s.get('守門提及'):
            self.unread[-1]['守門提及'] = list(s['守門提及'])
        self.unread_src.append((s, '結構'))

    def c_定義(self, a, s):
        pass

    def c_輸出格式(self, a, s):
        if a and a[0] not in NONE:
            self.query_unit = self.query_unit or word(a[0])

    def check_owner(self, srcs, subs):
        qn, xsub, qacts = self.query_key()
        used = {word(x) for x in subs if x not in NONE and x is not None}
        if qn and used and (not qn <= used):
            raise Refuse('所求主體與已綁定主體不符', f'問 {sorted(qn)}，已綁定 {sorted(used)}')
        for src in srcs:
            used |= names_in(src.get('原文') or '')
            if src.get('概念') in ('每組', '分配', '單價', '題內單位', '均分'):
                continue
            for p in src.get('參數', [])[:1]:
                if isinstance(p, str) and p not in NONE and (num(p) is None) and (not p.startswith('？')):
                    used.add(word(p))
        acts = [ing_words(src.get('原文') or '') | ({word(src['參數'][1])} if src['概念'] == '時段' and src['參數'][1] not in NONE else set()) for src in srcs]
        acts = [a for a in acts if a]
        if len(acts) > 1 and (not set.intersection(*acts)):
            raise Refuse('活動不一致', f'算式用到的句子活動 {[sorted(a) for a in acts]}')
        if qacts and acts and (not all((qacts & a for a in acts))):
            raise Refuse('活動不符', f'問 {sorted(qacts)}，算式用到 {[sorted(a) for a in acts]}')
        if qn:
            if not qn <= used:
                raise Refuse('所求主體不符', f'問 {sorted(qn)}，算式用到 {sorted(used)}')
            return
        if xsub and used and (xsub not in used):
            raise Refuse('所求主體不明', f'問句主詞 {xsub} 證明不了就是 {sorted(used)}')
        allnames = set(self.names) | used
        if len(allnames) > 1:
            raise Refuse('所求主體不明', f'問句沒寫主體，題中有 {sorted(allnames)}')

    def query_key(self):
        q, s = self.query
        desc = q['參數'][2] if isinstance(q, dict) and q['概念'] == '數量' and (len(q['參數']) > 2) else ''
        desc = desc if isinstance(desc, str) and desc not in NONE else ''
        text = s.get('原文') or ''
        m = re.search('\\b(how many|how much|what|who|which)\\b', text, re.I)
        main = text[m.start():] if m else text
        if not m:
            mi = IMPERATIVE_Q.search(text)
            if mi:
                main = text[mi.end():]
        qn = names_in(f'{desc} {main}')
        pool = set().union(*([v for k, v in self.name_by_n.items() if k != s.get('句號')] or [set()]))
        fixed = set()
        for n in qn:
            c = [p for p in pool if n not in pool and n and p and (len(n) >= 5) and (p[0] == n[0]) and _edit1(n, p)]
            if len(c) == 1:
                self.notes.append(f'所求人名 {n} 對回前文 {c[0]}')
                n = c[0]
            fixed.add(n)
        qn = fixed
        xsub = None
        m2 = re.search("\\b(?:did|does|do|will|would|can|could|is|was|has|have|had|should|must|are|were)\\s+(?:the\\s+|a\\s+|an\\s+)?([A-Za-z][A-Za-z'\\-]*)", main)
        if m2:
            w = word(m2.group(1))
            if w and w not in PRONOUN and (w.lower() not in NAME_STOP):
                xsub = w
        return (qn, xsub, ing_words(f'{desc} {main}'))

    def c_問題(self, a, s):
        q = a[0] if a else None
        generic = isinstance(q, dict) and q['概念'] == '數量'
        if generic:
            self.query_unit = self.query_unit or word(q['參數'][1] if len(q['參數']) > 1 else None)
            if self.query is not None:
                return
        elif self.query is not None and (not self.query_generic):
            raise Refuse('問題句不只一個')
        self.query, self.query_generic = ((q, s), generic)

    def query_expr(self):
        if self.query is None:
            raise Refuse('沒有問題句')
        q, s = self.query
        if isinstance(q, dict):
            c, a = (q['概念'], q.get('參數', []))
            if c in ('加', '減'):
                _b12_unit_guard(q)
            if c == '擁有':
                subj = None if a[0] in NONE or a[0] == '？' else a[0]
                t = a[3] if len(a) > 3 else '現在'
                try:
                    key = self.find(subj, None if a[1] in NONE else a[1], create=False)
                except Refuse as e:
                    if e.reason != '找不到量' or a[1] in NONE:
                        raise
                    st = t in ('起', 'start')
                    got = self.b12_total(subj, a[1], st) or self.b12_rest(subj, a[1], st) or self.b14_inverse_rate(subj, a[1], st) or self.b16_ask_chain(subj, a[1], st)
                    if got is None:
                        raise Refuse('找不到量', f'{e.detail}（B12 組不出：類別加總／其餘）')
                    return got
                if a[1] not in NONE and _RULE_FORCE.get('所求物件指代', True):
                    item = word(a[1])
                    if item in AGE_ITEMS:
                        item = 'year'
                    if item is not None and key[1] not in (None, item):
                        raise Refuse('物件指代待證', f'所求 {item}；帳上 {key[1]}')
                sp = self.b12_spent_for_pay(key, t)
                if sp is not None:
                    return sp
                vs = self.ledger[key]
                if t in ('起', 'start'):
                    return vs[0]
                if num(t) is not None and (not isinstance(t, str)) or (isinstance(t, str) and t.isdigit()):
                    k = int(num(t))
                    if not 0 <= k < len(vs):
                        raise Refuse('時點超出', str(t))
                    return vs[k]
                return vs[-1]
            if c == '部分整體':
                parts, item = (a[1], a[2] if len(a) > 2 else None)
                if parts == '全部':
                    keys = [k for k in self.ledger if k[1] == word(item)]
                    if not keys:
                        raise Refuse('所求加總找不到量', str(item))
                    xs = [self.ledger[k][-1] for k in keys]
                else:
                    xs = [self.expr(p, item, s) for p in parts]
                out = xs[0]
                for x in xs[1:]:
                    out = ['add', out, x]
                return out
            if c == '比較差':
                return ['sub', self.expr(a[0], a[2], s), self.expr(a[1], a[2], s)]
            if c == '數量':
                return self.generic(a[1] if len(a) > 1 else None)
            return self.expr(q, None, s)
        return self.generic(None)

    def known_names(self):
        desc = {q[3] for q, s in zip(self.quantities, self.qty_src) if s.get('概念') == '數量' and q[3]}
        return set(self.names) | {r[3] for r in self.rates if r[3]} | {k[0] for k in self.ledger if k[0] and k[0] not in desc}

    def generic(self, unit):
        unit = word(unit) or self.query_unit
        self.materialize_rates()
        if len(self.asked) == 1:
            self.check_owner(self.asked_src[:1] if self.asked_src else [], [])
            return self.asked[0]
        if len(self.asked) > 1:
            raise Refuse('所求不明', '多個 ？')
        trace = []
        qn = self.query_key()[0] if self.query else set()
        who = next(iter(qn)) if len(qn) == 1 else None
        if self.roundtrips:
            got = self.roundtrip_total(unit, who)
            if got is not None:
                return got
        if unit and self.query and isinstance(self.query[0], dict) and (self.query[0].get('概念') == '數量'):
            got = self.b13_equal_pay(unit) or self.b13_budget_split(unit, who)
            if got is not None:
                return got
        known = self.known_names()
        goals = [g for g in self.goals_raw if (g[2], g[0]) not in self.progress]
        haves = self.live_haves()
        kw = dict(known=known, qsrc=self.qty_src, goals=[g[:3] for g in goals], haves=haves)
        chain = _unit_chain(self.quantities, self.rates, unit, trace, who=who, **kw)
        if chain is None and who is not None:
            trace = []
            chain = _unit_chain(self.quantities, self.rates, unit, trace, **kw)
        if chain is None and self.query:
            qs_ = self.query[1]
            qtext = (qs_.get('原文') or '').lower()
            m = re.search('\\b(how many|how much|what)\\b', qtext)
            qtext = qtext[m.start():] if m else qtext
            dens = {r[2] for r in self.rates if r[1] is not None and r[2]}
            cands = [y for y in sorted(dens) if not any((q[1] and same_unit(q[1], y) for q in self.quantities)) and re.search(f'\\b(a|an|per|each|every)\\s+{re.escape(y)}s?\\b', qtext)]
            if len(cands) == 1:
                y = cands[0]
                self.quantities.append((Fraction(1), y, f'每 1 {y}', None))
                self.qty_src.append(dict(qs_, 概念='數量'))
                trace = []
                chain = _unit_chain(self.quantities, self.rates, unit, trace, who=who, **kw)
                if chain is None and who is not None:
                    trace = []
                    chain = _unit_chain(self.quantities, self.rates, unit, trace, **kw)
                if chain is None:
                    self.quantities.pop()
                    self.qty_src.pop()
                else:
                    self.defaults.append(f'問句問每 1 {y}（{y} 的量＝1）')
        if chain is None and unit:
            ext = self.b12_changed_haves(who)
            if ext:
                kw2 = dict(kw, haves=haves + ext)
                trace = []
                chain = _unit_chain(self.quantities, self.rates, unit, trace, who=None, **kw2)
                if chain is not None:
                    haves = haves + ext
                    self.notes.append('B12 帳現值供鏈')
        if chain is not None and getattr(self, '_b13_budget_fail', None) and (not isinstance(chain, list)) and (any((len(vs) == 1 and vs[0] == chain and (k[1] == word(unit)) for k, vs in self.ledger.items())) or any((it == word(unit) and n == num(chain) for n, it, key, s, o in self.have_q))):
            raise Refuse('預算均分不成', self._b13_budget_fail)
        if chain is not None:
            pick = {'r': lambda i: (self.rate_src[i], self.rates[i][3]), 'q': lambda i: (self.qty_src[i], self.quantities[i][3]), 'g': lambda i: (goals[i][3], goals[i][2]), 'h': lambda i: (haves[i][2], haves[i][3])}
            srcs = [pick[k](i)[0] for k, i in trace]
            subs = [pick[k](i)[1] for k, i in trace]
            subs = [None if x == '*' or (k == 'q' and self.qty_src[i].get('概念') == '數量' and (x not in known)) else x for (k, i), x in zip(trace, subs)]
            self.check_owner(srcs, subs)
            qtext = self.query[1].get('原文') or '' if self.query else ''
            for k, i in trace:
                if k == 'r' and self.rates[i][3] == '*' and (self.rate_src[i].get('概念') in ('分配', '均分')) and (len(trace) > 1) and self.rates[i][2]:
                    den = self.rates[i][2]
                    if any((word(m.group(1)) == den for m in re.finditer('\\b(?:each|per|every)\\s+([A-Za-z]+)', qtext, re.I))):
                        raise Refuse('所求是每份', f'問每個 {den}，鏈卻乘上 {den} 的個數')
            U = word(unit)
            owner = who if who is not None and any((k[0] == who for k in self.ledger)) else None
            others = [k for k in self.ledger if k[1] and k[1] != U and (head(k[1]) == U) and (owner is None or k[0] == owner)]
            if U and others:
                got = self.b12_total(owner, unit)
                if got is None:
                    raise Refuse('所求不明', f'鏈只用到一項，帳上另有同類 {others[0][1]}')
                return got
            return chain
        if unit and _rel_unit(unit, 'dollar') and self.query:
            q0 = self.query[0]
            desc = q0['參數'][2] if isinstance(q0, dict) and len(q0.get('參數', [])) > 2 else ''
            qtext = (self.query[1].get('原文') or '') + ' ' + (desc if isinstance(desc, str) else '')
            if PROFIT_RE.search(qtext) and (self.sells or self.costs):
                return ['sub', self.revenue(who, None, self.query[1]), self.cost_total(who)]
            if EARN_RE.search(qtext) and (not PROFIT_RE.search(qtext)):
                try:
                    return self.revenue(who, None, self.query[1])
                except Refuse as e:
                    if e.reason in GUARD_R or e.reason in STRUCT_R:
                        raise
        if unit:
            owner = who if who is not None and any((k[0] == who for k in self.ledger)) else None
            got = self.b12_total(owner, unit) or self.b12_rest(owner, unit)
            if got is not None:
                return got
            if _rel_unit(unit, 'dollar'):
                got = self.b12_price_sum(who)
                if got is not None:
                    return got
        raise Refuse('所求不明', f'單位 {unit}' + ('（B12 組不出：類別加總／其餘／帳現值供鏈）' if unit else ''))
NAME_STOP = set('how what when where who which why if the a an in on at for after before each every she he they\nit his her their its this that these those there then so but and or yesterday today tomorrow last next first second\nthird i we you my our your mr mrs ms dr monday tuesday wednesday thursday friday saturday sunday january february march\napril may june july august september october november december one two three four five six seven eight nine ten half\nby from to of with as all both some during since while until over out up down new old total altogether together\nbe been being not get got need make take have has had\nfind write calculate compute determine figure choose select express round'.split())

def names_in(text):
    out = set()
    text = TITLE_RE.sub('', text or '')
    for w in re.findall("[A-Z][a-z]+(?:'s)?", text or ''):
        w = re.sub("'s$", '', w)
        if w.lower() not in NAME_STOP:
            out.add(word(w))
    return out

def head(u):
    u = word(u) or ''
    if not u or 'per' in u.split() or '/' in u:
        return u
    return u.split(' of ')[0].split()[-1]

def same_unit(a, b):
    a, b = (word(a), word(b))
    return bool(a and b) and (a == b or a == head(b) or b == head(a))
ING_STOP = {'during', 'morning', 'evening', 'something', 'nothing', 'anything', 'everything', 'thing', 'string', 'king', 'ring', 'spring', 'building', 'ceiling', 'remaining', 'following', 'including', 'according', 'beginning', 'wedding', 'pudding', 'being', 'earning', 'earnings', 'spending', 'shopping', 'bring', 'sing', 'wing', 'sibling', 'clothing', 'living', 'starting'}

def ing_words(text):
    return {w for w in re.findall('[a-z]+ing\\b', (text or '').lower()) if w not in ING_STOP and len(w) > 5}

def _unit_chain(quantities, rates, unit, trace=None, who=None, known=None, qsrc=None, goals=None, haves=None, *, exclude_rates=()):
    if not unit or not rates:
        return None
    trace = [] if trace is None else trace
    ctx = _uctx()
    known = set(known or ())
    qsrc = list(qsrc or [None] * len(quantities))
    goals = list(goals or [])
    haves = list(haves or [])

    def mine(rwho, who):
        return who is None or rwho == who or rwho == '*'

    def nxt(rwho, who):
        return who if who is not None else None if rwho == '*' else rwho

    def factor(a, b):
        if not a or not b or a == b:
            return None
        try:
            r = gm.units.convert(1, a, b, ctx)
        except Exception:
            return None
        return Fraction(r['value']) if r.get('value') is not None else None

    def q_ok(i, who):
        q = quantities[i]
        if who is None or q[3] == who:
            return True
        own = q[3]
        src = qsrc[i] or {}
        if src.get('概念') == '時段' and own is not None:
            return False
        if own is not None and (own in known or any((n in own.split() for n in known))):
            return False
        return names_in(src.get('原文') or '') <= {who}

    def attach(e, fs, f):
        if f is None:
            return (e, fs)
        if f.denominator == 1:
            return (['mul', e, str(f.numerator)], fs)
        return (e, fs + [f])

    def need(u, who, used, depth, allow_goal=False):
        if depth > 6:
            return None
        hits = [i for i, r in enumerate(rates) if same_unit(r[0], u) and r[1] is not None and (i not in used) and mine(r[3], who)]
        if len(hits) > 1:
            agg = [i for i in hits if isinstance(rates[i][1], _E) and isinstance(rates[i][1].e, list) and (rates[i][1].e[0] == 'add') and (set(hits) - {i} <= rates[i][1].covers)]
            hits = agg if len(agg) == 1 else hits
        if len(hits) > 1:
            return None
        if len(hits) == 1:
            _, rv, den, rwho = rates[hits[0]]
            sub = need(den, nxt(rwho, who), used | {hits[0]}, depth + 1, allow_goal)
            if sub is None:
                return None
            return (['mul', sub[0], _rv(rv)], sub[1], sub[2] + [('r', hits[0])])
        same = [i for i, q in enumerate(quantities) if q[0] is not None and same_unit(q[1], u) and q_ok(i, who)]
        if len(same) == 1:
            return (str(quantities[same[0]][0]), [], [('q', same[0])])
        if len(same) > 1:
            return None
        hv = [j for j, h in enumerate(haves) if h[0] is not None and same_unit(h[1], u) and (who is None or h[3] == who)]
        if len(hv) > 1:
            return None
        if len(hv) == 1:
            return (str(haves[hv[0]][0]), [], [('h', hv[0])])
        if allow_goal:
            gs = [g for g in goals if g[1] is not None and same_unit(g[0], u) and (who is None or g[2] in (None, who))]
            if len(gs) > 1:
                return None
            if len(gs) == 1:
                return (str(gs[0][1]), [], [('g', goals.index(gs[0]))])
        rconv = []
        for i, (nu, rv, den, rwho) in enumerate(rates):
            if i in used or rv is None or nu is None or (nu == u) or (not mine(rwho, who)):
                continue
            if den and same_unit(den, u):
                continue
            f = factor(nu, u)
            if f is not None:
                rconv.append((i, f))
        if len(rconv) > 1:
            return None
        if len(rconv) == 1:
            i, f = rconv[0]
            _, rv, den, rwho = rates[i]
            sub = need(den, nxt(rwho, who), used | {i}, depth + 1, allow_goal)
            if sub is None:
                return None
            e, fs = attach(['mul', sub[0], _rv(rv)], sub[1], f)
            return (e, fs, sub[2] + [('r', i)])
        conv = []
        for qi, (qv, qu, _, qwho) in enumerate(quantities):
            if qv is None or qu is None or (not q_ok(qi, who)):
                continue
            f = factor(qu, u)
            if f is not None:
                conv.append((qi, f))
        if len(conv) > 1:
            return None
        if len(conv) == 1:
            qi, f = conv[0]
            e, fs = attach(str(quantities[qi][0]), [], f)
            return (e, fs, [('q', qi)])
        dv = []
        for i, (nu, rv, den, rwho) in enumerate(rates):
            if i in used or rv is None or rv == 0 or (nu is None) or (den is None) or (not mine(rwho, who)):
                continue
            if same_unit(den, u):
                dv.append((i, None))
            else:
                f = factor(den, u)
                if f is not None:
                    dv.append((i, f))
        exact = [x for x in dv if x[1] is None]
        dv = exact or dv
        if len(dv) != 1:
            return None
        i, f = dv[0]
        nu, rv, den, rwho = rates[i]
        sub = need(nu, nxt(rwho, who), used | {i}, depth + 1, True)
        if sub is None:
            return None
        e, fs = attach(['div', sub[0], _rv(rv)], sub[1], f)
        return (e, fs, sub[2] + [('r', i)])
    got = need(unit, who, frozenset(exclude_rates), 0)
    if got is None:
        return None
    e, fs, tr = got
    for f in fs:
        if f.denominator == 1:
            e = ['mul', e, str(f.numerator)]
        elif f.numerator == 1:
            e = ['div', e, str(f.denominator)]
        else:
            e = ['mul', e, f'{f.numerator}/{f.denominator}']
    trace.extend(tr)
    return e

def _free(e):
    if isinstance(e, list):
        return _free(e[1]) | _free(e[2])
    if isinstance(e, str) and num(e) is None:
        return {e}
    return set()

def closure(eqs, query, pinned=False):
    pins = {}
    if pinned:
        for i, e in enumerate(eqs):
            if isinstance(e['left'], str) and num(e['left']) is None and (not isinstance(e['right'], list)) and (num(e['right']) is not None):
                pins.setdefault(e['left'], []).append(i)
    fvs = []
    by_var = {}
    for i, e in enumerate(eqs):
        fv = _free(e['left']) | _free(e['right'])
        fvs.append(fv)
        for v in fv:
            by_var.setdefault(v, []).append(i)
    need = set(_free(query))
    keep = set()
    queue = list(need)
    while queue:
        v = queue.pop()
        if v in pins:
            keep.update(pins[v])
            continue
        for i in by_var.get(v, ()):
            if i in keep:
                continue
            keep.add(i)
            for w in fvs[i]:
                if w not in need:
                    need.add(w)
                    queue.append(w)
    return ([eqs[i] for i in sorted(keep)], need)

def _linear(e):
    if isinstance(e, list):
        a, b = (_linear(e[1]), _linear(e[2]))
        if a is None or b is None:
            return None
        if e[0] in ('add', 'sub'):
            s = 1 if e[0] == 'add' else -1
            co = dict(a[0])
            for k, v in b[0].items():
                co[k] = co.get(k, 0) + s * v
            return ({k: v for k, v in co.items() if v}, a[1] + s * b[1])
        if a[0] and b[0]:
            return None
        k, (co, c) = (a[1], b) if not a[0] else (b[1], a)
        return ({x: k * v for x, v in co.items() if k * v}, k * c)
    n = num(e)
    if n is not None:
        return ({}, n)
    return ({e: Fraction(1)}, Fraction(0))

def project(eqs, query):
    rows = []
    for e in eqs:
        L, R = (_linear(e['left']), _linear(e['right']))
        if L is None or R is None:
            return None
        co = dict(L[0])
        for k, v in R[0].items():
            co[k] = co.get(k, 0) - v
        rows.append(({k: v for k, v in co.items() if v}, R[1] - L[1]))
    Q = _linear(query)
    if Q is None:
        return None
    qco, qc = Q
    vars_ = sorted(set().union(*(set(r[0]) for r in rows)) | set(qco))
    n = len(rows)
    M = [[rows[i][0].get(v, Fraction(0)) for i in range(n)] + [qco.get(v, Fraction(0))] for v in vars_]
    piv, r = ([], 0)
    for c in range(n):
        p = next((k for k in range(r, len(M)) if M[k][c] != 0), None)
        if p is None:
            continue
        M[r], M[p] = (M[p], M[r])
        M[r] = [x / M[r][c] for x in M[r]]
        for k in range(len(M)):
            if k != r and M[k][c] != 0:
                M[k] = [a - M[k][c] * b for a, b in zip(M[k], M[r])]
        piv.append(c)
        r += 1
    if any((all((x == 0 for x in row[:-1])) and row[-1] != 0 for row in M)):
        return None
    lam = [Fraction(0)] * n
    for k, c in enumerate(piv):
        lam[c] = M[k][-1]
    val = qc + sum((l * rows[i][1] for i, l in enumerate(lam)))
    terms = [(l, rows[i][1]) for i, l in enumerate(lam) if l and rows[i][1]]
    pre = _lit(qc)
    for l, b in terms:
        pre = f'加 {pre} 乘 {_lit(l)} {_lit(b)}'
    return (val, pre)

def _lit(v):
    v = Fraction(v)
    s = '' if v >= 0 else '負號 '
    v = abs(v)
    return s + (str(v.numerator) if v.denominator == 1 else f'除 {v.numerator} {v.denominator}')
PRONOUN = {'he', 'she', 'they', 'him', 'her', 'them', 'it', 'his', 'their', 'its'}
OVERDRAW_OK = {'dollar', 'cent', 'salary', '花費', '年齡', '內容'}
NAME_SKIP = {'批', 'lot', '全體', '樣本', '目標', '單價', '商'}

def _mentions(unread, labels):
    text = (unread.get('原文') or '').lower()
    if not text.strip():
        return True
    held = set(unread.get('守門提及') or [])
    if held and any((word(p) in held for lab in labels for p in re.split('[/@]', lab)[:2])):
        return True
    if re.search('\\d', text):
        return True
    toks = {word(w) for w in re.findall("[a-z][a-z'\\-]*", text)}
    if toks & PRONOUN:
        return True
    for lab in labels:
        for part in re.split('[/@]', lab)[:2]:
            w = word(part)
            if w and w not in ('none',) and (not any((w.startswith(k) for k in NAME_SKIP))):
                if all((x in toks for x in w.split())):
                    return True
    return False

def _nonnegative(b, eqs, need, r):
    vals = {st['variable']: Fraction(st['value']) for st in r.get('steps') or [] if 'variable' in st}
    plain = [{'left': e['left'], 'right': e['right']} for e in eqs]
    books = list(b.ledger.items()) + list((b.hyp_ledger or {}).items())
    books += list(getattr(b, 'hyp_eq_books', []))
    for key, vs in books:
        if key[1] in OVERDRAW_OK or (key[1] or '').startswith(('dollar',)):
            continue
        for v in vs:
            if v not in need:
                continue
            x = vals.get(v)
            if x is None:
                try:
                    x = Fraction(gm.comparison.solve(plain, {}, v)['value'])
                except gm.Refusal:
                    continue
            if x < 0:
                raise Refuse('條件矛盾', f'{b.label[v]} = {x} < 0（實體庫存不可為負）')
STRUCT_R = {'概念未支援', '式子概念未支援', '面積只收長方形兩邊', '清單不能當單值', '問題句不只一個', '條件句不只一個'}
CONTRA_R = {'條件矛盾', '除以零'}
GUARD_R = {'所求主體與已綁定主體不符', '所求主體不符', '所求主體不明', '活動不一致', '活動不符', '指稱不明', '事件身份不明', '期末觀察時點不明', '比例份基準不明', '假設事件出處不符', '前綴驗算不符', '比較差的差又引用基準', '比較倍的倍又引用基準', '週期事件只算一次', '分數是量還是比例不明', '面積邊無出處', '指代循環', '所求是每單位', '倍率基準與原文不符', '倍率引用未來時點', '比例差方向顛倒', '比例份數不整', '比較方向顛倒', '子集互斥不明', '列舉重複', '列舉無出處', '字母數字串無出處', '往返無出處', '倍數詞沒寫進變化', '每人份數未綁定', '均分未實現'}
COMMON_KNOWLEDGE = {('quarter', 'dollar'): '1 quarter＝0.25 美元', ('quarter', 'cent'): '1 quarter＝25 美分', ('half dollar', 'dollar'): '1 half dollar＝0.5 美元', ('fortnight', 'day'): '1 fortnight＝14 天', ('fortnight', 'week'): '1 fortnight＝2 週', ('decade', 'year'): '1 decade＝10 年', ('century', 'year'): '1 century＝100 年', ('leap year', 'day'): '閏年＝366 天', ('gross', 'item'): '1 gross＝144 個', ('ream', 'sheet'): '1 ream＝500 張', ('spider', 'leg'): '蜘蛛 8 隻腳', ('insect', 'leg'): '昆蟲 6 隻腳', ('dog', 'leg'): '狗 4 隻腳', ('cat', 'leg'): '貓 4 隻腳', ('chicken', 'leg'): '雞 2 隻腳', ('duck', 'leg'): '鴨 2 隻腳', ('cow', 'leg'): '牛 4 隻腳', ('horse', 'leg'): '馬 4 隻腳', ('bicycle', 'wheel'): '腳踏車 2 輪', ('tricycle', 'wheel'): '三輪車 3 輪', ('car', 'wheel'): '汽車 4 輪', ('unicycle', 'wheel'): '單輪車 1 輪'}
NOT_ITEM = {None, '花費', '年齡', '商', '內容'}

def _gap(s, what):
    s = s or {}
    src = s.get('原文')
    if not src and s.get('概念'):
        src = f"{s['概念']}（{json.dumps(s.get('參數', []), ensure_ascii=False)[1:-1]}）"
    return {'句號': s.get('句號'), '原文': src, '缺什麼': what}

def _rel_unit(x, y):
    if not x or not y:
        return False
    if same_unit(x, y):
        return True
    try:
        r = gm.units.convert(1, x, y, _uctx())
        return r.get('value') is not None
    except Exception:
        return False

def _words(p, out=None):
    out = [] if out is None else out
    if isinstance(p, dict):
        _words(p.get('參數', []), out)
    elif isinstance(p, list):
        for x in p:
            _words(x, out)
    elif isinstance(p, str) and p not in NONE and (num(p) is None):
        w = word(asked_name(p) if is_unknown(p) else p)
        if w:
            out.append(w)
    return out

def _query_unit(b):
    u = None
    if b.query and isinstance(b.query[0], dict):
        c, a = (b.query[0]['概念'], b.query[0].get('參數', []))
        pos = {'數量': 1, '擁有': 1, '部分整體': 2, '比較差': 2}.get(c)
        if pos is not None and len(a) > pos and isinstance(a[pos], str) and (a[pos] not in NONE):
            u = word(a[pos])
    return u or b.query_unit

def _unread_gaps(b, idx):
    gaps, kinds, seen = ([], set(), set())
    for i in idx:
        u = b.unread[i]
        s, kind = b.unread_src[i] if i < len(b.unread_src) else ({}, '結構')
        src = s.get('原文') or u.get('原文')
        key = (s.get('句號'), src, str(u.get('理由')))
        if key in seen:
            continue
        seen.add(key)
        kinds.add(kind)
        what = ('出處守門：' if kind == '守門' else '句型未支援：') + str(u.get('理由') or '讀不懂')
        gaps.append({'句號': s.get('句號'), '原文': src, '缺什麼': what})
    return ('缺結構' if '結構' in kinds or not kinds else '守門', gaps)

def _unit_gaps(b, sentences, U):
    unread_ids = {id(s) for s, _ in b.unread_src}
    read = [s for s in sentences if id(s) not in unread_ids and s.get('概念') not in ('未讀', '問題', '輸出格式', '定義')]
    holds = OrderedDict()
    slot = {'擁有': 1, '變化': 1, '移轉': 2, '數量': 1, '購買': 1}
    for s in read:
        i = slot.get(s.get('概念'))
        a = s.get('參數', [])
        if i is None or len(a) <= i or (not isinstance(a[i], str)):
            continue
        it = word(a[i])
        if it in NOT_ITEM or it in ('？',) or _rel_unit(it, U):
            continue
        holds.setdefault(it, s)
    money = _rel_unit(U, 'dollar')
    bind, know = ([], [])
    for it, hs in holds.items():
        link = None
        for s in read:
            c, a = (s.get('概念'), s.get('參數', []))
            w = [word(x) if isinstance(x, str) else None for x in a]
            if c == '速率' and len(a) >= 4 and (_rel_unit(w[1], U) and same_unit(w[3], it) or (_rel_unit(w[3], U) and same_unit(w[1], it))):
                link = (s, f'有 {a[2]} {a[1]} 每 {a[3]}')
            elif c == '單價' and len(a) >= 2 and money and same_unit(w[0], it):
                link = (s, f'有 {a[0]} 的單價 {a[1]}')
            elif c == '換算' and len(a) >= 3 and any((same_unit(x, it) for x in w[1:3])) and any((_rel_unit(x, U) for x in w[1:3])):
                link = (s, f'有 {a[1]}→{a[2]} 換算')
            elif c == '數量' and len(a) >= 3 and _rel_unit(w[1], U) and isinstance(a[2], str) and any((same_unit(x, it) for x in (word(t) for t in re.findall('[A-Za-z]+', a[2])))):
                link = (s, f'有 {a[0]} {a[1]}（{a[2]}）')
            if link:
                break
        if link:
            bind.append(_gap(link[0], f"缺綁定：句#{link[0].get('句號')} {link[1]}，未連到所求 {U}（{it} 的量在句#{hs.get('句號')}）"))
            continue
        k = next((v for (ki, kt), v in COMMON_KNOWLEDGE.items() if same_unit(it, ki) and _rel_unit(kt, U)), None)
        if k:
            know.append(_gap(hs, f'缺知識：{it}→{U} 換算（題面沒給；知識庫：{k}）'))
    return (bind, know)

def _has_bare_unknown(p):
    if isinstance(p, dict):
        return _has_bare_unknown(p.get('參數', []))
    if isinstance(p, list):
        return any((_has_bare_unknown(x) for x in p))
    return p == '？'

def _free_gaps(b, sentences, ctx):
    eqs, need = (ctx.get('eqs'), ctx.get('need'))
    if not need:
        return (None, [])
    plain = _plain(eqs or [])
    free = []
    for v in sorted(need, key=lambda x: (len(x), x))[:30]:
        if not plain:
            free.append(v)
            continue
        try:
            gm.comparison.solve(plain, {}, v)
        except gm.Refusal as e2:
            if e2.status == gm.INSUFFICIENT:
                free.append(v)
        except Exception:
            pass
    if not free:
        return (None, [])
    inside = {id(e.get('句')) for e in eqs or [] if e.get('句') is not None}
    unread_ids = {id(s) for s, _ in b.unread_src}
    bind, plain_gaps = ([], [])
    for v in free[:3]:
        lab = b.label.get(v, v)
        head_ = lab.split('@')[0]
        subj, _, item = head_.partition('/')
        subj = None if subj in ('None', 'none', '單價', '商', '') else word(subj)
        item = None if item in ('None', 'none', '') else word(item)
        hit = None
        for s in sentences:
            if id(s) in inside or id(s) in unread_ids or s.get('概念') in ('未讀', '問題', '輸出格式', '定義', '條件'):
                continue
            ws = _words(s.get('參數', []))
            if item and any((same_unit(w, item) for w in ws)) and (subj is None or subj in ws):
                hit = s
                break
        src = next((e.get('句') for e in eqs or [] if v in _free(e['left']) | _free(e['right'])), None)
        if hit is not None and _has_bare_unknown(hit.get('參數', [])):
            plain_gaps.append(_gap(hit, f"資料不足：句#{hit.get('句號')} 的量是 ？（題面沒給），{lab} 沒有值"))
        elif hit is not None:
            bind.append(_gap(hit, f"缺綁定：句#{hit.get('句號')} 提到 {item}，但沒接到所求（{lab} 沒有值）"))
        else:
            plain_gaps.append(_gap(src if src is not None else b.query[1] if b.query else None, f'缺 {lab} 的值（題面沒給，也沒有句子接到）'))
    if bind:
        return ('缺綁定', bind + plain_gaps)
    return ('資料不足', plain_gaps)

def _diagnose(b, sentences, reason, detail, status, ctx):
    phase = ctx.get('phase')
    qs = b.query[1] if b.query else None
    cur = b._cur_s if phase in ('add', 'hyp') and b._cur_s is not None else qs
    if reason == '解題器':
        if status == gm.INCONSISTENT:
            reason = '條件矛盾'
        elif status == gm.UNSUPPORTED:
            return ('缺結構', [_gap(qs, f'解題器不支援：{detail}')])
    if reason in STRUCT_R:
        return ('缺結構', [_gap(cur, f'缺結構：{reason}' + (f'（{detail}）' if detail else ''))])
    if reason in CONTRA_R:
        srcs = []
        for e in ctx.get('eqs') or []:
            s = e.get('句')
            if s is not None and all((s is not x for x in srcs)):
                srcs.append(s)
        return ('條件矛盾', [_gap(s, f'條件矛盾：{detail or reason}') for s in srcs[:5]] or [_gap(cur, f'條件矛盾：{detail or reason}')])
    if reason in GUARD_R:
        return ('守門', [_gap(cur, f'守門：{reason}' + (f'（{detail}）' if detail else ''))])
    if reason == '未讀跟所求有關':
        return _unread_gaps(b, ctx.get('hit') or range(len(b.unread)))
    if reason == '沒有問題句':
        if b.unread:
            qi = [i for i, u in enumerate(b.unread) if re.search('\\?|\\b(how|what|which|who|when)\\b', str((b.unread_src[i][0] if i < len(b.unread_src) else {}).get('原文') or u.get('原文') or ''), re.I)]
            kind, gaps = _unread_gaps(b, qi or range(len(b.unread)))
            return (kind, gaps)
        return ('資料不足', [_gap(None, '沒有問題句')])
    U = _query_unit(b)
    try:
        qn = b.query_key()[0] if b.query else set()
    except Exception:
        qn = set()
    labels = sorted((n for n in qn if n)) + ([U] if U else [])
    rel = [i for i, u in enumerate(b.unread) if _mentions(u, labels)]
    if rel:
        return _unread_gaps(b, rel)
    if U:
        bind, know = _unit_gaps(b, sentences, U)
        if bind:
            return ('缺綁定', bind)
        if know:
            return ('缺知識', know)
    kind, gaps = _free_gaps(b, sentences, ctx)
    if kind:
        return (kind, gaps)
    return ('資料不足', [_gap(cur, f'資料不足：{reason}' + (f'（{detail}）' if detail else ''))])

def _diagnose_safe(b, sentences, reason, detail, status, ctx):
    try:
        return _diagnose(b, sentences, reason, detail, status, ctx)
    except Exception as e:
        return ('資料不足', [_gap(None, f'分類失敗：{type(e).__name__}')])
KB_DIR = GM_DIR / '知識庫'
_KB = None
UNIT_CLASSES = {'量測單位', '時間單位', '貨幣單位'}
UNIT_SLOTS = {'擁有': (1,), '變化': (1,), '移轉': (2,), '數量': (1,), '速率': (1, 3), '時段': (3,), '單價': (2,), '購買': (1,), '換算': (1, 2), '每組': (1,), '輸出格式': (0,), '目標': (1,), '進度': (1,), '分配': (1,), '賣出': (1,), '均分': (2,)}

def _kb():
    global _KB
    if _KB is None:
        with _LOAD_LOCK:
            if _KB is None:
                conv, cls = ({}, {})
                try:
                    d = json.loads((KB_DIR / '換算.json').read_text(encoding='utf-8'))
                    for e in d.get('換算', []):
                        if not e.get('線索式'):
                            continue
                        for w in e.get('詞', []):
                            lst = conv.setdefault(word(w), [])
                            if all((x is not e for x in lst)):
                                lst.append(e)
                except Exception:
                    pass
                try:
                    d = json.loads((KB_DIR / '基礎詞.json').read_text(encoding='utf-8'))
                    cls = {k: v.get('分類') for k, v in d.get('詞', {}).items() if isinstance(v, dict)}
                except Exception:
                    pass
                _KB = (conv, cls)
    return _KB

def _kb_cue(e, text):

    def hit(rx):
        try:
            return re.search(rx, text, re.I) is not None
        except re.error:
            return False
    return any((hit(x) for x in e.get('線索式', []))) and all((hit(x) for x in e.get('且式', []))) and (not any((hit(x) for x in e.get('反線索式', []))))

def _core_knows(w):
    try:
        gm.units.UnitContext().node_of(w)
        return True
    except Exception:
        return False

def _core_covers(w, ents):
    for e in ents or []:
        u = (e.get('換算') or {}).get('單位')
        if not isinstance(u, str) or u == '個':
            continue
        try:
            gm.units.convert(1, w, u, gm.units.UnitContext())
        except Exception:
            return False
    return True

def _slot_words(p, out):
    if isinstance(p, list):
        for x in p:
            _slot_words(x, out)
        return out
    if not isinstance(p, dict):
        return out
    c, a = (p.get('概念'), p.get('參數', []))
    for i in UNIT_SLOTS.get(c, ()):
        if i < len(a) and isinstance(a[i], str) and (a[i] not in NONE) and (num(a[i]) is None) and (not is_unknown(a[i])):
            w = word(a[i])
            if w:
                out.setdefault(w, p)
    for x in a:
        if isinstance(x, (dict, list)):
            _slot_words(x, out)
    return out

def _kb_plan(sentences, amb=None):
    conv, cls = _kb()
    text = ' '.join(dict.fromkeys((s.get('原文') for s in sentences if s.get('原文'))))
    explicit = {word(s['參數'][0]) for s in sentences if s.get('概念') == '題內單位' and s.get('參數')}
    words = OrderedDict()
    for s in sentences:
        if s.get('概念') in ('未讀', '定義'):
            continue
        for w in _slot_words(s, OrderedDict()):
            words.setdefault(w, s)
    asked = set()
    for s in sentences:
        if s.get('概念') in ('問題', '輸出格式'):
            asked |= set(_slot_words(s, OrderedDict()))
    adds, used, gaps = ([], [], [])
    for w, s in words.items():
        if w in explicit:
            continue
        ents = conv.get(w)
        known = _core_knows(w) and _core_covers(w, ents)
        if w in asked:
            known = True
        if not ents:
            if not known and cls.get(w) in UNIT_CLASSES - {'貨幣單位'}:
                gaps.append(_gap(s, f'缺知識：{w} 查不到（知識庫沒有 {w} 的換算）'))
            continue
        hit = [e for e in ents if _kb_cue(e, text)]
        rid = None
        if len(hit) != 1:
            pick = _rule_pick(w, ents, hit, text)
            if pick is not None:
                rid, hit = (pick[0], [pick[1]])
        if len(hit) == 1:
            e = hit[0]
            cv = e.get('換算', {})
            val, unit = (num(str(cv.get('值', ''))), cv.get('單位'))
            if val is not None and val > 0 and isinstance(unit, str) and re.fullmatch('[A-Za-z ]+|個', unit):
                forms = sorted({re.escape(x) for x in e.get('詞', []) if re.fullmatch("[A-Za-z' -]+", x)}, key=len, reverse=True)
                items = []
                if unit == '個' and forms:
                    for m in re.finditer('\\b(?:%s)\\s+(?:of\\s+)?(?:the\\s+)?([A-Za-z]+)' % '|'.join(forms), text, re.I):
                        it = word(m.group(1))
                        if it and it not in FILLER and (it != w):
                            items.append(it)
                adds.append({'概念': '題內單位', '參數': [w, str(val), unit], '出處': '知識庫', '原文': None, '句號': None, '_計數物': list(dict.fromkeys(items)), '_知識id': e.get('id'), '_規則': rid})
                used.append(f"{w}＝{cv.get('值')} {unit}（{e.get('語境')}）" + (f'［規則 {rid}］' if rid else ''))
            else:
                what = cv.get('比例') and f"比例 {cv['比例']}" or '沒有可算的換算'
                gaps.append(_gap(s, f"缺知識：{w} 在這題是「{e.get('語境')}」（{what}），不是可換算的單位"))
        elif hit or not known:
            if amb is not None:
                amb.append((w, s, ents, hit))
            gaps.append(_gap(s, f"缺知識：{w} 的語境（知識庫有 {len(ents)} 義：{'、'.join((x.get('語境', '?') for x in ents))}；線索{('同時中了 ' + str(len(hit)) + ' 義' if hit else '都沒中')}）"))
    return (adds, used, gaps)
COUNT_GROUP = {'pair', 'dozen', 'couple', 'gross'}
SUBJ_SLOTS = {'擁有': (0,), '變化': (0,), '移轉': (0, 1), '目標': (0,), '進度': (0,), '比較差': (0, 1), '比較倍': (0, 1), '部分整體': (0, 1)}

def _group_subjects(p, out):
    if isinstance(p, list):
        for x in p:
            _group_subjects(x, out)
        return out
    if not isinstance(p, dict):
        return out
    a = p.get('參數', [])
    for i in SUBJ_SLOTS.get(p.get('概念'), ()):
        xs = a[i] if i < len(a) and isinstance(a[i], list) else [a[i]] if i < len(a) else []
        for x in xs:
            if isinstance(x, str) and x not in NONE:
                toks = re.findall('[A-Za-z]+', x.lower())
                if toks and re.fullmatch('[A-Za-z ]+', x.strip()) and (word(toks[-1]) in COUNT_GROUP):
                    out.append((word(toks[-1]), x, p))
    for x in a:
        if isinstance(x, dict):
            _group_subjects(x, out)
    return out
ZERO_AT_FIRST_RE = re.compile('\\b(at first|at the (?:start|beginning)|in the beginning|initially|originally|to (?:begin|start) with|start(?:ed|s)? (?:out |off )?with|before)\\b', re.I)
ZERO_MONEY = {'usd', 'dollar', 'cent', 'money', '花費', 'salary', 'euro', 'pound'}
ZERO_NOBODY = {'外', 'outside', '—', '-', '?', '？', 'none', 'all', 'everyone'}

def _zero_up(v):
    if isinstance(v, dict):
        return v.get('概念') in ('加', '乘')
    n = num(v)
    return n is not None and n > 0

def _zero_start_plan(sentences):
    qs = [s for s in sentences if s.get('概念') == '問題']
    if ZERO_AT_FIRST_RE.search(' '.join((s.get('原文') or '' for s in qs))):
        return (None, '問句問起始量')
    for s in qs:
        q = (s.get('參數') or [None])[0]
        if isinstance(q, dict) and q.get('概念') == '擁有' and (len(q.get('參數', [])) >= 4) and (q['參數'][3] in ('起', 'start')):
            return (None, '所求是起始量')
    first, other = ({}, [])
    收給 = {}
    for s in sentences:
        c, a = (s.get('概念'), s.get('參數', []))
        evs = []
        if c == '變化' and len(a) >= 3 and isinstance(a[0], str) and isinstance(a[1], str):
            evs.append((a[0], a[1], _zero_up(a[2])))
        elif c == '移轉' and len(a) >= 4 and isinstance(a[2], str):
            if isinstance(a[0], str):
                evs.append((a[0], a[2], False))
            if isinstance(a[1], str):
                evs.append((a[1], a[2], not (num(a[3]) is not None and num(a[3]) <= 0)))
                if isinstance(a[0], str):
                    收給.setdefault((word(a[1]), word(a[2])), word(a[0]))
        elif c not in ('問題', '未讀', '輸出格式'):
            other.append(s)
        for o, i, up in evs:
            if o.lower() in ZERO_NOBODY or i.lower() in ZERO_NOBODY or o in NONE or (i in NONE):
                continue
            k = (word(o), word(i))
            if k[0] and k[1]:
                first.setdefault(k, (o, i, up, s))
    adds, why = ([], [])
    import os as _os
    問主 = set()
    收方只報 = _os.environ.get('題型守門只通報', '1') != '0'
    有起 = set()
    if _os.environ.get('A1七五') != '0' and '--不要A1七五收方' not in sys.argv and (_os.environ.get('A1七五收方') == '1' or (收方只報 and _os.environ.get('A1七五收方') != '0')):
        for s in qs:
            q = (s.get('參數') or [None])[0]
            if isinstance(q, dict) and q.get('概念') == '擁有' and q.get('參數') and isinstance(q['參數'][0], str):
                問主.add(word(q['參數'][0]))
        有起 = {(word(x['參數'][0]), word(x['參數'][1])) for x in other if x.get('概念') == '擁有' and len(x.get('參數', [])) >= 2 and isinstance(x['參數'][0], str) and isinstance(x['參數'][1], str)}
    for k, (o, i, up, s) in first.items():
        if not up or k[1] in ZERO_MONEY or k[1].startswith('dollar'):
            continue
        收方報 = ''
        if k[0] in 問主 and k in 收給 and ((收給[k], k[1]) in 有起):
            if not 收方只報:
                continue
            收方報 = '（【通報：題型守門·A1七五收方】②規範省略｜省略：收方起始量→預設 0｜給方起點有寫、收方沒寫）'
        if re.search('\\bmore\\b', s.get('原文') or '', re.I):
            continue
        if any((k[0] in ws and any((same_unit(w, k[1]) for w in ws)) for ws in (_words(x.get('參數', [])) for x in other))):
            continue
        adds.append({'概念': '擁有', '參數': [o, i, '0', '起'], '出處': '無', '原文': None, '句號': None})
        why.append(f'{o} 的 {i}{收方報}')
    return (adds, why) if adds else (None, '沒有可補的帳')
RULES_PATH = KB_DIR / '規則登記.json'
R_UNKNOWN, R_GUESS = ('R340-01', 'R340-02')
_RULES = None
_RULE_FORCE = {}

def _取整開():
    import os
    return '--不要程式腦_取整' not in sys.argv and os.environ.get('程式腦_取整') != '0'

def _不等式正本():
    return _load('比較_不等式_正本', GM_DIR / '比較' / '不等式.py')
補缺強制 = {}

def 補缺開(name):
    if name in 補缺強制:
        return bool(補缺強制[name])
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get(name, 0)))
    except Exception:
        return False

def _rules():
    global _RULES
    if _RULES is None:
        with _LOAD_LOCK:
            if _RULES is None:
                try:
                    d = json.loads(RULES_PATH.read_text(encoding='utf-8'))
                    _RULES = {r['id']: r for r in d.get('規則', []) if isinstance(r, dict) and r.get('id')}
                except Exception:
                    _RULES = {}
    return _RULES

def rules_reload():
    global _RULES
    _RULES = None

def rule_force(d=None):
    _RULE_FORCE.clear()
    _RULE_FORCE.update(d or {})

class rules_off:

    def __init__(self, *rids):
        self.rids = set(rids)

    def __enter__(self):
        self.prev = getattr(_TL, 'rules_off', frozenset())
        _TL.rules_off = frozenset(self.prev | self.rids)
        return self

    def __exit__(self, *a):
        _TL.rules_off = self.prev
        return False

def rule_on(rid, _seen=None):
    if rid in getattr(_TL, 'rules_off', ()):
        return False
    if rid in _RULE_FORCE:
        on = bool(_RULE_FORCE[rid])
    else:
        r = _rules().get(rid)
        on = bool(r) and r.get('開關') == '開' and (r.get('狀態') != '撤')
    if not on:
        return False
    seen = set(_seen or ()) | {rid}
    r = _rules().get(rid) or {}
    return all((d not in seen and rule_on(d, seen) for d in r.get('依賴') or []))

def _rule_pick(w, ents, hit, text):
    key = sorted((e.get('id') for e in hit))
    for rid, r in _rules().items():
        c = r.get('內容') or {}
        if r.get('類型') != '知識' or c.get('種類') != '選義' or c.get('詞') != w or (sorted(c.get('線索中') or []) != key):
            continue
        if not rule_on(rid):
            continue
        if any((re.search(x, text, re.I) for x in c.get('反線索式') or [])):
            continue
        e = next((x for x in ents if x.get('id') == c.get('選')), None)
        if e is not None and c.get('值'):
            e = dict(e, 換算=dict(e.get('換算') or {}, 值=str(c['值'])), 語境=f"{e.get('語境')}｜替代值")
        if e is not None and num(str((e.get('換算') or {}).get('值', ''))) is not None:
            return (rid, e)
    return None
PROBE_BASE = (1009, 2003, 3011)

def _subst(e, v, val):
    if isinstance(e, list):
        return [e[0], _subst(e[1], v, val), _subst(e[2], v, val)]
    return val if e == v else e

def _probe_free(b, eqs, q):
    plain = _plain(eqs)
    need = set(_free(q))
    allv = sorted(set().union(*(_free(e['left']) | _free(e['right']) for e in plain)) - need, key=lambda x: (len(x), x))
    allv = allv[:40] + sorted(need)
    vals, first = ([], None)
    for base in PROBE_BASE:
        cur, pins, cq = (list(plain), [], q)
        for _ in range(7):
            try:
                r = gm.comparison.solve(cur, {}, cq)
                break
            except gm.Refusal as e:
                if e.status not in (gm.INSUFFICIENT, gm.UNSUPPORTED) or len(pins) >= 6:
                    return None
            v = None
            lefts = {e['left'] for e in cur if isinstance(e['left'], str)}
            leaf = [x for x in allv if x not in pins and x not in lefts and (x not in need)]
            if leaf:
                v = leaf[0]
            for x in [] if leaf else allv:
                if x in pins:
                    continue
                try:
                    gm.comparison.solve(cur, {}, x)
                except gm.Refusal as e2:
                    if e2.status in (gm.INSUFFICIENT, gm.UNSUPPORTED):
                        v = x
                        break
                except Exception:
                    continue
            if v is None:
                return None
            val = str(base + 101 * len(pins))
            cur = [{'left': _subst(e['left'], v, val), 'right': _subst(e['right'], v, val)} for e in cur]
            cur.append({'left': v, 'right': val})
            cq = _subst(cq, v, val)
            pins.append(v)
        else:
            return None
        try:
            vals.append(Fraction(r['value']))
        except Exception:
            return None
        if first is None:
            first = (r, pins, cur)
        elif pins != first[1]:
            return None
    if not vals or len(set(vals)) != 1 or first is None or (not first[1]):
        return None
    r, pins, cur = first
    r = dict(r)
    r['走法'] = '未知數先跑'
    r['eqs'] = [dict(e, 句=None) for e in cur]
    r['無關'] = [b.label.get(v, v) for v in pins]
    return r

def _alt_values(e):
    out = []
    for x in e.get('替代值') or []:
        m = re.search('(\\d+)\\s*/\\s*(\\d+)', str(x))
        if m:
            v = Fraction(int(m.group(1)), int(m.group(2))) if int(m.group(2)) else None
        else:
            m = re.match('\\s*(\\d+(?:\\.\\d+)?)', str(x))
            v = num(m.group(1)) if m else None
        if v is not None and v > 0:
            out.append(v)
    return out

def _guess_kb(sentences, out):
    if not any(('的語境' in str(g.get('缺什麼') or '') for g in out.get('缺口') or [])):
        return None
    amb = []
    try:
        adds, used, gaps = _kb_plan(sentences, amb)
    except Exception:
        return None
    if not amb or len(gaps) != len(amb):
        return None
    import itertools
    pools = []
    for w, s, ents, hit in amb:
        pool = []
        for e in hit or ents:
            cv = e.get('換算') or {}
            val, unit = (num(str(cv.get('值', ''))), cv.get('單位'))
            if val is None or val <= 0 or (not isinstance(unit, str)) or (not re.fullmatch('[A-Za-z ]+', unit)):
                return None
            for v, tag in [(val, '')] + [(a, '替代值') for a in _alt_values(e) if a != val]:
                pool.append((w, v, unit, e, tag))
        if not pool:
            return None
        pools.append(pool)
    combos = list(itertools.islice(itertools.product(*pools), 24))
    tried = []
    for combo in combos:
        extra = [{'概念': '題內單位', '參數': [w, _fmt(Fraction(v)), unit], '出處': '知識庫', '原文': None, '句號': None, '_計數物': [], '_知識id': e.get('id')} for w, v, unit, e, tag in combo]
        desc = '、'.join((f"{w}＝{_fmt(Fraction(v))} {unit}（{e.get('語境')}{('｜' + tag if tag else '')}）" for w, v, unit, e, tag in combo))
        try:
            r = _solve_base(list(sentences) + adds + extra)
        except Exception:
            continue
        ok = r['status'] == 'ok' and num(r.get('value')) is not None
        why = None
        if not ok:
            why = (r.get('拒答原因') or '拒')[:80]
        elif num(r['value']).denominator != 1:
            ok, why = (False, f"非整數 {r['value']}")
        elif num(r['value']) < 0:
            ok, why = (False, f"負數 {r['value']}")
        tried.append({'候選': desc, '值': r.get('value') if ok else None, '篩掉': why, '選': [(w, e.get('id'), _fmt(Fraction(v)), tag) for w, v, unit, e, tag in combo], '_r': r if ok else None})
    good = [t for t in tried if t['_r'] is not None]
    log = [{k: v for k, v in t.items() if k != '_r'} for t in tried]
    cue = [(w, sorted((e.get('id') for e in hit))) for w, s, ents, hit in amb]
    if not good:
        return None
    vals = {t['值'] for t in good}
    if len(vals) > 1:
        r = dict(out)
        r['拒答類'] = '歧義'
        r['拒答原因'] = '猜了再驗：多個候選不同答（' + '；'.join((f"{t['候選']}→{t['值']}" for t in good[:4])) + '）'
        r['猜測'] = {'結果': '歧義', '候選': log, '線索': cue}
        return r
    r = dict(good[0]['_r'])
    kind = '唯一' if len(good) == 1 else '多個同答'
    note = f'猜測（猜了再驗，{kind}）：' + '；'.join((t['候選'] for t in good[:3]))
    r['猜測'] = {'結果': kind, '候選': log, '選': good[0]['選'], '線索': cue}
    r['用了規則'] = list(dict.fromkeys(list(r.get('用了規則') or []) + [R_GUESS]))
    r['標註'] = f"{r['標註']}；{note}" if r.get('標註') else note
    r['註記'] = list(r.get('註記') or []) + [note]
    return r

def solve(sentences):
    out = _solve_one(sentences)
    if out['status'] == 'ok' or not str(out.get('拒答原因') or '').startswith('問題句不只一個') or (not 補缺開('補缺_多所求_開')):
        return out
    qs = [i for i, s in enumerate(sentences) if s.get('概念') == '問題']
    if len(qs) < 2 or len(qs) > 4:
        return out
    vals, oks, kinds = ([], [], [])
    for keep in qs:
        sub = [s for i, s in enumerate(sentences) if i not in qs or i == keep]
        r = _solve_one(sub)
        if r['status'] == 'ok':
            vals.append(r['value'])
            oks.append(r)
            q = (sentences[keep].get('參數') or [None])[0]
            kinds.append(q.get('概念') if isinstance(q, dict) else '式')
    if len(oks) != 1 or kinds[0] not in ('加', '減', '乘', '除', '式'):
        return out
    rest = [(sentences[i].get('參數') or [None])[0] for i in qs]
    if len({json.dumps(x, ensure_ascii=False, sort_keys=True, default=str) for x in rest}) != len(rest):
        return out
    others = [x for x in rest if not (isinstance(x, list) or (isinstance(x, dict) and x.get('概念') in ('加', '減', '乘', '除')))]
    if len(others) != len(qs) - 1 or not all((isinstance(x, dict) and x.get('概念') == '擁有' for x in others)):
        return out
    if re.search('\\bpercent|%', ' '.join((s.get('原文') or '' for s in sentences)), re.I):
        return out
    r = dict(oks[0])
    r['註記'] = list(r.get('註記') or []) + [f'補缺_多所求：{len(qs)} 個問題句，{len(oks)} 個解得出且同值']
    return r

def _solve_one(sentences):
    out = _solve_base(sentences)
    if out['status'] == 'ok' and any((str(n).startswith('反向速率') for n in out.get('註記') or [])) and (num(out.get('value')) is None or num(out['value']).denominator != 1):
        out = dict(out, status='refused', value=None, 拒答原因=f"反向速率非整數：{out.get('value')}", 拒答類='多義')
    if out.get('與之無關') and out['status'] == 'ok':
        note = f"未知數先跑：答案與 {'、'.join(out['與之無關'])} 無關"
        out['標註'] = f"{out['標註']}；{note}" if out.get('標註') else note
        out['用了規則'] = list(dict.fromkeys(list(out.get('用了規則') or []) + [R_UNKNOWN]))
    if out['status'] == 'ok' or not rule_on(R_GUESS):
        return out
    try:
        g = _guess_kb(sentences, out)
    except Exception:
        g = None
    return g or out

def _solve_base(sentences):
    out = _solve_kb(sentences)
    if out['status'] == 'ok' or not str(out.get('拒答原因') or '').startswith('解題器：insufficient'):
        return out
    try:
        adds, why = _zero_start_plan(sentences)
    except Exception:
        return out
    if adds is None:
        return out
    out2 = _solve_kb(list(sentences) + adds)
    if out2['status'] != 'ok' or num(out2.get('value')) is None or num(out2['value']) < 0:
        return out
    hit = [(w, a) for w, a in zip(why, adds) if any((f"{word(a['參數'][0])}/{word(a['參數'][1])}@0 = 0" in e for e in out2.get('方程') or []))] or list(zip(why, adds))
    note = '假設起始 0（降級表 #32）：' + '、'.join((w for w, _ in hit))
    out2['起始預設0'] = [w for w, _ in hit]
    out2['預設值'] = list(out2.get('預設值') or []) + [note]
    out2['標註'] = f"{out2['標註']}；{note}" if out2.get('標註') else note
    out2['註記'] = list(out2.get('註記') or []) + [note]
    out2['補句'] = list(out2.get('補句') or []) + [_one_line(a) for _, a in hit]
    return out2

def _solve_kb(sentences):
    out = _solve_once(sentences)
    if out['status'] == 'ok':
        grp = []
        for s in sentences:
            if s.get('概念') not in ('未讀', '定義'):
                _group_subjects(s, grp)
        if grp and (not out.get('知識')):
            w, x, s = grp[0]
            gap = _gap(s, f'缺知識：{x} 是一組（{w}），每組幾個沒有接進答案')
            r = {**out, 'status': 'refused', 'value': None, 'prefix': None, '拒答類': '缺知識', '缺口': [gap], '拒答原因': f'量詞組沒換算：{x}'}
            _teach_refused_safe(r)
            return r
        return out
    try:
        adds, used, gaps = _kb_plan(sentences)
    except Exception:
        return out
    if adds and (not gaps):
        out2 = _solve_once(list(sentences) + adds)
        if out2['status'] == 'ok':
            out2['知識'] = used
            rids = [x['_規則'] for x in adds if x.get('_規則')]
            if rids:
                out2['用了規則'] = list(dict.fromkeys(list(out2.get('用了規則') or []) + rids))
            out2['補句'] = [_one_line({'概念': '題內單位', '參數': x['參數']}) for x in adds]
            note = '用了知識：' + '；'.join(used)
            out2['標註'] = f"{out2['標註']}；{note}" if out2.get('標註') else note
            out2['註記'] = list(out2.get('註記') or []) + [note]
            return out2
    if gaps and out.get('拒答類') not in ('守門', '條件矛盾'):
        out['拒答類'] = '缺知識'
        out['缺口'] = gaps + [g for g in out.get('缺口') or [] if '缺知識' in (g.get('缺什麼') or '')]
        out['拒答原因'] = (out['拒答原因'] or '') + '；' + '；'.join((g['缺什麼'] for g in gaps[:2]))
        _teach_refused_safe(out)
    return out

def solve_trace(sentences):
    import copy
    got = {}

    def hook(b, xi, out):
        got.update(eqs=copy.deepcopy(b.eqs), query=copy.deepcopy(xi.get('q_low')), ledger={k: list(v) for k, v in b.ledger.items()}, unread=copy.deepcopy(b.unread), defaults=list(b.defaults), hyp=bool(b.hyp), label=dict(b.label))
    out = _solve_once(sentences, audit_hook=hook)
    return (out, got)

def _solve_once(sentences, *, audit_hook=None):
    b = Brain()
    out = {'status': 'refused', 'value': None, 'prefix': None, '未讀': [], '拒答原因': None, '方程': [], '拒答類': None, '缺口': [], '註記': []}
    ctx = {'phase': 'add'}
    xi = {}
    _TL.pu = b.punits
    try:
        texts = list(dict.fromkeys((s.get('原文') for s in sentences if s.get('原文') and s.get('出處') != '無')))
        b.problem_text = ' '.join(texts)
        b.problem_text_sents = texts
        for t in texts:
            b.problem_allow |= allowed_numbers(t)
        for s in sentences:
            a = s.get('參數', [])
            if s.get('概念') == '題內單位' and len(a) >= 3 and (num(a[1]) is not None) and (num(a[1]) > 0) and (a[0] not in NONE) and (a[2] not in NONE) and (provenance_check(s, b.problem_allow) is None):
                try:
                    b.punits.define(str(a[0]), num(a[1]), str(a[2]))
                except Exception:
                    pass
        b.all_tags = _all_time_tags(sentences)
        b._b17_refs = _b17_refcount(sentences)
        for s in sentences:
            b.add(s)
        b.finalize()
        ctx['phase'] = 'hyp'
        b.enter_hyp()
        ctx['phase'] = 'query'
        try:
            b._in_query = True
            q_raw = b.query_expr()
            b.per_unit_guard()
        finally:
            b._in_query = False
            b.leave_hyp()
        xi['q'] = q_raw
        q = b.lower_all(q_raw)
        for r0, z0, how in getattr(b, 'rounds', []):
            e0, need0 = closure(b.eqs, r0)
            v0 = Fraction(_solve_chain(b, e0, r0)['value']) if need0 else _eval(r0)
            v1 = Fraction(v0.numerator // v0.denominator) if how == 'floor' else Fraction(-(-v0.numerator // v0.denominator))
            b.eqs.append({'left': z0, 'right': str(v1), '句': None})
            b.notes.append(f'取整：{_fmt(v0)} → {how} → {_fmt(v1)}')
        xi['q_low'] = q
        eqs, need = closure(b.eqs, q)
        xi['eqs'] = eqs
        ctx.update(phase='solve', eqs=eqs, need=need)
        out['方程'] = [_show(e, b.label) for e in eqs]
        out['未讀'] = b.unread
        labels = [b.label.get(v, v) for v in need]
        ctx['hit'] = [i for i, u in enumerate(b.unread) if _mentions(u, labels)]
        hit = [b.unread[i] for i in ctx['hit']]
        if hit:
            raise Refuse('未讀跟所求有關', hit[0].get('原文') or '')
        if need and (not eqs):
            raise Refuse('資料不足', '所求變數沒有任何方程')
        if not need:
            if num(q) is None and (not isinstance(q, list)):
                raise Refuse('所求不明')
            val = _eval(q_raw)
            r = {'value': val, 'prefix': _tree_prefix(q_raw, {}), 'steps': []}
            pre = r['prefix']
        else:
            r = _solve_chain(b, eqs, q)
            if r.get('走法'):
                out['走法'] = r['走法']
                eqs = r.get('eqs', eqs)
                xi['eqs'] = eqs
            if r.get('無關'):
                out['與之無關'] = r['無關']
                b.notes.append(f"未知數先跑：答案與 {'、'.join(r['無關'])} 無關")
            val = Fraction(r['value'])
            pre = _tidy(r['prefix'])
            if isinstance(q_raw, list):
                alt = _compose_prefix(q_raw, eqs)
                if alt is not None:
                    chk = engine_value(alt)
                    if chk not in ('invalid', None) and Fraction(chk) == val:
                        pre = alt
        _nonnegative(b, eqs, need, r)
        _b11_after(b, eqs, need, r, q_raw, val)
        if getattr(b, '_b13_cents', False) and (val * 100).denominator != 1:
            raise Refuse('均分不成整分', f'每份 {_fmt(val)} 美元分不成整分')
        if not _a74_off('A1七十四時點錨'):
            qa = b.query[1].get('原文') or '' if b.query else ''
            ma = A74_ANCHOR_NOUN_RE.search(qa) or A74_ANCHOR_CLAUSE_RE.search(qa)
            if ma:
                raise Refuse('時點錨不支援', f'「{ma.group(0).strip()}」：程式腦沒有帳本快照，只會答現在的量（A1七十四）')
        if val < 0:
            qt = (b.query[1].get('原文') or '' if b.query else '').lower()
            if not re.search('\\b(loss|lose|lost|below zero|negative|deficit|owe|owes|debt)\\b', qt):
                raise Refuse('答案為負', f'{val}（問句沒說虧損／零下）')
        _lost_ok(b, eqs)
        wit = _b13_bound_guard(b, eqs, pre, sentences, val)
        if wit is not None:
            val, pre = (Fraction(wit[0]), wit[1])
        chk = engine_value(pre)
        if chk == 'invalid' or chk is None or Fraction(chk) != val:
            raise Refuse('前綴驗算不符', f'{pre} → {chk}')
        out.update(status='ok', value=_fmt(val), prefix=pre, 方程數=len(eqs), 未知數=len(need))
        if b.defaults:
            used = list(dict.fromkeys(b.defaults))
            out['預設值'] = used
            out['標註'] = '用了預設值：' + '；'.join(used)
        out['註記'] = list(dict.fromkeys(list(b.notes) + [f'用了預設值：{d}' for d in dict.fromkeys(b.defaults)]))
        _b13_unrelated_wages(b, sentences, pre)
        if getattr(b, 'b13_free_literals', None):
            out['免用字面'] = [_fmt(x) for x in dict.fromkeys(b.b13_free_literals)]
        if b.notes:
            amb = [x for x in out['註記'] if x.startswith('多義')]
            if amb:
                out['標註'] = '；'.join(([out['標註']] if out.get('標註') else []) + amb)
        if b.partition_plan is not None:
            out['整件計畫'] = b.partition_plan
    except Refuse as e:
        reason = e.reason
        if reason in ('所求不明', '找不到量', '所求加總找不到量') and b.unread:
            reason += f'（另有 {len(b.unread)} 句未讀）'
        out['拒答原因'] = reason + (f'：{e.detail}' if e.detail else '')
        out['拒答類'], out['缺口'] = _diagnose_safe(b, sentences, e.reason, e.detail, None, ctx)
    except gm.Refusal as e:
        out['拒答原因'] = f'解題器：{e.status}/{e.reason}'
        out['拒答類'], out['缺口'] = _diagnose_safe(b, sentences, '解題器', str(e.reason), e.status, ctx)
    out['未讀'] = b.unread
    if not out['方程']:
        out['方程'] = [_show(e, b.label) for e in b.eqs]
    _explain_safe(b, out, xi, sentences)
    if audit_hook is not None:
        try:
            audit_hook(b, xi, out)
        except Exception:
            pass
    _TL.pu = None
    return out

def _lost_ok(b, eqs):
    for f, l, k in b.lost_pairs:
        vals = []
        for v in (f, l):
            try:
                vals.append(Fraction(gm.comparison.solve(_plain(eqs), {}, v)['value']))
            except Exception:
                vals.append(None)
        if None not in vals and vals[1] > vals[0]:
            raise Refuse('條件矛盾', f'遺失為負：{k} 原本 {vals[0]}、剩下 {vals[1]}')

def _plain(eqs):
    return [{'left': e['left'], 'right': e['right']} for e in eqs]
OPS_ZH = {'add': '加', 'sub': '減', 'mul': '乘', 'div': '除'}

def _eval(e):
    if isinstance(e, list):
        a, c = (_eval(e[1]), _eval(e[2]))
        if e[0] == 'add':
            return a + c
        if e[0] == 'sub':
            return a - c
        if e[0] == 'mul':
            return a * c
        if c == 0:
            raise Refuse('除以零')
        return a / c
    n = num(e)
    if n is None:
        raise Refuse('所求不明', f'封閉式子裡有變數 {e}')
    return n

def _tree_prefix(e, vp):
    if isinstance(e, list):
        return f'{OPS_ZH[e[0]]} {_tree_prefix(e[1], vp)} {_tree_prefix(e[2], vp)}'
    n = num(e)
    if n is not None:
        return _lit(n)
    return vp[e]

def _compose_prefix(q_raw, eqs):
    vp = {}
    for v in sorted(_free(q_raw)):
        try:
            vp[v] = _tidy(gm.comparison.solve(_plain(eqs), {}, v)['prefix'])
        except (gm.Refusal, Exception):
            return None
    try:
        return _tree_prefix(q_raw, vp)
    except Exception:
        return None

def _solve_chain(b, eqs, q):
    try:
        return gm.comparison.solve(_plain(eqs), {}, q)
    except gm.Refusal as e:
        if e.status == gm.UNSUPPORTED and rule_on(R_UNKNOWN):
            got = _probe_free(b, eqs, q)
            if got is not None:
                return got
        if e.status != gm.INSUFFICIENT:
            raise
        first = e
    peqs, _ = closure(b.eqs, q, pinned=True)
    if peqs and len(peqs) < len(eqs):
        try:
            r = gm.comparison.solve(_plain(peqs), {}, q)
            r['走法'], r['eqs'] = ('釘子閉包', peqs)
            return r
        except gm.Refusal:
            pass
    got = project(eqs, q)
    if got is not None:
        return {'value': got[0], 'prefix': got[1], '走法': '線性組合投影', 'steps': []}
    if rule_on(R_UNKNOWN):
        got = _probe_free(b, eqs, q)
        if got is not None:
            return got
    raise first

def _tidy(prefix):
    out = []
    for t in prefix.split():
        if re.match('^-\\d+(/\\d+)?$', t):
            out.append('負號')
            t = t[1:]
        if re.match('^\\d+/\\d+$', t):
            a, c = t.split('/')
            out += ['除', a, c]
        else:
            out.append(t)
    return ' '.join(out)

def _fmt(v):
    return str(v.numerator) if v.denominator == 1 else str(v)

def _show(e, label):

    def f(x):
        if isinstance(x, list):
            return f"({f(x[1])} {dict(add='+', sub='-', mul='×', div='÷')[x[0]]} {f(x[2])})"
        return label.get(x, x) if isinstance(x, str) else str(x)
    return f"{f(e['left'])} = {f(e['right'])}"
_OPS_SHOW = {'add': '+', 'sub': '-', 'mul': '×', 'div': '÷'}

def _code(i):
    return 'abcdefghijklmnopqrstuvwxyz'[i % 26] + (str(i // 26) if i >= 26 else '')

def _vfmt(v):
    try:
        return gm.fmt.render(Fraction(v))
    except Exception:
        return _fmt(Fraction(v))

def _who_name(s, text):
    if s in (None, 'None', ''):
        return '（不指定主體）'
    m = re.match('^([^\\W\\d_]*\\d+:)(.+)$', s)
    if m:
        return m.group(1) + m.group(2)[:1].upper() + m.group(2)[1:]
    if re.fullmatch("[a-z][a-z'-]*", s) and (not re.search(f'(?<![A-Za-z]){re.escape(s)}(?![A-Za-z])', text or '')):
        return s[:1].upper() + s[1:]
    return s

def _item_name(i):
    return '量' if i in (None, 'None', '') else i

def _describe(v, label, ver, text):
    lab = label.get(v, v)
    if lab == '商':
        return '中間量（除法的商）'
    m = re.match('^單價/(.*)$', lab)
    if m:
        return f'{_item_name(m.group(1))} 的單價'
    m = re.match('^(.*)/(.*)@時段$', lab)
    if m:
        return f'{_who_name(m.group(1), text)} 的 {m.group(2)} 時長'
    m = re.match('^(.*)/(.*)@(目標)?(\\d+)$', lab)
    if not m:
        return lab
    s, i, goal, k = (m.group(1), m.group(2), m.group(3), int(m.group(4)))
    who, it = (_who_name(s, text), _item_name(i))
    sep = ' ' if re.search('[A-Za-z]', it) and it != '量' else ''
    tail = f"{sep}{it}{(' 數量' if sep else '')}" if it != '量' else '量'
    if goal:
        return f'{who} 的{tail}目標' + (f'（第 {k} 個）' if k > 1 else '')
    idx, total = ver.get(v, (k, None))
    if k == 0:
        return f'{who} 的{tail}' if total == 1 else f'{who} 一開始的{tail}'
    if total is not None and idx == total - 1:
        return f'{who} 現在的{tail}'
    return f'{who} 第 {k} 步後的{tail}'

def _ex(e, codes, top=True):
    if isinstance(e, list):
        op, x, y = e
        nx, ny = (num(x) if isinstance(x, str) else None, num(y) if isinstance(y, str) else None)
        if op == 'mul' and nx is not None and (nx.denominator == 1) and (nx > 0) and isinstance(y, str) and (y in codes):
            return f'{_vfmt(nx)}{codes[y]}'
        if op == 'mul' and ny is not None and (ny.denominator == 1) and (ny > 0) and isinstance(x, str) and (x in codes):
            return f'{_vfmt(ny)}{codes[x]}'
        if op == 'add' and ny is not None and (ny < 0):
            s = f'{_ex(x, codes, False)} - {_vfmt(-ny)}'
        else:
            s = f'{_ex(x, codes, False)} {_OPS_SHOW[op]} {_ex(y, codes, False)}'
        return s if top else f'({s})'
    n = num(e) if isinstance(e, str) else None
    if n is not None:
        return _vfmt(n) if n >= 0 or top else f'({_vfmt(n)})'
    return codes.get(e, str(e))

def _used_eqs(eqs, q):
    defs = {}
    for i, e in enumerate(eqs):
        if isinstance(e['left'], str) and num(e['left']) is None:
            defs.setdefault(e['left'], []).append(i)
    keep, seen, stack = (set(), set(), list(_free(q)))
    while stack:
        v = stack.pop()
        if v in seen:
            continue
        seen.add(v)
        d = defs.get(v)
        if not d or len(d) != 1:
            return list(range(len(eqs)))
        keep.add(d[0])
        stack.extend(_free(eqs[d[0]]['right']))
    return sorted(keep)

def _explain_safe(b, out, xi, sentences):
    try:
        _explain(b, out, xi, sentences)
    except Exception:
        for k in ('變數表', '方程_代號', '教學'):
            out.pop(k, None)

def _explain(b, out, xi, sentences):
    ver = {}
    for led in (b.ledger, b.hyp_ledger or {}):
        for key, vs in led.items():
            for j, v in enumerate(vs):
                ver.setdefault(v, (j, len(vs)))
    text = b.problem_text
    ok = out['status'] == 'ok'
    if ok:
        q = xi.get('q')
        eqs = xi.get('eqs') or []
        idx = _used_eqs(eqs, xi.get('q_low', q))
        shown = [eqs[i] for i in idx]
        order = []
        for e in shown:
            for side in (e['left'], e['right']):
                for v in _vars_in_order(side):
                    if v not in order:
                        order.append(v)
        for v in _vars_in_order(q):
            if v not in order:
                order.append(v)
    else:
        q = xi.get('q')
        eqs = xi.get('eqs') or b.eqs
        shown = list(eqs)
        order = [v for v in b.label]
    codes = {v: _code(i) for i, v in enumerate(order)}
    vals = {}
    if ok:
        plain = _plain(xi.get('eqs') or [])
        for v in order:
            try:
                vals[v] = Fraction(gm.comparison.solve(plain, {}, v)['value'])
            except Exception:
                vals[v] = None
    asked = set(_free(q)) if q is not None else set()
    table = []
    for v in order:
        row = {'代號': codes[v], '內部名': b.label.get(v, v), '說明': _describe(v, b.label, ver, text)}
        if ok:
            row['值'] = _vfmt(vals[v]) if vals.get(v) is not None else None
        if v in asked:
            row['所求'] = True
        table.append(row)
    lines = [f"{_ex(e['left'], codes)} = {_ex(e['right'], codes)}" for e in shown]
    if q is not None:
        lines.append(f'? = {_ex(q, codes)}   ← 所求')
    out['變數表'] = table
    out['方程_代號'] = lines
    if ok:
        out['教學'] = _teach_ok(table, shown, codes, q, out)
    else:
        _teach_refused(out)

def _vars_in_order(e):
    if isinstance(e, list):
        return _vars_in_order(e[1]) + _vars_in_order(e[2])
    if isinstance(e, str) and num(e) is None:
        return [e]
    return []

def _teach_ok(table, shown, codes, q, out):
    rows = {r['代號']: r for r in table}
    defs = {}
    extra = []
    for e in shown:
        if isinstance(e['left'], str) and e['left'] in codes and (e['left'] not in defs):
            defs[e['left']] = e['right']
        else:
            extra.append(e)
    parts = []
    inv = {c: v for v, c in codes.items()}
    for r in table:
        c = r['代號']
        s = f"{c}＝{r['說明']}"
        rhs = defs.get(inv[c])
        if rhs is not None and (not (isinstance(rhs, str) and num(rhs) is not None)):
            s += f'＝{_ex(rhs, codes)}'
        s += f"＝{(r['值'] if r.get('值') is not None else '（不定）')}"
        parts.append(s)
    lines = []
    if parts:
        n = min(3, len(parts))
        size = -(-len(parts) // n)
        for k in range(0, len(parts), size):
            lines.append(('設 ' if not lines else '') + '；'.join(parts[k:k + size]))
    else:
        lines.append('這題不用設未知數，題目數字直接代入。')
    if extra:
        lines.append('另外的關係：' + '；'.join((f"{_ex(e['left'], codes)}＝{_ex(e['right'], codes)}" for e in extra[:3])))
    qs = _ex(q, codes) if q is not None else '?'
    ask = next((r['說明'] for r in table if r.get('所求')), None) if q is not None and (not isinstance(q, list)) else None
    lines.append(f"所求{('（' + ask + '）' if ask else '')}＝{qs}＝{out['value']}")
    lines.append(f"程式腦前綴：{out['prefix']}（規則樹驗算＝{out['value']}）")
    return lines

def _teach_refused(out):
    table = out.get('變數表') or []
    parts = [f"{r['代號']}＝{r['說明']}" for r in table]
    lines = []
    if parts:
        size = -(-len(parts) // min(3, len(parts)))
        for k in range(0, len(parts), size):
            lines.append(('已設 ' if not lines else '') + '；'.join(parts[k:k + size]))
    else:
        lines.append('還沒建立任何變數。')
    lines.append(f"卡在：{out.get('拒答原因') or '（未說明）'}")
    gaps = [g.get('缺什麼') for g in out.get('缺口') or [] if g.get('缺什麼')]
    if gaps:
        lines.append('缺口：' + '；'.join(gaps[:2]))
    out['教學'] = lines

def _teach_refused_safe(out):
    try:
        if '變數表' in out:
            for r in out['變數表']:
                r.pop('值', None)
            _teach_refused(out)
    except Exception:
        out.pop('教學', None)
