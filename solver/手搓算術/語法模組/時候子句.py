# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
from 基本 import 查 as _基本查
from 補省略 import 段
_表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
_句頭 = frozenset(_表['句頭時字'])
_純片頭 = frozenset(_表['純片頭時字'])
_片頭 = frozenset(_表['可接片語時字'])
_句尾 = frozenset(_表['句尾時字'])
_嚴謹時字 = frozenset(_表['嚴謹時字'])
from 基本 import 查 as _基本查
_嚴謹前擋 = frozenset(_表['嚴謹前擋']) | {str(w).lower() for w in _基本查.用處的字('在跟別的比') if isinstance(w, str) and w.isascii()}
_錢動 = _基本查.動作是('買', '賣', '付錢')
_其餘字 = {str(w).lower() for w in _基本查.用處的字('其餘') if isinstance(w, str) and w.isascii()}
_嚴謹左擋 = frozenset(_表['嚴謹左擋'])
_多字時詞 = tuple((tuple(x) for x in _表['多字時詞']))
_多字片頭 = tuple((tuple(x) for x in _表['多字片頭']))
_時界介詞 = frozenset(_表['時界介詞'])
_時界定冠 = frozenset(_表['時界定冠'])
_時界名詞 = frozenset(_表['時界名詞'])
_時界屬格 = frozenset(_表['時界屬格'])
_每時介詞 = frozenset(_表['每時介詞'])
_次字 = frozenset(_表['次字'])
_次修字 = frozenset(_表['次修字'])
_算動 = frozenset(_表['算式動詞'])
_算果 = frozenset(_表['算式結果'])
_是字 = frozenset(_表['是字'])
_時名後 = frozenset(_表['時名後字'])
_不定 = frozenset(_表['不定詞'])
_每次 = frozenset((w.lower() for w in _基本查.用處的字('每一個') if w.isascii()))
_時網 = frozenset({'time_period.n.01', 'time_unit.n.01', 'season.n.02', 'point.n.06'})
_有動 = frozenset({'VBZ', 'VBD', 'VBP'})
_有動含助 = frozenset({'VBZ', 'VBD', 'VBP', 'MD'})
_主名性 = frozenset({'NOUN', 'PROPN', 'PRON'})
_主依 = frozenset({'nsubj', 'nsubjpass', 'expl'})
_左修 = frozenset({'det', 'poss', 'nummod', 'amod', 'compound', 'quantmod', 'nmod'})
_左展 = frozenset({'poss', 'nummod', 'amod'})
_複名誤動依 = frozenset({'ROOT', 'advcl', 'nsubj', 'ccomp', 'conj', 'appos', 'dep', 'pobj'})
_快篩詞 = list(_表['快篩']) + [f'{m} {c}' for m in sorted(_每次) for c in sorted(_次字)] + [f'{m} {x} {c}' for m in sorted(_每次) for x in sorted(_次修字) for c in sorted(_次字)] + [f'{p} {m}' for p in sorted(_每時介詞) for m in sorted(_每次)]
_快篩式 = re.compile('(?i)(?<![a-zA-Z-])(?:' + '|'.join((re.escape(w) for w in _快篩詞)) + ')(?![a-zA-Z-])')
_不切式 = re.compile('(?i)(?<![a-zA-Z-])(?:' + '|'.join((re.escape(w) for w in _表['不切標記'])) + ')(?![a-zA-Z-])')

@lru_cache(2048)
def _是時名(字: str) -> bool:
    w = 字.lower()
    if not w.isalpha():
        return False
    if _基本查.查行.量什麼(w) == '時間':
        return True
    from 詞網帳 import wn
    for s in wn.synsets(w, 'n')[:6]:
        for 路 in s.hypernym_paths():
            if any((p.name() in _時網 for p in 路)):
                return True
    return False

@lru_cache(2048)
def _是動詞(原形: str) -> bool:
    w = 原形.lower()
    if not w.isalpha():
        return False
    from 詞網帳 import wn
    return bool(wn.synsets(w, 'v'))

