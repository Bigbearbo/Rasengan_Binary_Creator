# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
_教 = ('行程速率句', '速率時間距離')

def _建跨日歷時(簿, 句號: int, t: int, sh: F, sm: F, eh: F, em: F):
    分 = 簿.物號('min')
    sh名, shm名, sm名, stot名 = (簿.新量名('起時'), 簿.新量名('起時分'), 簿.新量名('起分'), 簿.新量名('起總分'))
    eh名, ehm名, em名, etot名 = (簿.新量名('迄時'), 簿.新量名('迄時分'), 簿.新量名('迄分'), 簿.新量名('迄總分'))
    日數名, 日分名, 跨迄名 = (簿.新量名('跨日數'), 簿.新量名('一日分'), 簿.新量名('跨迄總分'))
    歷分名, 歷時名 = (簿.新量名('歷時分'), 簿.新量名('歷時時'))
    簿.量名[sh名], 簿.量名[shm名], 簿.量名[sm名], 簿.量名[stot名] = (sh, None, sm, None)
    簿.量名[eh名], 簿.量名[ehm名], 簿.量名[em名], 簿.量名[etot名] = (eh, None, em, None)
    簿.量名[日數名], 簿.量名[日分名], 簿.量名[跨迄名] = (F(1), None, None)
    簿.量名[歷分名], 簿.量名[歷時名] = (None, None)
    ids = [f'RT{句號}t{i}' for i in range(1, 9)]
    簿.事實.append(('比較', ids[0], t, shm名, sh名, 分, '倍', F(60)))
    簿.事實.append(('加總', ids[1], t, stot名, [shm名, sm名]))
    簿.事實.append(('比較', ids[2], t, ehm名, eh名, 分, '倍', F(60)))
    簿.事實.append(('加總', ids[3], t, etot名, [ehm名, em名]))
    簿.事實.append(('比較', ids[4], t, 日分名, 日數名, 分, '倍', F(1440)))
    簿.事實.append(('加總', ids[5], t, 跨迄名, [etot名, 日分名]))
    簿.事實.append(('比較', ids[6], t, 跨迄名, stot名, 分, '差', 歷分名))
    簿.事實.append(('比較', ids[7], t, 歷分名, 歷時名, 分, '倍', F(60)))
    量們 = [sh名, shm名, sm名, stot名, eh名, ehm名, em名, etot名, 日數名, 日分名, 跨迄名, 歷分名, 歷時名]
    return (歷時名, ids, 量們)

