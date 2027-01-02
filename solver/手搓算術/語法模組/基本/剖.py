# -*- coding: utf-8 -*-
import re
import 數詞
_助 = {'do', 'does', 'did', 'will', 'can', 'could', 'would', 'should', 'must', 'may', 'might'}
_時尾 = {'yesterday', 'today', 'now', 'left', 'altogether', 'together', 'each', 'every', 'last', 'this'}
_不接動詞 = {'DET', 'ADJ', 'NUM', 'ADP'}

def 剖(句: str):
    from 基本.共用 import 編號
    return 編號(_剖好(句))

def 是助當名(t) -> bool:
    文 = t.doc
    return t.tag_ == 'MD' and t.text[0].isupper() and (t.i > 0 and 文[t.i - 1].text not in ('"', '“', ':') or not 文.text.rstrip().endswith('?') or (t.i + 1 < len(文) and 文[t.i + 1].tag_ in ('VBZ', 'VBD')))
_代號 = re.compile('(人物|物品|動物|地點|容器|組織)(?:集合)?[A-Z]')
_代替一群 = ['boys', 'girls', 'farmers', 'teachers']
_代替 = {'人物': ['Tom', 'Ann', 'Ben', 'Leo', 'Sue'], '物品': ['book', 'toy', 'card', 'pen', 'cup'], '動物': ['dog', 'cat', 'horse'], '地點': ['store', 'park', 'school'], '容器': ['box', 'bag', 'basket'], '組織': ['team', 'class', 'group']}

def _是多數(t):
    前, 後 = ([w.text.lower() for w in t.doc[:t.i]][::-1], t.doc[t.i + 1].text.lower() if t.i + 1 < len(t.doc) else '')
    是形 = [w.pos_ == 'ADJ' for w in t.doc[:t.i]][::-1]
    單位後 = 前[:1] == ['of'] and len(前) > 1 and (t.doc[t.i - 2].pos_ == 'NOUN') and (前[1] not in ('number', 'rest', 'total', 'group', 'set', 'kinds', 'types'))
    if 後 in ('is', 'was', 'has') and 前[:1] != ['many'] or 前[:1] == ['much']:
        return False
    if 單位後:
        return None
    if 後 in ('have', 'do') and {'does', 'did'} & set(前):
        return False if 'does' in 前 else None
    import 詞形
    if 後.endswith('s') and 後 not in ('does', 'is', 'was', 'has') and 詞形.查動詞(後) and (前[:1] != ['many']) and (詞形.動詞變化(詞形.動詞原形(後)).get('三') == 後):
        return False
    if 前[:1] == ['and'] and 後 in ('are', 'were', 'have', 'do', 'each'):
        return None
    if 後 in ('are', 'were', 'have', 'do') or (後.isalpha() and 後 not in ('left', 'each', 'more') and 詞形.查動詞(後) and (詞形.動詞原形(後) == 後) and (詞形.動詞變化(後).get('過') != 後) and (not {'does', 'did', 'to', 'will', 'can', 'could', 'would', 'should', 'if', 'let'} & set(前)) and ('and' not in 前[:2])):
        return True
    for k, 低 in enumerate(前[:5]):
        接 = 前[k + 1] if k + 1 < len(前) else ''
        if 低 in ('a', 'an', 'one', '1', 'each', 'every', 'this', 'that', 'another', 'per', 'first', 'second', 'third', 'last', 'next'):
            return False
        if 低 in ('the', 'his', 'her', 'their', 'my', 'its', 'our', "'s"):
            return True if 接 == 'of' and k + 2 < len(前) and (前[k + 2].isdigit() or (t.doc[t.i - 3 - k].like_num and '/' not in 前[k + 2] and (前[k + 2] not in ('half', 'third', 'fourth', 'quarter', 'fifth'))) or 前[k + 2] in ('all', 'some', 'many', 'most', 'each', 'any', 'none', 'few', 'several', 'both', 'number')) or 接 in ('do', 'are', 'were') else None
        if 低 in ('more', 'other', 'extra') and 接 in ('1', 'one', 'a', 'an'):
            return False
        if 接 == '$' or 低 == '$':
            continue
        if 低.replace('.', '').replace(',', '').isdigit() or t.doc[t.i - 1 - k].like_num or 低 in ('many', 'x', 'few', 'several', 'these', 'those', 'some', 'more', 'both', 'all', 'fewer', 'most', 'other', 'of'):
            return True
        if not 是形[k]:
            break
    return None

def _換代號(原):
    if not any((_代號.fullmatch(t.text) for t in 原)):
        return None
    替, 字 = ({}, [])
    for t in 原:
        w = t.text
        if (m := _代號.fullmatch(w)):
            多 = _是多數(t) if m[1] == '人物' else _是多數(t) is not False
            w = 替.setdefault((w, 多) if m[1] == '人物' else w, next((x for x in (_代替一群 if m[1] == '人物' and 多 else _代替[m[1]]) if x not in 替.values() and x not in 原.text), t.text))
            w += ('es' if w.endswith(('x', 's')) else 's') if m[1] != '人物' and 多 else ''
        字.append(w + t.whitespace_)
    新文 = _剖好(''.join(字))
    return _抄(原, 新文, list(range(len(原)))) if len(新文) == len(原) else None
_鐘點 = re.compile('\\b\\d{1,2}:\\d\\d(?= [ap]\\.?m\\b)')

def _剖好(句: str):
    import 骨架
    from 基本 import 並排的, 先綁, 樣子的
    原 = 骨架._剖(re.sub('\\bx\\b', '7', 句))
    if sum((t.dep_ == 'ROOT' for t in 原)) > 1 and re.search(' [ap]\\.m\\. (?=[a-z])', 句):
        新文 = _剖好(re.sub('(?<= )([ap])\\.m\\.(?= [a-z])', lambda m: m[1].upper() + 'M', 原.text))
        if len(新文) == len(原) and (好 := _抄(原, 新文, list(range(len(原))))):
            return 好
    if (同 := _鐘點.sub('9:00', 原.text)) != 原.text:
        新文 = _剖好(同)
        if len(新文) == len(原) and (好 := _抄(原, 新文, list(range(len(原))))):
            return 好
    if (代 := _換代號(原)) is not None:
        return 代
    if (們 := {t.i for t in 原 if 是助當名(t)}):
        替 = {}
        for i in sorted(們):
            替.setdefault(原[i].text, next((n for n in _名[::-1] if n not in 替.values() and n not in 原.text), 原[i].text))
        新文 = _剖好(''.join(((替[t.text] if t.i in 們 else t.text) + t.whitespace_ for t in 原)))
        if len(新文) == len(原):
            return _抄(原, 新文, list(range(len(原))))
    原 = _換名字(原) or 原
    if (新 := 先綁.綁(原, _剖好)) is not None:
        return 新
    罐 = next((t.i for t in 原[1:-1] if t.text.lower() == 'can' and 原[t.i - 1].text.lower() in ('every', 'each', 'a', 'another', 'one')), None)
    if 罐 is not None and 原[罐].pos_ != 'NOUN':
        新文 = 骨架._剖(''.join(('jar' + t.whitespace_ if t.i == 罐 else t.text_with_ws for t in 原)))
        原 = _抄(原, 新文, list(range(len(原)))) or 原
    if (人 := _形容詞是那個人(原)) is not None:
        新文 = _剖好(''.join(((_替['人'][1] if t.i == 人 else t.text) + t.whitespace_ for t in 原)))
        原 = _抄(原, 新文, list(range(len(原)))) or 原
    if (動 := _助動後的過去(原)) is not None:
        新文 = _剖好(''.join((('make' if t.i == 動 else t.text) + t.whitespace_ for t in 原)))
        if (好 := _抄(原, 新文, list(range(len(原))))):
            return 好
    if (場 := _形容詞是那件事(原)) is not None:
        新文 = _剖好(''.join((('party' if t.i == 場 else t.text) + t.whitespace_ for t in 原)))
        if (好 := _抄(原, 新文, list(range(len(原))))):
            return 好
    return 樣子的.改成樣子(並排的.看成一類(_兩個受詞(_問句(原) or _其餘(原) or _剩下要做(原) or _又幾個什麼樣(原) or _沒動詞(原) or 原)))
_替 = {'人': ['boy', 'teacher', 'farmer'], '動物': ['dog', 'cat', 'horse'], '食物': ['apple', 'egg', 'cookie'], '容器': ['box', 'bag', 'basket'], '東西': ['book', 'toy', 'card'], '讀物': ['book', 'letter', 'card'], '穿戴': ['hat', 'shirt', 'coat'], '車': ['car', 'truck', 'boat'], '植物': ['tree', 'flower', 'plant'], '家具': ['chair', 'table', 'desk'], '一群人': ['team', 'class', 'club']}
_替不明 = {'不明': ['book', 'toy', 'card']}
_名 = ['Tom', 'Ann', 'Ben', 'Mia', 'Leo', 'Sue']

def 換字剖(句: str, 文, 連不明=False):
    import 文法部件
    import 骨架
    from 基本.共用 import 編號, 是詞
    from 基本.查 import 字的用處
    號 = 文.user_data['號']
    用, 字 = ({}, [])
    替 = _替 | (_替不明 if 連不明 else {})
    for t in 文:
        w, 類 = (t.text, 號[t.i].rstrip('0123456789'))
        if t.text == 'x':
            w = '7'
        elif 是詞(t) and t.pos_ == 'PROPN' and (類 == '人') and t.text.isalpha() and (t.i == 0 or 文[t.i - 1].pos_ != 'PROPN') and (t.i + 1 == len(文) or 文[t.i + 1].pos_ != 'PROPN'):
            w = 用.setdefault(t.text, next((n for n in _名 if n not in 用.values() and n not in 句), t.text))
        elif t.pos_ == 'NOUN' and t.tag_ == 'NNS' and ('街上量路的' in 字的用處(t.lemma_)) and (t.head.pos_ == 'VERB') and 文法部件.走動(文法部件._原(t.head.text)):
            w = 'miles'
        elif 是詞(t) and t.pos_ == 'NOUN' and (類 in 替) and t.text.isalpha() and t.text.islower():
            新 = 用.setdefault(t.lemma_, next((n for n in 替[類] if n not in 用.values() and n not in 句.lower()), t.lemma_))
            w = t.text if 新 == t.lemma_ else 新 + ('es' if 新.endswith('x') or 新 == 'class' else 's') if t.tag_ == 'NNS' else 新
        字.append(w)
    if 字 == [t.text for t in 文]:
        return None
    from spacy.tokens import Doc
    換 = ''.join((w + t.whitespace_ for w, t in zip(字, 文)))
    新文 = _剖好(換)
    if [t.text for t in 新文] != 字:
        return None
    return 編號(Doc(文.vocab, words=[t.text for t in 文], spaces=[bool(t.whitespace_) for t in 文], heads=[t.head.i for t in 新文], deps=[t.dep_ for t in 新文], pos=[t.pos_ for t in 新文], tags=[t.tag_ for t in 新文], lemmas=[n.lemma_ if n.text == t.text else t.lemma_ if n.pos_ == t.pos_ else t.text.lower() for n, t in zip(新文, 文)]))

def _句首複數(原) -> bool:
    import 句子成分
    import 詞形
    from 詞網帳 import wn
    t, 低 = (原[0], 原[0].text.lower())
    單 = 詞形.幹(低) or 低
    動 = next((x for x in 原[1:] if x.pos_ in ('VERB', 'AUX')), None)
    return t.text.isalpha() and t.pos_ in ('PROPN', 'NOUN') and (單 != 低) and bool(wn.synsets(單, 'n')) and (低 not in 句子成分._表()[2]) and (動 is not None) and (動.tag_ != 'VBZ') and (動.text.lower() in ('are', 'were', 'had') or 動.text.lower() == 動.lemma_.lower())

def 單位縮寫字(w: str) -> bool:
    import 尺寸句
    return w in ('kg', 'g', 'lb', 'oz') or bool(尺寸句._單位(w))

def _好幾個東西(t) -> bool:
    import 詞形
    from 詞網帳 import wn
    文, w = (t.doc, t.text)
    前, 後 = (文[t.i - 1], 文[t.i + 1] if t.i + 1 < len(文) else None)
    if t.pos_ != 'VERB' or 後 is None or 前.pos_ != 'NUM' or (前.text.lower() in ('1', 'one')) or (詞形.幹(w) in (None, w)) or (not wn.synsets(詞形.幹(w), 'n')):
        return False
    return (詞形.查動詞(後.text) or {}).get('形') == '原' and (t.i + 2 >= len(文) or 文[t.i + 2].pos_ != 'VERB')

