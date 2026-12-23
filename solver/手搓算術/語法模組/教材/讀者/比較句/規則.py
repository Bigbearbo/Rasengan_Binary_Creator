# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名 = _表['名']

def _拆人名(s: str) -> list[str]:
    part = re.sub(',?\\s+and\\s+', ',', s.strip())
    return [p.strip() for p in part.split(',') if p.strip()]

def _解倍數(raw: str) -> Fraction | None:
    s = raw.strip().lower()
    if s in _表['倍詞表']:
        return Fraction(_表['倍詞表'][s])
    m = re.match('^([a-z0-9.-]+)\\s+times$', s)
    if m:
        tok = m.group(1)
        if tok in _表['數詞表']:
            return Fraction(_表['數詞表'][tok])
        try:
            return Fraction(tok)
        except Exception:
            return None
    return None

def _對齊貨幣物(讀者, raw_item: str) -> str:
    import 每句出事實 as M
    幹 = M._幹(raw_item)
    if 幹 == 'money':
        貨幣們 = set(_表.get('貨幣詞') or [])
        既有 = sorted({w for _, w in getattr(讀者, '見', set()) if w in 貨幣們})
        if len(既有) == 1:
            return 既有[0]
    return 幹

def _讀貨幣同義倍數(讀者, 句號: int, 句: str, m):
    import 教材
    物幹 = _對齊貨幣物(讀者, 'money')
    if 物幹 == 'money':
        return '不歸：題身未出現特定貨幣單位，交主線處理'
    k = _解倍數(m.group('mult'))
    if k is None:
        return '不歸：無法解析倍數詞'
    A, B = (m.group('a'), m.group('b'))
    讀者.比較(句號, (None, None, k, m.group('mult')), A, B, 物幹, '倍', '比較倍')
    教材.註(讀者.簿, 讀者.簿.事實[-1][1], _名)
    讀者.見.add((A, 物幹))
    讀者.見.add((B, 物幹))
    讀者.物最近 = 物幹
    return None

def _讀貨幣同義差(讀者, 句號: int, 句: str, m):
    import 教材
    import 每句出事實 as M
    物幹 = _對齊貨幣物(讀者, 'money')
    if 物幹 == 'money':
        return '不歸：題身未出現特定貨幣單位，交主線處理'
    數們 = M._數們(句)
    if len(數們) != 1:
        return '不歸：貨幣同義差要恰好一個數'
    x = 數們[0]
    val = -x[2] if m.group('dir').lower() in ('less', 'fewer') else x[2]
    A, B = (m.group('a'), m.group('b'))
    讀者.比較(句號, (x[0], x[1], val, x[3]), A, B, 物幹, '差', '比較差')
    教材.註(讀者.簿, 讀者.簿.事實[-1][1], _名)
    讀者.見.add((A, 物幹))
    讀者.見.add((B, 物幹))
    讀者.物最近 = 物幹
    return None

def _讀量前置比較差(讀者, 句號: int, 句: str, m):
    import 教材
    import 每句出事實 as M
    數們 = M._數們(句)
    if len(數們) != 1:
        return '不歸：量前置比較差要恰好一個數'
    x = 數們[0]
    val = -x[2] if m.group('dir').lower() in ('less', 'fewer') else x[2]
    A, B = (m.group('a'), m.group('b'))
    物幹 = _對齊貨幣物(讀者, m.group('item'))
    讀者.比較(句號, (x[0], x[1], val, x[3]), A, B, 物幹, '差', '比較差')
    教材.註(讀者.簿, 讀者.簿.事實[-1][1], _名)
    讀者.見.add((A, 物幹))
    讀者.見.add((B, 物幹))
    讀者.物最近 = 物幹
    return None

