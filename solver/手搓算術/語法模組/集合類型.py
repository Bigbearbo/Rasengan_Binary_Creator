# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union
import 數 as _數
_預設表檔名 = '集合類型.jsonl'

def _找檔案(檔名: str, 指定路徑: Optional[Union[str, Path]]=None) -> Optional[Path]:
    if 指定路徑 is not None:
        路徑 = Path(指定路徑)
        return 路徑 if 路徑.is_file() else None
    目前 = Path(__file__).resolve().parent
    候選 = [目前 / 檔名, 目前 / '英文階梯' / '概念表_分' / 檔名]
    for 上層 in 目前.parents:
        候選.append(上層 / '英文階梯' / '概念表_分' / 檔名)
    for 路徑 in 候選:
        if 路徑.is_file():
            return 路徑
    return None

def _轉正則詞組(詞列表: List[str]) -> str:
    排序 = sorted({c.lower() for c in 詞列表 if c}, key=len, reverse=True)
    片段: List[str] = []
    for 詞 in 排序:
        轉義 = re.escape(詞)
        頭 = '\\b' if 詞[0].isalnum() else ''
        尾 = '\\b' if 詞[-1].isalnum() else ''
        片段.append(f'{頭}{轉義}{尾}')
    return '(?:' + '|'.join(片段) + ')' if 片段 else '(?!)'

