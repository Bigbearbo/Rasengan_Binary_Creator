# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
_教 = ('聯立條件句', '二元一次聯立')
_貨幣詞對照 = {'dollars': ['dollar', 'dollars'], 'cents': ['cent', 'cents'], 'euros': ['euro', 'euros'], 'pounds': ['pound', 'pounds']}

def _項正則(問型: dict, 詞: str) -> list[str]:
    樣板 = 問型.get('問型_項樣板') or '(?i)\\b{詞}s?\\b'
    return [樣板.replace('{詞}', re.escape(詞))]

def _檢問句異幣(讀者, 單位: str) -> str | None:
    異詞 = [w for k, ws in _貨幣詞對照.items() if k != 單位 for w in ws]
    if not 異詞:
        return None
    異正 = re.compile('(?i)\\b(?:in|how\\s+many)\\s+(?:' + '|'.join((re.escape(w) for w in 異詞)) + ')\\b')
    for 句 in getattr(讀者, '句們', None) or []:
        if 句.strip().endswith('?') and 異正.search(句):
            return f'【規則守門】問句要求其他貨幣單位，與題幹單位（{單位}）不一致'
    return None

def _更新線性品項問標(讀者, 表, 問型: dict):
    標們 = [項 for 項 in getattr(讀者, '教材問標', None) or [] if 項.get('源') != '二元一次聯立_品項']
    for r in 表.查('二元聯立', None, '品項單價'):
        標們.append({'源': '二元一次聯立_品項', '問型': _項正則(問型, r['實體鍵'][1]), '量': r['量號']})
    讀者.教材問標 = 標們

