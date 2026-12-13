# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句共用 as QC
from 說式 import 數 as _說數
呼 = Z.呼
_行, _常識, _句 = (QC.卡行解析, QC.常識行, QC.取問句)
_數字 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}
分攤句 = re.compile('\\b(?:split|splits|divide|divides|share|shares)\\b[^.?!]*?\\bwith (?:his|her|their|my) (?:(\\d+|one|two|three|four|five|six|seven|eight|nine|ten) )?([a-z]+)')
_問錢 = re.compile('\\b(pay|pays|paid|spend|spends|spent|cost|costs)\\b')
_問別 = re.compile('\\b(each|left|remain|remaining|more|less|fewer|per)\\b')
_事件 = QC.事件名 - {'buy'}

class 拒(Exception):
    pass

def 有分攤句(原文們):
    return any((分攤句.search(' '.join(str(s or '').lower().split())) for s in 原文們))

def 答(lines):
    try:
        r = _答(list(lines))
        return _說數.交(r, [str(l) for l in lines], r.pop('_說', None), 格式=_格式)
    except 拒 as e:
        return {'status': '拒', 'reason': '分攤：' + str(e)}

def _格式(v):
    return str(v.numerator) if v.denominator == 1 else str(float(v)) if (v * 100).denominator == 1 else f'{v.numerator}/{v.denominator}'

def _單(w):
    return Z.單數(str(w).strip().lower())

def _答(lines):
    原 = _說數.源卡([str(l) for l in lines])
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1:
        raise 拒('所求不是一行')
    問 = ' '.join(_句(asks[0][1]).lower().split())
    if (m := _問別.search(問)):
        raise 拒(f'問句是別的形狀（{m.group(1)}）')
    事 = [(i, t, 尾) for i, (t, 尾) in enumerate(原) if t.名 not in ('ask', '參考算法')]
    句們 = {' '.join(_句(尾).lower().split()) for _, _, 尾 in 事}
    中 = [m for s in 句們 for m in [分攤句.search(s)] if m]
    if len(中) != 1:
        raise 拒(f'分攤句不是剛好一句（{len(中)}）')
    數字, 誰 = (中[0].group(1), _單(中[0].group(2)))
    if any((t.名 in _事件 for _, t, _ in 事)):
        raise 拒('卡上有 buy 以外的事件')
    用 = set()
    n = None
    if 數字:
        n = F(_數字.get(數字, None) or int(數字))
    for i, t, 尾 in 事:
        if t.名 == 'have' and len(t) >= 3 and Z.是數(t[2]) and (_單(t[1]) == 誰):
            v = _說數.數值(t[2])
            if n is not None and v != n:
                raise 拒('句子和卡上的人數不一樣')
            n = v
            用.add(i)
    for i, t, 尾 in 事:
        if t.名 == 'count' and len(t) == 2 and (_單(t[1]) == 誰):
            用.add(i)
    if n is None:
        if 中[0].group(2).endswith('s'):
            raise 拒(f'同分的人是複數（{中[0].group(2)}）卻沒寫幾個')
        n = _說數.常數(1, '一')
    單價, 數量 = ({}, {})
    for i, t, 尾 in 事:
        if t.名 == 'price' and len(t) >= 2 and Z.是數(t[1]) and all((str(x).strip().lower() in ('each', 'unit', '-', '—') for x in t[2:])):
            單價[_單(t[0])] = (i, _說數.數值(t[1]))
        elif t.名 == 'buy' and len(t) == 3 and Z.是數(t[2]):
            數量[_單(t[1])] = (i, _說數.數值(t[2]))
    if _問錢.search(問):
        if not 單價:
            raise 拒('問錢卻沒有單價')
        總 = F(0)
        for 物, (i, p) in 單價.items():
            用.add(i)
            q = 1
            if 物 in 數量:
                j, q = 數量[物]
                用.add(j)
            總 += q * p
        式 = f"({' + '.join((f'{數量.get(o, (0, 1))[1]} × {p}' for o, (_, p) in 單價.items()))}) ÷ (1 + {n})"
    else:
        有 = [(i, t) for i, t, 尾 in 事 if t.名 == 'have' and len(t) >= 3 and Z.是數(t[2]) and (i not in 用) and (not _常識(尾))]
        if len(有) != 1:
            raise 拒(f'自己那一份的總量不是剛好一行（{len(有)}）')
        i, t = 有[0]
        總 = _說數.數值(t[2])
        用.add(i)
        式 = f'{t[2]} ÷ (1 + {n})'
    沒用 = [t for i, t, 尾 in 事 if i not in 用 and any((Z.是數(a) for a in t)) and (not _常識(尾))]
    if 沒用:
        raise 拒(f'有數的行沒用到（{Z._印(沒用[0])[:40]}）')
    v = 總 / (1 + n)
    if v <= 0:
        raise 拒('一份不是正數')
    s = str(v.numerator) if v.denominator == 1 else str(float(v)) if (v * 100).denominator == 1 else f'{v.numerator}/{v.denominator}'
    return {'status': 'ok', 'value': s, '積木': '分攤', '式': 式, '_說': v, '依據': f'分攤句：和 {n} 個 {誰} 平分'}