def _讀兩人相等(讀者, 句號: int, 句: str, m):
    import 教材
    物幹 = _對齊貨幣物(讀者, m.group('item'))
    if m.group('a') and m.group('b'):
        A, B = (m.group('a'), m.group('b'))
    else:
        帳主們 = []
        for p, w in getattr(讀者, '見', set()):
            if w == 物幹 and p not in 帳主們:
                帳主們.append(p)
        if len(帳主們) != 2:
            return f'【規則守門】兩人相等比較句的「{物幹}」帳主數為 {len(帳主們)}（非 2 人），不猜對象'
        A, B = sorted(帳主們)
    簿 = 讀者.簿
    物號 = 簿.物號(物幹)
    for p in (A, B):
        人號 = 簿.人號(p)
        有起 = any((f[0] == '量' and f[2] == 0 and (f[3] == 人號) and (f[4] == 物號) for f in 簿.事實))
        if not 有起:
            xm = 簿.新量名('x')
            簿.量名[xm] = None
            id0 = f'S{句號}.{len(簿.事實) + 1}'
            簿.事實.append(('量', id0, 0, 人號, 物號, xm))
            簿.量角色[xm] = {'句': 句號, '文': '', '角色': '起始', '由': []}
            教材.註(簿, id0, _名)
    讀者.比較(句號, (None, None, Fraction(1), 'same'), A, B, 物幹, '倍', '比較倍')
    教材.註(簿, 簿.事實[-1][1], _名)
    讀者.見.add((A, 物幹))
    讀者.見.add((B, 物幹))
    讀者.物最近 = 物幹
    return None

def _讀所有格倍數(讀者, 句號: int, 句: str, m):
    import 教材
    k = _解倍數(m.group('mult'))
    if k is None:
        return '不歸：無法解析所有格倍數'
    A, B = (m.group('a'), m.group('b'))
    物幹 = _對齊貨幣物(讀者, m.group('item'))
    讀者.比較(句號, (None, None, k, m.group('mult')), A, B, 物幹, '倍', '比較倍')
    教材.註(讀者.簿, 讀者.簿.事實[-1][1], _名)
    讀者.見.add((A, 物幹))
    讀者.見.add((B, 物幹))
    讀者.物最近 = 物幹
    return None

def _讀合計比較(讀者, 句號: int, 句: str, m, 型: str):
    import 教材
    import 每句出事實 as M
    A = m.group('a')
    人名們 = _拆人名(m.group('names'))
    if len(人名們) < 2:
        return '不歸：合計比較至少兩人'
    物幹 = _對齊貨幣物(讀者, m.group('item'))
    簿 = 讀者.簿
    物號 = 簿.物號(物幹)
    if 型 == '差':
        數們 = M._數們(句)
        if len(數們) != 1:
            return '不歸：合計比較差要恰好一個數'
        x = 數們[0]
        val = -x[2] if m.group('dir').lower() in ('less', 'fewer') else x[2]
        reg_x = (x[0], x[1], val, x[3])
        role = '比較差'
    else:
        k = _解倍數(m.group('mult'))
        if k is None:
            return '不歸：合計比較倍數無法解析'
        val = k
        reg_x = (None, None, k, m.group('mult'))
        role = '比較倍'
    g = 簿.新量名('g')
    簿.量名[g] = None
    ID_sum = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('加總', ID_sum, 讀者.t, g, [f'{簿.人號(p)}.{物號}' for p in 人名們]))
    教材.註(簿, ID_sum, _名)
    ID_cmp = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', ID_cmp, 讀者.t, f'{簿.人號(A)}.{物號}', g, 物號, 型, val))
    讀者.登記(句號, reg_x, f'比較@t{讀者.t}', A, 物幹, role, ID_cmp)
    教材.註(簿, ID_cmp, _名)
    讀者.見.add((A, 物幹))
    for p in 人名們:
        讀者.見.add((p, 物幹))
    讀者.物最近 = 物幹
    return None

