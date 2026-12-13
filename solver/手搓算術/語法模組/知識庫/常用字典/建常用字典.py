# -*- coding: utf-8 -*-
import csv, json, os, re, sys, collections
本 = os.path.dirname(os.path.abspath(__file__))
來 = os.path.join(本, '來源')
出 = os.path.join(本, '常用字典.jsonl')

def 讀(n):
    return open(os.path.join(來, n), encoding='utf-8').read()

def dolch():
    t = 讀('Dolch_wikipedia.txt')
    r = {}
    名 = {'Pre-primer': 'preK', 'Primer': 'K', '1st Grade': 'grade1', '2nd Grade': 'grade2', '3rd Grade': 'grade3'}
    cur = None
    for line in t.split('\n'):
        m = re.match("'''(.+?)'''", line)
        if m:
            cur = 名.get(m.group(1))
            continue
        if line.startswith('==Dolch list: Nouns'):
            cur = 'noun'
            continue
        m = re.match('\\(\\d+ words\\) (.+)', line)
        if m and cur:
            for w in m.group(1).split(','):
                w = w.strip().lower()
                if w:
                    r.setdefault(w, cur)
    return r

def fry():
    r = {}
    for blk in re.split('# set', 讀('Fry_1000_bohnerjosh.txt'))[1:]:
        n, _, rest = blk.partition('\n')
        for w in json.loads(rest.strip().rstrip(';')):
            r.setdefault(w.strip().lower(), int(n))
    return r

def ngsl():
    r = {}
    for row in csv.DictReader(open(os.path.join(來, 'NGSL_1.2_stats.csv'), encoding='utf-8-sig')):
        w = row['Lemma'].strip().lower()
        k = int(row['SFI Rank'])
        if w and (w not in r or k < r[w]):
            r[w] = k
    return r
_級序 = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']

def cefrj():
    r = {}
    for row in csv.DictReader(open(os.path.join(來, 'CEFR-J_vocabulary_profile_1.5.csv'), encoding='utf-8-sig')):
        for w in row['headword'].split('/'):
            w = w.strip().lower()
            if w and ' ' not in w:
                r.setdefault(w, {})[row['pos']] = row['CEFR']
    return r

def 教育部():
    t = 讀('教育部2000_課綱附錄五.txt')
    t = re.sub('^\\s*1, 200\\s*$', '', t, flags=re.M)
    t = re.sub('(?m)^[A-Z]-\\s?', ',', t)
    t = t.replace('\n', ' ')
    項, 深, 緩 = ([], 0, '')
    for ch in t:
        if ch == '(':
            深 += 1
        elif ch == ')':
            深 -= 1
        if ch == ',' and 深 == 0:
            項.append(緩)
            緩 = ''
        else:
            緩 += ch
    項.append(緩)
    r = {}
    for x in 項:
        x = ' '.join(x.split())
        if not x:
            continue
        m = re.match('^([^()]*?)\\s*(?:\\((.*)\\))?$', x)
        頭, 括 = (m.group(1).strip(), m.group(2))
        字們 = [頭] + ([a.strip() for a in 括.split(',')] if 括 else [])
        for w in 字們:
            w = w.lower().strip()
            if re.fullmatch("[a-z][a-z'.\\-]*", w):
                r.setdefault(w, '2000')
    return r

def 級(d):
    c = []
    cj = d.get('CEFR-J')
    if cj:
        i = min((_級序.index(x) for x in cj.values()))
        c.append(2 if i == 0 else 3 if i == 1 else 4 if i == 2 else 5)
    g = d.get('Dolch')
    if g in ('preK', 'K'):
        c.append(1)
    elif g:
        c.append(2)
    f = d.get('Fry')
    if f:
        c.append(1 if f <= 100 else 2 if f <= 300 else 3)
    e = d.get('教育部')
    if e:
        c.append(2 if e == '1200' else 3)
    n = d.get('NGSL')
    if n:
        c.append(3 if n <= 1000 else 4 if n <= 2000 else 5)
    return min(c)
_詞性 = {'n': 'noun', 'v': 'verb', 'a': 'adj', 's': 'adj', 'r': 'adv'}

def 詞性們(w):
    try:
        from nltk.corpus import wordnet as wn
        cnt = collections.Counter()
        for s in wn.synsets(w):
            for l in s.lemmas():
                if l.name().lower() == w:
                    cnt[_詞性[s.pos()]] += l.count() + 0.01
        if cnt:
            return [p for p, _ in cnt.most_common(2)]
    except Exception:
        pass
    return []

def main():
    表 = collections.OrderedDict()
    for 名, 取 in (('CEFR-J', cefrj), ('Dolch', dolch), ('Fry', fry), ('NGSL', ngsl), ('教育部', 教育部)):
        for w, v in 取().items():
            表.setdefault(w, {})[名] = v
    nlp = None
    rows = []
    for w in sorted(表):
        src = 表[w]
        詞性 = 詞性們(w)
        if not 詞性:
            if nlp is None:
                import spacy
                nlp = spacy.load('en_core_web_sm', disable=['ner', 'parser'])
            p = nlp(w)[0].pos_
            詞性 = [{'NOUN': 'noun', 'PROPN': 'noun', 'VERB': 'verb', 'AUX': 'verb', 'ADJ': 'adj', 'ADV': 'adv'}.get(p, 'function')]
        cj = src.get('CEFR-J')
        最低 = min(cj.values(), key=_級序.index) if cj else None
        lv = 級(src)
        rows.append({'字': w, '程度': lv, 'CEFR': 最低, '小學字': bool(lv <= 2 or 最低 in ('A1', 'A2')), '來源': src, '詞性': 詞性})
    with open(出, 'w', encoding='utf-8', newline='\n') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    c = collections.Counter((r['程度'] for r in rows))
    srcn = collections.Counter((k for r in rows for k in r['來源']))
    print('字數', len(rows), '各程度', dict(sorted(c.items())), '各來源', dict(srcn))
if __name__ == '__main__':
    main()
