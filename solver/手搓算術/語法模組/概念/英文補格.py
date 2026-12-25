# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語
_不算 = ('時間', '地方')
_動得到 = ('有', '移動', '放', '拿到', '交出去', '用掉', '用錢換出去', '用錢換進來', '做出')

def _有數的(行們: list, 到=None) -> dict:
    數的 = {n['跟'] for n in 語.取欄(行們, '數') if n['值'].isdigit() and n['怎麼跟'] == '幾個' and (n['原字'].lower() not in ('a', 'an'))}
    return {d['原形']: d for d in 語.取欄(行們, '詞') if d['號'] in 數的 and d['型別'] not in _不算 and (到 is None or int(d['位']) < 到)}

def _換號(x: str, 舊: str, 新: str) -> str:
    if 語.種類(x) in ('字', '沒讀'):
        return x
    種, 欄 = 語.拆(x)
    return 語.行(種, *(新 if v == 舊 else v for v in 欄.values()))

def _只剩數字(行們: list, 前面: dict, 做過: set) -> list:
    from 讀者寫行 import 字表
    花錢 = {d['號'] for d in 語.取欄(行們, '動') if d['原形'] in 字表()['後面平常是錢的動作']}
    那裡有 = {d['號'] for d in 語.取欄(行們, '當') if d['依據'] == '那裡有'}
    同做 = {d['號'] for d in 語.取欄(行們, '動') if d['原形'] in 做過}
    類, 多的 = ({d['號']: d['類'] for d in 語.取欄(行們, '類')}, {m['號'] for m in 語.取欄(行們, '修') if m['修'].lower() in ('more', 'fewer', 'less')})
    for i, n in enumerate(語.取欄(行們, '數')):
        角們 = [r for r in 語.取欄(行們, '角') if r['誰'] == n['跟']]
        if n['怎麼跟'] != '省略' or not n['值'].isdigit() or (not 角們) or any((r['角色'] not in ('主', '受') or r['號'] in 花錢 or (類.get(r['號']) not in _動得到 and r['號'] not in 那裡有 | 同做) or (類.get(r['號']) == '有' and (r['角色'] == '主' or n['跟'] in 多的)) for r in 角們)):
            continue
        中 = {**前面, **_有數的(行們, int(n['位']))}
        if len(中) != 1 or next(iter(中.values()))['型別'] in ('錢', '度量'):
            continue
        那, 新 = (next(iter(中.values())), f'補{i + 1}')
        行們 = [_換號(x, n['跟'], 新) if 語.種類(x) != '數' or 語.拆(x)[1]['位'] != n['位'] else 語.行('數', *{**n, '跟': 新, '怎麼跟': '幾個'}.values()) for x in 行們]
        行們 += [語.行('詞', *{**那, '號': 新, '單複': '單' if n['值'] == '1' else '多', '位': n['位'], '寫的': '補格'}.values()), 語.行('提到', 新, '新的', n['原字'], n['位'], '省略補回')]
    return 行們

def _掛上去(行們: list) -> list:
    from 常識.集合 import 說樣子
    沒讀 = {d['號'] for d in 語.取欄(行們, '沒讀')}
    字們 = [d for d in 語.取欄(行們, '字') if d['號'] in 沒讀 and 說樣子(d['原字'].lower())]
    for i, d in enumerate(字們):
        數 = next((n for n in 語.取欄(行們, '數') if n['怎麼跟'] == '省略' and (not n['跟']) and n['值'].isdigit() and (int(n['位']) + len(n['原字']) + 1 == int(d['位']))), None)
        有樣 = {m['號'] for m in 語.取欄(行們, '修') if 說樣子(m['修'].lower())}
        頭 = [w for w in _有數的(行們, int(數['位'])).values() if w['號'] in 有樣] if 數 else []
        if len(頭) != 1:
            continue
        新 = f'補樣{i + 1}'
        行們 = [語.行('數', *{**數, '跟': 新, '怎麼跟': '幾個'}.values()) if 語.種類(x) == '數' and 語.拆(x)[1]['位'] == 數['位'] else x for x in 行們 if not (語.種類(x) == '沒讀' and d['號'] in 語.拆(x)[1].values()) and (not (語.種類(x) == '疑' and 語.拆(x)[1]['號'] in ('', d['號']) and any((w in 語.拆(x)[1]['為什麼'] for w in ('沒讀到', f"{數['原字']} 沒有跟到")))))]
        行們 += [語.行('詞', *{**頭[0], '號': 新, '單複': '單' if 數['值'] == '1' else '多', '位': d['位'], '寫的': '補格'}.values()), 語.行('修', 新, d['原字'].lower(), d['位'], '補格'), 語.行('提到', 新, '新的', 數['原字'], 數['位'], '省略補回'), *(語.行('角', *{**r, '誰': 新}.values()) for r in 語.取欄(行們, '角') if r['誰'] == 頭[0]['號'])]
    return 行們

def _只剩樣子(行們: list) -> list:
    from 常識.集合 import 說樣子
    詞們, 數的 = ({d['號']: d for d in 語.取欄(行們, '詞')}, {n['跟']: n for n in 語.取欄(行們, '數') if n['怎麼跟'] == '幾個' and n['值'].isdigit()})
    有樣 = {m['號'] for m in 語.取欄(行們, '修') if 說樣子(m['修'].lower())}
    for 並 in 語.取欄(行們, '並列'):
        們 = [h for h in 並['號們'].split('、') if h in 詞們]
        頭 = next((h for h in 們 if h in 有樣 and h in 數的), None)
        for h in 們[1:]:
            d = 詞們[h]
            if 頭 is None or h not in 數的 or h in 有樣 or (d['單複'] != '單') or (數的[h]['值'] == '1') or (not 說樣子(d['原字'].lower())):
                continue
            行們 = [語.行('詞', *{**詞們[頭], '號': h, '位': d['位'], '寫的': '補格'}.values()) if 語.種類(x) == '詞' and 語.拆(x)[1]['號'] == h else x for x in 行們] + [語.行('修', h, d['原字'].lower(), d['位'], '補格')]
    return 行們

def 就是那幾個(行們: list) -> list:
    from 讀者寫行 import 字表
    詞們, 數們 = ({d['號']: d for d in 語.取欄(行們, '詞')}, 語.取欄(行們, '數'))
    for g, d in 詞們.items():
        裡 = [r['誰'] for r in 語.取欄(行們, '角') if r['號'] == g and r['角色'] == '內']
        if d['原形'].lower() not in 字表()['只是說有幾個的字'] or [n['原字'].lower() for n in 數們 if n['跟'] == g] not in (['a'], ['an']) or len(裡) != 1 or (not any((n['跟'] == 裡[0] and n['值'].isdigit() and (n['怎麼跟'] == '幾個') for n in 數們))):
            continue
        出 = []
        for x in 行們:
            種, 欄 = 語.拆(x)
            if 種 in ('詞', '修', '候', '提到', '用處') and 欄.get('號') == g or (種 == '數' and 欄['跟'] == g) or (種 == '角' and 欄['號'] == g):
                continue
            出.append(語.行(種, *('、'.join((裡[0] if w == g else w for w in str(v).split('、'))) for v in 欄.values())))
        行們 = 出
    return 行們

def 補(基本們: list) -> list:
    前面, 做過, 出 = ({}, set(), [])
    for 行們 in 基本們:
        行們 = _只剩樣子(_掛上去(_只剩數字(就是那幾個(list(行們)), 前面, 做過)))
        前面 |= _有數的(行們)
        做過 |= {d['原形'] for d in 語.取欄(行們, '動')}
        出.append(行們)
    return 出
