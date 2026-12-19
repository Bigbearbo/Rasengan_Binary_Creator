# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '立體幾何與梯形_主線插槽.jsonl'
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
    欄位表: Dict[str, str] = {}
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
            elif g == '欄位詞表':
                欄位表 = dict(d['對照'])
            elif g == '敘述式':
                敘述式們.append((d['型'], re.compile(d['正則'])))
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
    _快取規則 = {'模糊式': 模糊式, '數值式': 數值式, '單位表': 單位表, '欄位表': 欄位表, '敘述式們': 敘述式們, '問殼們': 問殼們}
    return _快取規則

def _轉正數(s: str) -> Optional[Fraction]:
    try:
        v = Fraction(s.replace(',', '').strip())
        return v if v > 0 else None
    except Exception:
        return None

def _查單位(字: Optional[str], 單位表: Dict[str, Tuple[str, Fraction]]) -> Optional[Tuple[str, Fraction]]:
    if not 字:
        return None
    return 單位表.get(字.strip().lower())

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

def _換次方單位格(簿: Any, t: int, 數號: str, 原格: str, 原係: Fraction, 目係: Fraction, 次方: int) -> str:
    if 原係 == 目係:
        return 原格
    cur = 原格
    原係格 = _常數格(簿, 原係)
    目係格 = _常數格(簿, 目係)
    for _ in range(次方):
        基 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', t, 基, cur, 數號, '倍', 原係格))
        次格 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', t, 基, 次格, 數號, '倍', 目係格))
        cur = 次格
    return cur

def _格已由換算(簿: Any, 格: str) -> bool:
    for f in getattr(簿, '事實', []) or []:
        if isinstance(f, tuple) and len(f) >= 5 and (f[0] == '加總') and (f[3] == 格):
            return True
    return False

def _找已登格(簿: Any, 標值: Fraction, 已用: set) -> Optional[Tuple[str, bool]]:
    for k, c in 簿.數格.items():
        if k[0] < 0 or not c.get('格') or c['格'] in 已用:
            continue
        格 = c['格']
        實值 = 簿.量名.get(格)
        已換算 = _格已由換算(簿, 格)
        if 實值 == 標值 or c.get('值') == 標值:
            if 實值 is None and (not 已換算):
                簿.量名[格] = 標值
            return (格, 已換算)
    return None

def _解析敘述(s: str, 規: Dict[str, Any]) -> Tuple[str, Optional[re.Match]]:
    for 型, 式 in 規['敘述式們']:
        m = 式.match(s.strip())
        if m:
            return (型, m)
    return ('', None)

