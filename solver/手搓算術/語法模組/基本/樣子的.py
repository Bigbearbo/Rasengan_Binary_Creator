# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
from 常識.兩半 import 占地方的字, 姿勢, 平常是樣子的字, 變成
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

def _是哪個(v):
    return next((c for c in v.children if c.lemma_ == 'be' and (c.dep_ == 'auxpass' or (c.dep_ == 'aux' and v.text.lower() in 姿勢()))), None)

def _在說姿勢(v) -> bool:
    return v.text.lower() in 姿勢() and v.tag_ in ('VBG', 'VBN', 'JJ') and (_是哪個(v) is not None) and (not any((c.dep_ in ('agent', 'dobj', 'ccomp', 'xcomp') or c.tag_ == 'MD' or (c.dep_ in ('nsubj', 'nsubjpass') and c.tag_ in ('WDT',)) for c in v.children))) and any((c.dep_ in ('nsubj', 'nsubjpass') for c in v.children))

def _動作帶的字(文) -> dict:
    return {c.i: v.i for v in 文 if v.pos_ == 'VERB' for c in v.children if c.dep_ == 'prep' and c.i == v.i + 1 and (f'{v.lemma_.lower()} {c.text.lower()}' in 變成()) and any((k.dep_ == 'pobj' for k in c.children))}

def _幾成滿(文) -> dict:
    是份 = lambda h: '/' in h.text or any((c.text == '-' for c in h.children)) or h.text.lower() in ('quarter', 'third', 'fourth', 'fifth', 'half')
    出 = {}
    for t in 文[2:]:
        幾 = 文[t.i - 1]
        是 = next((a for a in t.ancestors if a.lemma_ == 'be'), None)
        if t.text.lower() in ('full', 'empty') and t.dep_ in ('amod', 'acomp', 'attr', 'oprd') and (是 is not None) and 是份(幾) and (not (t.dep_ == 'acomp' and 幾.head == t and (幾.dep_ in ('advmod', 'npadvmod')))) and (not (t.i + 1 < len(文) and 文[t.i + 1].pos_ == 'NOUN')):
            出[t.i] = (幾.i, 是.i)
    return 出

@lru_cache(None)
def _多長的字() -> frozenset:
    return frozenset(json.loads((Path(__file__).resolve().parents[1] / '尺寸圖.json').read_text(encoding='utf-8'))['形'])

def _長寬高(文) -> list:
    出, 列 = ([], [])
    for t in 文[2:]:
        if t.text.lower() not in _多長的字() or 文[t.i - 1].pos_ not in ('NOUN', 'VERB', 'PROPN', 'ADP') or (not 文[t.i - 2].text[:1].isdigit()) or (t.i + 1 < len(文) and 文[t.i + 1].pos_ == 'NOUN'):
            continue
        if 列 and all((x.text.lower() in (',', 'and') for x in 文[列[-1][0] + 1:t.i - 2])):
            列.append((t.i, t.i - 1, t.i - 2))
        else:
            出, 列 = (出 + [列], [(t.i, t.i - 1, t.i - 2)])
    return [(是.i, 列) for 列 in [*出, 列] if len(列) > 1 and 列[0][2] and ((是 := 文[列[0][2] - 1]).lemma_ == 'be')]

def _幾比幾(文) -> dict:
    return {t.i: t.i - 1 for t in 文[1:] if re.fullmatch('\\d[\\d.]*(?::\\d[\\d.]*)+', t.text) and 文[t.i - 1].text.lower() == 'ratio' and (not (t.head.i == t.i - 1 and t.dep_ == 'appos'))}

