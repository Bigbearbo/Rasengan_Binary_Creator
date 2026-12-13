# -*- coding: utf-8 -*-
import json, re, copy, sys
from functools import lru_cache
from pathlib import Path
_庫檔 = Path(__file__).resolve().parent.parent / '知識庫' / '名詞類別_WordNet.json'
硬幣 = {'cent', 'penny', 'nickel', 'dime', 'quarter', 'coin'}
錢上位 = {'money.n.01', 'payment.n.01', 'financial_gain.n.01', 'cost.n.01', 'fund.n.01', 'assets.n.01', 'income.n.01', 'monetary_unit.n.01', 'sum.n.01'}

@lru_cache(maxsize=1)
def _庫():
    try:
        return json.loads(_庫檔.read_text(encoding='utf-8')).get('詞', {})
    except Exception:
        return {}

def _單(w):
    try:
        from 分層.詞形 import 單數
        return 單數(w)
    except Exception:
        return str(w).lower().rstrip('s')
不規則 = {'people': 'person', 'children': 'child', 'men': 'man', 'women': 'woman', 'feet': 'foot', 'teeth': 'tooth', 'mice': 'mouse'}

def 原形(u):
    ws = str(u).lower().split()
    if not ws:
        return ''
    ws[-1] = 不規則.get(ws[-1], _單(ws[-1]))
    return ' '.join(ws)

@lru_cache(maxsize=None)
def 錢字(u):
    s = str(u).strip().lower()
    if not s or s in ('usd', '$'):
        return bool(s)
    頭 = 原形(s).split()[-1]
    if 頭 in 硬幣 or any((w in 硬幣 for w in s.split())):
        return False
    r = _庫().get(頭) or _庫().get(s)
    if not r:
        return False
    if r.get('類別') == '錢':
        return True
    return bool(set(r.get('is_a', [])) & 錢上位)
_狹義 = {'pet', 'flower'}
_一般單位 = {'minute', 'hour', 'day', 'week', 'month', 'year', 'second', 'dollar', 'cent', 'time', 'mile', 'meter', 'foot', 'inch', 'pound', 'kilogram', 'gram', 'liter', 'cup', 'piece', 'point', 'page', 'unit', 'percent'}
_食物類 = {'food', 'meal', 'dish', 'fruit', 'vegetable', 'snack', 'dessert', 'meat', 'drink', 'beverage'}

def _有食物義(w):
    from 分層 import 詞網快照 as Q
    return Q.查('食物義', str(w), lambda: _有食物義現查(w))

def _有食物義現查(w):
    try:
        from nltk.corpus import wordnet as wn
        return any((s.lexname() == 'noun.food' for s in wn.synsets(str(w).replace(' ', '_'), pos='n')[:3]))
    except Exception:
        return False

@lru_cache(maxsize=None)
def 子集可(小, 大):
    from 分層 import 圈
    a, b = (原形(小), 原形(大))
    if not a or not b or a == b or (a.split()[-1] in _一般單位) or (b.split()[-1] in _一般單位):
        return None
    why = 圈.是子集(a, b)
    if not why:
        return None
    if b.split()[-1] in _狹義 and (not (why == '同字頭' or why.startswith('自己從卡上學的') or why == 'WordNet 上位詞')):
        return None
    if b.split()[-1] not in _食物類 and why != '同字頭' and _有食物義(a.split()[-1]):
        return None
    if why != '同字頭':
        try:
            if any((e == '代稱' for _, e, _ in 圈.連(a, b) or [])):
                return None
        except Exception:
            return None
    if why == 'WordNet 上位詞' and (not _第一義在(a, b)):
        return None
    if '·' in a:
        return None
    if re.search('(?<!\\bout) of ', f' {a} '):
        return None
    if a.split()[0] in _狀態字:
        return None
    return why
_狀態字 = {'spent', 'kept', 'new', 'old', 'additional', 'extra', 'remaining', 'left', 'leftover', 'filled', 'free', 'each', 'both', 'whole', 'total', 'other', 'start', 'starting', 'final', 'original', 'rest', 'more', 'fewer', 'used', 'sold', 'bought'}
子集齊 = '--不要A2子集齊' not in sys.argv

def _漏子集(parsed, u, 同):
    from 分層 import 圈
    b = 原形(u)
    out = []
    for v in _提到的東西(parsed):
        a = 原形(v)
        if not a or a == b or v in 同 or ('·' in a) or (a.split()[-1] in _一般單位) or (a.split()[0] in _狀態字):
            continue
        try:
            if 圈.是子集(a, b):
                out.append(v)
        except Exception:
            continue
    return out

