# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 數詞
import 詞形
from 事實種類 import 分不清
from 基本.查 import 字式
_合 = 'altogether-things'
_顏色 = ('red', 'blue', 'green', 'white', 'yellow', 'purple')
_n = '\\d+(?:\\.\\d+)?'
_錢 = f'(?:\\$(?P<p>{_n})|(?P<q>{_n}) dollars?)'
_每 = 字式('每一個')
_冠 = f'(?:(?:{_每}|an?|the|one) )?'
_不是名 = '(?:and|with|where|while|whereas|but|for|at|to|of|in|on|from|by|is|are|was|were|costs?|sells?|sold|priced?|prices|charges?|charging|per|each|apiece|an?|the|totaling|totaled|that|which|if|then|or|than|buys?|bought|has|have|had|goes|go|pays?|paid|all|total|combined)'
_名 = f'(?!{_不是名}(?![\\w-]))[a-z][a-z-]*(?: (?!{_不是名}(?![\\w-]))[a-z][a-z-]*){{0,2}}'
_價後 = '(?=$|§|[,;.]| (?:and|while|whereas|but|or|for|to|at|in|on|if|with|then|are|is|were|was|today|now|an?|per)\\b)'
_差價 = re.compile(f'(?<![\\w-])(?P<冠>(?:{_每}|an?|the|one) )?(?P<k>{_名}) (?:are|is|costs?|(?:(?:sells?|goes|go) )?for) {_錢} (?P<向>cheaper|less expensive|less|more expensive|more|extra)(?: than {_冠}(?P<比>{_名}))?' + _價後)
_價們 = [re.compile(f'(?<![\\w-])(?:(?P<n>\\d+) |(?P<冠>(?:{_每}|an?|the|one) ))?(?P<k>{_名}) (?:(?:are|is|were|was)(?: (?:sold|priced))?(?: (?:for|at))?|(?:costs?|pays?|paid|(?:sells?|sold|go|goes) (?:for|at)|priced at|for|at)) {_錢}(?P<各>(?: {_每}| a piece)?)(?![\\w-]|,? (?:for|on) \\d)' + _價後), re.compile(f'{_錢} (?P<冠>(?:for|per) (?:(?:{_每}|an?|the|one) )?)(?P<k>{_名})')]
_個們 = re.compile(f'\\b(?P<n>\\d+) (?:for )?(?:the )?(?P<k>{_名})')
_不歸我 = re.compile('\\b(?:discount\\w*|coupons?|off|free|fees?|tax|tips?|refund\\w*|profits?|twice|double|half|times|percent|average|return\\w*|before|ago|yesterday)\\b(?!-)|%')
_問錢 = re.compile('(?<![\\w-])(?:cost|bill|revenue|fare|payment|price|pays?|paid|spend|spent|dollars|money|much|sales|due|owe)(?![\\w-])')
_幾倍 = {'half': F(1, 2), 'twice': F(2), 'double': F(2), 'triple': F(3), 'one-half': F(1, 2), 'one-third': F(1, 3), 'a third': F(1, 3), 'two-thirds': F(2, 3), 'a quarter': F(1, 4), 'one-quarter': F(1, 4), 'one-fourth': F(1, 4), 'a fourth': F(1, 4), 'one-fifth': F(1, 5), 'a fifth': F(1, 5)}
_倍價 = re.compile(f"(?<![\\w-])(?P<冠>(?:{_每}|an?|the|one) )?(?P<k>{_名}) (?:are|is|costs?|(?:sells?|goes|go) for|(?:is |are )?priced at) (?P<倍>{'|'.join(_幾倍)}|(?P<n>\\d+) times)(?: (?:as (?:much|expensive)(?: as)?|(?:of )?the (?:price|cost)(?: of)?|(?:of )?that(?: price| cost| much)?|of)(?: {_冠}(?P<比>{_名}))?| {_冠}(?P<比二>{_名}))" + '(?=$|§|[,;.]| (?:and|while|whereas|but|or)\\b)')
_成價 = re.compile(f'(?<![\\w-])(?P<冠>(?:{_每}|an?|the|one) )?(?P<k>{_名}) (?:are|is|costs?) (?P<成>{_n})(?:%| percent) (?P<向>cheaper|less expensive|less|more expensive|more)(?: than {_冠}(?P<比>{_名}))?' + '(?=$|§|[,;.]| (?:and|while|whereas|but|or)\\b)')

