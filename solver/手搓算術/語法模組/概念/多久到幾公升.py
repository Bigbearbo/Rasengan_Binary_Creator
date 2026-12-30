# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
import 螺旋語 as 語

def 量水的(字: str) -> bool:
    from 事實_進出 import 是容量
    from 基本.查 import 字的用處
    return 是容量(字) or '也拿來量水' in 字的用處(字)

def _水單(字: str) -> str:
    import 事實_做量 as 做
    return 做.單位(str(字).replace(' of ', '·of·'))[0].split('·of·')[0]

def 每多久(句: str) -> set:
    return 每多久那種(句, 量水的)

def 每多久那種(句: str, 是那種) -> set:
    import 基本
    if not any((c.isdigit() for c in 句)):
        return set()
    行 = 基本.讀(句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    if not any((n['跟'] in 詞 and 是那種(詞[n['跟']]['原形']) for n in 語.取欄(行, '數'))):
        return set()
    return {詞[r['誰']]['原形'] for r in 語.取欄(行, '角') if r['角色'] == '每' and r['誰'] in 詞 and (詞[r['誰']]['型別'] == '時間')}

def 問(問句: str, 描述: list) -> str:
    import 基本
    from 基本.查 import 字的用處
    if not 問句.isascii() or not 問句.endswith('?') or (not any((c.isdigit() for c in 問句))):
        return 問句
    行 = 基本.讀(問句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    數 = [n for n in 語.取欄(行, '數') if n['值'] != 'x' and n['原字'][:1].isdigit()]
    到 = [n for n in 數 if n['跟'] in 詞 and 量水的(詞[n['跟']]['原形'])]
    角 = 語.取欄(行, '角')
    動 = {d['號']: d['原形'] for d in 語.取欄(行, '動')}
    if len(到) != 1 or len(數) != 1:
        return 問句
    那件 = {r['號'] for r in 角 if r['誰'] == 到[0]['跟'] and r['號'] in 動} or {d['號'] for d in sorted((d for d in 語.取欄(行, '動') if d['位'] and int(d['位']) < int(到[0]['位'])), key=lambda d: int(d['位']))[-1:]}
    if len(那件) != 1 or any((r['角色'] == '量' and r['依據'] == 'by' for r in 角)) or '到了多少' not in 字的用處(動[next(iter(那件))]):
        return 問句
    幾 = [n for n in 語.取欄(行, '數') if n['值'] == 'x']
    時 = {詞[n['跟']]['原形'] for n in 幾 if n['跟'] in 詞 and 詞[n['跟']]['型別'] == '時間'}
    每 = set().union(*map(每多久, 描述)) if 描述 else set()
    if not 每 or (幾 and (not 時) and ('How long' not in {n['原字'] for n in 幾})) or (not 幾 and 問句.split()[0] != 'When'):
        return 問句
    時 = 時 or 每
    if len(時) != 1:
        return 問句
    空著開始 = any(('裡面沒東西' in 字的用處(d['原字'].lower()) for d in 語.取欄(行, '字')))
    return f"How many {時.pop()}s does it take to {('gain' if 空著開始 else 'reach')} {到[0]['原字']} {詞[到[0]['跟']]['原字']}?"

def 問流了多少(問句: str) -> bool:
    import 基本
    from 基本.查 import 字的用處
    行 = 基本.讀(問句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    問的 = {r['號'] for r in 語.取欄(行, '角') if r['角色'] == '主' and r['誰'] in 詞 and 量水的(詞[r['誰']]['原形'])}
    return any((m['號'] in 問的 and {'流進去', '流出來'} & 字的用處(m['修']) for m in 語.取欄(行, '修')))

def _有多少(桶: str, 事們: list, 看, 要到=None) -> F | None:
    們 = [F(str(f[5])) for f in 事們 if f[0] == '量' and f[3] == 桶 and _是數(f[5]) and (not str(f[1]).endswith('滿'))]
    if not 們:
        限 = [F(str(f[6])) for f in 事們 if f[0] == '率' and f[3] == 桶 and (['性質', '上限'] in f) and _是數(f[6])]
        們 = [F(str(f[5])) * (限[0] if 限 else 0) for f in 事們 if f[0] == '裝載' and f[3] == 桶 and (f[4] == '外') and _是數(f[5]) and (len(限) == 1 or F(str(f[5])) == 0)]
    if not 們 and 要到 is not None:
        們 = [v for f in 事們 if f[0] == '裝載' and f[3] == 桶 and (f[4] != '外') and _是數(f[5]) and ((v := F(str(f[5]))) < 要到)]
    return 們[0] if len(set(們)) == 1 else None

def _是數(v) -> bool:
    try:
        F(str(v))
        return True
    except ValueError:
        return False

def 算(要, 事們, 看) -> tuple | None:
    import 事實_做量 as 做
    import 單位換算
    from 事實_進出 import 歸到桶
    from 事實種類 import 題目沒說
    from 基本.查 import 字的用處
    種 = 做.單位(要[5])
    到 = [f for f in 看.同問 if f[0] == '做量' and 量水的(_水單(f[5])) and _是數(f[6])]
    if 要[0] != '做量' or str(要[6]) != 'x' or 種[0] != '時' or (not ('淨多出來' in 字的用處(看.原形(要[4])) or 看.原形(要[4]) == 'reach')) or (len(到) != 1) or (len(看.同問) != 1):
        return None
    事 = 歸到桶([看.換(f, 看.帳.填) for f in 看.帳.事實 if 'x' not in map(str, f) and f[1] != 到[0][1]], 看)
    趟們 = [t for t in 做.配趟(事, 看.角色) if t.流 and t.速 and 量水的(_水單(t.速[0]))]
    桶們 = {x for t in 趟們 for x in t.流[6:8] if x != '外'}
    if len(桶們) != 1:
        return (None, '流進、流出的是哪一桶，說得不夠清楚') if len(趟們) > 1 else None
    桶 = 桶們.pop()
    進出 = [1 if t.流[7] == 桶 else -1 for t in 趟們]
    if any((f[0] == '做率' and 量水的(_水單(f[5])) and (not any((g[0] == '做流' and g[3:5] == f[3:5] and (g[1].split('.')[0] == f[1].split('.')[0]) for g in 事))) for f in 事)):
        return (None, '有一條說了多快，是進來還是出去沒讀到')
    if (沒 := 做.不知進出(事, 看)):
        return (None, 沒)
    迄, 淨多 = (F(str(到[0][6])), '淨多出來' in 字的用處(看.原形(要[4])))
    起 = F(0) if 淨多 else _有多少(桶, 事, 看, 迄)
    if 起 is None:
        return (None, 題目沒說(f'{看.叫(桶)} 一開始有多少，沒說')) if len(set(進出)) > 1 else None
    單 = _水單(到[0][5])
    倍們 = [F(1) if _水單(t.速[0]) == 單 else 單位換算.倍(_水單(t.速[0]), 單) for t in 趟們]
    量的 = {看.叫(f[4]) for f in 事 if f[0] == '量' and f[3] == 桶}
    if None in 倍們 or any(('時' in t.量 for t in 趟們)) or any((f[0] in ('移轉', '取分') and 桶 in f[3:5] and (not str(f[1]).endswith('.流')) for f in 事)) or any((_水單(w) != 單 for w in 量的)):
        return (None, f'{看.叫(桶)} 流了多久、中間動過多少，說得不夠清楚')
    淨 = sum((正 * F(str(t.速[1])) * 倍 for 正, t, 倍 in zip(進出, 趟們, 倍們))) * 種[1]
    限 = [F(str(f[6])) for f in 事 if f[0] == '率' and f[3] == 桶 and (['性質', '上限'] in f) and _是數(f[6])]
    if 限 and 迄 > max(限) and (not 淨多) and (起 not in 限) or not 淨 or (迄 - 起) / 淨 < 0:
        return (None, 題目沒說(f'照這樣流，{看.叫(桶)} 不會到 {迄}'))
    return (f'(({迄}) - ({起})) / ({淨})', '')
