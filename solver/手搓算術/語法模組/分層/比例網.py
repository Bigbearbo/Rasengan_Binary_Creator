# -*- coding: utf-8 -*-
import re
import sys
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句共用 as QC
from 分層 import 部分 as P
from 說式 import 數 as _說數
呼 = Z.呼

def _原行(lines):
    return [str(l) for l in lines if str(l).strip()]

def _句數(字, 行):
    字 = str(字).strip()
    return _說數.數值(_說數.句字(字, 行)) if 行 else Z.數值(字)

def _交(r, lines):
    return _說數.交(r, lines, r.pop('_說', None)) if isinstance(r, dict) else r
倒推開 = '--不要A3比例倒推' not in sys.argv
語意開 = '--C比例語意' in sys.argv
列比開 = '--不要C列比合計' not in sys.argv

class 拒(Exception):
    pass

def 答(lines):
    try:
        return _交(_倒推(list(lines)), [str(l) for l in lines])
    except 拒 as e:
        r = {'status': '拒', 'reason': '比例倒推：' + str(e)}
    if 列比開:
        try:
            return _交(_列比合計([str(l) for l in lines]), [str(l) for l in lines])
        except 拒 as e:
            r = dict(r, reason=r['reason'] + '｜列比合計：' + str(e))
    if 語意開:
        r2 = 語意答([str(l) for l in lines])
        if r2.get('status') == 'ok':
            return r2
        r = dict(r, reason=r['reason'] + '｜' + r2.get('reason', ''))
    return r

def _乘括(s, 運算='+−'):
    深 = 0
    for i, c in enumerate(s):
        深 += c == '('
        深 -= c == ')'
        if 深 == 0 and c in 運算 and (0 < i < len(s) - 1) and (s[i - 1] == ' ') and (s[i + 1] == ' '):
            return f'({s})'
    return s

def 網樹(樹邊, 根='總', 根值=F(1), 根式=None):
    父, 子們 = ({}, {根: []})
    for g, x, p in 樹邊:
        if x in 父 or x == 根:
            raise 拒(f'同一群定義兩次（{x}）')
        if p is None and any((q is None for _, q in 子們.get(g, []))):
            raise 拒(f'{g} 有兩份其餘')
        父[x] = (g, p)
        子們.setdefault(g, []).append((x, p))
        子們.setdefault(x, [])
    比, 尾式 = ({根: 根值 if isinstance(根值, F) else F(根值)}, {根: QC.分數字(F(根值)) if 根式 is None else str(根式)})

    def 算(x, 深=0):
        if x in 比:
            return 比[x]
        if 深 > 8 or x not in 父:
            raise 拒(f'接不到總數（{x}）')
        g, p = 父[x]
        v = 算(g, 深 + 1)
        if isinstance(p, tuple):
            比[x], 尾式[x] = (p[1] if isinstance(p[1], F) else F(p[1]), QC.分數字(p[1]))
            return 比[x]
        if p is None:
            兄 = [q for _, q in 子們[g] if q is not None and (not isinstance(q, tuple))]
            定 = [q[1] for _, q in 子們[g] if isinstance(q, tuple)]
            if not 兄 and (not 定):
                raise 拒(f'其餘那層沒有比例（{g}）')
            已 = sum(兄, F(0))
            if not (0 < 已 < 1 or (定 and 已 == 0)):
                raise 拒('同層比例加起來不在 0～1')
            比[x] = v * P.其餘比(已) - sum(定, F(0)) if 兄 else v - sum(定, F(0))
            尾式[x] = (f"{_乘括(尾式[g])} × (1 − {' − '.join((QC.分數字(q) for q in 兄))})" if 兄 else 尾式[g]) + ''.join((f' − {QC.分數字(q)}' for q in 定))
            return 比[x]
        r = p
        尾式[x] = f'{_乘括(尾式[g])} × {QC.分數字(p)}'
        比[x] = v * r
        return 比[x]
    for x in list(父):
        算(x)
    return (父, 子們, 比, 尾式)
_網樹 = 網樹
_問禁 = re.compile("\\b(more|fewer|less|than|total|altogether|in all|combined|not|non|percent|percentage|fraction|each|average|left|remain)\\b|%|n't")

