# -*- coding: utf-8 -*-
import functools
import re
import 數詞
from functools import lru_cache
import 詞形
from 基本.查 import 字式, 字的用處, 用處的字
from 基本.共用 import 表 as 在的字
from 讀者寫行 import 字表
_數 = '\\$?\\d+(?:,\\d{3})*(?:\\.\\d+)?'
_字塊 = '(?:\\d{1,3}(?:,\\d{3})+|[^\\s,;])+|[,;]'
_字 = 'one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|x'
_介 = {'on', 'in', 'at', 'during', 'by', 'after', 'before', 'afterward', 'afterwards', 'to', 'from', 'for', 'with', 'into', 'onto', 'under', 'inside', 'yesterday', 'today', 'tonight', 'last', 'this', 'next', 'every', 'each', 'per'} | frozenset(在的字()['在的介詞']) - {'past', 'through', 'across'}
_時地 = {'on', 'in', 'at', 'during', 'yesterday', 'today', 'last', 'after', 'before', 'to', 'from'}
_限 = {'the', 'a', 'an', 'his', 'her', 'their', 'its', 'my', 'our', 'another'}
_代 = {'he', 'she', 'they', 'it', 'we', 'i'}
_助 = {'is', 'are', 'was', 'were', 'has', 'have', 'had', 'will', 'can', 'does', 'did', 'do', 'must', 'should'}
_後補 = {'away', 'back', 'home', 'off', 'out', 'up', 'on', 'in', 'down', 'all', 'some', 'half', 'it', 'them', 'more', 'one-half', 'part'}
_不是物 = {'more', 'fewer', 'less', 'times', 'percent', 'of', 'and', 'or', 'but', 'than', 'as', 'years', 'year', "o'clock", 'am', 'pm'}
_非主 = {'whenever', 'wherever', 'as', 'after', 'before', 'if', 'when', 'while', 'because', 'since', 'until', 'although', 'though', 'once', 'for', 'in', 'on', 'at', 'from', 'over', 'of', 'during', 'by', 'with', 'find', 'how', 'what', 'each', 'every', 'then', 'later', 'next', 'to', 'as', 'both', 'all', 'some'}

def 是動詞尾巴(字: str) -> bool:
    return 字 in _後補 and 字 in ('away', 'back', 'out', 'up', 'off', 'down')
_量形 = {'long', 'tall', 'wide', 'deep', 'high', 'old', 'heavy', 'apart', 'away'}
_接 = re.compile('(?P<接>, and then |, and later |,? and then |,? and later |, and |, but |, then | and | but |, while | while |; |, )')

def _詞(s):
    return re.findall(_字塊, s)

@lru_cache(maxsize=4096)
def _動(w: str):
    if w in _助:
        return (w, '助')
    r = 詞形.查動詞(w) if re.fullmatch('[a-z]+', w) else None
    return (r['原形'], r['形']) if r else None

def 動詞形(w: str):
    return _動(w)

def _是數(w):
    return bool(re.fullmatch(_數 + f'|(?i:{_字})', w))

def _幾分之幾(字: list) -> bool:
    from 讀者寫行 import 數們
    們 = 數們(' '.join(字))
    return len(們) == 1 and 們[0].字 == ' '.join(字) and ('/' in str(們[0].值) or '%' in 們[0].字)

def _一份到哪(字: list, i: int) -> int:
    if 'of' not in 字[i + 1:i + 3]:
        return 0
    的 = 字.index('of', i + 1)
    if not _幾分之幾(字[i:的]) or 的 + 1 >= len(字):
        return 0
    尾 = 的 + 1
    while 尾 < len(字) and 字[尾] not in _介:
        尾 += 1
    return 尾 if 尾 - 的 <= 5 else 0

def _量到哪(字: list, i: int) -> int:
    return _一份到哪(字, i) or (_數後(字, i)[1] if _是數(字[i]) else 0)

def _主長(字: list) -> int:
    if not 字:
        return 0
    from 基本.查 import 用處的字
    if 字[0] in 用處的字('每一個') and len(字) > 2:
        return next((k for k in (2, 3) if k < len(字) and 字[k] not in _介 and ((_動(字[k]) or ('', ''))[1] in ('三', '過', '助'))), 0)

    def 動在(i):
        while i < len(字) and 字[i] in ('then', 'also', 'now', 'later', 'still', 'each', 'both', 'only', 'just', 'first'):
            i += 1
        return i < len(字) and _動(字[i]) is not None and (_動(字[i])[1] not in ('進', '分')) and (字[i] not in _介 | _量形)
    if 字[0].lower() in _代 or 字[0] == 'there':
        return 1 if 動在(1) else 0
    if re.match('[A-Z]', 字[0]) and 字[0].lower() not in _限 | _非主 and (not _是數(字[0])):
        n = 1
        while n < len(字) and re.match('[A-Z]', 字[n]):
            n += 1
        if 字[n - 1].endswith("'s"):
            return next((k for k in (n + 1, n + 2) if 動在(k)), 0)
        if n + 1 < len(字) and 字[n] == 'and' and re.match('[A-Z]', 字[n + 1]):
            n += 2
        if n + 1 < len(字) and 字[n + 1] in ('is', 'are', 'was', 'were') and ((_動(字[n]) or ('', ''))[1] == '原'):
            n += 1
        return n if 動在(n) else 0
    if 'of' in 字[1:3] and (份 := _幾分之幾(字[:字.index('of')])) and (len(字) > 字.index('of') + 1) and (字[字.index('of') + 1].lower() in _限):
        頭 = 字.index('of') + 2
        return next((k for k in range(頭 + 1, 頭 + 4) if k < len(字) and (not any((w in _介 or w in ('and', 'of', ',') for w in 字[頭:k]))) and 動在(k) and ((_動(字[k]) or ('', ''))[1] in ('助', '過') or ((_動(字[k]) or ('', ''))[1] == '三' and 字[k + 1:k + 2] in (['out'], ['away'], ['off'], ['onto'])))), 0)
    if 字[0].lower() in _限 or _是數(字[0]):
        import 單位換算
        if len(字) > 2 and _是數(字[0]) and (單 := 單位換算.單位(字[1])) and 單.dim.startswith('長度') and (字[2] in ('back', 'home')):
            return 0
        if len(字) > 6 and 字[1] in __import__('數詞').第幾 and (字[3] == 'of') and (字[4].lower() in _限) and 動在(6):
            return 6
        if _是數(字[0]) and 字[2:3] == ['of'] and ((k := _數後(字, 0)[1]) < len(字)) and (字[k] in ('is', 'are', 'was', 'were')) and (k > 3):
            return k
        的 = len(字) > 3 and 字[1].endswith("'s")
        for k in range(2, 6 if 的 else 5):
            if 的 and k <= len(字) and (字[k - 1].endswith("'s") or 字[k - 1] in __import__('數詞').第幾):
                continue
            if k <= len(字) and any((w in _介 or w in ('and', 'of', 'that', 'which', 'who') for w in 字[1:k])):
                return 0
            動 = _動(字[k]) if k < len(字) else None
            單數 = 字[0].lower() in ('a', 'an', 'another', '1', 'one')
            過了 = 動 and 動[1] == '原' and (詞形.動詞變化(動[0]).get('過') == 字[k]) and (k + 1 < len(字)) and (_是數(字[k + 1]) or 字[k + 1] in _限 or 字[k + 1] in ('out', 'up', 'down', 'aside', 'away'))
            if 動 and (單數 and 動[1] == '原' and (not 過了) or (_是數(字[0]) and (not 單數) and (動[1] == '三')) or _是數(字[k - 1]) or (動[1] == '三' and k + 1 == len(字) and (not 單數))):
                continue
            if 動 and 動[1] == '原' and (k + 1 < len(字)) and (字[k + 1] not in _介) and ((_動(字[k + 1]) or ('', ''))[1] in ('三', '助', '過')):
                continue
            if 動在(k) and (not _是數(字[0]) or 字[k - 1].endswith('s') or 詞形.幹(字[k - 1]) != 字[k - 1] or (字[0] in ('1', 'one', 'One'))):
                return k
    if len(字) > 2 and 字[1] in ('have', 'are', 'were') and re.fullmatch('[a-z]+s|people|children|men|women', 字[0]) and (字[0] not in _非主 | _介):
        return 1
    return 0

