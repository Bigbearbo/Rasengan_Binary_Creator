# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 基本.查 import 動作是
from 概念 import 字條
from 看表 import _換, _源們, 指揮帳, 看來源
from 詞形通用 import 生
from 讀者寫行 import 數們
我 = '買賣三帳'

class _不行(Exception):
    pass

@lru_cache(1)
def 字表() -> dict:
    return json.loads(Path(__file__).with_name('買賣三帳.json').read_text(encoding='utf-8'))

def _哪本帳(問句: str) -> str:
    字們 = {w.lower() for w in re.findall('[A-Za-z]+', 問句)}
    if 'many' in 字們 or 字們 & {*字表()['跟別的混在一起']}:
        return ''
    哪 = next((k for k in ('賠', '賺', '營收', '成本') if 字們 & {*字表()[k]}), '')
    return '' if 哪 == '成本' and ('total' not in 字們 or 'of' in 字們) else 哪

def _原字(字: str) -> str:
    import 詞形
    尾 = 字.lower().split()[-1]
    return 詞形.幹(尾) or 尾

def _賣來的(f, 看) -> bool:
    import 詞形
    return any((格 == '依' and (詞形.動詞原形(w.lower()) or w.lower()) in 動作是('賣') for 格, _, w in 看.文們(f)))

def _做買賣的(行們: list) -> tuple:
    帳 = 指揮帳(行們)
    看 = 看來源(帳, _源們(行們))
    事 = [_換(f, 帳.填) for f in 帳.事實]
    是錢 = lambda o: getattr(帳.提過.get(o), '類', '') == '錢'
    搬 = [f for f in 事 if f[0] in ('移轉', '取分')]
    買 = [f for f in 搬 if 看.動詞(f) in 動作是('買') and (not 是錢(f[5]))]
    賣 = [f for f in 搬 if 看.動詞(f) in 動作是('賣') and (not 是錢(f[5]))]
    賣 += [f for f in 搬 if 是錢(f[5]) and f[3] == '外' and _賣來的(f, 看)]
    if not 賣:
        return None
    人 = {f[4] for f in 買} | {f[4] if 是錢(f[5]) else f[3] for f in 賣}
    if len(人) != 1 or (誰 := next(iter(人))) not in 帳.提過:
        raise _不行('做買賣的不只一個人，問的是誰的帳，沒說清楚')
    if (別 := next((f for f in 搬 if 是錢(f[5]) and f[4] == 誰 and (f not in 賣)), None)):
        raise _不行(f'{看.動詞(別)} 的錢算不算在買賣裡，沒說')
    return (誰, 買, [f for f in 搬 if 是錢(f[5]) and f[3] == 誰], 帳, 賣)

def 答(描述: list, 問句: str, 行們: list, 回條們=()):
    if not (哪本 := _哪本帳(問句)):
        return None
    夾 = 字條.夾(我, 回條們)

    def 問(句):
        答, 因 = 夾.問(句, '帶 x 的一句')
        if 答 is None:
            raise _不行(因)
        return F(答)
    try:
        if (誰的 := _做買賣的(行們)) is None:
            return None
        號, 買, 花, 帳 = 誰的[:4]
        if (問的數 := [d for d in 數們(問句) if d.值 not in (None, 'x')]):
            raise _不行(f'問句的 {問的數[0].字} 沒用到')
        賣的 = {f[5] for f in 誰的[4]}
        東西 = 賣的 | {f[5] for f in 買}
        問到 = {_原字(w) for w in re.findall('[A-Za-z]+', 問句)}
        if len(東西) > 1 and any((_原字(帳.提過[o].字) in 問到 for o in 東西 if o in 帳.提過)):
            if 哪本 == '營收':
                return None
            raise _不行('只問其中一樣的帳，還不會')
        字 = 帳.提過[號].字
        多 = 帳.提過[號].多 and (not 字[:1].isupper())
        名 = 字[:1].upper() + 字[1:] if 字[:1].isupper() or 字.lower() in ('someone', 'somebody') else f"The {(生(字, 'n', '複') if 多 else 字)}"
        for w in re.findall('(?<!^)\\b(?!(?:Mr|Mrs|Ms|Dr)\\b)[A-Z][a-z]+', 問句):
            if w not in 字.split():
                raise _不行(f'{w} 的帳沒說')
        if 哪本 in ('賠', '賺', '成本') and (not 買) and (not 花):
            raise _不行('成本多少，沒說')
        收 = 問(f"{名} {('receive' if 多 else 'receives')} x dollars in total.") if 哪本 != '成本' else F(0)
        付 = 問(f"{名} {('spend' if 多 else 'spends')} x dollars in total.") if 哪本 != '營收' else F(0)
        if 哪本 == '賺' and 收 < 付:
            raise _不行(f'收 {收}、付 {付}，是賠不是賺')
        if 哪本 == '賠' and 付 < 收:
            raise _不行(f'收 {收}、付 {付}，是賺不是賠')
    except _不行 as e:
        return {'判': '拒', '答': None, '因': f'買賣三帳：{e}', '選': [], '表': '', '問行們': []}
    值 = {'賠': 付 - 收, '賺': 收 - 付, '營收': 收, '成本': 付}[哪本]
    說 = {'賠': f'{付}－{收}', '賺': f'{收}－{付}', '營收': str(收), '成本': str(付)}[哪本]
    return {'判': '答', '答': 值, '因': '', '選': [語.行('選', 哪本, 說, '賣的收進來、買的付出去', 我)], '表': '', '問行們': []}
