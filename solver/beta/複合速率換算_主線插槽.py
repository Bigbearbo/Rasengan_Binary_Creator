# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '複合速率換算_主線插槽.jsonl'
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
    數值式 = None
    單位表: Dict[str, Tuple[str, Fraction]] = {}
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
            elif g == '數值位式':
                數值式 = re.compile(d['正則'])
            elif g == '單位表':
                for k, v in d['對照'].items():
                    單位表[k] = (v[0], Fraction(v[1]))
            elif g == '敘述式':
                敘述式們.append((d['型'], re.compile(d['正則'])))
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
    _快取規則 = {'模糊式': 模糊式, '數值式': 數值式, '單位表': 單位表, '敘述式們': 敘述式們, '問殼們': 問殼們}
    return _快取規則

def _轉正數(s: str) -> Optional[Fraction]:
    try:
        v = Fraction(s.replace(',', '').strip())
        return v if v > 0 else None
    except Exception:
        return None

def _登數格(簿: Any, i: int, 位: int, 文: str, 值: Fraction, 角色: str) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}
    return 名

def _常數格(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _補量(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _找已登格(簿: Any, 標值: Fraction, 已用: set) -> Optional[str]:
    for k, c in 簿.數格.items():
        if k[0] < 0 or not c.get('格') or c['格'] in 已用:
            continue
        格 = c['格']
        實值 = 簿.量名.get(格)
        if 實值 == 標值 or c.get('值') == 標值:
            if 實值 is None:
                簿.量名[格] = 標值
            return 格
    return None

def _是本卡問句(原文: str, 規: Dict[str, Any]) -> bool:
    for 句 in re.split('(?<=[.?!])\\s+', 原文):
        j = 句.strip()
        if j and any((式.match(j) for _, 式 in 規['問殼們'])):
            return True
    return False

def _解析敘述(s: str, 規: Dict[str, Any]) -> Tuple[str, Optional[re.Match]]:
    for 型, 式 in 規['敘述式們']:
        m = 式.match(s.strip())
        if m:
            return (型, m)
    return ('', None)

def _建狀態(簿: Any, 命中型: str, 命中: re.Match, 規: Dict[str, Any], i: Optional[int], 已用: set) -> Optional[Dict[str, Any]]:
    單位表 = 規['單位表']
    數號 = 簿.物號('數')
    簿.物註[數號] = '可分'
    文 = 命中.group(1)
    v = _轉正數(文)
    if v is None:
        return None
    if i is not None:
        g = _登數格(簿, i, 命中.start(1), 文, v, '換算原值')
    else:
        g = _找已登格(簿, v, 已用)
        if not g:
            return None
    已用.add(g)
    if 命中型 == '複合速率句':
        u分子 = 單位表.get(命中.group(2).lower())
        u分母 = 單位表.get(命中.group(3).lower())
        if not u分子 or not u分母 or u分母[0] != '時':
            return None
        return {'數號': 數號, '型': '複合速率', '值格': g, '分子維': u分子[0], '分子係': u分子[1], '分母維': u分母[0], '分母係': u分母[1], '收編格': 已用}
    if 命中型 == '容量單量句':
        u容 = 單位表.get(命中.group(2).lower())
        if not u容 or u容[0] != '容':
            return None
        return {'數號': 數號, '型': '容量單量', '值格': g, '分子維': u容[0], '分子係': u容[1], '收編格': 已用}
    return None

def 複合速率句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '複合速率句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '複合速率句：含模糊量詞'
    if not _是本卡問句(原文, 規):
        return '複合速率句：非複合速率換算問句'
    if getattr(讀者, '複合速率', None) is not None:
        return '複合速率句：已存在換算狀態'
    命中型, 命中 = _解析敘述(s, 規)
    if 命中 is None:
        return '複合速率句：非換算句型'
    狀態 = _建狀態(讀者.簿, 命中型, 命中, 規, i, set())
    if 狀態 is None:
        return '複合速率句：數值或單位無效'
    讀者.複合速率 = 狀態
    return None

def _從主線已登補狀態(讀者: Any, 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    原文 = getattr(讀者, '原文', '') or ''
    if not 原文 or (規['模糊式'] and 規['模糊式'].search(原文)):
        return None
    句們 = [j.strip() for j in re.split('(?<=[.?!])\\s+', 原文) if j.strip()]
    已用: set = set()
    狀態 = None
    for 句 in 句們:
        if any((式.match(句) for _, 式 in 規['問殼們'])):
            continue
        命中型, 命中 = _解析敘述(句, 規)
        if 命中 is None:
            if 規['數值式'] and 規['數值式'].search(句):
                return None
            continue
        if 狀態 is not None:
            return None
        狀態 = _建狀態(讀者.簿, 命中型, 命中, 規, None, 已用)
        if 狀態 is None:
            return None
    if 狀態 is not None:
        讀者.複合速率 = 狀態
    return 狀態

def _通報未用數格(讀者: Any, 簿: Any, 檢查函式: Any, 模組名: str) -> None:
    通報 = getattr(簿, '通報', None)
    if not isinstance(通報, list):
        通報 = []
        簿.通報 = 通報
    讀者報 = getattr(讀者, '未用數格通報', None)
    if not isinstance(讀者報, list):
        讀者報 = []
        讀者.未用數格通報 = 讀者報
    未接 = getattr(讀者, '未接', None)
    for k, c in 簿.數格.items():
        if k[0] < 0 or 檢查函式(k, c):
            continue
        格 = c.get('格')
        文 = c.get('文') or str(c.get('值', ''))
        訊 = f"【未用數格通報】{模組名}：第 {k[0] + 1} 句數字 {文}（角色：{c.get('角色') or '未分類'}）未參與計算，已通報略過"
        if 訊 not in 通報:
            通報.append(訊)
        if 訊 not in 讀者報:
            讀者報.append(訊)
        if isinstance(未接, set) and 格:
            未接.discard(格)
            for f in list(簿.事實):
                if isinstance(f, tuple) and len(f) >= 5 and (f[0] == '率') and (f[3] == 格 or f[4] == 格):
                    未接.discard(f[3])
                    未接.discard(f[4])

def 複合速率問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '複合速率問：空問句'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '複合速率問：含模糊量詞'
    問型 = ''
    命中 = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型 = 型
            命中 = m
            break
    if not 問型 or 命中 is None:
        return '複合速率問：非換算問句'
    狀態 = getattr(讀者, '複合速率', None)
    if 狀態 is None:
        狀態 = _從主線已登補狀態(讀者, 規)
    if 狀態 is None:
        return '複合速率問：無換算狀態'
    簿 = 讀者.簿
    收編 = 狀態['收編格']
    _通報未用數格(讀者, 簿, lambda k, c: bool(c.get('格') and c['格'] in 收編), '複合速率問')
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        for g in 收編:
            未接.discard(g)
        for f in list(簿.事實):
            if isinstance(f, tuple) and len(f) >= 5 and (f[0] == '率') and (f[3] in 收編 or f[4] in 收編):
                未接.discard(f[3])
                未接.discard(f[4])
                簿.事實.remove(f)
    單位表 = 規['單位表']
    數號 = 狀態['數號']
    if 問型 == '問複合速率' and 狀態['型'] == '複合速率':
        目分子 = 單位表.get(命中.group(1).lower())
        目分母 = 單位表.get(命中.group(2).lower())
        if not 目分子 or not 目分母 or 目分母[0] != '時':
            return '複合速率問：目標速率單位無效'
        if 目分子[0] != 狀態['分子維']:
            return '複合速率問：跨維度速率不可換算'
        原分子係格 = _常數格(簿, 狀態['分子係'])
        目分子係格 = _常數格(簿, 目分子[1])
        原分母係格 = _常數格(簿, 狀態['分母係'])
        目分母係格 = _常數格(簿, 目分母[1])
        基分子 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 基分子, 狀態['值格'], 數號, '倍', 原分子係格))
        目分子值 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 基分子, 目分子值, 數號, '倍', 目分子係格))
        每秒值 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 目分子值, 每秒值, 數號, '倍', 原分母係格))
        答 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 答, 每秒值, 數號, '倍', 目分母係格))
        簿.問 = 答
        return None
    if 問型 == '問容量單量' and 狀態['型'] == '容量單量':
        目容 = 單位表.get(命中.group(1).lower())
        if not 目容 or 目容[0] != '容':
            return '複合速率問：目標容量單位無效'
        原係格 = _常數格(簿, 狀態['分子係'])
        目係格 = _常數格(簿, 目容[1])
        基值 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 基值, 狀態['值格'], 數號, '倍', 原係格))
        答 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 基值, 答, 數號, '倍', 目係格))
        簿.問 = 答
        return None
    return '複合速率問：問型與狀態不符'
