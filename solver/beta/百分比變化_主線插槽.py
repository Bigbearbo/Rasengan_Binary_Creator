# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '百分比變化_主線插槽.jsonl'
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
            elif g == '敘述式':
                敘述式們.append((d['型'], re.compile(d['正則'])))
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
    _快取規則 = {'模糊式': 模糊式, '數值式': 數值式, '敘述式們': 敘述式們, '問殼們': 問殼們}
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

def _是本卡問句(原文: str, 規: Dict[str, Any]) -> bool:
    for 句 in re.split('(?<=[.?!])\\s+', 原文):
        j = 句.strip()
        if j and any((式.match(j) for _, 式 in 規['問殼們'])):
            return True
    return False

def _格已由換算除百(簿: Any, 格: str) -> bool:
    for f in getattr(簿, '事實', []) or []:
        if isinstance(f, tuple) and len(f) >= 5 and (f[0] == '加總') and (f[3] == 格):
            return True
    return False

def _找已登格(簿: Any, 值們: List[Fraction], 已用: set) -> Optional[Tuple[str, bool]]:
    for k, c in 簿.數格.items():
        if k[0] < 0 or not c.get('格') or c['格'] in 已用:
            continue
        格 = c['格']
        實值 = 簿.量名.get(格)
        已換算 = _格已由換算除百(簿, 格)
        for idx, 標 in enumerate(值們):
            if 實值 == 標 or c.get('值') == 標:
                if 實值 is None and (not 已換算):
                    簿.量名[格] = 標
                return (格, idx == 1 or 已換算)
    return None

def _從原文補反推前段(讀者: Any, 原文: str, 規: Dict[str, Any], 狀態: Dict[str, Any]) -> bool:
    簿 = 讀者.簿
    句們 = [j.strip() for j in re.split('(?<=[.?!])\\s+', 原文) if j.strip()]
    for 句 in 句們:
        for 型, 式 in 規['敘述式們']:
            if 型 not in ('反推減價', '反推增價', '反推減前段', '反推增前段'):
                continue
            m = 式.match(句)
            if not m:
                continue
            v率 = _轉正數(m.group(1))
            if v率 is None:
                return False
            向 = '減' if 型 in ('反推減價', '反推減前段') else '增'
            if 向 == '減' and v率 >= Fraction(100):
                return False
            r1 = _找已登格(簿, [v率, v率 / Fraction(100)], set())
            if not r1:
                return False
            狀態['型'] = '反推'
            狀態['向'] = 向
            狀態['率格'] = r1[0]
            狀態['率值'] = v率
            狀態['率已除百'] = r1[1]
            狀態['來源'] = '混合'
            未接 = getattr(讀者, '未接', None)
            if isinstance(未接, set):
                未接.discard(r1[0])
            return True
    return False

