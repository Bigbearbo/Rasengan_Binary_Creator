# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
import 拔問
import 載入
import 數詞
import 詞形
from 基本.查 import 字式
_字表 = json.loads(載入.檔('概念/字表_機率.json').read_text(encoding='utf-8'))
_機率 = '|'.join(_字表['機率'])
_數 = '(?:\\d+|' + '|'.join(sorted(數詞.整數詞(), key=len, reverse=True)) + ')'
_他 = f"(?:{字式('做事的代名詞')}|you|[A-Z][a-z]+|(?:[Tt]he|[Aa]n?) [a-z]+)"
_裝 = '(?:of|containing|that (?:has|contains|holds)|with|holding)'
_問 = re.compile(f'\\b(?:{_機率})s?\\b|\\blikely\\b|\\bof the time\\b', re.I)
_隨便 = '(?:at random|randomly|without looking|blindly)'
_容器句 = f'(?:(?:from|out of|in|into|inside) (?P<冠>an?|the|his|her) (?P<器>[a-z]+)(?: {_裝} (?P<列>(?=[^.?]*\\b{_數}\\b)[^.?]+?))?)'
_尾 = f'(?: {_隨便}|,? {_容器句})*'
_被抽 = re.compile(f'^(?P<一>an?|one|1)(?: (?P<物>[a-z]+))?(?: (?:is|was|are))(?: then)?(?: randomly)? (?P<動>[a-z]+)(?: out)?(?P<尾>{_尾})$', re.I)
_去抽 = re.compile(f'^(?:{_隨便}, )?(?P<誰>{_他})(?: reach(?:es|ed)? (?P<進>into (?:an?|the|his|her) [a-z]+(?: {_裝} [^.?]*?\\d[^.?]*?)?) and)?(?: randomly| blindly)? (?P<動>[a-z]+)(?: out)? (?P<一>an?|one|1)(?: (?!out\\b|at\\b|from\\b)(?P<物>[a-z]+))?(?: out)?(?P<尾>{_尾})$', re.I)

@lru_cache(None)
def _是抽(字: str) -> bool:
    return (詞形.動詞原形(字.lower()) or 字.lower()) in _字表['抽']

def _大(s: str) -> str:
    return s[:1].upper() + s[1:]

def _小(s: str) -> str:
    return s if re.match('I\\b', s) else s[:1].lower() + s[1:]

def _值(字: str) -> int:
    return int(字) if 字.isdigit() else int(數詞.整數詞()[字.lower()])

def _單(字: str) -> str:
    return 詞形.幹(字.lower()) or 字.lower()

def _複(字: str) -> str:
    import 詞形通用
    return 詞形通用.生(字, 'n', '複')

def _抽句(句: str):
    句 = 句.strip().rstrip('.')
    m = _被抽.match(_小(句)) or _去抽.match(句)
    if not m or not (_是抽(m['動']) or (re.search(f'\\b{_隨便}\\b', 句) and 詞形.動詞原形(m['動'].lower()))) or (m['物'] or '') in ('of',):
        return None
    有 = []
    for 段 in (m.groupdict().get('進') or '', m['尾']):
        if (c := re.search(f'{_容器句}(?=(?:,? {_隨便})*$)', 段)) and c['列']:
            有.append(f"A {c['器']} has {c['列']}.")
    return ((m['物'] or '').lower(), 有)

