# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
from collections import namedtuple
import 題文正規
所求 = namedtuple('所求', '主體 單位 範圍 提示 條件 主問 吃 時未定 前置')

def 共用():
    return os.environ.get('所求共用', '1') != '0' and '--不要所求共用' not in sys.argv

def 新開():
    return os.environ.get('所求新說法', '1') != '0' and '--不要所求新說法' not in sys.argv

def 七八開():
    return os.environ.get('所求七八', '1') not in ('0', '', 'false', 'False') and '--不要所求七八' not in sys.argv
_七八量度 = {'centimeters', 'meters', 'millimeters', 'kilometers', 'grams', 'kilograms', 'liters', 'milliliters', 'seconds', 'minutes', 'hours', 'centimeter', 'meter', 'liter', 'milliliter', 'gram', 'kilogram', 'kilometer', 'millimeter', 'tons', 'ton'}

def _帳():
    import 英文讀解_A1八七 as z
    return z

def 前置條件(問, 寬=True):
    qq = 問.rstrip()
    mm = re.match('^(If [^,]+),\\s*(How .*|how .*)$', qq)
    if not mm and 寬:
        mm = re.match('^(If .+?),\\s*(?:then )?((?:[Hh]ow|[Ww]hat|[Cc]alculate|[Ff]ind) [^,]*)$', qq)
    if mm:
        return (mm.group(1), mm.group(2))
    return None

def 拆條件(問, 式='八七', 新=None):
    新 = 新開() if 新 is None else 新
    條, 主 = ([], 問)
    if 式 == '八九' or (式 == '八七' and 新):
        前詞 = 'if|after|when' if 式 == '八九' else 'if|given that|assuming|after|when|once'
        m = re.match('(?i)^(?:' + 前詞 + ") (.+), (?:then )?((?:how|what)\\b(?!'s)(?:(?!, (?:how|what)\\b).)*)$", 主) or re.match('(?i)^(?:' + 前詞 + ") (.+?),? (?:then )?((?:how|what)\\b(?!'s).*)$", 主)
        if 式 == '八七' and (not m):
            m = re.match('(?i)^(?:if|given that|assuming) (.+?),? (?:then )?((?:how|what|calculate|find|determine)\\b.*)$', 主)
        if m:
            條.append(m.group(1))
            主 = m.group(2)
        後詞 = 'if|after|when' if 式 == '八九' else 'if|when|assuming|after|once'
        m = re.match('(?i)^(.*?\\b(?:how|what)\\b.*?)(?:,)? (?:' + 後詞 + ') (.+?)\\??$', 主)
        if m and (not (式 == '八七' and re.match('(?i)(?:after|once)$', m.group(0)[len(m.group(1)):].strip(', ').split(' ')[0]) and (not re.search('\\d', m.group(2))))):
            條.append(m.group(2))
            主 = m.group(1)
        m = re.match('(?i)^(.+?), ((?:how|what' + ('' if 式 == '八九' else '|calculate|find') + ')\\b.*)$', 主)
        if m and re.search('\\d', m.group(1)):
            條.append(m.group(1))
            主 = m.group(2)
        return (條, 主)
    m = re.match('(?i)^(?:if|given that|assuming) (.+?),? (?:then )?((?:how|what|calculate|find|determine)\\b.*)$', 主)
    if m:
        條.append(m.group(1))
        主 = m.group(2)
    m = re.match('(?i)^(.*?\\b(?:how|what)\\b.*?)(?:,)? (?:if|when|assuming) (.+?)\\??$', 主)
    if m:
        條.append(m.group(2))
        主 = m.group(1)
    m = re.match('(?i)^(.+?), ((?:how|what|calculate|find)\\b.*)$', 主)
    if m and re.search('\\d', m.group(1)):
        條.append(m.group(1))
        主 = m.group(2)
    return (條, 主)
_停問 = '(?:do|does|did|will|would|can|could|should|must|is|are|was|were|has|have|had|in|of|per|each|every|for|on|at|to|that|it|there|he|she|they|we|you|i|sat|ate|went|came|got|made|took|saw|ran|fit|fits|go|come|get|make|take|need|needs|remain|left|[a-z]+ed)'