def _單(w: str) -> str:
    return 'one' if w == 'ones' else 詞形.幹(w) or w

def _數字(句: str) -> str:

    def 換(m):
        v = 數詞.個.get(m[0].lower()) or 數詞.十.get(m[0].lower())
        return str(v) if v and v > 1 else m[0]
    句 = re.sub(f"(?i)(?<![\\w-])({'|'.join(數詞.十)})-({'|'.join((k for k, v in 數詞.個.items() if 0 < v < 10))})(?![\\w-])", lambda m: str(數詞.十[m[1].lower()] + 數詞.個[m[2].lower()]), 句)
    return re.sub('(?<![\\w-])[A-Za-z]+(?![\\w-])', 換, 句)

def _找價(句: str, 全文: str) -> tuple:
    import 補空格
    好們 = []
    for 式 in _價們:
        好 = []
        中 = [*式.finditer(句)]
        for m in 中:
            末, g = (m['k'].split()[-1], m.groupdict())
            if not g.get('冠') and 補空格._性別(m['k'].capitalize()) in ('m', 'f'):
                continue
            if g.get('n') and (not g.get('各')):
                continue
            if g.get('冠') or '-' in 末 or (len(中) > 1 and _是東西(末)) or (_單(末) != 末) or re.search(f"\\b{re.escape(詞形.複數(末) if hasattr(詞形, '複數') else 末 + 's')}\\b", 全文):
                好.append(m)
        好們.append(好)
    好 = max(好們, key=len)
    for m in reversed(好):
        句 = 句[:m.start()] + '§' + 句[m.end():]
    return ([(m['k'], m['p'] or m['q'], m.groupdict().get('n')) for m in 好], 句)

class _種:

    def __init__(self, 名們: list, 全文=''):
        切 = [[_單(w) for w in k.split()] for k in 名們]
        末 = [x[-1] for x in 切 if x[-1] != 'one']
        頭 = {w for w in 末 if 末.count(w) > 1} or ({x[-1] for x in 切 if len(x) > 1 and '-' not in x[-1] and (x[-1] != 'one')} if len(末) < len(切) or any(('-' in w for w in 末)) else set())
        self.頭 = 頭.pop() if len(頭) == 1 else ''
        if not 末 or all(('-' in w for w in 末)):
            for m in _個們.finditer(re.sub(_錢, '§', 全文)):
                if (複 := [w for w in m['k'].split() if _單(w) != w and (not _是人(w))]):
                    self.頭 = _單(複[-1])
                    break
        self.們 = [self.字(k) for k in 名們]
        self.原頭 = next((w for w in re.findall('[a-z]+', 全文) if self.頭 and _單(w) == self.頭 != w), '')

    def 字(self, k: str) -> frozenset:
        return frozenset((_單(w) for w in k.split())) - {'one', self.頭}

    def 哪種(self, k: str):
        字 = self.字(k)
        中 = [i for i, x in enumerate(self.們) if 字 and (字 <= x or x <= 字)]
        return 中[0] if len(中) == 1 else None

    def 說到(self, 句: str) -> list:
        字們 = [_單(w) for w in re.findall('[a-z][a-z-]*', 句.lower())]
        位 = {}
        for i, x in enumerate(self.們):
            別的 = set().union(*(y for j, y in enumerate(self.們) if j != i))
            自己 = [w for w in x if w not in 別的]
            if (處 := [字們.index(w) for w in 自己 if w in 字們]):
                位[i] = min(處)
        return sorted(位, key=位.get)

