# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
from 常識 import 中文數
from 基本.中文.斷 import 表
from 基本.中文.本子 import 並著

def _一串串(本, 行不行) -> list:
    出, 串 = ([], [])
    for g in 本.組:
        接 = 串 and g.起 - 串[-1].迄 in (1, 2) and 並著(本, g) and (本.小句(g.起) == 本.小句(串[-1].起))
        if not 行不行(g) or not 接:
            出.append(串)
            串 = []
        if 行不行(g):
            串.append(g)
    return [x for x in [*出, 串] if len(x) > 1]

def _寫一串(本, 串):
    和 = [本.看(甲.迄 + 1) for 甲, 乙 in zip(串, 串[1:]) if 乙.起 == 甲.迄 + 2]
    本.寫('並列', '、'.join((g.號 for g in 串)), '東西', 和[-1].字 if 和 else '、', 和[-1].位 if 和 else 本.塊[串[-1].起].位 - 1, '一串')
    本.用(*和)

def 一串(本):
    光數 = lambda g: g.頭 is None and g.數 is not None and (not g.號) and (g.塊 == [g.數]) and (中文數.值(g.數.字) is not None)
    for g in 本.組:
        前們, k = ([], 本.組.index(g))
        if g.數 is None or not g.號 or g.左 != g.數.k or g.數.是('問'):
            continue
        下 = g
        while k and 光數(本.組[k - 1]) and 並著(本, 下) and (下.起 - 本.組[k - 1].迄 in (1, 2)) and (本.小句(本.組[k - 1].起) == 本.小句(g.起)):
            k -= 1
            下 = 本.組[k]
            前們.insert(0, 下)
        行們 = [r for r in 本.行 if 語.種類(r) in ('詞', '代', '修', '角', '數', '提到') and re.search(f'(?<=｜){g.號}(?=｜|$)', r)]
        數行 = [r for r in 行們 if 語.種類(r) == '數']
        if not 前們 or len(數行) != 1:
            continue
        for h in 前們:
            h.號 = 本.新號(re.sub('\\d+$', '', g.號))
            自己的 = {'數': {'值': 中文數.值(h.數.字), '原字': h.數.字, '位': h.數.位}, '提到': {'憑': h.數.字, '位': h.數.位}}
            for r in 行們:
                本.行.append(語.改(re.sub(f'(?<=｜){g.號}(?=｜|$)', h.號, r), **自己的.get(語.種類(r), {})))
            本.用(h.數)
        _寫一串(本, [*前們, g])
    名 = lambda g: g.號 and g.每 is None and (g.頭 is not None) and (g.頭 is not g.量)
    for 串 in _一串串(本, lambda g: 名(g) and (g.數 is None or g.數.是('問'))):
        if len({re.sub('\\d+$', '', g.號) for g in 串}) == 1 and all((g.數 is None for g in 串[1:])):
            _寫一串(本, 串)
            動們 = [r['號'] for r in 語.取欄(本.行, '角') if r['誰'] == 串[0].號 and r['角色'] == '受']
            if 串[0].數 is not None and len(動們) == 1 and (not any((r['號'] == 動們[0] and r['角色'] == '共' for r in 語.取欄(本.行, '角')))):
                和 = 本.看(串[-1].左 - 1)
                本.寫('角', 動們[0], '共', f'字{和.k + 1}', '語序', '一串')
    共的 = {r['號'] for r in 語.取欄(本.行, '角') if r['角色'] == '共'}
    受的 = {r['誰'] for r in 語.取欄(本.行, '角') if r['角色'] == '受' and r['號'] in 共的}
    for 串 in _一串串(本, 名):
        if 串[0].數 is not None and (not 串[0].數.是('問')) and all((g.數 is None for g in 串[1:])) and all((g.號 in 受的 for g in 串)) and (len({re.sub('\\d+$', '', g.號) for g in 串}) == 1):
            _寫一串(本, 串)

