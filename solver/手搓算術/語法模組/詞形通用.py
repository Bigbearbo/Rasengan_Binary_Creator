# -*- coding: utf-8 -*-
import os
import re
import sys
from functools import lru_cache
from pathlib import Path
_模 = Path(os.environ.get('語法模組') or Path(__file__).resolve().parent)
for _p in (str(_模), str(_模 / '語形')):
    if _p not in sys.path:
        sys.path.append(_p)
import 還原 as _H
try:
    import 詞性補判 as _補
except Exception:
    _補 = None

def 讀句(q):
    r = _H.還原(q)
    return _補.補判(r) if _補 and os.environ.get('詞性補判', '1') not in ('0', 'false', 'False') else r
_母 = 'aeiou'

@lru_cache(maxsize=1)
def _反表():
    t = _H.表()
    動, 名 = ({}, {})
    兩 = {}
    for 形字, L in t['動詞例外'].items():
        for a in L:
            if a['形'] == '過去或過去分詞':
                兩.setdefault(a['原形'], []).append(形字)
            else:
                動.setdefault((a['原形'], a['形']), 形字)
    for l, fs in 兩.items():
        分 = [f for f in fs if re.search('(?:n|ne|en)$', f)]
        過 = [f for f in fs if f not in 分]
        動.setdefault((l, '過去'), (過 or fs)[0])
        動.setdefault((l, '過去分詞'), (分 or 過 or fs)[0])
    動.update({('be', '過去'): 'was', ('be', '過去分詞'): 'been', ('be', '現在三單'): 'is', ('be', '進行'): 'being', ('have', '過去'): 'had', ('have', '過去分詞'): 'had', ('do', '過去'): 'did', ('do', '過去分詞'): 'done', ('go', '現在三單'): 'goes', ('do', '現在三單'): 'does', ('run', '過去分詞'): 'run', ('come', '過去分詞'): 'come', ('become', '過去分詞'): 'become', ('overcome', '過去分詞'): 'overcome'})
    for 複, L in t['名詞例外'].items():
        for l in L:
            名.setdefault(l, 複)
    return (動, 名)

def _疊(l):
    return len(l) >= 3 and l[-1] not in _母 + 'wxy' and (l[-2] in _母) and (l[-3] not in _母) and (sum((c in _母 for c in l)) == 1)

def 生(原形, 詞性, 形):
    l = 原形.lower()
    動, 名 = _反表()
    t = _H.表()
    if 詞性 == 'n':
        if 形 in (None, '單', '單複同形') or l in t['_同形']:
            return l
        if l in 名:
            return 名[l]
        if re.search('(?:s|x|z|ch|sh)$', l):
            return l + 'es'
        if l.endswith('y') and len(l) > 1 and (l[-2] not in _母):
            return l[:-1] + 'ies'
        return l + 's'
    if 形 in (None, '原形'):
        return l
    if 形 in ('過去或原形', '過去或過去分詞'):
        形 = '過去'
    if 形 == '現在三單':
        if (l, 形) in 動:
            return 動[l, 形]
        if l == 'have':
            return 'has'
        if re.search('(?:s|x|z|ch|sh|o)$', l):
            return l + 'es'
        if l.endswith('y') and l[-2:-1] not in _母:
            return l[:-1] + 'ies'
        return l + 's'
    if (l, 形) in 動:
        return 動[l, 形]
    if 形 == '過去分詞' and (l, '過去') in 動:
        return 動[l, '過去']
    if l in t['_同過'] and 形 in ('過去', '過去分詞'):
        return l
    if 形 == '進行':
        if l.endswith('ie'):
            return l[:-2] + 'ying'
        if l.endswith('e') and (not l.endswith(('ee', 'ye', 'oe'))):
            return l[:-1] + 'ing'
        return (l + l[-1] if _疊(l) else l) + 'ing'
    if l.endswith('e'):
        return l + 'd'
    if l.endswith('y') and l[-2:-1] not in _母:
        return l[:-1] + 'ied'
    return (l + l[-1] if _疊(l) else l) + 'ed'
_生字形 = {'原': '原形', '三': '現在三單', '過': '過去', '分': '過去分詞', '進': '進行'}

@lru_cache(maxsize=1)
def _庫():
    if os.environ.get('詞形庫', '1') in ('0', 'false', 'False'):
        return None
    try:
        import json
        return json.load(open(_模 / '知識庫' / '詞形庫.json', encoding='utf-8'))
    except Exception:
        return None

def 庫濾掉(w, 詞性):
    庫 = _庫()
    return (庫 or {}).get('濾掉', {}).get(f'{w.lower()}|{詞性}')

