# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名 = _表['名']
_域 = '容器滿載'
_快: dict = {}

def _式(p: str):
    if p not in _快:
        x = p
        for 名, 片 in _表['片段'].items():
            x = x.replace('{' + 名 + '}', 片)
        _快[p] = re.compile(x)
    return _快[p]

def _單位(w: str):
    import 單位換算 as U
    u = U.單位(U.數後單位(w) or w)
    return u.english[0] if u is not None and u.dim.startswith('容量') and u.english else None

def _比(文: str):
    import 數
    文 = 文.strip()
    v = 數.取值(文, {'分數', '帶分數', '百分比', '分數詞'})
    if v is not None:
        return v
    m = re.fullmatch('(?i)(.+?) percent', 文)
    n = 數.取值(m[1], {'英文數詞'}) if m else None
    return n / 100 if n is not None else None

def _容量句(s: str):
    for 型 in ('容量', '容量是', '容量前置'):
        m = _式(_表['句型'][型]).match(s)
        if m and _單位(m['u']):
            return m
    return None

def _尺寸句(s: str):
    return next((m for p in _表['句型']['尺寸'] if (m := _式(p).match(s))), None)

def _介紹句(s: str):
    return _容量句(s) or _尺寸句(s)

def _題單位(讀者):
    句們 = [x.strip() for x in getattr(讀者, '句們', None) or ['']]
    找 = lambda ss: {u for s in ss for w in re.findall(_表['單位位置'], s) if (u := _單位(w))}
    們 = 找(句們[:-1]) or 找(句們[-1:])
    return 們.pop() if len(們) == 1 else None

def _要滿容量(讀者) -> bool:
    句們 = [x.strip() for x in getattr(讀者, '句們', None) or ['']]
    餘 = [x for x in 句們[:-1] if not _尺寸句(x)]
    return bool(_有滿載(讀者) or _問到界(讀者) or 餘 or _還差問(句們[-1]))

def _還差問(問句: str):
    return _式(_表['問型']['還差']).match(問句.strip()) or _式(_表['問型']['還能裝']).match(問句.strip())

def _尺寸容量(簿, m, 單: str):
    import 圖形
    邊們 = [(n, u if u and 圖形._長度mm(u) else '') for n, u in re.findall('(\\d+(?:\\.\\d+)?)(?: ([a-z]+))?', m['寸'], re.I)]
    尾 = next((u for _, u in reversed(邊們) if u), '')
    a, b, c = [f'{n} {u or 尾}'.strip() for n, u in 邊們]
    記 = 圖形._圖形記(f'A rectangular box is {a} long, {b} wide, and {c} high. What is its volume in {單}s?') if 尾 else None
    舊問 = 簿.問
    if 記 is None or not 圖形._交_圖形(簿, 記, None):
        return f'【規則守門】容器的長寬高換不成 {單}'
    cap, 簿.問 = (簿.問, 舊問)
    return cap

def _容名(讀者, 名: str) -> str:
    import 具名實體
    if 具名實體.拆(名):
        return 具名實體.名(*具名實體.拆(名))
    心 = 名.split()[-1].lower()
    全 = {m['c'].lower() for x in getattr(讀者, '句們', None) or [] if (m := _介紹句(x.strip())) and m['c'].lower().split()[-1] == 心}
    return 心 if len(全) <= 1 else 名.lower()

def _後(m):
    return next(((m[g], m.start(g)) for g in ('後', '後接') if m.groupdict().get(g)), None)

def _有滿載(讀者) -> bool:
    for x in getattr(讀者, '句們', None) or []:
        m = _介紹句(x.strip())
        if _式(_表['句型']['滿載']).match(x.strip()) or (m and _後(m)):
            return True
    return False

def _問到界(讀者) -> bool:
    import 教材
    return bool(教材.規則('流率句').到界((getattr(讀者, '句們', None) or [''])[-1]))

def _找容(表, 名):
    鍵們 = 表.列實體(_域)
    import 具名實體
    if 名:
        註 = lambda k: 表.末(_域, k, '容量')['註']
        鍵們 = [k for k in 鍵們 if (註(k).lower() == 名.lower() if 具名實體.拆(名) else 具名實體.心(註(k)) == 具名實體.心(名))]
    if len(鍵們) == 1:
        return (鍵們[0], None)
    return (None, '【規則守門】容器沒說滿的時候裝多少，滿載比例算不出現量' if not 鍵們 else '【規則守門】有多個容器，沒說是哪一個')

def _登(讀者, 句號, 句, 範圍, 格, 主, 物, 角色, ID):
    import 每句出事實 as M
    for x in M._數們(句):
        if 範圍[0] <= x[0] < 範圍[1]:
            讀者.登記(句號, x, 格, 主, 物, 角色, ID)

def _寫(簿, 種, *欄):
    import 教材
    ID = f'FL.{len(簿.事實) + 1}'
    簿.事實.append((種, ID, *欄))
    教材.註(簿, ID, _名)
    return ID

