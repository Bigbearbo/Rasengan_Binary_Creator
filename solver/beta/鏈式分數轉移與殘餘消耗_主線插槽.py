# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '鏈式分數轉移與殘餘消耗_主線插槽.jsonl'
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
    模糊式 = 結構式 = 起始式 = 消耗式 = 轉移式 = 問剩式 = 問得式 = 所收式 = None
    錢集: set = set()
    代名集: set = set()
    with 徑.open('r', encoding='utf-8') as f:
        for 行 in f:
            行 = 行.strip()
            if not 行:
                continue
            d = json.loads(行)
            g = d.get('組別')
            if g == '模糊量詞':
                模糊式 = re.compile(d['正則'])
            elif g == '結構詞規則':
                結構式 = re.compile(d['正則'])
            elif g == '起始持有句':
                起始式 = re.compile(d['正則'])
            elif g == '消耗分數句':
                消耗式 = re.compile(d['正則'])
            elif g == '轉移分數句':
                轉移式 = re.compile(d['正則'])
            elif g == '問某人剩餘':
                問剩式 = re.compile(d['正則'])
            elif g == '問某人得到':
                問得式 = re.compile(d['正則'])
            elif g == '所收指代式':
                所收式 = re.compile(d['正則'])
            elif g == '錢類同義詞':
                錢集.update((w.lower() for w in d.get('詞', [])))
            elif g == '人代名':
                代名集.update((w.lower() for w in d.get('詞', [])))
    _快取規則 = {'模糊式': 模糊式, '結構式': 結構式, '起始式': 起始式, '消耗式': 消耗式, '轉移式': 轉移式, '問剩式': 問剩式, '問得式': 問得式, '所收式': 所收式, '錢集': 錢集, '代名集': 代名集}
    return _快取規則

def _剝結構詞(s: str, 規: Dict[str, Any]) -> str:
    餘 = (s or '').strip()
    式 = 規.get('結構式')
    while 式:
        m = 式.match(餘)
        if not m:
            break
        餘 = 餘[m.end():].strip()
    return 餘

def _詞幹(w: str) -> str:
    低 = (w or '').strip().lower()
    if len(低) > 3 and (低.endswith('es') and len(低) > 3 and (低[-3] == 'i')):
        return 低[:-3] + 'y'
    if len(低) > 2 and 低.endswith('s') and (not 低.endswith('ss')):
        return 低[:-1]
    return 低

def _同物(a: str, b: str, 規: Dict[str, Any]) -> bool:
    la, lb = (a.lower(), b.lower())
    if _詞幹(la) == _詞幹(lb):
        return True
    if la in 規['錢集'] and lb in 規['錢集']:
        return True
    return False

def _解析整題(句們: List[str], 規: Dict[str, Any]) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    if len(句們) < 2:
        return (None, '鏈分：句數不足')
    s0 = _剝結構詞(句們[0], 規)
    m0 = 規['起始式'].match(s0)
    if not m0:
        return (None, '鏈分：首句非起始持有句')
    起主 = m0.group(1)
    起值 = Fraction(int(m0.group(2)))
    物名 = m0.group(3).lower()
    動作們: List[Dict[str, Any]] = []
    現主 = 起主
    for 原句 in 句們[1:]:
        s = _剝結構詞(原句, 規)
        m轉 = 規['轉移式'].match(s)
        if m轉:
            主文 = m轉.group(1)
            分子, 分母 = (int(m轉.group(2)), int(m轉.group(3)))
            收主 = m轉.group(4)
            if 分母 <= 0 or 分子 <= 0 or 分子 >= 分母:
                return (None, '鏈分：分數不在 (0, 1) 區間')
            發主 = 現主 if 主文.lower() in 規['代名集'] else 主文
            if 發主.lower() == 收主.lower():
                return (None, '鏈分：發送與接收為同一人')
            動作們.append({'型': '轉移', '發': 發主, '收': 收主, '分': Fraction(分子, 分母), '依所收': bool(規['所收式'] and 規['所收式'].search(s))})
            現主 = 發主
            continue
        m消 = 規['消耗式'].match(s)
        if m消:
            主文 = m消.group(1)
            分子, 分母 = (int(m消.group(2)), int(m消.group(3)))
            if 分母 <= 0 or 分子 <= 0 or 分子 >= 分母:
                return (None, '鏈分：分數不在 (0, 1) 區間')
            發主 = 現主 if 主文.lower() in 規['代名集'] else 主文
            動作們.append({'型': '消耗', '發': 發主, '分': Fraction(分子, 分母)})
            現主 = 發主
            continue
        return (None, '鏈分：含非分數消耗或轉移句')
    if not 動作們:
        return (None, '鏈分：無分數動作')
    return ({'起主': 起主, '起值': 起值, '物名': 物名, '動作們': 動作們}, None)

