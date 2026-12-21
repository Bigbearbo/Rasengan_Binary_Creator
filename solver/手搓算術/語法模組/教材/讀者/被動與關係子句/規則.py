# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名 = _表['名']
_流出不限 = set(_表.get('被動流出_不限施事') or [])
_他取 = set(_表.get('被動他取') or [])
_流入 = set(_表.get('被動流入') or [])
_關係失 = set(_表.get('關係失詞') or [])
_代名 = set(_表.get('代名詞') or [])

def _去冠詞(s: str) -> str:
    low = s.strip()
    for p in _表.get('冠詞前綴') or []:
        if low.lower().startswith(p):
            return low[len(p):].strip()
    return low

def _找唯一帳主(讀者, 物幹: str):
    候 = [主 for 主, 物 in 讀者.見 if 物 == 物幹]
    if len(候) == 1:
        return 候[0]
    return None

def _寫移轉(讀者, 句號: int, x, 主: str, 物幹: str, 方向: str, 角色: str):
    import 教材
    簿 = 讀者.簿
    實 = 簿.人號(主)
    物號 = 簿.物號(物幹)
    讀者.t += 1
    ID = f'P{句號}.t{讀者.t}'
    if 方向 == '失':
        簿.事實.append(('移轉', ID, 讀者.t, 實, '外', 物號, x[2]))
    else:
        簿.事實.append(('移轉', ID, 讀者.t, '外', 實, 物號, x[2]))
    讀者.登記(句號, x, f'{實}.{物號}@t{讀者.t}', 主, 物幹, 角色, ID)
    教材.註(簿, ID, _名)
    return None

def _讀被動移轉(讀者, 句號: int, 句: str, m):
    import 每句出事實 as M
    數們 = M._數們(句)
    if len(數們) != 1:
        return '不歸：被動移轉句要恰好一個題給數'
    pp = m.group('pp').lower()
    if pp not in _流出不限 | _他取 | _流入:
        return f'不歸：被動動詞 {pp} 不在語義表'
    物幹 = M._幹(m.group('y'))
    主 = _找唯一帳主(讀者, 物幹)
    if not 主:
        return f'【規則守門】被動移轉找不到 {物幹} 的唯一既有帳主'
    agent = m.group('agent').lower()
    if pp in _流出不限:
        方向 = '失'
    elif pp in _流入:
        方向 = '得'
    else:
        方向 = '得' if agent == 主.lower() else '失'
    return _寫移轉(讀者, 句號, 數們[0], 主, 物幹, 方向, '被動移轉')

def _讀關係子句移轉(讀者, 句號: int, 句: str, m):
    import 每句出事實 as M
    數們 = M._數們(句)
    if len(數們) != 1:
        return '不歸：關係子句移轉要恰好一個題給數'
    v = re.sub('\\s+', ' ', m.group('v').lower()).strip()
    if v not in _關係失:
        return f'不歸：關係子句動詞 {v} 不在流出表'
    物幹 = M._幹(m.group('y'))
    s_raw = _去冠詞(m.group('s'))
    if s_raw.lower() in _代名:
        主 = getattr(讀者, '末名', None) or _找唯一帳主(讀者, 物幹)
    else:
        主 = s_raw
    if not 主 or (主, 物幹) not in 讀者.見:
        return f'【規則守門】關係子句移轉找不到 ({主}, {物幹}) 的既有初始帳'
    return _寫移轉(讀者, 句號, 數們[0], 主, 物幹, '失', '關係子句移轉')

def _讀關係子句被動(讀者, 句號: int, 句: str, m):
    import 每句出事實 as M
    數們 = M._數們(句)
    if len(數們) != 1:
        return '不歸：關係子句被動要恰好一個題給數'
    pp = m.group('pp').lower()
    if pp not in _流出不限:
        return f'不歸：關係子句被動動詞 {pp} 不在流出表'
    物幹 = M._幹(m.group('y'))
    主 = _找唯一帳主(讀者, 物幹)
    if not 主:
        return f'【規則守門】關係子句被動找不到 {物幹} 的唯一既有帳主'
    return _寫移轉(讀者, 句號, 數們[0], 主, 物幹, '失', '關係子句被動')

def 讀(讀者, 句號: int, 句: str):
    s = 句.strip()
    句型 = _表.get('句型') or {}
    for 型, 函 in (('被動移轉', _讀被動移轉), ('關係子句移轉', _讀關係子句移轉), ('關係子句被動', _讀關係子句被動)):
        pat = 句型.get(型)
        if not pat:
            continue
        m = re.match(pat, s, re.I)
        if m:
            return 函(讀者, 句號, s, m)
    return '不歸'
