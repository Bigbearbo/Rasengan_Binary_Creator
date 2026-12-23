# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re
_資料 = None
_路徑 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '問句說法二.json')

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
        _資料 = {'全域排除': set(原['全域排除詞']), '子句禁詞': set(原['條件子句禁詞']), '條件詞': set(原['條件詞']), '句末式': re.compile(原['句末句正則']), '詞式': re.compile(原['詞正則']), '數字式': re.compile(原['數字正則']), '鍵': 原['欄位鍵'], '規則': 編規則}
    return _資料

def _套規則(末句: str, 表: dict) -> str:
    鍵 = 表['鍵']
    詞集 = {w.lower() for w in 表['詞式'].findall(末句)}
    if 詞集 & 表['全域排除']:
        return 末句
    for 項 in 表['規則']:
        匹 = 項['_正則'].match(末句)
        if not 匹:
            continue
        組 = 匹.groupdict()
        檢 = 項['檢']
        if 檢 == '無':
            return 項['範本'].format(**組)
        if 檢 == '無條件詞':
            if 詞集 & 表['條件詞']:
                continue
            return 項['範本'].format(**組)
        if 檢 == '動作帶數子句':
            子句 = 組[鍵['子句']].strip()
            if not 表['數字式'].search(子句):
                continue
            子詞 = {w.lower() for w in 表['詞式'].findall(子句)}
            if 子詞 & 表['子句禁詞']:
                continue
            return 項['範本'].format(**{鍵['子句']: 子句, 鍵['問部']: 組[鍵['問部']]})
    return 末句

def 照題(題: str) -> str:
    if not 題:
        return 題
    表 = _載入()
    匹 = 表['句末式'].search(題)
    if not 匹:
        return 題
    起 = 匹.start(1)
    題身 = 題[:起]
    末句 = 匹.group(1).strip()
    新末 = _套規則(末句, 表)
    if 新末 == 末句:
        return 題
    return 題身 + 新末
