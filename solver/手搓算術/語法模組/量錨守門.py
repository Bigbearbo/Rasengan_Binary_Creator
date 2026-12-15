# -*- coding: utf-8 -*-
import os
import re
_人 = 'friends|kids|children|students|people|guests|players|workers|classmates|members|visitors|boys|girls|cousins|neighbors|campers|teammates'
_糊 = 'a few|some|several|a couple of|a handful of|a group of|a number of|a little|a bit of|some extra|a few extra|a few more|some more|several more|more'
_加回動 = 'put|puts|poured|pours|added|adds|returned|returns|tossed|tosses|placed|places|dropped|drops|brought|brings|given|gave|gives|sent|sends|slipped|slips|thrown|threw|mixed|stirred'

def _開(名):
    return os.environ.get(名, '1') not in ('0', 'false', 'False')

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
    m = re.search(f'(?i)\\b(?:{_加回動})\\s+(?:back\\s+)?(?:{_糊})\\b(?:\\s+[a-z]+){{0,3}}?\\s+(?:back|into|in|to|onto)\\b', 身) or re.search(f'(?i)(?<!\\d )(?<!\\d)\\b(?:{_糊})(?:\\s+[a-z]+){{0,3}}?\\s+(?:were|was|are|is|got)\\s+(?:{_加回動})\\s+(?:back\\b|into\\b|in\\b|onto\\b)', 身)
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
    if not re.search('(?i)\\b(?:are|is) (?:there )?(?:left )?(?:in|inside) the [a-z]+|\\bleft\\b|\\bremain\\w*\\b|\\bnow\\b', 問):
        return None
    if re.search('(?i)\\b(?:empty|emptied|starts? with|started with|begins? with|began with|initially|originally|at first|full|holds?|held|contains?|contained|had|has|have|there (?:are|were|is|was))\\b', 身):
        return None
    率 = list(re.finditer('(?i)\\b(\\d+(?:\\.\\d+)?) [a-z]+(?: of [a-z]+)? (?:per|every|each|an|a) (?:second|minute|hour|day|week|month|year)s?\\b', 身))
    時 = list(re.finditer('(?i)\\bfor (\\d+(?:\\.\\d+)?) (?:seconds?|minutes?|hours?|days?|weeks?|months?|years?)\\b', 身))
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

def 查(q, r=None):
    if not isinstance(q, str):
        return None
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
    return None

def 問物沒出現(q):
    句 = _句們(q)
    if len(句) < 2:
        return None
    m = re.search('(?i)\\b(?:price|cost|value) of (?:the|a|an|one|each|his|her|their) ((?:[a-z-]+ ){0,3}?([a-z]+))\\s*(?:\\?|$|,|\\b(?:after|before|when|if|in|at|for|on|now|today|with|that|which)\\b)', 句[-1])
    if not m:
        return None
    詞 = m.group(2).lower()
    if 詞 in ('item', 'items', 'thing', 'things', 'one', 'ones', 'product', 'products', 'purchase', 'order', 'total', 'whole', 'set', 'pair', 'bundle', 'package', 'trip', 'meal', 'bill'):
        return None
    幹 = re.sub('(?:es|s)$', '', 詞) if len(詞) > 4 else 詞
    if re.search(f'(?i)\\b{re.escape(幹)}', ' '.join(句[:-1])):
        return None
    return f'問的東西（{m.group(1)}）題目沒提過，帳裡沒有它'
