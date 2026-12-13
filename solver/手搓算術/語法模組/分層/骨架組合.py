# -*- coding: utf-8 -*-
import json, re, sys, itertools, collections, glob
from fractions import Fraction as F
from pathlib import Path
from 分層 import 正版卡翻譯 as T
from 分層 import 兩層組式 as Z
from 說式 import 數 as _說數
呼, _切 = (T.呼, T._切)
_夾 = Path(__file__).resolve().parent
表檔 = _夾 / '骨架表.json'
算 = {'add': '加', 'sub': '減', 'mul': '乘', 'div': '除'}
率類 = {'rate', 'price', 'speed', 'cost', 'pay', 'earn', 'charge', 'wage', 'salary'}
時標 = {'-': '-', '': '-', 'start': '起', 'begin': '起', 'before': '起', 'first': '起', 'initially': '起', 'originally': '起', 'end': '末', 'after': '末', 'now': '末', 'left': '末', 'final': '末', 'finally': '末', 'each': '每', 'per': '每'}
_問 = ('?', '？')
門檻預設 = 2

def _數值(s):
    try:
        return _說數.數值(s)
    except Exception:
        m = re.fullmatch('\\$?(-?\\d[\\d,]*(?:\\.\\d+)?)/(\\d+(?:\\.\\d+)?)', str(s).strip())
        if m:
            return F(m.group(1).replace(',', '')) / F(m.group(2))
        return None

def _值格(t):
    for j, a in enumerate(t):
        if j >= 2 and (not isinstance(a, 呼)) and Z.是數(a):
            return j
    return None

def _正(x):
    return Z.單數(str(x)) if not isinstance(x, 呼) else None

class _符:

    def __init__(self, 主, U):
        self.主, self.U = (主, U)
        self.人, self.單 = ({}, {})

    def 主人(self, x):
        return 'O' if x == self.主 else '*'

    def 單位(self, x):
        if x == self.U:
            return 'U'
        return self.單.setdefault(x, f'u{len(self.單) + 1}')

    def 第四(self, x):
        if x is None:
            return '*'
        if x == self.U or x in self.單:
            return self.單位(x)
        return '*'

def _葉鍵(名, 主人, 單位, 第四, 符):
    類 = '率' if 名 in 率類 else '量'
    return f'{類}[{符.主人(主人)},{符.單位(單位)},{符.第四(第四)}]'

def 卡行(lines, 標=False):
    asks, 事, 參 = ([], [], None)
    for i, l in enumerate(lines):
        raw = str(l).strip()
        if raw.startswith('參考算法('):
            body = raw[len('參考算法('):]
            k = body.rfind(')')
            try:
                參 = _切(body[:k])
            except Exception:
                參 = None
            continue
        try:
            k = T.J._body_end(raw)
            t = _切(raw[:k])
        except Exception:
            continue
        if not isinstance(t, 呼):
            continue
        if 標 and t.名 != 'ask':
            t = _說數.標行(t, raw)
        (asks if t.名 == 'ask' else 事).append((i, t))
    Q = asks[0][1][0] if len(asks) == 1 and len(asks[0][1]) == 1 and isinstance(asks[0][1][0], 呼) else None
    return (Q, 事, 參)

def _所求(Q):
    if Q is None or len(Q) < 3 or isinstance(Q[0], 呼) or isinstance(Q[1], 呼) or (str(Q[2]).strip() not in _問):
        return None
    return (Q.名, _正(Q[0]), _正(Q[1]), _正(Q[3]) if len(Q) > 3 else None)

