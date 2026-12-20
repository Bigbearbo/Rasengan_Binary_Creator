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
    p = _找檔案('載具上下車與容器每增減_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '上動': set(), '下動': set(), '句型們': [], '問殼們': []}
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
            elif 組 == '上動詞':
                規['上動'] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '下動詞':
                規['下動'] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '句型':
                規['句型們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '問殼':
                規['問殼們'].append((項['型'], re.compile(項['正則'])))
    _快取規則 = 規
    return 規

def _幹(w: str, 規: Dict[str, Any]) -> str:
    w = (w or '').strip().lower()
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

def _寫乘(簿: Any, t: int, 甲格: str, 乙格: str, 物號: str) -> str:
    積格 = _新未知(簿)
    編 = f'M.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 積格, 甲格, 物號, '倍', 乙格))
    return 積格

def _寫差(簿: Any, t: int, 大格: str, 小格: str, 物號: str) -> str:
    差格 = _新未知(簿)
    編 = f'S.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 大格, 小格, 物號, '差', 差格))
    return 差格

def _寫和(簿: Any, t: int, 格列: List[str]) -> str:
    if len(格列) == 1:
        return 格列[0]
    和格 = _新未知(簿)
    編 = f'A.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, t, 和格, 格列))
    return 和格

def _題含本模組線索(句們: List[str], 規: Dict[str, Any]) -> bool:
    for s in 句們[:-1]:
        sc = (s or '').strip()
        for 型, 式 in 規['句型們']:
            if 型 in ('雙向雙句', '單向事件', '每容初'):
                if 式.match(sc):
                    return True
    return False

def 載具容器句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if not 句們:
        return '載具容器句：無問句'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '載具容器句：問句不屬本模組'
    if not _題含本模組線索(句們, 規):
        return '載具容器句：題身無本模組線索'
    sc = (s or '').strip()
    if 規['模糊式'] and 規['模糊式'].search(sc):
        return '載具容器句：含模糊量詞'
    for 型, 式 in 規['句型們']:
        if 式.match(sc):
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
                簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': 型}
            return None
    return '載具容器句：未對上句型'

def 載具容器問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    問 = (問句 or '').strip()
    if not 問:
        return '載具容器問：空問句'
    句們 = getattr(讀者, '句們', []) or []
    if not _題含本模組線索(句們, 規):
        return '載具容器問：題身無本模組線索'
    命中型 = None
    m_hit = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            命中型 = 型
            m_hit = m
            break
    if not 命中型 or m_hit is None:
        return '載具容器問：非支援問殼'
    簿 = 讀者.簿
    t = getattr(讀者, 't', 0)
    物號 = 簿.物號('個數')
    簿.物註[物號] = '可分'
    容數格: Optional[str] = None
    容名: Optional[str] = None
    每容格: Optional[str] = None
    物名: Optional[str] = None
    總體增列: List[str] = []
    總體減列: List[str] = []
    有容器模 = False
    if 命中型 in ('問容器總', '問載具現'):
        全命中 = True
        for s in 句們[:-1]:
            sc = (s or '').strip()
            if not sc:
                continue
            if 規['模糊式'] and 規['模糊式'].search(sc):
                return '載具容器問：含模糊量詞'
            對上 = False
            for 型, 式 in 規['句型們']:
                if 型 not in ('容器數', '每容初', '每容增', '每容減', '總體增', '總體減'):
                    continue
                m = 式.match(sc)
                if not m:
                    continue
                對上 = True
                if 型 == '容器數':
                    容數格 = _新常數(簿, Fraction(m.group(1)))
                    容名 = _幹(m.group(2), 規)
                elif 型 == '每容初':
                    if 容名 and _幹(m.group(1), 規) != 容名:
                        全命中 = False
                        break
                    有容器模 = True
                    每容格 = _新常數(簿, Fraction(m.group(2)))
                    物名 = _幹(m.group(3), 規)
                elif 型 == '每容增' and 每容格:
                    if _幹(m.group(2), 規) != 物名 or _幹(m.group(3), 規) != 容名:
                        return '載具容器問：每容增物名或容器不符'
                    每容格 = _寫和(簿, t, [每容格, _新常數(簿, Fraction(m.group(1)))])
                elif 型 == '每容減' and 每容格:
                    if _幹(m.group(2), 規) != 物名 or _幹(m.group(3), 規) != 容名:
                        return '載具容器問：每容減物名或容器不符'
                    每容格 = _寫差(簿, t, 每容格, _新常數(簿, Fraction(m.group(1))), 物號)
                elif 型 == '總體增':
                    if 物名 and _幹(m.group(2), 規) != 物名:
                        return '載具容器問：總體增物名不符'
                    總體增列.append(_新常數(簿, Fraction(m.group(1))))
                elif 型 == '總體減':
                    if 物名 and _幹(m.group(2), 規) != 物名:
                        return '載具容器問：總體減物名不符'
                    總體減列.append(_新常數(簿, Fraction(m.group(1))))
                break
            if not 對上:
                全命中 = False
                break
        if 全命中 and 有容器模 and 容數格 and 每容格 and 物名:
            問物 = _幹(m_hit.group(1), 規)
            if 問物 != 物名:
                return '載具容器問：問物與容器內容不符'
            if 命中型 == '問載具現':
                問容 = _幹(m_hit.group(2), 規)
                if 問容 != 容名:
                    return '載具容器問：問容器名不符'
            elif m_hit.group(2) and _幹(m_hit.group(2), 規) != 容名:
                return '載具容器問：問容器名不符'
            總格 = _寫乘(簿, t, 容數格, 每容格, 物號)
            if 總體增列:
                總格 = _寫和(簿, t, [總格] + 總體增列)
            if 總體減列:
                總格 = _寫差(簿, t, 總格, _寫和(簿, t, 總體減列), 物號)
            簿.問 = 總格
            if hasattr(讀者, '未接'):
                讀者.未接 = set()
            return None
    if 命中型 == '問載具現':
        問人 = _幹(m_hit.group(1), 規)
        問車 = ' '.join(m_hit.group(2).strip().lower().split())
        車名: Optional[str] = None
        人名: Optional[str] = None
        現格: Optional[str] = None
        for s in 句們[:-1]:
            sc = (s or '').strip()
            if not sc:
                continue
            if 規['模糊式'] and 規['模糊式'].search(sc):
                return '載具容器問：含模糊量詞'
            對上 = False
            for 型, 式 in 規['句型們']:
                if 型 not in ('載具初', '雙向雙句', '單向事件'):
                    continue
                m = 式.match(sc)
                if not m:
                    continue
                對上 = True
                if 型 == '載具初':
                    車名 = ' '.join(m.group(1).strip().lower().split())
                    現格 = _新常數(簿, Fraction(m.group(2)))
                    人名 = _幹(m.group(3), 規)
                elif 型 == '雙向雙句' and 現格:
                    for 數組, 物組, 動組 in ((1, 2, 3), (4, 5, 6)):
                        if m.group(物組) and _幹(m.group(物組), 規) != 人名:
                            return '載具容器問：上下車人稱不符'
                        動 = ' '.join(m.group(動組).lower().split())
                        量格 = _新常數(簿, Fraction(m.group(數組)))
                        if 動 in 規['上動']:
                            現格 = _寫和(簿, t, [現格, 量格])
                        elif 動 in 規['下動']:
                            現格 = _寫差(簿, t, 現格, 量格, 物號)
                elif 型 == '單向事件' and 現格:
                    if _幹(m.group(2), 規) != 人名:
                        return '載具容器問：上下車人稱不符'
                    動 = ' '.join(m.group(3).lower().split())
                    量格 = _新常數(簿, Fraction(m.group(1)))
                    if 動 in 規['上動']:
                        現格 = _寫和(簿, t, [現格, 量格])
                    elif 動 in 規['下動']:
                        現格 = _寫差(簿, t, 現格, 量格, 物號)
                break
            if not 對上:
                return '載具容器問：載具題含非支援句型'
        if not 現格 or 車名 != 問車 or 人名 != 問人:
            return '載具容器問：載具或人稱不符'
        簿.問 = 現格
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        return None
    return '載具容器問：未命中有效模型'