def _網走(邊, 起, 問群, n, 原, 問):
    樹邊, 到過, 剩 = ([], {起}, list(邊))
    while 剩:
        if any((e[0] in 到過 and e[1] in 到過 for e in 剩)):
            raise 拒('比例邊成環（路不唯一）')
        走 = [e for e in 剩 if (e[0] in 到過) != (e[1] in 到過)]
        if not 走:
            raise 拒('有比例邊沒用到')
        子, 母, p, _ = e = 走[0]
        樹邊.append((母, 子, p) if 母 in 到過 else (子, 母, 1 / p))
        到過.update((子, 母))
        剩.remove(e)
    父, _, 比, 式 = _網樹(樹邊, 根=起, 根式=str(n))
    if 問群 not in 比:
        raise 拒('從已知那群走不到問的群')
    步 = 0
    x = 問群
    while x in 父:
        x, 步 = (父[x][0], 步 + 1)
    if 步 != len(邊):
        raise 拒('有比例邊沒用到')
    r = n * 比[問群]
    if r <= 0 or r.denominator != 1:
        raise 拒(f'答案不是正整數（{r}）')
    if any((Z.是數(x) and Z.數值(x) == r for t, _ in 原 for x in t)):
        raise 拒('答案是卡上現成的數')
    return {'status': 'ok', 'value': str(r.numerator), '積木': '比例倒推', '式': 式[問群], '_說': r, '依據': f'部分網（根換到已知 {起} {n}）走到 {問群}；問句：{問.strip()[:60]}'}
補集已知開 = '--不要C十九補集已知' not in sys.argv

def _補集邊(邊, 起):
    for G in sorted({母 for _, 母, _, _ in 邊}):
        if not (起.endswith(' ' + G) and 起 != G):
            continue
        子邊 = [e for e in 邊 if e[1] == G]
        if any((e[3] is None or e[3].名 != 'subset' for e in 子邊)) or any((e[0] == G for e in 邊)):
            return None
        p = 1 - sum((e[2] for e in 子邊))
        if not 0 < p < 1:
            return None
        修 = {_群(w) for w in 起[:-len(G)].split()}
        if any((修 & {_群(w) for w in e[0][:-len(G)].split()} for e in 子邊)):
            return None
        return (起, G, p, None)
    return None

def _拆壞所求(a, 已知行, 問):
    if a.名 != 'rate' or len(a) < 4 or 已知行.名 != 'have' or (len(已知行) < 3):
        return False
    if _群(a[1]) != _群(已知行[1]) or str(a[2]).strip() not in ('?', '？'):
        return False
    每 = _群(a[3])
    return bool(每) and (not re.search('\\b' + re.escape(每) + 's?\\b', 問)) and (not re.search('\\b(per|each|every)\\b', 問))

def _群(w):
    from 分層 import 詞形 as W
    return W.詞組單數(str(w).strip().lower().replace('_', ' '))

def _比值(a, 句):
    if not Z.是數(a):
        raise 拒(f'比例不是數（{a}）')
    try:
        p = _說數.數值(a)
    except (ValueError, ZeroDivisionError):
        raise 拒(f'比例讀不懂（{a}）')
    if p >= 1 and ('%' in 句 or 'percent' in 句):
        p = p / 100
    return p

