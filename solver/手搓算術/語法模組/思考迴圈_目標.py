# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
from fractions import Fraction as F
import 數詞 as _數詞表

def 開(名):
    return os.environ.get(名, '1') not in ('0', 'false', 'False')

def _T():
    import 思考迴圈 as T
    return T
_分母 = {'half': 2, 'halves': 2, 'third': 3, 'thirds': 3, 'quarter': 4, 'quarters': 4, 'fourth': 4, 'fourths': 4, 'fifth': 5, 'fifths': 5, 'sixth': 6, 'sixths': 6, 'seventh': 7, 'sevenths': 7, 'eighth': 8, 'eighths': 8, 'ninth': 9, 'ninths': 9, 'tenth': 10, 'tenths': 10}
_分子 = {**_數詞表.冠, **_數詞表.一到(9)}
_分樣 = re.compile("(?<![\\w/])(?:(?P<num>\\d+)/(?P<den>\\d+)|(?P<a>a|an|one|two|three|four|five|six|seven|eight|nine)[ \\-](?P<d>half|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)|(?P<h>half))\\b(?: of)?(?P<基> (?:what(?:(?:'s| is| was) left| remained| remains| (?:he|she|they|it) (?:had|has|have)(?: left)?(?: (?:on|after) (?:\\w+))?)|the rest|the remainder|the remaining(?: [a-z]+)?|them|it|his [a-z]+|her [a-z]+|their [a-z]+|its [a-z]+|the [a-z]+))?", re.I)
_週 = ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')

def 分數值(m):
    if m['num']:
        return F(int(m['num']), int(m['den']))
    if m['h']:
        return F(1, 2)
    d = _分母[m['d'].lower()]
    n = _分子[m['a'].lower()]
    if d == 2 and n != 1:
        return None
    return F(n, d)

def 讀分數(b, 句0, i, 主, 已用, 記):
    if not 開('思考迴圈_分數'):
        return
    T = _T()
    前分 = False
    for m in _分樣.finditer(句0):
        if m.start() in 已用 or any((p in 已用 for p in range(m.start(), m.end()))):
            continue
        後 = 句0[m.end():m.end() + 12].lower()
        if re.match('\\s*(?:as|an hour|a day|hour|day|mile|times|price|off|the price|\\$|\\d)', 後) and (not m['基']):
            continue
        v = 分數值(m)
        if v is None or not 0 < v < 1:
            continue
        基s = (m['基'] or '').strip().lower()
        物 = None
        if not 基s or 基s in ('them', 'it') or re.match('(?:his|her|their|its) ', 基s):
            基 = '前'
            if re.match('(?:his|her|their|its) ', 基s):
                物 = 基s.split()[1]
        elif re.match("the rest|the remainder|the remaining|what(?:'s| is| was) left|what remain|what (?:he|she|they|it) (?:had|has|have) left", 基s):
            基 = '前'
            mm = re.match('the remaining ([a-z]+)', 基s)
            物 = mm.group(1) if mm else None
        elif re.match('what (?:he|she|they|it) (?:had|has|have)', 基s):
            mt = re.search('(?:on|after) (\\w+)$', 基s)
            if mt and mt.group(1) in _週:
                基 = '時:' + mt.group(1)
            elif mt:
                continue
            else:
                基 = '前'
        elif 基s.startswith('the '):
            基 = '前'
            物 = 基s.split()[1]
            if 物 in ('money', 'cash'):
                物 = 'dollar'
        else:
            continue
        if 物 and 物 not in ('money', 'cash', 'dollar'):
            物 = T._單(物)
        elif 物 in ('money', 'cash'):
            物 = 'dollar'
        記(主, '分', v, m.start(), m.end())
        k = b.數[-1]['格']
        b.格[k].update(基=基, 物=物, 向=向(句0, m.start(), 主, 錢=物 == 'dollar'), 位=m.start())
        if 前分 and (not 基s):
            b.格[k]['向'] = None
        前分 = True
_出 = 'spent|spends?|spending|gave(?: away)?|gives?(?: away)?|giving|ate|eats?|eaten|used|uses?|lost|loses?|sold|sells?|donated|donates?|paid|pays?|drank|drinks?|broke|breaks?|threw(?: away)?|throws?(?: away)?|spilled|spills?|removed|removes?|withdrew|withdraws?|goes towards|go towards|went towards|is spent|was spent|put|puts|shredded|deleted|deletes?|discarded|discards?|delivered|delivers?'
_入 = 'bought|buys?|got|gets?|received|receives?|found|finds?|earned|earns?|picked|picks?|collected|collects?|won|wins?|added|adds?|gained|gains?|deposited|deposits?|saved|saves?|made|makes?|downloaded|downloads?|planted|plants?|gathered|gathers?|harvested|harvests?|baked|bakes?'
_起 = 'has|had|have|with|there (?:are|were|is|was)|contains?|contained|starts? with|started with|owns?|owned|holds?|held'
_動樣 = re.compile('\\b(?P<出>' + _出 + ')\\b|\\b(?P<入>' + _入 + ')\\b|\\b(?P<起>' + _起 + ')\\b', re.I)
_買 = re.compile('^(?:bought|buys?)$', re.I)
_賣 = re.compile('^(?:sold|sells?)$', re.I)

