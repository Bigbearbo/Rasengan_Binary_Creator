# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
import 數詞
import 螺旋語 as 語

@lru_cache(maxsize=1)
def 表() -> dict:
    return json.loads(Path(__file__).with_name('登記.json').read_text(encoding='utf-8'))

def 號(t) -> str:
    return t.doc.user_data['號'][t.i]

def 編號(文):
    出, 幾 = ({}, {})
    for t in 文:
        頭 = '代' if t.text.lower() in 表()['代名詞'] and t.pos_ in ('PRON', 'DET', 'ADJ') else 主型(t) if 是詞(t) else '動' if 是動作(t) else '字'
        幾[頭] = 幾.get(頭, 0) + 1
        出[t.i] = f'{頭}{幾[頭]}'
    文.user_data['號'] = 出
    return 文

def 動的號(號: str) -> bool:
    return bool(re.fullmatch('動\\d+', 號))

def 是動作(t) -> bool:
    return t.pos_ in ('VERB', 'AUX') and t.dep_ not in ('aux', 'auxpass', 'amod', 'compound') and (not 是剩的(t)) and (not 比的是(t)) and (not _重說(t))

def _重說(t) -> bool:
    return t.dep_ == 'relcl' and t.lemma_ == 'do' and (t.head.i < t.i) and any((x.text.lower() == 'than' for x in t.doc[t.head.i:t.i])) and (not any((c.dep_ in ('dobj', 'neg') for c in t.children)))

def 比的是(t) -> list:
    引 = next((c for c in t.children if c.dep_ == 'mark' and c.text.lower() in ('than', 'as')), None) if t.dep_ == 'advcl' and (t.lemma_ in ('do', 'have', 'be') or any((x.lemma_ == t.lemma_ and x.pos_ == 'VERB' for x in t.doc[:t.i]))) else None
    if 引 is None or any((c.dep_ in ('dobj', 'attr', 'acomp', 'neg') for c in t.children)):
        return []
    return [c for h in (t, 引) for c in h.children if c.dep_ in ('nsubj', 'pobj')]

def 說別的(t):
    n = t.head if t.text == '$' and t.head.pos_ == 'NUM' else t
    return n.head if n.dep_ in ('nummod', 'compound', 'nmod') and n.head.pos_ in ('NOUN', 'PROPN') and (n.head.text not in ('%', '$')) and (n.head.i > n.i) else None

def 是詞(t) -> bool:
    import 數詞
    if t.dep_ == 'compound' and t.pos_ == 'NOUN' and (t.head.pos_ == 'PROPN') and (t.i < t.head.i):
        import 文法部件
        return 文法部件.主型(t.text) == '人'
    if 是溫標(t):
        return False
    if t.text == '$' and 說別的(t) is not None:
        return False
    if t.text.lower() in 數詞.倍數詞 and t.text.lower() != 'half':
        return False
    return t.pos_ in ('NOUN', 'PROPN') and (not (t.dep_ in ('compound', 'nummod') and t.head.pos_ in ('NOUN', 'PROPN'))) and (not 是份(t)) and (not 是合計(t)) and (not 倍的字(t)) or t.text == '$'

def 是溫標(t) -> bool:
    return bool(t.i) and t.text.lower() in ('celsius', 'fahrenheit') and (t.doc[t.i - 1].text.lower() in ('degree', 'degrees'))

def 單位縮寫(t) -> bool:
    if not t.i or not t.text.isalpha() or len(t.text) > 2 or t.text.islower() or (t.doc[t.i - 1].pos_ != 'NUM'):
        return False
    import 尺寸句
    return bool(尺寸句._單位(t.text))

