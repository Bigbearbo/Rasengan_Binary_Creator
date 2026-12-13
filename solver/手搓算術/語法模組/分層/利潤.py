# -*- coding: utf-8 -*-
import re
import sys
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句共用 as QC
from 分層 import 底層 as _底, 買賣層 as BS
from 說式 import 數 as _說數

def _字面(x):
    if isinstance(x, _說數.說數):
        return _底.字面(F(x), _底.字面式(x), x.說)
    return x

def _利潤交(r, lines):
    說 = r.pop('_說', None)
    t = getattr(說, '說', None)
    v = _說數.說數(F(說), t) if t is not None else None
    return _說數.交(r, lines, v, 格式=lambda z: str(z.numerator) if z.denominator == 1 else str(float(z)))
呼 = Z.呼
開 = '--不要A3利潤' not in sys.argv
點名開 = '--不要A3三十利潤點名' not in sys.argv
擴 = '--不要A3利潤量鏈擴' not in sys.argv
件 = '--不要A3利潤每件收' not in sys.argv
時間 = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year'}
_扣名 = {'drink', 'eat', 'use', 'keep', 'lose', 'give', 'break', 'throw', 'spill'}
_扣態 = re.compile('\\b(unsold|rotten|spoiled|spoilt|broken|damaged|defective|bad|leftover|cracked|stale)\\b')
_產名 = {'make', 'produce', 'build', 'bake', 'grow', 'pick', 'harvest', 'brew', 'knit', 'sew', 'paint', 'craft'}
_問禁 = re.compile('\\b(per|each|percent|percentage|more|less|than|loss|lose|lost|difference|average|ratio|times|twice|half|left|remain|remaining|change|save|saved)\\b|%')
_賣字 = re.compile('\\b(sell|sells|sold|selling|charge|charges|charging|charged|priced)\\b')
_買字 = re.compile('\\b(cost|costs|pay|pays|paid|paying|spend|spends|spent|buy|buys|bought|rent|expense|expenses|fuel|gas|bill|bills|fee|fees)\\b')
_收字 = re.compile('\\b(earn|earns|earned|make|makes|made|get|gets|got|receive|receives|received|win|wins|won|back|tip|tips)\\b')
_支名 = {'cost', 'pay', 'buy', 'spend'}
_收名 = {'make', 'earn', 'get_back', 'get', 'receive', 'win', 'collect'}

class 拒(Exception):
    pass

def 答(lines):
    try:
        r = _答(list(lines))
        return _利潤交(r, r.pop('_行'))
    except 拒 as e:
        r = {'status': '拒', 'reason': '利潤：' + str(e)}
    if 合資開:
        try:
            return _利潤交(_合資(list(lines)), [str(l) for l in lines])
        except 拒 as e:
            r['reason'] += '｜合資：' + str(e)
    if 營收合計開:
        try:
            return _營收合計(list(lines))
        except 拒 as e:
            r['reason'] += '｜營收合計：' + str(e)
    from 分層 import 利潤式 as _式
    r2 = _式.答(list(lines))
    if r2.get('status') == 'ok':
        return r2
    r['reason'] += '｜' + r2.get('reason', '')
    from 分層 import 預算帳 as _預
    r3 = _預.答(list(lines))
    if r3.get('status') == 'ok':
        return r3
    r['reason'] += '｜' + r3.get('reason', '')
    from 分層 import 分批利潤 as _批
    r4 = _批.答(list(lines))
    if r4.get('status') == 'ok':
        return r4
    r['reason'] += '｜' + r4.get('reason', '')
    from 分層 import 分級獎金 as _獎
    r5 = _獎.答(list(lines))
    if r5.get('status') == 'ok':
        return r5
    r['reason'] += '｜' + r5.get('reason', '')
    return r
營收合計開 = '--不要A3營收合計' not in sys.argv
_合計問 = re.compile('\\bhow much (?:money )?(?:did|do|does|will|would|can) (?:they|both|the two|[a-z]+ and [a-z]+)\\b(?: [a-z]+)*? (?:make|earn|get)\\b')
_合計字 = re.compile('\\b(together|in total|total|combined|altogether|in all)\\b')

