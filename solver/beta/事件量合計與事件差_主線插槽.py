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
    p = _找檔案('事件量合計與事件差_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '動詞表': {}, '出動詞': set(), '入動詞': set(), '併句切': None, '句型們': [], '問殼們': []}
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
            elif 組 == '動詞表':
                規['動詞表'] = {k.lower(): v.lower() for k, v in (項.get('對照') or {}).items()}
            elif 組 == '出動詞':
                規['出動詞'] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '入動詞':
                規['入動詞'] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '併句切':
                規['併句切'] = re.compile(項['正則'])
            elif 組 == '句型':
                規['句型們'].append((項['型'], re.compile(項['正則'])))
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

def _動幹(v: str, 規: Dict[str, Any]) -> str:
    return 規['動詞表'].get(' '.join((v or '').strip().lower().split()), '')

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

def 事件量問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '事件量問：句數不足'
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
        return '事件量問：問句不符'
    問物 = _幹(m_hit.group(1), 規)
    簿 = 讀者.簿
    t = 1
    物號 = 簿.物號(問物 or '件')
    初始格: Optional[str] = None
    餘量格: Optional[str] = None
    物名 = ''
    事件列: List[Tuple[str, str, str]] = []
    for s in 句們[:-1]:
        sc = (s or '').strip().rstrip('.')
        if not sc:
            continue
        if 規['模糊式'] and 規['模糊式'].search(sc):
            return '事件量問：含模糊量詞'
        整句命中 = False
        for 型, 式 in 規['句型們']:
            if 型 not in ('事後餘量', '持有餘', '持有初'):
                continue
            m = 式.match(sc)
            if not m:
                continue
            整句命中 = True
            if 型 == '事後餘量':
                動 = _動幹(m.group(1), 規)
                物1 = _幹(m.group(3), 規)
                物2 = _幹(m.group(6), 規)
                if 物1 != 物2:
                    return '事件量問：事後句物名不符'
                物名 = 物1
                事格 = _新常數(簿, Fraction(m.group(2)))
                餘量格 = _新常數(簿, Fraction(m.group(5)))
                初始格 = _寫和(簿, t, [餘量格, 事格])
                事件列.append((動, '', 事格))
            elif 型 == '持有餘':
                餘量格 = _新常數(簿, Fraction(m.group(2)))
                事物 = _幹(m.group(3), 規)
                if not 物名:
                    物名 = 事物
                elif 事物 != 物名:
                    return '事件量問：餘量物名不符'
            elif 型 == '持有初':
                初始格 = _新常數(簿, Fraction(m.group(2)))
                事物 = _幹(m.group(3), 規)
                if not 物名:
                    物名 = 事物
                elif 事物 != 物名:
                    return '事件量問：初始物名不符'
            break
        if 整句命中:
            continue
        段們 = [x.strip() for x in 規['併句切'].split(sc) if x.strip()] if 規['併句切'] else [sc]
        前動 = ''
        for 段 in 段們:
            對上 = False
            for 型, 式 in 規['句型們']:
                if 型 not in ('被動事件', '主動事件', '承前事件'):
                    continue
                m = 式.match(段)
                if not m:
                    continue
                if 型 == '被動事件':
                    量格 = _新常數(簿, Fraction(m.group(1)))
                    事物 = _幹(m.group(2), 規)
                    動 = _動幹(m.group(3), 規)
                    受者 = ''
                elif 型 == '主動事件':
                    動 = _動幹(m.group(1), 規)
                    量格 = _新常數(簿, Fraction(m.group(2)))
                    事物 = _幹(m.group(3), 規)
                    受者 = ' '.join((m.group(4) or '').strip().lower().split())
                else:
                    if not 前動:
                        continue
                    動 = 前動
                    量格 = _新常數(簿, Fraction(m.group(1)))
                    事物 = _幹(m.group(2), 規)
                    受者 = ' '.join((m.group(3) or '').strip().lower().split())
                if not 物名:
                    物名 = 事物
                elif 事物 != 物名:
                    return '事件量問：事件物名不符'
                前動 = 動
                事件列.append((動, 受者, 量格))
                對上 = True
                break
            if not 對上:
                return '事件量問：題身含非支援子句'
    if not 事件列 or 物名 != 問物:
        return '事件量問：無匹配事件或物名不符'
    if 命中型 == '問事件總和':
        標動 = _動幹(m_hit.group(2), 規)
        格列 = [g for d, _, g in 事件列 if d == 標動]
        if not 格列:
            return '事件量問：查無對應動詞事件'
        簿.問 = _寫和(簿, t, 格列)
    elif 命中型 == '問兩受者差':
        甲 = ' '.join(m_hit.group(2).strip().lower().split())
        乙 = ' '.join(m_hit.group(3).strip().lower().split())
        甲列 = [g for _, r, g in 事件列 if r == 甲]
        乙列 = [g for _, r, g in 事件列 if r == 乙]
        if not 甲列 or not 乙列:
            return '事件量問：受者查無紀錄'
        簿.問 = _寫差(簿, t, _寫和(簿, t, 甲列), _寫和(簿, t, 乙列), 物號)
    elif 命中型 == '問受者與動差':
        甲 = ' '.join(m_hit.group(2).strip().lower().split())
        標動 = _動幹(m_hit.group(3), 規)
        甲列 = [g for _, r, g in 事件列 if r == 甲]
        乙列 = [g for d, _, g in 事件列 if d == 標動]
        if not 甲列 or not 乙列:
            return '事件量問：受者或動作查無紀錄'
        簿.問 = _寫差(簿, t, _寫和(簿, t, 甲列), _寫和(簿, t, 乙列), 物號)
    elif 命中型 == '問初與現差':
        出列 = [g for d, _, g in 事件列 if d in 規['出動詞']]
        入列 = [g for d, _, g in 事件列 if d in 規['入動詞']]
        if not 初始格 and 餘量格 and 出列:
            初始格 = _寫和(簿, t, [餘量格] + 出列)
        if not 初始格:
            return '事件量問：無初始量'
        if not 餘量格:
            現 = 初始格
            if 入列:
                現 = _寫和(簿, t, [現] + 入列)
            if 出列:
                現 = _寫差(簿, t, 現, _寫和(簿, t, 出列), 物號)
            餘量格 = 現
        簿.問 = _寫差(簿, t, 初始格, 餘量格, 物號)
    elif 命中型 == '問現與動差':
        標動 = _動幹(m_hit.group(2), 規)
        動列 = [g for d, _, g in 事件列 if d == 標動]
        if not 動列:
            return '事件量問：查無比較動作'
        if not 餘量格:
            if not 初始格:
                return '事件量問：無初始量推算餘量'
            出列 = [g for d, _, g in 事件列 if d in 規['出動詞']]
            入列 = [g for d, _, g in 事件列 if d in 規['入動詞']]
            現 = 初始格
            if 入列:
                現 = _寫和(簿, t, [現] + 入列)
            if 出列:
                現 = _寫差(簿, t, 現, _寫和(簿, t, 出列), 物號)
            餘量格 = 現
        簿.問 = _寫差(簿, t, 餘量格, _寫和(簿, t, 動列), 物號)
    else:
        return '事件量問：未支援問型'
    if hasattr(讀者, '未接'):
        讀者.未接 = set()
    return None
