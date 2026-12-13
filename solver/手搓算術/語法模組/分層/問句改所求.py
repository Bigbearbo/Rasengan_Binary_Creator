# -*- coding: utf-8 -*-
import re
from 分層 import 兩層組式 as Z, 中間量展開 as M, 守恆帳本 as H, 問句合計 as QS, 問句共用 as QC
呼 = Z.呼
剩字 = re.compile('\\b(left|left over|leftover|remain|remains|remaining|change back|get back|in change|change)\\b')
找錢字 = re.compile('\\b(change|get back|in change)\\b')
錢字 = QC.錢字_改所求
群體主人 = QS.群體主人 | {'所求'}
擁有類 = {'have', 'buy', 'sell', 'change', 'spend', 'eat', 'lose', 'use', 'make', 'collect', 'pick', 'get', 'receive', 'bring'}
移轉字 = H.移轉字 | {'bring'}
不收 = re.compile('\\b(how many more|how much more|how many fewer|how much less|would|instead|each|per|average)\\b')
助動 = '(?: does| do| did| is| are| was| were| will| would| can| could| has| have| had| remain| left| in| on| at| from| of| after|\\?|,)'

class 拒(Exception):
    pass
算式所求 = '--不要C二十算式所求' not in __import__('sys').argv
_算子名 = {'add', 'sub', 'mul', 'div'}
_旗 = __import__('sys').argv
量詞頭 = '--不要C二二量詞頭' not in _旗
同戶 = '--不要C二二同戶' not in _旗
地點起帳 = '--不要C二二地點起帳' not in _旗
上位合計 = '--不要C二二上位合計' not in _旗
_非地點 = re.compile('^(monday|tuesday|wednesday|thursday|friday|saturday|sunday|weekend|week|day|month|year|morning|afternoon|evening|night|january|february|march|april|may|june|july|august|september|october|november|december|spring|summer|fall|autumn|winter|first|second|third|last|next|start|end|beginning)\\b')
成員用量 = '--不要C二十成員用量' not in __import__('sys').argv
_序數 = {2: 'second', 3: 'third', 4: 'fourth', 5: 'fifth', 6: 'sixth', 7: 'seventh', 8: 'eighth', 9: 'ninth', 10: 'tenth'}

def _成員用量(新事, 主, U, q):
    池 = [t for t, _ in 新事 if t.名 == 'have' and len(t) >= 4 and (not any((isinstance(z, 呼) for z in t[:2]))) and (str(t[0]).strip().lower() == 主) and (Z.單數(t[1]) == U) and Z.是數(t[2]) and (not isinstance(t[3], 呼))]
    if len(池) != 1:
        return (新事, set())
    P = str(池[0][3]).strip().lower()
    if P in H.開始字 | H.結束字 | {'-', ''}:
        return (新事, set())
    for 數t, _ in 新事:
        if not (數t.名 == 'have' and len(數t) >= 3 and (not any((isinstance(z, 呼) for z in 數t[:2]))) and (str(數t[0]).strip().lower() == 主) and Z.是數(數t[2]) and (Z.單數(數t[1]) != U)):
            continue
        w = Z.單數(數t[1])
        try:
            N = int(str(數t[2]).strip())
        except ValueError:
            continue
        if N not in _序數 or not re.search(f'\\b({_序數[N]}|last|remaining) {re.escape(w)}', q):
            continue
        員 = [(k, t) for k, (t, _) in enumerate(新事) if t.名 == 'rate' and len(t) >= 4 and (not any((isinstance(z, 呼) for z in (t[0], t[1], t[3])))) and (Z.單數(t[1]) == U) and (str(t[3]).strip().lower() == P) and (Z.單數(t[0]).split()[-1] == w)]
        名們 = [str(t[0]).strip() for _, t in 員]
        if len(員) != N - 1 or len(set(名們)) != N - 1 or any((_序數[N] in n.lower() for n in 名們)):
            continue
        新 = list(新事)
        for k, t in 員:
            v = Z._印(t[2]) if isinstance(t[2], 呼) else str(t[2]).strip()
            for n in 名們:
                v = re.sub('rate\\(\\s*' + re.escape(n) + '\\s*,[^,()]*,\\s*\\?\\s*,[^,()]*\\)', f'give({主}, {n}, {U}, ?)', v)
            if 'rate(' in v:
                return (新事, set())
            新[k] = (_切行(f'give({主}, {str(t[0]).strip()}, {U}, {v})'), 新事[k][1])
        return (新, {id(數t)})
    return (新事, set())

