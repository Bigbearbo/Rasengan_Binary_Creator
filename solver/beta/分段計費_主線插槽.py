# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '分段計費_主線插槽.jsonl'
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

def _查單位(字: str, 單位表: Dict[str, Tuple[str, Fraction]]) -> Optional[Tuple[str, Fraction]]:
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

def _轉成計價單位格(簿: Any, t: int, 數號: str, 原格: str, 原係: Fraction, 目係: Fraction) -> str:
    if 原係 == 目係:
        return 原格
    原係格 = _常數格(簿, 原係)
    目係格 = _常數格(簿, 目係)
    基格 = _補量(簿)
    簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', t, 基格, 原格, 數號, '倍', 原係格))
    目格 = _補量(簿)
    簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', t, 基格, 目格, 數號, '倍', 目係格))
    return 目格

def _原文有費率結構(原文: str, 規: Dict[str, Any]) -> bool:
    for 句 in re.split('(?<=[.?!])\\s+', 原文):
        j = 句.strip()
        for 型, 式 in 規['敘述式們']:
            if 型 in ('首段加價句', '基本加率句') and 式.match(j):
                return True
    return False

def _解析句(s: str, 規: Dict[str, Any]) -> Tuple[str, Optional[re.Match]]:
    for 型, 式 in 規['敘述式們']:
        m = 式.match(s.strip())
        if m:
            return (型, m)
    return ('', None)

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

def _新狀態(簿: Any) -> Dict[str, Any]:
    數號 = 簿.物號('數')
    簿.物註[數號] = '可分'
    return {'數號': 數號, '型': None, '維度': None, '計價係': None, '起費格': None, '起費值': None, '首量格': None, '首量值': None, '首量係': None, '單價格': None, '單價值': None, '用量格': None, '用量值': None, '用量維': None, '用量係': None, '總費格': None, '總費值': None, '收編格': set()}