def _是東西不是動作(t) -> bool:
    import 詞形
    from 詞網帳 import wn
    文, w = (t.doc, t.text)
    前, 後 = (文[t.i - 1], 文[t.i + 1] if t.i + 1 < len(文) else None)
    沒動詞 = 前.text.lower() == 'the' and (not any((k.pos_ in ('VERB', 'AUX') for k in 文 if k.i != t.i)))
    if not w.isalpha() or 後 is None or (not 沒動詞 and 前.text.lower() not in ('a', 'an', 'one', '1', 'each', 'every', 'another')) or (not wn.synsets(w, 'n')) or ((詞形.幹(w) or w) != w):
        return False
    if 前.text.lower() in ('each', 'every') and 前.i and (文[前.i - 1].tag_ == 'NNS' or 文[前.i - 1].text == ','):
        return False
    再 = 文[t.i + 2] if t.i + 2 < len(文) else None
    if 後.tag_ == 'NNS' and t.pos_ in ('NOUN', 'ADJ', 'VERB') and ((詞形.查動詞(後.text) or {}).get('形') == '三') and (再 is None or 再.pos_ not in ('NOUN', 'PROPN', 'VERB', 'AUX')):
        return True
    if t.pos_ in ('ADV', 'AUX', 'VERB', 'ADJ') and t.tag_ != 'MD' and (後.tag_ in ('VBZ', 'VBD')) and (not wn.synsets(w, 'r')):
        return True
    return w.endswith('ing') and t.pos_ != 'NOUN' and (後.pos_ not in ('NOUN', 'PROPN', 'ADJ', 'NUM', 'DET', 'PRON'))

def _換名字(原):
    from 文法部件 import 主型
    import 骨架
    import 句子成分
    import 詞形
    from 常識 import 兩半
    from 詞網帳 import wn
    from 基本.名詞的 import _縮寫的全名
    from 常識.集合 import 說樣子
    from 基本.共用 import 是時間
    換 = {}
    for t in 原:
        w = t.text
        if w in ('m', 'cm', 'ft', 'in') and t.i and 原[t.i - 1].text[0].isdigit() and 原[t.i - 1].whitespace_ and (t.i + 1 < len(原)) and (原[t.i + 1].text in ('long', 'wide', 'high', 'tall', 'deep', 'thick')):
            換[t.i] = 'feet'
            continue
        if w in ('m', 'g') and t.i and (原[t.i - 1].pos_ == 'NUM') and (t.pos_ != 'NOUN'):
            換[t.i] = 'cm'
            continue
        if w != 'in' and t.i and (原[t.i - 1].pos_ == 'NUM' or 原[t.i - 1].text in ('7', 'x')) and 原[t.i - 1].whitespace_ and (t.whitespace_ + (原[t.i + 1].text if t.i + 1 < len(原) else '.') in (*'.,?;', ' of', ' and', ' are', ' is', ' were', ' was', ' into', ' from', ' to', ' for')) and _縮寫的全名(w):
            換[t.i] = 'liter' if 原[t.i - 1].text == '1' else 'liters'
            continue
        if re.fullmatch('-\\d[\\d.]*', w) and t.i + 1 < len(原) and 原[t.i + 1].text.lower().startswith('degree'):
            換[t.i] = w[1:]
            continue
        if t.pos_ == 'ADJ' and t.dep_ in ('advcl', 'advmod', 'acomp', 'amod') and (t.i > 2) and (原[t.i - 1].tag_ == 'NN') and (原[t.i - 1].dep_ == 'pobj') and (原[t.i - 2].pos_ == 'DET') and (原[t.i - 3].pos_ == 'ADP') and (t.i + 1 == len(原) or 原[t.i + 1].pos_ in ('PUNCT', 'ADP', 'CCONJ')) and wn.synsets(w, 'n') and (not 說樣子(w)):
            換[t.i] = 'party'
            continue
        if w.lower() == 'left' and t.i + 1 < len(原) and (原[t.i + 1].text == '-'):
            換[t.i] = 'right' if w.islower() else 'Right'
            continue
        if t.i and 原[t.i - 1].pos_ == 'NUM' and (t.i + 1 < len(原)) and (原[t.i + 1].text == 'left') and (t.pos_ in ('NOUN', 'PROPN')) and (len(w) <= 2) and 單位縮寫字(w):
            換[t.i] = 'liters'
            continue
        是後 = any((k.lemma_ == 'be' for k in 原[max(0, t.i - 3):t.i]))
        if 是後 and w in 兩半.姿勢() and (w not in ('standing', 'sitting')) and (t.dep_ != 'ROOT') or (是後 and w == 'kneeling'):
            換[t.i] = 'standing'
            continue
        if 是後 and w.startswith('un') and w.endswith('ed') and (t.tag_ != 'VBN') and 詞形.查動詞(w[2:]):
            換[t.i] = w[2:]
            continue
        if (t.pos_ == 'ADJ' and t.dep_ == 'ROOT' and any((c.dep_ == 'auxpass' for c in t.children)) or (t.tag_ == 'VBN' and t.dep_ == 'acomp' and t.i and (原[0].pos_ == 'NUM') and (原[0].dep_ == 'nsubj') and (原[0].head.i == t.head.i))) and _過去分詞(w):
            換[t.i] = 'washed'
            continue
        if t.dep_ == 'acomp' and t.i + 1 < len(原) and (原[t.i + 1].text in ('away', 'off')) and (原[t.i + 1].head.i == t.i) and _過去分詞(w):
            換[t.i] = 'chased'
            continue
        if w == 'empty' and t.i > 1 and (t.pos_ == 'NOUN') and ('/' in 原[t.i - 1].text or 原[t.i - 2].text == '-'):
            換[t.i] = 'full'
            continue
        if w == 'ends' and t.pos_ == 'VERB' and t.i and (原[t.i - 1].text.lower() in ('both', 'its', 'two')):
            換[t.i] = 'sides'
            continue
        if w == 'home' and t.i and (原[t.i - 1].tag_ == 'NNS') and (原[t.i - 1].head.i == t.i) and any((k.pos_ == 'VERB' for k in 原[:t.i])) and any((k.pos_ == 'NUM' for k in 原[:t.i])):
            換[t.i] = 'there'
            continue
        if t.pos_ == 'NOUN' and t.i and (原[t.i - 1].pos_ == 'PROPN') and w.islower() and (not wn.synsets(w, 'n')) and 詞形.查動詞(w) and (詞形.動詞原形(w) not in ('', w)) and (not w.endswith('s')):
            換[t.i] = 'ran'
            continue
        if w == 'that' and t.i and (t.i + 2 < len(原)) and (原[t.i - 1].tag_ == 'NNS') and (原[t.i + 1].pos_ == 'NOUN') and 詞形.查動詞(原[t.i + 1].text) and (原[t.i + 2].pos_ == 'NUM'):
            換[t.i + 1] = 'hold'
            continue
        if w.lower() in ('everybody', 'nobody') and t.i + 1 < len(原) and (原[t.i + 1].text == 'except'):
            換[t.i] = 'Everyone' if w[0].isupper() else 'everyone'
            continue
        if t.pos_ == 'NOUN' and t.dep_ == 'conj' and (原[t.i - 1].text == 'and') and (t.head.pos_ == 'VERB') and (t.head.i == t.i - 2) and (not list(t.children)) and (t.tag_ == 'NNS' and t.head.tag_ == 'VBZ' and 詞形.查動詞(詞形.幹(w) or w) or (t.tag_ == 'NN' and t.head.tag_ in ('VB', 'VBP') and 詞形.查動詞(w))) and (t.i + 1 == len(原) or 原[t.i + 1].pos_ not in ('NOUN', 'PROPN', 'VERB', 'AUX')):
            換[t.i] = 'goes' if t.tag_ == 'NNS' else 'go'
            continue
        if t.tag_ == 'NNS' and t.i and (原[t.i - 1].text == 'and') and (t.i + 3 < len(原)) and (原[t.i + 1].text == 'for') and (原[t.i + 2].pos_ == 'NUM') and 是時間(原[t.i + 3]) and (not list(t.children)) and 詞形.查動詞(詞形.幹(w) or w) and any((k.tag_ == 'VBZ' and k.i < t.i for k in 原)):
            換[t.i] = 'goes'
            continue
        if t.pos_ == 'NOUN' and t.i > 1 and (原[t.i - 1].text.lower() == 'each') and (原[t.i - 2].tag_ == 'NNS') and 詞形.查動詞(w) and ((詞形.查動詞(w) or {}).get('原形', w) == w) and (t.i + 1 < len(原)) and (原[t.i + 1].pos_ in ('NUM', 'DET') or 原[t.i + 1].text == '$'):
            換[t.i] = 'make'
            continue
        if t.tag_ == 'VBG' and t.i > 1 and (原[t.i - 1].text == 'of') and (_縮寫的全名(原[t.i - 2].text) != '') or (t.tag_ in ('VBG', 'NN') and t.i > 1 and w.endswith('ing') and (原[t.i - 1].text == 'of') and (主型(原[t.i - 2].text.lower()) == '度量') and (t.i + 1 < len(原)) and (原[t.i + 1].text in ('costs', 'cost', 'weighs', 'is', 'was', 'for', 'at'))):
            換[t.i] = 'cloth'
            continue
        if w == 'leaves' and t.tag_ == 'NNS' and (t.i > 1) and 原[t.i - 1].text.isdigit() and (原[t.i - 2].tag_ in ('NN', 'NNP') or 主型(原[t.i - 2].text.lower()) == '車') and (t.i == 2 or 原[t.i - 3].pos_ == 'DET') and (t.i + 1 < len(原)) and (原[t.i + 1].pos_ in ('ADP', 'ADV', 'DET')):
            換[t.i] = 'goes'
            continue
        if t.i and w.islower() and _好幾個東西(t):
            換[t.i] = 'cups'
            continue
        if t.i and w.islower() and _是東西不是動作(t):
            換[t.i] = 'cup'
            continue
        if t.tag_ == 'VBG' and t.dep_ != 'amod' and t.i and (原[t.i - 1].pos_ == 'NUM') and (t.i + 1 < len(原)) and (原[t.i + 1].tag_ == 'NNS') and wn.synsets(f'{w}_{詞形.幹(原[t.i + 1].text) or 原[t.i + 1].text}', 'n'):
            換[t.i] = 'red'
            continue
        if t.pos_ in ('ADJ', 'VERB') and w.islower() and w.isalpha() and ((詞形.幹(w) or w) != w) and wn.synsets(詞形.幹(w), 'n') and (not wn.synsets(w, 'a')) and (not w.endswith('s') or not wn.synsets(詞形.幹(w), 'v')):
            換[t.i] = 'dogs'
            continue
        if t.pos_ == 'ADJ' and t.dep_ == 'nsubj' and w.islower() and w.isalpha() and (0 < t.i < len(原) - 1) and (原[t.i - 1].text.lower() in ('each', 'every', 'a', 'an')) and (原[t.i + 1].pos_ in ('VERB', 'AUX')) and wn.synsets(w, 'n'):
            換[t.i] = 'dog'
            continue
        if t.pos_ == 'ADJ' and t.dep_ in ('dobj', 'attr') and w.islower() and w.isalpha() and (1 < t.i < len(原) - 1) and (原[t.i - 1].text.lower() in ('more', 'fewer', 'less')) and (原[t.i - 2].pos_ == 'NUM') and (原[t.i + 1].text.lower() == 'than') and wn.synsets(w, 'n'):
            換[t.i] = 'dog'
            continue
        if t.pos_ == 'VERB' and t.i and (原[t.i - 1].text == 'to') and (t.i + 1 < len(原)) and (原[t.i + 1].tag_ == 'NNS') and any((k.text.lower() == 'ratio' for k in 原[:t.i])) and (w not in ('have', 'be')):
            換[t.i] = 'red'
            continue
        if not (w[0].isupper() and w.isalpha() and (len(w) > 2)) or t.ent_type_ in ('DATE', 'TIME'):
            continue
        名 = 句子成分.是人名(w, 原.text) and (not (t.i == 0 and _句首複數(原)))
        當東西 = t.pos_ == 'NOUN' and t.i + 1 < len(原) and (w.lower() in 句子成分._表()[2] or (t.i == 0 and (not wn.synsets(w.lower())))) and (原[t.i + 1].tag_ in ('VBZ', 'VBD')) and (原[t.i + 1].lemma_ not in ('be', 'cost', 'weigh', 'last', 'contain', 'come'))
        if 名 and (當東西 or (t.pos_ not in ('PROPN', 'NOUN') and (t.i or t.dep_ in ('advmod', 'nsubj', 'amod')))):
            換[t.i] = 換.get(next((i for i in 換 if 原[i].text == w), -1)) or next((n for n in _名 if n not in 換.values() and n not in 原.text), w)
        elif not 名 and t.i == 0 and (t.pos_ == 'PROPN') and (t.dep_ in ('nsubj', 'nsubjpass')) and ((詞形.幹(w.lower()) or w.lower()) != w.lower()):
            換[t.i] = 'Boxes'
    if not 換:
        return None
    新文 = 骨架._剖(''.join((換.get(t.i, t.text) + t.whitespace_ for t in 原)))
    return _抄(原, 新文, list(range(len(原)))) if len(新文) == len(原) else None

