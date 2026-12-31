# -*- coding: utf-8 -*-
from __future__ import annotations
import re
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
    動們 = {v['號']: v['情形'] for v in 料.動們}
    同時 = [(d['號'], '同時', '', '', d['對誰'], 動們[d['號']]) for d in 語.取欄(行們, '連') if d['怎麼連'] == '當時' and {d['號'], d['對誰']} <= {*動們}]
    return [語.行('過', *x) for x in dict.fromkeys([*(x[:-1] for x in 出), *同時, *_哪一點(行們, 料, 動們)])]

def _哪一點(行們, 料, 動們) -> list:
    出 = []
    for n in 語.取欄(行們, '數'):
        卡 = 料.卡.get(n['跟'], {})
        後 = next((k['原字'] for k in 料.卡.values() if n['位'] and k['位'] and (int(k['位']) == int(n['位']) + len(n['原字']) + 1) and re.fullmatch('(?i)[ap]\\.?m\\.?', k['原字'])), '')
        鐘 = bool(後) or ':' in n['原字'] or bool(re.fullmatch('(?i)[ap]\\.?m\\.?', 卡.get('原字', '')))
        if n['怎麼跟'] == '第幾' and re.fullmatch('(?:1?\\d|2[0-4]|\\d+/\\d+)', n['值']) and ('鐘面的點' in 字的用處(卡.get('原字', ''))):
            for 動 in 動們:
                for d in 料.角.get(動, []):
                    if d['誰'] == n['跟'] and d['角色'] in ('時', '從', '到'):
                        午 = next((料.字(x['誰']) for x in 料.角[動] if x['角色'] == d['角色'] and '上午下午' in 字的用處(料.字(x['誰']))), '')
                        出.append((動, {'從': '從', '到': '到'}.get(d['角色'], '在'), n['值'], 午, '鐘面', 動們[動]))
            continue
        for 動 in 動們:
            們 = [d for d in 料.角.get(動, []) if d['誰'] == n['跟'] and n['跟'] and (d['角色'] in ('時', '處', '久'))]
            if 鐘 and (d := next((d for d in 們 if d['角色'] == '時'), None)):
                出.append((動, {'from': '從', 'to': '到', 'until': '到', 'till': '到'}.get(d['依據'].lower(), '在'), n['原字'], 後, '鐘面', 動們[動]))
            elif not 鐘 and any((d['依據'].lower() == 'in' for d in 們)) and (re.fullmatch('1[5-9]\\d\\d|20\\d\\d', n['值']) if 卡.get('原形') != 'year' else 卡.get('單複') == '單' and re.fullmatch('x|91|1[5-9]\\d\\d|20\\d\\d', n['值'])):
                出.append((動, '在', n['值'], 'year', '西元', 動們[動]))
    return 出

def _一件(料, 動) -> list:
    號, 出 = (動['號'], [])
    for d in 料.角.get(號, []):
        x, 依 = (d['誰'], 字的用處(d['依據']))
        if d['角色'] == '時' and (向 := _向(字的用處(料.字(x)))):
            if not (t := _緊貼(料, x)):
                continue
            出.append(_行(料, 動, 向, t, '現在' if '往前' in 字的用處(料.字(x)) else '前一件'))
        elif d['角色'] == '時' and 料.型別(x) == '時間' and _有數(料, x) and (向 := _向(依)):
            出.append(_行(料, 動, 向, x, '現在' if 動['情形'] == '還沒' or 向 == '往前' or (料.類.get(號) == '是' and any((r['角色'] == '量' and 料.卡.get(r['誰'], {}).get('原形') == 'year' for r in 料.角[號]))) else '前一件'))
        elif d['角色'] == '時' and 料.型別(x) == '時間' and _有數(料, x) and ('這段時間' in 依):
            出.append(_行(料, 動, '之內', x, ''))
        elif d['角色'] == '時' and (向 := _向(依)):
            出 += [_行(料, 動, 向, r['誰'], x) for r in 料.角[號] if r['角色'] == '量' and r['依據'] == d['依據'] and (料.型別(r['誰']) == '時間')]
        elif d['角色'] == '久' and 說何時(料, 動, d):
            出.append(_行(料, 動, '往後', x, '現在'))
    if 出 and any((d['角色'] == '時' and 料.型別(d['誰']) == '時間' and _有數(料, d['誰']) and (d['誰'] not in {r[-1] for r in 出}) and (not re.fullmatch('(?i)[ap]\\.?m\\.?', 料.字(d['誰']))) for d in 料.角[號])):
        raise _不懂('還有一段時間沒放進去')
    if any((r[1] != '之內' and 料.型別(x) == '時間' and (x != r[-1]) and (not any((d['誰'] == x and d['角色'] == '每' and (d['依據'] == '掛在數量上') for y, ds in 料.角.items() if y != 號 for d in ds))) for r in 出 for x in 料.誰(號, '每'))):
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