def 單位(問):
    z = _帳()
    _U, _單, _乘, _時段 = (z._U, z._單, z._乘, z._時段)
    p = 問.strip().rstrip('?.').strip()
    單, 吃 = (None, '')
    m = re.search("(?i)\\bhow many ((?:[a-z][a-z'-]* ){0,3}?)([a-z][a-z'-]*)(?= " + _停問 + '\\b|(?-i: [A-Z])|$)', p)
    m2 = re.search("(?i)\\b(?:what is|what's|find|calculate|determine|compute)(?: the)? total (?:number|amount|count) of ((?:[a-z]+ ){0,2}?)([a-z]+)\\b", p)
    m3 = re.search("(?i)\\bhow much (?:money|cash)\\b|\\bhow many dollars\\b|\\b(?:total|amount of) (?:money|cost|price|bill|earnings)\\b|\\bhow much (?:(?:will|would|does|did|do|is|are|was|were|should|must|can|could) )[a-z' ]*?\\b(?:cost|pay|earn|make|spend|charge|raise|collect|receive|get paid|be worth|worth|save|owe|bring in)\\b|\\bhow much (?:does|do|did|will|would) (?:it|they|that|this|each) cost\\b|\\bwhat is the (?:total )?(?:cost|price)\\b|\\bhow much (?:is|are|was|were) [a-z' ]+ worth\\b", p)
    m4 = re.search('(?i)\\bhow long\\b|\\bhow much time\\b', p)
    if m3:
        單, 吃 = (_U('dollar'), m3.group(0))
    elif m2:
        單, 吃 = (_U(_單(m2.group(2))), m2.group(0))
    elif m:
        頭 = m.group(2).lower()
        if 頭 in ('more', 'fewer', 'less', 'times', 'total', 'in', 'of'):
            return None
        if 頭 == 'of' or 頭 in z._名停:
            return None
        單, 吃 = (_U(_單(頭)), m.group(0))
        mm = re.search('(?i)\\bhow many ([a-z]+) of\\b', p)
        if mm and _單(mm.group(1)) in z._量詞:
            單 = _U(_單(mm.group(1)))
        if re.search('(?i)\\bhow many (?:square|sq) ', p):
            單 = _U(_單(頭), _單(頭))
        elif re.search('(?i)\\bhow many (?:cubic) ', p):
            return None
    elif m4:
        mu = re.search('(?i)\\(?\\bin (seconds|minutes|hours|days|weeks|months|years)\\b\\)?', p)
        if mu:
            return (_U(_單(mu.group(1))), m4.group(0) + '|' + mu.group(0), False)
        return (None, m4.group(0), True)
    else:
        return None
    後 = p[p.find(吃.split('|')[0]) + len(吃.split('|')[0]):] if 吃 else p
    md = re.search('(?i)\\b(?:per|each|every|a|an)\\s+(second|minute|hour|day|week|month|year|monday|tuesday|wednesday|thursday|friday|saturday|sunday|evening|morning|night)\\b(?!s)', 後)
    if md and (not re.search('(?i)\\b(?:for|in|over|during|within)\\s+(?:a|an)\\s+' + md.group(1), 後)):
        單 = _乘(單, _U(分母=(_時段(md.group(1)),)))
        吃 += '|' + md.group(0)
    else:
        me = re.search('(?i)\\b(?:at|on|in|to|for) each ([a-z]+)\\b|\\b(?:does|do|did|will|would|can|could|should) each ([a-z]+)\\b|\\bper ([a-z]+)\\b', 後)
        if me:
            d = _單(me.group(1) or me.group(2) or me.group(3))
            單 = _乘(單, _U(分母=(d,)))
            吃 += '|' + me.group(0)
    return (單, 吃, False)
_錢名 = '(?:cost|price|income|revenue|earnings|bill|salary|budget|expense|expenses|fee|fare)'
_重量 = {'pound', 'ounce', 'kilogram', 'kg', 'gram', 'ton'}

