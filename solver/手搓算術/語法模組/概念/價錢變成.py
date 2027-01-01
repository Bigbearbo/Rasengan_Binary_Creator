# -*- coding: utf-8 -*-
import re
import 題文正規
import 接基本行
import 螺旋語 as 語
from 基本.查 import 用處的字

def _向(行: list, 起: int=0, 迄: int=10 ** 6, 名也算: bool=False) -> set:
    from . import 價錢
    在內 = lambda d: 起 <= int(d['位'] or 0) < 迄
    動們 = [d for d in 語.取欄(行, '動') if 在內(d)]
    旁 = {{'up': '漲', 'down': '跌'}.get(d['原字'].lower(), '') for d in 語.取欄(行, '字') if 在內(d)} - {''} if 動們 else set()
    if 旁:
        return 旁
    出 = {價錢.向(d['原形'], True) for d in 動們}
    if 名也算:
        出 |= {價錢.向(w, True) for d in 語.取欄(行, '詞') if d['型別'] == '不明' for w in [d['原形']]}
    return 出 - {''}

def _錢們(句: str) -> tuple:
    行 = 接基本行.基本行(句)
    錢 = {d['號']: d for d in 語.取欄(行, '詞') if d['型別'] == '錢'}
    數 = [d for d in 語.取欄(行, '數') if any((c.isdigit() for c in d['原字']))]
    return (行, [(d['原字'] if d['原字'][:1] == '$' else f"{d['原字']} {錢[d['跟']]['原字']}", d['值'], int(d['位'])) for d in 數 if d['跟'] in 錢], len(數))

def _前一個字(句: str, 位: int) -> str:
    return (句[:位].split() or [''])[-1].lower()

def _兩個價(們: list) -> tuple:
    (句甲, 行甲, 錢甲), (句乙, 行乙, 錢乙) = (們[0], 們[-1])
    甲, 乙 = (錢甲[0], 錢乙[-1])
    前字, 後字 = (_前一個字(句甲, 甲[2]), _前一個字(句乙, 乙[2]))
    if 前字 == 'from' and 後字 == 'to' and (句甲 is 句乙):
        return (甲[:2], 乙[:2])
    起 = 甲[2] + 1 if 句甲 is 句乙 else 0
    前, 後 = ({w.strip(',.').lower() for w in 句甲[:甲[2]].split()}, [w.strip(',.').lower() for w in 句乙[起:乙[2]].split()])
    現在 = {*用處的字('現在')}
    if 前 & 現在 or 前字 in ('to', 'by') or {*後} & {'another', 'other', 'different'} or _向(行甲, 0, 甲[2]):
        return ()
    變成 = 後字 == 'to' and _向(行乙, 起, 乙[2])
    現賣 = 後字 in ('for', 'at', 'is', 'costs') and ({*後[-4:]} & 現在 or 'same' in 後[-4:])
    return (甲[:2], 乙[:2]) if 變成 or 現賣 else ()

def _價名() -> set:
    from . import 價錢
    return ({*價錢.字表()['價名'], *價錢.字表()['按期付的']} | {'salary'}) - {'tag', 'amount'}

def _哪樣東西(們: list) -> str:
    價名 = _價名()
    句, 行, 錢 = 們[0]
    起 = 句.rfind(', ', 0, 錢[0][2]) + 1
    詞們 = sorted((d for d in 語.取欄(行, '詞') if d['位'] and 起 <= int(d['位']) < 錢[0][2]), key=lambda d: int(d['位']))
    物 = []
    for k, d in enumerate(詞們):
        尾 = int(d['位']) + len(d['原字'])
        if k + 1 < len(詞們) and int(詞們[k + 1]['位']) == 尾 + 1:
            continue
        接著的 = k and int(詞們[k - 1]['位']) + len(詞們[k - 1]['原字']) + 1 == int(d['位'])
        if d['型別'] not in ('錢', '時間', '人', '地方', *(() if 接著的 else ('不明',))) and d['原形'].lower() not in 價名:
            物.append(d['原字'])
    return 物[0] if len(物) == 1 else ''

def _問成價錢(問: str) -> str:
    from . import 價錢
    行, 價名 = (接基本行.基本行(問), _價名() - {'price', 'cost', 'value'})
    留 = {w for 名 in ('原來', '最早', '現在') for w in 價錢.字表()[名]}
    for d in 語.取欄(行, '詞'):
        if d['原形'].lower() in 價名 and d['位']:
            字們, 尾 = (問[:int(d['位'])].split(' '), int(d['位']) + len(d['原字']))
            起 = next((k for k in range(len(字們) - 1, -1, -1) if 字們[k].lower() in ('the', 'its', 'his', 'her', 'their') or (字們[k].endswith("'s") and 字們[k][0].isupper())), None)
            if 起 is not None and len(字們) - 起 <= 5:
                問 = ' '.join([*字們[:起], 'the', *(w for w in 字們[起 + 1:-1] if w.lower() in 留), 'price']) + 問[尾:]
                break
    return 問.replace('the price before?', 'the original price?')

def 照題(題: str) -> str:
    import 英文拆接
    from fractions import Fraction as F
    from . import 價錢
    if 接基本行.中文題(題) or not any((c.isdigit() for c in 題)):
        return 題
    *身, 問 = 題文正規.切句(英文拆接.大數字(題)) or ['']
    if not any(('$' in x or 'dollar' in x or 'cent' in x for x in 身)):
        return 題
    看 = [(x, *_錢們(x)) for x in 身]
    有錢 = [(x, 行, 錢) for x, 行, 錢, _ in 看 if 錢]
    if sum((len(x[2]) for x in 有錢)) != 2 or sum((x[3] for x in 看)) != 2 or (not (兩 := _兩個價(有錢))):
        return 題
    (前, 甲), (後, 乙) = 兩
    說的 = _向(有錢[-1][1])
    漲 = F(乙) > F(甲)
    if F(甲) == F(乙) or (說的 and 說的 != {'漲' if 漲 else '跌'}):
        return 題
    物 = _哪樣東西(有錢)
    向, 的 = ('rises' if 漲 else 'drops', f' of the {物}' if 物 else '')
    換 = {x: f'The price{的} {向} from {前} to {後}.' if len(錢) == 2 else f'The price{的} was {前}.' if i == 0 else f'The price {向} to {後}.' for i, (x, _, 錢) in enumerate(有錢)}
    if 'percent' in 問.lower() and (not any((c.isdigit() for c in 問))):
        問向 = _向(接基本行.基本行(問), 名也算=True) or {價錢.向(問.rstrip('?. ').split()[-1].lower(), True)} - {''}
        if len(問向) == 1:
            問 = f"By what percent did the price {('increase' if 問向 == {'漲'} else 'decrease')}?"
    文 = ' '.join((x for x, *_ in 有錢))
    if (m := re.fullmatch('How much (?:was|is|did|does) (?:an?|the|one) [a-z ]+? (?P<時>(?:last|this) [a-z]+)\\?', 問)) and 文.lower().count(m['時']) == 1:
        問 = 'What was the original price?' if m['時'].startswith('last') else 'What is the price now?'
    return ' '.join([*(換.get(x, x) for x in 身), _問成價錢(問)])
