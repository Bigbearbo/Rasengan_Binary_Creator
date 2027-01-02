# -*- coding: utf-8 -*-
import re
from functools import lru_cache
_是 = ('is', 'are', 'was', 'were')
_介 = ('in', 'on', 'at', 'into', 'onto', 'from', 'for', 'to', 'by', 'with', 'inside', 'under', 'of')
_冠 = ('a', 'an', 'the', 'his', 'her', 'their', 'its', 'each', 'every', 'one', 'another')
_代主 = ('he', 'she', 'they', 'it')

@lru_cache(maxsize=4096)
def _動形(字: str) -> str:
    import 詞形
    if 字.lower() == 'have':
        return '原'
    return (詞形.查動詞(字.lower()) or {}).get('形', '') if 字.isalpha() else ''

def _數(字: str) -> bool:
    import 數詞
    return bool(re.fullmatch('\\$?\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?%?', 字)) or 字.lower() in 數詞.整數詞()

def _人(字: str) -> bool:
    import 句子成分
    return 字[:1].isupper() and 字.isalpha() and 句子成分.是人名(字)

def _名詞(字: str) -> bool:
    return 字.isalpha() and 字.islower() and (not _數(字)) and (字 not in (*_是, *_介, *_冠, *_代主, 'and', 'or', 'than', 'that', 'which', 'who', 'do', 'does', 'did', 'has', 'have', 'had'))

def _幾個塊(詞: list, i: int) -> int:
    j = i + 1 if i < len(詞) and _數(詞[i]) else i
    if j == i:
        if [w.lower() for w in 詞[i:i + 2]] != ['how', 'many']:
            return i
        j = i + 2
    if j < len(詞) and 詞[j] == 'more':
        j += 1
    起 = j
    同形 = __import__('基本.換寫', fromlist=['單複同形的']).單複同形的
    還沒 = lambda n: 詞[i].lower() not in ('1', 'one', 'a', 'an', 'half') and '/' not in 詞[i] and (_幹(詞[n]) != 詞[n]) and (not any((_幹(w) != w or 同形(w) for w in 詞[起:n])))
    while j < len(詞) and _名詞(詞[j]) and (j - 起 < 3) and (not (j > 起 and (not 還沒(j)) and _動形(詞[j]) and (_動形(詞[j]) in ('過', '分', '三') or _幹(詞[j - 1]) != 詞[j - 1]))):
        j += 1
    if j == 起 or (詞[i] not in ('1', '1/2', 'half') and 詞[i].lower() not in ('one', 'a') and (j < len(詞) + 1) and (_幹(詞[j - 1]) == 詞[j - 1]) and (not __import__('基本.換寫', fromlist=['單複同形的']).單複同形的(詞[j - 1])) and ('/' not in 詞[i])):
        return i
    if '/' in 詞[i] and _動形(詞[j - 1]) == '原' and (_幹(詞[j - 1]) == 詞[j - 1]):
        return i
    if j + 1 < len(詞) and 詞[j] == 'of' and _名詞(詞[j + 1]):
        j += 2
    if [w for w in 詞[j:j + 2]] in (['in', 'total'], ['in', 'all']):
        j += 2
    return j

def _誰塊(詞: list, i: int) -> int:
    if i < len(詞) and 詞[i].lower() in _代主:
        return i + 1
    if i < len(詞) and _人(詞[i]):
        j = i + 1
        while j + 1 < len(詞) and 詞[j] == 'and' and _人(詞[j + 1]):
            j += 2
        return j
    if i + 1 < len(詞) and 詞[i].lower() in _冠 and _名詞(詞[i + 1]):
        return i + 3 if i + 3 < len(詞) and _名詞(詞[i + 2]) and _動形(詞[i + 3]) else i + 2
    return i
_黏 = 'qq'

def _幹(字: str) -> str:
    import 詞形
    前, 黏, 頭 = 字.lower().rpartition(_黏)
    return 前 + 黏 + (詞形.幹(頭) or 頭)

def _大(s: str) -> str:
    return s[:1].upper() + s[1:]

def _小頭(詞: list) -> list:
    return [詞[0].lower(), *詞[1:]] if 詞 else 詞

def _一段(詞: list) -> list:
    import 詞形
    if len(詞) < 3:
        return []
    k = _幾個塊(詞, 0) or (2 if [w.lower() for w in 詞[:2]] == ['at', 'least'] and _數(詞[2]) else 0)
    if k == 2 and 詞[0].lower() == 'at':
        k = 2 + _幾個塊(詞[2:], 0)
    if k and k < len(詞) and (詞[0].lower() != 'how'):
        做 = 詞[k] if 詞[k] in ('do', 'does', 'did') else ''
        人起 = k + bool(做)
        人迄 = _誰塊(詞, 人起)
        if 人迄 > 人起 and 人迄 == len(詞) - 1 and (形 := _動形(詞[-1])):
            動 = 詞[-1] if not 做 else (詞形.動詞變化(詞形.動詞原形(詞[-1]) or 詞[-1]) or {}).get({'do': '原', 'does': '三', 'did': '過'}[做], 詞[-1])
            if 做 and 形 == '原' or (not 做 and 形 in ('原', '三', '過')):
                return [*詞[人起:人迄], 動, *_小頭(詞[:k])]
        if 詞[k] in ('has', 'have', 'had') and _人(詞[k + 1] if k + 1 < len(詞) else '') and (_誰塊(詞, k + 1) == len(詞)):
            return [*詞[k + 1:], 詞[k], *_小頭(詞[:k])]
    if (是 := next((i for i, w in enumerate(詞) if w in _是), 0)) and 是 < len(詞) - 1:
        前, 後 = (詞[:是], 詞[是 + 1:])
        頭 = 前[0].lower()
        滿 = _幾個塊(後, 0) == len(後) or _誰塊(後, 0) == len(後) or (len(後) == 1 and _數(後[0])) or (len(後) == 3 and _數(後[0]) and (後[1:] == ['of', 'them']))
        多 = _幹(前[-1]) != 前[-1].lower() or (len(前) > 1 and _數(前[-2]) and (前[-2] not in ('1', 'one')))
        樣 = _動形(頭) in ('過', '分') and (len(前) == 1 or not (len(前) == 2 and 多)) or 頭 in ('absent', 'present', 'missing', 'put') or (_動形(頭) == '進' and (len(前) > 1 and (後[0] == 'how' or 多 != (詞[是] in ('are', 'were'))) or (len(前) == len(後) == 1 and 詞[是] in ('are', 'were') and _數(後[0]))))
        if 頭 in ('holding', 'containing', 'weighing', 'costing') and len(前) > 1 and _數(前[1]) and 滿:
            return [*後, 詞形.動詞變化(詞形.動詞原形(頭))['三' if 詞[是] in ('is', 'was') else '原'], *前[1:]]
        if 樣 and 滿 and (not any((w in _代主 for w in 後))):
            return [*後, 詞[是], *_小頭(前)]
        if 後 == ['it'] and 頭 not in _冠 and (_數(前[0]) or 樣):
            return ['it', 詞[是], *_小頭(前)]
        if 頭 == 'long' and len(前) >= 3 and 滿:
            return [*後, 詞[是], *[w for w in 前[1:] if w != 'by'], 'long']
        if (介 := next((i for i, w in enumerate(前) if w.lower() in ('into', 'onto', 'in', 'on')), None)) is not None and 介 <= 1 and (len(後) > 1) and (_動形(後[0]) in ('過', '分', '原')) and (_幾個塊(後, 1) == len(後)):
            return [*前[:介], *後[1:], 詞[是], 後[0], *_小頭(前[介:])]
    if 詞[-1] in _是 and len(詞) > 2 and (詞[-2] == 'it') and (_數(詞[0]) or 詞[0].lower() in ('full', 'empty')):
        return ['it', 詞[-1], *_小頭(詞[:-2])]
    return []

def _進出(動: str) -> str:
    import 詞形
    from 基本.查 import 動作類
    return {'拿到': '進', '放': '進', '交出去': '出', '用掉': '出'}.get(動作類(詞形.動詞原形(動) or 動), '')

