# -*- coding: utf-8 -*-
from __future__ import annotations
import 數詞 as _數詞表
import copy
import itertools
import json
import os
import re
import sys
from fractions import Fraction as F
from pathlib import Path
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import 規則語言
表檔 = HERE / '英文階梯' / '副詞情態表.jsonl'
不進帳類 = ('承諾', '計畫', '假設', '否定')
時序節點 = ('時序·立即', '時序·最終', '時序·接續')

def _開(名):
    try:
        import 引擎請求開關 as _請求
        v = _請求.取(名)
    except Exception:
        v = None
    if v is None:
        v = os.environ.get(名)
    return str(v) not in ('0', 'False', 'false')

def 開():
    return _開('事件框架')
_表快 = {}

def 表():
    try:
        mt = 表檔.stat().st_mtime
    except OSError:
        return []
    if _表快.get('mt') != mt:
        rows = []
        for l in open(表檔, encoding='utf-8'):
            if l.strip():
                try:
                    rows.append(json.loads(l))
                except Exception:
                    pass
        _表快.update(mt=mt, rows=rows)
    return _表快['rows'] + __import__('事件框架_被動否定').情態列()

def _時序列():
    out, 見 = ([], set())
    try:
        import 規則語言
        import 概念詞
        節 = 概念詞.節點們()
        for n in 時序節點:
            if n not in 節:
                continue
            for w in 規則語言.說法(n):
                if w not in 見 and re.fullmatch("[a-z' ]+", w):
                    見.add(w)
                    out.append({'詞': w, '類': n, '處理': '時序', '順序': (節[n].get('槽位對應') or {}).get('順序', '')})
    except Exception:
        pass
    return out

def _時序例外(句):
    try:
        import 規則語言
        return 規則語言.例外('時序·全', 句)
    except Exception:
        return None

def 全表(句=None):
    rows = [r for r in 表() if not r.get('整句')] + ([] if 句 and _時序例外(句) else _時序列())
    return sorted(rows, key=lambda d: -len(d['詞'].split()))

def 吸收短說明(行, 寫=True):
    m = re.match('^\\s*(?:解釋\\s*[:：])?\\s*(.+?)\\s*(?:=>|＝>|⇒)\\s*(.+?)\\s*$', str(行))
    if not m:
        return None
    左, 右 = (m.group(1).strip(), m.group(2).strip())
    類 = next((k for k in 不進帳類 if k in 右), None)
    略 = '略過' in 右
    if not 類 and (not 略):
        return None
    詞 = re.sub('\\s+X$', '', 左).strip().lower()
    if not re.fullmatch("[a-z' ]+", 詞):
        return None
    if 類 and re.fullmatch('[a-z]+(?:ed|es|s)', 詞):
        詞 += ' to'
    類名 = 類 or re.sub('[，,].*$', '', 右).strip() or '副詞'
    d = {'詞': 詞, '類': 類名, '處理': '不進帳' if 類 else '略過', '說明': f'{左} => {右}'}
    if 寫:
        if any((r['詞'] == 詞 for r in 表())):
            return dict(d, 已有=True)
        with open(表檔, 'a', encoding='utf-8') as f:
            f.write(json.dumps(d, ensure_ascii=False) + '\n')
    return d

def _整句假設(句):
    for r in 表():
        if r.get('整句') and re.match('(?i)^\\s*' + re.escape(r['詞']) + '\\b', 句) and (not r.get('需') or re.search('(?i)\\b' + re.escape(r['需']) + '\\b', 句)):
            return r['類']
    return None
_數詞 = _數詞表.整數詞(百=True, 千=False, 打=True)
_分數詞 = [('one-half', '1/2'), ('one half', '1/2'), ('a half', '1/2'), ('half', '1/2'), ('two-thirds', '2/3'), ('two thirds', '2/3'), ('one-third', '1/3'), ('one third', '1/3'), ('a third', '1/3'), ('three-quarters', '3/4'), ('three quarters', '3/4'), ('three-fourths', '3/4'), ('one-fourth', '1/4'), ('one fourth', '1/4'), ('one-quarter', '1/4'), ('one quarter', '1/4'), ('a quarter', '1/4'), ('a fourth', '1/4'), ('one-fifth', '1/5'), ('a fifth', '1/5')]
_分母數 = {'half': 2, 'halve': 2, 'third': 3, 'quarter': 4, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10}
_N = '\\d+(?:\\.\\d+)?'
_FR = '\\d+/\\d+'
_停名 = {'If', 'However', 'Instead', 'After', 'Before', 'Her', 'His', 'Their', 'Together', 'How', 'Each', 'They', 'She', 'He', 'The', 'Then', 'Later', 'What', 'When', 'A', 'An', 'In', 'On', 'At', 'Its', 'It', 'There', 'This', 'That', 'Both', 'Eventually', 'Finally', 'Next', 'Immediately', 'So', 'But', 'And', 'Mr', 'Mrs', 'Ms', 'Dr', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December', 'I', 'We', 'You', 'Altogether', 'Also', 'Meanwhile', 'Now', 'Afterwards', 'Afterward', 'Subsequently', 'Soon', 'Shortly', 'Upon', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Twelve', 'Twenty', 'Half', 'Every', 'All', 'Some', 'Only', 'Just', 'Actually', 'Still', 'Right', 'Once'}
_親屬 = '(?:brother|sister|father|mother|dad|mom|son|daughter|uncle|aunt|cousin|grandmother|grandfather|grandma|grandpa|friend|neighbor|teacher|wife|husband|boss|classmate|roommate)'
_錢詞 = {'dollar', 'dollars', 'money', 'buck', 'bucks', 'cash'}
_虛詞 = {'a', 'an', 'the', 'to', 'of', 'and', 'he', 'she', 'they', 'her', 'his', 'him', 'them', 'their', 'it', 'its', ','}
_非下位修飾 = {'more', 'other', 'extra', 'additional', 'remaining', 'total', 'same', 'fewer', 'less', 'toy', 'fake', 'paper', 'plastic', 'chocolate', 'candy'}

def _數(s):
    return F(s)

def _分詞原形(w):
    try:
        if str(HERE / '語形') not in sys.path:
            sys.path.insert(0, str(HERE / '語形'))
        import 還原 as _R
        for c in _R._候選(w):
            if c[0] == 'v' and '分詞' in c[2] and (c[1] != w):
                return c[1]
    except Exception:
        return None
    return None

def _單(w):
    w = w.strip().lower()
    if w in _錢詞:
        return '錢'
    try:
        import 詞形通用 as _G
        庫 = _G.名詞原形(w)
        if 庫:
            return 庫
    except Exception:
        pass
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if re.search('(?:x|ss|ch|sh)es$', w):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 2):
        return w[:-1]
    try:
        from nltk.corpus import wordnet as wn
        return wn.morphy(w, 'n') or w
    except Exception:
        return w

def _詞類(w):
    import 說法正規化 as 說
    d = 說._詞(w) or {}
    return {d.get('詞性')} | {x.get('詞性') for x in d.get('兩可') or ()} | ({'v'} if d.get('詞性') == '助' else set())

def _物(片):
    片 = re.sub('\\b(?:of )?(?:his|her|their|its|the)\\b', '', 片 or '').strip()
    if not 片:
        return None
    ws = 片.split()
    if any((w in _錢詞 for w in ws)):
        return '錢'
    return ' '.join(ws[:-1] + [_單(ws[-1])])

def _正規(s):
    s = s.strip().rstrip('.?!').strip()
    s = re.sub('\\$\\s?(' + _N + ')', '\\1 dollars', s)
    s = re.sub('(\\d),(\\d{3})', '\\1\\2', s)
    for a, b in _分數詞:
        s = re.sub('(?i)\\b' + a + '\\b', b, s)
    s = re.sub('(?i)\\b(one|two|three|four|five|six|seven|eight|nine)[- ](half|halve|third|quarter|fourth|fifth|sixth|seventh|eighth|ninth|tenth)s?\\b', lambda m: f'{_數詞[m.group(1).lower()]}/{_分母數[m.group(2).lower()]}', s)
    s = re.sub('(?i)\\btwice\\b', '2 times', s)
    s = re.sub('(?i)\\bthrice\\b', '3 times', s)
    s = re.sub('(?i)\\b(?:' + '|'.join(_數詞) + ')\\b', lambda m: str(_數詞[m.group(0).lower()]), s)
    s = re.sub('(?i)^(' + _合詞 + ')\\s*,?\\s+(.+)$', lambda m: m.group(2) + ' ' + m.group(1).lower(), s)
    s = re.sub('\\s*,\\s*', ' , ', s)
    s = re.sub('\\s+', ' ', s).strip()
    if s[:1].isupper():
        頭 = s.split()[0]
        if 頭 in _停名 or any((r['詞'].split()[0] == 頭.lower() for r in 全表())):
            return s[:1].lower() + s[1:]
    return s

def _加(a, b, k=1):
    c = dict(a)
    for x, v in b.items():
        c[x] = c.get(x, 0) + k * v
        if c[x] == 0:
            del c[x]
    return c

def _乘(a, k):
    return {x: v * k for x, v in a.items() if v * k != 0}

def _常(v):
    return {1: F(v)} if v else {}

def _解方程(方程們):
    代 = {}
    for e in 方程們:
        e = _代(e, 代)
        vs = [x for x in e if x != 1]
        if not vs:
            if e.get(1, 0) != 0:
                return (代, True)
            continue
        x = vs[0]
        f = _乘({y: v for y, v in e.items() if y != x}, F(-1) / e[x])
        for y in list(代):
            if x in 代[y]:
                代[y] = _加({k2: v for k2, v in 代[y].items() if k2 != x}, f, 代[y][x])
        代[x] = f
    return (代, False)

def _代(e, 代):
    out = dict(e)
    for x, f in 代.items():
        if x in out:
            out = _加({k: v for k, v in out.items() if k != x}, f, out[x])
    return out

class 世界:

    def __init__(self):
        self.人 = []
        self.群 = {}
        self.帳 = {}
        self.初 = {}
        self.群收 = {}
        self.方程 = []
        self.變數 = 0
        self.主 = None
        self.提 = []
        self.物 = None
        self.事件 = []
        self.不用 = []
        self.待買 = None
        self.留 = None
        self.容 = {}
        self.子集 = {}
        self.具名 = {}
        self.時點 = []
        self.收入 = {}
        self.價 = {}
        self.裝 = {}
        self.場所 = None
        self.率 = []

    def 登(self, 名):
        if 名 not in self.人:
            self.人.append(名)
        self.提.append(名)

    def 取(self, p, x):
        if (p, x) not in self.帳:
            self.變數 += 1
            v = {f'v{self.變數}:{p}.{x}': F(1)}
            self.帳[p, x] = v
            self.初[p, x] = v
        return self.帳[p, x]

    def 定(self, p, x, e):
        if (p, x) not in self.帳:
            self.帳[p, x] = e
            self.初[p, x] = e
        else:
            self.方程.append(_加(self.帳[p, x], e, -1))

    def 改(self, p, x, d):
        self.帳[p, x] = _加(self.取(p, x), d)

    def 群成員(self, x, 除=()):
        return [p for p in self.人 if (p, x) in self.帳 and p not in 除 and (p not in self.群)]

def _攤平(句):
    try:
        d = str(HERE / '句法讀題')
        if d not in sys.path:
            sys.path.append(d)
        import 解壓 as _解壓
        out = [a['text'] for a in _解壓.解壓(句)]
        if out:
            return out
    except Exception:
        pass
    return [p for p in re.split(',? but |, and (?=[A-Z])|; ', 句) if p.strip()]

def _事件名詞():
    import 概念詞
    return {名: '|'.join(概念詞.詞形(動)) for 名, 動 in 規則語言.值('句構·事件名詞化', '動詞').items()}

def _事件存量問():
    return re.compile('^how many (?P<物>[a-z-]+(?: [a-z-]+)?) (?:are|were|is|was) (?:in|on|inside|at) the (?P<場所>[a-z]+(?: [a-z]+)??) (?:immediately )?(?P<方向>before|after) that (?P<事件>' + '|'.join(_事件名詞()) + ')$', re.I)

def _事件存量開():
    from 引擎請求開關 import 取
    return str(取('事件框架_事件前後存量', '1')) in ('1', 'True', 'true')

def _時刻標註(句):
    from 英文讀解_六三 import _時刻式
    from 事件框架_時間帳 import 時刻值
    小時詞 = '|'.join((k for k, v in _數詞.items() if 1 <= v <= 12))
    候 = list(re.finditer('\\bat +(\\b(?:' + 小時詞 + ") o'clock|" + _時刻式.pattern + ')', 句, re.I))
    if len(候) != 1:
        return (句, None)
    m = 候[0]
    if m.start() == 0 and 句[m.end():].startswith((' ', ',')):
        核 = 句[m.end():].lstrip(' ,')
    elif m.start() and (not 句[m.end():].strip(' .')):
        核 = 句[:m.start()].rstrip()
    else:
        return (句, None)
    鐘 = m.group(1)
    裸 = re.fullmatch('(1[0-2]|[1-9]|' + 小時詞 + ") o'clock", 鐘, re.I)
    值 = 時刻值(鐘)
    if 值 is None and (not 裸):
        return (句, None)
    return (核, {'原文': 鐘, '分鐘': 值[0] if 值 else None, '規格': 值[1] if 值 else '鐘面'})

def _切句(q):
    q = re.sub('\\s+', ' ', q.strip())
    return [s for s in re.split('(?<=[.?!])\\s+(?=[A-Z$\\d])', q) if s.strip()]
_P = '(?P<{n}>@\\d+|he|she|they|him|her|them)'

def _p(n):
    return _P.format(n=n)
_有 = '(?:has|had|have|owns|owned|holds|held|is holding|was holding|possesses|possessed)'
_給 = '(?:gives?|gave|giving|given|hands?|handed|handing|pass(?:es|ed)?|passing|sends?|sent|sending|lends?|lent|lending|donates?|donated|donating)'
_收 = '(?:receives?|received|receiving|gets?|got|getting|collects?|collected|collecting|accepts?|accepted|takes?|took|taking)'
_花 = '(?:spends?|spent|spending|spend|loses?|lost|losing|uses?|used|using|pays?|paid|paying|eats?|ate|eating)'
_買 = '(?:buys?|bought|buying|purchases?|purchased|purchasing)'