def 叫幾號(t) -> bool:
    import 句子成分
    from 詞網帳 import wn
    return t.text[:1].isupper() and t.text.lower() not in 句子成分._表()[2] and (t.i + 1 < len(t.doc)) and (t.doc[t.i + 1].text.isdigit() or (re.fullmatch('[A-Z]', t.doc[t.i + 1].text) and t.doc[t.i + 1].dep_ == 'appos')) and (t.doc[t.i + 1].head == t) and bool(wn.synsets(t.text.lower(), 'n'))

@lru_cache(maxsize=1)
def 街名的尾() -> frozenset:
    return frozenset(json.loads((Path(__file__).resolve().parent.parent / '屬性讀者.json').read_text(encoding='utf-8'))['街'])

def 主型(t) -> str:
    import 文法部件
    import 詞義
    if t.text == '$':
        return '錢'
    if 是時間(t):
        return '時間'
    if 單位縮寫(t):
        return '度量'
    if t.text.lower() in 表()['一個字的地方'] and any((c.dep_ == 'det' for c in t.children)):
        return '地方'
    if t.pos_ == 'PROPN' and 叫幾號(t):
        return 文法部件.主型(t.text.lower())
    if t.pos_ == 'PROPN' and t.text in 街名的尾() and any((c.dep_ == 'compound' and c.text[:1].isupper() for c in t.children)):
        return '地方'
    if t.pos_ == 'PROPN' and t.text.islower() and (not 文法部件.型別(t.text)) and 文法部件.屬於(t.text):
        return 文法部件.主型(t.text)
    if t.pos_ == 'PROPN':
        return '人' if '人' in 文法部件.型別(t.text) or (not 文法部件.型別(t.text) and t.tag_ == 'NNP' and (t.ent_type_ in ('PERSON', ''))) else 文法部件.主型(t.text.lower())
    鎖 = 詞義.鎖(t.doc.text, t.idx)
    型 = 鎖.get('型別') if 鎖 else None
    自 = 文法部件.主型(t.text.lower() if t.pos_ == 'NOUN' and (t.i == 0 or t.doc[t.i - 1].text in ('.', '!', '?') or 叫幾號(t)) else t.text)
    return 型 if 型 in 文法部件.字表()['主型先後'] and (not (型 == '東西' and 自 in ('家具', '車', '容器', '穿戴'))) else 自

def 動們(文, 行們) -> list:
    有 = {d['號'] for d in 語.取欄(行們, '動')}
    return [t for t in 文 if 號(t) in 有]

def 是空主(t) -> bool:
    return t.dep_ == 'expl' or (t.text.lower() == 'there' and t.head.lemma_ == 'be')

def 關係的(t) -> bool:
    return t.tag_ in ('WDT', 'WP') and any((a.dep_ in ('relcl', 'acl') for a in [t.head, *t.head.ancestors]))

def 實(t):
    if t.text.lower() == 'all' and (除 := next((k for c in t.children if c.text.lower() in ('but', 'except') for k in c.children if k.pos_ == 'NUM' or k.pos_ == 'NOUN'), None)) is not None:
        return 實(除)
    if t.text.lower() in ('more', 'fewer', 'less') and (數字 := next((c for c in t.children if c.dep_ == 'nummod' and c.i < t.i), None)) is not None:
        return 數字
    if t.pos_ == 'NUM' and t.dep_ == 'nsubj' and (t.head.dep_ == 'relcl') and any((c.text.lower() == 'of' and any((關係的(k) for k in c.children)) for c in t.head.children)):
        return 實(t.head.head)
    if t.text.lower() in ('double', 'triple', 'twice') and (後 := next((c for c in t.children if c.i > t.i and c.pos_ == 'NOUN'), None)) is not None:
        return 實(後)
    if (受 := 數後的of(t)) is not None:
        return 實(受)
    if t.pos_ == 'NUM' or (t.pos_ in ('DET', 'PRON', 'NOUN', 'ADJ', 'ADV') and 是份(t)):
        for c in t.children:
            if c.text.lower() == 'of':
                if (受 := next((k for k in c.children if k.dep_ == 'pobj'), None)):
                    return 實(受)
        if (錢 := next((c for c in t.children if c.text == '$'), None)):
            return 錢
        if (組 := 成組物(t)) is not None:
            return 組[1]
    return t

