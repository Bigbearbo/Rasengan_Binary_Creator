# -*- coding: utf-8 -*-
import re
import 題文正規
_地 = '(?:the |his |her |their )?[A-Za-z]+(?: [A-Za-z]+)?(?: (?:[A-Z]|\\d+))?'
_從到 = re.compile(f'\\bfrom (?P<甲>{_地}) (?:in)?to (?P<乙>{_地})(?=[.,]|$)')
_搬 = '(?:moves?|moved|puts?|pours?|poured|transfers?|transferred|shifts?|shifted)'
_搬回 = re.compile(f'(?P<前>(?=.*\\b{_搬}\\b).*?\\b(?P<幾>\\d+)(?: of (?:them|these|those)| (?P<物>(?!are\\b|were\\b|is\\b|was\\b|back\\b|of\\b)[a-z]+))?(?: (?:are|were|is|was) {_搬})?) back\\.')
_全部的二 = re.compile(f'(?P<件>[Aa]ll(?: of)?(?: the)? \\d+(?: [a-z]+)? from {_地}(?:(?:,| and|, and) all(?: of)?(?: the)? \\d+(?: [a-z]+)? from {_地})*) (?P<做>are|were) (?:put|placed|moved|poured|packed) (?:in|into|on|onto|to) (?P<冠>an?|the) (?P<乙>[a-z]+)(?: (?:that )?already (?:holding|holds|held|containing|contains|contained|with) (?P<有>\\d+)(?: [a-z]+)?)?\\.')
_全部的 = re.compile(f'All(?: of)?(?: the)? (?P<幾>\\d+) (?P<物>[a-z]+) (?:on|in|at) (?P<甲>{_地}) (?P<做>(?:are|were) [a-z]+) (?:in|on)?to (?P<乙>{_地})\\.')
_改選 = re.compile(f'(?P<前>(?:Then |Later |Next )?,? ?(?:\\d+)(?: [a-z]+)?) (?:switch|switches|switched|change|changed|transfer|transferred) from (?P<甲>{_地}) to (?P<乙>{_地})\\.')
_選 = '(?:choose|chose|pick|picked|like|liked|prefer|preferred|take|took|study|studied|play|played|join|joined)'

def _拆開(題: str) -> list:
    出 = []
    for 句 in 題文正規.切句(題):
        甲, 中, 乙 = 句.partition(', and then ' if ', and then ' in 句 else ', then ') if ' back.' in 句 else (句, '', '')
        出 += [甲 + '.', 'Then ' + 乙] if 乙 and _從到.search(甲 + '.') else [句]
    return 出

