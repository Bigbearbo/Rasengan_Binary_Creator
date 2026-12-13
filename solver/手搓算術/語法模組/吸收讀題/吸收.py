# -*- coding: utf-8 -*-
import collections
import hashlib
import json
import random
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
INFO = MOD / '資訊句'
sys.path.insert(0, str(MOD / '讀法收割'))
sys.path.insert(0, str(INFO))
import 收割 as H
import 解析 as P
import 程式腦 as B
WHO = 'Claude子代理（吸收DeepSeek）'
DATA = HERE / '資料_1577.json'
ANS = Path('__internal__/視窗AI(APP)用\\TRAIN未解_答案_離線驗收用_W70_20261125.jsonl')
KB = MOD / '知識庫'
MIN_OCC, MIN_PROB, MIN_PREC = (3, 2, 0.95)
import os
if os.environ.get('吸收_門檻'):
    MIN_PREC = float(os.environ['吸收_門檻'])
_SUF = '' if MIN_PREC == 0.95 else f'_門檻{MIN_PREC}'
OUT = HERE / f'吸收結果_20261126{_SUF}.json'
RULES_OUT = HERE / f'骨架規則_20261126{_SUF}.json'
LINE_RE = re.compile('^(.+\\))\\.?\\s+"(.*)"\\s+#(\\d+)\\s*$')
DROP = {'a', 'an', 'the'}
PRON = {'he', 'she', 'they', 'him', 'them', 'i', 'we', 'you', 'me', 'us'}
POSS = {'his', 'her', 'their', 'its', 'my', 'your', 'our'}
NAMEBAD = {'there', 'the', 'a', 'an', 'each', 'every', 'how', 'if', 'what', 'one', 'it', 'this', 'that', 'his', 'her', 'their', 'in', 'on', 'at', 'after', 'before', 'when', 'some', 'all', 'then', 'she', 'he', 'they', 'i', 'we', 'you', 'during', 'for', 'over', 'while', 'since', 'last', 'next', 'next', 'by', 'with', 'from', 'to', 'as', 'and', 'but', 'so', 'once', 'today', 'finally', 'also', 'however', 'meanwhile', 'later', 'now', 'ms', 'mr', 'mrs', 'dr', 'given', 'because', 'although', 'out', 'of', 'half', 'twice', 'both', 'his', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'these', 'those', 'many', 'most', 'only', 'unfortunately', 'altogether', 'together', 'yesterday', 'tomorrow', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'january', 'february', 'march', 'april', 'june', 'july', 'august', 'september', 'october', 'november', 'december'}
STOP = {'in', 'on', 'of', 'to', 'for', 'with', 'at', 'from', 'than', 'as', 'by', 'into', 'per', 'each', 'every', 'more', 'fewer', 'less', 'about', 'over', 'under', 'left', 'total', 'away', 'out', 'up', 'off', 'time', 'many', 'much', 'and', 'or', 'but', 'if', 'how', 'what', 'which', 'who', 'that', 'this', 'these', 'those', 'it', 'there', 'be', 'have', 'do', 'will', 'would', 'can', 'could', 'should', 'some', 'all', 'other', 'another', 'same', 'twice', 'half', 'as', 'then', 'so', 'also', 'not', 'only', 'altogether', 'together', 'both', 'than', 'after', 'before', 'when', 'while', 'until', 'during', 'is', 'are', 'was', 'were', 'has', 'had', 'did', 'does', 'many', 'most', 'rest', 'remaining', 'his', 'her', 'their', 'its', '$', '%', 'percent', 'times', 'once'}
TIMEW = H.TIMEW
NUMWORDS = set(H.NUMW) | {'half', 'twice', 'thrice', 'double', 'triple', 'quadruple', 'quarter', 'third', 'fourth', 'fifth', 'dozen', 'pair', 'couple', 'once', 'percent', 'hundred', 'thousand', 'million', 'tenth', 'eighth', 'sixth', 'seventh', 'ninth', 'score', 'every other', 'triple', 'halves', 'thirds'}
MULT_WORDS = {'half', 'twice', 'thrice', 'double', 'triple', 'quadruple', 'quarter', 'third', 'fourth', 'fifth', 'once', 'tenth', 'sixth', 'eighth', 'halve'}
ARITH = {'add', 'sub', 'mul', 'div', 'neg'}
RESERVED = H.RESERVED | {'?'}
TIME_END = {'start', '-', 'now'}

def frac(x):
    if x is None:
        return None
    s = str(x).strip().replace(',', '').replace('$', '')
    if not re.fullmatch('-?\\d+(\\.\\d+)?(/\\d+)?', s):
        return None
    try:
        return Fraction(s)
    except (ValueError, ZeroDivisionError):
        return None

def fstr(v):
    v = Fraction(v)
    return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'

def split_ids(ids):
    tr, te = ([], [])
    for i in ids:
        h = int(hashlib.sha1((i + '#344').encode()).hexdigest(), 16)
        (te if h % 5 == 0 else tr).append(i)
    return (tr, te)

def unitset():
    us = set()
    kb = json.loads((KB / '換算.json').read_text(encoding='utf-8'))
    for e in kb['換算']:
        for w in e.get('詞', []):
            if re.fullmatch('[a-z]+', w or ''):
                us.add(H.lem(w))
        un = (e.get('換算') or {}).get('單位')
        if un and re.fullmatch('[a-z]+', un):
            us.add(H.lem(un))
    us |= {'dollar', 'cent', 'hour', 'minute', 'second', 'day', 'week', 'month', 'year', 'mile', 'meter', 'foot', 'inch', 'pound', 'ounce', 'gallon', 'liter', 'kilogram', 'gram', 'yard', 'kilometer', 'centimeter', 'cup', 'quart', 'pint', 'ton', 'acre', 'mph'}
    return us - {'time', 'piece', 'box', 'bag', 'pack', 'page'}
US = None
PIECE_RE = re.compile('"[^"]*"|[()\\[\\],]|[^()\\[\\],"]+')

def pieces(info):
    out = []
    for m in PIECE_RE.finditer(info.strip().rstrip('.')):
        t = m.group(0)
        if t in '()[],':
            out.append(t)
        else:
            t = t.strip()
            if t:
                out.append(t)
    return out

def heads_of(ps):
    return [ps[k] for k in range(len(ps) - 1) if ps[k + 1] == '(' and ps[k] not in '()[],']

def canon_line(ps):
    q = []
    for t in ps:
        v = frac(t)
        if v is not None:
            q.append(fstr(v))
        elif t.startswith('"'):
            q.append('〈標籤〉')
        else:
            q.append(re.sub('\\s+', ' ', t.lower()))
    if q and q[0] != 'ask' and (len(q) >= 2) and (q[-1] == ')') and (q[-2] in TIME_END):
        q[-2] = '〈時點〉'
    return ''.join(q)

def canon_set(lines_ps):
    return tuple(sorted((canon_line(p) for p in lines_ps)))

def parse_problem_lines(lines):
    by = collections.defaultdict(list)
    for ln in lines:
        m = LINE_RE.match(ln.strip())
        if not m:
            continue
        info, n = (m.group(1), int(m.group(3)))
        if info.startswith(('skip', 'unread(', '未讀（')):
            by[n]
            continue
        by[n].append(pieces(info))
    return by
_TOKC = {}
_RAW = {}

