# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句共用 as QC
from 分層 import 部分 as P
from 分層 import 詞表 as _W
from 說式 import 數 as _說數
W錢 = set(_W.錢核心 | _W.錢複數)
呼 = Z.呼
_禁 = re.compile('\\b(than|more|fewer|less|percent|percentage|fraction|each|per|average|ratio|times|twice|half|total|altogether|combined|in all|cost|money|dollars?|same|equal|equally|together|both|how old|age|will be|ago)\\b|%|\\$')
_群主 = {'together', 'total', 'both', 'all', 'they', 'them', 'everyone', 'we'}
_空時 = {'-', '—', '', '現在', 'total', 'all', 'in total'}
_總主 = {'total', 'all', 'altogether', 'in total'}
_否 = re.compile("\\b(not|never|no)\\b|n't\\b")
_其餘 = re.compile('\\b(rest|remaining|remainder|other|others|left)\\b')
_停 = {'the', 'a', 'an', 'of', 'in', 'on', 'at', 'to', 'and', 'or', 'who', 'that', 'are', 'is', 'were', 'was', 'with', 'for', 'by', 'be', 'his', 'her', 'their', 'its', 'all', 'kinds', 'kind', '-', '—'}

class 拒(Exception):
    pass

def 答(lines):
    try:
        return _答(list(lines))
    except 拒 as e:
        第一 = str(e)
    if not 第一.startswith('所求不是'):
        return {'status': '拒', 'reason': '百分比補集：' + 第一}
    try:
        from 分層 import 正版卡翻譯 as T, 拆所求 as S
        ls, _, 狀 = S.拆卡(T.翻([str(l) for l in lines]))
        if 狀 in ('拆好', '已是求什麼'):
            return _答(list(ls))
    except 拒:
        pass
    except Exception:
        pass
    return {'status': '拒', 'reason': '百分比補集：' + 第一}

def _單(w):
    return QC.單數小寫(str(w).replace('_', ' '))

def _心(w):
    return _單(P.中心詞(_單(w)))

def _字(w):
    return {_單(x) for x in re.split("[^a-z0-9']+", str(w).lower().replace('_', ' ')) if x and x not in _停}
分數過一拒 = '--不要A3分數過一' not in __import__('sys').argv
追加開 = '--不要C二三追加份' not in __import__('sys').argv
_追加字 = re.compile('\\b(additional|another|more|extra)\\b', re.I)

def _比(v):
    if not Z.是數(v):
        raise 拒(f'比例不是數（{v}）')
    x = _說數.數值(v)
    if 分數過一拒 and x >= 1 and re.fullmatch('\\s*\\d+\\s*/\\s*\\d+\\s*', str(v)):
        raise 拒(f'比例是 ≥ 1 的分數（{v}），不是其中一份')
    if x >= 1:
        x = x / 100
    if not 0 < x < 1:
        raise 拒('比例不在 0～1 之間')
    return x

