# -*- coding: utf-8 -*-
import json
from pathlib import Path
import 螺旋語 as 語
from 基本.並排的 import 一串
from 基本.共用 import 那段多久, 做了那麼久, 有幾, 叫幾號, 問的單位, 倍的字, 反的, 是次數, 引比的, 表, 主型, 比的是, 是合計, 是錢, 是剩的, 是動作, 號, 動們, 展, 並列, 實, 是人, 是時間, 是空主, 關係的, 介片, 鋪在哪
_情形 = {'做了': '發生', '平常': '發生', '正在': '發生', '沒做': '沒做', '還沒': '還沒', '不知道': '不知道'}

def _角(動, 色, 誰, 依, 零) -> str:
    return 語.行('角', 號(動), 色, 號(誰) if hasattr(誰, 'idx') else 誰, 依, 零)

def _子(動, *種) -> list:
    出 = [c for c in 動.children if c.dep_ in 種]
    return [c for c in 出 if not (c.i + 2 < len(c.doc) and c.nbor(1).text == '-' and (c.nbor(2) in 出) and (c.nbor(2).dep_ == c.dep_))]

def _被動(動) -> bool:
    return bool(_子(動, 'auxpass', 'nsubjpass')) or (動.dep_ == 'acl' and 動.tag_ == 'VBN') or _跟著被動(動)

def _跟著被動(動) -> bool:
    return 動.dep_ == 'conj' and 動.tag_ == 'VBN' and (動.head.pos_ == 'VERB') and (動.head.dep_ != 'acl') and _被動(動.head) and (not _子(動, 'nsubj', 'dobj', 'aux', 'auxpass', 'nsubjpass'))

def _搬前面的(動) -> list:
    主 = _子(動, 'nsubj')
    return [c for c in 主 if len(主) == 2 and any((k.text.lower() == 'how' for k in c.subtree))]

def _兩受(動) -> list:
    受 = [*_子(動, 'dobj'), *_搬前面的(動)]
    if len(受) == 2 and [是人(x) for x in 受].count(True) == 1:
        return sorted(受, key=是人)
    return []

def _能不能(t, 狀) -> str:
    if 狀 != '不知道' or any((c.dep_ == 'mark' and c.text.lower() in ('if', 'unless') for c in t.children)):
        return 狀
    助 = {c.text.lower() for c in _子(t, 'aux')}
    否 = bool(_子(t, 'neg')) or 'cannot' in 助
    if 助 & {'can', 'ca'} and 否:
        return '不能'
    if 'could' in 助 and 否:
        return '沒做'
    if 'can' in 助:
        return '能'
    if t.dep_ == 'xcomp' and 'to' in 助 and (t.head.lemma_.lower() in 表()['能的形容詞']) and (t.head.head.lemma_ == 'be'):
        不 = 表()['能的形容詞'][t.head.lemma_.lower()] == '不' or bool(_子(t.head.head, 'neg'))
        過 = t.head.head.tag_ == 'VBD'
        return ('沒做' if 不 else '發生') if 過 else '不能' if 不 else '能'
    if t.dep_ == 'xcomp' and 'to' in 助 and (t.head.lemma_ in 表()['被要求的動詞']) and _被動(t.head) and (not _子(t.head, 'neg')) and (not 否):
        return '必須'
    文, 頭 = (t.doc, t.head if t.dep_ == 'xcomp' and 'to' in 助 else None)
    if 頭 is not None and 頭.lemma_ == 'take' and any((c.text.lower() == 'it' for c in _子(頭, 'nsubj'))):
        return '發生'
    if ('must' in 助 or (頭 is not None and (頭.lemma_ == 'need' or (頭.lemma_ == 'have' and 文[頭.i + 1].text.lower() == 'to')))) and (not 否) and (not (頭 is not None and _子(頭, 'neg'))):
        return '必須'
    return 狀

def 代替的(介) -> bool:
    return (介.text.lower(), 介.doc[介.i - 1].text.lower() if 介.i else '') in (('of', 'instead'), ('than', 'rather'))

def _誰都沒(t) -> str:
    from 字義 import 沒有人
    for h in _子(t, 'nsubj', 'nsubjpass'):
        子 = {c.text.lower() for c in h.children}
        if not (h.text.lower() == 'nothing' or 沒有人(h.text) or ('no' in 子 and any((c.dep_ == 'det' and c.text.lower() == 'no' for c in h.children))) or ('not' in 子 and (子 >= {'a', 'single'} or 'one' in 子))):
            continue
        後 = t.doc[h.i + 1].text.lower() if h.i + 1 < len(t.doc) else ''
        另 = {*子, 後} & {'else', 'other', 'but', 'except', 'besides'} or any((c.text.lower() in ('but', 'except', 'besides') for c in t.children if c.dep_ in ('prep', 'cc')))
        幾個 = [n for o in _子(t, 'dobj') if not any((c.text.lower() in ('the', 'his', 'her', 'their') for c in o.children)) for n in [o, *o.children] if n.like_num and n.text.lower() != 'one']
        return '不知道' if 另 or 幾個 or _子(t, 'neg') else '沒做'
    return ''

def 認動作(句, 文, 行們):
    import 文法部件
    出 = []
    for t in 文:
        if not 是動作(t):
            continue
        狀的 = lambda h: 文法部件._狀(h, 文法部件.字表())[0]
        狀 = 狀的(t)
        if t.dep_ in ('ccomp', 'xcomp') and t.tag_ == 'VB' and (t.head.lemma_ in ('let', 'make', 'help', 'have')) and (not _子(t, 'aux')):
            狀 = 狀的(t.head)
        if any((c.text.lower() in ('neither', 'nor', 'never', 'hardly') for h in [t, *_子(t, 'nsubj', 'nsubjpass')] for c in [h, *h.children])) and 狀 in ('做了', '平常', '正在') or (any((c.text.lower() == 'neither' and c.dep_ == 'det' for h in _子(t, 'dobj') for c in h.children)) and 狀 in ('做了', '平常', '正在')):
            狀 = '沒做'
        if t.dep_ == 'pcomp' and (t.head.text.lower() == 'without' or 代替的(t.head)):
            狀 = '沒做'
        if 狀 == '沒做' and t.dep_ == 'xcomp' and (t.tag_ == 'VBG') and (t.head.lemma_ in ('stop', 'quit')) and _子(t.head, 'neg'):
            狀 = '做了'
        if t.dep_ == 'xcomp' and t.tag_ == 'VB' and (t.head.lemma_ in 表()['沒做成的動詞']) and any((c.text.lower() == 'to' for c in _子(t, 'aux'))):
            狀 = {'做了': '沒做', '平常': '沒做', '正在': '沒做', '沒做': '做了'}.get(狀的(t.head), '不知道')
        if 狀 in ('做了', '平常', '正在'):
            狀 = _誰都沒(t) or 狀
        if 狀 == '平常' and t.dep_ in ('relcl', 'acl') and (t.tag_ == 'VB') and any((c.text.lower() == 'to' for c in _子(t, 'aux'))):
            狀 = '不知道'
        if 狀 in ('平常', '做了') and t.dep_ in ('relcl', 'acl') and (t.tag_ == 'VBN') and any((c.text.lower() == 'to' for c in _子(t, 'aux'))) and any((c.text.lower() == 'be' for c in _子(t, 'auxpass'))):
            狀 = '不知道'
        if t.dep_ == 'conj' and 狀 in ('做了', '平常', '正在') and (not _命令(t)) and any((c.dep_ == 'mark' and c.text.lower() in ('if', 'unless') for c in t.head.children)):
            狀 = '不知道'
        if t.dep_ == 'ccomp' and 狀 in ('做了', '平常', '正在') and (t.head.lemma_ in 表()['只是覺得的動詞']):
            狀 = '不知道'
        狀 = _能不能(t, 狀)
        if t.tag_ == 'VBG' and (t.dep_ == 'pcomp' and t.head.text.lower() in ('about', 'of', 'on') or t.dep_ == 'xcomp') and any((a.lemma_ in 表()['打算的動詞'] for a in t.ancestors if a.pos_ == 'VERB' and a.i < t.i and (a.i > t.i - 4))) and (狀 != '沒做'):
            狀 = '打算'
        if t.tag_ == 'VBN' and 文[-1].text != '?' and any((c.i == 0 and c.text == 'Had' for c in _子(t, 'aux'))):
            狀 = '不知道'
        if 狀 == '不知道' and t.dep_ in ('xcomp', 'advcl', 'ccomp', 'conj') and (not (t.dep_ == 'ccomp' and t.head.lemma_ in 表()['只是覺得的動詞'])) and any((a.lemma_ in 表()['打算的動詞'] for a in t.ancestors if a.pos_ == 'VERB')):
            狀 = '打算'
        態 = '更早' if t.tag_ == 'VBN' and any((c.text.lower() in ('had', "'d") for c in _子(t, 'aux'))) or (t.i > 1 and 文[t.i - 2].text.lower() == 'used' and (文[t.i - 1].text.lower() == 'to') and (t.tag_ in ('VB', 'VBP'))) else '過去' if t.tag_ in ('VBD', 'VBN') or any((c.tag_ == 'VBD' for c in _子(t, 'aux', 'auxpass'))) else '現在'
        出.append(語.行('動', 號(t), t.text, 'be' if t.lemma_ == 'be' else 'lay' if t.text.lower() == 'lay' and (t.tag_ in ('VB', 'VBP') or _子(t, 'dobj')) else 文法部件._原(t.text), _情形.get(狀, 狀), 態, t.idx, '認動作'))
    return 出

