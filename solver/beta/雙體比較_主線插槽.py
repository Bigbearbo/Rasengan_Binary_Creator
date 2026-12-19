# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '雙體比較_主線插槽.jsonl'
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
    長度表: Dict[str, str] = {}
    時間表: Dict[str, str] = {}
    敘述式們: List[Tuple[str, re.Pattern]] = []
    問殼們: List[Tuple[str, re.Pattern]] = []
    小詞: set = set()
    圖形鍵: Dict[str, str] = {}
    with 徑.open('r', encoding='utf-8') as f:
        for 行 in f:
            行 = 行.strip()
            if not 行:
                continue
            d = json.loads(行)
            g = d.get('組別')
            if g == '模糊量詞':
                模糊式 = re.compile(d['正則'])
            elif g == '長度單位':
                長度表 = {k.lower(): v for k, v in d.get('對照', {}).items()}
            elif g == '時間單位':
                時間表 = {k.lower(): v for k, v in d.get('對照', {}).items()}
            elif g == '敘述式':
                敘述式們.append((d['型'], re.compile(d['正則'])))
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
            elif g == '問詞對照':
                小詞.update((x.lower() for x in d.get('小詞', [])))
                圖形鍵.update({k.lower(): v for k, v in d.get('圖形名', {}).items()})
    _快取規則 = {'模糊式': 模糊式, '長度表': 長度表, '時間表': 時間表, '敘述式們': 敘述式們, '問殼們': 問殼們, '小詞': 小詞, '圖形鍵': 圖形鍵}
    return _快取規則

def _借格(簿: Any, 值: Fraction, 收編: set) -> str:
    for k, c in 簿.數格.items():
        if k[0] >= 0 and c.get('格') and (c['格'] not in 收編) and (簿.量名.get(c['格']) == 值 or c.get('值') == 值):
            if 簿.量名.get(c['格']) is None:
                簿.量名[c['格']] = 值
            收編.add(c['格'])
            return c['格']
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    收編.add(名)
    return 名

