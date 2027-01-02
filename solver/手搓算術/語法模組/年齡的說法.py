# -*- coding: utf-8 -*-
import re
from collections import namedtuple
from functools import lru_cache
import 數詞
import 題文正規
_件 = namedtuple('_件', '種 甲 乙 數 時')
_個 = f"\\b(?:\\d+|{'|'.join(sorted(數詞.整數詞(百=False, 打=False), key=len, reverse=True))})\\b"
_角 = "(?:(?:his|her|their|the|a|an|our|[A-Z][a-z]+'s) )?(?:own |older |younger |oldest |youngest |little |big |elder )?(?!(?:is|was|are|were|will|and|who|which|that|than|as|in|when|of|years?)\\b)[a-z]+(?: (?!(?:is|was|are|were|will|and|who|which|that|than|as|in|when|of|years?|ago|now|then|today|times|old|older|younger|be|born|just|already|turned)\\b)[a-z]+)?(?: [A-Z][a-z]+)?"
_人 = f'(?:(?:(?:Mr|Mrs|Ms|Dr)\\.? )?[A-Z][a-z]+(?: [A-Z][a-z]+)?|{_角})'
_今 = '(?:right now|now|today|currently|at present|this year|at the moment|at this point|at this time|at the present time|presently|as of now)'
_時 = f'(?:{_個} years? ago|(?:in|after) {_個} (?:more )?years?|{_個} years? (?:from now|later)|last year|next year|{_今})'
_是 = '(?:is|was|are|were|will be|turned|just turned|turns)(?: now| currently| already)?(?: (?:considered|said|known|thought|believed|reported)(?: (?:to be|as))?)?'
_倍 = f'(?:(?P<倍>{_個}) times|(?P<兩>twice|half|double))'
_尾 = f'(?: (?:is|was|will be|are|were))?(?: (?:then|{_今}))?'
_樣 = [(種, re.compile(樣)) for 種, 樣 in (('一大一小', f'one(?: of them)? is (?P<差>{_個}) years (?P<向>older|younger) than the other(?: one)?'), ('倍差', f'(?P<甲>{_人}) {_是} {_倍} as old as (?P<乙>{_人}) and (?P<差>{_個}) years (?P<向>older|younger) than (?P<丙>{_人}){_尾}'), ('倍再差', f"(?P<甲>{_人})'s age {_是} (?P<差>{_個})(?: years?)? (?P<向>more|less|older|younger) than {_倍} (?P<乙>{_人})(?:'s)? age"), ('倍再差', f"(?P<甲>{_人}) {_是} (?P<差>{_個})(?: years?)? (?P<向>older|younger|more|less) than {_倍} (?P<乙>{_人})(?:'s)? age"), ('倍再差', f"(?P<甲>{_人})(?:'s age)? {_是} {_倍} (?:(?P<乙>{_人}?)(?:'s)? age|as old as (?P<丁>{_人}?)),? (?P<向>plus|minus) (?P<差>{_個})(?: years?)?"), ('幾倍', f'(?P<甲>{_人}) {_是} {_倍} (?:as old as|the age of) (?P<乙>{_人}?){_尾}'), ('幾倍', f"(?P<甲>{_人}) {_是} {_倍} (?P<乙>{_人}?)'s age"), ('幾倍', f'(?P<甲>{_人}) {_是} {_倍} (?P<乙>his|her) (?:current |present )?age'), ('差', f'(?P<甲>{_人}) {_是} (?P<差>{_個}) years? (?P<向>older|younger|senior|junior)(?: (?:than|to) (?P<乙>{_人}?){_尾})?'), ('差', f'(?P<甲>{_人}) was born (?P<差>{_個}) years? (?P<先後>before|after) (?P<乙>{_人})(?P<向>)'), ('差', f"(?P<乙>{_人})'s age is exceeded by (?:(?P<甲>{_人})'s age by (?P<差>{_個})(?: years?)?)(?P<向>)"), ('差', f"(?P<乙>{_人})(?:'s age)? is (?:exceeded|surpassed)(?: in age)? by (?P<差>{_個}) years? by (?P<甲>{_人})(?:'s age)?(?P<向>)"), ('差', f'(?P<乙>{_人}) is (?:exceeded|surpassed) in age by (?P<甲>{_人}) by (?P<差>{_個}) years?(?P<向>)'), ('差', f'(?P<甲>{_人}) (?:exceeds|surpasses) (?P<乙>{_人}) in age by (?P<差>{_個}) years?(?P<向>)'), ('差', f"(?P<甲>{_人}) (?:has|has reached|is at) an age (?P<差>{_個}) years (?P<向>greater|more|higher|less|lower) than (?P<乙>{_人})(?:'s(?: age)?)?"), ('差', f"(?P<甲>{_人})'s age exceeds (?P<乙>{_人})'s age by (?P<差>{_個})(?: years?)?(?P<向>)"), ('差', f'(?P<甲>{_人}) {_是} (?P<差>{_個})(?: years old)? when (?P<乙>{_人}) was born(?P<向>)'), ('差', f'(?:when|the year) (?P<乙>{_人}) was born,? (?P<甲>{_人}) was (?:already )?(?P<差>{_個})(?: years old)?(?P<向>)'), ('誰大', f'(?P<甲>{_人}) {_是} (?P<向>older|younger)(?: than (?P<乙>{_人}?))?'), ('幾歲', f'(?P<甲>{_人}?) (?:has reached|had reached|reached|has|had|is at|was at) (?:the|an) age of (?P<數>{_個})(?: years?)?'), ('幾歲', f"(?P<甲>{_人}?)'s age is (?:given|recorded|listed|stated) as (?P<數>{_個})(?: years?)?"), ('幾歲', f"(?P<甲>{_人}?)(?:'s age)? {_是} (?:aged |at the age of )?(?P<數>{_個})(?: years? old| years? of age)?"), ('合計', f'(?:(?:the|their) )?(?:sum|total|combined age|total age|combined ages|sum total)(?: of (?P<們>.+?))?(?: right now| now)? (?:is|was|will be|equals|adds up to|comes to) (?P<數>{_個})(?: years(?: old)?)?'), ('合計', f"(?:together,? )?(?P<們>their ages|the ages of .+?|the two ages|the ages|.+?'s ages?|.+? together)(?: together| combined)? (?:add up to|sum to|sum up to|total|make|add to|are|have a sum of|come to)(?: a total of)? (?P<數>{_個})(?: years)?"), ('合計', f'(?:together,? )?(?P<們>they|(?:the )?(?:{_個} )?[a-z]+|.+? and .+?) have a (?:combined|total) age of (?P<數>{_個})(?: years)?'), ('一群', f'(?P<們>.+?) are(?: {_今})? (?P<串>{_個}(?:, {_個})*,? and {_個})(?: years old)?(?:,? respectively)?'))]
_問 = [(種, re.compile(樣)) for 種, 樣 in (('幾年', f"(?:(?:in|after) )?how many (?:more )?years(?: from now)? (?P<向>will) (?P<甲>{_人}) be (?:exactly )?(?:{_倍} (?:as old as (?P<乙>{_人})|(?P<丁>his|her|{_人})(?:'s)? age)|(?P<數>{_個})(?: years old)?)"), ('幾年', f"how many years ago (?P<向>was) (?P<甲>{_人}) (?:exactly )?(?:{_倍} (?:as old as (?P<乙>{_人})|(?P<丁>his|her|{_人})(?:'s)? age)|(?P<數>{_個})(?: years old)?)"), ('幾年', f"(?:(?:in|after) )?how many (?:more )?years(?: (?:are there|is it|will it be|are left|must pass|will pass|have to pass))? (?P<向>until|till|before) (?P<甲>{_人}) (?:is|turns|reaches|will be) (?:(?P<數>{_個})(?: years old)?|{_倍} (?:as old as (?P<乙>{_人})|(?P<丁>his|her|{_人})(?:'s)? age))"), ('差幾歲', 'how many years apart (?:will|were) their ages(?: be)?'), ('出生時', f'how old was (?P<甲>{_人}) when (?P<乙>{_人}) was born'), ('幾歲', f'how (?:many years )?old (?:is|was|will) (?P<甲>{_人}?)(?: be)?'), ('幾歲', f'what age (?:has|will) (?P<甲>{_人}?)(?: have)? reached'), ('幾歲', f'what age (?:is|was|will) (?P<甲>{_人}?)(?: be| reach| turn)?'), ('幾歲', f"what (?:is|was|will be) (?P<甲>{_人})'s (?:current |present )?age"), ('幾歲', f'what (?:is|was|will be) the (?:current |present )?age of (?P<甲>{_人})'), ('差幾歲', f'how (?:much|many years) (?P<向>older|younger) (?:is|was|will) (?P<甲>{_人}?)(?: be)?(?: than (?P<乙>{_人}?))?(?: be)?'), ('差幾歲', '(?:by )?how (?:many years|much) (?:do|did|will) their ages differ(?: by)?|how many years apart (?:are|were) (?:they|their ages)|what (?:is|was) the age (?:gap|difference)(?: between them)?'), ('差幾歲', 'what (?:is|was|will be) the (?:age )?difference (?:between|in|of) their ages'), ('合計', 'what (?:is|was|will be|will|would) (?:the|their) (?:sum|total|combined age|total age|combined ages)(?: of (?:all (?:\\w+ )?(?:of )?)?(?P<們>.+?))?(?: be)?'), ('合計', 'what (?:do|did|will) (?P<們>their ages) (?:add up to|sum to|total)'), ('合計', 'what (?:is|was|will be|will) the (?:sum|total) of all (?:\\w+ )?of (?P<們>their ages)(?: be)?'))]
差的字, _合字 = ({'differ', 'differs', 'differed', 'difference', 'apart', 'gap'}, {'combined', 'together', 'altogether', 'total', 'totals', 'sum', 'add', 'adds'})
_陪字 = {'age', 'ages', 'old', 'year', 'years', 'in', 'is', 'was', 'are', 'were', 'be', 'will', 'by', 'the', 'of', 'between', 'them', 'their', 'there', 'they', 'that', 'a', 'an', 'and', 'two', 's', 'to', 'up', 'have', 'has'}
_中間人 = 'Zoe'
_替 = {'twice': '2', 'double': '2', 'half': '1/2'}
_假名 = ('Ann', 'Ben', 'Tom', 'Mia', 'Sam', 'Leo')