def _營收合計(lines):
    from 分層 import 反解一次 as RJ, 方程反推 as EQ
    原 = QC.卡行解析([str(l) for l in lines])
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1:
        raise 拒('所求不是剛好一個')
    問 = ' '.join(QC.問句段(QC.取問句(asks[0][1])).split())
    if not _合計問.search(問) or not _合計字.search(問) or (m := _問禁.search(問)) or re.search('\\bprofits?\\b', 問):
        raise 拒('問的不是幾個賣家一共賺多少')
    行們 = []
    原文 = [str(l).strip() for l in lines if QC.卡行解析([str(l)])]
    行文 = {}
    for 序, (t, 尾) in enumerate(原):
        if t.名 in ('ask', '參考算法') or QC.常識行(尾):
            continue
        if t.名 in ('price', 'sell') and len(t) == 3 and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼)):
            行們.append(t)
            if 序 < len(原文):
                行文[id(t)] = 原文[序]
        elif any((Z.是數(a) or isinstance(a, 呼) for a in t)):
            raise 拒(f'有別的有數行（{Z._印(t)[:40]}）')

    def 讀(t, a):
        if _說數.說式.開 and id(t) in 行文:
            return _說數.數值(_說數.句字(str(a).strip(), 行文[id(t)]))
        return Z.數值(a)
    心 = {_單(str(t[1]).split(' of ')[0].split()[-1]) for t in 行們}
    if len(心) != 1:
        raise 拒(f'賣的東西不是同一種（{sorted(心)[:3]}）')
    改名 = lambda s: re.sub('\\b(price|sell)\\(([^,()]+), ([^,()]+),', lambda m: f'have({m.group(2)}, {m.group(1)} {next(iter(心))},', s)
    新 = [改名(Z._印(t)) + '.' for t in 行們]
    值 = {}
    for t in 行們:
        if Z.是數(t[2]):
            k = (t.名, _單(t[0]))
            if k in 值 and 值[k] != Z.數值(t[2]):
                raise 拒('同一格兩個值')
            值[k] = 讀(t, t[2])
    式們 = [t for t in 行們 if isinstance(t[2], 呼)]
    try:
        新2, _ = RJ.改寫(新)
    except RJ.拒:
        新2 = None
    if 新2 is not None:
        try:
            解 = EQ.展開(新2)['解']
        except EQ.拒 as e:
            raise 拒(f'單價／賣量解不出（{e}）')
        for kk, v in 解.items():
            if kk[0] == 'have' and len(kk) >= 4:
                k = (str(kk[3]).split()[0], _單(kk[2]))
                if k in 值 and 值[k] != v:
                    raise 拒('同一格兩個值')
                值[k] = v
    else:

        def 算(a):
            if not isinstance(a, 呼):
                return Z.數值(a) if Z.是數(a) else None
            if a.名 in ('price', 'sell') and len(a) == 3 and (str(a[2]).strip() == '?'):
                return 值.get((a.名, _單(a[0])))
            xs = [算(x) for x in a]
            if not xs or any((x is None for x in xs)):
                return None
            if a.名 in ('add', 'mul'):
                v = xs[0]
                for x in xs[1:]:
                    v = v + x if a.名 == 'add' else v * x
                return v
            if a.名 in ('sub', 'div') and len(xs) == 2:
                return xs[0] - xs[1] if a.名 == 'sub' else xs[0] / xs[1] if xs[1] else None
            return None
        while 式們:
            進 = [(t, v) for t in 式們 if (v := 算(t[2])) is not None]
            if not 進:
                raise 拒('單價／賣量的算式引用不到')
            for t, v in 進:
                k = (t.名, _單(t[0]))
                if k in 值 and 值[k] != v:
                    raise 拒('同一格兩個值')
                值[k] = v
                式們.remove(t)
    家們 = sorted({_單(t[0]) for t in 行們})
    if len(家們) < 2 or set(值) != {(n, s) for n in ('price', 'sell') for s in 家們}:
        raise 拒(f'不是每個賣家都有單價和賣量（{家們}）')
    if any((v <= 0 for v in 值.values())):
        raise 拒('有一格不是正數')
    w, 主 = (_底.世界(), '主')
    for s in 家們:
        BS.單價(w, f'{s}的貨', _字面(值['price', s]), '賣')
        BS.賣出(w, 主, f'{s}的貨', _字面(值['sell', s]))
    try:
        r = w.解(BS.營收(w, 主))
    except ValueError as e:
        raise 拒(f'買賣層：{e}')
    if r is None or r <= 0:
        raise 拒('營收不是正數')
    out = {'status': 'ok', 'value': QC.分數字(F(r)), '積木': '利潤', '式': ' + '.join((f"{QC.分數字(值['price', s])} × {QC.分數字(值['sell', s])}" for s in 家們)), '依據': f'營收合計（暫解）：{len(家們)} 個賣家各自 單價 × 賣量 相加（買賣層 營收）；問句：{問[:60]}'}
    t說 = getattr(r, '說', None)
    if t說 is None:
        return _說數.交(out, None, None) if _說數.說式.開 else out
    return _說數.交(out, None, _說數.說數(F(r), t說), 格式=QC.分數字)
