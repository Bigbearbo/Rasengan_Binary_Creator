# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語
from 基本.查 import 查行
from .試算_連乘 import 不乘, 切成

def _其餘是什麼(料) -> list:
    們 = {d['號'] for d in 料.全部('用處') if d['哪種'] == '其餘'} | {d['號'] for d in 料.全部('代') if d['線索'] == '其餘'}
    出 = []
    for h in 們:
        for v in 料.動們:
            if h in 料.誰(v['號'], '主') and 料.類.get(v['號']) == '是' and (v['情形'] in ('發生', '沒說')):
                出.append((int(料.卡[h]['位']), {料.字(x).lower() for x in 料.誰(v['號'], '樣') + 料.誰(v['號'], '受')} | {料.卡[x]['原形'].lower() for x in 料.誰(v['號'], '樣') + 料.誰(v['號'], '受') if 料.卡.get(x, {}).get('原形')}))
    return 出

def 答(題: str) -> tuple:
    from . import 傳行
    句, 底 = 切成(題)
    try:
        料們 = [查行(x) for x in 底]
        餘 = [(k, *x) for k, 料 in enumerate(料們) for x in _其餘是什麼(料)]
        if len(句) < 2 or len(餘) != 1 or (not 餘[0][2]):
            raise 不乘('沒有說其餘是什麼')
        餘句, 餘位, 是什麼 = 餘[0]
        if len({料.卡[d['號']]['原形'] for 料 in 料們 for d in 料.全部('提到', 怎麼='名字') if d['號'] in 料.卡}) > 1:
            raise 不乘('不只一個人')
        數們 = [(k, int(n['位']), n) for k, 料 in enumerate(料們) for n in 料.全部('數') if n['位'] and (not (n['值'] == '1' and n['怎麼跟'] == '幾個' and (not n['原字'].isdigit())))]
        問 = [x for x in 數們 if x[2]['值'] == 'x']
        數們 = sorted((x for x in 數們 if x[2]['值'] != 'x'), key=lambda x: x[:2])
        if len(問) != 1 or 問[0][0] != len(句) - 1 or len(數們) < 2 or (not all((n['值'].isdigit() and n['怎麼跟'] in ('幾個', '其中') for _, _, n in 數們))):
            raise 不乘('不是一群和裡面的幾份')
        其中 = next((i for i, (_, _, n) in enumerate(數們) if n['怎麼跟'] == '其中'), 0)
        頭句 = 0
        if 其中 > 1:
            前數, 數們 = (數們[:其中 - 1], 數們[其中 - 1:])
            頭句 = 數們[0][0]
            if sum((k == 頭句 for k, _, _ in 數們)) > 1 or any((k == 頭句 for k, _, _ in 前數)) or any((料們[頭句].類.get(v['號']) not in ('有', '是') for v in 料們[頭句].動們)) or any((料們[k].類.get(v['號']) in ('有', '是') for k, _, _ in 前數 for v in 料們[k].動們)):
                raise 不乘('其中的是哪一群，看不出來')
        if any(((k, p) > (餘句, 餘位) for k, p, _ in 數們)) or any((料.類.get(v['號']) not in ('有', '是') or v['情形'] not in ('發生', '沒說') for 料 in 料們[頭句:] for v in 料.動們)) or any((r['角色'] in ('比', '倍', '每') for 料 in 料們[頭句:] for r in 料.全部('角'))):
            raise 不乘('後來又變了，或在比多少')
        (k0, _, 全), 份 = (數們[0], 數們[1:])
        if any((a['怎麼跟'] == '幾個' and b['怎麼跟'] == '其中' for i, (_, _, a) in enumerate(份) for _, _, b in 份[i + 1:])):
            raise 不乘('其中的是哪一群，看不出來')
        種 = lambda k, n: 料們[k].型別(n['跟'])
        if 全['怎麼跟'] != '幾個' or any((k == k0 and n['怎麼跟'] == '幾個' for k, _, n in 份)) or any((n['怎麼跟'] == '幾個' and 種(k, n) != 種(k0, 全) for k, _, n in 份)):
            raise 不乘('後面那幾個是不是裡面的，看不出來')
        料, h = (料們[-1], 問[0][2]['跟'])
        if any((d['級'] == '比較' for d in 料.全部('字'))):
            raise 不乘('問的不是其餘那一種')
        if not ({料.字(h).lower(), 料.卡.get(h, {}).get('原形', '').lower()} | {m['修'].lower() for m in 料.修.get(h, [])}) & 是什麼 - {''}:
            raise 不乘('問的不是其餘那一種')
        剩 = int(全['值']) - sum((int(n['值']) for _, _, n in 份))
        if 剩 < 0:
            raise 不乘('裡面的比全部還多')
        行們 = [r for _, _, r in 傳行.傳(句, 基本們=底).行 if 語.種類(r) == '有']
    except 不乘 as e:
        return (None, str(e), [])
    return (str(剩), '', 行們)