def _倒推(lines):
    if not 倒推開:
        raise 拒('開關關著')
    原 = _說數.源卡([str(l) for l in lines])
    if len(原) != len([l for l in lines if str(l).strip()]):
        raise 拒('有讀不進來的行')
    原行 = _原行(lines)
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1:
        raise 拒('所求不是剛好一個')
    q, q尾 = asks[0]
    問 = ' ' + QC.問句段(QC.取問句(q尾)).lower() + ' '
    if (m := _問禁.search(問)):
        raise 拒(f'問句是別的形狀（{m.group(0)}）')
    邊, 已知 = ([], [])
    for i, (t, 尾) in enumerate(原):
        if t.名 in ('ask', '參考算法') or QC.常識行(尾):
            continue
        句 = ' ' + (QC.取問句(尾) or '').lower() + ' '
        if t.名 == 'subset' and len(t) >= 3:
            G, Fe = (_群(t[0]), _群(t[1]))
            p = _比值(t[2], 句)
            if not 0 < p < 1 or len(t) > 3:
                raise 拒(f'subset 不是單純的幾成（{Z._印(t)[:40]}）')
            邊.append((f'{Fe} {G}', G, p, t))
        elif t.名 == 'ratio' and len(t) == 2 and all((re.fullmatch('\\[.*\\]', str(x).strip()) for x in t)):
            名們 = [x.strip() for x in str(t[0]).strip()[1:-1].split(',')]
            比們 = [x.strip() for x in str(t[1]).strip()[1:-1].split(',')]
            if len(名們) != 2 or len(比們) != 2 or (not all((Z.是數(x) for x in 比們))):
                raise 拒(f'ratio 不是兩項（{Z._印(t)[:40]}）')
            a, b = (_句數(比們[0], 原行[i]), _句數(比們[1], 原行[i]))
            if not a or not b:
                raise 拒('ratio 有 0')
            邊.append((_群(名們[0]), _群(名們[1]), a / b, t))
        elif t.名 == 'rate' and len(t) >= 4 and Z.是數(t[2]):
            已知.append((_群(t[0]), _說數.數值(t[2]), ('rate', _群(t[1]), _群(t[3])), t))
        elif t.名 == 'have' and len(t) >= 3 and Z.是數(t[2]):
            已知.append((_群(t[1]), _說數.數值(t[2]), ('have',), t))
        elif any((Z.是數(a) or isinstance(a, 呼) for a in t)):
            raise 拒(f'有別的有數行（{Z._印(t)[:40]}）')
    if not 邊:
        raise 拒('沒有比例邊')
    if len(已知) != 1:
        raise 拒('已知量不是剛好一行')
    起, n, 形, _ = 已知[0]
    a = q[0] if len(q) else None
    if not isinstance(a, 呼) or a.名 not in ('rate', 'have'):
        raise 拒('所求形狀不對')
    if 形[0] == 'rate':
        if a.名 != 'rate' or len(a) < 4 or (_群(a[1]), _群(a[3])) != 形[1:]:
            raise 拒('所求的單位／每 和已知那行不同')
    elif a.名 != 'have' and (not (補集已知開 and _拆壞所求(a, 已知[0][3], 問))):
        raise 拒('所求形狀不對')
    群們 = {x for 子, 母, _, _ in 邊 for x in (子, 母)}
    if 起 not in 群們 and 補集已知開:
        補 = _補集邊(邊, 起)
        if 補:
            邊 = [e for e in 邊 if e[1] != 補[1]] + [補]
            群們 = {x for 子, 母, _, _ in 邊 for x in (子, 母)}
    if 起 not in 群們:
        raise 拒(f'已知那群（{起}）不在比例邊上')
    m = re.search('\\bhow many ([a-z][a-z \\-]*?)(?= (?:are|is|were|was|do|does|did|will|would|can|could|should|there|in|on|per|live|does)\\b| ?[?.]|$)', 問)
    if not m:
        raise 拒('問句找不到 how many <群>')
    問群 = _群(m.group(1))
    if 問群 not in 群們 or 問群 == 起:
        raise 拒(f'問的群（{問群}）對不到比例邊上的另一群')
    return _網走(邊, 起, 問群, n, 原, 問)
_其餘字 = re.compile('\\b(rest|remaining|remainder|other|others|left|minus|without)\\b')
_總字 = re.compile('\\b(total|totals|altogether|in all|combined|in total)\\b')
_需字 = re.compile('\\b(need|needs|buy|buys|purchase)\\b')

def 語意答(lines):
    try:
        return _語意([str(l) for l in lines])
    except 拒 as e:
        return {'status': '拒', 'reason': '比例語意：' + str(e)}

def _單(w):
    return Z.單數(str(w).strip().lower().replace('_', ' '))

def _字(w):
    return set(_單(w).split()) - {'the', 'a', 'an', 'of', 'its', 'his', 'her', 'their'}

def _同(a, b):
    a, b = (_單(a), _單(b))
    return bool(a) and (a == b or P.同字頭(a, b) or P.同字頭(b, a))

def _有數(t):
    return any((Z.是數(a) or isinstance(a, 呼) for a in t))

