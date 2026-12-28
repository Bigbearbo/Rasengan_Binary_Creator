# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path
import 數詞
import 螺旋語 as 語

@lru_cache(1)
def 字() -> dict:
    表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
    return {w: 2 if 種 == '兩人一次' else 1 for 種 in ('兩人一次', '一人一次') for w in 表[種]}

def _跟幾個(句, 動: str, 人: str, 幾人: int):
    if any((d['號'] == 動 and d['修'].lower() in ('each other', 'one another') for d in 句.修)):
        return (幾人 - 1, [])
    主 = 句.誰(動, '主')
    別人 = [h for h, d in 句.詞.items() if h not in 主 and d['原形'] == 人 and ('other' in 句.樣(h))]
    for h in dict.fromkeys([*句.誰(動, '受', '帶', '到', '處'), *別人]):
        樣 = 句.樣(h)
        if h in 句.字 and ('else' in 樣 or (句.字[h]['原字'].lower() == 'one' and 'another' in 樣)) or (h in 句.詞 and (句.每一(h) and 'other' in 樣 and (句.詞[h]['原形'] == 人))):
            return (幾人 - 1, [])
        if h in 句.詞 and (句.其餘(h) or 句.詞[h]['原形'].lower() == 'partner'):
            數 = 句.幾(h)
            if len(數) == 1:
                return (int(數[0]['值']), 數)
            if not 數 and any((d['跟'] == h and d['值'] == 'all' for d in 句.數)) or (not 數 and 句.每一(h)):
                return (幾人 - 1, [])
    return None

def 照題(題: str) -> str:
    if not any((w in 題.lower() for w in ('other', ' else', 'partner'))):
        return 題
    import 接基本行
    import 題文正規
    from 詞形通用 import 生
    from .幾個裡幾個 import _句
    if 接基本行.中文題(題):
        return 題
    *原句, 問 = 題文正規.切句(題)
    句們, 問句 = ([_句(x) for x in 原句], _句(問))
    事們 = {d['原形'].lower() for s in (*句們, 問句) for d in s.詞.values() if d['原形'].lower() in 字()}
    if len(事們) != 1 or any((s.幾(h) for s in (*句們, 問句) for h, d in s.詞.items() if d['原形'].lower() in 事們)):
        return 題
    事 = 事們.pop()
    人們 = [(j, d, h) for j, s in enumerate(句們) for h, x in s.詞.items() if x['型別'] in ('人', '一群人', '動物', '組織') and x['單複'] == '多' and (not s.其餘(h)) and (x['原形'].lower() != 'partner') for d in s.幾(h)]
    if len(人們) != 1:
        return 題
    j, 數, h = 人們[0]
    幾人, 人 = (int(數['值']), 句們[j].詞[h]['原形'])
    中 = [(i, 動, 跟) for i, s in enumerate(句們) for 動 in s.動 if 動['情形'] == '發生' and (跟 := _跟幾個(s, 動['號'], 人, 幾人))]
    if len(中) != 1 or 中[0][0] < j:
        return 題
    i, 動, (幾個, 用到) = 中[0]
    次 = [d for d in 句們[i].數 if d['怎麼跟'] == '次數']
    if len(次) > 1 or any((not d['值'].isdigit() for d in 次)) or i - j > 1 or (幾個 >= 幾人) or (not all((d['誰'] in ('空', h) or d['誰'] in 句們[i].字 or 句們[i].詞[d['誰']]['原形'] in (人, 'everyone') for d in 句們[i].角 if d['號'] == 動['號'] and d['角色'] == '主' and (d['誰'] in 句們[i].詞 or d['誰'] in 句們[i].字)))):
        return 題
    if any((d['值'].isdigit() and d['原字'].lower() not in 數詞.冠 and (d not in (數, *用到, *次)) for k in {j, i} for d in 句們[k].數)):
        return 題
    全 = 幾人 * 幾個 * (int(次[0]['值']) if 次 else 1)
    if 全 % 字()[事]:
        return 題
    多 = 生(事, 'n', '複')
    if any((d['值'] == 'x' and d['跟'] in 問句.詞 and (問句.詞[d['跟']]['原形'].lower() == 事) for d in 問句.數)):
        問 = f'How many {多} are there?'
    return ' '.join([*原句[:j], f'There are {全 // 字()[事]} {多}.', *原句[i + 1:], 問])
