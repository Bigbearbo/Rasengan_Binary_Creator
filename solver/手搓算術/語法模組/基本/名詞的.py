# -*- coding: utf-8 -*-
from functools import lru_cache
import 螺旋語 as 語
from 基本.共用 import 主型, 開頭那群, 表, 展, 號, 實, 是人, 是份, 是溫標, 是詞

@lru_cache(maxsize=512)
def _縮寫的全名(字: str) -> str:
    import 換成問的單位
    u = 換成問的單位._單位(字) if len(字) <= 3 else None
    return u.english[0] if u and u.english[0].isascii() and (字.lower() not in u.english) else ''

def _數得出好幾個(t) -> bool:
    if t.tag_ != 'NN' or t.pos_ != 'NOUN' or t.dep_ == 'compound' or (not any((c.dep_ == 'nummod' and c.text.lower() not in ('1', 'one') or c.text.lower() == 'many' for c in t.children))):
        return False
    return 號(t).startswith('動物') and _原形(t) == t.text.lower() or (號(t).startswith('度量') and bool(_縮寫的全名(t.text)))

def 是專名(t) -> bool:
    import 詞形
    return t.pos_ == 'PROPN' and (not (t.text.islower() and 詞形.幹(t.text) not in (None, t.text)))

def _原形(t) -> str:
    import 詞形
    if 號(t).startswith('度量') and (全 := _縮寫的全名(t.text)):
        return 全
    return t.text if 是專名(t) else 詞形.幹(t.text.lower()) or t.lemma_.lower()

def 認詞(句, 文, 行們):
    import 文法部件
    from 基本.剖 import _代號, _是多數
    沒說 = {t.i for t in 文 if (m := _代號.fullmatch(t.text)) and m[1] != '人物' and (_是多數(t) is None)}
    return [語.行('詞', 號(t), 號(t).rstrip('0123456789'), '沒說' if t.i in 沒說 else '單' if t.text.lower() in 表()['一個字的地方'] and any((c.dep_ == 'det' for c in t.children)) else '多' if t.tag_ in ('NNS', 'NNPS') or t.text.lower() in ('people', 'children') or _數得出好幾個(t) or (t.pos_ == 'PROPN' and (not 是專名(t))) else '單', t.text, 'dollar' if t.text == '$' else _原形(t), ' '.join([] if 是專名(t) or t.text == '$' else 文法部件.屬於(_原形(t))), t.idx, '認詞') for t in 文 if 是詞(t)]

def 團體(句, 文, 行們):
    return [語.行('團體', 號(t), 種, '詞網', '團體') for t in 文 if 是詞(t) and t.pos_ == 'NOUN' and (號(t).rstrip('0123456789') in ('地方', '一群人', '東西', '不明')) and (種 := _哪種團體(t.lemma_.lower()))]

@lru_cache(maxsize=4096)
def _哪種團體(字: str) -> str:
    from 詞網帳 import wn
    計 = {}
    for i, 義 in enumerate(wn.synsets(字, 'n')):
        上 = {l for h in 義.closure(lambda x: x.hypernyms()) for l in h.lemma_names()} | set(義.lemma_names())
        種 = next((k for k, 詞們 in 表()['團體往上查'].items() if 上 & set(詞們)), '')
        計[種] = 計.get(種, 0) + sum((l.count() for l in 義.lemmas() if l.name().lower() == 字)) + (i == 0)
    多 = sum(計.values())
    是 = {k: v for k, v in 計.items() if k}
    return max(是, key=是.get) if 多 and sum(是.values()) >= 0.4 * 多 else ''