def _句頭(s: str):
    m = re.match('(?:(?:At|In|On|By|During|For|Inside|Within|Behind|Beside|Near) (?:the |that|his |her )?[^,\\d]{0,30}?, |(?:At|In|On) the (?:next|first|second|third|last) [a-z]+ (?=\\d)|(?:Last|This|Next) (?P<時>[a-z]+), |(?:Then|Later|Next|Yesterday|Today|Finally|First),? (?=[A-Z\\dhst]|it\\b))', s)
    if m and m['時'] and (not __import__('詞網帳').wn.synsets(m['時'], 'v')):
        return 0
    if not m and (前 := _那時候以前.match(s)) and (not any((_是數(w) or w.endswith('ing') for w in 前['時'].split()))) and (not any((w in _講了多少 or __import__('基本.查', fromlist=['字的用處']).字的用處(w) & {'每一個', '全部', '其餘', '又一份'} for w in 前['時'].split()))):
        return 前.end()
    return m.end() if m else 0
_那時候以前 = re.compile('(?:Before|After) (?P<時>(?:[a-z]+ ){0,3}[a-z]+), (?=[A-Za-z])')
_講了多少 = {'half', 'some', 'most', 'many', 'several', 'few', 'both', 'none', 'any', 'it', 'them', 'that', 'this'}
_比開頭 = re.compile(f'(?:(?:exactly |only )?(?:half|twice|thrice|double|(?:{_數}|(?i:{_字})) times) as (?:many|much)|(?:{_數}|(?i:{_字})) (?:more|fewer|less)) (?!(?:as|than)\\b)(?=[a-z])')

def _比的一件(左: list, 右: str):
    m = _比開頭.match(右)
    if not m or not (any((_是數(w) for w in 左)) or _比開頭.match(' '.join(左))):
        return False
    if {'each', 'every', 'per'} & {w.lower() for w in 左}:
        return False
    這件 = re.split(', | and ', 右[m.end():])[0]
    if re.search('\\b(?:as|than)\\b', 這件):
        return True
    return ' as ' in m[0] and sum((_是數(w) for w in 左)) == 1 and (not {',', 'and', 'couple', 'some', 'few', 'several'} & {*左}) and (re.fullmatch('[a-z]+(?:[ -][a-z]+){0,2}(?: (?:in|on|at) (?:the|his|her|its|their|a) [a-z]+)?', 這件) is not None)

def _比那個數(右: str) -> bool:
    from 概念.比較 import 字表 as 比的字
    倍 = '|'.join([*數詞.倍數詞, f'(?:{_字}|\\d+) times'])
    差 = '|'.join([*比的字()['多'], *比的字()['少']])
    那 = '|'.join(('in', 'on', 'at', 'to', 'for', 'from', 'into', 'onto', 'by', 'near'))
    return bool(re.match(f"(?:{_數} (?:{差}) (?:{'|'.join(比的字()['標準'])})|{倍}) (?:that|this)(?: many| much)? (?:{那}) ", 右)) and (not re.match(f'(?:{倍}) (?:that|this)(?: many| much)? to ', 右))

def _比另一次(右: str) -> tuple:
    from 概念.比較 import 字表 as 比的字
    字 = _詞(右)
    幾倍 = 字[0].lower() in 數詞.倍數詞 or 字[1:2] == ['times']
    if not (幾倍 or _是數(字[0])):
        return ()
    if not 幾倍 and (少 := next((k for k in range(1, min(5, len(字))) if 字[k] in 比的字()['少']), 0)) and (少 > 1 or 字[0].startswith('$')):
        return (少 + 1, 1) if not {*字[1:少]} & _介 and _說哪一次(字[少 + 1:]) else ()
    起 = (2 if 字[1:2] == ['times'] else 1) + (2 if 幾倍 else 1)
    if not (字[起 - 2:起 - 1] == ['as'] if 幾倍 else 字[起 - 1:起] and 字[起 - 1] in 比的字()['少']):
        return ()
    迄 = next((k for k in range(起, len(字)) if 字[k] in _介 or 字[k] in _不是物 or (not 字[k].islower())), len(字))
    return (起, 迄 - 起) if 迄 - 起 <= 3 and _說哪一次(字[迄:]) else ()

def _那裡(字: list) -> tuple:
    號 = next((i for i, w in enumerate(字) if _是數(w)), None)
    起 = _數後(字, 號)[1] if 號 is not None else 0
    時 = next((i for i in range(起, len(字)) if 起 and 字[i] in _介 and _說哪一次(字[i:])), 0)
    return (起, 時) if 時 and (起 == 時 or 字[起] in _介) else ()

def _說哪一次(字: list) -> bool:
    from 概念.比較 import 哪一次
    後 = [w for w in 字[:4] if w not in ('in', 'on', 'at', 'during', 'the')]
    return bool(_時長(字) or 哪一次(' '.join(後[:2])))

class 段:

    def __init__(self, 塊):
        self.塊 = [(t, p) for t, p in 塊 if t]

    def __str__(self):
        return ''.join((t for t, _ in self.塊))

    def 原位(self, i: int):
        for t, p in self.塊:
            if i < len(t):
                return None if p is None else p + i
            i -= len(t)
        return None
_分字 = re.compile('halves|thirds?|fourths?|quarters?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?|twelfths?')

def _數後(字, i):
    j, 物 = (i + 1, [])
    while j < len(字) and re.fullmatch('[a-z]+(?:-[a-z]+)*|m?L', 字[j]) and (字[j] not in _介) and (字[j] not in _不是物) and (len(物) < 4):
        if 物 and _動(字[j]) and 物[-1].endswith(('s', 'people', 'children', 'men', 'women')) and (_動(字[j])[1] in ('過', '助') or (_動(字[j])[1] in ('原', '三') and (not 字[j].endswith('s')))):
            break
        if 物 and 字[j] in ('is', 'are', 'was', 'were'):
            break
        物.append(字[j])
        j += 1
    if 物 and 字[j:j + 1] == ['of'] and (j + 1 < len(字)) and (字[j + 1] not in _限 | _介 | _不是物) and re.fullmatch('[a-z]+(?:-[a-z]+)*', 字[j + 1]):
        裡, k = _數後(字, j)
        if 裡:
            return ([*物, 'of', *裡], k)
    return (物, j)

