# -*- coding: utf-8 -*-
import json
import os
import re
import sys
from fractions import Fraction
import 英文樣板_A1三十五 as A35
import 英文樣板_A1四十 as A40
import 數詞 as _數詞表
正規, _數, _F, _同, _單數, _句, _K = (A35.正規, A35._數, A35._F, A35._同, A35._單數, A35._句, A35._K)
_KX = A35._KRX
_u, _比值, _物合, _人名 = (A40._u, A40._比值, A40._物合, A40._人名)
N = '(\\d+(?:\\.\\d+)?)'
_HERE = os.path.dirname(os.path.abspath(__file__))

def 開(x):
    return '--不要A1四十一樣板' not in sys.argv and f'--不要A1四十一{x}' not in sys.argv
_ok = A40._ok

def _屬(x, c):
    if _同(x, c):
        return True
    try:
        p = os.path.join(_HERE, '常識')
        if p not in sys.path:
            sys.path.insert(0, p)
        import 集合 as C
        for a in {x.lower(), _單數(x)}:
            for b in {c.lower(), _單數(c)}:
                if C.屬於(a, b).get('值') == 1:
                    return True
    except Exception:
        return False
    return False
_二分快 = None

def _二分組(名):
    global _二分快
    if _二分快 is None:
        try:
            d = json.load(open(os.path.join(_HERE, '知識庫', '二分屬性.json'), encoding='utf-8'))
            _二分快 = {x['名']: [list(v) for v in x['值']] for x in d['屬性']}
        except Exception:
            _二分快 = {}
    return _二分快.get(名)
_否RX = "(?i)\\b(?:don't|do not|didn't|did not|won't|will not|doesn't|does not|can't|cannot|couldn't|wouldn't|never)\\s+"

def _邊(片, 組名):
    g = _二分組(組名)
    if not g:
        return None
    t = ' ' + re.sub(_否RX, 'not ', 片.lower()) + ' '
    候 = sorted(((w, i) for i in (0, 1) for w in g[i]), key=lambda x: -len(x[0]))
    for w, i in 候:
        if re.search(f'(?<![a-z]){re.escape(w)}(?![a-z])', t):
            if i == 0 and re.search(f'\\bnot {re.escape(w)}\\b', t):
                continue
            return i
    return None
_合RX = '(?i)\\b(?:in total|total|together|altogether|combined|in all|both|the 2 [a-z]+)\\b'
_體 = '([A-Z][a-z]+(?: [A-Za-z][a-z]+){0,2}?)'

