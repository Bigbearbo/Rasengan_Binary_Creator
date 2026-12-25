# -*- coding: utf-8 -*-
import json
import os
from collections import deque
from functools import lru_cache
from pathlib import Path
from threading import RLock
BASE = Path(__file__).resolve().parent
FILE = BASE / '概念表_分/詞網帳.jsonl'
LOCAL = Path(os.environ.get('詞網帳目錄', BASE / '分層/.覆蓋快取/詞網帳'))
LINKS = 'hypernyms instance_hypernyms similar_tos part_holonyms member_holonyms part_meronyms member_meronyms'.split()
lock = RLock()

class Export:

    def __init__(self, source, emit, existing=None):
        self.source, self.emit = (source, emit)
        self.existing = existing or {}
        self.seen = set()
        self.basic = set()
        self.parents = set()

    def record(self, s, full=2):
        n = s.name()
        if n in self.seen or (full == 1 and n in self.parents) or (not full and n in self.basic):
            return
        if n in self.existing and (not full or (len(self.existing[n]) > 6 and (full == 1 or self.existing[n][5] is not None))):
            return
        self.basic.add(n)
        entry = [s.pos(), s.lexname(), s.definition(), [l.name() for l in s.lemmas()]]
        if full:
            self.parents.add(n)
            if full == 2:
                self.seen.add(n)
            links = [getattr(s, m)() for m in LINKS]
            derived = [[[r.synset().name(), r.name()] for r in l.derivationally_related_forms()] for l in s.lemmas()] if full == 2 else None
            entry.extend([[l.count() for l in s.lemmas()], derived, [[x.name() for x in g] for g in links]])
            for i, group in enumerate(links):
                for x in group:
                    self.record(x, full if i < 2 else 0)
            for group in derived or ():
                for key, _ in group:
                    self.record(self.source.synset(key), 1)
        self.emit('s', n, entry)

    def word(self, w):
        data = {}
        for p in ['n', 'v', 'a', 'r', 's', None]:
            ss = self.source.synsets(w, pos=p)
            for s in ss:
                self.record(s)
            data[p or '*'] = [self.source.morphy(w, p), [s.name() for s in ss]]
        self.emit('w', w, data)

@lru_cache(None)
def source():
    try:
        from nltk.corpus import wordnet
        if wordnet.get_version() == '3.0':
            return wordnet
    except (ImportError, LookupError, OSError):
        pass
    return None

def append(name, rows):
    try:
        from 查詢帳_入口 import _m
        LOCAL.mkdir(parents=True, exist_ok=True)
        _m._鎖追加().追加(str(LOCAL / name), json.dumps(rows, ensure_ascii=False))
    except (ImportError, OSError):
        import warnings
        warnings.warn('詞網帳無法追加，僅保留於本程序', RuntimeWarning)

