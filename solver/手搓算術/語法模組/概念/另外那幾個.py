# -*- coding: utf-8 -*-
import re
import 數詞
import 題文正規
_幾 = f'(?:\\d+|{數詞.串(數詞.整數詞())})'
_樣們 = ('plain', 'simple', 'ordinary')

def 連他一起數(題: str) -> str:
    import 句子成分
    if ' other ' not in 題 or not 題.isascii():
        return 題
    m = re.search(f'(?P<名>[A-Z][a-z]+(?:, [A-Z][a-z]+)*),? and (?P<幾>{_幾}) other (?P<物>[a-z]+)\\b', 題)
    if not m:
        return 題
    名們, 旁 = (m['名'].split(', '), 題[:m.start()] + 題[m.end():])
    if not all((句子成分.是人名(w) for w in 名們)) or any((re.search(f'\\b{w}\\b', 旁) for w in 名們)) or (re.search('\\b(?:he|she|him|her|his)\\b', 旁, re.I) and len(re.findall('\\b[A-Z][a-z]+\\b', 旁)) < 2):
        return 題
    幾 = int(m['幾']) if m['幾'].isdigit() else int(數詞.整數詞()[m['幾']])
    return f"{題[:m.start()]}{幾 + len(名們)} {m['物']}{題[m.end():]}"

def 又是不同的(題: str) -> str:
    return re.sub(f'(\\b{_幾} (?P<物>[a-z]+)\\b[^.?!;]*? and (?:[a-z]+ )?{_幾}) different (?=(?P=物)\\b)', '\\1 other ', 題)

def 當成一種(題: str) -> str:
    句們 = 題文正規.切句(題)
    if len(句們) < 2 or not re.search(f'(?i)\\b{_幾} other [a-z]+', ' '.join(句們[:-1])) or (not (樣 := next((w for w in _樣們 if w not in 題.lower()), ''))):
        return 題
    物 = re.search(f'(?i)\\b{_幾} other ([a-z]+)', ' '.join(句們[:-1]))[1]
    前 = 題[:re.search('\\bother (?=[a-z])', 題).start()]
    光 = list(re.finditer(f'(?i)\\b{_幾} (?={re.escape(物)}\\b)', 前))
    if len(光) > 1 or (光 and re.search(f"(?i)\\b(?:the|each|every|these|those) {re.escape(物[:-1] if 物.endswith('s') else 物)}", 題)):
        return 題
    if 光:
        另 = next((w for w in _樣們 if w != 樣 and w not in 題.lower()), '')
        題 = f'{題[:光[0].end()]}{另} {題[光[0].end():]}'
    return re.sub('\\bother (?=[a-z])', f'{樣} ', 題)
