# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名 = '流率句'
_快: dict = {}

def _式(區: str, 鍵: str):
    k = (區, 鍵)
    if k not in _快:
        _快[k] = re.compile(_表[區][鍵].replace('{率尾}', _表['率尾']).replace('{容器}', _表['容器']))
    return _快[k]

def _時(w):
    return (_表.get('時單位') or {}).get((w or '').lower())

def _去冠(w: str) -> str:
    return re.sub('(?i)^(?:an empty|the empty|the|an|a)\\s+', '', (w or '').strip())

def _數x(句: str, 文: str):
    import 每句出事實 as M
    for x in M._數們(句):
        if x[3] == 文:
            return x
    return None

def _子表(簿):
    import 子表
    return 子表.取(簿)

def _時長們(簿) -> list:
    出 = []
    for r in _子表(簿).查('流率', 屬性='時長'):
        k = r['實體鍵'][1]
        出.append((*(k if isinstance(k, tuple) else (k, None)), r['量號']))
    return 出

def _時長表(簿, 帳主=None) -> dict:
    import 具名實體
    名 = 帳主 if 帳主 and 具名實體.拆(帳主) else None
    全 = _時長們(簿)
    if 帳主 is None and len({n for _, n, _ in 全}) == 1:
        名 = 全[0][1]
    return {單: T for 單, n, T in 全 if n == 名}

def _時長量(讀者, 單: str, 句號=None, 帳主=None) -> str:
    簿 = 讀者.簿
    表 = _子表(簿)
    import 具名實體
    鍵 = ('過程', (單, 帳主)) if 帳主 and 具名實體.拆(帳主) else ('過程', 單)
    r = 表.末('流率', 鍵, '時長')
    if r:
        return r['量號']
    T = 簿.新量名('T')
    簿.量名[T] = None
    表.記('流率', 鍵, '時長', T, 句號)
    return T

def _裝置鍵(簿, 裝: str) -> tuple:
    return _子表(簿).實體(簿, '裝置', 裝)

def _裝置(簿, 鍵) -> dict:
    表 = _子表(簿)
    開 = 表.末('裝置', 鍵, '開時')
    if not 開:
        return {}
    d = dict(開['註'] or {})
    d.update(開時=開['量號'], 關時=表.末('裝置', 鍵, '關時')['量號'], 狀態=表.末('裝置', 鍵, '狀態')['註'], 句=開['出處句'])
    return d

def _裝置名(型: str, gd: dict, 向: str, 帳主: str) -> str:
    if gd.get('裝'):
        return gd['裝'].lower()
    import 具名實體
    動 = (gd.get('動') or '').lower()
    裝 = (_表.get('動詞裝置') or {}).get(動) or _表['預設裝置'][向]
    return f'{帳主} {裝}' if 具名實體.拆(帳主) else 裝

def _找裝置(簿, 詞: str):
    詞 = 詞.lower()
    名 = _號到名(簿)
    鍵們 = _子表(簿).列實體('裝置')
    for 鍵 in 鍵們:
        if (鍵[1] if 鍵[0] == '裝置' else str(名.get(鍵[1], '')).lower()) == 詞:
            return 鍵
    候 = [鍵 for 鍵 in 鍵們 if 詞 in (_表.get('裝置同類') or {}).get(_裝置(簿, 鍵).get('向'), [])]
    return 候[0] if len(候) == 1 else None

def _號到名(簿) -> dict:
    return {v: k for k, v in 簿.人.items()}

def _唯一帳主(讀者, 物: str):
    簿 = 讀者.簿
    號 = 簿.物號(物)
    主們 = set()
    for f in 簿.事實:
        if f[0] == '量' and f[4] == 號:
            主們.add(f[3])
        elif f[0] == '移轉' and f[5] == 號:
            主們 |= {f[3], f[4]}
    主們.discard('外')
    表 = _子表(簿)
    主們 |= {k[1] for k in 表.列實體('容器滿載') if 表.末('容器滿載', k, '容量')['物號'] == 號}
    if len(主們) != 1:
        return None
    return _號到名(簿).get(主們.pop())

