# -*- coding: utf-8 -*-
from __future__ import annotations
import sys
import zlib
import json
純版 = 1
IOB = ('', 'I', 'O', 'B')
旗名 = ('is_oov', 'is_stop', 'is_alpha', 'is_ascii', 'is_digit', 'is_lower', 'is_upper', 'is_title', 'is_punct', 'is_space', 'is_bracket', 'is_quote', 'is_left_punct', 'is_right_punct', 'is_currency', 'like_url', 'like_num', 'like_email')
TEXT, WS, IDX, LEMMA_, POS_, TAG_, DEP_, HEAD, LEDGE, REDGE, LKIDS, RKIDS, SS, IOBN, ETYPE_, EKB_, EID_, NORM_, LOWER_, SHAPE_, PREFIX_, SUFFIX_, MORPH, FLAGS, HASHEAD = range(25)
有註 = ('DEP', 'HEAD', 'TAG', 'POS', 'LEMMA', 'MORPH', 'SENT_START', 'IS_SENT_START', 'ENT_IOB', 'ENT_TYPE')

def _預設缺(物, 名):
    _缺帳.append(f'{type(物).__name__}.{名}')
_缺帳: list = []
缺 = _預設缺

def 轉純(doc):
    import numpy
    頭 = doc.to_array(['HEAD']).astype(numpy.uint64).view(numpy.int64).tolist() if len(doc) else []
    k = []
    for t in doc:
        旗 = 0
        for b, n in enumerate(旗名):
            if getattr(t, n):
                旗 |= 1 << b
        ss = t.is_sent_start
        k.append([t.text, t.whitespace_, t.idx, t.lemma_, t.pos_, t.tag_, t.dep_, int(頭[t.i]), t.left_edge.i, t.right_edge.i, t.n_lefts, t.n_rights, 1 if ss is True else -1 if ss is False else 0, int(t.ent_iob), t.ent_type_, t.ent_kb_id_, t.ent_id_, t.norm_, t.lower_, t.shape_, t.prefix_, t.suffix_, str(t.morph), 旗, 1 if t.has_head() else 0])
    try:
        nc = [[c.start, c.end, c.label_] for c in doc.noun_chunks]
    except Exception as e:
        nc = {'E': [type(e).__module__, type(e).__name__, [str(x) for x in e.args]]}
    e = [[x.start, x.end, x.label_, x.kb_id_, x.id_] for x in doc.ents]
    a = {}
    for n in 有註:
        try:
            a[n] = [bool(doc.has_annotation(n)), bool(doc.has_annotation(n, require_complete=True))]
        except Exception:
            pass
    return {'v': 純版, 'lang': doc.lang_, 'k': k, 'e': e, 'nc': nc, 'a': a}

def 壓純(d) -> bytes:
    return zlib.compress(json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode('utf-8'), 6)
_習 = sys.intern

def 解純(b: bytes):
    d = json.loads(zlib.decompress(b).decode('utf-8'))
    d['k'] = tuple((tuple((_習(x) if type(x) is str else x for x in r)) for r in d['k']))
    return d

def _丟(e):
    try:
        import importlib
        E = getattr(importlib.import_module(e[0]), e[1])
    except Exception:
        E = RuntimeError
    raise E(*e[2])

def _切(length, start, stop, step=None):
    if not (step is None or step == 1):
        raise ValueError('[E057] Stepped slices not supported in Span objects. Try: `list(tokens)[start:stop:step]` instead.')
    if start is None:
        start = 0
    elif start < 0:
        start += length
    start = min(length, max(0, start))
    if stop is None:
        stop = length
    elif stop < 0:
        stop += length
    stop = min(length, max(start, stop))
    return (start, stop)

class _缺物:
    __slots__ = ()

    def __getattr__(self, 名):
        if 名.startswith('__'):
            raise AttributeError(名)
        缺(self, 名)
        raise AttributeError(f'{type(self).__name__} 替身沒有 {名}（語言替身；退回帳已記）')

