# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 螺旋語 as 語
from 概念 import 並列團體, 放在一起
from 概念.總共 import _文, _根, _什麼人都可能是, 不懂, 是一種, 讀全
_靜 = {'有', '是', '放'}

def 集們(行們) -> list:
    甲 = 並列團體.讀全(行們)
    return 甲 + 放在一起.讀(行們, len(語.取欄(甲, '集')) + 1)

def 問(問行: list, 行們: list, 連: dict | None=None) -> str:
    try:
        return _問(問行, 行們, 連 or {})
    except 不懂 as e:
        return 語.行('不懂', '總共', str(e), '')

def _問(問行, 行們, 連) -> str:
    全 = [*行們, 問行]
    文, 集行 = (_文(全), 語.取欄(集們(行們), '集'))
    料, k = (文.料[-1], len(全))
    問的 = [n['跟'] for n in 料.全部('數') if n['值'] == 'x']
    總數 = any((n['怎麼跟'] == '其中' and n['值'] in ('number', 'total') for n in 料.全部('數')))
    if 總數 and (not 問的):
        問的 = [n['跟'] for n in 料.全部('數') if n['值'] in ('number', 'total')]
    if len(問的) != 1 or 問的[0] not in 料.卡 or 料.型別(問的[0]) in ('度量', '錢', '時間'):
        raise 不懂('看不出問的是哪一種東西有幾個')
    物 = 問的[0]
    名, 飾 = (_根(料.卡[物]['原形']), {m['修'].lower() for m in 料.修.get(物, [])} - {'total', 'whole', 'all', 'different'})
    if 料.卡[物]['原形'].lower() in ('percent', 'percentage', 'fraction'):
        raise 不懂('問的是占多少，不是總共')
    if any((d['算什麼'] not in ('幾個', '總共', '') for d in 語.取欄(問行, '問'))) or 語.取(問行, '要'):
        raise 不懂('問的不是總共有幾個')
    內 = next((_根(料.卡[x]['原形']) for x in 料.誰(物, '內') if x in 料.卡), '')
    事 = [r['號'] for r in 料.全部('角', 誰=物) if r['號'] in 料.類]
    if any((v['情形'] == '沒做' for v in 料.動們)) or 料.有字 & {'more', 'left', 'now', 'fewer', 'each'}:
        raise 不懂('問的不是總共有幾個')
    主 = [h for e in 事 for h in 料.誰(e, '主') if h != 物 and h in 料.卡]
    筆們 = 語.取欄(讀全(行們), '筆')
    誰 = set().union(*(_哪些(文, f'{h}@{k}', 集行, 連) for h in 主)) if 主 else None
    裡 = _裝著(文, [f'{h}@{k}' for h in 主], 集行)
    問動 = next((v['原形'] for v in 料.動們 if v['號'] in 事), '')
    問類 = 料.類.get(事[0], '是') if 事 else '是'
    中 = []
    for d in 筆們:
        自 = {文.身(x) for x in d['誰的'].split()}
        像 = 是一種(d['名'], 名)
        if not 像 and d['名'] in _什麼人都可能是() and (名 not in _什麼人都可能是()) and (料.型別(物) == '人'):
            像 = True
        if 像 is None and 內:
            像 = 是一種(d['名'], 內)
        在 = 誰 is None or d['代號'] in 裡 or (bool(自) and 自 <= 誰)
        if 像 is not False and (not 在) and any(('代' in str(x) for x in 自)):
            raise 不懂('有一筆不知道是誰的')
        if not 在:
            if 自 and 自 & (誰 or set()) and (像 is not False):
                raise 不懂(f"{d['值']} {d['名']} 不只是他們的")
            if not 自 and 像 is not False:
                raise 不懂(f"{d['值']} {d['名']} 是誰的，沒說")
            continue
        if 像 is False:
            continue
        if 像 is None:
            raise 不懂(f"不知道 {d['名']} 算不算 {名}")
        if 飾 and (not 飾 <= set(d['樣'].split())):
            if d['樣']:
                continue
            raise 不懂(f"{d['值']} {d['名']} 是不是 {'、'.join(sorted(飾))}，沒說")
        if d['各'] == '裡':
            raise 不懂(f"{d['值']} {d['名']} 是裡面的一份，歸群和份")
        if d['各'] not in ('', '各'):
            raise 不懂(f"{d['值']} {d['名']} 不是單純有幾個")
        類, 動 = d['怎麼有'].split(':')
        if not (類 in _靜 | {''} and 問類 in _靜 or 動 == 問動):
            raise 不懂(f"{動} 和 {問動 or '有'} 不是同一件事")
        中.append(d['代號'])
    有份 = {文.身(x) for d in 筆們 if d['代號'] in 中 for x in d['誰的'].split()}
    if 誰 and 有份 and (缺 := [x for x in 誰 if x not in 有份 and _是一個人(文, x)]):
        raise 不懂(f"{'、'.join((x[0] for x in 缺))} 有幾個沒說")
    if len(中) < 2 and (not any((d['各'] == '各' for d in 筆們 if d['代號'] in 中))) and (not 料.全部('角', 角色='共')):
        raise 不懂('只有一筆，不用加' if 中 else '沒有一筆是他們的')
    if not 中:
        raise 不懂('沒有一筆是他們的')
    return 語.行('總', 名, ' '.join(中))