def _讀(題: str):
    import 補空格
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if not 身 or not re.search('\\$|\\bdollars?\\b', ' '.join(身)):
        return None
    身, 問 = ([_數字(s) for s in 身], re.sub('\\b[A-Z]{2,}\\b', lambda m: m[0].lower(), _數字(問)).rstrip('?. '))
    if (m := re.match('If (.+?), (?=(?:how|what)\\b)', 問)):
        身, 問 = ([*身, m[1]], 問[m.end():])
    身 = [re.sub('\\b\\d+ (?:different )?(?:kinds?|types?|sorts?) of ', '', s) for s in 身]
    if len((兩 := [*_個們.finditer(問)])) == 2 and re.match('(?i)how (?:much|many) more\\b', 問) and re.search('\\bthan \\d', 問) and (len(re.findall('(?<![\\w-])\\d', 問)) == 2):
        名們 = [re.sub(' (?:cost|costs)$', '', x['k']) for x in 兩]
        身, 問 = ([*身, 'There are ' + ' and '.join((f"{x['n']} {k}" for x, k in zip(兩, 名們)))], f'How many more dollars do the {名們[0]} cost than the {名們[1]}')
    if (m := re.search('№(?:, №)*,? and №', _個們.sub('№', re.sub(_錢, '§', 問)))) and '§' not in m.string:
        身, 問 = ([*身, 'There are ' + ' and '.join((x[0] for x in _個們.finditer(問)))], m.string.replace(m[0], 'they'))
    身, 少的 = _只留問的(身, 問)
    if 少的:
        問 = re.sub('\\b(?:do|did) (?!they\\b)[A-Z][a-z]+ and [A-Z][a-z]+ ', 'do they ', 問)
    差, 新身 = ([], [])
    for s in 身:
        s = s.rstrip('. ').lower() if any((式.search(s.lower()) for 式 in (_差價, _倍價, _成價))) else s
        for 式 in (_差價, _倍價, _成價):
            while (m := 式.search(s)):
                g = m.groupdict()
                正 = -1 if g.get('向') in ('cheaper', 'less', 'less expensive') else 1
                變 = ('倍', F(g['n']) if g.get('n') else _幾倍[g['倍']]) if 式 is _倍價 else ('倍', 1 + 正 * F(m['成']) / 100) if 式 is _成價 else ('加', 正 * F(m['p'] or m['q']))
                差.append((m['k'], 變, g['比'] or g.get('比二')))
                s = s[:m.start()] + '§' + s[m.end():]
        新身.append(s)
    身 = 新身
    文 = ' '.join([*身, 問])
    if re.search('(?<![\\w-])\\d', 問) or re.search('(?i)\\b(?:change|left|remain\\w*)\\b', ' '.join(身)) or _不歸我.search(文.lower()) or (len({w for w in re.findall('\\b[A-Z][a-z]+\\b', 文) if 補空格._性別(w) in ('m', 'f')}) > 1):
        return None
    低 = [s.rstrip('. ').lower() for s in 身]
    價, 剩, 幾個的句 = ([], [], [])
    for s in 低:
        這, 餘 = _找價(s, ' '.join(低))
        價 += 這
        幾個的句 += [(s, n) for _, _, n in 這 if n]
        剩.append(餘)
    做的 = {re.search(f'(?:([a-z]+) )?(?:{_冠})?{n} ', s)[1] for s, n in 幾個的句[:1] + [x for x in 幾個的句 if x[0] != 幾個的句[0][0]]} if 幾個的句 else set()
    if len(做的) > 1:
        return None
    if 差 and (not 價):
        return None
    價 += [(k, (變, 比), None) for k, 變, 比 in 差]
    if not 2 <= len(價) <= len(_顏色):
        return None
    種 = _種([k for k, _, _ in 價], ' '.join(低))
    if not all(種.們) or len(set(種.們)) != len(價) or any((a < b for a in 種.們 for b in 種.們)) or (not 差 and all((len(x) == 1 and next(iter(x)) in _顏色 for x in 種.們))):
        return None
    if 差 and (not (價 := _推價(價, 種))):
        return None
    個 = {i: n for i, (_, _, n) in enumerate(價) if n}
    總數, 總價, 身們 = ([], [], [])
    for s in 剩:
        錢們 = [*re.finditer(_錢, s)]
        總價 += [m['p'] or m['q'] for m in 錢們]
        s = re.sub(_錢, '§', s)
        if 錢們 and (not 種.頭):
            s = re.sub(f'(?<![\\w-])(\\d+) ({_名}) and ({_名})', lambda m: f'{m[1]} {_合} ' if {種.哪種(m[2]), 種.哪種(m[3].split()[0])} == set(range(len(價))) else m[0], s)
        數們 = [*_個們.finditer(s)]
        if len(數們) != len(re.findall('(?<![\\w-])\\d', s)):
            return None
        身們.append(any((種.哪種(m['k']) is not None for m in 數們)))
        for m in 數們:
            if (i := 種.哪種(m['k'])) is not None:
                if i in 個:
                    return None
                個[i] = m['n']
            elif 錢們 and (種.頭 and 種.頭 in map(_單, m['k'].split()) or _是人(m['k']) or _合 in m['k'] or (not 種.頭 and (_總稱(_單(m['k'].split()[-1]), 種.們) or _挨著(s, m)))):
                總數.append(m['n'])
            else:
                return None
        餘 = _個們.sub('№', s)
        if 種.說到(餘) or (餘.count('№') > 1 and (not re.search('№(?:, №)*,? and №', 餘))) or len([x for x in 身們 if x]) > 1:
            return None
    if re.search(f'\\b(?:{_每}|daily|weekly|monthly)\\b', ' '.join([*剩, 問.lower()])) or any((not (_是人(m[1] + 's') and m[2]) for m in re.finditer('(?<![\\w-])(?:an?|one) ([a-z-]+)( (?:pay|spend|owe|hand|need|give)\\b)?', 問.lower()))):
        return None
    問什麼 = _問什麼(問, 種)
    if not 問什麼:
        return None
    價 = [p for _, p, _ in 價]
    if len(總價) == 1 and 問什麼[:2] == ('元', '一共') and re.search(f'\\b(?:pays?|paid|paying) with (?:an? )?{_錢} ', ' '.join(低)):
        總價 = []
    if (len(個) == len(價) or (少的 and 個 and (問什麼[:2] == ('元', '一共')))) and (not 總數) and (len(總價) == (問什麼[1] == '剩')):
        return (種, 價, 個, None, (總價 or [None])[0], *問什麼)
    if len(價) == 2 and len(總數) == len(總價) == 1 and (not 個) and (問什麼[:2] in (('張', '其中'), ('元', '其中'), ('張', '多'), ('張', '少'))):
        return (種, 價, {}, 總數[0], 總價[0], *問什麼)
    return None

