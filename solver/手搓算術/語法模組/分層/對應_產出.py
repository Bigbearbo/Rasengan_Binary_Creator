# -*- coding: utf-8 -*-
from . import 對應

def _率參(p):
    return p if len(p) == 4 else ['—'] + p

@對應.接('事實', '產出層', 開關名='翻譯')
def 率事實(t, s):
    from .轉換層 import 概, 未知
    w, c, p = (t.w, 概(s), s['參數'])
    if c == '速率':
        o, a, v, b = _率參(p)
        if v not in 未知:
            n = t.拆分母(b)[1]
            val = t.E(v, 率可=True)
            w.設(t.率(o, b, a, 建=True), val if n is None else w.除(val, n))
        return True
    if c in ('每組', '分配'):
        if p[2] not in 未知:
            w.設(t.率('—', p[0], p[1], 建=True), t.E(p[2], 率可=True))
        return True
    if t.開.get('翻譯'):
        if c == '時段' and len(p) == 4 and (p[2] not in 未知):
            w.記('時段', (str(p[0]), str(p[1])), t.E(p[2]), s.get('句號'), 單位=p[3])
            return True
        if c == '數量' and len(p) == 3 and (p[0] not in 未知):
            w.記('數量', (str(p[1]), str(p[2])), t.E(p[0]), s.get('句號'))
            return True
    return None

def _鏈量(t, o, u, 深=0):
    from .轉換層 import 換算率, 拒
    w = t.w
    if (o, u) in w.階段:
        return w.量(o, u)
    for 主, 活 in w.有記('時段'):
        if 主 == o:
            r = w.取('時段', (主, 活), 整筆=True)
            try:
                return r['值'] if str(r['單位']) == str(u) else w.乘(r['值'], 換算率(r['單位'], u))
            except 拒:
                r['用到'] = False
                continue
    if 深 >= 5:
        return None
    路 = []
    for (容, 分子), 率 in getattr(w, '每組表', {}).items():
        if 分子 != u:
            continue
        主, _, d = 容.rpartition(':')
        if 主 not in ('', o):
            continue
        下 = _鏈量(t, o, d, 深 + 1)
        if 下 is not None:
            路.append((w.乘(率, 下), (容, 分子)))
    if len(路) != 1:
        return None
    t.鏈用到率 = getattr(t, '鏈用到率', set()) | {路[0][1]}
    t.鏈主體 = getattr(t, '鏈主體', set()) | {o}
    return 路[0][0]

@對應.接('收尾', '產出層', 開關名='翻譯鏈')
def 主體的率都要用到(t):
    from .轉換層 import 拒
    for 容, 分子 in getattr(t.w, '每組表', {}):
        主 = 容.rpartition(':')[0]
        if 主 and 主 in getattr(t, '鏈主體', ()) and ((容, 分子) not in getattr(t, '鏈用到率', ())):
            raise 拒(f"有率沒用到：{主} 每 {容.rpartition(':')[2]} 的 {分子}")

