# -*- coding: utf-8 -*-
import re
import sys
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句共用 as QC
from 分層 import 底層 as _底, 買賣層 as BS
from 說式 import 數 as _說數
螺旋宣告 = [{'名': '預算帳', '檔': '分層\\預算帳.py', '階': 4, '混階': [3, 4, 5], '吃': ['單價', '購買', '賣出', '花費', '擁有', '式加', '式減', '式乘', '取整'], '禁': ['移轉', '增加', '減少'], '寫': ['交卷'], '來源洞': ['train-2418', 'train-8', 'train-71', 'train-761'], '開關': '--不要A3預算帳', '前綴': '買賣·錢帳·預算帳', '入口': '利潤.答 尾（利潤式 之後）', '註': 'A3 第十八／十九任'}, {'名': '預算帳·擴', '檔': '分層\\預算帳.py', '階': 4, '吃': ['單價', '購買', '賣出', '花費', '擁有', '式加', '式減', '式乘', '取整'], '禁': ['移轉', '增加', '減少'], '寫': ['交卷'], '來源洞': ['train-2885', 'train-2871', 'train-2738'], '開關': '--不要A3預算帳擴', '前綴': '買賣·錢帳·預算帳·擴', '入口': '利潤.答 尾（利潤式 之後）', '註': 'A3 第十九任'}, {'名': '預算帳·減價', '檔': '分層\\預算帳.py', '階': 4, '混階': [3, 4], '吃': ['單價', '購買', '賣出', '花費', '擁有', '式加', '式減', '式乘', '取整', '其餘比'], '禁': ['移轉', '增加', '減少'], '寫': ['交卷'], '來源洞': ['train-1643', 'train-3444', 'train-2743'], '開關': '--不要A3預算帳減價', '前綴': '買賣·錢帳·預算帳·減價', '入口': '利潤.答 尾（利潤式 之後）', '註': 'A3 第二十任；暫解，之後併入 折扣 單價×其餘比'}]
呼 = Z.呼
開 = '--不要A3預算帳' not in sys.argv
擴 = '--不要A3預算帳擴' not in sys.argv
_得字 = re.compile('\\b(get|gets|got|earn|earns|earned|receive|receives|received)\\b')
減價 = '--不要A3預算帳減價' not in sys.argv
_賣字二 = re.compile('\\b(retail|retails)\\b')
剩買開 = '--不要A3三十剩買' not in sys.argv
_剩買字 = re.compile('\\b(the rest|rest of (?:the|her|his|their|its) money|remaining (?:money|amount|cash|dollars)|leftover|left over|all (?:of )?(?:the|her|his|their) (?:remaining )?money)\\b', re.I)
剩買算開 = '--不要A1十八剩買' not in sys.argv

def _引句(s):
    s = str(s)
    return s.split('"', 1)[1].rsplit('"', 1)[0] if s.count('"') >= 2 else s

def 剩買句(X, 句們):
    from 分層.取餘 import _整份句
    詞 = [w for w in re.findall('[a-z]+', _單(X)) if len(w) >= 3]
    if not 詞:
        return False
    物 = re.compile('\\b' + '\\s+'.join((re.escape(w) + '(?:e?s)?' for w in 詞)) + '\\b')
    for s in 句們:
        s = ' '.join(_引句(s).lower().split())
        if 物.search(s) and (_整份句.search(s) or _剩買字.search(s) or re.search('\\bas many as (?:possible|\\w+ can|\\w+ could)\\b', s)):
            return True
    return False

def _字(s):
    return set(re.findall('[a-z]+', _單(s)))
