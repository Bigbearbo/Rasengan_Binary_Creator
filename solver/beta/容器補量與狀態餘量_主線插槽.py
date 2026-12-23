# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '容器補量與狀態餘量_主線插槽.jsonl'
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
    補量式 = None
    耗損式 = None
    容量式 = None
    容量表: Dict[str, int] = {}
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
            elif g == '容器補量句':
                補量式 = re.compile(d['正則'])
            elif g == '容器耗損句':
                耗損式 = re.compile(d['正則'])
            elif g == '容量句':
                容量式 = re.compile(d['正則'])
            elif g == '容量單位表':
                容量表 = {k.lower(): int(v) for k, v in d.get('對照', {}).items()}
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
    _快取規則 = {'模糊式': 模糊式, '補量式': 補量式, '耗損式': 耗損式, '容量式': 容量式, '容量表': 容量表, '問殼們': 問殼們}
    return _快取規則

def _幹(詞: str) -> str:
    w = (詞 or '').lower().strip()
    if len(w) > 3 and w.endswith('s'):
        return w[:-1]
    return w

def _補量(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _常數格(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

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

def _通報未用與清未接(讀者: Any, 簿: Any, 收編: set, 模組名: str) -> None:
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        for g in 收編:
            未接.discard(g)
        for f in list(簿.事實):
            if isinstance(f, tuple) and len(f) >= 5 and (f[0] == '率') and (f[3] in 收編 or f[4] in 收編):
                未接.discard(f[3])
                未接.discard(f[4])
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

def 容器補量句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str) or (not 規['補量式']):
        return '容器補量句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '容器補量句：含模糊量詞'
    st = s.strip()
    m = 規['補量式'].match(st)
    if not m:
        mc = 規['容量式'].match(st) if 規['容量式'] else None
        if mc:
            簿 = 讀者.簿
            數文 = mc.group(2)
            容名 = 簿.新量名('q')
            簿.量名[容名] = Fraction(數文)
            簿.數格[i, mc.start(2)] = {'格': 容名, '值': Fraction(數文), '文': 數文, '主': '', '物': _幹(mc.group(1)), '角色': '容器容量'}
            if hasattr(讀者, '未接') and isinstance(讀者.未接, set):
                讀者.未接.add(容名)
            return None
        return '容器補量句：非容器補量句型'
    簿 = 讀者.簿
    數文 = m.group(1)
    物 = _幹(m.group(2))
    補名 = 簿.新量名('q')
    簿.量名[補名] = Fraction(數文)
    簿.數格[i, m.start(1)] = {'格': 補名, '值': Fraction(數文), '文': 數文, '主': '', '物': 物, '角色': '容器補量'}
    m1 = re.search('\\b1\\b', st[m.end(2):])
    if m1:
        一格 = 簿.新量名('q')
        簿.量名[一格] = Fraction(1)
        簿.數格[i, m.end(2) + m1.start()] = {'格': 一格, '值': Fraction(1), '文': '1', '主': '', '物': '數', '角色': '未用干擾'}
        通報 = getattr(簿, '通報', None)
        if not isinstance(通報, list):
            通報 = []
            簿.通報 = 通報
        通報.append(f'【未用數格通報】容器補量句：第 {i + 1} 句數字 1（放入單一容器）僅表目標容器，已通報略過')
    物號現 = 簿.物.get(物)
    if 物號現:
        既有耗 = [f for f in getattr(簿, '事實', []) if isinstance(f, tuple) and len(f) >= 7 and (f[0] == '移轉') and (f[4] == '外') and (f[5] == 物號現)]
        if 既有耗:
            目標主 = 既有耗[-1][3]
            讀者.t += 1
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, '外', 目標主, 物號現, 補名))
    讀者.容器補量 = {'物': 物, '補格': 補名, '補值': Fraction(數文)}
    return None

