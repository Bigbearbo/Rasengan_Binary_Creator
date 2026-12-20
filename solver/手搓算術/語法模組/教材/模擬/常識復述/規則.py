# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_教 = ('屬性句', '常識復述')

def _複數(x: str) -> list[str]:
    out = {x + 's', x + 'es'}
    if x.endswith('y'):
        out.add(x[:-1] + 'ies')
    if x.endswith(('s', 'sh', 'ch', 'x')):
        out.discard(x + 's')
    return sorted(out)

def _有件數(讀者, 句號: int, X: str) -> bool:
    複 = '|'.join(map(re.escape, _複數(X)))
    for i, s in enumerate(getattr(讀者, '句們', None) or []):
        if i != 句號 and re.search(f'(?i)\\b\\d+ (?:[a-z]+ ){{0,2}}?(?:{複})\\b', s):
            return True
    return False

def _提到複數(讀者, 句號: int, X: str) -> bool:
    複 = '|'.join(map(re.escape, _複數(X)))
    return any((i != 句號 and re.search(f'(?i)\\b(?:{複})\\b', s) for i, s in enumerate(getattr(讀者, '句們', None) or [])))

def _常識(X: str, Y: str):
    try:
        import 常識.集合 as C
        名 = C.屬性名(Y)
        r = C.屬性(X, 名) if 名 else None
    except Exception:
        r = None
    if not r or r.get('種') != '答' or r.get('值') is None:
        return ('常識查不到', None)
    return ('同', r['值'])

def 復述(讀者, 句號: int, 句: str, 屬性: dict):
    import 教材
    import 每句出事實 as M
    X, Y, N, x = (屬性['X'], 屬性['Y'], 屬性['N'], 屬性['數'])
    if 屬性['型'] == '屬性例外':
        return _例外(讀者, 句號, 屬性)
    if not _有件數(讀者, 句號, X):
        if _提到複數(讀者, 句號, X):
            return f'【規則守門】題內說了很多 {X}、沒給幾個（每個 {X} 有 {x[3]} 個 {Y}，總數算不出）'
        return f'不歸：題內沒有 {X} 的件數（是某一個 {X} 的持有）'
    種, 常 = _常識(X, Y)
    if 種 == '同':
        種 = '符合常識' if 常 == N else f'題文改常識（常識 {常}）'
    n0 = len(讀者.簿.事實)
    因 = M._讀一句本(讀者, 句號, f'Each {X} has {x[3]} {Y}.')
    if 因:
        return f'不歸：每個 {X} 的率讀不出（{因}）'
    新 = [f[1] for f in 讀者.簿.事實[n0:]]
    if not any((f[0] == '率' for f in 讀者.簿.事實[n0:])):
        return f'不歸：每個 {X} 沒讀成率'
    for ID in 新:
        教材.註(讀者.簿, ID, *_教)
        讀者.簿.行角色[ID] = 讀者.簿.行角色[ID].replace(' 教材=', f" {種.split('（')[0]} 教材=", 1)
    讀者.簿.屬性們 = getattr(讀者.簿, '屬性們', []) + [('屬性', X, Y, N, 種)]
    return None

def _例外(讀者, 句號: int, 屬性: dict):
    X, Y, x = (屬性['X'], 屬性['Y'], 屬性['數'])
    單 = _單(X)
    Y號 = 讀者.簿.物.get(_單(Y))
    if not any((f[0] == '率' and f[5] == Y號 for f in 讀者.簿.事實)):
        return f'【規則守門】例外一隻（只有 {x[3]} 個 {Y}），前面沒說每個 {單} 有幾個 {Y}（不拿常識補）'
    讀者.待收尾 = getattr(讀者, '待收尾', []) + [('常識復述', {'X': 單, 'Y': Y, '數': x, '句號': 句號})]
    return None

def _單(w: str) -> str:
    import 每句出事實 as M
    return M._幹(w)

def 收尾(讀者, 項: dict):
    import 教材
    簿 = 讀者.簿
    Y號 = 簿.物號(_單(項['Y']))
    率們 = [k for k, f in enumerate(簿.事實) if f[0] == '率' and f[5] == Y號]
    if len(率們) != 1:
        return f"【規則守門】例外一隻（{項['X']} 只有 M 個 {項['Y']}）找不到唯一一條每個 {項['X']} 的率"
    k = 率們[0]
    _, ID, t, 總, 底, 物, v = 簿.事實[k]
    M量 = 簿.新量名('例外')
    簿.量名[M量] = 項['數'][2]
    讀者.登記(項['句號'], 項['數'], M量, 項['X'], 項['Y'], '屬性例外', f"S{項['句號']}.例外")
    一般, 一, 總a = (簿.新量名('一般'), 簿.新量名('一隻'), 簿.新量名('總'))
    簿.量名[一般], 簿.量名[一], 簿.量名[總a] = (None, 1, None)
    簿.事實[k] = ('率', ID, t, 總a, 一般, 物, v)
    簿.事實.append(('加總', f'{ID}例底', t, 底, [一般, 一]))
    簿.事實.append(('加總', f'{ID}例總', t, 總, [總a, M量]))
    for i in (ID, f'{ID}例底', f'{ID}例總'):
        簿.行角色.setdefault(i, '角色=屬性例外')
        教材.註(簿, i, *_教)
    return None
