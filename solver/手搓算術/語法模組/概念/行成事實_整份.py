# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
import 單位換算
from 基本 import 查

def _受的(料, 號) -> list:
    return [r['號'] for r in 料.角 if r['誰'] == 號 and r['角色'] in ('受', '主') and (r['號'] in 料.動)]

def _是一整個(料, 號) -> bool:
    return 號 in 料.詞 and 料.詞[號]['單複'] == '單' and (料.詞[號]['型別'] != '人') and (not 單位換算.單位(料.詞[號]['原形']))

def _做什麼(料, 動) -> list:
    return [x for r in 料.角 if r['號'] == 動 and r['角色'] not in ('主', '受', '樣', '變成') for x in [r['誰']] if x in 料.詞]

def _整個叫(寫, 號):
    from .行成事實 import 說哪時候
    料 = 寫.料
    d = 料.詞[號]
    起, 迄 = (int(d['位']), int(d['位']) + len(d['原字']))
    不算 = {'whole', 'entire', 'same'} | {*查.用處的字('其餘')} | {*查.用處的字('全部')}
    位們 = [int(m['位']) for m in 料.修 if m['號'] == 號 and m['位'] and (int(m['位']) < 起) and (m['修'].lower() not in 不算) and (not 說哪時候([m['修']]))]
    return 寫.筆.名(min([起, *位們]) if 位們 and 料.句[min(位們):起].count(' ') == len(位們) else 起, 迄)

def 是拿走(句: str) -> bool:
    from .行成事實 import _料
    料 = _料(句)
    return not any((料.類.get(v) == '移動' and '空' not in 料.誰(v, '主') or (料.類.get(v) == '用掉' and any((料.詞.get(n['跟'], {}).get('型別') == '地方' and v in _受的(料, n['跟']) for n in 料.數))) for v in 料.動))

def 記(寫) -> bool:
    料 = 寫.料
    們 = sorted((n for n in 料.數 if not 查.數是(n, '一個') and n['值'] != 'no'), key=lambda n: int(n['位']))
    if not 們 or any((not re.fullmatch('\\d+/\\d+', n['值']) or re.fullmatch('\\d*\\.\\d+', n['原字']) or int(n['值'].split('/')[0]) > int(n['值'].split('/')[1]) for n in 們)) or any((v['情形'] not in ('發生',) for v in 料.動.values())):
        return False
    if any((m['修'].lower() in 查.用處的字('原來那些') and 料.誰(m['號'], '屬') for m in 料.修)):
        return False
    餘位 = {int(d['位']) for d in 語.取欄(料.行, '用處') if d['哪種'] == '其餘'}
    是餘 = lambda h: h in 料.詞 and (int(料.詞[h]['位']) in 餘位 or any((m['號'] == h and m['位'] and (int(m['位']) in 餘位) for m in 料.修)))
    物, 出 = (None, [])
    for n in 們:
        動們 = _受的(料, n['跟'])
        if n['怎麼跟'] == '其中' and n['跟'] in 料.詞 and (int(料.詞[n['跟']]['位']) in 餘位):
            pass
        elif n['怎麼跟'] == '其中' and _是一整個(料, n['跟']) and (物 is None or 料.詞[n['跟']]['原形'] == 料.詞[物]['原形']):
            物 = 物 or n['跟']
        elif n['怎麼跟'] != '省略':
            return False
        if len(動們) != 1 or (n['怎麼跟'] == '省略' and n['跟'] in 料.誰(動們[0], '主')):
            return False
        主 = [x for x in 料.誰(動們[0], '主') if x not in ('空', n['跟'])]
        if len(主) > 1 or (主 and 主[0] not in {**料.詞, **料.代}) or 料.動[動們[0]]['原形'] == 'be':
            return False
        出.append((n, 動們[0], 主))
    物名 = _整個叫(寫, 物) if 物 else 寫.筆.空('東西')
    各名 = {id(n): _整個叫(寫, n['跟']) for n in 們 if n['怎麼跟'] == '其中' and n['跟'] in 料.詞 and (int(料.詞[n['跟']]['位']) not in 餘位) and _是一整個(料, n['跟'])}
    迄們 = [*(int(n['位']) for n in 們[1:]), len(料.句)]
    人們 = {h for _, _, 主 in 出 for h in 主}
    for (n, 動, 主), 迄 in zip(出, 迄們):
        v = 料.動[動]
        用途 = [h for h, d in 料.詞.items() if int(n['位']) < int(d['位']) < 迄 and h not in 人們 and (h != n['跟']) and (d['原形'] != 'overlap') and (not 是餘(h)) and (物 is None or d['原形'] != 料.詞[物]['原形'])]
        寫.筆.寫('整份', 寫.人(主[0]) if 主 else '外', 各名.get(id(n), 物名), 寫.筆.名(int(v['位']), int(v['位']) + len(v['原字'])), 寫.數(n), 角色='剩下的幾成' if 是餘(n['跟']) else '整個的幾成', 依=tuple((寫.筆.名(*料.起迄(x)) for x in 用途)))
    寫.用過.update((int(n['位']) for n in 料.數))
    寫.筆.用到('整個的幾成', 0, len(料.句))
    寫.用字(查.用處的字('其餘'), '哪一個')
    if any((d['原形'] == 'overlap' for d in 料.詞.values())):
        寫.用字(('no', 'without'), '哪一個')
    return True