def _寫滿載(讀者, 句號, 句, m, 偏, 鍵):
    import 子表
    簿, 表 = (讀者.簿, 子表.取(讀者.簿))
    格 = 表.末(_域, 鍵, '容量')
    p = F(1) if m['全'] else _比(m['比'])
    if p is None:
        return f'【規則守門】「{句.strip()[:50]}」滿載多少讀不出（不猜）'
    if not 0 < p <= 1:
        return f'【規則守門】滿載比例 {p} 不在 0～1'
    if 表.末(_域, 鍵, '初'):
        return '【規則守門】同一個容器的滿載比例說了兩次'
    cap, 物, 主 = (格['量號'], 格['物號'], 格['註'])
    初 = 簿.新量名('初')
    簿.量名[初] = None
    if m['空']:
        空 = 簿.新量名('空')
        簿.量名[空] = None
        ID = _寫(簿, '比較', 0, 空, cap, 物, '倍', p)
        _寫(簿, '加總', 0, cap, [初, 空])
    else:
        ID = _寫(簿, '比較', 0, 初, cap, 物, '倍', p)
    _寫(簿, '量', 0, 鍵[1], 物, 初)
    if m['比']:
        _登(讀者, 句號, 句, (偏 + m.start('比'), 偏 + m.end('比')), '比較@t0', 主, 讀者.物最近, '滿載比例', ID)
    表.記(_域, 鍵, '初', 初, 句號, 物號=物)
    待 = getattr(讀者, '待收尾', None)
    if 待 is None:
        讀者.待收尾 = 待 = []
    待.append((_名, 鍵))
    return None

def _寫空(讀者, 句號, 鍵):
    import 子表
    簿, 表 = (讀者.簿, 子表.取(讀者.簿))
    初 = 簿.新量名('初')
    簿.量名[初] = 0
    _寫(簿, '量', 0, 鍵[1], 表.末(_域, 鍵, '容量')['物號'], 初)
    表.記(_域, 鍵, '初', 初, 句號)

def _讀空(讀者, 句號, 名們, 表):
    import 具名實體
    if not any((_介紹句(x.strip()) for x in getattr(讀者, '句們', None) or [])):
        return '不歸：題目沒說容器裝多少'
    for 名 in 名們:
        if 表.列實體(_域) and (not 具名實體.拆(名)):
            鍵, 因 = _找容(表, None if 名.lower() == 'it' else re.sub('(?i)^(?:the|an?) ', '', 名))
        else:
            鍵 = next((k for k in 表.列實體(_域) if 表.末(_域, k, '容量')['註'].lower() == 名.lower()), None)
            因 = None if 具名實體.拆(名) else '不歸：空的是什麼還沒介紹'
        if 因:
            return 因
        if 鍵:
            if 表.末(_域, 鍵, '初'):
                return '【規則守門】同一個容器的滿載比例說了兩次'
            _寫空(讀者, 句號, 鍵)
        else:
            表.記('容器空', ('名', 名.lower()), '空', None, 句號)
    return None

def 讀句(讀者, 句號: int, 句: str):
    import 子表
    s = 句.strip()
    簿, 表 = (讀者.簿, 子表.取(讀者.簿))
    m = _介紹句(s)
    if m:
        寸 = m.groupdict().get('寸')
        if 寸 and (not (_題單位(讀者) and _要滿容量(讀者))):
            return '不歸：沒說水用什麼單位量，或只問這個容器能裝多少'
        if not 寸 and (not _有滿載(讀者)) and (m.groupdict().get('持') and m['質'] or not _問到界(讀者)):
            return '不歸：題目沒說滿載比例、也沒問到空／到滿，holds N liters of water 照原讀法'
        import 具名實體
        名 = m['c']
        if m.re is _式(_表['句型']['容量']) and s.lower().startswith(名.lower()) and (not 具名實體.拆(名)):
            return '不歸：沒有冠詞也沒有代號，不是在介紹容器'
        主, 單 = (_容名(讀者, 名), _題單位(讀者) if 寸 else _單位(m['u']))
        if 主 in 簿.人:
            return '【規則守門】同名容器說了兩次，分不出是哪一個'
        if 寸:
            cap = _尺寸容量(簿, m, 單)
            if cap.startswith('【'):
                return cap
        else:
            值 = F(m['n'])
            if 值 <= 0:
                return '【規則守門】容器容量要大於 0'
            cap = 簿.新量名('容量')
            簿.量名[cap] = 值
        鍵 = ('人', 簿.人號(主))
        表.記(_域, 鍵, '容量', cap, 句號, 物號=簿.物號(單), 註=主)
        _登(讀者, 句號, s, m.span('寸' if 寸 else 'n'), cap, 主, 單, '容器滿容量', f'S{句號}.容量')
        讀者.末名, 讀者.物最近 = (主, 單)
        讀者.見.add((主, 單))
        後 = _後(m)
        gd = m.groupdict()
        if gd.get('空頭') or gd.get('空中') or 表.末('容器空', ('名', 主.lower()), '空'):
            if 後:
                return '【規則守門】同一個容器的滿載比例說了兩次'
            _寫空(讀者, 句號, 鍵)
        if 後:
            m2 = _式(_表['句型']['滿載後']).match(後[0])
            if not m2:
                return '不歸：and 後面不是滿載比例'
            return _寫滿載(讀者, 句號, s, m2, 後[1], 鍵)
        return None
    m = _式(_表['句型']['全空']).match(s)
    if m:
        return _讀空(讀者, 句號, [x for x in (m['甲'], m['乙']) if x], 表)
    m = _式(_表['句型']['滿載']).match(s)
    if m:
        if not m['全'] and _比(m['比']) is None and (not 表.列實體(_域)):
            return '不歸：不是容器滿載句'
        鍵, 因 = _找容(表, m['c'])
        return 因 or _寫滿載(讀者, 句號, s, m, 0, 鍵)
    if not 表.列實體(_域):
        return '不歸'
    for 向 in ('注入', '排出'):
        for p in _表['句型'][向]:
            m = _式(p).match(s)
            if m and _單位(m['u']):
                return _讀進出(讀者, 句號, s, m, 向, 表)
    return '不歸'

