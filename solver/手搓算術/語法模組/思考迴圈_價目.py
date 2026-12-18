# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
from fractions import Fraction as F

def 開():
    return os.environ.get('思考迴圈_價目', '1') not in ('0', 'false', 'False')

def _T():
    import 思考迴圈 as T
    return T
問合樣 = re.compile('\\b(?:pay|pays|paid|cost|costs|spend|spends|spent|raise|raised|raises|make|makes|made|earn|earns|earned|collect|collects|collected|total|bill|charge|charged|worth|sales?)\\b', re.I)
問排 = re.compile('\\b(?:left|change|back|remain\\w*|each|per|more|less|fewer|save[sd]?|profit|after|average|percent|than|still|need|needs|owe|owes|discount|tip)\\b', re.I)
_單買 = re.compile('\\b(?:a|an|one)\\s+(?:[a-z\\-]+\\s+){0,3}?(?:of\\s+[a-z\\-]+\\s+)?(?:for|at|costs?|costing|is|was|that costs?)\\s*$', re.I)
_每 = re.compile('\\s*(?:each|apiece|a piece|per (?:one|item|piece)|for each)\\b', re.I)
_虛 = {'a', 'an', 'the', 'of', 'for', 'and', 'at', 'with', 'which', 'that', 'is', 'was', 'are', 'were', 'costs', 'cost', 'each', 'you', 'could', 'can', 'add', 'his', 'her', 'their', 'its', 'to', 'in', 'on', 'by', 'sold', 'sell', 'sells', 'bought', 'buy', 'buys', 'he', 'she', 'they', 'it', 'we', 'i', 'also', 'then', 'price', 'priced', 'charges', 'charge', 'dollars', 'dollar'}

def _詞(s):
    T = _T()
    return {T._單(w) or w for w in re.findall('[a-z][a-z\\-]*', s.lower()) if w not in _虛 and len(w) > 2}

def _件數格們(b, 主):
    T = _T()
    out = []
    for k, c in b.格.items():
        if c['來源'] != '題' or '/' in k[1] or k[1] in ('dollar', '分', 'percent') or c.get('合計'):
            continue
        if T._維(k[1]) not in (None, '個數'):
            continue
        if not (主 == '*' or 主.startswith('片語:') or T._同主(k[0], 主)):
            continue
        out.append(k)
    return out

def _件片(b, k):
    c = b.格[k]
    s = b.句文.get(c['句'], '')
    st = c.get('位', 0)
    m = re.match("\\S+\\s+((?:[A-Za-z\\-']+\\s*){1,6}?)(?=[,.;!?]|\\band\\b|$|\\d)", s[st:])
    return m.group(1) if m else c.get('片', '')

def _錢前(b, k):
    c = b.格[k]
    s = b.句文.get(c['句'], '')
    st = c.get('位', 0)
    前 = s[:st]
    m = list(re.finditer('\\$?\\d[\\d,]*(?:\\.\\d+)?', 前))
    if m:
        前 = 前[m[-1].end():]
    return 前

