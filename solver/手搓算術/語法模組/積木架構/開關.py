# -*- coding: utf-8 -*-
from __future__ import annotations
from contextlib import contextmanager
import sys
團隊系統 = '__internal__/團隊系統'
_覆蓋 = {}
_原get = None

def _安裝():
    global _原get
    if _原get is not None:
        return
    if 團隊系統 not in sys.path:
        sys.path.insert(0, 團隊系統)
    import 團隊參數 as T
    _原get = T.get

    def get(名稱, 預設=None):
        if 名稱 in _覆蓋:
            return _覆蓋[名稱]
        return _原get(名稱, 預設)
    get._積木覆蓋 = True
    T.get = get

def 設(d):
    _安裝()
    for k, v in d.items():
        if k is None:
            continue
        if v is None:
            _覆蓋.pop(k, None)
        else:
            _覆蓋[k] = int(v) if isinstance(v, bool) else v
_凍結 = {'資料': None, 'sha': None}

def 讀共用檔():
    import json
    _安裝()
    import 團隊參數 as T
    with open(T.JSON, encoding='utf-8') as f:
        return json.load(f)

def 資料指紋(資料):
    import hashlib
    import json
    return hashlib.sha256(json.dumps(資料, ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()

def 凍結(資料=None):
    _安裝()
    import 團隊參數 as T
    if 資料 is None:
        資料 = 讀共用檔()
    _凍結['資料'], _凍結['sha'] = (資料, 資料指紋(資料))
    T._load = lambda: _凍結['資料']
    return _凍結['sha']

def 快照():
    if _凍結['資料'] is None:
        return None
    值 = {k: v.get('值') if isinstance(v, dict) else v for k, v in _凍結['資料'].items()}
    return {'凍結SHA256': _凍結['sha'], '覆蓋': dict(_覆蓋), '生效值': {**值, **_覆蓋}}

def 清():
    _覆蓋.clear()

def 現況():
    return dict(_覆蓋)

def 讀(名稱, 預設=None):
    _安裝()
    import 團隊參數 as T
    return T.get(名稱, 預設)

@contextmanager
def 暫設(d):
    _安裝()
    缺 = object()
    舊 = {k: _覆蓋.get(k, 缺) for k in d if k is not None}
    try:
        設(d)
        yield
    finally:
        for k, v in 舊.items():
            if v is 缺:
                _覆蓋.pop(k, None)
            else:
                _覆蓋[k] = v