def _子句(身: str) -> str:
    from .閒話 import _量詞表
    塊 = [x.split() for x in 身.split(', ')]
    做 = lambda 字: _動形(字) in ('三', '過') or 字 in ('has', 'had', 'is', 'was')
    沒數 = lambda 字們: not any((_數(w) for w in 字們)) and (not {*字們} & _量詞表()[0] - {'them', 'it', 'its'})
    for i, 段 in enumerate(塊):
        if i == 0 or 段[0] not in ('who', 'which') or len(段) < 2:
            continue
        前, 後 = (塊[i - 1], 塊[i + 1:])
        兩 = next((k for k, w in enumerate(段) if w == 'and' and k > 1 and (k + 1 < len(段)) and 做(段[k + 2] if 段[k + 1] == 'who' and k + 2 < len(段) else 段[k + 1])), 0)
        if i == 1 and len(前) == 1 and _人(前[0]) and (段[0] == 'who') and 兩 and 後 and 做(段[1]) and 做(後[0][0]):
            二 = 段[兩 + 1:][段[兩 + 1] == 'who':]
            return '. '.join((' '.join(x) for x in ([*前, *段[1:兩]], [*前, *二], [*前, *後[0]]))) + ''.join((', ' + ' '.join(x) for x in 後[1:]))
        數位 = max((k for k, w in enumerate(前) if _數(w)), default=-1)
        if 後 and 數位 >= 0 and (_幾個塊(前, 數位) == len(前)) and 沒數(段[1:]):
            return ', '.join((' '.join(x) for x in [*塊[:i - 1], [*前, *後[0]], *後[1:]]))
        主動 = next((w for w in 前 if 做(w) and w not in ('is', 'was', 'has', 'had')), '')
        副動 = next((w for w in 段[1:] if w not in _是), '')
        if not 後 and 主動 and 沒數(段[1:]) and (進 := _進出(主動)):
            收的 = 段[0] == 'who' and len(前) > 1 and (前[-2] == 'to') and _人(前[-1]) and (進 == '出') and (_進出(副動) == '進') and ({'them', 'it'} & {*段})
            if 收的 or (段[0] == 'which' and 段[1] in _是 and (_進出(副動) == 進)):
                return ', '.join((' '.join(x) for x in 塊[:i]))
    詞 = 身.split()
    k = 詞.index('that') if 'that' in 詞[3:] else 0
    if 0 < k == len(詞) - 4 or 0 < k == len(詞) - 3:
        主動 = next((w for w in 詞[:k] if 做(w)), '')
        if 詞[k + 1] in ('are', 'were') and _進出(主動) == '出' == _進出(詞[k + 2]) and any((_數(w) and _幾個塊(詞[:k], n) == k for n, w in enumerate(詞[:k]))):
            return ' '.join(詞[:k])
    return 身

def 補省的(句: str) -> str:
    if (m := re.fullmatch("([A-Z][a-z]*(?: [a-z]+){0,2})'s ([a-z]+) is ([^,]+?) and its ([a-z]+) is ([^.]+?)\\.", 句)) and all((_數(x.split()[0]) for x in (m[3], m[5]))):
        return f'{m[1]} has {m[2]} {m[3]} and {m[4]} {m[5]}.'
    if (m := re.fullmatch('(?:Determine|Find|Calculate|Compute) the (?![a-z]+er )([a-z]+) length in ([a-z]+)[?.]', 句)):
        return f'What is its {m[1]} in {m[2]}?'
    if re.search('\\s*\\((?:24|12)[- ]hour clock\\)', 句, re.I):
        句 = re.sub('\\s*\\((?:24|12)[- ]hour clock\\)', '', 句, flags=re.I)
    if re.search('\\bextends (?=\\S+ (?:[a-z]+ )?by )', 句):
        句 = re.sub('\\bextends\\b', 'measures', 句, count=1)
    if (m := re.fullmatch('((?:A|An|The) (?:[a-z]+ )?cube) has edges of ([^.]+?) each\\.', 句)):
        return f'{m[1]} has edges of {m[2]}.'
    _點 = '(?:(?<=\\bat )|(?<=\\bfrom )|(?<=\\bto )|(?<=\\buntil )|(?<=\\btill )|(?<=\\bby )|(?<=\\bsince )|(?<=\\bbetween )|(?<=\\bis )|(?<=\\bwas )|(?=\\d{1,2}:))'
    if re.search(_點 + '\\b(?:0?[1-9]|1[0-2])(?::\\d{2})? in the (?:morning|afternoon|evening)\\b', 句):
        句 = re.sub(_點 + '\\b((?:0?[1-9]|1[0-2])(?::\\d{2})?) in the morning\\b', '\\1 a.m.', 句)
        句 = re.sub(_點 + '\\b((?:0?[1-9]|1[0-2])(?::\\d{2})?) in the (?:afternoon|evening)\\b', '\\1 p.m.', 句)
    if re.search('\\b(?:is|was|are|were) scheduled to (?:finish|end|start|begin|arrive|depart|leave|open|close) at \\d', 句):
        句 = re.sub('\\b(?:is|was|are|were) scheduled to (finish|end|start|begin|arrive|depart|leave|open|close)\\b', lambda m: m[1] + ('es' if m[1].endswith('sh') else 's'), 句)
    if (m := re.fullmatch('([A-Z][^,.]*? (?:lasts?|runs?|takes?|lasted|ran|took) \\S+ (?:seconds?|minutes?|hours?)) and ((?:ends?|finish(?:es|ed)?|starts?|begins?|ended|started|began) at \\d{1,2}(?::\\d{2})?(?:\\s*[ap]\\.?m\\.?)?)\\.', 句, re.I)):
        尾點 = '' if m[2].endswith('.') else '.'
        return f'{m[1]}. It {m[2]}{尾點}'
    if (m := re.fullmatch('(?:What (?:is|was)|Find|Give|Calculate) the time in (seconds?|minutes?|hours?)(?:, expressed as a decimal)?[?.]', 句, re.I)):
        return f'How many {m[1].lower()} did it take?'
    if (m := re.fullmatch('How many (seconds?|minutes?|hours?) elapse(?:s|d)? from (?:departure|the start) to the end of the (?:wait|stop|rest|trip|journey)\\?', 句, re.I)):
        return f'How many {m[1].lower()} does the whole trip take?'
    if (m := re.fullmatch('(?:What (?:is|was)|Find|Give|Calculate) (the total [a-z]+ing time) in ([a-z]+)[?.]', 句)):
        return f'How many {m[2]} is {m[1]}?'
    if (m := re.fullmatch('(?:What (?:is|was)|Find|Give|Calculate|Compute|Determine) the (?:accumulated|total|combined|overall|net) (?:travel|traveled|moving|driven|walked|flown|covered) distance in ([a-z]+)[?.]', 句)):
        return f'How many {m[1]} does it travel?'
    if (m := re.fullmatch('((?:The|A|An) [a-z]+) ([a-z]+ .+?) and ((?:remains?|stays?) (?:stationary|still|stopped|idle)) for (?:another )?(\\S+ (?:hours?|minutes?|seconds?))\\.', 句)):
        return f'{m[1]} {m[2]}. {m[1]} {m[3]} for {m[4]}.'
    if (m := re.fullmatch('How many total (minutes|hours|seconds) does it span\\?', 句)):
        return f'How many {m[1]} does it last in total?'
    if re.search('\\bhas (?:an?|the) \\d+-(?:minute|hour|second) ', 句) and re.search(', and (?:an?|the) \\d+-(?:minute|hour|second) ', 句):
        句 = re.sub('\\b(an?|the) (\\d+)-(minute|hour|second) (?:morning |afternoon |evening )?([a-z]+)\\b', '\\1 \\4 for \\2 \\3s', 句)
    if (m := re.fullmatch('(How many (?:minutes|hours|seconds) does) (?:the trip|it) take from start to finish\\?', 句)):
        return f'{m[1]} it take in total?'
    if re.search('\\b(?:stops?|pauses?|rests?|waits?) at \\S+ [a-z]+s? for \\S+ (?:minutes?|hours?|seconds?) each\\b', 句):
        句 = re.sub('\\b(?:stops?|pauses?|rests?|waits?) at (\\S+) [a-z]+s? for (\\S+ (?:minutes?|hours?|seconds?)) each\\b', 'takes \\1 breaks of \\2 each', 句)
        句 = re.sub(' while moving\\b', '', 句)
        句 = re.sub('^((?:The|A|An) (?:[a-z]+ )?[a-z]+) (takes \\S+ breaks of \\S+ (?:minutes?|hours?|seconds?) each) and (travels for \\S+ (?:minutes?|hours?|seconds?))\\.', '\\1 \\3 and \\2.', 句)
    if (m := re.fullmatch('(How (?:far apart|far|long|tall|high|wide|deep|heavy)) (.+ (?:after|for|in) \\w+ [a-z]+) in ([a-z]+)\\?', 句)) and __import__('單位換算').單位(m[3]):
        句 = f'{m[1]} in {m[3]} {m[2]}?'
    if (m := re.match('Assuming ([^,]+), ((?:what|how) [^?]+\\?)$', 句)):
        return f"{_大(補省的(m[1] + '.'))} {_大(m[2])}"
    if (m := re.match('(From|At|In|On) ((?:an?|the) (?:[a-z]+ ){0,2}[a-z]+) (?=\\w+ [a-z]+s [a-z]+)', 句)) and _數((後 := 句[m.end():].rstrip('.').split())[0]) and _動形(後[2]) and 句.endswith('.'):
        句 = f"{_大(' '.join(後))} {m[1].lower()} {m[2]}."
    if (m := re.fullmatch('There (are|were) (\\d+ [a-z ]+?) ((?:in|on|at) (?:an?|the) [a-z]+),? (?:along with|together with|and) (\\d+ [a-z ]+)\\.', 句)):
        if not {*m[4].split()} & {*_介}:
            句 = f'There {m[1]} {m[2]} and {m[4]} {m[3]}.'
    if (m := re.fullmatch('(\\d+) ([a-z]+(?: [a-z]+)?) (?:are|were) (?:[a-z]+ )?(in|on|at) (.+?), (\\d+) (more|fewer) than (?:in|on|at) (.+)\\.', 句)):
        return f'There are {m[1]} {m[2]} {m[3]} {m[4]}. {_大(m[4])} has {m[5]} {m[6]} {m[2]} than {m[7]}.'
    if (m := re.fullmatch('(.+?) (\\w+) by (\\S+(?: percent)?)( in [^,]+?)?,? and (?:then )?(?:by )?(?:another )?(\\S+(?: percent)?)( again)?( in .+)?\\.', 句)):
        if all((x.endswith(('%', ' percent')) for x in (m[3], m[5]))) and _動形(m[2]) in ('三', '過'):
            return f"{m[1]} {m[2]} by {m[3]}{m[4] or ''}. Then {m[1][0].lower()}{m[1][1:]} {m[2]} by {m[5]}{m[7] or ''}."
    句 = re.sub('\\b(every|each) ([a-z]+) except (?:for )?(\\d+)\\b', lambda n: f'all but {n[3]} {n[2]}s', 句)
    if (m := re.fullmatch('All (\\d+) ([a-z]+(?: [a-z]+ [a-z]+ [a-z]+)?) (were|are) ([a-z]+),? except (?:for )?(\\d+)(?: [a-z]+(?: .+)?)?\\.', 句)):
        return f'All but {m[5]} of the {m[1]} {m[2]} {m[3]} {m[4]}.'
    句 = re.sub('\\b(?:double|twice) the number of ([a-z]+)(?= plus\\b)', 'twice as many \\1', 句)
    句 = re.sub('^Exactly (?=\\w+ (?!of\\b|[a-z]+ of the\\b))', '', 句) if 句.endswith('.') else 句
    句 = _大(re.sub('\\b(are|is) currently (?=(?:on|in|at|away|absent|out)\\b)', '\\1 ', 句))
    if (m := re.match('(?:.+, )?[Oo]ne ([a-z]+) [a-z]+ .+? (?:and|while) (?:another|the other)(?= ([a-z]+) )', 句)) and _動形(m[2]) in ('三', '過') and (_動形(句[m.start(1):].split()[1]) in ('三', '過')):
        句 = f'{句[:m.end()]} {m[1]}{句[m.end():]}'
    if (m := re.search(' at (\\S+) ([a-z]+ (?:per|an?|each) [a-z]+)\\b', 句)):
        後 = re.sub(' at (\\S+?)(?=[,?]|[.](?!\\d)|$| and | from )', lambda n: f'{n[0]} {m[2]}' if _數(n[1]) else n[0], 句[m.end():])
        句 = 句[:m.end()] + 後
    句 = re.sub('\\bthe (largest|smallest|greatest|least|biggest) of (?:the|these|those) (?:[a-z]+ |\\d+ )?(?:[a-z]+ )??(number|integer)s\\b', 'the \\1 \\2', 句)
    if 句.endswith('?') and (not re.search('\\b(?:after|later|hours?|minutes?|seconds?|apart)\\b', 句)):
        句 = re.sub('\\b([Tt]he (?:actual |straight |straight-line |total )?(?:distance|gap)) between them\\b', '\\1', 句)
    句 = re.sub('\\b((?:he|she|it|they|[A-Z][a-z]+) [a-z]+ (\\w+)) (?:extra|additional) (?=[a-z]+s\\b(?! (?:on|in|left)\\b))', lambda n: f'{n[1]} more ' if _數(n[2]) else n[0], 句) if 句.startswith('On ') else 句
    句 = re.sub('\\b(the) same (?=\\d+ (?:[a-z]+ ){0,2}[a-z]+ (?:leave|leaves|left|depart|departs|departed|return|returns|returned|exit|exits|exited)\\b)', '\\1 ', 句)
    句 = re.sub('\\bapiece\\b', 'each', 句)
    句 = re.sub('\\beach own(s|ed)? (?=\\w+ [a-z]+s\\b)', lambda m: f"each {('had' if m[1] == 'ed' else 'has' if m[1] else 'have')} ", 句)
    句 = re.sub('\\b(keeps?|kept|saves?|saved) the remaining (?:ones|[a-z]+s)(?=[.,]|$)', '\\1 the rest', 句)
    return re.sub('\\b(doubles|triples|halves) with each (?=[a-z]+[.,?])', '\\1 each ', 句)

