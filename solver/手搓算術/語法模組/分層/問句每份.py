# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 中間量展開 as M, 問句合計 as QS, 問句共用 as QC
呼 = Z.呼
_均分 = re.compile("\\b(each|every)\\b(?: (?:of )?(?:the |his |her |their |its )?((?:[a-z']+ ){0,3}?))?(?:will |would |did |does |do |can |could |should |must )?(get|gets|got|receive|receives|received|eat|eats|ate|have|has|had|take|takes|took|pay|pays|paid|bring|brings|brought|contribute|contributes|end up with)\\b")
_均分字 = re.compile('\\b(equally|split|divide|divided|share|shared|evenly)\\b')
_他們各 = re.compile('\\b(they|we|you) (?:will |would |did |does |do |can |could )?each\\b')
from 分層 import 量綱鏈 as L
_時間 = L.基本時間單位 | {'night', 'morning', 'trip', 'session', 'game', 'lesson'}
_時間說 = re.compile('\\b(per|each|every|a|an|one) (second|minute|hour|day|week|month|year|night|morning|trip|session|game|lesson)\\b')
人字 = {'person', 'people', 'friend', 'kid', 'child', 'children', 'student', 'brother', 'sister', 'sibling', 'cousin', 'nephew', 'niece', 'member', 'guest', 'self', 'son', 'daughter', 'boy', 'girl', 'worker', 'employee', 'player', 'teammate', 'grandchild', 'classmate', 'roommate', 'participant', 'attendee', 'family member', 'one'}
泛稱 = {'', 'person', 'people', 'one', 'of them', 'child', 'children', 'kid', 'member', 'one of them', 'individual'}
成員行 = QS.成員行 | {'rest', 'remaining', 'ratio', 'fraction', 'percent'}
拿走 = QC.拿走_每份
來源事件 = {'buy', 'order', 'collect', 'pick', 'get', 'receive', 'bake', 'make', 'catch', 'find', 'download', 'harvest', 'change'}

class 拒(Exception):
    pass

def _說開():
    try:
        import 說式
        return 說式.開
    except ImportError:
        return False

def _原行表(lines, l2):
    原行 = {}
    for l in list(lines) + list(l2):
        s = str(l).strip()
        try:
            t0 = Z._切(s[:Z.T.J._body_end(s)])
        except Exception:
            continue
        if isinstance(t0, 呼):
            原行.setdefault(Z._印(t0), s)
    return 原行

def _值(t, 原行, i=2):
    行 = 原行.get(Z._印(t)) if 原行 is not None else None
    if 行 and _說開():
        from 說式 import 數 as _N
        return _N.數值(_N.句字(str(t[i]).strip(), 行))
    return F(str(Z.數值(t[i])))

def _交(r, lines, v):
    if not _說開():
        return r
    from 說式 import 數 as _N
    return _N.交(r, [str(l) for l in lines], v, 格式=_分)

def 答(lines):
    if _說開():
        from 說式 import 數 as _N
        _N.推出行開始(lines)
        try:
            return _答外(lines)
        finally:
            _N.推出行結束()
    return _答外(lines)

def _答外(lines):
    r = QC.包答(_答, 拒, '問句每份：', lines)
    if r.get('status') != 'ok' and '（平均' in str(r.get('reason', '')) and ('--不要缺積木平均' not in __import__('sys').argv):
        from 分層 import 平均 as _平均
        a = _平均.答(lines)
        if a.get('status') == 'ok':
            return a
    return r
_單, _同 = (QC.單數小寫, QC.同族)
留下減開 = '--不要每份留下減' not in __import__('sys').argv
_留標 = {'kept', 'keep', 'keeps', 'reserved', 'set aside', 'saved for self', 'kept for self'}

def _標(t):
    return _單(t[3]) if len(t) > 3 and (not isinstance(t[3], 呼)) else ''

def _是人(w):
    w = _單(w)
    return w in 人字 or (w.split()[-1:] and w.split()[-1] in 人字)
_分 = QC.分數字
每件成本開 = '--不要A2每件成本' not in __import__('sys').argv
_每件成本 = re.compile("\\beach ((?:[a-z'-]+ ){1,3}?)(?:will |would |did |does |do |should )?end up cost(?:s|ing)?\\b")
_件數謂 = {'buy', 'purchase', 'order', 'get', 'have', 'pick'}

