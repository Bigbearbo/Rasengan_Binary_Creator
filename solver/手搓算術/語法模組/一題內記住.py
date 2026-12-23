# -*- coding: utf-8 -*-
from __future__ import annotations
import contextlib
import contextvars
_本 = contextvars.ContextVar('一題內記住', default=None)

@contextlib.contextmanager
def 開一題():
    if _本.get() is not None:
        yield
        return
    牌 = _本.set({})
    try:
        yield
    finally:
        _本.reset(牌)

def 取(名: str, 鍵, 算):
    本 = _本.get()
    if 本 is None:
        return 算()
    k = (名, 鍵)
    if k not in 本:
        本[k] = 算()
    return 本[k]
