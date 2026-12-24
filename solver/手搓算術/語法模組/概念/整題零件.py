# -*- coding: utf-8 -*-
from __future__ import annotations
import importlib
import 數詞
import 螺旋語 as 語
們 = {'群和份': '概念.試算_群和份', '每個帶幾': '概念.試算_每個帶幾', '連乘': '概念.試算_連乘'}

def _底(題: str) -> list:
    import re
    import 基本
    import 題文正規
    return [基本.讀(x) for x in 題文正規.切句(re.sub('\\b(Mr|Mrs|Ms|Dr)\\. ', '\\1 ', 題))]

def 沒人用的字(行: list) -> list:
    from 基本.查 import 字的用處
    提過 = {str(v) for x in 行 if 語.拆(x)[0] not in ('字', '沒讀', '疑') for v in 語.拆(x)[1].values()}
    位們 = {d['位'] for 種 in ('數', '修', '用處', '動', '詞', '代', '提到') for d in 語.取欄(行, 種)}
    return [d['原字'] for d in 語.取欄(行, '字') if d['號'] not in 提過 and d['位'] not in 位們 and ('沒說幾個' in 字的用處(d['原字'].lower()))]

def _根(字: str) -> str:
    import 詞形
    w = 字.lower()
    return 詞形.幹(w) or w

def 沒去處(底: list, 名: str, 行們: list) -> str:
    from .傳行 import 桌
    b = 桌(底[:-1])
    b.行 = [(名, 0, r) for r in 行們]
    if (漏 := b.漏的數()):
        return f'第 {漏[0][0]} 句的 {漏[0][1]} 沒有去處'
    用到 = {str(v) for r in 行們 for v in 語.拆(r)[1].values()}
    if (沒用 := [d['原字'] for d in 語.取欄(底[-1], '數') if d['怎麼跟'] == '幾個' and d['值'][:1].isdigit() and (d['值'] not in 用到)]):
        return f'問句的 {沒用[0]} 沒有去處'
    認了 = {_根(w) for r in 行們 for x in 語.拆(r)[1].values() for w in str(x).replace('_', ' ').split()}
    for k, 行 in enumerate(底[:-1], 1):
        if any((x.endswith(f'@{k}') or 語.拆(x)[1].get('句') == str(k) for x in 行們)) and (漏 := 沒人用的字(行)):
            return f"第 {k} 句有字沒讀到：{'、'.join(漏)}"
        if any((d['怎麼跟'] != '編號' and d['原字'].lower() not in 數詞.冠 for d in 語.取欄(行, '數'))):
            號字 = {d['號']: d['原字'] for 種 in ('詞', '字', '代', '動') for d in 語.取欄(行, 種)}
            if (沒 := [w for d in 語.取欄(行, '沒讀') if (w := 號字.get(d['號'], '')) and _根(w) not in 認了 and (not b.清了(k, 語.行('疑', d['號'], '沒讀到', '')))]):
                return f"第 {k} 句有字沒讀到：{'、'.join(沒)}"
        數的 = {d['跟'] for d in 語.取欄(行, '數')} | {d['號'] for d in 語.取欄(行, '字') if d['原字'][:1].isdigit()}
        for d in 語.取欄(行, '疑'):
            if d['號'] in 數的 and (not b.清了(k, 語.行('疑', *d.values()))):
                return f"第 {k} 句的 {d['號']} 有疑：{d['為什麼']}"
    return ''

def 答(題: str) -> dict:
    出, 因們, 全行, 底 = ({}, [], [], None)
    for 名, 檔 in 們.items():
        try:
            v, 因, 行們 = importlib.import_module(檔).答(題)
        except Exception as e:
            v, 因, 行們 = (None, f'當掉了 {type(e).__name__}', [])
        全行 += 行們
        if v is not None:
            底 = 底 or _底(題)
            if (沒 := 沒去處(底, 名, 行們)):
                v, 因 = (None, 沒)
        if v is None:
            因們.append(f'{名}：{因}') if 行們 or 因.startswith('當掉') else None
        else:
            出[名] = v
    if len(set(出.values())) == 1:
        return {'答': next(iter(出.values())), '誰': list(出), '因': '', '行們': 全行}
    return {'答': None, '誰': list(出), '因': '兩支答得不一樣' if 出 else '；'.join(因們) or '都說不歸它', '行們': 全行}
