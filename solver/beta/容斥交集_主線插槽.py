# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '容斥交集_主線插槽.jsonl'
_快取規則: Optional[Dict[str, Any]] = None

def _找檔案(檔名: str) -> Optional[Path]:
    目前 = Path(__file__).resolve().parent
    候選 = [目前 / 檔名, 目前 / '英文階梯' / '概念表_分' / 檔名]
    for 上 in 目前.parents:
        候選.append(上 / '英文階梯' / '概念表_分' / 檔名)
    for p in 候選:
        if p.is_file():
            return p
    return None

def _載入規則() -> Dict[str, Any]:
    global _快取規則
    if _快取規則 is not None:
        return _快取規則
    徑 = _找檔案(_規則檔名)
    if 徑 is None:
        raise FileNotFoundError(f'找不到 {_規則檔名}')
    模糊式 = None
    數值式 = None
    敘述式們: List[Tuple[str, re.Pattern]] = []
    問殼們: List[Tuple[str, re.Pattern]] = []
    with 徑.open('r', encoding='utf-8') as f:
        for 行 in f:
            行 = 行.strip()
            if not 行:
                continue
            d = json.loads(行)
            g = d.get('組別')
            if g == '模糊量詞':
                模糊式 = re.compile(d['正則'])
            elif g == '數值位式':
                數值式 = re.compile(d['正則'])
            elif g == '敘述式':
                敘述式們.append((d['型'], re.compile(d['正則'])))
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
    _快取規則 = {'模糊式': 模糊式, '數值式': 數值式, '敘述式們': 敘述式們, '問殼們': 問殼們}
    return _快取規則

def _轉非負整數(s: str) -> Optional[Fraction]:
    try:
        v = Fraction(s.replace(',', '').strip())
        return v if v >= 0 and v.denominator == 1 else None
    except Exception:
        return None

def _正規標籤(s: str) -> str:
    return ' '.join((s or '').strip().lower().split())

def _登數格(簿: Any, i: int, 位: int, 文: str, 值: Fraction, 角色: str) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}
    return 名

def _補量(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _加總事實(簿: Any, 讀者: Any, 總格: str, 項一: str, 項二: str) -> None:
    編 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, 讀者.t, 總格, [項一, 項二]))