def 動作歸類(句, 文, 行們):
    import 文法部件
    from 概念.動作 import 做出來的
    出, 容器們 = ([], {int(d['位']): d['型別'] for d in 語.取欄(行們, '詞') if d['位']})
    for v in 動們(文, 行們):
        有收 = bool(_子(v, 'dobj', 'nsubjpass')) and any((是人(x) for _, x in 介片(v, ('to',)))) or (bool(_子(v, 'dative')) and (not any((介.text.lower() == 'for' for 介 in _子(v, 'dative'))))) or bool(_兩受(v))
        if v.lemma_ == 'get' and (_子(v, 'prt') or any((c.dep_ == 'prep' and c.text.lower() in ('on', 'off', 'in', 'into', 'out') for c in v.children))) and (not _子(v, 'dobj', 'nsubjpass')):
            出.append(語.行('類', 號(v), '移動', 'get on、get off', '動作歸類'))
            continue
        if not _子(v, 'dobj', 'nsubjpass') and __import__('時間速度讀者').端(v.lemma_, [c.text.lower() for c in v.children if c.dep_ in ('prt', 'advmod')]) == '起' and any((c.dep_ in ('prt', 'advmod') for c in v.children)) and (文法部件.動型(v.lemma_, False, ())[0] == '放'):
            出.append(語.行('類', 號(v), '移動', 'set out、set off', '動作歸類'))
            continue
        類, 依 = 文法部件.動型(文法部件._原(v.text) if v.lemma_ != 'be' else 'be', 有收, tuple((c.text.lower() for c in v.children if c.dep_ in ('prt', 'advmod') and c.pos_ in ('ADP', 'ADV', 'PART'))))
        受們 = _子(v, 'dobj')
        if 類 == '放' and (not 受們) and (not _被動(v)) and any((是次數(c) for c in v.children)):
            類, 依 = ('做', '做幾次，沒有東西')
        if 類 == '拿到' and v.lemma_ == 'take' and any((是時間(x) for x in [*受們, *_子(v, 'npadvmod')])) and all((是時間(x) or 是人(x) for x in 受們)):
            類, 依 = ('做', '花時間')
        if 受們 and v.lemma_ in 表()['受詞是錢就是收到的動詞'] and all((是錢(實(x)) for x in 受們)):
            類, 依 = ('拿到', '受詞是錢')
        if 類 in ('拿到', '做') and 受們 and (類 == '拿到' or all((not any((k.dep_ in ('poss', 'det') and k.lower_ not in ('a', 'an') for k in x.children)) for x in 受們))) and (not _被動(v)) and (not any(介片(v, ('from', 'off', 'out', 'of')))) and all((做出來的(v.lemma_, x.lemma_.lower()) for x in 受們)):
            類, 依 = ('做出', '動作當場做出這樣東西')
        if 類 == '做' and 受們 and any((容器們.get(x.idx) == '容器' and (not any((k.like_num or k.dep_ == 'det' for k in x.children))) for _, x in 介片(v, ('into',)))):
            類, 依 = ('放', '東西 into 容器')
        if v.lemma_ == 'pass' and 受們 and (not 有收) and all((容器們.get(x.idx) in ('植物', '地方', '車') for x in 受們)):
            類, 依 = ('做', '路過')
        if 類 == '有' and 受們 and ('容器' in 文法部件.型別(v.lemma_)):
            類, 依 = ('做', '容器當動作')
        出.append(語.行('類', 號(v), 類, 依, '動作歸類'))
    return 出

def _睡多久(v, c) -> bool:
    return c.dep_ == 'dobj' and 是時間(c) and any((k.dep_ == 'nummod' for k in c.children)) and (not any((k.text.lower() in ('every', 'each') for k in c.subtree))) and (v.lemma_ not in 表()['時間當東西的動詞'])

def _各自(v, c) -> bool:
    return c.text.lower() == 'each' and (not list(c.children)) and any((x.dep_ == 'nsubj' and x.i < c.i for x in v.children))

def 主動(句, 文, 行們):
    import 文法部件
    出 = []
    for v in 動們(文, 行們):
        if v.lemma_ == 'be' or _被動(v):
            continue
        出 += [_角(v, '主', x, '主詞', '主動') for c in _子(v, 'nsubj') if not 是空主(c) and (not 關係的(c)) and (c not in _搬前面的(v)) and (not _各自(v, c)) for x in 展(c)]
        受 = [_兩受(v)[0]] if _兩受(v) else [*_子(v, 'dobj'), *_搬前面的(v)]
        受 = 受 or _交的(v)
        受 = 受 or [c for c in _子(v, 'npadvmod') if not 是時間(c) and any((k.dep_ == 'nummod' for k in c.children))]
        後 = next((c for c in v.children if c.dep_ == 'conj' and c.pos_ == 'VERB' and (c.i == v.i + 2) and (v.doc[v.i + 1].text.lower() == 'and')), None)
        if not 受 and 後 is not None and _子(後, 'dobj') and (not _子(後, 'nsubj')) and (文法部件.動向(文法部件._原(v.text)) in ('得', '失')):
            受 = _子(後, 'dobj')
        出 += [_角(v, '到', x, '受詞', '主動') for c in 受 if v.lemma_ in ('owe', 'pay') and len(受) == 1 and (c.tag_ != 'JJR') and 是人(c) and (not 關係的(c)) for x in 展(c)]
        受 = [c for c in 受 if not (v.lemma_ in ('owe', 'pay') and len(受) == 1 and (c.tag_ != 'JJR') and 是人(c))]
        出 += [_角(v, '受', x, '受詞', '主動') for c in 受 if not 關係的(c) and (not 是次數(c)) for x in 展(c) if not _睡多久(v, c) and (x.text.lower() != 'each' or (len(受) == 1 and len(展(c)) == 1))]
    return 出

def _交的(v) -> list:
    們 = [c for c in _子(v, 'dative') if c.pos_ != 'ADP']
    return 們 if 們 and (not _子(v, 'dobj')) and any((p.text.lower() == 'to' and 是人(實(x)) for p in v.children if p.dep_ in ('prep', 'dative') and p.pos_ == 'ADP' for x in p.children if x.dep_ == 'pobj')) else []

def 收的人(句, 文, 行們):
    出 = []
    for v in 動們(文, 行們):
        if v.lemma_ == 'be':
            continue
        出 += [_角(v, '到', x, '兩個受詞', '收的人') for c in _子(v, 'dative') if c.pos_ != 'ADP' and c not in _交的(v) for x in 展(c)]
        if (兩 := _兩受(v)):
            出.append(_角(v, '到', 兩[1], '兩個受詞', '收的人'))
        有得收 = any((not 是錢(實(c)) for c in _子(v, 'dobj', 'nsubjpass'))) or any((關係的(c) for c in v.children))
        出 += [_角(v, '到', x, 'for', '收的人') for 介, x in 介片(v, ('for',)) if 是人(x) and 有得收 and (x.pos_ != 'NOUN' or 主型(x) != '食物')]
        出 += [_角(v, '為', x, 'for', '收的人') for 介, x in 介片(v, ('for',)) if not (是人(x) and 有得收 and (x.pos_ != 'NOUN' or 主型(x) != '食物')) and (not 是時間(x)) and (not 是錢(x)) and (not _是價名(x)) and (x.pos_ in ('NOUN', 'PRON')) and (not 那段多久(x))]
    return 出

def _by是多少(x) -> bool:
    if ':' in x.text:
        return False
    'marked down by 20%、cut by 5 dollars：by 後面是多少；by 20 students、by Ann：是誰。被動、從哪到哪 都問這裡，兩個 by 各走各的（電腦Codex 12-24 02:01）。'
    import 文法部件
    return not 是人(x) and (x.pos_ == 'NUM' or x.text in ('%', '$') or 是時間(x) or (any((c.dep_ == 'nummod' or c.text.lower() in ('half', 'third') for c in x.children)) and 文法部件.主型(x.text) in ('度量', '錢', '時間', '不明')))

def 被動(句, 文, 行們):
    出 = []
    for v in 動們(文, 行們):
        if not _被動(v) or v.lemma_ == 'be' or _整句就這個動作(v):
            continue
        受 = _子(v, 'dobj')
        頭 = v
        while _跟著被動(頭):
            頭 = 頭.head
        出 += [_角(v, '到' if 受 else '受', x, '被動的主詞', '被動') for c in _子(頭, 'nsubjpass') if not 關係的(c) for x in 展(c)]
        出 += [_角(v, '受', x, '被動後面的東西', '被動') for c in 受 for x in 展(c)]
        做 = [x for c in _子(v, 'agent') for k in c.children if k.dep_ == 'pobj' for x in 展(k) if not _by是多少(x)] or [x for _, x in 介片(v, ('by',)) if 是人(x) or (受 and x.pos_ in ('NOUN', 'PROPN') and (not 是時間(x)) and (not any((c.dep_ == 'nummod' for c in x.children))))]
        出 += [_角(v, '主', x, 'by', '被動') for x in 做] or [_角(v, '主', '空', '沒寫 by 誰', '被動')]
    return 出

def _斜(x):
    return next((c for c in x.children if c.dep_ in ('nmod', 'compound') and c.i + 1 < x.i and (x.doc[c.i + 1].text == '/')), None)

def _方位(v, x) -> bool:
    import 文法部件
    return x.lemma_.lower() in 表()['方位字'] and (not 文法部件.走動(文法部件._原(v.text)))

def _快慢(介, x) -> bool:
    return _斜(x) is not None or (介.text.lower() == 'at' and any((c.dep_ == 'nummod' for c in x.children)) and any((c.text.lower() in ('per', 'a', 'an', 'each', 'every') or (是時間(c) and c != x) for c in x.subtree)) and (not 是時間(x)) and (not 是錢(x)))

def _頭尾(介, x) -> bool:
    return x.text.lower() in ('start', 'beginning', 'end', 'outset') and 介.text.lower() in ('at', 'in') and (not any((c.text.lower() == 'of' for c in x.children)))