def _問句物(q, 事):
    物們 = set()
    for t, _ in 事:
        if len(t) < 2 or any((isinstance(z, 呼) for z in t[:2])):
            continue
        if t.名 in 移轉字 and len(t) >= 4 and (not isinstance(t[2], 呼)):
            物們.add(Z.單數(t[2]))
        elif t.名 in 擁有類:
            物們.add(Z.單數(t[1]))
    對 = {w for w in 物們 if _物對問句(w, q)}
    return next(iter(對)) if len(對) == 1 else None

def 答(lines):
    return QC.包答(_答, 拒, '問句改所求：', lines)

def _錢(w):
    w = Z.單數(str(w).strip().lower())
    return w in 錢字 or w.endswith(' dollar') or w.endswith(' bill')

def _名(c):
    c = re.sub('^(mr|mrs|ms|dr|miss)\\.?\\s+', '', str(c).strip().lower())
    c = re.sub("'s\\b", '', c)
    字 = [w for w in c.split() if len(w) >= 3]
    return {c} | set(字)

def _物對問句(U, q):
    m = re.search("\\bhow many ([a-z][a-z' -]*?)" + 助動, q)
    if m:
        n = Z.單數(m.group(1).strip().split()[-1])
        u = Z.單數(U)
        if 量詞頭 and ' of ' in f' {u} ' and (n == Z.單數(u.split(' of ')[0].split()[-1])):
            return True
        return n == u.split()[-1] or M._字頭同族(n, u) or M._字頭同族(u, n)
    if re.search('\\bhow much\\b', q):
        m2 = re.search('\\bhow much ([a-z]+)', q)
        if _錢(U):
            return not m2 or m2.group(1) in ('money', 'did', 'does', 'do', 'is', 'was', 'will', 'would', 'can', 'change', 'has', 'have', 'had') or _錢(m2.group(1))
        return bool(m2) and Z.單數(m2.group(1)) == Z.單數(U).split()[-1]
    return False