@lru_cache(2048)
def _是名詞(原形: str) -> bool:
    w = 原形.lower()
    if not w.isalpha():
        return False
    from 詞網帳 import wn
    return bool(wn.synsets(w, 'n'))

def _是動名(t) -> bool:
    return t.tag_ == 'VBG' or (len(t.lower_) > 4 and t.lower_.endswith('ing') and _是動詞(t.lemma_))

def _數(t) -> bool:
    return bool(t.like_num and t.tag_ != 'JJ' or t.text == '$')

def _段有數(文, a: int, b: int) -> bool:
    return any((_數(t) for t in 文[a:b]))

def _段有不定(文, a: int, b: int) -> bool:
    return any((t.lower_ in _不定 for t in 文[a:b]))

def _對多字(文, 起: int, 詞們: tuple) -> int:
    for 詞 in 詞們:
        長 = len(詞)
        if 起 + 長 <= len(文) and tuple((文[起 + k].lower_ for k in range(長))) == 詞:
            return 長
    return 0

def _是嚴謹時字(文, 位: int) -> bool:
    t = 文[位]
    if t.lower_ not in _嚴謹時字:
        return False
    if 位 > 0 and 文[位 - 1].text == '-' or (位 + 1 < len(文) and 文[位 + 1].text == '-'):
        return False
    for k in range(max(0, 位 - 3), min(len(文), 位 + 4)):
        if k != 位 and 文[k].lower_ in _嚴謹時字:
            return False
    if 位 > 0:
        前 = 文[位 - 1]
        if 前.lower_ in _嚴謹前擋 or 前.pos_ in ('ADJ', 'ADP') or 前.dep_ == 'prep':
            return False
        if any((x.lower_ in _嚴謹左擋 for x in 文[:位])):
            return False
    if t.pos_ == 'SCONJ' or t.dep_ == 'mark':
        return True
    if t.pos_ == 'ADP' and any((_像被誤標複名的三單動(x, 位 + 1) for x in 文[位 + 1:min(len(文), 位 + 6)])):
        return True
    return False

def _文(文, a: int, b: int) -> list:
    while a < b and 文[a].text in (',', ';'):
        a += 1
    while b > a and 文[b - 1].text in (',', ';', '.'):
        b -= 1
    if a >= b:
        return []
    return [(文.text[文[a].idx:文[b - 1].idx + len(文[b - 1].text)], 文[a].idx)]

def _文小頭(文, a: int, b: int) -> list:
    塊 = _文(文, a, b)
    if not 塊:
        return []
    字, 位 = 塊[0]
    if 字 and 字[0].isupper() and (文[a].pos_ != 'PROPN'):
        字 = 字[0].lower() + 字[1:]
    return [(字, 位), *塊[1:]]

def _句(*塊們) -> 段:
    出 = []
    for 塊 in 塊們:
        for 字, 位 in 塊:
            if not 字:
                continue
            if 出 and (not 字.startswith("'")):
                出.append((' ', None))
            出.append((字, 位))
    字, 位 = 出[0]
    return 段([(字[0].upper() + 字[1:], 位), *出[1:], ('.', None)])

def _名起(h) -> int:
    return min([c.i for c in h.lefts if c.dep_ in _左修] + [x.i for c in h.lefts if c.dep_ in _左展 for x in c.subtree] + [h.i])

def _像被誤標複名的三單動(t, a: int) -> bool:
    if t.tag_ != 'NNS' or t.dep_ not in _複名誤動依:
        return False
    if any((c.dep_ == 'nummod' for c in t.children)):
        return False
    if t.dep_ == 'pobj' and (not any((c.i >= a and c.dep_ in ('det', 'poss') for c in t.lefts))):
        return False
    if not any((c.i >= a and (c.dep_ == 'compound' and c.pos_ in ('NOUN', 'PROPN') or (c.dep_ == 'amod' and _是名詞(c.lemma_))) for c in t.lefts)):
        return False
    return _是動詞(t.lemma_)