def 一群幾個人(句: str, 問: str='') -> str:
    import 文法部件
    from 基本.共用 import 表
    群 = '|'.join(表()['一群人的字'])

    def 補(m):
        後 = [w.strip('.,?') for w in 句[m.end():].split()[:2]] + ['', '']
        是動 = lambda w: w in (*_是, 'has', 'had') or _動形(w) in ('三', '過')
        if 句[m.end():m.end() + 1] == ',' and re.match('(?:In|Of) ', 句):
            return m[0]
        缺 = not 後[0] or 句[m.end()] in '.?,' or (是動(後[0]) and (not (後[0].endswith('s') and (是動(後[1]) or 後[1] == 'and' or 文法部件.主型(_一個(後[0])) in ('人', '動物'))))) or (句.endswith('?') and _動形(後[0]) == '原')
        return f'{m[0]} people' if 缺 and _數(m[2]) and (m[2] not in ('1', 'one')) else m[0]
    句 = re.sub(f'\\b((?:{群}) of) (\\w+)\\b', 補, 句)
    群們 = lambda 們: all((_數(x.split()[0]) and x.split()[0] not in ('1', 'one') and x.endswith(('s', 'en', 'ople')) for x in 們))
    m = re.fullmatch('((?:(?:On|In|At|After|Before|Then|Yesterday|Today|Last) ?[^,]*, )?)(\\w+ [a-z]+(?:, \\w+ [a-z]+)*),? and (\\w+ [a-z]+) (each )?([a-z]+) (.+?)( each)?\\.', 句)
    import 詞形
    from 基本.查 import 動作類
    if m and bool(m[4]) != bool(m[7]) and (動作類(詞形.動詞原形(m[5]) or m[5]) in ('拿到', '交出去', '用掉', '用錢換出去', '用錢換進來', '做出')) and (_動形(m[5]) in ('過', '原')) and any(map(_數, m[6].split())) and 群們([*m[2].split(', '), m[3]]):
        return ' '.join((f'{m[1]}{x} {m[5]} {m[6]} each.' for x in [*m[2].split(', '), m[3]]))
    m = re.fullmatch('(\\w+ [a-z]+) and (\\w+ [a-z]+) ([a-z]+) (\\w+) ([a-z]+(?: [a-z]+)?)( together| in all| altogether)?\\.', 句)
    if m and 群們(m.group(1, 2)) and _數(m[4]) and (m[4] not in ('1', 'one')) and (_動形(m[3]) == '過') and (m[3] not in ('shared', 'split', 'divided', 'had')) and ('each' not in m[5]):
        return f"There were {m[1]} and {m[2]}. They {m[3]} {m[4]} {m[5]}{m[6] or ''}."
    兩 = re.findall(f'\\b[Aa]n? (?:{群}) of (\\w+) [a-z]+ and a (?:{群}) of (\\w+) [a-z]+ (?!of\\b)', 句)
    if len(兩) == 1 and all(map(_數, 兩[0])):
        句 = _大(re.sub(f'\\b[Aa]n? (?:{群}) of (?=\\w+ [a-z]+)', '', 句))
    頭 = re.fullmatch(f'(An?|The) ((?:[a-z]+ )?(?P<群>{群})) of (\\w+) ([a-z]+) ([a-z]+) (.+)\\.', 句)
    if 頭 and _數(頭[4]) and (m := re.fullmatch('joined by (\\w+) (?:more |new |other )?([a-z]+)', 頭[7])) and (頭[6] in ('is', 'was')) and _數(m[1]):
        return f"{頭[1]} {頭[2]} has {頭[4]} {頭[5]}. {_大(m[1])} more {m[2]} join the {頭['群']}."
    if 頭 and _數(頭[4]) and (頭[6] in ('includes', 'included', 'has', 'had')) and (m := re.fullmatch('(\\w+) (?:[a-z]+ )?who ([^,]+)', 頭[7])) and _數(m[1]):
        return f'{頭[1]} {頭[2]} has {頭[4]} {頭[5]}. {_大(m[1])} of them {m[2]}.'
    if 頭 and _數(頭[4]) and (_動形(頭[6]) in ('三', '過')) and (_動類(頭[6]) != '平分') and (not 頭[7].endswith(' each')) and any(map(_數, 頭[7].split())) and re.search(f"\\bthe {頭['群']}\\b", 問) and (not re.search(f'\\b(?:each|every|per|one|member|person|people|{_一個(頭[5])}|{頭[5]}|of \\d+)\\b', 問)) and (not _同類人(頭[5], 頭[7])):
        return f'{頭[1]} {頭[2]} has {頭[4]} {頭[5]}. The {頭[2]} {頭[6]} {頭[7]}.'
    if 頭 and _數(頭[4]) and 頭[5].endswith('s') and (_動形(頭[6]) in ('三', '過')) and re.search(' in \\w+ [a-z]+$', 頭[7]) and (not re.search('\\b(?:each|every|per)\\b', 頭[7])) and any(map(_數, 頭[7].split())) and re.search(f'\\b(?:{_一個(頭[5])}|{頭[5]})\\b', 問):
        return f'{_大(頭[4])} {頭[5]} {詞形.動詞原形(頭[6]) or 頭[6]} {頭[7]}.'
    說東西 = lambda 中: 句.endswith(' each.') and (len(re.findall('\\d+(?:\\.\\d+)?', 中)) > 1 or bool(re.search('\\b(?:at|for) (?:\\$ ?)?\\d', 中)))
    if (m := re.fullmatch(f'(An?|The) ((?:[a-z]+ )?(?:{群})) of (\\w+) ([a-z]+) ([a-z]+) (.+) (?:each|(?:per|for each|for every) (?:person|member))\\.', 句)) and _數(m[3]) and (_動形(m[5]) in ('三', '過')) and any(map(_數, m[6].split())) and (not 說東西(m[6])):
        return f'{m[1]} {m[2]} has {m[3]} {m[4]}. Each {_一個(m[4])} {m[5]} {m[6]}.'
    if (m := re.fullmatch(f'Each ([a-z]+) (?:in|of|on) (an?|the) ((?:[a-z]+ )?(?:{群})) of (\\w+) ([a-z]+) (.+)', 句)) and _數(m[4]) and (_一個(m[5]) in (m[1], 'person')):
        return f'{_大(m[2])} {m[3]} has {m[4]} {(m[5] if _一個(m[5]) == m[1] else _多個(m[1]))}. Each {m[1]} {m[6]}'
    return 句
