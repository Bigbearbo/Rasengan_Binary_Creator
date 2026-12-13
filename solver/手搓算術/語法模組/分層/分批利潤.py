# -*- coding: utf-8 -*-
import re
import sys
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句共用 as QC
from 分層 import 底層 as _底, 買賣層 as BS
from 說式 import 數 as _說數
螺旋宣告 = {'名': '分批利潤', '檔': '分層\\分批利潤.py', '階': 4, '混階': [3, 4], '吃': ['單價', '賣出', '速率', '花費', '擁有', '式加', '式減', '式乘'], '禁': ['移轉', '增加', '減少', '購買'], '寫': ['交卷'], '來源洞': ['train-1375'], '開關': '--不要A3分批利潤', '前綴': '買賣·利潤·分批利潤', '入口': '利潤.答 尾（預算帳 之後）', '註': 'A3 第二十任；暫解＝利潤 的子集（成本＝每隻每期飼養費 × 期數）'}
呼 = Z.呼
開 = '--不要A3分批利潤' not in sys.argv
_錢 = {'dollar', 'money', 'usd', 'cash', '$'}
_期 = re.compile('^(?:after |for )?(\\d+(?:\\.\\d+)?) (second|minute|hour|day|week|month|year)s?$')
_問要 = re.compile('\\b(profit|profits|earn|earned|earns|make|made|makes)\\b')
_問禁 = re.compile('\\b(percent|percentage|more|less|than|average|per|each|ratio|times|twice|half)\\b|%')
_費字 = re.compile('\\b(cost|costs|feed|feeds|spend|spends|spent|pay|pays)\\b')

class 拒(Exception):
    pass

def _單(w):
    return Z.單數(str(w).strip().lower())

def _字(s):
    return {Z.單數(w) for w in re.findall('[a-z]+', str(s).lower())}

def 答(lines):
    try:
        return _答(list(lines))
    except 拒 as e:
        return {'status': '拒', 'reason': '分批利潤：' + str(e)}

def _答(lines):
    if not 開:
        raise 拒('開關關著')
    from 分層 import 利潤 as P
    原 = _說數.源卡([str(l) for l in lines])
    原文 = [str(l) for l in lines if QC.卡行解析([str(l)])]
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1:
        raise 拒('所求不是剛好一個')
    問 = ' '.join(QC.問句段(QC.取問句(asks[0][1])).lower().split())
    if not _問要.search(問) or _問禁.search(問):
        raise 拒('問句是別的形狀')
    賣價, 期費, 批, 總數, 門檻 = ([], [], [], [], [])
    for 序, (t, 尾) in enumerate(原):
        if t.名 in ('ask', '參考算法') or QC.常識行(尾):
            continue
        if not any((Z.是數(a) or isinstance(a, 呼) for a in t)):
            continue
        if any((isinstance(a, 呼) for a in t)):
            raise 拒(f'值是算式（{Z._印(t)[:40]}）')
        句 = P._句(尾).lower()
        名們 = [_單(a) for a in t if not Z.是數(a)]
        數們 = [_說數.數值(a) for a in t if Z.是數(a)]
        if len(數們) != 1:
            raise 拒(f'一行不是剛好一個數（{Z._印(t)[:40]}）')
        v = 數們[0]
        if t.名 == 'price':
            pos = P._錢位置(句, v)
            段 = P._前段(句, pos) if pos is not None else 句
            if not (P._賣字.search(段) or P._賣字.search(句)) or P._買字.search(段):
                raise 拒(f'單價看不出是賣價（{Z._印(t)[:40]}）')
            賣價.append((名們[0], v))
        elif t.名 == 'rate' and len(名們) >= 3 and (名們[1] in _錢):
            期 = 名們[2]
            if not (re.search(f'\\bper {期}\\b|\\ba {期}\\b|\\bevery {期}\\b', 句) and re.search('\\b(each|every|per)\\b (?!' + 期 + ')', 句) and _費字.search(句)):
                raise 拒(f'每期費看不出是每隻每期（{Z._印(t)[:40]}）')
            期費.append((名們[0], v, 期))
        elif t.名 == 'sell' and len(t) >= 4 and (m := _期.match(str(t[3]).strip().lower())):
            期數 = F(m.group(1))
            if _說數.說式.開 and 序 < len(原文):
                期數 = _說數.說數(期數, ('源', 原文[序].strip(), m.group(1)))
            批.append((str(t[0]).strip().lower(), 名們[1], v, 期數, m.group(2)))
        elif t.名 == 'have' and len(名們) >= 2:
            總數.append((名們[1], v))
        elif t.名 == 'threshold' and len(名們) >= 2:
            門檻.append((名們[1], v))
        else:
            raise 拒(f'有分不進的有數行（{Z._印(t)[:40]}）')
    if len(賣價) != 1 or len(期費) != 1:
        raise 拒('賣價或每期費不是剛好一個')
    if len(批) < 2:
        raise 拒('批不到兩批（單批交給 利潤式）')
    物, 價 = 賣價[0]
    _, 費, 期 = 期費[0]
    主們 = {b[0] for b in 批}
    if len(主們) != 1:
        raise 拒('批的賣方不只一個')
    主 = 主們.pop()
    for _, X, n, k, u in 批:
        if not _字(X) & _字(物):
            raise 拒(f'批的物跟賣價的物對不上（{X}／{物}）')
        if u != 期:
            raise 拒(f'批的期（{u}）跟每期費的期（{期}）不同')
        if n <= 0 or k <= 0:
            raise 拒('批的數或期不是正數')
    Σn = sum((b[2] for b in 批), F(0))
    for Y, n in 總數:
        if Y == 期 and n in {b[3] for b in 批}:
            continue
        if n != Σn:
            raise 拒(f'總數行對不上各批相加（{Y} {QC.分數字(n)} ≠ {QC.分數字(Σn)}）')
    for u, v in 門檻:
        if u != 期 or v > min((b[3] for b in 批)):
            raise 拒('門檻行跟各批的期對不上')
    w = _底.世界()
    式營, 式費 = ([], [])
    for i, (_, X, n, k, u) in enumerate(批):
        BS.賣出(w, 主, f'{物}#{i}', P._字面(n), P._字面(價))
        BS.花費(w, 主, f'飼養#{i}', P._字面(n * k * 費))
        式營.append(QC.分數字(n))
        式費.append(f'{QC.分數字(n)} × {QC.分數字(k)}')
    try:
        r = w.解(BS.利潤(w, 主))
    except ValueError as e:
        raise 拒(f'買賣層：{e}')
    if r is None or r <= 0:
        raise 拒('答案不是正數')
    out = {'status': 'ok', 'value': QC.分數字(F(r)), '積木': '分批利潤', '式': f"({' + '.join(式營)}) × {QC.分數字(價)} − ({' + '.join(式費)}) × {QC.分數字(費)}", '依據': f'分批利潤（暫解）：買賣層 每批 賣出＋每隻每{期}飼養費 × 期數 → 利潤；問句：{問[:60]}'}
    t說 = getattr(r, '說', None)
    if t說 is None:
        return _說數.交(out, [str(l) for l in lines], None) if _說數.說式.開 else out
    return _說數.交(out, [str(l) for l in lines], _說數.說數(F(r), t說), 格式=QC.分數字)