def 配(b, 主):
    T = _T()
    錢們 = [k for k, c in b.格.items() if c['來源'] == '題' and k[1] == 'dollar' and (not c.get('合計')) and (主 == '*' or 主.startswith('片語:') or T._同主(k[0], 主))]
    率們 = [k for k, c in b.格.items() if c['來源'] == '題' and k[1].startswith('dollar/')]
    件們 = _件數格們(b, 主)
    if not 件們 or not (錢們 or 率們):
        return None
    if any((c.get('向') == '起' for k, c in b.格.items() if k in 錢們)) or any((b.格[k].get('被取代') or b.格[k].get('百變') for k in 錢們)):
        return None
    for k in 錢們:
        if re.match('\\s*(?:in )?(?:total|altogether|in all|combined)\\b', b.格[k].get('後', '')) or re.search('\\b(?:total|discount|off|rebate|coupon|tax|tip|refund|change|budget|bill|saves?|saved)\\b[^$]*$', _錢前(b, k), re.I):
            return None
    for k in 件們:
        if k[1] in ('one', 'ones', 'time', 'kind', 'type') or re.search('\\b(?:left|remain\\w*|rest)\\b', _件片(b, k) + ' ' + b.格[k].get('後', ''), re.I):
            return None
    已 = set()
    對, 單, 率對 = ([], [], [])
    for rk in 率們:
        x = rk[1].split('/')[1]
        配到 = [k for k in 件們 if k[1] == x and k not in 已]
        if len(配到) != 1:
            return None
        for k in 配到:
            率對.append((rk, k))
            已.add(k)
    剩錢 = []
    for mk in sorted(錢們, key=lambda k: (b.格[k]['句'], b.格[k].get('位', 0))):
        c = b.格[mk]
        if _每.match(c.get('後', '')):
            前件 = [k for k in 件們 if b.格[k]['句'] == c['句'] and b.格[k].get('位', 0) < c.get('位', 0)]
            if 前件:
                k = max(前件, key=lambda k: b.格[k].get('位', 0))
                if k not in 已:
                    對.append((k, mk))
                    已.add(k)
                    continue
        剩錢.append(mk)
    for mk in 剩錢:
        前詞 = _詞(_錢前(b, mk))
        分 = []
        for k in 件們:
            if k in 已:
                continue
            件詞 = _詞(_件片(b, k)) | {k[1]}
            分.append((len(前詞 & 件詞), k))
        分.sort(key=lambda x: -x[0])
        if 分 and 分[0][0] > 0 and (len(分) == 1 or 分[1][0] < 分[0][0]):
            對.append((分[0][1], mk))
            已.add(分[0][1])
        elif _單買.search(_錢前(b, mk)) and (not 前詞 & {k[1] for k in 件們}):
            單.append(mk)
        else:
            return None
    if any((k not in 已 for k in 件們)):
        return None
    if len(對) + len(單) + len(率對) < 2 or not (對 or 率對):
        return None
    return (對, 單, 率對)

def _候_價目(b, 目):
    主, 單 = 目
    if not 開() or 單 != 'dollar' or getattr(b, '衍生', None) or (目 != b.目標):
        return
    q = b.問文
    if not 問合樣.search(q) or 問排.search(q):
        return
    r = 配(b, 主)
    if r is None:
        return
    對, 單買, 率對 = r
    需格 = [x for p in 對 for x in p] + 單買 + [x for p in 率對 for x in p]
    項 = [(b.格[k]['值'], k[1], b.格[mk]['值']) for k, mk in 對] + [(b.格[k]['值'], k[1], b.格[rk]['值']) for rk, k in 率對]
    單價 = [b.格[k]['值'] for k in 單買]
    yield {'需格': 需格, '需': [], '價目': (項, 單價), '單': 'dollar', '算': lambda 值們, 項=項, 單價=單價: sum((n * p for n, _, p in 項)) + sum(單價)}

def 說(b, 候, 值, P):
    T = _T()
    項, 單價 = 候['價目']
    分 = [f"{T._量說(n, u)} × {T._量說(p, 'dollar')} = {T._量說(n * p, 'dollar')}" for n, u, p in 項] + [f"one more item for {T._量說(p, 'dollar')}" for p in 單價]
    說_ = 'Price times count for each kind: ' + '; '.join(分) + f". Together that is {T._量說(值, 'dollar')}."
    讀 = ' '.join((f"{P} buys {T._量說(n, u)}. Each {u} costs {T._量說(p, 'dollar')}." for n, u, p in 項)) + ''.join((f" {P} also spends {T._量說(p, 'dollar')}." for p in 單價)) + f' How much money does {P} spend in total?'
    return (說_, 讀, 值)