def 認別的字(句, 文, 行們):
    from 詞網帳 import wn

    def 原(t):
        w = t.text.lower()
        return wn.morphy(w, 'a') or w if t.tag_ in ('JJR', 'JJS', 'RBR', 'RBS') else w

    def 級(t):
        return '比較' if t.tag_ in ('JJR', 'RBR') else '最' if t.tag_ in ('JJS', 'RBS') else ''
    from 基本.小字的 import _寫的
    小 = {*表()['會翻意思的小字'], *表()['分先後的小字'], 'not', "n't", *(w for k in _寫的 for w in 表()['用處'].get(k, ()))} - {'the'}
    範圍字 = {w.split()[-1] if w.split()[-1] not in ('than', 'of', 'to') else w.split()[-2] for 們 in 表()['範圍的說法'].values() for w in 們 if w.split()[-1] not in ('than', 'of', 'to') or len(w.split()) > 1}

    def 用到的(t):
        後 = 文[t.i + 1:t.i + 4]
        return t.text.lower() in 範圍字 and any((k.pos_ in ('NUM', 'SYM') for k in 後)) or (t.text.lower() in ('a', 'an') and bool(t.i) and (t.head.dep_ in ('npadvmod', 'pobj', 'dobj')) and (文[t.i - 1].pos_ in ('NOUN', 'NUM', 'SYM')))
    比 = [t.i for t in 文 if t.text.lower() in ('than', 'as')]

    def 比的字(t):
        return bool(比) and (t.i in 比 or (t.pos_ == 'AUX' and t.i > 比[0] and (not any((c.dep_ in ('acomp', 'attr', 'dobj') for c in t.children)))) or (t.text.lower() == 'that' and t.tag_ in ('WDT', 'WP')))
    return [語.行('字', 號(t), 句[t.idx:t.idx + len(t.text)], 原(t), 級(t), t.idx, '認別的字') for t in 文 if 號(t).startswith('字') and (比的字(t) or 用到的(t) or t.text.lower() in 小 or (t.pos_ not in ('PUNCT', 'DET', 'ADP', 'PART', 'CCONJ', 'SPACE', 'AUX', 'SCONJ')))]

def 代名詞(句, 文, 行們):
    return [語.行('代', 號(t), t.text, 表()['代名詞'][t.text.lower()], t.idx, '代名詞') for t in 文 if 號(t).startswith('代')]

