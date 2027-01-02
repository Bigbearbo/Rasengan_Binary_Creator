# -*- coding: utf-8 -*-
from __future__ import annotations
from .時刻和編號 import 字們
from .行成事實_鐘差 import 反過來

def _名(寫, d):
    return 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字']))

def _那個時間(料):
    們 = [n for n in 料.數 if n['原字'].lower() not in ('a', 'an')]
    單 = 料.詞.get(們[0]['跟']) if len(們) == 1 else None
    return (們[0], 單) if 單 and 單['型別'] == '時間' and (單['原形'].lower() in 字們('一段時間的單位')) else None

def _哪件(寫, 單, 旁=()):
    件 = [x for x in (*寫.料.誰(單['號'], '內'), *旁) if x in 寫.料.詞]
    return '無' if not 件 else _名(寫, 寫.料.詞[件[0]]) if len({*件}) == 1 and 寫.料.詞[件[0]]['單複'] != '多' else None

def _寫(寫, 誰, 端, n, 單, 動) -> bool:
    if 誰 is None:
        return False
    值 = 寫.數(n)
    寫.筆.寫('鐘差', 誰, 端, '外', _名(寫, 單), 值 if 端 == '止' else 反過來(值), 角色='過了' if 端 == '起' else '還剩', 依=(_名(寫, 動),))
    return True

def 讀(寫, 誰或什麼) -> bool:
    料 = 寫.料
    if not (有 := _那個時間(料)):
        return False
    主動們 = [k for k in 料.動 if not _尾巴(料, k, 有[1])]
    if len(主動們) != 1:
        return False
    號 = 主動們[0]
    動 = 料.動[號]
    if 動['情形'] in ('沒做', '不能'):
        return False
    if not any((f(寫, 號, 動, *有, 誰或什麼) for f in (_過了, _做掉了, _到一半, _已經在, _還剩, _再多久, _排定了, _倒數))):
        return False
    寫.筆.用到('過和剩', 0, len(料.句))
    return True

def _尾巴(料, 號, 單) -> str:
    from 時間速度讀者 import 說多久
    原 = 料.動[號]['原形']
    if 原 in ('remain', 'go') and any((x['號'] == 號 and x['怎麼連'] == '形容' and (x['對誰'] == 單['號']) for x in 料.桌.取('連'))):
        return '剩'
    if 原 == 'go' and any((r['誰'] == 號 and r['角色'] == '樣' and (單['號'] in 料.誰(r['號'], '主')) for r in 料.角)):
        return '過'
    return '本身' if len(料.動) == 2 and 說多久(原) and (單['號'] in (*料.誰(號, '受'), *料.誰(號, '久'))) and any((料.動[k]['原形'] in 字們('排定的動作') for k in 料.動 if k != 號)) else ''

def _過了(寫, 號, 動, n, 單, 誰或什麼) -> bool:
    料 = 寫.料
    後 = [w['原字'].lower() for w in (*料.字.values(), *料.修) if w.get('原字')] + [m['修'].lower() for m in 料.修 if m['號'] == 號]
    是 = 動['原形'] == 'be' and {*後} & 字們('過去的樣子') or 動['原形'] in 字們('時間過去的動作') or (動['原形'] != 'be' and 料.句.rstrip(' .').lower().endswith(' by')) or any((_尾巴(料, k, 單) == '過' for k in 料.動 if k != 號))
    主 = 料.誰(號, '主') or [單['號']] if 動['原形'] == 'be' else 料.誰(號, '主')
    if not 是 or 主 != [單['號']] or 料.誰(號, '受') or any((r['號'] == 號 and r['角色'] in ('從', '到') for r in 料.角)) or {'from', 'between'} & {*料.句.lower().split()} or (n['值'] == 'x' and 料.句.rstrip(' .').lower().endswith((' in all', ' in total', ' altogether'))):
        return False
    return _寫(寫, _哪件(寫, 單, 料.誰(號, '處')), '起', n, 單, 動)

def _做掉了(寫, 號, 動, n, 單, 誰或什麼) -> bool:
    料 = 寫.料
    受 = [r for r in 料.角 if r['號'] == 號 and r['角色'] == '受']
    if [r['誰'] for r in 受] != [單['號']] or '被動' not in 受[0]['依據'] or (not 料.誰(單['號'], '內')) or (動['情形'] != '發生'):
        return False
    return _寫(寫, _哪件(寫, 單), '起', n, 單, 動)

