# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
import 英文樣板_A1四十九 as C
import 英文樣板_A1五十一 as E
import 英文樣板_A1五十二 as F
import 題文正規
_我 = 'A1線第六十二任'
_ok = C._ok
_N = E._N
_數RX = F._數RX

def _四二剝中():
    ER = sys.modules.get('英文讀解')
    return bool(ER is not None and getattr(ER, '_四二剝中', None))

def 全關62():
    return os.environ.get('A1六十二') == '0' or F.全關61() or _四二剝中()

def _數們(s):
    return [Fraction(m.group(0)) for m in re.finditer(_數RX, s)]

def _頭u(後):
    m = re.match('\\s*([A-Za-z]+)', 後)
    if m:
        w = m.group(1).lower()
        w = {'m': 'meters', 'ft': 'feet', 'in': 'inches', 'g': 'grams'}.get(w, w) if w in ('m', 'ft', 'g') else w
        if F._別名.get(w, w) in F._單位 or w in F._單位:
            return F._別名.get(w, w)
    return E._頭(後)
_接 = '(?:,? and|,? while|,? but|;)'
_省停 = '(?=\\s*(?:[,.?;!]|$| and\\b| while\\b| on\\b| in\\b| at\\b| from\\b| to\\b| during\\b| for\\b| this\\b| last\\b| that\\b| today\\b| yesterday\\b))'

def _補物(s):
    ms = list(re.finditer(_數RX, s))
    if len(ms) < 2:
        return s
    m0 = ms[0]
    後 = s[m0.end():]
    頭 = E._頭(後)
    if not 頭:
        return s
    片 = re.match(f"\\s*((?:[A-Za-z'-]+ ){{0,3}}?{re.escape(頭)})\\b", 後, re.I)
    if not 片 or re.search('(?i)\\b(?:of|the|a|an)\\b', 片.group(1)):
        return s
    物 = 片.group(1)
    out = s
    for m in reversed(ms[1:]):
        前 = s[:m.start()]
        if not re.search(f'(?i){_接}\\s+[^,.;?]*$', 前):
            continue
        if E._頭(s[m.end():]):
            continue
        if not re.match(_省停, s[m.end():]):
            continue
        out = out[:m.end()] + ' ' + 物 + out[m.end():]
    return out
_關係詞 = "(?i)\\b(?:some|all|rest|each|every|same|equal\\w*|half|halves|twice|double\\w*|triple\\w*|more|less|fewer|than|left|gave|give\\w*|lost|lose\\w*|sold|sell\\w*|ate|eat\\w*|spent|spend\\w*|both|none|only|other|another|remain\\w*|except|times|split\\w*|shar\\w*|divid\\w*|per|total\\w*|together|altogether|but|instead|already|never|no|not|n't|dozens?|pairs?|couple|twins?|triplets?|weeks?|days?|hours?|months?|years?|minutes?|most|least|few|several|many|much|whole|entire|bought|buy\\w*|paid|pay\\w*|cost\\w*|price\\w*|money|dollars?|cents?|kept|keep\\w*|used|use\\w*|broke\\w*|threw|throw\\w*|took|take\\w*|got|get\\w*|found|find\\w*|received?|lent|borrow\\w*|return\\w*|donat\\w*|discount|tax|tip|fee|extra|additional|spare|first|second|third|last|next|then|after|before|later|earlier|initially|originally|start\\w*|begin\\w*|once|again|twice|everyone|everybody|nobody|anyone|himself|herself|themselves|including|include\\w*|also|too|as well|one|single|alone|none)\\b"

def _剝背景(句們):
    out = []
    for i, s in enumerate(句們):
        有名 = set(re.findall('\\b[A-Z][a-z]+\\b', s)) - E._非名60
        if i == len(句們) - 1 or re.search('\\d', s) or re.search(_關係詞, s) or 有名:
            out.append(s)
    return out

def _改寫(q):
    t = E._正(q)
    句 = 題文正規.切句(t, '舊')
    句 = [_補物(s) for s in _剝背景(句)]
    t2 = ' '.join(句)
    t2 = re.sub('(?i)\\bhow many ([a-z ]+?) would there be\\b', 'how many \\1 are there', t2)
    t2 = re.sub('(?i)\\bhow many ([a-z ]+?) would that be\\b', 'how many \\1 is that', t2)
    t2 = re.sub('(?i)\\bhow many ([a-z ]+?) would (they|he|she|we) (buy|need|use|have|get|make|sell|bring)\\b', lambda m: f'how many {m.group(1)} did {m.group(2)} {m.group(3)}', t2)
    m = re.search('(?i)\\bfor each (?:one )?of them\\b', t2)
    if m:
        前 = t2[:m.start()]
        件 = [(x.group(0), E._頭(前[x.end():])) for x in re.finditer(_數RX, 前)]
        件 = [(n, h) for n, h in 件 if h]
        if len(件) >= 1:
            h = 件[0][1]
            單 = h[:-1] if h.endswith('s') and (not h.endswith('ss')) else h
            t2 = t2[:m.start()] + f'for each {單}' + t2[m.end():]
    return t2

def 省略補述(q):
    if 全關62():
        return None
    t2 = _改寫(q)
    if t2 == E._正(q):
        return None
    for s in 題文正規.切句(t2, '舊'):
        mk = re.search('\\b([A-Z][a-z]+) and (?:his|her|their) (?:brother|sister|friend|mother|father|mom|dad|cousin|son|daughter|wife|husband|family|parents|friends)\\b', s)
        if mk and (not re.search('\\d', s)):
            數名 = {w for x in 題文正規.切句(t2, '舊') if re.search('\\d', x) for w in re.findall('\\b[A-Z][a-z]+\\b', x)} - E._非名60
            if 數名 - {mk.group(1)}:
                return None
    for 名, f in F.說法們:
        try:
            r = f(t2)
        except Exception:
            r = None
        if r is not None and r.get('status') == 'ok':
            r = dict(r)
            r['過程'] = [f'省略補述（{_我}）：補完整句子 → {t2}', f'交 {名} 重讀'] + list(r.get('過程', []))
            return r
    return None

def m2_句含(s, n):
    return re.search('(?<![\\d.])' + re.escape(n) + '(?![\\d])', s) is not None
