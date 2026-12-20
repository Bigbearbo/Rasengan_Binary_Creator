# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_快取規則: Optional[Dict[str, Any]] = None

def _載入規則() -> Dict[str, Any]:
    global _快取規則
    if _快取規則 is not None:
        return _快取規則
    表: Dict[str, Any] = {'不規則複數': {}, '代詞表': set(), '詞數表': {}, '增動詞': set(), '減動詞': set(), '去尾表': [], '同義物組': set(), '正則': {}}
    檔 = Path(__file__).with_suffix('.jsonl')
    for 行 in 檔.read_text(encoding='utf-8').splitlines():
        行 = 行.strip()
        if not 行:
            continue
        項 = json.loads(行)
        類 = 項.get('類')
        if 類 in ('不規則複數', '詞數表'):
            表[類] = {k.lower(): v for k, v in 項['表'].items()}
        elif 類 == '代詞表':
            表[類] = {x.lower() for x in 項['表']}
        elif 類 in ('增動詞', '減動詞'):
            表[類] = {x.lower() for x in 項['詞']}
        elif 類 == '去尾表':
            表[類] = 項['表']
        elif 類 == '同義物組':
            表[類] = {x.lower() for x in 項['組']}
        elif 類 == '正則':
            表['正則'][項['鍵']] = re.compile(項['式'])
    _快取規則 = 表
    return 表

def _詞幹(w: Optional[str], 規: Dict[str, Any]) -> str:
    if not w:
        return ''
    t = w.strip().lower()
    if t in 規['不規則複數']:
        return 規['不規則複數'][t]
    for 尾, 切, 補 in 規['去尾表']:
        if len(t) > 3 and t.endswith(尾):
            return t[:-切] + 補
    if len(t) > 2 and t.endswith('s') and (not t.endswith('ss')):
        return t[:-1]
    return t

def _轉數(s: Optional[str], 規: Dict[str, Any]) -> Optional[Fraction]:
    if not s:
        return None
    t = s.strip().lower()
    if t in 規['詞數表']:
        t = 規['詞數表'][t]
    try:
        return Fraction(t)
    except Exception:
        return None

def _新格(簿: Any, 值: Optional[Fraction]) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _清簿並登數格(讀者: Any, 規: Dict[str, Any]) -> None:
    簿 = 讀者.簿
    簿.事實.clear()
    簿.量名.clear()
    if isinstance(getattr(簿, '數格', None), dict):
        簿.數格.clear()
        句們 = list(getattr(讀者, '句們', None) or [])
        for i, 句 in enumerate(句們):
            for m in 規['正則']['取數'].finditer(句):
                簿.數格[i, m.start()] = {'角色': '量', '值': m.group(0)}
    for 屬 in ('率量', '未接', '類量'):
        v = getattr(讀者, 屬, None)
        if hasattr(v, 'clear'):
            v.clear()
    簿.問 = None
    讀者.t = 0

def _解析人名(raw: str, 主人: Optional[str], 次人: Optional[str], 規: Dict[str, Any], 是受格: bool=False) -> Optional[str]:
    t = raw.strip().lower()
    if t in 規['代詞表']:
        if 是受格:
            return 次人 or 主人
        return 主人
    return raw.strip()

