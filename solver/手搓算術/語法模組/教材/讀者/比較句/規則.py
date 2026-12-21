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
    return '不歸：不是比較句教材句型'