def _問法(句: str) -> tuple:
    前 = ''
    if (m := re.match('(?:If|When|Suppose|After) ([^,?]+(?:,? and [^,?]+)?), ((?:what|how|find)\\b.+)$', 句, re.I)):
        前, 句 = (_大(m[1]) + '.', _大(m[2]))
    成 = ''
    if (m := re.search(',? (?:expressed |written |given )?as an? (fraction|percent|percentage)(?:,(?= )|(?=[.?]$))', 句)):
        成 = '' if m[1] == 'fraction' else ' as a percent'
        句 = 句[:m.start()] + 句[m.end():]
    if (m := re.search(f'\\b(?:percent|percentage) (?=(?:{_機率})\\b)', 句)):
        成, 句 = (' as a percent', 句[:m.start()] + 句[m.end():])
        句 = re.sub(f'^What ({_機率}) is there of ', 'What is the \\1 of ', 句)
        句 = re.sub(f'^What ({_機率}) (?:does|do|will) ({_他}) have of winning\\?$', 'What is the \\1 that \\2 wins?', 句)
    式 = [(f'^How likely is it that (.+)\\?$', 'that \\1'), (f'^How likely (?:is|are) {_他} to ([a-z]+) (.+)\\?$', 'of <\\1> \\2'), (f'^What (?:fraction|part) of the time (?:would|should|will|can) {_他} (?:expect to )?([a-z]+) (.+)\\?$', 'of <\\1> \\2'), (f'^What (?:percent|percentage) (?:{_機率}) is there (.+)\\?$', '%\\1'), (f'^What (?:is|are|was|were) (?:the |his |her )?(?:{_機率})s? (.+)[.?]$', '\\1')]
    if (m := re.match(f'^([A-Z][a-z]+) (the (?:{_機率})\\b.+)\\.$', 句)) and (拔問.是問(m[1] + ' it.') or m[1].lower() in _字表['寫']):
        句 = f'What is {m[2]}?'
    for 樣, 換 in 式:
        if (m := re.match(樣, 句, re.I)):
            尾 = m.expand(換)
            break
    else:
        return (前, '')
    if 尾[0] == '%':
        尾, 成 = (尾[1:], ' as a percent')
    if not re.match('(?:of|that|to)\\b', 尾):
        尾 = 'that ' + 尾
    尾 = re.sub('<([a-z]+)>', lambda k: 'picking' if _是抽(k[1]) else 詞形.動詞變化(k[1])['進'], 尾)
    return (前, f'What is the probability {尾}{成}?')

def _問中(問: str, 物: str, 骰: bool) -> tuple:
    有 = []
    m = re.match('What is the probability (.+?)( as a percent)?\\?$', 問)
    尾, 成 = (m[1], m[2] or '')
    if (c := re.search(f',? {_容器句}(?= {_隨便}$|$)', 尾)):
        if c['列']:
            有.append(f"A {c['器']} has {c['列']}.")
        尾 = 尾[:c.start()] + 尾[c.end():]
    尾 = re.sub(f'(?: {_隨便})+$', '', 尾)
    尾 = re.sub('\\b(is|was|will be) either (?=[a-z]+ or )', '\\1 ', 尾)
    if not 骰 and (k := re.match('of (not )?([a-z]+ing) ((?:an?|the) .+)$', 尾)) and (not re.match('(?:land|stopp|roll|toss|throw)', k[2])):
        尾 = f"of {k[1] or ''}picking {k[3]}"
    if 骰:
        尾 = re.sub(f'^(?:of [a-z]+ing|that {_他} (?:will )?(?:rolls?|gets?)|that the (?:number|result|outcome)(?: rolled)? (?:is|was|will be)) (?=an?\\b)', 'of rolling ', 尾)
        尾 = re.sub('^that (?:the (?:number|result|outcome)(?: rolled)?|it) (?:is|was|will be) (?=even|odd)(.+)$', 'of rolling an \\1 number', 尾)
        尾 = re.sub('^that (?:the (?:number|result|outcome)(?: rolled)?|it) (?:is|was|will be) (?=(?:greater|less|more) than)', 'of rolling a number ', 尾)
        return (f'What is the probability {尾}{成}?', '', 有)
    if (k := re.match(f"that (?!an? ){_他} (?:will )?(?P<不>(?:does not|doesn't|do not|did not|will not|won't) )?(?P<動>[a-z]+)(?: out)? (?P<樣>(?!(?:is|was|will)\\b).+)$", 尾)) and _是抽(k['動']):
        尾 = f"of {('not ' if k['不'] else '')}picking {k['樣']}"
    elif (k := re.match('that (?P<樣>an? .+?) (?:is|was|will be|gets) (?P<不>not )?(?P<動>[a-z]+)$', 尾)) and _是抽(k['動']):
        尾 = f"of {('not ' if k['不'] else '')}picking {k['樣']}"
    elif (k := re.match("that (?:the|a|an|it's) (?:spinner|arrow|pointer|needle|wheel)(?: will)? (?:land|stop)s? (?P<樣>.+)$", 尾)):
        尾 = f"of landing {k['樣']}"
    elif (k := re.match(f'that (?:it|(?:the|an?) (?:randomly (?P<甲>[a-z]+) )?(?P<物>[a-z]+)(?: (?!is\\b|will\\b|was\\b)(?P<乙>[a-z]+)(?: {_隨便})?)?) (?:is|was|will be) (?P<不>not )?(?P<樣>.+)$', 尾)) and all((_是抽(k[x]) for x in '甲乙' if k[x])) and (_單(k['物'] or '') not in ('number',)):
        物 = 物 or k['物'] or ''
        尾 = f"that the {k['物'] or 物 or 'one'} is {k['不'] or ''}{k['樣']}"
        if (k['物'] or 物) and re.fullmatch('[a-z]+', k['樣']) and (_單(k['樣']) == k['樣']):
            尾 = f"of {k['不'] or ''}picking {('an' if k['樣'][0] in 'aeiou' else 'a')} {k['樣']} {k['物'] or 物}"
        if k['甲'] or k['乙']:
            有.append('')
    elif (k := re.match('of (?P<不>not )?(?P<動>[a-z]+ing)(?: out)? (?P<樣>.+)$', 尾)) and _是抽(k['動']):
        尾 = f"of {k['不'] or ''}picking {k['樣']}"
    elif 物 and re.search('\\bone$', 尾):
        pass
    if 物:
        尾 = re.sub('\\bone$', 物, 尾)
    if not 物 and (k := re.search('picking (?:an?|the|either an?) (?:[a-z-]+ )*?([a-z]+)$', 尾)):
        物 = k[1]
    return (f'What is the probability {尾}{成}?', 物, 有)
