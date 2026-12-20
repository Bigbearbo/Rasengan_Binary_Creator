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
    p = _找檔案('多物序列合計與無關分類_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '單位表': {}, '數詞表': {}, '互補對': {}, '連物句': [], '分組句': [], '問殼們': []}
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
            elif 組 == '單位表':
                規['單位表'] = {k.lower(): tuple(v) for k, v in (項.get('對照') or {}).items()}
            elif 組 == '數詞表':
                規['數詞表'] = {k.lower(): int(v) for k, v in (項.get('對照') or {}).items()}
            elif 組 == '互補對':
                規['互補對'] = {k.lower(): v.lower() for k, v in (項.get('對照') or {}).items()}
            elif 組 == '連物句':
                規['連物句'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '分組句':
                規['分組句'].append((項['型'], re.compile(項['正則'])))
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

def _換算格(簿: Any, t: int, 格: str, 源資: tuple, 標資: tuple, 物號: str) -> Optional[str]:
    源系, 源名, 源率 = 源資
    標系, 標名, 標率 = 標資
    if 源系 != 標系:
        return None
    if 源名 == 標名:
        return 格
    if 源率 > 標率 and 源率 % 標率 == 0:
        倍格 = _新常數(簿, Fraction(源率 // 標率))
        積格 = _新未知(簿)
        編 = f'U.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編, t, 積格, 格, 物號, '倍', 倍格))
        return 積格
    if 標率 > 源率 and 標率 % 源率 == 0:
        倍格 = _新常數(簿, Fraction(標率 // 源率))
        商格 = _新未知(簿)
        編 = f'U.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編, t, 格, 商格, 物號, '倍', 倍格))
        return 商格
    return None

def _解連物(讀者: Any, 句們: List[str], 命中型: str, m_hit: re.Match, 規: Dict[str, Any]) -> Optional[str]:
    if 命中型 == '問連物長':
        指定數詞 = m_hit.group(1)
        問體 = _幹(m_hit.group(2), 規)
        標位詞 = ''
    else:
        標位詞 = m_hit.group(1).lower()
        指定數詞 = m_hit.group(2)
        問體 = _幹(m_hit.group(3), 規)
    項們: List[tuple] = []
    體名 = ''
    內容名 = ''
    for s in 句們[:-1]:
        sc = (s or '').strip()
        if not sc:
            continue
        if 規['模糊式'] and 規['模糊式'].search(sc):
            return '多物分類問：含模糊量詞'
        對上 = False
        for 型, 式 in 規['連物句']:
            m = 式.match(sc)
            if not m:
                continue
            對上 = True
            體 = _幹(m.group(1), 規)
            數詞 = m.group(2)
            位詞 = m.group(3).lower()
            物 = _幹(m.group(4), 規) if 型 == '容器量句' and m.group(4) else ''
            if 體名 and 體 != 體名:
                return '多物分類問：物體類別不符'
            if 內容名 and 物 and (物 != 內容名):
                return '多物分類問：容器內容物不符'
            體名 = 體
            if 物:
                內容名 = 物
            項們.append((數詞, 位詞))
            break
        if not 對上:
            return '多物分類問：含非支援連物句型'
    if len(項們) < 2 or 體名 != 問體:
        return '多物分類問：連物項數不足或物名不符'
    if 指定數詞:
        期待數 = 規['數詞表'].get(指定數詞.lower())
        if 期待數 is not None and 期待數 != len(項們):
            return '多物分類問：問句指定數與前文項數不符'
    if not 標位詞:
        標位詞 = 項們[0][1]
    標資 = 規['單位表'].get(標位詞)
    if 標資 is None:
        return '多物分類問：未知目標單位'
    簿 = 讀者.簿
    簿.事實.clear()
    t = 1
    物號 = 簿.物號(標位詞)
    格列: List[str] = []
    for 數詞, 位詞 in 項們:
        源資 = 規['單位表'].get(位詞)
        if 源資 is None:
            return '多物分類問：未知項目單位'
        常格 = _新常數(簿, Fraction(數詞))
        轉格 = _換算格(簿, t, 常格, 源資, 標資, 物號)
        if not 轉格:
            return '多物分類問：單位不相容'
        格列.append(轉格)
    和格 = _新未知(簿)
    編 = f'A.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, t, 和格, 格列))
    簿.問 = 和格
    if hasattr(讀者, '未接'):
        讀者.未接 = set()
    return None

def _解互補分組(讀者: Any, 句們: List[str], m_hit: re.Match, 規: Dict[str, Any]) -> Optional[str]:
    問類 = _幹(m_hit.group(1), 規)
    期待對 = 規['互補對'].get(問類)
    if not 期待對:
        return '多物分類問：問句類別非已知二元互補類'
    總數詞 = ''
    總名 = ''
    已知子詞 = ''
    有干擾 = False
    for s in 句們[:-1]:
        sc = (s or '').strip()
        if not sc:
            continue
        if 規['模糊式'] and 規['模糊式'].search(sc):
            return '多物分類問：含模糊量詞'
        對上 = False
        for 型, 式 in 規['分組句']:
            m = 式.match(sc)
            if not m:
                continue
            if 型 == '總量句':
                if 總數詞:
                    return '多物分類問：重複總量句'
                總數詞 = m.group(2)
                總名 = _幹(m.group(3), 規)
                對上 = True
            elif 型 == '子類句':
                子類 = _幹(m.group(2), 規)
                if 子類 != 期待對:
                    return '多物分類問：子類與問類非互補對'
                if 已知子詞:
                    return '多物分類問：重複互補子類'
                已知子詞 = m.group(1)
                對上 = True
            elif 型 == '無關屬性句':
                干擾名 = _幹(m.group(2), 規) if m.group(2) else ''
                if 總名 and 干擾名 and (干擾名 != 總名):
                    return '多物分類問：干擾句主體不符'
                有干擾 = True
                對上 = True
            break
        if not 對上:
            return '多物分類問：含非支援分組句型'
    if not 總數詞 or not 已知子詞 or (not 有干擾):
        return '多物分類問：缺總量、互補子類或無關屬性句'
    簿 = 讀者.簿
    簿.事實.clear()
    t = 1
    總格 = _新常數(簿, Fraction(總數詞))
    子格 = _新常數(簿, Fraction(已知子詞))
    求格 = _新未知(簿)
    編 = f'P.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, t, 總格, [子格, 求格]))
    簿.問 = 求格
    if hasattr(讀者, '未接'):
        讀者.未接 = set()
    return None

def 多物分類句(讀者: Any, i: int, 句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 3:
        return '多物分類句：句數不足'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '多物分類句：問句不屬本模組'
    sc = (句 or '').strip()
    if not sc or (規['模糊式'] and 規['模糊式'].search(sc)):
        return '多物分類句：跳過'
    命中 = False
    for _, 式 in 規['連物句']:
        if 式.match(sc):
            命中 = True
            break
    if not 命中:
        for 型, 式 in 規['分組句']:
            if 型 == '無關屬性句' and 式.match(sc):
                命中 = True
                break
    if not 命中:
        return '多物分類句：不符'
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
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '多物'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)
    return None

def 多物分類問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 3:
        return '多物分類問：句數不足'
    問 = (問句 or '').strip()
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if not m:
            continue
        if 型 in ('問連物長', '問連物單'):
            return _解連物(讀者, 句們, 型, m, 規)
        if 型 == '問互補類':
            return _解互補分組(讀者, 句們, m, 規)
    return '多物分類問：問句不符'