def _數(字: str) -> str:
    字 = 字.lower()
    return _替.get(字) or (字 if 字.isdigit() else str({**數詞.個, **數詞.十}.get(字, '')))

def _拿時候(句: str) -> tuple:
    時, 剩 = ([], 句)
    for m in re.finditer(f'(?i)(?:^{_時},? |,? {_時}(?=$|,))', 句):
        時.append({'last year': '1 year ago', 'next year': 'in 1 year'}.get((字 := m[0].strip(' ,').lower()), 字))
        剩 = 剩.replace(m[0], '' if m.start() == 0 else ' ', 1).strip()
    數們 = {('前' if 'ago' in w else '後', _數(re.search(_個, w)[0])) for w in 時 if not re.fullmatch(_今, w)}
    if len(數們) > 1 or (數們 and len(時) > 1):
        return None
    return (剩.strip(' ,'), next(iter(數們), ''))

class _本:

    def __init__(self):
        self.們, self.別名, self.主角, self.誰的 = ([], {}, '', {})

    def 人(self, 字: str) -> str:
        字 = 字.strip()
        if 字.lower() in ('he', 'she', 'it', 'him', 'her'):
            return self.代(字.lower())
        if 字.lower() in ('they', 'their', 'them', 'one', 'the other', 'which', 'that', 'this', 'who', 'there', 'what') or 字.split()[-1].lower() in ('age', 'ages', 'sum', 'total') or re.fullmatch(_個, 字.lower()):
            return ''
        詞們 = 字.split()
        大 = [w for w in 詞們 if w[:1].isupper() and (not w.endswith("'s")) and (w not in ('The', 'A', 'An', 'His', 'Her', 'Their', 'Our'))]
        if 大:
            名 = ' '.join((w for w in 大 if not re.fullmatch('(?:Mr|Mrs|Ms|Dr)\\.?', w))) or 大[0]
            if (小 := [w for w in 詞們 if w.islower() and w not in ('his', 'her', 'their', 'the', 'a', 'an', 'our')]):
                self.別名[' '.join(小)] = 名
            名 = next((x for x in self.們 if x.split()[-1] == 名.split()[-1]), 名)
        else:
            角 = ' '.join((w for w in 詞們 if w.lower() not in ('his', 'her', 'their', 'the', 'a', 'an', 'our', 'own') and (not w.endswith("'s"))))
            名 = self.別名.get(角) or 'the ' + 角
            主 = next((w.lower() for w in 詞們[:1] if w.lower() in ('his', 'her') or w.endswith("'s")), '')
            if not self.別名.get(角) and len((同 := [x for x in self.們 if x.startswith('the ') and (x.endswith(' ' + 角) or 角.endswith(x[3:]))])) == 1:
                名 = 同[0]
            舊主 = self.誰的.setdefault(角, 主) if 主 else ''
            if 舊主 != 主 and (舊主 in ('his', 'her')) == (主 in ('his', 'her')):
                return ''
        return 名

    def 代(self, 字: str, 問=False) -> str:
        from 補空格 import _性別
        要 = {'he': 'm', 'him': 'm', 'she': 'f', 'her': 'f'}.get(字, '')
        別 = {p: next((v for w in p.split() if (v := _性別(w))), '') for p in self.們}
        定 = [p for p in self.們 if 要 and 別[p] == 要]
        if 問 and len(定) == 1:
            return 定[0]
        return self.主角 if self.主角 and 別.get(self.主角, '') in ('', 要) or not 要 else ''

    def 提(self, 字: str) -> str:
        名 = self.人(字)
        if 名 and 名 not in self.們:
            self.們.append(名)
        return 名

