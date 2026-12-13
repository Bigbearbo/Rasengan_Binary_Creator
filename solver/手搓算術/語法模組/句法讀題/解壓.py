# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re
import sys
_NLP = None

def nlp():
    global _NLP
    if _NLP is None:
        import spacy
        _NLP = spacy.load('en_core_web_sm')
    return _NLP
from pathlib import Path as _Path
sys.path.append(str(_Path(__file__).resolve().parent.parent))
import 共用前處理 as _P
WORDNUM = set(_P.數字詞表(大=('hundred', 'thousand', 'million'))) | {'half', 'twice', 'double', 'triple', 'thrice', 'quarter'}
NUM_RE = re.compile('\\d+(?:[.,/]\\d+)*')
TIME_NOUNS = {'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'weekend', 'weekday', 'january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december', 'morning', 'afternoon', 'evening', 'night', 'noon', 'midnight', 'day', 'week', 'month', 'year', 'summer', 'winter', 'spring', 'fall', 'autumn', 'holiday', 'birthday', 'vacation', 'semester', 'season', 'lunch', 'breakfast', 'dinner', 'lunchtime', 'today', 'yesterday', 'tomorrow', 'tonight', 'beginning', 'end', 'start'}
TIME_ADV = {'yesterday', 'today', 'tomorrow', 'tonight', 'then', 'later', 'finally', 'afterwards', 'afterward', 'earlier', 'now'}
TIME_PREPS = {'on', 'in', 'at', 'during', 'over', 'for', 'by', 'throughout', 'this', 'last', 'next'}
PLACES = {'store', 'shop', 'supermarket', 'market', 'mall', 'school', 'park', 'library', 'zoo', 'farm', 'beach', 'bakery', 'restaurant', 'cafe', 'café', 'office', 'work', 'home', 'gym', 'museum', 'fair', 'party', 'cinema', 'theater', 'theatre', 'grocery', 'hospital', 'church', 'city', 'town', 'downtown', 'shopping', 'carnival', 'festival', 'pool', 'lake', 'river', 'camp', 'concert', 'game', 'airport', 'station', 'beachside', 'playground', 'field', 'stadium', 'kitchen', 'garden', 'yard', 'backyard', 'classroom', 'class', 'sale', 'auction', 'circus', 'aquarium', 'arcade', 'salon', 'bank', 'pharmacy', 'outlet', 'mart', 'boutique', 'dealership', 'fairground', 'neighborhood', 'village', 'county', 'country', 'state'}
LOC_PREPS = {'at', 'in', 'to', 'from', 'inside', 'near', 'around'}
JOINT_WORDS = {'together', 'total', 'combined', 'altogether', 'both', 'sum', 'overall'}
COND_MARKS = {'when', 'once'}
SEQ_ADV = {'then', 'later', 'finally', 'afterwards', 'afterward', 'earlier'}
RATE_DETS = {'a', 'an', 'each', 'every', 'per'}
SPLIT_MARKS = {'after', 'before', 'because', 'while', 'when', 'since', 'once'}
NOSPLIT_MARKS = {'if', 'unless', 'until', 'than', 'whether', 'as', 'so', 'though', 'although', 'that', 'till'}
REL_PRON = {'which', 'that', 'who', 'whom'}
SUBJ_DEPS = {'nsubj', 'nsubjpass', 'expl', 'csubj'}

def is_num(t):
    w = t.text.lower().replace(',', '')
    if NUM_RE.fullmatch(w.lstrip('$').rstrip('%')) and any((c.isdigit() for c in w)):
        return True
    return w in WORDNUM

def text_nums(s):
    out = set((x.replace(',', '') for x in NUM_RE.findall(s)))
    out |= {w for w in re.findall('[a-z]+', s.lower()) if w in WORDNUM}
    return out

def has_num(tokens):
    return any((is_num(t) for t in tokens))

def detok(words):
    s = ' '.join((w for w in words if w))
    s = re.sub('\\s+([,.;:%!?])', '\\1', s)
    s = re.sub('([$€£])\\s+', '\\1', s)
    s = re.sub("\\s+('s|'re|'ve|'ll|'d|'m|n't|')(?=\\s|$)", '\\1', s)
    s = re.sub('\\(\\s+', '(', s)
    s = re.sub('\\s+\\)', ')', s)
    s = re.sub('\\s{2,}', ' ', s).strip(' ,;:')
    return s

def sentence_out(words):
    s = detok(words).rstrip(' .')
    if not s:
        return s
    return s[0].upper() + s[1:] + '.'

class Unit:

    def __init__(self, head, kind):
        self.head = head
        self.kind = kind
        self.own = set()
        self.extra = []
        self.mark = None
        self.parent = None
        self.drop = set()
        self.time = []
        self.loc = []

def _subtree(t):
    return {x.i for x in t.subtree}

def _subject_tokens(v):
    for c in v.children:
        if c.dep_ in SUBJ_DEPS:
            ids = _subtree(c)
            for d in c.subtree:
                if d.dep_ in ('relcl', 'acl') and d.i != c.i:
                    ids -= _subtree(d)
                    ids -= {x.i for x in d.doc[max(0, d.left_edge.i - 1):d.left_edge.i] if x.dep_ == 'punct'}
            return sorted(ids)
    return None

def _governing_subject(v):
    cur = v
    for _ in range(6):
        s = _subject_tokens(cur)
        if s is not None:
            return (s, cur)
        if cur.head.i == cur.i:
            return (None, cur)
        cur = cur.head
    return (None, cur)

def _np_core(n):
    mods = [c for c in n.lefts if c.dep_ in ('compound', 'amod') and (not is_num(c)) and (c.lower_ not in ('many', 'much', 'more', 'few', 'less', 'other', 'each', 'total'))]
    return [m.i for m in mods] + [n.i]

def _is_mark(x):
    if x.dep_ == 'mark':
        return True
    return x.dep_ == 'advmod' and x.lower_ in ('when', 'once', 'whenever') and (x.i < x.head.i) and (x.i == x.head.left_edge.i)

def find_units(doc):
    root = [t for t in doc if t.head.i == t.i][0]
    units = {root.i: Unit(root, '原句')}
    order = [root]
    low = {t.lower_ for t in doc}
    joint = bool(low & JOINT_WORDS) or ' in all' in doc.text.lower()
    stack = [root]
    while stack:
        v = stack.pop()
        for c in v.subtree:
            if c.i in units or c.i == v.i:
                continue
            anc = c.head
            while anc.i not in units and anc.head.i != anc.i:
                anc = anc.head
            if anc.i not in units:
                continue
            kind = None
            if c.dep_ == 'conj' and c.pos_ in ('VERB', 'AUX') and (c.head.i in units):
                kind = '並列動詞'
            elif c.dep_ == 'ccomp' and c.pos_ in ('VERB', 'AUX') and (c.head.i in units) and (c.i < c.head.i) and (_subject_tokens(c) is not None) and (doc[c.right_edge.i].text in (',', ';') or (c.right_edge.i + 1 < len(doc) and doc[c.right_edge.i + 1].text in (',', ';'))):
                kind = '並列動詞'
            elif c.dep_ == 'conj' and c.head.i in units and (c.head.pos_ in ('VERB', 'AUX')) and (c.pos_ in ('NUM', 'NOUN', 'PROPN', 'SYM')) and has_num(c.subtree) and (not joint):
                kind = '並列數量'
            elif c.dep_ == 'conj' and c.pos_ == 'NUM' and (not joint) and (c.head.dep_ == 'pobj') and (c.head.head.dep_ == 'prep') and (c.head.head.head.i in units) and (c.head.head.head.pos_ in ('VERB', 'AUX')):
                kind = '並列數量'
                anc = c.head.head.head
            elif c.dep_ == 'relcl' and c.pos_ in ('VERB', 'AUX'):
                rp = [x for x in c.children if x.lower_ in REL_PRON and x.dep_ in ('nsubj', 'nsubjpass', 'dobj', 'pobj')]
                if any((x.lower_ == 'whose' for x in c.subtree)):
                    continue
                if c.head.lemma_.lower() in ('time', 'way', 'moment', 'reason', 'day', 'week', 'year') or c.left_edge.lower_ in ('than', 'as', 'where', 'when', 'how', 'why') or any((x.lower_ in ('where', 'when') and x.dep_ == 'advmod' for x in c.children)):
                    continue
                if rp or not _subject_tokens(c) is None:
                    kind = '關係子句'
            elif c.dep_ == 'advcl' and c.pos_ in ('VERB', 'AUX'):
                marks = [x.lower_ for x in c.children if _is_mark(x)]
                if marks and marks[0] in SPLIT_MARKS and (len(marks) == 1):
                    kind = '副詞子句'
                elif not marks and c.tag_ in ('VBG', 'VBN') and (_subject_tokens(c) is None) and (c.i < c.head.i):
                    kind = '分詞'
            elif c.dep_ == 'acl' and c.tag_ in ('VBG', 'VBN') and (c.head.pos_ in ('NOUN', 'PROPN')) and has_num([x for x in c.subtree if x.i != c.i]):
                kind = '分詞'
            if kind:
                u = Unit(c, kind)
                u.parent = units[anc.i]
                units[c.i] = u
                order.append(c)
                stack.append(c)
    for v in list(order):
        if joint or v.pos_ not in ('VERB', 'AUX'):
            continue
        for ob in [c for c in v.children if c.dep_ == 'dobj']:
            chain = [ob]
            while True:
                nx = [c for c in chain[-1].children if c.dep_ == 'conj' and c.pos_ in ('NOUN', 'PROPN', 'NUM')]
                if not nx:
                    break
                chain.append(nx[0])
            if len(chain) < 2:
                continue
            pieces = []
            for k, n in enumerate(chain):
                ids = _subtree(n)
                if k + 1 < len(chain):
                    ids -= _subtree(chain[k + 1])
                pieces.append(ids)
            if not all((has_num([doc[i] for i in p]) for p in pieces)):
                continue
            rest = _subtree(v) - _subtree(ob)
            for u2 in units.values():
                if u2.head.i in rest and u2.head.i != v.i:
                    rest -= _subtree(u2.head)
            if has_num([doc[i] for i in rest]):
                continue
            for n in chain[1:]:
                u = Unit(n, '並列受詞')
                u.parent = units[v.i]
                units[n.i] = u
                order.append(n)
    return (units, order)

def assign_tokens(doc, units):
    heads = set(units)
    for i, u in units.items():
        ids = _subtree(u.head)
        for j, u2 in units.items():
            if j != i and j in ids:
                ids -= _subtree(u2.head)
        u.own = ids
    for u in units.values():
        h = u.head
        if u.kind == '並列數量' and h.head.dep_ == 'pobj':
            V = u.parent.head
            nxt = h.right_edge.i + 1
            moved = True
            while moved:
                moved = False
                for c in V.children:
                    if c.dep_ == 'prep' and c.left_edge.i == nxt:
                        sub = _subtree(c)
                        if sub <= u.parent.own:
                            u.parent.own -= sub
                            u.own |= sub
                            nxt = max(sub) + 1
                            moved = True
    for i, u in units.items():
        h = u.head
        if u.kind in ('並列動詞', '並列數量', '並列受詞'):
            par = u.parent
            for t in doc[max(0, h.left_edge.i - 3):h.left_edge.i]:
                if t.i in par.own and (t.dep_ in ('cc', 'punct') or t.dep_ == 'preconj'):
                    par.own.discard(t.i)
                    par.drop.add(t.i)
            for c in h.children:
                if c.dep_ == 'cc' and c.i in u.own:
                    u.own.discard(c.i)
                    u.drop.add(c.i)
        if u.kind == '關係子句':
            for c in h.children:
                if c.lower_ in REL_PRON and c.dep_ in ('nsubj', 'nsubjpass', 'dobj', 'pobj'):
                    u.own.discard(c.i)
                    u.drop.add(c.i)
        if u.kind == '副詞子句':
            for c in h.children:
                if _is_mark(c):
                    u.own.discard(c.i)
                    u.drop.add(c.i)
                    u.mark = c.lower_
        for j in list(u.own):
            if doc[j].dep_ == 'punct' and doc[j].text in (',', ';', '-', '—'):
                u.own.discard(j)
                u.drop.add(j)
    for u in units.values():
        if u.parent is not None:
            lo, hi = (min(_subtree(u.head)), max(_subtree(u.head)))
            for j in (lo - 1, hi + 1):
                if 0 <= j < len(doc) and doc[j].text in (',', ';') and (j in u.parent.own):
                    u.parent.own.discard(j)
                    u.parent.drop.add(j)

def build_extra(doc, u, units):
    h = u.head
    repaired = False
    if u.kind in ('並列動詞', '副詞子句', '分詞') and (not (u.kind == '分詞' and h.dep_ == 'acl')):
        if _subject_tokens(h) is None:
            if u.kind == '並列動詞' and h.i > 0:
                pv = doc[h.i - 1]
                if pv.pos_ in ('PROPN', 'NOUN', 'PRON') and pv.i not in _subtree(h) and (pv.dep_ != 'dobj'):
                    par = u.parent
                    cc = [x for x in pv.head.children if x.dep_ == 'cc' and x.i == pv.i - 1]
                    if pv.pos_ == 'PROPN' and pv.dep_ == 'conj' and (not list(pv.children)) and (pv.i in par.own) and cc:
                        par.own.discard(pv.i)
                        par.own.discard(cc[0].i)
                        par.drop.add(cc[0].i)
                        u.extra.append((pv.i, pv.text, pv.i))
                        repaired = True
                    else:
                        return '守門：並列主詞位置可疑'
                elif pv.lower_ in ('together', 'both', 'combined', 'altogether') and pv.i not in _subtree(h) and (os.environ.get('新錯研究_並列合主') != '0'):
                    return '守門：並列主詞位置可疑'
        if u.kind == '並列動詞':
            st = [c for c in h.children if c.dep_ in SUBJ_DEPS]
            if st and st[0].pos_ in ('ADJ', 'DET', 'NUM', 'ADV') or (h.tag_ == 'VBG' and (not any((c.dep_ in ('aux', 'auxpass') for c in h.children)))):
                return '守門：並列動詞疑似誤標'
        if _subject_tokens(h) is None and (not repaired):
            subj, gov = _governing_subject(h.head)
            if subj is None:
                return '缺主詞'
            if has_num([doc[i] for i in subj]):
                return '主詞含數字'
            first = min((x for x in u.own)) if u.own else h.i
            key0 = min(first, h.i) - 0.9
            for k, i in enumerate(subj):
                u.extra.append((key0 + k * 0.001, doc[i].text, i))
            if u.kind == '並列動詞':
                if h.i == h.head.i + 2 and doc[h.head.i + 1].dep_ == 'cc':
                    return '守門：共用受詞的並列動詞'
                for c in gov.children if gov.i == h.head.i else h.head.children:
                    if c.dep_ in ('aux', 'auxpass', 'neg') and c.i < h.head.i and (not any((x.dep_ in ('aux', 'auxpass') for x in h.children))):
                        al = c.lemma_.lower()
                        fit = c.dep_ == 'neg' or (al == 'have' and h.tag_ == 'VBN') or (al == 'be' and h.tag_ in ('VBG', 'VBN')) or (c.tag_ == 'MD' and h.tag_ == 'VB') or (al == 'do' and h.tag_ == 'VB') or (al == 'to' and h.tag_ == 'VB')
                        if fit:
                            u.extra.append((h.i - 0.5 + c.i * 1e-06, c.text, c.i))
        if u.kind == '並列動詞' and h.lemma_ == h.head.lemma_:
            bare = [c for c in h.children if c.dep_ == 'dobj' and c.pos_ == 'NUM' and (not list(c.children))]
            ob = [c for c in h.head.children if c.dep_ == 'dobj' and c.pos_ == 'NOUN' and any((is_num(x) for x in c.children))]
            if bare and ob:
                for k, i in enumerate(_np_core(ob[0])):
                    if not is_num(doc[i]):
                        u.extra.append((bare[0].i + 0.5 + k * 0.001, doc[i].text, i))
        if u.kind == '分詞' and h.tag_ == 'VBG':
            u.extra.append((h.i, h.lemma_, h.i))
            u.own.discard(h.i)
        elif u.kind == '分詞' and h.tag_ == 'VBN':
            u.extra.append((h.i - 0.5, 'was', None))
    elif u.kind == '分詞':
        ant = _np_core(h.head)
        u.extra.append((h.i - 0.8, 'the' if h.head.pos_ != 'PROPN' else '', None))
        for k, i in enumerate(ant):
            u.extra.append((h.i - 0.7 + k * 0.001, doc[i].text, i))
        if h.tag_ == 'VBG':
            u.extra.append((h.i, h.lemma_, h.i))
            u.own.discard(h.i)
        else:
            u.extra.append((h.i - 0.5, 'was', None))
    elif u.kind == '並列數量':
        V = u.parent.head
        if any((c.dep_ in ('xcomp', 'ccomp') for c in V.children)):
            return '守門：並列數量的動詞帶補語'
        subj, gov = _governing_subject(V)
        if subj is None:
            return '缺主詞'
        if has_num([doc[i] for i in subj]):
            return '主詞含數字'
        s0 = min(u.own) - 0.9
        for k, i in enumerate(subj):
            u.extra.append((s0 + k * 0.001, doc[i].text, i))
        for c in V.children:
            if c.dep_ in ('aux', 'auxpass', 'neg') and c.i < V.i:
                u.extra.append((s0 + 0.1 + c.i * 1e-06, c.text, c.i))
        u.extra.append((s0 + 0.2, V.text, V.i))
        for c in V.children:
            if c.dep_ == 'prt':
                u.extra.append((s0 + 0.3, c.text, c.i))
        if h.pos_ == 'NUM' and (not [c for c in h.children if c.pos_ in ('NOUN',)]):
            ob = [c for c in V.children if c.dep_ in ('dobj', 'attr', 'npadvmod') and c.pos_ == 'NOUN' and any((is_num(x) for x in c.children))]
            if ob:
                for k, i in enumerate(_np_core(ob[0])):
                    if not is_num(doc[i]):
                        u.extra.append((h.i + 0.5 + k * 0.001, doc[i].text, i))
    elif u.kind == '並列受詞':
        V = u.parent.head
        subj, gov = _governing_subject(V)
        if subj is None:
            return '缺主詞'
        if has_num([doc[i] for i in subj]):
            return '主詞含數字'
        s0 = min(u.own) - 0.9
        for k, i in enumerate(subj):
            u.extra.append((s0 + k * 0.001, doc[i].text, i))
        for c in V.children:
            if c.dep_ in ('aux', 'auxpass', 'neg') and c.i < V.i:
                u.extra.append((s0 + 0.1 + c.i * 1e-06, c.text, c.i))
        u.extra.append((s0 + 0.2, V.text, V.i))
        for c in V.children:
            if c.dep_ == 'prt':
                u.extra.append((s0 + 0.3, c.text, c.i))
        for c in V.children:
            if c.dep_ in ('prep', 'dative') and c.i > V.i and (c.i not in _subtree(u.head)):
                ids = _subtree(c)
                if not has_num([doc[i] for i in ids]) and all((i in u.parent.own for i in ids)):
                    for i in sorted(ids):
                        u.extra.append((len(doc) + i * 0.001, doc[i].text, i))
    elif u.kind == '關係子句':
        n = h.head
        if n.lemma_.lower() in ('kind', 'type', 'sort'):
            po = [x for c in n.children if c.dep_ == 'prep' and c.lower_ == 'of' for x in c.children if x.dep_ == 'pobj']
            if po:
                n = po[0]
        ant = _np_core(n)
        rp = [c for c in h.children if c.lower_ in REL_PRON and c.dep_ in ('nsubj', 'nsubjpass', 'dobj', 'pobj')]
        if rp and rp[0].dep_ in ('nsubj', 'nsubjpass'):
            key = rp[0].i
        elif rp and rp[0].dep_ == 'pobj':
            key = rp[0].i
            if rp[0].head.i < rp[0].i or rp[0].head.i not in u.own:
                return '關係代名詞位置'
            key = h.i + 0.5
            u.own.discard(rp[0].head.i)
            u.extra.append((key - 0.01, rp[0].head.text, rp[0].head.i))
        else:
            key = h.i + 0.5
            for c in h.children:
                if c.dep_ == 'prt':
                    key = c.i + 0.5
        det = '' if n.pos_ == 'PROPN' else 'the'
        if det:
            u.extra.append((key - 0.001, det, None))
        for k, i in enumerate(ant):
            u.extra.append((key + k * 0.0001, doc[i].text, i))
    return None

def strip_tags(doc, u, units):
    if any((doc[i].dep_ == 'cc' or doc[i].text == ';' for i in u.own)):
        return
    for t in sorted(u.own):
        tok = doc[t]
        if t not in u.own:
            continue
        ids = None
        kind = None
        if tok.dep_ == 'prep' and (tok.head.i in u.own | {u.head.i} or u.kind == '並列數量') and (tok.lower_ in TIME_PREPS | LOC_PREPS):
            po = [c for c in tok.children if c.dep_ == 'pobj']
            if not po:
                continue
            p = po[0]
            sub = _subtree(tok) & u.own
            if has_num([doc[i] for i in sub]):
                continue
            dets = {c.lower_ for c in p.children if c.dep_ in ('det', 'predet')}
            if dets & RATE_DETS:
                continue
            if any((doc[i].lower_ in ('each', 'every', 'per') for i in sub)):
                continue
            if p.lemma_.lower() in TIME_NOUNS and tok.lower_ in TIME_PREPS:
                kind = 'time'
            elif p.lemma_.lower() in PLACES and tok.lower_ in LOC_PREPS:
                kind = 'loc'
            if kind:
                ids = sub
        elif tok.dep_ in ('npadvmod', 'advmod') and tok.head.i in u.own | {u.head.i}:
            sub = _subtree(tok)
            if has_num([doc[i] for i in sub]):
                continue
            dets = {c.lower_ for c in tok.children if c.dep_ in ('det', 'predet')}
            if dets & RATE_DETS:
                continue
            if tok.lower_ in TIME_ADV and len(sub) == 1:
                kind, ids = ('time', sub)
            elif tok.dep_ == 'npadvmod' and tok.lemma_.lower() in TIME_NOUNS and dets & {'this', 'last', 'next', 'that'}:
                kind, ids = ('time', sub)
        if kind and ids and any((doc[i].dep_ in ('cc', 'conj') for i in ids)):
            continue
        if kind and ids and (ids <= u.own) and (u.head.i not in ids):
            words = detok([doc[i].lower_ if i == 0 and doc[i].pos_ != 'PROPN' else doc[i].text for i in sorted(ids)])
            (u.time if kind == 'time' else u.loc).append((min(ids), words, sorted(ids)))
            u.own -= ids
            nx = max(ids) + 1
            if nx < len(doc) and doc[nx].text == ',' and (nx in u.own):
                u.own.discard(nx)
                u.drop.add(nx)
省略開 = True
MULTW = {'twice', 'thrice', 'half', 'double', 'triple', 'quadruple'}
ELL_STOP = {'together', 'total', 'combined', 'altogether', 'both', 'each', 'between', 'every', 'respectively', 'sum'}

def _starts_amount(toks):
    k = 0
    while k < len(toks) and toks[k].lower_ in ('then', 'also', ','):
        k += 1
    if k >= len(toks):
        return None
    t = toks[k]
    if is_num(t) or t.lower_ in MULTW or t.text == '$':
        return k
    if t.lower_ in ('a', 'one') and k + 1 < len(toks) and (toks[k + 1].lower_ in ('third', 'quarter', 'fourth', 'half')):
        return k
    return None

def 省略展開(s, doc):
    toks = list(doc)
    low = [t.lower_ for t in toks]
    if set(low) & ELL_STOP or 'in all' in ' '.join(low):
        return None
    root = next((t for t in toks if t.dep_ == 'ROOT'), None)
    if root is None or root.pos_ not in ('VERB', 'AUX'):
        return None
    subj = next((c for c in root.children if c.dep_ in ('nsubj', 'nsubjpass')), None)
    if subj is None:
        return None
    cuts = [t.i for t in toks if t.lower_ == 'and' and t.i > root.i]
    for k in cuts:
        L, Rt = (toks[:k], toks[k + 1:])
        if Rt and Rt[-1].text == '.':
            Rt = Rt[:-1]
        st = _starts_amount(Rt)
        if st is None or not any((is_num(t) or t.lower_ in MULTW for t in L)):
            continue
        Rt = Rt[st:]
        sub_ids = sorted((x.i for x in subj.subtree))
        if any((is_num(toks[i]) for i in sub_ids)) or max(sub_ids) >= k:
            return None
        vchain = sorted([c.i for c in root.children if c.dep_ in ('aux', 'auxpass', 'neg') and c.i < root.i] + [root.i])
        if any((is_num(toks[i]) for i in vchain)):
            return None
        noun = None
        for t in L:
            if is_num(t) and t.head.pos_ in ('NOUN', 'PROPN') and (t.head.i > t.i) and (t.head.i < k):
                noun = t.head
        tpp = None
        for t in L:
            if t.dep_ == 'prep' and t.lower_ in ('on', 'in', 'at', 'during') and any((c.dep_ == 'pobj' and c.lower_ in TIME_NOUNS | {'first', 'second', 'week', 'day', 'month', 'year'} or (c.dep_ == 'pobj' and any((g.lower_ in ('first', 'second', 'third', 'last', 'next') for g in c.children))) for c in t.children)):
                tpp = ' '.join((x.text for x in t.subtree if x.i < k and (not (x.lower_ == 'and' or x.dep_ in ('cc', 'conj')))))
                tpp_ids = [x.i for x in t.subtree if x.i < k and (not (x.lower_ == 'and' or x.dep_ in ('cc', 'conj')))]
        rw = [t.text for t in Rt]
        rl = [w.lower() for w in rw]
        if not set(rl) & (MULTW | {'times', 'more', 'fewer', 'less', 'as', 'for', 'of', 'out', 'to', 'per', 'each', 'a', 'an'}):
            continue
        if '$' in rl and 'for' in rl and ('$' not in [t.text for t in L]):
            return None
        has_noun = any((t.pos_ in ('NOUN', 'PROPN') and t.lower_ not in ('times', 'time') and (t.lower_ not in MULTW) and (not (t.dep_ == 'pobj' and t.head.lower_ in ('on', 'in', 'at', 'during', 'for'))) for t in Rt))
        out_r = list(rw)
        補尾 = []
        if not has_noun and noun is not None:
            j = next((j for j, w in enumerate(rl) if w in ('many', 'much', 'more', 'fewer', 'less')), None)
            if j is None and is_num(Rt[0]) and (not (len(rl) > 1 and rl[1] in ('times', 'as', 'of', 'the'))):
                j = 0
            if j is None:
                return None
            out_r.insert(j + 1, noun.text)
            補尾.append((noun.text, noun.i))
        if tpp and rl.count('as') == 1 and ('many' in rl or 'much' in rl):
            out_r.append('as ' + tpp)
            補尾 += [('as', None)] + [(toks[i].text, i) for i in tpp_ids]
        elif tpp and any((w in rl for w in ('more', 'fewer', 'less'))) and ('than' not in rl):
            out_r.append('than ' + tpp)
            補尾 += [('than', None)] + [(toks[i].text, i) for i in tpp_ids]
        prefix = [toks[i].text for i in sub_ids] + [toks[i].text for i in vchain]
        segs = [[]]
        for t in L:
            if t.text == ',' and t.i > root.i and segs[-1] and any((is_num(x) for x in segs[-1])) and (_starts_amount(toks[t.i + 1:k]) is not None):
                segs.append([])
                continue
            segs[-1].append(t)
        texts = [sentence_out([t.text for t in segs[0]])]
        texts += [sentence_out(prefix + [t.text for t in sg]) for sg in segs[1:]]
        texts.append(sentence_out(prefix + out_r))
        srcs = [[t.i for t in sg] for sg in segs] + [[t.i for t in Rt]]
        allnums = [text_nums(x) for x in texts]
        if set().union(*allnums) != text_nums(s):
            return None
        if sum((len(x) for x in allnums)) != len(set().union(*allnums)) and len([t for t in toks if is_num(t)]) == len(text_nums(s)):
            return None
        補前 = [(toks[i].text, i) for i in sub_ids + vchain]
        補源 = [[]] + [list(補前) for _ in segs[1:]] + [補前 + 補尾]
        return [{'text': tx, 'time': None, 'loc': None, '來源字': sr, '種類': ['並列省略'], '退回': None, 'cond': None, 'order': None, 'rel': None, '_本': sr, '_補源': bs} for tx, sr, bs in zip(texts, srcs, 補源)]
    return None
比較並列開 = True
CMPW = {'than', 'as', 'times', 'twice', 'thrice', 'half', 'double', 'triple', 'quadruple'}

def 比較並列展開(s, doc):
    low = [t.lower_ for t in doc]
    if not ('than' in low or low.count('as') >= 2):
        return None
    e = 省略展開(s, doc)
    if not e or len(e) < 2:
        return None
    for a in e:
        own = {doc[i].lower_ for i in a.get('_本') or [] if i < len(doc)}
        if not own & CMPW:
            return None
    for a in e:
        a['種類'] = ['比較並列']
    return e
並列組時序開 = os.environ.get('解壓並列組時序', '1') == '1'
_組類 = ('並列受詞', '並列數量', '並列動詞')

def _並列組(doc, a_u, units):
    p_u = a_u.parent

    def 下掛(top, kinds):
        out = []
        for w in units.values():
            if w is top or w.kind not in kinds:
                continue
            x = w
            while x.parent is not None and x.parent is not top and (x.parent.kind in _組類):
                x = x.parent
            if x.parent is top and x.kind in kinds:
                out.append(w)
        return out
    子 = [a_u] + 下掛(a_u, _組類)
    外 = [p_u]
    前置 = a_u.head.i < p_u.head.i
    if 前置:
        外 += 下掛(p_u, _組類)
    else:
        外 += [w for w in 下掛(p_u, ('並列受詞', '並列數量')) if w.head.i < a_u.head.i]
        邊 = a_u.head.right_edge.i
        後 = sorted((w for w in units.values() if w.kind == '並列動詞' and w.parent is p_u and (w.head.i > 邊) and (a_u.mark in ('after', 'before'))), key=lambda w: w.head.i)
        for w in 後:
            if w.head.left_edge.i > 邊 + 1:
                夾 = [t for t in doc[邊 + 1:w.head.left_edge.i]]
            else:
                夾 = []
            if [t.text for t in 夾[:2]] == [',', 'and'] or [t.text for t in 夾[:2]] == [',', 'but'] or any((t.text == ';' for t in 夾)):
                break
            子.append(w)
            子 += 下掛(w, _組類)
            邊 = w.head.right_edge.i
    key = lambda w: min(w.own | {w.head.i})
    return (sorted(子, key=key), sorted(外, key=key))

def _fallback(sentence, why, doc=None):
    n = len(doc) if doc is not None else None
    return [{'text': sentence, 'time': None, 'loc': None, '來源字': list(range(n)) if n else None, '種類': ['原句'], '退回': why}]
_DOC = [None, None]
_WORD_RE = re.compile("\\$|\\d[\\d,.]*\\d|\\d|\\w+(?:'\\w+)?|[^\\w\\s]")

def _帶跨度(atoms, s, doc):
    for a in atoms:
        本 = a.pop('_本', None)
        補源 = a.pop('_補源', None)
        ids = 本 if 本 is not None else a.get('來源字')
        if doc is None or ids is None:
            a['跨度'], a['補'] = ([[0, len(s)]], [])
            continue
        sp = []
        for i in sorted(set(ids)):
            if i >= len(doc):
                continue
            st, en = (doc[i].idx, doc[i].idx + len(doc[i].text))
            if sp and i == sp[-1][2] + 1:
                sp[-1][1], sp[-1][2] = (en, i)
            else:
                sp.append([st, en, i])
        a['跨度'] = [[x, y] for x, y, _ in sp]
        if 補源 is None:
            have = [w.lower() for x, y in a['跨度'] for w in _WORD_RE.findall(s[x:y])]
            補源 = []
            for w in _WORD_RE.findall(a['text']):
                if w.lower() in have:
                    have.remove(w.lower())
                elif re.match('\\w', w):
                    j = next((t.i for t in doc if t.text.lower() == w.lower() and t.i not in set(ids)), None)
                    補源.append((w, j))
        a['補'] = [{'字': w, '補自': None if i is None else [doc[i].idx, doc[i].idx + len(doc[i].text)]} for w, i in 補源]
    return atoms

def 解壓詳(sentence, 標籤放尾=True):
    s = sentence.strip()
    _DOC[0] = _DOC[1] = None
    atoms, meta = _解壓詳核(sentence, 標籤放尾)
    return (_帶跨度(atoms, s, _DOC[1] if _DOC[0] == s else None), meta)

def _解壓詳核(sentence, 標籤放尾=True):
    s = sentence.strip()
    if s.endswith('?'):
        return (_fallback(s, '問句'), {'退回': '問句'})
    doc = nlp()(s)
    _DOC[0], _DOC[1] = (s, doc)
    if len(list(doc.sents)) > 1:
        return (_fallback(s, '多句', doc), {'退回': '多句'})
    if any((t.lower_ in ('if', 'unless') and t.dep_ in ('mark', 'advmod', 'cc') for t in doc)):
        return (_fallback(s, '守門：條件句', doc), {'退回': '守門：條件句'})
    units, order = find_units(doc)
    assign_tokens(doc, units)
    for u in units.values():
        why = build_extra(doc, u, units)
        if why:
            return (_fallback(s, why, doc), {'退回': why})
    for u in units.values():
        strip_tags(doc, u, units)
        if (u.time or u.loc) and sum((1 for i in u.own if is_num(doc[i]) and doc[i].dep_ == 'conj')) >= 1 and (sum((1 for i in u.own if is_num(doc[i]))) >= 2):
            return (_fallback(s, '守門：並列數量未拆、標籤歸屬不明', doc), {'退回': '守門：並列數量未拆、標籤歸屬不明'})
    cores = {id(u): sorted(u.own) for u in units.values()}
    for u in units.values():
        mine = cores[id(u)]
        if not mine:
            continue
        for _, _, ids in u.time + u.loc:
            lo, hi = (min(ids), max(ids))
            for w in units.values():
                if w is u or not cores[id(w)]:
                    continue
                wl = min(cores[id(w)])
                if mine[-1] < wl < lo or hi < wl < mine[0]:
                    return (_fallback(s, '守門：標籤跨過別的原子句', doc), {'退回': '守門：標籤跨過別的原子句'})
    atoms = []
    for u in units.values():
        seq = [(i, doc[i].text, i) for i in u.own if doc[i].text != '.' or i != len(doc) - 1]
        seq += u.extra
        seq.sort(key=lambda x: x[0])
        words = [w for _, w, _ in seq]
        if 標籤放尾:
            words += [w for _, w, _ in sorted(u.time) if w.lower() not in SEQ_ADV] + [w for _, w, _ in sorted(u.loc)]
        src = sorted({i for _, _, i in seq if i is not None} | ({i for _, _, ids in u.time + u.loc for i in ids} if 標籤放尾 else set()))
        txt = sentence_out(words)
        if not txt:
            continue
        atoms.append({'text': txt, 'time': ' '.join((w for _, w, _ in sorted(u.time))) or None, 'loc': ' '.join((w for _, w, _ in sorted(u.loc))) or None, '來源字': src, '種類': [u.kind], 'mark': u.mark, '_u': u, '_本': sorted(set(u.own) | ({i for _, _, ids in u.time + u.loc for i in ids} if 標籤放尾 else set())), '_補源': [(w, i) for _, w, i in u.extra if w and (i is None or i not in u.own)], '_key': u.head.head.i - 0.5 if u.kind in ('關係子句', '分詞') and u.head.dep_ in ('relcl', 'acl') and (u.head.head.dep_ in ('nsubj', 'nsubjpass')) else min(u.own | {u.head.i})})
    if not atoms:
        return (_fallback(s, '空', doc), {'退回': '空'})
    atoms.sort(key=lambda a: a['_key'])
    for a in list(atoms):
        u = a['_u']
        if u.mark in ('after', 'before') and u.parent is not None:
            pa = next((b for b in atoms if b['_u'] is u.parent))
            ia, ip = (atoms.index(a), atoms.index(pa))
            if u.mark == 'after' and ia > ip:
                atoms.insert(ip, atoms.pop(ia))
            if u.mark == 'before' and ia < ip:
                atoms.insert(ip, atoms.pop(ia))
    組邊 = []
    if 並列組時序開:
        by_u = {id(b['_u']): b for b in atoms}
        for a in list(atoms):
            u = a['_u']
            if not u.mark or u.parent is None or u.kind != '副詞子句':
                continue
            子, 外 = _並列組(doc, u, units)
            子 = [w for w in 子 if id(w) in by_u]
            外 = [w for w in 外 if id(w) in by_u]
            for w in [w for w in 子 if w is not u]:
                組邊.append((w, u.parent, '子', u.mark))
            for w in 外:
                if w is not u.parent:
                    組邊.append((w, u, '外', u.mark))
            if u.mark in ('after', 'before') and (len(子) > 1 or len(外) > 1):
                塊 = [by_u[id(w)] for w in (子 + 外 if u.mark == 'after' else 外 + 子)]
                pos = min((atoms.index(b) for b in 塊))
                rest = [b for b in atoms if all((b is not c for c in 塊))]
                atoms[:] = rest[:pos] + 塊 + rest[pos:]
    for a in atoms:
        u = a['_u']
        a['cond'] = a['order'] = a['rel'] = None
        if u.mark:
            ip = next((k for k, b in enumerate(atoms) if b['_u'] is u.parent), None)
            if u.mark == 'after':
                a['order'] = f'先於 原子{ip}'
            elif u.mark == 'before':
                a['order'] = f'後於 原子{ip}'
            elif u.mark in COND_MARKS:
                a['cond'] = f'{u.mark} 原子{ip}'
            else:
                a['rel'] = f'{u.mark} 原子{ip}'
    for w, tgt, 邊, mk in 組邊:
        a = next((b for b in atoms if b['_u'] is w))
        it = next((k for k, b in enumerate(atoms) if b['_u'] is tgt), None)
        if a['order'] or a['cond'] or a['rel'] or (it is None):
            continue
        if 邊 == '子':
            if mk == 'after':
                a['order'] = f'先於 原子{it}'
            elif mk == 'before':
                a['order'] = f'後於 原子{it}'
            elif mk in COND_MARKS:
                a['cond'] = f'{mk} 原子{it}'
            else:
                a['rel'] = f'{mk} 原子{it}'
        elif mk == 'after':
            a['order'] = f'後於 原子{it}'
        elif mk == 'before':
            a['order'] = f'先於 原子{it}'
    for a in atoms:
        a.pop('_u')
        a.pop('_key')
    numtok = [t.i for t in doc if is_num(t)]
    hit = {i: 0 for i in numtok}
    for a in atoms:
        for i in a['來源字']:
            if i in hit:
                hit[i] += 1
    tagged = set()
    for u in units.values():
        for _, _, ids in u.time + u.loc:
            tagged |= set(ids)
    for i, c in hit.items():
        if c == 0 and i not in tagged:
            return (_fallback(s, '守門：數字沒落在原子句', doc), {'退回': '守門：數字沒落在原子句'})
        if c > 1:
            return (_fallback(s, '守門：數字落在兩個原子句', doc), {'退回': '守門：數字落在兩個原子句'})
    tn = text_nums(s)
    an = set()
    for a in atoms:
        x = text_nums(a['text'])
        if not x <= tn:
            return (_fallback(s, '守門：原子句出現原句沒有的數字', doc), {'退回': '守門：原子句出現原句沒有的數字'})
        an |= x
    if 標籤放尾 and an != tn:
        return (_fallback(s, '守門：原句數字沒全部寫出', doc), {'退回': '守門：原句數字沒全部寫出'})
    covered = set().union(*[set(a['來源字']) for a in atoms]) | tagged
    dropped = set().union(*[u.drop for u in units.values()])
    lost = [t.text for t in doc if t.i not in covered and t.i not in dropped and (not t.is_punct) and (t.dep_ != 'cc')]
    if lost:
        return (_fallback(s, f"守門：漏字 {' '.join(lost)}", doc), {'退回': '守門：漏字', '漏': lost})
    for a in atoms:
        if not any((doc[i].pos_ in ('VERB', 'AUX') for i in a['來源字'] if i not in tagged)):
            return (_fallback(s, '守門：原子句沒有動詞', doc), {'退回': '守門：原子句沒有動詞'})
        if a['text'].split()[0].lower() in REL_PRON | {'where', 'whose', 'than', 'as'}:
            return (_fallback(s, '守門：原子句以關係詞開頭', doc), {'退回': '守門：原子句以關係詞開頭'})
    kinds = [a['種類'][0] for a in atoms]
    if len(atoms) == 1 and (not (atoms[0]['time'] or atoms[0]['loc'])):
        if 省略開:
            e = 省略展開(s, doc)
            if e:
                return (e, {'退回': None, '種類': ['並列省略', '並列省略']})
        elif 比較並列開:
            e = 比較並列展開(s, doc)
            if e:
                return (e, {'退回': None, '種類': ['比較並列'] * len(e)})
        return (_fallback(s, '不用拆', doc), {'退回': '不用拆'})
    for a in atoms:
        a['退回'] = None
    return (atoms, {'退回': None, '種類': kinds})

def 解壓(sentence, 標籤放尾=True):
    return 解壓詳(sentence, 標籤放尾)[0]
if __name__ == '__main__':
    for s in sys.argv[1:]:
        print(s)
        for a in 解壓(s):
            print('   ', json.dumps(a, ensure_ascii=False))
