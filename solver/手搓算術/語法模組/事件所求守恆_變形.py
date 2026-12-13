# -*- coding: utf-8 -*-
import os
import re
from fractions import Fraction
_關 = ('0', 'false', 'False')

def 開(名=None):
    if os.environ.get('變形守恆', '1') in _關:
        return False
    return 名 is None or os.environ.get('變形守恆_' + 名, '1') not in _關

def _SV():
    import 事件所求守恆 as SV
    return SV

def _身問(q):
    SV = _SV()
    身, 問 = SV._分(q)
    if not 問:
        句 = SV._句們(q)
        if len(句) >= 2 and re.match('(?i)^(?:find|determine|calculate|compute|work out|figure out|what|how)\\b', 句[-1]):
            return (句[:-1], 句[-1])
    return (身, 問)

def _有數(n, 步):
    n = Fraction(n)
    寫 = [str(n.numerator)] if n.denominator == 1 else [f'{float(n):g}', f'{n.numerator}/{n.denominator}']
    return any((re.search('(?<![\\w.])' + re.escape(w) + '(?![\\w])', 步) for w in 寫))
_方式 = [('skateboard(?:ed|s|ing)?|skat(?:e|ed|es|ing)', 'skate'), ('walk(?:ed|s|ing)?|on foot', 'walk'), ('jog(?:ged|s|ging)?', 'jog'), ('r[au]n(?:s|ning)?', 'run'), ('bik(?:e|ed|es|ing)|cycl(?:e|ed|es|ing)|bicycle', 'bike'), ('dr(?:o|i)ve(?:s|n)?|driving|by car', 'drive'), ('sw[ai]m(?:s|ming)?', 'swim'), ('hik(?:e|ed|es|ing)', 'hike')]
_距 = '(?:miles?|kilometers?|km|meters?|blocks|laps|yards|feet)'

def _式(t):
    for p, 名 in _方式:
        if re.search('(?i)\\b(?:' + p + ')\\b', t):
            return 名
    return None

def 回程(q):
    SV = _SV()
    身, 問 = _身問(q)
    if not 問 or not re.search('(?i)\\b' + _距 + '\\b|\\bhow far\\b|\\bdistance\\b', 問):
        return None
    問式 = _式(問)
    if not 問式:
        return None
    去, 回 = ([], [])
    for 句 in 身:
        for 子 in re.split('(?i),\\s*(?:and\\s+)?(?:then\\s+|later\\s+|finally\\s+)?|\\s+and\\s+(?:then\\s+|later\\s+)?|;\\s*', 句):
            數 = re.findall('(?i)(?<![\\w.])(' + SV._數詞 + ') ' + _距 + '\\b', 子)
            if 數:
                if len(數) != 1:
                    return None
                式 = _式(子)
                if not 式:
                    return None
                去.append((式, SV._值(數[0])))
            elif re.search('(?i)\\bback\\b|\\breturn(?:ed|s)? (?:home|to)\\b|\\bway home\\b', 子):
                式 = _式(子)
                if not 式:
                    return None
                回.append(式)
    if len(回) != 1 or not 去 or SV._題數(' '.join(身)).__len__() != len(去):
        return None
    if re.search('(?i)\\bhalf\\b|\\bpart of\\b|\\bsome of\\b', ' '.join(身)):
        return None
    全 = sum((d for _, d in 去))
    v = sum((d for x, d in 去 if x == 問式)) + (全 if 回[0] == 問式 else 0)
    說 = '；'.join((f'{x} {d}' for x, d in 去)) + f'；回程 {回[0]} {全}（＝去程合）；問 {問式} → {v}'
    return (v, f'［變形守恆·回程］{說}')

def 目標進度(q):
    SV = _SV()
    身, 問 = _身問(q)
    if not re.search('(?i)\\bpercent', 問) or not re.search('(?i)\\bgoal\\b', 問 + ' '.join(身)):
        return None
    全 = SV._題數(' '.join(身))
    if len(全) != 2:
        return None
    需 = None
    for 句 in 身:
        m = re.search('(?i)(?<![\\w.])(' + SV._數詞 + ') (?:more|additional|extra|further)\\b[^.]*\\b(?:goal|reach|get (?:him|her|them) to)\\b', 句)
        if m:
            需 = SV._值(m.group(1))
    if 需 is None:
        return None
    有 = list(全)
    有.remove(需) if 需 in 有 else None
    if len(有) != 1 or 有[0] + 需 == 0:
        return None
    v = 有[0] / (有[0] + 需) * 100
    return (v, f'［變形守恆·目標進度］已有 {有[0]}、還要 {需} → 目標 {有[0] + 需}；{有[0]}÷{有[0] + 需}×100＝{v}')
