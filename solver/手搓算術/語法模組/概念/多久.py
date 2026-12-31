# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
import 圖形
import 單位換算
import 螺旋語 as 語
from 概念.大小 import _是, 何時, 料, 名稱, 用處們

@lru_cache(None)
def _表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _是時間(查, 度) -> bool:
    u = 圖形._單位(查.小寫(度)) if 度 in 查.卡 else None
    return bool(u) and '時間' in u.dim

def _數值(n):
    return Fraction(n['值']) if n['值'].replace('/', '').isdigit() else None

def _修著的(查, 號) -> str:
    們 = [m['號'] for m in 查.全部('修') if m['位'] == 查.卡[號]['位'] and (not 查.是動(m['號']))]
    return 們[0] if len(們) == 1 else ''

def _誰(查, n, 度):
    件 = [r for r in 查.全部('角') if r['誰'] == 度 and 查.是動(r['號'])]
    尾 = next((k for k in 查.序 if 查.位(k) > 查.位(度)), None)
    if 尾 and 查.位(尾) - 查.迄(度) == 1 and (查.小寫(尾) in _表()['樣']) and (誰 := _修著的(查, 尾)):
        return (誰, _表()['樣'][查.小寫(尾)], 件[0]['號'] if 件 else '')
    if len(件) != 1 or 度 in 查.疑:
        return None
    動, 角 = (件[0]['號'], 件[0])
    主 = 查.誰(動, '主')
    if len(主) != 1 or 主[0] not in 查.卡 or any((r['角色'] in ('比', '倍', '或') for r in 查.角.get(動, []))):
        return None
    主, 原形 = (主[0], 查.卡[動]['原形'])
    if 原形 in _表()['動'] and 角['角色'] in ('受', '量', '久'):
        return (主, _表()['動'][原形], 動)
    if 查.類.get(動) != '是' and (not (原形 in _表()['變成'] and 角['角色'] == '量')):
        return None
    if 角['角色'] == '量':
        種 = _表()['樣'].get(查.小寫(角['依據']) if 角['依據'] in 查.卡 else '', '')
        return (主, 種, 動) if 種 else None
    if 角['角色'] != '樣':
        return None
    if (種 := _表()['名'].get(查.小寫(主))):
        們 = 查.誰(主, '屬') + 查.誰(主, '內')
        return (們[0], 種, 動) if len(們) == 1 and (not 查.修.get(主)) else None
    內 = [_表()['名'].get(查.小寫(x)) for x in 查.誰(度, '內')]
    if 內:
        return (主, 內[0], 動) if 內[0] else None
    if 查.卡[度]['單複'] == '單' and _數值(n) > 1 or any((r['角色'] == '每' for r in 查.角.get(度, []) + 查.角.get(動, []))):
        return None
    return None if 查.是人(主) or 查.是代(主) else (主, '多久', 動)

def _指得清(查, 誰, 動) -> bool:
    if not any((r['依據'] == '前面那個名詞' and r['角色'] == '主' for r in 查.角.get(動, []))):
        return True
    return not any((查.位(誰) < 查.位(k) < 查.位(動) and (查.是人(k) or _是(('動物', '東西', '地方'), k)) for k in 查.卡 if 查.位(k) >= 0))

def _本人(查, 誰) -> str:
    們 = {m for r in 查.全部('角') if r['誰'] == 誰 and r['角色'] == '樣' and 查.是動(r['號']) for m in 查.誰(r['號'], '主')}
    return 們.pop() if len(們) == 1 else 誰

def 變成幾歲(原形: str) -> bool:
    return 原形 in _表()['變成']

def _光說幾(查) -> list:
    出 = []
    for n in 查.照位:
        for r in [r for r in 查.全部('角') if r['誰'] == n['跟'] and r['角色'] == '樣' and 查.是動(r['號'])] if n['怎麼跟'] == '省略' else []:
            主 = 查.誰(r['號'], '主')
            if len(主) != 1 or any((x['角色'] in ('比', '倍', '或') or (x['角色'] == '量' and (not {'往前', '往後'} & {*用處們(x['依據'])})) for x in 查.角.get(r['號'], []))) or 查.卡[n['跟']]['位'] != n['位']:
                continue
            誰, 名 = (主[0], _表()['名'].get(查.小寫(主[0]) if 主[0] in 查.卡 else ''))
            if 名 == '年紀':
                們 = 查.誰(誰, '屬') + 查.誰(誰, '內')
                誰 = 們[0] if len(們) == 1 and (not 查.修.get(主[0])) else ''
            if 名 == '年紀' and 誰 or (誰 and 查.是人(誰) and ('多' not in 查.卡[誰].get('單複', 查.卡[誰].get('線索', ''))) and (查.是代(誰) or 查.字(誰)[0].isupper() or len(查.誰(誰, '屬')) == 1) and (not 查.修.get(誰))):
                出.append((n, 誰, '年紀', r['號']))
        出 += [(n, 主[0], '年紀', r['號']) for r in 查.全部('角') if n['怎麼跟'] == '省略' and r['誰'] == n['跟'] and (r['角色'] == '受') and 查.是動(r['號']) and (查.卡[r['號']]['原形'] in _表()['變成']) for 主 in [查.誰(r['號'], '主')] if len(主) == 1 and 查.是人(主[0])]
    return 出

