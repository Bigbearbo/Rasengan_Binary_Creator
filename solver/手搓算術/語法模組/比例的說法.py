# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
import 數詞
import 載入
import 詞形
from 基本.查 import 字式
_每 = f"(?:{字式('每一個')})"
_比多 = 字式('比多少')
_比值 = '(?P<比>\\d+(?:(?::| to )\\d+)+)'
_照比 = re.compile(f',? (?:in|into|with|by|at|using) (?:the |a |an )?(?:ratio (?:of )?)?{_比值}(?: ratio)?')
_是比 = re.compile(f'^(?:In [^,]+, )?(?:the|The) ratio (?:of|between) (?P<列>.+?)(?: (?:in|at|on|by|near|inside|outside) (?:a|an|the|his|her|their) [a-z ]+?)? is {_比值}\\.$')
_也是比 = [re.compile(x) for x in (f'^A ratio of {_比值} is (?:formed|made|had) by (?:the number of )?(?P<甲>[a-z ]+?) to (?:the number of )?(?P<乙>[a-z ]+?)\\.$', f'^The (?P<甲>[a-z]+(?: [a-z]+)?)(?: compared)? forms? a ratio of {_比值} (?:to|and|with) the (?P<乙>[a-z ]+?)\\.$', f'^A (?P<甲>[a-z]+)-to-(?P<乙>[a-z]+) ratio of {_比值} is (?:observed|found|seen|had|kept)\\.$')]
_名 = "(?:(?:the|The|a|an) )?[A-Za-z][A-Za-z']*(?: [a-z]+)?"
_列 = f'(?P<列>{_名}(?:, {_名})*,? and {_名})'
混好的 = json.loads(載入.檔('概念/字表_比例.json').read_text(encoding='utf-8'))['混好的']
_停字 = {'the', 'a', 'an', 'section', 'part', 'group', 'seating', 'seat', 'shelf', 'kind', 'type'}

def _大(s: str) -> str:
    return s[:1].upper() + s[1:]
from 詞形 import 單 as _單

def _複(w: str) -> str:
    import 詞形通用
    return 詞形通用.生(_單(w), 'n', '複')

@lru_cache(1)
def _數字式():
    return re.compile('\\b(?:' + '|'.join(sorted((w for w in 數詞.整數詞() if w not in ('a', 'an')), key=len, reverse=True)) + ')\\b', re.I)

def _寫成數字(s: str) -> str:
    from 常識.集合 import 說樣子
    from 英文拆接 import 大數字
    s = 大數字(s)
    那一個 = lambda m: m[0].lower() == 'one' and (前 := s[:m.start()].split()[-1:]) and 說樣子(前[0])
    return _數字式().sub(lambda m: m[0] if 那一個(m) else str(數詞.整數詞()[m[0].lower()]), s)

def 幾成的寫法() -> str:
    分 = '|'.join(sorted(map(re.escape, 數詞.分母字), key=len, reverse=True))
    幾 = '|'.join(sorted(map(re.escape, 數詞.整數詞()), key=len, reverse=True))
    return f'(?:\\d+(?:\\.\\d+)?(?:%| percent)|\\d+/\\d+|half|(?:\\d+|{幾})[- ](?:{分}))'

def _寫成分數(成: str) -> str:
    m = re.fullmatch('([a-z]+|\\d+)[- ]([a-z]+)', 成.lower())
    子 = m and (m[1] if m[1].isdigit() else 數詞.整數詞().get(m[1]))
    return f'{子}/{數詞.分母字[m[2]]}' if m and 子 and (m[2] in 數詞.分母字) else 成