def _建狀態(簿: Any, 命中型: str, 命中: re.Match, 規: Dict[str, Any], i: Optional[int], 已用: set) -> Optional[Dict[str, Any]]:
    單位表 = 規['單位表']
    欄位表 = 規['欄位表']
    數號 = 簿.物號('數')
    簿.物註[數號] = '可分'

    def 取格(組號: int, 角色: str) -> Optional[Tuple[str, Fraction, bool]]:
        文 = 命中.group(組號)
        v = _轉正數(文)
        if v is None:
            return None
        已換 = False
        if i is not None:
            g = _登數格(簿, i, 命中.start(組號), 文, v, 角色)
        else:
            r = _找已登格(簿, v, 已用)
            if not r:
                return None
            g, 已換 = r
        已用.add(g)
        return (g, v, 已換)

    def 實係(u: Tuple[str, Fraction], 已換: bool) -> Fraction:
        if 已換 and u[0] == '公長':
            return Fraction(1, 1000)
        return u[1]
    狀態: Dict[str, Any] = {'數號': 數號, '形': None, '維度': None, '預設係': None, '各係': {}, '收編格': 已用}
    if 命中型 == '長方體三邊':
        u1 = _查單位(命中.group(2), 單位表)
        u2 = _查單位(命中.group(4), 單位表)
        u3 = _查單位(命中.group(6), 單位表)
        if not (u1 and u2 and u3) or not u1[0] == u2[0] == u3[0]:
            return None
        r長 = 取格(1, '立體長')
        r寬 = 取格(3, '立體寬')
        r高 = 取格(5, '立體高')
        if not (r長 and r寬 and r高):
            return None
        狀態.update({'形': '長方體', '維度': u1[0], '預設係': u1[1], '長格': r長[0], '寬格': r寬[0], '高格': r高[0], '各係': {'長': 實係(u1, r長[2]), '寬': 實係(u2, r寬[2]), '高': 實係(u3, r高[2])}})
        return 狀態
    if 命中型 == '長方體體積二邊':
        u1 = _查單位(命中.group(2), 單位表)
        u2 = _查單位(命中.group(5), 單位表)
        u3 = _查單位(命中.group(8), 單位表)
        b1 = 欄位表.get(命中.group(3).lower())
        b2 = 欄位表.get(命中.group(6).lower())
        if not (u1 and u2 and u3) or not u1[0] == u2[0] == u3[0] or (not b1) or (not b2) or (b1 == b2):
            return None
        r體 = 取格(1, '立體體積')
        r1 = 取格(4, f'立體{b1}')
        r2 = 取格(7, f'立體{b2}')
        if not (r體 and r1 and r2):
            return None
        狀態.update({'形': '長方體', '維度': u1[0], '預設係': u1[1], '體積格': r體[0], f'{b1}格': r1[0], f'{b2}格': r2[0], '各係': {'體積': 實係(u1, r體[2]), b1: 實係(u2, r1[2]), b2: 實係(u3, r2[2])}})
        return 狀態
    if 命中型 == '長方體體積一邊':
        u1 = _查單位(命中.group(2), 單位表)
        u2 = _查單位(命中.group(5), 單位表)
        b1 = 欄位表.get(命中.group(3).lower())
        if not (u1 and u2) or u1[0] != u2[0] or (not b1):
            return None
        r體 = 取格(1, '立體體積')
        r1 = 取格(4, f'立體{b1}')
        if not (r體 and r1):
            return None
        狀態.update({'形': '長方體', '維度': u1[0], '預設係': u1[1], '體積格': r體[0], f'{b1}格': r1[0], '各係': {'體積': 實係(u1, r體[2]), b1: 實係(u2, r1[2])}})
        return 狀態
    if 命中型 == '正方體邊長':
        u1 = _查單位(命中.group(2), 單位表)
        if not u1:
            return None
        r邊 = 取格(1, '正方體邊')
        if not r邊:
            return None
        狀態.update({'形': '正方體', '維度': u1[0], '預設係': u1[1], '邊格': r邊[0], '各係': {'邊': 實係(u1, r邊[2])}})
        return 狀態
    if 命中型 == '梯形雙底高':
        u1 = _查單位(命中.group(2), 單位表)
        u2 = _查單位(命中.group(4), 單位表)
        u3 = _查單位(命中.group(6), 單位表)
        if not (u1 and u2 and u3) or not u1[0] == u2[0] == u3[0]:
            return None
        r1 = 取格(1, '梯形底1')
        r2 = 取格(3, '梯形底2')
        r高 = 取格(5, '梯形高')
        if not (r1 and r2 and r高):
            return None
        狀態.update({'形': '梯形', '維度': u1[0], '預設係': u1[1], '底1格': r1[0], '底2格': r2[0], '高格': r高[0], '各係': {'底1': 實係(u1, r1[2]), '底2': 實係(u2, r2[2]), '高': 實係(u3, r高[2])}})
        return 狀態
    if 命中型 == '梯形面積雙底':
        u1 = _查單位(命中.group(2), 單位表)
        u2 = _查單位(命中.group(4), 單位表)
        u3 = _查單位(命中.group(6), 單位表)
        if not (u1 and u2 and u3) or not u1[0] == u2[0] == u3[0]:
            return None
        r面 = 取格(1, '梯形面積')
        r1 = 取格(3, '梯形底1')
        r2 = 取格(5, '梯形底2')
        if not (r面 and r1 and r2):
            return None
        狀態.update({'形': '梯形', '維度': u1[0], '預設係': u1[1], '面積格': r面[0], '底1格': r1[0], '底2格': r2[0], '各係': {'面積': 實係(u1, r面[2]), '底1': 實係(u2, r1[2]), '底2': 實係(u3, r2[2])}})
        return 狀態
    if 命中型 == '平行四邊形底高':
        u1 = _查單位(命中.group(2), 單位表)
        u2 = _查單位(命中.group(4), 單位表)
        if not (u1 and u2) or u1[0] != u2[0]:
            return None
        r底 = 取格(1, '平行四邊形底')
        r高 = 取格(3, '平行四邊形高')
        if not (r底 and r高):
            return None
        狀態.update({'形': '平行四邊形', '維度': u1[0], '預設係': u1[1], '底格': r底[0], '高格': r高[0], '各係': {'底': 實係(u1, r底[2]), '高': 實係(u2, r高[2])}})
        return 狀態
    if 命中型 == '直角三角形兩股':
        u1 = _查單位(命中.group(2), 單位表)
        u2 = _查單位(命中.group(4), 單位表)
        if not (u1 and u2) or u1[0] != u2[0]:
            return None
        r1 = 取格(1, '直角股1')
        r2 = 取格(3, '直角股2')
        if not (r1 and r2):
            return None
        狀態.update({'形': '直角三角形', '維度': u1[0], '預設係': u1[1], '股1格': r1[0], '股2格': r2[0], '各係': {'股1': 實係(u1, r1[2]), '股2': 實係(u2, r2[2])}})
        return 狀態
    if 命中型 == '直角三角形斜邊股':
        u1 = _查單位(命中.group(2), 單位表)
        u2 = _查單位(命中.group(5), 單位表)
        if not (u1 and u2) or u1[0] != u2[0]:
            return None
        r斜 = 取格(1, '直角斜邊')
        if 命中.group(3):
            取格(3, '直角股計數')
        r股 = 取格(4, '直角股1')
        if not (r斜 and r股):
            return None
        狀態.update({'形': '直角三角形', '維度': u1[0], '預設係': u1[1], '斜邊格': r斜[0], '股1格': r股[0], '各係': {'斜邊': 實係(u1, r斜[2]), '股1': 實係(u2, r股[2])}})
        return 狀態
    if 命中型 == '正方形面積':
        u1 = _查單位(命中.group(2), 單位表)
        if not u1:
            return None
        r面 = 取格(1, '正方形面積')
        if not r面:
            return None
        狀態.update({'形': '正方形', '維度': u1[0], '預設係': u1[1], '面積格': r面[0], '各係': {'面積': 實係(u1, r面[2])}})
        return 狀態
    return None

