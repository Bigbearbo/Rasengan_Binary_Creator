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
    表: Dict[str, Any] = {'詞數表': {}, '單位換算': {}, '單位別名': {}, '受者別名': {}, '正則': {}}
    檔 = Path(__file__).with_suffix('.jsonl')
    for 行 in 檔.read_text(encoding='utf-8').splitlines():
        行 = 行.strip()
        if not 行:
            continue
        項 = json.loads(行)
        類 = 項.get('類')
        if 類 in ('詞數表', '單位換算', '單位別名', '受者別名'):
            表[類] = {k.lower(): v for k, v in 項['表'].items()}
        elif 類 == '正則':
            表['正則'][項['鍵']] = re.compile(項['式'])
    _快取規則 = 表
    return 表

def _轉數(s: Optional[str], 規: Dict[str, Any]) -> Optional[Fraction]:
    if not s:
        return None
    t = re.sub('\\s+', ' ', s.strip().lower())
    if t in 規['詞數表']:
        t = 規['詞數表'][t]
    try:
        return Fraction(t)
    except Exception:
        return None

def _正規單位(u: Optional[str], 規: Dict[str, Any]) -> str:
    if not u:
        return ''
    return 規['單位別名'].get(u.strip().lower(), u.strip().lower())

def _新格(簿: Any, 值: Optional[Fraction]) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _清簿並登數格(讀者: Any, 原文: str, 規: Dict[str, Any]) -> None:
    簿 = 讀者.簿
    簿.事實.clear()
    簿.量名.clear()
    if isinstance(getattr(簿, '數格', None), dict):
        簿.數格.clear()
        句們 = list(getattr(讀者, '句們', None) or [])
        for i, 句 in enumerate(句們[:-1]):
            for m in 規['正則']['取數'].finditer(句):
                簿.數格[i, m.start()] = {'角色': '量', '值': m.group(0)}
    if hasattr(讀者, '率量') and hasattr(讀者.率量, 'clear'):
        讀者.率量.clear()
    if hasattr(讀者, '未接') and hasattr(讀者.未接, 'clear'):
        讀者.未接.clear()
    if hasattr(讀者, '類量') and hasattr(讀者.類量, 'clear'):
        讀者.類量.clear()
    簿.問 = None
    讀者.t = 0

