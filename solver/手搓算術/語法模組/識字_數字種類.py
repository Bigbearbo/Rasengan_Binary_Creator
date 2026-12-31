# -*- coding: utf-8 -*-
import re
import 數詞
import 答案規格
import 題文正規
_編號前 = '(?:floor|room|bus|gate|route|platform|lane|aisle|row|seat|level|apartment|apt\\.?|no\\.|(?<![a-z]s )(?<!together )(?<!sheep )(?<!fish )number|jersey|locker|page|chapter|exit|track|grade)'
_距單 = '(?:miles?|feet|foot|blocks?|meters?|metres?|kilometers?|km|yards?|inches?)'
_時單 = '(?:minutes?|hours?|days?|weeks?|months?|years?|seconds?)'
_率 = re.compile('\\b(?:per|each|every|an hour|a day|a week|an? minute|a month|a year|hourly|daily|weekly|monthly|on days|days when|sometimes|often|usually|always|weekends?|weekdays?|times a|twice|once|during)\\b|/', re.I)
_數 = '\\d+(?:[.,]\\d+)?'
_月 = 'January|February|March|April|May|June|July|August|September|October|November|December'

def _是動作(句: str, 字: str) -> bool:
    import 螺旋語 as 語
    from 基本 import 讀
    return any((d['原形'] == 字 for d in 語.取欄(讀(句), '動')))

def 標記(句):
    out = []
    s = 句
    規則 = [('門牌', re.compile('\\b(\\d+) (?:[A-Z][a-z]+ ){1,2}(?:Street|Avenue|Road|Lane|Drive|Boulevard|Way|Court|St|Ave|Rd)\\b')), ('日期', re.compile(f'\\b(?:{_月}) (\\d{{1,2}})(?:st|nd|rd|th)?\\b')), ('第幾', re.compile('\\b(\\d+)(?:st|nd|rd|th) (?:birthday|anniversary|grade|floor|century|street)\\b', re.I)), ('編號', re.compile(f'\\b{_編號前}\\s*#?\\s*({_數})\\b', re.I)), ('時刻', re.compile(f"\\b({_數})\\s*(?:o'clock|o’clock)", re.I)), ('時刻', re.compile('\\b(\\d{1,2}):\\d{2}\\b')), ('時刻', re.compile(f'\\b({_數})\\s*(?:a\\.?m\\.?|p\\.?m\\.?)(?![a-z])', re.I)), ('年齡', re.compile(f'\\b({_數})\\s*(?:years?|yrs?)[\\s-]*old\\b', re.I)), ('年齡', re.compile(f'\\b({_數})-year-old\\b', re.I)), ('年齡', re.compile(f'\\baged\\s+({_數})\\b', re.I)), ('年份', re.compile('\\b(?:in|since|of)\\s+((?:19|20)\\d{2})\\b(?! (?!(?:and|or|but|when|while|to|by|with|for|at|on|in|from|he|she|it|they|we|you|the|an?|his|her|their|there|was|were|is|are|had|has)\\b)[a-z])', re.I)), ('距離', re.compile(f'\\b({_數})\\s*{_距單}\\b', re.I)), ('時長', re.compile(f'\\b({_數})\\s*{_時單}\\b(?!\\s*old)', re.I))]
    佔 = []
    for 種, pat in 規則:
        for m in pat.finditer(s):
            a, b = m.span(1)
            if any((a < y and b > x for x, y in 佔)):
                continue
            if 種 == '編號' and m.group(0).startswith('number') and _是動作(s, 'number'):
                continue
            佔.append((a, b))
            out.append((m.group(1), 種, m.group(0)))
    for m in re.finditer(_數, s):
        a, b = m.span()
        if any((a < y and b > x for x, y in 佔)):
            continue
        out.append((m.group(0), '量', ''))
    return out
_問維 = [('時刻', re.compile('\\bwhat time\\b|\\bwhen\\b|\\bwhat hour\\b|\\bwhich hour\\b', re.I)), ('年齡', re.compile('\\bhow old\\b|\\bages?\\b', re.I)), ('年份', re.compile('\\bwhat year\\b|\\bwhich year\\b', re.I)), ('距離', re.compile(f'\\bhow (?:far|many {_距單}|long is)\\b|\\bdistance\\b', re.I)), ('時長', re.compile(f'\\bhow long\\b|\\bhow many {_時單}\\b', re.I)), ('編號', re.compile(f'\\bwhich {_編號前}\\b|\\bwhat {_編號前}\\b|\\bhow many (?:floors|rooms|levels|pages|chapters)\\b', re.I))]
_時間族 = {'時刻', '時長', '年齡', '年份'}

