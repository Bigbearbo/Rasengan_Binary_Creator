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
    p = _找檔案('倍詞與配對量詞_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '倍詞表': {}, '加方向': set(), '句型們': [], '問殼們': []}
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
            elif 組 == '加方向詞':
                規['加方向'] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '倍詞表':
                規['倍詞表'] = {k.lower(): Fraction(v) for k, v in (項.get('表') or {}).items()}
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

def _規主(主文: str) -> str:
    return ' '.join((主文 or '').strip().lower().split())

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

def _補登漏數(讀者: Any) -> None:
    簿 = 讀者.簿
    句們 = getattr(讀者, '句們', []) or []
    for i, s in enumerate(句們[:-1]):
        for nm in re.finditer('\\b(\\d+(?:\\.\\d+)?)\\b', s or ''):
            位 = nm.start(1)
            已近 = any((si == i and abs(sp - 位) <= 1 for si, sp in 簿.數格))
            if 已近:
                continue
            名 = 簿.新量名('q')
            值 = Fraction(nm.group(1))
            簿.量名[名] = 值
            while (i, 位) in 簿.數格:
                位 += 1
            簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '倍詞補登'}

def _題含本模組線索(句們: List[str], 規: Dict[str, Any]) -> bool:
    for s in 句們[:-1]:
        s_clean = (s or '').strip()
        for 型, 式 in 規['句型們']:
            if 型 in ('成對含單', '成對兩日', '成對單', '他倍', '自倍'):
                if 式.match(s_clean):
                    return True
    return False

def 倍詞配對句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if not 句們:
        return '倍詞配對句：無問句'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '倍詞配對句：問句不屬本模組'
    if not _題含本模組線索(句們, 規):
        return '倍詞配對句：題身無倍詞或配對線索'
    s_clean = (s or '').strip()
    if 規['模糊式'] and 規['模糊式'].search(s_clean):
        return '倍詞配對句：含模糊量詞'
    for 型, 式 in 規['句型們']:
        if 式.match(s_clean):
            簿 = 讀者.簿
            for nm in re.finditer('\\b(\\d+(?:\\.\\d+)?)\\b', s_clean):
                位 = nm.start(1)
                已近 = any((si == i and abs(sp - 位) <= 1 for si, sp in 簿.數格))
                if 已近:
                    continue
                名 = 簿.新量名('q')
                值 = Fraction(nm.group(1))
                簿.量名[名] = 值
                while (i, 位) in 簿.數格:
                    位 += 1
                簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': 型}
            return None
    return '倍詞配對句：未對上句型'

