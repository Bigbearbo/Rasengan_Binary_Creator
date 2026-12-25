# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
import 螺旋語 as 語
from . import 高低

def 答(題: str) -> tuple:
    import 基本
    import 題文正規
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    底 = [基本.讀(x) for x in 句們]
    全 = [高低.讀(x) for x in 底]
    行們 = [語.改(x, 位=' '.join((f'{w}@{k}' for w in 語.拆(x)[1]['位'].split()))) if 語.種類(x) == '高低' else x for k, y in enumerate(全, 1) for x in y]
    求 = 語.取欄(行們, '求高低')
    if not 求:
        return (None, '不歸它', [])
    if (錯 := 語.取(行們, '不懂')):
        return (None, 錯[0], 行們)
    if not all(全) or len(求) != 1 or (not 語.取(全[-1], '求高低')):
        return (None, '有一句不是在講高低，或不是剛好一問在最後', 行們)
    if (因 := _不行(底, 行們, 求[0])):
        return (None, 因, 行們)
    值, 首 = (None, None)
    for y in 全:
        for x in y:
            if 語.種類(x) != '高低':
                continue
            if 語.拆(x)[1]['怎樣'] == '在':
                值 = F(語.拆(x)[1]['值'])
                首 = 值 if 首 is None else 首
            else:
                if 值 is None:
                    return (None, '從哪裡開始，沒說', 行們)
                值 += F(語.拆(x)[1]['值'])
    if 值 is None:
        return (None, '一個位置都沒說', 行們)
    if 求[0]['何'] == '現在':
        return (str(值), '', 行們)
    if 求[0]['何'] in ('下面', '上面'):
        幾 = -值 if 求[0]['何'] == '下面' else 值
        return (str(幾), '', 行們) if 幾 >= 0 else (None, f"問在{求[0]['何']}幾，其實不在{求[0]['何']}", 行們)
    差 = (值 - 首) * (1 if 求[0]['何'] == '升' else -1)
    return (str(差), '', 行們) if 差 > 0 else (None, '問升了多少，其實沒有升', 行們)

def _不行(底, 行們, 求) -> str:
    動 = 語.取欄(行們, '高低')
    if len({d['刻度'] for d in 動} | {求['刻度']}) != 1 or len({d['單位'] for d in 動}) != 1:
        return '不是同一種刻度、同一種單位'
    人 = {d['原形'] for y in 底 for d in 語.取欄(y, '詞') if d['原字'][:1].isupper() and d['型別'] in ('人', '地方') and (d['原形'].lower() not in ('celsius', 'fahrenheit'))}
    if len(人) > 1:
        return f"講了兩個：{'、'.join(sorted(人))}"
    表 = 高低.字表()
    不算 = {w for k in ('刻度', '單位') for 們 in 表[k].values() for w in 們} | set(表['零點']) | {'celsius', 'fahrenheit'}
    東西 = {d['原形'].lower() for y in 底 for a in 語.取欄(y, '角') if a['角色'] in ('主', '受', '內', '屬') for d in 語.取欄(y, '詞') if d['號'] == a['誰'] and d['型別'] != '時間' and (d['原形'].lower() not in 不算)}
    if len(東西) > 1:
        return f"講了好幾個東西：{'、'.join(sorted(東西))}"
    if (時 := set(求['時'].split())):
        末 = {w for d in 語.取欄(底[-2], '詞') + 語.取欄(底[-2], '字') for w in (d['原字'].lower(), d['原形'].lower())}
        if not 時 <= 末:
            return f"問的是 {'、'.join(sorted(時))} 的時候，最後一句不是那時"
    return ''
