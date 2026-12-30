# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from functools import lru_cache
import 詞形
import 題文正規
from 價錢說法 import _成, _值, _寫成
from 概念 import 價錢, 升降
_數 = '\\d[\\d,]*(?:\\.\\d+)?'
_多少 = f'(?:\\$ ?{_數}|{_成}|{_數}(?: (?!percent)[a-z]+)?)'
_量 = f'(?P<值>\\$ ?{_數}|{_數}(?= ?[a-z]|\\b))(?: (?P<單>(?!and\\b|but\\b|then\\b)[a-z]+))?'
_第幾 = '(?:round|week|day|month|quarter|half|game|year|hour|inning|set) (?:\\d+|one|two|three|four|five|six)'
_時尾 = f"(?: (?:in|on|by|at|during|after|before|over|through|this|last|the next|when|because of|due to)(?: {_第幾}|(?: (?!each\\b|every\\b|per\\b|of\\b|to\\b|than\\b|and\\b|then\\b)[A-Za-z'-]+)+))*"
_誰的 = "(?:(?:The|An?|Its|His|Her|Their) (?:[a-z]+(?: [a-z]+)?'s )?|[A-Z][a-z]+'s )?"
_是 = '(?:was|is|were|are|stood at|stands at|reads?|measured|measures|totaled|had been|started at|began at|costs?)'
_名字 = '(?P<名>(?:[A-Za-z]+ ){0,5}?[A-Za-z]+)'
_本來 = [re.compile(f'^{_誰的}{_名字} {_是} {_量}(?P<尾>{_時尾})(?P<後>\\.|,? (?:and|but|then) .+)$'), re.compile(f'^{_誰的}(?P<值>\\$ ?{_數}|{_數}[- ][a-z]+) (?P<單>)(?P<名>(?:[a-z]+ ){{0,2}}?[a-z]+) (?P<後>.+)$'), re.compile(f'^The (?P<名>[a-z]+) of an? (?P<值>\\$ ?{_數})(?P<單>)(?P<尾>)(?: [a-z]+){{1,3}}? (?P<後>.+)$'), re.compile(f'^{_誰的}{_名字} of {_量} (?P<尾>)(?P<後>.+)$'), re.compile(f'^(?:The|An?|[A-Z][a-z]+)(?P<名>(?: [a-z]+)*) weigh(?:s|ed) {_量}(?P<尾>{_時尾})(?P<後>\\.|,? (?:and|but|then) .+)$'), re.compile(f"^(?:The|An?|[A-Z][a-z]+)(?P<名>(?: [a-z]+(?:'s)?)*) (?P<動>[a-z]+) (?P<值>{_數}) (?P<單>[a-z]+)(?P<尾>(?: (?:a|per|each|every) (?:day|week|month|year))?{_時尾})(?P<後>\\.|,? (?:and|but|then) .+)$")]
_段接 = re.compile('(?:,? (?:and|but) (?:then |later |finally )?|, then |; (?:then )?)')
_主 = '(?:(?P<主>it|they|he|she|(?:its |his |her |their |the )?(?:[a-z]+ ){0,2}?[a-z]+) )??'
_變了 = re.compile(f'^(?:Then |Later |Next |Finally |Afterwards )?,? ?{_主}(?:(?:has|have|had|was|were|is|then|later|also|soon|first) )*(?P<動>(?!by\\b|up\\b|down\\b|in\\b)[a-z]+)(?: (?P<小>up|down))?(?: in (?:value|price|weight|size))?(?: by)?(?: another)? (?P<多>{_多少})(?: in (?:value|price|weight|size))?(?P<尾>{_時尾})\\.?$', re.I)
_得一次 = re.compile(f'^(?:Then |Later )?,? ?{_主}(?:receives?|received|gets?|got|had|has|saw|sees|takes?|took|undergoes|underwent) an? (?P<多>{_多少}) (?P<動>[a-z]+)(?P<小>)(?P<尾>{_時尾})\\.?$', re.I)
_現在的字 = '(?:new|current|final|latest|resulting|total|present|ending|updated)'
_問 = [re.compile(f'^What (?:is|are|was|were|will|does|did) (?:be )?(?:the|its|his|her|their) (?P<修>(?:[a-z]+ )*?)(?P<名>[a-z]+)(?: be)?(?P<尾> worth now| now| today|{_時尾})\\?$', re.I), re.compile('^(?:What|How much) (?:does|do|did) (?P<修>)(?:it|he|she|the (?P<名>[a-z]+)) weigh(?P<尾> now| today)?\\?$', re.I), re.compile('^How much (?:is|are) (?P<修>)(?:it|the (?P<名>[a-z ]+?))(?: worth)?(?P<尾> now| today)?\\?$', re.I), re.compile('^How many (?P<修>)(?P<名>[a-z]+) (?:attended|remain|remained|(?:are|were) (?:there|left)|(?:does|do|did) (?:the |a )?[a-z]+(?: [a-z]+)? [a-z]+)(?P<尾> now| today|)\\?$', re.I)]

