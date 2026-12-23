# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path

@lru_cache(maxsize=1)
def _自己的() -> frozenset:
    import 概念詞
    d = json.loads((Path(__file__).parent / '英文階梯' / '概念表_分' / '誰的那堆.json').read_text(encoding='utf-8'))
    return frozenset((w for v in d['可能是自己的'] for w in {v, *概念詞.詞形(v)}))

@lru_cache(maxsize=1)
def _拿出來():
    import 概念詞
    import 詞形
    d = json.loads((Path(__file__).parent / '英文階梯' / '概念表_分' / '誰的那堆.json').read_text(encoding='utf-8'))
    式 = []
    for v in d['拿出來']:
        頭, _, 尾 = v.partition(' ')
        形 = {頭, *概念詞.詞形(頭), *詞形.動詞變化(頭).values()}
        式.append('(?:' + '|'.join(sorted(map(re.escape, 形), key=len, reverse=True)) + ')' + (' ' + 尾 if 尾 else ''))
    return re.compile('(?i)\\b(?:' + '|'.join(式) + ')\\b')

def _句號(id_: str):
    m = re.match('S(\\d+)\\.', str(id_))
    return int(m[1]) if m else None

def 歸帳(簿, 題面: str):
    import 每句出事實
    if 簿 is None or getattr(簿, '候選組們', None) or (not getattr(簿, '事實', None)):
        return None
    事實 = 簿.事實
    動 = [k for k, f in enumerate(事實) if f[0] in ('移轉', '取分') and len(f) >= 7 and (f[4] == '外')]
    if not 動:
        return None
    句們 = 每句出事實._句們(題面)
    名表 = None
    for k in 動:
        f = 事實[k]
        誰, 物, i = (f[3], f[5], _句號(f[1]))
        if i is None or i >= len(句們) - 1 or 誰 == '外' or (f[0] == '移轉' and (not (re.search('\\d+ of (?:the|them|those)\\b', 句們[i]) or _拿出來().search(句們[i])))):
            continue
        起 = [g for g in 事實 if g[0] == '量' and g[3] == 誰 and (g[4] == 物)]
        if not 起 or any((not (isinstance(g[5], str) and g[5].startswith('x')) or _句號(g[1]) != i for g in 起)):
            continue
        if any((g[0] in ('移轉', '取分') and g[4] == 誰 and (g[5] == 物) for g in 事實)):
            continue
        if any((誰 in str(x) for g in 事實 if g[0] in ('比較', '加總', '率', '整除') and '問' not in str(g[1]) for x in g[2:])):
            continue
        有 = {g[3] for g in 事實 if g[0] == '量' and g[4] == 物 and (g[3] != 誰) and (not isinstance(g[5], str))}
        有 |= {g[4] for g in 事實 if g[0] == '移轉' and g[5] == 物 and (g[4] not in ('外', 誰))}
        if not 有:
            continue
        if 名表 is None:
            名表 = dict(re.findall('(?m)^名 (\\S+) = ([^;\\n]+?) ;', 簿.輸出(None)[1]))
        名 = 名表.get(誰, '')
        if 名 and re.search(f'\\b{re.escape(名.split()[-1])}\\b', 句們[-1], re.I):
            return f'【規則守門】沒說 {名} 自己原來有幾個，只說他動了前面那堆：{句們[i]}'
        if len(有) > 1:
            return f'【規則守門】不只一個人有，沒說 {名} 動的是誰的：{句們[i]}'
        if set(re.findall('[a-z]+', 句們[i].lower())) & _自己的():
            return f'【規則守門】{名} 動的是他自己的還是別人的，沒說：{句們[i]}'
        事實[k] = (*f[:3], 有.pop(), *f[4:])
    return None
