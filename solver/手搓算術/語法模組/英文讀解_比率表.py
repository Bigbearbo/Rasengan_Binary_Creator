# -*- coding: utf-8 -*-
import json
import os
import re
import 句子成分 as _句成
import sys
from fractions import Fraction
from pathlib import Path
import 題文正規
_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.append(str(_HERE))
_參快取 = []
_因 = []
_知 = {}

def 開():
    if '--不要讀解_比率表' in sys.argv:
        return False
    if '--要讀解_比率表' in sys.argv:
        return True
    e = os.environ.get('比率表')
    if e in ('0', '1'):
        return e == '1'
    if _參快取:
        return _參快取[0]
    try:
        sys.path.insert(0, str(_HERE.parent.parent / '團隊系統'))
        import 團隊參數
        v = bool(int(團隊參數.get('比率表_開', 0)))
    except Exception:
        v = False
    _參快取.append(v)
    return v

def _拒(因):
    _因.append(因)
    return None

def 拒因():
    return _因[0] if _因 else None
_停 = set('and or but at for per each every that which who in on with of to a an the she he they it its his her their them him\nwe you i is are was were be been has have had do does did will would can could should may might this these those there here\nfrom into onto by as than then so if when after before while about over under all both some any no not only also just\nanother more less fewer total altogether apiece plus each one'.split())
_不規則 = {'people': 'person', 'men': 'man', 'women': 'woman', 'children': 'child', 'feet': 'foot', 'teeth': 'tooth', 'mice': 'mouse', 'geese': 'goose', 'dice': 'die', 'sheep': 'sheep', 'fish': 'fish', 'deer': 'deer', 'series': 'series'}
_錢字 = '(?:dollars?|bucks|cents?)'
_子群形容 = {'defective', 'broken', 'damaged', 'bad', 'rotten', 'spoiled', 'cracked', 'faulty', 'unusable', 'usable', 'good', 'working', 'remaining', 'leftover'}
_時英 = ['second', 'minute', 'hour', 'day', 'week', 'month', 'year', 'night', 'weekend', 'fortnight', 'decade', 'time']

def 原形(w):
    w = w.lower().strip("'")
    if w in _不規則:
        return _不規則[w]
    if len(w) > 6 and w.endswith('usses'):
        w = w[:-3]
    elif len(w) > 4 and w.endswith('ves'):
        w = w[:-3] + 'f'
    elif len(w) > 3 and re.search('(?:s|x|z|ch|sh)es$', w):
        w = w[:-2]
    elif len(w) > 3 and w.endswith('s') and (not w.endswith(('ss', 'us', 'is'))):
        w = w[:-1]
    if len(w) > 3 and w.endswith('e'):
        w = w[:-1]
    if len(w) > 2 and w.endswith('y'):
        w = w[:-1] + 'i'
    return w
_時 = {原形(w): w for w in _時英}
_人字 = {原形(w) for w in 'people person friend student child kid member guest player worker employee sibling brother sister\ncousin boy girl man woman adult teammate classmate neighbor roommate scout camper participant attendee charity organization\nteam group family'.split()}
_W = "[a-z][a-z'-]*"
_量字 = {原形(w) for w in 'liter litre ml milliliter millilitre gallon quart pint ounce oz pound lb kilogram kg gram g ton cup\nmile kilometer km meter metre foot feet inch yard centimeter cm mb gb kb minute hour second day week'.split()}

def _名(s):
    字 = []
    n = 0
    for m in re.finditer('\\s*(' + _W + ')', s):
        if m.start() != n:
            break
        w = m.group(1).lower()
        if w in _停 or len(字) >= 3:
            break
        字.append(w)
        n = m.end()
    if not 字:
        return (None, 0)
    return (tuple((原形(w) for w in 字)), n)

def _頭(鍵):
    return 鍵[-1] if 鍵 else None

def 期長(P, T, 文=''):
    if '換算' not in _知:
        try:
            _知['換算'] = json.load(open(_HERE / '知識庫' / '換算.json', encoding='utf-8'))['換算']
        except Exception:
            _知['換算'] = []
    Pw, Tw = (_時.get(P), _時.get(T))
    if not Pw or not Tw:
        return None
    if {Pw, Tw} in ({'year', 'day'}, {'month', 'day'}, {'month', 'week'}) and (not re.search('\\b(?:365|360|30|31|4) days?\\b|\\bassume\\b', 文)):
        return None
    中 = []
    for e in _知['換算']:
        詞 = {x.lower() for x in e.get('詞', [])}
        c = e.get('換算') or {}
        if Pw not in 詞 or str(c.get('單位', '')).lower() != Tw:
            continue
        if e.get('線索式') and (not any((re.search(p, 文) for p in e['線索式']))):
            continue
        if any((re.search(p, 文) for p in e.get('反線索式', []))):
            continue
        try:
            中.append((Fraction(str(c['值'])), f"知識庫\\換算.json #{e.get('id')}（{e.get('來源', '')}）"))
        except Exception:
            continue
    if not 中 or len({v for v, _ in 中}) != 1:
        return None
    return 中[0]
_NUM = '(?<![\\w.$])(\\d+(?:,\\d{3})*(?:\\.\\d+)?|\\.\\d+)(?![\\d])(?!\\s?\\$)'
_MONEY = '(?:\\$\\s?(\\d+(?:,\\d{3})*(?:\\.\\d+)?|\\.\\d+)|(?<![\\w.$])(\\d+(?:,\\d{3})*(?:\\.\\d+)?|\\.\\d+)[\\s-]?(' + _錢字 + ')|(?<![\\w.$])(\\d+(?:\\.\\d+)?)\\s?\\$)'

def _值(s):
    return Fraction(s.replace(',', ''))

class _數們:

    def __init__(self, t):
        self.t = t
        self.列 = []
        錢區 = []
        for m in re.finditer(_MONEY, t):
            分 = m.group(2) is not None and m.group(3).startswith('cent')
            if m.group(1) is not None:
                v = _值(m.group(1))
            elif m.group(4) is not None:
                v = _值(m.group(4))
            else:
                v = _值(m.group(2)) / (100 if 分 else 1)
            self.列.append({'起': m.start(), '迄': m.end(), '值': v, '錢': True, '吃': None, '分': 分})
            錢區.append((m.start(), m.end()))
        for m in re.finditer(_NUM, t):
            if any((a <= m.start() < b for a, b in 錢區)):
                continue
            self.列.append({'起': m.start(), '迄': m.end(), '值': _值(m.group(1)), '錢': False, '吃': None})
        self.列.sort(key=lambda x: x['起'])