def 向(句0, 起, 主, 錢=False):
    pre = 句0[:起]
    if re.search('\\b(?:more|less|fewer) than\\s*\\$?$|\\bat (?:least|most)\\s*\\$?$|\\b(?:over|under|above|below)\\s*\\$?$', pre, re.I):
        return None
    if re.match('\\$?[\\d.,]+\\s*(?:[a-z\\-]+\\s+){0,2}(?:more|less|fewer)\\b', 句0[起:], re.I):
        return None
    if re.search('\\b(?:total|sums? up|in all|altogether|combined)\\b', 句0, re.I):
        return None
    if re.search('\\b(?:would|unless|since|if|could|should|wants? to|plans? to|hopes? to)\\b', 句0, re.I):
        return None
    cut = max(pre.rfind('. '), pre.rfind('; '))
    pre = pre[cut + 1:]
    if 開('思考迴圈_被動向'):
        if re.search('(?:^|[,;]\\s*(?:and|then|but|while)?\\s*|\\b(?:and|then)\\s+)$', pre.strip() + ' ' if pre.strip() else '', re.I) or not pre.strip():
            mp = re.match('(?:\\$?[\\d.,]+|\\d+/\\d+|(?:a|an|one|two|three|four|five)[ -](?:half|thirds?|quarters?|fourths?|fifths?|sixths?|eighths?|tenths?)|half)\\s+(?:of (?:them|it|the [a-z]+)\\s+)?(?:[a-z\\-]+\\s+){0,2}?(?:were|was|are|is|got|get|have been|has been|had been)\\s+(?:then\\s+|also\\s+|later\\s+)?([a-z]+)(?:\\s+(in|into|out|away|off|back|up))?\\b', 句0[起:], re.I)
            if mp:
                分, 副 = (mp.group(1).lower(), (mp.group(2) or '').lower())
                if 分 in ('added', 'delivered', 'brought', 'placed', 'packed', 'stocked', 'received', 'donated', 'planted', 'poured') or (分 in ('put', 'moved', 'loaded', 'dropped') and 副 in ('in', 'into')):
                    return '入'
                if 分 in ('removed', 'sold', 'eaten', 'used', 'lost', 'broken', 'stolen', 'spilled', 'discarded', 'dropped', 'destroyed', 'spent') or 副 in ('out', 'away', 'off'):
                    return '出'
                if '吸附·被動移出' in __import__('吸附')._詞典().get((分,), ()):
                    return '出'
                return None
    段 = re.split(',?\\s+(?:but|yet)\\s+', pre)[-1]
    import 英文拆接 as _EJ
    if re.search('(?<![\\w-])(?:' + _EJ.詞('未完成移轉') + ')(?![\\w-])', 段, re.I):
        return None
    if re.search('\\b(?:cost|costs|costing|priced at|is priced at|are priced at|worth)\\s*\\$?$', pre, re.I) and re.match('\\$?(?:[\\d.,]+|[a-z\\-]+)\\s*(?:dollars?\\s*)?(?:each|apiece|a piece|per)\\b', 句0[起:], re.I):
        return None
    ms = list(_動樣.finditer(pre))
    ms2 = [m for m in ms if re.search('\\bto\\s+$', pre[:m.start()], re.I) is None or re.search('\\b(?:have|has|had|need|needs|needed|want|wants|wanted|going|got|ought|decided|decides|plans?|planned|used|able)\\s+to\\s+$', pre[:m.start()], re.I)]
    if ms2 and len(ms2) < len(ms):
        ms = ms2
    if not ms:
        return None
    m = ms[-1]
    if 開('思考迴圈_子句繼承向'):
        子 = re.split(',\\s*(?:and\\s+)?(?:then\\s+)?|\\s+and then\\s+|;\\s*', pre)[-1]
        子起 = len(pre) - len(子)
        if m.start() < 子起 and re.search('\\b[a-z]{3,}(?:ed|s)\\b', 子):
            return None
    w = m.group(0).lower()
    if re.search('\\b(?:was|were|is|are|got|gets|get|has been|have been|had been)\\s+(?:then\\s+|also\\s+|later\\s+)?(?:given|paid|handed|sent|passed|lent|mailed|awarded|offered)\\s+(?:another\\s+|an extra\\s+|an additional\\s+)?\\$?$', pre, re.I):
        return '入'
    if m['出'] and 主 not in ('*', None) and re.match('gives?|gave|giving|hands?|handed|pass(?:es)?|passed|returns?|returned|sends?|sent', w) and re.match('\\$?[\\d.,]+\\s+(?:[a-z\\-]+\\s+){0,2}?(?:back\\s+)?to\\s+' + re.escape(主) + '\\b', 句0[起:]):
        return '入'
    if m['出'] and re.match('gives?|gave|giving', w):
        後 = pre[m.end():].lower()
        if re.match('\\s+(?:her|him|them|me|us)\\b', 後):
            if not (開('思考迴圈_起問') and re.match('\\s+her\\s+(?!(?:another|a|an|the|some|only|just|exactly|back|also|then|more|all|each|about|nearly|almost|over)\\b)[a-z]+(?:\\s+[a-z]+)?\\s+\\$?$', 後, re.I)):
                return '入'
    if 錢 and _買.match(w):
        return '出'
    if 錢 and _賣.match(w):
        return '入'
    if 錢 and w in ('put', 'puts'):
        return '出'
    if w in ('put', 'puts'):
        return None
    return '出' if m['出'] else '入' if m['入'] else '起'
_省動 = re.compile('\\b(?:' + _出 + '|' + _入 + ')\\s+(?:another\\s+|away\\s+|out\\s+|up\\s+)?$', re.I)

def 省略單位(b, 句0, 起, 主):
    if not 開('思考迴圈_目標'):
        return None
    if not _省動.search(句0[:起]):
        return None
    後 = 句0[起:]
    if not re.match('\\S+\\s*(?:of them|of it|\\.|,|$| to | and | on | for )', 後):
        return None
    單們 = {k[1] for k, c in b.格.items() if '/' not in k[1] and k[1] not in ('分',) and (k[0] == 主 or k[0] == '*' or 主 == '*') and (not c.get('群'))}
    單們 = {u for u in 單們 if _T()._維(u) is None}
    if not 單們 and 開('思考迴圈_十正規') and re.match('\\S+\\s+of them\\b', 後):
        單們 = {k[1].split('/')[1] for k in b.格 if k[1].startswith('dollar/')}
    return 單們.pop() if len(單們) == 1 else None

def 記時(b, i, 句0):
    ws = [w for w in _週 if re.search('\\b' + w + '\\b', 句0, re.I)]
    if ws:
        b.時點 = getattr(b, '時點', {})
        b.時點[i] = ws

def _問單(low):
    T = _T()
    m = re.search('\\bhow many (?:more |fewer |less )?(?P<np>[a-z][a-z\\- ]*)', low)
    if m:
        字 = m['np'].split()
        ws = []
        for w in 字:
            if w in T._停 or w in T._助 or w in ('left', 'remaining', 'still', 'now') or (w.endswith('ed') and ws):
                break
            ws.append(w)
            if len(ws) >= 3:
                break
        if not ws:
            mo = re.match('of (?:these|those|the|his|her|their) ([a-z]+)', m['np'])
            if mo and 開('思考迴圈_親屬'):
                return T._單(mo.group(1))
            return None
        if ws[-1] in ('dollars', 'dollar'):
            return 'dollar'
        return T._單(ws[-1])
    if re.search('\\bhow much (?:more |less )?(?:money|cash)\\b|\\bhow (?:many|much) dollars\\b', low):
        return 'dollar'
    if re.search('\\bhow much (?:more |less )?(?:did|does|do|will|would|has|have|had|is|was)\\b', low) and re.search('\\b(?:spend|spent|pay|paid|cost|earn|save|left|money)\\b', low):
        return 'dollar'
    return None

