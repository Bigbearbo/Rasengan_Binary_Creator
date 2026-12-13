# -*- coding: utf-8 -*-
import re
import sys
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句共用 as QC
from 分層 import 部分 as P
from 分層 import 利潤 as _利
from 說式 import 數 as _說數
_數值 = _說數.數值

def _卡(lines):
    return _說數.源卡([str(l) for l in lines])

def _交(r, lines):
    說 = r.pop('_說', None)
    格 = (lambda z: str(z.numerator) if z.denominator == 1 else str(float(z))) if r.get('積木') == '收入扣項' else None
    return _說數.交(r, [str(l) for l in lines], 說, 格式=格)
呼 = Z.呼
開 = '--不要A3收入扣項' not in sys.argv
時間 = _利.時間
_錢字 = {'usd', 'dollar', 'dollars', '$', 'money', 'cash'}
_收名 = {'earn', 'make', 'get', 'paid', 'receive', 'salary'}
_比名 = {'tax', 'subset', 'percent', 'give', 'donate', 'save', 'deduct', 'spend', 'pay', 'tithe'}
_定名 = {'pay', 'spend', 'buy', 'give', 'cost', 'donate'}
_基準 = re.compile('\\b(income|salary|pay|paycheck|earning|earnings|wage|wages|amount|money|it)\\b')
_問要 = re.compile('\\b(left|remain|remains|remaining|take home|keep|keeps)\\b')
_問錢 = re.compile('\\b(money|how much|dollars?)\\b|\\$')
_問禁 = re.compile('\\b(percent|percentage|more|less|than|each|per|average|total|ratio|times|twice|half|fraction)\\b|%')
_收前 = re.compile('\\b(earn|earns|earned|makes|made|salary|wage|wages|income)\\b|\\b(get|gets|got|is|are|was|were) paid\\b')
_連續 = re.compile("\\bof (the )?(remaining|remainder|rest|what is left|what's left|what remains)\\b")
連續開 = '--不要A3收入連續' not in sys.argv
_剩字 = {'left', 'remaining', 'remainder', 'rest'}
_剩可帶 = {'the', 'of', 'money', 'salary', 'income', 'amount', 'cash', 'dollar', 'pay', 'paycheck', 'earning'}
_問後 = re.compile('\\bhave\\b.*\\bafter\\b.*\\b(deductions?|tax|taxes|bills?|payments?|paying|expenses?)\\b')
收入字開 = '--不要A3收入字' not in sys.argv
螺旋宣告 = [{'名': '收入扣項·收入字', '檔': '分層\\收入扣項.py', '階': 3, '吃': ['速率', '擁有', '式乘', '其餘比'], '禁': ['移轉', '購買'], '寫': ['交卷'], '來源洞': ['train-2850'], '開關': '--不要A3收入字', '前綴': '整體部分·收入扣項·收入字', '入口': '其餘.答_原 家族迴圈（收入扣項 內）', '註': 'A3 第二十任'}, {'名': '收入扣項·扣項標籤', '檔': '分層\\收入扣項.py', '階': 3, '吃': ['速率', '擁有', '式乘', '其餘比'], '禁': ['移轉', '購買'], '寫': ['交卷'], '來源洞': ['變形-a2十六百反b'], '開關': '--不要A1扣項標籤', '前綴': '整體部分·收入扣項·扣項標籤', '入口': '其餘.答_原 家族迴圈（收入扣項 內）', '註': 'A1 第十任：幾成行標籤≠收入行標籤 → 拒（查錯，守門帳類＝缺資訊）'}]
_收入字 = {'income', 'salary', 'wage', 'paycheck', 'earning', 'pay'}
扣項標籤開 = '--不要A1扣項標籤' not in sys.argv
_非標籤 = {'-', '—', 'percent', 'percentage', '%'} | _錢字

def _標籤(t, i):
    return {_單(a).replace('_', ' ') for a in list(t)[i + 1:] if not Z.是數(a) and (not isinstance(a, 呼)) and (_單(a) not in _非標籤) and (not _基準.search(str(a).lower()))}

def _有字面數(a):
    if isinstance(a, 呼):
        return any((_有字面數(x) for x in a))
    return Z.是數(a)

def _剩下基準(名):
    字 = str(名).replace('_', ' ').lower().split()
    return bool(set(字) & _剩字) and all((w in _剩字 or _單(w) in _剩可帶 for w in 字))

class 拒(Exception):
    pass