def 修飾(句, 文, 行們):
    有 = {d['號'] for d in 語.取欄(行們, '詞')}
    別的 = [語.行('修', 號(c.head), 'else', c.idx, '修飾') for c in 文 if c.text.lower() == 'else' and c.head.pos_ == 'PRON']
    別的 += [語.行('修', 號(t), c.text.lower(), c.idx, '修飾') for t in 文 if 號(t) in 有 for 中 in t.children if 中.dep_ == 'compound' and 中.i < t.i and (號(中) not in 有) for c in 中.subtree if c != 中 and c.dep_ in ('amod', 'compound') and (c.pos_ in ('ADJ', 'NOUN', 'PROPN')) and (not 是份(c))]
    出 = 別的 + [語.行('修', 號(t), c.text.lower(), c.idx, '修飾') for t in 文 if 號(t) in 有 for c in t.children if (c.dep_ in ('amod', 'compound') or (c.dep_ == 'det' and c.text.lower() in ('this', 'that', 'these', 'those'))) and c.i < t.i and (c.text.lower() not in ('many', 'much', 'own', 'more', 'fewer', 'less', *表()['沒說死的數'])) and (not 是份(c)) and (not (c.i and (c.text.lower() == 'dozen' or (c.text.lower() == 'other' and 文[c.i - 1].text.lower() == 'each'))))] + [語.行('修', 號(實(t)), c.text.lower(), c.idx, '修飾') for t in 文 if 號(t) in 有 for c in t.children if c.text.lower() in ('double', 'triple') and 文[c.i + 1].pos_ == 'NOUN' and (c.dep_ in ('amod', 'compound', 'nmod')) and (c.i + 1 < t.i)] + [語.行('修', 號(t), c.text.lower(), c.idx, '修飾') for t in 文 if 號(t) in 有 for c in t.subtree if c.text.lower() in ('more', 'fewer', 'less') and c.i < t.i and (c.head == t or c.head.head == t)]
    出 += [語.行('修', 號(t), c.text.lower(), c.idx, '修飾') for t in 文 if (t.pos_ == 'NUM' or (t.text.lower() == 'one' and 號(t) not in 有)) and t.dep_ in ('dobj', 'nsubj', 'pobj', 'nsubjpass', 'attr') for c in t.children if c.dep_ == 'amod' and c.i < t.i and (c.text.lower() in ('last', 'first', 'next', 'other', 'remaining') or t.text.lower() == 'one')]
    出 += [語.行('修', 號(實(t)), c.text.lower(), c.idx, '修飾') for t in 文 if t.text.lower() in ('amount', 'number') and 號(實(t)) in 有 and (實(t) != t) for c in t.children if c.text.lower() in ('total', 'same', 'combined', 'equal', *表()['用處']['沒說多少的樣子'])]
    出 += [語.行('修', 號(t), k.text.lower(), k.idx, '修飾') for t in 文 if 號(t) in 有 for c in t.children if c.dep_ == 'amod' and c.tag_ in ('VBN', 'VBG', 'JJ') and (c.i < t.i) for k in c.children if k.i < c.i and k.text.isalpha() and (k.dep_ == 'advmod' and k.text.lower().endswith('ly') or (k.dep_ in ('npadvmod', 'advmod', 'amod') and 文[k.i + 1].text == '-')) and (not 是份(k)) and (主型(k) not in ('時間', '度量', '錢'))]
    出 += [語.行('修', 號(t), c.text.lower(), c.idx, '修飾') for t in 文 if t.pos_ == 'ADJ' and t.dep_ in ('acomp', 'attr', 'oprd', 'conj') for c in t.children if c.dep_ in ('amod', 'npadvmod', 'advmod', 'compound') and c.i < t.i and (c.pos_ == 'ADJ' and c.dep_ == 'amod' or 文[c.i + 1].text == '-') and (c.text.lower() not in ('many', 'much', 'more', 'fewer', 'less')) and (not any((k.dep_ == 'nummod' for k in c.children))) and (not c.like_num)]
    出 += [語.行('修', 號(文[t.i - 1]), t.text.lower(), t.idx, '修飾') for t in 文 if 是溫標(t) and 號(文[t.i - 1]) in 有]
    蓋 = {int(d['位']) for d in 語.取欄(出, '修')}
    for c in 文:
        數字 = next((k for k in c.children if k.dep_ == 'nummod' and k.i < c.i), None) if c.text.lower() in ('more', 'fewer', 'less') else c.head if c.text.lower() in 表()['數的修飾'] else None
        if c.text.lower() in ('more', 'fewer', 'less') and 數字 is None and c.i and (文[c.i - 1].pos_ == 'NUM') and (c.head.pos_ == 'VERB' or c.head == 文[c.i - 1]):
            數字 = 文[c.i - 1]
        if 數字 is not None and 數字.pos_ == 'NUM' and (數字.head.text == '%'):
            數字 = 數字.head
        if 數字 is not None and 號(數字) not in 有 and 是份(數字):
            數字 = 實(數字)
        while 數字 is not None and 號(數字) not in 有 and (數字.pos_ == 'NUM') and (數字.dep_ in ('nummod', 'compound')) and (號(數字.head) in 有):
            數字 = 數字.head
        if 數字 is not None and c.idx not in 蓋 and (號(數字) in 有 or 數字.pos_ == 'NUM'):
            出.append(語.行('修', 號(數字), c.text.lower(), c.idx, '修飾'))
    return list(dict.fromkeys(出))

def 同一個人(句, 文, 行們):
    出 = []
    for t in 文:
        if t.dep_ == 'compound' and t.head.pos_ == 'PROPN' and 是詞(t):
            出.append(語.行('當', 號(t), 號(t.head), '同一個人', '同一個人'))
        elif t.dep_ == 'appos' and t.pos_ == 'PROPN' and 是詞(t) and 是詞(t.head) and (t.head.pos_ != 'PROPN') and 是人(t.head):
            出.append(語.行('當', 號(t.head), 號(t), '同一個人', '同一個人'))
        elif t.dep_ == 'appos' and 是詞(t) and 是詞(t.head) and ('PROPN' in (t.pos_, t.head.pos_)) and 是人(t) and 是人(t.head):
            出.append(語.行('當', 號(t), 號(t.head), '同一個人', '同一個人'))
    return 出

