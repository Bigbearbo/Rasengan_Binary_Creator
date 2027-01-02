# -*- coding: utf-8 -*-
from functools import lru_cache
from 基本.共用 import 表

def _大(t) -> bool:
    return t.text[:1].isupper() and t.text.isalpha() and (len(t.text) > 1)

def _是數(t) -> bool:
    return t.pos_ == 'NUM' or t.like_num

def _量詞(t, 種=('時間', '度量')) -> bool:
    from 基本.共用 import 主型
    return t.text.isalpha() and t.text.islower() and (t.text in ('times', 'time') or 主型(t) in 種)

def 名字後面的說明(原):
    for t in 原[:-6]:
        if _大(t) and t.i and (原[t.i - 1].pos_ == 'VERB') and (原[t.i + 1].text == ',') and (原[t.i + 2].text.lower() in ('his', 'her', 'their')) and (原[t.i + 3].pos_ == 'NOUN') and (原[t.i + 4].text == ',') and _是數(原[t.i + 5]):
            i = t.i
            return ({i + 1: (i, 'punct', 'PUNCT', ','), i + 2: (i + 3, 'poss', 'PRON', 'PRP$'), i + 3: (i, 'appos', 'NOUN', 'NN'), i + 4: (i, 'punct', 'PUNCT', ',')}, {})
    return None

def 數字和單位(原):
    for t in 原[:-3]:
        if _是數(t) and 原[t.i + 1].text == '-' and _量詞(原[t.i + 2], ('時間', '度量', '錢')) and (原[t.i + 3].text != '-') and (原[t.i + 3].pos_ in ('NOUN', 'ADJ')) and (原[t.i + 3].text.lower() not in ('old', 'long', 'wide', 'tall', 'high', 'deep')) and (not t.whitespace_):
            i = t.i
            return ({i: (i + 2, 'nummod', 'NUM', 'CD'), i + 1: (i + 2, 'punct', 'PUNCT', 'HYPH'), i + 2: (('名', i + 3), 'compound', 'NOUN', 'NN')}, {})
    return None

def 一次多少(原):

    def 段(i):
        if not (i + 3 < len(原) and _是數(原[i]) and _量詞(原[i + 1]) and (原[i + 2].text.lower() in ('per', 'a', 'an', 'each', 'every')) and _量詞(原[i + 3], ('時間',)) and (原[i + 3].tag_ != 'NNS')):
            return None
        return {i + 2: (i + 1, 'prep', 'ADP', 'IN'), i + 3: (i + 2, 'pobj', 'NOUN', 'NN')} if 原[i + 2].text.lower() == 'per' else {i + 2: (i + 3, 'det', 'DET', 'DT'), i + 3: (i + 1, 'npadvmod', 'NOUN', 'NN')}
    for t in 原[:-7]:
        if (一 := 段(t.i)) is None:
            continue
        後 = t.i + 4 + (原[t.i + 4].text == ',')
        if (二 := 段(後)) is None or (後 + 4 < len(原) and (not (原[後 + 4].is_punct or 原[後 + 4].pos_ in ('ADP', 'SCONJ', 'CCONJ', 'PART')))):
            continue
        逗 = {t.i + 4: (('動', t.i + 1), 'punct', 'PUNCT', ',')} if 後 == t.i + 5 else {}
        return (一 | 逗 | {後: (後 + 1, 'nummod', 'NUM', 'CD'), 後 + 1: (('動', t.i + 1), 'npadvmod', 'NOUN', 'NNS')} | 二, {})
    return None

