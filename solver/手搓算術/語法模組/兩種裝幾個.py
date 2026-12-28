# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_倍字 = '(?:twice|double|triple|half|(?:a |one |two |three )?(?:third|quarter|thirds|quarters)|\\d+ times|\\d+/\\d+)'
_冠 = '(?:An?|Each|Every|One|The)'
_甲句 = re.compile(f'^(?P<誰>{_冠} [a-z][a-z -]*?) (?P<動>[a-z]+(?: up| in)?) (?P<數>\\d+) (?P<物>[a-z]+(?: [a-z]+)?)\\.$')
_乙句 = re.compile(f'^(?P<誰>{_冠} [a-z][a-z -]*?) (?P<動>[a-z]+(?: up| in)?) (?:(?P<倍>{_倍字}) (?:as (?:many|much)|the (?:number|amount) of)(?: (?P<物>[a-z]+(?: [a-z]+)??))?|(?P<差>\\d+) (?:(?P<向>more|fewer|less)(?: (?P<物二>[a-z]+(?: [a-z]+)??))?|(?P<物三>[a-z]+) (?P<向二>more|fewer|less)))(?: (?:as|than) (?P<比>(?:an?|each|every|one|the) [a-z][a-z -]*?)(?: (?:does|do|holds?|has|can))?)?\\.$')

def _名(誰: str) -> str:
    return re.sub('(?i)^(?:an?|each|every|one|the) ', '', 誰).strip()

def _幾個(名: str, 文: str) -> list:
    import 詞形
    *修, 頭 = 名.split()
    return [m[1] for m in re.finditer(f"\\b(\\d+) {''.join((re.escape(x) + ' ' for x in 修))}([a-z]+)\\b", 文) if (詞形.幹(m[2]) or m[2]) == 頭]

def _只問一種(名們: list, 問: str) -> bool:
    說到 = [名 for 名 in 名們 if re.search(f'\\b{re.escape(名)}(?:s|es)?\\b', 問)]
    return len(說到) == 1 or any((re.search(f'\\b(?:an?|each|every|one) {re.escape(名)}\\b', 問) for 名 in 名們))

def _一共(甲: list, 問: str, 物: str, 問一題) -> str:
    if not re.match(f'How (?:many|much) (?:more |fewer )?{re.escape(物)}\\b', 問) or re.search('\\b(?:left|remain\\w*|each|another|need\\w*|every|per)\\b', 問):
        return ''
    if re.match('How (?:many|much) (?:more|fewer) ', 問):
        if len(甲) != 2 or ' than ' not in 問:
            return ''
        值 = [問一題(f'There are {n} bags with {k} marbles each. How many marbles are there in all?')['答'] for n, k in 甲]
        return f'Tom has {max(值, key=int)} marbles. Leo has {min(值, key=int)} marbles. How many more marbles does Tom have than Leo?' if all((re.fullmatch('\\d+', str(v)) for v in 值)) else ''
    return 'There are ' + ' and '.join((f'{n} {器} with {k} marbles each' for (n, k), 器 in zip(甲, ('boxes', 'bags')))) + '. How many marbles are there in all?'

def 先算(題: str, 問一題) -> str:
    import 題文正規
    from 比例的說法 import _寫成數字
    if not re.search('\\b(?:as many|as much|more|fewer|less|number of|amount of)\\b', 題) or not 題.isascii():
        return ''
    *身, 問 = [_寫成數字(x) for x in 題文正規.切句(題)] or ['']
    if not 2 <= len(身) <= 4 or not re.match('How\\b', 問):
        return ''
    甲們 = {i: m for i, x in enumerate(身) if (m := _甲句.match(x))}
    乙們 = {i: m for i, x in enumerate(身) if i not in 甲們 and (m := _乙句.match(x))}
    if len(乙們) != 1:
        return ''
    (j, 乙), = 乙們.items()
    中 = [m for m in 甲們.values() if _名(m['誰']) == _名(乙['比'])] if 乙['比'] else [m for i, m in 甲們.items() if i == j - 1]
    if len(中) != 1 or 中[0]['動'] != 乙['動'] or _名(中[0]['誰']) == _名(乙['誰']):
        return ''
    甲 = 中[0]
    物 = 乙['物'] or 乙['物二'] or 乙['物三']
    if 物 and 物 != 甲['物'] or not _幾個(_名(乙['誰']), ' '.join([*身[j + 1:], 問])):
        return ''
    if re.search('(?i)\\b(?:more|fewer|less|than|as many|as much|not|except|if)\\b', ' '.join([*(x for i, x in enumerate(身) if i != j), 問])):
        return ''
    說 = f"{乙['倍']} as many marbles as Tom" if 乙['倍'] else f"{乙['差']} {('more' if (乙['向'] or 乙['向二']) == 'more' else 'fewer')} marbles than Tom"
    果 = 問一題(f"Tom has {甲['數']} marbles. Leo has {說}. How many marbles does Leo have?")
    if 果['判'] != '答' or not re.fullmatch('\\d+', str(果['答'])):
        return ''
    身[j] = f"{乙['誰']} {乙['動']} {果['答']} {甲['物']}."
    後 = ' '.join([*(x for i, x in enumerate(身) if i != j and 甲們.get(i) is not 甲), 問])
    份們 = [(n, k) for 名, k in ((_名(甲['誰']), 甲['數']), (_名(乙['誰']), str(果['答']))) for n in _幾個(名, 後)]
    if _只問一種([_名(甲['誰']), _名(乙['誰'])], 問):
        return ' '.join([*身, 問])
    if len(份們) == len(re.findall('\\d+', 後)) and len(份們) <= 2 and (換 := _一共(份們, 問, 甲['物'], 問一題)):
        return 換
    if len(份們) == 1:
        for i, x in enumerate(身):
            if (m := re.match(f'^([A-Z][a-z]+) (?:fills|filled|has|had|buys|bought|packs|packed|gets|got) {份們[0][0]} [a-z ]+\\.$', x)):
                共 = 問一題(f'There are {份們[0][0]} bags with {份們[0][1]} marbles each. How many marbles are there in all?')['答']
                if i > j and re.fullmatch('\\d+', str(共)):
                    return ' '.join([f"{m[1]} has {共} {甲['物']}.", *身[i + 1:], 問])
    return ' '.join([*身, 問])
