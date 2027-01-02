# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 數詞
from 基本.查 import 用處的字
from .圍一圈 import 是長度
_每 = '|'.join(sorted(用處的字('每一個')))
_數 = f"(?:\\d[\\d./]*|{'|'.join(數詞.一到(12))})"
_長 = f'{_數}[- ][a-z]+'
_乘 = f'{_數}[- ][a-z]+[- ](?:by|x)[- ]{_數}[- ][a-z]+'
_名 = '[a-z]+(?: [a-z]+)?'
_冠 = '(?P<冠>An?|The)'
_式 = {k: re.compile(x) for k, x in {'框': f'^{_冠} (?P<大>{_乘}) (?P<甲>{_名}) surrounds an? (?P<乙>[a-z]+) (?:of|that is|measuring) (?P<小>{_乘})\\.$', '挖': f'^{_冠} (?P<甲>{_名}) (?:with|of) (?:an? )?sides?(?: length)?(?: of)? (?P<大>{_長}) has an? (?P<乙>{_名}) (?:with|of) (?:an? )?sides?(?: length)?(?: of)? (?P<小>{_長}) (?:cut|removed|taken) (?:out of|from) (?:its|the) (?:interior|middle|center|centre|inside|corner)\\.$', '地裡': f'^{_冠} (?P<大>{_乘}) (?P<甲>{_名}) (?:contains|includes|has) an? (?:(?P<乙>[a-z]+) (?:covering|that covers|with an area of) (?P<小>{_數} square [a-z]+)|(?P<小2>{_數}[- ]square[- ][a-z]+) (?P<乙2>[a-z]+))\\.$', '門': f'^{_冠} (?P<甲>{_名}) has (?P<大>{_長}) sides and an? (?P<小>{_長})(?:[- ]wide)? (?P<乙>gate|opening|gap)\\.$', '內圈': f'^{_冠} (?P<甲>[a-z]+) (?P<大>{_長})[- ]wide runs (?:along the )?inside (?:of )?(?:all four|(?:{_每})) (?:edges?|sides?)\\.$', '一樣的幾塊': f'^(?P<幾>(?i:{_數})) (?P<甲>{_名})s measure (?P<大>{_長}) (?:along|on) (?:{_每}) side(?: and do not overlap)?\\.$', '同底高': f'^{_冠} (?P<甲>{_名}) and an? (?P<乙>{_名}) have the same base of (?P<大>{_長}) and the same (?:perpendicular )?height of (?P<小>{_長})\\.$', '外面的': f'^(?P<前>An? .* has) an outer (?P<後>(?:edge|side) of {_長})\\.$', '裡面': '^(?P<前>.* (?:is|measures)) internally (?P<後>.*\\d.*)\\.$', '裡面後': '^(?P<前>.* (?:is|measures) .*\\d.*) (?:internally|on the inside|at the base)\\.$', '半滿': '^Water (?:occupies|fills|takes up) (?P<分>half) (?:of )?(?:the|its) (?:internal |inside )?volume\\.$', '半滿二': '^(?P<前>[A-Z][^,]*) is (?P<分>half)[- ]filled with water(?:,? and (?:then )?(?P<後>.*\\d.*))?\\.$'}.items()}
_方 = f'(?:(?:(?!square|cub)[a-z]+ )?(?:square|cubical|cubic|cube-shaped) {_名}(?: [a-z]+)?|(?:[a-z]+ ){{0,3}}cube(?:-shaped [a-z]+(?: [a-z]+)?)?)'
_邊 = '(?P<邊>edge|side)s?'
_大的 = f'(?P<乙>(?:new|larger|bigger|smaller) (?:[a-z-]+ ){{0,3}}?[a-z-]+)'
_變 = {k: re.compile(x) for k, x in {'從到': f'^(?:The|Each|Every) {_邊}(?: length)? of (?:an?|the) (?P<甲>{_方}) (?:is|was) [a-z]+ from (?P<大>{_長}) to (?P<小>{_長})\\.$', '拉大到': f'^{_冠} (?P<甲>{_方}) with (?P<大>{_長}) (?:edges|sides) is [a-z]+(?: up)? (?:so that|until) (?:{_每}) (?:side|edge) is (?P<小>{_長})(?: long)?(?:, by)?\\.$', '他有': f'^[A-Z][a-z]+ (?:had|has|owns|owned) an? (?P<甲>{_方}) (?:with (?:edges|sides) (?:measuring|of|that are)|whose {_邊} are(?: all)?) (?P<大>{_長})(?: long)?\\.$', '人從到': f'^[A-Z][a-z]+ [a-z]+ an? (?P<甲>{_方}) (?:from an? {_邊} length of (?P<大>{_長}) to an? (?:side|edge) length of|so that (?:{_每}) (?:side|edge) gets longer from (?P<大二>{_長}) to) (?P<小>{_長})(?:, by)?\\.$', '本來': f'^{_冠} (?P<甲>{_方})(?<!originally)(?<!once)(?<!used) (?:(?P<以前>used to have|originally had|once had|ha[sd] (?=(?:edges|sides) that are))|ha[sd]|(?P<量>used to measure|originally measured))(?(量)| (?:an? )?{_邊}(?: length)?(?: of| that are)) (?P<大>{_長})(?: long)?(?: on (?:{_每}) side)?(?:,? and (?P<後>.*\\d.*))?\\.$', '換掉': f'^{_冠} (?P<甲>{_方}) with (?P<大>{_長}) {_邊} is replaced (?:by|with) an? {_大的} with (?P<小>{_長}) (?:edges|sides)\\.$', '又做': f'[^,\\d]* (?:produce[sd]?|makes?|made|builds?|built|bought|buys|create[sd]?) an? {_大的} (?:whose (?P<邊>edge|side)s are|with (?:edges|sides) (?:that are|of)|with an? (?:edge|side) length of) (?P<小>{_長})(?: long)?(?: instead)?\\.$'}.items()}
_後來多長 = re.compile(f'(?P<前>(?:[^,\\d]+, )?(?:[^,\\d]* so (?:that )?)?(?:and )?(?:now )?)(?:(?:{_每}) (?:side|edge)|it)(?: of the [a-z]+)? (?P<動>(?:now )?(?:(?:is|was) [a-z]+ to|(?:now )?has (?:sides|a side length) of|is|was|measures|gets longer from {_長} to)) (?P<今>now )?(?P<做>made )?(?P<多>{_長})(?: long)?(?: on (?:{_每}) side)?(?P<尾> now)?(?:, by)?\\.$', re.I)
_片 = '(?:hole|piece|opening|slot|cutout|patch|window|section)'
_面 = f'(?:squares?|rectangles?|(?:square|rectangular) {_片}(?:es|s)?)'
_兩邊 = f'{_長} (?:long|wide|high|tall) and {_長} (?:long|wide|high|tall)|{_乘}'
_挖 = re.compile(f"^(?:(?:From|In) (?P<前從>(?:an?|the) [a-z]+(?: [a-z]+){{0,2}}), )?(?P<誰>[A-Z][^,\\d]*?|[a-z]+) (?:saws?|sawed|cuts?|punche[sd]|removes?|removed) (?:out )?(?P<幾>an?|one|{'|'.join(數詞.一到(12))}) (?:(?:identical|equal|separate|small|smaller) )*(?:(?P<邊前>{_長}) )?(?P<面>{_面})(?:,? (?:(?:{_每}) )?(?:with (?:an? )?(?:sides?(?: lengths?)? of )?(?P<邊長>{_長})(?: sides?)?|(?:that (?:is|are) |measuring )?(?P<兩邊>{_兩邊})|that is (?P<邊長二>{_長}) on (?:{_每}) side))?(?: (?:(?:out of|from) (?:the (?:middle|center|centre) of )?(?P<從>it|(?:an?|the) (?:[a-z]+ ){{0,3}}?[a-z]+)(?: that (?:is|measures) (?P<整大>{_兩邊}))?|from (?P<每角>(?:{_每}) (?:of the (?:four|4) )?corners?)))?(?: to [a-z ]+)?(?:,? and (?:{_每}) (?:cut )?{_片} is (?P<兩邊二>{_兩邊}))?\\.$")
_中間 = ('middle', 'center', 'centre')
_留了 = re.compile(f"^(?:[A-Z][^,\\d]* (?:leaves?|left) space for )?(?P<幾>(?i:an?|one|{'|'.join(數詞.一到(12))})) (?:(?:identical|equal|separate) )*(?P<面>{_面}|(?:rectangular )?(?:[a-z]+ )?[a-z]+s?)(?: in the (?P<牆>[a-z]+))?(?:(?:,? (?:{_每})) (?:measuring )?(?:(?P<兩邊>{_兩邊})|(?P<邊長>{_長}) on (?:{_每}) side),?)?(?: (?:is|are) (?:dug out of|missing from|cut out of|removed from|taken out of) (?P<從>(?:an?|the) (?:[a-z]+ ){{0,3}}?[a-z]+)(?: that (?:is|measures) (?P<整大>{_兩邊}))?)?\\.$")