def _解析全題(原文: str, 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    正 = 規['正則']
    if 正['模糊詞'].search(原文):
        return None
    句們 = [x.strip() for x in 正['切句'].split(原文.strip()) if x.strip()]
    if len(句們) < 2:
        return None
    前句們, 問句 = (句們[:-1], 句們[-1])
    狀態: Dict[str, Any] = {'型': None, '總量': Fraction(1), '原單位': '', '等分數': None, '切片數': None, '吃切數': None, '轉份人數': None, '吃份人數': None, '次份比': None, '次份動': None, '物名': '', '受者': '', '容器': ''}
    已讀 = 0
    for s in 前句們:
        m = 正['整物均分'].match(s)
        if m:
            n = _轉數(m.group('n1'), 規)
            if n is None or n <= 0:
                return None
            狀態['型'] = '整份'
            狀態['等分數'] = n
            狀態['物名'] = m.group('o1').lower()
            狀態['受者'] = m.group('p1').lower()
            已讀 += 1
            continue
        m = 正['殘份初句'].match(s)
        if m:
            f = _轉數(m.group('f1'), 規)
            if f is None or f <= 0 or f > 1:
                return None
            狀態['總量'] = f
            狀態['物名'] = m.group('o1').lower()
            已讀 += 1
            continue
        m = 正['人分餘物'].match(s)
        if m:
            n = _轉數(m.group('n1'), 規)
            if n is None or n <= 0:
                return None
            狀態['型'] = '整份'
            狀態['等分數'] = n
            狀態['受者'] = m.group('p1').lower()
            已讀 += 1
            continue
        m = 正['等切句'].match(s)
        if m:
            n = _轉數(m.group('n1'), 規)
            if n is None or n <= 0:
                return None
            狀態['型'] = '等切'
            狀態['切片數'] = n
            狀態['物名'] = m.group('o1').lower()
            已讀 += 1
            continue
        m = 正['被動吃給片'].match(s) or 正['主動吃給片'].match(s)
        if m:
            k = _轉數(m.group('k1'), 規)
            if k is None or k < 0:
                return None
            狀態['吃切數'] = k
            已讀 += 1
            continue
        m = 正['多人轉份'].match(s)
        if m:
            k = _轉數(m.group('k1'), 規)
            if k is None or k <= 0:
                return None
            狀態['轉份人數'] = k
            已讀 += 1
            continue
        m = 正['多人吃份'].match(s)
        if m:
            k = _轉數(m.group('k1'), 規)
            if k is None or k <= 0:
                return None
            狀態['吃份人數'] = k
            已讀 += 1
            continue
        m = 正['單人轉吃次份'].match(s)
        if m:
            f = _轉數(m.group('f1'), 規)
            if f is None or f <= 0 or f > 1:
                return None
            狀態['次份比'] = f
            狀態['次份動'] = m.group('v1').lower()
            已讀 += 1
            continue
        m = 正['實量連切'].match(s)
        if m:
            q = _轉數(m.group('q1'), 規)
            n = _轉數(m.group('n1'), 規)
            if q is None or n is None or q <= 0 or (n <= 0):
                return None
            狀態['型'] = '實量切'
            狀態['總量'] = q
            狀態['原單位'] = _正規單位(m.group('u1'), 規)
            狀態['等分數'] = n
            狀態['容器'] = m.group('k1').lower()
            已讀 += 1
            continue
        m = 正['容器裝實量'].match(s)
        if m:
            q = _轉數(m.group('q1'), 規)
            if q is None or q <= 0:
                return None
            狀態['型'] = '實量切'
            狀態['總量'] = q
            狀態['原單位'] = _正規單位(m.group('u1'), 規)
            已讀 += 1
            continue
        m = 正['它均分入'].match(s)
        if m:
            n = _轉數(m.group('n1'), 規)
            if n is None or n <= 0:
                return None
            狀態['等分數'] = n
            狀態['容器'] = m.group('k1').lower()
            已讀 += 1
            continue
        return None
    if 已讀 != len(前句們):
        return None
    for 問鍵 in ('問每人幾分', '問友得幾分', '問剩幾分', '問已吃幾分', '問每段長', '問每容多少', '問多人合得'):
        mq = 正[問鍵].match(問句)
        if mq:
            狀態['問型'] = 問鍵
            狀態['問命中'] = mq
            return 狀態
    return None

def 整均句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    原文 = getattr(讀者, '原文', '') or ' '.join(getattr(讀者, '句們', None) or [])
    if not 原文 or _解析全題(原文, 規) is None:
        return '整均句：非整體均分題'
    數格 = getattr(讀者.簿, '數格', None)
    if isinstance(數格, dict):
        for m in 規['正則']['取數'].finditer(s):
            數格[i, m.start()] = {'角色': '量', '值': m.group(0)}
    return None

def 整均問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    原文 = getattr(讀者, '原文', '') or ' '.join(getattr(讀者, '句們', None) or [])
    if not 原文:
        return '整均問：缺原文'
    st = _解析全題(原文, 規)
    if st is None:
        return '整均問：非整體均分題'
    _清簿並登數格(讀者, 原文, 規)
    簿 = 讀者.簿
    物號 = 簿.物號('量')
    簿.物註[物號] = '可分'
    問型 = st['問型']
    mq = st['問命中']
    if mq.groupdict().get('o1') and st['物名']:
        問物詞 = set(mq.group('o1').lower().split())
        原物詞 = set(st['物名'].lower().split())
        if not 問物詞 & 原物詞:
            return '整均問：問句物品與題身不符'
    if 問型 == '問每人幾分' and mq.groupdict().get('p1') and st['受者']:
        受表 = 規['受者別名']
        問受 = 受表.get(mq.group('p1').lower(), mq.group('p1').lower().rstrip('s'))
        原受 = 受表.get(st['受者'].lower(), st['受者'].lower().rstrip('s'))
        if 問受 != 原受:
            return '整均問：問句受者與題身不符'
    if st['型'] == '整份' and st['等分數'] is not None:
        g總 = _新格(簿, st['總量'])
        g數 = _新格(簿, st['等分數'])
        g份 = _新格(簿, None)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g總, g份, 物號, '倍', g數))
        if 問型 == '問每人幾分' and st['轉份人數'] is None and (st['吃份人數'] is None) and (st['次份比'] is None):
            簿.問 = g份
            return None
        if 問型 == '問友得幾分' and st['轉份人數'] is not None:
            if st['轉份人數'] > st['等分數']:
                return '整均問：轉份人數超總數'
            g轉 = _新格(簿, st['轉份人數'])
            g答 = _新格(簿, None)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g答, g份, 物號, '倍', g轉))
            簿.問 = g答
            return None
        if 問型 == '問剩幾分' and st['吃份人數'] is not None:
            if st['吃份人數'] > st['等分數']:
                return '整均問：吃份人數超總數'
            g吃數 = _新格(簿, st['吃份人數'])
            g吃量 = _新格(簿, None)
            g餘 = _新格(簿, None)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g吃量, g份, 物號, '倍', g吃數))
            讀者.t += 1
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, g總, [g吃量, g餘]))
            簿.問 = g餘
            return None
        if 問型 in ('問友得幾分', '問已吃幾分') and st['次份比'] is not None:
            g比 = _新格(簿, st['次份比'])
            g答 = _新格(簿, None)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g答, g份, 物號, '倍', g比))
            簿.問 = g答
            return None
        return '整均問：整份問型不匹配'
    if st['型'] == '等切' and st['切片數'] is not None and (st['吃切數'] is not None):
        if st['吃切數'] > st['切片數']:
            return '整均問：吃切數超過總切數'
        g全 = _新格(簿, st['切片數'])
        g吃 = _新格(簿, st['吃切數'])
        g餘 = _新格(簿, None)
        g答 = _新格(簿, None)
        if 問型 == '問剩幾分':
            讀者.t += 1
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, g全, [g吃, g餘]))
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g餘, g答, 物號, '倍', g全))
            簿.問 = g答
            return None
        if 問型 == '問已吃幾分':
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g吃, g答, 物號, '倍', g全))
            簿.問 = g答
            return None
        return '整均問：等切問型不匹配'
    if st['型'] == '實量切' and st['等分數'] is not None:
        g總 = _新格(簿, st['總量'])
        g數 = _新格(簿, st['等分數'])
        g每 = _新格(簿, None)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g總, g每, 物號, '倍', g數))
        if 問型 in ('問每段長', '問每容多少'):
            問單 = _正規單位(mq.group('u2'), 規) if mq.groupdict().get('u2') else ''
            if not 問單 or 問單 == st['原單位']:
                簿.問 = g每
                return None
            鍵 = f"{st['原單位']}->{問單}"
            if 鍵 in 規['單位換算']:
                g率 = _新格(簿, Fraction(規['單位換算'][鍵]))
                g換 = _新格(簿, None)
                讀者.t += 1
                簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g換, g每, 物號, '倍', g率))
                簿.問 = g換
                return None
            return '整均問：單位不匹配'
        if 問型 == '問多人合得':
            m數 = _轉數(mq.group('m1'), 規)
            問單 = _正規單位(mq.group('u2'), 規)
            if m數 is None or m數 <= 0 or m數 > st['等分數']:
                return '整均問：人數無效'
            if 問單 and 問單 != st['原單位']:
                return '整均問：多人合得單位不匹配'
            gm = _新格(簿, m數)
            g答 = _新格(簿, None)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g答, g每, 物號, '倍', gm))
            簿.問 = g答
            return None
    return '整均問：不匹配'