_拿 = '(?:gave(?: away)?|gives(?: away)?|donated|sold|used(?: up)?|ate|lost|threw(?: away)?|spent|got rid of|washed|climbed|completed|finished|read|went|left|broke|removed|deleted|gave out|handed out|took|drank|popped|cut)'
_剩問 = "\\b(?:left|remain(?:s|ed|ing)?|still|didn't|did not|don't|do not|doesn't|went away|go away|gone|forget|forgot|unchecked|unsold|unused|uneaten|empty)\\b"
_禁 = '(?i)\\b(?:each|per|every|times|twice|double|triple|thrice|half|halves|quarter|percent|average|ratio|more|less|fewer|than|another|additional|extra|again|bought|buys|got|gets|found|finds|received|receives|won|earned|collected|picked|added|adds|made|baked|plus|minus|twice|both|together|altogether|in all|total|first|second|third|last|rest)\\b|%|\\d+/\\d+'

def 兩數剩差(q):
    if 全關62():
        return None
    r = F._拆問(q)
    if not r:
        return None
    陳們, 問 = r
    陳文 = ' '.join(陳們)
    全 = 陳文 + ' ' + 問
    if len(_數們(全)) != 2 or _數們(問):
        return None
    if not re.search(_剩問, 問, re.I) or re.search('(?i)\\b(?:at first|originally|initially|in all|altogether|total|start|begin|before|each|per|more|than)\\b', 問):
        return None
    陳查 = re.sub('(?i)\\bgot rid of\\b', 'removed', 陳文)
    陳查 = re.sub(f'(?i)\\bbought\\b(?P<x>[a-z ]{{0,40}}?) for (?P<n>{_N}) dollars\\b', 'spent \\g<n> dollars on\\g<x>', 陳查)
    if re.search(_禁, 陳查):
        return None
    陳文 = 陳查
    ms = list(re.finditer(_數RX, 陳文))
    a, b = (Fraction(ms[0].group(0)), Fraction(ms[1].group(0)))
    整 = 部 = None
    m = re.search(f'(?i)(?P<n>{_N}) (?:(?P<x>[a-z]+(?: [a-z]+)?) )?out of (?:the |all |her |his |their )?(?P<m>{_N})\\b', 陳文)
    if m:
        部, 整 = (Fraction(m.group('n')), Fraction(m.group('m')))
    if 整 is None:
        m = re.search(f'(?i)\\b{_拿} (?P<n>{_N}) [a-z ]{{0,30}}?\\bfrom (?:her|his|their|the|its|our|my) (?:entire |whole )?(?:collection|stock|supply|original|batch|pile|set|box|bag) of (?P<m>{_N})\\b', 陳文)
        if m:
            部, 整 = (Fraction(m.group('n')), Fraction(m.group('m')))
    if 整 is None:
        m = re.search(f'(?i)(?P<n>{_N}) [a-z ]{{0,30}}?\\b(?:were|was|are|is) left from (?:the|their|its|her|his) original (?P<m>{_N})\\b', 陳文)
        if m:
            if not re.search('(?i)\\b(?:went away|left|gone|moved away|flew away|ran away|go away)\\b', 問) or re.search('(?i)\\b(?:are|were|is|was) left\\b', 問):
                return None
            部, 整 = (Fraction(m.group('n')), Fraction(m.group('m')))
            v = 整 - 部
            return _ok(v, [f'兩數剩差：原有 {整}，留下 {部}，問走掉的 → {整}−{部}＝{v}']) if v > 0 else None
    if 整 is None:
        if len(陳們) < 1:
            return None
        s0 = None
        for i, s in enumerate(陳們):
            if re.search(_數RX, s):
                s0 = i
                break
        m1 = re.search(f'(?i)\\b(?:had|has|have|having|there (?:are|were|is|was)|needed to [a-z]+|needs to [a-z]+|is|was|memorized|sent out|ordered|wrote|has saved|had saved)\\b(?: [a-z]+){{0,2}}? (?P<m>{_N})\\b', 陳文)
        m2 = re.search(f'(?i)\\b(?:already |only )?{_拿}\\b(?: away| out| off| up)?(?: [a-z]+){{0,2}}? (?P<n>{_N})\\b', 陳文)
        if not m1 or not m2 or m1.start() >= m2.start():
            return None
        整, 部 = (Fraction(m1.group('m')), Fraction(m2.group('n')))
    if 整 is None or 部 is None or {整, 部} != {a, b} or (整 <= 部):
        return None
    名0 = set(re.findall('\\b[A-Z][a-z]+\\b', 陳文[:ms[0].start()])) - E._非名60
    名1 = set(re.findall('\\b[A-Z][a-z]+\\b', 陳文[ms[0].end():ms[1].start()])) - E._非名60
    if 名1 - 名0:
        return None
    if '--不要讀解_六二旁人拿' not in sys.argv and os.environ.get('英文讀解_六二旁人拿', '1') != '0':
        句2 = next((s for s in 陳們 if m2_句含(s, ms[1].group(0))), '') if 整 is not None else ''
        if re.search('(?i)(?:^|[.,;]\\s*|\\band\\s+)(?:his|her|their|my|our|your|a|an|the|one of (?:his|her|their)) (?:[a-z]+ )?(?:brother|sister|friend|mother|father|mom|dad|mum|son|daughter|cousin|aunt|uncle|neighbou?r|wife|husband|grandma|grandpa|grandmother|grandfather|teacher|classmate|roommate|partner|boss|coworker|parents?|kids?|children|child|dog|cat|baby)s?\\b', 句2) and (not re.search("(?i)\\bof (?:his|her|their|its) \\w+|\\bfrom (?:him|her|them)\\b|\\b[A-Z][a-z]+'s\\b", 句2)):
            return None
    頭a = E._頭(陳文[ms[0].end():])
    頭b = E._頭(陳文[ms[1].end():])
    if 頭a and 頭b and (not E._同(頭a, 頭b)):
        if not (頭a in ('of',) or 頭b in ('of',)):
            return None
    物 = 頭a or 頭b
    問物 = E._頭(re.sub('(?i)^how (?:many|much) ', '', 問))
    if 物 and 問物 and (not E._同(物, 問物)) and (問物 not in ('money',)):
        if not (問物 in ('sets',) and 物 in ('sets',)):
            return None
    if re.match('(?i)how much money\\b', 問) and (not re.search('(?i)\\bdollars?\\b|\\bcents?\\b', 陳文)):
        return None
    v = 整 - 部
    return _ok(v, [f'兩數剩差：整體 {整}，拿走／用掉 {部}，問剩下 → {整}−{部}＝{v}'])