def 讀目標(b, s, 問主, low):
    if not 開('思考迴圈_目標'):
        return None
    if re.search('\\bcents?\\b|\\bin (?:a|one|\\d+|two|three|four) (?:years?|months?|weeks?|days?)\\b|\\bper\\b|\\bevery\\b|\\beach (?:day|week|month|year)\\b', low) or re.search('\\b(?:every|daily|weekly|monthly|yearly|annually|mondays|tuesdays|wednesdays|thursdays|fridays|saturdays|sundays)\\b', b.全文, re.I):
        return None
    if re.search('\\b(?:exceed(?:ed|s)?|surpass(?:ed|es)?|beat|f[ae]ll short of|short of|over|under|above|below|more than|fewer than|less than|miss(?:ed)?)\\b[^?]*\\b(?:plan|plans|planned|goal|goals|target|targets|quota|budget|expect(?:ed|ation)s?|estimate)\\b', low):
        return None
    單 = _問單(low)
    if 單 is None and 開('思考迴圈_所求') and re.search('\\bhow much,? in dollars,?\\b', low):
        單 = 'dollar'
        low = re.sub('\\bhow much,? in dollars,?', 'how much money', low)
    if 開('思考迴圈_平均') and re.search('\\baverage\\b', low) and (not re.search('\\b(?:than|more|fewer|less|speed|rate|pace|percent|percentage|time|times|left|after|before|need|needs|cost|price)\\b', low)):
        mu = re.search('\\baverage (?:number|amount) of ([a-z]+)', low)
        單2 = _T()._單(mu.group(1)) if mu else 單
        mn = re.search('\\b(?:the |all )?(\\w+) of them\\b', low)
        if 單2:
            return {'種': '均', '主': '*', '單': 單2, '群數': mn.group(1) if mn else None}
    m = re.search("\\bhow (?:many|much) (?P<d>more|fewer|less)\\b(?P<mid>.*?)\\bthan (?P<b>[a-z][a-z ']*?)(?:\\s+(?:does|did|do|has|have|had|is|was|will))?\\s*(?:\\?|$|,|\\s(?:in|at|on|after|now)\\b)", low)
    if m:
        bb = m['b'].strip()
        T = _T()
        mr = re.fullmatch('(?:his|her|their) (' + T._親屬 + ')', bb)
        if mr and 開('思考迴圈_親屬'):
            A = [w for w in re.findall('\\b([A-Z][a-z]+)\\b', s[:s.lower().find('than ')]) if w not in T._非名]
            if len(set(A)) == 1:
                return {'種': '差', '主': A[0], 'b': T.親名(mr.group(1)), '單': 單, '向': m['d']}
        ma = re.fullmatch('(?:was |is |were |are )?the average(?: number| amount)?(?: of [a-z]+)?(?: [a-z]+)*?(?: (?:for|of|among|by) (?:the |all )?(?P<n>[a-z]+|\\d+) of them| (?:for|of|among|by) (?:all of )?them)?', bb)
        if ma and 開('思考迴圈_平均'):
            A = [w for w in re.findall('\\b([A-Z][a-z]+)\\b', s[:s.lower().find('than ')]) if w not in T._非名]
            if len(set(A)) == 1:
                return {'種': '差', '主': A[0], 'b': '平均', '單': 單, '向': m['d'], '群數': ma['n']}
        S = re.search('\\bthan ([A-Z][a-z]+)', s)
        if S and S.group(1).lower() == bb.split()[0]:
            A = [w for w in re.findall('\\b([A-Z][a-z]+)\\b', s[:S.start()]) if w not in _T()._非名]
            mr2 = re.search('\\b(?:his|her|their) (' + T._親屬 + ')\\b', s[:S.start()]) if not A and 開('思考迴圈_親屬') else None
            if mr2:
                A = [T.親名(mr2.group(1))]
            if len(set(A)) != 1:
                return None
            return {'種': '差', '主': A[0], 'b': S.group(1), '單': 單, '向': m['d']}
        return None
    if re.search('\\bhow (?:many|much) (?:more|fewer|less)\\b', low):
        return _缺額(b, 問主, low, 單)
    if re.search('\\b(?:spend|spent)\\b', low) and 單 == 'dollar' or re.search('\\bhow much (?:money )?(?:did|does|do|will|would) .*\\b(?:spend|spent)\\b', low):
        if re.search('\\b(?:left|remain\\w*|still|more|less|save[ds]?|each|per|average)\\b', low):
            return None
        return {'種': '花', '主': 問主, '單': 'dollar'}
    時 = None
    for w in _週:
        if re.search('\\b(?:on|by|after) ' + w + '\\b', low):
            時 = w
    if re.search('\\b(?:left|remain(?:s|ed|ing)?|still|now|end up|at the end|remainder)\\b', low) or 時:
        if re.search('\\b(?:old|older|age|years? old|average|percent|percentage|fraction|how long|how far|how fast|time|times|change)\\b', low):
            return None
        if re.search('\\bleft (?:for|to|the|home|school|work|in the morning|at)\\b', low):
            return None
        if re.search('\\b(?:more|less|fewer|after|before|than|need|needs|spend|spent|save[ds]?|profit|each|per|total|altogether|in all)\\b', low):
            return None
        return {'種': '剩', '主': 問主, '單': 單, '時': 時}
    return None
_需樣 = re.compile('\\b(?:needs?|needed|wants?|wanted|costs?|goal|requires?|required|calls? for|has to|have to|must|target|aims?|is saving (?:up )?for|saving up for)\\b', re.I)

def _缺額(b, 問主, low, 單):
    if not 開('思考迴圈_缺額'):
        return None
    if not re.search('\\b(?:need|needs|must|have to|has to|should|still)\\b', low):
        return None
    if re.search('\\b(?:than|compared|per|each|every|expensive|times|percent|percentage|average|longer|older|faster)\\b', low):
        return None
    if 單 is None and re.search('\\bhow much more\\b', low) and any((k[1] == 'dollar' for k in b.格)):
        單 = 'dollar'
    return {'種': '缺', '主': 問主, '單': 單}