_M = '«M(\\d+)»'
_N = '«N(\\d+)»'
_停式 = '|'.join(sorted(_停, key=len, reverse=True))
_NP = '\\b((?:(?!(?:' + _停式 + ')\\b)' + _W + '\\s){0,2}(?!(?:' + _停式 + ')\\b)' + _W + ')'
_OF = '(?: of (?:the |her |his |their |its )?' + _W + '(?: ' + _W + ')?)?'
_NPo = _NP + _OF
_OF式 = re.compile(' of (?:the |her |his |their |its )?(' + _W + '(?: ' + _W + ')?)')
_每 = '(?:every|each|a|an|one|per)'
_賺 = '(?:makes?|made|earns?|earned|gets?|got|charges?|charged|pays?|paid|receives?|received|costs?|collects?|collected|is paid|was paid|is charged|sells? for|sold for|brings? in)'
_有 = '(?:has|have|had|contains?|contained|holds?|held|can hold|can fit|can seat|carries|carried|will hold|will carry|can carry|will fit|fits|will seat|is worth|was worth|are worth|were worth|is made of|makes|needs|uses|lays|gets|having|containing|holding|services|serves|served|seats|feeds|weighs|weigh|requires|takes|produces)'
_期字 = '(?:day|week|month|year|hour|minute|night|weekend|fortnight|decade)'
句型們 = [('數物at價each', f'{_N} {_NPo} (?:for|that costs?|which costs?|costing|that sells? for|that cost|which cost) {_M} (?:each|apiece|a piece|per (?:one|piece|item|unit))\\b', '量率'), ('數物each價', f'{_N} {_NPo} (?:that|which) each (?:costs?|sells? for|is worth|are worth) {_M}', '量率'), ('數物at價', f'{_N} {_NPo} (?:at|priced at) {_M}(?! (?:in total|total|altogether|for all|for both|for the))', '量率'), ('數物with數Y各', f'{_N} {_NPo} (?:with|of|containing|that (?:have|has|hold|holds|contain|contains)|having|holding|each (?:with|having|containing)) {_N} {_NPo} each\\b', '量率數'), ('數物that各數Y', f'{_N} {_NPo} (?:that|which|who) each {_有} {_N} {_NPo}', '量率數'), ('數物containing數Y', f'{_N} {_NPo} (?:containing|holding|that contains?|that holds?|which contains?|which holds?) {_N} {_NPo}(?! (?:in total|total|altogether|in all|together))', '量率數'), ('數Y給每of數X', f'{_N} {_NPo} (?:to|in|on|into|inside) each of (?:the |her |his |their |its |these |those )?{_N} {_NPo}', '率數量'), ('for每X賺價', f'(?:for|per) {_每} {_NPo},? (?:{_W} ){{0,3}}?{_賺} {_M}', '率錢X先'), ('賣每X價', f'sells? (?:each|every|one|a|an) {_NPo} (?:for|at) {_M}', '率錢X先'), ('賣X價each', f'sells? {_NPo} (?:for|at) {_M} (?:each|apiece|a piece|per (?:one|piece|item))', '率錢X先'), ('價for每X', f'{_M} (?:for|per|on) (?:every|each|a|an|one) {_NPo}', '率錢'), ('價perX', f'{_M} per {_NPo}', '率錢'), ('價aX', f'{_M} an? {_NPo}(?! ago)', '率錢'), ('每X價', f'(?:each|every|one|a|an) {_NPo} (?:costs?|is|was|sells? for|goes for|is priced at) {_M}', '率錢X先'), ('定X價', f'(?:the|this|that) {_NPo} (?:(?:regularly|normally|originally|usually) )?(?:costs?|is priced at|was priced at|sells? for|retails? for) (?:about )?{_M}', '率錢X先'), ('X價each', f'{_NPo} (?:costs?|are|were|is|was|sell for|sells for) {_M} (?:each|apiece|a piece)', '率錢X先'), ('數Y在每X', f'{_N} {_NPo} (?:in|on|per|for|inside|into) (?:each|every|one) {_NPo}', '率數'), ('數Y在aX', f'{_N} {_NPo} (?:in|on|per|inside) (?:a|an) {_NPo}', '率數'), ('數Y每X', f'{_N} {_NPo} (?:per|each|every) {_NPo}', '率數'), ('數Y a期', f'{_N} {_NPo} (?:a|an) ({_期字})\\b', '率數'), ('數Y用aX', f'{_N} {_NPo} (?:using|from|out of) (?:a|an|one|each|every) {_NPo}', '率數'), ('每X有數Y', f'(?:each|every) {_NPo} {_有} {_N} {_NPo}', '率數X先'), ('每one有數Y', f'(?:each|every) (?:one|of them) {_有} {_N} {_NPo}', '率數代'), ('they價each', f'\\b(?:they|these|those) (?:are|were|sell for|sold for|cost|costed) (?:(?:normally|usually|regularly|originally|only) )?{_M} (?:each|apiece|a piece)\\b', '率錢代'), ('for每X有數Y', f'for (?:every|each) {_NPo},? (?:there (?:are|is|were|was)|(?:{_W} ){{0,2}}?(?:gets?|makes?|needs?|uses?)) {_N} {_NPo}', '率數X先')]
_編 = [(名, re.compile(p), 角) for 名, p, 角 in 句型們]
_固定 = re.compile(f'{_M} plus {_M} (?:for|per) (?:each|every|a|an)? ?{_NP}')
_非總 = re.compile('\\b(?:more|less|fewer|left|remain\\w*|change|back|each|per|average|profit|save[ds]?|saving|difference|than|lose|lost|loss|discount|percent|half|twice|times|fraction|instead|alternative|cheaper|extra|rest|only|another|other|altogether\\s+than|split|share|owe|tip|tax)\\b')
_隱數 = re.compile('%|\\b(?:half\\w*|twice|thrice|doubles?|doubled|triples?|tripled|times|percent\\w*|thirds?|quarters? of|fraction|each of (?:them|us|these|those|the)(?!\\s+\\d)|(?:they|we|you) each|both of)\\b')
_複率 = re.compile('\\bper [a-z]+(?: [a-z]+)? per\\b|\\bper [a-z]+ (?:each|every) [a-z]+')
_尺寸 = re.compile('\\bby \\$?\\d|\\bsquare\\b|\\bcubic\\b')
_問錢 = re.compile('\\bhow (?:much|many dollars|many cents)\\b')
_問數 = re.compile('\\bhow many\\s+' + _NP)
_錢動 = re.compile('\\b(?:money|dollars?|cents?|cost|costs|spend|spent|spending|pay|paid|paying|make|made|making|earn|earned|earning|charge|charged|charging|collect|collected|receive|received|receiving|raise|raised|get|gets|got|getting|need|needs|total|bill|worth|contribute|contributes|owe|owes)\\b')
_平分 = re.compile('\\b(?:split|splits|splitting|divide[sd]?|dividing|share[sd]?|sharing|equally|evenly|distribut\\w*)\\b')
_均動 = set('get gets got receive receives received pay pays paid contribute contributes have has had eat eats ate need needs owe owes spend spends spent make makes made earn earns earned give gives take takes do does did will would should can could must drink drinks use uses carry carries'.split())
_減錢 = re.compile('\\b(?:buy|buys|bought|buying|pay|pays|paid|paying|spend|spends|spent|spending|cost|costs|order|orders|ordered|purchase[sd]?|purchasing|rent|rents|rented|tip|tips|tipped|donate[sd]?|donating)\\b')
_減數 = re.compile('\\b(?:give|gives|gave|giving|given|sell|sells|sold|selling|eat|eats|ate|eaten|eating|use|uses|used|using|lose|loses|lost|losing|donate[sd]?|donating|throw|throws|threw|thrown|break|breaks|broke|broken|remove[sd]?|removing|send|sends|sent|spend|spends|spent|drink|drinks|drank|feed|feeds|fed|hand|hands|handed|plant|plants|planted|mail|mails|mailed|pack|packs|packed)\\b')
_原動 = re.compile('\\b(?:has|have|had|having|started|starts|start|begins?|began|bought|buys|buy|baked|bakes|bake|picked|picks|pick|made|makes|make|collected|collects|got|gets|get|received|receives|earned|earns|earn|saved|saves|caught|there (?:are|is|were|was)|contains?|contained|owns?|owned|grew|grows|harvested|found|finds|brought|brings)\\b')
_限日 = re.compile('\\b(?:weekdays?|weekends?|school (?:days?|weeks?)|work(?:ing)? (?:days?|weeks?)|business days?|mondays?|tuesdays?|wednesdays?|thursdays?|fridays?|saturdays?|sundays?|except|other day|every other)\\b')
_預算前 = re.compile('\\b(?:gives?|gave|pays?(?: with)?|paid(?: with)?|has|had|have|brings?|brought|hands?|handed|with|uses?|used)\\s+(?:an?\\s+|one\\s+|the\\s+|him\\s+|her\\s+|them\\s+)?$')
_名停 = set('how if the a an on in at each every there then she he they it its his her their after when while before mr mrs ms dr\ni we you this that these those for of and but so also today tomorrow yesterday last next what who which with from\nmonday tuesday wednesday thursday friday saturday sunday january february march april may june july august september\noctober november december first second third one two three four five six seven eight nine ten twelve dozen\nhowever meanwhile finally later now during since until both all some most many much'.split())

def _切句(t):
    return [s for s in 題文正規.切句(t.strip(), '舊') if s.strip()]
_問頭 = "(?:what is|what's|what was|what will be|what would be|what are|find|find out|calculate|determine|compute|work out)"

def _正問(句):
    s = 句
    s = re.sub('^(?:in total|altogether|in all|in dollars|in the end|at the end|overall|all together|all in all),\\s*', '', s)
    s = re.sub('(^|,\\s*)' + _問頭 + '\\s+the\\s+(?:total\\s+)?number\\s+of\\s+', '\\1how many ', s)
    s = re.sub('(^|,\\s*)' + _問頭 + '\\s+the\\s+total\\s+(?:amount of money|cost|price|bill|amount)\\b', '\\1how much money in total', s)
    s = re.sub('(^|,\\s*)' + _問頭 + '\\s+the\\s+(?:amount of money|sum of money|total amount)\\b', '\\1how much money', s)
    s = re.sub('(^|,\\s*)(?:find|find out|calculate|determine|compute|work out)\\s+(how (?:many|much)\\b)', '\\1\\2', s)
    return s

def _問期數(問):
    if '--不要讀解_比率表七十二' in sys.argv:
        return (問, '')
    期 = '(\\d+(?:\\.\\d+)?) (' + _期字 + ')s?'
    m = re.match('(?:after|in|for|over|within) (?:the (?:first |next )?)?' + 期 + ',\\s*(?:then\\s+)?(how .+)$', 問)
    if m:
        return (m.group(3), f'this goes on for {m.group(1)} {m.group(2)}s.')
    ms = list(re.finditer('\\s(?:in|after|for|over|within) (?:the (?:first |next )?)?' + 期 + '(?: of [a-z]+(?: like this)?)?(?=\\s|$)', 問))
    if len(ms) == 1 and re.match('how ', 問):
        m = ms[0]
        return (re.sub('\\s+', ' ', 問[:m.start()] + ' ' + 問[m.end():]).strip(), f'this goes on for {m.group(1)} {m.group(2)}s.')
    return (問, '')
_主代 = '(?:he|she|they|it|we|i|you)'

def _次數率(t):
    if '--不要讀解_比率表七十二' in sys.argv or re.search('\\bsessions?\\b', t):
        return t

    def 頻(m):
        n = {'twice': '2', 'thrice': '3'}.get(m.group(1), m.group(2))
        return f'{n} sessions per {m.group(3)}'
    t2 = re.sub('\\b(twice|thrice|(\\d+(?:\\.\\d+)?) times) (?:a|per|every|each|in a|in one) (' + _期字 + ')\\b', 頻, t)
    if t2 == t:
        return t
    t2 = re.sub('(?:(?<=^)|(?<=[.?!] ))(?:each|every) time (?:that )?' + _主代 + ' [a-z]+(?: [a-z]+){0,3}?,? (' + _主代 + ') (?!each\\b)([^.?!]+?)(?=[.?!])', lambda m: f'{m.group(1)} {m.group(2)} each session', t2)
    t2 = re.sub('\\b(?:each|every|per) time\\b(?=\\s*[.,?!])|\\bat a time\\b', 'each session', t2)
    if re.search('\\b(?:each|every|per) time\\b', t2):
        return None
    return t2

def _人們(q):
    if '名單' not in _知:
        try:
            d = json.load(open(_HERE / '知識庫' / '人名性別.json', encoding='utf-8'))
            _知['名單'] = {x.lower() for x in d.get('女名', []) + d.get('男名', [])}
        except Exception:
            _知['名單'] = set()
    q = re.sub('\\s+', ' ', q).strip()
    中句 = {m.group(1).lower() for m in re.finditer('(?<![.?!] )\\b([A-Z][a-z]+)\\b', q) if m.start() > 0}
    return {w for w in _人名(q) if w in _知['名單'] or w in 中句}

def _拆問(句):
    s = _正問(句.rstrip('?').strip())
    if '--不要讀解_比率表七十二' not in sys.argv:
        s = re.sub('^((?:if|when|assuming)\\s+[^,]+?),\\s*then\\s+(how )', '\\1, \\2', s)
    m = re.match('(?:if|when|assuming)\\s+(.+?),\\s*(how .+)$', s)
    if m:
        return (m.group(2), m.group(1))
    m = re.match('(?:if|when|assuming)\\s+([^,]+?)\\s+(how (?:many|much) .+)$', s)
    if m:
        return (m.group(2), m.group(1))
    m = re.match('(.*?\\bhow .+?)\\s+(?:if|when|assuming)\\s+(.+)$', s)
    if m:
        return (m.group(1), m.group(2))
    return (s, '')