def _推價(價: list, 種: _種) -> list:
    寫了 = [i for i, (_, p, _) in enumerate(價) if not isinstance(p, tuple)]
    值 = {i: F(價[i][1]) for i in 寫了}
    要 = {i: p for i, (_, p, _) in enumerate(價) if isinstance(p, tuple)}
    while 要:
        動 = False
        for i, ((怎, 多少), 比) in [*要.items()]:
            誰 = 種.哪種(比) if 比 else 寫了[0] if len(寫了) == 1 and i == 1 else None
            if 誰 is None or 誰 == i:
                return []
            if 誰 in 值:
                值[i], 動 = (值[誰] * 多少 if 怎 == '倍' else 值[誰] + 多少, True)
                del 要[i]
        if not 動:
            return []
    if any((v <= 0 or (v * 100).denominator != 1 for v in 值.values())):
        return []
    return [(k, str(值[i]) if 值[i].denominator == 1 else f'{float(值[i]):.2f}', n) for i, (k, _, n) in enumerate(價)]
_買賣 = '(?:(?P<買>buys?|bought|orders?|ordered|purchase[sd]?)|(?P<賣>sells?|sold))'

def _只留問的(身: list, 問: str) -> tuple:
    import 補空格
    筆們, 前 = ([], '')
    for i, s in enumerate(身):
        if not (m := re.match(f'([A-Z][a-z]+) {_買賣} ', s)) or (m[1] not in ('He', 'She') and 補空格._性別(m[1]) not in ('m', 'f')):
            continue
        誰 = 前 if m[1] in ('He', 'She') else m[1]
        前 = 誰
        段們 = re.split(f',? and (?={_買賣} \\d)'.replace('?P<買>', '?:').replace('?P<賣>', '?:'), s[len(m[1]) + 1:].rstrip('. '))
        if not all((re.match(_買賣 + ' ', 段) for 段 in 段們)):
            return (身, False)
        筆們 += [(i, 誰, '買' if (n := re.match(_買賣 + ' ', 段))['買'] else '賣', 段[n.end():]) for 段 in 段們]
    if len({x[1:3] for x in 筆們}) < 2 or not all((re.match('\\d', x[3]) for x in 筆們)):
        return (身, False)
    低 = 問.lower()
    動 = '賣' if re.search('\\b(?:earn|make|collect|receive|take in)\\b', 低) else '買' if re.search('\\b(?:spend|pay|owe)\\b', 低) else ''
    人們 = {x[1] for x in 筆們}
    問的 = {p for p in 人們 if re.search(f'\\b{p}\\b', 問)} or (人們 if len(人們) == 1 or re.search('\\b(?:they|both)\\b', 低) else set())
    留 = [x for x in 筆們 if x[1] in 問的 and x[2] == 動]
    if not 留 or re.search('\\b(?:more|less|than)\\b', 低):
        return (身, False)
    句號們 = {x[0] for x in 筆們}
    併 = f"{留[0][1]} {('buys' if 動 == '買' else 'sells')} {' and '.join((x[3] for x in 留))}."
    return ([併 if i == min(句號們) else s for i, s in enumerate(身) if i == min(句號們) or i not in 句號們], True)