def _從主線已登補狀態(讀者: Any, 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    原文 = getattr(讀者, '原文', '') or ''
    if not 原文 or (規['模糊式'] and 規['模糊式'].search(原文)):
        return None
    if not _原文有費率結構(原文, 規):
        return None
    簿 = 讀者.簿
    單位表 = 規['單位表']
    狀態 = getattr(讀者, '分段計費', None) or _新狀態(簿)
    已用 = set(狀態['收編格'])
    句們 = [j.strip() for j in re.split('(?<=[.?!])\\s+', 原文) if j.strip()]
    for 句 in 句們:
        if any((式.match(句) for _, 式 in 規['問殼們'])):
            continue
        命中型, 命中 = _解析句(句, 規)
        if 命中 is None:
            if getattr(讀者, '時間區間', None) is not None:
                continue
            if 規['數值式'] and 規['數值式'].search(句):
                return None
            continue
        if 命中型 == '首段加價句' and 狀態['型'] is None:
            v起 = _轉正數(命中.group(1))
            v首 = _轉正數(命中.group(2)) if 命中.group(2) else Fraction(1)
            u1 = _查單位(命中.group(3), 單位表)
            v單 = _轉正數(命中.group(4))
            u2 = _查單位(命中.group(5), 單位表)
            if v起 is None or v首 is None or v單 is None or (not u1) or (not u2) or (u1[0] != u2[0]):
                return None
            g起 = _找已登格(簿, v起, 已用)
            if not g起:
                return None
            已用.add(g起)
            if 命中.group(2):
                g首 = _找已登格(簿, v首, 已用)
                if not g首:
                    return None
                已用.add(g首)
            else:
                g首 = _常數格(簿, Fraction(1))
            g單 = _找已登格(簿, v單, 已用)
            if not g單:
                return None
            已用.add(g單)
            狀態.update({'型': '首段加價', '維度': u2[0], '計價係': u2[1], '起費格': g起, '起費值': v起, '首量格': g首, '首量值': v首, '首量係': u1[1], '單價格': g單, '單價值': v單})
        elif 命中型 == '基本加率句' and 狀態['型'] is None:
            v起 = _轉正數(命中.group(1))
            v單 = _轉正數(命中.group(2))
            u1 = _查單位(命中.group(3), 單位表)
            if v起 is None or v單 is None or (not u1):
                return None
            g起 = _找已登格(簿, v起, 已用)
            if not g起:
                return None
            已用.add(g起)
            g單 = _找已登格(簿, v單, 已用)
            if not g單:
                return None
            已用.add(g單)
            狀態.update({'型': '基本加率', '維度': u1[0], '計價係': u1[1], '起費格': g起, '起費值': v起, '單價格': g單, '單價值': v單})
        elif 命中型 == '用量句' and 狀態['用量格'] is None:
            v量 = _轉正數(命中.group(1))
            u量 = _查單位(命中.group(2), 單位表)
            if v量 is None or not u量:
                return None
            g量 = _找已登格(簿, v量, 已用)
            if not g量:
                return None
            已用.add(g量)
            狀態.update({'用量格': g量, '用量值': v量, '用量維': u量[0], '用量係': u量[1]})
        elif 命中型 == '總費句' and 狀態['總費格'] is None:
            v總 = _轉正數(命中.group(1))
            if v總 is None:
                return None
            g總 = _找已登格(簿, v總, 已用)
            if not g總:
                return None
            已用.add(g總)
            狀態.update({'總費格': g總, '總費值': v總})
    狀態['收編格'] = 已用
    if 狀態['型'] is None:
        return None
    讀者.分段計費 = 狀態
    return 狀態

def 分段計費句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '分段計費句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '分段計費句：含模糊量詞'
    if not _原文有費率結構(原文, 規):
        return '分段計費句：非分段計費題'
    命中型, 命中 = _解析句(s, 規)
    if 命中 is None:
        return '分段計費句：非分段計費句型'
    簿 = 讀者.簿
    狀態 = getattr(讀者, '分段計費', None) or _新狀態(簿)
    單位表 = 規['單位表']
    if 命中型 == '首段加價句':
        v起 = _轉正數(命中.group(1))
        v首 = _轉正數(命中.group(2)) if 命中.group(2) else Fraction(1)
        u1 = _查單位(命中.group(3), 單位表)
        v單 = _轉正數(命中.group(4))
        u2 = _查單位(命中.group(5), 單位表)
        if v起 is None or v首 is None or v單 is None or (not u1) or (not u2) or (u1[0] != u2[0]):
            return '分段計費句：首段計費數值或單位維度無效'
        狀態['型'] = '首段加價'
        狀態['維度'] = u2[0]
        狀態['計價係'] = u2[1]
        g起 = _登數格(簿, i, 命中.start(1), 命中.group(1), v起, '分段起費')
        g單 = _登數格(簿, i, 命中.start(4), 命中.group(4), v單, '分段單價')
        狀態['收編格'].update({g起, g單})
        if 命中.group(2):
            g首 = _登數格(簿, i, 命中.start(2), 命中.group(2), v首, '分段首量')
            狀態['收編格'].add(g首)
        else:
            g首 = _常數格(簿, Fraction(1))
        狀態.update({'起費格': g起, '起費值': v起, '首量格': g首, '首量值': v首, '首量係': u1[1], '單價格': g單, '單價值': v單})
        讀者.分段計費 = 狀態
        return None
    if 命中型 == '基本加率句':
        v起 = _轉正數(命中.group(1))
        v單 = _轉正數(命中.group(2))
        u1 = _查單位(命中.group(3), 單位表)
        if v起 is None or v單 is None or (not u1):
            return '分段計費句：基本加率數值或單位無效'
        狀態['型'] = '基本加率'
        狀態['維度'] = u1[0]
        狀態['計價係'] = u1[1]
        g起 = _登數格(簿, i, 命中.start(1), 命中.group(1), v起, '分段起費')
        g單 = _登數格(簿, i, 命中.start(2), 命中.group(2), v單, '分段單價')
        狀態['收編格'].update({g起, g單})
        狀態.update({'起費格': g起, '起費值': v起, '單價格': g單, '單價值': v單})
        讀者.分段計費 = 狀態
        return None
    if 命中型 == '用量句':
        v量 = _轉正數(命中.group(1))
        u量 = _查單位(命中.group(2), 單位表)
        if v量 is None or not u量:
            return '分段計費句：用量無效'
        g量 = _登數格(簿, i, 命中.start(1), 命中.group(1), v量, '分段用量')
        狀態['收編格'].add(g量)
        狀態.update({'用量格': g量, '用量值': v量, '用量維': u量[0], '用量係': u量[1]})
        讀者.分段計費 = 狀態
        return None
    if 命中型 == '總費句':
        v總 = _轉正數(命中.group(1))
        if v總 is None:
            return '分段計費句：總費無效'
        g總 = _登數格(簿, i, 命中.start(1), 命中.group(1), v總, '分段總費')
        狀態['收編格'].add(g總)
        狀態.update({'總費格': g總, '總費值': v總})
        讀者.分段計費 = 狀態
        return None
    return '分段計費句：未支援句型'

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

def 分段計費問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '分段計費問：空問句'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '分段計費問：含模糊量詞'
    狀態 = getattr(讀者, '分段計費', None)
    if 狀態 is None or 狀態.get('型') is None or (狀態.get('用量格') is None and 狀態.get('總費格') is None):
        補 = _從主線已登補狀態(讀者, 規)
        if 補 is not None:
            狀態 = 補
    if 狀態 is None or 狀態.get('型') not in ('首段加價', '基本加率'):
        return '分段計費問：無分段計費狀態'
    問型 = ''
    命中 = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型 = 型
            命中 = m
            break
    if not 問型 or 命中 is None:
        return '分段計費問：非分段計費問句'
    簿 = 讀者.簿
    單位表 = 規['單位表']
    數號 = 狀態['數號']
    收編 = 狀態['收編格']
    目標問係: Optional[Fraction] = None
    if 問型 == '問費含用量':
        v量 = _轉正數(命中.group(1))
        u量 = _查單位(命中.group(2), 單位表)
        if v量 is None or not u量:
            return '分段計費問：問句用量無效'
        g量 = _登數格(簿, -1, 命中.start(1), 命中.group(1), v量, '分段用量')
        狀態.update({'用量格': g量, '用量值': v量, '用量維': u量[0], '用量係': u量[1]})
    elif 問型 == '問量含總費':
        v總 = _轉正數(命中.group(1))
        u問 = _查單位(命中.group(2), 單位表)
        if v總 is None or not u問 or u問[0] != 狀態['維度']:
            return '分段計費問：問句總費或維度不符'
        目標問係 = u問[1]
        g總 = _登數格(簿, -1, 命中.start(1), 命中.group(1), v總, '分段總費')
        狀態.update({'總費格': g總, '總費值': v總})
    elif 問型 == '問量無費':
        u問 = _查單位(命中.group(1), 單位表)
        if not u問 or u問[0] != 狀態['維度']:
            return '分段計費問：問句維度與費率維度不符'
        目標問係 = u問[1]
        if 狀態['總費格'] is None:
            for 句 in re.split('(?<=[.?!])\\s+', 原文):
                for 型2, 式2 in 規['問殼們']:
                    if 型2 == '問量含總費':
                        m2 = 式2.match(句.strip())
                        if m2:
                            v總 = _轉正數(m2.group(1))
                            if v總 is not None:
                                g總 = _找已登格(簿, v總, 收編)
                                if g總:
                                    收編.add(g總)
                                    狀態.update({'總費格': g總, '總費值': v總})
                            break
    if 問型 == '問費無量' and 狀態['用量格'] is None:
        時狀 = getattr(讀者, '時間區間', None)
        if 時狀 is None and 原文:
            主線模組 = sys.modules.get('每句出事實')
            句讀者們 = 主線模組._句讀者們() if 主線模組 and hasattr(主線模組, '_句讀者們') else []
            for 句 in [j.strip() for j in re.split('(?<=[.?!])\\s+', 原文) if j.strip()][:-1]:
                for _名, 函 in 句讀者們:
                    if 函 is 分段計費句:
                        continue
                    try:
                        函(讀者, -1, 句)
                    except Exception:
                        pass
                時狀 = getattr(讀者, '時間區間', None)
                if 時狀 is not None and 時狀.get('時長分格') is not None:
                    break
        if 時狀 is not None and 時狀.get('時長分格') is not None and (時狀.get('時長分值') is not None):
            狀態.update({'用量格': 時狀['時長分格'], '用量值': 時狀['時長分值'], '用量維': '時', '用量係': Fraction(60)})
            收編.update(時狀.get('收編格', set()))
    _通報未用數格(讀者, 簿, lambda k, c: bool(c.get('格') and c['格'] in 收編), '分段計費問')
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        for g in 收編:
            未接.discard(g)
        for f in list(簿.事實):
            if isinstance(f, tuple) and len(f) >= 5 and (f[0] == '率') and (f[3] in 收編 or f[4] in 收編):
                未接.discard(f[3])
                未接.discard(f[4])
                簿.事實.remove(f)
    計價係 = 狀態['計價係']
    if 問型 in ('問費含用量', '問費無量'):
        if 狀態['用量格'] is None or 狀態['用量值'] is None:
            return '分段計費問：缺用量'
        if 狀態['用量維'] != 狀態['維度']:
            return '分段計費問：跨維度單位不可換算'
        計價用量格 = _轉成計價單位格(簿, 讀者.t, 數號, 狀態['用量格'], 狀態['用量係'], 計價係)
        if 狀態['型'] == '基本加率':
            變費 = _補量(簿)
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 變費, 計價用量格, 數號, '倍', 狀態['單價格']))
            答 = _補量(簿)
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 答, [狀態['起費格'], 變費]))
            簿.問 = 答
            return None
        計價首量格 = _轉成計價單位格(簿, 讀者.t, 數號, 狀態['首量格'], 狀態['首量係'], 計價係)
        if 狀態['用量值'] * 狀態['用量係'] <= 狀態['首量值'] * 狀態['首量係']:
            簿.問 = 狀態['起費格']
            return None
        超量 = _補量(簿)
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 計價用量格, [計價首量格, 超量]))
        超費 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 超費, 超量, 數號, '倍', 狀態['單價格']))
        答 = _補量(簿)
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 答, [狀態['起費格'], 超費]))
        簿.問 = 答
        return None
    if 問型 in ('問量含總費', '問量無費'):
        if 狀態['總費格'] is None or 狀態['總費值'] is None or 目標問係 is None:
            return '分段計費問：缺總費'
        if 狀態['總費值'] < 狀態['起費值']:
            return '分段計費問：總費小於起跳費'
        if 狀態['型'] == '基本加率':
            if 狀態['總費值'] == 狀態['起費值']:
                return '分段計費問：總費等於基本費致用量為零'
            變費 = _補量(簿)
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 狀態['總費格'], [狀態['起費格'], 變費]))
            計價答 = _補量(簿)
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 變費, 計價答, 數號, '倍', 狀態['單價格']))
            簿.問 = _轉成計價單位格(簿, 讀者.t, 數號, 計價答, 計價係, 目標問係)
            return None
        計價首量格 = _轉成計價單位格(簿, 讀者.t, 數號, 狀態['首量格'], 狀態['首量係'], 計價係)
        if 狀態['總費值'] == 狀態['起費值']:
            if 狀態['首量值'] == Fraction(1) and 狀態['首量係'] == 計價係:
                簿.問 = _轉成計價單位格(簿, 讀者.t, 數號, 計價首量格, 計價係, 目標問係)
                return None
            return '分段計費問：首段門檻大於1且總費恰為起跳費，用量不可唯一判定'
        超費 = _補量(簿)
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 狀態['總費格'], [狀態['起費格'], 超費]))
        超量 = _補量(簿)
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 超費, 超量, 數號, '倍', 狀態['單價格']))
        計價答 = _補量(簿)
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 計價答, [計價首量格, 超量]))
        簿.問 = _轉成計價單位格(簿, 讀者.t, 數號, 計價答, 計價係, 目標問係)
        return None
    return '分段計費問：未支援問型'
