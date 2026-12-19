# -*- coding: utf-8 -*-
import collections
import importlib.util
import json
import random
import re
import sys
from functools import lru_cache
from pathlib import Path
模 = Path(__file__).resolve().parents[1]
題檔 = 模 / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'

@lru_cache(maxsize=1)
def 詞表():
    c = collections.Counter()
    for l in open(題檔, encoding='utf-8'):
        c.update((w.lower() for w in re.findall('[A-Za-z]+', json.loads(l)['question'])))
    return c

@lru_cache(maxsize=1)
def _wn():
    from nltk.corpus import wordnet as wn
    wn.ensure_loaded()
    return wn

@lru_cache(maxsize=1)
def _功能():
    return set(json.loads((模 / '語形' / '語形表.json').read_text(encoding='utf-8'))['功能詞'])

@lru_cache(maxsize=None)
def _次(L, pos):
    return sum((l.count() for s in _wn().synsets(L, pos) for l in s.lemmas() if l.name().lower() == L))

@lru_cache(maxsize=None)
def _是詞目(w):
    return any((l.name().lower() == w for s in _wn().synsets(w) for l in s.lemmas()))

def 裁判(w, pos):
    R = _wn()._morphy(w, pos)
    if not R:
        return {w} if w in _功能() or pos == 'v' else None
    if w in _功能():
        強 = {L for L in R if L != w and _次(L, pos) > 0 and (pos == 'v')}
        return 強 | {w}
    if pos == 'v':
        if w in R:
            return {w} | {L for L in R if L != w and _次(L, 'v') > _次(w, 'v')}
        強 = {L for L in R if _次(L, 'v') > 0}
        if 強:
            return 強 | ({w} if _是詞目(w) else set())
        return {w} if not _wn().synsets(w) else set(R) | ({w} if _是詞目(w) else set())
    return set(R)

def 載(檔):
    p = Path(檔)
    sys.path[:0] = [str(p.parent), str(模)]
    spec = importlib.util.spec_from_file_location(f'_量_{p.stem}_{abs(hash(str(p)))}', p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def 錯們(m, pos):
    f = m.動詞原形 if pos == 'v' else m.幹
    out = []
    for w, c in 詞表().most_common():
        y = f(w)
        y = y[0] if isinstance(y, tuple) else y
        y = w if y is None else y
        g = 裁判(w, pos)
        if g is not None and y not in g:
            out.append((c, w, y, sorted(g)))
    return out

def 量(檔):
    m = 載(檔)
    print('詞數', len(詞表()), '｜', 檔)
    for pos, 名 in (('v', '動詞原形'), ('n', '名詞原形(幹)')):
        e = 錯們(m, pos)
        print(f'{名} 錯 {len(e)}（加權 {sum((x[0] for x in e))}）')
        for x in e[:30]:
            print('   ', *x)

def 差(甲, 乙, 抽=30):
    a, b = (載(甲), 載(乙))
    for pos, fa, fb in (('v', a.動詞原形, b.動詞原形), ('n', a.幹, b.幹)):
        行 = []
        for w, c in 詞表().most_common():
            x, y = (fa(w), fb(w))
            x = w if (x[0] if isinstance(x, tuple) else x) is None else x[0] if isinstance(x, tuple) else x
            y = w if (y[0] if isinstance(y, tuple) else y) is None else y[0] if isinstance(y, tuple) else y
            if x != y:
                g = 裁判(w, pos)
                if g is None:
                    continue
                行.append((c, w, x, y, '甲對' if x in g and y not in g else '乙對' if y in g and x not in g else '都對' if x in g else '都錯'))
        k = collections.Counter((r[-1] for r in 行))
        print(f'[{pos}] 不同 {len(行)}：{dict(k)}')
        random.seed(1219)
        for r in sorted(random.sample(行, min(抽, len(行))), key=lambda r: -r[0]):
            print('   ', *r)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['量']:
        量(a[a.index('--模組') + 1] if '--模組' in a else 模 / '詞形.py')
    elif a[:1] == ['差']:
        差(a[1], a[2], int(a[a.index('--抽') + 1]) if '--抽' in a else 30)
    else:
        print(__doc__)
