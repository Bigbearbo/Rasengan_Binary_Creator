# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
from 基本 import 查

def _看(句: str) -> dict | None:
    import 基本
    行 = 基本.讀(句)
    詞 = {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(行, 種) if d['位']}
    角, 數 = (語.取欄(行, '角'), [n for n in 語.取欄(行, '數') if n['位']])
    動 = sorted((d for d in 語.取欄(行, '動') if d['位']), key=lambda d: int(d['位']))
    每 = [(r['號'], 詞[r['誰']], n) for r in 角 if r['角色'] == '每' and r['誰'] in 詞 for n in 數 if n['跟'] == r['誰'] and 查.數是(n, '每一個')]
    if len(動) != 2 or len(每) != 1 or 每[0][1]['單複'] == '多' or any((d['情形'] != '發生' for d in 動)) or 語.取欄(行, '沒讀'):
        return None
    做的 = [[詞[r['誰']] for r in 角 if r['號'] == d['號'] and r['角色'] in ('主', '受') and (r['誰'] in 詞) and any((n['跟'] == r['誰'] and re.fullmatch('\\d+', n['值']) for n in 數))] for d in 動]
    主 = [[r['誰'] for r in 角 if r['號'] == d['號'] and r['角色'] == '主'] for d in 動]
    時的 = {r['號'] for r in 角 if r['角色'] in ('時', '久')}
    return {'動': 動, '詞': 詞, '角': 角, '做的': 做的, '主': 主, '每': 每[0], '數': 數, '說了時候': bool(時的)} if all((len(x) == 1 for x in 做的)) else None

def _寫(句: str, 每段: tuple, 前: tuple, 段們: list, 每在前: bool) -> list:
    from 補省略 import 段
    抄 = lambda 位: (句[位[0]:位[1]], 位[0])
    return [(段([抄(每段), (' ', None), 抄(x), ('.', None)] if 每在前 else [抄(前), (' ', None), 抄(x), *([(' ', None), 抄(每段)] if 每段[0] < 每段[1] else []), ('.', None)]), []) for x in 段們]

def _自己成一件(半: str) -> bool:
    import 基本
    行 = 基本.讀(f'{半[0].upper()}{半[1:]}.')
    動, 角 = ([d for d in 語.取欄(行, '動') if d['位']], 語.取欄(行, '角'))
    位 = {d['號']: int(d['位']) for 種 in ('詞', '代') for d in 語.取欄(行, 種) if d['位']}
    做的 = [r for r in 角 if 動 and r['號'] == 動[0]['號'] and (r['角色'] in ('主', '受')) and (r['誰'] in 位)]
    return len(動) == 1 and (not any((r['角色'] in ('時', '久', '每') for r in 角))) and any((位[r['誰']] < int(動[0]['位']) for r in 做的)) and (len([n for n in 語.取欄(行, '數') if re.fullmatch('\\d+', n['值']) and (not 查.數是(n, '一個'))]) == 1)

def 拆(句: str) -> list:
    import 基本
    if not 句.isascii() or not 句.endswith('.'):
        return []
    行 = 基本.讀(句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞') if d['位']}
    每們 = [(詞[n['跟']], n) for n in 語.取欄(行, '數') if n['位'] and n['跟'] in 詞 and 查.數是(n, '每一個')]
    if len(每們) != 1 or 每們[0][0]['型別'] != '時間' or 每們[0][0]['單複'] == '多':
        return []
    單, 每 = 每們[0]
    每段 = (int(每['位']), int(單['位']) + len(單['原字']))
    接們 = [(句.index(f' {w} '), len(w) + 2) for w in 查.用處的字('接兩件事') for _ in range(句.count(f' {w} '))]
    if len(接們) != 1:
        return []
    接 = (接們[0][0] - (句[接們[0][0] - 1] == ','), sum(接們[0]))
    if 每段[0] == 0:
        起 = len(句) - len(句[每段[1]:].lstrip(' ,'))
        半們 = [(起, 接[0]), (接[1], len(句) - 1)]
        return _寫(句, 每段, (), 半們, True) if 起 < 接[0] and all((_自己成一件(句[a:b]) for a, b in 半們)) else []
    看 = _看(句) if 每段[1] == len(句) - 1 else None
    return _尾巴(句, 看, 每段, 接) if 看 and 看['每'][0] == 看['動'][1]['號'] and (int(看['動'][0]['位']) < 接[0] < int(看['動'][1]['位'])) else []

def _尾巴(句: str, 看: dict, 每段: tuple, 接) -> list:
    import 移轉字
    甲, 乙 = 看['動']
    前 = (0, int(甲['位']) - 1)
    if 看['主'][0] == 看['主'][1] and (甲['時態'], 乙['時態']) == ('過去', '現在'):
        return [*_寫(句, (接[0], 接[0]), 前, [(int(甲['位']), 接[0])], False), *_寫(句, 每段, 前, [(接[1], 每段[0] - 1)], False)]
    向 = {移轉字.動詞表().get(d['原形'], ('', ''))[1] for d in (甲, 乙)}
    if 看['說了時候'] or 看['主'][0] != 看['主'][1] or 看['做的'][0][0]['原形'] != 看['做的'][1][0]['原形'] or ({甲['時態'], 乙['時態']} != {'現在'}) or (向 != {'得', '失'}) or (查.動作類(甲['原形']) == '用錢換進來'):
        return []
    return _寫(句, 每段, 前, [(int(甲['位']), 接[0]), (接[1], 每段[0] - 1)], False)
