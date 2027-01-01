# -*- coding: utf-8 -*-
from __future__ import annotations
import 尺寸句 as 法
import 螺旋語 as 語
from 基本.查 import 用處的字
_塗 = {'paint', 'cover', 'wrap', 'color', 'colour', 'coat', 'varnish', 'glue'}
_留 = {'leave', 'skip', 'keep', 'omit'}
_面 = {'face', 'surface'}
_哪面 = {'top', 'bottom', 'base', 'lid'}

def 看(行們: list) -> tuple | None:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    角, 修, 數們, 動們 = (語.取欄(行們, k) for k in ('角', '修', '數', '動'))
    字們 = {d['原字'].lower() for k in ('字', '詞', '動') for d in 語.取欄(行們, k)}
    誰 = lambda 號, *色: [r['誰'] for r in 角 if r['號'] == 號 and r['角色'] in 色]
    哪面 = lambda x: {w for w in [詞[x]['原形'], *(m['修'].lower() for m in 修 if m['號'] == x)] if w in _哪面} if x in 詞 else set()
    沒塗的動 = {v['號'] for v in 動們 if v['情形'] == '沒做' or _原(v) in _留}
    塗的動 = [v for v in 動們 if _原(v) in _塗 and v['情形'] in ('發生', '沒說')]
    if not 塗的動 and (not {'paint', 'receive'} <= 字們):
        return None
    不塗號 = {x for v in 沒塗的動 for x in 誰(v, '主', '受') if 哪面(x)} | {x for r in 角 if r['角色'] == '除外' for x in (r['誰'], r['號']) if 哪面(x)}
    不塗 = list(dict.fromkeys((w for x in 詞 if x in 不塗號 for w in sorted(哪面(x)))))
    if 'except' in 字們 and (not 不塗) or (any((v['情形'] == '沒做' for v in 動們)) and (not 不塗)):
        return None
    全部 = {*用處的字('全部'), *用處的字('每一個')}
    面們 = [x for x in 詞 if x not in 不塗號 and (詞[x]['原形'] in _面 or (詞[x]['原形'] == 'side' and (不塗 or any((哪面(y) for v in 塗的動 for y in 誰(v['號'], '受'))))))]
    另 = [x for v in 塗的動 for x in 誰(v['號'], '受') if x not in 面們 and x not in 不塗號 and (詞.get(x, {}).get('原形') in _哪面)]
    不位 = next((int(w['位']) for w in 語.取欄(行們, '字') if w['原字'].lower() == 'not'), None)
    if 不位 is not None and (不的 := [x for x in 另 if int(詞[x]['位']) > 不位]):
        不塗, 另 = (list(dict.fromkeys([*不塗, *(w for x in 不的 for w in sorted(哪面(x)))])), [x for x in 另 if x not in 不的])
    if len(面們) != 1:
        return None
    幾 = [n for n in 數們 if n['值'].isdigit() and n['原字'].lower() not in ('a', 'an') and (n['跟'] == 面們[0])]
    都 = [n for n in 數們 if n['原字'].lower() in 全部 and (n['跟'] == 面們[0] or n['跟'] in 不塗號)]
    if len(幾) > 1 or (not 幾 and (len(都) != 1 or 另)):
        return None
    值 = int(幾[0]['值']) + len(另) if 幾 else 6 - len(不塗)
    if 幾 and 值 == 6 and 不塗 or not 1 <= 值 <= 6:
        值 = 6 - len(不塗)
    是體 = lambda x: 詞[x]['原形'] in 法.說尺寸的字('體') or 法.圖形是哪種(詞[x]['原形']) == '正方體'
    主們 = [x for v in 塗的動 for x in 誰(v['號'], '受') if x in 詞 and 是體(x)] + [x for x in 誰(面們[0], '內') if x in 詞 and 是體(x)] or [x for x in 詞 if 是體(x)]
    if len({*主們}) > 1:
        return None
    return (詞[主們[0]] if 主們 else None, 幾 or 都, 值, 不塗)

def _原(v) -> str:
    return next((w for w in _塗 | _留 if v['原字'].lower() in (w + 'es', w + 'ed', w + 's')), v['原形'])

def 問(行們: list) -> tuple | None:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    數們, 動們, 修, 角 = (語.取欄(行們, k) for k in ('數', '動', '修', '角'))
    x們 = [n for n in 數們 if n['值'] == 'x']
    if len(x們) != 1 or not 動們:
        return None
    修的 = lambda d: {m['修'].lower() for m in 修 if m['號'] == d['號']}
    d = 詞.get(x們[0]['跟'])
    平方 = d and d['型別'] == '度量' and ('square' in 修的(d))
    面 = [詞[r['誰']] for v in 動們 if v['原形'] in _塗 for r in 角 if r['號'] == v['號'] and r['角色'] == '受' and (r['誰'] in 詞) and (詞[r['誰']]['原形'] in _面)]
    if 平方 and len(動們) == 2 and (len(面) == 1):
        說 = [n for n in 數們 if n['跟'] == 面[0]['號']]
        return (d, '表面積') if 說 and all((n['值'] == '6' or n['原字'].lower() in {*用處的字('全部'), *用處的字('每一個')} for n in 說)) else None
    if len(動們) != 1 or len(詞) != 1 or len(數們) != 1:
        return None
    if any((r['角色'] == '主' and r['誰'] in {d['號'] for d in 語.取欄(行們, '代') if d['原字'].lower() == 'it'} for r in 角)):
        return None
    if 動們[0]['原形'] == 'be' and (d := next(iter(詞.values())))['原形'] == 'area' and ('painted' in 修的(d)):
        return (None, '塗面積')
    return (d, '塗面積') if 平方 and 動們[0]['原形'] in _塗 else None