def _求缺(想, b, 主, 單):
    T = _T()
    格們 = [(k, c) for k, c in b.格.items() if c['來源'] == '題' and k[1] == 單 and _屬(k, 主) and (not c.get('合計'))]
    mo = re.search('\\bhow (?:many|much) more [a-z ]*?\\bof ([a-z]+)', b.問文.lower())
    if mo:
        格們 = [(k, c) for k, c in 格們 if re.search('\\b' + re.escape(mo.group(1)[:max(3, len(mo.group(1)) - 1)]), c.get('片', ''))]
    需們 = [k for k, c in 格們 if _需樣.search(c.get('片', ''))]
    需句 = {b.格[k]['句'] for k in 需們}
    有們 = [k for k, c in 格們 if k not in 需們 and c['句'] not in 需句]
    if not 需們:
        return None
    if len(需們) == 1:
        目值 = b.格[需們[0]]['值']
    elif all((re.search('\\bcosts?\\b', b.格[k].get('片', '')) for k in 需們)):
        目值 = sum((b.格[k]['值'] for k in 需們))
    else:
        return None
    P = 主 if 主 != '*' and (not 主.startswith('片語:')) else 'They'
    if 有們:
        有值 = sum((-b.格[k]['值'] if b.格[k].get('向') == '出' else b.格[k]['值'] for k in 有們))
        想.用.update(有們)
        有說 = ' + '.join((T._量說(b.格[k]['值'], 單) for k in 有們))
    else:
        想.跳頂 = 需們[0] if len(需們) == 1 else None
        try:
            有值 = 想.求((主, 單))
        finally:
            想.跳頂 = None
        if 有值 is None:
            return None
        有說 = T._量說(有值, 單)
    想.用.update(需們)
    缺 = 目值 - 有值
    if 缺 <= 0:
        return None
    需說 = ' + '.join((T._量說(b.格[k]['值'], 單) for k in 需們)) + (f' = {T._量說(目值, 單)}' if len(需們) > 1 else '')
    有說 = 有說 + (f' = {T._量說(有值, 單)}' if 有們 and len(有們) > 1 else '')
    想.步.append(T._它們(f'{P} needs {需說} and already has {有說}, so {P} still needs {T._量說(目值, 單)} − {T._量說(有值, 單)} = {T._量說(缺, 單)}.'))
    想.工具.append('缺額（目標－已有）')
    問 = f'How much more money does {P} need?' if 單 == 'dollar' else f'How many more {T._複(單)} does {P} need?'
    讀題 = T._它們(f'{P} needs {T._量說(目值, 單)}. {P} has {T._量說(有值, 單)}. {問}')
    判 = '未讀回'
    if 想.讀回:
        got = 想.讀回(讀題)
        判 = '讀不出' if got is None else '一致' if F(got) == F(缺) else f'不一致（讀回 {got}）'
    想.讀回帳.append({'句': 想.步[-1], '讀回題': 讀題, '判': 判})
    if 判.startswith('不一致'):
        return None
    return 缺
_錢詞 = {'money', 'cash', 'value', 'cost', 'costs', 'price', 'bill', 'salary', 'earnings', 'earning', 'pay', 'payment', 'payments', 'expenses', 'expense', 'income', 'profit', 'revenue', 'budget', 'fee', 'fees', 'wage', 'wages', 'worth', 'savings', 'rent', 'fare', 'tip', 'tips', 'charge', 'sales', 'debt', 'allowance', 'spending', 'dollars', 'dollar', 'sum'}
_維詞 = {'weight': ('重量英制', '重量公制'), 'distance': ('長度英制', '長度公制'), 'length': ('長度英制', '長度公制'), 'height': ('長度英制', '長度公制'), 'time': ('時間',), 'duration': ('時間',), 'volume': ('容量英制', '容量公制'), 'capacity': ('容量英制', '容量公制')}
_泛物 = {'items', 'item', 'things', 'thing', 'objects', 'object', 'pieces'}
_錢動 = re.compile('\\bhow much (?:\\w+ ){0,4}?(?:earn|earns|earned|pay|pays|paid|cost|costs|charge|charges|charged|save|saves|saved|owe|owes|owed|raise|raises|raised|collect|collects|collected|make|makes|made)\\b')
_形容 = {'total', 'combined', 'overall', 'final', 'new', 'current', 'entire', 'whole', 'full', 'original', 'monthly', 'weekly', 'daily', 'yearly', 'annual', 'net', 'exact', 'actual', 'single'}
_命令 = '(?:calculate|find|determine|compute|work out|figure out)'

def 命令問句(s):
    return bool(re.search('(?:^|,\\s*|\\band\\s+)' + _命令 + '\\b', s.strip(), re.I))

def _名詞頭(low):
    if re.search('\\b(?:length|amount|period|span) of time\\b', low):
        return ['time']
    m = re.search('\\b(?:number|count|amount|quantity) of (?:the |all (?:the )?|his |her |their )?(?P<np>[a-z][a-z\\- ]*)', low)
    if not m:
        m = re.search('\\b(?:' + _命令 + "|what(?:'s| is| was| are| were| will be| would be| should be))\\s+(?:the |his |her |their |its |[a-z]+'s )?(?P<np>[a-z][a-z\\- ]*)", low)
    if not m:
        m = re.search('\\bhow much (?P<np>[a-z][a-z\\- ]*)', low)
    if not m:
        return None
    T = _T()
    ws = []
    for w in m['np'].split():
        if w in _形容 and (not ws):
            continue
        if w in T._停 or w in T._助 or (ws and (w.endswith('ed') or w in T._不規則動)):
            break
        ws.append(w)
        if len(ws) >= 3:
            break
    return ws

def _格單們(b):
    out = set()
    for k, c in b.格.items():
        if c['來源'] != '題':
            continue
        for u in k[1].split('/'):
            if u != '分':
                out.add(u)
    return out

