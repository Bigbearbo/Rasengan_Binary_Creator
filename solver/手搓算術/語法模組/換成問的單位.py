# -*- coding: utf-8 -*-
import re
from decimal import Decimal
from fractions import Fraction as F
import 文法部件
import 單位換算
from 事實種類 import 分不清, 攤, 拿, 是性質
_物數 = {'量': (4, 5), '移轉': (5, 6), '率': (5, 6)}

def _單位(字: str):
    return next((u for w in (字, 單位換算.數後單位(字), 字.lower(), 單位換算.數後單位(字.upper())) if (u := 單位換算.單位(w))), None)

def 倍(從: str, 到: str):
    a, b = (_單位(從), _單位(到))
    return F(a.factor) / F(b.factor) if a and b and (a.dim == b.dim) else None

def 是硬幣(w: str) -> bool:
    from 概念.每個帶幾 import _硬幣
    import 詞形
    return _硬幣(詞形.幹(w.lower()) or w.lower())
_不是東西 = '(?:of|and|or|in|on|at|to|by|from|per|for|with|than|is|was|are|were|more|less|each|every|away|ago|long|wide|tall|high|deep|old|apart|left|later|a|an|the|portion|part)\\b'
_分數值 = {'half': '0.5', 'quarter': '0.25', 'three-quarters': '0.75', 'three quarters': '0.75'}

def _分數單位(文: str) -> str:

    def 換(m):
        u = _單位(m['單'])
        if not u or not u.english[1].isascii() or '貨幣' in u.dim or (u.dim == '個數'):
            return m[0]
        if re.search('(?i)\\b(?:\\d+|one|two|three|four|five|six|seven|eight|nine|ten) and (?:one )?$', 文[:m.start()]):
            return m[0]
        return f"{_分數值[m['分'].lower()]} {u.english[1]}"
    return re.sub('(?i)(?<!\\bthe )(?<![-\\w])(?:an? )?(?P<分>half|quarter|three[- ]quarters)(?: of)?(?: an?)? (?P<單>[a-z]+)\\b(?!-)', 換, 文)