def _留空的(句: str) -> list:
    import 拆兩句
    m = _留了.match(句)
    if m and m['幾'].lower() not in ('a', 'an', 'one') and (m['從'] or m['牆']) and (not m['兩邊']) and (not m['邊長']) and (not m['整大']):
        哪 = (m['牆'] or m['從']).split()[-1]
        return 拆兩句.寫(句, [m.span('幾'), ' ', re.sub('^(?:rectangular|square) ', '', m['面']), ' are cut out of ', 'it' if 哪 in ('grass', 'ground', 'soil') else f'the {哪}']) if ' cut out of ' not in 句 or ' '.join(句.split()[1:-1]).split(' are ')[0].count(' ') else []
    if not m or not (m['牆'] or m['從']) or (not (m['兩邊'] or m['邊長'])) or (m['牆'] and ' space for ' not in 句):
        return []
    哪 = 'the ' + (m['牆'] or m['從'].split()[-1])
    哪 = 'it' if 哪 in ('the grass', 'the ground', 'the soil') else 哪
    方 = m['面'].startswith('square')
    if bool(m['邊長']) != 方:
        return []
    if not 方 and m['幾'].lower() not in ('a', 'an', 'one'):
        return 拆兩句.寫(句, *([['A ', 哪.removeprefix('the '), ' is ', m.span('整大')]] if m['整大'] else []), [m.span('幾'), ' rectangles are cut out of ', 哪], ['Each rectangle is ', m.span('兩邊')])
    return 拆兩句.寫(句, *([['A ', 哪.removeprefix('the '), ' is ', m.span('整大')]] if m['整大'] else []), [m.span('幾'), ' ', 'squares with sides of ' if 方 else 'rectangles that are ', m.span('邊長' if 方 else '兩邊'), ' are cut out of ', 哪])
