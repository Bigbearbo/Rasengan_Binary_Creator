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
_單位別 = {'dollar': '$', 'dollars': '$', 'hr': 'hour', 'hrs': 'hour', 'min': 'minute', 'mins': 'minute'}

def _u(w):
    w = w.lower()
    w = _單位別.get(w, w)
    return _單數(w) if w != '$' else '$'
_K2 = f'(?:{_KX}|\\d+/\\d+ times)'

def _k2(w):
    return _K(re.sub('(?i)(\\d+/\\d+) times$', '\\1', w))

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
族們 = ()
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