def _有主有動(文, a: int, b: int) -> bool:
    主 = next((t for t in 文[a:b] if t.tag_ in _有動含助 or (t.tag_ == 'VBN' and (not any((c.dep_ in ('aux', 'auxpass') for c in t.children))) and (t.dep_ in ('ROOT', 'advcl') or (t.dep_ == 'acl' and a <= t.head.i < t.i))) or _像被誤標複名的三單動(t, a) or (any((c.dep_ == 'prt' for c in t.children)) and _是動詞(t.lemma_))), None)
    if 主 is None or (主.dep_ == 'conj' and 主.head.i < a):
        return False
    return any((t.pos_ in _主名性 or t.dep_ in _主依 or (t.dep_ == 'amod' and _是名詞(t.lemma_)) for t in 文[a:主.i]))

def _像同年歲數(文, 甲: tuple, 乙: tuple) -> bool:
    幾歲 = [bool(re.search('\\b(?:\\d+|[a-z-]+) years? old\\b', 文[區[0]:區[1]].text)) for 區 in (甲, 乙)]
    裸 = [bool(re.search('\\b(?:is|was|be|turns?|turned|reach(?:es|ed)?) \\d+\\s*[.?,]?$', 文[區[0]:區[1]].text)) for 區 in (甲, 乙)]
    if any(幾歲) and all((x or y for x, y in zip(幾歲, 裸))) or (any(幾歲) and (not _段有數(文, *(乙 if 幾歲[0] else 甲)))):
        return True

    def _單邊(區: tuple) -> bool:
        return any((t.dep_ in ('acomp', 'attr') and _數(t) or (t.text.isdigit() and t.head.lemma_ in _是字) for t in 文[區[0]:區[1]]))
    return _單邊(甲) and _單邊(乙)

def _像算式(文) -> bool:
    原形們 = {t.lemma_.lower() for t in 文}
    return bool(原形們 & _算動 and 原形們 & _算果)

def _找無逗界(文, 起: int, 需左動: bool) -> int:
    主動 = next((t for t in 文 if t.dep_ == 'ROOT'), None)
    候選 = []
    if 主動 is not None:
        for c in 主動.children:
            if c.dep_ in _主依 and c.i > 起:
                候選.append(_名起(c))
    for t in 文[起 + 1:]:
        if t.tag_ in _有動含助:
            for c in t.children:
                if c.dep_ in _主依 and c.i > 起:
                    邊 = _名起(c)
                    if 邊 > 起 and 邊 not in 候選:
                        候選.append(邊)
    for 邊 in sorted(候選):
        if 邊 <= 起 + 1 or 邊 >= len(文) - 1:
            continue
        左動 = any((t.tag_ in _有動 for t in 文[起:邊]))
        if 需左動 and (not 左動):
            continue
        if not 需左動 and 左動:
            continue
        if _有主有動(文, 邊, len(文)):
            if not 需左動 or _有主有動(文, 起, 邊):
                return 邊
    return 0

def _是時界頭(文, 位: int) -> bool:
    return 位 + 4 <= len(文) and 文[位].lower_ in _時界介詞 and (文[位 + 1].lower_ in _時界定冠) and (文[位 + 2].lower_ in _時界名詞) and (文[位 + 3].lower_ in _時界屬格)

