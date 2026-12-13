# -*- coding: utf-8 -*-
import re
import sys
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句共用 as QC
from 分層 import 詞表 as _W
from 分層.分段層 import 超過值
from 說式 import 數 as _說數
呼 = Z.呼
_錢 = set(_W.錢核心 | _W.錢複數) | {'usd', 'cost', 'price', 'pay', 'spend', 'total'}
_問付 = re.compile('\\b(pay|pays|paid|spend|spends|spent|cost|costs|in all|total|altogether|how much money|how much)\\b')
_問付別 = re.compile('\\b(save|saves|saved|saving|savings|difference|more|less|left|change|remain|remaining|profit|earn|make)\\b')
_問段別 = re.compile('\\b(more|less|difference|average|left|remain|remaining|percent|percentage|each|per)\\b')
實體段開 = '--不要缺積木分段實體' not in sys.argv
_段字 = {'first', 'next', 'rest', 'remaining', 'remainder', 'last', 'second', 'third', 'other', 'following', 'final', 'later', 'initial'}

class 拒(Exception):
    pass

def 答(lines):
    try:
        return _答(list(lines))
    except 拒 as e:
        第一 = str(e)
    try:
        from 分層 import 正版卡翻譯 as T, 拆所求 as S
        ls, _, 狀 = S.拆卡(T.翻([str(l) for l in lines]))
        if 狀 in ('拆好', '已是求什麼'):
            return _答(list(ls))
    except 拒:
        pass
    except Exception:
        pass
    return {'status': '拒', 'reason': '分段計價：' + 第一}

def _s(w):
    return QC.單數小寫(str(w).replace('_', ' '))

def _值(a):
    return _說數.數值(a) if Z.是數(a) else None

def _字(F_):
    return str(F_.numerator) if F_.denominator == 1 else str(float(F_))

def _答(lines):
    r = _答一(lines)
    return _說數.交(r, [str(l) for l in lines], r.pop('_說', None), 格式=_字)

def _答一(lines):
    原 = _說數.源卡(lines)
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], 呼)):
        raise 拒('所求不是一個 P(…)')
    Q, Q尾 = (asks[0][0][0], asks[0][1])
    句 = ' '.join(QC.問句段(QC.取問句(Q尾)).split())
    事 = [(i, t, 尾) for i, (t, 尾) in enumerate(原) if t.名 not in ('ask', '參考算法')]
    有門檻 = any((t.名 in ('threshold', 'discount') or (t.名 == 'have' and str(t[0]).strip() == '名值' and (str(t[1]).split('·')[0].strip().lower() in ('threshold', 'discount'))) or (t.名 == 'price' and _s(t[0]) == 'discount') for _, t, _ in 事))
    if 有門檻:
        return _門檻折扣(Q, 句, 事)
    return _分段率量(Q, 句, 事)