def 容斥交集句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '容斥交集句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '容斥交集句：含模糊量詞'
    命中型 = ''
    命中 = None
    for 型, 式 in 規['敘述式們']:
        m = 式.match(s)
        if m:
            命中型 = 型
            命中 = m
            break
    if 命中 is None:
        return '容斥交集句：非容斥句型'
    簿 = 讀者.簿
    狀態 = getattr(讀者, '容斥交集', None)
    if 命中型 in ('總兩項', '總兩項皆無', '總兩項皆有'):
        if 狀態 is not None:
            return '容斥交集句：重複起句'
        總值 = _轉非負整數(命中.group(1))
        甲值 = _轉非負整數(命中.group(2))
        甲名 = _正規標籤(命中.group(3))
        乙值 = _轉非負整數(命中.group(4))
        乙名 = _正規標籤(命中.group(5))
        if 總值 is None or 總值 <= 0 or 甲值 is None or (乙值 is None) or (not 甲名) or (not 乙名) or (甲名 == 乙名):
            return '容斥交集句：基本數值或標籤無效'
        if 甲值 > 總值 or 乙值 > 總值:
            return '容斥交集句：子集大於總數'
        總格 = _登數格(簿, i, 命中.start(1), 命中.group(1), 總值, '容斥總')
        甲格 = _登數格(簿, i, 命中.start(2), 命中.group(2), 甲值, '容斥甲')
        乙格 = _登數格(簿, i, 命中.start(4), 命中.group(4), 乙值, '容斥乙')
        狀態 = {'總': 總格, '總值': 總值, '甲': 甲格, '甲值': 甲值, '甲名': 甲名, '乙': 乙格, '乙值': 乙值, '乙名': 乙名, '至少一': False, '皆無': None, '皆無值': None, '交集': None, '交集值': None}
        if 命中型 == '總兩項皆無':
            無值 = _轉非負整數(命中.group(6))
            if 無值 is None or 無值 > 總值:
                return '容斥交集句：皆無數值無效'
            狀態['皆無'] = _登數格(簿, i, 命中.start(6), 命中.group(6), 無值, '容斥皆無')
            狀態['皆無值'] = 無值
        elif 命中型 == '總兩項皆有':
            交值 = _轉非負整數(命中.group(6))
            if 交值 is None or 交值 > 甲值 or 交值 > 乙值:
                return '容斥交集句：交集大於子集'
            狀態['交集'] = _登數格(簿, i, 命中.start(6), 命中.group(6), 交值, '容斥交集')
            狀態['交集值'] = 交值
        讀者.容斥交集 = 狀態
        return None
    if 狀態 is None:
        return '容斥交集句：缺少總數起句'
    if 命中型 == '至少一句':
        if 狀態['皆無'] is not None:
            return '容斥交集句：已給皆無又給至少一'
        狀態['至少一'] = True
        return None
    if 命中型 == '皆無補句':
        if 狀態['皆無'] is not None or 狀態['至少一']:
            return '容斥交集句：重複皆無或與至少一衝突'
        無值 = _轉非負整數(命中.group(1))
        if 無值 is None or 無值 > 狀態['總值']:
            return '容斥交集句：皆無數值無效'
        狀態['皆無'] = _登數格(簿, i, 命中.start(1), 命中.group(1), 無值, '容斥皆無')
        狀態['皆無值'] = 無值
        return None
    if 命中型 == '皆有補句':
        if 狀態['交集'] is not None:
            return '容斥交集句：重複交集'
        交值 = _轉非負整數(命中.group(1))
        if 交值 is None or 交值 > 狀態['甲值'] or 交值 > 狀態['乙值']:
            return '容斥交集句：交集大於子集'
        狀態['交集'] = _登數格(簿, i, 命中.start(1), 命中.group(1), 交值, '容斥交集')
        狀態['交集值'] = 交值
        return None
    return '容斥交集句：未支援句型'

def _通報未用數格(讀者: Any, 簿: Any, 檢查函式: Any, 模組名: str) -> None:
    通報 = getattr(簿, '通報', None)
    if not isinstance(通報, list):
        通報 = []
        簿.通報 = 通報
    讀者報 = getattr(讀者, '未用數格通報', None)
    if not isinstance(讀者報, list):
        讀者報 = []
        讀者.未用數格通報 = 讀者報
    未接 = getattr(讀者, '未接', None)
    for k, c in 簿.數格.items():
        if k[0] < 0 or 檢查函式(k, c):
            continue
        格 = c.get('格')
        文 = c.get('文') or str(c.get('值', ''))
        訊 = f"【未用數格通報】{模組名}：第 {k[0] + 1} 句數字 {文}（角色：{c.get('角色') or '未分類'}）未參與計算，已通報略過"
        if 訊 not in 通報:
            通報.append(訊)
        if 訊 not in 讀者報:
            讀者報.append(訊)
        if isinstance(未接, set) and 格:
            未接.discard(格)
            for f in list(簿.事實):
                if isinstance(f, tuple) and len(f) >= 5 and (f[0] == '率') and (f[3] == 格 or f[4] == 格):
                    未接.discard(f[3])
                    未接.discard(f[4])

