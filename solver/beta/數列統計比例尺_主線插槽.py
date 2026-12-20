# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional
_規快: Optional[Dict[str, Any]] = None

def _載規() -> Dict[str, Any]:
    global _規快
    if _規快 is not None:
        return _規快
    檔 = Path(__file__).with_suffix(Path(__file__).suffix.replace('py', 'jsonl'))
    規: Dict[str, Any] = {}
    with 檔.open('r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            o = json.loads(line)
            名 = o['名']
            if '式' in o:
                規[名] = re.compile(o['式'], re.I)
            else:
                規[名] = o['表']
    _規快 = 規
    return 規

def _解數(s: Optional[str], 規: Dict[str, Any]) -> Optional[Fraction]:
    if not s:
        return None
    t = s.strip().lower()
    if t in 規['英語數詞']:
        return Fraction(規['英語數詞'][t])
    try:
        return Fraction(t)
    except Exception:
        return None

def _取原句列(讀者: Any) -> List[str]:
    原文 = getattr(讀者, '原文', '') or ''
    if 原文.strip():
        句列 = [x.strip() for x in re.split('(?<=[.?!])\\s+', 原文.strip()) if x.strip()]
        if 句列:
            return 句列
    return [x.strip() for x in getattr(讀者, '句們', None) or [] if x and x.strip()]

def _登本句數格(簿: Any, i: int, s: str, 規: Dict[str, Any]) -> None:
    數格 = getattr(簿, '數格', None)
    if not isinstance(數格, dict):
        return
    try:
        import 每句出事實 as _M
        項們 = [(x[0], x[1], x[2], x[3]) for x in _M._數們(s)]
    except Exception:
        項們 = [(m.start(), m.end(), Fraction(m.group(0)), m.group(0)) for m in re.finditer('\\d+(?:\\.\\d+)?', s)]
    for 位, 尾, 值, 文 in 項們:
        if any((si == i and sp == 位 for si, sp in 數格)):
            continue
        角色 = '比較倍' if 規['後接倍'].match(s[尾:]) else '數列統計'
        名 = 簿.新量名('q')
        簿.量名[名] = 值
        數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}

def _常(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _未(簿: Any) -> str:
    名 = 簿.新量名('x')
    簿.量名[名] = None
    return 名

def _清帳(讀者: Any) -> None:
    簿 = 讀者.簿
    簿.事實.clear()
    簿.行角色.clear()
    for 欄 in ('帳', '各主物', '物格', '現格', '容器', '率表', '人', '主', '物', '人別名', '主別名', '物別名'):
        v = getattr(簿, 欄, None)
        if isinstance(v, (dict, list, set)):
            v.clear()
    if hasattr(讀者, '未接') and isinstance(讀者.未接, set):
        讀者.未接.clear()

def _加和(簿: Any, 總: str, 項們: List[str], 角色: str) -> None:
    序 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 序, 0, 總, 項們))
    簿.行角色[序] = 角色

def _加倍(簿: Any, 數號: str, 左: str, 右: str, 倍格: str, 角色: str) -> None:
    序 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 序, 0, 左, 右, 數號, '倍', 倍格))
    簿.行角色[序] = 角色