def _說多大(字: str) -> bool:
    import 尺寸句
    return 字 in 尺寸句.說尺寸的字('形')

def _有幾個(t) -> bool:
    return any((c.i < t.i and (c.dep_ == 'nummod' or c.text.lower() in ('a', 'an')) for c in t.children))

def 後動主(t) -> bool:
    return any((c.dep_ == 'nsubj' and c.i > t.i and any((x.text == ',' for x in t.doc[t.i:c.i])) for c in t.head.children))

def _繞圈(頭們: list, i: int) -> bool:
    for _ in 頭們:
        if 頭們[i] == i:
            return False
        i = 頭們[i]
    return True

def _一串光數(文, 起: int) -> list:
    們 = []
    for x in 文[起:]:
        if re.fullmatch('\\d+(?:\\.\\d+)?', x.text) and (not 們 or x.i > 們[-1] + 1):
            們.append(x.i)
        elif x.text == '.' and x.i == len(文) - 1:
            return 們 if len(們) > 2 and x.i == 們[-1] + 1 else []
        elif not 們 or x.text.lower() not in (',', 'and'):
            return []
    return []

def _兩個受詞(文):
    from spacy.tokens import Doc
    from 基本.共用 import 是人
    import 句子成分
    import 文法部件
    import 詞形
    from 基本 import 換寫
    from 基本.共用 import 表, 主型, 只是副詞, 是份, 是時間, 是溫標
    from 常識.集合 import 說樣子
    from 詞網帳 import wn
    改, 性 = ({}, {})
    for t in 文:
        物, 後 = (t.head, 文[t.i + 1] if t.i + 1 < len(文) else None)
        動 = 物 if 物.pos_ == 'VERB' else 物.head
        if t.pos_ == 'NOUN' and t.dep_ in ('appos', 'npadvmod') and (物.i < t.i) and (物.pos_ in ('NOUN', 'PROPN')) and (動.pos_ == 'VERB') and (物.dep_ in ('dative', 'dobj', 'npadvmod')) and 是人(物) and any((c.dep_ == 'nummod' and c.i == 物.i + 1 for c in t.children)):
            改[t.i], 改[物.i] = ((動.i, 'dobj'), (動.i, 'dative'))
            if (友 := next((c for c in 動.children if c.dep_ == 'dobj' and c.i + 1 == 物.i and (c.pos_ == 'NOUN') and 是人(c)), None)) is not None:
                改[友.i], 改[物.i] = ((動.i, 'dative'), (友.i, 'appos'))
        有錢號 = t.pos_ == 'NUM' and any((c.text == '$' for c in t.children))
        if 有錢號 and t.dep_ in ('appos', 'npadvmod') and (動.pos_ == 'VERB') and ((收 := (物 if 物.dep_ == 'dobj' else next((c for c in 物.children if c.dep_ == 'dobj'), None))) is not None) and (收.i + 2 == t.i) and 是人(收) and (收.head == 動):
            改[t.i], 改[收.i] = ((動.i, 'dobj'), (動.i, 'dative'))
        if t.dep_ == 'npadvmod' and 物.pos_ == 'VERB' and (物.tag_ == 'VBN') and (t.left_edge.i == 物.i + 1) and any((c.dep_ == 'nsubjpass' and 是人(c) for c in 物.children)) and (not any((c.dep_ == 'dobj' for c in 物.children))) and (有錢號 or (t.pos_ == 'NOUN' and _有幾個(t) and (not 是時間(t)) and (主型(t) != '度量'))):
            改[t.i] = (物.i, 'dobj')
        if t.pos_ == 'NOUN' and t.dep_ == 'ccomp' and (物.pos_ == 'VERB') and (物.i + 1 < t.i) and ((收 := next((c for c in t.children if c.dep_ == 'nsubj' and any((n.dep_ == 'nummod' and n.i == c.i + 1 for n in t.children))), None)) is not None) and (收.left_edge.i == 物.i + 1) and 是人(收):
            改[t.i], 改[收.i] = ((物.i, 'dobj'), (物.i, 'dative'))
        if t.pos_ == 'NOUN' and t.dep_ == 'appos' and _有幾個(t) and _有幾個(物) and (not 是人(物)) and 文[物.i:t.i].text.count(',') and any((c.dep_ == 'conj' for c in [*t.children, *物.children, *(動.children if 動.pos_ == 'VERB' else [])])):
            改[t.i] = (物.i, 'conj')
        if t.pos_ == 'PROPN' and t.text.islower() and t.text.isalpha() and (t.dep_ in ('pobj', 'dobj', 'compound')) and (t.i > 1) and any((k.text == 'of' for k in 文[t.i - 2:t.i])):
            性[t.i] = ('NOUN', 'NNS' if t.tag_ == 'NNPS' else 'NN')
        if t.pos_ == 'NOUN' and t.dep_ in ('appos', 'conj') and _有幾個(t) and (物.dep_ == 'pobj') and (物.head.text == 'of') and (物.head.head.i < 物.i) and _有幾個(物.head.head) and (not _有幾個(物)) and (物.head.head.lemma_ == t.lemma_) and (文[t.i - 2].text in (',', 'and')):
            改[t.i] = (物.head.head.i, 'conj')
        if t.pos_ == 'NOUN' and t.i > 5 and (文[t.i - 1].pos_ == 'NUM') and (後 is not None) and (後.text.lower() in ('that', 'which')) and (文[t.i - 2].text.lower() in ('and', ',')) and ((且 := (t.i - 2 - (文[t.i - 2].text == 'and' and 文[t.i - 3].text == ','))) > 3) and (文[且 - 1].pos_ == 'ADJ') and (文[且 - 2].lemma_ == 'be') and (文[且 - 3].text.lower() == 後.text.lower()) and ((前 := 文[且 - 4]).pos_ == 'NOUN') and _有幾個(前):
            改[t.i], 改[t.i - 1] = ((前.i, 'conj'), (t.i, 'nummod'))
            改.update({i: (前.i, 'cc' if 文[i].text == 'and' else 'punct') for i in range(且, t.i - 1)})
            改[且 - 1] = (且 - 2, 'acomp')
        if t.dep_ == 'prep' and t.text.lower() in ('in', 'on', 'at') and (物.pos_ == 'ADJ') and (物.dep_ == 'acomp') and 說樣子(物.text) and (物.head.dep_ == 'relcl') and ((那裡 := next((k for k in t.ancestors if k.lemma_ == 'be' and any((c.dep_ == 'expl' for c in k.children))), None)) is not None):
            改[t.i] = (那裡.i, 'prep')
        if t.text.lower() == 'to' and 後 is not None and (後.pos_ in ('VERB', 'AUX')) and (t.i > 2) and (文[t.i - 1].pos_ == 'NUM') and (後.text == 文[t.i - 2].text) and 後.text.isalpha() and (t.i + 2 < len(文)) and (文[t.i + 2].pos_ == 'NUM') and ((動 := next((a for a in 文[t.i - 2].ancestors if a.pos_ == 'VERB' and a.i < t.i), None)) is not None):
            改[t.i], 改[後.i], 改[t.i + 2] = ((動.i, 'prep'), (t.i, 'pobj'), (後.i, 'nummod'))
            性[後.i] = ('NOUN', 'NN')
        if t.text.lower().replace('.', '') in ('am', 'pm') and t.i and ((幾 := 文[t.i - 1]).pos_ == 'NUM') and (幾.dep_ == 'pobj') and (幾.head.pos_ == 'ADP'):
            改[t.i], 改[幾.i], 性[t.i] = ((幾.head.i, 'pobj'), (t.i, 'nummod'), ('NOUN', 'NN'))
        if t.dep_ == 'conj' and t.pos_ == 'NOUN' and (物.pos_ == 'VERB') and (後 is not None) and (後.text == 'at') and (文[t.i - 1].text == 'and') and t.text.endswith('s') and (t.i + 2 < len(文)) and (':' in 文[t.i + 2].text or (t.i + 3 < len(文) and 文[t.i + 3].text.lower().replace('.', '') in ('am', 'pm'))):
            性[t.i] = ('VERB', 'VBZ')
            改.update({k.i: (t.i, 'npadvmod') for k in 文[t.i + 1:] if k.dep_ == 'npadvmod' and k.head == 物})
        if t.dep_ == 'ccomp' and t.pos_ == 'VERB' and (物.dep_ == 'ROOT') and (物.pos_ == 'VERB') and (t.i < 物.i) and (文[物.i - 1].text == ',') and any((c.dep_ == 'nsubj' for c in t.children)) and (not any((c.dep_ in ('nsubj', 'nsubjpass', 'expl') for c in 物.children))) and any((c.dep_ == 'conj' and c.pos_ == 'VERB' for c in 物.children)):
            改[t.i], 改[物.i] = ((t.i, 'ROOT'), (t.i, 'conj'))
            改.update({c.i: (t.i, 'conj') for c in 物.children if c.dep_ == 'conj' and c.pos_ == 'VERB'})
        if t.dep_ in ('ROOT', 'npadvmod') and t.pos_ == 'NOUN' and (t.i > 3) and (t.lemma_ == 'day') and (文[t.i - 2].text.lower() == 'the') and (文[t.i - 3].text.lower().replace('.', '') in ('am', 'pm')) and ((於 := next((x for x in (文[t.i - 3].head, 文[t.i - 4].head) if x.pos_ == 'ADP'), None)) is not None) and ((動 := 於.head).dep_ in ('ROOT', 'conj', 'xcomp', 'ccomp')):
            改[t.i] = (動.i, 'npadvmod')
        if t.text.lower() in ('more', 'fewer') and t.dep_ == 'advmod' and (物.dep_ == 'amod') and (物.i == t.i + 1) and 說樣子(物.text) and t.i and (文[t.i - 1].pos_ == 'NUM') and (物.head.i > 物.i):
            改[t.i] = (物.head.i, 'amod')
        if t.text.lower() == 'including' and 後 is not None and (物.pos_ != 'NOUN') and any((_有幾個(k) for k in 文[t.i + 1:t.i + 5] if k.pos_ == 'NOUN')) and (len((群們 := [k for k in 文[:t.i] if k.tag_ == 'NNS' and _有幾個(k) and (主型(k) not in ('時間', '度量', '錢'))])) == 1) and ((含 := next((k for k in 文[t.i + 1:t.i + 5] if k.pos_ == 'NOUN' and _有幾個(k)))) is not None):
            改[t.i], 改[含.i], 性[t.i] = ((群們[0].i, 'prep'), (t.i, 'pobj'), ('VERB', 'VBG'))
        if t.text.lower() == 'same' and 後 is not None and (後.text == 'as') and (物.lemma_ in ('cost', 'weigh', 'measure')) and ((幾 := next((k for k in 後.children if k.dep_ == 'pobj' and _有幾個(k)), None)) is not None):
            改[幾.i], 改[t.i], 改[後.i] = ((物.i, 'dobj'), (物.i, 'advmod'), (t.i, 'advmod'))
        if t.pos_ == 'PROPN' and t.i > 1 and (文[t.i - 1].text in (',', 'and')) and (t.dep_ in ('appos', 'npadvmod', 'conj', 'nmod', 'compound', 'nsubj')) and (not (後 is not None and 後.pos_ == 'PROPN')):
            名們, j = ([t], t.i)
            while j > 1 and (前 := 文[j - 1 - (文[j - 1].text == 'and' and 文[j - 2].text == ',')]).text in (',', 'and') and (文[前.i - 1].pos_ == 'PROPN') and (前.i < 2 or 文[前.i - 2].pos_ != 'PROPN'):
                j = 前.i - 1
                名們.append(文[j])
            尾 = t.i
            while 尾 + 2 < len(文) and 文[尾 + 1].text == ',' and (文[尾 + 2].pos_ == 'PROPN' or (文[尾 + 2].text == 'and' and 尾 + 3 < len(文) and (文[尾 + 3].pos_ == 'PROPN'))):
                尾 += 2 + (文[尾 + 2].text == 'and')
                名們.append(文[尾])
            if any((k.i + 1 < len(文) and 文[k.i + 1].text in ("'s", '’s', "'") for k in 名們)):
                名們 = []
            if len(名們) > 2 and any((k.text == 'and' for k in 文[j:尾])) and all((k.pos_ == 'PROPN' for k in 名們)) and (文[j].dep_ in ('nsubj', 'dobj', 'pobj', 'dative', 'nsubjpass')):
                改[t.i] = (j, 'conj')
            elif len(名們) > 2 and 文[j].dep_ == 'ROOT' and ((主 := next((k for k in 名們 if k.dep_ == 'nsubj' and k.head.pos_ in ('VERB', 'AUX')), None)) is not None):
                改 |= {k.i: (j, 'conj') for k in 名們 if k.i != j} | {j: (主.head.i, 'nsubj'), 主.head.i: (主.head.i, 'ROOT')}
        if t.text == 'to' and t.dep_ == 'prep' and ((子句 := next((k for k in (物, *物.ancestors) if k.pos_ == 'VERB'), None)) is not None) and (子句.dep_ == 'relcl') and ((主句 := next((k for k in 子句.ancestors if k.pos_ == 'VERB'), None)) is not None) and any((c.dep_ == 'pobj' and 是人(c) for c in t.children)) and (文法部件.動型(主句.lemma_)[0] in ('交出去', '用錢換出去')) and (文法部件.動型(子句.lemma_)[0] not in ('交出去', '用錢換出去', '移動')) and (not any((c.text == 'to' or c.dep_ == 'dative' for c in 主句.children))):
            改[t.i] = (主句.i, 'prep')
        if t.pos_ == 'NUM' and t.dep_ == 'conj' and (t.i > 1) and (文[t.i - 1].text == 'and') and (後 is not None) and (後.tag_ in ('VBD', 'VBP')) and (後.dep_ == 'conj') and (not any((c.dep_ in ('nsubj', 'nsubjpass') for c in 後.children))) and (not list(t.children)):
            改[t.i] = (後.i, 'nsubj')
        if t.text == 'to' and t.dep_ == 'aux' and (物.i == t.i + 1) and (物.pos_ == 'NOUN') and any((c.dep_ == 'nummod' for c in 物.children)) and ((從 := next((k for k in 文[:t.i] if k.text.lower() == 'from' and k.dep_ == 'prep'), None)) is not None):
            改[t.i], 改[物.i], 性[t.i] = ((從.head.i, 'prep'), (t.i, 'pobj'), ('ADP', 'IN'))
        if t.i == 3 and t.tag_ == 'NNS' and (文[0].text == 'By') and (文[1].text == 'how') and (t.dep_ in ('nsubj', 'dobj')) and ((主動 := next((k for k in 文[t.i:] if k.dep_ == 'ROOT' and k.pos_ == 'VERB'), None)) is not None):
            改[t.i] = (主動.i, 'npadvmod')
        if t.dep_ == 'prep' and t.text.lower() == 'to' and (物.dep_ == 'prep') and (物.text.lower() == 'from') and (物.head.pos_ == 'VERB'):
            改[t.i] = (物.head.i, 'prep')
        if t.tag_ == 'NNS' and t.dep_ == 'nsubj' and _有幾個(t) and (物.dep_ in ('ccomp', 'advcl')) and (物.i == t.i + 2) and (後.text == 'to') and (物.head.lemma_ in ('make', 'bake', 'cook', 'buy', 'get', 'bring')) and (物.head.i < t.i) and (not any((c.dep_ == 'dobj' for c in 物.head.children))) and (主型(t) not in ('人', '動物', '一群人')):
            改[t.i], 改[物.i] = ((物.head.i, 'dobj'), (物.head.i, 'advcl'))
        if t.pos_ == 'NOUN' and t.dep_ == 'conj' and (物.pos_ == 'VERB') and _有幾個(t) and ((前 := next((c for c in 物.children if c.dep_ == 'dobj' and 物.i < c.i < t.i and _有幾個(c)), None)) is not None) and (not any((c.pos_ in ('VERB', 'AUX') for c in t.subtree))):
            改[t.i] = (前.i, 'conj')
        if t.dep_ == 'nummod' and 物.dep_ == 'compound' and (t.i < 物.i < 物.head.i) and (後 is not None) and (後.text != '-'):
            改[t.i] = (物.head.i, 'nummod')
        if t.pos_ == 'NUM' and 物.pos_ == 'VERB' and (t.dep_ == 'attr' or (t.dep_ == 'npadvmod' and (t.i == 物.i + 1 or (t.i == 物.i + 2 and 文[t.i - 1].text.lower() in ('another', 'only', 'about'))) and (not any((c.dep_ == 'dobj' for c in 物.children))))):
            改[t.i] = (物.i, 'dobj')
        if t.dep_ == 'dative' and t.text.lower() == 'her' and (後 is not None) and (後.pos_ == 'NOUN') and (後.dep_ == 'dative') and (後.head == 物):
            改[t.i] = (後.i, 'poss')
        if t.dep_ == 'nummod' and 物.i < t.i and (後 is not None) and (後.pos_ == 'NOUN') and (後.dep_ in ('nsubj', 'nsubjpass', 'dobj', 'pobj')):
            改[t.i] = (後.i, 'nummod')
        if t.pos_ == 'NUM' and 物.pos_ == 'ADJ' and (物.dep_ == 'amod') and (物.head.i > t.i) and (後 is not None) and (後.text.lower() == 'dozen'):
            改[t.i] = (物.head.i, 'nummod')
        if t.dep_ == 'conj' and t.pos_ == 'NOUN' and (物.dep_ == 'pobj') and (物.head.text.lower() == 'of') and all((any((c.text.lower() in ('a', 'an') for c in x.children)) and any((c.text.lower() == 'of' for c in x.children)) for x in (t, 物.head.head))):
            改[t.i] = (物.head.head.i, 'conj')
        if t.dep_ == 'conj' and t.pos_ == 'NOUN' and _有幾個(t) and (物.dep_ == 'pobj') and (物.head.text.lower() == 'of') and (not _有幾個(物)) and (物.head.head.pos_ == 'NOUN') and _有幾個(物.head.head):
            改[t.i] = (物.head.head.i, 'conj')
        if t.pos_ == 'NUM' and t.i == 物.i + 1 and (物.pos_ in ('PROPN', 'NOUN')) and (物.dep_ in ('dative', 'dobj')) and (動.pos_ == 'VERB') and 是人(物) and (後 is not None) and (後.text.lower() == 'of'):
            改[t.i], 改[物.i] = ((動.i, 'dobj'), (動.i, 'dative'))
        if t.pos_ == 'PROPN' and t.dep_ in ('compound', 'nmod', 'nummod') and (物.pos_ == 'NUM') and (物.i > t.i) and (物.dep_ == 'dobj') and (物.head.pos_ == 'VERB') and (物.head.i < t.i) and 是人(t):
            改[t.i] = (物.head.i, 'dative')
        if t.dep_ == 'dobj' and 物.lemma_ in ('sit', 'lie', 'stand', 'hang') and (t.i > 物.i) and any((c.dep_ == 'prep' and c.i < 物.i for c in 物.children)) and (not any((c.dep_ in ('nsubj', 'nsubjpass') for c in 物.children))):
            改[t.i] = (物.i, 'nsubj')
        if t.tag_ == 'VBG' and t.dep_ in ('csubj', 'csubjpass') and (後 is not None) and (後.dep_ == 'dobj') and (後.head == t) and (後.tag_ == 'NNS') and t.i and (文[t.i - 1].pos_ == 'NUM') and (文[t.i - 1].head == t):
            改[後.i], 改[t.i], 改[t.i - 1] = ((物.i, 'n' + t.dep_[1:]), (後.i, 'amod'), (後.i, 'nummod'))
        if t.pos_ == 'NUM' and t.dep_ == 'attr' and any((c.text.lower() == 'times' for c in t.children)) and ((形 := next((c for c in t.children if c.dep_ == 'amod' and c.i > t.i), None)) is not None):
            改[t.i], 改[形.i] = ((形.i, 'npadvmod'), (物.i, 'acomp'))
        if t.dep_ == 'advmod' and (是 := (物.head if 物.pos_ == 'ADV' else 物)).lemma_ == 'be' and (t.i > 是.i + 2) and ((位 := 文[t.i - 1]).pos_ == 'NOUN') and (位.head in (是, 物, t)) and (文[t.i - 2].pos_ == 'NUM') and (文[t.i - 2].head == 位) and _說多大(t.text.lower()):
            改[t.i], 改[位.i], 性[t.i] = ((是.i, 'acomp'), (t.i, 'npadvmod'), ('ADJ', 'JJ'))
        if t.pos_ == 'NUM' and t.dep_ == 'dobj' and (文[t.i + 1:t.i + 3].text.lower() == 'times as') and (t.i + 3 < len(文)) and (文[t.i + 3].dep_ == 'advmod') and (文[t.i + 3].head == 物):
            改[t.i] = (t.i + 3, 'npadvmod')
        if t.pos_ == 'NUM' and t.dep_ == 'dobj' and (t.i + 2 < len(文)) and (文[t.i + 1].text.lower() in ('more', 'fewer')) and (文[t.i + 2].dep_ == 'npadvmod') and (文[t.i + 2].head == 物) and (文[t.i + 1].head == 文[t.i + 2]):
            改[t.i], 改[t.i + 2] = ((t.i + 2, 'nummod'), (物.i, 'dobj'))
        if t.dep_ == 'pobj' and 物.dep_ == 'prt' and (t.i > 物.i) and any((c.dep_ == 'nummod' for c in t.children)) and (not any((c.dep_ == 'dobj' for c in 物.head.children))):
            改[t.i] = (物.head.i, 'dobj')
        if t.text.lower() in ('most', 'least') and t.i and (文[t.i - 1].text.lower() == 'at') and (t.i + 1 < len(文)) and (文[t.i + 1].pos_ == 'NUM') and (物 == 文[t.i + 1]):
            介, 名 = (文[t.i - 1], 物.head if 物.dep_ == 'nummod' else 物)
            改[介.i] = (t.i, 'advmod')
            if 名.dep_ == 'pobj' and 名.head == 介:
                改[名.i] = (介.head.i, 'dobj')
        if t.text.lower() == 'times' and t.i > 1 and (t.i + 2 < len(文)) and (文[t.i - 1].pos_ == 'NUM') and (文[t.i - 2].text.lower() == 'than') and (文[t.i + 1].text.lower() == 'the') and (文[t.i + 2].pos_ == 'NOUN') and (文[t.i + 2].head != 文[t.i - 2]):
            改[t.i - 1], 改[t.i + 2] = ((t.i + 2, 'nummod'), (t.i - 2, 'pobj'))
        elif t.text.lower() == 'times' and t.i > 1 and (t.i + 2 < len(文)) and (文[t.i - 1].pos_ == 'NUM') and (文[t.i - 1].dep_ == 'pobj') and (文[t.i - 2].text.lower() == 'than') and (文[t.i + 1].text.lower() == 'the') and (文[t.i + 2].head == 文[t.i - 2]):
            改[t.i - 1] = (t.i + 2, 'nummod')
        if t.text.lower() == 'times' and t.i and (文[t.i - 1].pos_ == 'NUM') and (文[t.i - 1].dep_ == 'dobj') and (物 == 文[t.i - 1]) and (文[t.i + 1:t.i + 4].text.lower() == 'as much as'):
            多, 比 = (文[t.i + 2], 文[t.i + 3])
            改[物.i], 改[t.i], 改[多.i], 改[t.i + 1], 改[比.i] = ((t.i, 'nummod'), (多.i, 'npadvmod'), (物.head.i, 'dobj'), (多.i, 'advmod'), (多.i, 'prep'))
        if t.dep_ == 'npadvmod' and 物.tag_ == 'VBG' and (物.dep_ == 'advcl') and (物.head.i == t.i - 2) and (物.head.lemma_ in ('spend', 'take')) and _有幾個(t):
            改[t.i] = (物.head.i, 'dobj')
        if t.text.lower() == 'at' and t.dep_ == 'prep' and (物.dep_ == 'pobj') and (物.pos_ == 'NOUN') and (物.head.head.pos_ == 'VERB') and any((k.dep_ == 'pobj' and any((c.text.lower() == 'per' for c in k.children)) for k in t.children)):
            改[t.i] = (物.head.head.i, 'prep')
        if t.lemma_ == 'have' and t.dep_ == 'aux' and (物.tag_ == 'VBZ') and (t.i > 1) and (文[t.i - 1].pos_ == 'PROPN') and (文[t.i - 2].pos_ == 'NOUN'):
            改[t.i], 改[t.i - 1], 性[t.i] = ((t.i - 2, 'relcl'), (t.i, 'nsubj'), ('VERB', 'VBZ'))
        if t.dep_ == 'dative' and 物.lemma_ == 'take' and any((c.dep_ == 'nsubj' and c.text.lower() == 'it' for c in 物.children)) and ((做 := next((c for c in 物.children if c.dep_ == 'xcomp'), None)) is not None) and 是人(t):
            改[t.i] = (做.i, 'nsubj')
        if t.dep_ == 'prep' and t.text.lower() == 'with' and (物.pos_ == 'VERB') and ((受 := next((c for c in 物.children if c.dep_ == 'dobj' and c.i < t.i), None)) is not None) and (not any((x.pos_ == 'ADP' for x in 文[受.i:t.i]))) and any((k.dep_ == 'pobj' and any((o.text.lower() == 'of' and any((_有幾個(u) and 主型(u) == '度量' for u in o.children)) for o in k.children)) for k in t.children)):
            改[t.i] = (受.i, 'prep')
        if t.pos_ == 'NOUN' and t.dep_ in ('nmod', 'compound') and (物.pos_ == 'NOUN') and (t.i < 物.i) and (not wn.synsets(t.text.lower(), 'n')) and wn.synsets(t.text.lower(), 'a'):
            改[t.i], 性[t.i] = ((物.i, 'amod'), ('ADJ', 'JJ'))
        if t.pos_ == 'NUM' and t.dep_ == 'appos' and (物.pos_ == 'NUM') and any((c.dep_ == 'conj' and c.pos_ == 'NUM' and (c.i > t.i) for c in 物.children)):
            改[t.i] = (物.i, 'conj')
        if t.dep_ == 'npadvmod' and _有幾個(t) and (物.pos_ == 'ADJ') and (物.dep_ == 'ccomp') and (物.head.lemma_ == 'have') and (t.i < 物.i) and (not any((c.dep_ in ('nsubj', 'dobj') for c in 物.children))):
            改[t.i], 改[物.i] = ((物.head.i, 'dobj'), (物.head.i, 'oprd'))
        if t.dep_ == 'npadvmod' and 是時間(t) and (物.pos_ in ('NUM', 'NOUN', 'SYM')) and any((c.text.lower() in ('this', 'last', 'next') for c in t.children)) and ((上 := next((a for a in t.ancestors if a.pos_ == 'VERB'), None)) is not None):
            改[t.i] = (上.i, 'npadvmod')
        if (t.dep_ == 'prep' or (t.dep_ == 'conj' and t.pos_ == 'ADP')) and t.text.lower() == 'for' and (物.lemma_ in 表()['打算的動詞']) and ((做 := next((c for c in 物.children if c.dep_ == 'xcomp' and c.i < t.i), None)) is not None):
            改[t.i] = (做.i, 'prep')
        if t.dep_ == 'ROOT' and t.pos_ == 'NOUN' and 是時間(t) and ((做 := next((c for c in t.children if c.dep_ == 'relcl' and any((k.dep_ == 'nsubj' for k in c.children))), None)) is not None) and (not any((x.text.lower() in ('that', 'which', 'when') for x in 文[t.i:做.i]))):
            改[做.i], 改[t.i] = ((做.i, 'ROOT'), (做.i, 'npadvmod'))
            改 |= {c.i: (做.i, c.dep_) for c in t.children if c.dep_ == 'punct'}
        if len(t.text) == 1 and t.text.isupper() and (t.text != 'I') and t.i and ((名 := next((c for c in t.children if c.dep_ == 'compound' and c.i == t.i - 1 and (c.pos_ in ('NOUN', 'PROPN', 'VERB'))), None)) is not None) and wn.synsets(名.text.lower(), 'n') and (名.text.lower() not in 句子成分._表()[2]):
            頭名 = 物.i - 1 if len(物.text) == 1 and 物.text.isupper() and (性.get(物.i, ('',))[0] == 'SYM') else 物.i
            改[名.i], 性[名.i] = ((名.i if t.dep_ == 'ROOT' else 頭名, t.dep_), ('NOUN', 'NN'))
            改 |= {c.i: (名.i, c.dep_) for c in t.children if c != 名}
            改[t.i], 性[t.i] = ((名.i, 'appos'), ('SYM', 'SYM'))
        if t.dep_ == 'dobj' and t.pos_ == 'PRON' and (物.dep_ == 'relcl') and 是人(t) and (文法部件.動型(文法部件._原(物.text))[0] == '交出去') and (not any((c.dep_ in ('dobj', 'dative') and c != t or c.text.lower() in ('to', 'that', 'which') for c in 物.children))):
            改[t.i] = (物.i, 'dative')
        if t.dep_ == 'ROOT' and t.tag_ == 'NNS' and t.i and ((主 := 文[t.i - 1]).dep_ == 'compound') and (主.head == t) and (主.tag_ == 'NN') and (後 is not None) and (後.dep_ == 'det') and (後.head.dep_ in ('appos', 'dobj')) and (後.head.head == t) and 詞形.查動詞(詞形.幹(t.text.lower()) or ''):
            性[t.i], 改[t.i], 改[主.i], 改[後.head.i] = (('VERB', 'VBZ'), (t.i, 'ROOT'), (t.i, 'nsubj'), (t.i, 'dobj'))
            改.update({c.i: (主.i, c.dep_) for c in 文[:主.i] if 改.get(c.i, (c.head.i,))[0] == t.i})
        if t.pos_ == 'VERB' and t.dep_ in ('nsubj', 'dobj', 'pobj') and any((c.dep_ == 'det' and c.i < t.i for c in t.children)):
            改[t.i], 性[t.i] = ((t.head.i, t.dep_), ('NOUN', 'NN'))
        if t.tag_ == 'VBG' and t.pos_ == 'VERB' and (t.dep_ == 'pobj') and (物.text.lower() in ('after', 'before', 'while', 'by', 'without')):
            改[t.i] = (物.i, 'pcomp')
        if t.dep_ == 'prep' and t.text.lower() == 'to' and (物.lemma_ == 'be') and (物.dep_ == 'relcl') and ((上 := next((a for a in 物.ancestors if a.pos_ == 'VERB'), None)) is not None) and (not any((c.text.lower() == 'to' for c in 上.children))):
            改[t.i] = (上.i, 'prep')
        if t.dep_ == 'conj' and t.pos_ == 'NOUN' and any((c.dep_ == 'relcl' for c in t.children)) and ((子 := next((a for a in t.ancestors if a.dep_ == 'relcl'), None)) is not None) and (子.head.pos_ == 'NOUN') and (物.i > 子.i) and (物.pos_ in ('NUM', 'SYM', 'VERB')):
            改[t.i] = (子.head.i, 'conj')
        if t.dep_ == 'relcl' and t.tag_ == 'VBZ' and (物.tag_ == 'NNS') and any((c.dep_ == 'nsubj' and c.text.lower() in ('that', 'which') for c in t.children)) and ((單 := next((a for a in 物.ancestors if a.tag_ == 'NN' and a.i < 物.i), None)) is not None):
            改[t.i] = (單.i, 'relcl')
        if t.dep_ == 'npadvmod' and t.pos_ == 'PROPN' and (物.pos_ in ('VERB', 'AUX')) and ((乙 := next((c for c in t.children if c.dep_ == 'appos' and c.pos_ == 'PROPN'), None)) is not None) and ((丙 := next((c for c in 物.children if c.dep_ == 'nsubj' and c.i > 乙.i), None)) is not None) and any((x.text.lower() == 'and' for x in 文[乙.i:丙.i])):
            改[t.i], 改[乙.i], 改[丙.i] = ((物.i, 'nsubj'), (t.i, 'conj'), (乙.i, 'conj'))
        if t.pos_ == 'ADV' and t.dep_ == 'nsubj' and t.text[0].isupper() and 句子成分.是人名(t.text):
            改[t.i], 性[t.i] = ((物.i, 'nsubj'), ('PROPN', 'NNP'))
        if t.dep_ == 'prep' and t.text.lower() in ('on', 'in', 'into', 'onto') and (物.dep_ == 'pobj') and (物.head.text.lower() == 'with') and ((上 := next((a for a in 物.ancestors if a.pos_ == 'VERB'), None)) is not None) and (文法部件.動型(文法部件._原(上.text))[0] == '放') and (not any((c.dep_ == 'prep' and c.i > 上.i and (c.text.lower() != 'with') for c in 上.children))):
            改[t.i] = (上.i, 'prep')
        if t.dep_ == 'nsubj' and 後動主(t) and any((c.dep_ == 'det' and c.text.lower() in ('each', 'every') for c in t.children)):
            改[t.i] = (物.i, 'npadvmod')
        if t.text.lower() == 'each' and t.dep_ == 'nsubj' and (物.dep_ == 'relcl') and t.i and (文[t.i - 1].tag_ in ('WDT', 'WP')) and (文[t.i - 1].head == 物):
            改[t.i], 改[t.i - 1] = ((物.i, 'advmod'), (物.i, 'nsubj'))
        if t.text.lower() == 'total' and t.pos_ == 'NOUN' and ((錢 := next((c for c in t.children if c.dep_ == 'nummod' and c.i == t.i - 1 and c.i and (文[c.i - 1].text == '$')), None)) is not None) and (not any((c.i > t.i for c in t.children))):
            改[錢.i], 改[t.i], 性[t.i] = ((物.i if t.dep_ != 'ROOT' else 錢.i, t.dep_), (錢.i, 'advmod'), ('ADV', 'RB'))
        if t.text.lower() in ('many', 'much') and t.i and (文[t.i - 1].text.lower() == 'how') and (t.dep_ in ('nummod', 'amod', 'quantmod')) and ((隔 := next((x.i for x in 文[t.i + 1:物.i] if x.pos_ in ('AUX', 'VERB') and x.dep_ != 'compound' and (x.dep_ != 'amod')), None)) is not None) and (物.head != 物):
            近 = next((x for x in reversed(文[t.i + 1:隔]) if x.pos_ in ('NOUN', 'PROPN') and x.head.i >= 隔 or (x.pos_ in ('NOUN', 'PROPN') and x.i == 隔 - 1)), None)
            if 近 is not None:
                改[t.i], 改[近.i] = ((近.i, 'nummod'), (物.head.i, 'npadvmod' if 是時間(近) or 近.text.lower() == 'times' else 'dobj'))
            else:
                改[t.i] = (物.head.i, 'dobj')
        if t.dep_ == 'npadvmod' and t.pos_ == 'PROPN' and (not 是時間(t)) and (t.i + 2 < len(文)) and (後 is not None) and (後.text == ',') and ((乙 := 文[t.i + 2]).pos_ == 'PROPN') and (乙.dep_ == 'nsubj') and (乙.head == 物) and any((c.dep_ == 'conj' for c in 乙.children)):
            改[t.i], 改[乙.i] = ((物.i, 'nsubj'), (t.i, 'conj'))
        if t.pos_ in ('ADP', 'SCONJ') and t.dep_ == 'prep' and (t.i > 1) and ((前 := 文[t.i - (2 if 文[t.i - 1].text.lower() == 'not' else 1)]).pos_ in ('NOUN', 'PROPN')) and (文[t.i - 1].text.lower() == 'not' or t.text.lower() in (*表()['在外面的介詞'], *表()['除外的介詞'])) and (物 != 前) and (物.pos_ in ('VERB', 'AUX', 'NOUN')):
            改[t.i] = (前.i, 'prep')
        if t.tag_ == 'VB' and t.dep_ in ('ccomp', 'advcl', 'xcomp') and (物.lemma_ in ('need', 'want', 'have')) and (t.i == 物.i + 2) and (文[t.i - 1].text.lower() == 'to') and (not any((c.dep_ == 'dobj' and c.i > t.i for c in t.children))) and ((多 := next((x.head for x in 文[:物.i] if x.text.lower() in ('many', 'much') and x.i and (文[x.i - 1].text.lower() == 'how') and (x.head.pos_ == 'NOUN') and (x.head.head in (t, 物))), None)) is not None):
            改[t.i], 改[多.i] = ((多.i, 'relcl'), (物.i, 'dobj'))
        if t.lemma_ == 'be' and (串 := _一串光數(文, t.i + 1)):
            改[串[0]] = (t.i, 'attr')
            改 |= {後位: (前位, 'conj') for 前位, 後位 in zip(串, 串[1:])}
            改 |= {x.i: (串[-2], 'cc' if x.pos_ == 'CCONJ' else 'punct') for x in 文[串[-2] + 1:串[-1]]}
        在 = t.dep_ == 'prep' and t.text.lower() in ('in', 'on', 'at') and any((k.dep_ == 'pobj' and (not 是時間(k)) and (k.text.lower() not in ('beginning', 'end', 'start')) for k in t.children))
        if 在 and 物.pos_ == 'NOUN' and (物.dep_ in ('attr', 'conj', 'pobj')) and ((是 := next((a for a in 物.ancestors if a.lemma_ == 'be'), None)) is not None) and any((c.dep_ == 'expl' and c.text.lower() == 'there' for c in 是.children)) and all((x.pos_ != 'VERB' and x.lemma_ != 'with' for x in 文[是.i + 1:t.i])):
            改[t.i] = (是.i, 'prep')
        if 在 and 物.lemma_ == 'have' and t.i and ((受 := next((c for c in 物.children if c.dep_ == 'dobj' and c.i == t.i - 1 and _有幾個(c)), None)) is not None):
            改[t.i] = (受.i, 'prep')
        if 在 and 物.pos_ == 'NOUN' and (物.dep_ == 'dobj') and (t.text.lower() != 'at') and (文法部件.動型(文法部件._原(物.head.text))[0] == '放'):
            改[t.i] = (物.head.i, 'prep')
        if t.text in ('.', '?', '!') and t.pos_ == 'PUNCT' and (t.dep_ != 'punct') and (t.dep_ != 'ROOT') and (t.i == len(文) - 1):
            改[t.i] = (物.i, 'punct')
        if t.text.lower() == 'now' and t.dep_ == 'advmod' and (物.dep_ == 'dobj') and (t.i == 物.i + 1):
            改[t.i] = (物.head.i, 'advmod')
        if t.text.lower() == 'each' and t.dep_ == 'dep' and (物.pos_ == 'VERB') and (t.i < 物.i):
            改[t.i] = (物.i, 'advmod')
        if t.dep_ == 'nmod' and t.text.lower() in ('next', 'last') and 是時間(物):
            改[t.i] = (物.i, 'amod')
        if t.dep_ == 'prt' and any((k.dep_ == 'pobj' for k in t.children)):
            改[t.i] = (物.i, 'prep')
        if t.dep_ == 'prep' and t.text.lower() == 'to' and (物.dep_ == 'pobj') and (物.head.text.lower() == 'of') and (物.head.head.lemma_ == 'ratio'):
            改[t.i] = (物.head.head.i, 'prep')
        if 在 and 是份(物) and ((裡 := next((k for c in 物.children if c.text.lower() == 'of' and c.i < t.i for k in c.children if k.dep_ == 'pobj' and k.pos_ == 'NOUN'), None)) is not None) and (t.i == max((x.i for x in 裡.subtree if x.i < t.i)) + 1):
            改[t.i] = (裡.i, 'prep')
        if t.dep_ == 'quantmod' and t.text.lower() == 'to' and (物.dep_ in ('pobj', 'nummod')) and ((從 := next((a for a in 物.ancestors if a.dep_ == 'prep'), None)) is not None) and (從.text.lower() == 'from') and (從.i < t.i) and (從.head.pos_ == 'VERB') and (文[t.i - 1].i > 從.i) and 換寫.說在變(換寫._前面的字(文.text[:從.idx])):
            末, 前頭 = (next((k for k in 從.children if k.dep_ == 'pobj' and k.i > t.i), 物), 文[t.i - 1])
            改 |= {前頭.i: (從.i, 'pobj'), t.i: (從.head.i, 'prep'), 末.i: (t.i, 'pobj')}
            改 |= {k.i: (前頭.i, 'nummod' if k.pos_ == 'NUM' else 'quantmod') for k in 文[從.i + 1:t.i - 1]}
            改 |= {k.i: (從.head.i, k.dep_) for k in 從.children if k.dep_ == 'npadvmod'}
            性[t.i] = ('ADP', 'IN')
        if t.dep_ == 'ccomp' and 物.lemma_ == 'be' and any((c.text.lower() == 'it' and c.dep_ == 'nsubj' for c in 物.children)) and any((c.dep_ == 'nsubj' and c.text.lower() in ('who', 'that') for c in t.children)) and ((誰 := next((c for c in 物.children if c.dep_ == 'attr' and c.i < t.i), None)) is not None):
            改[t.i] = (誰.i, 'relcl')
        if t.dep_ == 'prep' and t.text.lower() == 'on' and (t.i > 物.i) and ((花 := next((a for a in t.ancestors if a.lemma_ == 'spend'), None)) is not None) and (花 != 物) and any((a.dep_ == 'pcomp' for a in [物, *物.ancestors] if a.i > 花.i)) and (not any((c.text.lower() == 'on' for c in 花.children))) and any((k.dep_ == 'pobj' and (not 是時間(k)) for k in t.children)):
            改[t.i] = (花.i, 'prep')
        if t.dep_ in ('acl', 'relcl') and t.tag_ in ('VBN', 'VBD') and (t.i == 物.i + 1) and (物.pos_ == 'NOUN') and (物.dep_ == 'ROOT' or (物.dep_ == 'conj' and 物.head.pos_ == 'VERB')) and (t.lemma_ == 'leave') and (not any((c.dep_ in ('agent', 'nsubj', 'aux', 'auxpass') for c in t.children))) and (not (後 is not None and 後.text.lower() in ('by', 'to', 'in', 'on', 'over'))):
            改[t.i], 改[物.i], 性[t.i] = ((t.i if 物.dep_ == 'ROOT' else 物.head.i, 物.dep_), (t.i, 'nsubj'), ('VERB', 'VBD'))
            改 |= {c.i: (t.i, c.dep_) for c in 物.children if c.dep_ == 'punct' and c != t}
        if t.text.lower() in ('on', 'off') and t.dep_ in ('advmod', 'prt', 'prep') and (物.lemma_ == 'be') and (t.i > 物.i) and (後 is None or 後.is_punct or 後.dep_ == 'cc') and (not any((True for _ in t.children))) and (not any((c.dep_ in ('attr', 'acomp') for c in 物.children))):
            改[t.i], 性[t.i] = ((物.i, 'acomp'), ('ADJ', 'JJ'))
        if t.dep_ == 'prep' and t.text.lower() in 表()['除外的介詞'] and (物.lemma_ == 'be') and t.i and (文[t.i - 1].text.lower() == 'there') and (們 := [c for c in 物.children if c.dep_ in ('nsubj', 'attr') and c.pos_ == 'NOUN']):
            改[t.i] = (們[0].i, 'prep')
        if t.dep_ == 'npadvmod' and t.pos_ == 'NOUN' and any((c.dep_ == 'nummod' for c in t.children)) and (物.pos_ == 'ADP') and (物.i == t.i + 1) and (物.head.pos_ == 'VERB') and (not any((c.dep_ == 'dobj' for c in 物.head.children))) and (主型(t) == '度量'):
            改[t.i] = (物.head.i, 'npadvmod')
        if t.dep_ == 'npadvmod' and 物.pos_ == 'VERB' and _有幾個(t) and (t.i == 物.i + 2) and 是時間(t) and (文法部件.主型(t.text.lower()) != '時間') and (not any((c.dep_ == 'dobj' for c in 物.children))):
            改[t.i] = (物.i, 'dobj')
        if t.text.lower() == 'times' and t.dep_ == 'quantmod' and (物.pos_ == 'NUM') and (物.i == t.i - 1) and (物.dep_ == 'dobj') and (後 is not None) and (後.text.lower() in ('a', 'an', 'each', 'every', 'per')):
            改 |= {t.i: (物.head.i, 'npadvmod'), 物.i: (t.i, 'nummod')}
        if t.text.lower() == 'times' and 物.pos_ == 'NUM' and (物.i == t.i - 1) and (物.dep_ == 'dobj') and ((多 := next((c for c in 物.head.children if c.dep_ == 'dobj' and c.i > t.i and (c.text.lower() in ('many', 'much'))), None)) is not None):
            改[物.i] = (多.i, 'nummod')
        if t.text.lower() == 'times' and 物.pos_ == 'NUM' and (物.i == t.i - 1) and (物.dep_ == 'dobj') and ((多 := next((c for c in 物.children if c.dep_ == 'amod' and c.i == t.i + 2 and (c.text.lower() in ('many', 'much'))), None)) is not None):
            改 |= {多.i: (物.head.i, 'dobj'), 物.i: (多.i, 'nummod')}
        if t.pos_ == 'NUM' and t.dep_ == 'npadvmod' and (物.pos_ == 'VERB') and (後 is not None) and 後.is_punct and (文[t.i - 1].dep_ == 'prt') and (not 文法部件.走動(物.lemma_)) and (not any((c.dep_ in ('dobj', 'nsubjpass') for c in 物.children))):
            改[t.i] = (物.i, 'dobj')
        if t.text.lower() == 'times' and t.dep_ in ('npadvmod', 'appos') and _有幾個(t) and (物.pos_ == 'NOUN') and _有幾個(物) and (物.i < t.i) and ((上 := next((a for a in 物.ancestors if a.pos_ == 'VERB'), None)) is not None) and (後 is None or 後.is_punct or 後.text.lower() in ('a', 'an', 'each', 'every', 'per', 'this', 'last')):
            改[t.i] = (上.i, 'npadvmod')
        if 是溫標(t):
            度 = 文[t.i - 1]
            改 |= {c.i: (度.i, c.dep_) for c in (*t.children, *度.children) if c.i < 度.i and (c.dep_ == 'nummod' or c.i not in 改)}
            改 |= {度.i: (物.i, t.dep_)} if 度.head.i == t.i else {}
            改[t.i] = (度.i, 'amod')
        if t.dep_ == 'npadvmod' and t.tag_ == 'NNS' and _有幾個(t) and (主型(t) not in ('時間', '度量')) and (物.i == t.i + 1) and (物.dep_ == 'advmod') and 物.text.endswith('ly') and (物.head.pos_ == 'VERB') and (物.head.i < t.i) and (not any((c.dep_ == 'dobj' for c in 物.head.children))):
            改[t.i] = (物.head.i, 'dobj')
        if t.dep_ == 'advmod' and t.text.lower() in ('earlier', 'later') and (物.dep_ == 'npadvmod') and (物.pos_ in ('NOUN', 'PROPN')) and (物.head.pos_ == 'VERB') and 是時間(物) and (not list(t.children)):
            改[t.i] = (物.head.i, 'advmod')
            continue
        if t.dep_ == 'npadvmod' and _有幾個(t) and (物.text.lower() == 'from') and (物.i == t.i + 1) and (物.head.lemma_ == 'be') and (主型(t) == '度量') and (not any((c.dep_ in ('attr', 'acomp') for c in 物.head.children))):
            改[t.i] = (物.head.i, 'attr')
        if t.dep_ == 'nsubj' and t.pos_ == 'NOUN' and ((間 := next((x for x in reversed(文[:t.i]) if x.text.lower() == 'between'), None)) is not None) and (間.head.dep_ == 'nsubj') and (間.head.head == 物) and ((甲 := next((c for c in 間.children if c.dep_ == 'pobj'), None)) is not None) and any((c.text.lower() == 'and' and c.i < t.i for c in 甲.children)) and (not any((c.dep_ == 'conj' for c in 甲.children))):
            改[t.i] = (甲.i, 'conj')
        if t.text.lower() == 'in' and t.dep_ == 'prep' and (文[t.i + 1:t.i + 3].text.lower() == 'the end') and (物.pos_ in ('NOUN', 'PROPN', 'NUM')) and (not (t.i + 3 < len(文) and 文[t.i + 3].text.lower() == 'of')) and ((上 := next((a for a in 物.ancestors if a.pos_ in ('VERB', 'AUX')), None)) is not None):
            改[t.i] = (上.i, 'prep')
        if t.text.lower() == 'once' and t.dep_ == 'advmod' and (物.pos_ == 'VERB'):
            改 |= {c.i: (物.i, 'dobj' if c.i < t.i else 'npadvmod') for c in t.children if c.dep_ == 'npadvmod' and _有幾個(c)}
        if t.text.lower() in 數詞.次數詞 and 物.dep_ == 'npadvmod' and (物.head.pos_ == 'VERB') and (後 is not None) and (後.text.lower() in ('a', 'an', 'each', 'every', 'per', 'this', 'last')) and 是時間(物):
            改[t.i], 性[t.i] = ((物.head.i, 'advmod'), ('ADV', 'RB'))
        if t.text.lower() == 'using' and t.dep_ in ('ccomp', 'acl') and ((料 := next((c for c in t.children if c.dep_ == 'nsubj'), None)) is not None) and (物.pos_ == 'VERB') and (not 是人(料)) and (not any((c.dep_ == 'dobj' for c in 物.children))):
            改[料.i], 改[t.i] = ((物.i, 'dobj'), (物.i, 'advcl'))
        if t.text.lower() in ('more', 'less') and t.dep_ in ('dobj', 'dative', 'npadvmod', 'oprd') and (t.i > 1) and (文[t.i - 1].pos_ == 'NUM') and (文[t.i - 2].text == '$') and (文[t.i - 1].head == 物) and (not (後 is not None and 後.text.lower() == 'than')):
            改[t.i] = (t.i - 1, 'amod')
        if t.dep_ == 'appos' and t.pos_ == 'PROPN' and (物.pos_ == 'PROPN') and 是時間(t) and 是時間(物) and any((c.dep_ == 'conj' for c in 物.children)):
            改[t.i] = (物.i, 'conj')
        if t.dep_ == 'dobj' and t.text.lower() in 數詞.倍數詞 and (後 is not None) and (後.text.lower() == 'the') and (後.head.dep_ == 'dobj') and (後.head.head == 物):
            改[t.i], 性[t.i] = ((後.head.i, 'predet'), ('DET', 'PDT'))
        if t.dep_ == 'prep' and t.text.lower() == 'with' and (物.pos_ == 'VERB') and t.i and (文[t.i - 1].dep_ == 'pobj') and (文[t.i - 1].head.text.lower() == 'to') and (文[t.i - 1].pos_ in ('NOUN', 'PROPN')) and 是人(文[t.i - 1]) and any((k.dep_ == 'pobj' and _有幾個(k) for k in t.children)):
            改[t.i] = (t.i - 1, 'prep')
        if t.dep_ == 'nmod' and t.i > 1 and (文[t.i - 1].text == '-') and (文[t.i - 2].pos_ == 'NUM') and (物.pos_ == 'NOUN'):
            改[t.i] = (物.i, 'compound')
        if t.text.lower() == 'much' and t.dep_ == 'advmod' and (物.pos_ == 'VERB') and (1 < t.i < len(文) - 1) and (文[t.i - 1].text.lower() == 'as' == 文[t.i + 1].text.lower()):
            受們 = [c for c in 物.children if c.dep_ == 'dobj']
            if not 受們 or (受們 == [文[t.i - 2]] and 文[t.i - 2].text.lower() == 'times'):
                改[t.i] = (物.i, 'dobj')
                改 |= {c.i: (t.i, 'npadvmod') for c in 受們}
        if t.text.lower() == 'for' and t.dep_ == 'prep' and (物.dep_ == 'pobj') and (物.head.dep_ == 'prep') and (物.head.text.lower() in ('from', 'at', 'in')) and ((上 := next((a for a in 物.ancestors if a.pos_ == 'VERB'), None)) is not None):
            改[t.i] = (上.i, 'prep')
        if t.i == 0 and t.dep_ == 'compound' and (物.pos_ == 'PROPN') and (物.head.pos_ == 'VERB') and 是時間(t):
            改[t.i] = (物.head.i, 'npadvmod')
        elif t.i == 0 and t.dep_ == 'compound' and (物.pos_ == 'PROPN') and (物.head.pos_ == 'VERB') and 只是副詞(t.text):
            改[t.i], 性[t.i] = ((物.head.i, 'advmod'), ('ADV', 'RB'))
        if t.i == 0 and t.dep_ == 'advmod' and (後 is not None) and (後.pos_ == 'VERB') and (物 == 後) and 句子成分.是人名(t.text) and (not any((c.dep_ in ('nsubj', 'nsubjpass') for c in 後.children))):
            改[t.i], 性[t.i] = ((後.i, 'nsubj'), ('PROPN', 'NNP'))
        if 物.dep_ == 'dobj' and t.dep_ in ('nmod', 'compound', 'npadvmod', 'poss', 'appos', 'amod') and (t.pos_ in ('PROPN', 'NOUN')) and (t.i < 物.i) and (後 is not None) and (後.pos_ in ('NUM', 'DET')) and (後.i < 物.i) and 是人(t):
            改[t.i] = (物.head.i, 'dative')
            if 後.head == t:
                改[後.i] = (物.i, 後.dep_)
            if t.i and 文[t.i - 1].pos_ == 'DET':
                改[t.i - 1] = (t.i, 'det')
        if t.dep_ == 'npadvmod' and t.pos_ == 'PROPN' and 是人(t) and (t.i < 物.i) and (物.pos_ == 'VERB') and (not any((c.dep_ in ('nsubj', 'nsubjpass') for c in 物.children))) and (物.dep_ in ('ROOT', 'conj', 'ccomp')):
            改[t.i] = (物.i, 'nsubj')
        右 = max((c.i for c in t.subtree), default=t.i) + 1 if t.dep_ in ('dobj', 'conj') else t.i + 1
        右 += 右 < len(文) and 文[右].pos_ == 'ADV'
        後動 = 文[右] if 右 < len(文) else t
        if 後動.pos_ == 'VERB' and (後動.dep_ == 'conj' or (後動.dep_ == 'xcomp' and t.dep_ == 'conj' and (後動.tag_ in ('VB', 'VBP')) and (not any((c.dep_ == 'aux' for c in 後動.children))) and (後動.head.lemma_ not in ('let', 'make', 'help', 'have')))) and (t.pos_ in ('NOUN', 'PROPN', 'PRON')) and (t.dep_ in ('dobj', 'conj', 'appos', 'nsubj', 'dep', 'npadvmod')) and (物 != 後動) and (not any((c.dep_ in ('nsubj', 'nsubjpass', 'auxpass') for c in 後動.children))):
            左 = min((c.i for c in t.subtree if c.i <= t.i))
            if 左 and 文[左 - 1].dep_ == 'cc' and (文[左 - 1].i > 後動.head.i):
                改[t.i] = (後動.i, 'nsubj')
        if t.dep_ in ('compound', 'nummod', 'nmod') and 物.pos_ == 'VERB' and (t.i + 1 == 物.i or (t.i + 2 == 物.i and 文[t.i + 1].text.lower() in ('more', 'others'))) and (t.pos_ in ('NOUN', 'PROPN', 'NUM')) and (not any((c.dep_ in ('nsubj', 'nsubjpass') for c in 物.children))):
            改[t.i] = (物.i, 'nsubj')
            for c in 物.children:
                if c.i < t.i and c.dep_ in ('poss', 'det', 'amod', 'nummod', 'compound'):
                    改[c.i] = (t.i, c.dep_)
        if t.dep_ == 'poss' and t.text.lower() in ('her', 'his') and (後 is not None) and (後.pos_ == 'NUM') and (後.i < 物.i) and (物.dep_ == 'dobj') and (t.i == 物.head.i + 1) and (t.text.lower() == 'her'):
            原 = 文法部件._原(物.head.text)
            if (文法部件.動型(原)[0] == '交出去' or (文法部件.動型(原)[0] in ('拿到', '做出', '用錢換進來', '用錢換出去') and (原 != 'find' or any((c.text.lower() == 'more' for c in 物.subtree))))) and (not any((c.text.lower() == 'to' for h in (物, 物.head) for c in h.children))):
                改[t.i] = (物.head.i, 'dative')
        if t.dep_ == 'dative' and t.text.lower() == 'her' and (後 is not None) and (後.pos_ == 'NUM') and any((c.text.lower() == 'to' and c.i > t.i for h in [物, *(k for k in 物.children if k.dep_ == 'dobj')] for c in h.children)):
            東 = next((k for k in 物.children if k.dep_ == 'dobj' and k.i > t.i), None)
            if 東 is not None:
                改[t.i] = (東.i, 'poss')
        if t.text.lower() == 'left' and t.pos_ == 'VERB' and any((c.dep_ == 'auxpass' and c.lemma_ == 'be' for c in t.children)) and (not any((c.dep_ in ('agent', 'dobj') or c.text.lower() == 'with' for c in t.children))):
            是 = next((c for c in t.children if c.dep_ == 'auxpass'))
            改[是.i], 改[t.i] = ((是.i if t.dep_ == 'ROOT' else t.head.i, t.dep_), (是.i, 'advmod'))
            for c in t.children:
                if c != 是:
                    改[c.i] = (是.i, 'nsubj' if c.dep_ == 'nsubjpass' else c.dep_)
        if t.pos_ == 'VERB' and t.i and (t.i + 1 < len(文)) and (文[t.i - 1].lemma_ == 'be') and (文[t.i - 1].head == t) and (後.pos_ == 'NOUN') and (後.head == t) and (not 詞形.查動詞(t.text.lower())):
            是, 性[t.i] = (文[t.i - 1], ('NOUN', 'NN'))
            改[t.i], 改[後.i], 改[是.i] = ((後.i, 'compound'), (是.i, 'attr'), (是.i, 'ROOT'))
            改.update({c.i: (是.i, 'nsubj' if c.dep_ == 'nsubjpass' else c.dep_) for c in t.children if c.i not in (後.i, 是.i)})
        if t.tag_ == 'VB' and t.dep_ == 'conj' and (物.lemma_ == 'be') and (物.tag_ in ('VBP', 'VBZ', 'VBD')) and (t.i > 2) and (文[t.i - 1].text == 'and') and ((鄰 := 文[t.i - 2]).tag_ == 'NN') and (鄰.dep_ == 'pobj') and (not any((c.dep_ in ('dobj', 'aux') for c in t.children))):
            改[t.i], 改[t.i - 1], 性[t.i] = ((鄰.i, 'conj'), (鄰.i, 'cc'), ('NOUN', 'NN'))
            改.update({c.i: (物.i, c.dep_) for c in t.children if c.dep_ == 'advmod'})
        if t.text.lower() == 'left' and t.dep_ == 'acl' and (物.dep_ == 'dobj') and (物.head.lemma_ == 'have') and (t.i == max((c.i for c in (t, *物.children)))):
            for c in t.children:
                if c.dep_ == 'prep' and c.i > t.i and any((k.dep_ == 'pobj' and 是時間(k) for k in c.children)):
                    改[c.i] = (物.head.i, 'prep')
    if not 改:
        return 文
    頭們 = [改.get(t.i, (t.head.i,))[0] for t in 文]
    if any((_繞圈(頭們, i) for i in range(len(頭們)))):
        return 文
    return Doc(文.vocab, words=[t.text for t in 文], spaces=[bool(t.whitespace_) for t in 文], heads=[改.get(t.i, (t.head.i,))[0] for t in 文], deps=[改[t.i][1] if t.i in 改 else t.dep_ for t in 文], pos=[性.get(t.i, (t.pos_,))[0] for t in 文], tags=[性[t.i][1] if t.i in 性 else t.tag_ for t in 文], lemmas=[(t.text if t.pos_ != 'PROPN' or 性[t.i][0] != 'NOUN' else t.text.lower()) if t.i in 性 and 性[t.i][0] != 'VERB' else t.lemma_ for t in 文])