def 說樣子(v) -> bool:
    if _在說姿勢(v):
        return True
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
    已 = [v for v in 文 if v.pos_ == 'VERB' and v.dep_ == 'acomp' and (v.head.lemma_ == 'be') and (v.text.lower() in 平常是樣子的字() | 姿勢())]
    到現在 = {c.i: v.head.i for v in 文 if v.dep_ == 'acomp' and v.head.lemma_ == 'be' for c in v.children if c.dep_ == 'advmod' and c.text.lower() in ('still', 'already', 'now', 'currently')}
    帶字 = _動作帶的字(文)
    成們 = _幾成滿(文)
    長們, 比們 = (_長寬高(文), _幾比幾(文))
    if not 比們 and (not 們) and (not 已) and (not 到現在) and (not 帶字) and (not 成們) and (not 長們):
        return 文
    from spacy.tokens import Doc
    頭, 依, 性, 標, 原 = ([f(t) for t in 文] for f in (lambda t: t.head.i, lambda t: t.dep_, lambda t: t.pos_, lambda t: t.tag_, lambda t: t.lemma_))
    for i, 是號 in 到現在.items():
        頭[i] = 是號
    for 滿, (幾, 是號) in 成們.items():
        頭[滿], 依[滿], 頭[幾], 依[幾] = (是號, 'acomp', 滿, 'npadvmod')
    for 幾比, 比 in 比們.items():
        if 文[比].head.i == 幾比:
            頭[比], 依[比] = (頭[幾比], 依[幾比])
            for c in 文[幾比].children:
                頭[c.i] = 比 if c.i != 比 else 頭[比]
        頭[幾比], 依[幾比], 性[比], 標[比] = (比, 'appos', 'NOUN', 'NN')
        介 = 頭[比]
        if 文[介].text.lower() == 'in' and 介 < 比 and ((做 := next((a for a in 文[介].ancestors if a.pos_ in ('VERB', 'AUX')), None)) is not None) and (文[頭[介]].pos_ in ('NOUN', 'PROPN')):
            頭[介] = 做.i
    for 是號, 列 in 長們:
        for k, (形, 單, 數) in enumerate(列):
            頭[形], 依[形], 性[形], 標[形] = (是號, 'acomp', 'ADJ', 'JJ') if k == 0 else (列[k - 1][0], 'conj', 'ADJ', 'JJ')
            頭[單], 依[單], 頭[數], 依[數] = (形, 'npadvmod', 單, 'nummod')
            性[單] = 'NOUN'
        for i in range(列[0][0] + 1, 列[-1][0]):
            if 文[i].text.lower() in (',', 'and'):
                頭[i], 依[i] = (next((形 for 形, *_ in reversed(列) if 形 < i)), 'cc' if 文[i].text.lower() == 'and' else 'punct')
    for i, 動號 in 帶字.items():
        依[i] = 'prt'
        for k in 文[i].children:
            頭[k.i], 依[k.i] = (動號, 'dobj' if k.dep_ == 'pobj' else k.dep_)
    for v in 已:
        性[v.i], 標[v.i], 原[v.i] = ('ADJ', 'JJ', v.text.lower())
    for v in 們:
        是 = _是哪個(v)
        頭[是.i], 依[是.i] = (是.i if v.dep_ == 'ROOT' else 頭[v.i], v.dep_)
        性[是.i] = 'AUX'
        for c in v.children:
            if c != 是:
                頭[c.i] = v.i if c.dep_ == 'advmod' and c.i == v.i - 1 and c.text.lower().endswith('ly') else 是.i
                依[c.i] = 'nsubj' if c.dep_ == 'nsubjpass' else c.dep_
        頭[v.i], 依[v.i], 性[v.i], 標[v.i], 原[v.i] = (是.i, 'acomp', 'ADJ', 'JJ', v.text.lower())
    from 基本.剖 import _繞圈
    if any((_繞圈(頭, i) for i in range(len(頭)))):
        if (主 := next((i for i in range(len(頭)) if 文[i].dep_ == 'dep' and _繞圈(頭, i)), None)) is not None:
            頭[主], 依[主] = (主, 'ROOT')
        if any((_繞圈(頭, i) for i in range(len(頭)))):
            return 文
    return Doc(文.vocab, words=[t.text for t in 文], spaces=[bool(t.whitespace_) for t in 文], heads=頭, deps=依, pos=性, tags=標, lemmas=原)
