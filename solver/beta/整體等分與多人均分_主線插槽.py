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
    p = _找檔案('整體等分與多人均分_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '上位表': {}, '分數詞': {}, '句型們': [], '問殼們': []}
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
            elif 組 == '上位詞表':
                規['上位表'] = {k.lower(): {x.lower() for x in v} for k, v in (項.get('表') or {}).items()}
            elif 組 == '分數詞表':
                規['分數詞'] = {k.lower(): Fraction(v) for k, v in (項.get('表') or {}).items()}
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

def _頭詞幹(片語: str, 規: Dict[str, Any]) -> str:
    詞們 = (片語 or '').strip().lower().split()
    if not 詞們:
        return ''
    return _幹(詞們[-1], 規)

def _解析分數(文: str, 規: Dict[str, Any]) -> Fraction:
    w = (文 or '').strip().lower()
    if w in 規['分數詞']:
        return 規['分數詞'][w]
    return Fraction(w)

def _新未知(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _新常數(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _寫除(簿: Any, t: int, 被除格: str, 除數格: str, 物號: str, 商格: Optional[str]=None) -> str:
    目標格 = 商格 or _新未知(簿)
    編 = f'D.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 被除格, 目標格, 物號, '倍', 除數格))
    return 目標格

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

def 整體均分句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if not 句們:
        return '整體均分句：無問句'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '整體均分句：問句不屬本模組'
    s_clean = (s or '').strip()
    if 規['模糊式'] and 規['模糊式'].search(s_clean):
        return '整體均分句：含模糊量詞'
    for 型, 式 in 規['句型們']:
        m = 式.match(s_clean)
        if m:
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
    return '整體均分句：未對上句型'

def 整體均分問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    問 = (問句 or '').strip()
    if not 問:
        return '整體均分問：空問句'
    命中型 = None
    m_hit = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            命中型 = 型
            m_hit = m
            break
    if not 命中型 or m_hit is None:
        return '整體均分問：非支援問殼'
    句們 = getattr(讀者, '句們', []) or []
    簿 = 讀者.簿
    t = getattr(讀者, 't', 0)
    可分物 = 簿.物號('分數')
    簿.物註[可分物] = '可分'
    整數物 = 簿.物號('個體')
    每組實體 = 簿.人號('每組')
    態: Dict[str, Any] = {'模式': None, '整物': None, '份詞': None, '總份格': None, '已用格列': [], '人數格': None, '人稱': None, '單人吃格': None, '全體吃格': None, '取份人數格': None, '餘量格': None, '容器量格': None, '容器單位': None, '容器內容': None, '容器目標': None, '群項們': [], '減量格列': [], '分組數格': None, '組器': None}
    for s in 句們[:-1]:
        s_clean = (s or '').strip()
        if not s_clean:
            continue
        if 規['模糊式'] and 規['模糊式'].search(s_clean):
            return '整體均分問：含模糊量詞'
        命中 = False
        for 型, 式 in 規['句型們']:
            m = 式.match(s_clean)
            if not m:
                continue
            命中 = True
            if 型 == '切份':
                態['模式'] = '切份'
                態['整物'] = m.group(1).strip().lower()
                態['總份格'] = _新常數(簿, Fraction(m.group(2)))
                態['份詞'] = _幹(m.group(3), 規)
            elif 型 == '用份單':
                態['已用格列'].append(_新常數(簿, Fraction(m.group(1))))
            elif 型 == '用份雙人':
                態['已用格列'].append(_新常數(簿, Fraction(m.group(1))))
                態['已用格列'].append(_新常數(簿, Fraction(m.group(2))))
            elif 型 == '均分切份':
                態['人數格'] = _新常數(簿, Fraction(m.group(1)))
                態['人稱'] = _幹(m.group(2), 規)
            elif 型 == '均分整':
                態['模式'] = '均分整'
                態['整物'] = m.group(1).strip().lower()
                態['人數格'] = _新常數(簿, Fraction(m.group(2)))
                態['人稱'] = _幹(m.group(3), 規)
            elif 型 == '一人吃份內幾之幾':
                子 = _新常數(簿, Fraction(m.group(1)))
                母 = _新常數(簿, Fraction(m.group(2)))
                態['單人吃格'] = _寫除(簿, t, 子, 母, 可分物)
            elif 型 == '一人吃份內分數':
                態['單人吃格'] = _新常數(簿, _解析分數(m.group(1), 規))
            elif 型 == '每人吃份內幾之幾':
                子 = _新常數(簿, Fraction(m.group(1)))
                母 = _新常數(簿, Fraction(m.group(2)))
                態['全體吃格'] = _寫除(簿, t, 子, 母, 可分物)
            elif 型 == '每人吃份內分數':
                態['全體吃格'] = _新常數(簿, _解析分數(m.group(1), 規))
            elif 型 == '數人取份':
                態['取份人數格'] = _新常數(簿, Fraction(m.group(1)))
            elif 型 == '餘量整':
                態['模式'] = '餘量均分'
                態['整物'] = m.group(1).strip().lower()
                態['餘量格'] = _新常數(簿, Fraction(m.group(2)))
            elif 型 == '餘量均分':
                態['人數格'] = _新常數(簿, Fraction(m.group(1)))
                態['人稱'] = _幹(m.group(2), 規)
            elif 型 == '帶量容器均分':
                態['模式'] = '帶量容器'
                態['容器量格'] = _新常數(簿, Fraction(m.group(1)))
                態['容器單位'] = _幹(m.group(2), 規)
                態['容器內容'] = _幹(m.group(3), 規)
                態['分組數格'] = _新常數(簿, Fraction(m.group(4)))
                態['組器'] = _幹(m.group(5), 規)
            elif 型 in ('雙群初始', '兩人初始'):
                態['模式'] = '群組均分'
                態['群項們'].append((_新常數(簿, Fraction(m.group(1))), m.group(2).strip().lower()))
                態['群項們'].append((_新常數(簿, Fraction(m.group(3))), m.group(4).strip().lower()))
            elif 型 == '單群初始':
                態['模式'] = '群組均分'
                態['群項們'].append((_新常數(簿, Fraction(m.group(1))), m.group(2).strip().lower()))
            elif 型 == '離場減量':
                減物幹 = _頭詞幹(m.group(2), 規)
                群頭集 = {_頭詞幹(nm, 規) for _, nm in 態['群項們']}
                if 減物幹 not in 群頭集:
                    return '整體均分問：離場物不屬場上群組'
                態['減量格列'].append(_新常數(簿, Fraction(m.group(1))))
            elif 型 in ('群組均分', '師分群組'):
                態['分組數格'] = _新常數(簿, Fraction(m.group(1)))
                態['組器'] = _幹(m.group(2), 規)
            break
        if not 命中:
            return '整體均分問：含非本模組句型'
    模式 = 態['模式']
    if not 模式:
        return '整體均分問：未形成有效模型'
    if 模式 == '切份':
        總格 = 態['總份格']
        問物規 = (m_hit.group(1) or '').strip().lower()
        if 命中型 in ('問餘分數', '問已吃分數') and 問物規 != 態['整物']:
            return '整體均分問：問物與切份整物不符'
        if 命中型 == '問餘分數' and 態['已用格列']:
            已用和 = _寫和(簿, t, 態['已用格列'])
            餘份 = _寫差(簿, t, 總格, 已用和, 可分物)
            簿.問 = _寫除(簿, t, 餘份, 總格, 可分物)
        elif 命中型 == '問已吃分數' and 態['已用格列']:
            已用和 = _寫和(簿, t, 態['已用格列'])
            簿.問 = _寫除(簿, t, 已用和, 總格, 可分物)
        elif 命中型 == '問每組件數' and 態['人數格']:
            if _幹(m_hit.group(1), 規) != 態['份詞'] or _幹(m_hit.group(2), 規) != 態['人稱']:
                return '整體均分問：問物非份詞或人稱不符'
            不可分格 = f'{每組實體}.{整數物}@t{t}'
            簿.問 = _寫除(簿, t, 總格, 態['人數格'], 整數物, 不可分格)
        else:
            return '整體均分問：切份問型不匹配'
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        return None
    if 模式 == '均分整':
        if (m_hit.group(1) or '').strip().lower() != 態['整物']:
            return '整體均分問：問物與均分整物不符'
        人數 = 態['人數格']
        一格 = _新常數(簿, Fraction(1))
        if 命中型 == '問已吃分數' and 態['單人吃格']:
            單份 = _寫除(簿, t, 一格, 人數, 可分物)
            簿.問 = _寫乘(簿, t, 單份, 態['單人吃格'], 可分物)
        elif 命中型 == '問已吃分數' and 態['全體吃格']:
            單份 = _寫除(簿, t, 一格, 人數, 可分物)
            每人吃 = _寫乘(簿, t, 單份, 態['全體吃格'], 可分物)
            簿.問 = _寫乘(簿, t, 每人吃, 人數, 可分物)
        elif 命中型 == '問餘分數' and 態['取份人數格']:
            餘人 = _寫差(簿, t, 人數, 態['取份人數格'], 可分物)
            簿.問 = _寫除(簿, t, 餘人, 人數, 可分物)
        elif 命中型 == '問獲分數' and 態['取份人數格']:
            簿.問 = _寫除(簿, t, 態['取份人數格'], 人數, 可分物)
        else:
            return '整體均分問：均分整問型不匹配'
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        return None
    if 模式 == '餘量均分':
        if (m_hit.group(1) or '').strip().lower() != 態['整物']:
            return '整體均分問：問物與餘量整物不符'
        if 命中型 == '問獲分數' and 態['餘量格'] and 態['人數格']:
            簿.問 = _寫除(簿, t, 態['餘量格'], 態['人數格'], 可分物)
            if hasattr(讀者, '未接'):
                讀者.未接 = set()
            return None
        return '整體均分問：餘量均分問型不匹配'
    if 模式 == '帶量容器':
        if 命中型 in ('問每人得量', '問每組件數') and 態['容器量格'] and 態['分組數格']:
            簿.問 = _寫除(簿, t, 態['容器量格'], 態['分組數格'], 可分物)
            if hasattr(讀者, '未接'):
                讀者.未接 = set()
            return None
        return '整體均分問：帶量容器問型不匹配'
    if 模式 == '群組均分':
        if 命中型 != '問每組件數' or not 態['分組數格'] or (not 態['群項們']):
            return '整體均分問：群組均分條件不足'
        問物幹 = _幹(m_hit.group(1), 規)
        問器幹 = _幹(m_hit.group(2), 規)
        if 問器幹 != 態['組器']:
            return '整體均分問：容器名稱不符'
        頭幹列 = [_頭詞幹(nm, 規) for _, nm in 態['群項們']]
        頭幹集 = set(頭幹列)
        if len(頭幹集) == 1:
            if 問物幹 not in 頭幹集:
                合上位 = 規['上位表'].get(問物幹, set())
                if not 頭幹集.issubset(合上位):
                    return '整體均分問：問物與群組物不符'
        else:
            if 問物幹 in 頭幹集:
                return '整體均分問：混合均分不可單獨追問單一子群'
            合上位 = 規['上位表'].get(問物幹, set())
            if not 頭幹集.issubset(合上位):
                return '整體均分問：問物非所有子群之共同上位類'
        總格 = _寫和(簿, t, [g for g, _ in 態['群項們']])
        if 態['減量格列']:
            減和 = _寫和(簿, t, 態['減量格列'])
            總格 = _寫差(簿, t, 總格, 減和, 整數物)
        不可分格 = f'{每組實體}.{整數物}@t{t}'
        簿.問 = _寫除(簿, t, 總格, 態['分組數格'], 整數物, 不可分格)
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        return None
    return '整體均分問：未處理模式'