_先說 = re.compile(f'^(?P<介>From|In) (?P<冠>an?) (?P<甲>(?:[a-z]+ ){{0,3}}?[a-z]+) (?:(?P<是>that (?:is|measures)) (?P<多>{_兩邊}|{_長} on (?:{_每}) side)|with (?P<有>sides of {_長})), (?P<後>.+)$')

def 先說多大(句: str) -> list:
    import 拆兩句
    if not (m := _先說.match(句)):
        return []
    return 拆兩句.寫(句, [m.span('冠'), ' ', m.span('甲'), ' has ' if m['有'] else ' measures ' if ' on ' in m['多'] else ' is ', m.span('有' if m['有'] else '多')], [m.span('介'), ' the ', (m.end('甲') - len(m['甲'].split()[-1]), m.end('甲')), ', ', m.span('後')])

def _挖幾塊(句: str) -> list:
    import 拆兩句
    if not (m := _挖.match(句)):
        return []
    塊, 段 = (m.span, lambda 名: [(m.start(名) + i.start(), m.start(名) + i.end()) if i[0] != '-' else ' ' for i in re.compile('[^-]+|-').finditer(m[名])])
    邊 = next((k for k in ('邊前', '邊長', '邊長二') if m[k]), None)
    兩 = next((k for k in ('兩邊', '兩邊二') if m[k]), None)
    if not 邊 and (not 兩) and (m['幾'].lower() not in ('a', 'an', 'one')):
        return 拆兩句.寫(句, [塊('幾'), ' ', m['面'].split()[-1], ' are cut out of ', 'it' if not (m['從'] or m['前從']) or (m['從'] or m['前從']).split()[-1] in ('it', *_中間) else 'the ' + (m['從'] or m['前從']).split()[-1]])
    if bool(邊) == bool(兩):
        return []
    方 = m['面'].startswith('square')
    if 邊 and (not 方):
        return []
    從 = m['從'] or m['前從'] or 'it'
    從 = 'it' if 從 == 'it' or 從.split()[-1] in _中間 else 'the ' + ('square ' if ' square ' in 從 else '') + 從.split()[-1]
    一個 = m['幾'].lower() in ('a', 'an', 'one') and (not m['每角'])
    幾 = ['Four'] if m['每角'] else ['A'] if m['幾'].lower() == 'one' else [塊('幾')]
    出 = []
    if m['整大']:
        出.append(['A ', 從.removeprefix('the '), ' is ', *段('整大')])
    形 = 'smaller square' if 方 else 'rectangle'
    多大 = [' with ', 'side length ' if 一個 else 'sides of ', *段(邊)] if 邊 else [' that is ' if 一個 else ' that are ', *段(兩)]
    出.append([*幾, ' ', 形 if 一個 else 形.removeprefix('smaller ') + 's', *多大, ' is' if 一個 else ' are', ' cut out of ', 從])
    if 兩 and (not 一個):
        出[-1:] = [[*幾, ' rectangles are cut out of ', 從], ['Each rectangle is ', *段(兩)]]
    連 = [('挖幾塊', '1', m.start('幾'))] if m['幾'].lower() == 'one' else []
    return [(x, y + 連 if i == len(出) - 1 else y) for i, (x, y) in enumerate(拆兩句.寫(句, *出))]

