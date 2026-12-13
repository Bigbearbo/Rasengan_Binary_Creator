# -*- coding: utf-8 -*-
import re
import sys as _sys
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句共用 as QC
from 分層.百分比補集 import _單
呼 = Z.呼
開 = '--不要A3網花費比' not in _sys.argv
_問 = re.compile('\\bwhat (?:percent|percentage) of (?:her|his|their|the|its|my|our|your) (?:[a-z]+ )?(?:budget|money|spending|total|total spending|grocery bill|bill)\\b.*?\\bspen(?:d|t) on (?:the )?([a-z][a-z ]*?)\\s*\\??\\s*$')

class 拒(Exception):
    pass

def _常識值(a, 常):
    if not isinstance(a, 呼):
        return Z.數值(a) if Z.是數(a) else None
    if a.名 == 'have' and len(a) >= 3 and (str(a[2]).strip() == '?'):
        return 常.get((_單(a[0]), _單(a[1])))
    return None

def 答外(lines):
    from 分層 import 其餘 as _其
    去 = _其._去取整(lines) if _其.網取整開 else None
    箱 = []
    try:
        r = 答(去 or lines, 取整=去 is not None, 樹箱=箱)
    except 拒 as e:
        return {'status': '拒', 'reason': '網花費比：' + str(e)}
    if 去 is not None:
        if 箱:
            from 說式 import 說 as _說
            try:
                n = _說.執行(_說.四捨五入(箱[0]), 去)[0]
            except _說.說拒 as e:
                return {'status': '拒', 'reason': f'網花費比：說式：{e}'}
            r = dict(r, 說=_說.說字(_說.四捨五入(箱[0])))
        else:
            n = int(F(r['value']) + F(1, 2))
        r = dict(r, value=str(n), 式=f"四捨五入({r['式']})", 依據=r['依據'] + '；問句說 rounded → 四捨五入')
    return r

def 答(lines, 取整=False, 樹箱=None):
    import 說式 as _說式
    說開 = _說式.開
    原 = QC.卡行解析(lines)
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1:
        raise 拒('所求不是剛好一個')
    句 = ' '.join(QC.問句段(QC.取問句(asks[0][1])).lower().split())
    if re.search("\\b(round|rounded|nearest|not|n't|more|less|than|left|remain|remaining)\\b", 句):
        raise 拒('問句是別的形狀')
    m = _問.search(句)
    if not m:
        raise 拒('問句不是 what percent of 〔預算〕 … spend on 類')
    類 = _單(m.group(1))
    常, 分類, 常鍵 = ({}, [], {})
    for t, 尾 in 原:
        if not QC.常識行(尾):
            continue
        if t.名 == 'have' and len(t) >= 3 and Z.是數(t[2]) and (not any((isinstance(x, 呼) for x in t))):
            常[_單(t[0]), _單(t[1])] = Z.數值(t[2])
            常鍵[_單(t[0]), _單(t[1])] = tuple((_單(x) for j, x in enumerate(t) if j != 2))
        elif t.名 == 'count' and len(t) >= 3 and (not any((isinstance(x, 呼) for x in t))):
            分類.append((_單(t[0]), [_單(x) for x in t[1:]]))
    買, 價, 說量, 說價 = ({}, {}, {}, {})
    for t, 尾 in 原:
        if t.名 in ('ask', '參考算法') or QC.常識行(尾):
            continue
        if t.名 == 'buy' and len(t) == 4 and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼)) and ((q := _常識值(t[2], 常)) is not None):
            X = _單(t[1])
            if X in 買:
                raise 拒(f'同一品項買兩次（{X}）')
            買[X] = (_單(t[0]), q, _單(t[3]))
            說量[X] = ('格', 'buy', (_單(t[0]), X, _單(t[3]))) if not isinstance(t[2], 呼) else ('格', 'have', 常鍵[_單(t[2][0]), _單(t[2][1])])
        elif t.名 == 'price' and len(t) == 4 and (not any((isinstance(x, 呼) for x in t))) and (_單(t[1]) in ('dollar', 'usd')) and Z.是數(t[2]):
            X = _單(t[0])
            if X in 價:
                raise 拒(f'同一品項兩個價（{X}）')
            價[X] = (Z.數值(t[2]), _單(t[3]))
            說價[X] = ('格', 'price', (X, _單(t[1]), _單(t[3])))
        else:
            raise 拒(f'有別的行（{Z._印(t)[:40]}）')
    if len(買) < 2 or set(買) != set(價):
        raise 拒('buy／price 沒有一對一配好（兩筆以上）')
    if len({o for o, _, _ in 買.values()}) != 1:
        raise 拒('買的人不只一個')
    for X, (_, q, u) in 買.items():
        if 價[X][1] not in (u, 'each', '-'):
            raise 拒(f'單價的單位對不上買的單位（{X}：{u}／{價[X][1]}）')
        if q <= 0 or 價[X][0] <= 0:
            raise 拒(f'量或單價不是正數（{X}）')
    類們 = [xs for c, xs in 分類 if c == 類]
    if len(類們) != 1:
        raise 拒(f'常識分類 count({類}, …) 不是剛好一行')
    成員 = 類們[0]
    if any((x not in 買 for x in 成員)) or len(set(成員)) != len(成員):
        raise 拒(f'分類的品項有沒買的（{[x for x in 成員 if x not in 買][:3]}）')
    式 = {X: f'{QC.分數字(q)} × {QC.分數字(價[X][0])}' for X, (_, q, _) in 買.items()}
    if 說開:
        from 說式 import 說 as _說
        花 = {X: _說.乘(說量[X], 說價[X]) for X in 買}
        樹 = _說.乘(_說.除(_說.加(*(花[x] for x in 成員)), _說.加(*花.values())), _說.常(100, '百分比'))
        try:
            v = _說.執行(樹, lines)[0]
        except _說.說拒 as e:
            raise 拒(f'說式：{e}')
        if not 0 < v < 100:
            raise 拒('問的那份不是整體的一部分')
        if 樹箱 is not None:
            樹箱.append(樹)
    else:
        值 = {X: q * 價[X][0] for X, (_, q, _) in 買.items()}
        分 = sum((值[x] for x in 成員), F(0))
        總 = sum(值.values(), F(0))
        if not 0 < 分 < 總:
            raise 拒('問的那份不是整體的一部分')
        v = 分 / 總 * 100
    d = v.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    if d != 1 and (not 取整):
        raise 拒('百分比不是有限小數（沒說取整）')
    分式 = '(' + ' + '.join((式[x] for x in 成員)) + ')'
    總式 = '(' + ' + '.join(式.values()) + ')'
    out = {'status': 'ok', 'value': QC.分數字(v), '積木': '其餘', '式': f'{分式} ÷ {總式} × 100', '依據': f"網花費比（暫解）：整體＝{len(買)} 筆花費（buy×price）；{類}＝常識分類 {'、'.join(成員)}"}
    if 說開:
        out['說'] = _說.說字(樹)
    return out