def _出生(查) -> list:
    return [語.行('大小', 誰, 名稱(查, 誰), '出生', '', 'year', 1, k, 何時(查, k), f'{查.字(誰)}@{查.位(誰)}、{查.字(k)}@{查.位(k)}', '多久') for k in 查.卡 if 查.是動(k) and 查.字(k).lower() in _表()['出生'] for 誰 in 查.誰(k, '受') if 查.是人(誰)]

def _連著的(查) -> list:
    出 = []
    for n in 查.照位:
        修們 = [m for m in 查.修.get(n['跟'], []) if m['位'] and int(m['位']) > int(n['位'])]
        if n['怎麼跟'] != '修' or _數值(n) is None or (not 修們) or (int(修們[0]['位']) != int(n['位']) + len(n['原字']) + 1):
            continue
        u = 圖形._單位(修們[0]['修'].lower())
        if u and '時間' in u.dim:
            種 = next((_表()['樣'][m['修'].lower()] for m in 修們[1:] if m['修'].lower() in _表()['樣']), _表()['樣'].get(查.卡[n['跟']].get('原形', '').lower(), '' if 查.是人(n['跟']) or 查.型別(n['跟']) == '容器' else '多久'))
            動 = [r['號'] for r in 查.全部('角') if r['誰'] == n['跟'] and 查.是動(r['號'])]
            出 += [(n, n['跟'], 種, _數值(n), u.english[0], 動[0] if len(動) == 1 else '')] if 種 else []
    return 出

def 讀(行們: list) -> list:
    查 = 料(行們)
    件 = {}
    for n in 查.照位:
        度 = n['跟']
        if n['怎麼跟'] != '幾個' or _數值(n) is None or (not _是時間(查, 度)) or (len([m for m in 查.數[度] if _數值(m) is not None]) != 1) or (not (得 := _誰(查, n, 度))):
            continue
        件.setdefault(得, []).append((n, 查.卡[度]['原形']))
    出 = []
    for (誰, 種, 動), 們 in 件.items():
        單位 = 們[-1][1]
        倍們 = [Fraction(1) if u == 單位 else 單位換算.倍(u, 單位) for _, u in 們]
        if None in 倍們 or len({u for _, u in 們}) < len(們):
            continue
        出.append((們[0][0], 誰, 種, sum((_數值(n) * Fraction(b) for (n, _), b in zip(們, 倍們))), 單位, 動))
    出 += _連著的(查)
    出 += [(n, 誰, 種, _數值(n), _表()['年紀沒寫單位'], 動) for n, 誰, 種, 動 in _光說幾(查) if 1 < (_數值(n) or 0) <= 120 and _數值(n).denominator == 1]
    出 = [(n, _本人(查, 誰), 種, 值, 單位, 動) for n, 誰, 種, 值, 單位, 動 in 出 if _指得清(查, 誰, 動)]
    return _出生(查) + [語.行('大小', 誰, 名稱(查, 誰), 種, 值, 單位, 1, 動, 何時(查, 動), f"{查.字(誰)}@{查.位(誰)}、{n['原字']}@{n['位']}", '多久') for n, 誰, 種, 值, 單位, 動 in 出 if 誰 in 查.卡 and 誰 not in 查.疑 and (not any((查.卡[x].get('原形', '').lower() in _表()['名'] for x in 查.誰(誰, '內')))) and (not _是(('字', '動', '度量', '錢'), 誰)) and (何時(查, 動) != '不知道')]

def 說成持續(題: str) -> str:
    import re
    if not re.search('\\b(?:minutes?|hours?|seconds?)\\b', 題):
        return 題
    名 = '|'.join((k for k, 種 in _表()['名'].items() if 種 == '多久'))
    久 = '(?=(?:about |exactly )?(?:\\d[\\d./]*|an?|half an?|[a-z]+(?:-[a-z]+)?)(?: and a half)? (?:minutes?|hours?|seconds?)\\b)'
    新 = re.sub(f'\\b(has|have|had) an? (?:total )?(?:{名}) of {久}', lambda m: {'has': 'lasts', 'have': 'last', 'had': 'lasted'}[m[1]] + ' ', 題)
    新 = re.sub(f'(?<=\\band )its (?:total )?(?:{名}) (?:is|was) {久}', 'lasts ', 新)
    新 = re.sub(f'\\b(?P<代>[Ii]ts) (?:total )?(?:{名}) (?:is|was) {久}', lambda m: ('It' if m['代'][0] == 'I' else 'it') + ' lasts ', 新)
    新 = re.sub(f"\\b(?P<誰>[Tt]he [a-z]+)'s (?:total )?(?:{名}) (?:is|was) {久}|\\b[Tt]he (?:total )?(?:{名}) of (?P<它>the [a-z]+) (?:is|was) {久}", lambda m: f"{m['誰'] or 'T' + m['它'][1:]} lasts ", 新)
    return 新
