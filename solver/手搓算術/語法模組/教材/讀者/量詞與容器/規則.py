# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名 = _表['名']

def _去冠詞(s: str) -> str:
    low = s.strip()
    for p in _表.get('冠詞前綴') or []:
        if low.lower().startswith(p):
            return low[len(p):].strip()
    return low

def _找容器底(讀者, 容器幹: str):
    簿 = 讀者.簿
    候 = []
    for k, c in 簿.數格.items():
        if c.get('物') == 容器幹:
            量名 = c.get('量名') or c.get('格')
            if 量名 and 量名 in 簿.量名:
                候.append((量名, c.get('主') or ''))
    if len(候) == 1:
        return 候[0]
    for 主, 物 in 讀者.見:
        if 物 == 容器幹:
            return (f'{簿.人號(主)}.{簿.物號(物)}', 主)
    return (None, None)

def _讀雙項容器率(讀者, 句號: int, 句: str, m):
    import 教材
    import 每句出事實 as M
    數們 = M._數們(句)
    if len(數們) != 2:
        return '不歸：雙項容器率要恰好兩個題給數'
    容器幹 = M._幹(m.group('c'))
    底, 主 = _找容器底(讀者, 容器幹)
    if not 底:
        return f'【規則守門】每個 {容器幹} 的雙項量找不到 {容器幹} 的數量'
    簿 = 讀者.簿
    問句 = (getattr(讀者, '句們', None) or [''])[-1].lower()
    問詞幹 = {M._幹(w) for w in re.findall('[a-z]+', 問句)}
    物幹們 = [M._幹(m.group('y1')), M._幹(m.group('y2'))]
    單問 = [g for g in 物幹們 if g in 問詞幹]
    只掛 = 單問[0] if len(單問) == 1 else None
    for idx, y_key in enumerate(('y1', 'y2')):
        物幹 = 物幹們[idx]
        if 只掛 is not None and 物幹 != 只掛:
            旁名 = f'旁{句號}_{idx + 1}'
            讀者.登記(句號, 數們[idx], 旁名, 主, 物幹, '未問屬性', f'Q{句號}.p{idx + 1}')
            讀者.率無關 = getattr(讀者, '率無關', set()) | {旁名}
            continue
        物號 = 簿.物號(物幹)
        總 = 簿.新量名('總')
        簿.量名[總] = None
        ID_r = f'Q{句號}.r{idx + 1}'
        簿.事實.append(('率', ID_r, 0, 總, 底, 物號, 數們[idx][2]))
        讀者.登記(句號, 數們[idx], 總, 主, 物幹, '率', ID_r)
        教材.註(簿, ID_r, _名)
        讀者.未接 = getattr(讀者, '未接', set()) | {總}
        讀者.率量 = list(getattr(讀者, '率量', None) or []) + [{'名': 總, '單位': m.group(y_key), '每': None, '知': False, '詞': [], 't': 0, '主文': '', '限': None}]
    getattr(讀者, '未接', set()).discard(底)
    for d in getattr(讀者, '率量', None) or []:
        if d.get('名') == 底:
            d['散'] = False
    return None

def 收尾(讀者, 項: dict):
    if 項.get('種') != '雙項容器率':
        return None
    未接 = getattr(讀者, '未接', None)
    if not isinstance(未接, set):
        return None
    總們 = 項.get('總們') or []
    已用 = [z for z in 總們 if z not in 未接]
    if 已用:
        for z in 總們:
            未接.discard(z)
    return None