_比詞 = {'more': 1, 'longer': 1, 'taller': 1, 'higher': 1, 'heavier': 1, 'farther': 1, 'further': 1, 'older': 1, 'bigger': 1, 'deeper': 1, 'wider': 1, 'larger': 1, 'greater': 1, 'fewer': -1, 'less': -1, 'shorter': -1, 'lower': -1, 'lighter': -1, 'younger': -1, 'smaller': -1, 'cheaper': -1, 'behind': 0}
_陳禁 = '(?i)\\b(?:more|less|fewer|than|longer|shorter|taller|higher|lower|older|younger|heavier|lighter|farther|bigger|smaller|cheaper|wider|deeper|larger|greater|times|twice|double|triple|half|each|per|every|percent|average|another|additional|extra|left|remain\\w*|rest|total|altogether|together|in all|gave|lost|sold|ate|spent|bought|got|found|received|added|used|cut|took|both|all)\\b|%|\\d+/\\d+'

def 兩數比差(q):
    if 全關62():
        return None
    t = E._正(q)
    t = re.sub('(?<=\\d)(m|cm|km|ft|kg|g)\\b', ' \\1', t)
    r = F._拆問(t)
    if not r:
        return None
    陳們, 問 = r
    陳文 = ' '.join(陳們)
    mq = re.match('(?i)how (?:many|much) (?:[a-z]+ ){0,3}?(?P<c>more|fewer|less|longer|shorter|taller|higher|lower|heavier|lighter|farther|further|older|younger|bigger|smaller|deeper|wider|larger|greater|cheaper)\\b', 問)
    if not mq:
        mq = re.match('(?i)how much (?P<c>longer|shorter|taller|higher|lower|heavier|lighter|farther|further|older|younger|bigger|smaller|deeper|wider|larger|greater|cheaper)\\b', 問)
    if not mq:
        mq = re.match('(?i)how many (?:[a-z]+ ){0,2}?did (?:he|she|they|[A-Z][a-z]+) (?:fell|fall|fallen) (?P<c>behind)\\b', 問)
    if not mq:
        return None
    方 = _比詞[mq.group('c').lower()]
    mi = re.search(',? if (.+?)\\?$', 問)
    if mi:
        陳們 = 陳們 + [mi.group(1)]
        陳文 = ' '.join(陳們)
        問 = 問[:mi.start()] + '?'
    if re.search('(?i)\\b(?:times|twice|half|each|per|every|percent|left|remain\\w*|after|before|now|still|total|altogether|in all|average|both|together|combined|fill|filled|full|last|complete|finish|container|box|boxes|bag|bags|pack|packs|package|row|rows|group|groups)\\b|%', 問):
        return None
    if re.search('(?i)\\b(?:hold|holds|can hold|fits?|can fit|capacity|carry|carries|in a|per|each|every)\\b', ' '.join((s for s in 陳們 if re.search(_數RX, s)))):
        return None
    數陳 = ' '.join((s for s in 陳們 if re.search(_數RX, s)))
    背陳 = ' '.join((s for s in 陳們 if not re.search(_數RX, s)))
    if re.search('(?i)\\b(?:more|less|fewer|than|times|twice|double|triple|half|left|remain\\w*|rest|initially|originally|at first|survived?|died|grown|instead|except)\\b', 背陳):
        return None
    if re.search(_陳禁.replace('total|', ''), 數陳) or re.search('(?i)\\btotal\\b(?! of)|\\b(?:initially|originally|at first|grown|died|survived|then|after|before|now|later)\\b', 數陳):
        if re.search(_陳禁.replace('|gave|lost|sold|ate|spent|bought|got|found|received|added|used|cut|took', '').replace('total|', ''), 數陳) or re.search('(?i)\\btotal\\b(?! of)|\\b(?:initially|originally|at first|grown|died|survived|then|after|before|now|later)\\b', 數陳):
            return None
        dm = list(re.finditer(_數RX, 數陳))
        if len(dm) != 2:
            return None
        段們 = [數陳[:dm[0].start()], 數陳[dm[0].end():dm[1].start()]]
        主們 = [set(re.findall('\\b[A-Z][a-z]+\\b', c)) - E._非名60 - {'At', 'In', 'On', 'During', 'For'} for c in 段們]
        if not 主們[0] or not 主們[1] or 主們[0] & 主們[1] or re.search('(?i)^\\W*(?:he|she|they|it|then)\\b|\\b(?:he|she|they|it)\\b', 段們[1]):
            return None
    全 = 陳文 + '. ' + 問
    ms = list(re.finditer(_數RX, 全))
    if len(ms) != 2:
        return None
    for m in ms:
        if m.start() >= len(陳文) + 2 and (not re.search('(?i)\\b(?:compared to|compared with|than)\\s*$', 全[:m.start()])):
            return None
    a, b = (Fraction(ms[0].group(0)), Fraction(ms[1].group(0)))
    if a == b:
        return None
    頭a = _頭u(全[ms[0].end():])
    頭b = _頭u(全[ms[1].end():])
    if 頭a and 頭b and (not E._同(頭a, 頭b)):
        return None
    料a = re.match('\\s*[a-z]+ of (?:the )?([a-z]+(?: [a-z]+)?)', 全[ms[0].end():])
    料b = re.match('\\s*[a-z]+ of (?:the )?([a-z]+(?: [a-z]+)?)', 全[ms[1].end():])
    if 料a and 料b and (not E._同(E._頭(料a.group(1)) or 料a.group(1), E._頭(料b.group(1)) or 料b.group(1))):
        return None
    if re.search('(?i)\\b(?:money|dollars?|cents?)\\b', 問) and (not ((頭a or '') in _錢 or (頭b or '') in _錢)):
        return None
    if re.search('(?i)\\b(?:year|grade|page|room|chapter|level|number|no|class|route|bus|floor)\\s*$', 全[:ms[0].start()]) or re.search('(?i)\\b(?:year|grade|page|room|chapter|level|number|no|class|route|bus|floor)\\s*$', 全[:ms[1].start()]):
        return None
    需型 = bool(re.search('(?i)\\b(?:need|needs|needed)\\b', 問))
    if 需型:
        句a = 全[max(0, 全.rfind('. ', 0, ms[0].start())):ms[0].start()]
        句b = 全[max(0, 全.rfind('. ', 0, ms[1].start()), ms[0].end()):ms[1].start()]
        目RX = '(?i)\\b(?:need|needs|needed|wants?|wanted|costs?|requires?|required|goal|must|total of|to reach|to have|to buy|to collect|to gather|to make|to raise)\\b'
        目 = [bool(re.search(目RX, 句a)), bool(re.search(目RX, 句b))]
        if 目[0] == 目[1]:
            需型 = '綁'
        else:
            目值, 有值 = (a, b) if 目[0] else (b, a)
            if 有值 >= 目值:
                return None
            名a = set(re.findall('\\b[A-Z][a-z]+\\b', 句a)) - E._非名60
            名b = set(re.findall('\\b[A-Z][a-z]+\\b', 句b)) - E._非名60
            if 名a and 名b and (not 名a & 名b):
                return None
    mv = re.search('(?i)\\b(?:did|does|do|will|would|can|could)\\s+(?:[A-Z][a-z]+|he|she|they|it|we|you|i|the [a-z]+)\\s+([a-z]+)', 問)
    if mv and mv.group(1).lower() not in ('have', 'has', 'get', 'got', 'own', 'need', 'collect', 'make'):
        v = mv.group(1).lower()

        def 有動(s):
            return any((F._詞幹(w) == F._詞幹(v) for w in re.findall('[a-z]+', s.lower())))
        if 有動(全[:ms[0].start()] + 全[ms[0].start():ms[1].start()]) and (not 有動(全[ms[0].end():ms[1].start()])) and re.search('(?i)\\b(?:wrote|ate|sold|bought|made|read|drew|ran|walked|swam|painted|baked|cooked|played|sang|built|found|caught|picked|planted)\\b', 全[ms[0].end():ms[1].start()]):
            return None

    def 子句(m):
        lo = max((全.rfind(x, 0, m.start()) for x in (', ', ' and ', ' while ', '. ', '; ')))
        hi_c = [全.find(x, m.end()) for x in (', ', ' and ', ' while ', '. ', '; ', '?')]
        hi_c = [x for x in hi_c if x >= 0]
        hi = min(hi_c) if hi_c else len(全)
        return 全[max(0, lo):hi]
    ca, cb = (子句(ms[0]), 子句(ms[1]))
    qs = re.sub('(?i)^how (?:many|much) (?:[a-z]+ ){0,3}?' + mq.group('c') + '\\b', '', 問)
    qs = re.sub('(?i)\\bthan\\b.*$|\\bcompared (?:to|with)\\b.*$', '', qs)
    詞 = [w for w in re.findall("[A-Za-z']+", qs) if len(w) >= 3 and w.lower() not in F._泛 and (w.lower() not in ('does', 'did', 'have', 'has', 'had', 'was', 'were', 'the', 'cost', 'costs', 'get', 'got', 'need', 'needs', 'can', 'will', 'would', 'much'))]
    綁 = set()
    for w in 詞:
        wa, wb = (F._同字(w.lower(), ca), F._同字(w.lower(), cb))
        if wa and (not wb):
            綁.add('a')
        elif wb and (not wa):
            綁.add('b')
    if len(綁) > 1:
        return None
    mt = re.search('(?i)\\bthan (.+?)\\?$', 問)
    if mt and (not re.search(_數RX, mt.group(1))):
        than詞 = [w for w in re.findall("[A-Za-z']+", mt.group(1)) if len(w) >= 3 and w.lower() not in F._泛 and (w.lower() not in ('those', 'that', 'which', 'ones', 'the'))]
        if not than詞 or not any((F._同字(w.lower(), ca) or F._同字(w.lower(), cb) for w in than詞)):
            return None
    大, 小 = (a, b) if a > b else (b, a)
    if 需型 == '綁':
        if not 綁 or (a if 'a' in 綁 else b) != 小:
            return None
    elif 綁 and 方 != 0 and (not 需型):
        邊 = a if 'a' in 綁 else b
        要 = 大 if 方 > 0 else 小
        if 方 > 0 and re.search('(?i)\\b(?:need|needs|needed|should|must|to buy|to get|to make)\\b', 問):
            要 = 小
        if 邊 != 要:
            return None
    v = 大 - 小
    return _ok(v, [f"兩數比差：{a}（{ca.strip(' ,.')}）與 {b}（{cb.strip(' ,.')}）問 {mq.group('c')} → {大}−{小}＝{v}"])