def norm(sentence, known_names=frozenset()):
    ck = (sentence, known_names)
    if ck in _TOKC:
        return _TOKC[ck]
    out = []
    if sentence not in _RAW:
        _RAW[sentence] = H.toks(sentence)
    T = _RAW[sentence]
    for k, t in enumerate(T):
        w, l, pos = (t['w'], t['l'], t['pos'])
        lw = w.lower()
        if lw in DROP:
            continue
        if t['val'] is not None and (not (lw == 'one' and k + 1 < len(T) and (T[k + 1]['l'] in ('of',)))):
            out.append({'typ': '數', 'key': '〈數〉', 'lem': l, 'w': w, 'val': t['val'], 'pos': pos})
            continue
        if w in ('$',):
            out.append({'typ': '符', 'key': '$', 'lem': '$', 'w': w, 'val': None, 'pos': pos})
            continue
        if pos == '符號':
            out.append({'typ': '符', 'key': w, 'lem': w, 'w': w, 'val': None, 'pos': pos})
            continue
        if w[:1].isupper() and lw in TIMEW:
            out.append({'typ': '字', 'key': lw, 'lem': lw, 'w': w, 'val': None, 'pos': 'n'})
            continue
        if w[:1].isupper() and lw not in NAMEBAD and (pos in ('其他', 'n')) and (k > 0 or pos == '其他' or lw in known_names or (pos == 'n' and l == lw)):
            out.append({'typ': '名', 'key': '〈名〉', 'lem': lw, 'w': w, 'val': None, 'pos': pos})
            continue
        if lw in PRON:
            out.append({'typ': '代', 'key': '〈代〉', 'lem': lw, 'w': w, 'val': None, 'pos': pos})
            continue
        if lw in POSS:
            out.append({'typ': '所', 'key': '〈所〉', 'lem': lw, 'w': w, 'val': None, 'pos': pos})
            continue
        key = lw if pos in ('v', '助') else l
        out.append({'typ': '字', 'key': key, 'lem': l, 'w': w, 'val': None, 'pos': pos})
    for t in out:
        w, l = (t['w'].lower(), t['lem'])
        if t['typ'] == '字' and t['pos'] == 'v':
            tense = '原' if w == l else '進' if w.endswith('ing') else '現' if w.endswith('s') and (not l.endswith('s')) else '過'
            t['vk'] = f'{l}@{tense}'
        else:
            t['vk'] = None
        t['noise'] = t['typ'] == '所' or (t['typ'] == '字' and t['pos'] not in ('v', '助', '符號') and (t['key'] not in FUNC) and (l not in US) and (l not in TIMEW) and (l not in NUMWORDS))
    _TOKC[ck] = out
    return out
FUNC = {'of', 'than', 'as', 'per', 'each', 'every', 'for', 'more', 'less', 'fewer', 'times', 'time', 'left', 'total', 'how', 'many', 'much', 'not', 'no', 'if', 'then', 'after', 'before', 'remaining', 'rest', 'other', 'another', 'some', 'all', 'both', 'twice', 'half', 'altogether', 'together', 'what', 'which', 'who', 'to', 'from', 'and', 'or', 'but', 'it', 'them', 'each', 'than', 'same', 'only', 'again', 'still', 'already', 'now', 'until', 'when', 'while', 'since', 'so', 'because', 'too', 'extra', 'additional', 'twice', 'thrice', 'double', 'triple', 'percent', 'off', 'up', 'away', 'out', 'back', 'one', 'first', 'second', 'last', 'next', 'previous', 'original', 'remainder', 'there', 'this', 'that', 'these', 'those', 'average', 'difference', 'sum', 'combined', 'whole', 'entire', 'full', 'week', 'day', 'year', 'month', 'hour', 'minute', 'between', 'among', 'among', 'with', 'without', 'by', 'into', 'over', 'under', 'older', 'younger', 'taller', 'shorter', 'heavier', 'lighter', 'longer', 'cheaper', 'expensive', 'most', 'least', 'cost', 'price', 'profit', 'change', 'save', 'spend', 'earn', 'pay', 'buy', 'sell', 'give', 'get', 'need', 'old', 'age', 'ago', 'later', 'will', 'would', 'can', 'could', 'should', 'must', 'per', 'rate', 'speed', 'equally', 'evenly', 'split', 'share', 'dozen', 'pair', '?', '$', '%'}
CORE = {'$', '%', '?', 'how', 'many', 'much', 'more', 'less', 'fewer', 'than', 'times', 'time', 'each', 'every', 'per', 'half', 'twice', 'left', 'total', 'of', 'not', 'had', 'has', 'have', 'will', 'as', 'if', 'remaining', 'rest', 'all', 'some', 'other', 'another', 'altogether', 'older', 'younger', 'taller', 'shorter', 'cost', 'costs', 'for', 'to', 'from', 'off', 'percent', 'double', 'triple', 'thrice', 'quarter', 'third', 'dozen', 'average', 'what', 'is', 'are', 'was', 'were', 'there', 'after', 'before', 'then', 'only', 'first'}
CLAUSE_CONJ = {'and', 'but', 'while', 'so', 'then', 'because', 'although', 'though', 'whereas', 'after', 'before', 'if', 'when', 'since', 'until'}

def clauses(toks):
    cuts, lo = ([], 0)
    n = len(toks)
    for i, t in enumerate(toks):
        k = t['key']
        if k in (',', ';', ':', '!') or (k == '.' and i == n - 1):
            if i > lo:
                cuts.append((lo, i))
            lo = i + 1
            continue
        if k in CLAUSE_CONJ and i > lo and (i + 1 < n) and (toks[i + 1]['typ'] in ('名', '代') or toks[i + 1]['key'] == 'then'):
            cuts.append((lo, i))
            lo = i
    if lo < n:
        cuts.append((lo, n))
    return [c for c in cuts if c[1] > c[0]]

def chunk_tokens(toks, cl, a, b):
    return [t for k in range(a, b) for t in toks[cl[k][0]:cl[k][1]]]

def anchors(toks, ps, every=False):
    num, word = ([], [])
    for k, a in enumerate(ps):
        if a in '()[],' or (k + 1 < len(ps) and ps[k + 1] == '(') or a.startswith('"') or (a in RESERVED):
            continue
        v = frac(a)
        if v is not None:
            for i, t in enumerate(toks):
                if t['typ'] == '數' and (t['val'] == v or t['val'] == -v or t['val'] == v * 100):
                    num.append(i)
                    break
            continue
        lw = [H.lem(w) for w in a.lower().split()]
        for i in range(len(toks) - len(lw) + 1):
            if [s['lem'] for s in toks[i:i + len(lw)]] == lw:
                word.append(i)
                if not every:
                    break
    return (num, word)

def assign(toks, cl, lines_ps):
    out = [[] for _ in cl]

    def which(i):
        for k, (lo, hi) in enumerate(cl):
            if lo <= i < hi:
                return k
        return len(cl) - 1
    qk = next((j for j, (lo, hi) in enumerate(cl) if any((toks[x]['key'] in ('?', 'how', 'what') for x in range(lo, hi)))), None)
    for ps in lines_ps:
        num, word = anchors(toks, ps, every=True)
        if ps and ps[0] == 'ask' and (qk is not None):
            k = qk
        elif num:
            k = which(num[0])
        elif word:
            k = max((which(i) for i in word))
        elif ps and ps[0] == 'ask':
            k = next((j for j, (lo, hi) in enumerate(cl) if any((toks[x]['key'] in ('?', 'how', 'what') for x in range(lo, hi)))), len(cl) - 1)
        else:
            k = len(cl) - 1
        out[k].append(ps)
    return out

def problem_names(sents):
    names = set()
    for s in sents:
        for k, t in enumerate(H.toks(s)):
            if k > 0 and t['w'][:1].isupper() and (t['pos'] in ('其他', 'n')) and (t['w'].lower() not in NAMEBAD):
                names.add(t['w'].lower())
    return frozenset(names)
OBJPOS = {'have': 1, 'change': 1, 'differ': 2, 'times': 2, 'rate': 1, 'price': 0, 'partof': 2, 'transfer': 2, 'each': 1, 'cost': 1, 'buy': 1, 'sell': 1, 'quantity': 1, 'goal': 1, 'share': 2}

def top_args(ps):
    i = 0
    if len(ps) > 2 and ps[0] == 'ask' and (ps[1] == '('):
        i = 2
    if i + 1 >= len(ps) or ps[i + 1] != '(':
        return (None, [])
    head = ps[i]
    args, depth, cur = ([], 0, [])
    for t in ps[i + 2:]:
        if t in '([':
            depth += 1
            cur.append(t)
        elif t in ')]':
            if depth == 0:
                args.append(cur)
                break
            depth -= 1
            cur.append(t)
        elif t == ',' and depth == 0:
            args.append(cur)
            cur = []
        else:
            cur.append(t)
    return (head, [a[0] if len(a) == 1 else None for a in args])

class Ctx:

    def __init__(self):
        self.person = None
        self.obj = None
        self.subj = None

    def see_sentence(self, toks):
        for t in toks:
            if t['typ'] == '名':
                self.person = t['lem']

    def see_lines(self, lines_ps):
        for ps in lines_ps:
            h, args = top_args(ps)
            k = OBJPOS.get(h)
            if k is not None and k < len(args) and args[k] and (frac(args[k]) is None) and (args[k] not in RESERVED):
                self.obj = args[k].lower()
            if k is not None and k != 0 and args and args[0] and (frac(args[0]) is None) and (args[0] not in RESERVED):
                self.subj = args[0].lower()

