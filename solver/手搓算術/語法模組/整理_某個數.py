# -*- coding: utf-8 -*-
import re
import 螺旋語 as 語
from 概念.某個數 import 是那個數
from 看表 import 指揮帳

def 讀(問的基本行: list, 行們: list) -> list:
    帳 = 指揮帳(行們)
    只, 變, 完 = 是那個數(帳)
    問 = next((d['原問句'] for d in 語.取欄(問的基本行, '問法')), '')
    數們 = [d for d in 語.取欄(問的基本行, '數') if d['位'] != '' and d['值'] != 'x' and (d['原字'].lower() not in ('a', 'an', 'number'))]
    if not 只 or not 變 or 數們 or re.search('(?i)\\bpercent|\\bjust before\\b|\\bhow (?:many|much)\\b', 問):
        return []
    原 = [g for g in 帳.事實 if g[0] == '量值' and ('原' in str(g) or g[2] == 't0')]
    if 完 == bool(原):
        return []
    變們 = [g for g in 帳.事實 if g[0] == '升降']
    第幾 = max((int(x.split('｜')[1]) for x in 行們 if x.startswith('句｜')), default=0) + 1
    時, 那時 = (f't{max((int(g[2][1:]) for g in 變們))}', '現') if 原 else ('t0', '原')
    return [f'(量值 S{第幾}.1 {時} {變們[0][3]} 無 自己 無 x (性質 那時 {那時}))']