def _幾點(動, 介, x) -> bool:
    import 文法部件
    return 介.text.lower() == 'at' and x.pos_ == 'NUM' and (not list(x.children)) and (not (_子(動, 'dobj') and 文法部件.動向(文法部件._原(動.text)) in ('得', '失', '看情況')))

def _分東西(原形: str) -> bool:
    import 文法部件
    from 詞網帳 import wn
    return any(({'share.v.01', 'divide.v.01', 'distribute.v.01'} & set(文法部件._上位([x])) for x in wn.synsets(原形, 'v')[:8]))

def _分給(v) -> list:
    if not _子(v, 'dobj', 'nsubjpass') or not _分東西(v.lemma_.lower()):
        return []
    return [(介, x) for 介, x in 介片(v, ('among', 'between')) if 是人(x) or 是時間(x) or 主型(x) in ('人', '動物', '一群人')]

def 切小還是變成(原形: str) -> str:
    import 載入
    表 = 載入.表('常識/切小還是變成.json')
    return next((種 for 種 in ('切小', '變成別的') if 原形 in 表[種]['英'].split()), '')

def _切成(v) -> list:
    if 切小還是變成(v.lemma_.lower()) != '切小':
        return []
    們 = [x for _, x in _介(v, ('into',)) if x.tag_ == 'NNS' or any((c.dep_ == 'nummod' for c in x.children))]
    return [(物, x) for 物 in _子(v, 'dobj', 'nsubjpass')[:1] for x in 們[:1]]

def _變了幾秒(v, x) -> bool:
    from 基本 import 換寫
    return x.tag_ == 'NNS' and _有數(x) and 換寫.會變的(v.lemma_) and ({'from', 'to'} <= {c.text.lower() for c in v.children if c.dep_ == 'prep' and any((k.dep_ == 'pobj' and k.lemma_ == x.lemma_ and _有數(k) for k in c.children))})

def _有數(t) -> bool:
    return any((c.dep_ == 'nummod' for c in t.children))

def 從哪到哪(句, 文, 行們):
    from 基本.查 import 用處的字
    from 基本 import 換寫
    出 = []
    for v in 動們(文, 行們):
        出 += [] if v.lemma_ == 'be' and (not any((主型(c) == '度量' for c in _子(v, 'attr')))) else [_角(v, 色, x, 介.text.lower(), '從哪到哪') for 色, 鍵 in (('到', '去的介詞'), ('從', '從的介詞')) for 介, x in 介片(v, 表()[鍵]) if (not 是時間(x) or _變了幾秒(v, x)) and (not _方位(v, x))]
        出 += [_角(v, '處', x, 介.text.lower(), '從哪到哪') for 介, x in 介片(v, ('to',)) if _方位(v, x)]
        出 += [_角(v, '往', x, 介.text.lower(), '從哪到哪') for 介, x in 介片(v, 用處的字('往那邊走')) if x.i == 0 or 文[x.i - 1].text.lower() not in ('each', 'one')]
        if v.lemma_ != 'be' or (not _地方在前(v) and (_說誰在哪(v) or _子(v, 'acomp', 'attr') or any((k.dep_ == 'npadvmod' for c in _子(v, 'advmod') for k in c.children))) and (not any((是空主(c) for c in v.children))) and (not any((是剩的(c) for c in v.children)))):
            掛 = 介片(v, 表()['在的介詞']) + [(介, x) for 介, x in 介片(v, ('over',)) if 鋪在哪(介)]
            掛 += [(c, x) for c in 文 if c.pos_ == 'ADP' and c.text.lower() in 表()['在的介詞'] and (c.head.pos_ == 'NOUN') and _是量(c.head) and (next((a for a in c.ancestors if a.pos_ in ('VERB', 'AUX')), None) == v) for k in c.children if k.dep_ == 'pobj' for x in 展(k) if (c, x) not in 掛 and (not 是合計(x))]
            掛 = [(介, x) for 介, x in 掛 if x.text.lower() != 'each' and (v.lemma_ != 'be' or 介.i > v.i or (介.head == v and x.pos_ != 'NUM' and (介.i == 0 or 文[介.i - 1].is_punct)))]
            停 = [x for 介, x in 掛 if 介.text.lower() == 'at' and v.lemma_ in ('stand', 'stay', 'remain', 'start', 'peak', 'sit') and (主型(x) == '度量') and any((c.dep_ == 'nummod' for c in x.children))]
            出 += [_角(v, '量', x, 'at', '從哪到哪') for x in 停]
            出 += [_角(v, '處', x, 介.text.lower(), '從哪到哪') for 介, x in 掛 if x not in 停 and 號(x) != 問的單位(文) and (not 那段多久(x)) and (not 是時間(x)) and (not _快慢(介, x)) and (not 是錢(x)) and (not (介.text.lower() == 'at' and _是價名(x))) and (not _幾點(v, 介, x)) and (not _頭尾(介, x))]
            出 += [_角(v, '量', _斜(x) or x, 'at', '從哪到哪') for 介, x in 介片(v, ('at',)) if _快慢(介, x)]
            出 += [_角(v, '量', x, 'by', '從哪到哪') for 介, x in _介(v, ('by',)) if _by是多少(x) and (not (是時間(x) and x.pos_ != 'NUM' and (not any((c.dep_ == 'nummod' or c.text.lower() in ('a', 'an', 'half') for c in x.children))))) or (介.dep_ != 'agent' and (not 是人(x) or (換寫.會變的(v.text) and x.pos_ == 'NOUN' and (not _子(v, 'dobj', 'auxpass')))) and (':' not in x.text) and any((c.dep_ == 'nummod' for c in x.children)))]
        出 += [_角(v, '不在', x, 介.text.lower(), '從哪到哪') for 介, x in 介片(v, 表()['在外面的介詞']) if not 是時間(x)]
        if _被動(v) and v.lemma_ in ('make', 'compose', 'build') or v.lemma_ == 'consist':
            出 += [_角(v, '內', x, 'of', '從哪到哪') for h in [v, *_子(v, 'prt', 'prep')] for c in h.children if c.text.lower() == 'of' for k in c.children if k.dep_ == 'pobj' for x in 展(k)]
        if _被動(v):
            出 += [_角(v, '樣', c, '叫', '從哪到哪') for c in _子(v, 'oprd') if c.pos_ == 'PROPN']
            出 += [_角(v, '比', x, 'like', '從哪到哪') for 介, x in _介(v, ('like',))]
        if not _被動(v):
            出 += [_角(v, '處', x, 'by', '從哪到哪') for 介, x in _介(v, ('by',)) if x.pos_ == 'NOUN' and 號(x).rstrip('0123456789') in ('地方', '家具', '東西', '植物', '容器') and (not _by是多少(x)) and any((c.text.lower() in ('the', 'a', 'an') for c in x.children))]
    比 = {號(t) for t in 文 if t.text.lower() == 'ratio'}
    出 = [x if not ((d := 語.取欄([x], '角')[0])['角色'] == '處' and d['誰'] in 比) else 語.行('角', d['號'], '樣', d['誰'], d['依據'], d['寫的']) for x in 出]
    分 = {(號(v), 號(x)): 介 for v in 動們(文, 行們) for 介, x in _分給(v)}
    切 = {(號(v), 號(x)): 物 for v in 動們(文, 行們) for 物, x in _切成(v)}
    出 = [x for x in 出 if not ((d := 語.取欄([x], '角')[0])['角色'] in ('處', '到') and (d['號'], d['誰']) in {**分, **切})]
    出 += [語.行('角', 動, '到', 誰, 介.text.lower(), '從哪到哪') for (動, 誰), 介 in 分.items()]
    出 += [語.行('角', 號(實(物)), '帶', 誰, 'into', '從哪到哪') for (_, 誰), 物 in 切.items()]
    出 += [語.行('角', 號(v), '處', 號(文[t.i + 1]), 文[t.i - 1].text.lower(), '從哪到哪') for t in 文[1:-1] if t.text.lower() == 'each' and 文[t.i + 1].text.lower() == 'other' and (文[t.i - 1].pos_ == 'ADP') and (文[t.i - 1].text.lower() not in (*表()['去的介詞'], *表()['從的介詞'])) for v in [next((a for a in t.ancestors if a.pos_ in ('VERB', 'AUX')), None)] if v is not None]
    return 出

def _某一天(t) -> bool:
    return t.i == 1 and t.doc[0].text == 'One' and (t.doc[0].head == t) and (t.tag_ == 'NN')

def _哪件事的(v, 介, x):
    if not (x.text.lower().replace('.', '') in ('am', 'pm') or ':' in x.text):
        return v
    if (近 := [w for w in v.doc[v.i + 1:介.i] if w.dep_ == 'conj' and w.pos_ == 'VERB']):
        return 近[-1]
    return v.head if v.dep_ == 'xcomp' and v.tag_ == 'VBG' and (v.i == v.head.i + 1) else v

def _這一季(t) -> bool:
    import 文法部件
    return t.dep_ == 'npadvmod' and any((c.text.lower() in ('this', 'last', 'next', 'that') for c in t.children)) and ('時間' in 文法部件.型別(t.text) or t.text.lower() == 'quarter')

