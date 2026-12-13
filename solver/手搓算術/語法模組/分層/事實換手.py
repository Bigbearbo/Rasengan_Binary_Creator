# -*- coding: utf-8 -*-
import re
_行 = re.compile('^\\s*(\\w+)\\((.*)\\)\\.(.*)$')
生產詞 = {'lay', 'produce', 'yield'}

def _分(s):
    out, d, cur = ([], 0, '')
    for ch in s:
        if ch == '(':
            d += 1
        elif ch == ')':
            d -= 1
        if ch == ',' and d == 0:
            out.append(cur.strip())
            cur = ''
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out

def _解(l):
    m = _行.match(l)
    if not m:
        return None
    return (m.group(1), _分(m.group(2)), m.group(3))

def _是數(s):
    return bool(re.fullmatch('-?\\d+(?:\\.\\d+)?(?:/\\d+)?', s or ''))

def 改(卡):
    卡 = list(卡)
    ps = [_解(l) for l in 卡]
    問 = next((p for p in ps if p and p[0] == 'ask'), None)
    if not 問 or not 問[1]:
        return (卡, [])
    m = re.match('have\\(([^,]+),\\s*([^,]+),\\s*\\?', 問[1][0])
    if not m:
        return (卡, [])
    S, U = (m.group(1).strip(), m.group(2).strip())

    def 有帳(X):
        for p in ps:
            if not p or p[0] in ('ask', '參考算法'):
                continue
            v, a, _ = p
            if v == 'have' and len(a) >= 2 and (a[0] == X) and (a[1] == U):
                return True
            if v in ('get', 'buy') and len(a) >= 2 and (a[0] == X) and (a[1] == U):
                return True
            if v == 'give' and len(a) >= 3 and (a[0] == X or a[1] == X) and (a[2] == U):
                return True
        return False
    if not 有帳(S):
        return (卡, [])
    人數 = {}
    for p in ps:
        if p and p[0] == 'have' and (len(p[1]) >= 3) and (p[1][1] in ('person', 'people')) and _是數(p[1][2]):
            人數[p[1][0]] = p[1][2]
    S收 = any((p and p[0] == 'get' and (len(p[1]) >= 4) and (p[1][0] == S) and (p[1][1] == U) for p in ps))
    共池 = {p[1][0] for p in ps if p and p[0] == 'change' and (len(p[1]) == 3) and (p[1][1] == U) and p[1][2].startswith('-')}
    記, 新 = ([], [])
    for l, p in zip(卡, ps):
        if not p:
            新.append(l)
            continue
        v, a, 尾 = p
        X = a[0] if a else None
        if X and X != S and (not 有帳(X)):
            if v == 'change' and len(a) == 3 and (a[1] == U) and (X in 共池):
                新.append(f'change({S}, {U}, {a[2]}).{尾}')
                記.append(f'A 共用一池：{v}({X}…) → {S} 的帳')
                continue
            if v == 'rate' and len(a) == 4 and (a[1] == U) and (a[3] == 'each') and (X in 人數):
                新.append(f'change({S}, {U}, mul(-{a[2]}, {人數[X]})).{尾}')
                記.append(f'A 共用一池：rate({X}…each)×{人數[X]} 人 → {S} 的帳')
                continue
            if v in 生產詞 and S收 and (len(a) == 3) and (a[1] == U) and _是數(a[2]):
                新.append(f'get({S}, {U}, {a[2]}, {X}).{尾}')
                記.append(f'B 收集者（暫解）：{v}({X}…) → {S} 收走')
                continue
        新.append(l)
    return (新, 記) if 記 else (卡, [])

def 載入(R, 是保留):
    out = {}
    for k, x in R.items():
        if 是保留(k):
            continue
        新, 記 = 改(x['卡'])
        if 記:
            out[k] = (新, 記)
    return out
