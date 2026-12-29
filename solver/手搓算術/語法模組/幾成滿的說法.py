# -*- coding: utf-8 -*-
import re
import 數詞
import 詞形
_幾 = '|'.join(sorted(數詞.整數詞(百=False, 打=False), key=len, reverse=True))
_分母 = '|'.join(sorted(數詞.分母字, key=len, reverse=True))
_份 = '|'.join(sorted((k for k, v in 數詞.分母字.items() if v > 2), key=len, reverse=True))
_成 = f'(?:\\d+/\\d+|\\d+(?:\\.\\d+)?%|half|[a-z]+-(?:{_分母}))'
_桶 = '(?:[a-z]+ )?[a-z]+'
_是 = '(?:is|was|will be|becomes|became)'
_副 = '(?: (?:now|then|only|just|still|initially|already))*'
_事 = '(?P<事>[^,]*\\d[^,]*)'
_照改 = [(re.compile(f'\\bfilled to (?P<成>{_成}) of its (?:[a-z]+ )?capacity\\b'), '\\g<成> full'), (re.compile(f'\\b(?P<成>{_成}) full of [a-z]+\\b'), '\\g<成> full'), (re.compile(f'\\b{_是}{_副} (?P<成>{_成}) full\\b'), 'is \\g<成> full'), (re.compile(f'^(?:(?P<幾>(?i:an?|{_幾})) (?P<份>{_份})|(?P<成>(?i:{_成}))) of the (?P<桶>{_桶}) (?:is|was) (?:now )?(?:filled|full)\\.$'), lambda m: f"The {m['桶']} is {m['成'] or ('one' if m['幾'].lower() in ('a', 'an') else m['幾'].lower()) + '-' + m['份']} full."), (re.compile(f'^The [a-z ]+ (?:shows|showed)(?: that)? the (?P<桶>{_桶}) is '), 'The \\g<桶> is ')]
_幾成 = f'(?P<成>{_成}) full'
_拆 = [(re.compile(f'^(?P<冠>An?|The) (?P<桶>{_桶}) that is (?P<先>{_成}) full is {_幾成} after {_事}\\.$'), '{冠} {桶} is {先} full.|{事}.|Now the {桶} is {成} full.'), (re.compile(f'^After {_事}, an? (?P<桶>{_桶}) that is (?P<先>{_成}) full is {_幾成}\\.$'), 'The {桶} is {先} full.|{事}.|Now the {桶} is {成} full.'), (re.compile(f'^(?P<冠>An?|The) (?P<桶>{_桶}) (?:goes|went|drops|dropped|rises|rose) from (?P<先>{_成}) full to {_幾成} (?:after|when) {_事}\\.$'), '{冠} {桶} is {先} full.|{事}.|Now the {桶} is {成} full.'), (re.compile(f'^(?:After|When|Once|If) {_事}, (?P<處>it|the {_桶}) is {_幾成}\\.$'), '{事}.|Now {處} is {成} full.'), (re.compile(f'^{_事}, and (?P<處>it|the {_桶}) is {_幾成}\\.$'), '{事}.|Now {處} is {成} full.'), (re.compile(f'^When an? (?P<桶>{_桶}) is {_幾成}, it (?:has|contains|holds) (?P<有>\\d[^,]*)\\.$'), 'The {桶} is {成} full.|It has {有}.'), (re.compile(f'^There are (?P<有>\\d[^,]*?) in an? (?P<桶>{_桶}) that is {_幾成}\\.$'), 'The {桶} is {成} full.|It has {有}.')]
_問 = re.compile("^(?:How (?:many|much) (?P<單>[a-z]+(?: of [a-z]+)?) (?:(?:does|can|could|will|would) (?:it|the (?:full )?(?P<甲>[a-z ]+?)) (?:hold|contain)|(?:is|are) in the (?P<乙>[a-z ]+?))(?: when (?:it is )?(?:completely )?full)?|[A-Z][a-z]+(?: is| was)? (?:the capacity of the (?P<丙>[a-z ]+?)|its (?:[a-z]+ )?capacity|the (?P<丁>[a-z ]+?)'s capacity)(?: in [a-z]+)?)[?.]$")

def _被做了(事: str) -> str:
    import 切先後
    事 = 事[:1].lower() + 事[1:]
    m = re.match('(?:an? [a-z]+ that )?(?P<動>[a-z]+(?:ing|s)) (?P<量>\\d[^,]*)$', 事)
    原 = 詞形.動詞原形(m['動']) if m else ''
    if 原 and 切先後._過去(原).endswith('ed'):
        事 = f"{m['量']} are {切先後._過去(原)}"
    return 事[:1].upper() + 事[1:]

def _拆開(句: str) -> list:
    for 式, 樣 in _拆:
        if (m := 式.match(句)):
            格 = {k: v for k, v in m.groupdict().items() if v}
            if '事' in 格:
                格['事'] = _被做了(格['事'])
            return 樣.format(**格).split('|')
    return [句]

def 換(題: str) -> str:
    import 題文正規
    if not re.search('\\b(?:full|filled)\\b|\\bcapacity\\b', 題) or not re.search(f'{_成}|\\b(?:{_份})\\b', 題, re.I):
        return 題
    *前, 問 = 題文正規.切句(題)
    出, 桶, 說過 = ([], '', False)
    for 原句 in 前:
        句 = 原句
        for 式, 樣 in _照改:
            句 = 式.sub(樣, 句)
        if 句 != 原句:
            句 = re.sub('(?<= is )[A-Z]', lambda m: m[0].lower(), 句)
        段們 = _拆開(句)
        for 段 in 段們:
            if (m := re.search(f'^(?:Now )?(?:[Tt]he|An?) (?P<桶>{_桶}) is {_成} full\\.$', 段)):
                段 = f"Now the {m['桶']} is {段.split(' is ', 1)[1]}" if 說過 else 段
                桶, 說過 = (m['桶'], True)
            elif 說過:
                段 = re.sub('^It (?:has|had|contains|contained) (?=\\d)', f'The {桶} has ', 段)
                段 = re.sub(' (are|were) [a-z]+ out\\.$', ' \\1 removed.', 段)
                段 = re.sub('^(\\d+(?:[./]\\d+)? [a-z]+) of [a-z]+ (?=(?:are|were|is|was) )', '\\1 ', 段)
            出.append(段)
    if not 說過:
        return 題
    m = _問.match(問)
    if m and (名 := next((m[k] for k in ('甲', '乙', '丙', '丁') if m[k]), 桶)) and (名 == 桶 or 桶.endswith(' ' + 名)):
        if m['乙'] and (not 問.rstrip('?').endswith('full')):
            return ' '.join([*出, 問])
        單 = m['單']
        能 = 'can' if re.search('(?i)\\b(?:can|could)\\b|\\bfull\\b', 問) else 'does'
        問 = f'How many {單} {能} the {桶} hold?' if 單 and 問.startswith('How many') else f'What is the capacity of the {桶}?'
    return ' '.join([*出, 問])
