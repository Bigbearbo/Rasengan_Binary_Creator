# -*- coding: utf-8 -*-
import os
import sys
from contextlib import contextmanager
from contextvars import ContextVar
環境鍵 = frozenset(('數字前處理', '雙解', '引擎後備秒', '候選層_開', '句型卡', '子句解壓', '英文讀解', '自學規則', '英文讀解_數位選取', '後備讀法'))
旗標鍵 = frozenset((f'--不要引擎{名}' for 名 in ('英文讀解', '倉鼠雙算', '程式讀題', '混合入口', '所求非已知', '缺量擋')))
_選項 = ContextVar('引擎請求開關', default={})

@contextmanager
def 用(選項):
    if not 選項:
        yield
        return
    token = _選項.set({**_選項.get(), **選項})
    try:
        yield
    finally:
        _選項.reset(token)

def 指定(鍵):
    return _選項.get().get(鍵)

def 取(鍵, 預設=None):
    return _選項.get().get(鍵, os.environ.get(鍵, 預設))

def 有旗(鍵):
    return 鍵 in _選項.get() or 鍵 in sys.argv