_有幾個 = [(re.compile(f'^(?P<前>.*?\\b{_數} (?:[a-z]+ )*?(?P<物>[a-z]+)(?: (?:in|on|at) an? [a-z]+)?),? (?:and )?(?P<幾>{_數}) of (?:which|whom|them|these|those)(?P<是> (?:are|were))? (?P<樣>[a-z]+)\\.$', re.I), 1), (re.compile(f'^(?:Out of|Of|Among) (?:the )?(?P<全>{_數} (?:[a-z]+ )*?(?P<物>[a-z]+))(?P<在> (?:in|on) an? [a-z]+)?, (?P<幾>{_數}) (?:are|were) (?P<樣>[a-z]+)\\.$', re.I), 2), (re.compile(f'^(?P<幾>{_數}) (?:out )?of (?:the |these )?(?P<全>{_數} (?:[a-z]+ )*?(?P<物>[a-z]+))(?P<在> (?:in|on) an? [a-z]+)? (?:are|were) (?P<樣>[a-z]+)\\.$', re.I), 2), (re.compile(f'^In an? (?P<器>[a-z]+) of (?P<全>{_數} (?P<物>[a-z]+)), (?P<幾>{_數}) (?:are|were) (?P<樣>[a-z]+)\\.$', re.I), 3)]

def _有(句: str) -> list:
    句 = re.sub('^(.*\\b(?:contains?|has|have|holds?)) only (?=\\d|[a-z]+ [a-z]+)', '\\1 ', 句)
    if (m := re.match(f'^(?:An?|The) (?P<器>[a-z]+) of (?P<n>{_數}) (?P<物>[a-z]+) (?:has|contains|holds) (?P<列>.+)\\.$', 句)) and sum((_值(x) for x in re.findall(f'\\b({_數}) (?=[a-z])', m['列'], re.I))) == _值(m['n']):
        句 = f"A {m['器']} has {m['列']}."
    句 = re.sub(f'\\b(?:is|are|was) (?:divided|split|cut) into (?={_數} (?:equal|same|congruent)\\b)', 'has ', 句)
    if (m := re.match(f'^(?:Out of|Of|Among) (?:the )?({_數} [a-z ]+?), ({_數} (?:are|were) [a-z]+ and the [a-z]+ (?:are|were) [a-z]+)\\.$', 句, re.I)):
        return [f'There are {_小(m[1])}.', _大(m[2]) + '.']
    for 式, 種 in _有幾個:
        if (m := 式.match(句)):
            頭 = m['前'] if 種 == 1 else f"There are {_小(m['全'])}{m['在'] or ''}" if 種 == 2 else f"A {m['器']} has {m['全']}"
            return [頭 + '.', f"{_大(m['幾'])} of the {m['物']} are {m['樣']}."]
    return [句]

