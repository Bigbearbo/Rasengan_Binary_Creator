# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '序數比較鏈_主線插槽.jsonl'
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
    序數表: Dict[str, int] = {}
    多詞: set = set()
    少詞: set = set()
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
            elif g == '序數表':
                序數表 = {k.lower(): int(v) for k, v in d.get('對照', {}).items()}
            elif g == '多詞':
                多詞.update((x.lower() for x in d.get('詞', [])))
            elif g == '少詞':
                少詞.update((x.lower() for x in d.get('詞', [])))
            elif g == '敘述式':
                敘述式們.append((d['型'], re.compile(d['正則'])))
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
    _快取規則 = {'模糊式': 模糊式, '序數表': 序數表, '多詞': 多詞, '少詞': 少詞, '敘述式們': 敘述式們, '問殼們': 問殼們}
    return _快取規則

def _幹(詞: str) -> str:
    w = (詞 or '').lower().strip()
    if len(w) > 3 and w.endswith('s'):
        return w[:-1]
    return w

def _登數格(簿: Any, i: int, 位: int, 文: str, 值: Fraction, 角色: str, 收編: set) -> str:
    if i < 0:
        for k, c in 簿.數格.items():
            if k[0] >= 0 and c.get('格') and (c['格'] not in 收編) and (簿.量名.get(c['格']) == 值 or c.get('值') == 值):
                收編.add(c['格'])
                break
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

def _取狀態(讀者: Any) -> Dict[str, Any]:
    狀態 = getattr(讀者, '序數比較鏈', None)
    if 狀態 is None:
        狀態 = {'容器名': '', '物名': '', '宣告數': None, '項格們': {}, '收編格': set(), '已補前句': False}
        讀者.序數比較鏈 = 狀態
    return 狀態

def _掃描補齊全句(讀者: Any, 簿: Any, 狀態: Dict[str, Any], 規: Dict[str, Any], 迄句: Optional[int]=None) -> None:
    序表 = 規['序數表']
    總數式 = next((式 for 型, 式 in 規['敘述式們'] if 型 == '容器總數'), None)
    定值式 = next((式 for 型, 式 in 規['敘述式們'] if 型 == '序數定值'), None)
    比較式 = next((式 for 型, 式 in 規['敘述式們'] if 型 == '序數比較'), None)
    全句 = (getattr(讀者, '句們', None) or [])[:-1]
    目標句 = 全句[:迄句] if 迄句 is not None else 全句
    for s in 目標句:
        st = (s or '').strip()
        if 總數式:
            m0 = 總數式.match(st)
            if m0:
                if 狀態['宣告數'] is None:
                    狀態['宣告數'] = int(m0.group(1))
                if not 狀態['容器名']:
                    狀態['容器名'] = _幹(m0.group(2))
                continue
        if 定值式:
            m1 = 定值式.match(st)
            if m1:
                序 = 序表.get(m1.group(1).lower())
                if 序 and 序 not in 狀態['項格們']:
                    狀態['容器名'] = 狀態['容器名'] or _幹(m1.group(2))
                    狀態['物名'] = 狀態['物名'] or _幹(m1.group(4))
                    格 = _登數格(簿, -1, -1, m1.group(3), Fraction(m1.group(3)), '序數定值', 狀態['收編格'])
                    狀態['項格們'][序] = 格
                continue
        if 比較式:
            m2 = 比較式.match(st)
            if m2:
                序 = 序表.get(m2.group(1).lower())
                基準序 = 序表.get(m2.group(6).lower())
                if 序 and 基準序 and (序 not in 狀態['項格們']) and (基準序 in 狀態['項格們']):
                    狀態['容器名'] = 狀態['容器名'] or _幹(m2.group(2))
                    狀態['物名'] = 狀態['物名'] or _幹(m2.group(5))
                    差格 = _登數格(簿, -1, -1, m2.group(3), Fraction(m2.group(3)), '序數差', 狀態['收編格'])
                    方向詞 = m2.group(4).lower()
                    基格 = 狀態['項格們'][基準序]
                    新格 = _補量(簿)
                    if 方向詞 in 規['多詞']:
                        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 新格, [基格, 差格]))
                    elif 方向詞 in 規['少詞']:
                        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 基格, [新格, 差格]))
                    else:
                        continue
                    狀態['項格們'][序] = 新格