def 百分比變化句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '百分比變化句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '百分比變化句：含模糊量詞'
    if not _是本卡問句(原文, 規):
        return '百分比變化句：非本卡百分比問句'
    命中型 = ''
    命中 = None
    for 型, 式 in 規['敘述式們']:
        m = 式.match(s)
        if m:
            命中型 = 型
            命中 = m
            break
    if 命中 is None:
        return '百分比變化句：非百分比變化句型'
    簿 = 讀者.簿
    狀態 = getattr(讀者, '百分比變化', None)
    if 狀態 is None:
        數號 = 簿.物號('數')
        簿.物註[數號] = '可分'
        狀態 = {'數號': 數號, '型': None, '原格': None, '原值': None, '新格': None, '新值': None, '率格': None, '率值': None, '率已除百': False, '向': None, '來源': '插槽'}
    if 命中型 == '原後雙值':
        v原 = _轉正數(命中.group(1))
        v新 = _轉正數(命中.group(2))
        if v原 is None or v新 is None:
            return '百分比變化句：原後值無效'
        狀態['型'] = '雙值'
        狀態['原格'] = _登數格(簿, i, 命中.start(1), 命中.group(1), v原, '百分原值')
        狀態['原值'] = v原
        狀態['新格'] = _登數格(簿, i, 命中.start(2), 命中.group(2), v新, '百分新值')
        狀態['新值'] = v新
        讀者.百分比變化 = 狀態
        return None
    if 命中型 in ('反推減價', '反推增價'):
        v率 = _轉正數(命中.group(1))
        v新 = _轉正數(命中.group(2))
        if v率 is None or v新 is None:
            return '百分比變化句：反推數值無效'
        if 命中型 == '反推減價' and v率 >= Fraction(100):
            return '百分比變化句：折扣率不小於100%'
        狀態['型'] = '反推'
        狀態['向'] = '減' if 命中型 == '反推減價' else '增'
        狀態['率格'] = _登數格(簿, i, 命中.start(1), 命中.group(1), v率, '百分率')
        狀態['率值'] = v率
        狀態['新格'] = _登數格(簿, i, 命中.start(2), 命中.group(2), v新, '百分新值')
        狀態['新值'] = v新
        讀者.百分比變化 = 狀態
        return None
    if 命中型 in ('反推減前段', '反推增前段'):
        v率 = _轉正數(命中.group(1))
        if v率 is None:
            return '百分比變化句：反推百分率無效'
        向 = '減' if 命中型 == '反推減前段' else '增'
        if 向 == '減' and v率 >= Fraction(100):
            return '百分比變化句：折扣率不小於100%'
        狀態['型'] = '反推'
        狀態['向'] = 向
        狀態['率格'] = _登數格(簿, i, 命中.start(1), 命中.group(1), v率, '百分率')
        狀態['率值'] = v率
        讀者.百分比變化 = 狀態
        return None
    if 命中型 == '現值句':
        if 狀態.get('型') != '反推':
            _從原文補反推前段(讀者, 原文, 規, 狀態)
        if 狀態.get('型') == '反推':
            v新 = _轉正數(命中.group(1))
            if v新 is None:
                return '百分比變化句：反推現值無效'
            狀態['新格'] = _登數格(簿, i, 命中.start(1), 命中.group(1), v新, '百分新值')
            狀態['新值'] = v新
            讀者.百分比變化 = 狀態
            return None
        return '百分比變化句：非反推現值句'
    if 命中型 == '原量句':
        v原 = _轉正數(命中.group(1))
        if v原 is None:
            return '百分比變化句：原值無效'
        if 狀態.get('型') != '反推':
            _從原文補反推前段(讀者, 原文, 規, 狀態)
        if 狀態.get('型') == '反推':
            狀態['新格'] = _登數格(簿, i, 命中.start(1), 命中.group(1), v原, '百分新值')
            狀態['新值'] = v原
        else:
            狀態['型'] = '正向'
            狀態['原格'] = _登數格(簿, i, 命中.start(1), 命中.group(1), v原, '百分原值')
            狀態['原值'] = v原
        讀者.百分比變化 = 狀態
        return None
    if 命中型 in ('增率句', '減率句', '折扣句'):
        v率 = _轉正數(命中.group(1))
        if v率 is None:
            return '百分比變化句：百分率無效'
        向 = '增' if 命中型 == '增率句' else '減'
        if 向 == '減' and v率 >= Fraction(100):
            return '百分比變化句：減幅不小於100%'
        狀態['向'] = 向
        狀態['率格'] = _登數格(簿, i, 命中.start(1), 命中.group(1), v率, '百分率')
        狀態['率值'] = v率
        讀者.百分比變化 = 狀態
        return None
    return '百分比變化句：未支援句型'