def align(toks, lines_ps, ctx):
    slot = [None] * len(toks)
    labels = {}
    cnt = collections.Counter()

    def new(kind):
        cnt[kind] += 1
        lab = f'{kind}{cnt[kind]}'
        labels[lab] = kind
        return lab
    for i, t in enumerate(toks):
        if t['typ'] == '數':
            slot[i] = new('數')

    def word_slot(a):
        words = a.lower().split()
        lw = [H.lem(w) for w in words]
        found = None
        for i in range(len(toks) - len(lw) + 1):
            seg = toks[i:i + len(lw)]
            if all((s['typ'] in ('字', '名') for s in seg)) and ([s['lem'] for s in seg] == lw or [s['w'].lower() for s in seg] == words):
                found = i
                break
        if found is None:
            return None
        span = range(found, found + len(lw))
        if slot[found] not in (None, '') and (not slot[found].startswith('數')) and all((slot[j] == '' for j in span[1:])) and (found + len(lw) == len(toks) or slot[found + len(lw)] != ''):
            return slot[found]
        if any((slot[j] is not None for j in span)):
            return None
        seg = toks[found:found + len(lw)]
        if all((s['typ'] == '名' for s in seg)):
            kind = '人'
        elif len(lw) == 1 and lw[0] in TIMEW:
            kind = '時'
        elif len(lw) == 1 and lw[0] in US:
            kind = '單位'
        else:
            inner = seg[1:-1]
            if any((s['lem'] in STOP and (not (s in inner and s['lem'] == 'of')) or (s['pos'] in ('v', '助') and (not (s is not seg[-1] and s['w'].lower().endswith('ing')))) for s in seg)):
                return None
            kind = '物'
        lab = new(kind)
        L = len(lw)
        for i in range(len(toks) - L + 1):
            if [s['lem'] for s in toks[i:i + L]] == [s['lem'] for s in seg] and all((slot[j] is None for j in range(i, i + L))):
                slot[i] = lab
                for j in range(i + 1, i + L):
                    slot[j] = ''
        return lab
    watoms = set()
    for ps in lines_ps:
        for k, a in enumerate(ps):
            if a in '()[],' or (k + 1 < len(ps) and ps[k + 1] == '(') or a.startswith('"') or (a in RESERVED) or (frac(a) is not None):
                continue
            watoms.add(a)
    for a in sorted(watoms, key=lambda x: (-len(x.split()), x)):
        word_slot(a)
    tpl = []
    for ps in lines_ps:
        out = []
        for k, a in enumerate(ps):
            if a in '()[],' or (k + 1 < len(ps) and ps[k + 1] == '(') or a.startswith('"') or (a in RESERVED):
                out.append(a)
                continue
            v = frac(a)
            if v is not None:
                hit = None
                for i, t in enumerate(toks):
                    if t['typ'] != '數':
                        continue
                    if t['val'] == v:
                        hit = ('〈' + slot[i] + '〉', i)
                        break
                if hit is None:
                    for i, t in enumerate(toks):
                        if t['typ'] != '數':
                            continue
                        if v < 0 and t['val'] == -v:
                            hit = ('-〈' + slot[i] + '〉', i)
                            break
                        nxt = toks[i + 1]['key'] if i + 1 < len(toks) else None
                        if nxt in ('%', 'percent') and t['val'] == v * 100:
                            hit = ('〈' + slot[i] + '〉/100', i)
                            break
                out.append(hit[0] if hit else fstr(v))
                continue
            lab = word_slot(a)
            if lab:
                out.append('〈' + lab + '〉')
                continue
            al = a.lower()
            if ctx.person and al == ctx.person:
                out.append('〈前文人〉')
            elif ctx.subj and al == ctx.subj:
                out.append('〈前文主〉')
            elif ctx.obj and al == ctx.obj:
                out.append('〈前文物〉')
            else:
                out.append(a.lower())
        tpl.append(tuple(out))
    S = [i for i in range(len(toks)) if slot[i] is not None or is_bad(toks[i])]
    if not S:
        return None
    lo, hi = (min(S), max(S))
    subj = next((i for i in range(lo) if toks[i]['typ'] in ('名', '代')), None)
    if subj is not None:
        lo = subj
    while hi + 1 < len(toks) and slot[hi + 1] == '':
        hi += 1
    fine, coarse, cls, verbs = ([], [], [], [])
    for i, t in enumerate(toks):
        if i < lo or i > hi:
            continue
        if slot[i] == '':
            continue
        if slot[i]:
            e = '〈' + slot[i] + '〉'
            fine.append(e)
            coarse.append(e)
            cls.append(e)
            continue
        if t['typ'] == '名':
            for x in (fine, coarse, cls):
                x.append('〈名〉')
            continue
        fine.append(t['key'])
        if t['noise']:
            if not coarse or coarse[-1] != '〈…〉':
                coarse.append('〈…〉')
            if not cls or cls[-1] != '〈…〉':
                cls.append('〈…〉')
            continue
        if t['vk']:
            coarse.append(t['vk'])
            cls.append('〈動〉')
            verbs.append(t['vk'])
            continue
        coarse.append(t['key'])
        cls.append(t['key'])
    ren, c2 = ({}, collections.Counter())
    for e in fine:
        m = re.fullmatch('〈(數|人|物|單位|時)(\\d+)〉', e)
        if m and e not in ren:
            c2[m.group(1)] += 1
            ren[e] = f'〈{m.group(1)}{c2[m.group(1)]}〉'

    def rn(x):
        return re.sub('〈(數|人|物|單位|時)\\d+〉', lambda m: ren.get(m.group(0), m.group(0)), x)
    fine = tuple((rn(e) for e in fine))
    coarse = tuple((rn(e) for e in coarse))
    cls = tuple((rn(e) for e in cls))
    ult = []
    for e in cls:
        keep = e.startswith('〈') and e not in ('〈動〉', '〈…〉')
        if keep or e in CORE:
            ult.append(e)
        elif not ult or ult[-1] != '〈…*〉':
            ult.append('〈…*〉')
    tpl = tuple(sorted((tuple((rn(x) for x in ps)) for ps in tpl)))
    return (fine, coarse, cls, tuple(verbs), tpl, tuple(ult))
ELEM_RE = re.compile('^〈(數|人|物|單位|時)(\\d+)〉$')

def compile_skel(sk):
    out = []
    for e in sk:
        m = ELEM_RE.match(e)
        if m:
            out.append((m.group(1), m.group(1) + m.group(2)))
        elif e == '〈名〉':
            out.append(('名', None))
        elif e == '〈詞〉':
            out.append(('詞', None))
        elif e == '〈…〉':
            out.append(('雜', None))
        elif e == '〈…*〉':
            out.append(('雜2', None))
        elif e == '〈動〉':
            out.append(('動', None))
        elif '@' in e:
            out.append(('vk', e))
        else:
            out.append(('字', e))
    return out