def _持():
    return '(?:' + 規則語言.編譯('倒推·剩餘') + '|' + 規則語言.編譯('持有·起點') + '|' + _有[3:]

def _時點詞(節點):
    return 規則語言.編譯(節點)

def _合量詞():
    try:
        import 規則語言
        return 規則語言.編譯('均分·合量問')
    except Exception:
        return 'altogether'
_合詞 = 規則語言.編譯('均分·合計狀語')
_合 = '(?: ' + _合詞 + ')?'
_非物 = '(?!(?:of|to|from|each|than|as|left|before|after|during|until|' + _合詞 + '|' + 規則語言.編譯('比較·差') + ')\\b)'
_物P = '(?P<x>' + _非物 + '[a-z][a-z\\-]*(?: ' + _非物 + '[a-z][a-z\\-]*)?)'
_尾 = '(?: (?:on|in|at|during) (?:(?:the|a|an|his|her|their|that|this) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+|@\\d+)| (?:before|after|until) [a-z]+)?'
_用途 = '(?: (?:on|for) (?:a|an|the|some|\\d+)? ?[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?)?'
_剩 = 'the (?:rest|remainder|remaining(?: ' + _物P + ')?)'
_均 = '(?: ' + 規則語言.編譯('均分·平均副詞') + ')?'
_口名 = {1: '數量＋物', 2: '運算詞＋被綁的詞', 3: '所有格與代詞', 4: '動詞與論元', 5: '情態與屬性', 6: '修飾詞（時序／語氣，不綁詞）'}
_運快 = {}

def 運節(節點):
    import 概念詞
    n = 概念詞.節點們().get(節點) or {}
    return {'節點': 節點, '運算': 節點.split('·', 1)[-1], '綁定': n.get('綁定', ''), '帳': (n.get('槽位對應') or {}).get('帳') or (n.get('槽位對應') or {}).get('作用', '')}

def 運算詞們():
    try:
        import 概念詞
        import 規則語言
        版 = 概念詞.版()
        if _運快.get('版') != 版:
            d = {}
            for 節 in 概念詞.節點們():
                if not 節.startswith('運算·'):
                    continue
                r = 運節(節)
                for w in 規則語言.說法(節):
                    d.setdefault(w, dict(r, 形=[w]))
                for w, v in 規則語言.值(節, '分數').items():
                    d.setdefault(str(v), dict(r, 帳=f'×{v}', 形=[str(v)]))
            _運快.update(版=版, d=d)
        return _運快['d']
    except Exception:
        return {}
外界 = '外界'

def 開具名():
    return 開() and _開('具名量後備')

def _具名節():
    try:
        import 概念詞
        return 概念詞.節點們().get('具名量') or {}
    except Exception:
        return {}

def _nlp():
    d = str(HERE / '句法讀題')
    if d not in sys.path:
        sys.path.append(d)
    import 解壓 as _解壓
    return _解壓.nlp()
_虛性 = {'DET', 'PUNCT', 'CCONJ', 'SCONJ', 'PART', 'AUX', 'ADP', 'SPACE'}

def _片(tok, 略=()):
    略 = {t.i for t in 略}
    ws = [t for t in tok.subtree if t.i not in 略 and (t.pos_ not in _虛性 or (t.pos_ == 'DET' and t.lower_ not in _虛詞))]
    return ' '.join((t.text if t.pos_ == 'PROPN' else t.lemma_.lower() for t in ws))

def 命名(文, 名表=None):
    節 = _具名節()
    對 = 節.get('槽位對應') or {}
    不收 = set(節.get('不收依存') or ())
    if not 對:
        return None
    doc = _nlp()(文)
    根 = [t for t in doc if t.dep_ == 'ROOT']
    if len(根) != 1 or 根[0].pos_ != 'VERB':
        return None
    v = 根[0]
    數們 = [t for t in doc if re.fullmatch(_N, t.text)]
    if len(數們) != 1 or any((re.fullmatch(_FR, t.text) for t in doc)):
        return None
    n = 數們[0]
    if any((t.dep_ in 不收 for t in doc)) or any((t.dep_ == 'aux' and t.tag_ == 'MD' for t in doc)):
        return None
    物頭 = n.head if n.dep_ in ('nummod', 'quantmod') and n.head.pos_ in ('NOUN', 'PROPN') else None
    if 物頭 is None and n.head.i != v.i:
        return None
    槽 = {'動詞': v.lemma_.lower()}
    子們 = list(v.children)
    內介 = {}
    for c in list(子們):
        if c.dep_ in ('advmod', 'prt'):
            for p in c.children:
                if p.dep_ == 'prep':
                    子們.append(p)
                    內介.setdefault(c.i, []).append(p)
    for c in 子們:
        if c.pos_ in ('PUNCT',) or c.dep_ in ('aux', 'auxpass', 'cc', 'punct'):
            continue
        if c.i == n.i or (物頭 is not None and (c.i == 物頭.i or (物頭.i in {y.i for y in c.subtree} and c.dep_ != 'prep'))):
            continue
        名 = 對.get(c.dep_) or c.dep_
        if c.dep_ in ('prep', 'agent'):
            pobj = [x for x in c.children if x.dep_ == 'pobj']
            if not pobj:
                return None
            名 = 名.replace('{介}', c.text.lower())
            值 = _片(pobj[0])
        elif c.pos_ == 'PRON':
            值 = c.text.lower()
        else:
            值 = _片(c, [y for p in 內介.get(c.i, ()) for y in p.subtree])
        if not 值:
            continue
        if 名 in 槽:
            return None
        槽[名] = 值
    if 物頭 is not None:
        if 物頭.head.i != v.i:
            return None
        for c in 物頭.children:
            if not (c.i == n.i or c.dep_ in ('det', 'compound', 'amod', 'poss') or (c.dep_ == 'prep' and c.text.lower() == 'of')):
                return None
        前 = [t.lemma_.lower() for t in 物頭.children if t.dep_ in ('compound', 'amod') and t.i < 物頭.i]
        x = _物(' '.join(前 + [物頭.text.lower()]))
    else:
        if any((c.pos_ not in _虛性 for c in n.children)):
            return None
        x = None
    return {'動詞': 槽.pop('動詞'), '動詞字': v.text.lower(), '槽': 槽, '量': F(n.text), '物': x, '被動': any((t.dep_ == 'auxpass' for t in doc)), '字': [t.text for t in doc]}
_概念快 = {}

def _分檔動詞(lemma):
    out = []
    for f in sorted((HERE / '英文階梯' / '概念表_分').glob('*.jsonl')):
        try:
            for l in open(f, encoding='utf-8'):
                if l.strip():
                    d = json.loads(l)
                    if d.get('概念') in ('移轉', '變化') and d.get('詞') == lemma:
                        out.append(d)
        except (OSError, ValueError):
            continue
    return out

def 動詞概念(lemma):
    if lemma in _概念快:
        return _概念快[lemma]
    out = ([], '')
    try:
        import 英文讀解_六三 as L
        rows = (L.查概念(lemma, {}) or []) + _分檔動詞(lemma)
        if rows:
            out = (rows, f'概念表 {lemma}')
        else:
            from nltk.corpus import wordnet as wn
            ss = wn.synsets(lemma, 'v')[:1]
            for s in ss:
                for p in s.hypernym_paths()[:1]:
                    for h in reversed(p[:-1]):
                        for nm in h.lemma_names()[:2]:
                            r2 = L.查概念(nm.replace('_', ' '), {})
                            if r2:
                                out = (r2, f'WordNet {lemma}→{nm}')
                                break
                        if out[0]:
                            break
    except Exception:
        out = ([], '')
    _概念快[lemma] = out
    return out
_槽名 = {'n': '量', 'k': '倍或件數', 'f': '比例', 'x': '物', 'c': '容器', 'g': '收方群', 'thing': '買的東西', 'a': '主詞', 'b': '對方', 'own': '所有格（同一種物）', 'ref': '帳上狀態'}

class 讀不出(Exception):

    def __init__(self, 因, 剩=(), 候選=None):
        super().__init__(因)
        self.因 = 因
        self.剩 = list(剩)
        self.候選 = 候選

def _找表字(toks):
    占 = [False] * len(toks)
    out = []
    低 = [t.lower() for t in toks]
    for r in 全表(' '.join(toks)):
        w = r['詞'].lower().split()
        for i in range(len(toks) - len(w) + 1):
            if 低[i:i + len(w)] == w and (not any(占[i:i + len(w)])):
                for j in range(i, i + len(w)):
                    占[j] = True
                out.append((i, i + len(w), r))
    return sorted(out)

