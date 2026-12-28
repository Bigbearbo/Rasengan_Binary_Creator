# -*- coding: utf-8 -*-
import os, re, sys, math
from fractions import Fraction
import 英文樣板_A1四十七 as A
import 英文樣板_A1四十八 as B
import 單位換算
_我 = 'A1線第五十八任'
_N = B._N
_ok, _拒, _F, _數位, _句, _拆, _幹 = (B._ok, B._拒, B._F, B._數位, B._句, B._拆, B._幹)
_分詞58 = {'one-half': '1/2', 'one-third': '1/3', 'two-thirds': '2/3', 'one-quarter': '1/4', 'three-quarters': '3/4', 'one-fourth': '1/4', 'three-fourths': '3/4', 'one-fifth': '1/5', 'two-fifths': '2/5', 'three-fifths': '3/5', 'four-fifths': '4/5', 'one-tenth': '1/10', 'nine-tenths': '9/10', 'one-eighth': '1/8', '¾': '3/4', '½': '1/2', '¼': '1/4', '⅓': '1/3', '⅔': '2/3'}

def _t(q):
    t = q
    for k, v in _分詞58.items():
        t = re.sub(f'(?i)(?<![\\w-]){re.escape(k)}(?![\\w-])', v, t)
    t = B._t(t)
    t = re.sub('[ \\t]{2,}', ' ', t)
    t = re.sub('(?<=\\d)\\.00\\b', '', t)
    return t
import 規則語言 as _R
_倍RX = f"(?:{_R.編譯('運算·倍·字', 位置='倍數.A1四十九.倍RX')}|half|{_N} times|\\d+/\\d+|{_N}%)"
_倍表 = {**{w: v for w, v in _R.值('運算·倍', '倍').items() if isinstance(v, int)}, 'half': Fraction(1, 2), 'halved': Fraction(1, 2)}

def _倍(s):
    s = s.strip().lower()
    d = _倍表
    if s in d:
        return Fraction(d[s])
    if s.endswith(' times'):
        return _F(s[:-6])
    if s.endswith('%'):
        return _F(s[:-1]) / 100
    return _F(s)

def _全用(全, spans):
    for x in _數位(全):
        if not any((a <= x.start() < b for a, b in spans)):
            return False
    return True

def _整正(v):
    return v > 0 and v.denominator == 1

def _鍵(w):
    w = w.lower()
    if w.endswith(('xes', 'ches', 'shes', 'sses', 'zes')):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w

def _同(a, b):
    return _幹(a) == _幹(b) or _鍵(a) == _鍵(b)

