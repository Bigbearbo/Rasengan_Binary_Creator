# -*- coding: utf-8 -*-
import re
import sys
from fractions import Fraction
import 英文樣板_A1三十五 as A35
import 英文樣板_A1三十六 as A36
正規, _數, _F, _K, _K數, _同, _句, _單數 = (A35.正規, A35._數, A35._F, A35._K, A35._K數, A35._同, A35._句, A35._單數)
_R, _解一, _sp = (A36._R, A36._解一, A36._sp)
N = '(\\d+(?:\\.\\d+)?)'
_KX = A35._KRX

def 開(x):
    return '--不要A1三十八樣板' not in sys.argv and f'--不要A1三十八{x}' not in sys.argv

def _開54():
    import os
    return os.environ.get('A1五十四') != '0'
_ok = A36._ok
_主 = '^(?:(?:he|she|they|it|(?!Of\\b|The\\b|In\\b|On\\b)[A-Z][a-z]+) )?(?:only |then |also )?'
_時頭 = '(?i)^(?:(?:(?:this|next|last|that) )?(?:week|month|year|day|morning|evening)|the next (?:day|morning|week)|on [A-Z][a-z]+),\\s*'

def 時序帳補(子, 事件們, 上筆):
    if not 開('時序帳補'):
        return None
    子 = re.sub(_時頭, '', 子.strip())
    片 = re.split('(?i),? (?:and )?then ', 子)
    if len(片) > 1:
        out, 用 = ([], 0)
        已 = list(事件們)
        for p in 片:
            a = 時序帳補(p, 已, 上筆)
            if a is None:
                return None
            out += a[0]
            已 += a[0]
            用 += a[1]
        return (out, 用)
    子 = re.sub(_主, '', 子.strip())
    子l = 子
    if not 事件們:
        m = re.fullmatch(f'(?i)(?:has|have|had|brought|bought) {N} ([a-z]+)(?: to [a-z]+(?: [a-z]+)?)?', 子l)
        if m:
            return ([('起', _R(_F(m.group(1))))], 1)
        m = re.fullmatch('(?i)won (?:a|an|the) (?:[a-z]+ )*?(?:prize|lottery|award|jackpot)(?: at (?:a|the) [a-z ]+)?', 子l)
        if m:
            return ([('起', None)], 0)
        m = re.fullmatch(f'(?i)(?:started|starts) off with {N} (?:[a-z]+ )?([a-z]+)', 子l)
        if m:
            return ([('起', _R(_F(m.group(1))))], 1)
        return None
    m = re.fullmatch(f'(?i)gave (?:her|him|them) {N} ([a-z]+)(?: for (?:her|his|their) [a-z]+)?', 子l)
    if m:
        v = _R(_F(m.group(1)))
        上筆[0] = v
        return ([('加', v)], 1)
    m = re.fullmatch(f'(?i)(?:bought|got|received) {N} more(?: [a-z]+)?(?: at (?:a|the) [a-z ]+)?', 子l)
    if m:
        v = _R(_F(m.group(1)))
        上筆[0] = v
        return ([('加', v)], 1)
    m = re.fullmatch(f'(?i)(?:will )?(?:paints?|paint|eats?|ate|sells?|sold|uses?|used|reads?|read|finish(?:es|ed)?|plants?|planted) {N} of them', 子l)
    if m:
        v = _R(_F(m.group(1)))
        上筆[0] = v
        return ([('減', v)], 1)
    m = re.fullmatch(f'(?i)will [a-z]+ ({_KX}) the number of ([a-z]+) (?:he|she|they) did (?:this|last) [a-z]+', 子l)
    if m and 上筆[0] is not None and (_K(m.group(1)) is not None):
        v = _R(_K(m.group(1))) * 上筆[0]
        上筆[0] = v
        return ([('減', v)], _K數(m.group(1)))
    m = re.fullmatch(f'(?i)(?:gave|gives|donated|donates|sold|sells) ({_KX}) of (?:them|it|(?:his|her|their) [a-z]+)(?: back)?(?: to (?![a-z ]*\\b(?:of|half|thirds?|quarters?|fourths?|fifths?)\\b)[a-z ]+)?', 子l)
    if m and _K(m.group(1)) is not None and (_K(m.group(1)) < 1):
        return ([('乘', _R(1 - _K(m.group(1))))], _K數(m.group(1)))
    m = re.fullmatch(f'(?i)of the remaining ([a-z]+), (?:he|she|they) gave ({_KX}) to [A-Za-z ,]+?, and another {N} to [A-Za-z ,]+', 子l)
    if m and _K(m.group(2)) is not None and (_K(m.group(2)) < 1):
        return ([('乘', _R(1 - _K(m.group(2)))), ('減', _R(_F(m.group(3))))], _K數(m.group(2)) + 1)
    m = re.fullmatch(f'(?i)(?:spent|spends|paid|pays) \\${N} (?:on|for) [a-z ]+', 子l)
    if m:
        return ([('減', _R(_F(m.group(1))))], 1)
    m = re.fullmatch(f'(?i)(?:had|has) \\${N} left(?: over)?', 子l)
    if m:
        return ([('末', _R(_F(m.group(1))))], 1)
    return None

def 時序帳問補(問, 末們, 完成):
    if not 開('時序帳補'):
        return None
    if 末們 and re.fullmatch('(?i)how (?:many dollars|much(?: money)?) did (?:she|he|they|[A-Z][a-z]+) win\\?', 問):
        return '起'
    if not 末們 and 完成 is None and (re.fullmatch('(?i)how many [a-z]+ will be left(?: to [a-z]+)?(?: after (?:next|this) [a-z]+)?\\?', 問) or re.fullmatch('(?i)how many [a-z]+ did (?:she|he|they|[A-Z][a-z]+) have left\\?', 問)):
        return '尾'
    return None

