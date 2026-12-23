# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
_教 = ('比例句', '比與比例')
_主鍵 = ('比例', 'main')
_距離單位 = {'cm', 'm', 'km', 'mi', 'in', 'ft', 'yd', 'mm'}

def _註冊問標(讀者, 鍵: str, 問型表: list[str], 量名: str | None=None, 優先: bool=False, 拒因: str | None=None):
    if not 問型表:
        return
    既有 = [m for m in getattr(讀者, '教材問標', None) or [] if m.get('_比例鍵') != 鍵]
    項 = {'_比例鍵': 鍵, '問型': 問型表}
    if 拒因:
        項['拒因'] = 拒因
    elif 量名:
        項['量'] = 量名
    讀者.教材問標 = [項] + 既有 if 優先 else 既有 + [項]

def _差標延後(讀者, 物: str, 大名: str, 小名: str):

    def 選(q, 項, _讀者=讀者):
        if not any((re.search(p, q) for p in 項['問型'])):
            return None
        簿 = _讀者.簿
        if any((f[0] == '移轉' and f[5] == 物 and (not str(f[1]).startswith('RT')) for f in 簿.事實)):
            if re.search('(?i)\\bdifference\\b', q):
                return None
            甲, 乙 = (小名, 大名) if 項.get('拒因') else (大名, 小名)
            if re.search('(?i)\\b(?:fewer|less)\\b', q):
                甲, 乙 = (乙, 甲)
            p甲, p乙 = (簿.人.get(甲), 簿.人.get(乙))
            if not (p甲 and p乙):
                return None
            T = getattr(_讀者, 't', 0)
            d = 簿.新量名('問時差')
            簿.量名[d] = None
            ID = f'RTq{len(簿.事實) + 1}'
            簿.事實.append(('比較', ID, T, f'{p甲}.{物}@t{T}', f'{p乙}.{物}@t{T}', 物, '差', d))
            簿.行角色[ID] = f'角色=問時點兩人差 t{T}'
            return ('量', d)
        return 項['拒因'] if 項.get('拒因') else ('量', 項['量'])
    for 項 in getattr(讀者, '教材問標', None) or []:
        if 項.get('_比例鍵') in ('兩份差', '兩份差反拒'):
            項['選'] = lambda q, _項=dict(項): 選(q, _項)
            項['優先'] = True

def _名標延後(讀者, 物: str, 名: str):
    鍵 = f'名_{名.lower()}'

    def 選(q, 項, _讀者=讀者):
        if not any((re.search(p, q) for p in 項['問型'])):
            return None
        簿 = _讀者.簿
        p = _找人號(簿, 名)
        if p and (not re.search('(?i)\\b(?:at first|originally|initially|in the beginning|at the start|before)\\b', q)) and any((f[0] == '移轉' and f[5] == 物 and (p in (f[3], f[4])) and (not str(f[1]).startswith('RT')) for f in 簿.事實)):
            T = getattr(_讀者, 't', 0)
            d = 簿.新量名('問時量')
            簿.量名[d] = None
            ID = f'RTq{len(簿.事實) + 1}'
            簿.事實.append(('比較', ID, T, f'{p}.{物}@t{T}', d, 物, '倍', F(1)))
            簿.行角色[ID] = f'角色=問時點的帳 t{T}'
            return ('量', d)
        return ('量', 項['量'])
    for 項 in getattr(讀者, '教材問標', None) or []:
        if 項.get('_比例鍵') == 鍵:
            項['選'] = lambda q, _項=dict(項): 選(q, _項)

def _移除問標(讀者, 鍵: str):
    讀者.教材問標 = [m for m in getattr(讀者, '教材問標', None) or [] if m.get('_比例鍵') != 鍵]

def _找人號(簿, 名: str) -> str | None:
    low = 名.lower()
    for k, pid in (getattr(簿, '人', None) or {}).items():
        if k.lower() == low:
            return pid
    return None

