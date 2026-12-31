# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語
from .挖掉 import 邊長
_鋪 = {'tile', 'cover', 'pave', 'fill', 'carpet'}
_拿 = {'use', 'place', 'put', 'lay', 'arrange'}
_片 = {'square', 'tile', 'paver', 'slab', 'block', 'stone', 'sticker', 'sheet', 'mat'}

def 看(行們: list) -> tuple | None:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    角, 修, 數們, 動們 = (語.取欄(行們, k) for k in ('角', '修', '數', '動'))
    鋪 = [v for v in 動們 if v['原形'] in _鋪]
    if len(鋪) != 1 or any((v['情形'] in ('沒做', '不能') or v['原形'] not in {*_鋪, *_拿, 'want', 'need', 'plan', 'be', 'have', 'measure'} for v in 動們)) or any((n['值'] == 'x' for n in 數們)):
        return None
    誰 = lambda 號, *色: [r['誰'] for r in 角 if r['號'] == 號 and r['角色'] in 色]
    方 = lambda x: 詞[x]['原形'] == 'square' or any((m['號'] == x and m['修'].lower() in ('square', 'unit') for m in 修))
    代 = {d['號'] for d in 語.取欄(行們, '代')}
    地們 = [x for x in 誰(鋪[0]['號'], '受') if x in 代 or (x in 詞 and 詞[x]['單複'] == '單')]
    片們 = {x for x in [*誰(鋪[0]['號'], '主', '帶'), *(y for d in 地們 for y in 誰(d, '帶')), *(y for v in 動們 if v['原形'] in _拿 for y in 誰(v['號'], '受'))] if x in 詞 and 詞[x]['單複'] == '多' and (詞[x]['原形'] in _片) and 方(x)}
    if len(地們) != 1 or len(片們) != 1 or 詞.get(地們[0], {}).get('型別') == '度量':
        return None
    地, 片 = (地們[0], 片們.pop())
    片邊, 地邊 = (邊長(片, 詞, 角, 修, 數們), 邊長(地, 詞, 角, 修, 數們) if 地 in 詞 and 方(地) else None)
    算到 = {x[0]['位'] for x in (片邊, 地邊) if x}
    if not 片邊 or any((n['值'][:1].isdigit() and n['原字'].lower() not in ('a', 'an', 'one') and (n['位'] not in 算到) for n in 數們)):
        return None
    return (詞.get(地), 地邊, 詞[片], 片邊)