def 單位補(主, 題身):
    z = _帳()
    _U, _單, _乘, _時段 = (z._U, z._單, z._乘, z._時段)
    p = 主.strip().rstrip('?.').strip()
    m = re.search("(?i)\\b(?:what(?:'s| is| was| will be| would be)|calculate|find|determine|compute|how much is)\\s+(?:the |his |her |their |its |this |that )?(?:total )?(?:" + _錢名 + '\\b|amount\\b(?! of (?!this|that|the order|the bill|money)))', p)
    if not m and os.environ.get('A1八八_專名', '1') not in ('0', '', 'false', 'False'):
        m = re.search("(?i)\\b(?:what(?:'s| is| was| will be| would be)|calculate|find|determine|compute|how much is)\\s+(?:the |his |her |their |its |this |that |(?-i:[A-Z][a-z]+)'s )?(?:(?:current|new|monthly|weekly|annual|yearly|daily|hourly|final|total) )?(?:" + _錢名[3:-1] + "|rent|wage|wages|allowance|pay)\\b|\\b(?:what(?:'s| is| was| will be| would be)|calculate|find|determine|compute)\\s+the (?:current |new |final |total )?value of\\b", p)
    if m:
        單, 吃 = (_U('dollar'), m.group(0))
    else:
        m = re.search("(?i)\\bhow much ((?:[a-z][a-z'-]* ){0,2}?)([a-z][a-z'-]*) (?=(?:does|do|did|will|would|is|are|was|were|can|could|should|must|has|have|had)\\b)", p)
        w = re.search("(?i)\\b(?:what(?:'s| is| was| will be| would be)|calculate|find|determine)\\s+(?:the )?total weight of\\b", p)
        if m:
            頭 = m.group(2).lower()
            if 頭 in ('money', 'cash', 'time', 'more', 'less', 'longer') or 頭 in z._名停:
                return None
            if re.search('(?i)(?<![\\w.])\\d+(?:\\.\\d+)?\\s*' + re.escape(m.group(2)) + '\\b', 題身):
                單 = _U(_單(頭))
            else:
                us = {_單(x.lower()) for x in re.findall('(?i)(?<![\\w.])\\d+(?:\\.\\d+)?\\s+([a-z]+) of (?:[a-z]+ ){0,2}?' + re.escape(_單(頭)), 題身)}
                if len(us) != 1:
                    return None
                單 = _U(us.pop())
            吃 = m.group(0)
        elif w:
            us = {_單(x.lower()) for x in re.findall('(?i)(?<![\\w.])\\d+(?:\\.\\d+)?\\s*([a-z]+)\\b', 題身)} & (_重量 | {'kilo', 'kgs'})
            us = {'kilogram' if x in ('kg', 'kgs', 'kilo') else x for x in us}
            if len(us) != 1:
                return None
            單, 吃 = (_U(us.pop()), w.group(0))
        else:
            return None
    後 = p[p.find(吃) + len(吃):]
    md = re.search('(?i)\\b(?:per|each|every|a|an)\\s+(second|minute|hour|day|week|month|year)\\b(?!s)', 後)
    if md and (not re.search('(?i)\\b(?:for|in|over|during|within)\\s+(?:a|an)\\s+' + md.group(1), 後)):
        單 = _乘(單, _U(分母=(_時段(md.group(1)),)))
        吃 += '|' + md.group(0)
    else:
        me = re.search('(?i)\\b(?:at|on|in|to|for) each ([a-z]+)\\b|\\bper ([a-z]+)\\b', 後)
        if me:
            單 = _乘(單, _U(分母=(_單(me.group(1) or me.group(2)),)))
            吃 += '|' + me.group(0)
    return (單, 吃, False)
