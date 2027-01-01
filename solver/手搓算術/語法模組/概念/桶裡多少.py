# -*- coding: utf-8 -*-
from __future__ import annotations
import 接基本行
import 文法部件
import 單位換算
import 螺旋語 as 語
from 讀者寫行 import 一句, 數字
_往外, _往裡 = ({'out', 'away', 'off'}, {'in', 'into'})

def _是裝水的(詞: dict) -> bool:
    u = 單位換算.單位(詞['原形']) if 詞.get('型別') == '度量' else None
    return bool(u) and (u.dim.startswith('容量') or u.english[0] == 'ounce')

def _裝得下(詞: dict, 角: list, 動們: list, 數們: list) -> tuple | None:
    if len(數們) != 1 or 數們[0]['值'] == 'x' or 數們[0]['怎麼跟'] != '幾個' or (not _是裝水的((量 := 詞.get(數們[0]['跟'], {'型別': ''})))):
        return None
    號 = 量['號']
    主 = lambda 誰, 色: [r['號' if 色 in ('內', '帶') else '誰'] for r in 角 if r['角色'] == 色 and r['誰' if 色 in ('內', '帶') else '號'] == 誰]
    桶們 = [x for c in 主(號, '內') if 詞.get(c, {}).get('原形') == 'capacity' for x in 主(c, '帶')]
    桶們 += [x for v in 動們 if v['情形'] == '不知道' and v['原形'] in ('hold', 'contain', 'store') and any((r['號'] == v['號'] and r['角色'] == '受' and (r['誰'] == 號) for r in 角)) for x in 主(v['號'], '主')]
    受 = lambda v: [r['誰'] for r in 角 if r['號'] == v['號'] and r['角色'] == '受']
    if any((v['原形'] in ('take', 'need', 'require') and (號 in 受(v) or any((w is not v and 號 in 主(w['號'], '主') for w in 動們))) for v in 動們)):
        桶們 += [x for v in 動們 if v['原形'] == 'fill' for x in 受(v)]
        if any((d['原字'].lower() == 'full' for d in 詞.values())):
            桶們 += [x for v in 動們 if v['原形'] in ('need', 'require') for x in 主(v['號'], '主')]
    return (詞[桶們[0]], 量, 數們[0]) if len(桶們) == 1 and 詞.get(桶們[0], {}).get('型別') in ('容器', '東西') else None

def 說過的單位(文: str) -> set:
    import 題文正規
    return {單位換算.單位(d['原形']).english[1] for 句 in 題文正規.切句(文) for d in 語.取欄(接基本行.基本行(句), '詞') if _是裝水的(d)}

