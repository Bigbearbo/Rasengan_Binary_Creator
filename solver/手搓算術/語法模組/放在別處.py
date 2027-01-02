# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from contextvars import ContextVar
from fractions import Fraction as F
from functools import lru_cache

class 排好(tuple):
    pass

def _服務(提過: dict, 處: str, 物: str) -> dict:
    from 常識 import 地方的服務
    return 地方的服務.服務(提過[處].字.lower(), 提過[物].字.lower()) if 處 in 提過 and 物 in 提過 and (提過[處].類 not in ('人', '一群人')) else {}

def _哪一家(提過: dict, 處: str, 物: str) -> str:
    名 = _服務(提過, 處, 物).get('名', '')
    分 = 提過[處].字.lower().split()[0] if 名 else ''
    return 名 and (f'{名}·{分}' if 分 in _分得開 else 名)
_分得開 = ('savings', 'checking')

def _問哪裡(問: list, 帳, 行們: list, 問行們: list) -> tuple:
    import 基本
    import 螺旋語 as 語
    提過, 物 = (帳.提過, 問[4])
    處字 = next((d['值'].lower() for d in 語.取欄(問行們, '歸') if d['代號'] == 問[1] and d['哪種'] == '在哪'), '')
    處 = 問[3] if 提過[問[3]].類 not in ('人', '一群人') else next((k for k, x in 提過.items() if 處字 and x.字.lower() == 處字 and (x.類 not in ('人', '一群人'))), '')
    if 處字 and (not 處):
        return ('沒說', '')
    if 處:
        if _服務(提過, 處, 物).get('在身上'):
            return ('身上', '')
        return ('餘額' if '剩下' in 帳.問法 else '那裡', 處)
    if {'合計', '擁有'} & {*帳.問法}:
        return ('一共', '')
    原 = next((d['原問句'] for d in 語.取欄(問行們, '問法')), '')
    底 = 基本.讀(原) if 原 else []
    代 = {d['號'] for d in 語.取欄(底, '代')}
    return ('身上', '') if any((d['角色'] == '帶' and d['誰'] in 代 for d in 語.取欄(底, '角'))) else ('沒說', '')

def 禁透支(題: str) -> bool:
    import 載入
    表 = 載入.表('常識/地方的服務.json')['透支限制']

    def 不准(前):
        return bool(前) and (前[-1] in 表['不能'] or (len(前) >= 2 and 前[-2] in 表['情態'] and (前[-1] in 表['否定'])))
    略下一段 = False
    for 段 in re.finditer('([^.!?;,:]+)([.!?;,:]|$)', 題.lower()):
        字 = 段[1].split()
        if 略下一段:
            略下一段 = False
            continue
        if not 字 or (段[2] == '?' and 字[0] in 表['是'] and (not any((x in 表['條件'] for x in 字)))):
            continue
        if any((x in 表['附帶'] for x in 字)):
            continue
        if 字[0] in 表['部分']:
            continue
        if 字[0] in 表['條件'] and (not any((x in 表['無'] or x in 表['透支'] or x in 表['透支動作'] for x in 字[1:3]))):
            略下一段 = 段[2] == ','
            continue
        if any((a in 表['範圍介詞'] and b in 表['部分'] for a, b in zip(字, 字[1:]))):
            continue
        for i, 詞 in enumerate(字):
            前, 後 = (字[:i], 字[i + 1:])
            if 詞 in 表['透支動作']:
                if 不准(前) or (i >= 3 and 前[-3] in 表['否定'] and (前[-2] in 表['允許']) and (前[-1] in 表['不定'])):
                    return True
            if 詞 in 表['被動透支'] and i and (前[-1] in 表['被']) and 不准(前[:-1]):
                return True
            if 詞 not in 表['透支']:
                continue
            if not 後 or 後[0] in 表['對象']:
                if 前 and 前[-1] in 表['無'] and (i == 1):
                    return True
                動詞前段 = 前[:-1] if 前 and 前[-1] in 表['任一'] else 前
                if 動詞前段 and 動詞前段[-1] in 表['禁止動作'] and (len(動詞前段) < 2 or 動詞前段[-2] not in 表['否定']):
                    return True
                if len(動詞前段) >= 2 and 動詞前段[-2] in 表['否定'] and (動詞前段[-1] in 表['允許動作']):
                    return True
            if 後 and 後[0] in 表['是']:
                後 = 後[1:]
            if not 後:
                continue
            if 後[0] in 表['禁止'] or (len(後) >= 2 and 後[0] in 表['否定'] and (後[1] in 表['允許'])):
                return True
            if 前 and 前[-1] in 表['無'] and (後[0] in 表['允許']):
                return True
            if len(後) >= 3 and 不准(後[:1]) and (後[1] in 表['被']) and (後[2] in 表['發生']):
                return True
    return False