def match(cs, toks):
    n = len(toks)

    def rec(i, j, b):
        if i == len(cs):
            return b if j == n else None
        kind, x = cs[i]
        if kind == '字':
            if j < n and toks[j]['key'] == x:
                return rec(i + 1, j + 1, b)
            return None
        if j >= n:
            return None
        t = toks[j]
        if kind == 'vk':
            return rec(i + 1, j + 1, b) if t['vk'] == x else None
        if kind == '動':
            if not t['vk']:
                return None
            return rec(i + 1, j + 1, {**b, '_v': b.get('_v', ()) + (t['vk'],)})
        if kind == '雜2':
            for L in range(1, 11):
                tt = toks[j + L - 1] if j + L <= n else None
                if tt is None or tt['typ'] == '數' or tt['key'] in CORE or is_bad(tt):
                    break
                r = rec(i + 1, j + L, b)
                if r is not None:
                    return r
            return None
        if kind == '雜':
            for L in range(1, 9):
                if j + L > n or not toks[j + L - 1]['noise']:
                    break
                r = rec(i + 1, j + L, b)
                if r is not None:
                    return r
            return None
        if kind == '名':
            return rec(i + 1, j + 1, b) if t['typ'] == '名' else None
        if kind == '詞':
            ok = t['typ'] == '字' and t['pos'] == 'n' and (t['lem'] not in US) and (t['lem'] not in TIMEW) and (t['lem'] not in NUMWORDS) and (t['lem'] not in STOP)
            return rec(i + 1, j + 1, b) if ok else None
        if kind == '數':
            if t['typ'] != '數':
                return None
            if x in b and b[x] != t['val']:
                return None
            return rec(i + 1, j + 1, {**b, x: t['val']})
        if kind == '人':
            for L in (3, 2, 1):
                seg = toks[j:j + L]
                if len(seg) < L or any((s['typ'] != '名' for s in seg)):
                    continue
                val = ' '.join((s['lem'] for s in seg))
                if x in b and b[x] != val:
                    continue
                r = rec(i + 1, j + L, {**b, x: val})
                if r is not None:
                    return r
            return None
        if kind == '單位':
            if t['typ'] != '字' or t['lem'] not in US or (x in b and b[x] != t['lem']):
                return None
            return rec(i + 1, j + 1, {**b, x: t['lem']})
        if kind == '時':
            if t['typ'] != '字' or t['lem'] not in TIMEW or (x in b and b[x] != t['lem']):
                return None
            return rec(i + 1, j + 1, {**b, x: t['lem']})
        for L in (1, 2, 3, 4):
            seg = toks[j:j + L]
            if len(seg) < L or any((s['typ'] != '字' or (s['lem'] in STOP and (not (0 < k < L - 1 and s['lem'] == 'of'))) or (s['pos'] in ('v', '助', '符號') and (not (k < L - 1 and s['w'].lower().endswith('ing')))) for k, s in enumerate(seg))):
                if len(seg) == L and seg[-1]['lem'] == 'of':
                    continue
                break
            val = ' '.join((s['lem'] for s in seg))
            if x in b and b[x] != val:
                continue
            r = rec(i + 1, j + L, {**b, x: val})
            if r is not None:
                return r
        return None
    return rec(0, 0, {})

def fill(tpl, b, ctx):
    lines = []
    for ps in tpl:
        out = []
        for a in ps:
            m = re.fullmatch('(-?)〈(數\\d+)〉(/100)?', a)
            if m:
                if m.group(2) not in b:
                    return None
                v = b[m.group(2)]
                if m.group(1):
                    v = -v
                if m.group(3):
                    v = v / 100
                out.append(fstr(v))
                continue
            m = re.fullmatch('〈((?:人|物|單位|時)\\d+)〉', a)
            if m:
                if m.group(1) not in b:
                    return None
                out.append(b[m.group(1)])
                continue
            if a == '〈前文人〉':
                if not ctx.person:
                    return None
                out.append(ctx.person)
                continue
            if a == '〈前文主〉':
                if not ctx.subj:
                    return None
                out.append(ctx.subj)
                continue
            if a == '〈前文物〉':
                if not ctx.obj:
                    return None
                out.append(ctx.obj)
                continue
            out.append(a)
        lines.append(out)
    return lines

def render(ps):
    s = ''
    for k, t in enumerate(ps):
        if t == ',':
            s += ', '
        else:
            s += t
    return s

class Rule:
    __slots__ = ('id', 'skel', 'level', 'tpl', 'cs', 'lits', 'nnum', 'occ', 'probs', 'hits', 'right', 'swap', 'layer', 'examples', 'consts', 'ok', 'verbs', 'lit')

def layer_of(tpl, skel):
    hs = set()
    consts = []
    for ps in tpl:
        hs |= set(heads_of(ps))
        for k, a in enumerate(ps):
            v = frac(a)
            if v is not None and v not in (0, 1):
                consts.append(fstr(v))
    if hs & ARITH:
        return ('組合', consts)
    if consts:
        lit = [e for e in skel if not e.startswith('〈')]
        if any((w in MULT_WORDS for w in lit)):
            return ('句型', consts)
        return ('知識', consts)
    return ('句型', consts)

def clause_iter(ids, D):
    for pid in ids:
        d = D[pid]
        ctx = Ctx()
        for n, s in enumerate(d['句'], 1):
            toks = norm(s, d['名'])
            cl = clauses(toks)
            L0 = d['行'].get(n, [])
            grp = list(range(len(cl)))

            def ci_of(i):
                return next((k for k, (lo, hi) in enumerate(cl) if lo <= i < hi), None)
            for ps in L0:
                if ps and ps[0] == 'ask':
                    continue
                num, word = anchors(toks, ps)
                ks = [ci_of(i) for i in num + word]
                ks = [k for k in ks if k is not None]
                if len(set(ks)) > 1:
                    a, b = (min(ks), max(ks))
                    g = grp[a]
                    for k in range(a, b + 1):
                        old = grp[k]
                        grp = [g if x == old else x for x in grp]
            chunks = []
            for k, (lo, hi) in enumerate(cl):
                if chunks and grp[k] == grp[k - 1]:
                    chunks[-1][1] = k + 1
                else:
                    chunks.append([k, k + 1])
            ctoks = [chunk_tokens(toks, cl, a, b) for a, b in chunks]
            flat = [t for c in ctoks for t in c]
            spans, pos = ([], 0)
            for c in ctoks:
                spans.append((pos, pos + len(c)))
                pos += len(c)
            parts = assign(flat, spans, L0)
            for ab, ct, L in zip(chunks, ctoks, parts):
                yield (pid, n, s, tuple(ab), ct, L, ctx)
                ctx.see_sentence(ct)
                ctx.see_lines(L)

def build_rules(train_ids, D):
    occ = collections.defaultdict(lambda: collections.defaultdict(list))
    for pid, n, s, ci, ct, L, ctx in clause_iter(train_ids, D):
        r = align(ct, L, ctx)
        if r is None:
            continue
        fine, coarse, cls, verbs, tpl, ult = r
        occ['細', fine][tpl].append((pid, n, verbs))
        if coarse != fine:
            occ['粗', coarse][tpl].append((pid, n, verbs))
        if cls != coarse:
            occ['類', cls][tpl].append((pid, n, verbs))
            occ['任', cls][tpl].append((pid, n, verbs))
        if ult != cls:
            occ['極', ult][tpl].append((pid, n, verbs))
    rules = []
    for (lev, sk), tp in occ.items():
        grp = collections.defaultdict(list)
        for t, w in tp.items():
            grp[tuple(sorted((canon_line(list(ps)) for ps in t)))].append((t, w))
        best = max(grp.values(), key=lambda g: sum((len(w) for _, w in g)))
        tpl = max(best, key=lambda tw: len(tw[1]))[0]
        where = [x for _, w in best for x in w]
        if len(where) < MIN_OCC or len({p for p, _, _ in where}) < MIN_PROB:
            continue
        r = Rule()
        r.skel, r.level, r.tpl = (sk, lev, tpl)
        r.cs = compile_skel(sk)
        r.lits = frozenset((e for e in sk if not e.startswith('〈') or e in ('〈代〉',)))
        r.nnum = sum((1 for e in sk if e.startswith('〈數')))
        r.occ = len(where)
        r.probs = len({p for p, _, _ in where})
        r.verbs = frozenset((v for _, _, v in where)) if lev == '類' else None
        r.layer, r.consts = layer_of(tpl, sk)
        rules.append(r)
    return rules

def rmatch(r, toks):
    b = match(r.cs, toks)
    if b is None:
        return None
    if r.verbs is not None and b.get('_v', ()) not in r.verbs:
        return None
    return b

class Index:

    def __init__(self, rules, freq):
        self.by = collections.defaultdict(list)
        self.nolit = []
        for r in rules:
            ls = [w for w in r.lits]
            if not ls:
                self.nolit.append(r)
                continue
            w = min(ls, key=lambda x: freq.get(x, 0))
            self.by[w].append(r)

    def cands(self, toks):
        keys = {t['key'] for t in toks} | {t['vk'] for t in toks if t['vk']}
        nn = sum((1 for t in toks if t['typ'] == '數'))
        out = list(self.nolit)
        for k in keys:
            out += self.by.get(k, [])
        return [r for r in out if r.nnum == nn and r.lits <= keys]

def sentence_iter(ids, D):
    for pid in ids:
        d = D[pid]
        for n, s in enumerate(d['句'], 1):
            yield (pid, n, s, norm(s, d['名']), d['行'].get(n, []), None)
_SOLVE = {}

def solve_cached(lines):
    k = tuple(lines)
    if k not in _SOLVE:
        _SOLVE[k] = solve_lines(lines)
    return _SOLVE[k]