@對應.接('所求', '產出層', 開關名='率當量')
def 率所求(t, c, p, 率可):
    from .轉換層 import 未知, 拒, 換算率
    w = t.w
    if t.開.get('翻譯') and c == '時段' and (len(p) == 4) and (p[2] in 未知):
        k = (str(p[0]), str(p[1]))
        if not w.有記('時段', k):
            同 = [x for x in w.有記('時段') if x[0] == k[0]]
            if len(同) != 1:
                raise 拒(f'沒有這段時間：{p[0]}／{p[1]}')
            k = 同[0]
        r = w.取('時段', k, 整筆=True)
        return r['值'] if str(r['單位']) == str(p[3]) else w.乘(r['值'], 換算率(r['單位'], p[3]))
    if c == '數量' and len(p) == 3 and (p[0] in 未知):
        k = (str(p[1]), str(p[2]))
        if t.開.get('翻譯') and (not w.有記('數量', k)):
            同 = [x for x in w.有記('數量') if x[0] == k[0]]
            k = 同[0] if len(同) == 1 else None
        if t.開.get('翻譯') and k is not None and w.有記('數量', k):
            return w.取('數量', k)
        if t.開.get('翻譯鏈') and isinstance(p[1], str):
            主們 = sorted({o for o, _ in w.階段} | {k2[0] for k2 in w.有記('時段')} | {容.rpartition(':')[0] for 容, _ in getattr(w, '每組表', {}) if ':' in 容})
            可 = [(o, r) for o in 主們 if '｜' not in str(o) for r in [_鏈量(t, o, p[1])] if r is not None]
            if len(可) == 1:
                return 可[0][1]
            raise 拒(f'接不出這個量：{p[1]}（{len(可)} 條路）')
        return None
    if t.開.get('翻譯鏈') and c == '產出' and (len(p) == 3) and (p[2] == '全部') and all((isinstance(x, str) for x in p[:2])):
        路 = []
        for (容, 分子), 率 in getattr(w, '每組表', {}).items():
            主, _, d = 容.rpartition(':')
            if 分子 == p[1] and 主 in ('', p[0]):
                下 = _鏈量(t, p[0], d, 1)
                if 下 is not None:
                    路.append(w.乘(率, 下))
                    t.鏈用到率 = getattr(t, '鏈用到率', set()) | {(容, 分子)}
                    t.鏈主體 = getattr(t, '鏈主體', set()) | {p[0]}
        if (p[0], p[1]) in w.階段:
            路.append(w.量(p[0], p[1]))
        if not 路:
            反 = [((容, 分子), 率) for (容, 分子), 率 in getattr(w, '每組表', {}).items() if 容.rpartition(':')[2] == p[1] and 容.rpartition(':')[0] in ('', p[0]) and (分子 != p[1])]
            if len(反) == 1 and (not getattr(t, '_反接中', False)):
                (容, 分子), 率 = 反[0]
                t._反接中 = True
                try:
                    上 = 率所求(t, '產出', [p[0], 分子, '全部'], 率可)
                finally:
                    t._反接中 = False
                t.鏈用到率 = getattr(t, '鏈用到率', set()) | {(容, 分子)}
                t.鏈主體 = getattr(t, '鏈主體', set()) | {p[0]}
                return w.除(上, 率)
            raise 拒(f'接不出這個量：{p[0]}／{p[1]}')
        return w.和(路)
    if t.開.get('翻譯鏈') and c == '產出' and (len(p) >= 2) and all((isinstance(x, str) for x in p[:2])):
        r = _鏈量(t, p[0], p[1])
        if r is None:
            raise 拒(f'接不出這個量：{p[0]}／{p[1]}')
        return r
    if c not in ('速率', '每組', '分配'):
        return None
    if not 率可 and (not t.開.get('率當量')):
        raise 拒(f'率沒有乘上量就當成量用：{c}')
    if c == '速率':
        o, a, v, b = _率參(p)
        return t.率(o, b, a, 建=t.可建) if v in 未知 else t.E(v, 率可=True)
    return t.率('—', p[0], p[1]) if p[2] in 未知 else t.E(p[2], 率可=True)

@對應.接('說', '產出層')
def 率說(s, 語):
    from .說 import 式說, _概
    c, p = (_概(s), s.get('參數', []))
    if c == '速率':
        o, a, v, b = _率參(p)
        if v in ('？', '?'):
            return None
        誰 = '' if o in ('—', '-') else f'{o}: '
        return f'{誰}{式說(v, 語)} {a} per {b}' if 語 == 'en' else f"{誰.replace(': ', '：')}每 {b} 有 {式說(v, 語)} {a}"
    if c in ('每組', '分配') and len(p) >= 3 and (p[2] not in ('？', '?')):
        return f'each {p[0]} has {式說(p[2], 語)} {p[1]}' if 語 == 'en' else f'每個{p[0]}有 {式說(p[2], 語)} {p[1]}'
    return None

@對應.接('說式', '產出層')
def 率說式(x, 語, 說):
    c, p = (x.get('概念'), x.get('參數', []))
    if c == '速率':
        o, a, v, b = _率參(p)
        if v in ('？', '?'):
            誰 = '' if o in ('—', '-') else f"{o}'s " if 語 == 'en' else f'{o}'
            return f'{誰}{a} per {b}' if 語 == 'en' else f'{誰}每 {b} 的{a}'
    if c in ('每組', '分配') and len(p) >= 3 and (p[2] in ('？', '?')):
        return f'the number of {p[1]} in each {p[0]}' if 語 == 'en' else f'每個{p[0]}的{p[1]}數'
    return None
