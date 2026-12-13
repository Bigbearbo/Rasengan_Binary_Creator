# -*- coding: utf-8 -*-
import json, re, sys
from collections import defaultdict, Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
KB = HERE.parent / '知識庫' / '基礎詞.json'
LIB = HERE.parent / '詞分類' / '庫.json'
SRC = HERE / '來源'
import nltk
nltk.data.path.insert(0, '__internal__/nltk_data')
from nltk.corpus import wordnet as wn
WORD = re.compile("[A-Za-z]+(?:'[a-z]+)?")

def main():
    corpus = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    corpus_words = set()
    for texts in corpus.values():
        for t in texts:
            corpus_words.update((w.lower() for w in WORD.findall(t)))
    kb = json.loads(KB.read_text(encoding='utf-8'))['詞']
    lib = json.loads(LIB.read_text(encoding='utf-8'))
    lib_words = set()
    for k, v in lib.items():
        if k != '_meta' and isinstance(v, dict):
            lib_words.update((x.lower() for x in v if ' ' not in x and '_' not in x))
    kb_pos = {w.lower(): set(v.get('詞性', [])) for w, v in kb.items()}
    lemma_scope = set(kb_pos) | lib_words
    vote = defaultdict(set)
    um = {'N;PL': ('n', '複'), 'N;SG': ('n', '單'), 'V;PST': ('v', '過去'), 'V;V.PTCP;PST': ('v', '過去分詞'), 'V;V.PTCP;PRS': ('v', '進行'), 'V;PRS;3;SG': ('v', '現在三單'), 'V;NFIN;IMP+SBJV': ('v', '原形')}
    for line in (SRC / 'unimorph_eng.txt').open(encoding='utf-8'):
        p = line.rstrip('\n').split('\t')
        if len(p) != 3 or p[2] not in um or ' ' in p[0] or (' ' in p[1]):
            continue
        lemma, form = (p[0].lower(), p[1].lower())
        if form in corpus_words or lemma in lemma_scope:
            pos, feat = um[p[2]]
            vote[form, lemma, pos, feat].add('UniMorph')
    for line in (SRC / 'agid_infl.txt').open(encoding='latin-1'):
        m = re.match("^([A-Za-z']+) ([VN])(\\??): (.*)$", line.strip())
        if not m or m.group(3):
            continue
        lemma, pos, rest = (m.group(1).lower(), m.group(2), m.group(4))
        groups = []
        for g in rest.split(' | '):
            forms = []
            for ent in g.split(', '):
                ent = re.sub('\\{.*?\\}', '', ent).strip()
                toks = ent.split()
                if not toks:
                    continue
                w = toks[0]
                level = toks[1] if len(toks) > 1 else '0'
                if any((c in w for c in '~<!?')) or not level.startswith(('0', '1')):
                    continue
                forms.append(w.lower())
            groups.append(forms)
        if pos == 'N':
            feats = [('n', '複')]
        elif lemma == 'be':
            continue
        elif len(groups) == 4:
            feats = [('v', '過去'), ('v', '過去分詞'), ('v', '進行'), ('v', '現在三單')]
        elif len(groups) == 3:
            feats = [('v', '過去+過去分詞'), ('v', '進行'), ('v', '現在三單')]
        else:
            continue
        for (pp, feat), forms in zip(feats, groups):
            for form in forms:
                if not (form in corpus_words or lemma in lemma_scope):
                    continue
                if feat == '過去+過去分詞':
                    vote[form, lemma, 'v', '過去'].add('AGID')
                    vote[form, lemma, 'v', '過去分詞'].add('AGID')
                else:
                    vote[form, lemma, pp, feat].add('AGID')
    exc = wn._exception_map
    wn_n = set(wn.all_lemma_names('n'))
    wn_v = set(wn.all_lemma_names('v'))
    wn_exc = {('n', f, l) for f, ls in exc['n'].items() for l in ls}
    wn_exc |= {('v', f, l) for f, ls in exc['v'].items() for l in ls}

    def pos_known(lemma, pos):
        kp = kb_pos.get(lemma, set())
        return pos in kp or lemma in (wn_n if pos == 'n' else wn_v)
    names = defaultdict(list)
    kept = 0
    for (form, lemma, pos, feat), srcs in vote.items():
        s = set(srcs)
        if (pos, form, lemma) in wn_exc:
            s.add('WordNet例外')
        if len(s) < 2 and (not pos_known(lemma, pos)):
            continue
        if feat == '單' and form != lemma:
            continue
        names[form].append({'原形': lemma, '詞性': pos, '形': feat, '來源': sorted(s)})
        kept += 1
    for pos, form, lemma in wn_exc:
        if form in corpus_words and (not any((a['原形'] == lemma and a['詞性'] == pos for a in names.get(form, [])))):
            feat = '複' if pos == 'n' else '過去或過去分詞'
            names[form].append({'原形': lemma, '詞性': pos, '形': feat, '來源': ['WordNet例外']})
    nouns, verbs = ({}, {})
    same = set()
    for form, ans in names.items():
        for a in ans:
            if a['詞性'] == 'n':
                if a['形'] == '複' and form == a['原形']:
                    same.add(form)
                if a['形'] == '單':
                    continue
                nouns.setdefault(form, [])
                if a['原形'] not in [x['原形'] for x in nouns[form]]:
                    nouns[form].append({'原形': a['原形'], '數': '複', '來源': a['來源']})
            else:
                if a['形'] == '原形':
                    continue
                verbs.setdefault(form, [])
                verbs[form].append({'原形': a['原形'], '形': a['形'], '來源': a['來源']})
    for form in list(nouns):
        nouns[form] = [x for x in nouns[form] if not (x['原形'] == form and form not in same)]
        if not nouns[form]:
            del nouns[form]
    scope = corpus_words | lemma_scope
    base_n = sorted((w for w in scope if pos_known(w, 'n') and w.isalpha()))
    base_v = sorted((w for w in scope if pos_known(w, 'v') and w.isalpha()))
    out = {'_meta': {'說明': '語形表：詞形→原形＋數／時態形。執行期 還原.py 只讀這份。名詞表 form→[{原形,數,來源}]；動詞表 form→[{原形,形(過去/過去分詞/進行/現在三單),來源}]；單複同形；名詞原形、動詞原形清單。', '建立': 'Claude 子代理（語形還原）2026-11-25；建語形表.py', '依據': '、21:09「應該早就有人做好了…找找看」', '來源': {'UniMorph English': 'https://github.com/unimorph/eng（eng 檔，sha256 20a191ce…；CC BY-SA 3.0，衍生資料需同授權並署名）', 'AGID': 'Automatically Generated Inflection Database 2016.01.19，Kevin Atkinson，http://wordlist.aspell.net（授權見 來源/agid_README.txt）', 'WordNet': 'Princeton WordNet 3.0 noun.exc／verb.exc（WordNet License）'}, '收錄條件': '兩個來源同意，或一個來源＋原形在 基礎詞.json／WordNet 有該詞性；AGID 標 ~<!? 或變體級 ≥2 的不收', '範圍': '四庫開發題（GSM8K train 排除盲測、SVAMP、ASDiv、MAWPS）出現的詞形＋基礎詞／詞分類庫詞的全部詞形'}, '名詞': dict(sorted(nouns.items())), '動詞': dict(sorted(verbs.items())), '單複同形': sorted(same), '名詞原形': base_n, '動詞原形': base_v}
    (HERE / '語形表.json').write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding='utf-8')
    print('名詞形', len(nouns), '動詞形', len(verbs), '單複同形', len(same), '名詞原形', len(base_n), '動詞原形', len(base_v), '語料詞', len(corpus_words))
if __name__ == '__main__':
    main()