def 關係合計(q):
    if not 開('關係合計'):
        return None
    s = 正規(q)
    句 = _句(s)
    問 = 句[-1]
    if not re.search(_合RX, 問) or re.search('(?i)\\b(?:more|fewer|less|than|each|per|left|difference)\\b', 問):
        return None
    m = re.fullmatch(f'(?i)([A-Z][a-z]+) [a-z]+ {N} ([a-z]+) ([a-z]+ing [a-z ]+?) and ({_KX}) that (?:amount|much|many|long)(?: of time)? ([a-z]+ing [a-z ]+?)\\.', 句[0])
    if m and len(句) == 2:
        k = _K(m.group(5))
        if k is None or k <= 0:
            return None
        if len(_數(s)) != 1 + len(_數(m.group(5))):
            return None
        mq = re.match('(?i)how (?:much time|many ([a-z]+)|long) ', 問)
        if not mq or (mq.group(1) and (not _同(mq.group(1), m.group(3)))):
            return None
        if mq.group(0).lower().startswith('how much time') and (not A40._是時(m.group(3))):
            return None
        n = _F(m.group(2))
        v = n + k * n
        return _ok(v, [f'短句：{m.group(4)}＝{n} {m.group(3)}', f'短句：{m.group(6)}＝{k}×{n}＝{k * n}', f'所求：合計＝{v}'])
    m = re.match(f'{_體} (has|have|had|received|collected|got|caught|found|picked|sold|ate|made) (?:({_KX}) (?:the number of|as many) ([a-z]+) as|(\\d+) (more|fewer|less) ([a-z]+) than) (?:the )?([A-Z][a-z]+(?: [A-Z][a-z]+)*)(?=[.,]| [a-z])', 句[0])
    if not m:
        return None
    A, V = (m.group(1), m.group(2).lower())
    B = m.group(8)
    U = m.group(4) or m.group(7)
    if A.lower() == B.lower():
        return None
    mb = re.search(f'(?i)\\b(?:if )?{re.escape(B)} (has|have|had|received|collected|got|caught|found|picked|sold|ate|made) {N} ([a-z]+)\\b', s)
    if not mb or not _同(mb.group(3), U):
        return None
    動同 = lambda a, b: a == b or {a, b} <= {'has', 'have', 'had'}
    if not 動同(mb.group(1).lower(), V):
        return None
    import 英文樣板_A1四十五 as A45
    mq, _排, _ = A45.所求單位(問)
    if not mq or not _同(mq, U):
        return None
    if re.search('(?i)\\b(?:year|month|week|day|hour|minute|yesterday|today|tomorrow|morning|afternoon|evening|next|last|later)s?\\b', mb.group(0) + ' ' + 問):
        return None
    nB = _F(mb.group(2))
    if m.group(3):
        k = _K(m.group(3))
        if k is None or k <= 0:
            return None
        nA = k * nB
        用 = len(_數(m.group(3))) + 1
        關 = f'{A}＝{k}×{B}'
    else:
        d = _F(m.group(5))
        nA = nB + d if m.group(6).lower() == 'more' else nB - d
        用 = 2
        關 = f"{A}＝{B}{('＋' if m.group(6).lower() == 'more' else '－')}{d}"
    if re.search('(?i)\\bthe 2 [a-z]+\\b', 問):
        用 += 1
    if len(_數(s)) != 用 or nA < 0:
        return None
    v = nA + nB
    return _ok(v, [f'短句：{關}', f'短句：{B}＝{nB} {U}', f'短句：{A}＝{nA}', f'所求：合計＝{v}'])
_減動 = '(?i)\\b(?:gave|gives|give|sold|sells|sell|ate|eats|eat|lost|loses|lose|removed|removes|took|takes|used|uses|spent|spends|broke|died|left|ran away|escaped|donated|threw|eaten|minus|less|fewer|more|than|each|per|every|times|twice|half)\\b'

def 找零(q):
    if not 開('找零'):
        return None
    s = 正規(q)
    問 = _句(s)[-1]
    if not re.search('(?i)\\bhow much (?:change|money (?:will|would|does|did) (?:be )?(?:she|he|they) (?:have )?left|money will be left|money is left)\\b', 問):
        return None
    用 = 0
    錢 = Fraction(0)
    bills = list(re.finditer(f'(?i)\\b{N} \\${N} bills\\b', s))
    for b in bills:
        錢 += _F(b.group(1)) * _F(b.group(2))
        用 += 2
    mc = re.search(f'(?i)\\$({N[1:-1]}) in (?:loose )?(?:coins|change)\\b', s)
    if mc:
        錢 += _F(mc.group(1))
        用 += 1
    mh = re.search(f'(?i)\\b(?:has|had|have|with|gave (?:the cashier )?|pays? with) \\${N}(?! [a-z]+ bills)(?! in )', s)
    if mh and (not bills):
        錢 += _F(mh.group(1))
        用 += 1
    if 錢 == 0:
        return None
    價 = {}
    for m in re.finditer(f'(?i)\\b([a-z]+) (?:at|for) \\${N}(?: each| apiece)?', s):
        價[_單數(m.group(1))] = _F(m.group(2))
    買 = []
    mb = re.search(f'(?i)\\bbuys? ({N[1:-1]} [a-z]+(?:,? (?:and )?{N[1:-1]} [a-z]+)*)', s)
    if mb and 價:
        for n, x in re.findall(f'{N} ([a-z]+)', mb.group(1)):
            if _單數(x) not in 價:
                return None
            買.append((_F(n), 價[_單數(x)], x))
        用 += len(價) + len(買)
        if len(買) != len(價):
            return None
    else:
        mk = re.search(f'(?i)\\bbuys? an? ([a-z]+) that costs? \\${N}', s)
        if not mk or 價:
            return None
        買.append((Fraction(1), _F(mk.group(2)), mk.group(1)))
        用 += 1
    if len(_數(s.replace('$', ' '))) != 用:
        return None
    花 = sum((n * p for n, p, _ in 買))
    v = 錢 - 花
    if v < 0:
        return None
    __import__('事實旁路').吐表(q, 'A1四十一:找零', lambda: __import__('事實表句型').組成合計表('A1四十一 找零（樣板旁路）', [f'${b.group(2)} bill' for b in bills] + [x for _, _, x in 買], ['dollar'], [(n, len(bills) + i) for i, (n, _, _) in enumerate(買)], 已知=[(i, 0, _F(b.group(2))) for i, b in enumerate(bills)] + [(len(bills) + i, 0, p) for i, (_, p, _) in enumerate(買)], 剩=錢 - sum((_F(b.group(1)) * _F(b.group(2)) for b in bills)) or None, 每件需要=False, 原組=[(_F(b.group(1)), i) for i, b in enumerate(bills)]))
    return _ok(v, [f'短句：手上的錢＝{錢}', '短句：花＝' + '＋'.join((f'{n}×{p}' for n, p, _ in 買)) + f'＝{花}', f'所求：{錢}−{花}＝{v}'])