def _語意(lines):
    if not 語意開:
        raise 拒('開關關著')
    原 = QC.卡行解析(lines)
    if len(原) != len([l for l in lines if l.strip()]):
        raise 拒('有讀不進來的行')
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], 呼)):
        raise 拒('所求不是剛好一個量')
    Q, Q尾 = (asks[0][0][0], asks[0][1])
    問 = ' ' + ' '.join(QC.問句段(QC.取問句(Q尾)).split()) + ' '
    比 = [t for t, _ in 原 if t.名 == 'ratio']
    if len(比) != 1 or len(比[0]) != 3 or (not Z.是數(比[0][2])) or any((isinstance(a, 呼) or Z.是數(a) for a in 比[0][:2])):
        raise 拒('不是剛好一行 ratio(甲, 乙, 數)')
    甲, 乙, r = (_單(比[0][0]), _單(比[0][1]), Z.數值(比[0][2]))
    if r <= 0:
        raise 拒('比例不是正數')
    事 = [(t, 尾) for t, 尾 in 原 if t.名 not in ('ask', 'ratio', '參考算法') and (not QC.常識行(尾)) and _有數(t)]
    if any((t.名 in QC.事件名 for t, _ in 事)):
        raise 拒('卡上有事件（帳本的事）')
    if any((isinstance(a, 呼) for t, _ in 事 for a in t)):
        raise 拒('有數的行是式子')
    值 = [a for a in Q if str(a).strip() in ('?', '？')]
    if len(值) != 1 or len(Q) < 3 or any((isinstance(a, 呼) for a in Q)):
        raise 拒('所求不是 P(主, 物, ?)')
    for 形 in (_補集, _合計分, _需求):
        try:
            v, 式, 名 = 形(甲, 乙, r, 事, Q, 問)
            break
        except 拒 as e:
            last = str(e)
    else:
        raise 拒(last)
    if v <= 0:
        raise 拒(f'答案不是正數（{QC.分數字(v)}）')
    if Z.非整數不行(v, Q[1]):
        raise 拒(f'{_單(Q[1])} 的個數不是整數（{QC.分數字(v)}）')
    if any((Z.是數(a) and Z.數值(a) == v for t, _ in 原 for a in t)):
        raise 拒('答案是卡上現成的數')
    return {'status': 'ok', 'value': QC.分數字(v), '積木': '比例語意', '式': 式, '依據': f'{名}：ratio({甲}, {乙}, {QC.分數字(r)})'}

def _補集(甲, 乙, r, 事, Q, 問):
    if not 0 < r < 1:
        raise 拒('補集：比例不在 0～1')
    if len(事) != 1 or 事[0][0].名 != 'have' or len(事[0][0]) < 3 or (not Z.是數(事[0][0][2])):
        raise 拒('補集：有數的行不是剛好一行 have(O, U, n)')
    t = 事[0][0]
    if not _字(乙) & _字(t[0]):
        raise 拒(f'補集：比例的整體（{乙}）對不上總數那行（{_單(t[0])}）')
    if Q.名 != 'have' or _單(Q[1]) != _單(t[1]):
        raise 拒('補集：所求不是同單位的 have')
    if _同(Q[0], 甲):
        raise 拒('補集：問的是那一份本身')
    if not (_其餘字.search(' ' + _單(Q[0]) + ' ') or _其餘字.search(問)):
        raise 拒('補集：問句沒說其餘（rest／remaining／other…）')
    n = Z.數值(t[2])
    return (n * P.其餘比(r), f'{QC.分數字(n)} × (1 − {QC.分數字(r)})', '補集')

def _合計分(甲, 乙, r, 事, Q, 問):
    if len(事) != 1 or len(事[0][0]) < 3 or (not Z.是數(事[0][0][2])) or (sum((Z.是數(a) for a in 事[0][0])) != 1):
        raise 拒('合計分：有數的行不是剛好一行 P(O, T, n)')
    t, 尾 = 事[0]
    if _同(t[1], 甲) or _同(t[1], 乙):
        raise 拒('合計分：總數那行就是比例的其中一群')
    if not (_總字.search(問) or _總字.search(' ' + QC.取問句(尾).lower() + ' ')):
        raise 拒('合計分：沒說總數（total／altogether…）')
    if Q.名 not in (t.名, 'have'):
        raise 拒('合計分：所求跟總數那行不是同一種量')
    n = Z.數值(t[2])
    if _同(Q[1], 乙) and (not _同(Q[1], 甲)):
        return (n / (1 + r), f'{QC.分數字(n)} ÷ (1 + {QC.分數字(r)})', '合計分')
    if _同(Q[1], 甲) and (not _同(Q[1], 乙)):
        return (n * r / (1 + r), f'{QC.分數字(n)} × {QC.分數字(r)} ÷ (1 + {QC.分數字(r)})', '合計分')
    raise 拒('合計分：問的不是比例裡的哪一群')

