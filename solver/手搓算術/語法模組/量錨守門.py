# -*- coding: utf-8 -*-
import os
import re
_人 = 'friends|kids|children|students|people|guests|players|workers|classmates|members|visitors|boys|girls|cousins|neighbors|campers|teammates'
_糊 = 'a few|some|several|a couple of|a handful of|a group of|a number of|a little|a bit of|some extra|a few extra|a few more|some more|several more|more'
_加回動 = 'put|puts|poured|pours|added|adds|returned|returns|tossed|tosses|placed|places|dropped|drops|brought|brings|given|gave|gives|sent|sends|slipped|slips|thrown|threw|mixed|stirred|emptied|empties|dumped|dumps|tipped|tips|scooped|scoops'

def _開(名):
    return os.environ.get(名, '1') not in ('0', 'false', 'False')
_擋預設 = {'量錨_有效訂量': '1'}
_通報 = []

def _擋或報(名, 因):
    if os.environ.get(名 + '_擋', _擋預設.get(名, '1')) not in ('0', 'false', 'False'):
        return 因
    _通報.append(f'{名}：{因}')
    return None

def 取通報():
    x = list(_通報)
    _通報.clear()
    return x

def _句們(q):
    return [s for s in re.split('(?<=[.?!])\\s+', q.strip()) if s]

def 量沒說加回(q):
    句 = _句們(q)
    if len(句) < 2:
        return None
    問 = 句[-1]
    身 = ' '.join(句[:-1])
    if re.search('(?i)\\b(?:at first|originally|initially|to (?:begin|start) with|in the beginning|at the start)\\b', 問):
        return None
    m = re.search(f'(?i)(?<!\\d )(?<!\\d)\\b(?:{_糊})\\s+(?:more\\s+|other\\s+|extra\\s+|new\\s+)?(?:{_人})\\b[^.?!]{{0,20}}?\\b(?:arrived|arrive|joined|join|came|come|showed up|were added|got there|dropped in)\\b', 身)
    if m and (not re.search(f'(?i)\\bhow many (?:more |new |extra )?(?:{_人})\\b', 問)):
        if re.search('(?i)\\b(?:each|every|per|apiece|again|second|now|left|remain\\w*|in total|altogether)\\b', 問):
            return f'人數沒說（{m.group(0)}），之後的帳／每人份量不知道'
    句1後 = ' '.join(句[1:-1])
    m = re.search('(?i)(?:^|[.,;]\\s+|\\b(?:then|later|and|afterward|afterwards|soon|next|after|when|once|as soon as|as|before|while|because|since|until)\\s+)(?:(?:later|then|afterward|afterwards|soon),?\\s+)?(a few|several|some|a couple of|a handful of|a group of|a number of|a bunch of)\\s+(?:more\\s+|other\\s+|extra\\s+|new\\s+)?(?:[a-z]+\\s+)?([a-z]+s)\\s+(?!of\\b)(?:also\\s+|then\\s+|later\\s+)?([a-z]+(?:ed|ame|ent|ook|ew|ined|ived|epped|alked|opped|imbed)\\b|came|went|joined|arrived|stepped|walked|showed|dropped|moved|entered|climbed|hopped|ran|got)', 句1後)
    if m and m.group(2).lower() not in ('minutes', 'hours', 'days', 'weeks', 'months', 'years', 'times', 'dollars', 'cents', 'pounds', 'points', 'miles', 'meters', 'liters', 'gallons'):
        if re.search('(?i)\\b(?:each|every|per|apiece|again|second|now|left|remain\\w*|in total|altogether|in all|are there|is there|are in|are on|are at)\\b', 問) and (not re.search(f'(?i)\\bhow many {re.escape(m.group(2))}\\b', 問)):
            return f"人數／件數沒說（{m.group(0).strip(' ,.;')}），之後的帳／每份不知道"
    m = re.search(f'(?i)\\b(?:{_加回動})\\s+(?:back\\s+)?(?:{_糊}|another\\s+(?:sack|bag|bucket|scoop|handful|load|batch|box|jar|bottle|bowl|basket|pail|cup|bunch|pile|can|carton|jug|tub|crate)\\s+of)\\b(?:\\s+[a-z]+){{0,3}}?\\s+(?:back|into|in|to|onto)\\b', 身) or re.search(f'(?i)(?<!\\d )(?<!\\d)\\b(?:{_糊})(?:\\s+[a-z]+){{0,3}}?\\s+(?:were|was|are|is|got)\\s+(?:{_加回動})\\s+(?:back\\b|into\\b|in\\b|onto\\b)', 身)
    if m and re.search('(?i)\\b(?:now|left|remain\\w*|in the|on the|are there|is there|does [a-z ]+ have|do [a-z ]+ have|altogether|in total)\\b', 問):
        if re.search('(?i)\\bhow many [a-z ]*?(?:were|was|did [a-z]+) (?:put|poured|added|returned|tossed|placed|brought|given|sent)\\b', 問):
            return None
        return f'加回的量沒說（{m.group(0)}），之後的帳不知道'
    return None
_增減動 = 'gave|gives|give|giving|ate|eats|eat|eaten|lost|loses|lose|sold|sells|sell|spent|spends|spend|used|uses|use|donated|donates|threw|throws|bought|buys|buy|found|finds|received|receives|got|gets|won|wins|picked|picks|collected|collects|lent|lends|traded|trades'

def 增減量沒說(q):
    句 = _句們(q)
    if len(句) < 2:
        return None
    問 = 句[-1]
    身 = ' '.join(句[:-1])
    減 = 'gave|gives|ate|eats|lost|loses|sold|sells|used|uses|donated|donates|threw|throws|lent|lends|spent|spends|traded|trades|dropped|drops'
    m = re.search(f'(?i)(?<!\\bto )\\b({減})\\s+(?:away\\s+|out\\s+)?(?:some|a few|several|a couple|a handful)\\s+(?:of (?:her|his|their|the|its|my|our) [a-z]+|[a-z]+(?: [a-z]+)? (?:to|away)\\b)', 身)
    if not m:
        m = re.search(f'(?i)\\b({減}|paid)\\s+(?:away\\s+)?(?:some|a few|several|a bit of|a little)\\s+(?:of (?:her|his|their|its|my|our) )?(?:money|cash|savings|dollars|coins|allowance)\\b', 身)
        if not (m and re.search('(?i)\\b(?:start\\w*|begin\\w*|began|original\\w*|initial\\w*|at first|before|did (?:[A-Z][a-z]+|he|she|they) (?:walk|come|go|arrive|bring|carry|head|step|enter)\\b)', 問)):
            m = None
    if not m and re.search('(?i)\\b(?:money|dollars?|cash)\\b|\\$', 問) and re.search('(?i)\\b(?:start\\w*|begin\\w*|began|original\\w*|initial\\w*|at first|before)\\b', 問) and (not re.search('(?i)\\b(?:costs?|priced|price|each|apiece|per)\\b', 身)):
        for 段 in re.split('(?i)[.;,]|\\band\\b|\\bthen\\b', 身):
            if re.search('(?i)\\b(?:bought|buys|purchased|purchases|ordered|orders)\\s+\\d', 段) and (not re.search('(?i)\\$|\\bdollars?\\b|\\bcents?\\b|\\bfor\\s+\\$?\\d', 段)):
                return f'買東西花的錢沒說（{段.strip()[:50]}），起始的錢算不出'
    if not m:
        return None
    動 = m.group(1).lower()
    if re.search(f'(?i)\\bhow (?:many|much)\\b[^?]*\\b(?:{_增減動})\\b', 問):
        return None
    return f'增減的量沒說（{m.group(0)}），帳裡有一筆不知道'