def 名詞原形(w):
    庫 = _庫()
    if not 庫:
        return None
    return next((l for p, l, f in 庫.get('反查', {}).get(w.lower(), []) if p == 'n'), None)

def 讀法們(w):
    c = _讀法們舊(w)
    庫 = _庫()
    if not 庫:
        return c
    k = w.lower()
    前 = [tuple(x) for x in 庫.get('反查', {}).get(k, [])]
    out = 前 + [x for x in c if x not in 前]
    out = [x for x in out if f'{k}|{x[0]}' not in 庫.get('濾掉', {})]
    return out or c

def _讀法們舊(w):
    c = [(p, l, f) for p, l, f, _ in _H._候選(w.lower())]
    if c or not re.fullmatch('[a-z]+', w.lower()):
        return c
    import 詞形正規
    x = 詞形正規.動詞原形(w.lower())
    return [('v', x[0], _生字形.get(x[1], '原形'))] if x else []

def _句中(題文, 詞):
    for r in 讀句(題文 or ''):
        if r['原字'].lower() == 詞.lower() and r['詞性'] in ('v', 'n'):
            return (r['詞性'], r['原形'])
    return None

def 規則化(左, 右, 題文=None, id=None):
    a, b = (左.strip().split(), 右.strip().split())
    if not a or not b:
        return (None, '空的')
    中 = _句中(題文, a[0]) if 題文 else None
    if 中 and 庫濾掉(a[0], 中[0]):
        中 = None
    左讀 = 讀法們(a[0])
    右讀 = 讀法們(b[0])
    for 詞性 in ([中[0]] if 中 else []) + ['v', 'n']:
        L = [x for x in 左讀 if x[0] == 詞性]
        R = [x for x in 右讀 if x[0] == 詞性]
        if 中 and 詞性 == 中[0]:
            L = [x for x in L if x[1] == 中[1]] or L
        if L and R:
            return ({'id': id, '詞性': 詞性, '左': L[0][1], '左尾': a[1:], '右': R[0][1], '右尾': b[1:], '原左': 左, '原右': 右}, f'{詞性}：{L[0][1]} → {R[0][1]}（教的是 {a[0]}／{b[0]}）')
    return (None, f'左右沒有共同的詞性（{a[0]}：{sorted({x[0] for x in 左讀})}；{b[0]}：{sorted({x[0] for x in 右讀})}）')

def 位置們(q, 規則們):
    recs = 讀句(q)
    pos, 位 = (0, [])
    for r in recs:
        i = q.find(r['原字'], pos)
        if i < 0:
            return ([], [])
        位.append((i, i + len(r['原字'])))
        pos = i + len(r['原字'])
    換, 用 = ([], [])
    _代 = {'i', 'you', 'we', 'they', 'he', 'she', 'it'}
    _限 = {'the', 'a', 'an', 'his', 'her', 'their', 'its', 'my', 'your', 'our', 'some', 'all', 'each', 'every', 'this', 'that', 'these', 'those'}

    def 低(i):
        return recs[i]['原字'].lower() if 0 <= i < len(recs) else ''

    def 句首(i):
        return i == 0 or (recs[i - 1]['詞性'] == '符號' and recs[i - 1]['原字'] in '.?!')

    def 看(k, d):
        r = recs[k]
        前, 後 = (recs[k - 1] if k else None, recs[k + 1] if k + 1 < len(recs) else None)
        if d['詞性'] == 'v':
            if r['詞性'] == 'v' and r['原形'] == d['左']:
                if 前 is not None and 前['詞性'] == 'n' and (r['形'] in ('過去', '過去分詞', '過去或過去分詞')) and (後 is None or 後['詞性'] == '符號') and any((x['詞性'] in ('助', 'v') for x in recs[max(0, k - 6):k - 1])):
                    return None
                if 前 is not None and 句首(k - 1) and (前['詞性'] == 'n') and any((p == 'v' and _f in ('原形', '過去或原形') for p, _l, _f in 讀法們(前['原字']))) and (低(k - 2) not in _限):
                    return None
                return r['形']
            if r['詞性'] == '其他' and r['原字'][:1].islower():
                x = next((f for p, l, f in 讀法們(r['原字']) if p == 'v' and l == d['左']), None)
                if x:
                    return x
            if r['詞性'] == 'n' and r['原字'].lower() == d['左'] and (前 is not None) and (後 is not None) and (前['原字'].lower() in _代 or (前['詞性'] == 'n' and 前['原字'].lower() != 前['原形'])) and (後['詞性'] == '數' or 後['原字'].lower() in _限 or 後['原字'][:1] == '$'):
                return '原形'
            return None
        if r['詞性'] == 'n' and r['原形'] == d['左']:
            if 前 is not None and 前['詞性'] == '助' and (前['原形'] == 'be') and (r['原字'].lower() == r['原形']):
                return None
            return '複' if r.get('數') == '複' or r['原字'].lower() != r['原形'] else '單'
        return None
    for k, r in enumerate(recs):
        if r['詞性'] not in ('v', 'n', '其他'):
            continue
        for d in 規則們:
            形 = 看(k, d)
            if 形 is None:
                continue
            尾 = d['左尾']
            if 尾 and [x['原字'].lower() for x in recs[k + 1:k + 1 + len(尾)]] != [x.lower() for x in 尾]:
                continue
            新 = ' '.join([生(d['右'], d['詞性'], 形)] + d['右尾'])
            if r['原字'][:1].isupper():
                新 = 新[:1].upper() + 新[1:]
            終 = 位[k + len(尾)][1] if 尾 else 位[k][1]
            換.append((位[k][0], 終, 新, d))
            用.append(f"{d['原左']}→{d['原右']}（{d['詞性']} {d['左']}→{d['右']}，形 {形}）")
            break
    return (換, 用)

