# -*- coding: utf-8 -*-
import re
from collections import namedtuple
import 數詞
import 題文正規
_件 = namedtuple('_件', '種 甲 乙 數 時')
_個 = f"\\b(?:\\d+|{'|'.join(sorted(數詞.整數詞(百=False, 打=False), key=len, reverse=True))})\\b"
_角 = "(?:(?:his|her|their|the|a|an|our|[A-Z][a-z]+'s) )?(?:own |older |younger |oldest |youngest |little |big |elder )?(?!(?:is|was|are|were|will|and|who|which|that|than|as|in|when|of|years?)\\b)[a-z]+(?: (?!(?:is|was|are|were|will|and|who|which|that|than|as|in|when|of|years?|ago|now|then|today|times|old|older|younger|be|born|just|already|turned)\\b)[a-z]+)?(?: [A-Z][a-z]+)?"
_人 = f'(?:(?:(?:Mr|Mrs|Ms|Dr)\\.? )?[A-Z][a-z]+(?: [A-Z][a-z]+)?|{_角})'
_今 = '(?:right now|now|today|currently|at present|this year|at the moment)'
_時 = f'(?:{_個} years? ago|(?:in|after) {_個} (?:more )?years?|{_個} years? (?:from now|later)|last year|next year|{_今})'
_是 = '(?:is|was|are|were|will be|turned|just turned|turns)(?: now| currently| already)?'
_倍 = f'(?:(?P<倍>{_個}) times|(?P<兩>twice|half|double))'
_尾 = f'(?: (?:is|was|will be|are|were))?(?: (?:then|{_今}))?'
_樣 = [(種, re.compile(樣)) for 種, 樣 in (('一大一小', f'one(?: of them)? is (?P<差>{_個}) years (?P<向>older|younger) than the other(?: one)?'), ('倍差', f'(?P<甲>{_人}) {_是} {_倍} as old as (?P<乙>{_人}) and (?P<差>{_個}) years (?P<向>older|younger) than (?P<丙>{_人}){_尾}'), ('幾倍', f'(?P<甲>{_人}) {_是} {_倍} (?:as old as|the age of) (?P<乙>{_人}?){_尾}'), ('幾倍', f"(?P<甲>{_人}) {_是} {_倍} (?P<乙>{_人}?)'s age"), ('差', f'(?P<甲>{_人}) {_是} (?P<差>{_個}) years? (?P<向>older|younger|senior|junior)(?: (?:than|to) (?P<乙>{_人}?){_尾})?'), ('差', f'(?P<甲>{_人}) was born (?P<差>{_個}) years? (?P<先後>before|after) (?P<乙>{_人})(?P<向>)'), ('差', f"(?P<甲>{_人})'s age exceeds (?P<乙>{_人})'s age by (?P<差>{_個})(?: years?)?(?P<向>)"), ('差', f'(?P<甲>{_人}) {_是} (?P<差>{_個})(?: years old)? when (?P<乙>{_人}) was born(?P<向>)'), ('差', f'(?:when|the year) (?P<乙>{_人}) was born,? (?P<甲>{_人}) was (?:already )?(?P<差>{_個})(?: years old)?(?P<向>)'), ('幾歲', f'(?P<甲>{_人}) {_是} (?:aged |at the age of )?(?P<數>{_個})(?: years old| years of age)?'), ('合計', f'(?:(?:the|their) )?(?:sum|total|combined age|total age|combined ages|sum total)(?: of (?P<們>.+?))?(?: right now| now)? (?:is|was|will be|equals|adds up to|comes to) (?P<數>{_個})(?: years(?: old)?)?'), ('合計', f"(?:together,? )?(?P<們>their ages|the ages of .+?|the two ages|the ages|.+?'s ages?|.+? together)(?: together| combined)? (?:add up to|sum to|sum up to|total|make|add to|are|have a sum of|come to)(?: a total of)? (?P<數>{_個})(?: years)?"), ('合計', f'(?:together,? )?(?P<們>they|(?:the )?(?:{_個} )?[a-z]+|.+? and .+?) have a (?:combined|total) age of (?P<數>{_個})(?: years)?'), ('一群', f'(?P<們>.+?) are(?: {_今})? (?P<串>{_個}(?:, {_個})*,? and {_個})(?: years old)?(?:,? respectively)?'))]
_問 = [(種, re.compile(樣)) for 種, 樣 in (('出生時', f'how old was (?P<甲>{_人}) when (?P<乙>{_人}) was born'), ('幾歲', f'how (?:many years )?old (?:is|was|will) (?P<甲>{_人}?)(?: be)?'), ('幾歲', f"what (?:is|was|will be) (?P<甲>{_人})'s (?:current |present )?age"), ('幾歲', f'what (?:is|was|will be) the (?:current |present )?age of (?P<甲>{_人})'), ('合計', 'what (?:is|was|will be|will|would) (?:the|their) (?:sum|total|combined age|total age|combined ages)(?: of (?:all (?:\\w+ )?(?:of )?)?(?P<們>.+?))?(?: be)?'), ('合計', 'what (?:do|did|will) (?P<們>their ages) (?:add up to|sum to|total)'), ('合計', 'what (?:is|was|will be|will) the (?:sum|total) of all (?:\\w+ )?of (?P<們>their ages)(?: be)?'))]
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
    句 = re.sub(f'^(?:together, )?({_人}) and ({_人}) have ages that (add up to|total) ({_個})(?: years)?', "\\1's and \\2's ages \\3 \\4", 句, flags=re.I)
    if (m := re.fullmatch(f'(.+), who turned ({_個}) ({_個}) years ago, has an? ([a-z ]+?) who was born when (.+?) was ({_個})', 句)):
        return [f'{m[3]} years ago, {m[1]} was {m[2]}', f'{m[5]} was {m[6]} when the {m[4]} was born']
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
        乙 = 本.提(g['乙'] or 'he') if '乙' in g else ''
        if not 甲 or ('乙' in g and (not 乙 or 甲 == 乙)):
            return []
        if not re.match('(?i)(?:his|her|their) ', g['甲']):
            本.主角 = 甲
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
            出.append(_件('小' if g['向'] in ('younger', 'junior') or g.get('先後') == 'after' else '大', 甲, 乙, _數(g['差']), 時 if g['向'] else ''))
        return 出
    return []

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

