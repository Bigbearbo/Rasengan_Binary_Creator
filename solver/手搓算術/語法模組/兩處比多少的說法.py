# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 詞形
_幾倍 = {'twice': 'twice', 'double': 'twice', 'triple': '3 times', 'half': 'half', 'one-half': 'half', 'one-third': '1/3', 'a third': '1/3', 'one-fourth': '1/4', 'a quarter': '1/4', 'one-quarter': '1/4'}
_倍 = f"(?:(?P<n>\\d+) times|(?P<分>1/\\d+)|(?P<倍>{'|'.join(_幾倍)}))"
_冠 = '(?:the|a|an|one)'
_字 = '(?!(?:as|that|and|in|on|at|of|than|has|have|holds?|contains?|is|are|the|a|an|there|each|every|per)\\b)[a-z][a-z-]*'
_處 = f'{_冠} (?:{_字} ){{1,2}}{_字}'
_有 = '(?:has|have|had|holds?|held|contains?|contained|seats?)'
_物 = f'{_字}(?: {_字})?'
_在 = '(?:in|on|at|inside)'

def _數(句: str) -> str:
    import 數詞
    表 = {w: n for n, w in enumerate(數詞.一到(20), 1) if n > 1} | {k: v for k, v in 數詞.十.items()}
    句 = re.sub(f"\\b({'|'.join(數詞.十)})-({'|'.join((k for k, v in 數詞.個.items() if 0 < v < 10))})\\b", lambda m: str(數詞.十[m[1]] + 數詞.個[m[2]]), 句)
    return re.sub(f"\\b({'|'.join(sorted(表, key=len, reverse=True))})\\b(?!-)", lambda m: str(表[m[1]]), 句)

def _單(w: str) -> str:
    return 詞形.幹(w) or w

class _不歸我(Exception):
    pass

class _處們:

    def __init__(self):
        self.頭, self.們 = ('', [])

    def 認(self, 寫: str) -> int:
        字 = re.sub(f'^{_冠} ', '', 寫.strip()).split()
        頭, 前 = (_單(字[-1]), tuple(字[:-1]))
        if 頭 == 'one' and self.頭:
            字, 頭 = ([*字[:-1], self.頭], self.頭)
        if not 前 or 頭 == 'one' or (self.頭 and 頭 != self.頭):
            raise _不歸我
        self.頭 = 頭
        for i, (x, _) in enumerate(self.們):
            if x == 前:
                return i
        if len(self.們) == 2:
            raise _不歸我
        self.們.append((前, ' '.join(字)))
        return len(self.們) - 1

    def 說到(self, 句: str) -> set:
        字們 = set(re.findall('[a-z-]+', 句))
        return {i for i, (x, _) in enumerate(self.們) if set(x) - set(self.們[1 - i][0]) and set(x) - set(self.們[1 - i][0]) <= 字們}

def _倍數(m) -> str:
    return f"{m['n']} times" if m['n'] else m['分'] if m['分'] else _幾倍[m['倍']]

def _讀(身: list, 處: _處們) -> tuple:
    物, 件 = ('', [])

    def 同(x):
        nonlocal 物
        if not x:
            return
        if 物 and _單(x.split()[-1]) != _單(物.split()[-1]):
            raise _不歸我
        物 = 物 or x
    for s in 身:
        s = _數(s.rstrip('. ').lower())
        s = re.sub(f'^(there (?:are|were) .+?),? and (?={_倍} (?:that|as) )', '\\1. there are ', s)
        for 段 in s.split('. '):
            if (m := (re.fullmatch(f'(?P<處>{_處}) {_有} (?P<幾>\\d+) (?P<物>{_物})', 段) or re.fullmatch(f'there (?:are|were) (?P<幾>\\d+) (?P<物>{_物}) {_在} (?P<處>{_處})', 段))):
                同(m['物'])
                件.append((處.認(m['處']), '有', m['幾'], None))
            elif (m := (re.fullmatch(f'(?P<處>{_處}|it) {_有} {_倍} (?:(?:as (?:many|much)|that many|that much)(?: (?P<物>{_物}))?|that number(?: of (?P<物二>{_物}))?|the number (?:of (?P<物三>{_物}) )?{_在} (?P<乙二>{_處}))(?: as (?:{_在} )?(?P<乙>{_處}))?', 段) or re.fullmatch(f'there (?:are|were) {_倍} (?:(?:as many|that many)(?: (?P<物>{_物}))?|that number(?: of (?P<物二>{_物}))?) {_在} (?P<處>{_處})(?: as (?:{_在} )?(?P<乙>{_處}))?', 段))):
                g = m.groupdict()
                甲 = 件[-1][0] if m['處'] == 'it' and 件 else 處.認(m['處'])
                for x in (g.get('物'), g.get('物二'), g.get('物三')):
                    同(x)
                乙 = g.get('乙') or g.get('乙二')
                件.append((甲, '倍', _倍數(m), 處.認(乙) if 乙 else None))
            elif (m := re.fullmatch(f'(?P<處>{_處}|it) {_有} (?P<幾>\\d+) (?P<向>more|fewer|less) (?P<物>{_物}) than (?:{_在} )?(?P<乙>{_處})', 段)):
                甲 = 件[-1][0] if m['處'] == 'it' and 件 else 處.認(m['處'])
                同(m['物'])
                件.append((甲, '多' if m['向'] == 'more' else '少', m['幾'], 處.認(m['乙'])))
            else:
                raise _不歸我
    if len(處.們) != 2 or len(件) != 2 or (not 物) or ({a for a, *_ in 件} == {0} and (not any((乙 for *_, 乙 in 件))) and all((k == '有' for _, k, *_ in 件))):
        raise _不歸我
    if all((k == '有' for _, k, *_ in 件)):
        raise _不歸我
    if any((乙 == 甲 for 甲, _, _, 乙 in 件)):
        raise _不歸我
    return (物, 件)

