# -*- coding: utf-8 -*-
import collections, itertools, json, random, re, sys, time
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
A方向 = HERE.parent
MOD = A方向.parent.parent
for p in (A方向 / '閱讀測驗v1', A方向, MOD, MOD / '資訊句', MOD / '讀題整合研究', MOD / '句法讀題'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
_argv, sys.argv = (sys.argv, sys.argv[:1] + ['只快取'])
import 逐句閱讀測驗 as V
sys.argv = _argv
C, T, P, 守門 = (V.C, V.T, V.P, V.守門)
import 解析 as J
import 考v2_程式讀題 as K2
import 逐句多路 as M
from 分層 import 轉換層 as CV
表 = json.loads((HERE / '歧義表.json').read_text(encoding='utf-8'))
類名 = {c['id']: c for c in 表['類']}
開類 = {c['id'] for c in 表['類'] if 表.get('領域開關', {}).get(c.get('領域', '數學應用題'), False)}
上限組合, 可疑句上限 = (64, 3)
前 = int(sys.argv[sys.argv.index('--前') + 1]) if '--前' in sys.argv else None
SEED = 20261129
_轉手 = '\\b(give|gave|gives|giving|get|gets|got|receive[sd]?|lend|lent|donate[sd]?|sell|sells|sold|pass(?:es|ed)?|send|sent|hand(?:s|ed)?)\\b'
_時點 = '\\b(initially|at first|start(?:s|ed)?|began|begin|now|left|remain(?:s|ed|ing)?|after|before|then|end|still|originally)\\b'
_動詞 = '\\b(spend|spends|spent|pay|pays|paid|buy|buys|bought|lose|loses|lost|eat|eats|ate|use|uses|used|sell|sells|sold|earn|earns|earned|get|gets|got|find|finds|found|gain|gains|gained|save|saves|saved|make|makes|made|pick|picks|picked|add|adds|added|remove[sd]?|take|takes|took|break|breaks|broke|collect(?:s|ed)?|win|wins|won|donate[sd]?)\\b'
_數詞 = {'twice': 2, 'double': 2, 'triple': 3, 'thrice': 3, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}

def _vs(v):
    return V._vs(F(v))

def 主體(上文, 句):
    本 = V.名字們('', 句)
    前文 = V.名字們(上文, '')
    代首 = re.match('\\s*(he|she|they|it|his|her|their)\\b', 句, flags=re.I)
    大 = [w for w in 本 if w[:1].isupper()]
    主 = (大[0] if 大 else 前文[-1] if 代首 and 前文 else 本[0] if 本 else 前文[-1] if 前文 else 'it').lower()
    return (主, [w.lower() for w in 大 + 前文 if w.lower() != 主])

def 貨名(句, 數們):
    m = re.search('\\b(?:buy|buys|bought|cost|costs|sells?|sold|for)\\s+(?:a|an|\\d+|one|two|three|some|the|each)?\\s*([a-z]+)', 句.lower())
    if m and m.group(1) not in V._停:
        return re.sub('s$', '', m.group(1))
    for x in 數們:
        if not x['錢'] and x['物'] not in ('amount',):
            return x['物']
    return 'item'
_期詞 = {'a': 1, 'an': 1, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'twelve': 12, 'fifteen': 15, 'twenty': 20, 'thirty': 30}
_換 = {('week', 'day'): 7, ('weekend', 'day'): 2, ('month', 'day'): 30, ('year', 'day'): 365, ('year', 'week'): 52, ('year', 'month'): 12, ('day', 'hour'): 24, ('hour', 'minute'): 60, ('week', 'hour'): 168, ('month', 'week'): 4, ('minute', 'second'): 60, ('day', 'morning'): 1, ('day', 'night'): 1, ('week', 'morning'): 7, ('week', 'night'): 7, ('week', 'evening'): 7, ('day', 'evening'): 1, ('day', 'afternoon'): 1, ('week', 'afternoon'): 7}

def 期間次數(全文, 句, 每):
    out = []
    t = 全文.lower()
    for m in re.finditer('\\b(\\d+|a|an|one|two|three|four|five|six|seven|eight|nine|ten|twelve|fifteen|twenty|thirty)\\s+(day|week|weekend|month|year|hour|minute)s?\\b', t):
        n = int(m.group(1)) if m.group(1).isdigit() else _期詞[m.group(1)]
        u = m.group(2)
        前字 = t[max(0, m.start() - 8):m.start()]
        if re.search('(every|each|per)\\s*$', 前字) or (m.group(1) in ('a', 'an') and re.search('\\d[^.]{0,30}$', t[max(0, m.start() - 30):m.start()]) and (u == 每)):
            continue
        if u == 每:
            K = n
        elif (u, 每) in _換:
            K = n * _換[u, 每]
        else:
            continue
        if K > 1 and K not in out:
            out.append(K)
    return out[:2]

def 候選(上文, 句, 全文=''):
    數們 = V.抽數(句)
    if not 數們:
        return ([], [])
    預設 = V.寬鬆讀(上文, 句)
    主, 他們 = 主體(上文, 句)
    乙 = 他們[0] if 他們 else None
    s = 句.lower()
    每 = V.每單位(句)
    貨 = 貨名(句, 數們)
    out = []
    for i, x in enumerate(數們):
        v = _vs(x['值'])
        物 = x['物']
        預 = 預設[i] if i < len(預設) else ''
        後 = 句[x['起'] + len(x['字']):].lower()
        塊每 = V.鎖定每(句, x)
        分母 = 塊每 or 每 or (re.match('\\s*(?:[a-z\\-]+\\s+){0,3}?(?:per|each|every|an?)\\s+([a-z]+)', 後) or [None, None])[1]
        if 分母 and (not x['百']):
            分母 = re.sub('s$', '', 分母)
            for 名, l in (('存量', f'have({主}, {物}, {v}, -)'), ('速率', f'rate({主}, {物}, {v}, {分母})')):
                out.append((i, '每時', 名, l))
            for K in 期間次數(全文 or 句, 句, 分母):
                out.append((i, '每時', f'重複×{K}', f'change({主}, {物}, mul({v}, {K}))'))
        if x['錢'] and (len(數們) > 1 or re.search('\\b(each|apiece|a piece|cost|costs|buy|buys|bought|per)\\b', s)):
            for 名, l in (('總價', f'have({主}, dollar, {v}, -)'), ('單價', f'price({貨}, dollar, {v}, each)'), ('花掉', f"change({主}, dollar, {_vs(-x['值'])})")):
                out.append((i, '單價', 名, l))
        if 乙 and re.match('\\s*times\\s+(more|as many|as much|larger|bigger|longer|older)', 後):
            n1 = _vs(x['值'] + 1)
            out.append((i, '倍數', '×N', f"have({主}, {(物 if 物 != 'time' else 'amount')}, mul({v}, have({乙}, {物}, ?, -)), -)"))
            if 'more' in 後[:20]:
                out.append((i, '倍數', '×(N+1)', f'have({主}, {物}, mul({n1}, have({乙}, {物}, ?, -)), -)'))
        if 乙 and re.match('\\s*(?:[a-z\\-]+\\s+){0,3}?(more|less|fewer)\\b.*\\bthan\\b', 後):
            for 名, l in (('加', f'have({主}, {物}, add(have({乙}, {物}, ?, -), {v}), -)'), ('減', f'have({主}, {物}, sub(have({乙}, {物}, ?, -), {v}), -)')):
                out.append((i, '多少於', 名, l))
        if 乙 and re.search(_轉手, s):
            for 名, l in (('主→乙', f'give({主}, {乙}, {物}, {v})'), ('乙→主', f'give({乙}, {主}, {物}, {v})')):
                out.append((i, '轉手', 名, l))
        if re.search(_時點, s) and (not x['百']):
            for 名 in ('-', 'start', 'now'):
                out.append((i, '時點', 名, f'have({主}, {物}, {v}, {名})'))
        if re.search(_動詞, s) and (not x['百']):
            for 名, l in (('只當名詞', f'have({主}, {物}, {v}, -)'), ('spend', f"change({主}, dollar, {_vs(-x['值'])})" if x['錢'] else None), ('gain', f'change({主}, {物}, {v})'), ('lose', f"change({主}, {物}, {_vs(-x['值'])})")):
                if l:
                    out.append((i, '動詞', 名, l))
        if x['百']:
            for 名, l in (('部分', f'have({主}, percent {物}, {v}, -)'), ('剩下', f"have({主}, percent {物}, {_vs(1 - x['值'])}, -)")):
                out.append((i, '百分比', 名, l))
    seen, uniq = (set(), [])
    for c in out:
        i, 類, 名, l = c
        if 類 not in 開類:
            continue
        if (i, l) in seen or (i < len(預設) and l == 預設[i]):
            continue
        seen.add((i, l))
        uniq.append(c)
    群 = collections.defaultdict(list)
    for i, 類, 名, l in uniq:
        if not 名.startswith('重複'):
            群[類, 名].append((i, l))
    for (類, 名), il in 群.items():
        il = list(dict(((i, l) for i, l in il)).items())
        if len(il) >= 2:
            uniq.append((-1, 類, f'整句{名}', il))
        if len(il) >= 3:
            uniq.append((-1, 類, f'除首整句{名}', il[1:]))
    return (預設, uniq)

def _錢單位(l):
    return re.sub('\\bdollars?\\b', 'usd', l)

def 解題(prog, 句行, ask, sents, 開):
    lines = list(prog)
    已 = {int(m) for l in prog for m in re.findall('#(\\d+)\\s*$', l)}
    for n, ls in sorted(句行.items()):
        if n in 已:
            continue
        ls = [_錢單位(x) for x in ls]
        try:
            tr = T.翻([f'{x}. "{sents[n - 1]}" #{n}' for x in ls])
        except Exception:
            tr = [f'{x}. "{sents[n - 1]}" #{n}' for x in ls]
        lines += tr
    a0 = ask if str(ask).startswith('ask(') else f'ask({ask})'
    lines.append(f'{a0}. "{sents[-1]}" #{len(sents)}')
    try:
        a = CV.答(J.parse(lines), 開=開)
        return (a.get('status'), a.get('value'))
    except Exception as e:
        return ('crash', None)

def 對(st, v, g):
    return K2.judge('ok' if st == 'ok' else 'refused', v, g) == '對'

def 讀(q):
    try:
        r = K2.主線(q)
        st, v = (r.get('status'), r.get('value'))
    except Exception:
        st, v = ('crash', None)
    try:
        rr = M.讀(q)
    except Exception:
        rr = {'逐句': [], 'lines': [], 'ask': None}
    沒讀 = [row['句號'] for row in rr.get('逐句') or [] if row.get('判') == '沒讀出']
    sents = P.sentences(q)
    if sents and len(sents) not in 沒讀 and V.抽數(sents[-1]):
        有 = ' '.join(rr.get('lines') or [])
        if not any((re.search('#%d\\b' % len(sents), l) for l in rr.get('lines') or [])):
            沒讀 = 沒讀 + [len(sents)]
    return ((st, v), list(rr.get('lines') or []), rr.get('ask'), 沒讀)

def 所求候選(sents, 程式ask):
    out = []
    if 程式ask:
        out.append(('程式讀的', 程式ask))
    if not sents:
        return out
    qs = [x for x in sents if '?' in x] or sents[-1:]
    問 = qs[-1]
    s = 問.lower()
    m = re.search('\\bhow\\s+(?:many|much)\\s+(?:more\\s+|less\\s+|fewer\\s+)?([a-z][a-z\\-]*)', s)
    物 = None
    if m:
        w = m.group(1)
        if w in ('money', 'does', 'did', 'will', 'do', 'is', 'was', 'would', 'can', 'has', 'have', 'had', 'are', 'in', 'of'):
            物 = 'usd' if w == 'money' or re.search('\\b(money|cost|pay|spend|spent|earn|make|save|dollars?|\\$)\\b', s) else None
        else:
            物 = re.sub('(?<!s)s$', '', w)
    elif re.search('\\bhow much\\b|\\bwhat (?:is|was) the (?:total )?(?:cost|price)\\b', s):
        物 = 'usd'
    if not 物:
        return out
    主, _ = 主體(' '.join(sents[:-1]), 問)
    for 誰 in dict.fromkeys([主, '-']):
        for 時 in ('now', '-'):
            a = f'have({誰}, {物}, ?, {時})'
            if all((a != x for _, x in out)):
                out.append((f'所求:{誰}/{物}/{時}', a))
    return out[:5]

def 組合們(句候, 上限):
    keys = sorted(句候)
    pick = keys
    tot = 1
    for k in keys:
        tot *= 1 + len(句候[k][1])
    if tot > 上限:
        pick = sorted(keys, key=lambda k: -len(句候[k][1]))[:可疑句上限]
    opts = []
    for k in pick:
        opts.append([None] + list(range(len(句候[k][1]))))
    out = []
    for combo in itertools.product(*opts):
        out.append(dict(zip(pick, combo)))
        if len(out) >= 上限:
            break
    return out

def 句行(句候, 選):
    out = {}
    for n, (預設, cands) in 句候.items():
        ls = list(預設)
        c = 選.get(n)
        if c is not None:
            i, 類, 名, l = cands[c]
            for j, lj in l if i == -1 else [(i, l)]:
                if j < len(ls):
                    ls[j] = lj
                else:
                    ls.append(lj)
        out[n] = ls
    return out
_HELP = Path(__file__).resolve().parents[3] / '補積木小助手'
sys.path.insert(0, str(_HELP))
import 補積木小助手 as H

def 卡骨架(卡):
    a = next((l for l in 卡 if l.lstrip().startswith('ask(')), None)
    if not a:
        return None
    try:
        t = H.剖析(H.主式(a))
        body = t[1][0]
    except Exception:
        return None
    if body[0] not in H.算:
        return {'骨架': '（ask 沒算法）', '層': '句型', '缺的組合': [], '積木': '（所求直接問量；是事實沒接上）', '世界元件': '—', '說明': '正版卡 ask 沒寫算法，事實全對時所求仍接不上＝所求寫法不同', '建議介面': '所求候選', '卡ask': H.主式(a)}
    sk = H.骨架(body)
    層, 元件, 積木, 說明, 介面 = H.判層(sk)
    缺 = []
    try:
        H.化簡(H.剖析(H.原文(body)), 缺)
    except Exception:
        pass
    return {'骨架': sk, '層': 層, '世界元件': 元件, '積木': 積木, '說明': 說明, '建議介面': 介面, '缺的組合': sorted(set(缺)), '卡ask': H.主式(a)}

def 卡事實接得上(卡, 問候, sents, 開, g):
    facts = [l for l in 卡 if not l.lstrip().startswith('ask(')]
    try:
        base = T.翻(facts)
    except Exception:
        base = facts
    ok = []
    for j, (_, a) in enumerate(問候):
        a0 = a if str(a).startswith('ask(') else f'ask({a})'
        try:
            r = CV.答(J.parse(base + [f'''{a0}. "{(sents[-1] if sents else '')}" #{len(sents)}''']), 開=開)
        except Exception:
            continue
        if 對(r.get('status'), r.get('value'), g):
            ok.append(j)
    return ok
_展開快取 = {}

def 展開(q):
    if q not in _展開快取:
        _展開快取[q] = _展開(q)
        if len(_展開快取) > 64:
            _展開快取.pop(next(iter(_展開快取)))
    return _展開快取[q]

def _展開(q):
    (st0, v0), prog, ask, 沒讀 = 讀(q)
    sents = P.sentences(q)
    問候 = 所求候選(sents, ask)
    句候 = {}
    for n in 沒讀:
        if 1 <= n <= len(sents):
            預, cs = 候選(' '.join(sents[:n - 1]), sents[n - 1], q)
            if 預 or cs:
                句候[n] = (預, cs)
    return ((st0, v0), prog, ask, 問候, 句候, sents)

def 跑組合(prog, 問候, 句候, sents, g, 開, 上限=上限組合):
    每問 = max(1, 上限 // max(1, len(問候)))
    組 = 組合們(句候, 每問) if 句候 else [{}]
    中, 數 = ([], 0)
    for ai in range(len(問候)):
        for 選 in 組:
            數 += 1
            st, v = 解題(prog, 句行(句候, 選), 問候[ai][1], sents, 開)
            if 對(st, v, g):
                中.append({0: ai, **選})
    return (數, 中)

def 診一題(q, g, 開, 卡=None):
    (st0, v0), prog, ask, 問候, 句候, sents = 展開(q)
    基 = K2.judge('ok' if st0 == 'ok' else 'refused', v0, g)
    rec = {'程式': 基, '所求候選': [a for _, a in 問候]}
    ctx = {'sents': sents, '句候': 句候, 'prog': prog, 'ask': ask, '問候': 問候}
    if 基 == '對':
        return (rec, ctx)
    if not 問候:
        rec['類'] = '問句讀不出'
        return (rec, ctx)
    if not 句候 and ask is not None:
        rec['類'] = '沒有可列候選的句子'
        return (rec, ctx)
    有程式問 = ask is not None
    if 卡:
        接 = 卡事實接得上(卡, 問候, sents, 開, g)
        rec['卡事實接得上的所求'] = [問候[j][1] for j in 接]
        ctx['接'] = 接
        if not 接:
            rec['類'] = '缺算法積木'
            rec['卡骨架'] = 卡骨架(卡)
            return (rec, ctx)
    數, 中 = 跑組合(prog, 問候, 句候, sents, g, 開)
    rec['組合數'] = 數
    rec['算對組合數'] = len(中)
    if not 中:
        rec['類'] = '歧義表不夠'
        rec['句'] = {n: sents[n - 1] for n in 句候}
        return (rec, ctx)

    def 預設的(選):
        return all((c is None for k, c in 選.items() if k != 0)) and (選[0] == 0 and 有程式問)
    if any((預設的(選) for 選 in 中)):
        rec['類'] = '寬鬆讀就對'
        rec['算對組合'] = [{str(k): v for k, v in 選.items()} for 選 in 中[:4]]
        if len(中) == 1:
            return (rec, ctx)
    定, 要問 = ({}, {})
    for n in [0] + sorted(句候):
        cs = {選.get(n) for 選 in 中}
        if len(cs) == 1:
            c = next(iter(cs))
            if n == 0:
                if not (c == 0 and 有程式問):
                    定[0] = c
            elif c is not None:
                定[n] = c
        else:
            要問[n] = sorted(cs, key=lambda x: -1 if x is None else x)
    if rec.get('類') == '寬鬆讀就對' and (not 定):
        return (rec, ctx)
    rec['類'] = '自己發現' if 定 and (not 要問) or len(中) == 1 else '需要問'
    格數 = len({(n, c[0]) for n, (_, cs) in 句候.items() for c in cs}) + (1 if len(問候) > 1 or not 有程式問 else 0)
    rec['沒把握格數'] = 格數
    if rec['類'] == '自己發現' and 格數 > 1:
        rec['類'] = '多處—需要問'
    rec['定'] = {}
    for n, c in 定.items():
        if n == 0:
            rec['定問'] = {'選': 問候[c][0], '行': 問候[c][1], '句': sents[-1]}
            continue
        i, 類, 名, l = 句候[n][1][c]
        rec['定'][str(n)] = {'候選序': c, '數序': i, '類': 類, '選': 名, '行': l if isinstance(l, str) else '；'.join((x for _, x in l)), '句': sents[n - 1]}
    rec['要問'] = {}
    for n, cs in 要問.items():
        if n == 0:
            rec['要問']['所求'] = {'句': sents[-1], '候選': [問候[c][1] for c in cs]}
            continue
        rec['要問'][str(n)] = {'句': sents[n - 1], '候選': ['預設' if c is None else f'{句候[n][1][c][1]}:{句候[n][1][c][2]}' for c in cs]}
    rec['中'] = [{str(k): v for k, v in 選.items()} for 選 in 中[:8]]
    return (rec, ctx)
_常值 = {7, 12, 24, 60, 52, 100, 365, 30, 10, 1000, 16, 4, 3}

def 回推(lines, 標答, 開):
    try:
        g = F(str(標答).replace(',', ''))
    except Exception:
        return []
    out = []
    for idx, l in enumerate(lines):
        body = l.strip()
        try:
            k = J._body_end(body)
        except Exception:
            continue
        head, tail = (body[:k], body[k:])
        if head.lstrip().startswith('ask('):
            continue
        m = re.match('^\\s*(\\w+)\\((.*)\\)\\s*$', head)
        if not m or '(' in m.group(2):
            continue
        args = [a.strip() for a in m.group(2).split(',')]
        unk = [i for i, a in enumerate(args) if a in ('?', 'x', '？')]
        if len(unk) != 1:
            continue

        def run(X):
            a2 = list(args)
            a2[unk[0]] = _vs(X)
            ls = list(lines)
            ls[idx] = f"{m.group(1)}({', '.join(a2)}){tail}"
            try:
                r = CV.答(J.parse(ls), 開=開)
            except Exception:
                return None
            if r.get('status') != 'ok':
                return None
            try:
                return F(str(r['value']))
            except Exception:
                return None
        ys = [run(F(x)) for x in (13, 17, 29)]
        rec = {'行': l, '格': unk[0]}
        if None in ys:
            out.append({**rec, '結果': '回推不了（代值後程式腦算不出）'})
            continue
        a1, a2_ = ((ys[1] - ys[0]) / 4, (ys[2] - ys[1]) / 12)
        if a1 != a2_:
            out.append({**rec, '結果': '回推不了（不是一次式）'})
            continue
        if a1 == 0:
            out.append({**rec, '結果': '回推不了（答案跟這格無關）'})
            continue
        X = F(13) + (g - ys[0]) / a1
        if X <= 0 or X.denominator not in (1, 2, 3, 4, 5, 10, 100):
            out.append({**rec, '值': _vs(X), '結果': '回推不了（解不合理：非正或分母怪）'})
            continue
        if run(X) != g:
            out.append({**rec, '值': _vs(X), '結果': '回推不了（代回去驗算不合）'})
            continue
        out.append({**rec, '值': _vs(X), '結果': '唯一解'})
    return out

def 回推出處(q, 值):
    try:
        v = F(值)
    except Exception:
        return '不明'
    t = q.lower().replace(',', '')
    if v.denominator == 1 and re.search('(?<![\\d.])' + str(v.numerator) + '(?![\\d])', t):
        return '題文有這個數'
    for w, n in list(_數詞.items()) + [('dozen', 12), ('half', F(1, 2)), ('quarter', F(1, 4))]:
        if F(n) == v and re.search('\\b' + w + '\\b', t):
            return '題文有數字詞'
    if v.denominator == 1 and v.numerator in _常值:
        return '常識常數'
    return '題文沒有（推論出來的）'

def 回推格行(q, 問選, n, li, ai):
    (st0, v0), prog, ask, 問候, 句候, sents = 展開(q)
    hit = [a for 名, a in 問候 if 名 == 問選]
    if not hit or n not in 句候:
        return None
    lines = list(prog)
    for m, ls in sorted(句行(句候, {}).items()):
        tr = []
        for x in ls:
            x = _錢單位(x)
            try:
                tr += T.翻([f'{x}. "{sents[m - 1]}" #{m}'])
            except Exception:
                tr.append(f'{x}. "{sents[m - 1]}" #{m}')
        if m == n:
            if li >= len(tr):
                return None
            body = tr[li]
            k = J._body_end(body)
            mm = re.match('^\\s*(\\w+)\\((.*)\\)\\s*$', body[:k])
            if not mm or '(' in mm.group(2):
                return None
            args = [a.strip() for a in mm.group(2).split(',')]
            if ai >= len(args):
                return None
            原 = args[ai]
            args[ai] = '?'
            tr[li] = f"{mm.group(1)}({', '.join(args)}){body[k:]}"
        lines += tr
    a0 = hit[0] if str(hit[0]).startswith('ask(') else f'ask({hit[0]})'
    lines.append(f'{a0}. "{sents[-1]}" #{len(sents)}')
    return (lines, 原)

def _是數(a):
    try:
        F(a)
        return True
    except Exception:
        return False

def 回推一題(k, q, g, 卡, rec, ctx, 開, rnd):
    接 = ctx.get('接') or []
    if not 接:
        return []
    問選 = ctx['問候'][接[0]][0]
    out = []
    for n, (預, cs) in ctx['句候'].items():
        for li in range(min(4, len(預) + 2)):
            for ai in range(1, 5):
                r = 回推格行(q, 問選, n, li, ai)
                if not r:
                    continue
                lines, 原 = r
                if not _是數(原):
                    continue
                for x in 回推(lines, g, 開):
                    if x['結果'] != '唯一解' or F(x['值']) == F(原):
                        continue
                    處 = 回推出處(q, x['值'])
                    rec_ = {'句': n, '原句': ctx['sents'][n - 1], '行': x['行'], '原值': 原, '回推值': x['值'], '出處': 處}
                    rec_['換數字'] = 回推換數(q, 卡, 問選, n, li, ai, x['值'], 處, 開, rnd)
                    out.append(rec_)
                    if len(out) >= 3:
                        return out
    return out

def 回推換數(q, 卡, 問選, n, li, ai, 值, 處, 開, rnd):
    非常 = [l for l in 卡 if not C.是常識(l)]
    常 = [l for l in 卡 if C.是常識(l)]
    v = F(值)
    if 處.startswith('題文有'):
        if v.denominator != 1:
            return {'判': '分數不換'}
        tok = str(v.numerator)
        pat = '(?<![\\d.,/\\w])' + tok + '(?![\\d/]|\\.\\d|,\\d)'
        q2 = re.sub(pat, '13', q)
        卡2 = [re.sub(pat, '13', l) for l in 非常]
        期望 = F(13)
    else:
        r = 換數質(q, 非常, rnd)
        if not r:
            return {'判': '沒數可換'}
        q2, 卡2, mp = r
        期望 = v
    try:
        g2 = CV.答(J.parse(T.翻(卡2 + 常)), 開=開)
        gv = F(str(g2['value'])) if g2.get('status') == 'ok' else None
    except Exception:
        gv = None
    if gv is None:
        return {'判': '換後正版卡算不出'}
    r = 回推格行(q2, 問選, n, li, ai)
    if not r:
        return {'判': '換後讀法變了'}
    xs = [x for x in 回推(r[0], str(gv), 開) if x['結果'] == '唯一解']
    if not xs:
        return {'判': '換後回推不了', '新標答': str(gv)}
    ok = F(xs[0]['值']) == 期望
    return {'判': '活' if ok else '死', '新標答': str(gv), '新回推值': xs[0]['值'], '期望': _vs(期望)}

def 推薦位置(類, rec=None, 骨=None, 推=None):
    if 骨 is not None:
        return (骨['層'], f"程式腦積木：{骨['積木']}（骨架 {骨['骨架']}；缺 {'、'.join(骨['缺的組合']) or '—'}）" if 骨['層'] == '因果模擬能力' else f"讀題器改寫成具名概念：{骨['積木']}（骨架 {骨['骨架']}）")
    if 推 is not None:
        if 推['出處'].startswith('題文有'):
            return ('句型', f"句型（說法→動作）：第 {推['句']} 句那格該填題文的 {推['回推值']}，歧義表.json 加一種讀法")
        if 推['出處'] == '常識常數':
            return ('知識庫', f"知識庫（常識值）：換算.json／概念庫 加常數 {推['回推值']}")
        return ('因果模擬能力', f"程式腦積木：{推['回推值']} 要從別的量推出來（新積木或組合）")
    return ('句型', f'歧義表.json 類「{類}」→ 概念庫（說法→動作）')

def 自報(n, d):
    句 = d['句']
    片 = 句 if len(句) <= 60 else 句[:57] + '…'
    c = 類名[d['類']]
    return f"第 {n} 句「{片}」要讀成「{d['選']}」（{d['行']}）；我缺「{c['缺口說法']}」。"

def main():
    t0 = time.time()
    Q, G = C.官方()
    R, 來, 寫 = C.卡們()
    開 = CV.全功能
    ids = [k for k in sorted(R, key=lambda k: int(k.split('-')[1])) if 守門.可用(k, Q.get(k))]
    if 前:
        ids = ids[:前]
    逐, 上下 = ({}, {})
    for j, k in enumerate(ids, 1):
        rec, ctx = 診一題(Q[k], G.get(k), 開, R[k])
        逐[k] = rec
        上下[k] = ctx
        if j % 50 == 0:
            print(f'診 {j}/{len(ids)} {time.time() - t0:.0f}s', collections.Counter((r.get('類', r['程式']) for r in 逐.values())), flush=True)
    類計 = collections.defaultdict(lambda: collections.Counter())
    類例 = collections.defaultdict(list)
    for k, rec in 逐.items():
        if not rec.get('定'):
            continue
        sents = 上下[k]['sents']
        by = collections.defaultdict(list)
        for raw in R[k]:
            if C.是常識(raw) or raw.lstrip().startswith('ask('):
                continue
            i = C.對句(raw, sents, 寫.get(k))
            if i:
                by[i].append(raw)
        for n, d in rec['定'].items():
            n = int(n)
            gold = C.解(T.翻(by[n])) if by.get(n) else []
            if not gold:
                d['比正版卡'] = '正版卡沒這句'
            else:
                ls = 句行(上下[k]['句候'], {n: d['候選序']})[n]
                hit = V.判(ls, gold)
                ok1 = False
                try:
                    ours = C.解(T.翻(d['行'].split('；')))
                    pool = [C.摘(o) for o in gold]
                    for o in ours:
                        p = C.摘(o)
                        if any((q['概'] == p['概'] and q['數'] == p['數'] for q in pool)):
                            ok1 = True
                except Exception:
                    pass
                d['比正版卡'] = '真發現' if hit == '對' or ok1 else '湊巧'
                d['整句判'] = hit
            d['自報'] = 自報(n, d)
            d['單格'] = rec['類'] == '自己發現'
            類計[d['類']][d['比正版卡']] += 1
            if d['單格']:
                類計[d['類']]['單格' + d['比正版卡']] += 1
            類計[d['類']]['題'] += 0
            if len(類例[d['類']]) < 3:
                類例[d['類']].append({'題': k, '自報': d['自報'], '比正版卡': d['比正版卡']})
    題數類 = collections.defaultdict(set)
    for k, rec in 逐.items():
        for d in (rec.get('定') or {}).values():
            題數類[d['類']].add(k)
    rnd = random.Random(SEED)
    存活 = collections.defaultdict(lambda: collections.Counter())
    換例 = {}
    for 類, ks in sorted(題數類.items()):
        ks = sorted(ks, key=lambda k: (0 if any((d['類'] == 類 and d.get('比正版卡') == '真發現' for d in 逐[k]['定'].values())) else 1, k))
        for k in ks[:5]:
            res = 換數字一題(k, Q[k], R[k], 寫.get(k), 逐[k], 類, rnd, 開)
            存活[類][res['判']] += 1
            換例.setdefault(類, []).append({'題': k, **res})
    推們 = {}
    for k, rec in 逐.items():
        if rec.get('類') == '歧義表不夠' and 上下[k].get('接'):
            r = 回推一題(k, Q[k], G.get(k), R[k], rec, 上下[k], 開, rnd)
            rec['回推'] = r or '回推不了'
            if r:
                推們[k] = r
    總 = collections.Counter((r.get('類', '程式' + r['程式']) for r in 逐.values()))
    缺口 = []
    for 類, c in sorted(類計.items(), key=lambda x: -len(題數類[x[0]])):
        n真, n湊 = (c['真發現'], c['湊巧'])
        率 = n真 / (n真 + n湊) if n真 + n湊 else None
        活 = 存活[類]
        活率 = 活['對'] / sum(活.values()) if sum(活.values()) else None
        缺口.append({'類': 類, '名稱': 類名[類]['名稱'], '題數': len(題數類[類]), '句數': n真 + n湊 + c['正版卡沒這句'], '真發現': n真, '湊巧': n湊, '正版卡沒這句': c['正版卡沒這句'], '真發現率': None if 率 is None else round(率, 3), '換數字': dict(活), '換數字存活率': None if 活率 is None else round(活率, 3), '單格真發現': c['單格真發現'], '單格湊巧': c['單格湊巧'], '可升規則': bool(c['單格真發現'] >= 3 and c['單格真發現'] / max(1, c['單格真發現'] + c['單格湊巧']) >= 0.9 and (活率 is not None) and (活率 >= 0.8)), '例': 類例[類], '換數字例': 換例.get(類, [])[:2]})
    要問句 = collections.Counter()
    for rec in 逐.values():
        for d in (rec.get('要問') or {}).values():
            for c in d['候選']:
                要問句[c.split(':')[0]] += 1
    不夠例 = [{'題': k, '句': r['句']} for k, r in 逐.items() if r.get('類') == '歧義表不夠'][:30]
    out = {'作者': 'Claude子代理-自診缺口', '時間': time.strftime('%Y-%m-%d %H:%M'), '題數': len(ids), '秒': round(time.time() - t0), '說明': '程式讀＋寬鬆讀，沒把握的句子照 歧義表.json 列候選，交 分層 全功能 驗算；批次2 排除、過範圍守門；不叫模型', '分類': dict(總), '缺口': 缺口, '需要問_候選類分布': dict(要問句), '歧義表不夠_例': 不夠例, '逐題': 逐}
    (HERE / 'result.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    報 = {'說明': '程式自己說缺什麼（給標答驗算後）。可升規則＝≥3 題、真發現率 ≥90%、換數字存活率 ≥80%；這版只標不改規則。', '缺口': [{k: v for k, v in g.items() if k != '換數字例'} for g in 缺口], '每題自報': {k: [d['自報'] + f"（{d.get('比正版卡')}）" for d in r['定'].values()] for k, r in 逐.items() if r.get('定')}}
    (HERE / '缺口自報.json').write_text(json.dumps(報, ensure_ascii=False, indent=1), encoding='utf-8')
    寫審與報告(逐, 上下, 缺口, 推們, 總, ids, Q, G)
    print('分類', dict(總))
    for g in 缺口:
        print(g['類'], '題', g['題數'], '真', g['真發現'], '湊', g['湊巧'], '率', g['真發現率'], '換數', g['換數字'], '可升', g['可升規則'])
    print('秒', round(time.time() - t0))

def 寫審與報告(逐, 上下, 缺口, 推們, 總, ids, Q, G):
    審 = []
    骨群 = collections.defaultdict(list)
    for k, rec in 逐.items():
        if rec.get('類') == '缺算法積木' and rec.get('卡骨架'):
            骨群[rec['卡骨架']['骨架']].append(k)
    for sk, ks in sorted(骨群.items(), key=lambda x: -len(x[1])):
        骨 = 逐[ks[0]]['卡骨架']
        層, 位 = 推薦位置(None, 骨=骨)
        審.append({'骨架': sk, '題數': len(ks), '層': 層, '世界元件': 骨.get('世界元件'), '積木': 骨.get('積木'), '說明': 骨.get('說明'), '建議介面': 骨.get('建議介面'), '例': [{'題': k, 'ask': 逐[k]['卡骨架'].get('卡ask'), '問句': 上下[k]['sents'][-1] if 上下[k]['sents'] else '', '值': G.get(k)} for k in ks[:2]], '反例候選': [], '來源': '自診', '推薦位置': 位, '讀法候選': {'所求': 逐[ks[0]].get('所求候選')}, '標答驗算': f"正版卡事實全對＋我讀的所求（{len(逐[ks[0]].get('所求候選') or [])} 種寫法）都算不出標答 → 缺的是算法，不是讀法", '回推': None, '自報缺口': f'我讀得懂事實也沒用：問句要的是「{sk}」這種算法，我沒有這塊積木（{len(ks)} 題）。', '理由': '卡事實＋程式所求接不上，換成正版卡 ask 就對', '狀態': '待審'})
    for g in 缺口:
        例 = [{**e, '問句': e['自報'], 'ask': '—', '值': G.get(e['題'])} for e in g['例'][:2]]
        層, 位 = 推薦位置(g['類'])
        審.append({'骨架': f"讀法：{g['名稱']}", '題數': g['題數'], '層': 層, '世界元件': 類名[g['類']].get('G1對應') or '—', '積木': '—', '說明': 類名[g['類']].get('缺口說法'), '建議介面': '歧義表.json → 概念庫', '例': 例, '反例候選': [], '來源': '自診', '推薦位置': 位, '讀法候選': [c['名'] if isinstance(c, dict) and '名' in c else c for c in 類名[g['類']].get('候選', [])], '標答驗算': {'真發現': g['真發現'], '湊巧': g['湊巧'], '單格真發現': g['單格真發現'], '換數字': g['換數字']}, '回推': None, '自報缺口': 例[0]['自報'] if 例 else '', '可升規則': g['可升規則'], '理由': '給標答驗算後，展開候選只有這種讀法算對', '狀態': '待審'})
    for k, rs in 推們.items():
        for r in rs:
            層, 位 = 推薦位置(None, 推=r)
            活 = r['換數字'].get('判') == '活'
            審.append({'骨架': f"回推：第 {r['句']} 句那格 {r['原值']}→{r['回推值']}", '題數': 1, '層': 層, '世界元件': '—', '積木': '—', '說明': f"出處：{r['出處']}", '建議介面': '—', '例': [{'題': k, '問句': r['原句'], 'ask': r['行'], '值': G.get(k)}], '反例候選': [], '來源': '自診', '推薦位置': 位, '讀法候選': None, '標答驗算': '代 13／17／29 探針，一次式反解，代回驗算', '回推': {'行': r['行'], '原值': r['原值'], '回推值': r['回推值'], '換數字': r['換數字']}, '自報缺口': f"第 {r['句']} 句我讀成 {r['原值']}，答案要它是 {r['回推值']}（{r['出處']}）。" + ('換數字也成立。' if 活 else '換數字沒過，先別信。'), '理由': 'Gemini 22:39 分流：' + ('題文有→換 13 回推跟著變' if r['出處'].startswith('題文有') else '題文沒有→換其他數回推不變'), '狀態': '待審' if 活 else '待審（換數字沒過）'})
    with open(HERE / '待審.jsonl', 'w', encoding='utf-8') as f:
        for x in 審:
            f.write(json.dumps(x, ensure_ascii=False, default=str) + '\n')
    逐題 = []
    for k in ids:
        rec, ctx = (逐[k], 上下[k])
        句們 = []
        for n, (預, cs) in sorted((ctx.get('句候') or {}).items()):
            填 = (rec.get('定') or {}).get(str(n))
            句們.append({'句': n, '原句': ctx['sents'][n - 1], '讀成': 預, '候選數': len(cs), '填': 填 and {'類': 填['類'], '選': 填['選'], '行': 填['行']}})
        結局 = '對' if rec['程式'] == '對' else '補對' if rec.get('類') in ('自己發現', '多處—需要問', '需要問', '寬鬆讀就對') else '拒'
        逐題.append({'題': k, '程式': rec['程式'], '類': rec.get('類', '程式對'), '結局': 結局, '所求': rec.get('所求候選', [])[:1], '卡骨架': (rec.get('卡骨架') or {}).get('骨架'), '句': 句們})
    層計 = collections.Counter((x['層'] for x in 審))
    rep = {'題數': len(ids), '分類': dict(總), '補上': sum((1 for x in 逐題 if x['結局'] == '補對')), '缺口類': {g['名稱']: g['題數'] for g in 缺口}, '缺算法骨架前10': [(sk, len(ks)) for sk, ks in sorted(骨群.items(), key=lambda x: -len(x[1]))[:10]], '回推': {'試': sum((1 for r in 逐.values() if '回推' in r)), '唯一解題': len(推們), '換數字活': sum((1 for rs in 推們.values() for r in rs if r['換數字'].get('判') == '活'))}, '待審張數': len(審), '待審分層': dict(層計), '逐題': 逐題}
    (HERE / '掃描報告.json').write_text(json.dumps(rep, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    L = ['# 自診缺口 掃描報告（自診.py，Claude子代理-自診缺口）', '', f'範圍：正版卡 dev {len(ids)} 題（批次2 排除、過範圍守門）。不叫模型。', '', '| 項目 | 數 |', '|---|---:|']
    for a, b in sorted(總.items(), key=lambda x: -x[1]):
        L.append(f'| {a} | {b} |')
    L += [f"| 補上（候選展開後算對） | {rep['補上']} |", f'| 回推唯一解題 | {len(推們)} |', f'| 待審卡 | {len(審)}（{dict(層計)}） |', '', '## 缺口類（讀法）', '', '| 類 | 題數 |', '|---|---:|'] + [f'| {a} | {b} |' for a, b in rep['缺口類'].items()]
    L += ['', '## 缺算法積木：骨架前 10（卡事實全對、我的所求接不上）', '', '| 骨架 | 題數 |', '|---|---:|'] + [f'| `{a}` | {b} |' for a, b in rep['缺算法骨架前10']]
    L += ['', '## 逐題（前 80）', '']
    for x in 逐題[:80]:
        L.append(f"- **{x['題']}** {x['類']}／{x['結局']}" + (f"；骨架 `{x['卡骨架']}`" if x['卡骨架'] else '') + (f"；所求 `{x['所求'][0]}`" if x['所求'] else ''))
        for y in x['句']:
            L.append(f"  - 第 {y['句']} 句「{y['原句'][:90]}」→ {'；'.join(y['讀成'])[:140]}" + (f" ⇒ 填 {y['填']['類']}:{y['填']['選']}" if y['填'] else ''))
    (HERE / '掃描報告.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
_質 = [13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97]

def 換數質(s, gold_raw, rnd):
    pat = '(?<![\\d.,/\\w])\\d+(?:,\\d{3})*(?![\\d/]|\\.\\d|,\\d)'
    nums = list(dict.fromkeys(re.findall(pat, s)))
    if not nums:
        return None
    pool = list(_質)
    rnd.shuffle(pool)
    mp = {}
    for n in nums:
        if not pool:
            break
        mp[n] = str(pool.pop())

    def rep(t):
        t = re.sub('(?<![\\d.,/\\w])(\\d+)(?=/100\\b)', lambda m: mp.get(m.group(1), m.group(1)), t)
        return re.sub(pat, lambda m: mp.get(m.group(0), m.group(0)), t)
    return (rep(s), [rep(g) for g in gold_raw], mp)

def 換數字一題(k, q, 卡, 寫k, rec, 類, rnd, 開):
    非常 = [l for l in 卡 if not C.是常識(l)]
    常 = [l for l in 卡 if C.是常識(l)]
    for 試 in range(4):
        r = 換數質(q, 非常, rnd)
        if not r:
            return {'判': '沒數可換'}
        q2, 卡2, mp = r
        try:
            g2 = CV.答(J.parse(T.翻(卡2 + 常)), 開=開)
        except Exception:
            continue
        if g2.get('status') != 'ok':
            continue
        try:
            gv = F(str(g2['value']))
        except Exception:
            continue
        if gv.denominator != 1 or gv < 0:
            continue
        (st0, v0), prog, ask, 問候, 句候, sents = 展開(q2)
        if not 問候:
            return {'判': '換後問句讀不出', '對照': mp}
        ai = 0
        if rec.get('定問'):
            hit = [j for j, (名, _) in enumerate(問候) if 名 == rec['定問']['選']]
            if not hit:
                return {'判': '換後所求候選不見', '對照': mp}
            ai = hit[0]
        選 = {}
        for n, d in rec['定'].items():
            n = int(n)
            if n not in 句候:
                return {'判': '換後那句讀法變了', '對照': mp}
            hit = [ci for ci, c in enumerate(句候[n][1]) if c[0] == d['數序'] and c[1] == d['類'] and (c[2] == d['選'])]
            if not hit:
                return {'判': '換後候選不見', '對照': mp}
            選[n] = hit[0]
        st, v = 解題(prog, 句行(句候, 選), 問候[ai][1], sents, 開)
        return {'判': '對' if 對(st, v, str(gv)) else '拒' if st != 'ok' else '錯', '新標答': str(gv), '值': None if v is None else str(v), '對照': mp}
    return {'判': '換不出合法新題'}
if __name__ == '__main__':
    main()
