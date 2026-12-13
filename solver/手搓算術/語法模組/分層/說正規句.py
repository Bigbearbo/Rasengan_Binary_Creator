# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
_數字名 = ['z'] + [a + b for a in ('', 'b', 'c') for b in 'abcdefghjkmnpqrstuvwxy']
from .說 import 空

class 說不出(Exception):
    pass

def _名(*段):
    t = ' '.join((str(x) for x in 段 if x not in 空 and x not in ('？', '?')))
    t = t.lower()
    _w = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split()
    t = re.sub('\\b(' + '|'.join(_w) + ')\\b', lambda m: str(_w.index(m.group(1))), t)
    t = re.sub('\\b(?:thirty|forty|fifty|sixty|dozen|half|twice)\\b', ' ', t)
    t = re.sub('[^a-z0-9 -]+', ' ', t)
    t = re.sub('\\b(?:the|plus|minus|times|divided|by|of|up|to|above|is|are|has|have|than|more|fewer|less|as|many|much|unknown|and)\\b', ' ', t)
    t = re.sub('\\s+', ' ', t).strip()
    if not t:
        raise 說不出('名字是空的')
    return t

def _物(x):
    t = re.sub('[^a-z -]+', ' ', str(x).lower()).strip()
    t = re.sub('\\s+', ' ', t)
    if not t or len(t.split()) > 3 or t.split()[0] in ('of', 'times'):
        raise 說不出(f'物的名字說不出：{x}')
    return t + ('' if t.endswith('s') else 's')

def _複(x):
    t = str(x).strip()
    return t if t.endswith('s') or not re.fullmatch('[A-Za-z][A-Za-z -]*', t) else t + 's'

def _是數(v):
    return isinstance(v, str) and re.fullmatch('[+-]?\\d[\\d,]*(?:\\.\\d+)?%?|[+-]?\\d+/\\d+', v.strip()) is not None

