# -*- coding: utf-8 -*-
from __future__ import annotations
import 尺寸句 as 法
import 螺旋語 as 語
from 基本.查 import 用處的字
from .圍一圈 import 是長度
_做成 = {'make', 'form', 'create', 'outline'}
_彎 = {'bend', 'bent', 'shape', 'shaped', 'twist', 'twisted', 'turn', 'turned', 'form', 'formed', 'make', 'made', 'curve', 'curved'}

def 看(行們: list) -> tuple | None:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    代 = {d['號']: d for d in 語.取欄(行們, '代')}
    角, 動們, 數們, 字們 = (語.取欄(行們, k) for k in ('角', '動', '數', '字'))
    if any((v['情形'] == '沒做' for v in 動們)) or any((n['值'] == 'x' for n in 數們)):
        return None
    平 = lambda x: x in 詞 and (詞[x]['原形'] == 'rectangle' or 詞[x]['原形'] in 法.說尺寸的字('多邊') or 法.圖形是哪種(詞[x]['原形']) not in ('', '正方體')) and (詞[x]['原形'] not in 法.說尺寸的字('體'))
    原 = {v['號']: v['原形'] for v in 動們}
    形們 = [r['誰'] for r in 角 if r['角色'] == '受' and 原.get(r['號']) in _做成 and 平(r['誰'])]
    形們 += [r['誰'] for r in 角 if r['角色'] == '到' and r['依據'] == 'into' and (原.get(r['號']) in _彎) and 平(r['誰'])]
    形們 += [d['誰'] for d in 語.取欄(行們, '附') if d['介'] == 'into' and d['號'] in {w['號'] for w in 字們 if w['原字'].lower() in _彎} and 平(d['誰'])]
    if len({*形們}) != 1:
        return None
    幾個 = next((n for n in 數們 if n['跟'] == 形們[0] and n['值'].isdigit() and (n['值'] != '1')), ('盡量' if {'many', 'possible'} <= {w['原字'].lower() for w in 字們} else '每') if 詞[形們[0]]['單複'] == '多' else None)
    數們 = [n for n in 數們 if n is not 幾個]
    條 = [d for 號, d in 詞.items() if 法.是圍物(d['原形']) and 號 != 形們[0]]
    它 = [d for d in 代.values() if d['原字'].lower() == 'it']
    料 = 條 or 它
    if not 料 and any((r['角色'] == '主' and r['誰'] in 代 and (代[r['誰']]['原字'].lower() in 用處的字('做事的代名詞')) for r in 角)) and (not any((n['值'][:1].isdigit() and n['跟'] != 形們[0] for n in 數們))):
        return (None, 詞[形們[0]], None, 幾個)
    if len(料) != 1:
        return None
    長 = None
    for n in (n for n in 數們 if n['值'][:1].isdigit() and n['值'] != '1'):
        單 = [{'位': m['位'], '原字': m['修']} for m in 語.取欄(行們, '修') if m['號'] == 料[0]['號'] == n['跟'] and n['怎麼跟'] == '修' and 是長度(m['修'])]
        單 = 單 or [詞[r['誰']] for r in 角 if r['角色'] == '量' and r['誰'] == n['跟'] and (n['跟'] in 詞) and 是長度(詞[n['跟']]['原形']) and {'long'} & {w['原字'].lower() for w in 字們} and any((q['號'] == r['號'] and q['角色'] == '主' and (q['誰'] == 料[0]['號']) for q in 角))]
        if len(單) != 1 or 長:
            return None
        長 = (n, 單[0])
    return (料[0], 詞[形們[0]], 長, 幾個)