def _錢(w):
    w = _單(w)
    return w in QC.錢字_改所求 or w.endswith(' dollar') or w in ('dollar', 'usd', 'cent')

def _每件成本答(原, Q, X, mc, lines=()):
    件 = _單(Q[0])
    if not _錢(X) or not _同(mc.group(1).strip(), 件):
        raise 拒(f'問句每份：每件成本 所求不是 price({mc.group(1).strip()}, 錢, ?)')
    事 = [(t, 尾) for t, 尾 in 原 if t.名 not in ('ask', '參考算法') and len(t) >= 3 and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼))]
    if any((isinstance(t[2], 呼) for t, 尾 in 事 if not QS._常識(尾))):
        raise 拒('問句每份：每件成本 有行還沒算成數')
    有數 = [(t, 尾) for t, 尾 in 事 if Z.是數(t[2]) and (not QS._常識(尾))]
    for t, _ in 有數:
        if t.名 in 拿走 or t.名 in 成員行:
            raise 拒(f'問句每份：每件成本 卡上有拿走／成員行（{Z._印(t)[:40]}）')
    份行 = [t for t, _ in 有數 if t.名 in _件數謂 and _同(t[1], 件) and (not _錢(t[1]))]
    價行 = [t for t, _ in 有數 if t.名 in ('price', 'cost') and _同(t[0], 件) and _錢(t[1])]
    費行 = [t for t, _ in 有數 if _錢(t[1]) and t not in 價行]
    if len(份行) != 1 or len(價行) != 1 or (not 費行):
        raise 拒(f'問句每份：每件成本 要件數 1 行、單價 1 行、別的費用至少 1 行（{len(份行)}／{len(價行)}／{len(費行)}）')
    if len(份行) + len(價行) + len(費行) != len(有數):
        raise 拒('問句每份：每件成本 有事實沒用到')
    原行 = _原行表(lines, [])
    n = _值(份行[0], 原行)
    if n <= 0 or n.denominator != 1:
        raise 拒('問句每份：每件成本 件數不是正整數')

    def 第四(t):
        return _單(t[3]) if len(t) > 3 and (not isinstance(t[3], 呼)) else '-'

    def 每件(t):
        return 第四(t) in ('each', 'per') or _同(第四(t), 件)
    if not (每件(價行[0]) or 第四(價行[0]) in ('-', '')):
        raise 拒(f'問句每份：每件成本 單價的「每」看不懂（{Z._印(價行[0])[:40]}）')
    if any((not (每件(t) or 第四(t) in ('-', '', 'total')) for t in 費行)):
        raise 拒('問句每份：每件成本 費用的「每」看不懂')
    總 = _值(價行[0], 原行) * n + sum((_值(t, 原行) * (n if 每件(t) else 1) for t in 費行), F(0))
    v = 總 / n
    if v <= 0:
        raise 拒('問句每份：每件成本 不是正數')
    式費 = [f'mul({Z._印(t)}, {Z._印(份行[0])})' if 每件(t) else Z._印(t) for t in 費行]
    return _交({'status': 'ok', 'value': _分(v), '式': f"div(add(mul({Z._印(價行[0])}, {Z._印(份行[0])}), {', '.join(式費)}), {Z._印(份行[0])})", '問句說法': '每：每件成本', '份': [Z._印(份行[0])], '總': [Z._印(t) for t in 價行 + 費行]}, lines, v)

