# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 數
import 詞形
from 基本 import 查
from 數字前處理 import _序數 as 第幾
_不分 = ('錢', '時間', '單位')

def 底名(字: str) -> str:
    拿掉 = {*第幾, *查.用處的字('又一份', '其餘', '一個', '指前面那個')}
    *前, 末 = 字.lower().split() or ['']
    return ' '.join([w for w in 前 if w not in 拿掉] + [詞形.幹(末) or 末])

def 叫(底: str, n: int) -> str:
    return f'{next((w for w, k in 第幾.items() if k == n))} {底}'

def 認(句: str, 位: int, 字: str, 類: str, 多: bool, 帳, 是主: bool, 表上有的) -> tuple | None:
    if 類 in _不分 or 字[:1].isupper():
        return None
    底, 前字 = (底名(字), re.findall('[A-Za-z]+', 句[:位])[-2:])
    群 = [x for x in 帳.提過.values() if x.號 in 表上有的 and (not x.多) and (x.類 not in _不分) and x.字[:1].islower() and (底名(x.字) == 底)]
    if not 群:
        return None
    說 = {w.lower() for w in [*前字[-1:], *字.split()[:-1]]}
    if 說 & 查.用處的字('每一個'):
        return None
    if 多:
        幾 = [str(n.值) for n in 數.吃數(' '.join(前字))]
        return ('群', [x.號 for x in 群]) if 是主 and len(群) > 1 and (not 幾 or 幾[-1] == str(len(群))) else None
    if (序 := next((第幾[w] for w in 說 if w in 第幾), 0)):
        return ('同', 群[序 - 1]) if 序 <= len(群) else ('新', 叫(底, 序)) if 序 == len(群) + 1 else ('不清', f'第 {序} 個 {底} 前面沒說過')
    if 'another' in 說 or (說 & 查.用處的字('其餘') and len(群) == 1) or (說 & 查.用處的字('一個') and 是主):
        return ('新', 叫(底, len(群) + 1))
    return ('不清', f'有 {len(群)} 個 {底}，是哪一個沒說') if len(群) > 1 else None