@lru_cache(1)
def _就是式() -> tuple:
    是 = '|'.join(載入.表('概念/漲跌.json')['一部分是'][:-2])
    成 = 幾成的寫法()
    原來 = '(?:(?:the|his|her|their) original [a-z]+(?: of [a-z]+)?|what (?:he|she|they|[A-Z][a-z]+) (?:had|started with|originally had)(?: at first| originally| to begin with| at the start)?|(?:the|all the) [a-z]+ (?:that )?(?:he|she|they|there|[A-Z][a-z]+) (?:had|were|started with)(?: at first| originally| to begin with| at the start)?)'
    數的 = re.compile(f'(?:The |These |Those )?(?:(?:remaining|leftover) )?(?P<n>\\d+) (?:(?P<樣>[a-z]+) )?(?P<物>(?!left\\b|remaining\\b)[a-z]+)(?: (?:that are |that is )?(?:left|remaining))? (?:{是}) (?:only |exactly |just )?(?P<成>{成}) of (?P<全>[^.]+)\\.')
    接的 = re.compile(f'(?P<誰>There|[A-Z][a-z]+) (?P<有>are|is|has|have|had) (?P<n>\\d+) (?P<物>[a-z]+) (?:left|remaining)(?: now)?(?: (?:in|on|at) (?:the|his|her|a) [a-z]+)?(?:, which|\\. (?:This|That|These|Those|They|It)(?: amount)?) (?:{是}) (?:only |exactly |just )?(?P<成>{成}) of {原來}\\.')
    return (數的, 接的)

def _留下或走掉的樣子(字: str) -> bool:
    return 字 in ('remaining', 'leftover') or 字.startswith('un') or (詞形.動詞原形(字) or 字) != 字

def 就是那幾成(題: str) -> str:
    if not 題.isascii() or ' of ' not in 題:
        return 題
    數的, 接的 = _就是式()

    def 接(m):
        if m['誰'] == 'There':
            return f"The {m['n']} {m['物']} are {_寫成分數(m['成'])} of the original {m['物']}."
        他 = 'they' if m['誰'] == 'They' else m['誰'] if m['誰'] in ('He', 'She') else ''
        問他 = re.search('did (he|she|they|[A-Z][a-z]+) have', 題)
        return f"{m['誰']} {m['有']} {m['n']} {m['物']}. This is {_寫成分數(m['成'])} of the {m['物']} {他.lower() or (問他 and 問他[1]) or 'he'} had at first."
    新 = 接的.sub(接, 題)
    if 新 != 題:
        return 新
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    for i, x in enumerate(身):
        if (m := 數的.fullmatch(x)) and (not m['樣'] or _留下或走掉的樣子(m['樣'])) and re.match('(?:the|his|her|their) (?:original|initial|starting)\\b|the (?:total|whole)\\b|what (?:he|she|they|it|[A-Z][a-z]+) (?:had|started with)', m['全']) and re.search('\\b(?:original\\w*|at first|at the start|to begin with|initial\\w*|start(?:ed)? with|starting|before)\\b', 問):
            if re.fullmatch('(?:the|his|her|their) (?:original|initial|starting) (?:balance|number|amount|count|total|stock|supply)(?: of [a-z]+)?|what (?:he|she|they|it|[A-Z][a-z]+) (?:had|started with)(?: at first| originally)?', m['全']):
                身[i] = f"{_寫成分數(m['成'])} of the {m['物']} are chosen. There are {m['n']} chosen {m['物']}."
                問 = re.sub(f"^How many {m['物']} did (?:he|she|they|it|[A-Z][a-z]+) (?:have|start with)(?: at first| originally)?\\?$", f"How many {m['物']} were there at first?", 問)
                continue
            身[i] = f"The {m['n']} {m['物']} are {_寫成分數(m['成'])} of {m['全']}."
    return ' '.join([*身, 問])
寫成數字 = _寫成數字

def _切列(列: str) -> list:
    return [re.sub('^(?:the|a|an) ', '', x.strip(), flags=re.I) for x in re.split(',? and |, | to ', 列) if x.strip()]

