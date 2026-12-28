# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
import 詞形
_表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
_切 = re.compile('[.;?]\\s*|,\\s+(?:but |and |so )?|\\s+(?:but|so)\\s+|\\s+and\\s+(?=(?:[A-Z][a-z]+|the [a-z]+|he|she|they) [a-z]+ \\d)')

def _頭(物: str) -> str:
    字 = 物.split()[-1].lower()
    return 詞形.幹(字) or 字

def _有字(段: str, 哪格: str) -> bool:
    return any((re.search(f'(?i)\\b(?:{w})\\b', 段) for w in _表[哪格]))

def _數和物(段: str) -> list:
    出 = []
    for m in re.finditer('(?<![\\w$.])(\\d+)(?![\\w.]*\\d)((?: [a-z]+){0,3})', 段):
        字們 = []
        for w in m[2].split():
            if w in _表['東西到這裡']:
                break
            字們.append(w)
        出.append((m[1], _頭(字們[-1]) if 字們 else ''))
    return 出

def 照題(題: str) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) < 2 or not (問 := re.search('(?i)\\bhow many\\b[^?]*\\?$', 句們[-1])):
        return 題
    問句, 身 = (問[0], ' '.join([*句們[:-1], 句們[-1][:問.start()].strip(' ,')]))
    問幾 = re.match('(?i)how many (?P<更>more )?(?P<物>[a-z]+) (?:does|do|must|should) (?P<人>[A-Za-z]+) .*\\b(?:need|bring|add|get|buy)\\b', 問句)
    if not 問幾 or re.search('\\d|\\$', 問句 + ('$' if '$' in 身 else '')) or (not _有字(問句, '補齊')):
        return 題
    滿, 有, 頭 = ([], [], _頭(問幾['物']))
    for 段 in filter(None, (re.sub('^(?:If|And|But|So) ', '', x.strip()) for x in _切.split(身))):
        數 = _數和物(段)
        if _有字(段, '會變的') or len(數) > 1:
            return 題
        if not 數:
            continue
        if _有字(段, '裝得下') and 數[0][1] in {頭, *map(_頭, _表['格子'])}:
            滿.append(數[0][0])
        elif _有字(段, '有的') and 數[0][1] in (頭, '') and (有 or 數[0][1]) and (問幾['更'] or not re.match(f"{問幾['人']}\\b", 段)):
            有.append(數[0][0])
        else:
            return 題
    if len(滿) != 1 or not 有:
        return 題
    物 = 問幾['物']
    return ' '.join([f'Tom needs to collect {滿[0]} {物}.', *(f'Tom collected {n} {物}.' for n in 有), f'How many {物} are left to collect?'])

def 要準備幾個(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    做 = '|'.join(sorted(_表['要準備'], key=len, reverse=True))
    m = re.fullmatch(f'How many (?P<還>more )?(?P<x>[a-z]+(?: of [a-z]+)?) (?:(?:are|will be|were) (?:needed|required)(?: (?:for|in) [^?\\d]+)?|(?:does|do|must|should|did|will) (?:(?:the|he|she|they|[A-Z])[a-z]*(?: [a-z]+)?) (?:{做})(?: (?:for|in|to) [^?\\d]+)?)\\?', 問)
    if not m:
        return 題
    每式 = re.compile(f"(?P<誰>(?:Each|Every) (?:[a-z]+ )?[a-z]+) (?P<動>{'|'.join(sorted(_表['每人一份的動作'], key=len, reverse=True))}) (?P<們>\\d+ [a-z ]+?(?:(?:, | and |, and )\\d+ [a-z ]+?)*)\\.")
    中 = [(i, k) for i, x in enumerate(身) if (k := 每式.fullmatch(x))]
    if len(中) == 1 and m['還'] and (中[0][1]['動'] not in ('need', 'needs')):
        i, k = 中[0]
        return ' '.join([*身[:i], f"{k['誰']} needs {k['們']}.", *身[i + 1:], 問]) if not re.search(',| and ', k['們']) else 題
    if len(中) != 1 or m['還'] or (not re.search(f"\\b\\d+ (?:[a-z]+ )?{m['x']}\\b", 中[0][1]['們'])) or any((re.search(f"\\b{m['x']}\\b", x) for i, x in enumerate(身) if i != 中[0][0])):
        return 題
    i, k = 中[0]
    if re.search(',| and ', k['們']):
        return ' '.join([*身[:i], f"{k['誰']} gets {k['們']}.", *身[i + 1:], f"How many {m['x']} are there?"])
    拆 = [f"{k['誰']} needs {k['們']}."]
    return ' '.join([*身[:i], *拆, *身[i + 1:], f"How many {m['x']} are needed?"])

def 先算(題: str, 問一題) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    問 = 句們 and re.search('(?i)\\bhow many more (?P<物>[a-z]+) can (?P<人>[A-Za-z]+) (?P<動>[a-z]+)\\b[^?]*\\?$', 句們[-1])
    if not 問 or re.search('\\d', 問[0]):
        return ''
    頭, 物 = (_頭(問['物']), 問['物'])
    段們 = [re.sub('^(?:If|And|But|So) ', '', x.strip()) for x in re.split('[.;?]\\s*|,\\s+(?:but |and |so )?|\\s+and\\s+(?=[^.]*\\d)', ' '.join([*句們[:-1], 句們[-1][:問.start()].strip(' ,')])) if x.strip()]
    滿, 有, 每次, 幾次 = ([], [], [], [])
    for 段 in 段們:
        次 = re.search('\\b(\\d+) times\\b', 段)
        數 = _數和物(段.replace(次[0], '') if 次 else 段)
        if 次:
            幾次.append(次[1])
        if not 數:
            continue
        if len(數) > 1 or 數[0][1] != 頭:
            return ''
        if re.search('\\bcan (?:only )?(?:get|have|receive|take|earn|make|miss|use)\\b|\\bup to\\b|\\bat most\\b', 段):
            滿.append(數[0][0])
        elif re.search('\\b(?:per (?:instance|time)|each time|every time|for each time)\\b', 段):
            每次.append(數[0][0])
        elif _有字(段, '會變的'):
            return ''
        elif 次 or not (_有字(段, '有的') or re.match(f'\\d+ {物}\\b', 段)):
            return ''
        else:
            有.append(數[0][0])
    if len(滿) != 1 or len(每次) > 1 or len(每次) != len(幾次) or (not (有 or 每次)):
        return ''
    if 每次:
        r = 問一題(f'There are {幾次[0]} bags. Each bag has {每次[0]} {物}. How many {物} are there?')
        if r.get('答') is None or not str(r['答']).isdigit():
            return ''
        有.insert(0, str(r['答']))
    return ' '.join([f'Tom needs to collect {滿[0]} {物}.', *(f'Tom collected {n} {物}.' for n in 有), f'How many {物} are left to collect?'])