def _數接動(字) -> bool:
    if len(字) < 2 or not _是數(字[0]) or 字[0].lower() in ('1', 'one', 'x'):
        return False
    動, (名, _) = (_動(字[1]), _數後(字, 0))
    return bool(動) and 動[1] in ('原', '過', '助') and (not (len(名) > 1 and 名[-1].endswith('s'))) and (詞形.幹(字[1]) in (字[1], None))

def _形容(w: str) -> bool:
    r = 詞形.查詞形(w) or {}
    return r.get('來源') == '原詞'

def _是錢(w: str) -> bool:
    from 大類小類 import _是一種
    return _是一種(詞形.幹(w) or w, 'monetary unit')

def _時長(字) -> int:
    return _先說時候(字)[0]

def _先說時候(字) -> tuple:
    們 = [(len(m[0].split()), 層) for 層, 樣們 in enumerate(字表()['先說時候的樣子'].values()) for 樣 in 樣們 if (m := re.match(樣, ' '.join(字)))]
    return max(們, default=(0, -1))

def _先說哪裡(字: list) -> int:
    if ',' not in 字[2:8] or 字[0].lower() not in 在的字()['開場的介詞']:
        return 0
    k = 字.index(',')
    return k + 1 if not any((_是數(w) or (w.lower() in _限 and i > 1) for i, w in enumerate(字[:k]))) and (_主長(字[k + 1:]) or (字[k + 1:] and _是數(字[k + 1]))) else 0

def _比到人(左: list) -> bool:
    i = max((i for i, w in enumerate(左) if w in ('as', 'than')), default=len(左))
    return i + 1 < len(左) and all((re.match('[A-Z]', w) or w in (',', 'and') for w in 左[i + 1:]))

def _是名詞的位子(字: list, i: int) -> bool:
    return 字[i + 1:i + 2] == ['of'] or 字[i - 1].lower() in ('a', 'an', 'the') or (i > 1 and _是數(字[i - 1]) and (字[i - 2] == 'of'))

def _其餘長(右: list) -> int:
    from 基本.查 import 用處的字
    餘 = 用處的字('其餘')
    if len(右) < 4 or 右[0].lower() != 'the' or 右[1] not in 餘:
        return 0
    起 = 4 if 右[2] == 'of' and 右[3] in ('the', 'his', 'her', 'their', 'its', 'them') else 2
    j = next((i for i in range(起, min(len(右), 起 + 4)) if 右[i] in _介 or (_動(右[i]) or ('', ''))[1] in ('過', '助', '分')), 0)
    return j if j and 右[j] in _介 and (j < len(右) - 1) else 0

def _同去處(甲: str, 乙: str) -> bool:
    return 甲 == 乙 or {甲, 乙} <= {'in', 'into', 'on', 'onto', 'inside'}

def _做過(右: list) -> bool:
    數 = lambda i: i < len(右) and (_是數(右[i]) or _幾分之幾(右[i:i + 1]) or right_half(右[i:i + 2]))
    right_half = lambda 兩: len(兩) == 2 and _幾分之幾(兩)
    做 = 右[1:] if 右[0] in ('has', 'have', 'had') else 右
    if 做 and 做[0] in ('already', 'just', 'only'):
        做 = 做[1:]
    動 = _動(做[0]) if 做 else None
    if not 動 or 動[1] not in ('過', '過分', '分', '三'):
        return False
    i = len(右) - len(做) + 1
    if 右[0] in ('has', 'have', 'had'):
        return 數(i) or (i < len(右) and 右[i] in ('away', 'back', 'out', 'up', 'off') and 數(i + 1))
    return i < len(右) and 右[i] == 'by' and 數(i + 1)

def _各對幾題(字: list, 開頭=False) -> bool:
    from 常識 import 結果
    return any((_是數(w) and len(字) > i + 2 and (結果.原字(字[i + 2]) in 結果.對錯字()) for i, w in enumerate(字[:1] if 開頭 else 字)))

def _東西多少錢(右: list) -> bool:
    i = 右.index('for') if 'for' in 右[2:6] else 0
    return bool(i) and all((w.isalpha() and w.islower() for w in 右[1:i])) and (len(右) > i + 1) and _是數(右[i + 1]) and (右[i + 1].startswith('$') and len(右) == i + 2 or (len(右) == i + 3 and _是錢(右[i + 2])))

def _又一份(右: list, 左: list) -> list:
    新 = 右[1:] if 右[0] == 'for' and any((w == 'for' and _是數(x) for w, x in zip(左, 左[1:]))) else 右
    新 = 新[1:] if 新[:1] == ['another'] else 新
    return 新 if 新 and _是數(新[0]) else 右

