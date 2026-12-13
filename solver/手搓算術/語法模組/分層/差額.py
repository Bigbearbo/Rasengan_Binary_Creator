# -*- coding: utf-8 -*-
import itertools, collections, re, sys
from fractions import Fraction as F
from 分層 import 量綱鏈 as L, 拆所求 as S, 帳本反解 as B, 差 as DF
差字 = re.compile('\\b(more|fewer|less|left|remain\\w*|short|than|change|rest|still|save[sd]?|saving|profit|differ\\w*|over)\\b', re.I)
不做字 = re.compile('\\b(average|mean|percent|%|fraction|half|twice|ratio|each|per|times (?:as|more|less|fewer|than))\\b', re.I)
比較嚴分邊 = True
整體字 = DF.整體字_基 | B.開始字

def _量們(parsed, 品名):
    out = []
    for p in parsed:
        c, a = (p.get('概念'), p.get('參數', []))
        if c not in ('擁有', '速率', '單價'):
            continue
        n = a[1] if c == '單價' else a[2] if len(a) > 2 else None
        v = L._值(n)
        if v is None or v == 0:
            continue
        d, 標 = L._綱(p, 品名)
        if not d:
            continue
        情 = str(a[3]).strip().lower() if c == '擁有' and len(a) > 3 and isinstance(a[3], str) else ''
        常 = '出處（無）' in str(p.get('原文') or '') or not str(p.get('原文') or '').strip()
        out.append({'量綱': frozenset(d.items()), '值': v, '主': tuple(標), '句': p.get('句號'), '名': f'{c}{a[:2]}', '情': 情, '常': 常, '物': str(a[0]) if c == '單價' and a else '', '單價': c == '單價', '原': str(p.get('原文') or '')})
    有量的物 = {u for q in out if not q['單價'] for u, e in q['量綱'] if e > 0}
    for q in out:
        if 單價每件開 and q['單價'] and q['物'] and re.search('\\b(?:per|each|every)\\s+' + re.escape(q['物'].lower()), q['原'].lower()):
            continue
        if q['單價'] and q['物'] and (q['物'] not in 有量的物):
            q['量綱'] = frozenset({('usd', 1)})
    return out

def _鏈(qs, 目標, 最多=5):
    結 = []
    n = len(qs)
    for k in range(1, min(最多, n) + 1):
        for 選 in itertools.combinations(range(n), k):
            用 = [qs[i] for i in 選]
            for 號 in itertools.product((1, -1), repeat=k):
                因 = list(zip(用, 號))
                d, v = L._乘(因)
                if d != 目標:
                    continue
                if any((not L._乘([因[j] for j in 子])[0] for m in range(2, k) for 子 in itertools.combinations(range(k), m))):
                    continue
                結.append((k, v, [(q['名'], e) for q, e in 因], frozenset((id(q) for q in 用))))
    return 結

def _蓋(鏈們, 要, 常們, 最多=4):
    out = []
    候 = [r for r in 鏈們 if r[3] - 常們 <= 要]

    def 走(剩, 起, 選):
        if not 剩:
            out.append(list(選))
            return
        if len(選) >= 最多:
            return
        首 = min(剩)
        for i in range(起, len(候)):
            r = 候[i]
            非 = r[3] - 常們
            if 首 in 非 and 非 <= 剩:
                選.append(r)
                走(剩 - 非, 0, 選)
                選.pop()
    走(frozenset(要), 0, [])
    return out

def _詞(q):
    s = set()
    for t in list(q['主']) + [q['情'], q['物']] + [u for u, e in q['量綱'] if e > 0 and u != 'usd']:
        s |= {w for w in re.findall("[a-z][a-z'\\-]+", str(t).lower()) if len(w) > 2}
        if str(t).strip() and str(t).strip() not in ('—', '-'):
            s.add(str(t).strip().lower())
    return s
