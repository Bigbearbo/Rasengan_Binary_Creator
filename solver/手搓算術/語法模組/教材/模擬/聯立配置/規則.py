# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
_教 = ('聯立配置句', '聯立配置')
_主鍵 = ('配置', 'main')

def _數串(v: F) -> str:
    if v.denominator == 1:
        return str(v.numerator)
    return format(float(v), 'g')

def _註冊問標(讀者, 鍵: str, 問型表: list[str], 量名: str, 優先: bool=False):
    if not 問型表:
        return
    既有 = [m for m in getattr(讀者, '教材問標', None) or [] if m.get('_聯立鍵') != 鍵]
    項 = {'_聯立鍵': 鍵, '問型': 問型表, '量': 量名}
    讀者.教材問標 = [項] + 既有 if 優先 else 既有 + [項]

def _移除問標(讀者, 鍵: str):
    讀者.教材問標 = [m for m in getattr(讀者, '教材問標', None) or [] if m.get('_聯立鍵') != 鍵]

def 建立聯立配置(讀者, 句號: int, 句: str, 結構: dict):
    import 教材
    import 子表
    簿 = 讀者.簿
    表 = 子表.取(簿)
    if not 表.展開過('聯立', '已註冊收尾'):
        表.標展開('聯立', '已註冊收尾')
        讀者.待收尾 = list(getattr(讀者, '待收尾', None) or []) + [('聯立配置', {})]
    腳表 = 結構.get('常識腳數') or {}
    事實們 = 結構.get('事實們') or []
    t = 句號 + 1
    if t > getattr(讀者, 't', 0):
        讀者.t = t
    新增ID = []
    for f in 事實們:
        k = f.get('事實')
        if k == '總數':
            if f['量'] <= 0:
                return '【規則守門】總數須大於 0'
            量名 = 簿.新量名('總件數')
            簿.量名[量名] = f['量']
            表.記('聯立', _主鍵, '總數', 量名, 句號)
        elif k == '雙類總數':
            if f['量'] <= 0:
                return '【規則守門】總數須大於 0'
            量名 = 簿.新量名('總件數')
            簿.量名[量名] = f['量']
            表.記('聯立', _主鍵, '總數', 量名, 句號)
            for idx, (k_nm, raw_nm) in enumerate(zip(f['類們'], f['原類們'])):
                表.記('聯立', ('類宣告', f'c{idx}'), '類名', None, 句號, 註=f'{k_nm}|{raw_nm}')
        elif k == '類別宣告':
            for idx, (k_nm, raw_nm) in enumerate(zip(f['類們'], f['原類們'])):
                表.記('聯立', ('類宣告', f'c{idx}'), '類名', None, 句號, 註=f'{k_nm}|{raw_nm}')
        elif k == '總值':
            if f['量'] <= 0:
                return '【規則守門】總值須大於 0'
            量名 = 簿.新量名('總值')
            簿.量名[量名] = f['量']
            表.記('聯立', _主鍵, '總值', 量名, 句號, 物號=簿.物號(f['單位']), 註=f['單位'])
        elif k == '單類屬性':
            if f['值'] <= 0:
                return '【規則守門】單位值須大於 0'
            既有單類 = 表.查('聯立', None, '單類屬性')
            重複 = any(((r.get('註') or '').split('|', 1)[0] == f['類'] and 簿.量名.get(r['量號']) == f['值'] for r in 既有單類))
            if not 重複:
                v名 = 簿.新量名(f"單類值_{f['類']}")
                簿.量名[v名] = f['值']
                型標 = '面額' if f.get('面額型') else '一般'
                表.記('聯立', ('單類', f's{len(既有單類)}'), '單類屬性', v名, 句號, 物號=簿.物號(f['單位']), 註=f"{f['類']}|{f['單位']}|{型標}")
        elif k == '日耗':
            per名 = 簿.新量名(f"日耗_{f['類']}")
            簿.量名[per名] = f['每量']
            表.記('聯立', _主鍵, '日耗', per名, 句號, 物號=簿.物號(f['物']), 註=f"{f['類']}|{f['物']}")
        elif k == '天數':
            d名 = 簿.新量名('日耗天數')
            簿.量名[d名] = f['天']
            表.記('聯立', _主鍵, '天數', d名, 句號)
        elif k == '類增減':
            if f['量'] <= 0:
                return '【規則守門】異動數量須大於 0'
            idx_ev = len(表.查('聯立', None, '類增減'))
            v名 = 簿.新量名(f"{f['類']}_變量")
            簿.量名[v名] = f['量']
            表.記('聯立', ('增減', f'e{idx_ev}'), '類增減', v名, 句號, 註=f"{f['類']}|{f['方向']}")
        elif k == '未辨異動':
            表.記('聯立', ('類', f['類']), '未辨異動', None, 句號, 註=f['類'])
    變動 = True
    while 變動:
        變動 = False
        r_c0 = 表.末('聯立', ('類宣告', 'c0'), '類名')
        r_c1 = 表.末('聯立', ('類宣告', 'c1'), '類名')
        r_總數 = 表.末('聯立', _主鍵, '總數')
        r_總值 = 表.末('聯立', _主鍵, '總值')
        單類列 = 表.查('聯立', None, '單類屬性')
        if r_c0 and r_c1 and r_總值 and (r_總值.get('註') in ('leg', 'wheel')) and (len(單類列) == 0) and (not 表.展開過('聯立', '常識補')):
            k1, w1 = r_c0['註'].split('|', 1)
            k2, w2 = r_c1['註'].split('|', 1)
            if w1 not in 腳表 or w2 not in 腳表:
                return '【規則守門】未知動物或載具腳數，且題文未明示每隻腳數，不猜測'
            u = r_總值['註']
            物u = 簿.物號(u)
            for idx_s, (kn, wn) in enumerate(((k1, w1), (k2, w2))):
                v名 = 簿.新量名(f'單類值_{kn}')
                簿.量名[v名] = F(腳表[wn])
                表.記('聯立', ('單類', f's{idx_s}'), '單類屬性', v名, 句號, 物號=物u, 註=f'{kn}|{u}|一般')
            表.標展開('聯立', '常識補')
            變動 = True
            continue
        if r_總數 and r_總值 and (len(單類列) >= 2) and (not 表.展開過('聯立', '聯立')):
            c1_r, c2_r = (單類列[0], 單類列[1])
            k1, u1, t1 = c1_r['註'].split('|', 2)
            k2, u2, t2 = c2_r['註'].split('|', 2)
            v1, v2 = (簿.量名[c1_r['量號']], 簿.量名[c2_r['量號']])
            uv = r_總值['註']
            if not u1 == u2 == uv:
                return '【規則守門】兩類單位值與總值單位不一致'
            if v1 == v2:
                return '【規則守門】兩類單位值相同，無法唯一決定各自數量'
            if r_c0 and r_c1 and (t1 != '面額'):
                宣類 = {r_c0['註'].split('|', 1)[0], r_c1['註'].split('|', 1)[0]}
                if {k1, k2} != 宣類:
                    return '不歸'
            物 = r_總值['物號'] or 簿.物號(uv)
            總數 = r_總數['量號']
            總值 = r_總值['量號']
            甲, 乙 = (簿.新量名('甲類數'), 簿.新量名('乙類數'))
            甲值, 乙值 = (簿.新量名('甲類值'), 簿.新量名('乙類值'))
            簿.量名[甲] = 簿.量名[乙] = 簿.量名[甲值] = 簿.量名[乙值] = None
            ids = [f'MX{句號}n', f'MX{句號}a', f'MX{句號}b', f'MX{句號}v']
            簿.事實.append(('加總', ids[0], t, 總數, [甲, 乙]))
            簿.事實.append(('比較', ids[1], t, 甲值, 甲, 物, '倍', v1))
            簿.事實.append(('比較', ids[2], t, 乙值, 乙, 物, '倍', v2))
            簿.事實.append(('加總', ids[3], t, 總值, [甲值, 乙值]))
            新增ID.extend(ids)
            表.記('聯立', ('類', k1), '現數', 甲, 句號, 註='問類0')
            表.記('聯立', ('類', k2), '現數', 乙, 句號, 註='問類1')
            表.記('聯立', ('類', k1), '類值', 甲值, 句號, 物號=物)
            表.記('聯立', ('類', k2), '類值', 乙值, 句號, 物號=物)
            表.標展開('聯立', '聯立')
            結構['_登量'], 結構['_登物'] = (甲, uv)
            u_esc = re.escape(uv)
            for idx, (kn, vn, tn, 量, 總屬) in enumerate(((k1, v1, t1, 甲, 甲值), (k2, v2, t2, 乙, 乙值))):
                if tn == '面額':
                    ar = re.escape(_數串(vn))
                    _註冊問標(讀者, f'問類{idx}', [f'(?i)\\bhow\\s+many\\s+{ar}[-\\s]+{u_esc}s?\\b', f'(?i)\\b{ar}[-\\s]+{u_esc}s?\\s+(?:coins?|bills?|notes?|stamps?)\\b'], 量, 優先=False)
                else:
                    k_esc = re.escape(kn)
                    _註冊問標(讀者, f'問類值{idx}', [f'(?i)\\bhow\\s+many\\s+{u_esc}s?\\b.*\\b{k_esc}s?\\b', f'(?i)\\b(?:total\\s+)?(?:cost|value|weight|price)\\s+of\\s+(?:the\\s+)?{k_esc}s?\\b'], 總屬, 優先=True)
                    _註冊問標(讀者, f'問類{idx}', [f'(?i)\\bhow\\s+many\\s+{k_esc}s?\\b', f'(?i)\\bnumber\\s+of\\s+{k_esc}s?\\b'], 量, 優先=False)
            變動 = True
        r_日耗 = 表.末('聯立', _主鍵, '日耗')
        r_天數 = 表.末('聯立', _主鍵, '天數')
        if 表.展開過('聯立', '聯立') and r_日耗 and r_天數 and (not 表.展開過('聯立', '日耗鏈')):
            e_k, e_food = r_日耗['註'].split('|', 1)
            r_現 = 表.末('聯立', ('類', e_k), '現數')
            if r_現 is not None:
                目標量 = r_現['量號']
                食物物 = r_日耗['物號'] or 簿.物號(e_food)
                日耗 = 簿.新量名('日耗')
                總耗 = 簿.新量名('總耗')
                簿.量名[日耗] = 簿.量名[總耗] = None
                id_e1, id_e2 = (f'MX{句號}e1', f'MX{句號}e2')
                簿.事實.append(('比較', id_e1, t, 日耗, 目標量, 食物物, '倍', 簿.量名[r_日耗['量號']]))
                簿.事實.append(('比較', id_e2, t, 總耗, 日耗, 食物物, '倍', 簿.量名[r_天數['量號']]))
                新增ID.extend([id_e1, id_e2])
                表.標展開('聯立', '日耗鏈')
                結構['_登量'], 結構['_登物'] = (總耗, e_food)
                f_esc = re.escape(e_food)
                _註冊問標(讀者, '問總耗', [f'(?i)\\bhow\\s+many\\s+{f_esc}s?\\b'], 總耗, 優先=True)
                變動 = True
        if 表.展開過('聯立', '聯立'):
            for idx_e, ev in enumerate(表.查('聯立', None, '類增減')):
                if 表.展開過('聯立', ('增減', idx_e)):
                    continue
                k, 方向 = ev['註'].split('|', 1)
                r_現 = 表.末('聯立', ('類', k), '現數')
                if r_現 is None:
                    continue
                舊量 = r_現['量號']
                問鍵 = r_現['註']
                變量 = ev['量號']
                新量 = 簿.新量名(f'{k}_現數')
                簿.量名[新量] = None
                fid_ev = f'MX{句號}ev{idx_e}'
                if 方向 == '增':
                    簿.事實.append(('加總', fid_ev, t, 新量, [舊量, 變量]))
                else:
                    簿.事實.append(('加總', fid_ev, t, 舊量, [新量, 變量]))
                新增ID.append(fid_ev)
                表.記('聯立', ('類', k), '現數', 新量, 句號, 註=問鍵)
                表.標展開('聯立', ('增減', idx_e))
                k_esc = re.escape(k)
                _註冊問標(讀者, 問鍵, [f'(?i)\\bhow\\s+many\\s+{k_esc}s?\\b', f'(?i)\\bnumber\\s+of\\s+{k_esc}s?\\b'], 新量, 優先=True)
                結構['_登量'], 結構['_登物'] = (新量, k)
                變動 = True
    for r in 表.查('聯立', None, '未辨異動'):
        k = r.get('註')
        if not k:
            continue
        r_現 = 表.末('聯立', ('類', k), '現數')
        if r_現 is not None and r_現.get('註'):
            _移除問標(讀者, r_現['註'])
    for fid in 新增ID:
        教材.註(簿, fid, *_教)
    return None

def 收尾檢查(讀者, 項: dict):
    import 子表
    表 = 子表.取(讀者.簿)
    r_總數 = 表.末('聯立', _主鍵, '總數')
    r_總值 = 表.末('聯立', _主鍵, '總值')
    單類列 = 表.查('聯立', None, '單類屬性')
    if not 表.展開過('聯立', '聯立') and (len(單類列) >= 2 or r_總數 is not None):
        if r_總值 is None or r_總數 is None:
            return '【規則守門】二元配置題缺少總個數或總值，無法聯立求解'
    return None