def 挖一張(lines):
    Q, 事, 參 = 卡行(lines)
    q = _所求(Q)
    if q is None or 參 is None:
        return (None, '沒有所求或參考算法')
    _, 主, U, _ = q
    符 = _符(主, U)
    有數 = {i: t for i, t in 事 if _值格(t) is not None}
    用 = []

    def 先收單位(e):
        if isinstance(e, 呼):
            if e.名 in 算:
                for a in e:
                    先收單位(a)
            elif len(e) >= 2:
                符.單位(_正(e[1]))
    先收單位(參)

    def 走(e):
        if isinstance(e, 呼):
            if e.名 in 算:
                if len(e) < 2 or (e.名 in ('sub', 'div') and len(e) != 2):
                    raise ValueError('運算參數數目不對')
                子 = [走(a) for a in e]
                if e.名 in ('add', 'mul'):
                    子 = sorted(子)
                return f"{算[e.名]}({','.join(子)})"
            if not any((str(a).strip() in _問 for a in e if not isinstance(a, 呼))) or len(e) < 3:
                raise ValueError(f'葉子不是引用：{e.名}')
            主人, 單位 = (_正(e[0]), _正(e[1]))
            第四 = _正(e[3]) if len(e) > 3 else None
            中 = [i for i, t in 有數.items() if t.名 == e.名 and _正(t[0]) == 主人 and (_正(t[1]) == 單位)]
            if len(中) > 1:
                中 = [i for i in 中 if (_正(有數[i][3]) if len(有數[i]) > 3 else None) == 第四]
            if len(中) != 1:
                raise ValueError(f'葉子對不到唯一事實行：{e.名}({主人}, {單位})')
            用.append(中[0])
            return _葉鍵(e.名, 主人, 單位, 第四, 符)
        s = str(e).strip()
        if Z.是數(s) and Z.數值(s) in (1, 100):
            return s
        raise ValueError(f'字面數 {s}')
    try:
        鍵 = 走(參)
    except Exception as ex:
        return (None, str(ex))
    if not isinstance(參, 呼) or 參.名 not in 算:
        return (None, '參考算法不是運算')
    if sorted(用) != sorted(有數) or len(set(用)) != len(用):
        return (None, '有數的事實行沒有剛好各用一次')
    return (標準形(鍵), '收')

def 量綱(樹):
    if 樹[0] == '數':
        return collections.Counter()
    if 樹[0] == '葉':
        _, 類, _, 單, 四 = 樹
        c = collections.Counter({單: 1})
        if 類 == '率':
            if not (四 == 'U' or re.fullmatch('u\\d+', 四)):
                return None
            c[四] -= 1
        return +c if all((v >= 0 for v in c.values())) else c
    子 = [量綱(x) for x in 樹[2]]
    if any((s is None for s in 子)):
        return None
    淨 = lambda c: {k: v for k, v in c.items() if v}
    if 樹[1] in ('加', '減'):
        return 子[0] if all((淨(s) == 淨(子[0]) for s in 子)) else None
    c = collections.Counter()
    for j, s in enumerate(子):
        for k, v in s.items():
            c[k] += -v if 樹[1] == '除' and j == 1 else v
    return c

def 量綱通(鍵):
    try:
        c = 量綱(_解析骨架(鍵))
    except Exception:
        return False
    return c is not None and {k: v for k, v in c.items() if v} == {'U': 1}

def 標準形(鍵):
    us = sorted(set(re.findall('u\\d+', 鍵)), key=lambda s: int(s[1:]))
    if len(us) > 5:
        return 鍵
    最 = None
    for perm in itertools.permutations(range(1, len(us) + 1)):
        對 = {u: f'v{p}' for u, p in zip(us, perm)}
        k = re.sub('u\\d+', lambda m: 對[m.group(0)], 鍵)
        k = 重排(k).replace('v', 'u')
        if 最 is None or k < 最:
            最 = k
    return 最

def 重排(k):
    t = _解析骨架(k)

    def 印(x):
        if x[0] == 'op':
            子 = [印(c) for c in x[2]]
            if x[1] in ('加', '乘'):
                子 = sorted(子)
            return f"{x[1]}({','.join(子)})"
        if x[0] == '葉':
            return f'{x[1]}[{x[2]},{x[3]},{x[4]}]'
        return str(x[1])
    return 印(t)

def _開發卡():
    卡夾 = _夾.parent / '正版卡'
    檔 = [卡夾 / '正版卡_共用.jsonl'] + sorted((Path(p) for p in glob.glob(str(卡夾 / '批次*_寫手A.jsonl'))))
    見, out = (set(), [])
    for f in 檔:
        m = re.match('批次(\\d+)_', f.name)
        保留 = m and (int(m.group(1)) == 2 or int(m.group(1)) >= 25)
        for l in f.read_text(encoding='utf-8').splitlines():
            if not l.strip():
                continue
            x = json.loads(l)
            if x['題號'] in 見:
                continue
            見.add(x['題號'])
            if not 保留:
                out.append(x)
    return out

