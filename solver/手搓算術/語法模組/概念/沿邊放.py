# -*- coding: utf-8 -*-
from __future__ import annotations
import contextvars
import re
import 尺寸句 as 法
import 螺旋語 as 語
from 基本.查 import 用處的字
from . import 圍一圈
_不算 = {'excluding', 'without', 'besides', 'except', 'not'}
_邊 = {'side', 'edge', 'border'}

def _幾邊(字們) -> int | None:
    from 常識 import 集合
    本 = {w.replace('gular', 'gle').removesuffix('al') for w in 字們}
    幾 = {int(值) for w in 本 if (值 := 集合.屬性(w, '邊數')['值'])}
    return 幾.pop() if len(幾) == 1 else None
前面說幾邊: contextvars.ContextVar = contextvars.ContextVar('前面說幾邊', default=None)
前面說滿: contextvars.ContextVar = contextvars.ContextVar('前面說滿', default=False)

def 整題幾邊(文: str) -> int | None:
    字 = re.findall('[a-z]+', 文.lower())
    return _幾邊((w for w, 後 in zip(字, [*字[1:], '']) if not (w == 'square' and 圍一圈.是長度(後))))

def 記幾邊(描述: str) -> None:
    前面說幾邊.set(整題幾邊(描述))
    說 = {*re.findall('[a-z]+', 描述.lower())}
    前面說滿.set(bool(說 & {*用處的字('裡面排滿')}) and (not 說 & {*用處的字('裡面是空的')}) and ('square' in 說))