def 比鏈無錨(q):
    句 = _句們(q)
    if len(句) < 2:
        return None
    問 = 句[-1]
    身 = ' '.join(句[:-1])
    if re.search('(?i)\\bhow many (?:more|fewer|less)\\b|\\bdifference\\b|\\bhow much (?:more|less)\\b|\\bhow many times\\b|\\bratio\\b|\\bwhat fraction\\b|\\bwhat percent', 問):
        return None
    比 = re.search('(?i)\\b(?:more|fewer|less)\\b[^.?!]*?\\bthan\\b|\\b(?:twice|half|thrice|double|triple|\\d+ times)\\b[^.?!]*?\\bas\\b', 身)
    if not 比:
        return None
    if re.search('\\$\\s*\\d|\\d+\\s*%|\\d+:\\d', 身):
        return None
    全 = ' '.join(句)
    if re.search('\\$\\s*\\d|\\d+\\s*%|\\d+:\\d|\\bpercent\\b', 全):
        return None
    數們 = list(re.finditer('\\b\\d+(?:\\.\\d+)?\\b', 全))
    for m in 數們:
        後 = 全[m.end():m.end() + 25]
        if not re.match('(?i)\\s*(?:[a-z]+\\s+)?(?:more|fewer|less)\\b|\\s*times\\b', 後):
            return None
    數詞 = re.search('(?i)\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|hundred|dozen)\\b(?!\\s+times)(?!\\s+(?:more|fewer|less)\\b)', 全)
    if 數詞:
        return None
    if not re.search('(?i)\\bhow (?:many|much)\\b', 問):
        return None
    return '比較鏈沒有錨點：題身每個數都是比較量，沒有任何一個實際數量'

def 率無起始(q):
    句 = _句們(q)
    if len(句) < 2:
        return None
    問 = 句[-1]
    身 = ' '.join(句[:-1])
    if not re.search('(?i)\\b(?:are|is) (?:there )?(?:still )?(?:left )?(?:in|inside) the [a-z]+|\\bleft\\b|\\bremain\\w*\\b|\\bnow\\b|\\bstill\\b', 問):
        return None
    明不知 = re.search("(?i)\\b(?:(?:was|is|were|are)n['’]?t empty|(?:was|is|were|are) not empty|not empty to (?:begin|start) with|already (?:had|has|held|holds|contained|contains|was holding|had in it) (?:some|a few|several|a number of|an unknown)|(?:some|a few|several) [a-z]+ (?:were |was )?already (?:in|inside|on)|partly (?:full|filled)|partially (?:full|filled))\\b", 身)
    if 明不知 and re.search('(?i)\\b\\d+(?:\\.\\d+)? [a-z]+(?: [a-z]+)? (?:per|every|each|an|a) (?:second|minute|hour|day|week|month|year)\\b', 身):
        return f'起始量明說不知道（{明不知.group(0)}），只有率×時間，算不出之後有多少'
    if re.search('(?i)\\b(?:empty|emptied|starts? with|started with|begins? with|began with|initially|originally|at first|full|holds?|held|contains?|contained|had|has|have|there (?:are|were|is|was))\\b', 身):
        return None
    率 = list(re.finditer('(?i)\\b(\\d+(?:\\.\\d+)?) [a-z]+(?: of [a-z]+)? (?:per|every|each|an|a) (?:second|minute|hour|day|week|month|year)s?\\b', 身))
    時 = list(re.finditer('(?i)\\b(?:for|after|over) (\\d+(?:\\.\\d+)?) (?:seconds?|minutes?|hours?|days?|weeks?|months?|years?)\\b', 身)) or list(re.finditer('(?i)^(?:after|over) (\\d+(?:\\.\\d+)?) (?:seconds?|minutes?|hours?|days?|weeks?|months?|years?)\\b', 問))
    if not 率 or not 時:
        return None
    其他 = set((m.start(1) for m in 率)) | set((m.start(1) for m in 時))
    if any((m.start() not in 其他 for m in re.finditer('\\b\\d+(?:\\.\\d+)?\\b', 身))):
        return None
    流出 = re.search('(?i)\\b(?:loses?|lost|leaks?|leaked|drains?|drained|evaporates?|evaporated|empties|drips?|dripped|pours? out|flows? out|uses?|used|burns?|burned)\\b', 身)
    問容 = re.search('(?i)\\b(?:in|inside) the [a-z]+', 問)
    if not (流出 or 問容):
        return None
    return '只有率×時間、沒有起始量，問的卻是之後還有多少（起始量沒說）'

def _問在前歸位(q):
    句 = _句們(q)
    if len(句) >= 2 and 句[0].rstrip().endswith('?') and (not 句[-1].rstrip().endswith('?')):
        return ' '.join(句[1:] + [句[0]])
    m = re.match('^((?:How|What)[^?]*?),?\\s+(?:if|given that|assuming|when)\\s+([^?]+)\\?$', q.strip())
    if m and len(句) == 1:
        return m.group(2).strip() + '. ' + m.group(1).strip() + '?'
    return q

def 問人起量沒說(q):
    句 = _句們(q)
    if len(句) < 2:
        return None
    問 = 句[-1]
    身 = ' '.join(句[:-1])
    if not re.search('(?i)\\b(?:combined|altogether|together|in total|total|both)\\b', 問):
        return None
    for 名 in re.findall('\\b([A-Z][a-z]+)\\b', 問):
        if 名 in ('How', 'What', 'Many', 'Much', 'If', 'Given', 'The', 'In', 'At', 'After', 'Before', 'When'):
            continue
        if not re.search(f'\\b{名}\\b', 身):
            continue
        有起 = re.search(f"\\b{名}(?:'s)?\\s+(?:[a-z]+\\s+)?(?:has|had|holds|held|owns|owned|keeps|kept|starts? with|started with|begins? with|began with|collected|collects|is holding|was holding|possesses|gets|got|received|receives|buys|bought)\\s+(?:\\$)?\\d", 身) or re.search(f'\\b\\d+\\s+[a-z]+\\s+(?:belong(?:s|ed)? to|for)\\s+{名}\\b', 身)
        出 = re.search(f'\\b{名}\\s+(?:hands|handed|gives|gave|passes|passed|lends|lent|sends|sent|donates|donated|sells|sold)\\s+\\d+\\s+of\\s+(?:her|his|their)\\b', 身)
        if not 出 and re.search('(?i)\\b(?:have|has|hold|holds|own|owns|possess)\\b', 問) and (not re.search('(?i)\\b(?:same|if|equal)\\b', 問)) and (not re.search(f'\\b{名}\\b[^.,;?]{{0,40}}?\\b\\d', 身 + ' ' + 問)):
            出 = re.search(f'\\b(?:hands|handed|gives|gave|passes|passed|lends|lent|sends|sent|donates|donated|sells|sold)\\s+\\d+\\s+(?:[a-z]+\\s+){{0,2}}?to\\s+{名}\\b', 身) or re.search(f'\\b(?:gives|gave|hands|handed|passes|passed|sends|sent)\\s+{名}\\s+\\d+', 身)
        if 出 and (not 有起):
            return f'{名} 原本有幾個沒說（只知道 {出.group(0)}），問的合計算不出'
    return None