def _寫(件) -> str:
    頭 = '' if not 件.時 else f"{件.時[1]} year{'s' * (件.時[1] != '1')} ago, " if 件.時[0] == '前' else f"In {件.時[1]} year{'s' * (件.時[1] != '1')}, "
    是 = 'is' if not 件.時 else 'was' if 件.時[0] == '前' else 'will be'
    大 = lambda s: s[:1].upper() + s[1:]
    倍 = {'1/2': 'half', '2': 'twice'}.get(件.數, f'{件.數} times')
    句 = {'幾歲': f'{件.甲} {是} {件.數} years old', '幾倍': f'{件.甲} {是} {倍} as old as {件.乙}', '大': f'{件.甲} {是} {件.數} years older than {件.乙}', '小': f'{件.甲} {是} {件.數} years younger than {件.乙}', '合計': f"the total age of {', '.join(件.甲[:-1])} and {件.甲[-1]} {是} {件.數}" if 件.甲 and 是 == 'is' and all((x[:1].isupper() for x in 件.甲)) else f'the sum of their ages {是} {件.數}'}[件.種]
    return 大(頭 + 句 if 頭 else 句) + '.'

def _一群的合計(題: str, 身: list, 問: str) -> str:
    m = len(身) == 1 and (re.fullmatch(f'(?i)the (?:combined|total) age of ({_個}) [a-z]+ is ({_個})(?: years)?(?: {_今})?\\.', 身[0]) or re.fullmatch(f'(?i)({_個}) [a-z]+ have a (?:combined|total) age of ({_個})(?: years)?(?: {_今})?\\.', 身[0]))
    q = re.fullmatch(f'(?i)what (?:was|will be|will) (?:their (?:combined|total) age|the (?:sum|total) of their ages)(?: be)? ({_時})\\?', 問)
    if not m or not q or (not (時 := re.search(_個, q[1]))) or (not 0 < int(_數(m[1]) or 0) <= 10):
        return 題
    變 = f"It {('decreased' if 'ago' in q[1] else 'increased')} by {_數(時[0])}."
    return ' '.join([f'The number was {_數(m[2])}.', 變, *[f'Then {變[:1].lower()}{變[1:]}'] * (int(_數(m[1])) - 1), 'What is the number now?'])

