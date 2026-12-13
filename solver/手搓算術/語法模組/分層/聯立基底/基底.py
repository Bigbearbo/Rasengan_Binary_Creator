# -*- coding: utf-8 -*-
from fractions import Fraction as F

def clean(d):
    return {k: v for k, v in d.items() if v}

def add(a, b, k=F(1)):
    c = dict(a)
    for i, v in b.items():
        c[i] = c.get(i, F(0)) + k * v
    return clean(c)

def scale(a, k):
    return clean({i: v * k for i, v in a.items()})

def dumpvec(x):
    return {k: str(v) for k, v in sorted(x.items())}

class Basis:

    def __init__(self, rows):
        self.rows = rows
        self.basis = {}
        self.conflict = None
        for i, (a, b) in rows.items():
            a = dict(a)
            w = {i: F(1)}
            for pivot, (u, v, uw) in sorted(self.basis.items()):
                k = a.get(pivot, F(0))
                if k:
                    a = add(a, u, -k)
                    b -= k * v
                    w = add(w, uw, -k)
            if not a:
                if b:
                    self.conflict = (w, b)
                    return
                continue
            pivot = min(a)
            k = 1 / a[pivot]
            self.basis[pivot] = (scale(a, k), b * k, scale(w, k))

    def prove(self, target):
        a = dict(target)
        v = F(0)
        weights = {}
        for pivot, (u, b, w) in sorted(self.basis.items()):
            k = a.get(pivot, F(0))
            if k:
                a = add(a, u, -k)
                v += k * b
                weights = add(weights, w, k)
        if a:
            return (None, dumpvec(a))
        return ({'value': str(v), 'weights': dumpvec(weights)}, None)