def 看(行們: list) -> tuple | None:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    角, 修, 數們, 動們 = (語.取欄(行們, k) for k in ('角', '修', '數', '動'))
    字們 = {d['原字'].lower() for k in ('字', '詞', '動', '數') for d in 語.取欄(行們, k)}
    if any((v['情形'] in ('沒做', '不能') for v in 動們)) or 字們 & _不算:
        return None
    每一個, 全部 = (用處的字('每一個'), 用處的字('全部'))
    誰 = lambda 號, *色: [r['誰'] for r in 角 if r['號'] == 號 and r['角色'] in 色]
    修的 = lambda 號: [m['修'].lower() for m in 修 if m['號'] == 號]
    每 = {n['跟'] for n in 數們 if n['原字'].lower() in 每一個}
    都 = {n['跟'] for n in 數們 if n['原字'].lower() in 全部 or (n['原字'].lower() not in 每一個 and 字們 & {*全部})}
    整數 = [n for n in 數們 if n['值'].isdigit() and n['原字'].lower() not in ('a', 'an') and (n['跟'] in 詞)]
    格們 = [x for x in 詞 if 詞[x]['原形'] in ('grid', 'array')]
    if len(格們) == 1 and (甲乙 := _幾乘幾(行們)) and [x for x in 每 | 都 if x in 詞 and 詞[x]['原形'] in ('spot', 'position', 'point', 'place') and {*修的(x)} & {'border', 'edge', 'outer', 'outside', 'boundary'}]:
        物 = [n['跟'] for n in 整數 if n['原字'].lower() == 'one']
        return (詞[物[0]], 詞[格們[0]], [(甲乙[0], 2), (甲乙[1], 2)], True) if len(物) == 1 else None
    是邊 = lambda x: x in 詞 and 詞[x]['原形'] in _邊
    是東西 = lambda x: x in 詞 and 詞[x]['型別'] not in ('度量', '人', '時間', '錢') and (詞[x]['原形'] not in {*_邊, 'corner', 'part', 'outside'}) and (not 法.是圍物(詞[x]['原形']))
    每邊, 幾條 = ([x for x in 每 if 是邊(x)], [int(n['值']) for n in 整數 if 是邊(n['跟']) and n['跟'] in 都 | 每 and (int(n['值']) > 2)])
    放 = [n for n in 整數 if int(n['值']) > 1 and (是東西(n['跟']) or 詞[n['跟']]['型別'] == '人') and ('corner' not in 修的(n['跟']))]
    if (長短 := _長短邊(放, 詞, 角, 修的, 每)):
        return (*長短, _角上算進去(詞, 角, 修的, 每 | 都, 字們, {詞[x]['原形'] for x in 詞 if 是東西(x)}))
    if len({n['值'] for n in 放}) > 1 or len({*幾條}) > 1 or len(整數) - len(放) - len(幾條) - sum((n['值'] in ('1', '2') for n in 整數 if n not in 放)) > 0:
        return None
    角上 = _角上算進去(詞, 角, 修的, 每 | 都, 字們, {詞[x]['原形'] for x in 詞 if 是東西(x)})
    if not 角上 and (not 放) and (not 每邊) and ('also' not in 字們) and (len(動們) == 1) and (動們[0]['原形'] == 'be') and (len((一們 := [x for x in 誰(動們[0]['號'], '受') if 是東西(x) and 詞[x]['單複'] == '單'])) == 1) and any((詞.get(x, {}).get('原形') == 'corner' and x in 每 and (not 誰(x, '內', '屬')) for x in 誰(動們[0]['號'], '主', '處'))):
        return (詞[一們[0]], None, [(None, None)], '有')
    if not 角上 and any((詞[x]['原形'] == 'corner' for x in 詞)):
        return None
    if 放 and 每邊:
        物 = 放[0]['跟']
        if (方 := _排成方陣(詞, 角, 動們, 修的, 字們)):
            return (詞[物], None, [(放[0], 4)], 方)
    elif not 放 and (每邊 or 幾條):
        邊們 = {*每邊, *(n['跟'] for n in 整數 if 是邊(n['跟']) and n['跟'] in 都)}
        上的 = [x for r in 角 if r['角色'] == '處' and r['誰'] in 邊們 for x in ([r['號']] if r['號'] in 詞 else 誰(r['號'], '受') or 誰(r['號'], '主'))] + [x for r in 角 if r['角色'] == '受' and r['誰'] in 邊們 for x in 誰(r['號'], '主')]
        上的 = [x for x in dict.fromkeys(上的) if 是東西(x) and 詞[x]['單複'] == '多']
        if len(上的) != 1:
            return None
        物 = 上的[0]
    elif 角上 and (not 放) and (len((角的 := [x for x in 詞 if 'corner' in 修的(x) and 是東西(x)])) == 1):
        return (詞[角的[0]], None, [(None, None)], True)
    else:
        return None
    地們 = {y for x in 詞 if 是邊(x) or 詞[x]['原形'] in ('boundary', 'perimeter', 'outside') for y in 誰(x, '內') if y in 詞 and (not 是邊(y))} or {x for x in 詞 if 'thick' in 字們 and 詞[x]['原形'] in ('frame', 'ring')}
    地們 = 地們 or {x for r in 角 if r['角色'] == '處' and 是邊(r['誰']) for x in 誰(r['號'], '主') if 放 and x in 詞 and (x != 物) and (詞[x]['型別'] != '人')}
    if len(地們) > 1 or (not 放 and (not 地們)) or any((詞[x]['原形'] in 法.說尺寸的字('體') for x in 地們)):
        return None
    地 = 地們.pop() if 地們 else ''
    邊數 = 幾條[0] if 幾條 else _幾邊([*修的(地), 詞[地]['原形']]) if 地 else 前面說幾邊.get()
    框 = 'thick' in 字們 and 'wide' in 字們 and 地 and (詞[地]['原形'] in ('frame', 'ring'))
    if 每邊 and {*修的(每邊[0])} & {'long', 'longer', 'short', 'shorter'}:
        邊數 = 2 if 邊數 == 4 or 前面說幾邊.get() == 4 else None
        字們 = 字們 - {'long'}
    if not 放 and (not 邊數) or (放 and (not 角上) and (not 框) and (not 邊數 or 字們 & {'thick', 'wide', 'tall', 'high', 'long'})):
        return None
    if 放 and 邊數 == 4 and ({*幾條} <= {4}) and (not 角上) and (not 框):
        if 字們 & {*用處的字('裡面是空的')}:
            return (詞[物], 詞.get(地), [(放[0], 邊數)], True)
        if 字們 & {*用處的字('裡面排滿')} or 前面說滿.get():
            return (詞[物], 詞.get(地), [(放[0], 邊數)], '滿')
    return (詞[物], 詞.get(地), [(放[0] if 放 else None, 邊數)], 角上 or bool(框))

