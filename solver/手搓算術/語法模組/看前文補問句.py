# -*- coding: utf-8 -*-
import json
import re
import 螺旋語 as 語
from functools import lru_cache
from pathlib import Path
import 一塊地的兩格
import 一塊地的幾格
import 一樣的幾塊
import 改過的地
import 一塊裡的一塊
import 拔問
import 數詞
import 詞形
from 基本.查 import 用處的字
_冠 = "(?:[Tt]he|[Aa]n?|[Hh]is|[Hh]er|[A-Z][a-z]+'s)"
_多大 = re.compile(f'^(?P<名>{_冠} [a-z]+(?: [a-z]+)?) (?:is|was) \\d[\\d.]*[- ][a-z]+ (?P<形>long|wide|tall|high|deep)\\b')
_多久 = re.compile(f'^(?P<名>{_冠} [a-z]+(?: [a-z]+)?) (?:takes?|took|lasts?|lasted|(?:is|was)(?=.* long\\b)) \\d[\\d.]*[- ](?:second|minute|hour|day|week)s?(?: long)?\\.$')
_比 = {'longer': {'long'}, 'wider': {'wide'}, 'taller': {'tall', 'high'}, 'higher': {'tall', 'high'}, 'deeper': {'deep'}, 'shorter': {'long', 'tall', 'high'}, 'narrower': {'wide'}}
_鋪的 = '(?:carpet|carpeting|flooring|tile|grass|sod|turf|fabric|cloth|wallpaper|paper)'

def _the(名: str) -> str:
    return re.sub('^(?:[Aa]n?|[Tt]he) ', 'the ', 名)

def 詞是單位(名: str) -> bool:
    import 單位換算
    return any((單位換算.單位(w) for w in 名.split()))

def _跟誰比(問, 身們):
    m = re.fullmatch(f"How (?:much|many [a-z]+) (?P<比>{'|'.join(_比)}) (?:is|was|(?P<做>does|did)) (?P<甲>(?:the|his|her|[A-Z][a-z]+'s) [a-z]+(?: [a-z]+)??)(?(做) (?:take|last))\\?", 問)
    if not m:
        return 問
    們 = list(dict.fromkeys((_the(k['名']) for s in 身們 if m['做'] is None and (k := _多大.match(s)) and (k['形'] in _比[m['比']]) or ((k := _多久.match(s)) and 'long' in _比[m['比']]))))
    return f"{問[:-1]} than {next((x for x in 們 if x != m['甲']))}?" if len(們) == 2 and m['甲'] in 們 else 問

def _跟另一塊比(問, 身們):
    m = re.fullmatch('(?:How much|By how much) (?P<比>greater|larger|smaller|less|more|bigger) is the (?P<哪種>area|perimeter|volume) of the (?P<樣>[a-z]+) (?P<名>[a-z]+)\\?', 問)
    們 = {k['樣'] for s in 身們 if m and (k := re.match(f"^(?:An?|The) (?P<樣>[a-z]+) {m['名']} (?:is|has|measures)\\b", s))}
    return f"{問[:-1]} than the {m['哪種']} of the {({*們} - {m['樣']}).pop()} {m['名']}?" if m and len(們) == 2 and (m['樣'] in 們) else 問

def _誰合起來(問, 身們):
    if (m := re.fullmatch('What is their (?:combined|total) (?P<哪種>volume|surface area|area|perimeter)(?P<尾> in [a-z ]+)?\\?', 問)) and len((幾 := {(int(k[1]), k[2]) for s in 身們 for k in re.finditer('\\b(\\d+) (?:identical |equal |same-sized )?((?:[a-z]+ ){0,2}[a-z]+s)(?=[ ,.])', s) if not 詞是單位(k[2])})) == 1 and (next(iter(幾))[0] > 2):
        return f"What is the total {m['哪種']} of the {next(iter(幾))[1].split()[-1]}{m['尾'] or ''}?"
    m = re.fullmatch('What is the (?P<合>[a-z]+) (?P<哪種>volume|surface area|area)(?P<尾> in [a-z ]+)?\\?', 問)
    每個 = {w[1] for s in 身們 for w in re.findall('^([A-Za-z]+) ([a-z]+) (?:is|has|measures|covers)\\b', s) if w[0].lower() in 用處的字('每一個')}
    if not m or m['合'] not in 用處的字('全部') or len(每個) != 1:
        return 問
    一個 = 每個.pop()
    們 = {w for s in 身們 for w in re.findall('\\b[a-z]+\\b', s) if w != 一個 and 詞形.幹(w) == 一個}
    return f"What is the {m['合']} {m['哪種']} of the {們.pop()}{m['尾'] or ''}?" if len(們) == 1 else 問