def _解析全題(原文: str, 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    正 = 規['正則']
    if 正['模糊詞'].search(原文):
        return None
    句們 = [x.strip() for x in 正['切句'].split(原文.strip()) if x.strip()]
    if len(句們) == 1:
        m = 正['單句先給後問'].match(句們[0])
        if not m:
            return None
        o1 = _詞幹(m.group('o1'), 規)
        o2 = _詞幹(m.group('o2'), 規)
        oq = _詞幹(m.group('oq'), 規)
        if not o1 == o2 == oq:
            return None
        a1, b1, tq, p2 = (m.group('a1'), m.group('b1'), m.group('tq'), m.group('p2'))
        n1, n2 = (_轉數(m.group('n1'), 規), _轉數(m.group('n2'), 規))
        if n1 is None or n2 is None or tq != p2 or (tq not in (a1, b1)):
            return None
        return {'初量': {p2: n2}, '事件': [('移轉', a1, b1, n1, o1)], '目標人': tq, '目標物': oq}
    if len(句們) < 2:
        return None
    前句們, 問句 = (句們[:-1], 句們[-1])
    mq = 正['問人現有'].match(問句)
    if not mq:
        return None
    目標人 = mq.group('p1')
    目標物 = _詞幹(mq.group('o1') or mq.group('o2'), 規)
    初量: Dict[str, Fraction] = {}
    事件: List[Tuple[Any, ...]] = []
    主人: Optional[str] = None
    次人: Optional[str] = None
    已出物: Optional[str] = None

    def _物合(o: Optional[str]) -> bool:
        if not o:
            return True
        k = _詞幹(o, 規)
        if 目標物 in 規['同義物組'] and k in 規['同義物組']:
            return True
        return k == 目標物
    for s in 前句們:
        m = 正['人初有'].match(s) or 正['前時初有'].match(s) or 正['後補前初有'].match(s)
        if m:
            p1 = m.group('p1')
            n1 = _轉數(m.group('n1'), 規)
            o1 = _詞幹(m.group('o1'), 規)
            if n1 is None:
                return None
            if _物合(o1):
                if p1 not in 初量:
                    初量[p1] = n1
                elif 初量[p1] != n1:
                    return None
                if 主人 is None:
                    主人 = p1
                elif p1 != 主人:
                    次人 = p1
                已出物 = o1
            continue
        m = 正['固定移轉'].match(s)
        if m:
            a1 = _解析人名(m.group('a1'), 主人, 次人, 規, False)
            b1 = _解析人名(m.group('b1'), 主人, 次人, 規, True)
            n1 = _轉數(m.group('n1'), 規)
            o1 = _詞幹(m.group('o1'), 規)
            if not a1 or not b1 or n1 is None or (a1 == b1):
                return None
            if _物合(o1):
                if m.group('bn') is not None:
                    bn = _轉數(m.group('bn'), 規)
                    if bn is None:
                        return None
                    初量.setdefault(b1, bn)
                事件.append(('移轉', a1, b1, n1, o1))
                主人, 次人 = (a1, b1)
            continue
        m = 正['雙賓移轉'].match(s)
        if m:
            a1 = _解析人名(m.group('a1'), 主人, 次人, 規, False)
            b1 = _解析人名(m.group('b1'), 主人, 次人, 規, True)
            n1 = _轉數(m.group('n1'), 規)
            o1 = _詞幹(m.group('o1'), 規)
            if not a1 or not b1 or n1 is None or (a1 == b1):
                return None
            if _物合(o1):
                事件.append(('移轉', a1, b1, n1, o1))
                主人, 次人 = (a1, b1)
            continue
        m = 正['全轉給人'].match(s)
        if m:
            a1 = _解析人名(m.group('a1'), 主人, 次人, 規, False)
            b1 = m.group('b1')
            o1 = _詞幹(m.group('o1') or m.group('o2') or 已出物, 規)
            if not a1 or not b1 or a1 == b1:
                return None
            if _物合(o1):
                if m.group('bn') is not None:
                    bn = _轉數(m.group('bn'), 規)
                    if bn is None:
                        return None
                    初量.setdefault(b1, bn)
                事件.append(('全轉', a1, b1, o1))
                主人, 次人 = (a1, b1)
            continue
        m = 正['連兩折半'].match(s)
        if m:
            a1 = _解析人名(m.group('a1'), 主人, 次人, 規, False)
            b1, b2 = (m.group('b1'), m.group('b2'))
            o1 = _詞幹(m.group('o1'), 規)
            if not a1 or not _物合(o1):
                return None
            事件.append(('折半', a1, b1, o1))
            事件.append(('折半', a1, b2, o1))
            主人 = a1
            continue
        m = 正['折半轉或棄'].match(s)
        if m:
            a1 = _解析人名(m.group('a1'), 主人, 次人, 規, False)
            b1 = None if m.group('aw') else _解析人名(m.group('b1'), 主人, 次人, 規, True)
            o1 = _詞幹(m.group('o1') or 已出物, 規)
            if not a1 or (b1 and a1 == b1):
                return None
            if _物合(o1):
                事件.append(('折半', a1, b1, o1))
                主人 = a1
                if b1:
                    次人 = b1
            continue
        m = 正['借入句'].match(s)
        if m:
            b1, a1 = (m.group('b1'), m.group('a1'))
            n1 = _轉數(m.group('n1'), 規)
            o1 = _詞幹(m.group('o1'), 規)
            if n1 is None or a1 == b1:
                return None
            if _物合(o1):
                事件.append(('移轉', a1, b1, n1, o1))
                if m.group('en') is not None:
                    en = _轉數(m.group('en'), 規)
                    if en is None:
                        return None
                    事件.append(('減', b1, en, o1))
                主人, 次人 = (b1, a1)
            continue
        m = 正['歸還句'].match(s)
        if m:
            a1, b1 = (m.group('a1'), m.group('b1'))
            n1 = _轉數(m.group('n1'), 規)
            o1 = _詞幹(m.group('o1'), 規)
            if n1 is None or a1 == b1:
                return None
            if _物合(o1):
                事件.append(('移轉', a1, b1, n1, o1))
                主人, 次人 = (a1, b1)
            continue
        m = 正['單人增減'].match(s)
        if m:
            a1 = _解析人名(m.group('a1'), 主人, 次人, 規, False)
            v1 = m.group('v1').lower()
            n1 = _轉數(m.group('n1'), 規)
            o1 = _詞幹(m.group('o1'), 規)
            if not a1 or n1 is None:
                return None
            if _物合(o1):
                型 = '增' if v1 in 規['增動詞'] else '減'
                事件.append((型, a1, n1, o1))
                主人 = a1
            continue
        m = 正['先折半後增減'].match(s)
        if m:
            a1 = _解析人名(m.group('a1'), 主人, 次人, 規, False)
            b1 = m.group('b1')
            v1 = m.group('v1').lower()
            n1 = _轉數(m.group('n1'), 規)
            o1 = _詞幹(m.group('o1'), 規)
            if not a1 or n1 is None or (not _物合(o1)):
                return None
            事件.append(('折半', a1, b1, o1))
            型 = '增' if v1 in 規['增動詞'] else '減'
            事件.append((型, a1, n1, o1))
            主人 = a1
            continue
        m = 正['先給回後事'].match(s)
        if m:
            a1 = _解析人名(m.group('a1'), 主人, 次人, 規, False)
            b1, b2 = (m.group('b1'), m.group('b2'))
            n1, n2 = (_轉數(m.group('n1'), 規), _轉數(m.group('n2'), 規))
            o1 = _詞幹(m.group('o1'), 規)
            if not a1 or n1 is None or n2 is None or (not _物合(o1)):
                return None
            事件.append(('移轉', a1, b1, n1, o1))
            事件.append(('移轉', b2, a1, n2, o1))
            if m.group('v1'):
                v1 = m.group('v1').lower()
                n3 = _轉數(m.group('n3'), 規)
                if n3 is None:
                    return None
                型 = '增' if v1 in 規['增動詞'] else '減'
                事件.append((型, a1, n3, o1))
            elif m.group('v2'):
                事件.append(('折半', a1, m.group('b3'), o1))
            主人 = a1
            continue
        return None
    if not 事件 or 目標人 not in 初量:
        return None
    return {'初量': 初量, '事件': 事件, '目標人': 目標人, '目標物': 目標物}

def 全半句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    原文 = getattr(讀者, '原文', '') or ' '.join(getattr(讀者, '句們', None) or [])
    if not 原文 or _解析全題(原文, 規) is None:
        return '全半句：非多人全轉折半題'
    數格 = getattr(讀者.簿, '數格', None)
    if isinstance(數格, dict):
        for m in 規['正則']['取數'].finditer(s):
            數格[i, m.start()] = {'角色': '量', '值': m.group(0)}
    if not getattr(讀者, '_二段回退', False) and hasattr(讀者, '未接') and isinstance(讀者.未接, (list, set)):
        if isinstance(讀者.未接, list):
            讀者.未接.append('__待全半__')
        else:
            讀者.未接.add('__待全半__')
    return None

def 全半問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    原文 = getattr(讀者, '原文', '') or ' '.join(getattr(讀者, '句們', None) or [])
    if not 原文:
        return '全半問：缺原文'
    st = _解析全題(原文, 規)
    if st is None:
        return '全半問：非多人全轉折半題'
    _清簿並登數格(讀者, 規)
    簿 = 讀者.簿
    物號 = 簿.物號(st['目標物'] or '物')
    簿.物註[物號] = '可數 不可分'
    帳: Dict[str, str] = {}
    for 人, 初值 in st['初量'].items():
        帳[人] = _新格(簿, 初值)
    g2 = _新格(簿, Fraction(2))
    g0 = _新格(簿, Fraction(0))
    for ev in st['事件']:
        型 = ev[0]
        if 型 == '移轉':
            _, a, b, n, _ = ev
            gn = _新格(簿, n)
            if a in 帳:
                a新 = _新格(簿, None)
                讀者.t += 1
                簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 帳[a], [gn, a新]))
                帳[a] = a新
            if b in 帳:
                b新 = _新格(簿, None)
                讀者.t += 1
                簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, b新, [帳[b], gn]))
                帳[b] = b新
        elif 型 == '全轉':
            _, a, b, _ = ev
            if a not in 帳:
                return '全半問：全轉來源缺初量'
            轉格 = 帳[a]
            帳[a] = g0
            if b in 帳:
                b新 = _新格(簿, None)
                讀者.t += 1
                簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, b新, [帳[b], 轉格]))
                帳[b] = b新
        elif 型 == '折半':
            _, a, b, _ = ev
            if a not in 帳:
                return '全半問：折半來源缺初量'
            半格 = _新格(簿, None)
            a新 = _新格(簿, None)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 帳[a], 半格, 物號, '倍', g2))
            讀者.t += 1
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 帳[a], [半格, a新]))
            帳[a] = a新
            if b and b in 帳:
                b新 = _新格(簿, None)
                讀者.t += 1
                簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, b新, [帳[b], 半格]))
                帳[b] = b新
        elif 型 == '增':
            _, a, n, _ = ev
            if a in 帳:
                gn = _新格(簿, n)
                a新 = _新格(簿, None)
                讀者.t += 1
                簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, a新, [帳[a], gn]))
                帳[a] = a新
        elif 型 == '減':
            _, a, n, _ = ev
            if a in 帳:
                gn = _新格(簿, n)
                a新 = _新格(簿, None)
                讀者.t += 1
                簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 帳[a], [gn, a新]))
                帳[a] = a新
    目標格 = 帳.get(st['目標人'])
    if not 目標格:
        return '全半問：目標人缺帳'
    簿.問 = 目標格
    return None