def _哪些(文, 號句, 集行, 連) -> set:
    h, k = 號句.split('@')
    料 = 文.料[int(k) - 1]
    編 = {d['代號']: d for d in 集行}
    if 料.是代(h):
        if 號句 in 連:
            return _攤開(文, 編[連[號句]], 編, 集行, 連)
        們 = {frozenset(_攤開(文, d, 編, 集行, 連)) for d in 集行 if d['為什麼'] in ('並列', '同一件事') and d['成員'].startswith('人')}
        們 = {x for x in 們 if not any((x < y for y in 們))}
        if len(們) != 1:
            raise 不懂(f"{料.字(h)} 是哪些人，{('沒有對到' if not 們 else '對到不只一組')}")
        return set(next(iter(們)))
    if 料.型別(h) == '人' and 料.卡[h]['單複'] == '多':
        團根 = {_根(m['修'].split()[-1]) for m in 料.修.get(h, [])} | {_根(料.卡[x]['原形']) for x in 料.誰(h, '內')}
        團 = [d for d in 集行 if d['為什麼'] == '團體' and (not 團根 or 文.身(d['在哪'])[0] in 團根)]
        if len(團) == 1:
            return _攤開(文, 團[0], 編, 集行, 連) | {文.身(團[0]['在哪'])}
        們 = {frozenset(_攤開(文, d, 編, 集行, 連)) for d in 集行 if d['為什麼'] in ('並列', '同一件事') and any((n['值'] == d['個數'] for n in 料.全部('數', 跟=h)))}
        if len(們) == 1:
            return set(next(iter(們)))
    if 料.型別(h) == '一群人':
        團 = [d for d in 集行 if d['為什麼'] == '團體' and 文.身(d['在哪'])[0] == 文.身(號句)[0]]
        if len(團) == 1:
            return _攤開(文, 團[0], 編, 集行, 連) | {文.身(團[0]['在哪'])}
    return {文.身(號句)}

def _是一個人(文, 身) -> bool:
    return any((料.型別(h) == '人' and 料.卡[h]['單複'] == '單' and (文.身(f'{h}@{k}') == 身) for k, 料 in enumerate(文.料, 1) for h in 料.卡 if not 料.是代(h) and 料.型別(h)))

def _攤開(文, d, 編, 集行, 連) -> set:
    出 = set()
    for x in d['成員'].split():
        if x in 編:
            出 |= _攤開(文, 編[x], 編, 集行, 連) | {文.身(編[x]['在哪'])}
        elif 文.料[int(x.split('@')[1]) - 1].是代(x.split('@')[0]):
            出 |= _哪些(文, x, [y for y in 集行 if y is not d], 連)
        else:
            出.add(文.身(x))
    return 出

def _裝著(文, 主們, 集行) -> set:
    編 = {d['代號']: d for d in 集行}
    出, 看 = (set(), [d for d in 集行 if d['為什麼'] == '放在一起' and any((_同容器(文, d['在哪'], h) for h in 主們))])
    while 看:
        for x in 看.pop()['成員'].split():
            看.append(編[x]) if x in 編 else 出.add(x)
    return 出

def _同容器(文, a, b) -> bool:
    x, y = (文.身(a), 文.身(b))
    return x[0] == y[0] and (not y[2] or set(y[2]) <= set(x[2])) and (not y[1] or x[1] == y[1])

def 加(總: str, 筆行: list, 行們: list) -> F | None:
    import 集合表
    文 = _文(行們)
    筆 = {d['代號']: d for d in 語.取欄(筆行, '筆')}
    處 = {x: d['在哪'] for d in 語.取欄(集們(行們), '集') if d['為什麼'] == '放在一起' for x in d['成員'].split()}
    都是人 = lambda d: all((文.料[int(h.split('@')[1]) - 1].型別(h.split('@')[0]) in ('人', '一群人') for h in d['誰的'].split()))
    表, 號 = (集合表.表(), [])
    for x in 語.取欄([總], '總')[0]['哪幾筆'].split():
        d = 筆[x]
        倍 = len(d['誰的'].split()) if d['各'] == '各' else 1
        號.append((表.新('物品', int(d['值']) * 倍, [], x, ' '.join([d['樣'], d['名']]).strip()), d))
    for i, (a, x) in enumerate(號):
        for b, y in 號[i + 1:]:
            人異 = bool(處.get(x['代號']) and 處.get(y['代號']) and (處[x['代號']] != 處[y['代號']])) or (都是人(x) == 都是人(y) and {文.身(h) for h in x['誰的'].split()} != {文.身(h) for h in y['誰的'].split()})
            樣異 = x['名'] != y['名'] and (not 是一種(x['名'], y['名'])) and (not 是一種(y['名'], x['名'])) or bool(x['樣'] and y['樣'] and (x['樣'] != y['樣']))
            if 人異 or 樣異:
                表.標互斥(a, b)
                if 人異:
                    表.節點[a]['名'], 表.節點[b]['名'] = (f"{表.節點[a]['名']} {a}", f"{表.節點[b]['名']} {b}")
    v = 表.加總([a for a, _ in 號])
    return None if v is None else F(v)

def 答(題: str) -> tuple:
    import 題文正規
    句 = [x.strip() for x in 題文正規.切句(re.sub('\\b(Mr|Mrs|Ms|Dr)\\. ', '\\1 ', 題)) if x.strip()]
    if len(句) < 2 or not 句[-1].endswith('?') or any((x.endswith('?') for x in 句[:-1])):
        return (None, '不是剛好一個問句在最後', [])
    import 基本
    底 = [基本.讀(x) for x in 句]
    try:
        筆 = 讀全(底[:-1])
    except 不懂 as e:
        return (None, str(e), [])
    問的 = 問(底[-1], 底[:-1])
    if 語.種類(問的) == '不懂':
        return (None, 問的, 筆)
    v = 加(問的, 筆, 底[:-1])
    return (None, '可能重疊，不能直接加', 筆 + [問的]) if v is None else (str(v), 問的, 筆 + [問的])