def _寫流(讀者, 句號: int, 句: str, 帳主: str, 物: str, x, 單: str, 向: str, 裝: str):
    import 教材
    簿 = 讀者.簿
    T = _時長量(讀者, 單, 句號, 帳主)
    表 = _子表(簿)
    if 帳主 == 裝:
        簿.人號(帳主)
    鍵 = _裝置鍵(簿, 裝)
    if _裝置(簿, 鍵):
        return f'不歸：裝置 {裝} 已經有一筆率（同一個裝置兩個流率要分開說是哪個）'
    開, 關 = (簿.新量名('開'), 簿.新量名('關'))
    簿.量名[開], 簿.量名[關] = (None, None)
    ID1 = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('加總', ID1, 讀者.t, T, [開, 關]))
    簿.行角色[ID1] = f'角色=開關分段 句{句號} 裝置={裝}'
    教材.註(簿, ID1, _名)
    表.記('裝置', 鍵, '開時', 開, 句號, 物號=簿.物號(物), 註={'帳主': 帳主, '向': 向, '物': 物, '單': 單, '率': str(x[2])})
    表.記('裝置', 鍵, '關時', 關, 句號)
    表.記('裝置', 鍵, '狀態', None, 句號, 註='未說')
    T = 開
    if re.search(_表['句型']['空'], 句) and (帳主, 物) not in 讀者.見:
        ID0 = f'S{句號}.{len(簿.事實) + 1}'
        簿.事實.append(('量', ID0, 0, 簿.人號(帳主), 簿.物號(物), 0))
        簿.行角色[ID0] = f'角色=空容器 句{句號} "empty"'
        教材.註(簿, ID0, _名)
        讀者.見.add((帳主, 物))
    g = 簿.新量名('g')
    簿.量名[g] = None
    ID = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('率', ID, 讀者.t, g, T, 簿.物號(物), x[2]))
    讀者.登記(句號, x, f'率@t{讀者.t}', 帳主, 物, '流率', ID)
    教材.註(簿, ID, _名)
    甲, 乙 = ('外', 帳主) if 向 == '進' else (帳主, '外')
    讀者.移轉(句號, (None, None, g, ''), 甲, 乙, 物, '流率')
    教材.註(簿, 簿.事實[-1][1], _名)
    return None

def _留收尾(讀者):
    待 = getattr(讀者, '待收尾', None)
    if 待 is None:
        讀者.待收尾 = 待 = []
    if not any((名 == _名 for 名, _ in 待)):
        待.append((_名, None))

def _容器們(讀者, 容, 物: str, 同) -> list:
    import 具名實體
    if not 容 or 容.lower() == 'it':
        主 = _唯一帳主(讀者, 物)
        return 同 or ([主] if 主 else [])
    if 具名實體.拆(容):
        return [具名實體.名(*具名實體.拆(容))]
    m = re.match('(?i)each ([a-z]+)$', 容)
    名們 = [n for n in 讀者.簿.人 if 具名實體.拆(str(n)) and 具名實體.心(str(n)) == 具名實體.心(容)]
    if m:
        return 名們 if len(名們) >= 2 else []
    if len(名們) >= 2:
        return []
    return 名們 or [_去冠(容)]