def 關係網補(子, v, var, eqs, 物):
    if not 開('關係網補'):
        return None
    sp = _sp()
    m = re.fullmatch(f'([A-Z][a-z]+) (?:has|have) (?:already )?[a-z]+ ({_KX}) the number of ([a-z]+) that (?:both|the 2|all the) (?:girls|boys|kids|children) have', 子)
    if m and _K(m.group(2)) is not None and (len(var) >= 2) and 物[0] and _同(物[0].split()[-1], m.group(3)):
        前 = list(var.values())
        eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(2))) * sum(前)))
        return _K數(m.group(2))
    m = re.fullmatch(f'(?i)(?:a|the) [a-z]+ has {N} (less|fewer|more) than ({_KX}) the (?:amount|number) of ([a-z]+) as ([a-z]+)', 子)
    if m and _K(m.group(3)) is not None:
        sg = 1 if m.group(2).lower() == 'more' else -1
        eqs.append(sp.Eq(v(m.group(4)), _R(_K(m.group(3))) * v(m.group(5)) + sg * _R(_F(m.group(1)))))
        物[0] = 物[0] or '類'
        return 1 + _K數(m.group(3))
    m = re.fullmatch(f'(?i)there are {N} total ([a-z]+)', 子)
    if m and len(var) >= 2:
        eqs.append(sp.Eq(sum(var.values()), _R(_F(m.group(1)))))
        return 1
    P = '((?:[A-Z][a-z]+ )*[A-Z][a-z]+)'
    m = re.fullmatch(f'{P} is ({_KX}) as (?:populated|populous|large|big) as (?:all of )?{P}', 子)
    if m and _K(m.group(2)) is not None:
        eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(2))) * v(m.group(3))))
        物[0] = 物[0] or 'people'
        return _K數(m.group(2))
    m = re.fullmatch(f'{P} has {N} people', 子)
    if m and len(m.group(1).split()) > 1:
        eqs.append(sp.Eq(v(m.group(1)), _R(_F(m.group(2)))))
        物[0] = 物[0] or 'people'
        return 1
    m = re.fullmatch('((?:[A-Z][a-z]+, )+[A-Z][a-z]+,? and,? [A-Z][a-z]+) are (?:siblings|friends|cousins|classmates|brothers|sisters)', 子)
    if m:
        for w in re.findall('[A-Z][a-z]+', m.group(1)):
            v(w)
        return 0
    m = re.fullmatch(f'(?i)the {N} of them [a-z]+ (?:onto|on) (?:a|the) [a-z]+(?: [a-z ]+)?', 子)
    if m:
        return 1 if _F(m.group(1)) == len(var) else None
    片 = re.split(',? and (?=[A-Z][a-z]+ (?:is|has|weighs)\\b)', 子)
    tot = 0
    for p in 片:
        a = _關係子(p.strip(), v, eqs, 物, sp)
        if a is None:
            return None
        tot += a
    return tot

def _關係子(p, v, eqs, 物, sp):
    m = re.fullmatch(f'([A-Z][a-z]+) weighs {N} (more|less|fewer) (pounds|kg|kilograms) than ([A-Z][a-z]+)', p)
    if m:
        sg = 1 if m.group(3) == 'more' else -1
        eqs.append(sp.Eq(v(m.group(1)), v(m.group(5)) + sg * _R(_F(m.group(2)))))
        return 1
    m = re.fullmatch(f'([A-Z][a-z]+) is {N} years? (older|younger) than ([A-Z][a-z]+)', p)
    if m:
        sg = 1 if m.group(3) == 'older' else -1
        eqs.append(sp.Eq(v(m.group(1)), v(m.group(4)) + sg * _R(_F(m.group(2)))))
        return 1
    m = re.fullmatch(f'([A-Z][a-z]+) is {N} years? old', p)
    if m:
        eqs.append(sp.Eq(v(m.group(1)), _R(_F(m.group(2)))))
        return 1
    m = re.fullmatch(f'([A-Z][a-z]+) (?:has|owns) ({_KX}) as many ([a-z]+) as ([A-Z][a-z]+)(?: has| does)?', p)
    if m and _K(m.group(2)) is not None and (物[0] is None or _同(物[0].split()[-1], m.group(3))):
        物[0] = 物[0] or m.group(3)
        eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(2))) * v(m.group(4))))
        return _K數(m.group(2))
    m = re.fullmatch(f'([A-Z][a-z]+) (?:has|owns) {N}', p)
    if m and 物[0]:
        eqs.append(sp.Eq(v(m.group(1)), _R(_F(m.group(2)))))
        return 1
    return None

def 關係問補(問, var, 物):
    if not 開('關係網補'):
        return None
    import 英文樣板_A1三十七 as A37
    問 = re.sub(',\\?$', '?', 問.strip())
    m = re.fullmatch('(?i)how many [a-z]+ (?:has|have|did) ([A-Z][a-z]+) (?:already )?[a-z]+\\?', 問) or re.fullmatch('(?i)how many ([a-z]+) are there\\?', 問)
    if m:
        k = A37._名(m.group(1))
        return (var[k], 0) if k in var else None
    m = re.fullmatch('(?i)how many more ([a-z]+) does ([A-Z][a-z]+) have than ([A-Z][a-z]+)\\?', 問)
    if m and 物[0] and _同(物[0].split()[-1], m.group(1)):
        a, b = (A37._名(m.group(2)), A37._名(m.group(3)))
        return (var[a] - var[b], 0) if a in var and b in var else None
    if re.fullmatch('(?i)what is their total weight\\?', 問) and len(var) >= 2:
        return (sum(var.values()), 0)
    if re.fullmatch('(?i)calculate the combined population of both (?:states|cities|towns|countries)\\.?', 問) and len(var) == 2:
        return (sum(var.values()), 0)
    m = re.fullmatch(f'(?i)how old are all {N} (?:family members|siblings|of them) (?:in total|combined|together)\\?', 問)
    if m and _F(m.group(1)) == len(var):
        return (sum(var.values()), 1)
    return None
_週日 = '(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)'

