# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 解壓 as Z
ORIG = Z.解壓詳
STOPW = {'together', 'total', 'combined', 'altogether', 'respectively'}
CC = {'and', 'but', 'then', 'so', 'also', 'plus'}
SUBORD = {'after', 'before', 'when', 'while', 'since', 'because', 'although', 'though', 'as', 'once', 'until', 'whenever'}
TIMEW = Z.TIME_NOUNS | {'week', 'day', 'month', 'year', 'morning', 'afternoon', 'evening', 'night', 'hour', 'minute'}

def _fallback(s, why, doc=None):
    return (Z._fallback(s, why, doc), {'退回': why})

def _is_num(t):
    return Z.is_num(t)

def _verbal(seg):
    return any((t.pos_ in ('VERB', 'AUX') for t in seg))

def 逗號切詳(sentence, 標籤放尾=True):
    s = sentence.strip()
    if s.endswith('?'):
        return _fallback(s, '問句')
    doc = Z.nlp()(s)
    if len(list(doc.sents)) > 1:
        return _fallback(s, '多句', doc)
    low = [t.lower_ for t in doc]
    if any((t.lower_ in ('if', 'unless') for t in doc)):
        return _fallback(s, '守門：條件句', doc)
    if set(low) & STOPW or 'in all' in ' '.join(low):
        return _fallback(s, '守門：together／in all／total', doc)
    toks = [t for t in doc if not (t.i == len(doc) - 1 and t.text == '.')]
    segs = [[]]
    for t in toks:
        if t.text == ',':
            segs.append([])
            continue
        if not segs[-1] and t.lower_ in CC:
            continue
        segs[-1].append(t)
    segs = [g for g in segs if g]
    if len(segs) < 2:
        return _fallback(s, '不用拆', doc)
    merged = []
    carry = []
    for g in segs:
        g = carry + g
        carry = []
        if g[0].lower_ in SUBORD:
            carry = g
            continue
        if not _verbal(g) and (not any((_is_num(t) for t in g))):
            if merged:
                merged[-1] = merged[-1] + g
            else:
                carry = g
            continue
        merged.append(g)
    if carry:
        if merged:
            merged[-1] = merged[-1] + carry
        else:
            merged.append(carry)
    if len(merged) < 2:
        return _fallback(s, '不用拆', doc)
    if not all((any((_is_num(t) for t in g)) for g in merged)):
        return _fallback(s, '守門：有段沒有數', doc)
    stack = {'主': None, '動': None, '物': None}
    atoms = []
    for k, g in enumerate(merged):
        ids = {t.i for t in g}
        subj = [t for t in g if t.dep_ in ('nsubj', 'nsubjpass', 'expl')]
        verb = [t for t in g if t.pos_ in ('VERB', 'AUX') and t.dep_ in ('ROOT', 'conj', 'advcl', 'ccomp', 'relcl', 'xcomp')]
        words = [t.text for t in g]
        if k > 0:
            if not _verbal(g):
                if not (stack['主'] and stack['動']):
                    return _fallback(s, '守門：虛擬句缺主詞或動詞', doc)
                words = stack['主'] + stack['動'] + words
            elif not subj:
                if not stack['主']:
                    return _fallback(s, '守門：虛擬句缺主詞', doc)
                words = stack['主'] + words
            nouns = [t for t in g if t.pos_ in ('NOUN', 'PROPN') and t.lower_ not in ('times', 'time') and (not (t.dep_ == 'pobj' and t.lower_ in TIMEW))]
            if not nouns and stack['物']:
                low2 = [w.lower() for w in words]
                j = next((i for i, w in enumerate(low2) if w in ('many', 'much', 'more', 'fewer', 'less')), None)
                if j is None:
                    j = next((i for i, w in enumerate(words) if Z.text_nums(w)), None)
                if j is not None:
                    words = words[:j + 1] + [stack['物']] + words[j + 1:]
        if subj:
            h = subj[0]
            stack['主'] = [x.text for x in h.subtree if x.i in ids or k == 0]
        elif k == 0:
            return _fallback(s, '守門：第一段沒有主詞', doc)
        if verb:
            v = verb[0]
            stack['動'] = [x.text for x in sorted([c for c in v.children if c.dep_ in ('aux', 'auxpass', 'neg')] + [v], key=lambda x: x.i)]
        for t in g:
            if _is_num(t) and t.head.pos_ in ('NOUN', 'PROPN') and (t.head.i in ids) and (t.head.lower_ not in TIMEW):
                h = t.head
                of = [c for c in h.children if c.dep_ == 'prep' and c.lower_ == 'of']
                pob = [c for c in of[0].children if c.dep_ == 'pobj'] if of else []
                stack['物'] = h.text + (' of ' + pob[0].text if pob and (not Z.text_nums(pob[0].text)) else '')
        if any((Z.text_nums(' '.join(stack[x] if isinstance(stack[x], list) else [stack[x] or ''])) for x in ('主', '動'))):
            return _fallback(s, '守門：補的字含數', doc)
        atoms.append({'text': Z.sentence_out(words), 'time': None, 'loc': None, '來源字': sorted(ids), '種類': ['逗號'], '退回': None, 'cond': None, 'order': None, 'rel': None})
    tn = Z.text_nums(s)
    got = [Z.text_nums(a['text']) for a in atoms]
    if set().union(*got) != tn:
        return _fallback(s, '守門：數字沒全部寫出', doc)
    return (atoms, {'退回': None, '種類': ['逗號'] * len(atoms)})

def 合用詳(sentence, 標籤放尾=True):
    a, m = ORIG(sentence, 標籤放尾)
    if m.get('退回') is None:
        return (a, m)
    b, m2 = 逗號切詳(sentence, 標籤放尾)
    if m2.get('退回') is None:
        return (b, m2)
    return (a, m)