def 問(行們: list) -> tuple | None:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    角, 數們, 動們 = (語.取欄(行們, k) for k in ('角', '數', '動'))
    x們 = [n for n in 數們 if n['值'] == 'x']
    if len(動們) != 1 or len(x們) != 1 or len([n for n in 數們 if n['值'] != '1']) != 1:
        return None
    誰 = lambda *色: [r['誰'] for r in 角 if r['號'] == 動們[0]['號'] and r['角色'] in 色 and (r['誰'] in 詞)]
    if 動們[0]['原形'] in {'mark', 'line', *法.說尺寸的字('圍的說法')}:
        主, 受 = (誰('主'), 誰('受'))
    elif 前面說幾邊.get() and any((r['號'] == 動們[0]['號'] and r['角色'] == '處' and (r['依據'].lower() == 'around') for r in 角)):
        主, 受 = (誰('主') or 誰('受'), 誰('處'))
    else:
        return None
    if 主 != [x們[0]['跟']] or len(受) != 1 or 詞[主[0]]['型別'] == '度量' or (詞[主[0]]['單複'] != '多') or 法.是圍物(詞[主[0]]['原形']):
        return None
    return (詞[主[0]], 詞[受[0]])

def _排成方陣(詞, 角, 動們, 修的, 字們) -> str:
    實心 = 字們 | {m for x in 詞 for m in 修的(x)}
    if 字們 & {'hollow', 'corner', 'corners'} or (字們 & {'around', 'along'} and (not 實心 & {'solid', 'filled', 'formation'})):
        return ''
    動的 = {v['號'] for v in 動們}
    方們 = [x for x in 詞 if 'square' in [*修的(x), 詞[x]['原形']] and any((r['誰'] == x and r['號'] in 動的 and (r['角色'] == '受' and v['原形'] in ('form', 'make') or (r['角色'] in ('處', '到') and r['依據'].lower() in ('in', 'into'))) for r in 角 for v in 動們 if v['號'] == r['號']))]
    if len(方們) != 1:
        return ''
    if 詞[方們[0]]['原形'] in ('formation', 'array') or {'solid', 'filled'} & {*修的(方們[0])}:
        return '滿'
    return '沒說滿' if 詞[方們[0]]['原形'] == 'square' else ''

def _長短邊(放, 詞, 角, 修的, 每) -> tuple | None:
    if len(放) != 2:
        return None
    幾 = {}
    for n in 放:
        for r in 角:
            if r['號'] == n['跟'] and r['角色'] == '處' and (r['誰'] in 每) and (詞.get(r['誰'], {}).get('原形') in _邊):
                幾.update({w: n for w in 修的(r['誰']) if w in ('long', 'longer', 'short', 'shorter')})
    地 = {x for r in 角 if r['角色'] == '主' and r['誰'] in 詞 for x in [r['誰']] if _幾邊([*修的(x), 詞[x]['原形']]) == 4}
    if len(幾) != 2 or len({n['位'] for n in 幾.values()}) != 2 or len({詞[n['跟']]['原形'] for n in 放}) != 1 or (len(地) != 1):
        return None
    return (詞[放[0]['跟']], 詞[地.pop()], [(n, 2) for n in 放])

def _幾乘幾(行們) -> list:
    們 = [n for n in 語.取欄(行們, '數') if n['原字'].isdigit() and n['值'].isdigit()]
    有乘 = any((d['原字'].lower().startswith('by') or d['原字'].lower() == 'x' for d in 語.取欄(行們, '字')))
    return 們 if len(們) == 2 and 有乘 else []

def _角上算進去(詞, 角, 修的, 每個, 字們, 物們) -> bool:
    角們 = {x for x in 詞 if 詞[x]['原形'] == 'corner' or 'corner' in 修的(x)}
    每角 = {x for x in 角們 if x in 每個}
    if 角們 and 字們 & {*用處的字('算在裡面'), 'shared'}:
        return True
    帶著 = {r['誰'] for r in 角 if r['角色'] == '帶'}
    是那種 = lambda x: x in 詞 and 詞[x]['原形'] in 物們 | {'one'}
    在角上 = {r['號'] for r in 角 if r['角色'] == '處' and r['誰'] in 每角}
    在角上 |= {q['誰'] for r in 角 if r['角色'] == '處' and r['誰'] in 每角 for q in 角 if q['號'] == r['號'] and q['角色'] in ('主', '受')}
    共用 = 'both' in 字們 and any((r['角色'] == '主' and r['誰'] in 每角 for r in 角))
    return 共用 or any((是那種(x) and x in 帶著 for x in 在角上))