def _需求(甲, 乙, r, 事, Q, 問):
    if not _需字.search(問) or Q.名 not in ('buy', 'have'):
        raise 拒('需求：問句沒說 need／buy')
    包 = _單(Q[1])
    主 = _單(Q[0])
    乙行 = [t for t, _ in 事 if t.名 == 'have' and len(t) >= 4 and (_單(t[0]) == 主) and _同(t[1], 乙)]
    甲行 = [t for t, _ in 事 if t.名 == 'have' and len(t) >= 4 and (_單(t[0]) == 主) and (P.中心詞(_單(t[1])) == P.中心詞(甲))]
    包行 = [t for t, _ in 事 if t.名 == 'have' and len(t) >= 3 and (_單(t[0]) == 包)]
    if len(乙行) != 1 or len(甲行) > 1 or len(包行) != 1 or (len(乙行) + len(甲行) + len(包行) != len(事)):
        raise 拒('需求：有數的行不是 乙量／已有甲／每包 各一行')
    位 = _單(乙行[0][3])
    if _單(包行[0][1]) != 位 or (甲行 and _單(甲行[0][3]) != 位):
        raise 拒('需求：單位對不上')
    n, k = (Z.數值(乙行[0][2]), Z.數值(包行[0][2]))
    m = Z.數值(甲行[0][2]) if 甲行 else F(0)
    v = (r * n - m) / k
    if v.denominator != 1:
        raise 拒(f'需求：包數不是整數（{QC.分數字(v)}），不猜進位')
    return (v, f'({QC.分數字(r)} × {QC.分數字(n)} − {QC.分數字(m)}) ÷ {QC.分數字(k)}', '需求')
_花字 = '(?:spends?|spent|uses?|used|gives? away|gave away|loses?|lost|eats?|ate)'
_剩字 = re.compile('\\b(remain|remains|remaining|left|leftover)\\b')

def _列(x):
    s = str(x).strip()
    if not re.fullmatch('\\[.*\\]', s):
        return None
    return [y.strip() for y in s[1:-1].split(',')]

def _走(t):
    yield t
    if isinstance(t, 呼):
        for a in t:
            yield from _走(a)

def _幾成(s):
    s = s.strip()
    if s.endswith('%'):
        return Z.數值(s[:-1]) / 100 if Z.是數(s[:-1]) else None
    return Z.數值(s) if Z.是數(s) else None