def 什麼時候(句, 文, 行們):
    出 = []
    for v in 動們(文, 行們):
        出 += [_角(v, '時', x, '', '什麼時候') for x in _子(v, 'npadvmod') if _這一季(x) and (not 是時間(x))]
        出 += [_角(v, '時', x, '', '什麼時候') for x in _子(v, 'npadvmod', 'advmod') if 是時間(x) and _某一天(x) or (是時間(x) and (not any((c.dep_ == 'nummod' or c.text.lower() in ('a', 'an', 'each', 'every') for c in x.children))))]
        出 += [_角(v, '時', y, '', '什麼時候') for x in _子(v, 'npadvmod') if 是時間(x) for y in x.children if y.dep_ == 'conj' and 是時間(y) and (not any((c.dep_ == 'nummod' for c in y.children)))]
        出 += [_角(v, '時', x, 介.text.lower(), '什麼時候') for 介, x in 介片(v, ('from', 'to')) if 是時間(x) and (x.text[0].isupper() or x.text.lower().replace('.', '') in ('am', 'pm') or ':' in x.text)]
        出 += [_角(v, '時', x, 介.text.lower(), '什麼時候') for 介, x in 介片(v, ('after', 'before', 'until', 'since', 'through', 'by', *表()['用處']['這段時間'])) if not 那段多久(x) and (not 做了那麼久(介, x)) and (x.pos_ in ('NOUN', 'PROPN') or (':' in x.text and 是時間(x))) and (介.text.lower() not in ('over', 'through', 'by') or 是時間(x)) and (not (介.text.lower() == 'by' and x.tag_ == 'NNS'))]
        出 += [_角(_哪件事的(v, 介, x), '時', x, 介.text.lower(), '什麼時候') for 介, x in 介片(v, [k for k in 表()['在的介詞'] if k != 'through']) if _幾點(v, 介, x) or _頭尾(介, x) or (是時間(x) and (x.text.lower().replace('.', '') in ('am', 'pm') or not any((c.dep_ == 'nummod' and c.i < x.i for c in x.children))))]
    return _鐘點後面的日子(文, 出)

def _鐘點後面的日子(文, 出):
    誰的 = {d['誰']: d['號'] for d in 語.取欄(出, '角') if d['角色'] == '時'}
    for x in 文:
        if x.dep_ == 'npadvmod' and 是時間(x) and x.left_edge.i and ((鐘 := 文[x.left_edge.i - 1]).text.lower().replace('.', '') in ('am', 'pm')) and (動 := 誰的.get(號(鐘))) and (誰的.get(號(x)) != 動):
            出 = [y for y in 出 if (d := 語.取欄([y], '角')[0])['誰'] != 號(x) or d['角色'] != '時'] + [語.行('角', 動, '時', 號(x), '', '什麼時候')]
    return 出

def _在那裡多久(v) -> bool:
    主 = _子(v, 'nsubj')
    return v.lemma_ == 'be' and len(主) == 1 and (主[0].tag_ in ('NN', 'NNP', 'PRP')) and (not any((是空主(c) for c in v.children))) and any((是時間(x) for _, x in 介片(v, ('for',)))) and (not any((_有數(c) for c in 主[0].children)))

def _說誰在哪(v) -> bool:
    return _在那裡多久(v) and (not _子(v, 'acomp', 'attr')) and bool(介片(v, 表()['在的介詞'])) or (v.lemma_ == 'be' and (not any((是空主(c) for c in v.children))) and (not _子(v, 'acomp', 'attr')) and any((c.pos_ in ('PROPN', 'PRON') and (not 關係的(c)) for c in _子(v, 'nsubj'))) and bool(介片(v, 表()['在的介詞'])))

def _地方在前(v) -> bool:
    後 = _子(v, 'attr', 'nsubj')
    return bool(後) and v.i > 0 and all((c.i > v.i and c.pos_ not in ('PROPN', 'PRON') and _有數(c) for c in 後)) and any((c.dep_ == 'prep' and c.i < v.i for c in v.children)) and (v.doc[-1].text != '?')

def 那裡有(句, 文, 行們):
    出 = []
    for v in 動們(文, 行們):
        if v.lemma_ != 'be':
            continue
        there = any((是空主(c) for c in v.children)) or _地方在前(v)
        比 = [x for _, x in 介片(v, ('in',)) if x.text.lower() == 'ratio']
        if 比 and (not there):
            continue
        if _在那裡多久(v):
            continue
        特價 = lambda 介, x: 介.text.lower() == 'on' and x.text.lower() == 'sale' and (not any((c.dep_ in ('det', 'poss') for c in x.children)))
        處 = [x for 介, x in 介片(v, 表()['裝得下的介詞']) if not 是時間(x) and (not 特價(介, x)) and (x.text.lower() != 'ratio')] + [c for c in _子(v, 'advmod') if c.text.lower() in ('here', 'inside', 'outside', 'upstairs') or (c.text.lower() == 'there' and (not there))]
        物 = [x for c in (_子(v, 'attr', 'nsubj', 'dobj') if there else _子(v, 'nsubj')) if not 是空主(c) for x in 展(c)]
        處 = 處 or [c for x in 物 for c in _子(x, 'advmod') if there and c.text.lower() == 'here']
        剩 = any((是剩的(c) for c in v.children))
        高低 = [c for c in v.children if c.dep_ == 'prep' and any((k.dep_ == 'npadvmod' and _有數(k) for k in c.children))]
        if 高低 and (not there):
            continue
        旁邊 = [] if 處 else [(介, x) for 介, x in 介片(v, 表()['在的介詞']) if not 是時間(x) and (not 特價(介, x)) and (x not in 比)]
        if not 物 or (not there and (not 處 and (not 旁邊) and (not 剩) or _子(v, 'attr', 'acomp') or any((k.dep_ == 'npadvmod' for c in _子(v, 'advmod') for k in c.children)) or any((x.pos_ in ('PROPN', 'PRON') for x in 物)))):
            continue
        出.append(語.行('當', 號(v), 'have', '那裡有', '那裡有'))
        出 += [_角(v, '受', x, '那裡有', '那裡有') for x in 物]
        出 += [_角(v, '處', x, 介.text.lower(), '那裡有') for 介, x in 旁邊]
        出 += [_角(v, '樣', x, 'in', '那裡有') for x in 比]
        出 += [_角(v, '主', x, '在那裡', '那裡有') for x in 處] or [_角(v, '主', '空', '沒寫在哪', '那裡有')]
    return 出

def 是什麼樣(句, 文, 行們):
    出 = []
    for v in 動們(文, 行們):
        if v.lemma_ == 'become':
            出 += [_角(v, '樣', c, '', '是什麼樣') for c in _子(v, 'attr') if any((k.dep_ == 'nummod' for k in c.children))]
        if v.lemma_ != 'be' or any((是空主(c) for c in v.children)) or _地方在前(v):
            continue
        樣 = _子(v, 'acomp', 'attr') or [c for c in _子(v, 'advmod') if c.pos_ in ('ADV', 'ADJ') and any((k.dep_ == 'npadvmod' for k in c.children))]
        樣 = 樣 or [c for c in v.children if c.text.lower() in ('on', 'off') and c.pos_ in ('ADV', 'ADJ') and (c.dep_ in ('advmod', 'prt')) and (c.i == v.i + 1) and (not list(c.children))]
        比們 = [x for x in 樣 if x.dep_ == 'attr' and any((c.text.lower() == 'than' and c.i < x.i for c in x.subtree))]
        出 += [_角(v, '比', y, 'than', '是什麼樣') for x in 比們 for y in 展(x)] if any((x.dep_ == 'acomp' for x in 樣)) else []
        樣 = [x for x in 樣 if x not in 比們] if any((x.dep_ == 'acomp' for x in 樣)) else 樣
        比 = [x for _, x in 介片(v, ('in',)) if x.text.lower() == 'ratio'] if not 樣 else []
        if 比:
            出 += [_角(v, '樣', x, 'in', '是什麼樣') for x in 比] + [_角(v, '處', x, 介.text.lower(), '是什麼樣') for 介, x in 介片(v, (*表()['在的介詞'], 'among', 'out')) if x not in 比 and (not 是時間(x))]
        在時候 = any((c.dep_ == 'prep' and any((k.dep_ == 'pobj' and 是時間(k) for k in c.children)) for c in v.children)) and (not any((是剩的(c) for c in v.children))) and (not any((not 是時間(x) for _, x in 介片(v, (*表()['裝得下的介詞'], *表()['在的介詞'])))))
        高低 = [k for c in v.children if c.dep_ == 'prep' for k in c.children if k.dep_ == 'npadvmod' and _有數(k)]
        出 += [_角(v, '量', k, k.head.text.lower(), '是什麼樣') for k in 高低] + [_角(v, '處', x, k.head.text.lower(), '是什麼樣') for k in 高低 for c in k.head.children if c.dep_ == 'pobj' for x in 展(c) if not _說誰在哪(v)]
        給誰 = [(介, x) for w in ([v] if not 樣 else [x for x in 樣 if x.pos_ == 'NOUN']) for 介, x in 介片(w, ('for',)) if not 是時間(x) and (not _有數(x))]
        出 += [_角(v, '為', x, 'for', '是什麼樣') for 介, x in 給誰]
        if 樣 or 比 or 在時候 or 高低 or 給誰 or _說誰在哪(v):
            出 += [_角(v, '主', x, '主詞', '是什麼樣') for c in _子(v, 'nsubj') if not 關係的(c) for x in 展(c)]
            出 += [_角(v, '樣', y, '', '是什麼樣') for x in [next((k for k in x.children if x.pos_ == 'NUM' and k.i == x.i + 1 and (k.text.lower() in ('more', 'fewer', 'less'))), x) for x in 樣] for y in (展(x) if x.pos_ in ('NOUN', 'PROPN', 'NUM') else 一串(x))]
            出 += [_角(v, '量', 實(k), 號(h), '是什麼樣') for x in 樣 for h in dict.fromkeys([*一串(x), *(c for c in x.children if c.dep_ == 'conj')]) for k in h.children if (k.dep_ == 'npadvmod' or (k.dep_ in ('advmod', 'amod') and h.tag_ == 'JJR' and (k.text.lower() == 'much') and k.i and (文[k.i - 1].text.lower() == 'how'))) and k.text.lower() != 'each' and (not (h.pos_ in ('NUM', 'SYM') and 是時間(k))) and (not any((c.text.lower() == 'times' for c in k.children)))]
    return 出

