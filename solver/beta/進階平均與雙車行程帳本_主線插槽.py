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

def _解數(s: str, 規: Dict[str, Any]) -> Optional[Fraction]:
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
        if len(句列) >= 2:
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
        角色 = '比較倍' if 規['後接倍'].match(s[尾:]) else '均速'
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
    if len(句列) < 2:
        return None
    全文 = ' '.join(句列)
    前文 = ' '.join(句列[:-1])
    問句 = 句列[-1]
    if 規['模糊詞'].search(全文):
        return None
    m = 規['均總反推'].search(前文)
    if m and 規['問總重'].search(問句):
        個, 均 = (_解數(m.group('個'), 規), _解數(m.group('均'), 規))
        if 個 is not None and 均 is not None:
            return {'型': '相乘', 'a': 個, 'b': 均}
    m = 規['均扣一求和'].search(前文)
    if m and 規['問餘和'].search(問句):
        個, 均, 減 = (_解數(m.group('個'), 規), _解數(m.group('均'), 規), _解數(m.group('減'), 規))
        if None not in (個, 均, 減):
            return {'型': '積減一', 'a': 個, 'b': 均, '減': 減}
    m = 規['均加一新均'].search(前文)
    if m and 規['問平均'].search(問句):
        個, 均, 加 = (_解數(m.group('個'), 規), _解數(m.group('均'), 規), _解數(m.group('加'), 規))
        if None not in (個, 均, 加):
            return {'型': '加一新均', '個': 個, '均': 均, '加': 加}
    m = 規['均移一新均'].search(全文)
    if m and 規['問平均'].search(問句):
        個, 均, 減 = (_解數(m.group('個'), 規), _解數(m.group('均'), 規), _解數(m.group('減'), 規))
        if None not in (個, 均, 減) and 個 > Fraction(1):
            return {'型': '移一新均', '個': 個, '均': 均, '減': 減}
    m = 規['兩班加權均'].search(前文)
    if m and 規['問平均'].search(問句):
        n1, m1 = (_解數(m.group('n1'), 規), _解數(m.group('m1'), 規))
        n2, m2 = (_解數(m.group('n2'), 規), _解數(m.group('m2'), 規))
        if None not in (n1, m1, n2, m2):
            return {'型': '加權均', 'n1': n1, 'm1': m1, 'n2': n2, 'm2': m2}
    m = 規['三日均值'].search(前文)
    if m and 規['問平均'].search(問句):
        v1, v2, v3 = (_解數(m.group('v1'), 規), _解數(m.group('v2'), 規), _解數(m.group('v3'), 規))
        if None not in (v1, v2, v3):
            return {'型': '三均值', 'v1': v1, 'v2': v2, 'v3': v3}
    m = 規['相向相遇'].search(前文)
    if m and 規['問相遇時'].search(問句):
        距, v1, v2 = (_解數(m.group('距'), 規), _解數(m.group('v1'), 規), _解數(m.group('v2'), 規))
        if None not in (距, v1, v2):
            return {'型': '相遇時', '距': 距, 'v1': v1, 'v2': v2}
    m = 規['背向相距'].search(前文)
    mq = 規['問幾小時後距'].search(問句)
    if m and mq:
        v1, v2, 時 = (_解數(m.group('v1'), 規), _解數(m.group('v2'), 規), _解數(mq.group('時'), 規))
        if None not in (v1, v2, 時):
            return {'型': '背向距', 'v1': v1, 'v2': v2, '時': 時}
    m = 規['等速推距'].search(前文)
    mq = 規['問等速距'].search(問句)
    if m and mq:
        d1, t1, t2 = (_解數(m.group('d1'), 規), _解數(m.group('t1'), 規), _解數(mq.group('t2'), 規))
        if None not in (d1, t1, t2) and t1 > 0:
            return {'型': '等速推距', 'd1': d1, 't1': t1, 't2': t2}
    m = 規['定距反速求時'].search(前文)
    mq = 規['問換速時'].search(問句)
    if m and mq:
        v1, t1, v2 = (_解數(m.group('v1'), 規), _解數(m.group('t1'), 規), _解數(mq.group('v2'), 規))
        if None not in (v1, t1, v2) and v2 > 0:
            return {'型': '反速求時', 'v1': v1, 't1': t1, 'v2': v2}
    m = 規['往返平均速'].search(前文)
    if m and 規['問平均'].search(問句):
        d1, d2 = (_解數(m.group('d'), 規), _解數(m.group('d2'), 規))
        v1, v2 = (_解數(m.group('v1'), 規), _解數(m.group('v2'), 規))
        if None not in (d1, d2, v1, v2) and v1 > 0 and (v2 > 0):
            return {'型': '往返均速', 'd1': d1, 'd2': d2, 'v1': v1, 'v2': v2}
    m = 規['兩段速行程'].search(前文)
    if m:
        v1, t1 = (_解數(m.group('v1'), 規), _解數(m.group('t1'), 規))
        v2, t2 = (_解數(m.group('v2'), 規), _解數(m.group('t2'), 規))
        if None not in (v1, t1, v2, t2):
            if 規['問兩段差距'].search(問句):
                return {'型': '雙積差', 'v1': v1, 't1': t1, 'v2': v2, 't2': t2}
            if 規['問兩段總距'].search(問句):
                return {'型': '雙積和', 'v1': v1, 't1': t1, 'v2': v2, 't2': t2}
    m = 規['雙車擇一問'].search(前文)
    if m:
        if 規['問乙車距'].search(問句):
            v2 = _解數(m.group('v2'), 規)
            t2s = m.group('t2') or m.group('t2b')
            t2 = _解數(t2s, 規) if t2s else None
            if v2 is not None and t2 is not None:
                return {'型': '相乘', 'a': v2, 'b': t2}
        if 規['問甲車距'].search(問句):
            v1 = _解數(m.group('v1'), 規)
            t1s = m.group('t1')
            t1 = _解數(t1s, 規) if t1s else None
            if v1 is not None and t1 is not None:
                return {'型': '相乘', 'a': v1, 'b': t1}
    m = 規['地圖比例尺'].search(前文)
    if m and 規['問實際距'].search(問句):
        比, 圖 = (_解數(m.group('比'), 規), _解數(m.group('圖'), 規))
        if 比 is not None and 圖 is not None:
            return {'型': '相乘', 'a': 比, 'b': 圖}
    return None

