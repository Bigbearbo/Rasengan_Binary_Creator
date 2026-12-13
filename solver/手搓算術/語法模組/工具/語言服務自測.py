# -*- coding: utf-8 -*-
import json
import os
import sys
from pathlib import Path
sys.dont_write_bytecode = True
MOD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MOD))
import 共用前處理 as P
import 語言客戶 as 客

def _參(名, 預):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a else 預

def 指紋(d):
    toks = [(t.i, t.text, t.idx, t.whitespace_, t.lemma_, t.pos_, t.tag_, t.dep_, t.head.i, t.ent_type_, t.ent_iob_, str(t.morph), t.norm_, t.lower_, t.shape_, t.prefix_, t.suffix_, t.is_stop, t.like_num, t.is_alpha, t.is_punct, t.is_sent_start, t.is_digit, t.is_title, t.left_edge.i, t.right_edge.i, t.n_lefts, t.n_rights, t.lex.orth_, t.orth, t.lemma, t.like_url, t.is_currency, t.ent_id_, t.ent_kb_id_) for t in d]
    return (toks, [(s.start, s.end) for s in d.sents], [(c.start, c.end, c.root.i) for c in d.noun_chunks], [(e.start, e.end, e.label_) for e in d.ents], d.text)

def 句們(n):
    p = MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'
    out = []
    for l in open(p, encoding='utf-8'):
        q = json.loads(l)['question']
        out.append(q)
        out.extend(P.SPLIT_RE.split(q))
        if len(out) >= n:
            break
    return list(dict.fromkeys((x.strip() for x in out if x.strip())))

def 比剖(L):
    真 = 客._原['load']('en_core_web_sm')
    代 = __import__('spacy').load('en_core_web_sm')
    assert isinstance(代, 客.代理管線)
    差 = 0
    for t in L:
        a, b = (指紋(真(t)), 指紋(代(t)))
        if a != b:
            差 += 1
            if 差 <= 5:
                print('剖不同：', t[:100])
                for x, y in zip(a[0], b[0]):
                    if x != y:
                        print('  真', x, '\n  代', y)
                        break
    pd = 0
    for t, d in zip(L, 真.pipe(L, batch_size=256)):
        if 指紋(d) != 指紋(真(t)):
            pd += 1
            if pd <= 3:
                print('真 pipe≠真 call：', t[:100])
    cd = sum((指紋(d) != 指紋(真(t)) for t, d in zip(L, 代.pipe(L))))
    真2 = 客._原['load']('en_core_web_sm', disable=['ner'])
    代2 = __import__('spacy').load('en_core_web_sm', disable=['ner'])
    d2 = sum((指紋(真2(t)) != 指紋(代2(t)) for t in L[:100]))
    print(f'剖：{len(L)} 句，代理≠真 {差}；真pipe≠真call {pd}；代理pipe≠真call {cd}；disable=ner 100 句不同 {d2}')
    return 差 + cd + d2

def 比詞(L):
    import re
    真 = 客._原['wn']
    from nltk.corpus import wordnet as 代
    assert isinstance(代, 客.代理詞網)
    詞們 = list(dict.fromkeys((w.lower() for t in L for w in re.findall('[A-Za-z]+', t))))[:int(_參('--詞', '400'))]

    def 查(wn, w):
        out = []
        for pos in (None, 'n', 'v'):
            ss = wn.synsets(w, pos) if pos else wn.synsets(w)
            out.append(repr(ss))
        out.append(repr(wn.morphy(w, wn.NOUN)))
        out.append(repr(wn.morphy(w, 'v')))
        for s in wn.synsets(w, 'n')[:3]:
            out.append((repr(s), s.lexname(), s.definition(), s.lemma_names(), repr(s.hypernyms()), repr(s.instance_hypernyms()), repr(sorted(set(s.closure(lambda t: t.hypernyms())))), repr(list(s.closure(lambda t: t.hypernyms()))), repr(s.part_holonyms()), repr(s.member_holonyms()), repr(s.part_meronyms()), repr(s.hypernym_paths()), s.name(), s.pos(), s.offset(), repr(s.lemmas()), [(repr(l), l.name(), l.count(), repr(l.derivationally_related_forms()), repr(l.synset()), repr(l.antonyms()), repr(l.pertainyms())) for l in s.lemmas()], hash(s) == hash(真.synset(s.name())), s == s.lemmas()[0].synset()))
        return out
    差 = 0
    for w in 詞們:
        a, b = (查(真, w), 查(代, w))
        if a != b:
            差 += 1
            if 差 <= 5:
                print('詞網不同：', w)
                for x, y in zip(a, b):
                    if x != y:
                        print('  真', str(x)[:300], '\n  代', str(y)[:300])
                        break
    e = []
    for wn in (真, 代):
        try:
            wn.synset('qqqzzz.n.01')
            e.append(None)
        except Exception as x:
            e.append((type(x).__name__, str(x)))
    if e[0] != e[1]:
        差 += 1
        print('例外不同', e)
    print(f'詞網：{len(詞們)} 詞，代理≠真 {差}；例外 {e[1]}')
    return 差
if __name__ == '__main__':
    os.environ['語言服務_開'] = '1'
    客.裝()
    L = 句們(int(_參('--句', '600')))
    n = 比剖(L) + 比詞(L)
    print('統計', json.dumps(客.統計(), ensure_ascii=False))
    sys.exit(1 if n else 0)