def 查(q, r=None):
    _通報.clear()
    if not isinstance(q, str):
        return None
    try:
        import 吸附 as _吸
        q = _吸._數詞轉(q)
    except Exception:
        pass
    q = _問在前歸位(q)
    if _開('量錨_問人起量沒說'):
        因 = 問人起量沒說(q)
        if 因:
            return 因
    if _開('量錨_率無起始'):
        因 = 率無起始(q)
        if 因:
            return 因
    if _開('量錨_增減量沒說'):
        因 = 增減量沒說(q)
        if 因:
            return 因
    if _開('量錨_量沒說加回'):
        因 = 量沒說加回(q)
        if 因:
            return 因
    if _開('量錨_比鏈無錨'):
        因 = 比鏈無錨(q)
        if 因:
            return 因
    if _開('量錨_問物沒出現'):
        因 = 問物沒出現(q)
        if 因:
            return 因
    if _開('量錨_子集答全組') and isinstance(r, dict) and (r.get('答') is not None):
        因 = 子集答全組(q, r.get('答'))
        if 因:
            return 因
    if _開('量錨_子集加回') and isinstance(r, dict) and (r.get('答') is not None):
        因 = 子集加回(q, r.get('答'))
        if 因:
            return 因
    if _開('量錨_處所單筆') and isinstance(r, dict) and (r.get('答') is not None):
        因 = 處所單筆(q, r.get('答'))
        if 因:
            return 因
    if _開('量錨_平分組數沒說'):
        因 = 平分組數沒說(q)
        if 因:
            return 因
    if _開('量錨_合計答每份') and isinstance(r, dict) and (r.get('答') is not None):
        因 = 合計答每份(q, r.get('答'))
        if 因:
            return 因
    if _開('量錨_平分總數沒說'):
        因 = 平分總數沒說(q)
        if 因:
            return 因
    if _開('量錨_原處沒動') and isinstance(r, dict) and (r.get('答') is not None):
        因 = 原處沒動(q, r.get('答'))
        if 因:
            return 因
    if _開('量錨_沒寄出卻有到') and isinstance(r, dict) and (r.get('答') is not None):
        因 = 沒寄出卻有到(q, r.get('答'))
        if 因:
            return 因
    if _開('量錨_同批超過總數') and isinstance(r, dict) and (r.get('答') is not None):
        因 = 同批超過總數(q, r.get('答'))
        if 因:
            return 因
    if _開('量錨_內含處所'):
        因 = 內含處所(q)
        if 因:
            return 因
    if _開('量錨_只給錢時問件數'):
        因 = 只給錢時問件數(q)
        if 因:
            return 因
    if _開('量錨_停留沒說'):
        因 = 停留沒說(q)
        if 因:
            return 因
    if _開('量錨_加權缺人數'):
        因 = 加權缺人數(q)
        if 因:
            return 因
    if _開('量錨_面積求邊') and isinstance(r, dict) and (r.get('答') is not None):
        因 = 面積求邊(q, r.get('答'))
        if 因:
            return 因
    return None
_時單 = 'seconds?|minutes?|mins?|hours?|hrs?|days?|weeks?|months?|years?'
_錢 = '\\$\\s?\\d+(?:,\\d{3})*(?:\\.\\d+)?|\\b\\d+(?:,\\d{3})*(?:\\.\\d+)? (?:dollars?|cents?|euros?|pounds sterling)\\b'

def 只給錢時問件數(q):
    句 = _句們(q)
    if len(句) < 2:
        return None
    問, 身 = (句[-1], ' '.join(句[:-1]))
    m = re.search('(?i)\\bhow many ((?:[a-z-]+ ){0,2}?([a-z]+)) (?:did|do|does|will|would|can|could|has|have|had|are|were|is|was)\\b', 問)
    if not m:
        return None
    詞 = m.group(2).lower()
    if re.fullmatch(f'(?:{_時單}|dollars?|cents?|times|euros?|change|coins?|nickels?|dimes?|quarters?|pennies|penny|bills?|ago|now|later|old)', 詞) or re.search('(?i)\\b(?:ago|from now|later|old|in change|change)\\b', 問):
        return None
    幹 = re.sub('(?:ies)$', 'y', 詞) if 詞.endswith('ies') else re.sub('(?:es|s)$', '', 詞) if len(詞) > 3 else 詞
    數們 = list(re.finditer('\\$?\\s?\\b\\d+(?:,\\d{3})*(?:\\.\\d+)?\\b', 身))
    if not 數們:
        return None
    for x in 數們:
        後 = 身[x.end():x.end() + 25]
        if re.match('\\s*(?:dollars?|cents?|euros?)\\b', 後) or x.group().lstrip().startswith('$') or 身[max(0, x.start() - 1):x.start()] == '$':
            continue
        return None
    if re.search(f'(?i)\\b(?:each|apiece|per|every|a|an|one) (?:[a-z-]+ )?{re.escape(幹[:max(3, len(幹) - 1)])}|\\b{re.escape(幹[:max(3, len(幹) - 1)])}\\w* (?:for|at|cost|costs|sell|sells|sold|priced)\\b|\\beach\\b|\\bapiece\\b', 身):
        return None
    if any((not re.fullmatch(f'(?:{_時單})', y.lower()) for y in re.findall('(?i)\\b(?:per|an|a|each|every)\\s+([a-z]+)\\b(?=[^.?!]*\\$|\\s*[.,;]|$)', 身) if re.search('(?i)\\bper\\s+' + y + '\\b', 身))):
        return None
    return f'題目只給了錢，沒有每個 {詞} 的價錢或率，推不出 {詞} 的個數（量綱對不上）'

def 停留沒說(q):
    句 = _句們(q)
    if len(句) < 2:
        return None
    問, 身 = (句[-1], ' '.join(句[:-1]))
    if not re.search('(?i)\\b(?:actually|in motion|moving|driving|traveling|travelling|riding|flying|walking|running|on the move|en route)\\b', 問):
        return None
    if not re.search('(?i)\\bhow (?:many|long|much)\\b', 問):
        return None
    for m in re.finditer('(?i)\\b(?:stop(?:s|ped)?|(?:took|take|takes|taking) a rest|rested|rest stop|rest break|paus(?:e|es|ed)|wait(?:s|ed)?|break|layover|took a break|halt(?:s|ed)?)\\b', 身):
        子 = re.split('[.;,]|\\band\\b|\\bthen\\b', 身[m.start():])[0]
        前子 = re.split('[.;,]|\\band\\b|\\bthen\\b', 身[:m.start()])[-1]
        if not re.search('\\d', 子 + 前子):
            return f'途中停留（{m.group(0)}）沒說多久，問的是實際行進的時間（缺停留時間）'
    return None

def 加權缺人數(q):
    句 = _句們(q)
    if len(句) < 2:
        return None
    問, 身 = (句[-1], ' '.join(句[:-1]))
    if not re.search('(?i)\\baverage|\\bmean\\b', 問) or not re.search('(?i)\\b(?:all|overall|combined|both|whole|entire|together|total)\\b', 問):
        return None
    if len(re.findall('(?i)\\baverag\\w*|\\bmean\\b', 身)) < 2:
        return None
    數們 = list(re.finditer('\\b\\d+(?:\\.\\d+)?\\b', 身))
    if len(數們) < 2:
        return None
    for x in 數們:
        前 = 身[max(0, x.start() - 30):x.start()]
        if re.match('(?i)\\s*(?:classes|groups|teams|sections|grades|stores|shops|branches|tests|quizzes|exams|subjects|days|weeks|months)\\b', 身[x.end():x.end() + 15]):
            continue
        if not re.search('(?i)(?:averag\\w*|mean)(?: (?:score|grade|mark|of|was|is|were|at|about|exactly))*\\s*\\$?$', 前):
            return None
    return '各組只給了平均、沒給各組人數，算不出全部的平均（缺人數）'
_長單 = '(?:millimeters?|centimeters?|meters?|kilometers?|inches|inch|feet|foot|yards?|miles?|mm|cm|km|m|in|ft|yd)'

