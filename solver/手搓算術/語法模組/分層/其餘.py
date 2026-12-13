# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句共用 as QC
from 分層 import 部分 as P
from 分層.百分比補集 import _單, _心, _字
from 分層 import 百分比補集 as _百
from 說式 import 數 as _說數
_數值, _源卡 = (_說數.數值, _說數.源卡)

def _比(v):
    if not Z.是數(v):
        raise _百.拒(f'比例不是數（{v}）')
    x = _數值(v)
    if _百.分數過一拒 and x >= 1 and re.fullmatch('\\s*\\d+\\s*/\\s*\\d+\\s*', str(v)):
        raise _百.拒(f'比例是 ≥ 1 的分數（{v}），不是其中一份')
    if x >= 1:
        x = x / 100
    if not 0 < x < 1:
        raise _百.拒('比例不在 0～1 之間')
    return x

def _整(v):
    n = F(int(str(v).strip()))
    s = str(v).strip()
    return _數值(s) if isinstance(s, _說數.源字) else n
呼 = Z.呼
_禁 = re.compile("\\b(not|never|than|more|fewer|less|percent|percentage|fraction|each|per|average|ratio|times|twice|half|total|altogether|combined|in all|money|dollars?|cost|how old|ago)\\b|n't\\b|%|\\$")
_其餘說 = re.compile('\\b(rest|remaining|remainder|other|others)\\b')
from 分層.比例網 import 拒, 網樹, _乘括
import sys as _sys
群主總數 = '--不要A3其餘群主總數' not in _sys.argv
引總部分 = '--不要A3其餘引總部分' not in _sys.argv
網開 = '--不要A3其餘網' not in _sys.argv
網乘開 = '--不要A3其餘網乘' not in _sys.argv
網量開 = '--不要A3其餘網量' not in _sys.argv
網換開 = '--不要A3其餘網換' not in _sys.argv
網事件開 = '--不要A3其餘網事件' not in _sys.argv
網關係開 = '--不要A3其餘網關係' not in _sys.argv
網比問開 = '--不要A3其餘網比問' not in _sys.argv
網補全開 = '--不要A3其餘網補全' not in _sys.argv
網新份開 = '--不要A3網新份' not in _sys.argv
網合比開 = '--不要A3網合比' not in _sys.argv
網收入開 = '--不要A3網收入' not in _sys.argv
網配方開 = '--不要A3網配方' not in _sys.argv
兄弟群開 = '--不要A2其餘兄弟群' not in _sys.argv
網取整開 = '--不要A3網取整' not in _sys.argv

def 答(lines):
    if 網取整開 and (去 := _去取整(lines)) is not None:
        why = []
        for f in (_網答, _網合比):
            if f is _網答 and (not 網開) or (f is _網合比 and (not 網合比開)):
                continue
            try:
                r = f(去, 取整=True)
            except 拒 as e:
                why.append(str(e))
                continue
            說 = r.pop('_說', None)
            v = F(r['value'])
            if v < 0:
                break
            n = int(v + F(1, 2))
            說 = _說數.說數(n, ('四捨五入', 說.說)) if isinstance(說, _說數.說數) else None
            return _說數.交(dict(r, value=str(n), 式=f"四捨五入({r['式']})", 依據=r['依據'] + '；問句說 rounded → 四捨五入'), 去, 說)
        r0 = 答_原(lines)
        return r0 if r0.get('status') == 'ok' else dict(r0, reason=r0.get('reason', '') + '｜網取整：' + '／'.join(why))
    return 答_原(lines)
_取整說 = re.compile(',?\\s*(?:when |if )?(?:rounded |round(?:ed)? off |rounding )?to the nearest (?:whole )?(?:percent(?:age)?(?: point)?|integer|whole number|number)\\b')

def _去取整(lines):
    out, 有 = ([], False)
    for l in lines:
        s = str(l)
        if s.lstrip().startswith('ask(') and '"' in s:
            k = s.index('"')
            q, n = _取整說.subn('', s[k:])
            if n:
                s, 有 = (s[:k] + q, True)
        out.append(s)
    return out if 有 else None

def _交(r, lines):
    return _說數.交(r, lines, r.pop('_說', None)) if isinstance(r, dict) else r

def 答_原(lines):
    try:
        return _交(_答(list(lines)), lines)
    except 拒 as e:
        r = {'status': '拒', 'reason': '其餘：' + str(e)}
    if 網開:
        try:
            return _交(_網答(list(lines)), lines)
        except 拒 as e:
            r = dict(r, reason=r['reason'] + '｜部分網：' + str(e))
    if 網合比開:
        try:
            return _交(_網合比(list(lines)), lines)
        except 拒 as e:
            r = dict(r, reason=r['reason'] + '｜網合比：' + str(e))
    if 網配方開:
        try:
            return _交(_網配方(list(lines)), lines)
        except 拒 as e:
            r = dict(r, reason=r['reason'] + '｜網配方：' + str(e))
    from 分層 import 收入扣項 as _收, 比例倒推 as _倒, 進度其餘 as _進, 等速累積 as _等, 網花費比 as _花, 子類合計 as _子
    from 分層 import 時點帳 as _時
    for 塊, 入口 in ((_收, _收.答), (_花, _花.答外), (_倒, _倒.答), (_進, _進.答), (_等, _等.答), (_子, _子.答), (_時, _時.答)):
        if not 塊.開:
            continue
        r2 = 入口([str(l) for l in lines])
        if r2.get('status') == 'ok':
            return r2
        r = dict(r, reason=r['reason'] + '｜' + r2.get('reason', ''))
    return r
_句號 = re.compile('#\\s*(\\d+)\\s*$')

def _兄弟群挑總(解, 有, 事, ri):
    if any((c[0] != '字面' for _, _, c in 解)) or len({G for G, _, _ in 解}) != 1:
        return 解
    句號 = {i: m.group(1) if (m := _句號.search(str(尾).strip())) else None for i, _, 尾 in 事}
    r號 = 句號.get(ri)
    if r號 is None:
        return 解
    行 = [next(iter(c[3])) for _, _, c in 解]
    if len(set(行)) != len(行) or any((句號.get(i) is None for i in 行)):
        return 解
    外 = [x for x, i in zip(解, 行) if 句號[i] != r號]
    return 外 if len(外) == 1 and len(外) < len(解) else 解

def _點名(句, 名):
    句字 = {_單(w) for w in re.findall("[a-z']+", 句)}
    字 = _字(名)
    if not 字:
        return False
    return all((w in 句字 or (len(w) >= 6 and any((len(x) >= 6 and x[:5] == w[:5] for x in 句字))) for w in 字))