@lru_cache(None)
def _往哪(動: str, 小: str) -> str:
    原 = 詞形.動詞原形(動) or 動
    if 升降.是乘除(原):
        return ''
    if (v := (升降._往哪(原, 小) or 升降._往哪(動, 小))):
        return v
    from 移轉字 import 動詞表
    return {'得': '升', '失': '降'}.get(動詞表().get(原, ('', ''))[1], '') if 原 in ('gain', 'lose', 'add') else ''

def _短(字: str) -> str:
    return 詞形.幹(字.lower()) or 字.lower()

def _是它(主: str, 名們: list) -> bool:
    字們 = [w for w in 主.lower().split() if w not in ('the', 'its', 'his', 'her', 'their')]
    return not 字們 or 字們 == ['it'] or _短(字們[-1]) in {_短(x) for x in 名們}

def _一段(句: str, 單: str, 名們: list):
    m = next((m for 樣 in (_得一次, _變了) if (m := 樣.match(句)) and _往哪(m['動'].lower(), (m['小'] or '').lower())), None)
    if not m or not _是它(m['主'] or '', 名們):
        return None
    向 = _往哪(m['動'].lower(), (m['小'] or '').lower())
    多 = m['多'].strip()
    if re.fullmatch(_成, 多):
        寫 = _寫成(_值(多))
    else:
        數 = re.search(_數, 多)[0].replace(',', '')
        位 = 'dollars' if '$' in 多 else (多.split() + [''])[1] if ' ' in 多 else ''
        if 位 and _短(位) != _短(單):
            return None
        寫 = f'{數} {單}'.strip()
    return (向, 寫, m['尾'].lower())

def _各段(後: str, 單: str, 名們: list):
    後 = re.sub('^,? ?(?:and|but|then) (?:then )?', '', 後.strip()).strip()
    們, 出 = ([x for x in _段接.split(後) if x.strip(' .')], [])
    for x in 們:
        if (一 := _一段(x.strip(), 單, 名們)) is None:
            return None
        出.append(一)
    return 出 or None

@lru_cache(None)
def _寫得進(名: str, 說: str) -> bool:
    from 概念 import 行成事實
    try:
        行 = 行成事實.讀(f'The {名} {說}.')
    except Exception:
        return False
    return any((x.startswith('(量值') or x.startswith('(價') for x in 行)) and (not any((x.startswith('不懂') for x in 行)))

def _泛稱(單: str, 頭: str) -> set:
    return {'value', 'level', 'reading', 'amount', 'total', 'figure', 'size', 'worth'} | ({'price', 'cost'} if 頭 in ('price', 'cost') else set() if 單 == 'dollars' else {'number', 'count', 'tally'})

def _讀本來(句: str):
    for i, 樣 in enumerate(_本來):
        for m in _各種切法(樣, 句):
            值, 單, 名們, 後 = (m['值'], m['單'] or '', m['名'].lower().split(' of ')[0].split(), m['後'].strip())
            if i == 1 and '$' not in 值:
                值, 單 = re.split('[- ]', 值, maxsplit=1)
            if '$' in 值:
                if 單 and 單 != 'dollars':
                    後 = f"{單} {m['後']}"
                值, 單 = (值.replace('$', '').strip(), 'dollars')
            if i == 5:
                頭, 名們 = ('number', [單, *名們, *(k for k in _有幾個的名字() if ' ' not in k), *(['it'] if m['動'] in ('had', 'has') else [])])
                單 = ''
            elif i == 4:
                頭 = 'weight'
                名們 = ['weight', 'he', 'she', *名們]
            elif re.search(' reads? \\$?\\d', 句):
                頭 = 'reading'
            else:
                頭 = 名們[-1]
                if 單 != 'dollars' and (not 升降._是數量(_短(頭))):
                    continue
                if not 升降._是數量(_短(頭)):
                    頭 = 'price'
            名們 = [*名們, 頭, *_泛稱(單, 頭)]
            段們 = [] if 後 in ('.', '') else _各段(後, 單, 名們)
            if 段們 is not None and (i != 5 or 詞形.動詞原形(m['動'])):
                return (頭, 名們, 值.replace(',', ''), 單, 段們)
    return None