_週 = '(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)s?'
_時 = {'second': 60, 'minute': 60, 'hour': 24, 'day': 7, 'week': 52, 'month': 12, 'year': 1}
_係數 = {('year', 'month'): 12, ('year', 'week'): 52, ('year', 'day'): 365, ('week', 'day'): 7, ('day', 'hour'): 24, ('hour', 'minute'): 60, ('minute', 'second'): 60, ('month', 'week'): 4, ('month', 'day'): 30}

def _時單(t):
    out = {m.lower() for m in re.findall('(?i)\\b(second|minute|hour|day|week|month|year)(?:s|ly)?\\b', t)}
    out |= {'day' for _ in re.findall('(?i)\\bdaily\\b', t)} | {'year' for _ in re.findall('(?i)\\bannual(?:ly)?\\b', t)}
    return out

def _拒們(q, r, 步):
    SV = _SV()
    身, 問 = _身問(q)
    文 = ' '.join(身)
    答 = SV._分數(r.get('答'))
    步全 = '\n'.join((str(x) for x in r.get('步驟') or []))
    if 開('列舉天數'):
        for m in re.finditer('\\b(' + _週 + '(?:, ' + _週 + ')*,? (?:and|or) ' + _週 + ')\\b[^.]*\\b(?:each|every|a|per) week\\b', 文):
            k = len(re.findall(_週, m.group(1)))
            if k >= 2 and (not _有數(k, 步)):
                return (f'變形守恆·列舉天數：{m.group(1)} ＝每週 {k} 次，步驟沒用到 {k}', '列舉天數')
    if 開('時間單位'):
        m = re.search('(?i)\\b(?:per|each|every|a) (second|minute|hour|day|week|month|year)\\b', 問)
        if m:
            要 = m.group(1).lower()
            題單 = _時單(文)
            if 要 not in 題單 and (not re.search('\\d', 問)) and (要 not in 步.lower()) and re.search('(?i)(?<![\\w.])' + SV._數詞 + ' (?:second|minute|hour|day|week|month|year)s?\\b', 文):
                係 = [c for (a, b), c in _係數.items() if a in 題單 and b == 要 or (b in 題單 and a == 要)]
                if 係 and (not any((_有數(c, 步) for c in 係))):
                    return (f"變形守恆·時間單位：問每 {要}，題身只有 {'／'.join(sorted(題單))}，步驟沒換算（{'／'.join(map(str, 係))}）", '時間單位')
    if 開('率乘件數'):
        for m in re.finditer('(?i)\\$(' + SV._數字 + ') (?:for|per) (?:each|every|an?|one) ([a-z]+)', 文):
            P, 物 = (SV._值(m.group(1)), m.group(2))
            for n in re.finditer('(?i)(?<![\\w.$])(' + SV._數詞 + ') ([a-z]+)', 文):
                if SV._同物(n.group(2), 物):
                    M = SV._值(n.group(1))
                    if M and (not re.search('[×*]', 步)) and (not _有數(P * M, 步全)):
                        return (f'變形守恆·率乘件數：${P} 每 {物} × {M} {n.group(2)}，讀法沒乘', '率乘件數')
    if 開('差額關係'):
        for m in re.finditer('(?i)\\bexceeds? [^.]*?\\bby (' + SV._數詞 + ')\\b', 文):
            n = SV._值(m.group(1))
            if not re.search('[+＋]\\s*' + re.escape(str(n.numerator)) + '(?![\\d])', 步全):
                return (f'變形守恆·差額關係：{m.group(0)[:60]} 要在被比的量上 +{n}，讀法沒加', '差額關係')
    if 開('交集所求') and re.search('(?i)\\bboth \\w+ and \\w+', 問) and ('兩層合計' in 步全):
        return ('變形守恆·交集所求：問 both A and B（最內層），讀法卻加總兩層', '交集所求')
    if 開('平分含己'):
        f = re.search('(?i)(?<![\\w.])(' + SV._數詞 + ') friends\\b', 文)
        if f and re.search('(?i)\\b(?:all the people|everyone|everybody|all of them|each person|(?:her|him|them)sel(?:f|ves) and)\\b', q):
            N = SV._值(f.group(1))
            if re.search('÷\\s*' + str(N.numerator) + '\\s*[＝=]', 步全):
                return (f'變形守恆·平分含己：{N} friends 加上主人一起分，讀法只除 {N}', '平分含己')
    if 開('鏈層吞句'):
        for m in re.finditer('(?m)^(.*)：占上一層', 步全):
            名 = m.group(1)
            if ', and ' in 名 or re.search('(?<![\\w])\\d|\\bhalf\\b|\\bmean\\b|\\baverage\\b|\\bquarter\\b|thirds?\\b', 名):
                return (f'變形守恆·鏈層吞句：分數鏈層名吞了別的子句（{名[:50]}）', '鏈層吞句')
    if 開('關係綁錯'):
        m = re.search('關係邊 \\S+ as many ([a-z]+) → [^（]*（[\\d.]+ ([a-z]+)', 步全)
        if m and (not SV._同物(m.group(1), m.group(2))):
            return (f'變形守恆·關係綁錯：關係邊是 {m.group(1)}，卻綁到 {m.group(2)} 的數', '關係綁錯')
    if 開('答抄題數') and 答 is not None:
        題數 = [v for v in SV._題數(文) if v is not None]
        if 答 in 題數:
            別 = {v for v in 題數 if v != 答}
            詞 = '(?:' + '|'.join([str(答.numerator)] + [k for k, v in SV._字數.items() if v == 答 and len(k) > 2]) + ')'
            關係 = re.search('(?i)(?<![\\w.])' + 詞 + ' (?:[a-z]+ ){0,2}(?:above|below|more|less|fewer|older|younger|taller|shorter|longer|times|than|before|after|higher|lower)\\b', 文)
            if 關係 and len(別) >= 2 and (not any((_有數(v, 步) for v in 別))):
                return (f"變形守恆·答抄題數：答 {答} 是題中原數，其他數（{'、'.join(map(str, sorted(別)))}）都沒進步驟", '答抄題數')
    if 開('迴圈關係數') and '思考迴圈' in str(r.get('路') or ''):
        for m in re.finditer('(?m)^\\s*(\\d+) more [a-z ]*counted directly', 步全):
            n = m.group(1)
            for 句 in 身:
                詞 = '(?:' + '|'.join([n] + [k for k, v in SV._字數.items() if str(v) == n and len(k) > 2]) + ')'
                if re.search('(?i)(?<![\\w.])' + 詞 + ' (?:[a-z]+ ){0,3}(?:less|fewer|more)\\b[^.]*\\bthan\\b|\\b(?:decreas|increas|reduc|grow|shrink)\\w* by ' + 詞 + '\\b', 句):
                    return (f'變形守恆·迴圈關係數：{n} 是「…less／more … than」的差，迴圈當成直接計數', '迴圈關係數')
    if 開('面額張數'):
        if re.search('(?i)\\bhow much (?:money|cash)\\b|\\bdollars?\\b', 問):
            for m in re.finditer('(?i)(?<![\\w.$-])(' + SV._數詞 + ')[ ‑-](?:\\$(' + SV._數字 + ')|(' + SV._數詞 + ')[‑-]dollar) (?:bills?|notes?|coins?)', q):
                N, D = (SV._值(m.group(1)), SV._值(m.group(2) or m.group(3)))
                if N and D and (not _有數(N * D, 步全.replace('【丟失', ''))) and (not re.search('[×*]', 步)):
                    return (f'變形守恆·面額張數：{m.group(0)}＝{N}×{D}，讀法沒算到', '面額張數')
    return _干擾量(q, r, 身, 問, 步全)
