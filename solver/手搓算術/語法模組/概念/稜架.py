# -*- coding: utf-8 -*-
from __future__ import annotations
import 尺寸句 as 法
import 螺旋語 as 語
from 基本.查 import 用處的字
from .圍一圈 import 是長度
_稜 = {'edge', 'frame', 'framework', 'skeleton', 'outline'}

def _是體(d) -> bool:
    return d['原形'] in 法.說尺寸的字('體') or 法.圖形是哪種(d['原形']) == '正方體'

def _一條條(字: str) -> bool:
    return 法.是圍物(字) or 字 in 法.說尺寸的字('條狀')

def _格(行們) -> tuple:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    角, 修, 動們 = (語.取欄(行們, k) for k in ('角', '修', '動'))
    return (詞, 角, 修, 動們, lambda 號, *色: [r['誰'] for r in 角 if r['號'] == 號 and r['角色'] in 色])

def 看(行們: list) -> tuple | None:
    詞, 角, 修, 動們, 誰 = _格(行們)
    if any((v['情形'] == '沒做' for v in 動們)) or any((r['依據'].lower() == 'around' for r in 角)) or any((n['值'] == 'x' for n in 語.取欄(行們, '數'))):
        return None
    for v in 動們:
        if (沿 := _沿著每條稜(v, 行們, 詞, 修, 動們, 誰)):
            return 沿
        體 = [y for x in 誰(v['號'], '受') if x in 詞 for y in ([x] if _是體(詞[x]) else 誰(x, '內', '屬') if 詞[x]['原形'] in _稜 else []) if y in 詞 and _是體(詞[y])]
        料 = [詞[x] for x in 詞 if x not in 體 and _一條條(詞[x]['原形'])] or [{'原字': m['修'], '位': m['位']} for x in 誰(v['號'], '主') for m in 修 if m['號'] == x and _一條條(m['修'].lower())]
        if len({*體}) == 1 and len(料) == 1 and (v['原形'] not in ('have', 'hold', 'wrap', 'tie', 'cover', 'put', 'place')):
            return (料[0], 詞[體[0]])
        方 = [x for x in 誰(v['號'], '受') if x in 詞 and 詞[x]['原形'] in _稜 - {'edge'} and any((m['號'] == x and _是體({'原形': m['修'].lower()}) for m in 修))]
        if not 料 and len(方) == 1 and (v['原形'] in ('make', 'build', 'construct', 'form')):
            return (詞[方[0]], 詞[方[0]])
    return None

def _沿著每條稜(v, 行們, 詞, 修, 動們, 誰) -> tuple | None:
    全 = {n['跟'] for n in 語.取欄(行們, '數') if n['原字'].lower() in {*用處的字('全部'), *用處的字('每一個')}}
    稜 = [r['誰'] for r in 語.取欄(行們, '角') if r['號'] == v['號'] and r['角色'] == '處' and (r['依據'].lower() in ('along', 'on')) and (r['誰'] in 全) and (詞.get(r['誰'], {}).get('原形') == 'edge')]
    料 = [詞[x] for x in dict.fromkeys(誰(v['號'], '受') + 誰(v['號'], '主')) if x in 詞 and _一條條(詞[x]['原形'])]
    if v['原字'].lower() == v['原形'] and _一條條(v['原形']):
        料 = [{'原字': v['原字'], '位': v['位']}]
    if len(稜) != 1 or len(料) != 1:
        return None
    在 = [x for x in 誰(稜[0], '內', '屬') if x in 詞]
    體 = [x for x in 在 if _是體(詞[x])]
    if 在 and (not 體) and (not any((m['號'] in 在 and 詞[在[0]]['原形'] in _稜 and _是體({'原形': m['修'].lower()}) for m in 修))):
        return None
    return (料[0], 詞[體[0]] if 體 else None)

def 問(行們: list) -> tuple | None:
    詞, 角, 修, 動們, 誰 = _格(行們)
    x們 = [n['跟'] for n in 語.取欄(行們, '數') if n['值'] == 'x']
    if len(x們) != 1 or 詞.get(x們[0], {}).get('型別') != '度量' or any((m['號'] == x們[0] for m in 修)) or (not any((x in 詞 and _一條條(詞[x]['原形']) for x in 誰(x們[0], '內')))):
        return None
    稜 = [x for x in 詞 if 詞[x]['原形'] == 'edge' and 詞[x]['單複'] == '多']
    if len(稜) != 1 or any((r['依據'].lower() == 'around' for r in 角)):
        return None
    體 = [x for x in 詞 if _是體(詞[x])]
    if any((n['跟'] == 稜[0] and n['值'].isdigit() and (n['值'] != '12') for n in 語.取欄(行們, '數'))) or len(體) > 1:
        return None
    return (詞[x們[0]], 詞[體[0]] if 體 else None)

def 說稜(行們: list) -> tuple | None:
    詞, _, 修, 動們, 誰 = _格(行們)
    if not 動們 or 動們[0]['原形'] != 'have' or 動們[0]['情形'] == '沒做' or any((v['原形'] != 'measure' for v in 動們[1:])):
        return None
    主, 受 = (誰(動們[0]['號'], '主'), [x for x in 詞 if 詞[x]['原形'] in ('edge', 'side')])
    數 = [n for n in 語.取欄(行們, '數') if n['值'][:1].isdigit() and n['原字'].lower() not in ('a', 'an', 'one')]
    if len(主) != 1 or 主[0] not in 詞 or len(受) != 1 or (len(數) != 1):
        return None
    單 = next((w for w in [*(詞[x] for x in 詞 if x == 數[0]['跟'] and x != 受[0]), *({'原字': m['修'], '位': m['位']} for m in 修 if m['號'] == 受[0])] if 是長度(w['原字'].lower())), None)
    if 單 and int(數[0]['位']) < int(單['位']) and (int(單['位']) < int(詞[受[0]]['位']) or (詞[受[0]]['單複'] == '多' and 法.圖形是哪種(詞[主[0]]['原形'])) or len(動們) > 1):
        return (詞[主[0]], 數[0], 單, 詞[受[0]])
    前面有字 = min((int(d['位']) for k in ('字', '詞', '動', '數', '代', '提到') for d in 語.取欄(行們, k) if str(d.get('位', '')).isdigit())) > 0
    return (詞[主[0]], 數[0], None, 詞[受[0]]) if 前面有字 and 數[0]['值'] == '12' and (數[0]['跟'] == 受[0]) and (詞[受[0]]['原形'] == 'edge') and _是體(詞[主[0]]) else None
