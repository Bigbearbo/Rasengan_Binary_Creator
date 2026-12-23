# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re
_資料 = None
_路徑 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '問句說法.json')

def _載入() -> dict:
    global _資料
    if _資料 is None:
        with open(_路徑, encoding='utf-8') as 檔:
            原 = json.load(檔)
        編規則 = []
        for 項 in 原['規則']:
            新 = dict(項)
            新['_正則'] = re.compile(項['式'])
            編規則.append(新)
        _資料 = {'全域排除': set(原['全域排除詞']), '平均排除': set(原['平均額外排除詞']), '非物尾': set(原['代詞與非物尾詞']), '非人名': set(原['非人名句首詞']), '數詞': 原['數詞對照'], '錢詞': set(原['錢詞集合']), '代詞群': set(原['代詞群']), '比較詞': 原['比較詞對照'], '句首問': re.compile(原['句首字正則']), '詞式': re.compile(原['詞正則']), '人名式': re.compile(原['人名正則']), '群分隔': re.compile(原['群名分隔正則']), '空白式': re.compile(原['空白正規正則']), '單空白': 原['單空白'], '尾問號': 原['問句尾問號'], '鍵': 原['欄位鍵'], '規則': 編規則}
    return _資料

def _取題身人名(題身: str, 表: dict) -> list[str]:
    非名 = 表['非人名']
    序 = []
    見 = set()
    for 匹 in 表['人名式'].finditer(題身):
        名 = 匹.group(1)
        if 名 in 非名:
            continue
        if 名 not in 見:
            見.add(名)
            序.append(名)
    return 序

def _解人數(字: str, 表: dict) -> int | None:
    低 = 字.lower()
    if 低 in 表['數詞']:
        return 表['數詞'][低]
    if 低.isdigit():
        return int(低)
    return None

def _拆問句群名(群字: str, 表: dict) -> list[str]:
    return [段.strip() for 段 in 表['群分隔'].split(群字) if 段.strip()]

def _規範物(字: str, 表: dict) -> str:
    return 表['空白式'].sub(表['單空白'], 字.strip().lower())

def _套規則(題身: str, 問句: str, 表: dict) -> str:
    鍵 = 表['鍵']
    詞集 = {w.lower() for w in 表['詞式'].findall(問句)}
    if 詞集 & 表['全域排除']:
        return 問句
    題身人名 = _取題身人名(題身, 表)
    是平均排除 = bool(詞集 & 表['平均排除'])
    for 項 in 表['規則']:
        if 項['類'] == '平均' and 是平均排除:
            continue
        匹 = 項['_正則'].match(問句)
        if not 匹:
            continue
        組 = 匹.groupdict()
        檢 = 項['檢']
        if 檢 == '尾物非人非代且異於前物':
            前物 = _規範物(組[鍵['前物']], 表)
            後物 = _規範物(組[鍵['後物']], 表)
            後詞們 = 後物.split()
            if not 後詞們 or 後物 == 前物:
                continue
            if any((c in 表['非物尾'] for c in 後詞們)):
                continue
            比詞 = 表['比較詞'].get(組[鍵['比較詞']].lower())
            if not 比詞:
                continue
            值 = dict(組)
            值[鍵['比較詞']] = 比詞
            值[鍵['尾詞']] = 組.get(鍵['尾詞']) or ''
            return 項['範本'].format(**值)
        if 檢 == '無':
            值 = dict(組)
            if 鍵['比較詞'] in 值 and 值[鍵['比較詞']]:
                比詞 = 表['比較詞'].get(值[鍵['比較詞']].lower())
                if not 比詞:
                    continue
                值[鍵['比較詞']] = 比詞
            if 鍵['尾詞'] in 值:
                值[鍵['尾詞']] = 值[鍵['尾詞']] or ''
            if 鍵['人列'] in 值 or 鍵['群詞'] in 值:
                值[鍵['對象']] = 值.get(鍵['人列']) or 值.get(鍵['群詞']) or ''
            return 項['範本'].format(**值)
        if 檢 == '人數對齊':
            數值 = _解人數(組[鍵['人數']], 表)
            if 數值 is None or 數值 < 2 or len(題身人名) != 數值:
                continue
            return 項['範本'].format(**組)
        if 檢 == '非錢':
            物 = _規範物(組[鍵['前物']], 表)
            if 物 in 表['錢詞']:
                continue
            值 = dict(組)
            if 鍵['人列'] in 值 or 鍵['群詞'] in 值:
                值[鍵['對象']] = 值.get(鍵['人列']) or 值.get(鍵['群詞']) or ''
            return 項['範本'].format(**值)
        if 檢 == '差額物':
            物 = _規範物(組[鍵['前物']], 表)
            if 物 in 表['錢詞']:
                return 項['錢範本'].format(**組)
            return 項['物範本'].format(**組)
        if 檢 == '兩物相同且差額物':
            物1 = _規範物(組[鍵['前物']], 表)
            物2 = _規範物(組[鍵['第二物']], 表)
            if 物1 != 物2:
                continue
            if 物1 in 表['錢詞']:
                return 項['錢範本'].format(**組)
            return 項['物範本'].format(**組)
        if 檢 == '題身恰兩人':
            if len(題身人名) != 2:
                continue
            return 項['範本'].format(**{鍵['人甲']: 題身人名[0], 鍵['人乙']: 題身人名[1]})
        if 檢 == '題身恰兩人且非錢':
            物 = _規範物(組[鍵['前物']], 表)
            if len(題身人名) != 2 or 物 in 表['錢詞']:
                continue
            return 項['範本'].format(**{鍵['前物']: 組[鍵['前物']], 鍵['人甲']: 題身人名[0], 鍵['人乙']: 題身人名[1]})
        if 檢 in ('平均持有者全覆蓋', '平均持有者全覆蓋且非錢'):
            if 檢 == '平均持有者全覆蓋且非錢':
                物 = _規範物(組[鍵['前物']], 表)
                if 物 in 表['錢詞']:
                    continue
            群 = 組[鍵['群詞']].strip()
            if 群.lower() in 表['代詞群']:
                if len(題身人名) < 2:
                    continue
            else:
                問名 = _拆問句群名(群, 表)
                if len(問名) < 2 or set(問名) != set(題身人名):
                    continue
            return 項['範本'].format(**組)
        if 檢 in ('平均人數對齊', '平均人數對齊且非錢'):
            if 檢 == '平均人數對齊且非錢':
                物 = _規範物(組[鍵['前物']], 表)
                if 物 in 表['錢詞']:
                    continue
            數值 = _解人數(組[鍵['人數']], 表)
            if 數值 is None or 數值 < 2 or len(題身人名) != 數值:
                continue
            return 項['範本'].format(**組)
        if 檢 in ('平均至少兩人', '平均至少兩人且非錢'):
            if 檢 == '平均至少兩人且非錢':
                物 = _規範物(組[鍵['前物']], 表)
                if 物 in 表['錢詞']:
                    continue
            if len(題身人名) < 2:
                continue
            return 項['範本'].format(**組)
    return 問句

def 照題(題: str) -> str:
    if not 題:
        return 題
    表 = _載入()
    if 表['尾問號'] not in 題:
        return 題
    匹 = 表['句首問'].search(題)
    if not 匹:
        return 題
    起 = 匹.start(1)
    題身 = 題[:起]
    問句 = 匹.group(1).strip()
    新問 = _套規則(題身, 問句, 表)
    if 新問 == 問句:
        return 題
    return 題身 + 新問
