# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
import 螺旋語 as 語
from 基本.查 import 查行
from .試算_連乘 import _一個人, _同物, _題, _真的, 不乘, 切成

def _問幾份(料) -> tuple:
    問們 = 料.全部('問')
    if len(問們) != 1 or 問們[0]['算什麼'] not in ('幾個', '總共') or 問們[0]['什麼'] not in 料.卡:
        raise 不乘('問的不是幾天、幾回合')
    號, 動們 = (問們[0]['什麼'], 料.動們)
    if len(動們) != 1:
        raise 不乘('問句看不懂')
    動, 名 = (動們[0], 料.卡[號]['原形'])
    袋裝 = {料.卡[x]['原形'] for x in 料.誰(號, '內') if x in 料.卡} if 料.類.get(動['號']) == '有' else set()
    夠 = 動['情形'] == '能' or 動['原形'] == 'last' or bool(袋裝)
    if not 夠 and 動['情形'] not in _真的:
        raise 不乘('問句看不懂')
    if any((n['值'][:1].isdigit() for n in 料.全部('數'))):
        raise 不乘('問句還有別的數')
    return (名, 動, 夠, 袋裝)

def _做的(料們, 行) -> str:
    號, 句 = 語.取欄([行], '有')[0]['號'].split('@')
    料 = 料們[int(句) - 1]
    動 = [r['號'] for r in 料.全部('角') if r['誰'] == 號 and r['角色'] == '受']
    return next((料.動的[v]['原形'] for v in 動 if 料.類.get(v) not in ('有', '是')), '')

def 答(題: str) -> tuple:
    from . import 傳行
    句, 底 = 切成(題)
    try:
        if len(句) < 2:
            raise 不乘('只有一句')
        名, 動, 夠, 袋裝 = _問幾份(查行(底[-1]))
        _一個人([查行(x) for x in 底])
        t = _題(底[:-1], 傳行.傳(句[:-1], 基本們=底[:-1]).行)
        率們 = [r for r in t.率們 if len(r.每) == 1 and r.每[0][0] == 名]
        if len(率們) != 1 or len(t.率們) != 1:
            raise 不乘(f'一{名}多少，說了 {len(率們)} 次')
        r = 率們[0]
        if 袋裝 and r.物 not in 袋裝:
            raise 不乘(f"問的是裝 {'、'.join(袋裝)} 的，每{名}裝的是 {r.物}")
        量們 = [q for q in t.量們 if _同物(q.物, r.物)]
        if len(量們) != 1 or len(t.量們) != 1:
            raise 不乘(f'{r.物} 一共多少，說了 {len(量們)} 次')
        q = 量們[0]
        for i, 料 in enumerate(t.料, 1):
            if 料.全部('沒讀') or 料.全部('疑'):
                raise 不乘(f'第 {i} 句有字沒讀到')
        if any((v['情形'] not in _真的 for 料 in t.料 for v in 料.動們)):
            raise 不乘('還沒做的')
        if not (夠 and 動['原形'] in (r.動, 'last') or (r.動 and _做的(t.料, q.行) == r.動)):
            raise 不乘('有沒有全部用完，沒說')
        份 = F(q.值) * r.每[0][1] / r.值
        if 份.denominator != 1:
            raise 不乘('除不盡，最後那一份怎麼算沒說')
    except 不乘 as e:
        return (None, str(e), [])
    return (str(份), '', [q.行, r.行])