def _答(lines):
    原 = _源卡(lines)
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1:
        raise 拒('所求不是剛好一個')
    Q尾 = asks[0][1]
    句 = ' ' + ' '.join(QC.問句段(QC.取問句(Q尾)).split()) + ' '
    if (m := _禁.search(句)):
        raise 拒(f'問句是別的形狀（{m.group(0)}）')
    事 = [(i, t, 尾) for i, (t, 尾) in enumerate(原) if t.名 not in ('ask', '參考算法')]
    其餘行 = [(i, t) for i, t, _ in 事 if t.名 == 'rest']
    if len(其餘行) != 1 or len(其餘行[0][1]) != 2 or any((isinstance(a, 呼) for a in 其餘行[0][1])):
        raise 拒('rest 行不是剛好一行 rest(a, b)')
    ri, rt = 其餘行[0]
    a, b = (_單(rt[0]), _單(rt[1]))
    用 = {ri}
    有, 常, 率, 比例 = ({}, {}, [], [])
    for i, t, 尾 in 事:
        if t.名 == 'rest':
            continue
        if QC.常識行(尾):
            if t.名 == 'have' and len(t) >= 3 and Z.是數(t[2]) and (not isinstance(t[0], 呼)):
                常[_單(t[0]), _單(t[1])] = (i, _數值(t[2]))
            continue
        if t.名 in ('have', 'buy') and len(t) >= 3 and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼)):
            k = (_單(t[0]), _單(t[1]))
            if k in 有:
                raise 拒(f'同一筆寫兩次（{k}）')
            有[k] = (i, t[2])
        elif t.名 == 'rate' and len(t) >= 4 and Z.是數(t[2]) and (str(t[3]).strip().lower() in ('each', 'per', '-')) and (not isinstance(t[0], 呼)):
            率.append((i, _單(t[0]), _單(t[1]), _數值(t[2])))
        elif t.名 in ('subset', 'percent') and len(t) == 3 and (not any((isinstance(x, 呼) for x in t))):
            比例.append((i, _單(t[0]), _單(t[1]), _比(t[2])))
        elif t.名 in QC.事件名 or any((Z.是數(x) or isinstance(x, 呼) for x in t)):
            raise 拒(f'有別的有數行／事件（{Z._印(t)[:40]}）')

    def 找總(G):
        心 = _心(G)
        cands = []
        for (主, 物), (i, v) in 有.items():
            if not Z.是數(v):
                continue
            if 物 == G and (not _其餘說.search(G)):
                cands.append(('字面', 物, _數值(v), {i}))
            for j, C, X, r in 率:
                if C == 物 and _心(X) == 心:
                    cands.append(('每個', X, _數值(v) * r, {i, j}))
            if 主 == G:
                for (A, B), (j, k) in 常.items():
                    if A == 物:
                        cands.append(('換算', B, _數值(v) * k, {i, j}))
        合成 = [c for c in cands if c[0] != '字面']
        if not cands and 群主總數:
            for (主, 物), (i, v) in 有.items():
                if 主 == G and Z.是數(v) and 比例 and all((k[0] != G for k in 有 if k != (主, 物))):
                    cands.append(('群主', 物, _數值(v), {i}))
        return 合成 or cands
    解 = []
    for G, Fn in ((a, b), (b, a)):
        for c in 找總(G):
            解.append((G, Fn, c))
    if len(解) > 1 and 兄弟群開:
        解 = _兄弟群挑總(解, 有, 事, ri)
    if len(解) != 1:
        raise 拒(f'總數不是剛好一個（{len(解)}）')
    G, Fn, (種, 單位, 總, 總行) = 解[0]
    用 |= 總行
    心 = _心(單位)

    def 算(v, 深=0):
        if Z.是數(v):
            return _數值(v)
        if 深 > 4:
            raise 拒('部分的算式太深')
        if isinstance(v, 呼) and v.名 == 'have' and (len(v) >= 3) and (str(v[2]).strip() in ('?', '？')):
            k = (_單(v[0]), _單(v[1]))
            if k not in 有:
                raise 拒(f'部分的算式引用不到（{k}）')
            return 算(有[k][1], 深 + 1)
        if isinstance(v, 呼) and v.名 in ('add', 'sub', 'mul') and (len(v) >= 2):
            xs = [算(x, 深 + 1) for x in v]
            if v.名 == 'add':
                return sum(xs, F(0))
            if v.名 == 'sub':
                return xs[0] - sum(xs[1:], F(0))
            r = F(1)
            for x in xs:
                r *= x
            return r
        raise 拒('部分的算式讀不懂')
    總鍵 = {k for k, (i, _) in 有.items() if i in 總行}

    def _引總(v):
        if not (isinstance(v, 呼) and v.名 == 'mul' and (len(v) >= 2)):
            return False
        引 = [x for x in v if isinstance(x, 呼)]
        return len(引) == 1 and 引[0].名 == 'have' and (len(引[0]) >= 3) and ((_單(引[0][0]), _單(引[0][1])) in 總鍵) and all((Z.是數(x) for x in v if not isinstance(x, 呼)))
    部分, 式 = ([], [])
    for (主, 物), (i, v) in 有.items():
        if i in 用:
            continue
        if _心(物) != 心 and 主 != G and (not (引總部分 and _引總(v))):
            raise 拒(f'有別的物的有數行（{主}, {物}）')
        x = 算(v)
        部分.append(((主, 物), x))
        式.append(QC.分數字(x))
        用.add(i)
    for i, Gp, X, p in 比例:
        if Gp not in (G, 單位):
            raise 拒(f'比例行的群（{Gp}）不是總數那一群（子群的子群交給比例鏈，train-474）')
        部分.append(((Gp, X), 總 * p))
        式.append(f'{QC.分數字(總)} × {QC.分數字(p)}')
        用.add(i)
    if not 部分:
        raise 拒('沒有部分')
    沒用 = [i for i, t, 尾 in 事 if i not in 用 and (not QC.常識行(尾)) and any((Z.是數(x) or isinstance(x, 呼) for x in t))]
    if 沒用:
        raise 拒('有數的行沒用到')
    點心 = 群主總數 and 種 == '群主' and _點名(句, _心(Fn))
    if not (_點名(句, Fn) or _其餘說.search(句) or 點心):
        raise 拒(f'問句沒點名其餘那一份（{Fn}）')
    for (主, 物), _ in 部分:
        名 = 物 if 物 != 單位 and _心(物) == 心 and (物 != 心) else 主
        if _點名(句, 名) and (not _點名(句, Fn)):
            raise 拒(f'問句點名的是部分（{名}）')
    值 = 總 - sum((x for _, x in 部分), F(0))
    if 值 <= 0:
        raise 拒('其餘不是正數')
    if Z.非整數不行(值, 單位):
        raise 拒('個數不是整數')
    return {'status': 'ok', 'value': QC.分數字(值), '_說': 值, '積木': '其餘', '式': f"{QC.分數字(總)} − ({' + '.join(式)})", '依據': f'總數（{種}）{QC.分數字(總)} {單位}；其餘＝{Fn}'}
_網禁 = re.compile("\\b(not|never|than|more|fewer|less|percent|percentage|fraction|each|per|average|ratio|times|twice|total|altogether|combined|in all|how old|ago)\\b|n't\\b|%")
_錢問 = re.compile('\\b(money|dollars?|cost)\\b|\\$')
_別名說 = re.compile('\\b(remaining|remainder|rest|left)\\b')
_錢單位 = {'dollar', 'money', 'usd', '$', 'cash'}
_否定 = re.compile("\\b(fail|fails|failed|not|never|without|no)\\b|n't\\b")

def _字面(a):
    return any((_字面(x) for x in a)) if isinstance(a, 呼) else Z.是數(a)

def _網換(換們, 點, 父, 值, 式, 單位, 句):
    m = re.search('\\bhow many ([a-z]+)', 句)
    時 = ('hour', 'minute', 'second', 'day', 'week', 'month', 'year')
    if m:
        目 = _單(m.group(1))
    elif re.search('\\bhow long\\b', 句):
        終 = {_心(e[4]) for e in 換們 if e[0] == '率' and _心(e[4]) in 時}
        if len(終) != 1:
            raise 拒('網換：how long 對不到剛好一個時間單位')
        目 = 終.pop()
    else:
        raise 拒('網換：問句不是 how many <單位>／how long')
    起們 = 點 or [x for x in 父 if any((e[1] == x for e in 換們))]
    if not 起們:
        raise 拒('網換：換算行接不到任何一份')
    if any((_別名說.search(x) or isinstance(父[x][1], tuple) for x in 起們)):
        raise 拒('網換：起點是中間剩下的或固定量那份')
    用, 總, 式們 = (set(), F(0), [])

    def 心(w):
        return _心(w.split(' of ')[0]) if ' of ' in w else _心(w)
    for x in 起們:
        u, v, s = (單位, 值[x], 式[x])
        for _ in range(4):
            if 心(u) == 心(目):
                break
            能 = []
            for k, e in enumerate(換們):
                if k in 用:
                    continue
                if e[0] == '價':
                    if e[1] == x and 心(u) in _錢單位:
                        能.append((k, e[3], v / e[2], f'({s}) ÷ {QC.分數字(e[2])}'))
                else:
                    _, Y, U, r, D = e
                    if 心(u) == 心(D) and Y != x:
                        能.append((k, U, v * r, f'{_乘括(s)} × {QC.分數字(r)}'))
                    elif Y == x and 心(u) == 心(U):
                        能.append((k, D, v / r, f'({s}) ÷ {QC.分數字(r)}'))
            if len(能) != 1:
                raise 拒(f'網換：{x} 從 {u} 接得上的換算行不是剛好一行（{len(能)}）')
            k, u, v, s = 能[0]
            用.add(k)
        if 心(u) != 心(目):
            raise 拒(f'網換：{x} 換不到問的單位（{目}）')
        總 += v
        式們.append(s)
    if len(用) != len(換們):
        raise 拒('網換：有換算行沒用到')
    if 總 <= 0 or Z.非整數不行(總, 目):
        raise 拒('網換：答案不是正整數')
    return {'status': 'ok', 'value': QC.分數字(總), '_說': 總, '積木': '其餘', '式': ' + '.join(式們), '依據': f"部分網＋網換：{'、'.join(起們)} 換到 {目}"}