def 推單位(b, low):
    if not 開('思考迴圈_所求'):
        return (None, None)
    T = _T()
    單們 = _格單們(b)
    可數 = sorted((u for u in 單們 if T._維(u) is None and u != 'dollar'))

    def 維找(維們, 說):
        mi = re.search('\\bin (?P<u>[a-z]+)\\s*\\??\\s*$|\\(in (?P<u2>[a-z]+)\\)', low)
        if mi:
            u = T._單(mi['u'] or mi['u2'])
            if T._維(u) in 維們:
                return (u, 說 + f'（問句指定 in {u}）')
        us = sorted((u for u in 單們 if T._維(u) in 維們))
        return (us[0], 說) if len(us) == 1 else (None, None)
    for mi in re.finditer('(?:^|[^\\w\\s]|\\b[a-z]+)\\s*\\(?\\bin (?P<u>[a-z]+)\\b', low):
        前字 = low[:mi.start('u') - 3].split()[-1:] or ['']
        if re.fullmatch('\\d[\\d,.]*|a|an|the|those|these|that|this|his|her|their|its|one|two|three|four|five|six|seven|eight|nine|ten', 前字[0]):
            continue
        u = 'dollar' if mi['u'] in ('dollars', 'dollar') else T._單(mi['u'])
        if u == 'dollar' and 'dollar' in 單們:
            return ('dollar', '問句寫明 in dollars')
        if T._維(u) is not None and u != 'dollar' and any((T._維(x) == T._維(u) for x in 單們)):
            return (u, f"問句寫明 in {mi['u']}（題中有同維度的量）")
    try:
        import 英文讀解_問句單位 as Q
        ws = _名詞頭(low) or []
        if ws:
            u = Q.問句單位對齊(' '.join(ws), tuple(sorted(單們))) if Q.開() else None
            if u and u in 單們:
                return (u, f"問句名詞 {' '.join(ws)} 對回題中的 {u}（共用問句單位對齊）")
    except Exception:
        pass
    mo = re.search('\\bhow many of (?:the|those|these|his|her|their|its) (?P<w>[a-z]+)', low)
    for 頭 in [mo['w']] if mo else list(reversed(_名詞頭(low) or [])):
        if 頭 in _錢詞 and 'dollar' in 單們:
            return ('dollar', f'問句名詞 {頭} 是錢（對回題中的 $）')
        if 頭 in _維詞:
            u, 說 = 維找(_維詞[頭], f"問句名詞 {頭} 是 {'/'.join(_維詞[頭])}")
            if u:
                return (u, 說)
        if 頭 in _泛物 and len(可數) == 1:
            return (可數[0], f'問句名詞 {頭} 是上位詞（題中唯一的可數物 {可數[0]}）')
        u = T._單(頭)
        if u in 單們:
            return (u, f'問句名詞 {頭} 對回題中的 {u}')
        us = {k[1] for k, c in b.格.items() if c['來源'] == '題' and '/' not in k[1] and (k[1] != '分') and re.search('\\b\\d[\\d,.]*\\s+[a-z\\-]+(?: [a-z\\-]+)? of (?:\\w+ )?' + re.escape(頭[:max(3, len(頭) - 1)]), c.get('片', ''))}
        if len(us) == 1:
            u = us.pop()
            return (u, f'問句名詞 {頭} 對回題中的 {u} of {頭}')
        if T._維(u) is not None:
            u2, 說 = 維找((T._維(u),), f'問句單位 {頭}')
            if u2:
                return (u, f'問句單位 {頭}（題中同維度 {u2}，交換算）')
    if _錢動.search(low) and 'dollar' in 單們:
        return ('dollar', 'how much＋錢動詞（earn／pay／cost…）＝錢')
    if re.search('\\bhow much (?:\\w+ ){0,4}?weigh', low):
        u, 說 = 維找(('重量英制', '重量公制'), 'how much … weigh ＝重量')
        if u:
            return (u, 說)
    if re.search('\\bhow many (?:does|did|do|will|would|can|could|are|were|is|was|has|have|had|of them)\\b', low) and 可數:
        if len(可數) == 1:
            return (可數[0], f'how many 沒名詞 → 題中唯一的可數物 {可數[0]}')
        末 = [(c['句'], c.get('位', 0), k[1]) for k, c in b.格.items() if c['來源'] == '題' and '/' not in k[1] and (k[1] in 可數)]
        if 末:
            u = max(末)[2]
            return (u, f'how many 沒名詞 → 最後一句的物 {u}')
    return (None, None)

def 補目標(b):
    if getattr(b, '待推', False) and b.目標 and (not b.目標[1]):
        u, 說 = 推單位(b, b.問文.lower())
        if u:
            b.目標 = (b.目標[0], u)
            b.所求說 = 說
    g = getattr(b, '衍生', None)
    if not g:
        return
    if g.get('單') is None:
        T = _T()
        單們 = {k[1] for k, c in b.格.items() if '/' not in k[1] and k[1] != '分' and (c['來源'] == '題') and (_T()._維(k[1]) is None)}
        if len(單們) == 1:
            g['單'] = 單們.pop()
    if g.get('單'):
        b.目標 = (b.目標[0] if b.目標 else '*', g['單'])

def _屬(k, 主):
    return k[0] == 主 or k[0] == '*' or 主 == '*'

def _買們(b, 主):
    out, 配 = ([], set())
    for k, c in b.格.items():
        if c['來源'] != '題' or '/' in k[1] or k[1] in ('dollar', '分') or (not _屬(k, 主)) or (c.get('向') != '入'):
            continue
        價 = [rk for rk, rc in b.格.items() if rk[1] == f'dollar/{k[1]}' and rc['來源'] == '題']
        if not 價:
            價 = [rk for rk, rc in b.格.items() if rk[1] == 'dollar' and rc['句'] == c['句'] and (rc['位'] > c['位']) and re.match('\\s*(?:each|apiece|a piece|per (?:one|item|piece))\\b', rc.get('後', ''))]
            價 = [min(價, key=lambda rk: b.格[rk]['位'])] if 價 else []
            if 價 and any((oc['句'] == c['句'] and c['位'] < oc['位'] < b.格[價[0]]['位'] and ('/' not in ok[1]) and (ok[1] not in ('dollar', '分')) for ok, oc in b.格.items() if oc['來源'] == '題')):
                價 = []
        if len(價) == 1 and 價[0] not in 配:
            out.append((k, 價[0]))
            配.add(價[0])
    return out