def 不是合起來的(名們: list, 物: str) -> bool:
    from 常識 import 集合
    import 文法部件
    物型 = set(文法部件.型別(_單(物)))
    活 = {'人', '動物'}
    for x in 名們:
        尾 = _單(x.split()[-1])
        型 = set(文法部件.型別(尾))
        if 型 and 型 <= 活 and 物型 and (not 物型 & {*活, '一群人', '組織', '地方', '時間', '度量', '錢'}):
            return True
        if ' ' in x and 尾 != x.split()[-1].lower() and (尾 != _單(物)) and 型 and (型 == 物型) and (集合.屬於(尾, _單(物))['值'] != 1) and (集合.屬於(_單(物), 尾)['值'] != 1):
            return True
    return False

def _總稱(名們: list) -> str:
    from 常識 import 集合
    return next((複 for 稱, 複 in (('animal', 'animals'), ('fruit', 'fruits'), ('person', 'people')) if all((集合.屬於(_單(x.split()[-1]), 稱)['值'] == 1 for x in 名們))), 'things')

def _補全名(題) -> None:
    if all((re.fullmatch("[A-Z][a-z]+'s [a-z]+", x) for x in 題.名)) and len({x.split()[1] for x in 題.名}) == 1:
        題.物 = 題.物 or 題.名[0].split()[1].replace('money', '')
        題.名 = [x.split("'")[0] for x in 題.名]
        return
    題.名 = [' '.join(x.split()[:-1]) if ' ' in x and _單(x.split()[-1]) in _停字 else x for x in 題.名]
    if not all(map(_是人名, 題.名)) or any((_單(x) != x.lower() for x in 題.名)):
        題.名 = [x[:1].lower() + x[1:] for x in 題.名]
    末 = 題.名[-1].split()
    if len(末) == 2 and _單(末[1]) != 末[1] and all((' ' not in x and _單(x) == x for x in 題.名[:-1])):
        題.名 = [*(f'{x} {末[1]}' for x in 題.名[:-1]), 題.名[-1]]

def _是人名(w: str) -> bool:
    return re.fullmatch('[A-Z][a-z]+', w) is not None

class _題:

    def __init__(self):
        self.比, self.名, self.全, self.物, self.知, self.單 = ([], [], None, '', None, '')

