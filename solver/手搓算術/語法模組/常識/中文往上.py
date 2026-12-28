# -*- coding: utf-8 -*-
import json
from functools import lru_cache
from pathlib import Path
_夾 = Path(__file__).parent

@lru_cache(1)
def 表() -> dict:
    d = json.loads((_夾 / '中文往上.json').read_text(encoding='utf-8'))
    d['員'] = {}
    for 類, 們 in d['成員'].items():
        for w in 們.split():
            d['員'].setdefault(w, []).append(類)
    d['網'] = json.loads((_夾 / '中文往上_詞網.json').read_text(encoding='utf-8'))
    return d

def _一層(詞: str) -> list:
    d = 表()
    出 = list(d['員'].get(詞, []))
    if d['類的上面'].get(詞):
        出.append(d['類的上面'][詞])
    return 出

@lru_cache(20000)
def _往上(詞: str) -> tuple:
    d = 表()
    頭 = next((詞[i:] for i in range(len(詞)) if _一層(詞[i:]) and (i == 0 or len(詞) - i > 1 or 詞[i:] in d['一個字的尾巴可信'].split())), '')
    出 = [頭] if 頭 and 頭 != 詞 else []
    排 = [頭] if 頭 else []
    while 排:
        for c in _一層(排.pop(0)):
            if c not in 出 and c != 詞:
                出.append(c)
                排.append(c)
    if not 出 and len(詞) > 1 and (詞[0] in d['前面只說樣子']['字'].split()) and (詞 not in d['前面只說樣子']['不是'].split()) and (底 := ([x for x in _往上(詞[1:])] or [詞[1:]])) and ({詞[1:], *底} & set(d['前面只說樣子']['哪幾類'].split())):
        出 = list(dict.fromkeys([詞[1:], *底]))
    if not 出:
        for c in d['網'].get(詞, '').split():
            出 += [x for x in (c, *_往上(c)) if x not in 出 and x != 詞]
    return tuple(出)

def 往上(詞: str) -> list:
    return list(_往上(詞))

def 屬於(詞: str, 類: str, 型別=(), 類的型別=()) -> str:
    d, 上 = (表(), _往上(詞))
    if 詞 == 類:
        return '是'
    if 類 in d['說不準'].get(詞, '').split() or any((類 in d['說不準'].get(x, '').split() for x in 上)):
        return '不知道'
    if 類 in 上:
        return '不知道' if 類 in d['通常'] else '是'
    if list(型別) == [類]:
        return '是'
    if 型別 and 類的型別 and (not set(型別) & set(類的型別)):
        from 基本.中文 import 詞庫
        return '否' if 上 or 詞庫.查(詞)['從'] == '整詞' else '不知道'
    if len(類) > 1 and 詞.endswith(類) and 型別 and set(型別) & set(類的型別):
        return '是'
    for 組 in d['不會同時是']:
        組 = 組.split()
        if 類 in 組 and any((x in 組 for x in (詞, *上))):
            return '否'
    return '不知道'
