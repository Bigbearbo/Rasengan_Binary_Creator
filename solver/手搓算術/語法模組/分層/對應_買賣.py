# -*- coding: utf-8 -*-
from . import 對應
from . import 買賣層 as M

@對應.接('事實', '買賣層', 開關名='量詞單價')
def 買賣事實(t, s):
    from .轉換層 import 概, 未知, 空, 拒
    w, c, p = (t.w, 概(s), s['參數'])
    if c == '成本':
        o, i, v = p[:3]
        M.花費(w, o, i, None if v in 未知 else t.E(v))
        t.動過.add((o, M.錢))
        return True
    if c in ('購買', '賣出'):
        o, i, n, pr = p[:4]
        n = None if n in 未知 else t.E(n)
        if 概(pr) in ('單價', '速率') or (概(pr) is None and pr not in 未知 and (pr not in 空)):
            try:
                pr = t.E(pr, 率可=True)
            except 拒:
                pr = None
        else:
            pr = None
        if c == '購買':
            M.購買(w, o, i, w.未知數('買量') if n is None else n, pr)
        else:
            M.賣出(w, o, i, n, pr)
        t.動過 |= {(o, i), (o, M.錢)}
        return True
    if c == '單價':
        if p[1] not in 未知:
            價 = t.E(p[1], 率可=True)
            n = _一組幾個(p, s.get('原文'))
            if n is not None:
                if not t.開.get('量詞單價'):
                    raise 拒(f'單價的單位是一{p[2]}，沒換成每一個：{p[0]}')
                價 = w.除(價, n)
            M.單價(w, p[0], 價)
        return True
    return None

def _一組幾個(p, 原文):
    from .產出層 import 組大小
    if len(p) < 3 or not isinstance(p[2], str) or p[2].strip().lower() in ('', '—', '-', str(p[0]).lower()):
        return None
    if str(p[0]).strip().lower().startswith(p[2].strip().lower().rstrip('s') + ' '):
        return None
    return 組大小(p[2].strip().lower().rstrip('s') if p[2].strip().lower() not in ('dozens',) else 'dozen', 原文) or 組大小(p[2].strip().lower(), 原文)

@對應.接('所求', '買賣層', 開關名='翻譯')
def 買賣所求(t, c, p, 率可):
    from .轉換層 import 未知, 拒
    w = t.w
    if c == '單價':
        if p[1] not in 未知:
            return t.E(p[1], 率可=True)
        if not t.可建 and (not any((k[0] == p[0] for k in M._帳(w)['價']))):
            raise 拒(f'沒有這個單價：{p[0]}')
        return M.價(w, p[0])
    if t.開.get('翻譯') and c in ('營收', '利潤', '成本') and (len(p) >= 1) and isinstance(p[0], str) and all((q in ('—', '-', '', None) for q in p[1:])):
        try:
            return {'營收': M.營收, '利潤': M.利潤, '成本': M.成本}[c](w, p[0])
        except (ValueError, KeyError) as e:
            raise 拒(f'{c}算不出：{e}')
    if c == '成本':
        hit = [m for a, i, _, m in M._帳(w)['買'] if a == p[0] and i == p[1]]
        if not hit:
            raise 拒(f'沒有這筆成本：{p[0]}／{p[1]}')
        return w.和(hit)
    return None

@對應.接('說', '買賣層')
def 買賣說(s, 語):
    from .說 import 式說, _概
    c, p = (_概(s), s.get('參數', []))
    if c == '單價' and len(p) >= 2 and (p[1] not in ('？', '?')):
        return f'one {p[0]} costs {式說(p[1], 語)}' if 語 == 'en' else f'一個{p[0]}賣 {式說(p[1], 語)}'
    if c in ('購買', '賣出') and len(p) >= 3:
        量 = 'some' if p[2] in ('？', '?') else 式說(p[2], 語)
        if 語 == 'en':
            return f"{p[0]} {('buys' if c == '購買' else 'sells')} {量} {p[1]}"
        return f"{p[0]}{('買' if c == '購買' else '賣')}了 {('一些' if p[2] in ('？', '?') else 量)} {p[1]}"
    return None

@對應.接('說式', '買賣層')
def 買賣說式(x, 語, 說):
    if x.get('概念') == '單價' and len(x.get('參數', [])) >= 2 and (x['參數'][1] in ('？', '?')):
        return f"the price of one {x['參數'][0]}" if 語 == 'en' else f"一個{x['參數'][0]}的價錢"
    return None