def _東西做不了(v, 物, 上) -> bool:
    import 文法部件
    if 主型(物) not in ('東西', '食物', '飲料', '容器', '讀物', '穿戴', '植物', '錢', '度量', '家具', '時間') or not all((是人(實(c)) for c in _子(上, 'nsubj'))):
        return False
    受 = [實(c) for c in _子(v, 'dobj', 'npadvmod')]
    return 文法部件.動型(文法部件._原(v.text))[0] not in ('是', '有', '不明') and (not any((主型(x) in ('度量', '錢', '時間') for x in 受))) and (v.lemma_ not in 表()['東西自己會的動詞'])

def _整句就這個動作(v) -> bool:
    return v.dep_ == 'acl' and v.tag_ in ('VBN', 'VBD') and v.text.endswith('ed') and (v.head.dep_ == 'ROOT') and (v.head.pos_ in ('NOUN', 'PROPN')) and (v.doc[-1].text == '.') and (not _子(v, 'agent', 'dobj', 'auxpass')) and any((c.dep_ in ('prt', 'advmod', 'prep') for c in v.children)) and (not any((t.i != v.i and t.pos_ in ('VERB', 'AUX') for t in v.doc)))

def 關係子句(句, 文, 行們):
    import 文法部件
    出 = []
    for v in 動們(文, 行們):
        if v.dep_ in ('relcl', 'acl') and v.tag_ == 'VB' and any((c.text.lower() == 'to' and c.dep_ == 'aux' for c in v.children)) and (not _子(v, 'nsubj', 'dobj', 'attr', 'acomp')) and (v.lemma_ != 'be'):
            先, 上 = (實(v.head), next((a for a in v.head.ancestors if a.pos_ == 'VERB'), None))
            if 主型(先) in ('人', '時間', '地方') or 是人(先) or (v.head.dep_ == 'pobj' and 先 == v.head) or (v.head.dep_ == 'attr' and (not any((是空主(c) for c in v.head.head.children)))) or any((c.dep_ == 'prep' and (not any((k.dep_ in ('pobj', 'pcomp') for k in c.children))) for c in v.children)):
                continue
            出.append(_角(v, '受', 先, '前面那個名詞', '關係子句'))
            出 += [_角(v, '主', x, f'跟 {上.text} 同一個', '關係子句') for c in (_子(上, 'nsubj') if 上 is not None and 上.lemma_ in ('have', 'need', 'want', 'buy', 'get') else []) if not 關係的(c) for x in 展(c)]
            continue
        if v.dep_ not in ('relcl', 'acl') or (v.lemma_ == 'be' and (not any((關係的(c) for c in v.children)))) or (v.dep_ == 'acl' and v.tag_ != 'VBN' and (v.tag_ != 'VBG')):
            continue
        先 = 實(v.head)
        if _整句就這個動作(v):
            出.append(_角(v, '主', 先, '主詞', '主動'))
            continue
        if v.lemma_ == 'be' and (not _子(v, 'attr', 'acomp')) and any((c.dep_ == 'prep' for c in v.children)):
            continue
        if v.tag_ == 'VBG' and v.dep_ == 'acl' and ((上 := next((a for a in v.head.ancestors if a.pos_ == 'VERB'), None)) is not None) and _子(上, 'nsubj') and (主型(先) in ('地方', '時間') and 文法部件.走動(文法部件._原(上.text)) or _東西做不了(v, 先, 上)):
            出 += [_角(v, '主', x, f'跟 {上.text} 同一個', '關係子句') for c in _子(上, 'nsubj') if not 關係的(c) for x in 展(c)]
            continue
        if any((c.text.lower() == 'where' for c in v.children)):
            出.append(_角(v, '處', 先, 'where', '關係子句'))
            continue
        if v.tag_ == 'VBG' and v.dep_ == 'acl' or any((關係的(c) for c in _子(v, 'nsubj'))):
            色 = '主'
        elif any((c.text.lower() == 'of' and any((關係的(k) for k in c.children)) for c in v.children)):
            continue
        elif _被動(v) and (not _子(v, 'nsubjpass')) or any((關係的(c) for c in _子(v, 'nsubjpass', 'dobj'))) or (not _子(v, 'dobj') and _子(v, 'nsubj')):
            色 = '受'
        else:
            continue
        出.append(_角(v, 色, 先, '前面那個名詞', '關係子句'))
    return 出

def _命令(v) -> bool:
    return v.dep_ == 'conj' and v.tag_ == 'VB' and (v.head.tag_ in ('VBD', 'VBZ')) and (not _子(v, 'aux', 'nsubj'))

def 借主語(句, 文, 行們):
    出 = []
    for v in 動們(文, 行們):
        if v.text.lower() == 'including' and v.head.pos_ in ('NOUN', 'PROPN'):
            出.append(_角(v, '主', 實(v.head), '前面那個名詞', '借主語'))
            出 += [_角(v, '受', x, 'including', '借主語') for k in v.children if k.dep_ == 'pobj' for x in 展(k)]
            continue
        if _子(v, 'nsubj', 'nsubjpass', 'expl') or v.dep_ not in ('conj', 'xcomp', 'advcl', 'pcomp', 'dep') or _被動(v):
            continue
        if _命令(v):
            continue
        上 = v.head
        while 上 is not None:
            if (主 := _子(上, 'nsubj', 'nsubjpass')):
                if any((c in v.ancestors for c in 主)):
                    出.append(_角(v, '主', '空', '在主詞裡面，沒說是誰', '借主語'))
                    break
                if all((關係的(c) for c in 主)):
                    出.append(_角(v, '主', '空', '看不出跟誰同一個', '借主語'))
                if v.dep_ in ('pcomp', 'conj') and v.tag_ == 'VBG' and (v.i < 上.i) and (上.lemma_ == 'be') and any((是剩的(c) for c in 上.children)) and (not any((是人(c) for c in 主))):
                    出.append(_角(v, '主', '空', '主句問的是東西，沒說是誰', '借主語'))
                    break
                if 上.lemma_ in ('take', 'cost') and all((c.text.lower() == 'it' for c in 主)):
                    出.append(_角(v, '主', '空', 'it takes 沒說是誰', '借主語'))
                    break
                出 += [_角(v, '主', x, f'跟 {上.text} 同一個', '借主語') for c in 主 if not 關係的(c) for x in 展(c)]
                break
            上 = 上.head if 上.head != 上 else None
    return 出

def _家(動) -> list:
    出, 等 = ([], [動])
    while 等:
        t = 等.pop(0)
        出.append(t)
        等 += [c for c in t.children if c.dep_ in ('dobj', 'attr', 'acomp', 'npadvmod', 'nsubj', 'nsubjpass', 'prep', 'pobj', 'nummod', 'amod', 'advmod', 'conj', 'dative') and c.pos_ not in ('VERB', 'AUX')]
    return 出

def _介(動, 介們) -> list:
    return [(c, x) for t in _家(動) if not 引比的(t) for c in t.children if c.text.lower() in 介們 and (not 反的(c)) and (c.pos_ in ('ADP', 'SCONJ', 'CCONJ')) for k in c.children if k.dep_ in ('pobj', 'nsubj', 'dobj') for x in 展(k)]

def _帶每(t):
    if t.dep_ == 'pobj' and t.head.text.lower() == 'with' and any((c.text.lower() in ('each', 'apiece') and c.i > t.i for c in t.children)):
        return next((x for x in reversed(t.doc[:t.head.i]) if x.pos_ == 'NOUN' and x.dep_ not in ('compound', 'nummod')), None)
    return None

def _做那麼久(k) -> bool:
    頭 = k.left_edge.i
    return 頭 > 0 and k.doc[頭 - 1].text.lower() == 'for'

def _早多久(t) -> bool:
    return t.i + 1 < len(t.doc) and t.doc[t.i + 1].text.lower() in ('before', 'after', 'ago', 'later', 'earlier')