def _切小句(句: str) -> list:
    句 = re.sub(', (?:a|an|the|our|his|her) [a-z ]+,(?= (?:is|was|will|turned))', '', 句.strip().rstrip('.!'))
    句 = re.sub('^Among [A-Za-z ]+, (?=[A-Z])|(?<=[a-z]) (?:that|who) (?!(?:is|was|turned|just)\\b)[A-Za-z ]+?(?= (?:is|was|will be) )|(?<=[a-z]) (?:in|beside|by|near|at|behind) (?:it|(?:the|a|her|his) [a-z]+)(?= (?:is|was|will be) )', '', 句)
    句 = re.sub(f'(?i)^(?:back )?when ({_人}) was ({_個}), which was ({_個}) years ago, ', '\\3 years ago \\1 was \\2; \\3 years ago ', 句)
    句 = re.sub(f', which makes it (?={_倍} as old)', '; it is ', 句)
    句 = re.sub('\\bjust celebrated (?:his|her|its) (\\d+)(?:st|nd|rd|th) birthday', 'is \\1', 句)
    句 = re.sub(f'^({_人} and {_人}) have ages that (.+?) and (.+)$', '\\1 have ages that \\2; \\1 have ages that \\3', 句)
    句 = re.sub(f'^(?:together, )?({_人}) and ({_人}) have ages that (add up to|total) ({_個})(?: years)?', "\\1's and \\2's ages \\3 \\4", 句, flags=re.I)
    if (m := re.fullmatch(f'(.+), who turned ({_個}) ({_個}) years ago, has an? ([a-z ]+?) who was born when (.+?) was ({_個})', 句)):
        return [f'{m[3]} years ago, {m[1]} was {m[2]}', f'{m[5]} was {m[6]} when the {m[4]} was born']
    句 = re.sub(f'^({_人}) ({_是} {_個}(?: years old)?),? and (?=(?:is )?(?:older|younger) than )(?:is )?', '\\1 \\2; \\1 is ', 句)
    句 = re.sub(f"({_人}) is (?:one |a |1 )({'|'.join((w for w in 數詞.分母字 if not w.endswith('s')))}) as old as ({_人})", lambda m: f'{m[3]} is {數詞.分母字[m[2]]} times as old as {m[1]}', 句)
    句 = re.sub('\\btheir (?:current|present) ages\\b', 'their ages', 句)
    句 = re.sub(f'^((?:A|An|The) [a-z]+|{_人}) is ({_個}) and ({_人}) ({_個})$', '\\1 is \\2; \\3 is \\4', 句)
    句 = re.sub(f'\\b((?:older|younger) than|as old as) (his|her|the|an?) ({_個})-year-old ([a-z]+)$', '\\1 \\2 \\4; the \\4 is \\3', 句)
    出 = []
    while (m := re.search(f',? who (?P<事>(?:is|was|just turned|turned) (?:{_今} )?{_個}(?: years old)?(?: {_時})?)(?:,|$)', 句)):
        前 = 句[:m.start()]
        人 = re.search(f'({_人})$', 前)
        if not 人:
            return []
        出.append(f"{人[1]} {m['事']}")
        句 = (前 + 句[m.end():]).strip(' ,')
    們 = re.split(f'(?:;|,? while|,? but|, and|,)(?= (?:{_人}|together,?|the sum|the total|their|one|in {_個} years,?|{_個} years ago,?|today|now)\\b[^,]* (?:is|was|are|will be|turned|add|total|have|sum)\\b)|(?<=\\d) and (?={_人} (?:is|was) {_個}\\b)|(?<= old) and (?={_人} (?:is|was) {_個}\\b)| and (?=their ages )', 句)
    if len(們) > 1 and re.match(f'(?i)(?:{_時}|when .+ was born)$', 們[0].strip()):
        們 = [f'{們[0].strip()}, {們[1].strip()}', *們[2:]]
    if len(們) > 1 and (那時 := re.match(f'(?i)({_個} years? ago),? ', 們[0].strip())):
        們 = [們[0], *(f'{那時[1]}, {x.strip()}' if re.match(f'{_人} was {_個}', x.strip()) and (not re.search(f'(?i){_時}', x)) else x for x in 們[1:])]
    return 出 + [x.strip(' ,') for x in 們]