_付的 = [re.compile(f'^(?P<誰>[A-Z][A-Za-z ]*?) (?:pays?|paid|spends?|spent) (?P<錢>\\$\\d+(?:\\.\\d+)?|\\d+ dollars) (?:for|on) (?P<列>\\d+ {_名}(?:, \\d+ {_名})*,? and \\d+ {_名})(?: (?:in total|altogether|in all))?\\.$'), re.compile(f'^(?P<誰>[A-Z][A-Za-z ]*?) (?:buys?|bought|orders?|ordered) (?P<列>\\d+ {_名}(?:, \\d+ {_名})*,? and \\d+ {_名}) for (?:a total of )?(?P<錢>\\$\\d+(?:\\.\\d+)?|\\d+ dollars)(?: (?:in total|altogether|in all))?\\.$')]

def 差價和總價(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    比們 = [i for i, s in enumerate(身) if any((式.search(s.lower().rstrip('. ')) for 式 in (_差價, _倍價, _成價)))]
    if not 比們 or re.search('(?i)\\b(?:change|left|remain\\w*|have|has|had)\\b', 題) or _找價(' '.join(身).lower(), 題.lower())[0]:
        return 題
    新, 改 = ([], 0)
    for i, s in enumerate(身):
        數 = _數字(re.sub('^(?:Together|Altogether|In total|In all), ', '', s))
        if i in 比們:
            s = re.sub('\\b(?:is|are) (?=\\$\\d+(?:\\.\\d+)? (?:cheaper|less|more|extra)\\b)', 'costs ', re.sub('^At [^,]+, (?=an? )', '', s))
            s = re.sub('(\\$\\d+(?:\\.\\d+)?) (?:cheaper|less expensive) than', '\\1 less than', s)
            s = s[:1].upper() + s[1:]
        elif (m := next((m for 式 in _付的 if (m := 式.match(數))), None)):
            s, 改 = (f"{m['列']} cost {m['錢']}.", 改 + 1)
        elif 數 != _數字(s) or re.match('\\d+ [^.]*\\bcosts? ', 數) or re.match('(?:Buying|Purchasing|Ordering|Paying for) ', 數):
            s, 改 = (數, 改 + 1)
        else:
            return 題
        新.append(s)
    return ' '.join([*新, 問]) if 改 == 1 else 題

def _挨著(句: str, m) -> bool:
    前, 後 = (句[:m.start()].rstrip(), 句[m.start():])
    return re.match(f'\\d+ (?:{_名} )??[a-z]+ (?:in all |in total |altogether )?(?:for|totaling|totaled|cost) (?:a total of )?§', 後) is not None or re.search('§ (?:for|on)$', 前) is not None

def _總稱(名: str, 們: list) -> bool:
    from 概念 import 每個帶幾
    return all((len(x) == 1 for x in 們)) and 每個帶幾._總稱(名, tuple((next(iter(x)) for x in 們)))

def _是東西(w: str) -> bool:
    import 文法部件
    return bool(set(文法部件.型別(w)) & {'食物', '飲料', '東西', '衣物', '家具', '容器', '讀物'})

def _是人(k: str) -> bool:
    import 文法部件
    return any(('人' in 文法部件.型別(_單(w)) for w in k.split() if _單(w) != w))
_泛稱 = {'ticket', 'they', 'them', 'everything', 'it', 'trip', 'order', 'item', 'thing', 'purchase', 'all', 'both', 'two', 'these', 'those', 'food', 'group', 'family', 'visit', 'outing', 'bill', 'fruit', 'supply', 'seat', 'admission', 'entry'}

def _問的東西(低: str) -> list:
    冠 = '(?:all )?(?:of )?(?:the |his |her |their |these |those )?'
    低 = re.sub(' (?:in all|in total|altogether|together|combined)$', '', 低.rstrip('? '))
    們 = [m[1] for 式 in (f'\\b(?:do|does|did|will|would) {冠}([a-z, -]+?) cost\\b', f'\\b(?:cost|price) (?:of|for) {冠}([a-z, -]+?)$', f'\\b(?:from|on|for) {冠}([a-z-]+)$') if (m := re.search(式, 低)) and (not re.search('^(?:it|they|this)\\b', m[1]))]
    return [x.split()[-1] for 串 in 們 for x in re.split(',? and |, ', 串) if x.split()]

def _問什麼(問: str, 種: _種):
    import 休息日
    低 = 問.lower()
    說 = 種.說到(低)
    數張 = re.search('\\b(?:how many (?!dollars|cents|more dollars|more money)|(?:number|count) of )', 低) is not None
    if not 數張 and (not _問錢.search(低)) and (not re.search('\\bchange\\b', 低)):
        return None
    量 = '張' if 數張 else '元'
    if re.search('\\b(?:change|left|remain\\w*)\\b', 低):
        return (量, '剩', 說) if 量 == '元' and (not 說) else None
    if re.search(f"\\b(?:{字式('比多少')}|than|beat|exceed\\w*)\\b", 低):
        向 = '多' if re.search('\\b(?:more|beat|exceed\\w*)\\b', 低) else '少' if re.search('\\b(?:fewer|less)\\b', 低) else ''
        return (量, 向, 說) if 向 and len(說) == len(種.們) == 2 else None
    if any((休息日.第幾天(w) is not None for w in _問的東西(低))):
        return None
    別的 = [w for w in _問的東西(低) if _單(w) not in {種.頭, *_泛稱} and (not 種.說到(w)) and (not _總稱(_單(w), 種.們))]
    if 別的 and 說 and (not 數張):
        raise 分不清(f'題目沒說 {別的[0]} 多少錢')
    if len(說) == 1:
        return None if 量 == '張' and _問錢.search(低) else (量, '其中', 說)
    if 別的:
        raise 分不清(f'題目沒說 {別的[0]} 多少錢')
    if 說 or (量 == '元' and 種.頭 and re.search(f'\\bhow many {種.原頭}\\b', 低)):
        return None
    if 量 == '張' and (not (種.頭 and 種.頭 in [_單(w) for w in re.findall('[a-z]+', 低)] or _總稱(_單((re.findall('how many ([a-z]+)', 低) or [''])[0]), 種.們))):
        return None
    return (量, '一共', [])

def 沒說過的東西(題: str) -> str:
    _讀(題)
    return 題

def 換(題: str) -> tuple:
    from 概念 import 買單
    if len({m['誰'] for m in re.finditer(f"\\b(?P<誰>[A-Z][a-z]+) (?:{買單.字表()['買']}|{買單.字表()['付']})\\b", 題) if m['誰'] not in ('He', 'She', 'They')}) > 1:
        return (題, {})
    if 買單.說那幾個一共(題):
        return (題, {})
    try:
        r = _讀(題)
    except 分不清:
        r = None
    if not r:
        return (題, {})
    種, 價, 個, 總數, 總價, 量, 什麼, 哪 = r
    色 = [c for c in _顏色 if not re.search(f'(?i)\\b{c}\\b', 題)][:len(價)]
    if len(色) < len(價):
        return (題, {})
    頭, 回 = ('tickets', {})
    if 種.原頭 and 種.原頭 != 頭:
        回 = {'tickets': 種.原頭, 'ticket': 種.頭}
    元 = 'dollars'
    if 總數 and any(('.' in x for x in (*價, 總價))):
        if 量 == '元':
            return (題, {})
        元, 價, 總價 = ('cents', [str(int(F(p) * 100)) for p in 價], str(int(F(總價) * 100)))
    單價 = [f'{c.capitalize()} {頭} cost {p} {元} each.' for c, p in zip(色, 價)]
    的 = [f'{色[k]} {頭}' for k in 哪]
    if 總數:
        問 = {('張', '其中'): 'How many {0} were sold?', ('元', '其中'): 'How many dollars do the {0} cost in total?', ('張', '多'): 'How many more {0} than {1} were sold?', ('張', '少'): 'How many more {1} than {0} were sold?'}[量, 什麼]
        句 = [*單價, f'{總數} {頭} were sold for {總價} {元} altogether.', 問.format(*的)]
    elif 量 == '張':
        列 = [f'{個[i]} {色[i]} {頭}' for i in range(len(價))]
        句 = [f"There are {', '.join(列[:-1])} and {列[-1]}.", {'一共': 'How many {2} are there in total?', '其中': 'How many {0} are there?', '多': 'How many more {0} than {1} are there?', '少': 'How many fewer {0} than {1} are there?'}[什麼].format(*(的 + ['', ''])[:2], 頭)]
    elif 什麼 in ('多', '少'):
        if 什麼 == '少':
            哪 = 哪[::-1]
        句 = [*單價, f'There are {個[0]} {色[0]} {頭} and {個[1]} {色[1]} {頭}.', f'How many more dollars do the {個[哪[0]]} {色[哪[0]]} {頭} cost than the {個[哪[1]]} {色[哪[1]]} {頭}?']
    else:
        import 補空格
        誰 = next((w for w in re.findall('\\b[A-Z][a-z]+\\b', 題) if 補空格._性別(w) in ('m', 'f')), '')
        if not 誰:
            誰 = 'Leo'
            回['Leo'] = 'They'
        句 = [f'{誰} has {總價} dollars.'] if 什麼 == '剩' else []
        句 += [f'{誰} buys {個[i]} {色[i]} {頭} for {價[i]} dollars each.' for i in 哪 or sorted(個)]
        句.append(f'How many dollars does {誰} have left?' if 什麼 == '剩' else f'How many dollars does {誰} spend in total?')
    for c, x in zip(色, 種.們):
        寫的 = {}
        for w in re.findall('[A-Za-z][A-Za-z-]*', 題):
            if _單(w.lower()) in x:
                寫的.setdefault(_單(w.lower()), w if w.isupper() else w.lower())
        名 = ' '.join(寫的.values())
        回 |= {c: 名, c.capitalize(): 名[:1].upper() + 名[1:]}
    return (' '.join(句), 回)