@lru_cache(1)
def _有幾個的名字() -> frozenset:
    import 問什麼
    return frozenset(問什麼._表['就是幾個'])

def _各種切法(樣, 句: str):
    if (m := 樣.match(句)):
        yield m
        for k in range(1, 3):
            長 = 樣.pattern.replace('{0,5}?', f'{{{k}}}').replace('{0,2}?', f'{{{k}}}').replace('{1,3}?', f'{{{k + 1}}}')
            if 長 != 樣.pattern and (n := re.match(長, 句)) and (n.groups() != m.groups()):
                yield n
_分 = '\\d+/\\d+|(?:an? |one[- ])?(?:half|quarter|third|fourth|fifth|sixth|eighth|tenth)|(?:two|three)[- ](?:thirds|quarters|fourths|fifths)'
_額 = re.compile(f'\\$ ?(?P<元>{_數})|(?P<成>{_數} ?(?:%|percent\\b)|\\b(?:{_分})\\b(?!-| (?:day|week|month|year|hour|time|grade)))|(?P<數>\\b{_數})(?: (?P<單>[a-z][a-z-]+))?', re.I)
_月 = 'January|February|March|April|May|June|July|August|September|October|November|December|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|spring|summer|autumn|winter|noon|midnight|dawn|sunrise|(?:19|20)\\d\\d'
_鐘 = re.compile('(?i)\\b(?:at |by )?\\d+:\\d\\d(?: ?[ap]\\.?m\\b\\.?)?|\\b(?:\\d+|one|two|three|four|five|six|seven|eight|nine|ten) (?:days?|weeks?|months?|years?|hours?|minutes?)(?: later| earlier)?\\b|\\bfirst (?=it\\b)')
_別 = re.compile("(?i)\\b(?:each|every|per|if|average[sd]?|twice|times|double[sd]?|tripled?|as (?:many|much)|than|ratio|percent of the|respectively|both|other|another|some|most|or|not|never|instead|half as|original|initial|starting|first|regular|tax|tip|interest|commission|full|empty|all|will|would|tomorrow|perimeter|area|radius|diameter|width|side|about|nearly|almost)\\b|\\bto (?:[a-z]+ )?\\$? ?\\d|\\bover \\$?\\d|(?<![\\w])-\\d|'ll\\b|\\bthe (?:third|fourth|fifth|sixth|eighth|tenth|quarter)\\b")
_留 = re.compile('(?i)\\b(?:leaving|left|now|reads?|came to|reached|stands?|stood|tipped|ended|with a (?:final|new))\\b')

def _份(字: str) -> F:
    if '/' in 字:
        return F(字)
    if re.search('\\d', 字):
        return _值(字)
    import 數詞
    *前, 尾 = re.split('[- ]', 字.lower())
    return F(數詞.個.get(''.join(前), 1), 數詞.分母值[尾.rstrip('s') if 尾 != 'half' else 尾])

def _哪邊(段: str) -> str:
    段 = re.sub('(?i)\\b(?:for|of) (?:a|an|the) [a-z ]+? sale\\b|\\bin the fall\\b|\\b(?:more|less|fewer|additional|extra|number)\\b', '', 段)
    if not (m := _額.search(段)) or re.search('(?i)\\b(?:came|comes|is|was|stood|started|tipped [a-z ]+) (?:to|at|now)?\\s*$', 段[:m.start()]):
        return ''
    前, 後 = (re.findall('[a-z]+', x.lower()) for x in (段[:m.start()], 段[m.end():]))
    前 = 前[-8:][::-1]
    for 字們 in (前, 後[:4]):
        for w in 字們:
            if w not in ('by', 'in', 'up', 'down', 'over', 'then', 'a', 'the', 'to') and (v := _往哪(w, '')):
                return v
    return next(({'up': '升', 'down': '降'}[w] for w in 前 + 後[:3] if w in ('up', 'down')), '')