def _解析整題(句列: List[str], 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if not 句列:
        return None
    全文 = ' '.join(句列)
    前文 = ' '.join(句列[:-1]) if len(句列) >= 2 else 全文
    問句 = 句列[-1]
    if 規['模糊詞'].search(全文):
        return None
    m1 = 規['等差首項'].search(前文)
    m2 = 規['等差公差'].search(前文)
    m3 = 規['等差問第N'].search(問句)
    if m1 and m2 and m3:
        a1 = _解數(m1.group('a1') or m1.group('a1b'), 規)
        d = _解數(m2.group('d'), 規)
        n = _解數(m3.group('n'), 規)
        if None not in (a1, d, n) and n >= Fraction(1):
            return {'型': '等差第N', 'a1': a1, 'd': d, 'n': n}
    if 規['植樹兩端詞'].search(前文) and 規['植樹問棵數'].search(問句):
        mp = 規['植樹長距1'].search(前文) or 規['植樹長距2'].search(前文)
        if mp:
            dist = _解數(mp.group('dist'), 規)
            gap = _解數(mp.groupdict().get('gap') or mp.groupdict().get('gap2'), 規)
            if dist is not None and gap is not None and (gap > 0) and (dist > 0):
                return {'型': '兩端植樹', 'dist': dist, 'gap': gap}
    ms = 規['比例尺標度'].search(前文)
    mc = 規['比例尺圖距'].search(全文)
    if ms and mc and 規['比例尺問距'].search(問句):
        u1 = _解數(ms.group('u1'), 規)
        scale = _解數(ms.group('scale'), 規)
        cm = _解數(mc.group('cm'), 規)
        if None not in (u1, scale, cm) and u1 > 0:
            return {'型': '比例尺', 'u1': u1, 'scale': scale, 'cm': cm}
    ma = 規['均數總項'].search(全文)
    mx = 規['均數三已知'].search(全文)
    if ma and mx and 規['均數問缺項'].search(問句):
        cnt = _解數(ma.group('cnt1') or ma.group('cnt2') or ma.group('cnt3'), 規)
        avg = _解數(ma.group('avg1') or ma.group('avg2') or ma.group('avg3'), 規)
        x1 = _解數(mx.group('x1'), 規)
        x2 = _解數(mx.group('x2'), 規)
        x3 = _解數(mx.group('x3'), 規)
        if None not in (cnt, avg, x1, x2, x3) and cnt == Fraction(4):
            return {'型': '均推缺項', 'cnt': cnt, 'avg': avg, 'xs': [x1, x2, x3]}
    if 規['梯形詞'].search(全文) and 規['問面積'].search(問句):
        mb = 規['梯形雙底'].search(全文)
        mh = 規['梯形高'].search(全文)
        if mb and mh:
            a = _解數(mb.group('a'), 規)
            b = _解數(mb.group('b'), 規)
            h = _解數(mh.group('h'), 規)
            if None not in (a, b, h) and a > 0 and (b > 0) and (h > 0):
                return {'型': '梯形面積', 'a': a, 'b': b, 'h': h}
    if 規['長方體表面詞'].search(問句):
        ml = 規['長方體長寬高1'].search(全文) or 規['長方體長寬高2'].search(全文)
        if ml:
            l = _解數(ml.group('l'), 規)
            w = _解數(ml.group('w'), 規)
            h = _解數(ml.group('h'), 規)
            if None not in (l, w, h) and l > 0 and (w > 0) and (h > 0):
                return {'型': '長方體表面積', 'l': l, 'w': w, 'h': h}
    return None

def 數統尺句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    if _解析整題(句列, 規) is None:
        return '數統尺句：非本模組題型'
    _清帳(讀者)
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 數統尺問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    案 = _解析整題(句列, 規)
    if 案 is None:
        return '數統尺問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or 句列)[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登本句數格(簿, idx, s, 規)
    _清帳(讀者)
    數號 = 簿.物號('數')
    型 = 案['型']
    if 型 == '等差第N':
        n格 = _常(簿, 案['n'])
        一格 = _常(簿, Fraction(1))
        步格 = _未(簿)
        增格 = _未(簿)
        答格 = _未(簿)
        _加和(簿, n格, [一格, 步格], '步數 = n - 1')
        _加倍(簿, 數號, 增格, 步格, _常(簿, 案['d']), '總增量 = 步數 × 公差')
        _加和(簿, 答格, [_常(簿, 案['a1']), 增格], '第N項 = 首項 + 總增量')
        簿.問 = 答格
        return None
    if 型 == '兩端植樹':
        段格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, _常(簿, 案['dist']), 段格, _常(簿, 案['gap']), '段數 = 總長 ÷ 間隔')
        _加和(簿, 答格, [段格, _常(簿, Fraction(1))], '兩端棵數 = 段數 + 1')
        簿.問 = 答格
        return None
    if 型 == '比例尺':
        比格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, _常(簿, 案['cm']), 比格, _常(簿, 案['u1']), '圖上倍數 = 圖距 ÷ 基準單位')
        _加倍(簿, 數號, 答格, 比格, _常(簿, 案['scale']), '實際距離 = 倍數 × 比例尺')
        簿.問 = 答格
        return None
    if 型 == '均推缺項':
        總格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 總格, _常(簿, 案['cnt']), _常(簿, 案['avg']), '總和 = 項數 × 平均')
        項格們 = [_常(簿, x) for x in 案['xs']] + [答格]
        _加和(簿, 總格, 項格們, '總和 = 已知項和 + 缺項')
        簿.問 = 答格
        return None
    if 型 == '梯形面積':
        底和 = _未(簿)
        倍面 = _未(簿)
        答格 = _未(簿)
        _加和(簿, 底和, [_常(簿, 案['a']), _常(簿, 案['b'])], '上底加下底')
        _加倍(簿, 數號, 倍面, 底和, _常(簿, 案['h']), '底和乘高')
        _加倍(簿, 數號, 倍面, 答格, _常(簿, Fraction(2)), '梯形面積 = (底和×高) ÷ 2')
        簿.問 = 答格
        return None
    if 型 == '長方體表面積':
        l格 = _常(簿, 案['l'])
        w格 = _常(簿, 案['w'])
        h格 = _常(簿, 案['h'])
        lw = _未(簿)
        lh = _未(簿)
        wh = _未(簿)
        半表 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, lw, l格, w格, '長×寬')
        _加倍(簿, 數號, lh, l格, h格, '長×高')
        _加倍(簿, 數號, wh, w格, h格, '寬×高')
        _加和(簿, 半表, [lw, lh, wh], '三面和')
        _加倍(簿, 數號, 答格, 半表, _常(簿, Fraction(2)), '表面積 = 2 × 三面和')
        簿.問 = 答格
        return None
    return '數統尺問：未支援題型'