def 問句維度(問句):
    維 = {種 for 種, p in _問維 if p.search(問句)}
    if 維 & _時間族:
        維 |= _時間族
    return 維

def 旁白句(句, 問句, 全文=''):
    標 = 標記(句)
    if not 標:
        return False
    問 = 問句維度(問句)
    有率 = bool(_率.search(全文 or 句))
    for _, 種, _ in 標:
        if 種 == '量':
            return False
        if 種 in 問:
            return False
        if 種 in ('距離', '時長') and 有率:
            return False
    return True
_所求片段 = re.compile('\\b(?:how (?:many|much|old|long|far)|what|which|who|when|where)\\b', re.I)

def 去旁白(題):
    句們 = 題文正規.切句(題, '句號')
    if len(句們) < 2 or any((_所求片段.search(句) or 句.endswith('?') for 句 in 句們[:-1])):
        return (題, [])
    問 = 句們[-1]
    留, 去 = ([], [])
    for s in 句們[:-1]:
        (去 if 旁白句(s, 問, 題) else 留).append(s)
    if 去:
        問維 = 問句維度(問)
        for s in 留:
            if any((種 != '量' and 種 not in 問維 for _, 種, _ in 標記(s))):
                return (題, [])
    return (' '.join(留 + [問]), 去)
_標籤 = {'編號', '時刻', '年齡', '年份', '門牌', '日期', '第幾'}

def 照題(題: str) -> str:
    import 接基本行
    if 接基本行.中文題(題) or not re.search('\\d', 題):
        return 題
    句們 = 題文正規.切句(題)
    if len(句們) < 2 or any((句.endswith('?') for 句 in 句們[:-1])):
        return 題

    def 標記(s):
        return [(數, '量' if 種 == '編號' and re.search(re.escape(整) + ' (?!(?:in|of|on|at|and|is|was|has|for|to|with|from|who|which|near|by)\\b)[a-z]', s) else 種, 整) for 數, 種, 整 in _標記(s)]
    問, 種在 = (句們[-1], [{種 for _, 種, _ in 標記(s)} for s in 句們])
    問維 = 問句維度(問) | 種在[-1]
    if re.search('(?i)\\bhow many (?:more )?(?:seconds|minutes|hours|days|weeks)\\b', 問):
        問維 -= {'年份', '年齡'} - 種在[-1]
    問維 |= {'第幾', '門牌'} if '編號' in 問維 or re.search('(?i)\\b(?:floor|grade|address|street)\\b', 問) else set()

    def 可拿(種們) -> bool:
        return bool(種們) and 種們 <= _標籤 - 問維
    全 = [種 for s in 句們[:-1] for _, 種, _ in 標記(s)]
    留, 代, 動過 = ([], '', False)
    for s, 種們 in zip(句們[:-1], 種在):
        if 可拿(種們) and all((全.count(k) == 1 for k in 種們)) and (not re.search('(?i)\\b(?:every|each|per|older|younger|than|twice|half|more|fewer)\\b', s)):
            if (m := re.match('[A-Z][a-z]+(?= (?:is|was|lives|lived|has|had|works)\\b)', s)) and m[0] not in ('He', 'She', 'It', 'They', 'This', 'There'):
                代 = m[0]
            動過 = True
            continue
        if 代:
            s, 代 = (re.sub('^(?:He|She)\\b', 代, s), '')
        留.append(re.sub(', (?:who|which|whose) [^,]*,', lambda m: '' if 可拿({種 for _, 種, _ in 標記(m[0])}) else m[0], s))
        動過 = 動過 or 留[-1] != s
    return ' '.join([*留, 問]) if 動過 and re.search('\\d', ' '.join(留)) else 題
_位 = 數詞.位詞()
_位值 = f'\\d+ {數詞.串(_位)}s?'
_位值列 = re.compile(f'\\b{_位值}(?:, {_位值})*,? and {_位值}\\b(?! of\\b)')
_問幾位 = re.compile(f'(?i)^how many (?P<位>{數詞.串(_位)})s (?:are|is) (?:there )?(?:in |equal to |the same as )?(?:the number )?(?P<數>\\d[^?]*)\\?$')
_到哪位 = '(?:rounded )?(?:off )?to the nearest (?:whole number|(?:one|ten|hundred|thousand|tenth|hundredth|thousandth)\\b(?! of)|\\d+\\b)(?: (?:[a-z]+s|cent|whole number))?(?=[,.?])'
_取這個 = re.compile(f'(?i)^(?:please )?(?:round|rounding) (?P<哪>this number|the number|that number|the (?:number|total|amount) of [a-z ]+?|it|\\d[\\d,]*(?:\\.\\d+)?) {_到哪位}[.?]$')
_問取好的 = re.compile(f'(?i)^(?:what (?:is|do you get for|would be) )(?:the rounded (?:number|value|answer)|(?:this|that|the) number,? (?:when )?{_到哪位}|(?P<數>\\d[\\d,]*(?:\\.\\d+)?),? (?:when )?{_到哪位})\\?$')