共用時長開 = '--不要A2共用時長' not in sys.argv
單價每件開 = '--不要A1單價每件' not in sys.argv
剩買問開 = '--不要A1十八剩買' not in sys.argv
分數原文開 = '--不要A2差額分數' not in sys.argv
_時間 = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year'}
比較含合計開 = '--不要A1二三比較含合計' not in sys.argv
比較孤兒量開 = '--不要A1二三比較孤兒量' not in sys.argv
孤兒略開 = '--不要A1二四差額孤兒略' not in sys.argv

def _共用時長(qs):
    時 = [q for q in qs if not q['常'] and len(q['量綱']) == 1 and (next(iter(q['量綱'])) in {(u, 1) for u in _時間})]
    if len(時) != 1:
        return None
    新 = [dict(q, 常=True) if q is 時[0] else q for q in qs]
    return (新, id(新[qs.index(時[0])]))
時間整體開 = '--不要C二二時間整體' not in sys.argv
_剩字 = re.compile('\\b(left|left over|leftover|remain\\w*|free|spare)\\b', re.I)
隱比開 = '--不要C二三隱含比較' not in sys.argv
_隱比字 = re.compile('\\b(longer|shorter)\\b', re.I)

def _隱比(qs, 低):
    主們 = {q['主'][0] for q in qs if q['主'] and str(q['主'][0]).strip() not in ('—', '-', '')}
    for a, b in itertools.combinations(sorted(主們), 2):
        aw, bw = (str(a).lower().split(), str(b).lower().split())
        if len(aw) < 2 or len(bw) < 2 or aw[-1] != bw[-1] or (aw == bw):
            continue
        if len([m for m in 主們 if str(m).lower().split()[-1:] == aw[-1:]]) != 2:
            return None
        點 = [n for n in (a, b) if re.search('(?<![\\w])' + re.escape(str(n).lower()) + '(?![\\w])', 低)]
        if len(點) != 1:
            return None
        他 = b if 點[0] == a else a
        前 = frozenset({str(點[0]).lower()} | {w for w in str(點[0]).lower().split() if len(w) > 2 and w != aw[-1]})
        後 = frozenset({str(他).lower()} | {w for w in str(他).lower().split() if len(w) > 2 and w != aw[-1]})
        新 = [dict(q) for q in qs]
        正 = collections.Counter((u for q in 新 for u, e in q['量綱'] if e > 0))
        for q in 新:
            for u, e in q['量綱']:
                if e >= 0 or 正[u]:
                    continue
                長 = [p for p in 新 if any((e2 > 0 and v2 != u and v2.endswith(u) for v2, e2 in p['量綱']))]
                if len(長) == 1:
                    p = 長[0]
                    p['量綱'] = frozenset(((u if e2 > 0 and v2.endswith(u) else v2, e2) for v2, e2 in p['量綱']))
        return (前, 後, 新)
    return None

def _時頭(u):
    w = str(u).strip().lower().split()
    if len(w) >= 2:
        h = w[0][:-1] if w[0].endswith('s') and w[0][:-1] in _時間 else w[0]
        if h in _時間:
            return h
    return u