class 讀者:

    def __init__(self, q):
        self.q = q
        self.W = 世界()
        self.名表 = {}
        self._m = None
        self.吃法 = []
        句們 = _切句(q) if _事件存量開() else []
        self._存量錨 = _事件存量問().fullmatch(_正規(句們[-1])) if 句們 else None

    def 代號(self, s):
        s = re.sub('(?i)\\b(her|his|their|my) (' + _親屬 + ')\\b', lambda m: self._號(m.group(2).lower()), s)
        s = re.sub('\\b[A-Z][a-z]+\\b', lambda m: m.group(0) if m.group(0) in _停名 else self._號(m.group(0)), s)
        for p in ('^(?:a|an|the) (?P<e>[a-z]+)(?= (?P<v>[a-z]+)\\b)', '^(?:a|an|the) [a-z]+ (?P<e>[a-z]+)(?= (?P<v>[a-z]+)\\b)'):
            m = re.match(p, s)
            if m and _單(m.group('e')) == m.group('e') and (m.group('e') not in {y for _, y in self.W.帳}) and (_詞類(m.group('e')) == {'n'} or _上位(m.group('e'), 'person')) and ('v' in _詞類(m.group('v'))):
                e = m.group('e')
                合 = [n for n in self.名表 if n.islower() and n != e and n.endswith(e)]
                if s.startswith('the ') and e not in self.名表 and (len(合) == 1) and (os.environ.get('讀英文三十二合成名') != '0'):
                    e = 合[0]
                self._末物 = self._號(e)
                return self._末物 + s[m.end():]
        if re.match('^it [a-z]+\\b', s) and getattr(self, '_末物', None):
            return self._末物 + s[2:]
        return s

    def _號(self, 名):
        if 名 not in self.名表:
            self.名表[名] = f'@{len(self.名表)}'
        self.W.登(名)
        return self.名表[名]

    def 名(self, tok):
        return next((k for k, v in self.名表.items() if v == tok), tok)

    def 人(self, tok, 主=None, 角='主'):
        W = self.W
        if tok.startswith('@'):
            return self.名(tok)
        if tok in ('they', 'them'):
            return '＊群'
        if 角 == '主' and tok in ('he', 'she'):
            if not W.主:
                raise 讀不出('代名詞沒有前文主詞')
            return W.主
        候 = [名 for 名 in dict.fromkeys(reversed(W.提)) if 名 != 主 and 名 not in W.群]
        if tok in ('him', 'her') and _開('事件框架_受代性別'):
            g = {'him': 'm', 'her': 'f'}[tok]
            候 = [名 for 名 in 候 if _性別(名) in (g, None)]
            if len(候) > 1:
                raise 讀不出(f"代名詞 {tok} 有 {len(候)} 個相容人選：{'、'.join(候)}")
        if 候:
            return 候[0]
        raise 讀不出(f'代名詞 {tok} 對不到人')

    def 下位(self, p, x):
        if not x or x == '錢' or (not _開('事件框架_下位加總')):
            return []
        if any((' ' not in y and y != x and (_形容詞(y) or re.search(f'(?i)\\b\\d+ {re.escape(y)}(?= and\\b|\\s*[.,?])', self.q)) for _, y in self.W.帳)):
            return []
        return [(q, y) for q, y in self.W.帳 if (p is None or q == p) and q != 外界 and (y != x) and y.endswith(' ' + x) and (y.split()[0] not in _非下位修飾)]

    def 群(self, x, 除=()):
        m = self.W.群成員(x, 除)
        m += [q for q, _ in self.下位(None, x) if q not in m and q not in 除 and (q in self.W.人) and (q not in self.W.群)]
        if len(m) < 2:
            raise 讀不出('they／together 找不到兩個以上持有者')
        return m

    def 物(self, 片):
        x = _物(片) if 片 else None
        if x is None:
            if not self.W.物:
                raise 讀不出('物沒寫、前文也沒有')
            return self.W.物
        ws = x.split()
        已 = {y for _, y in self.W.帳}
        if len(ws) == 2 and x not in 已 and (_單(ws[0]) in 已):
            raise 讀不出(f'物名多吃一個字：{x}', [ws[1]])
        self.W.物 = x
        return x

    def _mt(self, pat, t):
        m = re.match(pat, t)
        if m:
            self._m = m
        return m

    def 句(self, s, 主繼=None, 原=None):
        原 = 原 or s
        toks = s.split()
        片們 = _找表字(toks)
        試們 = []
        最小 = None
        for k in range(len(片們) + 1):
            if 最小 is not None and k > 最小 + 1:
                break
            for 拿 in itertools.combinations(range(len(片們)), k):
                拿片 = [片們[i] for i in 拿]
                去 = {j for a, b, _ in 拿片 for j in range(a, b)}
                留 = [(i, t) for i, t in enumerate(toks) if i not in 去 and t != ',']
                前 = [(None, 主繼)] if 主繼 and (not (留 and re.fullmatch('@\\d+|he|she|they', 留[0][1]))) else []
                留 = 前 + 留
                屬 = [r['類'] for _, _, r in 拿片 if r.get('處理') == '不進帳']
                t = ' '.join((x for _, x in 留))
                t = re.sub('^(@\\d+|he|she|they) to ', '\\1 ', t)
                W0 = copy.deepcopy(self.W)
                self._m = None
                try:
                    ev = self.事件(t, 不進帳=bool(屬))
                except 讀不出:
                    self.W = W0
                    continue
                試們.append({'拿': 拿片, '留': 留, '屬': 屬, 'ev': ev, 'W': self.W, 'm': self._m, 't': t})
                self.W = W0
                最小 = k if 最小 is None else 最小
        if not 試們:
            屬 = [r['類'] for _, _, r in 片們 if r.get('處理') == '不進帳']
            if 屬:
                self.W.不用 += re.findall(_N, s)
                self.W.事件.append({'句': 原, '屬性': 屬[0], '事件': None, '進帳': False})
                self.吃法.append({'句': 原, '口': [{'口': 5, '層': _口名[5], '字': r['詞'], '槽': r['類']} for _, _, r in 片們]})
                return
            if 開具名() and self._具名(toks, 片們, 原, 主繼):
                return
            去 = {j for a, b, _ in 片們 for j in range(a, b)}
            剩 = [t for i, t in enumerate(toks) if i not in 去 and t.lower() not in _虛詞 and (not re.fullmatch('@\\d+|[\\d./]+', t))]
            raise 讀不出(f'解析能力不足：{原}', 剩)
        首 = [x for x in 試們 if len(x['拿']) == len(試們[0]['拿'])]
        簽 = {json.dumps(x['ev'], ensure_ascii=False, sort_keys=True, default=str) + '|' + '/'.join(x['屬']) for x in 試們}
        if len(簽) > 1:
            raise 讀不出(f'歧義：同一個字有兩條規則要（{原}）', 候選=sorted(簽))
        選 = 首[0]
        前帳 = dict(self.W.帳)
        self.W = 選['W']
        if 選['ev'] is not None and (not 選['屬']) and (選['ev'].get('型') not in ('HAVE', 'COMPARE', 'SUM', 'SUBSET')):
            self.W.時點.append({'句': 原, '前': 前帳, '後': dict(self.W.帳), **({'事件': 選['ev']} if self._存量錨 else {})})
        口 = self._記口(選, toks)
        if 選['ev'] is not None:
            順 = [r for _, _, r in 選['拿'] if r.get('處理') == '時序']
            if 順:
                選['ev']['順序'] = 順[0].get('順序') or '前一事件之後'
        self.W.事件.append({'句': 原, '屬性': 選['屬'][0] if 選['屬'] else '實際', '事件': 選['ev'], '進帳': not 選['屬']})
        self.吃法.append({'句': 原, '口': 口})

    def _記口(self, 選, toks):
        m, 留, t = (選['m'], 選['留'], 選['t'])
        起 = []
        p = 0
        for _, w in 留:
            起.append((p, p + len(w)))
            p += len(w) + 1
        if 留 and t != ' '.join((w for _, w in 留)):
            留 = [(i, w) for i, w in 留 if not (w == 'to' and 留.index((i, w)) == 1)]
            起, p = ([], 0)
            for _, w in 留:
                起.append((p, p + len(w)))
                p += len(w) + 1
        口們 = []
        用 = set()

        def 字們(a, b):
            return [k for k, (s0, e0) in enumerate(起) if s0 >= a and e0 <= b]

        def 收(層, ks, 槽):
            ks = [k for k in ks if k not in 用]
            if not ks:
                return
            for k in ks:
                用.add(k)
            口們.append({'口': 層, '層': _口名[層], '字': ' '.join((留[k][1] for k in ks)), '槽': 槽, '位': [留[k][0] for k in ks]})

        def 運收(op字ks, 綁ks, 運, 綁述):
            新 = [k for k in op字ks + 綁ks if k not in 用]
            for k in 新:
                用.add(k)
            口們.append({'口': 2, '層': _口名[2], '字': ' '.join((留[k][1] for k in op字ks)), '槽': f"{運['運算']}（{運['帳']}）", '綁': ' '.join((留[k][1] for k in 綁ks)), '綁定': 綁述, '位': [留[k][0] for k in 新]})
        if m is not None:
            gd = m.groupdict()
            for g in ('n', 'k'):
                if gd.get(g) is not None:
                    ks = 字們(*m.span(g))
                    for xg in ('x', 'c', 'thing', 'g'):
                        if gd.get(xg) is not None and m.start(xg) <= m.end(g) + 1 + 12 and (m.start(xg) > m.end(g)):
                            ks += 字們(*m.span(xg))
                            break
                    收(1, ks, _槽名[g])
            運表 = 運算詞們()
            if gd.get('f') is not None:
                後 = [m.end(x) for x in ('x', 'ref', 'own') if gd.get(x) is not None and m.start(x) > m.start('f')]
                綁 = 字們(m.end('f') + 1, max(後)) if 後 else []
                if re.match(' as (?:much|many)', t[m.end('f'):]):
                    綁 = 字們(m.end('f') + 1, m.start('b') - 1)
                運收(字們(*m.span('f')), 綁, 運表.get(gd['f']) or dict(運節('運算·比例'), 帳=f"×{gd['f']}"), '右名詞片語')
            if gd.get('k') is not None and re.match(' times', t[m.end('k'):]):
                ks = [k for k in range(len(留)) if 留[k][1] == 'times' and 起[k][0] > m.end('k')][:1]
                運收(ks, 字們(起[ks[0]][1] + 1, m.start('b') - 1) if ks and gd.get('b') else [], 運節('運算·倍'), '左數字＋右比較')
            if gd.get('each') is not None:
                運收(字們(*m.span('each')), 字們(*m.span('n')), 運節('運算·每'), '左數量（數量後置）')
            if gd.get('d') is not None:
                運收(字們(*m.span('d')), [], 運節('運算·差'), '左數字＋右比較')
            if re.match('^\\S+ and ', t) and gd.get('b') is not None and (m.start('b') < 20):
                ks = [k for k in range(len(留)) if 留[k][1] == 'and'][:1]
                運收(ks, 字們(*m.span('a')) + 字們(*m.span('b')), 運節('運算·並列'), '兩側名詞片語')
            for k in range(len(留)):
                if 留[k][1] == 'each' and k not in 用:
                    運收([k], [k - 1] if k else [], 運節('運算·每'), '左群體')
            for g in ('x', 'c', 'thing', 'g'):
                if gd.get(g) is not None:
                    收(1, 字們(*m.span(g)), _槽名[g])
            for g in ('own', 'ref', 'a', 'b'):
                if gd.get(g) is not None and (g in ('own', 'ref') or not gd[g].startswith('@')):
                    收(3, 字們(*m.span(g)), _槽名[g])
            for g in ('a', 'b'):
                if gd.get(g) is not None:
                    收(4, 字們(*m.span(g)), _槽名[g] + '：' + self.名(gd[g]))
            收(4, [k for k in 字們(0, m.end()) if k not in 用], '動詞與介詞（' + str((選['ev'] or {}).get('型')) + '）')
        運表 = 運算詞們()
        for a, b, r in 選['拿']:
            字 = toks[a:b]
            op = next((運表[w] for w in 運表 for 形 in 運表[w]['形'] if ' '.join(字).lower() == 形 or 形 in [x.lower() for x in 字]), None)
            if op is not None:
                右 = [k for k in range(len(留)) if 留[k][0] is not None and 留[k][0] >= b][:1]
                口們.append({'口': 2, '層': _口名[2], '字': ' '.join(字), '槽': f"{op['運算']}（{op['帳']}）", '綁': ' '.join((留[k][1] for k in 右)), '綁定': op['綁定'], '位': list(range(a, b))})
                continue
            層 = 5 if r.get('處理') == '不進帳' else 6
            口們.append({'口': 層, '層': _口名[層], '字': ' '.join(字), '槽': r['類'], '位': list(range(a, b))})
        位 = [i for c in 口們 for i in c['位'] if i is not None]
        if len(位) != len(set(位)):
            raise 讀不出('同一個字被兩口吃（程式錯）')
        剩 = [k for k in range(len(留)) if k not in 用 and 留[k][0] is not None]
        if 剩:
            raise 讀不出('解析能力不足：骨架沒吃完', [留[k][1] for k in 剩])
        return sorted(口們, key=lambda c: c['口'])

    @staticmethod
    def _找並列場所存量(s):
        存 = 規則語言.編譯('起點·場所存量動詞')
        場 = '(?:in|on|at|inside) (?:a|an|the) '
        名 = '[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?'
        m = re.fullmatch('^(?:@\\d+|(?:a|an|the) ' + 名 + ') (?:' + 存 + ') (?P<n>' + _N + ') ' + _物P + ' ' + 場 + '(?P<c>' + 名 + ') and (?P<k>' + _N + ')(?: (?P<x2>' + 名 + '))? ' + 場 + '(?P<dst>' + 名 + ')$', s)
        return m if m and m['c'] != m['dst'] else None

    def _並列場所存量(self, s, 不進帳):
        m = self._找並列場所存量(s)
        if m is None:
            return None
        self._m = m
        x = self.物(m['x'])
        y = self.物(m['x2']) if m['x2'] else x
        格 = [(m['c'], x, m['n']), (m['dst'], y, m['k'])]
        if not 不進帳:
            for 場所, 物, 量 in 格:
                self.W.定(場所, 物, _常(_數(量)))
        return {'型': 'HAVE', '存量': 格, '升級': '場所存量'}

    def _場所雙端移轉(self, s, 不進帳):
        from 英文讀解_句面還原 import _移動
        名 = '[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?'
        m = self._mt('^(?P<actor>@\\d+|(?:a|an|the) ' + 名 + ') (?:' + _移動 + ') (?P<n>' + _N + ') ' + _物P + ' from the (?P<c>' + 名 + ') (?:to|into|onto) the (?P<dst>' + 名 + ')$', s)
        if not m or m['c'] == m['dst'] or _數(m['n']) <= 0:
            return None
        x = _物(m['x'])
        W = self.W
        物們 = {物 for 場所, 物 in W.帳 if 場所 == m['c']}
        候 = [物 for 物 in 物們 if 物 == x or 物.split()[-1] == x]
        if len(候) != 1 or (m['dst'], 候[0]) not in W.帳:
            return None
        物 = 候[0]
        n = _數(m['n'])
        if not 不進帳:
            W.改(m['c'], 物, _常(-n))
            W.改(m['dst'], 物, _常(n))
            W.物 = 物
        施 = self.名(m['actor']) if m['actor'].startswith('@') else m['actor']
        return {'型': 'TRANSFER', '源': m['c'], '目': m['dst'], '物': 物, '量': str(n), '施': 施}

    def _找場所帳(self, 場所, 物=None, 帳=None):
        帳 = self.W.帳 if 帳 is None else 帳
        正 = [k for k in 帳 if k[0] == 場所 and (物 is None or k[1] == 物)]
        合 = 正 or [k for k in 帳 if k[0].endswith(' ' + 場所) and (物 is None or k[1] == 物)]
        if len(合) != 1:
            raise 讀不出('時點存量：場所或物不唯一')
        return 合[0]

    def 事件(self, s, 不進帳=False):
        W = self.W
        if _開('事件框架_場所雙端移轉'):
            ev = self._並列場所存量(s, 不進帳)
            if ev is not None:
                return ev
            ev = self._場所雙端移轉(s, 不進帳)
            if ev is not None:
                return ev
        P1, P2 = (_p('a'), _p('b'))
        m = re.match('^' + P1 + ' (?P<rest>.+)$', s)
        if not m:
            m2 = self._mt('^each (?P<c>[a-z]+) (?:' + 規則語言.編譯('量·每件含量動詞') + ') (?P<n>' + _N + ') ' + _物P + '$', s)
            if m2:
                return self._每容器(m2, 不進帳)
            m3 = self._mt('^the (?P<x>[a-z]+) (?:costs?|cost) (?P<n>' + _N + ') dollars?(?P<each> each| apiece)?$', s)
            if m3 and W.待買 and (_單(m3.group('x')) == W.待買[2]):
                p, k, x = W.待買
                價 = _數(m3.group('n')) * (k if m3.group('each') else 1)
                if not 不進帳:
                    W.改(p, '錢', _常(-價))
                W.待買 = None
                return {'型': 'SPEND', '人': p, '物': '錢', '量': str(價)}
            m16 = self._mt('^(?P<n>' + _N + ') ' + _物P + ' (?:is|are|was|were) left$', s)
            if m16:
                p, y = self._持有者(_物(m16.group('x')))
                if not 不進帳:
                    W.定(p, y, _常(_數(m16.group('n'))))
                return {'型': 'HAVE', '人': p, '物': y, '量': m16.group('n'), '升級': '剩餘'}
            m5 = self._mt('^(?:(?P<f>' + _FR + ') of the (?:remaining )?|(?P<n>' + _N + ') )' + _物P + ' (?:is|are|was|were) (?P<v>[a-z]+)(?: (?:from|to|into|out of) (?:the|(?P<each>each)) (?P<c>[a-z]+))?' + _尾 + '$', s)
            if m5 and _分詞原形(m5.group('v')):
                return self._被動量(m5, 不進帳)
            m7 = self._mt('^there (?:are|is|were|was) (?P<n>' + _N + ') ' + _物P + ' (?:in|on|at|inside) (?:a|an|the) (?P<c>[a-z]+(?: [a-z]+)?)$', s)
            if m7:
                x, c = (self.物(m7.group('x')), m7.group('c'))
                if not 不進帳:
                    W.定(c, x, _常(_數(m7.group('n'))))
                return {'型': 'HAVE', '人': c, '物': x, '量': m7.group('n'), '升級': '場所存量'}
            m6 = self._mt('^(?P<f>' + _FR + ') of the ' + _物P + ' (?:are|is|were|was) (?P<y>[a-z]+)(?: (?P<x2>[a-z]+))?$', s)
            if m6 and (not _分詞原形(m6.group('y'))) and (not m6.group('x2') or _單(m6.group('x2')) == _單(m6.group('x').split()[-1])):
                x = _物(m6.group('x'))
                p, y0 = self._持有者(x)
                子 = m6.group('y') + ' ' + _單(m6.group('x2')) if m6.group('x2') else _單(m6.group('y'))
                if (p, 子) in W.帳:
                    raise 讀不出(f'子集 {子} 已有帳')
                if not 不進帳:
                    W.定(p, 子, _乘(W.取(p, y0), _數(m6.group('f'))))
                    W.子集.setdefault((p, y0), []).append(子)
                return {'型': 'SUBSET', '人': p, '物': y0, '子集': 子, '比': m6.group('f'), '升級': '集合·部分'}
            m8 = self._mt('^(?P<n>' + _N + ') (?P<g>[a-z]+)' + _均 + ' (?:' + _收 + '|' + 規則語言.編譯('均分·平分動詞') + ') ' + _剩 + _均 + '$', s)
            if m8:
                return self._平分(None, m8, 不進帳)
            m12 = self._mt('^(?P<n>' + _N + ') (?P<x>[a-z]+)(?: of [a-z]+)? (?P<v>[a-z]+)(?: (?P<prt>in|out|away|back|up))?(?: (?:to|into|from|of|out of) the (?P<c>[a-z]+))?$', s)
            if m12 and self._向(m12.group('v'), m12.group('prt'))[0]:
                號 = self._向(m12.group('v'), m12.group('prt'))[0]
                x = self.物(m12.group('x'))
                c = _單(m12.group('c')) if m12.group('c') else W.場所
                if c is None:
                    c = self._持有者(x)[0]
                if not 不進帳:
                    if (c, x) not in W.帳 and c == W.場所:
                        W.定(c, x, {})
                    W.改(c, x, _常(_數(m12.group('n')) * 號))
                return {'型': 'TRANSFER', '源': 外界 if 號 > 0 else c, '目': c if 號 > 0 else 外界, '物': x, '量': m12.group('n'), '升級': '不及物進出'}
            m13 = self._mt('^(?:every|each) (?P<u>[a-z]+) (?:, )?(?P<n>' + _N + ') (?P<x>[a-z]+)(?: of [a-z]+)? (?P<v>[a-z]+)(?: (?P<prt>out|in))? (?:of|into|from) the (?P<c>[a-z]+)$', s)
            if m13 and self._向(m13.group('v'), m13.group('prt'))[0]:
                c, x = (_單(m13.group('c')), self.物(m13.group('x')))
                W.率.append((c, x, self._向(m13.group('v'), m13.group('prt'))[0] * _數(m13.group('n')), _單(m13.group('u'))))
                return {'型': 'RATE', '人': c, '物': x, '量': m13.group('n'), '每': m13.group('u')}
            if _開('事件框架_分組受領'):
                分組 = self._mt('^the (?P<x>[a-z]+) (?:are|were) (?:' + 規則語言.編譯('均分·平分動詞') + ')' + _均 + ' into (?P<n>' + _N + ') (?P<g>[a-z]+)' + '(?: of (?P<每組>' + _N + ') (?P<組員>[a-z]+) each)?$', s)
                if 分組:
                    人類, 組類 = (_單(分組['x']), _單(分組['g']))
                    組數 = _數(分組['n'])
                    每組 = _數(分組['每組']) if 分組['每組'] else None
                    if 人類 != 組類 and 組類 not in W.群 and (組數 > 0) and (組數.denominator == 1) and (not any((y in (人類, 組類) for _, y in W.帳))) and (每組 is None or (每組 > 0 and 每組.denominator == 1 and (_單(分組['組員']) == 人類))):
                        if not 不進帳:
                            W.群[組類] = 組數
                            if 每組 is not None:
                                W.群收[組類, 人類] = _常(每組)
                        return {'型': 'PARTITION', '物': 人類, '群': 組類, '組數': str(組數), '每組': str(每組) if 每組 is not None else None}
            m14 = self._mt('^the (?P<x>[a-z]+) (?:are|were|is|was) (?:' + 規則語言.編譯('均分·平分動詞') + ')' + _均 + ' into (?P<n>' + _N + ') (?P<g>[a-z]+)$', s)
            if m14:
                return self._平分(None, m14, 不進帳)
            m15 = self._mt('^(?P<n>' + _N + ') (?P<x>[a-z]+) (?:are|is|were|was) (?P<y>[a-z]+ing(?: [a-z]+){0,2})$', s)
            if m15:
                x = self.物(m15.group('x'))
                p, y0 = self._持有者(x)
                子 = f"{y0}：{m15.group('y')}"
                if not 不進帳:
                    W.定(p, 子, _常(_數(m15.group('n'))))
                    W.子集.setdefault((p, y0), []).append(子)
                return {'型': 'SUBSET', '人': p, '物': y0, '子集': 子, '量': m15.group('n')}
            m11 = self._mt('^(?P<n>' + _N + ') of (?:them|the (?P<x>[a-z]+)) (?:are|were|is|was) free$', s)
            if m11:
                x = _物(m11.group('x')) if m11.group('x') else W.物
                if x in W.價:
                    p, 單, 件 = W.價[x]
                    if _數(m11.group('n')) > 件:
                        raise 讀不出('免費的件數比買的多')
                    if not 不進帳:
                        W.改(p, '錢', _常(_數(m11.group('n')) * 單))
                    return {'型': 'REFUND', '人': p, '物': '錢', '量': str(_數(m11.group('n')) * 單)}
                W.不用.append(m11.group('n'))
                return {'型': 'FREE', '物': x, '量': m11.group('n'), '升級': '不改件數'}
            m9 = self._mt('^there (?:are|is|were|was) (?P<n>' + _N + ') (?:(?P<c>[a-z]+) of )?' + _物P + '$', s)
            if m9:
                x = _單(m9.group('c')) if m9.group('c') else self.物(m9.group('x'))
                if not 不進帳:
                    if m9.group('c'):
                        W.容[x] = _物(m9.group('x'))
                    W.定('場', x, _常(_數(m9.group('n'))))
                return {'型': 'HAVE', '人': '場', '物': x, '量': m9.group('n'), '升級': '無主場景'}
            raise 讀不出('句首不是人', s.split())
        a = m.group('a')
        sp = self.人(a, 角='主')
        前主 = W.主
        if sp != '＊群':
            W.主 = sp
        t = s
        mm = self._mt('^' + P1 + ' and ' + P2 + ' (?:have|had|own|owned)(?: a total of)? (?P<n>' + _N + ') ' + _物P + _合 + '$', t)
        if mm:
            x = self.物(mm.group('x'))
            pa, pb = (self.人(mm.group('a')), self.人(mm.group('b'), 主=sp, 角='受'))
            if not 不進帳:
                W.方程.append(_加(_加(W.取(pa, x), W.取(pb, x)), _常(-_數(mm.group('n')))))
            return {'型': 'SUM', '人': [pa, pb], '物': x, '量': mm.group('n')}
        if sp == '＊群':
            mm = self._mt('^' + P1 + ' (?:each )?' + _花 + ' (?P<f>' + _FR + ') of (?P<ref>(?:their|the) (?:remaining )?)' + _物P + '$', t)
            if mm:
                x = self.物(mm.group('x'))
                for p in self.群(x):
                    if not 不進帳:
                        W.改(p, x, _乘(W.取(p, x), -_數(mm.group('f'))))
                return {'型': 'SPEND', '人': '群', '物': x, '比': mm.group('f')}
            mm = self._mt('^' + P1 + ' (?:all )?' + _持() + '(?: a total of)? (?P<n>' + _N + ') ' + _物P + _合 + '$', t)
            if mm:
                x = self.物(mm.group('x'))
                群 = self.群(x)
                if not 不進帳:
                    合 = {}
                    for p in 群:
                        合 = _加(合, W.取(p, x))
                    W.方程.append(_加(合, _常(-_數(mm.group('n')))))
                return {'型': 'SUM', '人': 群, '物': x, '量': mm.group('n')}
            raise 讀不出('they 句沒對上', s.split()[1:])
        mm = self._mt('^' + P1 + ' ' + _持() + ' (?:(?P<k>' + _N + ') [a-z]+ of )?(?P<n>' + _N + ') ' + _物P + '(?: left| (?P<始>' + 規則語言.編譯('起點') + '))?$', t)
        if mm:
            x = self.物(mm.group('x'))
            n = _數(mm.group('n')) * (_數(mm.group('k')) if mm.group('k') else 1)
            if not 不進帳 and mm.group('始') and ((sp, x) in W.初):
                W.方程.append(_加(W.初[sp, x], _常(-n)))
            elif not 不進帳:
                W.定(sp, x, _常(n))
            return {'型': 'HAVE', '人': sp, '物': x, '量': str(n)}
        mm = self._mt('^' + P1 + ' ' + _持() + ' (?P<n>' + _N + ') (?P<c>[a-z]+) of ' + _物P + '$', t)
        if mm:
            c = _單(mm.group('c'))
            if not 不進帳:
                W.容[c] = _物(mm.group('x'))
                W.定(sp, c, _常(_數(mm.group('n'))))
            return {'型': 'HAVE', '人': sp, '物': c, '量': mm.group('n'), '裝': W.容.get(c)}
        mm = self._mt('^' + P1 + ' ' + _持() + ' (?:(?P<k>' + _N + ') times|(?P<f>' + _FR + ')) as (?:much|many) (?:' + _物P + ' )?as ' + '(?:' + P2 + '(?: does| did| has| had| do)?|(?P<y>[a-z]+))$', t)
        if mm and mm.group('y') and (not (mm.group('x') and (sp, _單(mm.group('y'))) in W.帳)):
            mm = None
        if mm:
            k = _數(mm.group('k') or mm.group('f'))
            q = self.人(mm.group('b'), 主=sp, 角='受') if mm.group('b') else sp
            y = _單(mm.group('y')) if mm.group('y') else None
            x = _物(mm.group('x')) if y else self.物(mm.group('x'))
            if not 不進帳:
                W.定(sp, x, _乘(W.取(q, y or x), k))
            return {'型': 'COMPARE', '人': sp, '對': q, '物': x, '倍': str(k), **({'比': y} if y else {})}
        mm = self._mt('^' + P1 + ' ' + _持() + ' (?P<n>' + _N + ') (?P<d>' + 規則語言.編譯('比較·差') + ')(?: ' + _物P + ')?(?: than ' + P2 + '(?: does| did| has| had| do)?)?$', t)
        if mm and (not mm.group('b')) and (not 前主 or 前主 == sp):
            mm = None
        if mm:
            q = self.人(mm.group('b'), 主=sp, 角='受') if mm.group('b') else 前主
            x = self.物(mm.group('x'))
            d = _數(mm.group('n')) * int(規則語言.值('運算·差', '正負').get(mm.group('d'), 1))
            if not 不進帳:
                W.定(sp, x, _加(W.取(q, x), _常(d)))
            return {'型': 'COMPARE', '人': sp, '對': q, '物': x, '差': str(d)}
        mm = self._mt('^' + P1 + ' ' + _給 + ' ' + P2 + ' (?P<n>' + _N + ')(?: ' + _物P + '|(?P<own> of (?:hers|his|theirs|them)))?(?P<each> each)?$', t) or self._mt('^' + P1 + ' ' + _給 + ' (?P<n>' + _N + ')(?: ' + _物P + '|(?P<own> of (?:hers|his|theirs|them)))? to ' + P2 + '(?P<each> each)?$', t)
        if mm:
            x = self.物(mm.group('x'))
            n = _數(mm.group('n'))
            tb = mm.group('b')
            群 = tb in ('them', 'they')
            if 群:
                目 = self.群(x, 除=(sp,))
            else:
                目 = [self.人(tb, 主=sp, 角='受')]
                if mm.group('each'):
                    raise 讀不出('each 給單人')
            if not 不進帳:
                for p in 目:
                    W.改(p, x, _常(n))
                W.改(sp, x, _常(-n * len(目)))
            return {'型': 'TRANSFER', '源': sp, '目': 目 if 群 else 目[0], '物': x, '量': str(n)}
        if self._存量錨:
            動式 = _事件名詞()[self._存量錨.group('事件').lower()]
            mm = self._mt('^' + P1 + ' (?P<v>' + 動式 + ') (?P<n>' + _N + ')(?: ' + _物P + ')? from the (?P<c>[a-z]+(?: [a-z]+)?)$', t)
            if mm:
                q, x = self._找場所帳(mm.group('c'), _物(mm.group('x')) if mm.group('x') else None)
                n = _數(mm.group('n'))
                if sp == q:
                    raise 讀不出('時點存量：收取者不能是同一來源')
                if not 不進帳:
                    W.改(sp, x, _常(n))
                    W.改(q, x, _常(-n))
                return {'型': 'TRANSFER', '源': q, '目': sp, '物': x, '量': str(n), '動詞': mm.group('v')}
        mm = self._mt('^' + P1 + ' ' + _收 + ' (?P<n>' + _N + ')(?: ' + _物P + ')? from ' + P2 + '$', t)
        if mm:
            x = self.物(mm.group('x'))
            q = self.人(mm.group('b'), 主=sp, 角='受')
            n = _數(mm.group('n'))
            if not 不進帳:
                W.改(sp, x, _常(n))
                W.改(q, x, _常(-n))
            return {'型': 'TRANSFER', '源': q, '目': sp, '物': x, '量': str(n)}
        mm = self._mt('^' + P1 + ' ' + _收 + ' (?P<n>' + _N + ')(?: more)?(?: (?P<c>[a-z]+) of)?(?: ' + _物P + ')?' + _尾 + '$', t)
        if mm:
            return self._進(sp, mm, 不進帳)
        mm = self._mt('^' + P1 + ' (?P<v>[a-z]+) (?P<f>' + _FR + ') of (?:(?P<ref>what (?:he|she|it) (?:now )?(?:has|had|have))|(?P<own>(?:his|her|its) (?:remaining )?)' + _物P + ')' + _尾 + '$', t)
        if mm and (re.fullmatch(_花, mm.group('v')) or self._向(mm.group('v'))[0] < 0):
            x = self.物(mm.group('x'))
            if not 不進帳:
                W.改(sp, x, _乘(W.取(sp, x), -_數(mm.group('f'))))
            return {'型': 'SPEND', '人': sp, '物': x, '比': mm.group('f')}
        mm = self._mt('^' + P1 + ' ' + _花 + ' (?P<n>' + _N + ') ' + _物P + _用途 + '$', t)
        if mm and _物(mm.group('x')) == '錢':
            if not 不進帳:
                W.改(sp, '錢', _常(-_數(mm.group('n'))))
            return {'型': 'SPEND', '人': sp, '物': '錢', '量': mm.group('n')}
        mm = self._mt('^' + P1 + ' (?:' + _花 + '|' + _給 + ' away) (?P<n>' + _N + ') of (?:the|her|his|its) ' + _物P + '$', t)
        if mm and (sp, self.物(mm.group('x'))) in W.帳:
            x = self.物(mm.group('x'))
            if not 不進帳:
                W.改(sp, x, _常(-_數(mm.group('n'))))
            return {'型': 'SPEND', '人': sp, '物': x, '量': mm.group('n')}
        mm = self._mt('^' + P1 + ' ' + _買 + ' (?P<k>a|an|' + _N + ') (?P<thing>[a-z][a-z\\- ]*?) (?:for|costing|that costs?|which costs?|at) (?P<n>' + _N + ') dollars?(?P<each> each| apiece)?$', t)
        if mm:
            k = F(1) if mm.group('k') in ('a', 'an') else _數(mm.group('k'))
            if k != 1 and (not mm.group('each')):
                raise 讀不出('多件無 each：總價或單價不明')
            價 = _數(mm.group('n')) * k
            if not 不進帳:
                W.改(sp, '錢', _常(-價))
                if mm.group('each'):
                    W.價[_物(mm.group('thing'))] = (sp, _數(mm.group('n')), k)
            return {'型': 'SPEND', '人': sp, '物': '錢', '量': str(價), '買': mm.group('thing')}
        mm = self._mt('^' + P1 + ' ' + _買 + ' (?P<k>' + _N + ')(?P<more> more)? (?P<c>[a-z]+(?: [a-z]+)??)(?: of (?P<x>[a-z]+))?' + _尾 + '$', t)
        if mm and _開('事件框架買錢數') and re.fullmatch('(?i)dollars?|cents?|bucks?|euros?|pounds?', mm.group('c') or ''):
            if not mm.group('x'):
                raise 讀不出('bought N dollars 沒寫買什麼：錢的方向不明')
            k = _數(mm.group('k'))
            if not 不進帳:
                W.改(sp, '錢', _常(-k))
            return {'型': 'SPEND', '人': sp, '物': '錢', '量': str(k), '買': mm.group('x')}
        if mm:
            c = _單(mm.group('c'))
            k = _數(mm.group('k'))
            誰 = sp
            候 = [p for p, y in W.帳 if y == c and p != 外界]
            if (sp, c) not in W.帳 and mm.group('more') and (len(候) == 1):
                誰 = 候[0]
            elif len(候) == 1 and _開('事件框架_人群買') and self._人群買(sp, mm.group(0), 候[0]):
                if not 不進帳:
                    W.改(候[0], c, _常(-k))
                return {'型': 'TRANSFER', '源': 候[0], '目': 外界, '物': c, '量': str(k), '施': sp, '升級': '概念表 買·給方'}
            if not 不進帳:
                if (誰, c) not in W.帳:
                    W.帳[誰, c] = {}
                    W.初[誰, c] = {}
                W.改(誰, c, _常(k))
                self._裝換(誰, c, k)
                W.待買 = (誰, k, c)
                if mm.group('x'):
                    W.容[c] = _單(mm.group('x'))
            return {'型': 'BUY', '人': 誰, '物': c, '量': str(k)}
        mm = self._mt('^' + P1 + ' (?:kept|keeps|keep|saved|saves) (?P<f>' + _FR + ') of (?P<own>the|her|his|its) ' + _物P + '$', t)
        if mm:
            x = self.物(mm.group('x'))
            W.留 = (sp, x, _乘(W.取(sp, x), _數(mm.group('f'))))
            return {'型': 'KEEP', '人': sp, '物': x, '比': mm.group('f')}
        mm = self._mt('^' + P1 + ' (?:' + _給 + '|' + 規則語言.編譯('均分·平分動詞') + ') (?:' + _剩 + '(?: of them)?|(?P<f>' + _FR + ') of (?:her|his|their|its|the) (?:remaining )?' + _物P.replace('<x>', '<x2>') + ')' + _均 + ' (?:to|among|between|into) (?:(?:her|his|their|the) )?(?P<n>' + _N + ') (?P<g>[a-z]+)$', t)
        if mm:
            return self._平分(sp, mm, 不進帳)
        mm = self._mt('^' + P1 + ' (?:' + 規則語言.編譯('移轉·放入動詞') + ') (?P<f>' + _FR + ') of the ' + _物P + ' (?:into|in|to) (?:another|a different|a second|the other) (?P<c>[a-z]+)$', t)
        if mm:
            x = _物(mm.group('x'))
            p, y = self._持有者(x)
            量 = _乘(W.取(p, y), _數(mm.group('f')))
            if not 不進帳:
                W.改(p, y, _乘(量, -1))
            return {'型': 'TRANSFER', '源': p, '目': '另一個' + mm.group('c'), '物': y, '量': f"{mm.group('f')}×帳", '升級': '倒出'}
        mm = self._mt('^' + P1 + ' (?:is|was|are|were) (?P<n>' + _N + ') ' + _物P + ' (?:' + 規則語言.編譯('量·長度形容') + ')$', t)
        if mm:
            x = self.物(mm.group('x'))
            if not 不進帳:
                W.定(sp, x, _常(_數(mm.group('n'))))
            return {'型': 'HAVE', '人': sp, '物': x, '量': mm.group('n'), '升級': '長度'}
        mm = self._mt('^' + P1 + ' (?:is|was|are|were|gets|got) (?P<v>[a-z]+) by (?P<n>' + _N + ') ?(?:%|percent)$', t)
        if mm and self._向(mm.group('v'))[0] and (len([k for k in W.帳 if k[0] == sp]) == 1):
            k = next((k for k in W.帳 if k[0] == sp))
            if not 不進帳:
                W.帳[k] = _乘(W.帳[k], 1 + self._向(mm.group('v'))[0] * _數(mm.group('n')) / 100)
            return {'型': 'CHANGE', '人': sp, '物': k[1], '比': f"{mm.group('n')}%"}
        mm = self._mt('^' + P1 + ' (?:' + 規則語言.編譯('場所·開張') + ')(?: (?:at|in|on) (?:the|a|an) [a-z]+)?$', t)
        if mm:
            W.場所 = sp
            return {'型': 'OPEN', '人': sp}
        mm = self._mt('^' + P1 + ' (?P<v>[a-z]+) (?:all )?(?:(?P<r>the (?:rest|remainder|remaining)(?: of (?:the|her|his|its) [a-z]+| [a-z]+)?)|(?P<n>' + _N + ')(?: ' + _物P + ')?) (?:at|for) (?P<p>' + _N + ') dollars? (?:each|apiece|per [a-z]+)$', t)
        if mm and self._向(mm.group('v'))[1] == '交易' and (self._向(mm.group('v'))[0] == -1):
            return self._賣(sp, mm, 不進帳)
        mm = self._mt('^' + P1 + ' (?:' + 規則語言.編譯('移轉·放入動詞') + ') (?P<n>' + _N + ')(?: ' + _物P + ')?(?: from each of (?P<k>' + _N + ') [a-z]+)? (?:into|in|to) (?:the|a|an|his|her|their) (?P<c>[a-z]+)$', t)
        if mm:
            x = self.物(mm.group('x'))
            c, 量 = (_單(mm.group('c')), _數(mm.group('n')) * (_數(mm.group('k')) if mm.group('k') else 1))
            if not 不進帳:
                if (sp, x) in W.帳:
                    W.改(sp, x, _常(-量))
                W.改(c, x, _常(量))
            return {'型': 'TRANSFER', '源': sp if (sp, x) in W.帳 else 外界, '目': c, '物': x, '量': str(量), '升級': '放入容器'}
        mm = self._mt('^' + P1 + ' (?P<v>[a-z]+)(?: (?P<prt>aside|away|off|out|up|in|back|down))? (?:another )?(?P<n>' + _N + ')(?: more| another| of (?:the|her|his|its|their|these|those))?(?: (?P<c>[a-z]+) of)?(?: ' + _物P + ')?' + _尾 + '$', t)
        if mm:
            號, 類 = self._向(mm.group('v'), mm.group('prt'), 物=mm.groupdict().get('x') or '')
            if 號:
                return self._進(sp, mm, 不進帳, 號, 類)
        raise 讀不出('沒有事件骨架對上', s.split()[1:])

    def _向(self, v, prt=None, 物=None):
        import 說法正規化 as 說
        d = 說._詞(v) or {}
        原 = d.get('原形') if d.get('詞性') == 'v' else next((x['原形'] for x in d.get('兩可') or () if x.get('詞性') == 'v'), None)
        if not 原 and prt:
            from nltk.corpus import wordnet as wn
            原 = wn.morphy(v, 'v')
        if not 原:
            return (0, '')
        rows = (動詞概念(f'{原} {prt}')[0] if prt else []) or ([] if prt else 動詞概念(原)[0])
        if prt:
            rows = [r for r in rows if r.get('詞') == f'{原} {prt}'] or rows
        向 = set()
        for r in rows:
            s = r.get('槽位對應') or {}
            if 物 is not None and _開('事件框架錢列看受詞') and ('受詞是錢' in str(r.get('條件') or '')) and (not re.search('(?i)^(?:\\$|dollars?|cents?|money|bucks?|euros?|pounds?)$', str(物).strip())):
                continue
            if r.get('概念') == '變化' and s.get('±值'):
                向.add((-1 if '−' in s['±值'] else 1, r.get('細類', '')))
            elif r.get('概念') == '移轉' and '外界' in (s.get('給方', ''), s.get('收方', '')):
                向.add((1 if s.get('給方') == '外界' else -1, r.get('細類', '')))
        return 向.pop() if len({a for a, _ in 向}) == 1 and len(向) == 1 else (0, '')

    def _人群買(self, sp, 句, 持):
        if sp == '＊群' or any((p == sp for p, _ in self.W.帳)):
            return False
        import 句子成分
        from nltk.corpus import wordnet as wn
        低 = sp.lower()
        if 句子成分.是人名(sp, self.q) or 句子成分.是人名(持, self.q) or wn.morphy(低, 'n') in (None, 低):
            return False
        v = re.search(_買, 句)
        原 = wn.morphy(v.group(0), 'v') if v else None
        詞們 = [原] + [n for s in wn.synsets(原 or '', 'v')[:1] for n in s.lemma_names()]
        return any((r.get('概念') == '移轉' and '前文唯一持有' in str((r.get('槽位對應') or {}).get('給方', '')) for w in 詞們 if w for r in 動詞概念(w)[0]))

    def _賣(self, sp, mm, 不進帳):
        W = self.W
        x0 = mm.group('x') if mm.group('n') else re.sub('^the (?:rest|remainder|remaining)(?: of)? ?', '', mm.group('r')) or None
        x = self.物(x0)
        誰 = sp if (sp, x) in W.帳 else self._別人帳(sp, x)
        量 = W.取(誰, x) if mm.group('r') else _常(_數(mm.group('n')))
        錢 = _乘(量, _數(mm.group('p')))
        if not 不進帳:
            W.改(誰, x, _乘(量, -1))
            W.改(誰, '錢', 錢)
            W.收入 = _加(W.收入, 錢)
        return {'型': 'SELL', '人': 誰, '物': x, '量': mm.group('n') or 'the rest', '價': mm.group('p')}

    def _平分(self, sp, mm, 不進帳):
        W = self.W
        if W.留 and sp in (None, W.留[0]):
            sp, x, 留 = W.留
        else:
            x0 = mm.groupdict().get('x') or mm.groupdict().get('x2')
            if not x0 and (not W.物):
                raise 讀不出('the rest 不知道是什麼物')
            if sp and (not (x0 and (sp, _物(x0)) in W.帳)):
                self._別人帳(sp, _物(x0) if x0 else W.物)
            sp, x = (sp, self.物(x0)) if sp and x0 and ((sp, _物(x0)) in W.帳) else self._持有者(_物(x0) if x0 else W.物)
            留 = {}
            if mm.groupdict().get('f'):
                留 = _乘(W.取(sp, x), 1 - _數(mm.group('f')))
        n, g = (_數(mm.group('n')), _單(mm.group('g')))
        if not 不進帳:
            W.群[g] = n
            W.群收[g, x] = _乘(_加(W.取(sp, x), 留, -1), F(1) / n)
            W.帳[sp, x] = 留
        W.留 = None
        return {'型': 'TRANSFER', '源': sp, '目': f'{g}×{n}', '物': x, '量': f'the rest／{n}'}

    def _進(self, sp, mm, 不進帳, 號=1, 類='收'):
        W = self.W
        n = _數(mm.group('n'))
        c = mm.groupdict().get('c')
        x = _單(c) if c else self.物(mm.group('x'))
        if mm.group('a') in ('he', 'she') and len({p for p, y in W.帳 if y == x and p[:1].isupper()}) > 1:
            raise 讀不出('代名詞不明：兩個人都有這種物')
        誰 = sp
        if (sp, x) not in W.帳:
            候 = [p for p, y in W.帳 if y == x and p != 外界]
            換 = [(p, y) for p, y in W.帳 if p != 外界 and _換(x, y)]
            if 號 < 0 and 候 and sp and (sp not in 候) and _是人(sp):
                raise 讀不出(f'{sp} 沒有 {x} 的帳，不准扣別人的帳')
            拿 = re.search('\\b(?:took|takes|take|grabbed|grabs|borrowed|borrows|stole|steals|removed|removes)\\b', mm.string)
            v = 拿.group(0) if 拿 else ''
            if 號 > 0 and 候 and sp and (sp not in 候) and _是人(sp) and any((_是人(p) for p in 候)) and 拿 and (not re.search('\\b(?:from|out of|off)\\b', mm.string)):
                raise 讀不出(f"{sp} {v} {x} 沒寫從哪拿，題中 {'、'.join((p for p in 候 if _是人(p)))} 有 {x}：來源不明")
            if 號 < 0 and len(候) == 1:
                誰 = 候[0]
            elif 號 < 0 and (not 候) and (len(換) == 1):
                誰, n, x = (換[0][0], n * _換(x, 換[0][1]), 換[0][1])
            elif 號 > 0 and any((W.容.get(y) == x for p, y in W.帳 if p == sp)):
                raise 讀不出(f'{sp} 的容器裝 {x} 但沒有件數帳：收進來不是起點')
            elif 號 > 0 and (not 不進帳):
                W.定(sp, x, {})
        if not 不進帳:
            if c and mm.group('x'):
                W.容[x] = _物(mm.group('x'))
            W.改(誰, x, _常(n * 號))
            self._裝換(誰, x, n * 號)
        return {'型': 'TRANSFER', '源': 外界 if 號 > 0 else 誰, '目': 誰 if 號 > 0 else 外界, '物': x, '量': str(n), '升級': f'概念表 {類}'}

    def _裝換(self, p, c, k):
        if c in self.W.裝 and (p, self.W.裝[c][0]) in self.W.帳:
            x, n = self.W.裝[c]
            self.W.改(p, x, _常(k * n))

    def _別人帳(self, sp, x):
        p = self._持有者(x)[0]
        if _開('事件框架_持有限人') and _是人(sp) and _是人(p) and (p != sp):
            raise 讀不出(f'{sp} 沒有 {x} 的帳，不准動 {p} 的帳')
        return p

    def _持有者(self, x, c=None):
        W = self.W
        候 = [(p, y) for p, y in W.帳 if y == x and p != 外界]
        if not 候:
            候 = [(p, y) for p, y in W.帳 if p != 外界 and re.search(f'(?i)\\b{re.escape(y)}s? of {re.escape(x)}', self.q)]
        if c:
            候 = [k for k in 候 if k[0] == self.名(c) or k[0] == _單(c)] or 候
        if len(候) != 1:
            raise 讀不出(f'{x} 的持有者不唯一（{len(候)}）')
        return 候[0]

    def _被動量(self, m, 不進帳):
        W = self.W
        x = _物(m.group('x'))
        v = m.group('v')
        rows = 動詞概念(_分詞原形(v) + ' out')[0] if ' out of ' in m.group(0) else []
        rows = rows or 動詞概念(_分詞原形(v))[0]
        import 英文讀解_六三 as _六三
        方 = _六三.被動方向(rows)
        if 方 is None:
            raise 讀不出(f'被動動詞 {v} 查不到方向')
        號 = -1 if 方 == '-' else 1
        每 = m.groupdict().get('each')
        p, y = self._持有者(x, None if 每 else m.group('c'))
        if m.group('f'):
            量 = _乘(W.取(p, y), _數(m.group('f')))
        else:
            量 = _常(_數(m.group('n')))
        if 每:
            c = _單(m.group('c'))
            if (p, c) not in W.帳:
                raise 讀不出(f'each {c}：{p} 沒有 {c} 的件數帳')
            量 = _乘(W.帳[p, c], _數(m.group('n')))
        if not 不進帳:
            W.改(p, y, _乘(量, 號))
        return {'型': 'TRANSFER', '源': 外界 if 號 > 0 else p, '目': p if 號 > 0 else 外界, '物': y, '量': m.group('n') or f"{m.group('f')}×帳", '升級': '被動無主詞'}

    def _每容器(self, m2, 不進帳):
        W = self.W
        c = _單(m2.group('c'))
        x = self.物(m2.group('x'))
        n = _數(m2.group('n'))
        有 = [p for p, y in list(W.帳) if y == c]
        if not 有 and c in W.群:
            if not 不進帳:
                W.群收[c, x] = _常(n)
            return {'型': 'CONTAIN', '容器': c, '物': x, '每': str(n), '升級': '每組'}
        if not 有:
            raise 讀不出('each 容器：沒有人有這種容器')
        for p in 有:
            if not 不進帳:
                if (p, x) not in W.帳:
                    W.帳[p, x] = {}
                    W.初[p, x] = {}
                W.改(p, x, _乘(W.帳[p, c], n))
        if not 不進帳:
            W.裝[c] = (x, n)
        return {'型': 'CONTAIN', '容器': c, '物': x, '每': str(n)}

    def _解碼(self, 字們):
        解, out = ({}, [])
        for t in 字們:
            if re.fullmatch('@\\d+', t):
                nm = self.名(t)
                顯 = nm[:1].upper() + nm[1:]
                解[顯] = nm
                out.append(顯)
            else:
                out.append(t)
        return (' '.join(out), 解)

    def _實(self, 值, 解, 主=None, 角='受'):
        if 值 is None:
            return None
        if 值 in 解:
            return 解[值]
        w = 值.lower()
        if w in ('he', 'she', 'him', 'her'):
            return self.人('he' if 角 == '主' else {'he': 'him', 'she': 'her'}.get(w, w), 主=主, 角=角)
        if w in ('they', 'them', 'it', 'we', 'i', 'you', 'us', 'me'):
            return None
        return w

    def _命名句(self, 字們, 主繼=None):
        if 主繼 and (not (字們 and re.fullmatch('@\\d+|he|she', 字們[0]))):
            字們 = [主繼] + list(字們)
        文, 解 = self._解碼(字們)
        d = 命名(文, 解)
        if d is None:
            return (None, None, 解)
        槽 = dict(d['槽'])
        主 = None
        if '主' in 槽:
            主 = self._實(槽['主'], 解, 角='主')
            if 主 is None:
                return (None, None, 解)
            槽['主'] = 主
        for k in list(槽):
            if k != '主' and (槽[k] in 解 or 槽[k].lower() in ('he', 'she', 'him', 'her')):
                槽[k] = self._實(槽[k], 解, 主=主)
                if 槽[k] is None:
                    return (None, None, 解)
        return (d, 槽, 解)

    def _句內受領(self, 字們, 原):
        每 = 規則語言.編譯('運算·每')
        m = re.fullmatch('(?P<核心>.+ to (?:' + 每 + ') (?P<人>[a-z-]+)) in (?P<組數>[1-9]\\d*) (?:(?P<互斥>disjoint|nonoverlapping|non-overlapping) )?(?P<群>[a-z-]+) of (?P<每組>[1-9]\\d*) (?P<組員>[a-z-]+) each', ' '.join(字們), re.I)
        if not m:
            return (字們, None)
        人類, 組類 = (_單(m['人'].lower()), _單(m['群'].lower()))
        if 人類 != _單(m['組員'].lower()) or 人類 == 組類:
            raise 讀不出('句內分組成員與受領者不同')
        組數, 每組 = (_數(m['組數']), _數(m['每組']))
        if m['互斥']:
            來源 = [原]
        else:
            群 = self._分組受領人數(人類)
            if 群 is None or 群[0] != 組數 * 每組 or self.W.群.get(組類) != 組數 or (self.W.群收.get((組類, 人類)) != _常(每組)):
                raise 讀不出('句內分組未證受領成員互斥')
            來源 = [*群[1]['分組來源'], 原]
        return (m['核心'].split(), (人類, 組數 * 每組, {'分組來源': 來源, '組數': str(組數), '每組': str(每組)}))

    def _具名(self, toks, 片們, 原, 主繼=None):
        W = self.W
        去 = {j for a, b, r in 片們 if r.get('處理') != '不進帳' for j in range(a, b)}
        字們 = [t for i, t in enumerate(toks) if i not in 去 and t != ',']
        句內 = None
        if _開('事件框架_句內分組受領') and _開('事件框架_逐份守門') and (not 片們):
            字們, 句內 = self._句內受領(字們, 原)
        d, 槽, 解 = self._命名句(字們, 主繼)
        if d is None:
            return False
        x = d['物'] or W.物
        if not x:
            return False
        主 = 槽.get('主')
        n = d['量']
        W0 = copy.deepcopy(W)
        if str(d['槽'].get('主', '')).lower() in ('he', 'she') and len({p for p, y in W.帳 if y == x and p[:1].isupper()}) > 1:
            return False
        ev = self._升級(d, 槽, 主, x, n, 句內)
        if 句內 is not None and (ev is None or '受領人數' not in ev):
            self.W = W0
            raise 讀不出('句內分組未綁到已知來源的移轉事件')
        if ev is None and re.fullmatch(_有 + '|contains?|contained', d['動詞字']):
            self.W = W0
            return False
        鍵 = (d['動詞'], 主, x) + tuple(sorted(((k, v) for k, v in 槽.items() if k != '主')))
        if 鍵 in W.具名:
            鍵 = 鍵 + (('#', len(W.具名)),)
        W.物 = x
        if 主 in W.人:
            W.主 = 主
        名 = '具名量(' + ', '.join([f"動詞={d['動詞']}"] + [f'{k}={v}' for k, v in 槽.items()] + [f'物={x}']) + f')={n}'
        W.具名[鍵] = {'值': n, '用': False, '升級': ev is not None, '句': 原, '名': 名, '動詞字': d['動詞字'], '槽': dict(槽, 動詞=d['動詞'], 物=x)}
        if ev is None:
            ev = {'型': '具名量', '名': 名}
        else:
            ev['具名'] = 名
            if '受領人數' in ev:
                W.具名[鍵]['移轉合計'] = F(ev['量'])
        W.事件.append({'句': 原, '屬性': '實際', '事件': ev, '進帳': True})
        口 = [{'口': 1, '層': _口名[1], '字': f'{n} {x}', '槽': '量＋物'}, {'口': 4, '層': _口名[4], '字': d['動詞字'], '槽': f"動詞（{d['動詞']}；{ev.get('升級') or '具名量'}）"}]
        口 += [{'口': 4 if k in ('主', '施', '對', '受') or k.startswith('介·') else 6, '層': _口名[4 if k in ('主', '施', '對', '受') or k.startswith('介·') else 6], '字': str(v), '槽': f'具名量槽 {k}'} for k, v in 槽.items()]
        口 += [{'口': 6, '層': _口名[6], '字': r['詞'], '槽': r['類']} for a, b, r in 片們 if r.get('處理') != '不進帳']
        self.吃法.append({'句': 原, '口': sorted(口, key=lambda c: c['口'])})
        return True

    def _端(self, 槽字, 槽, 主, x, d):
        W = self.W
        if not 槽字:
            return None
        if 槽字.startswith('外界'):
            return 外界
        if 槽字.startswith('主詞'):
            if d['被動']:
                return 槽.get('施') or 外界
            return 主
        for 介 in ('from', 'to'):
            if f'{介} 的受詞' in 槽字 and 槽.get(f'介·{介}'):
                return 槽[f'介·{介}']
        if '間接受詞' in 槽字 and 槽.get('對'):
            return 槽['對']
        if '群體' in 槽字 or '原處' in 槽字:
            持 = [p for p, y in W.帳 if y == x and p != 主]
            return 持[0] if len(持) == 1 else None
        return None

    def _分組受領人數(self, 人類):
        記錄 = self.W.事件
        分組們 = [(i, r['事件']) for i, r in enumerate(記錄) if r['進帳'] and r['事件'] and (r['事件'].get('型') == 'PARTITION') and (r['事件']['物'] == 人類)]
        if len(分組們) != 1:
            return None
        i, 分組 = 分組們[0]
        組類 = 分組['群']
        組數 = self.W.群.get(組類)
        每帳 = self.W.群收.get((組類, 人類), {})
        每組 = 每帳.get(1)
        if 組數 != F(分組['組數']) or set(每帳) != {1} or 每組 <= 0 or (每組.denominator != 1):
            return None
        證據 = [i]
        if 分組['每組'] is None:
            每組句 = [j for j in range(i + 1, len(記錄)) if 記錄[j]['進帳'] and (記錄[j]['事件'] or {}).get('型') == 'CONTAIN' and (記錄[j]['事件'].get('容器') == 組類) and (記錄[j]['事件'].get('物') == 人類) and (記錄[j]['事件'].get('升級') == '每組')]
            if len(每組句) != 1 or F(記錄[每組句[0]]['事件']['每']) != 每組:
                return None
            證據.extend(每組句)
        elif F(分組['每組']) != 每組:
            return None
        for j, r in enumerate(記錄):
            if j in 證據:
                continue
            if {人類, 組類}.intersection((_單(w) for w in re.findall('[a-z][a-z-]*', r['句'].lower()))):
                return None
            if j > i and r['進帳'] and ((r['事件'] or {}).get('型') not in ('HAVE', 'CONTAIN')):
                return None
        return (組數 * 每組, {'分組來源': [記錄[j]['句'] for j in 證據], '組數': str(組數), '每組': str(每組)})

    def _逐份受領人數(self, 受領類):
        可數 = self.W.帳.get(('場', 受領類))
        if not 可數 or set(可數) != {1} or 可數[1] <= 0 or (可數[1].denominator != 1):
            return None
        來源 = []
        for 記 in self.W.事件:
            ev = 記['事件'] or {}
            if 記['進帳'] and ev.get('型') == 'HAVE' and (ev.get('人') == '場') and (ev.get('物') == 受領類) and (ev.get('升級') == '無主場景'):
                來源.append(記['句'])
            elif 受領類 in {_單(w) for w in re.findall('[a-z][a-z-]*', 記['句'].lower())}:
                return None
        if len(來源) != 1:
            return None
        return (可數[1], 來源[0])

    def _升級(self, d, 槽, 主, x, n, 句內=None):
        W = self.W
        可略 = set(_具名節().get('升級可略') or ())
        for k, v in 槽.items():
            if k not in ('主', '施', '對') and k not in 可略 and (f'{k}={v}' not in 可略):
                return None
        if re.fullmatch(_有 + '|contains?|contained', d['動詞字']):
            if d['被動'] or not 主 or set(槽) - {'主', '時'}:
                return None
            W.定(主, x, _常(n))
            return {'型': 'HAVE', '人': 主, '物': x, '量': str(n), '升級': '持有'}
        rows, 源 = 動詞概念(d['動詞'])
        if not rows:
            return None
        端們 = set()
        for r in rows:
            s = r.get('槽位對應') or {}
            if str(s.get('物', '')).startswith('錢') and x != '錢':
                return None
            if r.get('概念') == '移轉':
                端們.add((self._端(s.get('給方', ''), 槽, 主, x, d), self._端(s.get('收方', ''), 槽, 主, x, d)))
            elif r.get('概念') == '變化' and s.get('±值') and 主 and (not d['被動']):
                端們.add((主, 外界) if '−' in s['±值'] else (外界, 主))
            else:
                return None
        if len(端們) != 1:
            return None
        給, 收 = 端們.pop()
        if _開('事件框架_被動逐份來源') and _開('事件框架_逐份守門') and d['被動'] and (給 == 外界) and (not 槽.get('施')) and 收 and (收.lower().partition(' ')[0] in 規則語言.說法('運算·每')) and (set(槽) <= {'對', '介·to', '介·from'}) and all(((r.get('槽位對應') or {}).get('給方') == '主詞' for r in rows)):
            明示來源 = 槽.get('介·from')
            if 明示來源 and (明示來源, x) in W.帳:
                給 = 明示來源
        入 = 槽.get('介·into')
        if 收 == 外界 and 入 and (入 != 給) and ((入, x) in W.帳) and (os.environ.get('事件框架_流入目的', '1') != '0'):
            收 = 入
        if 給 is None or 收 is None or 給 == 收 or (not any(((p, x) in W.帳 for p in (給, 收) if p != 外界))):
            return None
        分派 = {}
        if _開('事件框架_逐份守門'):
            每, _, 受領詞 = 收.lower().partition(' ')
            if 每 in 規則語言.說法('運算·每'):
                if not re.fullmatch('[a-z][a-z-]*', 受領詞):
                    raise 讀不出('逐份移轉缺唯一受領集合')
                if 句內 is not None:
                    if 給 == 外界 or 句內[0] != _單(受領詞) or 收 not in (槽.get('介·to'), 槽.get('對')):
                        return None
                    群 = 句內[1:]
                else:
                    群 = self._逐份受領人數(_單(受領詞))
                if 群 is None and _開('事件框架_分組受領'):
                    群 = self._分組受領人數(_單(受領詞))
                if 群 is None:
                    raise 讀不出('逐份移轉缺明示的受領人數')
                人數, 人數出處 = 群
                分派 = {'每份': str(n), '受領人數': str(人數), '人數出處': 人數出處}
                n *= 人數
        if 給 != 外界:
            W.改(給, x, _常(-n))
        if 收 != 外界:
            W.改(收, x, _常(n))
        return {'型': 'TRANSFER', '源': 給, '目': 收, '物': x, '量': str(n), '升級': 源, **分派}

    def 具名問(self, 句):
        W = self.W
        s = self.代號(_正規(句))
        m = re.match('^how (?:many|much) (?P<x>[a-z][a-z\\- ]*?) (?:did|does|do|has|have|had) (?P<s>@\\d+|he|she) (?P<rest>[a-z].*)$', s)
        if not m:
            return None
        合P = '\\b(?:' + _合量詞() + ')\\b'
        合 = bool(re.search(合P, m.group('rest')))
        ws = re.sub(合P, '', m.group('rest')).split()
        if not ws:
            return None
        try:
            from nltk.corpus import wordnet as wn
            原 = wn.morphy(ws[0], 'v') or ws[0]
        except Exception:
            原 = ws[0]
        形 = next((v['動詞字'] for v in W.具名.values() if v['槽']['動詞'] == 原), None)
        if 形 is None:
            return None
        d, 槽, 解 = self._命名句([m.group('s'), 形, '7', *m.group('x').split(), *ws[1:]])
        if d is None:
            return None
        x = d['物']
        候 = [k for k, v in W.具名.items() if v['槽']['動詞'] == d['動詞'] and v['槽'].get('主') == 槽.get('主') and (v['槽']['物'] == x) and all((v['槽'].get(k2) == v2 for k2, v2 in 槽.items()))]
        if not 候 or (len(候) > 1 and (not 合)):
            return None
        if any(('移轉合計' in W.具名[k] for k in 候)):
            每詞 = {*規則語言.說法('運算·每'), 'per'}
            if 每詞.intersection(ws):
                return None
        for k in 候:
            W.具名[k]['用'] = True
        return (sum((W.具名[k].get('移轉合計', W.具名[k]['值']) for k in 候), F(0)), x)

    def 一句(self, 句):
        if self._存量錨:
            核, 時刻 = _時刻標註(句)
            if 時刻 is not None:
                N = len(self.W.事件)
                self.句(self.代號(_正規(核)), 原=句)
                if len(self.W.事件) != N + 1 or not self.W.事件[-1]['進帳']:
                    raise 讀不出('時刻沒有單一已進帳的事件可掛')
                記 = self.W.事件[-1]
                記['事件']['時刻'] = 時刻
                return
        self._一句(句)

    def _一句(self, 句):
        if re.fullmatch(規則語言.編譯('句構·背景進行'), 句) and (not 規則語言.例外('句構·背景進行', 句)):
            s = self.代號(_正規(句))
            ms = re.match('^(@\\d+|he|she)\\b', s)
            if ms:
                self.W.主 = self.人(ms.group(1), 角='主')
            self.W.事件.append({'句': 句, '屬性': '背景', '事件': None, '進帳': False})
            self.吃法.append({'句': 句, '口': [{'口': 5, '層': _口名[5], '字': 句, '槽': '句構·背景進行'}]})
            return
        假 = _整句假設(句)
        if 假:
            s = self.代號(_正規(句))
            self.W.不用 += re.findall(_N, s)
            self.W.事件.append({'句': 句, '屬性': 假, '事件': None, '進帳': False})
            self.吃法.append({'句': 句, '口': [{'口': 5, '層': _口名[5], '字': 'if … would', '槽': 假}]})
            return
        後P, 前P = (_時點詞('時點·之後'), _時點詞('時點·之前'))
        m = re.match('^(?P<w>(?i:' + 後P + '|' + 前P + ')) (?P<g>.+?), (?P<main>[A-Z].+)$', 句)
        尾 = None if m else re.match('^(?P<main>[A-Z].+?) (?P<w>' + 後P + '|' + 前P + ') (?P<g>[a-z]+ing\\b.+)$', 句)
        if m or 尾:
            mm = m or 尾
            之前 = bool(re.fullmatch('(?i:' + 前P + ')', mm.group('w')))
            W0, 吃0 = (copy.deepcopy(self.W), list(self.吃法))
            try:
                main = self.代號(_正規(mm.group('main')))
                ms = re.match('^(@\\d+|he|she)\\b', main)
                if not ms:
                    raise 讀不出('時點子句後沒有主詞')
                gs們 = []
                for g in re.split(',? and ', mm.group('g')):
                    gs = self.代號(_正規(g))
                    if not re.match('^[a-z]+ing\\b', gs):
                        raise 讀不出('解析能力不足：時點子句不是分詞', gs.split())
                    gs們.append((gs, g))
                if 之前:
                    self.句(main, 原=mm.group('main'))
                for gs, g in gs們:
                    self.句(gs, 主繼=ms.group(1), 原=g)
                if not 之前:
                    self.句(main, 原=mm.group('main'))
                return
            except 讀不出:
                if m:
                    raise
                self.W, self.吃法 = (W0, 吃0)
        if _開('事件框架_場所雙端移轉'):
            s = _正規(句)
            if re.search('\\band ' + _N + '(?=\\s)', s):
                試 = copy.copy(self)
                試.名表 = self.名表.copy()
                試.W = copy.copy(self.W)
                試.W.人 = self.W.人.copy()
                試.W.提 = self.W.提.copy()
                if self._找並列場所存量(試.代號(s)) is not None:
                    self.句(self.代號(s), 原=句)
                    return
        for a in _攤平(句):
            self.句(self.代號(_正規(a)), 原=a)

    def _錨(self, g, 之前):
        W = self.W
        原形 = None
        try:
            if str(HERE / '語形') not in sys.path:
                sys.path.insert(0, str(HERE / '語形'))
            import 還原 as _R

            def 原(w):
                return next((c[1] for c in _R._候選(w) if c[0] == 'v'), None)
            原形 = 原(g.split()[0])
        except Exception:
            原 = None
        if not 原形:
            raise 讀不出('時點錨不是動名詞', g.split())
        候 = [d for d in W.時點 if any((原(w) == 原形 for w in re.findall('[a-z]+', d['句'].lower())))]
        if not 候:
            移 = [d for d in W.時點 if any((r.get('概念') == '移轉' for r in 動詞概念(原形)[0]))]
            候 = 移 if len(W.時點) == 1 else []
        if len(候) != 1:
            raise 讀不出(f'時點錨對不到唯一事件（{len(候)}）', g.split())
        快 = 候[0]['前' if 之前 else '後']
        return {k: 快.get(k, W.初.get(k, v)) for k, v in W.帳.items()}

    def 問(self, 句):
        if self._存量錨:
            錨 = self._存量錨
            名詞 = 錨.group('事件').lower()
            擋 = '\\b(?:' + 名詞 + '|' + _事件名詞()[名詞] + ')\\b'
            if any((re.search(擋, x['句'], re.I) for x in self.W.事件 if not x['進帳'] or not (x['事件'] or {}).get('動詞'))):
                raise 讀不出('時點存量：有另一個無法排除的事件先行詞')
            候 = [x for x in self.W.時點 if re.fullmatch(_事件名詞()[名詞], x.get('事件', {}).get('動詞', ''))]
            if len(候) != 1:
                raise 讀不出('時點存量：回指事件不唯一')
            時刻們 = [(x['事件'] or {}).get('時刻') for x in self.W.事件]
            分鐘們 = [x['分鐘'] for x in 時刻們 if x and x['規格'] in ('十二', '二四')]
            if any((a > b for a, b in zip(分鐘們, 分鐘們[1:]))):
                raise 讀不出('時點存量：明示時刻與敘事順序衝突')
            端 = '前' if 錨.group('方向').lower() == 'before' else '後'
            帳 = 候[0][端]
            k = self._找場所帳(錨.group('場所').lower(), _物(錨.group('物').lower()), 帳)
            self._存量錨步 = f"事件框架：所求為事件{端}的 {k[0]} / {k[1]} 帳｜{候[0]['句']}"
            return (帳[k], k[1], False)
        s = self.代號(_正規(句))
        m = re.match('^(?P<q>.+?) (?P<w>' + _時點詞('時點·之後') + '|' + _時點詞('時點·之前') + ') (?P<g>[a-z]+ing\\b.*)$', s)
        if not m or not self.W.時點:
            return self._問(句)
        視 = self._錨(m.group('g'), bool(re.fullmatch(_時點詞('時點·之前'), m.group('w'))))
        W = self.W
        原帳 = W.帳
        W.帳 = 視
        try:
            e, x, _ = self._問(m.group('q'), 已代=True)
            return (e, x, False)
        finally:
            W.帳 = 原帳

    def _問(self, 句, 已代=False):
        W = self.W
        s = 句 if 已代 else self.代號(_正規(句))
        toks = s.split()
        for a, b, r in _找表字(toks):
            if r.get('處理') == '不進帳':
                raise 讀不出('問句是假設／否定')
        if re.search('\\b(?:would|will|could|should|if|can|might)\\b', s):
            raise 讀不出('問句是假設／未來')
        尾 = '\\b(?:before (?:either|any|both|the) [a-z ]+|at first|originally|initially|to begin with|to start with|in the beginning|at the start|at the beginning|before)$|\\b(?:originally|initially) (?=[a-z]+$)'
        起點 = bool(re.search(尾, s))
        s = re.sub(尾, '', s).strip()
        s = re.sub('^(?:together|altogether|in total|now) , ', 'together ', s)
        合 = bool(re.search('\\b(?:together|altogether|in total|combined|in all)\\b', s))
        s = re.sub('\\b(?:now|left|together|altogether|in total|combined|in all|still|remaining|actually|then)\\b', '', s)
        s = re.sub('\\s+', ' ', s).replace(' ,', '').replace(', ', '').strip()
        mr = re.search(' after (?P<t>' + _N + ') (?P<u>[a-z]+)$', s)
        if mr and W.率:
            for c, x, d, u in W.率:
                if u == _單(mr.group('u')):
                    W.改(c, x, _常(d * _數(mr.group('t'))))
            s = s[:mr.start()]
        m = re.fullmatch('how many (?P<x>[a-z]+) (?:are|is|were|was) not (?P<y>[a-z]+ing(?: [a-z]+){0,2})', s)
        if m:
            x = self.物(m.group('x'))
            母 = [(k, 子) for k, v in W.子集.items() if k[1] == x for 子 in v if 子 == f"{x}：{m.group('y')}"]
            if len(母) != 1:
                raise 讀不出('補集：子集帳不唯一')
            (p, y0), 子 = 母[0]
            return (_加(W.帳[p, y0], W.帳[p, 子], -1), x, 起點)
        m = re.fullmatch('how (?:many|much) (?P<x>[a-z]+) (?:does|do|did) (?:@\\d+|he|she|they) need to [a-z]+', s)
        if m:
            x = self.物(m.group('x'))
            p, y = self._持有者(x)
            return ((W.初 if 起點 else W.帳)[p, y], y, 起點)
        if re.fullmatch('(?:what is the|how much) (?:total )?(?:' + 規則語言.編譯('量·收入') + ')(?: (?:does|did|do) (?:@\\d+|he|she|they) (?:make|earn|get|have))?', s) and W.收入:
            return (W.收入, '錢', 起點)
        m = re.fullmatch('how much (?:money )?(?:does|did|do) (?P<w>@\\d+|he|she) (?P<v>[a-z]+)', s)
        if m and self._向(m.group('v'))[0] < 0 and ((self.人(m.group('w'), 角='主'), '錢') in W.帳):
            p = self.人(m.group('w'), 角='主')
            return (_加(W.初[p, '錢'], W.帳[p, '錢'], -1), '錢', 起點)
        m = re.fullmatch('what is the (?:(?P<t>final|initial|original|starting|new) )?(?:volume|amount)(?: of [a-z]+)? in the (?P<c>[a-z]+)', s)
        if m:
            候 = [k for k in W.帳 if k[0] == _單(m.group('c'))]
            if len(候) != 1:
                raise 讀不出('位置問：容器帳不唯一')
            始 = 起點 or m.group('t') in ('initial', 'original', 'starting')
            return ((W.初 if 始 else W.帳)[候[0]], 候[0][1], 起點)
        m = re.fullmatch('how long is the (?P<c>[a-z]+)|what is the total length of the (?P<a>[a-z]+) and the (?P<b>[a-z]+)', s)
        if m:
            e, x = ({}, None)
            for c in [g for g in (m.group('c'), m.group('a'), m.group('b')) if g]:
                候 = [k for k in W.帳 if k[0] == _單(c)]
                if len(候) != 1 or (x and 候[0][1] != x):
                    raise 讀不出('長度問：帳不唯一或單位不同')
                x = 候[0][1]
                e = _加(e, (W.初 if 起點 else W.帳)[候[0]])
            return (e, x, 起點)
        m = re.fullmatch('(?:what is the total number of (?P<x2>[a-z]+)(?: (?:in|on|at) the [a-z]+)?|how (?:many|much) (?P<x>[a-z][a-z\\-]*(?: (?!of\\b)[a-z][a-z\\-]*)?)(?: of (?P<y>[a-z]+))? (?:are|is|were|was|remain|remains|remained)(?: there)?)', s)
        if m:
            x = self.物(m.group('x') or m.group('x2'))
            候 = [k for k in W.帳 if k[1] == x and k[0] != 外界]
            if not 候 and m.group('y'):
                候 = [k for k in W.帳 if k[0] == _單(m.group('y')) and _換(k[1], x)]
                if len(候) == 1:
                    return (_乘((W.初 if 起點 else W.帳)[候[0]], _換(候[0][1], x)), x, 起點)
            if not 候 and (not self.下位(None, x)):
                候 = [self._持有者(x)]
            候 += self.下位(None, x)
            if len(候) != 1:
                raise 讀不出(f'{x} 的帳不唯一（{len(候)}）')
            return ((W.初 if 起點 else W.帳)[候[0]], x, 起點)
        m = re.match('^how many ' + _物P + ' (?:did|does|do) each (?P<g>[a-z]+) (?:receive|get|have)$', s) or re.match('^how much (?P<x>money) (?:did|does|do) each (?P<g>[a-z]+) (?:receive|get|have)$', s) or re.match('^how many ' + _物P + ' (?:are|is|were|was) (?:in|on) each (?P<g>[a-z]+)$', s)
        if m:
            x, g = (self.物(m.group('x')), _單(m.group('g')))
            下 = [y for g2, y in W.群收 if g2 == g and _上位(y, x)]
            if (g, x) not in W.群收 and len(下) >= 2:
                e = {}
                for y in 下:
                    e = _加(e, W.群收[g, y])
                return (e, x, 起點)
            if (g, x) not in W.群收:
                raise 讀不出('each 群沒有收帳')
            return (W.群收[g, x], x, 起點)
        m = re.match('^how (?:many|much) (?P<d>' + 規則語言.編譯('比較·差') + ') (?P<x>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?) (?:do|does|did) (?P<a>@\\d+|he|she) (?:have|has|own) than (?P<b>@\\d+)(?: does| has| do| did)?$', s)
        if m:
            x = self.物(m.group('x'))
            p, q = (self.人(m.group('a'), 角='主'), self.人(m.group('b')))
            if (p, x) not in W.帳 or (q, x) not in W.帳:
                raise 讀不出('比較的兩人沒有這種物的帳')
            號 = int(規則語言.值('運算·差', '正負').get(m.group('d'), 1))
            return (_乘(_加(W.初[p, x] if 起點 else W.帳[p, x], W.初[q, x] if 起點 else W.帳[q, x], -1), 號), x, 起點)
        m = re.match('^how many (?P<x>[a-z][a-z\\-]*(?: (?!of\\b)[a-z][a-z\\-]*)?)(?: of [a-z]+)? (?:are|is|were|was|remain|remains|remained) (?:there )?(?:on|in|at|inside) (?:the|a|an) (?:first |original )?(?P<e>[a-z]+)$', s)
        if m and (_單(m.group('e')), _物(m.group('x'))) in W.帳:
            x = self.物(m.group('x'))
            e = _單(m.group('e'))
            return (W.初[e, x] if 起點 else W.帳[e, x], x, 起點)
        if m and (not 起點):
            e, x = (_單(m.group('e')), _物(m.group('x')))
            母們 = [(k, v) for k, v in W.子集.items() if k[0].split()[-1] == e and len(v) == 1 and (x not in v) and ((k[0], x) not in W.帳)]
            if len(母們) == 1:
                (p, y0), (子,) = 母們[0]
                return (_加(W.帳[p, y0], W.帳[p, 子], -1), x, 起點)
        if m and (not 起點):
            e, x = (_單(m.group('e')), self.物(m.group('x')))
            前文 = {_單(w) for w in re.findall('[a-z]+', ' '.join(_切句(self.q)[:-1]).lower())}
            候 = [k for k in W.帳 if k[1] == x and k[0] != 外界]
            if e not in 前文 and len(候) == 1:
                return (W.帳[候[0]], x, 起點)
        m = re.match('^how (?:many (?P<x>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?)|much(?: (?P<x2>money))?) (?:do|does|did) (?P<w>.+?) (?:have|has|own)$', s)
        if not m:
            raise 讀不出('解析能力不足：問句沒對上', s.split())
        片 = m.group('x') or m.group('x2')
        x = self.物(片)
        w = m.group('w')
        mt = re.fullmatch('the (?:[a-z]+ )?([a-z]+)', w)
        if mt and any((p == _單(mt.group(1)) for p, _ in W.帳)):
            誰 = [_單(mt.group(1))]
        elif re.fullmatch('@\\d+', w):
            誰 = [self.人(w)]
        elif w in ('he', 'she'):
            誰 = [self.人(w, 角='主')]
        elif re.fullmatch('they|both|both of them|the (\\d+) [a-z]+', w):
            誰 = self.群(x)
            mn = re.fullmatch('the (\\d+) [a-z]+', w)
            if mn and int(mn.group(1)) != len(誰):
                raise 讀不出('the N 人數對不上')
        elif re.fullmatch('@\\d+ and @\\d+', w):
            誰 = [self.人(t) for t in w.split(' and ')]
        else:
            raise 讀不出('解析能力不足：問句主詞不認得', w.split())
        e = {}
        for p in 誰:
            for k in self.下位(p, x):
                e = _加(e, W.初[k] if 起點 else W.帳[k])
            if (p, x) not in W.帳 and self.下位(p, x):
                continue
            if (p, x) not in W.帳:
                下 = [y for p2, y in W.帳 if p2 == p and _上位(y, x)]
                if len(誰) == 1 and len(下) >= 2:
                    for y in 下:
                        e = _加(e, W.初[p, y] if 起點 else W.帳[p, y])
                    continue
                raise 讀不出(f'{p} 沒有 {x} 的帳')
            e = _加(e, W.初[p, x] if 起點 else W.帳[p, x])
        return (e, x, 起點)

