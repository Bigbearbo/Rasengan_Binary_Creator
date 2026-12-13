# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
import sys
import 概念詞
_nlp = None
_錢字 = {'money', 'dollar', 'cent', 'usd', 'buck'}
_不當名 = {'DATE', 'TIME', 'EVENT', 'MONEY', 'PERCENT', 'QUANTITY', 'CARDINAL', 'ORDINAL'}
_不當主 = {'i', 'you', 'he', 'she', 'we', 'they', 'it', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'christmas', 'january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december'}
_薄修飾 = {'many', 'much', 'more', 'fewer', 'less', 'extra', 'total', 'other', 'additional', 'another', 'same', 'different', 'remaining', 'remain', 'leftover'}
_錢動 = {'spend', 'earn', 'pay', 'save', 'make', 'cost', 'charge', 'owe', 'profit', 'receive', 'get', 'need'}

def 開():
    if '--不要問句規則' in sys.argv:
        return False
    if os.environ.get('問句規則') == '1':
        return True
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get('問句規則_開', 0)))
    except Exception:
        return False

def _模型():
    global _nlp
    if _nlp is None:
        import spacy
        _nlp = spacy.load('en_core_web_sm')
    return _nlp

def _名片語(t, d):
    字 = [t.text]
    for c in t.lefts:
        if c.dep_ in ('compound', 'nmod') and c.pos_ == 'PROPN':
            字.insert(0, c.text)
    s = ' '.join(字).lower()
    for c in t.conjuncts:
        if c.pos_ == 'PROPN' and c.i > t.i:
            s += ' and ' + ' '.join([x.text for x in c.lefts if x.dep_ == 'compound'] + [c.text]).lower()
    return s
_IE = {'cookie', 'movie', 'pie', 'brownie', 'zombie', 'smoothie', 'goalie', 'rookie', 'hoodie', 'selfie', 'veggie', 'birdie', 'genie', 'collie'}

def _原(t):
    w = t.lower_
    if w.endswith('ies') and w[:-1] in _IE:
        return w[:-1]
    return t.lemma_.lower()

def _是名(t):
    return t.pos_ == 'PROPN' and t.text[:1].isupper() and (t.ent_type_ not in _不當名) and (t.lower_ not in _不當主) and (not (t.dep_ == 'compound' and t.head.pos_ in ('NOUN', 'PROPN'))) and (not t.dep_ == 'conj') and (not (t.dep_ == 'pobj' and t.head.lower_ == 'of'))

def _物片語(h):
    前 = [_原(c) for c in h.lefts if c.dep_ in ('compound', 'amod') and c.lower_ not in _薄修飾 and (c.pos_ != 'NUM')]
    本 = _原(h)
    if h.lower_ in _錢字 or 本 in _錢字:
        return 'usd'
    of = next((c for c in h.rights if c.dep_ == 'prep' and c.lower_ == 'of'), None)
    if of is not None:
        p = next((c for c in of.children if c.dep_ == 'pobj'), None)
        if p is not None and p.pos_ in ('NOUN', 'PROPN') and (not any((c.dep_ == 'poss' for c in p.lefts))):
            後 = [_原(c) for c in p.lefts if c.dep_ == 'compound'] + [_原(p)]
            return ' '.join(前 + [本, 'of'] + 後)
    return ' '.join(前 + [本])
_條件詞 = '(?:if|unless|assuming|assume|provided|suppose|supposing|given that|in case)'

def _條件外(s):
    頭, 尾 = (0, len(s))
    m = re.match('\\s*' + _條件詞 + '\\b(?:[^,]|(?<=\\d),(?=\\d))*,(?!\\d)', s, re.I)
    if m:
        頭 = m.end()
    m = re.search(',?\\s+' + _條件詞 + '\\b', s[頭:], re.I)
    if m and m.start() > 0:
        尾 = 頭 + m.start()
    return (頭, 尾)
_剩 = {'left', 'remain', 'remains', 'remained', 'remaining', 'leftover'}

def _剩詞(t, h):
    if t.lower_ not in _剩:
        return False
    if t.dep_ in ('amod', 'acl', 'relcl', 'nmod', 'compound'):
        if h is None:
            return t.head.dep_ in ('nsubj', 'nsubjpass', 'attr', 'ROOT')
        return any((x.i == t.head.i for x in h.subtree))
    return True