def _到某時底(文) -> list:
    if len(文) < 6:
        return []
    if len(文) >= 8 and _是時界頭(文, 0):
        for k in range(5, len(文) - 2):
            if 文[k].text == ',' and _有主有動(文, k + 1, len(文)):
                if not _段有數(文, k + 1, len(文)):
                    return []
                if 文[4].lower_ in _每次:
                    return [_句(_文(文, k + 1, len(文)), _文小頭(文, 4, k))]
                if _段有數(文, 4, k):
                    return []
                from 基本 import 共用
                return [] if 共用.是一段的頭尾(文[2]) else [_句(_文(文, 0, k)), _句(_文(文, k + 1, len(文)))]
    if 文[0].lower_ in _每時介詞 and 文[1].lower_ in _每次:
        for k in range(3, min(6, len(文) - 2)):
            if 文[k].text == ',' and _有主有動(文, k + 1, len(文)):
                if _段有數(文, 1, k) or not _段有數(文, k + 1, len(文)):
                    return []
                if any((_是時名(t.lemma_) for t in 文[2:k])):
                    return [_句(_文(文, k + 1, len(文)), _文小頭(文, 1, k))]
    for i in range(3, len(文) - 5):
        if _是時界頭(文, i) and 文[i + 4].lower_ in _每次:
            if _有主有動(文, 0, i) and _段有數(文, 0, i) and (not _段有數(文, i + 4, len(文))):
                if any((_是時名(t.lemma_) for t in 文[i + 5:])):
                    return [_句(_文(文, 0, i), _文(文, i + 4, len(文)))]
    return []

def _每次做(文) -> list:
    if len(文) < 7:
        return []
    if 文[0].lower_ in _每次:
        長 = 0
        if 文[1].lower_ in _次字:
            長 = 2
        elif len(文) >= 8 and 文[1].lower_ in _次修字 and (文[2].lower_ in _次字):
            長 = 3
        if 長:
            邊, 右起 = (0, 0)
            for k in range(長 + 2, len(文) - 2):
                if 文[k].text == ',' and _有主有動(文, 長, k) and _有主有動(文, k + 1, len(文)):
                    邊, 右起 = (k, k + 1)
                    break
            if not 邊:
                邊 = _找無逗界(文, 長, True)
                右起 = 邊
            if 邊 and (_段有數(文, 長, 邊) or _段有數(文, 右起, len(文))):
                return [_句(_文(文, 長, 邊)), _句(_文(文, 右起, len(文)), _文小頭(文, 0, 長))]
    for t in 文[2:-3]:
        if t.lower_ in _每次:
            長 = 0
            if 文[t.i + 1].lower_ in _次字:
                長 = 2
            elif t.i + 3 < len(文) and 文[t.i + 1].lower_ in _次修字 and (文[t.i + 2].lower_ in _次字):
                長 = 3
            if 長 and _有主有動(文, 0, t.i) and _有主有動(文, t.i + 長, len(文)):
                if _段有數(文, 0, t.i) or _段有數(文, t.i + 長, len(文)):
                    return [_句(_文(文, 0, t.i), _文(文, t.i, t.i + 長)), _句(_文(文, t.i + 長, len(文)))]
    return []

def _翻倍(文) -> bool:
    import 數詞
    倍動 = {str(w).lower() for w in 數詞.倍數詞} | {w[:-1] for w in getattr(數詞, '分母字', ()) if isinstance(w, str) and len(w) >= 5 and w.endswith('s')}
    return any((t.lemma_.lower() in 倍動 and (t.pos_ == 'VERB' or _是動名(t)) for t in 文))

def _動到數的(文, 片: tuple, 主: tuple, 是丟: bool=True) -> bool:
    import 移轉字
    數的 = {t.lemma_.lower() for t in 文[主[0]:主[1]] if t.pos_ == 'NOUN' and any((_數(c) for c in t.children))}
    片詞 = 文[片[0]:片[1]]
    if any((t.pos_ == 'NOUN' and t.dep_ in ('dobj', 'nsubjpass', 'pobj') and (t.lemma_.lower() in 數的) for t in 片詞)):
        return True
    if _段有不定(文, *片):
        return True
    if any((t.lemma_.lower() in _算動 for t in 片詞)):
        return True
    if any((t.lower_ in _其餘字 for t in 片詞)):
        return True
    if 是丟:
        if any((t.lemma_.lower() in _錢動 and (t.pos_ == 'VERB' or _是動名(t)) for t in 片詞)):
            return True
    elif any((t.pos_ == 'PRON' and t.dep_ in ('dobj', 'pobj') and 移轉字.得失(t.head.lemma_.lower()) for t in 片詞)):
        return True
    return False

