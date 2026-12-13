# -*- coding: utf-8 -*-
import re
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent.parent / '資訊句')]
import 解析 as J
_已知 = set(J.ZH)
_值字 = re.compile('^-?\\$?\\d[\\d,]*(\\.\\d+)?(/\\d+)?%?$')

class 呼(list):

    def __init__(self, 名, 參):
        super().__init__(參)
        self.名 = 名
兩字述詞 = '--不要A2兩字述詞' not in sys.argv
_名式 = re.compile('^([A-Za-z_][\\w\\-]*)\\s*\\(')
_名式兩字 = re.compile('^([A-Za-z][A-Za-z\\-]*(?: [A-Za-z][A-Za-z\\-]*){0,2})\\s*\\(')

def _切(s):
    s = s.strip()
    m = _名式.match(s) or (兩字述詞 and _名式兩字.match(s)) or None
    if not m or not s.endswith(')'):
        return s
    名, 裡 = (m.group(1), s[m.end():-1])
    參, 深, 起, 引 = ([], 0, 0, None)
    for i, ch in enumerate(裡):
        if 引:
            if ch == 引:
                引 = None
            continue
        if ch in '"「':
            引 = '"' if ch == '"' else '」'
        elif ch in '([':
            深 += 1
        elif ch in ')]':
            深 -= 1
        elif ch == ',' and 深 == 0:
            參.append(裡[起:i])
            起 = i + 1
    參.append(裡[起:])
    return 呼(名, [_切(x) for x in 參 if x.strip() != '' or len(參) > 1])

def _印(x):
    if isinstance(x, 呼):
        return f"{x.名}({', '.join((_印(a) for a in x))})"
    return str(x).strip()

def _是值(a):
    return isinstance(a, 呼) or str(a).strip() in ('?', '？') or bool(_值字.match(str(a).strip()))

def _可(名, n):
    if 名 not in _已知:
        return False
    zh = J.ZH[名]
    if zh in J.NARY:
        return n >= 2
    return n in J.ARITY.get(zh, [])
統計 = {}

def _記(k):
    統計[k] = 統計.get(k, 0) + 1

def _翻(x, 頂=False):
    if not isinstance(x, 呼):
        return x
    參 = [_翻(a) for a in x]
    if any((a is None for a in 參)):
        return 呼('__壞', [])
    名 = x.名
    if 名 == 'ask':
        return 呼(名, 參)
    if 名 == 'give' and len(參) in (4, 5):
        _記('give→transfer')
        return 呼('transfer', 參)
    if 名 == 'percent' and len(參) == 2 and all((isinstance(a, 呼) for a in 參)):
        _記('percent(式, 式)→×100')
        return 呼('mul', [呼('div', 參), '100'])
    if 名 == 'buy' and len(參) == 3 and isinstance(參[2], 呼) and (參[2].名 == 'price'):
        _記('buy(人, 物, price(…))→買一份')
        return 呼('buy', [參[0], 參[1], '1', 參[2]])
    if 名 == 'count' and len(參) >= 2 and (not any((_是值(a) for a in 參))):
        _記('count 列舉')
        return 呼('count', ['[' + ', '.join((_印(a) for a in 參)) + ']'])
    if _可(名, len(參)):
        return 呼(名, 參)
    值 = [i for i, a in enumerate(參) if _是值(a)]
    if len(值) == 1 and (not 頂) and (str(參[值[0]]).strip() not in ('?', '？')):
        _記(f'式子裡的函數不翻 {名}')
        return 呼('__壞', [])
    if len(值) == 1:
        i = 值[0]
        鍵 = '·'.join([名] + [_印(a) for j, a in enumerate(參) if j != i])
        _記(f'具名值 {名}')
        return 呼('have', ['名值', 鍵, 參[i], '-'])
    if not 值:
        _記(f'宣告拿掉 {名}')
        return None
    _記(f'值欄不只一個 {名}')
    return 呼('__壞', [])