_量度 = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year', 'inch', 'foot', 'yard', 'mile', 'meter', 'centimeter', 'kilometer', 'millimeter', 'pound', 'ounce', 'gram', 'kilogram', 'ton', 'gallon', 'quart', 'pint', 'liter', 'milliliter', 'cup', 'dollar', 'cent', 'degree', 'calorie', 'point', 'page', 'kwh'}
_量度別名 = {'kg': 'kilogram', 'kgs': 'kilogram', 'kilo': 'kilogram', 'kilos': 'kilogram', 'km': 'kilometer', 'cm': 'centimeter', 'mm': 'millimeter', 'ml': 'milliliter', 'l': 'liter', 'litre': 'liter', 'litres': 'liter', 'metre': 'meter', 'metres': 'meter', 'g': 'gram', 'lbs': 'pound', 'lb': 'pound', 'oz': 'ounce', 'mph': None}
_錢動 = '(?:spend|spent|spends|cost|costs|pay|paid|pays|deposit|deposited|deposits|contribute|contributed|contributes|donate|donated|donates|raise|raised|collect|collected|receive|received|get|gets|got|give|gives|gave|owe|owes|lose|lost|loses|charge|charged|earn|earned|make|made|save|saved|saves|invest|invested|have|has|had|be out of pocket|out of pocket|need|needs|borrow|borrowed|withdraw|withdrew|budget)'
_重動 = '(?:weigh|weighs|weighed)'
_用動 = '(?:drink|drinks|drank|use|uses|used|need|needs|consume|consumes|consumed|eat|eats|ate|fill|fills|filled|hold|holds|pour|pours|poured|buy|buys|bought|require|requires|add|adds|added|mix|mixes|mixed|get|gets|got|feed|feeds|fed|produce|produces|produced)'
_aux = '(?:will|would|does|did|do|is|are|was|were|should|must|can|could|has|have|had)'

def _正量度(w):
    z = _帳()
    w = (w or '').lower()
    if w in _量度別名:
        return _量度別名[w]
    u = z._單(w)
    return u if u in _量度 else None

def _題身量度(題身, 排錢時=True):
    z = _帳()
    us = set()
    for x in re.findall('(?i)(?<![\\w.])\\d+(?:\\.\\d+)?\\s*([a-z]+)\\b', 題身):
        u = _正量度(x)
        if u and (not (排錢時 and (u in ('dollar', 'cent') or u in z._時))):
            us.add(u)
    return us

def 正規化(問):
    p = 問
    範 = None
    if 七八開():
        p = re.sub('(?i)\\b([a-z]+) \\((?:[a-z]{1,4}[23²³]?|[a-z]{1,3}/[a-z]{1,3})\\)', lambda m: m.group(1) if _正量度(m.group(1)) or m.group(1).lower() in _七八量度 else m.group(0), p)
    if re.search('(?i)\\b(?:in total|in all|altogether|combined|total)\\b', p):
        範 = '合計'
    p = re.sub('(?i)^in total,\\s*(\\w)', lambda m: m.group(1).upper(), p)
    p = re.sub('(?i),\\s*in total,\\s*', ' ', p)
    p = re.sub("(?i)\\b(how many (?:[a-z][a-z'-]* ){0,3}?[a-z][a-z'-]*) (?:in )?total\\b(?= " + _aux + '\\b)', '\\1', p)
    p = re.sub('(?i)\\b(need|needs|have|has|use|uses) total\\b', '\\1 in total', p)
    提 = None
    m = re.search('(?i),\\s*in ([a-z]+),|\\(in ([a-z]+)\\)|\\bin ([a-z]+)(?=\\s*\\??$)', p)
    if m:
        u = _正量度(m.group(1) or m.group(2) or m.group(3))
        if u:
            提 = u
            p = (p[:m.start()] + (',' if m.group(0).endswith(',') and m.group(1) else '') + ' ' + p[m.end():]).replace(', ,', ',')
    p = re.sub('\\s+', ' ', p).replace(' ,', ',').replace(' ?', '?').strip()
    p = re.sub('(?i)\\bhow (many|much),\\s*', 'how \\1 ', p)
    return (p, 範, 提)

def _回指物(題身):
    z = _帳()
    最後 = None
    for m in re.finditer('(?i)(?<![\\w.$])\\d+(?:\\.\\d+)?\\s+((?:[a-z]+ ){0,2}?)([a-z]+s)\\b', 題身):
        頭 = m.group(2).lower()
        if 頭 in z._名停 or _正量度(頭) or z._單(頭) in z._時 or (頭 in ('times', 'dollars', 'cents', 'percent', 'years')):
            continue
        最後 = 頭
    return 最後