def _抄(原, 新文, 對: list, 動: int=9999):
    from spacy.tokens import Doc
    if len(新文) != len(對):
        return None
    回 = {舊: k for k, 舊 in enumerate(對) if 舊 is not None}
    頭, 依, 詞性, 標, 原形 = ([], [], [], [], [])
    for t in 原:
        k = 回.get(t.i)
        if k is None and t.i > 動:
            (頭.append(動), 依.append('advmod'), 詞性.append('ADV'), 標.append('RB'), 原形.append(t.lemma_))
            continue
        if k is None:
            (頭.append(t.i + 1), 依.append('advmod'), 詞性.append('SCONJ'), 標.append('WRB'), 原形.append(t.lemma_))
            continue
        n = 新文[k]
        上 = 對[n.head.i]
        if 上 is None:
            return None
        (頭.append(上), 依.append(n.dep_), 詞性.append(n.pos_), 標.append(n.tag_), 原形.append(n.lemma_ if n.text.lower() == t.text.lower() else t.text.lower()))
    return Doc(原.vocab, words=[t.text for t in 原], spaces=[bool(t.whitespace_) for t in 原], heads=頭, deps=依, pos=詞性, tags=標, lemmas=原形)

def _其餘(原):
    import 骨架
    from spacy.tokens import Doc
    k = next((t.i for t in 原 if t.text.lower() == 'and' and re.match('(?i)and (?:the (?:rest|others|remaining|other)|some|others|\\d+)(?: \\S+)? (?:are|is|were|was) ', 原[t.i:].text)), None)
    if k is None or not any((t.lemma_ == 'be' for t in 原[:k])):
        return None
    前長 = k - (原[k - 1].text == ',')
    甲, 乙 = (骨架._剖(原[:前長].text + '.'), 骨架._剖(原[k + 1:].text))
    if len(甲) != 前長 + 1 or len(乙) != len(原) - k - 1:
        return None
    根甲, 根乙 = (next((t.i for t in 甲 if t.dep_ == 'ROOT')), next((t.i for t in 乙 if t.dep_ == 'ROOT')))
    格 = [(t.head.i, t.dep_, t.pos_, t.tag_, t.lemma_) for t in 甲[:前長]] + [(根甲, 'punct' if 原[i].is_punct else 'cc', 原[i].pos_, 原[i].tag_, 原[i].lemma_) for i in range(前長, k + 1)] + [(根甲 if t.i == 根乙 else t.head.i + k + 1, 'conj' if t.i == 根乙 else t.dep_, t.pos_, t.tag_, t.lemma_) for t in 乙]
    頭, 依, 詞性, 標, 原形 = map(list, zip(*格))
    return Doc(原.vocab, words=[t.text for t in 原], spaces=[bool(t.whitespace_) for t in 原], heads=頭, deps=依, pos=詞性, tags=標, lemmas=原形)