_錢 = {'dollar', 'money', 'cash', 'usd', 'budget', 'buck', 'extra dollar'}
_剩字 = re.compile('\\b(left|remaining|remain|leftover|left over)\\b')
_存字 = re.compile('\\b(deposit|deposits|deposited|save|saves|saved|put|puts|spend|spends|spent|donate|donates|donated|pay|pays|paid|lose|loses|lost)\\b')
_收字 = re.compile('\\b(given|gives|gave|extra|tip|tips|earn|earns|earned|receive|receives|received|gets|got|find|finds|found)\\b')
_賣字 = re.compile('\\b(sell|sells|sold|selling|charge|charges|charged)\\b')
_問禁 = re.compile('\\b(percent|percentage|more|less|than|times|twice|half|each|per|average|ratio|profit|profits|change|tax|discount|week|weeks|month|months|day|days|year|years)\\b|%')
_問件 = re.compile('\\bhow many ([a-z ]+?) (?:can|could|will|would) (?:he|she|they|it|[a-z]+) (?:buy|purchase|afford|get)\\b')
_問付 = re.compile('\\bhow much (?:money )?(?:did|does|do|will|would) (?:he|she|they|[a-z]+) (?:pay|spend) (?:for|on) (?:the |a |an |her |his |their )?([a-z ]+?)\\s*\\??\\s*$')
_問剩 = re.compile('\\b(left|remaining|remain|leftover|left over)\\b')

class 拒(Exception):
    pass

def _字面(x):
    if isinstance(x, _說數.說數):
        return _底.字面(F(x), _底.字面式(x), x.說)
    return x

def _單(w):
    return Z.單數(str(w).strip().lower())

def _拆(X):
    s = _單(X)
    if ' of ' in s:
        U, Y = s.split(' of ', 1)
        return (_單(U), _單(Y))
    return (None, s)

def _同(a, b):
    a, b = (_單(a), _單(b))
    return a == b or QC.同族(a, b)

def _前段(句, v):
    from 分層 import 利潤 as P
    pos = P._錢位置(句, v)
    if pos is None:
        m = re.search('(?<![\\d.])' + re.escape(QC.分數字(v) if v.denominator == 1 else str(float(v))) + '(?![\\d])', 句)
        pos = m.start() if m else None
    return P._前段(句, pos) if pos is not None else None