def _沒蓋到(問, 身們):
    if (m := re.fullmatch('What is the area of the (?P<整>path|ring|walkway|border|frame|track)(?: alone| itself| only)?\\?', 問)):
        們 = {k['小'] for s in 身們 if (k := re.match(f"^A circular (?P<小>[a-z]+) in the {m['整']} has a radius\\b", s))}
        return f"How much of the {m['整']} is not covered by the {們.pop()}?" if len(們) == 1 else 問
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
    if (m := re.fullmatch('How many (?P<甲>(?P<名>[a-z]+?)s?(?P<又> of [a-z]+)?) (?:(?:are|will be) needed|(?:does|do|will|did) (?:he|she|they|[A-Z][a-z]+) (?:need|use)(?: to cover (?:it|the (?:entire |whole )?[a-z]+))?|will cover (?:it|the (?:entire |whole )?[a-z]+))\\?', 問)) and any((re.match(f"^(?:Each|One|1|An?) (?:[a-z]+ )?{m['名']}{m['又'] or '(?: of [a-z]+)?'} (?:covers|will cover|can cover) \\d", s) for s in 身們)):
        return f"How many {m['甲']} are needed to cover it?"
    if re.fullmatch('How long are they (?:end to end|together|altogether|in all|in total)\\?', 問) and (k := [w[1] for s in 身們 for w in re.findall('^(?:The )?([A-Za-z]+|\\d+) ([a-z]+s) are each ', s)]) and (len(k) == 1):
        return f'How long are the {k[0]} in total?'
    return 問

def _沒人坐(問: str, 身們: list) -> str:
    if not (m := re.fullmatch('How many (seats|chairs|places) are available(?: in (?:all|total)| altogether)?\\?', 問)):
        return 問
    import 接基本行
    import 螺旋語 as 語
    from 基本.查 import 用處的字
    佔 = {'occupied', 'taken', 'reserved', 'sold', 'filled', 'booked', 'empty', 'vacant', 'free', 'full', 'sit', 'seated', *用處的字('沒在用'), *用處的字('裡面沒東西')}
    for s in 身們:
        行 = 接基本行.基本行(s)
        if any((d['型別'] in ('人', '一群人', '動物') for d in 語.取欄(行, '詞'))) or 語.取欄(行, '代') or 佔 & {*re.findall('[a-z]+', s.lower())}:
            return 問
    return f'How many {m[1]} are there in all?'

def 收短(問句: str) -> str:
    問句 = re.sub('(?i),? (?:ignoring|neglecting|not counting) (?:the )?(?:wall |glass )?thickness(?: of [a-z ]+)?(?=\\s*\\?)', '', 問句)
    if re.search('(?i)\\bsurface area\\b', 問句):
        問句 = re.sub('(?i),? (?:including|counting) (?:both )?(?:the |its )?(?:bottom and (?:the )?top|top and (?:the )?bottom|(?:top|bottom)|all (?:six |6 )?(?:faces|sides))(?=\\s*[?.]$)', '', 問句)
    問句 = re.sub('(?i)\\b(how many [a-z]+ of [a-z]+ (?:are|is|were|was)) (?:not used|unused|not needed)(?=\\s*\\?)', '\\1 left', 問句)
    問句 = re.sub('(?i)^(how many (?:square )?tiles) cover (it|the [a-z]+)\\?$', '\\1 are needed to cover \\2?', 問句)
    問句 = re.sub('(?i)\\b(?:exterior|outer|outside) (?=surface area\\b)', '', 問句)
    問句 = re.sub('(?i)\\btotal face area\\b', 'total area', re.sub('(?i)(?<=s) (?:laid|placed) (?:down )?(?:without|with no) (?:any )?(?:gaps?|overlaps?)(?: or (?:gaps?|overlaps?))?(?=\\?)', '', 問句))
    問句 = re.sub('(?i)^(how many [a-z]+ of [a-z]+) (?:cover|go along|go around|run along) (?:all )?(?:four|the four|its four|the) (?:edges|sides)\\?$', '\\1 are needed to go around it?', 問句)
    問句 = re.sub('(?i)\\bthe sum of the (area|perimeter)s of ', 'the total \\1 of ', 問句)
    問句 = re.sub('(?i)^How long is each side of (the square)\\?$', 'What is the length of one side of \\1?', 問句)
    問句 = re.sub('(?i)^What is the length of each side\\?$', 'How long is each side?', 問句)
    問句 = re.sub('(?i)\\b(area|perimeter) (in (?:square )?[a-z]+) of (?:(\\d+) of (?:these|those)|(\\d+) (such|identical)) ([a-z]+(?: [a-z]+)?)(?=\\s*\\?)', lambda m: f"{m[1]} of {m[3] or m[4]} {m[5] or 'such'} {m[6]} {m[2]}", 問句)
    問句 = re.sub('(?i)\\b(area|perimeter) of (\\d+) of (?:these|those) ([a-z]+(?: [a-z]+)?)(?=\\s*\\?| in )', '\\1 of \\2 such \\3', 問句)
    問句 = re.sub('(?i)\\b(area of (?:the|this) [a-z]+) (?:alone|itself|only)(?=\\s*\\?| in )', '\\1', 問句)
    return re.sub('(?i)\\b(mm|cm|m|km|ft|yd)([²³])', lambda m: f"{('square' if m[2] == '²' else 'cubic')} {m[1]}", 問句)

