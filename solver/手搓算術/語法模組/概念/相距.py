# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 概念.大小 import _是, _量們, 料

@lru_cache(None)
def _說法(字: str) -> str:
    表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
    return next((k for k in ('離', '互相', '名') if 字.lower() in 表[k]), '')

@lru_cache(None)
def _不動(原形: str) -> bool:
    from 詞網帳 import wn
    return 原形 == 'be' or any((x.lexname() == 'verb.stative' for x in wn.synsets(原形, 'v')[:2]))

def _兩頭(查, 動, 度):
    們 = 查.誰(動, '主')
    if len(們) != 1:
        return None
    主 = 們[0]
    if 主 in 查.卡 and _說法(查.字(主)) == '名':
        從, 到, 間 = (查.誰(主, '從'), 查.誰(主, '到'), [r['誰'] for r in 查.角.get(主, []) if r['角色'] == '內' and r['依據'].lower() == 'between'])
        if 間 and (not 從) and (not 到):
            return tuple(間) if len(間) == 2 else (間[0], '互相') if len(間) == 1 and 查.卡.get(間[0], {}).get('單複') == '多' else None
        if len(到) == 1 and (not 從) and (not 間):
            return (到[0], '空')
        return (從[0], 到[0]) if len(從) == len(到) == 1 and (not 間) else None
    從, 到 = (查.誰(動, '從'), 查.誰(動, '到'))
    if not 從 and any((r['誰'] == 度 and r['角色'] == '量' and (r['依據'] == 'from') for r in 查.角.get(動, []))):
        從 = [r['誰'] for r in 查.角.get(動, []) if r['角色'] == '處' and r['依據'] == 'from']
        return (主, 從[0]) if len(從) == 1 and 主 in 查.卡 else None
    if 度 in 查.誰(動, '樣') and (從 or 到) and (len(從) < 2) and (len(到) < 2) and (主 in 查.卡):
        if 查.是代(主):
            return (從[0], 到[0]) if 從 and 到 else (到[0], '空') if 到 and 查.字(主).lower() == 'it' else None
        return (主, 從[0]) if 從 and (not 到) else None
    說 = {_說法(查.字(r['依據'])) for r in 查.角.get(動, []) if r['誰'] == 度 and r['角色'] == '量' and (r['依據'] in 查.卡)} - {''}
    if len(說) != 1 or 主 not in 查.卡 or _是(('字', '動', '度量', '錢', '時間'), 主):
        return None
    if 說 == {'互相'}:
        return (主, '互相') if 查.卡[主].get('單複', '多') == '多' and (not 從) else None
    return (主, 從[0] if 從 else '空') if len(從) < 2 else None

def 讀(行們: list) -> list:
    查, 出 = (料(行們), [])
    if any((r['角色'] in ('比', '倍', '或') for r in 查.全部('角'))):
        return []
    from 基本.查 import 字的用處
    量們 = _量們(查) + [(n, n['跟'], 1) for n in 查.全部('數') if n['跟'] in 查.卡 and n['怎麼跟'] == '幾個' and ('街上量路的' in 字的用處(查.卡[n['跟']].get('原形', '')))]
    for n, 度, 冪 in 量們:
        if sum((x[1] == 度 for x in 量們)) > 1:
            continue
        動們 = [r['號'] for r in 查.全部('角') if r['誰'] == 度 and r['角色'] in ('量', '樣') and 查.是動(r['號'])]
        if 冪 != 1 or len(set(動們)) != 1 or 查.卡[動們[0]]['情形'] != '發生' or (not _不動(查.卡[動們[0]]['原形'])):
            continue
        if any((m['修'].lower() == 'total' for m in 查.修.get(度, []))) or any((r['角色'] == '每' for r in 查.角.get(度, []))):
            continue
        if not (兩 := _兩頭(查, 動們[0], 度)):
            continue
        後 = [x for x in 查.疑 if x in 查.卡 and (not 查.是動(x)) and (查.位(x) > int(n['位']))]
        if 後 or any((x in 查.疑 for x in 兩)):
            continue
        出.append(語.行('相距', *兩, n['值'], 查.卡[度].get('原形', 查.小寫(度)), f"{n['原字']}@{n['位']}", '相距'))
    return 出

