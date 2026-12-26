# -*- coding: utf-8 -*-
import re
import 螺旋語 as 語
from 基本 import 查

def _料(句: str):
    from .行成事實 import _料 as 料
    return 料(句)

def _有留著(句: str) -> bool:
    import 接基本行
    return any((d['原形'].lower() in 查.用處的字('留著') for d in 語.取欄(接基本行.基本行(句), '動')))

def _留的動作(料) -> list:
    return [v for v in 料.動.values() if v['原形'].lower() in 查.用處的字('留著') and v['情形'] in ('發生', '沒說')]

def _自己(料, 動) -> list:
    到 = 料.誰(動, '到')
    return 到 if all((x in 料.代 and 料.代[x]['原字'].lower() in 查.用處的字('自己') for x in 到)) else None

def _字位(料) -> list:
    return sorted({(int(d['位']), int(d['位']) + len(d['原字'])) for 種 in ('詞', '代', '動', '數', '字', '用處') for d in 語.取欄(料.行, 種) if d['位']} | {(int(d['位']), int(d['位']) + len(d['修'])) for d in 語.取欄(料.行, '修') if d['位']})

def _拿掉留著(句: str):
    料 = _料(句)
    餘們 = {d['號'] for d in 語.取欄(料.行, '用處') if d['哪種'] == '其餘'}
    for v in _留的動作(料):
        受, 自, 主 = (料.誰(v['號'], '受'), _自己(料, v['號']), 料.誰(v['號'], '主'))
        if len(受) != 1 or 受[0] not in 餘們 or 自 is None or 料.誰(受[0], '內') or 料.跟的數(受[0]) or 料.誰(v['號'], '處'):
            continue
        頭 = 位 = int(v['位'])
        字頭 = [int({**料.詞, **料.代}[x]['位']) for x in 主 if x in {**料.詞, **料.代}]
        字位 = _字位(料)
        if len(字頭) == 1 and 字頭[0] < 位 and (not any((字頭[0] < 起 < 位 for 起, _ in 字位))):
            頭 = 字頭[0]
        尾 = max(料.起迄(受[0])[1], *(int(料.代[x]['位']) + len(料.代[x]['原字']) for x in 自), 0)
        if any((起 >= 尾 for 起, _ in 字位)):
            continue
        前 = 句[:max((迄 for _, 迄 in 字位 if 迄 <= 頭), default=0)]
        return 前 + '.' if 前 else ''
    return None

def _動過(料) -> bool:
    return any((c not in ('有', '是') for c in 料.類.values())) and bool(料.數)

def 換(描述們: list, 問句: str):
    if not any(map(_有留著, [*描述們, 問句])):
        return None
    問 = _料(問句)
    留 = _留的動作(問)
    位 = next(((i, 新) for i, s in enumerate(描述們) if _有留著(s) and (新 := _拿掉留著(s)) is not None), None)
    if 位 is None:
        if not 留 or any((v['原形'].lower() in 查.用處的字('留著') for s in 描述們 for v in _料(s).動.values())):
            return None
        位 = (len(描述們) - 1, 描述們[-1] if 描述們 else '')
    i, 新 = 位
    if not any((_動過(_料(s)) for s in [*描述們[:i], *([新] if 新 else [])])):
        return None
    if 留:
        if 描述們[i + 1:] or len(留) != 1 or 問.誰(留[0]['號'], '處') or (_自己(問, 留[0]['號']) is None) or (not re.search('(?i)\\b(?:do|does|did|will) \\S+(?: \\S+)? $', 問句[:int(留[0]['位'])])):
            return None
        問句 = 問句[:int(留[0]['位'])] + 'have left?'
    return ([*描述們[:i], *([新] if 新 else []), *描述們[i + 1:]], 問句)

def 沒說哪些(描述們: list) -> str:
    i = next((i for i, s in enumerate(描述們) if _有留著(s) and _拿掉留著(s) == ''), None)
    if i is None or any((_動過(_料(s)) for s in 描述們[:i])) or sum((len(_料(s).數) for s in 描述們[:i])) != 1:
        return ''
    return 'the rest 是哪些以外的，沒說'
