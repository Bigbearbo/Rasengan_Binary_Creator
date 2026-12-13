# -*- coding: utf-8 -*-
import re
import sys
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句共用 as QC
from 分層 import 帳 as 帳本
from 分層 import 常識工具 as 常
from 分層 import 詞形 as W
from 分層.百分比補集 import _單
from 說式 import 數 as _說數
_數值 = _說數.數值

def _卡(lines):
    return _說數.源卡([str(l) for l in lines])

def _源(字, lines, 格=None):
    字 = str(字).strip()
    v = Z.數值(字)
    for l in lines or ():
        s = str(l)
        if (格 is None or str(格).strip().lower() in s.lower()) and re.search('(?<![\\w.])' + re.escape(字) + '(?![\\w])', s):
            return _說數.數值(_說數.句字(字, s))
    return v

def _一():
    return _說數.常數(1, '一')
呼 = Z.呼
開 = '--不要A3等速累積' not in sys.argv
_時間 = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year'}
_起時 = {'start', 'first', 'at first', 'beginning', 'initially', 'begin'}
_末時 = {'end', 'now', 'finally', 'final'}
_問禁 = re.compile('\\b(than|each|per|average|total|altogether|rate|percent)\\b|%')
_序 = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6}

class 拒(Exception):
    pass
解率開 = '--不要A3解率' not in sys.argv
休開 = '--不要A3週期休息' not in sys.argv
_休詞 = {'break', 'rest', 'stop', 'pause'}
_問率 = re.compile('\\b(need|needs|must|have to|has to|should)\\b')
_目標句 = re.compile('\\b(goal|target|recommend\\w*|at least|minimum|aim\\w*)\\b')

def _解率(原, 問):
    率們, 期們, 量們 = ([], [], [])
    for t, 尾 in 原:
        if t.名 in ('ask', '參考算法', 'threshold'):
            continue
        if any((isinstance(x, 呼) for x in t)):
            raise 拒(f'解率：有算式行（{Z._印(t)[:40]}）')
        if t.名 == 'rate' and len(t) == 4 and Z.是數(t[2]):
            率們.append((_單(t[1]), _數值(t[2]), _單(t[3]), bool(_目標句.search(QC.取問句(尾).lower())) or _單(t[0]) in ('goal', 'target')))
            continue
        if t.名 == 'have' and len(t) == 4 and Z.是數(t[2]):
            量們.append((_單(t[1]), _數值(t[2])))
            continue
        if any((Z.是數(x) for x in t)):
            raise 拒(f'解率：有別的有數行（{Z._印(t)[:40]}）')
    if not 率們 or len(率們) > 2 or len({(r[0], r[2]) for r in 率們}) != 1:
        raise 拒('解率：率不是 1～2 行同單位')
    X, P = (率們[0][0], 率們[0][2])
    if X == P:
        raise 拒('解率：率的量和期同一個單位')
    if not re.search(f'\\b(per|a|an|each|every) {re.escape(P)}s?\\b', 問) and ' average ' not in 問:
        raise 拒('解率：問句沒問每期')
    if not _問率.search(問):
        raise 拒('解率：問句沒問還要多少')
    目標 = [r for r in 率們 if r[3]]
    if len(目標) != 1:
        raise 拒('解率：目標率不是剛好一行')
    g = 目標[0][1]
    期們 = sorted({v for u, v in 量們 if u == P})
    累 = [v for u, v in 量們 if u == X]
    if len(期們) != 2 or len(期們) + len(累) != len({(u, v) for u, v in 量們}):
        raise 拒('解率：期數不是剛好兩個（總、已過）或有別的量')
    過, 總 = 期們
    if len(率們) == 2:
        if 累:
            raise 拒('解率：已累積寫了兩次（率×期 和 字面量）')
        現 = next((r for r in 率們 if not r[3]))[1]
        已, 已字 = (現 * 過, f'{QC.分數字(現)} × {QC.分數字(過)}')
    else:
        if len(累) != 1:
            raise 拒('解率：已累積量不是剛好一行')
        已, 已字 = (累[0], QC.分數字(累[0]))
    值 = (g * 總 - 已) / (總 - 過)
    if 值 <= 0:
        raise 拒('解率：答案不是正數（已經達標）')
    return {'status': 'ok', 'value': QC.分數字(值), '積木': '等速累積·解率', '_說': 值, '式': f'({QC.分數字(g)} × {QC.分數字(總)} − {已字}) ÷ ({QC.分數字(總)} − {QC.分數字(過)})', '依據': f'等速累積·解率：目標每 {P} {QC.分數字(g)} {X}，共 {QC.分數字(總)} {P}，已過 {QC.分數字(過)}'}
平均目標開 = '--不要A3平均目標' not in sys.argv
_平均目標詞 = {'goal', 'want', 'target', 'aim', 'hope'}