def 重排(表上: list, 問: list, 帳, 行們: list, 問行們: list, 源們: dict, 題: str=''):
    角色 = lambda f: str(源們[f[1]][4]).split('·退')[0].partition('·')[2] if f[1] in 源們 else ''
    if any((角色(f) == '提' and f[3] == '外' for f in 表上 if f[0] == '移轉')):
        第幾句 = lambda f: int(re.match('\\D*(\\d+)', f[1])[1])
        收著 = lambda g: (g[3], g[4]) if g[0] == '量' else (g[4], g[5]) if g[0] in ('移轉', '取分') else ('', '')
        盒 = lambda f: {收著(g)[0] for g in 表上 if 第幾句(g) < 第幾句(f) and 收著(g)[1] == f[5] and (收著(g)[0] in 帳.提過) and (帳.提過[收著(g)[0]].類 == '容器')}
        新 = [[*f[:3], *盒(f), *f[4:]] if f[0] == '移轉' and 角色(f) == '提' and (f[3] == '外') and (len(盒(f)) == 1) else f for f in 表上]
        if 新 != 表上 and (not any((角色(f) in ('存', '提') and '外' in f[3:5] for f in 新 if f[0] == '移轉'))):
            return (新, 問, set(), None)
    果 = _重排(花錢買(表上, 問), 問, 帳, 行們, 問行們, 源們, 題)
    沒定 = [f for f in 表上 if f[0] == '移轉' and 角色(f) in ('存', '提') and ('外' in f[3:5])]
    return 果 or ('存到哪裡、從哪裡提的，這樣問還排不出來' if 沒定 and 問[0] != '移轉' else None)

def 花錢買(表上: list, 問: list) -> list:
    買 = {f[5]: f for f in 表上 if f[0] == '移轉' and len(f) > 6 and (f[3] == '外')}
    是數 = lambda x: str(x).replace('.', '', 1).isdigit()
    出, 付過 = ([], set())
    for f in 表上:
        if f[0] == '率' and len(f) > 6 and (f[4] in 買) and (len(問) > 4) and (f[5] == 問[4]):
            件 = 買[f[4]]
            幾 = f[3] if 是數(f[3]) else str(F(f[6]) * F(件[6])) if 是數(f[6]) and 是數(件[6]) else ''
            if 幾:
                付過.add(件[1])
                f = ['移轉', f[1], f[2], 件[4], '外', f[5], 幾]
        出.append(f)
    return [f for f in 出 if f[1] not in 付過]

