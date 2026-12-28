# -*- coding: utf-8 -*-
from __future__ import annotations

def _能當東西(字: str) -> bool:
    from 基本.查 import 字的用處
    from 詞網帳 import wn
    if '回來' in 字的用處(字):
        return False
    return bool(wn.synsets(字.lower(), 'n')) or not any((wn.synsets(字.lower(), 類) for 類 in 'var'))

def _平常不是東西(字: str) -> bool:
    from 詞網帳 import wn
    return not any((l.count() for x in wn.synsets(字.lower(), 'n') for l in x.lemmas() if l.name().lower() == 字.lower()))

def _原形(字: str) -> str:
    import 詞形
    return 詞形.動詞原形(字.lower()) or ''

def _能當樣子(字: str) -> bool:
    from 詞網帳 import wn
    return bool(wn.synsets(字.lower(), 'a'))

def _有數(t) -> bool:
    return any((c.dep_ == 'nummod' for c in t.children))

def _一頭(t):
    while t.dep_ == 'conj':
        t = t.head
    return t

def _句首一串(文) -> dict:
    做 = next((t for t in 文 if t.pos_ in ('VERB', 'AUX')), None)
    if 做 is None or not any((t.text.lower() == 'and' for t in 文[:做.i])):
        return {}
    段們, 這 = ([], [])
    for t in 文[:做.i]:
        if t.text == ',' or t.text.lower() == 'and':
            段們, 這 = (段們 + [這] if 這 else 段們, [])
        else:
            這 = [*這, t]
    段們.append(這)
    都有數 = all((段 and 段[0].pos_ == 'NUM' for 段 in 段們))
    if 都有數:
        段們 = [段[:next((k for k, t in enumerate(段) if t.text.lower() == 'of'), len(段))] for 段 in 段們]
    頭們 = [next((t for t in reversed(段) if t.pos_ in ('NOUN', 'PROPN') and len(t.text) > 1), None) for 段 in 段們 if 段]
    if len(頭們) < 3 or len(頭們) != len(段們) or any((h is None or 段[-1].i - h.i > 1 for h, 段 in zip(頭們, 段們))) or any((t.pos_ in ('ADP', 'PRON', 'ADV', 'SCONJ', 'PART') or (t.pos_ == 'NUM' and t.i < h.i and (not 都有數)) for h, 段 in zip(頭們, 段們) for t in 段)):
        return {}
    if len({段[0].text.lower() if 段[0].pos_ == 'DET' else '' for 段 in 段們} - {'a', 'an'}) + any((段[0].text.lower() in ('a', 'an') for 段 in 段們)) > 1:
        return {}
    首 = 頭們[0]
    接 = 首.dep_ if 首.head == 做 and 首.dep_ in ('nsubj', 'nsubjpass') else next((h.dep_ for h in 頭們 if h.dep_ == 'nsubjpass'), 'nsubj')
    return {首.i: (做.i, 接)} | {h.i: (首.i, 'conj') for h in 頭們[1:]} | {t.i: (首.i, 'cc') for t in 文[首.i:做.i] if t.text.lower() == 'and'}

