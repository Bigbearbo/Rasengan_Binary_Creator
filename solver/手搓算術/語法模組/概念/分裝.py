# -*- coding: utf-8 -*-
import re
from functools import lru_cache
import 載入
_數 = '(?:\\d+(?:\\.\\d+)?(?:/\\d+)?|half)'

@lru_cache(1)
def _字() -> dict:
    return 載入.表('概念/分裝.json')

def _或(項: str) -> str:
    return '(?:' + '|'.join(sorted(_字()[項], key=len, reverse=True)) + ')'

@lru_cache(None)
def _量(w: str):
    import 單位換算
    u = 單位換算.單位(w.lower()) or 單位換算.單位(w.lower() + 's')
    return u if u and re.match('重|質|容|長', u.dim) else None

@lru_cache(None)
def _好幾個(w: str) -> bool:
    import 詞形
    from .塗方塊 import 字表 as _塗字
    幹 = 詞形.幹(w)
    return bool(幹) and 幹 != w and (幹 not in _塗字()['立體']) and (not _量(w) or w in ('cups',))

def _多少(數: str, 單: str) -> str:
    u = _量(單)
    return f'half a {u.english[0]}' if 數.lower() == 'half' else f"{數} {(u.english[1] if 數 not in ('1', '1/2') else u.english[0])}"

def _總量(題: str, 單: str) -> tuple:
    們 = [m for m in re.finditer('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?[ -]([A-Za-z]+)\\b(?: (?:[a-z]+ )?of ([a-z]+))?', 題) if (u := _量(m[1])) and u.dim == _量(單).dim]
    物 = {m[2] for m in 們 if m[2]}
    return (bool(們), 物.pop() if len(物) == 1 else '')

def _份在後(句: str, 題: str) -> str:

    def 換(m):
        if not _量(m['單']) or not _好幾個(m['份']) or (not _總量(題.replace(m[0], ' '), m['單'])[0]):
            return m[0]
        return f"{m['進']} {m['份']} of {_多少(m['數'], m['單'])}"
    樣 = f"\\b(?P<進>{_或('進去')}) (?:{_或('差不多的')} )?"
    新 = re.sub(f'{樣}(?P<數>{_數})[- ](?P<單>[A-Za-z]+)[- ](?P<份>[a-z]+)\\b(?: each)?', 換, 句)
    新 = re.sub(f"{樣}(?P<份>[a-z]+),? {_或('裝著')} (?P<數>{_數})(?: an?)? (?P<單>[A-Za-z]+)\\b(?: each)?(?! of)", 換, 新)
    if 新 != 句 and (m := re.match(f'An? (?P<數>{_數})[- ](?P<單>[a-z]+) [a-z]+ of (?P<物>[a-z]+) (?P<是>is|was) ', 新)) and _量(m['單']):
        新 = f"{_多少(m['數'], m['單'])} of {m['物']} {('are' if m['是'] == 'is' else 'were')} {新[m.end():]}"
    return 新

def _份在問句(問: str, 題: str) -> str:
    m = re.match(f'(?i)how many (?P<整>(?:full|whole|complete) )?(?P<數>{_數})[- ](?P<單>[a-z]+) (?P<份>[a-z]+) (?P<後>[^?]*)\\?$', 問)
    if not m or not _量(m['單']) or (not _好幾個(m['份'])):
        return 問
    if len({x[1] for x in re.finditer(f"({_數})[- ]{m['單']} {m['份']}\\b", 題)}) > 1:
        return 問
    有, 物 = _總量(題.replace(m[0][:m.start('後')], ' '), m['單'])
    if not 有:
        return 問
    import 詞形
    後, 前 = (m['後'], '')
    if (拿 := re.search(f"^(?P<留>.*?),? {_或('拿出來')} (?P<全>\\d[\\d,.]* [A-Za-z]+ of [a-z]+)$", 後)):
        後, 前 = (拿['留'], f"There are {拿['全']}. ")
    return f"{前}Each {詞形.幹(m['份'])} holds {_多少(m['數'], m['單'])}{(f' of {物}' if 物 else '')}. How many {m['整'] or ''}{m['份']} {後}?"

def _幾個一份(身: list, 問: str) -> tuple:
    import 詞形
    from 事實行說話 import 複
    新, 份們 = ([], set())
    for s in 身:
        m = re.search('^(?P<前>.*?\\b(?P<全>\\d[\\d,]*) (?P<物>[a-z]+)\\b.*?) (?P<數>\\d+)(?: (?P=物))? (?:to|in) (?:an?|each|every) (?:full )?(?P<份>[a-z]+)\\.$', s)
        if m and 詞形.單(m['物']) != m['物'] and (not _量(m['份'])) and re.search('(?:ed|en|ut)$', m['前'].split(m['物'], 1)[1].strip()):
            份們.add(m['份'])
            s = f"{m['前']} into {複(m['份'])} of {m['數']} {m['物']}."
        新.append(s)
    for w in 份們 | {詞形.單(m[1]) for s in 身 for m in re.finditer('\\b(?:in|into) ([a-z]+s) of \\d+', s)}:
        問 = re.sub(f'(?i)^(how many [a-z]+) (?:are|remain|will be)(?: left)? (?:outside|out of) (?:the |of the )?(?:full )?{複(w)}\\?$', '\\1 are left over?', 問)
    return (新, 問)

