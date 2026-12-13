# -*- coding: utf-8 -*-
import os
import sys
from pathlib import Path
sys.dont_write_bytecode = True
MOD = Path(__file__).resolve().parents[1]
for _p in (MOD, MOD / '工具'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
句們 = ['Tom has 3 apples and 4 pears.', 'He gives Ann 2 of them, and she eats one.', 'Natalia sold clips to 48 of her friends in April, and then she sold half as many clips in May.', 'How many clips did Natalia sell altogether in April and May?', 'Weng earns $12 an hour for babysitting. Yesterday, she just did 50 minutes of babysitting. How much did she earn?']

def 替身():
    os.environ['語言服務_開'] = '1'
    os.environ['語言服務_不開服務'] = '1'
    import 語言客戶 as 客
    客.裝()
    import spacy
    assert getattr(spacy, '_語言客戶替身', False), 'spacy 不是替身模組'
    nlp = spacy.load('en_core_web_sm')
    nlp2 = spacy.load('en_core_web_sm', disable=['ner'])
    for s in 句們:
        d = nlp(s)
        assert type(d).__module__ == '語言替身', type(d)
        assert d.text == s
        _ = ([(t.lemma_, t.dep_, t.head.i, _i(t.children)) for t in d], list(d.sents), list(d.noun_chunks), d.ents)
        nlp2(s)
    L = list(nlp.pipe(句們, batch_size=8))
    assert [d.text for d in L] == 句們
    print('spacy.__version__', spacy.__version__, '| 統計', 客.統計())
    print('真 spacy 已載：', 客.真spacy已載(), '（第一次跑若有本機退回會是 True；再跑一次應為 False）')
    d = nlp(句們[0])
    print('例：', [(t.text, t.lemma_, t.pos_, t.dep_, t.head.text) for t in d])

def _i(xs):
    return [x.i for x in xs]

def 子模組():
    os.environ['語言服務_開'] = '1'
    os.environ['語言服務_不開服務'] = '1'
    import 語言客戶 as 客
    客.裝()
    import spacy
    assert getattr(spacy, '_語言客戶替身', False)
    from spacy.tokens import Doc
    import spacy as s2
    assert not getattr(s2, '_語言客戶替身', False) and 客.真spacy已載()
    assert s2.load is 客._代理load, '真 spacy 的 load 要仍是代理'
    v = spacy.blank('en').vocab
    print('子模組 OK：Doc', Doc.__module__, '| vocab', type(v).__name__, '| 退回原因', 客.統計()['退回原因'])

def 雙臂():
    os.environ.pop('語言服務_開', None)
    import spacy
    import 語言客戶 as 客
    import 語言替身比對 as C
    from nltk.corpus import wordnet as wn
    nlp = spacy.load('en_core_web_sm')
    客.裝雙臂()
    差 = 0
    for s in 句們:
        os.environ['語言服務_開'] = '0'
        a = nlp(s)
        os.environ['語言服務_開'] = '1'
        b = nlp(s)
        assert type(a).__module__.startswith('spacy') and type(b).__module__ == '語言替身', (type(a), type(b))
        差 += C.文指紋(a) != C.文指紋(b)
    os.environ['語言服務_開'] = '1'
    pb = [C.文指紋(d) for d in nlp.pipe(句們, batch_size=4)]
    os.environ['語言服務_開'] = '0'
    pa = [C.文指紋(d) for d in nlp.pipe(句們, batch_size=4)]
    差 += pa != pb
    詞差 = 0
    for w in ('dog', 'apple', 'earn', 'sold', 'babysitting', 'clips', 'quickly'):
        os.environ['語言服務_開'] = '0'
        A = (repr(wn.synsets(w)), wn.morphy(w, 'v'), [s.lexname() for s in wn.synsets(w)], repr([s.hypernyms() for s in wn.synsets(w)]))
        os.environ['語言服務_開'] = '1'
        B = (repr(wn.synsets(w)), wn.morphy(w, 'v'), [s.lexname() for s in wn.synsets(w)], repr([s.hypernyms() for s in wn.synsets(w)]))
        t = type(wn.synsets(w)[0]).__module__ if wn.synsets(w) else '-'
        詞差 += A != B
    os.environ['語言服務_開'] = '0'
    print(f'雙臂：spaCy 指紋不同 {差}／{len(句們) + 1}；WordNet 不同 {詞差}／7；開臂 synset 類 {t}；統計 {客.統計()}')
if __name__ == '__main__':
    {'替身': 替身, '子模組': 子模組, '雙臂': 雙臂}[sys.argv[1]]()