def _重排(表上: list, 問: list, 帳, 行們: list, 問行們: list, 源們: dict, 題: str=''):
    import 螺旋語 as 語
    from 事實種類 import 題目沒說
    提過 = 帳.提過
    if len(問) != 6 or 問[0] != '量' or 問[5] != 'x' or (問[3] not in 提過) or (問[4] not in 提過):
        return None
    表上 = [[x for x in f if not (isinstance(x, (list, tuple)) and list(x[:2]) == ['性質', '動手'])] for f in 表上]
    自己存的 = {f[1].split('.')[0] for f in 表上 if f[0] == '做流' and f[3] in 提過 and (提過[f[3]].類 == '人') and (提過[問[3]].類 == '人') and (f[3] != 問[3]) and (_寫了自己的(行們, f[1]) or any((k in 提過 and 提過[k].字.lower().startswith('own ') for k in f[6:8])))}
    表上 = [f for f in 表上 if not (f[0] in ('做率', '做流') and f[1].split('.')[0] in 自己存的)]
    物 = 問[4]
    收 = {d['代號']: d['值'].lower() for d in 語.取欄(行們, '歸') if d['哪種'] == '收在'}
    同物 = lambda f: f[4 if f[0] == '量' else 5] == 物
    角色 = lambda f: str(源們[f[1]][4]).split('·退')[0].partition('·')[2] if f[1] in 源們 else ''
    那些 = [f for f in 表上 if f[0] in ('量', '移轉') and len(f) >= 6 and 同物(f)]
    if any((f not in 那些 and 物 in map(str, f[3:]) for f in 表上)) or any((not str(f[-1]).lstrip('-').replace('/', '').replace('.', '').isdigit() or len(f) != (6 if f[0] == '量' else 7) for f in 那些)):
        return None
    家 = {}
    號字 = {x.字.lower(): k for k, x in 提過.items() if x.類 not in ('人', '一群人')}

    def 認(處: str) -> str:
        if not (名 := _哪一家(提過, 處, 物)):
            return 處
        同 = [k for n, k in 家.items() if n == 名 or n.partition('·')[0] == 名]
        if 名 not in 家 and len(同) > 1:
            raise LookupError(f'{提過[處].字} 說的是哪一個，沒說')
        return 同[0] if 同 and (名 in 家 or '·' not in 名) else 家.setdefault(名, 處)
    人的 = lambda k: k in 提過 and 提過[k].類 in ('人', '一群人')
    在 = {f[1]: 號字.get(收[f[1]], '') for f in 那些 if f[0] == '量' and f[1] in 收 and 人的(f[3])}
    是地方 = lambda k: bool((s := _服務(提過, k, 物)) and (not s['在身上']))
    盒子們 = {k for f in 那些 if f[0] == '移轉' for k in f[3:5] if k in 提過 and 提過[k].類 == '容器' and (k in 在.values())}
    地方們 = {k for k in 在.values() if 是地方(k)} | {k for f in 那些 for k in (f[3:5] if f[0] == '移轉' else f[3:4]) if 是地方(k)}
    if not 地方們 and (not 盒子們):
        return None
    範圍, 問處 = _問哪裡(問, 帳, 行們, 問行們)
    if 範圍 == '沒說' or (not 地方們 and 範圍 != '一共'):
        return None
    有戶頭 = {f[3] for f in 那些 if f[1] in 在}
    替他存 = {f[3] for f in 那些 if f[0] == '移轉' and 角色(f) == '存' and (f[4] == '外') and (f[3] not in 有戶頭)} if len(有戶頭) == 1 and 範圍 in ('那裡', '餘額') else set()
    主們 = {問[3]} if 人的(問[3]) else {f[3] for f in 那些 if f[1] in 在} | {k for f in 那些 if f[0] == '移轉' and (是地方(f[4]) or 是地方(f[3]) or 角色(f) in ('存', '提', '用戶頭')) for k in f[3:5] if 人的(k)} - {f[3] for f in 那些 if f[0] == '移轉' and _別人存的(f, 行們, 提過)} - 替他存
    if len(主們) > 1 and 是地方(問[3]):
        誰的 = {d['值'].lower() for d in 語.取欄(問行們, '歸') if d['哪種'] == '誰的' and d['代號'] == 問[3]}
        主們 = {k for k in 主們 if 提過[k].字.lower() in 誰的} or 主們
    if not 主們 and len(地方們) == 1 and (範圍 in ('那裡', '餘額')) and (提過[物].類 == '錢'):
        主們 = {''}
    if len(主們) != 1:
        return None
    主, = 主們
    try:
        return _排(那些, 表上, 問, 主, 範圍, 認(問處) if 問處 else '', 在, 認, 是地方, 角色, 提過, 物, 行們, 題)
    except LookupError as e:
        return 題目沒說(str(e.args[0]))

def _誰的戶頭(f: list, 行們: list, 提過: dict, 是地方) -> str:
    import 螺旋語 as 語
    處們 = [k for k in f[3:5] if 是地方(k)]
    人們 = [k for k in f[3:5] if k in 提過 and 提過[k].類 in ('人', '一群人')]
    值 = ''
    for x in 行們:
        if 語.種類(x) == '句':
            值 = ''
        elif 語.種類(x) == '歸' and (d := 語.拆(x)[1])['哪種'] == '誰的' and (d['代號'] in 處們):
            值 = d['值'].lower()
        elif x.startswith(f'(移轉 {f[1]} ') or x.startswith(f'(源 {f[1]} '):
            return 提過[人們[0]].字.lower() if 值.startswith('代詞') and len(人們) == 1 else '' if 值.startswith('代詞') else 值
    return ''