def _性別(名):
    if '表' not in _性別.__dict__:
        try:
            import json
            d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '知識庫', '人名性別.json'), encoding='utf-8'))
            _性別.表 = ({x.lower() for x in d['女名'] + d['女詞']}, {x.lower() for x in d['男名'] + d['男詞']})
        except Exception:
            _性別.表 = (set(), set())
    k = str(名 or '').lower().split()[-1] if 名 else ''
    女, 男 = (k in _性別.表[0], k in _性別.表[1])
    return 'f' if 女 and (not 男) else 'm' if 男 and (not 女) else None

def _是人(p):
    if not p or p == 外界:
        return False
    if p[:1].isupper():
        return True
    try:
        from 分層 import 圈
        return bool(圈.是子集(_單(p.split()[-1]), 'person'))
    except Exception:
        return False

def _換(從, 到):
    try:
        if 從 == 到:
            return None
        if str(HERE.parent) not in sys.path:
            sys.path.insert(0, str(HERE.parent))
        from 單位 import 表 as 單位表
        t = 單位表.fixed_table()
        a, b = (t.lookup(從), t.lookup(到))
        return F(str(a.factor)) / F(str(b.factor)) if a and b and (a.dim == b.dim) else None
    except Exception:
        return None

def _形容詞(w):
    try:
        from nltk.corpus import wordnet as wn
        return bool(wn.synsets(w, 'a') or wn.synsets(w, 's'))
    except Exception:
        return False