_人 = {'people', 'persons', 'person', 'employees', 'employee', 'workers', 'worker', 'guests', 'guest', 'friends', 'friend', 'students', 'student', 'kids', 'kid', 'children', 'child', 'players', 'player', 'members', 'member', 'classmates', 'classmate', 'passengers', 'passenger', 'customers', 'customer', 'visitors', 'visitor', 'volunteers', 'volunteer', 'boys', 'girls', 'men', 'women', 'adults', 'campers', 'them', 'us', 'siblings', 'cousins', 'relatives', 'teammates'}
_錢 = {'dollars', 'dollar', 'cents', 'cent', 'money'}
_每動 = '(?:has|have|had|having|holds?|holding|contains?|containing|gets?|got|earns?|earned|pays?|paid|costs?|weighs?|needs?|scored|with|is|was|are|were|can hold|can carry|can take|takes?|receives?|received|ate|eats|gave|gives|read|reads|makes?|made|sold|sells|uses?|used|spends?|spent|did|does)'

def _名同(a, b):
    if not a or not b:
        return False
    a, b = (a.lower(), b.lower())
    a1, b1 = (F._別名.get(a, a), F._別名.get(b, b))
    if a1 in F._單位 or b1 in F._單位:
        return E._同(a1, b1)
    if E._同(a, b) or F._名合(a, b):
        return True
    if a in _人 and b in _人:
        return True
    return a in _錢 and b in _錢