def 面積求邊(q, 答):
    句 = _句們(q)
    if len(句) < 2:
        return None
    問, 身 = (句[-1], ' '.join(句[:-1]))
    if re.search('(?i)\\b(?:fence|fencing|perimeter|around|border|boundary|enclose\\w*|surround\\w*|trim|frame|rope)\\b', 問):
        return None
    if re.search('(?i)\\bsquare\\b|\\bsq\\b|²|\\barea\\b', 問) or not re.search(f'(?i)\\b{_長單}\\b.*\\b(?:long|wide|tall|side|length|width|edge)\\b|\\b(?:side|length|width|edge)\\b.*\\b{_長單}\\b|\\bhow (?:long|wide)\\b', 問):
        return None
    數們 = list(re.finditer('\\b\\d+(?:,\\d{3})*(?:\\.\\d+)?\\b', 身))
    if not 數們:
        return None
    面 = []
    for x in 數們:
        後 = 身[x.end():x.end() + 25]
        if not re.match(f'(?i)\\s*(?:square {_長單}|sq\\.? ?{_長單}|{_長單}²|{_長單}\\^2)', 後):
            return None
        面.append(float(x.group().replace(',', '')))
    if re.search('(?i)\\b(?:times|twice|half|double|triple|ratio|third|quarter|fourth)\\b|\\d+/\\d+', q):
        return None
    try:
        a = float(str(答))
    except (TypeError, ValueError):
        return None
    if any((abs(a * a - s) < 1e-06 for s in 面)):
        return None
    return f"題目只給面積（{'、'.join((f'{s:g}' for s in 面))} 平方單位），問的是長度，答案 {答} 的平方不等於面積（量綱對不上）"

def 內含處所(q):
    句 = _句們(q)
    if len(句) < 2:
        return None
    問 = 句[-1]
    身 = ' '.join(句[:-1])
    mq = re.search('(?i)\\b(?:on|in|at|inside) (?:the|a|an) ([a-z]+)\\b', 問)
    if not mq or re.search('(?i)\\b(?:and|all|total|together|combined|altogether)\\b', 問):
        return None
    H = mq.group(1).lower()
    m = re.search(f'(?i)\\b(?:in|inside) (?:a|an|the) ([a-z]+) (?:on|in|at|inside) (?:a|an|the) {re.escape(H)}\\b', 身)
    if not m or m.group(1).lower() == H:
        return None
    X = m.group(1).lower()
    全 = len(re.findall(f'(?i)\\b{re.escape(H)}(?:e?s)?\\b', 身))
    內 = len(re.findall(f'(?i)\\b{re.escape(X)}(?:e?s)? (?:on|in|at|inside) (?:a|an|the) {re.escape(H)}\\b', 身))
    if 全 == 內:
        return f'東西記在 {X}、{X} 在 {H} 上，判不清問的 {H} 含不含 {X} 裡的東西'
    return None

def 同批超過總數(q, a):
    from fractions import Fraction
    try:
        a = Fraction(str(a))
    except (ValueError, ZeroDivisionError):
        return None
    句 = _句們(q)
    if len(句) < 2:
        return None
    身 = ' '.join(句[:-1])
    訂 = 訂單交付上限(身)
    if 訂:
        N, 器, M, K = 訂
        上 = (K if K is not None else N) * M
        if a > 上:
            return f'這批訂單 {N} {器}×{M}，送到／收到的是 {(K if K is not None else N)} {器}（上限 {上}），答 {a} 超過'
        return None
    m = re.search('(?i)\\b(\\d+)\\s+(?:[a-z-]+\\s+)?([a-z]+s)\\b,?\\s+(?:each (?:containing|holding|with)|with|holding|containing)\\s+(\\d+)\\b', 身)
    if not m:
        return None
    N, 器, M = (int(m.group(1)), m.group(2).lower(), int(m.group(3)))
    器 = 器[:-2] if 器.endswith(('xes', 'ches', 'shes')) else 器[:-1]
    數們 = [int(x) for x in re.findall('(?<![\\w.])\\d+(?![\\w.])', 身)]
    if sorted(數們) != sorted([N, M] + [N] * (len(數們) - 2)) or len(數們) < 3:
        return None
    if not re.search(f'(?i)\\ball (?:the |{N} |of the )?(?:[a-z-]+\\s+)?{re.escape(器)}', 身[m.end():]):
        return None
    if a > N * M:
        return f'同一批只有 {N} {器}×{M}＝{N * M}，答 {a} 超過（all {N} {器} 是重述同一批）'
    return None

def 訂單交付上限(身):
    m = re.search('(?i)\\b(?:ordered|order|orders|bought|buys|buy|purchased|purchases|requested)\\s+(\\d+)\\s+(?:[a-z-]+\\s+)?([a-z]+s)\\s+(?:of\\s+(\\d+)\\s+(?:[a-z-]+\\s+){0,2}?[a-z]+\\s+(?:per|in each|each)\\b(?:\\s+[a-z]+)?|,?\\s*(?:each (?:containing|holding|with)|with|holding|containing)\\s+(\\d+)\\b)', 身)
    if not m:
        return None
    N, 器 = (int(m.group(1)), m.group(2).lower())
    M = int(m.group(3) or m.group(4))
    單 = 器[:-2] if 器.endswith(('xes', 'ches', 'shes')) else 器[:-1]
    if re.search('(?i)\\b(?:another|second|separate|different|other|additional|extra|more)\\s+(?:order|shipment|batch|delivery)\\b|\\bfrom another\\b', 身):
        return None
    後 = 身[m.end():]
    k = re.search(f'(?i)\\b(?:delivered|shipped|received|arrived|brought|sent|dropped off)\\b[^.?!]*?\\b(?:(?:all|only|just)\\s+(?:the\\s+)?)?(\\d+)?\\s*(?:of the\\s+)?(?:[a-z-]+\\s+)?{re.escape(單)}[a-z]*\\b[^.?!]*?\\b(?:from (?:that|the same|this|the) order|of (?:them|the order|those))\\b|\\b(?:delivered|shipped|received|arrived)\\b[^.?!]*?\\ball\\s+(?:the\\s+)?(\\d+)?\\s*{re.escape(單)}|\\b(?:(?:all|only|just)\\s+(?:the\\s+)?)?(\\d+)\\s*(?:of the\\s+)?(?:[a-z-]+\\s+)?{re.escape(單)}[a-z]*\\b(?:\\s+(?:from (?:that|the same|this|the) order|of (?:them|the order|those)))?\\s+(?:were|was|got|have been|had been)\\s+(?:finally\\s+|actually\\s+|eventually\\s+)?(?:delivered|shipped|received|sent|dropped off|brought)\\b|\\b(?:(?:all|only|just)\\s+)(\\d+)\\s*(?:of the\\s+)?(?:[a-z-]+\\s+)?{re.escape(單)}[a-z]*\\b\\s+(?:arrived|came)\\b', 後)
    if not k:
        return None
    K = k.group(1) or k.group(2) or k.group(3) or k.group(4)
    if K is not None and int(K) > N:
        return None
    允許 = {N, M} | ({int(K)} if K else set())
    if any((int(x) not in 允許 for x in re.findall('(?<![\\w.])\\d+(?![\\w.])', 身))):
        return None
    return (N, 器, M, int(K) if K else None)