def _讀進出(讀者, 句號, s, m, 向, 表):
    import 教材
    import 每句出事實 as M
    簿 = 讀者.簿
    誰 = (m.groupdict().get('誰') or '').lower()
    if any((str(k).lower() == 誰 for k in 簿.人)):
        return '不歸：這個人自己有帳，不只是容器進出'
    鍵, 因 = _找容(表, m['c'])
    if 因:
        return 因
    格, 單 = (表.末(_域, 鍵, '容量'), _單位(m['u']))
    if 簿.物號(單) != 格['物號']:
        return '【規則守門】進出的單位跟容量單位不同，不猜換算'
    x = next((x for x in M._數們(s) if x[0] == m.start('n')), None)
    if x is None:
        return '不歸'
    甲, 乙 = ('外', 格['註']) if 向 == '注入' else (格['註'], '外')
    讀者.移轉(句號, x, 甲, 乙, 單, 向)
    教材.註(簿, 簿.事實[-1][1], _名)
    return None

def 讀問(讀者, 問句: str):
    import 子表
    簿, 表 = (讀者.簿, 子表.取(讀者.簿))
    if not 表.列實體(_域):
        return '不歸'
    m = _式(_表['問型']['占滿']).match(問句.strip())
    if m:
        return _問占滿(讀者, 表, m)
    m = _式(_表['問型']['現裝']).match(問句.strip())
    現問 = bool(m)
    m = m or _還差問(問句)
    if not m or _是時間(m['u']):
        return '不歸'
    鍵, 因 = _找容(表, m['c'])
    if 因:
        return 因
    格 = 表.末(_域, 鍵, '容量')
    現有 = 表.末(_域, 鍵, '初') or any((f[0] == '量' and f[3] == 鍵[1] and (f[4] == 格['物號']) for f in 簿.事實))
    if not _單位(m['u']) or 簿.物號(_單位(m['u'])) != 格['物號'] or (not 現有):
        return '【規則守門】問還差多少：單位不同或沒說現在多滿'
    if 現問:
        簿.問 = f"{鍵[1]}.{格['物號']}@t{讀者.t}"
        return None
    差 = 簿.新量名('差')
    簿.量名[差] = None
    _寫(簿, '加總', 讀者.t, 格['量號'], [f"{鍵[1]}.{格['物號']}@t{讀者.t}", 差])
    簿.問 = 差
    return None

def _是時間(w) -> bool:
    import 教材
    return bool(教材.規則('流率句')._時(w))

def _問占滿(讀者, 表, m):
    簿 = 讀者.簿
    鍵, 因 = _找容(表, m['c'] or m['c2'])
    if 因:
        return 因
    格 = 表.末(_域, 鍵, '容量')
    if not any((f[0] == '量' and f[3] == 鍵[1] and (f[4] == 格['物號']) for f in 簿.事實)):
        return '【規則守門】問占容量多少：沒說現在有多少'
    占, 百 = (簿.新量名('占'), 簿.新量名('占百分'))
    簿.量名[占] = 簿.量名[百] = None
    _寫(簿, '比較', 讀者.t, f"{鍵[1]}.{格['物號']}@t{讀者.t}", 格['量號'], 格['物號'], '倍', 占)
    _寫(簿, '比較', 讀者.t, 百, 占, 格['物號'], '倍', F(100))
    簿.問 = 百
    return None

def 收尾(讀者, 鍵):
    import 子表
    簿, 表 = (讀者.簿, 子表.取(讀者.簿))
    格 = 表.末(_域, 鍵, '容量')
    進出 = [f for f in 簿.事實 if f[0] == '移轉' and 鍵[1] in (f[3], f[4]) and (f[5] == 格['物號'])]
    流 = lambda f: str(簿.行角色.get(f[1], '')).startswith('角色=流率')
    拍們 = {f[2] for f in 進出 if f[4] == 鍵[1] and (not any((流(g) for g in 進出 if g[2] <= f[2])))}
    for t in sorted(拍們 | ({max((f[2] for f in 進出))} if 進出 else set())):
        位 = 簿.新量名('空位')
        簿.量名[位] = None
        _寫(簿, '加總', t, 格['量號'], [f"{鍵[1]}.{格['物號']}@t{t}", 位])
    return None