def 寫全(文: str) -> str:

    def 全(m):
        u = _單位(m[2])
        if not u or not u.english[1].isascii():
            return m[0]
        單數 = m[1].endswith('-') or re.search('(?i)(?:^|[^\\d./])1 ?$|\\b(?:per|a|an|each|every|one) $', 文[:m.start(2)])
        return f"{m[1]}{('' if m[1].endswith(('-', ' ')) else ' ')}{u.english[0 if 單數 else 1]}"

    def 連(m):
        u = _單位(m[2])
        import 數詞
        前 = re.search('([A-Za-z]+|\\d+) $', 文[:m.start()])
        前 = 前 and (前[1].isdigit() or 前[1].lower() in ('a', 'an', 'the', 'each', 'every', 'one', 'his', 'her', 'their', 'this', 'that') or 前[1].lower() in 數詞.一到(20))
        return f'{m[1]}-{u.english[0]}' if 前 and u and u.english[0].isascii() and ('貨幣' not in u.dim) and (u.dim != '個數') and ({'容器', '東西', '食物', '地方'} & {*文法部件.型別(m[3])}) and (m[2] not in u.english[1:] or m[2] == u.english[0]) and (m[1] != '1') else m[0]
    文 = 單位換算.速率全名(文)
    文 = re.sub('\\bRs\\.? ?(\\d[\\d,]*(?:\\.\\d+)?)', lambda m: f"{m[1]} rupee{('' if m[1] == '1' else 's')}", 文)
    文 = re.sub('(\\d[ -]?)(in|ft|yds?|hrs?|mins?|secs?)\\.(?= [a-z])', 全, 文)
    文 = re.sub('((?:\\d[ -]?|\\b(?:[Hh]ow many|[Ee]ach|[Ee]very|[Pp]er|[Oo]ne|[Aa]) )(?:mL|ml|L|kg|g|mg|cm|mm|km|m|oz|lb|lbs))\\.(?= [a-z])', '\\1', 文)
    標 = {m[1].lower() for m in re.finditer('\\bdegrees? (Celsius|Fahrenheit)\\b', 文)}
    if len(標) == 1:
        文 = re.sub('\\b(degrees?) (?:Celsius|Fahrenheit)\\b', '\\1', 文)
    if (尾 := re.search('(?i)\\bwhat (?:is|was|will)\\b[^.?!]*?(,? in ([a-z]+))\\?$', 文)) and (尾[2] == 'degrees' or _單位(尾[2])) and re.search(f'\\d {尾[2]}\\b', 文[:尾.start()]) and (not any(((u := _單位(w)) and 尾[2] != 'degrees' and (u.dim == _單位(尾[2]).dim) and (u.canon != _單位(尾[2]).canon) for w in re.findall('\\d ([a-z]+)', 文)))):
        文 = 文[:尾.start(1)] + '?'
    文 = re.sub('(?<![\\w./-])(\\d+(?:\\.\\d+|/\\d+)?) (degrees?) (below|above) zero\\b(?! degrees)', lambda m: ('-' if m[3] == 'below' else '') + m[1] + ' ' + m[2], 文)
    文 = re.sub('(\\d ?)(km|m)/(h|hr|s)\\b', lambda m: f"{m[1].rstrip()} {_單位(m[2]).english[1]} per {_單位({'h': 'hr', 's': 'sec'}.get(m[3], m[3])).english[0]}", 文)
    文 = re.sub(f'(?<![\\d./])(\\d+(?:\\.\\d+)?) ([A-Za-z]+)(?= (?!{_不是東西})([a-z]+))', 連, 文)
    文 = re.sub('(\\d[ -]?)(mL|ml|L|kg|g|mg|cm|mm|km|m|oz|lb|lbs|mi|ft|yds?)\\b(?!\\.\\d)', 全, 文)
    文 = re.sub('\\b((?:\\d[\\d.,/]*|[Hh]ow many) ([a-z]+) of) the ([a-z]+)\\b(?! (?:in|on|from|that)\\b)', lambda m: f'{m[1]} {m[3]}' if 單和質(f'{m[2]} of {m[3]}')[1] else m[0], 文)
    文 = re.sub('(?i); (how)(?= (?:many|much|long|far|old)\\b[^.;?]*\\?)', '. How', 文)
    文 = _分數單位(文)
    文 = re.sub('(?i)(\\b(?:additional|extra|next|per|each|every) |\\b(?:the first|an?|one) )(hr|min)\\b', lambda m: m[1] + _單位(m[2]).english[0], 文)
    文 = re.sub('(\\d )(hrs?|mins?)\\b', lambda m: m[1] + _單位(m[2]).english[0 if re.search('(?<![\\d.])1 $', 文[:m.end(1)]) else 1], 文)
    return 併兩段(re.sub('(?i)(\\b(?:how many|per|a|an|each|every|one|of|in|more|fewer|less) )(ml|kg|mg|cm|mm|km|oz|lbs|lb|mi|ft|yds?|hrs?|mins?|secs?)\\b', 全, 文))