def 翻一行(line):
    p = J.parse([line])
    if not p or p[0].get('概念') != '未讀':
        return line
    raw = line.strip()
    k = J._body_end(raw)
    body, tail = (raw[:k], raw[k:])
    樹 = _切(body)
    if not isinstance(樹, 呼):
        return line
    加行 = []
    if 樹.名 in 消耗 and len(樹) in (3, 4) and _是值(樹[2]) and (str(樹[2]).strip() not in ('?', '？')) and (not _是值(樹[0])) and (not _是值(樹[1])):
        事 = 呼('change', [樹[0], 樹[1], 呼('neg', [_翻(樹[2])])])
        if '__壞' not in _印(事):
            加行.append(_印(事) + tail)
            _記(f'事件 {樹.名}→change')
    新 = _翻(樹, 頂=True)
    if 新 is None:
        return None
    if '__壞' in _印(新):
        return line
    out = [x for x in [*加行, _印(新) + tail]]
    for o in out:
        q = J.parse([o])
        if not q or q[0].get('概念') == '未讀':
            _記('翻了還是讀不進')
            return line
    if 樹.名 == 'buy' and len(樹) == 3 and (新.名 == 'buy') and (len(新) == 4) and (str(新[2]) == '1'):
        try:
            from 說式 import 數 as _N
            _N.補常(_印(新), '1', '一')
        except ImportError:
            pass
    return out if len(out) > 1 else out[0]
消耗 = {'lose', 'eat', 'use', 'spend', 'discard', 'drink', 'donate', 'waste', 'remove', 'pay', 'lost'}
名值解綁 = '--不要K二名值解綁' not in sys.argv
_名值鍵引用 = re.compile('\\b(?:change|transfer|sell|buy)·')
_事件值欄 = {'change': 2, 'transfer': 3, 'sell': 2, 'buy': 2}

def _事件引用(lines):

    def 鍵(t):
        i = _事件值欄[t.名]
        return ('·'.join([t.名] + [_印(a) for j, a in enumerate(t) if j != i]), i)

    def 是引用(x):
        return isinstance(x, 呼) and x.名 in _事件值欄 and (len(x) > _事件值欄[x.名]) and (str(x[_事件值欄[x.名]]).strip() in ('?', '？'))

    def 換(x):
        if not isinstance(x, 呼):
            return x
        if 是引用(x):
            k, i = 鍵(x)
            _記(f'式子引用事件 {x.名}')
            return 呼('have', ['名值', k, '?', '-'])
        return 呼(x.名, [換(a) for a in x])

    def 有引用(x):
        return isinstance(x, 呼) and (是引用(x) or any((有引用(a) for a in x)))
    樹們 = []
    for l in lines:
        raw = l.strip()
        k = J._body_end(raw)
        樹們.append((_切(raw[:k]), raw[k:]))
    問 = [i for i, l in enumerate(lines) if l.lstrip().startswith('ask(')]
    if not any((isinstance(t, 呼) and any((有引用(a) for a in t)) for t, _ in 樹們)) and (not (名值解綁 and any((_名值鍵引用.search(lines[i]) for i in 問)))):
        return lines
    out = []
    for i, (l, (t, tail)) in enumerate(zip(lines, 樹們)):
        if i in 問 and isinstance(t, 呼):
            out.append(_印(換(t)) + tail)
            continue
        if isinstance(t, 呼) and any((有引用(a) for a in t)):
            t = 呼(t.名, [換(a) for a in t])
            l = _印(t) + tail
        out.append(l)
        if isinstance(t, 呼) and t.名 in _事件值欄 and (len(t) > _事件值欄[t.名]) and _是值(t[_事件值欄[t.名]]) and (str(t[_事件值欄[t.名]]).strip() not in ('?', '？')):
            kk, j = 鍵(t)
            out.append(_印(呼('have', ['名值', kk, t[j], '-'])) + tail)
    if any((J.parse([o])[0].get('概念') == '未讀' for o in out)):
        return lines
    return out