def _答(lines):
    原 = _說數.源卡(lines)
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], 呼)):
        raise 拒('所求不是一個 P(…)')
    Q, Q尾 = (asks[0][0][0], asks[0][1])
    if Q.名 != 'have' or len(Q) < 3 or str(Q[2]).strip() not in ('?', '？'):
        raise 拒('所求不是 have(…, ?)')
    句 = ' ' + ' '.join(QC.問句段(QC.取問句(Q尾)).split()) + ' '
    if (m := _禁.search(句)):
        raise 拒(f'問句是別的形狀（{m.group(0)}）')
    有 = {}
    字面, 比例行, 其餘行, 追加行 = ([], [], [], [])
    for t, 尾 in 原:
        if t.名 in ('ask', '參考算法'):
            continue
        if QC.常識行(尾):
            continue
        if t.名 == 'have' and len(t) >= 3 and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼)):
            if len(t) >= 4 and str(t[3]).strip().lower() not in _空時 - {'現在'}:
                raise 拒(f'有時點／標籤的擁有（{Z._印(t)[:40]}），是帳本或年齡題')
            k = (_單(t[0]), _單(t[1]))
            if k in 有:
                raise 拒(f'同一筆寫兩次（{k}）')
            有[k] = t[2]
            if Z.是數(t[2]):
                字面.append(k)
        elif t.名 in ('subset', 'percent') and len(t) >= 3 and (not any((isinstance(a, 呼) for a in t))):
            比例行.append((_單(t[0]), _單(t[1]), _比(t[2])))
        elif t.名 == 'rest' and len(t) == 2 and (not any((isinstance(a, 呼) for a in t))):
            其餘行.append((_單(t[0]), _單(t[1])))
        elif 追加開 and t.名 == 'change' and (len(t) >= 3) and Z.是數(t[2]) and (not any((isinstance(a, 呼) for a in t))) and _追加字.search(str(尾)):
            追加行.append((_單(t[0]), _單(t[1]), _說數.數值(t[2]), _單(t[3]) if len(t) >= 4 else '', t))
        elif t.名 in QC.事件名 or any((Z.是數(a) or isinstance(a, 呼) for a in t)):
            raise 拒(f'有別的有數行／事件（{Z._印(t)[:40]}）')
    問物 = _心(Q[1])
    總們 = [k for k in 字面 if _心(k[1]) == 問物]
    if len(總們) != 1:
        總們 = [k for k in 總們 if all((k == j or P.同字頭(j[1], k[1]) or j[1] == k[1] for j in 總們))]
        if len(總們) != 1:
            raise 拒(f'所求 {問物} 的總數不是剛好一筆')
    總k = 總們[0]
    W = _說數.數值(有[總k])
    if 總k[1] in W錢 or _心(總k[1]) in W錢:
        raise 拒('總數是錢（花掉剩多少是帳本的事）')
    問主 = _單(Q[0])
    if 問主 in _群主:
        raise 拒(f'所求主人是一群（{問主}），問的是合計')
    if len(Q) >= 4 and str(Q[3]).strip() not in _空時:
        raise 拒('所求有時點')
    if (問主, _單(Q[1])) in 有 and (問主, _單(Q[1])) != 總k:
        raise 拒('所求就是卡上某一份')

    def 引用(v):
        if isinstance(v, 呼):
            if v.名 == 'have' and len(v) >= 3 and (str(v[2]).strip() in ('?', '？')):
                return {(_單(v[0]), _單(v[1]))}
            return set().union(*[引用(x) for x in v]) if len(v) else set()
        return set()

    def 算(v, 深=0):
        if 深 > 6:
            raise 拒('式子太深')
        if Z.是數(v):
            return _說數.數值(v)
        if isinstance(v, 呼) and v.名 == 'have' and (len(v) >= 3) and (str(v[2]).strip() in ('?', '？')):
            k = (_單(v[0]), _單(v[1]))
            if k not in 有:
                raise 拒(f'引用接不上：{k}')
            return 算(有[k], 深 + 1)
        if isinstance(v, 呼) and v.名 in ('add', 'sub', 'mul', 'div') and (len(v) >= 2):
            xs = [算(x, 深 + 1) for x in v]
            if v.名 == 'add':
                return sum(xs, F(0))
            if v.名 == 'sub':
                return xs[0] - sum(xs[1:], F(0))
            if v.名 == 'mul':
                r = F(1)
                for x in xs:
                    r *= x
                return r
            if len(xs) == 2 and xs[1]:
                return xs[0] / xs[1]
        raise 拒(f'式子讀不懂（{(Z._印(v)[:40] if isinstance(v, 呼) else v)}）')
    部分 = []
    for k, v in 有.items():
        if k == 總k:
            continue
        if _心(k[1]) != _心(總k[1]):
            raise 拒(f'有別的物的有數行（{k}）')
        明總 = 總k[0] in _總主
        if not 明總 and (not 引用(v) <= {總k}):
            raise 拒(f'部分 {k} 是從別的部分算出來的（巢狀或比較），不是總數的一份')
        if not 明總 and isinstance(v, 呼) and (not (v.名 == 'mul' and 引用(v) == {總k})):
            raise 拒(f'部分 {k} 的式子不是「幾成 × 總數」')
        x = 算(v)
        if not 0 < x < W:
            raise 拒(f'部分 {k} 不在 0～總數 之間')
        名字 = _字(k[1]) - _字(總k[1]) | (_字(k[0]) - _字(總k[0]) if k[1] == 總k[1] else set())
        if not 名字:
            raise 拒(f'部分 {k} 說不出是哪一份')
        部分.append((名字, x))
    已比 = F(0)
    for G, Fe, p in 比例行:
        if _心(G) != _心(總k[1]) or not _字(G) <= _字(總k[1]):
            raise 拒(f'比例行的群 {G} 接不到總數 {總k[1]}（是子群的子群就交給比例鏈）')
        部分.append((_字(Fe) - _字(總k[1]) or _字(Fe), W * p))
        已比 += p
    for Fa, Ga, va, 時a, ta in 追加行:
        if _心(Ga) != _心(總k[1]) or not any((_字(Fa) and _字(Fa) <= _字(Fe) for _, Fe, _ in 比例行)):
            raise 拒(f'有別的有數行／事件（{Z._印(ta)[:40]}）')
        if not 0 < va < W or va.denominator != 1:
            raise 拒(f'追加份 {Fa} 不在 0～總數 之間')
        部分.append(((_字(Fa) | _字(時a)) - _字(總k[1]), va))
    if not 部分:
        raise 拒('卡上沒有部分')
    if 已比 >= 1:
        raise 拒('比例加起來 ≥ 1')
    句字 = set(re.split("[^a-z0-9']+", 句.lower())) | _字(句)
    for 名字, _ in 部分:
        if 名字 <= 句字:
            首 = min((句.find(' ' + w) for w in 名字 if 句.find(' ' + w) >= 0))
            if not _否.search(句[:首]):
                raise 拒(f"問句點名了某一份（{' '.join(sorted(名字))}），不是問其餘")
    if 其餘行:
        if len(其餘行) != 1:
            raise 拒('rest 不只一筆')
        a, b = 其餘行[0]
        餘名 = a if _心(b) == _心(總k[1]) else b if _心(a) == _心(總k[1]) else None
        if 餘名 is None:
            raise 拒('rest 接不到總數')
        if not (_字(餘名) - _字(總k[1]) <= 句字 or _其餘.search(句)):
            raise 拒('問句沒點名 rest 那一份')
    v = W * P.其餘比(F(0)) - sum((x for _, x in 部分), F(0))
    if v <= 0 or v.denominator != 1:
        raise 拒(f'其餘不是正整數（{v}）')
    現成 = {Z.數值(有[k]) for k in 字面}
    if v in 現成:
        raise 拒('答案是卡上現成的數')
    式 = f'{QC.分數字(W)} − ' + ' − '.join((QC.分數字(x) for _, x in 部分))
    return _說數.交({'status': 'ok', 'value': QC.分數字(v), '積木': '百分比補集', '式': 式, '依據': f'總數 {總k[1]}；部分 {len(部分)} 份；問其餘'}, list(lines), v)
if __name__ == '__main__':
    例 = ['subset(pie, eaten with forks, 68/100). "68% of all pies are eaten with forks." #1', 'have(all kinds, pie, 2000, -). "If there are 2000 pies of all kinds, how many of the pies are not eaten with forks?" #2', 'ask(have(所求, pie, ?, -)). "If there are 2000 pies of all kinds, how many of the pies are not eaten with forks?" #2']
    print(答(例))