def _讀(句: str, 本: _本) -> list:
    if not (拿 := _拿時候(句)):
        return []
    剩, 時 = 拿
    for 種, 樣 in _樣:
        m = re.fullmatch(樣.pattern, 剩, re.I if 種 in ('合計',) or 剩[:4].lower() in ('when', 'the ') else 0) or re.fullmatch(樣.pattern, 剩[:1].lower() + 剩[1:])
        if not m:
            continue
        g = m.groupdict()
        if 種 == '合計':
            return [_件('合計', _誰們(g['們'], 本), '', _數(g['數']), 時)] if _誰們(g['們'], 本) is not None else []
        if 種 == '一群':
            數們 = re.findall(_個, g['串'])
            名們 = _名們(g['們'], len(數們), 本)
            return [_件('幾歲', 名, '', _數(n), 時) for 名, n in zip(名們, 數們)]
        if 種 == '一大一小':
            群 = _群名(本.句們)
            甲, 乙 = (本.提(f'the older {群}'), 本.提(f'the younger {群}'))
            return [_件('大', 甲, 乙, _數(g['差']), 時)] if 群 and 本.兩個 else []
        甲 = 本.提(g['甲'])
        if 種 == '倍再差':
            乙 = 本.提({'his': 'he'}.get((字 := (g['乙'] or g['丁'] if '丁' in g else g['乙'])), 字))
            向 = '小' if g['向'] in ('younger', 'less', 'minus') else '大'
            if not 甲 or not 乙 or 甲 == 乙 or (not 時 and re.search('\\b(?:was|will be)\\b', 剩)):
                return []
            return [_件('倍再' + 向, 甲, 乙, f"{_數(g['倍'] or g['兩'])} {_數(g['差'])}", 時)]
        if 種 == '誰大' and (not g['乙']):
            g['乙'] = next((x for x in 本.們 if x != 甲), None) if len(本.們) == 2 else None
            if not g['乙']:
                return []
        乙 = 本.提({'his': 'he'}.get(g['乙'] or 'he', g['乙'] or 'he')) if '乙' in g else ''
        if not 甲 or ('乙' in g and (not 乙 or 甲 == 乙)):
            return []
        if not re.match('(?i)(?:his|her|their) ', g['甲']):
            本.主角 = 甲
        if 種 == '誰大':
            return [_件('誰大', *((甲, 乙) if g['向'] == 'older' else (乙, 甲)), '-', '')]
        if 種 == '幾歲':
            過 = re.search('\\b(?:was|were)\\b', 剩)
            return [_件('幾歲', 甲, '', _數(g['數']), 時)] if 時 or not 過 else []
        出, 現 = ([], re.search(f'(?<!^)\\b(?:as|than) .+ is(?: {_今})?$', 剩))
        if 種 in ('倍差', '幾倍', '差') and g['向' if 種 == '差' else '甲'] and (時 and (not re.search('\\b(?:was|will be)\\b(?=.* (?:as|than) )', 剩)) or (時 and 現) or (not 時 and re.search('\\b(?:was|will be)\\b', 剩))):
            return []
        if 種 in ('倍差', '幾倍'):
            出.append(_件('幾倍', 甲, 乙, _數(g['倍'] or g['兩']), 時))
        if 種 in ('倍差', '差'):
            if 種 == '倍差' and 本.人(g['丙']) != 乙:
                return []
            出.append(_件('小' if g['向'] in ('younger', 'junior', 'less', 'lower') or g.get('先後') == 'after' else '大', 甲, 乙, _數(g['差']), 時 if g['向'] else ''))
        return 出
    return _兩人一個數(剩, 時, 本)

