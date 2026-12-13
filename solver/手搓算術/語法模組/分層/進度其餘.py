# -*- coding: utf-8 -*-
import re
import sys
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句共用 as QC
from 分層 import 部分 as P
from 分層 import 利潤 as _利
from 說式 import 數 as _說數
呼 = Z.呼
開 = '--不要A3進度其餘' not in sys.argv
_問差 = re.compile('\\bhow (much|many)\\b.*\\b(longer|more)\\b')
_問禁 = re.compile('\\b(than|each|per|total|altogether|average)\\b')
_百 = re.compile('(\\d+(?:\\.\\d+)?)\\s*(?:%|percent\\b)')
_滿 = re.compile('\\b(fully|full|complete|completely)\\b')

class 拒(Exception):
    pass

def 答(lines):
    try:
        r = _答(list(lines))
    except 拒 as e:
        return {'status': '拒', 'reason': '進度其餘：' + str(e)}
    return _說數.交(r, [str(l) for l in lines], r.pop('_說', None), 格式=lambda z: str(z.numerator) if z.denominator == 1 else str(float(z)))

def _句數(字, 尾, lines):
    for l in lines:
        s = str(l)
        if 尾 and str(尾).strip() and (str(尾).strip() in s) and re.search('(?<![\\w.])' + re.escape(字) + '(?![\\w])', s):
            return _說數.數值(_說數.句字(字, s))
    return F(字)

def _答(lines):
    if not 開:
        raise 拒('開關關著')
    原 = _說數.源卡([str(l) for l in lines])
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1:
        raise 拒('所求不是剛好一個')
    問 = ' ' + QC.問句段(QC.取問句(asks[0][1])).lower() + ' '
    if not _問差.search(問):
        raise 拒('問的不是還差多少')
    if (m := _問禁.search(問)):
        raise 拒(f'問句是別的形狀（{m.group(0)}）')
    進度 = []
    for t, 尾 in 原:
        if t.名 in ('ask', '參考算法') or QC.常識行(尾):
            continue
        if not any((Z.是數(a) or isinstance(a, 呼) for a in t)):
            continue
        if t.名 == 'rate' and len(t) >= 4 and (str(t[3]).strip().lower() == 'percent') and (str(t[1]).strip().lower() != 'percent'):
            進度.append((t, 尾))
            continue
        raise 拒(f'有別的有數行（{Z._印(t)[:40]}）')
    if len(進度) != 1:
        raise 拒('進度行不是剛好一行')
    t, 尾 = 進度[0]
    句 = _利._句(尾).lower()
    v = t[2]
    百們 = _百.findall(句)
    if len(百們) != 1:
        raise 拒('進度句的百分比不是剛好一個')
    p = _句數(百們[0], 尾, lines)
    if isinstance(v, 呼):
        if v.名 != 'div' or len(v) != 2 or (not all((Z.是數(x) for x in v))):
            raise 拒(f'每 % 的量讀不懂（{Z._印(v)}）')
        a, b = (_說數.數值(v[0]), Z.數值(v[1]))
        if b != p:
            raise 拒('div 的分母不是句子裡的百分比')
    elif Z.是數(v):
        a = _說數.數值(v) * p
    else:
        raise 拒('每 % 的量讀不懂')
    if not 0 < p < 100 or a <= 0:
        raise 拒('進度不在 0～100%')
    if not any((F(x) == a for x in re.findall('\\d+(?:\\.\\d+)?', 句.replace(',', '')))):
        raise 拒(f'句子裡沒寫做了多少（{a}）')
    目們 = _百.findall(問)
    if len(目們) == 1:
        T = _句數(目們[0], asks[0][1], lines)
    elif not 目們 and _滿.search(問):
        T = F(100)
    else:
        raise 拒('問句的目標進度讀不出')
    if not p < T <= 100:
        raise 拒('目標進度不在 p～100%')
    整體 = a / (p / 100)
    r = 整體 * P.其餘比(p / 100) if T == 100 else 整體 * (T - p) / 100
    值 = str(r.numerator) if r.denominator == 1 else str(float(r))
    return {'status': 'ok', 'value': 值, '積木': '進度其餘', '式': f'{a} ÷ {p}% × ({T}% − {p}%)', '_說': r, '依據': f'整體＝做了的量 ÷ 進度；還差＝整體 × 其餘比（部分.其餘比）；問句：{問.strip()[:60]}'}