def 人的名單(原):
    k = next((t.i for t in 原[1:-1] if t.text.lower() == 'and' and _大(原[t.i + 1])), None)
    if k is None:
        return None
    們, i, 逗 = ([k + 1], k - 1, 原[k - 1].text == ',')
    i -= 逗
    while i >= 0 and _大(原[i]):
        們.insert(0, i)
        if i < 2 or 原[i - 1].text != ',':
            break
        i -= 2
    if len(們) > 2 and 們[0] == 1 and (原[0].pos_ in ('ADP', 'SCONJ')):
        們.pop(0)
    if len(們) < 3 or (not 逗 and 們[0] and (原[們[0] - 1].pos_ == 'ADP')) or (們[-1] + 1 < len(原) and (_大(原[們[-1] + 1]) or 原[們[-1] + 1].text == "'s")):
        return None
    前, 後 = (原[們[0] - 1] if 們[0] else None, 原[們[-1] + 1] if 們[-1] + 1 < len(原) else None)
    if 前 is not None and (_大(前) or 前.pos_ == 'NOUN' or 前.text.lower() == 'that') or (後 is not None and 後.pos_ in ('PRON', 'NOUN')):
        return None
    頭 = 們[0]
    return ({j: (頭, 'punct', 'PUNCT', ',') if 原[j].text == ',' else (頭, 'conj', 'PROPN', 'NNP') for j in range(頭 + 1, k)}, {})

def _一項(原, i):
    if not (i < len(原) and (_是數(原[i]) or 原[i].text.lower() in ('a', 'an'))):
        return None
    j = i + 1
    while j < len(原) and 原[j].pos_ in ('ADJ', 'NOUN') and 原[j].text.isalpha() and (not _大(原[j])):
        j += 1
    if j == i + 1 or 原[j - 1].pos_ != 'NOUN':
        return None
    頭 = j - 1
    if j + 1 < len(原) and 原[j].text.lower() == 'of' and (原[j + 1].pos_ == 'NOUN'):
        j += 2
    return (頭, j)

def 東西的名單(原):
    for t in 原:
        if t.i and (原[t.i - 1].pos_ in ('ADJ', 'NUM', 'DET') or 原[t.i - 1].text == ','):
            continue
        項, i = ([], t.i)
        while (一 := _一項(原, i)) is not None:
            項.append((i, *一))
            i = 一[1]
            if i + 1 < len(原) and 原[i].text == ',':
                i += 1
            if i + 1 < len(原) and 原[i].text.lower() == 'and':
                if (末 := _一項(原, i + 1)) is not None:
                    項.append((i + 1, *末))
                break
            if 原[i - 1].text != ',':
                break
        if len(項) < 3 or 原[項[-1][0] - 1].text.lower() != 'and' or (項[-1][2] < len(原) and (not (原[項[-1][2]].is_punct or 原[項[-1][2]].pos_ in ('ADP', 'SCONJ')))):
            continue
        首, 拿 = (項[0][1], {})
        for 起, 頭, 迄 in 項[1:-1]:
            for j in range(起, 迄):
                拿[j] = (首, 'conj', 'NOUN', 原[j].tag_) if j == 頭 else (頭, 'nummod', 'NUM', 'CD') if j == 起 and _是數(原[j]) else (頭, 'det', 'DET', 'DT') if j == 起 else (頭, 'amod' if 原[j].pos_ == 'ADJ' else 'compound', 原[j].pos_, 原[j].tag_) if j < 頭 else (頭, 'prep', 'ADP', 'IN') if j == 頭 + 1 else (頭 + 1, 'pobj', 'NOUN', 原[j].tag_)
        拿 |= {j: (首, 'punct', 'PUNCT', ',') for j in range(項[0][2], 項[-1][0] - 1) if j not in 拿}
        return (拿, {})
    return None

