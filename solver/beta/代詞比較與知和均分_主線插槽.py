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
    p = _找檔案('代詞比較與知和均分_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '分數詞': {}, '倍數詞': {}, '受格': set(), '主格': set(), '比較句': [], '知和句': [], '略轉句': [], '問殼們': []}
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
                規['分數詞'] = {k.lower(): tuple(v) for k, v in (項.get('對照') or {}).items()}
            elif 組 == '倍數詞':
                規['倍數詞'] = {k.lower(): int(v) for k, v in (項.get('對照') or {}).items()}
            elif 組 == '代詞表':
                規['受格'] = {x.lower() for x in 項.get('受格') or []}
                規['主格'] = {x.lower() for x in 項.get('主格') or []}
            elif 組 == '比較句':
                規['比較句'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '知和句':
                規['知和句'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '略轉句':
                規['略轉句'].append((項['型'], re.compile(項['正則'])))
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
    和格 = _新未知(簿)
    編 = f'A.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, t, 和格, 格列))
    return 和格

def _寫減(簿: Any, t: int, 總格: str, 減格: str) -> str:
    餘格 = _新未知(簿)
    編 = f'S.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, t, 總格, [減格, 餘格]))
    return 餘格

def _寫倍(簿: Any, t: int, 源格: str, 倍數: Fraction, 物號: str) -> str:
    目格 = _新未知(簿)
    倍格 = _新常數(簿, 倍數)
    編 = f'M.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 目格, 源格, 物號, '倍', 倍格))
    return 目格

def _寫除(簿: Any, t: int, 總格: str, 除格: str, 物號: str) -> str:
    商格 = _新未知(簿)
    編 = f'D.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 總格, 商格, 物號, '倍', 除格))
    return 商格

def 代詞均分句(讀者: Any, i: int, 句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '代詞均分句：句數不足'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '代詞均分句：問句不屬本模組'
    sc = (句 or '').strip()
    if not sc or (規['模糊式'] and 規['模糊式'].search(sc)):
        return '代詞均分句：跳過'
    全式 = 規['比較句'] + 規['知和句'] + 規['略轉句']
    if not any((式.match(sc) for _, 式 in 全式)):
        return '代詞均分句：不符'
    簿 = 讀者.簿
    有數 = False
    for nm in re.finditer('\\b(\\d+(?:\\.\\d+)?)\\b', sc):
        有數 = True
        位 = nm.start(1)
        if any((si == i and abs(sp - 位) <= 1 for si, sp in 簿.數格)):
            continue
        名 = 簿.新量名('q')
        值 = Fraction(nm.group(1))
        簿.量名[名] = 值
        while (i, 位) in 簿.數格:
            位 += 1
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '代均'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)
    if not 有數 and hasattr(讀者, '未接'):
        名 = 簿.新量名('q')
        簿.量名[名] = None
        讀者.未接.add(名)
    return None

def _解知和均(讀者: Any, 身們: List[str], 規: Dict[str, Any]) -> Optional[str]:
    if len(身們) != 1:
        return '代詞均分問：知和句數不符'
    m = 規['知和句'][0][1].match(身們[0])
    if not m:
        return '代詞均分問：非知和句型'
    個數 = Fraction(m.group(1))
    總數 = Fraction(m.group(2))
    if 個數 <= 0:
        return '代詞均分問：個數不合法'
    簿 = 讀者.簿
    簿.事實.clear()
    物號 = 簿.物號('ml')
    簿.問 = _寫除(簿, 1, _新常數(簿, 總數), _新常數(簿, 個數), 物號)
    if hasattr(讀者, '未接'):
        讀者.未接 = set()
    return None

def _解代詞比(讀者: Any, 身們: List[str], 問型: str, 問物: str, 問人: str, 規: Dict[str, Any]) -> Optional[str]:
    if len(身們) != 2:
        return '代詞均分問：代詞比較句數不符'
    m1 = 規['比較句'][0][1].match(身們[0])
    if not m1:
        return '代詞均分問：首句非人初有'
    人1 = m1.group(1).strip().lower()
    數1 = Fraction(m1.group(2))
    物1 = _幹(m1.group(3), 規)
    if 物1 != 問物:
        return '代詞均分問：首句物名不符'
    m_差 = 規['比較句'][1][1].match(身們[1])
    m_倍 = 規['比較句'][2][1].match(身們[1])
    if not m_差 and (not m_倍):
        return '代詞均分問：次句非差或倍比較'
    簿 = 讀者.簿
    t = 1
    if m_差:
        人2 = m_差.group(1).strip().lower()
        差數 = Fraction(m_差.group(2))
        向 = m_差.group(3).lower()
        物2 = _幹(m_差.group(4), 規)
        對 = m_差.group(5).strip().lower()
        if 物2 != 問物 or (對 not in 規['受格'] and 對 != 人1):
            return '代詞均分問：差比較物或對象不符'
        簿.事實.clear()
        格1 = _新常數(簿, 數1)
        差格 = _新常數(簿, 差數)
        格2 = _寫加(簿, t, [格1, 差格]) if 向.startswith('m') else _寫減(簿, t, 格1, 差格)
    else:
        人2 = m_倍.group(1).strip().lower()
        倍詞 = ' '.join(m_倍.group(2).lower().split())
        倍值 = 規['倍數詞'].get(倍詞)
        物2 = _幹(m_倍.group(3), 規)
        對 = m_倍.group(4).strip().lower()
        if not 倍值 or 物2 != 問物 or (對 not in 規['受格'] and 對 != 人1):
            return '代詞均分問：倍比較物或對象不符'
        簿.事實.clear()
        格1 = _新常數(簿, 數1)
        格2 = _寫倍(簿, t, 格1, Fraction(倍值), 簿.物號(問物 or '件'))
    if 問型 == '問合有':
        簿.問 = _寫加(簿, t, [格1, 格2])
    else:
        目 = 人2 if 問人 in 規['主格'] else 問人
        if 目 == 人1:
            簿.問 = _寫加(簿, t, [格1, _新常數(簿, Fraction(0))])
        elif 目 == 人2:
            簿.問 = 格2
        else:
            return '代詞均分問：問句人物不符'
    if hasattr(讀者, '未接'):
        讀者.未接 = set()
    return None

def _解略轉(讀者: Any, 身們: List[str], 問物: str, 問人: str, 規: Dict[str, Any]) -> Optional[str]:
    if len(身們) < 3:
        return '代詞均分問：略轉句數不足'
    初式 = 規['比較句'][0][1]
    初們: Dict[str, tuple] = {}
    事句: List[str] = []
    for s in 身們:
        m = 初式.match(s)
        if m and (not 事句):
            初們[m.group(1).strip().lower()] = (Fraction(m.group(2)), _幹(m.group(3), 規))
        else:
            事句.append(s)
    if len(初們) < 2 or len(事句) != 1:
        return '代詞均分問：略轉結構不符'
    sc = 事句[0]
    配型 = ''
    配 = None
    for 型, 式 in 規['略轉句']:
        m = 式.match(sc)
        if m:
            配型 = 型
            配 = m
            break
    if not 配型 or 配 is None:
        return '代詞均分問：非支援略轉句'
    簿 = 讀者.簿
    t = 1
    持有: Dict[str, str] = {}
    for 人, (數, 物) in 初們.items():
        if 物 == 問物:
            持有[人] = _新常數(簿, 數)
    if 配型 == '給全部':
        送 = 配.group(1).strip().lower()
        收 = (配.group(2) or 配.group(4) or '').strip().lower()
        if 送 not in 持有 or 收 not in 持有:
            return '代詞均分問：給全部對象不在同物持有者'
        簿.事實.clear()
        新收 = _寫加(簿, t, [持有[收], 持有[送]])
        持有[收] = 新收
        持有[送] = _新常數(簿, Fraction(0))
    elif 配型 == '得全部':
        收 = 配.group(1).strip().lower()
        物 = _幹(配.group(2), 規)
        送列 = [p for p in 持有 if p != 收]
        if 物 != 問物 or 收 not in 持有 or len(送列) != 1:
            return '代詞均分問：得全部對象不符'
        送 = 送列[0]
        簿.事實.clear()
        持有[收] = _寫加(簿, t, [持有[收], 持有[送]])
        持有[送] = _新常數(簿, Fraction(0))
    elif 配型 == '同給全':
        物 = _幹(配.group(1), 規)
        收 = 配.group(2).strip().lower()
        if 物 != 問物 or len(持有) < 2:
            return '代詞均分問：同給全物名不符'
        簿.事實.clear()
        格列 = list(持有.values())
        持有[收] = _寫加(簿, t, 格列)
    elif 配型 in ('給分數', '被給分', '取分數'):
        if 配型 == '給分數':
            送, 分詞, 物詞, 收 = (配.group(1).lower(), ' '.join(配.group(2).lower().split()), 配.group(3), 配.group(4).lower())
        elif 配型 == '被給分':
            分詞, 送, 物詞, 收 = (' '.join(配.group(1).lower().split()), 配.group(2).lower(), 配.group(3), 配.group(4).lower())
        else:
            收, 分詞, 送, 物詞 = (配.group(1).lower(), ' '.join(配.group(2).lower().split()), 配.group(3).lower(), 配.group(4))
        分對 = 規['分數詞'].get(分詞)
        if not 分對 or _幹(物詞, 規) != 問物 or 送 not in 持有 or (收 not in 持有):
            return '代詞均分問：分數給與參數不符'
        簿.事實.clear()
        轉格 = _寫倍(簿, t, 持有[送], Fraction(分對[0], 分對[1]), 簿.物號('ml'))
        持有[收] = _寫加(簿, t, [持有[收], 轉格])
        持有[送] = _寫減(簿, t, 持有[送], 轉格)
    elif 配型 == '失給餘':
        送, 失數, 物詞, 收 = (配.group(1).lower(), Fraction(配.group(2)), 配.group(3), 配.group(4).lower())
        if _幹(物詞, 規) != 問物 or 送 not in 持有 or 收 not in 持有:
            return '代詞均分問：失給餘參數不符'
        簿.事實.clear()
        餘格 = _寫減(簿, t, 持有[送], _新常數(簿, 失數))
        持有[收] = _寫加(簿, t, [持有[收], 餘格])
        持有[送] = _新常數(簿, Fraction(0))
    elif 配型 == '各給他':
        給數, 物詞, 收 = (Fraction(配.group(1)), 配.group(2), 配.group(3).lower())
        if _幹(物詞, 規) != 問物 or len(持有) < 2:
            return '代詞均分問：各給他參數不符'
        簿.事實.clear()
        給格 = _新常數(簿, 給數)
        for p in list(持有.keys()):
            持有[p] = _寫減(簿, t, 持有[p], 給格)
        持有[收] = _寫倍(簿, t, 給格, Fraction(len(初們)), 簿.物號(問物 or '件'))
    if 問人 not in 持有:
        return '代詞均分問：問句人物不在結果中'
    簿.問 = 持有[問人]
    if hasattr(讀者, '未接'):
        讀者.未接 = set()
    return None

def 代詞均分問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '代詞均分問：句數不足'
    問 = (問句 or '').strip()
    身們 = [(s or '').strip() for s in 句們[:-1] if (s or '').strip()]
    if any((規['模糊式'] and 規['模糊式'].search(s) for s in 身們)):
        return '代詞均分問：含模糊量詞'
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if not m:
            continue
        if 型 == '問平均':
            return _解知和均(讀者, 身們, 規)
        if 型 == '問合有':
            return _解代詞比(讀者, 身們, 型, _幹(m.group(1), 規), '', 規)
        if 型 == '問人有':
            問物 = _幹(m.group(1), 規)
            問人 = m.group(2).strip().lower()
            r = _解代詞比(讀者, 身們, 型, 問物, 問人, 規)
            if r is None:
                return None
            return _解略轉(讀者, 身們, 問物, 問人, 規)
    return '代詞均分問：問句不符'