_數字 = '\\d[\\d,]*(?:\\.\\d+)?'
_件詞 = ('one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve')
_停 = re.compile('\\b(?:percent|tax|discount|off|coupon|rebate|tip|refund|budget|saves?|saved|half|twice|double|triple|dozens?|quarters?|thirds?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?|cents?|hours?|days?|weeks?|months?|years?|every|times|daily|weekly|monthly|yearly|annually|(?:mon|tues|wednes|thurs|fri|satur|sun)days?)\\b|%|\\d/\\d', re.I)
_名段 = "(?P<x>(?:[a-z][a-z'-]*\\s+){0,3}?[a-z][a-z-]*(?:\\s+of\\s+(?:[a-z][a-z-]*\\s+){0,2}?[a-z][a-z-]*)?)"
_價動 = '(?:at|for|costing|that costs?|which costs?|priced at)'
_定動 = '(?:costs?|is|are|sells? for|is priced at|are priced at|goes for|go for)'
_件 = '(?P<n>\\d+|' + '|'.join(_件詞) + ')'

def 錢正規(s):
    s = re.sub('\\b(' + _數字 + ')-dollar\\b', '$\\1', s)
    return re.sub('\\b(' + _數字 + ') dollars?\\b', '$\\1', s)

def _片詞(x):
    T = _T()
    return {T._單(w) or w for w in re.findall('[a-z][a-z\\-]*', x.lower()) if w not in _虛 and w not in ('loose', 'single') and (len(w) > 1)}

def _件值(w):
    w = w.lower().replace(',', '')
    return F(_件詞.index(w) + 1) if w in _件詞 else F(w)

def _件們(s):
    s2 = re.sub('\\$' + _數字, lambda m: '#' * len(m.group(0)), s)
    return [(mm.start('n'), _件值(mm.group('n')), mm.group('x')) for mm in re.finditer('(?<![\\w$.#])' + _件 + '\\s+' + _名段 + '(?=\\s*(?:[,.;!?]|\\band\\b|\\bat\\b|\\bfor\\b|\\bin\\b|\\bto\\b|\\bfrom\\b|$))', s2, re.I)]