def _數名(s, m):
    後 = s[m.end():]
    mm = re.match('\\s+of (?:them|us)\\b', 後)
    if mm:
        return 'them'
    mm = re.match('\\s+of (?:the|her|his|their) ', 後)
    if mm:
        後 = 後[mm.end() - 1:]
    return E._頭(後)

def 兩數乘除(q):
    if 全關62():
        return None
    r = F._拆問(q)
    if not r:
        return None
    陳們, 問 = r
    陳文 = ' '.join(陳們)
    數陳們 = [s for s in 陳們 if re.search(_數RX, s)]
    數陳 = ' '.join(數陳們)
    背陳 = ' '.join((s for s in 陳們 if not re.search(_數RX, s)))
    陳數名 = {re.sub('\\s+', ' ', m.group(0)).lower() for m in re.finditer(f'(?<![\\w/:.]){_N} [a-z]+', 陳文)}
    陳文 = re.sub(f'(?i)\\bthere (?:are|were) (?P<n>{_N}) of (?:them|us) including [A-Z][a-z]+\\b', 'there are \\g<n> people', 陳文)
    數陳們 = [re.sub(f'(?i)\\bthere (?:are|were) (?P<n>{_N}) of (?:them|us) including [A-Z][a-z]+\\b', 'there are \\g<n> people', s) for s in 數陳們]
    數陳們 = [re.sub('^(?:After|When|As|Since|Once) [^,\\d]+, ', '', s) for s in 數陳們]
    數陳 = ' '.join(數陳們)
    陳值 = {Fraction(m.group(0)) for m in re.finditer(_數RX, 陳文)}
    問數 = [m for m in re.finditer(_數RX, 問) if not (Fraction(m.group(0)) in 陳值 and re.search('(?i)\\b(?:each of|all|the)\\s*$', 問[:m.start()]))]
    if 問數 or len(re.findall(_數RX, 陳文)) != 2:
        return None
    for m in reversed(list(re.finditer(_數RX, 問))):
        問 = 問[:m.start()] + 問[m.end():]
    問 = re.sub('\\s{2,}', ' ', 問)
    if re.search('(?i)\\b(?:more|less|fewer|than|times|twice|double|triple|half|left|remain\\w*|rest|except|extra|additional|another|plus|minus|discount|off|tax|tip|fee|shipping|delivery|percent|already|then|after|before|later|but|lost|gave away|broke|threw|initially|originally|at first|ratio|average|some|several|including|includ\\w*|himself|herself|themselves|myself|yourself|and (?:his|her|their|my) [a-z]+|both|either|or)\\b|%|\\d+/\\d+|\\d+\\.\\d+', 數陳):
        return None
    if re.search('(?i)\\b(?:more|less|fewer|than|times|twice|double|triple|half|left|remain\\w*|rest|except|lost|broke|threw|ate|spent|sold|gave|some of|none|only|instead|but)\\b', 背陳):
        return None
    if re.search('(?i)\\b(?:left|remain\\w*|more|less|fewer|than|times|twice|half|rest|extra|change|difference|average|after|before|now|still|else|other|others|except|including|altogether if)\\b|\\d', 問):
        return None
    ms = list(re.finditer(_數RX, 陳文))
    nums = [Fraction(m.group(0)) for m in ms]
    名們 = [_數名(陳文, m) for m in ms]
    import 英文讀解_A1九六 as _96
    if _96.擋乘除(背陳, 名們):
        return None
    ql = 問.lower()
    每問 = bool(re.search('(?i)\\b(?:each|per|every|apiece)\\b|\\bin one\\b|\\ba (?:day|week|month|year|hour|minute)\\b', 問))
    率 = []
    for s in 數陳們:
        for m in re.finditer(f'(?i)(?:\\band|,|^|\\bif) (?:then )?each (?:one |person )?{_每動} (?P<k>{_N}) (?P<x>[a-z]+(?: [a-z]+)?)', s):
            率.append((Fraction(m.group('k')), E._頭(m.group('x')) or m.group('x').split()[0], 'them', s))
        for m in re.finditer(f'(?i)(?P<k>{_N}) (?P<x>[a-z]+(?: [a-z]+)?) per (?!(?:day|week|month|year|hour|minute)\\b)(?P<y>[a-z]+)\\b', s):
            率.append((Fraction(m.group('k')), E._頭(m.group('x')) or m.group('x').split()[-1], m.group('y'), s))
        for m in re.finditer(f'(?i)\\b(?:each|every|one|a single) (?!of\\b)(?P<y>[a-z]+(?: [a-z]+)?) {_每動}(?: about| only| exactly| around)? (?P<k>{_N}) (?P<x>[a-z]+(?: [a-z]+)?)', s):
            率.append((Fraction(m.group('k')), E._頭(m.group('x')) or m.group('x').split()[0], m.group('y'), s))
        for m in re.finditer(f'(?i)(?P<k>{_N}) (?P<x>[a-z]+(?: [a-z]+){{0,2}}?) (?:for|in|on|to|from|into|inside|at) (?:each|every|per|one|a|an) (?!(?:of|his|her|their|the)\\b)(?P<y>[a-z]+(?: [a-z]+)?)\\b', s):
            if re.match('(?i)(?:time|while|row)\\b', m.group('y')):
                continue
            率.append((Fraction(m.group('k')), E._頭(m.group('x')) or m.group('x').split()[-1], m.group('y'), s))
        for m in re.finditer(f'(?i)(?P<n>{_N}) (?P<y>[a-z]+(?: [a-z]+)?)(?: [a-z]+){{0,5}}?, (?:with )?each (?:one |of them )?(?:having|has|with|containing|holding|weighing|costing) (?P<k>{_N}) (?P<x>[a-z]+(?: [a-z]+)?)', s):
            率.append((Fraction(m.group('k')), E._頭(m.group('x')) or m.group('x').split()[-1], E._頭(m.group('y')) or m.group('y'), s))
        for m in re.finditer(f'(?i)(?P<k>{_N}) (?P<x>[a-z]+(?: [a-z]+)?) to (?:each|every) (?:of )?(?:(?:his|her|their|the) )?(?P<y>[a-z]+)\\b', s):
            率.append((Fraction(m.group('k')), E._頭(m.group('x')) or m.group('x').split()[-1], m.group('y'), s))
        for m in re.finditer(f'(?i)\\b(?:charges?|costs?|earns?|gets?|pays?|uses?|needs?) (?P<k>{_N}) (?P<x>[a-z]+) to [a-z]+ (?:a|an|one|each) (?P<y>[a-z]+)\\b', s):
            率.append((Fraction(m.group('k')), m.group('x'), m.group('y'), s))
        for m in re.finditer(f'(?i)(?P<k>{_N}) (?P<x>[a-z]+(?: [a-z]+)?) (?:per|a|an|each|every) (?P<y>day|week|month|year|hour|minute|person|student|child|kid|guest|friend|box|bag|pack|package)\\b', s):
            率.append((Fraction(m.group('k')), E._頭(m.group('x')) or m.group('x').split()[-1], m.group('y'), s))
        for m in re.finditer(f'(?i)(?P<n>{_N}) (?P<y>[a-z]+(?: [a-z]+)?)[^.?]*?\\b(?:having|with|containing|holding|weighing|costing|each having|each with|has|have|had|paid|got|gets|earned|scored|received|ate|read) (?P<k>{_N}) (?P<x>[a-z]+(?: [a-z]+)?) each\\b', s):
            率.append((Fraction(m.group('k')), E._頭(m.group('x')) or m.group('x').split()[-1], m.group('y'), s))
        for m in re.finditer(f'(?i)\\beach (?:one )?of (?:them|us|the [a-z]+|his [a-z]+|her [a-z]+|their [a-z]+) {_每動} (?P<k>{_N}) (?P<x>[a-z]+(?: [a-z]+)?)', s):
            率.append((Fraction(m.group('k')), E._頭(m.group('x')) or m.group('x').split()[0], 'them', s))
        for m in re.finditer(f'(?i)\\b(?:each|every) (?P<y>[a-z]+(?: [a-z]+)?) (?:has|had|have|is|was|with) (?:a [a-z ]+? of|an? [a-z]+ of) (?P<k>{_N}) (?P<x>[a-z]+(?: [a-z]+)?)', s):
            率.append((Fraction(m.group('k')), E._頭(m.group('x')) or m.group('x').split()[0], m.group('y'), s))
    率 = [(k, x, 'them' if y == 'them' else y, s) for k, x, y, s in 率]
    率 = list({(k, x, y): (k, x, y, s) for k, x, y, s in 率}.values())
    if len(率) > 1 and any((y == 'them' for _, _, y, _ in 率)):
        率 = [r for r in 率 if r[2] != 'them'] or 率
    if len(率) > 1:
        return None
    if 率:
        k, x, y, _s = 率[0]
        if k not in nums or nums.count(k) != 1:
            return None
        i = 1 - nums.index(k)
        n, 名 = (nums[i], 名們[i])
        名片 = ' '.join(re.findall('[a-z]+', 陳文[ms[i].end():].lower())[:3])
        if 名 is None and re.search('(?i)\\bfor\\s*$', 陳文[:ms[i].start()]) and (y == 'them'):
            名 = 'people'
        if 每問:
            return None
        mq = re.match('(?i)how (?:many|much) (?:total )?(?P<w>[a-z]+(?: [a-z]+){0,2})', 問)
        問頭 = E._頭(mq.group('w')) if mq else None
        if re.match('(?i)how much (?:money|did|does|do|will|would|is|was)\\b|what (?:is|was) the (?:total )?(?:cost|price|value|amount)\\b', 問):
            問頭 = 'money'
        if re.match('(?i)what (?:is|was) the total area\\b', 問) and re.search('(?i)\\b(?:acres?|square)\\b', x):
            問頭 = x
        if not 問頭 and re.match('(?i)how many (?:did|does|do|will|would|can|could)\\b.*\\b(?:total|in all|altogether)\\b', 問):
            問頭 = x
        if not 問頭:
            return None
        y實 = y if y != 'them' else None

        def y合(w):
            if not w or not y實:
                return False
            yj = ''.join(y實.lower().split()).rstrip('s')
            if w is 名 and 名片:
                ws = 名片.split()
                if any((''.join(ws[:j]).rstrip('s') == yj for j in (2, 3))) and E._同(ws[-1] if len(ws) < 3 else ws[1], 名):
                    return True
            return _名同(w, E._頭(y實) or y實.split()[-1]) or yj == w.lower().rstrip('s')
        if y合(名) or (y實 is None and 名 and (名.lower() in _人)):
            if _名同(問頭, x) or (問頭 == 'money' and x.lower() in _錢):
                v = k * n
                return _ok(v, [f'兩數乘除（×）：每 {y} {k} {x} × {n} {名} ＝ {v}'])
            return None
        if 名 and _名同(名, x) and (y合(問頭) or (y實 is None and 問頭.lower() in _人)):
            if n % k:
                return None
            v = n / k
            return _ok(v, [f'兩數乘除（÷率）：{n} {名} ÷ 每 {y} {k} {x} ＝ {v}'])
        return None
    if not 每問:
        return None
    if not re.search('(?i)\\b(?:equal\\w*|evenly|the same (?:number|amount)|divid\\w*|split\\w*|shar\\w*|distribut\\w*|among|between|into|per|each)\\b', 數陳 + ' ' + 問 + ' ' + 背陳):
        return None
    mq = re.match('(?i)how (?:many|much) (?P<w>[a-z]+(?: [a-z]+){0,2})', 問)
    問頭 = E._頭(mq.group('w')) if mq else None
    if re.match('(?i)how much (?:money|did|does|do|will|would|is|was)\\b|what (?:is|was) the (?:cost|price)\\b', 問):
        問頭 = 'money'
    if re.match('(?i)what (?:would be|will be|is|was) the length of each\\b', 問):
        問頭 = 'length'
    if not 問頭:
        return None

    def 是總(名):
        if not 名:
            return False
        if 問頭 == 'money':
            return 名.lower() in _錢
        if 問頭 == 'length':
            return 名.lower() in F._單位
        return _名同(名, 問頭) and 名.lower() not in _人
    候 = [i for i in range(2) if 是總(名們[i])]
    if len(候) != 1:
        return None
    i = 候[0]
    T, n, n名 = (nums[i], nums[1 - i], 名們[1 - i])
    if not n名 or _名同(n名, 名們[i]):
        return None
    mp = re.search('(?i)\\b(?:each|per|every|in one|a) (?:of (?:the|his|her|their) (?:\\d+ )?)?(?P<p>[a-z]+(?:-[a-z]+)?)', 問)
    if mp and mp.group('p').lower() not in ('one', 'of', 'them', 'us', 'person', 'other') and (not (_名同(mp.group('p'), n名) or F._名合(mp.group('p'), n名))):
        return None
    if T % n or T <= n:
        return None
    if os.environ.get('A1五三每個之中讓位', '1') != '0' and re.search('(?i)\\b(?:in|on|into|onto|to|for|at|from) each of\\b|\\beach of (?:the|her|his|their) (?:\\d+ )?[a-z]+ (?:contain|contained|has|had|held|holds)\\b', 數陳 + ' ' + 背陳):
        return None
    v = T / n
    return _ok(v, [f'兩數乘除（÷平分）：{T} {名們[i]} ÷ {n} {n名} ＝ {v}'])