_七八錢名 = '(?:profits?|commissions?|tips?|refund|savings|interest|taxe?s?|fines?|donations?|payments?|loss|wages?|earnings|change|discount|allowance|salary|revenue|income|bonus|rent|fees?|budget|bill|tuition|paycheck)'
_七八錢問 = re.compile('(?i)\\bhow much (?:(?:more|less|extra|total|net) )?' + _七八錢名 + '\\b(?= (?:' + _aux + ')\\b)|\\bhow much (?:' + _aux + ') (?:[a-z]+ ){0,2}?(?:(?:total|net|final|weekly|monthly|daily|yearly|annual) )?' + _七八錢名 + " be\\b|\\b(?:what(?:'s| is| was| will be| would be)|calculate|find|determine|compute)\\s+(?:the |his |her |their |its |(?-i:[A-Z][a-z]+)(?:'s|’s) )?(?:(?:total|net|final|overall|weekly|monthly|daily|yearly|annual) )?" + _七八錢名 + '\\b(?! (?:of|in|per|rate))')

def 單位新(主, 題身):
    z = _帳()
    _U = z._U
    p, 範, 提 = 正規化(主)
    if p != 主.strip():
        r = 單位(p) or 單位補(p, 題身)
        if r and r[0] is not None:
            return r
        if r and r[2] and 提 and (提 in z._時):
            return (_U(提), r[1], False)
    p0 = p.strip().rstrip('?.').strip()
    if 七八開():
        m = _七八錢問.search(p0)
        if m and ('$' in 題身 or re.search('(?i)\\b(?:dollars?|cents?)\\b', 題身)):
            return (_U('dollar'), m.group(0), False)
    m = re.search('(?i)\\bthe total number of ((?:[a-z]+ ){0,2}?)([a-z]+)\\b', p0)
    if m and m.group(2).lower() not in z._名停:
        return (_U(z._單(m.group(2))), m.group(0), False)
    m = re.search("(?i)\\b(?:what(?:'s| is| was| will be| would be)|calculate|find|determine|compute)\\s+(?:the |his |her |their )?total (time|distance|weight|length|height|volume|amount of time)\\b", p0)
    if m and 提:
        return (_U(提), m.group(0), False)
    if 提 and re.search('(?i)\\bhow (?:tall|far|high|heavy|deep|wide|long|big)\\b|\\bwhat (?:is|was|will be) the (?:distance|height|length|width|weight|depth|volume|area)\\b', p0):
        return (_U(提), '', False)
    m = re.search('(?i)\\bhow many (?=' + _aux + '\\b)', p0)
    if m:
        x = _回指物(題身)
        if x:
            return (_U(z._單(x)), m.group(0).strip(), False)
        return None
    m = re.search('(?i)\\bhow much (?=' + _aux + "\\b)(?:[a-z' ]+?)\\b(" + _錢動 + '|' + _重動 + '|' + _用動 + ')\\b', p0)
    if m or re.search('(?i)\\bout of pocket\\b', p0):
        動 = m.group(1).lower() if m else 'out of pocket'
        if re.fullmatch(_重動, 動):
            us = _題身量度(題身) & _重量 | ({'kilogram'} if _題身量度(題身) & {'kilogram'} else set())
            us = {u for u in _題身量度(題身) if u in {'pound', 'ounce', 'gram', 'kilogram', 'ton'}}
            return (_U(us.pop()), m.group(0), False) if len(us) == 1 else None
        if re.fullmatch(_錢動, 動) and '$' in 題身:
            us = _題身量度(題身)
            if not us or not re.fullmatch(_用動, 動):
                return (_U('dollar'), m.group(0) if m else 'out of pocket', False)
        if re.fullmatch(_用動, 動):
            us = _題身量度(題身)
            if len(us) == 1 and '$' not in 題身:
                return (_U(us.pop()), m.group(0), False)
        return None
    if 提 and re.search('(?i)^(?:how|what)\\b', p0):
        return None
    return None