def _上位(物, 類):
    try:
        from nltk.corpus import wordnet as wn
        if str(HERE / '語形') not in sys.path:
            sys.path.insert(0, str(HERE / '語形'))
        import 還原
        字 = {類} | {c[1] for c in 還原._候選(類) if c[0] == 'n'}
        類們 = {s for w in 字 for s in wn.synsets(w, 'n')}
        return any((類們 & set((h for p in s.hypernym_paths() for h in p)) for s in wn.synsets(物, 'n')[:3]))
    except Exception:
        return False

def 讀吸附(q):
    import 吸附
    import 吸附寫表 as 寫
    out = {'答': None, '事件們': [], '步驟': [], '合法不用': [], '拒因': ''}
    try:
        r = 吸附.讀(q)
    except Exception as e:
        out['拒因'] = f'吸附讀不了：{type(e).__name__}'
        return out
    句們 = r.get('句們') or []
    for k in r.get('關係') or []:
        if k.get('問'):
            continue
        i = int(str(k.get('來源') or '句0')[1:] or 0) if str(k.get('來源') or '').startswith('句') else 0
        進 = not k.get('未實現')
        out['事件們'].append({'句': 句們[i] if i < len(句們) else '', '進帳': 進, '事件': {'概念': k['概念'], **{x: str(v) for x, v in k['槽'].items()}}})
        out['步驟'].append(f"事件框架（吃吸附）：{('實際' if 進 else '計畫')}｜{(句們[i] if i < len(句們) else '')}｜{k['概念']} {k['槽']}")
    try:
        y = 吸附.解(q)
    except Exception:
        y = None
    if not y or y.get('值') is None:
        out['拒因'] = '吸附讓位：' + '；'.join((str(x) for x in (r.get('未讀') or [])[:2]))
        return out
    out['答'] = F(str(y['值']))
    try:
        m = 寫.模擬(q)
        表答 = F(str(m['值'])) if m.get('判') == '答' and m.get('值') is not None else None
    except Exception:
        表答 = None
    out['步驟'].append(f"事件框架（吃吸附）：答 {out['答']}" + ('' if 表答 == out['答'] else f'（事實表對照 {表答}，不同）'))
    return out