def _讀比(題: _題, s: str) -> bool:
    if (m := _是比.match(s)):
        題.比, 題.名 = ([int(x) for x in re.split(':| to ', m['比'])], _切列(m['列']))
        return len(題.比) == len(題.名)
    if (m := next((m for 式 in _也是比 if (m := 式.match(s))), None)):
        題.比, 題.名 = ([int(x) for x in re.split(':| to ', m['比'])], [m['甲'], m['乙']])
        return len(題.比) == 2
    if 'ratio' in s and (m := _照比.search(s)):
        題.比 = [int(x) for x in re.split(':| to ', m['比'])]
        餘 = s[:m.start()] + s[m.end():]
        return _讀分的(題, 餘)
    k = '\\$?(\\d+)'
    if (m := re.match(f'^(?:At [^,]+, |In [^,]+, )?[Ff]or {_每} (?:{k} )?([a-z]+(?: [a-z]+)?)(?: (?:in|at|on) (?:the|a|an) [a-z]+)?,? there (?:is|are) {k} ([a-z]+(?: [a-z]+)?)(?P<後>(?:,? and there are (?P<全>\\d+) .+? (?:altogether|in all|in total))?)\\.$', s)):
        題.比, 題.名 = ([int(m[1] or 1), int(m[3])], [m[2], m[4]])
    elif (m := re.match(f'^(?:At [^,]+, |In [^,]+, )?there (?:is|are) {k} ([a-z]+(?: [a-z]+)?) (?:for|to) {_每} (?:{k} )?([a-z]+(?: [a-z]+)?)(?P<後>(?:, (?:and there are|with) (?P<全>\\d+) .+? (?:altogether|in all|in total))?)\\.$', s, re.I)):
        題.比, 題.名 = ([int(m[1]), int(m[3] or 1)], [m[2], m[4]])
    elif (m := re.match(f'^(?P<誰>[A-Z][a-z]+) has {k} ([a-z]+) for {_每} {k} ([a-z]+) (?:that )?(?P<誰二>[A-Z][a-z]+) has\\.$', s)):
        題.比, 題.名, 題.物 = ([int(m[2]), int(m[4])], [m['誰'], m['誰二']], m[3])
        return m[3] == m[5]
    elif (m := re.match(f'^(?P<前>.+?) (?:so that|so) for {_每} {k}(?: [a-z]+)? (?P<甲>[A-Z][a-z]+) (?:gets|receives), (?P<乙>[A-Z][a-z]+) (?:gets|receives) {k}(?: [a-z]+)?\\.$', s)):
        題.比, 題.名 = ([int(m[2]), int(m[5])], [m['甲'], m['乙']])
        前 = re.sub(' between .+$', '', m['前'])
        前 = re.sub('^[A-Z][a-z]+ and [A-Z][a-z]+ (?=[a-z]+ )', '', 前)
        return _讀全(題, 前)
    elif (m := re.match(f'^(?P<全>\\d+) (?P<物>[a-z]+) (?:are|were) [a-z]+ with {k} (?P<甲>[a-z]+(?: [a-z]+)?) for {_每} {k} (?P<乙>[a-z]+(?: [a-z]+)?)\\.$', s)):
        題.比, 題.名, 題.全, 題.物 = ([int(m[3]), int(m[5])], [m['甲'], m['乙']], int(m['全']), m['物'])
        return True
    elif (m := re.match(f'^(?:An?|The) [a-z ]+? (?:makes|uses|has|contains|sells|calls for) {k} (?P<甲>(?:[a-z]+ of )?[a-z]+(?: [a-z]+)?) (?:for|to) {_每} (?:{k} )?(?P<乙>(?:[a-z]+ of )?[a-z]+(?: [a-z]+)?)\\.$', s)):
        甲, 乙 = (m['甲'].split(' of '), m['乙'].split(' of '))
        if len(甲) != len(乙) or (len(甲) > 1 and 甲[0] != 乙[0]):
            return False
        題.比, 題.名 = ([int(m[1]), int(m[3] or 1)], [甲[-1], 乙[-1]])
        if not m[3] and _總稱(題.名) == 'things':
            return False
        if len(甲) > 1:
            題.物 = 甲[0]
        return True
    elif (m := re.match(f'^(?:An?|The) [a-z ]+? is (?:made|mixed|prepared) (?:with|from) {k} parts? (?P<甲>[a-z]+) (?:to|and|for {_每}) {k} parts? (?P<乙>[a-z]+)\\.$', s)):
        題.比, 題.名 = ([int(m[1]), int(m[3])], [m['甲'], m['乙']])
        return True
    elif (m := re.match(f'^(?P<全>\\d+) (?P<物>[a-z]+) .+? so (?:that )?the (?P<甲>[a-z]+) [a-z]+ has (?:(?P<倍>twice)|(?P<幾>\\d+) times) as many (?:[a-z]+ )?as the (?P<乙>[a-z]+) [a-z]+\\.$', s)):
        題.比, 題.名, 題.全, 題.物 = ([2 if m['倍'] else int(m['幾']), 1], [m['甲'], m['乙']], int(m['全']), m['物'])
        return True
    else:
        return False
    if m['全']:
        題.全 = int(m['全'])
        尾 = re.search('\\d+ (.+?) (?:altogether|in all|in total)', m['後'])[1]
        題.物 = 尾 if ' ' not in 尾 else _總稱(題.名)
    return True

def _讀全(題: _題, s: str) -> bool:
    s = _照比.sub('', s)
    數 = re.findall('(?<![\\w-])\\$?\\d+', s)
    if len(數) != 1:
        return False
    if (m := re.search('\\$(\\d+)|\\b(\\d+) dollars?\\b', s)):
        題.全, 題.物 = (int(m[1] or m[2]), 'dollars')
    elif (m := re.search('\\b(\\d+)-([a-z]+)\\b', s)):
        題.全, 題.物 = (int(m[1]), _複(m[2]))
    elif (m := re.search('\\b(\\d+) ([a-z]+)\\b', s)):
        題.全, 題.物 = (int(m[1]), m[2])
    return 題.全 is not None