def 時序帳(b, 主, 單, 至=None):
    T = _T()
    事件 = []
    買 = _買們(b, 主) if 單 == 'dollar' else []
    價格 = {pk for _, pk in 買}
    for k, c in b.格.items():
        if c['來源'] != '題' or not _屬(k, 主) or k in 價格:
            continue
        if c.get('百反') and k[1] == 單:
            return None
        if k[1] == 單 and '/' not in 單 and c.get('百變'):
            事件.append((c['句'], c.get('位', 0), '百', k))
        elif k[1] == 單 and '/' not in 單:
            事件.append((c['句'], c.get('位', 0), '量', k))
        elif k[1] == '分' and c.get('物') in (單, None):
            事件.append((c['句'], c.get('位', 0), '分', k))
    for ck, pk in 買:
        事件.append((b.格[ck]['句'], b.格[ck].get('位', 0), '買', (ck, pk)))
    for w in getattr(b, '倍事', []):
        if w['單'] == 單 and (w['主'] in (主, '*') or 主 == '*' or w['主'] is None):
            事件.append((w['句'], w['位'], '倍', w))
    if len(事件) < 2:
        return None
    事件.sort(key=lambda x: (x[0], x[1]))
    if 事件[0][2] != '量':
        return None
    當 = None
    原 = None
    時值 = {}
    用 = []
    步 = []
    讀 = []
    P = 主 if 主 not in ('*',) and (not 主.startswith('片語:')) else 'They'
    for n, (句, 位, 種, k) in enumerate(事件):
        if 種 == '量':
            c = b.格[k]
            v = c['值']
            向_ = c.get('向')
            if n == 0:
                if 向_ == '出':
                    return None
                當 = 原 = v
                步.append(f'{P} starts with {T._量說(v, 單)}.')
                讀.append(f'{P} has {T._量說(v, 單)}.')
            elif 向_ == '出' and c.get('移轉'):
                當 -= v
                步.append(f'{T._量說(v, 單)} are taken away from the group, so {T._量說(當, 單)} remain.')
                讀.append(_讀出(P, v, 單))
            elif 向_ == '出':
                當 -= v
                步.append(f"{P} {('spends' if 單 == 'dollar' else 'uses up')} {T._量說(v, 單)}, so {T._量說(當, 單)} remain.")
                讀.append(_讀出(P, v, 單))
            elif 向_ == '入':
                當 += v
                步.append(f'{P} gets {T._量說(v, 單)} more, so {P} has {T._量說(當, 單)}.')
                讀.append(f'{P} gets {T._量說(v, 單)} more.')
            else:
                return None
            用.append(k)
        elif 種 == '百':
            if n == 0:
                return None
            kk = b.格[k]['百變']
            新 = 當 * kk
            步.append(f"{P} {('gains' if kk > 1 else 'loses')} {T._數字串(abs(kk - 1) * 100)}% of the {T._量說(當, 單)} at that point: {T._數字串(當)} × {T._數字串(kk)} = {T._量說(新, 單)}.")
            讀.append(_讀出(P, 當 - 新, 單) if 新 < 當 else f'{P} gets {T._量說(新 - 當, 單)} more.')
            當 = 新
            用.append(k)
        elif 種 == '倍':
            if n == 0:
                return None
            新 = 當 * k['k']
            步.append(f"{P} {(k['字'].lower().rstrip('d').rstrip('e') + 'es' if not k['字'].lower().endswith('s') else k['字'].lower())} the {T._量說(當, 單)}: {T._數字串(當)} × {T._數字串(k['k'])} = {T._量說(新, 單)}.")
            讀.append(f'{P} gets {T._量說(新 - 當, 單)} more.')
            當 = 新
        elif 種 == '買':
            ck, pk = k
            v = b.格[ck]['值'] * b.格[pk]['值']
            當 -= v
            用 += [ck, pk]
            步.append(f"{P} buys {T._量說(b.格[ck]['值'], ck[1])} at {T._量說(b.格[pk]['值'], 'dollar')} each = {T._量說(v, 單)}, so {T._量說(當, 單)} remain.")
            讀.append(_讀出(P, v, 單))
        else:
            c = b.格[k]
            基 = c.get('基', '前')
            if 基.startswith('時:'):
                ix = [i for i, ws in getattr(b, '時點', {}).items() if 基[2:] in ws and i < 句]
                if not ix or max(ix) not in 時值:
                    return None
                基值 = 時值[max(ix)]
                基說 = f'what {P} had on {基[2:].title()} ({T._量說(基值, 單)})'
            else:
                基值 = 當
                基說 = f'the {T._量說(基值, 單)} {P} has at that point'
            amt = c['值'] * 基值
            if c.get('向') == '出':
                當 -= amt
                步.append(f"{P} gives up {T._數字串(c['值'])} of {基說}: {T._數字串(c['值'])} × {T._數字串(基值)} = {T._數字串(amt)}, so {T._量說(當, 單)} remain.")
                讀.append(_讀出(P, amt, 單))
            elif c.get('向') == '入':
                當 += amt
                步.append(f"{P} gets {T._數字串(c['值'])} of {基說}: {T._數字串(c['值'])} × {T._數字串(基值)} = {T._數字串(amt)}, so {P} has {T._量說(當, 單)}.")
                讀.append(f'{P} gets {T._量說(amt, 單)} more.')
            else:
                return None
            用.append(k)
        if 當 < 0:
            return None
        if T._維(單) is None and 單 != 'dollar' and (F(當).denominator != 1):
            return None
        時值[句] = 當
    b.末時序 = {'主': 主, '單': 單, '事件': list(事件), '至': 至}
    問 = f'How much money does {P} have left?' if 單 == 'dollar' else f'How many {T._複(單)} does {P} have left?'
    讀題 = T._它們(' '.join(讀) + ' ' + 問)
    if 至 is not None:
        前 = [i for i in 時值 if i <= 至]
        if not 前:
            return None
        return (時值[max(前)], 用, 步, 讀題)
    return (當, 用, 步, 讀題)

def _讀出(P, v, 單):
    T = _T()
    return f'{P} spends {T._量說(v, 單)}.' if 單 == 'dollar' else f'{P} gives away {T._量說(v, 單)}.'

def _問動們(b, 單):
    T = _T()
    low = b.問文.lower()
    return {w for w in re.findall('[a-z]{3,}', low) if w not in T._停 and w not in T._助 and (w not in ('how', 'many', 'much', 'more', 'fewer', 'less', 'these', 'those', 'than')) and (T._單(w) != 單) and (w.capitalize() not in b.人) and (not re.fullmatch(T._親屬, w))}