_較 = 'more|fewer|less|longer|shorter|taller|higher|lower|heavier|lighter|older|younger|bigger|smaller|larger|greater|farther|further|deeper|wider|cheaper'
_較正 = {'more', 'longer', 'taller', 'higher', 'heavier', 'older', 'bigger', 'larger', 'greater', 'farther', 'further', 'deeper', 'wider'}

def 比較作用域開():
    return os.environ.get('比較作用域', '1') not in ('0', 'false', 'False')
_容詞 = '(?:bag|box|jar|basket|bowl|bin|bucket|crate|tank|pot|can|cup|drawer|shelf|case|pouch|purse|chest|vase|tray|carton|sack|pack|pile|pocket|room|cabinet|closet|container|barrel|bottle|garden|pond|cage|aquarium|classroom|library|store|shop|farm|park|field|yard|zoo|truck|bus|car|boat)'

def _容(s):
    m = re.match(f'(?i)\\s*(?:the|a|an|this|that|one|another)\\s+(?:[a-z]+\\s+)?({_容詞}e?s?)\\s+(?:has|have|had|contains?|contained|holds?|held)\\b', s) or re.search(f'(?i)\\b(?:in|inside|into|on|at)\\s+(?:the|a|an|this|that|one|another|her|his|their|its)\\s+(?:[a-z]+\\s+)?({_容詞}e?s?)\\b', s)
    return E._頭(m.group(1).lower()) if m else None

