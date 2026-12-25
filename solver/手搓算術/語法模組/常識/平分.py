# -*- coding: utf-8 -*-
import json
from functools import lru_cache
from pathlib import Path

@lru_cache(1)
def _表() -> frozenset:
    return frozenset(json.loads(Path(__file__).with_name('平分.json').read_text(encoding='utf-8'))['字'])

def 是平分(字: str) -> bool:
    return 字.lower() in _表()