def _句頭時候(文) -> list:
    if len(文) < 6:
        return []
    頭長 = _對多字(文, 0, _多字時詞)
    可子句, 可片 = (True, False)
    if 頭長:
        可子句, 可片 = (True, False)
    else:
        頭長 = _對多字(文, 0, _多字片頭)
        if 頭長:
            可子句, 可片 = (False, True)
        elif 文[0].lower_ in _句頭:
            頭長 = 1
            可子句, 可片 = (True, 文[0].lower_ in _片頭)
        elif 文[0].lower_ in _純片頭:
            頭長 = 1
            可子句, 可片 = (False, True)
        elif _是嚴謹時字(文, 0):
            頭長 = 1
            可子句, 可片 = (True, False)
        else:
            return []
    if _像算式(文):
        return []
    逗 = 0
    for k in range(頭長 + 1, len(文) - 2):
        if 文[k].text == ',' and _有主有動(文, k + 1, len(文)):
            逗 = k
            break
    if 逗:
        甲, 乙 = ((頭長, 逗), (逗 + 1, len(文)))
        if 可子句 and _有主有動(文, *甲):
            if _像同年歲數(文, 甲, 乙):
                return []
            if not _段有數(文, *甲) and (not _段有數(文, *乙)):
                return []
            if not _段有數(文, *甲) and _動到數的(文, 甲, 乙, 是丟=False):
                return []
            return [_句(_文(文, *甲)), _句(_文(文, *乙))]
        if 可片 and (not any((t.tag_ in _有動 for t in 文[頭長:逗]))):
            if _段有數(文, 頭長, 逗) or not _段有數(文, *乙) or _動到數的(文, 甲, 乙):
                return []
            有動名 = any((_是動名(t) for t in 文[頭長:逗]))
            if 有動名 or _段有不定(文, 頭長, 逗):
                return [_句(_文(文, *乙))]
            return []
        return []
    if 可子句:
        邊 = _找無逗界(文, 頭長, True)
        if 邊:
            甲, 乙 = ((頭長, 邊), (邊, len(文)))
            if _像同年歲數(文, 甲, 乙):
                return []
            if not _段有數(文, *甲) and (not _段有數(文, *乙)):
                return []
            if not _段有數(文, *甲) and _動到數的(文, 甲, 乙, 是丟=False):
                return []
            return [_句(_文(文, *甲)), _句(_文(文, *乙))]
    if 可片:
        邊 = _找無逗界(文, 頭長, False)
        if 邊 and (not _段有數(文, 頭長, 邊)) and _段有數(文, 邊, len(文)) and (not _動到數的(文, (頭長, 邊), (邊, len(文)))):
            有動名 = any((_是動名(t) for t in 文[頭長:邊]))
            if 有動名 or _段有不定(文, 頭長, 邊):
                return [_句(_文(文, 邊, len(文)))]
            return []
    return []

def _句尾時候(文) -> list:
    if len(文) < 6:
        return []
    for i in range(2, len(文) - 1):
        t = 文[i]
        長 = _對多字(文, i, _多字時詞)
        可子句, 可片 = (True, False)
        if 長:
            可子句, 可片 = (True, False)
        else:
            長 = _對多字(文, i, _多字片頭)
            if 長:
                可子句, 可片 = (False, True)
            elif t.lower_ in _句尾:
                長 = 1
                可子句, 可片 = (True, t.lower_ in _片頭)
            elif t.lower_ in _純片頭:
                長 = 1
                可子句, 可片 = (False, True)
            elif _是嚴謹時字(文, i):
                長 = 1
                可子句, 可片 = (True, False)
            else:
                continue
        if i > 0 and 文[i - 1].text == '-' or (i + 長 < len(文) and 文[i + 長].text == '-'):
            continue
        if 長 == 1 and i > 0 and (t.lower_ in _時名後) and _是時名(文[i - 1].lemma_):
            continue
        if not _有主有動(文, 0, i):
            continue
        右起 = i + 長
        if 可子句 and 右起 + 1 < len(文) and _有主有動(文, 右起, len(文)):
            甲, 乙 = ((0, i), (右起, len(文)))
            if _像同年歲數(文, 甲, 乙):
                continue
            if not _段有數(文, *甲) and (not _段有數(文, *乙)):
                continue
            if not _段有數(文, *乙) and _動到數的(文, 乙, 甲, 是丟=False):
                continue
            return [_句(_文(文, *甲)), _句(_文(文, *乙))]
        if 可片 and 右起 < len(文) and _是動名(文[右起]):
            if not any((x.tag_ in _有動 for x in 文[右起:])) and (not _段有數(文, 右起, len(文))) and _段有數(文, 0, i) and (not _動到數的(文, (右起, len(文)), (0, i))):
                return [_句(_文(文, 0, i))]
    return []