def 期間補(st, v, var, eqs, 上):
    if not 開('期間補'):
        return None
    sp = _sp()
    m = re.fullmatch(f'On ({_週日}), {N} (fewer|more|less) ([a-z]+) [a-z]+(?: [a-z]+)?', st)
    if m and 上[0] is not None:
        prev = var[上[0]]
        sg = 1 if m.group(3) == 'more' else -1
        eqs.append(sp.Eq(v(m.group(1)), prev + sg * _R(_F(m.group(2)))))
        return 1
    m = re.fullmatch(f'On ({_週日}), {N} ([a-z]+) [a-z]+(?: [a-z]+)?', st)
    if m and (not var):
        eqs.append(sp.Eq(v(m.group(1)), _R(_F(m.group(2)))))
        return 1
    return None

def 期間問補(問, var):
    if not 開('期間補'):
        return False
    m = re.fullmatch(f'(?i)how many [a-z]+ [a-z]+(?: [a-z]+)? on ({_週日}) and ({_週日})\\?', 問)
    return bool(m) and {m.group(1).lower(), m.group(2).lower()} == set(var)
_平分 = '(?:each employee (?:receives|gets|earns|is paid) the same (?:wage|amount|salary)|the (?:wages?|salary|money) (?:is|are) (?:split|shared|divided|distributed) (?:equally|evenly) (?:among|between) (?:the|all the|all) (?:\\d+ )?employees|(?:the )?employees (?:are paid|share the wages?|get paid) (?:equally|evenly))'
_每人問 = '(?:amount of money each employee is paid|how much (?:money )?(?:does|will|is) each employee (?:get|earn|receive|make|paid|get paid))'

def 剩餘鏈分項補(s, mh, mr):
    if not 開('剩餘鏈分項補'):
        return None
    項 = re.split(', and |, | and (?=the rest\\b)', mr.group(3))
    R = _F(mr.group(1))
    鏈 = []
    用 = 2
    for i, x in enumerate(項):
        x = x.strip()
        m = re.fullmatch(f'{N}% (?:of the (remaining(?: amount)?|original revenue|initial revenue|total revenue|original amount) )?(?:in|on|for|as) ([a-z ]+)', x)
        if m:
            基 = '剩' if (m.group(2) or '').startswith('remaining') else '原' if m.group(2) else None
            if i == 0:
                基 = '原' if 基 in (None, '原') else None
            if 基 is None:
                return None
            鏈.append((_F(m.group(1)) / 100, m.group(3), 基))
            用 += 1
            continue
        m = re.fullmatch('(?:(?:and )?the rest(?: of the (?:money|amount|revenue))? (?:goes to|is paid as|is paid in|on|in|as|for) ([a-z ]+))', x)
        if m and i == len(項) - 1 and (i > 0):
            鏈.append((Fraction(1), m.group(1), '剩'))
            continue
        return None
    if len(鏈) < 2 or not re.search('wages?$', 鏈[-1][1]):
        return None
    if not (re.search(f'(?i)\\b{_平分}\\b', s) and re.search(f'(?i)\\b{_每人問}\\b', s)):
        return None
    用 += len(re.findall('(?i)among (?:the|all the|all) (\\d+) employees', s))
    if 用 != len(_數(s)):
        return None
    人 = _F(mh.group(1) or mh.group(2))
    if 人 == 0:
        return None
    rem = R
    for p, _, 基 in 鏈[:-1]:
        rem = rem - p * (R if 基 == '原' else rem)
    p, _, 基 = 鏈[-1]
    v = p * (R if 基 == '原' else rem) / 人
    if v < 0 or (v * 100).denominator != 1:
        return None
    return _ok(v, [f'短句：收入 R＝{R}', '短句：依序扣 ' + '、'.join((f"{p}×{('原收入' if b == '原' else '剩下')}（{a}）" for p, a, b in 鏈)), f'所求：wages ÷ 人數 {人}'])