def _小段們(句: str) -> list:
    句 = 句.strip().rstrip('.?!')
    if re.search('(?i)(?<!^)(?<![,;] )\\bafter\\b', 句) and len(_額.findall(_鐘.sub('', re.split('(?i)\\bafter\\b', 句, maxsplit=1)[1]))) and (not re.match('(?i)after\\b', 句)):
        return []
    return [x.strip(' ,') for x in re.split('(?i),(?!\\d)|;|\\band then\\b|\\bthen\\b|\\bbefore\\b(?! (?:the|that|this|today|it was)\\b)|\\bfollowed by\\b|\\bwhen it\\b|\\band\\b(?=[^,;]*\\d|[^,;]*\\b(?:half|quarter|third|fifth)\\b)', 句) if x.strip(' ,')]

def _標籤(段: str) -> set:
    return {w.lower() for w in re.findall(f'\\b(?:{_月})\\b', 段)}

def _長句(題: str):
    *身, 問 = 題文正規.切句(題) or ['']
    if (m := re.fullmatch('(.+?)[,;] (?:so )?((?:how|by how|what|find)\\b[^;]+?\\?)', 問)):
        身, 問 = ([*身, m[1] + '.'], m[2])
    本, 件, 尾, 單們, 本標 = (None, [], None, set(), set())
    for 句 in 身:
        if _別.search(re.sub('(?i)^first,? ', '', 句)):
            return None
        段們 = _小段們(句)
        if not 段們:
            return None
        for 段 in 段們:
            淨 = re.sub('\\b(?:19|20)\\d\\d\\b', '', _鐘.sub('', 段))
            額 = list(_額.finditer(淨))
            if not 額:
                continue
            if len(額) > 1:
                return None
            m, 向 = (額[0], _哪邊(淨))
            if 向 == '亂':
                return None
            if m['元'] or m['數']:
                單 = 'dollars' if m['元'] else _短(m['單'] or '')
                if 單 in ('more', 'additional', 'extra'):
                    單 = ''
                單們 |= {單} - {''}
                值 = (m['元'] or m['數']).replace(',', '')
            else:
                值 = _寫成(_份(m['成']))
            if m['成'] and (not 向):
                return None
            if 向:
                件.append((向, 值, _標籤(段)))
            elif 本 is None and (not 件):
                本, 本標 = (值, _標籤(段))
            elif 件 and 尾 is None and _留.search(淨):
                尾 = 值
            else:
                return None
    return (本, 件, 尾, 單們, 本標, 問) if 件 and (本 is None) != (尾 is None) else None