def 列式(parsed):
    from .轉換層 import 概
    句, 名表, 步 = ([], {}, [0])

    def 登(key, 名):
        if 名 in 名表.values() and 名表.get(key) != 名:
            名 = 名 + ' ' + _數字名[len(名表) % (len(_數字名) - 1) + 1]
        名表[key] = 名
        return 名

    def 新步(物):
        步[0] += 1
        if 步[0] >= len(_數字名):
            raise 說不出('步數太多')
        return f'step {_數字名[步[0]]}'

    def 參(x, 物='units', 當名=None):
        c = 概(x) if isinstance(x, dict) else None
        if c is None:
            if not _是數(x) or str(x).strip().startswith('-'):
                raise 說不出(f'式子裡有說不出的值：{x}')
            if 當名:
                句.append(f'The {當名} is {str(x).strip()} {物}.')
                return (f'the {當名}', 物)
            return (str(x).strip(), 物)
        p = x['參數']
        r = None
        if c in ('擁有', '指代'):
            k = ('有', str(p[0]), str(p[1]), str(p[3]) if len(p) > 3 and c == '擁有' else '—')
            cand = [kk for kk in 名表 if kk[:3] == k[:3]]
            hit = k if k in 名表 else cand[0] if len(cand) == 1 else None
            if hit is None:
                if len(cand) > 1:
                    raise 說不出(f'式子引用的量不只一個：{p[0]}／{p[1]}')
                hit = k
                物表[k] = _物(p[1])
                登(k, _名(p[0], _複(p[1])))
                句.append(f'The {名表[k]} is an unknown number of {物表[k]}.')
            r = (f'the {名表[hit]}', 物表[hit])
        elif c == '預設值' and len(p) == 2 and (p[0] in ('？', '?')):
            k = ('預', str(p[1]).strip().lower())
            if k not in 名表:
                raise 說不出(f'式子引用的常識數卡上沒有：{p[1]}')
            r = (f'the {名表[k]}', 物表[k])
        elif c == '換算' and len(p) == 3 and isinstance(p[1], str) and isinstance(p[2], str):
            from .轉換層 import 換算率, 拒
            try:
                f = F(換算率(p[1], p[2]))
            except (拒, Exception) as e:
                raise 說不出(f'換算說不出：{p[1]}→{p[2]}')
            內, _ = 參(p[0], _物(p[1]))
            n = 當名 or 新步(_物(p[2]))
            if f >= 1 and f.denominator == 1:
                句.append(f'The {n} is {內} times {f.numerator}.')
            elif f.numerator == 1:
                句.append(f'The {n} is {內} divided by {f.denominator}.')
            else:
                raise 說不出('換算率不是整數倍')
            return (f'the {n}', _物(p[2]))
        elif c == '速率':
            o, a, v, b = p if len(p) == 4 else ['—'] + p
            cand = [kk for kk in 名表 if kk[0] == '率' and kk[2] == str(a) and (kk[3] == str(b)) and (o in 空 or kk[1] in (str(o), '—'))]
            if len(cand) != 1:
                raise 說不出(f'式子引用的率卡上沒有或不只一個：{a}／{b}')
            r = (f'the {名表[cand[0]]}', 物表[cand[0]])
        elif c == '單價':
            k = ('價', str(p[0]))
            if k not in 名表:
                raise 說不出(f'式子引用的單價卡上沒有：{p[0]}')
            r = (f'the {名表[k]}', 物表[k])
        if r is not None:
            if 當名:
                句.append(f'The {當名} is 1 times {r[0]}.')
                return (f'the {當名}', r[1])
            return r
        if c in ('加', '減', '乘', '除') and len(p) >= 2:
            rs = [參(y, 物) for y in p]
            u = next((uu for t, uu in rs if t.startswith('the ')), 物)
            n = 當名 or 新步(u)
            op = {'加': 'plus', '減': 'minus', '乘': 'times', '除': 'divided by'}[c]
            if c == '乘' and len(rs) == 2 and (not rs[0][0].startswith('the ')) and rs[1][0].startswith('the ') and ('/' in rs[0][0] or '%' in rs[0][0]):
                句.append(f'The {n} is {rs[0][0]} of {rs[1][0]}.')
            elif all((not t.startswith('the ') for t, _ in rs)):
                句.append(f'The {n} is {rs[0][0]}' + ''.join((f' {op} {t}' for t, _ in rs[1:])) + f' {物}.')
            else:
                句.append(f'The {n} is {rs[0][0]}' + ''.join((f' {op} {t}' for t, _ in rs[1:])) + '.')
            return (f'the {n}', u)
        raise 說不出(f'式子裡有還不會說的概念：{c}')
    物表 = {}
    from .轉換層 import 常識行
    parsed = 常識行(parsed)
    問 = [s for s in parsed if 概(s) == '問題']
    if len(問) != 1:
        raise 說不出('問題不是剛好一個')
    for s in parsed:
        c, p = (概(s), s.get('參數', []))
        if c == '問題':
            continue
        起 = len(句)
        if c == '擁有' and len(p) >= 3:
            k = ('有', str(p[0]), str(p[1]), str(p[3]) if len(p) > 3 else '—')
            u = _物(p[1])
            n = 登(k, _名(p[0], _複(p[1]), *([p[3]] if len(p) > 3 and p[3] not in 空 and (str(p[3]) not in ('start', '起', 'now', '現在')) else [])))
            物表[k] = u
            if p[2] in ('？', '?'):
                句.append(f'The {n} is an unknown number of {u}.')
            elif _是數(p[2]) and (not str(p[2]).startswith('-')):
                句.append(f'The {n} is {str(p[2]).strip()} {u}.')
            else:
                參(p[2], u, 當名=n)
        elif c == '速率' and len(p) >= 3:
            o, a, v, b = p if len(p) == 4 else ['—'] + p
            if not isinstance(b, str) or v in ('？', '?'):
                raise 說不出('率沒有值或分母不是單位')
            k = ('率', str(o) if o not in 空 else '—', str(a), str(b))
            u = _物(a)
            n = 登(k, _名(o, _複(a), 'per', b))
            物表[k] = u
            if _是數(v) and (not str(v).startswith('-')):
                句.append(f'The {n} is {str(v).strip()} {u}.')
            else:
                參(v, u, 當名=n)
        elif c == '單價' and len(p) >= 2 and _是數(p[1]):
            k = ('價', str(p[0]))
            n = 登(k, _名(p[0], 'price'))
            物表[k] = 'dollars'
            句.append(f'The {n} is {str(p[1]).strip()} dollars.')
        elif c == '未讀':
            continue
        elif c == '預設值' and len(p) == 2 and _是數(p[0]):
            k = ('預', str(p[1]).strip().lower())
            n = 登(k, _名(p[1]))
            物表[k] = 'units'
            句.append(f'Common knowledge: The {n} is {str(p[0]).strip()} units.')
        elif c == '方程' and len(p) == 2:
            左, u = 參(p[0])
            if not 左.startswith('the '):
                raise 說不出('等式左邊只是一個數')
            參(p[1], u, 當名=左[4:])
        else:
            raise 說不出(f'這種事實還不會用列式說：{c}')
        if s.get('出處') == '常識' and len(句) == 起 + 1 and (not 句[-1].startswith('Common knowledge')):
            句[-1] = 'Common knowledge: ' + 句[-1]
    q0 = 問[0]['參數'][0]
    r, u = 參(q0, 當名='answer' if isinstance(q0, dict) and 概(q0) in ('加', '減', '乘', '除') and ('answer' not in 名表.values()) else None)
    if not r.startswith('the '):
        raise 說不出('所求只是一個字面數')
    句.append(f'What is {r}?')
    return 句