def 不能直接加(題: str, 答) -> str:
    import re
    from fractions import Fraction as F
    import 基本
    import 題文正規
    表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
    字們 = set(re.findall('[a-z]+', 題.lower()))
    句們 = 題文正規.切句(題)
    if len(句們) < 3 or 字們 & {*表['方向說了']} or (not re.fullmatch('-?\\d+(?:/\\d+|\\.\\d+)?', str(答))):
        return ''
    問 = 基本.讀(句們[-1])
    if 'from' not in 句們[-1].lower().split() or not any((n['值'] == 'x' for n in 語.取欄(問, '數'))):
        return ''
    距, 走 = ([], [])
    for s in 句們[:-1]:
        行 = 基本.讀(s)
        if (有 := 語.取欄(讀(行), '相距')):
            距 += [d['值'] for d in 有]
        elif {*re.findall('[a-z]+', s.lower())} & {*表['走近']}:
            走 += [n['值'] for n, _, _ in _量們(料(行))]
    數 = [F(x) for x in (*距, *走) if re.fullmatch('\\d+(?:/\\d+|\\.\\d+)?', x)]
    if len(距) == 2 == len(數) and F(str(答)) in (sum(數), abs(數[0] - 數[1])):
        return f'兩段離多遠（{距[0]}、{距[1]}）在哪個方向，題目沒說'
    if len(距) == 1 == len(走) and len(數) == 2 and (F(str(答)) == sum(數)):
        return f'往那裡走 {走[0]} 是變近，不能跟 {距[0]} 加起來'
    return ''

def 走近了(描述: list, 問句: str):
    import re
    from fractions import Fraction as F
    import 基本
    近 = __import__('載入').表('概念/相距.json')['走近']
    哪裡 = lambda s, 介: (m := re.search(f"(?i)\\b(?:{介})\\s+(?:the |a |an |his |her |their )?([\\w' ]+?)\\s*[.?!]*$", re.sub('(?i) now\\b', '', s.strip()))) and m[1].lower()
    if len(描述) != 2 or not re.match('(?i)how (?:far|many \\w+) is (?:he|she|it|[A-Z]\\w+)(?: now)? from ', 問句.strip()):
        return None
    頭, 走 = (基本.讀(描述[0]), 基本.讀(描述[1]))
    距, 段 = (語.取欄(讀(頭), '相距'), _量們(料(走)))
    數 = lambda 行: [n['值'] for n in 語.取欄(行, '數')]
    if len(距) != 1 or len(段) != 1 or len(數(頭)) != 1 or (len(數(走)) != 1) or (not all((re.fullmatch('\\d+(?:\\.\\d+)?', x) for x in (距[0]['值'], 段[0][0]['值'])))):
        return None
    處 = 哪裡(問句, 'from')
    單 = 料(走)
    遠 = 哪裡(描述[1], 'away from')
    if not 處 or 處 != 哪裡(描述[0], 'from') or 處 != (遠 or 哪裡(描述[1], '|'.join(近))) or (單.卡[段[0][1]].get('原形') != 距[0]['單位']):
        return None
    全, 近了 = (F(距[0]['值']), F(段[0][0]['值']))
    if 遠:
        return (全 + 近了, [*讀(頭), *走], f'{全} + {近了}')
    return (全 - 近了, [*讀(頭), *走], f'{全} - {近了}') if 近了 <= 全 else None

def 就是那兩個(句: str) -> bool:
    import 接基本行
    行們 = 接基本行.基本行(句)
    兩個 = {d['跟'] for d in 語.取欄(行們, '數') if d['值'] == '2' and d['怎麼跟'] == '幾個'}
    隔 = {*json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))['隔著']}
    有隔 = any((隔 & {d.get('原字', '').lower(), d.get('修', '').lower()} for 種 in ('字', '動', '修') for d in 語.取欄(行們, 種)))
    return bool(兩個) and (有隔 or any((d['誰'] in 兩個 and d['依據'] == 'between' for d in 語.取欄(行們, '角'))))
