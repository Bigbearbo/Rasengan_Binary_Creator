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
    表: Dict[str, Any] = {'單位表': {}, '詞數表': {}, '不規則複數': {}, '去尾表': [], '代詞表': set(), '正則': {}}
    檔 = Path(__file__).with_suffix('.jsonl')
    for 行 in 檔.read_text(encoding='utf-8').splitlines():
        行 = 行.strip()
        if not 行:
            continue
        項 = json.loads(行)
        類 = 項.get('類')
        if 類 in ('單位表', '詞數表', '不規則複數'):
            表[類] = {k.lower(): v for k, v in 項['表'].items()}
        elif 類 == '去尾表':
            表[類] = 項['表']
        elif 類 == '代詞表':
            表[類] = {x.lower() for x in 項['表']}
        elif 類 == '正則':
            表['正則'][項['鍵']] = re.compile(項['式'])
    _快取規則 = 表
    return 表

def _詞幹(w: Optional[str], 規: Dict[str, Any]) -> str:
    if not w:
        return ''
    t = re.sub('\\s+', ' ', w.strip().lower())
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

def _解析複合單位(前句們: List[str], 問句: str, 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    正 = 規['正則']
    if len(前句們) != 2:
        return None
    m1 = 正['複單長句'].match(前句們[0])
    m2 = 正['複單減句'].match(前句們[1])
    mq = 正['複單問餘'].match(問句)
    if not (m1 and m2 and mq):
        return None
    u1 = 規['單位表'].get(m1.group('u1').lower())
    u3 = 規['單位表'].get(m2.group('u3').lower())
    uq = 規['單位表'].get(mq.group('uq').lower())
    if not (u1 and u3 and uq):
        return None
    if not u1[0] == u3[0] == uq[0]:
        return None
    n1 = _轉數(m1.group('n1'), 規)
    n3 = _轉數(m2.group('n3'), 規)
    if n1 is None or n3 is None:
        return None
    n2, r2 = (None, None)
    if m1.group('n2'):
        u2 = 規['單位表'].get(m1.group('u2').lower())
        n2 = _轉數(m1.group('n2'), 規)
        if not u2 or u2[0] != u1[0] or n2 is None:
            return None
        r2 = Fraction(u2[1])
    return {'型': '複合單位', 'n1': n1, 'r1': Fraction(u1[1]), 'n2': n2, 'r2': r2, 'n3': n3, 'r3': Fraction(u3[1]), 'rq': Fraction(uq[1])}

def _解析折扣(前句們: List[str], 問句: str, 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    正 = 規['正則']
    mq = 正['問折扣付'].match(問句)
    if not mq:
        return None
    p0 = r1 = c1 = None
    for s in 前句們:
        m = 正['折扣原價'].match(s)
        if m:
            p0 = _轉數(m.group('p0'), 規)
            continue
        m = 正['折扣降價'].match(s)
        if m:
            r1 = _轉數(m.group('r1'), 規)
            continue
        m = 正['單句折原'].match(s)
        if m:
            r1 = _轉數(m.group('r1'), 規)
            p0 = _轉數(m.group('p0'), 規)
            continue
        m = 正['折價券句'].match(s)
        if m:
            c1 = _轉數(m.group('c1'), 規)
            continue
        return None
    if p0 is None or r1 is None or r1 < 0 or (r1 > 100):
        return None
    return {'型': '折扣', 'p0': p0, 'r1': r1, 'c1': c1, '問': mq.group('qk').lower()}

def _解析購物找零(前句們: List[str], 問句: str, 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    正 = 規['正則']
    mq = 正['問花費或找零'].match(問句)
    if not mq:
        return None
    問型 = '找零' if mq.group('q3') else '餘錢' if mq.group('v1') and len(mq.group('v1')) > 6 else '花費'
    問人 = (mq.group('pa') or mq.group('pb') or mq.group('pc') or '').strip()
    價表: Dict[str, Fraction] = {}
    買項: List[Tuple[str, Fraction, str]] = []
    自帶價項: List[Tuple[Fraction, Fraction]] = []
    鈔張: Optional[Fraction] = None
    鈔面: Optional[Fraction] = None
    主人: Optional[str] = None
    for s in 前句們:
        m張 = 正['持多張鈔'].match(s)
        if m張:
            cnt = _轉數(m張.group('c0'), 規)
            den = _轉數(m張.group('d0'), 規)
            if cnt is None or den is None:
                return None
            鈔張, 鈔面 = (cnt, den)
            主人 = m張.group('p1')
            continue
        m付 = 正['付鈔票句'].match(s)
        if m付:
            den = _轉數(m付.group('b0'), 規)
            if den is None:
                return None
            鈔張, 鈔面 = (Fraction(1), den)
            continue
        m價 = 正['列價多品'].findall(s)
        if m價 and len(m價) >= 1 and (not 正['買含單價'].match(s)) and (not 正['買兩項或單項'].match(s)):
            for oname, pr in m價:
                v = _轉數(pr, 規)
                if v is None:
                    return None
                價表[_詞幹(oname, 規)] = v
            continue
        m自 = 正['買含單價'].match(s)
        if m自:
            if m自.group('pr1'):
                k = _轉數(m自.group('k1'), 規)
                pr = _轉數(m自.group('pr1'), 規)
                if k is None or pr is None:
                    return None
                自帶價項.append((k, pr))
            elif m自.group('pr2'):
                k = _轉數(m自.group('k2'), 規)
                pr = _轉數(m自.group('pr2'), 規)
                if k is None or pr is None:
                    return None
                自帶價項.append((k, pr))
            elif m自.group('pr3') and m自.group('pr4'):
                p3, p4 = (_轉數(m自.group('pr3'), 規), _轉數(m自.group('pr4'), 規))
                if p3 is None or p4 is None:
                    return None
                自帶價項.append((Fraction(1), p3))
                自帶價項.append((Fraction(1), p4))
            continue
        m買 = 正['買兩項或單項'].match(s)
        if m買:
            p1 = m買.group('p1')
            if p1.lower() not in 規['代詞表']:
                主人 = p1
            買者 = 主人 or p1
            if m買.group('a0'):
                for k in 價表:
                    買項.append((買者, Fraction(1), k))
            elif m買.group('e0'):
                n1 = _轉數(m買.group('n0'), 規)
                if n1 is None or not 價表:
                    return None
                for k in 價表:
                    買項.append((買者, n1, k))
            else:
                n_raw = m買.group('n1').lower()
                n1 = Fraction(1) if len(n_raw) == 7 else _轉數(n_raw, 規)
                o1 = _詞幹(m買.group('o1'), 規)
                if n1 is None or o1 not in 價表:
                    return None
                買項.append((買者, n1, o1))
            if m買.group('p2') and m買.group('o2'):
                n2 = _轉數(m買.group('n2'), 規)
                o2 = _詞幹(m買.group('o2'), 規)
                if n2 is None or o2 not in 價表:
                    return None
                買項.append((m買.group('p2'), n2, o2))
            continue
        return None
    目標者 = 問人 if 問人 and 問人.lower() not in 規['代詞表'] else 主人
    實買: List[Tuple[Fraction, Fraction]] = list(自帶價項)
    for 買者, qty, obj in 買項:
        if 目標者 and 買者 and (買者 != 目標者):
            continue
        if obj not in 價表:
            return None
        實買.append((qty, 價表[obj]))
    if not 實買:
        return None
    if 問型 in ('找零', '餘錢') and (鈔張 is None or 鈔面 is None):
        return None
    return {'型': '購物', '項': 實買, '鈔張': 鈔張, '鈔面': 鈔面, '問': 問型}

def _解析全題(原文: str, 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    正 = 規['正則']
    if 正['模糊詞'].search(原文):
        return None
    句們 = [x.strip() for x in 正['切句'].split(原文.strip()) if x.strip()]
    if len(句們) < 2:
        return None
    前句們, 問句 = (句們[:-1], 句們[-1])
    return _解析複合單位(前句們, 問句, 規) or _解析折扣(前句們, 問句, 規) or _解析購物找零(前句們, 問句, 規)

def 複單購句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    原文 = getattr(讀者, '原文', '') or ' '.join(getattr(讀者, '句們', None) or [])
    st = _解析全題(原文, 規) if 原文 else None
    if st is None:
        return '複單購句：非複合單位或折扣購物題'
    if st['型'] == '購物' and (not getattr(讀者, '_二段回退', False)):
        return '複單購句：購物交二段處理'
    數格 = getattr(讀者.簿, '數格', None)
    if isinstance(數格, dict):
        for m in 規['正則']['取數'].finditer(s):
            數格[i, m.start()] = {'角色': '量', '值': m.group(0)}
    if not getattr(讀者, '_二段回退', False) and hasattr(讀者, '未接'):
        if isinstance(讀者.未接, list):
            讀者.未接.append('__待全半__')
        elif isinstance(讀者.未接, set):
            讀者.未接.add('__待全半__')
    return None

def 複單購問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    原文 = getattr(讀者, '原文', '') or ' '.join(getattr(讀者, '句們', None) or [])
    if not 原文:
        return '複單購問：缺原文'
    st = _解析全題(原文, 規)
    if st is None:
        return '複單購問：非複合單位或折扣購物題'
    _清簿並登數格(讀者, 規)
    簿 = 讀者.簿
    物號 = 簿.物號('量')
    簿.物註[物號] = '可分'
    if st['型'] == '複合單位':
        gn1, gr1 = (_新格(簿, st['n1']), _新格(簿, st['r1']))
        g1 = _新格(簿, None)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g1, gn1, 物號, '倍', gr1))
        if st['n2'] is not None:
            gn2, gr2 = (_新格(簿, st['n2']), _新格(簿, st['r2']))
            g2 = _新格(簿, None)
            g總 = _新格(簿, None)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g2, gn2, 物號, '倍', gr2))
            讀者.t += 1
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, g總, [g1, g2]))
        else:
            g總 = g1
        gn3, gr3 = (_新格(簿, st['n3']), _新格(簿, st['r3']))
        g減 = _新格(簿, None)
        g餘基 = _新格(簿, None)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g減, gn3, 物號, '倍', gr3))
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, g總, [g減, g餘基]))
        if st['rq'] == 1:
            簿.問 = g餘基
        else:
            grq = _新格(簿, st['rq'])
            g答 = _新格(簿, None)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g餘基, g答, 物號, '倍', grq))
            簿.問 = g答
        return None
    if st['型'] == '折扣':
        gp0 = _新格(簿, st['p0'])
        gr1 = _新格(簿, st['r1'])
        g100 = _新格(簿, Fraction(100))
        g比 = _新格(簿, None)
        g省 = _新格(簿, None)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, gr1, g100, 物號, '倍', g比))
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g省, gp0, 物號, '倍', g比))
        if st['問'].startswith('s') and st['問'].endswith('e'):
            if st['c1'] is not None:
                gc = _新格(簿, st['c1'])
                g總省 = _新格(簿, None)
                讀者.t += 1
                簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, g總省, [g省, gc]))
                簿.問 = g總省
            else:
                簿.問 = g省
            return None
        g折後 = _新格(簿, None)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, gp0, [g省, g折後]))
        if st['c1'] is not None:
            gc = _新格(簿, st['c1'])
            g實付 = _新格(簿, None)
            讀者.t += 1
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, g折後, [gc, g實付]))
            簿.問 = g實付
        else:
            簿.問 = g折後
        return None
    if st['型'] == '購物':
        小計們: List[str] = []
        for qty, pr in st['項']:
            gq = _新格(簿, qty)
            gp = _新格(簿, pr)
            gsub = _新格(簿, None)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, gsub, gq, 物號, '倍', gp))
            小計們.append(gsub)
        if len(小計們) == 1:
            g總花 = 小計們[0]
        else:
            g總花 = _新格(簿, None)
            讀者.t += 1
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, g總花, 小計們))
        if st['問'] == '花費':
            簿.問 = g總花
            return None
        g張 = _新格(簿, st['鈔張'])
        g面 = _新格(簿, st['鈔面'])
        g總鈔 = _新格(簿, None)
        g找 = _新格(簿, None)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g總鈔, g張, 物號, '倍', g面))
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, g總鈔, [g總花, g找]))
        簿.問 = g找
        return None
    return '複單購問：未支援'