_幾成 = '(?:Half|Two thirds|Three quarters|(?:A|One|Two|Three|Four|Five) (?:half|quarters?|[a-z]+(?:th|rd)s?)|\\d+/\\d+|\\d+ percent)'

def 一句說兩件(句: str) -> str:
    if (m := re.fullmatch(f"(?:Exactly )?(?P<成>{_幾成}) of the (?P<幾>\\d+) (?P<物>[a-z]+) (?P<處>(?:in|on|at) (?:a|an|the|his|her|their|[A-Z][a-z]+'s)) (?P<餘>[a-z]+ [^.]+)\\.", 句)):
        字 = m['餘'].split()
        for k in (1, 2):
            if len(字) > k and (字[k] in ('are', 'were', 'have', 'had', 'do', 'did') or (_動形(字[k]) and k + 1 < len(字) and (字[k + 1] in _冠))):
                return f"There are {m['幾']} {m['物']} {m['處']} {' '.join(字[:k])}. {m['成']} of the {m['物']} {' '.join(字[k:])}."
    if (m := re.fullmatch('(?:Each|Every) (?P<器>[a-z]+) (?P<有>has|holds|contains|seats) (?P<幾>\\w+) (?P<物>[a-z]+) except (?:for )?(?:one|1),? (?:which|that) (?:(?:only )?(?:has|holds|contains|seats) (?:only )?(?P<一>\\w+)(?: (?P=物))?|is (?P<空>empty))\\.', 句)):
        if _數(m['幾']) and (m['空'] or _數(m['一'])):
            多, 有 = (_多個(m['器']), {'has': 'have'}.get(m['有'], m['有'][:-1]))
            一 = f"One {m['器']} is empty." if m['空'] else f"One {m['器']} {m['有']} {m['一']} {(_一個(m['物']) if m['一'] in ('1', 'one') else m['物'])}."
            return f"{一} Each of the other {多} {m['有']} {m['幾']} {m['物']}." if m['空'] else f"{一} The other {多} {有} {m['幾']} {m['物']} each."
    if (m := re.fullmatch("(?P<甲>[A-Z][a-z]+)'s (?P<幾>\\w+) (?P<物>[a-z]+) and (?P<乙>[A-Z][a-z]+)'s (?P<又>\\w+)(?: (?P=物))? are (?:all |both |together )?in (?:a|an|one|the same|the) (?P<器>[a-z]+)\\.", 句)):
        if _數(m['幾']) and _數(m['又']):
            return f"{m['甲']} puts {m['幾']} {m['物']} in the {m['器']}. {m['乙']} puts {m['又']} {m['物']} in the {m['器']}."
    return 句
_總量 = '(?:number|count)'
_在哪 = '(?: (?:in|on|at|of) [^,]+?)?'

def 說有幾個(句: str) -> str:
    if (m := re.fullmatch(f'The {_總量} of ([a-z]+(?:(?: |{_黏})[a-z]+)?) (in|on) (.+?) (exceeds|exceeded) the {_總量}(?: of \\1)? \\2 (.+?) by (\\w+)\\.', 句)):
        if _數(m[6]):
            有 = 'has' if m[4] == 'exceeds' else 'had'
            return f'{m[3]} {有} {m[6]} more {m[1]} than {m[5]}.'
    if (m := re.fullmatch(f'There (is|was) (?:an?|1|one) ([a-z]+(?:(?: |{_黏})[a-z]+)?) for (?:every|each) ([a-z]+) in a group of (\\w+)\\.', 句)):
        if _數(m[4]):
            動詞 = 'are' if m[1] == 'is' else 'were'
            有 = 'has' if m[1] == 'is' else 'had'
            return f'There {動詞} {m[4]} {_多個(m[3])} in a group. Each {m[3]} {有} 1 {m[2]}.'
    if (m := re.fullmatch(f"(\\w+) of (an?|[Tt]he) ([a-z]+)['’]s (\\w+) ([a-z]+(?:(?: |{_黏})[a-z]+)?) (are|were) ([a-z]+(?: away| out)?)\\.", 句)):
        if _數(m[1]) and _數(m[4]):
            有 = 'has' if m[6] == 'are' else 'had'
            return f'{_大(m[2])} {m[3]} {有} {m[4]} {m[5]}. {m[1]} {m[5]} {m[6]} {m[7]}.'
    if (m := re.fullmatch(f'The {_總量} of ([a-z]+(?: [a-z]+)??)((?: (?:in|on|at) .+?)?) exceed(?:s|ed) the {_總量} of ([a-z]+(?: [a-z]+)?) by (\\w+)\\.', 句)):
        if _數(m[4]):
            return f'There are {m[4]} more {m[1]} than {m[3]}{m[2]}.'
    塊 = [x for x in re.split(',? (?:and|while) (?=the (?:number|count) of )', 句.rstrip('.')) if x] if 句.endswith('.') else []
    們 = [re.fullmatch(f'[Tt]he {_總量} of ([a-z]+(?: [a-z]+)??)((?: (?:in|on|at) .+?)?) (is|was) (\\w+)', x) for x in 塊]
    if 們 and all((m and _數(m[4]) for m in 們)):
        處 = re.sub('\\b(?:an?) ', 'the ', 們[0][2])
        句 = ' '.join((f"There {('are' if m[3] == 'is' else 'were')} {m[4]} {m[1]}{m[2] or (處 if i else '')}." for i, m in enumerate(們)))
    句 = re.sub('\\b(has|had|have|with|holds|owns|owned) an? (?:collection|set|supply|total) of (\\w+)(?= [a-z]+)', lambda m: f'{m[1]} {m[2]}' if _數(m[2]) else m[0], 句)
    句 = re.sub("\\b([Nn]ow |[Tt]hen )?([A-Z][a-z]+)'s collection (?:totals|has|contains) (?=\\w+ [a-z]+)", '\\1\\2 has ', 句)
    句 = re.sub('\\bconsist(s|ed)? of (\\w+)(?= [a-z]+)', lambda m: f"{ {'s': 'has', 'ed': 'had'}.get(m[1], 'have')} {m[2]}" if _數(m[2]) else m[0], 句)
    句 = re.sub('\\b(\\w+) ([a-z]+s) (daily|weekly|monthly|hourly|a day|a week) and ([a-z]+) (\\w+) \\3(?=[.,])', lambda m: f'{m[1]} {m[2]} {m[3]} and {m[4]} {m[5]} {m[2]} {m[3]}' if _數(m[1]) and _數(m[5]) else m[0], 句)
    句 = re.sub('\\b(every|each) single (?=[a-z]+)', '\\1 ', 句)
    句 = re.sub('\\b(\\w+ [a-z]+) in addition to (?=(\\w+) [a-z]+)', lambda m: f'{m[1]} and ' if _數(m[2]) and _數(m[1].split()[0]) else m[0], 句)
    if (m := re.fullmatch('(.+ (\\w+) (?:[a-z]+ )?([a-z]+)), each ([a-z]+ing) ([^,]+)\\.', 句)) and _數(m[2]) and (m[2] not in ('1', 'one')) and any(map(_數, m[5].split())):
        import 詞形
        if (原 := 詞形.動詞原形(m[4])) and (三 := (詞形.動詞變化(原) or {}).get('三')):
            return f'{m[1]}. Each {_一個(m[3])} {三} {m[5]}.'
    if (m := re.fullmatch('(.+ (\\w+) (?:[a-z]+ )?([a-z]+)) (?:that|which) each ([a-z]+) ([^,]+)\\.', 句)) and _數(m[2]) and (m[2] not in ('1', 'one')) and any(map(_數, m[5].split())):
        import 詞形
        if (原 := (詞形.動詞原形(m[4]) or m[4])) and (三 := (詞形.動詞變化(原) or {}).get('三')):
            return f'{m[1]}. Each {_一個(m[3])} {三} {m[5]}.'
    if (m := re.fullmatch('Across (\\w+) ([a-z]+), the (?:number|count) of ([a-z]+) (?:in|on|at) each ([a-z]+) is (\\w+)\\.', 句)) and _數(m[1]) and _數(m[5]) and (_幹(m[2]) == _幹(m[4])):
        return f'There are {m[1]} {m[2]}. Each {m[4]} has {m[5]} {m[3]}.'
    if (m := re.fullmatch('(.+ (?:lands|arrives|finishes|ends) at \\d{1,2}:\\d{2}(?: ?[AaPp]\\.?[Mm]\\.?)?) after (?:a|an|the) (?:[a-z]+ )?(?:flight|trip|ride|drive|journey|run|walk|voyage|time|duration)(?: time)? of ([^.]+)\\.', 句)) and any(map(_數, m[2].split())):
        return f'{m[1]}. It lasts {m[2]}.'
    if (m := re.fullmatch('A row of ([a-z]+) is numbered consecutively from (\\d+) to (\\d+)\\.', 句)) and int(m[3]) >= int(m[2]):
        return f'{_大(m[1])} are numbered from {m[2]} to {m[3]}, including both ends.'
    if (m := re.fullmatch('If every number in the set \\{([\\d., ]+)\\} is (increased|decreased) by ([\\d.]+), what is the new (?:mean|average)\\?', 句)):
        數們 = [x.strip() for x in m[1].split(',') if x.strip()]
        if len(數們) >= 2:
            列 = ', '.join(數們[:-1]) + f', and {數們[-1]}'
            return f'The numbers are {列}. Every number is {m[2]} by {m[3]}. What is the average?'
    if (m := re.fullmatch('A number is (multiplied|divided) by (\\w+) to (?:obtain|get|produce|yield|make|give|equal) (\\w+)\\.', 句)) and _數(m[2]) and _數(m[3]):
        return f'A number {m[1]} by {m[2]} is {m[3]}.'
    if (m := re.fullmatch('There (are|were) (\\w+) ([a-z]+), each of which (?:has|had|holds|contains) (\\w+) ([a-z]+), and (\\w+) (?:of which|[a-z]+)(?:, which is given away, is no longer there| (?:are|were|is|was) (?:given away|removed|taken away|lost))\\.', 句)) and _數(m[2]) and _數(m[4]) and _數(m[6]):
        return f'There {m[1]} {m[2]} {m[3]}. Each {_一個(m[3])} has {m[4]} {m[5]}. {m[6]} {m[3]} are given away.'
    if (m := re.fullmatch('((?:A|An|The) [a-z]+) ([a-z]+ing) (\\d+(?:\\.\\d+)?|\\w+) ([a-z]+) ([a-z]+ .+)\\.', 句)) and _數(m[3]) and ((__import__('事實_做量')._單位(m[4]) or [None])[0] == '時'):
        import 詞形
        if (原 := 詞形.動詞原形(m[2])) and (三 := (詞形.動詞變化(原) or {}).get('三')):
            return f'{m[1]} {m[5]}. It {三} {m[3]} {m[4]}.'
    if (m := re.fullmatch('((?:A|An|The) [a-z]+) ([^,]+), having ([a-z]+)(?: ([a-z]+ly))? for (\\d+(?:\\.\\d+)?|\\w+) ([a-z]+)\\.', 句)) and _數(m[5]) and ((__import__('事實_做量')._單位(m[6]) or [None])[0] == '時'):
        import 詞形
        if (原 := (詞形.動詞原形(m[3]) or m[3])) and (三 := (詞形.動詞變化(原) or {}).get('三')):
            return f"{m[1]} {m[2]}. It {三}{(' ' + m[4] if m[4] else '')} for {m[5]} {m[6]}."
    return 句

