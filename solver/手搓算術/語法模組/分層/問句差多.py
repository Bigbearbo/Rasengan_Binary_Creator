# -*- coding: utf-8 -*-
import re
import sys
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 中間量展開 as M, 問句合計 as QS, 問句共用 as QC, 差 as DF
缺親屬守 = '--不要A3二九缺親屬' not in sys.argv
呼 = Z.呼
容許形狀 = {('差多',), ('差少',), ('差多', '時長'), ('差少', '時長')}
事件名 = QS.事件名 | {'catch', 'collect', 'pour', 'leave', 'develop', 'make', 'bake', 'try', 'walk', 'miss', 'score_change', 'hire'}
擋行 = {'equation', 'subset', 'partof', 'member', 'include', 'consist', 'split', 'share', 'reduce', 'discount'}
_問詞 = QC.問詞_差多
_than = DF.THAN
_diff = DF.DIFF
時末 = DF.時末

class 拒(Exception):
    pass

def 答(lines):
    try:
        import 說式
        from 說式 import 數 as _N
        範圍 = 說式.開
    except ImportError:
        範圍 = False
    if not 範圍:
        return QC.包答(_答, 拒, '問句差多：', lines)
    _N.推出行開始(lines)
    try:
        return QC.包答(_答, 拒, '問句差多：', lines)
    finally:
        _N.推出行結束()

def _說交(r, lines, l2, 正們, 負們, 絕對=False):
    try:
        import 說式
        if not 說式.開:
            return r
        from 說式 import 數 as _N
    except ImportError:
        return r
    原行 = {}
    for l in list(lines) + list(l2):
        s = str(l).strip()
        try:
            t0 = Z._切(s[:Z.T.J._body_end(s)])
        except Exception:
            continue
        if isinstance(t0, 呼):
            原行.setdefault(Z._印(t0), s)

    def 值(t, i):
        行 = 原行.get(Z._印(t))
        return _N.數值(_N.句字(str(t[i]).strip(), 行)) if 行 else F(str(Z.數值(t[i])))
    v = F(0)
    for t, i in 正們:
        v = v + 值(t, i)
    for t, i in 負們:
        v = v - 值(t, i)
    if 絕對:
        v = abs(v)
    return _N.交(r, [str(l) for l in list(lines) + list(l2)], v)

def _正(s):
    s = str(s or '').lower().replace('’', "'")
    s = re.sub("[^a-z0-9' ]+", ' ', s)
    return ' ' + ' '.join((Z.單數(w) for w in s.split())) + ' '

def _段(q):
    s = QC.問句段(q, _問詞)
    s = re.sub(',? ?if\\b.*$', ' ', s)
    return s

def _位置(名, 文):
    n = 名.strip()
    if not n or n in ('-', '所求'):
        return []
    return [m.start() for m in re.finditer("(?<![a-z'])" + re.escape(n) + "(?:'s?)?(?![a-z])", 文)]
_分 = QC.分數字

def _答(lines):
    原 = QS._行(lines)
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) == 1 and len(asks[0][0]) == 1 and isinstance(asks[0][0][0], 呼):
        形 = QS.問句形狀(QS._句(asks[0][1]))
        if '缺' in 形 or (形 == ('差多',) and (not _than.search(_正(_段(QS._句(asks[0][1]))))) and (not _diff.search(_正(_段(QS._句(asks[0][1])))))):
            return _缺答(lines, 原, asks[0][0][0], asks[0][1], 形)
    return _比答(lines, 原)
缺容許 = {'缺', '花', '已', '前'}
_缺字 = DF.缺字
目標名 = DF.目標名
目標標 = DF.目標標
進度名 = DF.進度名
拿走名 = QC.拿走名_差多
錢族 = QC.錢族_差多

def _數格(t):
    for i in range(1, len(t)):
        if not isinstance(t[i], 呼) and Z.是數(t[i]):
            return i
    return None

def _錢(u):
    u = Z.單數(u)
    return u in 錢族 or (u.split()[-1:] and u.split()[-1] in 錢族)

def _同單位(a, b):
    if _錢(a) and _錢(b):
        return True
    a2, b2 = (re.sub(' of .*$', '', Z.單數(a)), re.sub(' of .*$', '', Z.單數(b)))
    return bool(a2) and bool(b2) and (M._字頭同族(a, b) or M._字頭同族(a2, b2))