def 立體幾何句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '立體幾何句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '立體幾何句：含模糊量詞'
    命中型, 命中 = _解析敘述(s, 規)
    if 命中 is None:
        return '立體幾何句：非立體幾何句型'
    現狀 = getattr(讀者, '立體幾何', None)
    if 現狀 is not None:
        if 命中型 == '長方體補邊' and 現狀.get('形') == '長方體':
            b = 規['欄位表'].get(命中.group(1).lower())
            u = _查單位(命中.group(3), 規['單位表'])
            v = _轉正數(命中.group(2))
            if not b or not u or u[0] != 現狀.get('維度') or (v is None) or (f'{b}格' in 現狀):
                return '立體幾何句：長方體補邊無效或重複'
            g = _登數格(讀者.簿, i, 命中.start(2), 命中.group(2), v, f'立體{b}')
            現狀['收編格'].add(g)
            現狀[f'{b}格'] = g
            現狀['各係'][b] = u[1]
            return None
        return '立體幾何句：已存在圖形'
    狀態 = _建狀態(讀者.簿, 命中型, 命中, 規, i if i >= 0 else None, set())
    if 狀態 is None:
        return '立體幾何句：條件無效或維度不符'
    讀者.立體幾何 = 狀態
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
        讀者.立體幾何 = 狀態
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