def 答(lines):
    try:
        return _答(list(lines))
    except 拒 as e:
        return {'status': '拒', 'reason': '預算帳：' + str(e)}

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
    if (m := _問件.search(問)):
        問型, 問物 = ('件', _單(m.group(1).split()[-1]))
    elif (m := _問付.search(問)):
        問型, 問物 = ('付', _單(m.group(1)))
    elif _問剩.search(問) and re.search('\\bhow (much|many dollars)\\b', 問):
        問型, 問物 = ('剩', None)
    else:
        raise 拒('問的不是剩多少／沒寫的那筆／能買幾個')
    期初, 剩, 收, 存 = ([], [], [], [])
    持有 = []
    價 = []
    量 = []
    減 = []
    賣比 = []
    價句 = {}
    for t, 尾 in 原:
        if t.名 in ('ask', '參考算法') or QC.常識行(尾):
            continue
        if not any((Z.是數(a) or isinstance(a, 呼) for a in t)):
            continue
        句 = P._句(尾)
        名們 = [_單(a) for a in t if not Z.是數(a) and (not isinstance(a, 呼))]
        數們 = [_說數.數值(a) for a in t if Z.是數(a)]
        式們 = [a for a in t if isinstance(a, 呼)]
        if 減價 and (not 式們) and (len(數們) == 1) and (len(名們) >= 2):
            v = 數們[0]
            pct = 'percent' in 名們 or '%' in 句
            if t.名 == 'need' and 名們[1] not in _錢:
                量.append([名們[1], v, False, 'need'])
                continue
            if t.名 == 'coupon' and any((n in _錢 for n in 名們[1:])):
                減.append(([n for n in 名們 if n not in _錢 and n != 'off'], 'coupon', v))
                continue
            if t.名 == 'discount':
                q = v / 100 if pct or v >= 1 else v
                if not 0 < q < 1:
                    raise 拒(f'折扣比讀不懂（{Z._印(t)[:40]}）')
                減.append(([n for n in 名們 if n not in ('off', 'percent')], 'off', q))
                continue
            if t.名 == 'subset' and 名們[1] in ('sold', 'sell') and pct:
                賣比.append((名們[0], v / 100 if v >= 1 else v))
                continue
            if t.名 == 'owe' and any((n in _錢 for n in 名們[1:])):
                存.append(v)
                continue
            if t.名 == 'transfer' and len(名們) >= 3 and (名們[2] in _錢):
                期初.append(v)
                continue
        if 擴 and (not 式們) and (len(數們) == 1) and (len(名們) >= 2):
            v = 數們[0]
            if t.名 == 'save' and 名們[1] in _錢:
                收.append(v)
                continue
            if t.名 == 'spend' and 名們[1] not in _錢:
                價.append([名們[1], None, v, '買', False])
                continue
            if t.名 == 'buy' and len(名們) >= 3 and (名們[2] in _錢):
                價.append([名們[1], None, v, '買', False])
                continue
            if t.名 == 'have' and 名們[1] in _錢 and (len(名們) >= 3) and (名們[2] == 'each') and (名們[0] not in _錢):
                價.append([名們[0], None, v, '收', False])
                continue
            if t.名 == 'have' and len(名們) >= 3 and (名們[2] in _錢) and (名們[1] not in _錢):
                持有.append(v)
                continue
        if t.名 == 'buy' and len(式們) <= 1 and (len(數們) <= 1) and (len(名們) >= 2) and (t[0] is not None):
            X = 名們[1]
            if 式們:
                p = 式們[0]
                if p.名 != 'price' or not _同(_單(p[0]), X) or len([a for a in p if Z.是數(a)]) != 1:
                    raise 拒(f'行內單價讀不懂（{Z._印(t)[:40]}）')
                價.append([X, None, next((_說數.數值(a) for a in p if Z.是數(a))), '買', False])
            if 數們:
                量.append([X, 數們[0], False])
            elif 式們:
                量.append([X, F(1), False])
            continue
        if 式們:
            raise 拒(f'值是算式（{Z._印(t)[:40]}）')
        if len(數們) != 1:
            raise 拒(f'一行不是剛好一個數（{Z._印(t)[:40]}）')
        v = 數們[0]
        段 = _前段(句, v) or ''
        if t.名 == 'price':
            角 = '賣' if (_賣字.search(段) or (減價 and _賣字二.search(段))) and (not P._買字.search(段)) else '買'
            if 擴 and 角 == '買' and (not P._買字.search(段)):
                for s in (段, 句):
                    賣, 買 = (bool(_賣字.search(s) or _得字.search(s)), bool(P._買字.search(s)))
                    if 賣 != 買:
                        角 = '賣' if 賣 else '買'
                        break
            價.append([名們[0], None, v, 角, False])
            價句[id(價[-1])] = 句
        elif t.名 == 'rate' and len(名們) >= 3 and (名們[1] in _錢):
            價.append([名們[0], 名們[2], v, '賣' if _賣字.search(段) else '買', False])
        elif t.名 == 'budget':
            期初.append(v)
        elif t.名 == 'give' and len(名們) >= 3 and (名們[2] in _錢):
            期初.append(v)
        elif t.名 in ('have', 'sell') and len(名們) >= 2:
            W = 名們[1]
            標 = ' '.join(名們[2:])
            if t.名 == 'have' and (W in _錢 or 'budget' in W or 'dollar' in W or _剩字.search(W)):
                if _剩字.search(W) or _剩字.search(標):
                    剩.append(v)
                elif 'budget' in W or 'start' in 標.split():
                    期初.append(v)
                elif _存字.search(段) and (not _收字.search(段)):
                    存.append(v)
                elif _收字.search(段) and (not _存字.search(段)):
                    收.append(v)
                elif 擴 and W in _錢:
                    持有.append(v)
                else:
                    raise 拒(f'錢行看不出是期初／收／存（{Z._印(t)[:40]}）')
            else:
                量.append([W, v, False, t.名])
        else:
            raise 拒(f'有分不進的有數行（{Z._印(t)[:40]}）')
    if 持有:
        if 期初:
            raise 拒('手上的錢和期初都有')
        期初 = [sum(持有, F(0))]
    if len(期初) > 1 or len(剩) > 1:
        raise 拒('期初或剩不只一筆')

    def _對價(n):
        return [p for p in 價 if _同(p[0], n) or _同(_拆(p[0])[1], n)]
    for 名們, 種, v in 減:
        中 = [p for p in 價 if any((p in _對價(n) for n in 名們))]
        if len(中) != 1:
            raise 拒(f"折扣／折價券對不到剛好一個單價（{'、'.join(名們)}）")
        p = 中[0]
        p[2] = p[2] - v if 種 == 'coupon' else p[2] * (1 - v)
        if p[2] <= 0:
            raise 拒('減價後單價不是正數')
    for X, r in 賣比:
        中 = [q for q in 量 if _同(q[0], X)]
        if len(中) != 1 or not 0 < r < 1:
            raise 拒(f'賣出幾成對不到剛好一筆量（{X}）')
        中[0][1] = 中[0][1] * r
    目標價 = None
    if 問型 == '件':
        中 = [p for p in 價 if _同(p[0], 問物) or _同(_拆(p[0])[1], 問物)]
        if len(中) != 1 or 中[0][3] != '買':
            raise 拒(f'能買幾個的那樣東西單價不是剛好一個（{問物}）')
        目標價 = 中[0][2]
        中[0][4] = True
    w, 主 = (_底.世界(), '主')
    錢 = BS.錢
    w.起(主, 錢)
    if 期初:
        w.設(w.起(主, 錢), _字面(期初[0]))
    elif not (收 or any((p[3] == '賣' for p in 價))):
        raise 拒('沒有期初，也沒有賣或另外收')
    else:
        w.設(w.起(主, 錢), 0)
    式 = [f'期初 {(QC.分數字(期初[0]) if 期初 else 0)}']
    買賣筆 = 0
    for q in 量:
        X, n = (q[0], q[1])
        U, Y = _拆(X)
        中 = [p for p in 價 if not p[4] and (_同(p[0], X) or (U is not None and _同(p[0], Y) and (p[1] is None or _同(p[1], U))))]
        if 擴 and len(中) > 1:
            中 = [p for p in 中 if p[0] == _單(X)] or 中
        if 減價 and (not 中) and (q[3:] == ['have']) and (not any((_字(X) & _字(p[0]) for p in 價))):
            式.append(f'（略 {X} {QC.分數字(n)}：跟單價都沒共同字）')
            continue
        if len(中) != 1:
            raise 拒(f'量對不到剛好一個單價（{X}）')
        p = 中[0]
        p[4] = True
        q[2] = True
        if p[3] == '買':
            BS.購買(w, 主, f'{X}#{買賣筆}', _字面(n), _字面(p[2]))
            式.append(f'− {QC.分數字(n)} × {QC.分數字(p[2])}')
        else:
            BS.賣出(w, 主, f'{X}#{買賣筆}', _字面(n), _字面(p[2]))
            式.append(f'+ {QC.分數字(n)} × {QC.分數字(p[2])}')
        買賣筆 += 1
    剩買件 = None
    for p in 價:
        if p[4]:
            continue
        if p[3] != '買' or p[1] is not None:
            raise 拒(f'單價沒有量（{p[0]}）')
        if 剩買算開 and 剩買開 and 剩買句(p[0], [str(l) for l in lines]):
            if 問型 != '剩' or 剩買件 is not None:
                raise 拒(f'剩買件（{p[0]}）：問的不是剩多少，或不只一樣［缺積木］')
            剩買件 = p
            p[4] = True
            continue
        if 剩買開 and _剩買字.search(價句.get(id(p), '')):
            raise 拒(f'單價沒有量、原句說拿剩下的錢買（{p[0]}）：個數由剩的錢決定，不是 1 個［讀錯］')
        BS.購買(w, 主, f'{p[0]}#{買賣筆}', 1, _字面(p[2]))
        式.append(f'− {QC.分數字(p[2])}')
        p[4] = True
        買賣筆 += 1
    if 買賣筆 == 0 and 剩買件 is None:
        raise 拒('沒有買或賣（純加減錢數交給前面的積木）')
    for k, v in enumerate(收):
        BS.賣出(w, 主, f'另外收{k}', 1, _字面(v))
        式.append(f'+ {QC.分數字(v)}')
    for k, v in enumerate(存):
        BS.花費(w, 主, f'存出{k}', _字面(v))
        式.append(f'− {QC.分數字(v)}')
    if 問型 == '付':
        if not 剩 or any((_同(p[0], 問物) or _同(_拆(p[0])[1], 問物) for p in 價)):
            raise 拒('沒寫的那筆：要有剩、而且卡上沒寫它的價')
        tgt = BS.花費(w, 主, 問物)
        w.設(w.末(主, 錢), _字面(剩[0]))
        式.append(f'− {問物}（＝?）＝ 剩 {QC.分數字(剩[0])}')
    else:
        if 剩:
            raise 拒('剩已經寫在卡上')
        tgt = w.末(主, 錢)
    try:
        r = w.解(tgt)
    except ValueError as e:
        raise 拒(f'買賣層：{e}')
    if r is None:
        raise 拒('欠定')
    if 剩買件 is not None:
        價v = F(剩買件[2])
        if r <= 0 or 價v <= 0:
            raise 拒('剩買：剩的錢或單價不是正數')
        n = _底.世界.取整(F(r) / 價v, '捨去')
        if n < 1:
            raise 拒('剩買：一個都買不起')
        餘 = F(r) - n * 價v
        return _說數.交({'status': 'ok', 'value': QC.分數字(餘), '積木': '預算帳', '式': f"({' '.join(式)}) − ⌊({' '.join(式)}) ÷ {QC.分數字(價v)}⌋ × {QC.分數字(價v)}", '依據': f'預算帳 剩買（A1 第十八任）：買賣層 錢帳 剩 {QC.分數字(F(r))}，盡量買 {剩買件[0]}（{n} 個 × {QC.分數字(價v)}），再剩；問句：{問[:60]}'}, [str(l) for l in lines], None)
    if 問型 == '件':
        if r <= 0:
            raise 拒('剩的錢不是正數')
        n = _底.世界.取整(r / 目標價, '捨去')
        if n < 1:
            raise 拒('一個都買不起')
        說 = None
        if getattr(r, '說', None) is not None and isinstance(目標價, _說數.說數):
            說 = _說數.說數(n, ('捨去', ('除', r.說, 目標價.說)))
        return _說數.交({'status': 'ok', 'value': QC.分數字(F(n)), '積木': '預算帳', '式': f"⌊({' '.join(式)}) ÷ {QC.分數字(目標價)}⌋", '依據': f'預算帳（暫解）：買賣層 錢帳 剩 {QC.分數字(F(r))}，能買 {問物} 幾個（捨去）；問句：{問[:60]}'}, [str(l) for l in lines], 說)
    if r <= 0:
        raise 拒('答案不是正數')
    t = getattr(r, '說', None)
    return _說數.交({'status': 'ok', 'value': QC.分數字(F(r)), '積木': '預算帳', '式': ' '.join(式), '依據': f"預算帳（暫解）：買賣層 錢帳（期初、買、賣、另外收、存出）解{('沒寫的那筆' if 問型 == '付' else '剩')}；問句：{問[:60]}"}, [str(l) for l in lines], _說數.說數(F(r), t) if t is not None else None)