def _讀流(讀者, 句號: int, s: str, 起: int, 迄: int, 同):
    import 每句出事實 as M
    段 = s[起:迄]
    for 型 in ('流入', '流出', '裝置進', '裝置出'):
        m = _式('句型', 型).match(段)
        if not m:
            continue
        單 = _時(m['t'])
        if not 單:
            return '不歸：per 後面不是時間單位'
        數們 = [x for x in M._數們(s) if 起 <= x[0] < 迄]
        x = next((x for x in 數們 if x[0] == 起 + m.start('n')), None)
        gd = m.groupdict()
        長 = next((y for y in 數們 if gd.get('長') and y[0] == 起 + m.start('長')), None)
        if x is None or len(數們) != 1 + (長 is not None):
            return '不歸：流率句要恰好一個題給數'
        物 = M._幹(m['u'].lower())
        主們 = _容器們(讀者, gd.get('容') or gd.get('容2'), 物, 同)
        向 = '進' if 型 in ('流入', '裝置進') else '出'
        if not 主們:
            import 具名實體
            if any((具名實體.拆(str(n)) for n in 讀者.簿.人)):
                return '【規則守門】流率句：有好幾個容器，沒說是哪一個'
            return '不歸：流率句找不到是哪個容器（簿上要恰一個）'
        for 帳主 in 主們:
            因 = _寫流(讀者, 句號, 段, 帳主, 物, x, 單, 向, _裝置名(型, gd, 向, 帳主))
            if 因:
                return 因
        if 長:
            因 = _定時長(讀者, gd['長'], gd['長單'])
            if 因:
                return 因
            讀者.登記(句號, 長, '時長', '', '時長', '時長', f'S{句號}.T')
        _留收尾(讀者)
        return 主們
    return None

def 讀(讀者, 句號: int, 句: str):
    s = 句.strip()
    m = re.match(_表['接流出'], s)
    if m:
        前 = _讀流(讀者, 句號, s, m.start('前'), m.end('前'), None)
        if isinstance(前, list):
            後 = _讀流(讀者, 句號, s, m.start('後'), m.end('後'), 前)
            return None if isinstance(後, list) else 後
    else:
        前 = _讀流(讀者, 句號, s, 0, len(s), None)
        if isinstance(前, list):
            return None
    if 前:
        return 前
    m = _式('句型', '關閉').match(s)
    if m:
        return _讀關閉(讀者, 句號, s, m)
    if not _時長們(讀者.簿):
        return '不歸：前面沒有讀進流率句'
    if _缺流速(s):
        return f'【規則守門】流率句：說了有水流進／流出，沒說多快：{s[:60]}'
    m = _式('句型', '時長').match(s)
    if not m:
        m = _式('句型', '裸時長').match(s)
    if m and _時(m['t']):
        x = _數x(s, m['n'])
        for T in [T for 單, _, T in _時長們(讀者.簿) if 單 == _時(m['t'])] or [_時長量(讀者, _時(m['t']), 句號)]:
            if 讀者.簿.量名.get(T) not in (None, x[2]):
                return '【規則守門】流率句：同一段時長給了兩個不同的數'
            讀者.簿.量名[T] = x[2]
        讀者.登記(句號, x, T, '', '時長', '時長', f'S{句號}.T')
        _留收尾(讀者)
        return None
    return '不歸'

def _讀關閉(讀者, 句號: int, s: str, m):
    import 教材
    from fractions import Fraction as F
    簿 = 讀者.簿
    鍵 = _找裝置(簿, m['裝'])
    if not 鍵:
        return '不歸：關閉句對不到前面說過的裝置'
    子 = _裝置(簿, 鍵)
    if 子['狀態'] != '未說':
        return '【規則守門】流率句：同一個裝置的開關狀態說了兩次'
    if m['n']:
        if _時(m['t']) != 子['單']:
            return '不歸：關閉時段的單位跟率的單位不同'
        x = _數x(s, m['n'])
        簿.量名[子['關時']] = F(m['n'])
        讀者.登記(句號, x, 子['關時'], m['裝'], '時長', '關閉時段', f'S{句號}.關')
        狀態 = f"前{m['n']}{子['單']}關"
    else:
        ID = f'S{句號}.{len(簿.事實) + 1}'
        簿.事實.append(('比較', ID, 讀者.t, 子['關時'], _時長表(簿, 子['帳主'])[子['單']], 簿.物號(子['單']), '等', ''))
        簿.行角色[ID] = f"角色=整段關閉 句{句號} 裝置={m['裝']}"
        教材.註(簿, ID, _名)
        狀態 = '全程關'
    _子表(簿).記('裝置', 鍵, '狀態', None, 句號, 註=狀態)
    _留收尾(讀者)
    return None

