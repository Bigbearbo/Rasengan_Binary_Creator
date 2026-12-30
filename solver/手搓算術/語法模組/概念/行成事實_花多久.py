# -*- coding: utf-8 -*-
from __future__ import annotations
from 基本 import 查

def _名(寫, d):
    return 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字']))

def _幾個(料, 號):
    們 = [n for n in 料.數 if n['跟'] == 號 and n['怎麼跟'] == '幾個']
    return 們[0] if len(們) == 1 else None

def _花的(料):
    有 = [(k, x, n) for k, v in 料.動.items() if v['原形'] in 查.用處的字('花時間的動作') and v['情形'] in ('發生', '還沒', '能', '必須') for x in (*料.誰(k, '受'), *料.誰(k, '久')) if 料.詞.get(x, {}).get('型別') == '時間' for n in [_幾個(料, x)] if n]
    return 有[0] if len(有) == 1 else None

def _裡面的(料, 物):
    內 = [x for x in 料.誰(物, '內') if x in 料.詞 and _幾個(料, x)]
    return 內[0] if len(內) == 1 and (n := _幾個(料, 物)) and 查.數是(n, '一個') else 物

def _連著好幾件(寫, 誰或什麼) -> bool:
    料 = 寫.料
    花 = [(k, x, n) for k, v in sorted(料.動.items(), key=lambda t: int(t[1]['位'])) if v['原形'] in 查.用處的字('花時間的動作') and v['情形'] == '發生' for x in (*料.誰(k, '受'), *料.誰(k, '久')) if 料.詞.get(x, {}).get('型別') == '時間' for n in [_幾個(料, x)] if n and n['值'] != 'x']
    if len(花) < 2 or len({k for k, _, _ in 花}) != len(花) or [n for n in 料.數 if not 查.數是(n, '一個') and all((n is not m for _, _, m in 花))]:
        return False
    起, 件們 = (0, [])
    for k, x, n in 花:
        止 = int(料.動[k]['位'])
        做 = [(int(d['位']), d.get('原字') or d.get('修')) for d in (*料.動.values(), *料.詞.values(), *料.修) if d['位'] and 起 <= int(d['位']) < 止 and str(d.get('原字') or d.get('修')).lower().endswith('ing')]
        if not 做:
            return False
        件們.append((min(做), k, x, n))
        起 = int(料.詞[x]['位'])
    for (位, 字), k, x, n in 件們:
        收 = [y for y in (*料.誰(k, '到'), *料.誰(k, '受')) if y != x and y in {**料.詞, **料.代}]
        動 = 寫.筆.名(位, 位 + len(字))
        寫.筆.寫('做量', 誰或什麼(寫, 收[0]) if len(收) == 1 else '無', 動.字, 料.詞[x]['原字'], 寫.數(n), 角色='做', 依=(動, _名(寫, 料.詞[x])))
        寫.筆.用到('動作', 位, int(料.動[k]['位']) + len(料.動[k]['原字']))
    return True

def _一共花多久(寫) -> bool:
    料 = 寫.料
    花 = _花的(料)
    if not 花 or 花[2]['值'] != 'x' or len(料.動) != 1 or (len((主 := 料.誰(花[0], '主'))) != 1):
        return False
    d = {**料.詞, **料.代}.get(主[0])
    n = _幾個(料, 主[0])
    共 = any((r['角色'] == '共' for r in 料.角))
    全 = d and d['原字'].lower() in 查.用處的字('每一件都算')
    if not (全 or (共 and (d and d['原字'].lower() == 'they' or (n and n['原字'].lower() == 'both')))):
        return False
    動 = _名(寫, 料.動[花[0]])
    寫.筆.寫('做量', '無', 動.字, 料.詞[花[1]]['原字'], 寫.數(花[2]), 角色='做·合計', 依=(動, _名(寫, 料.詞[花[1]])))
    寫.筆.用到('每一件', int(d['位']), int(d['位']) + len(d['原字']))
    寫.筆.用到('動作', int(料.動[花[0]]['位']), 動.位 + len(動.字))
    for r in 料.角:
        if r['角色'] == '共' and r['誰'] in 料.字:
            寫.筆.用到('合計', int(料.字[r['誰']]['位']), int(料.字[r['誰']]['位']) + len(料.字[r['誰']]['原字']))
    if n:
        寫.筆.用到('每一件', int(n['位']), int(n['位']) + len(n['原字']))
    return True