def 倍詞配對問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    問 = (問句 or '').strip()
    if not 問:
        return '倍詞配對問：空問句'
    句們 = getattr(讀者, '句們', []) or []
    if not _題含本模組線索(句們, 規):
        return '倍詞配對問：題身無倍詞或配對線索'
    命中型 = None
    m_hit = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            命中型 = 型
            m_hit = m
            break
    if not 命中型 or m_hit is None:
        return '倍詞配對問：非支援問殼'
    簿 = 讀者.簿
    t = getattr(讀者, 't', 0)
    物號 = 簿.物號('量')
    簿.物註[物號] = '可分'
    主量: Dict[str, str] = {}
    主序: List[str] = []
    主物: Optional[str] = None
    對數格列: List[str] = []
    單隻格列: List[str] = []
    每對價格: Optional[str] = None
    成對物: Optional[str] = None
    for s in 句們[:-1]:
        s_clean = (s or '').strip()
        if not s_clean:
            continue
        if 規['模糊式'] and 規['模糊式'].search(s_clean):
            return '倍詞配對問：含模糊量詞'
        命中 = False
        for 型, 式 in 規['句型們']:
            m = 式.match(s_clean)
            if not m:
                continue
            命中 = True
            if 型 == '成對含單':
                主 = _規主(m.group(1))
                物一 = _幹(m.group(3), 規)
                物二 = _幹(m.group(5), 規)
                if 物一 != 物二:
                    return '倍詞配對問：成對與單隻物名不符'
                成對物 = 物一
                對數格列.append(_新常數(簿, Fraction(m.group(2))))
                單隻格列.append(_新常數(簿, Fraction(m.group(4))))
                if 主 not in 主序:
                    主序.append(主)
            elif 型 == '成對兩日':
                主 = _規主(m.group(1))
                物一 = _幹(m.group(3), 規)
                物二 = _幹(m.group(5), 規)
                if 物一 != 物二:
                    return '倍詞配對問：兩日成對物名不符'
                成對物 = 物一
                對數格列.append(_新常數(簿, Fraction(m.group(2))))
                對數格列.append(_新常數(簿, Fraction(m.group(4))))
                if 主 not in 主序:
                    主序.append(主)
            elif 型 == '成對單':
                主 = _規主(m.group(1))
                成對物 = _幹(m.group(3), 規)
                對數格列.append(_新常數(簿, Fraction(m.group(2))))
                if 主 not in 主序:
                    主序.append(主)
            elif 型 == '每對單價':
                每對價格 = _新常數(簿, Fraction(m.group(1)))
            elif 型 == '初量':
                主 = _規主(m.group(1))
                主物 = _幹(m.group(3), 規)
                主量[主] = _新常數(簿, Fraction(m.group(2)))
                if 主 not in 主序:
                    主序.append(主)
            elif 型 == '差量':
                主二 = _規主(m.group(1))
                差格 = _新常數(簿, Fraction(m.group(2)))
                方向 = m.group(4).lower()
                主一 = _規主(m.group(5))
                if 主一 not in 主量:
                    return '倍詞配對問：差量參照主不存在'
                if 方向 in 規['加方向']:
                    新格 = _寫和(簿, t, [主量[主一], 差格])
                else:
                    新格 = _寫差(簿, t, 主量[主一], 差格, 物號)
                主量[主二] = 新格
                if 主二 not in 主序:
                    主序.append(主二)
            elif 型 == '他倍':
                主二 = _規主(m.group(1))
                倍詞 = ' '.join(m.group(2).lower().split())
                if 倍詞 not in 規['倍詞表']:
                    return '倍詞配對問：未知倍詞'
                參主 = _規主(m.group(4)) if m.group(4) else 主序[-1] if 主序 else ''
                if 參主 not in 主量:
                    return '倍詞配對問：他倍參照主不存在'
                倍格 = _新常數(簿, 規['倍詞表'][倍詞])
                主量[主二] = _寫乘(簿, t, 主量[參主], 倍格, 物號)
                if 主二 not in 主序:
                    主序.append(主二)
            elif 型 == '自倍':
                if not 主序:
                    return '倍詞配對問：自倍前無主體'
                倍詞 = ' '.join((m.group(1) or m.group(2) or '').lower().split())
                if 倍詞 not in 規['倍詞表']:
                    return '倍詞配對問：未知自倍詞'
                主一 = 主序[-1]
                倍格 = _新常數(簿, 規['倍詞表'][倍詞])
                主量[主一] = _寫乘(簿, t, 主量[主一], 倍格, 物號)
            elif 型 == '贈倍':
                倍詞 = ' '.join(m.group(2).lower().split())
                參主 = _規主(m.group(4))
                受主 = _規主(m.group(1)) if m.group(1) else 參主
                if 參主 not in 主量 or 倍詞 not in 規['倍詞表']:
                    return '倍詞配對問：贈倍參照失敗'
                倍格 = _新常數(簿, 規['倍詞表'][倍詞])
                贈格 = _寫乘(簿, t, 主量[參主], 倍格, 物號)
                主量[受主] = _寫和(簿, t, [主量[受主], 贈格])
            break
        if not 命中:
            return '倍詞配對問：含非本模組句型'
    if 對數格列:
        總對格 = _寫和(簿, t, 對數格列)
        if 命中型 == '問對數':
            問物 = _幹(m_hit.group(1), 規)
            if 成對物 and 問物 != 成對物:
                return '倍詞配對問：成對物名不符'
            簿.問 = 總對格
            if hasattr(讀者, '容器'):
                讀者.容器.clear()
            if hasattr(讀者, '未接'):
                讀者.未接 = set()
            _補登漏數(讀者)
            return None
        if 命中型 == '問總價' and 每對價格:
            簿.問 = _寫乘(簿, t, 總對格, 每對價格, 物號)
            if hasattr(讀者, '容器'):
                讀者.容器.clear()
            if hasattr(讀者, '未接'):
                讀者.未接 = set()
            _補登漏數(讀者)
            return None
        if 命中型 == '問單主':
            問物 = _幹(m_hit.group(1), 規)
            if 成對物 and 問物 != 成對物:
                return '倍詞配對問：問隻數物名不符'
            二格 = _新常數(簿, Fraction(2))
            隻格 = _寫乘(簿, t, 總對格, 二格, 物號)
            if 單隻格列:
                隻格 = _寫和(簿, t, [隻格] + 單隻格列)
            簿.問 = 隻格
            if hasattr(讀者, '容器'):
                讀者.容器.clear()
            if hasattr(讀者, '未接'):
                讀者.未接 = set()
            _補登漏數(讀者)
            return None
        return '倍詞配對問：成對問型不匹配'
    if not 主量:
        return '倍詞配對問：無有效主量'
    if 命中型 == '問合計':
        if len(主序) < 2:
            return '倍詞配對問：問合計不足兩主'
        簿.問 = _寫和(簿, t, [主量[k] for k in 主序])
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        _補登漏數(讀者)
        return None
    if 命中型 == '問單主':
        問物 = _幹(m_hit.group(1), 規)
        if 主物 and 問物 != 主物:
            return '倍詞配對問：問物與題物不符'
        問主 = _規主(m_hit.group(2))
        目標格 = 主量.get(問主)
        if 目標格 is None:
            for k in reversed(主序):
                if k.split()[-1] == 問主.split()[-1]:
                    目標格 = 主量[k]
                    break
        if 目標格 is None and len(主序) == 1:
            目標格 = 主量[主序[0]]
        if 目標格 is None:
            return '倍詞配對問：找不到問主'
        簿.問 = 目標格
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        _補登漏數(讀者)
        return None
    return '倍詞配對問：未處理問型'