def 容器補量與狀態餘量問(讀者: Any, 問句: str) -> Optional[str]:
    _原文 = getattr(讀者, '原文', '') or ' '.join(getattr(讀者, '句們', None) or [])
    if '%' in _原文:
        return '容器補量與狀態餘量問：含百分號交其他模組'
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '容器補量問：空問句'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '容器補量問：含模糊量詞'
    問型, 命中 = ('', None)
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型, 命中 = (型, m)
            break
    if not 問型 or 命中 is None:
        return '容器補量問：非支援問句'
    簿 = 讀者.簿
    if 問型 == '狀態餘量問':
        問物 = _幹(命中.group(1))
        物號 = 簿.物.get(問物)
        if not 物號:
            return '狀態餘量問：簿上無此物品'
        主們 = sorted({p for p, x in getattr(讀者, '見', set()) if p is not None and x == 問物})
        if len(主們) != 1:
            return '狀態餘量問：帳主不唯一'
        主號 = 簿.人.get(主們[0])
        if not 主號:
            return '狀態餘量問：找不到帳主代號'
        簿.問 = f'{主號}.{物號}'
        return None
    if 問型 == '容器現存問':
        未接 = getattr(讀者, '未接', None)
        if not 未接 or not 規['耗損式']:
            return '容器現存問：無懸空耗損需補接'
        問物 = _幹(命中.group(1))
        問容器 = _幹(命中.group(2))
        物號 = 簿.物.get(問物)
        主號 = 簿.人.get(問容器)
        if not 物號 or not 主號:
            return '容器現存問：簿上無對應容器或物品'
        已補 = False
        for idx, s in enumerate((getattr(讀者, '句們', None) or [])[:-1]):
            mh = 規['耗損式'].match((s or '').strip())
            if not mh or _幹(mh.group(2)) != 問物:
                continue
            耗值 = Fraction(mh.group(1))
            for k, c in 簿.數格.items():
                if k[0] == idx and c.get('格') in 未接 and (簿.量名.get(c['格']) == 耗值 or c.get('值') == 耗值):
                    讀者.t += 1
                    簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 主號, '外', 物號, c['格']))
                    未接.discard(c['格'])
                    已補 = True
                    break
        if not 已補 or 未接:
            return '容器現存問：仍有未接數格'
        簿.問 = f'{主號}.{物號}'
        return None
    if 問型 == '容器總量問':
        問物 = _幹(命中.group(1))
        補態 = getattr(讀者, '容器補量', None)
        if not 補態 and 規['補量式']:
            for _s in (getattr(讀者, '句們', None) or [])[:-1]:
                _mb = 規['補量式'].match((_s or '').strip())
                if _mb and _幹(_mb.group(2)) == 問物:
                    _bv = Fraction(_mb.group(1))
                    補態 = {'物': 問物, '補格': _借格(簿, _bv, set()), '補值': _bv}
                    break
        if not 補態:
            return '容器總量問：無容器補量事件'
        if 問物 != 補態['物']:
            return '容器總量問：問句物品與補量物品不符'
        物號 = 簿.物.get(問物)
        if not 物號:
            return '容器總量問：簿上無此物品'
        率行 = next((f for f in 簿.事實 if isinstance(f, tuple) and len(f) >= 6 and (f[0] == '率') and (f[5] == 物號)), None)
        if not 率行:
            return '容器總量問：找不到每容器件數率行'
        總格 = 率行[3]
        收編 = {總格, 率行[4], 補態['補格']}
        耗格們: List[str] = []
        if 規['耗損式']:
            for s in (getattr(讀者, '句們', None) or [])[:-1]:
                mh = 規['耗損式'].match((s or '').strip())
                if mh and _幹(mh.group(2)) == 問物:
                    耗值 = Fraction(mh.group(1))
                    if 簿.量名.get(總格) == 耗值:
                        簿.量名[總格] = None
                    耗格們.append(_常數格(簿, 耗值))
        全體號 = 簿.人號('全體')
        讀者.t += 1
        簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 全體號, 物號, 總格))
        for hg in 耗格們:
            收編.add(hg)
            讀者.t += 1
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 全體號, '外', 物號, hg))
        讀者.t += 1
        簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, '外', 全體號, 物號, 補態['補格']))
        _通報未用與清未接(讀者, 簿, 收編, '容器總量問')
        簿.問 = f'{全體號}.{物號}'
        return None
    if 問型 == '容量換算合計問':
        if getattr(讀者, '_二段回退', False):
            return '容量換算合計問：二段交容換問核對容器'
        目標係 = 規['容量表'].get(命中.group(1).lower())
        if not 目標係 or not 規['容量式']:
            return '容量換算合計問：未知容量單位'
        收編: set = set()
        數號 = 簿.物號('數')
        簿.物註[數號] = '可分'
        換後格們: List[str] = []
        for s in (getattr(讀者, '句們', None) or [])[:-1]:
            sc = (s or '').strip()
            if not sc:
                continue
            mc = 規['容量式'].match(sc)
            if not mc:
                return '容量換算合計問：含非支援句型'
            原值 = Fraction(mc.group(2))
            原係 = 規['容量表'].get(mc.group(3).lower())
            if not 原係 or 原值 <= 0:
                return '容量換算合計問：容量數值或單位無效'
            原格 = _借格(簿, 原值, 收編)
            if 原係 == 目標係:
                換後格們.append(原格)
            elif 原係 < 目標係:
                比格 = _常數格(簿, Fraction(目標係, 原係))
                換格 = _補量(簿)
                簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 原格, 換格, 數號, '倍', 比格))
                換後格們.append(換格)
            else:
                比格 = _常數格(簿, Fraction(原係, 目標係))
                換格 = _補量(簿)
                簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 換格, 原格, 數號, '倍', 比格))
                換後格們.append(換格)
        if len(換後格們) < 2:
            return '容量換算合計問：容量項不足兩筆'
        for f in list(簿.事實):
            if isinstance(f, tuple) and f[0] in ('加總', '率') and (len(f) >= 4) and (f[3] in 收編):
                if f[0] == '率' or 簿.量名.get(f[3]) is not None:
                    簿.事實.remove(f)
        _通報未用與清未接(讀者, 簿, 收編, '容量換算合計問')
        累計 = 換後格們[0]
        for g in 換後格們[1:]:
            新 = _補量(簿)
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 新, [累計, g]))
            累計 = 新
        簿.問 = 累計
        return None
    return '容器補量問：未支援問型'