def 建立聯立(讀者, 句號: int, 句: str, 結構: dict):
    import 教材
    import 子表
    型 = 結構['型']
    gd = 結構['gd']
    問型 = 結構['問型']
    for k in ('k', 'n', 'tot', 'c1', 'c2', 'a1', 'b1', 'a2', 'b2', 'v'):
        if gd.get(k) is not None and gd[k] <= 0:
            return '【規則守門】聯立題的倍率、數量與單價皆須大於 0'
    簿 = 讀者.簿
    表 = 子表.取(簿)
    t = 讀者.t + 1
    讀者.t = t
    新增ID = []
    問標 = []
    登量們 = []
    if 型 == 'sum_and_diff':
        物 = 簿.物號('number')
        x名, y名, s名 = (簿.新量名('大數'), 簿.新量名('小數'), 簿.新量名('兩數和'))
        簿.量名[x名] = None
        簿.量名[y名] = None
        簿.量名[s名] = gd['s_val']
        id1, id2 = (f'SY{句號}s', f'SY{句號}d')
        簿.事實.append(('加總', id1, t, s名, [x名, y名]))
        簿.事實.append(('比較', id2, t, x名, y名, 物, '差', gd['d_val']))
        新增ID.extend([id1, id2])
        登量們.extend([x名, y名, s名])
        問標.extend([{'問型': 問型['問型_大數'], '量': x名}, {'問型': 問型['問型_小數'], '量': y名}])
    elif 型 == 'sum_and_mult':
        物 = 簿.物號('number')
        x名, y名, s名 = (簿.新量名('大數'), 簿.新量名('小數'), 簿.新量名('兩數和'))
        簿.量名[x名] = None
        簿.量名[y名] = None
        簿.量名[s名] = gd['s_val']
        id1, id2 = (f'SY{句號}s', f'SY{句號}m')
        簿.事實.append(('加總', id1, t, s名, [x名, y名]))
        簿.事實.append(('比較', id2, t, x名, y名, 物, '倍', gd['k']))
        新增ID.extend([id1, id2])
        登量們.extend([x名, y名, s名])
        問標.extend([{'問型': 問型['問型_大數'], '量': x名}, {'問型': 問型['問型_小數'], '量': y名}])
    elif 型 == 'diff_and_mult':
        if gd['k'] == F(1):
            return '【規則守門】倍數為 1 時兩數相等，與正差值矛盾'
        物 = 簿.物號('number')
        x名, y名 = (簿.新量名('大數'), 簿.新量名('小數'))
        簿.量名[x名] = None
        簿.量名[y名] = None
        id1, id2 = (f'SY{句號}d', f'SY{句號}m')
        簿.事實.append(('比較', id1, t, x名, y名, 物, '差', gd['d_val']))
        簿.事實.append(('比較', id2, t, x名, y名, 物, '倍', gd['k']))
        新增ID.extend([id1, id2])
        登量們.extend([x名, y名])
        問標.extend([{'問型': 問型['問型_大數'], '量': x名}, {'問型': 問型['問型_小數'], '量': y名}])
    elif 型 == 'sum_only_part':
        物 = 簿.物號('number')
        x名, y名, s名 = (簿.新量名('大數'), 簿.新量名('小數'), 簿.新量名('兩數和'))
        簿.量名[x名] = None
        簿.量名[y名] = None
        簿.量名[s名] = gd['s_val']
        id1 = f'SY{句號}s'
        簿.事實.append(('加總', id1, t, s名, [x名, y名]))
        表.記('二元聯立', ('兩數', 'main'), 'x', x名, 句號, 物號=物)
        表.記('二元聯立', ('兩數', 'main'), 'y', y名, 句號, 物號=物)
        新增ID.append(id1)
        登量們.extend([x名, y名, s名])
        問標.extend([{'問型': 問型['問型_大數'], '量': x名}, {'問型': 問型['問型_小數'], '量': y名}])
    elif 型 == 'diff_only_part':
        rx = 表.末('二元聯立', ('兩數', 'main'), 'x')
        ry = 表.末('二元聯立', ('兩數', 'main'), 'y')
        if not (rx and ry):
            物 = 簿.物號('number')
            x名, y名 = (簿.新量名('大數'), 簿.新量名('小數'))
            簿.量名[x名] = None
            簿.量名[y名] = None
            id1 = f'SY{句號}d'
            簿.事實.append(('比較', id1, t, x名, y名, 物, '差', gd['d_val']))
            表.記('二元聯立', ('兩數', 'main'), 'x', x名, 句號, 物號=物)
            表.記('二元聯立', ('兩數', 'main'), 'y', y名, 句號, 物號=物)
            新增ID.append(id1)
            登量們.extend([x名, y名])
            問標.extend([{'問型': 問型['問型_大數'], '量': x名}, {'問型': 問型['問型_小數'], '量': y名}])
        else:
            id2 = f'SY{句號}d'
            簿.事實.append(('比較', id2, t, rx['量號'], ry['量號'], rx['物號'], '差', gd['d_val']))
            新增ID.append(id2)
    elif 型 == 'mult_only_part':
        rx = 表.末('二元聯立', ('兩數', 'main'), 'x')
        ry = 表.末('二元聯立', ('兩數', 'main'), 'y')
        if not (rx and ry):
            return '【規則守門】僅給兩數倍數、缺少總和或差值條件，無法唯一決定兩數'
        id2 = f'SY{句號}m'
        簿.事實.append(('比較', id2, t, rx['量號'], ry['量號'], rx['物號'], '倍', gd['k']))
        新增ID.append(id2)
    elif 型 == 'three_chain':
        物 = 簿.物號('number')
        a名, b名, c名, s名 = (簿.新量名('第一數'), 簿.新量名('第二數'), 簿.新量名('第三數'), 簿.新量名('三數和'))
        簿.量名[a名] = None
        簿.量名[b名] = None
        簿.量名[c名] = None
        簿.量名[s名] = gd['s_val']
        id1, id2, id3 = (f'SY{句號}s', f'SY{句號}m', f'SY{句號}d')
        簿.事實.append(('加總', id1, t, s名, [a名, b名, c名]))
        簿.事實.append(('比較', id2, t, b名, a名, 物, '倍', gd['k']))
        簿.事實.append(('比較', id3, t, c名, b名, 物, '差', gd['d_val']))
        新增ID.extend([id1, id2, id3])
        登量們.extend([a名, b名, c名, s名])
        問標.extend([{'問型': 問型['問型_第一'], '量': a名}, {'問型': 問型['問型_第二'], '量': b名}, {'問型': 問型['問型_第三'], '量': c名}])
    elif 型 == 'three_chain_p1':
        物 = 簿.物號('number')
        a名, b名, c名, s名 = (簿.新量名('第一數'), 簿.新量名('第二數'), 簿.新量名('第三數'), 簿.新量名('三數和'))
        簿.量名[a名] = None
        簿.量名[b名] = None
        簿.量名[c名] = None
        簿.量名[s名] = gd['s_val']
        id1, id2 = (f'SY{句號}s', f'SY{句號}m')
        簿.事實.append(('加總', id1, t, s名, [a名, b名, c名]))
        簿.事實.append(('比較', id2, t, b名, a名, 物, '倍', gd['k']))
        表.記('二元聯立', ('三數', 'main'), 'a', a名, 句號, 物號=物)
        表.記('二元聯立', ('三數', 'main'), 'b', b名, 句號, 物號=物)
        表.記('二元聯立', ('三數', 'main'), 'c', c名, 句號, 物號=物)
        新增ID.extend([id1, id2])
        登量們.extend([a名, b名, c名, s名])
        問標.extend([{'問型': 問型['問型_第一'], '量': a名}, {'問型': 問型['問型_第二'], '量': b名}, {'問型': 問型['問型_第三'], '量': c名}])
    elif 型 == 'three_chain_p2':
        rb = 表.末('二元聯立', ('三數', 'main'), 'b')
        rc = 表.末('二元聯立', ('三數', 'main'), 'c')
        if not (rb and rc):
            return '【規則守門】缺少前三數總和與第一二數關係，無法建構三數聯立'
        id3 = f'SY{句號}d'
        簿.事實.append(('比較', id3, t, rc['量號'], rb['量號'], rb['物號'], '差', gd['d_val']))
        新增ID.append(id3)
    elif 型 == 'ticket_mix_single':
        幣 = 簿.物號('dollar')
        x名, y名 = (簿.新量名(gd['t1']), 簿.新量名(gd['t2']))
        n名, tot名 = (簿.新量名('總張數'), 簿.新量名('總金額'))
        e1名, e2名 = (簿.新量名('甲金額'), 簿.新量名('乙金額'))
        簿.量名[x名] = None
        簿.量名[y名] = None
        簿.量名[n名] = gd['n']
        簿.量名[tot名] = gd['tot']
        簿.量名[e1名] = None
        簿.量名[e2名] = None
        id1, id2, id3, id4 = (f'SY{句號}n', f'SY{句號}e1', f'SY{句號}e2', f'SY{句號}t')
        簿.事實.append(('加總', id1, t, n名, [x名, y名]))
        簿.事實.append(('比較', id2, t, e1名, x名, 幣, '倍', gd['c1']))
        簿.事實.append(('比較', id3, t, e2名, y名, 幣, '倍', gd['c2']))
        簿.事實.append(('加總', id4, t, tot名, [e1名, e2名]))
        新增ID.extend([id1, id2, id3, id4])
        登量們.extend([x名, y名, n名, tot名, e1名, e2名])
        問標.extend([{'問型': _項正則(問型, gd['t1']), '量': x名}, {'問型': _項正則(問型, gd['t2']), '量': y名}])
    elif 型 == 'ticket_mix_s1':
        n名, tot名 = (簿.新量名('總張數'), 簿.新量名('總金額'))
        簿.量名[n名] = gd['n']
        簿.量名[tot名] = gd['tot']
        表.記('二元聯立', ('票', 'main'), 'n名', n名, 句號)
        表.記('二元聯立', ('票', 'main'), 'tot名', tot名, 句號)
        登量們.extend([n名, tot名])
    elif 型 == 'ticket_missing_tot':
        全題 = ' '.join(getattr(讀者, '句們', None) or [])
        if re.search('(?i)(?:\\b(?:collected|earned|made|raised|received|total(?:ed|ing)?|spent|paid)\\b[^.?]*\\b\\d+(?:\\.\\d+)?\\s*(?:dollars?|cents?)\\b|\\$\\d+)', 全題):
            return '不歸：後文另有總金額，交主線處理'
        return '【規則守門】僅給總票數、缺少總金額，無法唯一決定各票種張數'
    elif 型 == 'ticket_mix_s2':
        rn = 表.末('二元聯立', ('票', 'main'), 'n名')
        rtot = 表.末('二元聯立', ('票', 'main'), 'tot名')
        if not (rn and rtot):
            return '【規則守門】僅給各票種單價、缺少總張數與總金額，無法聯立求解'
        幣 = 簿.物號('dollar')
        x名, y名 = (簿.新量名(gd['t1']), 簿.新量名(gd['t2']))
        e1名, e2名 = (簿.新量名('甲金額'), 簿.新量名('乙金額'))
        簿.量名[x名] = None
        簿.量名[y名] = None
        簿.量名[e1名] = None
        簿.量名[e2名] = None
        id1, id2, id3, id4 = (f'SY{句號}n', f'SY{句號}e1', f'SY{句號}e2', f'SY{句號}t')
        簿.事實.append(('加總', id1, t, rn['量號'], [x名, y名]))
        簿.事實.append(('比較', id2, t, e1名, x名, 幣, '倍', gd['c1']))
        簿.事實.append(('比較', id3, t, e2名, y名, 幣, '倍', gd['c2']))
        簿.事實.append(('加總', id4, t, rtot['量號'], [e1名, e2名]))
        新增ID.extend([id1, id2, id3, id4])
        登量們.extend([x名, y名, e1名, e2名])
        問標.extend([{'問型': _項正則(問型, gd['t1']), '量': x名}, {'問型': _項正則(問型, gd['t2']), '量': y名}])
    elif 型 == 'ticket_mix_s2_one':
        rn = 表.末('二元聯立', ('票', 'main'), 'n名')
        rtot = 表.末('二元聯立', ('票', 'main'), 'tot名')
        if not (rn and rtot):
            return '【規則守門】僅給單一票種單價、缺少總張數與總金額'
        rc1 = 表.末('二元聯立', ('票', 'main'), '票1單價')
        if rc1 is None:
            c1名 = 簿.新量名(f"票價_{gd['t1']}")
            簿.量名[c1名] = gd['c1']
            表.記('二元聯立', ('票', 'main'), '票1單價', c1名, 句號, 註=gd['t1'])
        else:
            幣 = 簿.物號('dollar')
            t1, c1 = (rc1['註'], 簿.量名[rc1['量號']])
            t2, c2 = (gd['t1'], gd['c1'])
            x名, y名 = (簿.新量名(t1), 簿.新量名(t2))
            e1名, e2名 = (簿.新量名('甲金額'), 簿.新量名('乙金額'))
            簿.量名[x名] = None
            簿.量名[y名] = None
            簿.量名[e1名] = None
            簿.量名[e2名] = None
            id1, id2, id3, id4 = (f'SY{句號}n', f'SY{句號}e1', f'SY{句號}e2', f'SY{句號}t')
            簿.事實.append(('加總', id1, t, rn['量號'], [x名, y名]))
            簿.事實.append(('比較', id2, t, e1名, x名, 幣, '倍', c1))
            簿.事實.append(('比較', id3, t, e2名, y名, 幣, '倍', c2))
            簿.事實.append(('加總', id4, t, rtot['量號'], [e1名, e2名]))
            新增ID.extend([id1, id2, id3, id4])
            登量們.extend([x名, y名, e1名, e2名])
            問標.extend([{'問型': _項正則(問型, t1), '量': x名}, {'問型': _項正則(問型, t2), '量': y名}])
    elif 型 == 'linear_2x2_single':
        幣 = 簿.物號('dollar')
        n1, n2 = (gd['n1'], gd['n2'])
        if n1 == n2:
            return f'【規則守門】線性組合句內兩品項相同（{n1}），無法組成二元聯立'
        if {n1, n2} != {gd['n1b'], gd['n2b']}:
            return '【規則守門】兩組購買組合的品項不一致，無法組成二元聯立'
        x名, y名 = (簿.新量名(n1.replace(' ', '_')), 簿.新量名(n2.replace(' ', '_')))
        p1, q1, c1名 = (簿.新量名('甲項1'), 簿.新量名('乙項1'), 簿.新量名('總價1'))
        p2, q2, c2名 = (簿.新量名('甲項2'), 簿.新量名('乙項2'), 簿.新量名('總價2'))
        for m in (x名, y名, p1, q1, p2, q2):
            簿.量名[m] = None
        簿.量名[c1名] = gd['c1']
        簿.量名[c2名] = gd['c2']
        a2, b2 = (gd['a2'], gd['b2']) if gd['n1b'] == n1 else (gd['b2'], gd['a2'])
        ids = [f'SY{句號}p1', f'SY{句號}q1', f'SY{句號}c1', f'SY{句號}p2', f'SY{句號}q2', f'SY{句號}c2']
        簿.事實.append(('比較', ids[0], t, p1, x名, 幣, '倍', gd['a1']))
        簿.事實.append(('比較', ids[1], t, q1, y名, 幣, '倍', gd['b1']))
        簿.事實.append(('加總', ids[2], t, c1名, [p1, q1]))
        簿.事實.append(('比較', ids[3], t, p2, x名, 幣, '倍', a2))
        簿.事實.append(('比較', ids[4], t, q2, y名, 幣, '倍', b2))
        簿.事實.append(('加總', ids[5], t, c2名, [p2, q2]))
        新增ID.extend(ids)
        登量們.extend([x名, y名, p1, q1, c1名, p2, q2, c2名])
        問標.extend([{'問型': _項正則(問型, n1), '量': x名}, {'問型': _項正則(問型, n2), '量': y名}])
    elif 型 == 'consecutive_sum':
        數對 = {'three': 3, 'four': 4, 'five': 5}
        cnt_raw = str(gd['cnt']).strip().lower()
        cnt = 數對.get(cnt_raw, int(cnt_raw) if cnt_raw.isdigit() else 0)
        if cnt < 2 or cnt > 5:
            return '【規則守門】連續整數個數不在支援範圍'
        物 = 簿.物號('數值')
        總名 = 簿.新量名('連續和')
        簿.量名[總名] = gd['total']
        項們 = []
        for idx in range(cnt):
            nm = 簿.新量名(f'連數{idx + 1}')
            簿.量名[nm] = None
            項們.append(nm)
        for idx in range(1, cnt):
            id_d = f'SY{句號}cd{idx}'
            簿.事實.append(('比較', id_d, t, 項們[idx], 項們[idx - 1], 物, '差', F(1)))
            新增ID.append(id_d)
        id_s = f'SY{句號}cs'
        簿.事實.append(('加總', id_s, t, 總名, 項們))
        新增ID.append(id_s)
        登量們.append(總名)
        問標.append({'問型': ['(?i)\\b(?:largest|greatest|biggest|maximum)\\b'], '量': 項們[-1]})
        問標.append({'問型': ['(?i)\\b(?:smallest|least|minimum)\\b'], '量': 項們[0]})
        if cnt % 2 == 1:
            問標.append({'問型': ['(?i)\\bmiddle\\b'], '量': 項們[cnt // 2]})
    elif 型 == 'linear_unit_price':
        品錄 = 表.查('二元聯立', None, '品項單價')
        品表 = {r['實體鍵'][1]: r['量號'] for r in 品錄}
        if not 品表:
            return '不歸'
        n1 = gd['n1']
        if n1 not in 品表:
            return '【規則守門】單價品項與合計句品項不符'
        單位 = gd.get('curr') or 'dollars'
        既單位 = next((r['註'] for r in 品錄 if r.get('註')), None)
        if 既單位 is not None and 既單位 != 單位:
            return f'【規則守門】貨幣單位不一致（{既單位} vs {單位}）'
        異問拒 = _檢問句異幣(讀者, 既單位 or 單位)
        if 異問拒:
            return 異問拒
        x名 = 品表[n1]
        舊值 = 簿.量名.get(x名)
        if 舊值 is not None and 舊值 != gd['v']:
            return f"【規則守門】品項 {n1} 單價前後矛盾（{舊值} vs {gd['v']}）"
        簿.量名[x名] = gd['v']
        表.記('二元聯立', ('品項', n1), '已知單價', x名, 句號, 註=單位)
        登量們.append(x名)
        _更新線性品項問標(讀者, 表, 問型)
    elif 型 == 'linear_2x2_eq':
        n1, n2 = (gd['n1'], gd['n2'])
        if n1 == n2:
            return f'【規則守門】線性組合句內兩品項相同（{n1}），無法組成二元聯立'
        單位 = gd.get('curr') or 'dollars'
        品錄 = 表.查('二元聯立', None, '品項單價')
        品表 = {r['實體鍵'][1]: r['量號'] for r in 品錄}
        既單位 = next((r['註'] for r in 品錄 if r.get('註')), None)
        if 既單位 is not None and 既單位 != 單位:
            return f'【規則守門】貨幣單位不一致（{既單位} vs {單位}）'
        異問拒 = _檢問句異幣(讀者, 既單位 or 單位)
        if 異問拒:
            return 異問拒
        if not 品表:
            句們 = getattr(讀者, '句們', None) or []
            他敘句 = [j for j in 句們 if j.strip() != 句.strip() and (not j.strip().endswith('?')) and re.search('\\d', j)]
            if not 他敘句:
                return '【規則守門】僅給單一線性組合方程式、缺少第二條件或已知單價，無法唯一決定各品項單價'
        幣 = 簿.物號(單位[:-1] if 單位.endswith('s') else 單位)
        if not 品表:
            x名, y名 = (簿.新量名(n1.replace(' ', '_')), 簿.新量名(n2.replace(' ', '_')))
            簿.量名[x名] = None
            簿.量名[y名] = None
            表.記('二元聯立', ('品項', n1), '品項單價', x名, 句號, 物號=幣, 註=單位)
            表.記('二元聯立', ('品項', n2), '品項單價', y名, 句號, 物號=幣, 註=單位)
            登量們.extend([x名, y名])
        else:
            if n1 not in 品表 or n2 not in 品表:
                return '【規則守門】第二組購買組合的品項與第一組不一致'
            x名, y名 = (品表[n1], 品表[n2])
        p, q, c名 = (簿.新量名(f'項1_{句號}'), 簿.新量名(f'項2_{句號}'), 簿.新量名(f'總價_{句號}'))
        簿.量名[p] = None
        簿.量名[q] = None
        簿.量名[c名] = gd['c1']
        ids = [f'SY{句號}p', f'SY{句號}q', f'SY{句號}c']
        簿.事實.append(('比較', ids[0], t, p, x名, 幣, '倍', gd['a1']))
        簿.事實.append(('比較', ids[1], t, q, y名, 幣, '倍', gd['b1']))
        簿.事實.append(('加總', ids[2], t, c名, [p, q]))
        表.記('二元聯立', ('品項組', 'main'), '方程', c名, 句號, 物號=幣, 註=單位)
        新增ID.extend(ids)
        登量們.extend([p, q, c名])
        _更新線性品項問標(讀者, 表, 問型)
    else:
        return '不歸'
    if 登量們:
        for idx, x in enumerate(結構.get('數們') or []):
            target = 登量們[idx] if idx < len(登量們) else 登量們[-1]
            讀者.登記(句號, x, target, '*', 'unit', '聯立數', f'SY{句號}.{idx}')
    else:
        for idx, x in enumerate(結構.get('數們') or []):
            讀者.登記(句號, x, f'SY_{句號}_{idx}', '*', 'unit', '聯立數', f'SY{句號}.{idx}')
    for ID in 新增ID:
        簿.行角色.setdefault(ID, '角色=二元一次聯立')
        教材.註(簿, ID, *_教)
    if 問標:
        讀者.教材問標 = getattr(讀者, '教材問標', []) + 問標
    return None
