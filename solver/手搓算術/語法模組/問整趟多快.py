# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from collections import namedtuple
from functools import lru_cache
import 數詞
import 螺旋語 as 語
整趟 = namedtuple('整趟', '誰 長 時 說 不含停', defaults=(False,))

@lru_cache(256)
def 只問幾段(問句: str) -> bool:
    import 基本
    from 基本.查 import 字的用處, 用處的字
    行們 = 基本.讀(問句) if 問句.isascii() else []
    詞 = {d['號']: d for d in 語.取欄(行們, '詞') if d['位']}
    快 = [int(d['位']) for d in 詞.values() if d['原形'] in 用處的字('快慢的名字')]
    return bool(快) and any((m['號'] in 詞 and int(詞[m['號']]['位']) > min(快) and (數詞.第幾.get(m['修'].lower()) or '最後那幾段' in 字的用處(m['修'].lower())) for m in 語.取欄(行們, '修')))

def _在動(字: str) -> bool:
    import 文法部件
    import 詞形
    from 事實_做量 import 是運動
    原 = 詞形.動詞原形(字.lower()) if 字.lower().endswith('ing') else ''
    return bool(原) and (文法部件.走動(原) or 原 == 'move' or 是運動(原))

@lru_cache(256)
def 問的(問句: str):
    import 基本
    from 基本.查 import 字的用處, 用處的字
    if not 問句.isascii():
        return None
    行們 = 基本.讀(問句)
    取 = lambda 種: 語.取欄(行們, 種)
    問, 詞, 代, 角 = (取('問'), {d['號']: d for d in 取('詞')}, {d['號']: d for d in 取('代')}, 取('角'))
    沒讀 = {d['號'] for d in 語.取欄(行們, '沒讀')}
    騎著 = [d for d in 詞.values() if d['號'] in 沒讀 and _在動(d['原字']) and 問句[:int(d['位'])].endswith('while ')]
    if len(問) != 1 or 問[0]['算什麼'] != '平均' or 沒讀 - {d['號'] for d in 騎著}:
        return None
    同時 = [r for r in 取('連') if r['怎麼連'] == '同時']
    import 概念.一趟
    不含停 = bool(騎著) or any((r['角色'] == '除外' and r['誰'] in 詞 and 概念.一趟.是停(詞[r['誰']]['原形'], 'n') for r in 角)) or any((m['號'] == 問[0]['什麼'] and _在動(m['修']) for m in 取('修'))) or any((r['怎麼連'] == '形容' and 詞.get(r['對誰'], {}).get('原形') in 用處的字('沒寫多久的一段') and any((d['號'] == r['號'] and _在動(d['原字']) for d in 取('動'))) for r in 取('連')))
    動表 = {d['號']: d for d in 取('動')}
    if 同時:
        import 文法部件
        from 概念.一趟 import 是停
        if len(同時) != 1 or 同時[0]['號'] not in 動表:
            return None
        動原 = 動表[同時[0]['號']]['原形'].lower()
        if 是停(動原, 'v') or not (文法部件.走動(動原) or 動原 == 'move'):
            return None
        不含停 = True
    問 = 問[0]
    快, 動 = (問['什麼'], [r['號'] for r in 角 if r['角色'] == '主'])
    if 詞.get(快, {}).get('原形') == 'speed':
        誰 = [r['誰'] for r in 角 if r['號'] == 快 and r['角色'] == '屬']
        if not 誰 and 不含停:
            誰 = [r['誰'] for r in 角 if r['號'] == 同時[0]['號'] and r['角色'] == '主' and (r['誰'] in {**詞, **代}) and (r['誰'] != 快)]
        掛 = {快, *動}
    elif 問['原字'].lower().endswith(' fast'):
        誰, 掛 = ([r['誰'] for r in 角 if r['角色'] == '主'], {*動})
    elif 快 in 詞 and 問['每什麼'] in 詞 and any((__import__('單位換算').倍(詞[快]['原形'], u) for u in ('meter', 'inch'))) and __import__('單位換算').倍(詞[問['每什麼']]['原形'], 'minute'):
        誰, 掛 = ([r['誰'] for r in 角 if r['角色'] == '主'], {*動})
    else:
        return None
    趟們 = [*dict.fromkeys((r['誰'] for r in 角 if r['號'] in 掛 and r['角色'] in ('到', '處', '久', '時', '為') and (r['誰'] in 詞)))]
    if len(誰) > 1 or len(趟們) > 1 or (誰 and 誰[0] not in {**詞, **代}):
        return None
    if 誰 and 誰[0] in 代 and (代[誰[0]]['原字'].lower() in ('their', 'they')):
        return None
    說 = None
    for 趟 in 趟們:
        修 = {m['修'].lower() for m in 取('修') if m['號'] == 趟}
        數 = [n for n in 取('數') if n['跟'] == 趟 and n['值'] != '1']
        if 數 and any((數詞.第幾.get(w) or '最後那幾段' in 字的用處(w) for w in 修)):
            return None
        if len(數) == 1 and len(修) == 1:
            說 = (數[0]['值'], 詞[趟]['原形'] if {*字的用處(next(iter(修)))} & {'全部', '合起來'} else next(iter(修)))
        elif not 數 and (not 修) and (詞[趟]['單複'] == '單') and (詞[趟]['原形'] in 用處的字('一段時間')):
            pass
        elif len(數) == 1 and (not 修) and (詞[趟]['型別'] == '時間') and re.fullmatch('\\d+', 數[0]['值']) and any((r['誰'] == 趟 and r['依據'] in ('over', 'for', 'during') for r in 角)):
            說 = (數[0]['值'], 詞[趟]['原形'])
        elif 數 or not all(({*字的用處(w)} & {'全部', '合起來', '來回'} for w in 修)) or (not 修 and (not {*詞[趟]['屬於'].split()} & {'travel', 'motion', 'journey'})):
            return None
    名 = '' if not 誰 else {'男': 'He', '女': 'She'}.get(代[誰[0]]['線索'].split()[-1], 'It') if 誰[0] in 代 else 詞[誰[0]]['原字']
    if 名 and 誰[0] in 詞 and (not 名[:1].isupper()):
        名 = f'The {名}'
    單 = lambda 欄, 形: 詞.get(問[欄], {}).get(形, '')
    return 整趟(名, 單('單位', '原字') or (詞[快]['原字'] if 快 in 詞 and 詞[快]['原形'] != 'speed' else ''), 單('每什麼', '原形'), 說, 不含停)