合資開 = '--不要A3利潤合資' not in sys.argv
_錢單 = {'money', 'dollar', 'usd', 'cash'}
_群數 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'both': 2}
_群泛 = {'they', 'all', 'everyone', 'them', 'group', 'friend', 'together'}

def _合資(lines):
    from 分層 import 反解一次 as RJ, 方程反推 as EQ
    原 = QC.卡行解析([str(l) for l in lines])
    if len(原) != len([l for l in lines if str(l).strip()]):
        raise 拒('有讀不進來的行')
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1:
        raise 拒('所求不是剛好一個')
    問 = QC.問句段(QC.取問句(asks[0][1]))
    if not re.search('\\bprofits?\\b', 問) or (m := _問禁.search(問)):
        raise 拒('問的不是 profit（或別的形狀）')
    錢行, 買, 賣, 賣行 = ([], [], [], [])
    for (t, 尾), raw in zip(原, [str(l) for l in lines if str(l).strip()]):
        if t.名 in ('ask', '參考算法') or QC.常識行(尾):
            continue
        if t.名 == 'have' and len(t) >= 3 and (_單(t[1]) in _錢單) and (not isinstance(t[0], 呼)):
            錢行.append((t, raw))
        elif t.名 == 'buy' and len(t) == 3 and (not any((Z.是數(a) or isinstance(a, 呼) for a in t))) and ('total' in str(t[2]).lower()):
            買.append(t)
        elif t.名 == 'sell' and len(t) == 4 and Z.是數(t[2]) and (not isinstance(t[3], 呼)) and re.search('\\b(buying price|cost|purchase price|price)\\b', str(t[3]).lower()):
            賣.append(t)
            賣行.append(raw)
        elif any((Z.是數(a) or isinstance(a, 呼) for a in t)):
            raise 拒(f'有別的有數行（{Z._印(t)[:40]}）')
    if len(買) != 1 or len(賣) != 1 or (not 錢行):
        raise 拒('不是「用全部的錢買、照買價幾倍賣」')
    群 = _單(買[0][0])
    if _單(賣[0][0]) != 群:
        raise 拒('買和賣的不是同一群')
    人們, 引 = ([], {})

    def 收人(t, 頂):
        if t.名 == 'have' and len(t) >= 2 and (not isinstance(t[0], 呼)) and (_單(t[1]) in _錢單):
            p = EQ._格(t[0])
            if p not in 人們:
                人們.append(p)
            if not 頂:
                引.setdefault(p, t)
        for a in t:
            if isinstance(a, 呼):
                收人(a, False)
    for t, _ in 錢行:
        收人(t, True)
    if not (_群數.get(群.split()[-1]) == len(人們) or 群 in _群泛):
        raise 拒(f'群（{群}）說不出是這 {len(人們)} 個人')
    值 = {}
    for t, raw in 錢行:
        if Z.是數(t[2]):
            值[EQ._格(t[0])] = _說數.數值(_說數.句字(str(t[2]).strip(), raw))
    if any((isinstance(t[2], 呼) for t, _ in 錢行)):
        try:
            新, _ = RJ.改寫([raw for _, raw in 錢行])
            解 = EQ.展開(新)['解']
        except (RJ.拒, EQ.拒) as e:
            raise 拒(f'每個人的錢解不出（{e}）')
        for t, _ in 錢行:
            kk = EQ._鍵(t, 2)
            if kk in 解:
                v = 解[kk]
                if EQ._格(t[0]) in 值 and 值[EQ._格(t[0])] != v:
                    raise 拒('同一個人兩個值')
                值[EQ._格(t[0])] = v
        for p, t in 引.items():
            kk = EQ._鍵(t, 2)
            if p not in 值 and kk in 解:
                值[p] = 解[kk]
    if set(值) != set(人們) or any((v <= 0 for v in 值.values())):
        raise 拒('不是每個人的錢都有正值')
    成本 = sum(值.values(), F(0))
    倍 = _說數.數值(_說數.句字(str(賣[0][2]).strip(), 賣行[0]))
    if 倍 <= 1:
        raise 拒('賣價沒有比買價高')
    w, 主 = (_底.世界(), '主')
    貨 = _單(買[0][1])
    BS.購買(w, 主, 貨, 1, _字面(成本))
    BS.單價(w, 貨, _字面(成本 * 倍), '賣')
    BS.賣出(w, 主, 貨, 1)
    try:
        r = w.解(BS.利潤(w, 主))
    except ValueError as e:
        raise 拒(f'買賣層：{e}')
    if r is None or r <= 0:
        raise 拒('利潤不是正數')
    s = str(r.numerator) if r.denominator == 1 else str(float(r))
    return {'status': 'ok', 'value': s, '積木': '利潤', '式': f"({' + '.join((f'{值[p]}' for p in 人們))}) × ({倍} − 1)", '_說': r, '依據': f"合資轉賣：成本＝每人的錢相加（{', '.join(人們)}），利潤＝成本 × 倍 − 成本（買賣層）；問句：{問.strip()[:60]}"}