def _數們(v, 行=None):
    s = str(v).strip()
    if s.startswith('[') and s.endswith(']'):
        xs = [x.strip() for x in s[1:-1].split(',') if x.strip()]
        if xs and all((Z.是數(x) for x in xs)):
            return [_源(x, 行, s) for x in xs]
        return None
    return [_數值(v)] if Z.是數(s) else None

def _平均目標(原, 問, 行=None):
    if not 平均目標開:
        raise 拒('平均目標：開關關著')
    if not (_問率.search(問) or re.search('\\b(minimum|least)\\b', 問)):
        raise 拒('平均目標：問句沒問還要多少')
    目標們 = [(t, 尾) for t, 尾 in 原 if t.名 in _平均目標詞 and len(t) == 4 and (_單(t[1]) == 'average') and Z.是數(t[2])]
    if len(目標們) != 1:
        raise 拒('平均目標：目標平均不是剛好一行')
    目, _ = 目標們[0]
    g, 範 = (_數值(目[2]), str(目[3]).strip().lower())
    asks = [t for t, _ in 原 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0]) != 1 or (not isinstance(asks[0][0], 呼)):
        raise 拒('平均目標：所求不是一個 P(…, ?)')
    問呼 = asks[0][0]
    if len(問呼) < 3 or str(問呼[2]).strip() not in ('?', '？'):
        raise 拒('平均目標：所求不是 P(主, 單位, ?, …)')
    單 = W.詞組單數
    問單 = 單(問呼[1])
    N, P = (None, None)
    if (m := re.fullmatch('(\\d+) ([a-z ]+)', 範)):
        N, P = (_源(m.group(1), 行, 範), 單(m.group(2)))
    次行, 有們, 滿們 = ([], [], [])
    for t, 尾 in 原:
        if t is 目 or t.名 in ('ask', '參考算法'):
            continue
        if any((isinstance(x, 呼) for x in t)):
            raise 拒(f'平均目標：有算式行（{Z._印(t)[:40]}）')
        if not any((Z.是數(x) or _數們(x) for x in t)):
            continue
        if len(t) != 4:
            if QC.常識行(尾):
                continue
            raise 拒(f'平均目標：有數行讀不懂（{Z._印(t)[:40]}）')
        值們 = _數們(t[2], 行)
        if 值們 is None:
            raise 拒(f'平均目標：有數行讀不懂（{Z._印(t)[:40]}）')
        if str(t[3]).strip().lower() in ('max', 'maximum', 'out of', 'full', 'total') and len(值們) == 1:
            滿們.append((單(t[0]), 值們[0]))
            continue
        if t.名 == 'have' and len(值們) == 1 and (單(t[0]) == 範 or (P and 單(t[1]) == P) or str(t[3]).strip().lower() == 'goal'):
            次行.append((單(t[1]), 值們[0], 單(t[0])))
            continue
        有們.append((單(t[1]), 值們, t))
    if N is None:
        候 = [(u, n) for u, n, 主 in 次行 if 主 == 範]
        if len(候) != 1:
            raise 拒(f'平均目標：範圍（{範}）的總次數不是剛好一行')
        P, N = 候[0]
    if not 有們:
        raise 拒('平均目標：沒有已有的分數')
    X們 = {u for u, _, _ in 有們}
    if len(X們) != 1:
        raise 拒(f'平均目標：已有的分數不是同一個單位（{sorted(X們)}）')
    X = X們.pop()
    if not (X == P or P in X.split()):
        raise 拒(f'平均目標：分數的單位（{X}）跟次（{P}）對不上')
    if 問單 != X:
        raise 拒(f'平均目標：問的（{問單}）不是分數的單位')
    分們 = [v for _, vs, _ in 有們 for v in vs]
    已過 = sum((_一() for _ in 分們), F(0))
    for u, n, _ in 次行:
        if u != P or n not in (N, 已過):
            raise 拒(f'平均目標：次數行對不上（{u} {QC.分數字(n)}）')
    for 主, c in 滿們:
        if 主 != P:
            raise 拒(f'平均目標：滿分行不是每{P}（{主}）')
    剩 = N - 已過
    if 剩 <= 0:
        raise 拒('平均目標：沒有剩下的次數')
    if 剩 > 1 and (not re.search('\\b(each|per)\\b', 問)):
        raise 拒('平均目標：剩不只一次，問句沒說每次')
    和 = sum(分們)
    值 = (g * N - 和) / 剩
    if 值 <= 0:
        raise 拒('平均目標：答案不是正數（已經達標）')
    if any((值 > c for _, c in 滿們)):
        raise 拒('平均目標：要的分數超過滿分（達不到）')
    return {'status': 'ok', 'value': QC.分數字(值), '積木': '等速累積·平均目標', '_說': 值, '式': f'({QC.分數字(g)} × {QC.分數字(N)} − {QC.分數字(和)}) ÷ {QC.分數字(剩)}', '依據': f'等速累積·平均目標：{QC.分數字(N)} {P} 平均 {QC.分數字(g)}，已有 {len(分們)} 筆共 {QC.分數字(和)}'}

