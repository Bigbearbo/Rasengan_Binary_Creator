# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from contextlib import contextmanager
from contextvars import ContextVar
import 載入
表們 = ('常識/打怪.json',)
_開的: ContextVar[frozenset] = ContextVar('開的模式', default=frozenset())

def 開了哪些() -> frozenset:
    return _開的.get()

def 開著(名: str) -> bool:
    return 名 in _開的.get()

def 拆標籤(題: str) -> tuple:
    認得 = {t for 檔 in 表們 for t in 載入.表(檔)['標籤']}
    m = re.match('\\s*\\[([A-Za-z]+)\\]\\s*', 題)
    return ({m[1].lower()}, 題[m.end():]) if m and m[1].lower() in 認得 else (set(), 題)

def _全名(題: str, 名們: set) -> str:
    for 檔 in 表們:
        表 = 載入.表(檔)
        if not 名們 & {*表['標籤']}:
            continue
        for 短, 全 in sorted(表['縮寫'].items(), key=lambda x: -len(x[0])):
            題 = re.sub(f'\\b{re.escape(短)}\\b(?! points)', 全, 題)
            題 = re.sub(f'\\b([Hh])ow much {全}\\b', f'\\1ow many {全}', 題)
        for 字 in 表['傷害']:
            題 = re.sub(f'(?<=\\d ){字}\\b', 表['傷害算在'], 題)
        for 全 in {*表['縮寫'].values()}:
            題 = re.sub(f'\\b(how many {全}) (is|was)\\b', lambda m: f"{m[1]} {('are' if m[2] == 'is' else 'were')}", 題, flags=re.I)
    return 題

@contextmanager
def 開(題: str):
    名們, 文 = 拆標籤(題)
    記 = _開的.set(_開的.get() | 名們)
    try:
        yield (_全名(文, 名們) if 名們 else 題)
    finally:
        _開的.reset(記)