def _到一半(寫, 號, 動, n, 單, 誰或什麼) -> bool:
    料 = 寫.料
    進 = [x for x in 料.桌.取('附') if 'into' in x.values()]
    if 動['原形'] != 'be' or len(進) != 1:
        return False
    件 = [v for v in 進[0].values() if v in 料.詞 and v != 單['號']]
    return len(件) == 1 and _寫(寫, _名(寫, 料.詞[件[0]]), '起', n, 單, 動)

def _已經在(寫, 號, 動, n, 單, 誰或什麼) -> bool:
    料 = 寫.料
    主 = 料.誰(號, '主')
    久 = [r for r in 料.角 if r['號'] == 號 and r['誰'] == 單['號'] and (r['角色'] == '久') and (r['依據'] == 'for')]
    if 動['原字'].lower() != 'been' or not 久 or n['值'] == 'x' or (len(主) != 1) or (not any((r['號'] == 號 and r['角色'] == '樣' for r in 料.角))) or ((料.詞.get(主[0]) or 料.代.get(主[0], {})).get('型別') in ('人', '一群人', '動物')):
        return False
    if 主[0] in 料.代 and 料.代[主[0]]['原字'].lower() != 'it':
        return False
    return _寫(寫, 誰或什麼(寫, 主[0]), '起', n, 單, 動)

def _還剩(寫, 號, 動, n, 單, 誰或什麼) -> bool:
    料 = 寫.料
    if 動['原形'] == 'remain' and 動['情形'] == '發生' and (n['值'] != 'x') and (料.誰(號, '主') == [單['號']]) and (not 料.誰(號, '受')) and (not any((r['號'] == 號 and r['角色'] in ('從', '到') for r in 料.角))):
        return _寫(寫, _哪件(寫, 單), '止', n, 單, 動)
    剩 = any((r['號'] == 號 and r['角色'] == '剩' for r in 料.角)) or any((_尾巴(料, k, 單) == '剩' for k in 料.動 if k != 號))
    if n['值'] == 'x' or not 剩 or 料.誰(號, '受') != [單['號']]:
        return False
    主 = [x for x in 料.誰(號, '主') if x in {**料.詞, **料.代}]
    if 動['原形'] not in ('be', 'have') or (動['原形'] == 'have' and (not 主)) or any((x in 料.代 or 料.詞[x]['型別'] in ('人', '動物', '組織', '一群人') for x in 主)):
        return False
    return _寫(寫, _哪件(寫, 單, 主), '止', n, 單, 動)

def _再多久(寫, 號, 動, n, 單, 誰或什麼) -> bool:
    from 時間速度讀者 import 說多久
    料 = 寫.料
    主 = 料.誰(號, '主')
    長 = [m for m in 料.修 if m['號'] == 號 and m['修'].lower() == 'longer' or (m['號'] == 單['號'] and m['修'].lower() == 'more')]
    if n['值'] != 'x' or not 長 or (not 說多久(動['原形'])) or (len(主) != 1) or (' than ' in 料.句.lower()):
        return False
    寫.筆.寫('做量', 誰或什麼(寫, 主[0]), _名(寫, 動), _名(寫, 單), 寫.數(n), 角色='持續', 依=(寫.筆.名(int(長[0]['位']), int(長[0]['位']) + len(長[0]['修'])),))
    return True

def _排定了(寫, 號, 動, n, 單, 誰或什麼) -> bool:
    料 = 寫.料
    受 = [r for r in 料.角 if r['號'] == 號 and r['角色'] == '受']
    本身 = [k for k in 料.動 if k != 號 and _尾巴(料, k, 單) == '本身']
    角依 = [r['依據'] for r in 料.角 if r['號'] == 號 and r['誰'] == 單['號']]
    是to = not 角依 and 動['位'] and n['位'] and (料.句[int(動['位']) + len(動['原字']):int(n['位'])].strip().lower() == 'to')
    if 動['原形'] not in 字們('排定的動作') or len(受) != 1 or '被動' not in 受[0]['依據'] or (not (本身 or 角依 == ['for'] or 是to)):
        return False
    寫.筆.寫('做量', 誰或什麼(寫, 受[0]['誰']), _名(寫, 動), _名(寫, 單), 寫.數(n), 角色='持續', 依=(_名(寫, 單),))
    return True

def _倒數(寫, 號, 動, n, 單, 誰或什麼) -> bool:
    料 = 寫.料
    主 = 料.誰(號, '主')
    if 動['原形'] != 'count' or len(主) != 1 or (not (動['位'] and n['位'])):
        return False
    if 料.句[int(動['位']) + len(動['原字']):int(n['位'])].strip().lower() != 'down from':
        return False
    寫.筆.寫('做量', 誰或什麼(寫, 主[0]), _名(寫, 動), _名(寫, 單), 寫.數(n), 角色='持續', 依=(_名(寫, 單),))
    return True