def _合起來抽(句們: list, 物: str) -> list:
    import 文法部件
    from 常識 import 集合
    是 = lambda w: 集合.屬於(w, 物)['值'] == 1 or ('人' in 文法部件.型別(物) and '人' in 文法部件.型別(w))
    出 = []
    for s in 句們:
        m = re.match(f'^(?P<前>.*?\\b)(?P<列>{_數} [a-z]+(?:, {_數} [a-z]+)*,? and {_數} [a-z]+)(?P<後>(?: in [a-z ]+)?)\\.$', s, re.I)
        if m and re.search(':\\s*$', m['前']):
            m = None
        項 = re.findall(f'({_數}) ([a-z]+)', m['列'], re.I) if m else []
        if 項 and all((_單(w) != w and _單(w) != _單(物) and 是(_單(w)) for _, w in 項)):
            們 = [f'{n} are {w}' for n, w in 項]
            出 += [f"{m['前']}{sum((_值(n) for n, _ in 項))} {_複(_單(物))}{m['後']}.", _大(', '.join(們[:-1]) + ' and ' + 們[-1] + '.')]
        else:
            出.append(s)
    return 出

def _號碼(句們: list, 問: str) -> list:
    全 = ' '.join(句們)
    問 = re.sub('\\b(\\d+) or (less|fewer|more|greater|higher|lower)\\b', lambda m: f'less than {int(m[1]) + 1}' if m[2] in ('less', 'fewer', 'lower') else f'greater than {int(m[1]) - 1}', 問)
    m = re.findall('\\b(?:numbered|numbers?|labeled|integers?)(?: from)? 1 (?:to|through|-) (\\d+)\\b', 全, re.I)
    q = re.search("(?:picking|that (?:the |its |it is |it's )?)\\b ?(?:an? )?(?:[a-z]+ (?:with|has) an? )?(?:its number is |number (?:on (?:it|the [a-z]+) )?(?:is |that is )?)?(?P<樣>(?:greater|less|more) than \\d+|even|odd)(?: number| number(?:ed)? [a-z]+)?(?P<成> as a percent)?\\?$", 問)
    if len(m) != 1 or not q or {int(x) for x in re.findall('\\d+', 全)} - {1, int(m[0])}:
        return []
    return [f'A fair {m[0]}-sided die is rolled once.', f"What is the probability of rolling {('a number ' + q['樣'] if 'than' in q['樣'] else 'an ' + q['樣'] + ' number')}{q['成'] or ''}?"]

def _誰有幾張(句: str) -> list:
    m = re.match(f'^(?P<全>{_數}) (?:[a-z]+ )?tickets are (?:in|on) an? [a-z]+,? and (?P<幾>{_數})(?: of them)? belong to (?P<誰>[A-Z][a-z]+)\\.$', 句, re.I)
    return [f"There are {m['全']} tickets.", f"{m['誰']} has {m['幾']} tickets."] if m else [句]

def _中獎(句們: list, 問: str) -> list:
    if not (q := re.match(f'What is the probability that (?P<誰>{_他}) (?:will )?wins?(?: (?:a|the) prize)?(?P<成> as a percent)?\\?$', 問)):
        return []
    出, 改 = ([], 0)
    句們 = [re.sub('\\b(?:slips|entries|stubs)\\b', 'tickets', s) for s in 句們]
    句們 = [t for s in 句們 for t in _誰有幾張(s)]
    if not any((re.match(f'^(?:There (?:are|were) |(?:An?|The) .*?|(?=\\d|{_數} )){_數} (?:[a-z]+ )??tickets\\b(?!.*\\bof\\b)', s, re.I) for s in 句們)):
        return []
    for s in 句們:
        m = re.match(f'^(?:(?P<誰>[A-Z][a-z]+) (?:buys|bought|has|holds) (?P<幾>{_數})(?: of the)? (?P<物>ticket)s?|(?P<幾二>{_數}) of (?:them|the (?P<物二>ticket)s) (?:wins?|are winners)(?: a prize| prizes)?)\\.$', s, re.I)
        if m and (not m['誰'] or m['誰'] == q['誰'] or q['誰'].lower() in ('she', 'he')):
            s, 改 = (f"{_大(m['幾'] or m['幾二'])} of the tickets are winning tickets.", 改 + 1)
        出.append(s)
    return [*出, f"What is the probability of picking a winning ticket{q['成'] or ''}?"] if 改 == 1 else []