def _切(s: str):
    出, 起, 缺, 比過 = ([], 0, '', False)
    for m in _接.finditer(s):
        if m.start() < 起:
            continue
        左, 右 = (_詞(s[起:m.start()]), _詞(s[m.end():]))
        while 右 and (右[0] in ('then', 'later', 'also', 'now', 'still', 'only', 'just', 'afterward', 'afterwards', 'finally') and (右[0] not in ('only', 'just') or (len(右) > 1 and _是數(右[1]))) or (len(右) > 2 and 右[0].endswith('ly') and ((_動(右[1]) or ('', ''))[1] in ('過', '三')) and (not _動(右[0])))):
            右 = 右[1:]
        if not 左 or not 右:
            continue
        時長 = _時長(右) or _先說哪裡(右)
        時長 += 時長 and 右[時長:時長 + 1] == [',']
        左有動 = 缺 == '主動' or any((_動(w) and w not in _介 and (not _是名詞的位子(左, i)) for i, w in enumerate(左[1:], 1))) or (缺 == '主' and _動(左[0]))
        if 缺 == '' and (先 := (_時長(左) or _先說哪裡(左))):
            左 = 左[先 + (左[先:先 + 1] == [',']):]
        if 缺 == '' and (not (_主長(左) or _數接動(左))):
            continue
        if not 左有動 or (not (比過 and _比開頭.match(s[m.end():])) and re.search('\\b(?:who|which|that|if|when|than|between|both)\\b', ' '.join(左))):
            continue
        新, 跳 = (None, 0)
        餘 = _其餘長(右) if m['接'].strip(' ,') == 'and' else 0
        if (主長 := _主長(右)) and _比到人(左) and (not any((_是數(w) for w in 右))):
            continue
        if 餘 and (號 := [i for i, w in enumerate(左) if _是數(w)]) and (左[0] != 'There') and (右[餘] in _介) and ((k := _數後(左, 號[0])[1]) < len(左)) and (左[k] in _介) and _同去處(左[k], 右[餘]):
            新 = '主動'
        elif _各對幾題(左) and _各對幾題(右, True):
            新 = '主動'
        elif 主長 and (not (m['接'] == ', ' and _是數(右[0]) and ((_動(右[主長]) or ('', ''))[1] != '助'))):
            新 = ''
        elif 時長 and (_主長(右[時長:]) or (_數接動(右[時長:]) and _是數(左[0]))):
            新 = ''
        elif m['接'] in (', and ', ' and ', ', ') and _比另一次(s[m.end():]) and any((_是數(w) or w in 數詞.倍數詞 for w in 左)) and any((_說哪一次(左[i:]) for i in range(1, len(左)) if 左[i] in _介)):
            新 = '主動'
        elif m['接'].strip(' ,') == 'and' and _比那個數(s[m.end():]) and any((_是數(w) and _數後(左, i)[1] < len(左) and (左[_數後(左, i)[1]] in _介) for i, w in enumerate(左))):
            新 = '主動'
        elif m['接'] in (', and ', ' and ', ', ') and (_比的一件(左, s[m.end():]) or (比過 and m['接'] != ', ' and _是數(右[0]) and (_數後(右, 0)[1] == len(右)))):
            新, 比過 = ('主動', True)
        elif _數接動(右) and (_是數(左[0]) or (m['接'] == ', and ' and any(map(_是數, 左)) and (_動(右[1])[1] == '過'))):
            新 = ''
        elif len(右) == 1 and (動 := _動(右[0])) and (動[1] in ('三', '過')) and ('自己就是回來' in 字的用處(動[0])):
            新 = '主'
        elif 左有動 and (動 := _動(右[0])) and (動[1] in ('三', '過')) and (len(右) == 1 or 右[1] in ('for', 'at', 'in', 'to')) and __import__('概念.一趟', fromlist=['是停']).是停(動[0], 'v'):
            新 = '主'
        elif 左有動 and _做過(右) and (not (右[0] not in ('has', 'have', 'had') and re.search('\\b(?:is|are|was|were) (?:first )?[a-z]+(?:ed|wn|en) by\\b', ' '.join(左)))):
            新 = '主'
        elif (動 := _動(右[0])) and len(右) > 1 and (動[1] in ('三', '過', '助', '原')) and (_是數(右[1]) or (右[1] == 'again' and len(右) > 3 and (右[2] == 'for') and _是數(右[3])) or 右[1] in 數詞.倍數詞 or (右[1] in _限) or (右[1] in _後補 and (not (右[1] in ('in', 'on') and 動[1] == '三'))) or _東西多少錢(右) or (re.match('[A-Z]', 右[1]) and len(右) > 2 and _是數(右[2])) or (右[1] == 'for' and len(右) > 3 and _是數(右[2]) and ((u := __import__('單位換算').單位(右[3])) is not None) and u.dim.endswith('時間'))):
            左動 = next((_動(w) for w in 左[_主長(左) if 缺 == '' else 0:] if _動(w) and w not in _介), None)
            if 缺 == '主動' or (左動 and (左動[1] == 動[1] or 動[1] == '助' or (左動[1] == '助' and (動[1] != '原' or 左動[0] in ('will', 'can', 'did', 'does', 'do'))) or (動[0] in ('put', 'cut', 'let', 'set', 'read', 'hit', 'shut', 'bet', 'spread')) or (動[1] == '原' and 左動[1] == '原'))):
                新 = '主'
        elif 左[0] == 'There' and _是數(右[0]) and (m['接'].strip(' ,') == 'and') and _說哪一次(右[_數後(右, 0)[1]:]) and _那裡(左):
            新 = '主動'
        elif m['接'].strip(' ,') in ('and', 'then', 'and then', '') and (右尾 := _量到哪(右, 0)) and _時長(右[右尾:]) and any(((左尾 := _量到哪(左, i)) and _時長(左[左尾:]) == len(左) - 左尾 and (_一份到哪(左, i) or _一份到哪(右, 0)) for i in range(0 if 缺 == '主動' else 1, len(左)))):
            新 = '主動'
        elif _是數((又 := _又一份(右, 左))[0]) and m['接'].strip(' ,') in ('and', 'but', '', 'then', 'and then', 'and later'):
            右, 跳 = (又, len('for ') * (右[0] == 'for'))
            _, j = _數後(右, 0)
            號 = [i for i, w in enumerate(左) if _是數(w) and (not (w.lower() == 'one' and i and (左[i - 1] in _介))) and (not (i + 1 < len(左) and 左[i + 1].lower().replace('.', '') in ('am', 'pm', "o'clock")))]
            if len(號) >= 1 and j < len(右) and (右[j] in _介 or (j == len(右) - 1 and '往後' in 字的用處(右[j]))) and (左[0] != 'There'):
                _, k = _數後(左, 號[-1])
                if k < len(左) and 左[k] in _介 and (左[k] == 右[j] or {左[k], 右[j]} <= {'yesterday', 'today', 'last', 'after', 'before', *用處的字('往後'), *在的字()['在的介詞']} or (_說哪一次(左[k:]) and _說哪一次(右[j:]))):
                    新 = '主動'
        if 新 is not None:
            出.append((起, m.start(), 缺))
            起, 缺 = (m.end() + (跳 if 新 == '主動' else 0), 新)
    return 出 + [(起, len(s), 缺)]

def _每天也是(出: list) -> list:
    if len(出) < 2 or not any((連 and 連[0] == '動' for 連 in 出[-1][1])) or (not (每 := re.search(f" {字式('每一個')} {字式('一段時間', '一天裡的時段')}(?=[.!]?$)", str(出[-1][0])))):
        return 出
    改 = []
    for x, 連 in 出[:-1]:
        文 = str(x)
        if re.search(f"\\b(?:{字式('每一個')}|on|for)\\b", 文) or not 文.endswith('.'):
            return 出
        末 = x.塊[-1]
        改.append((段([*x.塊[:-1], (末[0][:-1], 末[1]), (每[0], None), ('.', None)]), 連))
    return [*改, 出[-1]]
_編號名 = re.compile('\\b([A-Z][a-z]+) (\\d+)(?= [a-z])')
_第幾號 = re.compile('(?<=\\b(?:in|on|at) )([a-z]+) (\\d+)(?=[.,]?$)')

def _是編號(字: str) -> bool:
    import 編號
    return 字.lower() in {*編號._詞['東西'], *編號._詞['有次序']}

def _後半是整句(句: str) -> list:
    if not (', and ' in 句 or ';' in 句) or any(('每一個' in 字的用處(w) for w in re.findall('[a-z]+', 句.lower()))):
        return []
    from 基本.剖 import 剖
    文 = 剖(句)
    後 = [t for t in 文 if t.dep_ in ('conj', 'ccomp') and t.tag_ in ('VBN', 'VBD') and (t.head.pos_ in ('VERB', 'AUX'))]
    受 = [c for t in 後 for c in t.children if c.dep_ == 'nsubjpass' and any((x.dep_ == 'nummod' for x in c.children))]
    if len(後) != 1 or len(受) != 1 or (not any((c.dep_ in ('dobj', 'attr') and any((x.dep_ == 'nummod' for x in c.children)) for c in 後[0].head.children))):
        return []
    位 = min((t.idx for t in 受[0].subtree))
    if 位 < 後[0].head.idx or not (前 := 句[:位].rstrip()).endswith((', and', ';')):
        return []
    return [f"{前.removesuffix(' and').rstrip(',;')}.", 句[位].upper() + 句[位 + 1:]]