def _缺答(lines, 原, Q, Q尾, 形):
    if not set(形) <= 缺容許 and 形 != ('差多',):
        raise 拒(f"問句差多：問句形狀不是單純的「缺」（{'、'.join(形)}）")
    原句 = QS._句(Q尾)
    段 = _段(原句)
    if not _缺字.search(段):
        raise 拒('問句差多：問句沒有 need／must／to reach 這類「缺」的說法')
    if len(Q) < 3 or isinstance(Q[0], 呼) or isinstance(Q[1], 呼) or (not any((str(x).strip() in ('?', '？') for x in Q if not isinstance(x, 呼)))):
        raise 拒('問句差多：所求不是一個 P(主, 物, ?)')
    Q主 = Z.單數(Q[0])
    QU = Z.單數(Q[1])
    錢問 = bool(re.search('\\b(money|dollars?|\\$|cost|pay|spend|buy|afford)\\b', 段))
    for t, _ in 原:
        if t.名 in 擋行:
            raise 拒(f'問句差多：卡上有 {t.名} 行（{Z._印(t)[:40]}）')
        if t.名 in 拿走名:
            raise 拒(f'問句差多：卡上有拿走的事件（{Z._印(t)[:40]}）')
    l2, 記 = M.展開(lines)
    名用到 = {r['名']: r['用到'] for r in 記}
    行們 = [(t, 尾) for t, 尾 in QS._行(l2) if t.名 not in ('ask', '參考算法') and (not QS._常識(尾))]
    for t, 尾 in 行們:
        if len(t) >= 3 and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼)) and isinstance(t[2], 呼):
            raise 拒('問句差多：有行還沒算成數（' + Z._印(t)[:50] + '）')
        if t.名 == 'change' and len(t) > 2 and Z.是數(t[2]) and (F(str(Z.數值(t[2]))) < 0):
            raise 拒(f'問句差多：卡上有減少的變化（{Z._印(t)[:40]}）')
    目, 進 = ([], [])
    for t, 尾 in 行們:
        i = _數格(t)
        if i is None:
            continue
        v = F(str(Z.數值(t[i])))
        if t.名 == 'price':
            u = 'usd'
            角 = '價'
        else:
            u = Z.單數(t[i - 1]) if i >= 2 and (not isinstance(t[i - 1], 呼)) else ''
            標 = str(t[i + 1]).strip().lower() if len(t) > i + 1 and (not isinstance(t[i + 1], 呼)) else ''
            if t.名 in 目標名 or 標 in 目標標:
                角 = '目'
            elif t.名 in 進度名:
                角 = '進'
            else:
                raise 拒(f'問句差多：卡上有分不出是目標還是已有的數（{Z._印(t)[:40]}）')
        (目 if 角 in ('目', '價') else 進).append((t, 尾, v, u, 角))
    if not 目 or not 進:
        raise 拒(f'問句差多：目標 {len(目)} 行、已有 {len(進)} 行（兩邊都要有）')
    if len({角 for *_, 角 in 目}) != 1:
        raise 拒('問句差多：目標同時有價錢和 goal／need，分不出是哪一個')
    if 目[0][4] == '價' and (not 錢問):
        raise 拒('問句差多：目標是價錢，問句卻不是問錢')
    if 目[0][4] == '目' and len(目) != 1:
        raise 拒(f'問句差多：目標不是剛好一行（{len(目)}）')
    單 = [u for *_, u, _ in 目 + 進]
    if not all((_同單位(單[0], u) for u in 單)):
        raise 拒(f"問句差多：目標和已有的單位不一樣（{'、'.join(sorted(set(單)))}）")
    if QU not in ('-', '所求', '') and (not _同單位(QU, 單[0])):
        raise 拒(f'問句差多：所求的物 {QU} 跟目標的單位 {單[0]} 不同')
    if Q主 not in ('-', '所求', '', 'they', 'them', 'both'):
        外 = [t for t, _, _, _, _ in 進 if Z.單數(t[0]) != Q主]
        if 外:
            raise 拒(f'問句差多：已有的數有別人的（{Z._印(外[0])[:40]}）')
    if 缺親屬守 and len(進) >= 2:
        進主 = {str(t[0]).strip().lower() for t, *_ in 進}
        ql = 原句.lower()
        for t, 尾, *_ in 進:
            o = str(t[0]).strip().lower()
            p = QS.親屬主(o, QS._句(尾), 進主)
            if p and (not re.search('(?<![a-z])' + re.escape(o) + '(?![a-z])', ql)):
                raise 拒(f'問句差多：{o} 是 {p} 的親屬，問句沒說算不算在已有裡')
    鍵們 = [M._鍵(t) for t, *_ in 進]
    if len(set(鍵們)) != len(鍵們):
        raise 拒('問句差多：已有的數有兩行同主人、同物、同標（分不出是不是同一份）')
    總目 = sum((v for _, _, v, _, _ in 目), F(0))
    總進 = sum((v for _, _, v, _, _ in 進), F(0))
    v = 總目 - 總進
    if v <= 0:
        raise 拒(f'問句差多：目標 {_分(總目)} 不比已有 {_分(總進)} 多')
    式目 = Z._印(目[0][0]) if len(目) == 1 else 'add(' + ', '.join((Z._印(t) for t, *_ in 目)) + ')'
    式進 = Z._印(進[0][0]) if len(進) == 1 else 'add(' + ', '.join((Z._印(t) for t, *_ in 進)) + ')'
    r = {'status': 'ok', 'value': _分(v), '式': f'sub({式目}, {式進})', '問句說法': '缺', 'A': 式目, 'B': 式進}
    return _說交(r, lines, l2, [(t, _數格(t)) for t, *_ in 目], [(t, _數格(t)) for t, *_ in 進])

