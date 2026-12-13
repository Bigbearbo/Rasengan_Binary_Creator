# -*- coding: utf-8 -*-
from fractions import Fraction as F
from copy import deepcopy

def vector_key(v):
    return tuple(sorted(v.items()))

class RoundWorkspace:

    def __init__(self, D, execute, limit, *, support_closure=None):
        self.D, self.execute, self.limit = (D, execute, limit)
        self.support_closure = support_closure
        self.rows = self.base = None
        self.proofs, self.subbases, self.verified = ({}, {}, {})
        self.stats = dict(base_builds=0, base_hits=0, proof_calls=0, proof_hits=0, subbasis_builds=0, subbasis_hits=0, verify_calls=0, verify_hits=0, cache_bypasses=0, peak_entries=0)
        if support_closure is not None:
            self.stats.update(sparse_queries=0, input_anchors=0, relevant_anchors=0, disconnected_anchors=0, missing_support=0, size_cover_misses=0, span_checks=0, span_misses=0, support_skips=0)

    def sparse_pool(self, residuals, target, max_size):
        from .sparse_range_index import prepare
        return prepare(self.D, self.support_closure, self, residuals, target, max_size)

    def bind(self, rows):
        if self.base is None:
            self.rows = deepcopy(rows)
            self.base = self.D.Basis(self.rows)
            self.stats['base_builds'] += 1
        else:
            self.D.require(list(self.rows.items()) == list(rows.items()), 'range workspace changed rows')
            self.stats['base_hits'] += 1
        return self.base

    def _store(self, cache, key, value):
        if len(cache) < self.limit:
            cache[key] = value
            self.stats['peak_entries'] = max(self.stats['peak_entries'], sum(map(len, (self.proofs, self.subbases, self.verified))))
        else:
            self.stats['cache_bypasses'] += 1
        return value

    def prove(self, target):
        key = vector_key(target)
        if key in self.proofs:
            self.stats['proof_hits'] += 1
            return deepcopy(self.proofs[key])
        self.stats['proof_calls'] += 1
        result = self.base.prove(target)
        self._store(self.proofs, key, deepcopy(result))
        return result

    def small_basis(self, ids, residuals, keys):
        key = tuple(((i, keys[i]) for i in ids))
        if key in self.subbases:
            self.stats['subbasis_hits'] += 1
            return self.subbases[key]
        self.stats['subbasis_builds'] += 1
        return self._store(self.subbases, key, self.D.Basis({i: (residuals[i], F(0)) for i in ids}))

    def check(self, target, proof):
        key = (vector_key(target), proof['value'], tuple(proof['weights'].items()))
        if key in self.verified:
            self.stats['verify_hits'] += 1
            return self.verified[key]
        self.stats['verify_calls'] += 1
        return self._store(self.verified, key, self.D.check_proof(self.rows, target, proof, self.execute))