def _讀分的(題: _題, s: str) -> bool:
    s = re.sub('^(?:The (?:numbers?|amounts?) of |To make [a-z ]+, )', '', re.sub('(\\d+) whole (?=[a-z]+s\\b)', '\\1 ', s.strip()))
    n = len(題.比)
    s = re.sub(f'\\b(?:between|among|into|to|by|onto|on) (?:the |his |her )?{n} (?:different )?(?P<份>[a-z]+)(?: whose [a-z]+ are)?', '<份>', s)
    if (m := re.search(f'(?: split| divided| shared)?,? (?:between|among|into|from|to|to be) {_列}(?= *(?:sections|parts|groups|seating|paint|pieces)?\\.?$)', s)):
        題.名 = _切列(m['列'])
        s = s[:m.start()] + s[m.end():]
    elif (m := re.match(f'^(?:In an? [a-z]+(?: [a-z]+)?, )?{_列}(?: (?:in|at) an? [a-z]+)? (?:are|is) (?:kept |planted |found |mixed |arranged |packed |combined |mixed together )?\\.?$', s.rstrip('.') + ' ')):
        題.名 = _切列(m['列'])
        return len(題.名) == n
    elif (m := re.match(f'^(?P<前>\\d+ [a-z]+) of {_列} (?:are|is|were) [a-z]+\\.?$', s)):
        題.名 = _切列(m['列'])
        s = m['前']
    elif (m := re.match(f'^{_列} (?P<後>(?:share|shared|split|divide|divided|get|received?) .+)$', s)) and all(map(_是人名, _切列(m['列']))):
        題.名 = _切列(m['列'])
        s = m['後']
    elif (m := re.match(f'^(?:An?|The) [a-z]+ (?:(?:mixes|combines|blends|uses)|(?:is|are) (?:made|mixed|prepared) (?:from|with|of|by mixing)) {_列}\\.?$', s)):
        題.名 = _切列(m['列'])
        return len(題.名) == n
    elif (m := re.match(f'^(?P<前>\\d+ [a-z]+) (?:choose|chose|play|take|like|speak) (?P<列>[a-z]+ (?:or|and) [a-z]+)\\.?$', s)):
        題.名 = re.split(' or | and ', m['列'])
        s = m['前']
    if 題.名 and len(題.名) != n:
        return False
    if re.match(f'^The [a-z]+ of (?:the )?{n} [a-z]+ are\\.?$', s):
        return True
    if not re.search('\\d', s):
        return bool(題.名) or '<份>' in s
    return _讀全(題, s)

def _哪一種(題: _題, 字: str):
    w們 = {_單(w) for w in re.findall('[A-Za-z]+', 字)}
    中 = []
    for i, x in enumerate(題.名):
        核 = {_單(w) for w in re.findall('[A-Za-z]+', x)} - _停字
        全部共有 = set.intersection(*({_單(w) for w in re.findall('[A-Za-z]+', y)} for y in 題.名)) if len(題.名) > 1 else set()
        if (核 := (核 - 全部共有)) and 核 <= w們:
            中.append(i)
    return 中