def 看(底: list) -> tuple | None:
    詞 = {d['號']: d for k in ('詞', '代', '字') for d in 語.取欄(底, k)}
    角, 修, 動們 = (語.取欄(底, k) for k in ('角', '修', '動'))
    數們 = [d for d in 語.取欄(底, '數') if d['原字'].lower() not in ('a', 'an')]
    if (裝 := _裝得下(詞, 角, 動們, 數們)):
        return ('裝得下', *裝, 1)
    做了 = [v for v in 動們 if v['情形'] == '發生']
    if len(做了) != 1 or len(數們) > 1 or any((d['值'] == 'x' for d in 數們)) or any((v['情形'] in ('沒做', '不能', '能', '會') for v in 動們)):
        return None
    動, 數 = (做了[0], 數們[0] if 數們 else None)
    誰 = lambda *色: [r['誰'] for r in 角 if r['號'] == 動['號'] and r['角色'] in 色 and (r['誰'] in 詞)]
    動修 = {m['修'].lower() for m in 修 if m['號'] == 動['號']}
    樣 = {詞[x]['原形'] if '原形' in 詞[x] else 詞[x]['原字'].lower() for x in 誰('樣')} | 動修
    主 = 誰('主')
    if 'full' in 樣 and len(主) == 1 and (數 is None or 數['怎麼跟'] == '幾成') and (詞[主[0]].get('型別', '東西') not in ('人', '時間', '度量')) and (not 動修 & {'almost', 'nearly', 'not', 'about'}):
        return ('滿', 詞[主[0]], None, 數, 0)
    if 數 and 動['原形'] == 'fill' and (數['怎麼跟'] == '其中') and (誰('受') == [數['跟']]) and (詞[數['跟']].get('單複') != '多'):
        return ('滿', 詞[數['跟']], None, 數, 0)
    if 數 and 動['原形'] in ('start', 'begin') and ('/' in 數['值']) and (len(主) == 1) and ('型別' in 詞[主[0]]) and any((d['原字'].lower() == 'full' for d in 詞.values())):
        return ('滿', 詞[主[0]], None, 數, 0)
    物 = 詞.get(數['跟']) if 數 else None
    if 數 and (not 物) and (數['跟'] == 動['號']) and (len(主) == 1):
        物 = 詞[主[0]]
    if not 物 or '型別' not in 物 or 動修 & {'almost', 'nearly', 'not', 'about'}:
        return None
    if 數['怎麼跟'] == '幾個' and _是裝水的(物) and any((動['號'] in d.values() and 'have' in d.values() for d in 語.取欄(底, '當'))) and (len(主) == 1):
        return ('有', 詞[主[0]], 物, 數, 0)
    動到 = {*誰('主', '受', '處')}
    向 = -1 if 動修 & _往外 else 1 if 動修 & _往裡 or any((r['號'] == 動['號'] and r['誰'] == 物['號'] and (r['依據'] == 'in') for r in 角)) else {'失': -1, '得': 1}.get(文法部件.動向(動['原形']), 0)
    在桶裡 = [r['誰'] for r in 角 if r['號'] == 動['號'] and r['角色'] == '處' and (r['依據'].lower() in ('in', 'inside')) and (r['誰'] in 詞)]
    if 數['怎麼跟'] == '幾個' and _是裝水的(物) and (主 == [物['號']]) and (len(在桶裡) == 1) and (動['原形'] in ('sit', 'stay', 'remain', 'rest')):
        return ('有', 詞[在桶裡[0]], 物, 數, 0)
    倒進 = [r['誰'] for r in 角 if r['號'] == 動['號'] and r['角色'] in ('到', '處') and (r['依據'].lower() in ('into', 'in')) and (詞.get(r['誰'], {}).get('型別') in ('容器', '東西')) and (r['誰'] != 物['號'])]
    向 = 向 or (1 if len(倒進) == 1 else 0)
    自己流 = 主 == [物['號']] or (not 主 and 誰('受') == [物['號']])
    說了往哪 = bool(動修 & (_往外 | _往裡)) or any((r['號'] == 動['號'] and r['誰'] == 物['號'] and (r['依據'] == 'in') for r in 角))
    if 物['號'] not in 動到 or not 向 or (not 自己流 and (not 說了往哪) and (not any(((詞[x].get('型別') or 詞[x].get('線索', '').split(' ')[0]) in ('人', '一群人') for x in 主)))):
        return None
    if 數['怎麼跟'] == '其中' and 物['型別'] in ('東西', '食物', '飲料') and (物['單複'] == '單'):
        return ('幾成', None, 物, 數, -1) if 向 < 0 else None
    return ('幾個', None, 物, 數, 向) if 數['怎麼跟'] == '幾個' and _是裝水的(物) else None