def 沒寄出卻有到(q, a):
    from fractions import Fraction
    try:
        a = float(Fraction(str(a)))
    except (ValueError, ZeroDivisionError):
        return None
    句 = _句們(q)
    if len(句) < 2 or a == 0:
        return None
    問 = 句[-1]
    身 = ' '.join(句[:-1])
    if _開('量錨_有效訂量') and len(句) in (3, 5):
        首, 變, 問量 = (s.lower().strip(' .?') for s in (句[0], 句[1], 問))
        訂 = re.fullmatch('[a-z -]+ (ordered|booked|requested) (\\d+) ([a-z-]+s) of (\\d+) ([a-z-]+(?: [a-z-]+){0,2}?)(?: each)?', 首)
        if 訂 and (not re.search('\\b(?:not|never|if|unless|almost|partly|initially)\\b', 首 + ' ' + 變)):
            種 = {'ordered': 'order', 'booked': 'booking', 'requested': 'request'}[訂[1]]
            器, 物 = map(re.escape, (訂[3], 訂[5]))
            主語 = '(?:he|she|it|they|(?:the|a|an) [a-z-]+)'
            撤 = re.fullmatch(f'{主語} (?:cancell?ed|voided|withdrew) (?:(?:the|that) (?:whole |entire )?{種}|(\\d+|one|two|three|four|five|six|seven|eight|nine|ten) of the {器}) before (?:dispatch|shipping|shipment|loading|packing started)(.*)', 變)
            if 撤:
                尾 = 撤[2]
                單器 = 器[:-2] if 器.endswith(('xes', 'ches', 'shes')) else 器[:-1]
                已結 = 尾 in ('', ', and the cancellation remained in effect', f', and no replacement {種} was made', f' and delivered every {單器} that was still on the {種}')
                問交 = re.fullmatch(f'how many {物} (?:did [a-z -]+ (?:receive|ship|deliver)|arrived|were delivered|were shipped)(?: (?:from|under) (?:the|that) (?:withdrawn |cancell?ed )?{種})?', 問量)
                if len(句) == 3 and 已結 and 問交:
                    數詞 = 'zero one two three four five six seven eight nine ten'.split()
                    取消 = int(訂[2]) if not 撤[1] else int(撤[1]) if 撤[1].isdigit() else 數詞.index(撤[1])
                    if 0 < 取消 <= int(訂[2]) and a > (int(訂[2]) - 取消) * int(訂[4]):
                        if _擋或報('量錨_有效訂量', f'出貨前取消 {取消} 組，履約量 {a:g} 超過有效訂量上限'):
                            return f'出貨前取消 {取消} 組，履約量 {a:g} 超過有效訂量上限'
                if len(句) == 5 and (not 尾) and (not 撤[1]):
                    贈 = re.fullmatch(f'[a-z -]+ donated (\\d+) separate {器} of (\\d+) (?:{物}|{re.escape(訂[5].split()[-1])}) each', 句[2].lower().strip(' .'))
                    if 贈 and 句[3].lower().strip(' .') == f'all the donated {訂[3]} arrived':
                        if 問交 and 問量.endswith(f'from the withdrawn {種}'):
                            if _擋或報('量錨_有效訂量', '另贈的物件不能算入已撤銷的請求'):
                                return '另贈的物件不能算入已撤銷的請求'
                        if 問量 == f'how many {訂[5]} arrived from the donation' and a > int(贈[1]) * int(贈[2]):
                            if _擋或報('量錨_有效訂量', '所問來源為贈品，答數超過贈品總量'):
                                return '所問來源為贈品，答數超過贈品總量'
    if _開('量錨_整單取消') and re.search('(?i)\\b(?:cancell?ed the (?:whole|entire) order|the (?:whole|entire) order was cancell?ed) before (?:shipping|shipment)(?: and received no replacement order(?: from [a-z -]+)?)?[. ]*$', 身) and re.fullmatch('(?i)how many [a-z -]+ from the cancell?ed order (?:were|was) (?:delivered|shipped|sent|received)[? ]*', 問.strip()):
        return f'已在出貨前整單取消，卻把 {a:g} 算入該單履約量'
    m = re.search('(?i)\\b(?:no|none of the|not a single|not one of the)\\s+(?:[a-z-]+\\s+)?([a-z]+?)(?:e?s)?\\s+(?:was|were)\\s+(shipped|sent|mailed|delivered|dispatched)\\b', 身)
    if not m or re.search('(?i)\\b(?:then|later|but|after|afterward|eventually|next)\\b', 身[m.end():]):
        return None
    if re.search('(?i)\\bhow many\\b[^?]*\\b(?:arrived|arrive|shipped|sent|delivered|received)\\b', 問):
        return f'題目說沒有 {m.group(1)} {m.group(2)}，卻答有 {a:g}'
    return None

def 平分總數沒說(q):
    句 = _句們(q)
    if len(句) < 2:
        return None
    問 = 句[-1]
    身 = ' '.join(句[:-1])
    m = re.search('(?i)\\b(?:divided|divides|split|splits|shared|shares|distributed|distributes|placed|put|packed)\\s+(some|several|a few|many|a number of|a bunch of)\\s+(?:[a-z-]+\\s+){0,2}?[a-z]+s\\b[^.]*\\b(?:equally|evenly)\\b', 身)
    if not m or re.search('(?i)\\b(?:each|every|per)\\b', 問):
        return None
    return f'平分的總數沒說（{m.group(0)[:50]}），問合計／剩下算不出'

def 原處沒動(q, 答):
    try:
        from fractions import Fraction
        a = Fraction(str(答))
    except (ValueError, ZeroDivisionError):
        return None
    句 = _句們(q)
    if len(句) < 2:
        return None
    問 = 句[-1]
    身 = ' '.join(句[:-1])
    if _開('量錨_移出子集') and len(句) == 3:
        初, 動, 所問 = [x.lower().strip(' .?') for x in 句]
        起 = re.fullmatch('(?:at (?:noon|opening|dawn),? )?the ([a-z-]+(?: [a-z-]+)?) (?:held|contained) (\\d+) (?:[a-z-]+ )?([a-z-]+s)', 初)
        if 起 and a >= int(起[2]) and (所問 == f'how many {起[3]} were left on the {起[1]}'):
            出 = re.fullmatch(f'(?:a|an|the) [a-z-]+ (?:then )?(?:sent|moved|transferred) (\\d+) of those {re.escape(起[3])} to an empty ([a-z-]+(?: [a-z-]+)?)(?:, and (?:a|an|the) [a-z-]+ counted the ones on the ([a-z-]+) without moving them)?', 動)
            if 出 and 0 < int(出[1]) <= int(起[2]) and (出[2].split()[-1] != 起[1].split()[-1]) and (出[3] in (None, 出[2].split()[-1])):
                return '已移出非空子集，原處餘量卻未減少'
    if _開('量錨_原處只出') and len(句) in (3, 4):
        起點 = re.fullmatch('[a-z -]+ (?:began with|started with|had) (\\d+) ([a-z-]+(?: [a-z-]+){0,2}) (?:in|on) (?:a|an|the) ([a-z-]+)', 句[0].lower().strip(' .'))
        if 起點 and a > int(起點[1]) and (len(句) == 3 or 句[2].lower().strip(' .') == f'no {起點[2].split()[-1]} were moved again'):
            原 = re.escape(起點[3])
            移 = re.fullmatch(f'[a-z -]+ (?:put|placed|moved) \\d+ from the {原} (?:on|in|into|onto) (?:a|an|the) (?:empty )?([a-z-]+)(?:, then (?:put|placed|moved) \\d+ more (?:on|in|into|onto) that \\1 from (?:the|an|a) [a-z -]+)?', 句[1].lower().strip(' .'))
            if 移 and 移[1] != 起點[3] and (問.lower().strip(' ?') == f'how many {起點[2]} were left on the original {起點[3]}'):
                return '原處只有移出，餘量超過起存'
    if len(句) in (3, 4) and (len(句) == 3 or re.fullmatch('(?i)nothing was removed[. ]*', 句[2].strip())):
        起 = re.search('(?i)\\b(\\d+) ([a-z-]+(?: [a-z-]+){0,2}) (on|in|at) (?:a|an|the) ([a-z-]+)[. ]*$', 句[0])
        加 = re.search('(?i)\\b(?:put|placed|set) (\\d+) more (?:on|in|at) a (?:separate|different) ([a-z-]+)[. ]*$', 句[1])
        if 起 and 加 and (起[4].lower() != 加[2].lower()) and (a == int(起[1]) + int(加[1])) and (int(加[1]) > 0):
            if re.search(f'(?i)^how many {re.escape(起[2])} (?:were|are|remain) {起[3]} the {起[4]}(?: (?:after|now|then)\\b|[?. ]*$)', 問.strip()) and (not re.search('(?i)\\b(?:and|or|combined|together)\\b', 問)):
                return f'追加在另一處 {加[2]}，卻加進原處 {起[4]}'
    m沒 = re.search('(?i)\\bleft (?:the |all the |every )?([a-z]+?)(?:e?s)? (?:untouched|alone|as they were|as it was)\\b', 身)
    if not m沒:
        return None
    C = m沒.group(1).lower()
    if not re.search(f'(?i)\\b(?:in|inside|on|from) (?:the|all the|those|these) {re.escape(C)}e?s\\b', 問) or re.search('(?i)\\b(?:shelf|other|separate|elsewhere)\\b', 問):
        return None
    原們 = set()
    for m in re.finditer(f'(?i)\\b(?:each of (?:the )?)?(\\d+) (?:[a-z-]+ )?{re.escape(C)}e?s (?:each )?(?:held|had|hold|have|contained|contain|with) (\\d+)\\b', 身):
        原們.add(Fraction(int(m.group(1)) * int(m.group(2))))
    for m in re.finditer(f'(?i)\\bthe {re.escape(C)}e?s (?:held|had|contained|hold|have|contain) (\\d+)\\b', 身):
        原們.add(Fraction(m.group(1)))
    if not 原們 or a in 原們:
        return None
    return f"題目說 {C} 沒動（原本 {'／'.join((str(x) for x in sorted(原們)))}），答案卻是 {a}"
