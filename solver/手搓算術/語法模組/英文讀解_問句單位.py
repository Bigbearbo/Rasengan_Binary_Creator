# -*- coding: utf-8 -*-
import json
import os
import re
import sys
from functools import lru_cache
from pathlib import Path
HERE = Path(__file__).resolve().parent
表檔 = HERE / '知識庫' / '問句單位對齊.json'
_虛 = {'the', 'a', 'an', 'his', 'her', 'their', 'its', 'my', 'your', 'our', 'those', 'these', 'this', 'that', 'all', 'of', 'total', 'combined', 'overall', 'final', 'new', 'current', 'entire', 'whole', 'full', 'original', 'number', 'amount', 'quantity', 'count', 'many', 'much', 'more', 'fewer', 'less', 'different', 'kinds', 'types', 'sorts', 'each', 'every'}

def 開():
    if '--不要讀解_問句單位對齊' in sys.argv:
        return False
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('問句單位對齊')
    except Exception:
        v = os.environ.get('問句單位對齊')
    return str(v) not in ('0', 'False', 'false')

@lru_cache(maxsize=1)
def _表():
    d = json.loads(表檔.read_text(encoding='utf-8'))
    同 = {w: k for k, ws in d['同義'].items() for w in ws}
    維 = {u: dim for dim, us in d['維度單位'].items() for u in us}
    上 = {k: set(v) for k, v in d['上位'].items()}
    return (同, d['維詞'], 維, 上, set(d['泛物']))

@lru_cache(maxsize=4096)
def 單(w):
    w = w.lower().strip()
    if ' ' in w:
        ws = w.split()
        return ' '.join(ws[:-1] + [單(ws[-1])])
    try:
        sys.path.insert(0, str(HERE / '語形'))
        import 構詞
        r = 構詞.單數(w)
    except Exception:
        r = None
    if r:
        return r
    if w in ('feet',):
        return 'foot'
    if re.search('[^aeiou]ies$', w):
        return w[:-3] + 'y'
    if re.search('(?:ches|shes|sses|xes|zes)$', w):
        return w[:-2]
    return w[:-1] if len(w) > 3 and w.endswith('s') and (not w.endswith(('ss', 'us', 'is'))) else w

def _候選字(片語):
    ws = [w for w in re.findall("[a-z$¢][a-z\\-']*|[$¢]", 片語.lower())]
    if 'of' in ws:
        i = len(ws) - 1 - ws[::-1].index('of')
        後, 前 = (ws[i + 1:], ws[:i])
    else:
        後, 前 = (ws, [])
    out = []
    for 段 in (後, 前):
        段 = [w for w in 段 if w not in _虛]
        if len(段) >= 2:
            out.append(' '.join(段[-2:]))
        out.extend(reversed(段))
    return out

def 問句單位對齊(片語, 題中單位清單):
    if not 片語 or not 題中單位清單:
        return None
    同, 維詞, 維, 上, 泛 = _表()
    清 = [u for u in 題中單位清單 if u]
    正 = {u: 單(u) for u in 清}

    def 唯一(條):
        hit = [u for u in 清 if 條(u, 正[u])]
        return hit[0] if len(hit) == 1 else None
    for w in _候選字(片語):
        s = 單(w)
        if (u := 唯一(lambda u, n: n == s or u.lower() == w)):
            return u
        g = 同.get(w) or 同.get(s)
        if g and (u := 唯一(lambda u, n: 同.get(u.lower()) == g or 同.get(n) == g)):
            return u
        if w in 維詞 and (u := 唯一(lambda u, n: 維.get(n) in 維詞[w])):
            return u
        成 = 上.get(s) or 上.get(w)
        if 成 and (u := 唯一(lambda u, n: n in 成 or n.split()[-1] in 成)):
            return u
        if (w in 泛 or s in 泛) and (u := 唯一(lambda u, n: n not in 維 and 同.get(n) not in ('dollar', 'cent') and (u != '$'))):
            return u
    return None
if __name__ == '__main__':
    for 片, 清, 期 in (('money', ['dollar', 'apple'], 'dollar'), ('dollars', ['$'], '$'), ('apples', ['apple', 'pear'], 'apple'), ('fruits', ['apple', 'pencil'], 'apple'), ('fruits', ['apple', 'banana'], None), ('total weight', ['pound', 'dollar'], 'pound'), ('items', ['marble', 'dollar'], 'marble'), ('pieces of candy', ['candy', 'box'], 'candy'), ('kids', ['children'], 'children'), ('number of pencils tom has', ['pencil', 'pen'], 'pencil'), ('cookies', ['cookie', 'dollar'], 'cookie'), ('distance', ['mile', 'hour'], 'mile'), ('flowers', ['rose', 'vase'], 'rose'), ('cars', ['truck'], None)):
        r = 問句單位對齊(片, 清)
        print('ok ' if r == 期 else 'NG ', 片, 清, '→', r)
