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

def _詞網有(字: str, 詞性: str, 集: set) -> bool:
    from 詞網帳 import wn
    return any((h.name() in 集 for s in wn.synsets(字.lower(), 詞性)[:2] for 路 in s.hypernym_paths() for h in 路))

def _早晚結束(寫, 誰或什麼) -> bool:
    from 讀者寫行 import 數字
    料 = 寫.料
    完們 = [v for v in 料.動.values() if _詞網有(v['原形'], 'v', {'end.v.01', 'end.v.02'})]
    if len(完們) != 1:
        return False
    完 = 完們[0]
    修們 = [m for m in 料.修 if m['號'] == 完['號'] and m['位']]
    方向 = [(-1 if _詞網有(m['修'], 'r', {'early.r.02'}) else 1 if _詞網有(m['修'], 'r', {'late.r.01'}) else 0, m) for m in 修們]
    方向 = [(正, m) for 正, m in 方向 if 正]
    主們 = [x for x in 料.誰(完['號'], '主') if x in 料.詞]
    差時 = [x for x in 料.誰(完['號'], '量') if x in 料.詞 and 料.詞[x]['型別'] == '時間']
    if len(方向) != 1 or len(主們) != 1 or len(差時) != 1:
        return False
    正, 方向修 = 方向[0]
    誰號, 時二號 = (主們[0], 差時[0])
    排們 = [v for v in 料.動.values() if v['號'] != 完['號'] and int(v['位']) < int(完['位']) and (誰號 in 料.誰(v['號'], '受')) and _詞網有(v['原形'], 'v', {'plan.v.02', 'plan.v.01', 'expect.v.01'})]
    時一們 = [c for c in 料.詞.values() if c['型別'] == '時間' and c['號'] != 時二號 and (int(c['位']) < int(完['位']))]
    if len(排們) != 1 or len(時一們) != 1:
        return False
    排, 時一, 時二 = (排們[0], 時一們[0], 料.詞[時二號])
    數一, 數二 = (_幾個(料, 時一['號']), _幾個(料, 時二['號']))
    if not 數一 or not 數二 or 數一['值'] == 'x' or (數二['值'] == 'x'):
        return False
    久動 = next((v for v in 料.動.values() if int(排['位']) < int(v['位']) < int(完['位']) and '持續多久' in 查.字的用處(v['原形'])), None)
    久修 = next((m for m in 料.修 if m['號'] == 時一['號'] and m['位'] and ('持續多久' in 查.字的用處(m['修'].lower()))), None)
    if not 久動 and (not 久修):
        return False
    誰 = 誰或什麼(寫, 誰號)
    排名, 完名 = (_名(寫, 排), _名(寫, 完))
    時一名, 時二名 = (_名(寫, 時一), _名(寫, 時二))
    久字 = 久動['原字'] if 久動 else 久修['修']
    久名 = _名(寫, 久動) if 久動 else 寫.筆.名(int(久修['位']), int(久修['位']) + len(久修['修']))
    寫.筆.寫('做量', 誰, 排['原字'], 時一名.字, 寫.數(數一), 角色='做', 依=(排名, 時一名))
    寫.用過.add(int(數二['位']))
    差值 = 數字(int(數二['位']), 數二['原字'], ('-' if 正 < 0 else '') + 數二['值'])
    寫.筆.寫('比做量', 誰, 久字, 誰, 時二名.字, '差', 差值, 角色='比', 性質={'事': 排名}, 依=(久名, 完名, 時二名))
    寫.筆.用到('早晚結束', int(方向修['位']), int(方向修['位']) + len(方向修['修']))
    for v in 料.動.values():
        寫.筆.用到('動作', int(v['位']), int(v['位']) + len(v['原字']))
    if 久修:
        寫.筆.用到('動作', int(久修['位']), int(久修['位']) + len(久修['修']))
    for n in 料.數:
        if 查.數是(n, '一個'):
            寫.用過.add(int(n['位']))
    if (剩 := [n['原字'] for n in 料.數 if int(n['位']) not in 寫.用過]):
        寫.筆.不懂(剩[0])
    return True

def _月號(字: str) -> int:
    import calendar
    w = str(字).strip().lower()
    return next((i for i in range(1, 13) if calendar.month_name[i].lower() == w), 0)

