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

def 照題(題: str) -> str:
    import 題文正規
    if not re.search('(?:^|[.!?] )(?:From|With) ', 題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    新 = [y for 句 in 身 for y in [str(x) for x, *_ in 誰有的(句)] or [句]]
    return ' '.join([*新, 問]) if 新 != 身 else 題

def 誰有的(句: str) -> list:
    import 基本
    import 拆兩句
    import 文法部件
    from 基本.查 import 動作類, 字的用處, 用處的字
    if not 句.isascii() or not 句.endswith('.') or 句.split(' ', 1)[0] not in ('From', 'With') or (',' not in 句):
        return []
    行 = 基本.讀(句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞') if d['位'].isdigit()}
    動 = sorted((d for d in 語.取欄(行, '動') if d['位'].isdigit()), key=lambda d: int(d['位']))
    逗 = 句.rfind(',', 0, int(動[0]['位'])) if 動 else -1
    幾們 = [n for n in 語.取欄(行, '數') if n['位'].isdigit() and int(n['位']) < 逗 and (n['跟'] in 詞) and (n['怎麼跟'] != '其中') and ('一個' not in 字的用處(n['原字'].lower()))]
    if 逗 < 0 or len(幾們) != 1 or (not 幾們[0]['值'].isdigit()):
        return []
    幾, 物 = (int(幾們[0]['位']), 詞[幾們[0]['跟']])
    前, 後 = (句[:幾].lower().split()[1:], 句[int(物['位']) + len(物['原字']):逗])
    說有 = (m := re.search(f"(?: (?:{'|'.join(map(re.escape, 用處的字('手邊有的')))}))+$", 後))
    止 = 逗 - len(m[0]) if m else 逗
    批 = 字的用處(前[-2]) if len(前) > 2 and 前[-1] == 'of' else set()
    全 = '全部' in 批
    成批 = 全 or '成批的' in 批
    長 = 物['型別'] == '度量' and len(前) > 2 and (前[-1] == 'of') and ('一個' in 字的用處(前[0])) and __import__('單位換算').單位(物['原形']).dim.startswith('長度')
    if 前 and (not 成批) and (not 長) or (後[:len(後) - (len(m[0]) if m else 0)].strip() and (not 後.startswith(' of '))) or (句.startswith('With') and (not 說有)):
        return []
    if 物['型別'] == '時間' or (物['型別'] == '度量' and (not 長) and (not 說有) and (not 後.startswith(' of '))):
        return []
    主 = next((詞[r['誰']] for r in 語.取欄(行, '角') if r['號'] == 動[0]['號'] and r['角色'] == '主' and (r['誰'] in 詞)), None)
    起 = 逗 + 1 + len(句[逗 + 1:]) - len(句[逗 + 1:].lstrip())
    if any((n['位'] == str(起) and n['原字'].isdigit() for n in 語.取欄(行, '數'))) and (全 or not 成批) and (not 長):
        return 拆兩句.寫(句, ['There are ', (幾, 止)], [(起, len(句))])
    if 主 is None or 動作類(動[0]['原形']) not in ('用掉', '用錢換出去', '交出去', '做出', '做', '放') or 文法部件.主型(主['原形']) not in ('人', '一群人', '地方'):
        return []
    主迄 = int(主['位']) + len(主['原字'])
    冠 = next((n for n in 語.取欄(行, '數') if n['位'] == str(起) and '一個' in 字的用處(n['原字'].lower())), None)
    if int(主['位']) < 起 or 句[主迄:int(動[0]['位'])].strip():
        return []
    有 = ' had ' if '過去' in 動[0].values() else ' has ' if 主['單複'] == '單' else ' have '
    return 拆兩句.寫(句, [(起, 主迄), 有, (len('From ') if 長 else 幾, 止)], ['the ', (起 + len(冠['原字']) + 1, len(句))] if 冠 else [(起, len(句))])

def 每個用幾個(句: str) -> list:
    import 基本
    import 拆兩句
    from 基本.查 import 動作類, 字的用處
    if not 句.isascii() or not 句.endswith('.'):
        return []
    行 = 基本.讀(句)
    動 = sorted((d for d in 語.取欄(行, '動') if d['位'].isdigit()), key=lambda d: int(d['位']))
    詞 = {d['號']: d for d in 語.取欄(行, '詞') if d['位'].isdigit()}
    數 = [n for n in 語.取欄(行, '數') if n['位'].isdigit() and n['值'].isdigit() and (n['跟'] in 詞)]
    類 = 動作類(動[0]['原形']) if 動 else ''
    if 類 not in ('做出', '做', '放') or len(動) > 2 or len(數) != 1:
        return []
    幾, 料 = (int(數[0]['位']), 詞[數[0]['跟']])
    做 = next((詞[r['誰']] for r in 語.取欄(行, '角') if r['號'] == 動[0]['號'] and r['角色'] == '受' and (r['誰'] in 詞)), None)
    if 做 is None or (類 != '做出' and 做['型別'] != '容器') or 做['單複'] != '多' or (not int(動[0]['位']) < int(做['位']) < 幾 < int(料['位'])):
        return []
    止 = int(做['位']) + len(做['原字'])
    接 = 句[止:幾].split()
    if not (接 == ['of'] and len(動) == 1 or (len(動) == 2 and int(動[1]['位']) < 幾 and (接 in (['that', 動[1]['原字']], [動[1]['原字']])) and (動作類(動[1]['原形']) not in ('交出去', '用錢換進來', '用錢換出去', '移動')))):
        return []
    尾 = 句[int(料['位']) + len(料['原字']):-1].split()
    尾 = 尾[:-1] if 尾 and '每一個' in 字的用處(尾[-1]) else 尾
    if 尾 and (尾[0] != 'of' or len(尾) != 2):
        return []
    return 拆兩句.寫(句, [(0, 止), ' with ', (幾, int(料['位']) + len(料['原字'])), ' ' + ' '.join([*尾, 'each'])])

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
    同樣 = lambda o: o == 物 or (o in 看.提過 and __import__('是誰的').小類(看.提過[o].字, 看.提過[物].字))
    底 = {g[4] for g in 事 if g[0] == '率' and 同樣(g[5]) and (g[4] in 看.提過) and (看.提過[g[4]].類 not in ('時間', '錢'))}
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