def 部分(想, b, p, 單):
    if not 開('思考迴圈_親屬'):
        return None
    T = _T()
    動們 = _問動們(b, 單)
    分們 = [(k, c) for k, c in b.格.items() if k[1] == '分' and k[0] == p and (c.get('基') == '前') and (c.get('物') in (單, None)) and 動們 & set(re.findall('[a-z]{3,}', b.句文.get(c['句'], '').lower()))]
    if len(分們) != 1:
        return None
    fk, fc = 分們[0]
    基們 = [(k, c) for k, c in b.格.items() if c['來源'] == '題' and k[1] == 單 and (not c.get('被取代')) and ((c['句'], c.get('位', 0)) < (fc['句'], fc.get('位', 0)))]
    if not 基們:
        return None
    bk, bc = max(基們, key=lambda kc: (kc[1]['句'], kc[1].get('位', 0)))
    v = fc['值'] * bc['值']
    if T._維(單) is None and 單 != 'dollar' and (F(v).denominator != 1):
        return None
    想.用.update([fk, bk])
    pn = f'his {p.lower()}' if re.fullmatch(T._親屬, p.lower()) else p
    動 = sorted(動們 & set(re.findall('[a-z]{3,}', b.句文.get(fc['句'], '').lower())), key=lambda w: (not w.endswith('ed'), w))[0]
    想.步.append(f"{pn[0].upper() + pn[1:]} {動} {T._數字串(fc['值'])} of the {T._量說(bc['值'], 單)}: {T._數字串(fc['值'])} × {T._數字串(bc['值'])} = {T._量說(v, 單)}.")
    想.工具.append('部分（分數×基準）')
    return v
_起問樣 = re.compile('\\bhow (?:much|many)\\b.*?\\b(?:(?:start|started|starts|begin|began|begins) (?:out )?with|(?:have|had) (?:at first|in the beginning|originally|initially|at the start|to begin with|to start with)|(?:originally|initially) (?:have|had))\\b')

def 起問(b, low, 問主):
    if not 開('思考迴圈_起問') or not _起問樣.search(low):
        return None
    if re.search('\\b(?:more|less|fewer|than|each|per|every|average|percent|times)\\b', low):
        return None
    單 = _問單(low)
    if 單 is None and re.search('\\bhow much\\b', low) and any((k[1] == 'dollar' for k in b.格)):
        單 = 'dollar'
    return {'種': '起', '主': 問主, '單': 單}

def _求起(想, b, 主, 單):
    T = _T()
    買 = _買們(b, 主) if 單 == 'dollar' else []
    價格 = {pk for _, pk in 買}
    件 = {ck for ck, _ in 買}
    末, 事 = ([], [])
    for k, c in b.格.items():
        if c['來源'] != '題' or not _屬(k, 主) or k in 價格 or (k in 件):
            continue
        if k[1] == 單 and re.search('\\b(?:remaining|left|leftover|left over|remains?)\\b', c.get('片', '')):
            末.append(k)
        elif k[1] == 單:
            事.append(k)
        elif k[1] == '分' and c.get('物') in (單, None):
            return None
    if len(末) != 1 or not (事 or 買):
        return None
    if b.格[末[0]]['句'] < max([b.格[k]['句'] for k in 事] + [b.格[ck]['句'] for ck, _ in 買]):
        return None
    v = b.格[末[0]]['值']
    項 = []
    for k in 事:
        c = b.格[k]
        if c.get('向') == '出':
            v += c['值']
            項.append(f"+ {T._量說(c['值'], 單)} {('spent' if 單 == 'dollar' else 'given away')}")
        elif c.get('向') == '入':
            v -= c['值']
            項.append(f"− {T._量說(c['值'], 單)} received")
        else:
            return None
    for ck, pk in 買:
        x = b.格[ck]['值'] * b.格[pk]['值']
        v += x
        項.append(f"+ {T._數字串(b.格[ck]['值'])} {T._複(ck[1])} × {T._量說(b.格[pk]['值'], 'dollar')} = {T._量說(x, 'dollar')}")
    if v <= 0:
        return None
    P = 主 if 主 not in ('*',) and (not 主.startswith('片語:')) else 'They'
    想.用.update(事 + 末 + [x for 對 in 買 for x in 對])
    想.步.append(f"Working backward: {P} ends with {T._量說(b.格[末[0]]['值'], 單)}; adding back what went out and taking away what came in: {T._數字串(b.格[末[0]]['值'])} " + ' '.join(項) + f' → {T._量說(v, 單)} at the start.')
    想.工具.append('時序帳倒推（起）')
    return v
_時字 = {'last', 'next', 'this', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'week', 'weekend', 'day', 'days', 'month', 'year', 'morning', 'afternoon', 'evening', 'night', 'today', 'yesterday', 'tomorrow', 'first', 'second', 'third', 'total', 'class', 'school', 'there'}

def 部分問(想, b):
    if not 開('思考迴圈_部分問') or not b.目標 or (not b.目標[1]) or ('/' in b.目標[1]):
        return None
    p, 單 = b.目標
    動們 = {w for w in _問動們(b, 單) if w not in _時字}
    if not 動們:
        return None
    分們 = [c for k, c in b.格.items() if k[1] == '分' and c.get('基') == '前' and (c.get('物') in (單, None)) and 動們 & set(re.findall('[a-z]{3,}', b.句文.get(c['句'], '').lower()))]
    if len(分們) != 1 or getattr(b, '剩類', None):
        return None
    fc0 = 分們[0]
    if fc0.get('物') != 單:
        前們 = [(k, c) for k, c in b.格.items() if c['來源'] == '題' and c['句'] in (fc0['句'], fc0['句'] - 1) and ((c['句'], c.get('位', 0)) < (fc0['句'], fc0.get('位', 0))) and (k[1] != '分')]
        if not 前們 or max(前們, key=lambda kc: (kc[1]['句'], kc[1].get('位', 0)))[0][1] != 單:
            return None
    其他 = [c for k, c in b.格.items() if c['來源'] == '題' and k[1] == 單 and (c['句'] != 分們[0]['句'])]
    if not 其他 or any((動們 & set(re.findall('[a-z]{3,}', b.句文.get(c['句'], '').lower())) for c in 其他)):
        return None
    p2 = [k[0] for k, c in b.格.items() if c is 分們[0]][0]
    存 = (list(想.步), list(想.工具), set(想.用))
    v = 部分(想, b, p2, 單)
    if v is None:
        想.步, 想.工具, 想.用 = 存
    elif 想.步 and 想.步[-1].startswith('* '):
        想.步[-1] = 'They ' + 想.步[-1][2:]
    return v