def _變大變小(句: str) -> list:
    import 拆兩句
    種, m = next(((k, m) for k, 式 in _變.items() if (m := 式.match(句))), ('', None))
    if not m:
        return []
    g = m.groupdict()
    塊, 段 = (m.span, lambda 名: [(m.start(名) + i.start(), m.start(名) + i.end()) if i[0] != '-' else ' ' for i in re.compile('[^-]+|-').finditer(m[名])])
    大 = '大' if g.get('大') else '大二' if g.get('大二') else None
    if any((not 是長度(re.split('[- ]', m[k])[1]) for k in (大, '小') if k and g.get(k))):
        return []
    甲 = g.get('甲') or g.get('乙') or ''
    有 = ' has edges of ' if 'cub' in 甲 or 'cub' in (g.get('乙') or '') or g.get('邊') == 'edge' else ' has a side length of '
    if 種 == '又做':
        return 拆兩句.寫(句, ['A ', 塊('乙'), 有, *段('小')])
    出 = [['A ', 塊('甲'), 有, *段(大)]]
    if 種 == '本來':
        if not g.get('後') and (not g.get('以前')) and (not g.get('量')):
            return []
        if g.get('後') and (又 := _變['又做'].match(句, m.start('後'))):
            出.append(['A ', 又.span('乙'), 有, 又.span('小')])
        elif g.get('後') and (又 := _後來多長.match(句, m.start('後'))) and 是長度(re.split('[- ]', 又['多'])[1]):
            出.append(['The new ', (m.end('甲') - len(甲.split()[-1]), m.end('甲')), 有, 又.span('多')])
        elif g.get('後'):
            出.append([塊('後')])
    elif 種 != '他有':
        出.append(['The ', *([塊('乙')] if g.get('乙') else ['new ', (m.end('甲') - len(甲.split()[-1]), m.end('甲'))]), 有, *段('小')])
    return 拆兩句.寫(句, *出)
