# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語
from .一趟 import _不懂, 說何時, 看趟
from 基本.查 import 字的用處

def 讀(行們: list) -> list:
    料, 出 = (看趟(行們), [])
    try:
        for 動 in 料.動們:
            出 += _一件(料, 動)
        if 出 and any((料.型別(x) == '時間' and _有數(料, x) and (x not in {r[-1] for r in 出}) and (not any((x in [d['誰'] for d in 組] for 組 in 料.角.values()))) for x in 料.數)):
            raise _不懂('還有一段時間沒放進去')
    except _不懂 as e:
        return [語.行('不懂', '過多久', str(e), '')]
    return [語.行('過', *x[:-1]) for x in dict.fromkeys(出)]

def _一件(料, 動) -> list:
    號, 出 = (動['號'], [])
    for d in 料.角.get(號, []):
        x, 依 = (d['誰'], 字的用處(d['依據']))
        if d['角色'] == '時' and (向 := _向(字的用處(料.字(x)))):
            if not (t := _緊貼(料, x)):
                continue
            出.append(_行(料, 動, 向, t, '現在' if '往前' in 字的用處(料.字(x)) else '前一件'))
        elif d['角色'] == '時' and 料.型別(x) == '時間' and _有數(料, x) and (向 := _向(依)):
            出.append(_行(料, 動, 向, x, '現在' if 動['情形'] == '還沒' else '前一件'))
        elif d['角色'] == '時' and 料.型別(x) == '時間' and _有數(料, x) and ('這段時間' in 依):
            出.append(_行(料, 動, '之內', x, ''))
        elif d['角色'] == '時' and (向 := _向(依)):
            出 += [_行(料, 動, 向, r['誰'], x) for r in 料.角[號] if r['角色'] == '量' and r['依據'] == d['依據'] and (料.型別(r['誰']) == '時間')]
        elif d['角色'] == '久' and 說何時(料, 動, d):
            出.append(_行(料, 動, '往後', x, '現在'))
    if 出 and any((d['角色'] == '時' and 料.型別(d['誰']) == '時間' and _有數(料, d['誰']) and (d['誰'] not in {r[-1] for r in 出}) for d in 料.角[號])):
        raise _不懂('還有一段時間沒放進去')
    if any((r[1] != '之內' and 料.型別(x) == '時間' and (x != r[-1]) for r in 出 for x in 料.誰(號, '每'))):
        raise _不懂('每次都這樣')
    return 出

def _向(用) -> str:
    return next((u for u in ('往前', '往後') if u in 用), '')

def _有數(料, x) -> bool:
    return any((n['怎麼跟'] == '幾個' for n in 料.數.get(x, [])))

def _緊貼(料, 字號) -> str:
    此 = 料.卡[字號]['位']
    return next((x for x, k in 料.卡.items() if k.get('型別') == '時間' and k['位'] and 此 and (int(k['位']) + len(k['原字']) + 1 == int(此)) and _有數(料, x)), '')

def _行(料, 動, 向, x, 從) -> tuple:
    料.乾淨(x)
    return (動['號'], 向, 料.值(x), 料.原形(x), 從, 動['情形'], x)