def _分問(問):
    模 = []
    附 = {}
    q = 問
    if re.search('\\bhow much change\\b|\\b(?:left|leftover|remain|remains|remaining)\\b|\\bleft over\\b|\\b(?:get|gets|got|receive|receives|received) back\\b', q):
        模.append('剩')
        q = re.sub('\\b(?:left over|leftover|left|remain|remains|remaining|change|back)\\b', ' ', q)
    m = re.search('\\b(more|less|fewer)\\b', q)
    if m and re.match('how (?:much|many)\\b', q):
        模.append('差')
        附['比'] = m.group(1)
        q = q[:m.start()] + ' ' + q[m.end():]
        mt = re.search('\\b(?:than|compared to|compared with)\\b(.*)$', q)
        附['右'] = mt.group(1) if mt else ''
        if mt:
            q = q[:mt.start()]
        附['左'] = q
    m = re.search('\\beach(?:\\s+of\\s+(them|us|you|(?:the|his|her|their)\\s+' + _W + '))?(?:\\s+(' + _W + '))?', q)
    if m:
        名 = None
        if m.group(1):
            名 = None if m.group(1) in ('them', 'us', 'you') else 原形(m.group(1).split()[-1])
            end = m.end(1)
        elif m.group(2) and m.group(2) not in _均動 and (m.group(2) not in _停):
            名 = 原形(m.group(2))
            end = m.end(2)
        else:
            end = m.start() + 4
        模.append('均')
        附['均名'] = 名
        q = q[:m.start()] + ' ' + q[end:]
    else:
        m = re.search('\\bper (person|head|student|friend|guest|member|child|kid|player|worker|employee)\\b', q)
        if m:
            模.append('均')
            附['均名'] = 原形(m.group(1))
            q = q[:m.start()] + ' ' + q[m.end():]
    q = re.sub('\\s+', ' ', q).strip()
    if len(模) > 1:
        return ('多', q, 附)
    return (模[0] if 模 else '總', q, 附)
_弱 = {'數Y在aX'}
_P = '(\\d+(?:\\.\\d+)?) ?(?:%|percent)'
_定 = '(?:this|that|the|each|every|all|her|his|their|its|everything)'
_修飾式 = [('折', re.compile('\\b(?:(?:is|are|was|were|went|goes|go) )?(?:on sale )?(?:for |at |with )?(?:a |an )?' + _P + '(?:-| )(?:off|discount)\\b(?: (?:on|for|of|off) (?:' + _定 + '\\b)?(?: ?[a-z]+)?)?')), ('折', re.compile('\\b(?:a |an )?discount of ' + _P + '(?: (?:on|for|off) (?:' + _定 + '\\b)?(?: ?[a-z]+)?)?')), ('折', re.compile('\\b(?:(?:is|are|was|were) )?(?:on sale )?(?:at |for )?(?:half(?:-| )(?:off|price)|half the (?:regular |original |usual |normal )?price)\\b(?! (?:of|that|than|as|for)\\b)(?!,? (?:she|he|they|it)\\b)')), ('加', re.compile('\\b(?:a |an )?' + _P + ' (?:sales )?tax\\b(?: on (?:everything|it|them|the [a-z]+|all [a-z]+))?')), ('加', re.compile('\\b(?:the )?(?:sales )?tax (?:of|is|rate is|rate of) ' + _P)), ('加', re.compile('\\b(?:a |an )?' + _P + ' (?:tip|gratuity|service charge)\\b')), ('加', re.compile('\\b(?:a )?tip of ' + _P))]
_全字 = re.compile('\\b(?:all|everything|total|whole|entire|order|purchase|bill)\\b')
_部分字 = re.compile('\\b(?:some|certain|one of|few|several|other|only|except|but not)\\b')

def _抽修飾(事):
    列 = []
    for 類, p in _修飾式:
        while True:
            m = p.search(事)
            if not m:
                break
            g = next((x for x in m.groups() if x), None)
            pv = Fraction(g) / 100 if g else Fraction(1, 2)
            前界 = list(re.finditer('[.?!;](?:\\s|$)', 事[:m.start()]))
            句 = len(前界)
            後界 = re.search('[.?!;](?:\\s|$)', 事[m.end():])
            句文 = 事[前界[-1].end() if 前界 else 0:m.end() + 後界.start() if 後界 else len(事)]
            前文 = 事[max(0, m.start() - 50):m.start()]
            含 = 類 == '加' and (bool(re.search('(?i)(?:\\$|«)[^.?!$]{0,40}?\\b(?:including|inclusive of)\\s*$', 前文)) or (bool(re.match('\\s*(?:included|inclusive)\\b', 事[m.end():])) and bool(re.search('(?i)(?:\\$|«)[^.?!$]{0,45}$', 前文))))
            列.append({'類': 類, 'p': pv, '句': 句, '全': 類 == '加' or (bool(_全字.search(句文)) and (not _部分字.search(句文))), '部分': bool(_部分字.search(句文)), '句文': 句文, '文': m.group(0).strip(), '位': m.start(), '含': 含})
            事 = 事[:m.start()] + ' ' + 事[m.end():]
    列.sort(key=lambda x: x['位'])
    return (re.sub('  +', ' ', 事), 列)
_比差句 = re.compile('\\b(?:more|fewer|less)\\b(?:\\s+[^\\s.?!]+){0,3}?\\s+than\\b')
_盡量 = re.compile('\\bas (?:many|much)\\b(?:\\s+[^\\s.?!]+){0,3}?\\s+as (?:possible|(?:she|he|they|you|we|i) can)\\b')
_免費 = re.compile('\\b(?:for free|free of charge|(?:is|are|was|were|be|been|get|gets|got|getting) free|complimentary|waives?|waived|waiving|no charge|at no cost)\\b')
_買一送一 = re.compile('\\b(?:(?:get|gets|got|getting) (?:one|1|another|a second)(?: [a-z]+)? free|[Bb]uy one,? get one|BOGO)\\b')
_分攤 = re.compile('\\b(?:split|splits|splitting|shares?|shared|sharing|divides?|divided|dividing)\\b (?:the |a |their |his |her )?(?:cost|bill|price|check|total|expenses?|payment|fee)s?\\b|\\b(?:split|splits|splitting|shares?|shared) (?:it|them|this|that)\\b')
_每第N = re.compile('\\bevery (?:second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|\\d+(?:st|nd|rd|th))\\b')
_剩字事 = re.compile('\\b(?:leftover|left over|the rest|remaining|remainder|rest of)\\b')
_缺事 = re.compile("\\b(?:miss(?:es|ed|ing)?|skip(?:s|ped)?|broken|cancel(?:l?ed|s)?|absent|sick|didn'?t|did not|couldn'?t|could not|wasn'?t|weren'?t|forgot|failed)\\b")
_星期 = re.compile('\\b(?:mondays?|tuesdays?|wednesdays?|thursdays?|fridays?|saturdays?|sundays?|weekends?|weekdays?)\\b')
_代名 = {'he', 'she', 'they', 'it', 'we', 'you', 'i', 'there', 'this', 'that', 'these', 'those', 'everyone', 'everybody', 'each'}
_單代 = {'he', 'she'}
_統稱 = {原形(w) for w in 'item things everything all them purchases stuff goods order total bill'.split()}
_問主式 = re.compile("^how (?:much|many(?: [a-z'-]+){1,3}?)\\s+(?:money\\s+)?(?:did|does|do|will|would|can|could|should|has|have|had|is|are|was|were|must)\\s+(the\\s+|her\\s+|his\\s+|their\\s+|its\\s+)?([a-z'-]+)")

def _事防(事, 問, 模式):
    if _盡量.search(事):
        return 'as many as possible（買到不能買為止）'
    if _比差句.search(事):
        return '事實句有 more／fewer／less … than 差量句'
    if _免費.search(事) or _免費.search(問) or (os.environ.get('新錯研究_買一送一') != '0' and (_買一送一.search(事) or _買一送一.search(問))):
        return '有 free／complimentary／waive（部分不收錢）'
    if _每第N.search(事):
        return 'every Nth（每第 N 個）'
    if 模式 != '均' and _分攤.search(事):
        return '事實句有 split／share（分攤）但問句不是均分'
    if 模式 in ('總', '除') and _剩字事.search(事):
        return '事實句有 leftover／the rest（剩下的另算）'
    if 模式 in ('總', '除') and _缺事.search(事):
        return "事實句有 missed／broken／didn't（有一部分不算）"
    if 模式 in ('總', '除') and _星期.search(問):
        return '問句點名某一天（子集）'
    if 模式 == '除' and re.search('\\b(?:change|back|walked out|walks out)\\b', 事):
        return '除：找零／剩下的錢（沒讀付了多少）'
    if os.environ.get('比率表每件各減讓', '1') != '0' and 模式 == '剩' and re.search('\\b(?:taken|removed|eaten|used|sold|lost|takes|took|removes|removed|eats|ate|uses|used)\\b(?: out)? (?:of|from) (?:each|every) [a-z]+', 事):
        return '剩：從每個容器各減（from each X）交帳鏈延伸'
    return None

def _句主(句文, 名們):
    out = []
    上 = set()
    for 文 in 句文:
        有 = {n for n in 名們 if re.search(f"\\b{re.escape(n)}\\b(?!'s)", 文)}
        if not 有 and re.match('(?:then |also |later |next |if |when )?(?:he|she|they|his|her|their)\\b', 文):
            有 = set(上)
        out.append(有)
        if 有:
            上 = 有
    return out

def 試(q):
    _因.clear()
    if os.environ.get('比率表暫停讓位', '1') != '0' and re.search('(?i)\\b(?:stops?|stopped|pauses?|paused|turns? (?:it )?off|turned (?:it )?off|breaks? for|rests? for|takes? a break)\\b', q):
        return _拒('暫停：有一段時間沒在做（stops it for 2 minutes），比率表會把那段也乘進去')
    import 英文讀解_A1九六 as _96
    if _96.擋比率(q):
        return _拒(_96.擋比率(q))
    try:
        多 = __import__('思考迴圈_價目').多買方(q)
    except Exception:
        多 = set()
    if 多:
        return _拒(f"多買方（{'、'.join(sorted(多))}）各自買，問句只問一人：價目要分人，比率表不分")
    r = _試(q, True) or _試(q, False)
    if r and _六九開('一件'):
        因 = _六九一件(q, r)
        if 因:
            return _拒(因)
    return r