def 讀(問句, 處所=False):
    s = str(問句 or '').strip()
    if not s:
        return None
    d = _模型()(s.replace('’', "'"))
    ws = [t for t in d]
    wh = next((t for t in ws if t.lower_ in ('many', 'much') and t.i > 0 and (ws[t.i - 1].lower_ == 'how')), None)
    物 = None
    主 = None
    h = None
    if wh is not None:
        h = wh.head if wh.dep_ == 'amod' else None
        if h is None:
            of = next((c for c in wh.rights if c.dep_ == 'prep' and c.lower_ == 'of'), None)
            if of is not None:
                h = next((c for c in of.children if c.dep_ == 'pobj'), None)
                if h is not None:
                    物 = _物片語(h)
                    p = next((c for c in h.lefts if c.dep_ == 'poss' and _是名(c)), None)
                    if p is not None:
                        主 = _名片語(p, d)
        elif h.pos_ in ('NOUN', 'PROPN'):
            物 = _物片語(h)
        if h is None and 物 is None and (wh.lower_ == 'much'):
            動 = wh.head if wh.dep_ == 'advmod' else None
            if 動 is not None and 動.lemma_.lower() in _錢動:
                物 = 'usd'
        if 物 is None and wh.lower_ == 'much' and (wh.dep_ == 'amod') and (wh.head.lower_ in _錢字):
            物 = 'usd'
    elif ws and ws[0].lower_ == 'what' and (len(ws) > 3):
        n = next((t for t in ws if t.dep_ in ('nsubj', 'attr') and t.pos_ == 'NOUN' and (not any((c.dep_ == 'det' and c.lower_ in ('what', 'which') for c in t.lefts)))), None)
        if n is not None:
            物 = _物片語(n)
            p = next((c for c in n.lefts if c.dep_ == 'poss' and _是名(c)), None)
            if p is not None:
                主 = _名片語(p, d)
    if 物 is None:
        return None
    起 = wh.i if wh is not None else 0
    if 主 is None:
        for t in ws[起:]:
            if _是名(t) and t.dep_ in ('nsubj', 'nsubjpass', 'poss', 'pobj', 'dobj', 'attr', 'appos', 'compound'):
                if t.dep_ == 'poss' and t.head.dep_ in ('amod',):
                    continue
                主 = _名片語(t, d)
                break
    if 主 is None and 處所:
        for t in ws[起:]:
            if t.pos_ == 'NOUN' and t is not h and (t.dep_ in ('nsubj', 'nsubjpass')) and any((c.dep_ == 'det' and c.lower_ in ('the', 'a', 'an') for c in t.lefts)):
                主 = _物片語(t).split(' of ')[0]
                break
        if 主 is None:
            for t in ws[起:]:
                if t.pos_ == 'NOUN' and t.dep_ == 'pobj' and (t.head.lower_ in ('in', 'on', 'at', 'inside', 'into')) and (t is not h):
                    主 = _物片語(t).split(' of ')[0]
                    break
    時 = '-'
    頭, 尾 = _條件外(s)
    低 = ' ' + re.sub("[^a-z' ]", ' ', s[頭:尾].lower()) + ' '
    ws = [t for t in ws if 頭 <= t.idx < 尾]
    起 = 0 if wh is None or wh.idx < 頭 or wh.idx >= 尾 else next((k for k, t in enumerate(ws) if t.i == wh.i), 0)
    if any((_剩詞(t, h) for t in ws[起:])):
        時 = 'left'
    elif re.search('\\b' + 概念詞.正規('起點·問句', 位置='問句規則.所求時') + '\\b', 低):
        時 = 'start'
    return (主 or '-', 物, 時)

def 補(主線讀, 問句, 處所=False):
    try:
        r = 讀(問句, 處所)
    except Exception:
        r = None
    if 主線讀 is None:
        return r
    if r is None:
        return 主線讀
    主, 物, 時 = (list(主線讀) + ['-', '-', '-'])[:3]
    if str(主 or '-') in ('-', '', '所求') and r[0] != '-':
        主 = r[0]
    if str(時 or '-') in ('-', '', 'now') and r[2] != '-':
        時 = r[2]
    return (主, 物, 時)

def 段():
    try:
        v = os.environ.get('問句規則段')
        if v:
            return int(v)
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return int(團隊參數.get('問句規則_段', 1))
    except Exception:
        return 1

def _切(內):
    out, d, cur = ([], 0, '')
    for ch in 內:
        if ch in '([':
            d += 1
        elif ch in ')]':
            d -= 1
        if ch == ',' and d == 0:
            out.append(cur.strip())
            cur = ''
        else:
            cur += ch
    out.append(cur.strip())
    return out

def 接(ask, 問句):
    if not 開():
        return ask
    try:
        r = 讀(問句)
    except Exception:
        return ask
    if r is None:
        return ask
    if ask is None:
        if re.search('\\bhow (?:many|much) (?:more|fewer|less|extra)\\b|\\bhow many times\\b', 問句.lower()):
            return ask
        if 段() >= 2:
            return f'have({r[0]}, {r[1]}, ?, {r[2]})'
        return ask
    m = re.match('(have|quantity)\\((.*)\\)$', ask.strip(), re.S)
    if not m:
        return ask
    a = _切(m.group(2))
    if m.group(1) == 'have' and len(a) >= 4 and (a[2] == '?'):
        主, 時 = (a[0], a[3])
        if 主 in ('-', '', '所求') and r[0] != '-':
            主 = r[0]
        if 時 in ('-', '', 'now') and r[2] != '-':
            時 = r[2]
        if (主, 時) == (a[0], a[3]):
            return ask
        return f"have({', '.join([主] + a[1:3] + [時] + a[4:])})"
    if m.group(1) == 'quantity' and len(a) >= 2 and (a[0] == '?') and (r[0] != '-'):
        return f'have({r[0]}, {a[1]}, ?, {r[2]})'
    return ask