def _登本句數格(簿: Any, i: int, s: str, 角色: str) -> None:
    try:
        import 每句出事實 as _M
        _項們 = [(x[0], x[2], x[3]) for x in _M._數們(s)]
    except Exception:
        _項們 = [(m.start(), Fraction(int(m.group(0))), m.group(0)) for m in re.finditer('\\d+', s)]
    for 位, 值, 文 in _項們:
        鍵 = (i, 位)
        if 鍵 in 簿.數格:
            continue
        名 = 簿.新量名('q')
        簿.量名[名] = 值
        簿.數格[鍵] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}

def 鏈分句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '鏈分句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '鏈分句：含模糊詞'
    句們 = list(getattr(讀者, '句們', None) or [])
    if len(句們) < 3:
        return '鏈分句：句數不足'
    模型, 錯 = _解析整題(句們[:-1], 規)
    if 錯 is not None or 模型 is None:
        return 錯 or '鏈分句：非鏈式分數結構'
    _登本句數格(讀者.簿, i, s, '鏈分數')
    return None

def 鏈分問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '鏈分問：空問句'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '鏈分問：含模糊詞'
    句們 = list(getattr(讀者, '句們', None) or [])
    if len(句們) < 3:
        return '鏈分問：句數不足'
    模型, 錯 = _解析整題(句們[:-1], 規)
    if 錯 is not None or 模型 is None:
        return 錯 or '鏈分問：無法解析分數鏈'
    問淨 = 問句.strip()
    問型 = ''
    問物 = ''
    問主 = ''
    m剩 = 規['問剩式'].match(問淨)
    if m剩:
        問型 = '剩餘'
        問物 = m剩.group(1).lower()
        問主 = m剩.group(2)
    else:
        m得 = 規['問得式'].match(問淨)
        if m得:
            問型 = '得到'
            問物 = m得.group(1).lower()
            問主 = m得.group(2)
    if not 問型:
        return '鏈分問：非分數剩餘或所得問句'
    if not _同物(問物, 模型['物名'], 規):
        return '鏈分問：問句物名不符'
    if 問主.lower() in 規['代名集']:
        問主 = 模型['起主']
    簿 = 讀者.簿
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        未接.clear()
    簿.事實.clear()
    簿.量名.clear()
    簿.行角色.clear()
    數號 = 簿.物號('數')
    簿.物註[數號] = '可分'
    物號 = 簿.物號(_詞幹(模型['物名']))
    簿.物註[物號] = '可分'
    起人號 = 簿.人號(模型['起主'])
    起量格 = 簿.新量名('q')
    簿.量名[起量格] = 模型['起值']
    拍 = 0
    簿.事實.append(('量', 'S0.1', 拍, 起人號, 物號, 起量格))
    簿.行角色['S0.1'] = '起始持有量'
    最新持有格: Dict[str, str] = {模型['起主'].lower(): 起量格}
    最新所收格: Dict[str, str] = {}
    for 步 in 模型['動作們']:
        拍 += 1
        if 步['型'] == '消耗':
            人號 = 簿.人號(步['發'])
            編 = f'S{拍}.{len(簿.事實) + 1}'
            簿.事實.append(('取分', 編, 拍, 人號, '外', 物號, 步['分']))
            簿.行角色[編] = '殘餘比例消耗'
        elif 步['型'] == '轉移':
            發鍵 = 步['發'].lower()
            收鍵 = 步['收'].lower()
            發號 = 簿.人號(步['發'])
            收號 = 簿.人號(步['收'])
            基準格 = 最新所收格.get(發鍵) if 步['依所收'] else 最新持有格.get(發鍵)
            if 基準格 is None:
                return '鏈分問：找不到轉移基準量'
            分格 = 簿.新量名('q')
            簿.量名[分格] = 步['分']
            轉量格 = 簿.新量名('q')
            簿.量名[轉量格] = None
            編比 = f'S{拍}.{len(簿.事實) + 1}'
            簿.事實.append(('比較', 編比, 拍, 轉量格, 基準格, 數號, '倍', 分格))
            簿.行角色[編比] = '依比例計算轉移量'
            編移 = f'S{拍}.{len(簿.事實) + 1}'
            簿.事實.append(('移轉', 編移, 拍, 發號, 收號, 物號, 轉量格))
            簿.行角色[編移] = '鏈式人物移轉'
            最新所收格[收鍵] = 轉量格
            最新持有格[收鍵] = 轉量格
    讀者.t = 拍
    問鍵 = 問主.lower()
    if 問型 == '得到' and 問鍵 in 最新所收格:
        簿.問 = 最新所收格[問鍵]
        return None
    目標人號 = 簿.人號(問主)
    簿.問 = f'{目標人號}.{物號}'
    return None
