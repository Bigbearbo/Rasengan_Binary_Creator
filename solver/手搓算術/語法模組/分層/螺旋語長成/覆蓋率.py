# -*- coding: utf-8 -*-
import collections
import json
import re
import sys
CH = '__internal__/已知詞鏈.jsonl'
POOL_A = ['__internal__/使用者組合測_1212.jsonl', '__internal__/使用者GPT對照測_1212.jsonl']
POOL_B = '__internal__/GPT開發池_抽樣.jsonl'
GRAMMAR = set('\na an the\nof in on at to for from with by into onto about over under after before between through during\nand or but if then than as so because while when where\nis are was were be been being am do does did done have has had having\nhe she it they we you i me him her us them his hers its their our your my mine\nthis that these those there here\nnot no yes all any some every\nhow what which who whom whose many much\nnow today tomorrow s\ncan could will would should must may might\ntom ann ben\nzero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen\ntwenty thirty forty fifty hundred thousand\nsecond third fourth fifth sixth seventh eighth ninth tenth\n'.split())
QTY = set('\ndozen pair half halves total rest remaining left score price cost costs percent percentage\ntimes ratio per each both instead twice third fourth quarter sum average difference\n'.split())
COLORS = set('red blue green yellow black white pink orange purple brown gray grey gold silver'.split())
IRR = {'ate': 'eat', 'gave': 'give', 'got': 'get', 'took': 'take', 'bought': 'buy', 'sold': 'sell', 'found': 'find', 'made': 'make', 'spent': 'spend', 'drew': 'draw'}

def 已知詞():
    s = set()
    for l in open(CH, encoding='utf-8'):
        s.add(json.loads(l)['詞'])
    return s

def 形(w, known):
    if w in known or IRR.get(w) in known:
        return True
    cands = {w}
    for suf, rep in [('ies', 'y'), ('es', ''), ('s', ''), ('ed', ''), ('ing', ''), ('d', '')]:
        if w.endswith(suf) and len(w) > len(suf) + 1:
            cands.add(w[:-len(suf)] + rep)
    return any((c in known for c in cands))

def 載入池A():
    rows = []
    for p in POOL_A:
        rows += [json.loads(l).get('題', '') for l in open(p, encoding='utf-8')]
    return rows

def 載入池B():
    return [json.loads(l).get('文', '') for l in open(POOL_B, encoding='utf-8')]

def 量(questions, nlp, known):
    tok_n = tok_ok = 0
    sen_n = sen_ok = 0
    unknown = collections.Counter()
    for q in questions:
        doc = nlp(q)
        sen_has = False
        ok_all = True
        for i, t in enumerate(doc):
            if not t.is_alpha:
                continue
            w = t.text.lower()
            if t.text[0].isupper() and i > 0:
                continue
            if w in GRAMMAR:
                continue
            sen_has = True
            tok_n += 1
            if w not in QTY and (t.pos_ in ('NOUN', 'PROPN') or w in COLORS):
                tok_ok += 1
                continue
            lem = IRR.get(w, t.lemma_.lower())
            if 形(w, known) or 形(lem, known):
                tok_ok += 1
            else:
                ok_all = False
                unknown[w] += 1
        if not sen_has:
            continue
        sen_n += 1
        if ok_all:
            sen_ok += 1
    tp = round(100 * tok_ok / tok_n, 1) if tok_n else 0
    sp = round(100 * sen_ok / sen_n, 1) if sen_n else 0
    return (sen_n, sen_ok, sp, tok_n, tok_ok, tp, unknown)

def main():
    import spacy
    nlp = spacy.load('en_core_web_sm')
    known = 已知詞()
    argv = sys.argv
    tag = argv[argv.index('--曲線') + 1] if '--曲線' in argv and argv.index('--曲線') + 1 < len(argv) else '?'
    only = 'A' if '--只A' in argv else 'B' if '--只B' in argv else None
    for name, loader in (('A', 載入池A), ('B', 載入池B)):
        if only and name != only:
            continue
        sen_n, sen_ok, sp, tok_n, tok_ok, tp, unknown = 量(loader(), nlp, known)
        print(f'[曲線{name}] 已知詞數 {len(known)}；句 {sen_n}（全實詞已知 {sen_ok}，{sp}%）；實詞 token {tok_n}（已知 {tok_ok}，{tp}%）')
        print(f'[曲線{name}] 最常見未知概念詞（前 10，不含物槽）：' + '、'.join((f'{w}×{c}' for w, c in unknown.most_common(10))))
        if '--曲線' in argv:
            print(f'| {tag} A | {len(known)} | {sen_n} | {sp}% | {tp}% |' if name == 'A' else f'| {tag} B | {len(known)} | {sen_n} | {sp}% | {tp}% |')
if __name__ == '__main__':
    main()