def _提到的東西(parsed):
    out = set()

    def 走(p):
        if isinstance(p, dict):
            a = p.get('參數', [])
            if p.get('概念') in ('擁有', '速率') and len(a) > 1 and isinstance(a[1], str):
                out.add(a[1].split('｜')[0].strip())
            for y in a:
                走(y)
    for p in parsed:
        if p.get('概念') != '問題':
            走(p)
    return out

def _尾含(x, y):
    a, b = (原形(x).replace('-', ' '), 原形(y).replace('-', ' '))
    return a != b and a.endswith(' ' + b)

def _第一義在(a, b):
    from 分層 import 詞網快照 as Q
    return Q.查('第一義在', Q.鍵(a, b), lambda: _第一義在現查(a, b))

def _第一義在現查(a, b):
    try:
        from nltk.corpus import wordnet as wn
        s = wn.synsets(a.replace(' ', '_'), pos='n') or wn.synsets(a.split()[-1], pos='n')
        if not s:
            return False
        目 = {b, {'people': 'person'}.get(b, b)}
        return any((目 & {l.lower().replace('_', ' ') for l in x.lemma_names()} for x in s[0].closure(lambda y: y.hypernyms())))
    except Exception:
        return False

def _單位們(parsed):
    from 分層 import 量綱鏈 as L, 拆所求 as S
    品名 = S.品名們(parsed)
    分子 = set()
    全 = set()
    主分子 = {}
    for p in parsed:
        if p.get('概念') in ('擁有', '速率', '單價'):
            d, 標 = L._綱(p, 品名)
            for u, e in d.items():
                全.add(u)
                if e > 0:
                    分子.add(u)
                    for t in 標:
                        主分子.setdefault(t, set()).add(u)
    return (品名, 全, 分子, 主分子)

def 對齊(parsed):
    from 分層 import 量綱鏈 as L
    asks = [p for p in parsed if p.get('概念') == '問題']
    if len(asks) != 1 or not isinstance(asks[0]['參數'][0], dict):
        return (parsed, None)
    q = asks[0]['參數'][0]
    a = q.get('參數', [])
    if q.get('概念') not in ('擁有', '速率') or len(a) < 2 or (not isinstance(a[1], str)):
        return (parsed, None)
    u = a[1].split('｜')[0].strip()
    品名, 全, 分子, 主分子 = _單位們(parsed)
    目d, 標 = L._綱(q, 品名)
    if not 目d or all((x in 全 for x in 目d)):
        return (parsed, None)
    新 = None
    法 = None
    if 錢字(u) and 'usd' in 全:
        新, 法 = ('dollar', '錢')
    if 新 is None:
        同 = [v for v in 分子 if v != 'usd' and 原形(v) == 原形(u)]
        if len(同) == 1:
            新, 法 = (同[0], '單複數')
    if 新 is None:
        同 = sorted((v for v in 分子 if v != 'usd' and 子集可(v, u)))
        if len(同) == 1 and 子集齊 and _漏子集(parsed, u, 同):
            return (parsed, None)
        if len(同) == 1:
            新, 法 = (同[0], f'子集：{同[0]} ⊂ {u}（{子集可(同[0], u)}）')
        elif len(同) >= 2 and q.get('概念') == '擁有' and (not any((子集可(x, y) or _尾含(x, y) for x in 同 for y in 同 if x != y))) and ({原形(v) for v in _提到的東西(parsed) if 子集可(v, u)} <= {原形(v) for v in 同}):
            from 分層 import 方言 as _方
            if _方._集合時點對齊 and len(a) > 3 and (str(a[3]).strip().lower() in _方._集起標):
                for v in 同:
                    標們 = [str(p['參數'][3]).strip().lower() for p in parsed if p.get('概念') == '擁有' and len(p.get('參數', [])) > 3 and isinstance(p['參數'][1], str) and (p['參數'][1].split('｜')[0].strip() == v) and isinstance(p['參數'][3], str)]
                    if 標們 and all((t in _方._集末標 for t in 標們)):
                        return (parsed, None)
            out = copy.deepcopy(parsed)
            for p in out:
                if p.get('概念') == '問題':
                    原q = p['參數'][0]
                    p['參數'] = [{'概念': '加', '參數': [dict(copy.deepcopy(原q), 參數=[原q['參數'][0], v] + 原q['參數'][2:]) for v in 同]}]
            return (out, f"所求 {u} ＝ {'＋'.join(同)}（子集相加：" + '；'.join((f'{v}：{子集可(v, u)}' for v in 同)) + '）')
    if 新 is None:
        return (parsed, None)
    out = copy.deepcopy(parsed)
    for p in out:
        if p.get('概念') == '問題':
            p['參數'][0]['參數'][1] = 新
    return (out, f'所求單位 {u} → {新}（{法}）')