def _同類(文) -> tuple:
    from 基本.共用 import 是人, 是時間
    都是日子 = lambda *們: all((x.pos_ == 'PROPN' and 是時間(x) for x in 們))
    改, 性 = ({}, {})
    for t in 文:
        物, 前 = (t.head, 文[t.i - 1] if t.i else None)
        緊 = 前 is not None and (前.dep_ == 'cc' or 前.text == ',')
        光 = not any((c.dep_ not in ('punct', 'cc', 'conj') for c in t.children))
        原樣 = t.pos_ == 'VERB' and t.tag_ == 'VB' and (t.text.lower() == t.lemma_) and (not any((c.dep_ in ('aux', 'nsubj', 'dobj', 'advmod', 'neg') for c in t.children)))
        前動 = next((x for x in reversed(文[:t.i]) if x.pos_ == 'VERB' and x.tag_ in ('VBD', 'VBZ', 'VBN')), None)
        if t.dep_ == 'conj' and 緊 and (物.pos_ in ('NOUN', 'PROPN')) and (物.i < t.i) and (t.pos_ in ('ADJ', 'INTJ', 'ADV') and 光 or 原樣) and _能當東西(t.text) or (t.dep_ == 'conj' and t.pos_ == 'PROPN' and t.text.islower() and (物.pos_ == 'NOUN')):
            性[t.i] = ('NOUN', 'NN', t.text.lower())
            改 |= {c.i: (前動.i, 'prep') for c in t.children if c.dep_ == 'prep' and 原樣 and (前動 is not None)}
        if t.dep_ == 'conj' and 緊 and 原樣 and (物.pos_ == 'VERB') and (物.tag_ in ('VBD', 'VBZ')) and _能當東西(t.text) and (受 := [x for x in 文[物.i:t.i] if x.pos_ == 'NOUN' and _一頭(x).dep_ == 'dobj' and (_一頭(x).head == 物)]):
            改[t.i], 性[t.i] = ((受[-1].i, 'conj'), ('NOUN', 'NN', t.text.lower()))
            改 |= {c.i: (受[-1].i, 'cc') for c in 物.children if c.dep_ == 'cc' and c.i == t.i - 1} | {c.i: (物.i, 'prep') for c in t.children if c.dep_ == 'prep'}
        if t.dep_ == 'conj' and t.pos_ == 'VERB' and (物.pos_ in ('VERB', 'AUX')) and (物.tag_ == 'VBD') and (t.tag_ == 'VB' and _原形(t.text) not in ('', t.text.lower()) or t.tag_ == 'VBN') and (not any((c.dep_ in ('aux', 'auxpass') for h in (t, 物) for c in h.children))):
            性[t.i] = ('VERB', 'VBD', _原形(t.text) or t.lemma_)
        if t.dep_ == 'conj' and t.pos_ in ('NOUN', 'PROPN') and t.text.islower() and (物.pos_ == 'VERB') and 緊 and 光 and (物.tag_ == 'VB' and _原形(t.text) == t.text or (物.tag_ == 'VBD' and _原形(t.text) not in ('', t.text))):
            性[t.i] = ('VERB', 物.tag_, _原形(t.text))
        if t.dep_ == 'conj' and t.pos_ == 'ADV' and (物.pos_ == 'ADJ') and (_一頭(物).dep_ == 'acomp') and 緊 and 光 and _能當樣子(t.text):
            性[t.i] = ('ADJ', 'JJ', t.text.lower())
        if t.dep_ == 'amod' and t.pos_ == 物.pos_ == 'ADJ' and (物.dep_ == 'acomp') and (t.i + 1 < len(文)) and (文[t.i + 1].text == ',') and (物.i > t.i):
            改[t.i], 改[物.i] = ((物.head.i, 'acomp'), (t.i, 'conj'))
        if t.dep_ == 'conj' and t.pos_ == 'NOUN' and (物.pos_ == 'ADJ') and (_一頭(物).dep_ == 'acomp') and 緊 and 光 and _能當樣子(t.text):
            性[t.i] = ('ADJ', 'JJ', t.text.lower())
        動 = next((x for x in 文[:t.i] if x.pos_ == 'VERB' and x.text == t.text), None) if t.pos_ == 'NOUN' or (t.pos_ == 'VERB' and (not any((c.dep_ == 'aux' or (c.dep_ == 'nsubj' and (not _有數(c))) for c in t.children)))) else None
        接 = next((c for c in reversed(文[動.i:t.i]) if c.dep_ == 'cc'), None) if 動 is not None else None
        if 接 is not None and 前.i > 接.i and (前.pos_ in ('NOUN', 'PROPN')) and (t.i + 1 < len(文)) and (文[t.i + 1].pos_ in ('NUM', 'SYM')) and (_原形(t.text) == 動.lemma_) and ((幾 := next((x for x in 文[t.i + 1:] if x.pos_ == 'NOUN' and _有數(x)), None)) is not None):
            改[t.i], 性[t.i] = ((動.i, 'conj'), ('VERB', 動.tag_, 動.lemma_))
            改[前.i], 改[幾.i], 改[接.i] = ((t.i, 'nsubj'), (t.i, 'dobj'), (動.i, 'cc'))
            改 |= {c.i: (前.i, c.dep_) for c in t.children if 接.i < c.i < 前.i}
            改 |= {c.i: (動.i, 'dobj') for c in t.children if c.dep_ == 'nsubj' and c.i < 接.i}
        if t.dep_ == 'amod' and t.tag_ in ('VBN', 'VBD') and (物.dep_ == 'ROOT') and (物.pos_ == 'NOUN') and (t.i < 物.i) and ((誰 := next((c for c in t.children if c.i == 0 and c.pos_ == 'PROPN' and (c.dep_ in ('npadvmod', 'nsubj', 'compound', 'nmod'))), None)) is not None) and _原形(t.text):
            改[t.i], 改[物.i], 改[誰.i], 性[t.i] = ((t.i, 'ROOT'), (t.i, 'dobj'), (t.i, 'nsubj'), ('VERB', 'VBD', _原形(t.text)))
            改 |= {c.i: (t.i, c.dep_) for c in 物.children if c.dep_ == 'prep' and c.text.lower() != 'of' or (c.dep_ == 'punct' and c.i == len(文) - 1)}
        if t.dep_ == 'nsubj' and t.pos_ == 'NOUN' and (物.pos_ == 'VERB') and (t.i + 1 < len(文)) and (文[t.i + 1].text == ',') and (物.i == t.i + 2) and any((c.dep_ == 'conj' and c.pos_ == 'VERB' for c in 物.children)) and _原形(t.text) and _平常不是東西(t.text) and ((主 := next((c for c in t.children if c.dep_ == 'compound'), None)) is not None):
            改[t.i] = (t.i if 物.dep_ == 'ROOT' else 物.head.i, 物.dep_)
            改[物.i], 改[主.i], 性[t.i] = ((t.i, 'conj'), (t.i, 'nsubj'), ('VERB', 物.tag_, _原形(t.text)))
        if t.dep_ == 'amod' and t.pos_ == 'VERB' and (物.pos_ == 'NOUN') and ((有 := next((c for c in t.children if c.dep_ == 'aux' and c.lemma_ == 'have' and (c.i < t.i)), None)) is not None):
            改[有.i] = (有.i if 物.dep_ == 'ROOT' else 物.head.i, 物.dep_)
            改[物.i], 性[t.i], 性[有.i] = ((有.i, 'dobj'), ('ADJ', 'JJ', t.text.lower()), ('VERB', 有.tag_, 'have'))
            for c in [*t.children, *物.children]:
                if c.dep_ in ('nsubj', 'punct') and c != 有 and (c.i < 有.i or c.i == len(文) - 1):
                    改[c.i] = (有.i, c.dep_)
        if t.dep_ == 'appos' and 物.i < t.i and (文[t.left_edge.i - 1].text == ',') and (都是日子(t, 物) or (t.pos_ == 物.pos_ == 'NOUN' and t.lemma_ == 物.lemma_)) and any((c.dep_ in ('cc', 'conj') for c in (*t.children, *物.children))):
            改[t.i] = (物.i, 'conj')
        if t.dep_ == 'appos' and 緊 and (t.pos_ == 物.pos_ == 'NUM') and (物.i < t.i) and all((x.pos_ == 'NUM' or x.text in (',', 'and') for x in 文[物.i:t.i])):
            改[t.i] = (物.i, 'conj')
        if t.dep_ == 'conj' and 前 is not None and (前.text == ',') and 是人(t) and (not 是時間(t)) and 是時間(_一頭(t)) and ((做 := next((a for a in _一頭(t).ancestors if a.pos_ == 'VERB' and a.i > t.i), None)) is not None) and (not any((c.dep_ in ('nsubj', 'nsubjpass') for c in 做.children))):
            改[t.i] = (做.i, 'nsubj')
        if t.dep_ == 'conj' and t.text.lower() == 'left' and (t.pos_ == 'ADJ') and (物.dep_ == 'acomp') and (物.head.lemma_ == 'be'):
            改[t.i], 性[t.i] = ((物.head.i, 'conj'), ('VERB', 'VBD', 'leave'))
            改 |= {c.i: (物.head.i, 'cc') for c in 物.children if c.dep_ == 'cc' and c.i < t.i}
    改 |= _句首一串(文)
    return (改, 性)