_週 = {d: i for i, d in enumerate(('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'))}

def _時點(文):
    m = re.search('(?i)\\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\\b', 文)
    if m:
        return ('週', _週[m.group(1).lower()])
    m = re.search('(?i)\\bday (\\d+)\\b|\\b(first|second|third|fourth|fifth) day\\b', 文)
    if m:
        return ('日', int(m.group(1)) if m.group(1) else ('first', 'second', 'third', 'fourth', 'fifth').index(m.group(2).lower()) + 1)
    return None

def _補到已算(後文, 未句, 單名, 問):
    m = re.search('(?i)\\b(?:but|later|eventually|finally|then|and)\\b([^.]*?)\\b(?:arrived|was delivered|got delivered|came|showed up|turned up)\\b([^.]*)', 後文)
    if not m:
        return False
    主 = m.group(1)
    if re.search('(?i)\\b(?:another|other|different|new|second|extra|replacement|separate|spare)\\b|\\bfrom (?:a|an|another)\\b', 主 + ' ' + m.group(2)[:30]) or re.search("(?i)\\b(?:not|never|n't)\\b", 主):
        return False
    if not re.search(f'(?i)^\\s*(?:,\\s*)?(?:it|that one|the missing (?:one|{單名})|the late (?:one|{單名})|that {單名}|this {單名}|the (?:remaining|last|missing|absent|delayed) {單名}|the {單名})\\s*(?:was|had|finally|eventually|also|)?\\s*$', 主.strip(' ,')):
        return False
    if re.fullmatch('(?i)\\s*,?\\s*(?:it|that one)\\s*(?:was|had|finally|eventually|also)?\\s*', 主) and re.search(f'(?i)\\b(?:{單名}e?s?|another|second|other|one more|an extra)\\b', 後文[:m.start()]):
        return False
    問時 = _時點(問)
    if 問時 is None:
        return True
    補時 = _時點(m.group(2)) or _時點(主)
    未時 = _時點(未句 + ' ' + 後文[:m.start()])
    if 補時 is None or 補時[0] != 問時[0]:
        return False
    if re.search('(?i)\\b(?:next|following) week\\b|\\bweek (?:after|later)\\b|\\ba week later\\b', m.group(2)) and (not re.search('(?i)\\b(?:next|following) week\\b', 問)):
        補時 = (補時[0], 補時[1] + 7)
    return 補時[1] <= 問時[1] and (not (未時 is not None and 未時[0] == 問時[0] and (未時[1] >= 問時[1]) and (補時[1] > 未時[1])))

def 平分組數沒說(q):
    句 = _句們(q)
    if len(句) < 2:
        return None
    問 = 句[-1]
    身 = ' '.join(句[:-1])
    m = re.search('(?i)\\b(?:divided|shared|split|distributed|handed out|given out|passed out|spread)\\s+(?:out\\s+)?(?:equally|evenly)\\s+(?:among|between|into|to|across)\\s+(?:the\\s+)?(several|some|a few|many|multiple|various|a number of)\\s+(?:[a-z-]+\\s+){0,3}?([a-z]+?)(?:e?s)?\\b(?=\\s*(?:[,.;]|$|\\s+(?:at|in|on|for|before|after|during|near|by|to|with|when|while|and|of)\\b))', 身)
    if not m:
        return None
    U = re.escape(m.group(2)) + '[a-z]{0,2}'
    if re.search(f'(?i)\\b(?:each|every)\\s+(?:[a-z-]+\\s+){{0,3}}?{U}\\s+(?:got|gets|received|receives|had|has|held|ended up with|was given)\\s+\\d', 身) or re.search(f'(?i)\\b(?:there (?:were|are)|in all,?|altogether,?)\\s+(\\d+)\\s+(?:[a-z-]+\\s+){{0,3}}?{U}', 身):
        return None
    if not re.search('(?i)\\bhow many\\b', 問):
        return None
    return f'平分給「{m.group(1)}」個 {m.group(2)}，組數沒說、也沒給每份，算不出'

def 合計答每份(q, 答):
    try:
        from fractions import Fraction
        a = Fraction(str(答))
    except (ValueError, ZeroDivisionError):
        return None
    try:
        import 吸附 as _吸
        q = _吸._數詞轉(q)
    except Exception:
        pass
    句 = _句們(q)
    if len(句) < 2:
        return None
    問 = 句[-1]
    if len(句) == 4:
        包 = re.search('(?i)\\b(\\d+) ([a-z-]+s),? with (\\d+) ([a-z-]+(?: [a-z-]+){0,2}) in each[. ]*$', 句[0])
        if 包 and int(包[1]) > 1 and (a == int(包[3])) and (a > 0):
            if re.fullmatch(f'(?i)all (?:{包[1]} |the )?{包[2]} were (?:shipped|sent)[. ]*', 句[1].strip()) and re.fullmatch('(?i)(?:everything that was (?:shipped|sent)|all of them) arrived (?:with (?:its|their) contents )?intact[. ]*', 句[2].strip()) and re.fullmatch(f'(?i)how many {re.escape(包[4])} arrived[?. ]*', 問.strip()):
                return f'全批 {包[1]} {包[2]} 完整到達，卻只答單份 {包[3]}'
    身 = ' '.join(句[:-1])
    m主 = re.search('(?i)\\b(?:how many|how much|what (?:is|was) the total)\\b.*$', 問)
    if m主 and m主.start() > 0:
        身, 問 = (身 + ' ' + 問[:m主.start()], 問[m主.start():])
    if not re.search('(?i)\\b(?:altogether|combined|in total|in all|all together|total)\\b|\\ball (?:of )?(?:the|those|these)\\s+(?:[a-z-]+\\s+){0,2}[a-z]+s\\b', 問) or re.search('(?i)\\b(?:each|every|per|apiece|one)\\b', 問):
        return None
    份 = set()
    for m in re.finditer('(?i)\\b(\\d+)\\s+(?:[a-z-]+\\s+){0,4}?(?:were|was|are|is)?\\s*(?:[a-z]+\\s+)?(?:divided|shared|split|distributed|handed out|given out|passed out|placed|packed|spread)\\s+(?:out\\s+)?(?:equally|evenly)\\s+(?:among|between|into|onto|on|to|across|for)\\s+(?:the\\s+)?(?:[a-z-]+\\s+){0,2}?(\\d+)\\b', 身):
        T, G = (Fraction(m.group(1)), Fraction(m.group(2)))
        if G > 1:
            份.add(T / G)
    for m in re.finditer('(?i)\\b(?:each|every)\\s+(?:[a-z-]+\\s+){0,2}?[a-z]+\\s+(?:got|gets|received|receives|had|has|held|holds|was given|ended up with)\\s+(\\d+)\\b', 身):
        份.add(Fraction(m.group(1)))
    if a in 份:
        return f'問的是所有組合計，答案卻正好是每組的份量 {a}'
    if re.search('(?i)\\b\\d+\\s+(?:more|additional|extra|new)\\s+(?:[a-z-]+\\s+){0,2}?[a-z]+s?\\b[^.?]*\\b(?:same (?:number|share|amount)|equal (?:share|number|amount))\\b', 身):
        for m in re.finditer('(?i)\\b(\\d+)\\s+(?:[a-z-]+\\s+){0,4}?(?:were|was|are|is)?\\s*(?:[a-z]+\\s+)?(?:divided|shared|split|distributed|handed out|given out|passed out|placed|packed|spread)\\s+(?:out\\s+)?(?:equally|evenly)\\b', 身):
            if a == Fraction(m.group(1)):
                return f'後來加開同量的組，問合計卻答原本的總數 {a}'
    return None