def 讀(q):
    return 讀吸附(q)

def 時間帳(q):
    import 事件框架_時間帳
    return 事件框架_時間帳.解(q)

def _改答有旁證(q, v, r=None):
    if not _開('事件框架改答要旁證'):
        return True
    try:
        for 名, x in ((r or {}).get('各路') or {}).items():
            for k in ('答', '通報答'):
                if x.get(k) is not None and F(str(x[k])) == v:
                    return True
    except Exception:
        pass
    try:
        import 吸附
        y = 吸附.解(q)
        if y and y.get('值') is not None and (F(str(y['值'])) == v):
            return True
    except Exception:
        pass
    return False

def 掛(q, r):
    if not 開():
        return r
    try:
        ok = r.get('status') == 'ok' and r.get('value') is not None
        if ok and (not _開('事件框架_改答')):
            return r
        d = 讀(q)
        if d.get('答') is None:
            return r
        步 = d['步驟']
        if ok:
            if all((e['進帳'] for e in d['事件們'])) or F(str(r['value'])) == d['答']:
                return r
            if not _改答有旁證(q, d['答']):
                return {'status': '拒', '路由': '英文讀解', 'value': None, '通報答': d['答'], '拒因': f"事件框架讀到不進帳事件、改答 {d['答']} 與主答 {r['value']} 不同，又沒有別條路佐證 → 讓位", '過程': list(r.get('過程') or ()) + [f"（事件框架改答沒旁證：原 {r['value']}、事件框架 {d['答']} → 讓位）"] + 步}
            return dict(r, value=d['答'], 合法不用=d['合法不用'], 過程=list(r.get('過程') or ()) + [f"（事件框架改答：原 {r['value']} 讀進了不進帳的事件）"] + 步)
        return {'status': 'ok', '路由': '英文讀解', 'value': d['答'], '推測': False, '拒因': '', '合法不用': d['合法不用'], '過程': 步 + [f"答：{d['答']}"]}
    except Exception:
        return r