def 照題(題: str) -> str:
    if not re.search('(?i)\\b(?:ages?|old|older|younger|born)\\b', 題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    if (m := re.fullmatch('(When .+?), (how old (?:will|was|were|would) [^,;]+)\\?', 問)):
        return ' '.join([*身, f'H{m[2][1:]} w{m[1][1:]}?'])
    if (m := re.fullmatch('(?:If )?(.+)[,;] (?:then )?((?:what|how) [^,;]+\\?)', 問)):
        身, 問 = ([*身, m[1] + '.'], m[2][:1].upper() + m[2][1:])
    if not 身 or not 問.endswith('?'):
        return 題
    展開 = []
    for 句 in 身:
        m = re.fullmatch(f'([A-Z][a-z]+) and ([A-Z][a-z]+) are both ({_個}) years old[.]?', 句)
        if m and m[1] != m[2]:
            展開.extend((f'{人} is {m[3]} years old.' for 人 in (m[1], m[2])))
        else:
            展開.append(句)
    if 展開 != 身:
        return ' '.join([*展開, 問])
    if (新 := _一群的合計(題, 身, 問)) != 題:
        return 新
    本, 件們 = (_本(), [])
    本.原詞 = set(re.findall('[a-z]+', 題.lower()))
    本.句們, 本.兩個 = (身, bool(re.search('(?i)\\b(?:two|2) [a-z]+\\b', 題)))
    for 小 in (y for x in 身 for y in _切小句(x) or ['']):
        if not (們 := _讀(小, 本)) or any((not 件.數 for 件 in 們)):
            return 題
        件們 += 們
    拿 = _拿時候(問.rstrip('?'))
    if not 拿:
        return 題
    q, 時 = 拿
    for 種, 樣 in _問:
        if not (m := re.fullmatch(樣.pattern, q[:1].lower() + q[1:])):
            continue
        g = m.groupdict()
        們 = [本.代(g[k].lower(), True) if g[k].lower() in ('he', 'she') else 本.人(g[k]) for k in ('甲', '乙') if k in g]
        if any((p not in 本.們 for p in 們)):
            return 題
        合們 = [件.甲 for 件 in 件們 if 件.種 == '合計'] + ([_誰們(g['們'], 本)] if 種 == '合計' else [])
        if any((x is None or (x and {*x} != {*本.們}) for x in 合們)) or (合們 and len(本.們) < 2):
            return 題
        件們.sort(key=lambda 件: 件.種 == '合計')
        時字 = ' now' if not 時 else f" {時[1]} year{'s' * (時[1] != '1')} ago" if 時[0] == '前' else f" in {時[1]} year{'s' * (時[1] != '1')}"
        助 = 'is' if not 時 else 'was' if 時[0] == '前' else 'will'
        尾 = ' be' if 助 == 'will' else ''
        問新 = f'How much older is {們[0]} than {們[1]}?' if 種 == '出生時' else f'How old {助} {們[0]}{尾}{時字}?' if 種 == '幾歲' else f"What {('will be' if 尾 else 助)} the sum of their ages{(時字 if 時 else '')}?"
        return ' '.join([*map(_寫, 件們), 問新])
    return 題