def _寫了自己的(行們: list, 號: str) -> bool:
    import 螺旋語 as 語
    號們 = {號, *(d['原號'] for d in 語.取欄(行們, '展開') if 號 in d['新號們'].split())}
    return any((x.startswith(f'(源 {k} ') and ' "own' in x for k in 號們 for x in 行們))

def _寫了從哪(行們: list, 號: str) -> bool:
    import 螺旋語 as 語
    return any((d['代號'] == 號 and d['哪種'] == '在哪' for d in 語.取欄(行們, '歸')))

def _別人存的(f: list, 行們: list, 提過: dict) -> bool:
    import 螺旋語 as 語
    的 = {d['代號']: d['值'].lower() for d in 語.取欄(行們, '歸') if d['哪種'] == '誰的'}
    return f[4] in 的 and f[3] in 提過 and (提過[f[3]].類 == '人') and (提過[f[3]].字.lower() != 的[f[4]])

def _排(那些, 表上, 問, 主, 範圍, 問處, 在, 認, 是地方, 角色, 提過, 物, 行們, 題):
    說過身上 = False
    身, 裡, 新 = (None, {}, [])
    本來在 = [bool(f[1] in 在 and (是地方(在[f[1]]) or 是地方(f[3]))) for f in 那些 if f[0] == '量' and f[3] == 主]
    兩邊都說 = True in 本來在 and False in 本來在 and any((_服務(提過, k, 物).get('可以負') for k in 在.values()))

    def 只剩哪裡(除了='') -> str:
        們 = [k for k in 裡 if k != 除了]
        if len(們) != 1:
            raise LookupError('從哪裡拿的，沒說')
        return 們[0]
    for f in sorted(那些, key=lambda f: (int(f[2][1:]), [int(x) for x in f[1][1:].split('.')])):
        n = F(str(f[-1]))
        if f[0] == '量':
            if f[3] != 主 and _在身上(提過, f[3], 物) and _是他的(行們, f[3], 提過[主].字):
                f = [*f[:3], 主, *f[4:]]
            處 = 認(在[f[1]]) if 在.get(f[1]) else f[3] if 是地方(f[3]) else ''
            if f[3] not in (主, 處) and f[3] != 主:
                新.append(f)
                continue
            if 處 and (not 是地方(處)) and (提過[處].類 != '容器'):
                處 = ''
            if 處 and f[3] == 主 and 是地方(處) or (處 and 提過[處].類 == '容器' and (是地方(處) is False) and 在.get(f[1]) and (not _在身上(提過, 處, 物))):
                if 處 in 裡 or (身 is not None and len(裡) == 0 and (f[1] != 那些[0][1]) and any((g[0] == '移轉' for g in 那些 if g[1] < f[1]))):
                    raise LookupError('說了兩次有幾個，不知道重不重複')
                裡[處] = n
                新.append([*f[:3], 處, *f[4:]])
            elif 處 and f[3] == 處:
                if 處 in 裡:
                    raise LookupError('說了兩次有幾個，不知道重不重複')
                裡[處] = n
                新.append(f)
            else:
                if 身 is not None:
                    raise LookupError('說了兩次有幾個，不知道重不重複')
                身, 說過身上 = (n, True)
                新.append(f)
            continue
        if 主 in 提過 and (別人的 := _誰的戶頭(f, 行們, 提過, 是地方)) and (別人的 != 提過[主].字.lower()):
            continue
        來, 去, 怎 = (認(f[3]) if 是地方(f[3]) else f[3], 認(f[4]) if 是地方(f[4]) else f[4], 角色(f))
        if _別人存的(f, 行們, 提過) and f[3] != 主:
            來 = '外'
        if 怎 == '存' and 去 == '外' and (來 not in ('外', 主)) and (範圍 in ('那裡', '餘額')) and (len(裡) == 1) and (not any((g[0] == '量' and g[3] == f[3] and (g[1] in 在) for g in 那些))) and (not _寫了自己的(行們, f[1])):
            來, 去 = ('外', 只剩哪裡())
        if 怎 in ('存', '提') and 範圍 in ('那裡', '餘額') and (len(裡) == 1) and {來, 去} - {'外'} - {*提過}:
            來, 去 = ('外', 只剩哪裡()) if 怎 == '存' else (只剩哪裡(), '外')
        elif 怎 == '存' and 去 == '外' and (來 in 裡):
            來, 去 = ('外', 來)
        elif 怎 == '提' and 來 == '外' and (去 in 裡):
            來, 去 = (去, '外')
        if 主 not in (來, 去) and (not {來, 去} & {*裡}) and (not (來 == '外' and 是地方(去))):
            if 怎 != '提':
                新.append(f)
            continue
        if 怎 == '提' and 來 == '外':
            來 = 只剩哪裡()
        elif 怎 == '用戶頭' and 去 == '外':
            來 = 只剩哪裡()
        elif 怎 == '存' and 去 == '外':
            去 = 只剩哪裡()
        if 怎 in ('提', '用戶頭'):
            pass
        elif 怎 == '搬' and 來 == 主 and (身 is None):
            來 = 只剩哪裡(去)
        elif 怎 == '放著' and 身 is None and (去 not in 裡):
            裡[去] = n
            新.append(['量', f[1], f[2], 去, 物, str(f[-1])])
            continue
        elif 來 == 主 and 身 is None and (去 not in 裡) and (not 是地方(去)) and 裡:
            if 範圍 not in ('一共', '餘額'):
                raise LookupError('從身上拿的還是從那裡拿的，沒說')
            來 = 只剩哪裡()
        elif 去 == 主 and 來 == '外' and (身 is None) and (範圍 == '餘額'):
            去 = 只剩哪裡()
        elif 來 == 主 and (身 is None or (not 說過身上 and 身 < n)) and 是地方(去):
            if 範圍 != '那裡' and 範圍 != '餘額':
                raise LookupError('存進去的是不是本來就有的，沒說')
            來 = '外'
        if 來 == 主 and 去 == '外' and (not 怎) and (範圍 != '一共') and 兩邊都說 and (not _寫了從哪(行們, f[1])):
            raise LookupError('花的是身上的還是那裡的，沒說')
        if 範圍 == '身上' and 去 == 主 and (來 not in 裡) and 是地方(來):
            來 = '外'
        for 誰, 數 in ((來, -n), (去, n)):
            if 誰 == 主:
                身 = (身 or F(0)) + 數 if 身 is not None or 範圍 != '身上' else None
            elif 誰 in 裡 or (誰 != '外' and (是地方(誰) or (提過.get(誰) and 提過[誰].類 == '容器'))):
                if 誰 not in 裡 and (數 < 0 or (範圍 == '餘額' and 誰 == 問處)):
                    raise LookupError(f'{提過[誰].字} 裡本來有幾個，沒說')
                裡[誰] = 裡.get(誰, F(0)) + 數
                if 裡[誰] < 0 and 禁透支(題) and _服務(提過, 誰, 物).get('可以負'):
                    raise LookupError(f'{提過[誰].字} 不夠，不能透支')
                if 裡[誰] < 0 and (not _服務(提過, 誰, 物).get('可以負')):
                    raise LookupError(f'{提過[誰].字} 裡不夠')
        if 身 is not None and 身 < 0:
            raise LookupError('身上不夠')
        新.append([*f[:3], 來, 去, *f[5:]])
    if 範圍 == '身上' and 身 is None or (範圍 in ('那裡', '餘額') and 問處 not in 裡):
        raise LookupError('那裡有幾個，沒說')
    可負 = {物} if any((_服務(提過, k, 物).get('可以負') for k in 裡)) else set()
    旁 = [f for f in 表上 if f not in 那些]
    if 範圍 == '一共':
        值 = sum(裡.values(), 身 or F(0))
    else:
        值 = 裡[問處] if 問處 else 身
    return 排好(([*旁, *_成表(新, 主, 裡, 範圍, 問處, 物)], [*問[:3], 主 if 範圍 in ('一共', '身上') else 問處, *問[4:]], 可負, 值))

