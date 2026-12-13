# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import sys
import time
from pathlib import Path
import spacy
sys.path.append(str(Path(__file__).resolve().parent.parent))
import 共用前處理 as _P
SPLIT_RE = _P.SPLIT_RE
sentences = _P.sentences
WORDNUM = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100, 'thousand': 1000, 'dozen': 12, 'half': '1/2', 'twice': 2, 'double': 2, 'triple': 3, 'thrice': 3, 'quarter': '1/4', 'third': '1/3', 'zero': 0}
TIME_UNITS = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year', 'night', 'morning', 'evening'}
MONEY_WORDS = {'dollar': 'usd', 'buck': 'usd', 'cent': 'cent', 'penny': 'cent'}
PRON = {'he', 'she', 'they', 'it', 'him', 'her', 'them', 'his', 'their', 'its', 'i', 'we', 'you'}
CMP_WORDS = {'more', 'less', 'fewer', 'twice', 'times', 'half', 'double', 'triple', 'thrice', 'as'}
CLAUSE_DEPS = {'ROOT', 'conj', 'advcl', 'relcl', 'ccomp', 'xcomp', 'pcomp', 'acl'}

def num_value(tok):
    t = tok.text.lower().replace(',', '')
    if re.fullmatch('\\d+(\\.\\d+)?', t):
        return t
    m = re.fullmatch('\\$?(\\d+(?:\\.\\d+)?)%?', t)
    if m:
        return m.group(1)
    if t in WORDNUM:
        return str(WORDNUM[t])
    return None

def np_text(tok):
    if tok is None:
        return None
    mods = [c for c in tok.lefts if c.dep_ in ('compound', 'amod') and c.pos_ in ('ADJ', 'NOUN', 'PROPN', 'NUM') and (c.lower_ not in ('many', 'much', 'more', 'few', 'less', 'other', 'same', 'each', 'total')) and (num_value(c) is None)]
    head = tok.lemma_.lower() if tok.pos_ != 'PROPN' else tok.text.lower()
    if tok.lower_ in ('people',):
        head = 'person'
    return ' '.join([m.lower_ for m in mods] + [head])

def clause_tokens(verb, heads):
    sub = set((t.i for t in verb.subtree))
    for h in heads:
        if h is not verb and h.i in sub and (h.is_ancestor(verb) is False) and verb.is_ancestor(h):
            sub -= set((t.i for t in h.subtree))
    return sorted(sub)

def is_clause_head(t):
    if t.dep_ == 'ROOT':
        return True
    if t.dep_ in CLAUSE_DEPS and t.pos_ in ('VERB', 'AUX'):
        return True
    return False

def money_of(tok):
    if any((c.text == '$' for c in tok.children)) or (tok.i > 0 and tok.doc[tok.i - 1].text == '$'):
        return 'usd'
    if tok.text.startswith('$'):
        return 'usd'
    h = tok.head
    if tok.dep_ in ('nummod', 'quantmod') and h.lemma_.lower() in MONEY_WORDS:
        return MONEY_WORDS[h.lemma_.lower()]
    return None

def number_roles(doc, idx, verb):
    out = []
    toks = [doc[i] for i in idx]
    for t in toks:
        v = num_value(t)
        if v is None:
            continue
        low = t.lower_
        unit = money_of(t)
        noun = None
        if t.dep_ in ('nummod', 'quantmod', 'amod', 'compound') and t.head.pos_ in ('NOUN', 'PROPN'):
            noun = t.head
        elif t.dep_ in ('pobj', 'dobj', 'attr', 'nsubj', 'conj', 'npadvmod', 'appos', 'nsubjpass'):
            nxt = [c for c in t.children if c.dep_ in ('prep',) and c.lower_ == 'of']
            if nxt and list(nxt[0].children):
                noun = [c for c in nxt[0].children if c.dep_ == 'pobj'][0] if [c for c in nxt[0].children if c.dep_ == 'pobj'] else None
        if noun is not None and noun.lemma_.lower() in MONEY_WORDS:
            unit = MONEY_WORDS[noun.lemma_.lower()]
            noun = None
        group = None
        if noun is not None:
            ofs = [c for c in noun.children if c.dep_ == 'prep' and c.lower_ == 'of']
            if ofs and noun.lemma_.lower() in ('pair', 'box', 'bag', 'pack', 'packet', 'dozen', 'set', 'bottle', 'jar', 'cup', 'piece', 'carton', 'can', 'bunch', 'basket', 'crate'):
                po = [c for c in ofs[0].children if c.dep_ == 'pobj']
                if po:
                    group = noun.lemma_.lower()
                    noun = po[0]
        pct = t.i + 1 < len(doc) and doc[t.i + 1].text == '%' or t.text.endswith('%') or (t.i + 1 < len(doc) and doc[t.i + 1].lower_ == 'percent')
        prep = None
        anc = t
        for _ in range(3):
            if anc.dep_ == 'pobj' and anc.head.dep_ in ('prep', 'agent', 'dative'):
                prep = anc.head.lower_
                break
            if anc.head is anc:
                break
            anc = anc.head
            if anc.dep_ == 'prep':
                prep = anc.lower_
                break
        each = any((d.lower_ in ('each', 'apiece') for d in doc[t.i:min(len(doc), t.i + 5)])) and unit == 'usd'
        out.append({'值': v, '詞': t.text, 'i': t.i, 'dep': t.dep_, '單位': unit, '物': np_text(noun) if noun is not None else None, '群': group, '時間': bool(noun is not None and noun.lemma_.lower() in TIME_UNITS), '百分比': bool(pct), '介系詞': prep, '每個': bool(each), '數詞': low in WORDNUM})
    return out