def 補(句: str) -> list:
    if len((兩半 := _後半是整句(句))) == 2:
        return [*補(兩半[0]), *補(兩半[1])]
    們 = list(_編號名.finditer(句))
    if len(們) < 2 or len({m[1] for m in 們}) != 1:
        們 = [m for m in _第幾號.finditer(句) if _是編號(m[1])]
        if not 們:
            return _開場各補(句, _補好(句))
    代 = {m[0]: m[1] + 'abcdefghij'[i] * (len(m[0]) - len(m[1])) for i, m in enumerate(們[:10])}
    換 = lambda t, 表: functools.reduce(lambda x, k: x.replace(k, 表[k]), 表, t)
    回 = {v: k for k, v in 代.items()}
    return [(段([(換(t, 回), p) for t, p in x.塊]) if hasattr(x, '塊') else 換(x, 回), [(甲, 換(乙, 回), 位) for 甲, 乙, 位 in 連]) for x, 連 in _補好(re.sub('\\b[A-Za-z]+ \\d+\\b', lambda m: 代.get(m[0], m[0]), 句))]

def _開場各補(句: str, 好: list) -> list:
    if len(好) > 1 or 句.rstrip().endswith('?'):
        return 好
    import 接基本行
    import 螺旋語 as 語
    尾 = 句.find(',')
    if 尾 < 0 or 句.split(' ', 1)[0].lower() not in 在的字()['開場的介詞'] or ' and ' in 句[:尾]:
        return 好
    段行 = 接基本行.基本行(句[:尾] + '.')
    if any((語.取欄(段行, 種) for 種 in ('動', '數'))):
        return 好
    起 = 尾 + 1 + len(句[尾 + 1:]) - len(句[尾 + 1:].lstrip())
    們 = _補好(句[起].upper() + 句[起 + 1:])
    if len(們) < 2:
        return 好
    移 = lambda 位: None if 位 is None else 位 + 起
    自己說 = lambda k, x: k and 再.match(str(x))
    再 = re.compile(f"(?i)(?:{'|'.join(在的字()['開場的介詞'])}) [^,\\d]+, ")
    return [(段([*([] if 自己說(k, x) else [(句[:起], 0)]), *((t, 移(p)) for t, p in x.塊)]), [(甲, 乙, 移(位)) for 甲, 乙, 位 in 連]) for k, (x, 連) in enumerate(們)]

def _補好(句: str) -> list:
    出 = []
    for x, 連 in _每天也是(_補(句)):
        字 = [(m[0], m.end()) for m in re.finditer(_字塊, str(x))]
        n = _時長([字[0][0].lower()] + [w for w, _ in 字[1:]]) if 字 else 0
        if n and n < len(字) and re.match(' (?!(?:Morning|Afternoon|Evening|Night)\\b)[A-Z][a-z]', str(x)[字[n - 1][1]:]):
            新, 剩 = ([], 字[n - 1][1])
            for t, p in x.塊:
                if 剩 is None or 剩 > len(t):
                    新.append((t, p))
                    剩 = None if 剩 is None else 剩 - len(t)
                else:
                    新 += [(t[:剩], p), (',', None), (t[剩:], None if p is None else p + 剩)]
                    剩 = None
            x = 段(新)
        出.append((x, 連))
    return 出

def _拿錢換(動: str) -> bool:
    import 文法部件
    return bool(_動(動)) and 文法部件.動型(_動(動)[0])[0] in ('用錢換進來', '用錢換出去')

def 第幾個什麼(這: str, 前) -> tuple:
    if not 前 or not re.fullmatch('(?i)(?:the )?(?:second|third|fourth|last|next|other)', 這) or (not (m := re.fullmatch("(?i)(?:the first|one|(?:the |an? )?[a-z]+'s first)(?: [a-z]+)*? ([a-z]+)(?: of (?:the|an?|his|her|its|their) [a-z]+)?", 前[0]))):
        return ()
    return (m[1], 前[1] + m.start(1))

def _兩個動詞同一批(前: str, 後: str, 缺: str) -> tuple:
    import 文法部件
    甲, 字 = (_詞(前), [(m[0], m.start(), m.end()) for m in re.finditer(_字塊, 後)])
    乙 = [w for w, _, _ in 字]
    首 = next((i for i, w in enumerate(乙) if _是數(w)), 0)
    if 缺 != '主' or not 首 or any(map(_是數, 甲)) or (_主長(甲) != len(甲) - 1) or (not _動(甲[-1])) or (not _動(乙[0])) or re.search(f"\\b{字式('全部', '合起來')}\\b", 後):
        return ()
    名, 到 = _數後(乙, 首 + (乙[首 + 1:首 + 2] == ['more']))
    if not 名 or not 文法部件.做同一批(_動(甲[-1])[0], _動(乙[0])[0]):
        return ()
    if 乙[到:到 + 1] == ['of']:
        if len(乙) < 到 + 2 or 乙[到 + 1] in _限 | {'them', 'it', 'these', 'those'}:
            return ()
        到 += 2
    尾, 時 = (乙[到:], lambda w: '時間' in 文法部件.型別(w))
    if any(map(時, 尾)):
        if all((時(w) or _是數(w) or w in _介 or (w in _限) or (w in ('this', 'last')) or re.fullmatch(字式('每一個'), w) for w in 尾)):
            到 = len(乙)
        elif any((_是數(w) or re.fullmatch(字式('每一個'), w) for w in 尾)):
            return ()
    起 = 字[首 - (乙[首 - 1] == 'another')][1]
    return (後[起:字[到 - 1][2]], 起)

def _從哪裡(詞: list, i: int) -> bool:
    while i and (詞[i - 1] in _限 or 詞[i - 1] == 'of' or re.fullmatch(字式('每一個'), 詞[i - 1])):
        i -= 1
    return i > 0 and 詞[i - 1] == 'from'