def _是他的(行們: list, 處: str, 名: str) -> bool:
    import 螺旋語 as 語
    return any((d['代號'] == 處 and d['哪種'] == '誰的' and (d['值'].lower() == 名.lower()) for d in 語.取欄(行們, '歸')))

def _在身上(提過: dict, 處: str, 物: str) -> bool:
    return bool(_服務(提過, 處, 物).get('在身上'))

def _成表(新: list, 主: str, 裡: dict, 範圍: str, 問處: str, 物: str) -> list:
    if 範圍 == '一共':
        併 = lambda k: 主 if k in 裡 else k
        新 = [[*f[:3], 併(f[3]), *f[4:]] if f[0] == '量' else [*f[:3], 併(f[3]), 併(f[4]), *f[5:]] for f in 新]
        新 = [f for f in 新 if f[0] == '量' or f[3] != f[4]]
        有 = [f for f in 新 if f[0] == '量' and f[3] == 主]
        if len(有) > 1:
            合 = [*有[0][:5], str(sum((F(str(f[5])) for f in 有)))]
            新 = [合 if f is 有[0] else f for f in 新 if f is 有[0] or f not in 有[1:]]
        return 新
    看 = 主 if 範圍 == '身上' else 問處
    if not any((f[0] == '量' and f[3] == 看 for f in 新)) and 新:
        新 = [['量', 新[0][1], 't0', 看, 物, '0'], *新]
    return 新
