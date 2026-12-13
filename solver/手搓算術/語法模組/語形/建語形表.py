# -*- coding: utf-8 -*-
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
KB = HERE.parent / '知識庫' / '基礎詞.json'
LIB = HERE.parent / '詞分類' / '庫.json'
import nltk
nltk.data.path.insert(0, '__internal__/nltk_data')
from nltk.corpus import wordnet as wn
import 還原 as R
WORD = re.compile('[A-Za-z]+')
SAME_NOUN = ['fish', 'sheep', 'deer', 'moose', 'salmon', 'trout', 'cod', 'tuna', 'shrimp', 'swine', 'bison', 'aircraft', 'series', 'species', 'offspring', 'squid', 'elk']
SAME_VERB = ['put', 'cut', 'cost', 'set', 'hit', 'let', 'hurt', 'quit', 'shut', 'spread', 'bet', 'bid', 'burst', 'cast', 'read', 'split', 'upset', 'broadcast', 'forecast', 'fit', 'rid', 'shed', 'slit', 'thrust', 'beat']
EXTRA_NOUN = {'people': ['person']}
INDEP = {'clothes': {'數': '複', '也可是': []}, 'news': {'數': '單', '也可是': []}, 'glasses': {'數': '複', '也可是': ['glass']}, 'scissors': {'數': '複', '也可是': []}, 'pants': {'數': '複', '也可是': []}, 'trousers': {'數': '複', '也可是': []}, 'jeans': {'數': '複', '也可是': []}, 'shorts': {'數': '複', '也可是': []}, 'goods': {'數': '複', '也可是': []}, 'savings': {'數': '複', '也可是': []}, 'earnings': {'數': '複', '也可是': []}, 'belongings': {'數': '複', '也可是': []}, 'pajamas': {'數': '複', '也可是': []}, 'binoculars': {'數': '複', '也可是': []}, 'tongs': {'數': '複', '也可是': []}, 'mathematics': {'數': '單', '也可是': []}, 'physics': {'數': '單', '也可是': []}, 'economics': {'數': '單', '也可是': []}}

def pp_split(lemma, forms):
    forms = sorted(set(forms))
    out = {}
    rest = []
    for f in forms:
        if f.endswith('ing'):
            out[f] = '進行'
        elif f.endswith('s') and (not f.endswith('ss')) and f[:-1].startswith(lemma[:2]) and (len(forms) > 2) and f.endswith(('es', 's')) and (f in (lemma + 's', lemma + 'es')):
            out[f] = '現在三單'
        else:
            rest.append(f)
    if len(rest) == 2:
        a, b = rest

        def ppish(x, y):
            return x.endswith('n') and (not y.endswith('n')) or ('u' in x and 'a' in y and ('u' not in y))
        if ppish(a, b):
            out[a], out[b] = ('過去分詞', '過去')
        elif ppish(b, a):
            out[b], out[a] = ('過去分詞', '過去')
        else:
            out[a] = out[b] = '過去或過去分詞'
    else:
        for f in rest:
            out[f] = '過去或過去分詞'
    return out

def main():
    corpus = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    words = set()
    for texts in corpus.values():
        for t in texts:
            words.update((w.lower() for w in WORD.findall(t)))
    kb = json.loads(KB.read_text(encoding='utf-8'))['詞']
    lib = json.loads(LIB.read_text(encoding='utf-8'))
    libw = set()
    for k, v in lib.items():
        if k != '_meta' and isinstance(v, dict):
            libw.update((x.lower() for x in v if x.isalpha()))
    verbish = {'given', 'let', 'lets', 'assume', 'suppose', 'double', 'triple', 'like', 'past'}
    func = sorted((w.lower() for w, v in kb.items() if v.get('分類') == '功能詞' and w.isalpha() and (w.lower() not in verbish)))
    kb_n = {w.lower() for w, v in kb.items() if 'n' in v.get('詞性', []) and w.isalpha()}
    kb_v = {w.lower() for w, v in kb.items() if 'v' in v.get('詞性', []) and w.isalpha()}
    wn_n = {w for w in wn.all_lemma_names('n') if w.isalpha()}
    wn_v = {w for w in wn.all_lemma_names('v') if w.isalpha()}
    exc = wn._exception_map
    n_exc = {f: sorted(set(ls)) for f, ls in exc['n'].items() if f.isalpha()}
    n_exc.update(EXTRA_NOUN)
    by_lemma = {}
    for f, ls in exc['v'].items():
        if f.isalpha():
            for l in ls:
                by_lemma.setdefault(l, []).append(f)
    v_exc = {}
    for l, fs in by_lemma.items():
        for f, form in pp_split(l, fs).items():
            v_exc.setdefault(f, []).append({'原形': l, '形': form})
    scope = words | kb_n | kb_v | libw
    cand_n, cand_v = (set(scope), set(scope))
    for w in words:
        cand_n.update((l for l, _ in R.規則名詞(w)))
        cand_v.update((l for l, _ in R.規則動詞(w)))
    base_n = sorted((w for w in cand_n if w in wn_n or w in kb_n))
    base_v = sorted((w for w in cand_v if w in wn_v or w in kb_v))
    out = {'_meta': {'段': '第一段：常見規則＋WordNet 例外表＋助動詞（ 分兩段）', '建立': 'Claude 子代理（語形還原）2026-11-25；建語形表.py', '來源': 'Princeton WordNet 3.0 noun.exc／verb.exc 與詞目清單（WordNet License：可使用、複製、修改、散布，需保留版權聲明）；基礎詞.json；單複同形／原形同過去兩張小表為常識手寫', '過去分詞': 'verb.exc 不分過去／過去分詞；同一原形兩個形時，-n/-en 或 u 母音者標過去分詞（eaten/begun），其餘標過去；只有一個形標「過去或過去分詞」由助動詞定', '原形範圍': '四庫開發題（GSM8K train 排除盲測、SVAMP、ASDiv、MAWPS）詞與其去尾候選＋基礎詞＋詞分類庫，限 WordNet／基礎詞有該詞性者'}, '名詞例外': dict(sorted(n_exc.items())), '動詞例外': dict(sorted(v_exc.items())), '單複同形': SAME_NOUN, '獨立名詞': INDEP, '原形同過去': SAME_VERB, '功能詞': func, '名詞原形': base_n, '動詞原形': base_v}
    (HERE / '語形表.json').write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding='utf-8')
    print('名詞例外', len(n_exc), '動詞例外', len(v_exc), '名詞原形', len(base_n), '動詞原形', len(base_v), '功能詞', len(func), '語料詞', len(words))
if __name__ == '__main__':
    main()
