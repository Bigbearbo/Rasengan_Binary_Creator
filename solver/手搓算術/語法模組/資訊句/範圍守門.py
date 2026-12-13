# -*- coding: utf-8 -*-
import hashlib
import os
import runpy
GUARDS = '__internal__/guards.py'
_cache = {}

def 排除():
    if not _cache:
        os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
        g = runpy.run_path(GUARDS)['guards']()
        _cache['r'], _cache['h'] = (frozenset(g[3]), frozenset(g[4]))
        if len(_cache['r']) < 300:
            raise SystemExit(f"範圍守門：保留題號只有 {len(_cache['r'])} 筆，不對，停")
    return (_cache['r'], _cache['h'])

def 可用(pid, text=None):
    r, h = 排除()
    try:
        n = int(str(pid).split('-')[-1])
    except ValueError:
        return False
    if n in r:
        return False
    if text is not None and hashlib.sha256(text.encode()).hexdigest() in h:
        return False
    return True

def 過濾(pairs):
    return [(p, t) for p, t in pairs if 可用(p, t)]