def _剩下要做(原):
    import 詞形
    k = next((t.i for t in 原[2:-1] if 原[t.i - 1].text.lower() == 'to' and 原[t.i - 2].text.lower() == 'left' and 原[t.i + 1].is_punct), None)
    if k is None or 原[k].pos_ == 'VERB' or (詞形.查動詞(原[k].text) or {}).get('原形') != 原[k].text:
        return None
    新文 = _剖好(''.join(('read' + t.whitespace_ if t.i == k else t.text_with_ws for t in 原)))
    return _抄(原, 新文, list(range(len(原)))) if len(新文) == len(原) and 新文[k].pos_ == 'VERB' else None

def _又幾個什麼樣(原):
    們 = [t.i for t in 原[3:-1] if t.pos_ == 'VERB' and 原[t.i - 1].like_num and (原[t.i - 2].text.lower() in ('and', ',', 'but', 'with')) and _過去分詞(t.text.lower()) and (原[t.i + 1].pos_ == 'NOUN') and any((k.lower_ == 原[t.i + 1].lower_ and any((x.like_num for x in 原[max(0, k.i - 3):k.i])) and (not (原[k.i - 1].pos_ == 'VERB' and 原[k.i - 1].dep_ != 'amod')) for k in 原[:t.i - 1]))]
    if not 們:
        return None
    新文 = _剖好(''.join(('red' + t.whitespace_ if t.i in 們 else t.text_with_ws for t in 原)))
    return _抄(原, 新文, list(range(len(原)))) if len(新文) == len(原) else None