def _作用域合(陳文, 陳們, mM, 比句, cm, 對方):
    x = ((cm.groupdict().get('x') or '') + ' ' + (cm.groupdict().get('x2') or '')).strip()
    物頭 = E._頭(x) if x else None
    對 = re.sub('(?i)^(?:the|his|her|their|a|an)\\s+', '', 對方.strip())
    if not 物頭 or not re.fullmatch('[a-z]+(?: [a-z]+){1,2}', 對) or (not E._同(E._頭(對), 物頭)):
        return True

    def 修(片):
        ws = re.findall('[a-z]+', 片.lower())
        return {w for w in ws[:-1] if w not in ('the', 'a', 'an', 'of', 'some', 'more', 'fewer', 'less')} if ws else set()
    S1修, S2修 = (修(x), 修(對))
    if not S1修 or not S2修 or S1修 & S2修:
        return True
    邊 = True
    詞們 = re.findall('[A-Za-z]+', 陳文[mM.end():][:60])[:4]
    頭位 = next((i for i, w in enumerate(詞們) if E._同(E._頭(w.lower()), 物頭)), None)
    if 頭位 is not None:
        M修 = {w.lower() for w in 詞們[:頭位]}
        if not M修 & (S1修 | S2修):
            return False
        if M修 & S1修 and (not M修 & S2修):
            邊 = 'S1'
        elif M修 & S2修 and (not M修 & S1修):
            邊 = 'S2'
    C, CM = (_容(比句), _容(next((s for s in 陳們 if s is not 比句 and re.search(f'(?<![\\w/.]){re.escape(mM.group(0))}(?![\\w/])', s)), '')))
    if C and CM and (C != CM):
        return False
    return 邊