def _兩人一個數(句: str, 時, 本) -> list:
    數們 = [m[0] for m in re.finditer(_個, re.sub('(?i)\\b(?:the |these |those )?two\\b(?! years?\\b)', 'both', 句), re.I)]
    字們 = set(re.findall('[a-z]+', re.sub(_個, ' ', 句.lower())))
    if len(數們) != 1 or bool(字們 & 差的字) == bool(字們 & _合字) or (not 字們 & {'age', 'ages', 'old', 'apart'}):
        return []
    人們 = [x for x in re.findall('\\b[A-Z][a-z]+', 句) if x.lower() not in _陪字 | 差的字 | _合字 | {*數詞.整數詞()}]
    角 = re.search(f"(?i)\\b((?:the|a|his|her) [a-z]+)(?:'s)?(?: ages?)? and ((?:(?:the|a|his|her) )?[a-z]+)\\b", 句) if not 人們 else None
    if 角:
        人們 = [角[1], 角[2] if ' ' in 角[2] else 'the ' + 角[2]]
    群 = _群名(本.句們)
    if 字們 - _陪字 - 差的字 - _合字 - {w for x in 人們 for w in x.lower().split()} - {群, 群 + 's'} or len(人們) not in (0, 2):
        return []
    誰 = tuple((本.提(x) for x in 人們))
    if not all(誰) or len({*誰}) != len(誰):
        return []
    if 字們 & _合字:
        return [_件('合計', 誰, '', _數(數們[0]), 時)]
    if not 誰 and 群 and 本.兩個 and (not 本.們):
        return [_件('大', 本.提(f'the older {群}'), 本.提(f'the younger {群}'), _數(數們[0]), '')]
    return [_件('差', 誰, '', _數(數們[0]), '')]

def _補上誰大(件們: list, 們: list) -> list:
    差 = [件 for 件 in 件們 if 件.種 == '差']
    比 = {(件.甲, 件.乙) for 件 in 件們 if 件.種 in ('誰大', '大', '倍再大')} | {(件.甲, 件.乙) if 件.數 != '1/2' else (件.乙, 件.甲) for 件 in 件們 if 件.種 == '幾倍' and 件.數 != '1'}
    if not 差 and (not any((件.種 == '誰大' for 件 in 件們))):
        return 件們
    出 = [件 for 件 in 件們 if 件.種 not in ('差', '誰大')]
    for 件 in 差:
        一對 = 件.甲 or tuple(們)
        對 = [x for x in 比 if {*x} == {*一對}]
        if len(一對) != 2 or len(對) != 1:
            return []
        出.append(_件('大', *對[0], 件.數, ''))
    return 出 if 差 else []

def _誰們(字, 本) -> 'tuple | None':
    if not 字 or re.fullmatch('(?i)(?:their|the|the two|all (?:their|the))(?: ages)?|they|(?:the )?(?:\\w+ )?[a-z]+', 字.strip()):
        return ()
    字 = re.sub("(?i)^the ages of |(?:'s)? ages?$| together$", '', 字.strip())
    們 = [本.提(re.sub("'s?$", '', x.strip())) for x in re.split(',? and |, ', 字)]
    return tuple(們) if len(們) > 1 and all(們) else None

def _群名(句們: list) -> str:
    import 詞形
    m = re.search('(?i)\\b(?:two|2) ([a-z]+)\\b', ' '.join(句們))
    return 詞形.幹(m[1].lower()) or '' if m else ''

def _名們(字: str, 幾: int, 本) -> list:
    們 = re.split(',? and |, ', 字.strip())
    if len(們) == 幾 and all((x[:1].isupper() for x in 們)):
        return [本.提(x) for x in 們]
    m = re.fullmatch(f'(?i)(?:the |his |her )?({_個}) (?:[a-z]+ )?[a-z]+', 字.strip())
    if not m or _數(m[1]) != str(幾) or 幾 > len(_假名) or 本.們:
        return []
    可用 = [名 for 名 in _假名 if 名.lower() not in 本.原詞]
    return [本.提(x) for x in 可用[:幾]] if len(可用) >= 幾 else []

def _一次讀(件) -> bool:
    return 件.種 == '倍再大' and 件.數.split()[0] == '2'

def _寫(件) -> str:
    頭 = '' if not 件.時 else f"{件.時[1]} year{'s' * (件.時[1] != '1')} ago, " if 件.時[0] == '前' else f"In {件.時[1]} year{'s' * (件.時[1] != '1')}, "
    是 = 'is' if not 件.時 else 'was' if 件.時[0] == '前' else 'will be'
    大 = lambda s: s[:1].upper() + s[1:]
    if 件.種.startswith('倍再'):
        幾倍, 差 = 件.數.split()
        差字 = f"{差} year{'s' * (差 != '1')}"
        if _一次讀(件):
            return 大(f"{頭}{件.甲} {是} {差字} older than twice {件.乙}'s age") + '.'
        return 大(f"{頭}{_中間人} {是} {('twice' if 幾倍 == '2' else 幾倍 + ' times')} as old as {件.乙}") + '. ' + 大(f"{頭}{件.甲} {是} {差字} {('older' if 件.種 == '倍再大' else 'younger')} than {_中間人}") + '.'
    倍 = {'1/2': 'half', '2': 'twice'}.get(件.數, f'{件.數} times')
    句 = {'幾歲': f'{件.甲} {是} {件.數} years old', '幾倍': f'{件.甲} {是} {倍} as old as {件.乙}', '大': f'{件.甲} {是} {件.數} years older than {件.乙}', '小': f'{件.甲} {是} {件.數} years younger than {件.乙}', '合計': f"the total age of {', '.join(件.甲[:-1])} and {件.甲[-1]} {是} {件.數}" if 件.甲 and 是 == 'is' and all((x[:1].isupper() for x in 件.甲)) else f'the sum of their ages {是} {件.數}'}[件.種]
    return 大(頭 + 句 if 頭 else 句) + '.'

@lru_cache(None)
def _一胎幾個(字: str) -> int:
    import 數詞
    from 詞網帳 import wn
    m = next((m for s in wn.synsets(字.lower(), 'n') if (m := re.search('\\bof ([a-z]+) (?:offspring|children) born at the same time', s.definition()))), None)
    return int(數詞.整數詞().get(m[1], 0)) if m else 0