def 建立行程(讀者, 句號: int, 句: str, 結構: dict):
    import 教材
    import 子表
    型 = 結構['型']
    gd = 結構['gd']
    du = 結構['du']
    問型 = 結構['問型']
    for k in ('d', 'd1', 'd2', 'v', 'v1', 'v2', 'vf', 'vs', 't', 't1', 't2', 'lead', 'tlead'):
        if gd.get(k) is not None and gd[k] <= 0:
            return '【規則守門】距離、速率與時間皆須大於 0'
    if 型 in ('overnight_v', 'overnight_d', 'overnight_time_only'):
        if not (0 <= gd['sh'] <= 23 and 0 <= gd['sm'] <= 59 and (0 <= gd['eh'] <= 23) and (0 <= gd['em'] <= 59)):
            return '【規則守門】時刻超出 24 小時制合法範圍'
    簿 = 讀者.簿
    表 = 子表.取(簿)
    距物 = 簿.物號(du)
    t = 讀者.t + 1
    讀者.t = t
    新增ID = []
    問標 = []
    登量們 = []
    if 型 in ('basic_v_t', 'basic_d_v', 'basic_d_t'):
        d名, t名, v名 = (簿.新量名('距離'), 簿.新量名('時間'), 簿.新量名('速率'))
        簿.量名[d名] = gd.get('d')
        簿.量名[t名] = gd.get('t')
        簿.量名[v名] = gd.get('v')
        id1 = f'RT{句號}b'
        簿.事實.append(('比較', id1, t, d名, t名, 距物, '倍', v名))
        新增ID.append(id1)
        登量們.extend([d名, t名, v名])
        問標.extend([{'問型': 問型['問型_距離'], '量': d名}, {'問型': 問型['問型_時間'], '量': t名}, {'問型': 問型['問型_速率'], '量': v名}])
    elif 型 == 'two_leg_dv':
        d1名, t1名, d2名, t2名 = (簿.新量名('段1距'), 簿.新量名('段1時'), 簿.新量名('段2距'), 簿.新量名('段2時'))
        d總, t總, v均 = (簿.新量名('總距'), 簿.新量名('總時'), 簿.新量名('平均速率'))
        簿.量名[d1名], 簿.量名[t1名] = (gd['d1'], None)
        簿.量名[d2名], 簿.量名[t2名] = (gd['d2'], None)
        簿.量名[d總], 簿.量名[t總], 簿.量名[v均] = (None, None, None)
        ids = [f'RT{句號}1', f'RT{句號}2', f'RT{句號}d', f'RT{句號}t', f'RT{句號}v']
        簿.事實.append(('比較', ids[0], t, d1名, t1名, 距物, '倍', gd['v1']))
        簿.事實.append(('比較', ids[1], t, d2名, t2名, 距物, '倍', gd['v2']))
        簿.事實.append(('加總', ids[2], t, d總, [d1名, d2名]))
        簿.事實.append(('加總', ids[3], t, t總, [t1名, t2名]))
        簿.事實.append(('比較', ids[4], t, d總, t總, 距物, '倍', v均))
        新增ID.extend(ids)
        登量們.extend([d1名, t1名, d2名, t2名, d總, t總, v均])
        問標.extend([{'問型': 問型['問型_速率'], '量': v均}, {'問型': 問型['問型_距離'], '量': d總}, {'問型': 問型['問型_時間'], '量': t總}])
    elif 型 == 'two_leg_dt':
        d1名, t1名, d2名, t2名 = (簿.新量名('段1距'), 簿.新量名('段1時'), 簿.新量名('段2距'), 簿.新量名('段2時'))
        d總, t總, v均 = (簿.新量名('總距'), 簿.新量名('總時'), 簿.新量名('平均速率'))
        簿.量名[d1名], 簿.量名[t1名] = (gd['d1'], gd['t1'])
        簿.量名[d2名], 簿.量名[t2名] = (gd['d2'], gd['t2'])
        簿.量名[d總], 簿.量名[t總], 簿.量名[v均] = (None, None, None)
        ids = [f'RT{句號}d', f'RT{句號}t', f'RT{句號}v']
        簿.事實.append(('加總', ids[0], t, d總, [d1名, d2名]))
        簿.事實.append(('加總', ids[1], t, t總, [t1名, t2名]))
        簿.事實.append(('比較', ids[2], t, d總, t總, 距物, '倍', v均))
        新增ID.extend(ids)
        登量們.extend([d1名, t1名, d2名, t2名, d總, t總, v均])
        問標.extend([{'問型': 問型['問型_速率'], '量': v均}, {'問型': 問型['問型_距離'], '量': d總}, {'問型': 問型['問型_時間'], '量': t總}])
    elif 型 in ('meet_find_t', 'meet_find_d'):
        v1名, v2名, v合 = (簿.新量名('速1'), 簿.新量名('速2'), 簿.新量名('合速'))
        d名, t名 = (簿.新量名('相距'), 簿.新量名('相遇時'))
        簿.量名[v1名], 簿.量名[v2名], 簿.量名[v合] = (gd['v1'], gd['v2'], None)
        簿.量名[d名], 簿.量名[t名] = (gd.get('d'), gd.get('t'))
        id1, id2 = (f'RT{句號}vs', f'RT{句號}m')
        簿.事實.append(('加總', id1, t, v合, [v1名, v2名]))
        簿.事實.append(('比較', id2, t, d名, t名, 距物, '倍', v合))
        新增ID.extend([id1, id2])
        登量們.extend([v1名, v2名, v合, d名, t名])
        問標.extend([{'問型': 問型['問型_時間'], '量': t名}, {'問型': 問型['問型_距離'], '量': d名}])
    elif 型 == 'chase_dist_lead':
        if gd['vf'] <= gd['vs']:
            return '【規則守門】追趕者速率未大於被追者速率，無法追上'
        vf名, vs名, v差 = (簿.新量名('快車速'), 簿.新量名('慢車速'), 簿.新量名('速差'))
        lead名, t名 = (簿.新量名('領先距'), 簿.新量名('追上時'))
        簿.量名[vf名], 簿.量名[vs名], 簿.量名[v差] = (gd['vf'], gd['vs'], None)
        簿.量名[lead名], 簿.量名[t名] = (gd['lead'], None)
        id1, id2 = (f'RT{句號}vd', f'RT{句號}c')
        簿.事實.append(('比較', id1, t, vf名, vs名, 距物, '差', v差))
        簿.事實.append(('比較', id2, t, lead名, t名, 距物, '倍', v差))
        新增ID.extend([id1, id2])
        登量們.extend([vf名, vs名, v差, lead名, t名])
        問標.extend([{'問型': 問型['問型_時間'], '量': t名}])
    elif 型 == 'chase_time_lead':
        if gd['vf'] <= gd['vs']:
            return '【規則守門】追趕者速率未大於被追者速率，無法追上'
        vf名, vs名, v差 = (簿.新量名('快車速'), 簿.新量名('慢車速'), 簿.新量名('速差'))
        tlead名, dlead名, t名 = (簿.新量名('先出時'), 簿.新量名('先出距'), 簿.新量名('追上時'))
        簿.量名[vf名], 簿.量名[vs名], 簿.量名[v差] = (gd['vf'], gd['vs'], None)
        簿.量名[tlead名], 簿.量名[dlead名], 簿.量名[t名] = (gd['tlead'], None, None)
        ids = [f'RT{句號}dl', f'RT{句號}vd', f'RT{句號}c']
        簿.事實.append(('比較', ids[0], t, dlead名, tlead名, 距物, '倍', vs名))
        簿.事實.append(('比較', ids[1], t, vf名, vs名, 距物, '差', v差))
        簿.事實.append(('比較', ids[2], t, dlead名, t名, 距物, '倍', v差))
        新增ID.extend(ids)
        登量們.extend([vf名, vs名, v差, tlead名, dlead名, t名])
        問標.extend([{'問型': 問型['問型_時間'], '量': t名}])
    elif 型 == 'chase_time_p1':
        vs名, tlead名, dlead名 = (簿.新量名('慢車速'), 簿.新量名('先出時'), 簿.新量名('先出距'))
        簿.量名[vs名], 簿.量名[tlead名], 簿.量名[dlead名] = (gd['vs'], gd['tlead'], None)
        id1 = f'RT{句號}dl'
        簿.事實.append(('比較', id1, t, dlead名, tlead名, 距物, '倍', vs名))
        表.記('行程', ('追趕', 'main'), 'vs', vs名, 句號, 物號=距物)
        表.記('行程', ('追趕', 'main'), 'dlead', dlead名, 句號, 物號=距物)
        新增ID.append(id1)
        登量們.extend([vs名, tlead名, dlead名])
    elif 型 == 'chase_time_p2':
        rvs = 表.末('行程', ('追趕', 'main'), 'vs')
        rdl = 表.末('行程', ('追趕', 'main'), 'dlead')
        if not (rvs and rdl):
            return '【規則守門】缺少先出發慢車資訊，無法求追上時間'
        vs名 = rvs['量號']
        if gd['vf'] <= 簿.量名[vs名]:
            return '【規則守門】追趕者速率未大於被追者速率，無法追上'
        vf名, v差, t名 = (簿.新量名('快車速'), 簿.新量名('速差'), 簿.新量名('追上時'))
        簿.量名[vf名], 簿.量名[v差], 簿.量名[t名] = (gd['vf'], None, None)
        id1, id2 = (f'RT{句號}vd', f'RT{句號}c')
        簿.事實.append(('比較', id1, t, vf名, vs名, rvs['物號'], '差', v差))
        簿.事實.append(('比較', id2, t, rdl['量號'], t名, rvs['物號'], '倍', v差))
        新增ID.extend([id1, id2])
        登量們.extend([vf名, v差, t名])
        問標.extend([{'問型': 問型['問型_時間'], '量': t名}])
    elif 型 == 'overnight_v':
        歷時名, tids, t量們 = _建跨日歷時(簿, 句號, t, gd['sh'], gd['sm'], gd['eh'], gd['em'])
        d名 = 簿.新量名('距離')
        簿.量名[d名] = None
        id_d = f'RT{句號}d'
        簿.事實.append(('比較', id_d, t, d名, 歷時名, 距物, '倍', gd['v']))
        新增ID.extend(tids + [id_d])
        登量們.extend(t量們 + [d名])
        問標.extend([{'問型': 問型['問型_距離'], '量': d名}, {'問型': 問型['問型_時間'], '量': 歷時名}])
    elif 型 == 'overnight_d':
        歷時名, tids, t量們 = _建跨日歷時(簿, 句號, t, gd['sh'], gd['sm'], gd['eh'], gd['em'])
        d名, v名 = (簿.新量名('距離'), 簿.新量名('平均速率'))
        簿.量名[d名], 簿.量名[v名] = (gd['d'], None)
        id_v = f'RT{句號}v'
        簿.事實.append(('比較', id_v, t, d名, 歷時名, 距物, '倍', v名))
        新增ID.extend(tids + [id_v])
        登量們.extend(t量們 + [d名, v名])
        問標.extend([{'問型': 問型['問型_速率'], '量': v名}, {'問型': 問型['問型_時間'], '量': 歷時名}])
    elif 型 == 'overnight_time_only':
        歷時名, tids, t量們 = _建跨日歷時(簿, 句號, t, gd['sh'], gd['sm'], gd['eh'], gd['em'])
        新增ID.extend(tids)
        登量們.extend(t量們)
        問標.extend([{'問型': 問型['問型_時間'], '量': 歷時名}])
    else:
        return '不歸'
    if 登量們:
        for idx, x in enumerate(結構.get('數們') or []):
            target = 登量們[idx] if idx < len(登量們) else 登量們[-1]
            讀者.登記(句號, x, target, '*', du, '行程數', f'RT{句號}.{idx}')
    for ID in 新增ID:
        簿.行角色.setdefault(ID, '角色=速率時間距離')
        教材.註(簿, ID, *_教)
    if 問標:
        讀者.教材問標 = getattr(讀者, '教材問標', []) + 問標
    return None