def 數後的of(t):
    import 數
    if not any((c.isdigit() for c in t.text)) and (not 數.吃數(t.text)) and (t.pos_ != 'NOUN'):
        return None
    n = next((n for n in 數.吃數(t.doc.text) if n.起 <= t.idx and t.idx + len(t.text) <= n.迄), None)
    後 = n and next((x for x in t.doc if x.idx >= n.迄), None)
    return next((k for k in 後.children if k.dep_ == 'pobj'), None) or next((g for k in 後.children if k.dep_ == 'pcomp' for g in k.children if g.text.lower() == 'what'), None) if 後 is not None and 後.text.lower() == 'of' else None

def 每一組的(t) -> bool:
    from 常識 import 問值
    return t.dep_ == 'npadvmod' and any((c.text.lower() in ('a', 'an') for c in t.children)) and (問值.問(t.text, '一組幾個', 'x') is not None)

def 又的字() -> tuple:
    return tuple(表()['用處']['又一份'])

def 成組物(t):
    from 常識 import 問值
    if t.pos_ not in ('NOUN', 'NUM', 'ADJ') or 問值.問(t.text, '一組幾個', 'x') is None:
        return None
    物 = next((k for c in t.children if c.text.lower() == 'of' for k in c.children if k.dep_ == 'pobj' and k.pos_ == 'NOUN'), None) or (t.head if t.dep_ in ('nummod', 'compound', 'amod') and t.head.pos_ == 'NOUN' and (t.head.i > t.i) else None)
    if 物 is None and t.dep_ == 'quantmod' and (t.head.dep_ == 'nummod') and (t.head.head.pos_ == 'NOUN'):
        物 = t.head.head
    前 = t.doc[t.i - 1] if t.i else None
    if 前 is not None and 前.i and (前.text.lower() in (*表()['整組的字'], *又的字())):
        前 = t.doc[前.i - 1]
    if 前 is None or not (前.pos_ == 'NUM' or 前.text.lower() in ('many', 'a')) or (前.text.lower() == 'a' and 物 is None):
        return None
    if 物 is None and (not (前.head == t and t.dep_ in ('dobj', 'nsubj', 'nsubjpass', 'conj'))):
        return None
    幾 = 問值.問(t.text, '一組幾個', 物.text if 物 is not None else '')
    return None if 幾 is None else (幾, 物 if 物 is not None else 前)

def 開頭那群(t):
    頭 = t.doc[0]
    if 頭.text.lower() not in ('of', 'among', 'out') or t.i < 3:
        return None
    return next((x for x in t.doc[1:t.i] if x.dep_ == 'pobj' and x.head.i <= 1 and (x.pos_ in ('NOUN', 'PRON'))), None)

def 旁有硬幣(t) -> bool:
    from 詞網帳 import wn
    幣 = set(wn.synsets('coin', 'n')[:1])
    return not any((c.text.lower() == 'of' for c in t.children)) and any((x != t and x.pos_ in ('NOUN', 'PROPN') and (x.lemma_.lower() != 'quarter') and any((幣 & set(s.closure(lambda y: y.hypernyms())) for s in wn.synsets(x.lemma_.lower(), 'n'))) for x in t.doc))

def 是一枚(t) -> bool:
    後 = t.doc[t.i + 1] if t.i + 1 < len(t.doc) else None
    return t.i > 0 and t.doc[t.i - 1].text == '1' and (後 is None or (後.pos_ not in ('NOUN', 'PROPN', 'ADJ') and 後.text.lower() != 'of' and (後.text != '-')))

