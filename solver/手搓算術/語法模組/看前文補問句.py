# -*- coding: utf-8 -*-
import re
import 詞形
from 基本.查 import 用處的字
_冠 = "(?:[Tt]he|[Aa]n?|[Hh]is|[Hh]er|[A-Z][a-z]+'s)"
_多大 = re.compile(f'^(?P<名>{_冠} [a-z]+(?: [a-z]+)?) (?:is|was) \\d[\\d.]*[- ][a-z]+ (?P<形>long|wide|tall|high|deep)\\b')
_比 = {'longer': {'long'}, 'wider': {'wide'}, 'taller': {'tall', 'high'}, 'higher': {'tall', 'high'}, 'deeper': {'deep'}, 'shorter': {'long', 'tall', 'high'}, 'narrower': {'wide'}}
_鋪的 = '(?:carpet|carpeting|flooring|tile|grass|sod|turf|fabric|cloth|wallpaper|paper)'

def _the(名: str) -> str:
    return re.sub('^(?:[Aa]n?|[Tt]he) ', 'the ', 名)

def _跟誰比(問, 身們):
    m = re.fullmatch(f"How (?:much|many [a-z]+) (?P<比>{'|'.join(_比)}) is (?P<甲>(?:the|his|her|[A-Z][a-z]+'s) [a-z]+(?: [a-z]+)?)\\?", 問)
    if not m:
        return 問
    們 = list(dict.fromkeys((_the(k['名']) for s in 身們 if (k := _多大.match(s)) and k['形'] in _比[m['比']])))
    return f"{問[:-1]} than {next((x for x in 們 if x != m['甲']))}?" if len(們) == 2 and m['甲'] in 們 else 問

def _誰合起來(問, 身們):
    m = re.fullmatch('What is the (?P<合>[a-z]+) (?P<哪種>volume|surface area|area)(?P<尾> in [a-z ]+)?\\?', 問)
    每個 = {w[1] for s in 身們 for w in re.findall('^([A-Za-z]+) ([a-z]+) (?:is|has|measures|covers)\\b', s) if w[0].lower() in 用處的字('每一個')}
    if not m or m['合'] not in 用處的字('全部') or len(每個) != 1:
        return 問
    一個 = 每個.pop()
    們 = {w for s in 身們 for w in re.findall('\\b[a-z]+\\b', s) if w != 一個 and 詞形.幹(w) == 一個}
    return f"What is the {m['合']} {m['哪種']} of the {們.pop()}{m['尾'] or ''}?" if len(們) == 1 else 問

def _沒蓋到(問, 身們):
    m = re.fullmatch('How much (?:of the )?(?P<整>wall|floor|garden|yard|lawn|field|room|page) is (?:left to (?:paint|cover|tile|carpet|mow)|not covered|uncovered)\\?', 問)
    if not m:
        return 問
    們 = {k['小'] for s in 身們 for 式 in (f"^(?:An?|The) (?P<小>[a-z]+)\\b.* (?:in|on) the {m['整']}\\b", f"^(?:An?|The) {m['整']} has an? (?P<小>[a-z]+)\\b", f"^There is an? (?P<小>[a-z]+)\\b.* (?:in|on) the {m['整']}\\b") if (k := re.match(式, s))}
    return f"How much of the {m['整']} is not covered by the {們.pop()}?" if len(們) == 1 else 問

def _換說法(問, 身們):
    if (m := re.fullmatch(f'How much {_鋪的} (?:is needed|do(?:es)? (?:he|she|they|[A-Z][a-z]+) need|will be needed) to cover (?P<誰>it|the [a-z]+)(?P<全> completely)?\\?', 問)):
        return 'What is its area?' if m['誰'] == 'it' else f"What is the area of {m['誰']}?"
    if (m := re.fullmatch('How long is the (?:frame|border|edging|trim) (?:that goes )?around (?P<誰>it|the [a-z]+)\\?', 問)):
        return 'What is its perimeter?' if m['誰'] == 'it' else f"What is the perimeter of {m['誰']}?"
    if (m := re.fullmatch('How (?:much water|many cubic [a-z]+(?: of [a-z]+)?) (?:does|can|will) (?P<誰>it|the [a-z]+) hold\\?', 問)) and len([s for s in 身們 if re.search('\\d [a-z]+ (?:long|wide|deep|high|tall)\\b.*\\d [a-z]+ (?:long|wide|deep|high|tall)\\b.*\\d [a-z]+ (?:long|wide|deep|high|tall)\\b', s)]) == 1 and (not re.search('(?i)\\b(?:liters?|gallons?|milliliters?|full|filled)\\b', ' '.join(身們))):
        單 = re.search('cubic [a-z]+', 問)
        return f"What is its volume{(' in ' + 單[0] if 單 else '')}?" if m['誰'] == 'it' else f"What is the volume of {m['誰']}{(' in ' + 單[0] if 單 else '')}?"
    if re.fullmatch('How long are they (?:end to end|together|altogether|in all|in total)\\?', 問) and (k := [w[1] for s in 身們 for w in re.findall('^(?:The )?([A-Za-z]+|\\d+) ([a-z]+s) are each ', s)]) and (len(k) == 1):
        return f'How long are the {k[0]} in total?'
    return 問