def _門檻折扣(Q, 句, 事):
    if Q.名 != 'have' or len(Q) < 3 or str(Q[2]).strip() not in ('?', '？'):
        raise 拒('所求不是 have(…, ?)')
    格 = {s.strip().lower() for s in str(Q[1]).split('·')} if str(Q[0]).strip() == '名值' else {_s(Q[1])}
    if not 格 & _錢:
        raise 拒('所求不是錢')
    if not _問付.search(句):
        raise 拒('問句不是問付多少')
    if (m := _問付別.search(句)):
        raise 拒(f'問句是別的形狀（{m.group(1)}）')
    單價, 數量, 門, 折, 折每, 用 = ({}, {}, [], [], [], set())
    for i, t, 尾 in 事:
        名 = t.名
        a = [str(x).strip().lower() for x in t]
        if 名 == 'threshold' and len(t) >= 3 and (_值(t[2]) is not None):
            門.append((i, _s(t[1]), _值(t[2]), set(a[3:])))
        elif 名 == 'discount' and len(t) >= 3 and (_值(t[2]) is not None):
            折.append((i, _值(t[2]), set(a[3:])))
        elif 名 == 'price' and len(t) >= 2 and (_s(t[0]) == 'discount') and isinstance(t[1], 呼):
            折每.append((i, t[1]))
        elif 名 == 'price' and len(t) >= 2 and (not isinstance(t[0], 呼)):
            v = t[2] if len(t) >= 3 and a[1] in _錢 else t[1]
            if _值(v) is None:
                raise 拒(f'單價不是數（{Z._印(t)[:40]}）')
            單價[_s(t[0])] = (i, _值(v))
        elif 名 == 'buy' and len(t) == 3 and (_值(t[2]) is not None):
            數量[_s(t[1])] = (i, _值(t[2]))
        elif 名 == 'have' and len(t) >= 3 and (a[0] == '名值') and (_值(t[2]) is not None):
            段 = [s.strip().lower() for s in str(t[1]).split('·')]
            if 段[0] == 'threshold':
                門.append((i, _s(段[2]) if len(段) > 2 else '', _值(t[2]), set(段[3:])))
            elif 段[0] == 'discount':
                折.append((i, _值(t[2]), set(段[2:])))
            elif 段[0] == 'buy' and len(段) == 3:
                數量[_s(段[2])] = (i, _值(t[2]))
            else:
                raise 拒(f'名值行讀不懂（{t[1][:30]}）')
        elif 名 == 'have' and len(t) >= 3 and isinstance(t[2], 呼) and (t[2].名 == 'sub') and ('discount' in _s(t[1]).split()):
            x, n = (t[2][0], _值(t[2][1]) if len(t[2]) == 2 else None)
            if not (isinstance(x, 呼) and x.名 == 'have' and (n is not None)):
                raise 拒('折扣張數的算式讀不懂')
            門.append((i, _s(x[1]), n, {'over', 'count'}))
        elif 名 == 'have' and len(t) >= 3 and (_值(t[2]) is not None) and (not isinstance(t[0], 呼)):
            if QC.常識行(尾) or (_s(t[0]), _s(t[1])) in (('percent', 'whole'), ('whole', 'part')):
                用.add(i)
                continue
            數量[_s(t[1])] = (i, _值(t[2]))
        elif any((Z.是數(x) or isinstance(x, 呼) for x in t)):
            if QC.常識行(尾):
                用.add(i)
                continue
            raise 拒(f'有數的行不是單價／數量／門檻／折扣（{Z._印(t)[:40]}）')
    if len(門) != 1:
        raise 拒(f'門檻不是剛好一個（{len(門)}）')
    if len(折) + len(折每) != 1:
        raise 拒('折扣不是剛好一個')
    if len(單價) != 1:
        raise 拒(f'單價不是剛好一樣（{len(單價)}）')
    物, (pi, p) = next(iter(單價.items()))
    對數 = [k for k in 數量 if k == 物 or k.split()[-1:] == 物.split()[-1:]]
    if len(數量) != 1 or len(對數) != 1:
        raise 拒('數量對不上單價那一樣')
    qi, n = 數量[對數[0]]
    用 |= {pi, qi}
    總 = n * p
    gi, 門物, T, 標 = 門[0]
    用.add(gi)
    if T <= 0:
        raise 拒('門檻不是正數')
    切張 = 門物 and (門物 == 物 or 門物.split()[-1:] == 物.split()[-1:]) and (not 標 & _錢)
    if 折:
        di, r, 折標 = 折[0]
        用.add(di)
        比 = r / 100 if 'percent' in 折標 or r >= 1 else r
        if not 0 < 比 < 1:
            raise 拒('折扣比例不在 0～1 之間')
        每 = 比 * p if 切張 else 比
    else:
        di, v = 折每[0]
        用.add(di)
        if not (isinstance(v, 呼) and v.名 == 'mul' and (len(v) == 2)):
            raise 拒('每張折多少的算式讀不懂')
        r = next((_值(x) for x in v if _值(x) is not None), None)
        引 = [x for x in v if isinstance(x, 呼) and x.名 == 'price' and (_s(x[0]) == 物)]
        if r is None or not 引 or (not 0 < r < 1):
            raise 拒('每張折多少的算式讀不懂')
        if not 切張:
            raise 拒('每張折多少，門檻卻不是張數')
        每 = r * p
    沒用 = [i for i, t, 尾 in 事 if i not in 用 and any((Z.是數(x) or isinstance(x, 呼) for x in t))]
    if 沒用:
        raise 拒('有數的行沒用到')
    切量 = n if 切張 else 總
    超 = 超過值(切量, T)
    if 超 <= 0:
        raise 拒('沒有超過門檻（不是分段題）')
    值 = 總 - 超 * 每
    if 值 < 0:
        raise 拒('折完是負的')
    式 = f'{_字(n)} × {_字(p)} − {_字(F(超))} × {_字(每)}'
    return {'status': 'ok', 'value': _字(值), '積木': '分段計價', '式': 式, '_說': 值, '依據': f"門檻折扣：門檻 {_字(T)}（切{('張數' if 切張 else '總額')}）"}