def 是份(t) -> bool:
    import 數
    if 成組物(t) is not None:
        return True
    if 每一組的(t):
        return False
    if t.text.lower() == 'quarter' and (旁有硬幣(t) or 是一枚(t)):
        return False
    if t.text.lower() == 'quarters' and (not any((c.text.lower() == 'of' for c in t.children))):
        return False
    if t.text.lower() in ('number', 'amount', 'total') and any((c.text.lower() == 'of' for c in t.children)):
        return True
    return t.text.lower() in ('some', 'any', 'all', 'most', 'many', 'few', 'none', 'each', 'both', 'one') or bool(數.吃數(t.text)) or any((n.起 <= t.idx < n.迄 for n in 數.吃數(t.doc.text)))

def 並列(t) -> list:
    出 = [t]
    for c in t.children:
        if c.dep_ == 'conj' and c.pos_ in ('NOUN', 'PROPN', 'PRON', 'NUM'):
            出 += 並列(c)
    return 出

def 展(t) -> list:
    出 = {}
    們 = 並列(t)
    if len(們) > 1 and t.text.lower() == 'all' and (t.doc[t.i + 1].text.lower() in ('but', 'except')):
        們 = 們[1:]
    for x in 們:
        y = 先行(x)
        if 倍的字(y):
            continue
        出.setdefault(y.i, y)
    return list(出.values())

def 先行(t):
    t = 實(t)
    if 關係的(t) and (子 := next((a for a in t.ancestors if a.dep_ in ('relcl', 'acl')), None)) is not None:
        return 實(子.head)
    return t

def 只是副詞(w: str) -> bool:
    from 詞網帳 import wn
    return bool(wn.synsets(w.lower(), 'r')) and (not any((wn.synsets(w.lower(), 類) for 類 in 'nva')))

def 是人(t) -> bool:
    import 文法部件
    if t.pos_ == 'PRON':
        return '人' in 表()['代名詞'].get(t.text.lower(), '多') or t.text.lower() == 'them'
    return t.pos_ == 'PROPN' or bool({'人', '一群人'} & set(文法部件.型別(t.text.lower() if t.i == 0 and t.pos_ == 'NOUN' else t.text)))

def 是一段的頭尾(t) -> bool:
    from . import 多義的
    收 = 表()['一段的頭尾'].get(t.text.lower())
    if not 收 or t.dep_ != 'pobj' or t.head.text.lower() not in ('at', 'by', 'near', 'before', 'after', 'until', 'since', 'toward', 'towards'):
        return False
    後 = next((k for c in t.children if c.text.lower() == 'of' for k in c.children if k.dep_ == 'pobj'), None)
    if 後 is None:
        return False
    種們 = 多義的.候選(後.lemma_.lower()) or ('',)
    return bool({*種們} & {*收}) or (種們 == ('',) and __import__('一開始有的說法')._是一段(後.lemma_.lower()))

def 是時間(t) -> bool:
    import 骨架
    if 是一段的頭尾(t) or (t.dep_ == 'pobj' and t.head.text.lower() == 'of' and 是一段的頭尾(t.head.head)):
        return True
    if t.lemma_.lower() in ('game', 'round', 'session', 'trip', 'lap') and (t.dep_ in ('dobj', 'nsubj', 'nsubjpass', 'attr', 'conj', 'compound') or (t.dep_ == 'pobj' and (t.head.text.lower() in ('from', 'to', 'than') or (t.head.text.lower() == 'for' and (not any((c.dep_ == 'nummod' for c in t.children))))))):
        return False
    import re
    if re.fullmatch('\\d{1,2}:\\d\\d', t.text) and 'ratio' not in t.doc.text.lower():
        return True
    if re.fullmatch('1[5-9]\\d\\d|20\\d\\d', t.text):
        頭 = next((a for a in t.ancestors if a.dep_ != 'conj'), t) if t.dep_ == 'conj' else t
        if 頭.dep_ == 'pobj' and 頭.head.text.lower() in ('in', 'since', 'until') and (not any((c.pos_ == 'NOUN' for c in 頭.children))):
            return True
    if t.lemma_.lower() == 'game' and t.dep_ == 'pobj' and (t.head.text.lower() in ('on', 'for', 'of', 'with')):
        return False
    if t.text.lower().removesuffix('s') in 表()['時間字'] and t.text[0].isupper():
        return True
    if re.fullmatch('\\d{1,2}(?:st|nd|rd|th)', t.text) and any((c.dep_ == 'compound' and c.text.lower() in 表()['時間字'] for c in t.children)):
        return True
    return t.text.lower() in ('am', 'pm', 'a.m.', 'p.m.', 'a.m', 'p.m') and any((c.pos_ == 'NUM' for c in t.children)) or t.text.lower() in 表()['時間字'] or t.lemma_.lower() in 骨架._時間 or (t.text.lower() in ('noon', 'midnight'))