def 補(問: str, 身們: list) -> str:
    for 換 in (_沒人坐, _誰合起來, _跟誰比, _跟另一塊比, _沒蓋到, _換說法):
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
_沒蓋子 = re.compile('(?P<誰>It|(?:The|An?) (?:[a-z]+ )?[a-z]+) (?:has no (?:lid|top|cover)\\.|(?:without a|with no) (?:lid|top|cover) (?P<又>(?:is|has|measures) .+))')
_一條 = re.compile('(?:An?|The) (?:piece of )?(?P<誰>wire|string|rope|ribbon|cord|fence|chain) (?:is|has a length of|that is) (?P<多>\\d[\\d.]* [a-z]+)(?: long)?\\.')
_折成 = re.compile('(?P<誰>It|The [a-z]+) is (?:bent|shaped|folded|formed|made) into an? (?P<形>(?:equilateral )?(?:square|rectangle|triangle))(?: (?:that|which) (?P<又>(?:is|has) .+))?\\.')
_繞 = re.compile('(?P<誰走>(?:[A-Z][a-z]+|He|She) (?:walks|walked|runs|ran|jogs|jogged|bikes|biked|rides|rode)) (?P<幾次>once|twice|\\d+ times) around an? square (?P<地>[a-z]+)\\.')
_每邊 = re.compile('Each side(?: of the [a-z]+)? is (?P<多>\\d[\\d.]* [a-z]+)(?: long)?\\.')

def _合成一句(句們: list) -> list:
    for i in range(len(句們)):
        if (m := _沒蓋子.fullmatch(句們[i])):
            if m['又']:
                return [*句們[:i], f"An open {m['誰'].split(' ', 1)[1]} {m['又']}", *句們[i + 1:]]
            if not i and len(句們) > 1 and re.match(f"^(?:It|The {m['誰'].split()[-1]}) (?:is|has|measures) ", 句們[1]):
                return [f"An open {m['誰'].split(' ', 1)[-1]} {(句們[1].split(' ', 1)[1] if 句們[1].startswith('It ') else 句們[1].split(' ', 2)[2])}", *句們[2:]]
            if i and re.match(f"^An? (?:[a-z]+ )*{m['誰'].split()[-1]} (?:is|has|measures)\\b", 句們[0]) or (i and m['誰'] == 'It'):
                return [re.sub('^An? ', 'An open ', 句們[0]), *句們[1:i], *句們[i + 1:]]
    for i in range(len(句們) - 1):
        if (甲 := _幾個一樣.fullmatch(句們[i])) and (乙 := _合起來.fullmatch(句們[i + 1])):
            return [*句們[:i], f"{甲['幾']} {甲['樣']} {甲['誰']} have a {乙['合']} {乙['哪種']} of {乙['多']}.", *句們[i + 2:]]
        if (甲 := _一條.fullmatch(句們[i])) and (乙 := _折成.fullmatch(句們[i + 1])) and (乙['誰'] in ('It', f"The {甲['誰']}")):
            形 = 乙['形'].split()[-1]
            return [*句們[:i], f"A {乙['形']} has a perimeter of {甲['多']}.", *([f"The {形} {乙['又']}."] if 乙['又'] else []), *句們[i + 2:]]
        if (甲 := _繞.fullmatch(句們[i])) and (乙 := _每邊.fullmatch(句們[i + 1])):
            return [*句們[:i], f"A square {甲['地']} has sides of {乙['多']}.", f"{甲['誰走']} around the {甲['地']} {甲['幾次']}.", *句們[i + 2:]]
    return 句們