def 答(lines):
    try:
        r = _答(list(lines))
        return _說數.交(r, [str(l) for l in lines], r.pop('_說', None))
    except 拒 as e:
        return {'status': '拒', 'reason': '等速累積：' + str(e)}

def _區間(D, 行=None):
    m = re.fullmatch('(?:every|per|each|a|an)?\\s*(\\d+(?:\\.\\d+)?)?\\s*([a-z]+)', str(D).strip().lower())
    if not m or _單(m.group(2)) not in _時間:
        return None
    return (_源(m.group(1), 行, D) if m.group(1) else F(1), _單(m.group(2)))

def _換(N, 甲, 乙):
    if 甲 == 乙:
        return N
    r = 常.查(甲, 乙)
    if r is None:
        raise 拒(f'時間單位換不過去（{甲} → {乙}）')
    c = _說數.換算常數(甲, 乙, r[0])
    if not isinstance(c, _說數.說數) and r[0] != 0:
        倒 = _說數.換算常數(乙, 甲, 1 / F(r[0]))
        if isinstance(倒, _說數.說數):
            return N / 倒
    return N * c

def _答(lines):
    if not 開:
        raise 拒('開關關著')
    原 = _卡(lines)
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1:
        raise 拒('所求不是剛好一個')
    問 = ' ' + ' '.join(QC.問句段(QC.取問句(asks[0][1])).lower().split()) + ' '
    if 解率開 and _問率.search(問):
        try:
            return _解率(原, 問)
        except 拒:
            pass
    if 平均目標開 and any((t.名 in _平均目標詞 and len(t) == 4 and (_單(t[1]) == 'average') for t, _ in 原)):
        try:
            return _平均目標(原, 問, lines)
        except 拒:
            pass
    if (m := _問禁.search(問)):
        raise 拒(f'問句是別的形狀（{m.group(0)}）')
    行 = [(t, 尾) for t, 尾 in 原 if t.名 not in ('ask', '參考算法') and (not QC.常識行(尾))]
    率們, 存們, 定們, 其他, 休們 = ([], [], [], [], [])
    for t, 尾 in 行:
        if any((isinstance(x, 呼) for x in t)):
            raise 拒(f'有算式行（{Z._印(t)[:40]}）')
        if t.名 == 'rate' and len(t) in (3, 4):
            X, k, D = (t[1], t[2], t[3]) if len(t) == 4 else (t[0], t[1], t[2])
            if Z.是數(k) and (區 := _區間(D, lines)):
                率們.append((_單(X), _數值(k), 區))
                continue
        if t.名 == 'have' and len(t) in (3, 4):
            X, v, 時 = (t[1], t[2], t[3]) if len(t) == 4 else (t[0], t[1], t[2])
            if Z.是數(v) or str(v).strip() in ('?', '？'):
                存們.append((_單(X), _數值(v) if Z.是數(v) else None, str(時).strip().lower(), t))
                continue
        if t.名 == 'change' and len(t) == 4 and Z.是數(t[2]):
            定們.append((_單(t[1]), _數值(t[2]), str(t[3]).strip().lower()))
            continue
        if 休開 and t.名 in _休詞 and (len(t) == 4) and Z.是數(t[2]) and (區 := _區間(t[3], lines)) and (_單(t[1]) in _時間):
            休們.append((_單(t[1]), _數值(t[2]), 區))
            continue
        if any((Z.是數(x) for x in t)):
            其他.append(t)
    if len(率們) != 1:
        raise 拒('等速的率不是剛好一行')
    X, k, (n, U) = 率們[0]
    if k <= 0:
        raise 拒('率不是正數')
    存們 = [s for s in 存們 if not (s[2] in ('-', '') and any((s[0] == 單 and s[1] == 數 for 數, 單 in [(n, U)] + [h[2] for h in 休們])))]
    if len(休們) > 1:
        raise 拒('週期休息不是剛好一行')
    for t in 其他:
        raise 拒(f'有別的有數行（{Z._印(t)[:40]}）')
    if any((s[0] != X for s in 存們)) or any((d[0] != X for d in 定們)):
        raise 拒('起值／末值／定額段不是同一個物')
    段數, 段和 = (F(0), F(0))
    for _, v, 標 in 定們:
        m = re.fullmatch('(\\w+) (\\w+)', 標)
        if not m or m.group(1) not in _序 or _單(m.group(2)) != U:
            raise 拒(f'定額段的時段讀不懂（{標}）')
        段數 += _一()
        段和 += v
    if 定們 and sorted((_序[d[2].split()[0]] for d in 定們)) != list(range(1, len(定們) + 1)):
        raise 拒('定額段不是從第一段連著')
    起們 = [s for s in 存們 if s[2] in _起時]
    末們 = [s for s in 存們 if s[2] not in _起時]
    if len(起們) > 1 or len(末們) != 1 or len(起們) + len(末們) != len(存們):
        raise 拒('起值／末值不是各一行')
    末 = 末們[0]
    經過 = None
    if (m := re.fullmatch('after (\\d+(?:\\.\\d+)?) ([a-z]+)', 末[2])):
        if _單(m.group(2)) not in _時間:
            raise 拒(f'末時讀不懂（{末[2]}）')
        經過 = _換(_源(m.group(1), lines, 末[2]), _單(m.group(2)), U)
    elif 末[2] in _末時:
        pass
    elif 末[2] in ('-', '') and (not 起們) and 定們:
        pass
    elif 末[2] == 'goal' and (not 起們) and 休們:
        pass
    else:
        raise 拒(f'末時讀不懂（{末[2]}）')
    if not 起們 and (not 定們) and (not 休們):
        raise 拒('沒有起值行')
    if 休們 and (定們 or 起們 or 經過 is not None):
        raise 拒('週期休息只收「從 0 做到目標、問花多久」')
    起 = 起們[0][1] if 起們 else F(0)
    問時 = re.search('\\bhow (many|much) (\\w+)', 問)
    問時單 = _單(問時.group(2)) if 問時 and _單(問時.group(2)) in _時間 else U if re.search('\\bhow long\\b', 問) else None
    未知 = []
    if 起們 and 起 is None:
        if not re.search('\\b(at first|first|start|beginning|initially|begin)\\b', 問):
            raise 拒('起值是 ? 但問句沒問起初')
        未知.append('起')
    if 末[1] is None:
        raise 拒('末值是 ?（問末值交給量綱鏈）')
    if 問時單:
        if 經過 is not None:
            raise 拒('問經過時間，但卡上已經寫了')
        未知.append('時')
    elif 經過 is None:
        raise 拒('沒寫經過時間，問句也沒問')
    if len(未知) != 1:
        raise 拒(f'未知不是剛好一個（{未知}）')
    式 = 帳本.加(帳本.一次式(段和 - 末[1]), 帳本.一次式(0, {'起': 1}) if 未知 == ['起'] else 帳本.一次式(起))
    if 未知 == ['時']:
        式 = 帳本.加(式, 帳本.一次式(-k * 段數 / n, {'時': k / n}))
    else:
        式 = 帳本.加(式, 帳本.一次式(k * (經過 - 段數) / n))
    列 = [[式.get(未知[0], F(0)), -式.get(None, F(0))]]
    if 帳本.消去(列, 1) != {0: 0}:
        raise 拒('解不出')
    值 = 列[0][1]
    if 值 <= 0:
        raise 拒('答案不是正數')
    if 未知 == ['時']:
        if 經過 is None and 段數 and (值 < 段數):
            raise 拒('定額段就已經超過末值')
        休字 = ''
        if 休們:
            休單, b, (N, 休區單) = 休們[0]
            N, b = (_換(N, 休區單, U), _換(b, 休單, U))
            if 值 % N == 0:
                raise 拒('工作剛好做滿一個休息區間就結束，最後那次休不休有歧義')
            次 = 值 // N
            if isinstance(值, _說數.說數):
                次 = _說數.說數(次, ('捨去', ('除', 值.說, _說數._樹(N))))
            值 = 值 + 次 * b
            休字 = f' + ⌊工 ÷ {QC.分數字(N)}⌋ × {QC.分數字(b)}（休 {次} 次）'
        值 = _換(值, U, 問時單)
        if 值.denominator != 1:
            raise 拒('經過時間不是整數')
        式字 = (f'{QC.分數字(段數)} + ' if 段數 else '') + f'({QC.分數字(末[1])} − {QC.分數字(起 + 段和)}) ÷ {QC.分數字(k)} × {QC.分數字(n)}' + 休字
        if 問時單 != U:
            式字 += f'（{U} → {問時單}）'
    else:
        if 值.denominator != 1:
            raise 拒('起值不是整數')
        式字 = f'{QC.分數字(末[1])} − {QC.分數字(k)} × {QC.分數字(經過)} ÷ {QC.分數字(n)}' + (f' − {QC.分數字(段和)}' if 段和 else '')
    return {'status': 'ok', 'value': QC.分數字(值), '積木': '等速累積', '式': 式字, '_說': 值, '依據': f'等速累積：每 {QC.分數字(n)} {U} 多 {QC.分數字(k)} {X}；定額 {QC.分數字(段數)} 段；解{未知[0]}'}