def _定時長(讀者, n: str, t: str):
    from fractions import Fraction as F
    單 = _時(t)
    if not 單:
        return '不歸：時間單位看不懂'
    v = F(n)
    for T in [T for 單2, _, T in _時長們(讀者.簿) if 單2 == 單] or [_時長量(讀者, 單)]:
        if 讀者.簿.量名.get(T) not in (None, v):
            return '【規則守門】流率句：題身和問句給的時長不一樣'
        讀者.簿.量名[T] = v
    return None

def 到界(問句: str):
    d = _表['到界問']
    for i, p in enumerate(d['型']):
        k = ('到界問', i)
        if k not in _快:
            for 片 in ('頭', '容', '界'):
                p = p.replace('{' + 片 + '}', d[片])
            _快[k] = re.compile(p)
        m = _快[k].match((問句 or '').strip())
        if m:
            return (m, next((k2 for k2, 詞們 in _表['界'].items() if m['界'].lower() in 詞們)))
    return None

def 讀到界問(讀者, 問句: str):
    import 教材
    到 = 到界(問句)
    簿 = 讀者.簿
    時長們 = _時長們(簿)
    if not 到:
        return 讀裝到問(讀者, 問句)
    if not 時長們:
        return '不歸'
    m, 界 = 到
    表 = _子表(簿)
    import 具名實體
    候 = {(d['帳主'], d['物']) for d in (_裝置(簿, k) for k in 表.列實體('裝置')) if d}
    if m['c']:
        候 = {x for x in 候 if (x[0].lower() == m['c'].lower() if 具名實體.拆(m['c']) else 具名實體.心(x[0]) == 具名實體.心(m['c']))}
    if len(候) != 1:
        return f'【規則守門】流率句：到{界}問的容器對到 {len(候)} 個（不猜）'
    if not (m['c'] and 具名實體.拆(m['c'])) and len([n for n in 簿.人 if 具名實體.拆(str(n))]) > 1:
        return '【規則守門】流率句：有好幾個容器，問句沒說是哪一個'
    主, 物 = 候.pop()
    時長們 = _時長表(簿, 主)
    單 = m['t'] or m['t2']
    T = 時長們.get(_時(單)) if 單 else next(iter(時長們.values())) if len(時長們) == 1 else None
    if not T:
        return '【規則守門】流率句：問的時間單位跟率的單位對不上'
    人, 物號 = (簿.人號(主), 簿.物號(物))
    if not any((f[0] == '量' and f[3] == 人 and (f[4] == 物號) and ((簿.量角色.get(f[5]) or {}).get('角色') != '起始') for f in 簿.事實)):
        return '【規則守門】流率句：沒說容器現在有多少，算不出多久到' + 界
    標 = 0
    if 界 == '空' and all((簿.量名.get(f[5]) == 0 for f in 簿.事實 if f[0] == '量' and f[3] == 人 and (f[4] == 物號))):
        return '【規則守門】流率句：容器本來就是空的，問多久到空沒有意義'
    if 界 == '滿':
        格 = 表.末('容器滿載', ('人', 人), '容量')
        if not 格 or 格['物號'] != 物號:
            return '【規則守門】流率句：沒說容器滿的時候裝多少'
        標 = 格['量號']
    讀者.t += 1
    ID = f'Q.{len(簿.事實) + 1}'
    簿.事實.append(('量', ID, 讀者.t, 人, 物號, 標))
    簿.行角色[ID] = f'''角色=到{界} 問句 "{m['界']}"'''
    教材.註(簿, ID, _名)
    簿.問 = T
    return None