_移名 = {'give', 'transfer', 'move', 'send'}
_出名 = {'leave', 'lose', 'remove', 'die', 'escape', 'quit'}
_入名 = {'join', 'arrive', 'come'}
_已知名 = {'have', 'buy', 'change', 'subset', 'percent', 'rest', 'price', 'rate', 'ask', '參考算法', 'equal', 'equation', 'count', 'kind', 'ratio', 'same'} | _移名 | _出名 | _入名
_留說 = re.compile('\\b(stay|stays|stayed|remain|remains|remained|still|now)\\b')

def _讀事件(t):
    if t.名 in _移名 and len(t) == 4 and (not any((isinstance(x, 呼) for x in t[:3]))) and (Z.是數(t[3]) or isinstance(t[3], 呼)):
        return ('移', _單(t[0]), _單(t[1]), t[3], _單(t[2]))
    if t.名 in _出名 | _入名 and len(t) >= 2 and (not isinstance(t[0], 呼)) and (Z.是數(t[1]) or isinstance(t[1], 呼)) and (not any((Z.是數(x) or isinstance(x, 呼) for x in t[2:]))):
        return ('出' if t.名 in _出名 else '入', _單(t[0]), None, t[1], None)
    return None

def _網事件(事們, 父, 值, 式, 單位, 句, 祖先, 點名):
    別名 = {}

    def 找(名):
        if 名 in 父:
            return 名
        if 名 == 單位 or (_心(名) == _心(單位) and len(名.split()) == 1):
            return '總'
        字 = _字(名)
        c = [x for x in 父 if 字 and 字 <= _字(x)]
        if len(c) != 1:
            raise 拒(f'網事件：{名} 對不到剛好一份（{len(c)}）')
        別名.setdefault(c[0], set()).add(名)
        return c[0]

    def 量(v, n):
        if Z.是數(v):
            x = _數值(v)
            if 0 < x < 1:
                return (值[n] * x, f'{QC.分數字(x)} × {QC.分數字(值[n])}')
            return (x, QC.分數字(x))
        if isinstance(v, 呼) and v.名 == 'mul' and (len(v) == 2):
            數 = [y for y in v if Z.是數(y)]
            引 = [y for y in v if isinstance(y, 呼)]
            if len(數) == 1 and len(引) == 1 and (引[0].名 in ('rest', 'subset', 'have')) and (len(引[0]) >= 2) and (not isinstance(引[0][1], 呼)):
                m = 找(_單(引[0][1]))
                p = _數值(數[0])
                return (值[m] * p, f'{QC.分數字(p)} × {QC.分數字(值[m])}')
        raise 拒('網事件：事件的量讀不懂')
    動 = []
    for 種, a, b, v, 物 in 事們:
        if 種 == '移':
            if _心(物) != _心(單位):
                raise 拒(f'網事件：移動的東西（{物}）不是總數的單位')
            s, d = (找(a), 找(b))
            if '總' in (s, d) or s == d:
                raise 拒('網事件：移動的兩邊不是兩份')
        else:
            s = 找(a) if 種 == '出' else None
            d = 找(a) if 種 == '入' else None
        q, q式 = 量(v, s or d)
        if q <= 0 or Z.非整數不行(q, 單位) or (s is not None and q > 值[s]):
            raise 拒('網事件：事件的量不是合理的正整數')
        動.append((s, d, q, q式))
    if not _留說.search(句):
        raise 拒('網事件：問句沒說事件之後（now／still／stayed／remain）')
    點 = [x for x in 父 if 點名(x) or any((_點名(句, a) for a in 別名.get(x, ())))]
    點 = [x for x in 點 if not any((x in set(祖先(y)) for y in 點 if y != x))]
    if len(點) == 1:
        x = 點[0]
    elif not 點:
        x = '總'
    else:
        raise 拒(f'網事件：問句點名的份不是剛好一個（{點[:3]}）')
    if _別名說.search(x):
        raise 拒('網事件：問的是中間那份剩下的（別名）')

    def 在(n):
        return n is not None and (x == '總' or n == x or x in set(祖先(n)))
    後, 加 = (值[x], '')
    for s, d, q, q式 in 動:
        if 在(s) and (not 在(d)):
            後, 加 = (後 - q, 加 + f' − {q式}')
        elif 在(d) and (not 在(s)):
            後, 加 = (後 + q, 加 + f' + {q式}')
    if 後 <= 0 or Z.非整數不行(後, 單位):
        raise 拒('網事件：答案不是正整數')
    return {'status': 'ok', 'value': QC.分數字(後), '_說': 後, '積木': '其餘', '式': f'({式[x]}){加}', '依據': f"部分網＋網事件：問 {('總數' if x == '總' else x)}，{len(動)} 個事件"}

def _引份(x):
    if isinstance(x, 呼) and x.名 in ('subset', 'have', 'rest') and (len(x) >= 2) and (not any((isinstance(y, 呼) for y in x[:2]))) and (not _字面(x)):
        return _單(x[1])
    return None

def _倍份(x):
    if _引份(x):
        return (_引份(x), F(1))
    if isinstance(x, 呼) and x.名 == 'mul' and (len(x) == 2):
        數 = [y for y in x if Z.是數(y)]
        引 = [y for y in x if isinstance(y, 呼)]
        if len(數) == 1 and len(引) == 1 and _引份(引[0]):
            return (_引份(引[0]), _數值(數[0]))
    return None

def _讀關係(t):
    if t.名 not in ('equal', 'equation') or len(t) != 2:
        return None
    A, B = (_倍份(t[0]), _倍份(t[1]))
    if not A or not B or A[0] == B[0] or (A[1] != 1 and B[1] != 1):
        return None
    return (A[0], B[0], B[1] / A[1])

def _網關係(樹邊, 關們):
    成員 = {x for a, b, _ in 關們 for x in (a, b)}
    權 = {next(iter(sorted(成員))): _說數.常數(1, '一')}
    for _ in range(len(關們) + 1):
        for a, b, k in 關們:
            if b in 權 and a not in 權:
                權[a] = 權[b] * k
            elif a in 權 and b not in 權:
                權[b] = 權[a] / k
            elif a in 權 and b in 權 and (權[a] != 權[b] * k):
                raise 拒('網關係：關係互相矛盾')
    if len(關們) + 1 != len(成員) or set(權) != 成員 or any((w <= 0 for w in 權.values())):
        raise 拒('網關係：關係沒把幾份連成一棵樹')
    子 = {x for _, x, _ in 樹邊}
    有子 = {g for g, _, _ in 樹邊}
    在樹 = [m for m in 成員 if m in 子 or m in 有子]
    聯 = set().union(*(_字(m) for m in 成員))
    池們 = [x for x in 子 - 有子 if x not in 成員 and all((_字(m) for m in 成員)) and (_字(x) == 聯)]
    邊 = list(樹邊)
    if not 在樹 and len(池們) == 1:
        池 = 池們[0]
    elif not 池們 and len(在樹) == 1 and (在樹[0] not in 有子) and any((x == 在樹[0] and p is None for _, x, p in 樹邊)):
        m, 池 = (在樹[0], '\x00池')
        g = next((g for g, x, _ in 樹邊 if x == m))
        獨 = sum((1 for h, _, _ in 樹邊 if h == g)) == 1
        邊 = [(h, 池 if x == m else x, (F(1) if 獨 else None) if x == m else p) for h, x, p in 樹邊]
    else:
        raise 拒('網關係：找不到那幾份要分的池')
    和 = sum(權.values(), F(0))
    return 邊 + [(池, m, 權[m] / 和) for m in sorted(成員)]
_收入詞 = {'earning', 'earnings', 'income', 'salary', 'pay', 'paycheck', 'wage', 'wages', 'money'}

def _引行(r, 原):
    if not isinstance(r, 呼):
        return None
    問 = [k for k, x in enumerate(r) if not isinstance(x, 呼) and str(x).strip() in ('?', '？')]
    if len(問) != 1 or any((isinstance(x, 呼) for x in r)):
        return None
    中 = [(i, _數值(t[問[0]])) for i, (t, 尾) in enumerate(原) if t.名 == r.名 and len(t) == len(r) and (not QC.常識行(尾)) and (not any((isinstance(x, 呼) for x in t))) and Z.是數(t[問[0]]) and all((k == 問[0] or _單(t[k]) == _單(r[k]) for k in range(len(r))))]
    return 中[0] if len(中) == 1 else None

