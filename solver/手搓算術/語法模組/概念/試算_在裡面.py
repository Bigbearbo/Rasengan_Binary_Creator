# -*- coding: utf-8 -*-
import re
from math import prod
import 螺旋語 as 語
from 基本.查 import 字式
from . import 在裡面, 放在一起, 有一群, 每一個裡面, 總共

def 答(題: str) -> tuple:
    import 基本
    import 題文正規
    句 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    if len(句) < 2 or not 句[-1].endswith('?') or sum((x.endswith('?') for x in 句)) != 1:
        return (None, '不歸它', [])
    底 = [基本.讀(x) for x in 句]
    if (旁 := 說的是旁邊(句)):
        return (None, 旁, [])
    原 = 放在一起.讀全(底[:-1]) + 每一個裡面.讀全(底[:-1])
    if not any((語.種類(x) in ('集', '每份') for x in 原)):
        return (None, '不歸它', [])
    行們 = 有一群.讀全(底[:-1]) + 原
    if (誰 := _又多了卻沒說本來有幾個(行們, 底[:-1])):
        return (None, f'{誰} 本來有幾個，沒說', 行們)
    try:
        盤 = 在裡面.讀全(底[:-1])
        盤.問到, 盤.第幾句 = ([], len(底))
        盤.動過 = any((d['類'] not in ('是', '有') for x in 底[:-1] for d in 語.取欄(x, '類')))
        值 = _問(盤, 在裡面._句(底[-1], 盤))
    except 在裡面.不懂 as e:
        return (None, str(e), 行們)
    return (str(值), '', 行們 + 盤.說() + 盤.問到)

def _又多了卻沒說本來有幾個(行們: list, 底們: list) -> str:
    人 = lambda 行: {d['原形'].lower(): d['原字'] for d in 語.取欄(行, '詞') if d['型別'] == '人' and d['原字'][:1].isupper()}
    for d in 語.取欄(行們, '有'):
        if d['情形'] == '又' and d['句'].isdigit() and (1 < int(d['句']) <= len(底們)):
            前 = set().union(*(人(x) for x in 底們[:int(d['句']) - 1]))
            if (新 := [v for k, v in 人(底們[int(d['句']) - 1]).items() if k not in 前]):
                return 新[0]
            另 = {x['號'] for x in 語.取欄(底們[int(d['句']) - 1], '提到') if x['怎麼'] == '另外'} & {r['誰'] for r in 語.取欄(底們[int(d['句']) - 1], '角') if r['角色'] == '主'}
            if 另:
                return next((x['原字'] for x in 語.取欄(底們[int(d['句']) - 1], '詞') if x['號'] in 另))
    return ''

def 說的是旁邊(句: list) -> str:
    from 基本.共用 import 表
    旁 = {*表()['在的介詞']} - {*表()['裝得下的介詞']}

    def 哪些(x):
        字 = re.findall('[a-z]+', x.lower())
        return {(w, 字[i + 2]) for i, w in enumerate(字[:-2]) if w in 旁 | {*表()['裝得下的介詞']} and 字[i + 1] in ('the', 'a', 'an', 'his', 'her', 'their', 'its')}
    問 = 哪些(句[-1])
    return next((f'{w} the {物} 不是 {q} the {物}' for x in 句[:-1] for w, 物 in 哪些(x) for q, 地 in 問 if 物 == 地 and w != q and {w, q} & 旁), '')

def _還在(y) -> bool:
    return not any((z == 在裡面.外 or z.怎麼走 in ('拿走', '沒了') for z in y.往外()))