_留著開 = re.compile(f"^In (?:an?|the) (?:[a-z]+ ){{0,3}}?(?P<牆>[a-z]+), (?P<幾>{'|'.join(數詞.一到(12))}) (?:(?:identical|equal|separate|rectangular|square) )*(?P<物>[a-z]+s) are left open\\.$")
_那一片 = re.compile(f'^(?P<每>(?i:{_每})) cut (?P<物>{_片}) is (?P<多>.*\\d.*)\\.$')
_又說差多少 = re.compile(f'^(?P<甲>[A-Z][^,\\d]*?)(?P<多大> (?:is|was) {_長} (?P<形>[a-z]+)),(?: which is)? (?P<差>{_長}) (?P<向>[a-z]+) (?P<乙>than [^,\\d]+)\\.$')

def _比較字(形: str, 向: str) -> str:
    from 尺寸句 import 說尺寸的字
    軸, 比, 小, 屬 = (說尺寸的字('形').get(形), 說尺寸的字('比大小'), 說尺寸的字('比較小'), 說尺寸的字('屬'))
    if not 軸 or 向 not in 比:
        return ''
    if 比[向]:
        return 向
    們 = [w for w, a in 比.items() if a and 屬.get(a) == 軸 and ((w in 小) == (向 in 小)) and (w in 小 or w.startswith(形[:3]))]
    return 們[0] if 們 else 'shorter' if 向 in 小 and 形 == 'tall' else ''
_每個角都有 = re.compile('^(?P<前>.*? around .*?),? including (?:all|the)(?: of)?(?: the)?(?: four)? corners\\.$')
_占多大 = re.compile(f'^(?P<甲>{_冠} {_名}) (?!is\\b|was\\b|measures?\\b)[a-z]+s (?P<多>{_乘})\\.$')
_一開始 = re.compile(f'^[A-Z][a-z.]*(?: [A-Z][a-z]+)? (?:starts|started|begins|began) with (?P<甲>an? {_名}(?: of [a-z]+)?),? (?:that (?:is|measures) |measuring )?(?P<多>{_兩邊})\\.$')
_挖幾個 = re.compile(f"(?P<幾>(?i:{'|'.join(數詞.一到(12))})|\\d+) (?P<物>[a-z]+(?: [a-z]+)??s) are cut out of (?:(?P<它>it)|the (?P<整>[a-z]+(?: [a-z]+)?))\\.")

def _別的(句: str) -> list:
    import 拆兩句
    if (m := _留著開.match(句)):
        return 拆兩句.寫(句, [m.span('幾'), ' ', m.span('物'), ' are cut out of the ', m.span('牆')])
    if (m := _那一片.match(句)):
        return 拆兩句.寫(句, [m.span('每'), ' ', m.span('物'), ' is ', m.span('多')])
    if (m := _每邊幾倍.match(句)):
        return 拆兩句.寫(句, ['Both dimensions are ', m.span('倍')])
    if (m := (_那塊現在.match(句) or _現在每邊.match(句))) and 是長度(re.split('[- ]', m['多'])[1]):
        return 拆兩句.寫(句, [m.span('甲'), ' has a side length of ', m.span('多')])
    if (m := _又說差多少.match(句)) and (比 := _比較字(m['形'], m['向'])):
        return 拆兩句.寫(句, [m.span('甲'), m.span('多大')], [m.span('甲'), ' is ', m.span('差'), f' {比} ', m.span('乙')])
    if (m := _每個角都有.match(句)):
        return 拆兩句.寫(句, [m.span('前')])
    if (m := _占多大.match(句)):
        return 拆兩句.寫(句, [m.span('甲'), ' is ', m.span('多')])
    if (m := _一開始.match(句)):
        return 拆兩句.寫(句, [m.span('甲'), ' is ', m.span('多')])
    return []

def 挖幾個(句: str) -> tuple | None:
    m = _挖幾個.fullmatch(句)
    return (m.start('幾'), m.span('物'), m.span('整') if m['整'] else None, m.start('它') if m['它'] else None) if m else None
