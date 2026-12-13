# -*- coding: utf-8 -*-
from contextlib import contextmanager
from contextvars import ContextVar
from functools import lru_cache
import hashlib
import json
import marshal
from types import CodeType
_目前 = ContextVar('規則事件', default=None)

@contextmanager
def 收集(啟用):
    事件 = [] if 啟用 else None
    票 = _目前.set(事件)
    try:
        yield 事件
    finally:
        _目前.reset(票)

def 接(事件, *, 取代=False):
    目前 = _目前.get()
    if 目前 is not None:
        if 取代:
            目前.clear()
        目前.extend(事件)

def 啟用():
    return _目前.get() is not None

def 目前():
    return _目前.get()

def _規整(碼):
    常數 = tuple((_規整(x) if isinstance(x, CodeType) else x for x in 碼.co_consts))
    return 碼.replace(co_consts=常數, co_filename='', co_firstlineno=1, co_linetable=b'')

@lru_cache(maxsize=512)
def _版本(碼):
    return hashlib.sha256(marshal.dumps(_規整(碼))).hexdigest()

def 記(規則, 函式, 輸入, 輸出, 前置量=(), *, 規則資料=None):
    事件 = _目前.get()
    if 事件 is not None:
        版本 = _版本(函式.__code__)
        if 規則資料 is not None:
            定義 = json.dumps(規則資料, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
            版本 = hashlib.sha256(f'{版本}\n{定義}'.encode('utf-8')).hexdigest()
        事件.append(dict(規則=規則, 版本=版本, 輸入=輸入, 輸出=輸出, 前置量=list(前置量)))

def 欄位有效(r):
    基本 = {'答', '欄', '步驟旗標'}
    return isinstance(r, dict) and (set(r) == 基本 or (set(r) == 基本 | {'事件'} and isinstance(r['事件'], list) and all((isinstance(e, dict) and set(e) == {'規則', '版本', '輸入', '輸出', '前置量'} and isinstance(e['規則'], str) and isinstance(e['版本'], str) and isinstance(e['輸入'], dict) and isinstance(e['輸出'], dict) and isinstance(e['前置量'], list) and all((isinstance(k, str) for k in e['前置量'])) for e in r['事件']))))