_每次式 = '(?:' + '|'.join(sorted(_每次)) + ') (?:' + '|'.join(sorted(_次字)) + ')'
_每次在前 = re.compile(f'(?i)^(?:{_每次式}|whenever) (?P<做>[^,\\d]+), (?P<主句>[^,]*\\d[^,]*)\\.$')
_每次在後 = re.compile(f'(?i)^(?P<主句>[^,]*?\\d[^,]*?) (?:{_每次式}|whenever)(?: (?P<做>[^,\\d]+))?\\.$')
_做了幾次 = re.compile('^(?P<誰>[^,\\d]*, |(?:Last|This) [a-z]+ )?(?P<人>(?:[A-Z][a-z]+|[a-z]+)) (?P<動>[^,\\d]*?)(?P<幾>\\d+) times?\\b(?P<尾>[^,\\d]*)\\.$')

def 每次幾個(題: str) -> str:
    if not re.search(f'(?i){_每次式}|whenever', 題) or not re.search('\\d+ times?\\b', 題):
        return 題
    import 詞形
    import 題文正規
    from 基本 import 查
    *身, 問 = 題文正規.切句(題) or ['']
    每 = [(i, m) for i, x in enumerate(身) if (m := (_每次在前.match(x) or _每次在後.match(x)))]
    次 = [(i, m) for i, x in enumerate(身) if (m := _做了幾次.match(x))]
    if len(每) != 1 or len(次) != 1 or 每[0][0] >= 次[0][0] or re.search('\\btimes?\\b', 問) or re.search('(?i)\\bdays?\\b', 題):
        return 題
    (i, 甲), (j, 乙) = (每[0], 次[0])
    動 = lambda s: next((原 for w in re.findall('[a-z]+', s) if (原 := 詞形.動詞原形(w)) and 詞形.查動詞(w)), '')
    他們 = 查.用處的字('做事的代名詞')
    人甲, 人乙 = ((甲['做'] or 甲['主句']).split()[0], 乙['人'])
    if 動((甲['做'] or 甲['主句']).partition(' ')[2]) not in ('', 動(乙['動'])) and 動(乙['動']) != 'do' or not (人乙 == 人甲 or 人乙.lower() in 他們):
        return 題
    主句 = 甲['主句']
    主句 = 人甲 + ' ' + 主句.partition(' ')[2] if 主句.split()[0].lower() in 他們 and 人甲[:1].isupper() else 主句[:1].upper() + 主句[1:]
    身[i], 身[j] = (f"{主句} each day for {乙['幾']} day{('' if 乙['幾'] == '1' else 's')}.", '')
    return ' '.join((x for x in [*身, 問] if x))

def 分(句: str) -> list:
    if not 句 or 句.rstrip().endswith('?') or '"' in 句:
        return []
    if _不切式.search(句) or not _快篩式.search(句):
        return []
    from 文法部件 import 剖
    文 = 剖(句)
    if not _段有數(文, 0, len(文)) or _翻倍(文):
        return []
    for 式 in (_到某時底, _每次做, _句頭時候, _句尾時候):
        們 = 式(文)
        if 們:
            return 們
    return []

def 切(句: str) -> list:
    return [(x, []) for x in 分(句)]
