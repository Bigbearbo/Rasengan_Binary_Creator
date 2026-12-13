# -*- coding: utf-8 -*-
import re
import sys
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句共用 as QC
from 分層 import 底層 as _底, 買賣層 as BS
from 說式 import 數 as _說數
呼 = Z.呼

def _字面(x):
    if isinstance(x, _說數.說數):
        return _底.字面(F(x), _底.字面式(x), x.說)
    return x
開 = '--不要A3利潤式' not in sys.argv
_標賣 = {'sell', 'selling', 'sale', 'charge', 'retail'}
_標買 = {'buy', 'buying', 'make', 'making', 'cost', 'pay', 'purchase', 'wholesale'}
_問禁 = re.compile('\\b(percent|percentage|left|remain|remaining|change|more|less|than|times|twice|half|loss|lose|lost|average|ratio|difference|save|saved|discount)\\b|%')
_問利 = re.compile('\\b(profits?|net)\\b')
_問賣 = re.compile('\\b(charge|charges|charged|sell|sells|sold|price|revenue)\\b')
_問買 = re.compile('\\b(spend|spends|spent|cost|costs|pay|pays|paid|buy|bought)\\b')
_問每 = re.compile('\\b(each|per|a single|one)\\b')
_每利 = re.compile('\\bprofits?\\s+(?:of\\s+\\S+\\s+)?(?:per|each|on each|for each|on every|for every|a)\\b')
_收字 = re.compile('\\b(revenue|income|made|make|makes|earn|earns|earned|gross|sales)\\b')
_支字 = re.compile('\\b(spend|spends|spent|cost|costs|expense|expenses|pay|pays|paid)\\b')

class 拒(Exception):
    pass

def _單(w):
    return Z.單數(str(w).strip().lower())

def _頭(w):
    s = _單(w)
    return _單(s.split(' of ')[0]) if ' of ' in s else s

def _同物(a, b):
    a, b = (_單(a), _單(b))
    return a == b or QC.同族(a, b) or _頭(a) == _頭(b) or QC.同族(_頭(a), _頭(b))

def _數位(t):
    ix = [i for i, a in enumerate(t) if Z.是數(a)]
    return ix[0] if len(ix) == 1 else None

def _角(句, v, 字):
    from 分層 import 利潤 as P
    pos = P._錢位置(句, v)
    段 = P._前段(句, pos) if pos is not None else 句
    return P._角色(段) or P._角色(句)

def 答(lines):
    try:
        return _答(list(lines))
    except 拒 as e:
        return {'status': '拒', 'reason': '利潤式：' + str(e)}