def 看成一類(文):
    from 基本.剖 import _繞圈
    改, 性 = _同類(文)
    頭 = [改.get(t.i, (t.head.i,))[0] for t in 文]
    if not 改 and (not 性) or any((_繞圈(頭, i) for i in range(len(頭)))):
        return 文
    from spacy.tokens import Doc
    return Doc(文.vocab, words=[t.text for t in 文], spaces=[bool(t.whitespace_) for t in 文], heads=頭, deps=[改[t.i][1] if t.i in 改 else t.dep_ for t in 文], pos=[性[t.i][0] if t.i in 性 else t.pos_ for t in 文], tags=[性[t.i][1] if t.i in 性 else t.tag_ for t in 文], lemmas=[性[t.i][2] if t.i in 性 else t.lemma_ for t in 文])

def 一串(t) -> list:
    出 = [t]
    for c in t.children:
        if c.dep_ == 'conj' and (c.pos_ == t.pos_ or all((any((k.dep_ == 'npadvmod' for k in x.children)) for x in (c, t)))):
            出 += 一串(c)
    return 出

def _報(類: str, 項們: list, 編號的: set) -> str:
    from 基本.共用 import 表
    設, 名 = (表()['陣列'], [' '.join([*x['樣'], x['字'], *([str(x['數'])] if x['號'] in 編號的 else [])]).lower() for x in 項們])
    if 類 == '數' or (len({*名}) == 1 and all((x['數'] is not None and x['號'] not in 編號的 for x in 項們))):
        return f"有 {len(項們)} 個數，超過上限 {設['最多幾個數']} 個" if len(項們) > 設['最多幾個數'] else ''
    if len(項們) > 設['最多幾種']:
        return f"有 {len(項們)} 種，超過上限 {設['最多幾種']} 種"
    if 設['名字重複'] == '通報':
        return '；'.join((f'第 {名.index(n) + 1} 個和第 {i + 1} 個都叫 {n}' for i, n in enumerate(名) if 名.index(n) < i))
    return ''

