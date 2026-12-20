# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional
_快取規則: Optional[Dict[str, Any]] = None

def _找檔案(檔名: str) -> Optional[Path]:
    起點 = Path(__file__).resolve().parent
    for 目錄 in (起點, 起點.parent, Path.cwd()):
        p = 目錄 / 檔名
        if p.is_file():
            return p
    return None

def _載入規則() -> Dict[str, Any]:
    global _快取規則
    if _快取規則 is not None:
        return _快取規則
    p = _找檔案('付款找零與每容增減_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '代詞表': set(), '付句型': [], '鈔句型': [], '容句型': [], '問殼們': []}
    if p is not None:
        for 行 in p.read_text(encoding='utf-8').splitlines():
            行 = 行.strip()
            if not 行:
                continue
            項 = json.loads(行)
            組 = 項.get('組別')
            if 組 == '模糊量詞':
                規['模糊式'] = re.compile(項['正則'])
            elif 組 == '尾規':
                規['尾規'] = 項.get('規則') or []
            elif 組 == '不規則複數':
                規['不規則'] = {k.lower(): v.lower() for k, v in (項.get('對照') or {}).items()}
            elif 組 == '代詞表':
                規['代詞表'] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '付句型':
                規['付句型'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '鈔句型':
                規['鈔句型'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '容句型':
                規['容句型'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '問殼':
                規['問殼們'].append((項['型'], re.compile(項['正則'])))
    _快取規則 = 規
    return 規

def _幹(w: str, 規: Dict[str, Any]) -> str:
    w = ' '.join((w or '').strip().lower().split())
    if w in 規['不規則']:
        return 規['不規則'][w]
    for 尾, 切, 補 in 規['尾規']:
        if len(w) > 切 + 1 and w.endswith(尾):
            if 尾 == 's' and len(w) >= 2 and (w[-2] == 's'):
                continue
            return w[:-切] + 補
    return w

def _新未知(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _新常數(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _寫加(簿: Any, t: int, 格列: List[str]) -> str:
    if len(格列) == 1:
        return 格列[0]
    和格 = _新未知(簿)
    編 = f'A.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, t, 和格, 格列))
    return 和格

def _寫減(簿: Any, t: int, 總格: str, 減格: str) -> str:
    餘格 = _新未知(簿)
    編 = f'S.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, t, 總格, [減格, 餘格]))
    return 餘格

def _寫乘(簿: Any, t: int, 甲格: str, 乙格: str, 物號: str) -> str:
    積格 = _新未知(簿)
    編 = f'M.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 積格, 甲格, 物號, '倍', 乙格))
    return 積格

def 付零每容句(讀者: Any, i: int, 句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '付零每容句：句數不足'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '付零每容句：問句不屬本模組'
    sc = (句 or '').strip()
    if not sc or (規['模糊式'] and 規['模糊式'].search(sc)):
        return '付零每容句：跳過'
    全式 = 規['付句型'] + 規['鈔句型'] + 規['容句型']
    if not any((式.match(sc) for _, 式 in 全式)):
        return '付零每容句：不符'
    簿 = 讀者.簿
    for nm in re.finditer('\\b(\\d+(?:\\.\\d+)?)\\b', sc):
        位 = nm.start(1)
        if any((si == i and abs(sp - 位) <= 1 for si, sp in 簿.數格)):
            continue
        名 = 簿.新量名('q')
        值 = Fraction(nm.group(1))
        簿.量名[名] = 值
        while (i, 位) in 簿.數格:
            位 += 1
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '付容'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)
    return None

def _挑數(*組) -> Optional[str]:
    for x in 組:
        if x is not None and str(x).strip():
            return str(x).strip()
    return None

def _解付款找零(讀者: Any, 身們: List[str], 問型: str, 問人: str, 規: Dict[str, Any]) -> Optional[str]:
    價們: List[tuple] = []
    找零: Optional[tuple] = None
    實付: Optional[tuple] = None
    全部對上 = True
    for s in 身們:
        對上 = False
        for 型, 式 in 規['付句型']:
            m = 式.match(s)
            if not m:
                continue
            對上 = True
            if 型 == '單品價':
                價們.append((Fraction(m.group(2)), _幹(m.group(3), 規)))
            elif 型 == '雙品價':
                價們.append((Fraction(m.group(2)), _幹(m.group(3), 規)))
                價們.append((Fraction(m.group(5)), _幹(m.group(6), 規)))
            elif 型 in ('買雙找', '得找零'):
                找零 = (m.group(1).lower(), Fraction(m.group(2)), _幹(m.group(3), 規))
            elif 型 == '付現鈔':
                實付 = (m.group(1).lower(), Fraction(m.group(2)), _幹(m.group(3), 規))
            elif 型 == '無關持':
                pass
            break
        if not 對上:
            全部對上 = False
            break
    if 全部對上 and 價們 and (找零 is not None or 實付 is not None):
        位集 = {u for _, u in 價們}
        主 = 找零[0] if 找零 else 實付[0]
        主位 = 找零[2] if 找零 else 實付[2]
        if len(位集) != 1 or next(iter(位集)) != 主位:
            return '付零每容問：幣別單位不符'
        if 問人 and 問人 not in 規['代詞表'] and (問人 != 主):
            return '付零每容問：付款人與問句人不符'
        簿 = 讀者.簿
        簿.事實.clear()
        t = 1
        價格 = _寫加(簿, t, [_新常數(簿, v) for v, _ in 價們])
        if 問型 == '問付款' and 找零 is not None:
            簿.問 = _寫加(簿, t, [價格, _新常數(簿, 找零[1])])
        elif 問型 == '問找餘' and 實付 is not None:
            簿.問 = _寫減(簿, t, _新常數(簿, 實付[1]), 價格)
        elif 問型 == '問找餘' and 找零 is not None:
            簿.問 = _寫加(簿, t, [_新常數(簿, 找零[1]), _新常數(簿, Fraction(0))])
        else:
            return '付零每容問：付款問型不符'
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        return None
    鈔主 = ''
    鈔額: Optional[Fraction] = None
    買項們: List[tuple] = []
    for s in 身們:
        對上 = False
        for 型, 式 in 規['鈔句型']:
            m = 式.match(s)
            if not m:
                continue
            對上 = True
            if 型 == '帶鈔併買':
                鈔主 = m.group(1).lower()
                鈔額 = Fraction(_挑數(m.group(2), m.group(3)))
                買項們.append((1, Fraction(_挑數(m.group(4), m.group(5)))))
            elif 型 == '帶鈔起':
                鈔主 = m.group(1).lower()
                鈔額 = Fraction(_挑數(m.group(2), m.group(3)))
            elif 型 == '買單品':
                買項們.append((1, Fraction(_挑數(m.group(1), m.group(2), m.group(3), m.group(4)))))
            elif 型 == '買雙品':
                買項們.append((1, Fraction(_挑數(m.group(1), m.group(2), m.group(3), m.group(4)))))
                買項們.append((1, Fraction(_挑數(m.group(5), m.group(6), m.group(7), m.group(8)))))
            elif 型 == '買多件':
                買項們.append((int(m.group(1)), Fraction(_挑數(m.group(2), m.group(3)))))
            break
        if not 對上:
            return '付零每容問：鈔票題含非支援句型'
    if 鈔額 is None or not 買項們:
        return '付零每容問：缺鈔票面額或購買項'
    if 問人 and 問人 not in 規['代詞表'] and 鈔主 and (問人 != 鈔主):
        return '付零每容問：鈔票人與問句人不符'
    簿 = 讀者.簿
    簿.事實.clear()
    t = 1
    物號 = 簿.物號('ml')
    花列: List[str] = []
    for 件, 單 in 買項們:
        if 件 == 1:
            花列.append(_新常數(簿, 單))
        else:
            花列.append(_寫乘(簿, t, _新常數(簿, Fraction(件)), _新常數(簿, 單), 物號))
    總花 = _寫加(簿, t, 花列)
    if 問型 == '問花費':
        _寫減(簿, t, _新常數(簿, 鈔額), 總花)
        簿.問 = _寫加(簿, t, [總花, _新常數(簿, Fraction(0))])
    elif 問型 == '問找餘':
        簿.問 = _寫減(簿, t, _新常數(簿, 鈔額), 總花)
    else:
        return '付零每容問：鈔票問型不符'
    if hasattr(讀者, '未接'):
        讀者.未接 = set()
    return None

def _解每容(讀者: Any, 身們: List[str], 問型: str, 問物: str, 問容: str, 規: Dict[str, Any]) -> Optional[str]:
    解析們: List[tuple] = []
    容名 = ''
    物名 = ''
    有事件 = False
    for s in 身們:
        對上 = False
        for 型, 式 in 規['容句型']:
            m = 式.match(s)
            if not m:
                continue
            對上 = True
            if 型 == '有容數':
                容名 = _幹(m.group(2), 規)
            elif 型 == '每容初':
                if 容名 and _幹(m.group(1), 規) != 容名:
                    return '付零每容問：容器名不符'
                物名 = _幹(m.group(3), 規)
            elif 型 == '人有容初':
                容1 = _幹(m.group(3), 規)
                容2 = _幹(m.group(6), 規)
                if 容1 != 容2:
                    return '付零每容問：人有容初容器不符'
                容名 = 容1
                物名 = _幹(m.group(5), 規)
            else:
                有事件 = True
            解析們.append((型, m))
            break
        if not 對上:
            return '付零每容問：容器題含非支援句型'
    if not 容名 or not 物名 or (not 有事件):
        return '付零每容問：缺容器初始或事件'
    if 問型 == '問每容現' and (問物 != 物名 or 問容 != 容名):
        return '付零每容問：問每容物或容器不符'
    if 問型 in ('問容總', '問容餘') and 問物 not in (物名, 容名):
        return '付零每容問：問容總對象不符'
    簿 = 讀者.簿
    簿.事實.clear()
    t = 1
    物號 = 簿.物號(問物 or '件')
    容格: Optional[str] = None
    每格: Optional[str] = None
    全增: List[str] = []
    全減: List[str] = []
    for 型, m in 解析們:
        if 型 == '有容數':
            容格 = _新常數(簿, Fraction(m.group(1)))
        elif 型 == '每容初':
            每格 = _新常數(簿, Fraction(m.group(2)))
        elif 型 == '人有容初':
            容格 = _新常數(簿, Fraction(m.group(2)))
            每格 = _新常數(簿, Fraction(m.group(4)))
        elif 型 in ('每容加被', '每容加主', '每容前加'):
            if _幹(m.group(2), 規) != 物名 or _幹(m.group(3), 規) != 容名 or 每格 is None:
                return '付零每容問：每容加物容不符'
            每格 = _寫加(簿, t, [每格, _新常數(簿, Fraction(m.group(1)))])
        elif 型 == '每容得':
            if _幹(m.group(1), 規) != 容名 or _幹(m.group(3), 規) != 物名 or 每格 is None:
                return '付零每容問：每容得物容不符'
            每格 = _寫加(簿, t, [每格, _新常數(簿, Fraction(m.group(2)))])
        elif 型 in ('每容減被', '每容減主'):
            if _幹(m.group(2), 規) != 物名 or _幹(m.group(3), 規) != 容名 or 每格 is None:
                return '付零每容問：每容減物容不符'
            每格 = _寫減(簿, t, 每格, _新常數(簿, Fraction(m.group(1))))
        elif 型 == '全體加':
            if _幹(m.group(2), 規) != 物名:
                return '付零每容問：全體加物名不符'
            全增.append(_新常數(簿, Fraction(m.group(1))))
        elif 型 == '全體減':
            if _幹(m.group(2), 規) != 物名:
                return '付零每容問：全體減物名不符'
            全減.append(_新常數(簿, Fraction(m.group(1))))
        elif 型 == '容數增':
            if _幹(m.group(2), 規) != 容名 or 容格 is None:
                return '付零每容問：容數增容器不符'
            容格 = _寫加(簿, t, [容格, _新常數(簿, Fraction(m.group(1)))])
        elif 型 == '容數減':
            if _幹(m.group(2), 規) != 容名 or 容格 is None:
                return '付零每容問：容數減容器不符'
            容格 = _寫減(簿, t, 容格, _新常數(簿, Fraction(m.group(1))))
    if 容格 is None or 每格 is None:
        return '付零每容問：缺容格或每格'
    if 問型 == '問每容現':
        簿.問 = 每格
    elif 問物 == 容名:
        if 問型 == '問容餘':
            return '付零每容問：物品流失不可推剩餘容器數'
        簿.問 = _寫加(簿, t, [容格, _新常數(簿, Fraction(0))])
    else:
        if 問型 == '問容餘' and 全增 and (not 全減) and (not any((x[0] in ('每容減被', '每容減主', '容數減') for x in 解析們))):
            return '付零每容問：僅全體增加不應問剩餘'
        現 = _寫乘(簿, t, 容格, 每格, 物號)
        if 全增:
            現 = _寫加(簿, t, [現] + 全增)
        if 全減:
            現 = _寫減(簿, t, 現, _寫加(簿, t, 全減))
        簿.問 = 現
    if hasattr(讀者, '未接'):
        讀者.未接 = set()
    return None

def 付零每容問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '付零每容問：句數不足'
    問 = (問句 or '').strip()
    身們 = [(s or '').strip() for s in 句們[:-1] if (s or '').strip()]
    if any((規['模糊式'] and 規['模糊式'].search(s) for s in 身們)):
        return '付零每容問：含模糊量詞'
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if not m:
            continue
        if 型 in ('問付款', '問找餘', '問花費'):
            問人 = ''
            for g in m.groups():
                if g:
                    問人 = g.strip().lower()
                    break
            return _解付款找零(讀者, 身們, 型, 問人, 規)
        if 型 == '問每容現':
            return _解每容(讀者, 身們, 型, _幹(m.group(1), 規), _幹(m.group(2), 規), 規)
        if 型 in ('問容總', '問容餘'):
            return _解每容(讀者, 身們, 型, _幹(m.group(1), 規), '', 規)
    return '付零每容問：問句不符'