def 補(問: str, 身們: list) -> str:
    for 換 in (_誰合起來, _跟誰比, _沒蓋到, _換說法):
        if (新 := 換(問, 身們)) != 問:
            return 新
    return 問

def 分隊(句: str) -> str:
    m = re.fullmatch('There are (?P<幾>\\d+) (?P<誰>[a-z]+(?: [a-z]+)?) in (?P<隊>teams|groups|rows|lines|packs|bags|boxes|stacks|piles) of (?P<每>\\d+)\\.', 句)
    if m:
        return f"{m['幾']} {m['誰']} are put into {m['隊']} of {m['每']}."
    m = re.fullmatch('(?P<誰>\\d+ (?:people|students|children|kids|adults|campers|players|teachers|friends|guests|passengers|scouts)(?: and \\d+ [a-z]+)?) are going (?:on|to) (?:an?|the) (?:[a-z]+ )?(?:trip|picnic|hike|museum|zoo|park|concert|camp|game|party|farm|beach)\\.', 句)
    return f"There are {m['誰']}." if m else 句
_幾個一樣 = re.compile('(?:There are|(?:[A-Z][a-z]+|He|She|They) (?:has|have|had)) (?P<幾>\\d+) (?P<樣>identical|equal|equal-sized|same-sized|congruent) (?P<誰>[a-z]+)\\.')
_合起來 = re.compile('(?:Their|The) (?P<合>total|combined) (?P<哪種>area|volume|length) is (?P<多>\\d[\\d.]*(?: [a-z ]+)?)\\.')
_一條 = re.compile('(?:An?|The) (?:piece of )?(?P<誰>wire|string|rope|ribbon|cord|fence|chain) (?:is|has a length of|that is) (?P<多>\\d[\\d.]* [a-z]+)(?: long)?\\.')
_折成 = re.compile('(?P<誰>It|The [a-z]+) is (?:bent|shaped|folded|formed|made) into an? (?P<形>(?:equilateral )?(?:square|rectangle|triangle))(?: (?:that|which) (?P<又>(?:is|has) .+))?\\.')
_繞 = re.compile('(?P<誰走>(?:[A-Z][a-z]+|He|She) (?:walks|walked|runs|ran|jogs|jogged|bikes|biked|rides|rode)) (?P<幾次>once|twice|\\d+ times) around an? square (?P<地>[a-z]+)\\.')
_每邊 = re.compile('Each side(?: of the [a-z]+)? is (?P<多>\\d[\\d.]* [a-z]+)(?: long)?\\.')

def _合成一句(句們: list) -> list:
    for i in range(len(句們) - 1):
        if (甲 := _幾個一樣.fullmatch(句們[i])) and (乙 := _合起來.fullmatch(句們[i + 1])):
            return [*句們[:i], f"{甲['幾']} {甲['樣']} {甲['誰']} have a {乙['合']} {乙['哪種']} of {乙['多']}.", *句們[i + 2:]]
        if (甲 := _一條.fullmatch(句們[i])) and (乙 := _折成.fullmatch(句們[i + 1])) and (乙['誰'] in ('It', f"The {甲['誰']}")):
            形 = 乙['形'].split()[-1]
            return [*句們[:i], f"A {乙['形']} has a perimeter of {甲['多']}.", *([f"The {形} {乙['又']}."] if 乙['又'] else []), *句們[i + 2:]]
        if (甲 := _繞.fullmatch(句們[i])) and (乙 := _每邊.fullmatch(句們[i + 1])):
            return [*句們[:i], f"A square {甲['地']} has sides of {乙['多']}.", f"{甲['誰走']} around the {甲['地']} {甲['幾次']}.", *句們[i + 2:]]
    return 句們

def 照題(題: str) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return 題
    新 = [*map(分隊, _合成一句(句們[:-1])), 補(句們[-1], 句們[:-1])]
    return ' '.join(新) if 新 != 句們 else 題