def 名詞後面(句, 文, 行們):
    有 = {d['號'] for d in 語.取欄(行們, '詞')}
    色 = {'to': '到', 'from': '從', 'by': '量', 'for': '到'}
    return [語.行('角', 號(t), 色[c.text.lower()], 號(k), c.text.lower(), '名詞後面') for t in 文 if 號(t) in 有 and t.dep_ not in ('dobj', 'nsubjpass', 'attr') and (not (t.dep_ == 'conj' and next((a for a in t.ancestors if a.dep_ != 'conj'), t).dep_ in ('dobj', 'ROOT'))) for c in t.children if c.dep_ == 'prep' and c.text.lower() in 色 for x in c.children if x.dep_ == 'pobj' for k in 展(x)]

def 裝的(句, 文, 行們):
    from 基本.動作的 import 代替的
    有 = {d['號'] for d in 語.取欄(行們, '詞')}
    滿 = [(主, k) for t in 文 if t.text.lower() in ('full', 'empty') and t.pos_ == 'ADJ' and (t.head.lemma_ == 'be') for 主 in t.head.children if 主.dep_ == 'nsubj' and (號(主) in 有 or 主.pos_ == 'PRON') for c in t.children if c.text.lower() == 'of' for k in c.children if k.dep_ == 'pobj']
    return [語.行('角', 號(主), '內', 號(k), 'of', '裝的') for 主, k in 滿] + [語.行('角', 號(t), '內', 號(k), 'of', '裝的') for t in 文 if 號(t) in 有 and (not 是份(t)) for c in t.children if c.text.lower() == 'of' and (not 代替的(c)) for x in c.children if x.dep_ == 'pobj' for k in 展(x) if k.pos_ != 'PROPN' or k.text.islower()]

def 誰的(句, 文, 行們):
    有 = {d['號'] for d in 語.取欄(行們, '詞')}
    出 = [語.行('角', 號(實(s)), '屬', 號(x), 'belong', '誰的') for v in 文 if v.lemma_ == 'belong' for s in v.children if s.dep_ == 'nsubj' and 號(實(s)) in 有 for c in v.children if c.text.lower() == 'to' for k in c.children if k.dep_ == 'pobj' for x in 展(k)]
    出 += [語.行('角', 號(t), '內', 號(群), 文[0].text.lower(), '誰的') for t in 文 if t.dep_ in ('nsubj', 'nsubjpass') and 號(t).startswith('字') and (not any((c.text.lower() == 'of' for c in t.children))) and ((群 := 開頭那群(t)) is not None)]
    出 += [語.行('角', 號(t.head), '或', 號(c), 'or', '誰的') for t in 文 if t.text.lower() == 'or' and t.dep_ == 'cc' and (號(t.head) in 有) for c in t.head.children if c.dep_ == 'conj' and c.i > t.i and (號(c) in 有)]
    出 += [語.行('角', 號(t.head), '內', 號(x), 'between', '誰的') for t in 文 if t.text.lower() == 'between' and t.dep_ == 'prep' and (t.head.dep_ != 'dobj') and (號(t.head) in 有) for k in t.children if k.dep_ == 'pobj' for x in 展(k if 實(k) == k else next((c for o in k.children for c in o.children if c.dep_ == 'pobj')) if any((c.dep_ == 'pobj' for o in k.children for c in o.children)) else k) if 號(x) in 有]
    for t in 文:
        if 號(t) not in 有:
            continue
        出 += [語.行('角', 號(t), '屬', 號(c), c.text if c.pos_ == 'PRON' else "'s", '誰的') for c in t.children if c.dep_ == 'poss']
        出 += [語.行('角', 號(t), '屬', 號(x), v.text.lower(), '誰的') for h in ([t] if t.head.text.lower() != 'of' else [t, t.head.head]) for v in h.children if v.dep_ == 'relcl' and v.lemma_ in ('have', 'own') for s in v.children if s.dep_ == 'nsubj' and s.tag_ not in ('WDT', 'WP') for x in 展(s)]
        出 += [語.行('角', 號(t), '屬', 號(實(k)), 'of', '誰的') for c in t.children if c.text.lower() == 'of' and (not 是份(t)) for k in c.children if k.dep_ == 'pobj' and k.pos_ == 'PROPN' and (not k.text.islower())]
    return 出
