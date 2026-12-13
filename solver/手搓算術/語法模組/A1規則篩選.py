# -*- coding: utf-8 -*-
from collections import defaultdict
from contextlib import contextmanager
from contextvars import ContextVar
from functools import wraps
import re

def _word(term):
    return term.isalpha()

class Prefilter:

    def __init__(self, rules):
        self.rules = tuple(rules)
        self.terms = tuple(sorted({term for branches in rules.values() for branch in branches for term in branch}))
        index = {term: col for col, term in enumerate(self.terms)}
        self.branches = tuple(((rule, tuple(sorted({index[term] for term in branch}))) for rule, branches in rules.items() for branch in branches))
        if any((not cols for _, cols in self.branches)) or set(self.rules) != {r for r, _ in self.branches}:
            raise ValueError('Each declared rule needs at least one nonempty branch')
        self.word_columns = {term: index[term] for term in self.terms if _word(term)}
        self.phrases = tuple(((index[term], term) for term in self.terms if not _word(term)))
        self.postings = defaultdict(list)
        for row, (_, cols) in enumerate(self.branches):
            for col in cols:
                self.postings[col].append(row)
        self.masks = tuple(((rule, sum((1 << c for c in cols))) for rule, cols in self.branches))

    def features(self, text):
        text = text.lower()
        words = self.word_columns.keys() & set(re.findall('\\w+', text))
        return {self.word_columns[word] for word in words} | {col for col, term in self.phrases if term in text}

    def batch(self, texts, mode):
        if mode == 'inverted':
            return [self.inverted(self.features(text)) for text in texts]
        if mode == 'bitset':
            return [self.bitset(self.features(text)) for text in texts]
        if mode == 'cuda':
            return self.cuda(texts)
        raise ValueError(f'Unknown backend {mode}')

    def inverted(self, features):
        votes = defaultdict(int)
        for col in features:
            for row in self.postings[col]:
                votes[row] += 1
        return {self.branches[row][0] for row, n in votes.items() if n == len(self.branches[row][1])}

    def bitset(self, features):
        mask = sum((1 << col for col in features))
        return {rule for rule, pattern in self.masks if mask & pattern == pattern}

    def cuda(self, texts):
        import torch
        if not torch.cuda.is_available():
            raise RuntimeError('CUDA unavailable')
        cols = [col for _, branch in self.branches for col in branch]
        rows = [idx for idx, (_, branch) in enumerate(self.branches) for _ in branch]
        weights = torch.zeros((len(self.terms), len(self.branches)), dtype=torch.float32)
        weights[cols, rows] = 1
        weights = weights.to('cuda')
        thresholds = torch.tensor([len(branch) for _, branch in self.branches], device='cuda')
        kept = []
        width = len(self.terms)
        for start in range(0, len(texts), 512):
            chunk = texts[start:start + 512]
            values = bytearray(len(chunk) * width)
            for row, text in enumerate(chunk):
                for col in self.features(text):
                    values[row * width + col] = 1
            features = torch.frombuffer(values, dtype=torch.uint8).reshape(len(chunk), width)
            hit = (features.to(device='cuda', dtype=torch.float32) @ weights == thresholds).cpu().tolist()
            kept.extend(({key for yes, (key, _) in zip(row, self.branches) if yes} for row in hit))
        return kept

class Shadow:

    def __init__(self, modules, active_rules):
        self.modules = modules
        self.active_rules = frozenset(active_rules)
        self.current = ContextVar('A1_prefilter_current', default=None)
        self.calls = defaultdict(int)

    def _wrap(self, family, function):

        @wraps(function)
        def checked(text, *args, **kwargs):
            row = self.current.get()
            if row is not None and text == row[0]:
                if family not in row[1]:
                    self.calls['skipped'] += 1
                    return None
                self.calls['kept'] += 1
            else:
                self.calls['different_text'] += 1
            return function(text, *args, **kwargs)
        return checked

    @contextmanager
    def installed(self):
        originals = {}
        try:
            for name, module in self.modules.items():
                old = module.族們
                declared = {key for mod, key in self.active_rules if mod == name}
                found = {key for key, _ in old if key in declared}
                if found != declared:
                    raise ValueError(f'Declaration without installed family in {name}')
                originals[name] = old
                entries = ((key, self._wrap((name, key), fn) if key in declared else fn) for key, fn in old)
                module.族們 = type(old)(entries)
            yield
        finally:
            for name, old in originals.items():
                self.modules[name].族們 = old

    def solve(self, solver, text, selected):
        token = self.current.set((text, selected))
        try:
            return solver(text)
        finally:
            self.current.reset(token)