def _解(qs, 目標, 前詞=frozenset(), 後詞=frozenset(), 比=False, 共用=None, 時整=False):
    鏈們 = _鏈(qs, 目標)
    if not 鏈們:
        return '單位鏈不出所求'
    常們 = frozenset((id(q) for q in qs if q['常']))
    非常 = frozenset((id(q) for q in qs if not q['常']))
    按 = {id(q): q for q in qs}
    if 比:
        A們 = []
        for k in (1, 2, 3):
            for 組 in itertools.combinations(鏈們, k):
                非們 = [r[3] - 常們 for r in 組]
                if all(非們) and sum(map(len, 非們)) == len(frozenset().union(*非們)):
                    A們.append(list(組))
    else:
        A們 = [[a] for a in 鏈們]
    結 = []
    for A in A們:
        A非 = frozenset().union(*[r[3] for r in A]) - 常們
        if not A非 or A非 == 非常:
            if not (時整 and (not A非) and 非常 and all((u in _時間 for r in A for i in r[3] for u, _ in 按[i]['量綱']))):
                continue
        for 組 in _蓋([r for r in 鏈們 if not r[3] - 常們 & A非], 非常 - A非, 常們):
            用常 = frozenset().union(*[r[3] for r in A + 組]) & 常們
            if 用常 != 常們:
                continue
            v = sum((r[1] for r in A)) - sum((r[1] for r in 組))
            if v <= 0:
                continue
            結.append((v, A, 組))
    if 共用 is not None:
        結 = [x for x in 結 if any((共用 in r[3] for r in x[1])) and any((共用 in r[3] for r in x[2]))]
    if not 結:
        return '分不出整體和扣掉的兩邊'

    def 篩(xs, 條件):
        ys = [x for x in xs if 條件(x)]
        return ys if ys else None

    def 量(rs):
        return {i for r in rs for i in r[3] - 常們}
    嚴比 = 比 and 比較嚴分邊
    if (len({x[0] for x in 結}) > 1 or 嚴比) and (前詞 or 後詞):
        詞 = {i: _詞(按[i]) for i in 非常}
        全 = set().union(*詞.values()) if 詞 else set()
        分 = lambda w: any((w in 詞[i] for i in 詞)) and (not all((w in 詞[i] for i in 詞)))
        前專 = {w for w in 前詞 - 後詞 if 分(w)}
        後專 = {w for w in 後詞 - 前詞 if 分(w)}
        前 = {i for i in 非常 if 詞[i] & 前專 and (not 詞[i] & 後專)}
        後 = {i for i in 非常 if 詞[i] & 後專 and (not 詞[i] & 前專)}
        前0, 後0 = (set(前), set(後))
        for _ in range(2):
            前字 = set().union(*[詞[i] for i in 前]) if 前 else set()
            後字 = set().union(*[詞[i] for i in 後]) if 後 else set()
            for i in 非常 - 前 - 後:
                if 詞[i] & 後字 and (not 詞[i] & 前字):
                    後.add(i)
                elif 詞[i] & 前字 and (not 詞[i] & 後字):
                    前.add(i)
        _前字0 = set().union(*[詞[i] for i in 前0]) if 前0 else set()
        _後字0 = set().union(*[詞[i] for i in 後0]) if 後0 else set()
        _孤 = {i for i in 非常 if i not in 前 and i not in 後 and 詞[i] and (詞[i] <= _前字0 & _後字0)} if 嚴比 and 比較孤兒量開 and 前0 and 後0 else set()
        if _孤 and 孤兒略開 and all((str(按[i]['情']).strip() in ('', '—', '-') for i in _孤)):
            return _解([q for q in qs if id(q) not in _孤], 目標, 前詞, 後詞, 比, 共用, 時整)
        if _孤:
            return '比較有量沒歸到任何一邊（沒點名的量不能拿來湊）'
        if 前 or 後:
            結2 = 篩(結, lambda x: 前 <= 量(x[1]) and (not 後 & 量(x[1])) and (後 <= 量(x[2])) and (not 前 & 量(x[2])))
            if 結2:
                結 = 結2
            elif 嚴比:
                結3 = 篩(結, lambda x: 前0 <= 量(x[1]) and (not 後0 & 量(x[1])) and (後0 <= 量(x[2])) and (not 前0 & 量(x[2])))
                if not 結3:
                    return '比較兩邊分不開（than 後那邊的量算到整體那邊）'
                結 = 結3
    if len({x[0] for x in 結}) > 1 and (not 比):

        def 整(r):
            return any((按[i]['情'] in 整體字 or any((w in 整體字 for w in 按[i]['情'].split())) for i in r[3] if 按[i]['情']))
        結2 = 篩(結, lambda x: all((整(r) for r in x[1])) and (not any((整(r) for r in x[2]))))
        if 結2:
            結 = 結2
    return 結

def _名(x):
    return (tuple(sorted((tuple(sorted((n for n, _ in r[2]))) for r in x[1]))), tuple(sorted((tuple(sorted((n for n, _ in r[2]))) for r in x[2]))))