def equivalent(d, n, L, got):
    drop = {id(x) for x in L}
    flat = [(m, ps) for m, ps in ds_lines_flat(d) if id(ps) not in drop]
    flat += [(n, ps) for ps in got]
    flat.sort(key=lambda x: x[0])
    v, _ = solve_cached(lines_text(d['句'], flat))
    return v is not None and v == d['標答']

def precision(rules, ids, D, freq):
    idx = Index(rules, freq)
    for r in rules:
        r.hits, r.right, r.examples = (0, 0, [])
        r.lit = 0
    for pid, n, s, ci, ct, L, ctx in clause_iter(ids, D):
        want = canon_set(L)
        for r in idx.cands(ct):
            b = match_chunk(r, ct)
            if b is None:
                continue
            got = fill(r.tpl, b, ctx)
            r.hits += 1
            same = got is not None and canon_set(got) == want
            if same:
                r.lit += 1
            if got is not None and (same or equivalent(D[pid], n, L, got)):
                r.right += 1
                if len(r.examples) < 4:
                    r.examples.append({'題號': pid, '句號': n, '子句': ci, '原句': s, '子句原文': ' '.join((t['w'] for t in ct)), 'b': {k: fstr(v) if isinstance(v, Fraction) else v for k, v in b.items() if not k.startswith('_')}, 'ctx': (ctx.person, ctx.obj, ctx.subj), 'DeepSeek': [render(x) for x in L]})
FAKE_NAMES = ['Zorvan', 'Kimiko', 'Bartholomew', 'Oyelaran', 'Quillon']
FAKE_OBJS = ['widget', 'gizmo', 'sprocket', 'doohickey', 'trinket']

def swap_name(sent, old, new):
    return re.sub('(?<![A-Za-z])' + re.escape(old) + '(?![A-Za-z])', new, sent, flags=re.I)

def swap_obj(sent, head, new):

    def rp(m):
        w = m.group(0)
        return new + ('s' if H.lem(w) != w.lower() or (w.lower().endswith('s') and (not head.endswith('s'))) else '')
    pat = '(?<![A-Za-z])[A-Za-z]+(?![A-Za-z])'
    return re.sub(pat, lambda m: rp(m) if H.lem(m.group(0)) == head or m.group(0).lower() == head else m.group(0), sent)

def swap_num(sent, val, new):
    for m in re.finditer('\\d+(?:,\\d{3})*(?:\\.\\d+)?|\\b[a-z]+\\b', sent, flags=re.I):
        t = m.group(0)
        v = frac(t.replace(',', '')) if t[0].isdigit() else Fraction(H.NUMW[t.lower()]) if t.lower() in H.NUMW and t.lower() != 'dozen' else None
        if v == val:
            return sent[:m.start()] + fstr(new) + sent[m.end():]
    return None

def counter_tests(r):
    res = {'換人': [], '換物': [], '換數': []}
    for e in r.examples[:3]:
        sent = e['原句']
        b0 = {k: Fraction(v) if k.startswith('數') else v for k, v in e['b'].items()}
        ctx = Ctx()
        ctx.person, ctx.obj, ctx.subj = e['ctx']
        for k, v in b0.items():
            kind = re.match('\\D+', k).group(0)
            if kind == '人':
                s2, nv, lab = (swap_name(sent, v, FAKE_NAMES[0]), FAKE_NAMES[0].lower(), '換人')
            elif kind == '物':
                head = v.split()[-1]
                s2, nv, lab = (swap_obj(sent, head, FAKE_OBJS[0]), ' '.join(v.split()[:-1] + [FAKE_OBJS[0]]), '換物')
            elif kind == '數':
                if Fraction(v).denominator != 1:
                    continue
                nv = v + 7
                s2, lab = (swap_num(sent, v, nv), '換數')
                if s2 is None:
                    continue
            else:
                continue
            if s2 == sent:
                continue
            b1 = dict(b0)
            b1[k] = nv
            want = fill(r.tpl, b1, ctx)
            names = frozenset({FAKE_NAMES[0].lower()})
            t2 = norm(s2, names)
            cl2 = clauses(t2)
            cl0 = clauses(norm(sent, names))
            got_b = None
            a_, b_ = e['子句']
            if len(cl2) == len(cl0) and b_ <= len(cl2):
                got_b = match_chunk(r, chunk_tokens(t2, cl2, a_, b_))
            got = fill(r.tpl, got_b, ctx) if got_b is not None else None
            res[lab].append(got is not None and want is not None and (canon_set(got) == canon_set(want)))
    return {k: None if not v else sum(v) / len(v) for k, v in res.items()}
SKIPBAD = NUMWORDS | {'how', 'what', 'twice', 'half', 'times', 'more', 'less', 'fewer', 'than', 'each', 'every', 'per', 'all', 'rest', 'remaining', 'total', 'left', 'other', 'another', 'as', 'many', 'much', 'both', 'extra', 'additional', 'average', 'same', 'remainder', 'calculate', 'find', 'whole', 'entire', 'full', 'double', 'triple', 'quarter', 'third', 'dozen', 'pair', 'couple', 'equally', 'evenly', 'split', 'only', 'none', 'nothing', 'free', 'twice', 'week', 'weekly', 'daily', 'monthly', 'yearly', 'annual', 'hourly', 'once', 'again', 'everyone', 'everything', 'each'}

def is_bad(t):
    return t['typ'] == '數' or t['key'] in ('$', '%', '?') or t['lem'] in SKIPBAD or (t['w'].lower() in SKIPBAD)

def skip_like(toks, s=None):
    return not any((is_bad(t) for t in toks))

def match_chunk(r, ct):
    n = len(ct)
    Bd = [i for i, t in enumerate(ct) if is_bad(t)]
    pmax = min(Bd) if Bd else n - 1
    qmin = max(Bd) + 1 if Bd else 1
    for p in range(0, pmax + 1):
        for q in range(n, max(qmin, p + 1) - 1, -1):
            b = rmatch(r, ct[p:q])
            if b is not None:
                return b
    return None

def read_problem(sents, names, idx, skip_ok, layers):
    ctx = Ctx()
    out, per, gaps = ([], [], 0)
    LEVEL = {'細': 0, '粗': 1, '類': 2, '任': 3, '極': 4}
    for n, s in enumerate(sents, 1):
        toks = norm(s, names)
        sent_lines, used_ids, miss = ([], [], 0)
        cl = clauses(toks)
        i = 0
        while i < len(cl):
            got, used, step = (None, None, 1)
            for j in range(len(cl), i, -1):
                ct = chunk_tokens(toks, cl, i, j)
                cands = [r for r in idx.cands(ct) if r.layer in layers]
                cands.sort(key=lambda r: (LEVEL[r.level], -r.right / max(r.hits, 1), -r.hits))
                for r in cands:
                    b = match_chunk(r, ct)
                    if b is None:
                        continue
                    g = fill(r.tpl, b, ctx)
                    if g is None:
                        continue
                    got, used, step = (g, r, j - i)
                    break
                if got is not None:
                    break
            ct = chunk_tokens(toks, cl, i, i + step)
            if got is None and skip_ok and skip_like(ct):
                got, used = ([], 'skip')
            if got is None:
                miss += 1
                used_ids.append(None)
            else:
                sent_lines += got
                used_ids.append(used if used == 'skip' else used.id)
            ctx.see_sentence(ct)
            ctx.see_lines(got or [])
            i += step
        if miss:
            gaps += 1
            per.append({'句號': n, '讀': None, '規則': used_ids})
        else:
            per.append({'句號': n, '讀': sent_lines, '規則': used_ids})
            for ps in sent_lines:
                out.append(f'{render(ps)}. "{s}" #{n}')
    return (out, per, gaps)

def solve_lines(lines):
    try:
        r = B.solve(P.parse(lines))
    except Exception as e:
        return (None, f'例外 {type(e).__name__}')
    if r.get('status') != 'ok':
        return (None, str(r.get('拒答原因') or r.get('status'))[:80])
    v = frac(r.get('value')) if frac(r.get('value')) is not None else None
    if v is None:
        try:
            v = Fraction(str(r.get('value')))
        except Exception:
            return (None, 'value?')
    if v.denominator != 1:
        if '--不要守bug修可分數量' not in sys.argv:
            try:
                import 可分數量 as _可分
                if _可分.可分數量(lines):
                    return (v, None)
            except Exception:
                pass
        return (None, f"非整數 {r.get('value')}")
    return (v, None)