def _讀裝箱加餘數(讀者, 句號: int, 句: str, m):
    import 教材
    import 每句出事實 as M
    數們 = M._數們(句)
    if len(數們) != 3:
        return '不歸：裝箱加餘數要恰好三個題給數'
    c1, c2 = (M._幹(m.group('c1')), M._幹(m.group('c2')))
    y1, y2 = (M._幹(m.group('y1')), M._幹(m.group('y2')))
    if c1 != c2 or y1 != y2:
        return '不歸：裝箱容器或物件前後不一致'
    簿 = 讀者.簿
    主 = _去冠詞(m.group('s'))
    實 = 簿.人號(主)
    物號 = 簿.物號(y1)
    箱 = 簿.新量名('箱')
    裝 = 簿.新量名('裝')
    餘 = 簿.新量名('餘')
    起 = 簿.新量名('起')
    簿.量名[箱], 簿.量名[裝], 簿.量名[餘], 簿.量名[起] = (數們[0][2], None, 數們[2][2], None)
    ID1, ID2, ID3 = (f'Q{句號}.r', f'Q{句號}.s', f'Q{句號}.q')
    簿.事實.append(('率', ID1, 0, 裝, 箱, 物號, 數們[1][2]))
    簿.事實.append(('加總', ID2, 0, 起, [裝, 餘]))
    簿.事實.append(('量', ID3, 0, 實, 物號, 起))
    讀者.見.add((主, y1))
    讀者.末名 = 主
    讀者.登記(句號, 數們[0], 箱, 主, c1, '容器數', ID1)
    讀者.登記(句號, 數們[1], 裝, 主, y1, '每箱量', ID1)
    讀者.登記(句號, 數們[2], 餘, 主, y1, '餘量', ID2)
    簿.行角色[ID3] = f'角色=初始量 句{句號}'
    for i in (ID1, ID2, ID3):
        教材.註(簿, i, _名)
    return None

def _讀散量加容器(讀者, 句號: int, 句: str, m):
    import 教材
    import 每句出事實 as M
    擋式 = _表.get('散量拆箱擋式')
    if 擋式 and re.search(擋式, getattr(讀者, '原文', '') or '', re.I):
        return '不歸：題內含拆箱或散量追蹤，交回一般讀法'
    數們 = M._數們(句)
    if len(數們) != 3:
        return '不歸：散量加容器要恰好三個題給數'
    y1, y2 = (M._幹(m.group('y1')), M._幹(m.group('y2')))
    if y1 != y2:
        return '不歸：散量與容器內物件不一致'
    c = M._幹(m.group('c'))
    簿 = 讀者.簿
    主 = _去冠詞(m.group('s'))
    實 = 簿.人號(主)
    物號 = 簿.物號(y1)
    散 = 簿.新量名('散')
    箱 = 簿.新量名('箱')
    裝 = 簿.新量名('裝')
    總 = 簿.新量名('總')
    簿.量名[散], 簿.量名[箱], 簿.量名[裝], 簿.量名[總] = (數們[0][2], 數們[1][2], None, None)
    ID1, ID2, ID3 = (f'Q{句號}.r', f'Q{句號}.s', f'Q{句號}.q')
    簿.事實.append(('率', ID1, 0, 裝, 箱, 物號, 數們[2][2]))
    簿.事實.append(('加總', ID2, 0, 總, [散, 裝]))
    簿.事實.append(('量', ID3, 0, 實, 物號, 總))
    讀者.見.add((主, y1))
    讀者.末名 = 主
    讀者.登記(句號, 數們[0], 散, 主, y1, '散量', ID2)
    讀者.登記(句號, 數們[1], 箱, 主, c, '容器數', ID1)
    讀者.登記(句號, 數們[2], 裝, 主, y1, '每箱量', ID1)
    簿.行角色[ID3] = f'角色=持有總量 句{句號}'
    for i in (ID1, ID2, ID3):
        教材.註(簿, i, _名)
    return None

def 讀(讀者, 句號: int, 句: str):
    s = 句.strip()
    句型 = _表.get('句型') or {}
    if 句型.get('裝箱缺每箱數') and re.match(句型['裝箱缺每箱數'], s, re.I):
        return '【規則守門】裝箱句缺少每箱件數'
    for 型, 函 in (('雙項容器率', _讀雙項容器率), ('裝箱加餘數', _讀裝箱加餘數), ('散量加容器', _讀散量加容器)):
        pat = 句型.get(型)
        if not pat:
            continue
        m = re.match(pat, s, re.I)
        if m:
            return 函(讀者, 句號, s, m)
    return '不歸'