def _答(lines):
    if not 開:
        raise 拒('開關關著')
    from 分層 import 利潤 as P
    原 = _說數.源卡([str(l) for l in lines])
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1:
        raise 拒('所求不是剛好一個')
    問 = ' '.join(QC.問句段(QC.取問句(asks[0][1])).split())
    if not 問 or _問禁.search(問):
        raise 拒('問句是別的形狀')
    目標 = '利潤' if _問利.search(問) else '營收' if _問賣.search(問) else '成本' if _問買.search(問) else None
    if 目標 is None:
        raise 拒('問的不是利潤／售價／成本')
    每問 = bool(_問每.search(問))
    賣價, 買價, 件數, 收入, 花費 = ({}, {}, {}, [], [])
    每利, 總利 = ({}, [])
    零件 = []
    類 = set()
    for t, 尾 in 原:
        if t.名 in ('ask', '參考算法') or QC.常識行(尾):
            continue
        if not any((Z.是數(a) or isinstance(a, 呼) for a in t)):
            continue
        if any((isinstance(a, 呼) for a in t)):
            raise 拒(f'值是算式（{Z._印(t)[:40]}）')
        i = _數位(t)
        if i is None:
            raise 拒(f'一行不是剛好一個數（{Z._印(t)[:40]}）')
        v = _說數.數值(t[i])
        句 = P._句(尾)
        名們 = [_單(a) for k, a in enumerate(t) if k != i]
        if t.名 == 'price' and i == 1:
            標 = set(' '.join(名們[1:]).split())
            角 = '賣' if 標 & _標賣 else '買' if 標 & _標買 else _角(句, v, '')
            if 角 is None:
                raise 拒(f'看不出是售價還是成本價（{Z._印(t)[:40]}）')
            表 = 賣價 if 角 == '賣' else 買價
            if 名們[0] in 表:
                raise 拒('同一樣東西兩個同類價')
            表[名們[0]] = v
            類.add(角)
        elif t.名 == 'rate' and i == 2 and (len(名們) >= 2):
            零件.append((名們[0], 名們[1], v))
        elif t.名 == 'profit' or (t.名 == 'have' and i == 2 and ('profit' in 名們[1])):
            if _每利.search(句):
                每利[名們[0]] = v
            else:
                總利.append(v)
            類.add('利')
        elif t.名 in ('sell', 'need', 'buy') and i == 2:
            if t.名 == 'need' and 'sell' not in 名們[2:] and (not re.search('\\bsell\\b', 句)):
                raise 拒('need 不是要賣的件數')
            if 名們[1] in 件數 and 件數[名們[1]] != v:
                raise 拒('件數兩個值')
            件數[名們[1]] = v
            類.add('件')
        elif t.名 == 'have' and i == 2:
            pos = P._錢位置(句, v)
            段 = (P._前段(句, pos) if pos is not None else '') + ' ' + 名們[1]
            if _收字.search(段) and (not _支字.search(段)):
                收入.append(v)
                類.add('收')
            elif _支字.search(段) and (not _收字.search(段)):
                花費.append(v)
                類.add('支')
            else:
                raise 拒(f'have 看不出收入還是花費（{Z._印(t)[:40]}）')
        else:
            raise 拒(f'有分不進的有數行（{Z._印(t)[:40]}）')
    for A, B, n in 零件:
        if B not in 買價:
            raise 拒(f'零件沒有成本價（{B}）')
        if A in 買價:
            raise 拒('產品成本價寫了兩次')
        買價[A] = n * 買價.pop(B)
        類.add('買')
    產品 = []
    for 名 in list(賣價) + list(買價) + list(件數) + list(每利):
        if not any((_同物(名, x) for x in 產品)):
            產品.append(名)
    if len(產品) > 1:
        raise 拒(f'產品不是一樣（{產品[:3]}）')
    if len(類) < 2:
        raise 拒('錢行不到兩類（沒有可反解的關係）')
    if '利' not in 類 and (not {'賣', '買'} <= 類):
        raise 拒('卡上沒有利潤關係（沒寫利潤，也沒有同一樣東西的售價和成本價）')
    w, 主 = (_底.世界(), '主')
    式 = []
    if 產品:
        X = 產品[0]
        取 = lambda 表: next((v for k, v in 表.items() if _同物(k, X)), None)
        s, c, pu, n = (取(賣價), 取(買價), 取(每利), 取(件數))
        if 收入 or 花費:
            raise 拒('有產品又有另外的收支')
        if s is not None:
            BS.單價(w, X, _字面(s), '賣')
        if c is not None:
            BS.單價(w, X, _字面(c), '買')
        if pu is not None:
            w.設(w.差(BS.價(w, X, '賣'), BS.價(w, X, '買')), _字面(pu))
        if n is not None:
            BS.購買(w, 主, X, _字面(n))
            BS.賣出(w, 主, X, _字面(n))
        if 總利:
            if len(總利) != 1 or n is None:
                raise 拒('總利潤沒有件數可分')
            w.設(BS.利潤(w, 主), _字面(總利[0]))
        if 每問 or n is None:
            tgt = {'利潤': w.差(BS.價(w, X, '賣'), BS.價(w, X, '買')), '營收': BS.價(w, X, '賣'), '成本': BS.價(w, X, '買')}[目標]
        else:
            tgt = {'利潤': BS.利潤(w, 主), '營收': BS.營收(w, 主), '成本': BS.成本(w, 主)}[目標]
        式 = [f"售價 {(QC.分數字(s) if s is not None else '?')}", f"成本價 {(QC.分數字(c) if c is not None else '?')}", f"每件利潤 {(QC.分數字(pu) if pu is not None else '?')}", f"件數 {(QC.分數字(n) if n is not None else '?')}", f"總利潤 {(QC.分數字(總利[0]) if 總利 else '?')}"]
    else:
        if len(總利) != 1 or 每問:
            raise 拒('沒有產品時要剛好一個總利潤')
        for k, v in enumerate(收入):
            BS.單價(w, f'收入{k}', _字面(v), '賣')
            BS.賣出(w, 主, f'收入{k}', 1)
        for k, v in enumerate(花費):
            BS.花費(w, 主, f'花費{k}', _字面(v))
        if 目標 == '成本':
            BS.花費(w, 主, '沒寫的花費')
        elif 目標 == '營收':
            BS.賣出(w, 主, '沒寫的收入', 1)
        else:
            raise 拒('利潤已經寫在卡上')
        w.設(BS.利潤(w, 主), _字面(總利[0]))
        tgt = {'營收': BS.營收(w, 主), '成本': BS.成本(w, 主)}[目標]
        式 = [f"收入 {' + '.join((QC.分數字(v) for v in 收入)) or '?'}", f"花費 {' + '.join((QC.分數字(v) for v in 花費)) or '?'}", f'總利潤 {QC.分數字(總利[0])}']
    try:
        r = w.解(tgt)
    except ValueError as e:
        raise 拒(f'買賣層：{e}')
    if r is None:
        raise 拒('欠定（解不出唯一值）')
    if r <= 0:
        raise 拒('答案不是正數')
    t說 = getattr(r, '說', None)
    return _說數.交({'status': 'ok', 'value': QC.分數字(F(r)), '積木': '利潤', '式': f"利潤 ＝ 營收 − 成本，解 {目標}{('（每件）' if 每問 else '')}：" + '；'.join(式), '依據': f'利潤式反解（暫解）：買賣層 立 營收／成本／利潤 的式、解問的那一格；問句：{問[:60]}'}, [str(l) for l in lines], _說數.說數(F(r), t說) if t說 is not None else None)