def _雙胞(句: str) -> str:
    import 基本
    import 螺旋語 as 語
    if not any((_一胎幾個(w) for w in re.findall('[a-z]+', 句))):
        return 句
    行們 = 基本.讀(句)
    詞們 = {d['號']: d for d in 語.取欄(行們, '詞')}
    角們 = 語.取欄(行們, '角')
    樣 = [詞們[r['誰']] for r in 角們 if r['角色'] == '樣' and r['誰'] in 詞們]
    主 = [詞們[r['誰']]['原字'] for r in 角們 if r['角色'] == '主' and r['誰'] in 詞們]
    胎 = next((n for d in 樣 for w in [d['原形'], *(m['修'] for m in 語.取欄(行們, '修') if m['號'] == d['號'])] if (n := _一胎幾個(w))), 0)
    if not 胎 or len(主) != 胎 or (not all((x[:1].isupper() for x in 主))) or any((d['情形'] == '沒做' for d in 語.取欄(行們, '動'))) or (len(語.取欄(行們, '動')) != 1):
        return 句
    return f"{', '.join(主[:-1])} and {主[-1]} are the same age."

def _群說的(句: str):
    import 詞形
    import 螺旋語 as 語
    import 基本
    if not (拿 := _拿時候(re.sub('(?i)\\bago\\b', 'ago', 句.rstrip('.?!')))):
        return None
    剩, 時 = 拿
    行們 = 基本.讀(剩[:1].upper() + 剩[1:] + 句[-1])
    詞們, 數們 = (語.取欄(行們, '詞'), 語.取欄(行們, '數'))
    角們, 字們 = (語.取欄(行們, '角'), {d['原字'].lower() for d in 語.取欄(行們, '字')})
    齡 = {d['號'] for d in 詞們 if d['原形'] in ('age', 'year', 'sum', 'total')}
    人們 = [d for d in 詞們 if d['號'] not in 齡]
    胎 = next((n for d in 人們 if (n := _一胎幾個(d['原形']))), 0)
    if 胎:
        人們 = [d for d in 人們 if _一胎幾個(d['原形'])]
    if any((d['型別'] not in ('人', '動物', '植物', '不明') for d in 人們)) or len({d['號'] for d in 語.取欄(行們, '動')}) != 1:
        return None
    名們 = [d['原字'] for d in 人們 if d['原字'][:1].isupper() and d['單複'] == '單']
    一人 = 名們[0] if len(人們) == len(名們) == 1 else ''
    if 人們 and (len(名們) != len(人們) or len(名們) < 2) and (len(人們) > 1 or 名們) and (not 一人):
        return None
    群 = '' if 一人 else tuple(名們) or (詞形.幹(人們[0]['原字'].lower()) if 人們 else '')
    每 = {w for d in 語.取欄(行們, '用處') if d['哪種'] in ('每一個', '全部') for w in [d['原字'].lower()]}
    其中一個 = bool(一人) or (not 名們 and (any((d['值'] == '1' and d['原字'].lower() == 'one' for d in 數們)) or any((d['哪種'] == '其餘' for d in 語.取欄(行們, '用處')))))
    if 人們 and (not 名們) and (人們[0]['單複'] != '多') and ('each' not in 每) and (not 其中一個):
        return None
    算 = [d for d in 數們 if re.fullmatch('\\d+|x', d['值']) and d['原字'].lower() not in ('a', 'an', 'the')]
    if 其中一個:
        值們 = [d['值'] for d in 算 if not (d['值'] == '1' and d['原字'].lower() == 'one')]
        return {'群': 群, '幾': 0, '說': '一個', '名': 一人, '數': 值們[0], '時': 0 if not 時 else int(時[1] or 0) * (-1 if 時[0] == '前' else 1)} if len(值們) == 1 and (not 時 or 時[1]) else None
    幾們 = [int(d['值']) for d in 算 if 人們 and d['跟'] == 人們[0]['號'] and (d['值'] != 'x')]
    值們 = [d['值'] for d in 算 if not (人們 and d['跟'] == 人們[0]['號'])]
    幾 = len(名們) or (幾們 or [胎 or (2 if 'both' in 每 else 0)])[0]
    合 = any((d['角色'] == '共' for d in 角們)) or any((d['修'].lower() in ('combined', 'total') and d['號'] in 齡 for d in 語.取欄(行們, '修'))) or any((d['原形'] == 'sum' for d in 詞們)) or any((d['原形'] == 'add' for d in 語.取欄(行們, '動')))
    差 = 0 if not 時 else int(時[1] or 0) * (-1 if 時[0] == '前' else 1)
    if 時 and (not 時[1]) or len(幾們) > 1 or len(值們) > 1:
        return None
    if any((d['修'].lower() == 'same' for d in 語.取欄(行們, '修'))) and (not 值們):
        if any((d['情形'] == '沒做' for d in 語.取欄(行們, '動'))):
            return None
        return {'群': 群, '幾': 幾, '說': '同歲', '數': '', '時': 差}
    if not 值們:
        if 句.endswith('?') and 合:
            值們 = ['x']
        else:
            return {'群': 群, '幾': 幾, '說': '有', '數': '', '時': 差} if any((d['寫的'] == '那裡有' for d in 角們)) and 幾 and (not 齡) else None
    if not 合 and 'old' not in 字們:
        return None
    return {'群': 群, '幾': 幾, '說': '合' if 合 else '各', '數': 值們[0], '時': 差}
_代號 = (*_假名, 'Kim', 'Max', 'Eva', 'Dan', 'Amy', 'Jim', 'Lee', 'Zoe', 'Ian', 'Meg', 'Rob', 'Sue', 'Tim', 'Pam')