_問著 = ContextVar('放在別處_問著', default=False)
_讀法 = []

def 交給我(讀) -> None:
    _讀法[:] = [讀]

@lru_cache(256)
def _歸這裡(題: str) -> bool:
    import 子句分開
    記 = _問著.set(True)
    try:
        return any((讀(子句分開.問餘額(題)).get('放在別處') for 讀 in _讀法))
    finally:
        _問著.reset(記)
_問的範圍 = '\\b(?:in total|altogether|in all|own|owns|with (?:him|her|them))\\b'

def 有存進去(句們: list) -> bool:
    import 基本
    import 載入
    import 螺旋語 as 語
    表 = 載入.表('概念/行成事實_放著.json')
    return any((d['原形'].lower() in (*表['一定是存進去'], *表['一定是拿回來']) for s in 句們 for d in 語.取欄(基本.讀(s), '動')))

def 舊路分不出(題: str, 答=None) -> str:
    import re
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if str(答).strip().startswith('-') and 禁透支(題) and 有存進去(身):
        import 載入
        表 = 載入.表('常識/地方的服務.json')['透支限制']
        問字 = set(re.findall('[a-z]+', 問.lower()))
        if 問字.intersection(表['問戶頭']) and (not 問字.intersection(表['負債'])) and (not 問字.intersection(表['問差'])):
            return '戶頭不夠，題目禁止透支'
    if not re.search(_問的範圍, 問, re.I) or not 有存進去(身):
        return ''
    return '存進去、提出來的還是他的，問一共要分開算，還沒讀懂'

def 換丟了(題: str, 新: str) -> bool:
    import re
    import 載入
    列們 = 載入.表('常識/地方的服務.json')['地方'].values()
    有 = lambda 文, w: len(re.findall(f'\\b{re.escape(w)}\\b', 文, re.I))
    寄 = [w for x in 列們 if not x['在身上'] for w in x['叫'] if 有(題, w)]
    if not 寄 or _問著.get() or any((有(題, w) for x in 列們 for w in x.get('不是', ()))):
        return False
    身 = [w for x in 列們 if x['在身上'] for w in x['叫'] if 有(題, w)]
    import 題文正規
    *前, 問 = 題文正規.切句(題) or ['']
    if any((有(問, w) and (not 有(新, w)) for w in 寄)) and 有存進去(前) and any((re.search('\\d', s) and (not any((有(s, w) for w in 寄))) and (not 有存進去([s])) for s in 前)):
        return True
    if not _歸這裡(題):
        return False
    return any((有(新, w) < 有(題, w) for w in [*寄, *身])) or len(re.findall(_問的範圍, 新, re.I)) < len(re.findall(_問的範圍, 題, re.I))