def 列(本, 問=''):
    if _停.search(本) or _停.search(問):
        return None
    本, 問 = (錢正規(本), 錢正規(問))
    if '$' in 問:
        return None
    項, 定, 用件 = ([], [], set())
    句們 = [s for s in re.split('(?<=[.!?;])\\s+', 本) if s.strip()]
    for si, s in enumerate(句們):
        前尾 = 0
        for m in re.finditer('\\$(' + _數字 + ')', s):
            p = F(m.group(1).replace(',', ''))
            後 = s[m.end():]
            每m = re.match('\\s*(?:each|apiece|a piece|per (?:one|item|piece)|for each(?: one)?)\\b', 後, re.I)
            if re.match('\\s*(?:more|less|cheaper|extra|off|than|higher|lower)\\b', 後, re.I) or re.search('\\b(?:kg|kilograms?|pounds?|grams?|liters?|ounces?|lbs?)\\b', s, re.I):
                return None
            句首 = 前尾 == 0
            段起 = 前尾
            段 = s[前尾:m.start()]
            前尾 = m.end() + (每m.end() if 每m else 0)
            if re.search('\\b(?:a|an|one)\\s*$', 段, re.I) and (not 每m):
                mx = re.match('\\s*' + _名段 + '(?=\\s*(?:[,.;!?]|\\band\\b|\\bwith\\b|\\bfor\\b|\\bat\\b|$))', 後, re.I)
                if not mx:
                    return None
                項.append((F(1), mx.group('x'), p))
                前尾 = m.end() + mx.end()
                continue
            mc = re.search('(?:^|[\\s,])' + _件 + '\\s+' + _名段 + '\\s+' + _價動 + '\\s*$', 段, re.I)
            if mc:
                if not 每m and mc.group('n').lower() == 'one':
                    項.append((F(1), mc.group('x'), p))
                    continue
                if not 每m:
                    return None
                項.append((_件值(mc.group('n')), mc.group('x'), p))
                用件.add((si, 段起 + mc.start('n')))
                continue
            md = re.fullmatch('\\s*(?:(?P<art>a|an|one|each|every)\\s+)?' + _名段 + '\\s+' + _定動 + '\\s*', 段, re.I)
            if md and 句首:
                定.append((md.group('x'), p, bool(md.group('art')), si))
                continue
            ms = re.search('\\b(?:sells?|sold|offers?|charges?)\\s+' + _名段 + '\\s+(?:for|at)\\s*$', 段, re.I)
            if ms and 每m:
                定.append((ms.group('x'), p, False, si))
                continue
            mn = re.fullmatch('\\s*,?\\s*(?:and\\s+)?(?:(?:a|an|each|every)\\s+)?' + _名段 + '\\s+(?:for|at|' + _定動 + ')\\s*', 段, re.I)
            if mn and 定 and (定[-1][3] == si) and (每m or re.search(_定動 + '\\s*$', 段, re.I)):
                定.append((mn.group('x'), p, False, si))
                continue
            m1 = re.search('\\b(?:a|an|one)\\s+' + _名段 + '\\s+' + _價動 + '\\s*$', 段, re.I)
            if m1 and (not 每m):
                項.append((F(1), m1.group('x'), p))
                continue
            return None
    剩件 = [(n, x) for si, s in enumerate(句們) for pos, n, x in _件們(s) if (si, pos) not in 用件] + [(n, x) for _, n, x in _件們(問)]
    剩件 = [(n, x) for n, x in 剩件 if not (n == 1 and any((q[0] == 1 and q[1] == x for q in 項)))]
    已用定 = set()
    for n, x in 剩件:
        詞 = _片詞(x)
        分 = sorted(((len(詞 & _片詞(d[0])), i) for i, d in enumerate(定)), reverse=True)
        if not 分 or 分[0][0] == 0 or (len(分) > 1 and 分[1][0] == 分[0][0]) or (分[0][1] in 已用定):
            return None
        已用定.add(分[0][1])
        項.append((n, x, 定[分[0][1]][1]))
    未配 = [i for i in range(len(定)) if i not in 已用定]
    if 未配:
        if len(未配) == 1 and (not 項) and 定[未配[0]][2]:
            項.append((F(1), 定[未配[0]][0], 定[未配[0]][1]))
        else:
            return None
    if not 項:
        return None
    錢筆 = len(re.findall('\\$' + _數字, 本))
    件筆 = sum((1 for n, _, _ in 項 if n != 1))
    數詞 = [w for w in _T()._數詞 if w != 'one']
    全 = len(re.findall('(?<![\\w.])\\$?' + _數字, 本 + ' ' + 問)) + sum((len(re.findall('\\b(?:' + '|'.join(數詞) + ')\\b', t, re.I)) for t in (本, 問)))
    if 全 != 錢筆 + 件筆:
        return None
    return 項

def _項說(項):
    T = _T()
    分 = [f"one {x.strip()} costs {T._量說(p, 'dollar')}" if n == 1 else f"{T._數字串(n)} {x.strip()} cost {T._數字串(n)} × {T._量說(p, 'dollar')} = {T._量說(n * p, 'dollar')}" for n, x, p in 項]
    合 = sum((n * p for n, _, p in 項))
    return (合, 'Price list: ' + '; '.join(分) + (f". Together {' + '.join((T._數字串(n * p) for n, _, p in 項))} = {T._量說(合, 'dollar')}." if len(項) > 1 else '.'))

def _切問(q):
    q = re.sub('\\b(Mr|Mrs|Ms|Dr|St|Jr)\\.\\s+', '\\1 ', q.strip())
    m = re.search('([^.!?]*\\?)\\s*$', q)
    return (q, '') if not m else (q[:m.start()].strip(), m.group(1).strip())
