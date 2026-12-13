# -*- coding: utf-8 -*-
import hashlib
import json
import os
import re
import sys
from functools import lru_cache
from pathlib import Path
_HERE = Path(__file__).resolve().parent
帳檔 = _HERE / '分層' / '格式修復帳.jsonl'
_保留 = {'AM', 'PM', 'US', 'USA', 'UK', 'TV', 'CD', 'DVD', 'ID', 'OK', 'PE', 'IQ', 'GPA', 'MPH', 'KM', 'KG', 'CM', 'MM', 'ML', 'GB', 'MB', 'KB', 'TB', 'LB', 'LBS', 'OZ', 'FT', 'HP', 'PC', 'IT'}
_黏單位 = ('cm', 'mm', 'km', 'kg', 'mg', 'ml', 'lbs', 'lb', 'oz', 'ft', 'mph', 'kmh', 'gb', 'mb', 'kb')

def 開():
    if '--不要讀解_格式修復' in sys.argv:
        return False
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('格式修復')
    except Exception:
        v = os.environ.get('格式修復')
    return str(v) not in ('0', 'False', 'false')

@lru_cache(maxsize=1)
def _功能詞():
    try:
        d = json.loads((_HERE / '語形' / '語形表.json').read_text(encoding='utf-8'))
        return frozenset(d.get('功能詞', ())) - {'us'}
    except Exception:
        return frozenset(('to', 'from', 'in', 'on', 'at', 'of', 'and', 'or', 'not', 'each', 'the', 'a', 'an', 'per', 'all', 'only'))

@lru_cache(maxsize=4096)
def _一般詞(W):
    w = W.lower()
    if W in _保留:
        return False
    if w in _功能詞():
        return True
    try:
        from nltk.corpus import wordnet as wn
        名們 = {l.name() for s in wn.synsets(w) for l in s.lemmas()}
    except Exception:
        return False
    if W in 名們:
        return False
    return w in 名們

def _大寫(q, 修們):

    def 換(m):
        W = m.group(0)
        if not _一般詞(W):
            return W
        w = W.lower()
        前 = q[:m.start()].rstrip()
        if not 前 or 前[-1] in '.!?':
            w = w[0].upper() + w[1:]
        修們.append((*_境(q, m, w), '大寫轉小寫'))
        return w
    return re.sub("(?<![A-Za-z.'’-])[A-Z]{2,}(?![A-Za-z.'’-])", 換, q)

def _境(q, m, 後):
    a, b = (q[max(0, m.start() - 10):m.start()], q[m.end():m.end() + 10])
    return (a + m.group(0) + b, a + 後 + b)

def _換(q, pat, 新, 種類, 修們, flags=0):

    def f(m):
        後 = m.expand(新)
        if 後 != m.group(0):
            修們.append((*_境(q, m, 後), 種類))
        return 後
    return re.sub(pat, f, q, flags=flags)

def 修(q):
    if not isinstance(q, str) or not q:
        return (q, [])
    修們 = []
    s = q
    s = _換(s, '(?<=\\S)[ \\t]{2,}(?=\\S)', ' ', '連續空格', 修們)
    s = _換(s, '(?<=[A-Za-z0-9%)])[ \\t]+([,;!?]|\\.(?!\\d))(?=\\s|$)', '\\1', '標點前空格', 修們)
    s = _換(s, '(?<=[a-z]{2})([.!?])(?=[A-Z][a-z])', '\\1 ', '標點後缺空格', 修們)
    s = _換(s, '(?<=[a-z]),(?=[A-Za-z])', ', ', '標點後缺空格', 修們)
    s = _換(s, '(?<=[a-z])\\$ ?(?=\\d)', ' $', '錢號空格', 修們)
    s = _換(s, '(?<![\\w$])\\$ +(?=\\d)', '$', '錢號空格', 修們)
    s = _換(s, '\\b(\\d+(?:\\.\\d+)?)(' + '|'.join(_黏單位) + ')\\b', '\\1 \\2', '數字單位黏連', 修們, flags=re.I)
    s = _換(s, "\\b(more|fewer|less|longer|shorter|older|younger|taller|heavier|lighter|bigger|smaller|greater|cheaper|faster|slower)((?: [a-z]+){0,2}) that (?=[A-Z][a-z]+(?:'s)?\\s*[.?,!])", '\\1\\2 than ', '比較 that→than', 修們)
    s = _大寫(s, 修們)
    return (s, 修們)

def 雜湊(q):
    return hashlib.sha1(q.encode('utf-8')).hexdigest()[:12]

def 通報行(修們):
    return [f'修復：{a}→{b}（{k}）' for a, b, k in 修們]

def 記帳(q, 修們, 讀通, 答):
    if os.environ.get('格式修復帳', '1') == '0':
        return
    try:
        h = 雜湊(q)
        __import__('鎖追加_入口').追加(帳檔, [json.dumps({'題文雜湊': h, '原片段': a, '修後': b, '種類': k, '讀不讀得通': bool(讀通), '答案': None if 答 is None else str(答)}, ensure_ascii=False) for a, b, k in 修們])
    except Exception:
        pass