def per_unit(doc, idx):
    toks = [doc[i] for i in idx]
    for t in toks:
        if t.lemma_.lower() in TIME_UNITS or t.pos_ == 'NOUN':
            dets = [c for c in t.children if c.lower_ in ('an', 'a', 'each', 'every', 'per')]
            if t.i > 0 and doc[t.i - 1].lower_ in ('per', 'an', 'a', 'each', 'every') and (t.dep_ in ('npadvmod', 'pobj')) and (doc[t.i - 1].lower_ != 'a' and doc[t.i - 1].lower_ != 'an' or t.dep_ == 'npadvmod'):
                return t.lemma_.lower()
            if dets and t.dep_ == 'npadvmod':
                return t.lemma_.lower()
            if t.dep_ == 'pobj' and t.head.lower_ == 'per':
                return t.lemma_.lower()
    return None

def comparison(doc, idx):
    toks = [doc[i] for i in idx]
    low = [t.lower_ for t in toks]
    if 'than' not in low and (not ('as' in low and any((w in low for w in ('many', 'much', 'long', 'old', 'big', 'tall'))))):
        return None
    kind = None
    k = None
    for t in toks:
        if t.lower_ in ('twice', 'double'):
            kind, k = ('times', '2')
        elif t.lower_ in ('triple', 'thrice'):
            kind, k = ('times', '3')
        elif t.lower_ == 'half' and 'as' in low:
            kind, k = ('times', '1/2')
        elif t.lower_ == 'times':
            n = [c for c in t.children if num_value(c)] or ([t.doc[t.i - 1]] if t.i > 0 and num_value(t.doc[t.i - 1]) else [])
            if n:
                kind, k = ('times', num_value(n[0]))
        elif t.lower_ in ('more', 'less', 'fewer', 'older', 'younger', 'longer', 'shorter', 'taller', 'cheaper', 'bigger', 'larger', 'smaller', 'heavier', 'lighter', 'farther'):
            if kind is None:
                kind = 'differ'
                k = '-' if t.lower_ in ('less', 'fewer', 'younger', 'shorter', 'cheaper', 'smaller', 'lighter') else '+'
    base = None
    for t in toks:
        if t.lower_ in ('than', 'as') and t.dep_ in ('prep', 'mark', 'advmod', 'cc'):
            po = [c for c in t.subtree if c.dep_ in ('pobj', 'nsubj', 'dobj') and c is not t]
            if po:
                base = po[0]
    if kind is None:
        return None
    return {'種類': kind, 'k': k, '基準': np_text(base) if base is not None else None, '基準tok': base.i if base is not None else None}

def question(sent_doc):
    low = [t.lower_ for t in sent_doc]
    if not sent_doc.text.rstrip().endswith('?'):
        return None
    wh = None
    item = None
    for i, t in enumerate(sent_doc):
        if t.lower_ == 'how' and i + 1 < len(sent_doc) and (sent_doc[i + 1].lower_ in ('many', 'much', 'long', 'old', 'far', 'fast', 'tall')):
            wh = 'how ' + sent_doc[i + 1].lower_
            nxt = sent_doc[i + 1].head if sent_doc[i + 1].head.pos_ in ('NOUN', 'PROPN') else None
            if nxt is None and i + 2 < len(sent_doc) and (sent_doc[i + 2].pos_ in ('NOUN', 'PROPN')):
                nxt = sent_doc[i + 2]
            if nxt is not None:
                item = np_text(nxt)
            break
        if t.lower_ in ('what', 'which') and wh is None:
            wh = t.lower_
            if i + 1 < len(sent_doc) and sent_doc[i + 1].pos_ == 'NOUN':
                item = np_text(sent_doc[i + 1])
    if wh is None:
        wh = 'other'
    flags = [w for w in ('left', 'remaining', 'remain', 'now', 'total', 'altogether', 'together', 'in all', 'combined', 'more', 'less', 'fewer', 'earn', 'spend', 'spent', 'pay', 'paid', 'cost', 'each', 'per', 'save', 'change', 'profit', 'make', 'made', 'need', 'short') if re.search('\\b' + w + '\\b', sent_doc.text.lower())]
    return {'類型': wh, '物': item, '旗標': flags}