def 兩數比較句(q):
    if 全關62():
        return None
    t = E._正(q)
    t = re.sub('(?<=\\d)(m|cm|km|ft|kg|g)\\b', ' \\1', t)
    r = F._拆問(t)
    if not r:
        return None
    陳們, 問 = r
    陳文 = ' '.join(陳們)
    if len(re.findall(_數RX, 陳文)) != 2 or re.search(_數RX, 問):
        return None
    if re.search('(?i)\\b(?:times|twice|double|triple|half|percent|each|per|every|average|total|altogether|together|in all|both|left|remain\\w*|gave|lost|ate|spent|added|then|after|later|now|initially|originally|at first|ratio|combined|sum|perimeter|area|side|sides|square|radius|diameter|age|ages|ago|years? old)\\b|%|\\d+/\\d+', 陳文):
        return None
    動 = '(?i)\\b(?:sold|sells?|bought|buys?|got|gets?|found|finds?|received?|receives)\\b'
    if re.search(動, 陳文) and (not all((re.search(動, s) for s in 陳們 if re.search(_數RX, s)))):
        return None
    if re.search(f'(?i)\\bhow (?:many|much) (?:[a-z]+ ){{0,3}}?(?:{_較})\\b|\\b(?:total|altogether|together|in all|both|combined|difference|times|left|each|per|weekend|week|all|whole|overall|sum|two days|both days)\\b', 問):
        return None
    if not re.match('(?i)how (?:many|much|tall|long|old|far|high|heavy|deep)\\b|what (?:is|was) the (?:height|length|weight|price|cost)\\b', 問):
        return None
    比 = []
    for i, s in enumerate(陳們):
        for m in re.finditer(f"(?i)(?P<n>{_N}) (?P<x>(?:[a-z'-]+ ){{0,3}}?)(?P<c>{_較})\\b(?P<x2>(?: [a-z'-]+){{0,3}}?) than (?P<t>[^,.?;]+)", s):
            比.append((i, m, Fraction(m.group('n')), m.group('c').lower(), m.group('t')))
        for m in re.finditer(f'(?i)\\b(?P<c>{_較}) than (?P<t>[^,.?;]+?) by (?P<n>{_N})\\b', s):
            比.append((i, m, Fraction(m.group('n')), m.group('c').lower(), m.group('t')))
    if len(比) != 1:
        return None
    ci, cm, N, c, 對方 = 比[0]
    if c in ('less', 'fewer') and re.search('(?i)\\b(?:less|fewer) than\\b', 陳們[ci]) and (not cm.group('x')):
        pass
    比句 = 陳們[ci]
    S1 = 比句[:cm.start()] + ' ' + (cm.group('x') if 'x' in cm.groupdict() and cm.group('x') else '') + ' ' + (cm.group('x2') or '' if 'x2' in cm.groupdict() else '')
    if 'by' in cm.re.pattern and cm.groupdict().get('x') is None:
        S1 = 比句[:cm.start()]
    ms = [m for m in re.finditer(_數RX, 陳文)]
    Nm = [m for m in ms if Fraction(m.group(0)) != N or 陳文.find(比句) + cm.start('n') != m.start()]
    pos_n = 陳文.find(比句) + cm.start('n')
    其他 = [m for m in ms if m.start() != pos_n]
    if len(其他) != 1:
        return None
    mM = 其他[0]
    M = Fraction(mM.group(0))
    M頭 = _頭u(陳文[mM.end():])
    比頭 = E._頭((cm.groupdict().get('x') or '').strip() + ' ' + (cm.groupdict().get('x2') or '').strip()) or E._頭(cm.groupdict().get('x') or '')
    if M頭 and 比頭 and (not E._同(M頭, 比頭)) and (not (F._別名.get(M頭, M頭) in F._單位 and F._別名.get(比頭, 比頭) in F._單位 and E._同(F._別名.get(M頭, M頭), F._別名.get(比頭, 比頭)))):
        if not 陳文[mM.end():].lstrip().lower().startswith(比頭.lower()):
            return None
    域 = _作用域合(陳文, 陳們, mM, 比句, cm, 對方) if 比較作用域開() else True
    if not 域:
        return None
    代 = re.match('(?i)\\s*(?:that|this|it|he|she|they|which|who)\\b', 比句) or re.search('(?i)\\b(?:which|that|who) (?:is|are|was|were|has|have|had)\\s*$', 比句[:cm.start()])
    M句 = next((s for s in 陳們 if re.search(f'(?<![\\w/.]){re.escape(mM.group(0))}(?![\\w/])', s) and (s is not 比句 or 代)), 比句)

    def 字(s):
        return {w.lower() for w in re.findall("[A-Za-z']+", s) if len(w) >= 3 and w.lower() not in F._泛 and (w.lower() not in ('than', 'has', 'have', 'had', 'was', 'were', 'the', 'that', 'this', 'which', 'who', 'its', 'saw', 'see', 'sold', 'sell', 'made', 'make'))}
    物頭 = E._頭((cm.groupdict().get('x') or '').strip() + ' ' + (cm.groupdict().get('x2') or '').strip()) or E._頭(cm.groupdict().get('x') or '')
    物字 = {物頭.lower()} if 物頭 else set()
    對頭 = E._頭(對方.strip()) if re.fullmatch('\\s*(?:the |his |her |their )?[a-z]+(?: [a-z]+){0,2}\\s*', 對方) else None
    if 對頭 and 物頭 and (not E._同(對頭, 物頭)):
        物字 = set()
    問字 = 字(re.sub('(?i)^how (?:many|much|tall|long|old|far|high|heavy|deep)\\b', '', 問)) - 物字
    對字 = 字(對方)
    S1字 = 字(S1) - 對字 - 物字
    對字 = 對字 - 物字
    if 域 in ('S1', 'S2') and M句 is not 比句:
        M邊 = 域
    elif 代 and (M句 is 比句 or 陳們.index(M句) < ci):
        M邊 = 'S1'
    else:
        if M句 is not 比句:
            M字 = 字(M句[:max(0, M句.find(mM.group(0)))] + ' ' + M句[M句.find(mM.group(0)):][:40])
        else:
            p = mM.start() - 陳文.find(比句)
            M字 = 字(比句[:p]) if 0 <= p < cm.start() else set()
        a1, a2 = (bool(M字 & S1字), bool(M字 & 對字))
        if a1 == a2:
            return None
        M邊 = 'S1' if a1 else 'S2'
    q1 = any((F._同字(w, ' '.join(S1字)) for w in 問字 if w in S1字 or any((F._同字(w, x) for x in S1字))))
    q2 = any((w in 對字 or any((F._同字(w, x) for x in 對字)) for w in 問字))
    if M邊 == 'S1':
        if q1 and (not q2):
            return None
        if not q2:
            時 = '(?i)\\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|yesterday|today|the day before|last \\w+|previous \\w+)\\b'
            if not 代 or M句 is 比句 or (not re.search(時, 問)) or any((x.lower() in M句.lower() for x in re.findall(時, 問))):
                return None
        v = M - N if c in _較正 else M + N
    else:
        if not q1 or q2:
            return None
        v = M + N if c in _較正 else M - N
    if v <= 0:
        return None
    return _ok(v, [f'兩數比較句：已知 {M}（{M邊}），比較句 {N} {c} than {對方.strip()} → 問另一邊 ＝ {v}'])
說法們 = (('省略補述', 省略補述), ('兩數剩差', 兩數剩差), ('兩數比差', 兩數比差), ('兩數乘除', 兩數乘除), ('兩數比較句', 兩數比較句))
族 = {'省略補述': '部分比例', '兩數剩差': '單帳鏈', '兩數比差': '差比較', '兩數乘除': '率乘量', '兩數比較句': '差比較'}
觸發 = {'省略補述': {'and', 'while', 'would', 'each'}, '兩數剩差': {'left', 'remain', 'still', "n't", 'not', 'away', 'forget', 'unchecked', 'empty'}, '兩數比差': {'more', 'fewer', 'less', 'er ', 'behind'}, '兩數乘除': {'each', 'every', 'per', 'one', ' a ', ' an ', 'equal', 'same', 'divid', 'split', 'share'}, '兩數比較句': {'than'}}
if not any((n == '省略補述' for n, _ in E.說法們)):
    E.說法們 = E.說法們 + 說法們
    E.族.update(族)
    E.觸發.update(觸發)