def _場景(讀者) -> str | None:
    地們 = {m[1].split()[-1].lower() for s in (getattr(讀者, '句們', None) or [])[:-1] if re.search('(?i)\\bthere (?:is|are|was|were)\\b', s) for m in re.finditer(_表['地點'], s)}
    return (地們 or {'place'}).pop() if len(地們) <= 1 else None

def _有場景比較(讀者) -> bool:
    句們 = [x.strip() for x in (getattr(讀者, '句們', None) or [])[:-1]]
    return any((re.search('(?i)\\bthere (?:are|were)\\b', x) and re.match(_表['正則']['同主兩物'], re.split(_表['正則']['並列比較'], x)[0]) or re.match(_表['正則']['省略兩物'], x) for x in 句們))

def _別的帳主(讀者, 主: str) -> bool:
    return any((p not in (主, '外', '*') for p, _ in 讀者.見 if p))

def _讀場景數(讀者, 句號: int, 句: str, m):
    import 教材
    import 每句出事實 as M
    主, 數們 = (_場景(讀者), M._數們(句))
    if not _有場景比較(讀者) or not 主 or _別的帳主(讀者, 主) or (len(數們) != 1):
        return '不歸：這題沒有場景比較句，或場景不唯一'
    讀者.量(句號, 數們[0], 主, 讀者.物名(m['x']), '持有', t=讀者.t)
    教材.註(讀者.簿, 讀者.簿.事實[-1][1], _名)
    return None

def _讀同主兩物(讀者, 句號: int, 句: str, m, 起: int=0):
    import 教材
    import 每句出事實 as M
    簿, 數們 = (讀者.簿, [(x[0] + 起, x[1] + 起, x[2], x[3]) for x in M._數們(句)])
    場 = m['s'].lower().startswith('there')
    if not 場 and m['dir']:
        return '不歸：有帳主的差比較主線已會'
    x詞, y詞 = (m['x'].split(), m['y'].split())
    if not (x詞[-1].endswith('s') or x詞[-1] in _表['不規則複數']) or not (y詞[-1].endswith('s') or y詞[-1] in _表['不規則複數']) or y詞[0] in _表['不是物'] or (x詞[0] in _表['不是物']):
        return '不歸：than／as 後面不是一種東西（可能是人）'
    主 = _場景(讀者) if 場 else 讀者.主(re.sub(' (?:has|have|had|owns|keeps)$', '', m['s']))
    if not 主 or (場 and _別的帳主(讀者, 主)):
        return '不歸：帳主不唯一'
    if len(x詞) == 2 and len(y詞) == 2 and (M._幹(x詞[1]) == M._幹(y詞[1])):
        讀者.子類.setdefault(M._幹(x詞[1]), set()).update({x詞[0], y詞[0]})
    X, Y = (讀者.物名(m['x']), 讀者.物名(m['y']))
    if X == Y:
        return '不歸：兩邊是同一種東西'
    if m['dir']:
        if len(數們) != 1:
            return '不歸：差比較要恰好一個數'
        x = 數們[0]
        型, 值, 角, 登 = ('差', -x[2] if m['dir'] in ('less', 'fewer') else x[2], '比較差', x)
    else:
        型, 值, 角 = ('倍', _解倍數(m['mult']), '比較倍')
        if 值 is None:
            return '不歸：無法解析倍數詞'
        登 = 數們[0] if 數們 else (None, None, 值, m['mult'])
    人, 號X, 號Y = (簿.人號(主), 簿.物號(X), 簿.物號(Y))
    ID = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', ID, 讀者.t, f'{人}.{號X}', f'{人}.{號Y}', 號X, 型, 值))
    讀者.登記(句號, 登, f'比較@t{讀者.t}', 主, X, 角, ID)
    教材.註(簿, ID, _名)
    讀者.見.update({(主, X), (主, Y)})
    讀者.物最近 = X
    return None