_雙 = re.compile('(?i)\\b(?:how (?:many|much)|what)\\b[^?]*?,? and (?:how (?:many|much)|what)\\b|\\bwhat (?:is|are|was|were) (?:the |his |her |their )?[a-z]+(?: [a-z]+)? and (?:the |his |her |their )?[a-z]+(?: [a-z]+)?\\?$|\\bhow many [a-z]+ and (?:how many )?[a-z]+ (?:' + _aux + ')\\b')

def 雙所求(問):
    return bool(_雙.search(問.strip()))
_平均門檻 = re.compile('\\b(?:above|below|than|at least|at most|equal to|(?:exceed|meet|reach)(?:s|ed)?|compared (?:to|with))\\s+(?:(?:the|an?|its|their|his|her|our)\\s+)?(?:[a-z][a-z-]*\\s+){0,2}(?:average|mean)\\b', re.I)

def 平均是比較基準(問):
    return os.environ.get('所求平均門檻守門', '1') != '0' and bool(_平均門檻.search(問))
_平均比較符 = {'above': '>', 'greater than': '>', 'more than': '>', 'higher than': '>', 'below': '<', 'less than': '<', 'lower than': '<', 'at least': '>=', 'no less than': '>=', 'greater than or equal to': '>=', 'more than or equal to': '>=', 'at most': '<=', 'no more than': '<=', 'less than or equal to': '<=', 'equal to': '==', 'exactly': '=='}
_平均比較片 = '|'.join(sorted(_平均比較符, key=len, reverse=True))
_平均考試計數 = re.compile(f'in how many (?P<成員>subjects) (?:was|is|did) (?P<主體>[a-z]+)(?: score)? (?P<關係>{_平均比較片}) the (?P<範圍>[a-z-]+) (?:average|mean)(?: score)?\\?', re.I)
_平均列計數 = re.compile(f'how many (?P<成員>[a-z-]+) (?P<動>have|had|hold|contain|are|were|weigh|weighed) (?P<關係>{_平均比較片}) (?:the |their )?(?:average|mean)(?: (?P<量義>number|amount|weight|length) of (?P<單位>[a-z-]+))?\\?', re.I)

def 平均門檻計數所求(問):
    m = _平均考試計數.fullmatch(問) or _平均列計數.fullmatch(問)
    if not m:
        return None
    目 = dict(m.groupdict())
    目['比較'] = _平均比較符[目.pop('關係').lower()]
    return 目
_條均數 = '\\d+(?:\\.\\d+)?'
_條均單 = '[a-z]+(?: \\([a-z]+\\))?'
_條均關係 = dict(_平均比較符, **{'more than or equal to': '>=', 'higher than or equal to': '>=', 'lower than or equal to': '<=', 'longer than': '>', 'shorter than': '<', 'heavier than': '>', 'lighter than': '<', 'over': '>', 'under': '<'})
_條均比較 = '|'.join(sorted(_條均關係, key=len, reverse=True))
_條均所求 = re.compile(f'(?:what (?:was|is)|find|calculate) the (?:average|mean) (?P<屬性>weight|length|volume) of (?:the )?(?P<群>[a-z-]+) (?:(?:who|that|which) )?(?:(?P<動>weigh(?:ed|ing)?|measur(?:e|ed|ing)|hold(?:ing)?|held|are|were) )?(?P<關係>{_條均比較}) (?P<門檻>{_條均數}) (?P<單>{_條均單})[?.]', re.I)

def 條件平均所求(問):
    m = _條均所求.fullmatch(問)
    if not m:
        return None
    目 = {k: v.lower() if v else None for k, v in m.groupdict().items()}
    目['比較'] = _條均關係[目['關係']]
    return 目
_提示表 = [('剩', '\\b(?:left|remain(?:s|ing)?|still)\\b'), ('差', '\\b(?:more|fewer|less|than|difference|differ|longer|shorter)\\b'), ('平均', '\\baverage\\b'), ('倍', '\\b(?:times|twice|half)\\b'), ('百分', '%|\\bpercent(?:age)?\\b'), ('利潤', '\\bprofit\\b')]