_收錢人 = '(?:the |a )?(?:cashier|clerk|shopkeeper|seller|vendor|store owner|shop owner|owner|salesperson)'
_付錢 = [re.compile('\\s*\\b(?:with|using) (?:a|an|one) \\$(?P<p>' + _數字 + ')(?: bill| note)?\\b', re.I), re.compile('(?:,?\\s*\\b(?:and|then)\\s+|\\b)(?:(?:he|she|they|[A-Z][a-z]+)\\s+)?(?:hands?|handed|handing|gives?|gave|giving|passes|passed|passing|pays?|paid|paying)\\s+' + _收錢人 + '\\s+(?:a |an |one )?\\$(?P<p>' + _數字 + ')(?: bill| note)?\\b', re.I), re.compile('(?:,?\\s*\\b(?:and|then)\\s+|\\b)(?:(?:he|she|they|[A-Z][a-z]+)\\s+)?(?:hands?|handed|handing|gives?|gave|giving|pays?|paid|paying|uses?|used|using)\\s+(?:over\\s+)?(?:a |an |one )\\$(?P<p>' + _數字 + ') (?:bill|note)\\b(?: to ' + _收錢人 + ')?', re.I)]
_非主 = {'The', 'A', 'An', 'Each', 'Every', 'There', 'It', 'One', 'Then', 'If', 'After', 'Before', 'Later', 'Next', 'Finally', 'At', 'In', 'On', 'For', 'With', 'This', 'That', 'These', 'Those', 'All', 'Both', 'Some', 'His', 'Her', 'Their', 'Its', 'Our', 'My'}

def _句主(s, 前):
    m = re.match('\\s*(?:(?:Then|Later|Next|Finally|After that),?\\s+)?([A-Z][a-z]+)\\b', s)
    if not m:
        return None
    w = m.group(1)
    if w in ('He', 'She', 'They'):
        return 前
    return None if w in _非主 else w

def _只留買方(本, 付者):
    if os.environ.get('思考迴圈_價目買方', '1') in ('0', 'false', 'False'):
        return 本
    句們 = [s for s in re.split('(?<=[.!?])\\s+', 本) if s.strip()]
    主們, 前 = ([], None)
    for s in 句們:
        p = _句主(s, 前)
        主們.append(p)
        前 = p or 前
    買方 = {p for p, s in zip(主們, 句們) if p and '$' in 錢正規(s) or (p and re.search('\\b(?:buys?|bought|orders?|ordered|gets?|got|purchases?|purchased)\\b', s))}
    if len(買方) <= 1:
        return 本
    if not 付者 or 付者 not in 買方:
        return None
    return ' '.join((s for p, s in zip(主們, 句們) if p is None or p == 付者))

def 多買方(q):
    if os.environ.get('思考迴圈_價目買方', '1') in ('0', 'false', 'False'):
        return set()
    本, 問 = _切問(q)
    if not 問 or re.search('\\b(?:together|in total|altogether|combined|both|they|them|their)\\b', 問, re.I):
        return set()
    句們 = [s for s in re.split('(?<=[.!?])\\s+', 本) if s.strip()]
    買方, 前 = (set(), None)
    for s in 句們:
        p = _句主(s, 前)
        前 = p or 前
        if p and re.search('\\b(?:buys?|bought|orders?|ordered|purchases?|purchased|pays?|paid|spends?|spent)\\b', s) and re.search('\\$|\\bdollars?\\b', s):
            買方.add(p)
    return 買方 if len(買方) >= 2 else set()