class MorphAnalysis(_缺物):
    __slots__ = ('_s',)

    def __init__(self, s):
        self._s = s

    def _feats(self):
        out = []
        if self._s:
            for f in self._s.split('|'):
                fld, vals = f.split('=', 1)
                out.extend((f'{fld}={v}' for v in vals.split(',')))
        return out

    def __contains__(self, feature):
        return feature in self._feats()

    def __iter__(self):
        return iter(self._feats())

    def __len__(self):
        return len(self._feats())

    def __hash__(self):
        return hash(self._s)

    def __eq__(self, other):
        if isinstance(other, str):
            raise ValueError('[E977] Can not compare a MorphAnalysis with a string object. This is likely a bug in spaCy, so feel free to open an issue: https://github.com/explosion/spaCy/issues')
        return self._s == other._s

    def __ne__(self, other):
        return self._s != other._s

    def get(self, field, default=None):
        r = [f.split('=', 1)[1] for f in self._feats() if f.split('=', 1)[0] == field]
        if not r:
            return [] if default is None else default
        return r

    def to_json(self):
        return self._s

    def to_dict(self):
        out = {}
        if self._s:
            for f in self._s.split('|'):
                fld, vals = f.split('=', 1)
                out[fld] = ','.join(sorted(vals.split(',')))
        return out

    def __str__(self):
        return self._s

    def __repr__(self):
        return self._s

class Token(_缺物):
    __slots__ = ('doc', 'i')

    def __init__(self, doc, i):
        self.doc = doc
        self.i = i

    def __hash__(self):
        return hash((self.doc, self.i))

    def __eq__(self, other):
        if other is None or not isinstance(other, Token):
            return False
        return self.doc is other.doc and self.idx == other.idx

    def __ne__(self, other):
        if other is None or not isinstance(other, Token):
            return True
        return not self.doc is other.doc or self.idx != other.idx

    def __lt__(self, other):
        if other is None or not isinstance(other, Token):
            return False
        return self.idx < other.idx

    def __le__(self, other):
        if other is None or not isinstance(other, Token):
            return False
        return self.idx <= other.idx

    def __gt__(self, other):
        if other is None:
            return True
        if not isinstance(other, Token):
            return False
        return self.idx > other.idx

    def __ge__(self, other):
        if other is None:
            return True
        if not isinstance(other, Token):
            return False
        return self.idx >= other.idx

    def __len__(self):
        return len(self.doc._k[self.i][TEXT])

    def __str__(self):
        return self.doc._k[self.i][TEXT]
    __repr__ = __str__

    def __bytes__(self):
        return self.doc._k[self.i][TEXT].encode('utf8')

    @property
    def text(self):
        return self.doc._k[self.i][TEXT]
    orth_ = text

    @property
    def whitespace_(self):
        return self.doc._k[self.i][WS]

    @property
    def text_with_ws(self):
        r = self.doc._k[self.i]
        return r[TEXT] + r[WS]

    @property
    def idx(self):
        return self.doc._k[self.i][IDX]

    @property
    def lemma_(self):
        return self.doc._k[self.i][LEMMA_]

    @property
    def pos_(self):
        return self.doc._k[self.i][POS_]

    @property
    def tag_(self):
        return self.doc._k[self.i][TAG_]

    @property
    def dep_(self):
        return self.doc._k[self.i][DEP_]

    @property
    def ent_type_(self):
        return self.doc._k[self.i][ETYPE_]

    @property
    def ent_iob(self):
        return self.doc._k[self.i][IOBN]

    @property
    def ent_iob_(self):
        return IOB[self.doc._k[self.i][IOBN]]

    @classmethod
    def iob_strings(cls):
        return IOB

    @property
    def ent_kb_id_(self):
        return self.doc._k[self.i][EKB_]

    @property
    def ent_id_(self):
        return self.doc._k[self.i][EID_]

    @property
    def norm_(self):
        return self.doc._k[self.i][NORM_]

    @property
    def lower_(self):
        return self.doc._k[self.i][LOWER_]

    @property
    def shape_(self):
        return self.doc._k[self.i][SHAPE_]

    @property
    def prefix_(self):
        return self.doc._k[self.i][PREFIX_]

    @property
    def suffix_(self):
        return self.doc._k[self.i][SUFFIX_]

    @property
    def lang_(self):
        return self.doc.lang_

    @property
    def morph(self):
        return MorphAnalysis(self.doc._k[self.i][MORPH])

    def has_morph(self):
        return bool(self.doc._k[self.i][MORPH])

    @property
    def lex(self):
        return Lexeme(self.doc, self.i)

    def has_head(self):
        return bool(self.doc._k[self.i][HASHEAD])

    def has_dep(self):
        return bool(self.doc._k[self.i][HASHEAD])

    @property
    def head(self):
        r = self.doc._k[self.i]
        if not r[HASHEAD]:
            return self
        return self.doc[self.i + r[HEAD]]

    @property
    def n_lefts(self):
        return self.doc._k[self.i][LKIDS]

    @property
    def n_rights(self):
        return self.doc._k[self.i][RKIDS]

    @property
    def left_edge(self):
        return self.doc[self.doc._k[self.i][LEDGE]]

    @property
    def right_edge(self):
        return self.doc[self.doc._k[self.i][REDGE]]

    @property
    def lefts(self):
        d, i = (self.doc, self.i)
        k = d._k
        for j in range(k[i][LEDGE], i):
            if j + k[j][HEAD] == i:
                yield Token(d, j)

    @property
    def rights(self):
        d, i = (self.doc, self.i)
        k = d._k
        for j in range(i + 1, k[i][REDGE] + 1):
            if j + k[j][HEAD] == i:
                yield Token(d, j)

    @property
    def children(self):
        yield from self.lefts
        yield from self.rights

    @property
    def subtree(self):
        for word in self.lefts:
            yield from word.subtree
        yield self
        for word in self.rights:
            yield from word.subtree

    @property
    def ancestors(self):
        d = self.doc
        k = d._k
        j, n, L = (self.i, 0, len(k))
        while k[j][HEAD] != 0 and n < L:
            j += k[j][HEAD]
            yield Token(d, j)
            n += 1

    def is_ancestor(self, descendant):
        if self.doc is not descendant.doc:
            return False
        return any((a.i == self.i for a in descendant.ancestors))

    @property
    def conjuncts(self):
        start = self
        while start.i != start.head.i:
            if start.dep_ == 'conj':
                start = start.head
            else:
                break
        queue = [start]
        output = [start]
        for word in queue:
            for child in word.rights:
                if child.dep_ == 'conj':
                    output.append(child)
                    queue.append(child)
        return tuple([w for w in output if w.i != self.i])

    @property
    def sent(self):
        return self.doc[self.i:self.i + 1].sent

    @property
    def sent_start(self):
        return False if self.i == 0 else self.doc._k[self.i][SS]

    @property
    def is_sent_start(self):
        v = self.doc._k[self.i][SS]
        return None if v == 0 else v > 0

    @property
    def is_sent_end(self):
        k = self.doc._k
        if self.i + 1 == len(k):
            return True
        v = k[self.i + 1][SS]
        return None if v == 0 else v > 0

    def nbor(self, i=1):
        n = len(self.doc._k)
        if self.i + i < 0 or self.i + i >= n:
            raise IndexError(f'[E042] Error accessing `doc[{self.i}].nbor({i})`, for doc of length {n}.')
        return self.doc[self.i + i]