def 套(q, 規則們):
    換, 用 = 位置們(q, 規則們)
    for a, b, 新, _d in sorted(換, key=lambda x: -x[0]):
        q = q[:a] + 新 + q[b:]
    return (q, 用)

def 右候選(右):
    b = 右.strip().split()
    out = [右.strip().lower()]
    for _p, l, _f in 讀法們(b[0]) if b else []:
        c = ' '.join([l] + b[1:])
        if c not in out:
            out.append(c)
    return out
_施事尾 = re.compile('(?:er|or|ist|ee|ant)$')
_衍生種 = (('lose', 'loss'), ('give', 'gift'), ('sell', 'sale'), ('choose', 'choice'), ('weigh', 'weight'), ('fly', 'flight'), ('lend', 'loan'), ('spend', 'expense'), ('buy', 'purchase'), ('eat', 'meal'), ('grow', 'growth'), ('pay', 'payment'), ('earn', 'earnings'), ('save', 'savings'), ('win', 'winnings'), ('think', 'thought'), ('sing', 'song'), ('live', 'life'), ('die', 'death'), ('know', 'knowledge'))

def _次(wn, w, p):
    return sum((l.count() for s in wn.synsets(w, p) for l in s.lemmas() if l.name().lower() == w))

def 轉詞性(原形, 從, 到, 上限=3, 嚴=False):
    try:
        from nltk.corpus import wordnet as wn
    except Exception:
        return []
    名 = 原形.lower().replace(' ', '_')
    分 = {}
    if wn.synsets(名, 到):
        c = _次(wn, 名, 到)
        if c >= 3 if 嚴 else c > 0 or (到 == 'n' and 從 == 'v'):
            分[名] = 1000 + c
    for a, b in _衍生種:
        x, y = (a, b) if 從 == 'v' else (b, a)
        if 名 == x and {從, 到} == {'v', 'n'}:
            分[y] = 900
    for s in wn.synsets(名, 從):
        for l in s.lemmas():
            if l.name().lower() != 名:
                continue
            for r in l.derivationally_related_forms():
                if r.synset().pos() != 到:
                    continue
                w = r.name().lower()
                if '_' in w or w == 名:
                    continue
                罰 = 200 if 到 == 'n' and _施事尾.search(w) or w.endswith('ing') else 0
                if 嚴 and 罰:
                    continue
                分[w] = max(分.get(w, -999), r.count() + 50 - 罰 + (20 if w[:3] == 名[:3] else 0))
    if 嚴:
        種 = {y for a, b in _衍生種 for y in (a, b)}
        庫詞 = (_庫() or {}).get('詞') or {}
        分 = {w: v for w, v in 分.items() if w == 名 or w in 種 or _次(wn, w, 到) >= 1 or (庫詞.get(w, {}).get(到, {}).get('見', 0) >= 2)}
    return [w for w, _ in sorted(分.items(), key=lambda x: -x[1])][:上限]

def 轉規則(d, 到, 上限=2):
    if d['詞性'] == 到 or d['左尾'] or d['右尾']:
        return []
    嚴 = os.environ.get('轉詞性嚴', '1') not in ('0', 'false', 'False')
    Ls = 轉詞性(d['左'], d['詞性'], 到, 1)
    Rs = 轉詞性(d['右'], d['詞性'], 到, 上限, 嚴=嚴)
    return [dict(d, 詞性=到, 左=Ls[0], 右=r, 轉自=d['詞性']) for r in Rs] if Ls and Rs else []
if __name__ == '__main__':
    d, 說 = 規則化(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    print(d, 說)
    for s in sys.argv[3:]:
        print(套(s, [d]))