def 兩個裡比較的(句: str) -> str:
    m = re.fullmatch('The ([a-z]+er) of (?:the )?(?:two|2) ([a-z]+) ([a-z]+) (\\S+)( [a-z]+)?((?: [a-z]+)*?)(?:[;,]| and| while|, and|, while) (?:and |while )?the ([a-z]+er)(?: one)?(?: \\3)? (\\S+?)(?: [a-z]+)?((?: [a-z]+)*?)\\.', 句)
    if not m or not _數(m[4]) or (not _數(m[8])) or (not m[5]):
        return 句
    return f'The {m[1]} {_一個(m[2])} {m[3]} {m[4]}{m[5]}{m[6]}. The {m[7]} {_一個(m[2])} {m[3]} {m[8]}{m[5]}{m[6]}.'
_原本有幾個 = re.compile('(?:What (?:is|was)|Find|Determine|Calculate) the (?P<早>original |initial |starting )?number of (?P<物>[a-z]+(?: [a-z]+)??)(?P<早二> originally| initially)?(?P<處> (?:in|on|at) (?:the|his|her|their) [a-z]+(?: [a-z]+)?)?(?P<早三> originally| initially| at first| at the start| at the beginning)?[?.]')
_留在那裡 = re.compile("How many (?:more |of the )?(?P<物>[a-z]+(?: [a-z]+)?) did (?P<誰>(?:the )?[A-Za-z]+) leave(?: (?P<裡>(?:behind|home|on|at|in|there)(?: [a-z' ]+)?))?\\?")
_打算過 = re.compile('(?P<頭>How many [a-z]+(?: [a-z]+)? did (?:the )?[A-Za-z]+(?: [a-z]+)? plan to [a-z]+)(?: at first| originally| initially| in the beginning)\\?')
_那之前 = re.compile('(?P<頭>How many [a-z]+(?: [a-z]+)? (?:was|were) (?:in|on|at) (?:the|his|her|their) [a-z]+(?: [a-z]+)?) before (?:she|he|they|it) (?:started|began)\\?')
_堆裡 = re.compile('(?P<頭>How many [a-z]+(?: [a-z]+)? (?:was|were)) in the (?P<堆>[a-z]+)(?P<尾> (?:at|in) (?:first|the start|the beginning)| originally| initially)\\?')

def _問原本(問: str, 前們: list) -> str:
    from 基本.查 import 用處的字
    if (m := _原本有幾個.fullmatch(問)) and (m['早'] or m['早二'] or m['早三']):
        return f"How many {m['物']} were{m['處'] or ' there'} at first?"
    if (m := _留在那裡.fullmatch(問)):
        說過 = [前[x.end():].split() for 前 in 前們 for x in re.finditer('\\b(?:left|leaves?|leaving)\\b', 前)]
        if not any(map(_數, [w.strip(',.') for 字們 in 說過 for w in 字們])):
            if re.search('\\b(?:kept|keeps?)\\b', ' '.join(前們)):
                return f"How many {m['物']} did {m['誰']} give away?"
            if m['裡'] and m['裡'].split()[0] in ('at', 'behind', 'home'):
                return f"How many {m['物']} are left?"
    if (m := _打算過.fullmatch(問)):
        return m['頭'] + '?'
    if (m := _那之前.fullmatch(問)):
        return f"{m['頭']} at first?"
    if (m := _堆裡.fullmatch(問)) and m['堆'] in 用處的字('沒說幾個的一堆') and any((f"a {m['堆']} of " in x for x in 前們)):
        return f"{m['頭']} there at first?"
    return 問
_問合計 = re.compile('(?P<頭>What (?:is|was|will be)|Find|Determine|Calculate|Compute) the (?:(?:grand|overall|combined|total) (?:total|sum|number|count)|sum|total) of (?:all (?:of )?(?:the )?|the )?(?P<物>[a-z]+(?: [a-z]+)??)(?P<後>(?: (?:that|which) (?:were|was))? [a-z]+(?:ed|ught|old|aten|own|en))?(?P<尾> (?:in|on|at) the [a-z]+)?(?: altogether| in all| in total| combined)?[?.]')

def _問總數(問: str, 前們: list) -> str:
    import 接基本行
    import 螺旋語 as 語
    import 詞形
    from 文法部件 import 型別
    m = _問合計.fullmatch(問)
    if not m:
        return 問
    末 = m['物'].split()[-1]
    if 末 == 詞形.單(末) and 末 not in ('fish', 'sheep', 'deer', 'people', 'children') or {'錢', '時間', '度量', '單位'} & {*型別(詞形.單(末))} or 詞形.單(末) in ('age', 'number', 'length', 'width', 'height', 'weight', 'perimeter', 'area', 'volume', 'price', 'cost', 'digit', 'score', 'angle', 'side', 'distance', 'money'):
        return 問
    if m['後']:
        return f"How many {m['物']} were {m['後'].split()[-1]}{m['尾'] or ''} in all?"
    做的 = []
    for 句 in 前們:
        行 = 接基本行.基本行(句)
        if not any((d['值'] not in ('一',) and d['怎麼跟'] == '幾個' and str(d['值']).isdigit() for d in 語.取欄(行, '數'))):
            continue
        動 = 語.取欄(行, '動')
        類 = {d['號']: d['類'] for d in 語.取欄(行, '類')}
        主 = [r for r in 語.取欄(行, '角') if 動 and r['號'] == 動[0]['號'] and (r['角色'] == '主')]
        if len(動) != 1 or 類.get(動[0]['號']) != '做' or (not 主) or (動[0]['情形'] != '發生'):
            return f"How many {m['物']} are there{m['尾'] or ''} in all?"
        做的.append((re.sub('^(?:Altogether|In all|In total|Together), a', 'A', 句[:int(動[0]['位'])].strip()), 動[0]['原形']))
    if len({v for _, v in 做的}) == 1 and len({s for s, _ in 做的}) == 1 and (',' not in 做的[0][0]) and (not any(map(_數, 做的[0][0].split()))):
        誰 = re.sub('^(?:An?|The) ', 'the ', 做的[0][0])
        return f"How many {m['物']} did {誰} {做的[0][1]} in all?"
    return f"How many {m['物']} are there{m['尾'] or ''} in all?"