_每邊幾倍 = re.compile(f'^(?:{_每}) of its sides is (?P<倍>doubled|tripled) in length\\.$', re.I)
_都變 = re.compile(f'^[A-Z][a-z]+ (?:builds?|built|makes?|made) an? new (?P<甲>{_方}) by (?P<倍>doubling|tripling) the length of (?:{_每}) (?P<邊>edge|side)\\.$')

def _每條都變(句: str) -> list:
    import 拆兩句
    return 拆兩句.寫(句, [f"Every {m['邊']} is {('doubled' if m['倍'] == 'doubling' else 'tripled')}"]) if (m := _都變.match(句)) else []
_加長多少 = re.compile(f'^(?:{_每}) (?:side|edge)(?: of the [a-z]+)? (?:is|was) (?:made (?P<差>{_長}) (?P<向>longer|shorter)|(?P<動>[a-z]+) by (?P<差二>{_長}))\\.$', re.I)

def _加長了(句: str, 帳) -> list:
    import 拆兩句
    import 詞形
    from 基本.查 import 變哪邊
    if not (m := _加長多少.match(句)):
        return []
    差, 塊們 = ('差' if m['差'] else '差二', {f[3] for f in 帳.事實 if f[0] == '尺寸' and f[3] in 帳.提過})
    多 = {'longer': '變多', 'shorter': '變少'}.get((m['向'] or '').lower()) or 變哪邊(詞形.動詞原形(m['動'].lower()) or m['動'])
    if not 多 or len(塊們) != 1 or (not 是長度(re.split('[- ]', m[差])[1])) or (not {f[4] for f in 帳.事實 if f[0] == '尺寸'} <= {'邊', '面積', '周長', '體積', '形正方'}):
        return []
    名 = 帳.提過[min(塊們)].字.split()[-1]
    return 拆兩句.寫(句, [f'The side of the new {名} is ', m.span(差), f" {('more' if 多 == '變多' else 'less')} than the side of the {名}"])
_以前 = re.compile(f'^(?:it|(?:{_每}) side(?: of the [a-z]+)?) (?:was|used to (?:be|measure|have (?:sides|a side length) of)) (?P<多>{_長})(?: long)?(?: on (?:{_每}) side)?\\.$', re.I)
_現在每邊 = re.compile(f'^(?P<甲>{_冠} {_方}) is now (?P<多>{_長}) on (?:{_每}) side\\.$')
_那塊現在 = re.compile(f'^(?:{_每}) side of (?P<甲>(?:an?|the) {_方}) (?:is|was|measures) (?:now )?(?P<多>{_長})(?: long)?(?: now)?\\.$', re.I)

def _以前多長(句: str, 帳) -> list:
    import 拆兩句
    塊們 = {f[3] for f in 帳.事實 if f[0] == '尺寸' and f[3] in 帳.提過}
    if not (m := _以前.match(句)) or len(塊們) != 1 or {f[4] for f in 帳.事實 if f[0] == '尺寸' and (not str(f[4]).startswith('形'))} != {'邊'} or (not 是長度(re.split('[- ]', m['多'])[1])):
        return []
    return 拆兩句.寫(句, [f'The old {帳.提過[min(塊們)].字.split()[-1]} has a side length of ', m.span('多')])

def 後來的(句: str, 帳) -> list:
    import 拆兩句
    if (變了 := (_加長了(句, 帳) or _以前多長(句, 帳))):
        return 變了
    if not (m := _後來多長.match(句)) or not (m['前'] or m['今'] or m['尾'] or m['做'] or ('now' in m['動'].lower()) or m['動'].endswith(' to')):
        return []
    塊們 = {f[3] for f in 帳.事實 if f[0] == '尺寸' and f[3] in 帳.提過}
    if len(塊們) != 1 or {f[4] for f in 帳.事實 if f[0] == '尺寸' and (not str(f[4]).startswith('形'))} != {'邊'} or (not 是長度(re.split('[- ]', m['多'])[1])):
        return []
    名 = 帳.提過[min(塊們)].字
    return 拆兩句.寫(句, [f"The new {名.split()[-1]} has {('edges' if 'cub' in 名 else 'a side length')} of ", m.span('多')])