def judge_problem(sents, names, gold, idx, skip_ok, layers):
    lines, per, gaps = read_problem(sents, names, idx, skip_ok, layers)
    if gaps:
        return {'判': '拒', '缺口句': gaps, '句': per}
    v, why = solve_lines(lines)
    if v is None:
        return {'判': '拒', '理由': why, '句': per, '行': lines}
    return {'判': '對' if v == gold else '錯', '值': fstr(v), '標答': fstr(gold), '句': per, '行': lines}

def ds_lines_flat(d):
    out = []
    for n, s in enumerate(d['句'], 1):
        for ps in d['行'].get(n, []):
            out.append((n, ps))
    return out

def lines_text(sents, flat):
    return [f'{render(ps)}. "{sents[n - 1]}" #{n}' for n, ps in flat]

def var_numbers(d, rng):
    for _ in range(12):
        sents = list(d['句'])
        flat = [(n, list(ps)) for n, ps in ds_lines_flat(d)]
        changed = 0
        for n, s in enumerate(d['句'], 1):
            toks = norm(s, d['名'])
            vals = sorted({t['val'] for t in toks if t['typ'] == '數' and t['val'].denominator == 1 and (1 < t['val'] < 10000)})
            for v in vals:
                if rng.random() < 0.4:
                    continue
                nv = v + rng.choice([1, 2, 3, 4, 5, 6, 10]) * (1 if v < 20 else max(1, int(v) // 10))
                s2 = swap_num(sents[n - 1], v, nv)
                if s2 is None:
                    continue
                sents[n - 1] = s2
                changed += 1
                for m, ps in flat:
                    if m != n:
                        continue
                    for k, a in enumerate(ps):
                        if frac(a) == v and (not (k + 1 < len(ps) and ps[k + 1] == '(')):
                            ps[k] = fstr(nv)
                        elif frac(a) == -v:
                            ps[k] = fstr(-nv)
        if not changed:
            return None
        g, why = solve_lines(lines_text(sents, flat))
        if g is not None and g >= 0 and (g != Fraction(d['值'])):
            return {'句': sents, '標答': g, '行': flat}
    return None

def var_names(d, rng, k=0):
    sents = list(d['句'])
    flat = [(n, list(ps)) for n, ps in ds_lines_flat(d)]
    names = sorted(d['名'])
    mp = {}
    pool = ['Zorvan', 'Kimiko', 'Bartholomew', 'Oyelaran', 'Quillon', 'Ravindra', 'Solveig', 'Teodoro']
    rng.shuffle(pool)
    for nm, new in zip(names, pool):
        mp[nm] = new
    objs = collections.Counter()
    for n, ps in flat:
        h, args = top_args(ps)
        p = OBJPOS.get(h)
        if p is not None and p < len(args) and args[p] and (frac(args[p]) is None) and (args[p] not in RESERVED) and re.fullmatch('[a-z]+', args[p]) and (args[p] not in US) and (args[p] not in names):
            objs[args[p]] += 1
    omp = {}
    fake = list(FAKE_OBJS)
    rng.shuffle(fake)
    for o, new in zip(sorted(objs), fake):
        if any((H.lem(w) == o for s in sents for w in re.findall('[A-Za-z]+', s))):
            omp[o] = new
    if not mp and (not omp):
        return None
    for i, s in enumerate(sents):
        for o, new in omp.items():
            s = swap_obj(s, o, new)
        for nm, new in mp.items():
            s = swap_name(s, nm, new)
        sents[i] = s
    for n, ps in flat:
        for k, a in enumerate(ps):
            al = a.lower()
            if al in mp:
                ps[k] = mp[al].lower()
            elif al in omp:
                ps[k] = omp[al]
            elif ' ' in al and al.split()[-1] in omp:
                ps[k] = ' '.join(al.split()[:-1] + [omp[al.split()[-1]]])
    g, why = solve_lines(lines_text(sents, flat))
    if g is None:
        return None
    return {'句': sents, '標答': g, '行': flat, '換名': mp, '換物': omp}
TIME_WORDS_RX = re.compile('\\b(then|after|later|next|finally|afterwards|now|before|first|second|third|again|remaining|rest|left|this|that|these|those|it|he|she|they|his|her|their|its|him|them|also|another|more|each|other|same)\\b', re.I)

def static_sentence(s, lines_ps):
    if TIME_WORDS_RX.search(s):
        return False
    for ps in lines_ps:
        hs = heads_of(ps)
        if hs and hs[0] == 'ask':
            return False
        if set(hs) - {'have', 'rate', 'price', 'quantity'}:
            return False
        if 'ref' in hs or 'now' in ps or 'previous' in ps:
            return False
    return bool(lines_ps)

def var_order(d):
    sents = d['句']
    for i in range(len(sents) - 2):
        a, b = (i + 1, i + 2)
        if static_sentence(sents[a - 1], d['行'].get(a, [])) and static_sentence(sents[b - 1], d['行'].get(b, [])):
            order = list(range(1, len(sents) + 1))
            order[i], order[i + 1] = (order[i + 1], order[i])
            ns = [sents[k - 1] for k in order]
            newn = {old: new for new, old in enumerate(order, 1)}
            flat = [(newn[n], ps) for n, ps in ds_lines_flat(d)]
            flat.sort(key=lambda x: x[0])
            g, why = solve_lines(lines_text(ns, flat))
            if g is not None:
                return {'句': ns, '標答': g, '行': flat, '對調': [a, b], '句號對應': newn}
    return None

def var_chain(dA, dB):
    vA = Fraction(dA['值'])
    if vA <= 0 or vA.denominator != 1:
        return None
    nA = len(dA['句'])
    for n, s in enumerate(dB['句'][:-1], 1):
        toks = norm(s, dB['名'])
        nums = [t['val'] for t in toks if t['typ'] == '數']
        L = dB['行'].get(n, [])
        if len(nums) != 1 or nums[0].denominator != 1 or (not L):
            continue
        v = nums[0]
        if not any((top_args(ps)[0] == 'have' and fstr(v) in [fstr(frac(a)) for a in ps if frac(a) is not None] for ps in L)):
            continue
        s2 = swap_num(s, v, vA)
        if s2 is None:
            continue
        if dA['名'] & dB['名']:
            return None
        sentsA = dA['句'][:-1]
        sB = list(dB['句'])
        sB[n - 1] = s2
        flat = [(m, ps) for m, ps in ds_lines_flat(dA) if m < nA]
        for m, ps in ds_lines_flat(dB):
            ps = list(ps)
            if m == n:
                ps = [fstr(vA) if frac(a) == v and (not (k + 1 < len(ps) and ps[k + 1] == '(')) else a for k, a in enumerate(ps)]
            flat.append((m + nA - 1, ps))
        sents = sentsA + sB
        gB, _ = solve_lines(lines_text(sB, [(m - nA + 1, ps) for m, ps in flat if m >= nA]))
        g, why = solve_lines(lines_text(sents, flat))
        if g is None or gB is None or g != gB:
            return None
        return {'句': sents, '標答': g, '行': flat, 'A': dA['id'], 'B': dB['id'], '代入句': n}
    return None

def main():
    global US
    t0 = time.time()
    US = unitset()
    raw = json.loads(DATA.read_text(encoding='utf-8'))['題']
    gold = {}
    for x in ANS.read_text(encoding='utf-8').splitlines():
        if x.strip():
            r = json.loads(x)
            gold[r['id']] = frac(r.get('answer', r.get('gold')))
    D = {}
    for pid, d in raw.items():
        D[pid] = {'id': pid, '句': d['句'], '行': parse_problem_lines(d['lines']), '值': d['值'], '名': problem_names(d['句']), '標答': gold[pid], '重算不符': d.get('重算不符', False)}
    ids = sorted(D, key=lambda s: int(s.split('-')[1]))
    tr, te = split_ids(ids)
    print(f'題 {len(ids)}：學 {len(tr)}／驗 {len(te)}', flush=True)
    freq = collections.Counter()
    for pid in tr:
        for s in D[pid]['句']:
            T = norm(s, D[pid]['名'])
            for t in set((x['key'] for x in T)) | set((x['vk'] for x in T if x['vk'])):
                freq[t] += 1
    rules = build_rules(tr, D)
    print(f"候選骨架 {len(rules)}（細 {sum((r.level == '細' for r in rules))}）{time.time() - t0:.0f}s", flush=True)
    precision(rules, tr, D, freq)
    for k, r in enumerate(rules):
        r.id = f'S344-{k:04d}'
        r.swap = counter_tests(r) if r.hits and r.right / r.hits >= MIN_PREC else None
        r.ok = bool(r.hits >= MIN_OCC and r.right / r.hits >= MIN_PREC and (r.swap is not None) and all((v is None or v == 1 for v in r.swap.values())))
    good = [r for r in rules if r.ok]
    good.sort(key=lambda r: (-r.right, r.level))
    for k, r in enumerate(good, 1):
        r.id = f'S344-{k:03d}'
    print(f'過關 {len(good)}；層 {collections.Counter((r.layer for r in good))} {time.time() - t0:.0f}s', flush=True)
    sk_hit = sk_ok = 0
    sk_bad = []
    for pid, n, s, ci, ct, L, ctx in clause_iter(tr, D):
        if skip_like(ct):
            sk_hit += 1
            okk = len(L) == 0 or equivalent(D[pid], n, L, [])
            sk_ok += okk
            if not okk and len(sk_bad) < 12:
                sk_bad.append({'題號': pid, '子句': ' '.join((t['w'] for t in ct)), 'DeepSeek': [render(x) for x in L]})
    skip_prec = sk_ok / max(sk_hit, 1)
    skip_on = skip_prec >= MIN_PREC
    print(f"通用跳過：命中 {sk_hit}、對 {sk_ok}（{skip_prec:.3f}）→ {('收' if skip_on else '不收')}", flush=True)
    idx = Index(good, freq)
    kb_words = set()
    for e in json.loads((KB / '換算.json').read_text(encoding='utf-8'))['換算']:
        kb_words |= {w.lower() for w in e.get('詞', []) if isinstance(w, str)}
    kw = collections.defaultdict(lambda: collections.defaultdict(set))
    kwex = {}
    shape = collections.defaultdict(set)
    shex = {}
    for pid, n, s, ci, ct, L, ctx in clause_iter(tr, D):
        r = align(ct, L, ctx)
        if r is None:
            continue
        lits = {t['lem'] for t in ct if t['typ'] == '字' and (t['pos'] == 'n' or t['lem'] in NUMWORDS) and (t['lem'] not in STOP)}
        for ps in r[4]:
            hs = heads_of(ps)
            for a in ps:
                v = frac(a)
                if v is not None and v not in (0, 1) and (not a.startswith('〈')):
                    for w in lits:
                        kw[w][fstr(v)].add(pid)
                        kwex.setdefault((w, fstr(v)), (s, render(ps)))
            if set(hs) & ARITH:
                sh = ''.join((t if t in '()[],' or (k + 1 < len(ps) and ps[k + 1] == '(') else 'X' for k, t in enumerate(ps)))
                sh = re.sub('X(,X)+', 'X…', sh)
                shape[sh].add(pid)
                shex.setdefault(sh, (s, render(ps)))
    know = []
    for w, vs in kw.items():
        tot = set().union(*vs.values())
        v, ps_ = max(vs.items(), key=lambda kv: len(kv[1]))
        if len(ps_) >= 3 and len(ps_) / len(tot) >= 0.6 and (w not in MULT_WORDS):
            ex = kwex[w, v]
            know.append({'詞': [w], '語境': f'吸收自 DeepSeek 讀法（{len(ps_)} 題寫 {v}／該詞出現在寫死數的句 {len(tot)} 題）', '換算': {'值': v}, '線索': [w], '反線索': [], '來源': f'{WHO}｜#344 吸收｜例：{ex[0][:100]} ⇒ {ex[1]}', '題數': len(ps_), '一致比': round(len(ps_) / len(tot), 3), '換算表已有這個詞': w in kb_words})
    know.sort(key=lambda x: -x['題數'])
    comb = sorted(({'形狀': k, '題數': len(v), '例句': shex[k][0][:140], '例資訊句': shex[k][1]} for k, v in shape.items()), key=lambda x: -x['題數'])
    LAYERS = {'全部': {'句型', '知識', '組合'}, '句型＋知識': {'句型', '知識'}, '只句型': {'句型'}}

    def sent_cov(pids, layers):
        c = collections.Counter()
        for pid in pids:
            d = D[pid]
            lines, per, gaps = read_problem(d['句'], d['名'], idx, skip_on, layers)
            for x in per:
                c['句'] += 1
                if x['讀'] is None:
                    continue
                c['讀出'] += 1
                if canon_set(x['讀']) == canon_set(d['行'].get(x['句號'], [])):
                    c['跟DeepSeek同'] += 1
        return dict(c)
    res = {'作者': WHO, '日期': '2026-11-26', '題數': len(ids), '學': len(tr), '驗': len(te), '候選骨架': len(rules), '過關骨架': len(good), '過關分層': dict(collections.Counter((r.layer for r in good))), '過關細粗': dict(collections.Counter((r.level for r in good))), '通用跳過': {'命中': sk_hit, '對': sk_ok, '精確率': round(skip_prec, 4), '收': skip_on, '反例': sk_bad}, '程式腦': hashlib.sha1((INFO / '程式腦.py').read_bytes()).hexdigest()[:8]}
    per_prob = {}
    for lname, layers in LAYERS.items():
        for part, pids in (('學', tr), ('驗', te)):
            c = collections.Counter()
            for pid in pids:
                d = D[pid]
                j = judge_problem(d['句'], d['名'], d['標答'], idx, skip_on, layers)
                c[j['判']] += 1
                if j['判'] == '拒' and 'gaps' not in j:
                    c['拒｜缺口' if j.get('缺口句') else '拒｜程式腦'] += 1
                if lname == '全部':
                    per_prob[pid] = {'切': part, **{k: v for k, v in j.items() if k != '句'}, '句規則': [x.get('規則') for x in j['句']]}
            res.setdefault('整題', {}).setdefault(lname, {})[part] = dict(c)
            res.setdefault('句子層', {}).setdefault(lname, {})[part] = sent_cov(pids, layers)
        print(lname, res['整題'][lname], flush=True)
    full_ok = {p for p, j in per_prob.items() if j['判'] == '對'}
    res['各層救題'] = {}
    for lay in ('句型', '知識', '組合'):
        rest = {'句型', '知識', '組合'} - {lay}
        lost = 0
        for pid in full_ok:
            d = D[pid]
            if judge_problem(d['句'], d['名'], d['標答'], idx, skip_on, rest)['判'] != '對':
                lost += 1
        res['各層救題'][lay] = {'條數': sum((r.layer == lay for r in good)), '拿掉後少對': lost}
    if skip_on:
        lost = 0
        for pid in full_ok:
            d = D[pid]
            if judge_problem(d['句'], d['名'], d['標答'], idx, False, LAYERS['全部'])['判'] != '對':
                lost += 1
        res['各層救題']['通用跳過（句型）'] = {'條數': 1, '拿掉後少對': lost}
    gapc = collections.Counter()
    gapex = {}
    nclause = nclause_ok = 0
    for pid, n, s, ci, ct, L, ctx in clause_iter(te, D):
        nclause += 1
        hit = False
        for r in idx.cands(ct):
            b = match_chunk(r, ct)
            if b is not None and fill(r.tpl, b, ctx) is not None:
                hit = True
                break
        if hit:
            nclause_ok += 1
            continue
        r = align(ct, L, ctx)
        key = ' '.join(r[2]) if r else '（對不齊）'
        gapc[key] += 1
        gapex.setdefault(key, ' '.join((t['w'] for t in ct)) + '  ⇒  ' + ' ／ '.join((render(x) for x in L)))
    res['驗收子句'] = {'子句': nclause, '有規則命中': nclause_ok}
    res['驗收缺口句型前15'] = [{'類骨架': k, '子句數': v, '例': gapex[k]} for k, v in gapc.most_common(15)]
    rng = random.Random(344)
    VAR = collections.defaultdict(collections.Counter)
    var_ex = collections.defaultdict(list)
    orig_j = {pid: per_prob[pid]['判'] for pid in te}

    def run_var(tag, pid, v):
        names = problem_names(v['句'])
        j = judge_problem(v['句'], names, v['標答'], idx, skip_on, LAYERS['全部'])
        VAR[tag]['變形題'] += 1
        VAR[tag][j['判']] += 1
        o = orig_j.get(pid, '?')
        VAR[tag][f"原{o}→變{j['判']}"] += 1
        want = collections.defaultdict(list)
        for m, ps in v['行']:
            want[m].append(ps)
        okv = {x['句號'] for x in j['句'] if x['讀'] is not None and canon_set(x['讀']) == canon_set(want.get(x['句號'], []))}
        VAR[tag]['變形句數'] += len(v['句'])
        VAR[tag]['變形句讀對'] += len(okv)
        if pid in orig_sent:
            osk = orig_sent[pid]
            VAR[tag]['原題讀對句'] += len(osk)
            mp = v.get('句號對應') or {k: k for k in osk}
            VAR[tag]['原讀對句變形後仍對'] += sum((1 for k in osk if mp.get(k) in okv))
        if len(var_ex[tag]) < 6 and (o == '對' or j['判'] != '拒'):
            var_ex[tag].append({'題號': pid, '原判': o, '變判': j['判'], '變形句': v['句'], '標答': fstr(v['標答']), '值': j.get('值'), '理由': j.get('理由')})
    orig_sent = {}
    gapdist = collections.Counter()
    qread = [0, 0]
    for pid in te:
        d = D[pid]
        lines, per, gaps = read_problem(d['句'], d['名'], idx, skip_on, LAYERS['全部'])
        orig_sent[pid] = {x['句號'] for x in per if x['讀'] is not None and canon_set(x['讀']) == canon_set(d['行'].get(x['句號'], []))}
        gapdist[min(gaps, 5)] += 1
        qread[0] += 1
        qread[1] += per[-1]['讀'] is not None
    hyb_ex = []
    res['混合例'] = hyb_ex
    for part, pids in (('學', tr), ('驗', te)):
        c = collections.Counter()
        for pid in pids:
            d = D[pid]
            lines, per, gaps = read_problem(d['句'], d['名'], idx, skip_on, LAYERS['全部'])
            last = len(d['句'])
            if any((x['讀'] is None for x in per[:-1])):
                c['事實句有缺口'] += 1
                continue
            L2 = [x for x in lines if not x.endswith(f'#{last}')]
            L2 += [f'''{render(ps)}. "{d['句'][last - 1]}" #{last}''' for ps in d['行'].get(last, [])]
            v, why = solve_lines(L2)
            c['事實句全由程式讀'] += 1
            c['拒' if v is None else '對' if v == d['標答'] else '錯'] += 1
            if part == '驗' or len(hyb_ex) < 3:
                rmap = {r.id: r for r in good}
                hyb_ex.append({'切': part, '題號': pid, '值': fstr(v) if v is not None else None, '標答': fstr(d['標答']), '理由': why, '句': [{'原句': d['句'][x['句號'] - 1], '規則': x['規則'], '骨架': [' '.join(rmap[i].skel) if i in rmap else i for i in x['規則'] or []], '程式讀出': [render(ps) for ps in x['讀'] or []], 'DeepSeek': [render(ps) for ps in d['行'].get(x['句號'], [])]} for x in per]})
        res.setdefault('混合（事實程式讀＋問句用DeepSeek）', {})[part] = dict(c)
    res['驗收題缺幾句'] = {'≥5' if k == 5 else str(k): v for k, v in sorted(gapdist.items())}
    res['驗收問句讀出'] = {'問句（最後一句）': qread[0], '讀出': qread[1]}
    for pid in te:
        d = D[pid]
        v = var_numbers(d, rng)
        if v:
            run_var('a換數字', pid, v)
        v = var_names(d, rng)
        if v:
            run_var('b換人名物名', pid, v)
        v = var_order(d)
        if v:
            run_var('c調換句序', pid, v)
    okte = [p for p in te if orig_j[p] == '對']
    pool = okte + [p for p in te if orig_j[p] != '對']
    pairs = 0
    tried = 0
    for a in pool:
        for b in pool:
            if a == b or pairs >= 50:
                continue
            tried += 1
            if tried > 20000:
                break
            v = var_chain(D[a], D[b])
            if v:
                pairs += 1
                o = '對' if orig_j[a] == '對' and orig_j[b] == '對' else '拒' if '拒' in (orig_j[a], orig_j[b]) else '錯'
                orig_j[f'{a}+{b}'] = o
                run_var('d兩題拼接', f'{a}+{b}', v)
        if pairs >= 50:
            break
    res['變形題'] = {k: dict(v) for k, v in VAR.items()}
    for k, v in VAR.items():
        ok0 = v.get('原對→變對', 0)
        base = sum((n for kk, n in v.items() if kk.startswith('原對→')))
        res['變形題'][k]['保持率（原對→變對÷原對）'] = round(ok0 / base, 3) if base else None
        res['變形題'][k]['句子層保持率（原讀對句→變形仍對）'] = round(v['原讀對句變形後仍對'] / v['原題讀對句'], 3) if v.get('原題讀對句') else None
    res['變形題例'] = dict(var_ex)
    qf = MOD / '小千問讀題' / '驗收結果_原樣ep2.json'
    if qf.exists():
        q = json.loads(qf.read_text(encoding='utf-8'))['逐題']['小千問LoRA']
        inter = [p for p in te if p in q]
        c1, c2 = (collections.Counter(), collections.Counter())
        for p in inter:
            c1[per_prob[p]['判']] += 1
            c2[q[p]['中']['判']] += 1
        both = sum((1 for p in inter if per_prob[p]['判'] == '對' and q[p]['中']['判'] == '對'))
        res['小千問ep2比較'] = {'交集題數': len(inter), '純程式': dict(c1), '小千問ep2（中）': dict(c2), '兩邊都對': both, '說明': '小千問 271 驗收題是它自己的保留切；跟本線 20% 驗收題取交集，兩邊都沒在這些題上學過'}
    res['知識候選'] = know[:40]
    res['知識候選數'] = {'全部': len(know), '換算表沒有的': sum((1 for x in know if not x['換算表已有這個詞']))}
    res['組合候選'] = comb[:25]
    res['組合候選數'] = {'形狀': len(comb), '出現≥3題的形狀': sum((1 for x in comb if x['題數'] >= 3))}
    res['秒'] = round(time.time() - t0)
    exs = []
    seen_rules = set()
    for pid in te:
        d = D[pid]
        lines, per, gaps = read_problem(d['句'], d['名'], idx, skip_on, LAYERS['全部'])
        for x in per:
            n = x['句號']
            rids = [r_ for r_ in x['規則'] or [] if r_ and r_ != 'skip']
            rs = [r_ for r_ in good if r_.id in rids]
            if not rs or not x['讀'] or any((r_.id in seen_rules for r_ in rs)) or (len(exs) >= 10):
                continue
            seen_rules |= {r_.id for r_ in rs}
            exs.append({'題號': pid, '原句': d['句'][n - 1], '骨架': ' ｜ '.join((' '.join(r_.skel) for r_ in rs)), '層級': [r_.level for r_ in rs], '規則': rids, '程式讀出': [render(ps) for ps in x['讀']], 'DeepSeek': [render(ps) for ps in d['行'].get(n, [])], '同': canon_set(x['讀']) == canon_set(d['行'].get(n, [])), '整題缺口句': gaps})
    res['例'] = exs
    res['逐題'] = per_prob
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    RULES_OUT.write_text(json.dumps({'_meta': {'作者': WHO, '日期': '2026-11-26', '說明': __doc__, '過關條件': f'學習集出現≥{MIN_OCC}次、≥{MIN_PROB}題；全學習集命中精確率≥{MIN_PREC}；換人／換物／換數全過', '通用跳過': res['通用跳過']}, '規則': [rule_json(r) for r in good]}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: v for k, v in res.items() if k not in ('逐題', '變形題例', '例', '驗收缺口句型前15')}, ensure_ascii=False, indent=1))
    print(f'{time.time() - t0:.0f}s')

def rule_json(r):
    return {'id': r.id, '層': r.layer, '骨架層級': r.level, '骨架': ' '.join(r.skel), '槽位對應（資訊句模板）': [render(ps) for ps in r.tpl], '寫死的數': r.consts, '允許動詞': sorted(('+'.join(v) for v in r.verbs)) if r.verbs is not None else None, '學習集出現': r.occ, '學習集題數': r.probs, '命中': r.hits, '字面一致': r.lit, '一致或代回等價': r.right, '字面一致率': round(r.lit / r.hits, 4), '一致率（含代回等價）': round(r.right / r.hits, 4), '反例': r.swap, '例句': [{'題號': e['題號'], '原句': e['原句'], '槽值': e['b'], 'DeepSeek': e['DeepSeek']} for e in r.examples[:3]]}
if __name__ == '__main__':
    main()