def _讀知(題: _題, s: str, 別句: str) -> bool:
    數 = re.findall('\\$?\\d+', s)
    if len(數) != 1:
        return False
    if (m := re.match(f'^There are (\\d+) (?:{_比多}) (.+?) than (.+)\\.$', s)):
        甲, 乙 = (_哪一種(題, m[2]), _哪一種(題, m[3]))
        if len(甲) != 1 or len(乙) != 1 or 甲 == 乙:
            return False
        題.知 = ('差', int(m[1]), 甲[0], 乙[0])
        return True
    if (m := re.match('^The (shorter|longer|smaller|larger|bigger) [a-z]+ (?:is|has) (\\d+) ([a-z]+)\\.$', s)):
        i = 題.比.index(min(題.比) if m[1] in ('shorter', 'smaller') else max(題.比))
        題.知, 題.物 = ((i, int(m[2])), m[3])
        return True
    中 = _哪一種(題, s)
    n = int(數[0].lstrip('$'))
    if re.match('^(?:There (?:are|is)|It (?:makes|has|uses)|Together,? (?:they|[A-Z][a-z]+ and [A-Z][a-z]+) have|They have|(?:The|A|An) [a-z]+ (?:has|have|contains|holds|uses|used)|Out of|[A-Z][a-z]+ (?:has|have|gets|got)|A [a-z]+ (?:uses|has))\\b', s) is None:
        return False
    if len(中) == 1 and 題.知 is None:
        題.知 = (中[0], n)
        if (m := re.search('\\d+ ([a-z]+) of (?:the )?[a-z]+', s)):
            題.單 = m[1]
        return True
    if 中 and len(中) == len(題.名) and (題.全 is None):
        題.全, 題.物 = (n, _總稱(題.名))
        return True
    if not 中 and 題.全 is None:
        m = re.search('\\d+ ([a-z]+)(?: of (?:the |this )?([a-z]+))?', s)
        import 文法部件
        型 = 文法部件.型別(_單(m[1])) if m else ()
        if m and m[2] and ('容器' in 型 or (_單(m[2]) not in 混好的 and (not re.search(f'\\b{m[2]}\\b', 別句)))):
            return False
        if m and (not m[2]) and ('錢' not in 型) and {'度量', '單位', '容器'} & {*型}:
            return False
        if m and 題.名 and (不是合起來的(題.名, m[1]) or any((' ' in x and _單(x.split()[-1]) not in (x.split()[-1].lower(), _單(m[1])) for x in 題.名))):
            return False
        題.全, 題.物 = (n, 題.物 or ('dollars' if '$' in s else m[1] if m else ''))
        return bool(題.物)
    return False

def _問哪(題: _題, q: str):
    if (m := re.search(f'\\b(?:{_比多}) (.+?) than (.+?)\\?$', q)):
        乙 = _哪一種(題, m[2])
        甲 = [i for i in _哪一種(題, m[1]) if i not in 乙]
        return ('差', 甲[0], 乙[0]) if len(甲) == len(乙) == 1 else None
    if (m := re.search(f"\\bthe ({'|'.join(數詞.第幾)}) [a-z]+", q)):
        k = 數詞.第幾[m[1]]
        return k - 1 if k <= len(題.比) and (not 題.名) else None
    if (m := re.search('\\b(smaller|shorter|lesser|smallest|shortest|larger|longer|bigger|greater|largest|longest|biggest|top|last)\\b', q)):
        if _哪一種(題, q):
            return _哪一種(題, q)[0] if len(_哪一種(題, q)) == 1 else None
        v = min(題.比) if m[1] in ('smaller', 'shorter', 'lesser', 'smallest', 'shortest') else max(題.比)
        return 題.比.index(v) if 題.比.count(v) == 1 and m[1] != 'last' else None
    中 = _哪一種(題, q)
    if len(中) == 1:
        return 中[0]
    if len(中) == len(題.名) > 1 and re.search('\\b(?:altogether|in all|in total|total)\\b', q):
        return '全'
    if not 題.名 and re.match('^How long (?:is|was) the (?:(?:whole|entire|original) )?(?!piece|part|length)[a-z]+(?: at first| before it was cut)?\\?$', q):
        return '全'
    if not 中 and re.search('\\b(?:altogether|in all|in total)\\?$|^How many (?:[a-z]+) are (?:there )?in the [a-z]+\\?$', q):
        return '全'
    return None

def _總稱題(題: _題) -> str:
    return f'How many {_總稱(題.名)} are there?'