def 是剩的(t) -> bool:
    if t.i + 1 < len(t.doc) and t.doc[t.i + 1].text == '-':
        return False
    if t.text.lower() == 'left' and t.dep_ == 'advmod' and (t.head.lemma_ == 'be'):
        return True
    if t.pos_ == 'VERB' and t.tag_ == 'VBD' and (t.dep_ == 'conj') and (t.head.pos_ in ('VERB', 'AUX')):
        return False
    if t.text.lower() != 'left' or t.dep_ == 'ROOT' or any((c.dep_ in ('nsubj', 'auxpass', 'dobj') for c in t.children)):
        return False
    return any((a.lemma_ in ('have', 'be', 'get') for a in t.ancestors))

def 叫人算的(t) -> bool:
    return t is not None and t.lemma_.lower() in 表()['叫人算的字'] and (t.text.lower() == t.lemma_.lower()) and (t.i == 0 or t.doc[t.i - 1].text.lower() in (',', 'and', 'then', 'please', ';')) and (not any((c.dep_ in ('nsubj', 'aux') for c in t.children)))

def 是次數(t) -> bool:
    if t.text.lower() == 'once':
        return t.dep_ == 'advmod' and t.head.pos_ == 'VERB' and (t.i > t.head.i) and (t.i + 1 == len(t.doc) or t.doc[t.i + 1].is_punct or t.doc[t.i + 1].text.lower() in ('a', 'an', 'each', 'every', 'per'))
    if t.text.lower() in 數詞.次數詞:
        return t.dep_ == 'advmod' and t.head.pos_ == 'VERB' and (t.i > t.head.i) and (not (t.i + 1 < len(t.doc) and t.doc[t.i + 1].text.lower() in ('as', 'the', 'that', 'what', 'his', 'her', 'its', 'their')))
    return t.text.lower() in ('times', 'time') and t.dep_ in ('npadvmod', 'dobj') and (t.head.pos_ == 'VERB') and any((c.dep_ == 'nummod' and c.i < t.i for c in t.children)) and (not 倍的字(t)) and (not (t.i + 1 < len(t.doc) and t.doc[t.i + 1].text.lower() in ('than', 'what', 'his', 'her', 'its', 'their', 'as')))

def 倍的字(t) -> bool:
    後 = t.doc[t.i + 1].text.lower() if t.i + 1 < len(t.doc) else ''
    import 數詞
    if t.text.lower() in 數詞.倍數詞 and t.text.lower() != 'half' and (後 == 'as'):
        return True
    return t.text.lower() == 'times' and t.i and (t.doc[t.i - 1].pos_ == 'NUM') and (後 in ('as', 'more', 'the', 'that', 'larger', 'longer', 'older', 'bigger', 'heavier', 'taller'))

def 是錢(t) -> bool:
    import 文法部件
    return t.text == '$' or (t.pos_ == 'NOUN' and 文法部件.主型(t.text) == '錢')