_少了幾個 = re.compile('(?:How many (?P<多>fewer|less|more) (?P<物>[a-z]+(?: [a-z]+)??)(?: (?:does|do|did) (?P<誰>(?:the )?[A-Za-z]+(?: [a-z]+)?) have| (?:are|were)(?: there)?| (?:remain|remained|are left|were left))|What is the difference in the number of (?P<物二>[a-z]+(?: [a-z]+)??))(?: left| remaining| remained)?(?: (?:in|on|at) the [a-z]+(?: [a-z]+)?)?(?P<現> now| today| left| at the end)?\\?')

def _問少了幾個(問: str, 前們: list) -> str:
    m = _少了幾個.fullmatch(問)
    if not m or (m['多'] == 'more' and m['現'] not in (' now', ' today')) or any((re.search('\\b(?:than|as many|times)\\b', x) for x in 前們)):
        return 問
    主 = {y[1].lower() for x in 前們 if (y := re.match('(?:[A-Z][^,]*, )?((?:[Tt]he |[Aa]n? |His |Her )?[A-Za-z]+(?: [a-z]+)?) (?:has|had|have) (?:only )?\\d', x))}
    if len({w.removeprefix('a ').removeprefix('the ') for w in 主 if w not in ('he', 'she', 'it', 'they', 'now he', 'now she')}) > 1:
        return 問
    if m['物二']:
        return f"How many {m['物二']} are left?" if ' left' in 問 or ' remain' in 問 else 問
    多, 物 = ('more' if m['多'] == 'more' else 'fewer', m['物'] or m['物二'])
    return f"How many {多} {物} does {m['誰']} have now than at first?" if m['誰'] else f'How many {多} {物} are there now than at first?'

def 問句放正(問: str, 前們: list) -> str:
    誰 = {'her': 'she', 'his': 'he', 'their': 'they', 'its': 'it'}
    做 = lambda w: 'do' if w.lower() in ('they', 'you', 'we') else 'does'
    if (m := (re.fullmatch('(?:In|On) all (?:of )?the ([a-z]+)(?: together| combined)?, how many ([a-z ]+?) (?:are|were) there\\?', 問) or re.fullmatch('(?P<b>)How many ([a-z ]+?) (?:are|were)(?: there)? (?:in|on) all (?:of )?the ([a-z]+)\\?', 問))):
        在, 什麼 = (m[3], m[2]) if m.re.groups == 3 else (m[1], m[2])
        if 前們 and all((re.search(f'\\b{re.escape(_一個(在))}', x) for x in 前們 if any(map(_數, x.rstrip('.').split())))):
            return f'How many {什麼} are there in all?'
    if (m := re.fullmatch('Left with how many ([a-z ]+?) (?:is|was) ([A-Z][a-z]+|the [a-z]+)\\?', 問)):
        return f'How many {m[1]} does {m[2]} have left?'
    if (m := re.fullmatch("What (?:is|was) ([Hh]er|[Hh]is|[Tt]heir|[Ii]ts|[A-Z][a-z]+'s|the [a-z]+'s|the) (?:total )?((?:(?!original|initial|starting)[a-z]+ )?(?!original|initial|starting)[a-z]+) count( now| at this point| at the end)?\\?", 問)):
        誰的 = 誰.get(m[1].lower()) or m[1].removesuffix("'s")
        尾 = ' now' if m[3] else ''
        return f'How many {_多個(m[2])} are there{尾}?' if 誰的 == 'the' else f'How many {_多個(m[2])} {做(誰的)} {誰的} have{尾}?'
    if (m := re.fullmatch('What (?:is|was) the (?:total )?(?:number|count) of ([a-z]+(?: (?!that\\b)[a-z]+)?)(?: that)? (she|he|they|it|[A-Z][a-z]+) (?:has|have|had)( .+)?\\?', 問)):
        return f"How many {m[1]} {做(m[2])} {m[2]} have{m[3] or ''}?"
    if (m := re.fullmatch("(?:What (?:is|was) the (?:total )?(?:number|count) of ([a-z]+(?: [a-z]+)?)|How many ([a-z]+(?: [a-z]+)?) are(?: there)?) in ([A-Z][a-z]+)'s collection( now| at this point)?\\?", 問)):
        return f"How many {m[1] or m[2]} does {m[3]} have{(' now' if m[4] else '')}?"
    if (m := re.fullmatch('What (?:is|was) the (?:(?:combined|total|overall) count|combined number) of ([a-z]+(?: [a-z]+)?)((?: (?:in|on|at) .+)?)\\?', 問)):
        return f'How many {m[1]} are there{m[2]} in all?'
    問 = re.sub('^What (is|was) the count of ', 'What \\1 the number of ', 問)
    問 = _問少了幾個(_問總數(_問原本(問, 前們), 前們), 前們)
    if (m := (re.fullmatch('(?:Not counting|Excluding|Not including|Apart from|Other than) (?:the )?([a-z]+), how many (?:pieces of )?([a-z]+) (.+)\\?', 問) or re.fullmatch('(?P<a>)How many (?:pieces of )?([a-z]+) ([^,]+),? (?:not counting|excluding|not including) (?:the )?([a-z]+)\\?', 問))):
        除, 什麼, 後 = (m[4], m[2], m[3]) if m.re.groups == 4 else (m[1], m[2], m[3])
        if __import__('做和休息').說停(除):
            return f'How many {什麼} {後}, excluding the {除}?'
        return f"How many {('fruits' if 什麼 == 'fruit' else 什麼)} other than {除} {後}?"
    if (m := re.fullmatch('(.+, )?[Cc]ount (?:every|each) ([a-z]+(?: [a-z]+)?)(?:, .+)?\\.', 問)):
        return f"{m[1] or ''}{('how' if m[1] else 'How')} many {_多個(m[2])} are there in all?"
    if (m := re.fullmatch('(.+, )?[Cc]ount both ([a-z]+ and [a-z]+)(?: together)?\\.', 問)):
        return f"{m[1] or ''}{('how' if m[1] else 'How')} many {m[2]} are there in all?"
    if (m := re.fullmatch('(If .+, )count the ([a-z]+)\\.', 問)):
        return f'{m[1]}how many {m[2]} are there?'
    問 = re.sub('^In how many (different )?orders can ', 'How many \\1orders can ', 問)
    問 = re.sub('^How much money remains\\?$', 'How much money is left?', 問)
    if (m := re.fullmatch('(How many (?:minutes|hours) (?:past|after) \\d{1,2}:\\d{2}(?: ?[AaPp]\\.?[Mm]\\.?)? did .+?) (?:take off|depart|leave|begin)\\?', 問)):
        return f'{m[1]} start?'
    if (m := re.fullmatch('How many ([a-z]+) are in the row\\?', 問)) and any(((x := re.fullmatch('A row of ([a-z]+) is numbered consecutively from (\\d+) to (\\d+)\\.', s)) and int(x[3]) >= int(x[2]) and (_幹(x[1]) == _幹(m[1])) for s in 前們)):
        return f'How many {m[1]} are there?'
    if re.fullmatch('What (?:is|was) (?:the |his |her |their )?(?:total )?(?:pay|earnings?)(?: in dollars)?\\?', 問) and 前們 and (not re.search('\\bunpaid\\b', ' '.join(前們)) or re.search('\\bpaid hours?\\b', ' '.join(前們))) and (主 := re.search('\\b([Tt]he [a-z]+|[A-Z][a-z]+) (?:earns?|earned|makes?|made)\\b', ' '.join(前們))):
        return f"How much does {(主[1].lower() if 主[1].lower().startswith('the ') else 主[1])} earn?"
    if re.fullmatch('What (?:is|was) (?:the |his |her |their )?(?:total )?(?:pay|earnings?)(?: in dollars)?\\?', 問) and 前們 and (not re.search('\\bunpaid\\b', ' '.join(前們)) or re.search('\\bpaid hours?\\b', ' '.join(前們))) and (主 := re.search('\\b[Aa]n? ([a-z]+) (?:earns?|earned|makes?|made)\\b', ' '.join(前們))):
        return f'How much does the {主[1]} earn?'
    if (m := re.fullmatch('If (\\w+ ([a-z]+)) (?:are|were) (?:completed|finished|done), how many ([a-z]+)(?: of ([a-z]+))? remain\\?', 問)):
        if not m[4] or _幹(m[4]) == _幹(m[2]):
            return f"{m[1]} are done. How many {m[3]}{(f' of {m[4]}' if m[4] else '')} remain?"
    問 = re.sub('^What (?:was|is) (?:the|that) (?:original |initial |starting )?number(?: before (?:multiplication|division|multiplying|dividing))?\\?$', 'What is the number?', 問)
    if (m := re.fullmatch('If (\\w+ [a-z]+) (?:are|were) (?:completed|finished|done), how many ([a-z]+(?: of [a-z]+)?) remain\\?', 問)):
        return f'{m[1]} are done. How many {m[2]} remain?'
    if (m := re.fullmatch('Of ([a-z]+ing [^,]+), what is the (probability|chance)\\?', 問)):
        return f'What is the {m[2]} of {m[1]}?'
    if (m := re.fullmatch('After how many ([a-z]+s) will (?:it|he|she|they|the [a-z]+) (?:hold|have|contain|own|reach) (\\w+ [a-z]+)( left| remaining)?\\?', 問)):
        return f"How many {m[1]} will it take to have {m[2]}{(' left' if m[3] else '')}?"
    if (m := re.fullmatch('How few ([a-z]+) can ((?:the )?[A-Za-z]+) use and still .+\\?', 問)):
        return f'What is the least number of {m[1]} {m[2]} needs?'
    if (m := re.fullmatch('(?:Express|Give|Find|What is) the total ([a-z]+) time in ([a-z]+)[.?]', 問)):
        if m[1] not in ('working', 'elapsed', 'travel', 'driving') and (not m[1].endswith('ing')):
            return f'How many {m[2]} do the {_多個(m[1])} last in all?'
    問 = re.sub('^(How many .+ (?:do|does|did) (?:he|she|they|it|[A-Z][a-z]+)) own (?=before|at first|originally|to start|in the beginning)', '\\1 have ', 問)
    from 基本.共用 import 表
    return re.sub(f"\\b(many|the|all) (?:{'|'.join(表()['一群人的字'])}) members\\b", '\\1 people', 問)

