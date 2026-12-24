# -*- coding: utf-8 -*-
import json
from functools import lru_cache
from pathlib import Path

@lru_cache(1)
def _表() -> dict:
    import 詞形
    出 = {}
    for a, b in json.loads(Path(__file__).with_name('兩半.json').read_text(encoding='utf-8'))['對']:
        for x, y in ((a, b), (b, a)):
            for 形 in {x, 詞形.幹(x) or x}:
                出.setdefault(形, set()).add(y)
    return 出

def 另一半(字: str) -> frozenset:
    return frozenset(_表().get(字.lower(), ()))

@lru_cache(1)
def _字頭() -> tuple:
    return tuple(json.loads(Path(__file__).with_name('兩半.json').read_text(encoding='utf-8'))['否定字頭'])

def 相反(長: str, 短: str) -> bool:
    return any((長.lower() == 頭 + 短.lower() for 頭 in _字頭()))