_流出 = '(?:sold|lost|gave|spent|ate|used|donated|threw away|gave away)'
_持有 = '(?:has|had|have|owns|owned|kept|keeps|collected|bought|got|received|found|won|made|baked|picked|saved|earned)'

def _干擾量(q, r, 身, 問, 步全):
    SV = _SV()
    低步 = 步全.lower()
    所求行 = '\n'.join((x for x in 低步.split('\n') if x.lstrip().startswith('所求')))
    if 開('別處來源'):
        m持 = re.search('所求：(\\S+) 的', 步全)
        for m in re.finditer('（旁人）[^\\n]*→ −（([^）]*)）', 步全):
            句 = m.group(1)
            f = re.search('(?i)\\bfrom (?:the |a |an )?([a-z]+(?: [a-z]+)?)', 句)
            if f and m持 and (not re.search('(?i)^(?:her|him|them|it|his|their)\\b', f.group(1))):
                持 = m持.group(1).lower().lstrip('@')
                if 持 not in f.group(1).lower():
                    return (f'變形守恆·別處來源：{句[:60]}——來源是 {f.group(1)}，不是 {持} 那堆，讀法卻從 {持} 扣', '別處來源')
    名問 = SV._名們(問)
    群 = re.search('\\b([A-Z][a-z]+) and ([A-Z][a-z]+)\\b[^?]*\\b(?:in total|altogether|together|combined|in all)\\b', 問)
    if 開('群體所求') and 群 and (len(名問) >= 2):
        提 = [n for n in 群.groups() if n.lower() in 所求行]
        if len(提) == 1 and 'they' not in 所求行 and ('＋' not in 所求行) and ('+' not in 所求行):
            return (f'變形守恆·群體所求：問 {群.group(1)} and {群.group(2)} 合計，所求只算到 {提[0]}', '群體所求')
    合計問 = re.search('(?i)\\b(?:they|in total|altogether|together|combined|in all)\\b', 問)
    答 = SV._分數(r.get('答'))
    題數 = [v for v in SV._題數(' '.join(身)) if v is not None]
    全加 = 合計問 and 答 is not None and (len(題數) >= 2) and (sum(題數) == 答)
    if 開('流出當持有') and 全加:
        for n in sorted({w for s in 身 for w in SV._名們(s)}):
            句們 = [s for s in 身 if re.search('\\b' + n + '\\b', s)]
            if 句們 and (not any((re.search('\\b' + n + '\\b (?:\\w+ ){0,2}' + _持有 + '\\b', s) for s in 句們))) and any((re.search('\\b' + n + '\\b (?:\\w+ ){0,2}' + _流出 + '\\b', s) for s in 句們)):
                return (f'變形守恆·流出當持有：{n} 只有流出事件、原本有多少沒說，合計算不出', '流出當持有')
    if 開('別人產量') and '清單合計' in 步全:
        h = re.search('(?i)\\b(?:does|did|do) (the [a-z]+|[A-Z][a-z]+) (?:have|own|hold|keep)\\b', 問)
        if h:
            持 = h.group(1).lower()
            for s in 身:
                主 = re.match('^([A-Z][a-z]+)\\b', s)
                if 主 and 主.group(1) not in SV._非名 and (主.group(1).lower() not in 持) and (持 not in s.lower()) and SV._題數(s):
                    return (f'變形守恆·別人產量：問 {持} 有多少，清單合計卻加了 {主.group(1)} 的量（{s[:50]}）', '別人產量')
    if 開('無源拿取') and 全加:
        for s in 身:
            m = re.search('\\b([A-Z][a-z]+) (?:took|grabbed|borrowed|stole|picked up) (\\d+) ([a-z]+)', s)
            if m and (not re.search('(?i)\\bfrom\\b', s)) and any((t is not s and re.search('\\b' + _持有 + ' \\d+ ' + m.group(3)[:4], t) for t in 身)):
                return (f'變形守恆·無源拿取：{s[:50]} 沒寫從哪拿，該從持有者那堆拿，合計不變', '無源拿取')
    if 開('內部移轉') and 全加:
        for s in 身:
            if re.search('(?i)\\b(?:gave|handed|passed|lent|sold|sent) (?:\\w+ )?\\d+ [a-z]+ to [A-Z][a-z]+', s):
                return (f'變形守恆·內部移轉：{s[:50]} 是人對人移轉，合計不變，讀法卻把移轉量另加', '內部移轉')
    return None

def _樹枝們():
    try:
        import 事件所求守恆_帳查 as _帳查
        多 = _帳查.樹枝們
    except Exception:
        多 = ()
    return (('回程', 回程), ('目標進度', 目標進度), *多)

def 查(q, r, 步):
    if not 開():
        return None
    答 = _SV()._分數(r.get('答'))
    for 名, f in _樹枝們():
        if not 開(名):
            continue
        try:
            x = f(q)
        except Exception:
            x = None
        if x and x[0] != 答:
            return ('採', x[0], x[1], 名)
    if 開('所求單位'):
        try:
            import 事件所求守恆_帳查 as _帳查
            x = _帳查.所求單位(q, 答, 步)
        except Exception:
            x = None
        if x and x[0] != 答:
            return ('採', x[0], x[1], '所求單位')
    x = _拒們(q, r, 步)
    if x:
        return ('拒', x[0], x[1])
    return None

def 拒答樹枝(q):
    if not 開():
        return None
    for 名, f in _樹枝們():
        if 開(名):
            try:
                x = f(q)
            except Exception:
                x = None
            if x:
                return (x[0], x[1], 名)
    return None