def _列比合計(lines):
    原 = _說數.源卡(lines)
    if len(原) != len([l for l in lines if l.strip()]):
        raise 拒('有讀不進來的行')
    原行 = _原行(lines)
    行文 = {id(t): 原行[i] for i, (t, _) in enumerate(原)}
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1:
        raise 拒('所求不是剛好一個')
    Q, Q尾 = (asks[0][0][0], asks[0][1])
    比, 合, 花 = ([], [], [])
    for t, 尾 in 原:
        if t.名 in ('ask', '參考算法') or QC.常識行(尾):
            continue
        if t.名 == 'ratio' and len(t) in (2, 3) and _列(t[0]) and _列(t[1]):
            比.append(t)
        elif t.名 == 'subset' and len(t) == 3 and Z.是數(t[2]):
            花.append((t, 尾))
        elif t.名 == 'equation' and len(t) == 2 and isinstance(t[0], 呼) and (t[0].名 == 'add') and Z.是數(t[1]):
            合.append((t, 尾))
        elif _有數(t):
            raise 拒(f'有別的有數行（{Z._印(t)[:40]}）')
    if len(比) != 1 or len(合) != 1:
        raise 拒('不是 ratio([甲, 乙], [a, b]) 和 equation(add(…), T) 各一行')
    名們, 比們 = ([_群(x) for x in _列(比[0][0])], _列(比[0][1]))
    if len(名們) != 2 or len(比們) != 2 or (not all((Z.是數(x) for x in 比們))) or (名們[0] == 名們[1]):
        raise 拒('ratio 不是兩項')
    a, b = (_句數(比們[0], 行文[id(比[0])]), _句數(比們[1], 行文[id(比[0])]))
    if a <= 0 or b <= 0:
        raise 拒('ratio 不是正數')
    U = _單(比[0][2]) if len(比[0]) == 3 else None
    e, e尾 = 合[0]
    項 = list(e[0])
    if len(項) != 2 or not all((isinstance(h, 呼) and h.名 == 'have' and (len(h) >= 3) and (str(h[2]).strip() == '?') for h in 項)):
        raise 拒('合計那行不是兩個 have(?, …) 相加')
    if sorted((_群(h[0]) for h in 項)) != sorted(名們) or len({_單(h[1]) for h in 項}) != 1:
        raise 拒('合計那行的兩項跟 ratio 的兩群對不上')
    if U is not None and _單(項[0][1]) != U:
        raise 拒('合計的單位跟 ratio 的單位不同')
    句 = ' ' + ' '.join((QC.取問句(e尾) or '').lower().split()) + ' '
    if not _總字.search(句):
        raise 拒('合計那句沒說 total／altogether…')
    T = _說數.數值(e[1])
    haves = [x for x in _走(Q) if isinstance(x, 呼) and x.名 == 'have']
    if not haves or len({(_群(h[0]), _單(h[1])) for h in haves}) != 1:
        raise 拒('所求裡的 have 不是同一個')
    X, XU = (_群(haves[0][0]), _單(haves[0][1]))
    if X not in 名們 or XU != _單(項[0][1]) or str(haves[0][2]).strip() != '?':
        raise 拒('所求不是 ratio 裡的哪一群')
    x = a if X == 名們[0] else b
    v, 式 = (T * x / (a + b), f'{QC.分數字(T)} × {QC.分數字(x)} ÷ ({QC.分數字(a)} + {QC.分數字(b)})')
    q句 = ' ' + ' '.join((QC.取問句(Q尾) or '').lower().split()) + ' '
    問 = ' ' + ' '.join(QC.問句段(QC.取問句(Q尾)).lower().split()) + ' '
    ask數 = [y for y in _走(Q) if not isinstance(y, 呼) and Z.是數(y)]
    m = re.search(f'\\b{re.escape(X)}\\s+{_花字}\\s+(\\d+/\\d+|\\d+(?:\\.\\d+)?%)\\s+of\\b', q句)
    if len(花) > 1:
        raise 拒('subset 不只一行')
    if 花:
        t, 尾 = 花[0]
        if _單(t[0]) != f'{X} {XU}' and _單(t[0]) != X:
            raise 拒(f'subset 的整體（{_單(t[0])}）不是所求那群')
        p = _比值(t[2], ' ' + (QC.取問句(尾) or '').lower() + ' ')
        if not 0 < p < 1:
            raise 拒('subset 不是單純的幾成')
        末 = len(haves[0]) >= 4 and _單(haves[0][3]) in ('left', 'remaining', 'now', 'end', '末')
        if not (_剩字.search(問) or 末) or ask數:
            raise 拒('有 subset，所求卻不是剩下的那一份')
        v, 式 = (v * P.其餘比(p), f'{式} × (1 − {QC.分數字(p)})')
    elif m:
        p = _幾成(m.group(1))
        if p is None or not 0 < p < 1:
            raise 拒('花掉的幾成讀不懂')
        字 = m.group(1).strip()
        p = _句數(字[:-1], 行文[id(asks[0][0])]) / 100 if 字.endswith('%') else _句數(字, 行文[id(asks[0][0])])
        if not _剩字.search(問):
            raise 拒('說了花掉，問句卻沒問剩多少')
        if any((Z.數值(y) != p for y in ask數)):
            raise 拒('所求裡的數跟句子說的幾成對不上')
        v, 式 = (v * P.其餘比(p), f'{式} × (1 − {QC.分數字(p)})')
    elif ask數 or len(haves) != 1 or _剩字.search(問) or re.search(f'\\b{_花字}\\b', q句):
        raise 拒('所求是算式／問剩下，句子沒說花掉幾成')
    if v <= 0 or v.denominator != 1:
        raise 拒(f'答案不是正整數（{QC.分數字(v)}）')
    if any((Z.是數(y) and Z.數值(y) == v for t, _ in 原 for y in t)):
        raise 拒('答案是卡上現成的數')
    return {'status': 'ok', 'value': QC.分數字(v), '積木': '比例網', '式': 式, '_說': v, '依據': f'列比合計：ratio([{名們[0]}, {名們[1]}], [{QC.分數字(a)}, {QC.分數字(b)}])、合計 {QC.分數字(T)}'}
