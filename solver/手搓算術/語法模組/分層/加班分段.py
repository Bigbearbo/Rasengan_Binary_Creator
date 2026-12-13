# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句共用 as QC
from 分層 import 詞表 as _W
from 分層.分段層 import 門檻內值, 超過值
from 說式 import 數 as _說數
呼 = Z.呼
_錢 = set(_W.錢核心 | _W.錢複數)
_問賺 = re.compile('\\b(make|makes|made|earn|earns|earned|income|paid|pay|get|gets|total|in all|altogether|how much money)\\b')
_問別 = re.compile('\\b(more|less|difference|how many hours|left|save|spend|per hour|each hour|average)\\b')
_時 = {'hour', 'hours', 'hr', 'hrs'}

class 拒(Exception):
    pass

def 答(lines):
    try:
        return _交(_答(list(lines)), lines)
    except 拒 as e:
        第一 = str(e)
    try:
        from 分層 import 正版卡翻譯 as T, 拆所求 as S
        ls, _, 狀 = S.拆卡(T.翻([str(l) for l in lines]))
        if 狀 in ('拆好', '已是求什麼'):
            return _交(_答(list(ls)), ls)
    except 拒:
        pass
    except Exception:
        pass
    return {'status': '拒', 'reason': '加班分段：' + 第一}

def _交(r, lines):
    return _說數.交(r, [str(l) for l in lines], r.pop('_說', None), 格式=lambda v: str(v.numerator) if v.denominator == 1 else str(float(v)))

def _s(w):
    return QC.單數小寫(str(w).replace('_', ' '))

def _答(lines):
    原 = _說數.源卡([str(l) for l in lines])
    原句 = ' '.join((QC.取問句(尾) for _, 尾 in 原)).lower()
    if 'overtime' not in 原句:
        raise 拒('原句沒說到 overtime')
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], 呼)):
        raise 拒('所求不是一個 P(…)')
    Q, Q尾 = (asks[0][0][0], asks[0][1])
    格 = [s.strip().lower() for s in str(Q[1]).split('·')] if len(Q) >= 2 and str(Q[0]).strip() == '名值' else [_s(Q[1]) if len(Q) >= 2 else '']
    句 = ' '.join(QC.問句段(QC.取問句(Q尾)).split())
    if not set(格) & _錢 and (not re.search('\\bhow much money\\b', 句)):
        raise 拒('所求不是錢')
    if not _問賺.search(句):
        raise 拒('問句不是問賺多少')
    if (m := _問別.search(句)):
        raise 拒(f'問句是別的形狀（{m.group(1)}）')
    門, 時薪, 底薪, 加, 工, 每天, 天數 = ([], [], [], [], [], [], [])
    for t, 尾 in 原:
        if t.名 in ('ask', '參考算法') or QC.常識行(尾):
            continue
        a = [str(x).strip() for x in t]
        al = [x.lower() for x in a]
        if t.名 == 'threshold' and len(t) >= 3 and (_s(t[1]) in _時) and Z.是數(t[2]):
            門.append(_說數.數值(t[2]))
        elif t.名 == 'work' and len(t) >= 3 and (_s(t[1]) in _時) and Z.是數(t[2]):
            工.append(_說數.數值(t[2]))
        elif t.名 == 'rate' and len(t) >= 4 and (_s(t[1]) in _錢):
            單 = _s(t[3])
            if _s(t[0]) == 'overtime' or 單 == 'overtime hour':
                加.append(t[2])
            elif 單 in ('hour', 'regular hour') and Z.是數(t[2]):
                時薪.append(_說數.數值(t[2]))
            else:
                raise 拒(f'錢的率讀不懂（{Z._印(t)[:40]}）')
        elif t.名 == 'rate' and len(t) >= 4 and (_s(t[1]) in _時) and (_s(t[3]) == 'day') and Z.是數(t[2]):
            每天.append(_說數.數值(t[2]))
        elif t.名 == 'have' and len(t) >= 3 and (al[0] == '名值') and Z.是數(t[2]):
            段 = [s.strip().lower() for s in a[1].split('·')]
            if 段[0] == 'threshold' and set(段) & _時:
                門.append(_說數.數值(t[2]))
            elif 段[0] == 'work' and set(段) & _時:
                工.append(_說數.數值(t[2]))
            else:
                raise 拒(f'名值行讀不懂（{a[1][:30]}）')
        elif t.名 == 'have' and len(t) >= 3 and Z.是數(t[2]) and (not isinstance(t[0], 呼)):
            主, 物 = (_s(t[0]), _s(t[1]))
            if 物 in _時 and 主 in ('shift', 'week', 'day', 'workday', 'regular'):
                門.append(_說數.數值(t[2]))
            elif 物 in _時:
                工.append(_說數.數值(t[2]))
            elif 物 in _錢:
                底薪.append(_說數.數值(t[2]))
            elif 物 == 'day':
                天數.append(_說數.數值(t[2]))
            else:
                raise 拒(f'有數的行不是工時／門檻／薪水（{Z._印(t)[:40]}）')
        elif any((Z.是數(x) or isinstance(x, 呼) for x in t)):
            raise 拒(f'有別的有數行（{Z._印(t)[:40]}）')
    if len(門) != 1:
        raise 拒(f'門檻不是剛好一個（{len(門)}）')
    if len(加) != 1:
        raise 拒(f'加班時薪不是剛好一個（{len(加)}）')
    if len(時薪) + len(底薪) != 1:
        raise 拒('一般時薪／底薪不是剛好一個')
    T = 門[0]
    r1 = 時薪[0] if 時薪 else None

    def 算(v):
        if Z.是數(v):
            return _說數.數值(v)
        if isinstance(v, 呼) and v.名 == 'rate':
            if r1 is None:
                raise 拒('加班時薪引用時薪，卡上卻沒有時薪')
            return r1
        if isinstance(v, 呼) and v.名 in ('add', 'mul') and (len(v) >= 2):
            xs = [算(x) for x in v]
            if v.名 == 'add':
                return sum(xs, F(0))
            r = F(1)
            for x in xs:
                r *= x
            return r
        raise 拒('加班時薪的式子讀不懂')
    r2 = 算(加[0])
    if 每天 or 天數:
        if len(每天) != 1 or len(天數) != 1 or 工:
            raise 拒('每天工時／天數要各一筆、而且沒有別的工時')
        段們 = [每天[0]] * int(天數[0]) if 天數[0].denominator == 1 else None
        if not 段們:
            raise 拒('天數不是整數')
    else:
        段們 = 工
    if not 段們 or any((h <= 0 for h in 段們)):
        raise 拒('沒有工時')
    if not any((h > T for h in 段們)):
        raise 拒('沒有一段超過門檻（不是加班題）')
    總, 式 = (F(0), [])
    for h in 段們:
        正, 超 = (門檻內值(h, T), 超過值(h, T))
        前 = 底薪[0] if 底薪 else 正 * r1
        if 底薪 and h < T:
            raise 拒('底薪題卻沒做滿門檻')
        總 += 前 + 超 * r2
        式.append(f"{(QC.分數字(底薪[0]) if 底薪 else QC.分數字(正) + ' × ' + QC.分數字(r1))} + {QC.分數字(F(超))} × {QC.分數字(r2)}")
    s = str(總.numerator) if 總.denominator == 1 else str(float(總))
    return {'status': 'ok', 'value': s, '積木': '加班分段', '式': ' ＋ '.join((f'({x})' for x in 式)), '_說': 總, '依據': f'門檻 {QC.分數字(T)} 小時；{len(段們)} 段工時'}
