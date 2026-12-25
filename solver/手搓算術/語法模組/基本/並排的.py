# -*- coding: utf-8 -*-
from __future__ import annotations

def _能當東西(字: str) -> bool:
    from 基本.查 import 字的用處
    from 詞網帳 import wn
    if '回來' in 字的用處(字):
        return False
    return bool(wn.synsets(字.lower(), 'n')) or not any((wn.synsets(字.lower(), 類) for 類 in 'var'))

def _平常不是東西(字: str) -> bool:
    from 詞網帳 import wn
    return not any((l.count() for x in wn.synsets(字.lower(), 'n') for l in x.lemmas() if l.name().lower() == 字.lower()))

def _原形(字: str) -> str:
    import 詞形
    return 詞形.動詞原形(字.lower()) or ''

def _能當樣子(字: str) -> bool:
    from 詞網帳 import wn
    return bool(wn.synsets(字.lower(), 'a'))

def _有數(t) -> bool:
    return any((c.dep_ == 'nummod' for c in t.children))

def _一頭(t):
    while t.dep_ == 'conj':
        t = t.head
    return t

def _同類(文) -> tuple:
    改, 性 = ({}, {})
    for t in 文:
        物, 前 = (t.head, 文[t.i - 1] if t.i else None)
        緊 = 前 is not None and (前.dep_ == 'cc' or 前.text == ',')
        光 = not any((c.dep_ not in ('punct', 'cc', 'conj') for c in t.children))
        原樣 = t.pos_ == 'VERB' and t.tag_ == 'VB' and (t.text.lower() == t.lemma_) and (not any((c.dep_ in ('aux', 'nsubj', 'dobj', 'advmod', 'neg') for c in t.children)))
        前動 = next((x for x in reversed(文[:t.i]) if x.pos_ == 'VERB' and x.tag_ in ('VBD', 'VBZ', 'VBN')), None)
        if t.dep_ == 'conj' and 緊 and (物.pos_ in ('NOUN', 'PROPN')) and (物.i < t.i) and (t.pos_ in ('ADJ', 'INTJ', 'ADV') and 光 or 原樣) and _能當東西(t.text) or (t.dep_ == 'conj' and t.pos_ == 'PROPN' and t.text.islower() and (物.pos_ == 'NOUN')):
            性[t.i] = ('NOUN', 'NN', t.text.lower())
            改 |= {c.i: (前動.i, 'prep') for c in t.children if c.dep_ == 'prep' and 原樣 and (前動 is not None)}
        if t.dep_ == 'conj' and 緊 and 原樣 and (物.pos_ == 'VERB') and (物.tag_ in ('VBD', 'VBZ')) and _能當東西(t.text) and (受 := [x for x in 文[物.i:t.i] if x.pos_ == 'NOUN' and _一頭(x).dep_ == 'dobj' and (_一頭(x).head == 物)]):
            改[t.i], 性[t.i] = ((受[-1].i, 'conj'), ('NOUN', 'NN', t.text.lower()))
            改 |= {c.i: (受[-1].i, 'cc') for c in 物.children if c.dep_ == 'cc' and c.i == t.i - 1} | {c.i: (物.i, 'prep') for c in t.children if c.dep_ == 'prep'}
        if t.dep_ == 'conj' and t.pos_ == 'VERB' and (物.pos_ in ('VERB', 'AUX')) and (物.tag_ == 'VBD') and (t.tag_ == 'VB' and _原形(t.text) not in ('', t.text.lower()) or t.tag_ == 'VBN') and (not any((c.dep_ in ('aux', 'auxpass') for h in (t, 物) for c in h.children))):
            性[t.i] = ('VERB', 'VBD', _原形(t.text) or t.lemma_)
        if t.dep_ == 'conj' and t.pos_ in ('NOUN', 'PROPN') and t.text.islower() and (物.pos_ == 'VERB') and 緊 and 光 and (物.tag_ == 'VB' and _原形(t.text) == t.text or (物.tag_ == 'VBD' and _原形(t.text) not in ('', t.text))):
            性[t.i] = ('VERB', 物.tag_, _原形(t.text))
        if t.dep_ == 'conj' and t.pos_ == 'ADV' and (物.pos_ == 'ADJ') and (_一頭(物).dep_ == 'acomp') and 緊 and 光 and _能當樣子(t.text):
            性[t.i] = ('ADJ', 'JJ', t.text.lower())
        if t.dep_ == 'amod' and t.pos_ == 物.pos_ == 'ADJ' and (物.dep_ == 'acomp') and (t.i + 1 < len(文)) and (文[t.i + 1].text == ',') and (物.i > t.i):
            改[t.i], 改[物.i] = ((物.head.i, 'acomp'), (t.i, 'conj'))
        if t.dep_ == 'conj' and t.pos_ == 'NOUN' and (物.pos_ == 'ADJ') and (_一頭(物).dep_ == 'acomp') and 緊 and 光 and _能當樣子(t.text):
            性[t.i] = ('ADJ', 'JJ', t.text.lower())
        動 = next((x for x in 文[:t.i] if x.pos_ == 'VERB' and x.text == t.text), None) if t.pos_ == 'NOUN' or (t.pos_ == 'VERB' and (not any((c.dep_ == 'aux' or (c.dep_ == 'nsubj' and (not _有數(c))) for c in t.children)))) else None
        接 = next((c for c in reversed(文[動.i:t.i]) if c.dep_ == 'cc'), None) if 動 is not None else None
        if 接 is not None and 前.i > 接.i and (前.pos_ in ('NOUN', 'PROPN')) and (t.i + 1 < len(文)) and (文[t.i + 1].pos_ in ('NUM', 'SYM')) and (_原形(t.text) == 動.lemma_) and ((幾 := next((x for x in 文[t.i + 1:] if x.pos_ == 'NOUN' and _有數(x)), None)) is not None):
            改[t.i], 性[t.i] = ((動.i, 'conj'), ('VERB', 動.tag_, 動.lemma_))
            改[前.i], 改[幾.i], 改[接.i] = ((t.i, 'nsubj'), (t.i, 'dobj'), (動.i, 'cc'))
            改 |= {c.i: (前.i, c.dep_) for c in t.children if 接.i < c.i < 前.i}
            改 |= {c.i: (動.i, 'dobj') for c in t.children if c.dep_ == 'nsubj' and c.i < 接.i}
        if t.dep_ == 'amod' and t.tag_ in ('VBN', 'VBD') and (物.dep_ == 'ROOT') and (物.pos_ == 'NOUN') and (t.i < 物.i) and ((誰 := next((c for c in t.children if c.i == 0 and c.pos_ == 'PROPN' and (c.dep_ in ('npadvmod', 'nsubj', 'compound', 'nmod'))), None)) is not None) and _原形(t.text):
            改[t.i], 改[物.i], 改[誰.i], 性[t.i] = ((t.i, 'ROOT'), (t.i, 'dobj'), (t.i, 'nsubj'), ('VERB', 'VBD', _原形(t.text)))
            改 |= {c.i: (t.i, c.dep_) for c in 物.children if c.dep_ == 'prep' and c.text.lower() != 'of' or (c.dep_ == 'punct' and c.i == len(文) - 1)}
        if t.dep_ == 'nsubj' and t.pos_ == 'NOUN' and (物.pos_ == 'VERB') and (t.i + 1 < len(文)) and (文[t.i + 1].text == ',') and (物.i == t.i + 2) and any((c.dep_ == 'conj' and c.pos_ == 'VERB' for c in 物.children)) and _原形(t.text) and _平常不是東西(t.text) and ((主 := next((c for c in t.children if c.dep_ == 'compound'), None)) is not None):
            改[t.i] = (t.i if 物.dep_ == 'ROOT' else 物.head.i, 物.dep_)
            改[物.i], 改[主.i], 性[t.i] = ((t.i, 'conj'), (t.i, 'nsubj'), ('VERB', 物.tag_, _原形(t.text)))
        if t.dep_ == 'amod' and t.pos_ == 'VERB' and (物.pos_ == 'NOUN') and ((有 := next((c for c in t.children if c.dep_ == 'aux' and c.lemma_ == 'have' and (c.i < t.i)), None)) is not None):
            改[有.i] = (有.i if 物.dep_ == 'ROOT' else 物.head.i, 物.dep_)
            改[物.i], 性[t.i], 性[有.i] = ((有.i, 'dobj'), ('ADJ', 'JJ', t.text.lower()), ('VERB', 有.tag_, 'have'))
            for c in [*t.children, *物.children]:
                if c.dep_ in ('nsubj', 'punct') and c != 有 and (c.i < 有.i or c.i == len(文) - 1):
                    改[c.i] = (有.i, c.dep_)
        if t.dep_ == 'conj' and t.text.lower() == 'left' and (t.pos_ == 'ADJ') and (物.dep_ == 'acomp') and (物.head.lemma_ == 'be'):
            改[t.i], 性[t.i] = ((物.head.i, 'conj'), ('VERB', 'VBD', 'leave'))
            改 |= {c.i: (物.head.i, 'cc') for c in 物.children if c.dep_ == 'cc' and c.i < t.i}
    return (改, 性)

def 看成一類(文):
    from 基本.剖 import _繞圈
    改, 性 = _同類(文)
    頭 = [改.get(t.i, (t.head.i,))[0] for t in 文]
    if not 改 and (not 性) or any((_繞圈(頭, i) for i in range(len(頭)))):
        return 文
    from spacy.tokens import Doc
    return Doc(文.vocab, words=[t.text for t in 文], spaces=[bool(t.whitespace_) for t in 文], heads=頭, deps=[改[t.i][1] if t.i in 改 else t.dep_ for t in 文], pos=[性[t.i][0] if t.i in 性 else t.pos_ for t in 文], tags=[性[t.i][1] if t.i in 性 else t.tag_ for t in 文], lemmas=[性[t.i][2] if t.i in 性 else t.lemma_ for t in 文])

def 一串(t) -> list:
    出 = [t]
    for c in t.children:
        if c.dep_ == 'conj' and (c.pos_ == t.pos_ or all((any((k.dep_ == 'npadvmod' for k in x.children)) for x in (c, t)))):
            出 += 一串(c)
    return 出