def _是段(w):
    return bool(set(_s(w).split()) & _段字)
其餘段開 = '--不要A3分段其餘段' not in sys.argv

def _找其餘段(實體率, 參, 率):
    無量 = [x for x in 實體率 if ('have', x[1], x[3]) not in 參]
    if len(無量) != 1 or not 率:
        return None
    i0, E0, Y0, U0, v0 = 無量[0]
    if E0 in 率 or any((rs[0][1][2] != U0 for rs in 率.values())):
        return None
    段字們 = [set(E.split()) for E in 率]
    全 = [(鍵, 值) for 鍵, 值 in 參.items() if 鍵[0] == 'have' and 鍵[2] == U0 and (鍵[1] not in 率) and (鍵[1] != E0) and all((w <= set(鍵[1].split()) for w in 段字們)) and (len(鍵[1].split()) > max((len(w) for w in 段字們)))]
    if len(全) != 1:
        return None
    (_, W, _), (wi, wv, _) = 全[0]
    return (E0, i0, Y0, U0, v0, wi, wv)

def _分段率量(Q, 句, 事):
    if Q.名 != 'have' or len(Q) < 3 or str(Q[2]).strip() not in ('?', '？') or (str(Q[0]).strip() == '名值'):
        raise 拒('所求不是 have(主, 物, ?)')
    if (m := _問段別.search(句)):
        raise 拒(f'問句是別的形狀（{m.group(1)}）')
    if not re.search('\\b(how many|how much|how far|total|in all|altogether)\\b', 句):
        raise 拒('問句不是問一共多少')
    率, 實體率, 參, 用 = ({}, [], {}, set())
    其餘段 = None
    for i, t, 尾 in 事:
        a = [str(x).strip().lower() for x in t]
        常 = QC.常識行(尾)
        if t.名 == 'rate' and len(t) >= 5 and _是段(t[4]) and (not isinstance(t[0], 呼)):
            段 = _s(t[4])
            率.setdefault(段, []).append((i, ('rate', _s(t[1]), _s(t[3])), t[2]))
        elif t.名 == 'subset' and len(t) == 3 and (_值(t[2]) is not None) and _是段(t[0]):
            段字 = _s(t[0]).split()
            段 = ' '.join((w for w in 段字 if w in _段字))
            U = ' '.join((w for w in 段字 if w not in _段字))
            r = _值(t[2])
            if r > 1:
                r = r / 100
            率.setdefault(段, []).append((i, ('subset', U, _s(t[1])), r))
        elif t.名 in ('have', 'rate') and len(t) >= (4 if t.名 == 'rate' else 3) and (not isinstance(t[0], 呼)) and (a[0] != '名值') and (not isinstance(t[1], 呼)):
            鍵 = (t.名, _s(t[0]), _s(t[1])) + ((_s(t[3]),) if t.名 == 'rate' else ())
            if 鍵 in 參:
                raise 拒(f'同一格有兩行（{鍵}）')
            參[鍵] = (i, t[2], 常)
            if 實體段開 and t.名 == 'rate' and (len(t) == 4 or a[4] in ('-', '—', '')) and (not 常) and (_s(t[0]) not in QC.群體主人):
                實體率.append((i, _s(t[0]), _s(t[1]), _s(t[3]), t[2]))
        elif any((Z.是數(x) or isinstance(x, 呼) for x in t)):
            if 常:
                用.add(i)
                continue
            raise 拒(f'有數的行不是段量／段率（{Z._印(t)[:40]}）')
    模式 = '段名'
    if not 率 and 實體段開:
        for i, E, Y, U, v in 實體率:
            if ('have', E, U) in 參:
                率.setdefault(E, []).append((i, ('rate', Y, U), v))
        模式 = '實體'
        if 其餘段開 and 率:
            其餘段 = _找其餘段(實體率, 參, 率)
            if 其餘段:
                E0, i0, Y0, U0, v0, _, _ = 其餘段
                率[E0] = [(i0, ('rate', Y0, U0), v0)]
    量 = {}
    for 段, rs in 率.items():
        if 其餘段 and 段 == 其餘段[0]:
            continue
        U = rs[0][1][2] if rs[0][1][0] == 'rate' else rs[0][1][1]
        鍵 = ('have', 段, U)
        if 鍵 not in 參:
            raise 拒(f'段 {段} 沒有量（have({段}, {U}, …)）')
        量[段] = [(參[鍵][0], U, 參[鍵][1])]
    if len(量) + (1 if 其餘段 else 0) < 2:
        raise 拒(f'段不到兩個（{模式}：{sorted(量)}）')
    段行 = {x[0] for 段 in 率 for x in 率[段]} | {x[0] for 段 in 量 for x in 量[段]}

    def 算(v, 深=0):
        if isinstance(v, F):
            return v
        if _值(v) is not None:
            return _值(v)
        if 深 > 6:
            raise 拒('段量算式太深')
        if isinstance(v, 呼) and v.名 in ('have', 'rate') and (len(v) >= 3) and (str(v[2]).strip() in ('?', '？')):
            鍵 = (v.名, _s(v[0]), _s(v[1])) + ((_s(v[3]),) if v.名 == 'rate' and len(v) >= 4 else ())
            if 鍵 not in 參:
                raise 拒(f'段量算式引用不到（{鍵}）')
            j, w, _ = 參[鍵]
            用.add(j)
            return 算(w, 深 + 1)
        if isinstance(v, 呼) and v.名 in ('add', 'sub', 'mul', 'div') and (len(v) >= 2):
            xs = [算(x, 深 + 1) for x in v]
            if v.名 == 'add':
                return sum(xs, F(0))
            if v.名 == 'sub':
                return xs[0] - sum(xs[1:], F(0))
            if v.名 == 'div':
                if len(xs) != 2 or xs[1] == 0:
                    raise 拒('段量算式除以 0')
                return xs[0] / xs[1]
            r = F(1)
            for x in xs:
                r *= x
            return r
        raise 拒('段量算式讀不懂')
    if 其餘段:
        E0, i0, Y0, U0, v0, wi, wv = 其餘段
        剩 = 算(wv) - sum((算(x[2]) for 段 in 量 for x in 量[段]), F(0))
        if 剩 <= 0:
            raise 拒(f'其餘段 {E0} 的量不是正數（整段 − 其他段＝{_字(剩)}）')
        量[E0] = [(wi, U0, 剩)]
        段行.add(wi)
    其他 = [(i, 鍵[1], 鍵[2], w, 常) for 鍵, (i, w, 常) in 參.items() if i not in 段行]
    出, 總, 式, 段量和, 段單位 = (set(), F(0), [], F(0), set())
    for 段 in 量:
        if len(量[段]) != 1 or len(率[段]) != 1:
            raise 拒(f'段 {段} 的量或率不是剛好一個')
        qi, U, v = 量[段][0]
        ri, (種, 甲, 乙), r = 率[段][0]
        r = r if isinstance(r, F) else 算(r)
        q = 算(v)
        if q <= 0:
            raise 拒(f'段 {段} 的量不是正數')
        if 種 == 'rate':
            if 乙 != U:
                raise 拒(f'段 {段} 的率分母（{乙}）和量的單位（{U}）不同')
            出.add(甲)
        else:
            if 甲 and 甲 != U:
                raise 拒(f'段 {段} 的子集單位（{甲}）和量的單位（{U}）不同')
            出.add((U, 乙))
        用 |= {qi, ri}
        段單位.add(U)
        段量和 += q
        總 += q * r
        式.append(f'{_字(q)} × {_字(r)}')
    if len(出) != 1:
        raise 拒('各段吐的詞不同')
    吐 = next(iter(出))
    物 = _s(Q[1])
    if isinstance(吐, tuple):
        標 = {_s(x) for x in list(Q)[3:]}
        if 物 != 吐[0] or 吐[1] not in 標:
            raise 拒(f'所求（{物}）對不上各段吐的（{吐[0]} {吐[1]}）')
    elif 物 != 吐:
        raise 拒(f'所求（{物}）對不上各段吐的（{吐}）')
    for i, 主, 物2, v, 常 in 其他:
        if i in 用 or 常:
            continue
        if 物2 in 段單位 and _值(v) is not None and (_值(v) == 段量和):
            用.add(i)
            continue
        if _值(v) is None and (not isinstance(v, 呼)):
            continue
        raise 拒(f'有數的行沒用到（{主}, {物2}）')
    if 總 <= 0:
        raise 拒('答案不是正數')
    if isinstance(吐, tuple) and 總.denominator != 1:
        raise 拒('個數不是整數')
    return {'status': 'ok', 'value': _字(總), '積木': '分段計價', '式': ' + '.join(式), '_說': 總, '依據': f"分段率×量：{len(量)} 段（{'、'.join(量)}）"}
