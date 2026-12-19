# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_表檔 = Path(__file__).resolve().parent / '英文階梯' / '概念表_分' / '問句操作.jsonl'
_純數正則 = re.compile('^-?(?:\\d+(?:\\.\\d+)?|\\.\\d+)(?:/\\d+)?$')

def _轉正則詞組(詞列表: List[str]) -> str:
    排序 = sorted({c.lower() for c in 詞列表 if c}, key=len, reverse=True)
    片段: List[str] = []
    for 詞 in 排序:
        轉義 = re.escape(詞)
        頭 = '\\b' if 詞[0].isalnum() else ''
        尾 = '\\b' if 詞[-1].isalnum() else ''
        片段.append(f'{頭}{轉義}{尾}')
    return '(?:' + '|'.join(片段) + ')' if 片段 else '(?!)'

class 問句操作引擎:

    def __init__(self, 概念表路徑: Optional[Path]=None) -> None:
        self.路徑 = Path(概念表路徑) if 概念表路徑 else _表檔
        self.問句前綴: List[str] = []
        self.尾綴可略: List[str] = []
        self.冠詞停用詞: set = set()
        self.模糊量詞: List[str] = []
        self.問句殼們: List[Tuple[str, str, str, re.Pattern, bool]] = []
        self._載入()

    def _載入(self) -> None:
        with self.路徑.open('r', encoding='utf-8') as 檔:
            for 原始行 in 檔:
                行 = 原始行.strip()
                if not 行:
                    continue
                d = json.loads(行)
                g = d.get('組別')
                if g == '問句前綴':
                    self.問句前綴.extend((c.lower() for c in d['詞形']))
                elif g == '尾綴可略':
                    self.尾綴可略.extend((c.lower() for c in d['詞形']))
                elif g == '冠詞停用詞':
                    self.冠詞停用詞.update((c.lower() for c in d['詞形']))
                elif g == '模糊量詞':
                    self.模糊量詞.extend((c.lower() for c in d['詞形']))
                elif g == '問句殼':
                    self.問句殼們.append((d['名'], d['操作'], d['方向'], re.compile(d['正則']), bool(d.get('需總計尾綴', False))))
        self._前綴正則 = re.compile(f'^(?:{_轉正則詞組(self.問句前綴)})\\s+')
        self._尾綴正則 = re.compile(f'(?:\\s+|,\\s*)(?:{_轉正則詞組(self.尾綴可略)})$')
        self._模糊正則 = re.compile(_轉正則詞組(self.模糊量詞))

    def _清運算元(self, 原始: str) -> Dict[str, Any]:
        s = re.sub('\\s+', ' ', 原始.strip(' ?,!;:').rstrip('.')).lower()
        if _純數正則.fullmatch(s):
            return {'原始': 原始.strip(), '型': '數', '值': s, '鍵': s}
        for _ in range(2):
            新 = self._尾綴正則.sub('', s).strip()
            if 新 == s:
                break
            s = 新
        詞們 = s.split()
        while len(詞們) > 1 and 詞們[0] in self.冠詞停用詞:
            詞們.pop(0)
        if len(詞們) >= 2 and _純數正則.fullmatch(詞們[0]):
            return {'原始': 原始.strip(), '型': '數', '值': 詞們[0], '鍵': ' '.join(詞們[1:])}
        return {'原始': 原始.strip(), '型': '集合', '值': None, '鍵': ' '.join(詞們)}

    def 解析問句(self, 問句: str) -> Optional[Dict[str, Any]]:
        if not isinstance(問句, str) or not 問句.strip():
            return None
        s = re.sub('\\s+', ' ', 問句.strip()).lower()
        if self._模糊正則.search(s):
            return None
        主體 = s.rstrip(' ?!.').strip()
        有總計尾綴 = False
        for _ in range(3):
            新 = self._尾綴正則.sub('', 主體).strip(' ,')
            if 新 == 主體:
                break
            有總計尾綴 = True
            主體 = 新
        去前綴 = self._前綴正則.sub('', 主體).strip()
        for 候選 in (主體, 去前綴):
            for 殼名, 操作, 方向, 正則, 需尾綴 in self.問句殼們:
                if 需尾綴 and (not 有總計尾綴):
                    continue
                m = 正則.search(候選)
                if not m:
                    continue
                gd = m.groupdict()
                A = self._清運算元(gd['A']) if gd.get('A') is not None else None
                B = self._清運算元(gd['B']) if gd.get('B') is not None else None
                if A is None or not A['鍵']:
                    continue
                if 方向 != '單項' and (B is None or not B['鍵']):
                    continue
                return {'操作': 操作, '方向': 方向, 'A': A, 'B': B, '殼名': 殼名}
        return None