def _算引(v, 原, 用):
    if isinstance(v, 呼) and v.名 in ('add', 'sub', 'mul') and (len(v) >= 2):
        xs = [_算引(x, 原, 用) for x in v]
        if any((x is None for x in xs)):
            return None
        if v.名 == 'mul':
            值 = F(1)
            for x, _ in xs:
                值 *= x
            return (值, ' × '.join((_乘括(s) for _, s in xs)))
        if v.名 == 'add':
            return (sum((x for x, _ in xs), F(0)), ' + '.join((s for _, s in xs)))
        return (xs[0][0] - sum((x for x, _ in xs[1:]), F(0)), ' − '.join((_乘括(s) if k else s for k, (_, s) in enumerate(xs))))
    中 = _引行(v, 原)
    if not 中:
        return None
    用.add(中[0])
    return (中[1], QC.分數字(中[1]))

def _收入總(原):
    行 = [(i, t, 尾) for i, (t, 尾) in enumerate(原) if t.名 not in ('ask', '參考算法') and (not QC.常識行(尾))]
    比群 = set()
    比份 = set()
    for _, t, _ in 行:
        if any((isinstance(x, 呼) for x in t)) or len(t) != 3:
            continue
        if t.名 in ('subset', 'percent') and Z.是數(t[2]):
            比群.add(_單(t[0]))
            比份.add(_單(t[1]))
        elif t.名 not in ('rest', 'have', 'sell', 'buy', 'rate', 'commission') and Z.是數(t[1]):
            比群.add(_單(t[2]))
    推 = []
    for i, t, _ in 行:
        if t.名 == 'have' and len(t) >= 3 and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼)) and isinstance(t[2], 呼) and (not _字面(t[2])) and (_單(t[1]) in 比群):
            用 = {i}
            r = _算引(t[2], 原, 用)
            if r and len(用) >= 3:
                推.append((用, _單(t[0]), _單(t[1]), r[0], r[1]))
    if 推:
        return 推[0] if len(推) == 1 else None
    佣, 售 = ([], [])
    for i, t, 尾 in 行:
        if any((isinstance(x, 呼) for x in t)):
            continue
        p = None
        if t.名 == 'rate' and len(t) == 4 and (_單(t[0]) == 'commission') and Z.是數(t[2]):
            p = _數值(t[2])
        elif t.名 == 'commission' and len(t) == 3 and Z.是數(t[1]):
            p = _數值(t[1])
        if p is not None:
            佣.append((i, p))
        elif t.名 == 'sell' and len(t) >= 3 and Z.是數(t[2]) and re.search(f'\\$\\s?{re.escape(str(t[2]).strip())}(?![\\d.])', 尾.replace(',', '')):
            售.append((i, _單(t[0]), _數值(t[2])))
    根 = [g for g in 比群 - 比份 if _心(g) in _收入詞]
    if len(佣) != 1 or len(售) != 1 or (not 0 < 佣[0][1] < 1) or (len(根) != 1):
        return None
    (i, p), (j, 主, S) = (佣[0], 售[0])
    return ({i, j}, 主, 根[0], p * S, f'{QC.分數字(p)} × {QC.分數字(S)}')

def _主人鏈(原, 跳=frozenset()):
    常 = {}
    for t, 尾 in 原:
        if QC.常識行(尾) and t.名 == 'have' and (len(t) >= 3) and Z.是數(t[2]) and (not isinstance(t[0], 呼)):
            常[_單(t[0])] = (_單(t[1]), _數值(t[2]))
    行 = [(i, t) for i, (t, 尾) in enumerate(原) if t.名 not in ('ask', '參考算法') and (not QC.常識行(尾)) and (i not in 跳)]
    用掉, 量們 = (set(), [])
    for i, t in 行:
        if not (t.名 == 'rate' and len(t) == 4 and Z.是數(t[2]) and (not any((isinstance(x, 呼) for x in t)))):
            continue
        O, U, r, D = (_單(t[0]), _單(t[1]), _數值(t[2]), _單(t[3]))
        每 = D in ('each', 'per', '-')
        配 = []
        for j, h in 行:
            if j == i or h.名 != 'have' or len(h) < 3 or isinstance(h[0], 呼) or isinstance(h[1], 呼) or (_單(h[0]) != O):
                continue
            物, v = (_單(h[1]), h[2])
            if not (物 == D or (每 and 物 in ('person', 'people'))):
                continue
            if Z.是數(v):
                配.append((j, _數值(v)))
            elif isinstance(v, 呼) and v.名 == 'count' and (len(v) >= 2) and (not any((isinstance(x, 呼) or Z.是數(x) for x in v))):
                n名 = F(len(v))
                有位 = _說數.說式.開 and j < len(原) and (原[j][0] is h)
                配.append((j, _說數.說數(n名, ('數名', j, (2,))) if 有位 else n名))
        if len(配) != 1 or 配[0][0] in 用掉:
            continue
        用掉 |= {i, 配[0][0]}
        量們.append((O, U, 配[0][1] * r, 常))
    return (用掉, 量們)