def _日期起迄(寫, 誰或什麼) -> bool:
    from 概念.從到 import 字 as 從到字
    料 = 寫.料
    主線動 = [x for x, v in 料.動.items() if v['原形'].lower() not in ('include', 'count') or v['原字'].lower() not in ('including', 'counting')]
    if len(主線動) != 1 or any((r['角色'] in ('比', '剩') for r in 料.角)):
        return False
    k = 主線動[0]
    副動 = [v for x, v in 料.動.items() if x != k]
    起角 = [r for r in 料.角 if r['號'] == k and r['角色'] == '時' and (r['依據'] == 'from') and (r['誰'] in 料.詞) and _月號(料.詞[r['誰']]['原形'])]
    止角 = [r for r in 料.角 if r['號'] == k and r['角色'] == '時' and (r['依據'] in ('through', 'to')) and (r['誰'] in 料.詞) and _月號(料.詞[r['誰']]['原形'])]
    if len(起角) != 1 or len(止角) != 1:
        return False
    t1, t2 = (起角[0]['誰'], 止角[0]['誰'])
    n1 = [n for n in 料.數 if n['跟'] == t1 and n['怎麼跟'] == '編號' and n['值'].isdigit()]
    n2 = [n for n in 料.數 if n['跟'] == t2 and n['怎麼跟'] == '編號' and n['值'].isdigit()]
    if len(n1) != 1 or len(n2) != 1:
        return False
    if [n for n in 料.數 if n not in (n1[0], n2[0]) and (not 查.數是(n, '一個')) and (not any((int(n['位']) >= int(v['位']) and n['值'].lower() == 'both' for v in 副動)))]:
        return False
    含頭尾 = 止角[0]['依據'] == 'through' or any((w in 料.句.lower() for w in 從到字()['頭尾都算']))
    if not 含頭尾:
        寫.筆.不懂(n2[0]['原字'])
        return True
    受 = [x for x in 料.誰(k, '受') if x in 料.詞]
    主 = [x for x in 料.誰(k, '主') if x in 料.詞]
    物 = 受[0] if len(受) == 1 else 主[0] if len(主) == 1 else None
    if 物 is None:
        return False
    附 = [d for v in 副動 for 堆 in (料.動.values(), 料.字.values(), 料.詞.values(), 料.數, 料.修) for d in 堆 if str(d['位']).isdigit() and int(d['位']) >= int(v['位'])]
    附依 = tuple((_名(寫, {'原字': d.get('原字') or d['修'], '位': int(d['位'])}) for d in 附))
    誰, 動名 = (誰或什麼(寫, 物), _名(寫, 料.動[k]))
    寫.筆.寫('事刻', 誰, 動名.字, '起', 寫.數(n1[0]), 料.詞[t1]['原字'], 角色='日期起', 依=(動名, _名(寫, 料.詞[t1]), _名(寫, n1[0])))
    寫.筆.寫('事刻', 誰, 動名.字, '止', 寫.數(n2[0]), 料.詞[t2]['原字'], 角色='日期止·含頭尾', 依=(動名, _名(寫, 料.詞[t2]), _名(寫, n2[0]), *附依))
    寫.筆.用到('動作', int(料.動[k]['位']), int(料.動[k]['位']) + len(料.動[k]['原字']))
    for x in 主:
        if x != 物:
            寫.筆.用到('誰', *料.起迄(x))
    寫.用字(('from', 'through', 'to'), '時間')
    for x in (t1, t2):
        寫.筆.用到('時間', *料.起迄(x))
    for n in (n1[0], n2[0]):
        寫.用過.add(int(n['位']))
        寫.筆.用到('時間', int(n['位']), int(n['位']) + len(n['原字']))
    for n in 料.數:
        if 查.數是(n, '一個'):
            寫.用過.add(int(n['位']))
    for z in 料.字.values():
        if z['原形'].lower() in 從到字()['頭尾都算']:
            寫.筆.用到('含頭尾', int(z['位']), int(z['位']) + len(z['原字']))
    for d in 附:
        寫.筆.用到('含頭尾', int(d['位']), int(d['位']) + len(d.get('原字') or d['修']))
    return True

