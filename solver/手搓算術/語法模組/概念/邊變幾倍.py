# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
import 尺寸句 as 法
import 數詞
import 螺旋語 as 語
from 基本.查 import 用處的字
幾倍 = {w: F(v) for w, v in 數詞.倍數詞.items()} | {'halve': F(1, 2)}

def 看(行們: list) -> tuple | None:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    角, 動們, 數們 = (語.取欄(行們, k) for k in ('角', '動', '數'))
    誰 = lambda 號, *色: [r['誰'] for r in 角 if r['號'] == 號 and r['角色'] in 色]
    動們 = [v for v in 動們 if v['原形'] not in ('be', 'make')] or 動們
    if len(動們) != 1 or 動們[0]['情形'] in ('沒做', '不能'):
        return None
    動 = 動們[0]
    數 = [n for n in 數們 if n['值'][:1].isdigit() and n['原字'].lower() not in ('a', 'an', 'one')]
    字們 = {d['原字'].lower() for 種 in ('字', '詞', '動') for d in 語.取欄(行們, 種)}
    if 動['原形'] in 幾倍 and (not 數):
        倍, 寫 = (幾倍[動['原形']], 動)
    elif 動['原形'] == 'multiply' and len(數) == 1:
        倍, 寫 = (F(數[0]['值']), 數[0])
    elif 動['原形'] in ('stay', 'remain', 'keep') and 'same' in 字們 | {m['修'].lower() for m in 語.取欄(行們, '修')} and (not 數) or ('unchanged' in 字們 and (not 數)):
        倍, 寫 = (F(1), 動)
    else:
        return None
    格們, 塊 = ([], set())
    受主 = [*誰(動['號'], '受'), *誰(動['號'], '主')]
    並 = [x for r in 語.取欄(行們, '並列') for x in r['號們'].split('、') if x in 詞 and x not in 受主]
    for x in [*受主, *並]:
        if x not in 詞:
            continue
        種 = '都' if 詞[x]['原形'] == 'dimension' and 詞[x]['單複'] == '多' or _每條邊(詞[x], 行們, 數們) else 法.說尺寸的字('屬').get(詞[x]['原形'])
        if 種 not in ('長', '寬', '高', '都'):
            return None
        格們.append(種)
        塊 |= {y for y in 誰(x, '內', '屬') if y in 詞}
    if not 格們 or len(塊) > 1 or len({*格們}) != len(格們) or ('都' in 格們 and len(格們) > 1):
        return None
    return (格們, 倍, 詞[塊.pop()] if 塊 else None, 寫)

def _每條邊(d: dict, 行們: list, 數們: list) -> bool:
    每 = any((n['跟'] == d['號'] and n['原字'].lower() in {*用處的字('每一個'), *用處的字('全部')} for n in 數們))
    稜 = d['原形'] == 'edge' or (d['原形'] == 'length' and any((m['號'] == d['號'] and m['修'].lower() in ('edge', 'side') for m in 語.取欄(行們, '修'))))
    return 稜 and (每 or d['單複'] == '多')

def 問差(行們: list) -> tuple | None:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    角 = 語.取欄(行們, '角')
    頭 = [h for h, d in 詞.items() if d['原形'] in ('increase', 'rise', 'growth') and any((r['角色'] == '主' and r['誰'] == h for r in 角))]
    if len(頭) != 1 or not any((n['值'] == 'x' for n in 語.取欄(行們, '數'))):
        return None
    格 = [r['誰'] for r in 角 if r['號'] == 頭[0] and r['角色'] == '處' and (r['依據'] == 'in') and (r['誰'] in 詞)]
    種 = [(法.說尺寸的字('屬').get(詞[x]['原形']), x) for x in 格]
    種 = [x for x in 種 if x[0]] or 種
    if len(種) != 1 or 種[0][0] not in ('面積', '體積', '周長'):
        return None
    塊 = [詞[r['誰']] for r in 角 if r['號'] == 種[0][1] and r['角色'] in ('內', '屬') and (r['誰'] in 詞)]
    單 = [詞[r['誰']] for r in 角 if r['角色'] == '處' and r['誰'] in 詞 and (詞[r['誰']]['型別'] in ('度量', '單位'))]
    return (種[0][0], 塊[0] if len(塊) == 1 else None, 單[0] if 單 else None)

def 問(行們: list) -> str | None:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    動們 = [v for v in 語.取欄(行們, '動') if v['原形'] == 'multiply']
    if len(動們) != 1 or [n['值'] for n in 語.取欄(行們, '數') if n['原字'].lower() not in ('a', 'an')] != ['x']:
        return None
    種們 = {法.說尺寸的字('屬').get(詞[r['誰']]['原形']) for r in 語.取欄(行們, '角') if r['號'] == 動們[0]['號'] and r['角色'] == '受' and (r['誰'] in 詞)}
    return 種們.pop() if len(種們) == 1 and 種們 <= {'面積', '體積', '周長'} else None
