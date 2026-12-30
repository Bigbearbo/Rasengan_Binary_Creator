# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語

def _一堆(d: dict) -> bool:
    from 基本.查 import 字的用處
    from .每一個裡面 import 是一堆
    return '成批的' in 字的用處(d['原形']) or (d['型別'] not in ('時間', '度量', '錢', '人') and 是一堆(d['原形']))

def _拿走的(句: str, 起: int, 堆: tuple) -> list:
    import 基本
    from 基本.查 import 動作類
    行 = 基本.讀((後 := (句[起:].strip()[0].upper() + 句[起:].strip()[1:])))
    動 = [d for d in 語.取欄(行, '動') if d['位']]
    角 = 語.取欄(行, '角')
    if 堆 is None or not 動 or 動[0]['情形'] != '發生' or (動作類(動[0]['原形']) not in ('拿到', '交出去', '用掉', '移動', '放')) or any((r['號'] == 動[0]['號'] and r['角色'] in ('從', '到', '處') for r in 角)):
        return [[(起, len(句))]]
    偏 = 句.index(後[1:], 起) - 1
    if any((r['號'] == 動[0]['號'] and r['角色'] == '主' and (r['誰'] == '空') for r in 角)):
        止 = 偏 + int(動[0]['位']) + len(動[0]['原字'])
        return [[(起, 止), ' from the ', 堆, (止, len(句))]]
    return [[(起, len(句) - 1), ' from the ', 堆, '.']] if len(動) == 1 else [[(起, len(句))]]

def 拆(句: str) -> list:
    import 基本
    import 拆兩句
    from 基本.查 import 字的用處
    if not 句.isascii() or not 句.endswith('.') or (' of ' not in 句 and (not 句.startswith('From '))):
        return []
    行 = 基本.讀(句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞') if d['位']}
    數 = {n['跟']: n for n in 語.取欄(行, '數') if n['位'] and n['值'] != 'x'}
    動 = sorted((int(d['位']) for d in 語.取欄(行, '動') if d['位']))
    裝 = {r['號']: r['誰'] for r in 語.取欄(行, '角') if r['角色'] == '內' and r['依據'] == 'of' and (r['號'] in 詞) and (r['誰'] in 詞)}
    if not 動:
        return []
    for 號, 裡 in 裝.items():
        堆, 幾 = (詞[號], 數.get(號))
        if not _一堆(堆) or 裡 not in 數 or (not re.match('\\d', 數[裡]['原字'])) or (幾 is None):
            continue
        起, 迄 = (int(幾['位']), int(堆['位']) + len(堆['原字']))
        只一個 = '一個' in 字的用處(幾['原字'].lower())
        if not 只一個 and (not 幾['原字'].isdigit()):
            continue
        前 = 句[:起].lower().split()
        if 前 in (['from'], ['of'], ['out', 'of']):
            逗 = 句.rfind(',', 0, 動[0])
            if 逗 < 迄 or not 句[逗 + 1:].strip():
                return []
            頭 = [(起, 迄), ' has ', (int(數[裡]['位']), 逗)] if 只一個 else ['There are ', (起, 逗)]
            return 拆兩句.寫(句, [*頭, '.'], *_拿走的(句, 逗 + 1, (int(堆['位']), 迄) if 只一個 else None))
        if 只一個 and 前[-1:] == ['from'] and (動[0] < 起) and (not any((p > 起 for p in 動))) and any((int(n['位']) < 起 for n in 數.values())):
            return 拆兩句.寫(句, [(起, 迄), ' has ', (int(數[裡]['位']), len(句))], [(0, 起), 'the ', (int(堆['位']), 迄), '.'])
        if 只一個 and '成批的' in 字的用處(堆['原形']) and (動[0] < 起) and (sum(('成批的' in 字的用處(詞[k]['原形']) for k in 裝)) == 1) and (前[0] != 'there') and (前[-1] in {d['原字'] for d in 語.取欄(行, '動')} | {'with'}):
            return 拆兩句.寫(句, [(0, 起), (int(數[裡]['位']), len(句))])
        if 只一個 and len(裝) > 1 and (句[:起].lower() in ('there is ', 'there was ')):
            return 拆兩句.寫(句, [(起, 迄), ' has ', (int(數[裡]['位']), len(句))])
    return []

def 被拿走(句: str) -> list:
    import 基本
    import 拆兩句
    import 文法部件
    from 大類小類 import 是一種
    if not 句.isascii() or not 句.endswith('.'):
        return []
    行 = 基本.讀(句)
    動 = [d for d in 語.取欄(行, '動') if d['位']]
    角 = [r for r in 語.取欄(行, '角') if 動 and r['號'] == 動[0]['號']]
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    物 = [詞[r['誰']] for r in 角 if r['角色'] == '受' and r['誰'] in 詞]
    if len(動) != 1 or 動[0]['情形'] != '發生' or 動[0]['原形'] != 'take' or (文法部件.動向('take') != '看情況') or (not any((r['角色'] == '主' and r['誰'] == '空' for r in 角))) or any((r['角色'] in ('從', '到', '處', '久') for r in 角)):
        return []
    if len(物) != 1 or 物[0]['型別'] in ('時間', '度量', '地方') or 是一種(物[0]['原形'], 'representation') or (not any((是一種(物[0]['原形'], x) for x in ('object', 'artifact', 'food'))) and (not any((d['號'] == 物[0]['號'] and d['怎麼'] == '前面的' for d in 語.取欄(行, '提到'))))):
        return []
    止 = int(動[0]['位']) + len('taken')
    後 = 句[止:].removeprefix(' away')
    return [] if 後.startswith(' out') else 拆兩句.寫(句, [(0, 止), ' out', (len(句) - len(後), len(句))])

def 裝在誰那裡(物: str, 看) -> str:
    if 物 not in 看.提過 or 看.提過[物].類 == '錢':
        return ''
    事 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if 'x' not in map(str, g)]
    底 = {g[4] for g in 事 if g[0] == '率' and g[5] == 物 and (g[4] in 看.提過) and (看.提過[g[4]].類 not in ('時間', '錢'))}
    主 = {g[3] for g in 事 if g[0] == '量' and g[4] in 底} | {g[4] for g in 事 if g[0] == '移轉' and g[5] in 底}
    主 -= {'外'}
    return 主.pop() if len(底) == 1 and len(主) == 1 and (next(iter(主)) in 看.提過) else ''

def 問那一堆(事們: list, 要, 看):
    if 要[0] != '量' or 要[3] not in 看.提過:
        return 要
    字, 格們 = (看.叫(要[3]).lower().split()[-1], {x for g in 事們 for x in 看.帳格(g)})
    if any((要[3] == p for p, _ in 格們)) or not any((re.search(f'\\b(?:an?|his|her|their|its) (?:[a-z]+ )?{re.escape(字)} of \\d', d['原句']) for d in 語.取欄(看.帳.行們, '拆'))):
        return 要
    有 = {p for p, o in 格們 if o == 要[4]} - {'外'} or {裝在誰那裡(要[4], 看)} - {''}
    return [*要[:3], 有.pop(), *要[4:]] if len(有) == 1 else 要