def _問(盤, s) -> int:
    不懂 = 在裡面.不懂
    問, 動 = (語.取欄(s.行們, '問'), 語.取欄(s.行們, '類'))
    得 = len(動) == 1 and 動[0]['類'] in ('拿到', '用錢換進來') and ({d['情形'] for d in 語.取欄(s.行們, '動')} == {'發生'}) and (len((得者 := s.誰(動[0]['號'], '主'))) == 1) and (得者[0] in s.詞) and s.是人(得者[0])
    if 得 and (not ((那人 := s.地方(得者[0])) and (手上 := 盤.裡面(那人)) and all((x.怎麼走 == '拿走' for x in 手上)))):
        raise 不懂('拿到的跟本來有的，分不開')
    if len(問) != 1 or 問[0]['回什麼'] != '數' or 問[0]['算什麼'] not in ('幾個', '總共', '剩下') or 問[0]['每什麼'] or (len((問號 := [號 for 號, 們 in s.數.items() for n in 們 if n['值'] == 'x' and 號 in s.詞])) != 1) or (len(動) != 1) or (動[0]['類'] not in ('是', '有') and (not 得)):
        raise 不懂('問的不是有幾個')
    m, 號 = (問號[0], 動[0]['號'])
    問們 = next((們 for d in 語.取欄(s.行們, '並列') if m in (們 := d['號們'].split('、'))), [m])
    if s.修(m) & {'other'}:
        raise 不懂('另外的有幾個，沒說')
    if s.修(m) & 在裡面.字表['比多少'] or s.料.句裡有('比多少') or 語.取(s.行們, '要') or any((n['原字'][:1].isdigit() for k, 們 in s.數.items() for n in 們 if k not in s.誰(號, '主', '處'))):
        raise 不懂('問的不是有幾個')
    if 語.取欄(s.行們, '沒讀') or any((d['情形'] == '沒做' for d in 語.取欄(s.行們, '動'))) or {a['角色'] for a in s.角 if a['號'] == 號 and (not (a['角色'] == '時' and s.字.get(a['誰']) in 在裡面.字表['現在']))} - {'主', '受', '處', '剩', '共'}:
        raise 不懂('問句有話沒看懂')
    if any((re.fullmatch(字式('一開始'), d['原字'] if '原字' in d else d['修'], re.I) for d in 語.取欄(s.行們, '修') if d['號'] == 號)) and 盤.動過:
        raise 不懂('問的是一開始，這裡只知道後來有幾個')
    剩, 共 = (bool(s.誰(號, '剩')), bool(s.誰(號, '共')))
    if 剩 and (not any((x.怎麼走 for x in 盤.堆們))):
        raise 不懂('問剩幾個，可是沒有東西拿走')
    if len(問們) > 1 and (not 共):
        raise 不懂('問兩種，要不要加起來，沒說')
    處 = list(dict.fromkeys((x for x in s.誰(號, '主', '處') + [y for z in 問們 for y in s.誰(z, '處')] if x not in 問們 and (x in s.詞 or x in s.代))))
    if len(處) > 1:
        raise 不懂('問了兩個地方')
    if set(s.詞) - {*問們, *處}:
        raise 不懂('問句有話沒看懂')
    哪們, 複 = (None, False)
    if 處:
        複 = 處[0] in s.詞 and s.詞[處[0]]['單複'] == '多' and (not s.是人(處[0]))
        哪們 = [x for x in 盤.找(s.根(處[0]), s.修(處[0])) if x.在 != 在裡面.外 and x.怎麼走 not in ('拿走', '沒了')] if 複 else [s.地方(處[0], 可新=False)]
        if 複 and (n := next((n for n in s.數.get(處[0], []) if n['原字'][:1].isdigit() or n['值'].isdigit()), None)):
            盤.問到 = [語.行('有', f'{處[0]}@{盤.第幾句}', s.根(處[0]), n['值'], '', '有', str(盤.第幾句), '', f"{n['位']}@{盤.第幾句}")]
        if 複 and (幾處 := s.幾個(處[0])[0]) and (幾處 != sum((x.幾 or 0 for x in 哪們))):
            if len(哪們) != 1 or 幾處 > (哪們[0].幾 or 0) or len(問們) != 1 or any((z.少自 is 哪們[0] for z in 盤.堆們)):
                raise 不懂('問的是哪幾個，分不出來')
            return _一種(盤, 哪們, False, s.根(m), s.修(m)) * 幾處
        if not 哪們 or (複 and any((x.怎麼走 == '搬' for x in 哪們))):
            raise 不懂('問的是哪幾個，分不出來')
        if not 複 and 哪們[0].幾 != 1 and (not 哪們[0].是人):
            raise 不懂(f'{哪們[0].根} 有 {哪們[0].幾} 個，問的是哪一個')
    走了 = [x for x in 盤.堆們 if x.怎麼走]
    if any((x.怎麼走 == '搬' and (哪們 is None and (not 共) or (哪們 and 哪們[0].是人 and (哪們[0] in x.待過))) for x in 走了)):
        raise 不懂('東西換了地方，還算不算，沒說')
    if 哪們 is None and (not 剩) and any((x.怎麼走 == '拿走' for x in 走了)):
        raise 不懂('東西換了地方，問的是哪裡，沒說')
    問根 = {s.根(z) for z in 問們}
    if 共 and (別 := [y.根 for y in 盤.堆們 if y.根 not in 問根 and (哪們 is None or any((x in y.往外()[1:] for x in 哪們))) and any((總共.是一種(y.根, g) is None for g in 問根)) and (y.在 is not None) and (not 盤.裡面(y))]):
        raise 不懂(f'{別[0]} 算不算，不知道')
    return sum((_一種(盤, 哪們, 複, s.根(z), s.修(z)) for z in 問們))

def _也算(小, 大) -> bool:
    if (是 := 總共.是一種(小, 大)) is not None:
        return 是
    from 大類小類 import _是一種
    return _是一種(小, 大)

def _一種(盤, 哪們, 複, 根, 修) -> int:
    不懂 = 在裡面.不懂
    裡 = (lambda y: any((x in y.往外()[1:] for x in 哪們))) if 哪們 else _還在
    if (別 := [y.根 for y in 盤.堆們 if y.根 != 根 and 裡(y) and _也算(y.根, 根) and (not any((z.根 == 根 and y in z.往外()[1:] for z in 盤.堆們)))]):
        raise 不懂(f'{別[0]} 也是 {根}，要不要一起算')
    列 = [(y, 數) for x in 哪們 or [None] for y, 數 in 盤.算進(x, 根, 修, 複) if 哪們 or _還在(y)]
    for c in {y.在 for y, _ in 列 if isinstance(y.在, 在裡面.堆) and (not y.在.是人) and (not y.少的())}:
        if (沒說 := [z for z in 盤.找(c.根) if z is not c and (裡(z) or (複 and z in 哪們)) and (not any((y.根 == 根 and (z in y.往外() or z in y.待過) for y in 盤.堆們)))]):
            raise 不懂(f'有 {沒說[0].幾} 個 {c.根} 裡面有幾個 {根}，沒說')
    if not 列:
        批 = 盤.找(根, 修)
        if 批 and (哪們 is None or any((set(哪們) & set(x.待過) for y in 批 for x in y.往外() if isinstance(x, 在裡面.堆)))):
            return 0
        raise 不懂(f'那裡的 {根} 沒說過')
    return sum((prod(數) for _, 數 in 列))
