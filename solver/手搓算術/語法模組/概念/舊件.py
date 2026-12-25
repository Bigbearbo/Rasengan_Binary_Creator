# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
from fractions import Fraction as F
import 交模擬算
import 接基本行
import 答案整理
import 答題顯示
from 概念 import 舊話翻新話

def 開著() -> bool:
    寫 = os.environ.get('JIUJIAN')
    return 寫 == '開' if 寫 else 接基本行.登記()['舊件']['預設']

def 接(題: str, 舊表: str, 誰寫的: str, 算) -> dict:
    誰 = f'舊·{誰寫的}'
    果 = {'判': '翻不了', '答': None, '因': '', '類': '漏讀', '來源': 誰, '行們': [], '問行們': [], '表': ''}
    if not 舊表.strip():
        return {**果, '因': '舊的沒寫表'}
    好 = 舊話翻新話.翻表(舊表, 題, 誰寫的)
    if 好.翻不了:
        return {**果, '因': 好.翻不了}
    r = 算(好, 題)
    果.update(行們=好.行們, 表='\n'.join([*好.行們, f'問 {好.問}', str(r['表'])]))
    值 = 交模擬算.轉成分數(r.get('值')) if r.get('判') == '答' else None
    if 值 is None:
        return {**果, '判': '算不出', '因': str(r.get('拒因') or r.get('判'))}
    if (說 := _說明寫的結果(舊表)) is not None and 說 != 值:
        return {**果, '因': f'表沒寫完：最後一步只寫成說明（→ {說}），沒寫成行'}
    return _最後變成人看的(題, {**果, '判': '答', '類': '答', '答': str(值)}, 舊表, 誰寫的)

def _說明寫的結果(舊表: str):
    說們 = [x.rsplit('→', 1)[1] for x in 舊表.splitlines() if x.startswith('#') and '→' in x]
    數 = re.match('\\s*(-?\\d+(?:\\.\\d+)?(?:/\\d+)?)\\s*$', 說們[-1]) if 說們 else None
    return F(數[1]) if 數 else None

def _最後變成人看的(題: str, 果: dict, 舊表: str, 誰寫的: str) -> dict:
    新表 = 果['表']
    r = 答案整理.分鐘換回鐘面({**果, '表': 舊表})
    r = 答題顯示.加顯示(題, {**r, '答者': 答案整理.哪條路答的({**r, '來源': 誰寫的})})
    if (換 := 答案整理.換成問句要的單位(r)) is not r:
        r = 答題顯示.加顯示(題, 換)
    return {**r, '表': 新表, '答者': '事實表'}