def _兩種大小(身: list, 問: str) -> None:
    for s in 身:
        m = re.search(f"\\b{_或('進去')} (?P<甲>{_數})[- ](?P<單>[A-Za-z]+) (?:and|or) (?P<乙>{_數})[- ](?P<單二>[A-Za-z]+)[- ](?P<份>[a-z]+)\\b", s)
        if not m or not _量(m['單']) or (not _量(m['單二'])) or (m['甲'] == m['乙'] and m['單'] == m['單二']):
            continue
        if re.match(f"(?i)how many {m['份']}\\b", 問) and len(re.findall('\\d+(?:\\.\\d+)?', ' '.join([*身, 問]))) == 3 and (not re.search(f"(?i)\\b{_或('兩種一樣多')}\\b", ' '.join(身))):
            from 事實種類 import 分不清
            raise 分不清(f"題目沒說 {m['甲']} {m['單']} 和 {m['乙']} {m['單二']} 的 {m['份']} 各裝了幾個")

def 照題(題: str) -> str:
    import 題文正規
    if not 題.isascii() or not re.search(f'(?i)\\b{_數}(?: an?)?[- ][a-z]+', 題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    _兩種大小(身, 問)
    原身, 原問 = (身, 問)
    身, 問 = _幾個一份(身, 問)
    新 = [*(_份在後(s, 題) for s in 身), _份在問句(_份在後(問, 題), 題)]
    if (m := re.match(f"(?i)(how many (?P<份>[a-z]+)) {_或('分出幾份')}\\?$", 新[-1])):
        新[-1] = f'{m[1]} are there?' if re.search(f"\\b{_或('進去')} {m['份']}\\b", ' '.join(新[:-1])) else 新[-1]
    return ' '.join(新) if 新 != [*原身, 原問] else 題

@lru_cache(1)
def _留的動() -> tuple:
    from 詞形通用 import 生
    形 = ('原形', '現在三單', '進行', '過去')
    return tuple(({生(v, 'v', f): f for f in 形 for v in _字()[項]} for 項 in ('留起來', '留給')))

def 先留起來(題: str) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    if not 句們 or not re.search(f"(?i)\\baside\\b|\\b(?:{'|'.join(_留的動()[1])}) \\d+ (?:[a-z]+ )?for ", 題):
        return 題
    from 詞形通用 import 生
    成 = 'use' if re.search(f"(?i)\\b{_或('問剩')}\\b", 句們[-1]) else 'keep'
    旁, 給 = ('|'.join(sorted(x, key=len, reverse=True)) for x in _留的動())
    形 = {**_留的動()[1], **_留的動()[0]}

    def 換(m):
        原 = bool(re.search(f"(?i)\\b{_或('還沒做')} (?:[a-z]+ ){{0,3}}$", m.string[:m.start()]))
        的 = 形[m['動'].lower()]
        物 = next((v for k, v in m.groupdict().items() if k != '動' and v), '')
        return f"{生(成, 'v', '原形' if 原 and 的 == '過去' else 的)} {物}".rstrip()

    def 一句(原句):
        s = 原句
        if re.search(f"(?i)\\b{_或('每多久')}\\b|\\$|%|\\b(?:dollars?|cents?|money|half|third|quarter)\\b|\\d/\\d", s):
            return s
        s = re.sub(f'(?i)\\b(?P<動>{旁}) (?:aside (?P<物>\\d+)|(?P<物二>\\d+(?: [a-z]+){{0,3}}?) aside)\\b', 換, s)
        s = re.sub(f'(?i)\\b(?P<動>{給}) (?P<物>\\d+(?: [a-z]+)?)(?= for (?:his|her|their|its|the|an?|[A-Z][a-z]+)\\b)', 換, s)
        s = re.sub(f'^(?:After|Having) (?P<動>keeping|using) (?P<物>\\d+(?: [a-z]+){{0,4}}), (?P<誰>[a-z]+|[A-Z][a-z]+|the [a-z]+) ', lambda m: f"{m['誰'][0].upper()}{m['誰'][1:]} {('keeps' if m['動'] == 'keeping' else 'uses')} {m['物']}. {m['誰'][0].upper()}{m['誰'][1:]} ", s) if 'aside' in 原句 else s
        return re.sub(f'(?i)(?<!are )(?<!were )(?<!is )\\b(?P<動>{旁}) aside(?=\\?)', 換, s)
    新 = [*map(一句, 句們)]
    if 新[:-1] != 句們[:-1]:
        新[:-1] = [re.sub('^((?:He|She|[A-Z][a-z]+|The [a-z]+) (?:keeps|kept|uses|used) \\d+(?: [a-z]+)?) for (?:his|her) (?P<誰>[a-z]+)\\.$', lambda m: m[1] + '.' if 舊 != m.string and (not re.search(f"\\b{m['誰']}\\b", ' '.join([*句們[:i], *句們[i + 1:]]))) else m[0], x) for i, (舊, x) in enumerate(zip(句們, 新[:-1]))]
        新[-1] = re.sub(f"(?i)^(how many [a-z]+) {_或('可以賣')}\\?$", '\\1 are left to sell?', 新[-1])
    return ' '.join(新)