_變數 = re.compile('(?<=[,(])(\\s*)[xX](?=\\s*[,)])')

def 翻(lines):

    def 拆(l):
        raw = l.strip()
        k = J._body_end(raw)
        return (raw[:k], raw[k:])
    if any((_變數.search(拆(l)[0]) for l in lines)):
        lines = [_變數.sub('\\1?', 拆(l)[0]) + 拆(l)[1] for l in lines]
        _記('x→？')
    out = []
    for l in lines:
        r = 翻一行(l)
        if isinstance(r, list):
            out.extend(r)
        elif r is not None:
            out.append(r)
    out = [l for l in out if not _列舉宣告.match(拆(l)[0])]
    out = _事件引用(out)
    return _份額方程(out) if 份額方程開 else out
份額方程開 = '--不要A1二三份額方程' not in sys.argv
_個詞 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8}

def _份額方程(lines):
    樹們 = []
    for l in lines:
        raw = l.strip()
        k = J._body_end(raw)
        樹們.append((_切(raw[:k]), raw[k:]))

    def 有(t):
        return isinstance(t, 呼) and t.名 == 'have' and (len(t) == 4) and (not any((isinstance(a, 呼) for a in t)))

    def 數(a):
        return bool(_值字.match(str(a).strip())) and str(a).strip() not in ('?', '？')

    def 尾詞(n):
        w = str(n).strip().lower().split()
        return w[-1] if w else ''

    def 單數(w):
        return w[:-1] if len(w) > 3 and w.endswith('s') and (not w.endswith('ss')) else w
    問 = [t for t, _ in 樹們 if isinstance(t, 呼) and t.名 == 'ask' and (len(t) == 1) and 有(t[0]) and (str(t[0][2]).strip() in ('?', '？'))]
    if len(問) != 1:
        return lines
    m, V, 標 = (str(x).strip() for x in (問[0][0][0], 問[0][0][1], 問[0][0][3]))
    頭 = 尾詞(m)
    事實 = [t for t, _ in 樹們 if 有(t) and str(t[0]).strip() != '名值']
    for f in 事實:
        G, U, 總量, 標f = (str(x).strip() for x in f)
        if not 數(總量) or 標f != 標 or G == m or (單數(尾詞(G)) != 頭) or (尾詞(G) == 頭):
            continue
        首 = G.lower().split()[0]
        個 = _個詞.get(首) or (int(首) if 首.isdigit() else None)
        員 = []
        for g in 事實:
            h = str(g[0]).strip()
            if h != G and 尾詞(h) == 頭 and (str(g[1]).strip() == V) and (h not in 員) and (h == m or (數(g[2]) and str(g[3]).strip() == 標)):
                員.append(h)
        if m not in 員:
            員.append(m)
        已知 = [h for h in 員 if h != m and any((str(g[0]).strip() == h and str(g[1]).strip() == V and 數(g[2]) for g in 事實))]
        if len(員) < 2 or 個 != len(員) or len(已知) != len(員) - 1:
            continue
        換 = [g for g in 事實 if str(g[0]).strip() == V and str(g[1]).strip() == U and 數(g[2])] if V != U else []
        if V != U and len(換) != 1:
            continue
        和 = 'add(' + ', '.join((f'have({h}, {V}, ?, {標})' for h in 員)) + ')'
        左 = 和 if V == U else f'mul({和}, have({V}, {U}, ?, {str(換[0][3]).strip()}))'
        _記('份額方程')
        return lines + [f'equation({左}, have({G}, {U}, ?, {標})). 出處（無）']
    return lines
_列舉宣告 = re.compile('^\\s*count\\(\\s*\\[[^\\]]*\\]\\s*\\)\\s*$')