def _旗(b):
    return property(lambda self: bool(self.doc._k[self.i][FLAGS] >> b & 1))

class Lexeme(_缺物):
    __slots__ = ('doc', 'i')

    def __init__(self, doc, i):
        self.doc = doc
        self.i = i
    text = Token.text
    orth_ = Token.text
    lower_ = Token.lower_
    norm_ = Token.norm_
    shape_ = Token.shape_
    prefix_ = Token.prefix_
    suffix_ = Token.suffix_
    lang_ = Token.lang_

    def __len__(self):
        return len(self.doc._k[self.i][TEXT])
for _b, _n in enumerate(旗名):
    setattr(Token, _n, _旗(_b))
    setattr(Lexeme, _n, _旗(_b))

class Span(_缺物):
    __slots__ = ('doc', 'start', 'end', 'start_char', 'end_char', 'label_', 'kb_id_', 'id_')

    def __init__(self, doc, start, end, label_='', kb_id_='', id_=''):
        n = len(doc._k)
        if not 0 <= start <= end <= n:
            raise IndexError(f'[E035] Error creating span with start {start} and end {end} for Doc of length {n}.')
        self.doc = doc
        self.start = start
        self.end = end
        k = doc._k
        self.start_char = k[start][IDX] if start < n else len(doc.text)
        self.end_char = self.start_char if start == end else k[end - 1][IDX] + len(k[end - 1][TEXT])
        self.label_ = label_
        self.kb_id_ = kb_id_
        self.id_ = id_

    def _鍵(self):
        return (self.start_char, self.end_char, self.label_, self.kb_id_, self.id_, self.doc)

    def __eq__(self, other):
        if other is None or not isinstance(other, Span):
            return False
        return self._鍵() == other._鍵()

    def __ne__(self, other):
        if other is None:
            return True
        if not isinstance(other, Span):
            return False
        return self._鍵() != other._鍵()

    def __lt__(self, other):
        if other is None or not isinstance(other, Span):
            return False
        return self._鍵() < other._鍵()

    def __le__(self, other):
        if other is None or not isinstance(other, Span):
            return False
        return self._鍵() <= other._鍵()

    def __gt__(self, other):
        if other is None:
            return True
        if not isinstance(other, Span):
            return False
        return self._鍵() > other._鍵()

    def __ge__(self, other):
        if other is None:
            return True
        if not isinstance(other, Span):
            return False
        return self._鍵() >= other._鍵()

    def __hash__(self):
        return hash((self.doc, self.start_char, self.end_char, self.label_, self.kb_id_, self.id_))

    def __len__(self):
        return 0 if self.end < self.start else self.end - self.start

    def __repr__(self):
        return self.text
    __str__ = __repr__

    def __getitem__(self, i):
        if isinstance(i, slice):
            s, e = _切(len(self), i.start, i.stop, i.step)
            return Span(self.doc, s + self.start, e + self.start)
        ti = self.end + i if i < 0 else self.start + i
        if self.start <= ti < self.end:
            return self.doc[ti]
        raise IndexError('[E1002] Span index out of range.')

    def __iter__(self):
        d = self.doc
        for i in range(self.start, self.end):
            yield Token(d, i)

    @property
    def text_with_ws(self):
        k = self.doc._k
        return ''.join((k[i][TEXT] + k[i][WS] for i in range(self.start, self.end)))

    @property
    def text(self):
        t = self.text_with_ws
        if len(self) > 0 and self.doc._k[self.end - 1][WS]:
            t = t[:-1]
        return t
    orth_ = text

    @property
    def lemma_(self):
        k = self.doc._k
        return ''.join((k[i][LEMMA_] + k[i][WS] for i in range(self.start, self.end))).strip()

    @property
    def ent_id_(self):
        return self.root.ent_id_

    @property
    def sent(self):
        d = self.doc
        if not d.has_annotation('SENT_START'):
            raise ValueError(_E030)
        k = d._k
        n = len(k)
        start = self.start
        while k[start][SS] != 1 and start > 0:
            start += -1
        end = self.start + 1
        c = 0
        while end < n and k[end][SS] != 1:
            end += 1
            c += 1
            if c >= n:
                break
        return d[start:end]

    @property
    def sents(self):
        d = self.doc
        if not d.has_annotation('SENT_START'):
            raise ValueError(_E030)
        k = d._k
        n = len(k)
        start = self.start
        while k[start][SS] != 1 and start > 0:
            start -= 1
        for i in range(start + 1, n):
            if k[i][SS] == 1:
                yield Span(d, start, i)
                start = i
                if start >= self.end:
                    break
            elif i == n - 1:
                yield Span(d, start, n)
        else:
            if start == n - 1:
                yield Span(d, start, n)

    @property
    def ents(self):
        out = []
        for ent in self.doc.ents:
            if ent.start >= self.start:
                if ent.end <= self.end:
                    out.append(ent)
                else:
                    break
        return out

    @property
    def noun_chunks(self):
        for span in self.doc.noun_chunks:
            if span.start >= self.start and span.end <= self.end:
                yield span

    @property
    def root(self):
        d = self.doc
        k = d._k
        for i in range(self.start, self.end):
            if k[i][HEAD] == 0:
                return d[i]
        n = len(k)
        best, root = (n, -1)
        for i in range(self.start, self.end):
            if self.start <= i + k[i][HEAD] < self.end:
                continue
            w = _到根(k, i, n)
            if w < best:
                best, root = (w, i)
        return d[self.start] if root == -1 else d[root]

    def char_span(self, start_idx, end_idx, label=0, kb_id=0, vector=None, id=0, alignment_mode='strict', span_id=0):
        return self.doc.char_span(start_idx + self.start_char, end_idx + self.start_char, label=label, kb_id=kb_id, vector=vector, alignment_mode=alignment_mode, span_id=span_id)

    @property
    def conjuncts(self):
        return self.root.conjuncts

    @property
    def lefts(self):
        for token in reversed(list(self)):
            for left in token.lefts:
                if left.i < self.start:
                    yield left

    @property
    def rights(self):
        for token in self:
            for right in token.rights:
                if right.i >= self.end:
                    yield right

    @property
    def n_lefts(self):
        return len(list(self.lefts))

    @property
    def n_rights(self):
        return len(list(self.rights))

    @property
    def subtree(self):
        for word in self.lefts:
            yield from word.subtree
        yield from self
        for word in self.rights:
            yield from word.subtree