def 每一(句, 文, 行們):
    出 = []
    for t in 文:
        每 = next((k for k in t.children if k.dep_ == 'pobj'), None) if t.text.lower() == 'per' else t if t.dep_ in ('npadvmod', 'dobj', 'appos') and any((c.dep_ == 'det' and c.text.lower() in ('a', 'an', 'each', 'every') and (c.i == t.i - 1) for c in t.children)) else None
        頭 = t.i if t.text.lower() == 'per' else t.i - 1
        量 = 文[頭 - 1] if 每 is not None and 頭 else None
        if 量 is not None and 量.head.text == '$' or (量 is not None and 量.pos_ == 'NUM' and any((c.text == '$' for c in 量.children))):
            量 = next((x for x in 文[量.i - 1:量.i] if x.text == '$')) if 文[量.i - 1].text == '$' else 量
        while 量 is not None and 量.dep_ == 'pobj' and (量.head.text.lower() == 'of') and (量.head.head.pos_ in ('NOUN', 'SYM')):
            量 = 量.head.head
        if 量 is not None and t.text.lower() != 'per' and (號(實(量)).rstrip('0123456789') not in ('度量', '錢', '時間')):
            continue
        if 量 is not None and (量.text == '$' or (量.pos_ == 'NOUN' and any((c.dep_ == 'nummod' for c in 量.children)))):
            出.append(語.行('角', 號(實(量)), '每', 號(每), '掛在數量上', '每一'))
    for t in 文:
        if t.dep_ == 'appos' and t.pos_ == 'NUM' and ((介 := next((c for c in t.children if c.text.lower() == 'per'), None)) is not None) and ((v := next((a for a in t.ancestors if a.pos_ in ('VERB', 'AUX')), None)) is not None):
            出 += [語.行('角', 號(t), '每', 號(實(k)), '掛在數量上', '每一') for k in 介.children if k.dep_ == 'pobj'] + [_角(v, '帶', t, 'per', '每一')]
    出 += [語.行('角', 號(實(t)), '每', 號(外), 'with … each', '每一') for t in 文 if (外 := _帶每(t)) is not None]
    for 介 in 文:
        if 介.text.lower() in (*表()['在的介詞'], 'into') and (各 := next((k for k in 介.children if k.dep_ == 'pobj' and k.text.lower() == 'each' and (not list(k.children))), None)) is not None:
            帶 = next((c for c in 文[:介.i] if c.text.lower() == 'with' and any((k.dep_ == 'pobj' for k in c.children))), None)
            裡 = next((k for h in ([帶] if 帶 is not None else []) for k in h.children if k.dep_ == 'pobj'), None) or next((k for a in 介.ancestors if a.pos_ in ('VERB', 'AUX') for k in _子(a, 'dobj') if k.i < 介.i), None)
            外 = next((t for t in reversed(文[:帶.i]) if t.pos_ == 'NOUN' and any((c.dep_ == 'nummod' for c in t.children))), 各) if 帶 is not None else 各
            if 裡 is not None:
                出.append(語.行('角', 號(實(裡)), '每', 號(外), f'{介.text.lower()} each', '每一'))
    for v in 動們(文, 行們):
        出 += [_角(v, '每', c, c.text.lower(), '每一') for c in [*(x for x in _子(v, 'nsubj') if _各自(v, x)), *(x for x in _子(v, 'advmod') if x.text.lower() == 'each' and x.i < v.i)]]
        出 += [_角(v, '每', x, 介.text.lower(), '每一') for 介, x in _介(v, ('per',))]
        出 += [_角(v, '每', t, c.text.lower(), '每一') for h in 文 if h.dep_ == 'pobj' and h.head.head == v and (是錢(h) or (h.pos_ == 'NUM' and any((k.text == '$' for k in h.children)))) for t in h.children if t.dep_ == 'npadvmod' and t.pos_ == 'NOUN' and (not 是時間(t)) for c in t.children if c.dep_ == 'det' and c.text.lower() in ('a', 'an', 'each', 'every')]
        出 += [_角(v, '每', x, '/', '每一') for x in _家(v) if _斜(x) is not None]
        出 += [_角(v, '每', t, '', '每一') for h in _家(v) for t in h.children if _帶每(h) is None and t.text.lower() in ('each', 'apiece') and (t.dep_ != 'det') and (t.i > h.i) and (not any((c.dep_ == 'prep' for c in t.children))) and (t.dep_ not in ('nsubj', 'pobj'))]
        出 += [_角(v, '每', t, next((c.text.lower() for c in t.children if c.dep_ == 'det')), '每一') for t in _家(v) if t.dep_ in ('npadvmod', 'pobj') and (not _早多久(t)) and 是時間(t) and (t.head.text.lower() not in ('per', 'in', 'on')) and any((c.dep_ == 'det' and (c.text.lower() in ('each', 'every') or (c.text.lower() in ('a', 'an') and (not any((k.text.lower() in ('half', 'quarter') for k in t.children))) and (not (t.dep_ == 'pobj' and t.head.i == c.i - 1)))) for c in t.children))]
    return 出

def _怎麼樣(c) -> bool:
    return bool(c.i) and c.doc[c.i - 1].text.lower() == 'how' and (c.pos_ in ('ADV', 'ADJ')) and (c.text.lower() not in ('many', 'much', 'often')) and c.doc.text.rstrip().endswith('?')
_有幾 = 有幾

def _有多久(x) -> bool:
    return x.tag_ in ('NNS', 'CD') or x.pos_ == 'NUM' or (not (any((c.dep_ == 'det' and c.text.lower() in ('the', 'this', 'that') or c.dep_ == 'poss' for c in x.children)) and any((c.dep_ in ('compound', 'amod') for c in x.children)))) or any((c.dep_ in ('nummod', 'quantmod') or c.text.lower() in ('whole', 'entire', 'next', 'last', 'past', 'first', 'rest') for c in x.children))

def 多久(句, 文, 行們):
    出 = []
    for v in 動們(文, 行們):
        出 += [_角(v, *(('久', 實(k), 'for') if _做那麼久(k) else ('量', 實(k), 介.text.lower())), '多久') for 介 in _子(v, 'prep') if 介.text.lower() in ('before', 'after') for k in 介.children if k.dep_ == 'npadvmod' and 是時間(k)]
        出 += [_角(v, '時', 實(x), 介.text.lower(), '什麼時候') for c, 久 in _介(v, ('for',)) if 是時間(久) for 介 in _子(久, 'prep') if 介.text.lower() in ('before', 'after') for x in _子(介, 'pobj') if not 是時間(x)]
        出 += [_角(v, '久' if c.text.lower() == 'long' else '量', c, 'how', '多久') for c in _子(v, 'advmod') if _怎麼樣(c) and v.lemma_ != 'be']
        出 += [_角(v, '量', 實(k), k.doc[k.i + 1].text.lower(), '多久') for c in _子(v, 'advcl') for k in _子(c, 'npadvmod') if 是時間(k) and _早多久(k) and any((m.dep_ == 'mark' and m.i == k.i + 1 for m in c.children))]
        出 += [_角(v, '量', 實(k), 'ago', '多久') for c in _子(v, 'advmod') if v.lemma_ == 'be' and c.text.lower() == 'ago' for k in _子(c, 'npadvmod')]
        出 += [_角(v, '久' if _有多久(x) else '為', x, 'for', '多久') for _, x in _介(v, ('for',)) if 是時間(x)]
        出 += [_角(v, '久', x, c.text.lower(), '多久') for c, x in _介(v, ('in', 'over')) if (c.lower_ == 'in' or c.i > v.i) and 是時間(x) and _有幾(x) and (not 叫幾號(x))]
        出 += [_角(v, '久', x, 'in', '多久') for 介, x in _介(v, ('during', 'throughout')) if 做了那麼久(介, x)]
        出 += [_角(v, '久', 時, 'for' if 介.text.lower() == 'for' else 'in', '多久') for 介, x in _介(v, ('for', 'in', *表()['用處']['這段時間'])) for 時 in 那段多久(x)]
        出 += [_角(v, '久', x, 'on', '多久') for _, x in _介(v, ('on',)) if 是時間(x) and _有幾(x) and x.head.i and (x.head.head.text.lower() in ('every', 'each'))]
        出 += [_角(v, '久', x, '', '多久') for x in [*(y for c in _子(v, 'npadvmod') for y in [c, *(k for k in c.children if k.dep_ == 'conj' and 是時間(k))]), *(c for c in _子(v, 'dobj') if _睡多久(v, c))] if 是時間(x) and _有幾(x) and (not any((c.text.lower() in ('every', 'each') for c in x.children))) and (not _某一天(x))]
    return 出

def 跟誰比(句, 文, 行們):
    import 文法部件
    from 基本.查 import 字的用處
    出 = []
    for v in 動們(文, 行們):
        出 += [_角(v, '比', y, next((m.text.lower() for m in c.children if m.dep_ == 'mark'), ''), '跟誰比') for t in _家(v) for c in t.children for x in 比的是(c) for y in 展(x)]
        出 += [_角(v, '比', y, 'than', '跟誰比') for t in _家(v) for c in t.children if c.dep_ == 'advcl' and any((m.dep_ == 'mark' and m.text.lower() == 'than' for m in c.children)) and (not 比的是(c)) for x in _子(c, 'nsubj') for y in 展(x)]
        出 += [_角(v, '比', y, 'as', '跟誰比') for t in _家(v) for c in t.children if c.dep_ == 'advcl' and any((m.dep_ == 'mark' and m.text.lower() == 'as' and any((a.text.lower() == 'as' and a.dep_ == 'advmod' for a in 文[v.i:m.i])) for m in c.children)) and (not 比的是(c)) and (not v.lemma_ == 'be' != c.lemma_) for x in _子(c, 'nsubj') for y in 展(x)]
        出 += [_角(v, '比', x, 介.text.lower(), '跟誰比') for 介, x in _介(v, ('than',))]
        出 += [_角(v, '比', x, 'than', '跟誰比') for c in _子(v, 'oprd') if c.text.lower() in ('less', 'more', 'fewer') for 介 in c.children if 介.text.lower() == 'than' for k in 介.children if k.dep_ == 'pobj' for x in 展(k)]
        出 += [_角(v, '比', x, 介.text.lower(), '跟誰比') for 介 in _家(v) if 引比的(介) for c in 介.children if c.dep_ == 'prep' for k in c.children if k.dep_ == 'pobj' for x in 展(k)]
        往 = [a for a in _家(v) if a.pos_ != 'NUM' and {'東南西北', '回來'} & 字的用處(a.text) and 文法部件.走動(文法部件._原(v.text))]
        出 += [_角(v, '受', 實(k), 號(a), '往哪邊走') for a in 往 for k in a.children if k.dep_ == 'npadvmod' and k.lemma_ != 'time']
        出 += [_角(v, '量', 號(k), 號(a), '跟誰比') for a in _子(v, 'acomp') if v.lemma_ == 'be' and a.text.lower() in ('more', 'fewer', 'less') and (not any((c.text.lower() == 'than' for c in a.children))) for k in a.children if k.pos_ == 'NUM' and k.i == a.i - 1]
        出 += [_角(v, '量', 號(k), 號(a), '跟誰比') for k in _子(v, 'attr') if v.lemma_ == 'be' and k.pos_ == 'NUM' for a in k.children if a.i == k.i + 1 and a.text.lower() in ('more', 'fewer', 'less') and (not any((c.text.lower() == 'than' for c in [*a.children, *k.children])))]
        出 += [] if v.lemma_ == 'be' else [_角(v, '量', 實(k), 號(a), '跟誰比') for a in _家(v) if a.pos_ in ('ADJ', 'ADV') and a not in 往 for k in a.children if k.dep_ == 'npadvmod' and k.text.lower() != 'times' and (not (k.i == a.i - 1 and (k.pos_ == 'NUM' or k.text.lower() == 'x') and (a.i + 1 < len(文)) and (文[a.i + 1].pos_ in ('NOUN', 'PROPN')) and (a.text.lower() in ('more', 'fewer'))))]
        出 += [_角(v, '比', x, 'as', '跟誰比') for c in _子(v, 'dobj') for 介 in [*c.subtree, *v.children] if 介.text.lower() == 'as' and 介.dep_ == 'prep' and (介.i > c.i) and any((k.text.lower() == 'same' and k.i < 介.i for k in c.children)) for k in 介.children if k.dep_ == 'pobj' for x in 展(k)]
        出 += [_角(v, '比', x, 'as', '跟誰比') for 介, x in _介(v, ('as',)) if any((t.text.lower() == 'as' and t.i < 介.i for t in 文))]
    return 出