_派 = re.compile('(?i)\\(?\\b(?:us(?:e|ing)|tak(?:e|ing)|let(?:ting)?|assum(?:e|ing)|with) (?:(?:the )?(?:value )?(?P<一>\\d+/\\d+|\\d+\\.\\d+|\\d+) (?:for|as) (?:pi|π)|(?:the value of )?(?:pi|π) (?:=|≈|as|to be|be|equal to|is) (?P<二>\\d+/\\d+|\\d+\\.\\d+|\\d+))(?P<尾>\\.?\\)|\\.(?!\\d)|,| to (?=[a-z]))? ?')

def _圓周率放前面(題: str) -> str:
    們 = list(_派.finditer(題))
    if len(們) != 1:
        return 題
    m, 值 = (們[0], 們[0]['一'] or 們[0]['二'])
    餘 = (題[:m.start()] + 題[m.end():]).strip()
    餘 = 餘[:m.start()] + 餘[m.start():m.start() + 1].upper() + 餘[m.start() + 1:] if m['尾'] in (',', ' to ') else 餘
    import 題文正規
    句們 = 題文正規.切句(餘)
    if not 句們 or re.search('(?i)\\bpi\\b|π', 餘):
        return 題
    return ' '.join([*句們[:-1], f'Use pi = {值}.', 句們[-1]])

@lru_cache(None)
def _說法() -> dict:
    巨 = {'＜名＞': '[a-z]+(?: [a-z]+){0,2}', '＜量＞': '\\d[\\d.]*(?:/\\d+)? (?:square |cubic )?[a-z]+', '＜數＞': '\\d[\\d.]*(?:/\\d+)?'}

    def 展(式):
        for k, v in 巨.items():
            式 = 式.replace(k, v)
        return re.compile(式)
    表 = json.loads(Path(__file__).with_name('幾何換說法.json').read_text(encoding='utf-8'))
    return {k: [(展(式), 成) for 式, 成, _ in 表[k]] for k in ('說', '問')}

def 換說法(句: str, 哪: str) -> str:
    for 式, 成 in _說法()[哪]:
        if (m := 式.fullmatch(句)):
            乙 = (m.groupdict().get('乙') or '').strip().removeprefix('of ')
            for 記, 字 in (('＜代或乙＞', m.groupdict().get('代') or 乙), ('＜它或乙＞', 乙 or 'it'), ('＜乙名＞', 乙.removeprefix('the ')), ('＜乙首＞', 乙)):
                成 = 成.replace(記, 字)
            新 = re.sub(' in (?=[?.])', '', m.expand(成))
            新 = re.sub('(?:^|(?<=\\. ))[a-z]', lambda x: x[0].upper(), 新)
            新 = re.sub('(?<=[a-z] )(?:A|The|An)(?= )', lambda x: x[0].lower(), 新).replace('twice times', '2 times').replace(' a area ', ' an area ')
            if 哪 == '說':
                return 新
            句 = 新
    return 句
_夾重 = re.compile('(?P<前>.*\\b(?P<幾>\\d+|[a-z]+) (?P<誰>[a-z]+s)),? (?:weighing|that weigh|each weighing|that each weigh) (?P<多>\\d[\\d.]*(?:/\\d+)? [a-z]+)(?: each| apiece)?(?P<末>[?.])')

def _夾的多重(問: str) -> list:
    m = _夾重.fullmatch(問)
    if not m or not (m['幾'].isdigit() or 數詞.一到(20).get(m['幾'])) or (' each' not in 問 and ' apiece' not in 問):
        return [問]
    return [f"Each {詞形.幹(m['誰'])} weighs {m['多']}.", m['前'] + m['末']]