def _過去分詞(字: str) -> bool:
    import 詞形
    d = 詞形.查動詞(字)
    return bool(d) and 字 not in ('left', 'been') and (d.get('原形') != 字 or 字 in ('read', 'put', 'cut', 'hit', 'set', 'let', 'hurt', 'cost')) and (not 字.endswith(('ing', 's')))

def _做過了(原, 起) -> int | None:
    for i in range(起 + 3, len(原) - 2):
        if 原[i].text.lower() in ('has', 'have', 'had'):
            後 = 原[i + 1]
            if not (後.pos_ in ('PROPN', 'PRON') or 後.text[0].isupper() or 後.text.lower() in ('the', 'his', 'her', 'their', 'my', 'a', 'an')):
                return None
            return i if any((_過去分詞(t.text.lower()) and t.text[0].islower() and (t.i > i + 1) for t in 原[i + 2:])) and (not any((t.text.lower() in ('who', 'that', 'which', 'if', 'when', 'after', 'before') for t in 原[i + 1:]))) else None
        if 原[i].text.lower() in _助:
            return None
    return None

def _問句(原):
    import 骨架
    import 詞形
    字 = [t.text for t in 原]
    低 = [w.lower() for w in 字]
    起 = next((i for i in range(len(低) - 2) if 低[i] == 'how' and 低[i + 1] in ('many', 'much')), None)
    if 起 is None or 低[-1] != '?':
        return None
    助 = next((i for i in range(起 + 2, len(低)) if 低[i] in _助), None)
    剩 = next((i for i in range(起 + 3, len(低) - 2) if 低[i] in ('has', 'have', 'had')), None)
    if 剩 is not None and 助 is None and ('left' in 低[剩 + 2:]) and (原[剩 + 1].pos_ in ('PROPN', 'PRON', 'DET')) and (左 := 低.index('left', 剩 + 2)) and all((原[i].pos_ in ('PROPN', 'PRON', 'DET', 'NOUN', 'ADJ', 'CCONJ', 'VERB') for i in range(剩 + 1, 左))) and (低[左 + 1] != 'the'):
        序 = [*range(0, 起), *range(剩 + 1, 左), 剩, 起 + 1, *range(起 + 2, 剩), *range(左, len(低))]
        新文 = 骨架._剖(' '.join(('7' if i == 起 + 1 else '.' if i == len(低) - 1 else 字[i] for i in 序)))
        return _抄(原, 新文, 序, 剩) if len(新文) == len(序) else None
    做過 = _做過了(原, 起)
    if 做過 is not None:
        助 = 做過
    elif 助 is None or 助 > next((i for i in range(起 + 2, len(低)) if 低[i] in ('has', 'have', 'had')), 999):
        有 = next((i for i in range(起 + 3, len(低) - 1) if 低[i] in ('has', 'have', 'had') and 低[i + 1] == 'left'), None)
        主 = next((i for i in range(起 + 3, 有 or 0) if 原[i].pos_ in ('PROPN', 'PRON') or 低[i] == 'the'), None)
        if 有 is None or 主 is None:
            return None
        序 = [*range(0, 起), *range(主, 有 + 1), 起 + 1, *range(起 + 2, 主), *range(有 + 2, len(低))]
        新文 = 骨架._剖(re.sub("(\\w) ('s|n't)\\b", '\\1\\2', ' '.join(('7' if i == 起 + 1 else 字[i] for i in 序))))
        return _抄(原, 新文, 序, 有) if len(新文) == len(序) else None
    if any((原[i].pos_ in ('VERB', 'AUX') and 低[i] not in _助 and (原[i].dep_ not in ('amod', 'compound')) for i in range(起 + 2, 助))):
        return None
    for 動 in range(助 + 2, len(低) - 1):
        段 = 原[動 + 1:next((t.i for t in 原[動 + 1:] if t.pos_ in ('PUNCT', 'SCONJ', 'ADP')), len(原))]
        if 原[動].pos_ == 'NOUN' and any((t.pos_ == 'VERB' or t.lemma_ == 'have' or (t.i == 動 + 1 and t.i == 段.end - 1 and (t.pos_ == 'NOUN') and ((詞形.查動詞(t.text) or {}).get('原形') == t.text)) for t in 段)):
            continue
        d = 詞形.查動詞(低[動])
        if 做過 is not None and _過去分詞(低[動]) and (not 字[動][0].isupper()) and (原[動 - 1].pos_ != 'DET') and (低[動 - 1] not in ('his', 'her', 'their', 'its', 'the', 'a')):
            pass
        elif 做過 is not None or 字[動][0].isupper() or (not (d and d.get('原形') == 低[動] or 低[動] in ('have', 'be', 'do', 'get', 'own'))) or (原[動 - 1].pos_ in _不接動詞 and (not (字[動 - 1].isdigit() and 字[動 - 2][0].isupper()))) or (低[動 - 1] in ('his', 'her', 'their', 'its', 'the', 'a')):
            continue
        後 = 動 + 1
        if 原[後].pos_ == 'PROPN' or 低[後] in ('him', 'her', 'them', 'the', 'his', 'their'):
            while 後 < len(低) - 1 and 原[後].pos_ not in ('ADP', 'ADV', 'SCONJ', 'CCONJ', 'PUNCT') and (低[後] not in _時尾):
                後 += 1
        主尾 = 動 - 1 if 低[動 - 1] == 'been' else 動
        差 = [起 - 1] if 起 and 低[起 - 1] == 'by' else []
        序 = [*range(0, 起 - len(差)), *range(助 + 1, 主尾), 助, *range(主尾, 動), *range(動, 後), *差, 起 + 1, *range(起 + 2, 助), *(i for i in range(後, len(低)) if 低[i] not in ('left', 'altogether', 'together', 'now'))]
        文 = ' '.join(('7' if i == 起 + 1 else '.' if i == len(低) - 1 else 字[i] for i in 序))
        文 = re.sub("(\\w) ('s|n't)\\b", '\\1\\2', 文)
        if 低[動] == 'own':
            文 = re.sub('\\bown\\b(?= 7\\b)', 'have', 文, count=1)
        新文 = _兩個受詞(骨架._剖(文))
        if len(新文) == len(序) and (v := 新文[序.index(動)]).pos_ in ('VERB', 'AUX') and any((c.dep_ == 'nsubj' for c in v.children)):
            return _抄(原, 新文, 序, 動)
        if len(新文) == len(序) and 低[助] in ('did', 'does', 'do') and (助 == 動 - 2 or 動 + 1 >= len(低) - 1 or 原[動 + 1].pos_ in ('ADP', 'ADV')):
            新文 = 骨架._剖(re.sub(f'\\b{re.escape(字[動])}\\b', 'work', 文, count=1))
            if len(新文) == len(序) and (v := 新文[序.index(動)]).pos_ == 'VERB' and any((c.dep_ == 'nsubj' for c in v.children)):
                return _抄(原, 新文, 序, 動)
    return None