def 陣列們(行們: list) -> list:
    import 螺旋語 as 語
    from 基本.共用 import 表
    卡 = {d['號']: d for 種 in ('詞', '代', '動', '字') for d in 語.取欄(行們, 種)}
    數 = {}
    for d in 語.取欄(行們, '數'):
        數.setdefault(d['跟'], d['值'])
    型 = {d['號']: d['型別'] for d in 語.取欄(行們, '詞')}
    出 = []
    for d in 語.取欄(行們, '並列'):
        們 = [h for h in d['號們'].split('、') if h in 卡]
        if len(們) < 2:
            continue
        類 = d['接什麼']
        if 類 == '東西':
            日 = lambda h: 型.get(h) == '時間' and 卡[h]['原字'].lower().removesuffix('s') in 表()['時間字'] or (h in 數 and any((r['誰'] == h and r['角色'] == '時' for r in 語.取欄(行們, '角'))))
            類 = '人' if all((型.get(h) == '人' for h in 們)) else '日子' if all(map(日, 們)) else '數' if all((h not in 型 and h in 數 for h in 們)) else '東西'
        項 = [{'號': h, '字': 卡[h]['原字'], '數': 數.get(h), '樣': [m['修'] for m in 語.取欄(行們, '修') if m['號'] == h]} for h in 們]
        出.append({'類': 類, '項': 項, '接': d['字'], '位': int(d['位']), '報': _報(類, 項, {n['跟'] for n in 語.取欄(行們, '數') if n['怎麼跟'] == '編號'})})
    return sorted(出, key=lambda x: x['位'])