def 關係鏈合計(q):
    if not 開('關係鏈合計'):
        return None
    s = 正規(q)
    句 = _句(s)
    if len(句) != 2:
        return None
    m = re.fullmatch(f'(?i)(?:an?|the) [a-z]+ (?:produced|grew|harvested|has|had|made|sold|collected) {N} ([a-z]+), (.+)\\.', 句[0])
    if not m:
        return None
    值 = {_單數(m.group(2)): _F(m.group(1))}
    原 = {_單數(m.group(2)): m.group(2)}
    序 = [(_單數(m.group(2)), _F(m.group(1)))]
    前 = _單數(m.group(2))
    用 = 1
    for 片 in re.split(',? and |, ', m.group(3)):
        a = re.fullmatch(f'(?i){N} (more|fewer|less) ([a-z]+)(?: than (?:the )?([a-z]+))?', 片)
        b = re.fullmatch(f'(?i)({_KX}) as many ([a-z]+)(?: (?:as|than) (?:the )?([a-z]+))?', 片)
        if a:
            基 = _單數(a.group(4)) if a.group(4) else 前
            if 基 not in 值:
                return None
            v = 值[基] + (_F(a.group(1)) if a.group(2).lower() == 'more' else -_F(a.group(1)))
            x = _單數(a.group(3))
            原[x] = a.group(3)
            用 += 1
        elif b:
            基 = _單數(b.group(3)) if b.group(3) else 前
            k = _K(b.group(1))
            if 基 not in 值 or k is None:
                return None
            v = 值[基] * k
            x = _單數(b.group(2))
            原[x] = b.group(2)
            用 += len(_數(b.group(1)))
        else:
            return None
        if x in 值 or v < 0:
            return None
        值[x] = v
        序.append((x, v))
        前 = x
    mq = re.fullmatch('(?i)how many ([a-z]+) did the [a-z]+ (?:produce|grow|harvest|have|make|sell|collect)(?: in total| altogether)?\\?', 句[1])
    if not mq or not all((_屬(原[x], mq.group(1)) for x, _ in 序)):
        return None
    if len(_數(s)) != 用:
        return None
    t = sum((v for _, v in 序))
    return _ok(t, ['短句：' + '；'.join((f'{x}＝{v}' for x, v in 序)), f'所求：{mq.group(1)} Σ＝{t}'])