def _看過的(底: list, 種: str) -> list:
    詞 = {d['號']: d for k in ('詞', '代', '字') for d in 語.取欄(底, k)}
    出 = [('動作', d['位'], d['原字']) for d in 語.取欄(底, '動')] + [('怎麼做', d['位'], d['修']) for d in 語.取欄(底, '修')]
    出 += [('什麼時候', d['位'], d['原字']) for d in 語.取欄(底, '旁')]
    角們 = {r['誰'] for r in 語.取欄(底, '角') if r['角色'] in ('主', '時', '樣')}
    出 += [('誰、什麼時候', 詞[x]['位'], 詞[x]['原字']) for x in 角們 if x in 詞]
    主動 = next((d for d in 語.取欄(底, '動') if d['情形'] == '發生'), 語.取欄(底, '動')[0])
    尾 = int(主動['位']) + len(主動['原字'])
    for d in (詞[r['誰']] for r in 語.取欄(底, '角') if r['號'] == 主動['號'] and r['依據'] and (r['角色'] in ('處', '到', '為', '時')) and (r['誰'] in 詞)):
        出.append(('去哪裡、為什麼', d['位'], d['原字']))
        if int(d['位']) > 尾:
            出 += [('去哪裡、為什麼', 尾, '-' * (int(d['位']) - 尾))]
    for r in 語.取欄(底, '角'):
        if r['號'] != 主動['號'] and r['角色'] in ('受', '屬') and (r['誰'] in 詞):
            出.append(('用來做什麼', 詞[r['誰']]['位'], 詞[r['誰']]['原字']))
    出 += [('在裡面、什麼時候', d['位'], d['原字']) for d in 語.取欄(底, '字') if d['原字'].lower() in ('inside', 'before', 'after', 'during', 'full')]
    if 種 in ('滿', '有'):
        出 += [('什麼時候', d['位'], d['原字']) for d in 語.取欄(底, '字') if d['原字'].lower() == 'earlier']
    if 種 == '有':
        出 += [('在哪裡', 尾, '-' * (int(詞[x]['位']) - 尾)) for x in 角們 if x in 詞 and int(詞[x]['位']) > 尾]
    裝的 = {r['誰'] for r in 語.取欄(底, '角') if r['角色'] == '內'}
    出 += [('裝的東西', d['位'], d['原字']) for d in 語.取欄(底, '詞') if d['號'] in 裝的]
    if 種 in ('滿', '裝得下', '有'):
        出 += [('裝的東西', d['位'], d['原字']) for d in 語.取欄(底, '詞') if d['型別'] in ('東西', '食物', '飲料', '不明')]
    return [(說, int(位), len(字)) for 說, 位, 字 in 出]

def 是水在流(底: list) -> bool:
    return (得 := 看(底)) is not None and 得[0] in ('幾個', '幾成')

def 讀(句: str) -> list:
    底 = 接基本行.基本行(句)
    if not (得 := 看(底)):
        return []
    種, 桶, 物, 數行, 向 = 得
    筆 = 一句(句, '桶裡多少')
    格 = lambda d: 筆.名(int(d['位']), int(d['位']) + len(d['原字']))
    數 = next((d for d in 筆.數 if 數行 and d.位 == int(數行['位'])), None)
    if 數行 and (not 數):
        return []
    處 = (格(桶) if '型別' in 桶 else 筆.空('東西', int(桶['位']), 桶['原字'])) if 桶 else 筆.空('東西')
    if 種 == '滿':
        滿位 = next((int(d['位']) for k, 格名 in (('字', '原字'), ('修', '修')) for d in 語.取欄(底, k) if d[格名].lower() == 'full')) if not 數 else 0
        筆.寫('裝載', 處, '外', 數 or 數字(滿位, 'full', '1'), 角色='幾成滿')
    elif 種 == '裝得下':
        筆.寫('率', 處, '外', 格(物), 數, 角色='裝得下', 性質='上限')
    elif 種 == '有':
        筆.寫('量', 處, 格(物), 數, 角色='持有')
    elif 種 == '幾成':
        筆.寫('取分', 處, '外', 格(物), 數, 筆.空('底', 數.位, 數.字), 角色='leak·那堆')
    else:
        筆.寫('移轉', *((處, '外') if 向 < 0 else ('外', 處)), 格(物), 數, 角色='leak' if 向 < 0 else 'add', 依=tuple((d for d in 筆.數 if d.值 is None)))
    for 說, 起, 長 in _看過的(底, 種):
        筆.用到(說, 起, 起 + 長)
    return 筆.行們
讀.__name__ = '桶裡多少'