def 先(q, r):
    if r.get('status') == 'ok' or not _開('事件框架先'):
        return r
    return 掛(q, r)

def 引擎掛(q, r):
    try:
        import 英文讀解 as ER
        import 時序剝除
        if r.get('欄') in ('拒', '通報') and 時序剝除.開():
            x = 時序剝除.剝(q)
            if x:
                r2 = ER.解(x[0])
                if r2.get('status') == 'ok' and r2.get('value') is not None and (r2['value'] >= 0):
                    r.update(答=F(str(r2['value'])), 欄='主', 路='時序剝除', 拒因='', 步驟=[*r.get('步驟', []), *x[1], *(r2.get('過程') or [])])
                    return r
        if not 開():
            return r
        主 = r.get('欄') == '主' and r.get('答') is not None
        if 主 and (not _開('事件框架_改答')):
            return r
        if r.get('欄') not in ('拒', '通報', '主'):
            return r
        d = 讀(q)
        if d.get('答') is None:
            if r.get('欄') == '拒':
                try:
                    import 吸附
                    因 = 吸附.平分讓位因(q)
                    if 因 and 因 not in str(r.get('拒因') or ''):
                        r['拒因'] = (str(r.get('拒因') or '') + '；吸附平分：' + 因).lstrip('；')
                    因 = 吸附.人帳讓位因(q)
                    if 因 and 因 not in str(r.get('拒因') or ''):
                        r['拒因'] = (str(r.get('拒因') or '') + '；吸附人帳：卡在' + 因).lstrip('；')
                except Exception:
                    pass
            return r
        if 主:
            try:
                同 = F(str(r['答'])) == d['答']
            except Exception:
                同 = False
            if 同 or all((e['進帳'] for e in d['事件們'])):
                return r
            if not _改答有旁證(q, d['答'], r):
                r.update(答=None, 欄='通報', 通報答=d['答'], 拒因=f"事件框架改答 {d['答']} 與主答 {r['答']} 不同、沒有別條路佐證 → 讓位", 步驟=[*r.get('步驟', []), f"（事件框架改答沒旁證：原 {r['答']}、事件框架 {d['答']} → 讓位，進通報欄）"])
                return r
            r['步驟'] = [*r.get('步驟', []), f"（事件框架改答：原 {r['答']} 讀進了不進帳的事件）"]
        r.update(答=d['答'], 欄='主', 路='事件框架', 拒因='', 合法不用=d['合法不用'], 步驟=[*r.get('步驟', []), *d['步驟']])
        return r
    except Exception:
        return r

def _印(d):
    print('答', d['答'], '|', d.get('拒因', ''), '| 剩字', d.get('剩字'), '| 候選', d.get('候選'))
    for c in d.get('吃法') or ():
        print('  ', c['句'])
        for k in c['口']:
            綁 = f"＋綁「{k['綁']}」（{k['綁定']}）" if k.get('綁定') else ''
            print(f"      第{k['口']}口 {k['層']}：「{k['字']}」{綁}→ {k['槽']}")
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '加':
        print(吸收短說明(a[1]))
    elif a and a[0] == '題':
        _印(讀(a[1]))
    elif a and a[0] == '檔':
        for l in open(a[1], encoding='utf-8'):
            if l.strip():
                x = json.loads(l)
                q = x.get('question') or x.get('題目')
                d = 讀(q)
                print(x.get('id') or x.get('題號'), '標', x.get('answer', x.get('標答')), '答', d['答'], '|', d.get('拒因', ''), '|剩', d.get('剩字'))
                if '-v' in a:
                    _印(d)
