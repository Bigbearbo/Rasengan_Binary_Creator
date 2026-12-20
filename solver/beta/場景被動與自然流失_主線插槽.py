# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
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
    p = _找檔案('場景被動與自然流失_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '分數詞': {}, '句型們': [], '問殼們': [], '併句切': None, '代詞': set(), '多主拒': None}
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
            elif 組 == '分數詞':
                規['分數詞'] = {k.lower(): int(v) for k, v in (項.get('對照') or {}).items()}
            elif 組 == '句型':
                規['句型們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '問殼':
                規['問殼們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '併句切':
                規['併句切'] = re.compile(項['正則'])
            elif 組 == '代詞':
                規['代詞'] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '多主拒':
                規['多主拒'] = re.compile(項['正則'])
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

def _寫除(簿: Any, t: int, 總格: str, 分母: int, 物號: str) -> str:
    份格 = _新未知(簿)
    倍格 = _新常數(簿, Fraction(分母))
    編 = f'D.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 總格, 份格, 物號, '倍', 倍格))
    return 份格

def _拆子句(sc: str, 規: Dict[str, Any]) -> List[str]:
    sc = (sc or '').strip().rstrip('.')
    for 型, 式 in 規['句型們']:
        if 型 in ('初連失', '場景初', '持有初'):
            if 式.match(sc):
                return [sc]
    if 規['併句切']:
        段 = [x.strip() for x in 規['併句切'].split(sc) if x.strip()]
        if len(段) >= 2:
            return 段
    return [sc]

def _比對單子句(c: str, 規: Dict[str, Any]) -> Optional[Tuple[str, re.Match]]:
    for 型, 式 in 規['句型們']:
        m = 式.match(c)
        if m:
            return (型, m)
    return None

def _題含本模組線索(句們: List[str], 規: Dict[str, Any]) -> bool:
    for s in 句們[:-1]:
        sc = (s or '').strip()
        if 規['多主拒'] and 規['多主拒'].match(sc):
            return False
    線索型 = {'初連失', '分數被動失', '被動失', '自然失', '自然增', '主動摘增', '主動售失'}
    for s in 句們[:-1]:
        for c in _拆子句(s, 規):
            hit = _比對單子句(c, 規)
            if hit and hit[0] in 線索型:
                return True
    return False

def 場景被動句(讀者: Any, i: int, s: str) -> Optional[str]:
    _s0 = (getattr(讀者, '句們', None) or [''])[0].strip().lower()
    if _s0.startswith('each '):
        return '場景被動：缺容器數'
    '僅在問句與題身均符合場景被動或自然增減時承接各句。'
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if not 句們:
        return '場景被動句：無問句'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '場景被動句：問句不屬本模組'
    if not _題含本模組線索(句們, 規):
        return '場景被動句：題身無本模組線索'
    sc = (s or '').strip()
    if 規['模糊式'] and 規['模糊式'].search(sc):
        return '場景被動句：含模糊量詞'
    子句們 = _拆子句(sc, 規)
    for c in 子句們:
        if not _比對單子句(c, 規):
            return '場景被動句：未對上句型'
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
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '場'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)
    return None

def 場景被動問(讀者: Any, 問句: str) -> Optional[str]:
    _s0 = (getattr(讀者, '句們', None) or [''])[0].strip().lower()
    if _s0.startswith('each '):
        return '場景被動：缺容器數'
    '依場景初始量與被動/自然增減事件建構因果模擬事實。'
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '場景被動問：句數不足'
    問 = (問句 or '').strip()
    命中型: Optional[str] = None
    m_hit = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            命中型 = 型
            m_hit = m
            break
    if not 命中型 or not m_hit:
        return '場景被動問：問句不符'
    if not _題含本模組線索(句們, 規):
        return '場景被動問：題身無本模組線索'
    問物 = _幹(m_hit.group(1), 規)
    問主 = ' '.join(m_hit.group(2).strip().lower().split()) if 命中型 == '問持有' else ''
    簿 = 讀者.簿
    t = 1
    物號 = 簿.物號(問物 or '件')
    初始格: Optional[str] = None
    現格: Optional[str] = None
    主名 = ''
    物名 = ''
    初數 = 0
    for s in 句們[:-1]:
        sc = (s or '').strip()
        if not sc:
            continue
        if 規['模糊式'] and 規['模糊式'].search(sc):
            return '場景被動問：含模糊量詞'
        if 規['多主拒'] and 規['多主拒'].match(sc):
            return '場景被動問：多持有者無指代'
        for c in _拆子句(sc, 規):
            hit = _比對單子句(c, 規)
            if not hit:
                return '場景被動問：題身含非支援句型'
            型, m = hit
            if 型 == '初連失':
                初數 += 1
                if 初數 > 1:
                    return '場景被動問：多個初始持有者'
                主名 = ' '.join(m.group(1).strip().lower().split())
                初始格 = _新常數(簿, Fraction(m.group(2)))
                物名 = _幹(m.group(3), 規)
                失物 = _幹(m.group(5), 規) if m.group(5) else 物名
                if 失物 != 物名:
                    return '場景被動問：流失物不符'
                失格 = _新常數(簿, Fraction(m.group(4)))
                現格 = _寫差(簿, t, 初始格, 失格, 物號)
            elif 型 == '場景初':
                初數 += 1
                if 初數 > 1:
                    return '場景被動問：多個初始場景'
                初始格 = _新常數(簿, Fraction(m.group(1)))
                物名 = _幹(m.group(2), 規)
                主名 = ' '.join((m.group(3) or '').strip().lower().split())
                現格 = 初始格
            elif 型 == '持有初':
                初數 += 1
                if 初數 > 1:
                    return '場景被動問：多個初始持有者'
                主名 = ' '.join(m.group(1).strip().lower().split())
                初始格 = _新常數(簿, Fraction(m.group(2)))
                物名 = _幹(m.group(3), 規)
                現格 = 初始格
            elif 型 == '分數被動失' and 現格:
                事物 = _幹(m.group(2), 規)
                if 事物 != 物名:
                    return '場景被動問：分數事件物不符'
                分母 = 規['分數詞'].get(' '.join(m.group(1).lower().split()))
                if not 分母:
                    return '場景被動問：未知分數詞'
                失格 = _寫除(簿, t, 現格, 分母, 物號)
                現格 = _寫差(簿, t, 現格, 失格, 物號)
            elif 型 == '被動失' and 現格:
                事物 = _幹(m.group(2), 規)
                if 事物 != 物名:
                    return '場景被動問：被動事件物不符'
                失格 = _新常數(簿, Fraction(m.group(1)))
                現格 = _寫差(簿, t, 現格, 失格, 物號)
            elif 型 == '自然失' and 現格:
                事物 = _幹(m.group(2), 規) if m.group(2) else 物名
                if 事物 != 物名:
                    return '場景被動問：自然流失物不符'
                失格 = _新常數(簿, Fraction(m.group(1)))
                現格 = _寫差(簿, t, 現格, 失格, 物號)
            elif 型 == '自然增' and 現格:
                事物 = _幹(m.group(2), 規)
                if 事物 != 物名:
                    return '場景被動問：自然增加物不符'
                增格 = _新常數(簿, Fraction(m.group(1)))
                現格 = _寫和(簿, t, [現格, 增格])
            elif 型 == '主動摘增' and 現格:
                事物 = _幹(m.group(2), 規)
                if 事物 != 物名:
                    return '場景被動問：主動增加物不符'
                增格 = _新常數(簿, Fraction(m.group(1)))
                現格 = _寫和(簿, t, [現格, 增格])
            elif 型 == '主動售失' and 現格:
                事物 = _幹(m.group(3), 規)
                if 事物 != 物名:
                    return '場景被動問：主動流失物不符'
                失格 = _新常數(簿, Fraction(m.group(2)))
                現格 = _寫差(簿, t, 現格, 失格, 物號)
            else:
                return '場景被動問：事件缺初始量'
    if not 初始格 or not 現格 or 物名 != 問物:
        return '場景被動問：物名或狀態不符'
    if 命中型 == '問持有' and 問主 and 主名 and (問主 != 主名) and (問主 not in 規['代詞']):
        return '場景被動問：問句主體不符'
    簿.問 = 初始格 if 命中型 == '問初' else 現格
    if hasattr(讀者, '未接'):
        讀者.未接 = set()
    return None