def 變了幾個(句: str) -> str:
    m = re.fullmatch('(There (?:are|were)|.+ (?:has|have)|.+ now (?:has|have)) (now )?(\\w+) (more|fewer) ([a-z]+(?: [a-z]+)??)( now)?( than (?:it did |there were )?(?:before|earlier))?\\.', 句)
    if not m or not _數(m[3]) or (not (m[2] or m[6] or m[7] or (' now ' in m[1]))):
        return 句
    if m[1].startswith('There '):
        return f"The number of {m[5]} went {('up' if m[4] == 'more' else 'down')} by {m[3]}."
    誰 = m[1].replace(' now ', ' ').rsplit(' ', 1)[0]
    return f"{誰} {('gets' if m[4] == 'more' else 'loses')} {m[3]}{(' more' if m[4] == 'more' else '')} {m[5]}."

def _整個拿來(動: str, 前句: str, 問: str) -> bool:
    import 詞形
    原 = 詞形.動詞原形(動) or 動
    return 原 in ('rent', 'hire', 'lease', 'charter') or (原 in ('buy', 'order', 'open') and bool(re.search(' (?:holds|carries|seats) ', 前句)) and (not re.search('\\b(?:left|remain|remains|in the|were|was)\\b', 問)))

def 每一個都這樣(前句: str, 後句: str) -> str:
    m = re.fullmatch('An? ([a-z]+(?: [a-z]+)?) ((?:holds|carries|seats) \\w+ [a-z]+\\.)', 前句)
    if not m or not (名 := re.escape(_多個(m[1]))) or re.search(f'\\b(?:the|these|those|his|her) {名}\\b', 後句):
        return 前句
    幾個 = re.findall(f'\\b(\\w+) (?:such )?{名}\\b', 後句)
    return f'Each {m[1]} {m[2]}' if any((_數(w) and w.lower() not in ('1', 'one') for w in 幾個)) else 前句

def 哪一種幾個(前句: str, 句: str, 問: str='') -> str:
    甲 = re.fullmatch('(?:Each|Every|An?|One) ([a-z]+(?: [a-z]+)?) (?:has|holds|contains|carries|seats) (\\w+) [a-z]+(?: [a-z]+)*\\.', 前句)
    乙 = re.fullmatch('(There are|[A-Z][a-z]*(?: [a-z]+){1,3}) (\\w+) of (?:them|these|those)( (?:in|on|at|for) .+)?\\.', 句)
    動 = 乙[1].split()[-1] if 乙 else ''
    if 動 and 動 not in ('are', 'fills', 'filled') and (動 not in ('has', 'have', 'had', 'owns', 'holds') or (甲 and (not 前句.startswith(('Each ', 'Every '))) and (not re.search('\\bof (?:these|those)\\b', 句)))) and (not (甲 and _整個拿來(動, 前句, 問))):
        return 句
    if not 甲 or not 乙 or (not _數(甲[2])) or (not _數(乙[2])) or (甲[2] == 乙[2]):
        return 句
    return f"{乙[1]} {乙[2]} such {_多個(甲[1])}{乙[3] or ''}."

def _多個(名: str) -> str:
    import 詞形通用
    前, 隔, 頭 = re.fullmatch(f'(?:(.*)( |{_黏}))?([^ ]+?)', 名).groups('')
    return f"{前}{隔}{詞形通用.生(頭, 'n', '多')}"

def _動類(w: str) -> str:
    return '平分' if w.lower() in ('shares', 'shared', 'splits', 'split', 'divides', 'divided') else ''

def _同類人(名: str, 後: str) -> bool:
    import 文法部件
    字 = 後.split()
    return any((w in (名, 'who', 'whom', 'them') or (i and _數(字[i - 1]) and ('人' in 文法部件.型別(w))) for i, w in enumerate(字)))

def _一個(名: str) -> str:
    return {'people': 'person', 'children': 'child', 'men': 'man', 'women': 'woman'}.get(名) or _幹(名)
一個, 多個, 動形 = (_一個, _多個, _動形)
_括號 = re.compile('(?<!-)\\b([a-z]+s) \\((\\$?\\d[\\d,.]*)((?: [a-z]+){0,2}?)( each)?\\)')

def 括號裡的(句: str) -> str:
    說 = []

    def 換(m):
        名, 幾, 什麼 = (_幹(m[1]), m[2], m[3].strip())
        if 名 == m[1] or (not 什麼 and (not 幾.startswith('$'))) or (什麼 and _幹(什麼.split()[-1]) == 什麼.split()[-1] and (幾 not in ('1', 'one')) and ('cent' not in 什麼)):
            return m[0]
        說.append(f'Each {名} is worth {幾} {什麼}'.strip() + '.' if 幾.startswith('$') or 'cent' in 什麼 else f'Each {名} has {幾} {什麼}.')
        return m[1]
    新 = _括號.sub(換, 句)
    if not 說:
        return 句
    return f"{' '.join(說)} {新}" if 新.endswith('?') else f"{新} {' '.join(說)}"

def 補介詞(句: str) -> str:
    from 基本.共用 import 表
    from 基本.查 import 動作類
    們 = [*re.finditer(f"(?i)\\b(?:{'|'.join(表()['一個字的地方'])}|inside|outside)\\b", 句)]
    if not 們:
        return 句
    import 詞形
    類 = lambda w: 動作類(詞形.動詞原形(w) or w) if _動形(w) else ''
    字們, 介 = (句[:們[-1].start()].split(), 'in')
    if (字們 or [''])[-1] not in _是 and any((類(w) in ('移動', '放', '拿到', '交出去') and (not (i and (字們[i - 1].lower() in (*_冠, 'many', 'more') or _數(字們[i - 1])))) for i, w in enumerate(字們))):
        介 = 'to'
    for m in 們[::-1]:
        前, 後 = ((句[:m.start()].split() or [''])[-1].lower(), re.match(' ([\\w$]+)', 句[m.end():]))
        if 前 in (*_冠, *_介) or (後 and (not (後[1] in (*_是, 'and', 'or', 'than', 'there', 'in', 'all', 'altogether', 'together', 'now', 'today') or _動形(後[1]) in ('三', '過')))):
            continue
        if m[0].lower() in ('inside', 'outside') and (not (介 == 'in' and _動形(前) in ('原', '三') and (類(前) == '做'))):
            continue
        句 = f"{句[:m.start()]}{(介 if m.start() else 'In')} the {m[0].lower()}{句[m.end():]}"
    return 句

def _黏起來(題: str) -> str:
    import 接基本行
    import 數詞
    import 螺旋語 as 語
    import 題文正規
    from 常識.集合 import 說樣子
    from 詞網帳 import wn
    對們 = {}
    for 句 in 題文正規.切句(題):
        行 = 接基本行.基本行(句)
        詞 = {d['號']: d for d in 語.取欄(行, '詞')}
        for m in 語.取欄(行, '修'):
            d, w = (詞.get(m['號']), m['修'].lower())
            if d and m['位'] and (int(m['位']) + len(w) + 1 == int(d['位'])) and w.isalpha() and d['原字'].isalpha() and d['原字'].islower() and (d['型別'] not in ('錢', '時間', '度量', '單位')) and (not 說樣子(w)) and (w not in 數詞.第幾) and (w not in ('last', 'next', 'other', 'half', 'total')) and (len(wn.synsets(w, 'n')) > len(wn.synsets(w, 'a'))) and (not _動形(w) == '過'):
                對們[w, _幹(d['原字'])] = {d['原字'], *對們.get((w, _幹(d['原字'])), ())}
    for (w, 幹), 形們 in 對們.items():
        頭們 = {*形們, 幹, _多個(幹)}
        if not re.search(f'\\b(?:\\d+|many|more|fewer|some) (?:[a-z]+ )?{w} {_多個(幹)}\\b', 題) or re.search(f"(?<!\\bmany )\\b(?:{w}|{_多個(w)})\\b(?! (?:{'|'.join(頭們)})\\b)", 題):
            continue
        題 = re.sub(f"\\b({w}) ({'|'.join(sorted(頭們, key=len, reverse=True))})\\b", f'\\1{_黏}\\2', 題)
    return 題