def _做的事(字: str) -> tuple:
    w, _, 後 = 字.strip().partition(' ')
    return (詞形.動詞原形(w.lower()) or w.lower(), 後)

def _會做什麼的(身: list, 物: str, 問: str) -> tuple:
    q = re.match(f"What is the probability (?:that (?:the|an?) (?:chosen |selected |picked )?{物}(?: [a-z]+ed| chosen)?(?P<不> (?:does not|doesn't))? (?!is |was |will )(?P<事>[a-z]+ .+?)|of (?P<不二>not )?picking an? {物} (?:who|that|which) (?P<事二>[a-z]+ .+?))(?P<成> as a percent)?\\?$", 問)
    if not q:
        return (身, 問)
    事 = _做的事(q['事'] or q['事二'])
    沒抽 = [s for s in 身 if s != '<抽>']
    if 事[0] in ('have',) and re.search('\\d', 事[1]) or sum((len(re.findall(f'\\b(?:{_數})\\b', s, re.I)) for s in 沒抽)) != 2:
        return (身, 問)
    多 = _複(_單(物))
    for i, s in enumerate(身):
        m = re.match(f'^(?P<前>.*?\\b(?P<全>{_數}) {多}(?: (?:in|on|at) (?:an?|the|his|her) [a-z]+)?),? and (?P<幾>{_數}) of (?:them|these|those) (?P<事>[a-z]+ .+)\\.$|^(?P<幾二>{_數}) of (?:the|these|those) (?P<物二>[a-z]+) (?P<事二>[a-z]+ .+)\\.$|^(?P<幾三>{_數}) of them (?P<事三>[a-z]+ .+)\\.$|^(?P<幾四>{_數}) {多} (?P<事四>[a-z]+ .+)\\.$|^(?P<幾五>{_數}) of the (?P<全二>{_數}) {多}(?: (?:in|on|at) (?:an?|the|his|her) [a-z]+)? (?P<事五>[a-z]+ .+)\\.$', s, re.I)
        if not m or (m['物二'] and m['物二'] != 多):
            continue
        幾, 這事 = next(((m[a], m[b]) for a, b in (('幾', '事'), ('幾二', '事二'), ('幾三', '事三'), ('幾四', '事四'), ('幾五', '事五')) if m[a]))
        if _做的事(這事) != 事:
            continue
        全 = [m['前'] + '.'] if m['前'] else [f"There are {m['全二']} {多}."] if m['全二'] else []
        別 = [t for t in 沒抽 if t != s]
        if not 全 and (not (len(別) == 1 and re.search(f'\\b{_數} {多}\\b', 別[0], re.I))):
            return (身, 問)
        return ([*身[:i], *全, f'{_大(幾)} of the {多} are special.', *身[i + 1:]], f"What is the probability of {('not ' if q['不'] or q['不二'] else '')}picking a special {物}{q['成'] or ''}?")
    return (身, 問)

def _冒號後面(身: list, 物: str, 問: str) -> list:
    出 = []
    for s in 身:
        m = re.match(f'^(?:An? [a-z]+ (?:holds|has|contains) )?(?P<n>{_數}) (?P<物>[a-z]+)(?: [a-z ]+)?: (?P<列>.+)\\.$', s, re.I)
        項 = [k for x in re.split(',? and |, ', m['列']) if (k := re.match(f'^({_數}) ([a-z]+) ([a-z]+)$', x, re.I))] if m else []
        種 = [(k[1], k[3] if k[2] in ('are', 'is') else _單(k[3]) + ' ' + m['物']) for k in 項]
        求 = [(n, w) for n, w in 種 if re.search(f'\\b{w.split()[0]}\\b', 問)]
        if 項 and _單(m['物']) == _單(物) and (sum((_值(n) for n, _ in 種)) == _值(m['n'])) and (len(求) == 1):
            出 += [f"There are {m['n']} {m['物']}.", f"{_大(求[0][0])} of the {m['物']} are {求[0][1]}."]
        else:
            出.append(s)
    return 出