def 答(lines):
    try:
        return _交(_答(list(lines)), lines)
    except 拒 as e:
        r = {'status': '拒', 'reason': '收入扣項：' + str(e)}
    if 計件開:
        try:
            return _交(_計件(list(lines)), lines)
        except 拒 as e:
            r = dict(r, reason=r['reason'] + '｜計件：' + str(e))
    return r
計件開 = '--不要A3計件' not in sys.argv
_扣名 = {'dock', 'fine', 'penalty', 'deduct', 'charge', 'penalize'}
_問收 = re.compile('\\b(get paid|gets paid|be paid|is paid|earn|earns|make|makes|receive|receives)\\b')

def _動原(w):
    w = str(w).strip().lower()
    try:
        from 語形 import 還原 as _Y
        vs = [x[1] for x in _Y._候選(w) if x[0] == 'v']
        return vs[0] if vs else w
    except Exception:
        return w

def _計件(lines):
    原 = _卡(lines)
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], 呼)):
        raise 拒('所求不是剛好一個 P(…)')
    Q = asks[0][0][0]
    if len(Q) < 3 or _單(Q[1]) not in _錢字 or str(Q[2]).strip() not in ('?', '？'):
        raise 拒('所求不是 P(主, 錢, ?)')
    主 = str(Q[0]).strip().lower()
    期 = str(Q[3]).strip().lower() if len(Q) > 3 else ''
    問 = ' ' + ' '.join(QC.取問句(asks[0][1]).lower().split()) + ' '
    if not _問收.search(問):
        raise 拒('問句不是問拿到多少')
    定們, 件價們, 量們, 期率們, 事們, 其餘們, 總們 = ([], [], [], [], [], [], {})
    for i, (t, 尾) in enumerate(原):
        if t.名 in ('ask', '參考算法'):
            continue
        句 = ' '.join(QC.取問句(尾).lower().split()) if 尾 else ''
        格 = list(t)
        if t.名 == 'fee' and len(格) == 3 and (_單(格[1]) in _錢字) and Z.是數(格[2]):
            定們.append((i, _數值(格[2])))
        elif (t.名 == 'rate' or t.名 in _扣名) and len(格) == 4 and (_單(格[1]) in _錢字) and Z.是數(格[2]):
            扣 = t.名 in _扣名 or (str(格[0]).strip().lower() == 主 and re.search(f'\\b{re.escape(主)} (must|has to|have to|needs to|will have to) pay\\b', 句))
            件價們.append((i, _數值(格[2]), str(格[3]).strip().lower(), -1 if 扣 else 1))
        elif t.名 == 'rate' and len(格) == 4 and Z.是數(格[2]):
            期率們.append((i, _單(格[1]), _數值(格[2]), str(格[3]).strip().lower()))
        elif t.名 == 'have' and len(格) >= 3 and Z.是數(格[2]) and (not isinstance(格[0], 呼)):
            量們.append((i, _單(格[1]), _數值(格[2])))
        elif t.名 == 'rest' and len(格) == 3 and isinstance(格[2], 呼):
            其餘們.append((i, str(格[0]).strip().lower(), _單(格[1]), 格[2]))
        elif len(格) == 3 and Z.是數(格[2]) and (not any((isinstance(x, 呼) for x in 格))):
            事們.append((i, t.名, _單(格[1]), _數值(格[2])))
            總們[t.名, _單(格[1])] = _數值(格[2])
        elif any((_有字面數(a) for a in 格)):
            if QC.常識行(尾):
                continue
            raise 拒(f'有數的行讀不懂（{Z._印(t)[:40]}）')
    if not 件價們:
        raise 拒('沒有每件／每次的價')
    用 = {i for i, _ in 定們} | {i for i, *_ in 件價們}

    def 件數(U):
        候 = []
        for i, u, n in 量們:
            if u == _單(U):
                候.append(([i], n, QC.分數字(n)))
        for i, u, n, 期U in 期率們:
            if u == _單(U) and 期 and (期U in 期 or _單(期U) in 期.split()):
                候.append(([i], n, QC.分數字(n)))
        for i, 群, X, 總式 in 其餘們:
            if 群 == U and len(總式) >= 2:
                總 = 總們.get((總式.名, _單(總式[1])))
                if 總 is None:
                    continue
                總行 = [j for j, 名, x, _ in 事們 if (名, x) == (總式.名, _單(總式[1]))]
                別 = [(j, n) for j, 名, x, n in 事們 if x == X and j not in 總行]
                if not 別:
                    continue
                候.append(([i] + 總行 + [j for j, _ in 別], 總 - sum((n for _, n in 別)), f"({QC.分數字(總)} − {' − '.join((QC.分數字(n) for _, n in 別))})"))
        if not 候:
            片們 = [p.strip() for p in re.split('\\b(?:or|and)\\b', U) if p.strip()]
            對 = []
            for 片 in 片們:
                字 = {_動原(w) for w in 片.split()}
                m = [(j, n) for j, 名, x, n in 事們 if 名 in 字]
                if len(m) != 1:
                    對 = None
                    break
                對.append(m[0])
            if 對:
                候.append(([j for j, _ in 對], sum((n for _, n in 對)), '(' + ' + '.join((QC.分數字(n) for _, n in 對)) + ')' if len(對) > 1 else QC.分數字(對[0][1])))
        if len(候) != 1:
            raise 拒(f'件數不是剛好一種讀法（{U}：{len(候)}）')
        return 候[0]
    值, 式們 = (F(0), [])
    for i, v in 定們:
        值 += v
        式們.append(QC.分數字(v))
    for i, k, U, 號 in 件價們:
        行, n, n字 = 件數(U)
        if n <= 0:
            raise 拒(f'件數不是正數（{U}）')
        用 |= set(行)
        值 += 號 * k * n
        式們.append(('− ' if 號 < 0 else '+ ') + f'{QC.分數字(k)} × {n字}')
    沒用 = [t for i, (t, 尾) in enumerate(原) if i not in 用 and t.名 not in ('ask', '參考算法') and any((_有字面數(a) for a in t)) and (not QC.常識行(尾))]
    if 沒用:
        raise 拒(f'有數的行沒用到（{Z._印(沒用[0])[:40]}）')
    if 值 <= 0:
        raise 拒('拿到的錢不是正數')
    式 = ' '.join(式們)
    式 = 式[2:] if 式.startswith('+ ') else 式
    return {'status': 'ok', 'value': QC.分數字(值), '積木': '收入扣項·計件', '式': 式, '_說': 值, '依據': f'計件：定額 {len(定們)}、每件 {len(件價們)} 筆'}