def 立體幾何問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '立體幾何問：空問句'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '立體幾何問：含模糊量詞'
    問型 = ''
    命中 = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型 = 型
            命中 = m
            break
    if not 問型 or 命中 is None:
        return '立體幾何問：非立體幾何問句'
    狀態 = getattr(讀者, '立體幾何', None)
    if 狀態 is None or (狀態.get('形') == '長方體' and '體積格' in 狀態 and (sum((1 for x in ('長格', '寬格', '高格') if x in 狀態)) < 2)):
        補 = _從主線已登補狀態(讀者, 規)
        if 補 is not None:
            狀態 = 補
    if 狀態 is None:
        return '立體幾何問：無立體幾何狀態'
    各係 = 狀態['各係']
    目標係 = 狀態['預設係']
    if 命中.lastindex and 命中.group(1):
        u問 = _查單位(命中.group(1), 規['單位表'])
        if not u問 or u問[0] != 狀態['維度']:
            return '立體幾何問：問句維度與圖形維度不符'
        目標係 = u問[1]
    elif len(set(各係.values())) > 1:
        return '立體幾何問：輸入混用不同單位且問句未指明輸出單位'
    簿 = 讀者.簿
    收編 = 狀態['收編格']
    _通報未用數格(讀者, 簿, lambda k, c: bool(c.get('格') and c['格'] in 收編), '立體幾何問')
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        for g in 收編:
            未接.discard(g)
    數號 = 狀態['數號']
    形 = 狀態['形']

    def 取目邊(名: str) -> str:
        return _換次方單位格(簿, 讀者.t, 數號, 狀態[f'{名}格'], 各係[名], 目標係, 1)
    if 形 == '長方體':
        if 問型 == '問體積' and '長格' in 狀態 and ('寬格' in 狀態) and ('高格' in 狀態):
            g長, g寬, g高 = (取目邊('長'), 取目邊('寬'), 取目邊('高'))
            底面 = _補量(簿)
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 底面, g長, 數號, '倍', g寬))
            答 = _補量(簿)
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 答, 底面, 數號, '倍', g高))
            簿.問 = 答
            return None
        if 問型 == '問表面積' and '長格' in 狀態 and ('寬格' in 狀態) and ('高格' in 狀態):
            g長, g寬, g高 = (取目邊('長'), 取目邊('寬'), 取目邊('高'))
            面1 = _補量(簿)
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 面1, g長, 數號, '倍', g寬))
            面2 = _補量(簿)
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 面2, g長, 數號, '倍', g高))
            面3 = _補量(簿)
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 面3, g寬, 數號, '倍', g高))
            半表 = _補量(簿)
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 半表, [面1, 面2, 面3]))
            二格 = _常數格(簿, Fraction(2))
            答 = _補量(簿)
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 答, 半表, 數號, '倍', 二格))
            簿.問 = 答
            return None
        if 問型 in ('問長', '問寬', '問高') and '體積格' in 狀態:
            目標 = 問型[1]
            其餘 = [x for x in ('長', '寬', '高') if x != 目標]
            if f'{其餘[0]}格' in 狀態 and f'{其餘[1]}格' in 狀態:
                g體 = _換次方單位格(簿, 讀者.t, 數號, 狀態['體積格'], 各係['體積'], 目標係, 3)
                g1, g2 = (取目邊(其餘[0]), 取目邊(其餘[1]))
                底面 = _補量(簿)
                簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 底面, g1, 數號, '倍', g2))
                答 = _補量(簿)
                簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g體, 答, 數號, '倍', 底面))
                簿.問 = 答
                return None
        return '立體幾何問：長方體條件不足'
    if 形 == '正方體' and '邊格' in 狀態:
        g邊 = 取目邊('邊')
        單面 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 單面, g邊, 數號, '倍', g邊))
        if 問型 == '問體積':
            答 = _補量(簿)
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 答, 單面, 數號, '倍', g邊))
            簿.問 = 答
            return None
        if 問型 == '問表面積':
            六格 = _常數格(簿, Fraction(6))
            答 = _補量(簿)
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 答, 單面, 數號, '倍', 六格))
            簿.問 = 答
            return None
        return '立體幾何問：正方體條件不足'
    if 形 == '梯形':
        二格 = _常數格(簿, Fraction(2))
        if 問型 == '問面積' and '底1格' in 狀態 and ('底2格' in 狀態) and ('高格' in 狀態):
            g1, g2, g高 = (取目邊('底1'), 取目邊('底2'), 取目邊('高'))
            底和 = _補量(簿)
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 底和, [g1, g2]))
            積 = _補量(簿)
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 積, 底和, 數號, '倍', g高))
            答 = _補量(簿)
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 積, 答, 數號, '倍', 二格))
            簿.問 = 答
            return None
        if 問型 == '問高' and '面積格' in 狀態 and ('底1格' in 狀態) and ('底2格' in 狀態):
            g面 = _換次方單位格(簿, 讀者.t, 數號, 狀態['面積格'], 各係['面積'], 目標係, 2)
            g1, g2 = (取目邊('底1'), 取目邊('底2'))
            底和 = _補量(簿)
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 底和, [g1, g2]))
            二面 = _補量(簿)
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 二面, g面, 數號, '倍', 二格))
            答 = _補量(簿)
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 二面, 答, 數號, '倍', 底和))
            簿.問 = 答
            return None
        return '立體幾何問：梯形條件不足'
    if 形 == '平行四邊形':
        if 問型 == '問面積' and '底格' in 狀態 and ('高格' in 狀態):
            g底, g高 = (取目邊('底'), 取目邊('高'))
            答 = _補量(簿)
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 答, g底, 數號, '倍', g高))
            簿.問 = 答
            return None
        return '立體幾何問：平行四邊形條件不足'
    if 形 == '直角三角形':
        if 問型 == '問斜邊' and '股1格' in 狀態 and ('股2格' in 狀態):
            g1, g2 = (取目邊('股1'), 取目邊('股2'))
            方1, 方2, 方斜, 答 = (_補量(簿), _補量(簿), _補量(簿), _補量(簿))
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 方1, g1, 數號, '倍', g1))
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 方2, g2, 數號, '倍', g2))
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 方斜, [方1, 方2]))
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 方斜, 答, 數號, '倍', 答))
            簿.問 = 答
            return None
        if 問型 == '問另一股' and '斜邊格' in 狀態 and ('股1格' in 狀態):
            g斜, g1 = (取目邊('斜邊'), 取目邊('股1'))
            方斜, 方1, 方2, 答 = (_補量(簿), _補量(簿), _補量(簿), _補量(簿))
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 方斜, g斜, 數號, '倍', g斜))
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 方1, g1, 數號, '倍', g1))
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 方斜, [方1, 方2]))
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 方2, 答, 數號, '倍', 答))
            簿.問 = 答
            return None
        return '立體幾何問：直角三角形條件不足'
    if 形 == '正方形' and '面積格' in 狀態:
        g面 = _換次方單位格(簿, 讀者.t, 數號, 狀態['面積格'], 各係['面積'], 目標係, 2)
        g邊 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, g面, g邊, 數號, '倍', g邊))
        if 問型 == '問邊長':
            簿.問 = g邊
            return None
        if 問型 == '問周長':
            四格 = _常數格(簿, Fraction(4))
            答 = _補量(簿)
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 答, g邊, 數號, '倍', 四格))
            簿.問 = 答
            return None
        return '立體幾何問：正方形條件不足'
    return '立體幾何問：未支援圖形'