def 均速行程句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    if _解析整題(句列, 規) is None:
        return '均速行程句：非本模組題型'
    _清帳(讀者)
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 均速行程問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    案 = _解析整題(句列, 規)
    if 案 is None:
        return '均速行程問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or 句列)[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登本句數格(簿, idx, s, 規)
    _清帳(讀者)
    數號 = 簿.物號('數')
    型 = 案['型']
    if 型 == '相乘':
        答格 = _未(簿)
        _加倍(簿, 數號, 答格, _常(簿, 案['a']), _常(簿, 案['b']), '乘積守恆')
        簿.問 = 答格
        return None
    if 型 == '積減一':
        總格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 總格, _常(簿, 案['a']), _常(簿, 案['b']), '原總和')
        _加和(簿, 總格, [_常(簿, 案['減']), 答格], '扣除已知項之餘和')
        簿.問 = 答格
        return None
    if 型 == '加一新均':
        個格 = _常(簿, 案['個'])
        原總 = _未(簿)
        新總 = _未(簿)
        新個 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 原總, 個格, _常(簿, 案['均']), '原總分')
        _加和(簿, 新總, [原總, _常(簿, 案['加'])], '加入新項總分')
        _加和(簿, 新個, [個格, _常(簿, Fraction(1))], '新總次數')
        _加倍(簿, 數號, 新總, 新個, 答格, '新平均')
        簿.問 = 答格
        return None
    if 型 == '移一新均':
        個格 = _常(簿, 案['個'])
        原總 = _未(簿)
        新總 = _未(簿)
        新個 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 原總, 個格, _常(簿, 案['均']), '原總重')
        _加和(簿, 原總, [_常(簿, 案['減']), 新總], '移除後餘總重')
        _加和(簿, 個格, [_常(簿, Fraction(1)), 新個], '移除後餘件數')
        _加倍(簿, 數號, 新總, 新個, 答格, '餘下平均')
        簿.問 = 答格
        return None
    if 型 == '加權均':
        n1格, n2格 = (_常(簿, 案['n1']), _常(簿, 案['n2']))
        總1, 總2 = (_未(簿), _未(簿))
        合總, 合人, 答格 = (_未(簿), _未(簿), _未(簿))
        _加倍(簿, 數號, 總1, n1格, _常(簿, 案['m1']), '甲班總分')
        _加倍(簿, 數號, 總2, n2格, _常(簿, 案['m2']), '乙班總分')
        _加和(簿, 合總, [總1, 總2], '兩班合總分')
        _加和(簿, 合人, [n1格, n2格], '兩班總人數')
        _加倍(簿, 數號, 合總, 合人, 答格, '兩班加權平均')
        簿.問 = 答格
        return None
    if 型 == '三均值':
        總格 = _未(簿)
        答格 = _未(簿)
        _加和(簿, 總格, [_常(簿, 案['v1']), _常(簿, 案['v2']), _常(簿, 案['v3'])], '三日合計')
        _加倍(簿, 數號, 總格, _常(簿, Fraction(3)), 答格, '三日平均')
        簿.問 = 答格
        return None
    if 型 == '相遇時':
        合速 = _未(簿)
        答格 = _未(簿)
        _加和(簿, 合速, [_常(簿, 案['v1']), _常(簿, 案['v2'])], '相向合速')
        _加倍(簿, 數號, _常(簿, 案['距']), 合速, 答格, '相遇時間')
        簿.問 = 答格
        return None
    if 型 == '背向距':
        合速 = _未(簿)
        答格 = _未(簿)
        _加和(簿, 合速, [_常(簿, 案['v1']), _常(簿, 案['v2'])], '背向合速')
        _加倍(簿, 數號, 答格, 合速, _常(簿, 案['時']), '背向相距')
        簿.問 = 答格
        return None
    if 型 == '等速推距':
        速格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, _常(簿, 案['d1']), 速格, _常(簿, 案['t1']), '由第一段求速度')
        _加倍(簿, 數號, 答格, 速格, _常(簿, 案['t2']), '等速推算距離')
        簿.問 = 答格
        return None
    if 型 == '反速求時':
        距格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 距格, _常(簿, 案['v1']), _常(簿, 案['t1']), '固定總距離')
        _加倍(簿, 數號, 距格, _常(簿, 案['v2']), 答格, '換速所需時間')
        簿.問 = 答格
        return None
    if 型 == '往返均速':
        d1格, d2格 = (_常(簿, 案['d1']), _常(簿, 案['d2']))
        t1, t2 = (_未(簿), _未(簿))
        總距, 總時, 答格 = (_未(簿), _未(簿), _未(簿))
        _加倍(簿, 數號, d1格, _常(簿, 案['v1']), t1, '去程時間')
        _加倍(簿, 數號, d2格, _常(簿, 案['v2']), t2, '回程時間')
        _加和(簿, 總距, [d1格, d2格], '往返總距')
        _加和(簿, 總時, [t1, t2], '往返總時')
        _加倍(簿, 數號, 總距, 總時, 答格, '往返平均速度')
        簿.問 = 答格
        return None
    if 型 in ('雙積和', '雙積差'):
        段1, 段2, 答格 = (_未(簿), _未(簿), _未(簿))
        _加倍(簿, 數號, 段1, _常(簿, 案['v1']), _常(簿, 案['t1']), '第一段距離')
        _加倍(簿, 數號, 段2, _常(簿, 案['v2']), _常(簿, 案['t2']), '第二段距離')
        if 型 == '雙積和':
            _加和(簿, 答格, [段1, 段2], '兩段總距')
        else:
            _加和(簿, 段1, [段2, 答格], '兩段差距')
        簿.問 = 答格
        return None
    return '均速行程問：未支援子型'
