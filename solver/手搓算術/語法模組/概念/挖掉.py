# -*- coding: utf-8 -*-
from __future__ import annotations
import 尺寸句 as 法
import 螺旋語 as 語
from .圍一圈 import 是長度
_挖 = {'cut', 'remove', 'punch', 'carve', 'dig'}
_裡 = {'middle', 'center', 'centre', 'inside', 'interior', 'corner', 'side'}

def 邊長(號, 詞, 角, 修, 數們) -> tuple | None:
    量 = {r['號'] for r in 角 if r['誰'] == 號 and r['角色'] == '主' and r['號'].startswith('動')}
    有邊 = any((d['原形'] in ('side', 'edge') for d in 詞.values()))
    走, 看過 = ([號, *(r['誰'] for r in 角 if r['號'] in 量 and r['角色'] in ('受', '樣', '量') and (r['誰'] in 詞) and (詞[r['誰']]['型別'] == '度量' and 有邊 or 詞[r['誰']]['原形'] in ('side', 'edge')))], set())
    while 走:
        x = 走.pop()
        if x in 看過:
            continue
        看過.add(x)
        if x in 詞 and 詞[x]['型別'] == '度量' and 是長度(詞[x]['原形']) and (n := next((n for n in 數們 if n['跟'] == x and n['值'][:1].isdigit() and (n['原字'].lower() not in ('a', 'an'))), None)):
            return (n, 詞[x])
        if x in 詞 and 詞[x]['原形'] in ('side', 'edge') and (前 := next(((n, {'原字': m['修'], '位': m['位'], '原形': m['修']}) for n in 數們 if n['跟'] == x and n['怎麼跟'] == '修' for m in 修 if m['號'] == x and 是長度(m['修'].lower())), None)):
            return 前
        走 += [r['誰'] for r in 角 if r['號'] == x and r['角色'] in ('帶', '內') and (r['誰'] in 詞) and (詞[r['誰']]['原形'] in ('side', 'edge') or 詞[r['誰']]['型別'] == '度量' or 詞[r['誰']]['原形'] == 'length')]
    if (前 := [(n, {'原字': m['修'], '位': m['位'], '原形': m['修']}) for n in 數們 if n['跟'] == 號 and n['怎麼跟'] == '修' for m in 修 if m['號'] == 號 and 是長度(m['修'].lower())]):
        return 前[0] if len(前) == 1 else None
    if any((m['號'] == 號 and m['修'].lower() == 'sided' for m in 修)):
        們 = [(n, 詞[n['跟']]) for n in 數們 if n['跟'] in 詞 and 詞[n['跟']]['型別'] == '度量' and (0 < int(詞[號]['位']) - int(詞[n['跟']]['位']) - len(詞[n['跟']]['原字']) <= len('-sided '))]
        return 們[0] if len(們) == 1 else None
    return None

def 看(行們: list) -> tuple | None:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    角, 修, 數們, 動們 = (語.取欄(行們, k) for k in ('角', '修', '數', '動'))
    挖的 = [v for v in 動們 if v['原形'] in _挖]
    if len(挖的) != 1 or 挖的[0]['情形'] in ('沒做', '不能') or any((v['原形'] != 'measure' for v in 動們 if v is not 挖的[0])):
        return None
    是塊 = lambda x: x in 詞 and 法.說尺寸的字('說是什麼形').get(詞[x]['原形']) in ('正方', '長方')
    誰 = lambda *色: [r['誰'] for r in 角 if r['號'] == 挖的[0]['號'] and r['角色'] in 色]
    小 = [x for x in 誰('受') if 是塊(x) and 詞[x]['單複'] == '單']
    從 = 誰('從')
    if len(小) != 1 or len(從) > 1:
        return None
    整 = 從[0] if 從 else ''
    if 整 in 詞 and 詞[整]['原形'] in _裡:
        整 = next((r['誰'] for r in 角 if r['號'] == 整 and r['角色'] in ('內', '屬')), '')
    if 整 in 詞 and 詞[整]['型別'] == '度量':
        return None
    小邊, 整邊 = (邊長(小[0], 詞, 角, 修, 數們), 邊長(整, 詞, 角, 修, 數們) if 整 in 詞 else None)
    算到 = {n['位'] for x in (小邊, 整邊) if x for n in x[:1]}
    if any((n['值'][:1].isdigit() and n['原字'].lower() not in ('a', 'an', 'one') and (n['位'] not in 算到) for n in 數們)):
        return None
    return (詞[小[0]], 小邊, 詞.get(整), 整邊)