def _後面數的那個(本, 串, 角) -> str:
    尾 = max((g.迄 for g in 本.組 if g.號 in 串))
    return next((d.號 for d in sorted(本.動, key=lambda d: d.k) if d.k > 尾 and 本.小句(int(d.k + 0.5)) == 本.小句(尾) and any((r['號'] == d.號 and r['角色'] == '共' for r in 角))), '')

def 合起來幾個(本):
    詞 = {d['號']: d for d in 語.取欄(本.行, '詞')}
    量詞們 = {d['號'] for d in 語.取欄(本.行, '代') if d['線索'].startswith('量詞 ')}
    有數 = {d['跟']: d for d in 語.取欄(本.行, '數')}
    角 = 語.取欄(本.行, '角')
    for 串 in [d['號們'].split('、') for d in 語.取欄(本.行, '並列')]:
        們 = [r for r in 角 if r['誰'] in 串 and r['角色'] in ('主', '受')]
        沒角 = not any((h in (r['誰'], r['號']) for r in 角 for h in 串)) and _後面數的那個(本, 串, 角)
        if 沒角:
            們 = [{'號': 沒角, '誰': h, '角色': '受'} for h in 串]
        動 = {r['號'] for r in 們}
        if len(動) != 1 or len(們) != len(串) or len({r['角色'] for r in 們}) != 1 or (not any((r['號'] in 動 and r['角色'] == '共' for r in 角))) or (not all((h in 詞 for h in 串))):
            continue
        動, 色 = (動.pop(), 們[0]['角色'])
        別受 = [r['誰'] for r in 角 if r['號'] == 動 and r['角色'] == '受' and (r['誰'] not in 串)]
        尾 = max((g.迄 for g in 本.組 if g.號 in 串))
        別受 = 別受 or [g.號 for g in 本.組 if g.起 > 尾 and g.號 in 有數 and (g.號 in 量詞們 | {h for h, d in 詞.items() if d['原字'] in 表['只是數人的字'].split()}) and (本.小句(g.起) == 本.小句(尾)) and (not any((r['誰'] == g.號 for r in 角)))]
        人 = [詞[h]['型別'] == '人' for h in 串]
        if any(人) and (not all(人) or any((d['號'] in 串 and d['怎麼'] == '名字' for d in 語.取欄(本.行, '提到')))) or (not any(人) and (not all((詞[h]['型別'] in 表['會被數的東西'].split() for h in 串)))):
            continue
        if len(別受) == 1 and (not any((h in 有數 for h in 串))):
            代 = 別受[0]
            if 代 not in 有數 or not (代 in 量詞們 or (all(人) and 詞.get(代, {}).get('原字') in 表['只是數人的字'].split())):
                continue
        elif not 別受 and 色 == '受' and ([h in 有數 for h in 串] == [True] + [False] * (len(串) - 1)):
            代 = ''
        else:
            continue
        數 = 有數[代 or 串[0]]
        for g in 本.組:
            g.同 = getattr(g, '同', False) or (bool(代) and g.號 == 代)
        出 = []
        for x in 本.行:
            種, d = 語.拆(x) if 語.種類(x) in ('詞', '代', '角', '數', '提到', '修') else ('', {})
            if 種 in ('詞', '代', '數', '提到') and (d.get('跟') or d.get('號')) in ({代, 串[0]} if 種 == '數' else {代}) or (種 in ('角', '修') and 代 and (代 in (d.get('誰'), d['號']))):
                continue
            出.append(語.改(x, 角色='受', 依據='那裡有') if 種 == '角' and d['號'] == 動 and (d['誰'] in 串) else x)
        本.行[:] = 出
        if 色 == '主':
            本.寫('角', 動, '主', '空', '沒寫在哪', '一串')
        for h in 串 if 沒角 else ():
            本.寫('角', 動, '受', h, '那裡有', '一串')
        for h in 串:
            本.寫('數', 數['值'], 數['原字'], 數['位'], h, '合起來', '一串')