def _單人問型(目標名: str, 他名們: list[str]) -> list[str]:
    esc = re.escape(目標名)
    他阻 = '|'.join((re.escape(x) for x in 他名們 if x.lower() != 目標名.lower()))
    排除 = '(?!.*\\b(?:more\\b.*\\bthan|fewer\\b.*\\bthan|less\\b.*\\bthan|difference|combined|altogether|in\\s+total)\\b)'
    if 他阻:
        排除 += f'(?!.*\\b(?:{他阻})\\b)'
    return [f'(?i)^{排除}.*\\b{esc}\\b']

def _取比項列(表) -> list[dict]:
    表項: list[dict] = []
    idx = 0
    while True:
        r = 表.末('比例', ('比項', f'r{idx}'), '比值')
        if r is None:
            break
        表項.append(r)
        idx += 1
    return 表項

def _簿上物們(簿) -> list:
    們 = [str(c.get('物')) for c in 簿.數格.values() if c.get('物')] + [w for w in 簿.物 if w != '個']
    return [x for w in 們 for x in str(w).split()]

def _合稱分配(讀者, 表, 句號, t, r_ba, r_bb, r_cc, 容器, 原a, 原b, 新增ID, 結構):
    from 常識 import 集合 as 集
    簿 = 讀者.簿
    ua, ub, uc = (r_ba['註'], r_bb['註'], r_cc['註'])
    r_原 = 表.末('比例', ('縮放', 'corr'), '原字')
    原c = r_原['註'] if r_原 else uc
    r = 集.合稱(ua, ub, uc, 容器, _簿上物們(簿))
    if r['值'] != 1:
        return f"【規則守門】比例單位 {uc} 與基準（{ua}、{ub}）不符：常識 {r['句']}"
    表.記('比例', ('合稱', '查'), '合稱待查', None, 句號, 註=f"{ua}|{ub}|{uc}|{容器 or ''}")
    a, b, c = (簿.量名[r_ba['量號']], 簿.量名[r_bb['量號']], 簿.量名[r_cc['量號']])
    for 份比 in (a, b):
        if (c * 份比 / (a + b)).denominator != 1:
            return f'【規則守門】條件矛盾：{c} {原c} 按 {a}:{b} 分不整除（{原a} {c * 份比 / (a + b)} 不是整數）'
    物 = 簿.物號(uc)
    c名 = r_cc['量號']
    u名 = 簿.新量名('每份')
    簿.量名[u名] = None
    份們 = []
    for idx, (rv, 名) in enumerate(((a, ua), (b, ub))):
        p名 = 簿.新量名(f'份{idx + 1}')
        簿.量名[p名] = None
        fid = f'PR{句號}p{idx}'
        簿.事實.append(('比較', fid, t, p名, u名, 物, '倍', rv))
        新增ID.append(fid)
        份們.append(p名)
        表.記('比例', ('份', f'p{idx}'), '份量', p名, 句號, 物號=物, 註=名)
    fid = f'PR{句號}s'
    簿.事實.append(('加總', fid, t, c名, 份們))
    新增ID.append(fid)
    表.標展開('比例', '比例縮放')
    結構['_登量'], 結構['_登物'] = (c名, uc)
    字A = f'(?:{re.escape(原a)}|{re.escape(ua)})'
    字B = f'(?:{re.escape(原b)}|{re.escape(ub)})'
    排除 = '(?!.*\\b(?:in\\s+total|altogether|combined|in\\s+all|difference|more\\b.*\\bthan|fewer\\b.*\\bthan|less\\b.*\\bthan)\\b)'
    _註冊問標(讀者, '合稱A', [f'(?i){排除}(?!.*\\b{字B}\\b)\\b{字A}\\b'], 份們[0])
    _註冊問標(讀者, '合稱B', [f'(?i){排除}(?!.*\\b{字A}\\b)\\b{字B}\\b'], 份們[1])
    _註冊問標(讀者, '合稱合計', [f'(?i)(?!.*\\b(?:difference|more\\b.*\\bthan|fewer\\b.*\\bthan|less\\b.*\\bthan)\\b)(?:\\b(?:in\\s+total|altogether|combined|in\\s+all)\\b|\\b{re.escape(原c)}\\b)'], c名)
    if a != b:
        大, 小 = (0, 1) if a > b else (1, 0)
        字們 = (字A, 字B)
        差名 = 簿.新量名('兩份差')
        簿.量名[差名] = None
        fid = f'PR{句號}df'
        簿.事實.append(('比較', fid, t, 份們[大], 份們[小], 物, '差', 差名))
        新增ID.append(fid)
        _註冊問標(讀者, '合稱差', ['(?i)\\bdifference\\b', f'(?i)\\bhow\\s+(?:many|much)\\s+more\\b.*\\b{字們[大]}\\b.*\\bthan\\b.*\\b{字們[小]}\\b', f'(?i)\\bhow\\s+(?:many|much)\\s+(?:fewer|less)\\b.*\\b{字們[小]}\\b.*\\bthan\\b.*\\b{字們[大]}\\b'], 差名, 優先=True)
        _註冊問標(讀者, '合稱差反拒', [f'(?i)\\bhow\\s+(?:many|much)\\s+more\\b.*\\b{字們[小]}\\b.*\\bthan\\b.*\\b{字們[大]}\\b', f'(?i)\\bhow\\s+(?:many|much)\\s+(?:fewer|less)\\b.*\\b{字們[大]}\\b.*\\bthan\\b.*\\b{字們[小]}\\b'], 優先=True, 拒因='【規則守門】問句比較方向與按比分配大小相反，差值為負')
    return None

