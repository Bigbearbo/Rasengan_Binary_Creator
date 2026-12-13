# -*- coding: utf-8 -*-
import re
import sys as _sys
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句共用 as QC
from 分層.百分比補集 import _單
呼 = Z.呼
開 = '--不要A3時點帳' not in _sys.argv
_禁 = re.compile('\\b(percent|percentage|than|more|fewer|less|each|per|average|ratio|fraction)\\b|%')

class 拒(Exception):
    pass

def 答(lines):
    try:
        return _答(list(lines))
    except 拒 as e:
        return {'status': '拒', 'reason': '時點帳：' + str(e)}

def _鍵(t):
    return tuple((_單(x) for x in t))

def _答(lines):
    原 = QC.卡行解析(lines)
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], 呼)):
        raise 拒('所求不是剛好一個算式')
    句 = ' '.join(QC.取問句(asks[0][1]).lower().split())
    if not 句.startswith('how many') and ', how many' not in 句 or _禁.search(句):
        raise 拒('問句是別的形狀')
    有, 方程, 份, 變, 變鍵 = ({}, {}, {}, [], [])
    for t, 尾 in 原:
        if t.名 in ('ask', '參考算法'):
            continue
        if any((isinstance(x, 呼) for x in t)) and t.名 != 'equation':
            raise 拒(f'有別的行（{Z._印(t)[:40]}）')
        if t.名 == 'have' and len(t) == 4 and Z.是數(t[2]):
            k = _鍵((t[0], t[1], t[3]))
            if k in 有:
                raise 拒(f'同一格兩個值（{k}）')
            有[k] = Z.數值(t[2])
        elif t.名 == 'equation' and len(t) == 2 and isinstance(t[0], 呼) and (t[0].名 == 'have') and (len(t[0]) == 4) and (str(t[0][2]).strip() == '?'):
            方程[_鍵((t[0][0], t[0][1], t[0][3]))] = t[1]
        elif t.名 == 'subset' and len(t) == 4 and Z.是數(t[2]):
            份[_鍵((t[0], t[1], t[3]))] = Z.數值(t[2])
        elif t.名 == 'change' and len(t) == 4 and Z.是數(t[2]):
            變.append(Z.數值(t[2]))
            變鍵.append(_鍵((t[0], t[1], t[3])))
        else:
            raise 拒(f'有別的行（{Z._印(t)[:40]}）')
    if set(有) & set(方程):
        raise 拒('同一格又是字面又是方程')
    用, 引份 = (set(), [0])
    import 說式 as _說式
    說開 = _說式.開
    from 說式 import 說 as _說

    def 格(k, 深=0):
        if k in 有:
            用.add(('有', k))
            return (有[k], QC.分數字(有[k]), _說.格('have', *k))
        if k in 方程 and 深 < 6:
            用.add(('方程', k))
            v, s, _ = 算(方程[k], 深 + 1, 準字面=False)
            return (v, s, _說.格('have', *k))
        raise 拒(f'引用的格沒有值（{k}）')

    def 算(a, 深=0, 準字面=True):
        if Z.是數(a):
            v = Z.數值(a)
            if not 準字面:
                return (v, QC.分數字(v), None)
            if v not in 剩變:
                raise 拒(f'算式裡的字面數 {QC.分數字(v)} 對不到 change 行')
            i = 剩變.index(v)
            剩變.pop(i)
            return (v, QC.分數字(v), _說.格('change', *剩鍵.pop(i)))
        if not isinstance(a, 呼):
            raise 拒(f'算式讀不懂（{a}）')
        if a.名 == 'have' and len(a) == 4 and (str(a[2]).strip() == '?'):
            return 格(_鍵((a[0], a[1], a[3])), 深)
        if a.名 == 'subset' and len(a) == 4 and (str(a[2]).strip() == '?'):
            k = _鍵((a[0], a[1], a[3]))
            if k not in 份:
                raise 拒(f'引用的 subset 沒有值（{k}）')
            用.add(('份', k))
            引份[0] += 1
            p = 份[k]
            if p.denominator == 1:
                return (p, QC.分數字(p), _說.格('subset', *k))
            if not 0 < p < 1:
                raise 拒('subset 比例不在 0～1')
            底 = [x for x in list(有) + list(方程) if x[1] == k[0] and x[2] == k[2]]
            if len(底) != 1:
                raise 拒(f'subset 的底不是剛好一格（{k[0]}／{k[2]}）')
            bv, bs, b說 = 格(底[0], 深)
            return (None if 說開 else p * bv, f'{QC.分數字(p)} × {bs}', _說.乘(_說.格('subset', *k), b說))
        if a.名 in ('add', 'sub', 'mul', 'div') and len(a) >= 2:
            對 = [算(x, 深, 準字面) for x in a]
            號 = {'add': ' + ', 'sub': ' − ', 'mul': ' × ', 'div': ' ÷ '}[a.名]
            s = 號.join((s for _, s, _ in 對))
            說樹 = ({'add': '加', 'sub': '減', 'mul': '乘', 'div': '除'}[a.名],) + tuple((x for _, _, x in 對))
            if 說開:
                return (None, f'({s})' if a is not 根 else s, 說樹)
            v = 對[0][0]
            for x, _, _ in 對[1:]:
                if a.名 == 'div' and x == 0:
                    raise 拒('除以 0')
                v = v + x if a.名 == 'add' else v - x if a.名 == 'sub' else v * x if a.名 == 'mul' else v / x
            return (v, f'({s})' if a is not 根 else s, 說樹)
        raise 拒(f'算式讀不懂（{Z._印(a)[:30]}）')
    剩變, 剩鍵 = (list(變), list(變鍵))
    根 = asks[0][0][0]
    v, 式, 說樹 = 算(根)
    if not 引份[0]:
        raise 拒('所求算式裡沒有 subset 引用（交給別的積木）')
    if 剩變:
        raise 拒(f'change 行沒用到（{[QC.分數字(x) for x in 剩變]}）')
    沒用 = [k for k in 有 if ('有', k) not in 用] + [k for k in 方程 if ('方程', k) not in 用] + [k for k in 份 if ('份', k) not in 用]
    if 沒用:
        raise 拒(f'有事實沒用到（{沒用[0]}）')
    if 說開:
        try:
            v = _說.執行(說樹, lines)[0]
        except _說.說拒 as e:
            raise 拒(f'說式：{e}')
    if v <= 0 or v.denominator != 1:
        raise 拒('答案不是正整數')
    out = {'status': 'ok', 'value': QC.分數字(v), '積木': '其餘', '式': 式, '依據': '時點帳（暫解）：所求算式照卡求值，subset(…, ?) 讀成那一份的個數（比例 × 同時點的底）'}
    if 說開:
        out['說'] = _說.說字(說樹)
    return out