def 長句(題: str) -> str:
    讀 = _長句(題)
    if not 讀:
        return 題
    本, 件, 尾, 單們, 本標, 問 = 讀
    if not any(('%' in 多 or '/' in 多 for _, 多, _ in 件)) or re.search('(?i)\\bhow much more\\b(?!.*\\bthan\\b)|\\b(?:will|would|area|perimeter)\\b', 問):
        return 題
    if len({x for x in 單們 if x not in ('dollars',)}) > 1 or ('dollars' in 單們 and len(單們) > 1):
        return 題
    身文 = 題[:題.rindex(問)] if 問 in 題 else 題
    if any((w not in 身文 for w in re.findall('(?<=\\s)[A-Z][a-z]+', 問))):
        return 題
    if any((w.lower() not in 身文.lower() for w in re.findall('(?i)\\b(?:yearly|annual|monthly|weekly|daily|hourly|(?:per|each|a|every|in a) (?:year|month|week|day|hour))\\b', 問))):
        return 題
    價 = 'The price'
    變 = [f"{('Then the' if i else 'The')} price {('increased' if 向 == '升' else 'decreased')} by {多}{('' if '%' in 多 or '/' in 多 else ' dollars')}." for i, (向, 多, _) in enumerate(件)]
    q = 問.lower()
    問前 = bool(re.search('\\b(?:original(?:ly)?|before|initial(?:ly)?|at (?:the )?(?:start|first|beginning)|starting)\\b', q))
    if 本 is None:
        return ' '.join([*變, f'The price is {尾} dollars now.', 'What was the original price?']) if (問前 or _標籤(問)) and ' than ' not in q else 題
    頭 = f'{價} was {本} dollars.'
    標 = _標籤(問)
    if (m := re.search('\\b(?:how (?:many|much)|by how (?:many|much))\\b.*\\b(higher|more|warmer|greater|taller|heavier|lower|less|fewer|colder|shorter|lighter)\\b.*\\bthan\\b', q)):
        if not (問前 or 標 & 本標 or re.search('\\bthan (?:it|where it|when)\\b', q)):
            return 題
        return ' '.join([頭, *變, f"How many dollars {('higher' if m[1] in ('higher', 'more', 'warmer', 'greater', 'taller', 'heavier') else 'lower')} is the final price than the original price?"])
    if re.search('^(?:by )?how (?:many|much)\\b.*\\bdid\\b.*\\b(?:increase|decrease|rise|fall|drop|change|grow|shrink|go up|go down)\\b', q):
        return ' '.join([頭, *變, 'What is the difference between the original price and the final price?']) if len(件) == 1 else 題
    if 問前 or re.search('\\b(?:difference|than|total|in all|altogether|change|increase|decrease|percent)\\b', q):
        return 題
    if 標:
        中 = [i for i, x in enumerate(件) if 標 & x[2]]
        if not 中 and 標 & 本標:
            return 題
        if 中:
            變 = 變[:中[-1] + 1]
        elif not re.search('\\bafter\\b', q):
            return 題
    elif not re.search('\\b(?:now|final|finally|end|current|new|left|then|after|later)\\b', q):
        return 題
    return ' '.join([頭, *變, 'What is the price now?'])
_是幾 = re.compile(f'^The (?P<名>[a-z]+) (?:of|at|in|for) [^.\\d]+? (?:was|is) (?P<值>{_數})(?: [a-z]+)?\\.$')
_進來離開 = re.compile('(?i)^(?:then,? |later,? |next,? |after that,? |on [a-z]+,? |in [a-z]+,? )*(?P<數>[a-z-]+|\\d[\\d,]*) (?P<餘>[a-z][^\\d]*)$')

def _人數變了(題: str) -> str:
    from 字義 import _是人的說法, 進出方向
    from 數詞 import 整數詞
    *身, 問 = 題文正規.切句(題) or ['']
    if not 身 or not (m := _是幾.match(身[0])) or m['名'] not in _有幾個的名字() or (not re.fullmatch(f"(?i)what is (?:the|its) (?:new |current |final )?{m['名']}(?: of [a-z' ]+)?(?: now)?\\?", 問)):
        return 題
    件 = []
    for 段 in (x for s in 身[1:] for x in re.split(',? and (?=(?:\\d|[a-z-]+ (?:new |more |other |[a-z]+s )))|, (?=\\d)', s.rstrip('.'))):
        if not (k := _進來離開.match(段.strip())):
            return 題
        數 = k['數'].replace(',', '')
        數 = 數 if 數.isdigit() else str(整數詞().get(數.lower(), ''))
        字們 = [w for w in k['餘'].lower().split() if w not in ('new', 'more', 'other', 'additional')]
        誰 = 字們[0] if len(字們) > 1 and (not 進出方向(' '.join(字們[:2]))) and (not 進出方向(字們[0])) else ''
        if 誰 and (not _是人的說法(誰)) and (_短(誰) not in {_短(w) for w in re.findall('[A-Za-z]+', 身[0])}):
            return 題
        向 = next((v for 起 in (0, 1) for 長 in (3, 2, 1) if (v := {'得': '升', '失': '降'}.get(進出方向(' '.join(字們[起:起 + 長]))))), '')
        if not 數 or not 向:
            return 題
        件.append((向, 數))
    if not 件:
        return 題
    return ' '.join([f"The number was {m['值'].replace(',', '')}.", *(f"{('Then it' if i else 'It')} {('increased' if 向 == '升' else 'decreased')} by {數}." for i, (向, 數) in enumerate(件)), 'What is the number now?'])
