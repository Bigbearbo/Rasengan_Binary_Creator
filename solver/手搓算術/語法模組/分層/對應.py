# -*- coding: utf-8 -*-
import importlib
import pkgutil
點 = {'事實': [], '隱含變化': [], '所求': [], '收尾': [], '守門': [], '說': [], '說式': [], '出題': [], '候選格': [], '問法': [], '拒因題': []}
開關 = {}
來源 = []

def 接(登記點, 層, 開關名=None):

    def deco(f):
        點[登記點].append(f)
        來源.append((登記點, 層, f.__name__))
        if 開關名:
            開關.setdefault(開關名, False)
        return f
    return deco

def 問(登記點, *a):
    for f in 點[登記點]:
        r = f(*a)
        if r is not None:
            return r
    return None
_載過 = False

def 載入():
    global _載過
    if _載過:
        return
    _載過 = True
    import os
    for m in sorted((x.name for x in pkgutil.iter_modules([os.path.dirname(os.path.abspath(__file__))]) if x.name.startswith('對應_'))):
        importlib.import_module(f'{__package__}.{m}')