def 解析(問句, 題身='', 式='八七', 補=True, 寬=True):
    新 = 新開()
    條, 主 = 拆條件(問句, 式=式, 新=新)
    身 = (題身 + ' ' + ' '.join(條)).strip()
    r = None
    if 新 and re.search('(?i)\\bhow many (?=' + _aux + '\\b)', 主):
        r = 單位新(主, 身)
    if not r:
        r = 單位(主)
    if not r and 補:
        r = 單位補(主, 身)
    if not r and 新:
        r = 單位新(主, 身)
    單, 吃, 時 = r if r else (None, '', False)
    提 = {k for k, pat in _提示表 if re.search('(?i)' + pat, 主)}
    if 新 and 雙所求(問句):
        提.add('雙所求')
    範 = '合計' if re.search('(?i)\\b(?:in total|in all|altogether|combined|total|together)\\b', 主) else '每' if re.search('(?i)\\b(?:each|per|every)\\b', 主) else '時段' if re.search('(?i)\\b(?:today|yesterday|tomorrow|tonight|on (?:mon|tues|wednes|thurs|fri|satur|sun)day)\\b', 主) else None
    mm = re.search('(?i)\\b(?:does|did|do|will|would|can|could|should|must|is|are|was|were|has|have)\\s+((?:the|his|her|their) [a-z]+|he|she|they|it|i|we|(?-i:[A-Z][a-z]+))\\b', 主)
    主體 = mm.group(1) if mm else None
    return 所求(主體, 單, 範, 提, 條, 主, 吃, 時, 前置條件(問句, 寬))

def 八十錢開():
    return os.environ.get('讀英八十錢', '1') not in ('0', '', 'false', 'False') and '--不要讀英八十錢' not in sys.argv
_八十時 = '(?:second|minute|hour|day|week|month|year)'

def _八十總時(題身):
    計 = {}
    for m in re.finditer('(?i)\\bfor (?:the (?:next|first|following|last|other) |another |the )?(\\d+) (' + _八十時 + ')s?\\b', 題身):
        u = m.group(2).lower()
        計[u] = 計.get(u, 0) + int(m.group(1))
    return 計
_八十重述 = re.compile('(?i)\\b(?:over|in|during|for|after|within) (?:the |these |those |all |all of the |the whole |the entire |the past |the last |the first )?$')

def 重述總時(t, 位, 問):
    首 = t.rfind(問)
    if 首 < 0 or 位[0] < 首:
        return False
    m = re.match('\\s*(' + _八十時 + ')s?\\b', t[位[1]:], re.I)
    if not m or not _八十重述.search(t[max(0, 位[0] - 30):位[0]]):
        return False
    段 = re.findall('(?i)\\bfor (?:the (?:next|first|following|last|other) |another |the )?(\\d+) ' + m.group(1) + 's?\\b', t[:首])
    try:
        return len(段) >= 2 and sum((int(x) for x in 段)) == int(float(t[位[0]:位[1]]))
    except ValueError:
        return False