def 子集加回(q, 答):
    try:
        from fractions import Fraction
        a = Fraction(str(答))
    except (ValueError, ZeroDivisionError):
        return None
    句 = _句們(q)
    if len(句) < 2:
        return None
    身 = ' '.join(句[:-1])
    for m in re.finditer('(?i)\\b(\\d+)\\s+(?:[a-z-]+\\s+){0,2}?[a-z]+\\b[^.]*\\.\\s+(?:Of (?:those|them|these|the \\d+)|From (?:those|them|these)),?\\s+[^.]*?\\b(\\d+)\\b', 身):
        T, N = (Fraction(m.group(1)), Fraction(m.group(2)))
        if N < T and a == T + N:
            return f'「Of those」的 {N} 是那 {T} 裡的一部分，答案卻把它加回去（{T}＋{N}）'
    return None

def 處所單筆(q, 答):
    try:
        from fractions import Fraction
        a = Fraction(str(答))
    except (ValueError, ZeroDivisionError):
        return None
    句 = _句們(q)
    if len(句) < 2:
        return None
    問 = 句[-1]
    身 = ' '.join(句[:-1])
    mq = re.search('(?i)\\b(?:on|in|at|inside) the ([a-z]+)\\b', 問)
    if not mq or re.search('(?i)\\b(?:and|all|total|together|combined)\\b', 問):
        return None
    Z = mq.group(1).lower()
    提 = [m for m in re.finditer(f'(?i)\\b{re.escape(Z)}e?s?\\b', 身)]
    進 = list(re.finditer(f'(?i)\\b(\\d+)\\s+(?:[a-z-]+\\s+){{0,2}}?(?:to|onto|on|into|in)\\s+(?:a|the|an)\\s+{re.escape(Z)}\\b', 身))
    if len(提) != 1 or len(進) != 1:
        return None
    if not re.search('(?i)\\b(?:the|all the) (?:remaining|rest|others?|leftover)\\b[^.]*\\bto the [a-z]+', 身):
        return None
    N = Fraction(進[0].group(1))
    if not any((Fraction(x) > N for x in re.findall('\\b\\d+\\b', 身[:進[0].start()]))):
        return None
    if a != N:
        return f'問的 {Z} 只收到一筆 {N}，其餘明講搬去別處，答案卻是 {a}'
    return None

def _組單(頭, 尾):
    頭 = 頭.lower()
    if 尾.lower() == 'es' and (not re.search('(?:x|ch|sh|ss|v|i)$', 頭)):
        return 頭 + 'e'
    return 頭

def 子集答全組(q, 答):
    try:
        from fractions import Fraction
        a = Fraction(str(答))
    except (ValueError, ZeroDivisionError):
        return None
    句 = _句們(q)
    if len(句) < 2:
        return None
    問 = 句[-1]
    身 = ' '.join(句[:-1])
    數詞 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12}
    組們 = [(m, int(m.group(1)), _組單(m.group(2), m.group(3)), int(m.group(4))) for m in re.finditer('(?i)\\b(\\d+)\\s+(?:[a-z-]+\\s+){0,2}?([a-z]+?)(e?s)\\b,?\\s+each\\s+(?:holding|containing|with|having|carrying|filled with|packed with|of)\\s+(\\d+)\\b', 身)]
    組們 += [(m, int(m.group(1)), _組單(m.group(2), m.group(3)), int(m.group(4))) for m in re.finditer('(?i)\\b(\\d+)\\s+(?:[a-z-]+\\s+){0,2}?([a-z]+?)(e?s)\\b[^.]*\\.\\s+Each\\s+(?:[a-z-]+\\s+)?[a-z]+\\s+(?:has|holds|contains|had|held|contained|carries|carried)\\s+(\\d+)\\b', 身)]
    if _開('量錨_分組範圍'):

        def _單數(w):
            w = w.lower()
            return _組單(w[:-2], 'es') if w.endswith('es') else w[:-1]
        範圍組 = [(m.end(), int(m[2]), _單數(m[3]), int(m[4])) for m in re.finditer('(?i)\\b(each of (?:the )?)?(\\d+) (?:[a-z-]+ ){0,2}?([a-z]+s) (?(1)(?:had|have|has|held|hold|contain|contained)|of) (\\d+)\\b', 身)]
        範圍組 += [(m.end(), N, C, M) for m, N, C, M in 組們]
        範圍組 += [(m.end(), int(m[1]), _單數(m[2]), int(m[3])) for m in re.finditer('(?i)\\b(\\d+) (?:[a-z-]+ ){0,2}?([a-z]+s) with (\\d+) (?:[a-z-]+ ){1,4}in each\\b', 身)]
        for 尾, N, C, M in 範圍組:
            if N <= 1 or M <= 0 or a != N * M:
                continue
            單名 = re.escape(C)
            if re.search(f'(?i)\\b(?:in (?:any (?:single )?|a (?:single )?){單名}|did (?:a|one|any) {單名} (?:contain|hold|have))\\b', 問) and (not re.search('(?i)\\b(?:all|combined|together|and|total|altogether)\\b', 問)):
                return f'只問單一 {C} 卻取全組乘積 {N}×{M}'
            後 = 身[尾:]
            if re.search(f'(?i)\\b(?:one|1) {單名} was cancel(?:l)?ed before shipping\\b', 後) and re.search(f'(?i)\\b(?:all )?the (?:other|remaining) {單名}e?s arrived\\b', 後) and (not re.search('(?i)\\b(?:replacement|replaced|reinstated|reordered|extra|additional|instead)\\b', 後)) and re.search('(?i)\\barrived\\b', 問) and (not re.search('(?i)\\b(?:ordered|originally|would|if|cancell?ed)\\b', 問)):
                return f'出貨前取消一個 {C}，問實到卻取全組乘積 {N}×{M}'
            短 = [w for w in re.findall('(?i)\\b(?:the|that|this|one) ([a-z]{4,})\\b(?!s\\b)', 問) if C.endswith(w.lower()) and w.lower() != C]
            短指 = any((re.search(f'(?i)\\b(?:the|that|this) {re.escape(w)} (?:closest|nearest|by|near|next|under|over|beside|on|in|at|that|which|with)\\b', 問) for w in 短))
            if (短指 or re.search(f'(?i)\\b(?:in|on|at|from) (?:the|that|this|one) (?:[a-z-]+ )?{單名}\\b|\\bone of the (?:[a-z-]+ )?{單名}e?s\\b', 問)) and (not re.search('(?i)\\b(?:all|combined|together|and|each|every)\\b', 問)):
                return f'單一 {C} 的所求卻取全組乘積 {N}×{M}'
            未 = re.search(f"(?i)\\b(?:one|1|a) {單名} (?:never arrived|did not arrive|didn't arrive|was not delivered|wasn't delivered)\\b", 身[尾:])
            if 未 and re.search('(?i)\\b(?:arrived|delivered|received)\\b', 問) and (not _補到已算(身[尾 + 未.end():], 未.group(0), 單名, 問)):
                return f'有 {C} 未送達，實收卻取全組乘積 {N}×{M}'
    for m, N, C, M in 組們:
        k字 = re.search(f"(?i)\\b(?:delivered|gave|sold|sent|shipped|moved|carried|brought|unloaded|dropped off|handed)\\s+({'|'.join(數詞)})\\s+(?:of the\\s+)?(?:[a-z-]+\\s+)?{re.escape(C)}e?s\\b", 身)
        if k字:
            身 = 身.replace(k字.group(1), str(數詞[k字.group(1).lower()]), 1)
        單 = f'{re.escape(C[:-1])}(?:f|fe)' if C.endswith('v') else re.escape(C)
        if a == N * M and re.search(f'(?i)\\b(?:the|that|this|one|a single) (?:[a-z-]+ )?{單}\\b(?!e?s\\b)', 問) and (not re.search('(?i)\\b(?:all|altogether|in total|total|combined|every|each)\\b', 問)):
            return f'問的是其中一個 {C}，答案卻是 {N} 個 {C} 的全部（{N}×{M}）'
        容詞 = f'{re.escape(C)}e?s|boxes|cartons|crates|bags|cases|barrels|baskets|bins|packs|jars|trays|buckets|sacks'
        k = re.search(f'(?i)\\b(?:delivered|gave|sold|sent|shipped|moved|carried|brought|unloaded|dropped off|handed)\\s+(\\d+)\\s+(?:of the\\s+)?(?:[a-z-]+\\s+)?(?:{容詞})\\b|\\b(\\d+)\\s+(?:of the\\s+)?(?:[a-z-]+\\s+)?(?:{容詞})\\s+were\\s+(?:delivered|sent|shipped|given|sold|moved|unloaded)\\b', 身[m.end():])
        K = int(k.group(1) or k.group(2)) if k else None
        if K is not None and K < N and re.search('(?i)\\b(?:receive|received|get|got|deliver\\w*|sold|sent|shipped|given)\\b', 問) and (not re.search('(?i)\\b(?:left|remain\\w*|still|kept|keep|stay\\w*)\\b', 問)) and (a != K * M) and (not re.search('(?i)\\b(?:in|from|per) (?:one|1|each|a single|every|a) (?:[a-z-]+ )?[a-z]+\\b|\\bper\\b', 問)):
            return f'只有 {K} 個 {C} 交出去、每個 {M}，收到的應是 {K}×{M}，答案卻是 {a}'
    return None