def 兩個人(原):
    import 句子成分
    for t in 原[1:-1]:
        甲, 乙 = (原[t.i - 1], 原[t.i + 1])
        if t.text.lower() != 'and' or not (_大(甲) and _大(乙) and 句子成分.是人名(甲.text, 原.text) and 句子成分.是人名(乙.text, 原.text)):
            continue
        前, 後 = (原[甲.i - 1] if 甲.i else None, 原[乙.i + 1] if 乙.i + 1 < len(原) else None)
        if 前 is not None and (_大(前) and 甲.i > 1 or 前.text in (',', 'and', '&', "'s") or 前.pos_ in ('NOUN', 'ADJ')) or 後 is None or _大(後) or (後.text in ("'s", "'", 'and', '&', '-')) or (後.pos_ in ('NOUN', 'PROPN')):
            continue
        if 乙.head == 甲 and 乙.dep_ == 'conj' and (not (前 is not None and 前.text.lower() == 'for' and (後.text.lower() == 'to'))):
            continue
        if 前 is not None and 前.text.lower() == 'both':
            continue
        if 前 is not None and any((x.pos_ == 'VERB' for x in 原[:甲.i])) and (後.pos_ in ('VERB', 'AUX')):
            continue
        return ({t.i: (甲.i, 'cc', 'CCONJ', 'CC'), 乙.i: (甲.i, 'conj', 'PROPN', 'NNP')}, {甲.i: ('Kids' if 甲.i == 0 else 'kids', 'PROPN', 'NNP')})
    return None

def 合起來的名詞(原):
    import 詞形
    from 詞網帳 import wn
    for t in 原[1:-1]:
        前, 後 = (原[t.i - 1], 原[t.i + 1])
        if t.pos_ == 'VERB' and 前.text.isalpha() and 前.text.islower() and 後.text.islower() and (後.pos_ in ('VERB', 'AUX') or 後.tag_ == 'VBP' or (後.dep_ != 'ROOT' and 詞形.查動詞(後.text) and (not wn.synsets(後.text, 'n')))) and wn.synsets(f'{前.text}_{詞形.幹(t.text) or t.text}', 'n'):
            多 = (詞形.幹(t.text) or t.text) != t.text
            return ({前.i: (t.i, 'compound', 'NOUN', 'NN')}, {t.i: ('toys' if 多 else 'toy', 'NOUN', 'NNS' if 多 else 'NN')})
    return None

def 被當成名詞的動詞(原):
    import 詞形
    from 詞網帳 import wn
    for t in 原[1:]:
        前 = 原[t.i - 1]
        if t.pos_ in ('NOUN', 'ADJ', 'PROPN') and t.text.islower() and (前.tag_ == 'NNS' or 前.text == 'more') and (查 := 詞形.查動詞(t.text)) and (查['原形'] == t.text) and (not wn.synsets(t.text, 'n')) and (not wn.synsets(t.text, 'a')) and (過 := 詞形.動詞變化(t.text).get('過')) and (過 != t.text):
            return ({}, {t.i: (過, 'VERB', 'VBP')})
    return None

def _好幾(t) -> bool:
    import 數
    n = 數.取值(t.text.lower()) if _是數(t) and t.text.replace('-', '').isalnum() else None
    return n is not None and n >= 2 and (n.denominator == 1) and (not (t.i and t.nbor(-1).text in ('$', '-', '/', '.')))

def _這段(原, i: int) -> list:
    出 = []
    for t in 原[i:]:
        if t.is_punct or t.text.lower() in ('and', 'but', 'while', 'so'):
            break
        出.append(t)
    return 出

@lru_cache(maxsize=4096)
def _平常是(字: str, 原形: str) -> tuple:
    from 詞網帳 import wn
    次 = lambda 詞, 性們: sum((l.count() for 性 in 性們 for 義 in wn.synsets(詞, 性) for l in 義.lemmas() if l.name().lower() == 詞))
    return (次(原形, 'v'), 次(字, 'n'), 次(字, 'as'))

def _能當動作(t) -> bool:
    import 詞形
    from 基本 import 換寫
    查 = 詞形.查動詞(t.text) if t.text.isalpha() and t.text.islower() else None
    if not 查 or 查['原形'] in ('be', 'have', 'do') or t.text == 'left' or (查['形'] not in ('原', '過')) or (t.tag_ == 'NNS') or 換寫.單複同形的(t.text):
        return False
    動, _, 樣 = _平常是(t.text, 查['原形'])
    return 動 > 樣