def 缺項補足(q):
    if not 開('缺項補足'):
        return None
    s = 正規(q)
    mt = re.search(f'(?i)\\bbuy a total of {N} (?:pieces of )?([a-z]+)\\b', s)
    if not mt:
        return None
    T, C = (_F(mt.group(1)), mt.group(2))
    句 = _句(s)
    問 = 句[-1]
    mq = re.fullmatch(f'(?i)how many ([a-z]+) (?:does|do|will) (?:he|she|they) (?:need|have) to (?:pick out|buy|get|choose|add|pick)(?: to have {N} (?:total )?(?:pieces of )?([a-z]+)(?: in total)?)?\\?', 問)
    if not mq:
        return None
    if mq.group(2) and (_F(mq.group(2)) != T or not _同(mq.group(3), C)):
        return None
    Z = mq.group(1)
    if not _屬(Z, C):
        return None
    已 = []
    for x in 句[1:-1]:
        mm = re.findall(f'(?i)\\b{N} ([a-z]+)\\b', x)
        if len(mm) != 1 or len(_數(x)) != 1:
            return None
        n, w = mm[0]
        if not _屬(w, C) or _同(w, Z):
            return None
        if re.search(_減動, x):
            return None
        已.append((_F(n), w))
    if not 已 or len(_數(s)) != 1 + len(已) + (1 if mq.group(2) else 0):
        return None
    v = T - sum((n for n, _ in 已))
    if v < 0:
        return None
    return _ok(v, [f'短句：目標 {T} {C}', '短句：已有 ' + '＋'.join((f'{n} {w}' for n, w in 已)), f'所求：{Z}＝{T}−{sum((n for n, _ in 已))}＝{v}'])
_分子詞 = {**_數詞表.一到(9)}
_分母詞 = {'half': 2, 'halves': 2, 'third': 3, 'thirds': 3, 'fourth': 4, 'fourths': 4, 'quarter': 4, 'quarters': 4, 'fifth': 5, 'fifths': 5, 'sixth': 6, 'sixths': 6, 'seventh': 7, 'sevenths': 7, 'eighth': 8, 'eighths': 8, 'ninth': 9, 'ninths': 9, 'tenth': 10, 'tenths': 10}

def _分(w):
    k = _K(w)
    if k is not None:
        return k
    m = re.fullmatch('(?i)([a-z]+)[- ]([a-z]+)', w.strip())
    if m and m.group(1).lower() in _分子詞 and (m.group(2).lower() in _分母詞):
        return Fraction(_分子詞[m.group(1).lower()], _分母詞[m.group(2).lower()])
    return None

def _清單表(C, 項們):
    import 事實旁路 as 旁
    行 = ['# 來源：A1四十一 清單合計（樣板旁路；組成與分堆 整體＋部分）', f'量 T1 = ? ; 整體 {C}']
    行 += [f'量 a{i} = {旁.字(_F(n))} ; {x}' for i, (n, x) in enumerate(項們, 1)]
    行 += [f"t0 加總(T1, {', '.join((f'a{i}' for i in range(1, len(項們) + 1)))})", '問 T1']
    return '\n'.join(行) + '\n'

def _百分比差表(X, N0, a, b, P):
    import 事實旁路 as 旁
    行 = ['# 來源：A1四十一 百分比差（樣板旁路；整體的比例部分）', f'量 T1 = {旁.字(N0)} ; 整體 {X}', f'量 a1 = ? ; {a}', f'量 b1 = ? ; {b}', f't0 比較(a1, T1, 數量, 倍 {旁.字(P[a])})', f't0 比較(b1, T1, 數量, 倍 {旁.字(P[b])})', '問 a1 - b1']
    return '\n'.join(行) + '\n'
族們 = (('關係合計', 關係合計),)
觸發詞 = {'清單合計': {'altogether', 'are there', 'do ', 'does the ', 'in total', 'they', 'we', 'were there', 'will there be', 'you'}}

def 試(q):
    if '--不要A1四十一樣板' in sys.argv:
        return None
    for 名, f in 族們:
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return (名, r)
    return None
if __name__ == '__main__':
    for x in sys.argv[1:]:
        if not x.startswith('--'):
            print(試(x))