def 問哪段多快(問句: str) -> str:
    import 基本
    import 概念.幾段路
    from 事實_做量 import 是一趟
    from 基本.查 import 字的用處, 用處的字
    行 = 基本.讀(問句) if 問句.isascii() and 問句.endswith('?') else []
    問, 詞, 數 = (語.取欄(行, '問'), {d['號']: d for d in 語.取欄(行, '詞') if d['位']}, 語.取欄(行, '數'))
    if len(問) != 1 or any((n['值'] not in ('x', '1') for n in 數)) or (not (問[0]['原字'].lower() == 'how fast' or 詞.get(問[0]['什麼'], {}).get('原形') in 用處的字('快慢的名字'))):
        return ''
    段 = set()
    for r in 語.取欄(行, '角'):
        if r['角色'] in ('處', '到', '時', '久') and r['誰'] in 詞:
            字 = 問句[:int(詞[r['誰']]['位'])].lower().split()[-2:] + [詞[r['誰']]['原字'].lower()]
            後 = 問句[int(詞[r['誰']]['位']):].lower().rstrip('?').split()[1:]
            段.add(2 if 字[-1] == 'way' and len(後) == 1 and {'回來', '回家'} & {*字的用處(後[0])} else 0 if 後 else 概念.幾段路.叫第幾段(字) or (1 if '去的那趟' in 字的用處(字[-2]) else 2 if '回來的那趟' in 字的用處(字[-2]) else 0) * 是一趟(字[-1]))
    return {1: 'The average speed for the outward trip is x.', 2: 'The average speed for the return trip is x.'}.get(段.pop(), '') if len(段) == 1 and (not (行 and 語.取欄(行, '比'))) else ''
