# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path

@lru_cache(None)
def 表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _是已知實詞(w: str) -> bool:
    wl = w.lower()
    t = 表()
    if wl in t['助動形表'] or wl in t['及物動詞'] or wl in t['不及物動詞']:
        return True
    try:
        from 語形 import 還原 as _還原
        res = _還原.還原(wl)
        if res and res[0].get('依據') != '表中沒有':
            return True
    except Exception:
        pass
    return False

def 動形(w: str) -> set:
    import 詞形
    wl = w.lower()
    t = 表()
    if wl in t['助動形表']:
        return set(t['助動形表'][wl])
    原 = 詞形.動詞原形(wl)
    if not 原 and (wl in t['及物動詞'] or wl in t['不及物動詞']):
        return {'原', '非三', '現我'}
    if not 原 or not _是已知實詞(原):
        重前 = t['重做前綴']
        if wl.startswith(重前) and len(wl) > len(重前) + 2:
            return 動形(wl[len(重前):])
        return set()
    形 = {k for k, v in 詞形.動詞變化(原).items() if v == wl}
    過尾 = t['規則過去尾']
    if not 形 and wl.endswith(過尾) and (wl != 原):
        形 = {'過', '分'}
    elif wl == 原 and len(wl) > len(過尾) + 2 and wl.endswith(過尾):
        去尾 = wl[:-len(過尾)]
        if 詞形.動詞原形(去尾) == 去尾:
            形 |= {'過', '分'}
    if '原' in 形:
        形 |= {'非三', '現我'}
    if '過' in 形:
        形 |= {'過單', '過複'}
    return 形

def 動詞原形(w: str) -> str:
    import 詞形
    return 詞形.動詞原形(w.lower()) or ''