def 拆(句: str) -> list:
    import 拆兩句
    種, m = next(((k, m) for k, 式 in _式.items() if (m := 式.match(句))), ('', None))
    if not m:
        return _變大變小(句) or _挖幾塊(句) or _留空的(句) or _每條都變(句) or _別的(句)
    塊 = m.span
    寬 = lambda 名: [(m.start(名) + i.start(), m.start(名) + i.end()) if i[0] != '-' else ' ' for i in re.compile('[^-]+|-').finditer(m[名])]
    if 種 in ('框', '挖', '地裡', '門') and (not all((是長度(w) for 名 in ('大', *(['小'] if 種 in ('框', '挖', '門') else [])) for w in re.split('[- ](?:by|x)[- ]', m[名]) for w in [re.split('[- ]', w)[1]]))):
        return []
    甲們 = m.groupdict().get('甲') or ''
    末 = (m.end('甲') - len(甲們.split()[-1]), m.end('甲')) if 甲們 else None
    if 種 == '框':
        return 拆兩句.寫(句, [塊('冠'), ' ', 塊('甲'), ' is ', *寬('大')], ['A rectangle that is ', *寬('小'), ' is cut out of the ', 末])
    if 種 == '挖':
        return 拆兩句.寫(句, [塊('冠'), ' ', 塊('甲'), ' has a side length of ', *寬('大')], ['A ', 塊('乙'), ' with side length ', *寬('小'), ' is cut out of the ', 末])
    if 種 == '地裡':
        乙, 小 = ('乙', '小') if m['乙'] else ('乙2', '小2')
        return 拆兩句.寫(句, [塊('冠'), ' ', 塊('甲'), ' is ', *寬('大')], ['A ', 塊(乙), ' covers ', *寬(小), ' of the ', 末])
    if 種 == '門':
        return 拆兩句.寫(句, [塊('冠'), ' ', 塊('甲'), ' has sides of ', *寬('大')], ['The ', 塊('乙'), ' is ', *寬('小'), ' wide'])
    if 種 == '內圈':
        一 = m['大'].lower().startswith('one')
        (段, _), = 拆兩句.寫(句, [塊('冠'), ' ', 塊('甲'), ' that is ', *(['1', *寬('大')[1:]] if 一 and '-' in m['大'] else ['1', (m.start('大') + 3, m.end('大'))] if 一 else 寬('大')), ' wide runs along the inside of each edge'])
        四 = 句.find(' four ')
        return [(段, [*([('寬', '1', m.start('大'))] if 一 else []), *([('幾邊', '4', 四 + 1)] if 四 >= 0 else [])])]
    if 種 == '一樣的幾塊':
        return 拆兩句.寫(句, ['Each ', 塊('甲'), ' has a side length of ', *寬('大')], ['There are ', 塊('幾'), ' ', 塊('甲'), 's'])
    if 種 == '同底高':
        說 = lambda 名: [' is ', *寬('大'), ' long and ', *寬('小'), ' wide'] if m[名].split()[-1] == 'rectangle' else [' has a base of ', *寬('大'), ' and a height of ', *寬('小')]
        return 拆兩句.寫(句, ['A ', 塊('甲'), *說('甲')], ['A ', 塊('乙'), *說('乙')])
    if 種 == '半滿':
        return 拆兩句.寫(句, ['It is ', 塊('分'), ' full of water'])
    if 種 == '半滿二':
        return 拆兩句.寫(句, [塊('前'), ' is ', 塊('分'), ' full of water'], *([[塊('後')]] if m['後'] else []))
    if 種 == '外面的':
        return 拆兩句.寫(句, [塊('前'), ' ', 'edges' if m['後'].startswith('edge') else 'a side length', (m.start('後') + 4, m.end('後'))])
    if 種 == '裡面' or 種 == '裡面後':
        return 拆兩句.寫(句, [塊('前'), *([' ', 塊('後')] if 種 == '裡面' else [])])
    return []
