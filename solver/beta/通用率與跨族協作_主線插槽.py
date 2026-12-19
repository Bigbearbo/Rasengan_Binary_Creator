# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '通用率與跨族協作_主線插槽.jsonl'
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
    容積表: Dict[str, Tuple[str, Fraction]] = {}
    面積表: Dict[str, Tuple[str, Fraction]] = {}
    時間表: Dict[str, Fraction] = {}
    排水動詞: set = set()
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
            elif g == '容積單位表':
                for k, v in d['對照'].items():
                    容積表[k.lower()] = (v[0], Fraction(v[1]))
            elif g == '面積單位表':
                for k, v in d['對照'].items():
                    面積表[k.lower()] = (v[0], Fraction(v[1]))
            elif g == '時間單位表':
                for k, v in d['對照'].items():
                    時間表[k.lower()] = Fraction(v)
            elif g == '排水動詞':
                排水動詞 = {w.lower() for w in d['詞形']}
            elif g == '敘述式':
                敘述式們.append((d['型'], re.compile(d['正則'])))
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
    _快取規則 = {'模糊式': 模糊式, '容積表': 容積表, '面積表': 面積表, '時間表': 時間表, '排水動詞': 排水動詞, '敘述式們': 敘述式們, '問殼們': 問殼們}
    return _快取規則

def _轉正數(s: Optional[str]) -> Optional[Fraction]:
    if not s:
        return None
    try:
        v = Fraction(s.replace(',', '').strip())
        return v if v > 0 else None
    except Exception:
        return None

def _取率狀態(讀者: Any) -> Dict[str, Any]:
    狀態 = getattr(讀者, '通用率', None)
    if 狀態 is None:
        狀態 = {'容積流率們': [], '面積施工率': None, '面積單價': None, '已讀句': set(), '已收格': set()}
        讀者.通用率 = 狀態
    return 狀態

def _格已由換算(簿: Any, 格: str) -> bool:
    for f in getattr(簿, '事實', []) or []:
        if isinstance(f, tuple) and len(f) >= 5 and (f[0] == '加總') and (f[3] == 格):
            return True
    return False

def _登或找格(簿: Any, 狀態: Dict[str, Any], i: int, 位: int, 文: str, 值: Fraction, 角色: str) -> Tuple[str, bool]:
    if True:
        for (句序, _位), c in 簿.數格.items():
            if i >= 0 and 句序 != i:
                continue
            if i < 0 and 句序 < 0:
                continue
            格 = c.get('格')
            if not 格 or 格 in 狀態['已收格']:
                continue
            if 簿.量名.get(格) == 值 or c.get('值') == 值:
                已換 = _格已由換算(簿, 格)
                if 簿.量名.get(格) is None and (not 已換):
                    簿.量名[格] = 值
                c['角色'] = 角色
                狀態['已收格'].add(格)
                return (格, 已換)
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    if i >= 0:
        該位已有 = any((k[0] == i and abs(k[1] - 位) <= 2 for k in 簿.數格))
        if not 該位已有:
            簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}
    狀態['已收格'].add(名)
    return (名, False)