def _標(題: _題, i: int, 物: str) -> str:
    from 常識 import 集合
    import 文法部件
    名 = ' '.join((w for w in 題.名[i].split() if w.lower() not in ('the', 'a', 'an')))
    尾 = 名.split()[-1]
    if not 物 or _單(尾) == _單(物) or 集合.屬於(_單(尾), _單(物))['值'] == 1 or ('人' in 文法部件.型別(_單(尾)) and '人' in 文法部件.型別(_單(物))):
        return 名 if not 物 or _單(尾) != 尾.lower() else ' '.join([*名.split()[:-1], _複(尾)])
    頭 = ' '.join((w for w in 名.split() if w.lower() not in _停字)) or 名
    return f"{(_單(頭) if ' ' not in 頭 else 頭)} {物}"

def 後來有動(句們: list, 比在: int) -> bool:
    import 基本
    import 移轉字
    import 螺旋語 as 語
    動 = 移轉字.動詞表()
    import 讀者寫行
    前有幾個 = sum((d.值 is not None for s in 句們[:比在] for d in 讀者寫行.數們(s)))
    for s in 句們[0 if 前有幾個 > 1 else 比在 + 1:]:
        if s == 句們[比在]:
            continue
        行們 = 基本.讀(s)
        做的 = {d['原形'].lower() for d in 語.取欄(行們, '動')}
        if 'join' in 做的 or re.search('\\bequal\\b|\\bas (?:many|much)\\b.* as\\b', s) or any((d['類'] == '移動' for d in 語.取欄(行們, '類'))) or any(((動.get(w) or ('use',))[0] != 'use' for w in 做的)):
            return True
    return False

def 動過的比(題文: str) -> str:
    import 題文正規
    身 = 題文正規.切句(題文)[:-1]
    比在 = next((i for i, x in enumerate(身) if re.search('(?i)\\bratio\\b', x)), None)
    return '比說完以後又有人加進來或走掉，還不會算' if 比在 is not None and 後來有動(身, 比在) else ''

def 照題(題文: str) -> str:
    import 題文正規
    身 = 題文正規.切句(題文)[:-1]
    比在 = next((i for i, x in enumerate(身) if re.search('\\bratio\\b|\\d:\\d', x)), None)
    if 比在 is not None and 後來有動(身, 比在):
        return 題文
    import 比例的認字
    return 新 if (新 := _照句型(題文)) != 題文 else 比例的認字.換(題文) or 比例的認字.一個數(題文) or 題文