def 一群人(題: str) -> str:
    if not re.search('(?i)\\b(?:ages?|old)\\b', 題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    if not 身 or not 問.endswith('?') or len(身) > 3:
        return 題
    if (換了 := [_雙胞(句) for 句 in 身]) != 身:
        身, 題 = (換了, ' '.join([*換了, 問]))
    說們 = []
    for 句 in [*身, 問]:
        if not (說 := _群說的(句)):
            return 題
        說們.append(說)
    if any((說['說'] == '一個' for 說 in 說們)):
        同 = [說['群'] for 說 in 說們[:-1] if 說['說'] == '同歲']
        if len(同) != 1 or any((說.get('名') and 說['名'] not in 同[0] for 說 in 說們)) or (isinstance(同[0], tuple) and len(同[0]) < 3):
            return 題
        說們 = [{**說, '說': '各'} if 說['說'] == '一個' else 說 for 說 in 說們]
    *說們, 要 = 說們
    群們 = {說['群'] for 說 in [*說們, 要] if 說['群']}
    幾們 = {說['幾'] for 說 in [*說們, 要] if 說['幾']}
    量們 = [說 for 說 in 說們 if 說['說'] in ('各', '合')]
    if len(群們) != 1 or len(幾們) != 1 or len(量們) != 1 or (要['數'] != 'x') or (量們[0]['數'] == 'x') or ((幾 := 幾們.pop()) < 2):
        return 題
    群, 量 = (群們.pop(), 量們[0])
    同歲 = any((說['說'] == '同歲' for 說 in 說們)) or (isinstance(群, str) and bool(_一胎幾個(群)))
    用過 = {*re.findall('[a-z]+', 題.lower())}
    名們 = list(群) if isinstance(群, tuple) else [名 for 名 in _代號 if 名.lower() not in 用過][:幾]
    if len(名們) < 幾 or (量['說'] == '合' and 要['說'] == '各' and (not 同歲)):
        return 題
    if 量['說'] == '合' and 量['時']:
        if 要['時']:
            return 題
        量, 要 = ({**量, '時': 0}, {**要, '時': -量['時']})
    時 = lambda n: () if not n else ('前' if n < 0 else '後', str(abs(n)))
    頭 = [_寫(_件(*(('幾歲', 名, '') if 量['說'] == '各' else ('合計', tuple(名們), '')), 量['數'], 時(量['時']))) for 名 in (名們 if 量['說'] == '各' else 名們[:1])]
    if 同歲 and 量['說'] == '合':
        頭 = [f'{乙} is as old as {甲}.' for 甲, 乙 in zip(名們, 名們[1:])] + 頭
    何時 = '' if not 要['時'] else f" {-要['時']} year{'s' * (要['時'] != -1)} ago" if 要['時'] < 0 else f" in {要['時']} year{'s' * (要['時'] != 1)}"
    助 = 'is' if not 要['時'] else 'was' if 要['時'] < 0 else 'will'
    return ' '.join([*頭, f"How old {助} {要.get('名') or 名們[0]}{' be' * (助 == 'will')}{何時 or ' now'}?" if 要['說'] == '各' else f"What {助 + ' be' * (助 == 'will')} the sum of their ages{何時}?"])

def _多久以前(題: str) -> str:
    題 = re.sub(f"\\bthe (sum|total) of (?:all )?(?:the )?(?:{_個} )?(?!their\\b)[a-z]+s' ages\\b", 'the \\1 of their ages', 題)
    題 = re.sub('\\b([A-Z][a-z]+) and ([A-Z][a-z]+) are twin(?:s| brothers| sisters)(?:,? (?:so|and) they are the same age)?\\.', '\\1 and \\2 are the same age.', 題)
    題 = re.sub('(?i)\\b(?:a|one) decade (ago|from now)\\b', lambda m: '10 years ago' if m[1].lower() == 'ago' else 'in 10 years', 題)
    題 = re.sub(f'(?i)(?:\\bat a time )?({_個}) (years?|months?|weeks?|days?) in the past\\b', '\\1 \\2 ago', 題)
    題 = re.sub(f'(?i)\\b(?:(?:in|after) )?another ({_個}) (years?|months?|weeks?|days?)(?: from (?:today|now))?(?=\\?|,|$)', 'in \\1 \\2', 題)
    return re.sub(f'(?i)(?:\\bat a time )?({_個}) (years?|months?|weeks?|days?) in the future\\b', 'in \\1 \\2', 題)

def 照題(題: str) -> str:
    題 = _多久以前(題)
    if not re.search('(?i)\\b(?:ages?|old|older|younger|born|years apart)\\b|\\bhow many (?:more )?years\\b', 題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    if (m := re.fullmatch('(When .+?), (how old (?:will|was|were|would) [^,;]+)\\?', 問)):
        return ' '.join([*身, f'H{m[2][1:]} w{m[1][1:]}?'])
    if (m := re.fullmatch('(?:If )?(.+)[,;] (?:then )?((?:what|how) [^,;]+\\?)', 問)) and (not re.fullmatch(f'(?i){_時}', m[1])):
        身, 問 = ([*身, m[1] + '.'], m[2][:1].upper() + m[2][1:])
    if not 身 or not 問.endswith('?'):
        return 題
    展開 = []
    for 句 in 身:
        m = re.fullmatch(f'(?:Both )?(?P<列>[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+) (?P<是>are|were)(?P<都> both| all| each)? (?P<幾>{_個})(?P<歲> years? old)?(?P<各> each)?(?P<今> now| today)?\\.?', 句)
        名們 = re.split(',? and |, ', m['列']) if m else []
        同 = re.fullmatch(f'(?P<甲>{_人}) (?P<是>is|was) the same age as (?P<乙>{_人})\\.', 句) or re.fullmatch(f'(?P<乙>[A-Z][a-z]+) and (?P<甲>[A-Z][a-z]+) (?:are|have) the same age\\.', 句)
        if 同:
            展開.append(f"{同['甲']} {同.groupdict().get('是') or 'is'} as old as {同['乙']}.")
            continue
        if m and (m['歲'] or m['都']) and (len({*名們}) == len(名們)):
            展開.extend((f"{人} {('is' if m['是'] == 'are' else 'was')} {m['幾']} year{'s' * (m['幾'].lower() not in ('1', 'one'))} old{m['今'] or ''}." for 人 in 名們))
        else:
            展開.append(句)
    if 展開 != 身:
        return 照題(' '.join([*展開, 問]))
    本, 件們 = (_本(), [])
    本.原詞 = set(re.findall('[a-z]+', 題.lower()))
    本.句們, 本.兩個 = (身, bool(re.search('(?i)\\b(?:two|2) [a-z]+\\b', 題)))
    for 小 in (y for x in 身 for y in _切小句(x) or ['']):
        if not (們 := _讀(小, 本)) or any((not 件.數 for 件 in 們)):
            return 題
        件們 += 們
    件們 = _補上誰大(件們, 本.們)
    拿 = _拿時候(問.rstrip('?'))
    if not 拿 or not 件們:
        return 題
    q, 時 = 拿
    for 種, 樣 in _問:
        if not (m := re.fullmatch(樣.pattern, q[:1].lower() + q[1:])):
            continue
        g = m.groupdict()
        們 = [本.代(g[k].lower(), True) if g[k].lower() in ('he', 'she') else 本.人(g[k]) for k in ('甲', '乙') if g.get(k)]
        if any((p not in 本.們 for p in 們)):
            return 題
        合們 = [件.甲 for 件 in 件們 if 件.種 == '合計'] + ([_誰們(g['們'], 本)] if 種 == '合計' else [])
        if any((x is None or (x and {*x} != {*本.們}) for x in 合們)) or (合們 and len(本.們) < 2):
            return 題
        if any((件.種.startswith('倍再') and (not _一次讀(件)) for 件 in 件們)) and (種 == '合計' or _中間人.lower() in 本.原詞):
            return 題
        if 種 == '幾年':
            另 = g.get('乙') or g.get('丁')
            另 = 另 and (本.代({'his': 'he'}.get(另.lower(), 另.lower()), True) if 另.lower() in ('he', 'she', 'him', 'her', 'his') else 本.人(另))
            if 時 or (not g['數'] and (not 另 or 另 not in 本.們 or 另 == 們[0])):
                return 題
            倍 = _數(g['倍'] or g['兩']) if 另 else ''
            樣子 = f"{ {'1/2': 'half', '2': 'twice'}.get(倍, 倍 + ' times')} as old as {另}".strip() if 另 else f"{_數(g['數'])} years old"
            return ' '.join([*map(_寫, 件們), f'How many years ago was {們[0]} {樣子}?' if g['向'] == 'was' else f'In how many years will {們[0]} be {樣子}?'])
        if 種 == '差幾歲':
            if len(本.們) != 2 and len(們) < 2:
                return 題
            們 += [x for x in 本.們 if x not in 們][:2 - len(們)] if len(們) < 2 else []
            歲 = {件.甲: int(件.數) for 件 in 件們 if 件.種 == '幾歲' and str(件.數).isdigit()}
            if 'apart' in q and (差 := next((件 for 件 in 件們 if 件.種 in ('大', '小')), None)):
                大, 小 = (差.甲, 差.乙) if 差.種 == '大' else (差.乙, 差.甲)
                return ' '.join([*map(_寫, 件們), f'How much older is {大} than {小}?' if not 時 else f'How much older will {大} be than {小} in {時[1]} years?' if 時[0] == '後' else f'How much older was {大} than {小} {時[1]} years ago?'])
            if not g.get('向') and 時:
                if len(件們) != 2 or {*歲} != {*們} or len({件.時 for 件 in 件們}) != 1:
                    return 題
                們, g = (sorted(們, key=lambda x: -歲[x]), {'向': 'older'})
            大, 小 = 們 if g.get('向') != 'younger' else 們[::-1]
            何時 = '' if not 時 else f" {時[1]} year{'s' * (時[1] != '1')} ago" if 時[0] == '前' else f" in {時[1]} year{'s' * (時[1] != '1')}"
            問新 = f"How much older {('is' if not 時 else 'was' if 時[0] == '前' else 'will')} {大}{(' be' if 時 and 時[0] == '後' else '')} than {小}{何時}?" if g.get('向') else 'What is the difference between their ages?'
            return ' '.join([*map(_寫, 件們), 問新])
        件們.sort(key=lambda 件: 件.種 == '合計')
        時字 = ' now' if not 時 else f" {時[1]} year{'s' * (時[1] != '1')} ago" if 時[0] == '前' else f" in {時[1]} year{'s' * (時[1] != '1')}"
        助 = 'is' if not 時 else 'was' if 時[0] == '前' else 'will'
        尾 = ' be' if 助 == 'will' else ''
        問新 = f'How much older is {們[0]} than {們[1]}?' if 種 == '出生時' else f'How old {助} {們[0]}{尾}{時字}?' if 種 == '幾歲' else f"What {('will be' if 尾 else 助)} the sum of their ages{(時字 if 時 else '')}?"
        return ' '.join([*map(_寫, 件們), 問新])
    return ' '.join([*map(_寫, sorted(件們, key=lambda 件: 件.種 == '合計')), 問]) if all((件.種 in ('幾歲', '幾倍', '大', '小') for 件 in 件們)) and re.search('(?i)\\byears?\\b|\\bages?\\b|\\bold', 問) else 題