def _說的是現在(句們: list) -> list:
    import 接基本行
    from 基本.查 import 變哪邊
    from 概念.行成事實 import 說哪時候
    問 = re.sub(' (?:at first|(?:at|in) the (?:start|beginning)(?: of the [a-z]+)?)\\?$', ' originally?', 句們[-1])
    if len(句們) != 3 or 說哪時候(re.findall('[a-z]+', 問.lower())) != '原' or (not (m := re.match('(?:An?|The) [a-z]+(?: [a-z]+)? (is) (?=\\d[\\d.]* [a-z]+ [a-z]+\\.$)', 句們[0]))):
        return 句們
    動們 = [d for d in 語.取欄(接基本行.基本行(句們[1]), '動') if 變哪邊(d['原形'])]
    return [f'{句們[0][:m.end(1)]} now{句們[0][m.end(1):]}', 句們[1], 問] if len(動們) == 1 and 動們[0]['時態'] == '過去' else 句們

def 照題(題: str) -> str:
    import 題文正規
    題 = re.sub('(?i)\\bhalf[- ]circles?\\b', 'semicircle', _圓周率放前面(題))
    句們 = 題文正規.切句(題)
    if (令 := re.match(f"{拔問._或('命令')} (?=the [a-z])", 句們[-1], re.I)):
        句們[-1] = 'Find ' + 句們[-1][令.end():]
    if (分 := re.fullmatch('([A-Z][^;?]*\\d[^;?]*); ((?:by )?how (?:much|many) .+\\?)', 句們[-1])):
        句們[-1:] = [分[1] + '.', 分[2][0].upper() + 分[2][1:]]
    if (如 := re.fullmatch('If ((?:the|both|its|each|all) .+?), (by how (?:many|much) .+)', 句們[-1])):
        句們[-1:] = [如[1][0].upper() + 如[1][1:] + '.', 如[2][0].upper() + 如[2][1:]]
    句們[-1:] = _夾的多重(句們[-1])
    句們 = _說的是現在(句們)
    句們 = 一樣的幾塊.照題(一塊地的兩格.照題(一塊地的幾格.照題(改過的地.照題(一塊裡的一塊.照題(句們)))))
    現在 = 句們[-1].endswith(' now?') and ' more ' not in 句們[-1] and (not __import__('概念.圖形帳', fromlist=['x']).說拿掉或剩下(re.findall('[a-z]+', ' '.join(句們[:-1]).lower())))
    兩邊 = re.search('(?i)\\b(?:trapezoid\\w*|trapezium|parallelogram|bases|parallel (?:sides|edges))\\b', ' '.join(句們[:-1]))
    相隔 = lambda s: not 兩邊 and re.search('\\bdistance between (?:them|these)\\b|\\bapart\\b|\\bfrom each other\\b', s)
    離 = lambda s: re.sub('^The distance between them is (\\d[\\d.]* [a-z]+)\\.$', 'They are \\1 apart.', s)
    if (換 := [*(離(s) if 相隔(s) else 換說法(s, '說') for s in 句們[:-1]), 句們[-1] if 現在 else 換說法(句們[-1], '問')]) != 句們:
        句們 = 題文正規.切句(' '.join(換))
    if 句們[-1].endswith(' of the other?') and (m := re.search('\\bof the ([a-z]+) than ', 句們[-1])):
        形們 = {*re.findall('\\b(square|rectangle|triangle|circle)\\b(?! (?:meters?|feet|foot|inch|inches|yards?|centimeters?|miles?|kilometers?)\\b)', ' '.join(句們[:-1]).lower())} - {m[1]}
        句們[-1] = 句們[-1].replace('the other?', f'the {形們.pop()}?') if len(形們) == 1 else 句們[-1]
    if (m := re.fullmatch('Which (?:one |shape |figure )?has (?:the|a) (?:larger|greater|bigger|smaller) (area|perimeter),? and by how (?:much|many .+)\\?', 句們[-1])):
        形們 = list(dict.fromkeys(re.findall('\\b[Aa] (square|rectangle|triangle|circle) (?:has|is)\\b', ' '.join(句們[:-1]))))
        句們[-1] = f'What is the difference in {m[1]} between the {形們[0]} and the {形們[1]}?' if len(形們) == 2 else 句們[-1]
    if ' '.join(句們) != ' '.join(題.split()):
        題 = ' '.join(句們)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return 題
    新 = [*map(分隊, _合成一句(句們[:-1])), 補(句們[-1], 句們[:-1])]
    return ' '.join(新) if 新 != 句們 else 題