def 建立比例(讀者, 句號: int, 句: str, 結構: dict):
    import 教材
    import 子表
    簿 = 讀者.簿
    表 = 子表.取(簿)
    if not 表.展開過('比例', '已註冊收尾'):
        表.標展開('比例', '已註冊收尾')
        讀者.待收尾 = list(getattr(讀者, '待收尾', None) or []) + [('比與比例', {})]
    事實們 = 結構.get('事實們') or []
    t = 句號 + 1
    if t > getattr(讀者, 't', 0):
        讀者.t = t
    新增ID = []
    for f in 事實們:
        k = f.get('事實')
        if k == '分配總量':
            if f['總'] <= 0:
                return '【規則守門】按比分配的總量須大於 0'
            t名 = 簿.新量名('總量')
            簿.量名[t名] = f['總']
            物 = 簿.物號(f['單位'])
            名註 = '|'.join(f['名們']) if f.get('名們') else ''
            表.記('比例', _主鍵, '分配總量', t名, 句號, 物號=物, 註=f"{f['單位']};{名註}")
        elif k == '比例列':
            if any((r <= 0 for r in f['比們'])):
                return '【規則守門】按比分配各項比例皆須大於 0'
            for idx, rv in enumerate(f['比們']):
                r名 = 簿.新量名(f'比項{idx + 1}')
                簿.量名[r名] = rv
                表.記('比例', ('比項', f'r{idx}'), '比值', r名, 句號)
        elif k == '分數移轉':
            if f['分'] <= 0 or f['分'] >= 1:
                return '【規則守門】移轉分數須介於 0 與 1 之間'
            f名 = 簿.新量名('移轉分')
            簿.量名[f名] = f['分']
            表.記('比例', _主鍵, '移轉', f名, 句號, 註=f"{f['給方']}|{f['收方']}")
        elif k == '比例式':
            for v in (f['a'], f['b'], f['c'], f['d']):
                if v is not None and v <= 0:
                    return '【規則守門】比例式各項皆須大於 0'
            for 鍵名, 標籤 in (('a', '比甲'), ('b', '比乙'), ('c', '比丙'), ('d', '比丁')):
                v名 = 簿.新量名(標籤)
                簿.量名[v名] = f[鍵名]
                表.記('比例', ('比例式', 'eq'), 鍵名, v名, 句號)
        elif k == '比例基準':
            if f['a'] <= 0 or f['b'] <= 0:
                return '【規則守門】比例基準兩項皆須大於 0'
            a名, b名 = (簿.新量名('比甲'), 簿.新量名('比乙'))
            簿.量名[a名], 簿.量名[b名] = (f['a'], f['b'])
            表.記('比例', ('縮放', 'base'), 'a', a名, 句號, 物號=簿.物號(f['ua']), 註=f['ua'])
            表.記('比例', ('縮放', 'base'), 'b', b名, 句號, 物號=簿.物號(f['ub']), 註=f['ub'])
            if f.get('容器'):
                表.記('比例', ('縮放', 'base'), '列舉', None, 句號, 註=f"{f['容器']}|{f['原a']}|{f['原b']}")
        elif k == '比例對應':
            if f['c'] <= 0:
                return '【規則守門】比例對應量須大於 0'
            c名 = 簿.新量名('比丙')
            簿.量名[c名] = f['c']
            表.記('比例', ('縮放', 'corr'), 'c', c名, 句號, 物號=簿.物號(f['uc']), 註=f['uc'])
            if f.get('原c'):
                表.記('比例', ('縮放', 'corr'), '原字', None, 句號, 註=f['原c'])
    變動 = True
    while 變動:
        變動 = False
        r_tot = 表.末('比例', _主鍵, '分配總量')
        比項們 = _取比項列(表)
        if r_tot is not None and 比項們 and (not 表.展開過('比例', '按比分配')):
            ratios = [簿.量名[r['量號']] for r in 比項們]
            unit, 名註 = r_tot['註'].split(';', 1)
            原名們 = 名註.split('|') if 名註 else []
            有真名 = bool(原名們) and len(原名們) == len(ratios)
            names = 原名們 if 有真名 else [['first', 'second', 'third'][i] if i < 3 else f'part{i + 1}' for i in range(len(ratios))]
            物 = r_tot['物號'] or 簿.物號(unit)
            u名 = 簿.新量名('每份')
            t名 = r_tot['量號']
            簿.量名[u名] = None
            份名們 = []
            for idx, rv in enumerate(ratios):
                p名 = 簿.新量名(f'份{idx + 1}')
                簿.量名[p名] = None
                id_i = f'RT{句號}p{idx}'
                簿.事實.append(('比較', id_i, t, p名, u名, 物, '倍', rv))
                份名們.append(p名)
                新增ID.append(id_i)
                表.記('比例', ('份', f'p{idx}'), '份量', p名, 句號, 物號=物, 註=names[idx])
                if 有真名:
                    nm = names[idx]
                    pid = _找人號(簿, nm) or 簿.人號(nm)
                    id_h = f'RT{句號}h{idx}'
                    簿.事實.append(('量', id_h, 0, pid, 物, p名))
                    新增ID.append(id_h)
                    讀者.見.add((nm, unit))
                    表.記('比例', 表.實體(簿, '人', nm), '具名份', p名, 句號, 物號=物, 註=f'{nm}|{pid}')
            id_sum = f'RT{句號}s'
            簿.事實.append(('加總', id_sum, t, t名, 份名們))
            新增ID.append(id_sum)
            表.標展開('比例', '按比分配')
            結構['_登量'], 結構['_登物'] = (t名, unit)
            for nm, p名 in zip(names, 份名們):
                _註冊問標(讀者, f'名_{nm.lower()}', _單人問型(nm, names), p名, 優先=False)
                if 有真名:
                    _名標延後(讀者, 物, nm)
            max_i = max(range(len(ratios)), key=lambda i: ratios[i])
            min_i = min(range(len(ratios)), key=lambda i: ratios[i])
            if ratios[max_i] != ratios[min_i]:
                _註冊問標(讀者, '最大份', ['(?i)(?!.*\\b(?:difference|more\\b.*\\bthan|fewer\\b.*\\bthan)\\b)\\b(?:larger|largest|greater|greatest|bigger|biggest)\\b'], 份名們[max_i], 優先=False)
                _註冊問標(讀者, '最小份', ['(?i)(?!.*\\b(?:difference|more\\b.*\\bthan|fewer\\b.*\\bthan)\\b)\\b(?:smaller|smallest|lesser|least)\\b'], 份名們[min_i], 優先=False)
                if len(ratios) == 2:
                    差名 = 簿.新量名('兩份差')
                    簿.量名[差名] = None
                    id_df = f'RT{句號}df'
                    簿.事實.append(('比較', id_df, t, 份名們[max_i], 份名們[min_i], 物, '差', 差名))
                    新增ID.append(id_df)
                    big_esc, sml_esc = (re.escape(names[max_i]), re.escape(names[min_i]))
                    _註冊問標(讀者, '兩份差', ['(?i)\\bdifference\\b', f'(?i)\\bhow\\s+(?:many|much)\\s+more\\b.*\\b{big_esc}\\b.*\\bthan\\b.*\\b{sml_esc}\\b', f'(?i)\\bhow\\s+(?:many|much)\\s+(?:fewer|less)\\b.*\\b{sml_esc}\\b.*\\bthan\\b.*\\b{big_esc}\\b'], 差名, 優先=True)
                    _註冊問標(讀者, '兩份差反拒', [f'(?i)\\bhow\\s+(?:many|much)\\s+more\\b.*\\b{sml_esc}\\b.*\\bthan\\b.*\\b{big_esc}\\b', f'(?i)\\bhow\\s+(?:many|much)\\s+(?:fewer|less)\\b.*\\b{big_esc}\\b.*\\bthan\\b.*\\b{sml_esc}\\b'], 優先=True, 拒因='【規則守門】問句比較方向與按比分配大小相反，差值為負')
                    _差標延後(讀者, 物, names[max_i], names[min_i])
            if len(ratios) == 3:
                mid_i = sorted(range(3), key=lambda i: ratios[i])[1]
                _註冊問標(讀者, '中間份', ['(?i)\\bmiddle\\b'], 份名們[mid_i], 優先=False)
            變動 = True
        r_tr = 表.末('比例', _主鍵, '移轉')
        if 表.展開過('比例', '按比分配') and r_tr is not None and (not 表.展開過('比例', '分後移轉')):
            給方, 收方 = r_tr['註'].split('|', 1)
            分值 = 簿.量名[r_tr['量號']]
            份列 = 表.查('比例', None, '份量')
            名們實 = [r['註'] for r in 份列]
            份名們 = [r['量號'] for r in 份列]
            low_names = [n.lower() for n in 名們實]
            s_nm, d_nm = (給方.lower(), 收方.lower())
            if s_nm not in low_names or d_nm not in low_names or s_nm == d_nm:
                return '【規則守門】移轉對象不在比例名單中'
            si, di = (low_names.index(s_nm), low_names.index(d_nm))
            物 = 份列[0]['物號']
            移量 = 簿.新量名('移轉量')
            出後 = 簿.新量名('移後出方')
            收後 = 簿.新量名('移後收方')
            簿.量名[移量] = 簿.量名[出後] = 簿.量名[收後] = None
            ids = [f'RT{句號}tr1', f'RT{句號}tr2', f'RT{句號}tr3']
            簿.事實.append(('比較', ids[0], t, 移量, 份名們[si], 物, '倍', 分值))
            簿.事實.append(('加總', ids[1], t, 份名們[si], [出後, 移量]))
            簿.事實.append(('加總', ids[2], t, 收後, [份名們[di], 移量]))
            新增ID.extend(ids)
            具名表 = {r['註'].split('|', 1)[0].lower(): r['註'].split('|', 1)[1] for r in 表.查('比例', None, '具名份')}
            if s_nm in 具名表 and d_nm in 具名表:
                id_mv = f'RT{句號}trm'
                簿.事實.append(('移轉', id_mv, t, 具名表[s_nm], 具名表[d_nm], 物, 移量))
                新增ID.append(id_mv)
                表.記('比例', _主鍵, '分數移轉ID', None, 句號, 註=id_mv)
            表.標展開('比例', '分後移轉')
            _移除問標(讀者, '兩份差')
            _移除問標(讀者, '兩份差反拒')
            _註冊問標(讀者, f'名_{s_nm}', _單人問型(名們實[si], 名們實), 出後, 優先=True)
            _註冊問標(讀者, f'名_{d_nm}', _單人問型(名們實[di], 名們實), 收後, 優先=True)
            變動 = True
        r_pa = 表.末('比例', ('比例式', 'eq'), 'a')
        r_pb = 表.末('比例', ('比例式', 'eq'), 'b')
        r_pc = 表.末('比例', ('比例式', 'eq'), 'c')
        r_pd = 表.末('比例', ('比例式', 'eq'), 'd')
        if r_pa and r_pb and r_pc and r_pd and (not 表.展開過('比例', '比例式展開')):
            物 = 簿.物號('數值')
            a名, b名, c名, d名 = (r_pa['量號'], r_pb['量號'], r_pc['量號'], r_pd['量號'])
            p = 簿.新量名('交叉積')
            簿.量名[p] = None
            id1, id2 = (f'PE{句號}a', f'PE{句號}b')
            簿.事實.append(('比較', id1, t, p, a名, 物, '倍', d名))
            簿.事實.append(('比較', id2, t, p, b名, 物, '倍', c名))
            新增ID.extend([id1, id2])
            表.標展開('比例', '比例式展開')
            目標 = d名 if 簿.量名.get(d名) is None else c名
            結構['_登量'], 結構['_登物'] = (a名, '數值')
            _註冊問標(讀者, '比例式解', ['(?i)^(?:what\\s+is\\s+(?:the\\s+value\\s+of\\s+)?(?:the|that)\\s+number|find\\s+(?:the|that)\\s+number)\\s*[?.]?$'], 目標, 優先=True)
            變動 = True
        r_ba = 表.末('比例', ('縮放', 'base'), 'a')
        r_bb = 表.末('比例', ('縮放', 'base'), 'b')
        r_cc = 表.末('比例', ('縮放', 'corr'), 'c')
        if r_ba and r_bb and r_cc and (not 表.展開過('比例', '比例縮放')):
            ua, ub, uc = (r_ba['註'], r_bb['註'], r_cc['註'])
            r_列 = 表.末('比例', ('縮放', 'base'), '列舉')
            if r_列 is not None:
                from 常識 import 集合 as 集
                容器, 原a, 原b = r_列['註'].split('|')
                互, 互句 = 集.互斥(ua, ub)
                if not 互:
                    return f'【規則守門】條件矛盾：題目列了兩組 {原a}、{原b} 按比分，但兩組不互斥：{互句}'
            if uc not in (ua, ub):
                if r_列 is None:
                    return f'【規則守門】比例單位 {uc} 與基準（{ua}、{ub}）不符'
                錯 = _合稱分配(讀者, 表, 句號, t, r_ba, r_bb, r_cc, 容器, 原a, 原b, 新增ID, 結構)
                if 錯:
                    return 錯
                變動 = True
                continue
            a名, b名, c名 = (r_ba['量號'], r_bb['量號'], r_cc['量號'])
            d名, p, 合 = (簿.新量名('比丁'), 簿.新量名('交叉積'), 簿.新量名('比例合計'))
            簿.量名[d名] = 簿.量名[p] = 簿.量名[合] = None
            if uc == ua:
                左1, 左2, 右1, 右2, 目標單 = (a名, d名, b名, c名, ub)
            else:
                左1, 左2, 右1, 右2, 目標單 = (b名, d名, a名, c名, ua)
            物 = 簿.物號(目標單)
            id1, id2, id3 = (f'PR{句號}a', f'PR{句號}b', f'PR{句號}s')
            簿.事實.append(('比較', id1, t, p, 左1, 物, '倍', 左2))
            簿.事實.append(('比較', id2, t, p, 右1, 物, '倍', 右2))
            簿.事實.append(('加總', id3, t, 合, [c名, d名]))
            新增ID.extend([id1, id2, id3])
            表.標展開('比例', '比例縮放')
            結構['_登量'], 結構['_登物'] = (c名, uc)
            _註冊問標(讀者, '比例縮放合計', ['(?i)\\b(?:in\\s+total|altogether|combined|in\\s+all|total\\s+(?:amount|number|cups?|liters?|kg|grams?|pounds?))\\b'], 合, 優先=True)
            u_esc = re.escape(目標單)
            排除 = '(?!.*\\b(?:in\\s+total|altogether|combined|in\\s+all|difference|more\\b.*\\bthan|fewer\\b.*\\bthan|less\\b.*\\bthan)\\b)'
            目標問型 = [f'(?i){排除}\\b{u_esc}(?:es|s)?\\b']
            if 目標單 in _距離單位:
                目標問型.append(f'(?i){排除}\\b(?:actual|real|apart|distance|far|long|length|height|width)\\b')
                if 目標單 == 'km':
                    目標問型.append(f'(?i){排除}\\bkilometers?\\b')
                elif 目標單 == 'cm':
                    目標問型.append(f'(?i){排除}\\bcentimeters?\\b')
                elif 目標單 == 'm':
                    目標問型.append(f'(?i){排除}\\bmeters?\\b')
                elif 目標單 == 'mi':
                    目標問型.append(f'(?i){排除}\\bmiles?\\b')
                elif 目標單 == 'in':
                    目標問型.append(f'(?i){排除}\\binches?\\b')
            _註冊問標(讀者, '比例縮放解', 目標問型, d名, 優先=False)
            變動 = True
    for fid in 新增ID:
        簿.行角色.setdefault(fid, '角色=比與比例')
        教材.註(簿, fid, *_教)
    return None

