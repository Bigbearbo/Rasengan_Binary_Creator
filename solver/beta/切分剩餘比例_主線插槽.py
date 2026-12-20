# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '切分剩餘比例_主線插槽.jsonl'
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
            elif g == '敘述式':
                敘述式們.append((d['型'], re.compile(d['正則'])))
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
    _快取規則 = {'模糊式': 模糊式, '敘述式們': 敘述式們, '問殼們': 問殼們}
    return _快取規則

def _登數格(簿: Any, i: int, 位: int, 文: str, 值: Fraction, 角色: str, 收編: set) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    if i >= 0:
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}
    收編.add(名)
    return 名

def _補量(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _幹(詞: str) -> str:
    w = (詞 or '').lower().strip()
    if len(w) > 3 and w.endswith('s'):
        return w[:-1]
    return w

def 切分比例句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '切分比例句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '切分比例句：含模糊量詞'
    命中型, 命中 = ('', None)
    for 型, 式 in 規['敘述式們']:
        m = 式.match(s.strip())
        if m:
            命中型, 命中 = (型, m)
            break
    if 命中 is None:
        return '切分比例句：非切分比例句型'
    簿 = 讀者.簿
    狀態 = getattr(讀者, '切分比例', None)
    if 命中型 == '整體等分':
        if 狀態 is not None:
            return '切分比例句：重複整體等分'
        整體名 = _幹(命中.group(1))
        總數 = int(命中.group(2))
        份名 = 讀者.物名(命中.group(3)) if hasattr(讀者, '物名') else _幹(命中.group(3))
        if 總數 <= 0:
            return '切分比例句：總份數必須大於 0'
        收編: set = set()
        總格 = _登數格(簿, i, 命中.start(2), 命中.group(2), Fraction(總數), '切分總數', 收編)
        主號 = 簿.人號(整體名)
        份號 = 簿.物號(份名)
        數號 = 簿.物號('數')
        簿.物註[數號] = '可分'
        讀者.t += 1
        簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 主號, 份號, 總格))
        if isinstance(getattr(讀者, '見', None), set):
            讀者.見.add((整體名, 份名))
        if hasattr(讀者, '物最近'):
            讀者.物最近 = 份名
        讀者.切分比例 = {'整體名': 整體名, '份名': 份名, '主號': 主號, '份號': 份號, '數號': 數號, '總格': 總格, '總數': 總數, '消耗格們': [], '消耗累計': 0, '收編格': 收編}
        return None
    if 命中型 == '被動消耗':
        if 狀態 is None:
            等分式 = next((式 for 型, 式 in 規['敘述式們'] if 型 == '整體等分'), None)
            前句們 = (getattr(讀者, '句們', None) or [])[:i]
            for 前句 in 前句們:
                if not 等分式:
                    break
                m0 = 等分式.match((前句 or '').strip())
                if not m0:
                    continue
                整體名 = _幹(m0.group(1))
                總數 = int(m0.group(2))
                份名 = 讀者.物名(m0.group(3)) if hasattr(讀者, '物名') else _幹(m0.group(3))
                if 總數 <= 0:
                    break
                收編: set = set()
                總格 = None
                for k, c in 簿.數格.items():
                    if k[0] >= 0 and c.get('格') and (簿.量名.get(c['格']) == Fraction(總數) or c.get('值') == Fraction(總數)):
                        總格 = c['格']
                        if 簿.量名.get(總格) is None:
                            簿.量名[總格] = Fraction(總數)
                        收編.add(總格)
                        未接 = getattr(讀者, '未接', None)
                        if isinstance(未接, set):
                            未接.discard(總格)
                        break
                if 總格 is None:
                    總格 = 簿.新量名('q')
                    簿.量名[總格] = Fraction(總數)
                    收編.add(總格)
                主號 = 簿.人號(整體名)
                份號 = 簿.物號(份名)
                數號 = 簿.物號('數')
                簿.物註[數號] = '可分'
                讀者.t += 1
                簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 主號, 份號, 總格))
                if isinstance(getattr(讀者, '見', None), set):
                    讀者.見.add((整體名, 份名))
                if hasattr(讀者, '物最近'):
                    讀者.物最近 = 份名
                狀態 = {'整體名': 整體名, '份名': 份名, '主號': 主號, '份號': 份號, '數號': 數號, '總格': 總格, '總數': 總數, '消耗格們': [], '消耗累計': 0, '收編格': 收編}
                讀者.切分比例 = 狀態
                break
        if 狀態 is None:
            return '切分比例句：尚未建立整體等分'
        量 = int(命中.group(1))
        份名 = _幹(命中.group(2))
        if 份名 != 狀態['份名'] or 量 <= 0:
            return '切分比例句：消耗單位不符或非正數'
        格 = _登數格(簿, i, 命中.start(1), 命中.group(1), Fraction(量), '切分消耗', 狀態['收編格'])
        讀者.t += 1
        簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 狀態['主號'], '外', 狀態['份號'], 格))
        狀態['消耗格們'].append(格)
        狀態['消耗累計'] += 量
        return None
    return '切分比例句：未支援句型'