def 找零(q):
    if os.environ.get('思考迴圈_找零', '1') in ('0', 'false', 'False'):
        return None
    本, 問 = _切問(q)
    if not 問 or not re.search('\\b(?:change|back)\\b', 問, re.I) or re.search('\\d|\\$', 問):
        return None
    本 = 錢正規(本)
    本 = ' '.join((s for s in re.split('(?<=[.!?])\\s+', 本) if not re.fullmatch('\\s*There (?:is|was|are|were) no (?:sales )?tax[^.]*\\.\\s*', s, re.I)))
    命中 = []
    for pat in _付錢:
        命中 += [m for m in pat.finditer(本) if not any((m.start() < x.end() and x.start() < m.end() for x in 命中))]
    if len(命中) != 1:
        return None
    m = 命中[0]
    P = F(m.group('p').replace(',', ''))
    本2 = (本[:m.start()] + 本[m.end():]).strip()
    本2 = re.sub('(?:^|(?<=[.!?]))\\s*(?:(?:He|She|They|[A-Z][a-z]+)\\s+)?(?:pays?|paid)\\s*\\.', '', 本2).strip()
    本2 = re.sub('\\s+([.,])', '\\1', 本2)
    付者 = None
    for s in re.split('(?<=[.!?])\\s+', 本[:max(本.rfind('.', 0, m.start()), 本.rfind('!', 0, m.start())) + 1]):
        付者 = _句主(s, 付者) or 付者
    付者 = _句主(本[max(本.rfind('.', 0, m.start()), 本.rfind('!', 0, m.start())) + 1:m.end()].strip(), 付者)
    本2 = _只留買方(本2, 付者)
    if 本2 is None:
        return None
    項 = 列(本2)
    if not 項:
        return None
    合, 說 = _項說(項)
    v = P - 合
    if v < 0:
        return None
    T = _T()
    步 = [說, f"Paid {T._量說(P, 'dollar')}, so the change is {T._數字串(P)} − {T._數字串(合)} = {T._量說(v, 'dollar')}."]
    return {'答': v, '步': 步, '工具': ['價目清單（件數×單價）', '找零（付的錢－合計）'], '記': {'項': 項, '付': P}}

def _去持鈔(本):
    import 問句讀法
    d = 問句讀法.載().get('持鈔') or {}
    鈔 = '|'.join(map(re.escape, d.get('鈔詞') or []))
    帶 = '|'.join(map(re.escape, d.get('帶動詞') or []))
    if not 鈔:
        return 本
    件 = '(?:a|an|one|two|three|four|five|six|seven|eight|nine|ten|\\d+)'
    本 = re.sub('\\s*\\b(?:' + 帶 + ')\\s+' + 件 + '\\s+\\$' + _數字 + '\\s+(?:' + 鈔 + ')\\b', ' ', 本, flags=re.I) if 帶 else 本
    return re.sub('\\s*\\b' + 件 + '\\s+\\$' + _數字 + '\\s+(?:' + 鈔 + ')\\b', ' ', 本, flags=re.I)

def 多項合計(q):
    if os.environ.get('思考迴圈_多項價', '1') in ('0', 'false', 'False'):
        return None
    本, 問 = _切問(q)
    if not 問 or not 問合樣.search(問) or re.search('\\b(?:left|change|back|remain\\w*|each|per|more|less|fewer|save[sd]?|profit|average|percent|than|still|need|needs|owe|owes|discount|tip|one|a single)\\b', 問, re.I):
        return None
    if not re.search('\\b(?:how much|how many dollars|what (?:is|was) the (?:total )?(?:cost|price|amount)|in dollars)\\b', 問, re.I):
        return None
    本2 = _去持鈔(錢正規(本))
    項 = 列(本2, 問)
    if not 項 or len(項) < (1 if 本2 != 錢正規(本) else 2):
        return None
    合, 說 = _項說(項)
    return {'答': 合, '步': [說], '工具': ['價目清單（件數×單價）', '合計'], '記': {'項': 項}}

def 求(q):
    for f in (找零, 多項合計):
        try:
            x = f(q)
        except Exception:
            x = None
        if x:
            return x
    return None