def _形容詞是那個人(原):
    import 文法部件
    from 詞網帳 import wn
    return next((t.i for t in 原[1:-1] if t.pos_ == 'ADJ' and t.text.islower() and (原[t.i - 1].pos_ == 'DET') and (原[t.i + 1].pos_ in ('VERB', 'AUX')) and (原[t.i + 1].tag_ in ('VBZ', 'VBD')) and (not wn.synsets(t.text, 'a')) and (文法部件.主型(t.text) == '人')), None)

def _助動後的過去(原):
    助 = next((t.i for t in 原 if t.text.lower() in ('do', 'does', 'did', 'will', 'can') and any((x.pos_ in ('NOUN', 'PROPN', 'PRON') for x in 原[:t.i]))), None)
    if 助 is None or 原[-1].text != '?':
        return None
    後 = [t for t in 原[助 + 1:] if t.pos_ == 'VERB']
    return 後[0].i if 後 and 後[0].tag_ in ('VBD', 'VBN') and (後[0].text.lower() == 'lay') and ([t.text.lower() for t in 原[:2]] in (['how', 'many'], ['how', 'much'])) else None

def _形容詞是那件事(原):
    from 詞網帳 import wn
    return next((t.i for t in 原[1:] if t.pos_ == 'ADJ' and t.dep_ in ('pobj', 'dobj') and t.text.islower() and (原[t.i - 1].pos_ == 'DET') and (t.i + 1 == len(原) or 原[t.i + 1].pos_ in ('PUNCT', 'ADP', 'AUX', 'VERB', 'CCONJ')) and ([s.lexname() for s in wn.synsets(t.text, 'n')][:1] in (['noun.act'], ['noun.event']))), None)