def _常數格(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _補量(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _數號(簿: Any) -> str:
    號 = 簿.物號('數')
    簿.物註[號] = '可分'
    return 號

def _加倍(簿: Any, t: int, 號: str, 左: str, 右: str, 倍格: str) -> None:
    簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', t, 左, 右, 號, '倍', 倍格))

def _加總(簿: Any, t: int, 總格: str, 項們: List[str]) -> None:
    簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', t, 總格, 項們))

def _換次方單位(簿: Any, t: int, 號: str, 原格: str, 原係: Fraction, 次方: int) -> str:
    if 原係 == 1:
        return 原格
    cur = 原格
    原係格 = _常數格(簿, 原係)
    for _ in range(次方):
        基 = _補量(簿)
        _加倍(簿, t, 號, 基, cur, 原係格)
        cur = 基
    return cur

def _換算率至基準(簿: Any, t: int, 號: str, 原格: str, 分子係: Fraction, 分母係: Fraction) -> str:
    cur = 原格
    if 分子係 != 1:
        c = _常數格(簿, 分子係)
        下 = _補量(簿)
        _加倍(簿, t, 號, 下, cur, c)
        cur = 下
    if 分母係 != 1:
        c = _常數格(簿, 分母係)
        下 = _補量(簿)
        _加倍(簿, t, 號, cur, 下, c)
        cur = 下
    return cur

def 通用率句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '通用率句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '通用率句：含模糊量詞'
    狀態 = _取率狀態(讀者)
    if i >= 0 and i in 狀態['已讀句']:
        return None
    簿 = 讀者.簿
    t = 讀者.t
    號 = _數號(簿)
    s清 = s.strip()
    for 型, 式 in 規['敘述式們']:
        m = 式.match(s清)
        if not m:
            continue
        if 型 == '容積流率':
            動詞 = m.group(2).strip().lower()
            rv = _轉正數(m.group(3))
            vu = 規['容積表'].get(' '.join(m.group(4).lower().split()))
            tu = 規['時間表'].get(m.group(5).strip().lower())
            if not (rv and vu and tu):
                return '通用率句：容積流率數值或單位無效'
            rg, _ = _登或找格(簿, 狀態, i, m.start(3), m.group(3), rv, '通用流率')
            率基 = _換算率至基準(簿, t, 號, rg, vu[1], tu)
            方向 = '排' if 動詞 in 規['排水動詞'] else '正'
            狀態['容積流率們'].append({'維度': vu[0], '率基': 率基, '方向': 方向})
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
        if 型 == '面積施工率':
            rv = _轉正數(m.group(2))
            au = 規['面積表'].get(' '.join(m.group(3).lower().split()))
            tu = 規['時間表'].get(m.group(4).strip().lower())
            if not (rv and au and tu):
                return '通用率句：面積施工率無效'
            rg, _ = _登或找格(簿, 狀態, i, m.start(2), m.group(2), rv, '通用施工率')
            率基 = _換算率至基準(簿, t, 號, rg, au[1], tu)
            狀態['面積施工率'] = {'維度': au[0], '率基': 率基}
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
        if 型 == '面積單價':
            pv = _轉正數(m.group(1))
            au = 規['面積表'].get(' '.join(m.group(2).lower().split()))
            if not (pv and au):
                return '通用率句：面積單價無效'
            pg, _ = _登或找格(簿, 狀態, i, m.start(1), m.group(1), pv, '通用面積單價')
            價基 = _換算率至基準(簿, t, 號, pg, Fraction(1), au[1])
            狀態['面積單價'] = {'維度': au[0], '價基': 價基}
            if i >= 0:
                狀態['已讀句'].add(i)
            return None
    return '通用率句：非通用率句型'

def _建幾何基準體積(簿: Any, t: int, 號: str, 幾狀: Dict[str, Any]) -> Optional[Tuple[str, str]]:
    形 = 幾狀.get('形')
    維度 = 幾狀.get('維度')
    各係 = 幾狀.get('各係', {})
    體維 = '公體' if 維度 == '公長' else '英體' if 維度 == '英長' else None
    if not 體維:
        return None
    if 形 == '長方體' and all((k in 幾狀 for k in ('長格', '寬格', '高格'))):
        g長 = _換次方單位(簿, t, 號, 幾狀['長格'], 各係['長'], 1)
        g寬 = _換次方單位(簿, t, 號, 幾狀['寬格'], 各係['寬'], 1)
        g高 = _換次方單位(簿, t, 號, 幾狀['高格'], 各係['高'], 1)
        底 = _補量(簿)
        _加倍(簿, t, 號, 底, g長, g寬)
        體 = _補量(簿)
        _加倍(簿, t, 號, 體, 底, g高)
        return (體維, 體)
    if 形 == '正方體' and '邊格' in 幾狀:
        g邊 = _換次方單位(簿, t, 號, 幾狀['邊格'], 各係['邊'], 1)
        面 = _補量(簿)
        _加倍(簿, t, 號, 面, g邊, g邊)
        體 = _補量(簿)
        _加倍(簿, t, 號, 體, 面, g邊)
        return (體維, 體)
    return None

def _建幾何基準面積(簿: Any, t: int, 號: str, 幾狀: Dict[str, Any]) -> Optional[Tuple[str, str]]:
    形 = 幾狀.get('形')
    維度 = 幾狀.get('維度')
    各係 = 幾狀.get('各係', {})
    面維 = '公面' if 維度 == '公長' else '英面' if 維度 == '英長' else None
    if not 面維:
        return None
    if 形 == '平行四邊形' and '底格' in 幾狀 and ('高格' in 幾狀):
        g底 = _換次方單位(簿, t, 號, 幾狀['底格'], 各係['底'], 1)
        g高 = _換次方單位(簿, t, 號, 幾狀['高格'], 各係['高'], 1)
        面 = _補量(簿)
        _加倍(簿, t, 號, 面, g底, g高)
        return (面維, 面)
    if 形 == '梯形' and all((k in 幾狀 for k in ('底1格', '底2格', '高格'))):
        g1 = _換次方單位(簿, t, 號, 幾狀['底1格'], 各係['底1'], 1)
        g2 = _換次方單位(簿, t, 號, 幾狀['底2格'], 各係['底2'], 1)
        g高 = _換次方單位(簿, t, 號, 幾狀['高格'], 各係['高'], 1)
        和 = _補量(簿)
        _加總(簿, t, 和, [g1, g2])
        積 = _補量(簿)
        _加倍(簿, t, 號, 積, 和, g高)
        常2 = _常數格(簿, Fraction(2))
        面 = _補量(簿)
        _加倍(簿, t, 號, 積, 面, 常2)
        return (面維, 面)
    if 形 == '正方體' and '邊格' in 幾狀:
        g邊 = _換次方單位(簿, t, 號, 幾狀['邊格'], 各係['邊'], 1)
        單面 = _補量(簿)
        _加倍(簿, t, 號, 單面, g邊, g邊)
        常6 = _常數格(簿, Fraction(6))
        表 = _補量(簿)
        _加倍(簿, t, 號, 表, 單面, 常6)
        return (面維, 表)
    if 形 == '長方體' and all((k in 幾狀 for k in ('長格', '寬格', '高格'))):
        g長 = _換次方單位(簿, t, 號, 幾狀['長格'], 各係['長'], 1)
        g寬 = _換次方單位(簿, t, 號, 幾狀['寬格'], 各係['寬'], 1)
        g高 = _換次方單位(簿, t, 號, 幾狀['高格'], 各係['高'], 1)
        m1, m2, m3 = (_補量(簿), _補量(簿), _補量(簿))
        _加倍(簿, t, 號, m1, g長, g寬)
        _加倍(簿, t, 號, m2, g長, g高)
        _加倍(簿, t, 號, m3, g寬, g高)
        半 = _補量(簿)
        _加總(簿, t, 半, [m1, m2, m3])
        常2 = _常數格(簿, Fraction(2))
        表 = _補量(簿)
        _加倍(簿, t, 號, 表, 半, 常2)
        return (面維, 表)
    return None

def _合成率(簿: Any, t: int, 格們: List[str]) -> str:
    if len(格們) == 1:
        return 格們[0]
    總 = _補量(簿)
    _加總(簿, t, 總, 格們)
    return 總

def 跨族協作問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '跨族協作問：空問句'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '跨族協作問：含模糊量詞'
    問型 = ''
    m = None
    for 型, 式 in 規['問殼們']:
        mm = 式.match(問句.strip())
        if mm:
            問型, m = (型, mm)
            break
    if not 問型 or m is None:
        return '跨族協作問：非跨族協作問句'
    if 問型 in ('問總流容積', '問總施工面積'):
        時狀 = getattr(讀者, '時間區間', None)
        if 時狀 is None and 原文:
            主線模組 = sys.modules.get('每句出事實')
            句讀者們 = 主線模組._句讀者們() if 主線模組 and hasattr(主線模組, '_句讀者們') else []
            for 句 in [j.strip() for j in re.split('(?<=[.?!])\\s+', 原文) if j.strip()][:-1]:
                for _名, 函 in 句讀者們:
                    if 函 is 通用率句:
                        continue
                    try:
                        函(讀者, -1, 句)
                    except Exception:
                        pass
                時狀 = getattr(讀者, '時間區間', None)
                if 時狀 is not None and 時狀.get('時長分格') is not None:
                    break
        if 時狀 is None or 時狀.get('時長分格') is None:
            return '跨族協作問：缺少時間區間狀態'
        句們 = getattr(讀者, '句們', []) or []
        率狀 = _取率狀態(讀者)
        for idx, 句 in enumerate(句們[:-1]):
            if idx not in 率狀['已讀句']:
                通用率句(讀者, idx, 句)
        if not 率狀['容積流率們'] and (not 率狀['面積施工率']) and 原文:
            for 句 in [j.strip() for j in re.split('(?<=[.?!])\\s+', 原文) if j.strip()][:-1]:
                通用率句(讀者, -1, 句)
        簿 = 讀者.簿
        t = 讀者.t
        號 = _數號(簿)
        已收全 = set(時狀.get('收編格', set())) | set(率狀['已收格'])
        所有正格 = {c.get('格') for k, c in 簿.數格.items() if k[0] >= 0 and c.get('格')}
        if 所有正格 and (not 所有正格 <= 已收全):
            return '跨族協作問：含未收編干擾數格'
        未接 = getattr(讀者, '未接', None)
        if isinstance(未接, set):
            未接.clear()
        六十 = _常數格(簿, Fraction(60))
        時秒 = _補量(簿)
        _加倍(簿, t, 號, 時秒, 時狀['時長分格'], 六十)
        if 問型 == '問總流容積':
            if not 率狀['容積流率們']:
                return '跨族協作問：缺少容積流率'
            目標單 = 規['容積表'].get(' '.join(m.group(1).lower().split()))
            if not 目標單:
                return '跨族協作問：目標容積單位無效'
            if any((x['維度'] != 目標單[0] for x in 率狀['容積流率們'])):
                return '跨族協作問：容積維度不相容'
            正們 = [x['率基'] for x in 率狀['容積流率們'] if x['方向'] == '正']
            排們 = [x['率基'] for x in 率狀['容積流率們'] if x['方向'] == '排']
            if not 正們:
                return '跨族協作問：缺少注水流率'
            正總 = _合成率(簿, t, 正們)
            if 排們:
                排總 = _合成率(簿, t, 排們)
                淨率 = _補量(簿)
                _加總(簿, t, 正總, [淨率, 排總])
            else:
                淨率 = 正總
            總基 = _補量(簿)
            _加倍(簿, t, 號, 總基, 淨率, 時秒)
            if 目標單[1] == 1:
                簿.問 = 總基
            else:
                目係 = _常數格(簿, 目標單[1])
                答 = _補量(簿)
                _加倍(簿, t, 號, 總基, 答, 目係)
                簿.問 = 答
            return None
        if 問型 == '問總施工面積':
            if not 率狀['面積施工率']:
                return '跨族協作問：缺少面積施工率'
            目標單 = 規['面積表'].get(' '.join(m.group(1).lower().split()))
            if not 目標單 or 目標單[0] != 率狀['面積施工率']['維度']:
                return '跨族協作問：面積維度不相容'
            總基 = _補量(簿)
            _加倍(簿, t, 號, 總基, 率狀['面積施工率']['率基'], 時秒)
            if 目標單[1] == 1:
                簿.問 = 總基
            else:
                目係 = _常數格(簿, 目標單[1])
                答 = _補量(簿)
                _加倍(簿, t, 號, 總基, 答, 目係)
                簿.問 = 答
            return None
    幾狀 = getattr(讀者, '立體幾何', None)
    if 幾狀 is None and 原文:
        主線模組 = sys.modules.get('每句出事實')
        句讀者們 = 主線模組._句讀者們() if 主線模組 and hasattr(主線模組, '_句讀者們') else []
        原句列 = [j.strip() for j in re.split('(?<=[.?!])\\s+', 原文) if j.strip()]
        for 句 in 原句列[:-1]:
            for _名, 函 in 句讀者們:
                if 函 is 通用率句:
                    continue
                try:
                    函(讀者, -1, 句)
                except Exception:
                    pass
            幾狀 = getattr(讀者, '立體幾何', None)
            if 幾狀 is not None:
                break
    if 幾狀 is None:
        return '跨族協作問：缺少幾何形狀讀者狀態'
    句們 = getattr(讀者, '句們', []) or []
    率狀 = _取率狀態(讀者)
    for idx, 句 in enumerate(句們[:-1]):
        if idx not in 率狀['已讀句']:
            通用率句(讀者, idx, 句)
    if not 率狀['容積流率們'] and (not 率狀['面積施工率']) and (not 率狀['面積單價']) and 原文:
        for 句 in [j.strip() for j in re.split('(?<=[.?!])\\s+', 原文) if j.strip()][:-1]:
            通用率句(讀者, -1, 句)
    簿 = 讀者.簿
    已收全 = set(幾狀.get('收編格', set())) | set(率狀['已收格'])
    所有正格 = {c.get('格') for k, c in 簿.數格.items() if k[0] >= 0 and c.get('格')}
    if 所有正格 and (not 所有正格 <= 已收全):
        return '跨族協作問：含未收編干擾數格'
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        未接.clear()
    t = 讀者.t
    號 = _數號(簿)
    if 問型 == '問注滿時間':
        if not 率狀['容積流率們']:
            return '跨族協作問：缺少容積流率'
        目標時倍 = 規['時間表'].get(m.group(1).strip().lower())
        if 目標時倍 is None:
            return '跨族協作問：目標時間單位無效'
        體果 = _建幾何基準體積(簿, t, 號, 幾狀)
        if not 體果:
            return '跨族協作問：無法建立幾何體積'
        體維, 體基 = 體果
        if any((x['維度'] != 體維 for x in 率狀['容積流率們'])):
            return '跨族協作問：容積與幾何維度不相容'
        正們 = [x['率基'] for x in 率狀['容積流率們'] if x['方向'] == '正']
        排們 = [x['率基'] for x in 率狀['容積流率們'] if x['方向'] == '排']
        if not 正們:
            return '跨族協作問：缺少注水流率'
        正總 = _合成率(簿, t, 正們)
        if 排們:
            排總 = _合成率(簿, t, 排們)
            淨率 = _補量(簿)
            _加總(簿, t, 正總, [淨率, 排總])
        else:
            淨率 = 正總
        時基 = _補量(簿)
        _加倍(簿, t, 號, 體基, 淨率, 時基)
        if 目標時倍 == 1:
            簿.問 = 時基
        else:
            倍格 = _常數格(簿, 目標時倍)
            答 = _補量(簿)
            _加倍(簿, t, 號, 時基, 答, 倍格)
            簿.問 = 答
        return None
    if 問型 == '問施工時間':
        if not 率狀['面積施工率']:
            return '跨族協作問：缺少面積施工率'
        目標時倍 = 規['時間表'].get(m.group(1).strip().lower())
        if 目標時倍 is None:
            return '跨族協作問：目標時間單位無效'
        面果 = _建幾何基準面積(簿, t, 號, 幾狀)
        if not 面果:
            return '跨族協作問：無法建立幾何面積'
        面維, 面基 = 面果
        if 率狀['面積施工率']['維度'] != 面維:
            return '跨族協作問：面積與幾何維度不相容'
        時基 = _補量(簿)
        _加倍(簿, t, 號, 面基, 率狀['面積施工率']['率基'], 時基)
        if 目標時倍 == 1:
            簿.問 = 時基
        else:
            倍格 = _常數格(簿, 目標時倍)
            答 = _補量(簿)
            _加倍(簿, t, 號, 時基, 答, 倍格)
            簿.問 = 答
        return None
    if 問型 == '問施工總價':
        if not 率狀['面積單價']:
            return '跨族協作問：缺少面積單價'
        面果 = _建幾何基準面積(簿, t, 號, 幾狀)
        if not 面果:
            return '跨族協作問：無法建立幾何面積'
        面維, 面基 = 面果
        if 率狀['面積單價']['維度'] != 面維:
            return '跨族協作問：面積單價與幾何維度不相容'
        總價 = _補量(簿)
        _加倍(簿, t, 號, 總價, 面基, 率狀['面積單價']['價基'])
        簿.問 = 總價
        return None
    return '跨族協作問：未支援問型'