def _網答(lines, 取整=False):
    from 分層.百分比補集 import 拒 as _比拒
    原 = _源卡(lines)
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1:
        raise 拒('所求不是剛好一個')
    句 = ' ' + ' '.join(QC.問句段(QC.取問句(asks[0][1])).split()) + ' '
    句禁 = re.sub('\\beach (week|day|month|year)\\b', ' ', 句) if 網換開 else 句
    合計問 = 網關係開 and bool(re.search('\\btotal\\b', 句禁))
    比問 = 網比問開 and bool(re.search('\\bwhat percent(age)? of\\b', 句禁)) and (not re.search('\\b(round|rounded|chance)\\b', 句禁))
    句檢 = re.sub('\\bwhat percent(age)? of\\b', ' ', 句禁) if 比問 else 句禁
    if (m := _網禁.search(re.sub('\\btotal\\b', ' ', 句檢) if 合計問 else 句檢)):
        raise 拒(f'問句是別的形狀（{m.group(0)}）')
    總們, 收們, 邊 = ([], [], [])
    關們 = []
    衍們, 述們 = ([], [])
    乘們 = []
    換們, 買們 = ([], [])
    事們 = []
    收 = _收入總(原) if 網收入開 else None
    收名 = 收[2] if 收 else None
    用掉, 量們 = _主人鏈(原, 收[0] if 收 else frozenset()) if 網量開 else (set(), [])
    餘引 = []
    種們, 同們, 合式 = ([], [], None)
    餘減 = []
    if 收:
        用掉 = set(用掉) | 收[0]
        總們.append((收[1], 收名, 收[3]))
        合式 = 收[4]
    for i, (t, 尾) in enumerate(原):
        if t.名 in ('ask', '參考算法') or QC.常識行(尾) or i in 用掉:
            continue
        if 收名 and len(t) == 3 and (t.名 not in ('subset', 'percent', 'rest', 'have')) and (not any((isinstance(x, 呼) for x in t))) and (_單(t[2]) == 收名) and Z.是數(t[1]):
            try:
                邊.append(('比', 收名, _單(t.名), _比(str(t[1]).strip())))
            except (_比拒, ValueError, ZeroDivisionError) as e:
                raise 拒(f'比例讀不懂（{e}）')
            continue
        if 收名 and t.名 == 'rest' and (len(t) == 2) and (not isinstance(t[0], 呼)) and isinstance(t[1], 呼) and (t[1].名 == 'sub') and (not _字面(t[1])):
            餘減.append((_單(t[0]), {_單(x.名) for x in t[1] if isinstance(x, 呼)}))
            continue
        if 網補全開 and t.名 in ('kind', 'same') and (len(t) >= 2) and all((not isinstance(x, 呼) and (not Z.是數(x)) and ('[' not in str(x)) for x in t)):
            if t.名 == 'same':
                同們.append({_單(x) for x in t})
            elif len(t) >= 3:
                種們.append((_單(t[0]), [_單(x) for x in t[1:]]))
            continue
        if 網關係開 and (關 := _讀關係(t)):
            關們.append(關)
            continue
        if 比問 and t.名 == 'have' and (len(t) >= 3) and (_單(t[0]) in ('percent', 'percentage')) and Z.是數(t[2]) and (str(t[2]).strip() == '100'):
            continue
        if 網比問開 and t.名 == 'have' and (len(t) >= 3) and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼)) and (倍 := _倍份(t[2])) and (倍[1] != 1):
            衍們.append((_單(t[0]), _單(t[1]), 倍[1], 倍[0]))
            continue
        if 網比問開 and len(t) == 3 and (t.名 not in _已知名) and (not any((isinstance(x, 呼) for x in t))) and (Z.是數(t[2]) or str(t[2]).strip().lower() == 'rest'):
            述們.append((t.名, _單(t[0]), _單(t[1]), t[2]))
            continue
        if 網關係開 and t.名 == 'rest' and (len(t) == 3) and isinstance(t[2], 呼) and (t[2].名 == 'sub') and (not _字面(t[2])) and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼)):
            邊.append(('餘', _單(t[0]), _單(t[1])))
            continue
        if 網關係開 and t.名 == 'subset' and (len(t) == 3) and re.fullmatch('\\d+', str(t[2]).strip()) and (int(str(t[2]).strip()) >= 1) and re.search(f'(?<![#\\d.]){int(str(t[2]).strip())}(?![\\d.])', 尾) and (not re.search('%|percent', 尾)):
            邊.append(('定', _單(t[0]), _單(t[1]), _整(t[2])))
            continue
        if 網量開 and t.名 == 'rest' and (len(t) == 3) and isinstance(t[2], 呼) and (not _字面(t[2])) and (not isinstance(t[0], 呼)) and (len(t[2]) >= 2):
            邊.append(('餘', '\x00總', _單(t[0])))
            餘引.append((_單(t[2][0]), _單(t[2][1])))
            continue
        if 網事件開 and (事 := _讀事件(t)):
            事們.append(事)
            continue
        if any((isinstance(x, 呼) for x in t)):
            if t.名 == 'have' and (not _字面(t)):
                continue
            raise 拒(f'有算式行（{Z._印(t)[:40]}）')
        if 網換開 and t.名 == 'buy' and (len(t) == 3) and Z.是數(t[2]):
            買們.append((_單(t[0]), _單(t[1]), _數值(t[2])))
        elif t.名 in ('have', 'buy') and len(t) >= 3 and Z.是數(t[2]):
            總們.append((_單(t[0]), _單(t[1]), _數值(t[2])))
        elif t.名 == 'change' and len(t) >= 3 and Z.是數(t[2]) and (_數值(t[2]) > 0):
            收們.append((_單(t[0]), _單(t[1]), _數值(t[2])))
        elif t.名 in ('subset', 'percent') and len(t) == 3:
            v = str(t[2]).strip()
            try:
                源 = v if isinstance(v, _說數.源字) else None
                if (m := re.fullmatch('(\\d+(?:\\.\\d+)?)/(\\d+(?:\\.\\d+)?)', v)) and '.' in v:
                    v = str(F(m.group(1)) / F(m.group(2)))
                else:
                    源 = None
                p = _比(v)
                if 源 is not None and p == F(源.split('/')[0]) / F(源.split('/')[1]):
                    p = _說數.說數(p, ('位', 源.原序, 源.路徑))
            except (_比拒, ValueError, ZeroDivisionError) as e:
                raise 拒(f'比例讀不懂（{e}）')
            邊.append(('比', _單(t[0]), _單(t[1]), p))
        elif t.名 == 'rest' and len(t) == 2:
            邊.append(('餘', _單(t[0]), _單(t[1])))
        elif 網乘開 and t.名 == 'price' and (len(t) in (2, 3)) and Z.是數(t[1]) and (len(t) == 2 or str(t[2]).strip().lower() in ('each', 'per', '-')):
            乘們.append((_單(t[0]), 'dollar', _數值(t[1]), '價'))
        elif 網乘開 and t.名 == 'rate' and (len(t) == 4) and Z.是數(t[2]) and (str(t[3]).strip().lower() in ('each', 'per', '-')):
            乘們.append((_單(t[0]), _單(t[1]), _數值(t[2]), '每'))
        elif 網換開 and t.名 == 'price' and (len(t) == 3) and Z.是數(t[1]):
            換們.append(('價', _單(t[0]), _數值(t[1]), _單(t[2])))
        elif 網換開 and t.名 == 'rate' and (len(t) == 4) and Z.是數(t[2]):
            換們.append(('率', _單(t[0]), _單(t[1]), _數值(t[2]), _單(t[3])))
        elif any((Z.是數(x) for x in t)):
            raise 拒(f'有別的有數行（{Z._印(t)[:40]}）')
    if 述們:
        餘述 = {n for n, _, _, v in 述們 if str(v).strip().lower() == 'rest'}
        合組 = 網補全開 and 比問 and (not 餘述) and (len({s[0] for s in 述們}) == 1) and (len(述們) >= 2) and all((re.fullmatch('\\d+', str(s[3]).strip()) for s in 述們)) and any((w[:4] == 述們[0][0][:4] for w in re.findall('[a-z]+', 句)))
        if len(餘述) != 1 and (not 合組):
            raise 拒('述詞分組：寫 rest 的不是剛好一組')
        名 = 餘述.pop() if 餘述 else 述們[0][0]
        組 = [s for s in 述們 if s[0] == 名]
        外 = [s for s in 述們 if s[0] != 名]
        if len(組) >= 2 and len({s[1] for s in 組}) == 1 and (len({s[2] for s in 組}) == len(組)):
            群, 份們 = (組[0][1], [(s[2], s[3]) for s in 組])
        elif len(組) >= 2 and len({s[2] for s in 組}) == 1 and (len({s[1] for s in 組}) == len(組)):
            群, 份們 = (組[0][2], [(s[1], s[3]) for s in 組])
        else:
            raise 拒('述詞分組：分不出誰是群、誰是份')
        if 外:
            if len(外) != 1 or 總們 or 收們 or (外[0][2] != 群) or (not Z.是數(外[0][3])):
                raise 拒('述詞分組：組外的行不是總數')
            總們.append((外[0][1], 外[0][2], _數值(外[0][3])))
        if 合組:
            if 總們 or 收們:
                raise 拒('網補全：卡上另有總數，這組不一定是全部')
            總們.append((群, 群, sum((_整(v) for _, v in 份們), F(0))))
            合式 = '(' + ' + '.join((str(v).strip() for _, v in 份們)) + ')'
        for 份, v in 份們:
            if str(v).strip().lower() == 'rest':
                邊.append(('餘', 群, 份))
            elif re.fullmatch('\\d+', str(v).strip()):
                邊.append(('定', 群, 份, _整(v)))
            else:
                raise 拒('述詞分組：份的量不是個數')
    for G, 份名們 in 種們:
        對 = {s: [h for h in 總們 if h[1].startswith(s + ' ') and _心(h[1]) == _心(G)] for s in 份名們}
        缺 = [s for s in 份名們 if not 對[s]]
        有 = {s: c[0] for s, c in 對.items() if len(c) == 1}
        if len(缺) == 1 and len(有) == len(份名們) - 1 and (len(總們) - len(有) == 1):
            for s, h in 有.items():
                總們.remove(h)
                邊.append(('定', G, s, h[2]))
            邊.append(('餘', G, 缺[0]))
    for Fn, 引名 in 餘減:
        群們 = {e[1] for e in 邊 if e[0] == '比' and e[2] in 引名}
        if len(群們) != 1:
            raise 拒(f'網收入：rest 減掉的份對不到剛好一群（{Fn}）')
        邊.append(('餘', 群們.pop(), Fn))
    if not 邊:
        raise 拒('沒有比例／rest 行')
    if 句禁 != 句 and (not 換們):
        raise 拒('問句是別的形狀（each）')
    if 買們:
        if len(總們) == 1 and _心(總們[0][1]) in _錢單位 and all((b[0] == 總們[0][0] for b in 買們)):
            量們 = list(量們) + [(b[1], 總們[0][1], b[2], {}) for b in 買們]
        else:
            總們 += 買們
    if 總們 and 收們:
        raise 拒('總數有 have 也有收集')
    總式 = 合式
    if 網乘開 and len(總們) == 2:
        a, b = 總們
        邊群 = {e[1] for e in 邊 if e[0] == '比'} | {x for e in 邊 if e[0] == '餘' for x in e[1:]}
        部 = [h for h, o in ((a, b), (b, a)) if 網事件開 and h[0] == o[1] and (h[0] in 邊群)]
        if len(部) == 1:
            總們 = [h for h in 總們 if h is not 部[0]]
            量們 = list(量們) + [(部[0][1], 部[0][0], 部[0][2], {})]
        elif b[0] == a[1] or a[0] == b[1]:
            a, b = (a, b) if b[0] == a[1] else (b, a)
            總們 = [(a[0], b[1], a[2] * b[2])]
            總式 = f'{QC.分數字(a[2])} × {QC.分數字(b[2])}'
        else:
            邊群 = {e[1] for e in 邊 if e[0] == '比'} | {x for e in 邊 if e[0] == '餘' for x in e[1:]}
            每 = [h for h in 總們 if h[0] in 邊群]
            if len(每) == 1:
                總們 = [h for h in 總們 if h is not 每[0]]
                乘們.append((每[0][0], 每[0][1], 每[0][2], '每'))
    if len(總們) == 1:
        主, 單位, 總 = 總們[0]
        總式 = 總式 or QC.分數字(總)
    elif not 總們 and 收們 and (len({x for _, x, _ in 收們}) == 1) and (len({o for o, _, _ in 收們}) == 1):
        主, 單位 = (收們[0][0], 收們[0][1])
        總 = sum((v for _, _, v in 收們), F(0))
        總式 = '(' + ' + '.join((QC.分數字(v) for _, _, v in 收們)) + ')'
    else:
        raise 拒('總數不是剛好一筆')
    價合 = 網關係開 and len(乘們) > 1 and all((e[3] == '價' for e in 乘們))
    if len(乘們) > 1 and (not 價合):
        raise 拒('每份乘數不只一行')
    if 合計問 and (not 價合):
        raise 拒('問句是別的形狀（total）')
    總主 = 總們[0][0] if len(總們) == 1 else None
    for k in 餘引:
        if k != (總主, 單位):
            raise 拒(f'三格 rest 引用的不是總數那一行（{k}）')
    for O, U, v, 換 in 量們:
        for _ in range(3):
            if _心(U) == _心(單位) or U not in 換:
                break
            U, v = (換[U][0], v * 換[U][1])
        if _心(U) != _心(單位):
            raise 拒(f'主人那一份的單位（{U}）換不到總數的單位（{單位}）')
        邊.append(('量', O, v))
    問錢 = bool(_錢問.search(句)) or (價合 and bool(re.search('\\bhow much\\b|\\bbudget\\b', 句)))
    if 問錢 and _心(單位) not in _錢單位 and (not 收名) and (not (乘們 and 乘們[0][3] == '價')):
        raise 拒('問錢但總數不是錢')
    if 乘們 and 乘們[0][3] == '價' and (not 問錢):
        raise 拒('有單價但問的不是錢')

    def 是總(G):
        if _別名說.search(G) and G != 單位:
            return False
        if P.同字頭(G, 單位):
            return False
        if 網乘開 and 乘們 and (len(G.split()) == 1) and (len(單位.split()) == 1) and (len(G) >= 4) and 單位.endswith(G) and (單位 != G):
            return True
        if 網換開 and 買們 and (G in _錢單位) and (_心(單位) in _錢單位):
            return True
        if 網關係開 and 單位.startswith(G + ' of '):
            return True
        return G == 單位 or 單位.endswith(' of ' + G) or P.同字頭(單位, G) or (_心(G) == _心(單位) and len(G.split()) == 1)
    最近父 = [None]

    def 節(G):
        if G == '\x00總' or 是總(G):
            return '總'
        if 網新份開 and 已知(G):
            return G
        if P.同字頭(G, 單位) and (not _別名說.search(G)):
            前 = ' '.join(G.split()[:len(G.split()) - len(單位.split())])
            if 已知(前) and 前 != '總':
                return 前
            raise 拒(f'子群接不上（{G}）')
        return G

    def 節子(G):
        if 網新份開 and G != '\x00總' and (not 是總(G)) and P.同字頭(G, 單位) and (not _別名說.search(G)):
            前 = ' '.join(G.split()[:len(G.split()) - len(單位.split())])
            if not (已知(前) and 前 != '總'):
                return G
        return 節(G)
    樹邊, 已知們 = ([], {'總'})

    def 已知(x):
        return x in 已知們

    def 掛(子, 父名, p):
        樹邊.append((父名, 子, p))
        已知們.update((子, 父名))
    for e in 邊:
        if e[0] == '比':
            _, G, Fn, p = e
            g = 節(G)
            if not 已知(g):
                if not (_別名說.search(G) and 最近父[0] is not None):
                    raise 拒(f'比例行的群接不上（{G}）')
                掛(g, 最近父[0], None)
            掛(節子(Fn), g, p)
            最近父[0] = g
        elif e[0] == '量':
            掛(e[1], '總', ('量', e[2]))
        elif e[0] == '定':
            g = 節(e[1])
            if not 已知(g):
                raise 拒(f'字面個數的群接不上（{e[1]}）')
            掛(節(e[2]), g, ('量', e[3]))
        else:
            _, a, b = e
            na, nb = (節子(a), 節子(b))
            知 = [x for x in (na, nb) if 已知(x)]
            if not 知 and 網量開 and 量們 and (總主 in (a, b)):
                na, nb = ('總', nb) if a == 總主 else (na, '總')
                知 = ['總']
            if len(知) != 1:
                raise 拒(f'rest 行分不出哪邊是群（{a}, {b}）')
            g = 知[0]
            掛(nb if g == na else na, g, None)
    if 關們:
        樹邊 = _網關係(樹邊, [(節(a), 節(b), k) for a, b, k in 關們])
    父, 子們, 值, 式 = 網樹(樹邊, 根值=總, 根式=總式)
    if 衍們:
        for G, X, k, ref in 衍們:
            y = [ref] if ref in 值 else [n for n in 值 if n != '總' and _字(n) and (_字(n) <= _字(ref))]
            g = 節(G)
            if len(y) != 1 or g not in 值:
                raise 拒(f'網比問：引用的份（{ref}）或群（{G}）對不上')
            樹邊.append((g, X if X not in 值 else f'{G} {X}', ('量', k * 值[y[0]])))
        父, 子們, 值, 式 = 網樹(樹邊, 根值=總, 根式=總式)
    句字 = {_單(w) for w in re.findall("[a-z']+", 句)}

    def 點名(x):
        return _點名(句, x) or (bool(_字(x)) and all((w in 句字 or (len(w) >= 4 and any((y.startswith(w) for y in 句字))) or (收名 and len(w) >= 5 and w.endswith('ed') and (w[:-1] in 句字 or w[:-2] in 句字)) for w in _字(x))))
    點 = [x for x in 父 if 點名(x)]
    點 = [x for x in 點 if not any((y != x and set(_字(x)) < set(_字(y)) for y in 點))]

    def 祖先(x):
        while x in 父:
            x = 父[x][0]
            yield x
    點 = [x for x in 點 if not any((x in set(祖先(y)) for y in 點 if y != x))]
    if 比問:
        if 事們 or 換們 or 乘們:
            raise 拒('網比問：還有事件／換算／單價')
        if len(點) != 1:
            raise 拒(f'網比問：問句點名的份不是剛好一個（{點[:3]}）')
        x = 點[0]
        p = 父[x][0]
        from 分層 import 詞形 as _W
        句單 = ' ' + ' '.join((_W.詞組單數(w) for w in re.findall("[a-z']+", 句))) + ' '
        別稱 = {a for s in 同們 if 單位 in s for a in s}
        if not (點名(單位 if p == '總' else p) or (p == '總' and (_點名(句, _心(單位)) or any((f' {a} ' in 句單 for a in 別稱))))):
            raise 拒('網比問：問句的「of 誰」不是那一份的上一層')
        v = 值[x] / 值[p] * 100
        if not 0 < v < 100 or (v.denominator != 1 and (not 取整)):
            raise 拒('網比問：百分比不是 0～100 的整數')
        return {'status': 'ok', 'value': QC.分數字(v), '_說': v, '積木': '其餘', '式': f"{_乘括(式[x])} ÷ {_乘括(式[p], '+−×÷')} × 100", '依據': f"部分網＋網比問：{x} 佔 {('總數' if p == '總' else p)}"}
    if 事們:
        if 換們 or 乘們:
            raise 拒('網事件：事件和換算行／每份乘數都有')
        return _網事件(事們, 父, 值, 式, 單位, 句, 祖先, 點名)
    if 換們:
        if 乘們:
            raise 拒('每份乘數和換算行都有')
        return _網換(換們, 點, 父, 值, 式, 單位, 句)
    if 價合:
        配 = []
        for 物, _, k, _ in 乘們:
            c = [y for y in 父 if _字(y) and _字(y) <= _字(物) and (not _否定.search(y))]
            if len(c) != 1:
                raise 拒(f'網關係：單價（{物}）對不到剛好一份')
            配.append((c[0], k))
        對到 = {y for y, _ in 配}
        親 = {父[y][0] for y in 對到}
        if len(對到) != len(配) or len(親) != 1 or {y for y, _ in 子們[next(iter(親))]} != 對到:
            raise 拒('網關係：單價對到的份不是同一層的全部')
        if 點 and (not 合計問):
            raise 拒('網關係：問句點名了某一份，不是合計')
        v = sum((值[y] * k for y, k in 配), F(0))
        if v <= 0:
            raise 拒('答案不是正數')
        return {'status': 'ok', 'value': QC.分數字(v), '_說': v, '積木': '其餘', '式': ' + '.join((f'{_乘括(式[y])} × {QC.分數字(k)}' for y, k in 配)), '依據': f'部分網＋網關係：{len(配)} 份各乘單價相加'}
    乘 = 乘們[0] if 乘們 else None
    if 乘 and 乘[3] == '價':
        對 = [y for y in 父 if (y == 乘[0] or _心(y) == _心(乘[0])) and (not _否定.search(y))]
        if len(對) != 1 or (點 and 點 != 對):
            raise 拒(f'單價對不到剛好一份（{對[:3]}）')
        點 = 對
    if len(點) != 1:
        raise 拒(f'問句點名的群不是剛好一個（{點[:3]}）')
    x = 點[0]
    if _別名說.search(x):
        raise 拒('問的是中間那份剩下的（別名）')
    if isinstance(父[x][1], tuple):
        raise 拒('問的是主人那一份（率×量）本身，交給量綱鏈')
    v = 值[x]
    if v <= 0:
        raise 拒('答案不是正數')
    if Z.非整數不行(v, 單位):
        raise 拒('個數不是整數')
    依 = f'部分網：總數 {總式} {單位}；問 {x}（共 {len(父)} 份、{len(邊)} 條邊）'
    if 乘:
        群, U, k, 種 = 乘
        if 種 == '每':
            if not (節(群) == '總' or 群 == x or 群 in set(祖先(x))):
                raise 拒(f'每份乘數的群（{群}）不在問的那份上面')
            if not _點名(句, U):
                raise 拒(f'問句沒說每份的單位（{U}）')
        v = v * k
        return {'status': 'ok', 'value': QC.分數字(v), '_說': v, '積木': '其餘', '式': f'{_乘括(式[x])} × {QC.分數字(k)}', '依據': 依 + f'；每份 {QC.分數字(k)} {U}'}
    return {'status': 'ok', 'value': QC.分數字(v), '_說': v, '積木': '其餘', '式': 式[x], '依據': 依}