def _花時間做(寫, 誰或什麼) -> bool:
    料 = 寫.料
    if len(料.動) != 2 or any((r['角色'] in ('比', '剩') for r in 料.角)):
        return False
    花們 = [(k, x, n) for k, v in 料.動.items() if v['原形'] in 查.用處的字('花掉時間的動作') and v['情形'] in ('發生', '還沒', '能', '必須') for x in (*料.誰(k, '受'), *料.誰(k, '久')) if 料.詞.get(x, {}).get('型別') == '時間' for n in [_幾個(料, x)] if n]
    if len(花們) != 1:
        return False
    花號, 時, 多久 = 花們[0]
    做號 = next((k for k in 料.動 if k != 花號))
    做動 = 料.動[做號]
    主 = [x for x in 料.誰(花號, '主') if x in {**料.詞, **料.代}]
    受 = [x for x in 料.誰(做號, '受') if x in 料.詞 and 料.詞[x]['型別'] not in ('時間', '錢')]
    if len(主) != 1 or len(受) != 1 or (not 做動['原字'].lower().endswith('ing')) or (int(做動['位']) <= int(料.詞[時]['位'])) or (料.類.get(做號) not in ('做出', '做', '不明', None)):
        return False
    物 = 受[0]
    幾 = _幾個(料, 物)
    if not 幾 or any((r['號'] == 做號 and r['角色'] in ('到', '從', '每') for r in 料.角)):
        return False
    誰, 動, 單, 物名 = (誰或什麼(寫, 主[0]), _名(寫, 做動), _名(寫, 料.詞[時]), _名(寫, 料.詞[物]))
    值 = 寫.筆.空('數', int(幾['位']), 幾['原字']) if 查.數是(幾, '每一個') else 寫.數(幾)
    寫.筆.寫('做量', 誰, 動.字, 單.字, 寫.數(多久), 角色='做', 依=(動, 單, 物名))
    寫.筆.寫('做量', 誰, 動.字, 料.詞[物]['原字'], 值, 角色='做', 依=(動, 物名, 單))
    寫.筆.用到('做的東西', *料.起迄(物))
    for v in 料.動.values():
        寫.筆.用到('動作', int(v['位']), int(v['位']) + len(v['原字']))
    for n in 料.數:
        if 查.數是(n, '一個') or 查.數是(n, '每一個'):
            寫.用過.add(int(n['位']))
    if 查.數是(幾, '每一個'):
        寫.每過 = True
    if (剩 := [n['原字'] for n in 料.數 if int(n['位']) not in 寫.用過]):
        寫.筆.不懂(剩[0])
    return True

def 讀(寫, 誰或什麼) -> bool:
    料 = 寫.料
    if _花時間做(寫, 誰或什麼):
        return True
    if _日期起迄(寫, 誰或什麼):
        return True
    if _一共花多久(寫):
        return True
    if _早晚結束(寫, 誰或什麼):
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
    假動, 那裡 = (None, [])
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
        那裡 = [d for d in 料.字.values() if d['原字'].lower() == 'there' and 0 <= int(d['位']) - int(料.動[做]['位']) - len(料.動[做]['原字']) <= 1]
        if any((料.詞[x]['型別'] in ('人', '一群人') for x in 物們)) or (後面 and (not 物們) and (not 那裡 or 料.類.get(做) != '移動' or ' and back' in 料.句)):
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
    for d in 那裡 if not 物們 else ():
        事 = '·事there'
        寫.筆.用到('做的東西', int(d['位']), int(d['位']) + len(d['原字']))
    寫.筆.寫('做量', 誰, 動.字, 單.字, 寫.數(多久), 角色='做' + 合 + 事, 依=(動, 單, *(_名(寫, 料.詞[x]) for x in 物們)))
    for x in 物們:
        寫.筆.用到('做的東西', *料.起迄(x))
        if (n := _幾個(料, x)):
            值 = 寫.筆.空('數', int(n['位']), n['原字']) if 查.數是(n, '每一個') else 寫.數(n)
            寫.筆.寫('做量', 誰, 動.字, 料.詞[x]['原字'], 值, 角色='做', 依=(動, _名(寫, 料.詞[x]), 單))
    for x in 料.誰(做, '受'):
        if x in 料.詞:
            寫.筆.用到('做的東西', *料.起迄(x))
    if (工 := [x for x in 料.誰(時, '內') if x in 料.詞 and 料.詞[x]['原形'] == 'work']) and 多久['值'] != 'x':
        寫.筆.用到('做的東西', *料.起迄(工[0]))
        寫.用字(('of',), '做的東西')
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