def _從主線已登補狀態(讀者: Any, 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    原文 = getattr(讀者, '原文', '') or ''
    if not 原文 or (規['模糊式'] and 規['模糊式'].search(原文)):
        return None
    簿 = 讀者.簿
    未接 = getattr(讀者, '未接', None)
    已用: set = set()
    數號 = 簿.物號('數')
    簿.物註[數號] = '可分'
    狀態: Dict[str, Any] = {'數號': 數號, '型': None, '原格': None, '原值': None, '新格': None, '新值': None, '率格': None, '率值': None, '率已除百': False, '向': None, '來源': '主線'}
    句們 = [j.strip() for j in re.split('(?<=[.?!])\\s+', 原文) if j.strip()]
    for 句 in 句們:
        if any((式.match(句) for _, 式 in 規['問殼們'])):
            continue
        命中型 = ''
        命中 = None
        for 型, 式 in 規['敘述式們']:
            m = 式.match(句)
            if m:
                命中型 = 型
                命中 = m
                break
        if 命中 is None:
            if 規['數值式'] and 規['數值式'].search(句):
                return None
            continue
        if 命中型 == '原後雙值':
            v原 = _轉正數(命中.group(1))
            v新 = _轉正數(命中.group(2))
            if v原 is None or v新 is None:
                return None
            r1 = _找已登格(簿, [v原], 已用)
            if not r1:
                return None
            已用.add(r1[0])
            r2 = _找已登格(簿, [v新], 已用)
            if not r2:
                return None
            已用.add(r2[0])
            狀態.update({'型': '雙值', '原格': r1[0], '原值': v原, '新格': r2[0], '新值': v新})
        elif 命中型 in ('反推減價', '反推增價'):
            v率 = _轉正數(命中.group(1))
            v新 = _轉正數(命中.group(2))
            if v率 is None or v新 is None:
                return None
            向 = '減' if 命中型 == '反推減價' else '增'
            if 向 == '減' and v率 >= Fraction(100):
                return None
            r1 = _找已登格(簿, [v率, v率 / Fraction(100)], 已用)
            if not r1:
                return None
            已用.add(r1[0])
            r2 = _找已登格(簿, [v新], 已用)
            if not r2:
                return None
            已用.add(r2[0])
            狀態.update({'型': '反推', '向': 向, '率格': r1[0], '率值': v率, '率已除百': r1[1], '新格': r2[0], '新值': v新})
        elif 命中型 == '原量句':
            v原 = _轉正數(命中.group(1))
            if v原 is None:
                return None
            r1 = _找已登格(簿, [v原], 已用)
            if not r1:
                return None
            已用.add(r1[0])
            狀態.update({'型': '正向', '原格': r1[0], '原值': v原})
        elif 命中型 in ('增率句', '減率句', '折扣句'):
            v率 = _轉正數(命中.group(1))
            if v率 is None:
                return None
            向 = '增' if 命中型 == '增率句' else '減'
            if 向 == '減' and v率 >= Fraction(100):
                return None
            r1 = _找已登格(簿, [v率, v率 / Fraction(100)], 已用)
            if not r1:
                return None
            已用.add(r1[0])
            狀態.update({'向': 向, '率格': r1[0], '率值': v率, '率已除百': r1[1]})
    for k, c in 簿.數格.items():
        if k[0] >= 0 and c.get('格') and (c['格'] not in 已用):
            return None
    if isinstance(未接, set):
        for g in 已用:
            未接.discard(g)
    if isinstance(未接, set) and 未接:
        for f in list(簿.事實):
            if isinstance(f, tuple) and len(f) >= 5 and (f[0] == '率') and (f[3] in 已用 or f[4] in 已用):
                未接.discard(f[3])
                未接.discard(f[4])
                簿.事實.remove(f)
    if 狀態['型'] is None:
        return None
    讀者.百分比變化 = 狀態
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

def 百分比變化問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '百分比變化問：空問句'
    問型 = ''
    for 型, 式 in 規['問殼們']:
        if 式.match(問句.strip()):
            問型 = 型
            break
    if not 問型:
        return '百分比變化問：非百分比變化問句'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '百分比變化問：含模糊量詞'
    狀態 = getattr(讀者, '百分比變化', None)
    if 狀態 is None:
        狀態 = _從主線已登補狀態(讀者, 規)
    if 狀態 is None:
        return '百分比變化問：無百分比變化狀態'
    簿 = 讀者.簿
    已收編格 = {g for g in (狀態.get('原格'), 狀態.get('新格'), 狀態.get('率格')) if g}
    _通報未用數格(讀者, 簿, lambda k, c: bool(c.get('格') and c['格'] in 已收編格), '百分比變化問')
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        for g in 已收編格:
            未接.discard(g)
        for f in list(簿.事實):
            if isinstance(f, tuple) and len(f) >= 5 and (f[0] == '率') and (f[3] in 已收編格 or f[4] in 已收編格):
                未接.discard(f[3])
                未接.discard(f[4])
                簿.事實.remove(f)
    數號 = 狀態['數號']
    百格 = _常數格(簿, Fraction(100))
    if 問型 == '問新值':
        if 狀態['原格'] is None or 狀態['率格'] is None or 狀態['向'] not in ('增', '減'):
            return '百分比變化問：缺原值或百分率'
        if 狀態.get('率已除百'):
            小率 = 狀態['率格']
        else:
            小率 = _補量(簿)
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 狀態['率格'], 小率, 數號, '倍', 百格))
        變量 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 變量, 狀態['原格'], 數號, '倍', 小率))
        答 = _補量(簿)
        if 狀態['向'] == '增':
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 答, [狀態['原格'], 變量]))
        else:
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 狀態['原格'], [答, 變量]))
        簿.問 = 答
        return None
    if 問型 == '問原值':
        if 狀態['新格'] is None or 狀態['率格'] is None or 狀態['向'] not in ('增', '減'):
            return '百分比變化問：缺現值或百分率'
        if 狀態.get('率已除百'):
            率百 = _補量(簿)
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 率百, 狀態['率格'], 數號, '倍', 百格))
        else:
            率百 = 狀態['率格']
        效百 = _補量(簿)
        if 狀態['向'] == '減':
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 百格, [效百, 率百]))
        else:
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 效百, [百格, 率百]))
        效小 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 效百, 效小, 數號, '倍', 百格))
        答 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 狀態['新格'], 答, 數號, '倍', 效小))
        簿.問 = 答
        return None
    if 問型 in ('問增幅', '問減幅'):
        if 狀態['原格'] is None or 狀態['新格'] is None:
            return '百分比變化問：缺原值或新值'
        v原, v新 = (狀態['原值'], 狀態['新值'])
        if 問型 == '問增幅' and v新 <= v原:
            return '百分比變化問：問增幅但新值不大於原值'
        if 問型 == '問減幅' and v新 >= v原:
            return '百分比變化問：問減幅但新值不小於原值'
        差 = _補量(簿)
        if 問型 == '問增幅':
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 狀態['新格'], [狀態['原格'], 差]))
        else:
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 狀態['原格'], [狀態['新格'], 差]))
        小率 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 差, 狀態['原格'], 數號, '倍', 小率))
        答 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 答, 小率, 數號, '倍', 百格))
        簿.問 = 答
        return None
    return '百分比變化問：未支援問型'
