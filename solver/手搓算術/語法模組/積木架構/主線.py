# -*- coding: utf-8 -*-
from __future__ import annotations
from contextlib import contextmanager
import contextvars
import copy
import threading
from . import 開關
參數名 = '積木_主線'
檔位參數 = '積木_主線_檔位'
預設檔位 = '嚴,中,收斂'
基底拒答原因 = '（整題層合併：基底此讀拒答）'
_暫停 = contextvars.ContextVar('積木主線暫停', default=False)
_已裝 = {}
_本緒 = threading.local()

def _拆(v):
    return [x.strip() for x in str(v or '').replace('，', ',').split(',') if x.strip()]

def 名單():
    v = 開關.讀(參數名, '')
    return _拆(v) if isinstance(v, str) else []

def 檔位():
    v = 開關.讀(檔位參數, 預設檔位)
    return set(_拆(v if isinstance(v, str) else 預設檔位))

def 合併器(B=None):
    if B is None:
        return next(iter(_已裝.values()), None)
    return _已裝.get(id(B))

def 裝(B):
    名 = 名單()
    if not 名:
        return None
    if getattr(B.solve, '_積木主線', False):
        return _已裝.get(id(B))
    if getattr(B.solve, '_積木合併', False):
        raise SystemExit('積木_主線：這個程式腦已經有別人裝的合併層（回歸 +積木 與 積木_主線 不要同時開）')
    from . import 註冊表, 合併層
    合 = 合併層.合併器(B, 註冊表.取(名)).安裝()
    merged = B.solve

    def solve(objs):
        if _暫停.get():
            return 合.原solve(objs)
        r = merged(objs)
        記 = getattr(_本緒, '記', None)
        if 記 is not None:
            記.append((objs, r.get('積木') if isinstance(r, dict) else None))
        return r
    solve._積木合併 = True
    solve._積木主線 = True
    B.solve = solve
    _已裝[id(B)] = 合
    print(f'積木_主線：已裝合併層 {名}；補答檔位 {sorted(檔位())}', flush=True)
    return 合

@contextmanager
def 暫停():
    tok = _暫停.set(True)
    try:
        yield
    finally:
        _暫停.reset(tok)

def 記讀(R):
    if not _已裝 or getattr(R.read_once, '_積木主線', False):
        return

    def 包(f):

        def g(*a, **k):
            舊 = getattr(_本緒, '記', None)
            _本緒.記 = []
            try:
                r = f(*a, **k)
                if isinstance(r, dict):
                    hit = [z for o, z in _本緒.記 if o is r.get('objs')]
                    if hit and hit[0]:
                        r['積木'] = hit[0]
                return r
            finally:
                _本緒.記 = 舊
        g._積木主線 = True
        return g
    R.read_once, R.read_once_ext = (包(R.read_once), 包(R.read_once_ext))

def 採用名(r):
    if not isinstance(r, dict) or r.get('status') != 'ok':
        return None
    z = r.get('積木') or {}
    j = str(z.get('判定') or '')
    if '採用' in j and '不一致' not in j and ('照舊拒' not in j):
        return z.get('採用') or '?'
    return None

def 證書(r):
    z = r.get('積木') or {}
    return {'積木': z.get('採用'), '證書': z.get('證書'), '基底拒因': z.get('基底拒因')}

def 當拒答(r):
    return dict(r, status='refused', value=None, prefix=None, 拒答原因=基底拒答原因)

def 整題(P, lv, 定):
    補 = [(src, v, y) for src, d in P['源'].items() for v, y in d.items() if y and y.get('積木採用')]
    if not 補:
        return 定(P, lv)
    B0 = dict(P, 源={src: dict(d) for src, d in P['源'].items()})
    for src, v, y in 補:
        B0['源'][src][v] = 當拒答(y)
    b = 定(B0, lv)
    if b['status'] == 'ok':
        異 = sorted({str(y['value']) for _, _, y in 補} - {str(b['value'])})
        if 異:
            return dict(b, 放行=str(b.get('放行')) + '（基底整題已答；插件衝突只記錄）', 積木衝突=f"基底 {b['value']} vs 插件讀 {'、'.join(異)}")
        return dict(b, 放行=str(b.get('放行')) + '（基底整題已答）')
    if lv not in 檔位():
        return b
    f = 定(P, lv)
    用 = [y for src, _, y in 補 if src == f.get('源')]
    if f['status'] == 'ok' and 用:
        f = dict(f, 積木採用=用[0]['積木採用'], 積木證書=[y.get('積木證書') for y in 用])
    return f

def 讀標(r):
    return r.get('積木採用') if isinstance(r, dict) else None

def 混合整題(reads, 定, lv):
    補 = [x for x in reads if 讀標(x)]
    if not 補:
        return (定(reads), None)
    base = [當拒答(x) if 讀標(x) else x for x in reads]
    b = 定(base)
    if b['status'] == 'ok':
        異 = sorted({str(x['value']) for x in 補} - {str(b['value'])})
        if 異:
            return (dict(b, 積木衝突=f"基底 {b['value']} vs 插件讀 {'、'.join(異)}"), '基底整題已答；插件衝突只記錄')
        return (b, '基底整題已答')
    if lv not in 檔位():
        return (b, f'基底整題拒答；放行檔 {lv} 不在 {檔位參數}')
    f = 定(reads)
    if f['status'] != 'ok':
        return (f, '基底整題拒答；含插件讀仍拒')
    f = dict(f, 積木採用=讀標(補[0]), 積木證書=[x.get('積木證書') for x in 補])
    f['標註'] = f"{f.get('標註') or f['value']}；積木採用: {讀標(補[0])}"
    return (f, '基底整題拒答 → 插件補答')
