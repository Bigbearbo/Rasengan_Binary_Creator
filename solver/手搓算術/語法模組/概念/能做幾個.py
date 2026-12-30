# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語

def _能做(句: str) -> dict:
    import 基本
    行 = 基本.讀(句)
    動 = 語.取欄(行, '動')
    人 = {d['號'] for d in 語.取欄(行, '詞') if d['型別'] in ('人', '一群人')} | {d['號'] for d in 語.取欄(行, '代')}
    角 = 語.取欄(行, '角')
    if len(動) != 1 or 動[0]['情形'] != '能' or (not any((d['角色'] == '主' and d['誰'] in 人 for d in 角))) or any((d['角色'] not in ('主', '受') for d in 角)):
        return {}
    return {**動[0], '幾個數': len([d for d in 語.取欄(行, '數') if d['值'].isdigit()])}

def 照題(題: str) -> str:
    import 題文正規
    if ' can ' not in 題 or not (m := re.fullmatch('(?P<身>.+[.]) (?P<頭>How many (?:more |fewer )?[a-z]+) can (?P<誰>[A-Za-z ]+?) (?P<動>[a-z]+)(?P<尾>(?: than [A-Z][a-z]+| in all| in total| altogether| together)?)\\?', 題)):
        return 題
    from 詞形 import 動詞變化
    身 = 題文正規.切句(m['身'])
    做 = [_能做(s) for s in 身]
    過 = 動詞變化(m['動']).get('過')
    if not 過 or not all((d and d['原形'] == m['動'] and (d['幾個數'] == 1) and s[:int(d['位'])].endswith(' can ') for d, s in zip(做, 身))):
        return 題
    新 = [s[:int(d['位']) - len('can ')] + 過 + s[int(d['位']) + len(d['原字']):] for d, s in zip(做, 身)]
    return f"{' '.join(新)} {m['頭']} did {m['誰']} {m['動']}{m['尾']}?"