def _單(w):
    return Z.單數(str(w).strip().lower())

def _拆名(X):
    from 分層 import 詞形 as W
    s = str(X).strip().lower()
    if ' of ' in s:
        U, Y = s.split(' of ', 1)
        return (W.詞組單數(U.strip()), W.詞組單數(Y.strip()))
    return (None, W.詞組單數(s))

def _同物(名, X):
    if QC.同族(名, X):
        return True
    if 擴:
        U, Y = _拆名(X)
        n = _拆名(名)[1]
        return QC.同族(n, Y) or (U is None and QC.同族(n, X))
    return False

def _收角(字串):
    角 = _角色(字串)
    if 角 is None and 件 and _收字.search(字串) and (not _買字.search(字串)):
        return '收'
    return 角

def _句(尾):
    s = QC.取問句(尾) or ''
    return ' ' + re.sub('(?<=\\d),(?=\\d{3})', '', s.lower()) + ' '

def _錢位置(句, v):
    for m in re.finditer('\\$\\s*(\\d+(?:\\.\\d+)?)|(\\d+(?:\\.\\d+)?)\\s*dollars?\\b', 句):
        if F(m.group(1) or m.group(2)) == v:
            return m.start()
    return None

def _前段(句, pos):
    s = 句[:pos]
    cut = max(s.rfind(','), s.rfind(' and '), s.rfind('.'))
    return s[cut + 1:] if cut >= 0 else s

def _角色(字串):
    賣, 買 = (bool(_賣字.search(字串)), bool(_買字.search(字串)))
    return '賣' if 賣 and (not 買) else '買' if 買 and (not 賣) else None

def _名字(t, vi):
    return [_單(a) for a in t[:vi] if not isinstance(a, 呼)]

def _值位(t):
    for i, a in enumerate(t):
        if i == 0:
            continue
        if Z.是數(a) or (isinstance(a, 呼) and a.名 in ('mul', 'add', 'sub', 'div')):
            return i
    return None