def 切分比例問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '切分比例問：空問句'
    狀態 = getattr(讀者, '切分比例', None)
    if 狀態 is None:
        return '切分比例問：缺少切分紀錄'
    _簿事實 = getattr(讀者.簿, '事實', []) or []
    _補移轉 = []
    for f in list(_簿事實):
        if isinstance(f, tuple) and len(f) >= 7 and (f[0] == '移轉') and (f[4] == '外') and (f[5] == 狀態['份號']):
            if f[3] == 狀態['主號']:
                if f[6] not in 狀態['消耗格們']:
                    狀態['消耗格們'].append(f[6])
                狀態['收編格'].add(f[6])
            else:
                _val = f[6] if isinstance(f[6], Fraction) else 讀者.簿.量名.get(f[6])
                if isinstance(_val, Fraction):
                    _cg = f[6] if isinstance(f[6], str) else _補量(讀者.簿)
                    if not isinstance(f[6], str):
                        讀者.簿.量名[_cg] = _val
                    讀者.t += 1
                    _補移轉.append(('移轉', f'S0.{len(_簿事實) + len(_補移轉) + 1}', 讀者.t, 狀態['主號'], '外', 狀態['份號'], _cg))
                    if _cg not in 狀態['消耗格們']:
                        狀態['消耗格們'].append(_cg)
                    狀態['收編格'].add(_cg)
    if _補移轉:
        讀者.簿.事實.extend(_補移轉)
    if not 狀態['消耗格們']:
        return '切分比例問：缺少消耗紀錄'
    _未接 = getattr(讀者, '未接', None) or set()
    if any((g not in 狀態['收編格'] for g in _未接)):
        return '切分比例問：存在未接數格，讓位拒答'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '切分比例問：含模糊量詞'
    問型, 命中 = ('', None)
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型, 命中 = (型, m)
            break
    if not 問型 or 命中 is None:
        return '切分比例問：非切分分數問句'
    問整體 = _幹(命中.group(1))
    if 問整體 != 狀態['整體名']:
        return '切分比例問：問句整體名稱不符'
    簿 = 讀者.簿
    未接 = getattr(讀者, '未接', None)
    通報 = getattr(簿, '通報', None)
    if not isinstance(通報, list):
        通報 = []
        簿.通報 = 通報
    for k, c in 簿.數格.items():
        if k[0] >= 0 and c.get('格') and (c['格'] not in 狀態['收編格']):
            文 = c.get('文') or str(c.get('值', ''))
            通報.append(f'【未用數格通報】切分比例問：第 {k[0] + 1} 句數字 {文} 未參與計算，已通報略過')
            if isinstance(未接, set):
                未接.discard(c['格'])
    if 問型 == '問剩餘分數':
        剩格 = _補量(簿)
        簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 狀態['主號'], 狀態['份號'], 剩格))
        答格 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 剩格, 狀態['總格'], 狀態['數號'], '倍', 答格))
        簿.問 = 答格
        return None
    if 問型 == '問消耗分數':
        消總 = 狀態['消耗格們'][0]
        if len(狀態['消耗格們']) > 1:
            消總 = _補量(簿)
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 消總, list(狀態['消耗格們'])))
        答格 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 消總, 狀態['總格'], 狀態['數號'], '倍', 答格))
        簿.問 = 答格
        return None
    return '切分比例問：未支援問型'