def 是合計(t) -> bool:
    return t.text.lower() in ('all', 'total') and t.head.text.lower() == 'in' and (not any((c.text.lower() in ('the', 'a', 'of') for c in t.children)))

def 引比的(t) -> bool:
    return t.pos_ in ('ADP', 'SCONJ') and t.text.lower() in ('than', 'as')

def 反的(介) -> bool:
    前 = 介.nbor(-1) if 介.i else None
    if 介.pos_ not in ('ADP', 'SCONJ'):
        return False
    return 前 is not None and 前.text.lower() == 'not' and (前.i > 0) and (前.nbor(-1).pos_ in ('NOUN', 'PROPN', 'NUM')) or (介.text.lower() in 表()['在外面的介詞'] and 介.head.pos_ in ('NOUN', 'PROPN'))

def 介片(動, 介們) -> list:
    出 = []
    for h in [動, *(x for c in 動.children if c.dep_ in ('dobj', 'attr', 'nsubjpass', 'dative', 'npadvmod', 'prep') or (c.dep_ == 'nsubj' and 動.lemma_ == 'be') for x in [*(並列(c) if c.dep_ != 'prep' else [c]), *(k for k in c.children if c.dep_ == 'prep' and c.text.lower() in ('to', 'into', 'from') and (k.dep_ == 'pobj'))]), *(c for c in 動.children if c.dep_ in ('advmod', 'prt') and c.i > 動.i)]:
        for c in () if 引比的(h) else h.children:
            if c.pos_ in ('ADP', 'PART', 'SCONJ') and c.text.lower() in 介們 and (not 反的(c)) and (not (c.i and c.text.lower() == 'from' and (c.doc[c.i - 1].text.lower() in ('aside', 'apart')))):
                出 += [(c, y) for k in c.children if k.dep_ == 'pobj' and (not 是合計(k)) for y in 展(k)]
    if 'off' in 介們:
        出 += [(c, y) for c in 動.doc if c.i and c.text.lower() == 'of' and (動.doc[c.i - 1].text.lower() == 'out') and (next((a for a in c.ancestors if a.pos_ in ('VERB', 'AUX')), None) == 動) for k in c.children if k.dep_ == 'pobj' for y in 展(k)]
    return 出

def 問的單位(文) -> str:
    if 文[-1].text == '.' and 文[0].tag_ != 'VB':
        return ''
    for t in 文:
        if t.text.lower() == 'in' and (名 := next((k for k in t.children if k.dep_ == 'pobj' and (k.tag_ == 'NNS' or len(k.text) < 3)), None)) is not None and (號(名).rstrip('0123456789') in ('度量', '時間', '錢')) and (not any((c.dep_ in ('nummod', 'det', 'poss', 'amod') for c in 名.children))):
            return 號(名)
    return ''

def 鋪在哪(介) -> bool:
    動 = 介.head
    後 = [c for c in 介.children if c.dep_ == 'pobj' and c.pos_ == 'NOUN']
    return 介.dep_ == 'prep' and 動.pos_ == 'VERB' and any((c.dep_ in ('dobj', 'nsubjpass') for c in 動.children)) and bool(後) and all((主型(x) not in ('時間', '度量', '錢') for x in 後))

def 有幾(x) -> bool:
    return any((c.dep_ == 'nummod' or (c.dep_ in ('predet', 'det', 'nmod') and c.text.lower() in ('half', 'quarter')) for c in x.children))

def 做了那麼久(介, x) -> bool:
    return 介.text.lower() in ('during', 'throughout') and 是時間(x) and 有幾(x) and (not any((c.dep_ in ('amod', 'advmod') for c in x.children)))

def 那段多久(x) -> list:
    if x.lemma_.lower() not in 表()['用處']['有多久的一段'] or 有幾(x):
        return []
    return [k for c in x.children if c.dep_ == 'prep' and c.text.lower() == 'of' for k in c.children if k.dep_ == 'pobj' and 是時間(k) and 有幾(k)]