def _形容詞其實是名詞(原, t) -> bool:
    from 詞網帳 import wn
    前 = 原[t.i - 1]
    return t.i > 1 and 前.pos_ == 'ADJ' and (原[t.i - 2].text.lower() in ('a', 'an')) and (原[t.i + 1].pos_ in ('DET', 'NUM')) and bool(wn.synsets(前.text.lower(), 'n'))

def _沒動詞(原):
    import 骨架
    import 詞形
    怪 = [t.head for t in 原 if t.text.lower() in ('a', 'an') and t.dep_ == 'det' and (t.head.tag_ == 'NNS' or (t.head.pos_ == 'VERB' and t.head.dep_ == 'ROOT')) and (t.head.i > t.i + 1)]
    接數 = [t for t in 原[1:-1] if t.pos_ == 'NOUN' and 詞形.查動詞(t.text.lower()) and (原[t.i + 1].pos_ == 'NUM' or 原[t.i + 1].text == '$') and (原[t.i - 1].pos_ in ('NOUN', 'PROPN', 'ADJ'))]
    一後 = [t for t in 原[1:-1] if t.tag_ == 'NNS' and 原[t.i - 1].text.lower() == 'one' and (原[t.i + 1].pos_ == 'NUM') and ((詞形.查動詞(t.text) or {}).get('形') == '三')]
    怪, 接數 = (怪 + 一後, 接數 + 一後)
    if not 怪 and len(接數) == 1 and (not any((t.pos_ in ('VERB', 'AUX') and any((c.dep_ in ('nsubj', 'nsubjpass') for c in t.children)) for t in 原))):
        怪 = 接數
    動們 = [t for t in 原 if t.pos_ in ('VERB', 'AUX')]
    if not 怪 and len(動們) == 1 and (動們[0].dep_ == 'acl') and (動們[0].tag_ == 'VBN') and (next((t for t in 原 if t.dep_ == 'ROOT')).pos_ in ('NOUN', 'NUM')) and (動們[0].i == 動們[0].head.i + 1):
        怪 = 動們
    if 動們 and (not 怪) or len(原) < 4:
        return None
    for 寬 in (False, True):
        好 = []
        for t in 怪 or 原[1:-1]:
            d = 詞形.查動詞(t.text.lower())
            if not d or t.text[0].isupper() or (t not in 接數 and 原[t.i - 1].pos_ in _不接動詞 and (not (t.pos_ == 'VERB' and t.i > 1)) and (not _形容詞其實是名詞(原, t)) and (not (寬 and 原[t.i - 1].pos_ == 'NUM' and (t.tag_ != 'NNS')))):
                continue
            替 = 'got' if t.text.lower().endswith('ed') or d['形'] == '過' else 'gets' if t.text.lower().endswith('s') else 'get'
            新文 = 骨架._剖(''.join(((替 if u.i == t.i or (t in 一後 and u.text == t.text and (原[u.i + 1].pos_ == 'NUM')) else u.text) + u.whitespace_ for u in 原)))
            if len(新文) == len(原) and 新文[t.i].pos_ == 'VERB' and (新文[t.i].dep_ == 'ROOT' or 怪) and any((c.dep_ == 'nsubj' for c in 新文[t.i].children)):
                if (新 := _抄(原, 新文, list(range(len(原))))):
                    好.append((t, 新))
        if len(好) > 1:
            from 詞網帳 import wn
            好 = [x for x in 好 if 原[x[0].i + 1].pos_ in ('NUM', 'DET')] or [x for x in 好 if not wn.synsets(x[0].text.lower(), 'n')] or 好
        if len(好) == 1:
            return 好[0][1]
        if 好 or 怪:
            return None
    return None