_六九親 = '(?:friends?|brothers?|sisters?|wife|husband|mom|mother|dad|father|sons?|daughters?|cousins?|uncles?|aunts?|grandma|grandmother|grandpa|grandfather|partner|roommates?|neighbou?rs?|classmates?|colleagues?|co-?workers?|boss|kids?|children|parents?|family|girlfriend|boyfriend|fianc[eé]e?|teammates?)'
_六九別人 = re.compile('\\b(?:and|but|while|whereas)\\s+(?:his|her|their)\\s+(?:[a-z]+\\s+)?' + _六九親 + '\\s+(?:also\\s+|only\\s+)?[a-z]+\\b[^.?!;]*?\\d')

def _六九開(k=None):
    if os.environ.get('英文讀解_六九', '1') == '0' or '--不要讀解_六九' in sys.argv:
        return False
    return k is None or os.environ.get(f'英文讀解_六九_{k}', '1') != '0'

def _六九前防(事, 問, 名們):
    if _六九開('比價') and re.search('\\b(?:cheaper|pricier|costlier|(?:more|less) expensive)\\b', 事):
        return '六九：有 cheaper／more expensive（相對價，不是單價）'
    if _六九開('各買') and re.search('\\beach (?:buys?|bought|gets?|got|orders?|ordered|purchases?|purchased|pays?|paid|spends?|spent|stays?|stayed|rents?|rented|takes?|took|eats?|ate|has|had|receives?|received)\\b', 事):
        return '六九：X and Y each buy（每人各買，人數乘數沒讀）'
    if _六九開('別人') and _六九別人.search(事) and (not re.search('\\b(?:they|them|together|both|in total|altogether|combined|and (?:his|her|their))\\b', 問)) and any((re.search(f'\\b{re.escape(n)}\\b', 問) for n in 名們)):
        return '六九：問某人付多少，但題中親友另有量（his friend stays 2 nights）'
    if _六九開('非買') and _六九非買問.search(問) and (_六九非買.search(事) or _六九自付.search(事)):
        return '六九：問花多少，但有件數不是買的（has／read 5 books）或別人自付'
    return None
_六九非買問 = re.compile('\\b(?:spend|spent|pay|paid|cost|costs)\\b', re.I)
_六九非買 = re.compile('\\b(?:has|owns?|owned|already (?:has|had|have|bought)|read|reads|saw|sees|watched|borrowed|borrows|kept|keeps|found|finds|received|receives|was given|got for free)\\s+(?:[a-z]+\\s+)?\\d', re.I)
_六九自付 = re.compile('\\bpaid for (?:her|his|their|its) own\\b|\\bpays? for (?:her|his|their|its) own\\b', re.I)

def _六九一件(q, r):
    頭們 = set()
    for x in r.get('過程') or []:
        m = re.match('單價表：每 (\\S+) → \\$', str(x))
        if m:
            頭們.add(m.group(1))
    頭們 -= set(_時英)
    if not 頭們:
        return None
    for 句 in 題文正規.切句(q.lower(), '舊含分號'):
        if '$' in 句 or '?' in 句 or re.search('\\b(?:costs?|priced|each|per|sells?|charges?)\\b', 句):
            continue
        if not re.search('\\b(?:buys?|bought|buying|orders?|ordered|purchase[sd]?|gets?|got|picks? up|picked up|rents?|rented)\\b', 句):
            continue
        for m in re.finditer('\\b(?:a|an)\\s+(?:[a-z-]+\\s+){0,2}?([a-z]+)\\b', 句):
            if re.search('\\d[\\d.,]*\\s+[a-z-]+\\s+$', 句[:m.start()]):
                continue
            if 原形(m.group(1)) in 頭們:
                return f'六九：買的句子有 a／an {m.group(1)}（一件沒寫數）'
    return None

def _人名(q):
    return {m.group(0).lower() for m in re.finditer('\\b[A-Z][a-z]+\\b', q) if not _句成.不是人名(m.group(0).lower(), _名停, q, m.start())}
_量單字 = '(?:kilograms?|kgs?|pounds?|lbs?|grams?|ounces?|liters?|litres?|gallons?|meters?|metres?|feet|foot|yards?|quarts?|pints?)'

def _量單綁物(t):
    if os.environ.get('量單綁物', '1') == '0':
        return t
    率式 = re.compile('\\b([a-z]+) (for|cost|costs|at|are|is|sell for|sells for|sold for) (\\$?\\d+(?:\\.\\d+)?(?: dollars?| cents?)?) (?:per|a|for each|for every|each) (' + _量單字 + ')\\b')
    率們 = [(原形(m.group(1)), 原形(m.group(4))) for m in 率式.finditer(t)]
    by = {}
    for 物, 單 in 率們:
        by.setdefault(單, set()).add(物)
    多 = {單 for 單, 物們 in by.items() if len(物們) >= 2}
    if not 多:
        return t

    def 換率(m):
        物, 單 = (原形(m.group(1)), 原形(m.group(4)))
        return m.group(0) if 單 not in 多 else f'{m.group(1)} {m.group(2)} {m.group(3)} per {m.group(1)} {m.group(4)}'

    def 換量(m):
        物, 單 = (原形(m.group(3)), 原形(m.group(2)))
        return m.group(0) if 單 not in 多 or 物 not in by[單] else f'{m.group(1)} {m.group(3)} {m.group(2)}'
    t = 率式.sub(換率, t)
    return re.sub('\\b(\\d+(?:\\.\\d+)?) (' + _量單字 + ') of ([a-z]+)\\b', 換量, t)