def _比答(lines, 原):
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], 呼)):
        raise 拒('問句差多：所求不是一個 P(主, 物, ?)')
    Q, Q尾 = (asks[0][0][0], asks[0][1])
    if Q.名 == 'differ' and len(Q) == 4 and (str(Q[3]).strip() in ('?', '？')) and (not any((isinstance(x, 呼) for x in Q))) and ('--不要K四差所求' not in sys.argv):
        Q = 呼('have', ['-', Q[2], '?', '-'])
    if len(Q) < 3 or isinstance(Q[0], 呼) or isinstance(Q[1], 呼) or (str(Q[2]).strip() not in ('?', '？')):
        raise 拒('問句差多：所求不是一個 P(主, 物, ?)')
    原句 = QS._句(Q尾)
    形 = QS.問句形狀(原句)
    if 形 not in 容許形狀:
        raise 拒(f"問句差多：問句形狀不是單純的比較差（{'、'.join(形)}）")
    少 = '差少' in 形
    段 = _段(原句)
    文 = _正(段)
    mt, md = (_than.search(文), _diff.search(文))
    if not mt and (not md):
        raise 拒('問句差多：問句沒有 than／difference between，讀不出兩邊')
    Q主 = str(Q[0]).strip().lower()
    U = Z.單數(Q[1])
    Q時 = str(Q[3]).strip().lower() if len(Q) > 3 and (not isinstance(Q[3], 呼)) else ''
    for t, _ in 原:
        if t.名 in 擋行:
            raise 拒(f'問句差多：卡上有 {t.名} 行（{Z._印(t)[:40]}）')
        if t.名 in 事件名:
            raise 拒(f'問句差多：卡上有事件（{Z._印(t)[:40]}），交給帳本')
    l2, 記 = M.展開(lines)
    名用到 = {r['名']: r['用到'] for r in 記}
    事 = [(t, 尾) for t, 尾 in QS._行(l2) if t.名 not in ('ask', '參考算法') and len(t) >= 3 and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼))]
    for t, 尾 in 事:
        if t.名 == 'change' or t.名 in 事件名:
            raise 拒(f'問句差多：卡上有事件（{Z._印(t)[:40]}），交給帳本')
    未算 = [t for t, 尾 in 事 if isinstance(t[2], 呼) and (not QS._常識(尾))]
    if 未算:
        raise 拒('問句差多：有行還沒算成數（' + Z._印(未算[0])[:50] + '）')
    有數 = [(t, 尾) for t, 尾 in 事 if Z.是數(t[2]) and (not QS._常識(尾))]
    候 = [(t, 尾) for t, 尾 in 有數 if t.名 == Q.名]
    if len(候) < 2:
        raise 拒(f'問句差多：卡上 {Q.名} 的數不到兩行')

    def 找邊(格):
        名們 = {}
        for t, 尾 in 候:
            n = _正(t[格]).strip()
            名們.setdefault(n, []).append((t, 尾))
        出 = []
        for n, 行 in 名們.items():
            for p in _位置(n, 文):
                出.append((p, n, 行))
        出.sort(key=lambda x: (x[0], -len(x[1])))
        留 = []
        for p, n, 行 in 出:
            if any((p >= q and p + len(n) <= q + len(m) and ((p, n) != (q, m)) for q, m, _ in 留)):
                continue
            留.append((p, n, 行))
        return 留
    for 格 in (0, 1):
        點 = 找邊(格)
        if md and (not mt):
            if len({n for _, n, _ in 點}) != 2:
                continue
            點.sort(key=lambda x: x[0])
            A, B = (點[0], next((x for x in 點 if x[1] != 點[0][1])))
        else:
            後 = [x for x in 點 if x[0] > mt.start()]
            if not 後:
                continue
            B = min(後, key=lambda x: x[0])
            if B[0] - mt.end() > 25:
                continue
            另 = {x[1]: x for x in 點 if x[1] != B[1]}
            if len(另) != 1:
                continue
            A = next(iter(另.values()))
        if 格 == 0 and U and (U not in ('-', '所求')):
            A = (A[0], A[1], [(t, 尾) for t, 尾 in A[2] if M._字頭同族(t[1], U) or Z.單數(t[1]) in ('usd', 'dollar', 'money')])
            B = (B[0], B[1], [(t, 尾) for t, 尾 in B[2] if M._字頭同族(t[1], U) or Z.單數(t[1]) in ('usd', 'dollar', 'money')])
            if not A[2] or not B[2]:
                continue
        if 格 == 1:
            主們 = {Z.單數(t[0]) for t, _ in A[2] + B[2]}
            if len(主們) != 1:
                continue
        break
    else:
        raise 拒('問句差多：問句點到的兩邊在卡上對不上（主人、物都試過）')

    def 一行(行們, 誰):
        if len(行們) > 1 and Q時:
            同 = [(t, 尾) for t, 尾 in 行們 if len(t) > 3 and (not isinstance(t[3], 呼)) and (str(t[3]).strip().lower() == Q時 or (Q時 in 時末 and str(t[3]).strip().lower() in 時末))]
            if 同:
                行們 = 同
        if len(行們) != 1:
            raise 拒(f'問句差多：{誰} 不是剛好一行（{len(行們)}）')
        return 行們[0]
    a, b = (一行(A[2], A[1]), 一行(B[2], B[1]))
    if a[0] is b[0]:
        raise 拒('問句差多：兩邊對到同一行')
    va, vb = (F(str(Z.數值(a[0][2]))), F(str(Z.數值(b[0][2]))))
    if md and (not mt):
        v = abs(va - vb)
        式 = f'abs(sub({Z._印(a[0])}, {Z._印(b[0])}))'
    elif 少:
        v = vb - va
        式 = f'sub({Z._印(b[0])}, {Z._印(a[0])})'
    else:
        v = va - vb
        式 = f'sub({Z._印(a[0])}, {Z._印(b[0])})'
    if v <= 0:
        raise 拒(f'問句差多：相減不是正數（{_分(va)} vs {_分(vb)}），多半認錯邊')
    用, 待 = (set(), ['/'.join((x for x in M._鍵(t) if x)) for t, _ in (a, b)])
    while 待:
        n = 待.pop()
        if n not in 用:
            用.add(n)
            待 += 名用到.get(n, [])
    for t, 尾 in 有數:
        n = '/'.join((x for x in M._鍵(t) if x))
        if n not in 用:
            raise 拒(f'問句差多：有事實沒用到（{n}）')
    r = {'status': 'ok', 'value': _分(v), '式': 式, '問句說法': '差少' if 少 else '差' if md and (not mt) else '差多', 'A': Z._印(a[0]), 'B': Z._印(b[0])}
    正, 負 = ((b[0], 2), (a[0], 2)) if 少 else ((a[0], 2), (b[0], 2))
    return _說交(r, lines, l2, [正], [負], 絕對=bool(md and (not mt)))