_預設引擎: Optional[問句操作引擎] = None

def _引擎() -> 問句操作引擎:
    global _預設引擎
    if _預設引擎 is None:
        _預設引擎 = 問句操作引擎()
    return _預設引擎

def 解析問句(問句: str) -> Optional[Dict[str, Any]]:
    return _引擎().解析問句(問句)

def _值(s: str) -> Fraction:
    if '/' in s:
        a, b = s.split('/')
        return Fraction(a) / Fraction(b)
    return Fraction(s)

def _純數(運: Optional[Dict[str, Any]]) -> bool:
    return bool(運) and 運['型'] == '數' and (運['鍵'] == 運['值'])

def 讀算式(讀者: Any, 句: str) -> Optional[str]:
    意 = 解析問句(句)
    if not 意 or not _純數(意['A']):
        return '不歸'
    操作, 方向 = (意['操作'], 意['方向'])
    if 操作 not in ('加總', '差', '積', '商', '百分之', '分之', '百分比', '分數', '轉寫', '轉寫百分'):
        return '不歸'
    x = _值(意['A']['值'])
    y = None
    if 方向 == '單項':
        if 操作 not in ('轉寫', '轉寫百分'):
            return '不歸'
    elif not _純數(意['B']):
        return '不歸'
    else:
        y = _值(意['B']['值'])
    簿 = 讀者.簿
    物 = 簿.物號('數')
    簿.物註[物] = '可分'

    def 開(值, 前='a'):
        名 = 簿.新量名(前)
        簿.量名[名] = 值
        簿.量註[名] = '可負'
        return 名
    簿.量名['答'] = None
    簿.量註['答'] = '可負'
    行們 = []
    if 操作 in ('百分比', '分數'):
        if y == 0:
            return '【規則守門】算式問：除以 0'
        a, b, r = (開(x), 開(y), 開(None, 'r'))
        行們.append(('比較', 'W算式', 0, a, b, 物, '倍', r))
        行們.append(('比較', 'W算式答', 0, '答', r, 物, '倍', Fraction(100) if 操作 == '百分比' else Fraction(1)))
    elif 操作 in ('轉寫', '轉寫百分'):
        a = 開(x)
        行們.append(('比較', 'W算式答', 0, '答', a, 物, '倍', Fraction(100) if 操作 == '轉寫百分' else Fraction(1)))
    else:
        if 方向 == 'B-A':
            x, y = (y, x)
        a, b = (開(x), 開(y))
        if 操作 == '加總':
            行們.append(('加總', 'W算式', 0, '答', [a, b]))
        elif 操作 == '差':
            行們.append(('加總', 'W算式', 0, a, ['答', b]))
        elif 操作 == '積':
            行們.append(('比較', 'W算式', 0, '答', a, 物, '倍', b))
        elif 操作 == '商':
            if y == 0:
                return '【規則守門】算式問：除以 0'
            行們.append(('比較', 'W算式', 0, a, '答', 物, '倍', b))
        elif 操作 == '百分之':
            行們.append(('比較', 'W算式', 0, '答', b, 物, '倍', x / 100))
        elif 操作 == '分之':
            行們.append(('比較', 'W算式', 0, '答', b, 物, '倍', x))
    簿.事實.extend(行們)
    簿.問 = '答'
    return None
