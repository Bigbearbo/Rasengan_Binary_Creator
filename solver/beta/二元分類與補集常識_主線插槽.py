# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '二元分類與補集常識_主線插槽.jsonl'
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
    結構式 = None
    總量式 = None
    子類式 = None
    干擾式 = None
    問補否式 = None
    問反子式 = None
    問反謂式 = None
    問單反式 = None
    反義圖: Dict[str, set] = {}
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
            elif g == '總量句':
                總量式 = re.compile(d['正則'])
            elif g == '子類句':
                子類式 = re.compile(d['正則'])
            elif g == '正交干擾句':
                干擾式 = re.compile(d['正則'])
            elif g == '問補集否定':
                問補否式 = re.compile(d['正則'])
            elif g == '問反義子類':
                問反子式 = re.compile(d['正則'])
            elif g == '問反義謂語':
                問反謂式 = re.compile(d['正則'])
            elif g == '問單詞反義':
                問單反式 = re.compile(d['正則'])
            elif g == '二元反義對':
                for a, b in d.get('對', []):
                    la, lb = (a.lower(), b.lower())
                    反義圖.setdefault(la, set()).add(lb)
                    反義圖.setdefault(lb, set()).add(la)
    _快取規則 = {'模糊式': 模糊式, '結構式': 結構式, '總量式': 總量式, '子類式': 子類式, '干擾式': 干擾式, '問補否式': 問補否式, '問反子式': 問反子式, '問反謂式': 問反謂式, '問單反式': 問單反式, '反義圖': 反義圖}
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
    if len(低) > 2 and 低.endswith('es') and (低[-3] in ('s', 'x', 'z') or 低[-4:-2] in ('ch', 'sh')):
        return 低[:-2]
    if len(低) > 2 and 低.endswith('s') and (not 低.endswith('ss')):
        return 低[:-1]
    return 低

def _記通報(簿: Any, 訊: str) -> None:
    清單 = getattr(簿, '通報', None)
    if not isinstance(清單, list):
        清單 = []
        簿.通報 = 清單
    if 訊 not in 清單:
        清單.append(訊)

def _解析全題(句們: List[str], 規: Dict[str, Any]) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    總量 = None
    總物 = ''
    子類量 = None
    子類詞 = ''
    正交數們: List[Tuple[str, str]] = []
    for 原句 in 句們:
        s = _剝結構詞(原句, 規)
        if not s:
            return (None, '二元分類：空句')
        m總 = 規['總量式'].match(s)
        if m總:
            if 總量 is not None:
                return (None, '二元分類：重複總量句')
            總量 = Fraction(int(m總.group(1)))
            總物 = _詞幹(m總.group(2))
            continue
        m子 = 規['子類式'].match(s)
        if m子:
            if 子類量 is not None:
                return (None, '二元分類：重複子類句')
            顯物 = m子.group(2)
            if 顯物 and 總物 and (_詞幹(顯物) != 總物):
                return (None, '二元分類：子類物名與總量物名不符')
            子類量 = Fraction(int(m子.group(1)))
            子類詞 = m子.group(3).lower()
            continue
        m干 = 規['干擾式'].match(s)
        if m干:
            干物 = _詞幹(m干.group(2))
            if 總物 and 干物 != 總物:
                return (None, '二元分類：干擾句物名與總量不符')
            正交數們.append((m干.group(1), s))
            continue
        return (None, '二元分類：含未辨識敘述句')
    if 總量 is None or 子類量 is None or (not 總物) or (not 子類詞):
        return (None, '二元分類：缺少總量或子類資訊')
    if 子類量 > 總量:
        return (None, '二元分類：子類量大於總量（物理矛盾）')
    return ({'總量': 總量, '總物': 總物, '子類量': 子類量, '子類詞': 子類詞, '正交數們': 正交數們}, None)

def _登本句數格(簿: Any, i: int, s: str, 角色: str) -> None:
    for m in re.finditer('\\d+', s):
        鍵 = (i, m.start())
        if 鍵 in 簿.數格:
            continue
        名 = 簿.新量名('q')
        值 = Fraction(int(m.group(0)))
        簿.量名[名] = 值
        簿.數格[鍵] = {'格': 名, '值': 值, '文': m.group(0), '主': '', '物': '數', '角色': 角色}

def 二元分類句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '二元分類句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '二元分類句：含模糊或比較詞'
    淨 = _剝結構詞(s, 規)
    if not (規['子類式'].match(淨) or 規['干擾式'].match(淨) or 規['總量式'].match(淨)):
        return '二元分類句：非分類相關句'
    句們 = list(getattr(讀者, '句們', None) or [])
    if len(句們) < 3:
        return '二元分類句：句數不足'
    模型, 錯 = _解析全題(句們[:-1], 規)
    if 錯 is not None or 模型 is None:
        return 錯 or '二元分類句：全題非二元分類結構'
    _登本句數格(讀者.簿, i, s, '二元分類數')
    return None

def 二元分類問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '二元分類問：空問句'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '二元分類問：含模糊或比較詞'
    句們 = list(getattr(讀者, '句們', None) or [])
    if len(句們) < 3:
        return '二元分類問：缺少敘述句'
    模型, 錯 = _解析全題(句們[:-1], 規)
    if 錯 is not None or 模型 is None:
        return 錯 or '二元分類問：無法建立分類模型'
    問淨 = 問句.strip()
    問物 = ''
    是補集 = False
    m否 = 規['問補否式'].match(問淨)
    if m否:
        問物 = _詞幹(m否.group(1))
        問類 = m否.group(2).lower()
        if _詞幹(問類) == _詞幹(模型['子類詞']) or 問類 == 模型['子類詞']:
            是補集 = True
    if not 是補集:
        m反子 = 規['問反子式'].match(問淨)
        if m反子:
            問類 = m反子.group(1).lower()
            問物 = _詞幹(m反子.group(2))
            if 問類 in 規['反義圖'].get(模型['子類詞'], set()):
                是補集 = True
    if not 是補集:
        m反謂 = 規['問反謂式'].match(問淨)
        if m反謂:
            問物 = _詞幹(m反謂.group(1))
            問類 = m反謂.group(2).lower()
            if 問類 in 規['反義圖'].get(模型['子類詞'], set()):
                是補集 = True
    if not 是補集 and 規.get('問單反式'):
        m單 = 規['問單反式'].match(問淨)
        if m單:
            問類 = m單.group(1).lower()
            if 問類 in 規['反義圖'].get(模型['子類詞'], set()):
                是補集 = True
                問物 = 模型['總物']
    if not 是補集 or 問物 != 模型['總物']:
        return '二元分類問：問句非對應補集或反義子類'
    簿 = 讀者.簿
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        未接.clear()
    for 數文, 句文 in 模型['正交數們']:
        _記通報(簿, f'【正交屬性干擾通報】二元分類：獨立屬性句（數 {數文}）不參與補集扣減')
    總格 = 簿.新量名('q')
    簿.量名[總格] = 模型['總量']
    子格 = 簿.新量名('q')
    簿.量名[子格] = 模型['子類量']
    補格 = 簿.新量名('q')
    簿.量名[補格] = None
    編 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, getattr(讀者, 't', 0), 總格, [子格, 補格]))
    簿.行角色[編] = '二元分類補集守恆：總量 = 子類 + 補集'
    簿.問 = 補格
    return None