def 問幾分(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    文 = ' '.join(身)
    if not re.search('(?i)\\bhow many cents\\b', 問) or re.search('(?i)\\bcents?\\b|¢', 文) or re.search('(?i)\\$|\\bdollars?\\b', 問) or (not re.search('(?i)\\$ ?\\d|\\d dollars?\\b', 文)) or re.search('(?i)(?<!\\d )(?<!\\d-)\\bdollars?\\b', 文):
        return 題
    分 = lambda x: f"{F(x) * 倍('dollar', 'cent')} cents"
    新 = re.sub('(\\d+(?:\\.\\d+)?)[- ]dollars?\\b', lambda m: 分(m[1]), re.sub('\\$ ?(\\d+(?:\\.\\d+)?)', lambda m: 分(m[1]), re.sub('(?<=\\d),(?=\\d{3}\\b)', '', 文)))
    return 題 if '/' in 新 else f'{新} {問}'

def 別種錢當元(題: str) -> str:
    import 載入
    if re.search('(?i)\\$|\\bdollars?\\b|\\bcents?\\b|¢', 題):
        return 題
    表 = 載入.表('概念/字表_價錢.json')
    標價 = '|'.join((x for x in 表['後面是價錢'] if x != 'worth'))
    錢 = f"(?:(?:gold|silver|copper|bronze) )?(?:{'|'.join(表['別種錢'])})"
    種們 = {m[1].lower() for m in re.finditer(f'(?i)\\b(?:{標價}) (?:only |just |another |about )?\\d+(?:\\.\\d+)? ({錢})s?\\b', 題)}
    if not 種們:
        種們 = {m[1].lower() for m in re.finditer(f"(?i)\\b(?:{'|'.join(表['買賣的字'])}) [^.?!]*? (?:for|at) \\d+(?:\\.\\d+)? ({錢})s?\\b", 題)}
    if not 種們 and (m := re.search(f"(?i)\\b(?:{標價}) \\d+ ({'|'.join(表['不加 s 的錢'])})(?=[,.;?]| (?:and|each|per|but|to|now|apiece)\\b)", 題)):
        return re.sub(f'(?i)\\bhow much {m[1]}\\b', lambda x: x[0][:-len(m[1])] + 'money', re.sub(f'(?i)(\\d) {m[1]}\\b(?! [a-z]*(?:coins?|rings?|bars?)\\b)', '\\1 dollars', 題))
    if len(種們) != 1:
        return 題
    種, 複 = (種們.pop(), 'dollar\\1')
    光, 叫 = (種.split()[-1], {m[0].lower() for m in re.finditer(f'(?i)\\b(?:(?:gold|silver|copper|bronze) )?{種.split()[-1]}(?=s?\\b)', 題)})
    if len(叫 - {種}) > (光 in 叫 and 光 != 種):
        if 光 in 叫:
            return 題
        光 = 種
    return re.sub(f'(?i)\\b(?:{種}|{光})(s?)\\b', 'dollars' if 種 in ('yen', 'yuan') else 複, 題)

def 補上元(題: str) -> str:
    import 載入
    if not re.search('(?i)\\$ ?\\d|\\d dollars?\\b', 題) or re.search('(?i)\\bcents?\\b|¢', 題):
        return 題
    表 = 載入.表('概念/字表_價錢.json')
    題 = re.sub(f"(?i)\\b((?:{'|'.join(表['後面是價錢'])}) )(\\d+(?:\\.\\d+)?)(?=[,;?]|\\.(?!\\d)| (?:each|apiece|and|but|while)\\b)", '\\1\\2 dollars', 題)
    return re.sub('(?i)\\b((?:spends?|spent|pays?|paid) (?:(?:\\$\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars) (?:on|for) (?:[a-z]+ ){1,3}?and )?)(\\d+(?:\\.\\d+)?)(?= (?:on|for) (?!each\\b|\\d))', '\\1\\2 dollars', 題)

def 一元換分(題: str) -> str:
    import 題文正規
    元 = '(?i)\\b(?:a|an|one|1)[ -]dollar(?: bill| coin)?\\b'
    問 = 題文正規.切句(題)[-1].lower()
    if not re.search('(?i)\\b\\d+ cents?\\b', 題) or '$' in 題 or 'dollar' in 問 or re.search(f'{元},? (?:and )?\\d+ cents?\\b', 題) or re.search('(?i)\\bdollars?\\b', re.sub(元, '', 題)):
        return 題
    return re.sub(元, f"{倍('dollar', 'cent')} cents", 題)

def 分換元(題: str) -> str:
    import 題文正規
    if 講怎麼換(題):
        return 題
    if not re.search('(?i)\\bcents?\\b', 題) or not re.search('\\$ ?\\d|\\b\\d+(?:\\.\\d+)?[ -]dollars?\\b', 題) or re.search('(?i)\\bcents?\\b', 題文正規.切句(題)[-1]):
        return 題
    if re.search('(?i)(?:dollars?|\\$ ?\\d+),? (?:and )?\\d+ cents?\\b|\\b\\d+[- ]cent (?:coins?|stamps?|quarters?|dimes?|nickels?|pieces?)\\b', 題):
        return 題
    元 = lambda n: f"{float(F(n) * 倍('cent', 'dollar')):g}"
    題 = re.sub('(?i)(?<![\\d.$])(\\d+(?:\\.\\d+)?)-cent\\b', lambda m: f'${元(m[1])}', 題)
    return re.sub('(?i)(?<![\\d.$])(\\d+(?:\\.\\d+)?) cents?\\b', lambda m: f'{元(m[1])} dollars', 題)

def 併兩段(文: str) -> str:
    if not 單位換算._複合.search(文):
        return 文
    import 題文正規
    句們 = 題文正規.切句(文)
    問 = 句們[-1] if 句們 else ''

    def 合(m):
        a, b = (_單位(m['u1']), _單位(m['u2']))
        if not a or not b or a.dim != b.dim or ('貨幣' in a.dim) or (a.dim == '個數') or (not b.english[0].isascii()):
            return m[0]
        大, 小 = (F(m[k].replace(',', '')) for k in ('n1', 'n2'))
        句頭 = max((文.rfind(x, 0, m.start()) for x in ('. ', '? ', '! ')), default=-1) + 1
        句 = 文[句頭:next((i for i in (文.find('. ', m.end()), 文.find('? ', m.end())) if i > 0), len(文))]
        if 小 * F(b.factor) >= F(a.factor) or re.search('(?i)\\b(?:respectively|both|two)\\b', 句) or {m['u1'].lower(), m['u2'].lower()} <= {w.lower() for w in re.findall('[A-Za-z]+', 單位換算.去掉兩段(問))}:
            return m[0]
        共 = 大 * F(a.factor) / F(b.factor) + 小
        if 共.denominator != 1 and 共 * 100 % 1:
            return m[0]
        return f'{(共 if 共.denominator == 1 else float(共))} {b.english[0 if 共 == 1 else 1]}'
    return 單位換算._複合.sub(合, 文)
_幾 = '(?P<n{0}>\\d[\\d,]*(?:\\.\\d+)?|an?|one)'
_換算說法 = [re.compile(f'(?i)(?:\\(|(?:use|using|remember|note|recall|hint|assume)(?: that| the fact that|:|,)? )?{x}[.)]*') for x in (f'{_幾.format(1)} (?P<u1>[a-z]+(?: [a-z]+)?) ?(?:=|equals?|is|are|is equal to|are equal to|is the same as|has|contains) ?{_幾.format(2)} (?P<u2>[a-z]+(?: [a-z]+)?)', f'there (?:are|is) {_幾.format(1)} (?P<u1>[a-z]+(?: [a-z]+)?) (?:in|to) (?P<n2>an?|one|1|each|every) (?P<u2>[a-z]+(?: [a-z]+)?)')]

def _大小倍(從: str, 到: str):
    import 尺寸句
    a, b = (尺寸句._單位(w.split()[-1].lower(), w.split()[0].lower() if ' ' in w else '') for w in (從, 到))
    return a[1] ** a[3] / b[1] ** b[3] if a and b and (a[3] == b[3]) else None

def 說的是換算(句: str) -> bool:
    m = next((m for r in _換算說法 if (m := r.fullmatch(句.strip()))), None)
    if not m:
        return False
    a, b = (F(1) if not n[0].isdigit() else F(n.replace(',', '')) for n in (m['n1'], m['n2']))
    for 群, n, 另 in ((m['u1'], a, b), (m['u2'], b, a)):
        if (u := _單位(群)) and u.dim == '個數' and (u.canon != _單位('dozen').canon):
            continue
        if u and u.dim == '個數':
            return F(u.factor) * n == 另
    幾 = 倍(m['u1'], m['u2']) or _大小倍(m['u1'], m['u2'])
    return 幾 is not None and a * 幾 == b

def 講怎麼換(題: str) -> bool:
    import 題文正規
    return any(((m := r.search(s)) and _單位(m['u1'].split()[-1]) and _單位(m['u2'].split()[-1]) and ('1' in (re.sub('(?i)^(?:an?|one|each|every)$', '1', m['n1']), re.sub('(?i)^(?:an?|one|each|every)$', '1', m['n2']))) for s in 題文正規.切句(題)[:-1] for r in _換算說法))

def 換成一種(題: str) -> str:
    import 換算說法
    import 問什麼
    import 數詞
    import 題文正規
    問 = (題文正規.切句(題) or [''])[-1]
    if re.search('[\\u4e00-\\u9fff]', 題) or 拿掉換算(題) != 題 or 講怎麼換(題) or re.search(f'(?i)\\b(?:{換算說法._圖}|represents?|stands? for|corresponds? to)\\b', 題):
        return 題
    字數 = 數詞.一到(20)
    詞們 = '|'.join(字數)
    量 = re.compile(f'(?i)(?<![\\w.$/,-])(\\d+ \\d+/\\d+|\\d+/\\d+|\\d[\\d,]*(?:\\.\\d+)?|{詞們})([ -])([a-z]+)\\b(?!/)')
    寫的 = [(m, u) for m in 量.finditer(題) if (u := _單位(m[3])) and u.english[0].isascii() and ('貨幣' not in u.dim) and (u.dim != '個數') and (not (u.dim == '時間' and F(u.factor) > F(_單位('hour').factor)))]
    佔 = {m.start(3) for m, _ in 寫的}
    光 = [(m, u) for m in re.finditer('[A-Za-z]+', 題) if m.start() not in 佔 and (u := _單位(m[0])) and (len(m[0]) > 1)]
    新 = 題
    for 類 in dict.fromkeys((u.dim for _, u in 寫的)):
        同 = {u.canon: u for _, u in 寫的 if u.dim == 類}
        問的 = {u.canon for m, u in 光 if u.dim == 類 and re.search('(?i)\\bhow (?:many|much)(?: more| fewer| less)? $|\\bin $', 題[:m.start()]) and (m[0] in 問)}
        跟著 = {u.canon for m, u in 光 if u.dim == 類} - 問的
        到 = next(iter(問的 or 跟著), min(同, key=lambda c: 同[c].factor))
        每天的 = 類 == '時間' and any((u.canon in 問的 and re.search('(?i)\\b(?:a|per|each|every) $', 題[:m.start()]) for m, u in 光))
        if 問的 and (not 問的 & {*同}) and (not 跟著) and (not 每天的) and (另 := next((u for m, u in 光 if u.canon in 問的), None)) and (not _問句指前面(問)):
            同[另.canon] = 另
        if len(同) < 2 or len(問的 | 跟著) > 1 or 到 not in 同 or (類 == '時間' and (not 問的 | 跟著) and set(re.findall('[a-z]+', 問.lower())) & {*問什麼._表['量']['速度']}):
            continue
        基 = 同[到]
        if any(((F(max(u.factor, 基.factor)) / F(min(u.factor, 基.factor))).denominator != 1 for u in 同.values())):
            continue

        def 換(m):
            u = _單位(m[3])
            if not u or u.dim != 類 or u.canon == 基.canon or (m.start(3) not in {x.start(3) for x in 量.finditer(m.string)}):
                return m[0]
            值 = (F(字數[m[1].lower()]) if m[1].lower() in 字數 else sum((F(x) for x in m[1].replace(',', '').split()))) * F(u.factor) / F(基.factor)
            return f"{_寫數(值)}{m[2]}{基.english[0 if m[2] == '-' or 值 == 1 else 1]}"

        def 換一串(m):
            u = _單位(m['單'])
            if not u or u.dim != 類 or u.canon == 基.canon:
                return m[0]
            return re.sub('\\d[\\d,]*(?:\\.\\d+)?(?![\\d/])|\\d+/\\d+', lambda x: _寫數(F(x[0].rstrip(',').replace(',', '')) * F(u.factor) / F(基.factor)) + (',' if x[0].endswith(',') else ''), m['前']) + m['末']
        新 = 量.sub(換, _一串.sub(換一串, 新))
    return 新
_一串 = re.compile('(?<![\\w.$/,-])(?P<前>(?:\\d[\\d,]*(?:\\.\\d+)?|\\d+/\\d+)(?:, (?:\\d[\\d,]*(?:\\.\\d+)?|\\d+/\\d+))*,? (?:and|or) )(?P<末>\\d[\\d,./]* (?P<單>[a-z]+)\\b)')

def 中文換成一種(題: str) -> str:
    題 = 題.strip()
    量 = re.compile('(\\d[\\d,]*(?:\\.\\d+)?) ?(公里|公尺|公分|毫米|公噸|公斤|公克|公升|毫升|小時|分鐘|個?星期|週|天)(?: ?又)?(?!\\w*/)')
    們 = [(m, _單位(m[2].replace('個星期', '週').replace('星期', '週').replace('毫米', '公釐').replace('公厘', '公釐'))) for m in 量.finditer(題)]
    問 = re.search('(?:幾|多少)(?:個)?(公里|公尺|公分|毫米|公噸|公斤|公克|公升|毫升|分鐘|天)', re.split('[。！]', 題.rstrip('。'))[-1])
    基 = _單位(問[1].replace('毫米', '公釐').replace('公厘', '公釐')) if 問 else None
    同 = {u.canon for _, u in 們 if 基 and u and (u.dim == 基.dim)}
    if not 基 or 同 <= {基.canon} or re.search('每 ?(?:公里|公尺|公分|公斤|公克|公升|毫升|小時|分鐘|個?星期|週|天)|(?:^|[，。])[一1] ?(?:小時|個?星期|週|天)有', 題) or any((1000 * F(u.factor) * F(m[1].replace(',', '')) / F(基.factor) % 1 for m, u in 們 if u and u.dim == 基.dim)):
        return 題
    出, 到 = ([], 0)
    for m, u in 們:
        if not u or u.dim != 基.dim:
            continue
        值 = F(u.factor) * F(m[1].replace(',', '')) / F(基.factor)
        if 出 and isinstance(出[-1], F) and (not 題[到:m.start()].strip()) and (F(u.factor) < 上):
            出[-1] += 值
        else:
            出 += [題[到:m.start()], 值]
        上, 到 = (F(u.factor), m.end())
    if len(出) == 2 and (not re.search('\\d', 出[0] + 題[到:])):
        return f'小明走了 {_寫數(出[1])} 公分，小明走了幾公分？'
    return ''.join((f'{_寫數(x)} {問[1]}' if isinstance(x, F) else x for x in 出)) + 題[到:]

def _問句指前面(問: str) -> bool:
    return bool(re.search('(?i)\\b(?:is|are|was|were|in) (?:that|this|it|these|those)\\b', 問))

def _寫數(值: F) -> str:
    底 = 值.denominator
    while 底 % 2 == 0 or 底 % 5 == 0:
        底 //= 2 if 底 % 2 == 0 else 5
    return str(值) if 值.denominator == 1 or 底 != 1 else format(Decimal(值.numerator) / Decimal(值.denominator), 'f')

def 拿掉換算(題: str) -> str:
    import 題文正規
    題二 = re.sub('(?<=[.?!]) \\(([^()?]+)\\)\\.?(?= |$)', lambda m: '' if 說的是換算(m[1]) else m[0], 題.strip())
    句們 = 題文正規.切句(題二, '縮寫合併')
    if 句們 and (m := re.fullmatch('(?i)(?:since|given that|because|knowing that|as|if) (?P<換>[^,?]+), (?P<問>[^?]+\\?)', 句們[-1].strip())) and 說的是換算(m['換']):
        句們, 題二 = ([*句們[:-1], m['問'][:1].upper() + m['問'][1:]], 題二 + ' ')
    留 = [s for s in 句們 if not 說的是換算(s)]
    return ' '.join(留) if 留 and (len(留) < len(句們) or 題二 != 題.strip()) else 題

def 單和質(名: str) -> tuple:
    單, _, 質 = 名.lower().partition(' of ')
    u = _單位(單)
    return (u.english[0], 質) if u and u.dim != '個數' and ('貨幣' not in u.dim) and (質 or '容器' not in 文法部件.型別(單)) else ('', '')

def 量了哪幾種(題: str) -> set:
    return {質 for 片 in re.findall('\\b[a-z]+ of [a-z]+\\b', 題) for 質 in [單和質(片)[1]] if 質}

def 說的就是那些(事們, 提過, 帳格) -> dict:
    量過 = {}
    for h, x in 提過.items():
        if (質 := 單和質(x.字)[1]):
            量過.setdefault(質, set()).add(h)
    數過 = {o for f in 事們 if f[0] != '取分' and re.fullmatch('[\\d./]+|x', str(f[-1] if not isinstance(f[-1], list) else f[-2])) for _, o in 帳格(f)} | {f[3] for f in 事們 if f[0].startswith('做')}
    return {h: next(iter(量過[x.字.lower()])) for h, x in 提過.items() if len(量過.get(x.字.lower(), ())) == 1 and h not in 數過}

def _問那種東西(事們, 物們, 要, 提過) -> dict:
    有 = {h for f in 事們 for h in 物們(f)}
    們 = {(h, w) for w in 物們(要) - 有 for h in 有 if 單和質(提過[h].字)[1] == 提過[w].字.lower()}
    if len(們) != 1 or any((f[0].startswith('做') for f in 事們)):
        return {}
    (這, 問), = 們
    return {h: 問 for h in 有 if h == 這 or 單和質(提過[h].字) == (單和質(提過[這].字)[0], '')}

def 整批的價(行們, 事們, 提過, 源們, 那些, 哪一句) -> list:
    from 基本.查 import 用處的字
    換 = {}
    for f in 事們:
        if f[0] != '率' or f[4] not in 那些 or 提過.get(f[5]) is None or (提過[f[5]].類 != '錢') or (f[1] not in 源們) or (源們[f[1]][4] != '每一個'):
            continue
        底 = 提過[f[4]].字.lower()
        if not re.search(f"(?i)\\b(?:{'|'.join(map(re.escape, 用處的字('指前面那個')))}) {re.escape(底)}\\b", 哪一句(f)):
            raise 分不清(f'{底} 的價錢是一{單和質(提過[那些[f[4]]].字)[0]}的還是全部的，沒說')
        換[f'(率 {f[1]} '], 換[f'(源 {f[1]} '] = ('率', '源')

    def 改(x):
        種 = next((v for k, v in 換.items() if x.startswith(k)), '')
        if 種 == '率':
            格 = x[1:-1].split(' ')
            return '(' + ' '.join([*格[:3], 格[6], *格[4:6], 格[3], *格[7:]]) + ')'
        return x.replace(' 每一個 ', ' 合起來 ', 1).replace('(文 每@', '(文 總@') if 種 else x
    return [改(x) for x in 行們]

def 照問的(事們, 要, 提過) -> list:

    def 物們(f):
        return {h for x in map(str, 攤(f[3:])) for h in [x.split('@')[0].split('.')[-1]] if h in 提過}
    問 = next((h for h in 物們(要) if 單和質(提過[h].字)[0]), None)
    if not 問:
        問 = _問那種東西(事們, 物們, 要, 提過)
        return [[問.get(x, x) if isinstance(x, str) else x for x in f] for f in 事們] if 問 else 事們
    if any((re.search('整\\d+$', str(f[1])) and f[4] == 問 for f in 事們)):
        return 事們
    問單, 問質 = 單和質(提過[問].字)
    同類 = {h: (n, 質) for h in {h for f in 事們 if not 拿(f[0]).不進帳 for h in 物們(f)} - {問} for 單, 質 in [單和質(提過[h].字)] if 單 and (n := 倍(單, 問單))}
    幾種 = len({問質, *(質 for _, 質 in 同類.values())} - {''})
    同 = {h: x for h, x in 同類.items() if x[1] == 問質 or 幾種 == 1}

    def 裝這個(底):
        底 = 提過[底].字.lower() if 底 in 提過 else ''
        種 = {x.字.lower().partition(' of ')[2] for x in 提過.values() if x.字.lower().startswith(底 + ' of ')} if 底 else set()
        return 種 == {問質} or (not 種 and bool(問質) and 底.startswith(問質 + ' '))
    if not 同 or any((f[0] == '率' and 同.get(h, (0, 問質))[1] != 問質 and (not 裝這個(f[4] if f[4] in 提過 or len(f) < 8 or 是性質(f[7]) else f[7])) for f in 事們 for h in 物們(f))):
        return 事們
    出 = []
    for f in 事們:
        中 = 物們(f) & {*同}
        if not 中 or 拿(f[0]).不進帳:
            出.append(f)
            continue
        if f[0] == '取分' and 中 == {f[5]}:
            出.append([*f[:5], 問, *f[6:]])
            continue
        物, 數 = _物數.get(f[0], (None, None))
        try:
            if 中 != {f[物]} or any((h in str(攤([*f[3:物], *f[數 + 1:]])) for h in 中)):
                return 事們
            出.append([*f[:物], 問, *f[物 + 1:數], str(F(str(f[數])) * 同[f[物]][0]), *f[數 + 1:]])
        except (TypeError, ValueError):
            return 事們
    return 出

def 先換好(事們, 要, 看) -> list:
    出 = 照問的(事們, 要, 看.提過)
    f = 出[-1]
    物 = _物數[f[0]][0]
    乙單, 乙質 = 單和質(看.叫(f[物]))
    for 人, 問 in 看.帳格(要):
        甲單, 甲質 = 單和質(看.叫(問)) if 問 in 看.提過 else ('', '')
        if 人 not in f[3:物] or 問 == f[物] or (not 甲單) or (not 乙單):
            continue
        if 甲單 != 乙單 and (甲質 == 乙質 or not 甲質 or (not 乙質)) and (_單位(甲單).dim[:2] == _單位(乙單).dim[:2]) and (not 倍(乙單, 甲單)):
            raise 分不清(f'{看.叫(問)} 和 {看.叫(f[物])} 單位不同，還不會換')
        if bool(甲質) != bool(乙質) and 倍(乙單, 甲單):
            raise 分不清(f'{看.叫(f[物])} 是哪一種，沒說')
    return 出

def 換(事們, 要, 看):
    if (出 := 照問的(事們, 要, 看.提過)) is not 事們:
        新 = {f[1]: f for f in 出}
        看.出 = [新.get(f[1], f) for f in 看.出]
    return 出
_半 = '(?<![-\\w])(?:(?P<整>(?:an?|one|two|three|four|five|six|seven|eight|nine|[1-9])[ -])?(?P<分>half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|eighths?|tenths?)|(?P<數>\\d+/\\d+))'

def 幾分之幾個單位(題: str, 問一題=None) -> str:
    import 數詞
    import 題文正規

    def 換(m):
        u = 單位換算.單位(m['單'])
        if not u or u.dim == '個數':
            return m[0]
        if m['數']:
            值 = m['數']
        else:
            母 = 數詞.分母字.get(m['分'].lower()) or 2
            頭 = (m['整'] or 'a').strip(' -').lower()
            值 = f"{(頭 if 頭.isdigit() else {'a': 1, 'an': 1}.get(頭) or 數詞.整數詞()[頭])}/{母}"
        複 = next((x for x in u.english if x.endswith('s') or x == 'feet'), m['單']) if u.english else m['單']
        return f"{值} {(複 if re.match(' of [a-z]', 題[m.end():]) else m['單'])}"
    新 = re.sub(f'(?i)\\b{_半} (?:of )?(?:an?|one) (?P<單>[a-z]+)\\b', 換, 題)
    from 整體的幾成 import 身和問
    前們, 問 = 身和問(新)
    沒換 = 新 == 題
    分 = ' '.join([*前們, 問])
    分 = re.sub('(?<=[.] )(?:For|In|With) (\\d+ [a-z]+), how (many [a-z]+(?: of [a-z ]+?)?) (is|are|does|do|did|will) ([^?]+)\\?$', 'How \\2 \\3 \\4 for \\1?', 分)
    句們 = [x.strip() for x in 題文正規.切句(分) if x.strip()]
    if 句們 and (m := re.match('^How much ([a-z]+) (is|was|does|do|did|will)\\b', 句們[-1])):
        單們 = {w for w in re.findall(f'(?:\\d|\\d/\\d+) ([a-z]+) of {m[1]}\\b', ' '.join(句們[:-1])) if 單位換算.單位(w)}
        名們 = {單位換算.單位(w).canon for w in 單們}
        if len(名們) == 1:
            複 = next((x for x in 單位換算.單位(next(iter(單們))).english if x.endswith('s')), next(iter(單們)))
            句們[-1] = f"How many {複} of {m[1]} {dict(**{'is': 'are', 'was': 'were'}).get(m[2], m[2])}{句們[-1][m.end():]}"
            新 = ' '.join(句們)
            分, 沒換 = (新, False)
    if 沒換:
        return ''
    if len((句們 := [x.strip() for x in 題文正規.切句(分) if x.strip()])) != 2:
        return 新
    身, 問 = 句們
    量 = [x for x in re.findall('(?<![\\d./$])(\\d+(?:[./]\\d+)?) ([a-z]+)', 身) if x[0] != '1' or 單位換算.單位(x[1])]
    問單 = re.match('^How many ([a-z]+)\\b', 問)
    if len(量) != 1 or not 問單 or (not 單位換算.單位(量[0][1])) or (not 單位換算.單位(問單[1])) or re.search('\\b(?:not|more|less|than|left)\\b', 新):
        return 新
    數 = re.findall('\\d+(?:\\.\\d+)?', 問)
    if not 數 and (not re.search('\\b(?:per|each|every)\\b', 新)):
        return f'How many {問單[1]} are in {量[0][0]} {量[0][1]}?' if 倍(量[0][1], 問單[1]) not in (None, 1) else 新
    份 = re.search('(?i)\\b(?:per|each|every|one|1) ([a-z]+)\\b', 身)
    if len(數) == 1 and 份 and (倍(量[0][1], 問單[1]) is not None):
        import 詞形
        同 = lambda w: 詞形.幹(w) or w
        幾份 = re.search(f'(?<![\\d.]){re.escape(數[0])} ([a-z]+)', 問)
        if 幾份 and 同(幾份[1]) == 同(份[1].lower()):
            if 倍(量[0][1], 問單[1]) == 1:
                return f'Each cake needs {量[0][0]} cups of sugar. How many cups of sugar do {數[0]} cakes need?'
            一份 = 問一題(f'How many {問單[1]} are in {量[0][0]} {量[0][1]}?') if 問一題 else {'判': ''}
            if 一份['判'] == '答' and re.fullmatch('\\d+', str(一份['答'])):
                return f"Each box has {一份['答']} marbles. There are {數[0]} boxes. How many marbles are there in all?"
    return 新