_E030 = "[E030] Sentence boundaries unset. You can add the 'sentencizer' component to the pipeline with: `nlp.add_pipe('sentencizer')`. Alternatively, add the dependency parser or sentence recognizer, or set sentence boundaries by setting `doc[i].is_sent_start`."

def _到根(k, i, n):
    r = k[i]
    旗 = r[FLAGS]
    if r[LKIDS] == 0 and r[RKIDS] == 0 and (旗 >> 旗名.index('is_space') & 1 or 旗 >> 旗名.index('is_punct') & 1):
        return n - 1
    c = 0
    while k[i][HEAD] != 0:
        i += k[i][HEAD]
        c += 1
        if c >= n:
            raise RuntimeError('[E039] Array bounds exceeded while searching for root word.')
    return c

class Doc(_缺物):
    __slots__ = ('_d', '_k', '_text', '__weakref__')

    def __init__(self, 純):
        self._d = 純
        self._k = 純['k']
        self._text = None

    @property
    def text(self):
        t = self._text
        if t is None:
            t = self._text = ''.join((r[TEXT] + r[WS] for r in self._k))
        return t
    text_with_ws = text

    def __str__(self):
        return self.text
    __repr__ = __str__

    def __bytes__(self):
        return self.text.encode('utf-8')

    def __len__(self):
        return len(self._k)

    def __iter__(self):
        for i in range(len(self._k)):
            yield Token(self, i)

    def __getitem__(self, i):
        if isinstance(i, slice):
            s, e = _切(len(self._k), i.start, i.stop, i.step)
            return Span(self, s, e)
        n = len(self._k)
        if i < 0:
            i = n + i
        if not 0 <= i < n:
            raise IndexError(f'[E040] Attempt to access token at {i}, max length {n}.')
        return Token(self, i)

    @property
    def doc(self):
        return self

    @property
    def lang_(self):
        return self._d.get('lang', 'en')

    def has_annotation(self, attr, *, require_complete=False):
        a = self._d.get('a', {}).get(attr if isinstance(attr, str) else str(attr))
        if a is None:
            缺(self, f'has_annotation({attr!r})')
            raise ValueError(f'語言替身 沒存 has_annotation({attr!r})')
        return a[1] if require_complete else a[0]

    @property
    def sents(self):
        if not self.has_annotation('SENT_START'):
            raise ValueError(_E030)
        k = self._k
        n = len(k)
        start = 0
        for i in range(1, n):
            if k[i][SS] == 1:
                yield Span(self, start, i)
                start = i
        if start != n:
            yield Span(self, start, n)

    @property
    def ents(self):
        return tuple((Span(self, s, e, label_=lab, kb_id_=kb, id_=i) for s, e, lab, kb, i in self._d['e']))

    @property
    def noun_chunks(self):
        nc = self._d['nc']
        if isinstance(nc, dict):
            _丟(nc['E'])
        spans = [Span(self, s, e, label_=lab) for s, e, lab in nc]
        yield from spans

    def char_span(self, start_idx, end_idx, label=0, kb_id=0, vector=None, alignment_mode='strict', span_id=0):
        if label or kb_id or span_id or (vector is not None):
            缺(self, 'char_span(label/kb_id/span_id/vector)')
            raise NotImplementedError('語言替身 char_span 不支援 label／kb_id／span_id／vector')
        if alignment_mode not in ('strict', 'contract', 'expand'):
            raise ValueError(f"[E202] Unsupported alignment mode '{alignment_mode}'. Supported modes: strict, contract, expand.")
        k = self._k
        start = _字找(k, start_idx)
        if start < 0 or (alignment_mode == 'strict' and start_idx != k[start][IDX]):
            return None
        end = _字找(k, end_idx - 1)
        if end < 0 or (alignment_mode == 'strict' and end_idx != k[end][IDX] + len(k[end][TEXT])):
            return None
        if alignment_mode == 'contract':
            if k[start][IDX] < start_idx:
                start += 1
            if end_idx < k[end][IDX] + len(k[end][TEXT]):
                end -= 1
            if end < start:
                return None
        elif alignment_mode == 'expand':
            if start_idx == k[start][IDX] + len(k[start][TEXT]):
                start += 1
        return Span(self, start, end + 1)

def _字找(k, c):
    s, e = (0, len(k) - 1)
    while s <= e:
        m = (s + e) // 2
        if c < k[m][IDX]:
            e = m - 1
        elif c >= k[m][IDX] + len(k[m][TEXT]) + (1 if k[m][WS] else 0):
            s = m + 1
        else:
            return m
    return -1