def _補量(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _清未接與通報(讀者: Any, 簿: Any, 收編: set, 模組名: str) -> None:
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        for g in 收編:
            未接.discard(g)
        for f in list(簿.事實):
            if isinstance(f, tuple) and len(f) >= 5 and (f[0] == '率') and (f[3] in 收編 or f[4] in 收編):
                未接.discard(f[3])
                未接.discard(f[4])
                簿.事實.remove(f)
            elif isinstance(f, tuple) and len(f) >= 5 and (f[0] == '加總') and (f[3] in 收編) and (簿.量名.get(f[3]) is not None):
                簿.事實.remove(f)
    通報 = getattr(簿, '通報', None)
    if not isinstance(通報, list):
        通報 = []
        簿.通報 = 通報
    for k, c in 簿.數格.items():
        if k[0] >= 0 and c.get('格') and (c['格'] not in 收編):
            文 = c.get('文') or str(c.get('值', ''))
            通報.append(f'【未用數格通報】{模組名}：第 {k[0] + 1} 句數字 {文} 未參與計算，已通報略過')
            if isinstance(未接, set):
                未接.discard(c['格'])

def 雙體比較問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '雙體比較問：空問句'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '雙體比較問：含模糊量詞'
    問型, 命中 = ('', None)
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型, 命中 = (型, m)
            break
    if not 問型 or 命中 is None:
        return '雙體比較問：非雙體比較問句'
    句們 = (getattr(讀者, '句們', None) or [])[:-1]
    簿 = 讀者.簿
    數號 = 簿.物號('數')
    簿.物註[數號] = '可分'
    收編: set = set()
    if 問型 == '問速率差':
        u長問 = 規['長度表'].get(命中.group(1).lower())
        u時問 = 規['時間表'].get(命中.group(2).lower())
        主A = 命中.group(3).lower()
        主B = 命中.group(4).lower()
        if not u長問 or not u時問:
            return '雙體比較問：未知速率單位'
        行式 = next((式 for 型, 式 in 規['敘述式們'] if 型 == '速率行程'), None)
        if 行式 is None:
            return '雙體比較問：缺少速率行程規則'
        速表: Dict[str, str] = {}
        for s in 句們:
            m = 行式.match((s or '').strip())
            if not m:
                continue
            主 = m.group(1).lower()
            u長 = 規['長度表'].get(m.group(3).lower())
            u時 = 規['時間表'].get(m.group(5).lower())
            if u長 != u長問 or u時 != u時問:
                return '雙體比較問：速率單位不符'
            距 = Fraction(m.group(2))
            時 = Fraction(m.group(4))
            if 距 <= 0 or 時 <= 0:
                return '雙體比較問：距離或時間非正數'
            距格 = _借格(簿, 距, 收編)
            時格 = _借格(簿, 時, 收編)
            速格 = _補量(簿)
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 距格, 速格, 數號, '倍', 時格))
            速表[主] = 速格
        if 主A not in 速表 or 主B not in 速表:
            return '雙體比較問：找不到對應雙車速率'
        _清未接與通報(讀者, 簿, 收編, '雙體比較問')
        差格 = _補量(簿)
        問低 = 問句.lower()
        是小 = any((w in 問低 for w in 規['小詞']))
        大格, 小格 = (速表[主B], 速表[主A]) if 是小 else (速表[主A], 速表[主B])
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 大格, [小格, 差格]))
        簿.問 = 差格
        return None
    if 問型 == '問面積差':
        u長問 = 規['長度表'].get(命中.group(1).lower())
        形A = 命中.group(2).lower()
        形B = 命中.group(3).lower()
        if not u長問:
            return '雙體比較問：未知面積單位'
        長式 = next((式 for 型, 式 in 規['敘述式們'] if 型 == '長方形長寬'), None)
        正式 = next((式 for 型, 式 in 規['敘述式們'] if 型 == '正方形邊長'), None)
        面積表: Dict[str, str] = {}
        for s in 句們:
            st = (s or '').strip()
            if 長式:
                m = 長式.match(st)
                if m:
                    u1 = 規['長度表'].get(m.group(2).lower())
                    u2 = 規['長度表'].get(m.group(4).lower())
                    if u1 != u長問 or u2 != u長問:
                        return '雙體比較問：長方形單位不符'
                    長格 = _借格(簿, Fraction(m.group(1)), 收編)
                    寬格 = _借格(簿, Fraction(m.group(3)), 收編)
                    面格 = _補量(簿)
                    簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 面格, 長格, 數號, '倍', 寬格))
                    面積表['長方'] = 面格
                    continue
            if 正式:
                m = 正式.match(st)
                if m:
                    u1 = 規['長度表'].get(m.group(2).lower())
                    if u1 != u長問:
                        return '雙體比較問：正方形單位不符'
                    邊格 = _借格(簿, Fraction(m.group(1)), 收編)
                    面格 = _補量(簿)
                    簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 面格, 邊格, 數號, '倍', 邊格))
                    面積表['正方'] = 面格
        鍵A = 規['圖形鍵'].get(形A, 形A)
        鍵B = 規['圖形鍵'].get(形B, 形B)
        if 鍵A not in 面積表 or 鍵B not in 面積表:
            return '雙體比較問：找不到對應雙圖形面積'
        _清未接與通報(讀者, 簿, 收編, '雙體比較問')
        差格 = _補量(簿)
        問低 = 問句.lower()
        是小 = any((w in 問低 for w in 規['小詞']))
        大格, 小格 = (面積表[鍵B], 面積表[鍵A]) if 是小 else (面積表[鍵A], 面積表[鍵B])
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 大格, [小格, 差格]))
        簿.問 = 差格
        return None
    return '雙體比較問：未支援問型'