class 集合類型判斷器:

    def __init__(self, 規則表路徑: Optional[Union[str, Path]]=None) -> None:
        self.規則路徑 = _找檔案(_預設表檔名, 規則表路徑)
        if self.規則路徑 is None:
            raise FileNotFoundError(f'找不到 {_預設表檔名}')
        self.詞類表: Dict[str, Dict[str, Any]] = {}
        self.屬性修飾詞: set = set()
        self.度量單位: set = set()
        self.持有動詞: List[str] = []
        self.地點介詞: List[str] = []
        self.停用詞: set = set()
        self.介詞: Dict[str, str] = {}
        self._載入()

    def _載入(self) -> None:
        with self.規則路徑.open('r', encoding='utf-8') as f:
            for 原始行 in f:
                行 = 原始行.strip()
                if not 行:
                    continue
                d = json.loads(行)
                g = d.get('組別')
                if g == '集合分類':
                    for 單, 複 in d['詞形']:
                        資 = {'大類': d['大類'], '子類': d['子類'], '上層': d['上層'].lower(), '可數': bool(d['可數']), '規範名': 單.lower(), '複數名': 複.lower()}
                        self.詞類表[單.lower()] = 資
                        self.詞類表[複.lower()] = 資
                elif g == '屬性修飾詞':
                    self.屬性修飾詞.update((c.lower() for c in d['詞形']))
                elif g == '度量單位':
                    self.度量單位.update((c.lower() for c in d['詞形']))
                elif g == '持有動詞':
                    self.持有動詞.extend((c.lower() for c in d['詞形']))
                elif g == '地點介詞':
                    self.地點介詞.extend((c.lower() for c in d['詞形']))
                elif g == '冠詞停用詞':
                    self.停用詞.update((c.lower() for c in d['詞形']))
                elif g == '介詞連接':
                    self.介詞[d['鍵']] = d['詞'].lower()
        self._所有格擁有者正則 = re.compile("\\b([A-Z][a-z]+)'s\\s+")
        self._動詞擁有者正則 = re.compile(f'\\b([A-Z][a-z]+)\\s+(?:{_轉正則詞組(self.持有動詞)})\\s+')
        self._地點正則 = re.compile(f'\\b(?:{_轉正則詞組(self.地點介詞)})\\s+(?:{_轉正則詞組(list(self.停用詞))}\\s+)?([a-z]+(?:\\s+[a-z]+)?)\\b')

    def _查主體(self, 詞列: List[str]) -> Tuple[Optional[Dict[str, Any]], str, List[str]]:
        低 = [w.lower() for w in 詞列]
        for 長 in (2, 1):
            for i in range(len(低) - 長, -1, -1):
                片 = ' '.join(低[i:i + 長])
                if 片 in self.詞類表:
                    屬性 = [w for w in 低[:i] if w in self.屬性修飾詞]
                    return (self.詞類表[片], 片, 屬性)
        淨 = [w for w in 低 if w not in self.停用詞 and w not in self.度量單位]
        if not 淨:
            return (None, '', [])
        屬性 = [w for w in 淨[:-1] if w in self.屬性修飾詞]
        return (None, 淨[-1], 屬性)

    def _解數量(self, 片段: str) -> Tuple[Optional[Fraction], str]:
        for 節 in _數.吃數(片段):
            if 節.角色 != '名字':
                餘 = (片段[:節.起] + ' ' + 片段[節.迄:]).strip()
                return (Fraction(節.值), re.sub('\\s+', ' ', 餘))
        return (None, 片段)

    def 判集合(self, 片段: str, 擁有者: Optional[str]=None, 數量: Optional[Union[int, float, str, Fraction]]=None, 地點: Optional[str]=None) -> Dict[str, Any]:
        原 = 片段.strip(' .?!,;')
        工作 = 原
        推擁有者 = 擁有者
        if 推擁有者 is None:
            m_pos = self._所有格擁有者正則.search(工作)
            if m_pos:
                推擁有者 = m_pos.group(1)
                工作 = 工作[m_pos.end():]
            else:
                m_own = self._動詞擁有者正則.search(工作)
                if m_own:
                    推擁有者 = m_own.group(1)
                    工作 = 工作[m_own.end():]
        推地點 = 地點
        if 推地點 is None:
            m_loc = self._地點正則.search(工作.lower())
            if m_loc and m_loc.start() > 0:
                推地點 = m_loc.group(1).strip()
                工作 = 工作[:m_loc.start()].strip()
        if 數量 is not None:
            推數量: Optional[Fraction] = Fraction(str(數量))
            去數 = 工作
        else:
            推數量, 去數 = self._解數量(工作)
        詞們 = [w for w in re.findall('[A-Za-z]+', 去數)]
        單位: Optional[str] = None
        of詞 = self.介詞.get('屬格介詞', '')
        if len(詞們) >= 2 and 詞們[0].lower() in self.度量單位:
            單位 = 詞們[0].lower()
            詞們 = 詞們[2:] if len(詞們) >= 3 and 詞們[1].lower() == of詞 else 詞們[1:]
        資, 主體, 屬性 = self._查主體(詞們)
        if 資 is not None:
            大類 = 資['大類']
            子類 = 資['子類']
            上層 = 資['上層']
            可數 = False if 單位 is not None else 資['可數']
            規範名 = 資['規範名']
        else:
            大類 = '度量物質集合' if 單位 is not None else '未知集合'
            子類 = '未分類'
            上層 = None
            可數 = False if 單位 is not None else True
            規範名 = 主體
        return {'原詞': 原, '集合大類': 大類, '主體': 主體, '規範名': 規範名, '標籤': {'可數': 可數, '子類': 子類, '上層集合': 上層, '屬性': 屬性, '擁有者': 推擁有者, '地點': 推地點, '數量': 推數量, '單位': 單位}}

    def 可相加(self, 集A: Dict[str, Any], 集B: Dict[str, Any]) -> Dict[str, Any]:
        tA, tB = (集A['標籤'], 集B['標籤'])
        if tA['單位'] != tB['單位']:
            return {'相容': False, '合併目標': None, '原因': '度量單位不同'}
        if 集A['規範名'] and 集A['規範名'] == 集B['規範名']:
            return {'相容': True, '合併目標': 集A['規範名'], '原因': '同種主體'}
        if tA['上層集合'] and tA['上層集合'] == tB['上層集合'] and (集A['集合大類'] == 集B['集合大類']):
            return {'相容': True, '合併目標': tA['上層集合'], '原因': '同上層互斥子集'}
        return {'相容': False, '合併目標': None, '原因': '跨類不可直接相加'}
_預設判斷器: Optional[集合類型判斷器] = None

def _取預設() -> 集合類型判斷器:
    global _預設判斷器
    if _預設判斷器 is None:
        _預設判斷器 = 集合類型判斷器()
    return _預設判斷器

def 判集合(片段: str, 擁有者: Optional[str]=None, 數量: Optional[Union[int, float, str, Fraction]]=None, 地點: Optional[str]=None) -> Dict[str, Any]:
    return _取預設().判集合(片段, 擁有者=擁有者, 數量=數量, 地點=地點)

def 可相加(集A: Dict[str, Any], 集B: Dict[str, Any]) -> Dict[str, Any]:
    return _取預設().可相加(集A, 集B)
