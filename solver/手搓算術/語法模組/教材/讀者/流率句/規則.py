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
        _快[k] = re.compile(_表[區][鍵].replace('{率尾}', _表['率尾']))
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

def _時長表(簿) -> dict:
    import 子表
    return {r['實體鍵'][1]: r['量號'] for r in 子表.取(簿).查('流率', 屬性='時長')}

def _時長量(讀者, 單: str, 句號=None) -> str:
    簿 = 讀者.簿
    表 = _子表(簿)
    r = 表.末('流率', ('過程', 單), '時長')
    if r:
        return r['量號']
    T = 簿.新量名('T')
    簿.量名[T] = None
    表.記('流率', ('過程', 單), '時長', T, 句號)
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
    if 型 == '產出':
        return 帳主
    if gd.get('裝'):
        return gd['裝'].lower()
    動 = (gd.get('動') or '').lower()
    return (_表.get('動詞裝置') or {}).get(動) or _表['預設裝置'][向]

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
    if len(主們) != 1:
        return None
    return _號到名(簿).get(主們.pop())

def _寫流(讀者, 句號: int, 句: str, 帳主: str, 物: str, x, 單: str, 向: str, 裝: str):
    import 教材
    簿 = 讀者.簿
    T = _時長量(讀者, 單, 句號)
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

def 讀(讀者, 句號: int, 句: str):
    import 每句出事實 as M
    s = 句.strip()
    for 型 in ('流入', '流出', '裝置進', '裝置出', '產出'):
        m = _式('句型', 型).match(s)
        if not m:
            continue
        單 = _時(m['t'])
        if not 單:
            return '不歸：per 後面不是時間單位'
        x = _數x(s, m['n'])
        if x is None or len(M._數們(s)) != 1:
            return '不歸：流率句要恰好一個題給數'
        物 = M._幹(m['u'].lower())
        gd = m.groupdict()
        if 型 == '產出':
            帳主 = 讀者.主(gd['主'])
            向 = '進'
        else:
            容 = gd.get('容') or gd.get('容2')
            帳主 = _去冠(容) if 容 else _唯一帳主(讀者, 物)
            向 = '進' if 型 in ('流入', '裝置進') else '出'
        if not 帳主:
            return '不歸：流率句找不到是哪個容器（簿上要恰一個）'
        因 = _寫流(讀者, 句號, s, 帳主, 物, x, 單, 向, _裝置名(型, gd, 向, 帳主))
        if 因:
            return 因
        _留收尾(讀者)
        return None
    m = _式('句型', '關閉').match(s)
    if m:
        return _讀關閉(讀者, 句號, s, m)
    m = _式('句型', '時長').match(s)
    if not m and _時長表(讀者.簿):
        m = _式('句型', '裸時長').match(s)
    if m and _時(m['t']):
        x = _數x(s, m['n'])
        T = _時長量(讀者, _時(m['t']), 句號)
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
        簿.事實.append(('比較', ID, 讀者.t, 子['關時'], _時長表(簿)[子['單']], 簿.物號(子['單']), '等', ''))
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
    T = _時長量(讀者, 單)
    v = F(n)
    if 讀者.簿.量名.get(T) not in (None, v):
        return '【規則守門】流率句：題身和問句給的時長不一樣'
    讀者.簿.量名[T] = v
    return None

def _產量們(讀者, 物: str) -> dict:
    簿 = 讀者.簿
    號 = 簿.物號(物)
    乘積 = {f[3] for f in 簿.事實 if f[0] == '率'}
    名 = _號到名(簿)
    out: dict = {}
    for f in 簿.事實:
        if f[0] == '移轉' and f[3] == '外' and (f[5] == 號) and (f[6] in 乘積):
            out.setdefault(名.get(f[4]), []).append(f[6])
    return out

def 讀問(讀者, 問句: str):
    import 教材
    import 每句出事實 as M
    簿 = 讀者.簿
    時長們 = _時長表(簿)
    if not 時長們:
        return '不歸：題身沒有流率句'
    s = 問句.strip()
    m = _式('問型', '時長問').match(s)
    if m:
        if m['t'] or m['t2']:
            單 = _時(m['t'] or m['t2'])
            if not 單 or 單 not in 時長們:
                return '不歸：問的時間單位跟率的單位對不上'
            T問 = 時長們[單]
        else:
            T問, 因 = _子表(簿).綁問('流率', '時長')
            if 因:
                return 因
        物 = M._幹(m['u'].lower())
        帳主 = (讀者.主(m['主']) if m['主'] and m['主'][0].isupper() and (not m['主'].startswith('The')) else _去冠(m['主'])) if m['主'] else _唯一帳主(讀者, 物)
        if not 帳主:
            return '不歸：時長問找不到是哪個帳主'
        from fractions import Fraction as F
        讀者.t += 1
        ID = f'Q.{len(簿.事實) + 1}'
        簿.事實.append(('量', ID, 讀者.t, 簿.人號(帳主), 簿.物號(物), F(m['n'])))
        簿.行角色[ID] = f'''角色=目標量 問句 "{m['n']}"'''
        教材.註(簿, ID, _名)
        簿.問 = T問
        return None
    m = _式('問型', '末量問').match(s)
    if m:
        if m['n']:
            因 = _定時長(讀者, m['n'], m['t'])
            if 因:
                return 因
        帳主 = _去冠(m['容'])
        簿.問 = f"{簿.人號(帳主)}.{簿.物號(M._幹(m['u'].lower()))}@t{讀者.t}"
        return None
    m = _式('問型', '產差問').match(s)
    if m:
        if m['n']:
            因 = _定時長(讀者, m['n'], m['t'])
            if 因:
                return 因
        產 = _產量們(讀者, M._幹(m['u'].lower()))
        a, b = (讀者.主(m['A']), 讀者.主(m['B'], 受=True))
        if len(產.get(a) or []) != 1 or len(產.get(b) or []) != 1:
            return '不歸：產差問的兩個帳主要各有恰一筆率產量'
        ID = f'Q.{len(簿.事實) + 1}'
        簿.事實.append(('比較', ID, 讀者.t, 產[a][0], 產[b][0], 簿.物號(M._幹(m['u'].lower())), '大', ''))
        簿.行角色[ID] = '角色=問句前提 more…than'
        教材.註(簿, ID, _名)
        簿.問 = f'{產[a][0]} - {產[b][0]}'
        return None
    m = _式('問型', '產合問').match(s)
    if m:
        if m['n']:
            因 = _定時長(讀者, m['n'], m['t'])
            if 因:
                return 因
        產 = _產量們(讀者, M._幹(m['u'].lower()))
        if len(產) < 2 or any((len(v) != 1 for v in 產.values())):
            return '不歸：產合問要兩個以上帳主各有恰一筆率產量'
        簿.問 = ' + '.join((v[0] for v in 產.values()))
        return None
    return '不歸'

def 收尾(讀者, 項):
    簿 = 讀者.簿
    表 = _子表(簿)
    for 鍵 in 表.列實體('裝置'):
        子 = _裝置(簿, 鍵)
        if 子 and 子['狀態'] == '未說' and (簿.量名.get(子['關時']) is None):
            簿.量名[子['關時']] = 0
            表.記('裝置', 鍵, '狀態', None, None, 註='預設全開')
    問句 = (getattr(讀者, '句們', None) or [''])[-1]
    for 單, T in _時長表(簿).items():
        if 簿.量名.get(T) is not None or 簿.問 == T:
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