def 挖(門檻=門檻預設, 寫=True):
    from 分層 import 拆所求 as S
    計, 例, 不收, 卡們 = (collections.Counter(), {}, collections.Counter(), {})
    for x in _開發卡():
        原參 = [l for l in x['卡'] if str(l).strip().startswith('參考算法(')]
        ls, 參行, _ = S.拆卡(list(x['卡']))
        ls = list(ls) + (原參[-1:] if 原參 else [參行] if 參行 else [])
        鍵, why = 挖一張(ls)
        if 鍵 is None:
            不收[why.split('：')[0]] += 1
            continue
        計[鍵] += 1
        例.setdefault(鍵, []).append(x['題號'])
        卡們[x['題號']] = (ls, 參考值(ls))
    合 = []
    for k, c in 計.most_common():
        if c < 門檻 or not 量綱通(k):
            continue
        好 = 壞 = 0
        for t in 例[k]:
            ls, exp = 卡們[t]
            Q, 事, _ = 卡行([l for l in ls if not str(l).strip().startswith('參考算法(')])
            q = _所求(Q)
            vs, _ = 套一條(k, 事, q[1], q[2])
            if len(vs) == 1:
                好 += next(iter(vs)) == exp
                壞 += next(iter(vs)) != exp
        if 好 >= 2 and 壞 == 0:
            合.append((k, c))
    登 = [{'編號': n + 1, '骨架': k, '次數': c, '例': 例[k][:5]} for n, (k, c) in enumerate(合)]
    if 寫:
        表檔.write_text(json.dumps({'_說明': '骨架組合.py 挖出的骨架（只用開發卡：共用＋批次 1～24，不含批次 2）；次數 ≥ 門檻才登記', '門檻': 門檻, '收卡': sum(計.values()), '骨架種類': len(計), '骨架': 登}, ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')
    return (計, 登, 不收)

def _解析骨架(s):
    s = s.strip()
    m = re.match('^(加|減|乘|除)\\((.*)\\)$', s)
    if m:
        body, 深, 段, 起 = (m.group(2), 0, [], 0)
        for j, ch in enumerate(body):
            if ch in '([':
                深 += 1
            elif ch in ')]':
                深 -= 1
            elif ch == ',' and 深 == 0:
                段.append(body[起:j])
                起 = j + 1
        段.append(body[起:])
        return ('op', m.group(1), [_解析骨架(x) for x in 段])
    m = re.match('^(量|率)\\[(.*?),(.*?),(.*?)\\]$', s)
    if m:
        return ('葉', *m.groups())
    return ('數', F(s))

def _葉們(樹, 出):
    if 樹[0] == 'op':
        for c in 樹[2]:
            _葉們(c, 出)
    elif 樹[0] == '葉':
        出.append(樹)
    return 出

def _算(樹, 值):
    if 樹[0] == '數':
        return 樹[1]
    if 樹[0] == '葉':
        return 值[id(樹)]
    vs = [_算(c, 值) for c in 樹[2]]
    if 樹[1] == '加':
        return sum(vs, F(0))
    if 樹[1] == '乘':
        p = F(1)
        for v in vs:
            p *= v
        return p
    a, b = vs
    if 樹[1] == '減':
        return a - b
    if b == 0:
        raise ZeroDivisionError
    return a / b

def _符合(葉, t, 綁, 主, U):
    _, 類, 主s, 單s, 四s = 葉
    if ('率' if t.名 in 率類 else '量') != 類 or len(t) < 3:
        return None
    主人, 單位 = (_正(t[0]), _正(t[1]))
    第四 = _正(t[3]) if len(t) > 3 and _值格(t) != 3 else None
    b = dict(綁)

    def 綁一(sym, w, 固):
        if sym in 固:
            return 固[sym] == w
        if sym in b:
            return b[sym] == w
        if w in b.values() or w in 固.values():
            return False
        b[sym] = w
        return True
    if (主s == 'O') != (主人 == 主):
        return None
    if 單s == 'U':
        if 單位 != U:
            return None
    elif 單位 == U or not 綁一(單s, 單位, {}):
        return None
    if 四s in ('U',) or re.fullmatch('u\\d+', 四s):
        if 四s == 'U':
            if 第四 != U:
                return None
        elif not 綁一(四s, 第四, {}):
            return None
    return b

def 套一條(骨, 事, 主, U):
    樹 = _解析骨架(骨)
    葉們 = _葉們(樹, [])
    有數 = [(i, t) for i, t in 事 if _值格(t) is not None]
    if len(有數) != len(葉們):
        return (set(), [])
    值們, 指派們 = (set(), [])

    def 配(k, 剩, 綁, 值):
        if len(值們) > 1 or len(指派們) > 50:
            return
        if k == len(葉們):
            try:
                v = _算(樹, 值)
            except ZeroDivisionError:
                return
            值們.add(v)
            指派們.append(dict(綁))
            return
        for j, (i, t) in enumerate(剩):
            b = _符合(葉們[k], t, 綁, 主, U)
            if b is None:
                continue
            v = _數值(t[_值格(t)])
            if v is None:
                continue
            值[id(葉們[k])] = v
            配(k + 1, 剩[:j] + 剩[j + 1:], b, 值)
    配(0, 有數, {}, {})
    return (值們, 指派們)
_表快取 = None

def 骨架表():
    global _表快取
    if _表快取 is None:
        try:
            _表快取 = json.loads(表檔.read_text(encoding='utf-8'))['骨架']
        except Exception:
            _表快取 = []
    return _表快取

def 答(lines, 表=None):
    Q, 事, _ = 卡行([l for l in lines if not str(l).strip().startswith('參考算法(')], 標=True)
    q = _所求(Q)
    if q is None:
        return {'status': '拒', 'reason': '骨架組合：所求不是 P(主, 單位, ?, 標)'}
    _, 主, U, _ = q
    if any((isinstance(a, 呼) for _, t in 事 for a in t)):
        return {'status': '拒', 'reason': '骨架組合：卡上有中間量行（交給前面的積木）'}
    中 = []
    for g in 表 if 表 is not None else 骨架表():
        值們, 指派 = 套一條(g['骨架'], 事, 主, U)
        if len(值們) > 1:
            return {'status': '拒', 'reason': f"骨架組合：骨架 #{g['編號']} 指派不唯一、值不同"}
        if 值們:
            中.append((g, next(iter(值們)), 指派[0]))
    if not 中:
        return {'status': '拒', 'reason': '骨架組合：沒有骨架套得上'}
    if len({v for _, v, _ in 中}) > 1:
        return {'status': '拒', 'reason': '骨架組合：兩條骨架給的值不同'}
    g, v, 綁 = 中[0]
    if v <= 0:
        return {'status': '拒', 'reason': '骨架組合：答案不是正數'}
    if Z.非整數不行(v, U):
        return {'status': '拒', 'reason': f'骨架組合：{U} 的個數不是整數'}
    r = {'status': 'ok', 'value': Z._分(v), '積木': '骨架組合', '依據': f"套骨架 #{g['編號']}：{g['骨架']}（綁定 {綁}；教材例 {', '.join(g['例'][:3])}）"}
    return _說數.交(r, None, v, 格式=Z._分)

def 參考值(lines):
    Q, 事, 參 = 卡行(lines)
    if 參 is None:
        return None
    有數 = {i: t for i, t in 事 if _值格(t) is not None}

    def 值(e):
        if isinstance(e, 呼):
            if e.名 in 算:
                vs = [值(a) for a in e]
                if e.名 == 'add':
                    return sum(vs, F(0))
                if e.名 == 'mul':
                    p = F(1)
                    for v in vs:
                        p *= v
                    return p
                return vs[0] - vs[1] if e.名 == 'sub' else vs[0] / vs[1]
            中 = [t for t in 有數.values() if t.名 == e.名 and _正(t[0]) == _正(e[0]) and (_正(t[1]) == _正(e[1]))]
            if len(中) > 1:
                中 = [t for t in 中 if (_正(t[3]) if len(t) > 3 else None) == (_正(e[3]) if len(e) > 3 else None)]
            if len(中) != 1:
                raise ValueError('對不到')
            return _數值(中[0][_值格(中[0])])
        return _數值(e)
    try:
        return 值(參)
    except Exception:
        return None

def 換數字(lines, 函):
    out = []
    for l in lines:
        raw = str(l)
        if raw.strip().startswith(('ask(', '參考算法(')):
            out.append(raw)
            continue
        try:
            k = T.J._body_end(raw.strip())
            t = _切(raw.strip()[:k])
        except Exception:
            out.append(raw)
            continue
        j = _值格(t) if isinstance(t, 呼) else None
        if j is None:
            out.append(raw)
            continue
        舊 = str(t[j]).strip()
        v = _數值(舊)
        新 = Z._分(函(v)) if v is not None else 舊
        頭, 尾 = (raw.strip()[:k], raw.strip()[k:])
        段 = [s for s in re.split('(,\\s*)', 頭)]
        參數 = []
        深, 起 = (0, 頭.index('(') + 1)
        for p, ch in enumerate(頭):
            if ch in '([':
                深 += 1
            elif ch in ')]':
                深 -= 1
            if ch == ',' and 深 == 1 or (ch == ')' and 深 == 0):
                參數.append((起, p))
                起 = p + 1
        a, b = 參數[j]
        原 = 頭[a:b]
        頭 = 頭[:a] + 原.replace(舊, 新, 1) + 頭[b:]
        out.append(頭 + 尾)
    return out
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '挖':
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 門檻預設
        計, 登, 不收 = 挖(n)
        print(f'收卡 {sum(計.values())}、骨架 {len(計)} 種、登記（≥{n} 次）{len(登)} 種')
        for g in 登[:15]:
            print(f"  #{g['編號']} ×{g['次數']}  {g['骨架']}  例 {g['例'][:3]}")
        print('不收原因：', 不收.most_common(8))
