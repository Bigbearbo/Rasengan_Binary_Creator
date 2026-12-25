# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path
from 常識.兩半 import 占地方的字, 平常是樣子的字
_要是地方 = ('taken', 'filled')
_走了 = ('away', 'off', 'out', 'back', 'from', 'to', 'for', 'with', 'into', 'by')

@lru_cache(None)
def _位子() -> frozenset:
    return frozenset(json.loads((Path(__file__).resolve().parents[1] / '占位讀者.json').read_text(encoding='utf-8'))['位子'])

def 可以占(t) -> bool:
    from 基本.共用 import 主型
    return t.lemma_.lower() in _位子() or (t.pos_ == 'NOUN' and 主型(t) == '地方')

def _代(t) -> bool:
    return t.pos_ in ('PRON', 'NUM', 'DET', 'ADJ') or t.text.lower() == 'rest'

def 說樣子(v) -> bool:
    是 = next((c for c in v.children if c.dep_ == 'auxpass' and c.lemma_ == 'be'), None)
    主 = next((c for h in (v, 是) if h is not None for c in h.children if c.dep_ in ('nsubjpass', 'nsubj')), None)
    if 是 is None or 主 is None or v.tag_ != 'VBN' or (v.text.lower() not in 平常是樣子的字()):
        return False
    if any((c.dep_ in ('agent', 'dobj', 'oprd', 'prt') or (c.i > v.i and c.text.lower() in _走了) for c in v.children)) or any((c.lemma_ == 'be' and c != 是 or c.text.lower() in ('being', 'get') for c in v.children)):
        return False
    if any((c.text.lower() in ('daily', 'weekly', 'monthly', 'every', 'each') for c in v.subtree if c.i > v.i)):
        return False
    if v.text.lower() not in _要是地方:
        return 是.tag_ in ('VBP', 'VBZ') or v.text.lower() in 占地方的字() | {'unoccupied'}
    內 = [k for c in 主.children if c.text.lower() == 'of' for k in c.children if k.dep_ == 'pobj']
    物 = next((k for k in 內 if not _代(k)), 主)
    if _代(物):
        return 是.tag_ in ('VBP', 'VBZ')
    return 可以占(物)

def 改成樣子(文):
    們 = [v for v in 文 if v.pos_ == 'VERB' and 說樣子(v)]
    已 = [v for v in 文 if v.pos_ == 'VERB' and v.dep_ == 'acomp' and (v.head.lemma_ == 'be') and (v.text.lower() in 平常是樣子的字())]
    到現在 = {c.i: v.head.i for v in 文 if v.dep_ == 'acomp' and v.head.lemma_ == 'be' for c in v.children if c.dep_ == 'advmod' and c.text.lower() in ('still', 'already', 'now', 'currently')}
    if not 們 and (not 已) and (not 到現在):
        return 文
    from spacy.tokens import Doc
    頭, 依, 性, 標, 原 = ([f(t) for t in 文] for f in (lambda t: t.head.i, lambda t: t.dep_, lambda t: t.pos_, lambda t: t.tag_, lambda t: t.lemma_))
    for i, 是號 in 到現在.items():
        頭[i] = 是號
    for v in 已:
        性[v.i], 標[v.i], 原[v.i] = ('ADJ', 'JJ', v.text.lower())
    for v in 們:
        是 = next((c for c in v.children if c.dep_ == 'auxpass'))
        頭[是.i], 依[是.i] = (是.i if v.dep_ == 'ROOT' else 頭[v.i], v.dep_)
        性[是.i] = 'AUX'
        for c in v.children:
            if c != 是:
                頭[c.i] = v.i if c.dep_ == 'advmod' and c.i == v.i - 1 and c.text.lower().endswith('ly') else 是.i
                依[c.i] = 'nsubj' if c.dep_ == 'nsubjpass' else c.dep_
        頭[v.i], 依[v.i], 性[v.i], 標[v.i], 原[v.i] = (是.i, 'acomp', 'ADJ', 'JJ', v.text.lower())
    return Doc(文.vocab, words=[t.text for t in 文], spaces=[bool(t.whitespace_) for t in 文], heads=頭, deps=依, pos=性, tags=標, lemmas=原)