_合比問 = re.compile('\\bwhat percent(?:age)? of (?:the )?(.+?) (?:are|is|were|was|come|comes|came)\\b(.*)')

def _值(a):
    if not isinstance(a, 呼):
        return _數值(a) if Z.是數(a) else None
    xs = [_值(x) for x in a]
    if any((x is None for x in xs)) or not xs:
        return None
    if a.名 == 'neg' and len(xs) == 1:
        return -xs[0]
    if a.名 in ('add', 'mul'):
        v = xs[0]
        for x in xs[1:]:
            v = v + x if a.名 == 'add' else v * x
        return v
    if a.名 in ('sub', 'div') and len(xs) == 2:
        return xs[0] - xs[1] if a.名 == 'sub' else xs[0] / xs[1] if xs[1] else None
    return None

def _值引(a, 表):
    if isinstance(a, 呼) and a.名 == 'have' and (len(a) >= 3) and (str(a[2]).strip() == '?') and (not isinstance(a[0], 呼)) and (not isinstance(a[1], 呼)):
        return 表.get((_單(a[0]), _單(a[1])))
    if not isinstance(a, 呼):
        return _數值(a) if Z.是數(a) else None
    xs = [_值引(x, 表) for x in a]
    if any((x is None for x in xs)) or not xs:
        return None
    if a.名 in ('add', 'mul'):
        v = xs[0]
        for x in xs[1:]:
            v = v + x if a.名 == 'add' else v * x
        return v
    if a.名 in ('sub', 'div') and len(xs) == 2:
        return xs[0] - xs[1] if a.名 == 'sub' else xs[0] / xs[1] if xs[1] else None
    return None