def 數後面是動作(原):
    import 詞形
    是多 = lambda t: t.pos_ in ('NOUN', 'PROPN', 'VERB') and t.text.isalpha() and ((詞形.幹(t.text) or t.text) != t.text)
    一群裡 = 原[0].text.lower() in ('in', 'of', 'out', 'among') and any((t.text == ',' for t in 原))
    for t in 原[:-2]:
        連 = t.i > 1 and 原[t.i - 1].text == '-' and _是數(原[t.i - 2]) and _是數(t) and 原[t.i - 2].text.isalpha()
        頭 = t.i - 2 if 連 else t.i
        後, 前 = (原[t.i + 1], 原[頭 - 1].text.lower() if 頭 else '')
        if not (連 or _好幾(t)) or not (頭 == 0 or 前 in (',', 'and', 'but', 'while', 'then', 'other', 'all', ';')) or 原[t.i + 2].text == '-' or (not _能當動作(後)) or (t.dep_ == 'nsubj' and t.head.i == 後.i):
            continue
        段 = _這段(原, t.i + 2)
        if any((x.tag_ in ('VBZ', 'VBP', 'VBD', 'MD') and x.i > t.i + 2 for x in 段)):
            continue
        查 = 詞形.查動詞(後.text)
        if 段 and 是多(段[0]) and (not 一群裡) and (後.pos_ == 'ADJ' and 後.head.i == 段[0].i or _平常是(後.text, 查['原形'])[1] or 後.text == 詞形.動詞變化(查['原形']).get('分')):
            continue
        return ({頭: (t.i, 'compound', 'NUM', 'CD'), 頭 + 1: (t.i, 'punct', 'PUNCT', 'HYPH')} if 連 else {}, {t.i: ('They' if 頭 == 0 else 'they', 'NUM', 'CD')})
    return None

def 好幾個在做(原):
    for t in 原[2:-1]:
        if t.i > 4 and t.tag_ == 'NN' and _能當動作(t) and (原[t.i - 1].tag_ == 'NN') and (原[t.i - 2].text.lower() in ('each', 'every', 'the', 'a', 'an')) and (原[t.i - 3].pos_ == 'ADP') and (原[t.i - 4].tag_ == 'NNS') and _是數(原[t.i - 5]) and 原[t.i + 1].is_punct and (not any((x.pos_ in ('VERB', 'AUX') for x in [*原[next((k + 1 for k in range(t.i - 1, -1, -1) if 原[k].is_punct), 0):t.i - 5], *_這段(原, t.i)]))):
            return ({}, {t.i: ('arrived', 'VERB', 'VBP')})
        if t.pos_ == 'VERB' or not _能當動作(t) or (原[t.i - 1].tag_ != 'NNS' and 原[t.i - 1].pos_ != 'VERB') or (not _好幾(原[t.i - 2])) or _量詞(原[t.i - 1], ('時間', '度量', '錢')) or (not (原[t.i + 1].is_punct or 原[t.i + 1].pos_ in ('ADP', 'ADV'))):
            continue
        起 = next((k + 1 for k in range(t.i - 1, -1, -1) if 原[k].is_punct), 0)
        if any((x.tag_ in ('VBZ', 'VBP', 'VBD', 'MD') for x in [*原[起:t.i - 1], *_這段(原, t.i + 1)])):
            continue
        return ({}, {t.i: ('arrive', 'VERB', 'VBP')})
    return None

def 好幾個的名詞(原):
    for t in 原[:-2]:
        一, 二 = (原[t.i + 1], 原[t.i + 2])
        if _好幾(t) and 一.tag_ == 'NN' and (二.tag_ == 'VBZ') and 二.text.islower() and (二.text not in ('is', 'has', 'was', 'does')):
            return ({一.i: (二.i, 'compound', 'NOUN', 'NN')}, {二.i: ('toys', 'NOUN', 'NNS')})
    return None