def _沒用的拿掉(身: list, 問: str) -> list:
    字們 = lambda s: {_單(w) for w in re.findall('[a-z]+', s.lower())} - {'the', 'a', 'an', 'is', 'are', 'be', 'it', 'of', 'in', 'and'}
    有數 = lambda s: re.search(f'\\d|\\b{_數}\\b', s, re.I)
    return [s for i, s in enumerate(身) if s == '<抽>' or 有數(s) or re.search("\\b(?:not|no|never|same|size|random)\\b|n't\\b", s) or 字們(s) & (字們(問) | {w for j, t in enumerate(身) if j != i and 有數(t) for w in 字們(t)})]

def 問機會(問: str) -> bool:
    return bool(_問.search(問))

def 照題(題: str) -> str:
    if not _問.search(題):
        return 題
    import 抽的認字
    if (新 := 抽的認字.換(題)):
        return 新
    import 題文正規
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    if len(句們) < 1 or not _問.search(句們[-1]) or any((_問.search(x) and 'equally likely' not in x for x in 句們[:-1])):
        return 題
    前, 問 = _問法(句們[-1])
    if not 問:
        return 題
    身, 物, 抽了 = ([], '', 0)
    for s in [*句們[:-1], *([前] if 前 else [])]:
        if (一 := _抽句(s)) is None:
            身 += _有(s)
            continue
        物, 抽了 = (一[0] or 物, 抽了 + 1)
        身 += [*一[1], '<抽>']
    if 抽了 > 1 or (not 抽了 and any((_是抽(w) for s in 身 for w in re.findall('[a-z]+', s)))):
        return 題
    if re.search('\\bland', 問):
        身 = [s for s in 身 if not re.match(f'^(?:(?:The|An?) [a-z]+ (?:is|was) spun|{_他} spins? (?:the|an?|it)(?: [a-z]+)?|{_他} spun (?:the|an?|it)(?: [a-z]+)?)(?: once| one time)?\\.$', s)]
    問, 物, 有 = _問中(問, 物, re.search('\\b(?:die|number cube)\\b', ' '.join(身)) is not None)
    身 = [x for x in 有 if x] + 身
    if (not 物 or 物 == 'one') and (冒 := next((m for s in 身 if (m := re.match(f'^{_數} ([a-z]+)(?: [a-z ]+)?: ', s, re.I))), None)):
        物 = _單(冒[1])
        問 = re.sub('\\bone(?=\\?| is| as a)', 物, 問)
    if not 物 or 物 == 'one':
        數的 = {_單(w) for s in 身 for w in re.findall(f'\\b{_數} (?:[a-z]+ )*?([a-z]+s)(?=[.,]| in\\b| and\\b)', s, re.I)}
        物 = 數的.pop() if len(數的) == 1 else ''
        問 = re.sub('\\bone(?=\\?| is| as a)', 物 or 'one', 問)
    if 抽了 and (not 物):
        return 題
    if not 抽了 and 物 and ('picking' in 問 or '' in 有):
        身.append('<抽>')
    沒抽 = [s for s in 身 if s != '<抽>']
    if (新 := (_號碼(沒抽, 問) or _中獎(沒抽, 問))):
        return ' '.join(新) if 'die' in 新[0] else ' '.join([*新[:-1], 'One ticket is picked at random.', 新[-1]])
    if 物:
        身, 問 = _會做什麼的(身, 物, 問)
        身 = _合起來抽(_沒用的拿掉(_冒號後面(身, 物, 問), 問), 物)
    身 = [re.sub('\\b(die|cube)(?:,)? (?:labeled|numbered|marked)(?: from)? 1 (?:to|through) 6\\b', '\\1', s) for s in 身]
    身 = [re.sub('\\b(?P<冠>[Aa]) (?:fair |standard )?(?:number cube|(?:fair |standard )?die)(?= is\\b)', '\\1 fair 6-sided die', s) for s in 身]
    return ' '.join((f'One {物} is picked at random.' if s == '<抽>' else s for s in 身)) + ' ' + 問
if __name__ == '__main__':
    import sys
    for q in sys.argv[1:]:
        print(照題(q))

def _抽說得出(題: str, 句: str) -> str:
    return '問的就是抽這一下' if re.search('(?i)\\bat random\\.$', 句) and (not re.search('(?i)\\b(?:then|second|another|two|back|replac\\w+|first)\\b', 題)) else ''
照題.說得出 = _抽說得出