_八十親 = re.compile('(?i)\\b(?:his|her|their|my|your|the other) (?:[a-z]+ )?(?:sister|brother|mother|father|mom|dad|friend|son|daughter|wife|husband|cousin|uncle|aunt|grandma|grandpa|grandmother|grandfather|boss|partner|neighbor|classmate|coworker|roommate|parents?|kids?|children)\\b')
_八十非名 = {'Then', 'The', 'A', 'An', 'On', 'In', 'At', 'After', 'Before', 'If', 'When', 'Each', 'Every', 'For', 'During', 'Over', 'Last', 'This', 'Next', 'Finally', 'First', 'Second', 'Third', 'He', 'She', 'They', 'It', 'His', 'Her', 'Their', 'But', 'And', 'So', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December', 'How', 'What', 'Mr', 'Mrs', 'Ms', 'Dr'}

def _八十多人(題身):
    名 = {m.group(0) for m in re.finditer('\\b[A-Z][a-z]+\\b', 題身) if not _句成.不是人名(m.group(0), _八十非名, 題身, m.start())}
    return len(名) >= 2 or bool(_八十親.search(題身)) or _八十兩向(題身)
_八十進 = re.compile('(?i)\\b(?:earn|earns|earned|make|makes|made|get|gets|got|receive|receives|received|save|saves|saved|saving|collect|collects|collected|win|wins|won|income|salary|wage|wages|paid (?:him|her|them)|pays (?:him|her|them))\\b')
_八十出 = re.compile('(?i)\\b(?:pay|pays|paid|spend|spends|spent|rent|cost|costs|bills?|fees?|expenses?|owes?|lose|loses|lost|tax|taxes)\\b')

def _八十兩向(題身):
    t = re.sub('(?i)\\bpaid (?:him|her|them)\\b|\\bpays (?:him|her|them)\\b', ' income ', 題身)
    return bool(_八十進.search(t)) and bool(_八十出.search(t))

def _八十錢問(p, 題身):
    if _八十多人(題身):
        return p
    q = re.sub('(?i)\\bhow much ((?:more |less |extra |total )?)money\\b', lambda k: k.group(0)[:3] + ' many ' + k.group(1) + 'dollars', p, count=1)
    if q == p and (not _題身量度(題身)):
        q = re.sub('(?i)\\bhow much (?=' + _aux + "\\b(?:[a-z' ]+?)\\b" + _錢動 + '\\b)', lambda k: k.group(0)[:3] + ' many dollars ', p, count=1)
    if q == p:
        return p
    計 = _八十總時(題身)
    if 計:

        def 去(k):
            u = k.group(2).lower()
            return '' if 計.get(u) == int(k.group(1)) else k.group(0)
        q = re.sub('(?i)\\s*\\b(?:over|in|during|for|after|within) (?:the |these |those |all |all of the |the whole |the entire |the past |the last |the first )?(\\d+) (' + _八十時 + ')s?\\b(?=\\s*[?.]?\\s*$)', 去, q)
    return q

def 正規問(問, 題身):
    z = _帳()
    p, 範, 提 = 正規化(問)
    p0 = p
    m = re.search('(?i)\\bhow many (?=' + _aux + '\\b)', p)
    if m:
        x = _回指物(題身)
        if x:
            p = p[:m.end()] + x + ' ' + p[m.end():]
    elif re.search('(?i)\\bhow much (?=' + _aux + '\\b)', p) and (not re.search('(?i)\\bhow much (?:money|time)\\b', p)):
        mm = re.search('(?i)\\bhow much (?=' + _aux + "\\b)(?:[a-z' ]+?)\\b(" + _錢動 + ')\\b', p)
        if mm and '$' in 題身 and (not _題身量度(題身)):
            p = re.sub('(?i)\\bhow much (?=' + _aux + '\\b)', lambda k: k.group(0) + 'money ', p, count=1)
    if 七八開() and '$' in 題身:
        p = re.sub('(?i)\\bhow much ((?:more |less |extra |total )?)' + _七八錢名 + '\\b(?= (?:' + _aux + ')\\b)', lambda k: f'{k.group(0)[:8]} {k.group(1)}money', p, count=1)
    if 八十錢開() and ('$' in 題身 or re.search('(?i)\\bdollars?\\b', 題身)):
        p = _八十錢問(p, 題身)
    m = re.match('(?i)^(?:calculate|find|determine|compute) (the total .+?)[.?]?$', p)
    if m:
        p = 'What is ' + m.group(1) + '?'
    p = re.sub('\\s+', ' ', p).strip()
    if 範 == '合計' and p != p0 and (not re.search('(?i)\\b(?:in total|in all|altogether|total)\\b', p)):
        p = p.rstrip('?') + ' in total?'
    return p if p != 問.strip() else None
if __name__ == '__main__':
    for q in sys.argv[1:]:
        if q.startswith('--'):
            continue
        句 = 題文正規.切句(q.strip(), '舊前瞻大寫')
        r = 解析(句[-1], ' '.join(句[:-1]))
        print(r)
        print('正規問：', 正規問(句[-1], ' '.join(句[:-1])))