def 讀(寫, 誰或什麼) -> bool:
    料 = 寫.料
    if _一共花多久(寫):
        return True
    if not any((r['角色'] in ('比', '剩') for r in 料.角)) and _連著好幾件(寫, 誰或什麼):
        return True
    if not (花 := _花的(料)) or 料.誰(花[0], '每') or any((r['角色'] in ('比', '剩') for r in 料.角)):
        return False
    號, 時, 多久 = 花
    別動 = [k for k in 料.動 if k != 號]
    主 = [x for x in 料.誰(號, '主') if x not in 別動 and (x not in 料.代 or 料.代[x]['原字'].lower() != 'it')]
    if len(別動) > 1 or len(主) > 1 or any((x in 料.代 or x not in 料.詞 for x in 主)):
        return False
    做 = 別動[0] if 別動 else None
    假動 = None
    if 做 is None:
        if 主 and 料.動[號]['情形'] == '還沒' and (_幾個(料, 主[0]) is None):
            寫.筆.寫('做量', 誰或什麼(寫, 主[0]), 料.動[號]['原字'], 料.詞[時]['原字'], 寫.數(多久), 角色='持續', 依=(_名(寫, 料.動[號]), _名(寫, 料.詞[時])))
            寫.用字(('will',), '以後')
            return True
        if not 主 or not (n := _幾個(料, 主[0])) or (查.數是(n, '一個') and n['原字'].lower() != 'one'):
            return False
        import 詞形
        到們 = [x for x in 料.誰(號, '到') if x in 料.詞 and int(料.詞[x]['位']) > int(料.詞[時]['位']) and (not _幾個(料, x)) and 料.句[:int(料.詞[x]['位'])].lower().endswith(' to ') and 詞形.動詞變化(料.詞[x]['原字'].lower())]
        if 查.數是(n, '每一個') and len(到們) == 1:
            假動 = 到們[0]
        做, 物們 = (號, 主)
    elif 主 and 料.詞[主[0]]['型別'] not in ('人', '一群人', '組織') and (not 料.誰(做, '受')):
        物們 = 主
        if not int(料.動[號]['位']) < int(料.動[做]['位']) or not _幾個(料, 主[0]):
            return False
    elif not 主 and (not (料.誰(做, '主') and 料.誰(做, '主') != ['空'])):
        物們 = [_裡面的(料, x) for x in 料.誰(做, '受') if x in 料.詞]
        後面 = int(料.動[做]['位']) > int(料.動[號]['位'])
        if any((料.詞[x]['型別'] in ('人', '一群人') for x in 物們)) or (後面 and (not 物們)):
            return False
        不是人 = [x for x in 料.誰(號, '受') if x != 時 and 料.詞.get(x, {}).get('型別') not in (None, '人', '一群人')]
        if 後面 and len(物們) == 1 and (物們 == 料.誰(做, '受')) and _幾個(料, 物們[0]) and (not 不是人):
            return False
    else:
        return False
    收 = [x for x in (*料.誰(號, '到'), *料.誰(號, '受')) if x not in (時, 假動) and x in {**料.詞, **料.代}]
    誰 = 誰或什麼(寫, 收[0]) if len(收) == 1 else '無'
    動, 單 = (_名(寫, 料.詞[假動] if 假動 else 料.動[做]), _名(寫, 料.詞[時]))
    if len(收) > 1:
        return False
    合 = '·合計' if 多久['值'] == 'x' and any((r['角色'] == '共' for r in 料.角)) else ''
    事 = '' if any((_幾個(料, x) for x in 物們)) else ''.join((f"·事{料.詞[x]['原字'].lower()}" for x in 物們))
    寫.筆.寫('做量', 誰, 動.字, 單.字, 寫.數(多久), 角色='做' + 合 + 事, 依=(動, 單, *(_名(寫, 料.詞[x]) for x in 物們)))
    for x in 物們:
        寫.筆.用到('做的東西', *料.起迄(x))
        if (n := _幾個(料, x)):
            值 = 寫.筆.空('數', int(n['位']), n['原字']) if 查.數是(n, '每一個') else 寫.數(n)
            寫.筆.寫('做量', 誰, 動.字, 料.詞[x]['原字'], 值, 角色='做', 依=(動, _名(寫, 料.詞[x]), 單))
    for x in 料.誰(做, '受'):
        if x in 料.詞:
            寫.筆.用到('做的東西', *料.起迄(x))
    for v in 料.動.values():
        寫.筆.用到('動作', int(v['位']), int(v['位']) + len(v['原字']))
    if 假動:
        寫.筆.用到('動作', int(料.詞[假動]['位']), int(料.詞[假動]['位']) + len(料.詞[假動]['原字']))
    for x in 料.誰(號, '主'):
        if x in 料.代:
            寫.筆.用到('帶頭的', int(料.代[x]['位']), int(料.代[x]['位']) + len(料.代[x]['原字']))
    for m in 料.修:
        if m['號'] == 做 and m['位']:
            寫.筆.用到('動作', int(m['位']), int(m['位']) + len(m['修']))
    if 物們 == 主 and any((查.數是(n, '每一個') for n in 料.數)):
        寫.每過 = True
    for n in 料.數:
        if 查.數是(n, '一個') or 查.數是(n, '每一個'):
            寫.用過.add(int(n['位']))
    if (剩 := [n['原字'] for n in 料.數 if int(n['位']) not in 寫.用過]):
        寫.筆.不懂(剩[0])
    return True