def _答(lines):
    原 = QS._行(lines)
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], 呼)):
        raise 拒('問句改所求：所求不是一個 P(主, 物, ?)')
    Q, Q尾 = (asks[0][0][0], asks[0][1])
    q = ' '.join(QS._句(Q尾).lower().split())
    if not 剩字.search(q):
        raise 拒('問句改所求：問句沒有剩下的說法')
    if 不收.search(q):
        raise 拒('問句改所求：問句有比較／假設／每個的說法（不是單純剩下）')
    事 = [(t, 尾) for t, 尾 in 原 if t.名 not in ('ask', '參考算法')]
    新事 = [(t, 尾) for t, 尾 in 事]
    子類物 = set()
    if 算式所求 and Q.名 in _算子名:
        U0 = _問句物(q, 事)
        if U0 is None:
            raise 拒('問句改所求：所求是算式，問句的物對不到卡上剛好一種')
        Q = _切行(f'have(所求, {U0}, ?)')
    if Q.名 == 'change':
        if len(Q) < 3 or isinstance(Q[0], 呼) or str(Q[2]).strip() not in ('?', '？') or (not _錢(Q[1])) or (not 找錢字.search(q)):
            raise 拒('問句改所求：所求是 change，但不是「找多少錢」')
        主 = str(Q[0]).strip().lower()
        付 = [k for k, (t, _) in enumerate(新事) if t.名 == 'pay' and len(t) >= 2 and (str(t[0]).strip().lower() == 主) and (sum((1 for a in t[1:] if Z.是數(a))) == 1)]
        if len(付) != 1:
            raise 拒('問句改所求：找錢題要剛好一行 pay(主, 鈔票, N)')
        t, 尾 = 新事[付[0]]
        N = next((a for a in t[1:] if Z.是數(a)))
        新事[付[0]] = (_切行(f'have({主}, {Z.單數(Q[1])}, {N}, start)'), 尾)
        U, 時舊 = (Z.單數(Q[1]), '-')
        說 = '找錢'
    elif Q.名 == 'have':
        if len(Q) < 3 or isinstance(Q[0], 呼) or isinstance(Q[1], 呼) or (str(Q[2]).strip() not in ('?', '？')):
            raise 拒('問句改所求：所求不是 have(主, 物, ?)')
        主 = str(Q[0]).strip().lower()
        U = Z.單數(Q[1])
        時舊 = str(Q[3]).strip().lower() if len(Q) > 3 else '-'
        說 = 剩字.search(q).group(1)
        if 主 in 群體主人:
            候 = set()
            for t, _ in 事:
                if len(t) < 2 or any((isinstance(z, 呼) for z in t[:2])):
                    continue
                if t.名 in 移轉字 and len(t) >= 4 and (not isinstance(t[2], 呼)):
                    if M._字頭同族(Z.單數(t[2]), U) or M._字頭同族(U, Z.單數(t[2])):
                        候 |= {str(t[0]).strip().lower(), str(t[1]).strip().lower()}
                elif t.名 in 擁有類 and (M._字頭同族(Z.單數(t[1]), U) or M._字頭同族(U, Z.單數(t[1]))):
                    候.add(str(t[0]).strip().lower())
            候 -= 群體主人
            if 上位合計 and (not 候):
                from 分層 import 名稱對齊 as _NA
                for t, _ in 事:
                    if t.名 == 'have' and len(t) >= 3 and (not any((isinstance(z, 呼) for z in t[:2]))) and Z.是數(t[2]):
                        o, w = (str(t[0]).strip().lower(), Z.單數(t[1]))
                        if o not in 群體主人 and w != U and _NA.子集可(w, U):
                            候.add(o)
                            子類物.add(w)
            if 同戶 and len(候) >= 2:
                併 = {c2: c1 for c2 in 候 for c1 in 候 if c1 != c2 and c2.startswith(c1 + ' and ')}
                if 併 and len(候 - set(併)) == 1:
                    for k, (t, 尾) in enumerate(新事):
                        s = Z._印(t)
                        for c2, c1 in 併.items():
                            s = re.sub('^(\\w+)\\(\\s*' + re.escape(c2) + '\\s*,', lambda m_: f'{m_.group(1)}({c1},', s, flags=re.I)
                        if s != Z._印(t):
                            新事[k] = (_切行(s), 尾)
                    候 = 候 - set(併)
            點 = {c for c in 候 if any((re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', q) for w in _名(c)))}
            if len(點) == 1:
                主 = next(iter(點))
            elif not 點 and len(候) == 1:
                主 = next(iter(候))
            else:
                raise 拒(f'問句改所求：分不出問的是誰的（候選 {sorted(候)[:4]}）')
    else:
        raise 拒('問句改所求：所求不是 have／change')
    if not _物對問句(U, q):
        raise 拒(f'問句改所求：問句問的東西跟所求的物（{U}）對不上')
    成員數行 = set()
    if 成員用量:
        新事, 成員數行 = _成員用量(新事, 主, U, q)
    買 = [(Z.單數(t[1]), str(t[3]).strip().lower()) for t, _ in 新事 if t.名 == 'buy' and len(t) >= 4 and (not isinstance(t[1], 呼))]
    for k, (t, 尾) in enumerate(新事):
        if t.名 == 'rate' and len(t) == 4 and (not any((isinstance(z, 呼) for z in t))) and _錢(t[1]) and Z.是數(t[2]):
            物, 位 = (Z.單數(t[0]), str(t[3]).strip().lower())
            if any((b == 物 and bu in (位, 位 + 's') for b, bu in 買)):
                新事[k] = (_切行(f'price({物}, {Z.單數(t[1])}, {t[2]})'), 尾)
    for k, (t, 尾) in enumerate(新事):
        if t.名 == 'buy' and len(t) == 4 and (not any((isinstance(z, 呼) for z in t))):
            if _錢(t[2]) and Z.是數(t[3]):
                新事[k] = (_切行(f'spend({t[0]}, {Z.單數(t[2])}, {t[3]}, {t[1]})'), 尾)
            elif _錢(t[3]) and Z.是數(t[2]):
                新事[k] = (_切行(f'spend({t[0]}, {Z.單數(t[3])}, {t[2]}, {t[1]})'), 尾)
    帳本字 = H.開始字 | H.結束字 | {'-', '', 'each', 'per', 'every', 'total'}
    流 = H.B.流向

    def _有事件(主_, 物_):
        for t, _ in 新事:
            if len(t) < 3 or any((isinstance(z, 呼) for z in t[:2])):
                continue
            if t.名 in 移轉字 and len(t) >= 4 and (not isinstance(t[2], 呼)) and (Z.單數(t[2]) == 物_) and (主_ in (str(t[0]).strip().lower(), str(t[1]).strip().lower())):
                return True
            if (t.名 in 流 or t.名 in ('change', 'buy', 'sell')) and str(t[0]).strip().lower() == 主_ and (Z.單數(t[1]) == 物_):
                return True
        return False
    狀 = {}
    for k, (t, 尾) in enumerate(新事):
        if t.名 == 'have' and len(t) >= 4 and (not any((isinstance(z, 呼) for z in t[:2]))):
            狀.setdefault((str(t[0]).strip().lower(), Z.單數(t[1])), []).append(k)
    丟 = set()
    for (主_, 物_), ks in 狀.items():
        if 地點起帳 and len(ks) >= 2 and _有事件(主_, 物_):
            標們 = [str(新事[k][0][3]).strip().lower() if not isinstance(新事[k][0][3], 呼) else '' for k in ks]
            if all((Z.是數(新事[k][0][2]) for k in ks)) and len(set(標們)) == len(標們) and (not any((re.search('\\b' + re.escape(b) + '\\b', q) for b in 標們))) and all((b and b not in 帳本字 and (not re.search('\\d', b)) and (not _非地點.match(b)) and re.search('\\b(in|inside) (the |her |his |their |a )?' + re.escape(b) + '\\b', QS._句(新事[k][1]).lower()) for b, k in zip(標們, ks))):
                t0, 尾0 = 新事[ks[0]]
                新事[ks[0]] = (_切行(f"have({str(t0[0]).strip()}, {str(t0[1]).strip()}, add({', '.join((str(新事[k][0][2]).strip() for k in ks))}), start)"), 尾0)
                丟 |= set(ks[1:])
            continue
        if len(ks) != 1:
            continue
        t, 尾 = 新事[ks[0]]
        標 = str(t[3]).strip().lower() if not isinstance(t[3], 呼) else '-'
        if 標 not in 帳本字 and (not re.search('\\d', 標)) and _有事件(主_, 物_):
            新事[ks[0]] = (_切行(Z._印(t).replace(', ' + str(t[3]) + ')', ', start)')) if Z._印(t).endswith(', ' + str(t[3]) + ')') else t, 尾)
    if 丟:
        新事 = [x for k, x in enumerate(新事) if k not in 丟]
    參照 = set()

    def _收(x):
        if isinstance(x, 呼):
            if len(x) >= 3 and str(x[2]).strip() in ('?', '？') and (not isinstance(x[0], 呼)) and (not isinstance(x[1], 呼)):
                參照.add((str(x[0]).strip().lower(), Z.單數(x[1])))
            for y in x:
                _收(y)
    for t, _ in 新事:
        for a in t:
            _收(a)
    相關 = {主}
    for t, _ in 新事:
        if t.名 in 移轉字 and len(t) >= 4 and (not any((isinstance(z, 呼) for z in t[:2]))):
            ab = {str(t[0]).strip().lower(), str(t[1]).strip().lower()}
            if ab & 相關:
                相關 |= ab
    for t, 尾 in 新事:
        if id(t) in 成員數行:
            continue
        if t.名 == 'have' and len(t) >= 3 and (not any((isinstance(z, 呼) for z in t[:2]))) and Z.是數(t[2]) and (not QS._常識(尾)):
            o, w = (str(t[0]).strip().lower(), Z.單數(t[1]))
            同物 = M._字頭同族(w, U) or M._字頭同族(U, w) or w in 子類物
            連上 = o in 相關 and 同物 or (o, w) in 參照 or any((len(b) > 1 and (not isinstance(b[1], 呼)) and (Z.單數(b[1]) in (w, o)) for b, _ in 新事 if b.名 in ('buy', 'sell', 'spend') or b.名 in 流)) or any((o == Z.單數(b[1]) or o == Z.單數(b[2] if len(b) > 2 and (not isinstance(b[2], 呼)) else '') for b, _ in 新事 if len(b) > 1 and (not isinstance(b[1], 呼)) and (b is not t)))
            if not 連上:
                raise 拒(f'問句改所求：有一行別人的數跟所求沒連線（{Z._印(t)[:50]}）')
    新問 = f'ask(have({主}, {U}, ?, left)){Q尾}'
    新行 = [Z._印(t) + 尾 for t, 尾 in 新事] + [f'have({w}, {U}, 1, -). 出處（無）' for w in sorted(子類物)] + [新問]
    r = H.答(新行)
    if r.get('status') != 'ok' and '引用' in str(r.get('reason', '')):
        try:
            l2, _ = M.展開(新行)
            if l2 != 新行:
                r2 = H.答(l2)
                if r2.get('status') == 'ok':
                    r = dict(r2, 中間量='先展開')
        except M.拒:
            pass
    if r.get('status') != 'ok':
        raise 拒('問句改所求後仍拒：' + str(r.get('reason', ''))[:80])
    return dict(r, 問句說法=f'剩下：{說}', 改所求=f'have({主}, {U}, ?, left)（原時點 {時舊}）')

def _切行(s):
    t = Z._切(s)
    if not isinstance(t, 呼):
        raise 拒('問句改所求：改寫的行切不開')
    return t