def _算(a, 價表):
    if Z.是數(a):
        return _說數.數值(a)
    if not isinstance(a, 呼):
        raise 拒(f'值讀不懂（{a}）')
    if a.名 == 'price':
        名 = [_單(x) for x in a if str(x).strip() not in ('?', '？') and (not Z.是數(x))]
        中 = [v for k, v in 價表.items() if [n for n in k if n not in ('dollar', 'each', 'usd')] == [n for n in 名 if n not in ('dollar', 'each', 'usd')]]
        if len(中) != 1:
            raise 拒(f'算式引用的單價對不到（{Z._印(a)[:40]}）')
        return 中[0]
    xs = [_算(x, 價表) for x in a]
    if a.名 == 'mul':
        r = F(1)
        for x in xs:
            r *= x
        return r
    if a.名 == 'add':
        return sum(xs, F(0))
    if a.名 == 'sub' and len(xs) == 2:
        return xs[0] - xs[1]
    if a.名 == 'div' and len(xs) == 2 and xs[1]:
        return xs[0] / xs[1]
    raise 拒(f'算式讀不懂（{Z._印(a)[:40]}）')

def _答(lines):
    if not 開:
        raise 拒('開關關著')
    lines = [re.sub('^\\s*([a-z]+) ([a-z]+)\\(', '\\1_\\2(', str(l)) for l in lines]
    原 = _說數.源卡(lines)
    if len(原) != len([l for l in lines if l.strip()]):
        raise 拒('有讀不進來的行')
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1:
        raise 拒('所求不是剛好一個')
    問 = QC.問句段(QC.取問句(asks[0][1]))
    if not re.search('\\bprofits?\\b', 問):
        raise 拒('問的不是 profit')
    if (m := _問禁.search(問)):
        raise 拒(f'問句是別的形狀（{m.group(0)}）')
    事 = [(t, 尾) for t, 尾 in 原 if t.名 not in ('ask', '參考算法') and (not QC.常識行(尾))]
    期間, 率們, 擁有們, 價們, 錢們, 扣們 = ([], [], [], [], [], [])
    for t, 尾 in 事:
        if not any((Z.是數(a) or isinstance(a, 呼) for a in t)):
            continue
        句 = _句(尾)
        if t.名 == 'price':
            vi = _值位(t)
            if vi is None or vi > 2 or any((isinstance(a, 呼) for i, a in enumerate(t) if i != vi)):
                raise 拒(f'單價讀不懂（{Z._印(t)[:40]}）')
            價們.append((t, vi, 句))
            continue
        if any((isinstance(a, 呼) for a in t)):
            raise 拒(f'有中間量行（{Z._印(t)[:40]}）')
        數們 = [(i, _說數.數值(a)) for i, a in enumerate(t) if Z.是數(a)]
        if len(數們) != 1:
            raise 拒(f'一行有兩個數（{Z._印(t)[:40]}）')
        i, v = 數們[0]
        錢在 = _錢位置(句, v)
        if 擴 and 錢在 is None and (i == 2) and (t.名 == 'subset' and _扣態.search(str(t[1]).lower()) or t.名 in _扣名 or (t.名 == 'have' and len(t) >= 4 and _扣態.search(str(t[3]).lower()))):
            扣們.append((str(t[0] if t.名 == 'subset' else t[1]), v, str(t[3]) if t.名 == 'subset' and len(t) >= 4 else None, t))
            continue
        if 擴 and t.名 == 'have' and (i == 2) and (錢在 is None) and (len(t) >= 4) and (str(t[3]).strip().lower() == 'each') and (_單(t[0]) not in 時間):
            U, Y = _拆名(t[1])
            率們.append((f'{U} of {Y}' if U else Y, v, _單(t[0]), t))
            continue
        if t.名 == 'rate' and len(t) >= 4 and (i == 2):
            D = _單(t[3])
            if 錢在 is None:
                率們.append((_單(t[1]), v, D, t))
            else:
                角 = _收角(' '.join((str(a) for a in t[:2])).lower()) or _收角(_前段(句, 錢在))
                if 角 is None:
                    raise 拒(f'看不出是收還是支（{Z._印(t)[:40]}）')
                錢們.append(('每', 角, v, D, t))
        elif 擴 and t.名 in _產名 and (i == 2) and (錢在 is None):
            擁有們.append((_單(t[1]), v, t))
        elif t.名 == 'have' and i == 2 and (錢在 is None):
            X = _單(t[1])
            (期間 if X in 時間 else 擁有們).append((X, v, t))
        elif 錢在 is not None and (t.名 in _支名 or t.名 in _收名):
            錢們.append(('次', '買' if t.名 in _支名 else '收', v, None, t))
        else:
            raise 拒(f'分不進收／支／數量（{Z._印(t)[:40]}）')
    量 = {}
    if len(期間) > 1:
        raise 拒('期間不是剛好一個')
    if 期間:
        量[期間[0][0]] = 期間[0][1]
    else:
        m = re.search('\\b(?:a|an|per|each|every|last|this|next|one)\\s+(' + '|'.join(時間) + ')\\b', 問)
        if m:
            量[m.group(1)] = F(1)
    中間 = set()

    def 找量(D, 換=True):
        if D in 量:
            return D
        if 擴:
            U = _拆名(D)[0]
            if U is not None and U in 量:
                return U
        if 件 and 換 and (D in 時間) and (not any((U == D and D2 in 時間 for U, _, D2, _ in 率們))):
            from 分層 import 常識工具 as C
            for T in [T for T in 量 if T in 時間]:
                r = C.查(T, D)
                if r is not None:
                    c = _說數.換算常數(T, D, r[0])
                    倒 = _說數.換算常數(D, T, 1 / F(r[0])) if r[0] and (not isinstance(c, _說數.說數)) else None
                    量[D] = 量[T] / 倒 if isinstance(倒, _說數.說數) else 量[T] * c
                    return D
        return None
    if 擴:
        for 項 in list(擁有們):
            X, v, _ = 項
            if any((D == X or _拆名(D)[0] == X for _, _, D, _ in 率們)) and X not in 量:
                量[X] = v
                擁有們.remove(項)
    用 = set()
    while True:
        新 = None
        for k, (U, r, D, _) in enumerate(率們):
            if k in 用:
                continue
            d = 找量(D)
            if d is not None and U not in 量:
                新 = (k, U, 量[d] * r, d)
                break
            if 件 and d is None and (U in 時間) and (D not in 時間) and (找量(U) is not None) and r:
                新 = (k, D, 量[找量(U)] / r, None)
                break
        if 新 is None:
            break
        k, 鍵, 值, d = 新
        量[鍵] = 值
        if d is not None:
            中間.add(d)
        用.add(k)
    if len(用) != len(率們):
        raise 拒('量鏈有 rate 走不到（期間對不上）')
    鏈產品 = [U for U in 量 if U not in 時間 and (not (擴 and U in 中間))]
    if 鏈產品 and 擁有們:
        raise 拒('產品數量兩種來源（率鏈和 have）都有')
    產品 = {U: 量[U] for U in 鏈產品} if 鏈產品 else {X: v for X, v, _ in 擁有們}
    丟 = set()
    if 點名開 and (not 鏈產品) and (len(產品) >= 3) and re.search('\\band\\b', 問):
        from 分層.詞形 import 單數 as _詞單
        問字 = {_詞單(w) for w in re.findall('[a-z]+', 問.lower())}
        點 = [X for X in 產品 if all((_詞單(w) in 問字 for w in X.split()))]
        沒提 = all((not any((q[:4] == w[:4] for q in 問字 for w in X.split())) for X in 產品 if X not in 點))
        if 2 <= len(點) < len(產品) and 沒提:
            丟 = set(產品) - set(點)
            產品 = {X: 產品[X] for X in 點}
    for 物, v, 單位, t in 扣們:
        中 = [X for X in 產品 if _同物(物, X)]
        if len(中) != 1:
            raise 拒(f'扣量對不到剛好一個產品（{Z._印(t)[:40]}）')
        if 單位 not in (None, '-') and _拆名(中[0])[0] not in (None, _拆名(單位)[1]):
            raise 拒(f'扣量單位對不上（{Z._印(t)[:40]}）')
        產品[中[0]] -= v
        if 產品[中[0]] <= 0:
            raise 拒('扣完沒有東西可賣')
    if 件 and (not 價們) and (len(產品) == 1):
        懸 = [x for x in 錢們 if x[0] == '每' and 找量(x[3]) is None]
        if len(懸) == 1 and 懸[0][1] in ('收', '賣'):
            (P, Q), = 產品.items()
            量[懸[0][3]] = Q
            產品 = {}
    if not 產品 and (價們 or not {角 for _, 角, *_ in 錢們} >= {'收', '買'}):
        raise 拒('沒有賣出的數量')
    if len(鏈產品) > 1:
        raise 拒('量鏈走到兩個產品')
    價表 = {}
    for t, vi, 句 in 價們:
        if Z.是數(t[vi]):
            價表[tuple(_名字(t, vi))] = _說數.數值(t[vi])
    售, 成 = ({}, {})
    for t, vi, 句 in 價們:
        名 = _名字(t, vi)
        v = _算(t[vi], 價表)
        對 = [X for X in 產品 if any((_同物(n, X) for n in 名))]
        if not 對 and 丟 and any((_同物(n, X) for n in 名 for X in 丟)):
            continue
        if not 對 and len(產品) == 1:
            對 = list(產品)
        if len(對) != 1:
            raise 拒(f'單價對不到剛好一個產品（{Z._印(t)[:40]}）')
        if 擴:
            for n in 名:
                m = re.fullmatch('(\\d+(?:\\.\\d+)?)\\s+(\\w+)', n)
                if m:
                    if _拆名(對[0])[0] != _拆名(m.group(2))[1] or not F(m.group(1)):
                        raise 拒(f'單價的單位對不上產品（{Z._印(t)[:40]}）')
                    v = v / F(m.group(1))
        pos = _錢位置(句, v) if Z.是數(t[vi]) else None
        角 = _角色(_前段(句, pos)) if pos is not None else None
        角 = 角 or _角色(句)
        if 角 is None:
            raise 拒(f'看不出是售價還是成本價（{Z._印(t)[:40]}）')
        表 = 售 if 角 == '賣' else 成
        if 對[0] in 表:
            raise 拒(f"{對[0]} 有兩個{('售價' if 角 == '賣' else '成本價')}")
        表[對[0]] = v
    if set(售) != set(產品):
        raise 拒('不是每個產品都有售價')
    if 擁有們 and 成:
        raise 拒('店裡的東西又有成本價（買進的帳另算）')
    w, 主 = (_底.世界(), '主')
    式們 = []
    for X, Q in 產品.items():
        BS.單價(w, X, _字面(售[X]), '賣')
        BS.賣出(w, 主, X, _字面(Q))
        式們.append(f'+ {Q} × {售[X]}')
        if X in 成:
            BS.購買(w, 主, X, _字面(Q), _字面(成[X]))
            式們.append(f'− {Q} × {成[X]}')
    for 序, (種, 角, v, D, t) in enumerate(錢們):
        if 種 == '每':
            d = 找量(D) if 擴 or 件 else D if D in 量 else None
            if d is None:
                raise 拒(f'每 {D} 的錢，{D} 沒有量（{Z._印(t)[:40]}）')
            金, 說 = (v * 量[d], f'{v} × {量[d]}')
        else:
            金, 說 = (v, f'{v}')
        if 角 == '買':
            BS.花費(w, 主, _單(t[1]), _字面(金))
            式們.append(f'− {說}')
        else:
            BS.賣出(w, 主, f'收入{序}·' + _單(t[1]), 1, _字面(金))
            式們.append(f'+ {說}')
    try:
        r = w.解(BS.利潤(w, 主))
    except ValueError as e:
        raise 拒(f'買賣層：{e}')
    if r is None:
        raise 拒('買賣層解不出')
    if r <= 0:
        raise 拒('利潤不是正數')
    值 = str(r.numerator) if r.denominator == 1 else str(float(r))
    式 = ' '.join(式們).lstrip('+ ').strip()
    return {'status': 'ok', 'value': 值, '積木': '利潤', '式': 式, '_說': r, '_行': lines, '依據': f"利潤＝營收 − 成本（買賣層）；產品 {', '.join((f'{X} {Q}' for X, Q in 產品.items()))}；問句：{問.strip()[:60]}"}