_問物泛詞 = {'item', 'items', 'thing', 'things', 'people', 'persons', 'person', 'objects', 'object', 'pieces', 'piece', 'units', 'unit', 'more', 'fewer', 'total', 'times', 'ones', 'one', 'kinds', 'types', 'sorts', 'groups', 'sets', 'pairs', 'members', 'of', 'in', 'such', 'each', 'different', 'students', 'kids', 'children', 'visitors', 'guests', 'friends', 'workers', 'players', 'individuals', 'adults', 'animals', 'pets', 'toys', 'fruits', 'vegetables', 'flowers', 'plants', 'trees', 'vehicles', 'books', 'coins', 'bills', 'notes', 'trips', 'rounds', 'turns', 'games', 'boys', 'girls', 'men', 'women', 'employees', 'passengers', 'tickets', 'seats', 'rows', 'steps', 'laps', 'pages', 'words', 'questions', 'problems', 'servings', 'slices', 'portions', 'batches', 'packs', 'packages', 'boxes', 'bags', 'containers', 'full', 'whole', 'complete', 'remaining', 'additional', 'extra', 'left', 'total'}
_單位詞 = '(?:seconds?|minutes?|hours?|days?|weeks?|months?|years?|dollars?|cents?|miles?|feet|foot|inches?|yards?|meters?|metres?|centimeters?|kilometers?|liters?|litres?|milliliters?|gallons?|quarts?|pints?|cups?|ounces?|pounds?|grams?|kilograms?|kg|lbs?|tons?|degrees?|percent|points?|calories?|square|cubic)'

def 問物沒出現(q):
    句 = _句們(q)
    if len(句) < 2:
        return None
    m = re.search('(?i)\\b(?:price|cost|value) of (?:the|a|an|one|each|his|her|their) ((?:[a-z-]+ ){0,3}?([a-z]+))\\s*(?:\\?|$|,|\\b(?:after|before|when|if|in|at|for|on|now|today|with|that|which)\\b)', 句[-1])
    if not m:
        m = re.search('(?i)\\bhow many ((?:[a-z-]+ ){0,3}?([a-z]+)) (?:did|do|does|are|were|is|was|will|would|can|could|should|has|have|had|remain\\w*)\\b', 句[-1])
        if not m:
            return None
        詞 = m.group(2).lower()
        if 詞 in _問物泛詞 or re.fullmatch(_單位詞, 詞) or 詞 in ('but', 'and', 'or', 'not', 'like', 'likes', 'than', 'that', 'who', 'which', 'only', 'also', 'both') or re.search('(?i)\\b(?:like|likes|but|and|or|who|that)\\b', m.group(1)):
            return None
        幹 = re.sub('(?:ies)$', 'y', 詞) if 詞.endswith('ies') else re.sub('(?:es|s)$', '', 詞) if len(詞) > 4 else 詞
        身 = ' '.join(句[:-1])
        if re.search(f'(?i)\\b{re.escape(幹[:max(3, len(幹) - 1)])}', 身):
            return None
        if re.search('(?i)%|\\bpercent|\\brest\\b|\\bremaining\\b|\\bother\\b|\\bothers\\b|\\bdifferent\\b|\\beach\\b|\\bper\\b|\\bevery\\b|\\bif\\b|\\bmakes?\\b|\\bneeds?\\b|\\bused?\\b', 身):
            return None
        身物 = {re.sub('(?:es|s)$', '', w.lower()) for w in re.findall('\\b\\d+(?:\\.\\d+)?\\s+(?:[a-z-]+\\s+)?([a-z]+s)\\b', 身)}
        if len(身物) != 1:
            return None
        mv = re.search('(?i)\\b(?:did|do|does|will|would|can|could)\\s+(?:[A-Z][a-z]+(?:\\s+[A-Z][a-z]+)?|he|she|they|it|the [a-z]+)\\s+(?:actually\\s+|really\\s+|finally\\s+)?([a-z]+)\\b', 句[-1])
        if not mv or mv.group(1).lower() in ('have', 'get', 'need', 'own', 'keep', 'hold', 'buy', 'make', 'use', 'take', 'see', 'find', 'count', 'spend'):
            return None
        動 = mv.group(1).lower()
        不規則 = {'sell': 'sold|sell', 'bake': 'bak', 'catch': 'caught|catch', 'bring': 'brought|bring', 'eat': 'ate|eat', 'give': 'gave|give', 'win': 'won|win', 'grow': 'grew|grow', 'pick': 'pick', 'plant': 'plant'}
        if not re.search(f'(?i)\\b(?:{不規則.get(動) or re.escape(動[:max(3, len(動) - 1)])})', 身):
            return None
        return f'問的東西（{m.group(1)}）題目沒提過（題目 {動} 的只有 {next(iter(身物))}），帳裡沒有它'
    詞 = m.group(2).lower()
    if 詞 in ('item', 'items', 'thing', 'things', 'one', 'ones', 'product', 'products', 'purchase', 'order', 'total', 'whole', 'set', 'pair', 'bundle', 'package', 'trip', 'meal', 'bill'):
        return None
    幹 = re.sub('(?:es|s)$', '', 詞) if len(詞) > 4 else 詞
    if re.search(f'(?i)\\b{re.escape(幹)}', ' '.join(句[:-1])):
        return None
    return f'問的東西（{m.group(1)}）題目沒提過，帳裡沒有它'