def 容斥交集問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '容斥交集問：空問句'
    狀態 = getattr(讀者, '容斥交集', None)
    if 狀態 is None:
        return '容斥交集問：無容斥狀態'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '容斥交集問：含模糊量詞'
    簿 = 讀者.簿
    未接 = getattr(讀者, '未接', None)
    至少一式 = next((式 for 型, 式 in 規['敘述式們'] if 型 == '至少一句'), None)
    至少一句號們 = set()
    if 至少一式 is not None:
        for idx, 句 in enumerate(getattr(讀者, '句們', []) or []):
            if isinstance(句, str) and 至少一式.match(句.strip()):
                if 狀態['皆無'] is not None:
                    return '容斥交集問：已給皆無又給至少一'
                狀態['至少一'] = True
                至少一句號們.add(idx)
    允許角色 = {'容斥總', '容斥甲', '容斥乙', '容斥皆無', '容斥交集'}
    至少一格們 = set()
    for k, c in 簿.數格.items():
        if k[0] < 0:
            continue
        if k[0] in 至少一句號們 and c.get('值') == Fraction(1):
            if c.get('格'):
                至少一格們.add(c['格'])
                if isinstance(未接, set):
                    未接.discard(c['格'])
            continue
        if c.get('角色') not in 允許角色:
            _通報未用數格(讀者, 簿, lambda kk, cc: kk != k, '容斥交集問')
    if 至少一格們:
        for f in list(簿.事實):
            if isinstance(f, tuple) and len(f) >= 5 and (f[0] == '率') and (f[3] in 至少一格們):
                if isinstance(未接, set):
                    未接.discard(f[3])
                    未接.discard(f[4])
                簿.事實.remove(f)
    問型 = ''
    命中 = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型 = 型
            命中 = m
            break
    if not 問型:
        return '容斥交集問：非容斥問句'
    總 = 狀態['總']
    甲 = 狀態['甲']
    乙 = 狀態['乙']
    皆無 = 狀態['皆無']
    交集 = 狀態['交集']
    至少一 = 狀態['至少一']
    if not 至少一 and 皆無 is None and (交集 is None):
        return '容斥交集問：未交代至少一項或皆無，交集不定'
    和格 = _補量(簿)
    _加總事實(簿, 讀者, 和格, 甲, 乙)
    if 至少一:
        聯集 = 總
    elif 皆無 is not None:
        聯集 = _補量(簿)
        _加總事實(簿, 讀者, 總, 聯集, 皆無)
    else:
        聯集 = _補量(簿)
    if 問型 == '問交集':
        if 交集 is not None:
            簿.問 = 交集
            return None
        if not 至少一 and 皆無 is None:
            return '容斥交集問：缺少聯集條件'
        答 = _補量(簿)
        _加總事實(簿, 讀者, 和格, 聯集, 答)
        簿.問 = 答
        return None
    if 問型 == '問聯集':
        if 至少一:
            簿.問 = 總
            return None
        if 交集 is not None:
            _加總事實(簿, 讀者, 和格, 聯集, 交集)
            簿.問 = 聯集
            return None
        if 皆無 is not None:
            簿.問 = 聯集
            return None
        return '容斥交集問：條件不足'
    if 問型 == '問皆無':
        if 皆無 is not None:
            簿.問 = 皆無
            return None
        if 交集 is None:
            return '容斥交集問：缺少交集條件'
        _加總事實(簿, 讀者, 和格, 聯集, 交集)
        答 = _補量(簿)
        _加總事實(簿, 讀者, 總, 聯集, 答)
        簿.問 = 答
        return None
    if 問型 == '問只項':
        目標 = _正規標籤(命中.group(1))
        if 目標 == 狀態['甲名']:
            母格 = 甲
        elif 目標 == 狀態['乙名']:
            母格 = 乙
        else:
            return '容斥交集問：目標項目不符'
        if 交集 is None:
            if not 至少一 and 皆無 is None:
                return '容斥交集問：缺少交集或聯集條件'
            交集 = _補量(簿)
            _加總事實(簿, 讀者, 和格, 聯集, 交集)
        答 = _補量(簿)
        _加總事實(簿, 讀者, 母格, 答, 交集)
        簿.問 = 答
        return None
    return '容斥交集問：未支援問型'