def 最小成本組合(q):
    if not 開('最小成本組合'):
        return None
    s = 正規(q)
    問 = _句(s)[-1]
    if not re.search('(?i)\\b(?:least|minimum|cheapest|lowest)\\b.*\\b(?:amount of money|spend|cost|pay)\\b|\\b(?:least|minimum) (?:she|he|they) (?:can|could) (?:spend|pay)\\b', 問):
        return None
    mp = re.search(f'(?i)\\bpacks? of {N}(?: of each [a-z]+| [a-z-]+)*? (?:at a price of|for) \\${N} (?:per|a|each|for each) (?:pack|package)\\b', s)
    mq = re.search(f'(?i)\\bindividual [a-z-]+(?: of each [a-z]+)? (?:at a price of|for) \\${N} each\\b', s)
    if not mp or not mq:
        return None
    包, P, Q = (_F(mp.group(1)), _F(mp.group(2)), _F(mq.group(1)))
    需 = re.findall(f'(?i)\\b{N} (?:indicate (?:that )?(?:they|she|he) )?(?:want|wants|chose|choose|request|requested|asked for) (?:the|a|an) ([a-z-]+)', s)
    if len(需) < 1:
        return None
    用 = 3 + len(需)
    mt = re.search(f'(?i)\\bOf (?:her|his|their|the) {N} [a-z]+,', s)
    if mt:
        if _F(mt.group(1)) != sum((_F(n) for n, _ in 需)):
            return None
        用 += 1
    if 用 != len(_數(s)) or 包 <= 1 or P >= 包 * Q * 10:
        return None
    tot, 步 = (Fraction(0), [])
    for n, 類 in 需:
        n = _F(n)
        if n.denominator != 1:
            return None
        best = None
        for k in range(0, int(-(-n // 包)) + 1):
            c = k * P + max(Fraction(0), n - k * 包) * Q
            if best is None or c < best[0]:
                best = (c, k)
        tot += best[0]
        單 = max(Fraction(0), n - best[1] * 包)
        步.append(f'{類} 需 {n}：{best[1]} 包×{P}＋{單} 個×{Q}＝{best[0]}' + ('（多買，剩袋）' if best[1] * 包 > n else ''))
    return _ok(tot, ['短句：包＝' + f'{包} 個 {P} 元；單買 {Q} 元', *('比較組合：' + x for x in 步), f'所求：最少＝Σ＝{tot}'])

def 比例分配(q):
    if not 開('比例分配'):
        return None
    s = 正規(q)
    mr = re.search('\\b(\\d+):(\\d+)(?::(\\d+))?\\b', s)
    if not mr:
        return None
    份 = [_F(x) for x in mr.groups() if x]
    用 = len(份)
    名 = None
    m = re.search('(?i)\\bratio of (?:[a-z]+ (?:that|which) )?([A-Z][a-z]+) (?:has|have) to (?:that which |what |those )?([A-Z][a-z]+) (?:has|have) is \\d', s)
    if m:
        名 = [m.group(1), m.group(2)]
    if not 名:
        m = re.search('\\b((?:[a-z]+ )?[A-Za-z]+) and ((?:[a-z]+ )?[A-Za-z]+),? (?:who [a-z]+ (?:the [a-z]+ )?)?in (?:the|a) ratio of \\d', s)
        if m:
            名 = [m.group(1), m.group(2)]
            名 = [re.sub('^(?:bought|has|had|have|friends) ', '', x) for x in 名]
    if not 名:
        m = re.search('\\b(?:between|among) (?:his|her|their) (?:(\\d+) )?[a-z]+ ((?:[A-Z][a-z]+, )*[A-Z][a-z]+,? and [A-Z][a-z]+) in the ratio(?: of)? \\d[\\d:]* respectively\\b', s)
        if m:
            名 = re.findall('[A-Z][a-z]+', m.group(2))
            if m.group(1):
                if int(m.group(1)) != len(名):
                    return None
                用 += 1
    分物 = None
    段 = False
    頭54 = None
    if not 名 and 開('比例分配補'):
        m = re.search('(?i)\\bratio of ([a-z]+) to ([a-z]+)(?: (?:in|at|on|of) (?:a|an|the|his|her|their) [a-z ]+?)? is \\d', s)
        if m and (not _同(m.group(1), m.group(2))):
            名 = [m.group(1), m.group(2)]
        if not 名 and _開54():
            m = re.search('(?i)\\bratio of ([a-z][a-z-]*) ([a-z]+) to ([a-z][a-z-]*) ([a-z]+)(?: (?:in|at|on|of) (?:a|an|the|his|her|their) [a-z ]+?)? is \\d', s)
            if m and _同(m.group(2), m.group(4)) and (m.group(1).lower() != m.group(3).lower()):
                名, 頭54 = ([m.group(1), m.group(3)], _單數(m.group(4).lower()))
            else:
                m = re.search('(?i)\\bratio of ([a-z][a-z-]*) to ([a-z][a-z-]*) ([a-z]+)(?: (?:in|at|on|of) (?:a|an|the|his|her|their) [a-z ]+?)? is \\d', s)
                if m and m.group(1).lower() != m.group(2).lower() and (m.group(3).lower() not in ('is', 'was')):
                    名, 頭54 = ([m.group(1), m.group(2)], _單數(m.group(3).lower()))
        if not 名:
            m = re.search('(?i)\\b(?:cut|divided|split) into (\\d+) (?:parts|pieces) in the ratio(?: of)? \\d', s)
            if m and int(m.group(1)) == len(份):
                名 = [f'part{i + 1}' for i in range(len(份))]
                段 = True
                用 += 1
        if not 名:
            m = re.search('\\b(?:(\\d+) [a-z]+ )?([A-Z][a-z]+) and ([A-Z][a-z]+),?(?: [a-z ]+,)? (?:divided|shared|split) (?:the )?([a-z]+) in the ratio(?: of)? \\d', s)
            if m:
                if m.group(1):
                    if int(m.group(1)) != 2:
                        return None
                    用 += 1
                名 = [m.group(2), m.group(3)]
                分物 = m.group(4)
    if not 名 or len(名) != len(份):
        return None
    名l = [x.lower() for x in 名]
    已知 = None
    步 = [f"短句：{'、'.join(名)} 依序 ＝ {':'.join((str(x) for x in 份))}"]
    m = re.search(f'(?i)\\btotal (?:number|amount) of [a-z]+ (?:they|the [a-z]+) (?:have|has) is {N}\\b', s)
    if m:
        已知 = ('總', _F(m.group(1)))
        用 += 1
    m2 = re.search(f'(?i)\\bgives ({_KX}) of (?:his|her|their) {N} ([a-z]+) to (?:his|her|their) (?:\\d+ )?[a-z]+ ([A-Z][a-z]+) and ([A-Z][a-z]+)\\b', s)
    if 已知 is None and m2 and (_K(m2.group(1)) is not None) and ([m2.group(4), m2.group(5)] == 名):
        已知 = ('總', _K(m2.group(1)) * _F(m2.group(2)))
        用 += _K數(m2.group(1)) + 1 + (1 if re.search('(?i)\\b(?:his|her|their) \\d+ [a-z]+ [A-Z]', s[m2.start():m2.end()]) else 0)
        步.append(f'短句：分的總量＝{m2.group(1)}×{m2.group(2)}＝{已知[1]}')
    if 已知 is None:
        m = re.search(f'\\b([A-Z][a-z]+) (?:got|gets|received|receives) \\$?{N}(?! [a-z]+ [a-z]+)', s)
        if m and m.group(1) in 名:
            已知 = (名.index(m.group(1)), _F(m.group(2)))
            用 += 1
    if 已知 is None:
        m = re.search(f'(?i)\\b(?:had|has|have|bought|got) {N} ([a-z]+(?: [a-z]+)?)\\b', s)
        if m:
            w = m.group(2).lower()
            hit = [i for i, x in enumerate(名l) if x == w or (len(x.split()) > 1 and x.split()[0] == w.split()[0] and _同(x.split()[-1], w.split()[-1]))]
            if len(hit) == 1:
                已知 = (hit[0], _F(m.group(1)))
                用 += 1
    if 已知 is None and 開('比例分配補'):
        m = re.search(f'(?i)\\btotal (?:number|amount) of ([a-z]+)(?: in the [a-z]+)? is {N}\\b', s)
        if m and m.group(1).lower() not in 名l and (not 段):
            已知 = ('總', _F(m.group(2)))
            用 += 1
        m = re.search(f'(?i)\\b(?:an?|the) {N} ([a-z]+) ([a-z]+) (?:was|is) (?:cut|divided|split) into\\b', s)
        if 已知 is None and m and 段:
            已知 = ('總', _F(m.group(1)))
            分物 = m.group(2)
            用 += 1
        m = re.search(f'(?i)\\bnumber of ([a-z]+)(?: in (?:a|an|the) [a-z ]+?)? (?:was|is) {N}\\b', s)
        if 已知 is None and m and 分物 and (not 段) and _同(m.group(1), 分物):
            已知 = ('總', _F(m.group(2)))
            用 += 1
    if 已知 is None and 頭54:
        m = re.search(f'(?i)\\bthere (?:are|were) (?:a total of )?{N} ([a-z]+)(?: in total| altogether| in all)?\\b', s)
        if m and _單數(m.group(2).lower()) == 頭54 and re.search('(?i)\\b(?:in total|altogether|in all|a total of)\\b', m.group(0)):
            已知 = ('總', _F(m.group(1)))
            用 += 1
    if 已知 is None:
        return None
    每份 = 已知[1] / (sum(份) if 已知[0] == '總' else 份[已知[0]])
    值 = [每份 * x for x in 份]
    步.append(f"等式：每份＝{已知[1]}÷{(sum(份) if 已知[0] == '總' else 份[已知[0]])}＝{每份}；" + '、'.join((f'{a}＝{v}' for a, v in zip(名, 值))))
    問 = re.sub('(?i)^.*,\\s*(?=how\\b)', '', _句(s)[-1])
    if 頭54:
        頭R = f'{re.escape(頭54)}s?'
        名l54 = [x.lower() for x in 名]
        md1 = re.search(f'(?i)\\b(?:the )?([a-z][a-z-]*) {頭R} (?:are|were) (?:donated|given away|sold|removed|taken away) ({_KX}) of (?:their|its) (?:quantity|number|total|amount)\\b', s)
        md2 = re.search(f'(?i)\\b({_KX}) of the ([a-z][a-z-]*) {頭R} (?:are|were) (?:donated|given away|sold|removed|taken away)\\b', s)
        md = md1 or md2
        mq = re.fullmatch(f'(?i)how many ([a-z][a-z-]*) {頭R} (?:are|were) (?:there )?(?:in|on) the [a-z]+(?: if .*)?\\?', 問)
        mq2 = re.fullmatch(f'(?i)how many ([a-z][a-z-]*) {頭R} (?:are|were) (?:left|remaining|still there)\\?', 問)
        if md:
            成, kx = (md1.group(1), md1.group(2)) if md1 else (md2.group(2), md2.group(1))
            k = _K(kx)
            if mq2 and k is not None and (0 < k < 1) and (成.lower() == mq2.group(1).lower()) and (成.lower() in 名l54):
                v = 值[名l54.index(成.lower())] * (1 - k)
                用 += _K數(kx)
                if 用 == len(_數(s)) and v.denominator == 1 and (v >= 0):
                    return _ok(v, 步 + [f'短句：{成} 拿走 {kx} → 剩 {值[名l54.index(成.lower())]}×(1−{k})', f'所求：{v}'])
            return None
        if mq and mq.group(1).lower() in 名l54:
            v = 值[名l54.index(mq.group(1).lower())]
            if 用 == len(_數(s)) and v.denominator == 1 and (v >= 0):
                return _ok(v, 步 + ['所求：照問句（成員）', f'所求：{v}'])
            return None
    後 = re.search(f'(?i)\\band ([A-Z][a-z]+) spends ({_KX}) of what (?:she|he) has(?: on [a-z ]+)?, how many will (?:she|he) remain with\\?$', s)
    if 後 and 後.group(1) in 名 and (_K(後.group(2)) is not None) and (_K(後.group(2)) < 1):
        i = 名.index(後.group(1))
        v = 值[i] * (1 - _K(後.group(2)))
        用 += _K數(後.group(2))
        步.append(f'短句：{名[i]} 用掉 {後.group(2)} → 剩 {v}')
    else:
        m = re.fullmatch('(?i)how (?:many [a-z]+|much(?: money)?) (?:does|did|will) ([A-Z][a-z]+) (?:get|receive|have)\\?', 問) or re.fullmatch('(?i)how many ([a-z]+ [a-z]+) did (?:she|he|they) have\\?', 問)
        補 = None
        if not m and 開('比例分配補'):
            m1 = re.fullmatch('(?i)how many ([a-z]+) are (?:there )?in the [a-z]+(?: if .*)?\\?', 問)
            m2 = re.fullmatch('(?i)how long is the (shorter|longer|shortest|longest) (?:part|piece)\\?', 問)
            m3 = re.fullmatch('(?i)how many more ([a-z]+) did ([A-Z][a-z]+) (?:get|receive|have) than ([A-Z][a-z]+)\\?', 問)
            if m1 and m1.group(1).lower() in 名l and (not 段):
                補 = 值[名l.index(m1.group(1).lower())]
            elif m2 and 段:
                補 = min(值) if m2.group(1).lower() in ('shorter', 'shortest') else max(值)
                if 值.count(補) != 1:
                    return None
            elif m3 and 分物 and _同(m3.group(1), 分物) and (m3.group(2) in 名) and (m3.group(3) in 名) and (m3.group(2) != m3.group(3)):
                補 = 值[名.index(m3.group(2))] - 值[名.index(m3.group(3))]
            if 補 is not None:
                步.append('所求：照問句（成員／較短段／差）')
        if not m and 補 is None:
            return None
        if 補 is not None:
            v = 補
        else:
            w = m.group(1).lower()
            if w not in 名l:
                return None
            v = 值[名l.index(w)]
    if 用 != len(_數(s)) or v.denominator != 1 or v < 0:
        return None
    return _ok(v, 步 + [f'所求：{v}'])
_單位別 = {'dollar': '$', 'dollars': '$', 'hr': 'hour', 'hrs': 'hour', 'min': 'minute', 'mins': 'minute'}

def _u(w):
    w = w.lower()
    w = _單位別.get(w, w)
    return _單數(w) if w != '$' else '$'

def 量綱乘積(q):
    if not 開('量綱乘積'):
        return None
    s = 正規(q)
    s = re.sub('(?i)\\bif (?=[a-z]+ has been)', '', s)
    因, 用 = ([], 0)
    for m in re.finditer(f'(?i)\\b(?:\\$)?{N} ([a-z]+) (?:a|an|per|each|every) ([a-z]+)\\b|\\$({N[1:-1]}) (?:per|a|an|each) ([a-z]+)\\b', s):
        if m.group(1):
            因.append((_F(m.group(1)), {_u(m.group(2)): 1, _u(m.group(3)): -1}, m.group(0)))
        else:
            因.append((_F(m.group(4)), {'$': 1, _u(m.group(5)): -1}, m.group(0)))
        用 += 1
    for m in re.finditer(f'(?i)\\b(?:working|worked|works|work|for) (?:for )?{N} ([a-z]+)\\b(?! (?:a|an|per|each|every)\\b)', s):
        因.append((_F(m.group(1)), {_u(m.group(2)): 1}, m.group(0)))
        用 += 1
    if len(因) < 3 or 用 != len(_數(s)):
        return None
    問 = re.sub('(?i)^.*?,?\\s*(?=how\\b)', '', _句(s)[-1]) if re.search('(?i)\\bhow\\b', _句(s)[-1]) else ''
    q2 = ' '.join(_句(s)[-2:]) if not 問 else 問
    if re.search('(?i)\\bhow much (?:money )?(?:has|have|did|does|will) (?:he|she|they|[A-Z][a-z]+) (?:earned|earn|make|made|get|got)\\b', q2) or re.search('(?i)\\bhow much has (?:he|she|they) earned\\b', s):
        目 = {'$': 1}
    else:
        return None
    dim, v = ({}, Fraction(1))
    for x, d, _ in 因:
        v *= x
        for k, e in d.items():
            dim[k] = dim.get(k, 0) + e
    dim = {k: e for k, e in dim.items() if e}
    if dim != 目:
        return None
    return _ok(v, ['短句：' + '；'.join((f"{t}（{'·'.join((f'{k}^{e}' for k, e in d.items()))}）" for _, d, t in 因)), '等式：全部相乘，單位消成 $', f'所求：{v}'])

def 分段率(q):
    if not 開('分段率'):
        return None
    s = 正規(q)
    m1 = re.search(f'(?i)\\bfor the first {N} ([a-z]+), (?:he|she|they|[A-Z][a-z]+) [a-z]+ \\${N} per ([a-z]+)\\.', s)
    m2 = re.search(f'(?i)\\b(?:for )?the (?:remaining|next|last) {N} ([a-z]+), (?:he|she|they|[A-Z][a-z]+) [a-z]+ {N}(?:%| percent) (more|less) per ([a-z]+)\\.', s)
    if not m1 or not m2 or (not _u(m1.group(2)) == _u(m1.group(4)) == _u(m2.group(2)) == _u(m2.group(5))):
        return None
    if not re.search('(?i)\\bhow much (?:total )?money does (?:he|she|they) make\\b|\\bhow much (?:money )?does (?:he|she|they) make in total\\b', _句(s)[-1]):
        return None
    if len(_數(s)) != 4:
        return None
    r1 = _F(m1.group(3))
    p = _F(m2.group(3)) / 100
    r2 = r1 * (1 + p if m2.group(4).lower() == 'more' else 1 - p)
    v = _F(m1.group(1)) * r1 + _F(m2.group(1)) * r2
    return _ok(v, [f'短句：段1 {m1.group(1)} {m1.group(2)} × {r1}', f"短句：段2 {m2.group(1)} {m2.group(2)} × {r1}×(1{('+' if m2.group(4).lower() == 'more' else '−')}{p})＝{r2}", f'所求：Σ＝{v}'])

def 帳後率(q):
    if not 開('帳後率'):
        return None
    s = 正規(q)
    句 = _句(s)
    率 = [i for i, x in enumerate(句) if re.fullmatch(f'(?i)it takes (?:her|him|them) {N} ([a-z]+) to [a-z]+(?: to)? (?:1|a|an) ([a-z]+)\\.', x)]
    if len(率) != 1 or 率[0] != len(句) - 2:
        return None
    m = re.fullmatch(f'(?i)it takes (?:her|him|them) {N} ([a-z]+) to [a-z]+(?: to)? (?:1|a|an) ([a-z]+)\\.', 句[率[0]])
    T, U, X = (_F(m.group(1)), m.group(2), m.group(3))
    mq = re.fullmatch('(?i)how many ([a-z]+) will it take (?:her|him|them) to [a-z]+(?: to)? (?:her|his|their|the|all (?:her|his|their)) ([a-z]+)(?: collection)?\\?', 句[-1])
    if not mq or not _同(mq.group(1), U) or (not (_同(mq.group(2), X) or mq.group(2).lower() == X.lower())):
        return None
    pr = {'her': 'she', 'him': 'he', 'them': 'they'}[re.search('(?i)takes (her|him|them)', 句[率[0]]).group(1).lower()]
    q2 = ' '.join(句[:率[0]]) + f' How many {X}s does {pr} have left?'
    r = A36.時序帳(q2)
    if r is None or r['status'] != 'ok':
        return None
    n = Fraction(r['value'])
    v = n * T
    return _ok(v, [x for x in r['過程'] if not x.startswith('答')] + [f'短句：每 1 {X} 花 {T} {U}', f'所求：{n}×{T}＝{v}'])
_K2 = f'(?:{_KX}|\\d+/\\d+ times)'

def _k2(w):
    return _K(re.sub('(?i)(\\d+/\\d+) times$', '\\1', w))

def 屬性關係網(q):
    if not 開('屬性關係網'):
        return None
    s = 正規(q)
    sp = _sp()
    句 = _句(s)
    問 = 句[-1]
    事 = 句[:-1]
    mc = re.fullmatch('(?i)if (.+?), ((?:what|how|calculate|find)\\b.+)', 問)
    if mc:
        事 = 事 + [mc.group(1)]
        問 = mc.group(2)
    var, eqs = ({}, [])
    人序 = []
    物 = [None]
    用 = 0

    def v(p, a):
        if p not in 人序:
            人序.append(p)
        if (p, a) not in var:
            var[p, a] = sp.Symbol(f'{p}_{a}')
        return var[p, a]

    def 物同(x):
        x = _單數(x.lower())
        if 物[0] is None:
            物[0] = x
        return 物[0] == x
    合分 = [False]
    人數 = [None]
    上對 = [None]
    for st in 事:
        上對[0] = None
        st = st.rstrip('.')
        st = re.sub('(?i)^from [A-Z][a-z]+ to [A-Z][a-z]+,\\s*', '', st)
        st = re.sub('^(?:Her|His|Their) (?:friend|sister|brother|cousin) (?=[A-Z])', '', st)
        mm = re.fullmatch(f'([A-Z][a-z]+) and (?:her|his|their) {N} friends came up with [a-z ,]+', st)
        if mm:
            人數[0] = 1 + int(_F(mm.group(2)))
            用 += 1
            continue
        if re.fullmatch('(?i)they combine all the [a-z]+ together and share them equally between themselves', st):
            合分[0] = True
            continue
        段 = []
        for i, p in enumerate(re.split(', who ', st)):
            if i == 0:
                段.append((None, p))
            else:
                prev = re.findall('\\b([A-Z][a-z]+)\\b', 段[-1][1])
                if not prev:
                    return None
                段.append((prev[-1], p))
        for 主, p in 段:
            for j, 子 in enumerate(re.split(' and (?=(?:twice|half|thrice|triple|double|\\d|[A-Z][a-z]+ [a-z]+ \\d))', p)):
                子 = 子.strip()
                ms = re.match('([A-Z][a-z]+) (?=[a-z]+ )', 子)
                if ms and ms.group(1) not in ('If', 'From'):
                    主 = ms.group(1)
                    子 = 子[ms.end():]
                if 主 is None:
                    return None
                子 = re.sub('^(?:collected|collects|has|have|had|owns|got) ', '', 子)
                m = re.fullmatch(f'{N} ([a-z]+) ([a-z]+)', 子)
                if m and 物同(m.group(3)):
                    eqs.append(sp.Eq(v(主, m.group(2)), _R(_F(m.group(1)))))
                    用 += 1
                    continue
                m = re.fullmatch(f'({_K2}) (?:as many ([a-z]+) ([a-z]+) as ([A-Za-z]+)(?: has| does| did| collected)?|the number of ([a-z]+) ([a-z]+)(?: collected by ([A-Z][a-z]+)| ([A-Z][a-z]+) [a-z]+)?)', 子)
                if m and _k2(m.group(1)) is not None:
                    a, x = (m.group(2), m.group(3)) if m.group(2) else (m.group(5), m.group(6))
                    t = m.group(4) or m.group(7) or m.group(8)
                    if t and t.lower() in ('she', 'he'):
                        t = next((pp for pp in reversed(人序) if pp != 主), None)
                    if t is None:
                        t = 上對[0] if 上對[0] else next((pp for pp in reversed(人序) if pp != 主), None)
                    if t is None or not 物同(x):
                        return None
                    上對[0] = t
                    eqs.append(sp.Eq(v(主, a), _R(_k2(m.group(1))) * v(t, a)))
                    用 += len(_數(m.group(1)))
                    continue
                m = re.fullmatch(f'{N} (more|fewer|less) ([a-z]+) ([a-z]+) than ([A-Z][a-z]+)', 子)
                if m and 物同(m.group(4)):
                    sg = 1 if m.group(2) == 'more' else -1
                    eqs.append(sp.Eq(v(主, m.group(3)), v(m.group(5), m.group(3)) + sg * _R(_F(m.group(1)))))
                    用 += 1
                    continue
                return None
    if not eqs:
        return None
    m = re.fullmatch("(?i)what's the total number of ([a-z]+) ([a-z]+) collected by the friends together\\?", 問)
    if m and 物同(m.group(2)):
        if 人數[0] is not None and 人數[0] != len(人序):
            return None
        目 = sum((v(p, m.group(1)) for p in list(人序)))
    elif 合分[0] and re.fullmatch('(?i)calculate the number of ([a-z]+) each gets\\.?', 問) and 物同(re.fullmatch('(?i)calculate the number of ([a-z]+) each gets\\.?', 問).group(1)):
        目 = sum(var.values()) / len(人序)
    else:
        return None
    if 用 != len(_數(s)):
        return None
    r = _解一(eqs, 目, list(var.values()))
    if r is None or r <= 0 or r.denominator != 1:
        return None
    return _ok(r, ['短句：變數＝(人, 屬性)', '等式：' + '；'.join((str(e) for e in eqs)), f'所求：{目}'])

def 價量對位(q):
    if not 開('價量對位'):
        return None
    s = 正規(q)
    句 = _句(s)
    if not re.fullmatch('(?i)how much (?:money )?did the (?:shop|store) (?:earn|make)(?: in total)?\\?', 句[-1]):
        return None
    價句 = [x for x in 句 if re.search('\\$\\d', x)]
    if len(價句) != 1:
        return None
    價 = {}
    for m in re.finditer(f'(?i)\\b(?:an? )?([a-z]+),? (?:which costs|for|that costs|costs) \\${N}(?: per [a-z]+| each)?', 價句[0]):
        價[_單數(m.group(1).lower())] = _F(m.group(2))
    mm = re.search(f'(?i)\\bsell {N} (?:bottles of |cans of |boxes of )?([a-z]+)((?:, {N} (?:bottles of |cans of |boxes of )?[a-z]+)*),? and {N} (?:bottles of |cans of |boxes of )?([a-z]+)\\b', s)
    if len(價) < 2 or not mm:
        return None
    量 = re.findall(f'(?i)\\b{N} (?:bottles of |cans of |boxes of )?([a-z]+)', mm.group(0))
    量 = {_單數(x.lower()): _F(n) for n, x in 量}
    種 = re.search(f'(?i)\\bthere are {N} kinds of\\b', s)
    if 種 and _F(種.group(1)) != len(價):
        return None
    if set(量) != set(價) or len(_數(s)) != len(價) + len(量) + (1 if 種 else 0):
        return None
    v = sum((量[k] * 價[k] for k in 價))
    _種 = list(價)
    __import__('事實旁路').吐表(q, 'A1三十八:價量對位', lambda: __import__('事實表句型').組成合計表('A1三十八 價量對位（樣板旁路）', _種, ['dollar'], [(量[k], i) for i, k in enumerate(_種)], 已知=[(i, 0, 價[k]) for i, k in enumerate(_種)], 每件需要=False))
    return _ok(v, ['短句：' + '；'.join((f'{k} {量[k]}×{價[k]}' for k in 價)), f'所求：Σ＝{v}'])

def 分項合計換單位(q):
    if not 開('分項合計換單位'):
        return None
    s = 正規(q)
    m = re.search(f'(?i)\\bspends {N} (minutes|hours|seconds) [a-z]+ [A-Za-z]+((?:, {N} \\2 (?:in|on) [A-Za-z]+)*),? and {N} \\2 (?:in|on) [A-Za-z]+\\.', s)
    mq = re.fullmatch('(?i)how many (hours|minutes|seconds) does (?:he|she|[A-Z][a-z]+) spend [a-z]+ the (?:\\d+ )?subjects\\?', _句(s)[-1])
    if not m or not mq:
        return None
    值 = [_F(x) for x in re.findall(f'\\b{N} {m.group(2)}\\b', m.group(0))]
    n = re.search('the (\\d+) subjects', mq.group(0))
    if n and int(n.group(1)) != len(值):
        return None
    if len(_數(s)) != len(值) + (1 if n else 0):
        return None
    U, U2 = (_單數(m.group(2).lower()), _單數(mq.group(1).lower()))
    if U == U2:
        k = Fraction(1)
    else:
        k = _換算(U2, U)
        if k is None:
            return None
    v = sum(值) / k
    return _ok(v, [f"短句：Σ＝{'＋'.join((str(x) for x in 值))}＝{sum(值)} {U}", f'短句：1 {U2}＝{k} {U}（知識庫 換算）', f'所求：{v}'])

def _換算(詞, 單位):
    import json
    import os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '知識庫', '換算.json')
    try:
        d = json.load(open(p, encoding='utf-8'))
    except Exception:
        return None
    for row in d.get('換算', []) if isinstance(d, dict) else d:
        if isinstance(row, dict) and 詞 in row.get('詞', []) and (row.get('換算', {}).get('單位') == 單位):
            try:
                return Fraction(str(row['換算']['值']))
            except Exception:
                return None
    return None

def 日段合計(q):
    if not 開('日段合計'):
        return None
    s = 正規(q)
    m0 = re.search('(?i)\\b[a-z]+ (?:twice|2 times) a day, once in the (morning|afternoon|evening) and once in the (morning|afternoon|evening)\\b', s)
    m1 = re.search(f'(?i)\\bin the (morning|afternoon|evening),? (?:she|he|they) [a-z]+ {N} ([a-z]+) and in the (morning|afternoon|evening),? (?:she|he|they) [a-z]+ {N} ([a-z]+)\\b', s)
    mq = re.search('(?i)\\bfor (?:a|one|1) (week|day)\\b.*?, how many ([a-z]+) will (?:she|he|they) [a-z]+\\?$', s)
    if not (m0 and m1 and mq) or {m0.group(1), m0.group(2)} != {m1.group(1), m1.group(4)} or (not (_同(m1.group(3), m1.group(6)) and _同(m1.group(3), mq.group(2)))):
        return None
    用 = 2 + (1 if re.search('\\bfor 1 ', mq.group(0)) else 0) + (1 if re.search('\\b2 times\\b', m0.group(0)) else 0)
    if 用 != len(_數(s)):
        return None
    天 = Fraction(1) if mq.group(1).lower() == 'day' else _換算('week', 'day')
    if 天 is None:
        return None
    日 = _F(m1.group(2)) + _F(m1.group(5))
    return _ok(日 * 天, [f'短句：一天＝{m1.group(2)}＋{m1.group(5)}＝{日}', f'短句：{mq.group(1)}＝{天} 天（知識庫 換算）', f'所求：{日}×{天}'])

def 總額反推單價(q):
    if not 開('總額反推單價'):
        return None
    s = 正規(q)
    m = re.search(f'(?i)\\bbought [a-z ]+? for \\${N} and {N} ([a-z]+) that cost the same(?: amount of money| price)?\\b', s)
    mt = re.search(f'(?i)\\b(?:she|he|they) spent a total of \\${N}\\b', s)
    mq = re.search('(?i)how much did (?:she|he|they|[A-Z][a-z]+) pay for each of the ([a-z]+)\\?$', s)
    if not (m and mt and mq) or not _同(m.group(3), mq.group(1)) or len(_數(s)) != 3:
        return None
    v = (_F(mt.group(1)) - _F(m.group(1))) / _F(m.group(2))
    if v <= 0:
        return None
    return _ok(v, [f'等式：{m.group(1)}＋{m.group(2)}·y＝{mt.group(1)}', f'所求：y＝{v}'])
族們 = (('價量對位', 價量對位), ('分項合計換單位', 分項合計換單位), ('日段合計', 日段合計), ('總額反推單價', 總額反推單價), ('最小成本組合', 最小成本組合), ('比例分配', 比例分配), ('量綱乘積', 量綱乘積), ('分段率', 分段率), ('帳後率', 帳後率), ('屬性關係網', 屬性關係網))
觸發詞 = {'分項合計換單位': {'subjects?'}, '價量對位': {'did the s'}}

def 試(q):
    if '--不要A1三十八樣板' in sys.argv:
        return None
    for 名, f in 族們:
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return (名, r)
    return None
if __name__ == '__main__':
    for x in sys.argv[1:]:
        if not x.startswith('--'):
            print(試(x))