def 收尾檢查(讀者, 項: dict):
    import 子表
    簿 = 讀者.簿
    表 = 子表.取(簿)
    from 常識 import 集合 as 集
    for r_合 in 表.查('比例', ('合稱', '查'), '合稱待查'):
        ua, ub, uc, 容器 = r_合['註'].split('|')
        r = 集.合稱(ua, ub, uc, 容器 or None, _簿上物們(簿))
        if r['值'] != 1:
            return f"【規則守門】比例單位 {uc} 與基準（{ua}、{ub}）不符：常識 {r['句']}"
    具名列 = 表.查('比例', None, '具名份')
    if not 具名列:
        return None
    物 = 具名列[0]['物號']
    r_mv = 表.末('比例', _主鍵, '分數移轉ID')
    分數移轉ID = r_mv['註'] if r_mv else None
    具名人 = {r['註'].split('|', 1)[0].lower(): r['註'].split('|', 1)[1] for r in 具名列}
    具名pid = set(具名人.values())
    簿.事實[:] = [f for f in 簿.事實 if not (f[0] == '量' and f[2] == 0 and (f[4] == 物) and (f[3] in 具名pid) and str(f[1]).startswith('S') and (簿.量名.get(f[5]) is None))]
    主線觸及人 = set()
    for f in 簿.事實:
        if f[0] == '移轉' and f[5] == 物 and (f[1] != 分數移轉ID):
            if f[3] in 具名pid:
                主線觸及人.add(f[3])
            if f[4] in 具名pid:
                主線觸及人.add(f[4])
    if 主線觸及人:
        for nm_low, pid in 具名人.items():
            if pid in 主線觸及人:
                _移除問標(讀者, f'名_{nm_low}')
        _移除問標(讀者, '兩份差')
        _移除問標(讀者, '兩份差反拒')
        _移除問標(讀者, '最大份')
        _移除問標(讀者, '最小份')
    return None