def 每天放後面(句: str) -> str:
    from 文法部件 import 型別
    句 = re.sub('\\b(off|away|back) (he|she|they|it|[A-Z][a-z]+) ([a-z]+) (\\d+ [a-z]+)(?=[.,])', lambda m: f'{m[2]} {m[3]} {m[4]} {m[1]}' if _動形(m[3]) else m[0], 句)
    m = re.fullmatch('(Each|Every) ([a-z]+), ((?:[A-Z][a-z]+|the [a-z]+|an? [a-z]+|he|she|they|it) ([a-z]+) \\d+ [a-z]+(?: [a-z]+)?)\\.', 句)
    if m and '時間' in 型別(m[2]) and (_動形(m[4]) in ('三', '過', '原')):
        return f'{_大(m[3])} {m[1].lower()} {m[2]}.'
    return 句

def _補一輪(題: str) -> str:
    import 題文正規
    from . import 前面說過的, 那種東西
    原 = 題文正規.切句(題)
    題 = ' '.join((s if s.endswith('?') else 每天放後面(放正(s)) for s in 原))
    句們 = 前面說過的.補回來(題文正規.切句(那種東西.換成名字(題)))
    分著說 = bool(re.search('\\bthe (?:first|second|third|fourth|last|top|bottom) [a-z]+\\b', 題))
    句們 = [y for x in [*句們[:-1], *(問句放正(x, 句們[:-1]) for x in 句們[-1:])] for y in 題文正規.切句(一句說兩件(兩個裡比較的(x if 分著說 and ', each ' in x else 說有幾個(x))))]
    句們 = [哪一種幾個(前, s, 句們[-1]) for 前, s in zip(['', *句們], map(變了幾個, 句們))]
    句們 = [每一個都這樣(s, 後) for s, 後 in zip(句們, [*句們[1:], ''])]
    新 = [補省的(括號裡的(x)) if 括號裡的(x) == x else ' '.join((補省的(y) for y in 題文正規.切句(括號裡的(x)))) for x in (一群幾個人(s, 句們[-1]) for s in 句們)]
    if ' apart' in 題 and re.search('distance between them\\?$', 句們[-1]):
        新[-1] = 句們[-1]
    if 新 == 原:
        return 題
    return 那種東西.換成名字(' '.join(新))

def 少說一個字(題: str) -> str:
    import 接基本行
    if 接基本行.中文題(題):
        return 題
    黏的 = _黏起來(題)
    from 常識.集合 import 說樣子
    對們 = {(w, _一個(頭)) for w, 頭 in re.findall(f'\\b([a-z]+){_黏}([a-z]+)\\b', 黏的)}
    對們 = {(w, 頭) for w, 頭 in 對們 if sum((h == 頭 for _, h in 對們)) == 1 and all((說樣子(x) or x in ('other', 'new', 'more') for x in re.findall('\\b([a-z]+) ones\\b', 題)))}
    for w, 頭 in 對們:
        if not re.search(f'(?<!{_黏})\\b(?:{_一個(頭)}|{_多個(_一個(頭))})\\b', 黏的) and re.search(f'\\bhow many (?:more |fewer )?(?:[a-z]+ )?{w}{_黏}', 黏的, re.I):
            黏的 = re.sub(f'\\b{w}{_黏}(?={_一個(頭)}\\b|{_多個(_一個(頭))}\\b)', '', 黏的)
    return 黏的.replace(_黏, ' ')

def 先補好(題: str) -> str:
    import 接基本行
    import 英文拆接
    import 題文正規
    if 接基本行.中文題(題):
        return 題
    import 文法還原
    from . import 只說一次, 問句帶一段, 被動變主動
    題 = 少說一個字(只說一次.拿開(文法還原.直接問(問句帶一段.帶的那段拆開(被動變主動.還原(題)))))
    黏的 = _黏起來(英文拆接.大數字(題, 起=2))
    if (拆 := 文法還原.條件搬前面(黏的)) != 黏的 and ((新 := _補一輪(拆)) != 拆 or not re.search('\\bIf [^.?]*\\?$', 黏的)):
        return 新.replace(_黏, ' ')
    新 = _補一輪(黏的)
    新 = re.sub('(?<=\\b[ap]\\.m\\. )([A-Z][a-z]*)\\b', lambda m: m[1].lower() if f'.m. {m[1].lower()} ' in 黏的 else m[1], 新)
    if 新 == 黏的:
        return 題
    原句, 轉句 = (題文正規.切句(題), 題文正規.切句(黏的))
    回 = {轉: 原 for 轉, 原 in zip(轉句, 原句) if 原 is 原句[-1] or (re.search('\\b[Tt]wo\\b', 原) and 英文拆接.大數字(原, 起=3) == 原)} if len(原句) == len(轉句) else {}
    return 少說一個字(' '.join((回.get(s, s) for s in 題文正規.切句(新))).replace(_黏, ' '))

def 放正(句: str) -> str:
    if (拿 := 括號裡的(句)) != 句:
        return 拿
    句 = 補介詞(補省的(句))
    if re.match('Each (?:[a-z]+|of (?:the |his |her )?\\S+ [a-z]+) [a-z]+ ', 句):
        句 = re.sub('\\b(?:its|his|her|their) own (?=([a-z]+))', lambda m: '1 ' if _幹(m[1]) == m[1] else m[0], 句)
    尾 = 句[-1:] if 句[-1:] in '.?' else ''
    身 = 句[:-1] if 尾 else 句
    if 尾 == '?':
        if (m := re.fullmatch('What (area|length|width|height) of (the [a-z]+(?: [a-z]+)*?) is (?:visible|exposed|showing|shown)( in .+)?', 身)):
            return f"What is the {m[1]} of {m[2]}{m[3] or ''}?"
        if (m := re.fullmatch('Than ([^,]+), how many more ([a-z]+(?: [a-z]+)*?) (are|were) (there|left)', 身)):
            return f'How many more {m[2]} than {m[1]} {m[3]} {m[4]}?'
        if (m := re.fullmatch('([A-Z][a-z]+(?: [a-z]+)*), how many ((?:do|does|did) .+)', 身)):
            return f'How many {m[1][0].lower()}{m[1][1:]} {m[2]}?' if m[1].split()[-1].endswith('s') else 句
        if (m := re.fullmatch('([Bb]oth [a-z]+s), (how many [a-z]+ [a-z]+)', 身)):
            return f'{_大(m[2])} {m[1].lower()}?'
        if (換 := _一段(身.split())) and 換[0] == 'how':
            return _大(' '.join(換)) + '?'
        return 句
    if (m := re.fullmatch('([A-Za-z0-9]+) (identical|equal|congruent|matching) (\\d+(?:\\.\\d+)? [a-z]+ by \\d+(?:\\.\\d+)? [a-z]+) ([a-z]+s)(?: (?:form|make|build|create|cover) [a-z]+ [a-z]+)?', 身)):
        return f'{m[1]} {m[2]} {m[4]} each measure {m[3]}{尾}'
    if (子 := _子句(身)) != 身:
        return 子 + 尾
    if (m := re.fullmatch('([A-Z][a-z]+(?: [a-z]+)*), (\\d+ of (?:them|the [a-z]+)) (are|were)', 身)):
        return f'{m[2]} {m[3]} {m[1].lower()}.'
    if (m := re.fullmatch('(.+ as many [a-z]+ as) ([A-Z][a-z]+) (has|had) ([A-Z][a-z]+)', 身)):
        return f'{m[4]} {m[3]} {m[1][0].lower()}{m[1][1:]} {m[2]}.'
    出, 動了 = ([], False)
    for 段 in re.split('(, and |; |, but | and (?=(?:playing|\\d+ [a-z]+ (?:has|have) [A-Z]|filled to|long by|long \\d|at \\d)))', 身):
        if 段 in (', and ', '; ', ', but ', ' and '):
            出.append(段)
            continue
        先, 主 = ('', 段)
        if (m := re.fullmatch('((?:[A-Z][a-z]+|for|in|at|of|then)[^,]*), ([^,]+)', 段)):
            先, 主 = (m[1], m[2])
        換 = _一段(主.split())
        if (m := re.fullmatch('[Oo]f ((?:her|his|their|its|the) \\S+ ([a-z]+(?: [a-z]+)?))', 先)) and _數(m[1].split()[1]) and (詞 := 主.split()) and (詞[0] not in ('every', 'each')) and (0 < (k := _誰塊(詞, 0)) < len(詞) - 1) and (_動形(詞[k]) in ('原', '三', '過')) and _數(詞[k + 1]):
            後 = ' '.join(詞[k + 2:])
            後 = 後.removeprefix('of them').removeprefix(m[2]).strip()
            換, 先 = ([*詞[:k + 2], 'of', *m[1].split(), *後.split()], '')
        if not 換 and (m := re.fullmatch('([Aa]t) (\\$?\\d[\\d.]*(?: dollars| cents)?) (cost|costs) ([a-z]+(?: [a-z]+)?)', 主)):
            換 = [*m[4].split(), m[3], *m[2].split()]
        if 換:
            動了 = True
            錢 = 先 and re.match('(?i)for \\$?\\d[\\d.]*(?: dollars| cents)?(?: each)?$', 先)
            主 = ' '.join(換) + (f" {_小頭(先.split())[0]} {' '.join(先.split()[1:])}" if 錢 else '')
            段 = 主 if 錢 or not 先 else f'{先}, {主}'
        出.append(段)
    return _大(''.join(出)) + 尾 if 動了 else 句