def _補(句: str) -> list:
    from 常識.集合 import 說樣子
    s = 句.rstrip()
    尾 = s[len(s.rstrip('.!')):] or '.'
    s = s.rstrip('.!')
    if re.search(f'\\b{_數} [a-z]+ by {_數} [a-z]+\\b', s):
        return [(段([(句, 0)]), [])]
    頭 = _句頭(s)
    件 = [(a + 頭, b + 頭, 缺) for a, b, 缺 in _切(s[頭:])]
    if re.search('\\?$|\\"', s) or (len(件) == 1 and re.match('(?:After|Before|When|While|If|Once|Until|Since)\\b', s)):
        return [(段([(句, 0)]), [])]
    出, 主, 頭主, 動片, 物, 群 = ([], None, None, None, None, None)
    動們, 頭字 = ([], s[:頭])
    for a, b, 缺 in 件:
        片, 連 = (s[a:b], [])
        塊, 第幾 = ([(片, a)], [])
        if 缺:
            if not 主 or (缺 == '主動' and (not 動片)):
                return [(段([(句, 0)]), [])]
            前 = [(主[0], 主[1]), (' ', None)]
            if (冠 := re.match('An? ', 主[0])) and re.search(字表()['後半同一個主角'], 片):
                前 = [('The ', None), (主[0][冠.end():], 主[1] + 冠.end()), (' ', None)]
            連.append(('主', 主[0], 主[1]))
            if 缺 == '主動':
                前 += [(動片[0], 動片[1]), (' ', None)]
                連.append(('動', 動片[0], 動片[1]))
            塊 = 前 + 塊
        else:
            n = _主長(_詞(片))
            if n:
                k = [m.end() for m in re.finditer(_字塊, 片)][n - 1]
                主 = (片[:k].strip(), a)
                第幾 = [(k, 同)] if (同 := 第幾個什麼(主[0], 頭主)) else []
                頭主 = 主 if not 第幾 else 頭主
        if 缺 == '主動' and 主[0] == 'There' and (處 := _那裡(_詞(s[主[1]:件[0][1]]))) and (處[0] < 處[1]):
            比, 這 = (_比另一次(片), _那裡(_詞(片)))
            if (幾字 := (sum(比) if 比 and 比[1] else 這[0] if 這 and 這[0] == 這[1] else 0)):
                前們, 後們 = ([(m.start(), m.end()) for m in re.finditer(_字塊, x)] for x in (s[主[1]:件[0][1]], 片))
                甲, 乙, 斷 = (主[1] + 前們[處[0]][0], 主[1] + 前們[處[1] - 1][1], 後們[幾字 - 1][1])
                塊 = 塊[:-1] + [(片[:斷] + ' ', a), (s[甲:乙], 甲), (片[斷:], a + 斷)]
                連.append(('處', s[甲:乙], 甲))
                出.append([塊, 連])
                continue
        if 缺 == '主動' and 物 and (比 := _比另一次(片)):
            if not 比[1]:
                迄 = [m.end() for m in re.finditer(_字塊, 片)][比[0] - 1]
                塊 = 塊[:-1] + [(片[:迄] + ' ', a), 物, (片[迄:], a + 迄)]
                連.append(('物', *物))
            出.append([塊, 連])
            continue
        if 缺 == '主動' and 物 and (比 := _比開頭.match(片)):
            名起, 頭名 = (比.end(), 物[0].split()[-1])
            if _形容(頭名):
                return [(段([(句, 0)]), [])]
            名 = re.match('[a-z]+(?:[ -](?!(?:as|than|in|on|at)\\b)[a-z]+)*', 片[名起:])[0]
            跟 = (頭名, 物[1] + 物[0].rfind(頭名))
            塊 = 塊[:-1] + [(片[:名起], a)] + ([(名[:-4], a + 名起), 跟] if 名.endswith('ones') else [(名, a + 名起)])
            if not re.search('\\b(?:as|than)\\b', 片[名起:]):
                塊 += [(' as ', None), 物]
                連.append(('比誰', *物))
            塊.append((片[名起 + len(名):], a + 名起 + len(名)))
            物 = (名[:-4] + 頭名 if 名.endswith('ones') else 名, a + 名起)
            出.append([塊, 連])
            continue
        字 = [(m[0], m.start()) for m in re.finditer(_字塊, 片)]
        詞 = [w for w, _ in 字]
        號 = [i for i, w in enumerate(詞) if _是數(w) and (not (w.lower() == 'one' and i and (詞[i - 1] in _介)))]
        首 = min([*號[:1], *[i for i in range(len(詞)) if _一份到哪(詞, i)][:1]], default=None)
        if 缺 != '主動' and 首 is not None and 主:
            起字 = _主長(詞) if 缺 == '' else 0
            if 起字 < 首:
                動片 = (片[字[起字][1]:字[首][1]].strip(), a + 字[起字][1])
        for m in re.finditer('\\b(in|at|on|during) (the (?:second|third|last|next|other))$', 片):
            if (前次 := re.search(f'\\b{m[1]} (the first [a-z]+)\\b', s[:a])):
                第幾.append((m.end(), 第幾個什麼(m[2], (前次[1], 前次.start(1)))))
        插, 換們 = (第幾, [])
        連 += [('物', *同) for _, 同 in 第幾]
        for i in 號:
            名, j = _數後(詞, i)
            if 詞[i].startswith('$') or (i and 詞[i - 1] in ('at', 'for') and 名 and _是錢(名[-1])):
                continue
            if i == 0 and 缺 == '' and (詞[0].lower() == 'one') and any(((_動(w) or ('', ''))[1] in ('三', '過') or ((_動(w) or ('', ''))[1] == '助' and _是數(次)) for w, 次 in zip(詞[2:j + 1], [*詞[3:], '']))):
                continue
            if 名 and 名[-1] == 'ones' and 物:
                k = i + len(名)
                換們.append((字[k][1], 字[k][1] + 4, (物[0].split()[-1], 物[1] + 物[0].rfind(物[0].split()[-1]))))
                連.append(('物', *換們[-1][2]))
                continue
            if 名 and _分字.fullmatch(名[0]):
                k = i + 2
                if k + 1 < len(詞) and 詞[k] == 'of' and (詞[k + 1] not in ('them', 'it', 'these', 'those')):
                    底名 = _數後(詞, k + 1 if 詞[k + 1] in _限 else k)[0]
                    if 底名:
                        物 = (' '.join(底名), a + 字[k + 2 if 詞[k + 1] in _限 else k + 1][1])
                continue
            if 名 and 名[0] == 'dozen':
                if len(名) > 1:
                    物 = (' '.join(名[1:]), a + 字[i + 2][1])
                continue
            更 = i + 1 < len(詞) and 詞[i + 1] == 'more' and (i + 2 == len(詞) or 詞[i + 2] in _介)
            if i == 0 and 缺 == '' and (j < len(詞)) and _動(詞[j]) and (詞[j] not in _助 | _介) and (_動(詞[j])[0] not in ('get', 'leave', 'arrive', 'come', 'go', 'fly', 'swim', 'run')):
                群 = (' '.join(名), a + 字[i + 1][1], _動(詞[j])[0]) if 名 else 群
                continue
            往前 = [(n, k) for k in 號[::-1] if k < i for n in [_數後(詞, k)[0]] if len(n) > 1 and _形容(n[0]) and (not _形容(n[-1]))]
            if len(名) == 1 and 詞[i].lower() not in ('1', 'one', 'a', 'x') and _形容(名[0]) and (同 := (next(((n, k) for k in 號 if k > i for n in [_數後(詞, k)[0]] if len(n) > 1), None) or (說樣子(名[0]) and next(iter(往前), None)))):
                k = 同[1] + len(同[0])
                插.append((字[i + 1][1] + len(名[0]), (詞[k], a + 字[k][1])))
                連.append(('物', 詞[k], a + 字[k][1]))
                continue
            if len(名) == 1 and 物 and 物[0].startswith(名[0] + ' of ') and ('of' not in (詞[i - 1] if i else '', *詞[j:j + 1])) and (not s.startswith(' of ', 物[1] + len(物[0]))):
                裝 = 物[0][len(名[0]):]
                插.append((字[i + 1][1] + len(名[0]), (裝.strip(), 物[1] + len(名[0]) + 1)))
                連.append(('物', 裝.strip(), 物[1] + len(名[0]) + 1))
                continue
            if 名 and i > 2 and (詞[i - 1] == 'of') and ('每一個' in 字的用處(詞[i - 2])) and (詞[i - 3] in _介 | {'to'}):
                continue
            if 名 and 物 and _從哪裡(詞, i):
                continue
            if 名 and (not (i == 0 and 缺 == '' and (_主長(詞) == 0))):
                物 = (' '.join(名), a + 字[i + 1][1])
                if j + 1 < len(詞) and 詞[j] == 'of' and re.fullmatch('[a-z]+', 詞[j + 1]) and (詞[j + 1] not in _限 | {'them', 'it', 'these', 'those'}):
                    物 = (片[字[i + 1][1]:字[j + 1][1] + len(詞[j + 1])], a + 字[i + 1][1])
                continue
            if i == 0 and 缺 == '' and _數接動(詞):
                if (誰們 := (物 or (群[:2] if 群 and _動(詞[1])[0] == 群[2] else None))):
                    插.append((字[i][1] + len(詞[i]), 誰們))
                continue
            if 名:
                物 = (' '.join(名), a + 字[i + 1][1])
                continue
            前字 = 詞[i - 1] if i else ''
            if 前字 in ('away', 'back', 'out', 'up', 'off', 'another') and i > 1 and _動(詞[i - 2]) or (前字 == 'another' and i > 2 and (詞[i - 2] in ('away', 'back'))):
                前字 = 詞[i - 2] if _動(詞[i - 2]) else 詞[i - 3]
            前是動 = bool(_動(前字)) and 前字 not in _介 or (i > 1 and (re.match('[A-Z]', 前字) or 前字 in ('him', 'her', 'them', 'us', 'another')) and _動(詞[i - 2]) and (詞[i - 2] not in _介)) or (i == 1 and 前字 in ('another',))
            if not (前是動 or (i == 0 and 缺 == '主動')) or re.match(', \\$?\\d', 片[字[i][1] + len(詞[i]):]):
                continue
            if not 更 and i + 1 < len(詞) and (詞[i + 1] in _不是物 or re.match('^\\d+(?:\\.\\d+)?-[a-z]+', 詞[i + 1])) or (i and 詞[i - 1] in _介 | {'of', 'is', 'are', 'was', 'were', 'be', 'than', 'and', 'or', 'by'}):
                continue
            if 物 and _是錢(物[0].split()[-1]) and _拿錢換(前字):
                continue
            if not 物:
                動們.append((len(出), i))
                continue
            插.append((字[i][1] + len(詞[i]) + (5 if 更 else 0), 物))
            連.append(('物', *物))
        if 插 or 換們:
            新, 底 = ([], 0)
            for p, 迄, 文 in sorted([(p, p, 文) for p, 文 in 插] + 換們, key=lambda x: x[0]):
                新 += [(片[底:p], a + 底), (' ' if p == 迄 else '', None), 文]
                底 = 迄
            新.append((片[底:], a + 底))
            塊 = 塊[:-1] + 新
            if not any((x[0] == '物' for x in 連)):
                連.append(('物', *插[0][1]))
        自時, 自層 = _先說時候([詞[0].lower(), *詞[1:]]) if 缺 == '' and a != 頭 else (0, -1)
        if 自時 and (not 頭字 or _先說時候([w.lower() if i == 0 else w for i, w in enumerate(_詞(頭字))])[1] <= 自層):
            頭字 = 片[:字[自時 - 1][1] + len(詞[自時 - 1])]
        elif 頭字 and a != 頭 and _先說哪裡([w.lower() if i == 0 else w for i, w in enumerate(詞)]) and (not _時長([w.lower() if i == 0 else w for i, w in enumerate(_詞(頭字))])):
            頭字 = 片[:片.index(',') + 1]
        elif 頭字:
            塊 = ([(頭字.rstrip(' ,') + ', ', 0 if a == 頭 else None)] if 頭字.strip(' ,') not in ('Then', 'Later', 'Next', 'Finally', 'First') or a == 頭 else []) + 塊
        出.append([塊, 連])
    for k, i in 動們:
        if k + 1 < len(出) and 物:
            塊, 連 = 出[k]
            m = re.search(f'^(.*?\\b(?:{_數}))$', 塊[-1][0])
            甲, 乙 = (_詞(塊[-1][0]), _詞(s[件[k + 1][0]:件[k + 1][1]]))
            if m and len(甲) == 3 and (len(乙) > 3) and (甲[1] == 乙[1]) and (甲[1] not in ('is', 'was')):
                塊 += [(' ', None), 物]
                連.append(('物', *物))
    for k in range(len(件) - 1 if len(件) == len(出) else 0):
        if (拿 := _兩個動詞同一批(s[件[k][0]:件[k][1]], s[件[k + 1][0]:件[k + 1][1]], 件[k + 1][2])):
            出[k][0].extend([(' ', None), (拿[0], 件[k + 1][0] + 拿[1])])
            出[k][1].append(('物', 拿[0], 件[k + 1][0] + 拿[1]))
    if len(出) == 1 and (not 出[0][1]):
        return [(段([(句, 0)]), [])]
    結 = []
    for 塊, 連 in 出:
        塊 = [x for x in 塊 if x[0]]
        t, p = 塊[0]
        塊[0] = (t[0].upper() + t[1:], p)
        結.append((段(塊 + [(尾, len(s))]), 連))
    return 結