def _答(lines):
    原 = QS._行(lines)
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], 呼)):
        raise 拒('問句每份：所求不是一個 P(主, 物, ?)')
    Q, Q尾 = (asks[0][0][0], asks[0][1])
    if len(Q) < 3 or isinstance(Q[0], 呼) or isinstance(Q[1], 呼) or (str(Q[2]).strip() not in ('?', '？')):
        raise 拒('問句每份：所求不是一個 P(主, 物, ?)')
    q = ' ' + ' '.join(QS._句(Q尾).lower().split()) + ' '
    形 = QS.問句形狀(q)
    if 形 != ('每',):
        raise 拒(f"問句每份：問句形狀不是單純的「每」（{'、'.join(形)}）")
    X = _單(Q[1])
    if X in 人字 or X in _時間:
        raise 拒('問句每份：所求的物是人／時間（問的是份數，不是每份）')
    第四 = _單(Q[3]) if len(Q) > 3 and (not isinstance(Q[3], 呼)) else ''
    子, 點名 = (None, set())
    m = _均分.search(q)
    if m or _均分字.search(q) or _他們各.search(q):
        子 = '均分'
        if m and m.group(2):
            名 = re.sub('\\b(of|the|his|her|their|its)\\b', ' ', m.group(2)).strip()
            for w in re.split('\\s+(?:or|and)\\s+|,\\s*', 名):
                w = w.strip()
                if w and w not in 泛稱:
                    點名.add(_單(w))
        if Q.名 == 'rate' and 第四 and (第四 not in 泛稱) and (not 點名):
            點名.add(第四)
        if 點名 and (not all((_是人(w) or any((_同(w, t[1]) for t, _ in 原 if len(t) > 1 and (not isinstance(t[1], 呼)))) for w in 點名))):
            raise 拒(f"問句每份：each 後面點名的（{'、'.join(sorted(點名))}）在卡上找不到")
    else:
        mt = _時間說.search(q)
        if mt and Q.名 == 'rate' and 第四 and (_單(mt.group(2)) == 第四) and (第四 in _時間):
            子 = '每段時間'
        elif 每件成本開 and Q.名 == 'price' and (mc := _每件成本.search(q)):
            return _每件成本答(原, Q, X, mc, lines)
        else:
            raise 拒('問句每份：問句不是均分、也不是「每一段時間」的說法')
    for t, _ in 原:
        if t.名 in 成員行:
            raise 拒(f'問句每份：卡上有成員／比例行（{Z._印(t)[:40]}）')
    l2, 記 = M.展開(lines)
    原行 = _原行表(lines, l2)
    名用到 = {r['名']: r['用到'] for r in 記}
    事 = [(t, 尾) for t, 尾 in QS._行(l2) if t.名 not in ('ask', '參考算法') and len(t) >= 3 and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼))]
    for t, 尾 in 事:
        if t.名 in 拿走:
            raise 拒(f'問句每份：卡上有拿走的事件（{Z._印(t)[:40]}）')
        if t.名 == 'change' and Z.是數(t[2]) and (F(str(Z.數值(t[2]))) < 0):
            raise 拒(f'問句每份：卡上有減少的變化（{Z._印(t)[:40]}）')
    有數 = [(t, 尾) for t, 尾 in 事 if Z.是數(t[2])]
    未算 = [t for t, 尾 in 事 if isinstance(t[2], 呼) and (not QS._常識(尾))]
    if 未算:
        raise 拒('問句每份：有行還沒算成數（' + Z._印(未算[0])[:50] + '）')
    if any((str(t[0]).strip().lower() in ('total', '所求') and _同(t[1], X) for t, _ in 有數)):
        raise 拒('問句每份：卡上已經有一行是總數')
    if 子 == '均分':
        if 點名:
            母 = [(t, 尾) for t, 尾 in 有數 if t.名 in ('have', 'count', 'invite', 'number') and any((_同(t[1], w) for w in 點名)) and (not _單(t[0]) == _單(t[1]))]
        else:
            母 = [(t, 尾) for t, 尾 in 有數 if t.名 in ('have', 'count', 'invite', 'number') and _是人(t[1])]
    else:
        母 = [(t, 尾) for t, 尾 in 有數 if t.名 == 'have' and _單(t[1]) == 第四 and (not QS._常識(尾))]
        if len(母) != 1:
            raise 拒(f'問句每份：{第四} 的量不是剛好一行（{len(母)}）')
    if not 母:
        raise 拒('問句每份：卡上找不到份數（幾個人／幾小時）')
    if len({M._鍵(t) for t, _ in 母}) != len(母):
        raise 拒('問句每份：份數有兩行同主人、同物、同標（分不出是不是同一份）')
    子行 = [(t, 尾) for t, 尾 in 有數 if _同(t[1], X) and t.名 not in ('rate', 'price', 'need', 'want', 'capacity') and ((t, 尾) not in 母) and (not QS._常識(尾)) and (_單(t[0]) != X) and (not (len(t) > 3 and _單(t[3]) in ('each', 'per')))]
    容器 = None
    留式 = None
    展開名 = {r['名'] for r in 記}
    子行 = [(t, 尾) for t, 尾 in 子行 if not ('/'.join((x for x in M._鍵(t) if x)) not in 展開名 and any((a is not t and _單(a[1]) == _單(t[0]) for a, _ in 有數)))]
    if not 子行:
        對 = []
        for b, 尾b in 有數:
            if not _同(b[1], X) or b.名 not in ('rate', 'have') or QS._常識(尾b):
                continue
            C = _單(b[0])
            if b.名 == 'rate' and (not (len(b) > 3 and _同(b[3], C))):
                continue
            數 = [(a, 尾a) for a, 尾a in 有數 if a is not b and _單(a[1]) == C and (a.名 not in ('rate', 'price')) and ((a, 尾a) not in 母)]
            if len(數) == 1:
                對.append((數[0], (b, 尾b)))
        if len(對) != 1:
            raise 拒(f'問句每份：卡上找不到 {X} 的總量（同物的行 0 行、容器×每個 {len(對)} 組）')
        (a, 尾a), (b, 尾b) = 對[0]
        子行 = [(a, 尾a), (b, 尾b)]
        容器 = (a, b)
        總 = _值(a, 原行) * _值(b, 原行)
    else:
        if len({M._鍵(t) for t, _ in 子行}) != len(子行):
            raise 拒('問句每份：總量有兩行同主人、同物、同標（分不出是不是同一份）')
        總 = sum((_值(t, 原行) for t, _ in 子行), F(0))
        留 = [(t, 尾) for t, 尾 in 子行 if _標(t) in _留標]
        if 留 and 留下減開:
            他 = [(t, 尾) for t, 尾 in 子行 if (t, 尾) not in 留]
            if len(留) != 1 or len(他) != 1 or M._鍵(留[0][0])[:2] != M._鍵(他[0][0])[:2]:
                raise 拒('問句每份：有留下（kept）行，但不是「原有一行＋留下一行（同主同物）」')
            if 留[0][0].名 != 'have' or 他[0][0].名 != 'have':
                raise 拒('問句每份：留下行不是 have')
            總 = _值(他[0][0], 原行) - _值(留[0][0], 原行)
            留式 = f'sub({Z._印(他[0][0])}, {Z._印(留[0][0])})'
    份 = sum((_值(t, 原行) for t, _ in 母), F(0))
    if 份 <= 0 or 總 <= 0:
        raise 拒('問句每份：總量或份數不是正數')
    用, 待 = (set(), ['/'.join((x for x in M._鍵(t) if x)) for t, _ in 子行 + 母])
    while 待:
        n = 待.pop()
        if n not in 用:
            用.add(n)
            待 += 名用到.get(n, [])
    for t, 尾 in 有數:
        if QS._常識(尾):
            continue
        n = '/'.join((x for x in M._鍵(t) if x))
        if n not in 用:
            raise 拒(f'問句每份：有事實沒用到（{n}）')
    v = 總 / 份
    if 子 == '均分' and v.denominator != 1:
        raise 拒(f'問句每份：分不完（{_分(總)} ÷ {_分(份)}），多半讀錯份數')
    式總 = f'mul({Z._印(容器[0])}, {Z._印(容器[1])})' if 容器 else 留式 if 留式 else Z._印(子行[0][0]) if len(子行) == 1 else 'add(' + ', '.join((Z._印(t) for t, _ in 子行)) + ')'
    式份 = Z._印(母[0][0]) if len(母) == 1 else 'add(' + ', '.join((Z._印(t) for t, _ in 母)) + ')'
    return _交({'status': 'ok', 'value': _分(v), '式': f'div({式總}, {式份})', '問句說法': f'每：{子}', '份': [Z._印(t) for t, _ in 母], '總': [Z._印(t) for t, _ in 子行]}, list(lines) + list(l2), v)