def 讀剩多少問(讀者, 問句: str):
    簿 = 讀者.簿
    m = _式('問型', '剩多少問').match((問句 or '').strip())
    if not m:
        return '不歸'
    表 = _子表(簿)
    候 = {(d['帳主'], d['物']) for d in (_裝置(簿, k) for k in 表.列實體('裝置')) if d}
    if len(候) != 1:
        return '不歸'
    主, 物 = 候.pop()
    if 主.lower().split()[-1] != m['c'].lower().split()[-1]:
        return '不歸'
    文 = ' '.join(getattr(讀者, '句們', None) or [])
    if not re.search('(?i)\\b' + re.escape(物) + 's? of ' + re.escape(m['w']) + '\\b', 文):
        return '不歸'
    簿.問 = f'{簿.人號(主)}.{簿.物號(物)}'
    return None

def 讀裝到問(讀者, 問句: str):
    import 教材
    import 每句出事實 as M
    from fractions import Fraction as F
    簿 = 讀者.簿
    時長們 = _時長表(簿)
    m = 時長們 and _式('問型', '時長問').match((問句 or '').strip())
    if not m:
        return 讀剩多少問(讀者, 問句) if 時長們 else '不歸'
    if m['t'] or m['t2']:
        T問 = 時長們.get(_時(m['t'] or m['t2']))
        if not T問:
            return '【規則守門】流率句：問的時間單位跟率的單位對不上'
    else:
        T問, 因 = _子表(簿).綁問('流率', '時長')
        if 因:
            return 因
    物 = M._幹(m['u'].lower())
    帳主 = _去冠(m['主']) if m['主'] else _唯一帳主(讀者, 物)
    if not 帳主:
        return '不歸：時長問找不到是哪個帳主'
    讀者.t += 1
    ID = f'Q.{len(簿.事實) + 1}'
    簿.事實.append(('量', ID, 讀者.t, 簿.人號(帳主), 簿.物號(物), F(m['n'])))
    簿.行角色[ID] = f'''角色=目標量 問句 "{m['n']}"'''
    教材.註(簿, ID, _名)
    簿.問 = T問
    return None

def _缺流速(句: str) -> bool:
    return not re.search('\\d', 句) and any((re.search(q, 句) for q in _表['缺流速'])) and (not re.search(_表['沒在流'], 句))

def 收尾(讀者, 項):
    簿 = 讀者.簿
    表 = _子表(簿)
    for 句 in (getattr(讀者, '句們', None) or [])[:-1]:
        if _缺流速(句):
            return f'【規則守門】流率句：說了有水流進／流出，沒說多快：{句[:60]}'
    for 鍵 in 表.列實體('裝置'):
        子 = _裝置(簿, 鍵)
        if 子 and 子['狀態'] == '未說' and (簿.量名.get(子['關時']) is None):
            簿.量名[子['關時']] = 0
            表.記('裝置', 鍵, '狀態', None, None, 註='預設全開')
    問句 = (getattr(讀者, '句們', None) or [''])[-1]
    過程 = _時長們(簿)
    問的 = next((n for _, n, T in 過程 if T == 簿.問), None)
    for 單, 名, T in 過程:
        if 簿.量名.get(T) is not None or 簿.問 == T or (問的 and 名 and (名 != 問的)):
            continue
        for m in re.finditer('(?i)\\b(?:after|in|for|at the end of)\\s+(\\d+(?:\\.\\d+)?)\\s+([a-z]+)', 問句):
            if _時(m.group(2)) == 單:
                因 = _定時長(讀者, m.group(1), m.group(2))
                if 因:
                    return 因
                break
        if 簿.量名.get(T) is None:
            return '【漏讀】流率句：沒給時長（流了多久／做了多久）'
    return None