def 量後面的方向(原):
    from 走不同方向 import 方向的字
    for t in 原[1:-1]:
        量 = _量詞(原[t.i - 1], ('度量',)) and t.i > 1 and _是數(原[t.i - 2])
        if t.pos_ in ('NOUN', 'PROPN', 'ADJ') and (量 and t.text in 方向的字() and (原[t.i + 1].pos_ not in ('NOUN', 'PROPN')) or (t.text == 'inclusive' and _是數(原[t.i - 1]))):
            return ({}, {t.i: ('away', 'ADV', 'RB')})
    return None

def 幾號(原):
    k = next((t.i for t in 原[1:-1] if t.text.lower() == 'number' and t.text.islower() and _是數(原[t.i + 1]) and 原[t.i + 1].text.isdigit() and 原[t.i - 1].text.isalpha() and 原[t.i - 1].text.islower() and (原[t.i - 1].pos_ == 'NOUN')), None)
    return None if k is None else ({k: (k - 1, 'appos', 'NOUN', 'NN')}, {})

def 漲跌的動詞(原):
    import 詞形
    from 概念.升降 import _往哪
    for t in 原[1:-2]:
        if t.tag_ in ('NNS', 'NN') and t.text.islower() and t.text.endswith('s') and (原[t.i + 1].text == 'by') and (原[t.i + 2].pos_ == 'NUM' or 原[t.i + 2].text == '$') and (原[t.i - 1].pos_ in ('NOUN', 'NUM')) and (not any((x.pos_ in ('VERB', 'AUX') and x.tag_ not in ('VBN', 'VBG') for x in 原[:t.i]))) and (查 := 詞形.查動詞(t.text)) and _往哪(查['原形'], '') and (過 := 詞形.動詞變化(查['原形']).get('過')):
            return ({}, {t.i: (過, 'VERB', 'VBZ')})
    return None

def 被當成動詞的名詞(原):
    import 詞形
    for t in 原[1:-1]:
        每 = 原[t.i - 1].text.lower() in ('each', 'every')
        if t.pos_ == 'VERB' and t.text.islower() and (每 or 原[t.i - 1].pos_ in ('NUM', 'DET')) and (原[t.i + 1].text.lower() in ('is', 'are', 'was', 'were', 'has', 'have', 'had') or (每 and 原[t.i + 1].tag_ == 'VBZ')) and (t.i == 1 or 原[t.i - 2].text in (',', 'and')):
            多 = 原[t.i + 1].text.lower() in ('are', 'were', 'have') or (詞形.幹(t.text) or t.text) != t.text
            return ({}, {t.i: ('toys' if 多 else 'toy', 'NOUN', 'NNS' if 多 else 'NN')})
    return None

def 除了(原):
    k = next((t.i for t in 原[:-2] if t.text.lower() == 'all' and 原[t.i + 1].text.lower() in ('but', 'except') and (原[t.i + 2].pos_ == 'NUM' or 原[t.i + 2].text == '$')), None)
    return None if k is None else ({j: (j + 1, 'advmod', 'SCONJ', 'WRB') for j in (k, k + 1)}, {})

def 看成什麼(原):
    k = next((t.i for t in 原[1:-2] if t.tag_ == 'VBN' and t.lemma_.lower() in 表()['看成的動作'] and (原[t.i - 1].text.lower() in ('is', 'are', 'was', 'were')) and (原[t.i + 1].text.lower() == 'as') and (原[t.i + 2].pos_ in ('NOUN', 'ADJ') or 原[t.i + 2].tag_ == 'VBN' or 原[t.i + 2].text.lower() in ('a', 'an'))), None)
    return None if k is None else ({j: (('動', k + 2) if j == k else k, 'advmod', 'SCONJ', 'WRB') for j in (k, k + 1)}, {})

def 不肯做(原):
    k = next((t.i for t in 原[1:-2] if t.text.lower() in 表()['就是沒做的動作'] and t.tag_ in ('VBP', 'VBZ', 'VBD', 'VB') and (原[t.i + 1].text.lower() == 'to') and (原[t.i + 2].tag_ == 'VB') and (t.i + 3 == len(原) or 原[t.i + 3].is_punct) and (not any((c.dep_ in ('aux', 'neg') for c in t.children)))), None)
    return None if k is None else ({}, {k: ({'VBZ': 'does', 'VBD': 'did'}.get(原[k].tag_, 'do'), 'AUX', 原[k].tag_), k + 1: ('not', 'PART', 'RB')})