def 帶著(句, 文, 行們):
    return [語.行('角', 號(c.head), '帶', 號(x), 'with', '帶著') for c in 文 if c.text.lower() == 'with' and c.pos_ == 'ADP' and (c.head.pos_ in ('NOUN', 'PROPN', 'VERB', 'AUX')) for k in c.children if k.dep_ == 'pobj' for x in 展(k)]

def _是價名(x) -> bool:
    from 基本.查 import 用處的字
    return x.pos_ == 'NOUN' and x.lemma_.lower() in 用處的字('價錢的名字')

def 多少錢(句, 文, 行們):
    的錢 = lambda x: next((m for _, m in _介(x, ('of',)) if 是錢(m)), x) if _是價名(x) else x
    return [_角(v, '價', 的錢(x), 介.text.lower(), '多少錢') for v in 動們(文, 行們) for 介, x in _介(v, ('for', 'at')) if 是錢(x) or _是價名(x)] + [_角(v, '價', c, 'for', '多少錢') for v in 動們(文, 行們) for h in _家(v) for f in h.children if f.text.lower() == 'for' for c in f.children if c.text.lower() in ('free', 'nothing')]

def 變成的(句, 文, 行們):
    import 文法部件
    from 常識 import 兩半
    出 = []
    for v in 動們(文, 行們):
        帶 = [c.text.lower() for c in v.children if c.i > v.i and (c.dep_ in ('prt', 'advmod', 'acomp', 'oprd') or (c.dep_ == 'prep' and (not list(c.children))))]
        原 = 文法部件._原(v.text.lower())
        成 = next((兩半.變成()[k] for k in [f'{原} {w}' for w in 帶] + [原] if k in 兩半.變成()), None)
        if 成 and (not (原 == 'break' and 帶)):
            出.append(_角(v, '變成', 成, '受' if _子(v, 'dobj', 'nsubjpass') else '主', '變成的'))
    return 出

def 動作的修飾(句, 文, 行們):
    from 基本.查 import 字的用處
    有 = {d['號'] for d in 語.取欄(行們, '動')}
    出 = [語.行('修', 號(v), t.text.lower(), t.idx, '動作的修飾') for v in 動們(文, 行們) for c in v.children if not _怎麼樣(c) and (not (c.text.lower() in ('instead', 'rather') and c.i + 1 < len(文) and 代替的(文[c.i + 1]))) for t in [c, *(k for k in c.children if k.dep_ == 'conj' and (k.pos_ == 'ADJ' or '東南西北' in 字的用處(k.text)) and (c.dep_ in ('advmod', 'acomp')))] if c.dep_ in ('advmod', 'prt', 'acomp', 'oprd') and t.pos_ in ('ADV', 'ADP', 'ADJ', 'PART') and (v.lemma_ != 'be') and (not 是時間(t)) and (not 是次數(t)) and (t.text.lower() not in ('altogether', 'together', 'total', 'left', *表()['虛字'])) and (號(v) in 有)]
    出 += [語.行('修', 號(v), c.text.lower(), c.idx, '動作的修飾') for v in 動們(文, 行們) if v.lemma_ == 'be' and 號(v) in 有 for c in v.children if c.dep_ == 'advmod' and c.pos_ == 'ADV' and (c.text.lower().endswith('ly') or c.text.lower() in ('still', 'already')) and (c.text.lower() not in 表()['虛字'])]
    出 += [語.行('修', 號(v), 'each other', t.idx, '動作的修飾') for t in 文[:-1] if t.text.lower() == 'each' and 文[t.i + 1].text.lower() == 'other' for v in [next((a for a in t.ancestors if a.pos_ in ('VERB', 'AUX') and 號(a) in 有), None)] if v is not None]
    寫了 = {語.取欄([x], '修')[0]['位'] for x in 出} | {d['位'] for d in 語.取欄(行們, '修')}
    出 += [語.行('修', 號(v), c.text.lower(), c.idx, '動作的修飾') for v in 動們(文, 行們) if 號(v) in 有 for c in v.children if c.dep_ == 'prep' and (not any((k.dep_ == 'pobj' for k in c.children))) and (c.i == v.i + 1) and (c.i + 1 < len(文)) and (文[c.i + 1].pos_ == 'ADP') and (str(c.idx) not in 寫了) and ({'流進去', '流出來'} & 字的用處(c.text.lower()))]
    from 常識 import 結果
    for t in 文:
        if 結果.原字(t.text) in 結果.對錯字() and str(t.idx) not in 寫了 and (t.i + 1 == len(文) or 文[t.i + 1].is_punct or 文[t.i + 1].text.lower() in ('and', 'but', 'on', 'in', 'out')):
            v = next((a for a in 動們(文, 行們)[::-1] if a.i < t.i), None)
            if v is not None and v.lemma_ in 結果.表()['對錯動'] and (號(v) in 有) and any((k.like_num or k.text == 'x' for k in 文[v.i + 1:t.i])):
                出.append(語.行('修', 號(v), t.text.lower(), t.idx, '動作的修飾'))
                寫了.add(str(t.idx))
    for t in 文:
        if t.text.lower() in ('instead', 'rather') and t.i + 1 < len(文) and 代替的(文[t.i + 1]):
            continue
        if t.pos_ == 'ADV' and t.dep_ == 'advmod' and (str(t.idx) not in 寫了) and (t.head.pos_ in ('ADP', 'ADV', 'NUM', 'ADJ')) and (t.text.lower() not in ('very', 'too', 'how', 'as', 'twice', 'thrice', 'half')) and (not 是時間(t)) and (t.text.lower() not in ('altogether', 'together', 'total', 'left', 'each', *表()['虛字'], *表()['數的修飾'])):
            v = next((a for a in t.ancestors if a.pos_ in ('VERB', 'AUX') and 號(a) in 有), None)
            出 += [語.行('修', 號(v), t.text.lower(), t.idx, '動作的修飾')] if v is not None else []
    return 出

def 合起來(句, 文, 行們):
    出 = []
    for v in 動們(文, 行們):
        出 += [_角(v, '共', t, '', '合起來') for h in _家(v) for t in h.children if t.text.lower() in ('altogether', 'together', 'total') and t.pos_ == 'ADV' or (h == v and t.text.lower() in ('altogether', 'together', 'total'))]
        出 += [_角(v, '共', k, 'in', '合起來') for t in _家(v) for c in t.children if c.text.lower() == 'in' for k in c.children if 是合計(k)]
        出 += [_角(v, '剩', t, '', '合起來') for h in _家(v) for t in h.children if t.text.lower() == 'left' and (是剩的(t) or (t.pos_ == 'ADV' and (not (t.i + 1 < len(文) and 文[t.i + 1].text == '-'))))]
    return 出

def _是量(t) -> bool:
    return 主型(t) in ('度量', '時間', '錢') and any((k.dep_ == 'nummod' for k in t.children))

def 東西在哪(句, 文, 行們):
    from 基本.查 import 字的用處
    出 = []
    for c in 文:
        字 = c.text.lower()
        if c.pos_ not in ('ADP', 'SCONJ') or c.head.pos_ not in ('NOUN', 'PROPN', 'PRON'):
            continue
        裡 = [x for k in c.children if k.dep_ == 'pobj' for x in 展(k) if not 是合計(x) and x.text.lower() != 'each']
        if 字 in 表()['除外的介詞']:
            出 += [語.行('角', 號(實(c.head)), '除外', 號(x), 字, '東西在哪') for x in 裡]
        elif 反的(c):
            出 += [語.行('角', 號(實(c.head)), '不在', 號(x), 字 if 字 in 表()['在外面的介詞'] else f'not {字}', '東西在哪') for x in 裡]
        elif 字 in {*表()['在的介詞']} - {'between'} and c.pos_ == 'ADP' and (c.head.pos_ != 'PRON') and (not _是量(c.head)) and (not any((是空主(k) for k in c.head.head.children))):
            出 += [語.行('角', 號(c.head), '處', 號(x), 字, '東西在哪') for x in 裡 if not 是時間(x) and 號(x) != 問的單位(文) and (not (字 == 'at' and x.i + 1 < len(文) and ('每一個' in 字的用處(文[x.i + 1].text))))]
    return 出
_連 = {'after': '晚於', 'upon': '晚於', 'before': '早於', 'if': '若', 'unless': '若不', 'because': '因為', 'since': '因為或晚於', 'while': '同時', 'when': '當時', 'until': '直到'}