_從到 = re.compile(f'^(?:[A-Z][^,\\d]*, )?(?P<名>[A-Za-z][^,\\d$]*?) (?P<動>[a-z]+)(?: (?P<小>up|down))? from (?P<元>\\$ ?)?(?P<甲>{_數})(?: (?P<單>[a-z]+))? to \\$? ?(?P<乙>{_數})(?: [a-z]+)?(?: (?:in|on|by|over|during|after|last|this) [^\\d]+)?\\.$')
_問變多少 = re.compile('(?i)^(?:by how (?:many|much)(?: [a-z]+)? did [^?\\d]*?|how (?:many|much)(?: more| fewer| less)?(?: [a-z]+)? did [^?\\d]*?|what (?:is|was) the (?:amount of |size of )?(?:the )?)(?P<動>[a-z]+)(?: (?P<小>up|down))?(?: by)?(?: in [^?\\d]+)?\\?$')

def _從幾到幾(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    if len(身) != 1 or not (m := _從到.match(身[0])) or (not (q := _問變多少.match(問))):
        return 題
    向, 問向 = (_往哪(m['動'], m['小'] or ''), _往哪(q['動'].lower(), (q['小'] or '').lower()))
    if not 向 or (問向 != 向 and q['動'].lower() not in ('change', 'changed')):
        return 題
    動 = 'rose' if 向 == '升' else 'fell'
    return f"The price {動} from {m['甲']} dollars to {m['乙']} dollars. By how many dollars did it {('rise' if 向 == '升' else 'fall')}?"

def 照題(題: str) -> str:
    from 常識 import 結果
    if 結果.在說(題):
        return 題
    if (換 := _人數變了(題)) != 題 or (換 := _從幾到幾(題)) != 題:
        return 換
    *身, 問 = 題文正規.切句(題) or ['']
    if not 身 or not 問.endswith('?') or len(身) > 4 or (len(re.findall('\\d|\\b(?:half|quarter|third|fifth)\\b', 題)) < 2) or (not any((樣.match(問) for 樣 in _問))) or (not (本 := _讀本來(身[0]))):
        return 題
    頭, 名們, 值, 單, 段們 = 本
    for s in 身[1:]:
        if (們 := _各段(s, 單, 名們)) is None:
            return 題
        段們 = 段們 + 們
    q = next((m for 樣 in _問 if (m := 樣.match(問))), None)
    if q and re.match('What (?:was|were) ', 問) and (not q['修']) and (not q['尾']):
        return 題
    if not 段們 or not q or any((w not in 題[:題.rindex(問)] for w in re.findall('(?<=\\s)[A-Z][a-z]+', 問))):
        return 題
    if 問.lower().startswith('how many'):
        if _短(q['名']) != _短(單 or 名們[0]) and (not (not 單 and 頭 in _有幾個的名字())):
            return 題
    elif not _是它(q['名'] or '', 名們):
        return 題
    時們 = {w for 段 in 段們 for w in re.findall('[a-z]+', 段[2])}
    if any((w not in {*名們, *時們} and (not re.fullmatch(_現在的字, w)) for w in q['修'].lower().split())):
        return 題
    尾 = (q['尾'] or '').lower().split()
    若 = [w for w in 尾 + q['修'].lower().split() if w in 時們 and w not in ('in', 'on', 'by', 'at', 'the', 'after', 'during', 'this')]
    if 若:
        段們 = 段們[:max((i for i, 段 in enumerate(段們) if 若[-1] in 段[2].split())) + 1]
    elif len(尾) == 3 and 尾[0] == 'after' and (向 := _往哪(尾[2], '')):
        們 = [i for i, 段 in enumerate(段們) if 段[0] == 向]
        if len(們) != 1:
            return 題
        段們 = 段們[:們[0] + 1]
    elif 尾 and (not re.fullmatch('(?:worth now|now|today|after (?:this|that|these|both|all)(?: (?:the )?changes?)?|after the changes?|in the end|at the end)', ' '.join(尾))):
        return 題
    說 = f'was {值} {單}'.strip()
    名字 = next((x for x in (頭, 'price' if 單 == 'dollars' else 'score' if 單 else 'number') if _寫得進(x, 說)), '')
    if not 名字:
        return 題
    出, 它 = ([f'The {名字} {說}.'], 'the price' if 名字 == 'price' else 'it')
    for i, (向, 多, _) in enumerate(段們):
        出.append(f"{('Then' if i else '')} {它} {('increased' if 向 == '升' else 'decreased')} by {多}.".strip())
    return ' '.join([*(x[:1].upper() + x[1:] for x in 出), f'What is the {名字} now?'])