def 動作後面的錢(原):
    for t in 原[1:-2]:
        錢 = 原[t.i + 2]
        if t.tag_ == 'VBD' and t.text.lower() != 'spent' and (原[t.i + 1].text == '$') and (錢.pos_ == 'NUM') and (錢.dep_ == 'npadvmod') and (錢.head.i == t.i) and (not any((c.dep_ in ('dobj', 'dative', 'prt') for c in t.children))) and any((c.dep_ == 'nsubj' and (c.text.lower() in ('he', 'she', 'they', 'i', 'we', 'you') or c.pos_ == 'PROPN') for c in t.children)):
            return ({}, {t.i: ('spent', 'VERB', 'VBD')})
    return None

def 以前(原):
    k = next((t.i for t in 原[1:-2] if t.text.lower() == 'used' and 原[t.i + 1].text.lower() == 'to' and (原[t.i + 2].tag_ == 'VB') and (原[t.i - 1].lemma_ not in ('be', 'get'))), None)
    return None if k is None else ({j: (j + 1, 'advmod', 'SCONJ', 'WRB') for j in (k, k + 1)}, {})

def 綁(原, 剖):
    for 列 in sorted(表()['先綁'], key=lambda x: x['先後']):
        if (得 := globals()[列['名']](原)) is not None and (新 := _放回(原, *得, 剖)) is not None:
            return 新
    return None

def _放回(原, 拿掉: dict, 換字: dict, 剖):
    from spacy.tokens import Doc
    from 基本.剖 import _繞圈
    if not 拿掉 and all((原[i].text == 字[0] for i, 字 in 換字.items())):
        return None
    對 = [t.i for t in 原 if t.i not in 拿掉]
    新文 = 剖(''.join(((換字[t.i][0] if t.i in 換字 else t.text) + (' ' if t.i + 1 in 拿掉 and t.i not in 拿掉 and (max(拿掉) + 1 < len(原)) and (not 原[_下一個(t.i, 拿掉)].is_punct) else '' if t.i + 1 in 拿掉 else t.whitespace_) for t in 原 if t.i not in 拿掉)))
    if len(新文) != len(對):
        return None
    回 = {舊: j for j, 舊 in enumerate(對)}

    def 誰(掛):
        if isinstance(掛, int):
            return 掛
        種, i = 掛
        n = 新文[回[i]]
        要 = ('VERB', 'AUX') if 種 == '動' else ('NOUN', 'PROPN')
        找 = [n, *n.ancestors] if 種 == '名' else list(n.ancestors)
        return next((對[x.i] for x in 找 if x.pos_ in 要), None)
    格 = []
    for t in 原:
        if t.i in 拿掉:
            掛, 依, 性, 標 = 拿掉[t.i]
            格.append((誰(掛), 依, 性, 標, t.text if 性 == 'PROPN' else t.lemma_))
        else:
            n = 新文[回[t.i]]
            性, 標 = 換字[t.i][1:] if t.i in 換字 else (n.pos_, n.tag_)
            格.append((對[n.head.i], n.dep_, 性, 標, n.lemma_ if n.text == t.text else t.text if 性 == 'PROPN' else t.lemma_))
    頭 = [x[0] for x in 格]
    if None in 頭 or any((_繞圈(頭, i) for i in range(len(頭)))):
        return None
    return Doc(原.vocab, words=[t.text for t in 原], spaces=[bool(t.whitespace_) for t in 原], heads=頭, deps=[x[1] for x in 格], pos=[x[2] for x in 格], tags=[x[3] for x in 格], lemmas=[x[4] for x in 格])

def _下一個(i: int, 拿掉: dict) -> int:
    return next((j for j in range(i + 1, max(拿掉) + 2) if j not in 拿掉))
