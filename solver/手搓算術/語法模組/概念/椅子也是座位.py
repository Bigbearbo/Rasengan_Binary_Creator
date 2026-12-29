# -*- coding: utf-8 -*-
import re
from functools import lru_cache
import 螺旋語 as 語
_問 = re.compile('^(?P<頭>.*?)[Hh]ow many (?:(?P<人>[a-z]+) (?:can|could) (?:sit(?: down)?|be seated)|seats are there|seats)\\b(?P<尾>[^?]*)\\?$')

@lru_cache(None)
def 坐幾個(字: str) -> str:
    from 詞網帳 import wn
    上 = {p.name() for x in wn.synsets(字, 'n')[:1] for q in x.hypernym_paths() for p in q}
    return '一個' if 上 & {'chair.n.01', 'stool.n.01'} else '好幾個' if 'seat.n.03' in 上 and 字 != 'seat' else ''

def _詞們(句: str) -> list:
    import 接基本行
    return [d for d in 語.取欄(接基本行.基本行(句), '詞') if d['位']]

def 照題(題: str) -> str:
    import 題文正規
    from 文法部件 import 型別
    if 'seat' not in 題 and ' sit' not in 題:
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    m = _問.match(問)
    if not m or (m['人'] and m['人'] != 'people' and ('人' not in 型別(m['人']))) or any((坐幾個(d['原形']) for d in _詞們(問))):
        return 題
    全 = [(k, d) for k, s in enumerate(身) for d in _詞們(s)]
    椅 = [(k, d) for k, d in 全 if 坐幾個(d['原形']) == '一個']
    長 = {(d['原形'], k) for k, d in 全 if 坐幾個(d['原形']) == '好幾個'}
    有座 = {k for k, d in 全 if d['原形'] == 'seat'}
    if not 椅 or any((not any((j in 有座 for 名2, j in 長 if 名2 == 名)) for 名, _ in 長)):
        return 題
    if m['人'] and any((d['原字'] == m['人'] for _, d in 全)):
        return 題
    for k, d in sorted(椅, key=lambda x: -int(x[1]['位'])):
        位, 字 = (int(d['位']), d['原字'])
        身[k] = 身[k][:位] + ('seats' if 字.endswith('s') else 'seat') + 身[k][位 + len(字):]
    return ' '.join([*身, f"{m['頭']}How many seats are there?" if m['人'] else 問])
照題.說得出 = lambda 題, 句: '椅子也是座位，一張坐一個人' if ' sit' in 句 or any((坐幾個(d['原形']) for d in _詞們(句))) else ''