def _讀問(問: str, 處: _處們, 物: str) -> tuple:
    低 = _數(問.lower().rstrip('? '))
    m = re.match(f'how (?:many|much) (?:(?P<向>more|fewer|less) )?(?P<物>{_物})?', 低)
    if not m or re.search('\\d', re.sub(f'\\b(?:the |these |all |all the )?2 (?={re.escape(處.頭)})', '', 低)) or re.search('\\b(?:left|now|if|after|each|another|total cost|times|many times|1 [a-z]+)\\b', 低):
        raise _不歸我
    問物 = next((w for w in re.findall('[a-z-]+', 低) if _單(w) == _單(物.split()[-1])), '')
    if not 問物 and re.match('how many (?!(?:are|does|do|is|did|were)\\b)', 低):
        raise _不歸我
    說 = 處.說到(低)
    if m['向']:
        甲 = min(說, key=lambda i: 低.index(max(處.們[i][0], key=len))) if 說 else None
        if 甲 is None:
            raise _不歸我
        return ('多' if m['向'] == 'more' else '少', 甲)
    if re.search(f'\\b(?:both|together|altogether|in all|in total|combined|(?:the |all )?2 (?:[a-z]+ )?{re.escape(處.頭)}(?:s|es)?)\\b', 低):
        return ('一共', None)
    if len(說) == 1:
        return ('一個', 說.pop())
    if len(說) == 2:
        return ('一共', None)
    raise _不歸我

def 換(題: str) -> tuple:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if not 身 or len(身) > 2 or (not 問.startswith('How ')) or (not re.search(f"(?i)\\b(?:{'|'.join(_幾倍)}|times|1/\\d+)\\b", ' '.join(身))) or re.search('(?<=[a-z,] )[A-Z][a-z]', ' '.join([*身, 問])) or re.search('\\$|%', 題):
        return (題, {})
    處 = _處們()
    try:
        物, 件 = _讀(身, 處)
        問什麼, 哪 = _讀問(問, 處, 物)
    except _不歸我:
        return (題, {})
    名 = ('Tom', 'Leo')
    物 = 物 if _單(物.split()[-1]) != 物.split()[-1] else 物
    句 = []
    for 甲, 種, 值, 乙 in 件:
        乙 = 1 - 甲 if 乙 is None else 乙
        句.append(f'{名[甲]} has {值} {物}.' if 種 == '有' else f'{名[甲]} has {值} as many {物} as {名[乙]}.' if 種 == '倍' else f"{名[甲]} has {值} {('more' if 種 == '多' else 'fewer')} {物} than {名[乙]}.")
    句.append({'一個': f'How many {物} does {名[哪 or 0]} have?', '一共': f'How many {物} do Tom and Leo have together?'}.get(問什麼) or f"How many {('more' if 問什麼 == '多' else 'fewer')} {物} does {名[哪]} have than {名[1 - 哪]}?")
    return (' '.join(句), {名[i]: 'the ' + 寫 for i, (_, 寫) in enumerate(處.們)})