def 怎麼連(句, 文, 行們):
    出, 有 = ([], {號(t) for t in 動們(文, 行們)})
    出 += [語.行('連', 號(v), '形容', 號(實(v.head)), '', '怎麼連') for v in 動們(文, 行們) if v.dep_ in ('relcl', 'acl')]
    for v in 動們(文, 行們):
        for 字, 上 in [(c, v.head) for c in _子(v, 'mark', 'advmod') if v.dep_ == 'advcl'] + ([(v.head, v.head.head)] if v.dep_ == 'pcomp' else []):
            if (連 := _連.get(字.text.lower())):
                while 號(上) not in 有 and 上.head != 上:
                    上 = 上.head
                if 號(上) in 有:
                    出.append(語.行('連', 號(上), '早於', 號(v), 字.text.lower(), '怎麼連') if 連 == '早於' else 語.行('連', 號(v), '早於', 號(上), 字.text.lower(), '怎麼連') if 連 == '晚於' else 語.行('連', 號(v), 連, 號(上), 字.text.lower(), '怎麼連'))
    return 出

def 並列的(句, 文, 行們):
    出 = []
    for t in 文:
        if t.dep_ != 'cc' or t.text.lower() not in ('and', 'or'):
            continue
        們 = 並列(t.head) if t.head.dep_ != 'conj' else 並列(next((a for a in t.ancestors if a.dep_ != 'conj')))
        高 = next((x for x in reversed(文[:t.i]) if x.pos_ in ('ADJ', 'ADV') and any((c.dep_ == 'npadvmod' for c in x.children))), None) if len(們) < 2 and (t.head.pos_ in ('ADJ', 'ADV') or t.head.lemma_ == 'be') else None
        if 高 is not None:
            高們 = [[c for c in x.children if c.dep_ == 'npadvmod' and any((k.dep_ == 'nummod' for k in c.children))] for x in 文 if x.text == 高.text]
            們 = [x[0] for x in 高們] if len(高們) > 1 and all((len(x) == 1 for x in 高們)) else 們
        if len(們) < 2:
            continue
        動 = all((x.pos_ in ('VERB', 'AUX') for x in 們))
        種 = '句子' if 動 and any((_子(x, 'nsubj', 'nsubjpass') for x in 們[1:])) else '動作' if 動 else '樣子' if all((x.pos_ in ('ADJ', 'ADV') for x in 們)) else '東西'
        出.append(語.行('並列', '、'.join(dict.fromkeys((號(實(x)) for x in 們))), 種, t.text.lower(), t.idx, '並列的'))
    return list(dict.fromkeys(出))

def _附著(文, 行們, 漏: set) -> list:
    有數 = {d['跟'] for d in 語.取欄(行們, '數') if d['原字'].lower() not in ('a', 'an')}
    出 = []
    for t in 文:
        if t.dep_ != 'pobj' or 號(t) not in 漏 or 號(t) in 有數 or 是人(t) or 是時間(t) or 是錢(t) or (t.head.text.lower() not in 表()['附著的介詞']) or 反的(t.head) or (t.head.i and t.head.nbor(-1).text.lower() in ('instead', 'not')):
            continue
        頭 = t.head.head
        if any((x.pos_ == 'NUM' or x.like_num or 倍的字(x) for x in t.subtree)):
            continue
        if 頭 == t.head or 號(頭) in 漏 or any((a.dep_ in ('advcl', 'ccomp') and any((m.text.lower() in ('than', 'as') for m in a.children)) for a in (頭, *頭.ancestors))):
            continue
        出.append(語.行('附', 號(頭), t.head.text.lower(), 號(t), '沒讀到'))
    return 出

def 幾次(句, 文, 行們):
    return [_角(t.head, '次', t, '', '幾次') for t in 文 if 是次數(t)]

def _默默漏掉(文, 行們) -> list:
    有字 = {(int(d['位']), int(d['位']) + len(d.get('原字') or d.get('修') or '')) for 種 in ('並列', '用處', '數', '旁', '問', '修', *(('串',) if '串' in 語.格式()['行頭'] else ())) for d in 語.取欄(行們, 種) if d['位'] != ''}
    依據 = {w for 種 in ('角', '附') for d in 語.取欄(行們, 種) for w in (d.get('依據') or d.get('介') or '').lower().split()} | {d['原字'] for d in 語.取欄(行們, '連')}
    情形 = {d['號']: d['情形'] for d in 語.取欄(行們, '動')}
    不帶 = bool(語.取欄(行們, '不帶'))

    def 讀了(t):
        低 = t.text.lower()
        if 低 in ('instead', 'rather') and t.i + 1 < len(文) and 代替的(文[t.i + 1]):
            return any((c.dep_ == 'pcomp' and 情形.get(號(c)) == '沒做' for c in 文[t.i + 1].children))
        if any((a <= t.idx < b for a, b in 有字)) or 低 in 依據:
            return True
        if 低 == 'plus' and t.dep_ == 'cc' and any((c.dep_ == 'conj' and c.i > t.i for c in t.head.children)):
            return True
        if 低 == 'neither' and any((情形.get(號(a)) == '沒做' for a in t.ancestors)):
            return True
        if 低 == 'not' and t.i + 1 < len(文) and (文[t.i + 1].text.lower() == 'only') and any((q == '發生' for q in 情形.values())):
            return True
        if t.dep_ == 'neg' or 低 in ('not', "n't"):
            return 不帶 or any((情形.get(號(a), '發生') != '發生' for a in (t.head, *t.head.ancestors)))
        if 低 in ('neither', 'nor', 'or', 'either', 'without') and t.dep_ not in ('nsubj', 'nsubjpass') and any((情形.get(號(a)) == '沒做' for a in (t.head, *t.head.ancestors, *t.children))):
            return True
        if any((d['怎麼跟'] == '除了' and 0 < int(d['位']) - t.idx - len(t.text) < 3 for d in 語.取欄(行們, '數'))):
            return True
        if 低 in 表()['分先後的小字'] and (t.dep_ in ('mark', 'advmod') and t.pos_ == 'SCONJ' or (t.dep_ == 'prep' and any((c.dep_ in ('pcomp', 'pobj') for c in t.children)))):
            return any((號(c) in {d['誰'] for d in 語.取欄(行們, '角')} for c in t.children if c.dep_ == 'pobj'))
        return 低 not in 表()['會翻意思的小字']
    return [號(t) for t in 文 if t.pos_ not in ('PUNCT', 'SPACE') and (not 讀了(t))]

def 沒讀到(句, 文, 行們):
    有 = {d['誰'] for d in 語.取欄(行們, '角')} | {d[k] for d in 語.取欄(行們, '當') for k in ('號', '當成')}
    做 = {d['號'] for d in 語.取欄(行們, '角')}
    出 = [d['號'] for 種 in ('詞', '代') for d in 語.取欄(行們, 種) if d['號'] not in 有] + [d['號'] for d in 語.取欄(行們, '動') if d['號'] not in 做 | 有]
    蓋 = {int(d['位']) for d in 語.取欄(行們, '修')} | {t.idx for t in 文 if 號(t) in 有}
    情形 = {d['號']: d['情形'] for d in 語.取欄(行們, '動')}
    蓋 |= {t.idx for t in 文[:-1] if t.text.lower() in ('instead', 'rather') and 代替的(文[t.i + 1]) and any((c.dep_ == 'pcomp' and 情形.get(號(c)) == '沒做' for c in 文[t.i + 1].children))}
    蓋 |= {t.idx for t in 文 if t.text.lower() == 'never' and any((情形.get(號(a)) == '沒做' for a in t.ancestors))}
    各 = any((d['依據'].endswith(' each') for d in 語.取欄(行們, '角')))
    數 = [(int(d['位']) - d['值'].startswith('-'), int(d['位']) + len(d['原字'])) for d in 語.取欄(行們, '數')]
    出 += [號(t) for t in 文 if (t.pos_ in ('ADJ', 'ADV', 'NUM') or t.text.lower() in ('each', 'apiece')) and t.text.lower() not in 表()['虛字'] and (not (各 and t.text.lower() == 'each')) and (t.idx not in 蓋) and (not any((a <= t.idx < b for a, b in 數))) and (號(t) not in 出)]
    出 += [x for x in _默默漏掉(文, 行們) if x not in 出]
    用過 = [(int(d['位']), int(d['位']) + len(d['原字'])) for d in 語.取欄(行們, '用處') if d['哪種'] in ('最多', '最少', '大約') or (d['哪種'] == '只有' and any((r['角色'] == '內' and r['號'].startswith('動') for r in 語.取欄(行們, '角'))))]
    出 = [x for x in 出 if not any((號(t) == x and (any((a <= t.idx < b for a, b in 用過)) or (t.text.lower() == 'only' and t.i and (文[t.i - 1].text.lower() == 'not'))) for t in 文))]
    互 = {t.idx for t in 文[1:] if t.text.lower() == 'other' and 文[t.i - 1].text.lower() == 'each'}
    修到 = {d['位'] for d in 語.取欄(行們, '修')}
    出 = [x for x in 出 if x not in {d['號'] for d in 語.取欄(行們, '詞') if d['位'] in 修到}]
    問單 = {d['單位'] for d in 語.取欄(行們, '問')} - {''}
    算 = {d['算什麼'] for d in 語.取欄(行們, '問')}
    出 = [x for x in 出 if not any((號(t) == x and (any((k in 算 and t.text.lower() in 們 for k, 們 in 表()['算什麼的字'].items())) or (t.tag_ in ('JJS', 'RBS') and 算 & {'最大', '最小'})) for t in 文))]
    出 = [x for x in 出 if not any((號(t) == x and (t.idx in 互 or (x in 問單 and t.dep_ == 'pobj' and (t.head.text.lower() == 'in'))) for t in 文))]
    出 = [x for x in 出 if not any((號(t) == x and 那段多久(t) for t in 文))]
    附 = _附著(文, 行們, set(出))
    return [語.行('沒讀', x, '沒讀到') for x in dict.fromkeys(出) if x not in {語.取欄([y], '附')[0]['誰'] for y in 附}] + 附