def extract(nlp, pid, q):
    sents = sentences(q)
    out = {'id': pid, 'q': q, '句': sents, '子句': []}
    for n, s in enumerate(sents, 1):
        doc = nlp(s)
        heads = [t for t in doc if is_clause_head(t)]
        qinfo = question(doc)
        for ci, v in enumerate(heads):
            idx = clause_tokens(v, heads)
            subj = [c for c in v.children if c.dep_ in ('nsubj', 'nsubjpass', 'expl')]
            if not subj and v.dep_ in ('conj', 'xcomp') and (v.head is not v):
                subj = [c for c in v.head.children if c.dep_ in ('nsubj', 'nsubjpass')]
            obj = [c for c in v.children if c.dep_ in ('dobj', 'attr', 'oprd', 'acomp')]
            dative = [c for c in v.children if c.dep_ == 'dative']
            dat = None
            if dative:
                d = dative[0]
                po = [c for c in d.children if c.dep_ == 'pobj']
                dat = np_text(po[0]) if po else np_text(d)
            to = None
            for c in v.children:
                if c.dep_ == 'prep' and c.lower_ in ('to', 'from', 'with', 'among', 'between', 'into', 'on', 'for'):
                    po = [x for x in c.children if x.dep_ == 'pobj']
                    if po and num_value(po[0]) is None and (po[0].pos_ in ('PROPN', 'NOUN', 'PRON')):
                        to = to or {}
                        to[c.lower_] = np_text(po[0]) if po[0].pos_ != 'PRON' else po[0].lower_
            mark = [c.lower_ for c in v.children if c.dep_ in ('mark', 'advmod') and c.lower_ in ('if', 'when', 'after', 'before', 'while', 'since', 'until', 'because', 'once')]
            aux = [c.lower_ for c in v.children if c.dep_ in ('aux', 'auxpass')]
            neg = any((c.dep_ == 'neg' for c in v.children))
            prt = [c.lower_ for c in v.children if c.dep_ == 'prt']
            out['子句'].append({'n': n, 'k': ci, '原文': s, '子句': ' '.join((doc[i].text for i in idx)), '動詞': v.text, '原形': v.lemma_.lower(), 'dep': v.dep_, '助動詞': aux, '小品詞': prt, '否定': neg, '主詞': np_text(subj[0]) if subj and subj[0].pos_ != 'PRON' else subj[0].lower_ if subj else None, '主詞代名詞': bool(subj and subj[0].pos_ == 'PRON'), '受詞': np_text(obj[0]) if obj and num_value(obj[0]) is None else None, '與格': dat, '介系詞物': to, '標記': mark, '數量': number_roles(doc, idx, v), '每': per_unit(doc, idx), '比較': comparison(doc, idx), '問句': qinfo if qinfo and v.dep_ == 'ROOT' else None})
    return out

def main():
    src, dst = (Path(sys.argv[1]), Path(sys.argv[2]))
    nlp = spacy.load('en_core_web_sm')
    rows = [json.loads(x) for x in src.read_text(encoding='utf-8').split('\n') if x.strip()]
    t0 = time.time()
    res = []
    for r in rows:
        t1 = time.time()
        e = extract(nlp, r['id'], r['question'])
        e['秒'] = round(time.time() - t1, 4)
        res.append(e)
    nclause = sum((len(e['子句']) for e in res))
    meta = {'題數': len(res), '子句數': nclause, '總秒': round(time.time() - t0, 2), '每子句毫秒': round(1000 * (time.time() - t0) / max(1, nclause), 2), 'spacy': spacy.__version__, '模型': 'en_core_web_sm'}
    dst.write_text(json.dumps({'meta': meta, '題': res}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(meta, ensure_ascii=False))
if __name__ == '__main__':
    main()