def 平均(想, b, 單, 群數=None):
    if not 開('思考迴圈_平均'):
        return None
    T = _T()
    人 = {k[0] for k, c in b.格.items() if k[1] == 單 and c['來源'] == '題' and (k[0] != '*') and (not k[0].startswith('片語:'))}
    for rel in b.關係:
        if rel['單'] in (單, None) and rel['維'] is None:
            人 |= {rel['a'], rel['b']}
    人們 = sorted(人)
    if len(人們) < 2:
        return None
    if 群數:
        try:
            n群 = T._值(群數)
        except Exception:
            n群 = None
        if n群 is not None and n群 != len(人們):
            return None
    值們 = []
    for p in 人們:
        x = 想.求((p, 單))
        if x is None:
            return None
        值們.append(x)
    v = sum(值們) / len(值們)
    想.步.append(f"The average for {', '.join(人們)} is ({' + '.join((T._數字串(x) for x in 值們))}) ÷ {len(值們)} = {T._量說(v, 單)}.")
    想.工具.append('平均（合計÷筆數）')
    讀題 = ' '.join((f'{p} has {T._量說(x, 單)}.' for p, x in zip(人們, 值們))) + f' What is the average number of {T._複(單)} they have?'
    判 = '未讀回'
    if 想.讀回:
        got = 想.讀回(讀題)
        判 = '讀不出' if got is None else '一致' if F(got) == F(v) else f'不一致（讀回 {got}）'
    想.讀回帳.append({'句': 想.步[-1], '讀回題': 讀題, '判': 判})
    if 判.startswith('不一致'):
        return None
    return v

def 求衍生(想, b):
    T = _T()
    g = b.衍生
    種, 主, 單 = (g['種'], b.目標[0], g.get('單'))
    if not 單:
        return None
    if 種 == '剩':
        至 = None
        if g.get('時'):
            ix = [i for i, ws in getattr(b, '時點', {}).items() if g['時'] in ws]
            if not ix:
                return None
            至 = max(ix)
            後 = [k for k, c in b.格.items() if c['來源'] == '題' and c['句'] is not None and (c['句'] > 至)]
            if 後:
                return None
        r = 時序帳(b, 主, 單, 至)
        if r is None:
            return None
        v, 用, 步, 讀題 = r
        判 = '未讀回'
        if 想.讀回:
            got = 想.讀回(讀題)
            判 = '讀不出' if got is None else '一致' if F(got) == F(v) else f'不一致（讀回 {got}）'
            if 判.startswith('不一致'):
                想.讀回帳.append({'句': ' '.join(步), '讀回題': 讀題, '判': 判})
                return None
        想.用.update(用)
        想.步 += [T._它們(s) for s in 步]
        想.工具.append('時序帳（剩）')
        if hasattr(想, '鏈'):
            想.鏈.append({'工具': '時序帳（剩）', '時序': getattr(b, '末時序', None), '值': F(v)})
        想.讀回帳.append({'句': ' '.join(步), '讀回題': 讀題, '判': 判})
        return v
    if 種 == '花':
        買 = _買們(b, 主)
        價格 = {pk for _, pk in 買}
        出們 = [('直', k) for k, c in b.格.items() if c['來源'] == '題' and _屬(k, 主) and (k[1] == 'dollar') and (c.get('向') == '出') and (k not in 價格) and (not c.get('被取代'))]
        出們 += [('買', x) for x in 買]
        if not 出們:
            return None
        tot = F(0)
        項 = []
        各 = []
        for 種2, k in 出們:
            if 種2 == '直':
                tot += b.格[k]['值']
                各.append(b.格[k]['值'])
                想.用.add(k)
                項.append(T._量說(b.格[k]['值'], 'dollar'))
            else:
                ck, pk = k
                x = b.格[ck]['值'] * b.格[pk]['值']
                tot += x
                各.append(x)
                想.用.update([ck, pk])
                項.append(f"{T._數字串(b.格[ck]['值'])} {T._複(ck[1])} × {T._量說(b.格[pk]['值'], 'dollar')} = {T._量說(x, 'dollar')}")
        P = 主 if 主 != '*' and (not 主.startswith('片語:')) else 'They'
        想.步.append(f'{P} pays ' + '; '.join(項) + f". Spending in total: {T._量說(tot, 'dollar')}.")
        想.工具.append('合計（花）')
        讀題, 判 = (None, '未讀回')
        if len(各) >= 2 and 想.讀回:
            讀題 = T._它們(' '.join((f"{P} spends {T._量說(x, 'dollar')}." for x in 各)) + f' How much money does {P} spend in total?')
            got = 想.讀回(讀題)
            判 = '讀不出' if got is None else '一致' if F(got) == F(tot) else f'不一致（讀回 {got}）'
        想.讀回帳.append({'句': 想.步[-1], '讀回題': 讀題, '判': 判})
        if 判.startswith('不一致'):
            return None
        return tot
    if 種 == '差':
        a, bb = (主, g['b'])
        if a in ('*',) or a.startswith('片語:') or a == bb:
            return None
        va = 部分(想, b, a, 單)
        va = 想.求((a, 單)) if va is None else va
        if bb == '平均':
            vb = 平均(想, b, 單, g.get('群數'))
        else:
            vb = 部分(想, b, bb, 單)
            vb = 想.求((bb, 單)) if vb is None else vb
        if va is None or vb is None:
            return None
        d = va - vb if g['向'] == 'more' else vb - va
        if d <= 0:
            return None
        bn = 'the average' if bb == '平均' else f'his {bb.lower()}' if re.fullmatch(T._親屬, bb.lower()) else bb
        an = f'His {a.lower()}' if re.fullmatch(T._親屬, a.lower()) else a
        想.步.append(f"{an} has {T._量說(va, 單)} and {bn} {('is' if bb == '平均' else 'has')} {T._量說(vb, 單)}, so the difference is {T._量說(d, 單)}.")
        想.工具.append('差（兩格）')
        if hasattr(想, '鏈'):
            想.鏈.append({'工具': '差（兩格）', '需鍵': [想.解.get((a, 單)), 想.解.get((bb, 單))], '需值': [va, vb], '大': 'a' if g['向'] == 'more' else 'b', '單': 單, '值': F(d)})
        return d
    if 種 == '缺':
        return _求缺(想, b, 主, 單)
    if 種 == '起':
        return _求起(想, b, 主, 單)
    if 種 == '均':
        return 平均(想, b, 單, g.get('群數'))
    return None

def 反向求(想, b):
    if not 開('思考迴圈_反向'):
        return None
    k, _ = 想.值(*b.目標)
    if k is None or b.格[k]['來源'] != '題':
        return None
    存 = (list(想.步), list(想.工具), list(想.讀回帳), set(想.用), dict(b.格))
    想.跳頂 = k
    想.用 = set()
    想.見 = set()
    try:
        v = 想.求(b.目標)
    finally:
        想.跳頂 = None
    if v is None or k not in 想.用 or F(v) == b.格[k]['值']:
        想.步, 想.工具, 想.讀回帳, 想.用, b.格 = 存
        return None
    return v