def _試(q, 弱):
    try:
        import 英文拆接 as EJ
        t = EJ.數字詞(q)
    except Exception:
        t = q
    名們 = _人名(t)
    t = re.sub('\\b(Mr|Mrs|Ms|Dr|mr|mrs|ms|dr)\\.(?= [A-Za-z])', '\\1', t)
    t = re.sub('\\b(lbs?|oz)\\.(?= (?:of\\b|[a-z]))', '\\1', t)
    t = re.sub('\\s+', ' ', t).strip().lower()
    t = re.sub('(\\d),(\\d{3})', '\\1\\2', t)
    t = _量單綁物(t)
    t0 = t
    t = _次數率(t)
    if t is None:
        return _拒('次數率：每次的說法讀不懂（each time 子句）')
    if t != t0 and len(_人們(q)) > 1:
        return _拒('次數率：題中兩人以上（頻率綁誰不明）')
    句們 = _切句(t)
    if len(句們) < 2 and (not re.search('\\b(?:if|when)\\b', t)):
        return _拒('只有一句')
    問句 = [s for s in 句們 if '?' in s]
    if len(問句) != 1 or 問句[0] != 句們[-1]:
        return _拒('問句不在最後')
    問, 境 = _拆問(句們[-1])
    問, 期事 = _問期數(問)
    if 期事 and re.search('\\b(?:for|in|after|over|within) \\d', 境):
        return _拒('問句期數和情境期數都有')
    if 期事 and len(_人們(q)) > 1:
        return _拒('問句期數：題中兩人以上（速率綁誰不明，讀英文二二 速率綁人-反）')
    if not re.match('how ', 問):
        return _拒('問句不是 how 開頭')
    if re.search(_NUM, 問) or '$' in 問:
        return _拒('問句帶數')
    if re.search('\\b(?:half|quarters?|thirds?|fourths?)\\s+(?:of\\s+)?(?:an?|the|one)\\s+' + _期字 + '\\b|\\b' + _期字 + ' and a half\\b', 問):
        return _拒('問句的期帶分數（a quarter of an hour）')
    問期 = None
    mq = re.search('\\b(?:in|per|each|every|a|an|one)\\s+(?:an?\\s+|one\\s+|single\\s+)?(' + _期字 + ')\\b', 問)
    if mq:
        問期 = 原形(mq.group(1))
        問 = (問[:mq.start()] + ' ' + 問[mq.end():]).strip()
    模式, 問, 附 = _分問(問)
    if 模式 == '多':
        return _拒('問句同時是剩／差／均兩種以上')
    事 = ' '.join(句們[:-1] + ([境 + '.'] if 境 else []) + ([期事] if 期事 else []))
    事, 修飾 = _抽修飾(事)
    問修 = None
    if 修飾 and 模式 == '總' and re.search('\\bbefore (?:the |any |a |all )?(?:discounts?|sale|tax|taxes|tip|coupons?)\\b', 問):
        問 = re.sub('\\bbefore (?:the |any |a |all )?(?:discounts?|sale|tax|taxes|tip|coupons?)\\b', ' ', 問)
        過_前 = [f"問打折／稅前：不套 {x['文']}" for x in 修飾]
        修飾 = []
    else:
        過_前 = []
    擋 = _事防(事, 問, 模式) or (_六九前防(事, 問, 名們) if _六九開() else None)
    if 擋:
        return _拒(擋)
    if 修飾 and 模式 == '總':
        問 = re.sub('\\b(?:after|with|including|at) (?:the |a |all |any )?(?:discounts?|sale|tax|tip|taxes)\\b', ' ', 問)
        mq2 = re.search('\\b(?:tip|tax|gratuity|save|saved|saves|saving|savings|discount)\\b', 問)
        if mq2:
            問修 = '折' if re.match('sav|disc', mq2.group(0)) else '加'
            問 = 問[:mq2.start()] + ' ' + 問[mq2.end():]
    if _非總.search(問):
        return _拒('問句不是問總量（' + _非總.search(問).group(0) + '）')
    if 修飾 and 模式 != '總':
        return _拒('折扣／稅／小費 只收問總量')
    if _隱數.search(事) or _複率.search(事) or _尺寸.search(事):
        return _拒('有 half／%／twice／複合單位／長×寬')
    數 = _數們(事)
    if not 數.列:
        return _拒('沒有數')
    記 = []
    i = 0
    for k, x in enumerate(數.列):
        記.append(事[i:x['起']])
        記.append(f"«{('M' if x['錢'] else 'N')}{k}»")
        i = x['迄']
    記.append(事[i:])
    s = ''.join(記)
    s = re.sub('\\$(?=«)', '', s)
    s = re.sub('(?<=») ?\\$', '', s)
    率列 = []
    量 = {}
    固 = {}
    過 = list(過_前)
    吃 = set()
    別名 = {}

    def 句序(pos):
        return len(re.findall('[.?!;](?:\\s|$)', s[:pos]))

    def 記量(X, k, pos, 描=frozenset()):
        v = 數.列[int(k)]['值']
        量.setdefault(X, []).append((v, 句序(pos), frozenset(描) | frozenset(X[:-1]), int(k)))
        過.append(f"數量表：{' '.join(X)} {v}")

    def 用(k, 角):
        k = int(k)
        if k in 吃:
            return False
        吃.add(k)
        數.列[k]['吃'] = 角
        return True

    def 記率(X, Y, v, 名, pos):
        if X is None or Y is None:
            return False
        Yt = Y if isinstance(Y, tuple) else (Y,)
        Y = _頭(Yt)
        率列.append({'X': X, 'Y': Y, 'Yt': Yt, 'v': v, '名': 名, '句': 句序(pos), '位': pos})
        過.append(f"單價表：每 {' '.join(X)} → {('$' if Y == '$' else '')}{v}{('' if Y == '$' else ' ' + Y)}（{名}）")
        return True
    物名 = {}

    def 記物名(X, m, gi):
        mo = _OF式.match(s[m.end(gi):])
        if mo:
            物名.setdefault(X, set()).update((原形(w) for w in mo.group(1).split() if w not in _停))

    def 記別名(m, gi, Y):
        mo = _OF式.match(s[m.end(gi):])
        if mo:
            Z, _ = _名(mo.group(1))
            if Z and _頭(Z) != Y:
                別名[_頭(Z)] = Y
    for m in _固定.finditer(s):
        a, b, np = m.groups()
        if int(a) in 吃 or int(b) in 吃:
            continue
        X, _ = _名(np)
        if X is None:
            continue
        用(a, '固')
        用(b, '率')
        記率(X, '$', 數.列[int(b)]['值'], '固定費＋單價', m.start())
        固['$'] = 固.get('$', 0) + 數.列[int(a)]['值']
        過.append(f"固定費：${數.列[int(a)]['值']}")
    for 名, p, 角 in _編:
        if 名 in _弱 and (not 弱) or (名 == '定X價' and (not 修飾)):
            continue
        while True:
            m = None
            for mm in p.finditer(s):
                號 = [int(g) for g in re.findall('«[MN](\\d+)»', mm.group(0))]
                if not any((h in 吃 for h in 號)):
                    m = mm
                    break
            if m is None:
                break
            g = m.groups()
            if 角 == '量率':
                n, np, mk = g
                X, _ = _名(np)
                if X is None:
                    break
                X = (f'#{n}',) + X
                用(n, '量')
                用(mk, '率')
                記率(X, '$', 數.列[int(mk)]['值'], 名, m.start())
                記量(X, n, m.start(1))
                記物名(X, m, 2)
            elif 角 == '量率數':
                n, npx, n2, npy = g
                X, _ = _名(npx)
                Y, _ = _名(npy)
                if X is None or Y is None:
                    break
                X = (f'#{n}',) + X
                用(n, '量')
                用(n2, '率')
                記率(X, Y, 數.列[int(n2)]['值'], 名, m.start())
                記別名(m, 4, _頭(Y))
                記量(X, n, m.start(1))
                記物名(X, m, 2)
            elif 角 == '率數量':
                n2, npy, n, npx = g
                from 英文樣板_使用者規則一 import 問單容器
                if 數.列[int(n)]['值'] > 1 and 問單容器(npx, 問):
                    return _拒('問句指定單一容器，不取全體乘積')
                X, _ = _名(npx)
                Y, _ = _名(npy)
                if X is None or Y is None:
                    break
                X = (f'#{n}',) + X
                用(n, '量')
                用(n2, '率')
                記率(X, Y, 數.列[int(n2)]['值'], 名, m.start())
                記別名(m, 2, _頭(Y))
                記量(X, n, m.start(1))
                記物名(X, m, 4)
            elif 角 == '率錢X先':
                np, mk = g
                X, _ = _名(np)
                用(mk, '率')
                記率(X, '$', 數.列[int(mk)]['值'], 名, m.start())
            elif 角 == '率錢':
                mk, np = g
                X, _ = _名(np)
                用(mk, '率')
                記率(X, '$', 數.列[int(mk)]['值'], 名, m.start())
            elif 角 == '率數':
                n, npy, npx = g
                X, _ = _名(npx)
                Y, _ = _名(npy)
                if X is None or Y is None:
                    break
                if _頭(X) in _時 and re.search('(?:,|\\band)\\s*$', s[:m.start()]):
                    return _拒('per 期 管前面一整串（5 X, 3 Y, and 2 Z per day）')
                if re.match(',?\\s*(?:that|which|who|when|where|except|starting|other than)\\b', s[m.end():]):
                    return _拒('每 X 後面有限定子句（every day that starts with T）')
                用(n, '率')
                記率(X, Y, 數.列[int(n)]['值'], 名, m.start())
                記別名(m, 2, _頭(Y))
            elif 角 == '率數X先':
                npx, n, npy = g
                X, _ = _名(npx)
                Y, _ = _名(npy)
                if X is None or Y is None:
                    break
                用(n, '率')
                記率(X, Y, 數.列[int(n)]['值'], 名, m.start())
                記別名(m, 3, _頭(Y))
            elif 角 == '率數代':
                n, npy = g
                前們 = list(re.finditer('«N\\d+» ' + _NP, s[:m.start()]))
                X = _名(前們[-1].group(1))[0] if 前們 else None
                Y, _ = _名(npy)
                if X is None or Y is None:
                    break
                用(n, '率')
                記率(X, Y, 數.列[int(n)]['值'], 名 + f"（each one＝{' '.join(X)}）", m.start())
                記別名(m, 2, _頭(Y))
            elif 角 == '率錢代':
                mk, = g
                前們 = list(re.finditer('«N\\d+» ' + _NP, s[:m.start()]))
                X = _名(前們[-1].group(1))[0] if 前們 else None
                if X is None or 句序(前們[-1].start()) not in (句序(m.start()), 句序(m.start()) - 1):
                    break
                用(mk, '率')
                記率(X, '$', 數.列[int(mk)]['值'], 名 + f"（they＝{' '.join(X)}）", m.start())
            if 率列 and '迄' not in 率列[-1]:
                率列[-1]['迄'] = m.end()
    if not 率列:
        return _拒('讀不到單價')
    X頭們 = {_頭(r['X']) for r in 率列}
    for r in 率列:
        if r['Y'] != '$' and r['Y'] not in X頭們:
            前綴 = [r['Yt'][:i] for i in range(len(r['Yt']) - 1, 0, -1) if r['Yt'][i - 1] in X頭們]
            if 前綴:
                過.append(f"單價目標縮回：{' '.join(r['Yt'])} → {' '.join(前綴[0])}")
                r['Yt'], r['Y'] = (前綴[0], _頭(前綴[0]))
    if 固 and 模式 != '總':
        return _拒('固定費＋剩／差／均 不收')
    全修 = []
    if 修飾:
        if 固:
            return _拒('折扣／稅／小費＋固定費 不收')
        if 問修 == '折':
            if len(修飾) != 1 or 修飾[0]['類'] != '折':
                return _拒('問省多少：修飾不是恰好一個折扣')
            全修 = 修飾
        else:
            for x in 修飾:
                if x['全'] or x['類'] == '加':
                    全修.append(x)
                    continue
                if x['部分']:
                    return _拒(f"折扣「{x['文']}」只管一部分（some／only…）")
                同句 = [r for r in 率列 if r['句'] == x['句']]
                if len(同句) != 1:
                    字 = {原形(w) for w in re.findall(_W, x['句文'])}
                    同句 = [r for r in 率列 if _頭(r['X']) in 字]
                if len(同句) != 1:
                    同句 = 率列 if len(率列) == 1 else []
                if len(同句) != 1:
                    return _拒(f"折扣「{x['文']}」對不到恰好一條單價")
                r = 同句[0]
                r['v'] = r['v'] * (1 - x['p'])
                過.append(f"折扣：每 {' '.join(r['X'])} 的單價 × (1 − {x['p']})（{x['文']}）＝ {r['v']}")
    均N = None
    if 模式 == '均':
        if not _平分.search(t):
            return _拒('均：題中沒有平分字')
        均名 = 附.get('均名')
        候 = {}
        for m in re.finditer('«N(\\d+)»\\s+' + _NP, s):
            k = int(m.group(1))
            if k in 吃:
                continue
            X, _ = _名(m.group(2))
            已知 = {_頭(r['X']) for r in 率列} | {r['Y'] for r in 率列}
            對 = [i for i, w in enumerate(X or ()) if 均名 and w == 均名 or (not 均名 and w in _人字)]
            if 對 and (not set(X[對[0] + 1:]) & 已知):
                候[k] = f"{數.列[k]['值']} {m.group(2)}"
        for m in re.finditer('\\bthe «N(\\d+)» of (?:them|us)\\b', s):
            if int(m.group(1)) not in 吃:
                候[int(m.group(1))] = f"the {數.列[int(m.group(1))]['值']} of them"
        if len(候) != 1:
            return _拒(f'均：N 的出處不是恰好一個（{len(候)}）')
        k, 文 = next(iter(候.items()))
        用(k, '均')
        均N = 數.列[k]['值']
        過.append(f'均分的 N＝{均N}（出處：{文}）')
    率Y們 = {r['Y'] for r in 率列}
    if _問錢.search(問) and (not _問數.search(re.sub('how many (?:dollars|cents)', '', 問))):
        目標 = '$'
        if not _錢動.search(問):
            return _拒('問 how much 但不是問錢')
    else:
        m = _問數.search(問)
        if not m:
            return _拒('問句不是 how many NP')
        Y, _ = _名(m.group(1))
        if Y is None:
            return _拒('問句名詞讀不出')
        前綴 = [Y[:i] for i in range(len(Y), 0, -1) if Y[i - 1] in 率Y們 or Y[i - 1] in 別名]
        if not 前綴 and 模式 == '總':
            X頭 = {_頭(r['X']) for r in 率列}
            前綴 = [Y[:i] for i in range(len(Y), 0, -1) if Y[i - 1] in X頭 or (Y[i - 1] in _時 and X頭 & set(_時))]
            if 前綴:
                模式 = '除'
                附['除X'] = _頭(前綴[0])
        if not 前綴:
            return _拒('問句名詞不是任何單價的目標')
        Y = 前綴[0]
        if 模式 == '除':
            除X = 附['除X']
            除邊 = [r for r in 率列 if _頭(r['X']) == 除X]
            換 = Fraction(1)
            if not 除邊 and 除X in _時:
                for r in 率列:
                    if _頭(r['X']) in _時:
                        c = 期長(除X, _頭(r['X']), t)
                        if c:
                            除邊.append(r)
                            換 = c[0]
                            過.append(f"期長：1 {_時[除X]}＝{c[0]} {_時[_頭(r['X'])]}（{c[1]}）")
            if len(除邊) != 1:
                return _拒(f'除：每 {除X} 的單價不是恰好一條（{len(除邊)}）')
            除邊 = 除邊[0]
            if any((r is not 除邊 and _頭(r['X']) == _頭(除邊['X']) for r in 率列)):
                return _拒('除：同一個每 X 有兩條單價')
            if 除邊['X'][0].startswith('#'):
                return _拒('除：除數那條單價自己帶了量（N X with N Y）')
            目標 = 除邊['Y']
            附['除v'] = 除邊['v'] * 換
            附['除邊'] = 除邊
            過.append(f"除：問 how many {除X} → 總 {('錢' if 目標 == '$' else 目標)} ÷ 每 {除X} {附['除v']}")
        else:
            目標 = _頭(Y) if _頭(Y) in 率Y們 else 別名[_頭(Y)]
            if _頭(Y) not in 率Y們:
                過.append(f'別名：問的 {_頭(Y)} ＝ 單價表的 {目標}（Y of Z）')
        if 目標 in _時:
            return _拒('問時間')
    預算 = set()
    for m in re.finditer('«([MN])(\\d+)»', s):
        k = int(m.group(2))
        if k in 吃:
            continue
        if m.group(1) == 'M':
            if 模式 in ('剩', '差', '除') and 目標 == '$':
                if 模式 == '剩' and _預算前.search(s[max(0, m.start() - 40):m.start()]):
                    預算.add(k)
                    過.append(f"原有量（付的錢／有的錢）：${數.列[k]['值']}")
                用(k, '量')
                記量(('$',), k, m.start())
                continue
            return _拒('有一筆錢沒被單價吃掉')
        後 = s[m.end():]
        後 = re.sub('^\\s*(?:more|additional|extra|other)\\s+', ' ', 後)
        X, n_ = _名(後)
        if X is None:
            return _拒('有數後面沒有名詞')
        頭們 = {_頭(r['X']) for r in 率列} | 率Y們 | set(別名)
        前綴 = [X[:i] for i in range(len(X), 0, -1) if X[i - 1] in 頭們]
        if 前綴:
            X = 前綴[0]
        if _頭(X) in 別名 and _頭(X) not in {_頭(r['X']) for r in 率列} | 率Y們:
            X = X[:-1] + (別名[_頭(X)],)
        描 = set()
        md = re.match('\\s+(?:of|for)\\s+(?:the\\s+)?' + _NP, 後[n_:])
        if md:
            描 = {原形(w) for w in md.group(1).split()}
        用(k, '量')
        記量(X, k, m.start(), 描)
        if _六九開('打') and len(X) > 1 and (X[0] == 'dozen') and (not any(('dozen' in r['X'] for r in 率列))):
            v0, 句0, d0, k0 = 量[X].pop()
            if not 量[X]:
                del 量[X]
            量.setdefault(X[1:], []).append((v0 * 12, 句0, d0, k0))
            過.append(f"六九：{v0} dozen {' '.join(X[1:])} ＝ {v0 * 12}")
    if any((x['吃'] is None for x in 數.列)):
        return _拒('有數閒置')
    if 修飾 and (not 量) and (len(率列) == 1) and (率列[0]['Y'] == '$') and (目標 == '$'):
        X1 = 率列[0]['X']
        if not re.search('\\b(?:the|this|that|a|an|one) (?:[a-z-]+ ){0,2}' + re.escape(_頭(X1)), t):
            return _拒('單件打折：題中沒點名那一件')
        量[X1] = [(Fraction(1), 率列[0]['句'], frozenset(), -1)]
        過.append(f"數量表：{' '.join(X1)} 1（只有一件、沒給數量）")
    句文 = 題文正規.切句(s, '舊含分號')

    def 狀態變(量子):
        for X, 列 in 量子.items():
            句們_ = sorted({句 for _v, 句, _d, _k in 列})
            if len(句們_) > 1:
                return True
            if len(列) > 1:
                文 = 句文[句們_[0]] if 句們_[0] < len(句文) else ''
                if re.search('\\b(?:left|leaves?|broken|lost|loses?|remain\\w*|now|still|only|started|starts?|ended|ends?|gave|gives?|sold|sells?|ate|eats?|used|uses?|took|takes?|spent|spends?)\\b', 文):
                    return True
        return False

    def 建率(列):
        d = {}
        for r in 列:
            k = (r['X'], r['Y'])
            if k in d and d[k] != r['v']:
                raise ValueError('同一物兩個單價')
            d[k] = r['v']
        return d
    衝頭 = {}

    def 映量(量子, 率d, 寬):
        率X們 = {X for X, _Y in 率d}
        Y們 = {Y for _X, Y in 率d}

        def 配(K):
            候 = [X for X in 率X們 if _頭(X) == _頭(K)]
            對 = [X for X in 候 if X == K or K[-len(X):] == X or X[-len(K):] == K]
            if len(候) == 1 and (對 or len(候[0]) == 1 or len(K) == 1):
                return 候[0]
            if len(對) == 1:
                return 對[0]
            精 = [X for X in 候 if X == K]
            return 精[0] if len(精) == 1 else None
        表, 合鍵 = ({}, {})
        for K, vs in 量子.items():
            n = sum((v for v, _s, _d, _k in vs))
            X = 配(K)
            if X is None:
                h = _頭(K)
                if h in Y們 or (寬 and h == 目標):
                    X = ('〔Y〕', h)
                    衝頭.setdefault(h, set()).add(K[:-1])
                elif h in _時:
                    X = ('〔期〕', h)
                else:
                    return None
            表[X] = 表.get(X, 0) + n
            合鍵.setdefault(X, []).append(K)
        for X, Ks in 合鍵.items():
            if len(Ks) > 1 and any((w == a or (len(w) >= 4 and a.startswith(w)) for K in Ks for w in K[:-1] for a in _子群形容)):
                return None
        return 表

    def Σ(Y, 率d, 表, 寬, 帳, 深=0):
        if 深 > 4:
            raise ValueError('鏈太深')
        邊 = [(X, v) for (X, YY), v in 率d.items() if YY == Y]
        if not 邊 and (not 寬):
            raise ValueError(f'沒有單價通往 {Y}')
        tot = Fraction(0)
        有 = False
        for X, v in 邊:
            h = _頭(X)
            if X in 表:
                n = 表[X]
                帳['量'].add(X)
            elif ('〔Y〕', h) in 表 and (not (X[:-1] and 衝頭.get(h) and all((m and m != X[:-1] for m in 衝頭.get(h, ()))))):
                n = 表['〔Y〕', h]
                帳['量'].add(('〔Y〕', h))
            elif any((YY == h for _X, YY in 率d)):
                n, ok = Σ(h, 率d, 表, 寬, 帳, 深 + 1)
                if not ok:
                    if 寬:
                        continue
                    raise ValueError(f'{h} 沒量')
            elif h in _時 and (not _限日.search(t)):
                n = None
                for (a, P), nP in 表.items():
                    if a == '〔期〕' and P != h:
                        c = 期長(P, h, t)
                        if c:
                            n = nP * c[0]
                            帳['量'].add((a, P))
                            過.append(f'期長：{nP} {_時[P]} × {c[0]}（1 {_時[P]}＝{c[0]} {_時[h]}，{c[1]}）＝ {n} {_時[h]}')
                            break
                if n is None and 問期:
                    c = (Fraction(1), '問句本身') if 問期 == h else 期長(問期, h, t)
                    if c:
                        n = c[0]
                        帳['期'] = True
                        過.append(f'期長：問句問每 {_時.get(問期, 問期)} → {n} {_時[h]}（{c[1]}）')
                if n is None:
                    if 寬:
                        continue
                    raise ValueError(f'{h} 沒量（期長查不到）')
            else:
                if 寬:
                    continue
                raise ValueError(f'{h} 沒量')
            帳['率'].add((X, Y))
            帳.setdefault('項', []).append((深, X, Y, n, v, X in 表))
            tot += n * v
            有 = True
            過.append(f"{' '.join(X)} {n} × {v} ＝ {n * v}")
        if 寬 and 深 == 0 and (('〔Y〕', Y) in 表):
            tot += 表['〔Y〕', Y]
            帳['量'].add(('〔Y〕', Y))
            帳['直'] = 表['〔Y〕', Y]
            有 = True
            過.append(f"直接給的 {('錢' if Y == '$' else Y)}：{表['〔Y〕', Y]}")
        if not 寬:
            tot += 固.get(Y, 0)
        return (tot, 有)

    def 問子集(量子):
        全列 = [x for 列 in 量子.values() for x in 列]
        if len(全列) >= 2:
            共 = frozenset.intersection(*[d for _v, _s, d, _k in 全列])
            聯 = frozenset.union(*[d for _v, _s, d, _k in 全列])
            問字 = {原形(w) for w in re.findall(_W, 問)} - {目標} - 率Y們 - set(別名)
            return bool(聯 - 共 & 問字)
        return False

    def 用分():
        錢們 = [x for x in 數.列 if x['錢']]
        return 目標 == '$' and bool(re.search('\\bcents?\\b', 問) or (錢們 and all((x['分'] for x in 錢們)) and (not re.search('\\bdollars?\\b', 問))))

    def 收尾(值):
        if 用分():
            值 *= 100
            過.append('單位：題中的錢都是 cents → 答用 cents（×100）')
        return {'status': 'ok', '路由': '英文讀解', 'value': 值, '推測': False, '拒因': '', '過程': 過 + ['（比率表 骨架）']}
    物字 = {K: {w for w in K if not w.startswith('#')} | 物名.get(K, set()) for K in 量}
    全物字 = set().union(*物字.values()) if 物字 else set()
    全物字 |= {_頭(r['X']) for r in 率列} | 率Y們 | set(別名) | set(別名.values())
    if 模式 != '差' and 目標 == '$':
        ms = _問主式.match(問)
        冠 = bool(ms and ms.group(1))
        主 = ms.group(2) if ms else None
        if 主 in ('mr', 'mrs', 'ms', 'dr'):
            ms2 = re.match("(?:mr|mrs|ms|dr)\\.?\\s+([a-z'-]+)", 問[ms.start(2):])
            主 = ms2.group(1) if ms2 else None
        人 = {n for n in 名們 if not n.endswith('ly') and (not _減錢.fullmatch(n)) and (not _原動.fullmatch(n)) and (not _減數.fullmatch(n)) and (not re.search(f'(?:^|[.?!]\\s+){n.capitalize()}\\s+(?:are|were|cost|have|sell|come|can|will|weigh|contain|hold)\\b', q))}
        if 主 and 主 not in 人 and (主 not in _代名) and (not 冠):
            主 = None
        句主 = _句主(句文, 人)
        O = set()
        for i, 文 in enumerate(句文):
            if re.search('«[MN]\\d+»', 文):
                O |= 句主[i]
        if 主 is None or 主 in _停 - _代名:
            pass
        elif 主 in _代名:
            if 主 in _單代 and len(O) > 1:
                return _拒('問句主詞 he／she 但題中有兩個以上的人各有量')
        elif 主 in 人:
            if O - {主}:
                return _拒(f"問句主詞 {主} 不是題中唯一的買方／付方（{'／'.join(sorted(O))}）")
        else:
            w = 原形(主)
            if w not in 全物字 and w not in _統稱 and (w not in _時) and (w not in _人字):
                if O:
                    return _拒(f"問句主詞 the {主} 不是題中的人（題中買方 {'／'.join(sorted(O))}）")
                if not re.search(f'\\b{re.escape(主)}\\b', 事):
                    return _拒(f'問句主詞 {主} 題中沒出現')
            elif w in _人字 and O:
                return _拒(f"問句主詞 the {主} 不是題中的人（題中買方 {'／'.join(sorted(O))}）")

    def _直價(K):
        return any((r['Y'] == '$' and (r['X'] == K or (not r['X'][0].startswith('#') and len(r['X']) == 1 and (_頭(r['X']) == _頭(K)))) for r in 率列))
    if 模式 == '總' and 量 and (目標 == '$') and (not 固) and all((_直價(K) for K in 量)) and all((r['Y'] == '$' for r in 率列)):
        問字 = {原形(w) for w in re.findall(_W, 問) if w not in _停} - {目標} - 率Y們 - set(別名) - _統稱
        交 = {K: ws & 問字 for K, ws in 物字.items() if ws & 問字}
        中 = {K for K, a in 交.items() if not any((a < b for b in 交.values()))}
        排 = re.search('\\b(?:except|other than|besides|but not|excluding|apart from|aside from)\\b', 問)
        if 排 and (not 中):
            return _拒('問句 except 但點名的物對不到')
        選 = set(量) - 中 if 排 else 中
        if 中 and 選 != set(量):
            if not 選:
                return _拒('問句 except 把全部都排掉')
            頭選 = {_頭(K) for K in 選}
            量 = {K: v for K, v in 量.items() if K in 選}
            率列 = [r for r in 率列 if r['X'] in 選 or (not r['X'][0].startswith('#') and len(r['X']) == 1 and (_頭(r['X']) in 頭選))]
            過.append(f"問句點名單項：只算 {'、'.join((' '.join((w for w in K if not w.startswith('#'))) for K in 選))}{('（except 排除其餘）' if 排 else '')}")
        elif not 中:
            mo = re.search("\\b(?:on|for|from) (?:the |all the |all |his |her |their |its |these |those )?([a-z'-]+)", 問)
            if mo and mo.group(1) not in _停:
                w = 原形(mo.group(1))
                複 = mo.group(1).endswith('s') and w != mo.group(1)
                if 複 and w not in 全物字 and (w not in _統稱) and (w not in _時) and (not re.search(f'\\b{re.escape(mo.group(1))}\\b', 事)):
                    return _拒(f'問句點名的 {mo.group(1)} 題中沒有')
    if 模式 in ('總', '均'):
        if 狀態變(量):
            return _拒('同一物前後狀態（不是加總）')
        if 問子集(量):
            return _拒('問子集')
        try:
            率d = 建率(率列)
        except ValueError:
            return _拒('同一物兩個單價')
        表 = 映量(量, 率d, False)
        if 表 is None:
            return _拒('量對不到單價')
        帳 = {'率': set(), '量': set(), '期': False}
        try:
            值, _ = Σ(目標, 率d, 表, False, 帳)
        except (ValueError, RecursionError) as e:
            return _拒(f'Σ 走不通（{e}）')
        if 帳['率'] != set(率d) or 帳['量'] != set(表):
            return _拒('有單價或數量沒用上')
        if 問期 and (not 帳['期']):
            return _拒('問句的期沒用到')
        if 模式 == '總':
            過.append(f"{('Σ' if 全修 or 問修 else '所求（' + ('錢' if 目標 == '$' else 目標) + '）＝Σ')} 量×單價{('＋固定費' if 固 else '')} ＝ {值}")
            if (全修 or 問修) and 目標 != '$':
                return _拒('折扣／稅／小費 只收錢')
            if 問修 == '折':
                值 = 值 * 全修[0]['p']
                過.append(f"所求（省下的錢）＝Σ × {全修[0]['p']}（{全修[0]['文']}）＝ {值}")
                return 收尾(值)
            if 問修 == '加':
                加們 = [x for x in 全修 if x['類'] == '加']
                if len(加們) != 1:
                    return _拒('問稅／小費：不是恰好一個')
                if 加們[0].get('含') and os.environ.get('英文讀解_七三含稅', '1') != '0':
                    if len(全修) != 1:
                        return _拒('含稅價＋其他修飾 不收')
                    值 = 值 * 加們[0]['p'] / (1 + 加們[0]['p'])
                    過.append(f"所求（稅／小費）＝ 含稅價 × {加們[0]['p']}÷(1＋{加們[0]['p']})（{加們[0]['文']}，已含）＝ {值}")
                    return 收尾(值)
                for x in 全修:
                    if x['類'] == '折':
                        值 = 值 * (1 - x['p'])
                        過.append(f"全單折扣 × (1 − {x['p']})（{x['文']}）＝ {值}")
                值 = 值 * 加們[0]['p']
                過.append(f"所求（稅／小費）＝ × {加們[0]['p']}（{加們[0]['文']}）＝ {值}")
                return 收尾(值)
            if any((x.get('含') for x in 全修)) and os.environ.get('英文讀解_七三含稅', '1') != '0':
                return _拒('金額已含稅／小費，不再加')
            for x in 全修:
                值 = 值 * (1 - x['p'] if x['類'] == '折' else 1 + x['p'])
                過.append(f"{('全單折扣 × (1 − ' if x['類'] == '折' else '稅／小費 × (1 + ')}{x['p']})（{x['文']}）＝ {值}")
            if 全修:
                過.append(f'所求（錢）＝ {值}')
            elif not 固:
                _吐表(q, 帳, 目標, 用分())
            return 收尾(值)
        v = 值 / 均N
        if 目標 != '$' and v.denominator != 1:
            return _拒('均：個數分不整')
        過.append(f'所求（均分）＝Σ {值} ÷ N {均N} ＝ {v}')
        return 收尾(v)
    if 模式 == '除':
        if 固:
            return _拒('除：有固定費')
        if 狀態變(量):
            return _拒('同一物前後狀態（不是加總）')
        擋 = _事防(事, 問, '除')
        if 擋:
            return _拒(擋)
        if 目標 == '$' and len([1 for K, 列 in 量.items() for _x in 列 if _頭(K) == 目標]) > 1:
            return _拒('除：直接給的總量不只一筆（付的錢＋找零／前後兩個量）')
        除邊 = 附['除邊']
        if re.match('\\s*,?\\s*(?:and|plus|,)\\s*«[MN]\\d+»', s[除邊.get('迄', len(s)):]):
            return _拒('除：每 X 後面還接一串量（each basket has 4 red and 6 green）')
        率子 = [r for r in 率列 if r is not 除邊]
        try:
            率d = 建率(率子)
        except ValueError:
            return _拒('同一物兩個單價')
        表 = 映量(量, 率d, True)
        if 表 is None:
            return _拒('量對不到單價')
        帳 = {'率': set(), '量': set(), '期': False}
        直 = 表.pop(('〔Y〕', 目標), None)
        try:
            總, 有 = Σ(目標, 率d, 表, True, 帳) if 表 or 率d else (Fraction(0), False)
        except (ValueError, RecursionError) as e:
            return _拒(f'Σ 走不通（{e}）')
        if 帳['量'] != set(表) or 帳['率'] != set(率d):
            return _拒('除：有單價或數量沒用上')
        if 直 is not None and 有:
            if not re.search('\\b(?:total|altogether|in all|combined|goal)\\b', t):
                return _拒('除：直接給的量跟算出的部分混在一起、沒寫 total／goal')
            過.append(f'除：總量 {直} − 其他部分 {總} ＝ {直 - 總}')
            總 = 直 - 總
        elif 直 is not None:
            總 = 直
            過.append(f"直接給的 {('錢' if 目標 == '$' else 目標)}：{直}")
        elif not 有:
            return _拒('除：沒有總量')
        if 問期 and (not 帳['期']):
            return _拒('問句的期沒用到')
        if len([x for 列 in 量.values() for x in 列]) > 1 and re.search('\\b(?:today|yesterday|tomorrow|tonight|this (?:week|month|year|morning|afternoon|evening)|last (?:week|month|year)|on (?:mondays?|tuesdays?|wednesdays?|thursdays?|fridays?|saturdays?|sundays?))\\b', 問):
            return _拒('除：問句只問某一天／某段（子集）')
        v = 總 / 附['除v']
        if v <= 0:
            return _拒('除：結果不是正數')
        過.append(f"除：總 {總} ÷ {附['除v']} ＝ {v}")
        if v.denominator != 1:
            除X = 附['除X']
            上 = re.search('\\b(?:need|needs|needed|require[sd]?|take|takes|took|must|should|at least|minimum|fewest|least|enough)\\b', 問)
            下 = re.search('\\b(?:can|could|last|lasts|full|complete|completely|fill|fills|filled)\\b', 問)
            if 上 and 下:
                return _拒('除：除不盡、問句同時像進位又像捨去')
            if 除X in _時 and (not 上):
                return _拒('除：期數除不盡')
            if not 上 and (not 下) and re.search('\\b(?:use|uses|used|using)\\b', 問):
                return _拒('除：除不盡、問句是 use（進位捨去不明）')
            if not 上 and (not 下) and (目標 == '$' or 目標 in _量字):
                return _拒('除：被分的是可分量（錢／公升…）、問句沒寫要進位還是捨去')
            import math
            v = Fraction(math.ceil(v) if 上 else math.floor(v))
            過.append(f"除不盡：問句「{((上 or 下).group(0) if 上 or 下 else '（沒寫）')}」→ {('上取整（至少要幾個）' if 上 else '捨去（分不完的餘數不算一個）')} ＝ {v}")
        過.append(f"所求（每 {附['除X']} 的個數）＝ {v}")
        return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': 過 + ['（比率表 骨架）']}
    if 模式 == '剩':
        減0 = _減錢 if 目標 == '$' else _減數
        for 文 in 句文:
            if 減0.search(文) and (not re.search('«[MN]\\d+»', 文)):
                return _拒('剩：有用掉的句子沒有數（one cookie each day 這類沒讀到的量）')
    組們 = None
    if 模式 == '剩':
        減 = _減錢 if 目標 == '$' else _減數
        A, B = ({}, {})
        for X, 列 in 量.items():
            for it in 列:
                k = it[3]
                pos = s.find(f"«{('M' if 數.列[k]['錢'] else 'N')}{k}»")
                句起 = max(s.rfind('. ', 0, pos), s.rfind('; ', 0, pos), -1) + 1
                前 = s[句起:pos]
                if k in 預算:
                    分 = '原'
                else:
                    末減 = max([mm.end() for mm in 減.finditer(前)], default=-1)
                    末原 = max([mm.end() for mm in _原動.finditer(前) if not 減.fullmatch(mm.group(0))], default=-1)
                    if 末減 < 0 and 末原 < 0:
                        尾 = s.find('. ', pos)
                        整 = s[句起:尾 if 尾 >= 0 else len(s)]
                        分 = '減' if 減.search(整) and (not any((not 減.fullmatch(x.group(0)) for x in _原動.finditer(整)))) else '原'
                    else:
                        分 = '減' if 末減 > 末原 else '原'
                (B if 分 == '減' else A).setdefault(X, []).append(it)
        if '--不要讀解_六二重提' not in sys.argv and os.environ.get('英文讀解_六二重提', '1') != '0':
            for X, 列 in list(B.items()):
                for it in 列:
                    k = it[3]
                    pos = s.find(f"«{('M' if 數.列[k]['錢'] else 'N')}{k}»")
                    if pos < 0 or not re.search('\\bthe (?:same )?$', s[max(0, pos - 9):pos]):
                        continue
                    前列 = [x for x in A.get(X, []) if 數.列[x[3]]['值'] == 數.列[k]['值'] and s.find(f"«{('M' if 數.列[x[3]]['錢'] else 'N')}{x[3]}»") < pos]
                    if len(前列) == 1:
                        A[X].remove(前列[0])
                        if not A[X]:
                            del A[X]
                        過.append(f"（讀英文六二 重提：the {數.列[k]['值']} {(X if isinstance(X, str) else ' '.join(X))} 是前文同一批，原有組不重算）")
        組們 = [('原有', 率列, A), ('用掉', 率列, B)]
    else:
        右 = 附.get('右', '')
        左 = 附.get('左', '')
        左字 = {原形(w) for w in re.findall(_W, 左)}
        右字 = {原形(w) for w in re.findall(_W, 右)}
        try:
            率d0 = 建率(率列)
        except ValueError:
            率d0 = None
        if 率d0 is not None and 右:
            A, B = ({}, {})
            ok = True
            for X, 列 in 量.items():
                字 = set(X)
                a_, b_ = (bool(字 & 左字), bool(字 & 右字))
                if a_ == b_:
                    ok = False
                    break
                (A if a_ else B).setdefault(X, []).extend(列)
            if ok and A and B:
                組們 = [('前方', 率列, A), ('後方', 率列, B)]
                過.append('差：兩方用問句點名的物分')
        if 組們 is None:
            問名 = [w for w in re.findall(_W, 左) if w in 名們]
            後名 = [w for w in re.findall(_W, 右) if w in 名們]
            if len(set(問名)) != 1:
                return _拒('差：問句前方不是恰好一個人名')
            a = 問名[0]
            if 後名:
                if len(set(後名)) != 1:
                    return _拒('差：than 後不是恰好一個人名')
                b = 後名[0]
            else:
                別 = 名們 - {a}
                if len(別) != 1:
                    return _拒('差：沒寫 than 而且題中人名不是兩個')
                b = next(iter(別))
            if a == b:
                return _拒('差：兩方同一人')
            句方 = []
            上 = None
            for 文 in 句文:
                有a = re.search(f'\\b{a}\\b', 文) is not None
                有b = re.search(f'\\b{b}\\b', 文) is not None
                if 有a and 有b:
                    方 = '混'
                elif 有a or 有b:
                    方 = a if 有a else b
                elif re.match('(?:then |also |later |next )?(?:he|she|his|her|they|their|it)\\b', 文) and 上:
                    方 = 上
                else:
                    方 = '共'
                句方.append(方)
                if 方 in (a, b):
                    上 = 方

            def 方(句):
                return 句方[句] if 句 < len(句方) else '共'
            A, B = ({}, {})
            for X, 列 in 量.items():
                for it in 列:
                    f = 方(it[1])
                    if f not in (a, b):
                        return _拒('差：有量的句子分不出是哪一方')
                    (A if f == a else B).setdefault(X, []).append(it)
            率A = [r for r in 率列 if 方(r['句']) in (a, '共')]
            率B = [r for r in 率列 if 方(r['句']) in (b, '共')]
            if any((方(r['句']) == '混' for r in 率列)):
                return _拒('差：單價句兩方都點名')
            組們 = [(a, 率A, A), (b, 率B, B)]
            過.append(f'差：兩方用人名分（{a}／{b}）')
    值們, 帳們 = ([], [])
    用率總 = set()
    for 名_, 率子, 量子 in 組們:
        if not 量子:
            return _拒(f'{模式}：{名_} 那組沒有量')
        if 狀態變(量子):
            return _拒('同一物前後狀態（不是加總）')
        try:
            率d = 建率(率子)
        except ValueError:
            return _拒('同一物兩個單價')
        表 = 映量(量子, 率d, True)
        if 表 is None:
            return _拒('量對不到單價')
        帳 = {'率': set(), '量': set(), '期': False}
        try:
            v, 有 = Σ(目標, 率d, 表, True, 帳)
        except (ValueError, RecursionError) as e:
            return _拒(f'Σ 走不通（{e}）')
        if not 有 or 帳['量'] != set(表):
            return _拒(f'{模式}：{名_} 那組有量沒用上')
        if 問期 and (not 帳['期']):
            return _拒('問句的期沒用到')
        用率總 |= {id(r) for r in 率子 if (r['X'], r['Y']) in 帳['率']}
        帳們.append(帳)
        值們.append(v)
        過.append(f'{名_}：Σ ＝ {v}')
    if 用率總 != {id(r) for r in 率列}:
        return _拒('有單價沒用上')
    if 模式 == '剩' and os.environ.get('比率表剩同筆拒', '1') != '0' and (len(組們) == 2) and (帳們[0]['率'] == 帳們[1]['率']) and (帳們[0]['量'] == 帳們[1]['量']) and (值們[0] == 值們[1]) and ({id(r) for r in 組們[0][1]} == {id(r) for r in 組們[1][1]}):
        return _拒('剩：原有和用掉是同一筆量（沒有起始量）')
    if 模式 == '剩':
        值 = 值們[0] - 值們[1]
        if 值 < 0:
            return _拒('剩：原有量比用掉的少')
        過.append(f'所求（剩下）＝原有 {值們[0]} − 用掉 {值們[1]} ＝ {值}')
        if not 固:
            _吐表(q, 帳們[1], 目標, 用分(), 原帳=帳們[0])
    else:
        值 = 值們[0] - 值們[1] if 附.get('比') == 'more' else 值們[1] - 值們[0]
        if 值 <= 0:
            return _拒('差：相減不是正數')
        過.append(f'所求（差）＝{值們[0]} 與 {值們[1]} 相差 {值}')
    return 收尾(值)