def 問(寫) -> bool:
    料 = 寫.料
    x = [n for n in 料.數 if n['值'] == 'x']
    if len(x) != 1 or x[0]['跟'] not in 料.詞 or 料.詞[x[0]['跟']]['原形'] != 'part' or any((n['值'].isdigit() and (not 查.數是(n, '一個')) for n in 料.數)):
        return False
    號 = x[0]['跟']
    內 = 料.誰(號, '內')
    if len(內) != 1 or not _是一整個(料, 內[0]):
        return False
    動們 = _受的(料, 號)
    剩 = [d for d in 語.取欄(料.行, '用處') if d['哪種'] == '剩下'] or [w for w in 料.字.values() if w['原形'].lower() in ('left', 'leave')] or [v for v in 料.動.values() if v['原形'] in ('leave', 'remain') and 料.句[int(v['位']):].rstrip('.') == v['原字']]
    if not 動們 and (not 剩):
        return False
    物名 = _整個叫(寫, 內[0])
    if 剩:
        位 = int(剩[0]['位'])
        寫.筆.寫('整份', '外', 物名, 寫.筆.名(位, 位 + len(剩[0]['原字'])), 寫.數(x[0]), 角色='剩下幾成')
    else:
        動 = 動們[0]
        主 = [h for h in 料.誰(動, '主') if h not in ('空', 號)]
        v = 料.動[動]
        if len(主) > 1 or v['原形'] == 'be' or v['情形'] not in ('發生', '不知道'):
            return False
        寫.筆.寫('整份', 寫.人(主[0]) if 主 else '外', 物名, 寫.筆.名(int(v['位']), int(v['位']) + len(v['原字'])), 寫.數(x[0]), 角色='問整個的幾成', 依=tuple((寫.筆.名(*料.起迄(h)) for h in _做什麼(料, 動))))
    寫.筆.用到('整個的幾成', 0, len(料.句))
    return True

def 問本來(寫) -> bool:
    料 = 寫.料
    x = [n for n in 料.數 if n['值'] == 'x']
    if len(x) != 1 or len(料.動) != 1 or any((n['值'].isdigit() and (not 查.數是(n, '一個')) for n in 料.數)):
        return False
    (動, v), = 料.動.items()
    主 = 料.誰(動, '主')
    if v['原形'] != 'be' or len(主) != 1 or (not _是一整個(料, 主[0])) or (料.誰(動, '樣') != [x[0]['跟']]):
        return False
    if any((料.詞[h]['單複'] == '多' and 料.詞[h]['型別'] != '人' for h in 料.誰(主[0], '內') if h in 料.詞)) and any((m['號'] == 主[0] and m['修'].lower() == 'total' for m in 料.修)):
        return False
    if any((料.詞[h]['原形'] in ('boundary', 'outline') for h in 料.誰(主[0], '內') if h in 料.詞)):
        return False
    單 = x[0]['跟'] if x[0]['跟'] in 料.詞 and 料.詞[x[0]['跟']]['型別'] in ('度量', '單位') else ''
    from .行成事實 import 說哪時候
    哪時 = [m for m in 料.修 if m['號'] == 主[0] and m['位'] and (說哪時候([m['修']]) == '原' or m['修'].lower() in 查.用處的字('全部'))]
    if not 單 and (not (x[0]['怎麼跟'] == '省略' and 哪時)):
        return False
    d = 料.詞[主[0]]
    寫.筆.寫('整份', '外', 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字'])), 寫.筆.名(int(v['位']), int(v['位']) + len(v['原字'])), 寫.數(x[0]), 角色='問本來', 依=(寫.筆.名(*料.起迄(單)),) if 單 else ())
    寫.筆.用到('本來有多少', 0, len(料.句))
    return True