def 全距倍最低(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(f'\\b([A-Z][a-z]+) (?:scored|got|earned) ({_倍RX}) as (?:much|many|high) as the (?:least|lowest|minimum) score\\b', 全)
    mh = re.search(f'\\b(?:the )?(?:highest|maximum|top) score (?:is|was) ({_N})\\b', 全)
    mr = re.search(f'\\b(?:the )?range of (?:the )?scores (?:is|was) ({_N})\\b', 全)
    if not (m1 and mh and mr) or not _全用(全, [m1.span(), mh.span(), mr.span()]) or _數位(問):
        return None
    if not re.search(f"(?i)\\b{m1.group(1)}'s score\\b|how many points did {m1.group(1)}", 問):
        return None
    if os.environ.get('概念子檔旁路') != '0':
        try:
            import 事實旁路 as 旁
            旁.吐(q, 'A1四十九:全距倍最低', '\n'.join(('# 來源：A1四十九 全距倍最低（求解前吐表：讀到的量＋關係＋所求，未算）', 旁.名行('物1', 'score', '可分'), f'量 x1 = {旁.字(_F(mh.group(1)))} ; 最高分（{mh.group(0)}）', f'量 x2 = {旁.字(_F(mr.group(1)))} ; 全距（{mr.group(0)}）', '量 x3 = ? ; 最低分', f'量 x4 = ? ; {m1.group(1)} 的分數', 't0 比較(x1, x3, 物1, 差 x2)   # 全距＝最高−最低', f't0 比較(x4, x3, 物1, 倍 {旁.字(_倍(m1.group(2)))})   # {m1.group(0)}', '問 x4')) + '\n')
        except Exception:
            pass
    低 = _F(mh.group(1)) - _F(mr.group(1))
    v = _倍(m1.group(2)) * 低
    if v <= 0:
        return None
    return _ok(v, [f'最低＝最高 {mh.group(1)}−全距 {mr.group(1)}＝{低}', f'{m1.group(1)}＝{m1.group(2)}×{低}＝{v}'])
_事58 = [(f'\\b(?:doubled|doubles|double[sd]?) (?:it|that|the amount|the number|the time|the total)?(?: again)?\\b|\\bdoubled\\b', lambda m: ('×', Fraction(2))), ('\\btripled\\b|\\btriples\\b', lambda m: ('×', Fraction(3))), ('\\bquadrupled\\b', lambda m: ('×', Fraction(4))), (f'\\b(?:increased|increases|raised) (?:it |that |the amount )?by ({_N})%', lambda m: ('×', 1 + _F(m.group(1)) / 100)), (f'\\b({_N})% (?:faster|more|higher|longer|farther|further) than\\b', lambda m: ('×', 1 + _F(m.group(1)) / 100)), (f'\\b({_N})% (?:slower|less|lower|shorter) than\\b', lambda m: ('×', 1 - _F(m.group(1)) / 100)), (f'\\b(?:adds|added|adding|add) ({_倍RX}) the (?:amount|number) (?:she|he|they) already ha(?:d|s|ve)\\b', lambda m: ('×', 1 + _倍(m.group(1)))), (f'\\b(?:adds|added|adding|add|gets|got|buys|bought|receives|received) (?:another|an additional|an extra) ({_N})\\b', lambda m: ('+', _F(m.group(1)))), (f'\\banother ({_N}) [a-z]+(?: of [a-z]+)? (?:fell|were added|was added|came|arrived|grew)\\b', lambda m: ('+', _F(m.group(1)))), (f'\\b(?:left|leave|leaves|dropped) ({_N}) [a-z ]+? (?:behind|on it|on the [a-z]+)\\b', lambda m: ('+', _F(m.group(1)))), (f'\\b({_N}) of the [a-z]+ and (?:removes|removed|deletes|deleted) them\\b', lambda m: ('-', _F(m.group(1)))), (f'\\b(?:removes|removed|deletes|deleted) ({_N})\\b', lambda m: ('-', _F(m.group(1)))), (f'\\b(?:cleared|removed|swept away|cleaned) ({_N}) of the\\b', lambda m: ('×', 1 - _F(m.group(1)))), (f'\\b(1/2|half) of the [a-z]+ (?:melted|evaporated|leaked out|was eaten|was lost)\\b', lambda m: ('×', 1 - _倍(m.group(1)))), (f'\\b(?:gives|gave|give|donates|donated|sells|sold) (\\d+/\\d+|half|{_N}%) of (?:that|the|her|his|their) original (?:amount|number|total)\\b', lambda m: ('-起', _倍(m.group(1)))), (f'\\b(?:loses|lost|loose|drops|dropped|breaks|broke) ({_N}) more\\b', lambda m: ('-', _F(m.group(1))))]
_變詞58 = '\\b(?:doubl\\w*|tripl\\w*|quadrupl\\w*|increas\\w*|decreas\\w*|faster|slower|adds?|added|adding|removes?|removed|deletes?|deleted|melted|cleared|fell|left|dropped|drops|lost|loses|gave|gives|give|sold|sells|spent|spends|ate|eats|used|uses|donates|donated|breaks|broke)\\b'
_容58 = '(?:packs?|boxes|box|bags?|bars?|bottles?|cans?|jars?|cartons?|packets?|bunch(?:es)?|loaf|loaves|pairs?)'

def 價格等同找零(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    if not re.search('(?i)\\bhow much change\\b', 問) or _數位(問):
        return None
    mb = re.search(f'\\b(?:bought|buys|buy) ({_N}) (?:{_容58} of )?([a-z]+) and ({_N}) (?:{_容58} of )?([a-z]+)\\b', 全)
    if not mb:
        return None
    量 = {_鍵(mb.group(2)): _F(mb.group(1)), _鍵(mb.group(4)): _F(mb.group(3))}
    if len(量) != 2:
        return None
    價, spans = ({}, [mb.span()])
    for m in re.finditer(f'\\b(?:each|a|an|one) (?:{_容58} of )?([a-z]+) (?:costs?|is|sells for) \\$?({_N})\\b', 全):
        價[_鍵(m.group(1))] = _F(m.group(2))
        spans.append(m.span())
    for m in re.finditer(f'\\b(?:each|a|an|one) (?:{_容58} of )?([a-z]+) costs? the same as ({_N}) ([a-z]+)\\b', 全):
        y = _鍵(m.group(3))
        if y not in 價:
            return None
        價[_鍵(m.group(1))] = _F(m.group(2)) * 價[y]
        spans.append(m.span())
    mp = re.search(f'\\bgave (?:the cashier|the clerk|the shopkeeper|him|her) (?:({_N}) \\$?({_N}) bills|\\$?({_N}))', 全)
    if not mp or set(價) != set(量):
        return None
    spans.append(mp.span())
    if not _全用(全, spans):
        return None
    付 = _F(mp.group(1)) * _F(mp.group(2)) if mp.group(1) else _F(mp.group(3))
    花 = sum((量[k] * 價[k] for k in 量))
    v = 付 - 花
    if v < 0:
        return _拒('價格等同找零：付的錢不夠')
    return _ok(v, [f'花 {花}', f'付 {付}', f'找零 {v}'])

def 散件裝箱(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    if not re.search('(?i)how many more boxes do (?:they|we|she|he) need\\b', 問) or _數位(問):
        return None
    mT = re.search(f'\\bhas (?:a total of )?({_N}) ([a-z]+)(?: in which|\\b(?=[^.]*\\btotal\\b)|$)', 全) or re.search(f'\\bhas a total of ({_N}) ([a-z]+)', 全)
    mB = re.search(f'\\b({_N}) (?:filled|full) boxes\\b', 全)
    mL = re.search(f'\\b({_N}) (?:pieces|[a-z]+) (?:are|is) not in a box\\b|\\b({_N}) loose ([a-z]+)\\b', 全)
    mF = re.search(f'\\b(?:friend|brother|sister|mom|dad|cousin) (?:brought|has|had|gave (?:her|him) )\\s?({_N}) (?:pieces of [a-z]+|loose [a-z]+)\\b', 全)
    if not (mT and mB and mL and mF) or mL.start() > mF.start():
        return None
    if not _全用(全, [mT.span(), mB.span(), mL.span(), mF.span()]):
        return None
    L1 = _F(mL.group(1) or mL.group(2))
    每 = (_F(mT.group(1)) - L1) / _F(mB.group(1))
    if not _整正(每):
        return None
    散 = L1 + _F(mF.group(1))
    v = Fraction(math.ceil(散 / 每))
    return _ok(v, [f'每箱 ({mT.group(1)}−{L1})÷{mB.group(1)}＝{每}', f'散件 {散} → ⌈{散}÷{每}⌉＝{v}'])

def 賣出反推件數(q):
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    價 = {}
    spans = []
    for m in re.finditer(f'\\b(?:her |his |their )?([a-z]+) for \\$?({_N}) each\\b', 全):
        價[_幹(m.group(1))] = _F(m.group(2))
        spans.append(m.span())
    ms = re.search(f'\\bsells? ((?:{_N} (?:pairs of )?[a-z]+, )+)(?:and )?some ([a-z]+)\\b', 全)
    if not ms or len(價) < 2:
        return None
    spans.append(ms.span())
    賣 = {_幹(m.group(2)): _F(m.group(1)) for m in re.finditer(f'({_N}) (?:pairs of )?([a-z]+)', ms.group(1))}
    未 = _幹(ms.group(2))
    if 未 not in 價 or any((k not in 價 for k in 賣)):
        return None
    花 = Fraction(0)
    for m in re.finditer(f'\\b({_N}) [a-z]+ that (?:she|he|they) likes? which costs? \\$?({_N}) each and buys them\\b', 全):
        花 += _F(m.group(1)) * _F(m.group(2))
        spans.append(m.span())
    mL = re.search(f'\\bleaves? (?:the store |the shop )?with \\$?({_N})\\b', 全)
    if not mL or not _全用(全, spans + [mL.span()]) or _數位(問):
        return None
    if not re.search(f'(?i)how many {ms.group(2)} did (?:she|he|they|[A-Z][a-z]+) sell\\b', 問):
        return None
    v = (_F(mL.group(1)) + 花 - sum((賣[k] * 價[k] for k in 賣))) / 價[未]
    if not _整正(v):
        return None
    return _ok(v, [f'已知收入 {sum((賣[k] * 價[k] for k in 賣))}', f'買回 {花}', f'剩 {mL.group(1)} → {未}＝{v}'])
_幣58 = {'penny': 1, 'pennies': 1, 'nickel': 5, 'nickels': 5, 'dime': 10, 'dimes': 10, 'quarter': 25, 'quarters': 25}
_比58 = {'more': 1, 'farther': 1, 'further': 1, 'longer': 1, 'taller': 1, 'higher': 1, 'older': 1, 'heavier': 1, 'less': -1, 'fewer': -1, 'lesser': -1, 'shorter': -1, 'lower': -1, 'younger': -1, 'lighter': -1}
_比RX58 = '|'.join(_比58)

def _人(s):
    s = s.strip().lower()
    return re.sub('^the ', '', s)
_序58 = {'first', 'second', 'third', 'last', 'fourth'}
說法們 = ()
族 = {'價格等同找零': '合計句', '散件裝箱': '總量分配', '賣出反推件數': '合計句'}
觸發 = {'給出倒推': {'gave', 'gives', 'give'}, '起點倍差剩': {'as many', 'as much'}, '倍量取走百分比': {'as many'}, '全距倍最低': {'range'}, '正方形周長比較': {'perimeter'}, '加入後成分數': {'added', 'put', 'placed'}, '百分比補集反推': {'rest'}, '事件鏈58': {'doubled', 'double', 'tripled', 'increased', 'faster', 'slower', 'adds', 'added', 'adding', 'removes', 'removed', 'cleared', 'melted', 'another', 'quadrupled', 'original amount'}, '價格等同找零': {'same as'}, '補足總數': {'total'}, '散件裝箱': {'box', 'boxes'}, '賣出反推件數': {'some'}, '多項收入合計': {'earnings', 'earning'}, '次數票價合計': {'ticket'}, '率次量時間': {'per', 'every'}, '包內多出': {'extra'}, '賣出合計': {'some'}, '硬幣帳找剩': {'dimes', 'quarters', 'nickels', 'pennies', 'dime', 'quarter', 'nickel', 'penny'}, '起始錢倒推': {'change'}, '等比層合計': {'previous', 'below'}, '兩人兩項比較': {'but'}, '兩人差變化': {'more', 'fewer', 'less'}, '兩人帶買帳': {'brought'}, '群合加差': {'together'}, '倍高深度': {'depth'}, '差關係網58': {'more', 'fewer', 'less', 'lesser', 'farther', 'further', 'shorter', 'longer', 'taller'}, '倍數單步': {'times', 'twice', 'thrice'}, '總量扣部分': {'total', 'sums', 'three', 'of different', 'and'}, '比分差': {'lost by', 'won by', 'led by', 'won it by', 'lost it by'}}