def _什麼(句: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    行 = 接基本行.基本行(句)
    詞 = {d['號']: d['原字'] for d in 語.取欄(行, '詞')}
    return next((詞[n['跟']] for n in 語.取欄(行, '數') if n['跟'] in 詞), '')

def 搬回去(題: str) -> str:
    if ' back.' not in 題:
        return 題
    出, 上, 上物 = ([], None, '')
    for 句 in _拆開(題):
        if 上 and (m := _搬回.fullmatch(句)):
            句 = f"{(m['前'] if m['物'] else re.sub('(?<=' + m['幾'] + ')(?: of (?:them|these|those))?(?= |$)', ' ' + 上物, m['前'], count=1))} from {上['乙']} to {上['甲']}."
        if (m := _從到.search(句)):
            上, 上物 = (m, _什麼(句) or 上物)
        出.append(句)
    return ' '.join(出) if any((' back.' in x for x in 題文正規.切句(題))) and (not any((' back.' in x for x in 出))) else 題

def 改選(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    身 = [re.sub(f'(?:Initially,? )?\\b(\\d+) (?:of the \\d+ )?([a-z]+) ({_選}) each of ([a-z]+) and ([a-z]+)\\.', '\\1 \\2 \\3 \\4 and \\1 \\2 \\3 \\5.', x) for x in 身]
    k = next((i for i, s in enumerate(身) if _改選.fullmatch(s)), -1)
    if k < 1:
        return 題
    m = _改選.fullmatch(身[k])
    前 = m['前'] if re.search('\\d [a-z]+$', m['前']) else f"{m['前']} {_什麼(' '.join(身[:k])) or 'people'}"
    新 = [*身[:k], f"{前} move from {m['甲']} to {m['乙']}.", *身[k + 1:], 問]
    兩邊 = '|'.join((re.escape(m[x]) for x in ('甲', '乙')))
    選的 = re.compile(f'\\b{_選} (?=(?:{兩邊})\\b)')
    if 選的.search(' '.join(身[:k])):
        物 = next(iter(re.findall('\\b\\d+ ([a-z]+) (?=' + _選 + ')', ' '.join(身[:k]))), '')
        if not 物 or not all((re.search(f'\\d (?:[a-z]+ )?{_選} {re.escape(m[x])}\\b', ' '.join(身[:k])) for x in ('甲', '乙'))):
            return 題
        新 = [re.sub(f'\\b(\\d+) (?=are in )', f'\\1 {物} ', 選的.sub('are in ', x)) for x in 新]
        新[-1] = re.sub(f'^(?:How many|[A-Z][a-z]+ the) ({兩邊}) group(?: (?:now|after the [a-z]+))?(?: are there)?[.?]$', f'How many {物} are in \\1 now?', 新[-1])
    return ' '.join(新)

def 兩個有名字(題: str) -> str:
    首 = re.match('(?:Two|2) (?:[a-z]+ )?(?P<名>[a-z]+?)(?:es|s)(?: initially| at first)? (?=[a-z])', 題)
    名 = sorted({m[0][0].upper() + m[0][1:] for m in re.finditer(f"\\b{首['名']} [A-Z]\\b", 題, re.I)}) if 首 else []
    return f'{名[0]} and {名[1]} {題[首.end():]}' if len(名) == 2 else 題

def _幾處搬來(句: str) -> str:
    if not (m := _全部的二.fullmatch(句)):
        return 句
    件們 = re.findall(f'll(?: of)?(?: the)? (\\d+)(?: ([a-z]+))? from ({_地}?)(?=,| and all|, and all|$)', m['件'])
    物 = next((w for _, w, _ in 件們 if w), '')
    if not 物:
        return 句
    頭 = [f"The {m['乙']} has {m['有']} {物}."] if m['有'] else []
    return ' '.join([*頭, *(f"{n} {物} {m['做']} moved from {地} to the {m['乙']}." for n, _, 地 in 件們)])

def 全部搬走(題: str) -> str:
    出 = [f"{m['幾']} {m['物']} {m['做']} from {m['甲']} to {m['乙']}." if (m := _全部的.fullmatch(s)) else _幾處搬來(s) for s in 題文正規.切句(題)]
    return ' '.join(出) if 出 != 題文正規.切句(題) else 題
搬回去.說得出 = lambda 題, 句: ' back' in 句 and '搬回去＝照上一次從哪到哪倒過來'
改選.說得出 = lambda 題, 句: '改選＝從這一邊到那一邊' if 改選(題) != 題 else ''
兩個有名字.說得出 = lambda 題, 句: '那兩個就是後面寫了名字的兩個' if 兩個有名字(題) != 題 else ''
全部搬走.說得出 = lambda 題, 句: '桌上的 7 本全部搬走＝從桌上搬走 7 本' if _全部的.fullmatch(句) or _全部的二.fullmatch(句) else ''
_房號 = {字: str(i) for i, 字 in enumerate('one two three four five six seven eight nine ten'.split(), 1)}
_有號 = re.compile(f"(?<!\\bthe )(?<!\\ba )(?<!\\beach )(?<!\\bper )(?<!\\bevery )(?<!\\bone )\\b([Rr]oom|[Bb]ox|[Bb]ag|[Ss]helf|[Cc]lass|[Tt]eam|[Gg]roup|[Tt]ank|[Bb]us) ({'|'.join(_房號)})\\b")
_離開去 = re.compile(f'(?P<幾>\\d+|One|A|An) (?P<物>[a-z]+) (?:leaves?|left) (?P<甲>{_地}|[A-Z][a-z]+ (?:\\d+|[A-Z])) (?:for|to go to|and goes? to|and went to) (?P<乙>{_地}|[A-Z][a-z]+ (?:\\d+|[A-Z]))\\.')

def 編號寫成字(題: str) -> str:
    號們: dict[str, set] = {}
    for m in _有號.finditer(題):
        號們.setdefault(m[1].lower(), set()).add(m[2])
    return _有號.sub(lambda m: f'{m[1].capitalize()} {_房號[m[2]]}' if len(號們[m[1].lower()]) > 1 else m[0], 題)

def 離開去別處(題: str) -> str:
    句們 = 題文正規.切句(題)
    出 = [f"{(m['幾'] if m['幾'].isdigit() else 1)} {m['物']} {('moves' if m['幾'] in ('1', 'One', 'A', 'An') else 'move')} from {m['甲']} to {m['乙']}." if (m := _離開去.fullmatch(s)) else s for s in 句們]
    return ' '.join(出) if 出 != 句們 else 題
編號寫成字.說得出 = lambda 題, 句: 'room one、room two 是編號：Room 1、Room 2' if 編號寫成字(題) != 題 else ''
離開去別處.說得出 = lambda 題, 句: 'leaves A for B＝從 A 搬到 B' if _離開去.fullmatch(句) else ''
_又花 = re.compile('(?P<物>(?:A|An|The) [a-z]+(?: [a-z]+)?) costs? (?:him |her |them )?another (?P<錢>\\$\\d+(?:\\.\\d+)?|\\d+ [a-z]+)\\.')

def 再花多少(題: str) -> str:
    句們 = 題文正規.切句(題)
    出 = [f"Another {m['錢']} {('is' if m['錢'][0] == '$' else 'are')} spent on {m['物'][0].lower()}{m['物'][1:]}." if (m := _又花.fullmatch(s)) and any((re.search('\\b(?:spends?|spent|pays?|paid)\\b', x) for x in 句們[:i])) else s for i, s in enumerate(句們)]
    return ' '.join(出) if 出 != 句們 else 題
_天天到沒 = re.compile('(?P<前>(?P<誰>He|She|They|It|[A-Z][a-z]+) .*\\bthe same (?:number|amount) of .+ (?:each|every) (?P<單>[a-z]+)) for (?P<幾>\\d+) (?P<單們>[a-z]+)(?: until (?:there (?:are|is) )?(?:none|no [a-z]+)(?: (?:are|is))?(?: left)?)\\.')

def 到沒有為止(題: str) -> str:
    句們, 出 = (題文正規.切句(題), [])
    for s in 句們:
        m = _天天到沒.fullmatch(s)
        if m and m['單們'] == m['單'] + 's':
            誰 = m['誰'].lower() if m['誰'] in ('He', 'She', 'They', 'It') else m['誰']
            出.append(f"{m['前']}. After {m['幾']} {m['單們']} {誰} {('have' if 誰 == 'they' else 'has')} none left.")
        else:
            出.append(s)
    return ' '.join(出) if 出 != 句們 else 題
再花多少.說得出 = lambda 題, 句: 'costs another＝又花掉' if _又花.fullmatch(句) else ''
到沒有為止.說得出 = lambda 題, 句: 'until none are left＝那幾天以後剩 0' if _天天到沒.fullmatch(句) else ''