比率表來源 = '比率表'

def _吐表(q, 帳, 目標, 分, 原帳=None):
    if os.environ.get('比率表吐表', '1') in ('0', 'false', 'False') or 分:
        return None
    原項 = 原帳.get('項') or [] if 原帳 else []
    項 = 帳.get('項') or []
    全 = 原項 + 項
    if not 項 or any((d != 0 or not 直 or Y != 目標 for d, X, Y, n, v, 直 in 全)) or '直' in 帳:
        return None
    if 原帳 is not None and (not 原項) and (原帳.get('直') is None):
        return None
    名們 = [' '.join((w for w in X if not w.startswith('#'))) or 'item' for _d, X, _Y, _n, _v, _直 in 全]
    名們 = [n + (f' {i + 1}' if 名們.count(n) > 1 else '') for i, n in enumerate(名們)]
    import 事實表句型 as 句
    import 事實旁路 as FB
    表 = 句.組成合計表('比率表 骨架（Σ 量×單價，求解前吐表）', 名們, ['dollar' if 目標 == '$' else 目標], [(n, i + len(原項)) for i, (_d, _X, _Y, n, _v, _直) in enumerate(項)], 已知=[(i, 0, v) for i, (_d, _X, _Y, _n, v, _直) in enumerate(全)], 剩=原帳.get('直') if 原帳 else None, 每件需要=目標 != '$', 原組=[(n, i) for i, (_d, _X, _Y, n, _v, _直) in enumerate(原項)])
    FB.吐(q, 比率表來源, 表)
    return 表

def 掛(q, r):
    if r.get('status') == 'ok' or not 開():
        return r
    try:
        x = 試(q)
    except Exception:
        x = None
    if x and r.get('雙解') is not None and ('雙解' not in x):
        x = {**x, '雙解': r['雙解']}
    return x or r
if __name__ == '__main__':
    for a in sys.argv[1:]:
        if not a.startswith('--'):
            x = 試(a)
            print(x if x else f'拒：{拒因()}')
