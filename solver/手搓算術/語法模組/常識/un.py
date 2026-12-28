# -*- coding: utf-8 -*-
import json
from functools import lru_cache
from pathlib import Path

@lru_cache(1)
def _表() -> dict:
    return {k: frozenset(v) for k, v in json.loads(Path(__file__).with_name('un對.json').read_text(encoding='utf-8')).items() if k != '說明'}

def 正面(字: str) -> str:
    字 = 字.lower()
    底 = 字[2:] if 字.startswith('un') else ''
    if 底 in _表()['做過的'] | _表()['樣子']:
        return 底
    做 = 還原(字)
    return 底 if 做 and 做[1] == 底 else ''

@lru_cache(None)
def 還原(字: str):
    import 詞形
    字 = 字.lower()
    if not 字.startswith('un'):
        return None
    原 = 詞形.動詞原形(字[2:]) or 字[2:]
    return (原, 詞形.動詞變化(原).get('分') or 原 + 'ed') if 原 in _表()['動作'] else None
