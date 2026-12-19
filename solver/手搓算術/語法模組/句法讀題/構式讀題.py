# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import hashlib
import html
import json
import os
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for p in (HERE, MOD / '吸收讀題', MOD / '資訊句'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import 解壓 as Z
import 吸收 as A
if str(MOD) not in sys.path:
    sys.path.append(str(MOD))
import 共用前處理 as P
import 題文正規
H = A.H
WHO = 'Claude子代理（#348 第二包 構式標準寫法）'
OUTD = HERE / '構式'
DATA = HERE / '解壓' / '資料_1577_解壓.json'
MIN_PROB, MIN_PREC = (3, 0.9)
LINE_RE = re.compile('^(.+\\))\\.?\\s+"(.*)"\\s+#(\\d+)\\s*$')
WNUM = P.數字詞表(大=P.大數_舊['構式'], 量詞=P.量詞_舊['構式'])
SCALE = {w: P.大數[w] for w in ('hundred', 'thousand', 'million')}
MULT = {**P.倍數詞(('twice', 'double', 'triple', 'thrice', 'quadruple')), 'half': Fraction(1, 2)}
ORDFRAC = {w: P.分母[w] for w in ('half', 'third', 'quarter', 'fourth', 'fifth', 'sixth', 'eighth', 'tenth')}
if '--不要A2共用分數詞' not in sys.argv:
    ORDFRAC = dict(P.分母)
COMPAR = {'more', 'less', 'fewer', 'older', 'younger', 'taller', 'shorter', 'longer', 'heavier', 'lighter', 'cheaper', 'faster', 'slower', 'farther', 'further', 'bigger', 'smaller', 'larger', 'higher', 'lower', 'greater', 'expensive', 'wider', 'deeper', 'later', 'earlier'}
NEGCMP = {'less', 'fewer', 'younger', 'shorter', 'lighter', 'cheaper', 'slower', 'smaller', 'lower', 'earlier'}
TIMEU = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year', 'night', 'morning', 'weekend', 'semester'}
PER_DET = {'per', 'each', 'every', 'a', 'an'}
LEFTW = {'left', 'remaining', 'remain', 'rest', 'remainder', 'leftover'}
AGAINW = {'more', 'another', 'additional', 'extra', 'again'}
TOTALW = {'total', 'altogether', 'combined', 'together', 'overall', 'sum'}
CONDW = {'if', 'when', 'unless', 'once', 'suppose', 'assume'}
VCLASS = {'持': 'have own hold contain keep possess store carry house fit seat accommodate include'.split(), '得': 'buy get receive collect pick catch find make bake grow earn win gather purchase bring save borrow harvest produce build create knit cook prepare draw paint write score order rent adopt hire raise sew fold plant add acquire obtain gain fill pack load download record take'.split(), '失': 'eat sell give spend use lose donate pay drink break throw send lend consume burn waste remove cut drop return trade spill sell feed destroy shed leave tip deliver distribute share'.split(), '價': 'cost price charge worth sell_for be_priced'.split(), '動': 'run walk drive read swim bike ride travel fly jump work play practice sleep watch study go hike jog skate climb row sail commute cover type shoot dance sing exercise wait last stay spend_time listen talk'.split(), '要': 'need want require plan decide try hope like wish expect intend aim'.split(), '是': 'be become seem remain weigh measure stand equal'.split(), '變': 'increase decrease rise drop fall grow shrink double triple reduce raise lower jump go_up go_down'.split()}
V2C = {}
for c, vs in VCLASS.items():
    for v in vs:
        V2C.setdefault(v, c)
ALLOW_LIT = set(A.TIME_END) | {'usd', 'cent', '?', 'previous', 'original', 'item', 'person', 'all', 'start', 'now', '-', '—', 'year', 'minute', 'hour', 'day', 'week', 'month', 'second', 'inch', 'foot', 'mile', 'pound', 'ounce', 'meter', 'kilogram', 'gram', 'yard', 'centimeter', 'kg', 'gallon', 'liter', 'cup', 'mph', 'square foot', 'square meter', 'minute', 'time', 'percent'}
STRUCT = set('()[],')
PIECEW = {'piece', 'bit', 'kind', 'type', 'sort', 'lot', 'number', 'amount'}
MODSTOP = {'more', 'less', 'fewer', 'other', 'many', 'much', 'same', 'additional', 'extra', 'another', 'identical', 'different', 'several', 'various', 'whole', 'entire', 'full', 'total', 'remaining', 'few', 'some', 'all', 'certain', 'enough', 'only', 'own', 'new'}
lem = P.原形
SYN = {'people': 'person', 'persons': 'person', 'dollar': 'usd', 'dollars': 'usd', 'lbs': 'pound', 'lb': 'pound', 'feet': 'foot', 'kgs': 'kg', 'hrs': 'hour', 'hr': 'hour', 'mins': 'minute', 'min': 'minute'}
_KEY = {}

def key(s):
    s0 = str(s)
    if s0 in _KEY:
        return _KEY[s0]
    s = s0.lower().replace('’', "'").strip().rstrip('.')
    w = [x for x in re.split('\\s+', s) if x and x not in ('a', 'an', 'the')]
    w = [SYN.get(x, x) for x in w]
    r = ' '.join((SYN.get(lem(x), lem(x)) if re.fullmatch('[a-z]+', x) else x for x in w))
    _KEY[s0] = r
    return r
_DOC = {}

def docs(texts):
    need = [t for t in dict.fromkeys(texts) if t not in _DOC]
    if need:
        for t, d in zip(need, Z.nlp().pipe(need, batch_size=256)):
            _DOC[t] = d
    return [_DOC[t] for t in texts]

def doc(text):
    return docs([text])[0]

def _lw(t):
    return t.text.lower().replace('’', "'")

def _amp(w):
    m = re.fullmatch('([a-z]+)&([a-z]+)', w.lower())
    if not m or not 開關['amp接回']:
        return w
    b = lem(m.group(2))
    if b == m.group(2) and len(b) > 1 and b.endswith('s') and (not b.endswith('ss')):
        b = b[:-1]
    return m.group(1) + '&' + b

def _np_forms(h, doc_):
    if h is None:
        return {}
    out = {}
    head = lem(_lw(h)) if h.pos_ != 'PROPN' and re.fullmatch('[a-z]+', _lw(h)) else _lw(h)
    if re.fullmatch('[a-z]+&[a-z]+', _lw(h)):
        head = _amp(_lw(h))
    out['頭'] = head
    mods = [c for c in h.children if c.dep_ in ('compound', 'amod', 'nmod') and c.i < h.i and (not Z.is_num(c)) and (_lw(c) not in MODSTOP)]
    if mods:
        k0 = min((c.i for c in mods))
        seg = [t for t in doc_[k0:h.i] if t.dep_ in ('compound', 'amod', 'nmod', 'punct', 'case', 'poss') or t.head.i in [m.i for m in mods]]
        seg = [t for t in seg if not Z.is_num(t) and t.text not in ("'s", '’s', ',')]
        seg = [t for t in seg if _lw(t) not in MODSTOP]
        if seg:
            out['片'] = ' '.join((_lw(t) for t in seg)) + ' ' + head
            for k in range(1, len(seg)):
                out[f'片{k}'] = ' '.join((_lw(t) for t in seg[k:])) + ' ' + head
    names = [t for t in h.subtree if t.pos_ == 'PROPN' and t.i <= h.i + 3]
    if names:
        run = []
        for t in sorted(names, key=lambda x: x.i):
            if run and t.i != run[-1].i + 1:
                if h.i in [x.i for x in run]:
                    break
                run = []
            run.append(t)
        out['名'] = ' '.join((_amp(_lw(t)) for t in run))
    poss = [c for c in h.children if c.dep_ == 'poss' and c.pos_ == 'PROPN']
    if poss:
        out['屬'] = _lw(poss[0])
    for c in h.children:
        if c.dep_ == 'prep' and c.lower_ == 'of':
            po = [x for x in c.children if x.dep_ == 'pobj']
            if po:
                out['of頭'] = po[0].lemma_.lower()
                f2 = _np_forms(po[0], doc_)
                if '片' in f2:
                    out['of片'] = f2['片']
                out['頭of'] = f'{head} of {_lw(po[0])}'
    return out

def _num_tokens(d):
    out = []
    i = 0
    toks = list(d)
    while i < len(toks):
        t = toks[i]
        w = _lw(t).replace(',', '')
        val, kind, j = (None, 'n', i + 1)
        if re.fullmatch('\\$?\\d+(\\.\\d+)?(/\\d+)?%?', w):
            ww = w.lstrip('$').rstrip('%')
            try:
                val = Fraction(ww)
            except (ValueError, ZeroDivisionError):
                val = None
            if w.startswith('$'):
                kind = '$'
            if w.endswith('%'):
                kind = '%'
        elif w in WNUM and (not (w == 'one' and i + 1 < len(toks) and (toks[i + 1].lower_ in ('of', 'another')))):
            val = Fraction(WNUM[w])
            if i + 1 < len(toks) and toks[i + 1].lower_ in ('-', '–') and (i + 2 < len(toks)) and (toks[i + 2].lower_.rstrip('s') in ORDFRAC):
                val, kind, j = (val / ORDFRAC[toks[i + 2].lower_.rstrip('s')], '分', i + 3)
            elif i + 1 < len(toks) and toks[i + 1].lower_.rstrip('s') in ORDFRAC and (toks[i + 1].lower_ not in ('second',)) and (val < 10):
                val, kind, j = (val / ORDFRAC[toks[i + 1].lower_.rstrip('s')], '分', i + 2)
        elif w in MULT:
            val, kind = (Fraction(MULT[w]), '倍')
            if w == 'half':
                kind = '分'
        elif w in ('quarter', 'third') and i > 0 and (toks[i - 1].lower_ in ('a', 'one')):
            val, kind = (Fraction(1, ORDFRAC[w]), '分')
        if val is None:
            i += 1
            continue
        while j < len(toks) and toks[j].lower_ in SCALE:
            val *= SCALE[toks[j].lower_]
            j += 1
        if i > 0 and toks[i - 1].text == '$':
            kind = '$'
        if j < len(toks) and toks[j].lower_ in ('%', 'percent'):
            kind = '%'
        if kind == 'n' and j < len(toks) and (toks[j].lower_ in ('times',)):
            kind = '倍'
        if kind == 'n' and val.denominator != 1:
            kind = '分'
        out.append({'i': i, 'j': j, 'val': val, 'kind': kind, 'text': ' '.join((t.text for t in toks[i:j]))})
        i = j
    return out

def _num_noun(d, n):
    toks = list(d)
    t = toks[n['j'] - 1]
    if n['kind'] == '$':
        return None
    h = t.head
    if t.dep_ in ('nummod', 'quantmod', 'compound', 'amod', 'det', 'npadvmod') and h.pos_ in ('NOUN', 'PROPN') and (h.i > t.i) and (h.lower_ not in ('%', 'percent', 'times')):
        return h
    k = n['j']
    if k < len(toks) and toks[k].lower_ in ('%', 'percent', 'times'):
        k += 1
    lim = n['j'] + (6 if n['kind'] in ('倍', '分') else 4)
    while k < len(toks) and k < lim:
        x = toks[k]
        if x.lower_ in ('as', 'many', 'much', 'more', 'less', 'fewer', 'the', 'number', 'amount') and n['kind'] in ('倍', '分', 'n'):
            if x.lower_ in ('number', 'amount') and k + 1 < len(toks) and (toks[k + 1].lower_ == 'of'):
                k += 2
                continue
            if x.lower_ in ('number', 'amount'):
                return x
            k += 1
            continue
        if x.pos_ in ('NOUN', 'PROPN') and x.lower_ not in ('times', 'time', '%', 'percent'):
            return x
        if x.pos_ in ('VERB', 'AUX', 'PUNCT', 'CCONJ', 'SCONJ') or (x.pos_ == 'ADP' and x.lower_ != 'of'):
            break
        k += 1
    return None

class Ctx:

    def __init__(self, names=frozenset()):
        self.人 = None
        self.物 = None
        self.主 = None
        self.names = names
        self.帳 = set()
        self.容器 = []

    def see(self, f, lines):
        if f.get('主種') == '人' and f['槽'].get('主名'):
            self.人 = f['槽']['主']
        else:
            last = None
            for t in doc(f['text']):
                if _lw(t) in self.names and t.pos_ == 'PROPN':
                    last = _lw(t)
            if last:
                self.人 = last
        if f['槽'].get('主'):
            self.主 = f['槽']['主']
        for ps in lines or []:
            if ps and ps[0] in ('have', 'change'):
                a = top_args(ps)
                if len(a) >= 2 and len(a[0]) == 1 and (len(a[1]) == 1):
                    self.帳.add((key(a[0][0]), key(a[1][0])))
                    o = a[0][0]
                    if ps[0] == 'have' and o not in ('-', 'total') and (key(o) not in {key(x) for x in self.names}) and (o != self.人) and (f.get('主種') != '人') and ((o, a[1][0]) not in self.容器):
                        self.容器.append((o, a[1][0]))
        for ps in lines or []:
            hs = [ps[k] for k in range(len(ps) - 1) if ps[k + 1] == '(']
            if hs and hs[0] in ('have', 'change', 'differ', 'times', 'transfer') and (len(ps) > 6):
                args = top_args(ps)
                pos = {'have': 1, 'change': 1, 'differ': 2, 'times': 2, 'transfer': 2}[hs[0]]
                if len(args) > pos and len(args[pos]) == 1 and (args[pos][0] not in A.TIME_END) and (A.frac(args[pos][0]) is None):
                    if args[pos][0] not in ('usd', 'cent'):
                        self.物 = args[pos][0]
                break

def top_args(ps):
    if len(ps) < 3 or ps[1] != '(':
        return []
    out, cur, dep = ([], [], 0)
    for t in ps[2:-1]:
        if t in '([':
            dep += 1
        elif t in ')]':
            dep -= 1
        if t == ',' and dep == 0:
            out.append(cur)
            cur = []
        else:
            cur.append(t)
    out.append(cur)
    return out
PRON_P = {'he', 'she', 'him', 'her', 'i', 'me'}
PRON_G = {'they', 'them', 'it', 'we', 'us', 'you', 'this', 'that'}
開關 = {'每人': False, '來源': False, '速率': False, '數字詞守門': True, '細鍵': True, 'amp接回': True, '空讀守門': os.environ.get('構式空讀守門', '1') == '1'}
NUMWORD_GUARD_RE = re.compile('\\b(' + '|'.join(sorted(set(P.基數) - {'zero'} | set(P.大數) | set(P.量詞數) | set(P.倍數) | set(P.分母), key=len, reverse=True)) + ')\\b', re.I)
速率持有者 = '主'
CARRY_RE = re.compile('\\b(can|could)\\s+(carry|hold|take|fit|lift|bring|move|haul)\\b.*\\bat a time\\b', re.I)
CONT_RE = re.compile("^\\s*([A-Z][\\w ]*?)\\s*['\\u2019]\\s*s\\s+(box|boxes|bag|bags|basket|baskets|jar|jars|pack|packs|package|packages|crate|crates|case|cases|carton|cartons|bottle|bottles|container|containers|bucket|buckets|tin|tins|bundle|bundles)\\s+(has|have|contain|contains|holds|hold)\\b", re.I)
來源嚴 = False
EVERYW = {'everyone', 'everybody', 'everyone', 'anyone'}
TAKEV = {'take', 'remove', 'grab', 'pick', 'eat', 'borrow', 'steal', 'get', 'draw', 'scoop', 'pull'}

def 特徵(text, ctx=None):
    ctx = ctx or Ctx()
    d = doc(text)
    toks = list(d)
    low = [_lw(t) for t in toks]
    nums = _num_tokens(d)
    root = next((t for t in toks if t.dep_ == 'ROOT'), toks[0] if toks else None)
    verb = root.lemma_.lower() if root is not None else '?'
    slots = {}
    subj = None
    if root is not None:
        ss = [c for c in root.children if c.dep_ in ('nsubj', 'nsubjpass', 'expl', 'csubj')]
        if not ss:
            ss = []
        subj = ss[0] if ss else None
    stype = '無'
    if subj is not None:
        if subj.dep_ == 'expl':
            stype = '無'
        elif subj.lower_ in PRON_P:
            stype = '人'
            if ctx.人:
                slots['主'] = ctx.人
        elif 開關['每人'] and (subj.lower_ in EVERYW or (subj.lower_ in ('each', 'every') and any((c.lower_ == 'of' for c in subj.children))) or (subj.lemma_.lower() == 'person' and any((c.lower_ in ('each', 'every') for c in subj.children)))):
            stype = '物'
            slots['主'] = 'person'
            slots['主各'] = '1'
        elif subj.lower_ in PRON_G:
            stype = '人' if subj.lower_ in ('they', 'we', 'you', 'them', 'us') else '物'
            if ctx.主:
                slots['主'] = ctx.主
        else:
            f = _np_forms(subj, d)
            if '名' not in f and _lw(subj) in ctx.names:
                f['名'] = _lw(subj)
            if '名' in f and (subj.pos_ == 'PROPN' or f['名'] in ctx.names):
                stype = '人'
                slots['主'] = f['名']
            else:
                stype = '物'
                slots['主'] = f.get('片', f.get('頭'))
            for k in ('頭', '名', '屬', '片', 'of頭', 'of片'):
                if k in f:
                    slots['主' + k] = f[k]
            if subj.lemma_.lower() in ('each', 'every') or any((c.lower_ in ('each', 'every') for c in subj.children)):
                slots['主各'] = '1'
    used_nouns = set()
    for k, n in enumerate(nums, 1):
        slots[f'數{k}'] = A.fstr(n['val'])
        h = _num_noun(d, n)
        if h is not None:
            used_nouns.add(h.i)
            f = _np_forms(h, d)
            for kk, v in f.items():
                slots[f"物{k}{(kk if kk != '頭' else '')}"] = v
    for t in toks:
        if t.dep_ in ('prep', 'agent', 'dative') or (t.pos_ == 'ADP' and t.lower_ in ('than', 'as')) or (t.pos_ == 'SCONJ' and t.lower_ in ('than', 'as')):
            po = [c for c in t.children if c.dep_ in ('pobj', 'pcomp', 'nsubj', 'dobj')]
            if not po:
                nx = next((x for x in toks[t.i + 1:t.i + 4] if x.pos_ in ('NOUN', 'PROPN', 'PRON')), None)
                po = [nx] if nx is not None else []
            if not po:
                continue
            p = po[0]
            nm = 'than' if t.lower_ == 'than' else t.lower_
            if f'介{nm}' in slots:
                nm = nm + '2'
                if f'介{nm}' in slots:
                    continue
            if p.lower_ in PRON_P and ctx.人:
                slots[f'介{nm}'] = ctx.人
                continue
            f = _np_forms(p, d)
            if not f:
                continue
            slots[f'介{nm}'] = f.get('名') or f.get('片') or f['頭']
            for kk in ('頭', '屬', '片', 'of頭'):
                if kk in f:
                    slots[f'介{nm}{kk}'] = f[kk]
    ci = None
    if 'than' in low:
        ci = max((k for k, w in enumerate(low) if w == 'than'))
    elif low.count('as') >= 2:
        ci = max((k for k, w in enumerate(low) if w == 'as'))
    if ci is not None:
        for x in toks[ci + 1:ci + 7]:
            if x.pos_ in ('VERB', 'AUX') and x.lower_ not in ("'s",):
                break
            if x.lower_ in PRON_P and ctx.人:
                slots['比'] = ctx.人
                break
            if x.pos_ in ('NOUN', 'PROPN'):
                while x.dep_ == 'compound' and x.head.i > x.i and (x.head.pos_ in ('NOUN', 'PROPN')):
                    x = x.head
                f = _np_forms(x, d)
                slots['比'] = f.get('名') or f.get('片') or f['頭']
                for kk in ('頭', '屬', '片', 'of頭', 'of片'):
                    if kk in f:
                        slots['比' + kk] = f[kk]
                for c in x.children:
                    if c.dep_ == 'prep' and c.lower_ in ('from', 'in', 'at', 'on'):
                        po = [y for y in c.children if y.dep_ == 'pobj']
                        if po:
                            f2 = _np_forms(po[0], d)
                            slots['比介'] = f2.get('名') or f2.get('片') or f2['頭']
                break
    if root is not None:
        ob = [c for c in root.children if c.dep_ in ('dobj', 'attr', 'oprd') and c.i not in used_nouns]
        if ob:
            f = _np_forms(ob[0], d)
            if f:
                slots['受'] = f.get('名') or f.get('片') or f['頭']
                slots['受頭'] = f['頭']
    tw = [x for x in low if x in Z.TIME_NOUNS and x not in ('day', 'week', 'month', 'year', 'start', 'end', 'beginning')]
    if tw:
        slots['時'] = tw[0]
    if ctx.人:
        slots['前人'] = ctx.人
    if ctx.物:
        slots['前物'] = ctx.物
    if ctx.主:
        slots['前主'] = ctx.主
    slots['動'] = verb
    mk = set()
    sl = set(low)
    if 'than' in sl and (sl & COMPAR or any((t.tag_ in ('JJR', 'RBR') for t in toks))):
        mk.add('比')
    elif sl & COMPAR - {'more', 'later', 'earlier'} and nums:
        mk.add('較')
    if any((n['kind'] == '倍' for n in nums)) or 'times' in sl:
        mk.add('倍')
    if low.count('as') >= 2:
        mk.add('同')
    for k, t in enumerate(toks):
        if low[k] in PER_DET and k + 1 < len(toks):
            nx = toks[k + 1]
            if low[k] in ('per', 'each', 'every') or nx.lemma_.lower() in TIMEU:
                if low[k] in ('a', 'an') and (not (k > 0 and (nums or '$' in low[:k]))):
                    continue
                if low[k] in ('each', 'every') and subj is not None and (k <= subj.i):
                    mk.add('各')
                    continue
                mk.add('每')
                nf = nx if nx.pos_ in ('NOUN', 'PROPN') else next((x for x in toks[k + 1:k + 4] if x.pos_ in ('NOUN', 'PROPN')), None)
                if nf is not None and '每' not in slots:
                    slots['每'] = nf.lemma_.lower()
    if '$' in low or any((n['kind'] == '$' for n in nums)) or sl & {'dollar', 'dollars', 'cents', 'cent'}:
        mk.add('$')
    if any((n['kind'] == '%' for n in nums)):
        mk.add('%')
    if any((n['kind'] in ('分', '%') and n['j'] < len(toks) and (toks[n['j']].lower_ == 'of' or (n['j'] + 1 < len(toks) and toks[n['j'] + 1].lower_ == 'of')) for n in nums)):
        mk.add('之')
    if sl & LEFTW:
        mk.add('剩')
    if mk & {'比', '較'} and sl & NEGCMP:
        mk.add('少')
    if slots.get('主') and ctx.帳:
        ob = [slots.get('物1片'), slots.get('物1'), slots.get('物1of頭')] if '物1' in slots else [ctx.物]
        if any((o and (key(slots['主']), key(o)) in ctx.帳 for o in ob)):
            mk.add('續')
    if sl & AGAINW and '比' not in mk:
        mk.add('再')
    if sl & TOTALW:
        mk.add('合')
    if sl & CONDW:
        mk.add('若')
    if 'not' in sl or "n't" in sl or 'no' in sl:
        mk.add('否')
    if 'for' in low and any((n['kind'] == '$' and n['i'] > 0 and (low[n['i'] - 1] in ('for', '$')) and (n['i'] < 2 or low[n['i'] - 1] == 'for' or low[n['i'] - 2] == 'for') for n in nums)):
        mk.add('換')
    if '介to' in slots and V2C.get(verb) in ('失', '得'):
        mk.add('給')
    if 開關['每人'] and slots.get('主各') and (slots.get('主') == 'person'):
        mk.add('各')
    vcls = V2C.get(verb, '他')
    shape = stype + ':' + ''.join((n['kind'] for n in nums)) if nums else stype + ':0'
    mks = ''.join(sorted(mk))
    keys = {'細': f'{verb}|{mks}|{shape}', '類': f'{vcls}|{mks}|{shape}', '標': f'*|{mks}|{shape}'}
    sig = sorted({re.sub('\\d$', '', k[1:]) for k in slots if re.fullmatch('介[a-z]+\\d?', k)})
    if '物1of頭' in slots:
        sig.append('of物')
    if '受' in slots:
        sig.append('受')
    if '時' in slots:
        sig.append('時')
    sig = '+'.join(sig) or '-'
    keys['類簽'] = f'{vcls}|{mks}|{shape}|{sig}'
    keys['標簽'] = f'*|{mks}|{shape}|{sig}'
    return {'text': text, '動': verb, '類': vcls, '標記': mks, '形狀': shape, '鍵': keys, '槽': slots, '數': nums, '主種': stype, '容器': list(ctx.容器)}
FORMS = ('', '名', '屬', '頭', '片', '片1', '片2', '片3', 'of頭', 'of片', '頭of', '介')
ROLE_TAIL = ['介to', '介on', '介for', '介in', '介at', '介from', '介of', '介with', '介by', '介per', '介in2', '介on2', '介for2', '每', '時', '受', '前人', '前物', '前主', '動']

def roles(f):
    if '角' in f:
        return f['角']
    S = f['槽']
    order = ['主', '比']
    nk = sorted({int(m.group(1)) for k in S for m in [re.match('[數物](\\d+)', k)] if m})
    order += [f'物{k}' for k in nk]
    order += ['介than', '介as', '介as2'] + ROLE_TAIL
    order += sorted({re.sub('(名|屬|頭|片|of頭|of片|頭of|介)$', '', k) for k in S if k.startswith('介')} - set(order))
    out = []
    for r in order:
        forms = [S[r + s] for s in FORMS if r + s in S]
        if not forms:
            continue
        prim = S.get(r) or forms[0]
        if r.startswith('物'):
            prim = S.get(r + '片') or prim
            if S.get(r) in PIECEW and (S.get(r + 'of片') or S.get(r + 'of頭')):
                prim = S.get(r + 'of片') or S.get(r + 'of頭')
        out.append((r, prim, {key(x) for x in forms}))
    f['角'] = out
    return out

def to_template(lines_ps, f, with_surface=False):
    S = f['槽']
    keyed = [(r, ks) for r, _, ks in roles(f)]
    nums = [(k, Fraction(S[k])) for k in S if re.fullmatch('數\\d+', k)]
    bad = []
    out = []
    surf = {}
    for ps in lines_ps:
        tp = []
        for k, t in enumerate(ps):
            if t in STRUCT or (k + 1 < len(ps) and ps[k + 1] == '('):
                tp.append(t)
                continue
            v = A.frac(t)
            if v is not None:
                hit = next((nk for nk, nv in nums if nv == v), None) or next((f'-{nk}' for nk, nv in nums if nv == -v and v != 0), None) or next((f'%{nk}' for nk, nv in nums if nv / 100 == v), None)
                if hit:
                    tp.append('〈' + hit + '〉')
                elif t in ('0', '1'):
                    tp.append(t)
                else:
                    tp.append(t)
                    bad.append(t)
                continue
            if t.startswith('"'):
                tp.append('〈標籤〉')
                continue
            kt = key(t)
            hit = next((k for k, kv in keyed if kt in kv), None)
            if hit:
                tp.append('〈' + hit + '〉')
                surf.setdefault(hit, t)
            else:
                tp.append(t.lower())
                if kt not in ALLOW_LIT and t.lower() not in ALLOW_LIT and (not (A.US and kt in A.US)):
                    bad.append(t)
        out.append(tuple(tp))
    if with_surface:
        return (tuple(sorted(out)), bad, surf)
    return (tuple(sorted(out)), bad)

def tkey(tpl):
    out = []
    for tp in tpl:
        tp = list(tp)
        if tp and tp[0] != 'ask' and (len(tp) >= 2) and (tp[-1] == ')') and (tp[-2] in A.TIME_END):
            tp[-2] = '〈時點〉'
        out.append(tuple(tp))
    return tuple(sorted(out))

def fill(tpl, f, surface=None):
    S = f['槽']
    out = []
    for tp in tpl:
        ps = []
        for t in tp:
            if t.startswith('〈') and t.endswith('〉'):
                nm = t[1:-1]
                if nm == '標籤':
                    ps.append(f'''"{f['text']}"''')
                    continue
                sign, pct = ('', False)
                if nm.startswith('-'):
                    sign, nm = ('-', nm[1:])
                if nm.startswith('%'):
                    pct, nm = (True, nm[1:])
                if surface and nm in surface and (not sign) and (not pct):
                    ps.append(surface[nm])
                    continue
                if nm.startswith('數'):
                    if nm not in S:
                        return None
                    v = S[nm]
                else:
                    v = next((p for r, p, _ in roles(f) if r == nm), None)
                    if v is None:
                        return None
                if pct:
                    v = f'{v}/100'
                if sign:
                    v = A.fstr(-Fraction(v))
                ps.append(v)
            else:
                ps.append(t)
        out.append(ps)
    return out

def canon(lines_ps):
    q = []
    for ps in lines_ps:
        x = []
        for t in ps:
            v = A.frac(t)
            if v is not None:
                x.append(A.fstr(v))
            elif t in STRUCT:
                x.append(t)
            elif t.startswith('"'):
                x.append('〈標籤〉')
            else:
                x.append(key(t))
        if x and x[0] != 'ask' and (len(x) >= 2) and (x[-1] == ')') and (x[-2] in A.TIME_END):
            x[-2] = '〈時點〉'
        q.append('|'.join(x))
    return tuple(sorted(q))

def parse_lines(lines):
    by = collections.defaultdict(list)
    for ln in lines:
        m = LINE_RE.match(ln.strip())
        if not m:
            continue
        info, n = (m.group(1), int(m.group(3)))
        if info.startswith(('skip', 'unread(', '未讀（')):
            by[n]
            continue
        by[n].append(A.pieces(info))
    return by
_GOLD = None

def gold():
    global _GOLD
    if _GOLD is None:
        _GOLD = {}
        for x in A.ANS.read_text(encoding='utf-8').splitlines():
            if x.strip():
                r = json.loads(x)
                _GOLD[r['id']] = A.frac(r.get('answer', r.get('gold')))
    return _GOLD

def load(path=DATA):
    import 範圍守門 as G
    raw = json.loads(Path(path).read_text(encoding='utf-8'))['題']
    keep = {p for p, _ in G.過濾([(p, d['q']) for p, d in raw.items()])}
    g = gold()
    D = {}
    for pid, d in raw.items():
        if pid not in keep:
            continue
        D[pid] = {'id': pid, 'q': d['q'], '句': d['句'], '行': parse_lines(d['lines']), 'lines': d['lines'], '標答': g.get(pid), '名': frozenset(d.get('原名') or A.problem_names(d['句']))}
    return D

def is_q(s):
    return s.strip().endswith('?') or bool(re.match('(?i)\\s*(how|what|calculate|find|determine|compute)\\b', s))

def qn_of(d):
    for k in range(len(d['句']), 0, -1):
        if is_q(d['句'][k - 1]):
            return k
    return len(d['句'])

def render_lines(sents, by):
    out = []
    for n in sorted(by):
        for ps in by[n]:
            out.append(f'{A.render(ps)}. "{sents[n - 1]}" #{n}')
    return out

def solve(sents, by):
    return A.solve_cached(render_lines(sents, by))

def features_problem(d, by=None, reader=None):
    texts = d['句']
    docs(texts)
    ctx = Ctx(d['名'])
    out = {}
    for n, s in enumerate(texts, 1):
        f = 特徵(s, ctx)
        out[n] = f
        if reader is not None:
            got = reader(f)
            ctx.see(f, got or [])
        else:
            ctx.see(f, (by or d['行']).get(n, []))
    return out
COND_HEAD = re.compile('(?i)^\\s*(if|when|given that|assuming that|assuming|suppose that|suppose)\\s+')

def pre_text(sents, qn):
    Qm, _ = qmod()
    s = sents[qn - 1]
    f, _ = Qm.read_frame(s, sents[:qn - 1])
    if f is None:
        return None
    pre = ' '.join((t['w'] for t in Qm.tl(s)[:f['前']])).strip(' ,')
    if 開關['amp接回']:
        s0 = html.unescape(s)
        for m in re.finditer('(\\w+)&(\\w+)', s0):
            pre = pre.replace(f'{m.group(1)} & {m.group(2)}', m.group(0))
    if not pre or not any((A.is_bad(t) for t in A.norm(pre, frozenset()))):
        return None
    pre = COND_HEAD.sub('', pre)
    return pre[:1].upper() + pre[1:] + '.'

def pre_feature(d, by):
    qn = qn_of(d)
    pre = pre_text(d['句'], qn)
    if pre is None:
        return None
    ctx = Ctx(d['名'])
    for n, s in enumerate(d['句'], 1):
        if n == qn:
            break
        f = 特徵(s, ctx)
        ctx.see(f, by.get(n, []))
    return 特徵(pre, ctx)

def split_ids(ids):
    return A.split_ids(ids)
LEVELS = ('細', '類', '標')
LEVELS_細鍵 = ('細', '類簽', '類', '標簽', '標')
細鍵門檻 = 0.8

def levels():
    return LEVELS_細鍵 if 開關['細鍵'] else LEVELS

class Reader:

    def __init__(self):
        self.rules = {}

    def learn(self, items, D, labels):
        LV = levels()
        cnt = {lv: collections.defaultdict(collections.Counter) for lv in LV}
        lit = {lv: collections.defaultdict(collections.Counter) for lv in LV}
        probs = {lv: collections.defaultdict(lambda: collections.defaultdict(set)) for lv in LV}
        for pid, n, f in items:
            L = facts(labels[pid].get(n, []))
            tpl, bad = to_template(L, f)
            if bad:
                continue
            tk = tkey(tpl)
            for lv in LV:
                k = f['鍵'].get(lv)
                if k is None:
                    continue
                cnt[lv][k][tk] += 1
                lit[lv][k, tk][tpl] += 1
                probs[lv][k][tk].add(pid)
        cand = {}
        for lv in LV:
            for k, c in cnt[lv].items():
                tk, m = c.most_common(1)[0]
                if len(probs[lv][k][tk]) >= MIN_PROB:
                    tpl = lit[lv][k, tk].most_common(1)[0][0]
                    cand[lv, k] = {'tpl': tpl, '出現': m, '題': len(probs[lv][k][tk]), '命中': 0, '對': 0, '同': 0, '鍵總': sum(c.values()), '例': [], '錯例': []}
        for pid, n, f in items:
            for lv in LV:
                r = cand.get((lv, f['鍵'].get(lv)))
                if r is None:
                    continue
                j = judge_atom(D[pid], labels[pid], n, f, r['tpl'])
                if j is None:
                    continue
                r['命中'] += 1
                r['同'] += j == '同'
                r['對'] += j != '錯'
                if j != '錯' and len(r['例']) < 3:
                    r['例'].append({'題號': pid, '原子句': f['text'], '標準寫法': [A.render(x) for x in fill(r['tpl'], f)]})
                if j == '錯' and len(r['錯例']) < 2:
                    r['錯例'].append({'題號': pid, '原子句': f['text'], '讀': [A.render(x) for x in fill(r['tpl'], f)], '標籤': [A.render(x) for x in labels[pid].get(n, [])]})

        def _thr(lv):
            return max(MIN_PREC, 細鍵門檻) if 細鍵門檻 is not None and lv in ('類簽', '標簽') else MIN_PREC
        self.rules = {k: r for k, r in cand.items() if r['命中'] and r['對'] / r['命中'] >= _thr(k[0])}
        self.cand = cand
        self.list_on = False
        st = {'命中': 0, '對': 0, '題': set(), '例': []}
        for pid, n, f in items:
            if self._direct(f)[0] is not None:
                continue
            got = self._list(f)
            if got is None:
                continue
            st['命中'] += 1
            L = facts(labels[pid].get(n, []))
            ok = canon(got) == canon(L) or equivalent(D[pid], labels[pid], n, got)
            if ok:
                st['對'] += 1
                st['題'].add(pid)
                if len(st['例']) < 3:
                    st['例'].append({'題號': pid, '原子句': f['text'], '讀': [A.render(x) for x in got]})
        self.list_stat = {'命中': st['命中'], '對': st['對'], '題': len(st['題']), '例': st['例']}
        self.list_on = len(st['題']) >= MIN_PROB and st['命中'] and (st['對'] / st['命中'] >= MIN_PREC)
        return self

    def _direct(self, f):
        for lv in levels():
            r = self.rules.get((lv, f['鍵'].get(lv)))
            if r is None:
                continue
            got = fill(r['tpl'], f)
            if got is not None:
                return (got, (lv, f['鍵'][lv]))
        return (None, None)

    def _list(self, f):
        nums = f['數']
        if len(nums) < 2 or len({n['kind'] for n in nums}) != 1 or nums[0]['kind'] not in ('n', '$'):
            return None
        S = f['槽']
        if not all((f'物{k}' in S for k in range(1, len(nums) + 1))) and nums[0]['kind'] == 'n':
            return None
        out = []
        for k in range(1, len(nums) + 1):
            S2 = {x: v for x, v in S.items() if not re.match('[數物]\\d', x)}
            S2['數1'] = S[f'數{k}']
            for x, v in S.items():
                m = re.match('物(\\d+)(.*)$', x)
                if m and int(m.group(1)) == k:
                    S2['物1' + m.group(2)] = v
            sh = f['形狀'].split(':')[0] + ':' + nums[0]['kind']
            g = dict(f, 槽=S2, 形狀=sh, 鍵={'細': f"{f['動']}|{f['標記']}|{sh}", '類': f"{f['類']}|{f['標記']}|{sh}", '標': f"*|{f['標記']}|{sh}"})
            g.pop('角', None)
            got, rk = self._direct(g)
            if not got:
                return None
            out += got
        return out

    def read(self, f):
        if 開關['數字詞守門'] and f['形狀'].endswith(':0') and NUMWORD_GUARD_RE.search(f['text']):
            return (None, None)
        if 開關['來源']:
            got = source_transfer(f)
            if got is not None:
                return (got, ('推', '來源轉移'))
        if 開關['速率']:
            r = rate_construct(f)
            if r is not None:
                return r
        got, rk = self._direct(f)
        if got == [] and f['數'] and 開關['空讀守門']:
            return (None, None)
        if got is not None:
            return (got, rk)
        for lv in ('類', '標'):
            tpl = getattr(self, 'extra', {}).get((lv, f['鍵'][lv]))
            if tpl is not None:
                got = fill(tpl, f)
                if got is not None:
                    return (got, ('補', f['鍵'][lv]))
        if getattr(self, 'list_on', False):
            got = self._list(f)
            if got is not None:
                return (got, ('列', '並列數量'))
        return (None, None)

    def dump(self):
        out = []
        for (lv, k), r in sorted(self.rules.items(), key=lambda kv: (-kv[1]['對'], kv[0])):
            out.append({'層': lv, '構式': k, '標準模板': [''.join((x if x in STRUCT else x + ' ' for x in tp)).replace(' ,', ',').replace(' )', ')').replace('( ', '(').strip() for tp in r['tpl']], '出現': r['出現'], '題': r['題'], '命中': r['命中'], '對': r['對'], '同': r['同'], '命中率': round(r['對'] / r['命中'], 3), '例': r['例'], '模板': [list(tp) for tp in r['tpl']]})
        return out

    @classmethod
    def load(cls, path):
        j = json.loads(Path(path).read_text(encoding='utf-8'))
        self = cls()
        self.rules = {(r['層'], r['構式']): {'tpl': tuple((tuple(x) for x in r['模板'])), '對': r['對'], '命中': r['命中']} for r in j['規則']}
        self.list_on = bool(j['_meta'].get('並列數量開'))
        return self

def rate_construct(f):
    if len(f['數']) != 1 or f['數'][0]['kind'] != 'n':
        return None
    S = f['槽']
    obj, num = (S.get('物1'), S.get('數1'))
    if not obj or num is None:
        return None
    if CARRY_RE.search(f['text']) and S.get('主') and (f['主種'] == '人'):
        return ([['rate', '(', S['主'], ',', obj, ',', num, ',', 'trip', ')']], ('速', 'carry at a time'))
    m = CONT_RE.match(f['text'])
    if m:
        cont = lem(m.group(2).lower())
        own = key(m.group(1)) if 速率持有者 == '主' else '-'
        return ([['rate', '(', own, ',', obj, ',', num, ',', cont, ')']], ('速', "X's 容器 has"))
    return None

def source_transfer(f):
    if f['動'] not in TAKEV or f['主種'] != '人' or len(f['數']) != 1 or (f['數'][0]['kind'] != 'n'):
        return None
    S = f['槽']
    if not S.get('主') or not f.get('容器'):
        return None
    obj_keys = {key(S[k]) for k in ('物1', '物1片', '物1of頭', '物1of片') if k in S}
    cands = f['容器']
    if S.get('介from'):
        kf = {key(S[k]) for k in ('介from', '介from頭', '介from片') if k in S}
        cands = [c for c in cands if key(c[0]) in kf]
    else:
        if 來源嚴 and (not re.search('\\bof the\\b', f['text'], re.I)):
            return None
        cands = [c for c in cands if key(c[1]) in obj_keys or key(c[1]).split()[-1] in {k.split()[-1] for k in obj_keys} or (S.get('物1') in PIECEW and 'of' not in f['text'].lower())]
    if len({c for c in cands}) != 1:
        return None
    own, obj = cands[0]
    if key(own) == key(S['主']):
        return None
    return [['transfer', '(', own, ',', S['主'], ',', obj, ',', S['數1'], ',', '-', ')']]

def judge_atom(d, by, n, f, tpl):
    got = fill(tpl, f)
    if got is None:
        return None
    L = facts(by.get(n, []))
    tDS, bad, surf = to_template(L, f, True)
    if not bad and tkey(tDS) == tkey(tpl):
        return '同'
    g2 = fill(tpl, f, surface=surf)
    if g2 is not None and equivalent(d, by, n, g2):
        return '等價'
    return '錯'

def facts(L):
    return [ps for ps in L if not ps or ps[0] != 'ask']

def equivalent(d, by, n, got):
    b2 = {k: v for k, v in by.items()}
    b2[n] = list(got) + [ps for ps in by.get(n, []) if ps and ps[0] == 'ask']
    v, _ = solve(d['句'], b2)
    return v is not None and d['標答'] is not None and (v == d['標答'])

def tpl_str(tpl):
    return ' ; '.join((A.render(list(tp)) for tp in tpl)) if tpl else '∅（不寫）'
_Q = {}

def qmod():
    if not _Q:
        import 問句未知數 as Qm
        rules = json.loads((MOD / '吸收讀題' / '問句規則_20261127.json').read_text(encoding='utf-8'))['規則']
        _Q['m'] = Qm
        _Q['r'] = {(r['骨架層級'], r['骨架']): r for r in rules}
    return (_Q['m'], _Q['r'])

def read_question(sents, qn, base):
    s = sents[qn - 1]
    ask, kind, pre, sk = _read_question主線(sents, qn, base)
    if 問句規則開():
        import 問句規則 as QRule
        new = QRule.接(ask, s)
        if new != ask:
            return (new, '問句規則' if ask is None else kind, pre, sk)
    return (ask, kind, pre, sk)

def 問句規則開():
    try:
        import 問句規則 as QRule
        return QRule.開()
    except Exception:
        return False

def _read_question主線(sents, qn, base):
    Qm, QR = qmod()
    s = sents[qn - 1]
    f, sk = Qm.read_frame(s, sents[:qn - 1])
    if f is None:
        return (None, '問句讀不出', '', sk)
    T = Qm.tl(s)
    f['前人'] = Qm.last_person([Qm.tl(x) for x in sents[:qn - 1]] + [T[:f['前']]])
    pre = ' '.join((t['w'] for t in T[:f['前']])).strip(' ,')
    ts = Qm.targets(f, base)
    r = QR.get(('細', sk)) or QR.get(('粗', Qm.coarse(sk))) or QR.get(('框', Qm.sig(f)))
    if r:
        ts = [kv for kv in ts if kv[0] == r['定義種']] + [kv for kv in ts if kv[0] != r['定義種']]
    elif f['疑']:
        return (None, '問句疑點：' + '、'.join(f['疑']), pre, sk)
    if not ts:
        return (None, '問句沒有候選未知數', pre, sk)
    return (ts[0][1], ts[0][0], pre, sk)

def read_problem(sents, names, R, qn=None, atom_hook=None):
    qn = qn or next((k for k in range(len(sents), 0, -1) if is_q(sents[k - 1])), len(sents))
    docs(sents)
    ctx = Ctx(frozenset(names))
    by, per, gaps = ({}, [], 0)
    for n, s in enumerate(sents, 1):
        if n == qn:
            continue
        f = 特徵(s, ctx)
        got, rk = R.read(f)
        ctx.see(f, got or [])
        per.append({'句號': n, '原子句': s, '構式': f['鍵']['類'], '規則': '｜'.join(rk) if rk else None, '讀': [A.render(x) for x in got] if got is not None else None})
        if atom_hook:
            atom_hook(n, f, got, rk)
        if got is None:
            gaps += 1
        else:
            by[n] = got
    base = render_lines(sents, by)
    tgt, kind, pre, sk = read_question(sents, qn, base)
    pre_lines = []
    pre = pre_text(sents, qn)
    if pre:
        f = 特徵(pre, ctx)
        got, rk = R.read(f)
        per.append({'句號': qn, '原子句': pre, '構式': f['鍵']['類'], '規則': '｜'.join(rk) if rk else None, '讀': [A.render(x) for x in got] if got is not None else None, '問句前段': True})
        if got is None:
            gaps += 1
        else:
            pre_lines = [f'{A.render(ps)}. "{sents[qn - 1]}" #{qn}' for ps in got]
    lines = base + pre_lines
    return {'qn': qn, 'lines': lines, '缺口': gaps, '逐句': per, 'ask': tgt, '問句種': kind, '問句骨架': sk}

def judge(rp, sents, gold_v):
    if rp['缺口']:
        return ('拒', f"事實句缺 {rp['缺口']} 句")
    if rp['ask'] is None:
        return ('拒', rp['問句種'])
    Qm, _ = qmod()
    v, why = A.solve_cached(rp['lines'] + [Qm.ask_line(rp['ask'], sents[rp['qn'] - 1], rp['qn'])])
    if v is None:
        return ('拒', why)
    return ('對' if gold_v is not None and v == gold_v else '錯', A.fstr(v))

def judge_mixed(rp, d):
    if rp['缺口']:
        return ('拒', f"事實句缺 {rp['缺口']} 句")
    asks = [ln for ln in d['lines'] if ln.startswith('ask(')]
    if not asks:
        return ('拒', '沒有 ask')
    v, why = A.solve_cached(rp['lines'] + asks)
    if v is None:
        return ('拒', why)
    return ('對' if v == d['標答'] else '錯', A.fstr(v))
VAR = MOD / '資訊句' / '變形題' / '變形題.jsonl'
NUMWORD_RE = re.compile('\\b(zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|dozen|half|twice|double|triple|thrice|quarter|third|thirds|fourth|fifth|once)\\b', re.I)

def sentences(q):
    return 題文正規.切句(q, '縮寫合併')
_ATOM = {}

def _攤平():
    import 並列攤平
    return 並列攤平

def 並列攤平_開():
    try:
        return bool(_攤平().開())
    except Exception:
        return False

def atomize(q):
    ck = (q, getattr(Z, '省略開', False), getattr(Z, '比較並列開', False), getattr(Z, '並列組時序開', False), 並列攤平_開())
    if ck in _ATOM:
        return list(_ATOM[ck])
    out = []
    for s in sentences(q):
        if is_q(s):
            out.append(s)
            continue
        try:
            out += [a['text'] for a in Z.解壓(s)]
        except Exception:
            out.append(s)
    if ck[-1]:
        out = _攤平().展(out)
    _ATOM[ck] = list(out)
    return out
_ATOM詳 = {}

def atomize詳(q):
    ck = (q, getattr(Z, '省略開', False), getattr(Z, '比較並列開', False), getattr(Z, '並列組時序開', False), 並列攤平_開())
    if ck in _ATOM詳:
        return [dict(x) for x in _ATOM詳[ck]]
    out = []
    for s, 對位 in P.句位(q):
        whole = [P.換題位(對位, [0, len(s)])]
        if is_q(s):
            out.append({'text': s, '跨度': whole, '補': []})
            continue
        try:
            for a in Z.解壓(s):
                d = {'text': a['text'], '跨度': [P.換題位(對位, x) for x in a.get('跨度') or [[0, len(s)]]], '補': [{'字': b['字'], '補自': P.換題位(對位, b['補自'])} for b in a.get('補') or []]}
                sub = _攤平().攤(a['text']) if ck[-1] else None
                if sub:
                    out += [dict(d, text=t) for t in sub]
                else:
                    out.append(d)
        except Exception:
            out.append({'text': s, '跨度': whole, '補': []})
    _ATOM詳[ck] = [dict(x) for x in out]
    return out

def load_variants():
    import 範圍守門 as G
    rows = [json.loads(x) for x in VAR.read_text(encoding='utf-8').splitlines() if x.strip()]
    keep = {p for p, _ in G.過濾([(r['原題'], r['原q']) for r in rows])}
    out = []
    for r in rows:
        if r['原題'] not in keep:
            continue
        r = dict(r)
        r['數字詞不變'] = [m.group(0).lower() for m in NUMWORD_RE.finditer(r['原q'])] == [m.group(0).lower() for m in NUMWORD_RE.finditer(r['q'])]
        out.append(r)
    return out

def train_reader(D, tr, labels, F):
    items = [(pid, n, f) for pid in tr for n, f in F[pid].items() if n != qn_of(D[pid])]
    for pid in tr:
        fp = pre_feature(D[pid], labels[pid])
        if fp is not None:
            items.append((pid, qn_of(D[pid]), fp))
    return Reader().learn(items, D, labels)

def atom_eval(D, P, R, labels_std, labels_ds):
    c = collections.Counter()
    for pid in P:
        d = D[pid]
        qn = qn_of(d)
        ctx = Ctx(d['名'])
        for n, s in enumerate(d['句'], 1):
            f = 特徵(s, ctx)
            if n == qn:
                continue
            got, rk = R.read(f)
            ctx.see(f, got or [])
            c['句'] += 1
            if got is None:
                continue
            c['讀出'] += 1
            if rk[0] in ('列', '補', '推'):
                c['並列數量讀出'] += 1
                for nm, lab in (('標準寫法：', labels_std[pid]), ('DeepSeek原寫法：', labels_ds[pid])):
                    L = lab.get(n, [])
                    j = '同' if canon(got) == canon(L) else '等價' if equivalent(d, lab, n, got) else '錯'
                    c[nm + j] += 1
                continue
            tpl = R.rules[rk]['tpl']
            j = judge_atom(d, labels_std[pid], n, f, tpl)
            c['標準寫法：' + j] += 1
            j2 = judge_atom(d, labels_ds[pid], n, f, tpl)
            c['DeepSeek原寫法：' + j2] += 1
    c = dict(c)
    c['讀出率'] = round(c.get('讀出', 0) / max(c['句'], 1), 4)
    c['跟標準寫法一致率（同／讀出）'] = round(c.get('標準寫法：同', 0) / max(c.get('讀出', 0), 1), 4)
    c['讀對率（同＋等價）／讀出'] = round((c.get('標準寫法：同', 0) + c.get('標準寫法：等價', 0)) / max(c.get('讀出', 0), 1), 4)
    return c

def whole_eval(D, P, R, keep_rows=False):
    c, cm = (collections.Counter(), collections.Counter())
    rows = {}
    for pid in P:
        d = D[pid]
        rp = read_problem(d['句'], d['名'], R, qn_of(d))
        j, why = judge(rp, d['句'], d['標答'])
        c[j] += 1
        jm, _ = judge_mixed(rp, d)
        cm[jm] += 1
        if keep_rows:
            rows[pid] = {'判': j, '值或理由': why, '混合判': jm, 'ask': rp['ask'], '逐句': rp['逐句']}
    return (dict(c), dict(cm), rows)

def var_eval(V, R, orig_pure, D=None):
    out = collections.defaultdict(collections.Counter)
    rows = []
    pairs = collections.Counter()
    pair_ex = []
    for r in V:
        sents = atomize(r['q'])
        names = A.problem_names(sentences(r['q']))
        rp = read_problem(sents, names, R)
        if D is not None and r['型'] == 'a' and r['數字詞不變'] and (r['原題'] in D):
            d0 = D[r['原題']]
            rp0 = read_problem(d0['句'], d0['名'], R, qn_of(d0))
            P0 = [x for x in rp0['逐句'] if not x.get('問句前段')]
            P1 = [x for x in rp['逐句'] if not x.get('問句前段')]
            if len(P0) != len(P1):
                pairs['原子句數不同（不配對）'] += 1
            else:
                for x0, x1 in zip(P0, P1):
                    if x0['讀'] is None:
                        pairs['原題沒讀出'] += 1
                        continue
                    pairs['原題讀出'] += 1
                    if x1['讀'] is None:
                        pairs['原題讀出→變形沒讀出'] += 1
                        if len(pair_ex) < 6:
                            pair_ex.append({'id': r['id'], '原': x0, '變': x1})
                        continue
                    if x0['規則'] != x1['規則']:
                        pairs['原題讀出→變形讀出（換了規則）'] += 1
                        continue
                    pairs['原題讀出→變形讀出（同規則）'] += 1
                    nums1 = {A.fstr(n['val']) for n in _num_tokens(doc(x1['原子句']))}
                    got_nums = {A.fstr(A.frac(t)) for ln in x1['讀'] for t in A.pieces(ln) if A.frac(t) is not None}
                    if x0['讀'] and got_nums - nums1 - {'0', '1'} - {A.fstr(-Fraction(v)) for v in nums1} - {A.fstr(Fraction(v) / 100) for v in nums1}:
                        pairs['同規則但讀法有不是新句的數'] += 1
                    elif x0['讀'] != x1['讀'] or not x0['讀']:
                        pairs['同規則且數字跟著換（或都不寫）'] += 1
                    else:
                        pairs['同規則且讀法逐字相同（數字沒換到的句）'] += 1
        j, why = judge(rp, sents, A.frac(r['答']))
        tags = [f"{r['型']}"]
        if r['型'] == 'a':
            tags.append('a（數字詞不變）' if r['數字詞不變'] else 'a（數字詞被改，不算）')
        for t in tags:
            out[t][j] += 1
            out[t]['事實句'] += sum((1 for x in rp['逐句']))
            out[t]['事實句讀出'] += sum((1 for x in rp['逐句'] if x['讀'] is not None))
            op = orig_pure.get(r['原題'])
            if op:
                out[t][f'原題{op}→變形{j}'] += 1
        rows.append({'id': r['id'], '型': r['型'], '數字詞不變': r['數字詞不變'], '原題': r['原題'], '判': j, '值或理由': why, '原題純程式': orig_pure.get(r['原題']), 'ask': rp['ask'], '逐句': rp['逐句'], 'q': r['q'], '答': r['答']})
    st = {k: dict(v) for k, v in out.items()}
    st['a型逐原子句配對（數字詞不變）'] = dict(pairs)
    st['a型配對：原讀出變沒讀出例'] = pair_ex
    return (st, rows)

def main():
    t0 = time.time()
    A.US = A.unitset()
    OUTD.mkdir(exist_ok=True)
    std_path = OUTD / '資料_標準.json'
    if not std_path.exists():
        raise SystemExit('先跑 正規化.py（產生 構式\\資料_標準.json）')
    D = load()
    DS = load(std_path)
    ids = sorted(D, key=lambda s: int(s.split('-')[1]))
    tr, te = split_ids(ids)
    labels_ds = {p: D[p]['行'] for p in ids}
    labels_std = {p: DS[p]['行'] for p in ids}
    F = {p: features_problem(D[p], labels_std[p]) for p in ids}
    print(f'題 {len(ids)}（學 {len(tr)}／驗 {len(te)}） 特徵 {time.time() - t0:.0f}s', flush=True)
    V = load_variants()
    res = {'作者': WHO, '日期': '2026-11-27', '題': len(ids), '學': len(tr), '驗': len(te), '變形題': len(V), '程式腦': hashlib.sha1((MOD / '資訊句' / '程式腦.py').read_bytes()).hexdigest()[:8], '對照 #348 v0（解壓後、吸收.py 骨架）': {'整題純程式': {'學': {'拒': 1194}, '驗': {'拒': 298}}, '驗收敘述句（原子句層）讀出': '165/1192'}, '設定': {}}
    best = None
    for tag, labels in (('標準寫法', labels_std), ('DeepSeek原寫法', labels_ds)):
        for prec in (0.9, 0.8, 0.7, 0.6):
            global MIN_PREC
            MIN_PREC = prec
            R = train_reader(D, tr, labels, F)
            name = f'{tag}｜門檻{prec}'
            sec = {'規則數': len(R.rules), '規則分層': dict(collections.Counter((k[0] for k in R.rules)))}
            for part, P in (('學', tr), ('驗', te)):
                sec[f'{part}_原子句'] = atom_eval(D, P, R, labels_std, labels_ds)
                w, m, _ = whole_eval(D, P, R)
                sec[f'{part}_整題純程式'] = w
                sec[f'{part}_整題混合（事實構式讀＋DeepSeek ask）'] = m
            res['設定'][name] = sec
            score = sec['學_整題純程式'].get('對', 0) - sec['學_整題純程式'].get('錯', 0)
            print(name, json.dumps({k: v for k, v in sec.items() if '整題' in k or k == '規則數'}, ensure_ascii=False), f'{time.time() - t0:.0f}s', flush=True)
            if best is None or score > best[0]:
                best = (score, name, prec, labels)
    _, name, prec, labels = best
    MIN_PREC = prec
    R = train_reader(D, tr, labels, F)
    res['主設定（依學習集整題 對−錯 選）'] = name
    _, _, rows_tr = whole_eval(D, tr, R, keep_rows=True)
    _, _, rows_te = whole_eval(D, te, R, keep_rows=True)
    orig_pure = {p: r['判'] for p, r in {**rows_tr, **rows_te}.items()}
    vstat, vrows = var_eval(V, R, orig_pure, D)
    trs = set(tr)
    vsplit = collections.defaultdict(collections.Counter)
    for x in vrows:
        if x['型'] == 'a' and (not x['數字詞不變']):
            continue
        sp = '學' if x['原題'] in trs else '驗' if x['原題'] in set(te) else '不在1577'
        vsplit[f"{x['型']}｜原題在{sp}"][x['判']] += 1
    res['變形題（主設定）'] = vstat
    res['變形題依原題切分'] = {k: dict(v) for k, v in vsplit.items()}
    res['規則'] = R.dump()
    ex = {}
    for pid, r in rows_te.items():
        if r['判'] == '對' and any((x['讀'] for x in r['逐句'])):
            ex['原題（驗收集）'] = {'題號': pid, '原題': D[pid]['q'], '原子句→構式→標準資訊句': r['逐句'], 'ask': r['ask'], '程式腦答': r['值或理由'], '標答': fstr_(D[pid]['標答']), '判': '對'}
            break
    if '原題（驗收集）' not in ex:
        for pid, r in rows_tr.items():
            if r['判'] == '對' and any((x['讀'] for x in r['逐句'])):
                ex['原題（學習集）'] = {'題號': pid, '原題': D[pid]['q'], '原子句→構式→標準資訊句': r['逐句'], 'ask': r['ask'], '程式腦答': r['值或理由'], '標答': fstr_(D[pid]['標答']), '判': '對'}
                break
    cand_v = [x for x in vrows if x['判'] == '對' and x['型'] == 'a' and x['數字詞不變']] + [x for x in vrows if x['判'] == '對'] + sorted([x for x in vrows if x['型'] == 'a' and x['數字詞不變']], key=lambda x: -sum((1 for y in x['逐句'] if y['讀'] is not None)) / max(len(x['逐句']), 1))
    if cand_v:
        x = cand_v[0]
        ex['變形題'] = {'id': x['id'], '型': x['型'], '變形題': x['q'], '原子句→構式→標準資訊句': x['逐句'], 'ask': x['ask'], '程式腦答或拒因': x['值或理由'], '標答': x['答'], '判': x['判'], '原題純程式': x['原題純程式']}
    res['例'] = ex
    res['錯例（驗收集純程式）'] = [{'題號': p, **{k: v for k, v in r.items() if k != '逐句'}, '逐句': r['逐句']} for p, r in rows_te.items() if r['判'] == '錯'][:8]
    res['錯例（變形題）'] = [x for x in vrows if x['判'] == '錯'][:8]
    res['秒'] = round(time.time() - t0)
    (OUTD / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    (OUTD / '逐題.json').write_text(json.dumps({'學': rows_tr, '驗': rows_te, '變形題': vrows}, ensure_ascii=False, indent=0, default=str), encoding='utf-8')
    (OUTD / '構式規則.json').write_text(json.dumps({'_meta': {'作者': WHO, '日期': '2026-11-27', '設定': name, '並列數量開': bool(R.list_on), '並列數量統計': R.list_stat}, '規則': R.dump()}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: v for k, v in res.items() if k not in ('規則', '例', '錯例（驗收集純程式）', '錯例（變形題）')}, ensure_ascii=False, indent=1))

def fstr_(v):
    return A.fstr(v) if v is not None else None
if __name__ == '__main__':
    main()
