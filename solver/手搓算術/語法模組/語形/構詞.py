# -*- coding: utf-8 -*-
import json
import os
import re
import sys
from functools import lru_cache
from pathlib import Path
HERE = Path(__file__).resolve().parent
表檔 = HERE.parent / '知識庫' / '構詞表.json'
_庫 = []

def 開():
    if '--不要讀解_構詞表' in sys.argv:
        return False
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('構詞表')
    except Exception:
        v = os.environ.get('構詞表')
    return str(v) not in ('0', 'False', 'false')

def _載():
    if not _庫:
        try:
            d = json.loads(表檔.read_text(encoding='utf-8'))
        except Exception:
            d = {}
        d.setdefault('_meta', {'說明': '複數構詞查到的結果（語形\\構詞.py 寫入； 問工具存自己的資料庫）', '建立': 'Claude子代理-格式修復線第一任'})
        for k in ('複數', '單數', '來源'):
            d.setdefault(k, {})
        _庫.append(d)
    return _庫[0]

def _存(類, 鍵, 值, 來源):
    d = _載()
    if d[類].get(鍵) == 值:
        return
    d[類][鍵] = 值
    d['來源'][f'{類}:{鍵}'] = 來源
    if os.environ.get('構詞表_寫', '1') == '0':
        return
    try:
        tmp = 表檔.with_name(表檔.name + f'.{os.getpid()}.tmp')
        tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True), encoding='utf-8')
        os.replace(tmp, 表檔)
    except Exception:
        pass

@lru_cache(maxsize=1)
def _語形():
    名 = '語法模組_語形還原'
    L = sys.modules.get(名)
    if L is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location(名, str(HERE / '還原.py'))
        L = importlib.util.module_from_spec(spec)
        sys.modules[名] = L
        spec.loader.exec_module(L)
    t = L.表()
    反 = {}
    for 複, 單們 in t['名詞例外'].items():
        for 單 in 單們:
            反.setdefault(單, 複)
    return (L, t, 反)

def _wn單(w):
    try:
        from nltk.corpus import wordnet as wn
        r = wn.morphy(w, 'n')
    except Exception:
        return None
    return r

def 複數(w):
    w0 = w.lower()
    d = _載()
    if w0 in d['複數']:
        return d['複數'][w0]
    L, t, 反 = _語形()
    if re.search('(?:ch|sh|s|x)$', w0):
        return w0 + 'es'
    if w0 in 反:
        return 反[w0]
    if w0 in t['_同形']:
        return w0
    if re.search('[^aeiou]y$', w0):
        return w0[:-1] + 'ies'
    if w0.endswith('z'):
        return w0 + 'es'
    if re.search('(?:o|f|fe)$', w0):
        c = w0 + 'es' if w0.endswith('o') else re.sub('fe?$', 'ves', w0)
        try:
            from nltk.corpus import wordnet as wn
            有 = any((l.name().lower() == c for l in wn.lemmas(c)))
        except Exception:
            有 = False
        if 有:
            _存('複數', w0, c, 'WordNet')
            return c
        return w0 + 's'
    return w0 + 's'

def 單數(w):
    w0 = w.lower()
    L, t, 反 = _語形()
    try:
        c = next((c for c in L._候選(w0) if c[0] == 'n'), None)
    except Exception:
        c = None
    if c is not None:
        return c[1]
    d = _載()
    if w0 in d['單數']:
        return d['單數'][w0]
    if len(w0) < 4 or not w0.endswith('s') or w0.endswith('ss') or (w0 in t['_功能']):
        return None
    r = _wn單(w0)
    if r and r != w0:
        _存('單數', w0, r, 'WordNet')
        return r
    if w0.endswith(('us', 'is')):
        return None
    if re.search('[^aeiou]ies$', w0):
        g = w0[:-3] + 'y'
    elif re.search('(?:ches|shes|sses|xes|zes)$', w0):
        g = w0[:-2]
    else:
        g = w0[:-1]
    return g