def 事件(parsed):
    from .轉換層 import 概
    句 = []
    N = lambda x: re.sub('[^A-Za-z -]+', ' ', str(x)).strip().title() or (_ for _ in ()).throw(說不出('名字說不出'))
    for s in parsed:
        c, p = (概(s), s.get('參數', []))
        if c == '擁有' and len(p) >= 3 and _是數(p[2]) and (not str(p[2]).startswith('-')) and (len(p) < 4 or p[3] in 空 or str(p[3]) in ('start', '起')):
            句.append(f'{N(p[0])} has {p[2]} {_物(p[1])}.')
        elif c == '變化' and len(p) >= 3 and _是數(p[2]):
            v = str(p[2]).strip()
            句.append(f"{N(p[0])} {('loses' if v.startswith('-') else 'gets')} {v.lstrip('+-')} {_物(p[1])}.")
        elif c == '移轉' and len(p) >= 4 and _是數(p[3]):
            句.append(f'{N(p[0])} gives {p[3]} {_物(p[2])} to {N(p[1])}.')
        elif c == '比較倍' and len(p) == 4 and _是數(p[3]):
            句.append(f'{N(p[0])} has {p[3]} times as many {_物(p[2])} as {N(p[1])}.')
        elif c == '比較差' and len(p) == 4 and _是數(p[3]):
            v = str(p[3]).strip()
            句.append(f"{N(p[0])} has {v.lstrip('+-')} {('fewer' if v.startswith('-') else 'more')} {_物(p[2])} than {N(p[1])}.")
        elif c == '每組' and len(p) >= 3 and _是數(p[2]):
            句.append(f'Each {_物(p[0])[:-1]} has {p[2]} {_物(p[1])}.')
        elif c == '問題':
            q = p[0]
            qc = 概(q) if isinstance(q, dict) else None
            if qc == '擁有':
                句.append(f"How many {_物(q['參數'][1])} does {N(q['參數'][0])} have?")
            elif qc == '加' and all((isinstance(y, dict) and 概(y) == '擁有' for y in q['參數'])) and (len({y['參數'][1] for y in q['參數']}) == 1) and (len(q['參數']) >= 2):
                誰 = [N(y['參數'][0]) for y in q['參數']]
                句.append(f"How many {_物(q['參數'][0]['參數'][1])} do {', '.join(誰[:-1])} and {誰[-1]} have in total?")
            elif qc == '減' and len(q['參數']) == 2 and all((isinstance(y, dict) and 概(y) == '擁有' for y in q['參數'])) and (q['參數'][0]['參數'][1] == q['參數'][1]['參數'][1]):
                句.append(f"How many more {_物(q['參數'][0]['參數'][1])} does {N(q['參數'][0]['參數'][0])} have than {N(q['參數'][1]['參數'][0])}?")
            else:
                raise 說不出('這種問法還不會用事件說')
        else:
            raise 說不出(f'這種事實還不會用事件說：{c}')
    if not 句 or not 句[-1].endswith('?'):
        句.sort(key=lambda t: t.endswith('?'))
    return 句

def 說得通(parsed, 寫法='列式', 開=None, 原答=None):
    from . import 正規句 as R, 轉換層 as C
    try:
        句 = {'列式': 列式, '事件': 事件}[寫法](parsed)
    except 說不出 as e:
        return {'說不出': str(e)}
    if 原答 is None:
        r0 = C.答(parsed, 開=開 or C.全功能)
        if r0['status'] != 'ok':
            return {'說不出': '卡自己算不出：' + str(r0.get('reason'))}
        原答 = r0['value']
    卡 = R.讀(句)
    未 = [s['參數'][0] for s in 卡 if s['概念'] == '未讀']
    if 未:
        return {'說不出': '說出來的句子自己讀不回去：' + 未[0], '句': 句}
    r = C.答(卡, 開=C.寬)
    if r['status'] != 'ok':
        return {'說不出': '讀回去算不出：' + str(r.get('reason')), '句': 句}
    if F(r['value']) != F(原答):
        return {'說不出': f"讀回去答案不一樣（{r['value']} ≠ {原答}）", '句': 句}
    return {'句': 句, '答': r['value']}