def _單(w):
    return Z.單數(str(w).strip().lower())

def _答(lines):
    if not 開:
        raise 拒('開關關著')
    原 = _卡(lines)
    if len(原) != len([l for l in lines if str(l).strip()]):
        raise 拒('有讀不進來的行')
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1:
        raise 拒('所求不是剛好一個')
    問 = ' ' + QC.問句段(QC.取問句(asks[0][1])).lower() + ' '
    問留 = bool(_問要.search(問))
    if not (問留 or (連續開 and _問後.search(問))) or not _問錢.search(問):
        raise 拒('問的不是剩多少錢')
    if (m := _問禁.search(問)):
        raise 拒(f'問句是別的形狀（{m.group(0)}）')
    收入, 比們, 定們, 連續 = ([], [], [], [])
    常 = {(_單(t[0]), _單(t[1])): _數值(t[2]) for t, 尾 in 原 if QC.常識行(尾) and t.名 == 'have' and (len(t) >= 3) and Z.是數(t[2]) and (not isinstance(t[0], 呼))}
    for t, 尾 in 原:
        if t.名 in ('ask', '參考算法') or QC.常識行(尾):
            continue
        if 連續開 and t.名 == 'have' and any((isinstance(a, 呼) for a in t)) and (not _有字面數(t)):
            continue
        if 連續開 and t.名 == 'subset' and (len(t) >= 3) and _剩下基準(t[0]) and (not isinstance(t[1], 呼)):
            a = t[2]
            if Z.是數(a):
                q = _數值(a)
            elif isinstance(a, 呼) and a.名 == 'have' and (len(a) >= 2) and ((_單(a[0]), _單(a[1])) in 常):
                q = 常[_單(a[0]), _單(a[1])]
            else:
                raise 拒(f'連續幾成的比例讀不出（{Z._印(t)[:40]}）')
            句 = _利._句(尾)
            if q >= 1 and ('%' in 句 or 'percent' in 句):
                q = q / 100
            if not 0 < q < 1:
                raise 拒('連續幾成不在 0～1')
            連續.append((q, t))
            continue
        數們 = [(i, _數值(a)) for i, a in enumerate(t) if Z.是數(a)]
        if not 數們 and (not any((isinstance(a, 呼) for a in t))):
            continue
        if any((isinstance(a, 呼) for a in t)) or len(數們) != 1:
            raise 拒(f'有算式或兩個數的行（{Z._印(t)[:40]}）')
        i, v = 數們[0]
        句 = _利._句(尾)
        if _連續.search(句):
            raise 拒('幾成是從剩下的扣（連續其餘）')
        錢在 = _利._錢位置(句, v)
        名們 = [_單(a) for a in t if not Z.是數(a)]
        if 錢在 is None and ('%' in 句 or 'percent' in 句) and (t.名 in _比名) and (v > 0):
            p = v if v <= 1 else v / 100
            基 = ' '.join(名們).replace('_', ' ')
            比們.append((p, 基, t))
            continue
        if 錢在 is None:
            raise 拒(f'分不進收入／幾成／定額（{Z._印(t)[:40]}）')
        前 = _利._前段(句, 錢在)
        if t.名 == 'rate' and len(t) >= 4 and (i == 2) and (_單(t[1]) in _錢字 or (收入字開 and _單(t[1]) in _收入字 and _收前.search(前) and (not _利._買字.search(前)))):
            期 = _單(t[3])
            if _收前.search(前):
                收入.append((v, 期, _單(t[0]), t))
            elif _利._買字.search(前) or re.search('\\b(bill|rent|tax|fee)\\b', ' '.join(名們)):
                定們.append((v, 期, t))
            else:
                raise 拒(f'看不出是收入還是花費（{Z._印(t)[:40]}）')
        elif t.名 in _收名 or (t.名 == 'have' and len(t) >= 2 and (_單(t[1]) in _錢字) and _利._收字.search(前)):
            收入.append((v, None, _單(t[0]), t))
        elif t.名 in _定名:
            定們.append((v, None, t))
        else:
            raise 拒(f'分不進收入／幾成／定額（{Z._印(t)[:40]}）')
    if len(收入) != 1:
        raise 拒('收入不是剛好一筆')
    if not 問留 and (not 連續):
        raise 拒('問的不是剩多少錢（after 形要有連續幾成）')
    if 連續 and 定們:
        raise 拒('有連續幾成又有定額（扣的先後看不出）')
    總, 期, 主, _ = 收入[0]
    if not 比們:
        raise 拒('沒有幾成的扣項')
    for p, 基, t in 比們:
        if not (_基準.search(基) or 主 in 基.split() or 主 == _單(t[0])):
            raise 拒(f'幾成的基準看不出是收入（{Z._印(t)[:40]}）')
    if 扣項標籤開:
        數位 = lambda t: next((i for i, a in enumerate(t) if Z.是數(a)))
        收標 = _標籤(收入[0][3], 數位(收入[0][3]))
        for p, 基, t in 比們:
            標 = _標籤(t, 數位(t))
            if 收標 and 標 and (not 標 & 收標):
                raise 拒(f"幾成扣的是別筆收入（標籤 {'／'.join(sorted(標))} ≠ {'／'.join(sorted(收標))}）")
    for _, 定期, t in 定們:
        if 定期 is not None and 定期 != 期:
            raise 拒(f'定額的期間和收入不同（{Z._印(t)[:40]}）')
    問期 = [w for w in 時間 if re.search(f'\\b{w}s?\\b|\\b{w}ly\\b', 問)]
    if 問期 and (期 is None or 問期 != [期]):
        raise 拒('問句說了別的期間')
    Σ比 = sum((p for p, _, _ in 比們), F(0))
    if not 0 < Σ比 < 1:
        raise 拒('幾成加起來不在 0～1')
    from 分層.其餘 import 網樹, 拒 as _網拒
    樹邊 = [('總', f'扣{i}', p) for i, (p, _, _) in enumerate(比們)] + [('總', '剩0', None)]
    for k, (q, _) in enumerate(連續):
        樹邊 += [(f'剩{k}', f'連{k}', q), (f'剩{k}', f'剩{k + 1}', None)]
    try:
        r = 總 * 網樹(樹邊)[2][f'剩{len(連續)}']
    except _網拒 as e:
        raise 拒(str(e))
    r = r - sum((v for v, _, _ in 定們), F(0))
    if r <= 0:
        raise 拒('剩下不是正數')
    值 = str(r.numerator) if r.denominator == 1 else str(float(r))
    式 = f"{總} × (1 − {' − '.join((str(p) for p, _, _ in 比們))})" + ''.join((f' × (1 − {q})' for q, _ in 連續)) + ''.join((f' − {v}' for v, _, _ in 定們))
    return {'status': 'ok', 'value': 值, '積木': '收入扣項', '式': 式, '_說': r, '依據': f'剩＝收入 × 其餘比（部分.其餘比）− 定額；收入 {總}；問句：{問.strip()[:60]}'}