_機率問 = re.compile("\\b(?:chance|probability|odds)\\b(?: that)? (?:it's|it is|it will be|it'll be|it was) (?:a |an |the )?(.+)")

def _網合比(lines, 取整=False):
    原 = _源卡(lines)
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1:
        raise 拒('所求不是剛好一個')
    句 = ' ' + ' '.join(QC.問句段(QC.取問句(asks[0][1])).lower().split()) + ' '
    全句 = QC.取問句(asks[0][1]).lower()
    機 = 網取整開 and re.search('\\bpercent', 句) and re.search('\\bat random\\b|\\brandomly\\b', 全句) and _機率問.search(句)
    if re.search('\\b(round|rounded|nearest|' + ('' if 機 else 'chance|probability|') + 'more|less|fewer|than|increase|decrease|change)\\b', 句):
        raise 拒('問句是別的形狀')
    if 機:
        W, 尾 = (None, ' ' + 機.group(1))
    else:
        m = _合比問.search(句)
        if not m:
            raise 拒('問句不是 what percent of W are P')
        W, 尾 = (m.group(1), m.group(2))
    否 = bool(re.search("\\bnot\\b|n't\\b", 尾))
    haves, 事們 = ([], [])
    引們, 子們, 餘們 = ([], [], [])
    for t, 行尾 in 原:
        if t.名 in ('ask', '參考算法') or QC.常識行(行尾):
            continue
        if t.名 == 'have' and len(t) >= 3 and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼)) and Z.是數(t[2]):
            if _單(t[0]) in ('percent', 'percentage') and _數值(t[2]) == 100:
                continue
            haves.append((_單(t[0]), _單(t[1]), _數值(t[2]), _單(t[3]) if len(t) >= 4 else '-'))
        elif t.名 == 'change' and len(t) == 3 and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼)) and ((d := _值(t[2])) is not None):
            事們.append((_單(t[1]), d))
        elif 網取整開 and t.名 == 'have' and (len(t) >= 3) and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼)) and isinstance(t[2], 呼):
            引們.append((_單(t[0]), _單(t[1]), t[2], _單(t[3]) if len(t) >= 4 else '-'))
        elif 網取整開 and t.名 in ('subset', 'percent') and (len(t) == 3) and (not any((isinstance(x, 呼) for x in t))) and Z.是數(str(t[2]).rstrip('%')):
            子們.append((_單(t[0]), _單(t[1]), _比(t[2])))
        elif 網取整開 and t.名 == 'rest' and (len(t) == 2) and (not any((isinstance(x, 呼) for x in t))):
            餘們.append((_單(t[0]), _單(t[1])))
        elif _字面(t):
            raise 拒(f'有別的有數行（{Z._印(t)[:40]}）')
    表 = {(o, x): n for o, x, n, _ in haves}
    while 引們:
        進 = [h for h in 引們 if _值引(h[2], 表) is not None]
        if not 進:
            raise 拒('份的算式引用對不上')
        for h in 進:
            v = _值引(h[2], 表)
            haves.append((h[0], h[1], v, h[3]))
            表[h[0], h[1]] = v
            引們.remove(h)
    份名 = {x for _, x, _, _ in haves}
    每們 = [h for h in haves if h[0] in 份名]
    份們 = [h for h in haves if h[0] not in 份名]
    if len(份們) < 2 or len({x for _, x, _, _ in 份們}) != len(份們):
        raise 拒('份不是兩份以上、各一行')
    if len({o for o, _, _, _ in 份們} - {'-'}) > 1:
        raise 拒('份的主人不只一個')
    if any((h[3] not in ('-', 'start', 'now') for h in 份們)) and (not (網取整開 and len({h[3] for h in 份們}) == 1)):
        raise 拒('份有時點標籤')
    值 = {x: n for _, x, n, _ in 份們}
    式 = {x: QC.分數字(n) for _, x, n, _ in 份們}
    for X, d in 事們:
        if X not in 值:
            raise 拒(f'事件改的不是某一份（{X}）')
        值[X] += d
        式[X] = f"({式[X]} {('+' if d > 0 else '−')} {QC.分數字(abs(d))})"
    單位 = None
    if 每們:
        每 = {o: (u, k) for o, u, k, _ in 每們}
        if len(每) != len(每們) or set(每) != set(值) or len({u for u, _ in 每.values()}) != 1:
            raise 拒('每個的量沒有剛好對到每一份、同一個單位')
        單位 = next(iter(每.values()))[0]
        for X, (_, k) in 每.items():
            值[X] *= k
            式[X] = f'{式[X]} × {QC.分數字(k)}'
        if W is None or not _點名(W, 單位):
            raise 拒(f'問句的 W 沒說每個的單位（{單位}）')
    if W is not None and any((_點名(W, X) for X in 值)):
        raise 拒('W 是某一份，不是整體')
    if any((v <= 0 for v in 值.values())):
        raise 拒('有一份不是正數')
    子值, 子式, 子父 = ({}, {}, {})
    for G, Y, p in 子們:
        if G not in 值 or p is None or Y in 值:
            raise 拒(f'subset 的群不是某一份（{G}）')
        子值[Y], 子式[Y], 子父[Y] = (值[G] * p, f'{_乘括(式[G])} × {QC.分數字(p)}', G)
    for a, b in 餘們:
        G, Z_ = (a, b) if a in 值 else (b, a)
        ps = [p for g, _, p in 子們 if g == G]
        if G not in 值 or not ps or sum(ps) >= 1 or (Z_ in 值) or (Z_ in 子值):
            raise 拒(f'rest 的群不是分過的某一份（{a}, {b}）')
        子值[Z_], 子父[Z_] = (值[G] * (1 - sum(ps)), G)
        子式[Z_] = f"{_乘括(式[G])} × (1 − {' − '.join((QC.分數字(p) for p in ps))})"
    點 = [X for X in 值 if _點名(尾, X)]
    子點 = [Y for Y in 子值 if _點名(尾, Y) and 子父[Y] in 點 + [X for X in 值 if len(點) == 0]]
    if 子點:
        if len(子點) != 1 or 否 or len(點) > 1:
            raise 拒(f'問句點名的子份不是剛好一個（{子點[:3]}）')
    elif len(點) != 1:
        raise 拒(f'問句點名的份不是剛好一個（{點[:3]}）')
    x = 子點[0] if 子點 else 點[0]
    if 機:
        說了 = set(_字(x)) | (set(_字(子父[x])) if 子點 else set())
        多字 = [w for w in re.findall("[a-z']+", 尾) if _單(w) not in 說了 and w not in ('a', 'an', 'the', 'one')]
        if 多字:
            raise 拒(f'機會問：問句有說不出是哪一份的字（{多字[:3]}）')
    總 = sum(值.values(), F(0))
    總式 = '(' + ' + '.join((式[X] for X in 值)) + ')'
    分值, 分式 = (子值[x], 子式[x]) if 子點 else (值[x], 式[x])
    分子 = 總 - 分值 if 否 else 分值
    分子式 = f'({總式} − {_乘括(分式)})' if 否 else _乘括(分式)
    v = 分子 / 總 * 100
    d = v.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    if not 0 < v < 100 or (d != 1 and (not 取整)):
        raise 拒('百分比不是 0～100 的有限小數')
    return {'status': 'ok', 'value': QC.分數字(v), '_說': v, '積木': '其餘', '式': f'{分子式} ÷ {總式} × 100', '依據': f"部分網＋網合比：整體＝{len(值)} 份相加{('（每個 ' + 單位 + '）' if 單位 else '')}；問 {('not ' if 否 else '')}{x}"}