def _照句型(題文: str) -> str:
    if not re.search(f'\\bratio\\b|\\d:\\d|\\b{_每}\\b|\\btimes as many\\b|\\btwice as many\\b|\\bparts?\\b', 題文):
        return 題文
    import 題文正規
    句們 = [_寫成數字(x.strip()) for x in 題文正規.切句(題文) if x.strip()]
    if not 2 <= len(句們) <= 4:
        return 題文
    問 = 句們[-1]
    身 = 句們[:-1]
    if (m := re.match('^(?:If|When) ([^,?]+), (how .+\\?)$', 問)):
        身, 問 = ([*身, _大(m[1]) + '.'], _大(m[2]))
    if (m := re.match('^Find (?:the )?number of ((?:.(?!\\bin\\b))+?)(?: in (the .+))?\\.$', 問)):
        問 = f"How many {m[1]} are {('in ' + m[2] if m[2] else 'there')}?"
    if not 問.endswith('?') or not re.match('How\\b', 問) or re.search('(?:\\$|(?<![\\w-]))\\d', 問):
        m = re.match('^How many (?P<單>[a-z]+) of (?P<哪>[a-z]+(?: [a-z]+)?) (?:go with|(?:are|is) (?:needed|used|required) (?:for|with|to make|in)|go in|are in|should be used with) (?P<幾>\\d+) (?P=單) of (?P<對>(?:the )?[a-z]+)\\?$', 問) or re.match('^How much (?P<哪>[a-z]+(?: [a-z]+)?) (?:goes with|is (?:needed|used|required) (?:for|with|to make|in)|is in) (?P<幾>\\d+) (?P<單>[a-z]+) of (?P<對>(?:the )?[a-z]+)\\?$', 問)
        if not m:
            return 題文
        身, 問 = ([*身, f"There are {m['幾']} {m['單']} of {m['對']}."], f"How many {m['單']} of {m['哪']} are there?")
    拆 = []
    for s in 身:
        if (m := re.match('^(?:Out of|In|Among|At) ((?:an? [a-z]+(?: [a-z]+)? of )?\\d+ [a-z]+)(?: (?:in|at) an? [a-z]+)?, (the ratio .+)$', s)):
            拆 += [f"There are {re.search('[0-9]+ [a-z]+$', m[1])[0]}.", _大(m[2])]
        elif (m := re.match('^In (an? [a-z]+(?: [a-z]+)?) of (\\d+ [a-z]+), (the ratio .+)$', s)):
            拆 += [f'There are {m[2]}.', _大(m[3])]
        else:
            拆.append(s)
    題 = _題()
    中 = []
    for i, s in enumerate(拆):
        if not 題.比 and _讀比(題, s):
            中.append(i)
    if len(中) != 1 or len(題.比) < 2 or 0 in 題.比:
        return 題文
    if 題.名:
        _補全名(題)
    for i, s in enumerate(拆):
        if i != 中[0] and (not _讀知(題, s, ' '.join((x for j, x in enumerate(拆) if j != i)))):
            return 題文
    if (題.全 is None) == (題.知 is None):
        return 題文
    求 = _問哪(題, 問)
    if 求 is None:
        return 題文
    物 = 題.物
    人分 = not 題.名 or all(map(_是人名, 題.名))
    if 人分:
        名 = 題.名 or ['Ann', 'Ben', 'Cal', 'Dan'][:len(題.比)]
        if len(名) != len(題.比) or not 物:
            return 題文
        比 = ':'.join(map(str, 題.比))
        列 = ', '.join(名[:-1]) + (',' if len(名) > 2 else '') + ' and ' + 名[-1]
        幾 = lambda i: f'How much does {名[i]} get?' if 物 == 'dollars' else f'How many {物} does {名[i]} get?'
        if 題.全 is None:
            if 題.知[0] == '差' or isinstance(求, tuple):
                return 題文
            標 = [x.lower() for x in ('red', 'blue', 'green', 'white')][:len(名)]
            return 題文 if len(標) < len(名) else f"The ratio of {標[0]} {物} to {標[1]} {物} is {比}. There are {題.知[1]} {標[題.知[0]]} {物}. How many {(物 + ' are there in all' if 求 == '全' else 標[求] + ' ' + 物 + ' are there')}?" if len(名) == 2 else 題文
        首 = f'{列} share {題.全} {物} in the ratio {比}.'
        if isinstance(求, tuple):
            return f'{首} How many more {物} does {名[求[1]]} get than {名[求[2]]}?'
        return 題文 if 求 == '全' else f'{首} {幾(求)}'
    if len(題.名) != len(題.比):
        return 題文
    if 題.單:
        if 題.全 is not None or (求 != '全' and (not re.match(f'How many {題.單} of ', 問))):
            return 題文
        標 = [f'{題.單} of {x}' for x in 題.名]
    else:
        標 = [_標(題, i, 物) for i in range(len(題.名))]
    if len({*標}) != len(標):
        return 題文
    比句 = f"The ratio of {' to '.join(題.名 if 題.單 else 標)} is {':'.join(map(str, 題.比))}."
    if 題.全 is not None:
        首 = f'There are {題.全} {物}. {比句}'
    elif 題.知[0] == '差':
        首 = f'{比句} There are {題.知[1]} more {標[題.知[2]]} than {標[題.知[3]]}.'
    else:
        首 = f'{比句} There are {題.知[1]} {標[題.知[0]]}.'
    if isinstance(求, tuple):
        return f'{首} How many more {標[求[1]]} are there than {標[求[2]]}?'
    if 求 == '全':
        m = re.match('How many ([a-z]+)', _總稱題(題) if len(_哪一種(題, 問)) > 1 else 問)
        return f'{首} How many {m[1]} are there in all?' if m else 題文
    return f'{首} How many {標[求]} are there?'
if __name__ == '__main__':
    import sys
    for q in sys.argv[1:]:
        print(照題(q))