自測例 = [('Ann has 6 green caps, 4 blue and 9 red.', ['Ann has 6 green caps, 4 blue caps and 9 red caps.']), ('Ann has 6 green apples and 9 oranges.', ['Ann has 6 green apples and 9 oranges.']), ('In March, 12 hens were sold, and in April, 7 hens were bought.', ['In March, 12 hens were sold.', 'In April, 7 hens were bought.']), ('In March, Tom sold 12 hens, and in April, he sold 7 hens and Ann sold 3 hens.', ['In March, Tom sold 12 hens.', 'In April, he sold 7 hens.', 'In April, Ann sold 3 hens.']), ('On Monday, Tom sold 12 hens in the morning, and in the afternoon he sold 7 hens.', ['On Monday, Tom sold 12 hens in the morning.', 'On Monday, in the afternoon he sold 7 hens.']), ('Fred has 38 red marbles, half as many green ones, and 5 blue marbles.', ['Fred has 38 red marbles.', 'Fred has half as many green marbles as red marbles.', 'Fred has 5 blue marbles.']), ('Randy has 200 chickens, twice as many ducks as chickens, and three times as many turkeys as ducks.', ['Randy has 200 chickens.', 'Randy has twice as many ducks as chickens.', 'Randy has three times as many turkeys as ducks.']), ('There are 21 penguins and twice as many polar bears.', ['There are 21 penguins.', 'There are twice as many polar bears as penguins.']), ('Ann has 14 red crayons and 5 more blue crayons than red crayons.', ['Ann has 14 red crayons.', 'Ann has 5 more blue crayons than red crayons.']), ('Beth loses 5 red, twice as many blue, and three times as many yellow ones than red ones.', ['Beth loses 5 red, twice as many blue, and three times as many yellow ones than red ones.']), ('There are 6 tables, and each table uses 8 roses, twice as many orchids as roses.', ['There are 6 tables.', 'Each table uses 8 roses, twice as many orchids as roses.']), ('He saw 12 trucks, a couple of buses, and twice as many taxis.', ['He saw 12 trucks, a couple of buses, and twice as many taxis.']), ('Sam has 8 cats and 3 fish and half as many dogs.', ['Sam has 8 cats and 3 fish and half as many dogs.']), ('Ann loses 8 shells in the morning and 2 in the afternoon.', ['Ann loses 8 shells in the morning.', 'Ann loses 2 shells in the afternoon.']), ('At the next stop 5 passengers get on and 3 get off.', ['At the next stop, 5 passengers get on.', 'At the next stop, 3 passengers get off.']), ('A student reads 14 pages on Monday and 26 on Tuesday.', ['A student reads 14 pages on Monday.', 'A student reads 26 pages on Tuesday.']), ('Tom had 40 cards and gave 7 to Ann.', ['Tom had 40 cards.', 'Tom gave 7 cards to Ann.']), ('She started with 91 postcards, mailed 38 of them, and later bought 22 more.', ['She started with 91 postcards.', 'She mailed 38 of them.', 'She bought 22 more postcards.']), ('Tom has 14 and Ann has 26 books.', ['Tom has 14 books.', 'Ann has 26 books.']), ('Mia gives Ann 3 pens on Monday and 4 on Friday.', ['Mia gives Ann 3 pens on Monday.', 'Mia gives Ann 4 pens on Friday.']), ('Tom has 3 red and 5 blue pens.', ['Tom has 3 red pens and 5 blue pens.']), ('Tom has 3 fish and 5 red apples.', None), ('Cara has 6 old stamps and 2 new ones.', ['Cara has 6 old stamps and 2 new stamps.']), ('Cara has 2 new ones.', None), ('Tom has 3 pens, 4 books and 5 cups.', None), ('Tom and Ann have 12 cards.', None), ('There are 12 red cups and 5 blue cups on the table.', None), ('After Mia gave 6 candies to Leo, Leo has 15 candies.', None), ('If Tom gives 6 candies to Jack, they will have the same number.', None), ('A trail is 2 kilometers and 350 meters long.', None), ('There are 61 occupied spaces and 9 cars waiting outside.', None), ('For a costume swap, Hester brings 15 hats and Nabil brings 8.', ['For a costume swap, Hester brings 15 hats.', 'For a costume swap, Nabil brings 8 hats.']), ('Tom won 9 tickets, gave away 7, and gave away another 5.', ['Tom won 9 tickets.', 'Tom gave away 7 tickets.', 'Tom gave away another 5 tickets.']), ('A teacher has 64 stickers and puts 7 stickers in each envelope.', ['A teacher has 64 stickers.', 'A teacher puts 7 stickers in each envelope.']), ('A tank has a base area of 800 square centimeters and water 10 cm deep.', None), ('Three jars contain 1,200, 15 and 31 beads.', None), ('A school buys 25 notebooks and pens in total.', None), ('Tom is 14 and Ann is 26 years old.', ['Tom is 14.', 'Ann is 26 years old.']), ('A 10 cm by 10 cm square is cut out.', None), ('A library lends 18 books to one class and 24 to another class.', ['A library lends 18 books to one class.', 'A library lends 24 books to another class.']), ('The shop is open from 9 to 5 on Monday.', None), ('The number is between 14 and 26 on Tuesday.', None), ('Tom buys pens and books for 5 dollars.', None), ('Tom picks 5 apples, eats 2, and sells the rest.', ['Tom picks 5 apples.', 'Tom eats 2 apples.', 'Tom sells the rest.']), ('6 blue cars arrive and 2 leave.', ['6 blue cars arrive.', '2 blue cars leave.']), ('She lost two fifths of the shells, but she found 8 more.', ['She lost two fifths of the shells.', 'She found 8 more shells.']), ('She lost two fifths of them, but she found 8 more.', ['She lost two fifths of them.', 'She found 8 more.']), ('She bought 2 dozen eggs and found 5 more.', ['She bought 2 dozen eggs.', 'She found 5 more eggs.']), ('She drank 2 cups of juice and bought 3 more.', ['She drank 2 cups of juice.', 'She bought 3 more cups of juice.']), ('Pete baked 9 cookies on Friday, and on Saturday Pete baked 18 cookies.', ['Pete baked 9 cookies on Friday.', 'On Saturday, Pete baked 18 cookies.']), ('On Saturday Pete baked 18 cookies.', ['On Saturday, Pete baked 18 cookies.']), ('On Saturday morning she baked 18 cookies.', None), ('Tom runs on Monday and Friday.', None), ('Sam read 20 pages on Monday and 5 fewer pages on Tuesday.', ['Sam read 20 pages on Monday.', 'Sam read 5 fewer pages on Tuesday.']), ('The store sold 34 toys on Saturday and 18 fewer on Sunday.', ['The store sold 34 toys on Saturday.', 'The store sold 18 fewer toys on Sunday.']), ('Lily picked 12 apples in the morning and twice as many in the afternoon.', ['Lily picked 12 apples in the morning.', 'Lily picked twice as many apples in the afternoon.']), ('Tom baked and sold 3 cakes.', ['Tom baked 3 cakes.', 'Tom sold 3 cakes.']), ('Mia wrote and mailed 3 letters each day for 4 days.', ['Mia wrote 3 letters each day for 4 days.', 'Mia mailed 3 letters each day for 4 days.']), ('Then he baked and boxed 4 more cakes.', ['Then, he baked 4 more cakes.', 'He boxed 4 more cakes.']), ('Tom baked and sold 3 cakes for 5 dollars each.', ['Tom baked 3 cakes.', 'Tom sold 3 cakes for 5 dollars each.']), ('Tom ran and ate 3 cakes.', ['Tom ran.', 'Tom ate 3 cakes.']), ('Tom broke and threw away 3 cups.', ['Tom broke.', 'Tom threw away 3 cups.']), ('Tom washed and ate 3 of them.', ['Tom washed.', 'Tom ate 3 of them.']), ('Four get on at each of two stops, and nine get off at the final stop.', ['Four get on at each of two stops.', 'Nine get off at the final stop.']), ('Tom gave Ann 5 stamps but kept 9.', ['Tom gave Ann 5 stamps.', 'Tom kept 9 stamps.'])]
if __name__ == '__main__':
    壞 = [(q, [str(x) for x, _ in 補(q)]) for q, 期 in 自測例 if [str(x) for x, _ in 補(q)] != (期 or [q])]
    壞 += [(q, str(x), i) for q, _ in 自測例 for x, _ in 補(q) for i, c in enumerate(str(x)) if (p := x.原位(i)) is not None and q[p:p + 1].lower() != c.lower() and (p < len(q)) and (c not in ', ')]
    print(f'補省略 {len(自測例) - len(壞)}/{len(自測例)}', *壞, sep='\n  ')
    raise SystemExit(1 if 壞 else 0)