class WordNet:
    NOUN, VERB, ADJ, ADV, ADJ_SAT = ('n', 'v', 'a', 'r', 's')

    def __init__(self):
        self.data = None
        self.missing = set()

    def ensure_loaded(self):
        if self.data is not None:
            return
        with lock:
            if self.data is not None:
                return
            data = {'s': {}, 'w': {}, 'all': {}, 'version': {}}
            if FILE.exists():
                with FILE.open(encoding='utf8') as f:
                    for line in f:
                        k, n, v = json.loads(line)
                        data[k][n] = v
                if data['version'].get('wordnet') != '3.0':
                    raise ValueError('詞網帳版本不符')
            extra = LOCAL / '增量3.0.jsonl'
            if extra.exists():
                with extra.open(encoding='utf8') as f:
                    for line in f:
                        if line.endswith('\n'):
                            for k, n, v in json.loads(line):
                                if k != 's' or n not in data[k] or len(v) > len(data[k][n]) or (len(v) == 7 and v[5] is not None):
                                    data[k][n] = v
            self.data = data

    def get(self, kind, key):
        self.ensure_loaded()
        if kind == 'w' and (not key):
            return None
        table = self.data[kind]
        if key in table:
            return table[key]
        with lock:
            if key in table:
                return table[key]
            if (kind, key) in self.missing:
                return None
            raw = source()
            if raw is None:
                self.missing.add((kind, key))
                append('缺詞.jsonl', [kind, key])
                __import__('載入').說('詞網', key, False, '沒拿到，這台沒有這個字（在有 nltk 的電腦跑 工具/併詞網.py 寫）')
                return None
            rows = []
            export = Export(raw, lambda *row: rows.append(row), self.data['s'])
            if kind == 'w':
                export.word(key)
            elif kind == 's':
                export.record(raw.synset(key))
            else:
                rows.append(('all', key, list(raw.all_lemma_names(None if key == '*' else key))))
            append('增量3.0.jsonl', rows)
            for k, n, v in rows:
                self.data[k][n] = v
            return table.get(key)

    def synsets(self, lemma, pos=None):
        row = self.get('w', lemma.lower())
        return [Sense(n) for n in row[pos or '*'][1]] if row else []

    def morphy(self, form, pos=None):
        row = self.get('w', form)
        return row[pos or '*'][0] if row else None

    def synset(self, name):
        if self.get('s', name):
            return Sense(name)
        return None

    def all_lemma_names(self, pos=None):
        return iter(self.get('all', pos or '*') or [])

    def lemmas(self, lemma, pos=None):
        return [l for s in self.synsets(lemma, pos) for l in s.lemmas() if l.name().lower() == lemma.lower()]
wn = WordNet()

class Lemma:

    def __init__(self, s, name):
        self.s, self.n = (s, name)

    def name(self):
        return self.n

    def synset(self):
        return self.s

    def count(self):
        return self.s.row[4][self.s.row[3].index(self.n)]

    def derivationally_related_forms(self):
        related = self.s.row[5]
        return [Lemma(Sense(n), l) for n, l in related[self.s.row[3].index(self.n)]] if related else []

class Sense:

    def __init__(self, name):
        self.n = name
        self.row = wn.data['s'][name]

    def __eq__(self, other):
        return isinstance(other, Sense) and self.n == other.n

    def __hash__(self):
        return hash(self.n)

    def __lt__(self, other):
        return self.n < other.n

    def name(self):
        return self.n

    def pos(self):
        return self.row[0]

    def lexname(self):
        return self.row[1]

    def definition(self):
        return self.row[2]

    def lemma_names(self):
        return self.row[3].copy()

    def lemmas(self):
        return [Lemma(self, n) for n in self.row[3]]

    def closure(self, rel):
        seen, queue = ({self}, deque([self]))
        while queue:
            for s in rel(queue.popleft()):
                if s not in seen:
                    seen.add(s)
                    queue.append(s)
                    yield s

    def hypernym_paths(self):
        parents = self.hypernyms() + self.instance_hypernyms()
        return [p + [self] for s in parents for p in s.hypernym_paths()] if parents else [[self]]

    def wup_similarity(self, other):

        def distances(s):
            paths = s.hypernym_paths()
            d = {}
            for path in paths:
                for i, a in enumerate(reversed(path)):
                    d[a] = min(i, d.get(a, i))
            return d
        a, b = (distances(self), distances(other))
        common = a.keys() & b.keys()
        fake = self.pos() != 'n' or other.pos() != 'n'
        if not common and (not fake):
            return None
        depths = {x: [len(p) for p in x.hypernym_paths()] for x in common}
        level = max((min(v) for v in depths.values()), default=0)
        if fake and level <= 1 and (self not in common):
            return 2 / (4 + max(a.values()) + max(b.values()))
        lcs = min((x for x in common if min(depths[x]) == level))
        if self in common and min(depths[self]) == level:
            lcs = self
        depth = max(depths[lcs])
        up = distances(lcs)

        def shortest(side):
            return min((side[x] + up[x] for x in side.keys() & up.keys()))
        return 2 * depth / (2 * depth + shortest(a) + shortest(b))
for i, method in enumerate(LINKS):
    setattr(Sense, method, lambda self, i=i: [Sense(n) for n in self.row[6][i]])
