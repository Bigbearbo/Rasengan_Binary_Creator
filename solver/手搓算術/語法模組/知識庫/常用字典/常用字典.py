# -*- coding: utf-8 -*-
import json, os, sys
_本 = os.path.dirname(os.path.abspath(__file__))
_檔 = os.path.join(_本, '常用字典.jsonl')
_快 = {}

def _表():
    if '表' not in _快:
        t = {}
        if os.path.exists(_檔):
            for l in open(_檔, encoding='utf-8'):
                if l.strip():
                    r = json.loads(l)
                    t[r['字']] = r
        _快['表'] = t
    return _快['表']

def _nlp():
    if 'nlp' not in _快:
        try:
            import spacy
            _快['nlp'] = spacy.load('en_core_web_sm', disable=['ner'])
        except Exception:
            _快['nlp'] = None
    return _快['nlp']

def _候選(字):
    w = str(字).strip().lower().replace('’', "'")
    if w.endswith("'s") and len(w) > 2:
        w = w[:-2]
    out = [w]
    n = _nlp()
    if n is not None and w:
        for l in (n(w)[0].lemma_.lower(), n('to ' + w)[-1].lemma_.lower()):
            if l not in out:
                out.append(l)
    try:
        from nltk.corpus import wordnet as wn
        for p in 'nvar':
            m = wn.morphy(w, p)
            if m and m not in out:
                out.append(m)
    except Exception:
        pass
    return out

def 查(字):
    k = str(字)
    c = _快.setdefault('查快', {})
    if k not in c:
        c[k] = _查(k)
    return c[k]

def _查(字):
    t = _表()
    候 = _候選(字)
    if 候[0] in t:
        return t[候[0]]
    hits = [t[c] for c in 候[1:] if c in t]
    return min(hits, key=lambda r: r['程度']) if hits else None

def 程度(字):
    r = 查(字)
    return r['程度'] if r else None

def 生字們(句, 上限程度=3):
    try:
        import spacy
        if 'nlp_ner' not in _快:
            _快['nlp_ner'] = spacy.load('en_core_web_sm')
        doc = _快['nlp_ner'](str(句))
    except Exception:
        return []
    out, 見 = ([], set())
    for tk in doc:
        if not tk.is_alpha or tk.pos_ in ('PROPN', 'NUM', 'PUNCT', 'SYM', 'X') or tk.ent_type_ in ('PERSON', 'GPE', 'ORG', 'NORP', 'LOC', 'FAC', 'CARDINAL', 'DATE', 'TIME'):
            continue
        原 = tk.lemma_.lower()
        r = 查(tk.text) or 查(原)
        a, b = (查(tk.text), 查(原))
        lv = min([x['程度'] for x in (a, b) if x] or [None]) if a or b else None
        if lv is None or lv > 上限程度:
            k = r['字'] if r else 原
            if k not in 見:
                見.add(k)
                out.append((k, lv))
    return out

def _自檢():
    t = _表()
    assert len(t) > 3000, len(t)
    assert 程度('the') == 1 and 程度('The') == 1
    assert 程度('went') == 1, 程度('went')
    assert 程度('apples') == 2, 程度('apples')
    assert 程度('xyzzyq') is None
    assert (程度('abroad') or 9) <= 3
    s = 生字們('Tom went to the market and bought 3 umbrellas.', 2)
    名 = [w for w, _ in s]
    assert 'Tom' not in 名 and 'tom' not in 名 and ('3' not in 名), s
    assert 'market' in 名 and 'umbrella' not in 名, s
    assert 'go' not in 名 and 'the' not in 名, s
    assert 生字們('Tom has 3 apples.', 3) == [], 生字們('Tom has 3 apples.', 3)
    print('自檢通過：字數', len(t), '｜例', 生字們('Tom went to the market and bought 3 umbrellas.', 2))
if __name__ == '__main__':
    if '--自檢' in sys.argv:
        _自檢()
    elif len(sys.argv) > 1:
        print(json.dumps(查(sys.argv[1]), ensure_ascii=False))
    else:
        print(__doc__)