def 答(parsed):
    asks = [p for p in parsed if p.get('概念') == '問題']
    if len(asks) != 1 or not isinstance(asks[0]['參數'][0], dict):
        return {'status': '拒', 'reason': '差額：問題不是剛好一個'}
    句 = re.sub('\\bhow (much|many)\\b', '', str(asks[0].get('原文') or ''), flags=re.I)
    if not 差字.search(句) and (not (隱比開 and _隱比字.search(句))):
        return {'status': '拒', 'reason': '差額：所求句沒有差的字'}
    if (m := 不做字.search(句)):
        return {'status': '拒', 'reason': f'差額：所求句有「{m.group(1)}」'}
    if (e := [p.get('概念') for p in parsed if p.get('概念') in L.事件]):
        return {'status': '拒', 'reason': f'差額：有事件（{e[0]}），帳本交給程式腦'}
    if '--不要缺積木取餘' not in __import__('sys').argv:
        from 分層.取餘 import _整份句
        if any((_整份句.search(' '.join(str(p.get('原文') or '').lower().split())) for p in parsed if p.get('概念') != '問題' or 剩買問開)):
            return {'status': '拒', 'reason': '差額：有「盡量換成整份」的行（as many … as），交給取餘'}
    parsed, why = L.解推算(parsed)
    if why:
        return {'status': '拒', 'reason': '差額：' + why}
    asks = [p for p in parsed if p.get('概念') == '問題']
    品名 = S.品名們(parsed)
    目d, _ = L._綱(asks[0]['參數'][0], 品名)
    if not 目d:
        return {'status': '拒', 'reason': '差額：所求沒有單位'}
    目標 = frozenset(目d.items())
    qs = _量們(parsed, 品名)
    if len(qs) < 2:
        return {'status': '拒', 'reason': '差額：量不到兩個'}
    if len(qs) > 10:
        return {'status': '拒', 'reason': '差額：事實太多'}
    for p in parsed:
        if p.get('概念') not in ('擁有', '速率', '單價', '問題') and any((L._值(a) is not None for a in p.get('參數', []) if isinstance(a, str))):
            return {'status': '拒', 'reason': f"差額：有數的事實沒用到（{p.get('概念')}）"}
    if any((L.有個數(p) for p in parsed if p.get('概念') != '問題')):
        return {'status': '拒', 'reason': '差額：有「個數」事實沒用到'}
    漏 = L.原文數(parsed) - {x['值'] for x in qs}
    if 漏 and 分數原文開:
        漏 = L.分數抵(parsed, 漏, {x['值'] for x in qs})
    if 漏:
        return {'status': '拒', 'reason': f'差額：原文有數沒寫成事實（{sorted(漏)[:3]}）'}
    低 = 句.lower()
    前詞 = 後詞 = frozenset()
    比 = False
    if (分段 := DF.than分段(低, 比較嚴分邊)):
        比 = True
        名們 = {w for q in qs for w in _詞(q) if ' ' in w}
        字 = lambda s: frozenset({w for w in re.findall("[a-z][a-z'\\-]+", s) if len(w) > 2} | {n for n in 名們 if re.search('(?<![\\w])' + re.escape(n) + '(?![\\w])', s)})
        前段, 後段, 對調 = 分段
        前詞, 後詞 = (字(前段), 字(後段))
        if 對調:
            前詞, 後詞 = (後詞, 前詞)
    elif 隱比開 and _隱比字.search(低) and (not 差字.search(低)) and (隱 := _隱比(qs, 低)):
        前詞, 後詞, qs = 隱
        比 = True
        if re.search('\\bshorter\\b', 低):
            前詞, 後詞 = (後詞, 前詞)
    if not 比 and (not 差字.search(低)):
        return {'status': '拒', 'reason': '差額：所求句沒有差的字（longer／shorter 但不是兩選項比較）'}
    結 = _解(qs, 目標, 前詞, 後詞, 比)
    共用 = None
    if 結 == '分不出整體和扣掉的兩邊' and 共用時長開 and (not 比) and (換 := _共用時長(qs)):
        結2 = _解(換[0], 目標, 前詞, 後詞, 比, 共用=換[1])
        if not isinstance(結2, str):
            qs, 共用, 結 = (換[0], 換[1], 結2)
    時整 = False
    if 結 == '分不出整體和扣掉的兩邊' and 時間整體開 and (not 比) and (共用 is None) and _剩字.search(低) and 目標 and all((u in _時間 for u, _ in 目標)) and any((e > 0 for _, e in 目標)):
        qs3 = [dict(q, 量綱=frozenset(((_時頭(u), e) for u, e in q['量綱']))) for q in qs]
        結3 = _解(qs3, 目標, 前詞, 後詞, 比, 時整=True)
        if not isinstance(結3, str):
            qs, 結, 時整 = (qs3, 結3, True)
    if isinstance(結, str):
        return {'status': '拒', 'reason': '差額：' + 結}
    if 比 and 比較含合計開:

        def _主字(q):
            return {w for w in re.findall("[a-z][a-z'\\-]*", ' '.join(map(str, q['主'])).lower()) if w not in ('and', 'the')}
        for x in 結:
            for A in x[1]:
                for r in x[2]:
                    甲 = [按q for 按q in qs if id(按q) in A[3] and (not 按q['常']) and (' and ' in ' '.join(map(str, 按q['主'])).lower())]
                    乙 = [按q for 按q in qs if id(按q) in r[3] and (not 按q['常'])]
                    if 甲 and 乙 and any((_主字(b) and _主字(b) < _主字(a) for a in 甲 for b in 乙)):
                        a, b = (甲[0], 乙[0])
                        他 = _主字(a) - _主字(b)
                        前字 = {re.sub("'s?$", '', w) for w in 前詞}
                        前名 = 前字 & 他
                        if len(甲) == len(x[1]) == len(x[2]) == len(乙) == 1 and 前名 and (not 前字 & _主字(b)):
                            v2 = a['值'] - b['值'] - b['值']
                            if v2 > 0 and v2.denominator == 1:
                                from 說式 import 數 as _說2
                                return _說2.交({'status': 'ok', 'value': str(v2), '式': {'整體': [[n for n, _ in r0[2]] for r0 in x[1]], '扣': [[n for n, _ in r0[2]] for r0 in x[2]], '比較含合計': '合計−2×一人'}}, None, v2, 格式=lambda z: str(F(z)))
                        return {'status': '拒', 'reason': '差額：比較差的整體是合計、含扣掉那人（差不是 整體−扣掉）'}
    值們 = {x[0] for x in 結}
    if len(值們) != 1:
        return {'status': '拒', 'reason': f'差額：歧義（{len(值們)} 個值）'}
    v = 值們.pop()
    if len({_名(x) for x in 結}) > 1:
        質 = [13, 17, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67]
        qs2 = [dict(q, 值=F(質[i % len(質)])) for i, q in enumerate(qs)]
        結2 = _解(qs2, 目標, 前詞, 後詞, 比, 共用=id(qs2[[id(q) for q in qs].index(共用)]) if 共用 is not None else None, 時整=時整)
        if isinstance(結2, str):
            return {'status': '拒', 'reason': '差額：換數字後分不出（湊巧）'}
        名值 = collections.defaultdict(set)
        for x in 結2:
            名值[_名(x)].add(x[0])
        原名 = {_名(x) for x in 結}
        if any((n not in 名值 for n in 原名)) or len({frozenset(名值[n]) for n in 原名}) != 1:
            return {'status': '拒', 'reason': '差額：同值的算法換數字後不同值（湊巧）'}
    if v.denominator != 1:
        return {'status': '拒', 'reason': '差額：非整數'}
    x = 結[0]
    from 說式 import 數 as _說
    return _說.交({'status': 'ok', 'value': str(v), '式': {'整體': [[n for n, _ in r[2]] for r in x[1]], '扣': [[n for n, _ in r[2]] for r in x[2]]}}, None, v, 格式=lambda z: str(F(z)))