def 位值合起來(題: str) -> str:

    def 合(m):
        對 = [(int(n), _位[w.rstrip('s')]) for n, w in re.findall('(\\d+) ([a-z]+)', m[0])]
        return str(sum((n * w for n, w in 對))) if len({w for _, w in 對}) == len(對) and all((n < 10 for n, _ in 對)) else m[0]
    if (m := _問幾位.match(題)) and (數 := _位值列.sub(合, m['數'])) and (n := re.fullmatch(f'(\\d+)(?: ({數詞.串(_位)})s?)?', 數.replace(',', ''))):
        值, 位 = (int(n[1]) * _位.get(n[2], 1), _位[m['位'].lower()])
        return f'What is {值} divided by {位}?' if 值 % 位 == 0 else 題
    if re.search('(?i)\\b(?:tens|ones|units|hundreds|digits?|place)\\b[^.?]*\\?', re.sub('(?i)\\bwhat (?:number )?(?:is|has) [^.?]*\\?', '', 題)):
        return 題
    新 = _位值列.sub(合, 題)
    新 = re.sub('\\b([Ww]hat) is (?=\\d+\\?)', '\\1 number is ', 新) if 新 != 題 else 新
    return re.sub('\\b([Aa]|[Tt]he|[Ww]hat) number (?:has|contains|is made (?:up )?of|consists of) (?=\\d+[.?])', '\\1 number is ', 新) if 新 != 題 else 題

def 取到哪位先不看(題: str) -> str:
    if 'nearest' not in 題 or 答案規格.反推取捨(題文正規.切句(題)[-1]):
        return 題
    交 = re.compile(f'(?i)^(?:please )?(?:round|give|express) (?:your|the|each) (?:final )?answers? {_到哪位}\\.$')
    句們 = [s for s in 題文正規.切句(題) if not 交.match(s)]
    if not 句們:
        return 題
    *前, 問 = 句們
    取 = _取這個.match(問) or next((m for s in 前[::-1] if (m := _取這個.match(s))), None)
    if (m := _問取好的.match(問)) or (取 and _取這個.match(問)):
        哪 = m and m['數'] or (取['哪'] if 取 else '')
        if (取 or (m and 'nearest' in 問)) and (not (m and m['數'])) and (not 哪[:1].isdigit()):
            數們 = re.findall('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?(?![\\w%])', ' '.join((s for s in 前 if not _取這個.match(s))))
            哪 = 數們[0] if len(數們) == 1 else ''
        return f'The number is {哪}. What is the number?' if 哪 else 題
    新問 = re.sub(f'(?i),? {_到哪位}(?=[,?])|^{_到哪位}, ', '', 問)
    新問 = re.sub('(?i)^(?:about|approximately) (?=how )', '', 新問) if 新問 != 問 else 新問
    新問 = 新問[:1].upper() + 新問[1:]
    return ' '.join([*前, 新問]) if 新問 != 問 or len(句們) != len(題文正規.切句(題)) else 題

def _問的就是那個數(題: str, 句: str) -> str:
    末 = (題文正規.切句(題) or [''])[-1]
    m = _問取好的.match(末) or _取這個.match(末)
    if not m and re.search(f'(?i)^{_到哪位}, |,? {_到哪位}(?=[,?])', 句) and (len(re.findall('\\d+', 句)) == 1):
        return '取到哪一位'
    數 = m and next((m.groupdict().get(k) for k in ('數', '哪') if m.groupdict().get(k)), '')
    return f'問的就是 {數}' if 數 and re.search(f'(?<![\\w.]){re.escape(數)}(?![\\w])', 句) else ''
取到哪位先不看.說得出 = _問的就是那個數
_標記 = 標記
if __name__ == '__main__':
    for t in ['She walked past 3 wooden benches on her way back to the house.', "The bakery opens at 7 o'clock every morning.", 'His family lives on Floor 6 of a brick apartment building.', 'His dog is 4 years old and loves chasing tennis balls.', 'Her art class lasts 45 minutes on Thursdays.', 'She bought 12 apples.']:
        print(標記(t), 旁白句(t, 'How many apples does she have now?', t))
