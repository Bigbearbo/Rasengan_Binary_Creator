# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import sys
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(MOD / '語形'))
sys.path.insert(0, str(MOD / '句法讀題'))
import 還原 as M
import 拆句 as S
NUMW = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
NUMW.update({'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100, 'thousand': 1000})
VALW = {'half': '1/2', 'twice': '2', 'double': '2', 'doubled': '2', 'triple': '3', 'tripled': '3', 'thrice': '3', 'quarter': '1/4', 'third': '1/3', 'dozen': '12'}
PRON = {'he', 'she', 'they', 'it', 'him', 'her', 'them', 'his', 'their', 'its', 'hers', 'theirs', 'i', 'we', 'you', 'me', 'us', 'my', 'our', 'your'}
TIMEW = set('january february march april may june july august september october november december monday tuesday wednesday thursday friday saturday sunday today yesterday tomorrow tonight weekend'.split())
_LIB = None

def lib():
    global _LIB
    if _LIB is None:
        wc = json.loads((MOD / '詞分類' / '庫.json').read_text(encoding='utf-8'))['詞']
        fw = json.loads((MOD / '詞分類' / '句首功能詞.json').read_text(encoding='utf-8'))
        kb = json.loads((MOD / '知識庫' / '基礎詞.json').read_text(encoding='utf-8'))['詞']
        conv = json.loads((MOD / '知識庫' / '換算.json').read_text(encoding='utf-8'))
        units = {'dollar', 'cent', 'hour', 'minute', 'second', 'day', 'week', 'month', 'year', 'mile', 'meter', 'foot', 'inch', 'pound', 'ounce', 'gallon', 'liter', 'kilogram', 'gram', 'yard', 'kilometer', 'centimeter', 'quart', 'pint', 'cup', 'ton', 'degree', 'percent', 'decade', 'century', 'money', 'buck'}
        for e in conv.get('換算', []):
            for w in e.get('詞', []) or []:
                if re.fullmatch('[a-z]+', w or ''):
                    units.add(w)
        for w, v in wc.items():
            if v.get('類') in ('量測單位', '時間單位', '貨幣單位'):
                units.add(w)
        _LIB = {'wc': wc, 'fw': fw['詞'], 'ctx': set(fw.get('要看語境', {})), 'kb': kb, 'units': units}
    return _LIB

def num_of(text):
    t = text.lower().replace(',', '')
    if re.fullmatch('\\d+(\\.\\d+)?', t):
        return str(Fraction(t))
    if re.fullmatch('\\d+/\\d+', t):
        return str(Fraction(t))
    if t in NUMW:
        return str(NUMW[t])
    if t in VALW:
        return VALW[t]
    return None

def word_class(lemma, spos):
    L = lib()
    if lemma in L['fw']:
        return '功:' + L['fw'][lemma]
    if spos in ('NOUN', 'PROPN') and lemma in L['wc']:
        return '類:' + L['wc'][lemma]['類']
    k = L['kb'].get(lemma)
    if k:
        return '基:' + k.get('分類', '其他')
    return '未收'

def tokenize(sent):
    recs = M.還原(sent)
    spans = [m.span() for m in M.TOKEN.finditer(sent)]
    out = []
    i = 0
    while i < len(recs):
        r = dict(recs[i])
        a, b = spans[i] if i < len(spans) else (0, 0)
        if r['詞性'] == '數' and i + 2 < len(recs) and (recs[i + 1]['原字'] == '/') and (recs[i + 2]['詞性'] == '數'):
            r['原字'] = r['原字'] + '/' + recs[i + 2]['原字']
            r['原形'] = r['原字']
            b = spans[i + 2][1]
            i += 2
        r['a'], r['b'] = (a, b)
        out.append(r)
        i += 1
    return out

def problem(nlp, pid, q):
    L = lib()
    sents = S.sentences(q)
    names, objs = ({}, {})
    out = {'id': pid, 'q': q, '句': sents, '列': []}
    for n, s in enumerate(sents, 1):
        doc = nlp(s)
        heads = [t for t in doc if S.is_clause_head(t)]
        tok_clause = {}
        for k, v in enumerate(heads):
            for i in S.clause_tokens(v, heads):
                tok_clause.setdefault(i, k)
        ents = {t.i for e in doc.ents if e.label_ in ('PERSON', 'ORG', 'GPE', 'NORP') for t in e}
        char2sp = {}
        for t in doc:
            for c in range(t.idx, t.idx + max(1, len(t.text))):
                char2sp[c] = t
        isq = s.rstrip().endswith('?')
        toks = []
        for j, r in enumerate(tokenize(s)):
            sp = char2sp.get(r['a'])
            spos = sp.pos_ if sp is not None else 'X'
            raw = r['原字']
            low = raw.lower().replace('’', "'")
            lemma = (r['原形'] or low).lower()
            if lemma.endswith("'s"):
                lemma = lemma[:-2]
            val = num_of(raw)
            slot = None
            if r['詞性'] == '數' or (low in NUMW and val is not None):
                slot = '〈數〉'
            elif raw == '$' or raw in ('£', '€', '%'):
                slot = '〈單位〉'
            elif low not in L['fw'] and low not in PRON and (low not in TIMEW) and raw[:1].isupper() and (j > 0 or spos == 'PROPN' or (sp is not None and sp.i in ents)) and (spos == 'PROPN' or (sp is not None and sp.i in ents)) and (low not in L['units']):
                key = lemma
                if key not in names:
                    names[key] = f'〈人{len(names) + 1}〉'
                slot = names[key]
            elif lemma in L['units'] and spos in ('NOUN', 'PROPN', 'X', 'NUM'):
                slot = '〈單位〉'
            elif spos in ('NOUN',) and lemma not in L['fw'] and (low not in PRON) and (low not in VALW) and (lemma not in ('total', 'rest', 'number', 'amount', 'time', 'lot', 'more', 'each')):
                if lemma not in objs:
                    objs[lemma] = f'〈物{len(objs) + 1}〉'
                slot = objs[lemma]
            toks.append({'原字': raw, '原形': lemma, '槽': slot, '值': val, '詞性': spos, '形': r.get('形') or '-', '數': r.get('數') or '-', '時態': r.get('時態') or '-', '極性': r.get('極性') or '-', '詞類': word_class(lemma, spos), '子句': tok_clause.get(sp.i, -1) if sp is not None else -1, 'dep': sp.dep_ if sp is not None else '-', '問': isq})
        out['列'].append({'n': n, '原句': s, '子句數': len(heads), '子句頭': [h.text for h in heads], 'tok': toks})
    out['人名'] = names
    out['物名'] = objs
    return out

def show(row):
    parts = []
    for t in row['tok']:
        w = t['槽'] or t['原形']
        extra = []
        if t['形'] not in ('-', None, '原形'):
            extra.append(t['形'])
        if t['數'] == '複':
            extra.append('複')
        if t['極性'] == '否定' and t['詞性'] in ('VERB', 'AUX'):
            extra.append('否')
        if t['槽'] == '〈數〉':
            extra.append(t['值'] or '')
        if t['槽'] and t['槽'] != '〈數〉':
            extra.append(t['原形'])
        parts.append(w + ('[' + ','.join((e for e in extra if e)) + ']' if extra else '') + f"/{t['子句']}")
    return ' '.join(parts)