_配方禁 = re.compile('\\b(more|less|fewer|than|percent|percentage|cost|costs|money|dollars?|left|leftover|remain|remaining|each|per|average|ratio)\\b|\\$')
_剩名 = {'leftover', 'left', 'left over', 'remaining', 'extra'}
_同單 = {frozenset({'piece', 'slice'})}

def _網配方(lines):
    原 = _源卡(lines)
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1:
        raise 拒('所求不是剛好一個')
    句 = ' ' + ' '.join(QC.問句段(QC.取問句(asks[0][1])).lower().split()) + ' '
    if (m := _配方禁.search(句)):
        raise 拒(f'問句是別的形狀（{m.group(0)}）')
    事 = [(i, t) for i, (t, 尾) in enumerate(原) if t.名 not in ('ask', '參考算法') and (not QC.常識行(尾))]
    料 = {}
    for i, t in 事:
        if t.名 == 'rate' and len(t) == 4 and (not any((isinstance(t[j], 呼) for j in (0, 1, 3)))) and (' of ' in str(t[1])):
            S, D = (_單(t[0]), _單(t[3]))
            k = _值(t[2])
            if D in (S, 'each', '-', 'one ' + S) and k is not None and (k > 0):
                U, A = str(t[1]).split(' of ', 1)
                料.setdefault(S, []).append((i, _單(A), _單(U), k))
    組 = [(S, xs) for S, xs in 料.items() if len(xs) >= 2]
    if len(組) != 1:
        raise 拒('配方不是剛好一組（同一份 S 的兩種以上料）')
    S, xs = 組[0]
    if len({U for _, _, U, _ in xs}) != 1 or len({A for _, A, _, _ in xs}) != len(xs):
        raise 拒('配方的料不是同一個單位、各一行')
    U = xs[0][2]
    料名 = {A: k for _, A, _, k in xs}
    用 = {i for i, _, _, _ in xs}

    def 同(u):
        u = _單(u)
        return u == U or frozenset({u, U}) in _同單
    總, 總式 = (None, None)
    每 = [(i, _心(t[0]), _數值(t[2])) for i, t in 事 if t.名 == 'have' and len(t) >= 3 and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼)) and Z.是數(t[2]) and 同(t[1]) and (_單(t[0]) not in _剩名)]
    數 = [(i, _單(t[1]), _數值(t[2])) for i, t in 事 if t.名 not in ('have', 'rate') and len(t) == 3 and (not any((isinstance(x, 呼) for x in t))) and Z.是數(t[2])]
    配 = [(a, b) for a in 每 for b in 數 if a[1] == _心(b[1])]
    if len(每) != 1:
        raise 拒('整體不是剛好一行（U 為單位的總量，或 每個 C 的量）')
    if 配:
        if len(配) != 1:
            raise 拒('個數 × 每個的量 配不出唯一一對')
        (ia, _, m), (ib, _, n) = 配[0]
        總, 總式 = (n * m, f'{QC.分數字(n)} × {QC.分數字(m)}')
        用 |= {ia, ib}
    else:
        總, 總式 = (每[0][2], QC.分數字(每[0][2]))
        用.add(每[0][0])
    for i, t in 事:
        if i not in 用 and t.名 == 'have' and (len(t) >= 3) and (not isinstance(t[0], 呼)) and (_單(t[0]) in _剩名) and (' of ' in str(t[1])) and Z.是數(t[2]):
            u, A = str(t[1]).split(' of ', 1)
            if not 同(u) or _單(A) not in 料名:
                raise 拒(f'剩下的不是配方裡的料（{Z._印(t)[:40]}）')
            總 -= _數值(t[2])
            總式 += f' − {QC.分數字(_數值(t[2]))}'
            用.add(i)
    for i, t in 事:
        if i not in 用 and _字面(t):
            raise 拒(f'有沒用到的數（{Z._印(t)[:40]}）')
    Σ = sum(料名.values(), F(0))
    份 = 總 / Σ
    if 份 <= 0 or 份.denominator != 1:
        raise 拒(f'份數不是正整數（{份}）')
    Σ式 = '(' + ' + '.join((QC.分數字(k) for k in 料名.values())) + ')'
    底式 = f'({總式})' if ' ' in 總式 else 總式
    點 = [A for A in 料名 if _點名(句, A)]
    if len(點) == 1 and (not _點名(句, S)):
        k = 料名[點[0]]
        return {'status': 'ok', 'value': QC.分數字(份 * k), '_說': 份 * k, '積木': '其餘', '式': f'{底式} ÷ {Σ式} × {QC.分數字(k)}', '依據': f'部分網＋網配方：每份 {S} 用 {len(料名)} 種料（{U}）→ 份數 {份}；問 {點[0]}'}
    if not 點 and _點名(句, S):
        return {'status': 'ok', 'value': QC.分數字(份), '_說': 份, '積木': '其餘', '式': f'{底式} ÷ {Σ式}', '依據': f'部分網＋網配方：每份 {S} 用 {len(料名)} 種料（{U}）→ 問份數'}
    raise 拒(f'問句點名的不是剛好一種料或份（{點[:3]}）')