def _讀省略兩物(讀者, 句號: int, 句: str, m):
    前 = [f for f in 讀者.簿.事實 if str(f[1]).startswith(f'S{句號 - 1}.')]
    if len(前) != 1 or 前[0][0] != '量' or 前[0][2] != 讀者.t:
        return '不歸：上一句不是恰好一筆持有'
    人號, 物號 = (前[0][3], 前[0][4])
    對 = [(p, o) for p, o in 讀者.見 if 讀者.簿.人號(p) == 人號 and 讀者.簿.物號(o) == 物號]
    if len(對) != 1:
        return '不歸：上一句的帳主讀不出'
    主, Y = 對[0]
    x詞 = m['x'].split()
    頭 = Y.split()[-1]
    if x詞[-1] == 'ones' and len(x詞) == 2 and (len(Y.split()) == 2):
        x詞[-1] = 頭
    if x詞[-1] == 'ones' or x詞[0] in _表['不是物'] or (not (x詞[-1].endswith('s') or x詞[-1] in _表['不規則複數'])):
        return '不歸：省略比較的東西讀不出'
    import 每句出事實 as M
    if len(Y.split()) == 2 and M._幹(x詞[-1]) == 頭 and (len(x詞) == 2):
        讀者.子類.setdefault(頭, set()).add(x詞[0])
    X, 數們 = (讀者.物名(' '.join(x詞)), M._數們(句))
    if X == Y:
        return '不歸：兩邊是同一種東西'
    import 教材
    簿 = 讀者.簿
    值 = _解倍數(m['mult'])
    if 值 is None:
        return '不歸：無法解析倍數詞'
    ID = f'S{句號}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', ID, 讀者.t, f'{人號}.{簿.物號(X)}', f'{人號}.{物號}', 簿.物號(X), '倍', 值))
    讀者.登記(句號, 數們[0] if 數們 else (None, None, 值, m['mult']), f'比較@t{讀者.t}', 主, X, '比較倍', ID)
    教材.註(簿, ID, _名)
    讀者.見.add((主, X))
    讀者.物最近 = X
    return None

def 讀句(讀者, 句號: int, 句: str):
    s = 句.strip()
    正則 = _表['正則']
    m = re.match(正則['貨幣同義倍數'], s)
    if m:
        return _讀貨幣同義倍數(讀者, 句號, s, m)
    m = re.match(正則['貨幣同義差'], s)
    if m:
        return _讀貨幣同義差(讀者, 句號, s, m)
    m = re.match(正則['量前置比較差'], s)
    if m:
        return _讀量前置比較差(讀者, 句號, s, m)
    m = re.match(正則['兩人相等'], s, re.I)
    if m:
        return _讀兩人相等(讀者, 句號, s, m)
    m = re.match(正則['所有格倍數'], s)
    if m:
        return _讀所有格倍數(讀者, 句號, s, m)
    m = re.match(正則['合計比較差'], s)
    if m:
        return _讀合計比較(讀者, 句號, s, m, '差')
    m = re.match(正則['合計比較倍'], s)
    if m:
        return _讀合計比較(讀者, 句號, s, m, '倍')
    m = re.match(正則['缺量比較守門'], s)
    if m:
        return '【規則守門】比較句缺少差量或倍數，不猜數值'
    段們 = re.split(正則['並列比較'], s)
    m = re.match(正則['同主兩物'], 段們[0])
    if m:
        因 = _讀同主兩物(讀者, 句號, 段們[0], m)
        for 段 in 段們[1:]:
            補 = m['s'] + ' ' + 段
            m2 = re.match(正則['同主兩物'], 補)
            因 = 因 or (_讀同主兩物(讀者, 句號, 補, m2, s.index(段) - len(m['s']) - 1) if m2 else '不歸：並列的後段讀不出')
        return 因
    m = re.match(正則['省略兩物'], s)
    if m:
        return _讀省略兩物(讀者, 句號, s, m)
    m = re.match(正則['場景數'], s)
    if m:
        return _讀場景數(讀者, 句號, s, m)
    return '不歸：不是比較句教材句型'