def 序數比較句(讀者: Any, i: int, s: str) -> Optional[str]:
    if hasattr(讀者, '見') and isinstance(讀者.見, set):

        class _淨見集(set):

            def add(self, elem):
                if isinstance(elem, tuple) and len(elem) >= 2 and (elem[0] is None or elem[1] is None):
                    return
                super().add(elem)
        讀者.見 = _淨見集(((p, x) for p, x in 讀者.見 if p is not None and x is not None))
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '序數比較句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '序數比較句：含模糊量詞'
    命中型, 命中 = ('', None)
    for 型, 式 in 規['敘述式們']:
        if 型 == '容器總數':
            continue
        m = 式.match(s.strip())
        if m:
            命中型, 命中 = (型, m)
            break
    if 命中 is None:
        return '序數比較句：非序數比較句型'
    簿 = 讀者.簿
    狀態 = _取狀態(讀者)
    if not 狀態['已補前句']:
        狀態['已補前句'] = True
        _掃描補齊全句(讀者, 簿, 狀態, 規, i)
    序表 = 規['序數表']
    if 命中型 == '序數定值':
        序 = 序表.get(命中.group(1).lower())
        if not 序 or 序 in 狀態['項格們']:
            return '序數比較句：序數無效或重複'
        狀態['容器名'] = 狀態['容器名'] or _幹(命中.group(2))
        狀態['物名'] = 狀態['物名'] or _幹(命中.group(4))
        格 = _登數格(簿, i, 命中.start(3), 命中.group(3), Fraction(命中.group(3)), '序數定值', 狀態['收編格'])
        狀態['項格們'][序] = 格
        return None
    if 命中型 == '序數比較':
        序 = 序表.get(命中.group(1).lower())
        基準序 = 序表.get(命中.group(6).lower())
        if not 序 or not 基準序 or 序 in 狀態['項格們'] or (基準序 not in 狀態['項格們']):
            return '序數比較句：比較基準序數不存在或重複'
        狀態['容器名'] = 狀態['容器名'] or _幹(命中.group(2))
        狀態['物名'] = 狀態['物名'] or _幹(命中.group(5))
        差格 = _登數格(簿, i, 命中.start(3), 命中.group(3), Fraction(命中.group(3)), '序數差', 狀態['收編格'])
        方向詞 = 命中.group(4).lower()
        基格 = 狀態['項格們'][基準序]
        新格 = _補量(簿)
        if 方向詞 in 規['多詞']:
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 新格, [基格, 差格]))
        elif 方向詞 in 規['少詞']:
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 基格, [新格, 差格]))
        else:
            return '序數比較句：比較方向不明'
        狀態['項格們'][序] = 新格
        if hasattr(讀者, '未接'):
            讀者.未接.add(差格)
        return None
    return '序數比較句：未支援句型'

def 序數比較問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '序數比較問：空問句'
    狀態 = getattr(讀者, '序數比較鏈', None)
    if 狀態 is None:
        狀態 = _取狀態(讀者)
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '序數比較問：含模糊量詞'
    問型, 命中 = ('', None)
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型, 命中 = (型, m)
            break
    if not 問型 or 命中 is None:
        return '序數比較問：非序數鏈問句'
    簿 = 讀者.簿
    _掃描補齊全句(讀者, 簿, 狀態, 規)
    if len(狀態['項格們']) < 2:
        return '序數比較問：序數項不足'
    問物 = _幹(命中.group(1))
    if 狀態['物名'] and 問物 != 狀態['物名']:
        return '序數比較問：問句物品不符'
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        for g in 狀態['收編格']:
            未接.discard(g)
    通報 = getattr(簿, '通報', None)
    if not isinstance(通報, list):
        通報 = []
        簿.通報 = 通報
    for k, c in 簿.數格.items():
        if k[0] >= 0 and c.get('格') and (c['格'] not in 狀態['收編格']):
            文 = c.get('文') or str(c.get('值', ''))
            通報.append(f'【未用數格通報】序數比較問：第 {k[0] + 1} 句數字 {文} 未參與計算，已通報略過')
            if isinstance(未接, set):
                未接.discard(c['格'])
    if isinstance(getattr(簿, '人', None), dict):
        簿.人.pop(None, None)
    for f in list(簿.事實):
        if isinstance(f, tuple) and f[0] != '加總':
            簿.事實.remove(f)
    if 問型 == '問全部合計':
        if 狀態['宣告數'] is not None and len(狀態['項格們']) != 狀態['宣告數']:
            return '序數比較問：已讀序數項數與容器總數不符'
        格們 = [狀態['項格們'][k] for k in sorted(狀態['項格們'])]
        累計 = 格們[0]
        for g in 格們[1:]:
            新 = _補量(簿)
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 新, [累計, g]))
            累計 = 新
        if hasattr(簿, '人') and isinstance(簿.人, dict):
            簿.人.pop(None, None)
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        簿.問 = 累計
        return None
    if 問型 == '問指定序數':
        目標序 = 規['序數表'].get(命中.group(2).lower())
        if not 目標序 or 目標序 not in 狀態['項格們']:
            return '序數比較問：目標序數不存在'
        if hasattr(簿, '人') and isinstance(簿.人, dict):
            簿.人.pop(None, None)
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        簿.問 = 狀態['項格們'][目標序]
        return None
    return '序數比較問：未支援問型'
