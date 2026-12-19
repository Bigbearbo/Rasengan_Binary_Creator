# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import 引擎請求開關 as _請求
import re
import sys
import time
from contextvars import ContextVar
from fractions import Fraction
if os.environ.get('語言服務_開') == '1':
    import 語言客戶 as _語客
    _語客.裝()
try:
    from nltk.corpus import wordnet as _WN
    _有nltk = True
except Exception:
    _WN, _有nltk = (None, False)
try:
    import sympy as _sympy
    _有sympy = True
except Exception:
    _有sympy = False
套件缺 = [n for n, 有 in (('nltk', _有nltk), ('sympy', _有sympy)) if not 有]
if 套件缺 and os.environ.get('英文讀解_不印缺套件') != '1':
    print(f"[英文讀解] 目前缺套件：{'、'.join(套件缺)}（WordNet／代數相關判斷會走後備，答案可能跟正式 venv 不同；兩臂要用同一種環境）", file=sys.stderr)
re._MAXCACHE = max(getattr(re, '_MAXCACHE', 512), 16384)
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import 英文拆接 as EJ
import 規則事件 as _規事
import 單位換算
import 概念詞
import 拆解前處理 as _拆層
import 四七零積木 as _四七零積木
import 短句讀法 as _短句讀法
import 句子成分 as _句成
import 剖句記錄 as _剖記
import 數詞 as _數詞表
_剖記.裝()
_拆解旗 = []
型們 = ('頻率動詞加總', '序數規格', '群組時段', '步驟覆寫', '屬性函數', '子集補集', '價值交易')
_開快 = {}
_開簽 = [None]
_四七零型 = frozenset(('鬆讀', '組塊', '樣板吐式', '四七零收到', '四七零流向', '四七零平均', '四七零加入場所'))
_題代 = [0]
_開環快 = [None]

class _題環:

    @staticmethod
    def get(k, d=None):
        if not _引擎層:
            return os.environ.get(k, d)
        簽 = (_題代[0], id(sys.argv), len(sys.argv))
        快 = _開環快[0]
        if 快 is None or 快[0] != 簽:
            快 = _開環快[0] = (簽, {'四七零': os.environ.get('四七零'), '英文讀解_三八無': os.environ.get('英文讀解_三八無'), '英文讀解': os.environ.get('英文讀解'), '_關': os.environ.get('英文讀解_開題快')})
        if 快[1]['_關'] == '0':
            return os.environ.get(k, d)
        v = 快[1].get(k, d) if k in 快[1] else os.environ.get(k, d)
        return d if v is None else v

def 開(型=None):
    e = _題環
    if 型 in _四七零型 and e.get('四七零', '1') == '0':
        return False
    if _請求.指定('英文讀解') is not None or e.get('英文讀解_三八無') == '1':
        return _開算(型)
    簽 = (id(sys.argv), len(sys.argv), e.get('英文讀解'))
    if 簽 != _開簽[0]:
        _開快.clear()
        _開簽[0] = 簽
    v = _開快.get(型)
    if v is None:
        v = _開快[型] = _開算(型)
    return v

def _開算(型=None):
    if '--不要英文讀解' in sys.argv:
        return False
    if 型 and f'--不要讀解_{型}' in sys.argv:
        return False
    e = _請求.取('英文讀解')
    if e in ('0', '1'):
        return e == '1'
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get('英文讀解_開', 0)))
    except Exception:
        return False

class 拒(Exception):
    pass
_補詞 = {'頻率介詞': ['a', 'per', 'each', 'every'], '週期': ['day', 'week', 'month', 'year', 'hour', 'minute'], '減向': ['fewer', 'less', 'shorter', 'lighter', 'younger', 'smaller', 'lower'], '加向': ['more', 'taller', 'longer', 'heavier', 'older', 'bigger', 'higher', 'greater'], '倍數值': {'twice': 2, 'double': 2, 'triple': 3, 'half': Fraction(1, 2), 'thrice': 3}, '分數值': {'half': Fraction(1, 2), 'a quarter': Fraction(1, 4), 'a third': Fraction(1, 3), 'a fifth': Fraction(1, 5)}, '屬性形容': {'tall': 'length', 'taller': 'length', 'shorter': 'length', 'long': 'length', 'longer': 'length', 'heavy': 'weight', 'heavier': 'weight', 'lighter': 'weight', 'old': 'age', 'older': 'age', 'younger': 'age'}, '價值等同': ['worth of'], '賣出': ['sells', 'sold', 'sell'], '付款': ['pays', 'paid', 'pay'], '來源名詞': ['butcher', 'supplier', 'farmer', 'seller', 'vendor', 'factory', 'store', 'shop', 'driver'], '送達': ['delivery', 'shipment', 'order'], '起始': ['has', 'had', 'owns']}

def 詞(概念):
    r = EJ.詞(概念)
    if r != '(?!)':
        return r
    v = _補詞.get(概念)
    if isinstance(v, list):
        return '(?:' + '|'.join((re.escape(x) for x in v)) + ')'
    if isinstance(v, dict):
        return '(?:' + '|'.join((re.escape(x) for x in v)) + ')'
    return '(?!)'

def _概念詞們(概念, 限=None):
    EJ.詞('總共')
    d = EJ._詞表.get(概念)
    if d:
        return [x['詞'] for x in d['詞'] if not 限 or x['詞'] in 限]
    v = _補詞.get(概念)
    return list(v) if v else []
_NUM = '(?:\\d+(?:\\.\\d+)?|one|a half)'
_NAME = '[A-Z][a-z]+'
_PRON = '(?:he|she|He|She|they|They|it|It)'

def _轉美元符號(text):
    return re.sub('\\$ ?(' + _NUM + ')', '\\1 dollars', text)

def _n(s):
    s = s.strip().lower()
    if s == 'one':
        return Fraction(1)
    if s == 'a half':
        return Fraction(1, 2)
    return Fraction(s)

def _s(w):
    w = w.strip().lower()
    if w in ('feet',):
        return 'foot'
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if w.endswith(('ves', 'oes', 'zes', 'uses')) and len(w) > 4:
        K = _載('語法模組_語形構詞', ('語形', '構詞.py'))
        if K is not None and K.開():
            try:
                n = K.單數(w)
            except Exception:
                n = None
            if n:
                return n
    if w.endswith(('ches', 'shes', 'sses', 'xes', 'zes')):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        return w[:-1]
    return w

def _根(v):
    v = v.lower()
    try:
        v = _WN.morphy(v, 'v') or v
    except Exception:
        pass
    for suf in ('ing', 'ed', 'es', 's', 'e'):
        if v.endswith(suf) and len(v) - len(suf) >= 3:
            return v[:-len(suf)]
    return v

def _同動(a, b):
    a, b = (_根(a), _根(b))
    return a == b or (len(a) >= 4 and len(b) >= 4 and (a.startswith(b) or b.startswith(a)))

def _單位字(o):
    return _s(o.split()[-1])

def 常(c):
    return {1: Fraction(c)}

def 變(v):
    return {v: Fraction(1)}

def 加(a, b, k=1):
    r = dict(a)
    for x, c in b.items():
        r[x] = r.get(x, 0) + k * c
        if r[x] == 0:
            del r[x]
    return r

def 乘(a, k):
    return {x: c * k for x, c in a.items() if c * k != 0}

def _代1(e, 解):
    r = {}
    for x, c in e.items():
        if x != 1 and x in 解:
            r = 加(r, 解[x], c)
        else:
            r = 加(r, {x: c})
    return r

def _代(e, 解):
    for _ in range(60):
        r = _代1(e, 解)
        if r == e:
            return r
        e = r
    return e

def 解式(eqs, 延後=()):
    解 = {}
    待 = list(延後)
    for _ in range(len(待) + 2):
        rows = [_代(e, 解) for e in eqs]
        rows = [r for r in rows if r]
        進 = True
        while 進:
            進 = False
            for r in rows:
                r2 = _代(r, 解)
                if not r2:
                    continue
                if list(r2) == [1]:
                    raise 拒('式子矛盾')
                vs = [x for x in r2 if x != 1]
                if len(vs) == 1:
                    x = vs[0]
                    解[x] = 常(-r2.get(1, 0) / r2[x])
                    進 = True
            for r in rows:
                r2 = _代(r, 解)
                vs = [x for x in r2 if x != 1]
                if len(vs) >= 2:
                    x = vs[0]
                    解[x] = 乘({k: c for k, c in r2.items() if k != x}, Fraction(-1) / r2[x])
                    進 = True
                    break
        新 = False
        for x, y, 積 in 待:
            ex, ey = (_代(變(x), 解), _代(變(y), 解))
            if list(ex) == [1] and ex[1] != 0:
                eqs = eqs + [加(變(y), 常(積 / ex[1]), -1)]
                新 = True
            elif list(ey) == [1] and ey[1] != 0:
                eqs = eqs + [加(變(x), 常(積 / ey[1]), -1)]
                新 = True
        if not 新:
            break
        待 = []
    return 解
求解帳 = {'比較solver': 0, '退回內建': 0, '不一致': 0}

def _目變(目):
    if isinstance(目, dict):
        return {x for x in 目 if x != 1}
    if isinstance(目, tuple):
        out = set()
        for y in 目[1:]:
            out |= _目變(y)
        return out
    return set()
_名表 = {}

def _安名(x):
    if isinstance(x, str) and x.isidentifier():
        return x
    if x not in _名表:
        _名表[x] = f'v_{len(_名表)}'
    return _名表[x]

def _式樹(e):
    項 = []
    for x, c in e.items():
        if x == 1:
            項.append(Fraction(c))
        else:
            x = _安名(x)
            項.append(x if c == 1 else ['mul', Fraction(c), x])
    if not 項:
        return Fraction(0)
    t = 項[0]
    for y in 項[1:]:
        t = ['add', t, y]
    return t

def _解交(eqs, 延後, 目):
    解 = 解式(eqs, 延後)
    if not _solver開():
        return 解
    gm = _載('語法模組', ('api.py',))
    目變 = _目變(目)
    if gm is None or not 目變:
        return 解
    全 = [e for e in eqs if any((x != 1 for x in e))]
    for x, y, 積 in 延後:
        ex, ey = (值(變(x), 解), 值(變(y), 解))
        if ex:
            全.append(加(變(y), 常(積 / ex), -1))
        elif ey:
            全.append(加(變(x), 常(積 / ey), -1))
    全 = [e for e in 全 if all((x == 1 or 值(變(x), 解) is not None for x in e))]
    if not 全:
        return 解
    閉, 變們, 進 = ([], set(目變), True)
    while 進:
        進 = False
        for e in 全:
            if not any((e is f for f in 閉)) and any((x in 變們 for x in e if x != 1)):
                閉.append(e)
                變們 |= {x for x in e if x != 1}
                進 = True
    try:
        式們 = [{'left': _式樹(e), 'right': 0} for e in 閉]
        新 = dict(解)
        for v in sorted(目變):
            r = gm.comparison.solve(式們, {}, _安名(v))
            舊 = 值(變(v), 解)
            if 舊 is None:
                求解帳['solver多定'] = 求解帳.get('solver多定', 0) + 1
                return 解
            if 舊 != r['value']:
                求解帳['不一致'] += 1
                return 解
            新[v] = 常(r['value'])
        求解帳['比較solver'] += 1
        return 新
    except Exception as e:
        求解帳['退回內建'] += 1
        因 = '退回：' + str(getattr(e, 'reason', type(e).__name__))
        求解帳[因] = 求解帳.get(因, 0) + 1
        return 解

def 值(e, 解):
    r = _代(e, 解)
    if any((x != 1 for x in r)):
        return None
    return r.get(1, Fraction(0))

class 世界:

    def __init__(s):
        s.eqs = []
        s.延後 = []
        s.記 = []
        s.過程 = []
        s.群 = {}
        s.末群 = None
        s.末主 = None
        s.末動 = None
        s.末單位 = None
        s.末物 = None
        s.推測 = False
        s.換 = {}
        s.每 = {}
        s.n變 = 0
        s.規格 = {}
        s.函 = {}
        s.函單位 = set()
        s.步 = {}
        s.步名 = {}
        s.活動 = None
        s.步單位 = None
        s.集 = {}
        s.全 = None
        s.財 = {}
        s.事 = []
        s.字 = {}
        s.已見人 = set()
        s.讀型 = set()

    def 新(s, 前='a'):
        s.n變 += 1
        return f'{前}{s.n變}'

    def 寫(s, 行):
        s.過程.append(行)

def _切句(q):
    q = q.replace('”', '”').replace('“', '”').replace('’', "'").replace('‘', "'").replace('"', '”')
    q = re.sub('\\s+', ' ', q).strip()
    if 六開('切句補空格'):
        q = re.sub('(?<=[a-z0-9])([.?!])(?=[A-Z][a-z])', '\\1 ', q)
    if 十開('名詞小寫'):
        q = re.sub("(\\b(?:some|many|much|all|each|every|\\d+) )([A-Z])(?=[a-z]+\\b(?!'))", lambda m: m.group(1) + m.group(2).lower(), q)
    if 十開('字形更正'):
        q = re.sub('\\bgiveed\\b', 'gave', q)
        q = re.sub('\\b([a-z]+ate)ed\\b', '\\1d', q)
    if '--不要A1三十二錢買' not in sys.argv:
        q = re.sub('\\b(buy|buys|bought) (\\$' + _NUM + ') in (?=[a-z])', lambda m: {'buy': 'spend', 'buys': 'spends', 'bought': 'spent'}[m.group(1)] + ' ' + m.group(2) + ' on ', q)
    if _拆解旗 and _拆解旗[-1] == '拆' and _拆層.步開('句號'):
        return 題文正規.切句(q, '句號')
    return [x for x in 題文正規.切句(q, '舊') if x]

def _有數(t):
    if EJ._RE數.search(t):
        return True
    import 規則語言 as _規
    if re.search(f"(?i)\\b{_規.編譯('量·含量')}\\b", t):
        return True
    return bool(re.search('\\d|\\$|%|\\b(?:' + '|'.join(map(re.escape, list(_補詞['倍數值']) + ['half', 'quarter', 'third', 'couple', 'double', 'dozen', 'rest', 'twice', 'some', 'one', 'none', 'all'])) + ')\\b', t, re.I))

def _數of(s):

    def f(m):
        後 = s[m.end():m.end() + 4].lstrip().lower()
        if 後.startswith('of') and m.group(0).lower() != 'one' and (not m.group('art')) and (not m.group('half')):
            return str(EJ._數值(m))
        return m.group(0)
    return EJ._RE數.sub(f, s)
_時 = lambda: EJ.詞('時間點')

def _前綴(t):
    m = re.match("^((?:[A-Za-z' ]{1,40}?)),\\s*(?=(?:the |[A-Z]|\\d))", t)
    if m and (not re.match('^(?:If|Among|How|What)\\b', m.group(1))) and (not re.fullmatch(_NAME, m.group(1)) or re.fullmatch(_時(), m.group(1).lower())):
        return (t[m.end():], m.group(1).strip())
    return (t, None)
_週 = '(?:day|week|month|year|hour)s?'

def 讀頻率(w, t):
    if not 開('頻率動詞加總'):
        return False
    m = re.match('^(?P<S>' + _NAME + '|He|She) (?P<v>[a-z]+) (?:the )?(?P<o1>[a-z ]+?) for (?P<n>' + _NUM + ') (?P<u>[a-z]+) ' + 詞('頻率介詞') + ' (?P<p>day|week|month|year)(?: and (?:the )?(?P<o2>[a-z ]+?) for (?P<k>' + _NUM + '|twice|double|triple|half) (?:times )?as (?:long|much|many)(?: as (?:the )?(?P<r>[a-z ]+))?)?$', t)
    if m:
        S = _人(w, m.group('S'))
        v1 = w.新('p')
        w.eqs.append(加(變(v1), 常(_n(m.group('n'))), -1))
        w.記.append(dict(主=S, 動=m.group('v'), 單位=_s(m.group('u')), 時段=m.group('p'), 式=變(v1), 物=m.group('o1')))
        w.寫(f"短句：{S} {m.group('v')} {m.group('o1')}：{v1} = {m.group('n')} {m.group('u')}/{m.group('p')}（每{m.group('p')}的率）")
        if m.group('o2'):
            k = m.group('k')
            kk = _補詞['倍數值'].get(k.lower()) or _n(k)
            v2 = w.新('p')
            w.eqs.append(加(變(v2), 變(v1), -kk))
            w.記.append(dict(主=S, 動=m.group('v'), 單位=_s(m.group('u')), 時段=m.group('p'), 式=變(v2), 物=m.group('o2')))
            w.寫(f"短句：（and 後缺主詞→補回 {S} {m.group('v')}）{m.group('o2')}：{v2} = {k} × {v1}")
        w.末主, w.末動 = (S, m.group('v'))
        return True
    m = re.match('^If (?P<S>[A-Za-z]+) (?P<v>[a-z]+) (?P<n>' + _NUM + ') (?P<a>' + _週 + ') ' + 詞('頻率介詞') + ' (?P<b>week|month|year)(?:,\\s*(?P<rest>.*))?$', t)
    if m:
        w.換[_s(m.group('a')), m.group('b')] = _n(m.group('n'))
        w.寫(f"短句：{m.group('b')} 有 {m.group('n')} {_s(m.group('a'))}（頻率：{_s(m.group('a'))}/{m.group('b')} = {m.group('n')}）")
        if m.group('rest'):
            return ('再讀', m.group('rest'))
        return True
    return False

def 問頻率(w, t):
    if t != t.strip() or re.search('\\s\\?$|\\?\\?$', t):
        return None
    return 問說法表(w, t, 先='頻率')

def _問頻率支(w, g):
    if g.get('n'):
        w.換[_s(g['c']), g['p']] = _n(g['n'])
        w.寫(f"短句：{g['p']} 有 {g['n']} {_s(g['c'])}（{_s(g['c'])}/{g['p']} = {g['n']}）")
    u, v, p = (_s(g['u']), g['v'], g['p'])
    人 = [_人(w, g['S'])]
    篩 = [r for r in w.記 if r['主'] in 人 and _同動(r['動'], v) and (r['單位'] == u)]
    if not 篩:
        raise 拒('所求動詞沒有同單位的量')
    總 = {}
    for r in 篩:
        總 = 加(總, 乘(r['式'], _鏈(w, r['時段'], p)))
    w.寫(f'所求：動詞加總（同主詞 {人[0]}、同動詞 {v}、同單位 {u}）：' + ' + '.join((r['物'] for r in 篩)) + f'，換成每{p}')
    return 總

def _鏈(w, 小, 大):
    if 小 == 大:
        return Fraction(1)
    for (a, b), n in w.換.items():
        if a == 小:
            r = _鏈(w, b, 大) if b != 大 else Fraction(1)
            return n * r
    raise 拒(f'缺 {小}→{大} 的換算')

def _人(w, x):
    x0 = x.lower()
    if x0 in ('he', 'she', 'it'):
        if not w.末主:
            主們 = {r['主'] for r in w.記}
            if len(主們) == 1 and _A29開('唯一主人代名詞'):
                return next(iter(主們))
            if 開('三一代名全段'):
                g = 'm' if x0 == 'he' else 'f' if x0 == 'she' else None
                候 = [p for p in sorted(getattr(w, '已見人', set())) if not p.startswith('@') and p not in ('i', 'you', 'we', 'they', 'he', 'she') and (not _非人鍵(w, p)) and (_性(w, p) in (g, None))] if g else []
                像 = _三一代名候選(w, 候, g) if 候 else []
                if len(像) == 1:
                    w.寫(f'短句：代名詞 {x0} → {像[0]}（前句沒有讀出主詞，全段性別相符的人只有 {像[0]}）')
                    return 像[0]
                if len(像) > 1:
                    w.寫(f"【通報】代名詞 {x0} 有 {len(像)} 個候選人：{'、'.join(像)}")
            raise 拒('代名詞沒有前文主詞')
        return w.末主
    return x0

def 讀序數(w, t):
    if not 開('序數規格'):
        return False
    容 = 詞('容器')
    序 = 詞('來源序數')
    源 = 詞('來源名詞')
    ok = False
    m = re.search('\\bin (?P<n>' + _NUM + ')-(?P<u>[a-z]+) (?P<c>' + 容 + ')', t)
    if m:
        c = _s(m.group('c'))
        w.規格[c] = (_n(m.group('n')), _s(m.group('u')))
        w.寫(f"短句：1 {c} = {m.group('n')} {m.group('u')}（規格）")
        ok = True
        w.末物 = c
    m = re.search('from (?P<m>' + _NUM + ') different (?P<s>[a-z]+?)s?\\b', t)
    if m:
        w.全 = (_s(m.group('s')), int(_n(m.group('m'))))
        w.寫(f"短句：來源 = {m.group('m')} 個 {_s(m.group('s'))}（有序：first／second／third）")
        ok = True
    if ok:
        return True
    t2, 時 = _前綴(t)
    m = re.match('^(?:the )(?P<o>' + 序 + ') (?P<s>' + 源 + ') (?P<v>[a-z]+) (?P<n>' + _NUM + ') (?P<c>' + 容 + ')$', t2, re.I)
    if m:
        return _源量(w, m.group('o'), m.group('s'), m.group('v'), _n(m.group('n')), m.group('c'), 時)
    m = re.match('^(?P<n>' + _NUM + ') (?P<c>' + 容 + ') (?P<v>[a-z]+) from the (?P<o>' + 序 + ') (?P<s>' + 源 + ')$', t2, re.I)
    if m:
        return _源量(w, m.group('o'), m.group('s'), m.group('v'), _n(m.group('n')), m.group('c'), 時)
    m = re.match('^the (?P<o>' + 序 + ') (?P<s>' + 源 + ")'s? (?:" + 詞('送達') + ') (?P<v>[a-z]+)(?: [a-z ]+)?$', t2, re.I)
    if m and w.記 and w.末物:
        return _源量(w, m.group('o'), m.group('s'), None, None, w.末物, 時)
    return False

def _源量(w, o, s, v, n, c, 時):
    o, s, c = (o.lower(), _s(s), _s(c))
    主 = f'{o} {s}'
    動 = v or w.末動 or 'deliver'
    if n is None:
        a = w.新('a')
        式 = 變(a)
        w.寫(f"短句：{時 or '下一個時間'}，{主} 送達，量未知：set {a}（{c}）")
    else:
        式 = 常(n)
        w.寫(f"短句：{時 or '下一個時間'}，{主} {動}：{n} {c}")
    w.記.append(dict(主=主, 動=動, 單位=c, 時段=時, 式=式, 物=c, 源=s))
    w.末動 = w.末動 or 動
    return True

def 問序數(w, t):
    源 = 詞('來源名詞')
    序 = 詞('來源序數')
    容 = 詞('容器')
    m = re.match('^If all the (?P<g>[a-z ]+?) (?P<v>[a-z]+) by the (?P<m>' + _NUM + ') (?P<s>' + 源 + ')s? (?P<w>[a-z]+) (?P<T>' + _NUM + ') (?P<u>[a-z]+), how many (?P<c>' + 容 + ') (?:did|does|do) the (?P<o>' + 序 + ') (?P<s2>' + 源 + ') (?P<v2>[a-z]+)\\??$', t, re.I)
    if not m:
        return None
    c = _s(m.group('c'))
    源名 = _s(m.group('s'))
    列 = [r for r in w.記 if r.get('源') == 源名 and r['單位'] == c]
    if not w.全 or w.全[0] != 源名 or len(列) != w.全[1] or (len(列) != int(_n(m.group('m')))):
        raise 拒('來源數對不上（有序來源沒湊齊）')
    if c not in w.規格 or w.規格[c][1] != _s(m.group('u')):
        raise 拒('規格單位對不上')
    總 = {}
    for r in 列:
        總 = 加(總, r['式'])
    w.eqs.append(加(乘(總, w.規格[c][0]), 常(_n(m.group('T'))), -1))
    w.寫(f"等式：({' + '.join((r['主'] + ' 的量' for r in 列))}) × {w.規格[c][0]} = {m.group('T')}")
    目 = [r for r in 列 if r['主'] == f"{m.group('o').lower()} {源名}"]
    if len(目) != 1:
        raise 拒('所求的有序來源找不到')
    w.寫(f"所求：{目[0]['主']} 的 {c} 數")
    return 目[0]['式']

def 讀群組(w, t):
    if not 開('群組時段'):
        return False
    m = re.match('^(?P<a>' + _NAME + ') and (?P<b>' + _NAME + ') (?P<v>[a-z]+) (?P<o>[a-z ]+)$', t)
    if m and (not _有數(t)):
        w.群['they'] = [m.group('a').lower(), m.group('b').lower()]
        w.末群 = 'they'
        w.末動 = m.group('v')
        w.寫(f"短句：({m.group('a')} 和 {m.group('b')}) {m.group('v')} {m.group('o')}（they = {m.group('a')} + {m.group('b')}）")
        return True
    時 = None
    m = re.match('^(?P<t>' + _時() + '),\\s*(?P<rest>.+)$', t, re.I)
    if m:
        時, t = (m.group('t').lower(), m.group('rest'))
    子 = re.split('\\s+(?:' + '|'.join((x for x in _概念詞們('同時') if x != 'as')) + ')\\s+', t)
    if len(子) < 2 and (not 時):
        return False
    if len(子) < 2:
        子 = [t]
    for c in 子:
        if not _子句(w, c, 時):
            return False
    return True

def _子句(w, c, 時):
    c = c.strip()
    m = re.match('^(?P<S>' + _NAME + ') (?P<v>[a-z]+) (?P<n>' + _NUM + ') (?P<o>[a-z ]+)$', c)
    if m:
        變名 = w.新('x')
        w.eqs.append(加(變(變名), 常(_n(m.group('n'))), -1))
        w.記.append(dict(主=m.group('S').lower(), 動=m.group('v'), 單位=_單位字(m.group('o')), 時段=時, 式=變(變名), 物=m.group('o')))
        w.末主, w.末動, w.末單位 = (m.group('S').lower(), m.group('v'), _單位字(m.group('o')))
        w.寫(f"短句：[{時 or '同一時點'}] {m.group('S')} {m.group('v')} {m.group('n')} {m.group('o')}：{變名} = {m.group('n')}")
        return True
    倍 = '|'.join(map(re.escape, _補詞['倍數值'])) + '|' + _NUM + ' times'
    m = re.match('^(?P<S>' + _NAME + ') (?P<v>[a-z]+) (?P<k>' + 倍 + ') as (?:much|many|long) as (?P<R>' + _NAME + ')$', c)
    if m:
        k = m.group('k')
        kk = _補詞['倍數值'].get(k.lower())
        if kk is None:
            kk = _n(k.split()[0])
        R, S = (m.group('R').lower(), m.group('S').lower())
        ref = _找(w, R, m.group('v'), 時)
        變名 = w.新('x')
        w.eqs.append(加(變(變名), ref['式'], -kk))
        w.記.append(dict(主=S, 動=m.group('v'), 單位=ref['單位'], 時段=時, 式=變(變名), 物=ref['物']))
        w.寫(f"短句：[{時 or '同一時點'}] {m.group('S')} {m.group('v')} = {k} × {R}（同時點）：{變名} = {kk} × 【{R}】")
        return True
    比 = '(?:' + '|'.join(map(re.escape, _補詞['減向'] + _補詞['加向'])) + ')'
    m = re.match('^(?P<S>' + _NAME + ') (?P<v>[a-z]+) (?P<n>' + _NUM + ') (?P<d>' + 比 + ') (?P<o>[a-z ]+?) than (?P<R>' + _NAME + ')$', c)
    if m:
        R, S = (m.group('R').lower(), m.group('S').lower())
        ref = _找(w, R, m.group('v'), 時)
        符 = -1 if m.group('d') in _補詞['減向'] else 1
        變名 = w.新('x')
        w.eqs.append(加(加(變(變名), ref['式'], -1), 常(符 * _n(m.group('n'))), -1))
        w.記.append(dict(主=S, 動=m.group('v'), 單位=ref['單位'], 時段=時, 式=變(變名), 物=m.group('o')))
        w.寫(f"短句：[{時 or '同一時點'}] {m.group('S')} {m.group('v')} {m.group('n')} {m.group('d')} than {R}：{變名} = 【{R}】 {('−' if 符 < 0 else '+')} {m.group('n')}")
        return True
    return False

def _找(w, 人, 動, 時):
    r = [x for x in w.記 if x['主'] == 人 and _同動(x['動'], 動) and (x['時段'] == 時)]
    if len(r) != 1:
        raise 拒(f'比較對象 {人} 在同一時點找不到唯一的量')
    return r[0]

def 問加總(w, t):
    m = re.match('^(?:How many|How much) (?P<o>[a-z ]+?) (?:did|do|does|will) (?P<S>they|' + _NAME + '|he|she) (?P<v>[a-z]+)(?: (?P<t>' + 詞('總共') + '))?\\??$', t, re.I)
    if not m:
        return None
    s = m.group('S').lower()
    if s == 'they':
        if 'they' not in w.群:
            raise 拒('they 沒有前文主詞群')
        人 = w.群['they']
    else:
        人 = [_人(w, s)]
    u = _單位字(m.group('o'))
    篩 = [r for r in w.記 if r['主'] in 人 and _同動(r['動'], m.group('v')) and (r['單位'] == u)]
    if not 篩 and _A29開('上位詞合計'):
        篩 = [r for r in w.記 if r['主'] in 人 and _同動(r['動'], m.group('v')) and (r['單位'] != u) and _是下位(r['單位'], u)]
    if not 篩:
        raise 拒('所求動詞沒有同單位的量')
    總 = {}
    for r in 篩:
        總 = 加(總, r['式'])
    時們 = []
    for r in 篩:
        if r['時段'] not in 時們:
            時們.append(r['時段'])
    w.寫(f"所求：動詞加總（{'、'.join(人)}；動詞 {m.group('v')}；單位 {u}）：各時點小計 " + '、'.join((str(x) for x in 時們)) + ' 再相加')
    return 總

def 讀步驟(w, t):
    if not 開('步驟覆寫'):
        return False
    製 = 詞('製作加總')
    m = re.match('^(?P<S>' + _NAME + '),.*? to (?P<v>' + 製 + ') (?:his |her |the |their )?(?P<o>[a-z\\- ]+?)(?: for the \\w+)?$', t)
    if m and (not _有數(t)):
        w.活動 = (m.group('S').lower(), _根(m.group('v')), m.group('o'))
        w.末主 = m.group('S').lower()
        w.寫(f"短句：{m.group('S')}，活動 = {m.group('v')} {m.group('o')}（物品 A）")
        return True
    常詞 = 詞('平常值覆寫')
    m = re.match('^(?:It|it) (?P<u0>' + 常詞 + ')? ?takes (?P<S>' + _NAME + ') (?P<items>.+)$', t)
    if m and w.活動:
        項 = re.findall('(?:another )?(' + _NUM + ') (hours?|minutes?|days?) to ([a-z]+)', m.group('items'))
        if len(項) < 2:
            return False
        步 = {}
        for n, u, v in 項:
            步[_根(v)] = 常(_n(n))
            w.步名[_根(v)] = v
            w.寫(f"短句：{('平常' if m.group('u0') else '')}步驟 {v}：{n} {u}")
        w.步[w.活動, '平常'] = 步
        w.步單位 = _s(項[0][1])
        if any((_s(x[1]) != w.步單位 for x in 項)):
            raise 拒('步驟單位不一致')
        return True
    m = re.match('^(?P<w>' + 常詞 + "),.*? (?:it took|it takes|it'll take) (?P<k>" + '|'.join(map(re.escape, _補詞['倍數值'])) + '|' + _NUM + ' times) as long (?:for|to) (?:the )?(?P<o>[a-z ]+?) to (?P<v>[a-z]+) as (?:they|he|she|it) (?:' + 常詞 + ' )?take', t, re.I)
    if m and w.活動 and ((w.活動, '平常') in w.步):
        k = m.group('k')
        kk = _補詞['倍數值'].get(k.lower()) or _n(k.split()[0])
        v = _根(m.group('v'))
        平 = w.步[w.活動, '平常']
        if v not in 平:
            raise 拒('覆寫的步驟不在平常步驟裡')
        那 = dict(平)
        那[v] = 乘(平[v], kk)
        w.步[w.活動, '那天'] = 那
        w.寫(f"短句：{m.group('w')}：步驟 {m.group('v')} 花 {k} 倍（只覆寫這一步）= {kk} × 平常值；其他步驟仍用平常值")
        return True
    return False

def 問步驟(w, t):
    製 = 詞('製作加總')
    常詞 = 詞('平常值覆寫')
    m = re.match('^(?:(?P<w>' + 常詞 + '),? )?how long (?:did|does|do|will) it (?P<u0>' + 常詞 + ' )?take(?:,? in (?P<u>hours?|minutes?|days?),?)?(?: (?:for )?(?P<S>' + _NAME + '))? to (?P<v>' + 製 + ') (?:his |her |the |their )?(?P<o>[a-z\\- ]+?)\\??$', t, re.I)
    if not m or not w.活動 or (w.活動, '平常') not in w.步:
        return None
    if _根(m.group('v')) != w.活動[1]:
        raise 拒('所求活動和前文活動不同')
    if m.group('S') and m.group('S').lower() != w.活動[0]:
        raise 拒('所求主詞和前文活動主詞不同')
    if m.group('u') and _s(m.group('u')) != w.步單位:
        raise 拒('所求單位和步驟單位不同')
    覆 = bool(m.group('w') and re.search('day|today|time|this', m.group('w'), re.I)) and (w.活動, '那天') in w.步
    if m.group('w') and re.search('day|today|time|this', m.group('w'), re.I) and ((w.活動, '那天') not in w.步):
        raise 拒('問特殊時間點但沒有覆寫')
    步 = w.步[w.活動, '那天' if 覆 else '平常']
    總 = {}
    for x in 步.values():
        總 = 加(總, x)
    w.寫(f"所求：{('那一天' if 覆 else '平常')}的製作 = 各步驟加總（{' + '.join((w.步名.get(k, k) for k in 步))}）")
    return 總
_符 = "[”']"

def _符單位(s):
    if '符' not in _知快:
        try:
            import json as _j
            _知快['符'] = _j.load(open(os.path.join(_HERE, '知識庫', '單位符號.json'), encoding='utf-8'))['符號']
        except Exception:
            _知快['符'] = {}
    return _知快['符'].get(s, s)

def 讀屬性(w, t):
    if not 開('屬性函數'):
        return False
    形 = '|'.join(map(re.escape, _補詞['屬性形容']))
    m = re.match('^(?P<A>' + _NAME + ') is (?P<k>' + '|'.join(map(re.escape, _補詞['倍數值'])) + '|' + _NUM + ' times) as (?P<f>' + 形 + ') as (?:his|her|its) (?P<n>' + _NUM + ')(?P<sym>' + _符 + '|\\s?[a-z]+)? (?:(?P<f2>' + 形 + ') )?(?P<B>[a-z]+)$', t)
    if m:
        k = m.group('k')
        kk = _補詞['倍數值'].get(k.lower()) or _n(k.split()[0])
        屬 = _補詞['屬性形容'][m.group('f')]
        A, B = (m.group('A').lower(), f"{m.group('A').lower()}的{m.group('B')}")
        w.eqs.append(加(變(f'{屬}({B})'), 常(_n(m.group('n'))), -1))
        w.eqs.append(加(變(f'{屬}({A})'), 變(f'{屬}({B})'), -kk))
        w.函單位.add(_符單位((m.group('sym') or '').strip()))
        w.寫(f"短句：A={A}，B={B}（A 的{m.group('B')}）；{屬}(B) = {m.group('n')}{m.group('sym') or ''}；{屬}(A) = {k} × {屬}(B)")
        return True
    比 = '|'.join(map(re.escape, _補詞['減向'] + _補詞['加向']))
    m = re.match('^(?P<C>' + _NAME + ') is (?P<n>' + _NUM + ')(?P<sym>' + _符 + '|\\s?[a-z]+)? (?P<d>' + 比 + ') than (?P<R>' + _NAME + ')$', t)
    if m and m.group('d') in _補詞['屬性形容']:
        屬 = _補詞['屬性形容'][m.group('d')]
        符 = -1 if m.group('d') in _補詞['減向'] else 1
        C, R = (m.group('C').lower(), m.group('R').lower())
        w.eqs.append(加(加(變(f'{屬}({C})'), 變(f'{屬}({R})'), -1), 常(符 * _n(m.group('n'))), -1))
        w.函單位.add(_符單位((m.group('sym') or '').strip()))
        w.寫(f"短句：{屬}({C}) = {屬}({R}) {('−' if 符 < 0 else '+')} {m.group('n')}{m.group('sym') or ''}")
        return True
    return False

def 問屬性(w, t):
    形 = '|'.join(map(re.escape, _補詞['屬性形容']))
    m = re.match('^How (?P<f>' + 形 + ') is (?P<C>' + _NAME + ')(?: in (?P<u>[a-z]+))?\\??$', t)
    if not m or not w.函單位:
        return None
    屬 = _補詞['屬性形容'][m.group('f')]
    單 = {x for x in w.函單位}
    if len(單) != 1:
        raise 拒('單位混用')
    原 = next(iter(單)) or None
    w.寫(f"單位：整題沿用同一單位（{原 or '無符號'}）；問句指定 {m.group('u') or '沿用'}，最後再換算")
    式 = 變(f"{屬}({m.group('C').lower()})")
    if m.group('u') and 原:
        倍 = 單位換算.倍(原, m.group('u'))
        if 倍 is None:
            raise 拒('單位換算表查不到')
        式 = 乘(式, 倍)
        w.寫(f"換算：1 {原} = {倍} {m.group('u')}（單位表）")
    return 式

def 讀子集(w, t):
    if not 開('子集補集'):
        return False
    c = w.集
    分 = '|'.join(map(re.escape, _補詞['分數值']))
    m = re.match('^(?P<f>' + 分 + '|' + _NUM + '%) (?:of )?the (?P<A>[a-z]+) are (?P<x>[a-z]+)$', t, re.I)
    if m:
        A = _s(m.group('A'))
        f = m.group('f').lower()
        ff = _補詞['分數值'][f] if f in _補詞['分數值'] else _n(f[:-1]) / 100
        c.setdefault('全', A)
        if c['全'] != A:
            raise 拒('兩個不同的全集')
        T = 變('T')
        x = m.group('x')
        c.setdefault('部', {})[x] = 乘(T, ff)
        c.setdefault('序', []).append(x)
        w.寫(f"短句：{x} = {m.group('f')} × T（T＝{A} 總數，未知）")
        return True
    m = re.match('^The rest (?:are|is) (?P<y>[a-z]+)$', t, re.I)
    if m and c.get('部'):
        rest = 變('T')
        for e in c['部'].values():
            rest = 加(rest, e, -1)
        c['部'][m.group('y')] = rest
        c['序'].append(m.group('y'))
        w.寫(f"短句：{m.group('y')} = T − " + ' − '.join(c['部']).replace(m.group('y'), '').strip(' −') + '（其餘＝1 − 已說的份）')
        return True
    m = re.match('^Among the (?P<g>[a-z]+), (?P<n>' + _NUM + ')% (?:are|is) (?P<z>[a-z]+)$', t, re.I)
    if m and c.get('部'):
        g = next((k for k in c['部'] if _s(k) == _s(m.group('g')) or _s(m.group('g')).startswith(_s(k))), None)
        if not g:
            raise 拒('子集的母集沒定義')
        z = m.group('z')
        c.setdefault('子', {}).setdefault(g, {})[z] = 乘(c['部'][g], _n(m.group('n')) / 100)
        w.寫(f"短句：{z} = {m.group('n')}% × {g}（{z} 是 {g} 的子集）")
        return True
    m = re.match('^There (?:are|is) (?P<n>' + _NUM + ') (?P<adj>[a-z]+) (?P<g>[a-z]+)$', t, re.I)
    if m and c.get('部'):
        g = next((k for k in c['部'] if _s(k) == _s(m.group('g'))), None)
        if not g:
            return False
        已 = c.get('子', {}).get(g, {})
        if not 已:
            raise 拒('沒有已說的子集可以取補集')
        餘 = c['部'][g]
        for e in 已.values():
            餘 = 加(餘, e, -1)
        w.eqs.append(加(餘, 常(_n(m.group('n'))), -1))
        w.推測 = True
        w.寫(f"短句：{m.group('adj')} {g} = {m.group('n')}（新子集名；推測：補集＝{g} − {'、'.join(已)}；{m.group('adj')} 與 {'、'.join(已)} 互補）")
        w.寫(f"等式：{g} − {'、'.join(已)} = {m.group('n')}")
        return True
    m = re.match('^[A-Z][A-Za-z ]+ (?:is|are) (?:populated|inhabited|home)[a-z ]* (?:by|to) (?P<A>[a-z]+)$', t)
    if m:
        w.寫(f"短句：地點 → 著名／居住（{m.group('A')}），未知名詞 {m.group('A')} 先當代號")
        return True
    return False

def 問子集(w, t):
    c = w.集
    m = re.match('^How many (?P<x>[a-z]+) (?P<A>[a-z]+) are there\\??$', t, re.I)
    if not m or not c.get('部'):
        return None
    x = m.group('x')
    if _s(m.group('A')) != c.get('全'):
        raise 拒('所求全集不同')
    if x not in c['部']:
        raise 拒('所求子集沒定義')
    w.寫(f'所求：{x}')
    return c['部'][x]

def 讀交易(w, t):
    if not 開('價值交易'):
        return False
    財 = w.財
    m = re.match('^(?P<A>' + _NAME + ')(?:[ ,a-zA-Z]*?) (?:' + 詞('起始') + ') \\$(?P<v>' + _NUM + ') worth of (?P<o>[a-z ]+)$', t)
    if m:
        A, o = (m.group('A').lower(), _單位字(m.group('o')))
        a = w.新('a')
        單 = w.新('p')
        財.update(主=A, 物=o, 數=a, 單價=單, 錢0=常(0), 錢=常(0), 物量=變(a))
        w.延後.append((a, 單, _n(m.group('v'))))
        w.末主 = A
        w.寫(f"短句：{A} 有 {o}，數量未知 set {a}；{a} × 單價{單} = ${m.group('v')}（價值等同）")
        w.寫(f'【預設】沒提到 {A} 起始的 $ → 第一個時間點 $ = 0')
        return True
    if not 財:
        return False
    m = re.match('^(?P<A>He|She|' + _NAME + ') (?:' + 詞('賣出') + ') (?P<n>' + _NUM + ') (?P<o>[a-z ]+?) to (?P<B>' + _NAME + ')$', t)
    if m:
        A = _人(w, m.group('A')) if m.group('A') in ('He', 'She') else m.group('A').lower()
        if A != 財['主'] or _單位字(m.group('o')) != 財['物']:
            return False
        n = _n(m.group('n'))
        財['賣'] = n
        財['買家'] = m.group('B').lower()
        財['物量'] = 加(財['物量'], 常(n), -1)
        w.寫(f"短句：交易事件：{A} 給出 {n} {財['物']}，{財['買家']} 付款（1 {財['物']} = 單價 {財['單價']}）")
        return True
    m = re.match('^After (?P<B>she|he|' + _NAME + ') (?:' + 詞('付款') + ') (?:him|her|' + _NAME + '), (?:he|she|' + _NAME + ') (?:' + 詞('起始') + ') \\$(?P<m>' + _NUM + ')$', t, re.I)
    if m and '賣' in 財:
        收 = 常(_n(m.group('m')))
        w.eqs.append(加(加(變(財['單價']), 常(Fraction(1)), 0) if False else 乘(變(財['單價']), 財['賣']), 加(收, 財['錢0'], -1), -1))
        w.寫(f"短句：付款後 {財['主']} 有 ${m.group('m')}；收到 = ${m.group('m')} − 起始 $0 = ${m.group('m')}")
        w.寫(f"等式：{財['賣']} × 單價{財['單價']} = {m.group('m')}")
        return True
    return False

def 問交易(w, t):
    財 = w.財
    m = re.match('^How many (?P<o>[a-z ]+?) (?:does|did|do) (?P<A>' + _NAME + ') have left\\??$', t, re.I)
    if not m or not 財 or '賣' not in 財:
        return None
    if m.group('A').lower() != 財['主'] or _單位字(m.group('o')) != 財['物']:
        raise 拒('所求主人或物不同')
    w.寫(f"所求：{財['主']} 剩下的 {財['物']} = {財['數']} − {財['賣']}")
    return 財['物量']
帳族們 = ('擁有', '增減', '比較', '倍數', '每份', '平均上限')

def 族開(x):
    return 開('帳本') and 開(x)

def 五開(x):
    if not (族開(x) and os.environ.get('英文讀解_五任', '1') != '0'):
        return False
    return True

def _性別表():
    import json as _j
    try:
        d = _j.load(open(os.path.join(_HERE, '知識庫', '人名性別.json'), encoding='utf-8'))
        return (set(d['女詞']), set(d['男詞']), set(d['女名']), set(d['男名']))
    except Exception:
        return (set(), set(), set(), set())
_女詞, _男詞, _女名, _男名 = _性別表()

def _性(w, k):
    k = (k or '').lower()
    g = getattr(w, '性', {}).get(k)
    if g:
        return g
    尾 = k.split()[-1] if k else k
    if 尾 in _女詞:
        return 'f'
    if 尾 in _男詞:
        return 'm'
    if k in _女名:
        return 'f'
    if k in _男名:
        return 'm'
    return getattr(w, '性弱', {}).get(k)

def _性掃(w, 原題, 句們):
    w.性 = getattr(w, '性', {})
    for m in re.finditer('\\b(Mrs|Ms|Miss|Mr)\\.? ?([A-Z][a-z]+)', 原題 or ''):
        g = 'm' if m.group(1) == 'Mr' else 'f'
        w.性.setdefault((m.group(1) + m.group(2)).lower(), g)
        w.性.setdefault(m.group(2).lower(), g)
    for t in 句們:
        名 = {m.group(1).lower() for m in re.finditer("(?<![A-Za-z])([A-Z][a-z]+)(?:'s)?\\b", t) if not _非人鍵(w, m.group(1).lower())} - {'how', 'what', 'who', 'where', 'which', 'there'}
        名 = {x for x in 名 if x in w.已見人}
        m0 = re.match('([A-Z][a-z]+)\\b', t)
        if len(名) != 1 or not m0 or m0.group(1).lower() not in 名:
            continue
        後 = t[m0.end():]
        有男 = bool(re.search('\\b(?:he|his|him|himself)\\b', 後, re.I))
        有女 = bool(re.search('\\b(?:she|her|hers|herself)\\b', 後, re.I))
        if 有男 != 有女:
            w.性弱 = getattr(w, '性弱', {})
            w.性弱.setdefault(m0.group(1).lower(), 'm' if 有男 else 'f')

def _代名鎖掃(w, 句們):
    w.代名鎖 = dict(getattr(w, '代名鎖', {}))
    見 = []
    已定 = set()
    for t in 句們:
        for m in re.finditer('(?<![A-Za-z])([A-Z][a-z]+)\\b|\\b(he|his|him|himself|she|her|hers|herself)\\b', t, re.I):
            if m.group(1) and m.group(1)[0].isupper() and (m.group(1).lower() in w.已見人) and (not _非人鍵(w, m.group(1).lower())):
                if m.group(1).lower() not in 見:
                    見.append(m.group(1).lower())
                continue
            p = (m.group(2) or m.group(1) or '').lower()
            if p not in ('he', 'his', 'him', 'himself', 'she', 'her', 'hers', 'herself'):
                continue
            g = 'f' if p in ('she', 'her', 'hers', 'herself') else 'm'
            if g in 已定:
                continue
            已定.add(g)
            候 = [x for x in 見 if _性(w, x) in (g, None)]
            if len(候) == 1 and _性(w, 候[0]) == g:
                w.代名鎖.setdefault(g, 候[0])

def _提(w, k):
    if k and (not k.startswith('@')):
        w.提及 = getattr(w, '提及', []) + [k]
    return k
_二七主詞RE = re.compile("(?:(?:Then|Later|Now|Next|After that|Finally|Meanwhile|(?:Last|This|Next|On|Over) (?:the )?[A-Za-z]+),? )?(?:(?:A|An|The) (?P<普>[a-z]+)\\b(?! of\\b)|(?P<名>[A-Z][a-z]+)\\b(?!'s? (?:of|is|was)\\b))")

def 代名主詞回指(s, i, 代):
    p = (代 or '').lower()
    g = 'f' if p in ('she', 'her', 'hers', 'herself') else 'm' if p in ('he', 'him', 'his', 'himself') else None
    主們 = []
    for m0 in re.finditer('[^.!?]+[.!?]?', s):
        st, t = (m0.start(), m0.group(0))
        if st > i:
            break
        m = _二七主詞RE.match(t, len(t) - len(t.lstrip()))
        if not m or st + m.start() >= i:
            continue
        x = (m.group('普') or m.group('名') or '').lower()
        if not x or x in _FN or x in ('it', 'what', 'how', 'find', 'calculate', 'there', 'here'):
            continue
        主們.append(x)
    if not 主們:
        return None
    相 = lambda x: g is None or _性(None, x) in (g, None)
    候 = []
    for x in 主們:
        if 相(x) and x not in 候:
            候.append(x)
    return 候[0] if len(候) == 1 else None

def _最近相符(序列, 合):
    for x in reversed(序列):
        if 合(x):
            return [x]
    return []

def _物提(w, 物, 動):
    if 物 and 動:
        w.物提及 = getattr(w, '物提及', []) + [(物, _lem(動.split()[0]))]
_補詞.update({'得動詞': ['get', 'buy', 'find', 'receive', 'earn', 'collect', 'pick', 'add', 'catch', 'win', 'make', 'bake', 'grow', 'save', 'gather', 'harvest', 'obtain', 'acquire', 'purchase', 'borrow', 'procure', 'plant', 'bring', 'take', 'put', 'gain', 'snap up', 'get hold of', 'invest', 'pick up', 'buy up', 'order'], '失動詞': ['give', 'eat', 'lose', 'sell', 'spend', 'use', 'break', 'die', 'donate', 'lend', 'pay', 'remove', 'delete', 'drink', 'throw', 'destroy', 'waste', 'discard', 'give away', 'throw away', 'pop', 'burst', 'trade', 'mail', 'send', 'shred'], '到場動詞': ['come', 'join', 'arrive', 'fly up', 'fly', 'start', 'show up', 'jump', 'swim', 'walk', 'climb', 'land'], '離場動詞': ['leave', 'fly away', 'go away', 'go home', 'run away', 'swim away', 'walk away', 'die', 'go'], '擁有動詞': ['has', 'have', 'had', 'owns', 'own', 'owned', 'holds', 'held', 'is holding'], '起點詞': 概念詞.說法('起點·帳本'), '現在詞': ['now', 'left', 'still', 'in the end', 'at the end', 'remaining', 'after that', 'then']})
_FN = {'the', 'a', 'an', 'there', 'how', 'if', 'each', 'then', 'now', 'after', 'in', 'on', 'at', 'when', 'by', 'during', 'later', 'finally', 'some', 'this', 'that', 'his', 'her', 'their', 'our', 'my', 'your', 'its', 'what', 'one', 'every', 'because', 'last', 'next', 'yesterday', 'today', 'tomorrow', 'while', 'before', 'since', 'so', 'but', 'and', 'with', 'for', 'from', 'of', 'to', 'all', 'both', 'he', 'she', 'they', 'it', 'we', 'you', 'i', 'mr', 'mrs', 'ms', 'dr', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'per', 'half', 'most', 'only', 'over', 'about', 'these', 'those', 'another', 'other', 'among', 'between', 'no', 'not', 'once', 'twice', 'her', 'him'}

def _非人鍵(w, p):
    if not _句成.人名統一開():
        return p in _FN
    return not _句成.是人(p, getattr(w, '十三全文', '') or None)
_STOP = {'to', 'from', 'in', 'on', 'at', 'for', 'than', 'with', 'by', 'each', 'per', 'and', 'but', 'then', 'while', 'so', 'if', 'as', 'into', 'onto', 'left', 'more', 'fewer', 'less', 'now', 'that', 'who', 'which', 'every', 'a', 'an', 'the', 'is', 'are', 'was', 'were', 'has', 'have', 'had', 'this', 'after', 'before', 'during', 'today', 'yesterday', 'altogether', 'total', 'all', 'his', 'her', 'their', 'its', 'my', 'your', 'our', 'of', 'will', 'did', 'does', 'do', 'can', 'could', 'would', 'should', 'there', 'when', 'because', 'since', 'until', 'out', 'up', 'away', 'back', 'down', 'still', 'him', 'them', 'it', 'both', 'about', 'over', 'under', 'around', 'through', 'together', 'too', 'also'}
_三一交換RE = re.compile('\\b(?:trad(?:e|es|ed|ing)|swap(?:s|ped|ping)?|exchang(?:e|es|ed|ing))\\b(?! away| off| out)', re.I)

def _三一交換無向句(s):
    return 開('三一交換無向') and bool(_三一交換RE.search(s))

def _詞們(概念):
    if 概念 == '失動詞' and 開('三一交換無向'):
        原 = [x.lower() for x in _概念詞們(概念)]
        return [x for x in 原 if x not in ('trade', 'swap', 'exchange')] + [f'{x} {p}' for x in ('trade', 'swap', 'exchange') if x in 原 for p in ('away', 'off')]
    if 概念 == '起點詞' and 概念詞.開():
        return [x.lower() for x in 概念詞.說法('起點·帳本')]
    return [x.lower() for x in _概念詞們(概念)]
_wn = None

def _動還原開():
    return '--不要讀解_動詞還原' not in sys.argv and os.environ.get('英文讀解_動詞還原') != '0'
from 查詢帳_入口 import 記帳 as _記帳
import 題文正規

@_記帳('英文讀解._morphy或原')
def _morphy或原(v, pos):
    return _WN.morphy(v, pos) or v

def _lem(v, pos='v'):
    global _wn
    v = v.lower()
    if pos == 'v' and v == 'found' and (os.environ.get('英文讀解_六任', '1') != '0') and ('--不要讀解_句面正規' not in sys.argv):
        return 'find'
    if pos == 'v' and _動還原開():
        L = _載('語法模組_語形還原', ('語形', '還原.py'))
        if L is not None:
            try:
                c = next((c for c in L._候選(v) if c[0] == 'v'), None)
            except Exception:
                c = None
            if c is not None:
                return c[1]
    try:
        if _wn is None:
            _wn = _WN
        return _morphy或原(v, pos)
    except Exception:
        return v

def _單(w):
    w = w.lower()
    if w in ('dollars', 'dollar', '$'):
        return 'dollar'
    if w in ('feet',):
        return 'foot'
    if w in ('people',):
        return 'person'
    if '--不要讀解_語形還原' not in sys.argv and os.environ.get('英文讀解_語形還原') != '0':
        L = _載('語法模組_語形還原', ('語形', '還原.py'))
        if L is not None:
            try:
                n = next((c for c in L._候選(w) if c[0] == 'n'), None)
            except Exception:
                n = None
            if n is not None:
                return n[1]
        K = _載('語法模組_語形構詞', ('語形', '構詞.py'))
        if K is not None and w.endswith('s') and K.開():
            try:
                n = K.單數(w)
            except Exception:
                n = None
            if n:
                return n
    r = _lem(w, 'n')
    if r == w and w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        return _s(w)
    return r

def _物(x):
    ws = [t for t in re.split('\\s+', x.strip().lower()) if t]
    while ws and ws[0] in ('the', 'a', 'an', 'his', 'her', 'their', 'its', 'my', 'your', 'our', 'those', 'these', 'of', 'them'):
        ws = ws[1:]
    r = ' '.join((_單(t) for t in ws))
    if r == 'money' and 六開('錢同義'):
        return 'dollar'
    return r

def _是容器(h):
    return any((re.fullmatch(詞('容器'), x) for x in (h, h + 's', h + 'es')))

def _頭(x):
    if not x:
        return x
    return x.split(' of ')[0].split()[-1]

def _是下位(a, b):
    if '--不要讀解_集合屬於' not in sys.argv and os.environ.get('英文讀解_集合屬於') != '0':
        try:
            if '集合' not in _知快:
                sys.path.insert(0, os.path.join(_HERE, '常識'))
                import 集合 as _集
                _知快['集合'] = _集
            S = _知快['集合']
        except Exception:
            S = None
        if S is not None:
            try:
                if a == b or S.正(a) == S.正(b):
                    return False
                r = S.屬於(a, b)
                return r.get('值') == 1 and r.get('方式') == '類'
            except Exception:
                return False
    try:
        _lem('x')
        A = _wn.synsets(a.replace(' ', '_'), 'n')
        B = set(_wn.synsets(b.replace(' ', '_'), 'n'))
        return any((B & set(s.closure(lambda z: z.hypernyms() + z.instance_hypernyms())) for s in A))
    except Exception:
        return False

def _自持不移(v, prt=''):
    return os.environ.get('讀英文三十四觀察') != '0' and (_動類(v, prt) == '+' or bool({_lem(v), f'{_lem(v)} {prt}'.strip()} & set(_二八進出表()['觀察'])))

def _動類(v, prt=''):
    L = _lem(v)
    k = (L + ' ' + prt).strip()
    if L in ('trade', 'swap', 'exchange') and prt not in ('away', 'off', 'out') and 開('三一交換無向'):
        return None
    if L in ('trade', 'swap', 'exchange') and prt in ('away', 'off', 'out') and 開('三一交換無向'):
        return '-'
    if k in _詞們('失動詞') or (L in _詞們('失動詞') and prt in ('', 'away', 'out')):
        return '-'
    if L in ('dedicate', 'devote') and (not prt) and 開('二六奉獻'):
        return '-'
    if L == 'ship' and prt in ('', 'away', 'out') and 開('二二運走'):
        return '-'
    if k in _詞們('離場動詞'):
        return '離'
    if k in _詞們('得動詞') or (L in _詞們('得動詞') and prt in ('', 'up')):
        return '+'
    if k in _詞們('到場動詞') or L in _詞們('到場動詞'):
        return '到'
    if not prt and _四二開('四二框架動詞'):
        x = _四二框架表().get(L)
        if x is None and _四九數字動詞開():
            x = _四九數字動詞表().get(L)
        if x is not None:
            return x
    if not prt and os.environ.get('字典_借樹', '0') != '0':
        return _字典借樹(v)
    return None
_字典借樹快 = {}
_字典借樹中 = []
_字典借樹排除 = {'deliver', 'ship'}

def _字典借樹(v):
    if _字典借樹中:
        return None
    w = v.lower()
    if w in _字典借樹快:
        return _字典借樹快[w]
    if not _字典借樹動詞形(w):
        _字典借樹快[w] = None
        return None
    r = None
    _字典借樹中.append(1)
    try:
        if '提供_詞彙' not in _字典借樹快:
            import importlib.util as _u
            _s = _u.spec_from_file_location('提供_詞彙', os.path.join(_HERE, '介面', '提供_詞彙.py'))
            _m = _u.module_from_spec(_s)
            _s.loader.exec_module(_m)
            _字典借樹快['提供_詞彙'] = _m
        P = _字典借樹快['提供_詞彙']
        d = P.動詞方向(w)
        if d.get('來源') == ['樹'] and d.get('方向') in ('+', '-'):
            T = P._字表()
            L = _lem(w)
            if L not in _字典借樹排除 and (not any((w in getattr(T, 名, ()) or L in getattr(T, 名, ()) for 名 in ('給', '兩頭', '分離')))):
                r = d['方向']
    except Exception:
        r = None
    finally:
        _字典借樹中.pop()
    _字典借樹快[w] = r
    return r

def _字典借樹動詞形(w):
    if w.endswith('ing'):
        return False
    L = _lem(w)
    if _lem(L) != L:
        return False
    try:
        return w in 概念詞.詞形(L)
    except Exception:
        return w == L

def _四九數字動詞開():
    return '--不要讀解_四九數字動詞' not in sys.argv and os.environ.get('英文讀解_四九數字動詞') != '0'

def _四九數字動詞表():
    if '表' not in _四九數字動詞快:
        try:
            import 英文讀解_查詞 as _查詞
            d = {k: L[0]['原始'] for k, L in _查詞.本領域('數學應用題').items() if L and L[0].get('出處') == '數字動詞表.json'}
            _四九數字動詞快['表'] = {k: '-' for k, v in d.items() if k != '_meta' and isinstance(v, dict) and (v.get('類') == '給' and v.get('方向') == '轉移' or (v.get('類') == '失' and v.get('方向') == '-'))}
        except Exception:
            _四九數字動詞快['表'] = {}
    return _四九數字動詞快['表']
_四九數字動詞快 = {}
_四二框架快 = {}

def _四二框架表():
    if '表' not in _四二框架快:
        try:
            import json as _json
            d = _json.load(open(os.path.join(_HERE, '知識庫', '框架動詞_FrameNet.json'), encoding='utf-8'))
            _四二框架快['表'] = {v: x['方向'] for v, x in d.get('上線', {}).items() if x.get('方向') in ('+', '-')}
        except Exception:
            _四二框架快['表'] = {}
    return _四二框架快['表']

class 帳狀:

    def __init__(s):
        s.帳 = {}
        s.初 = {}
        s.毒 = set()
        s.事 = []
        s.人 = []
        s.末物 = None
        s.末主 = None
        s.末場 = None
        s.率 = {}
        s.比 = []

def _帳(w):
    if not hasattr(w, '帳'):
        w.帳 = 帳狀()
        w.字 = {}
    return w.帳

def _字(w, n):
    v = w.新('n')
    w.字[v] = _n(n) if not isinstance(n, Fraction) else n
    return 變(v)

def _名們(w, 句們):
    B = _帳(w)
    for t in 句們:
        for m in re.finditer("\\b([A-Z][a-z]+)(?:'s)?\\b", t):
            x = m.group(1)
            if _非人鍵(w, x.lower()) or x.lower() in ('how', 'what'):
                continue
            if m.start() == 0 and x.lower() in ('there', 'each', 'if', 'after', 'then'):
                continue
            if x.lower() not in B.人:
                B.人.append(x.lower())
_二三地介 = '(?:to|in|at|from|into|reached|reach|reaches|visited|visit|visits|toward|towards|near|across|around|through|leave|left|leaves)'

def _二三地名(w, p):
    if not 開('二三地名'):
        return False
    全 = getattr(w, '十三全文', '') or ''
    出 = list(re.finditer('\\b' + re.escape(p) + '\\b', 全, re.I))
    if not 出 or not all((re.search('\\b' + _二三地介 + ' (?:the )?$', 全[:m.start()], re.I) for m in 出)):
        return False
    try:
        global _wn
        if _wn is None:
            _wn = _WN
        return any((x.lexname() == 'noun.location' for x in _wn.synsets(p, 'n')))
    except Exception:
        return False
_代名非人 = {'january', 'february', 'march', 'july', 'september', 'october', 'november', 'december', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'}

def _主(w, s, 句首=True, 排除=None):
    B = _帳(w)
    s = s.strip().lower()
    s = re.sub('^(?:the|a|an) ', '', s)
    if 五開('代名詞性別'):
        mp = re.match('^(his|her) (\\w+)$', s)
        if mp and mp.group(2) not in ('he', 'she'):
            try:
                _主(w, mp.group(1), 句首, 排除)
            except 拒:
                pass
        if re.fullmatch('our (?:class|group|team|family|school|club|troop|band|choir)', s):
            w.寫(f'【推測】{s} ＝ we（說話者這一群）')
            return 'we'
    if s in ('he', 'she', 'him', 'her') and 七開('代名詞無前文') and (not any((not p.startswith('@') and p not in ('i', 'you', 'we', 'they', 'he', 'she') for p in w.已見人))):
        r = 'he' if s in ('he', 'him') else 'she'
        if r not in w.已見人:
            w.寫(f'【推測】代名詞 {s}：整題前文沒有人名 → 當成題目裡唯一的人（代號 {r}）')
            _推記(w, '代名詞無前文', None, r)
        w.已見人.add(r)
        return r
    if s in ('he', 'she', 'him', 'her') and 五開('代名詞性別'):
        g = 'm' if s in ('he', 'him') else 'f'
        人 = sorted((p for p in w.已見人 if not p.startswith('@') and p not in ('i', 'you', 'we', 'they', 排除) and (not (_非人鍵(w, p) and 十開('代名詞去功能詞'))) and (not _二三地名(w, p))))
        if _句成.人名統一開():
            人 = _句成.人鍵們(人, getattr(w, '十三全文', '') or None, 收普通人=True) or 人
            人 = [p for p in 人 if not _句成._複數普通(p, getattr(w, '十三全文', '') or None)]
        相容 = [p for p in 人 if _性(w, p) in (g, None)]
        if len(相容) > 1 and 開('三一代名全段'):
            像 = _三一代名候選(w, 相容, g)
            if len(像) == 1:
                w.寫(f'短句：代名詞 {s} → {像[0]}（全段 {len(相容)} 個同性別／不明人選，像人名只有 {像[0]}）')
                相容 = 像
            elif len(像) > 1:
                w.寫(f"【通報】代名詞 {s} 有 {len(像)} 個候選人：{'、'.join(像)}")
                相容 = 像
        if _句成.代名統一開():
            w.代名鎖 = dict(getattr(w, '代名鎖', {}))
            清 = [p for p in 相容 if not any((q != p and p.startswith(q) for q in 相容)) and p not in _代名非人]
            清 = _三一代名候選(w, 清, g) or 清
            r = _句成.代名鎖定(s, 清 or 相容, lambda p: _性(w, p), w.代名鎖, (排除,), getattr(w, '十三全文', '') or None)
            if r.get('併'):
                w.寫('【併人】' + '、'.join((f'{p}→{q}（{why}）' for p, (q, why) in r['併'].items())))
            if r['指']:
                if len(人) > 1:
                    w.寫(f"短句：代名詞 {s} → {r['指']}（{r['依據']}）")
                return _提(w, r['指'])
            if r['爭議']:
                w.代名爭議 = getattr(w, '代名爭議', []) + [{'代': s, '候選': r['候選']}]
                raise 拒(f"【爭議】代名詞 {s} 有 {len(r['候選'])} 個候選人：{'、'.join(r['候選'])}（不綁，進長尾）")
        鎖 = getattr(w, '代名鎖', {}) if _十四開('代名詞鎖定') else {}
        if len(相容) > 1 and 鎖.get(g) in 相容:
            r = 鎖[g]
            w.寫(f'短句：代名詞 {s} → {r}（代指鏈第一次就鎖定 {r}，沿用）')
            return _提(w, r)
        if getattr(w, '受方剛出現', False) and (not getattr(w, '在問句', False)) and (len(相容) > 1):
            w.寫(f'【推測】代名詞 {s}：前一句有受方，仍照最近同性別人物猜')
        if len(相容) == 1:
            r = 相容[0]
            if len(人) > 1:
                w.寫(f'短句：代名詞 {s} → {r}（同性別只有這一人）' if _性(w, r) == g else f'【推測】代名詞 {s} → {r}（其他人性別不合，{r} 性別不明）')
            if _十四開('代名詞鎖定') and _性(w, r) == g:
                w.代名鎖 = {**getattr(w, '代名鎖', {}), g: getattr(w, '代名鎖', {}).get(g, r)}
            return _提(w, r)
        近 = _最近相符(getattr(w, '提及', []), lambda p: p in 相容)
        if 近:
            w.寫(f'【推測】代名詞 {s} 有 {len(相容)} 個同性別人選，指回最近提到的 {近[0]}')
            if _十四開('代名詞鎖定') and _性(w, 近[0]) == g:
                w.代名鎖 = {**getattr(w, '代名鎖', {}), g: getattr(w, '代名鎖', {}).get(g, 近[0])}
            return _提(w, 近[0])
    if s in ('he', 'she', 'him', 'her'):
        人 = sorted((p for p in w.已見人 if not p.startswith('@') and ' ' not in p and (p not in ('i', 'you', 'we', 'they', 排除)) and (not _二三地名(w, p))))
        if _句成.人名統一開():
            人 = _句成.人鍵們([p for p in 人 if not _非人鍵(w, p)], getattr(w, '十三全文', '') or None, 收普通人=True) or 人
            人 = [p for p in 人 if not _句成._複數普通(p, getattr(w, '十三全文', '') or None)]
        if getattr(w, '受方剛出現', False) and (not getattr(w, '在問句', False)):
            if _守():
                raise 拒(f'代名詞 {s} 緊接在有受方（to 某人）的句子後，可能指受方')
            w.寫(f'【推測】代名詞 {s}：前一句有受方，仍照前文主詞猜')
        if len(人) != 1:
            if _守() or not B.末主 or B.末主 == 排除 or B.末主.startswith('@'):
                raise 拒(f'代名詞 {s} 有 {len(人)} 個人選')
            w.寫(f'【推測】代名詞 {s} 有 {len(人)} 個人選，猜＝最近的帳主 {B.末主}')
            return B.末主
        return 人[0]
    if s == 'it' and 開('二十it回指'):
        鎖 = getattr(w, '代名鎖', {})
        if 鎖.get('it'):
            return 鎖['it']
        人名 = set(B.人)
        候 = []
        for 主, _物0 in B.帳:
            if 主 and 主 not in 候 and (not 主.startswith('@')) and (主 not in 人名) and (主 != 排除) and (主 not in ('i', 'you', 'we', 'they', 'he', 'she', 'it', 'him', 'her', 'them')) and re.fullmatch('[a-z]+', 主):
                候.append(主)
        if len(候) == 1:
            w.代名鎖 = {**鎖, 'it': 候[0]}
            w.寫(f'短句：代名詞 it → {候[0]}（前文唯一的非人帳主，第一次就鎖定）')
            return 候[0]
    if s in ('they', 'them'):
        if w.群.get('they'):
            return 'they'
        if 五開('群組主詞'):
            return 'they'
        raise 拒('they 沒有前文主詞群')
    if s in ('i', 'you', 'we'):
        return s
    if 開('二十場主') and re.fullmatch('[a-z]+', s) and (s not in B.人) and any((主 == '@' + s for 主, _ in B.帳)) and (not any((主 == s for 主, _ in B.帳))):
        w.寫(f'短句：主詞 the {s} ＝ 前文的場所 @{s}（同一本帳）')
        return '@' + s
    if re.fullmatch(_四二容器, s) and s not in B.人 and (not any((主 == s for 主, _ in B.帳))) and (os.environ.get('讀英文二十三容器主', '1') not in ('0', 'false', 'False')):
        w.寫(f'短句：主詞 the {s} 是容器 → 場所帳 @{s}')
        return '@' + s
    return _提(w, _物(s) if ' ' in s else s)

def _NP列(txt):
    parts = re.split(',\\s*and\\s+|,\\s*|\\s+and\\s+', txt.strip())
    out = []
    for p in parts:
        m = re.fullmatch('(' + _NUM + ")\\s+((?:[a-z\\-']+\\s+){0,3}[a-z\\-']+)", p.strip())
        if not m:
            return None
        ws = m.group(2).split()
        if any((x in _STOP and x != 'of' for x in ws)) or ws[-1] == 'of':
            return None
        out.append((m.group(1), _物(m.group(2))))
    return out
_場 = '(?:in|on|at|inside|into) (?!all\\b|total\\b|the end\\b|first\\b|the start\\b|the beginning\\b)(?:the |a |an |his |her |their |my |your |our )?(?P<loc>[a-z][a-z\\- ]*?)'
_去處觀察動 = {'count', 'see', 'notice', 'spot', 'observe'}
_去處放置動 = {'put', 'place', 'set', 'stack', 'load', 'unload', 'lay', 'pile', 'hang', 'store', 'pack', 'deposit', 'arrange'}
_去處尾 = re.compile("(?P<q>.+?) (?:in|on|onto|into|inside|at) (?!all\\b|total\\b|the end\\b|first\\b|the start\\b|the beginning\\b|once\\b|least\\b)(?:(?P<poss>his|her|their|its|my|your|our|[A-Z][a-z]+'s)(?P<own> own)? |(?:the |a |an )?(?:(?:separate|different|other|another|second|new|nearby) )?)(?P<loc>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?)(?: (?:on|in|at|inside|under|near|beside|by) (?:the |a |an |his |her |their )?(?P<host>[a-z][a-z\\-]*))?")

def _去處開():
    return os.environ.get('讀解去處', '1') != '0'

def _去處解析(w, rest, 主):
    m = _去處尾.fullmatch(rest)
    if not m or re.search('\\b(?:and|or|than|each|per|every)\\b', m.group('loc')):
        return (rest, None)
    loc = m.group('loc')
    if re.fullmatch('(?:all|total|the end|a row|a line|order|time|place|front|half|pairs?|groups?|piles?|stacks?|rows?|bags? of .*)', loc):
        return (rest, None)
    B = _帳(w)
    主們 = {k[0] for k in B.帳}
    poss = m.group('poss')
    if poss:
        if m.group('own') or (poss in ('his', 'her', 'their') and 主 in w.已見人 and (not 主.startswith('@')) and (_性(w, 主) in (None, 'm' if poss == 'his' else 'f' if poss == 'her' else None)) and re.fullmatch('[a-z]+', 主 or '') and (主 not in _二六角色全詞())):
            P = 主
        elif poss.endswith("'s"):
            P = _主(w, poss[:-2])
        elif poss in ('his', 'her'):
            try:
                P = _主(w, 'him' if poss == 'his' else 'her', 排除=主)
            except 拒:
                return (rest, None)
        else:
            return (rest, None)
        return (m.group('q'), ('人', P))
    名 = _物(loc)
    if 名 in 主們 and (not 名.startswith('@')):
        return (m.group('q'), ('處', 名, None))
    外 = '@' + _物(m.group('host')) if m.group('host') else None
    return (m.group('q'), ('處', '@' + 名, 外))
_去處句動 = re.compile('(?i)^(?P<s>.+?) (?:\\w+ )?(?P<v>counted|counts|saw|sees|noticed|notices|spotted|spots|observed|observes|put|puts|placed|places|set|sets|stacked|stacks|loaded|loads|unloaded|unloads|laid|lays|piled|piles|hung|hangs|stored|stores|packed|packs|deposited|deposits|arranged|arranges) (?P<rest>\\d[\\d,]*(?: more)?(?: [a-z][a-z\\-]*)*? (?:in|on|onto|into|inside|at) .+?)\\.?$')

def _去處別帳值(w):
    所 = [x for x in w.過程 if str(x).startswith('所求：')]
    m = re.match('所求：(\\S+) 的 ', 所[0]) if len(所) == 1 else None
    if not m:
        return set()
    值 = set()
    for 量, P in getattr(w, '去處帳', []):
        if P != m.group(1):
            for k in 量 or {}:
                x = getattr(w, '字', {}).get(k)
                if isinstance(x, (int, Fraction)):
                    值.add(Fraction(x))
    return 值

def 去處們(q):
    if not _去處開():
        return []
    try:
        句們 = [x.strip() for x in _切句(q) if x.strip()]
    except Exception:
        return []
    鍵 = []
    for t in 句們:
        if t.endswith('?'):
            continue
        m = _去處句動.match(t)
        if not m:
            continue
        mm = _去處尾.fullmatch(m.group('rest'))
        if not mm or re.search('\\b(?:and|or|than|each|per|every)\\b', mm.group('loc')):
            continue
        if mm.group('own'):
            鍵.append(('own', _單(m.group('s').split()[-1].lower())))
        elif mm.group('poss'):
            鍵.append(('poss', mm.group('poss').lower(), _單(mm.group('loc').split()[-1])))
        else:
            鍵.append(('處', _單(mm.group('loc').split()[-1])))
    return 鍵

def 去處分處(q):
    return len(set(去處們(q))) > 1

def _二六角色全詞():
    return {x for k in ('代理', '買方', '供應', '外力') for x in _二六角色表().get(k, ())}

def _狀(w, 主, 物, 式, 句, 現=True):
    B = _帳(w)
    k = (主, 物)
    是數 = len(式) == 1 and str(next(iter(式))).startswith('n')
    if k in B.帳 and 七開('隱含變化') and (getattr(w, '時進', False) or 現) and 是數 and _隱含變化(w, 主, 物, k, 式):
        B.設於 = getattr(B, '設於', {})
        B.設於[k] = (len(B.事), True)
        return
    B.設於 = getattr(B, '設於', {})
    B.設於[k] = (len(B.事), 是數 and k not in B.帳)
    if k in B.帳:
        if B.帳[k] != B.初[k] and (not 現) and _十八開() and _首句過去(w):
            w.eqs.append(加(B.初[k], 式, -1))
            w.寫(f'短句：（時間點 1）{主} 有 {物}：起點 = {_顯式(式, w)}（狀態句過去式，和第一句同時點；事件在它之後）')
            B.末物, B.末主 = (物, 主)
            return
        if B.帳[k] != B.初[k] and (not 現) and 開('過去重述守門'):
            if _守():
                raise 拒(f'{主} 的 {物} 有事件後又用過去式重述（had／were），時點不明')
            w.寫(f'【推測】{主} 的 {物} 有事件後又用過去式重述，猜成現在的量')
        w.eqs.append(加(B.帳[k], 式, -1))
        w.寫(f'短句：（現在）{主} 有 {物}：帳 = {_顯式(式, w)}')
    else:
        v = w.新('s')
        w.eqs.append(加(變(v), 式, -1))
        B.帳[k] = 變(v)
        B.初[k] = 變(v)
        w.寫(f'短句：{主} 有 {物}：{v} = {_顯式(式, w)}')
    B.末物, B.末主 = (物, 主)

def _首句過去(w):
    全 = getattr(w, '十三全文', '') or ''
    首 = 題文正規.切句(全.strip(), '舊', maxsplit=1)[0] if 全 else ''
    return bool(re.search('\\b(?:had|was|were)\\b', 首)) and (not re.search('\\b(?:has|have|is|are)\\b', 首))

def _顯式(e, w=None):
    ts = []
    for x, c in e.items():
        if x == 1:
            ts.append(str(c))
        else:
            nm = f'{x}({w.字[x]})' if w is not None and x in getattr(w, '字', {}) else x
            ts.append(nm if c == 1 else f'{c}×{nm}')
    return ' + '.join(ts) if ts else '0'

def _找帳(w, 主, 物, 開新=True):
    B = _帳(w)
    if (主, 物) in B.帳:
        return (主, 物)
    if 主.startswith('@') and 開('二一場同頭') and (not any((k[0] == 主 for k in B.帳))):
        候場 = sorted({k[0] for k in B.帳 if k[0].startswith('@') and k[0].endswith(' ' + 主[1:])})
        if len(候場) == 1:
            主 = 候場[0]
            if (主, 物) in B.帳:
                return (主, 物)
    同主 = [k for k in B.帳 if k[0] == 主]
    候 = [k for k in 同主 if _頭(k[1]) == _頭(物) and (k[1].endswith(' ' + 物) or 物.endswith(' ' + k[1])) or (k[1].endswith(' of ' + 物) and (not _是容器(k[1].split(' of ')[0].split()[-1])))]
    if not 候 and 六開('容器名對帳'):
        候 = [k for k in 同主 if k[1].startswith(物 + ' of ')]
    if not 候 and 開新 and 開('二六名對帳'):
        物2 = _二六形容.sub('', 物)
        候2 = [k for k in 同主 if _二六簡稱(k[1], 物) or (物2 != 物 and (k[1] == 物2 or k[1].startswith(物2 + ' of ')))]
        if len(候2) == 1:
            w.寫(f'短句：（名詞對帳）{物} ＝ {候2[0][1]} 的簡稱（複合詞尾詞相同），記進同一本帳')
            return 候2[0]
    if len(候) == 1:
        return 候[0]
    if len(候) > 1:
        raise 拒(f'{主} 的 {物} 對到多本帳')
    if not 開新:
        return None
    v = w.新('s')
    B.帳[主, 物] = 變(v)
    B.初[主, 物] = 變(v)
    w.寫(f'短句：{主} 的 {物} 起點沒說：set {v}')
    w.未起 = getattr(w, '未起', []) + [(v, 主, 物)]
    return (主, 物)
_二六形容 = re.compile('^(?:new|fresh|more|extra|additional|other|brand new|brand-new|newly [a-z]+) ')

def _二六角色表():
    if '施事角色' not in _知快:
        try:
            import json as _json
            _知快['施事角色'] = _json.load(open(os.path.join(_HERE, '知識庫', '施事角色.json'), encoding='utf-8'))
        except Exception:
            _知快['施事角色'] = {}
    return _知快['施事角色']

def _二六職稱(主, P):
    頭 = P.lstrip('@').split()[-1]
    if 主 == 頭:
        return True
    根 = re.sub('(?:y|ery|ary|e)$', '', 頭)
    if len(根) >= 4 and any((主 == 根 + s or 主 == 頭 + s for s in ('er', 'ian', 'ist', 'or', 'arian'))):
        return True
    if not 開('三十職稱通用'):
        return False
    if len(根) == 3 and any((主 == 根 + s for s in ('er', 'ian', 'ist', 'or'))):
        return True
    try:
        for ss in _WN.synsets(主, 'n')[:2]:
            if ss.lexname() == 'noun.person' and re.search('\\b(?:' + re.escape(頭) + ('|' + re.escape(根) if len(根) >= 4 else '') + ')', ss.definition()):
                return True
    except Exception:
        pass
    return False
_三八取走動 = re.compile('(?:pick|picked|picks|picking|pick up|picked up|picks up|collect|collected|collects|take|took|takes|taken|take away|took away|remove|removed|removes|harvest|harvested|harvests|gather|gathered|gathers|haul|hauled|haul away|hauled away|carry away|carried away|cut|cuts|fetch|fetched)')

def _二六施事(w, 主, 物, 類, 對方, 動=None):
    B = _帳(w)
    s = _單(主).replace('-', ' ') if 主 else 主
    if not s or s.startswith('@') or any((k[0] == 主 for k in B.帳)) or (s in ('he', 'she', 'they', 'it', 'i', 'you', 'we', 'him', 'her', 'them')) or (類 not in ('+', '-', '到', '離')):
        return (主, 類, 對方)
    物2 = _二六形容.sub('', 物)
    持 = sorted({k[0] for k in B.帳 if k[0] != 主 and (k[1] in (物, 物2) or _頭(k[1]) == _頭(物2) or _二六簡稱(k[1], 物2) or (k[1] in 物2.split()[:-1]))})
    if len(持) != 1:
        return (主, 類, 對方)
    P = 持[0]
    表 = _二六角色表()
    角 = None
    外人 = 開('三一外人') and any((s in 表.get(名, ()) or s.split()[-1] in 表.get(名, ()) for 名 in ('買方', '供應', '外力')))
    if _二六職稱(s, P) and (not 外人) or s in 表.get('代理', ()):
        角 = '代理'
    else:
        for 名 in ('買方', '供應', '外力'):
            if s in 表.get(名, ()) or s.split()[-1] in 表.get(名, ()):
                角 = 名
                break
    得 = 類 in ('+', '到')
    if 角 in ('代理', '供應') and 得 and 動 and _三八取走動.fullmatch(str(動).lower().strip()) and _三八開('三八施事取走'):
        w.寫(f'短句：（施事：{主} 是{角}，{動} 是從 {P} 拿走：{P} 減）')
        return (P, '-', None)
    if 角 == '代理':
        新類 = 類
    elif 角 == '買方' and 得:
        新類 = '-'
    elif 角 == '供應':
        新類 = '+'
    elif 角 == '外力':
        新類 = '-'
    else:
        return (主, 類, 對方)
    w.寫(f"短句：（施事：{主} 是{角}，事件記到 {P} 的帳：{('加' if 新類 == '+' else '減')}）")
    return (P, 新類, None)

def _二六簡稱(長, 短):
    if not 長 or not 短 or ' ' in 長 or (' ' in 短) or (len(長) < len(短) + 3) or (not 長.endswith(短)):
        return False
    try:
        if not _WN.synsets(長, 'n'):
            return True
    except Exception:
        return True
    return _是下位(長, 短)

def _群主(w, 主, 物):
    if 主 != 'they' or w.群.get('they') or (not 五開('群組主詞')):
        return 主
    B = _帳(w)
    if ('they', 物) in B.帳:
        return 主
    有 = sorted({k[0] for k in B.帳 if k[0] != 'they' and (k[1] == 物 or _頭(k[1]) == _頭(物))})
    if len(有) == 1:
        w.寫(f'【推測】they ＝ 帳上唯一有 {物} 的 {有[0]}')
        return 有[0]
    return 主

def _事件(w, 主, 物, 動, 量, 類, 對方=None, 句=0, 去處=None):
    B = _帳(w)
    m時用 = re.fullmatch('(?P<u>hour|minute|day|week|month|year) (?P<g>[a-z]{3,}ing)', 物 or '')
    if m時用 and 開('二一時用途'):
        物 = m時用.group('u')
        w.寫(f"短句：（用途）{m時用.group('g')} 只是 {物} 的用途，物記成 {物}")
    主 = _群主(w, 主, 物)
    if 開('二六施事') and (not 去處):
        主, 類, 對方 = _二六施事(w, 主, 物, 類, 對方, 動=動)
    if 對方 and 開('二六動名受方') and re.fullmatch('[a-z]+ing', 對方) and (對方 not in getattr(w, '已見人', set())):
        w.寫(f'短句：（用途）to {對方} 是用途，不是受方')
        對方 = None
    B.事.append(dict(主=主, 物=物, 動=_lem(動.split()[0]), 量=量, 類=類, 對方=對方, 句=句))
    _物提(w, 物, 動)
    if getattr(w, '目的動', None):
        _物提(w, 物, w.目的動)
        w.目的動 = None

    def 動帳(p, sgn):
        k = _找帳(w, p, 物)
        if p == 主:
            B.事[-1]['帳物'] = k[1]
            B.事[-1]['前'] = B.帳[k]
        v = w.新('s')
        w.eqs.append(加(加(變(v), B.帳[k], -1), 量, -sgn))
        B.帳[k] = 變(v)
        return (k, v)
    if 類 in ('+', '到'):
        k, v = 動帳(主, 1)
        w.寫(f'短句：{主} {動} {_顯式(量, w)} {物}（得）：{v} = 前帳 + {_顯式(量, w)}')
    elif 類 in ('-', '離'):
        k, v = 動帳(主, -1)
        w.寫(f'短句：{主} {動} {_顯式(量, w)} {物}（失）：{v} = 前帳 − {_顯式(量, w)}')
        if 對方:
            k2, v2 = 動帳(對方, 1)
            w.寫(f'短句：{對方} 得 {_顯式(量, w)} {物}：{v2} = 前帳 + {_顯式(量, w)}')
    elif 類 == '取自':
        k, v = 動帳(主, 1)
        k2, v2 = 動帳(對方, -1)
        w.寫(f'短句：{主} 從 {對方} {動} {_顯式(量, w)} {物}：{v} = 前帳 + 量；{v2} = 前帳 − 量')
    else:
        B.毒.add((主, 物))
        w.寫(f'【缺常識】動詞 {動} 不在得／失詞表：{主} {動} {_顯式(量, w)} {物}（方向不明，只記動詞量）')
    B.末物, B.末主 = (物, 主)
_SUBJ = "(?P<s>(?!(?:Her|His|Their|My|Your|Our|The|An?|There|Each|Every|Some|If|How|Then|Now|When|After|Before|While|Once|Since|Until|Because)\\b)[A-Z][a-z]+(?:'s [a-z]+)?|[Hh]e|[Ss]he|[Tt]hey|I|[Yy]ou|[Ww]e|(?:[Tt]he|[Aa]n?|[Hh]er|[Hh]is|[Tt]heir|[Mm]y|[Yy]our|[Oo]ur) [a-z]+(?: [a-z]+)??)"
_V = '(?P<v>[a-z]+)(?: (?P<prt>up|away|out|back|down|home|hold of))?'
_比詞 = {'more': 1, 'fewer': -1, 'less': -1}
_倍詞 = {'twice': Fraction(2), 'double': Fraction(2), 'triple': Fraction(3), 'thrice': Fraction(3), 'half': Fraction(1, 2)}

def _比帳(w, 主, 物, 式右, 說):
    B = _帳(w)
    k = _找帳(w, 主, 物)
    w.eqs.append(加(B.帳[k], 式右, -1))
    w.寫(f'短句：{說}')
    B.末物, B.末主 = (物, 主)

def _讀比較(w, c):
    B = _帳(w)
    m = re.fullmatch(_SUBJ + ' (?:has|have|had|owns|is|are|was|were) (?P<rest>.+)', c)
    if not m:
        return False
    主 = _主(w, m.group('s'))
    rest = m.group('rest')
    段們 = re.split(',? and ', rest)
    讀 = []
    for 段 in 段們:
        mm = re.fullmatch('(?P<n>' + _NUM + ') (?P<d>more|fewer|less)(?: (?P<x>[a-z][a-z\\- ]*?))? than (?P<r>[A-Z][a-z]+|him|her)(?: (?:has|have|had|does|did))?', 段)
        if mm and 族開('比較'):
            讀.append(('比', mm))
            continue
        mm = re.fullmatch('(?P<k>' + _NUM + ' times|twice|half|three times|triple' + ('|thrice' if 開('二三thrice') else '') + ') as (?:many|much)(?: (?P<x>[a-z][a-z\\- ]*?))? as (?P<r>[A-Z][a-z]+|him|her)(?: (?:has|have|had|does|did))?', 段)
        if mm and 族開('倍數'):
            讀.append(('倍', mm))
            continue
        return False
    for 型, mm in 讀:
        R = _主(w, mm.group('r'), 排除=主)
        物 = _物(mm.group('x')) if mm.group('x') else B.末物
        if not 物:
            raise 拒('比較句沒說物、前文也沒有物')
        kR = _找帳(w, R, 物)
        if 型 == '比':
            sgn = _比詞[mm.group('d')]
            n = _字(w, mm.group('n'))
            _比帳(w, 主, 物, 加(B.帳[kR], n, sgn), f"{主} 的 {物} = 【{R}】 {('+' if sgn > 0 else '−')} {mm.group('n')}")
        else:
            k = mm.group('k').lower()
            if k in _倍詞:
                f = _倍詞[k]
                式 = 乘(B.帳[kR], f)
                _比帳(w, 主, 物, 式, f'{主} 的 {物} = {f} × 【{R}】（{k}）')
            else:
                n = _字(w, k.split()[0])
                p = w.新('p')
                w.eqs.append(加(變(p), B.帳[kR], -1))
                q = w.新('q')
                w.積 = getattr(w, '積', []) + [(q, list(n)[0], p)]
                _比帳(w, 主, 物, 變(q), f'{主} 的 {物} = {k.split()[0]} × 【{R}】')
    return True

def _動和(w, 主, L, x):
    B = _帳(w)
    篩 = [e for e in B.事 if e['主'] == 主 and (_同動(e['動'], L) or e['動'] == L) and (x is None or e['物'] == x or _頭(e['物']) == _頭(x) or (e.get('帳物', '') == x))]
    if x is not None and 六開('容器名對帳') and any((e['物'] == x for e in 篩)) and (len({e['物'] for e in 篩}) > 1):
        篩 = [e for e in 篩 if e['物'] == x]
    if not 篩:
        return None
    總 = {}
    for e in 篩:
        總 = 加(總, e['量'])
    return 總

def _A32群件數(w, k):
    if '--不要A1三十二群件數' in sys.argv:
        return None
    B = _帳(w)
    事們 = [e for e in B.事 if e['物'] == k[1] or _頭(e['物']) == _頭(k[1])]
    if len({e['主'] for e in 事們}) < 2 or k[0] not in {e['主'] for e in 事們}:
        return None
    總 = {}
    for e in 事們:
        總 = 加(總, e['量'])
    w.寫(f"短句：（{'＋'.join(dict.fromkeys((e['主'] for e in 事們)))}）的 {k[1]} 件數合計")
    return 總

def _讀比較五(w, c):
    if not 五開('群組比較'):
        return False
    B = _帳(w)
    m = re.fullmatch('(?:(?:In|At|On) (?:a|an|the|his|her|their) (?P<loc0>[a-z][a-z ]*?),? )?[Tt]here (?:are|were|is|was) (?P<n>' + _NUM + ') (?P<d>more|fewer|less) (?P<x>[a-z][a-z\\- ]*?) than (?:the )?(?P<y>[a-z][a-z\\- ]*?)(?: ' + _場 + ')?', c)
    if m:
        loc = m.group('loc0') or m.groupdict().get('loc')
        主 = '@' + _物(loc) if loc else B.末場 or '@場'
        B.末場 = 主
        x, y = (_物(m.group('x')), _物(m.group('y')))
        if len(y.split()) == 1 and len(x.split()) > 1 and (not _wn_n(y)):
            y = y + ' ' + x.split()[-1]
        ky = _找帳(w, 主, y)
        sgn = _比詞[m.group('d')]
        _比帳(w, 主, x, 加(B.帳[ky], _字(w, m.group('n')), sgn), f"{主} 的 {x} = {主} 的 {y} {('+' if sgn > 0 else '−')} {m.group('n')}")
        return True
    m = re.fullmatch(_SUBJ + ' ' + _V + ' (?P<segs>.+?) than (?P<r>[A-Z][a-z]+|[a-z]+|him|her)(?: (?:did|does|do|has|had|have))?(?: ' + _時名 + '| today| yesterday| in [a-z ]+)?', c)
    if not m or m.group('v') in ('is', 'are', 'was', 'were'):
        return False
    段們 = re.split(',? but |,? and |, ', m.group('segs'))
    讀 = []
    for 段 in 段們:
        mm = re.fullmatch('(?P<n>' + _NUM + ') (?P<d>more|fewer|less)(?: (?P<x>[a-z][a-z\\- ]*?))?', 段) or re.fullmatch('(?P<n>' + _NUM + ') (?P<x>[a-z][a-z\\- ]*?) (?P<d>more|fewer|less)', 段)
        if not mm:
            return False
        讀.append(mm)
    主 = _主(w, m.group('s'))
    R = _主(w, m.group('r'), 排除=主)
    if R not in w.已見人 and (not any((k[0] == R for k in B.帳))):
        return False
    v = m.group('v')
    擁有 = v in ('has', 'have', 'had', 'owns', 'own')
    for mm in 讀:
        物 = _物(mm.group('x')) if mm.group('x') else B.末物
        if not 物:
            return False
        n = _字(w, mm.group('n'))
        sgn = _比詞[mm.group('d')]
        if 擁有:
            kR = _找帳(w, R, 物)
            _比帳(w, 主, 物, 加(B.帳[kR], n, sgn), f"{主} 的 {物} = 【{R}】 {('+' if sgn > 0 else '−')} {mm.group('n')}")
            continue
        R量 = _動和(w, R, _lem(v), 物)
        if R量 is None or _動和(w, 主, _lem(v), 物) is not None:
            return False
        w.寫(f"短句：{主} {v} 的 {物} = 【{R} {v} 的 {物}】 {('+' if sgn > 0 else '−')} {mm.group('n')}")
        類 = _動類(v)
        if 類:
            _事件(w, 主, 物, v, 加(R量, n, sgn), 類)
        else:
            B.事.append(dict(主=主, 物=物, 動=_lem(v), 量=加(R量, n, sgn), 類=None, 對方=None, 句=0))
            B.末物, B.末主 = (物, 主)
    w.已見人.add(主)
    return True

def 問差(w, t):
    if not 五開('群組比較') or not hasattr(w, '帳'):
        return None
    B = w.帳
    tl = t.strip().rstrip('?').strip()
    tl = tl[0].lower() + tl[1:]
    tl = _轉美元符號(tl)
    S = _SUBJ[:-1] + '|[a-z]+)'
    少 = bool(開('三十少向') and re.match('how (?:many|much) (?:fewer|less)\\b', tl))

    def 差(a, b):
        return 加(b, a, -1) if 少 else 加(a, b, -1)
    m = re.fullmatch('how (?:many|much) (?:more|fewer|less) (?P<x>[a-z][a-z\\- ]*?) (?:did|does|do|will) ' + S + ' ' + _V + ' (?:than|over) (?:(?:the |those )?(?P<y>[a-z][a-z\\- ]*?)|(?P<r>[A-Z][a-z]+)(?: did| does)?)(?: in all| altogether| in total)?', tl) or re.fullmatch('how (?:many|much) (?:more|fewer|less) (?P<x>[a-z][a-z\\- ]*?) (?:than|over) (?:the )?(?P<y>[a-z][a-z\\- ]*?) (?:did|does|do|will) ' + S + ' ' + _V + '(?: in all| altogether| in total)?', tl)
    if m:
        主 = _主(w, m.group('s'))
        v = m.group('v')
        x = _物(m.group('x'))
        if v in ('have', 'has'):
            if m.groupdict().get('y'):
                y = _物(m.group('y'))
                return 差(_取帳(w, 主, x), _取帳(w, 主, y))
            return None
        L = _lem(v)
        if m.groupdict().get('r'):
            R = _主(w, m.group('r'), 排除=主)
            a, b = (_動和(w, 主, L, x), _動和(w, R, L, x))
            說 = f'{R} {v} 的 {x}'
        else:
            y2 = _物(m.group('y'))
            if len(y2.split()) == 1 and len(x.split()) > 1 and (not _wn_n(y2)):
                y2 = y2 + ' ' + x.split()[-1]
            a, b = (_動和(w, 主, L, x), _動和(w, 主, L, y2))
            說 = f'{主} {v} 的 {y2}'
            if 六開('換算連結'):
                a = a if a is not None else _換率量(w, 主, L, x)
                b = b if b is not None else _換率量(w, 主, L, y2)
            if 六開('換算連結') and b is None and (len(y2.split()) == 1) and (len(x.split()) > 1):
                y3 = x.rsplit(' ', 1)[0] + ' ' + y2 if ' of ' in x else None
                b = _動和(w, 主, L, y3) if y3 else None
        if a is None or b is None:
            return None
        if _三三開('三三兩物同式') and isinstance(a, dict) and isinstance(b, dict) and (set(a) | set(b)) - {1} and (a == b):
            return None
        w.寫(f'所求：{說} − {主} {v} 的 {x}' if 少 else f'所求：{主} {v} 的 {x} − {說}')
        return 差(a, b)
    m = re.fullmatch('how (?:many|much) (?:more|fewer|less) (?P<x>[a-z][a-z\\- ]*?) than (?P<y>[a-z][a-z\\- ]*?) (?:are|were|is|was)(?: there)?(?: ' + _場 + ')?', tl)
    if m:
        x, y = (_物(m.group('x')), _物(m.group('y')))
        loc = m.groupdict().get('loc')
        場 = '@' + _物(loc) if loc else None
        return 差(_取場(w, 場, x), _取場(w, 場, y))
    m = re.fullmatch("by how (?:many|much)(?: (?P<x>[a-z][a-z\\- ]*?))? (?:does|did|do) (?P<a>[A-Z][a-z]+)(?:'s (?:collection|total|number|amount|savings|count|pile))? (?:exceed|outnumber) (?P<b>[A-Z][a-z]+)(?:'s(?: (?:collection|total|number|amount|savings|count|pile))?)?", tl)
    if m and 開('二四超過差'):
        A, Bp = (_主(w, m.group('a')), _主(w, m.group('b')))
        x = _物(m.group('x')) if m.group('x') else None
        if x is None:
            共 = sorted({k[1] for k in B.帳 if k[0] == A} & {k[1] for k in B.帳 if k[0] == Bp})
            x = 共[0] if len(共) == 1 else None
        if x and A != Bp:
            w.寫(f'所求：（exceed）{A} 的 {x} − {Bp} 的 {x}')
            return 加(_取帳(w, A, x), _取帳(w, Bp, x), -1)
    m = re.fullmatch('how much (?P<c>heavier|lighter|taller|shorter|older|younger) (?:is|was|are|were) (?P<a>[A-Za-z]+) than (?P<b>[A-Za-z]+)', tl)
    if m and 開('二四屬性差'):
        單位 = {'heavier': '重', 'lighter': '重', 'taller': '長', 'shorter': '長', 'older': '齡', 'younger': '齡'}[m.group('c')]
        集 = {'重': {'pound', 'kilogram', 'ounce', 'gram', 'ton', 'kg', 'lb'}, '長': {'inch', 'foot', 'feet', 'meter', 'centimeter', 'cm', 'yard'}, '齡': {'year'}}[單位]
        A, Bp = (_主(w, m.group('a')), _主(w, m.group('b'), 排除=_主(w, m.group('a'))))
        ka = [k for k in B.帳 if k[0] == A and k[1] in 集]
        kb = [k for k in B.帳 if k[0] == Bp and k[1] in 集]
        if len(ka) == 1 and len(kb) == 1 and (ka[0][1] == kb[0][1]) and (ka[0] not in B.毒) and (kb[0] not in B.毒):
            sgn = 1 if m.group('c') in ('heavier', 'taller', 'older') else -1
            w.寫(f"所求：（{m.group('c')}）{A} 的 {ka[0][1]} − {Bp} 的 {kb[0][1]}" + ('' if sgn > 0 else '（反向：被比的減問的）'))
            return 加(B.帳[ka[0]], B.帳[kb[0]], -1) if sgn > 0 else 加(B.帳[kb[0]], B.帳[ka[0]], -1)
    return None

def _詞性動(x):
    try:
        _lem('x')
        return bool(_wn.synsets(x, 'v'))
    except Exception:
        return False

def _wn_n(x):
    try:
        _lem('x')
        return bool(_wn.synsets(x, 'n')) and (not _wn.synsets(x, 'a')) and (not _wn.synsets(x, 's'))
    except Exception:
        return False

def _物小寫(t):
    t = re.sub('(\\b(?:some|many|much|more|\\d+(?:\\.\\d+)?) )([A-Z][a-z]+)\\b', lambda m: m.group(1) + m.group(2).lower(), t)
    if 五開('列事件'):
        t = re.sub('(\\b\\d+(?:\\.\\d+)? )([A-Z]{2,4})(?= [a-z])', lambda m: m.group(1) + m.group(2).lower(), t)
    return t

def _場事件(w, c):
    B = _帳(w)
    m = re.fullmatch('(?:(?P<n>' + _NUM + ') (?:of (?:the |them|those |these |his |her )?(?P<x>[a-z][a-z\\- ]*?)?|more (?P<x2>[a-z][a-z\\- ]*?))|(?P<some>[Ss]ome more)(?: (?P<x3>[a-z][a-z\\- ]*?))??) (?P<被>(?:are|is|were|was|get|gets|got) (?=[a-z]+ed\\b))?(?P<v>[a-z]+)(?: (?P<prt>up|away|out|off|down|home))?(?P<tail>(?: (?:to|in|on|into|onto|at|from) (?:the |a )?[a-z ]+?)?(?: to [a-z]+)?)', c)
    if not m:
        return False
    x = m.group('x') or m.group('x2') or m.group('x3')
    類 = _動類(m.group('v'), m.group('prt') or '')
    if m.group('被') and (類 is not None or not m.group('x2')):
        return False
    if 類 is None and (m.group('x2') or m.group('some')) and (not m.group('prt')):
        類 = '到'
    if 類 not in ('+', '-', '到', '離'):
        return False
    物 = _物(x) if x else B.末物
    if not 物 or re.search('\\b(?:than|that|which|who|twice|times|as|each|per|every|number|amount|half)\\b', 物):
        return False
    主們 = sorted({k[0] for k in B.帳 if k[1] == 物 or _頭(k[1]) == _頭(物)})
    if len(主們) != 1:
        raise 拒(f'{物} 的帳主不唯一（{len(主們)}）')
    量 = 變(w.新('a')) if m.group('some') else _字(w, m.group('n'))
    _事件(w, 主們[0], 物, m.group('v') + (' ' + m.group('prt') if m.group('prt') else ''), 量, 類)
    return True

def _二四帳表(序, s):
    快 = _二四帳表.__dict__.setdefault('快', {})
    if 序 not in 快:
        快[序] = [r['re'] for r in _說表全() if r['類'] == '讀' and r.get('序') == 序]
    for p in 快[序]:
        m = p.fullmatch(s)
        if m:
            return m
    return None

def _二五帳樣(序):
    快 = _二五帳樣.__dict__.setdefault('快', {})
    if 序 not in 快:
        ps = [r['re'] for r in _說表全() if r['類'] == '讀' and r.get('序') == 序]
        if len(ps) != 1:
            raise RuntimeError(f'說法表 序＝{序} 要剛好一行（現有 {len(ps)}）')
        快[序] = ps[0]
    return 快[序]

def 讀帳本(w, t):
    if not 開('帳本'):
        return False
    B = _帳(w)
    w.現旗 = bool(_二五帳樣('帳本現旗').match(t))
    t = _二五帳樣('帳本句首連詞').sub(lambda m: 'Now ' if m.group(0).lower().startswith('now') else '', t)
    t = _轉美元符號(t)
    t = _物小寫(t)
    打 = _換算值('dozen')
    if 五開('列事件') and 打 and _二五帳樣('帳本打判').search(t):
        t0 = t
        t = _二五帳樣('帳本打').sub(lambda m: str(Fraction(m.group(1)) * 打[0]) + ' ', t)
        w.寫(f'【常識】1 dozen＝{打[0]}（知識庫\\換算.json：{打[2]}）：{t0} → {t}')
    if 五開('列事件'):
        t = _二五帳樣('帳本列事件時首').sub('', t)
    if 五開('群組比較'):
        t = t[:1].upper() + t[1:]
    子們 = _拆子句(t)
    if not 子們:
        return False
    快照 = (list(w.eqs), dict(B.帳), dict(B.初), set(B.毒), list(B.事), dict(w.字), w.n變, list(w.過程), B.末物, B.末主)
    for c, 補主 in 子們:
        if not _帳子句(w, c, 補主):
            if len(子們) > 1 and 開('二六子句再讀') and _二六子句主(c[:1].lower() + c[1:]) and _試讀(w, c[:1].upper() + c[1:]):
                continue
            w.eqs, B.帳, B.初, B.毒, B.事, w.字, w.n變, w.過程, B.末物, B.末主 = 快照
            return False
    return True

def _拆子句(t):
    t = t.strip().rstrip('.')
    out = []
    前主 = None
    parts = _二五帳樣('帳本拆子句').split(t)
    if len(parts) == 1:
        return [(t, None)]
    cur = parts[0]
    m0 = re.match(_SUBJ + ' ', cur)
    前主 = m0.group('s') if m0 else None
    for p in parts[1:]:
        w0 = p.split()[0] if p.split() else ''
        if 五開('群組主詞') and _二五帳樣('帳本所有格子句').match(p):
            out.append((cur, None))
            cur = p[0].upper() + p[1:]
            continue
        if _二五帳樣('帳本子句主動判').match(p) and (not re.match('\\d', p)) and (w0.lower() in ('he', 'she', 'they', 'i', 'you', 'we') or _動類(p.split()[1]) or p.split()[1] in ('has', 'have', 'had')):
            out.append((cur, None))
            cur = p
        elif _動類(w0) or w0 in ('has', 'had', 'have', 'now'):
            out.append((cur, None))
            cur = '__主__ ' + p if 前主 else p
        elif 開('二六冠詞子句') and (np26 := _二六子句主(p)):
            out.append((cur, None))
            cur = np26[0].upper() + np26[1:]
        else:
            cur = cur + ' and ' + p
    out.append((cur, None))
    res = []
    for c, _ in out:
        if c.startswith('__主__ '):
            res.append((c.replace('__主__', 前主, 1), None))
        else:
            res.append((c, None))
    return res

def _二六子句主(p):
    q = _二五帳樣('帳本子句時首').sub('', p)
    ws = q.split()
    表 = _二六角色表()
    角詞 = {x for k in ('代理', '買方', '供應', '外力') for x in 表.get(k, ())}
    for 冠 in (1, 0):
        if 冠 and (not ws or ws[0] not in ('the', 'a', 'an')):
            continue
        for n in (1, 2):
            i = 冠 + n
            if len(ws) < i + 2:
                continue
            名 = ws[冠:i]
            if not 冠 and (n != 1 or _單(名[0]) not in 角詞 or (not 名[0].endswith('s'))):
                continue
            v = ws[i]
            if v in ('has', 'have', 'had', 'and') or not _動類(v) or any((_動類(x) for x in 名)):
                continue
            if not re.match('(?:\\d|[a-z])', ws[i + 1]):
                continue
            return ' '.join(ws)
    return None

def _帳子句(w, c, 補主=None):
    B = _帳(w)
    c = c.strip().rstrip('.')
    if ',' in c and os.environ.get('帳本總量分述', '1') != '0':
        每 = __import__('規則語言').編譯('運算·每')
        總詞 = EJ.詞('總共')
        m = 每 and 總詞 and re.fullmatch(f'(?P<本>[a-z]+ [a-z]+ (?P<總>{_NUM}) (?P<物>[a-z-]+)) (?:{總詞}),\\s*(?P<份>{_NUM})(?: (?P=物))? to (?:{每}) of (?P<人>{_NUM}) [a-z-]+', c, re.I)
        if m:
            總, 份, 人 = (_n(m[k].lower()) for k in ('總', '份', '人'))
            if 人 > 0 and 人.denominator == 1 and (份 > 0) and (份 * 人 == 總):
                if not _帳子句(w, m['本'], 補主):
                    return False
                w.寫(f'分配說明：每份 {份} × {人} 份＝已記總量 {總}，不再增減')
                return True
    if 開('二一時尾'):
        c = _二五帳樣('帳本時尾').sub('', c)
    c = _二五帳樣('帳本時尾二').sub('', c)
    現尾 = os.environ.get('讀英文二十五現在詞') != '0' and bool(re.search(f"\\s(?:{__import__('規則語言').編譯('時點·現在')})$", c))
    c = _二五帳樣('帳本時尾三').sub('', c)
    if 開('二六冠詞子句') and (m26 := _二五帳樣('帳本冠詞子句首').match(c)) and _二六子句主(m26.group('r')):
        r26 = _二六子句主(m26.group('r'))
        c = r26[0].upper() + r26[1:]
    c = _二五帳樣('帳本大寫前綴').sub('', c) if _二五帳樣('帳本大寫前綴判').match(c) else c
    現 = 現尾
    if _二五帳樣('帳本Now首').match(c):
        c = _二五帳樣('帳本Now首').sub('', c)
        現 = True
    if 族開('擁有'):
        m = re.fullmatch(_SUBJ + ' (?P<adv>still |now |only |now only )?(?P<hv>has|have|had|owns|owned) (?P<np>.+?)(?P<left> left)?(?: ' + _場 + ')?', c)
        現 = bool(getattr(w, '現旗', False) or 現 or (m and (m.group('adv') or m.group('left') or m.group('hv') in ('has', 'have', 'owns'))))
        if m and (not _二五帳樣('帳本擁有量詞擋').search(m.group('np'))):
            L = _NP列(m.group('np'))
            ms = _二四帳表('帳本some', m.group('np'))
            場主 = m.group('loc') and os.environ.get('讀英文二十五現在詞') != '0' and re.match('(?:The|A|An) [a-z]+$', m.group('s') or '') and (f" the {m.group('loc')}" in c) and '@' + _物(m.group('loc'))
            if ms and (not m.group('left')):
                主 = 場主 or _主(w, m.group('s'))
                w.已見人.add(主)
                a = w.新('a')
                _狀(w, 主, _物(ms.group('x')), 變(a), 0)
                w.寫(f"短句：{主} 的 {_物(ms.group('x'))} 起點未知：set {a}")
                return True
            if L:
                主 = 場主 or _主(w, m.group('s'))
                w.已見人.add(主)
                for n, x in L:
                    _狀(w, 主, x, _字(w, n), 0, 現=現)
                return True
            if 五開('列事件') and re.fullmatch(_NUM, m.group('np')) and 現 and B.帳:
                主 = _主(w, m.group('s'))
                主 = _群主(w, 主, B.末物) if B.末物 else 主
                己 = sorted({k[1] for k in B.帳 if k[0] == 主})
                物 = 己[0] if len(己) == 1 else B.末物
                if 物:
                    w.寫(f'短句：（物沒說，指回 {物}）')
                    _狀(w, 主, 物, _字(w, m.group('np')), 0, 現=True)
                    return True
        m = re.fullmatch('There (?:are|were|is|was) (?:now )?(?P<np>.+?)(?: ' + _場 + ')?(?: now)?', c) or re.fullmatch('(?P<np>\\d.+?) (?:are|were|is|was) (?:(?:' + _場.replace('(?P<loc>', '(?P<loc>') + ')|(?P<ving>[a-z]+ing)(?: [a-z ]+)?)', c)
        if m:
            L = _NP列(m.group('np'))
            if L:
                loc = m.groupdict().get('loc')
                主 = '@' + _物(loc) if loc else B.末場 or '@場'
                B.末場 = 主
                現2 = bool(getattr(w, '現旗', False) or 現 or re.search('\\b(?:now|are|is|left)\\b', c))
                for n, x in L:
                    _狀(w, 主, x, _字(w, n), 0, 現=現2)
                return True
            ml = _二四帳表('帳本剩', m.group('np'))
            if ml and 五開('列事件') and B.帳:
                物 = _物(ml.group('x')) if ml.group('x') else B.末物
                有 = sorted({k[0] for k in B.帳 if 物 and (k[1] == 物 or _頭(k[1]) == _頭(物))})
                if 物 and len(有) == 1:
                    w.寫(f'短句：（there … left 指 {有[0]} 的 {物}）')
                    _狀(w, 有[0], 物, _字(w, ml.group('n')), 0, 現=True)
                    return True
    if 族開('比較') or 族開('倍數'):
        if _讀比較(w, c):
            return True
    if _讀比較五(w, c):
        return True
    if 族開('增減'):
        if _場事件(w, c):
            return True
        r = _讀事件(w, c, 現)
        if r:
            return True
    return False
_時名 = '(?:week|day|morning|afternoon|evening|night|weekend|month|year|summer|winter|spring|fall|autumn|holiday|vacation|break|birthday|christmas|halloween|easter|thanksgiving|monday|tuesday|wednesday|thursday|friday|saturday|sunday|trip|game|half|set|round|level|hour|minute)'
_時尾 = ',? (?:during|on|in|over|throughout|for|at|by) (?:the |this |that |a |his |her |their |its )?(?:(?:first|second|third|fourth|last|next|same|whole|entire|following|previous|other|hard|final) )?' + _時名 + 's?(?: of the (?:week|month|year))?$|,? (?:this|that|last|next|every|each) ' + _時名 + '$'

def _列(rest):
    parts = [p for p in re.split(',\\s*and\\s+|,\\s*|\\s+and\\s+', rest.strip()) if p]
    if len(parts) < 2:
        return None
    out = []
    for p in parts:
        m = re.fullmatch('(?P<n>' + _NUM + ")(?: (?P<x>(?:[a-z\\-']+ ){0,3}?[a-z\\-']+?))?(?: (?P<adj>(?:on|at|in|to|for|from|into|by|with|during) .+))?", p.strip())
        if not m:
            return None
        adj = m.group('adj') or ''
        if re.search('\\b(?:him|her|them)\\b', adj) or (re.search('\\b[A-Z][a-z]+', adj) and (not re.fullmatch('(?:on|at|in|during) (?:the |his |her )?' + _時名 + 's?', adj, re.I))):
            return None
        x = m.group('x')
        if x and (any((t in _STOP and t != 'of' for t in x.split())) or x.split()[-1] == 'of'):
            return None
        out.append((m.group('n'), _物(x) if x else None))
    return out
_欠 = '(?:owes|owed|owe|is owing|was owing)'
_約 = '(?:promised|promises|promise|plans|planned|plan|intends|intended|intend|is going|was going|are going|will|agreed|agrees|pledged|pledges)(?: to)?'
_給動 = '(?:give|pay|lend|send|return|hand|donate|repay|pay back|give back)'

def _讀承諾(w, c):
    B = _帳(w)
    m = re.fullmatch(_SUBJ + ' (?P<k>' + _欠 + '|' + _約 + ' ' + _給動 + ') (?:(?P<r>him|her|them|[A-Z][a-z]+) (?P<q>.+)|(?P<q2>.+?) to (?P<r2>him|her|them|[A-Z][a-z]+))(?: back)?', c)
    if not m:
        return False
    q = m.group('q') or m.group('q2')
    q = re.sub(' back$', '', q)
    L = _NP列(q)
    if not L or len(L) != 1:
        return False
    種 = '欠' if re.match(_欠, m.group('k')) else '約好'
    主 = _主(w, m.group('s'))
    w.已見人.add(主)
    R = _主(w, m.group('r') or m.group('r2'), 排除=主)
    n, x = L[0]
    量 = _字(w, n)
    w.承諾字 = getattr(w, '承諾字', set()) | set(量)
    B.承諾 = getattr(B, '承諾', []) + [dict(主=主, 對方=R, 物=x, 量=量, 種=種)]
    if 種 == '欠':
        w.寫(f'短句：{主} 欠 {R} {n} {x} ＝「給」事件（{主}→{R}），時間點未到（未完成）；隱含之前有一筆交易事件 E0（借／買了沒付）造成欠；現在不進帳本')
    else:
        w.寫(f'短句：{主} 約好給 {R} {n} {x} ＝「給」事件（{主}→{R}），時間點在未來；不隱含之前的交易；現在不進帳本')
    return True
_履行 = '(?:after|once|when|if) (?:(?:he|she|they|[A-Z][a-z]+) (?:pays?|paid|gives?|gave|returns?|returned|repays?|repaid|keeps?|kept|sends?|sent|lends?|lent)\\b.*|(?:paying|giving|returning|repaying|keeping)\\b.*)'

def _履行承諾(w, 問):
    B = getattr(w, '帳', None)
    諾 = getattr(B, '承諾', None) if B else None
    if 諾 and 開('三十承諾型'):
        諾 = [d for d in 諾 if isinstance(d, dict)]
    if not 諾 or not 五開('承諾組合'):
        return 問
    m = re.search(',? (?:' + _履行 + ')(?=\\?$)', 問) or re.match('^(?:If|After|Once|When) [^,]+?(?:pays?|paid|gives?|gave|returns?|repays?|repaid|keeps?|kept)\\b[^,]*, ', 問)
    if not m:
        return 問
    for d in 諾:
        w.寫(f"短句：時間點到了（{m.group(0).strip(' ,?')}）→ 執行「給」事件：{d['主']} 給 {d['對方']} {_顯式(d['量'], w)} {d['物']}")
        _事件(w, d['主'], d['物'], 'give', d['量'], '-', d['對方'])
    w.承諾字 = set()
    新 = 問[:m.start()] + ('?' if m.end() >= len(問) - 1 else '') if m.start() > 0 else 問[m.end():]
    新 = 新.strip()
    if 新 and (not 新.endswith('?')):
        新 += '?'
    return 新[:1].upper() + 新[1:]

def _讀事件(w, c, 現=False):
    B = _帳(w)
    if _去處開():
        c = re.sub('^((?:[Tt]he|[Aa]n?|[Hh]er|[Hh]is|[Tt]heir|[Mm]y|[Oo]ur) [a-z]+) (?:later|then|also|soon|finally|afterwards?|carefully|quickly) (?=[a-z]+ )', '\\1 ', c)
    m = re.fullmatch(_SUBJ + ' ' + _V + ' (?P<rest>.+)', c)
    if not m:
        return False
    s, v, prt, rest = (m.group('s'), m.group('v'), m.group('prt') or '', m.group('rest'))
    if 開('二八比較非事件') and re.search('(?<![\\w.])' + _NUM + ' (?:more|fewer|less)\\b.*\\bthan\\b', rest):
        return False
    if 開('二六冠詞子句') and (not prt) and (_動類(v) is None) and re.fullmatch('(?:[Tt]he|[Aa]n?) [a-z]+', s):
        m26 = re.fullmatch(_V + ' (?P<rest>.+)', rest)
        角詞 = {x for k in ('代理', '買方', '供應', '外力') for x in _二六角色表().get(k, ())}
        已立 = os.environ.get('讀英文二十二名詞主詞') != '0' and any((k[0] == (s.split(' ', 1)[1] + ' ' + v).lower() for k in B.帳))
        if m26 and _動類(m26.group('v'), m26.group('prt') or '') and (m26.group('v') not in ('has', 'have', 'had')) and (_單(v) in 角詞 or 已立):
            s, v, prt, rest = (s + ' ' + v, m26.group('v'), m26.group('prt') or '', m26.group('rest'))
    if 開('二二裡面指場') and re.search('\\d+(?: more)? [a-z]+ inside$', c):
        場們 = sorted({k[0] for k in B.帳 if k[0].startswith('@') and k[0] != '@場'})
        if len(場們) == 1 and _動類(v, prt) == '+':
            return _試讀(w, c[:-len('inside')] + 'in the ' + 場們[0][1:], f'短句：（inside ＝ 帳上唯一的場所 {場們[0][1:]}）')
    w.目的動 = None
    if 開('未完成移轉') and re.search('(?<![\\w-])(?:' + EJ.詞('未完成移轉') + ')(?![\\w-])', c, re.I):
        if 開('二二將有') and (not getattr(w, '_二二將有', False)):
            mw = re.fullmatch(_SUBJ + ' will have (?P<n>\\d+(?:\\.\\d+)?) (?P<x>[a-z][a-z\\- ]*?)(?: (?:for|to) [a-z][a-z ]*)?', c)
            if mw and len(re.findall('\\d+(?:\\.\\d+)?', c)) == 1:
                w._二二將有 = True
                try:
                    if _試讀(w, f"{mw.group('s')} has {mw.group('n')} {mw.group('x')}", f"短句：（預期事件視為達成）{c} → {mw.group('s')} has {mw.group('n')} {mw.group('x')}"):
                        return True
                finally:
                    w._二二將有 = False
        if 五開('承諾組合') and _讀承諾(w, c):
            return True
        mb = re.fullmatch('(?P<a>.+?),? but (?P<b>(?:he|she|they|[A-Z][a-z]+) .+)', c)
        if mb and os.environ.get('讀英文二十承諾但', '1') != '0' and (not re.search('(?<![\\w-])(?:' + EJ.詞('未完成移轉') + ')(?![\\w-])', mb.group('b'), re.I)):
            後 = re.sub('^(\\S+) (?:only|actually|just|instead|finally) ', '\\1 ', mb.group('b'))
            mr = re.search('\\b(?:give|pay|send|lend|hand) ((?:his|her|their) [a-z]+|[A-Z][a-z]+) \\d|\\bto ((?:his|her|their) [a-z]+|[A-Z][a-z]+)\\b', mb.group('a'))
            if mr:
                後 = re.sub('^(\\S+ [a-z]+) (?:her|him|them) (?=\\d)', lambda m: f'{m.group(1)} {mr.group(1) or mr.group(2)} ', 後)
            if _試讀(w, 後[:1].upper() + 後[1:]):
                c = mb.group('a')
        B.承諾 = getattr(B, '承諾', []) + [c]
        for n in re.findall('(?<![\\w.])' + _NUM + '(?![\\w])', c):
            _字(w, n)
        w.寫(f'短句：承諾（未完成移轉，不進帳本）：{c}')
        return True
    if v in ('has', 'have', 'had', 'is', 'are', 'was', 'were', 'wants', 'needs', 'want', 'need'):
        return False
    類 = _動類(v, prt)
    主 = _主(w, s)
    w.已見人.add(主)
    if _去處開() and (not prt) and (_lem(v) in _去處觀察動):
        q觀, 去 = _去處解析(w, rest, 主)
        L觀 = _NP列(q觀) if 去 else None
        if 去 and L觀 and (len(L觀) == 1) and L觀[0][1]:
            帳主 = 去[1]
            if 去[0] == '處':
                B.末場 = 帳主
                if 去[2]:
                    B.內含 = {**getattr(B, '內含', {}), 帳主: 去[2]}
            _狀(w, 帳主, L觀[0][1], _字(w, L觀[0][0]), 0, 現=False)
            w.寫(f'短句：（觀察句，去處）{主} {v} → {帳主} 有 {L觀[0][1]}')
            B.末物, B.末主 = (L觀[0][1], 帳主)
            return True
    if B.末主 == 主 and re.fullmatch('(?:' + _NUM + ') of them', rest) and _自持不移(v, prt):
        _字(w, re.match(_NUM, rest).group(0))
        w.寫(f'短句：（觀察／拿起自己的）{c} → 帳不變')
        return True
    對方 = None
    生字P = None
    m2 = _二五帳樣('帳本事件雙賓受方').fullmatch(rest)
    m2p = re.fullmatch('(?P<r>(?:his|her|their) [a-z]+) (?P<q>(?:' + _NUM + '|some)\\b.*)', rest)
    if m2p and 類 == '-' and (_lem(v) in ('give', 'lend', 'send', 'mail', 'pay', 'hand')) and 開('二三所有格受方'):
        對方 = _主(w, m2p.group('r'), 排除=主)
        rest = m2p.group('q')
        m2 = None
    if m2 and 類 == '-' and (_lem(v) in ('give', 'lend', 'send', 'mail', 'pay', 'hand')):
        對方 = _主(w, m2.group('r'), 排除=主)
        rest = m2.group('q')
    elif m2 and 類 is None and 五開('生字推測') and re.fullmatch('(?:' + _NUM + '|some)(?: more)?(?: [a-z][a-z\\- ]*)?', m2.group('q')) and (m2.group('r').lower() in ('him', 'her', 'them') or m2.group('r').lower() in w.已見人):
        生字P = _主(w, m2.group('r'), 排除=主)
        rest = m2.group('q').replace(' more', '', 1)
    elif m2 and 類 is None and re.fullmatch('(?:' + _NUM + '|some) more(?: [a-z][a-z\\- ]*)?', m2.group('q')):
        類 = '-'
        w.寫(f'【推測】動詞 {v} 不在詞表，雙賓＋more 猜成「給」')
        對方 = _主(w, m2.group('r'), 排除=主)
        rest = m2.group('q').replace(' more', '', 1)
    m3 = _二五帳樣('帳本移轉介詞受方').fullmatch(rest)
    if m3 and (not re.search('\\d', m3.group('r'))):
        rr = m3.group('r')
        if m3.group('dir') == 'to' and 類 == '-':
            if os.environ.get('帳本逐份受領守門', '1') != '0' and 逐份受領尾('to ' + rr):
                問 = getattr(w, '問文', '').strip().rstrip('?')
                每份問 = re.search('(?i)\\b(?:did|does|do)\\s+.+?\\s+' + re.escape(_lem(v)) + '\\s+to\\s+' + re.escape(rr) + '$', 問)
                if not 每份問:
                    raise 拒('逐份移轉缺受領人數，不能把每份量記成合計')
            對方 = _主(w, rr, 排除=主)
            rest = m3.group('q')
        elif m3.group('dir') == 'from' and 類 in ('+',) and (re.match('[A-Z]', rr) or rr in ('him', 'her')):
            對方 = _主(w, rr, 排除=主)
            類 = '取自'
            rest = m3.group('q')
        elif m3.group('dir') == 'from' and 類 == '+' and 七開('起始量補述') and re.fullmatch('(?:his|her|their) [a-z]+', rr):
            對方 = _物(rr)
            類 = '取自'
            rest = m3.group('q')
        elif m3.group('dir') == 'from' and 類 == '+' and re.fullmatch('the [a-z]+', rr) and (os.environ.get('讀英文二十三取自場所', '1') not in ('0', 'false', 'False')) and re.search('\\b(?:on|in|at|from) the ' + re.escape(rr[4:]) + '\\b', getattr(w, '問文', '') or ''):
            對方 = '@' + _物(rr[4:])
            類 = '取自'
            rest = m3.group('q')
        elif m3.group('dir') == 'from':
            rest = m3.group('q')
        elif m3.group('dir') == 'to' and re.match('[a-z]+ ', rr) is None and (not re.match('[A-Z]', rr)):
            rest = m3.group('q')
    if 五開('列事件'):
        rest = re.sub(_時尾, '', rest, flags=re.I)
    場主 = None
    放去 = None
    if _去處開() and (not 對方) and (類 in ('+', None)) and (_lem(v) in _去處放置動):
        rest2, 放去 = _去處解析(w, rest, 主)
        if 放去:
            rest = rest2
    m4 = None if 放去 else re.fullmatch('(?P<q>.+?) ' + _場, rest)
    if m4:
        loc = '@' + _物(m4.group('loc'))
        if loc in {k[0] for k in B.帳}:
            場主 = loc
        rest = m4.group('q')
    rest = _二五帳樣('帳本固定目的尾').sub('', rest)
    if 開('二一為誰尾') and re.match('(?:' + _NUM + ')(?: more)? [a-z]', rest) and (not re.match('(?:' + _NUM + ')(?: more)? (?:hours?|minutes?|seconds?|days?|weeks?|months?|years?)\\b', rest)):
        rest = _二五帳樣('帳本受益者尾').sub('', rest)
    if 五開('列事件'):
        mp = _二五帳樣('帳本列事件目的子句').search(rest)
        if mp and re.search('\\d|some', rest[:mp.start()]) and (_lem(mp.group('v')) == mp.group('v')) and _詞性動(mp.group('v')):
            w.目的動 = mp.group('v')
            rest = rest[:mp.start()]
    rest = re.sub('^(?:up|away) ', '', rest)
    物 = None
    m5 = re.fullmatch('(?P<n>' + _NUM + ') more(?: (?P<x>[a-z][a-z\\- ]*))?', rest)
    if m5 and m5.group('x') and _三四開('三四more介詞尾') and re.match('(?:near|along|on|at|in|by|under|behind|beside|around|inside|outside|across|over|during|from|off|among) ', m5.group('x')):
        w.寫(f"短句：（{m5.group('n')} more 後面省略了物，「{m5.group('x')}」只是地點）")
        m5 = re.fullmatch('(?P<n>' + _NUM + ') more', rest[:rest.index(' more') + 5])
    if m5:
        量 = _字(w, m5.group('n'))
        物 = _物(m5.group('x')) if m5.groupdict().get('x') else None
        if 類 is None:
            類 = '+'
    else:
        m5 = re.fullmatch('(?P<n>' + _NUM + ') of (?:them|it|those|these|(?:the|his|her|their|its) (?P<x>[a-z][a-z\\- ]*))', rest)
        if m5:
            量 = _字(w, m5.group('n'))
            物 = _物(m5.group('x')) if m5.group('x') else None
        else:
            m5 = re.fullmatch('some(?: more)?(?: of (?:his|her|their|the) )?(?: ?(?P<x>[a-z][a-z\\- ]*))?', rest)
            if m5:
                a = w.新('a')
                量 = 變(a)
                物 = _物(m5.group('x')) if m5.group('x') else None
                w.寫(f'短句：未知量 set {a}')
            else:
                L = _NP列(rest)
                if 五開('列事件') and (not L or len(L) > 1) and (not (對方 and 類 == '取自')):
                    L2 = L if L else _列(rest)
                    if L2 and len(L2) > 1 and 放去:
                        return False
                    if L2 and len(L2) > 1:
                        前物 = None
                        for n, x in L2:
                            x = x or 前物 or B.末物
                            if not x:
                                return False
                            前物 = x
                            _事件(w, 主 if not 場主 else 場主, x, v + (' ' + prt if prt else ''), _字(w, n), 類, 對方 if not 場主 else None)
                        return True
                if not L or len(L) != 1:
                    m6 = re.fullmatch('(?P<n>' + _NUM + ')', rest)
                    if not m6:
                        return False
                    量 = _字(w, m6.group('n'))
                else:
                    量 = _字(w, L[0][0])
                    物 = L[0][1]
    if 物 is not None and re.search('\\b(?:than|that|which|who|twice|times|as|each|per|every|number|amount|half)\\b', 物):
        return False
    if 物 is None:
        物 = B.末物
        if 物 is None:
            raise 拒('物沒說也沒有前文的物')
    if 放去:
        P = 放去[1]
        if 放去[0] == '處' and 放去[2]:
            B.內含 = {**getattr(B, '內含', {}), P: 放去[2]}
        持 = not 主.startswith('@') and any((k[0] == 主 and (k[1] == 物 or _頭(k[1]) == _頭(物)) for k in B.帳))
        if P == 主:
            類 = 類 or '+'
        elif 持:
            類, 對方 = ('-', P)
        else:
            主, 類, 對方 = (P, '+', None)
        if 放去[0] == '處' and P.startswith('@'):
            B.末場 = P
        w.寫(f"短句：（去處）{v} → {('某人的容器' if 放去[0] == '人' else '處所')} {P}")
        w.去處帳 = getattr(w, '去處帳', []) + [(量, P)]
        _事件(w, 主, 物, v + (' ' + prt if prt else ''), 量, 類, 對方, 去處=放去)
        return True
    if 場主 and 類 in ('+', '-'):
        主, 對方 = (場主, None)
    if 對方 and 類 == '-' and (對方 not in w.已見人) and (對方 not in w.群):
        pass
    if 類 == '+' and (not 對方) and (not 場主) and _取自覆寫.get(_lem(v)) and 六開('生字四類'):
        有 = sorted({k[0] for k in B.帳 if k[0] != 主 and (not k[0].startswith('@')) and (k[1] == (物 or B.末物) or _頭(k[1]) == _頭(物 or B.末物 or ''))})
        if len(有) == 1:
            類, 對方 = ('取自', 有[0])
            w.寫(f'【推測：結構】{v} 沒說來源；單純「得」會矛盾 → 從帳上唯一有這個物的 {有[0]} 取得')
    if 類 is None and 六開('生字四類') and (not 場主):
        L0 = _lem(v)
        w.生字候 = getattr(w, '生字候', set()) | {L0}
        覆 = _生字覆寫.get(L0)
        if 覆 in ('失去', '得到'):
            類, 對方 = ('-' if 覆 == '失去' else '+', None)
            w.生字 = getattr(w, '生字', []) + [dict(動=L0, 原=v, 量=量, 向=覆, 上位=_生字類(v), P=None)]
            w.寫(f"短句：生字 {v}：候選「{覆}」（{主} {('少了' if 覆 == '失去' else '多了')}，沒有對方）")
    if 類 is None and 五開('生字推測') and (not 場主):
        P = 生字P
        if P is None:
            有 = sorted({k[0] for k in B.帳 if k[0] != 主 and (not k[0].startswith('@')) and (k[1] == 物 or _頭(k[1]) == _頭(物))})
            if len(有) == 1 and (not any((k[0] == 主 and _頭(k[1]) == _頭(物) for k in B.帳))):
                P = 有[0]
        if P is not None:
            L = _lem(v)
            上位 = _生字類(v)
            向 = _生字覆寫.get(L) or {'給': '給', '拿': '拿'}.get(上位) or ('給' if 生字P else '拿')
            類, 對方 = ('-' if 向 == '給' else '取自', P)
            w.生字 = getattr(w, '生字', []) + [dict(動=L, 原=v, 量=量, 向=向, 上位=上位, P=P)]
            w.寫(f"短句：生字 {v}：先照{('上位詞' if 上位 in ('給', '拿') and (not _生字覆寫.get(L)) else '結構')}讀成「{向}」（{主} {('給 ' + P if 向 == '給' else '從 ' + P + ' 拿')}）")
    _事件(w, 主, 物, v + (' ' + prt if prt else ''), 量, 類, 對方)
    return True
_生字覆寫 = {}

class _翻(BaseException):
    pass

def _生字類(v):
    try:
        _lem('x')
        for s in _wn.synsets(_lem(v), 'v')[:2]:
            名 = {l.name() for z in [s] + list(s.closure(lambda z: z.hypernyms())) for l in z.lemmas()}
            if 名 & {'give', 'transfer', 'hand', 'donate', 'bestow', 'present', 'lend', 'pass', 'award', 'accord', 'grant'}:
                return '給'
            if 名 & {'get', 'acquire', 'take', 'receive', 'obtain', 'gain', 'collect', 'grab', 'seize', 'steal', 'hold'}:
                return '拿'
            if 名 & {'consume', 'eat', 'use', 'spend', 'expend', 'destroy', 'lose'}:
                return '用'
    except Exception:
        pass
    return None

def _生字驗(w, 解):
    for g in getattr(w, '生字', []):
        a = _求(g['量'], 解)
        未知 = any((not str(k).startswith('n') for k in g['量'] if k != 1))
        構 = None
        g['a值'] = a if 未知 else None
        if g['向'] in ('失去', '得到'):
            continue
        if a is not None and 未知:
            if a > 0:
                構 = g['向']
            elif not _生字覆寫.get(g['動']):
                raise _翻(g['動'], '拿' if g['向'] == '給' else '給')
        上 = g['上位'] if g['上位'] in ('給', '拿', '用') else None
        if 構 and 上 == 構:
            w.寫(f"【推測：結構＋上位詞】生字 {g['原']} ＝「{構}」（{g['P']} 的帳前後差和 WordNet 上位詞一致）")
        elif 構:
            w.寫(f"【推測：結構】生字 {g['原']} ＝「{構}」（看 {g['P']} 的帳前後差）" + (f'；上位詞猜「{上}」不一致' if 上 else ''))
        elif 上:
            w.寫(f"【推測：上位詞】生字 {g['原']} ＝「{上}」（WordNet；量已知，前後差驗不了方向）")
        else:
            w.寫(f"【推測】生字 {g['原']} 方向沒有來源，照句型猜「{g['向']}」")
_具名末帳問 = re.compile('[Hh]ow many (?P<物>[a-z][a-z-]*) do (?P<甲>' + _NAME + ') and (?P<乙>' + _NAME + ') (?:now )?have (?:in total|in all|altogether|together)(?: now)?\\s*\\?')

def _具名末帳開():
    return '--要讀解_具名末帳合計' in sys.argv or _三三開('三三具名末帳')

def _具名末帳所求(t):
    if _具名末帳開():
        return _具名末帳問.fullmatch(t.strip())
    return None

def 問帳本(w, t):
    if not 開('帳本') or not hasattr(w, '帳'):
        return None
    B = w.帳
    t = t.strip()
    t = _轉美元符號(t)
    tl = t[0].lower() + t[1:]
    以now起 = bool(re.match('^now,? ', tl))
    tl = _物小寫(re.sub('^now,? ', '', tl))
    if 以now起 and tl[:1].isupper() and 十開('問句大寫'):
        tl = tl[0].lower() + tl[1:]
    tl = re.sub('(?<=[a-z]) (?=[A-Z])', ' ', tl)
    tl = re.sub('^(how (?:many|much)(?: more)? (?:(?!(?:does|do|did|will|can|would)\\b)[a-z\\-]+ )+)(?=[A-Z][a-z]+ (?:had|has|have)\\b)', '\\1did ', tl)
    tl = re.sub(' did ([A-Z][a-z]+) had\\b', ' did \\1 have', tl)
    具名問 = _具名末帳所求(t)
    if 具名問:
        物 = _物(具名問['物'])
        甲, 乙 = (具名問[名].lower() for 名 in ('甲', '乙'))
        鍵們 = ((甲, 物), (乙, 物))
        if 甲 == 乙 or any((k not in B.帳 or k in B.毒 for k in 鍵們)):
            raise 拒('具名末帳合計：兩位不同的人各需同物的可用帳')
        if any(((p, x) in 鍵們 for _, p, x in getattr(w, '未起', ()))):
            raise 拒('具名末帳合計：具名帳的起量未確定')
        左, 右 = (_取帳(w, p, 物) for p in (甲, 乙))
        w.具名末帳 = ({甲: 左, 乙: 右}, 物)
        w.寫(f'所求：{甲} ＋ {乙} 的 {物}（具名末帳合計）')
        return 加(左, 右)
    m = re.fullmatch('how (?:many|much)(?P<more> more)?(?: (?P<x>[a-z][a-z\\- ]*?))?(?: (?:do|does|did|will) ' + _SUBJ.replace('(?P<s>', '(?P<s>') + ' (?:still )?(?:have|has)(?P<than> than (?P<r>[A-Z][a-z]+|him|her))?(?P<tail>(?: [a-z]+){0,' + ('8' if 五開('問句時點') else '4') + '}?))\\??', tl)
    if m:
        主 = _主(w, m.group('s'))
        x = _物(m.group('x')) if m.group('x') else B.末物
        if x in ('money',):
            x = 'dollar'
        tail = (m.group('tail') or '').strip()
        if 五開('問句時點') and tail:
            mb = re.fullmatch('before (?:he|she|they|it|i|we|you|[a-z]+) ([a-z]+)(?: .*)?', tail)
            if mb:
                L = _lem(mb.group(1))
                事 = [e for e in B.事 if e['主'] == _群主(w, 主, x) and '前' in e and (_同動(e['動'], L) or e['動'] == L)]
                if len(事) == 1:
                    w.寫(f"所求：{主} 在 {mb.group(1)} 之前的 {事[0].get('帳物', x)}（事件前的帳）")
                    return 事[0]['前']
                if not 事:
                    tail = 'before'
            elif re.fullmatch('at the end(?: of (?:the |that |this )?[a-z]+)?|in the end|now|after (?:that|all that)|to sum|all|to plus|in total|total', tail):
                tail = 'now'
            elif tail == 'earlier':
                tail = 'before'
        if tail in _十運算尾 and 以now起 and 十開('運算尾'):
            w.寫(f'短句：（問句 now 開頭、尾巴「{tail}」是運算說明 → 問現在的帳）')
            tail = 'now'
        elif tail in _十加尾 and 十開('運算尾'):
            w.寫(f'短句：（問句尾巴「{tail}」是加總／運算說明 → 問現在的帳）')
            tail = 'now'
        if m.group('than'):
            if not 族開('比較'):
                return None
            R = _主(w, m.group('r'))
            if re.match('(?:fewer|less)\\b', m.group('x') or '') and '--不要A1三十二少比' not in sys.argv:
                w.寫(f'所求：{R} 的 {x} − {主} 的 {x}（fewer … than：被比的減問的人）')
                return 加(_取帳(w, R, x, 末=True), _取帳(w, 主, x, 末=True), -1)
            return 加(_取帳(w, 主, x, 末=True), _取帳(w, R, x, 末=True), -1)
        if m.group('more'):
            return None
        if 開('二四要做尾') and re.fullmatch('to (?:complete|do|finish|read|write|solve|answer|study|grade|review|practice)(?: (?:total|in all|altogether|in total))?', tail) and any(('（要做清單）' in x for x in w.過程)):
            w.寫(f'短句：（問句尾巴「{tail}」＝要做清單的 have to V → 問現在的帳）')
            tail = ''
        起 = tail != '' and (any((tail.startswith(k) or tail == k for k in _詞們('起點詞'))) or bool(re.search('\\b(?:begin|beginning|first|start|starting|original\\w*|initial\\w*|incipient\\w*|primitive\\w*)\\b', tail)))
        if tail and (not 起) and (not any((tail == k or tail.startswith(k) for k in _詞們('現在詞') + ['in all', 'altogether', 'in total', 'total', 'together', 'add', 'join', 'minus', 'sum', 'combined']))):
            ml = re.fullmatch('(?:at|in|on) (?:my|his|her|their|our|the) (?P<l>[a-z]+(?: [a-z]+)?)', tail)
            if ml and 開('二一問場尾') and ('@' + _物(ml.group('l')),) and any((k[0] == '@' + _物(ml.group('l')) for k in B.帳)) and (not any((k[0] == 主 for k in B.帳))):
                w.寫(f"短句：（問句尾巴「{tail}」是場所，{主} 自己沒有帳 → 問 @{_物(ml.group('l'))} 的帳）")
                return _取場(w, '@' + _物(ml.group('l')), x)
            raise 拒(f'問句尾巴看不懂：{tail}')
        return _取帳(w, 主, x, 末=not 起)
    m = re.fullmatch('how many (?P<x>[a-z][a-z\\- ]*?) (?:are|were|is|was)(?: there)?(?: now)?(?: left)?(?: [a-z]+ing)?(?: (?:' + _場 + '))?(?: now| in all| altogether| in total| left| together)?\\??', tl)
    if m:
        x = _物(m.group('x'))
        loc = m.group('loc')
        if loc and _去處開() and re.search(' (?:after|once) ', loc) and getattr(w, '去處帳', None):
            loc = re.split(' (?:after|once) ', loc, maxsplit=1)[0]
        if loc and _去處開() and re.fullmatch('[a-z\\-]+ and (?:the |a |an )?[a-z\\-]+', loc) and any((k[0].startswith('@') for k in w.帳.帳)):
            a, b = re.split(' and (?:the |a |an )?', loc)
            w.寫(f'所求：@{_物(a)} ＋ @{_物(b)} 的 {x}（兩處合計）')
            return 加(_取場(w, '@' + _物(a), x), _取場(w, '@' + _物(b), x))
        場 = '@' + _物(loc) if loc else None
        return _取場(w, 場, x)
    m = re.fullmatch('how (?:many|much)(?P<more> more)? (?:(?P<x>[a-z][a-z\\- ]*?) )?(?:did|does|do|will) ' + _SUBJ + ' (?P<v>[a-z]+)(?: (?P<prt>up|away|out|back|down))?(?: (?:to|from) (?P<r>[a-z ]+?|[A-Z][a-z]+)| (?P<r2>him|her|[A-Z][a-z]+))?(?: in all| altogether| in total| total)?\\??', tl)
    if m:
        if m.group('v') in ('have', 'has'):
            return None
        if ' than ' in tl and 十三開('動詞比較'):
            return _十三動詞比較(w, tl)
        主 = _主(w, m.group('s'))
        x = _物(m.group('x')) if m.group('x') else None
        if x in ('money',):
            x = 'dollar'
        L = _lem(m.group('v'))
        if m.group('more') and _三四開('三四多無比') and any((e['主'] != 主 and (not str(e['主']).startswith('@')) for e in B.事)):
            raise 拒('how many more 沒寫 than，帳上有別人的事件＝隱含比較，讀不出比哪個')
        篩 = [e for e in B.事 if e['主'] == 主 and (_同動(e['動'], L) or e['動'] == L) and (x is None or e['物'] == x or _頭(e['物']) == _頭(x) or e.get('帳物', '').startswith(x + ' of '))]
        if x and ' ' in x and any((e['物'] == x for e in 篩)) and 七開('列量時尾'):
            篩 = [e for e in 篩 if e['物'] == x]
        if not 篩 and x and 開('二二動詞上位'):
            同動 = [e for e in B.事 if e['主'] == 主 and (_同動(e['動'], L) or e['動'] == L)]
            拆 = [(e['物'].split(' of ')[0] if ' of ' in e['物'] else '', _頭(e['物'].split(' of ')[-1])) for e in 同動]
            if 同動 and len({u for u, _ in 拆}) == 1 and all((_是下位(o, _頭(x)) for _, o in 拆)):
                篩 = 同動
                w.寫(f"短句：（上位詞）{'、'.join((o for _, o in 拆))} 都屬於 {x}（集合.屬於）")
        if _四一開('四一付花同族') and L in ('pay', 'spend') and (x in (None, 'dollar')):
            篩 = [e for e in B.事 if e['主'] == 主 and _lem(str(e['動'])) in ('pay', 'spend') and (e['物'] in ('dollar', 'dollars'))] or 篩
        if not 篩 and L in ('receive', 'get') and 開('四七零收到'):
            篩 = _四七零積木.收到(w, B, 主, x)
        if not 篩:
            return None
        總 = {}
        for e in 篩:
            總 = 加(總, e['量'])
        w.寫(f'所求：動詞加總（{主}；{L}）：' + ' + '.join((_顯式(e['量'], w) for e in 篩)))
        return 總
    return None

def _取帳(w, 主, x, 末=True):
    B = w.帳
    if 主 == 'they' and w.群.get('they'):
        總 = {}
        for p in w.群['they']:
            總 = 加(總, _取帳(w, p, x, 末))
        return 總
    if 主 == 'they' and 五開('群組主詞') and (not any((k[0] == 'they' for k in B.帳))):
        有 = sorted({k[0] for k in B.帳 if not k[0].startswith('@') and x and (k[1] == x or _頭(k[1]) == _頭(x))})
        if len(有) >= 2:
            w.寫(f'【推測】they ＝ 有 {x} 的人合計：' + ' + '.join(有))
            總 = {}
            for p in 有:
                總 = 加(總, _取帳(w, p, x, 末))
            return 總
        if len(有) == 1:
            w.寫(f'【推測】they ＝ 帳上唯一有 {x} 的 {有[0]}')
            return _取帳(w, 有[0], x, 末)
    同 = [k for k in B.帳 if k[0] == 主 and k[1].endswith(' ' + x)] if x and (主, x) not in B.帳 else []
    if x and (主, x) not in B.帳 and (len(同) < 2) and 開('二四分項合計'):
        mab = re.fullmatch('(?P<h>[a-z]+) of (?P<a>[a-z]+) and (?P<b>[a-z]+) (?P<t>[a-z]+)', x)
        if mab:
            項 = [(主, f"{mab.group('h')} of {mab.group(z)} {mab.group('t')}") for z in ('a', 'b')]
            項 = 項 if all((k in B.帳 for k in 項)) else []
        else:
            項 = [k for k in B.帳 if k[0] == 主 and k[1].startswith(x + ' of ')]
        if len(項) >= 2 and (not any((k in B.毒 for k in 項))):
            w.寫(f'所求：{主} 的 {x} = ' + ' + '.join((k[1] for k in 項)) + '（分項合計）')
            總 = {}
            for k in 項:
                總 = 加(總, B.帳[k] if 末 else B.初[k])
            return 總
    k = None if len(同) >= 2 else _找帳(w, 主, x, 開新=False)
    if k is None:
        if x and len(同) >= 2:
            容們 = {k[1].split(' of ')[0].split()[-1] for k in 同 if ' of ' in k[1]}
            率們 = [(rx, a) for rx, a in getattr(B, '率', {}) if a in 容們] if len(容們) == 1 and all((' of ' in k[1] for k in 同)) else []
            容率 = 率們[0] if len(率們) == 1 and _是容器(next(iter(容們))) and 開('二一容器件合計') else None
            w.寫(f'所求：{主} 的 {x} = ' + ('（' if 容率 else '') + ' + '.join((k[1] for k in 同)) + (f'）× 每 {容率[1]} 的 {容率[0]}' if 容率 else '') + '（同中心詞合計）')
            總 = {}
            for k in 同:
                if k in B.毒:
                    raise 拒('帳的方向不明')
                總 = 加(總, B.帳[k] if 末 else B.初[k])
            if 容率:
                return _積(w, B.率[容率], 總)
            return 總
        if x and _A29開('上位詞合計'):
            下 = [k for k in B.帳 if k[0] == 主 and k[1] != x and (k[1] not in ('dollar', 'cent', 'money')) and _是下位(_頭(k[1]), _頭(x))]
            if 下 and (not any((k in B.毒 for k in 下))):
                w.寫(f'所求：{主} 的 {x}（上位詞）= ' + ' + '.join((k[1] for k in 下)) + '（它們都屬於 ' + _頭(x) + '，集合.屬於）')
                總 = {}
                for k in 下:
                    總 = 加(總, B.帳[k] if 末 else B.初[k])
                return 總
        if x and 開('二二容器換件'):
            容帳 = [k for k in B.帳 if k[0] == 主 and ' of ' in k[1]]
            if len(容帳) == 1:
                容 = 容帳[0][1].split(' of ')[0].split()[-1]
                率們 = [(rx, a) for rx, a in getattr(B, '率', {}) if a == 容 and (rx == x or rx.split()[0] == x)]
                if len(率們) == 1 and _是容器(容) and (容帳[0] not in B.毒):
                    w.寫(f'所求：{主} 的 {x} = {容帳[0][1]} 的件數 × 每 {容} 的 {x}（容器換件）')
                    return _積(w, B.率[率們[0]], B.帳[容帳[0]] if 末 else B.初[容帳[0]])
        raise 拒(f'{主} 沒有 {x} 的帳')
    if k in B.毒:
        raise 拒('帳的方向不明')
    if x and k[1] != x and x.endswith(' ' + k[1]) and 開('四六修飾分物') and any((k2[0] != 主 and k2[1] != k[1] and k2[1].endswith(' ' + k[1]) for k2 in B.帳)):
        raise 拒(f'{主} 只有 {k[1]} 的帳，問的是 {x}（題中別人有帶修飾的 {k[1]}）')
    w.寫(f"所求：{主} 的 {k[1]}（{('現在' if 末 else '起點')}）")
    return B.帳[k] if 末 else B.初[k]

def _取場(w, 場, x):
    B = w.帳
    主們 = sorted({k[0] for k in B.帳})
    內 = [a for a, b in (getattr(B, '內含', None) or {}).items() if b == 場]
    if 內 and 場 not in 主們:
        raise 拒(f'{場} 上面有 {內[0]}，東西記在 {內[0]}，判不清 {場} 含不含')
    if 場 is None:
        有 = [p for p in 主們 if any((k[0] == p and (k[1] == x or _頭(k[1]) == _頭(x) or _是下位(_頭(k[1]), _頭(x))) for k in B.帳))]
        if len(有) != 1:
            raise 拒('問句沒說場所，帳上有多個主人')
        場 = 有[0]
    elif 場 not in 主們 and 五開('群組主詞') and (場[1:] in 主們):
        場 = 場[1:]
    elif 場 not in 主們 and 十一開('無名場') and ([p for p in 主們 if p.startswith('@')] == ['@場']):
        w.寫(f'【推測】{場} ＝ 前文沒寫名字的場所（帳上唯一的場）')
        場 = '@場'
    elif 場 not in 主們 and 十一開('同頭場') and _十一同頭場(主們, 場):
        新 = _十一同頭場(主們, 場)
        w.寫(f'【推測】{場} ＝ {新}（同一個場所名詞：中心詞／去空格相同）')
        場 = 新
    elif 場 not in 主們 and 十一開('人的場') and (not [p for p in 主們 if p.startswith('@')]) and (not any((re.search(' (?:to|on|in|at|into|onto|from) ', k[1]) for k in B.帳))):
        有 = sorted({k[0] for k in B.帳 if k[1] == x or _頭(k[1]) == _頭(x)})
        if len(有) != 1:
            raise 拒(f'沒有 {場} 的帳')
        if 開('三一放入場') and re.search(f'\\b(?:put|puts|placed|places|packed|packs|loaded|loads)\\b[^.]*\\b(?:into|in|inside) ' + ('(?:a|an|the|his|her|their|one|another|each|every)(?: [a-z]+)?' if os.environ.get('英文讀解_四三無') != '1' and 開('四三放入冠詞') else '(?:a|an|the|his|her|their)') + f" {re.escape(場.lstrip('@'))}\\b", getattr(w, '十三全文', '') or '', re.I):
            raise 拒(f'{場} 是放入的目的地，不是 {有[0]} 的全部帳')
        if re.search(f"\\b(?:from|out of|off)(?: (?:a|an|the|his|her|their|its|own))* {re.escape(場.lstrip('@'))}\\b", getattr(w, '十三全文', '') or '', re.I):
            raise 拒(f'{場} 有拿出事件，場所沒入帳，不拿 {有[0]} 的帳代答')
        w.寫(f'【推測】{場} 是 {有[0]} 的（帳上沒有場所，唯一有 {x} 的人）')
        場 = 有[0]
    elif 場 not in 主們:
        raise 拒(f'沒有 {場} 的帳')
    ks = [k for k in B.帳 if k[0] == 場]
    if any((k[1] == x for k in ks)):
        return _取帳(w, 場, x)
    同 = [k for k in ks if _頭(k[1]) == _頭(x) and k[1].endswith(' ' + x)]
    if 同:
        return _取帳(w, 場, x)
    下 = [k for k in ks if _是下位(_頭(k[1]), _頭(x))]
    if 下 and len(下) == len(ks):
        w.寫(f'【推測】上位詞：{場} 的 {x} = ' + ' + '.join((k[1] for k in 下)) + '（下位詞合計，WordNet）')
        總 = {}
        for k in 下:
            if k in B.毒:
                raise 拒('帳的方向不明')
            總 = 加(總, B.帳[k])
        return 總
    if 十一開('場合計比較') and x:
        m = re.fullmatch('more (?P<a>[a-z][a-z\\- ]*?) than (?P<b>[a-z][a-z\\- ]*?)', x)
        if m and m.group('a') != m.group('b'):
            w.寫(f"短句：問 {場} 的 {m.group('a')} 比 {m.group('b')} 多幾 → 兩帳相減")
            return 加(_取場(w, 場, m.group('a')), _取場(w, 場, m.group('b')), -1)
        m = re.fullmatch('(?P<a>[a-z][a-z\\- ]*?) and (?P<b>[a-z][a-z\\- ]*?)', x)
        if m and m.group('a') != m.group('b'):
            w.寫(f"短句：問 {場} 的 {m.group('a')} 和 {m.group('b')} → 兩帳相加")
            return 加(_取場(w, 場, m.group('a')), _取場(w, 場, m.group('b')))
    raise 拒(f'{場} 沒有 {x}')

def _求(目, 解):
    if isinstance(目, tuple) and 目[0] == '界':
        return _取邊界(目, 解)
    if isinstance(目, tuple):
        a, b = (_求(目[1], 解), _求(目[2], 解))
        if a is None or b is None:
            return None
        if 目[0] == '積':
            return a * b
        if 目[0] == '減':
            return a - b
        if 目[0] == '和':
            return a + b
        if 目[0] == '需補':
            return max(Fraction(0), a - b)
        if 目[0] == '差絕':
            return abs(a - b)
        if 目[0] == '上整商':
            if b == 0:
                raise 拒('除以 0')
            return Fraction(-(-a // b))
        if 目[0] in ('下整商', '末期', '餘'):
            if b <= 0 or a < 0:
                raise 拒('期量不是正數')
            if 目[0] == '下整商':
                return Fraction(a // b)
            if 目[0] == '餘':
                return a - a // b * b
            r = a - (-(-a // b) - 1) * b
            return r
        if b == 0:
            raise 拒('除以 0')
        return a / b
    return 值(目, 解)

def _solver開():
    return '--不要讀解_比較solver' not in sys.argv and os.environ.get('英文讀解_比較solver') != '0'
_共用快 = {}

def _載(名, 相對):
    if 名 not in _共用快:
        try:
            if 名 in sys.modules:
                _共用快[名] = sys.modules[名]
            else:
                import importlib.util
                spec = importlib.util.spec_from_file_location(名, os.path.join(_HERE, *相對))
                m = importlib.util.module_from_spec(spec)
                sys.modules[名] = m
                spec.loader.exec_module(m)
                _共用快[名] = m
        except Exception:
            sys.modules.pop(名, None)
            _共用快[名] = None
    return _共用快[名]

def _共用不等式():
    return _載('語法模組_比較_不等式', ('比較', '不等式.py'))

def _不等式(常項, 係, 向, 整=False, 說=''):
    BD = _共用不等式() if _solver開() else None
    if BD is not None:
        return BD.不等式(常項, 係, 向, 整, 說)
    return ('界', 常項, 係, 向, 整, 說)

def _取邊界(目, 解):
    _, c, k, 向, 整, _說 = 目
    c, k = (_求(c, 解), _求(k, 解))
    if c is None or k is None:
        return None
    BD = _共用不等式() if _solver開() else None
    if BD is not None:
        try:
            return BD.取邊界(c, k, 向, 整)
        except BD.邊界拒 as e:
            raise 拒(str(e))
    if k == 0:
        raise 拒('不等式的係數是 0，取不到邊界')
    t = -c / k
    if (向 == '大') != (k < 0):
        raise 拒('不等式方向和所求（最大／最小）不合')
    if 整:
        t = Fraction(t.numerator // t.denominator) if 向 == '大' else Fraction(-(-t.numerator // t.denominator))
    return t

def _二三每份表(t):
    if not hasattr(_二三每份表, '行'):
        _二三每份表.行 = [r['re'] for r in _說表全() if r['類'] == '讀' and r.get('序') == '每份率']
    for p in _二三每份表.行:
        m = p.fullmatch(t)
        if m:
            return m
    return None

def _含並列動詞(x):
    import 英文讀解_句面還原 as _面
    return any((_面.析(v)[1] in ('過去', '三單') for v in re.findall('\\band (?:then )?([a-z]+)', x)))

def 讀每份(w, t):
    if not 族開('每份'):
        return False
    B = _帳(w)
    t = _轉美元符號(t.strip().rstrip('.'))
    t = re.sub('^(?:If|Then|And|So)\\s*,?\\s+', '', t)
    if 六開('條件句') and re.match('(?:each|every) ', t):
        t = t[:1].upper() + t[1:]
    m = re.fullmatch('(?:' + _SUBJ + ' )?(?:[a-z]+ )(?:up )?each (?P<a>[a-z][a-z\\- ]*?) into (?P<n>' + _NUM + ') (?P<y>[a-z][a-z\\- ]*?)', t)
    if m:
        a, y = (_物(m.group('a')), _物(m.group('y')))
        B.率[y, a] = _字(w, m.group('n'))
        w.寫(f"短句：每 1 {a} = {m.group('n')} {y}（率 {y}/{a}）")
        return True
    m = _二三每份表(t)
    if not m and 開('二一一件率'):
        m1 = re.fullmatch('There (?:are|is) (?P<n>' + _NUM + ') (?P<x>[a-z][a-z\\- ]*?) (?:on|in) an? (?P<a>[a-z]+)', t)
        全 = getattr(w, '十三全文', '') or ''
        if m1 and re.search('\\b\\d+(?:\\.\\d+)? ' + re.escape(m1.group('a')) + '(?:s|es)\\b', 全):
            m = m1
    if not m and 開('二三每件坐'):
        m = re.fullmatch('(?P<n>' + _NUM + ') (?P<x>[a-z][a-z\\-]*) (?:were|are|was|is) (?:[a-z]+ing |seated )?(?:at|on|in) (?:each|every) (?P<a>[a-z]+)(?: (?:in|at|on) the [a-z]+)?', t)
    if m and (not re.search('\\b(?:more|fewer|less|than|times|and)\\b', m.group('x'))):
        a, x = (_物(m.group('a')), _物(m.group('x')))
        B.率[x, a] = _字(w, m.group('n'))
        w.寫(f"短句：每 1 {a} 有 {m.group('n')} {x}（率 {x}/{a}）")
        return True
    if 開('二二代名平分'):
        m = re.fullmatch(_SUBJ + ' (?:bought|has|had|got|made|baked|picked|collected) (?P<n>' + _NUM + ') (?P<x>[a-z][a-z\\- ]*?),? (?:packed|divided|put|placed|split|distributed|shared|packaged) (?:equally |evenly )(?:into|among|in|between) (?P<m>' + _NUM + ') (?P<y>[a-z][a-z\\- ]*?)', t)
        if m:
            主 = _主(w, m.group('s'))
            w.已見人.add(主)
            x, y = (_物(m.group('x')), _物(m.group('y')))
            _狀(w, 主, x, _字(w, m.group('n')), 0)
            _狀(w, 主, y, _字(w, m.group('m')), 0)
            B.均 = (主, x, y)
            w.寫(f'短句：{x} 平分裝進 {y}：每 {y} = {x} ÷ {y}')
            return True
        m = re.fullmatch(_SUBJ + ' (?P<v>gave|give|gives|handed|sent|passed out|distributed) (?P<n>' + _NUM + ') (?P<x>[a-z][a-z\\- ]*?) each to (?P<m>' + _NUM + ') (?P<y>[a-z][a-z\\- ]*?)', t)
        if m:
            主 = _主(w, m.group('s'))
            x = _物(m.group('x'))
            候 = [k for k in B.帳 if k[0] == 主 and (k[1] == x or k[1].split(' of ')[0] == x or _頭(k[1]) == _頭(x))]
            if len(候) == 1 and 候[0] not in B.毒:
                量 = _積(w, _字(w, m.group('n')), _字(w, m.group('m')))
                w.寫(f"短句：{主} 給 每 {_物(m.group('y'))} {m.group('n')} {x}、共 {m.group('m')} {_物(m.group('y'))} → 給出 {m.group('n')}×{m.group('m')} {候[0][1]}")
                _事件(w, 主, 候[0][1], 'give', 量, '-', _物(m.group('y')))
                return True
    m = re.fullmatch(_SUBJ + ' (?:wants? to |wanted to |will |is going to |has to )?[a-z]+ (?P<n>' + _NUM + ') (?P<x>[a-z][a-z\\- ]*?)(?: evenly| equally)? (?:among|between|to|into) (?P<m>' + _NUM + ') (?P<y>[a-z][a-z\\- ]*?)(?: evenly| equally)?', t)
    if m and (not _含並列動詞(m.group('x'))):
        主 = _主(w, m.group('s'))
        w.已見人.add(主)
        x, y = (_物(m.group('x')), _物(m.group('y')))
        _狀(w, 主, x, _字(w, m.group('n')), 0)
        _狀(w, 主, y, _字(w, m.group('m')), 0)
        B.均 = (主, x, y)
        w.寫(f'短句：{x} 平分給 {y}：每 {y} = {x} ÷ {y}')
        return True
    if 開('二二代名平分'):
        m = re.fullmatch('(?:' + _SUBJ + ' (?:has|had|have) (?P<n>' + _NUM + ') (?P<x>[a-z][a-z\\- ]*?),? and )?(?P<s2>[A-Z][a-z]+ |[Hh]e |[Ss]he |[Tt]hey )?(?:wants? to|wanted to|will|is going to|plans? to|planned to|decided to) [a-z]+ (?:them|all of them) (?:equally |evenly )?(?:among|between|in|into|to) (?P<m>' + _NUM + ') (?P<y>[a-z][a-z\\- ]*?)(?: equally| evenly)?', t)
        if m and bool(m.group('s')) != bool(m.group('s2')):
            if m.group('s'):
                主 = _主(w, m.group('s'))
                w.已見人.add(主)
                x = _物(m.group('x'))
                _狀(w, 主, x, _字(w, m.group('n')), 0)
            else:
                主 = _主(w, m.group('s2').strip())
                x = B.末物
                if B.末主 != 主 or (主, x) not in B.帳:
                    return False
            y = _物(m.group('y'))
            _狀(w, 主, y, _字(w, m.group('m')), 0)
            B.均 = (主, x, y)
            w.寫(f'短句：（them＝{主} 的 {x}）{x} 平分給 {y}：每 {y} = {x} ÷ {y}')
            return True
    if 開('二四定冠平分'):
        m = re.fullmatch(_SUBJ + ' (?:wants? to |wanted to |will |is going to |decides? to |decided to )?(?:shares?|shared|divides?|divided|splits?|distributes?|distributed) (?:all )?(?:the|his|her|their|all of the|all of his|all of her) (?P<x>[a-z][a-z\\- ]*?) (?:equally |evenly )?(?:among|between) (?P<m>' + _NUM + ') (?P<y>[a-z][a-z\\- ]*?)(?: equally| evenly)?', t, re.I)
        if m:
            主 = _主(w, m.group('s'))
            x = _物(m.group('x').lower())
            if (主, x) in B.帳 and (主, x) not in B.毒:
                y = _物(m.group('y'))
                _狀(w, 主, y, _字(w, m.group('m')), 0)
                B.均 = (主, x, y)
                w.寫(f'短句：（the {x}＝{主} 的 {x}）{x} 平分給 {y}：每 {y} = {x} ÷ {y}')
                return True
    if 開('二一被動平分'):
        m = re.fullmatch('(?:the|all the|all of the) (?P<x>[a-z][a-z\\- ]*?) (?:are|were|is|was)(?: to be)? (?:divided|shared|split|distributed) (?:equally |evenly )?(?:among|between|to) (?:the|all the) (?P<y>[a-z][a-z\\- ]*?)(?: equally| evenly)?', t, re.I)
        if m:
            x, y = (_物(m.group('x')), _物(m.group('y')))
            主們 = sorted({k[0] for k in B.帳 if k[1] == x} & {k[0] for k in B.帳 if k[1] == y})
            if len(主們) == 1:
                B.均 = (主們[0], x, y)
                w.寫(f'短句：（被動平分）{主們[0]} 的 {x} 平分給 {y}：每 {y} = {x} ÷ {y}')
                return True
    m = re.fullmatch('(?:If )?total (?P<n>' + _NUM + ') (?P<x>[a-z][a-z\\- ]*?) (?P<s>[A-Z][a-z]+) [a-z]+(?: [a-z]+)?', t)
    if m:
        主 = _主(w, m.group('s'))
        _狀(w, 主, _物(m.group('x')), _字(w, m.group('n')), 0)
        return True
    return False

def 問每份(w, t):
    if not 族開('每份') or not hasattr(w, '帳'):
        return None
    B = w.帳
    tl = t.strip()
    tl = _物小寫(tl[0].lower() + tl[1:])
    tl = _轉美元符號(tl)
    m = re.fullmatch('how (?:many|much)(?: (?P<x>[a-z][a-z\\- ]*?))? (?:(?:are|is|were) )?(?:in|on) (?:each|every) (?P<a>[a-z][a-z\\- ]*?)\\??', tl) or re.fullmatch('how (?:many|much)(?: (?P<x>[a-z][a-z\\- ]*?))? (?:would|will|did|does|do|can|should) (?:each|every) (?P<a>[a-z][a-z\\- ]*?) (?:get|receive|obtain|have|has|contain|hold|gets|receives)\\??', tl)
    if m:
        a = _物(m.group('a'))
        x = _物(m.group('x')) if m.group('x') else None
        if x and (x, a) in B.率:
            return B.率[x, a]
        均 = getattr(B, '均', None)
        if 均 and _頭(均[2]) == _頭(a) and (x is None or _頭(x) == _頭(均[1])):
            w.寫(f'所求：每 {a} 的 {均[1]} = {均[1]} ÷ {均[2]}')
            return ('商', B.帳[均[0], 均[1]], B.帳[均[0], 均[2]])
        if x:
            候 = [(k, k2) for k in B.帳 for k2 in B.帳 if k[0] == k2[0] and k[1] == x and (k2[1] == a or k2[1].startswith(a + ' of'))]
            if len(候) == 1:
                k, k2 = 候[0]
                w.寫(f'所求：每 {a} 的 {x} = {k[0]} 的 {x} ÷ {k2[1]} 數')
                return ('商', B.帳[k], B.帳[k2])
        return None
    m = re.fullmatch('how (?:many|much) (?P<x>[a-z][a-z\\- ]*?) (?:do|does|would|will|can) (?P<n>' + _NUM + ') (?P<a>[a-z][a-z\\- ]*?) (?:have|has|hold|contain|cost|weigh)\\??', tl)
    if m:
        x, a = (_物(m.group('x')), _物(m.group('a')))
        if (x, a) not in B.率:
            return None
        w.寫(f"所求：{m.group('n')} × 每 {a} 的 {x}")
        return ('積', _字(w, m.group('n')), B.率[x, a])
    m = re.fullmatch('how much (?:would|will|do|does|did) (?P<n>' + _NUM + ') (?P<a>[a-z][a-z\\- ]*?) (?:cost|weigh)\\??', tl)
    if m and 開('二一件價'):
        a = _物(m.group('a'))
        候 = [k for k in B.率 if k[1] == a or k[1] == _頭(a)]
        if len(候) == 1:
            x, a1 = 候[0]
            w.寫(f"所求：{m.group('n')} × 每 {a1} 的 {x}")
            return ('積', _字(w, m.group('n')), B.率[候[0]])
    m = re.fullmatch('how (?:many|much) (?P<x>[a-z][a-z\\- ]*?) (?:(?:do|does|did|will) (?P<s>[A-Za-z]+) (?:have|has|make|get|need)|(?:are|were) (?:there )?(?:' + _場 + ')?)(?: in all| altogether| in total| total)?\\??', tl)
    if not m and 開('二四每份now'):
        m = re.fullmatch('how (?:many|much) (?P<x>[a-z][a-z\\- ]*?) (?:do|does|did|will) (?P<s>[A-Za-z]+) (?:now (?:have|has)|(?:have|has) now)(?: in all| altogether| in total| total)?\\??', tl)
    if m:
        x = _物(m.group('x'))
        主 = _主(w, m.group('s')) if m.group('s') else None
        if 主 and (主, x) in B.帳:
            return None
        率們 = [(k, e) for k, e in B.率.items() if k[0] == x or (x.endswith(' ' + k[0]) and x[:-len(k[0]) - 1] == k[1]) or (_頭(x) == _頭(k[0]) and x.startswith(k[0].split()[0] + ' '))]
        if not 率們:
            率們 = [(k, e) for k, e in B.率.items() if x.startswith(k[0] + ' of ')]
        if len(率們) != 1:
            return None
        (rx, ra), e = 率們[0]
        尾 = x[len(rx) + 4:] if x.startswith(rx + ' of ') else x[:-len(rx) - 1] if x.endswith(' ' + rx) else None
        件 = [k for k in B.帳 if (主 is None or k[0] == 主) and (k[1] == ra or _頭(k[1]) == _頭(ra) or (尾 and (k[1] == ra + ' of ' + 尾 or k[1] == 尾)))]
        if 尾:
            件 = [k for k in 件 if 尾 in k[1]] or 件
        if len(件) != 1:
            return None
        if 開('三一件非容器') and (re.search('\\b(?:to|into|in|on|onto) (?:the|a|an|his|her|their) ', 件[0][1]) or (件[0][1].startswith(rx + ' ') and ' of ' not in 件[0][1])):
            return None
        if 主 is None:
            群 = _A32群件數(w, 件[0])
            if 群 is not None:
                w.寫(f'所求：大家的 {件[0][1]} 件數合計 × 每 {ra} 的 {rx}')
                return ('積', 群, e)
        零 = [k for k in B.帳 if k[0] == 件[0][0] and re.sub('^(?:extra|loose|more|additional|other|single) ', '', k[1]) == x and (k[1] != x)]
        if len(零) == 1 and 十二開('件數另有'):
            w.寫(f'所求：{件[0][1]} 件數 × 每 {ra} 的 {rx} ＋ {零[0][0]} 的 {零[0][1]}')
            return ('和', ('積', B.帳[件[0]], e), B.帳[零[0]])
        w.寫(f'所求：{件[0][1]} 件數 × 每 {ra} 的 {rx}')
        return ('積', B.帳[件[0]], e)
    return None
_完成動 = '(?:done|completed|finished|run|walked|taken|played|read|solved|visited|built|made|written|cooked|baked|climbed|swum|driven|ridden)'
_不超 = "(?:doesn't|does not|won't|will not|wouldn't|would not) (?:go above|exceed|go over|be more than|be greater than|be above)|(?:stays?|remains?|is) (?:at most|no more than|not more than)"

def _平均開():
    if not 族開('平均上限'):
        return False
    return os.environ.get('英文讀解_平均上限', '1') == '1' or '--要讀解_平均上限' in sys.argv

def _積(w, n_var, e):
    p = w.新('p')
    w.eqs.append(加(變(p), e, -1))
    q = w.新('q')
    w.積 = getattr(w, '積', []) + [(q, list(n_var)[0], p)]
    return 變(q)

def 讀平均(w, t):
    if not _平均開():
        return False
    B = _帳(w)
    t = t.strip().rstrip('.')
    m = re.fullmatch(_SUBJ + ' (?:has|have|had) (?:already )?' + _完成動 + ' (?P<n>' + _NUM + ') (?:other |previous |more )?(?P<x>[a-z][a-z\\- ]*?),? and (?:has )?(?:finished|completed|done|did|took|taken|spent) (?:those|them|each|each of them|all of them)? ?(?:in|with|for) (?:an average of )?(?P<m>' + _NUM + ') (?P<u>[a-z]+)(?P<avg> on average| each on average| per [a-z]+ on average)?', t) or re.fullmatch(_SUBJ + ' (?:has|had|have|got|scored) an average (?:score |time )?of (?P<m>' + _NUM + ')(?: (?P<u>[a-z]+))? (?:on|in|for|over|across) (?:his |her |their |the )?(?:first |last |previous |past )?(?P<n>' + _NUM + ') (?P<x>[a-z][a-z\\- ]*?)', t)
    if m and (m.groupdict().get('avg') is not None or 'average' in t[:m.start('m')] or 'average' in t):
        主 = _主(w, m.group('s'))
        w.已見人.add(主)
        n, M = (_字(w, m.group('n')), _字(w, m.group('m')))
        總 = _積(w, n, M)
        B.平均 = dict(主=主, 物=_物(m.group('x')), 個=n, 總=總, 單=_s(m.group('u') or ''))
        w.寫(f"短句：{主} 完成 {m.group('n')} 個 {_物(m.group('x'))}，平均 {m.group('m')} {m.group('u') or ''}：總量 = {m.group('n')} × {m.group('m')}（avg＝總量÷個數）")
        return True
    m = re.fullmatch(_SUBJ + ' (?:has|had) (?:already )?(?:spent|used|taken|walked|run|been) (?P<k>' + _NUM + ') (?P<u>[a-z]+)(?: (?:inside|in it|on it|in there|so far|on (?:this|the current) [a-z]+|in (?:this|the current) [a-z]+))', t)
    if m:
        主 = _主(w, m.group('s'))
        w.已見人.add(主)
        B.進行 = dict(主=主, 量=_字(w, m.group('k')), 單=_s(m.group('u')))
        w.寫(f"短句：{主} 進行中的這一份已花 {m.group('k')} {m.group('u')}（算第 N+1 份）")
        return True
    m = re.fullmatch(_SUBJ + ' (?:got|scored|earned|received|made|had) (?P<L>' + _NUM + '(?:, ' + _NUM + ')*,? and ' + _NUM + ')(?: points)? (?:in|on|for) (?:his |her |their |the )?(?:(?P<n>' + _NUM + ') )?(?P<x>[a-z][a-z\\- ]*?)', t)
    if m:
        主 = _主(w, m.group('s'))
        w.已見人.add(主)
        vals = re.findall(_NUM, m.group('L'))
        if m.group('n') and _n(m.group('n')) != len(vals):
            raise 拒('列出的分數個數和句中說的個數不同')
        總 = {}
        for x in vals:
            總 = 加(總, _字(w, x))
        B.列 = dict(主=主, 總=總, 個=len(vals), 物=_物(m.group('x')))
        w.寫(f"短句：{主} 的 {_物(m.group('x'))}：" + ' + '.join(vals) + f'（{len(vals)} 個）')
        return True
    return False

def 問平均(w, t):
    if not _平均開() or not hasattr(w, '帳'):
        return None
    B = w.帳
    tl = t.strip()
    m = re.fullmatch("How (?:much|many) (?:longer|more(?: (?P<u0>[a-z]+))?) can (?P<s>he|she|they|[A-Z][a-z]+) (?:spend|take|stay|walk|use)(?: [a-z ]+?)? if (?:he|she|they|[A-Z][a-z]+) wants? to (?:ensure|make sure|keep it so) (?:that )?(?:his|her|their|[A-Z][a-z]+'s) average (?:" + _不超 + ') (?P<L>' + _NUM + ') (?P<u>[a-z]+)(?: per (?P<x>[a-z][a-z\\- ]*?))?\\??', tl)
    if m:
        均, 進 = (getattr(B, '平均', None), getattr(B, '進行', None))
        if not 均 or not 進:
            return None
        主 = _主(w, m.group('s'))
        if 主 != 均['主'] or 主 != 進['主']:
            raise 拒('平均和進行中不是同一人')
        u = _s(m.group('u'))
        if not u == 均['單'] == 進['單']:
            raise 拒('平均、進行中、上限的單位不同')
        if m.group('x') and _頭(_物(m.group('x'))) != _頭(均['物']):
            raise 拒('每什麼的平均對不上')
        L = _字(w, m.group('L'))
        份 = 加(均['個'], 常(1))
        上 = _積(w, L, 份)
        w.寫(f"條件：(總量 + {_顯式(進['量'], w)} + x) ÷ ({_顯式(均['個'], w)} + 1) ≤ {m.group('L')} → {m.group('L')}×(個數+1) − 總量 − 進行中 − x ≥ 0（不等式＋取邊界：取最大）")
        return _不等式(加(加(上, 均['總'], -1), 進['量'], -1), 常(-1), '大')
    m = re.fullmatch('What (?:score|grade|mark|time) (?:does|do|will|would|must) (?P<s>he|she|they|[A-Z][a-z]+) need (?:to get |to score )?(?:on|in|for) (?:the|her|his|their) (?:next|last|final|fifth|sixth|seventh|fourth) [a-z]+ to (?:get|have|end up with|bring (?:his|her|their) average (?:up )?to|achieve|reach) (?:an average (?:score )?of )?(?P<L>' + _NUM + ')(?: [a-z]+)?\\??', tl)
    if m:
        均 = getattr(B, '平均', None)
        if not 均:
            return None
        L = _字(w, m.group('L'))
        上 = _積(w, L, 加(均['個'], 常(1)))
        w.寫(f"等式：(總量 + x) ÷ (個數 + 1) = {m.group('L')} → x = {m.group('L')}×(個數+1) − 總量")
        return 加(上, 均['總'], -1)
    m = re.fullmatch("What (?:is|was) (?:his|her|their|[A-Z][a-z]+'s) average(?: score| grade| mark)?\\??", tl)
    if m:
        列 = getattr(B, '列', None)
        if not 列:
            return None
        w.寫(f"所求：平均 = 總和 ÷ {列['個']}")
        return 乘(列['總'], Fraction(1, 列['個']))
    return None
_時單 = '(?:hours?|minutes?|seconds?|days?|weeks?|months?|years?|hrs?|mins?)'

def _時根(u):
    u = u.lower().rstrip('s')
    return {'hr': 'hour', 'min': 'minute'}.get(u, u)

def 讀速率(w, t):
    if not 五開('速率時段'):
        return False
    S = getattr(w, '速', None)
    t = t.strip().rstrip('.')
    if 六開('消耗持續') and re.fullmatch('(?:If )?' + _SUBJ + ' (?:only )?(?:spent|spends|spend|uses|used|use|eats|ate|eat) ' + _NUM + ' [a-z]+ (?:a|per|each|every) (?:day|week|month|year)', t):
        return False
    if re.search('\\b(?:gives?|gave|sends?|sent|hands?|handed|passes|passed|lends?|lent)\\b[^.]*\\bto (?:[A-Z][a-z]+|(?:his|her|their) [a-z]+)\\b', t):
        return False
    子 = [c for c in re.split(',? but |,? so |, and |; | and then ', t) if c]
    動 = False
    暫 = []
    for c in 子:
        有數 = bool(re.search('\\d', c))
        m = _率找(c)
        if m:
            S = _速率子句(w, S, c, m, 暫)
            if S is None:
                return False
            動 = True
            continue
        r = _速續段(w, S, c, 暫)
        if r is False:
            return False
        if r:
            動 = True
            continue
        if 有數:
            return False
    if not 動:
        return False
    if getattr(w, '速', None) is None:
        w.寫('【預設】容器起始量沒說，預設 0（empty）')
    w.速 = S
    for x in 暫:
        w.寫(x)
    return True

def _率找(c):
    表 = _說表()
    if getattr(_率找, '鍵', None) is not 表:
        _率找.鍵 = 表
        _率找.行 = [r['re'] for r in 表 if r['類'] == '讀' and r.get('序') == '速率子句']
    for p in _率找.行:
        m = p.search(c)
        if m:
            return m
    return None

def _速率子句(w, S, c, m, 暫):
    if S is None:
        S = dict(率=[], 總=None, 量={}, x=_單(m.group('rx').split()[-1]), u=_時根(m.group('ru')), 段=0)
    if _時根(m.group('ru')) != S['u'] or _單(m.group('rx').split()[-1]) != S['x']:
        return None
    n = _字(w, m.group('rn'))
    _前字 = re.findall('[a-z]+', c[:m.start()].lower())
    S.setdefault('動', _前字[-1] if _前字 else None)
    if 開('二二速率綁人') and '主' not in S:
        mo = re.match('(?:If |When )?([A-Z][a-z]+) ', c)
        if mo and mo.group(1).lower() not in _FN:
            S['主'] = mo.group(1).lower()
    _主新 = None
    mo5 = re.match('(?:(?:If|When|Then|Now|Later|Finally|After that),? )?([A-Z][a-z]+(?: [A-Z]\\w*)*|[Hh]e|[Ss]he|[Tt]hey)\\b ', c)
    if mo5 and (mo5.group(1).lower() in ('he', 'she', 'they') or mo5.group(1).split()[0].lower() not in _FN):
        _主新 = mo5.group(1).lower()
    _移動 = re.search('\\b(?:drove|drives?|driving|rode|rides?|riding|walked|walks?|walking|ran|runs?|running|biked|bikes?|cycled|cycles?|flew|flies|fly|swam|swims?|travell?ed|travels?|jogged|jogs?|sailed|sails?|hiked|hikes?|skated|skates?|went|goes|moved|moves?)\\b', c)
    _加源 = re.search('\\b(?:another|add|adds|added|also|second|other|extra|additional|both|together|more)\\b', c, re.I)
    _換手 = S['率'] and _主新 and S.get('末主') and 開('五二速率換手') and _移動 and (not _加源) and (_主新 == S['末主'] or (_主新 in ('he', 'she') and S['末主'] not in ('he', 'she', 'they')))
    if _主新 and _主新 not in ('he', 'she', 'they'):
        S['末主'] = _主新
    elif _主新 and (not S.get('末主')):
        S['末主'] = _主新
    if _換手:
        暫.append(f"短句：速率 {m.group('rn')} {S['x']}/{S['u']}（同一主詞換速率，取代前率）")
        S['率'] = [n]
    else:
        暫.append(f"短句：速率 {m.group('rn')} {S['x']}/{S['u']}" + ('（另一個來源，速率相加）' if S['率'] else ''))
        S['率'] = S['率'] + [n]
    m2 = re.search('(?:for|in) (?P<t>' + _NUM + ') (?P<tu>' + _時單 + ')|(?:took|takes|take) (?:[A-Z][a-z]+|him|her|them) (?P<t2>' + _NUM + ') (?P<tu2>' + _時單 + ')', c)
    if m2:
        tt, tu = (m2.group('t'), m2.group('tu')) if m2.group('t') else (m2.group('t2'), m2.group('tu2'))
        if _時根(tu) != S['u']:
            return None
        段 = _積(w, _字(w, tt), n)
        S['量'] = 加(S['量'], 段)
        S['段'] += 1
        暫.append(f"短句：時段 {S['段']}：{tt} {S['u']} × {m.group('rn')} = 這段的 {S['x']}")
    m3 = re.search('(?:which|that) (?:has|have|contains?|is) (?P<tot>' + _NUM + ') ' + re.escape(m.group('rx').split()[-1]), c)
    if m3:
        S['總'] = _字(w, m3.group('tot'))
        暫.append(f"短句：總量 {m3.group('tot')} {S['x']}")
    用 = [m.group('rn')] + ([m2.group('t') or m2.group('t2')] if m2 else []) + ([m3.group('tot')] if m3 else [])
    if sorted(re.findall('\\d+(?:\\.\\d+)?', c)) != sorted(用):
        return None
    return S

def _速續段(w, S, c, 暫):
    m = re.search('(?:for|after|in) (?:another |(?P<more>)?)(?P<t>' + _NUM + ') (?:more )?(?P<tu>' + _時單 + ')', c)
    if m and S is not None and S['率'] and re.fullmatch('(?:(?:he|she|they|it|[A-Z][a-z]+) [a-z]+ )?(?:for|after|in) (?:another )?' + _NUM + ' (?:more )?' + _時單 + '(?: .*)?', c):
        if _時根(m.group('tu')) != S['u'] or re.findall('\\d+(?:\\.\\d+)?', c) != [m.group('t')]:
            return False
        率和 = {}
        for r in S['率']:
            率和 = 加(率和, r)
        段 = _積(w, _字(w, m.group('t')), 率和)
        S['量'] = 加(S['量'], 段)
        S['段'] += 1
        暫.append(f"短句：時段 {S['段']}：{m.group('t')} {S['u']} × （" + ' + '.join((_顯式(r, w) for r in S['率'])) + f"）= 這段的 {S['x']}，接著前段累加")
        return True
    return None

def 問速率(w, t):
    S = getattr(w, '速', None)
    if not 五開('速率時段') or not S:
        return None
    tl = t.strip()
    if re.match('how (?:many|much|long|far)', tl, re.I) and re.search('\\b(?:how many|how long)\\b.*?\\b' + _時單 + '\\b|how long', tl, re.I) and (S['總'] is not None):
        率和 = {}
        for r in S['率']:
            率和 = 加(率和, r)
        w.寫(f"所求：時間 = 總量 ÷ 速率（{S['x']}/{S['u']}）")
        return ('商', S['總'], 率和)
    if re.match('how (?:much|many|far)\\b', tl, re.I) and S['量'] and (re.search('\\b(?:contain|hold|fill|capacity|far|travel|total|altogether|in all)\\b', tl, re.I) or re.search('\\b' + re.escape(S['x']), tl, re.I)):
        w.寫(f"所求：各時段的 {S['x']} 累加（full＝容量）")
        return S['量']
    return None
_期U = '(?P<u>hours?|minutes?|seconds?|days?|weeks?|months?|years?|nights?|hrs?|mins?)'

def _期根(u):
    u = _時根(u)
    return {'night': 'day'}.get(u, u)

def _期換(w, 從, 到):
    全 = (getattr(w, '十三全文', '') or '') + ' ' + (getattr(w, '問文', '') or '')
    return 單位換算.倍(從, 到, 題內=全, 根=_期根)

def _期數(s):
    return '1' if s.lower() in ('a', 'an', 'one') else s

def _期總(w, x, tl):
    S = getattr(w, '速', None)
    if S and S.get('總') is not None:
        return (S['總'], '總量')
    m = re.search('\\b(?:to|finish|complete|make|read|fix|harvest|fill|collect|earn|save|pick|plant|bake|sell|eat|drink) (?:all )?(?:the )?(?P<n>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+)', tl)
    if m and x and (_單(m['x']) == x):
        return (_字(w, m['n']), f"問句的 {m['n']} {x}")
    B = _帳(w)
    候 = [k for k in B.帳 if x and (_頭(k[1]) == x or k[1] == x or k[1].split(' of ')[0].split()[-1] == x)]
    if len(候) == 1:
        return (B.帳[候[0]], f'{候[0][0]} 的 {候[0][1]}')
    return None
_期停 = ('停',)

def 問期事件(w, t):
    if not _十四開('速率模擬'):
        return None
    return 問說法表(w, t, 先='期事件')

def _問期支(w, 名, g):
    tl = re.sub('^(?:then|so),? ', '', g['_句'], flags=re.I)
    S = getattr(w, '速', None)
    單 = S if S and len(S['率']) == 1 and (not S['量']) else None
    if 名 == '速末期':
        if 單 and _期根(g['u']) == 單['u']:
            總 = _期總(w, 單['x'], tl)
            if 總:
                w.寫(f"所求：（速率模擬）每 {單['u']} 一次事件、每次 {_顯式(單['率'][0], w)} {單['x']}；做到 {總[1]} 為止，最後一次只做剩下的量（不滿一期）")
                return ('末期', 總[0], 單['率'][0])
        return None
    if 名 == '速期數':
        if not 單:
            return None
        rest = g['rest']
        if g.get('u') and _期根(g['u']) != 單['u']:
            return _期停
        if not re.search('\\b(?:last|take|need|finish|complete|run out)\\b', rest):
            return _期停
        總 = _期總(w, 單['x'], tl)
        if not 總:
            return _期停
        if re.search('\\blast\\b|run out', rest):
            w.寫(f"所求：（速率模擬）{總[1]} 每 {單['u']} 用掉 {_顯式(單['率'][0], w)}，撐得過的整期數＝總量 ÷ 每期量 取下整")
            return ('下整商', 總[0], 單['率'][0])
        w.寫(f"所求：（速率模擬）每 {單['u']} 一次事件，做完 {總[1]} 要的期數＝總量 ÷ 每期量 取上整（最後一期不滿也算一期）")
        return ('上整商', 總[0], 單['率'][0])
    if 名 == '速每期':
        if not (getattr(w, '期長', None) and (not S)):
            return None
        D, u = w.期長
        if _期根(g['u']) != u or not g.get('x'):
            return _期停
        總 = _期總(w, _單(g['x'].split()[-1]), tl)
        if not 總:
            return _期停
        w.寫(f'所求：（速率模擬）每 {u} 總量相同 → 每 {u} ＝ {總[1]} ÷ 期數')
        return ('商', 總[0], D)
    if 名 == '速期內':
        if not 單:
            return None
        全 = getattr(w, '十三全文', '') or ''
        if re.search('\\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|weekends?|weekdays?)s?\\b', 全, re.I):
            return _期停
        if re.search('\\b(?:more|less|fewer|than|each|per|every|left|remain|remaining)\\b', g['mid']):
            return _期停
        x = g.get('x')
        if x and _單(x.split(' of ')[0].split()[-1]) != 單['x'] and (_單(x.split()[-1]) != 單['x']):
            return _期停
        倍 = _期換(w, g['u'], 單['u'])
        if 倍 is None:
            return _期停
        段 = None
        if 倍 != 1 and _十五開('每期時長'):
            全文 = getattr(w, '十三全文', '') or ''
            段 = re.search('\\b(?:every|each|per|a) ' + _期根(g['u']) + 's?\\b,?[^.?!]*?\\bfor (?P<d>an?|one|\\d+(?:\\.\\d+)?) (?P<du>' + _期U[6:-1] + ')', 全文, re.I) or re.search('\\bfor (?P<d>an?|one|\\d+(?:\\.\\d+)?) (?P<du>' + _期U[6:-1] + ') (?:every|each|per|a) ' + _期根(g['u']) + '\\b', 全文, re.I)
            if 段:
                段倍 = _期換(w, 段['du'], 單['u'])
                if 段倍 is None:
                    return _期停
                d段 = Fraction(1) if 段['d'].lower() in ('a', 'an', 'one') else Fraction(段['d'])
                w.寫(f"短句：（速率模擬）每 {_期根(g['u'])} 只做 {段['d']} {_期根(段['du'])} ＝ {d段 * 段倍} {單['u']}（每期的事件時長，不是整期）")
                倍 = d段 * 段倍
            elif _期換(w, g['u'], 'day') is not None and _期換(w, g['u'], 'day') >= 1 and (_期換(w, 單['u'], 'day') is not None) and (_期換(w, 單['u'], 'day') < 1):
                return _期停
        D = _字(w, _期數(g['d']))
        if 倍 != 1 and (not 段):
            w.寫(f"短句：1 {_期根(g['u'])} ＝ {倍} {單['u']}（單位換算）")
        if 倍 != 1:
            D = 乘(D, 倍)
        w.寫(f"所求：（速率模擬）每 {單['u']} 一次事件、每次 {_顯式(單['率'][0], w)} {單['x']}；{g['d']} {_期根(g['u'])} 共 {('×'.join([_期數(g['d']), str(倍)]) if 倍 != 1 else _期數(g['d']))} 次，累加")
        return ('積', D, 單['率'][0])
    return None
六族們 = ('問情態', '問動片', '問平分', '問差值', '問目標', '換算連結', '均分未知', '條件句', '子集分割', '合計回流', '生字四類', '容器名對帳', '動詞省略', '切句補空格', '錢同義', '句面正規', '問句人名', '消耗持續', '容量需幾個')
_六預設關 = set()

def 六開(x):
    if not (開('帳本') and 開(x) and (os.environ.get('英文讀解_六任', '1') != '0')):
        return False
    if x in _六預設關:
        return os.environ.get(f'英文讀解_{x}') == '1' or f'--要讀解_{x}' in sys.argv
    return True

def _推記(w, 種, 候=None, 選=None):
    w.推帳 = getattr(w, '推帳', []) + [dict(種類=種, 候選=候, 選=選)]

def _末字(w):
    return max((int(k[1:]) for k in w.字), default=0)

def 讀六(w, t):
    if not 開('帳本'):
        return False
    B = _帳(w)
    t0 = t.strip().rstrip('.')
    t0 = _轉美元符號(t0)
    if 六開('子集分割'):
        r = _讀分割(w, t0)
        if r:
            return True
    if 六開('合計回流'):
        m = re.fullmatch(_SUBJ + ' ' + _V + ' (?:a total of )?(?P<n>' + _NUM + ')(?: (?P<x>[a-z][a-z\\- ]*?))?(?: (?:in total|altogether|in all|total|combined))?', t0)
        if m and re.search('\\b(?:in total|altogether|in all|a total of|combined)\\b', t0):
            主 = _主(w, m.group('s'))
            L = _lem(m.group('v'))
            x = _物(m.group('x')) if m.group('x') else None
            篩 = [e for e in B.事 if e['主'] == 主 and (_同動(e['動'], L) or e['動'] == L) and (x is None or e['物'] == x or _頭(e['物']) == _頭(x))]
            if 篩 and any((not str(k).startswith('n') for e in 篩 for k in e['量'] if k != 1)):
                總 = {}
                for e in 篩:
                    總 = 加(總, e['量'])
                n = _字(w, m.group('n'))
                w.eqs.append(加(總, n, -1))
                w.寫(f"短句：（合計回流 L12）{主} {m.group('v')} 的量合計：" + ' + '.join((_顯式(e['量'], w) for e in 篩)) + f" = {m.group('n')}（個別量仍未知，只用合計）")
                return True
    if 六開('均分未知'):
        m = re.fullmatch(_SUBJ + ' [a-z]+ (?:all )?(?:(?:the|his|her|their) )?(?P<x>[a-z][a-z\\- ]*?) (?:evenly |equally )?(?:among|between|to) (?:some|several|a few|a group of) (?P<y>[a-z][a-z\\- ]*?)(?: evenly| equally)?', t0)
        if m:
            主 = _主(w, m.group('s'))
            x, y = (_物(m.group('x')), _物(m.group('y')))
            if _找帳(w, 主, x, 開新=False) is None:
                return False
            a = w.新('a')
            _狀(w, 主, y, 變(a), 0)
            B.均 = (主, x, y)
            w.寫(f'短句：{主} 把 {x} 平分給 {y}，{y} 人數未知 set {a}')
            return True
    if 六開('動詞省略'):
        m = re.fullmatch(_SUBJ + ' ' + _V + ' (?P<r1>(?:' + _NUM + '|some) [^,]+?),? and (?P<r2>(?:' + _NUM + '|some) [a-z ]+(?: to| from) [A-Za-z ]+)', t0)
        if m and m.group('v') not in ('has', 'have', 'had', 'is', 'are', 'was', 'were') and _動類(m.group('v'), m.group('prt') or ''):
            頭 = m.group('s') + ' ' + m.group('v') + (' ' + m.group('prt') if m.group('prt') else '')
            快 = (list(w.eqs), dict(B.帳), dict(B.初), set(B.毒), list(B.事), dict(w.字), w.n變, list(w.過程), B.末物, B.末主)
            if _帳子句(w, 頭 + ' ' + m.group('r1')) and _帳子句(w, 頭 + ' ' + m.group('r2')):
                w.寫(f'短句：（第二段省略了主詞和動詞，補回「{頭}」）')
                return True
            w.eqs, B.帳, B.初, B.毒, B.事, w.字, w.n變, w.過程, B.末物, B.末主 = 快
    if 六開('均分未知'):
        m = re.fullmatch(_SUBJ + ' (?:wants? to |wanted to |will |is going to )?[a-z]+ some (?P<x>[a-z][a-z\\- ]*?) (?:evenly |equally )?(?:among|between) (?P<n>' + _NUM + ') (?P<y>[a-z][a-z\\- ]*?)', t0)
        if m:
            主 = _主(w, m.group('s'))
            w.已見人.add(主)
            x, y = (_物(m.group('x')), _物(m.group('y')))
            a = w.新('a')
            _狀(w, 主, x, 變(a), 0)
            _狀(w, 主, y, _字(w, m.group('n')), 0)
            B.均 = (主, x, y)
            w.寫(f"短句：{主} 把 {x}（總量未知 {a}）平分給 {m.group('n')} {y}")
            return True
    if 六開('句面正規'):
        t1 = re.sub('\\b([a-z]+) ((?:' + _NUM + '|some)(?: of them| of (?:his|her|their|the) [a-z]+| [a-z]+)?) (away|back|out|up)\\b', '\\1 \\3 \\2', t0)
        t1 = re.sub('\\b(has|have|had) a total of ', '\\1 ', t1)
        t1 = re.sub(' (?:in|on) (?:it|them)$', '', t1)
        t1 = re.sub('(\\d+(?:\\.\\d+)? dollars?)((?: [a-z]+){1,3}?)(?= and |,|$)', lambda m: m.group(1) if re.search('ing\\b', m.group(2)) else m.group(0), t1)
        t1 = re.sub('\\b(has|have|had) (\\d+(?:\\.\\d+)? [a-z]+(?: [a-z]+)?) (?:coming|arriving|going) to .+$', '\\1 \\2', t1)
        if 六開('消耗持續') and t1 == t0:
            m = re.fullmatch('(?:If )?' + _SUBJ + ' (?:only )?(?:spent|spends|spend|uses|used|use|eats|ate|eat) (?P<n>' + _NUM + ') (?P<x>[a-z]+) (?:a|per|each|every) (?P<p>day|week|month|year)', t0)
            if m:
                主 = _主(w, m.group('s'))
                w.耗 = dict(主=主, 物=_物(m.group('x')), 率=_字(w, m.group('n')), 期=m.group('p'))
                w.寫(f"短句：{主} 每 {m.group('p')} 用掉 {m.group('n')} {_物(m.group('x'))}（消耗率）")
                return True
        if t1 != t0:
            快 = (list(w.eqs), dict(B.帳), dict(B.初), set(B.毒), list(B.事), dict(w.字), w.n變, list(w.過程), B.末物, B.末主)
            try:
                if 讀帳本(w, t1):
                    w.寫(f'短句：（句面正規：{t0} → {t1}）')
                    return True
            except 拒:
                pass
            w.eqs, B.帳, B.初, B.毒, B.事, w.字, w.n變, w.過程, B.末物, B.末主 = 快
    return False

def 三二子分割():
    return os.environ.get('讀英文三十二子分割') != '0'

def _讀分割(w, t):
    B = _帳(w)
    分 = getattr(w, '分', None)
    m = re.match('^Among (?:the |them, |those )?(?P<p>[a-z][a-z\\- ]*?),\\s*(?P<rest>.+)$', t)
    if m and 分 and (_物(m.group('p')) in 分['部']):
        p = _物(m.group('p'))
        分 = dict(全=分['部'][p], 部={}, 物=p, 主=分['主'], 用=None)
        w.分 = 分
        t = m.group('rest')
    段們 = [s for s in re.split(',? and (?=(?:the rest|another|\\d|[a-z]+ of|half|a third|a quarter))|, (?=(?:the rest|another|\\d|[a-z]+ of|half|exactly))|; ', t) if s]
    if 開('二二餘無逗'):
        段們 = [x for s in 段們 for x in re.split(' (?=the rest (?:are|were|is|was)\\b)', s) if x]
    讀 = []
    for 段 in 段們:
        段 = re.sub('^(?:If|and|exactly|another|while) ', '', 段.strip(), flags=re.I)
        段 = re.sub('^(?:exactly|another) ', '', 段)
        mm = re.fullmatch('(?:[Tt]he )?(?P<k>rest|remainder|remaining(?: [a-z]+)?|others?)(?: of (?:them|the [a-z]+))? (?:are|were|is|was)(?: about| made of| for)? (?P<a>[a-z][a-z\\- ]*?)', 段)
        if mm:
            讀.append(('餘', None, mm.group('a')))
            continue
        mm = re.fullmatch('(?P<n>' + _NUM + '|\\d+/\\d+|\\d+(?:\\.\\d+)?%|[Hh]alf|[Aa] (?:third|quarter|fifth)|[Oo]ne (?:third|quarter|fifth|half)) (?:of (?P<of>them|the [a-z][a-z\\- ]*?|those|the remainder|the rest|the remaining(?: [a-z]+)?) )?(?:are|were|is|was)(?: about| made of| for)? (?P<a>[a-z][a-z\\- ]*?)', 段)
        if not mm:
            return False
        讀.append(('份', mm, mm.group('a')))
    if not 讀:
        return False
    if 分 is None:
        if not B.帳 or not B.末物:
            return False
        k = (B.末主, B.末物)
        if k not in B.帳:
            return False
        分 = dict(全=B.帳[k], 部={}, 物=B.末物, 主=B.末主, 用=None)
        of們 = {_物(mm.group('of')) for 型, mm, _ in 讀 if 型 == '份' and mm.group('of') and mm.group('of').startswith('the ')}
        if _十四開('二分屬性') and len(of們) == 1:
            of = next(iter(of們))
            同 = [kk for kk in B.帳 if kk[0] == B.末主 and _頭(kk[1]) == of and (kk[1] != of)]
            if len(同) > 1 and (B.末主, of) not in B.帳:
                全 = {}
                for kk in 同:
                    全 = 加(全, B.帳[kk])
                分 = dict(全=全, 部={}, 物=of, 主=B.末主, 用=None)
                w.寫(f'短句：（子集分割）整體 {of} ＝ {B.末主} 的 ' + '＋'.join((kk[1] for kk in 同)))
        elif 開('二三them同頭') and (not of們) and any((型 == '份' and mm.group('of') in ('them', 'those') for 型, mm, _ in 讀)):
            頭 = _頭(B.末物)
            同 = [kk for kk in B.帳 if kk[0] == B.末主 and _頭(kk[1]) == 頭 and (kk[1] != 頭)]
            if len(同) > 1 and (B.末主, 頭) not in B.帳:
                全 = {}
                for kk in 同:
                    全 = 加(全, B.帳[kk])
                分 = dict(全=全, 部={}, 物=頭, 主=B.末主, 用=None)
                w.寫(f'短句：（子集分割）them＝整體 {頭} ＝ {B.末主} 的 ' + '＋'.join((kk[1] for kk in 同)))
    for 型, mm, a in 讀:
        a = _物(a)
        if re.search('\\b(?:than|times|more|fewer|less|each|per)\\b', a):
            return False
        if 型 == '份' and mm.group('of') and (not re.fullmatch('them|those|the (?:remainder|rest|remaining(?: [a-z]+)?)', mm.group('of'))):
            of = _物(mm.group('of'))
            if _頭(of) != _頭(分['物']) and (not _是下位(_頭(分['物']), _頭(of))):
                return False
            if of != 分['物'] and of not in 分['部'] and (of.split()[0] in 分['部']) and 三二子分割():
                return False
    if getattr(w, '分', None) is None:
        w.分 = 分
    已 = {}
    for x in 分['部'].values():
        已 = 加(已, x)
    for 型, mm, a in 讀:
        a = _物(a)
        if 型 == '餘':
            式 = 加(分['全'], 已, -1)
            w.寫(f"短句：（子集分割）其餘 {a} = 整體 {分['物']} − 已分出的部分")
        else:
            n = mm.group('n').lower()
            基 = 加(分['全'], 已, -1) if mm.group('of') and re.search('remainder|rest|remaining', mm.group('of')) else 分['全']
            子基 = _物(mm.group('of')) if mm.group('of') and mm.group('of').startswith('the ') and 三二子分割() else None
            if 子基 and 子基 != 分['物'] and (子基 in 分['部']):
                基 = 分['部'][子基]
                分.setdefault('父', {})[a] = 子基
            分數 = {'half': Fraction(1, 2), 'a third': Fraction(1, 3), 'a quarter': Fraction(1, 4), 'a fifth': Fraction(1, 5), 'one third': Fraction(1, 3), 'one quarter': Fraction(1, 4), 'one fifth': Fraction(1, 5), 'one half': Fraction(1, 2)}.get(n)
            if 分數 is None and '/' in n:
                分數 = Fraction(n)
            if 分數 is None and n.endswith('%'):
                分數 = Fraction(n[:-1]) / 100
            if 分數 is not None:
                式 = _積(w, _字(w, 分數), 基)
                w.寫(f'短句：（子集分割）{a} = {n} × ' + (f"部分 {分['父'][a]}" if a in 分.get('父', {}) else f"{('剩下的' if 基 is not 分['全'] else '整體')} {分['物']}"))
            else:
                式 = _字(w, n)
                w.寫(f'短句：（子集分割）{a} = {n}')
        分['部'][a] = 式
        if a not in 分.get('父', {}):
            已 = 加(已, 式)
        if _十四開('二分屬性') and 分.get('主') and _二分對(a) and (' ' not in 分['物']):
            kk = (分['主'], f"{a} {分['物']}")
            if kk in B.帳:
                w.eqs.append(加(B.帳[kk], 式, -1))
                w.寫(f"短句：（二分屬性）{分['主']} 現在的 {kk[1]} ＝ 子集 {a}")
            else:
                v = w.新('s')
                w.eqs.append(加(變(v), 式, -1))
                B.帳[kk] = 變(v)
                B.初[kk] = 變(v)
                w.寫(f"短句：（二分屬性）{分['主']} 有 {kk[1]}：{v} ＝ 子集 {a}")
    return True

def _二分表():
    鍵 = '--不要讀解_二分人物' in sys.argv
    if getattr(_二分表, '快鍵', None) != 鍵:
        _二分表.快鍵 = 鍵
        if hasattr(_二分表, '快'):
            del _二分表.快
    if not hasattr(_二分表, '快'):
        import json
        try:
            d = json.load(open(os.path.join(_HERE, '知識庫', '二分屬性.json'), encoding='utf-8'))
            預們 = {}
            try:
                from 常識 import 常識預設 as _D
                for 條 in (_D._資料().get('預設') or {}).values():
                    for x in 條.get('二分值') or ():
                        預們[x['值']] = set(x.get('情境') or [])
            except Exception:
                pass
            _二分表.快 = []
            for x in d['屬性']:
                if x.get('開關') and f"--不要讀解_{x['開關']}" in sys.argv:
                    continue
                值們 = [set(v) for v in x['值']]
                預 = next((v for 邊 in 值們 for v in sorted(邊) if v in 預們), None)
                _二分表.快.append((值們, 預, 預們.get(預, set())))
        except Exception:
            _二分表.快 = []
    return _二分表.快

def _二分對(a):
    for 值們, 預, 情 in _二分表():
        for i in (0, 1):
            if a in 值們[i]:
                return (值們[i], 值們[1 - i], 預, 情)
    return None

def 問二分補集(w, q):
    分 = getattr(w, '分', None)
    if not _十四開('二分屬性') or not 分 or (not 分.get('部')):
        return None
    tl = q.lower()
    if re.search('\\b(?:more|fewer|less|than|percent|percentage|difference|each|per)\\b', tl):
        return None
    物 = 分['物']
    m = [x for x in re.finditer('\\b([a-z][a-z\\-]*) (?:' + re.escape(_頭(物)) + '|' + re.escape(物) + ')(?:s|es)?\\b', tl)]
    if len(m) != 1:
        return None
    a = m[0].group(1)
    對 = _二分對(a)
    if not 對 or any((p in 對[0] for p in 分['部'])):
        return None
    另 = [p for p in 分['部'] if p in 對[1]]
    if len(另) != 1 or len(分['部']) != 1:
        return None
    if 對[2] in 對[0]:
        動 = {_lem(x) for x in re.findall('[a-z]+', tl)}
        if not 對[3] or 動 & 對[3]:
            w.寫(f"【預設】{物} 沒說的部分預設是 {對[2]}（常識：知識庫 二分屬性，情境 {'／'.join(sorted(動 & 對[3])) or '任何'}）")
    w.寫(f'所求：（二分屬性）{a} {物} ＝ 整體 {物} − {另[0]}（{a}／{另[0]} 只有兩個值，補集）')
    return 加(分['全'], 分['部'][另[0]], -1)

def 三三部分():
    return os.environ.get('讀英文三十三部分') not in ('0', 'false', 'False')

def 問分割部分(w, q):
    分 = getattr(w, '分', None)
    if not _十四開('分割部分') or not 分 or (not 分.get('部')):
        return None
    tl = q.lower().strip()
    if re.search('\\b(?:more|fewer|less|than|percent|percentage|difference|each|per|times)\\b', tl):
        return None
    物 = 分['物']
    頭 = _頭(物)
    for P in sorted(set((分.get('父') or {}).values())):
        子 = [a for a, p in 分['父'].items() if p == P]
        if re.search(f'\\b{re.escape(P)}(?:s|es)?\\b', tl) and re.search('\\b(?:left(?: over)?|remain(?:ing|s|ed)?)\\b', tl):
            import 英文讀解_六三 as _六三
            import 事件框架 as _框

            def 出(a):
                v = a.split()[0]
                return _動類(v, '') in ('-', '離') or _六三.被動方向(_六三.查概念(_lem(v), {}) or _框.動詞概念(_lem(v))[0]) == '-'
            if not all((出(a) for a in 子)):
                raise 拒(f"子集分割：{P} 再分割的部分（{'、'.join(子)}）讀不出是不是移出")
            w.寫(f"所求：（子集分割）{P} − {'、'.join(子)}（{P} 再分割出的移出部分）")
            r = dict(分['部'][P])
            for a in 子:
                r = 加(r, 分['部'][a], -1)
            return r
    m = [x for x in re.finditer('\\b([a-z][a-z\\-]*) (?:' + re.escape(頭) + ')(?:s|es)?\\b', tl) if x.group(1) in 分['部'] or (三三部分() and f'{x.group(1)} {頭}' in 分['部'])]
    if len(m) == 1 and len(分['部']) >= 1:
        a = m[0].group(1) if m[0].group(1) in 分['部'] else f'{m[0].group(1)} {頭}'
        if 三三部分() and _帳(w).帳.get((分['主'], 物), 分['全']) != 分['全']:
            e = 拒(f'子集分割：問部分 {a}，分割後 {物} 帳又有事件（沒分到部分）')
            e.硬 = True
            raise e
        w.寫(f'所求：（子集分割）{a} 這一部分（問句「{a}」）')
        return 分['部'][a]
    if 開('二二問部分名'):
        mq = re.match('how many ([a-z]+) (?:are|were|is|was) (?:there )?(?:on|in|at) ', tl)
        if mq and _單(mq.group(1)) in 分['部']:
            a = _單(mq.group(1))
            w.寫(f'所求：（子集分割）{a} 這一部分（問句只說部分名「{mq.group(1)}」）')
            return 分['部'][a]
    if not re.search('\\b(?:left(?: over)?|remain(?:ing|s)?|will (?:\\w+ )?have|would (?:\\w+ )?have)\\b', tl):
        return None
    出 = []
    for p in 分['部']:
        v = re.match('([a-z]+)(?: (away|out|off))?', p)
        if not v:
            return None
        if _動類(v.group(1), v.group(2) or '') not in ('-', '離') and (not (開('二三取出') and _lem(v.group(1)) == 'take' and (v.group(2) in ('out', 'away')))):
            return None
        出.append(p)
    w.寫(f"所求：（子集分割）{'、'.join(出)} 是被動句的移出事件（查詞表：失／離場動詞）→ 剩下＝整體 {物} − 這些部分")
    r = dict(分['全'])
    for p in 出:
        r = 加(r, 分['部'][p], -1)
    return r

def 問平分餘(w, q):
    if not _十四開('平分餘'):
        return None
    B = _帳(w)
    均 = getattr(B, '均', None)
    if not isinstance(均, tuple) or len(均) != 3:
        return None
    主, x, y = 均
    tl = q.lower()
    m = re.fullmatch('how many(?: (?P<x>[a-z][a-z\\- ]*?))? (?:are|were|is|was|would|will|does|did|do|can|could)\\b.*\\b(?:left(?: over)?|remain(?:ing|s)?)\\b(?: over)?\\??', tl.strip())
    if not m or re.search('\\b(?:each|every|per|more|than)\\b', tl):
        return None
    if m['x'] and _頭(_物(m['x'])) not in (_頭(x), x.split(' of ')[0].split()[-1]):
        return None
    if (主, x) not in B.帳 or (主, y) not in B.帳 or any((e['主'] == 主 and e['物'] == x for e in B.事)):
        return None
    try:
        from 常識 import 集合 as _S
        可 = _S.屬性(_頭(x), '可分').get('值')
    except Exception:
        可 = None
    if 可 == '是':
        return None
    w.寫(f"所求：（平分餘）{x} 平分給 {y}，每份只能整數（{x} {('不可分' if 可 == '否' else '【推測】查不到可不可分，當可數物')}）→ 剩下＝總 − 每份×份數")
    return ('餘', B.帳[主, x], B.帳[主, y])

def 問容器合計(w, q):
    if not _十四開('容器合計'):
        return None
    B = _帳(w)
    tl = q.strip()
    m = re.fullmatch('[Hh]ow many (?P<x>[a-z][a-z\\- ]*?) (?:does|did|do|will|would) (?P<s>[A-Za-z]+) have (?:in all|altogether|in total|total)\\??', tl)
    if not m or not B.率 or getattr(B, '均', None):
        return None
    x = _物(m['x'])
    try:
        主 = _主(w, m['s'])
    except 拒:
        return None
    候 = []
    for (rx, a), r in B.率.items():
        if rx != x and _頭(rx) != _頭(x):
            continue
        for k in B.帳:
            if k[0] == 主 and (k[1] == a or k[1] == f'{a} of {rx}' or k[1] == f'{a} of {x}'):
                候.append((k, r, a, rx))
    if len(候) != 1:
        return None
    k, r, a, rx = 候[0]
    散 = B.帳.get((主, x)) or B.帳.get((主, rx))
    w.寫(f'所求：（容器合計）{主} 的 {x} ＝ {k[1]} 數 × 每 {a} 的 {x} ＋ 散裝的 {x}' + ('' if 散 else '（沒有散裝，0）'))
    return ('和', ('積', B.帳[k], r), 散 or {})

def _問分割(w, tl):
    分 = getattr(w, '分', None)
    if not 分 or not 六開('子集分割'):
        return None
    if re.search('\\b(?:more|fewer|less|than|percent|percentage|difference)\\b', tl):
        return None
    命 = [p for p in 分['部'] if re.search('\\b' + re.escape(p) + 's?\\b', tl)]
    if len(命) != 1:
        return None
    if 開('六二非部分') and re.search('\\bnot (?:a |an |the )?' + re.escape(命[0]) + 's?\\b', tl):
        w.寫(f"所求：（子集分割）不是 {命[0]} 的＝整體 {分['物']} − {命[0]}（補集）")
        return 加(分['全'], 分['部'][命[0]], -1)
    w.寫(f'所求：（子集分割）{命[0]} 這一部分')
    return 分['部'][命[0]]

def _兩方(w, s, 另x=None):
    B = w.帳
    s = re.sub('^(?:the )?(?:number|amount) of ', '', s.strip().lower())
    s = re.sub('^the ', '', s)
    m = re.fullmatch("(?P<p>[a-z]+)(?:'s|') (?P<x>[a-z][a-z\\- ]*)", s) or re.fullmatch("(?P<p>your|my|our|his|her|their) (?:(?P<q>[a-z]+)'s )?(?P<x>[a-z][a-z\\- ]*)", s)
    if m:
        p = m.group('p')
        if m.groupdict().get('q'):
            p = m.group('q')
        elif p in ('your',):
            p = 'you'
        elif p in ('my',):
            p = 'i'
        elif p in ('our',):
            p = 'we'
        elif p in ('his', 'her', 'their'):
            p = _主(w, {'his': 'he', 'her': 'she', 'their': 'they'}[p])
        x = _物(m.group('x'))
        return (_取帳(w, p, x), x)
    m = re.fullmatch('(?P<s>he|she|they|i|you|we|[a-z]+) (?P<v>has|have|had)(?: (?P<now>now|left))?', s)
    if m and 另x:
        return (_取帳(w, _主(w, m.group('s')), 另x), 另x)
    m = re.fullmatch('(?P<x>[a-z][a-z\\- ]*?) (?:that |which )?(?P<s>he|she|they|i|you|we|[a-z]+) (?P<v>[a-z]+)(?: (?P<now>now|left|at first|in the beginning))?', s)
    if m:
        主 = _主(w, m.group('s'))
        x = _物(m.group('x'))
        if m.group('v') in ('has', 'have', 'had'):
            return (_取帳(w, 主, x, 末=m.group('now') != 'at first'), x)
        r = _動和(w, 主, _lem(m.group('v')), x)
        return (r, x) if r is not None else None
    m = re.fullmatch('(?P<s>he|she|they|i|you|we|[a-z]+) (?P<v>has|have|had)(?: (?P<now>now|left))?', s)
    if m and 另x:
        return (_取帳(w, _主(w, m.group('s')), 另x), 另x)
    return None

def 問六(w, t):
    if not hasattr(w, '帳'):
        return None
    B = w.帳
    tl = t.strip()
    tl = _轉美元符號(tl)
    tl = tl[0].lower() + tl[1:]
    tl = re.sub('\\s+\\?$', '?', tl)
    tl = re.sub(', If ', ', if ', tl)
    r = _問分割(w, tl)
    if r is not None:
        return r
    耗 = getattr(w, '耗', None)
    if 六開('消耗持續') and 耗:
        m = re.fullmatch('how (?:long|many (?:days|weeks|months|years)) (?:would|will|could|can|does|did) (?:the |his |her |their )?(?P<x>[a-z]+) last(?: (?:him|her|them|[a-z]+))?\\??', tl)
        if m:
            x = _物(m.group('x'))
            if x == 耗['物'] or (x == 'dollar' and 耗['物'] in ('dollar',)):
                k = _找帳(w, 耗['主'], x, 開新=False)
                if k is not None:
                    w.寫(f"【推測：持續多久】所求：最大的 t 使 {耗['主']} 的 {x} 總量 − 每 {耗['期']} 用掉的量 × t ≥ 0（不等式＋取邊界；假設沒有其他收入）")
                    整期 = _十四開('速率模擬') and tl.startswith('how many')
                    if 整期:
                        w.寫('短句：（速率模擬）每期一次事件，問幾期 → 只算撐得過的整期')
                    return _不等式(B.帳[k], 乘(耗['率'], -1), '大', 整=整期)
    if 六開('容量需幾個'):
        m = re.fullmatch('how many (?P<y>[a-z][a-z\\- ]*?) (?:will|would|does|do|did|should|must) (?P<s>he|she|they|i|we|you|[A-Z][a-z]+) need(?: to [a-z]+(?: [a-z]+)?)?\\??', tl)
        if m:
            y = _物(m.group('y'))
            率們 = [(k, e) for k, e in B.率.items() if _頭(k[1]) == _頭(y)]
            if len(率們) == 1:
                (rx, ry), e = 率們[0]
                主 = _主(w, m.group('s'))
                k = _找帳(w, 主, rx, 開新=False)
                if k is not None:
                    w.寫(f'所求：最小的整數 t 使 每 {y} 裝 {rx} 數 × t − {主} 的 {rx} ≥ 0（不等式＋取邊界）')
                    return _不等式(乘(B.帳[k], -1), e, '小', 整=True)
    if 六開('問句人名') and (not getattr(w, '_換名', False)):
        名 = [x for x in re.findall('\\b([A-Z][a-z]+)\\b', t)[1:] if x.lower() not in _FN and x.lower() not in w.已見人 and (x.lower() not in ('how', 'what', 'if'))]
        ms = re.search('^how (?:many|much) [a-z][a-z\\- ]*? ([a-z]+) (?:would|will|could|can) (?:still )?have\\?$', tl)
        if not 名 and ms and (ms.group(1) not in w.已見人) and (ms.group(1) not in _FN) and (ms.group(1) not in _STOP):
            名 = [ms.group(1)]
        人 = sorted({k[0] for k in B.帳 if not k[0].startswith('@') and k[0] not in ('they', 'i', 'you', 'we')})
        if len(名) == 1 and len(人) == 1:
            w._換名 = True
            try:
                r = _試問(w, re.sub('\\b' + 名[0] + '\\b', 人[0][0].upper() + 人[0][1:], t))
            finally:
                w._換名 = False
            if r is not None:
                w.寫(f'【推測】問句的 {名[0]} 前文沒出現，帳上只有 {人[0]} 一個人 → 換成 {人[0]}')
                return r
    if 六開('問情態'):
        t2 = re.sub('^(how (?:many|much)(?: [a-z][a-z\\- ]*?)?) ((?:he|she|they|i|we|you|[A-Z][a-z]+)) (?:would|could|can|should|will|might) (?:still )?have\\??$', '\\1 does \\2 have?', tl)
        t2 = re.sub('\\b(?:would|could|can|should|will|might|must) (he|she|they|it|i|we|you|[A-Z][a-z]+|[a-z]+) (?:still |now |then )?(have|has)\\b', 'does \\1 have', t2)
        t2 = re.sub('\\b(are|were|is|was) still there\\b', '\\1 there', t2)
        t2 = re.sub('\\b(are|were|is|was) (?:still |now )?(left )?there\\b', '\\1 there', t2)
        if t2 != tl:
            r = 問帳本(w, t2[0].upper() + t2[1:])
            if r is not None:
                w.寫(f'短句：（問句情態助動詞改寫）{t2}')
                return r
    if 六開('問平分'):
        m = re.fullmatch('how (?:many|much)(?: (?P<x>[a-z][a-z\\- ]*?))? (?:would|will|did|does|do|can|should) (?:each|every) (?P<a>[a-z][a-z\\- ]*?) (?P<v>[a-z]+)\\??', tl)
        if m and m.group('v') not in ('get', 'receive', 'obtain', 'have', 'has', 'contain', 'hold', 'gets', 'receives'):
            r = 問每份(w, f"How many{(' ' + m.group('x') if m.group('x') else '')} would each {m.group('a')} get?")
            if r is not None:
                w.寫(f"短句：（each {m.group('a')} {m.group('v')}＝每份分到）")
                return r
    if 六開('均分未知') and getattr(B, '均', None):
        m = re.fullmatch('how many (?P<y>[a-z][a-z\\- ]*?) (?:were|are|did [a-z]+ have|does [a-z]+ have)(?: there)?,? if each (?:of (?:his|her|their|the) )?(?P<y2>[a-z][a-z\\- ]*?) (?:gets?|got|receives?|received|will get|gets) (?P<n>' + _NUM + ')(?: (?P<x>[a-z][a-z\\- ]*?))?\\??', tl)
        主, x, y = B.均
        if m and _頭(_物(m.group('y'))) == _頭(y) and (_頭(_物(m.group('y2'))) == _頭(y)) and (not m.group('x') or _頭(_物(m.group('x'))) == _頭(x)):
            n = _字(w, m.group('n'))
            每 = _積(w, n, B.帳[主, y])
            w.eqs.append(加(B.帳[_找帳(w, 主, x)], 每, -1))
            w.寫(f"等式：{主} 的 {x} = 每 {y} {m.group('n')} × {y} 人數")
            return B.帳[主, y]
    if 六開('問差值'):
        m = re.fullmatch("what(?:'s| is| was) the difference (?:of|between) (?P<a>.+?) and (?P<b>.+?)\\??", tl)
        if m:
            pa = _兩方(w, m.group('a'))
            pb = _兩方(w, m.group('b'), pa[1] if pa else None)
            if pa is None and pb is not None:
                pa = _兩方(w, m.group('a'), pb[1])
            if pa and pb:
                w.寫(f'所求：差值 |{pa[1]} − {pb[1]}|（difference 取大減小）')
                return ('差絕', pa[0], pb[0])
    if 六開('問目標'):
        m = re.fullmatch('how (?:many|much)(?: more)? (?P<x>[a-z][a-z\\- ]*?) (?:does|do|did|will|would) (?P<s>he|she|they|i|you|we|[A-Z][a-z]+) (?:need|have|want) to (?P<v>[a-z]+)(?: (?P<prt>away|up|out|back))?(?: (?:so that|so) (?:he|she|they|i|you|we|[A-Z][a-z]+) (?:will |would |can )?(?:have|has|end up with)| (?:in order )?to (?:have|get|reach|end up with)) (?P<n>' + _NUM + ')(?: (?P<x2>[a-z][a-z\\- ]*?))?(?: left| in (?:his|her|their|the) [a-z]+| in total| altogether)?\\??', tl)
        if m:
            主 = _主(w, m.group('s'))
            x = _物(m.group('x'))
            類 = _動類(m.group('v'), m.group('prt') or '')
            if 類 in ('+', '-', '到', '離') and (not m.group('x2') or _頭(_物(m.group('x2'))) == _頭(x)) and _找帳(w, 主, x, 開新=False):
                a = w.新('a')
                _事件(w, 主, x, m.group('v') + (' ' + m.group('prt') if m.group('prt') else ''), 變(a), 類)
                _狀(w, 主, x, _字(w, m.group('n')), 0, 現=True)
                w.寫(f"所求：目標（{主} {m.group('v')} a 之後 {x} = {m.group('n')}）→ 求 {a}")
                return 變(a)
    if 六開('問動片'):
        mt = re.fullmatch("what(?: is|'s| was) the total (?:number|amount) of (?P<x>[a-z][a-z\\- ]*?) (?:that )?(?P<s>he|she|they|i|you|we|[A-Z][a-z]+|the [a-z]+|[a-z]+) (?P<v>[a-z]+ed|[a-z]+)(?: (?P<prt>up|away|out|in|off|down))?\\??", tl)
        if mt and mt.group('v') not in ('has', 'have', 'had', 'is', 'are', 'was', 'were'):
            tl2 = f"how many {mt.group('x')} did {mt.group('s')} {_lem(mt.group('v'))}{(' ' + mt.group('prt') if mt.group('prt') else '')} in all?"
            r = 問帳本(w, tl2[0].upper() + tl2[1:])
            if r is not None:
                w.寫(f'短句：（total number of 改寫）{tl2}')
                return r
        m = re.fullmatch('how (?:many|much)(?: (?P<x>[a-z][a-z\\- ]*?))? (?:did|does|do|will|would) ' + _SUBJ + " (?P<v>[a-z]+)(?P<tail>(?: [a-z']+){1,4})\\??", tl)
        if m and m.group('v') not in ('have', 'has') and (not re.search('\\b(?:than|more|fewer|less|each|per|left|if|times|before|after|than|over|when|so|to have|need)\\b', m.group('tail'))) and (not (十開('比較問不加總') and (re.search('\\bcompared\\b|\\bversus\\b|\\bvs\\b', m.group('tail')) or re.match('(?:more|fewer|less)\\b', m.group('x') or '')))):
            主 = _主(w, m.group('s'))
            x = _物(m.group('x')) if m.group('x') else None
            L = _lem(m.group('v'))
            篩 = [e for e in B.事 if e['主'] == 主 and (_同動(e['動'], L) or e['動'] == L) and (x is None or e['物'] == x or _頭(e['物']) == _頭(x))]
            if 篩 and x and (' ' in x) and 開('三一修飾篩'):
                修 = set(x.split()[:-1]) - {'total', 'more', 'many', 'extra', 'additional', 'whole', 'entire', 'all', 'of', 'number', 'amount'}
                篩 = [e for e in 篩 if 修 <= set(str(e['物']).split())]
                if not 篩:
                    raise 拒(f'問句的 {x} 修飾語對不上任何事件')
            if 篩 and _四六開('四六尾巴限定'):
                尾 = m.group('tail').strip()
                if len(篩) > 1 and re.search('\\b(?:in|on|during|for) the (?:first|second|third|fourth|fifth|last|final|next|other) [a-z]+\\b', 尾) or re.search('\\b(?:next (?:week|month|year|day|time|game|round)|tomorrow)\\b', 尾):
                    raise 拒(f'問句尾巴「{尾}」是挑時段／段次，不是修飾，不能整個加總')
            if 篩:
                import 英文讀解_A1七五 as _A75
                篩, _挑說 = _A75.挑項(w, 篩, m.group('tail'))
                if _挑說:
                    w.寫(_挑說)
                總 = {}
                for e in 篩:
                    總 = 加(總, e['量'])
                w.寫(f"所求：動詞加總（{主}；{L}；問句尾巴「{m.group('tail').strip()}」只當修飾）：" + ' + '.join((_顯式(e['量'], w) for e in 篩)))
                return 總
        m = re.fullmatch('how many(?: more)?(?: (?P<x>[a-z][a-z\\- ]*?))? (?P<v>[a-z]+ed|flew|came|went|ran|swam|left|got|took|gave|ate|fell|grew|sold|bought|found|caught|threw|drove|rode)(?: (?:up|away|out|off|down|in|back))?(?: (?:to|into|in|on|onto|at|from|off) (?:the |a )?[a-z ]+)?\\??', tl)
        if m:
            L = _lem(m.group('v'))
            x = _物(m.group('x')) if m.group('x') else None
            篩 = [e for e in B.事 if (_同動(e['動'], L) or e['動'] == L) and (x is None or e['物'] == x or _頭(e['物']) == _頭(x))]
            if 篩 and len({e['主'] for e in 篩}) == 1:
                總 = {}
                for e in 篩:
                    總 = 加(總, e['量'])
                w.寫(f"所求：{篩[0]['主']} {L} 的量（問句沒說主詞，帳上只有它做這個動詞）")
                return 總
        r = _二二被動問(w, B, tl)
        if r is not None:
            return r
    if 六開('換算連結'):
        m = re.fullmatch('how much(?: money)? did (?P<s>he|she|they|[A-Z][a-z]+|[a-z]+) (?:pay|spend) (?:for|on) (?:all )?(?:of )?(?:the |his |her |their )?(?:(?P<n>' + _NUM + ') )?(?P<x>[a-z][a-z\\- ]*?)\\??', tl) or re.fullmatch('what (?:was|is) the total (?:amount|cost|price) (?P<s>he|she|they|[A-Z][a-z]+) (?:paid|spent) (?:for|on) (?:the |all )?(?:(?P<n>' + _NUM + ') )?(?P<x>[a-z][a-z\\- ]*?)\\??', tl)
        if m:
            主 = _主(w, m.group('s'))
            x = _物(m.group('x'))
            率們 = [(k, e) for k, e in B.率.items() if _頭(k[1]) == _頭(x) and k[0] in ('cent', 'dollar', 'euro', 'pound')]
            件 = _換件(w, 主, x)
            if len(率們) == 1 and 件 is not None:
                w.寫(f'所求：{x} 件數 × 每件 {率們[0][0][0]}')
                return _積(w, 率們[0][1], 件)
    return None

def _二二被動問(w, B, tl):
    if os.environ.get('讀英文二十二未知事件') == '0':
        return None
    m = re.fullmatch("how (?:many|much)(?: (?P<x>[a-z][a-z\\- ]*?))? (?:were|was|had been|have been|has been|are|is) (?P<v>[a-z]+)(?P<tail>(?: [a-z']+){0,5})\\??", tl)
    if not m or _lem(m.group('v')) == m.group('v'):
        return None
    L = _lem(m.group('v'))
    x = _物(m.group('x')) if m.group('x') else None
    篩 = [e for e in B.事 if (_同動(e['動'], L) or e['動'] == L) and (x is None or e['物'] == x or _頭(e['物']) == _頭(x))]
    if not 篩 or len({e['主'] for e in 篩}) != 1:
        return None
    尾 = re.sub('\\s*\\b(?:(?:from|off|out of|in|on|at) the [a-z]+|in all|altogether|in total|so far)$', '', m.group('tail')).strip()
    說 = '全部相加'
    if 尾:
        import 規則語言 as _規語
        mt = re.fullmatch('(?:by|at|in|during|before) (?:the )?(?P<t>[a-z]+(?: [a-z]+)?)', 尾)
        if mt and any((e.get('時詞') == mt.group('t') for e in 篩)):
            篩, 說 = ([e for e in 篩 if e.get('時詞') == mt.group('t')], f"只挑時段 {mt.group('t')} 那筆")
        elif re.fullmatch(f"(?:{_規語.編譯('起點')}|first|in the first place)", 尾):
            篩, 說 = (篩[:1], '起點／first → 第一筆')
        else:
            return None
    總 = {}
    for e in 篩:
        總 = 加(總, e['量'])
    w.寫(f"所求：被動問 {篩[0]['主']} 的 {L}（{說}）：" + ' + '.join((_顯式(e['量'], w) for e in 篩)))
    return 總

def _換件(w, 主, x):
    B = w.帳
    k = _找帳(w, 主, x, 開新=False)
    if k is not None and k not in B.毒:
        return B.帳[k]
    總 = None
    for e in B.事:
        if e['主'] == 主 and (e['物'] == x or _頭(e['物']) == _頭(x)):
            總 = 加(總 or {}, e['量'])
    return 總

def _換率量(w, 主, L, x):
    B = w.帳
    for (rx, ra), e in B.率.items():
        if _頭(x) != _頭(rx):
            continue
        修 = x[:-len(_頭(x))].strip()
        if 修 and (not ra.startswith(修 + ' ')):
            continue
        件 = _動和(w, 主, L, ra)
        if 件 is not None and len(e) == 1:
            w.寫(f'短句：（換算連結）{主} {L} 的 {x} = {ra} 件數 × 每 {ra} {rx}')
            return _積(w, e, 件)
    return None

def _換算連結式(w):
    if not 六開('換算連結') or not hasattr(w, '帳'):
        return
    B = w.帳
    均 = getattr(B, '均', None)
    if 六開('均分未知') and isinstance(均, tuple) and ((均[1], 均[2]) in B.率) and (not getattr(w, '_均連', False)):
        e = B.率[均[1], 均[2]]
        if len(e) == 1 and (均[0], 均[1]) in B.帳 and ((均[0], 均[2]) in B.帳):
            w._均連 = True
            w.eqs.append(加(B.初[均[0], 均[1]], _積(w, e, B.初[均[0], 均[2]]), -1))
            w.寫(f'等式：（均分）{均[0]} 的 {均[1]} = 每 {均[2]} 分到的 × {均[2]} 數')
    for 主, 物 in list(B.帳):
        for (rx, ra), e in B.率.items():
            if 物 == ra + ' ' + rx and (主, ra) in B.帳 and (len(e) == 1) and (not getattr(w, '_連過', set()) & {(主, 物)}):
                w._連過 = getattr(w, '_連過', set()) | {(主, 物)}
                w.eqs.append(加(B.初[主, 物], _積(w, e, B.初[主, ra]), -1))
                w.寫(f'等式：（換算連結）{主} 的 {物} = 每 {ra} {rx} 數 × {主} 的 {ra}')

def _條件正規(頭):
    if not 六開('條件句'):
        return 頭
    h = re.sub('\\b(?:was|were|is|are) able to ', '', 頭)
    h = re.sub('\\b(?:managed|decided|wanted) to ', '', h)
    h = re.sub('( (?:' + _NUM + '|some)(?: of them| [a-z]+)?) (?:buying|making|to buy|to make|on|for) [a-z ]+$', '\\1', h)
    h = re.sub('\\beach of (?:his|her|their|the) ', 'each ', h)
    return h

def _二二時尾狀態(w, 頭):
    if os.environ.get('讀英文二十二未知事件') == '0':
        return False
    m = re.fullmatch('(?:[Ii]f )?(?P<s>.+? (?:left|remaining|remained|over))(?: (?:by|at|in) (?:the end of )?(?:the )?(?P<t>[a-z]+(?: [a-z]+)?))[.,]?', 頭.strip())
    if not m:
        return False
    時們 = [e.get('時詞') for e in _帳(w).事 if e.get('時詞')]
    if not 時們 or 時們[-1] != m.group('t'):
        return False
    s = re.sub(' (?:remaining|remained)$', ' left', m.group('s'))
    t = s[0].upper() + s[1:] + '.'
    try:
        if _讀一句(w, t):
            w.寫(f"短句：（剩量狀態的時段「{m.group('t')}」＝帳上最後一筆事件的時段，當現在讀）")
            return True
    except 拒:
        pass
    return False

def _三十條件拆讀(w, 頭):
    if not 開('三十條件拆讀'):
        return False
    s = re.sub('^\\s*[Ii]f\\s+', '', 頭).strip().rstrip(',')
    子 = [x.strip() for x in re.split('(?<!,) and (?=(?:[A-Z][a-z]+|he|she|they|it|we|I|the|each|all)\\b)', s) if x.strip()]
    if len(子) < 2:
        return False
    n0 = len(w.過程)
    for x in 子:
        t = x[0].upper() + x[1:] + '.'
        try:
            if not _讀一句(w, t):
                del w.過程[n0:]
                return False
        except 拒:
            del w.過程[n0:]
            return False
    w.寫(f"短句：（問句前置條件 If … 拆成 {len(子)} 句照順序進帳：{'｜'.join(子)}）")
    return True
_觀察動詞 = {'count', 'inspect', 'check', 'examine', 'measure', 'weigh', 'test', 'observe', 'record', 'see', 'notice', 'taste', 'photograph'}

def _P69開():
    return '--不要讀解_省略方向' not in sys.argv and os.environ.get('英文讀解_省略方向') != '0'
七族們 = ('時段介詞', '句首狀語', '隱含變化', '代名詞無前文', '省略名詞', '列量時尾', '每份列', '單價', '排列包裝', '屬性長度', '收藏', '給每個', '買幾個', '名詞主詞', '名詞修飾', '問情態動詞', '一句多事件', '起始量補述', '零件常識', '搶救硬約束')

def 七開(x):
    return 開('帳本') and 開(x) and (os.environ.get('英文讀解_七任', '1') != '0')

def _十四開(x):
    return 開(x) and os.environ.get('英文讀解_十四任', '1') != '0'

def _快(w):
    B = _帳(w)
    return (list(w.eqs), dict(B.帳), dict(B.初), set(B.毒), list(B.事), dict(w.字), w.n變, list(w.過程), B.末物, B.末主, dict(B.率), list(getattr(w, '積', [])), list(getattr(w, '物提及', [])), dict(getattr(B, '設於', {})), getattr(w, '工作週', ()))

def _還(w, k):
    B = _帳(w)
    w.eqs, B.帳, B.初, B.毒, B.事, w.字, w.n變, w.過程, B.末物, B.末主, B.率, w.積, w.物提及, B.設於, w.工作週 = k

def _試讀(w, t, 前行=None):
    k = _快(w)
    深 = getattr(w, '_七深', 0)
    if 深 >= 3:
        return False
    w._七深 = 深 + 1
    try:
        if 前行:
            w.寫(前行)
        if _讀一句(w, t):
            return True
    except 拒:
        pass
    finally:
        w._七深 = 深
    _還(w, k)
    return False
_時段詞 = '(?:morning|afternoon|evening|night|day|week|weekend|month|year|monday|tuesday|wednesday|thursday|friday|saturday|sunday|lunch|breakfast|dinner|recess|yesterday|today|tonight)'
_時副 = '(?: (?:this|that|last|next) (?:morning|afternoon|evening|night|week|weekend|month|year)| (?:yesterday|today|tonight)| the (?:first|second|third|next|following|last|other) (?:day|night|week|time|morning)| (?:in|on|during) the (?:morning|afternoon|evening|night)| on (?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)s?)(?=,| and |$)'

def 讀七(w, t):
    if not 開('帳本') or os.environ.get('英文讀解_七任', '1') == '0':
        return False
    B = _帳(w)
    t0 = t.strip().rstrip('.').strip()
    t0 = _轉美元符號(t0)
    t0 = re.sub('\\s+', ' ', t0)
    t0 = re.sub('^If ', '', t0)
    t0 = t0[:1].upper() + t0[1:]
    if 七開('時段介詞'):
        m = re.search(',? during (?:the |a |his |her |their |this |that )?(?P<p>[a-z]+(?: [a-z]+)?)(?=$|,| and )', t0)
        if m and (not re.search('\\d', m.group(0))):
            t1 = t0[:m.start()] + t0[m.end():]
            if _試讀(w, t1, f"短句：（時段介詞：during {m.group('p')}＝在這個時段之中，只當修飾）"):
                return True
    if 七開('句首狀語'):
        m = re.match('^(?P<k>When|After|Before|By the time|Once) (?P<c>[^,]+?),? (?P<r>(?:he|she|they|I|we|you|there|[A-Z][a-z]+) (?:still |only |now )?(?:had|has|have|was|were|is|are)\\b.+)$', t0)
        if m and (not re.search('\\d', m.group('c'))) and (m.group('k') != 'Before') and (not (re.search('(?i)\\b(?:some|a few|several|many|a number of|part of|most of|half of|all of|a lot of|a bunch of)\\b', m.group('c')) and re.search('(?i)\\b(?:los|giv|sell|spend|eat|buy|get|receiv|find|win|trad|us|drink|donat|lend|borrow|return)(?:ing|t|ed|e|s)?\\b|\\b(?:lost|gave|sold|spent|ate|bought|got|received|found|won|traded|used|drank|donated|lent|borrowed|returned)\\b', m.group('c')))):
            r = m.group('r')[0].upper() + m.group('r')[1:]
            w.時進 = True
            try:
                if _試讀(w, r, f"短句：（句首時間子句「{m.group('k')} {m.group('c')}」＝時間往後推進，只當時點）"):
                    return True
            finally:
                w.時進 = False
        m = re.match('^(?:For|At|In|On|During|While|To|Throughout|Over|Because of|Inside|Outside|Around) (?P<p>[^,]{1,60}), (?P<r>.+)$', t0)
        if m and (not re.search('\\d', m.group('p'))) and re.match('(?:he|she|they|I|we|you|there|[A-Z][a-z]+|[Tt]he |[Aa]n? |\\d)', m.group('r')):
            r = m.group('r')[0].upper() + m.group('r')[1:]
            if _試讀(w, r, f"短句：（句首狀語「{t0[:m.start('r')].rstrip(', ')}」只當場景／時間修飾）"):
                return True
        m = re.match("^(?:For|At|On|While|During|To|In) (?P<p>(?:[A-Za-z'\\-]+ ){1,7}?)(?P<r>(?:he|she|they|I|we|[A-Z][a-z]+) (?!and\\b)[a-z]+\\b.+)$", t0)
        if m and (not re.search('\\d', m.group('p'))):
            s0 = m.group('r').split()[0]
            if s0.lower() in ('he', 'she', 'they', 'i', 'we') or s0.lower() in w.已見人:
                r = m.group('r')[0].upper() + m.group('r')[1:]
                if _試讀(w, r, f"短句：（句首狀語「{m.group(0)[:m.start('r')].strip()}」只當場景／時間修飾）"):
                    return True
    if 七開('省略名詞'):
        m = re.fullmatch('(?:Only |Just )?(?P<n>' + _NUM + ') (?:of them )?(?:were|was|got|have been|had been|are|is) (?:actually |already |then |just |finally )?(?P<v>[a-z]+)(?: (?P<prt>away|out|up|off))?', t0)
        if m and re.search('(?:ed|en|ld|ght|wn|ne)$', m.group('v')):
            L = _lem(m.group('v'))
            近 = _最近相符(getattr(w, '物提及', []), lambda x: x[1] == L)
            if 近:
                物 = 近[0][0]
                主們 = sorted({k[0] for k in B.帳 if k[1] == 物})
                if len(主們) == 1:
                    類 = _動類(m.group('v'), m.group('prt') or '')
                    if _P69開():
                        候物 = list(dict.fromkeys((x[0] for x in reversed(getattr(w, '物提及', [])) if x[1] == L)))
                        剩物 = _十剩物(w) if 十開('剩量所求') else None
                        if len(候物) > 1:
                            if 剩物 is not None and 剩物 != '' and any((_頭(c) == _頭(剩物) for c in 候物)) and 十開('剩量所求'):
                                物 = next((c for c in 候物 if _頭(c) == _頭(剩物)))
                                主們 = sorted({k[0] for k in B.帳 if k[1] == 物})
                                if len(主們) != 1:
                                    return False
                                w.寫(f"【推測：省略名詞】{m.group('n')} 後面缺名詞，跟 {L} 一起出現的物有 {'、'.join(候物)} → 取所求剩量的 {物}")
                            else:
                                w.寫(f"【推測：省略名詞】{m.group('n')} 後面缺名詞，跟 {L} 一起出現的物有 {'、'.join(候物)} → 取最近的 {物}")
                            _推記(w, '省略名詞多候選', 候物, 物)
                        if L in _觀察動詞:
                            w.寫(f"短句：（觀察：{m.group('n')} 個 {物} 被 {m.group('v')}，只記觀察量，庫存不變）")
                            w.觀察 = getattr(w, '觀察', []) + [(主們[0], 物, L, _字(w, m.group('n')))]
                            return True
                        if 類 not in ('-', '離', '+', '到'):
                            if 剩物 is not None and (剩物 == '' or _頭(剩物) == _頭(物)) if 十開('剩量所求') else re.search('\\b(?:left|over|remain|remains|remaining|rest)\\b', getattr(w, '問文', ''), re.I):
                                類 = '-'
                                w.寫(f"【推測：方向】被動 {m.group('v')}（{物} 被{m.group('v')}）方向不在詞表；問句問剩下 → 猜從 {主們[0]} 的存量扣掉（候選：扣／加）")
                                _推記(w, '方向', ['扣', '加'], '扣')
                            else:
                                w.寫(f"【缺常識】被動 {m.group('v')}：{主們[0]}、{物}、{m.group('n')}；方向不在詞表、問句也沒說剩下，不猜")
                                return False
                    elif 類 not in ('-', '離', '+', '到'):
                        類 = '-'
                        w.寫(f"【推測】被動 {m.group('v')}（{物} 被{m.group('v')}）→ 從 {主們[0]} 的存量扣掉")
                    w.寫(f"短句：（省略名詞：{m.group('n')} 後面缺名詞 → 往前找最近一個跟 {L} 一起出現的物品 → {物}）")
                    _事件(w, 主們[0], 物, m.group('v'), _字(w, m.group('n')), 類)
                    return True
    if 七開('屬性長度'):
        m = re.fullmatch("(?P<s>(?:[A-Z][a-z]+'s |[Hh]is |[Hh]er |[Tt]heir |[Tt]he |[Aa]n? )?[a-z]+(?: [a-z]+)?) (?:is|was|are|were) (?P<n>" + _NUM + ') (?P<u>[a-z]+) (?:long|tall|wide|high|deep|thick|in length|in height)', t0)
        if m and (not re.match('(?:he|she|it|they|there)$', m.group('s'), re.I)):
            s = re.sub("^(?:[A-Z][a-z]+'s|[Hh]is|[Hh]er|[Tt]heir|[Tt]he|[Aa]n?) ", '', m.group('s')).lower()
            主 = _物(s)
            w.已見人.add(主)
            w.寫(f"短句：（屬性：{m.group('s')} 的長度記成 {主} 有 {m.group('n')} {_物(m.group('u'))}）")
            物 = _物(m.group('u'))
            _狀(w, 主, 物, _字(w, m.group('n')), 0)
            return True
    if 七開('收藏'):
        m = re.fullmatch('There (?:are|were|is|was) (?P<n>' + _NUM + ") (?P<x>[a-z][a-z\\- ]*?) in (?P<p>[A-Z][a-z]+)'s (?:[a-z]+ )*?[a-z]+", t0)
        if m:
            t1 = f"{m.group('p')} has {m.group('n')} {m.group('x')}"
            if _試讀(w, t1, f"短句：（收藏：在 {m.group('p')} 的 … 裡 ＝ {m.group('p')} 有）"):
                return True
    if 七開('給每個') and _給每個(w, t0):
        return True
    if 七開('每份列') and 族開('每份'):
        段 = None
        m = re.fullmatch('(?P<h>(?:Each|Every) [a-z][a-z\\- ]*? (?:has|have|had|contains?|holds?|costs?|weighs?)) (?P<a>' + _NUM + ' [a-z][a-z\\- ]*?),? and (?P<b>' + _NUM + ' [a-z][a-z\\- ]*?)', t0)
        if m:
            段 = [m.group('h') + ' ' + m.group('a'), m.group('h') + ' ' + m.group('b')]
        elif re.search(',? and (?:each|every) ', t0) and re.match('(?:Each|Every) ', t0):
            段 = [x for x in re.split(',? and (?=(?:each|every) )', t0)]
            段 = [x[:1].upper() + x[1:] for x in 段]
        elif re.fullmatch('(?:There (?:are|were|is|was) )?' + _NUM + ' [a-z ]+? in (?:each|every) [a-z ]+? and ' + _NUM + ' [a-z ]+? in (?:each|every) [a-z ]+', t0):
            段 = [re.sub('^There (?:were|was|is)', 'There are', x) for x in t0.split(' and ')]
        if 段 and len(段) >= 2:
            k = _快(w)
            if all((讀每份(w, re.sub('\\bcosts?\\b|\\bcosted\\b', 'costs', x)) for x in 段)):
                w.寫('短句：（每份列：一句列了好幾個「每份」，逐段讀）')
                return True
            _還(w, k)
    return 讀七b(w, t0)

def 計畫逐份缺基數(q):
    if os.environ.get('計畫逐份缺基數', '1') == '0' or not re.search('(?i)\\b(?:left|remain(?:ing)?)\\b', q):
        return False
    句 = 題文正規.切句(q.strip(), '舊')
    if len(句) != 3 or not re.search('(?i)\\b(?:left|remain(?:ing)?)\\b', 句[-1]):
        return False
    if re.search('(?i)\\b(?:now|currently|at present|before|today)\\b', 句[-1]):
        return False
    import 規則語言
    每 = 規則語言.編譯('運算·每')
    情態 = EJ.詞('未完成移轉')
    if not 每 or not 情態:
        return False
    持有 = re.fullmatch('(?i)([a-z]+) (?:has|had|holds) \\d+ ([a-z-]+)[.]?', 句[0].strip())
    if not 持有:
        return False
    主, 物 = map(re.escape, 持有.groups())
    return bool(re.fullmatch(f'(?i){主} (?:{情態}) [a-z]+ (?:{_NUM}) {物} to (?:{每}) [a-z-]+(?: tomorrow)?[.]?', EJ.數字詞(句[1].strip())) and re.search(f'(?i)\\b{物}\\b', 句[-1]))

def 逐份受領尾(句):
    import 規則語言
    每 = 規則語言.編譯('運算·每')
    if not 每 or not re.search('(?i)\\bto\\s+(?:' + 每 + ')\\s+[a-z]', 句):
        return False
    未實際 = EJ.詞('未完成移轉')
    return not re.search('(?i)(?<![\\w-])(?:' + 未實際 + ')(?![\\w-])', 句)

def _給每個(w, t0):
    B = _帳(w)
    if True:
        m = re.fullmatch(_SUBJ + ' (?:has to |had to |have to |wants to |will |needs to |is going to )?(?P<v>[a-z]+) (?P<n>' + _NUM + ') (?P<x>[a-z][a-z\\- ]*?) to each (?:of (?:the |his |her |their )?)?(?P<m>' + _NUM + ') (?P<y>[a-z][a-z\\- ]*?)', t0) or re.fullmatch(_SUBJ + ' (?:has to |had to |have to |wants to |will |needs to )?(?P<v>[a-z]+) each (?:of (?:the |his |her |their )?)?(?P<m>' + _NUM + ') (?P<y>[a-z][a-z\\- ]*?) (?P<n>' + _NUM + ') (?P<x>[a-z][a-z\\- ]*?)', t0)
        mg = re.fullmatch(_SUBJ + ' (?:has to |had to |have to |wants to |will |needs to |is going to )?(?P<v>[a-z]+)(?: (?P<prt>away|out))? (?P<n>' + _NUM + ') (?P<x>[a-z][a-z\\- ]*?) to (?:each|every) (?P<y>[a-z][a-z\\-]*) (?:in|of|at|on) (?:the |his |her |their |that |this )?(?P<g>[a-z][a-z\\- ]*?)', t0)
        if not m and mg and (_動類(mg.group('v'), mg.group('prt') or '') in ('-', '+')):
            主 = _主(w, mg.group('s'))
            w.已見人.add(主)
            g, y = (_物(mg.group('g')), _物(mg.group('y')))
            kG = _找帳(w, g, y)
            n = _字(w, mg.group('n'))
            量 = _積(w, n, B.帳[kG])
            w.寫(f"短句：（each＝全稱事件）{g} 裡每個 {y} 都發生一次「{主} {mg.group('v')} {mg.group('n')} {_物(mg.group('x'))}」→ 量 = {mg.group('n')} × |{g} 的 {y}|")
            _事件(w, 主, _物(mg.group('x')), mg.group('v') + (' ' + mg.group('prt') if mg.group('prt') else ''), 量, _動類(mg.group('v'), mg.group('prt') or ''))
            return True
        if m and _動類(m.group('v')) in ('-', '+'):
            主 = _主(w, m.group('s'))
            w.已見人.add(主)
            n, M = (_字(w, m.group('n')), _字(w, m.group('m')))
            量 = _積(w, n, M)
            w.寫(f"短句：（給每個）{主} {m.group('v')} 每個 {_物(m.group('y'))} {m.group('n')} {_物(m.group('x'))}，共 {m.group('m')} 個 {_物(m.group('y'))} → 量 = {m.group('n')} × {m.group('m')}")
            _事件(w, 主, _物(m.group('x')), m.group('v'), 量, _動類(m.group('v')))
            return True
    return False

def 讀七b(w, t0):
    B = _帳(w)
    if 七開('一句多事件'):
        m = re.fullmatch('(?P<a>.+?),? and (?P<k>now|then|later|finally) (?P<b>(?:he|she|they|I|we|you|[A-Z][a-z]+) .+)', t0)
        if m:
            k = _快(w)
            try:
                if _讀一句(w, m.group('a')) and _讀一句(w, ('Now ' if m.group('k') == 'now' else 'Then ') + m.group('b')):
                    w.寫(f"短句：（一句多事件：「and {m.group('k')}」前後依時間點切成兩個事件）")
                    return True
            except 拒:
                pass
            _還(w, k)
    if 七開('單價') and re.search('\\b(?:for|at|that cost|which cost|costing) ' + _NUM + ' (?:dollars?|cents?) each\\b', t0):
        子們 = [c for c, _ in _拆子句(t0)]
        k = _快(w)
        好 = True
        for c in 子們:
            mm = re.fullmatch(_SUBJ + ' (?P<v>bought|buys|buy|ordered|orders|purchased|purchases|got|gets|sold|sells) (?P<n>' + _NUM + ') (?P<x>[a-z][a-z\\- ]*?) (?:for|at|that cost|which cost|costing) (?P<p>' + _NUM + ') (?P<u>dollars?|cents?) each', c)
            if mm:
                主 = _主(w, mm.group('s'))
                w.已見人.add(主)
                x = _物(mm.group('x'))
                n, p = (_字(w, mm.group('n')), _字(w, mm.group('p')))
                u = _物(mm.group('u'))
                B.率[u, x] = p
                類 = _動類(mm.group('v'))
                _事件(w, 主, x, mm.group('v'), n, 類)
                錢 = _積(w, n, p)
                if 類 == '+':
                    _事件(w, 主, u, 'spend', 錢, '-')
                    B.事[-1]['單價'] = True
                    B.事[-1]['單價物'] = x
                    w.寫(f"短句：（單價）每 {x} {mm.group('p')} {u}；{主} 花掉 {mm.group('n')} × {mm.group('p')} {u}")
                else:
                    _事件(w, 主, u, 'earn', 錢, '+')
                    w.寫(f"短句：（單價）每 {x} {mm.group('p')} {u}；{主} 收到 {mm.group('n')} × {mm.group('p')} {u}")
                continue
            try:
                if not _帳子句(w, c):
                    好 = False
                    break
            except 拒:
                好 = False
                break
        if 好:
            return True
        _還(w, k)
    if 七開('排列包裝'):
        m = re.search(',? with (?P<m>' + _NUM + ') (?P<x>[a-z][a-z\\- ]*?) (?:in|on) (?:each|every) (?P<a>[a-z][a-z\\-]*)(?: of them)?(?=$|,| and )', t0)
        if m:
            x = _物(m.group('x'))
            a = m.group('a')
            t1 = (t0[:m.start()] + t0[m.end():]).strip()
            if a == 'one':
                mc = re.search('into (?:\\d+ )?(?P<a>[a-z]+)$', t1)
                if not mc:
                    return False
                a = mc.group('a')
            a = _物(a)
            k = _快(w)
            B.率[x, a] = _字(w, m.group('m'))
            w.寫(f"短句：（排列包裝）每 1 {a} 有 {m.group('m')} {x}（率 {x}/{a}）")
            mi = re.search('\\binto (?P<n>' + _NUM + ') (?P<a2>[a-z]+)$', t1)
            ms = re.match(_SUBJ + ' ', t1)
            if mi:
                主 = _主(w, ms.group('s')) if ms and (not re.match('(?:the|a|an) ', ms.group('s'), re.I)) else B.末場 or '@場'
                _狀(w, 主, _物(mi.group('a2')), _字(w, mi.group('n')), 0)
                t1 = t1[:mi.start()].strip()
            t1 = re.sub(',? and (?:(?:was|were|is|are) )?(?:put|putting|placed|placing|packed|packing|organized|organizing|arranged|arranging|divided|dividing|split|splitting|making|made)(?: (?:them|it|the rest|the remaining [a-z]+|all of them|all))?(?: into [a-z]+)?$', '', t1)
            t1 = re.sub('(?:,? (?:have been|has been|were|was|are|is) )?(?:put|placed|packed|organized|arranged)(?: (?:out|up))? into [a-z]+$', '', t1)
            t1 = re.sub(' into [a-z]+$', '', t1)
            if not re.search('\\d', t1):
                w.寫(f'短句：（排列包裝，其餘只當背景：{t1}）')
                return True
            try:
                if _讀一句(w, t1):
                    return True
            except 拒:
                pass
            _還(w, k)
    if 七開('列量時尾') and re.search(' and ', t0):
        副 = _時副 if not 開('二三飯前後') else _時副[:-len(')(?=,| and |$)')] + '| (?:before|after) (?:breakfast|lunch|dinner|supper|school|class|recess|work))(?=,| and |$)'
        字們 = set(re.findall(_時段詞 if 副 is _時副 else '(?:' + _時段詞 + '|supper|school|class|work)', ' '.join((x.group(0) for x in re.finditer(副, t0)))))
        t1 = re.sub(副, '', t0)
        t1 = re.sub(' and (' + _NUM + ') more(?=$|,)', ' and \\1', t1)
        if t1 != t0 and len(re.findall('\\d+(?:\\.\\d+)?', t1)) == len(re.findall('\\d+(?:\\.\\d+)?', t0)):
            if _試讀(w, t1, f'短句：（列量時尾：各段的時間片語只當修飾，量照列）'):
                w.時段字 = getattr(w, '時段字', set()) | 字們
                return True
    if 七開('名詞修飾'):
        pat = '\\b(?P<n>' + _NUM + ') (?P<x>[a-z]+) (?:of (?:his|her|their|my|your|our) (?P<y>[a-z]+(?: [a-z]+)?)|for (?:(?:his|her|their|the|my|your|our) )?(?P<y2>(?:[a-z]+ )?[a-z]+s))(?=$|,| and )'
        if re.search(pat, t0):

            def _換(m):
                y = m.group('y') or m.group('y2')
                if re.search('\\b(?:them|it|which|that|each|every|days?|weeks?|hours?|minutes?|dollars?|cents?|years?|months?)\\b', y):
                    return m.group(0)
                return f"{m.group('n')} {y} {m.group('x')}"
            t1 = re.sub(pat, _換, t0)
            if t1 != t0 and _試讀(w, t1, f'短句：（名詞修飾：「X of/for Y」的 Y 只是修飾 → 前移成「Y X」：{t1}）'):
                return True
    if 七開('名詞主詞'):
        m = re.match('^(?:The|A|An) (?P<a>[a-z]+) (?P<b>[a-z]+) (?P<rest>(?:[a-z]+ed|sold|bought|made|had|has|got|took|gave|ate|found|caught|grew|won|sells|buys|makes|uses|used|needs|needed|received|spent|paid)\\b.+)$', t0)
        二三 = m and os.environ.get('讀英文二十三名詞副詞', '1') not in ('0', 'false', 'False')
        if 二三 and re.fullmatch(__import__('規則語言').編譯('起點·持有'), m.group('b')):
            t1 = f"{t0.split(' ', 1)[0]} {m.group('a')} {m.group('rest').rstrip('.!')} {m.group('b')}."
            if _試讀(w, t1, f'短句：（起點詞移句尾：{t1}）'):
                return True
            m = None
        elif 二三 and m.group('b').endswith('ly'):
            m = None
        if m and (not m.group('b').endswith('s')):
            名 = m.group('a') + m.group('b')
            w.別名 = getattr(w, '別名', {})
            w.別名[m.group('a') + ' ' + _單(m.group('b'))] = 名
            w.別名[_單(m.group('b'))] = 名
            t1 = 名[:1].upper() + 名[1:] + ' ' + m.group('rest')
            if _試讀(w, t1, f"短句：（名詞主詞：{m.group('a')} {m.group('b')} 當成一個主人 {名}）"):
                return True
    if 七開('句首狀語'):
        m = re.match('^(?P<p>(?:In|At|On|Inside) (?:the |a |an |his |her |their )?[a-z]+(?: [a-z]+)?),? (?P<r>[Tt]here (?:are|were|is|was) .+)$', t0)
        if m and (not re.search('\\d', m.group('p'))):
            t1 = m.group('r')[0].upper() + m.group('r')[1:] + ' ' + m.group('p')[0].lower() + m.group('p')[1:]
            if _試讀(w, t1, f'短句：（句首地點移到句尾：{t1}）'):
                return True
    if 七開('每份列') and 族開('每份'):
        t1 = re.sub('^((?:Each|Every|One|A|An) [a-z][a-z\\- ]*?) (?:had|cost|costed)\\b', '\\1 has' if ' cost' not in t0 else '\\1 costs', t0)
        if t1 != t0 and _試讀(w, t1):
            return True
        if re.match('One [a-z]', t0) and t1 == t0 and 讀每份(w, t0):
            return True
    if 七開('排列包裝'):
        m = re.fullmatch('(?:[Tt]he |[Aa]ll (?:the |of the )?|[Hh]is |[Hh]er |[Tt]heir )?(?P<x>[a-z][a-z\\- ]*?) (?:are|were|is|was|will be|have been) (?:equally |evenly )?(?:organized|divided|split|put|placed|arranged|shared|grouped|packed|sorted|separated) (?:equally |evenly )?into (?P<n>' + _NUM + ') (?:equal )?(?P<y>[a-z][a-z\\- ]*?)(?: equally| evenly)?', t0)
        if m:
            x, y = (_物(m.group('x')), _物(m.group('y')))
            合 = [_物(z) for z in re.split(' and ', m.group('x'))]
            if len(合) == 2 and 十二開('合併分組'):
                鍵 = [[k for k in B.帳 if k[1] == z or _頭(k[1]) == _頭(z)] for z in 合]
                if all((len(ks) == 1 for ks in 鍵)) and 鍵[0][0][0] == 鍵[1][0][0] and (鍵[0][0] != 鍵[1][0]):
                    主0 = 鍵[0][0][0]
                    名 = f'{鍵[0][0][1]} and {鍵[1][0][1]}'
                    _狀(w, 主0, y, _字(w, m.group('n')), 0)
                    B.帳[主0, 名] = 加(B.帳[鍵[0][0]], B.帳[鍵[1][0]])
                    B.均 = (主0, 名, y)
                    w.寫(f"短句：（合併分組）{主0} 的 {名} 合計 平分成 {m.group('n')} 份 {y}：每 {y} = ({名}) ÷ {y} 數")
                    return True
            有 = sorted({k[0] for k in B.帳 if k[1] == x or _頭(k[1]) == _頭(x)})
            if len(有) == 1:
                _狀(w, 有[0], y, _字(w, m.group('n')), 0)
                B.均 = (有[0], [k[1] for k in B.帳 if k[0] == 有[0] and (k[1] == x or _頭(k[1]) == _頭(x))][0], y)
                w.寫(f"短句：（排列包裝）{有[0]} 的 {x} 平分成 {m.group('n')} 份 {y}：每 {y} = {x} ÷ {y} 數")
                return True
    return False

def 讀七先(w, t):
    if not 開('帳本') or os.environ.get('英文讀解_七任', '1') == '0':
        return False
    t0 = _轉美元符號(t.strip().rstrip('.').strip())
    if 七開('起始量補述'):
        if getattr(w, '在問句', False) and 十一開('條件起點before'):
            前量 = re.fullmatch('If (?P<s>[A-Z][a-z]+) had (?P<n>' + _NUM + ') (?P<x>[a-z][a-z\\- ]*?) before', t0)
            if 前量 and hasattr(w, '帳'):
                前主, 前物 = (前量.group('s').lower(), _物(前量.group('x')))
                B = w.帳
                if (前主, 前物) in B.初 and any((e.get('對方') == 前主 and e.get('物') == 前物 and (e.get('類') in ('-', '離')) for e in B.事)):
                    t0 = t0[:前量.start('x')] + 前量.group('x') + ' initially'
        m = re.fullmatch('(?:If )?' + _SUBJ + ' (?:had|has|have|owned) (?P<n>' + _NUM + ') (?P<x>[a-z][a-z\\- ]*?),? ' + 概念詞.正規('起點·持有', 位置='英文讀解.起始量補述'), t0)
        if m:
            主 = _主(w, m.group('s'))
            B = _帳(w)
            x = _物(m.group('x'))
            k = _找帳(w, 主, x, 開新=False)
            if k is None:
                _狀(w, 主, x, _字(w, m.group('n')), 0)
            else:
                w.eqs.append(加(B.初[k], _字(w, m.group('n')), -1))
                w.寫(f"短句：（起始量補述）{主} 的 {k[1]} 在時間點 0 = {m.group('n')}")
            return True
    if 七開('給每個') and re.search(' to (?:each|every) ', t0):
        k = _快(w)
        try:
            if _給每個(w, t0):
                return True
        except 拒:
            pass
        _還(w, k)
    if not 七開('買幾個'):
        return False
    t0 = re.sub('^If ', '', t0)
    m = re.fullmatch(_SUBJ + ' (?:had|has|have) (?P<n>' + _NUM + ') dollars? and (?:(?:he|she|they|you|I|we) )?(?:bought|buys|buy|purchased|spent it on|wanted to buy|wants to buy|want to buy) as many (?P<x>[a-z][a-z\\- ]*?) as (?:he|she|they|you|I|we|it) (?:could|can)(?: buy| afford)?', t0)
    if not m:
        m2 = re.fullmatch(_SUBJ + ' (?:wanted|wants|want|decided|decides|tried|tries) to buy as many (?P<x>[a-z][a-z\\- ]*?) as (?:he|she|they|you|I|we|it) (?:could|can)(?: buy| afford)?', t0)
        if m2:
            主 = _主(w, m2.group('s'))
            if _找帳(w, 主, 'dollar', 開新=False) is None:
                return False
            w.盡買 = (主, _物(m2.group('x')))
            w.寫(f"短句：{主} 要買多少就買多少 {_物(m2.group('x'))}（個數＝最大的整數 t 使 錢 − 單價×t ≥ 0）")
            return True
        return False
    主 = _主(w, m.group('s'))
    w.已見人.add(主)
    _狀(w, 主, 'dollar', _字(w, m.group('n')), 0)
    w.盡買 = (主, _物(m.group('x')))
    w.寫(f"短句：{主} 能買多少就買多少 {_物(m.group('x'))}（個數＝最大的整數 t 使 錢 − 單價×t ≥ 0）")
    return True

def 問七先(w, t):
    if not hasattr(w, '帳') or os.environ.get('英文讀解_七任', '1') == '0':
        return None
    B = w.帳
    tl = t.strip()
    tl = _轉美元符號(tl)
    tl = tl[0].lower() + tl[1:]
    if 七開('單價'):
        m = re.fullmatch('how much(?: money)? did (?P<s>he|she|they|you|i|we|[A-Z][a-z]+) (?:spend|pay)(?: (?:on|for|buying) (?P<tail>[a-z ,]+?))?(?: in all| in total| altogether)?\\??', tl)
        if m:
            主 = _主(w, m.group('s'))
            篩 = [e for e in B.事 if e['主'] == 主 and e['物'] in ('dollar', 'cent') and (e['動'] in ('spend', 'pay'))]
            n = len(re.split(',? and |, ', m.group('tail'))) if m.group('tail') else len(篩)
            if 篩 and n == len(篩) and any((e.get('單價') for e in 篩)):
                總 = {}
                for e in 篩:
                    總 = 加(總, e['量'])
                w.寫(f'所求：{主} 花的錢合計：' + ' + '.join((_顯式(e['量'], w) for e in 篩)))
                return 總
    if 七開('買幾個'):
        盡 = getattr(w, '盡買', None)
        if 盡:
            m = re.fullmatch('how much(?: money)? (?:would|will|does|do|did|could) (?P<s>he|she|they|you|i|we|[A-Z][a-z]+) (?:have|has) left\\??', tl)
            價 = [e for (u, x), e in B.率.items() if u == 'dollar' and _頭(x) == _頭(盡[1])]
            if m and len(價) == 1 and (_主(w, m.group('s')) == 盡[0]):
                錢 = B.帳[盡[0], 'dollar']
                w.寫(f'所求：剩下的錢 = 錢 − 單價 × t，t＝最大的整數使 錢 − 單價×t ≥ 0（不等式＋取邊界）')
                return ('減', 錢, ('積', 價[0], _不等式(錢, 乘(價[0], -1), '大', 整=True)))
            if re.fullmatch('how many (?P<x>[a-z][a-z\\- ]*?) (?:did|could|would|can|will) (?:he|she|they|you|i|we|[A-Z][a-z]+) (?:buy|get|purchase|afford)\\??', tl) and len(價) == 1:
                錢 = B.帳[盡[0], 'dollar']
                w.寫('所求：能買的個數＝最大的整數 t 使 錢 − 單價×t ≥ 0')
                return _不等式(錢, 乘(價[0], -1), '大', 整=True)
        m = re.fullmatch('how many(?: (?P<x>[a-z][a-z\\- ]*?))? (?:can|could|will|would) (?P<s>he|she|they|you|i|we|[A-Z][a-z]+) (?:buy|purchase|afford|get)(?: with (?:(?P<n>' + _NUM + ') dollars?|(?:his|her|their|the|your|my) (?:money|dollars?)))?\\??', tl)
        if m:
            x = _物(m.group('x')) if m.group('x') else None
            價 = [(k, e) for k, e in B.率.items() if k[0] in ('dollar', 'cent') and (x is None or _頭(k[1]) == _頭(x))]
            if len(價) == 1:
                (u, px), e = 價[0]
                if m.group('n'):
                    錢 = _字(w, m.group('n'))
                else:
                    kk = _找帳(w, _主(w, m.group('s')), u, 開新=False)
                    if kk is None:
                        return None
                    錢 = B.帳[kk]
                w.寫(f'所求：能買的 {px} 個數＝最大的整數 t 使 錢 − 每 {px} {u}×t ≥ 0（不等式＋取邊界）')
                return _不等式(錢, 乘(e, -1), '大', 整=True)
    return None

def 問七(w, t):
    if not hasattr(w, '帳') or os.environ.get('英文讀解_七任', '1') == '0':
        return None
    B = w.帳
    tl = t.strip()
    tl = _轉美元符號(tl)
    tl = tl[0].lower() + tl[1:]
    tl = re.sub('\\s+\\?$', '?', tl)
    if 七開('時段介詞'):
        m = re.fullmatch('(?P<h>how many(?: [a-z][a-z\\- ]*?)? (?:are|were|is|was)) (?:left )?(?:over|left) (?:from|after) (?:the |his |her |their )?(?P<p>[a-z]+)\\??', tl)
        if m:
            r = 問帳本(w, (m.group('h') + ' left?').capitalize())
            if r is not None:
                w.寫(f"短句：（時段介詞：over from {m.group('p')}＝{m.group('p')} 之後，問這時段結束時剩下的）")
                return r
    if 七開('排列包裝'):
        m = re.fullmatch('how many (?:full |complete )?(?P<a>[a-z][a-z\\- ]*?) (?:could|can|would|will|did|does|do|should) (?P<s>he|she|they|you|i|we|[A-Z][a-z]+) (?P<v>make|fill|have|get|need|end up with|use|pack)(?: [a-z ]+)?\\??', tl)
        if m and m.group('v') != 'need':
            a = _物(m.group('a'))
            率們 = [(k, e) for k, e in B.率.items() if _頭(k[1]) == _頭(a) and k[0] not in ('dollar', 'cent')]
            if len(率們) == 1:
                (rx, ra), e = 率們[0]
                主 = _主(w, m.group('s'))
                kk = _找帳(w, 主, rx, 開新=False)
                if kk is None:
                    有 = [k for k in B.帳 if k[1] == rx or _頭(k[1]) == _頭(rx)]
                    if len(有) == 1:
                        kk = 有[0]
                    elif len(有) > 1 and len({k[0] for k in 有}) == 1:
                        總 = {}
                        for k in 有:
                            總 = 加(總, B.帳[k])
                        w.寫(f"所求：能裝滿的 {a} 數＝最大的整數 t 使 {'＋'.join((k[1] for k in 有))} − 每 {ra} {rx}×t ≥ 0")
                        return _不等式(總, 乘(e, -1), '大', 整=True)
                if kk is not None:
                    w.寫(f'所求：能裝滿的 {a} 數＝最大的整數 t 使 {kk[0]} 的 {kk[1]} − 每 {ra} {rx}×t ≥ 0（不等式＋取邊界）')
                    return _不等式(B.帳[kk], 乘(e, -1), '大', 整=True)
        m = re.fullmatch('how many (?P<x>[a-z][a-z\\- ]*?) (?:have been|has been|were|are|was|is|went|did [a-z]+ [a-z]+) [a-z ]+\\??', tl)
        if m and (not re.search('\\b(?:each|every|per|one)\\b', tl)):
            x = _物(m.group('x'))
            if not any((k[1] == x for k in B.帳)):
                率們 = [(k, e) for k, e in B.率.items() if k[0] == x] or [(k, e) for k, e in B.率.items() if _頭(k[0]) == _頭(x) and k[0].endswith(' ' + x)] or [(k, e) for k, e in B.率.items() if _頭(k[0]) == _頭(x) and x == _頭(x)]
                if len({k[0] for k, _ in 率們}) > 1 and x != _頭(x):
                    率們 = []
                項 = []
                for (rx, ra), e in 率們:
                    件 = [k for k in B.帳 if k[1] == ra or _頭(k[1]) == _頭(ra)]
                    if len(件) != 1 or (開('三一件非容器') and (re.search('\\b(?:to|into|in|on|onto) (?:the|a|an|his|her|their) ', 件[0][1]) or (件[0][1].startswith(rx + ' ') and ' of ' not in 件[0][1]))):
                        項 = []
                        break
                    項.append((件[0], e, ra))
                if 項 and len(項) == len(率們):
                    總 = {}
                    for k, e, ra in 項:
                        群 = _A32群件數(w, k)
                        if 群 is not None:
                            總 = 加(總, _積(w, e, 群))
                            continue
                        總 = 加(總, _積(w, e, B.帳[k]))
                    w.寫('所求：' + ' ＋ '.join((f'{ra} 件數 × 每 {ra} 的 {x}' for _, _, ra in 項)))
                    return 總
    if 七開('屬性長度'):
        m = re.fullmatch('how (?:long|tall|high|wide|deep) (?:will|is|was|would|does) (?:it|(?:his|her|their|the) (?P<x>[a-z]+)) (?:be|now|be now|become)?\\??', tl)
        if m:
            主 = _物(m.group('x')) if m.group('x') else B.末主
            ks = [k for k in B.帳 if k[0] == 主 and k not in B.毒]
            if len(ks) == 1:
                w.寫(f'所求：{主} 現在的長度（{ks[0][1]}）')
                return B.帳[ks[0]]
        m = re.fullmatch('how many more (?P<x>[a-z][a-z\\- ]*?) (?:does|do|did) (?:the )?(?P<a>[a-z]+(?: [a-z]+)?) have than (?:the )?(?P<b>[a-z]+(?: [a-z]+)?)\\??', tl)
        if m:
            x = _物(m.group('x'))
            a, b = (_物(m.group('a')), _物(m.group('b')))
            ka, kb = (_找帳(w, a, x, 開新=False), _找帳(w, b, x, 開新=False))
            if ka and kb:
                w.寫(f'所求：{a} 的 {x} − {b} 的 {x}')
                return 加(B.帳[ka], B.帳[kb], -1)
    if 七開('隱含變化') and getattr(B, '隱', None):
        m = re.fullmatch('how (?:many|much)(?: (?P<x>[a-z][a-z\\- ]*?))? (?:did|does|do|have|has) (?P<s>he|she|they|you|i|we|[A-Z][a-z]+|the [a-z]+) (?P<v>[a-z]+)(?: (?P<prt>away|out|off|up|down|back|in))?(?: [a-z ]+)?\\??', tl) or re.fullmatch('how many(?: (?P<x>[a-z][a-z\\- ]*?))? (?P<v>got|went|came|left|flew|ran|walked|jumped|climbed)(?: (?P<prt>off|out|away|on|in|down|up))?(?: [a-z ]+)?\\??', tl)
        if m and re.search('\\b(?:more|fewer|less|than|each|per|times)\\b', tl):
            m = None
        後字 = re.match('\\s*([a-z]+)', tl[m.end('v'):]) if m else None
        生 = bool(後字 and 後字.group(1) not in (m.group('prt') or '', 'in', 'at', 'on', 'for', 'from', 'to', 'during', 'today', 'yesterday', 'altogether', 'total', 'in', 'the', 'with'))
        if m and m.group('v') not in ('have', 'has', 'had'):
            x = _物(m.group('x')) if m.group('x') else None
            if x in ('money',):
                x = 'dollar'
            主 = _主(w, m.group('s')) if m.groupdict().get('s') else None
            L = _lem(m.group('v'))
            if not any((e['主'] == 主 and (_同動(e['動'], L) or e['動'] == L) for e in B.事)):
                隱 = [d for d in B.隱 if (主 is None or d['主'] == 主) and (x is None or d['物'] == x or _頭(d['物']) == _頭(x))]
                if len(隱) == 1:
                    d = 隱[0]
                    類 = None if 生 else _動類(m.group('v'), m.group('prt') or '')
                    if 類 in ('-', '離'):
                        w.寫(f"所求：{d['主']} 的 {d['物']} 前後兩個時點的差（{m.group('v')} ＝ 少掉的量）：前 − 後")
                        return 加(d['前'], d['後'], -1)
                    if 類 in ('+', '到'):
                        w.寫(f"所求：{d['主']} 的 {d['物']} 前後兩個時點的差（{m.group('v')} ＝ 多出的量）：後 − 前")
                        return 加(d['後'], d['前'], -1)
                    w.寫(f"【推測】動詞 {m.group('v')} 不在得／失詞表，所求猜成 {d['主']} 的 {d['物']} 前後兩個時點差的大小")
                    return ('差絕', d['前'], d['後'])
    if 七開('排列包裝'):
        m = re.fullmatch('how (?:big|large) (?:is|was|will be) (?:each|every) (?P<a>[a-z][a-z\\- ]*?)\\??', tl)
        if m and getattr(B, '均', None):
            r = 問每份(w, f"How many {B.均[1]} are in each {m.group('a')}?")
            if r is not None:
                w.寫(f"短句：（how big is each {m.group('a')}＝每 {m.group('a')} 有多少）")
                return r
    if 七開('零件常識'):
        m = re.fullmatch('how many (?P<x>wheels|legs|tires|eyes|wings|arms) (?:are there|are|do (?:they|we|you) have|does (?:he|she|[A-Z][a-z]+) have)(?: (?:in|on|at) (?:the |his |her |their |all )?(?P<loc>[a-z]+))?(?: in all| altogether| in total| total)?\\??', tl)
        if not m and 開('二二腳耳'):
            m = re.fullmatch('how many (?P<x>feet|ears) (?:are there|are|do (?:they|we|you) have|does (?:he|she|[A-Z][a-z]+) have)(?: (?:in|on|at) (?:the |his |her |their |all )?(?P<loc>[a-z]+))?(?: in all| altogether| in total| total)?\\??', tl)
        if m and (not any((_頭(k[1]) == _單(m.group('x')) for k in B.帳))):
            部 = _單(m.group('x'))
            ks = [k for k in B.帳 if k not in B.毒 and (not m.group('loc') or k[0] in ('@' + _物(m.group('loc')), _物(m.group('loc'))))]
            if not ks and m.group('loc') and 開('二二腳耳'):
                ks = [k for k in B.帳 if k not in B.毒 and k[0].startswith('@' + _物(m.group('loc')) + ' of ')]
            值們 = [_常識屬性(_頭(k[1]), 部) for k in ks]
            if ks and all((v is not None for v in 值們)):
                總 = {}
                for k, (v, 依) in zip(ks, 值們):
                    總 = 加(總, _積(w, _字(w, v), B.帳[k]))
                    w.寫(f'【常識】每 1 {_頭(k[1])} 有 {v} 個 {部}（常識\\集合.py 屬性：{依}）')
                w.寫(f'所求：Σ 件數 × 每件 {部} 數')
                return 總
    if 七開('問情態動詞') and (not getattr(w, '_七問換', False)):
        t2 = re.sub('\\b(?:should|would|could|must|will|can|might|did) (he|she|they|i|we|you|[A-Z][a-z]+|the [a-z]+) (?!have\\b|has\\b|be\\b)([a-z]+)\\b', 'did \\1 \\2', tl)
        人 = sorted({e['主'] for e in B.事} | {k[0] for k in B.帳 if not k[0].startswith('@')} - {'they', 'i', 'you', 'we'})
        if re.search('\\bthey\\b', t2) and (not w.群.get('they')) and (len(人) == 1):
            t2 = re.sub('\\bthey\\b', 人[0][:1].upper() + 人[0][1:], t2)
            w.寫(f'【推測】問句的 they：帳上只有 {人[0]} 一個主人 → 換成 {人[0]}')
        if t2 != tl:
            w._七問換 = True
            try:
                r = _試問(w, t2[0].upper() + t2[1:])
            except 拒:
                r = None
            finally:
                w._七問換 = False
            if r is not None:
                w.寫(f'短句：（問句改寫：{t2}）')
                return r
    return None
_知快 = {}

def _常識屬性(物, 部):
    try:
        if '集合' not in _知快:
            sys.path.insert(0, os.path.join(_HERE, '常識'))
            import 集合 as _集
            _知快['集合'] = _集
        r = _知快['集合'].屬性(物, 部)
    except Exception:
        return None
    if r.get('種') == '答' and r.get('值') is not None:
        return (Fraction(r['值']), r.get('句', ''))
    return None

def _換算值(詞):
    if '換算' not in _知快:
        try:
            import json as _j
            d = _j.load(open(os.path.join(_HERE, '知識庫', '換算.json'), encoding='utf-8'))['換算']
            _知快['換算'] = {x.lower(): e for e in d for x in e.get('詞', [])}
        except Exception:
            _知快['換算'] = {}
    e = _知快['換算'].get(詞.lower())
    if not e or '換算' not in e:
        return None
    try:
        return (Fraction(str(e['換算']['值'])), e['換算'].get('單位'), e.get('來源', ''))
    except Exception:
        return None

def _隱含變化(w, 主, 物, k, 式):
    B = _帳(w)
    設 = getattr(B, '設於', {}).get(k)
    if 設 is None or 設[1] is False:
        return False
    if B.事[設[0]:] or k in B.毒:
        return False
    v = w.新('s')
    前 = B.帳[k]
    w.eqs.append(加(變(v), 式, -1))
    B.帳[k] = 變(v)
    B.隱 = getattr(B, '隱', []) + [dict(主=k[0], 物=k[1], 前=前, 後=變(v))]
    w.寫(f'短句：（隱含變化：時間往後推進，{k[0]} 的 {k[1]} 之前沒有事件 → 中間發生了沒說的變化）{k[0]} 有 {k[1]}：{v} = {_顯式(式, w)}')
    B.末物, B.末主 = (物, 主)
    return True

def 九開(x):
    return 開('帳本') and 開(x) and (os.environ.get('英文讀解_九任', '1') != '0')
十族們 = ('剩量所求', '問句大寫', '運算尾', '問句語序', '名詞小寫', '數量主詞移動', '句面', '代名詞去功能詞', '比較問不加總', '字形更正')

def 十開(x):
    return 開('帳本') and 開(x) and (os.environ.get('英文讀解_十任', '1') != '0')
十一族們 = ('無名場', '同頭場', '人的場', '場合計比較', '條件起點before', '價錢率', '要做清單', '唯一主問', '問主小寫', '分組問')

def 十一開(x):
    return 開('帳本') and 開(x) and (os.environ.get('英文讀解_十一任', '1') != '0')
十二族們 = ('晉升時點差', '晉升事件差', '晉升件數積', '晉升分組除', '晉升取邊界', '件數另有', '合併分組', '捨去餘數')

def 十二開(x):
    return 開('帳本') and 開(x) and (os.environ.get('英文讀解_十二任', '1') != '0')
十二族們 = 十二族們 + ('假設事件', '年齡位移', '字母數', '往返', '另一人比較', '放入場所', '樹上', '先前起點', '句面十二', '給他')
_十二倍詞 = '(?P<k>\\d+ times|twice|half|three times|triple|double)'

def _十二乘(w, k, 式):
    k = k.lower()
    if k in _倍詞:
        return 乘(式, _倍詞[k])
    if k == 'three times':
        return 乘(式, Fraction(3))
    n = _字(w, k.split()[0])
    p = w.新('p')
    w.eqs.append(加(變(p), 式, -1))
    q = w.新('q')
    w.積 = getattr(w, '積', []) + [(q, list(n)[0], p)]
    return 變(q)

def _十二對方(w, r, 物, 主):
    R = _主(w, r, 排除=主)
    return (R, w.帳.帳[_找帳(w, R, 物)])

def 讀十二先(w, t):
    t0 = _轉美元符號(t.strip().rstrip('.').strip())
    if re.search('\\b(?:first|last|full) name\\b', t0) and _十二字母(w, t0):
        return True
    import 英文讀解_A1七五 as _A75
    if _A75.存入(w, t0):
        return True
    for f in (_十二往返, _十二放入, _十二先前起點, _十二給他):
        if f(w, t0):
            return True
    return _十二假設事件(w, t0)

def _十二假設事件(w, t0):
    if not 十二開('假設事件'):
        return False
    m = re.fullmatch('If (?P<s>' + _NAME + '|he|she|they) ' + _V + ' (?P<n>' + _NUM + ') (?:more )?(?P<x>[a-z][a-z\\- ]*?),? (?:then )?(?P<s2>' + _NAME + '|he|she|they) (?:will|would) have (?P<rel>.+)', t0)
    if not m:
        return False
    類 = _動類(m.group('v'), m.group('prt') or '')
    if 類 in ('+', '到'):
        sgn = 1
    elif 類 in ('-', '離'):
        sgn = -1
    else:
        return False
    _帳(w)
    主 = _主(w, m.group('s'))
    if _主(w, m.group('s2')) != 主:
        return False
    物 = _物(m.group('x'))
    rel = m.group('rel')
    r1 = re.fullmatch(_十二倍詞 + ' as (?:many|much)(?: (?P<x>[a-z][a-z\\- ]*?))? as (?P<r>' + _NAME + '|him|her)(?: (?:has|does|have))?', rel)
    r2 = re.fullmatch('(?P<d>' + _NUM + ') (?P<c>more|fewer|less)(?: (?P<x>[a-z][a-z\\- ]*?))? than (?P<r>' + _NAME + '|him|her)(?: (?:has|does|have))?', rel)
    r3 = re.fullmatch('the same (?:number|amount)(?: of (?P<x>[a-z][a-z\\- ]*?))? as (?P<r>' + _NAME + '|him|her)(?: (?:has|does|have))?', rel)
    rr = r1 or r2 or r3
    if not rr or (rr.group('x') and _頭(_物(rr.group('x'))) != _頭(物)):
        return False
    k = _找帳(w, 主, 物)
    帳S = w.帳.帳[k]
    R, 帳R = _十二對方(w, rr.group('r'), 物, 主)
    n = _字(w, m.group('n'))
    if r1:
        右, 說 = (_十二乘(w, r1.group('k'), 帳R), f"{r1.group('k')} × 【{R}】")
    elif r2:
        右, 說 = (加(帳R, _字(w, r2.group('d')), _比詞[r2.group('c')]), f"【{R}】 {('+' if _比詞[r2.group('c')] > 0 else '−')} {r2.group('d')}")
    else:
        右, 說 = (帳R, f'【{R}】')
    w.eqs.append(加(加(帳S, n, sgn), 右, -1))
    w.寫(f"短句：（假設事件，降級表 #14）若 {主} {m.group('v')} {m.group('n')} {物} → {主} 的 {物} {('+' if sgn > 0 else '−')} {m.group('n')} = {說}（帳本不動）")
    w.帳.末物, w.帳.末主 = (物, 主)
    return True

def _十二往返(w, t0):
    if not 十二開('往返'):
        return False
    m = re.fullmatch('It takes (?P<s>' + _NAME + ') (?P<rest>.+)', t0)
    if m:
        段 = re.findall('(?P<n>' + _NUM + ') (?:hours?|minutes?) to (?P<v>[a-z]+)(?: (?:his|her|their|a|the) [a-z]+)? to (?P<p>[a-z]+)', m.group('rest'))
        if not 段 or len(段) != len(re.findall('\\b(?:hours?|minutes?)\\b', m.group('rest'))):
            return False
        主 = _主(w, m.group('s'))
        w.十二程 = getattr(w, '十二程', {})
        for n, v, p in 段:
            w.十二程[主, _lem(v), p] = _字(w, n)
            w.寫(f'短句：（去程，降級表 #17）{主} {_lem(v)} 到 {p}：去程 = {n}')
        return True
    if ' to and from ' not in t0 or not getattr(w, '十二程', None):
        return False
    m = re.match('(?P<s>' + _NAME + '|[Hh]e|[Ss]he) ', t0)
    if not m:
        return False
    主 = _主(w, m.group('s'))
    段 = re.findall('(?P<v>[a-z]+)(?: (?:his|her|their) [a-z]+)? to and from (?P<p>[a-z]+) (?P<k>\\d+ times|twice|three times|once) a (?:week|day|month)', t0)
    if not 段:
        return False
    w.十二往返 = getattr(w, '十二往返', {})
    for v, p, k in 段:
        d = w.十二程.get((主, _lem(v), p))
        if d is None:
            return False
        來回 = 加(d, d)
        量 = 來回 if k == 'once' else _十二乘(w, k, 來回)
        w.十二往返[主] = 加(w.十二往返.get(主, {}), 量)
        w.寫(f'短句：（往返）{主} {_lem(v)} 到 {p} 來回 {k}：去程 ＋ 回程（回程＝去程），× {k}')
    return True

def _十二放入(w, t0):
    if not 十二開('放入場所') or not hasattr(w, '帳'):
        return False
    if 讀說法表(w, t0.strip(' .'), 先='十二放入'):
        return True
    if os.environ.get('讀英文十四取出場所', '1') == '0':
        return False
    m = re.fullmatch('(?P<s>[A-Z][a-z]+|He|She|They|We|I|You)(?: then| also| later)? (?P<v>takes|took|take|removes|removed|remove|pulls|pulled|pull|gets|got|get) (?P<n>\\d+) (?P<x>(?:[a-z\\-]+ ){0,2}[a-z\\-]+) (?:out of|from|off) (?:the|his|her|their) (?P<loc>[a-z\\-]+(?: [a-z\\-]+)?)(?: to [a-z]+(?: [a-z\\-]+){0,4}| for (?:the|a|an|his|her|their) [a-z\\- ]+)?', t0.strip(' .'))
    if not m and 開('四七零加入場所') and _四七零積木.加入場所(w, t0):
        return True
    if not m:
        return False
    場, 物 = ('@' + _物(m.group('loc')), _物(m.group('x')))
    if (場, 物) not in w.帳.帳:
        return False
    主 = _主(w, m.group('s'))
    w.已見人.add(主)
    w.寫(f"短句：（取出場所）{主} 從 {場} 拿出 {m.group('n')} {物} → {場} 失 {m.group('n')}")
    _事件(w, 場, 物, 'remove', _字(w, m.group('n')), '-')
    return True

def _十二放入支(w, g):
    場, 物 = ('@' + _物(g['loc']), _物(g['x']))
    if (場, 物) not in w.帳.帳:
        return _四三新容器(w, g)
    主 = _主(w, g['s'])
    w.已見人.add(主)
    w.寫(f"短句：（放入場所）{主} 把 {g['n']} {物} 放進 {場} → {場} 得 {g['n']}")
    _事件(w, 場, 物, 'add', _字(w, g['n']), '+')
    return True

class _放入量矛盾(Exception):
    pass

def _四三新容器(w, g):
    if os.environ.get('英文讀解_四三無') == '1' or not 開('四三放進容器'):
        return False
    loc = g['loc'].strip()
    m = re.fullmatch('(?:(one|another|an) )?(' + _四二容器 + ')', loc)
    if not m or m.group(1) == 'another':
        return False
    頭 = m.group(2)
    全 = getattr(w, '十三全文', '') or ''
    樣 = '\\b(?:put|puts|placed|places|packed|packs|stored|stores|dropped|drops)\\b[^.?!]*?\\b(?:in|into|inside) (?:a|an|one) ' + 頭 + '\\b'
    if len(re.findall(樣, 全, re.I)) != 1 or re.search('\\b(?:another|other|each|every|first|second) ' + 頭 + '\\b', 全, re.I):
        return False
    場, 物 = ('@' + _物(頭), _物(g['x']))
    if any((k[0] == 場 for k in w.帳.帳)):
        return False
    sl = g['s'].lower()
    if sl not in ('he', 'she') and (not re.fullmatch('[A-Z][a-z]+', g['s'])):
        return False
    主 = _主(w, g['s'])
    w.已見人.add(主)
    B = _帳(w)
    來源 = B.帳.get((主, 物))
    if 來源 is not None and os.environ.get('英文讀解_四五無') != '1' and 開('四五放入量核對'):
        已知 = 值(來源, 解式(w.eqs + [加(變(k), 常(x), -1) for k, x in w.字.items()], w.延後))
        if 已知 is not None and 已知 < _n(g['n']):
            raise _放入量矛盾(f"矛盾：{主} 當前只有 {已知} {物}，不能放入 {g['n']}")
    v = w.新('s')
    B.帳[場, 物] = 變(v)
    B.初[場, 物] = 變(v)
    w.eqs.append(變(v))
    w.寫(f"短句：（放進容器）{主} 把 {g['n']} {物} 放進新的 {頭}（{場} 起點 0；位置轉移，{主} 的總量不變）")
    _事件(w, 場, 物, 'add', _字(w, g['n']), '+')
    w.四三容器 = getattr(w, '四三容器', []) + [(主, 場, 物, g['n'])]
    return True

def _四三容器核對(w, 丟):
    所 = [re.match('所求：(\\S+) 的 (.+?)（現在）$', x) for x in w.過程 if x.startswith('所求：')]
    if len(所) != 1 or not 所[0]:
        return 丟
    S, X = (所[0].group(1), 所[0].group(2))
    留 = []
    for x in 丟:
        m = re.match('【未用：干擾】數字 (\\d+(?:\\.\\d+)?) ', x)
        中 = m and [c for c in w.四三容器 if c[0] == S and (c[2] == X or _頭(c[2]) == _頭(X)) and (c[3] == m.group(1))]
        源 = m and (not 中) and [c for c in w.四三容器 if c[1] == S and (c[2] == X or _頭(c[2]) == _頭(X)) and any((re.match(f'短句：{re.escape(c[0])} (?:有 |[a-z]+ n\\d+\\({re.escape(m.group(1))}\\))', y) and f'({m.group(1)})' in y for y in w.過程))]
        if 中:
            w.寫(f'【核對】數字 {m.group(1)}＝{S} 放進 {中[0][1]} 的量（位置轉移，{S} 的 {X} 總量不變），只做核對')
        elif 源:
            w.寫(f'【核對】數字 {m.group(1)}＝{源[0][0]} 自己的 {X}（放進 {S} 的來源），只做核對')
        else:
            留.append(x)
    return 留

def _二十內部移轉核對(w, 丟):
    所們 = {m.group(1) for x in w.過程 if (m := re.match('所求：(\\S+) 的 .+?（現在）$', x))}
    if len(所們) < 2:
        return 丟
    留 = []
    for x in 丟:
        m = re.match('【未用：干擾】數字 (\\d+(?:\\.\\d+)?) ', x)
        n = m and re.escape(m.group(1))
        失 = {a.group(1) for y in w.過程 if n and (a := re.match('短句：(\\S+) \\S+ n\\d+\\(' + n + '\\) .*（失）', y))}
        得 = {a.group(1) for y in w.過程 if n and (a := re.match('短句：(\\S+) 得 n\\d+\\(' + n + '\\) ', y))}
        if 失 & 所們 and 得 & 所們 and (not 失 & 得):
            w.寫(f"【核對】數字 {m.group(1)}＝{'、'.join(sorted(失))} 給 {'、'.join(sorted(得))} 的量（都在合計裡，一出一入抵銷），只做核對")
        else:
            留.append(x)
    return 留
_四三對比詞 = {'new', 'old', 'red', 'green', 'blue', 'yellow', 'white', 'black', 'pink', 'purple', 'orange', 'brown', 'large', 'small', 'big', 'little', 'fresh', 'rotten', 'used', 'unused', 'ripe', 'unripe', 'male', 'female'}

def _四三異類核對(w, 丟):
    問物 = [re.match('所求：\\S+ 的 (.+?)（', x) for x in w.過程 if x.startswith('所求：')]
    問物 = [m.group(1).split() for m in 問物 if m]
    if not 問物 or any((len(p) != 2 or p[0] not in _四三對比詞 for p in 問物)) or len({p[1] for p in 問物}) != 1:
        return 丟
    問修, 頭 = ({p[0] for p in 問物}, 問物[0][1])
    有 = {}
    for x in w.過程:
        m = re.match('短句：\\S+ 有 ([a-z]+) ([a-z]+)：s\\d+ = n\\d+\\((\\d+(?:\\.\\d+)?)\\)$', x)
        if m:
            有.setdefault(m.group(3), []).append((m.group(1), m.group(2)))
    留 = []
    for x in 丟:
        m = re.match('【未用：干擾】數字 (\\d+(?:\\.\\d+)?) ', x)
        候 = 有.get(m.group(1), []) if m else []
        if 候 and all((h == 頭 and mod in _四三對比詞 and (mod not in 問修) for mod, h in 候)):
            w.寫(f"【核對】數字 {m.group(1)}＝{候[0][0]} {頭}（問的是 {'／'.join(sorted(問修))} {頭}，同類另一邊），只做核對")
        else:
            留.append(x)
    return 留

def _十二先前起點(w, t0):
    if not 十二開('先前起點') or getattr(w, '在問句', False) or (not hasattr(w, '帳')):
        return False
    return 讀說法表(w, t0, 先='十二先前起點')

def _十二先前起點支(w, g):
    s = g.get('s') or {'his': 'he', 'her': 'she', 'their': 'they'}.get(g.get('own') or '')
    if not s:
        return False
    主 = _主(w, s)
    物 = _物(g['x'])
    k = _找帳(w, 主, 物, 開新=False)
    if k is None or w.帳.帳[k] == w.帳.初[k]:
        return False
    名 = 主 if 主 in ('he', 'she', 'they') else 主.capitalize()
    t1 = f"{名} had {g['n']} {g['x']} initially"
    return _試讀(w, t1, f'短句：（事件後補述起點，改寫：{t1}）')

def _十二給他(w, t0):
    if not 十二開('給他') or not hasattr(w, '帳'):
        return False
    return 讀說法表(w, t0, 先='十二給他')

def _十二給他支(w, g):
    主們 = {k[0] for k in w.帳.帳}
    if len(主們) != 1:
        return False
    A = next(iter(主們))
    b = g['b'].lower()
    if b != A and b in w.已見人 and (b not in ('will', 'may', 'can', 'must')):
        return False
    物 = w.帳.末物 or next(iter((k[1] for k in w.帳.帳)))
    w.寫(f"【推測】{g['b']} gave him：him 沒有別的人選 → 受方＝帳上唯一的主人 {A}，{A} 得 {g['n']} {物}")
    _事件(w, A, 物, 'get', _字(w, g['n']), '+')
    return True

def _十二句面(w, t0):
    if not 十二開('句面十二'):
        return False
    t1 = re.sub('^(?:For|On) (?:his|her|their) [a-z ]+? (?=(?:he|she|they|[A-Z][a-z]+) )', '', t0)
    t1 = re.sub('\\banother (' + _NUM + ') ([a-z]+)', '\\1 more \\2', t1)
    t1 = re.sub(' but (?=(?:spent|lost|gave|ate|used|sold|paid)\\b)', ' and ', t1)
    if t1 == t0:
        return False
    t1 = t1[:1].upper() + t1[1:]
    return _試讀(w, t1, f'短句：（句面改寫：{t1}）')

def _十二樹上(w, t0):
    if not 十二開('樹上'):
        return False
    m = re.fullmatch('(?P<h>(?:Now )?(?:the |The )?[a-z]+ (?:has|have) ' + _NUM + ' [a-z][a-z\\- ]*?) (?:still )?(?:left )?on (?:it|them)', t0)
    if m:
        return _試讀(w, m.group('h'), f"短句：（尾巴 still on it 只是修飾，去掉再讀：{m.group('h')}）")
    m = re.fullmatch('(?:Thereafter|Then|Later|After that),? (?P<n>' + _NUM + ') (?:new |more )?(?P<x>[a-z][a-z\\- ]*?) grew on (?:the |her |his )?(?P<t>[a-z]+)', t0)
    if m and hasattr(w, '帳'):
        主, 物 = (_物(m.group('t')), _物(m.group('x')))
        if not any((k[0] == 主 for k in w.帳.帳)):
            return False
        w.寫(f"短句：（長出來）{主} 得 {m.group('n')} {物}")
        _事件(w, 主, 物, 'grow', _字(w, m.group('n')), '+')
        return True
    return False

def _十二年齡(w, t0):
    if not 十二開('年齡位移'):
        return False
    m = re.fullmatch('(?P<s>' + _NAME + '|[Hh]e|[Ss]he) is (?P<n>' + _NUM + ')(?: years? old)?', t0)
    if m:
        _狀(w, _主(w, m.group('s')), 'age', _字(w, m.group('n')), 0)
        return True

    def 移(片, 預):
        if 片 is None:
            return 預
        mm = re.fullmatch(' (?:was|will be|is) (?P<n>' + _NUM + ') years? ago| (?:was )?(?P<n2>' + _NUM + ') years? ago', 片)
        if mm:
            return ('-', mm.group('n') or mm.group('n2'))
        mm = re.fullmatch(' (?:will be )?in (?P<n>' + _NUM + ') years?', 片)
        if mm:
            return ('+', mm.group('n'))
        if re.fullmatch(' (?:is|is now|now)', 片):
            return None
        if re.fullmatch(' (?:will be|does|did|was)', 片):
            return 預
        return '壞'
    頭 = re.fullmatch('(?:In (?P<in>' + _NUM + ') years?|(?P<ago>' + _NUM + ') years? ago),? (?P<rest>.+)', t0)
    基 = None
    rest = t0
    if 頭:
        基 = ('+', 頭.group('in')) if 頭.group('in') else ('-', 頭.group('ago'))
        rest = 頭.group('rest')
    m = re.fullmatch('(?P<s>' + _NAME + '|[Hh]e|[Ss]he) (?:will be|was|is|would be) (?:(?P<k>\\d+ times|twice|half|three times|triple) as old as|(?P<d>' + _NUM + ') years? (?P<c>older|younger) than) (?P<r>' + _NAME + '|him|her)(?P<tail>(?: (?:was|will be|is))?(?: (?:' + _NUM + ') years? ago| in (?:' + _NUM + ') years?| now)?)', rest)
    if not m:
        return False
    主 = _主(w, m.group('s'))
    R = _主(w, m.group('r'), 排除=主)
    tail = m.group('tail') or None
    尾 = 移(tail, 基)
    if 尾 == '壞':
        return False
    _帳(w)

    def 位(式, s):
        if s is None:
            return (式, '')
        return (加(式, _字(w, s[1]), 1 if s[0] == '+' else -1), (' + ' if s[0] == '+' else ' − ') + s[1])
    左, 說左 = 位(w.帳.帳[_找帳(w, 主, 'age')], 基)
    R式, 說右 = 位(w.帳.帳[_找帳(w, R, 'age')], 尾)
    if m.group('k'):
        右 = _十二乘(w, m.group('k'), R式)
        說 = f"{m.group('k')} × ({R}{說右})"
    else:
        右 = 加(R式, _字(w, m.group('d')), 1 if m.group('c') == 'older' else -1)
        說 = f"({R}{說右}) {('+' if m.group('c') == 'older' else '−')} {m.group('d')}"
    w.eqs.append(加(左, 右, -1))
    w.寫(f'短句：（年齡位移，降級表 #16）{主}{說左} = {說}')
    w.帳.末物, w.帳.末主 = ('age', 主)
    return True

def _十二字母(w, t0):
    if not 十二開('字母數'):
        return False
    _帳(w)
    m = re.fullmatch('(?P<s>' + _NAME + ")'s (?:full )?name is (?P<f>" + _NAME + ') (?P<l>' + _NAME + ')', t0)
    if m:
        主 = _主(w, m.group('s'))
        _狀(w, 主, 'first name letter', 常(Fraction(len(m.group('f')))), 0)
        _狀(w, 主, 'last name letter', 常(Fraction(len(m.group('l')))), 0)
        w.寫(f"短句：（字母數，原文字串）{m.group('f')}＝{len(m.group('f'))}、{m.group('l')}＝{len(m.group('l'))}")
        return True
    m = re.fullmatch('(?P<s>' + _NAME + ")'s (?P<p>last|first) name has (?P<d>" + _NUM + ') (?P<c>more|fewer|less) letters than (?P<r>' + _NAME + ")'s(?: (?P=p) name)?", t0)
    if m:
        主 = _主(w, m.group('s'))
        R = _主(w, m.group('r'), 排除=主)
        物 = f"{m.group('p')} name letter"
        k = _找帳(w, 主, 物)
        右 = 加(w.帳.帳[_找帳(w, R, 物)], _字(w, m.group('d')), _比詞[m.group('c')])
        w.eqs.append(加(w.帳.帳[k], 右, -1))
        w.寫(f"短句：（字母數）{主} 的 {物} = 【{R}】 {('+' if _比詞[m.group('c')] > 0 else '−')} {m.group('d')}")
        return True
    m = re.fullmatch('(?:If )?(?P<s>' + _NAME + '|he|she) (?:took|takes|take|removed|removes|dropped|drops) (?P<d>' + _NUM + ') letters? (?:off|from) (?:her|his|their) (?P<p>last|first) name,? (?:he|she|they) would have a (?P=p) name ' + _十二倍詞 + ' the length of (?P<r>' + _NAME + ")'s", t0)
    if m:
        主 = _主(w, m.group('s'))
        R = _主(w, m.group('r'), 排除=主)
        物 = f"{m.group('p')} name letter"
        左 = 加(w.帳.帳[_找帳(w, 主, 物)], _字(w, m.group('d')), -1)
        右 = _十二乘(w, m.group('k'), w.帳.帳[_找帳(w, R, 物)])
        w.eqs.append(加(左, 右, -1))
        w.寫(f"短句：（字母數＋假設事件）{主} 的 {物} − {m.group('d')} = {m.group('k')} × 【{R}】（帳本不動）")
        return True
    return False

def 讀十二(w, t):
    t0 = _轉美元符號(t.strip().rstrip('.').strip())
    for f in (_十二年齡, _十二樹上, _十二句面):
        if f(w, t0):
            return True
    return False

def _倍問as開():
    return str(_請求.取('英文讀解_倍問as', '1')) not in ('0', 'False', 'false')

def 問十二先(w, q):
    if not 十二開('另一人比較') or not hasattr(w, '帳'):
        return None
    t = q.strip().rstrip('?').strip()
    m = re.fullmatch('How many (?P<k>more|times as many) (?P<x>[a-z][a-z\\- ]*?) (?:did|does|do) (?P<s>' + _NAME + '|he|she) (?P<v>[a-z]+)(?: as (?P<t>' + _NAME + '|him|her)(?: does| did)?)?', t)
    if not m or (m.group('t') and (m.group('k') != 'times as many' or not _倍問as開())):
        return None
    主 = _主(w, m.group('s'))
    mt = re.fullmatch('(?P<x1>[a-z][a-z\\- ]*?) than (?P<x2>[a-z][a-z\\- ]*?)', m.group('x'))
    if mt and 開('二一同人兩物比'):
        X1, X2 = (_物(mt.group('x1')), _物(mt.group('x2')))
        a, b = (_動和(w, 主, m.group('v'), X1), _動和(w, 主, m.group('v'), X2))
        if a is None or b is None or m.group('k') != 'more':
            return None
        if _三三開('三三兩物同式') and isinstance(a, dict) and isinstance(b, dict) and (set(a) | set(b)) - {1} and (a == b):
            return None
        w.寫(f"所求：{主} {m.group('v')} 的 {X1} − {主} {m.group('v')} 的 {X2}（同一人兩物相比）")
        return 加(a, b, -1)
    物 = _物(m.group('x'))
    if m.group('v') in ('have', 'has') and m.group('k') == 'times as many' and 十二開('另一人比較') and _倍問as開():
        鍵們 = [k for k in w.帳.帳 if _頭(k[1]) == _頭(物) and k not in w.帳.毒]
        if m.group('t'):
            鍵們 = [k for k in 鍵們 if k[0] in (主, _主(w, m.group('t')))]
        if len(鍵們) != 2 or len({k[0] for k in 鍵們}) != 2 or 主 not in {k[0] for k in 鍵們}:
            return None
        k主 = [k for k in 鍵們 if k[0] == 主][0]
        k他 = [k for k in 鍵們 if k[0] != 主][0]
        if m.group('t') and _主(w, m.group('t')) != k他[0]:
            return None
        w.寫(f'所求：{主} 的 {物} ÷ {k他[0]} 的 {物}（持有帳兩人相比）')
        return ('商', w.帳.帳[k主], w.帳.帳[k他])
    人們 = sorted({e['主'] for e in w.帳.事 if _同動(e['動'], m.group('v')) and (_頭(e['物']) == _頭(物) or _頭(物) == _頭(e.get('帳物', '')))})
    if len(人們) != 2 or 主 not in 人們:
        return None
    他 = [p for p in 人們 if p != 主][0]
    if m.group('t') and _主(w, m.group('t')) != 他:
        return None
    a, b = (_動和(w, 主, m.group('v'), 物), _動和(w, 他, m.group('v'), 物))
    if a is None or b is None:
        return None
    if m.group('k') == 'more':
        w.寫(f"所求：{主} {m.group('v')} 的 {物} − 另一個 {m.group('v')} 的人 {他}（問句沒寫 than，比的是帳上唯一的另一人）")
        return 加(a, b, -1)
    w.寫(f"所求：{主} {m.group('v')} 的 {物} ÷ 另一個 {m.group('v')} 的人 {他}")
    return ('商', a, b)

def 問十二(w, q):
    t = q.strip().rstrip('?').strip()
    往返 = getattr(w, '十二往返', None)
    if 往返 and 十二開('往返'):
        m = re.fullmatch('How many (?:hours|minutes)(?: in total| in all)? (?:does|did|will) (?P<s>' + _NAME + '|he|she) (?:take|spend|walk|ride|travel|need)\\b.*?(?:a|per|each) (?:week|day|month).*', t)
        if m:
            主 = _主(w, m.group('s'))
            if 主 in 往返:
                w.寫(f'所求：{主} 每週往返時間合計')
                return 往返[主]
    if not hasattr(w, '帳'):
        return None
    if 十二開('年齡位移'):
        m = re.fullmatch('How old (?:is|will|was) (?P<s>' + _NAME + '|he|she)(?: (?:be|now|right now|currently))?(?: in (?P<in>' + _NUM + ') years?| (?P<ago>' + _NUM + ') years? ago)?', t)
        if m and any((k[1] == 'age' for k in w.帳.帳)):
            主 = _主(w, m.group('s'))
            if (主, 'age') not in w.帳.帳:
                return None
            e = w.帳.帳[主, 'age']
            if m.group('in'):
                e = 加(e, _字(w, m.group('in')))
            elif m.group('ago'):
                e = 加(e, _字(w, m.group('ago')), -1)
            w.寫(f'所求：{主} 的年齡' + (f" + {m.group('in')}" if m.group('in') else f" − {m.group('ago')}" if m.group('ago') else '（現在）'))
            return e
    if 十二開('字母數'):
        m = re.fullmatch('How many letters (?:are|is) (?:there )?in (?P<s>' + _NAME + ")'s (?P<p>last|first) name|How many letters does (?P<s2>" + _NAME + ")'s (?P<p2>last|first) name have", t)
        if m:
            主 = _主(w, m.group('s') or m.group('s2'))
            k = (主, f"{m.group('p') or m.group('p2')} name letter")
            if k in w.帳.帳:
                w.寫(f'所求：{主} 的 {k[1]}')
                return w.帳.帳[k]
    return None

def 讀二一剛好夠(w, t):
    if not 開('二一剛好夠'):
        return False
    m = re.fullmatch('Together,? (?:they|we) (?:had|have) (?:just |exactly )?enough(?: money)? to buy (?:the|a|an) (?P<x>[a-z]+)\\.?', t.strip())
    if not m:
        return False
    全 = getattr(w, '十三全文', '') or ''
    mp = re.search('\\bbuy (?:a|an|the) ' + re.escape(m.group('x')) + ' (?:for|that costs|which costs) \\$ ?(?P<n>' + _NUM + ')', 全)
    if not mp:
        return False
    B = _帳(w)
    人 = sorted({k for k in B.帳 if k[1] == 'dollar' and (not k[0].startswith('@')) and (k[0] != 'they')})
    if len(人) < 2:
        return False
    舊 = [j for j, x in w.字.items() if x == _n(mp.group('n'))]
    if 舊:
        n = 變(舊[0])
        getattr(w, '承諾字', set()).discard(舊[0])
    else:
        n = _字(w, mp.group('n'))
    式 = B.帳[人[0]]
    for k in 人[1:]:
        式 = 加(式, B.帳[k])
    w.eqs.append(加(式, n, -1))
    w.寫(f"短句：{' + '.join((p for p, _ in 人))} 的 dollar = {mp.group('n')}（{m.group('x')} 的價錢）【推測：剛好夠】")
    return True

def _十一同頭場(主們, 場):
    q = 場[1:]

    def 頭(p):
        p = re.split(' (?:on|in|at|of|near|by|under) ', p)[0]
        return p.split()[-1] if p.split() else p
    候 = [p for p in 主們 if p.startswith('@') and p != '@場' and (頭(p[1:]) == 頭(q) or p[1:].replace(' ', '') == q.replace(' ', ''))]
    return 候[0] if len(候) == 1 else None
_十一時間 = '(?:seconds?|minutes?|hours?|days?|weeks?|months?|years?|nights?|mornings?|evenings?)'

def _十一價錢率(w, t):
    if not 十一開('價錢率'):
        return False
    t0 = _轉美元符號(t.strip().rstrip('.').strip())
    m = re.fullmatch('(?:The )?(?P<x>[A-Za-z][a-z\\- ]*?) (?:costs?|sells? for|(?:is|are) sold (?:at|for)|(?:is|are) priced at|(?:is|are)) (?P<p>' + _NUM + ') (?P<u>dollars?|cents?) (?:per|a|an|for each|for every|for) (?:(?P<n>' + _NUM + ') )?(?P<d>[a-z]+)', t0)
    if not m or re.fullmatch(_十一時間, m.group('d')) or m.group('d') in ('each', 'all', 'total'):
        return False
    if m.group('n') is None and re.search(' for ' + m.group('d') + '$', t0):
        return False
    B = _帳(w)
    x, d, u = (_物(m.group('x').lower()), _物(m.group('d')), _物(m.group('u')))
    p = _字(w, m.group('p'))
    if m.group('n'):
        r = 變(w.新('r'))
        w.eqs.append(加(_積(w, _字(w, m.group('n')), r), p, -1))
        w.寫(f"短句：（價錢率）{x} 每 {m.group('n')} {d} {m.group('p')} {u} → set 每 1 {d} 的價 r：{m.group('n')} × r = {m.group('p')}")
    else:
        r = p
        w.寫(f"短句：（價錢率）{x} 每 1 {d} {m.group('p')} {u}")
    w.價率 = getattr(w, '價率', []) + [dict(物=x, 單=d, 價=r, 幣=u)]
    return True

def _十一要做(w, t):
    if not 十一開('要做清單'):
        return False
    if t != t.strip() or t.endswith('.'):
        return False
    return 讀說法表(w, t, 先='十一要做')

def 讀十一(w, t):
    for f in (_十一價錢率, _十一要做):
        r = f(w, t)
        if r:
            return r
    return False

def _十一取物(w, 主, np):
    B = w.帳
    ks = [k for k in B.帳 if k[0] == 主 and k not in B.毒]
    x = _物(np)
    if any((k[1] == x for k in ks)):
        return (B.帳[主, x], x)
    尾 = [k for k in ks if k[1].endswith(' of ' + x)]
    if len(尾) == 1:
        return (B.帳[尾[0]], 尾[0][1])
    頭 = [k for k in ks if k[1].startswith(x + ' of ')]
    if 頭:
        總 = {}
        for k in 頭:
            總 = 加(總, B.帳[k])
        return (總, ' + '.join((k[1] for k in 頭)))
    m = re.fullmatch('(?P<a>.+?) and (?P<b>.+)', np)
    if m:
        a, b = (_十一取物(w, 主, m.group('a')), _十一取物(w, 主, m.group('b')))
        if a and b:
            return (加(a[0], b[0]), a[1] + ' + ' + b[1])
    return None

def _十一唯一主問(w, q):
    if not 十一開('唯一主問') or not hasattr(w, '帳') or w.群.get('they'):
        return None
    B = w.帳
    主們 = sorted({k[0] for k in B.帳} - {'they', 'i', 'you', 'we'})
    if len(主們) != 1 or 主們[0].startswith('@'):
        return None
    主 = 主們[0]
    tl = q.strip().rstrip('?').strip()
    m = re.fullmatch('[Hh]ow many (?P<more>more )?(?P<x>[a-z][a-z\\- ]*?)(?: than (?P<y>[a-z][a-z\\- ]*?))? did they have(?: than (?P<y2>[a-z][a-z\\- ]*?))?(?: in total| total| altogether| in all)?', tl)
    if not m or bool(m.group('more')) != bool(m.group('y') or m.group('y2')):
        return None
    a = _十一取物(w, 主, m.group('x'))
    if not a:
        return None
    w.寫(f'【推測】問句的 they ＝ 帳上唯一的主人 {主}')
    if m.group('more'):
        b = _十一取物(w, 主, m.group('y') or m.group('y2'))
        if not b:
            return None
        w.寫(f'所求：{主} 的 {a[1]} − {b[1]}')
        return 加(a[0], b[0], -1)
    w.寫(f'所求：{主} 的 {a[1]}')
    return a[0]

def _十一問主小寫(w, q):
    if not 十一開('問主小寫') or not hasattr(w, '帳') or getattr(w, '_十一換', False):
        return None
    m = re.search('\\b(?:did|does|do|will|would|has|had|have) (?P<s>[a-z]+) [a-z]+', q)
    if not m or m.group('s') in ('he', 'she', 'they', 'i', 'you', 'we', 'it', 'the', 'a', 'an', 'his', 'her', 'their'):
        return None
    s = m.group('s')
    if s not in {k[0] for k in w.帳.帳} and s not in {e['主'] for e in w.帳.事}:
        return None
    q2 = q[:m.start('s')] + s[:1].upper() + s[1:] + q[m.end('s'):]
    w._十一換 = True
    try:
        r = _試問(w, q2)
    except 拒:
        r = None
    finally:
        w._十一換 = False
    if r is not None:
        w.寫(f'短句：（問句主詞 {s} 就是前文的 {s[:1].upper() + s[1:]}）')
    return r

def _十一舊字(w, n):
    v = _n(n)
    用 = {x for e in w.eqs for x in e} | {x for e in w.帳.帳.values() for x in e}
    for k, val in w.字.items():
        if val == v and k not in 用:
            return 變(k)
    return _字(w, n)

def _十一分組問(w, q):
    if not 十一開('分組問') or not hasattr(w, '帳'):
        return None
    文 = '\n'.join((x for x in w.過程 if '承諾' in x))
    m = re.search('(?P<s>[A-Z][a-z]+) (?:wants|want|wanted|needs|plans) to (?:split|divide|put|sort|arrange) (?:a collection of |the |his |her |all (?:the |of (?:the |his |her ))?)?(?P<x>[a-z][a-z\\- ]*?) into (?:(?:equal )?groups of (?P<per>' + _NUM + ')|(?P<g>' + _NUM + ') (?:equal )?groups)', 文)
    if not m:
        return None
    主, x = (_主(w, m.group('s')), _物(m.group('x')))
    k = (主, x)
    if k not in w.帳.帳 or k in w.帳.毒:
        return None
    tl = q.strip().rstrip('?').strip().lower()
    if m.group('per') and re.fullmatch('how many groups (?:will be (?:created|made|formed)|can (?:be made|he make|she make)|will (?:there be|he make|she make|he have|she have))', tl):
        a = w.新('a')
        w.eqs.append(加(_積(w, _十一舊字(w, m.group('per')), 變(a)), w.帳.帳[k], -1))
        w.寫(f"所求：組數 a：{m.group('per')} × a = {主} 的 {x}")
        return 變(a)
    if m.group('g') and re.fullmatch('how many ' + re.escape(m.group('x')) + 's? will each group (?:have|get|contain)|how big is each group', tl):
        a = w.新('a')
        w.eqs.append(加(_積(w, _十一舊字(w, m.group('g')), 變(a)), w.帳.帳[k], -1))
        w.寫(f"所求：每組 a：{m.group('g')} × a = {主} 的 {x}")
        return 變(a)
    return None

def 問十一(w, q):
    r = _十一唯一主問(w, q)
    if r is not None:
        return r
    r = _十一問主小寫(w, q)
    if r is not None:
        return r
    r = _十一分組問(w, q)
    if r is not None:
        return r
    率 = getattr(w, '價率', None)
    if not 率 or not 十一開('價錢率') or (not hasattr(w, '帳')):
        return None
    B = w.帳
    tl = _轉美元符號(q.strip())
    tl = tl[0].lower() + tl[1:]
    m = re.fullmatch('how much(?: money)? (?:does|did|will|would|do|should) (?P<s>he|she|they|you|i|we|[A-Z][a-z]+) (?:need to )?(?:spend|pay)(?: (?:on|for) (?:the |all )?[a-z ]+?)?(?: in all| in total| altogether)?\\s*\\??', tl) or re.fullmatch('how much (?:does|did|will|would) (?:it|that|this|they) cost(?: (?P<s>him|her|them|[A-Z][a-z]+))?(?: in all| in total| altogether)?\\s*\\??', tl)
    if not m:
        return None
    s = m.group('s')
    if s in ('him', 'her', 'them'):
        s = {'him': 'he', 'her': 'she', 'them': 'they'}[s]
    主 = _主(w, s) if s else None
    總, 用 = ({}, [])
    for e in B.事:
        if e['類'] != '+' or (主 and e['主'] != 主):
            continue
        for 價 in 率:
            if e['物'] in (f"{價['單']} of {價['物']}", 價['物'] if 價['單'] == 價['物'] else None):
                if len(e['量']) != 1 or list(e['量'])[0] not in w.字:
                    raise 拒('價錢率：買的量不是題目給的數')
                總 = 加(總, _積(w, e['量'], 價['價']))
                用.append(f"{_顯式(e['量'], w)} {e['物']} × 每 {價['單']} 的價")
                break
    if not 用:
        return None
    w.寫(f"所求：{主 or '買的'} 花的錢 = " + ' + '.join(用))
    return 總
_十時段 = '(?:day|week|month|year|time|morning|afternoon|evening|night|trip|season|game|week ?end|summer|winter|semester|year|hour|class|party|meal)s?'

def _十剩物(w):
    q = getattr(w, '問文', '') or ''
    ql = q.strip().rstrip('?').strip()
    ql = ql[0].lower() + ql[1:] if ql else ql
    m = re.search('\\bthe rest of (?:the |his |her |their |its )?(?P<x>[a-z][a-z\\- ]*?)(?= (?:are|were|is|was|do|does|did|will|would|can|could|has|have|had)\\b|$)', ql)
    if m and (not re.fullmatch(_十時段, m.group('x'))):
        return _物(m.group('x'))
    剩 = re.search('(?<!\\bthe )(?<!\\bthe far )\\b(?:left(?: over)?|leftover|remaining|remains?)\\b(?! (?:side|hand|table|corner|lane|wing|of)\\b)', ql) or re.search('\\b(?:are|were|is|was) (?:still )?over\\b(?! \\d)', ql)
    if not 剩:
        return None
    mx = re.match('how (?:many|much)(?: more)? (?P<x>(?!(?:are|were|is|was|do|does|did|will|would|can|could|of)\\b)[a-z][a-z\\- ]*?) (?:are|were|is|was|do|does|did|will|would|can|could|remain|remains|have|has|had|left)\\b', ql)
    if mx:
        return _物(mx.group('x'))
    return ''

def _十問序(w, qq):
    if re.search('\\bcome by\\?$', qq):
        w.寫('短句：（片語動詞 come by＝get）')
        qq = re.sub('\\bcome by\\?$', 'get?', qq)
    m = re.fullmatch('([Hh]ow many (?:[A-Za-z][a-z\\-]* )+?)([A-Za-z][a-z]+) (would|will|could|can) (have|get)\\?', qq)
    if not m or m.group(2).lower() in _FN or m.group(2).lower() in _STOP:
        return qq
    人 = m.group(2)
    if 人.lower() not in w.已見人:
        己 = sorted(w.已見人)
        if len(己) != 1:
            return qq
        w.寫(f'【推測：問句人名】問句的 {人} 前文沒出現，前文只有 {己[0]} 一個人 → 指 {己[0]}')
        w.推測 = True
        人 = 己[0]
    人 = 人.capitalize()
    w.寫(f'短句：（問句語序：{m.group(2)} {m.group(3)} {m.group(4)} → {m.group(3)} {人} {m.group(4)}）')
    return f'{m.group(1)}{m.group(3)} {人} {m.group(4)}?'
_十運算尾 = ('subtracted', 'deducted', 'detracted', 'reduced', 'removed', 'remains', 'take away', 'taken away', 'difference', 'minus', 'decreased', 'decreased by', 'less than', 'less', 'remaining', 'reduced by', 'subtracted by')
_十加尾 = ('all together', 'increased by', 'how much', 'in all together', 'added', 'plus', 'increased', 'combined together')
_九物 = '[a-z][a-z\\- ]*?'
_九分 = '\\d+/\\d+|half|a half|a third|a quarter|one third|one quarter|one half'
_九分值 = {'half': Fraction(1, 2), 'a half': Fraction(1, 2), 'one half': Fraction(1, 2), 'a third': Fraction(1, 3), 'one third': Fraction(1, 3), 'a quarter': Fraction(1, 4), 'one quarter': Fraction(1, 4)}

def _九倍(k):
    k = k.lower().strip()
    if k in _倍詞:
        return _倍詞[k]
    m = re.fullmatch('(\\d+(?:\\.\\d+)?) times', k)
    return Fraction(m.group(1)) if m else None

def _九己物(w, 主):
    B = _帳(w)
    if B.末物 and (主, B.末物) in B.帳:
        return B.末物
    己 = sorted({k[1] for k in B.帳 if k[0] == 主})
    return 己[0] if len(己) == 1 else None

def _九之前後來現在(w, t):
    if not 九開('之前後來現在'):
        return False
    m = re.fullmatch('After (?P<v>[a-z]+ing)(?: (?P<prt>away|out|up))? (?P<n>' + _NUM + ')(?: (?!(?:away|out|up)(?:,| ))(?P<x>' + _九物 + '))?(?: (?P<prt2>away|out|up))?, ' + _SUBJ + ' (?:now |still |only )?(?:has|have) (?P<m>' + _NUM + ')(?: (?P<x2>' + _九物 + '))?(?: left)?', t)
    if not m:
        return False
    v, prt = (m.group('v'), m.group('prt') or m.group('prt2') or '')
    類 = _動類(v, prt)
    if 類 not in ('+', '-'):
        return False
    主 = _主(w, m.group('s'))
    物 = _物(m.group('x') or m.group('x2')) if m.group('x') or m.group('x2') else _九己物(w, 主)
    if not 物:
        return False
    w.寫(f"短句：（降級表 #12 之前／後來／現在：After {v} … → 事件 {_lem(v)} {m.group('n')}，之後現在有 {m.group('m')}）")
    _事件(w, 主, 物, v, _字(w, m.group('n')), 類)
    _狀(w, 主, 物, _字(w, m.group('m')), 0, 現=True)
    return True

def _九比例段(w, 主, 段, 前物, 起帳=None):
    B = _帳(w)
    mm = re.fullmatch('(?P<f>' + _九分 + ') of (?:(?:her|his|their|its|the|my|our) )?(?P<x>remainder|rest|money|what (?:she|he|they|it|i|we) (?:had|has)(?: left)?|' + _九物 + ")(?: (?:on|for|to|at|in) [a-z][a-z\\-' ]*)?", 段)
    if mm and 九開('剩餘分配'):
        f = _九分值.get(mm.group('f').lower()) or Fraction(mm.group('f'))
        x = mm.group('x')
        if 開('鬆讀'):
            x, 前物 = _四七零積木.剩餘指代(x, 前物)
        if x in ('remainder', 'rest') or x.startswith('what '):
            物 = 前物 or _九己物(w, 主)
        else:
            物 = _物(x)
        if not 物:
            return None
        k = _找帳(w, 主, 物, 開新=False)
        if k is None:
            return None
        if x in ('remainder', 'rest') or x.startswith('what '):
            return (k[1], 乘(B.帳[k], f), f"{mm.group('f')} of 當下剩的")
        return (k[1], 乘((起帳 or {}).get(k, B.帳[k]), f), f"{mm.group('f')} of {x}（這句開頭時的量）")
    mm = re.fullmatch('(?P<k>twice|double|triple|half|\\d+(?:\\.\\d+)? times) (?:the number|the amount|as many|as much)(?: of (?P<x>' + _九物 + '))?(?: as)? (?:that )?(?:she|he|they|it|i|we) (?:had|has|already had)', 段)
    if mm and 九開('比例事件'):
        k倍 = _九倍(mm.group('k'))
        物 = _物(mm.group('x')) if mm.group('x') else 前物 or _九己物(w, 主)
        if k倍 is None or not 物:
            return None
        k = _找帳(w, 主, 物, 開新=False)
        if k is None:
            return None
        return (k[1], 乘(B.帳[k], k倍), f"{mm.group('k')} × 當時有的")
    return None

def _九比例事件(w, t):
    if not (九開('剩餘分配') or 九開('比例事件')):
        return False
    m = re.fullmatch(_SUBJ + ' (?P<v>[a-z]+)(?: (?P<prt>away|out|up))? (?P<rest>.+)', t)
    if not m:
        return False
    主 = _主(w, m.group('s'))
    段們 = re.split(',? and (?:then )?|, then ', m.group('rest'))
    計 = []
    v0, prt0 = (m.group('v'), m.group('prt') or '')
    前物 = None
    for i, 段 in enumerate(段們):
        v, prt = (v0, prt0)
        if i:
            mv = re.fullmatch('(?P<v>[a-z]+)(?: (?P<prt>away|out|up))? (?P<x>(?:' + _九分 + '|twice|double|triple|\\d+ times) .+)', 段)
            if mv and _動類(mv.group('v'), mv.group('prt') or '') in ('+', '-'):
                v, prt, 段 = (mv.group('v'), mv.group('prt') or '', mv.group('x'))
        類 = _動類(v, prt)
        if 類 not in ('+', '-'):
            return False
        計.append((v, 類, 段))
    if not any((re.match('(?:' + _九分 + ') of |(?:twice|double|triple|half|\\d+ times) (?:the number|the amount|as many|as much)', 段) for _, _, 段 in 計)):
        return False
    快 = _快(w)
    起帳 = dict(_帳(w).帳)
    for v, 類, 段 in 計:
        r = _九比例段(w, 主, 段, 前物, 起帳)
        if r is None:
            _還(w, 快)
            return False
        物, 量, 說 = r
        w.寫(f'短句：（降級表 #13／#18：{主} {_lem(v)} {說} → 量＝{_顯式(量, w)}）')
        _事件(w, 主, 物, v, 量, 類)
        前物 = 物
    return True

def _九倍再加減(w, t):
    if not 九開('倍再加減'):
        return False
    m = re.fullmatch(_SUBJ + ' (?:has|have|had|owns|is|are|was|were) (?P<n>' + _NUM + ') (?P<d>more|fewer|less)(?: (?P<x>' + _九物 + '))? than (?P<k>twice|triple|half|\\d+(?:\\.\\d+)? times) (?:as (?:many|much)(?: (?P<x2>' + _九物 + '))? as|the number of(?: (?P<x3>' + _九物 + '))?(?: that)?) (?P<r>[A-Z][a-z]+|him|her)(?: (?:has|have|had|does|did))?', t)
    if not m:
        return False
    B = _帳(w)
    主 = _主(w, m.group('s'))
    R = _主(w, m.group('r'), 排除=主)
    x = m.group('x') or m.group('x2') or m.group('x3')
    物 = _物(x) if x else B.末物
    k = _九倍(m.group('k'))
    if not 物 or k is None:
        return False
    kR = _找帳(w, R, 物)
    sgn = _比詞[m.group('d')]
    n = _字(w, m.group('n'))
    _比帳(w, 主, 物, 加(乘(B.帳[kR], k), n, sgn), f"（降級表 #15：than 定括號，先倍再加減）{主} 的 {物} = {m.group('k')} ×【{R}】 {('+' if sgn > 0 else '−')} {m.group('n')}")
    return True

def _九先前移轉倍率(w, t):
    if not 九開('先前移轉倍率'):
        return False
    m = re.fullmatch('(?P<給者>' + _NAME + ') (?:also )?(?P<動詞>gives|gave) (?P<受者>' + _NAME + ') (?P<倍>twice|double|triple|half|\\d+(?:\\.\\d+)? times) the number of (?P<物>' + _九物 + ') (?:that )?(?P<前給者>' + _NAME + ') gave (?:to )?(?P<前受者>him|her|' + _NAME + ')', t)
    if not m or not hasattr(w, '帳'):
        return False
    倍率 = _九倍(m.group('倍'))
    物 = _物(m.group('物'))
    給者, 受者 = (m.group('給者').lower(), m.group('受者').lower())
    前給者, 前受者 = (m.group('前給者').lower(), m.group('前受者').lower())
    if 倍率 is None or 倍率 <= 0 or (not 物) or (給者 == 受者):
        return False
    前事件們 = [e for e in w.帳.事 if e['主'] == 前給者 and e['物'] == 物 and (e['動'] == 'give') and (e['類'] == '-') and e['對方']]
    if 前受者 in ('him', 'her'):
        性 = 'm' if 前受者 == 'him' else 'f'
        if _性(w, 受者) not in (性, None) or {e['對方'] for e in 前事件們} != {受者}:
            return False
        前受者 = 受者
    前事件們 = [e for e in 前事件們 if e['對方'] == 前受者]
    if len(前事件們) != 1:
        return False
    前量 = 前事件們[0]['量']
    量 = _積(w, _字(w, 倍率), 前量)
    w.目的動 = None
    w.已見人.update((給者, 受者))
    w.寫(f"短句：{給者} 給 {受者} 的 {物} = {m.group('倍')} × {前給者} 先前給 {前受者} 的 {_顯式(前量, w)}")
    _事件(w, 給者, 物, m.group('動詞'), 量, '-', 受者)
    return True

def 讀九(w, t):
    for f in (_九之前後來現在, _九倍再加減, _九比例事件, _九先前移轉倍率):
        if f(w, t):
            return True
    return False
_十小品方向 = {'off': '離', 'out': '離', 'away': '離', 'down': '離', 'on': '到', 'in': '到', 'aboard': '到', 'into': '到', 'onto': '到'}
_十輕動 = {'get', 'take', 'put', 'step', 'climb', 'jump', 'hop', 'go', 'come', 'walk', 'move', 'pull', 'fall', 'run'}

def _十數量主詞移動(w, t):
    if not 十開('數量主詞移動'):
        return False
    未開 = os.environ.get('讀英文二十二未知事件') != '0'
    m = re.fullmatch('(?:(?P<tp>(?:At|On|In|During|After|Later|Then|Finally' + ('|By' if 未開 else '') + ")(?: [a-z][a-z' ]*?)?),? )?(?P<n>" + _NUM + ('|[Ss]ome|[Aa] certain number of|[Aa] number of|[Aa]n unknown number of' if 未開 else '') + ") (?:more |other |of the |of them )?(?P<x>(?!(?:are|were|is|was|have|had)\\b)[a-z][a-z\\-]*)? (?:(?:are|were|is|was|have been|had been) )?(?P<v>[a-z]+)(?: (?P<prt>off|out|away|down|on|in|aboard|into|onto))?(?: (?:at|from|of|in|into|on|onto|to|during|after|before|the|this|that) [a-z][a-z' ]*)?", t)
    if not m:
        return False
    v, prt = (m.group('v'), m.group('prt') or '')
    if v in ('has', 'have', 'had', 'are', 'were', 'is', 'was', 'more', 'each', 'left') and (not (v == 'left' and (not prt))):
        return False
    類 = _動類(v, prt)
    if 類 is None and prt and (_lem(v) in _十輕動):
        類 = _十小品方向.get(prt)
    if 類 not in ('+', '-', '到', '離'):
        return False
    添 = re.match('\\S+ more ', t[m.start('n'):]) and _lem(v) in ('buy', 'purchase') and (os.environ.get('讀英文三十二添買') != '0')
    if 添:
        w.寫(f'短句：（被動 {v}＋more：持有者添進）')
    elif 類 == '+' and _lem(v) in ('buy', 'purchase') and re.search(' (?:are|were|is|was|have been|had been) ' + v + '\\b', t) and 開('二六被買'):
        類 = '-'
        w.寫(f'短句：（被動 {v}：外人買走，持有者減）')
    elif 類 in ('+', '-') and (not prt) and (os.environ.get('讀英文二十二被動方向') != '0') and re.search(' (?:are|were|is|was|have been|had been|has been) ' + v + '\\b', t):
        import 英文讀解_六三 as _六三
        import 事件框架 as _框
        方 = _六三.被動方向(_六三.查概念(_lem(v), {'有from': ' from ' in t}) or _框.動詞概念(_lem(v))[0])
        if 方 and 方 != 類:
            類 = 方
            w.寫(f"短句：（被動 {v}：持有者那端{('加' if 方 == '+' else '減')}（概念表移轉列））")
    B = _帳(w)
    x = m.group('x')
    物 = _物(x) if x else B.末物
    if not 物:
        return False
    持 = sorted({k for k in B.帳 if k[1] == 物 or _頭(k[1]) == _頭(物)})
    if len(持) != 1:
        return False
    主, 帳物 = 持[0]
    if not (未開 and re.fullmatch('(?i)some|an? (?:certain |unknown )?number of', m.group('n'))):
        量 = _字(w, m.group('n'))
    else:
        a = w.新('a')
        量 = 變(a)
        w.寫(f"短句：未知量 set {a}（{m.group('n')}）")
    w.寫(f"短句：（數量當主詞：{m.group('n')} {帳物} {v}{(' ' + prt if prt else '')} → {主} 的 {帳物} {('加' if 類 in ('+', '到') else '減')}）")
    _事件(w, 主, 帳物, v, 量, '+' if 類 in ('+', '到') else '-')
    if 未開 and m.group('tp'):
        B.事[-1]['時詞'] = re.sub('^\\w+ (?:the )?', '', m.group('tp')).lower()
    return True

def _十句面(w, t):
    if not 十開('句面'):
        return False
    m = re.match('^(?:And|But|So|Also|Then),? (?P<r>.+)$', t)
    if m:
        r = m.group('r')
        return ('再讀', r[0].upper() + r[1:])
    m = re.fullmatch(_SUBJ + ' (?:was|were|is|are) [a-z]+ing\\b[^,]*? and (?:then )?(?P<v>had|has|have) (?P<r>' + _NUM + ' .+)', t)
    if m:
        w.寫(f"短句：（{m.group('s')} 正在做的事只當場景，留下「{m.group('s')} {m.group('v')} {m.group('r')}」）")
        return ('再讀', f"{m.group('s')} {m.group('v')} {m.group('r')}")
    t2 = re.sub('\\b(?:also|extra|additional) ', '', t)
    if t2 != t:
        return ('再讀', t2)
    B = _帳(w)
    物 = B.末物
    m = re.fullmatch('(?P<h>.*?\\b(?:[a-z]+ed|got|ate|won|took|gave|sold|bought|made|found|caught|ran|spent|lost|threw|drew|brought|put|read|swam|rode|grew|wrote|him|her|them) )(?P<n>' + _NUM + '|some)(?P<k> more| of them| of those)', t)
    if m and 物:
        w.寫(f"短句：（{m.group('n')}{m.group('k')} 後面省略了物 → 補回前文的 {物}）")
        return ('再讀', f"{m.group('h')}{m.group('n')}{(' more' if 'more' in m.group('k') else '')} {物}")
    m = re.fullmatch(_SUBJ + ' (?P<v>gave|gives|give|donated|donates|sent|sends|handed|hands|lent|lends|paid|pays|sold|sells|threw|throws) (?P<r>(?:his|her|their|my|the|a|an) (?:[a-z]+ ){0,2}?[a-z]+|[A-Z][a-z]+|him|her|them) (?P<n>' + _NUM + '|some more|some) (?P<x>[a-z][a-z\\- ]*)', t)
    if m:
        r, n = (m.group('r'), m.group('n'))
        if r in ('him', 'her'):
            try:
                r = _主(w, r, 排除=_主(w, m.group('s'))).capitalize()
            except 拒:
                return False
        n = 'some' if n == 'some more' else n
        return ('再讀', f"{m.group('s')} {m.group('v')} {n} {m.group('x')} to {r}")
    return False

def 讀十(w, t):
    for f in (_十數量主詞移動, _十句面):
        r = f(w, t)
        if r:
            return r
    return False

def _讀十三先(w, t):
    return 讀十三先(w, t)

def _讀十三後(w, t):
    return 讀十三後(w, t)
_讀們 = (('十三任', _讀十三先), ('十二任', 讀十二先), ('七任', 讀七先), ('頻率', 讀頻率), ('序數', 讀序數), ('群組', 讀群組), ('步驟', 讀步驟), ('屬性', 讀屬性), ('子集', 讀子集), ('交易', 讀交易), ('平均', 讀平均), ('速率', 讀速率), ('每份', 讀每份), ('六任', 讀六), ('帳本', 讀帳本), ('七任', 讀七), ('九任', 讀九), ('十任', 讀十), ('十一任', 讀十一), ('十二任', 讀十二), ('十三任', _讀十三後))
_讀們 = (('二一剛好夠', 讀二一剛好夠),) + _讀們

def _問十三先(w, q):
    return 問十三先(w, q)
_問們 = (問二分補集, 問分割部分, 問平分餘, 問容器合計, _問十三先, 問十二先, 問七先, 問頻率, 問序數, 問加總, 問步驟, 問屬性, 問子集, 問交易, 問平均, 問期事件, 問速率, 問每份, 問差, 問帳本, 問六, 問七, 問十一, 問十二)
_說型 = {'S': "(?:(?:[Tt]he|[Aa]n?|[Hh]is|[Hh]er|[Tt]heir|[Mm]y|[Oo]ur) )?(?:[A-Za-z']+ ){0,6}?[A-Za-z']+", 'N': '(?:\\$ ?)?\\d[\\d,]*(?:\\.\\d+)?|an?|one', 'X': '[a-z]+(?: [a-z]+){0,5}?', 'U': '(?:hour|minute|second|day|week|month|year|night)s?', 'per': '(?:a|an|per|each|every)', 'V': '[a-z]+', 'R': '.+'}
_說類 = {'N': 'N', 'D': 'N', 'M': 'N', 'X': 'X', 'Y': 'X', 'U': 'U', 'S': 'S', 'V': 'V', 'R': 'R', 'per': 'per', 'n': 'N', 'r': 'N'}
_說停 = {'of', 'the', 'a', 'an', 'his', 'her', 'their', 'its', 'all', 'total', 'these', 'those', 'them', 'in', 'on'}

class _說缺(Exception):
    pass

def _十五開(x):
    return 開(x) and os.environ.get('英文讀解_十五任', '1') != '0'

def _十八開():
    return '--不要讀解_十八帳本' not in sys.argv

def _說表():
    import 引擎規則資料 as 版
    if 版.現用() is not None:
        rows = _說表全()
        if os.environ.get('英文讀解_三九無') == '1' or not 開('三九說法'):
            return [r for r in rows if '讀英文三九' not in r['族']]
        for 開關, 族 in (('二八說法', '二八'), ('二六說法', '二六'), ('二五說法', '二五'), ('二十帳本', '二十')):
            if not 開(開關):
                return [r for r in rows if f'讀英文{族}' not in r['族']]
        if not 開('十九帳本'):
            rows = [r for r in rows if '讀英文十九' not in r['族']]
        if not _十八開():
            rows = [r for r in rows if '讀英文十八' not in r['族']]
        return rows
    if os.environ.get('英文讀解_三九無') == '1' or not 開('三九說法'):
        if not hasattr(_說表, '快無三九'):
            _說表.快無三九 = [r for r in _說表全() if '讀英文三九' not in r['族']]
        return _說表.快無三九
    if not 開('二八說法'):
        if not hasattr(_說表, '快無二八'):
            _說表.快無二八 = [r for r in _說表全() if '讀英文二八' not in r['族']]
        return _說表.快無二八
    if not 開('二六說法'):
        if not hasattr(_說表, '快無二六'):
            _說表.快無二六 = [r for r in _說表全() if '讀英文二六' not in r['族']]
        return _說表.快無二六
    if not 開('二五說法'):
        if not hasattr(_說表, '快無二五'):
            _說表.快無二五 = [r for r in _說表全() if '讀英文二五' not in r['族']]
        return _說表.快無二五
    if not 開('二十帳本'):
        if not hasattr(_說表, '快無二十'):
            _說表.快無二十 = [r for r in _說表全() if '讀英文二十' not in r['族']]
        return _說表.快無二十
    if not 開('十九帳本'):
        if not hasattr(_說表, '快無十九'):
            _說表.快無十九 = [r for r in (_說表全() if _十八開() else [r for r in _說表全() if '讀英文十八' not in r['族']]) if '讀英文十九' not in r['族']]
        return _說表.快無十九
    if not _十八開():
        if not hasattr(_說表, '快無十八'):
            _說表.快無十八 = [r for r in _說表全() if '讀英文十八' not in r['族']]
        return _說表.快無十八
    return _說表全()

def _編譯說表(資料列):
    rows = []
    for d in 資料列:
        if d.get('線') == 'A1':
            continue
        pat = 概念詞.展開佔位(d['說法'], d.get('起點舊'))
        pat = pat.replace('{主}', _SUBJ).replace('{帳本時名}', _時名).replace('{帳本場所}', _場)
        pat = re.sub('\\{數([a-z])\\}', lambda m: f'(?P<{m.group(1)}>{_NUM})', pat)
        pat = re.sub('\\{(per|[A-Z])(\\d?)\\}', lambda m: f'(?P<{m.group(1)}{m.group(2)}>{_說型[_說類[m.group(1)]]})', pat)
        rows.append(dict(d, re=re.compile(pat, 0 if d.get('大小寫') == '分' else re.I)))
    return rows

def _說表全():
    import 引擎規則資料 as 版
    概版 = 概念詞.版()
    if 版.現用() is not None:
        return 版.快取(f'英文讀解.說表全{概版}', lambda: _編譯說表(版.逐列(版.說法)))
    if getattr(_說表全, '概版', None) != 概版:
        import json
        try:
            with open(os.path.join(_HERE, '英文階梯', '說法表.jsonl'), encoding='utf-8') as f:
                _說表全.快 = _編譯說表((json.loads(line) for line in f if line.strip()))
        except Exception:
            _說表全.快 = []
        _說表全.概版 = 概版
    return _說表全.快

def _說動們(s):
    return [(m.group(1), [a.strip() for a in m.group(2).split(',') if a.strip()]) for m in re.finditer('([^\\s;()]+)\\(([^)]*)\\)', s)]

def _說鍵(x):
    return tuple((_單(t) for t in re.findall('[a-z]+', (x or '').lower()) if t not in _說停))

def _說態(w):
    if not hasattr(w, '說'):
        w.說 = dict(率=[], 量=[], 期=None, 含={})
    return w.說

def _說數(w, s):
    s = (s or '').replace('$', '').replace(',', '').strip()
    return _字(w, '1' if s.lower() in ('a', 'an') else s)

def _說配(k, 候們):
    if not k or k == ('*',):
        return 候們 if len(候們) == 1 else []
    同 = [c for c in 候們 if set(c['k']) == set(k)]
    if 同:
        return 同
    下 = [c for c in 候們 if set(k) < set(c['k'])]
    if 下:
        return 下
    上 = [c for c in 候們 if c['k'] and set(c['k']) < set(k)]
    if len(上) == 1:
        return 上
    頭 = [c for c in 候們 if c['k'] and c['k'][-1] == k[-1]]
    return 頭 if len(頭) == 1 else []

def _說活(w, 式):
    if isinstance(式, tuple):
        return all((_說活(w, x) for x in 式[1:]))
    return isinstance(式, dict) and all((k == 1 or k in w.字 for k in 式))

def _說合(tot, e):
    if not tot:
        return e
    if isinstance(tot, dict) and isinstance(e, dict):
        return 加(tot, e)
    return ('和', tot, e)

def _說率們(w):
    S = _說態(w)
    rs = [c for c in S['率'] if _說活(w, c.get('活', c['式']))]
    V = getattr(w, '速', None)
    if V and V.get('率') and V.get('x') and (not _四七零積木.流向止錯(w, V)):
        tot = {}
        for r in V['率']:
            tot = 加(tot, r)
        rs.append(dict(k=_說鍵(V['x']), x=V['x'], 式=tot, u=_期根(V['u']), 動=V.get('動')))
    耗 = getattr(w, '耗', None)
    if 耗:
        rs.append(dict(k=_說鍵(耗['物']), x=耗['物'], 式=耗['率'], u=_期根(耗['期']), 動='use'))
    return rs

def _說取率(w, X):
    rs = _說率們(w)
    部 = [p for p in re.split(',? and |, ', X or '*') if p.strip()]
    if len(部) > 1:
        out = [_說取率(w, p) for p in 部]
        if len({o[1] for o in out}) != 1 or any((isinstance(o[0], tuple) for o in out)):
            raise _說缺('率的期單位不同')
        tot = {}
        for o in out:
            tot = 加(tot, o[0])
        return (tot, out[0][1], out[0][2], '＋'.join((o[3] for o in out)))
    中 = _說配(_說鍵(X) if X != '*' else ('*',), rs)
    if 中:
        if len({c['u'] for c in 中}) != 1:
            raise _說缺('率的期單位不同')
        tot = {}
        for c in 中:
            tot = 加(tot, c['式'])
        return (tot, 中[0]['u'], 中[0].get('動'), '＋'.join((c['x'] for c in 中)))
    k = _說鍵(X)
    for c in rs:
        含 = _說態(w)['含'].get(c['k'])
        if 含 and k and _說活(w, 含[0]) and (set(含[1]) == set(k) or 含[1][-1] == k[-1]):
            return (('積', c['式'], 含[0]), c['u'], c.get('動'), f"{c['x']}×每個含 {含[2]}")
    raise _說缺(f'沒有 {X} 的率')

def _說取量(w, X, 時=None):
    S = _說態(w)
    候 = [c for c in S['量'] if (not 時 or c.get('時') == 時.lower()) and _說活(w, c['式'])]
    中 = _說配(_說鍵(X), 候) if X != '*' else 候
    if 中:
        tot = {}
        for c in 中:
            tot = _說合(tot, c['式'])
        return tot
    V = getattr(w, '速', None)
    if V and V.get('總') is not None and (X == '*' or _說配(_說鍵(X), [dict(k=_說鍵(V.get('x')))])):
        return V['總']
    B = _帳(w)
    if X == '*':
        rs = _說率們(w)
        if len(rs) != 1:
            raise _說缺('總量不明')
        頭 = rs[0]['k'][-1] if rs[0]['k'] else None
        帳們 = [v for kk, v in B.帳.items() if 頭 and _單(_頭(kk[1])) == 頭]
    else:
        帳們 = [c['式'] for c in _說配(_說鍵(X), [dict(k=_說鍵(kk[1]), 式=v) for kk, v in B.帳.items()])]
    if not 帳們:
        raise _說缺(f'沒有 {X} 的總量')
    tot = {}
    for v in 帳們:
        tot = 加(tot, v)
    return tot

def _說期(w):
    S = _說態(w)
    if S['期'] and _說活(w, S['期'][0]):
        return S['期']
    if getattr(w, '期長', None):
        return w.期長
    raise _說缺('沒有期數')

def _段長同人(w, s):
    V = getattr(w, '速', None)
    主 = V.get('主') if V else None
    if not 主 or not s:
        return True
    s = re.sub('^(?:If|When) ', '', s.strip()).split()[0]
    if re.fullmatch('[A-Z][a-z]+', s) and s.lower() not in _FN:
        對 = s.lower()
    elif s.lower() in ('he', 'she'):
        try:
            對 = _主(w, s)
        except 拒:
            return True
    else:
        return True
    if 對 != 主:
        w.寫(f'短句：（速率綁人）速率是 {主} 的，每期時長是 {對} 的 → 不同人，不相乘')
        return False
    return True

def _說讀做(w, 動們, g, t0):
    S = _說態(w)
    v = lambda a: g.get(a) if a in g else ' '.join((g.get(x, x) for x in a.split())) if ' ' in a else a
    行 = []
    for 名, 參 in 動們:
        a = [v(x) for x in 參]
        if 名 == '再讀':
            if len(a) > 1:
                k0 = _快(w)
                if all((_試讀(w, x, f'短句：（說法表：{t0} → 第 {i + 1} 段 {x}）') for i, x in enumerate(a))):
                    return True
                _還(w, k0)
                return False
            return _試讀(w, a[0], f'短句：（說法表：{t0} → 只讀 {a[0]}）')
        if 名 == '速設':
            s, V, n, x, r_, x2, u = a[:7]
            if _單(x) != _單(x2) or getattr(w, '速', None) is not None or (not _十四開('速率模擬')):
                return False
            主 = _主(w, s)
            x = _單(x)
            w.速 = dict(率=[_字(w, r_)], 總=_字(w, n), 量={}, x=x, u=_期根(u), 段=0, 動=_lem(V), 主=主)
            w.寫(f'短句：（速率模擬）{主} 每 {_期根(u)} {V} {r_} {x}（每期一次的事件），總量 {n} {x}')
            return True
        if 名 == '有':
            return _試讀(w, f'{a[0]} has {a[1]} {a[2]}', f'短句：（說法表：{t0} → 有({a[0]}, {a[1]}, {a[2]})）')
        if 名 == '率':
            S['率'].append(dict(k=_說鍵(a[0]), x=a[0], 式=_說數(w, a[1]), u=_期根(a[2]), 動=_lem(a[3]) if len(a) > 3 and a[3] else None))
            行.append(f'每 {_期根(a[2])} 一次事件，每次 {a[1]} {a[0]}')
        elif 名 == '率段':
            r = w.新('r')
            n_, d_ = (_說數(w, a[1]), _說數(w, a[2]))
            w.eqs.append(加(_積(w, d_, 變(r)), n_, -1))
            S['率'].append(dict(k=_說鍵(a[0]), x=a[0], 式=變(r), 活=加(n_, d_), u=_期根(a[3]), 動=_lem(a[4]) if len(a) > 4 and a[4] else None))
            行.append(f'{a[2]} {_期根(a[3])} 做 {a[1]} {a[0]} → 每 {_期根(a[3])} 的率 {r}：{a[2]}×{r}＝{a[1]}')
        elif 名 == '量':
            S['量'].append(dict(k=_說鍵(a[0]), x=a[0], 式=_說數(w, a[1]), 時=a[2].lower() if len(a) > 2 and a[2] else None))
            行.append(f'{a[0]} 的量 {a[1]}' + (f'（{a[2]}）' if len(a) > 2 and a[2] else ''))
        elif 名 == '期':
            S['期'] = (_說數(w, a[0]), _期根(a[1]))
            w.期長 = S['期']
            行.append(f'事件持續 {a[0]} {_期根(a[1])}')
        elif 名 == '狀':
            _狀(w, a[0], a[1], _說數(w, a[2]), t0)
            行.append(f'{a[0]} 有 {a[2]} {a[1]}')
        elif 名 == '段量':
            S['量'].append(dict(k=_說鍵(a[0]), x=a[0], 式=('積', _說數(w, a[1]), _說數(w, a[2])), 時=f"段{len(S['量'])}"))
            行.append(f'這一段 {a[2]} {_期根(a[3])}，每 {_期根(a[3])} {a[0]} {a[1]} → 段量＝{a[1]}×{a[2]}')
        elif 名 == '含':
            S['含'][_說鍵(a[0])] = (_說數(w, a[1]), _說鍵(a[2]), a[2])
            行.append(f'每個 {a[0]} 含 {a[1]} {a[2]}')
        elif 名 == '減率':
            中 = _說配(_說鍵(a[0]), S['率']) or S['率'][-1:]
            if len(中) != 1:
                return False
            中[0]['式'] = 加(中[0]['式'], _說數(w, a[1]), -1)
            行.append(f'每期 {a[0]} 少 {a[1]}')
        elif 名 == '背景':
            行.append(f'（{a[0]}：只當背景，不是數量）')
        elif 名 == '子集':
            對 = _二分對(a[2].lower())
            if not 對:
                return False
            S.setdefault('子', {})[_說鍵(a[0])] = (_說數(w, a[1]), a[2].lower(), 對)
            行.append(f"{a[0]} 裡 {a[1]} 個是 {a[2]}（二分屬性子集，另一邊＝{'／'.join(sorted(對[1]))}；查 知識庫\\二分屬性.json）")
        elif 名 == '段長':
            if 開('二二速率綁人') and (not _段長同人(w, g.get('S'))):
                return False
            S['段'] = (a[0], _期根(a[1]), _期根(a[2]))
            行.append(f'每 {_期根(a[2])} 只做 {a[0]} {_期根(a[1])}（每期的事件時長；所求時速率模擬從題文取用）')
        elif 名 in ('場量', '場動', '存', '部分', '剪', '事', '餘', '部分比'):
            r = _十七帳動作(w, 名, a, t0)
            if r is False:
                return False
            行.append(r)
    w.寫(f'短句：（說法表）{t0} → ' + '；'.join(行))
    return True

def _十七開():
    return _十五開('帳本動作')

def _十七量(w, n):
    if (n or '').lower() in ('some', 'several'):
        a = w.新('a')
        w.寫(f'短句：未知量 set {a}（{n}）')
        return 變(a)
    return _說數(w, n)

def _十七場帳(w, L, X):
    B = _帳(w)
    物 = _物(X) if X != '*' else None
    場 = '@' + _物(L) if L != '*' else None
    合 = lambda k: 物 is None or k[1] == 物 or _頭(k[1]) == _頭(物)
    ks = [k for k in B.帳 if k[0] == 場 and 合(k)]
    if len(ks) == 1:
        return ks[0]
    if ks:
        raise _說缺(f'{場} 的 {物} 對到多本帳')
    ks = [k for k in B.帳 if k[0].startswith('@') and 合(k)]
    if len(ks) == 1:
        w.寫(f"【推測】{場 or '容器'} ＝ {ks[0][0]}（帳上唯一放 {物 or ks[0][1]} 的場所）")
        return ks[0]
    if ks:
        raise _說缺(f'{物} 在多個場所')
    return None

def _十七帳動作(w, 名, a, t0):
    if not _十七開():
        return False
    B = _帳(w)
    try:
        if 名 == '場量':
            L, X, N = (a[0], a[1], a[2])
            時 = a[3] if len(a) > 3 else ''
            k = _十七場帳(w, L, X)
            if k is None and '*' in (L, X):
                return False
            量 = _十七量(w, N)
            if k is None:
                場, 物 = ('@' + _物(L), _物(X))
                _狀(w, 場, 物, 量, t0, 現=時 != '起')
                B.末場 = 場
                return f"{場} 的 {物}（{時 or '此時'}）＝ {N}"
            if 時 == '起':
                w.eqs.append(加(B.初[k], 量, -1))
                return f'{k[0]} 的 {k[1]} 起點 ＝ {N}'
            w.eqs.append(加(B.帳[k], 量, -1))
            B.末物 = k[1]
            return f'（後來）{k[0]} 的 {k[1]} ＝ {N}'
        if 名 == '場動':
            L, X, N, 向 = (a[0], a[1], a[2], a[3])
            k = _十七場帳(w, L, X)
            if k is None and '*' in (L, X):
                return False
            主, 物 = k if k else ('@' + _物(L), _物(X))
            量 = _十七量(w, N)
            進 = 向 in ('on', '+', 'in', 'into', 'aboard')
            _事件(w, 主, 物, 'get ' + ('on' if 進 else 'off'), 量, '+' if 進 else '-')
            B.事[-1]['十三向'] = 'on' if 進 else 'off'
            return f"{主} 的 {物} {('進' if 進 else '出')} {N}"
        if 名 == '存':
            s = re.sub("'s?$", '', a[0].strip())
            主 = _主(w, s)
            w.已見人.add(主)
            時 = a[3] if len(a) > 3 else ''
            物 = _物(a[2])
            k = _找帳(w, 主, 物, 開新=False) if _十八開() else None
            if len(a) > 4 and a[4] == '對帳' and (not (k and k[1] != 物)):
                return False
            if k:
                物 = k[1]
            量 = _十七量(w, a[1])
            if 時 == '起' and (主, 物) in B.帳:
                w.eqs.append(加(B.初[主, 物], 量, -1))
            else:
                _狀(w, 主, 物, 量, t0, 現=時 == '現')
            return f"{主} 的 {物}（{時 or '此時'}）＝ {a[1]}"
        if 名 == '剪':
            return _十七剪(w, a, t0)
        if 名 == '事':
            s = re.sub("'s?$", '', a[0].strip())
            主 = _主(w, s)
            V = _lem(a[1].split()[0])
            類 = '-' if V in _詞們('失動詞') or V in ('sell', 'lose', 'give', 'spend', 'use', 'eat', 'throw') else '+' if V in _詞們('得動詞') or V in ('buy', 'get', 'find', 'add', 'receive', 'win', 'earn', 'bring') else None
            if 類 is None:
                return False
            X = a[3] if len(a) > 3 else '*'
            if X == '*':
                ks = [k for k in B.帳 if k[0] == 主]
                if len(ks) != 1:
                    return False
                物 = ks[0][1]
            else:
                物 = _物(X)
            量 = _十七量(w, a[2])
            _事件(w, 主, 物, V, 量, 類)
            return f"{主} {V} {a[2]} {物}（{('得' if 類 == '+' else '失')}）"
        if 名 == '餘':
            S = _說態(w)
            X = a[0] if a[0] not in ('them', '*') else S['量'][-1]['x'] if S['量'] else None
            if not X:
                return False
            S.setdefault('餘', {})[_說鍵(X)] = _lem(a[1])
            return f'{X} 其餘的是 {a[1]}'
        if 名 == '部分':
            X, N, V = (a[0], a[1], a[2])
            if X in ('them', '*'):
                S0 = _說態(w)
                if not S0['量']:
                    return False
                X = S0['量'][-1]['x']
            未 = V.startswith('未') or (len(a) > 3 and a[3] == '未')
            V = V[1:] if V.startswith('未') else V
            V = '未' + V if 未 else V
            V0 = _lem(V[1:] if 未 else V)
            S = _說態(w)
            S.setdefault('部', []).append(dict(k=_說鍵(X), x=X, 式=_說數(w, N), v=('未' if 未 else '') + V0))
            return f"{X} 裡 {('還沒' if 未 else '已經')} {V0} 的 ＝ {N}"
        if 名 == '部分比':
            X, F, V = (a[0], a[1], a[2])
            S0 = _說態(w)
            if X in ('them', '*') and (not B.帳) and 開('二八說法') and (len(S0['量']) == 1):
                k, 全 = (('@全', S0['量'][0]['x']), S0['量'][0]['式'])
            elif X not in ('them', '*') or len(B.帳) != 1:
                return False
            else:
                k = next(iter(B.帳))
                全 = B.帳[k]
            比 = _十九分數(w, F)
            if 比 is None:
                return False
            式 = 乘(全, 比) if not isinstance(比, tuple) else ('積', 比[1], 全)
            S = _說態(w)
            S.setdefault('比部', []).append(dict(k=k, 全=全, 式=式, v=' '.join(V.lower().split())))
            return f'{k[0]} 的 {k[1]} 裡 {V} 的 ＝ {F} × 全部'
    except _說缺:
        return False
    except 拒 as e:
        if str(e).startswith('矛盾'):
            raise
        return False
    return False

def _十七剪帳(w, X, U, 開新):
    B = _帳(w)
    u = _單(U) if U and U != '*' else None
    合u = lambda k: u is None or _單(k[1]) == u or _頭(k[1]) == u
    if X in ('it', '*', 'them'):
        ks = [k for k in B.帳 if 合u(k)]
    else:
        ks = [k for k in B.帳 if _頭(k[0]) == _頭(_物(X)) and 合u(k)]
    if len(ks) == 1:
        return ks[0]
    if ks:
        raise _說缺('剪：對到多本帳')
    if not 開新 or not u or X in ('it', '*', 'them'):
        raise _說缺('剪：沒有被剪的東西的帳')
    k = (_物(X), u)
    v = w.新('s')
    B.帳[k] = 變(v)
    B.初[k] = 變(v)
    w.寫(f'短句：{k[0]} 的 {u} 起長沒說：set {v}（缺資料，不預設）')
    return k

def _P70開():
    return os.environ.get('英文讀解_P70無') != '1' and os.environ.get('英文讀解_三八無') != '1'

def _十七剪(w, a, t0):
    B = _帳(w)
    X, U, 型, N = (a[0], a[1], a[2], a[3])
    基 = a[4] if len(a) > 4 else '當前'
    k = _十七剪帳(w, X, U, 開新=型 == '到')
    前 = B.帳[k]
    if 型 == '去比':
        p = Fraction(N.replace('%', '')) / 100
        基式 = B.初[k] if 基 == '原長' else 前
        去 = 乘(基式, p)
        說 = f"剪掉{('原長' if 基 == '原長' else '當前長度')}的 {N}%"
    elif 型 == '去':
        去 = _說數(w, N)
        說 = f'剪掉 {N}'
    elif 型 == '到':
        後 = _說數(w, N)
        try:
            已知 = 值(前, 解式(list(w.eqs) + [加(變(x), 常(c), -1) for x, c in w.字.items()]))
        except Exception:
            已知 = None
        if 已知 is not None and 已知 < Fraction(w.字[next(iter(後))]):
            w.寫(f'【矛盾】{k[0]} 起長 {已知} 比剪到的 {N} 還短（矛盾，不是缺資料）')
            raise 拒(f'矛盾：{k[0]} 剪到 {N}，但當前只有 {已知}')
        av = w.新('a')
        去 = 變(av)
        w.eqs.append(加(加(前, 去, -1), 後, -1))
        說 = f'剪到 {N}（剪掉的量 set {av}）'
    else:
        return False
    v = w.新('s')
    w.eqs.append(加(加(變(v), 前, -1), 去))
    B.帳[k] = 變(v)
    B.事.append(dict(主=k[0], 物=k[1], 動='cut', 量=去, 類='-', 對方=None, 句=0, 帳物=k[1], 前=前))
    B.末物, B.末主 = (k[1], k[0])
    return f'cut({k[0]}, {說}) → {v} = 前長 − 剪掉'

def _十七部分(w, X, V):
    S = _說態(w)
    候 = [c for c in S.get('部', []) if (c['v'] == V if V is not None else not c['v'].startswith('未')) and _說活(w, c['式'])]
    中 = _說配(_說鍵(X) if X != '*' else ('*',), 候)
    if not 中:
        raise _說缺(f'沒有 {V} 的 {X}')
    tot = {}
    for c in 中:
        tot = 加(tot, c['式'])
    return (tot, 中[0]['x'])

def _十七問(w, 名, a, 說, *, 剪去目單=None):
    B = _帳(w)
    if 名 == '場起':
        k = _十七場帳(w, a[0], a[1])
        if k is None:
            raise _說缺('沒有這個容器的帳')
        w.寫(f'所求：（說法表：帳本動作）{k[0]} 的 {k[1]} 起點（{說}）')
        return B.初[k]
    if 名 in ('場進', '場出'):
        k = _十七場帳(w, a[0], a[1] if len(a) > 1 else '*')
        if k is None:
            raise _說缺('沒有這個容器的帳')
        向 = '+' if 名 == '場進' else '-'
        事 = [e for e in B.事 if e['主'] == k[0] and e.get('帳物', e['物']) == k[1] and (e['類'] in ((向, '到') if 向 == '+' else (向, '離')))]
        if not 事:
            raise _說缺('容器沒有這個方向的事件')
        tot = {}
        for e in 事:
            tot = 加(tot, e['量'])
        w.寫(f"所求：（說法表：帳本動作）{k[0]} 的 {k[1]} {('進' if 向 == '+' else '出')}的量合計（{說}）")
        return tot
    if 名 == '場進減出':
        p = _十七問(w, '場進', a, 說)
        m = _十七問(w, '場出', a, 說)
        return 加(p, m, -1)
    if 名 in ('存現', '場現'):
        if 名 == '場現':
            k = _十七場帳(w, a[0], a[1])
        else:
            k = _找帳(w, _主(w, re.sub("'s?$", '', a[0])), _物(a[1]), 開新=False)
        if not k:
            raise _說缺('沒有這本帳')
        w.寫(f'所求：（說法表：帳本動作）{k[0]} 的 {k[1]} 現在（{說}）')
        return B.帳[k]
    if 名 == '量距':
        q1, q2 = (_說取量(w, a[0]), _說取量(w, a[1]))
        if not (isinstance(q1, dict) and isinstance(q2, dict)):
            raise _說缺('量不是線性式')
        v1 = v2 = None
        for 補 in ([], [變(v) for v, _, _ in getattr(w, '未起', [])]):
            try:
                解 = 解式(list(w.eqs) + [加(變(x), 常(c), -1) for x, c in w.字.items()] + 補)
                v1, v2 = (值(q1, 解), 值(q2, 解))
            except Exception:
                v1 = v2 = None
            if v1 is not None and v2 is not None:
                break
        if v1 is None or v2 is None:
            raise _說缺('差距：兩邊的值不定')
        w.寫(f'所求：（說法表：帳本動作）{a[0]} 和 {a[1]} 的差距（大的 − 小的；{說}）')
        return 加(q1, q2, -1) if v1 >= v2 else 加(q2, q1, -1)
    if 名 == '含積':
        S = _說態(w)
        外 = S['含'].get(_說鍵(a[0]))
        if not 外:
            raise _說缺('沒有外層容器的容量')
        內 = S['含'].get(外[1]) or next((v for kk, v in S['含'].items() if kk and 外[1] and (kk[-1] == 外[1][-1])), None)
        if not 內 and 外[1]:
            rs = [(k, e) for k, e in B.率.items() if _單(_頭(k[1])) == 外[1][-1] and _單(_頭(k[0])) == _單(_頭(a[1]))]
            if len(rs) == 1:
                內 = (rs[0][1], _說鍵(rs[0][0][0]), rs[0][0][0])
        if not 內 or not _說配(_說鍵(a[1]), [dict(k=內[1])]):
            raise _說缺('容量鏈接不上')
        w.寫(f'所求：（說法表：帳本動作）每 {a[0]} 放 {外[2]} 個、每個放 {內[2]} → 相乘（{說}）')
        return ('積', 外[0], 內[0])
    if 名 == '場和':
        tot = {}
        for X in a[1:]:
            k = _十七場帳(w, a[0], X)
            if not k:
                raise _說缺(f'沒有 {X} 的帳')
            tot = 加(tot, B.帳[k])
        w.寫(f"所求：（說法表：帳本動作）{a[0]} 的 {'＋'.join(a[1:])}（{說}）")
        return tot
    if 名 == '時差':
        q = []
        for T in a[1:3]:
            c = [x for x in _說態(w)['量'] if x.get('時') == T.lower() and _說配(_說鍵(a[0]), [x]) and _說活(w, x['式'])]
            if len(c) != 1 or not isinstance(c[0]['式'], dict):
                raise _說缺(f'時差：{T} 不是剛好一筆')
            q.append(c[0]['式'])
        w.寫(f'所求：（說法表：帳本動作）{a[1]} 的 {a[0]} − {a[2]} 的（{說}）')
        return 加(q[0], q[1], -1)
    if 名 == '動和':
        主 = _主(w, re.sub("'s?$", '', a[0]))
        V = _lem(a[1])
        事 = [e for e in B.事 if e['主'] == 主 and e['動'] == V]
        if len(事) < 2:
            raise _說缺('動和：事件不到兩筆')
        tot = {}
        for e in 事:
            tot = 加(tot, e['量'])
        w.寫(f'所求：（說法表：帳本動作）{主} {V} 的量相加（{說}）')
        return tot
    if 名 == '其餘':
        S = _說態(w)
        候 = [c for c in S.get('部', []) if c['k'] == _說鍵(a[0]) and _說活(w, c['式'])]
        全 = _說取量(w, a[0])
        if len(候) < 2 or not isinstance(全, dict):
            raise _說缺('其餘：部分或總量不在')
        tot = 全
        for c in 候:
            tot = 加(tot, c['式'], -1)
        w.寫(f'所求：（說法表：帳本動作）{a[0]} 總量 − 各部分（{說}）')
        return tot
    if 名 == '容斥補':
        S = _說態(w)
        部 = S.get('比部', [])
        both = [c for c in 部 if ' both ' in f" {c['v']} "]
        單 = [c for c in 部 if c not in both]
        if len(both) != 1 or len(單) != 2 or len({c['k'] for c in 部}) != 1:
            raise _說缺('容斥補：要剛好兩個單項＋一個兩項都')
        if not all((w0 in both[0]['v'] for c in 單 for w0 in c['v'].split()[1:])):
            raise _說缺('容斥補：兩項都 的那句沒提到兩個單項')
        k = 部[0]['k']
        w.寫(f"所求：（說法表：帳本動作）{k[0]} 的 {k[1]} −（{單[0]['v']} ＋ {單[1]['v']} − {both[0]['v']}）（容斥；{說}）")
        return ('減', 部[0]['全'], ('減', ('和', 單[0]['式'], 單[1]['式']), both[0]['式']))
    if 名 == '其一':
        S = _說態(w)
        候 = [c for c in S.get('部', []) if c['k'] == _說鍵(a[0]) and _說活(w, c['式'])]
        全 = _說取量(w, a[0])
        if len(候) != 1 or not isinstance(全, dict) or (len(a) > 1 and 候[0]['v'] == _lem(a[1])):
            raise _說缺('其一：要剛好一份已知、總量在、問的不是已知那份')
        w.寫(f"所求：（說法表：帳本動作）{a[0]} 總量 − {候[0]['v']} 那一份（{說}）")
        return 加(全, 候[0]['式'], -1)
    if 名 == '物和':
        X = _物(a[0])
        ks = [k for k in B.帳 if not k[0].startswith('@') and (k[1] == X or _頭(k[1]) == _頭(X)) and (k not in B.毒)]
        if len({k[0] for k in ks}) < 2 or len(ks) != len({k[0] for k in ks}):
            raise _說缺('物和：要剛好每人一本、至少兩人')
        tot = {}
        for k in ks:
            tot = 加(tot, B.帳[k])
        w.寫(f"所求：（說法表：帳本動作）{'＋'.join((k[0] for k in ks))} 的 {X}（{說}）")
        return tot
    if 名 == '量減':
        S = _說態(w)
        qs = []
        for X in a[:2]:
            c = [x for x in S['量'] if x['k'] == _說鍵(X) and _說活(w, x['式'])]
            if len(c) != 1 or not isinstance(c[0]['式'], dict):
                raise _說缺(f'量減：{X} 不是剛好一筆')
            qs.append(c[0]['式'])
        w.寫(f'所求：（說法表：帳本動作）{a[0]} − {a[1]}（{說}）')
        return 加(qs[0], qs[1], -1)
    if 名 == '存差':
        主 = _主(w, re.sub("'s?$", '', a[0]))
        k1, k2 = (_找帳(w, 主, _物(a[1]), 開新=False), _找帳(w, 主, _物(a[2]), 開新=False))
        if not k1 or not k2 or k1 == k2:
            raise _說缺('存差：兩本帳不齊')
        w.寫(f'所求：（說法表：帳本動作）{主} 現在的 {k1[1]} − {k2[1]}（{說}）')
        return 加(B.帳[k1], B.帳[k2], -1)
    if 名 == '還差':
        主 = _主(w, re.sub("'s?$", '', a[0]))
        k = _找帳(w, 主, 'dollar', 開新=False)
        價 = [c for c in _說態(w)['量'] if c['k'] == ('price',) and _說活(w, c['式'])]
        if not k or len(價) != 1:
            raise _說缺('還差：錢或價錢不在')
        w.寫(f'所求：（說法表：帳本動作）價錢 − {k[0]} 現在的錢（{說}）')
        return 加(價[0]['式'], B.帳[k], -1)
    if 名 == '存起':
        主 = _主(w, re.sub("'s?$", '', a[0]))
        k = _找帳(w, 主, _物(a[1]), 開新=False)
        if not k:
            raise _說缺('沒有這個人的帳')
        w.寫(f'所求：（說法表：帳本動作）{k[0]} 的 {k[1]} 起點（{說}）')
        return B.初[k]
    if 名 == '動差':
        主 = _主(w, re.sub("'s?$", '', a[0]))
        tots = []
        for V in (_lem(a[1]), _lem(a[2])):
            事 = [e for e in B.事 if e['主'] == 主 and e['動'] == V]
            if not 事:
                raise _說缺(f'{主} 沒有 {V} 的事件')
            t = {}
            for e in 事:
                t = 加(t, e['量'])
            tots.append(t)
        w.寫(f'所求：（說法表：帳本動作）{主} {a[1]} 的量 − {a[2]} 的量（{說}）')
        return 加(tots[0], tots[1], -1)
    if 名 == '餘量':
        S = _說態(w)
        X = a[0]
        k = _說鍵(X)
        餘 = [kk for kk, v in S.get('餘', {}).items() if v == _lem(a[1]) and (set(kk) <= set(k) or set(k) <= set(kk))]
        if len(餘) != 1:
            raise _說缺('問的不是其餘那一部分')
        x0 = ' '.join(餘[0])
        候 = [c for c in S.get('部', []) if c['k'] == 餘[0] and _說活(w, c['式'])]
        全 = _說取量(w, x0)
        if not 候 or not isinstance(全, dict):
            raise _說缺('其餘：部分或全部不在')
        tot = 全
        for c in 候:
            tot = 加(tot, c['式'], -1)
        w.寫(f'所求：（說法表：帳本動作）全部 {x0} − 其他各部分（the rest；{說}）')
        return tot
    if 名 == '場差':
        k1, k2 = (_十七場帳(w, a[0], a[1]), _十七場帳(w, a[0], a[2]))
        if not k1 or not k2 or k1 == k2:
            raise _說缺('容器的兩本帳不齊')
        w.寫(f'所求：（說法表：帳本動作）{k1[0]} 的 {k1[1]} − {k2[1]}（現在；{說}）')
        return 加(B.帳[k1], B.帳[k2], -1)
    if 名 == '前後差':
        s, X, V = (a[0], a[1], _lem(a[2]))
        if s == '*':
            候 = [k for k in B.帳 if X == '*' or _頭(k[1]) == _頭(_物(X))]
        else:
            主 = _主(w, re.sub("'s?$", '', s))
            候 = [k for k in B.帳 if k[0] == 主 and (X == '*' or _頭(k[1]) == _頭(_物(X)))]
        if len(候) != 1 or 候[0] in B.毒 or B.帳[候[0]] == B.初[候[0]]:
            raise _說缺('前後差：帳不唯一或沒有後來的量')
        k = 候[0]
        失 = V in _詞們('失動詞') or V in ('lose', 'sell', 'use', 'spend', 'give', 'eat')
        w.寫(f"所求：（說法表：帳本動作）{k[0]} 的 {k[1]} 前後差 ＝ {('起點 − 後來' if 失 else '後來 − 起點')}（{說}）")
        return 加(B.初[k], B.帳[k], -1) if 失 else 加(B.帳[k], B.初[k], -1)
    if 名 == '補集':
        X, V = (a[0], a[1])
        未 = V.startswith('未') or (len(a) > 2 and a[2] == '未')
        V = V[1:] if V.startswith('未') else V
        V0 = ('未' if 未 else '') + _lem(V)
        部, x = _十七部分(w, X, V0)
        全 = _說取量(w, x if X == '*' else X)
        if not isinstance(全, dict):
            raise _說缺('全部不是線性式')
        w.寫(f'所求：（說法表：帳本動作）全部 {x} − {V0} 的部分（補集；{說}）')
        return 加(全, 部, -1)
    if 名 in ('剪後', '剪去'):
        k = _十七剪帳(w, a[0], a[1] if len(a) > 1 else '*', 開新=False)
        if 名 == '剪後':
            w.寫(f'所求：（說法表：帳本動作）{k[0]} 剪完現在的 {k[1]}（{說}）')
            return B.帳[k]
        事 = [e for e in B.事 if e['主'] == k[0] and e['動'] == 'cut']
        if not 事:
            raise _說缺('沒有剪的事件')
        tot = {}
        for e in 事:
            tot = 加(tot, e['量'])
        w.寫(f'所求：（說法表：帳本動作）{k[0]} 剪掉的 {k[1]} 合計（{說}）')
        if 剪去目單 and _單(剪去目單) != _單(k[1]):
            倍 = 單位換算.倍(k[1], 剪去目單)
            if 倍 is None:
                raise 拒('剪掉的長度與所求單位接不上')
            tot = 乘(tot, 倍)
            w.寫(f'換算：1 {k[1]} = {倍} {剪去目單}（單位表）')
        return tot
    if 名 == '部分差':
        p1, _ = _十七部分(w, a[0], None)
        p2, _ = _十七部分(w, a[1], None)
        w.寫(f'所求：（說法表：帳本動作）{a[2]} 的 {a[0]} − {a[1]}（{說}）')
        return 加(p1, p2, -1)
    if 名 == '量差':
        q1, q2 = (_說取量(w, a[0]), _說取量(w, a[1]))
        if not (isinstance(q1, dict) and isinstance(q2, dict)):
            raise _說缺('量不是線性式')
        w.寫(f'所求：（說法表：帳本動作）{a[0]} 總量 − {a[1]} 總量（{說}）')
        return 加(q1, q2, -1)
    return None

def _說表分(類, 要):
    rows = _說表()
    if os.environ.get('英文讀解_三八無') == '1':
        return [r for r in rows if r['類'] == 類 and (r.get('序') or '') == 要]
    快 = _說表分.快.get(id(rows))
    if 快 is None or 快[0] is not rows:
        idx = {}
        for r in rows:
            idx.setdefault((r['類'], r.get('序') or ''), []).append(r)
        快 = (rows, idx)
        _說表分.快[id(rows)] = 快
    return 快[1].get((類, 要), ())
_說表分.快 = {}

def 讀說法表(w, t, 先=False):
    要 = '先' if 先 is True else '' if 先 is False else 先
    if not isinstance(先, str) and (not _十五開('說法表')):
        return False
    t0 = t.strip().rstrip('.')
    for row in _說表分('讀', 要):
        m = row['re'].fullmatch(t0)
        if not m:
            continue
        g = {k: x for k, x in m.groupdict().items() if x is not None}
        動們 = _說動們(row['動作'])
        接 = ' '.join((g[k] for k in g if _說類.get(k.rstrip('0123456789')) in ('N', 'R')))
        if sorted(re.findall('\\d+(?:\\.\\d+)?', t0.replace(',', ''))) != sorted(re.findall('\\d+(?:\\.\\d+)?', 接.replace(',', ''))):
            continue
        if 動們 and 動們[0][0] == '要做改讀':
            return _要做改讀支(w, g)
        if 動們 and 動們[0][0] in _說支們:
            if _說支們[動們[0][0]](w, g):
                return True
            continue
        if _說讀做(w, 動們, g, t0):
            return True
    return False
_說支們 = {'放入支': _十二放入支, '先前起點支': _十二先前起點支, '給他支': _十二給他支}

def _要做改讀支(w, g):
    rest = re.sub('(,| and) (\\d+(?:\\.\\d+)?) more ', '\\1 \\2 ', g['R'])
    w.寫(f"短句：（要做清單）{g['s']} {g['h']} to V … → {g['s']} {g['h']} {rest}")
    return ('再讀', f"{g['s']} {g['h']} {rest}")

def 問說法表(w, q, 先=False):
    要 = '先' if 先 is True else '' if 先 is False else 先
    if not isinstance(先, str) and (not _十五開('說法表')):
        return None
    tl = q.strip().rstrip('?').strip()
    for row in _說表分('問', 要):
        m = row['re'].fullmatch(tl)
        if not m:
            continue
        g = {k: x for k, x in m.groupdict().items() if x is not None}
        g['_句'] = tl
        try:
            r = _說問做(w, _說動們(row['動作']), g, row)
        except _說缺:
            continue
        if r is _期停:
            return None
        if r is not None:
            return r
    return None

def _說問做(w, 動們, g, row):
    v = lambda a: g.get(a) if a in g else a
    嚴 = 動們[-1][0] in ('存現', '場現', '存起')
    k0 = _快(w) if 嚴 else None
    for 名, 參 in 動們[:-1]:
        if not _說讀做(w, [(名, 參)], g, '（問句條件）') and 嚴:
            _還(w, k0)
            raise _說缺('問句條件讀不出')
    名, 參 = 動們[-1]
    if 名 in ('速末期', '速期數', '速每期', '速期內'):
        return _問期支(w, 名, g)
    if 名 == '頻率問':
        return _問頻率支(w, g)
    a = [v(x) for x in 參]
    說 = f"{row['說法']} → {row['動作']}"
    if 名 in ('累積', '存累積'):
        if re.search('\\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|weekends?|weekdays?)s?\\b', getattr(w, '十三全文', '') or '', re.I):
            raise _說缺('只在某幾天發生（every Monday and Tuesday）：期不是每一天')
        率, u, 動, 明 = _說取率(w, a[0])
        if len(a) >= 3:
            D, U = (_說數(w, a[1]), _期根(a[2]))
        else:
            D, U = _說期(w)
        倍 = _期換(w, U, u)
        if 倍 is None:
            raise _說缺('期單位換不過去')
        if 倍 != 1 and (_期換(w, u, 'day') or 1) < 1 <= (_期換(w, U, 'day') or 0):
            raise _說缺('率是每小時／每分（活動率），問幾天：題目沒說每天做多久，不猜（train-3464 Lisa）')
        if 倍 != 1:
            w.寫(f'短句：1 {U} ＝ {倍} {u}（單位換算）')
            D = 乘(D, 倍)
        目 = ('積', D, 率)
        if 名 == '存累積':
            try:
                存 = _說取量(w, a[0])
            except _說缺:
                存 = None
            if 存:
                失 = 動 and 動 in _詞們('失動詞')
                w.寫(f"所求：（說法表：速率模擬）{a[0]} 存量 {('−' if 失 else '＋')} 每 {u} {明} × 期數（{說}）")
                return ('減' if 失 else '和', 存, 目)
            w.寫(f'【預設】{a[0]} 起始量沒說，預設 0（常識預設：起始量為零）')
        w.寫(f'所求：（說法表：速率模擬）每 {u} 一次事件、每次 {明}，期數 × 每期量（{說}）')
        return 目
    if 名 in ('期數', '撐', '需期'):
        try:
            率, u, 動, 明 = _說取率(w, a[0])
        except _說缺:
            if len(_說率們(w)) != 1:
                raise
            a[0] = '*'
            率, u, 動, 明 = _說取率(w, '*')
        總 = _說數(w, a[1]) if len(a) > 1 else _說取量(w, a[0], g.get('T'))
        U = _期根(g['U']) if g.get('U') else u
        倍 = _期換(w, u, U)
        if 倍 is None:
            raise _說缺('期單位換不過去')
        if 倍 != 1:
            if 名 != '期數':
                raise _說缺('取整又換單位')
            w.寫(f'短句：1 {u} ＝ {倍} {U}（單位換算）')
            總 = 乘(總, 倍)
        k = {'期數': '商', '撐': '下整商', '需期': '上整商'}[名]
        w.寫(f'所求：（說法表：速率模擬）期數＝總量 ÷ 每 {u} 的 {明}' + {'商': '', '下整商': '，撐得過的整期取下整', '上整商': '，最後一期不滿也算一期取上整'}[k] + f'（{說}）')
        return (k, 總, 率)
    if 名 == '每期':
        D, u = _說期(w)
        總 = _說取量(w, a[0])
        w.寫(f'所求：（說法表：速率模擬）每 {u} 總量相同 → 每 {u} ＝ 總量 ÷ 期數（{說}）')
        return ('商', 總, D)
    if 名 == '容量':
        B = _帳(w)
        y = _單(_頭(a[0]))
        每們 = [(k[1], e) for k, e in B.率.items() if _單(_頭(k[0])) == y]
        if len(每們) != 1:
            raise _說缺(f'每單位的 {a[0]} 不唯一')
        單位, 每 = 每們[0]
        總 = _說取量(w, 單位)
        子 = _說態(w).get('子', {}).get(_說鍵(單位))
        if 子:
            if not _說活(w, 子[0]) or not isinstance(總, dict):
                raise _說缺('子集的數不在了')
            w.寫(f"短句：能用的 {單位} ＝ 全部 − {子[1]} 的（二分屬性補集：{'／'.join(sorted(子[2][1]))}）")
            總 = 加(總, 子[0], -1)
        w.寫(f'所求：（說法表）同時容納＝能用的 {單位} 數 × 每 {單位} 的 {a[0]}（{說}）')
        return ('積', 總, 每)
    if 名 == '均分' and 開('十九帳本'):
        y, x = (_說取量(w, a[0]), _說取量(w, a[1]))
        if not (isinstance(y, dict) and isinstance(x, dict)):
            raise _說缺('均分：量不是線性式')
        w.寫(f'所求：（說法表）每個 {a[1]} 的 {a[0]} ＝ {a[0]} 總量 ÷ {a[1]} 數（{說}）')
        return ('商', y, x)
    if 名 == '件數' and 開('十九帳本'):
        含 = _說態(w)['含'].get(_說鍵(a[0]))
        if not 含:
            raise _說缺(f'沒有每個 {a[0]} 含多少')
        y = _說取量(w, 含[2])
        if not isinstance(y, dict):
            raise _說缺('件數：總量不是線性式')
        w.寫(f'所求：（說法表）{a[0]} 數 ＝ {含[2]} 總量 ÷ 每個 {a[0]} 含的量（{說}）')
        return ('商', y, 含[0])
    if 名 == '量和':
        S = _說態(w)
        候 = [c for c in S['量'] if _說活(w, c['式'])]
        中 = 候 if a[0] == '*' and len({c['x'] for c in 候}) == 1 else _說配(_說鍵(a[0]), 候)
        if not 中:
            raise _說缺(f'沒有 {a[0]} 的量')
        tot = {}
        for c in 中:
            tot = _說合(tot, c['式'])
        天 = len({c.get('時') for c in 中})
        if g.get('D'):
            D = _說數(w, g['D'])
            if Fraction(w.字[next(iter(D))]) != 天:
                w.寫(f"【未用：干擾】【通報：天數對不上】問句說 {g['D']} 天，題目只給了 {天} 天的量 → 把已知的每一天加總（進通報欄，不晉升）")
        w.寫(f'所求：（說法表）已知各天的 {a[0]} 加總（{說}）')
        return tot
    if 名 == '率差':
        r1, u1, _, m1 = _說取率(w, a[0])
        r2, u2, _, m2 = _說取率(w, a[1])
        if u1 != u2 or isinstance(r1, tuple) or isinstance(r2, tuple):
            raise _說缺('率的期單位不同')
        w.寫(f'所求：（說法表）每 {u1} 的 {m1} − {m2}（{說}）')
        return 加(r1, r2, -1)
    if 名 == '率和期':
        r, u, _, 明 = _說取率(w, a[0])
        if u != _期根(a[1]):
            raise _說缺('率的期單位跟問句不同')
        w.寫(f'所求：（說法表）每 {u} 的 {明}（{說}）')
        return r
    if 名 == '率和':
        r, u, _, 明 = _說取率(w, a[0])
        w.寫(f'所求：（說法表）每 {u} 的 {明}（{說}）')
        return r
    if 名 in ('場起', '前後差', '補集', '部分差', '量差', '剪後', '剪去', '場進', '場出', '場差', '場進減出', '存起', '動差', '餘量', '存現', '場現', '還差', '量距', '含積', '場和', '存差', '量減', '物和', '時差', '動和', '其餘', '其一', '容斥補') and _十七開():
        return _十七問(w, 名, a, 說, 剪去目單=g.get('U') if 名 == '剪去' and _P70開() else None)
    return None

def _十五晉升(w, 丟):
    if not _十五開('晉升說法表') or any((not x.startswith('【未用') or '【通報：' in x for x in 丟)):
        return False
    if any((x.startswith('所求：（說法表') for x in w.過程)):
        w.寫('（主答欄晉升：說法表族只有【未用：干擾】，通報欄驗 20 救／0 錯）')
        return True
    return False

def 讀說法表先(w, t):
    return 讀說法表(w, t, 先=True)

def 問說法表先(w, q):
    return 問說法表(w, q, 先=True)

def _二四件(w):
    if not hasattr(w, '二四件'):
        w.二四件 = {'率': None, '總': None, '做': None, '未': None, '主': None}
    return w.二四件

def _二四名(x):
    return _物(re.sub('^(?:the|his|her|their|a|an) ', '', x.strip().lower()))

def _二四字(w, s):
    v = _n(s)
    同 = [k for k, x in w.字.items() if x == v]
    return 變(同[0]) if len(同) == 1 else _字(w, s)

def 讀二四件酬(w, t):
    if not 開('二四件酬'):
        return False
    K = _二四件(w)
    t = re.sub('^If\\s+', '', t.strip().rstrip('.'))
    t = _轉美元符號(t)
    t = re.sub('(\\d)\\.00\\b', '\\1', t)
    主 = '(?P<s>[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|(?:[Aa]n?|[Tt]he) [a-z]+)'
    m = re.fullmatch(主 + ' (?:needed|needs|has|had|have) to (?P<v>[a-z]+) (?P<n>' + _NUM + ') (?P<y>[a-z]+)(?: [a-z ]+)?', t)
    if m:
        K['總'] = (m.group('n'), _二四名(m.group('y')), _lem(m.group('v')))
        return False
    m = re.fullmatch('(?:An?|The) (?:new )?[a-z]+ needed (?P<n>' + _NUM + ') (?P<y>[a-z]+)', t)
    if m:
        K['總'] = (m.group('n'), _二四名(m.group('y')), None)
        return False
    m = re.fullmatch('(?:Each|Every) (?P<y>[a-z]+) takes (?P<r>' + _NUM + ') (?P<x>[a-z]+) to (?P<v>[a-z]+)', t)
    if m:
        K['率'] = (m.group('r'), _二四名(m.group('x')), _二四名(m.group('y')), _lem(m.group('v')))
        return False
    m = re.fullmatch('An? (?P<y>[a-z]+) (?:had|has|contains|contained) (?P<r>' + _NUM + ') (?P<x>[a-z]+)(?: (?:on|in) it)?', t)
    if m:
        K['率'] = (m.group('r'), _二四名(m.group('x')), _二四名(m.group('y')), None)
        return False
    m = re.fullmatch(主 + ' (?:earned|earns|earn|gets|got|made|makes|received|receives) (?P<r>' + _NUM + ') (?P<x>[a-z]+) for (?:each|every) (?P<y>[a-z]+)(?: of [a-z]+)? (?:that )?(?:he|she|they|[A-Z][a-z]+) (?P<v>[a-z]+)', t)
    if m:
        K['率'] = (m.group('r'), _二四名(m.group('x')), _二四名(m.group('y')), _lem(m.group('v')))
        K['主'] = _主(w, m.group('s'))
        w.已見人.add(K['主'])
        w.寫(f"短句：（件酬）每 1 {K['率'][2]}（{K['率'][3]} 了的）得 {m.group('r')} {K['率'][1]}")
        return True
    m = re.fullmatch('it takes (?P<r>' + _NUM + ') (?P<x>[a-z]+) to (?P<v>[a-z]+) (?:each|every|one|a|an) (?P<y>[a-z]+)', t, re.I)
    if m and K['總'] and (K['總'][1] == _二四名(m.group('y'))):
        K['率'] = (m.group('r'), _二四名(m.group('x')), _二四名(m.group('y')), _lem(m.group('v')))
        w.寫(f"短句：（件酬）每 1 {K['率'][2]} 要 {m.group('r')} {K['率'][1]} 來 {K['率'][3]}")
        return True
    m = re.fullmatch(主 + ' had (?P<n>' + _NUM + ") (?P<y>[a-z]+)(?: to (?P<v0>[a-z]+))?,? (?:but|and) (?:didn't|did not|forgot to|failed to) (?P<v>[a-z]+) (?P<m>" + _NUM + ') of them', t)
    if m and K['率'] and (K['率'][2] == _二四名(m.group('y'))):
        K['總'] = (m.group('n'), _二四名(m.group('y')), _lem(m.group('v')))
        K['未'] = m.group('m')
        w.寫(f"短句：（件酬）{K['總'][1]} 共 {m.group('n')}，沒 {K['總'][2]} 的 {m.group('m')}")
        return True
    m = re.fullmatch(主 + ' had (?P<n>' + _NUM + ') (?P<y>[a-z]+) to (?P<v>[a-z]+),? and (?:had |has )?already (?P<v2>[a-z]+) (?P<m>' + _NUM + ') of them', t)
    if m and K['率'] and (K['率'][2] == _二四名(m.group('y'))) and (_lem(m.group('v2')) == _lem(m.group('v'))):
        K['總'] = (m.group('n'), _二四名(m.group('y')), _lem(m.group('v')))
        K['做'] = m.group('m')
        w.寫(f"短句：（件酬）{K['總'][1]} 要 {K['總'][2]} 共 {m.group('n')}，已 {K['總'][2]} {m.group('m')}")
        return True
    m = re.fullmatch(主 + ' (?:had |has |have )?already (?P<v>[a-z]+) (?P<m>' + _NUM + ') (?:of them|(?P<y>[a-z]+))', t)
    if m and K['總'] and (m.group('y') is None or _二四名(m.group('y')) == K['總'][1]) and (K['總'][2] in (None, _lem(m.group('v')))):
        K['做'] = m.group('m')
        K['主'] = K['主'] or _主(w, m.group('s'))
        w.寫(f"短句：（件酬）{K['總'][1]} 已 {_lem(m.group('v'))} {m.group('m')}")
        return True
    return False

def 問二四件酬(w, q):
    if not 開('二四件酬'):
        return None
    K = getattr(w, '二四件', None)
    if not K or not K['率'] or (not K['總']) or (K['做'] is None and K['未'] is None) or (K['率'][2] != K['總'][1]):
        return None
    r, x, y, v = K['率']
    ql = q.strip().rstrip('?').lower()
    做問 = re.fullmatch('how (?:many (?P<x>[a-z]+)|much(?: money)?) (?:would|did|does|will|could) (?:he|she|they|[a-z]+) (?:actually )?(?:have )?(?:earned|earn|make|made|get|got|receive|received)', ql)
    剩問 = re.fullmatch('how (?:much longer|long|many more (?P<x>[a-z]+)) (?:will|would|does|did) (?:it take )?(?:he|she|they|him|her|them|[a-z]+) (?:take |have |need )?to (?P<v>[a-z]+)(?: the rest| the remaining [a-z]+| them)?', ql)
    if 做問:
        if 做問.group('x') and _二四名(做問.group('x')) != x:
            return None
        if not 做問.group('x') and x not in ('dollar', 'money', 'cent'):
            return None
        if K['做'] is not None:
            件 = _二四字(w, K['做'])
            w.寫(f"所求：（件酬）做了的 {y} × 每件 {x} = {K['做']} × {r}")
        else:
            件 = 加(_二四字(w, K['總'][0]), _二四字(w, K['未']), -1)
            w.寫(f"所求：（件酬）做了的 {y} = {K['總'][0]} − {K['未']}；× 每件 {r} {x}")
        return _積(w, _二四字(w, r), 件)
    if 剩問:
        if 剩問.group('x') and _二四名(剩問.group('x')) != x:
            return None
        if not 剩問.group('x') and x not in ('hour', 'minute', 'day', 'week', 'second'):
            return None
        if v and _lem(剩問.group('v')) != v:
            return None
        if K['未'] is not None:
            件 = _二四字(w, K['未'])
            w.寫(f"所求：（件酬）剩下的 {y} × 每件 {x} = {K['未']} × {r}")
        else:
            件 = 加(_二四字(w, K['總'][0]), _二四字(w, K['做']), -1)
            w.寫(f"所求：（件酬）剩下的 {y} = {K['總'][0]} − {K['做']}；× 每件 {r} {x}")
        return _積(w, _二四字(w, r), 件)
    return None

def 讀二四同主比(w, t):
    if not 開('二四同主比'):
        return False
    B = _帳(w)
    t = re.sub('^(?:If|And|So|Then)\\s+', '', t.strip().rstrip('.'))
    m = re.fullmatch(_SUBJ + ' (?:had|has|have)(?: to [a-z]+)? (?P<n>' + _NUM + ') (?P<d>more|fewer|less) (?P<h>[a-z]+) of (?P<a>[a-z]+(?: [a-z]+)?) than (?:(?P<h2>[a-z]+) of )?(?P<b>[a-z]+(?: [a-z]+)?)', t)
    if not m:
        return False
    主 = _主(w, m.group('s'))
    A = _物(f"{m.group('h')} of {m.group('a')}")
    Bn = _物(f"{m.group('h2') or m.group('h')} of {m.group('b')}")
    sgn = 1 if m.group('d') == 'more' else -1
    kA, kB = ((主, A), (主, Bn))
    if kA in B.毒 or kB in B.毒 or A == Bn:
        return False
    if kB in B.帳 and kA not in B.帳:
        w.寫(f"短句：（同主比較）{主} 的 {A} = {Bn} {('+' if sgn > 0 else '−')} {m.group('n')}")
        _狀(w, 主, A, 加(B.帳[kB], _字(w, m.group('n')), sgn), 0)
        return True
    if kA in B.帳 and kB not in B.帳:
        w.寫(f"短句：（同主比較）{主} 的 {Bn} = {A} {('−' if sgn > 0 else '+')} {m.group('n')}")
        _狀(w, 主, Bn, 加(B.帳[kA], _字(w, m.group('n')), -sgn), 0)
        return True
    return False
_二四大小 = {'kg': ('g', 1000), 'kilogram': ('g', 1000), 'kilograms': ('g', 1000), 'pound': ('ounce', 16), 'pounds': ('ounce', 16)}
_二四重 = '(?P<a>\\d+(?:\\.\\d+)?) (?P<ua>kg|g|kilograms?|grams?|pounds?|ounces?)(?: (?:and )?(?P<b>\\d+(?:\\.\\d+)?) (?P<ub>g|grams?|ounces?))?'

def _二四量(w, m):
    全 = getattr(w, '十三全文', '') or ''
    ua = m.group('ua')
    e = _字(w, m.group('a'))
    if ua in _二四大小:
        小, k = _二四大小[ua]
        if m.group('b') or re.search('\\d (?:' + 小 + 's?)\\b', 全):
            e = 乘(e, k)
    if m.group('b'):
        e = 加(e, _字(w, m.group('b')))
    return e

def 讀二四單重(w, t):
    if not 開('二四單重'):
        return False
    t = t.strip().rstrip('.')
    if _三五開('三五單重說法'):
        t = _三五單重正規(t)
    重 = getattr(w, '二四單重', None)
    if 重 is None:
        重 = w.二四單重 = {}

    def 件(x):
        x = _物(re.sub('^(?:such |of )', '', x.strip()))
        if x not in 重:
            重[x] = w.新('w')
        return (x, 變(重[x]))
    m = re.fullmatch('The weight of (?P<n>\\d+) (?P<x>[a-z][a-z ]*?) is ' + _二四重, t)
    if m:
        x, v = 件(m.group('x'))
        w.eqs.append(加(_積(w, _字(w, m.group('n')), v), _二四量(w, m), -1))
        w.寫(f"短句：（單件重量）{m.group('n')} × 重({x}) = {t.split(' is ')[-1]}")
        return True
    m = re.fullmatch('The total weight of (?P<n>\\d+) (?:such )?(?P<x>[a-z][a-z ]*?) and (?P<k>\\d+) (?:such )?(?P<y>[a-z][a-z ]*?) is ' + _二四重, t)
    if m:
        x, vx = 件(m.group('x'))
        y, vy = 件(m.group('y'))
        if x == y:
            return False
        w.eqs.append(加(加(_積(w, _字(w, m.group('n')), vx), _積(w, _字(w, m.group('k')), vy)), _二四量(w, m), -1))
        w.寫(f"短句：（單件重量）{m.group('n')} × 重({x}) + {m.group('k')} × 重({y}) = {t.split(' is ')[-1]}")
        return True
    return False

def 問二四單重(w, q):
    重 = getattr(w, '二四單重', None)
    if not 重 or not 開('二四單重'):
        return None
    m = re.fullmatch('How much (?P<c>heavier|lighter) is (?:a|an|one) (?P<x>[a-z][a-z ]*?) than (?:a|an|one) (?P<y>[a-z][a-z ]*?)\\??', q.strip())
    if not m and _三五開('三五單重說法'):
        m = _三五單重問(w, q)
    if not m:
        return None
    x, y = (_物(m.group('x')), _物(m.group('y')))
    if x not in 重 or y not in 重 or x == y:
        return None
    a, b = (x, y) if m.group('c') == 'heavier' else (y, x)
    w.寫(f'所求：（單件重量）重({a}) − 重({b})')
    return 加(變(重[a]), 變(重[b]), -1)
_三五重 = '\\d+(?:\\.\\d+)? (?:kg|g|kilograms?|grams?|pounds?|ounces?)(?: (?:and )?\\d+(?:\\.\\d+)? (?:g|grams?|ounces?))?'
_三五重尾 = '(?: in total| altogether| together| combined)?'
_三五重件 = '(\\d+) (?:such )?([a-z][a-z ]*?)'

def _三五單重正規(t):
    s = re.sub('\\bmass\\b', 'weight', t)
    if s[:1].isupper() and (not s.startswith(('The ', 'A '))):
        s = s[0].lower() + s[1:]
    一 = [f'(?:the )?(?:combined |total )?weight of {_三五重件} is ({_三五重})', f'(?:a set of |a group of |a pack of |a bag of )?{_三五重件} (?:together )?weighs? ({_三五重}){_三五重尾}', f'a (?:set|group|pack|bag) of {_三五重件} (?:has|have) a (?:total |combined )?weight of ({_三五重})']
    二 = [f'{_三五重件} (?:together with|and|plus) {_三五重件} (?:together )?(?:has|have) a (?:total |combined )?weight of ({_三五重})', f'{_三五重件} (?:together with|and|plus) {_三五重件} (?:together )?weighs? ({_三五重}){_三五重尾}', f'(?:the )?(?:total |combined )?weight of {_三五重件} (?:and|together with|plus) {_三五重件}(?: together| combined)? is ({_三五重})']
    for p in 一:
        m = re.fullmatch(p, s, re.I)
        if m:
            return f'The weight of {m.group(1)} {m.group(2)} is {m.group(3)}'
    for p in 二:
        m = re.fullmatch(p, s, re.I)
        if m:
            return f'The total weight of {m.group(1)} {m.group(2)} and {m.group(3)} {m.group(4)} is {m.group(5)}'
    return t

def _三五單重問(w, q):
    s = q.strip()
    U = '(?:kg|g|kilograms?|grams?|pounds?|ounces?)'
    m = re.fullmatch(f'(?:By how (?:many|much)(?: (?P<u>{U}))?|How much) (?:is|does) (?:a|an|one|1) (?P<x>[a-z][a-z ]*?) (?P<c>heavier|lighter|outweigh) (?:than )?(?:a|an|one|1) (?P<y>[a-z][a-z ]*?)\\??', s) or re.fullmatch(f'How (?:much|many (?P<u>{U})) (?P<c>heavier|lighter)(?:, in (?P<u2>{U}),)? is (?:a|an|one|1) (?P<x>[a-z][a-z ]*?) than (?:a|an|one|1) (?P<y>[a-z][a-z ]*?)\\??', s)
    if not m:
        return None
    u = m.group('u') or m.groupdict().get('u2')
    if u:
        全 = getattr(w, '十三全文', '') or ''
        小 = re.search('\\d (?:g|grams?|ounces?)\\b', 全)
        if bool(小) != bool(re.fullmatch('g|grams?|ounces?', u)):
            return None

    class _M:

        def __init__(s2, d):
            s2.d = d

        def group(s2, k):
            return s2.d[k]
    return _M({'x': m.group('x'), 'y': m.group('y'), 'c': 'heavier' if m.group('c') in ('heavier', 'outweigh') else 'lighter'})

def 問二四起點(w, q):
    if not 開('二四起點') or not hasattr(w, '帳'):
        return None
    B = w.帳
    tl = q.strip().rstrip('?').strip()
    m = re.fullmatch('[Hh]ow many(?: (?P<x>[a-z][a-z\\- ]*?))? did (?P<s>[A-Z][a-z]+|he|she|they) (?:start|begin|start out) with', tl)
    if not m:
        return None
    主 = _主(w, m.group('s'))
    if m.group('x'):
        return _取帳(w, 主, _物(m.group('x')), 末=False)
    本 = [k for k in B.帳 if k[0] == 主]
    if len(本) != 1 or 本[0] in B.毒:
        return None
    w.寫(f'所求：{主} 的 {本[0][1]}（起點；問句沒寫物，帳上唯一）')
    return B.初[本[0]]

def 問二四總數序(w, q):
    if not 開('二四總數序'):
        return None
    m = re.fullmatch('[Hh]ow (?P<hm>many|much)(?P<x> [a-z][a-z\\- ]*?)? (?P<t>total|in total|in all|altogether) (?P<r>(?:did|do|does|will|would) .+?)\\s*\\??', q.strip())
    if not m:
        return None
    q2 = f"How {m.group('hm')}{m.group('x') or ''} {m.group('r')} {(m.group('t') if m.group('t') != 'total' else 'in total')}?"
    w.寫(f"短句：（問句語序：{m.group('t')} 移到句尾）{q2}")
    try:
        return _試問(w, q2)
    except 拒:
        return None
_讀們 = (('件酬', 讀二四件酬),) + _讀們 + (('二四同主比', 讀二四同主比), ('二四單重', 讀二四單重))
_問們 = (問二四件酬,) + _問們 + (問二四單重, 問二四起點, 問二四總數序)
_讀們 = (('說法表', 讀說法表先),) + _讀們 + (('說法表', 讀說法表),)
_問們 = (問說法表先,) + _問們 + (問說法表,)
_二六時用改 = ((re.compile('(?P<s>.+?) (?:dedicates|devotes|allocates|allots|dedicated|devoted|allocated|allotted|uses|used) (?P<l>\\d+ hours? (?:to |on )?[a-z]+ing(?:,? (?:and )?\\d+ hours? (?:to |on )?[a-z]+ing)*)'), lambda m: m.group('s') + ' spends ' + re.sub('(hours?) (?:to|on) ', '\\1 ', m.group('l'))), (re.compile('(?P<s>[A-Z][a-z]+) (?:allots|allocates|sets aside|reserves|set aside|allotted|reserved) (?P<n>\\d+) (?P<x>(?:[a-z]+ )?hours?(?: of [a-z ]+)?) for (?:his|her|their) [a-z ]+'), lambda m: f"{m.group('s')} has {m.group('n')} {m.group('x')}"), (re.compile('(?P<s>[A-Z][a-z]+) (?:starts|started|begins|began) (?:his|her|their) (?:day|day off|weekend|vacation|holiday|morning)(?: off)? with (?P<n>\\d+) (?P<x>[a-z][a-z ]*)'), lambda m: f"{m.group('s')} has {m.group('n')} {m.group('x')}"), (re.compile('(?P<c>[A-Z][a-z]+ (?:has|had) \\d+ (?:[a-z]+ )?hours?(?: of [a-z ]+?)?) (?:this|that|next|last|over the|for the|on the) (?:weekend|vacation|holiday|week|day)'), lambda m: m.group('c')))

def 讀二六時用(w, t):
    if not 開('二六時用'):
        return False
    for 規, 改 in _二六時用改:
        m = 規.fullmatch(t)
        if m:
            t2 = 改(m)
            return _試讀(w, t2, f'短句：（時間預算說法）{t} → {t2}')
    return False
_讀們 = _讀們 + (('二六時用', 讀二六時用),)
_說新型 = {'說法表'}

def _記比較未知(w, t):
    if os.environ.get('讀英文十九比較未知') == '0':
        return
    import 規則語言 as _規
    m = re.match(f"(?i)^([A-Z][a-z]+) (?:also |still |already |only )?(?:{_規.編譯('量·持有動詞')}) (?:{_規.編譯('運算·差')}) ([a-z]+(?: [a-z]+)?) than\\b", t.strip())
    if m:
        w.比較未知 = list(getattr(w, '比較未知', ())) + [(m.group(1).lower(), m.group(2).lower(), t.strip().rstrip('.'))]

def _比較未知(w, 主, 物):
    主, 物 = (str(主).lower(), str(物).lower())
    for s, x, 句 in getattr(w, '比較未知', ()):
        頭 = x.split()[-1]
        if s == 主 and (物.startswith(頭[:max(3, len(頭) - 1)]) or 頭.startswith(物.split()[-1][:max(3, len(物.split()[-1]) - 1)])):
            return 句
    return None

def _讀法關(f):
    return not _收編查[0] and os.environ.get('基本讀法·' + f.__name__) == '0'
_收編查 = [0]

def 陳述全可讀(q):
    return os.environ.get('讀英文二十收編') != '0' and all(逐句可讀(q))

def _讀一句本(w, t):
    t = t.strip().rstrip('.!')
    先拒 = None
    收事 = _規事.啟用()
    for 名, f in _讀們:
        if _讀法關(f):
            continue
        n = len(w.過程) if 收事 else 0
        try:
            r = f(w, t)
        except 拒 as e:
            先拒 = 先拒 or e
            continue
        if isinstance(r, tuple) and r[0] == '再讀':
            return _讀一句(w, r[1])
        if r:
            if 收事:
                _規事.記('基本讀法 ' + f.__name__ + ' ' + 名, f, {'句': t}, {'新增步驟': [str(x) for x in w.過程[n:]]})
            w.讀型.add(名)
            return True
    t2, _ = _前綴(t)
    if t2 != t:
        for 名, f in _讀們:
            if _讀法關(f):
                continue
            n = len(w.過程) if 收事 else 0
            try:
                r = f(w, t2)
            except 拒 as e:
                先拒 = 先拒 or e
                continue
            if r is True:
                if 收事:
                    _規事.記('基本讀法 ' + f.__name__ + ' ' + 名, f, {'句': t2}, {'新增步驟': [str(x) for x in w.過程[n:]]})
                w.讀型.add(名)
                return True
    if 先拒:
        raise 先拒
    return False

def _讀一句(w, t):
    if not 開('鬆讀'):
        return _讀一句外(w, t)
    if __import__('關係網').讀標記句(w, t):
        return True
    前 = _拆層.網前(w)
    r = _讀一句外(w, t)
    if r:
        _拆層.網記句(w, t, 前)
    return r

def _讀一句外(w, t):
    if 開('鬆讀'):
        if _拆層.讀短句(w, t):
            w.讀型.add('帳本')
            return True
    try:
        r = _讀一句本(w, t)
    except 拒 as e:
        r, 原拒 = (False, e)
    else:
        原拒 = None
    if r or getattr(w, '_十插被中', False):
        return r
    if 開('鬆讀') and _短句讀法.讀後(w, t):
        w.讀型.add('帳本')
        return True
    import 英文讀解_實現性 as _實
    t0 = t.strip().rstrip('.!')
    t2 = _實.插入被動正規(t0) if _實.插入被動開() else t0
    if t2 != t0:
        w._十插被中 = True
        try:
            if _試讀(w, t2, f'短句：（插入片語／被動改主動）{t0} → {t2}'):
                if _規事.啟用():
                    _規事.記('讀帳本插入被動', _讀一句, {'句': t0}, {'改寫': t2})
                return True
        finally:
            w._十插被中 = False
    if 原拒 is not None:
        raise 原拒
    return r
_新型 = {'每份', '帳本', '平均', '速率', '六任', '七任', '九任', '十任', '十一任', '十二任', '十三任', '工作週', '速率模擬'}
_新問 = {'問每份', '問帳本', '問平均', '問差', '問速率', '問六', '問七', '問七先', '問十一', '問十二', '問十二先', '_問十三先', '問工作日薪', '問期事件'}
_新型 |= _說新型
_新型 |= {'二一剛好夠'}
_新型 |= {'件酬', '二四同主比', '二四單重'}
_新型 |= {'二六時用'}

def _試問(w, q):
    先拒 = None
    if 開('組塊'):
        r組 = _拆層.積木問(w, q)
        if r組 is not None:
            return r組
    for f in _問們:
        try:
            r = f(w, q)
        except 拒 as e:
            if getattr(e, '硬', False):
                raise
            先拒 = 先拒 or e
            continue
        if r is not None:
            舊 = w.讀型 - _新型
            if f.__name__ in _新問 and 舊 and 開('混讀守門'):
                if _守():
                    raise 拒(f"跨族混讀：所求在帳本，但句子由 {'、'.join(sorted(舊))} 型讀")
                w.寫(f"【丟失】跨族混讀：所求在帳本，但有句子由 {'、'.join(sorted(舊))} 型讀（那些量不在帳上）")
            return r
    if 先拒:
        raise 先拒
    return None
_A28包裝式 = re.compile('^(?P<s>[A-Z][a-z]+) (?P<v>[a-z]+(?: [a-z]+){0,2}) (?P<n>\\d+) (?P<cs>[a-z]+) of (?P<x>[^\\W\\d_]+) \\. [Hh]ow many (?P<x2>[^\\W\\d_]+) in each (?P<c>[a-z]+)\\? If total (?P<t>\\d+(?:\\.\\d+)?) (?P<x3>[^\\W\\d_]+) (?P<s2>[A-Z][a-z]+) (?P<v2>[a-z]+(?: [a-z]+){0,2})\\.$')

def _A28包裝式正規(q):
    m = _A28包裝式.match(q.strip())
    if not m or m.group('x').lower() != m.group('x2').lower() or m.group('x').lower() != m.group('x3').lower() or (m.group('s') != m.group('s2')) or (m.group('v') != m.group('v2')):
        return None
    x = m.group('x').lower()
    return f"{m.group('s')} bought {m.group('n')} {m.group('cs')} of {x}. How many {x} in each {m.group('c')}? If total {m.group('t')} {x} {m.group('s')} bought."
_A28提供式 = re.compile('^(?P<a>[A-Z][a-z]+) had (?P<n>\\d+) (?P<x>[A-Za-z]+)\\. (?P<b>[A-Z][a-z]+) offered (?P<o>him|her|them) some more\\. Now (?P=a) has (?P<m>\\d+) (?P=x)\\. How many did (?P=b) offer (?P=o)\\?$')

def _A28提供式正規(q):
    m = _A28提供式.match(q.strip())
    if not m:
        return None
    x = m.group('x').lower()
    return f"{m.group('a')} had {m.group('n')} {x}. {m.group('b')} gave {m.group('o')} some more. Now {m.group('a')} has {m.group('m')} {x}. How many did {m.group('b')} give {m.group('o')}?"
_A28列平均問 = re.compile('What is the (?:mean|average) of (?:the )?[A-Za-z ]+\\?\\s*$')
_A28列 = re.compile(':\\s*((?:\\$?\\d[\\d,]*(?:\\.\\d+)?(?: [a-z]+)?(?:,\\s*|,? and |\\s+and\\s+))*\\$?\\d[\\d,]*(?:\\.\\d+)?(?: [a-z]+)?)\\.')

def _A28平均列表(q):
    if not _A28列平均問.search(q.strip()):
        return None
    m = _A28列.search(q)
    if not m:
        return None
    項 = [Fraction(x.replace(',', '')) for x in re.findall('\\d[\\d,]*(?:\\.\\d+)?', m.group(1))]
    if len(項) < 3:
        return None
    v = sum(項) / len(項)
    if (v * 10).denominator != 1:
        return None
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f"短句：冒號後的數列 {'、'.join((str(x) for x in 項))}（共 {len(項)} 項）", f'所求：平均＝總和 {sum(項)} ÷ {len(項)}', f'答：{v}']}
_二五停 = {'how', 'many', 'more', 'did', 'does', 'do', 'is', 'are', 'was', 'were', 'will', 'would', 'can', 'could', 'the', 'a', 'an', 'than', 'his', 'her', 'their', 'its', 'my', 'your', 'our', 'those', 'that', 'which', 'who', 'what', 'in', 'on', 'at', 'to', 'of', 'for', 'with', 'from', 'by', 'and', 'or', 'have', 'has', 'had', 'be', 'been', 'there', 'then', 'too', 'also', 'only', 'one', 'ones', 'it', 'them', 'him', 'this', 'these', 'if', 'while', 'but', 'so', 'as', 'up', 'out', 'into', 'compared', 'during', 'i', 'we', 'you'}
_二五代 = {'he', 'she', 'they'}
_二五名停 = {'there', 'every', 'each', 'the', 'a', 'an', 'now', 'then', 'if', 'on', 'in', 'at', 'during', 'after', 'before', 'how', 'what', 'it', 'they', 'he', 'she', 'his', 'her', 'their', 'this', 'that', 'when', 'while', 'last', 'next', 'today', 'yesterday', 'finally', 'later', 'so', 'but', 'and', 'mrs', 'mr', 'ms', 'dr', 'because', 'winter', 'summer', 'at', 'for', 'one', 'some', 'our', 'we', 'i', 'you'}
_二五擋 = re.compile('\\b(?:than|times|twice|half|some|rest|each|per|all|same|ratio|fewer|less|percent|other|others|total|together|altogether|average|remaining|already|initially|before|after|every|double|triple|quarter|third|fraction|instead)\\b|%|\\$')
_二五名詞停 = {'and', 'or', 'on', 'in', 'at', 'to', 'from', 'for', 'with', 'of', 'while', 'but', 'than', 'that', 'which', 'who', 'this', 'today', 'yesterday', 'each', 'per', 'a', 'an', 'the', 'left', 'too', 'were', 'was', 'are', 'is', 'has', 'have', 'had', 'will', 'would', 'now', 'then', 'there', 'into', 'came', 'come', 'went', 'go', 'stay', 'stayed', 'did', 'do', 'does', 'each', 'every', 'both'}

def _二五正(t):
    t = re.sub("'s$", '', t.lower().strip("'"))
    return _lem(_單(t)) if re.fullmatch('[a-z][a-z\\-]*', t) else t

def _二五詞(s):
    return re.findall("[A-Za-z][A-Za-z\\-']*|\\d+(?:\\.\\d+)?", s)

def _二五事實們(句們):
    facts, 末人 = ([], None)
    for s in 句們:
        s0 = s.strip().rstrip('.!')
        now = bool(re.match('(?:Now|And now)\\b', s0))
        s0 = re.sub('^(?:If|And|So|Then|Now|And now|Every day|Each day),?\\s+', '', s0)
        子們 = re.split(',? (?:and|while|but) (?=(?:now )?(?:[A-Z][a-z]+|he|she|they|his|her|their) [a-z])|, (?=(?:he|she|they) [a-z])', s0)
        for c in 子們:
            子號 = len(facts) * 1000 + len(c)
            c_now = now or c.startswith('now ')
            c = re.sub('^now ', '', c)
            ws = _二五詞(c)
            if not ws:
                continue
            主 = None
            i0 = 0
            if ws[0].lower() in ('his', 'her', 'their') and len(ws) > 1:
                主, i0 = (_二五正(ws[1]), 2)
            elif ws[0].lower() in _二五代:
                if 末人 is None:
                    return None
                主, i0 = (末人, 1)
            elif re.fullmatch('[A-Z][a-z]+', ws[0]) and ws[0].lower() not in _二五名停:
                主, i0 = (ws[0].lower(), 1)
                末人 = 主
            數位 = [i for i, x in enumerate(ws) if re.fullmatch('\\d+(?:\\.\\d+)?', x)]
            if not 數位:
                continue
            頭 = [x for x in ws[i0:數位[0]]]
            段們 = []
            for k, i in enumerate(數位):
                end = 數位[k + 1] if k + 1 < len(數位) else len(ws)
                j = i + 1
                more = j < end and ws[j].lower() == 'more'
                if more:
                    j += 1
                np = []
                while j < end and len(np) < 3 and (ws[j].lower() not in _二五名詞停) and (not re.fullmatch('\\d.*', ws[j])):
                    np.append(ws[j])
                    j += 1
                尾 = [x for x in ws[j:end] if x.lower() not in _二五停]
                段們.append([Fraction(ws[i]), np, more, 尾])
            for k in range(len(段們) - 2, -1, -1):
                if not 段們[k][3]:
                    段們[k][3] = 段們[k + 1][3]
            頭詞 = {_二五正(x) for x in 頭 if x.lower() not in _二五停}
            動 = next((_二五正(x) for x in 頭 if x.lower() not in _二五停), None)
            末動 = next((_二五正(x) for x in reversed(頭) if x.lower() not in _二五停 and x.lower() not in _二五代), None)
            for n, np, more, 尾 in 段們:
                詞 = 頭詞 | {_二五正(x) for x in 尾} | ({主} if 主 else set()) | ({'now'} if c_now else set())
                facts.append({'n': n, '物': {_二五正(x) for x in np}, '物字': ' '.join(np), 'more': more, '主': 主, '詞': 詞, '動': 動, '子': 子號, '末動': 末動})
    return (facts, 末人)

def _二五事實比(q):
    if not 開('二五事實比'):
        return None
    try:
        句們 = _前切(q)[1]
    except Exception:
        return None
    if len(句們) == 1:
        m = re.match('^If (?P<h>.+?), (?P<q>how many more .+\\?)$', 句們[0])
        if not m:
            return None
        句們 = [m.group('h') + '.', 'H' + m.group('q')[1:]]
    *前, 問 = 句們
    問 = re.sub('\\s+\\?\\s*$', '?', 問.strip())
    本 = ' '.join(前)
    if _二五擋.search(re.sub('^Every day\\b', '', 本, flags=re.I).lower()) or not 前:
        return None
    m = re.fullmatch('How many more (?P<a>.+?) (?:than|compared to) (?P<b>.+?)\\?', 問)
    if not m:
        return None
    r0 = _二五事實們(前)
    if not r0:
        return None
    facts, 末人 = r0
    if len(facts) < 2 or any((not f['物'] for f in facts)):
        return None
    aux = '(?:did|does|do|were|are|was|is|will|would|can|could|has|have|had)'

    def 拆(x):
        mm = re.match('(?P<x>.+?) ' + aux + '\\b(?P<r>.*)$', x)
        return (mm.group('x'), mm.group('r')) if mm else (x, '')

    def 正集(x):
        out = []
        for t in _二五詞(x):
            tl = t.lower()
            if tl in _二五代:
                if 末人 is None:
                    return None
                out.append(末人)
            elif tl not in _二五停:
                out.append(_二五正(t))
        return out
    物名 = {t for f in facts for t in f['物']}
    a物, a餘 = 拆(m.group('a'))
    b = re.sub('^(?:those|the ones|that|what) ', '', m.group('b'))
    if not a餘:
        b物, b餘 = 拆(b)
        共, A, B = (正集(b餘), [], [])
    else:
        b0 = 正集(b)
        if b0 is None:
            return None
        bw = _二五詞(b)
        if bw and _二五正(bw[0]) in 物名 and (not re.fullmatch('[A-Z][a-z]+', bw[0])) and (_二五正(bw[0]) not in {f['主'] for f in facts}):
            b物, 共, A, B = (bw[0], (正集(a餘) or []) + b0[1:], [], [])
        else:
            b物, A, B, 共 = (a物, 正集(a餘), b0, [])
    if 共 is None or A is None or B is None:
        return None
    X, Y = (正集(a物), 正集(b物))
    if not X or not Y:
        return None
    配 = lambda f, N: set(N) <= f['物']
    if X != Y:
        鍵A, 鍵B, 共詞 = (set(), None, set(共))
    else:
        B異 = [t for t in B if t not in A]
        if not B異:
            return None
        鍵B = B異[0]
        鍵A = {t for t in A if t not in B and (not any((配(f, X) and t in f['詞'] and (鍵B in f['詞']) for f in facts)))}
        if not 鍵A:
            return None
        共詞 = (set(A) | set(B)) - 鍵A - {鍵B}

    def 挑(N, 要, 要一, 不):
        候 = [f for f in facts if 配(f, N) and 要 <= f['詞'] and (要一 is None or 要一 in f['詞']) and (not 不 & f['詞'])]
        if not 候:
            return None
        分 = [len(f['詞'] & 共詞) for f in 候]
        top = max(分)
        選 = [f for f, k in zip(候, 分) if k == top]
        return 選[0] if len(選) == 1 else None
    fa = 挑(X, 鍵A, None, {鍵B} if 鍵B else set())
    fb = 挑(Y, set(), 鍵B, 鍵A)
    if not fa or not fb or fa is fb:
        return None
    問動 = {t for t in (A or []) + (B or []) + list(共)}
    for f in facts:
        if f['more'] and (配(f, X) or 配(f, Y)) and (not ((f is fa or f is fb) and f['動'] in 問動)):
            return None
    for f in facts:
        if f is not fa and f is not fb and (not (配(f, X) or 配(f, Y))) and (f['子'] not in (fa['子'], fb['子'])):
            return None
    if _四五開('四五事實比動詞'):
        va, vb = (fa.get('末動'), fb.get('末動'))
        if va and vb and (va != vb) and _四五是動詞(va) and _四五是動詞(vb):
            qw = {_二五正(t) for t in _二五詞(問)}
            if not (va in qw and vb in qw):
                return None
    v = fa['n'] - fb['n']
    if v <= 0:
        return None
    標 = lambda f: f"{f['主'] or ''} {f['動'] or ''} {f['n']} {f['物字']}［{'、'.join(sorted(f['詞']))}］".strip()
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：（事實比較）事實們：' + '；'.join((f"{f['n']} {f['物字']}" for f in facts)), f"短句：A＝{' '.join(X)}" + (f"［對比詞 {'、'.join(sorted(鍵A))}］" if 鍵A else '') + f' → {標(fa)}', f"短句：B＝{' '.join(Y)}" + (f'［對比詞 {鍵B}］' if 鍵B else '') + f' → {標(fb)}', f"所求：A − B = {fa['n']} − {fb['n']}", f'答：{v}']}

def _二五每件合計(q):
    if not 開('二五每件合計'):
        return None
    try:
        句們 = _前切(q)[1]
    except Exception:
        return None
    *前, 問 = 句們
    if not 前:
        return None
    m = re.fullmatch('If each (?P<y>[a-z]+) (?:had|has|contained|contains|held|holds) (?P<k>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+)(?: in it)?, how many (?P<x2>[a-z]+) did (?:he|she|they|[A-Z][a-z]+) [a-z]+(?: up)? (?:in )?(?:total|in all|altogether)\\s*\\?', 問.strip())
    if not m or _二五正(m.group('x')) != _二五正(m.group('x2')):
        return None
    本 = ' '.join(前)
    if re.search('\\b(?:gave|give|lost|lose|left|ate|eat|sold|sell|threw|used|took|spent|broke|than|times|twice|half|each|every|per)\\b', 本):
        return None
    y = _二五正(m.group('y'))
    數們 = re.findall('(\\d+(?:\\.\\d+)?) (?:more )?([a-z]+)', 本)
    if len(數們) != len(re.findall('\\d+(?:\\.\\d+)?', 本)) or len(數們) < 2 or any((_二五正(x) != y for _, x in 數們)):
        return None
    件 = sum((Fraction(n) for n, _ in 數們))
    v = 件 * Fraction(m.group('k'))
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f"短句：（每件合計）{y} 各次：{'＋'.join((n for n, _ in 數們))}＝{件}", f"短句：每 1 {y} 有 {m.group('k')} {m.group('x')}", f"所求：{m.group('x')} 總數＝{件} × {m.group('k')}", f'答：{v}']}

def _二五分組(q):
    if not 開('二五分組'):
        return None
    try:
        句們 = _前切(q)[1]
    except Exception:
        return None
    if len(句們) != 3 or not re.fullmatch('How many groups (?:will be|are|were|can be|could be) (?:created|formed|made)\\s*\\?', 句們[2].strip()):
        return None
    m = re.fullmatch('(?P<s>[A-Z][a-z]+) wants to (?:split|divide|put|sort) (?:a|the|her|his) collection of (?P<x>[a-z]+) into groups of (?P<k>\\d+)\\.?', 句們[0].strip())
    if not m:
        return None
    m2 = re.fullmatch(re.escape(m.group('s')) + ' (?:has|had) (?P<l>.+?)\\.?', 句們[1].strip())
    if not m2:
        return None
    清 = re.findall('(\\d+(?:\\.\\d+)?) ([a-z]+)', m2.group('l'))
    if re.sub('\\d+(?:\\.\\d+)? [a-z]+|,|\\band\\b|\\s', '', m2.group('l')):
        return None
    x = _二五正(m.group('x'))
    中 = [n for n, y in 清 if _二五正(y) == x]
    if len(中) != 1:
        return None
    v = Fraction(中[0]) / Fraction(m.group('k'))
    if v.denominator != 1 or v <= 0:
        return None
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f"短句：（分組）{m.group('x')} 每組 {m.group('k')}", f"短句：{m.group('s')} 有 {中[0]} {m.group('x')}（清單裡別的物不分組）", f"所求：組數＝{中[0]} ÷ {m.group('k')}", f'答：{v}']}

def _二六需句():
    if '二六需句' not in _知快:
        _知快['二六需句'] = re.compile('(?:If )?(?P<s>(?:[Tt]he |[Aa]n? )?[A-Za-z]+) (?:needs|requires|wants|aims to have|hopes to have|plans to have|would like to have|wants to have|wants to (?:organize|collect|plant|display|put|get|gather|own|keep|place|arrange|have)) (?P<n>' + _NUM + ') (?:(?P<u>' + _十三單位 + ')(?: of)? ?)?(?P<x>(?!(?:total|altogether|in|to|for|on|by|at|before)\\b)[a-z][a-z\\- ]*?)?(?: (?:total|in total|altogether|in all))?(?: (?:to|for|in|on|by|at|before) [^.]*)?\\.?')
    return _知快['二六需句']
_二六需問 = re.compile('How (?:many|much) (?:more|additional|extra) (?P<x>[a-z][a-z\\- ]*?) (?:does|do|will|would) (?P<s>[A-Za-z]+) (?:still )?(?:need|have)(?: to (?P<v>[a-z]+))?(?: [^?]*)?\\s*\\?')
_二六深 = [0]
_二七序 = {w: i for i, w in enumerate(('first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth', 'eleventh', 'twelfth'), 1)}
_二七週 = ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')
_二七月 = ('january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december')
_二七標RE = re.compile('\\b(?:(?P<序>' + '|'.join(_二七序) + ')|(?P<週>' + '|'.join(_二七週) + ')|(?P<月>' + '|'.join(_二七月) + '))\\b', re.I)

def _二七標(m):
    if m.group('序'):
        return ('序', _二七序[m.group('序').lower()])
    if m.group('週'):
        return ('週', _二七週.index(m.group('週').lower()))
    return ('月', _二七月.index(m.group('月').lower()))

def _二七數列(q):
    if not 開('二七數列'):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    句們 = [x.strip() for x in _切句(s) if x.strip()]
    if len(句們) < 2:
        return None
    問 = 句們[-1]
    mq = re.fullmatch('If (?:this|the) (?:pattern|trend) continues, how many (?P<x>[A-Za-z][A-Za-z\\- ]*?) (?:will|would|do you think|does|did)\\b(?P<尾>[^?]*)\\?', 問)
    if not mq:
        return None
    目標們 = list(_二七標RE.finditer(mq.group('尾')))
    if len(目標們) != 1:
        return None
    目種, 目號 = _二七標(目標們[0])
    對 = []
    for t in 句們[:-1]:
        數 = list(re.finditer('\\b(\\d+(?:\\.\\d+)?)\\b', t))
        標 = list(_二七標RE.finditer(t))
        if not 數:
            continue
        if len(數) != len(標):
            return None
        for a, b in zip(數, 標):
            對.append((Fraction(a.group(1)), _二七標(b), t[a.end():a.end() + 40]))
    if len(對) < 3 or any((k[0] != 目種 for _, k, _ in 對)):
        return None
    週期 = {'序': None, '週': 7, '月': 12}[目種]
    號們 = [k[1] for _, k, _ in 對]
    for a, b in zip(號們, 號們[1:]):
        if (b - a) % 週期 != 1 if 週期 else b - a != 1:
            return None
    步數 = (目號 - 號們[-1]) % 週期 if 週期 else 目號 - 號們[-1]
    if not 1 <= 步數 <= 12:
        return None
    x = _物(mq.group('x'))
    頭 = _單(x.split()[-1])
    if not all((re.match('\\s*(?:[a-z\\-]+ ){0,3}?' + re.escape(頭[:max(3, len(頭) - 1)]), 尾.lower()) for _, _, 尾 in 對)):
        return None
    a = [v for v, _, _ in 對]
    差 = [y - z for z, y in zip(a, a[1:])]
    號 = lambda d: ('+' if d >= 0 else '') + str(d)
    if len(set(差)) == 1:
        規, 推 = (f'等差（每次 {號(差[0])}）', lambda L: L[-1] + 差[0])
    elif all((v != 0 for v in a)) and len({y / z for z, y in zip(a, a[1:])}) == 1:
        r = a[1] / a[0]
        規, 推 = (f'等比（每次 ×{r}）', lambda L: L[-1] * r)
    elif len(a) >= 4 and len({y - z for z, y in zip(差, 差[1:])}) == 1:
        d2 = 差[1] - 差[0]
        規, 推 = (f"差的差一樣（差 {'、'.join((str(d) for d in 差))}，每次差 {號(d2)}）", lambda L: L[-1] + (L[-1] - L[-2]) + d2)
    else:
        return None
    L = list(a)
    for _ in range(步數):
        L.append(推(L))
    v = L[-1]
    if v < 0:
        return None
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：（數列）{x}：' + '、'.join((str(y) for y in a)), f'短句：規律＝{規}', f'所求：往後推 {步數} 項 → ' + '、'.join((str(y) for y in L[len(a):])), f'答：{v}']}

def _二七分人(序='均分人數'):
    return [r for r in _說表全() if r['類'] == '讀' and r.get('序') == 序]

def _二七均分人(q):
    if not 開('二七均分人') or _二六深[0]:
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    句們 = [x.strip() for x in _切句(s) if x.strip()]
    if len(句們) < 2:
        return None
    樣 = '(?:If )?(?P<s>[A-Z][a-z]+|he|she|they|He|She|They) (?:splits?|divides?|shares?|split|divided|shared) (?:the [a-z]+|them|it|all of them|all the [a-z]+|(?:her|his|their) [a-z]+) (?:evenly |equally |fairly )?(?P<介>among|with) (?P<g>[^,?]+?),? how many (?P<x>[a-z]+) (?:does|do|did|will|would) each (?:[a-z]+ )?(?:have|get|receive)\\s*\\?'
    m, 前 = (re.fullmatch(樣, 句們[-1]), 句們[:-1])
    if not m and len(句們) >= 3 and 句們[-1].startswith('How many '):
        m, 前 = (re.fullmatch(樣, 句們[-2].rstrip('.') + ', h' + 句們[-1][1:]), 句們[:-2])
    if not m:
        return None
    x, g = (m.group('x'), m.group('g').strip())
    人 = None
    for r in _二七分人():
        mg = r['re'].fullmatch(g)
        if mg and '同行' in r['動作']:
            for i, r2 in ((i, r2) for i in range(len(前)) for r2 in _二七分人('同行人數')):
                m2 = None if 人 else r2['re'].search(前[i])
                if m2:
                    人 = int(m2.group('n')) + 1
                    前[i] = 前[i][:m2.start()] + m2.expand(r2.get('改', '')) + 前[i][m2.end():]
            break
        if mg:
            人 = int(mg.group('n')) + ('＋1' in r['動作'] or m.group('介') == 'with')
            break
    if not 人:
        return None
    主 = re.match('([A-Z][a-z]+)\\b', 前[0]) if 前 else None
    if not 主 or 主.group(1) in ('The', 'A', 'An', 'There', 'If') or (m.group('s')[0].isupper() and m.group('s') not in (主.group(1), 'He', 'She', 'They')):
        return None
    本 = []
    for t in 前:
        t = re.sub('\\b(?:an?|one) (?:deck|bag|box|pack|jar|set|collection|pile|stack|bunch|carton) of (\\d+(?:\\.\\d+)?) ', '\\1 ', t)
        t = re.sub('\\b(?:an?|one) (?:deck|bag|box|pack|jar|set|collection|pile|stack|bunch|carton) of ([a-z]+) with (\\d+(?:\\.\\d+)?) \\1 in it\\b', '\\2 \\1', t)
        t = re.sub('\\b(?:then )?adds (\\d+(?:\\.\\d+)?) (?:more |additional |extra )?([a-z]+) to the [a-z]+', 'gets \\1 more \\2', t)
        t = re.sub('\\b(?:then )?added (\\d+(?:\\.\\d+)?) (?:more |additional |extra )?([a-z]+) to the [a-z]+', 'got \\1 more \\2', t)
        本.append(t if t.endswith(('.', '!')) else t + '.')
    子 = ' '.join(本) + f' How many {x} does {主.group(1)} have now?'
    _二六深[0] = 1
    try:
        r = 解(子)
    finally:
        _二六深[0] = 0
    if r.get('status') != 'ok':
        return None
    總 = Fraction(r['value'])
    v = 總 / 人
    if v.denominator != 1 or v <= 0:
        return None
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f"子問句：{子.split('. ')[-1]} → 總＝{總}"] + ['    ' + y for y in r.get('過程', [])] + [f'短句：（均分人數）among {g} → {人} 人', f'所求：每人＝{總} ÷ {人}', f'答：{v}']}

def _二七括號名(q):
    if not 開('二七括號名') or not re.search('[a-z]\\([a-z]+\\)', q):
        return None
    q2 = re.sub('(?<=[a-z])\\([a-z]+\\)', '', q)
    r = 解(q2)
    if r.get('status') != 'ok':
        return None
    return dict(r, 過程=list(r.get('過程', [])) + ['（讀英文二七：名詞後的括號註解拿掉重讀，例 kiwi(fruit) → kiwi）'])
_二七時RE = '(?:on (?:a )?)?(?P<t>monday|tuesday|wednesday|thursday|friday|saturday|sunday)\\b|in the (?P<t2>morning|afternoon|evening)\\b|(?P<t3>yesterday|today)\\b'
_二七全RE = '\\b(?:on a day|that day|in the day|in all|altogether|in total|on both days|all day)\\b'

def _二七時鍵(m):
    return (m.group('t') or m.group('t2') or m.group('t3')).lower()

def _二七時段帳(q):
    if not 開('二七時段帳'):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    句們 = [x.strip() for x in _切句(s) if x.strip()]
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    問 = 句們[-1]
    mq = re.fullmatch('How many (?P<more>more )?(?P<x>[a-z][a-z\\-]*(?: (?!(?:did|does|do|were|was|will)\\b)[a-z][a-z\\-]*)??) (?:(?:did|does|do|were|was|will) )?(?P<尾>[^?]*)\\?', 問, re.I)
    if not mq:
        return None
    x = _物(mq.group('x'))
    if not x.split():
        return None
    頭 = _單(x.split()[-1])[:max(3, len(_單(x.split()[-1])) - 1)]
    物RE = '(?:[a-z\\-]+ ){0,3}?' + re.escape(頭) + '[a-z]*'
    值, 總, 比, 事句 = ({}, None, [], {})
    for t in 句們[:-1]:
        t0 = t.rstrip('.').strip()
        for c in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+|\\s+while\\s+|\\s+but\\s+', t0):
            c = c.strip()
            nums = list(re.finditer('\\b(\\d+(?:\\.\\d+)?)\\b', c))
            some = re.search('(?i)\\bsome(?: more)?(?: (' + 物RE + '))?\\b', c)
            mc = re.search('(?i)\\b(\\d+(?:\\.\\d+)?) (more|fewer|less) (?:' + 物RE + ' )?[^.]*?\\b(?:' + _二七時RE + ')[^.]*?\\bthan (?:' + _二七時RE.replace('?P<t>', '?P<b>').replace('?P<t2>', '?P<b2>').replace('?P<t3>', '?P<b3>') + ')', c)
            if mc:
                a = _二七時鍵(mc)
                b = (mc.group('b') or mc.group('b2') or mc.group('b3')).lower()
                if mc.group(2).lower() != 'more' and (not 開('二八時段少')):
                    return None
                比.append((a, b, Fraction(mc.group(1)) * (1 if mc.group(2).lower() == 'more' else -1)))
                continue
            if 開('三一時段比較擋') and re.search('(?i)\\b(?:more|fewer|less)\\b[^.]*\\bthan\\b', c):
                return None
            我的 = [m for m in nums if re.match('\\s+' + 物RE + '\\b', c[m.end():], re.I) or re.match('\\s+more\\b', c[m.end():])]
            if any((not re.match('\\s+[a-z]', c[m.end():]) for m in nums if m not in 我的)):
                return None
            if os.environ.get('讀英文十三時長換', '1') != '0' and re.fullmatch('(?:second|minute|hour|day|week)s?', x.split()[-1]) and any((re.match('\\s+(?:second|minute|hour|day|week)s?\\b', c[m.end():], re.I) for m in nums if m not in 我的)):
                return None
            時們 = list(re.finditer(_二七時RE, c, re.I))
            if not 我的 and (not some):
                continue
            if len(我的) + (1 if some and (not 我的) else 0) != 1:
                return None
            v = Fraction(我的[0].group(1)) if 我的 else None
            if re.search('(?i)\\ba total of\\b', c) or (re.search('(?i)' + _二七全RE, c) and (not 時們)):
                if 總 is not None or v is None:
                    return None
                總 = v
                continue
            if len(時們) != 1:
                return None
            k = _二七時鍵(時們[0])
            if k in 值:
                return None
            值[k] = v
            事句[k] = t
    if not 值:
        return None
    尾 = mq.group('尾')
    問詞 = {_lem(w) for w in re.findall('[a-z]+', 尾.lower())} - _二七停 - {'he', 'she', 'they', 'it', 'altogether', 'total', 'all', 'both', 'day', 'days', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'morning', 'afternoon', 'evening', 'yesterday', 'today', 'and', 'in', 'on'}
    問詞 -= {_lem(w) for w in re.findall('[a-z]+', x)}
    for t in 事句.values():
        有 = {_lem(w) for w in re.findall('[a-z]+', t.lower())}
        if 問詞 - 有:
            return None
    if re.search('\\b(?:after|before|left|each|per|every|times|twice|half)\\b', 尾 + ' ' + ' '.join(句們[:-1]), re.I):
        return None
    問時 = [m.group(0).lower() for m in re.finditer('\\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|morning|afternoon|evening|yesterday|today)\\b', 尾, re.I)]
    mth = re.search('(?i)\\bthan (?:' + _二七時RE + ')', 尾)
    for _, b, _ in 比:
        值.setdefault(b, 值.get(b))
    for a, _, _ in 比:
        值.setdefault(a, None)
    for k in 問時:
        值.setdefault(k, None)
    eqs = [('比', a, b, n) for a, b, n in 比] + ([('總',)] if 總 is not None else [])
    for _ in range(len(eqs) + 1):
        for e in eqs:
            if e[0] == '比':
                _, a, b, n = e
                if 值[a] is None and 值[b] is not None:
                    值[a] = 值[b] + n
                elif 值[b] is None and 值[a] is not None:
                    值[b] = 值[a] - n
            else:
                未 = [k for k, v in 值.items() if v is None]
                if len(未) == 1:
                    值[未[0]] = 總 - sum((v for v in 值.values() if v is not None))
    if mq.group('more'):
        if not mth or len(問時) != 2:
            return None
        A, B = 問時
        if 值.get(A) is None or 值.get(B) is None:
            return None
        v = 值[A] - 值[B]
        式 = f'{A} − {B}'
    elif 問時:
        if re.search('(?i)\\bthan\\b', 尾) or any((值.get(k) is None for k in 問時)):
            return None
        v = sum((值[k] for k in 問時))
        式 = '＋'.join(問時)
    else:
        if not re.search(_二七全RE, 尾, re.I):
            return None
        if 總 is not None:
            v = 總
        elif all((v is not None for v in 值.values())):
            v = sum(值.values())
        else:
            return None
        式 = '全部時段'
    if v is None or v < 0:
        return None
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：（時段分帳）{x}：' + '、'.join((f'{k}＝{w}' for k, w in 值.items()))] + ([f'短句：總＝{總}＝Σ 各時段'] if 總 is not None else []) + [f"短句：{a}＝{b}{('＋' if n >= 0 else '−')}{abs(n)}" for a, b, n in 比] + [f'所求：{式}', f'答：{v}']}
_二七錢RE = '(?:\\$\\s?(?P<a>\\d+(?:\\.\\d+)?)(?: dollars)?|(?P<b>\\d+(?:\\.\\d+)?) dollars)'

def _二七前後賺(q):
    if not 開('二七前後賺'):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    s = re.sub('\\s+', ' ', s).strip()
    句們 = [m for m in re.finditer('[^.?!]+[.?!]?', s) if m.group(0).strip()]
    if len(句們) < 3 or not 句們[-1].group(0).strip().endswith('?'):
        return None
    mq = re.fullmatch('\\s*How much money did (?P<s>[A-Z][a-z]+|he|she) (?:make|earn|get paid|get|receive)\\b[^?]*\\?', 句們[-1].group(0))
    if not mq:
        return None
    前, 後 = ({}, {})

    def 誰(名, 位):
        if 名 and 名.lower() not in ('he', 'she'):
            return 名.lower()
        return 代名主詞回指(s, 位, 名 or 'she') if 名 else None
    for m0 in 句們[:-1]:
        t, st = (m0.group(0), m0.start())
        mh = re.match('\\s*(?:(?:Last|On|This) [A-Za-z]+,? )?(?P<s>[A-Z][a-z]+|He|She)\\b', t)
        主 = 誰(mh.group('s'), st + mh.start('s')) if mh and mh.group('s') not in ('Last', 'On', 'This', 'Over', 'The', 'A') else None
        用 = set()
        for m in re.finditer('\\b(?:(?P<n>[A-Z][a-z]+|he|she) )?(?P<now>now )?(?:(?P<n2>[A-Z][a-z]+|he|she) )?(?P<v>had|has|have) ' + _二七錢RE, t):
            名 = m.group('n') or m.group('n2')
            if 名 and 名 in ('Last', 'Now'):
                名 = None
            p = 誰(名, st + m.start()) if 名 else 主
            if not p:
                return None
            v = Fraction(m.group('a') or m.group('b'))
            現 = bool(m.group('now')) or bool(re.search('\\bnow\\b', t[:m.start()])) or (m.group('v') == 'has' and bool(re.search('\\bnow\\b', t)))
            表 = 後 if 現 else 前
            if p in 表:
                return None
            表[p] = v
            用.add(m.start('a') if m.group('a') else m.start('b'))
        for m in re.finditer('\\d+(?:\\.\\d+)?', t):
            if not any((abs(m.start() - u) <= 2 for u in 用)):
                return None
    S = 誰(mq.group('s'), 句們[-1].start() + mq.start('s'))
    if not S or S not in 前 or S not in 後:
        return None
    v = 後[S] - 前[S]
    if v < 0:
        return None
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：（前後差）{S} 之前有 {前[S]}、現在有 {後[S]}（中間的事件是賺錢）', f'所求：賺＝{後[S]} − {前[S]}', f'答：{v}']}
_二七停 = {'the', 'a', 'an', 'of', 'in', 'on', 'at', 'to', 'for', 'his', 'her', 'their', 'that', 'this', 'during', 'after', 'before', 'by', 'with', 'did', 'does', 'do'}

def _二七兩動比(q):
    if not 開('二七兩動比'):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    句們 = [x.strip() for x in _切句(s) if x.strip()]
    if len(句們) < 2:
        return None
    mq = re.fullmatch('How many more (?P<x>[a-z][a-z\\- ]*?) did (?:[A-Z][a-z]+|he|she|they) (?P<v1>[a-z]+)\\b[^?]*? than (?:(?:[A-Z][a-z]+|he|she|they) )?(?:did )?(?P<v2>[a-z]+)\\b[^?]*\\?', 句們[-1])
    if not mq:
        return None
    v1, v2 = (_lem(mq.group('v1')), _lem(mq.group('v2')))
    if v1 == v2:
        return None
    事 = {}
    for t in 句們[:-1]:
        for m in re.finditer('\\b(?P<v>[a-z]+) (?P<n>\\d+(?:\\.\\d+)?)\\b', t):
            事.setdefault(_lem(m.group('v')), []).append(Fraction(m.group('n')))
    if len(事.get(v1, ())) != 1 or len(事.get(v2, ())) != 1:
        return None
    v = 事[v1][0] - 事[v2][0]
    if v < 0:
        return None
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：（兩動詞）{v1} 的量＝{事[v1][0]}、{v2} 的量＝{事[v2][0]}', f'所求：{v1} − {v2}', f'答：{v}']}

def _二七全程(q):
    if not 開('二七全程'):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    s = re.sub('\\s+', ' ', s).strip()
    if len(re.findall('\\d+(?:\\.\\d+)?', s)) != 2:
        return None
    import 規則語言 as _規語
    程 = _規語.編譯('量·全程')
    mt = re.search('\\b(?P<n>\\d+(?:\\.\\d+)?)[- ](?P<u>[a-z]+?)s?(?: long\\b|-[a-z]+|\\b(?= (?:[a-z]+ )?' + 程 + '\\b))', s) or re.search('\\b' + 程 + ' (?:of|that is|is|with|has|had) (?P<n>\\d+(?:\\.\\d+)?) (?P<u>[a-z]+?)s?\\b', s)
    if not mt:
        return None
    u = mt.group('u')
    md = [m for m in re.finditer('\\b(?P<n>\\d+(?:\\.\\d+)?) (?P<u>[a-z]+?)s?\\b', s) if m.start() != mt.start('n')]
    if len(md) != 1 or md[0].group('u') != u or md[0].start() < mt.start():
        return None
    mq = re.search('(?i)how many (?:more )?' + re.escape(u) + 's? (?:(?:do|does|will) (?:[a-z]+ ){1,2}(?:need to|have left to|have to|still need to) [a-z]+|remain|are left|is left|are remaining)\\b[^?]*\\?$', s)
    if not mq:
        return None
    N, M = (Fraction(mt.group('n')), Fraction(md[0].group('n')))
    if M > N:
        return None
    v = N - M
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：（全程）全程＝{N} {u}；已做＝{M} {u}', f'所求：剩＝{N} − {M}', f'答：{v}']}
_二七量RE = '(?P<n>\\d+(?:\\.\\d+)?|some(?: more)?|half an?|a half)(?: (?P<u>cups?|teaspoons?|tablespoons?|ounces?|pounds?|grams?|scoops?|spoons?))?(?: of (?P<x>[a-z]+))?'

def _二七食譜(q):
    if not 開('二七食譜'):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    句們 = [x.strip() for x in _切句(s) if x.strip()]

    def 項們(t):
        out = []
        for m in re.finditer(_二七量RE, t):
            if not (m.group('u') or m.group('x')):
                continue
            n = m.group('n').lower()
            v = None if n.startswith('some') else Fraction(1, 2) if 'half' in n else Fraction(n)
            out.append((v, (m.group('u') or '').rstrip('s'), m.group('x')))
        return out
    需, 放, 條, 問 = (None, None, None, None)
    for t in 句們:
        mr = re.search('\\b(?:recipe|it)(?: for [a-z ]+?)? (?:calls|called|asks|asked) for (?P<l>.+?)\\.?$', t, re.I)
        mp = re.search('\\b(?:has |had |have )?already (?:put in|added|poured in|used) (?P<l>.+?)\\.?$', t, re.I)
        if 開('三十食譜寬'):
            mr = mr or re.fullmatch('(?:It|(?:The|This|That|Her|His|Their) [a-z]+(?: [a-z]+)?) (?:calls? for|called for|asks? for|asked for|requires?|required|needs?|needed) (?P<l>[^.]+?)\\.?', t)
            if not mp and re.search('\\balready\\b|\\bso far\\b', t, re.I):
                mp = re.fullmatch('(?:So far,? )?(?:she|he|they|She|He|They|[A-Z][a-z]+) (?:has |had |have )?(?:already )?(?:put|added|poured|used|mixed|scooped|stirred|dumped|measured|tossed|sprinkled|thrown|threw|spooned) (?:in |into the [a-z]+ )?(?P<l>\\d[^.]*?)(?: (?:in|into) (?:the|a|her|his|their) [a-z]+)?(?: already| so far)?\\.?', t)
        mc = re.fullmatch('If (?:she|he|they) still needs? (?:to (?:add|put in) )?(?P<n>\\d+(?:\\.\\d+)?) more (?P<u>[a-z]+) of (?P<x>[a-z]+)(?: than (?:(?:[a-z]+) of )?(?P<y>[a-z]+))?\\s*[.?]?', t)
        if t.endswith('?'):
            if 問 is not None:
                return None
            問 = t
        elif mr:
            if 需 is not None:
                return None
            需 = 項們(mr.group('l'))
        elif mp:
            if 放 is not None:
                return None
            放 = 項們(mp.group('l'))
        elif mc:
            條 = mc
        elif re.search('\\d', t):
            return None
    if not 需 or 放 is None or 問 is None:
        return None
    if any((x is None for _, _, x in 需)) or len({x for _, _, x in 需}) != len(需):
        return None
    料 = [x for _, _, x in 需]
    單 = {u for _, u, _ in 需 if u}
    if len(單) > 1:
        return None
    U = 單.pop() if 單 else ''

    def 常(v):
        return {'': v}

    def 加(a, b, k=1):
        o = dict(a)
        for kk, vv in b.items():
            o[kk] = o.get(kk, 0) + k * vv
        return o
    需式 = {x: 常(v) if v is not None else {f'需{x}': Fraction(1)} for v, _, x in 需}
    放式 = {x: 常(Fraction(0)) for x in 料}
    for v, u, x in 放:
        if x is None:
            if len(料) != 1:
                return None
            x = 料[0]
        if x not in 料 or (u and U and (u != U)):
            return None
        放式[x] = 常(v) if v is not None else {f'放{x}': Fraction(1)}
    還 = lambda x: 加(需式[x], 放式[x], -1)
    等式 = []
    if 條:
        if 條.group('x') not in 料 or (條.group('y') and 條.group('y') not in 料) or 條.group('u').rstrip('s') != U:
            return None
        e = 還(條.group('x'))
        if 條.group('y'):
            e = 加(e, 還(條.group('y')), -1)
        等式.append(加(e, 常(Fraction(條.group('n'))), -1))
    m1 = re.fullmatch('How many more (?P<u>[a-z]+)(?: of (?P<x>[a-z]+))?(?: than (?:(?:[a-z]+) of )?(?P<y>[a-z]+))? (?:does|do|will|would) (?:she|he|they|[A-Z][a-z]+) (?:still )?need to (?:add|put in|use)(?: now)?\\s*\\?', 問)
    if not m1 and 開('三十食譜寬'):
        m1 = re.fullmatch('How many more (?P<u>[a-z]+)(?: of (?P<x>[a-z]+))?(?: than (?:(?:[a-z]+) of )?(?P<y>[a-z]+))? (?:does|do|will|would|should|must|can) (?:she|he|they|[A-Z][a-z]+) (?:still )?(?:need to |have to )?(?:add|put in|put|use|pour|pour in|mix in|scoop|stir in|measure|spoon)(?: in)?(?: now)?\\s*\\?', 問)
    m2 = re.fullmatch('How many (?P<u>[a-z]+) of (?P<x>[a-z]+) (?:did|has|had) (?:she|he|they|[A-Z][a-z]+) (?:already )?(?:put in|added)\\s*\\?', 問)
    m3 = re.fullmatch('How many (?P<u>[a-z]+) of (?P<x>[a-z]+) (?:did|does) the recipe (?:require|call for|need)\\s*\\?', 問)
    m = m1 or m2 or m3
    if not m or m.group('u').rstrip('s') != (U or m.group('u').rstrip('s')):
        return None
    x = m.group('x') or (料[0] if len(料) == 1 else None)
    if x not in 料:
        return None
    if m1:
        目 = 還(x)
        if m1.group('y'):
            if m1.group('y') not in 料:
                return None
            目 = 加(目, 還(m1.group('y')), -1)
    elif m2:
        目 = 放式[x]
    else:
        目 = 需式[x]
    未 = {k for e in [目] + 等式 for k, c in e.items() if k and c}
    解 = {}
    if 未:
        if len(未) != 1 or len(等式) != 1:
            return None
        k = 未.pop()
        c = 等式[0].get(k, 0)
        if not c:
            return None
        解[k] = -等式[0].get('', 0) / c
    v = 目.get('', 0) + sum((c * 解.get(k, 0) for k, c in 目.items() if k))
    if any((k and c and (k not in 解) for k, c in 目.items())) or v < 0:
        return None
    寫 = lambda e: ' '.join((f"{('+' if c >= 0 else '−')}{abs(c)}·{k}" if k else f"{('+' if c >= 0 else '−')}{abs(c)}" for k, c in e.items() if c)) or '0'
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': ['短句：（食譜）需 ' + '、'.join((f'{x}＝{寫(需式[x])}' for x in 料)), '短句：已放 ' + '、'.join((f'{x}＝{寫(放式[x])}' for x in 料)), '短句：還要(X)＝需(X) − 放(X)'] + [f'等式：{寫(e)} ＝ 0' for e in 等式] + [f'解：{k}＝{c}' for k, c in 解.items()] + [f'所求：{寫(目)}', f'答：{v}']}

def _二六需要(q):
    if not 開('二六需要') or _二六深[0]:
        return None
    try:
        句們 = [x.strip() for x in _前切(q)[1] if x.strip()]
    except Exception:
        return None
    if len(句們) < 3:
        return None
    mq = _二六需問.fullmatch(句們[-1])
    if not mq:
        return None
    需 = [(i, _二六需句().fullmatch(t)) for i, t in enumerate(句們[:-1])]
    需 = [(i, m) for i, m in 需 if m]
    if len(需) != 1:
        return None
    i, m = 需[0]
    qx = _物(mq.group('x'))
    nx = _物(m.group('x')) if m.group('x') else None
    u = m.group('u')
    同物 = nx and (_單(_頭(nx)) == _單(_頭(qx)) or qx.endswith(' ' + nx)) or (u and _單(_頭(qx)) == _單(u)) or (u and (not nx))
    if not 同物:
        return None
    名 = f"{u} of {mq.group('x')}" if u and (not nx or nx == qx) and (_單(u) != _單(_頭(qx))) else mq.group('x')
    前 = [t for j, t in enumerate(句們[:-1]) if j != i]
    if 開('三二件非單位'):
        for t in 前:
            for mc in re.finditer('\\b\\d+(?:\\.\\d+)? (?P<c>[a-z]+) of (?:(?:the|his|her|their) )?(?P<x>[a-z]+)', t):
                if _單(mc.group('x')) == _單(_頭(qx)) and _單(mc.group('c')) != _單(u or '') and (_單(mc.group('c')) != _單(_頭(qx))):
                    return None
    子 = ' '.join((t if t.endswith(('.', '!')) else t + '.' for t in 前)) + f" How many {名} does {mq.group('s')} have now?"
    _二六深[0] = 1
    try:
        r = 解(子)
    finally:
        _二六深[0] = 0
    if r.get('status') != 'ok' and len(前) == 1 and (len(re.findall('\\d+(?:\\.\\d+)?', 前[0])) == 1):
        mh = re.fullmatch('(?:[Tt]he |[Aa]n? )?(?P<h>[A-Za-z]+) (?:has|had|have|owns|keeps|stores) (?P<n>\\d+(?:\\.\\d+)?) (?:(?P<u>' + _十三單位 + ') of )?(?P<x>[a-z][a-z\\- ]*?)(?: (?:in|at|on) (?:storage|stock|the [a-z]+|his [a-z]+|her [a-z]+|their [a-z]+))?\\.?', 前[0])
        if mh and '--不要讀解_二七需主' not in sys.argv:
            _代們 = {'he', 'she', 'they', 'it', 'i', 'we', 'you'}
            名們 = {re.sub('^(?:the|a|an) ', '', x.strip().lower()) for x in (mh.group('h'), m.group('s'), mq.group('s'))}
            if len(名們 - _代們) > 1:
                mh = None
        if mh and (_單(_頭(_物(mh.group('x')))) == _單(_頭(qx)) or qx.endswith(' ' + _物(mh.group('x')))) and ((mh.group('u') or '')[:2] == (u or '')[:2]):
            r = {'status': 'ok', 'value': Fraction(mh.group('n')), '過程': [f'短句：（已有）{前[0]}']}
    if r.get('status') != 'ok':
        return None
    try:
        有, N = (Fraction(r['value']), Fraction(m.group('n').replace(',', '')))
    except Exception:
        return None
    if not 0 <= 有 < N:
        return None
    v = N - 有
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f"短句：（需要）{m.group('s')} 需要 {名} = {N}（目標量，不是持有）", f"子問句：{(子.split('. ')[-1] if '. ' in 子 else 子)} → 已有 = {有}"] + ['    ' + x for x in r.get('過程', [])] + [f'所求：還差 = 需要 − 已有 = {N} − {有}', f'答：{v}']}
_二八比詞 = {'more': 1, 'farther': 1, 'further': 1, 'longer': 1, 'taller': 1, 'higher': 1, 'older': 1, 'extra': 1, 'fewer': -1, 'less': -1, 'lesser': -1, 'shorter': -1, 'lower': -1, 'younger': -1}
_二八比擋 = re.compile('\\b(?:times (?:as|more|fewer|less|longer|larger|bigger|greater|that|the|what|his|her|its|their)|twice|thrice|half|each|per|every|percent|ratio|average|double|triple|quarter|third|fraction|ages?|years? old|total|sum|rest|remaining|left|some|already|initially|originally|instead|would|could|should|digits?|together|both|combined|than (?:he|she|they|it) )\\b|%|:', re.I)
_二八主RE = '(?P<s>[Tt]he(?: [A-Z][a-z]+)+(?: (?:family|team|class|club|group))?|[Tt]he [a-z]+|[Aa]n? [a-z]+(?: [a-z]+)?|[Hh]e|[Ss]he|[Tt]hey|[Ww]e|I|(?!The\\b)[A-Z][a-z]+(?: [A-Z][a-z]+)?)'
_二八錢RE = re.compile('\\$\\s?(\\d[\\d,]*(?:\\.\\d+)?)')

def _二八比較鏈(q):
    if not 開('二八比較鏈'):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    s = _二八錢RE.sub(lambda m: m.group(1).replace(',', '') + ' dollars', s)
    s = re.sub('(\\d+)\\.00\\b', '\\1', s)
    if re.search('\\d-[a-z]', s):
        return None
    句們 = [x.strip() for x in _切句(s) if x.strip()]
    if 句們 and (mi := re.fullmatch('If (?P<h>[^,?]+), (?P<q>how .+\\?)', 句們[-1])):
        句們 = 句們[:-1] + [mi.group('h') + '.', 'H' + mi.group('q')[1:]]
    if len(句們) < 2 or not 句們[-1].endswith('?') or any(('?' in x for x in 句們[:-1])):
        return None
    問 = 句們[-1]
    節點, 式們, 末人, 末點, 用數 = ([], [], None, None, [])

    def 新點(主, 動, 物, 詞, v=None):
        節點.append(dict(主=主, 動=動, 物=物, 詞=詞, v=v))
        return len(節點) - 1

    def 正主(x):
        nonlocal 末人
        if x is None:
            return None
        if x.lower() in ('he', 'she', 'they'):
            return 末人
        x = re.sub('^[Tt]he ', '', x).lower()
        if x not in ('we', 'i'):
            末人 = x
        return x
    物頭 = lambda x: _單(x.split()[-1]) if x else None
    前主 = 前動 = None
    for t in 句們[:-1]:
        t0 = re.sub('^(?:So|And|Then|Also|If|Last [a-z]+|This [a-z]+|On [A-Z][a-z]+),?\\s+', '', t.rstrip('.!').strip())
        if re.search('\\d', t0) and _二八比擋.search(t0):
            return None
        子們 = [c.strip() for c in re.split(',?\\s+and\\s+(?=\\d|(?:he|she|they|we|I|[A-Z][a-z]+) [a-z])|,\\s+(?=(?:he|she|they) [a-z])', t0) if c.strip()]
        for c in 子們:
            ns = re.findall('\\b\\d+(?:\\.\\d+)?\\b', c)
            if not ns:
                if re.search('\\bthan\\b', c):
                    return None
                mn = re.match('(?!The\\b|In\\b|On\\b|At\\b|Some\\b|My\\b|Our\\b|After\\b|Being\\b|When\\b|While\\b)([A-Z][a-z]+)(?: (and|is|was|has|had|[a-z]+ed)\\b)', c)
                if mn:
                    末人 = None if mn.group(2) == 'and' else mn.group(1).lower()
                mg = re.match('The ((?:[A-Z][a-z]+ )+(?:family|team|class|club|group))\\b', c)
                if mg:
                    末人 = mg.group(1).lower()
                continue
            if _二八比擋.search(c):
                return None
            m = re.fullmatch(_二八主RE + ' (?P<v>[a-z]+) (?P<r>.+)', c)
            if m:
                主, 動, rest = (正主(m.group('s')), _lem(m.group('v')), m.group('r'))
                if 主 is None:
                    return None
            elif re.match('\\d', c) and 前主:
                主, 動, rest = (前主, 前動, c)
            else:
                return None
            if 主 == 'it':
                continue
            if 動 in ('is', 'was', 'are', 'were', 'be'):
                return None
            前主, 前動 = (主, 動)
            mc = re.fullmatch('(?P<n>\\d+(?:\\.\\d+)?) (?:(?P<u>[a-z]+) )?(?P<d>' + '|'.join(_二八比詞) + ')(?: (?P<x>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*){0,2}?))? than (?P<R>.+)', rest)
            if mc:
                if len(ns) != 1:
                    return None
                x = mc.group('x') or mc.group('u')
                R = mc.group('R').strip()
                mr = re.fullmatch('(?P<h>that|[A-Z][a-z]+|the [a-z]+|[a-z][a-z\\-]*(?: [a-z][a-z\\-]*){0,2}?)(?: (?P<tail>(?:in|on|at|during|for|after|before)\\b.*))?', R)
                if not mr:
                    return None
                h, tail = (mr.group('h'), mr.group('tail') or '')
                詞L = {_lem(w) for w in re.findall('[a-z]+', tail.lower())} - _二五停
                if h == 'that':
                    if 末點 is None:
                        return None
                    r = 末點
                elif (re.fullmatch('[A-Z][a-z]+|the [a-z]+', h) or h in {nd['主'] for nd in 節點}) and re.sub('^the ', '', h).lower() not in ('first', 'second', 'other', 'last'):
                    hh = re.sub('^the ', '', h).lower()
                    候 = [i for i, nd in enumerate(節點) if nd['主'] == hh and (nd['動'] == 動 or nd['動'] is None)]
                    if len(候) > 1:
                        return None
                    if not 候 and any((物頭(nd['物']) == _單(hh) for nd in 節點)):
                        候 = [i for i, nd in enumerate(節點) if 物頭(nd['物']) == _單(hh) and nd['主'] == 主]
                        if len(候) != 1:
                            return None
                    r = 候[0] if 候 else 新點(hh, 動, x, set())
                    if not 候 and x is None:
                        return None
                else:
                    if tail or h in ('he', 'she', 'they', 'him', 'her', 'them', 'what', 'those'):
                        return None
                    候 = [i for i, nd in enumerate(節點) if nd['物'] and (nd['物'] == h or nd['物'].endswith(' ' + h) or (物頭(nd['物']) == 物頭(h) and len(h.split()) == 1))]
                    if len(候) != 1:
                        return None
                    r = 候[0]
                if x is None:
                    x = 節點[r]['物']
                if x is None:
                    return None
                候L = [i for i, nd in enumerate(節點) if i != r and nd['主'] == 主 and (nd['動'] == 動) and (nd['物'] == x) and (not 詞L)]
                if len(候L) > 1:
                    return None
                L = 候L[0] if 候L else 新點(主, 動, x, 詞L)
                式們.append((L, r, _二八比詞[mc.group('d')] * Fraction(mc.group('n'))))
                用數.append(L)
                末點 = L
                continue
            mf = re.fullmatch('(?P<n>\\d+(?:\\.\\d+)?) (?P<x>[a-z][a-z\\-]*(?: (?!(?:in|on|at|to|for|from|during|last|this|without|with|and)\\b)[a-z][a-z\\-]*){0,3})(?: (?P<tail>(?:in|on|at|to|for|from|during|last|this|without|with)\\b.*))?', rest)
            if not mf or len(ns) != 1:
                return None
            詞 = {_lem(w) for w in re.findall('[a-z]+', (mf.group('tail') or '').lower())} - _二五停
            舊 = [i for i, nd in enumerate(節點) if nd['v'] is None and nd['主'] == 主 and (nd['動'] == 動) and (nd['物'] == mf.group('x')) and (nd['詞'] == 詞)]
            if len(舊) == 1:
                節點[舊[0]]['v'] = Fraction(mf.group('n'))
                末點 = 舊[0]
                continue
            末點 = 新點(主, 動, mf.group('x'), 詞, Fraction(mf.group('n')))
    if not 式們:
        return None
    for _ in range(len(式們) + 1):
        for L, r, n in 式們:
            if 節點[L]['v'] is None and 節點[r]['v'] is not None:
                節點[L]['v'] = 節點[r]['v'] + n
            elif 節點[r]['v'] is None and 節點[L]['v'] is not None:
                節點[r]['v'] = 節點[L]['v'] - n
    mq = re.fullmatch('How (?:many|much|far|long|tall|high)(?: (?P<x>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?))? (?:did|does|do|will) (?P<s>[Tt]he (?:[A-Z][a-z]+ )*[a-z]+|[A-Z][a-z]+(?: and [A-Z][a-z]+)?|he|she|they|we|I|you|[a-z]+) (?P<v>[a-z]+)(?P<tail>(?: [^?]*)?)\\?', 問) or re.fullmatch('How (?:many|much)(?: (?P<x>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?))? (?:were|was) (?P<s>)(?P<v>[a-z]+)(?P<tail>(?: [^?]*)?)\\?', 問)
    if not mq:
        return None
    qx = mq.group('x')
    qs = mq.group('s').strip()
    qv = _lem(mq.group('v'))
    tail = mq.group('tail').strip()
    if re.search('\\b(?:each|per|every|more|than)\\b', tail + ' ' + (qx or '')):
        return None
    全 = bool(re.search('\\b(?:in all|altogether|in total|total|combined|together)\\b', tail)) or qs.lower() in ('they', 'the two groups', 'we') or ' and ' in qs
    if ' and ' in qs and {x.lower() for x in qs.split(' and ')} != {nd['主'] for nd in 節點}:
        return None
    if ' and ' in qs:
        qs = 'they'
    tail2 = re.sub('\\b(?:in all|altogether|in total|total|combined|together)\\b', '', tail)
    詞Q = {_lem(w) for w in re.findall('[a-z]+', tail2.lower())} - _二五停
    錢 = {'dollar', 'cent'}

    def 物配(nd):
        if not qx:
            return True
        if qx in ('money',):
            return 物頭(nd['物']) in 錢
        return nd['物'] == qx or (物頭(nd['物']) == 物頭(qx) and (len(qx.split()) == 1 or nd['物'].endswith(qx)))

    def 主配(nd):
        if not qs or qs.lower() in ('they', 'he', 'she', 'we', 'i'):
            return qs.lower() not in ('he', 'she') or nd['主'] == 末人
        return nd['主'] == re.sub('^the ', '', qs.lower())
    if 全:
        選 = [i for i, nd in enumerate(節點) if 物配(nd)]
        if len(選) != len(節點) or (len({物頭(nd['物']) for nd in 節點}) != 1 and qx != 'money'):
            return None
        if qs.lower() not in ('they', 'we', 'the two groups') and (not all((主配(節點[i]) for i in 選))):
            return None
    else:
        選 = [i for i, nd in enumerate(節點) if 物配(nd) and 主配(nd) and (nd['動'] == qv or qv in ('have', 'be')) and (詞Q <= nd['詞'])]
        if len(選) > 1:
            選 = [i for i in 選 if 節點[i]['詞'] == 詞Q]
        if len(選) != 1:
            return None
        鏈 = {選[0]}
        for _ in range(len(式們) + 1):
            for L, r, _n in 式們:
                if L in 鏈 or r in 鏈:
                    鏈 |= {L, r}
        if 鏈 != set(range(len(節點))):
            return None
    if any((節點[i]['v'] is None or 節點[i]['v'] < 0 for i in 選)):
        return None
    v = sum((節點[i]['v'] for i in 選))
    if v <= 0:
        return None
    名 = lambda nd: f"量({nd['主']}, {nd['動']}, {nd['物']}{(', ' + ' '.join(sorted(nd['詞'])) if nd['詞'] else '')})"
    過 = [f'短句：（比較鏈）{名(nd)}' + (f"＝{nd['v']}" if nd['v'] is not None else '') for nd in 節點]
    過 += [f"短句：{名(節點[L])}＝{名(節點[r])}{('＋' if n >= 0 else '−')}{abs(n)}（比較句：靜態關係，不是事件）" for L, r, n in 式們]
    過 += [f'所求：' + ' ＋ '.join((名(節點[i]) for i in 選)) + f'＝{v}', f'答：{v}']
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': 過}

def _二八進出表():
    if '進出動詞' not in _知快:
        try:
            import json as _json
            d = _json.load(open(os.path.join(_HERE, '知識庫', '進出動詞.json'), encoding='utf-8'))
            _知快['進出動詞'] = {k: [' '.join((_lem(w) for w in p.split())) for p in d.get(k, [])] for k in ('進', '出', '觀察')}
            _知快['進出動詞']['放回'] = list(d.get('放回', []))
        except Exception:
            _知快['進出動詞'] = {'進': [], '出': [], '觀察': [], '放回': []}
    return _知快['進出動詞']
_二八量RE = '(?P<n>\\d+(?:\\.\\d+)?)|(?P<u>some(?: more| new)?|additional|a group of|several|a few(?: more)?)'
_二八持 = '(?:has|have|had|held|holds|carried|carries|contained|contains|owned|owns|are|were|is|was|started with|made a tower with)'

def _二八前後未知(q):
    if not 開('二八前後未知'):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    s = re.sub('\\b(\\d+)-(\\d+)\\b', lambda m: str(int(m.group(1)) + int(m.group(2))) if int(m.group(1)) % 100 == 0 and int(m.group(2)) < 100 else m.group(0), s)
    句們 = [x.strip() for x in _切句(s) if x.strip()]
    if len(句們) < 3 or not 句們[-1].endswith('?') or any(('?' in x for x in 句們[:-1])):
        return None
    if re.search('\\b(?:each|per|every|times|twice|half|than|%|percent|cost|dollars?|cents?)\\b|\\$|\\d-[a-z]', s, re.I):
        return None
    表 = _二八進出表()
    子們 = []
    for t in 句們[:-1]:
        t0 = t.rstrip('.!').strip()
        子們 += [c.strip() for c in re.split(',? and (?=now\\b|then\\b|later\\b)|, and |, while |, then |\\. ', t0) if c.strip()]
    主人 = 物 = None
    段 = []
    for c in 子們:
        c1 = re.sub('^(?:(?:Once|When|After|Before|At|During|In|On|By)\\b[^,]*,\\s*|(?:At|During|In|On) (?:the )?[a-z ]+? (?=\\d)|When [a-z ]+? (?=there\\b)|(?:Later|Then|Now|Finally|After that|And then|and then|later|then)\\b,?\\s*)', '', c)
        末 = c1 != c or bool(re.search('\\b(?:now|left|altogether|in total|in all)\\b', c, re.I))
        c1 = re.sub('^(?:then|later|now),? ', '', c1, flags=re.I)
        量們 = list(re.finditer('\\b(?:' + _二八量RE + ')\\b', c1, re.I))
        if not 量們:
            if re.search('\\d', c1):
                return None
            continue
        if len(量們) != 1:
            return None
        mq = 量們[0]
        n = Fraction(mq.group('n')) if mq.group('n') else None
        前, 後 = (c1[:mq.start()].strip(), c1[mq.end():].strip())
        詞們 = re.findall('[a-z]+', c1.lower())
        L = ' ' + ' '.join(('be' if w in ('is', 'are', 'was', 'were') else _lem(w) for w in 詞們)) + ' '
        ms = re.fullmatch('(?:(?P<o>[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|(?:[Aa]n?|[Tt]he) [a-z]+(?: [a-z]+)?) (?:still |only )?' + _二八持 + '|[Tt]here (?:are|were|is|was)(?: now)?|(?P<o2>[A-Z][a-z]+) (?:collected|counted))', 前) if 前 else None
        if not 前 and re.match('(?:[a-z]+ ){0,2}?(?:were|are) (?:riding |seated |sitting |standing )?(?:on|in|at) ', 後):
            ms = True
        if ms and n is not None or (ms and mq.group('u') == 'some' and (not 段)):
            if not 段:
                o = ms.group('o') or ms.group('o2') if hasattr(ms, 'group') else None
                if o and o.lower() in ('he', 'she', 'they'):
                    return None
                主人 = (o or '').lower() or None
                mx = re.match('(?:of )?([a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?)', 後)
                物 = _單(mx.group(1).split()[-1]) if mx else None
                if mx and mx.group(1).split()[0] in ('more', 'of', 'in', 'on', 'at', 'left'):
                    物 = None
                段.append(('起', n, 1, c))
                continue
            if 末 or ms is True:
                o = ms.group('o') or ms.group('o2') if hasattr(ms, 'group') else None
                if o and re.fullmatch('[A-Z][a-z]+', o) and (o.lower() != 主人):
                    return None
                段.append(('終', n, 1, c))
                continue
            return None
        if not 段 or 段[-1][0] == '終':
            return None
        向 = None
        mg = re.search('\\bgave (?P<r>him|her|them|[A-Z][a-z]+)\\b', c1)
        mt = re.search('\\btook\\b.*\\bfrom (?P<r>him|her|them|[A-Z][a-z]+)\\b', c1)
        主c = re.match('([A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey)\\b', c1)
        主c = 主c.group(1).lower() if 主c else None
        if mg:
            向 = 1 if mg.group('r').lower() in ('him', 'her', 'them', 主人 or '') and 主c not in (主人, 'he', 'she') else -1 if 主c in (主人, 'he', 'she') else None
        elif mt:
            向 = -1 if mt.group('r').lower() in ('him', 'her', 'them', 主人 or '') and 主c not in (主人,) else None
        else:
            進 = [p for p in 表['進'] if f' {p} ' in L]
            出 = [p for p in 表['出'] if f' {p} ' in L]
            if 進 and (not 出):
                向 = 1
            elif 出 and (not 進):
                向 = -1
            elif not 進 and (not 出):
                for w in re.findall('[a-z]+', 前.lower() + ' ' + 後.lower()):
                    k = _動類(w)
                    if k in ('+', '-', '到', '離') and w not in ('has', 'have', 'had'):
                        自 = 主c in (主人, 'he', 'she', 'they') or (主c is None and 主人 is None)
                        向 = {'+': 1, '-': -1}.get(k) if 自 else {'到': 1, '離': -1}.get(k)
                        if k in ('到', '離') and 自 and (主人 is not None) and (主c in (主人,)):
                            向 = None
                        break
        if 向 is None:
            return None
        段.append(('事', n, 向, c))
    if len(段) < 3 or 段[0][0] != '起' or 段[-1][0] != '終' or any((x[0] != '事' for x in 段[1:-1])):
        return None
    未 = [i for i, x in enumerate(段) if x[1] is None]
    if len(未) != 1 or 段[-1][1] is None:
        return None
    問 = 句們[-1]
    if re.search('\\b' + 概念詞.正規('起點·問句含前', 位置='英文讀解.未知在首') + '\\b', 問, re.I):
        if 未[0] != 0:
            return None
    else:
        if 未[0] == 0 or re.search('\\b(?:left|now|altogether|in all|in total)\\b', 問, re.I):
            return None
        e = 段[未[0]][3]
        qw = {_lem(w) for w in re.findall('[a-z]+', 問.lower())} - _二五停 - {'many', 'much', 'how', 'get'}
        ew = {_lem(w) for w in re.findall('[a-z]+', e.lower())} - _二五停 - {'some', 'more', 'new', 'additional', 'group', 'get'}
        if not qw & ew:
            return None
    已 = sum((x[1] * x[2] for i, x in enumerate(段[:-1]) if i != 未[0]), Fraction(0))
    v = 段[-1][1] - 已
    if 未[0] != 0:
        v = v * 段[未[0]][2]
    if v <= 0:
        return None
    名 = lambda i: '起點' if 段[i][0] == '起' else '終點' if 段[i][0] == '終' else '進' if 段[i][2] > 0 else '出'
    過 = [f"短句：（前後未知）{名(i)} ＝ {(x[1] if x[1] is not None else 'a（未知）')}：{x[3]}" for i, x in enumerate(段)]
    過 += [f'等式：起點 ' + ' '.join((('＋' if x[2] > 0 else '−') + ' 事件' for x in 段[1:-1])) + ' ＝ 終點', f'所求：a ＝ {v}', f'答：{v}']
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': 過}

def _二八分裝(q):
    if not 開('二八分裝'):
        return None
    if 開('分裝兩類讓位') and re.search('(?i)\\beither \\d+\\b[^.?]*\\bor \\d+\\b|\\bwith a total of\\b', q):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    s = re.sub('\\s+', ' ', s).strip()
    if re.search('\\$|\\bdollars?\\b|\\bcents?\\b|%|\\b(?:times|twice|half|than|per|every|average|left over|remain(?:ing|der)?)\\b|\\d-[a-z]|\\d+\\.\\d', s, re.I):
        return None
    句們 = [x.strip() for x in _切句(s) if x.strip()]
    問 = 句們[-1] if 句們 else ''
    mi = re.search('(?:^|, )(?P<q>how many .+\\?)$', 問, re.I)
    if not mi:
        return None
    qq = mi.group('q')
    mq = re.match('how many (?P<c>[a-z]+)\\b', qq, re.I)
    if not mq:
        return None
    _二八容詞 = re.escape(_單(mq.group('c').lower())[:3]) + '[a-z]*'
    本 = s[:len(s) - len(qq)]
    率們 = list(re.finditer('(?:\\b(?P<k>\\d+)(?: (?P<x>[a-z][a-z\\- ]*?))? (?:in|on|into|per) each(?: of the)? (?P<c>' + _二八容詞 + ')\\b|\\beach (?P<c2>' + _二八容詞 + ') (?:can |could |would |will )?(?:only )?(?:holds?|held|has|had|contains?|seats?|fits?|takes?) (?P<k2>\\d+)\\b|\\b(?P<c3>' + _二八容詞 + ') (?:(?:that )?(?:can |could |would |will )?(?:only )?(?:holds?|held|seat|seats|fit|fits)|' + __import__('規則語言').編譯('句構·分詞持有') + ') (?P<k3>\\d+)(?: [a-z]+)? each\\b|\\b(?:only )?hold (?P<k4>\\d+) on each (?P<c4>' + _二八容詞 + ')\\b)', 本, re.I))
    if len(率們) != 1 or len(re.findall('\\beach\\b', 本, re.I)) != 1:
        return None
    mr = 率們[0]
    if re.match('(?: [a-z\\-]+){0,3} and \\d', 本[mr.end():]):
        return None
    k = Fraction(mr.group('k') or mr.group('k2') or mr.group('k3') or mr.group('k4'))
    c = (mr.group('c') or mr.group('c2') or mr.group('c3') or mr.group('c4')).lower()
    c頭 = lambda x: _單(x)[:3]
    if c頭(c) != c頭(mq.group('c').lower()) and (not (c頭(c) == 'bag' and mq.group('c').lower().startswith('bagg'))):
        return None
    if k <= 0:
        return None
    剩 = 本[:mr.start()] + ' @ ' + 本[mr.end():]
    數們 = list(re.finditer('\\b\\d+\\b', 剩))
    if not 數們 or len(數們) > 4:
        return None
    出詞 = "(?:ate|eaten|wilted|quit|left the|lost|broke|broken|died|spoiled|didn't show up|did not show up|gave away|sold|threw away|melted|popped|were rotten)"
    T = Fraction(0)
    式 = []
    _mx = re.search('\\d+ ([a-z]+)', mr.group(0))
    _X = _單(_mx.group(1)) if _mx and _mx.group(1).lower() not in ('in', 'on', 'into', 'per', 'each') else None
    if _X and _三四開('三四分裝同物'):
        _留 = []
        for m in 數們:
            _n = re.match(' ([a-z]+)\\b', 剩[m.end():])
            if _n and _n.group(1) not in ('of', 'more', 'and', 'in', 'on', 'at') and (_單(_n.group(1)) != _X) and re.search('\\b\\d+ ' + re.escape(_n.group(1)) + '\\b', 剩) and any((re.match(' ([a-z]+)\\b', 剩[m2.end():]) and _單(re.match(' ([a-z]+)\\b', 剩[m2.end():]).group(1)) == _X for m2 in 數們)):
                式.append(f'（{m.group(0)} {_n.group(1)}【未用：干擾】）')
                continue
            _留.append(m)
        數們 = _留
    for m in 數們:
        後 = 剩[m.end():m.end() + 45]
        前 = 剩[max(0, m.start() - 30):m.start()]
        _後名 = re.match(' (?:[a-z\\-]+ ){0,2}?([a-z]+)\\b', 後)
        if _四二開('四二分裝容器數') and _後名 and (c頭(_後名.group(1)) == c頭(c)):
            return None
        if re.match(' of them\\b| of (?:the|his|her) [a-z]+\\b', 後) and re.search(出詞, 後, re.I) or re.search(出詞 + '\\s*$', 前, re.I) or re.match('(?: [a-z]+){0,2} ' + 出詞, 後, re.I):
            T -= Fraction(m.group(0))
            式.append(f'− {m.group(0)}')
        else:
            if re.match(' (?:times|days?|weeks?|hours?|minutes?|years?|months?)\\b', 後):
                return None
            T += Fraction(m.group(0))
            式.append(f'＋ {m.group(0)}')
    if T <= 0:
        return None
    v = T / k
    註 = ''
    if v.denominator != 1:
        if re.search('\\bneed(?:ed)?\\b|\\btake\\b|\\bto (?:carry|seat|hold|fit)\\b', qq, re.I):
            v = Fraction(-(-v.numerator // v.denominator))
            註 = '【上整：不夠一個容器也要多一個】'
        elif re.search('\\b(?:could|can)\\b.*\\b(?:make|fill|fill up)\\b|\\bwould\\b.*\\bfill\\b', qq, re.I):
            v = Fraction(v.numerator // v.denominator)
            註 = '【捨去餘數】'
        else:
            return None
    if v <= 0:
        return None
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：（分裝）每個 {c} 裝 {k}', f"短句：總量 T ＝ {' '.join(式).lstrip('＋ ')} ＝ {T}", f"所求：{mq.group('c')} 數 ＝ T ÷ {k}{註}", f'答：{v}']}

def _二八需有(q):
    if not 開('二八需有'):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    s = re.sub('\\s+', ' ', s).replace('lbs.', 'lbs').strip()
    if re.search('\\b(?:each|per|every|times|twice|half|than|total|left|instead|require|requires)\\b|%|\\$|\\d-[a-z]', s, re.I):
        return None
    句們 = [x.strip() for x in _切句(s) if x.strip()]
    問 = 句們[-1] if 句們 else ''
    mi = re.search('(?:^|, )(?P<q>how (?:many|much) .+\\?)$', 問, re.I)
    if not mi:
        return None
    qq = mi.group('q')
    if not re.fullmatch('how (?:many|much) (?:more |additional |extra )?(?P<x>[a-z][a-z ]*?) (?:should|does|do|did|will|would|is|are)\\b.*\\b(?:need|needs|needed|buy|collect|gather|get|make|still need)\\b[^?]*\\?', qq, re.I):
        return None
    if not re.search('\\b(?:more|additional|extra|still)\\b', qq, re.I):
        return None
    qx = re.match('how (?:many|much) (?:more |additional |extra )?(?P<x>[a-z][a-z ]*?) (?:should|does|do|did|will|would|is|are)\\b', qq, re.I).group('x')
    本 = s[:len(s) - len(qq)]
    U = '(?:(?P<u>lbs|pounds?|cups?|cartons?|boxes|bags?|pieces?|feet|grams?|g|kg|liters?|gallons?|bottles?|packs?) (?:of )?)?'
    mn = list(re.finditer('\\b(?:needs?|needed|will need|would need)(?: to (?:have|collect|gather|make|buy|get))? (?P<n>\\d+(?:\\.\\d+)?) ' + U + '(?P<x>[a-z][a-z ]*?)(?=[.,]| to | for | and |$)', 本, re.I))
    if len(mn) != 1:
        return None
    N, nu, nx = (Fraction(mn[0].group('n')), (mn[0].group('u') or '').lower(), mn[0].group('x').lower())
    已 = []
    for m in re.finditer('\\b(?:already (?:has|have|had|gave (?:him|her|them)|got)|(?:has|have|had)(?= \\d)(?!.*\\bneed))(?P<r> [^.?]*)', 本, re.I):
        for mm in re.finditer('\\b(?P<n>\\d+(?:\\.\\d+)?)(?: ' + U.replace('?P<u>', '?P<u2>') + '(?P<x>[a-z][a-z ]*?))?(?=[.,?]| and | in | stored| with|$)', m.group('r'), re.I):
            已.append((Fraction(mm.group('n')), (mm.group('u2') or '').lower(), (mm.group('x') or '').lower()))
    if not 已 or len(re.findall('\\b\\d+(?:\\.\\d+)?\\b', 本)) != 1 + len(已):
        return None
    頭 = lambda x: _單(x.split(' of ')[0].split()[-1]) if x else ''
    for n, u, x in 已:
        同 = u and nu and (_單(u) == _單(nu)) or (not u and nu and x and (_單(x) == _單(nu))) or (not u and (not nu) and (not x or 頭(x) == 頭(nx) or 頭(x).endswith(頭(nx)))) or (u and (not nu) and (not x) and (_單(u) == 頭(nx)))
        if not 同:
            return None
        if u and nu and x and (not (頭(x) == 頭(nx) or 頭(x).endswith(頭(nx)))):
            return None
    if not (頭(qx) == 頭(nx) or (nu and 頭(qx) == _單(nu)) or 頭(nx).endswith(頭(qx)) or qx.endswith(nx) or nx.endswith(qx)):
        return None
    有 = sum((x[0] for x in 已))
    v = N - 有
    if v <= 0:
        return None
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f"短句：（需要）{(nu + ' of ' if nu else '')}{nx} ＝ {N}", f'短句：（已有）' + ' ＋ '.join((str(x[0]) for x in 已)) + f' ＝ {有}', f'所求：還差 ＝ {N} − {有}', f'答：{v}']}
_A75動根 = {'sold': 'sell', 'ate': 'eat', 'eaten': 'eat', 'lost': 'lose', 'gave away': 'give', 'threw away': 'throw', 'broke': 'break', 'popped': 'pop', 'melted': 'melt', 'died': 'die', 'quit': 'quit', 'quits': 'quit'}

def _A75問同動(qq, 片):
    詞 = next((k for k in sorted(_A75動根, key=len, reverse=True) if re.search('\\b' + k + '\\b', 片, re.I)), None)
    if not 詞:
        return False
    根 = _A75動根[詞]
    if not re.search('(?i)\\b(?:in all|altogether|in total|total|combined|together)\\b', qq) or re.search('(?i)\\b(?:on (?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)|in the (?:morning|afternoon|evening)|first|second|last)\\b', qq):
        return False
    return bool(re.search('\\b(?:' + re.escape(根) + '|' + re.escape(根) + 's|' + re.escape(詞) + ')\\b', qq, re.I))

def _二八每件乘(q):
    if not 開('二八每件乘'):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    s = re.sub('\\s+', ' ', s).strip()
    s = re.sub('\\$ ?(\\d+(?:\\.\\d+)?)', '\\1 dollars', s)
    if re.search('%|\\b(?:times|twice|half|than|per|every|average|left over|more|fewer|less|first|additional|instead|only)\\b|\\d-[a-z]', s, re.I):
        return None
    句們 = [x.strip() for x in _切句(s) if x.strip()]
    問 = 句們[-1] if 句們 else ''
    mi = re.search('(?:^|, )(?P<q>(?:how many|how much|what) [^?]+\\?)$', 問, re.I)
    if not mi:
        return None
    qq = mi.group('q')
    本 = s[:len(s) - len(qq)]
    if len(re.findall('\\beach\\b', 本, re.I)) != 1:
        return None
    率們 = list(re.finditer('\\beach (?P<x>[a-z]+(?: [a-z]+){0,3}?) (?:had|has|have|gives you|gave|was worth|is worth|cost|costs|contains?|held|holds?|takes?|can accommodate|could accommodate|came with a [a-z ]+ and had) (?P<r>\\d+(?:\\.\\d+)?) (?P<y>[a-z]+)\\b|\\b(?P<n2>\\d+) (?P<x2>[a-z]+)(?: [a-z]+)? (?:worth|for|at) (?P<r2>\\d+(?:\\.\\d+)?) (?P<y2>[a-z]+) each\\b|\\b(?:for|at|worth) (?P<r3>\\d+(?:\\.\\d+)?) (?P<y3>[a-z]+) each\\b', 本, re.I))
    if len(率們) != 1:
        return None
    mr = 率們[0]
    r = Fraction(mr.group('r') or mr.group('r2') or mr.group('r3'))
    y = (mr.group('y') or mr.group('y2') or mr.group('y3')).lower()
    qy = re.match('(?:how many|how much|what) (?P<y>[a-z]+)?', qq, re.I).group('y') or ''
    錢 = _單(y) in ('dollar', 'cent')
    if not (_單(qy.lower()) == _單(y) or (錢 and qy.lower() in ('did', 'do', 'does', 'would', 'will', 'money', 'is', 'was'))):
        return None
    if re.search('\\b(?:left|remain)\\b', qq, re.I) or re.search('\\b(?:each|per)\\b', qq, re.I):
        return None
    if _四一開('四一每件乘問一人'):
        _人們 = set(re.findall('\\b([A-Z][a-z]+) (?:bought|buys|has|had|have|got|gets|sold|sells|picked|picks|collected|collects|made|makes|found|finds|won|wins|ate|eats|gave|gives|received|receives|purchased|purchases|ordered|orders)\\b', 本))
        if re.search('\\b(?:did|does|do|will|would|can|could|should|has|had) (?:[A-Z][a-z]+|he|she|him|her)\\b', qq) and len(_人們) >= 2:
            return None
    if re.search('\\b(?:if|each)\\b', 問[:len(問) - len(qq)], re.I) and (not re.search('\\b(?:total|in all|altogether)\\b', qq, re.I)):
        return None
    剩 = 本[:mr.start()] + ' @ ' + 本[mr.end():]
    if mr.group('n2'):
        剩 = 剩.replace(' @ ', f" @ {mr.group('n2')} {mr.group('x2')} ", 1)
    數們 = list(re.finditer('\\b\\d+(?:\\.\\d+)?\\b', 剩))
    if not 數們 or len(數們) > 4:
        return None
    出詞 = "(?:quit|quits|left the game|ate|eaten|lost|broke|died|didn't show up|did not show up|gave away|sold|threw away|melted|popped)"
    X = _單((mr.group('x') or mr.group('x2') or '').lower())
    if mr.group('x') and 開('二九每件中心詞'):
        片 = mr.group('x').lower().split(' of ')[0].split()
        X = _單(片[-1]) if 片 else ''
    if re.search('\\bleft\\b|\\bextra\\b|\\balso\\b', 剩, re.I) or not X:
        return None
    T, 式 = (Fraction(0), [])
    for m in 數們:
        後 = 剩[m.end():m.end() + 40]
        前 = 剩[max(0, m.start() - 25):m.start()]
        if re.match(' (?:times|days?|weeks?|hours?|minutes?|years?|months?|dollars?|cents?|points?|percent)\\b', 後) and (not mr.group('n2')):
            return None
        mp = re.match(' ((?:[a-z\\-]+ ){0,3}?[a-z\\-]+?)(?=[.,;?]| and | in | on | at | for | from | to | with | that | which | are | were | was | is |$)', 後)
        頭 = mp.group(1).split(' of ')[0].split()[-1] if mp else ''
        if re.search('\\ball but\\s*$', 前, re.I) or re.match(' of them\\b', 後):
            pass
        elif not mp or _單(頭) != X or _單(頭) == _單(y) or re.match(' [a-z ]*? in (?:a|an|one) ', 後):
            return None
        if re.search('\\ball but\\s*$', 前, re.I):
            T -= Fraction(m.group(0))
            式.append(f'− {m.group(0)}')
        elif (re.match('(?: [a-z]+){0,2} ' + 出詞, 後, re.I) or re.search(出詞 + '\\s*$', 前, re.I)) and (not (os.environ.get('A1七五') != '0' and '--不要A1七五問同動' not in sys.argv and _A75問同動(qq, (re.match('(?: [a-z]+){0,2} ' + 出詞, 後, re.I) or re.search(出詞 + '\\s*$', 前, re.I)).group(0)))):
            T -= Fraction(m.group(0))
            式.append(f'− {m.group(0)}')
        else:
            T += Fraction(m.group(0))
            式.append(f'＋ {m.group(0)}')
    if T <= 0:
        return None
    v = T * r
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：（每件乘）每件 {r} {y}', f"短句：件數 T ＝ {' '.join(式).lstrip('＋ ')} ＝ {T}", f'所求：{y} ＝ T × {r}', f'答：{v}']}
_二九群詞 = '(?:friends?|neighbou?rs?|children|kids?|students?|boys?|girls?|people|persons?|players?|classmates?|members?|sons?|daughters?|guests?|teams?|groups?|necklaces?|bags?|baggies|packages?|packs?|boxes|box|baskets?|cups?|plates?|bowls?|jars?|shelves|shelf|tables?|rows?|piles?|stacks?|bundles?|envelopes?|trays?|vases?|bouquets?|houses?|days?|weeks?|rooms?|classes|shelves)'

def _二九頭(w):
    w = re.sub('[^a-z]', '', (w or '').lower())
    return _單(w)[:max(3, len(_單(w)) - 1)] if w else ''

def _二九等分餘(q):
    包開, 分開 = (開('二九包裝餘'), 開('二九等分餘'))
    if not (包開 or 分開):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    s = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', re.sub('\\s+', ' ', s)).strip()
    s = re.sub('\\b(Mr|Mrs|Ms|Dr)\\. ', '\\1 ', s)
    if re.search('%|\\d+\\.\\d|\\d+/\\d|\\b(?:times|twice|half|than|per|every|average|the rest|the remainder)\\b', re.sub('(?i)\\bmore than anyone else\\b', '', s), re.I):
        return None
    句們 = [x.strip() for x in _切句(s) if x.strip()]
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    mi = re.search('(?:^|, |\\bknow |\\bwonders? )(?P<q>how (?:many|much) .+\\?)$', 句們[-1], re.I)
    if not mi:
        return None
    qq = mi.group('q')
    補問 = bool(re.match('how many more\\b', qq, re.I) and re.search('\\b(?:need|needs|should|would)\\b', qq, re.I)) and 開('二九等分補')
    每問 = bool(not 補問 and re.match('how many (?!more\\b)', qq, re.I) and re.search('\\b(?:each (?:[a-z]+ ){1,2}(?:get|gets|got|receive|receives|contain|contains|have|has|hold|holds)|every day|each day)\\b', qq, re.I) and (not re.search('\\b(?:need|needs|left|more)\\b', qq, re.I))) and 開('二九等分每份')
    if re.search('\\b(?:and how|left out)\\b', qq, re.I) or (re.search('\\b(?:each|every|need|needs|needed)\\b', qq, re.I) and (not (補問 or 每問))):
        return None
    數們 = list(re.finditer('\\b\\d+\\b', s))
    if len(數們) != 2:
        return None
    本 = s[:len(s) - len(qq)]
    mo = re.match('how (?:many|much) (?:more |extra )?(?:of (?:the|her|his|their) )?(?!(?:did|does|do|will|would|were|was|are|is|can|could|should|has|have|had)\\b)(?P<x>(?:[a-z\\-]+ ){0,2}?[a-z\\-]+?) (?=(?:did|does|do|will|would|were|was|are|is|can|could|should|has|have|had|remain|remained|remains)\\b)', qq, re.I)
    問物 = mo.group('x').split()[-1] if mo else ''
    if 問物.lower() in ('left', 'over'):
        問物 = ''
    問頭 = _二九頭(問物)
    餘問 = re.search('\\b(?:left(?: over| unpacked| in the \\w+| with \\w+' + ('| uneaten| unused| unsold| unserved| undistributed' if 開('五五餘未') else '') + ')?|leftover|left overs?|remain(?:s|ed|ing)?)\\s*(?:for [A-Za-z. ]+)?\\?$', qq, re.I) or re.search('\\b(?:left over|leftover|remain(?:s|ed)?)\\b', qq, re.I)
    if 餘問 and os.environ.get('餘問關係子句', '1') != '0' and re.search('(?i)\\b(?:the|those) [a-z]+ (?:that|which|who) (?:remain|are left|stay)\\b', qq):
        餘問 = None

    def 後頭(m, n=4):
        return [_二九頭(w) for w in re.findall('[A-Za-z]+', re.split('[.,?;]', s[m.end():m.end() + 40])[0])[:n]]
    包 = None
    for pat in ('\\b(?:come|comes|came|are sold|is sold|are packed|were packed) in (?P<c>packages|packs|boxes|bags|cartons|cases|bundles) of (?P<n>\\d+)\\b', '\\b(?P<n>\\d+) (?:[a-z\\-]+ ){0,3}?(?:of [a-z\\-]+ )?(?:in|on|into) each (?P<c>[a-z]+)\\b', '\\beach (?P<c>[a-z]+) (?:holds?|held|has|had|contains?|contained|was|is|will have|should have|gets?) (?P<n>\\d+)\\b'):
        mm = list(re.finditer(pat, 本, re.I))
        if len(mm) == 1:
            包 = mm[0]
            break
    if 包 is not None:
        if not 包開 or 補問 or 每問:
            return None
        N = Fraction(包.group('n'))
        c = 包.group('c').lower()
        Mm = [m for m in 數們 if m.group(0) != 包.group('n') or m.start() < 包.start() or m.start() >= 包.end()]
        Mm = [m for m in Mm if not 包.start() <= m.start() < 包.end()]
        if len(Mm) != 1 or N <= 0:
            return None
        M = Fraction(Mm[0].group(0))
        後 = 後頭(Mm[0])
        if _二九頭(c) in 後[:2]:
            return None
        主物 = re.match('(?P<x>[A-Za-z][A-Za-z\\- ]*?) (?:come|comes|came|are sold|is sold|are packed|were packed) in', 本)
        物頭們 = {_二九頭(主物.group('x').split()[-1])} if 主物 else set()
        mx = re.match('\\d+ (?:[a-z\\-]+ ){0,3}?(?:of )?([a-z\\-]+) (?:in|on|into) each', 包.group(0), re.I)
        if mx:
            物頭們.add(_二九頭(mx.group(1)))
        if 問頭:
            物頭們.add(問頭)
        if not 物頭們 & set(後):
            return None
        k = M // N
        if 餘問 and (not re.match('how (?:many|much) (?:whole |full )?' + re.escape(c[:4]), qq, re.I)):
            v = M - k * N
            return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：總量 M ＝ {M}：{s[Mm[0].start():Mm[0].start() + 40].strip()}…', f'短句：每 {c} N ＝ {N}：{包.group(0)}', f'等式：份數 k ＝ ⌊M ÷ N⌋ ＝ {k}', f'所求：剩 ＝ M − k×N ＝ {M} − {k * N} ＝ {v}（M mod N）', f'答：{v}']}
        mc = re.match('how many (?:whole |full |complete )?(?P<c>[a-z]+)\\b', qq, re.I)
        if mc and _二九頭(mc.group('c')) == _二九頭(c) and (not 餘問):
            return {'status': 'ok', '路由': '英文讀解', 'value': Fraction(k), '推測': False, '拒因': '', '過程': [f'短句：總量 M ＝ {M}', f'短句：每 {c} N ＝ {N}：{包.group(0)}', f'所求：{c} 數 k ＝ ⌊M ÷ N⌋ ＝ {k}' + ('【捨去餘數】' if M % N else ''), f'答：{k}']}
        return None
    if not 分開 or not (餘問 or 補問 or 每問):
        return None
    if not re.search('\\b(?:equal(?:ly)?|evenly|same (?:number|amount)|as many [a-z ]*as (?:possible|s?he could|they could))\\b', 本, re.I) and (not (每問 and re.search('\\b(?:distribut\\w*|divid\\w*|split|shar\\w*|invit\\w*)\\b', 本, re.I))):
        return None
    if re.search('\\b(?:ate|eaten|gave away|lost|sold|broke)\\b', 本, re.I):
        return None
    if 開('等分子群讓位') and re.search('(?i)\\b(?:remaining|the rest|the others|other)\\b|\\b(?:one|two|three|four|a)[- ](?:half|third|thirds|fourth|fourths|quarter|quarters|fifth|fifths)\\b|\\b\\d+/\\d+\\b|\\bpercent\\b|%', 本):
        return None
    if os.environ.get('A1七六餘') != '0' and re.search('\\b(?:gives?|gave|giving|throws?|threw|takes?|took)\\b[^.?]*?\\baway\\b', 本, re.I):
        return None
    if 問頭:
        Mm = [m for m in 數們 if 問頭 in 後頭(m)]
        if len(Mm) != 1:
            return None
        Mm = Mm[0]
        Nm = [m for m in 數們 if m is not Mm][0]
        if 問頭 in 後頭(Nm):
            return None
    else:
        Nm = [m for m in 數們 if re.search('\\b(?:among|between|to|into|with|each of)(?: (?:his|her|their|the|its))? $', s[max(0, m.start() - 22):m.start()], re.I)]
        if len(Nm) != 1:
            return None
        Nm = Nm[0]
        Mm = [m for m in 數們 if m is not Nm][0]
    if not re.match('(?:[a-z\\-]+ ){0,2}?' + _二九群詞 + '\\b', s[Nm.end():].strip() + ' ', re.I) and (not re.search('\\b(?:each of them|each)\\b', 本, re.I)):
        return None
    M, N = (Fraction(Mm.group(0)), Fraction(Nm.group(0)))
    if N <= 0:
        return None
    k = M // N
    v = M - k * N
    if 每問:
        me = re.search('\\b(?:each|every) ([a-z]+)', qq, re.I)
        if not me or _二九頭(me.group(1)) not in 後頭(Nm):
            return None
        if v and re.search('\\$|\\bdollars?\\b|\\bcents?\\b|\\bpounds?\\b|\\bliters?\\b|\\bkg\\b|\\bgrams?\\b', s, re.I):
            return None
        return {'status': 'ok', '路由': '英文讀解', 'value': Fraction(k), '推測': False, '拒因': '', '過程': [f'短句：總量 M ＝ {M}：{s[Mm.start():Mm.start() + 30].strip()}…', f'短句：等分成 N ＝ {N} 份：{s[Nm.start():Nm.start() + 30].strip()}…', f'所求：每份 ＝ ⌊M ÷ N⌋ ＝ {k}' + ('【捨去餘數】' if v else ''), f'答：{k}']}
    if 補問:
        補 = (N - v) % N
        return {'status': 'ok', '路由': '英文讀解', 'value': 補, '推測': False, '拒因': '', '過程': [f'短句：總量 M ＝ {M}：{s[Mm.start():Mm.start() + 30].strip()}…', f'短句：等分成 N ＝ {N} 份：{s[Nm.start():Nm.start() + 30].strip()}…', f'等式：餘 ＝ M mod N ＝ {v}', f'所求：再要 ＝ (N − 餘) mod N ＝ {補}（湊到下一個 N 的倍數）', f'答：{補}']}
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：總量 M ＝ {M}：{s[Mm.start():Mm.start() + 30].strip()}…', f'短句：等分成 N ＝ {N} 份：{s[Nm.start():Nm.start() + 30].strip()}…', f'等式：每份 k ＝ ⌊M ÷ N⌋ ＝ {k}', f'所求：剩 ＝ M − k×N ＝ {M} − {k * N} ＝ {v}（M mod N）', f'答：{v}']}
_二九時詞 = '(?:last year|this year|next year|last week|this week|last month|this month|yesterday|today|tomorrow|originally|at first|now|in the morning|in the afternoon|in the evening|this morning|this afternoon|this evening|tonight|first half|second half)'

def _二九兩值差(q):
    if not 開('二九兩值差'):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    s = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', re.sub('\\s+', ' ', s)).strip()
    s = re.sub('\\s+([.,?])', '\\1', s)
    if re.search('%|\\d+\\.\\d|\\d+/\\d|\\$|\\b(?:times|twice|(?<!first )(?<!second )half of|per|every|each|average|need|needs|goal|already|total|left|more than|fewer than|less than|altogether|together|same (?:number|amount))\\b', s[:s.rfind('.') + 1] if '.' in s else s, re.I):
        return None
    句們 = [x.strip() for x in _切句(s) if x.strip()]
    if len(句們) < 3 or not 句們[-1].endswith('?'):
        return None
    問 = 句們[-1]
    mq = re.fullmatch('How (?:many|much) (?P<d>more|fewer|less) (?P<x>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?) (?:does|did|do|are|were|is|was|has|have) (?P<尾>[^?]*)\\?', 問, re.I)
    if not mq or re.search('\\b(?:need|left|total|altogether|each)\\b', 問, re.I):
        return None
    數們 = list(re.finditer('\\b\\d+\\b', s))
    if len(數們) != 2 or any((m.start() >= len(s) - len(問) for m in 數們)):
        return None
    問頭 = _二九頭(mq.group('x').split()[-1])
    鍵們 = []
    for m in 數們:
        後 = re.split('[.,?;]', s[m.end():m.end() + 40])[0]
        if not (問頭 in [_二九頭(w) for w in re.findall('[A-Za-z]+', 後)[:3]] or re.match('\\s*of them\\b', 後)):
            return None
        子 = [t for t in 句們[:-1] if m.group(0) in re.findall('\\b\\d+\\b', t)]
        if len(子) != 1:
            return None
        t = 子[0]
        k = {x.lower() for x in re.findall(_二九時詞, t, re.I)}
        名 = [w for w in re.findall('\\b[A-Z][a-z]+\\b', t) if w.lower() not in _二九非名 and _二九頭(w) != 問頭]
        k |= {w.lower() for w in 名}
        鍵們.append(k)
    if 鍵們[0] & 鍵們[1] and (not 鍵們[0] - 鍵們[1]) or not 鍵們[1] - 鍵們[0]:
        return None
    尾 = mq.group('尾')
    尾分 = re.split('(?i)\\b(?:then|than)\\b', 尾, maxsplit=1)

    def 中(txt, k):
        return any((re.search('(?i)\\b' + re.escape(w) + '\\b', txt) for w in k))
    A們 = [i for i in (0, 1) if 中(尾分[0], 鍵們[i] - 鍵們[1 - i])]
    if len(A們) != 1:
        return None
    a = A們[0]
    if len(尾分) > 1 and 尾分[1].strip() and (not 中(尾分[1], 鍵們[1 - a] - 鍵們[a])):
        return None
    va, vb = (Fraction(數們[a].group(0)), Fraction(數們[1 - a].group(0)))
    if _四五開('四五事實比動詞'):
        if _四五動作不同(' '.join(句們[:-1]), 問):
            return None
    v = va - vb if mq.group('d').lower() == 'more' else vb - va
    if v <= 0:
        return None
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f"短句：量(A)＝{va}（{'／'.join(sorted(鍵們[a] - 鍵們[1 - a]))}）", f"短句：量(B)＝{vb}（{'／'.join(sorted(鍵們[1 - a] - 鍵們[a]))}）", f"所求：{mq.group('d').lower()} ＝ {('A − B' if mq.group('d').lower() == 'more' else 'B − A')} ＝ {v}", f'答：{v}']}

def _二九目標缺口(q):
    if not 開('二九目標缺口'):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    s = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', re.sub('\\s+', ' ', s)).strip()
    s = re.sub('\\s+([.,?])', '\\1', s)
    s = re.sub('\\b(Mr|Mrs|Ms|Dr)\\. ', '\\1 ', s)
    句們 = [x.strip() for x in _切句(s) if x.strip()]
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    mi = re.search('(?:^|, )(?P<q>how (?:many|much) more .+\\?)$', 句們[-1], re.I)
    if not mi:
        return None
    qq = mi.group('q')
    if not re.search('\\b(?:need|needs|must|have left to|has left to|until|can be|could be|to reach|to finish|to have|to make|to go|should)\\b', qq, re.I):
        return None
    if re.search('\\bthan\\b', qq, re.I):
        return None
    mo = re.match('how (?:many|much) more (?P<x>(?:[a-z\\-]+ ){0,2}?[a-z\\-]+?) (?=(?:did|does|do|will|would|were|was|are|is|can|could|should|has|have|had|must|need|until)\\b)', qq, re.I)
    if not mo:
        return None
    問頭們 = {_二九頭(w) for w in mo.group('x').split() if w.lower() not in ('of', 'the')}
    去目標尾 = re.sub('(?i)(\\b(?:needs?|goal is to [a-z]+|must [a-z]+|wants? to [a-z]+) \\d+ (?:[a-z\\-]+ ){1,3}?)(?:each|every) (?:day|week|weekend|month|year)\\b', '\\1', s)
    if re.search('%|\\d+\\.\\d|\\d+/\\d|\\$|\\b(?:each|per|every|times|twice|half|than|left over|instead|ratio)\\b', 去目標尾[:len(去目標尾) - len(qq)], re.I):
        return None
    if _三一交換無向句(s):
        return None
    數們 = list(re.finditer('\\b\\d+\\b', s))
    if len(數們) < 2 or len(數們) > 5:
        return None
    目RE = '(?:needs?(?: a total of)?|needed|goal is to [a-z]+|wants? to [a-z]+|decides? to [a-z]+|decided to [a-z]+|agreed to [a-z]+|plans? to [a-z]+|must [a-z]+|holds?|can hold|it is|to have|to collect|to read|to make|to sell)'
    目們, 做們 = ([], [])
    for m in 數們:
        後 = [_二九頭(w) for w in re.findall('[A-Za-z]+', re.split('[.,?;]', s[m.end():m.end() + 40])[0])[:3]]
        if not 問頭們 & set(後):
            return None
        mof = re.match('\\s*[a-z]+ of ([a-z]+)', s[m.end():m.end() + 40])
        if mof and _二九頭(mof.group(1)) not in 問頭們 and (len(問頭們) > 1):
            return None
        mof2 = re.match('\\s*([a-z]+) of (?:(?:the|his|her|their) )?([a-z]+)', s[m.end():m.end() + 40])
        if mof2 and 開('三二件非單位') and (_二九頭(mof2.group(2)) in 問頭們) and (_二九頭(mof2.group(1)) not in 問頭們) and (not re.search('\\b' + re.escape(mof2.group(1)) + '\\b', qq, re.I)):
            return None
        前 = s[max(0, m.start() - 40):m.start()]
        前 = re.split('[.?;]', 前)[-1]
        if re.search('(?i)\\b' + 目RE + '(?: [a-z]+){0,2} $', 前):
            目們.append(m)
        else:
            做們.append(m)
    if len(目們) != 1 or not 做們:
        return None

    def _句名(m):
        a = max(s.rfind('. ', 0, m.start()), s.rfind('? ', 0, m.start()), -1) + 1
        b = s.find('. ', m.end())
        t = s[a:b if b > 0 else len(s)]
        親地 = {x.group(1) for x in re.finditer("\\b([A-Z][a-z]+)'s (?:house|home|place|farm|apartment|office|shop|store)\\b", t) if 開('三二親屬地') and (x.group(1).lower() in _女詞 or x.group(1).lower() in _男詞)}
        return {w for w in re.findall('\\b[A-Z][a-z]+\\b', t) if w.lower() not in _二九非名 and w.lower() not in ('there', 'it', 'they', 'she', 'he') and (w not in 親地)}
    名們 = [_句名(m) for m in 數們]
    全名 = set().union(*名們)
    if len(全名) > 1:
        return None
    T = Fraction(目們[0].group(0))
    做 = [Fraction(m.group(0)) for m in 做們]
    v = T - sum(做)
    if v <= 0:
        return None
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：（目標）T ＝ {T}：{s[max(0, 目們[0].start() - 25):目們[0].end() + 12].strip()}', f'短句：（已做）' + ' ＋ '.join((str(x) for x in 做)) + f' ＝ {sum(做)}', f'所求：還差 ＝ T − 已做 ＝ {v}', f'答：{v}']}

def _二九花費合計(q):
    if not 開('二九花費合計'):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    s = re.sub('\\s+', ' ', s).strip()
    s = re.sub('\\$ (?=\\d)', '$', s)
    s = re.sub('\\s+([.,?])', '\\1', s)
    s = re.sub('\\b(Mr|Mrs|Ms|Dr)\\. ', '\\1 ', s)
    句們 = [x.strip() for x in _切句(s) if x.strip()]
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    問 = 句們[-1]
    mq = re.fullmatch('How much (?:money )?(?:in total )?(?:did|does|do|will) (?P<s>[A-Za-z]+(?: [A-Za-z]+)?) (?:spend|pay)(?: [^?]*)?\\?', 問)
    if not mq or re.search('\\b(?:each|left|change|per|more|less|than|if|after|before)\\b', 問, re.I):
        return None
    本 = ' '.join(句們[:-1])
    if re.search('%|\\b(?:times|twice|half|than|left|change|back|discount|off|per|every|sold|earn|earned|make|made|has|had|have|saved|received|gave|got)\\b', 本, re.I):
        return None
    主 = mq.group('s').split()[-1].lower()
    for t in 句們[:-1]:
        w = re.match('(?:On \\w+, |Then |Later )?([A-Z][a-z]+)', t)
        if w and w.group(1).lower() not in ('he', 'she', 'they', 'i', 'we', 'a', 'an', 'the', 'it', 'his', 'her', 'their', 'also', 主) and (w.group(1).lower() != mq.group('s').split()[0].lower()):
            return None
    價RE = '(?:\\$(?P<d>\\d+(?:\\.\\d+)?)|(?P<d2>\\d+(?:\\.\\d+)?) dollars?|(?P<c>\\d+) cents?)'
    合, 式, 單 = (Fraction(0), [], set())
    用 = set()
    項們 = []
    for c in re.split(',? and |, |; |\\. ', 本):
        ps = list(re.finditer('\\b(?:for|was|is|cost|costs|costing|at|paid|spent|spend) ' + 價RE + '(?P<e> each| apiece)?', c))
        if not ps:
            continue
        if len(ps) != 1:
            return None
        p = ps[0]
        P = Fraction(p.group('d') or p.group('d2') or p.group('c'))
        單.add('c' if p.group('c') else 'd')
        其他 = [m for m in re.finditer('(?<![\\d.$])\\b\\d+(?:\\.\\d+)?\\b', c) if not p.start() <= m.start() < p.end()]
        if p.group('e') or re.search('\\beach\\b', c[:p.start()]):
            if len(其他) != 1:
                return None
            n = Fraction(其他[0].group(0))
            合 += n * P
            式.append(f'{n}×{P}')
            項們.append((c, n * P, f'{n}×{P}'))
        else:
            if 其他:
                return None
            合 += P
            式.append(f'{P}')
            項們.append((c, P, f'{P}'))
        用.add(c)
    if len(式) < 2 or len(單) != 1:
        return None
    全數 = len(re.findall('(?<![\\d.])\\d+(?:\\.\\d+)?', 本))
    已數 = sum((len(re.findall('(?<![\\d.])\\d+(?:\\.\\d+)?', c)) for c in 用))
    if 全數 != 已數:
        return None
    mon = re.search('\\b(?:spend|pay)\\b.*?\\b(?:on|for) (?:the |his |her |their |all )?([a-z]+(?: [a-z]+)?)\\s*\\?', 問)
    if mon and _三四開('三四花點名'):
        頭 = _單(mon.group(1).split()[-1])
        if 頭 not in ('total', 'item', 'thing', 'everything', 'all', 'them', 'it', 'shopping', 'purchase', 'purchases'):
            選 = [(c, v, f) for c, v, f in 項們 if re.search('\\b' + re.escape(頭) + '(?:s|es)?\\b', c, re.I) or 頭 in {_單(x) for x in re.findall('[A-Za-z]+', c)}]
            if 選 and len(選) < len(項們):
                合 = sum((v for _, v, _ in 選))
                return {'status': 'ok', '路由': '英文讀解', 'value': 合, '推測': False, '拒因': '', '過程': [f'短句：買 各筆 ＝ ' + '、'.join(式), f"所求：花在 {mon.group(1)} ＝ {' ＋ '.join((f for _, _, f in 選))} ＝ {合}（別項【未用：干擾】）", f'答：{合}']}
    return {'status': 'ok', '路由': '英文讀解', 'value': 合, '推測': False, '拒因': '', '過程': [f'短句：買 各筆 ＝ ' + '、'.join(式) + ('（cents）' if 'c' in 單 else '（dollars）'), f"所求：花 ＝ Σ ＝ {' ＋ '.join(式)} ＝ {合}", f'答：{合}']}

def _二九每件乘二(q):
    if not 開('二九每件乘二'):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    s = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', re.sub('\\s+', ' ', s)).strip()
    s = re.sub('\\$ (?=\\d)', '$', s)
    s = re.sub('\\s+([.,?])', '\\1', s)
    s = re.sub('\\b(Mr|Mrs|Ms|Dr)\\. ', '\\1 ', s)
    if re.search('%|\\b(?:left|rest|already|than|every|per|times|twice|half|remaining|quit|more|fewer|less|instead|average|share|split|divided?|equally)\\b', s, re.I):
        return None
    句們 = [x.strip() for x in _切句(s) if x.strip()]
    if not 句們 or not 句們[-1].endswith('?'):
        return None
    mi = re.search('(?:^|, |\\. )(?P<q>how (?:many|much|long) [^?]*\\?)$', 句們[-1], re.I) or re.search('(?P<q>how (?:many|much|long) [^?]*\\?)$', 句們[-1], re.I)
    if not mi:
        return None
    qq = mi.group('q')
    if re.search('\\b(?:each|can|could|left|make)\\b', qq, re.I) and (not re.search('\\bin total\\b', qq, re.I)):
        return None
    數們 = list(re.finditer('(?<![\\d.])\\$?\\d+(?:\\.\\d+)?\\b', s))
    if len(數們) != 2:
        return None
    率 = None
    for pat in ('\\beach (?P<c>[a-z]+)(?: of (?:[a-z]+ ){0,2}?[a-z]+)? (?:has|had|have|contains?|contained|takes?|took|needs?|needed|requires?|required|costs?|cost|is made with|was made with|is juggling|holds?|held|gets?|got|brought|ate|weighs?|was worth|is worth) (?:a total of )?(?P<r>\\$?\\d+(?:\\.\\d+)?)(?P<y>(?: [a-z\\-]+){0,4})', '\\b(?:each of (?P<c>them)|(?P<c2>they) each|(?P<c3>[a-z]+) each) (?:[a-z]+ ){0,2}?(?P<r>\\$?\\d+(?:\\.\\d+)?)(?P<y>(?: [a-z\\-]+){0,4})', '\\b(?P<r>\\$?\\d+(?:\\.\\d+)?)(?P<y>(?: [a-z\\-]+){1,4}?) each\\b'):
        mm = list(re.finditer(pat, s, re.I))
        if len(mm) == 1:
            率 = mm[0]
            break
    if 率 is None:
        return None
    rtxt = 率.group('r')
    n數 = [m for m in 數們 if m.group(0) != rtxt or m.start() != 率.start('r')]
    if len(n數) != 1:
        return None
    nm = n數[0]
    if '$' in nm.group(0):
        return None
    r = Fraction(rtxt.lstrip('$'))
    n = Fraction(nm.group(0))
    c = ''
    try:
        c = 率.group('c') or ''
    except IndexError:
        c = ''
    for g in ('c2', 'c3'):
        try:
            c = c or (率.group(g) or '')
        except IndexError:
            pass
    n後 = [_二九頭(w) for w in re.findall('[A-Za-z]+', re.split('[.,?;]', s[nm.end():nm.end() + 40])[0])[:4]]
    if c and c.lower() not in ('them', 'they'):
        if _二九頭(c) not in n後:
            return None
    elif c.lower() in ('them', 'they'):
        if not n後 or not n後[0]:
            return None
    elif not re.search('\\b(?:his|her|their|the) ' + re.escape(nm.group(0)) + ' [a-z]+ ' + re.escape(rtxt), s, re.I):
        return None
    y = [w for w in 率.group('y').split() if w.lower() not in ('of', 'a', 'an', 'the')]
    y頭們 = {_二九頭(w) for w in y}
    錢 = rtxt.startswith('$') or bool(re.match(' (?:cents?|dollars?)\\b', 率.group('y')))
    mo = re.match('how (?:many|much) (?P<x>(?:[a-z\\-]+ ){0,3}?[a-z\\-]+?) (?=(?:did|does|do|will|would|were|was|are|is|has|have|had|must|should|in|on|for)\\b)', qq, re.I)
    if re.match('how much (?:money )?(?:did|does|do|will|would|must|should|is|was)\\b', qq, re.I):
        if not 錢:
            return None
    elif re.match('how long\\b', qq, re.I) or (mo and re.match('(?:minutes?|hours?|seconds?)$', mo.group('x'))):
        if not re.match(' (?:minutes?|hours?|seconds?)\\b', 率.group('y')):
            return None
    elif not mo or not {_二九頭(w) for w in mo.group('x').split() if w.lower() != 'of'} & y頭們:
        return None
    v = n * r
    送行 = []
    if 錢 and '--不要讀解_買一送一件數' not in sys.argv and re.search('\\b(?:buy one,? get one(?: free)?|buy-one-get-one|BOGO|(?:get|gets|got) (?:one|1|another|a second)(?: [a-z]+)? free)\\b', s, re.I):
        付 = -(-n // 2)
        v = 付 * r
        送行 = [f'短句：（買一送一）付錢件數 ＝ ⌈{n}／2⌉ ＝ {付}']
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f"短句：（每件）each {c or '件'} ＝ {rtxt}{率.group('y')}", f'短句：（件數）n ＝ {n}：{s[nm.start():nm.start() + 30].strip()}…', *送行, f"所求：{('付錢件數' if 送行 else 'n')} × r ＝ {(付 if 送行 else n)} × {r} ＝ {v}", f'答：{v}']}
_計畫增量式 = re.compile("(?i)\\b(?:over|beyond|above|on top of|in addition to|more than|besides)\\s+(?:the|that|this|their|his|her|its|our|what)\\s+(?:\\$?\\d+\\s+)?(?:[a-z-]+\\s+){0,3}?(?:planned|requested|ordered|expected|budgeted|goal|target|order|request|quota|budget|plan)\\b|\\b(?:over|beyond|above|on top of|in addition to|besides)\\s+(?:the|that|this|their|his|her|its|our)\\s+\\$?\\d+\\s+[a-z-]+\\s+(?:that|which)\\s+(?:[a-z'.]+\\s+){0,4}?(?:requested|ordered|planned|expected|asked for)\\b")

def _計畫增量讓位(q):
    問 = (_切句(q) or [q])[-1]
    問計畫或增量 = re.search('(?i)\\b(?:planned|requested|ordered|expected|budgeted|asked for)\\b|\\bhow (?:many|much)\\s+(?:[a-z-]+\\s+){0,2}?(?:more|extra|additional|over|beyond|above)\\b', 問)
    return 開('計畫增量讓位') and bool(_計畫增量式.search(q)) and bool(問計畫或增量)

def _二九上位合計(q):
    if not 開('二九上位合計') or _計畫增量讓位(q):
        return None
    if 去處分處(q) and any((k[0] in ('own', 'poss') for k in 去處們(q))):
        return None
    if _具名末帳開() and (句們 := _切句(q)) and _具名末帳所求(句們[-1]):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    s = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', re.sub('\\s+', ' ', s)).strip()
    s = re.sub('\\s+([.,?])', '\\1', s)
    句們 = [x.strip() for x in _切句(s) if x.strip()]
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    問 = 句們[-1]
    mq = re.search('\\bhow many (?P<x>(?:[a-z\\-]+ ){0,3}?[a-z\\-]+?) (?=(?:did|does|do|were|was|are|is|live|lived|took|have|has|had|can|will)\\b)', 問, re.I)
    if not mq or re.search('\\b(?:left|more|fewer|than|each|per|remain|now|still|extra|other|first|second|third|yesterday|today|morning|afternoon|evening|night|day|week|month|year|on|at)\\b|\\bun[a-z]+ed\\b', 問, re.I):
        return None
    if re.search('\\b(?:did|does|do|were|was|are|is|have|has|had|can|will) (?:his|her|their|my|your)\\b', 問[mq.end():], re.I):
        return None
    if mq.start() != 0:
        return None
    if 開('上位合計每人讓位') and re.search('\\b(?:individually|each|apiece|every one of)\\b', ' '.join(句們[:-1]), re.I):
        return None
    本 = ' '.join(句們[:-1])
    if any((__import__('英文讀解_不動帳').句(t) for t in 句們[:-1])):
        return None
    見主 = None
    for t in 句們[:-1]:
        if not re.search('\\d', t):
            continue
        mt = re.match('(?:[A-Z][a-z]+, )?([A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey)\\s+(?:also |then |still |now |later )?([a-z]+)', t)
        if not mt:
            continue
        主t = mt.group(1).lower()
        if 見主 is not None and (主t == 見主 or 主t in ('he', 'she', 'they')) and (mt.group(2) not in ('has', 'have', 'had', 'owns', 'owned', 'holds', 'held', 'keeps', 'kept', 'is', 'was', 'are', 'were')):
            return None
        if 主t not in ('he', 'she', 'they'):
            見主 = 主t
        elif 見主 is None:
            見主 = 主t
    if _三一交換無向句(本) or (開('三一交換無向') and re.search('\\b(?:trad|swap|exchang)[a-z]* away\\b', 本, re.I)):
        return None
    if re.search('%|\\$|\\d+\\.\\d|\\d+/\\d|\\b(?:left|more|fewer|less|than|each|per|every|times|twice|half|gave|give|ate|eating|lost|sold|spent|bought|took|took away|remaining|rest|total|totals?|altogether|together|already|need|needs|but|only|if|after|before|earlier|initially|now|then|some|other|another|additional|split|splitting|evenly|equally|up|down|long|wide|tall|high|seconds?|minutes?|hours?|centimeters?|meters?|inches|feet|miles?|steps?|floors?|chapters?|won|defeated|lose|most|found|finished|used|across|could|can|seat|seats|capacity|week|weeks)\\b', 本, re.I):
        return None
    if _三三開('三三事件詞') and _三三事件RE.search(本) and (not _三三事件RE.search(問)):
        return None
    尾詞 = {_lem(w) for w in re.findall('[a-z]+', 問[mq.end():].lower())} - _二七停 - {'did', 'does', 'do', 'were', 'was', 'are', 'is', 'there', 'they', 'he', 'she', 'it', 'we', 'you', 'i', 'in', 'on', 'at', 'all', 'altogether', 'total', 'together', 'have', 'has', 'had', 'the', 'a', 'an', 'present', 'live', 'lived', 'take', 'took', 'part', 'be', 'with', 'of', 'and', 'both'}
    尾詞 -= {w.lower() for w in re.findall('\\b[A-Z][a-z]+\\b', 問)}
    for t in 句們[:-1]:
        if re.search('\\d', t) and 尾詞 - {_lem(w) for w in re.findall('[a-z]+', t.lower())}:
            return None
    X們 = [w for w in mq.group('x').lower().split() if w not in ('of', 'the', 'a')]
    if not X們:
        return None
    if len(X們) > 1 and (not re.match('(?i)pieces of ', mq.group('x'))):
        return None
    X = {'people': 'person'}.get(X們[-1], _單(X們[-1]))
    X頭們 = {_二九頭(w) for w in X們}
    import 英文讀解_六三 as _六三
    鐘 = [m.span() for m in _六三._時刻式.finditer(本)]
    數們 = [m for m in re.finditer('\\b\\d+\\b', 本) if not any((a <= m.start() < b for a, b in 鐘))]
    if len(數們) < 2 or len(數們) > 3:
        return None
    if any((re.match('\\s+of (?:the|them|her|his|their)\\b', 本[m.end():]) for m in 數們)):
        return None
    if any((re.match('\\s+[a-z]+ of \\d', 本[m.end():]) for m in 數們)) or re.search('(?i)\\b(?:them|it|these|those) into\\b', 本):
        return None
    問名 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', 問) if w.lower() not in _二九非名 and w.lower() not in ('how', 'what')}
    本名 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', 本) if w.lower() not in _二九非名 and w.lower() not in ('there', 'they', 'the', 'for', 'while', 'team')}
    if 問名 and 本名 - 問名:
        return None
    try:
        sys.path.insert(0, os.path.join(_HERE, '常識'))
        import 集合
    except Exception:
        return None
    對, 省 = ([], [])
    for m in 數們:
        子 = re.split('[.,;]|\\b(?:while|but|and)\\b', 本[m.end():])[0]
        ws = re.findall('[A-Za-z\\-]+', 子)[:6]
        if not ws:
            return None
        if ws[0].lower() in ('were', 'was', 'are', 'is'):
            return None
        if ws[0].lower() in ('did', "didn't", 'do', "don't", 'sitting', 'standing', 'on', 'in', 'at', 'liked', 'said', 'voted', 'chose', 'selected'):
            省.append(m)
            continue
        名詞 = [w.lower() for w in ws if re.match('[a-z]', w.lower())]
        if X頭們 & {_二九頭(w) for w in 名詞}:
            對.append(m)
            continue
        ok = False
        for w in 名詞[:3]:
            try:
                r = 集合.屬於(_單(w), X)
            except Exception:
                r = None
            if isinstance(r, dict) and r.get('值') == 1:
                ok = True
                break
        if not ok:
            return None
        對.append(m)
    if not 對:
        return None
    for m in 省:
        句頭 = max(本.rfind('. ', 0, m.start()), 0)
        if not any((句頭 <= o.start() and 本.find('. ', 句頭 + 1) in (-1,) or 句頭 <= o.start() < (本.find('. ', 句頭 + 1) if 本.find('. ', 句頭 + 1) > 0 else len(本)) for o in 對)):
            return None
    名們 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', s) if w.lower() not in _二九非名 and w.lower() not in ('how', 'what', 'there', 'they', 'the')}
    if len(名們) > 2:
        return None
    if 開('二九範圍') and os.environ.get('英文讀解_二九範圍', '1') != '0':
        mp = re.search('\\b(?:in|inside|into) (?:the |both |those |these |his |her |their |all )?(?P<p>[a-z ]+?)\\s*\\?$', 問[mq.end():], re.I)
        if mp:
            pw = [w for w in mp.group('p').lower().split() if w not in ('and', 'or', 'the', 'two', 'three', 'both', 'of')]
            if not pw:
                return None
            p頭, p飾 = (_單(pw[-1]), set(pw[:-1]))
            留, 外, 無 = ([], [], [])
            for m in 數們:
                子 = re.split('[.,;]|\\band\\b', 本[m.end():])[0]
                ml = re.search('\\b(?P<prep>in|inside|on|at|outside|under|near|beside|by|behind|next to) (?:the |a |an |his |her |their |its )?(?P<p>[a-z]+(?: [a-z]+)?)\\b', 子, re.I)
                if not ml:
                    無.append(m)
                    continue
                iw = ml.group('p').lower().split()
                頭 = _單(iw[-1])
                if 頭 != p頭 and len(iw) == 2 and (_單(iw[0]) == p頭):
                    頭, iw = (p頭, iw[:1])
                if ml.group('prep').lower() in ('in', 'inside') and 頭 == p頭 and (not p飾 or (iw[:-1] and set(iw[:-1]) <= p飾)):
                    留.append(m)
                else:
                    外.append(m)
            if 外:
                if 無 or not 留:
                    return None
                數們 = 留
    v = sum((Fraction(m.group(0)) for m in 數們))
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：各筆 ＝ ' + '、'.join((m.group(0) + ' ' + ' '.join(re.findall("[A-Za-z\\-']+", re.split('[.,;]', 本[m.end():])[0])[:3]) for m in 數們)), f'短句：都屬於所求 {X}（同詞／集合.屬於／省略物）', f'所求：Σ ＝ {v}', f'答：{v}']}
_二九非名 = {'the', 'a', 'an', 'he', 'she', 'they', 'it', 'there', 'this', 'last', 'next', 'how', 'if', 'his', 'her', 'their', 'in', 'on', 'at', 'after', 'then', 'a', 'those', 'these', 'we', 'you', 'i', 'mr', 'mrs', 'ms', 'dr', 'year', 'today', 'yesterday', 'now', 'originally', 'and', 'but', 'so'}
_三十單擋 = re.compile('\\b(?:each|per|every|times|twice|thrice|half|than|percent|average|price|costs?|ratio|double|triple|if|some|rest)\\b|%|\\$|\\d-[a-z]|\\d/\\d', re.I)
_三十起 = re.compile("(?P<o>(?:[Tt]he|[Aa]n?|[A-Z][a-z]+'s) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+) (?:had|has|owned|owns|contained|contains|held|holds|kept|stocked|started (?:the [a-z]+ |out )?with|began (?:the [a-z]+ )?with|opened(?: the [a-z]+)? with|brought|collected|picked|bought|baked|made|received|saved|got) (?:a (?:batch|box|bag|pile|stack|basket|jar|crate) of )?(?P<n>\\d+(?:\\.\\d+)?) (?P<x>(?!(?:of|in|on|at|to|for|from|during|into|more)\\b)[a-z]+(?: (?!(?:in|on|at|to|for|from|during|into|of|and)\\b)[a-z]+)?(?: of [a-z]+)?)(?P<r>[^\\d]*?)\\.?")
_三十代 = {'he', 'she', 'they', 'it', 'him', 'her', 'them'}
_三十停 = {'the', 'a', 'an', 'of', 'his', 'her', 'their', 'its', 'new', 'more', 'extra', 'additional', 'fresh'}

def _三十物合(a, b):
    A = {_單(t) for t in a.split() if t not in _三十停}
    B = {_單(t) for t in b.split() if t not in _三十停}
    return bool(A) and bool(B) and (A <= B or B <= A)

def _三十單帳(q):
    if not 開('三十單帳'):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    句們 = [x.strip() for x in _切句(s) if x.strip()]
    if len(句們) < 3 or not 句們[-1].endswith('?') or any(('?' in x for x in 句們[:-1])) or _三十單擋.search(s):
        return None
    m0 = _三十起.fullmatch(句們[0].rstrip('.'))
    if not m0 or re.search('\\d', m0.group('r')):
        return None
    O = m0.group('o')
    人 = bool(re.fullmatch('[A-Z][a-z]+', O)) and O.lower() not in ('the', 'a', 'an')
    O頭 = O.split()[-1].lower()
    X = m0.group('x')
    n0 = Fraction(m0.group('n'))
    場們 = {O頭} | set(re.findall('\\b(?:in|on|at|inside) (?:a|an|the|its|her|his|their) ([a-z]+)', m0.group('r')))
    表 = _二八進出表()
    角表 = _二六角色表()
    子們 = []
    for t in 句們[1:-1]:
        子們 += [c.strip() for c in re.split(',? and (?:then |later |afterward |afterwards )?|, then |; ', t.rstrip('.')) if c.strip()]
    事 = []
    前 = None
    for c in 子們:
        c1 = c
        for _ in range(3):
            c1 = re.sub('^(?:(?:On|In|At|During|By|After|Before|Later|Then|Afterward|Afterwards|Early|That|This|Next|Last|So far)\\b[^,]*,\\s*|(?:[Ll]ater|[Tt]hen|[Aa]fterwards?|[Aa]lso|[Ee]arly|[Ff]inally|[Mm]eanwhile)\\s+(?=[a-zA-Z])|(?:in the (?:day|afternoon|morning|evening)|at noon|that (?:day|afternoon|evening)) |(?:on (?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)|in the (?:morning|afternoon|evening)|at (?:noon|night)),? )', '', c1)
        數 = re.findall('\\d+(?:\\.\\d+)?', c1)
        if not 數:
            if re.search('\\d', c1):
                return None
            continue
        if len(數) != 1:
            return None
        mg = re.fullmatch('(?P<n>\\d+(?:\\.\\d+)?)(?: (?P<x>[a-z]+(?: [a-z]+)?))?(?P<r>(?: (?:to|for|into|in|on|at|along|around|from|with) [^\\d]*)?)', c1)
        mf = re.fullmatch('(?P<s>(?:(?:[Tt]he|[Aa]n?|[Hh]is|[Hh]er|[Tt]heir|[Ss]ome) )?(?![a-z]+ed\\b)[a-z]+(?: (?![a-z]+ed\\b)(?!(?:took|gave|ate|sold|won|lost|bought|brought|caught|paid|spent|got|made|threw|stole|ran|put|kept|found|sent|built|drew|grew)\\b)[a-z]+)?|[A-Z][a-z]+(?: [a-z]+)?|[Hh]e|[Ss]he|[Tt]hey|[Ii]t) (?P<v>[a-z]+ed|took|gave|ate|sold|won|lost|bought|brought|caught|paid|spent|got|made|threw|stole|ran|put|kept|found|sent|built|drew|grew)(?: (?:up|over|off|away|out|back|in))? (?P<n>\\d+(?:\\.\\d+)?)(?: (?:more|new|extra|additional|fresh))?(?: (?P<x>(?!(?:to|for|into|in|on|at|along|around|from|with|the|a|an)\\b)[a-z]+(?: (?!(?:to|for|into|in|on|at|along|around|from|with|and)\\b)[a-z]+)?(?: of [a-z]+)?))?(?P<r>[^\\d]*)', c1)
        if mf:
            主 = mf.group('s').lower()
            主 = re.sub('^(?:the|a|an|his|her|their|some) ', '', 主)
            v = mf.group('v').lower()
            n, x, r = (mf.group('n'), mf.group('x'), mf.group('r'))
        elif mg and 前:
            主, v = 前
            n, x, r = (mg.group('n'), mg.group('x'), mg.group('r'))
        elif 前 and (mv := re.fullmatch('(?P<v>[a-z]+ed|took|gave|ate|sold|won|lost|bought|brought|caught|paid|spent|got|made|threw|stole|put|kept|found|sent|grew) (?P<rest>\\d.*)', c1)):
            主, v = (前[0], mv.group('v'))
            mg2 = re.fullmatch('(?P<n>\\d+(?:\\.\\d+)?)(?: (?:more|new|extra|additional))?(?: (?P<x>(?!(?:to|for|into|in|on|at|along|around|from|with|the)\\b)[a-z]+(?: (?!(?:to|for|into|in|on|at|along|around|from|with|and)\\b)[a-z]+)?))?(?P<r>[^\\d]*)', mv.group('rest'))
            if not mg2:
                return None
            n, x, r = (mg2.group('n'), mg2.group('x'), mg2.group('r'))
        else:
            return None
        if x and x not in ('of them', 'of it') and (not _三十物合(x, X)):
            if x.startswith('of '):
                return None
            r = ' ' + x + (r or '')
            x = None
            if not re.match(' (?:to|for|into|in|on|at|along|around|from|with|the)\\b', r):
                return None
        if r and re.search('\\b(?:more|fewer|less|than)\\b', r):
            return None
        前 = (主, v)
        L = _lem(v)
        自 = 主 in _三十代 or 主 == O.lower() or 主 == O頭 or (not 人 and _二六職稱(_單(主.split()[-1]), '@' + O頭) and (not (開('三一外人') and any((_單(主.split()[-1]) in 角表.get(x, ()) for x in ('買方', '供應', '外力'))))))
        角 = '自' if 自 else None
        if not 角 and (not 人):
            sh = _單(主.split()[-1])
            for 名 in ('代理', '買方', '供應', '外力'):
                if sh in 角表.get(名, ()) or 主 in 角表.get(名, ()):
                    角 = 名
                    break
            if not 角:
                try:
                    ss = _WN.synsets(sh, 'n')
                    if any((x0.lexname() in ('noun.animal', 'noun.phenomenon') for x0 in ss[:3])):
                        角 = '外力'
                except Exception:
                    pass
        if not 角:
            return None
        事.append({'主': 主, '動': L, 'n': Fraction(n), '角': 角, '尾': (r or '').strip(), '句': c, '不移': 角 == '自' and x in ('of them', 'of it') and _自持不移(v)})
    if not 事:
        return None
    問碼 = 轉碼題(q).段(-1)
    if 碼未綁 in 問碼.碼:
        return None
    問析 = _三十問剩(問碼)
    if not 問析:
        return None
    qx, qo, qp, U = 問析
    if not _三十物合(qx, X):
        return None
    if U:
        if any((e['角'] != '自' or e['動'] != U for e in 事)):
            return None
        v = n0 - sum((e['n'] for e in 事))
        步 = [f'短句：量({O}, {X})＝{n0}'] + [f"短句：{e['主']} {e['動']} {e['n']}（{e['句']}）" for e in 事] + [f"所求：（碼 {問碼.顯()}）剩·未 {U} ＝ 起點 − Σ({U}) ＝ {n0} − ({' + '.join((str(e['n']) for e in 事))})"]
    else:
        if qo and qo not in _三十代 and (qo != O.lower()) and (qo != O頭):
            return None
        if qo in _三十代 and (not 人) and (qo != 'it') and (qo != 'they'):
            return None
        if qp and qp not in 場們:
            return None
        tot = n0
        步 = [f'短句：量({O}, {X})＝{n0}']
        for e in 事:
            向 = None
            回出 = _三二回出(e['角'], e['動'], e['句']) if 開('三二單帳向') else None
            if 回出:
                向 = 回出
            elif e['角'] in ('供應', '代理') and _三八取走動.fullmatch(e['動'].lower().strip()) and _三八開('三八施事取走'):
                向 = -1
            elif e['角'] == '買方' or e['角'] == '外力':
                向 = -1
            elif e['角'] == '供應':
                向 = 1
            elif re.search('\\b(?:into|to) (?:the|her|his|their|its) (?:' + '|'.join(map(re.escape, 場們)) + ')\\b', e['尾']):
                向 = 1
            elif re.search('\\bfrom (?:the|her|his|their|its) (?:' + '|'.join(map(re.escape, 場們)) + ')\\b', e['尾']):
                向 = -1
            else:
                L = ' ' + e['動'] + ' '
                進 = any((f' {p} ' == L for p in 表['進']))
                出 = any((f' {p} ' == L for p in 表['出']))
                if 進 != 出:
                    向 = 1 if 進 else -1
                else:
                    k = _動類(e['動'])
                    向 = {'+': 1, '-': -1}.get(k)
                    if 向 == 1 and re.match('(?:to|for) ', e['尾']):
                        向 = None
            if e['不移']:
                向 = 0
            if 向 is None:
                return None
            tot += 向 * e['n']
            步.append(f"短句：{e['主']}（{e['角']}）{e['動']} {e['n']} → {('＋' if 向 > 0 else '−' if 向 else '帳不變')}（{e['句']}）")
        v = tot
        步.append(f'所求：（碼 {問碼.顯()}）量({O}, {X}) 現在 ＝ 起點 ＋ Σ±事件 ＝ {v}')
    if v < 0:
        return None
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': 步 + [f'答：{v}']}
_三二離句 = re.compile('\\btook (?:away|out|home)\\b|\\btook \\d+(?:\\.\\d+)? [a-z]+(?: [a-z]+)? (?:home|away|out)\\b|\\bto (?:his|her|their) (?:home|house)\\b')

def _三二回出(角, 動, 句):
    L = (動 or '').strip()
    句 = 句 or ''
    if 角 == '買方' and (L == 'return' or (L in ('bring', 'give', 'send') and re.search('\\b(?:brought|gave|sent) (?:back\\b|\\d+(?:\\.\\d+)? [a-z]+(?: [a-z]+)? back\\b)', 句))):
        return 1
    if 角 in ('代理', '買方') and L == 'take' and _三二離句.search(句):
        return -1
    return None
剩, 剩現, 剩未, 比差, 比多, 比少, 比than, 總 = (101, 102, 103, 111, 112, 113, 114, 121)
碼問, 碼量問, 碼助, 碼介, 碼冠, 碼連, 碼有, 碼那裡 = (150, 151, 152, 153, 154, 155, 156, 157)
碼動, 碼離開 = (200, 209)
碼人, 碼物, 碼單位, 碼時間, 碼數 = (301, 302, 303, 304, 305)
_不規則過去 = {'took', 'gave', 'ate', 'sold', 'won', 'lost', 'bought', 'brought', 'caught', 'paid', 'spent', 'got', 'made', 'threw', 'stole', 'ran', 'put', 'kept', 'found', 'sent', 'built', 'drew', 'grew', 'rode', 'drove', 'swam', 'flew', 'broke', 'held', 'wore', 'sang', 'wrote', 'read', 'saw', 'met', 'went', 'came', 'left', 'did', 'had', 'began', 'brought', 'chose', 'dug', 'fed', 'felt', 'fought', 'hid', 'hung', 'knew', 'led', 'lent', 'paid', 'said', 'sat', 'shot', 'slept', 'spun', 'stood', 'struck', 'swept', 'taught', 'told', 'thought', 'understood', 'woke', 'won'}

def _碼表():
    鍵 = '高層詞碼' + ('+三一' if 開('三一碼表') else '') + ('+三二' if 開('三二碼表') else '')
    if 鍵 not in _知快:
        from 英文階梯.詞碼 import 讀表
        詞, 片, 名 = ({}, [], {})
        try:
            d = 讀表(os.path.join(_HERE, '英文階梯', '高層詞碼.json'))
            _知快['結構詞碼對照'] = d.get('_詞碼', {}).get('對照', {})
            for 區 in ('句型', '動詞類', '名詞類') + (('三一擴',) if 開('三一碼表') else ()):
                for k, 項 in d.get(區, {}).items():
                    if k.startswith('_'):
                        continue
                    if 項.get('開關') and (not 開(項['開關'])):
                        continue
                    c = int(k)
                    名[c] = 項.get('名', k)
                    for w in 項.get('詞', []):
                        詞.setdefault(w, c)
                    for 說 in 項.get('說法', []):
                        if re.fullmatch("[a-z']+", 說):
                            詞.setdefault(說, c)
                        else:
                            片.append((re.compile("(?<![\\w'])" + 說 + "(?![\\w'])"), c, len(說)))
        except Exception as e:
            print(f'[高層詞碼] 碼表載入失敗：{type(e).__name__}: {e}', file=sys.stderr)
        片.sort(key=lambda x: -x[2])
        _知快[鍵] = (詞, [(p, c) for p, c, _ in 片], 名)
    return _知快[鍵]
碼群, 碼某人1, 碼地, 碼未綁 = (310, 311, 331, 399)

def _三十常用詞(w):
    try:
        return bool(_WN.synsets(w))
    except Exception:
        return False

def 是人碼(c):
    return 碼某人1 <= c <= 碼某人1 + 8 or c == 碼人
_三一名機率 = 0.99

def _三一普通大寫(w, 前, 前碼):
    if 前 in ('mr', 'mrs', 'ms', 'dr', 'miss', 'sir', 'madam'):
        return False
    if w in ('january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'):
        return False
    try:
        ss = _WN.synsets(w, 'n')
    except Exception:
        return False
    if not ss:
        return False
    名表 = w in _女名 or w in _男名
    if 名表 and 前 in ('to', 'with', 'from', 'and', 'or', 'than', 'for', 'by', 'as', 'like', 'but', 'while'):
        return False
    if not 名表:
        普 = [x for x in ss if any(((l.name().lower() == w or l.name().lower() + 's' == w) and (not l.name()[:1].isupper()) or l.name().isupper() for l in x.lemmas()))]
        if not 普:
            return False
        return 普[0].lexname() != 'noun.person' or 前碼 in (碼冠, 碼介)
    return 前碼 in (碼冠, 碼介) and ss[0].lexname() != 'noun.person'

def _三一代名候選(w, 候, g):
    全 = getattr(w, '十三全文', '') or ''
    out = []
    for p in 候:
        if g and _性(w, p) == g:
            out.append(p)
            continue
        if _性(w, p) is not None:
            continue
        頭 = p.split()[0]
        if re.search(f'\\b(?:his|her|their|its|the|a|an|from|of|in|on|at)\\s+{re.escape(頭)}\\b', 全, re.I):
            continue
        try:
            if _三一普通大寫(頭, '', None):
                continue
        except Exception:
            pass
        out.append(p)
    return out
_三一正規中 = []
_三一年份RE = re.compile('(?:\\b(?:[Bb]ased on|[Aa]ccording to) (?:a|an|the) (?P<y1>(?:19|20)\\d\\d) (?P<n1>[a-z]+(?: [a-z]+)?)(?=[ ,.])|\\b(?P<p>[Ii]n|[Ss]ince|[Dd]uring|by|from|until|of) (?:the year )?(?P<y2>(?:19|20)\\d\\d)\\b(?! [a-z]+s\\b)|\\b(?:the )?year (?P<y3>(?:19|20)\\d\\d)\\b|\\b(?P<y4>(?:19|20)\\d\\d) (?P<n4>study|survey|report|census|season|edition|model|election|olympics)\\b)')
_三一範圍RE = re.compile('(?:\\b(?:aged|ages|ranging from|from) )?\\b(?P<a>\\d+) ?(?:–|—|-|to) ?(?P<b>\\d+)(?P<u> (?:years?|months?|days?|weeks?|hours?|minutes?)(?: old)?| ?%)?(?=[ ,.?])')

def _三一背景數(q):
    報 = []
    句們 = 題文正規.切句(q.strip(), '舊')
    問 = 句們[-1] if 句們 else ''

    def 年(m):
        y = m.group('y1') or m.group('y2') or m.group('y3') or m.group('y4')
        報.append(f'{y} 可能是年份（背景，不參與計算）')
        if m.group('y1'):
            return m.group(0).replace(f' {y} ', ' ')
        if m.group('y4'):
            return m.group('n4')
        return ''
    q2 = _三一年份RE.sub(年, q)

    def 範(m):
        u = (m.group('u') or '').strip()
        if not u:
            return m.group(0)
        核 = re.sub(' old$|s$', '', u.split()[0]) if u != '%' else '%'
        if 核 != '%' and re.search(f'\\b{核}s?\\b', 問) and (not re.search(f'\\b{核}s? old\\b', 問)) and ('old' not in u):
            return m.group(0)
        if 核 == 'year' and 'old' in u and re.search('\\bhow old\\b', 問, re.I):
            return m.group(0)
        報.append(f"範圍 {m.group('a')}～{m.group('b')} {u} 當描述（不參與計算）")
        return ''
    q2 = _三一範圍RE.sub(範, q2)
    q2 = re.sub(' {2,}', ' ', q2)
    q2 = re.sub(' ([,.?])', '\\1', q2)
    q2 = re.sub('(^|[.?!] )([Ii]n|[Ss]ince)?,\\s*', '\\1', q2)
    q2 = re.sub(',\\s*,', ',', q2).replace(' ,', ',')
    q2 = re.sub('(^|[.?!] )[Bb]ased on (?:a|an|the) [a-z]+(?: [a-z]+)?, ', '\\1', q2)
    q2 = re.sub('(^|[.?!] )[a-z]', lambda m: m.group(0).upper(), q2.strip())
    return (q2, '；'.join(報))

def _三一時長合計(q):
    if not 開('三一時長合計'):
        return None
    s, 句們 = _三一句們(q)
    if len(句們) != 2:
        return None
    數 = re.findall('\\d+(?:\\.\\d+)?', s)
    段 = re.findall('\\b(\\d+(?:\\.\\d+)?) (years?|months?|weeks?|days?)\\b', 句們[0])
    if len(段) != len(數) or len(段) < 2:
        return None
    mq = re.match('[Hh]ow many (?P<u>years|months|weeks|days)\\b(?P<r>.*)\\?$', 句們[1])
    if not mq or not re.search('\\b(?:total|in total|in all|altogether|combined)\\b', mq.group('r')):
        return None
    if any((w not in 句們[0] for w in re.findall('\\b[A-Z][a-z]+', mq.group('r')))):
        return None
    人 = {m.group(0) for m in re.finditer('\\b[A-Z][a-z]+', 句們[0])} - {'How', 'The', 'A', 'An', 'In', 'On', 'At', 'If'}
    人 = {p for p in 人 if not _三一普通大寫(p.lower(), '', None) and (not re.search(f'\\b(?:in|at|to|from|near|of) {p}\\b', 句們[0]))}
    if len(人) != 1:
        return None
    單 = {'year': ('m', 12), 'month': ('m', 1), 'week': ('d', 7), 'day': ('d', 1)}
    u = mq.group('u')[:-1]
    if any((單[x.rstrip('s')][0] != 單[u][0] for _, x in 段)):
        return None
    v = sum((Fraction(n) * 單[x.rstrip('s')][1] for n, x in 段)) / 單[u][1]
    return _三一ok(v, [f'短句：{next(iter(人))} 的時長 ' + ' ＋ '.join((f'{n} {x}' for n, x in 段)), f"所求：換成 {mq.group('u')} 加總 ＝ {v}"])

def _三二別物干擾(q, r):
    if not 開('三二別物干擾'):
        return False
    過 = r.get('過程', ())
    if any(('【推測】' in x for x in 過)):
        return False
    未用 = re.findall('【未用：干擾】數字 (\\d+(?:\\.\\d+)?)', '\n'.join(過))
    if not 未用:
        return False
    問 = 題文正規.切句(q.strip(), '舊')[-1].lower()
    for v in 未用:
        m = re.search(f'(?<![\\d.]){re.escape(v)} ([a-z]+)', q)
        if not m:
            return False
        n = _單(m.group(1).lower())
        if re.search(f'\\b{re.escape(n)}', 問) or sum((1 for x in re.findall('\\b[a-z]+\\b', q.lower()) if _單(x) == n)) > 1:
            return False
    return True

def _三一專名保區(q):
    區 = []
    for m in re.finditer('\\b([A-Z][a-z]+) the ([A-Z][a-z]+)\\b', q):
        if 開('三二大寫同詞') and m.group(1).lower() in ('if', 'when', 'and', 'but', 'so', 'then', 'all', 'after', 'before', 'of', 'in', 'on', 'at', 'for', 'how', 'what', 'while', 'once', 'since', 'because', 'until', 'as'):
            continue
        區.append(m.span(2))
    for m in re.finditer("(?:\\bthe|'s|’s|\\bat|\\bof) ((?:[A-Z][a-z]+ )+[A-Z][a-z]+)\\b", q):
        區.append(m.span(1))
    return 區

def _三一大寫正規(q):
    詞表 = _碼表()[0]
    out, 報 = ([], [])
    前 = ''
    句首 = True
    前轉 = False
    已轉 = set()
    保 = _三一專名保區(q)
    for m in re.finditer("[A-Za-z][A-Za-z'’\\-]*|[.?!](?=\\s|$)|[^A-Za-z.?!]+|[.?!]", q):
        t = m.group(0)
        if re.fullmatch('[.?!]', t):
            句首 = 前 not in ('mr', 'mrs', 'ms', 'dr', 'st', 'jr')
            out.append(t)
            continue
        if not re.match('[A-Za-z]', t):
            out.append(t)
            continue
        w = t.lower()
        w0 = re.sub("'s?$", '', w)
        前數 = bool(out) and bool(re.search('\\d\\s+$', out[-1]))
        窄 = not 開('三一大寫窄') or 前 in ('his', 'her', 'their', 'its', 'my', 'our', 'your') or 前數 or 前轉 or (re.search(f'\\b{re.escape(w0)}', q) is not None) or (開('三二大寫同詞') and _單(w0) in 已轉)
        if t[:1].isupper() and (not 句首) and (not t.isupper()) and (not any((a <= m.start() < b for a, b in 保))) and 窄 and _三一普通大寫(w0, 前, 詞表.get(前)):
            out.append(w)
            前轉 = True
            已轉.add(_單(w0))
            報.append(f'{t}→{w}' + (f'（{前} {t}：約 {round(_三一名機率 * 100)}% {t} 不是人名）' if 前 in ('his', 'her', 'their') else ''))
        else:
            out.append(t)
            前轉 = False
        前 = w
        句首 = False
    return (''.join(out), '；'.join(報))
_三一切and = _拆層.切and
_三一問化 = _拆層.問化
_三一條件切句 = _拆層.條件切句

def _三一人名詞(w):
    try:
        if _單(w) != w:
            return False
        ss = _WN.synsets(w, 'n')
        return bool(ss) and ss[0].lexname() == 'noun.person'
    except Exception:
        return False

class 碼列:
    __slots__ = ('碼', '位', '句', '槽')

    def __init__(self):
        from array import array
        self.碼, self.位, self.句, self.槽 = (array('q'), [], [], [])

    def __len__(self):
        return len(self.碼)

    def 加(self, c, 位, 句, 槽):
        self.碼.append(c)
        self.位.append(位)
        self.句.append(句)
        self.槽.append(槽)

    def 段(self, a, b=None):
        n = max(self.句) + 1 if self.句 else 0
        a = a + n if a < 0 else a
        b = n if b is None else b + n if b < 0 else b
        r = 碼列()
        for c, p, s, t in zip(self.碼, self.位, self.句, self.槽):
            if a <= s < b:
                r.加(c, p, s, t)
        return r

    def 顯(self):
        名 = _碼表()[2]
        return ' '.join((f'【{名.get(c, c)}】' for c in self.碼))

    def 槽顯(self):
        名 = _碼表()[2]
        return '；'.join((f'{名.get(c, c)}＝{s}' for c, s in zip(self.碼, self.槽) if c >= 300 or c == 剩未 or 200 <= c < 300))
_碼快 = {}

def _三三碼開():
    return (_三三開('三三地名'), _三三開('三三機構they'))

def 轉碼題(q):
    k = ('題', q, 開('三一碼表'), 開('三二碼表'), _三三碼開())
    r = _碼快.get(k)
    if r is None:
        try:
            s = EJ.數字詞(q)
        except Exception:
            s = q
        r = 轉碼(s)
        _碼快[k] = r
    return r

def 轉碼(句):
    三一 = 開('三一碼表')
    快鍵 = (句, 三一, 開('三二碼表'), _三三碼開())
    r = _碼快.get(快鍵)
    if r is not None:
        return r
    詞表, 片表, _ = _碼表()
    句號 = []
    toks = []
    k句 = 0
    for m in re.finditer("\\$?\\d+(?:,\\d{3})*(?:\\.\\d+)?|[A-Za-z][A-Za-z'’\\-]*|[.?!](?=\\s|$)", 句 or ''):
        if m.group(0) in '.?!':
            if not (m.group(0) == '.' and toks and (toks[-1][0].lower() in ('mr', 'mrs', 'ms', 'dr', 'st', 'jr'))):
                k句 += 1
            continue
        toks.append((m.group(0), m.start()))
        句號.append(k句)
    low = [t.lower().replace('’', "'") for t, _ in toks]
    保區 = _三一專名保區(句 or '') if 三一 else []
    串 = ' '.join(low)
    起 = []
    p0 = 0
    for w in low:
        起.append(p0)
        p0 += len(w) + 1
    蓋 = {}
    用 = [False] * len(low)
    for p, c in 片表:
        for m in p.finditer(串):
            if m.start() not in 起:
                continue
            i = 起.index(m.start())
            j = i
            while j < len(low) and 起[j] < m.end():
                j += 1
            if any(用[i:j]):
                continue
            for k in range(i, j):
                用[k] = True
            v = m.group('v') if 'v' in p.groupindex else None
            蓋[i] = (c, _lem(v) if v else 串[m.start():m.end()], j - i)
    r = 碼列()
    人們 = []
    性 = {}
    鎖 = {}
    頭銜 = {'mr', 'mrs', 'ms', 'dr', 'miss', 'sir', 'madam'}
    別名 = {}

    def 人碼(名):
        名 = 別名.get(名, 名)
        if 名 not in 人們:
            人們.append(名)
        k = 人們.index(名)
        return 碼某人1 + k if k < 9 else 碼人
    i = 0
    while i < len(low):
        sk = 句號[i]
        if i in 蓋:
            c, s, n = 蓋[i]
            r.加(c, i, sk, s)
            i += n
            continue
        w, raw = (low[i], toks[i][0])
        w0 = re.sub("'s?$", '', w)
        句首 = i == 0 or 句號[i - 1] != sk
        if w in 頭銜 and i + 1 < len(low) and toks[i + 1][0][:1].isupper():
            i += 1
            nm = re.sub("'s?$", '', low[i])
            性[nm] = 'f' if w in ('mrs', 'ms', 'miss', 'madam') else 'm'
            r.加(人碼(nm), i, sk, nm)
            i += 1
            continue
        if re.match('\\$?\\d', w):
            c, s = (碼數, w.lstrip('$').replace(',', ''))
        elif w == 'left':
            前 = r.碼[-1] if len(r.碼) else 0
            後 = low[i + 1] if i + 1 < len(low) else ''
            c, s = (碼離開, 'leave') if (是人碼(前) or 前 == 碼未綁) and 詞表.get(後) in (碼介, 碼冠, 碼地) else (剩, w)
        elif w in ('he', 'him', 'she', 'her', 'hers', 'his'):
            g = 'm' if w in ('he', 'him', 'his') else 'f'
            if w in ('her', 'his') and i + 1 < len(low) and (low[i + 1] not in 詞表 or 詞表.get(low[i + 1]) in (碼地, 碼單位, 碼時間)) and (not re.match('\\d', low[i + 1])) and (句號[i + 1] == sk):
                c, s = (碼冠, w)
            else:
                名 = 鎖.get(g)
                if 名 is None:
                    合 = [p for p in reversed(人們) if 性.get(p) in (g, None)]
                    名 = 合[0] if 合 else None
                    if 名 is not None:
                        鎖[g] = 名
                c, s = (人碼(名), 名) if 名 else (碼未綁, w)
        elif w in ('they', 'them', 'their'):
            if len(人們) >= 2:
                c, s = (碼群, '+'.join(人們))
            elif 三一 and len(人們) == 1 and re.search('\\b(?:company|store|shop|school|club|team|bakery|factory|farm|restaurant|inc|corporation|group|family)$', 人們[0] if not _三三開('三三機構they') else ' '.join([人們[0]] + [a for a, b in 別名.items() if b == 人們[0]])):
                c, s = (人碼(人們[0]), 人們[0])
            elif w == 'their':
                c, s = (碼冠, w)
            else:
                c, s = (碼未綁, w)
        elif w in 詞表 and (not (raw[:1].isupper() and (not 句首) and (詞表[w] in (碼物,)))):
            c, s = (詞表[w], w)
            if 200 <= c < 300:
                s = _lem(w)
        elif 三一 and raw[:1].isupper() and (not 句首) and (not any((a <= toks[i][1] < b for a, b in 保區))) and _三一普通大寫(w0, low[i - 1] if i else '', 詞表.get(low[i - 1]) if i else None):
            c, s = (碼物, w)
        elif 三一 and (not raw[:1].isupper()) and (w0 in _女名 or w0 in _男名) and (w0 not in _女詞) and (w0 not in _男詞):
            c, s = (碼物, w)
        elif 三一 and _三三開('三三地名') and raw[:1].isupper() and (not 句首) and (i >= 2) and (low[i - 1] in ('in', 'to', 'at')) and (low[i - 2] in _三三到詞):
            c, s = (碼地, w0)
        elif 三一 and _三三開('三三地名') and raw[:1].isupper() and (not 句首) and len(r.碼) and (r.碼[-1] == 碼地) and (r.位[-1] == i - 1) and toks[i - 1][0][:1].isupper() and (句號[i - 1] == sk) and (',' not in (句 or '')[toks[i - 1][1]:toks[i][1]]):
            r.槽[-1] = r.槽[-1] + ' ' + w0
            i += 1
            continue
        elif w0 in _女名 or w0 in _男名 or w0 in _女詞 or (w0 in _男詞) or (raw[:1].isupper() and (not 句首)) or (raw[:1].isupper() and 句首 and (i + 1 < len(low)) and (low[i + 1] in 詞表 and 200 <= 詞表[low[i + 1]] < 300 or low[i + 1] in ('has', 'had', 'have', 'is', 'was', 'and', "'s") or low[i + 1].endswith('ed') or (low[i + 1] in _不規則過去)) and (not _三十常用詞(w0))):
            if w0 not in 性:
                性[w0] = 'f' if w0 in _女名 or w0 in _女詞 else 'm' if w0 in _男名 or w0 in _男詞 else None
            if 三一 and raw[:1].isupper() and i and toks[i - 1][0][:1].isupper() and len(r.碼) and 是人碼(r.碼[-1]) and (r.位[-1] == i - 1) and (not low[i - 1].endswith("'s")) and (句號[i - 1] == sk) and (not (_三三開('三三地名') and ',' in (句 or '')[toks[i - 1][1]:toks[i][1]])):
                前名 = r.槽[-1]
                別名[w0] = 別名.get(前名, 前名)
                if 性.get(前名) is None:
                    性[前名] = 性.get(w0)
                r.槽[-1] = 前名 + ' ' + w0
                i += 1
                continue
            c, s = (人碼(w0), w0)
        elif 三一 and (not 人們) and (i >= 1) and (low[i - 1] in ('a', 'an', 'the')) and (i == 1 or 句號[i - 2] != sk) and (i + 1 < len(low)) and (200 <= 詞表.get(low[i + 1], 0) < 300 or 詞表.get(low[i + 1]) == 碼有 or low[i + 1].endswith('ed') or (low[i + 1] in _不規則過去) or (low[i + 1] in ('needs', 'wants', 'requires', 'plans', 'is', 'was', 'needed', 'wanted', 'keeps', 'aims', 'hopes'))) and _三一人名詞(w0):
            性.setdefault(w0, None)
            c, s = (人碼(w0), w0)
        elif w.endswith('ed') and (not (w in _三二非動ed and 開('三二碼表'))) or w in _不規則過去:
            c, s = (碼動, _lem(w))
        else:
            c, s = (碼物, w)
        r.加(c, i, sk, s)
        i += 1
    for k in range(2, len(r.碼)):
        if r.碼[k] == 碼物 and r.碼[k - 2] == 碼助 and (是人碼(r.碼[k - 1]) or r.碼[k - 1] in (碼群, 碼未綁)):
            r.碼[k] = 碼動
            r.槽[k] = _lem(r.槽[k])
    if len(_碼快) > 4096:
        _碼快.clear()
    _碼快[快鍵] = r
    return r
_三十擋詞 = {'each', 'per', 'every', 'twice', 'thrice', 'half', 'halves', 'percent', 'average', 'double', 'triple', 'quarter', 'third', 'fraction', 'ratio', 'need', 'needs', 'needed', 'same', 'equally', 'evenly', 'share', 'shared', 'distribute', 'distributed', 'stay', 'stayed', 'survived', 'initially', 'some', 'rest', 'after', 'then', 'died', 'used', 'bought', 'sold', 'gave', 'given', 'lost', 'ate', 'eaten', 'spent', 'broke', 'popped', 'threw', 'diameter', 'radius', 'circle', 'circular', 'area', 'perimeter', 'if', 'would', 'will', 'could', 'should', 'cost', 'costs', 'price', 'change'}
_三三事件RE = re.compile('(?i)\\b(?:los(?:e|es|t|ing)|giv(?:e|es|en|ing)|gave|sel(?:l|ls|ling)|sold|steal(?:s|ing)?|stole|stolen|donat(?:e|es|ed|ing)|throw(?:s|n)?|threw|lend(?:s)?|lent)\\b')
_三三失RE = re.compile('(?i)\\b(?:los(?:e|es|t|ing)|sel(?:l|ls|ling)|sold|steal(?:s|ing)?|stole|stolen|donat(?:e|es|ed|ing)|throw(?:s|n)?|threw|lend(?:s)?|lent)\\b')

def _三十擋(r, 放=()):
    C, S = (r.碼, r.槽)
    for i in range(len(C)):
        if S[i] in _三十擋詞 and S[i] not in 放 or C[i] in (剩, 剩未):
            return S[i]
        if S[i] == 'times' and i + 1 < len(C) and (S[i + 1] in ('as', 'the') or C[i + 1] in (比多, 比少)):
            return 'times'
    return ''

def _三十數(r):
    return [Fraction(s) for c, s in zip(r.碼, r.槽) if c == 碼數]

def _三十兩數差(q):
    if not 開('三十兩數差') or _計畫增量讓位(q):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    句們 = [x.strip() for x in _切句(s) if x.strip()]
    if len(句們) < 2 or not 句們[-1].endswith('?') or any(('?' in x for x in 句們[:-1])):
        return None
    R = 轉碼題(q)
    問碼, 敘碼 = (R.段(-1), R.段(0, -1))
    if not len(問碼) or 碼未綁 in R.碼:
        return None
    起 = next((k for k in range(len(問碼)) if 問碼.碼[k] in (碼問, 比差)), None)
    if 起 is None:
        return None
    條 = 碼列()
    for k in range(起):
        if not (k == 0 and 問碼.槽[k] == 'if'):
            條.加(問碼.碼[k], 問碼.位[k], 問碼.句[k], 問碼.槽[k])
    問 = 碼列()
    for k in range(起, len(問碼)):
        問.加(問碼.碼[k], 問碼.位[k], 問碼.句[k], 問碼.槽[k])
    if not {比差, 比多, 比少} & set(問.碼):
        return None
    if 比差 not in 問.碼 and 比than not in 問.碼:
        return None
    if re.search('\\d+(?:st|nd|rd|th)\\b|\\d/\\d|%', s):
        return None
    放行 = ()

    def 擋(r0):
        return bool(_三十擋(r0, 放行))
    if 擋(敘碼) or 擋(條) or 擋(問) or (總 in R.碼) or (比than in 敘碼.碼) or (比than in 條.碼) or any((c in (比多, 比少) for c in list(敘碼.碼) + list(條.碼))):
        return None
    數 = _三十數(敘碼) + _三十數(條)
    if len(數) != 2 or _三十數(問):
        return None
    a, b = 數
    if _三八開('三八硬幣差'):
        ql0 = 句們[-1].lower()
        if re.search('\\b(?:money|cents?|dollars?|worth|value)\\b', ql0):
            物們 = re.findall('\\b(\\d+(?:\\.\\d+)?) ([a-z]+(?:-[a-z]+)?)', EJ.數字詞(' '.join(句們[:-1])).lower())
            if len(物們) != 2:
                return None
            面 = [_三八硬幣.get(_單(w)) for _, w in 物們]
            if all(面) and _單(物們[0][1]) != _單(物們[1][1]):
                x, y = (Fraction(物們[0][0]) * 面[0], Fraction(物們[1][0]) * 面[1])
                元 = bool(re.search('\\bdollars?\\b', ql0))
                v = abs(x - y) / (100 if 元 else 1)
                return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：（兩筆並列事實）{物們[0][0]} {物們[0][1]}＝{x} 分；{物們[1][0]} {物們[1][1]}＝{y} 分（硬幣面額）', f"所求：錢的差＝|{x} − {y}| 分＝{v}{(' 元' if 元 else ' 分')}", f'答：{v}']}
            if not all((_單(w) in ('dollar', 'cent') for _, w in 物們)):
                return None
    if _四五開('四五事實比動詞') and _四五動作不同(' '.join(句們[:-1]), 句們[-1]):
        return None
    if _四六開('四六比差方向') and (not _四六方向合(' '.join(句們[:-1]), 句們[-1])):
        return None
    v = abs(a - b)
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：（兩筆並列事實）量1＝{a}；量2＝{b}', f'所求：（碼 {問碼.顯()}）比較＝|{a} − {b}|＝{v}', f'答：{v}']}
_三八硬幣 = {'penny': Fraction(1), 'nickel': Fraction(5), 'dime': Fraction(10), 'quarter': Fraction(25), 'half-dollar': Fraction(50)}

def _三九連字資訊(q):
    if not _三九開('三九連字物'):
        return (q, False)
    mq = re.search('\\bhow many ([a-z]+)\\b', q, flags=re.I)
    if not mq:
        return (q, False)
    目標 = _單(mq.group(1))
    待接期間 = False
    事實 = q[:mq.start()]
    事實 = re.sub('\\b(\\d+) ([A-Za-z]+)-(?:shaped|colou?red|sized|flavou?red|scented|themed|like|style) ([a-z]+)\\b', lambda m: f'{m[1]} {m[3]}' if _單(m[2]) == 目標 else m[0], 事實)

    def 抽原料(m):
        nonlocal 待接期間
        if _單(m[3]) != 目標 or m[3].lower() == 目標:
            return m[0]
        尾 = 事實[m.end():]
        句尾 = 題文正規.切句(尾, '舊', maxsplit=1)[0].lower()
        if _四十開('四十連字期間') and (re.search('\\b(?:every|each|per)\\b', 句尾) or set(re.findall('[a-z]+', 句尾)) & _三八期詞.keys() or re.search('\\b\\d+(?:\\.\\d+)?\\s+(?:seconds?|minutes?|hours?|days?|nights?|weeks?|months?|years?)\\b', EJ.數字詞(句尾))):
            待接期間 = True
            return m[0]
        return f'{m[1]} {m[2]} {m[3].lower()}'
    事實 = re.sub('\\b(eat(?:s|ing)?|ate|cook(?:s|ed|ing)?|bak(?:e[sd]?|ing)|mak(?:es?|ing)|made|prepar(?:e[sd]?|ing))\\s+([2-9]|[1-9]\\d+)\\s+([a-z]+)-(omelet(?:te)?|frittata|salad|soup|pie|cake|pancake|sandwich)(?=\\s*(?:[.!?,;]|$)|\\s+(?:for|at|during|on|in)\\b)', 抽原料, 事實, flags=re.I)
    return (事實 + q[mq.start():], 待接期間)

def _三九連字改寫(q):
    return _三九連字資訊(q)[0]

def _三九連字殘(q):
    mq = re.search('\\bhow many ([a-z]+)\\b', q, flags=re.I)
    return bool(mq) and any((_單(m.group(1)) == _單(mq.group(1)) for m in re.finditer('\\b\\d+ ([A-Za-z]+)-[A-Za-z]+\\b', q[:mq.start()])))

def _三十同物合計(q):
    if not 開('三十同物合計'):
        return None
    if _具名末帳開() and (句們 := _切句(q)) and _具名末帳所求(句們[-1]):
        return None
    if _三九開('三九連字物'):
        q = _三九連字改寫(q)
        if _三九連字殘(q):
            return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    句們 = [x.strip() for x in _切句(s) if x.strip()]
    if len(句們) < 2 or not 句們[-1].endswith('?') or any(('?' in x for x in 句們[:-1])):
        return None
    R = 轉碼題(q)
    問碼 = R.段(-1)
    if 碼未綁 in R.碼:
        return None
    時 = [R.槽[k] for k in range(len(R)) if R.碼[k] == 碼時間]
    if len(時) != len(set(時)):
        return None
    Q, QS = (list(問碼.碼), list(問碼.槽))
    while Q and Q[0] == 總:
        Q, QS = (Q[1:], QS[1:])
    if 總 not in 問碼.碼 or len(Q) < 4 or Q[0] != 碼問 or (Q[1] != 碼量問) or _三十數(問碼):
        return None
    i = next((k for k in range(2, len(Q)) if Q[k] in (碼助, 碼有)), None)
    if i is None or i == 2:
        return None
    X全 = QS[2:i]
    if any((Q[k] < 200 and Q[k] != 碼介 for k in range(2, i))):
        return None
    if 'of' in X全:
        X = X全[:X全.index('of')]
    else:
        X = X全
    if not X:
        return None
    頭 = _單(X[-1])
    修 = {_單(w) for w in X[:-1]} - {'piece', 'pieces', 'number'}
    if 開('三二件非單位') and any((_單(m.group(2)) == 頭 and _單(m.group(1)) != 頭 for m in re.finditer('(?i)\\b\\d+ ([a-z]+) of ([a-z]+)\\b', q))):
        return None
    if any((Q[k] == 碼物 for k in range(i + 1, len(Q)))):
        return None
    敘碼 = R.段(0, -1)
    C, S = (敘碼.碼, 敘碼.槽)
    if _三十擋(敘碼) or _三十擋(問碼) or any((c in (比差, 比多, 比少, 比than) for c in C)):
        return None
    if _三三開('三三否定量') and any((str(x).lower() in ('miss', 'missed', 'misses', 'missing', 'skip', 'skipped', 'skips', 'absent', 'failed', 'fail') for x in S)) and (not re.search('(?i)\\b(?:miss|skip|absent|fail)', ' '.join(map(str, 問碼.槽)))):
        return None
    if _三四開('三四否定量全擋') and any((str(x).lower() in ('miss', 'missed', 'misses', 'missing', 'skip', 'skipped', 'skips', 'absent') for x in S)) and any((str(x).lower() not in ('miss', 'missed', 'misses', 'skip', 'skipped', 'skips') and 200 <= C[k] < 300 for k, x in enumerate(S))):
        return None
    if _三三開('三三事件詞') and any((_三三失RE.fullmatch(str(x)) for x in S)) and (not _三三失RE.search(' '.join(map(str, 問碼.槽)))):
        return None
    if _三三開('三三事件詞') and any((str(x) in ('give', 'gives', 'gave', 'given') for x in S)) and (sum((1 for c in 問碼.碼 if 是人碼(c))) >= 2):
        return None
    if any((C[k] == 碼冠 and S[k] in ('a', 'an', 'one') and (C[k + 1] in (碼時間, 碼單位)) for k in range(len(C) - 1))) or 'one' in S:
        return None
    if _四一開('四一同物合計失去'):
        陳文 = ' '.join((str(x) for x in S)).lower()
        失 = '\\b(?:gives? away|gave away|given away|gives|gave|sells|sold|loses|lost|eats|ate|spends|spent|uses|used|donates|donated|throws? away|threw away|breaks|broke|drops|dropped)\\b'
        if _四六開('四六同物合計給出'):
            _原陳 = ' '.join(題文正規.切句(q.strip(), '舊')[:-1]).lower()
            if re.search('\\b(?:gifts|gifted|contributes|contributed|lends|lent|gives|gave|donates|donated)\\b[^.]*?\\bto\\b', _原陳) and (not re.search('\\b(?:gift|contribut|lend|lent)', ' '.join(map(str, 問碼.槽)).lower())):
                return None
        if re.search(失, 陳文) and (not re.search(失, ' '.join(map(str, 問碼.槽)).lower())):
            return None
    加們, 前物, 前動 = ([], None, None)
    動列76 = []
    for k in range(len(C)):
        if C[k] != 碼數:
            continue
        n = Fraction(S[k])
        動 = next((S[j] for j in range(k - 1, -1, -1) if 200 <= C[j] < 300 or C[j] in (碼有,)), None)
        後 = []
        k1 = k + 1
        if k1 + 1 < len(C) and S[k1] == 'of' and (S[k1 + 1] in ('a', 'an', 'the')):
            k1 += 2
        for k2 in range(k1, min(k1 + 5, len(C))):
            if C[k2] not in (碼物, 碼單位, 碼地, 碼額外):
                break
            後.append(S[k2])
        單們 = [_單(x) for x in 後]
        if 單們 and 單們[-1] == 頭:
            if 修 - set(單們[:單們.index(頭)]):
                return None
            加們.append(n)
            動列76.append(動)
            前物, 前動 = (頭, 動)
        elif not 後 and 前物 == 頭 and (動 == 前動) and (動 is not None):
            加們.append(n)
            動列76.append(動)
        elif not 後:
            return None
        else:
            前物 = None
    if len(加們) < 2:
        return None
    if os.environ.get('A1七六合') != '0':
        _併 = {'ran': 'run', 'drove': 'driv', 'swam': 'swim', 'rode': 'ride', 'cycl': 'bik'}
        _動 = {_併.get(m.group(1), m.group(1)) for v in 動列76 if v for m in [re.match('(walk|ran|run|jog|bik|cycl|driv|drove|swam|swim|skat|rode|ride|hik)', str(v).lower())] if m}
        if len(_動) >= 2 or re.search('(?i)\\b(?:back home|all the way back|way back|round trip|return(?:ed|s)? home)\\b', q):
            return None
    v = sum(加們)
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：（同物 {頭}）' + '；'.join((str(x) for x in 加們)), f"所求：（碼 {問碼.顯()}）總 {頭} ＝ {' + '.join((str(x) for x in 加們))} ＝ {v}", f'答：{v}']}

def EJ_代詞(w):
    return w.lower() in ('he', 'she', 'they', 'it', 'we', 'i', 'you', 'his', 'her', 'their', 'its', 'this', 'that', 'these', 'those')
_三十剩擋 = {'each', 'per', 'every', 'twice', 'thrice', 'half', 'halves', 'percent', 'average', 'double', 'triple', 'quarter', 'ratio', 'cost', 'costs', 'price', 'need', 'needs', 'needed', 'share', 'equally', 'evenly', 'rest', 'some', 'out', 'whole', 'bouquets', 'games', 'tables'}
_上限詞 = re.compile('(?i)\\b(?:at most|up to|no more than|not more than|a maximum of|maximum of|at the most|a capacity of|capacity of|enough [a-z]+(?: [a-z]+)? (?:to|for) (?:make|build|bake|feed|serve|fill|cover|hold|seat)|can (?:hold|make|fit|seat|carry|take|serve|store|accommodate)|could (?:hold|make|fit|seat|carry|take|serve|store|accommodate)|able to (?:hold|make|fit|seat|carry|store))\\b')

def _上限數(q, 數):
    目 = Fraction(數)
    for m in re.finditer('(?<![\\w.])(\\d+(?:\\.\\d+)?|[A-Za-z]+(?:-[A-Za-z]+)?)(?![\\w])', q):
        v = _上限面值(m.group(1))
        if v is None or v != 目:
            continue
        前 = q[max(0, m.start() - 60):m.start()]
        末 = list(_上限詞.finditer(前))
        return bool(末 and (not re.search('[.!?;]', 前[末[-1].end():])) and (len(前[末[-1].end():].split()) <= 3))
    return False

def _上限面值(w):
    if re.fullmatch('\\d+(?:\\.\\d+)?', w):
        return Fraction(w)
    if '數詞' not in _知快:
        try:
            import 吸附
            吸附._詞典()
            _知快['數詞'] = {k: Fraction(str(v)) for k, v in (吸附._快.get('數') or {}).items() if k not in ('both', 'pair')}
        except Exception:
            _知快['數詞'] = {}
    表 = _知快['數詞']
    a, _, b = w.lower().partition('-')
    if not b:
        return 表.get(a)
    if 表.get(a) is not None and 表.get(b) is not None and (表[a] >= 20) and (表[a] % 10 == 0) and (0 < 表[b] < 10):
        return 表[a] + 表[b]
    return None

def _替人買己物(低):
    return __import__('英文樣板_使用者規則一')._替人買己物(低)

def _三十兩數剩(q):
    if not 開('三十兩數剩') or _替人買己物(q.lower()):
        return None
    if 開('三一百分擋') and ('%' in q or re.search('\\bpercent\\b|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten) of the (?:others|rest)\\b', q)):
        return None
    if _三三開('三三分數詞擋') and re.search('(?i)\\b(?:half|halves|quarter|quarters|(?:one|two|three|four|five|a)[- ](?:half|third|thirds|fourth|fourths|fifth|fifths|sixth|eighth|tenth|quarter|quarters))\\b|\\b\\d+/\\d+\\b', q):
        return None
    R = 轉碼題(q)
    問, 敘 = (R.段(-1), R.段(0, -1))
    if not len(問) or 問.碼[0] != 碼問 or (not {剩, 剩現} & set(問.碼)) or (碼未綁 in R.碼) or _三十數(問):
        return None
    if any((c in (比差, 比多, 比少, 比than, 總, 剩未) for c in R.碼)) or any((s in _三十剩擋 for s in R.槽)):
        return None
    數位 = [k for k in range(len(敘)) if 敘.碼[k] == 碼數]
    if len(數位) != 2:
        return None
    a, b = (Fraction(敘.槽[k]) for k in 數位)
    if b > a or (敘.句[數位[0]] == 敘.句[數位[1]] and (not any((敘.碼[k] in (碼連,) or 敘.槽[k] in ('but',) for k in range(數位[0], 數位[1]))))):
        return None
    if 開('兩數剩上限擋') and _上限數(q, a):
        return None
    句k = 敘.句[數位[1]]
    詞們 = [敘.槽[k] for k in range(len(敘)) if 敘.句[k] == 句k and k >= (數位[0] + 1 if 敘.句[數位[0]] == 句k else 0)]
    L = ' ' + ' '.join((_lem(w) for w in 詞們)) + ' '
    表 = _二八進出表()
    出片 = any((f' {p} ' in L for p in 表['出']))
    進片 = any((f' {p} ' in L for p in 表['進']))
    if 出片 or 進片:
        出, 進 = (出片, 進片)
    else:
        出 = any((_動類(w) in ('-', '離') for w in 詞們 if re.fullmatch('[a-z]+', w)))
        進 = any((_動類(w) in ('+', '到') for w in 詞們 if re.fullmatch('[a-z]+', w) and w not in ('have', 'has', 'had')))
    if not 出 or 進:
        return None
    Q, QS = (問.碼, 問.槽)
    i = next((k for k in range(2, len(Q)) if Q[k] in (碼助, 碼有, 剩, 剩現)), None)
    if i is None or i == 2:
        qx = None
    else:
        qx = [QS[k] for k in range(2, i) if Q[k] in (碼物, 碼單位, 碼地)]
    起物 = []
    for k in range(數位[0] + 1, min(數位[0] + 5, len(敘))):
        if 敘.碼[k] not in (碼物, 碼單位, 碼地, 碼額外):
            break
        起物.append(_單(敘.槽[k]))
    if not 起物 or (qx and _單(qx[-1]) not in 起物 and (_單(qx[0]) not in 起物)):
        return None
    if os.environ.get('英文讀解_四三無') != '1' and 開('四三拿走同物'):
        拿物 = [_單(str(敘.槽[k]).lower()) for k in range(數位[1] + 1, min(數位[1] + 2, len(敘)))]
        if 拿物 and re.fullmatch('[a-z]+', 拿物[0]) and (拿物[0] in ('hour', 'minute', 'day', 'week', 'month', 'year', 'second', 'mile', 'foot', 'meter', 'time')) and (拿物[0] not in 起物):
            return None
    拿物2 = []
    for k in range(數位[1] + 1, min(數位[1] + 5, len(敘))):
        if 敘.碼[k] not in (碼物, 碼單位, 碼地, 碼額外):
            break
        拿物2.append(_單(str(敘.槽[k]).lower()))
    if 拿物2 and 拿物2[-1] not in 起物:
        return None
    if os.environ.get('英文讀解_四七無') != '1' and 開('四七兩數換人'):
        句們0 = [x for x in 題文正規.切句(q.strip(), '舊') if x]
        _非 = {'The', 'A', 'An', 'There', 'Then', 'In', 'On', 'At', 'After', 'If', 'When', 'Later', 'Each', 'Every', 'How', 'What'}
        主們 = []
        for x in 句們0[:-1]:
            mm = re.match('([A-Z][a-z]+)\\b', x)
            if re.search('\\d|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|a dozen)\\b', x) and mm and (mm.group(1) not in _非) and (not EJ_代詞(mm.group(1))):
                主們.append(mm.group(1))
        if len(set(主們)) > 1:
            return None
    if os.environ.get('A1七五') != '0' and '--不要A1七五問人' not in sys.argv:
        句們1 = [x for x in 題文正規.切句(q.strip(), '舊') if x]
        _非1 = {'How', 'What', 'If', 'Then', 'After', 'Before', 'In', 'On', 'At', 'Now', 'When', 'Altogether', 'Total', 'I'}
        問名 = {x for x in re.findall('\\b([A-Z][a-z]+)\\b', 句們1[-1]) if x not in _非1 and (not EJ_代詞(x))}
        起名 = re.match('([A-Z][a-z]+)\\b', 句們1[0]) if 句們1 else None
        if 問名 and 起名 and (起名.group(1) not in 問名) and (起名.group(1) not in _非1 | {'The', 'A', 'An', 'There', 'Later', 'Each', 'Every', 'Last', 'Yesterday', 'Today', 'Some', 'This', 'Our', 'My', 'His', 'Her', 'Their'}):
            return None
    v = a - b
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f"短句：起點 {' '.join(起物)}＝{a}；拿走事件（{' '.join(詞們)}）＝{b}", f'所求：（碼 {問.顯()}）剩 ＝ {a} − {b} ＝ {v}', f'答：{v}']}

def _三十問剩(碼):
    C, S = (碼.碼, 碼.槽)
    if len(C) < 4 or C[0] != 碼問 or C[1] != 碼量問 or (not {剩, 剩現, 剩未} & set(C)):
        return None
    i = next((k for k in range(2, len(C)) if C[k] in (碼助, 剩, 剩現, 剩未)), None)
    if i is None or i == 2 or any((C[k] not in (碼物, 碼單位, 碼時間, 碼介, 碼地, 碼動) for k in range(2, i))):
        return None
    qx = ' '.join(S[2:i])
    rest = list(range(i, len(C)))
    if 剩未 in C[i:]:
        k = list(C).index(剩未)
        if k != len(C) - 1 or any((C[j] not in (碼助, 剩) for j in range(i, k))):
            return None
        return (qx, None, None, S[k])
    qo = qp = None
    詞 = [j for j in rest if C[j] not in (剩, 剩現)]
    if any((C[j] < 200 and C[j] not in (碼助, 碼介, 碼冠, 碼有, 碼那裡) for j in 詞)):
        return None
    if 詞 and C[詞[0]] == 碼助 and (S[詞[0]] in ('does', 'did', 'do')):
        if len(詞) < 3 or C[詞[-1]] != 碼有:
            return None
        主 = [S[j] for j in 詞[1:-1] if C[j] != 碼冠]
        if len(主) != 1:
            return None
        qo = 主[0]
    else:
        場 = [S[j] for j in 詞 if C[j] in (碼物, 碼地) or 是人碼(C[j])]
        if len(場) > 2 or (場 and (not any((C[j] == 碼介 and S[j] in ('in', 'at', 'on') for j in 詞)))):
            return None
        qp = 場[-1] if 場 else None
    return (qx, qo, qp, None)
碼需, 碼持, 碼交出, 碼帶來 = (211, 212, 213, 214)
碼額外, 碼每, 碼已, 碼等分, 碼否 = (162, 163, 164, 165, 166)
碼給, 碼買, 碼吃, 碼做, 碼賣, 碼用, 碼失, 碼得 = (201, 202, 203, 204, 205, 206, 207, 208)
碼倍增, 碼過完, 碼前期 = (215, 167, 168)
碼放入 = 216
_三二非動ed = {'red', 'bed', 'beds', 'shed', 'sled', 'seed', 'weed', 'hundred', 'sacred', 'naked', 'wicked', 'breed', 'reed', 'steed', 'creed', 'greed', 'deed', 'fred', 'ted', 'ned', 'jed', 'ed'}
_三一倍根 = (('doubl', 2), ('tripl', 3), ('quadr', 4), ('quint', 5), ('sext', 6), ('sept', 7), ('oct', 8))

def _三一倍數(w):
    return next((f for p, f in _三一倍根 if w.lower().startswith(p)), None)
_三一名 = (碼物, 碼單位, 碼地)
_三一副 = {'then', 'later', 'also', 'finally', 'afterward', 'afterwards', 'just', 'accidentally', 'only', 'still', 'immediately', 'soon', 'eventually', 'currently', 'now'}
_三一錢 = {'dollar', 'euro', 'pound', 'cent', 'money', 'buck'}
_三一非名 = {'during', 'after', 'before', 'once', 'ago', 'later', 'if', 'as', 'until', 'since', 'when', 'because', 'so', 'each', 'every', 'while', 'whereas', 'though', 'although', 'unless', 'today', 'yesterday', 'tomorrow', 'together', 'instead', 'too', 'also', 'already'}
_三一量擋 = {'half', 'halves', 'percent', 'twice', 'thrice', 'double', 'triple', 'times', 'quarter', 'third', 'fraction', 'average', 'some', 'several', 'few', 'rest', 'if', 'ratio', 'most', 'all', 'none'}

def _三一未綁人(R):
    return any((c == 碼未綁 and s in ('he', 'she', 'him', 'her', 'his', 'hers') for c, s in zip(R.碼, R.槽)))

def _三一子句(R, a=0, b=None):
    n = max(R.句) + 1 if R.句 else 0
    b = n if b is None else b + n if b < 0 else b
    out, cur, 前句 = ([], [], None)
    for k in range(len(R)):
        s = R.句[k]
        if not a <= s < b:
            continue
        if R.碼[k] == 碼連 and (前句 is None or s == 前句) and cur and (not any((200 <= R.碼[x] < 300 or R.碼[x] in (碼有, 碼持) for x in cur))):
            continue
        if 前句 is not None and s != 前句 or R.碼[k] == 碼連:
            if cur:
                out.append(cur)
            cur = []
        前句 = s
        if R.碼[k] != 碼連:
            cur.append(k)
    if cur:
        out.append(cur)
    return out

def _三一名片(R, k):
    C, S = (R.碼, R.槽)
    j = k + 1
    詞 = []
    while j < len(C) and R.句[j] == R.句[k] and (C[j] in _三一名 or C[j] in (比多, 碼額外, 碼時間)) and (S[j] != 'of') and (S[j] not in _三一非名):
        詞.append(S[j])
        j += 1
    內容 = [w for w in 詞 if w not in ('more', 'new', 'extra', 'additional', 'fresh', 'ones', 'one', 'other', 'brand')]
    of後 = None
    if j + 1 < len(C) and S[j] == 'of' and (R.句[j + 1] == R.句[k]):
        j2 = j + 1
        if S[j2] in ('them', 'it', 'those', 'these') or C[j2] in (碼群, 碼未綁):
            if not 內容:
                return (None, [], 'of它', None)
        else:
            while j2 < len(C) and C[j2] == 碼冠:
                j2 += 1
            後 = []
            while j2 < len(C) and R.句[j2] == R.句[k] and (C[j2] in _三一名) and (S[j2] != 'of'):
                後.append(S[j2])
                j2 += 1
            if 後:
                if not 內容:
                    return (_單(後[-1]), [_單(w) for w in 後[:-1]], '', None)
                of後 = _單(後[-1])
    if not 內容:
        return (None, [], '省', None)
    return (_單(內容[-1]), [_單(w) for w in 內容[:-1]], '', of後)
_歸還動詞 = {'return', 'give back', 'send back', 'bring back'}

def _三一類(c, s, prt=''):
    if c in (碼給, 碼交出, 碼吃, 碼賣, 碼用, 碼失):
        return '-'
    if c in (碼買, 碼做, 碼得, 碼帶來):
        return '+'
    if c == 碼放入:
        return '+'
    if c != 碼動:
        return None
    表 = _二八進出表()
    L = (s + ' ' + prt).strip()
    for 片 in (L, 'be ' + L):
        if 片 in 表['出']:
            return '-'
        if 片 in 表['進']:
            return '+'
    k = _動類(s, prt)
    return k if k in ('+', '-') else None

def _三一問頭(R, 問):
    C, S = (R.碼, R.槽)
    if len(問) < 3 or C[問[0]] != 碼問 or C[問[1]] != 碼量問:
        return (None, 0)
    j, X = (2, [])
    while j < len(問) and (C[問[j]] in _三一名 or C[問[j]] in (比多, 碼額外, 碼時間)):
        if C[問[j]] in _三一名 or C[問[j]] == 碼時間:
            X.append(S[問[j]])
        j += 1
    return (X, j)

def _三一人們(R):
    return {c for c in R.碼 if 是人碼(c)}

def _三一碼帳(q):
    if not 開('三一碼帳'):
        return None
    if 去處分處(q):
        return None
    if re.search('%|\\bpercent\\b|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|a few|some) of the (?:others|rest|remaining)\\b', q):
        return None
    if re.search('\\b(?:picked up|picks up|pick up|took out|takes out|take out|lifted|looked at|counted|examined) \\d+ of (?:them|these|those)\\b|\\b(?:put|puts|putting|placed|placing|returned|returning) (?:them|it|all of them|each one) back\\b', q):
        return None
    m會 = re.search('(?i)\\s+(?:when|as) the ([a-z]+) (?:began|started|begins|starts)(?=\\s*\\?\\s*$)', q) if 開('四五會議時點') and os.environ.get('英文讀解_事件起點', '1') != '0' else None
    if m會:
        q = q[:m會.start()] + q[m會.end():]
    R = 轉碼題(q)
    C, S = (R.碼, R.槽)
    if not len(C) or _三一未綁人(R) or 碼群 in C:
        return None
    n = max(R.句) + 1
    會切 = None
    if m會:
        會切 = next((R.句[k] for k in range(len(C) - 2) if S[k] in ('during', 'throughout') and (k == 0 or R.句[k - 1] != R.句[k]) and (S[k + 1] == 'the') and (_單(S[k + 2]) == _單(m會.group(1).lower())) and (0 < R.句[k] < n - 1)), None)
        if 會切 is None:
            return None
    if n < 3:
        return None
    倍詞 = {'twice', 'thrice', 'times', 'double', 'triple', 'quadruple', 'quintuple', 'sextuple', 'septuple', 'octuple'}
    問現 = any((C[k] == 剩現 and R.句[k] == n - 1 for k in range(len(C))))
    if not 問現 and 開('三二放入場') and any((C[k] == 總 and R.句[k] == n - 1 for k in range(len(C)))) and (not any((R.句[k] == n - 1 and 200 <= C[k] < 300 and (C[k] != 碼持) for k in range(len(C))))) and (any((R.句[k] == n - 1 and C[k] == 碼介 for k in range(len(C)))) | any((R.句[k] == n - 1 and C[k] == 碼持 for k in range(len(C))))):
        問現 = True
    for k in range(len(C)):
        if C[k] == 總 and R.句[k] == n - 1 and 問現:
            continue
        if C[k] in (比than, 總, 碼需, 碼等分, 剩未, 比差) or S[k] == '%':
            return None
        if S[k] in _三一量擋 and S[k] not in 倍詞 and (not (k + 1 < len(C) and C[k + 1] == 碼時間)):
            return None
        if C[k] in (比多, 比少) and (not (k and C[k - 1] == 碼數)):
            return None
    問0 = [k for k in range(len(C)) if R.句[k] == n - 1]
    kq = next((x for x in range(len(問0)) if C[問0[x]] == 碼問), None)
    if kq is None or any((C[問0[x]] not in (碼介, 碼冠, 碼時間, 碼物, 碼數, 剩現) or (C[問0[x]] == 碼數 and (not (x + 1 < len(問0) and C[問0[x + 1]] == 碼時間))) for x in range(kq))):
        return None
    問 = 問0[kq:]
    X, j = _三一問頭(R, 問)
    if not X or any((C[k] == 碼數 for k in 問)) or any((S[k] in 倍詞 for k in 問)):
        return None
    Xh = _單(X[-1])
    全子 = _三一子句(R, 0, -1)
    子們 = [cl for cl in 全子 if any((C[k] == 碼數 for k in cl))]
    if not 子們 or any((sum((1 for k in cl if C[k] == 碼數)) != 1 for cl in 子們)):
        return None
    起句 = R.句[子們[0][0]]
    s0 = {_單(S[k]) for k in range(len(C)) if R.句[k] <= 起句} | {S[k] for k in range(len(C)) if R.句[k] <= 起句}
    q人 = []
    場們 = []
    問場主 = []
    t = j
    while t < len(問):
        c, s = (C[問[t]], S[問[t]])
        if c in (碼助, 碼有, 剩, 剩現, 碼冠, 碼那裡) or (c == 碼連 and t == len(問) - 1) or (c == 總 and 問現):
            t += 1
            continue
        if 是人碼(c):
            q人.append(c)
            t += 1
            continue
        if 開('三二放入場') and c in _三一名 and (s in s0 or _單(s) in s0) and (t + 1 < len(問)) and (C[問[t + 1]] in (碼持, 碼有)):
            場們.append([s])
            問場主.append(_單(s))
            t += 2
            continue
        if c == 碼介 or s in ('after', 'before', 'by'):
            群 = []
            t += 1
            while t < len(問) and (C[問[t]] in _三一名 or C[問[t]] in (碼冠, 碼時間) or 是人碼(C[問[t]])) and (S[問[t]] not in ('after', 'before', 'by')) and (S[問[t]] not in _三一非名):
                if C[問[t]] != 碼冠:
                    群.append(S[問[t]])
                    if 是人碼(C[問[t]]):
                        q人.append(C[問[t]])
                t += 1
            if 群 and all((w in s0 or _單(w) in s0 for w in 群)) and (s in ('in', 'on', 'at', 'inside', 'into')):
                場們.append(群)
            elif s in ('at', 'after', 'by', 'before') or all((C[問[x]] == 碼時間 for x in range(t - len(群), t))):
                pass
            else:
                return None
            continue
        return None
    cl0 = 子們[0]
    k0 = next((k for k in cl0 if C[k] == 碼數))
    if 會切 is not None:
        _單場 = lambda w: _單(w.lower())
        起場 = {_單場(S[k + 2] if C[k + 1] == 碼冠 and k + 2 < len(S) else S[k + 1]) for k in cl0 if k > k0 and k + 1 < len(S) and (S[k] in ('in', 'into', 'on', 'inside')) and (R.句[k + 1] == R.句[k0])}
        _場RX = '(?i)\\b(?:in|inside|on|at) (?:the|a|an|his|her|their|its) ([a-z]+)'
        問場 = [_單場(w) for w in re.findall(_場RX, 題文正規.切句(q.strip(), '舊')[-1])]
        if not 問場 or not 起場 or any((w not in 起場 for w in 問場)):
            return None
        原開 = 開('四六原文場所')
        原 = __import__('英文讀解_倒裝').原題() if 原開 else None
        同數 = bool(原) and re.findall('\\d+', 原) == re.findall('\\d+', q)
        原問場, 原起場 = ([], set())
        if 同數:
            原句們 = 題文正規.切句(原.strip(), '舊')
            原問場 = [_單場(w) for w in re.findall(_場RX, re.sub('(?i)\\s+(?:when|as) the [a-z]+ (?:began|started|begins|starts)\\s*\\?\\s*$', '?', 原句們[-1]))]
            m數 = re.search('\\d+', 原)
            起子句 = re.split('(?i)[.?!]\\s|,? and | then ', 原[m數.end():] if m數 else '', maxsplit=1)[0]
            原起場 = {_單場(w) for w in re.findall('(?i)\\b(?:in|into|on|inside) (?:the|a|an|his|her|their|its) ([a-z]+)', 起子句)}
        if os.environ.get('讀英文四六追查') == '1':
            print(f"［四六追查］_三一碼帳 開={原開} 原題={('有' if 原 else '無')} 同數={同數} 原問場={原問場} 原起場={sorted(原起場)} 問場={問場} 起場={sorted(起場)} 會切=第{會切 + 1}句 q={q[-90:]!r}", file=sys.stderr)
        if 同數 and (not 原問場 or any((w not in 原起場 or w not in 起場 for w in 原問場))):
            return None
    前 = [k for k in cl0 if k < k0]
    v0 = [k for k in 前 if 200 <= C[k] < 300 or C[k] in (碼有, 碼持, 碼過完)]
    人0 = [k for k in 前 if 是人碼(C[k])]
    物主 = None
    if 人0 and v0 and re.search(f"\\b{re.escape(S[人0[0]].split()[-1])}'s\\b", q, re.I) and [k for k in 前 if 人0[0] < k < v0[0] and C[k] in _三一名]:
        名0 = [k for k in 前 if 人0[0] < k < v0[0] and C[k] in _三一名]
        物主 = C[人0[0]]
        主人 = ('n', _單(S[名0[-1]]))
        主名 = f"{S[人0[0]]}'s {S[名0[-1]]}"
    elif 人0:
        主人 = ('p', C[人0[0]])
        主名 = S[人0[0]]
    elif not v0 and 開('三二放入場') and 前 and all((C[k] in (碼那裡, 碼助) for k in 前)):
        後 = [k for k in cl0 if k > k0]
        場k = [後[x + 1] if C[後[x + 1]] != 碼冠 else 後[x + 2] if x + 2 < len(後) else None for x in range(len(後) - 1) if C[後[x]] == 碼介 and S[後[x]] in ('in', 'on', 'inside', 'at')]
        場k = [k for k in 場k if k is not None and C[k] in _三一名]
        if len(場k) != 1:
            return None
        主人 = ('n', _單(S[場k[0]]))
        主名 = 主人[1]
    else:
        if not v0:
            return None
        名0 = [k for k in 前 if k < v0[0] and C[k] in _三一名]
        if not 名0:
            return None
        主人 = ('n', _單(S[名0[-1]]))
        主名 = 主人[1]
    if v0 and _三一類(C[v0[-1]], S[v0[-1]]) == '-':
        return None
    if 問場主 and any((主人 != ('n', x) for x in 問場主)):
        return None
    if 開('三二放入場') and 碼放入 in C and (any((re.search('(?:half|third|fourth|quarter|fifth|sixth|eighth|tenth)s?$', S[k]) for k in range(len(C)))) or any((_單(w) not in s0 and w not in s0 for w in X[:-1]))):
        return None
    h0, _, 標0, of0 = _三一名片(R, k0)
    if 標0 or Xh not in (h0, of0):
        return None
    if any((p != 主人[1] and p != 物主 for p in q人)) or (q人 and 主人[0] != 'p' and (物主 is None)):
        return None
    n0 = Fraction(S[k0])
    tot = n0
    步 = [f'短句：量({主名}, {Xh})＝{n0}（起點，碼 {R.段(0, 1).顯()}）']
    角表 = _二六角色表()

    def 角(w):
        for 名 in ('代理', '買方', '供應', '外力'):
            if w in 角表.get(名, ()):
                return 名
        try:
            if any((x.lexname() in ('noun.animal', 'noun.phenomenon') for x in _WN.synsets(w, 'n')[:3])):
                return '外力'
        except Exception:
            pass
        return None

    def 是主人(主):
        if 主 == 主人 or (物主 is not None and 主 == ('p', 物主)):
            return True
        if 主人[0] == 'n' and 主[0] == 'n':
            if 主[1] != 主人[1] and 角(主[1]) in ('買方', '供應', '外力'):
                return False
            return 主[1] == 主人[1] or _二六職稱(主[1], '@' + 主人[1]) or 角(主[1]) == '代理'
        return False

    def 主詞(cl, kv, 前主):
        ks = kv - 1
        while ks >= cl[0] and (S[ks] in _三一副 or C[ks] in (碼助, 碼已)):
            ks -= 1
        if ks < cl[0]:
            return 前主
        if 是人碼(C[ks]):
            return ('p', C[ks])
        if C[ks] in _三一名:
            return ('n', _單(S[ks]))
        return None
    前主 = 主人
    事們 = []
    件數 = None
    件主 = None
    i0 = 全子.index(cl0)
    if 會切 is not None and 起句 >= 會切:
        return None
    for cl in 全子[i0 + 1:]:
        if 會切 is not None and R.句[cl[0]] >= 會切:
            步.append(f'短句：（{m會.group(0).strip()} 之後的事件不算：第 {R.句[cl[0]] + 1} 句）')
            break
        數們 = [k for k in cl if C[k] == 碼數]
        if not 數們:
            倍 = [k for k in cl if S[k] in 倍詞 and C[k] != 碼倍增]
            增 = [k for k in cl if C[k] == 碼倍增]
            if 增 and (not 倍):
                if not 是主人(主詞(cl, 增[0], 前主) or ('x', None)) or len(增) != 1:
                    return None
                f = _三一倍數(S[增[0]])
                if not f:
                    return None
                tot *= f
                事們.append((S[增[0]], None))
                步.append(f"短句：×{f}（{S[增[0]]}；碼 {' '.join(('【' + _碼表()[2].get(C[k], str(C[k])) + '】' for k in cl))}）")
                continue
            if 倍:
                k倍 = 倍[0]
                f = {'twice': 2, 'thrice': 3}.get(S[k倍])
                if f is None or not (k倍 + 2 < len(C) and S[k倍 + 1] == 'as' and (C[k倍 + 2] == 碼量問)):
                    return None
                過 = [k for k in cl if k > k倍 and C[k] == 碼過完]
                vb = [k for k in cl if k < k倍 and 200 <= C[k] < 300]
                if len(過) != 1 or not vb:
                    return None
                前事 = [v for L, v in 事們 if L == S[過[0]] and v is not None]
                if len(前事) != 1:
                    return None
                主 = 主詞(cl, vb[-1], 前主)
                if not 主 or not 是主人(主):
                    return None
                d = _三一類(C[vb[-1]], S[vb[-1]])
                if d is None:
                    return None
                v = f * 前事[0]
                tot += v if d == '+' else -v
                事們.append((S[vb[-1]], v))
                步.append(f"短句：{('＋' if d == '+' else '−')}{f}×{前事[0]}＝{v}（過去完成回指 {S[過[0]]}；碼 {' '.join(('【' + _碼表()[2].get(C[k], str(C[k])) + '】' for k in cl))}）")
                if tot < 0:
                    return None
                continue
            continue
        if any((S[k] in 倍詞 or C[k] == 碼倍增 for k in cl)):
            return None
        kn = 數們[0]
        h, _, 標, of = _三一名片(R, kn)
        if 開('三二件非單位') and of == Xh and h and (h != Xh):
            return None
        if 標 == '' and Xh not in (h, of):
            nx = 全子.index(cl) + 1
            if R.句[kn] == 起句 and (not any((200 <= C[k] < 300 or C[k] in (碼有, 碼持) for k in cl))) and (cl[0] == kn):
                步.append(f'短句：（同句並列的別物，干擾）{S[kn]} {h}')
                continue
            if 件數 is None and nx < len(全子) and (C[全子[nx][0]] == 碼每) and h:
                件數, 件主 = (Fraction(S[kn]), ('n', h))
                continue
            return None
        if any((C[k] == 碼每 for k in cl)) and (not (件數 is not None and C[cl[0]] == 碼每)):
            return None
        倍數 = Fraction(1)
        if 件數 is not None:
            if C[cl[0]] != 碼每:
                return None
            倍數, 件數 = (件數, None)
        vb = [k for k in cl if k < kn and (200 <= C[k] < 300 or C[k] in (碼有, 碼持, 碼過完))]
        d = None
        if vb:
            kv = vb[-1]
            if C[kv] in (碼有, 碼持):
                return None
            if 倍數 != 1 and kv - 1 >= cl[0] and (C[kv - 1] == 碼每):
                主 = 件主
            else:
                主 = 主詞(cl, kv, 前主)
            if 主 is None:
                return None
            mid = [k for k in cl if kv < k < kn]
            受 = [C[k] for k in mid if 是人碼(C[k])]
            prt = S[mid[0]] if mid and S[mid[0]] in ('up', 'away', 'out', 'off', 'over', 'back', 'in', 'down') else ''
            kls = _三一類(碼動 if C[kv] == 碼過完 else C[kv], S[kv], prt)
            if 開('三一歸還方向') and _lem(S[kv]) in _歸還動詞:
                尾r = ' '.join((str(S[k]).lower() for k in cl if k > kv))
                kls = '-' if re.search('\\bto\\b', 尾r) else '+' if re.search('\\bfrom\\b', 尾r) else None
            if 是主人(主) and 開('三一借出方向') and (_lem(S[kv]) == 'check') and (prt == 'out') and (主[0] == 'p'):
                kls = '+'
            if 是主人(主):
                if 受 and kls == '+':
                    return None
                d = kls
            elif 受 and len(set(受)) == 1 and (主人[0] == 'p' and 受[0] == 主人[1] or 受[0] == 物主) and (C[kv] in (碼給, 碼買, 碼帶來) or S[kv] in ('send', 'mail', 'give')):
                if 場們 and (not (物主 is not None and any((_單(S[k]) == 主人[1] for k in cl if k > kn)))):
                    return None
                d = '+'
            elif 主[0] == 'p' or 受:
                d = '+' if C[kv] == 碼帶來 and (not 受) else None
                if 主[0] == 'p' and (not 受) and (主人[0] == 'n'):
                    尾 = ' '.join((S[k] for k in cl if k > kn))
                    if kls == '+' and re.search(f'\\b(?:to|into|onto|in|on) (?:the |its )?(?:[a-z]+ )?{re.escape(主人[1])}s?\\b', 尾):
                        d = '+'
                    elif (kls == '-' or S[kv] in ('take', 'remove', 'grab', 'pull')) and re.search(f'\\b(?:from|out of|off) (?:the |its )?(?:[a-z]+ )?{re.escape(主人[1])}s?\\b', 尾):
                        d = '-'
            else:
                r角 = 角(主[1])
                if 開('三二他人給') and r角 is None and (C[kv] in (碼給, 碼交出, 碼賣) or S[kv] in ('give', 'sell', 'send', 'mail', 'hand', 'donate', 'lend')):
                    return None
                尾 = ' '.join((S[k] for k in cl if k > kn))
                場詞 = [w for w in s0 if re.search(f'\\b(?:to|into|onto) (?:add to )?(?:the |its |her |his |their )?(?:[a-z]+ )?{re.escape(w)}\\b', 尾)]
                if kls == '-':
                    d = '-'
                elif C[kv] == 碼買 and r角 == '買方':
                    d = '-'
                elif r角 == '供應' or C[kv] == 碼帶來 or (場詞 and kls == '+'):
                    d = '+'
            前主 = 主
        else:
            va = [k for k in cl if k > kn and 200 <= C[k] < 300]
            if not va or any((C[k] in _三一名 and k < kn and (S[k] not in ('closing', 'noon', 'end')) for k in cl if k < kn and C[k] not in (碼介, 碼冠, 碼時間))):
                return None
            kv = va[0]
            prt = S[kv + 1] if kv + 1 < len(C) and S[kv + 1] in ('up', 'away', 'out', 'off', 'back', 'down') else ''
            if C[kv] in (碼賣, 碼吃, 碼失, 碼用):
                d = '-'
            elif C[kv] == 碼動:
                L = (S[kv] + ' ' + prt).strip()
                表 = _二八進出表()
                d = '-' if 'be ' + L in 表['出'] or L in 表['出'] else '+' if 'be ' + L in 表['進'] else None
        if d is None:
            return None
        v = Fraction(S[kn]) * 倍數
        tot += v if d == '+' else -v
        事們.append((S[kv], Fraction(S[kn])))
        步.append(f"短句：{('＋' if d == '+' else '−')}{v}{(f'（{倍數}×{S[kn]}）' if 倍數 != 1 else '')}（碼 {' '.join(('【' + _碼表()[2].get(C[k], str(C[k])) + '】' for k in cl))}）")
        if tot < 0:
            return None
    if not 事們 or 件數 is not None:
        return None
    if _四五開('四五起點問'):
        _句們 = 題文正規.切句(q.strip(), '舊')
        _問句 = _句們[-1].lower()
        if re.search('\\b' + 概念詞.正規('起點·問句', 位置='英文讀解.四五起點問') + '\\b', _問句):
            if 起句 != 0 or not re.search('\\b(?:did|does|do) [^?]*\\b(?:have|own|hold|keep)\\b|\\b(?:had|owned|held)\\b', _問句) or re.search('\\b(?:at the start of|at the beginning of) (?:the|a|an|his|her|their)\\b', _問句) or (not (v0 and C[v0[-1]] in (碼有, 碼持))) or re.search('\\b(?:after|left|now|remaining|still|then)\\b', _句們[0], re.I):
                return None
            步.append(f'所求：（碼 {R.段(-1).顯()}）量({主名}, {Xh}) 起點（問句 at first 類＝事件前快照 x0）＝ {n0}（讀英文四五 起點問）')
            return {'status': 'ok', '路由': '英文讀解', 'value': n0, '推測': False, '拒因': '', '過程': 步 + [f'答：{n0}']}
    步.append(f"所求：（碼 {R.段(-1).顯()}）量({主名}, {Xh}) {(m會.group(0).strip() if 會切 is not None else '最後')} ＝ {tot}")
    return {'status': 'ok', '路由': '英文讀解', 'value': tot, '推測': False, '拒因': '', '過程': 步 + [f'答：{tot}']}

def _三一需缺(q):
    if not 開('三一需缺'):
        return None
    R = 轉碼題(q)
    C, S = (R.碼, R.槽)
    if not len(C) or _三一未綁人(R) or 碼群 in C or (len(_三一人們(R)) > 1):
        return None
    n = max(R.句) + 1
    if n < 2 or any((C[k] in (比than, 碼每, 剩未, 比差) or (C[k] == 剩 and S[k] != 'still') or (S[k] in _三一量擋 and S[k] != 'all') or (S[k] == '%') for k in range(len(C)))):
        return None
    問 = [k for k in range(len(C)) if R.句[k] == n - 1]
    if not any((C[k] in (比多, 碼額外) for k in 問[:4])) or any((C[k] == 碼數 for k in 問)):
        return None
    X, j = _三一問頭(R, 問)
    if not X:
        return None
    if not any((C[k] == 碼需 or S[k] in ('must', 'should', 'still') for k in 問[j:])):
        return None
    Xh = _單(X[X.index('of') - 1] if 'of' in X else X[-1])
    子們 = [cl for cl in _三一子句(R, 0, -1) if any((C[k] == 碼數 for k in cl))]
    if len(子們) != 2 or any((sum((1 for k in cl if C[k] == 碼數)) != 1 for cl in 子們)):
        return None
    需, 有 = (None, None)
    for cl in 子們:
        kn = next((k for k in cl if C[k] == 碼數))
        h, _, 標, of = _三一名片(R, kn)
        if 標:
            return None
        if any((C[k] == 碼需 for k in cl if k < kn)):
            if 需:
                return None
            需 = (Fraction(S[kn]), h, of)
        else:
            vb = [k for k in cl if k < kn and (200 <= C[k] < 300 or C[k] in (碼有, 碼持))]
            if not vb or _三一類(C[vb[-1]], S[vb[-1]]) == '-' or any((C[k] == 總 for k in cl)):
                return None
            有 = (Fraction(S[kn]), h, of)
    if not 需 or not 有:
        return None
    錢 = lambda w: w in _三一錢
    if 需[1] != 有[1]:
        return None
    if 需[2] and 有[2] and (_單(需[2]) != _單(有[2])):
        return None
    if Xh not in (需[1], 需[2], 有[2]) and (not (Xh == 'money' and 錢(需[1]))):
        return None
    v = 需[0] - 有[0]
    if v <= 0:
        return None
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：需({需[1]})＝{需[0]}；有＝{有[0]}', f'所求：（碼 {R.段(-1).顯()}）缺 ＝ {需[0]} − {有[0]} ＝ {v}', f'答：{v}']}

def _三一列項差(q):
    if not 開('三一列項差'):
        return None
    R = 轉碼題(q)
    C, S = (R.碼, R.槽)
    if not len(C) or _三一未綁人(R) or 碼群 in C or (len(_三一人們(R)) > 1):
        return None
    n = max(R.句) + 1
    問 = [k for k in range(len(C)) if R.句[k] == n - 1]
    X, j = _三一問頭(R, 問)
    if not X or any((C[k] == 碼數 for k in 問)) or (not any((C[k] == 比多 for k in 問[:3]))) or ([C[k] for k in 問].count(比than) != 1):
        return None
    U = _單(X[-1])
    for k in range(len(C)):
        if C[k] in (總, 碼需, 剩, 剩現, 剩未, 比差) or S[k] in _三一量擋 or S[k] == '%':
            return None
        if C[k] == 碼每 and (not (k + 1 < len(C) and C[k + 1] == 碼時間)):
            return None
    數位 = [k for k in range(len(C)) if C[k] == 碼數 and R.句[k] < n - 1]
    if len(數位) < 2:
        return None
    for k in 數位:
        if not (k + 1 < len(C) and _單(S[k + 1]) == U):
            return None
    停 = {U, 'spend', 'spends', 'spent', 'devote', 'do', 'does', 'for', 'to', 'on', 'the', 'a', 'an', 'and', 'of', 'hour', 'minute', 'day', 'week', 'each', 'every'}

    def 詞(ks):
        out = set()
        for k in ks:
            if C[k] in (碼物, 碼地, 碼動) or 200 <= C[k] < 300:
                w = S[k]
                for x in (_單(w), _lem(w), w):
                    if x not in 停:
                        out.add(x)
        return out
    末 = 數位[-1] + 2
    後有 = any((C[k] in (碼物, 碼地, 碼動) and R.句[k] == R.句[數位[-1]] for k in range(末, len(C)) if R.句[k] < n - 1))
    段們 = []
    for i, k in enumerate(數位):
        if 後有:
            e = 數位[i + 1] if i + 1 < len(數位) else next((x for x in range(k, len(C)) if R.句[x] != R.句[k]), len(C))
            段們.append(詞(range(k + 2, e)))
        else:
            b = 數位[i - 1] + 2 if i else next((x for x in range(k, -1, -1) if x == 0 or R.句[x - 1] != R.句[k]), 0)
            段們.append(詞(range(b, k)))
    kt = next((k for k in 問 if C[k] == 比than))
    A = 詞([k for k in 問[j:] if k < kt])
    B = 詞([k for k in 問 if k > kt])
    A, B = (A - B, B - A)

    def 挑(Q):
        分 = [len(Q & 段) for 段 in 段們]
        m = max(分)
        return 分.index(m) if m > 0 and 分.count(m) == 1 else None
    ia, ib = (挑(A), 挑(B))
    if ia is None or ib is None or ia == ib:
        return None
    a, b = (Fraction(S[數位[ia]]), Fraction(S[數位[ib]]))
    v = a - b
    if v <= 0:
        return None
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f"短句：項{ia + 1}（{'／'.join(sorted(段們[ia]))}）＝{a} {U}；項{ib + 1}（{'／'.join(sorted(段們[ib]))}）＝{b} {U}", f'所求：（碼 {R.段(-1).顯()}）差 ＝ {a} − {b} ＝ {v}', f'答：{v}']}

def _三一件酬(q):
    if not 開('三一件酬'):
        return None
    R = 轉碼題(q)
    C, S = (R.碼, R.槽)
    if not len(C) or _三一未綁人(R) or 碼群 in C or (len(_三一人們(R)) > 1):
        return None
    if any((C[k] in (比than, 總, 比差) or S[k] in ('half', 'percent', 'twice', 'times', '%', 'some', 'average') for k in range(len(C)))):
        return None
    n = max(R.句) + 1
    kq = next((k for k in range(len(C)) if R.句[k] == n - 1 and C[k] == 碼問), None)
    if kq is None:
        return None
    問 = list(range(kq, len(C)))
    X, j = _三一問頭(R, 問)
    if not X and (not (len(問) > 2 and S[問[1]] in ('much', 'long') and any((S[k] in ('longer', 'long') for k in 問[1:4])))):
        return None
    數位 = [k for k in range(kq) if C[k] == 碼數]
    if len(數位) != 3 or any((C[k] == 碼數 for k in 問)):
        return None
    率 = None
    for k in 數位:
        h, _, 標, _of = _三一名片(R, k)
        if 標:
            continue
        句k = [x for x in range(len(C)) if R.句[x] == R.句[k]]
        後每 = [x for x in 句k if x > k and C[x] == 碼每]
        前每 = [x for x in 句k if x < k and C[x] == 碼每]
        I = None

        def 件名(x):
            ws = []
            while x < len(C) and C[x] in _三一名 and (R.句[x] == R.句[k]):
                if ws and S[x].endswith('s') and (_單(S[x]) != S[x]):
                    break
                ws.append(S[x])
                x += 1
            return _單(ws[-1]) if ws else None
        if 後每 and 前每 == []:
            I = 件名(後每[0] + 1)
        elif 前每 and (not 後每) and (len([x for x in 句k if C[x] == 碼數]) == 1):
            I = 件名(前每[0] + 1)
        elif not 前每 and (not 後每) and (len([x for x in 句k if C[x] == 碼數]) == 1) and (S[句k[0]] in ('a', 'an', 'each')) and any((C[x] in (碼持, 碼有) or S[x] in ('lists', 'list', 'consists', 'includes', 'has') for x in 句k if x < k)):
            I = 件名(句k[0] + 1)
        if I:
            if 率:
                return None
            率 = (k, Fraction(S[k]), h, I)
    if not 率:
        return None
    kr, r, U, I = 率
    其 = [k for k in 數位 if k != kr]
    資 = []
    for k in 其:
        h, _, 標, of = _三一名片(R, k)
        if not (標 == 'of它' or h == I or (標 == '省' and 資)):
            return None
        句k = [x for x in range(len(C)) if R.句[x] == R.句[k]]
        子 = next((cl for cl in _三一子句(R, R.句[k], R.句[k] + 1) if k in cl))
        前 = [x for x in 子 if x < k]
        狀 = '否' if any((C[x] == 碼否 for x in 前)) else '已' if any((C[x] == 碼已 for x in 子)) else '只' if any((S[x] == 'only' for x in 前)) else ''
        資.append((Fraction(S[k]), 狀))
    (T, s1), (D, s2) = 資
    if s1 or not s2 or D > T:
        return None
    時 = {'hour', 'minute', 'day', 'week', 'second', 'month', 'year'}
    if X:
        Xh = _單(X[X.index('of') - 1] if 'of' in X else X[-1])
        if Xh != U and (not (Xh == 'money' and U in _三一錢)):
            return None
    elif U not in 時:
        return None
    剩問 = any((C[k] in (比多, 剩, 剩現) or S[k] in ('longer', 'rest', 'remaining', 'remain', 'still') for k in 問))
    if s2 == '否' and (not 剩問):
        cnt = T - D
    elif s2 == '已' and 剩問:
        cnt = T - D
    elif s2 == '只' and (not 剩問):
        cnt = D
    else:
        return None
    v = r * cnt
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：每件({I}) {r} {U}；總 {T} 件；{s2} {D} 件', f'所求：（碼 {R.段(-1).顯()}）{r} × {cnt} ＝ {v}', f'答：{v}']}

def _三一前後差(q):
    if not 開('三一前後差'):
        return None
    R = 轉碼題(q)
    C, S = (R.碼, R.槽)
    if not len(C) or _三一未綁人(R) or 碼群 in C or (len(_三一人們(R)) > 1):
        return None
    n = max(R.句) + 1
    if any((C[k] in (比than, 比多, 比少, 比差, 碼需, 碼每, 剩, 剩未) or S[k] in ('half', 'percent', 'twice', 'times', '%', 'some', 'each') for k in range(len(C)))):
        return None
    問 = [k for k in range(len(C)) if R.句[k] == n - 1]
    if len(問) < 4 or C[問[0]] != 碼問 or S[問[1]] != 'much' or any((C[k] == 碼數 for k in 問)):
        return None
    if not any((C[k] in (碼得, 碼做) or S[k] in ('earn', 'make', 'collect', 'raise', 'receive', 'get') for k in 問)):
        return None
    if any((C[k] in _三一名 and S[k] not in ('money',) for k in 問[2:3])):
        return None

    def 量數(k):
        return C[k] == 碼數 and (not (k + 2 < len(C) and C[k + 1] == 碼時間 and (S[k + 2] == 'ago')))
    子們 = [cl for cl in _三一子句(R, 0, -1) if any((量數(k) for k in cl))]
    if len(子們) != 2 or any((sum((1 for k in cl if 量數(k))) != 1 for cl in 子們)):
        return None
    值 = []
    單們 = []
    for i, cl in enumerate(子們):
        kn = next((k for k in cl if 量數(k)))
        h, _, 標, _of = _三一名片(R, kn)
        if not (h in _三一錢 or re.search('\\$\\s?' + re.escape(S[kn]) + '\\b', q)):
            return None
        vb = [k for k in cl if k < kn and (200 <= C[k] < 300 or C[k] in (碼有, 碼持))]
        if i == 1 and (not any((C[k] in (碼有, 碼持) for k in vb))):
            return None
        if vb and _三一類(C[vb[-1]], S[vb[-1]]) == '-':
            return None
        值.append(Fraction(S[kn]))
        單們.append('dollar' if re.search('\\$\\s?' + re.escape(S[kn]) + '\\b', q) else _單(h))
    if len(set(單們)) != 1:
        return None
    for cl in _三一子句(R, 0, -1):
        if not any((C[k] == 碼數 for k in cl)):
            if any((_三一類(C[k], S[k]) == '-' for k in cl if 200 <= C[k] < 300)) and (not any((C[k] == 碼時間 or _單(S[k]) in ('weekend', 'day', 'week', 'hour', 'month', 'year', 'minute', 'evening', 'morning', 'afternoon', 'time') for k in cl))):
                return None
    v = 值[1] - 值[0]
    if v <= 0:
        return None
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：前＝{值[0]}；後（持有）＝{值[1]}', f'所求：（碼 {R.段(-1).顯()}）賺 ＝ {值[1]} − {值[0]} ＝ {v}', f'答：{v}']}
_三一同類 = ({'difficult', 'hard', 'tough'}, {'average', 'medium', 'moderate', 'intermediate'}, {'easy', 'simple'})

def _三一類歸(w):
    w = w.lower()
    return next((min(g) for g in _三一同類 if w in g), w)
_三一列舉展開 = _拆層.列舉展開

def _三一分項加權(q):
    if not 開('三一分項加權'):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    s = re.sub('\\s+', ' ', s)
    if 'respectively' not in s.lower():
        return None
    句們 = [x.strip() for x in 題文正規.切句(s, '舊') if x.strip()]
    列 = '(?:\\d+, )+(?:and )?\\d+|\\d+ and \\d+'
    類列 = '(?:[a-z]+, )+(?:and )?[a-z]+|[a-z]+ and [a-z]+'
    率 = None
    for t in 句們:
        m = re.search(f'(?P<nums>{列}) (?P<u>[a-z]+) (?:for|per) (?:every|each) (?P<x>[a-z]+(?: [a-z]+)?) in the (?P<cats>{類列}) [a-z]+,? respectively', t)
        if not m:
            m = re.search(f'[Tt]he (?P<cats>{類列}) [a-z]+ (?:give|award|are worth|earn) (?P<nums>{列}) (?P<u>[a-z]+) (?:for|per) (?:every|each) (?P<x>[a-z]+(?: [a-z]+)?),? respectively', t)
        if m:
            if 率:
                return None
            nums = [Fraction(x) for x in re.findall('\\d+', m.group('nums'))]
            cats = [_三一類歸(x) for x in re.findall('[a-z]+', m.group('cats')) if x != 'and']
            if len(nums) != len(cats) or len(set(cats)) != len(cats):
                return None
            率 = (dict(zip(cats, nums)), m.group('u'), m.group('x'))
    if not 率:
        return None
    表, U, X = 率
    q句 = 句們[-1]
    if not re.search(f'\\b(?:total {U}|how many {U}|{U} (?:in total|altogether))\\b', q句, re.I):
        return None
    展 = []
    for t in 句們:
        for 片 in re.split('(?i)\\b(?:suppose|if)\\b|, (?=what|how)', t):
            片 = 片.strip(' ,;.?')
            e = _三一列舉展開(片)
            if e:
                展 += e
    計 = {}
    for e in 展:
        m = re.search(' (\\d+) (?:[a-z]+ ){0,3}?(?:in|on|at|for|during) the ([a-z]+)', e)
        if not m or X.split()[-1] not in e:
            return None
        c = _三一類歸(m.group(2))
        if c not in 表 or c in 計:
            return None
        計[c] = Fraction(m.group(1))
    if len(計) < 2:
        return None
    v = sum((表[c] * n for c, n in 計.items()))
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：（respectively 配對）每 {X}：' + '、'.join((f'{c}＝{n} {U}' for c, n in 表.items())), '短句：（列舉展開）' + '｜'.join(展), f'所求：Σ ＝ ' + ' ＋ '.join((f'{表[c]}×{n}' for c, n in 計.items())) + f' ＝ {v}', f'答：{v}']}

def _三一時單(u):
    return 單位換算.倍(u, 'minute')

def _三一率期(q):
    if not 開('三一率期'):
        return None
    try:
        s = re.sub('\\s+', ' ', EJ.數字詞(q))
    except Exception:
        return None
    U = '(seconds?|minutes?|mins?|hours?|hrs?|days?|weeks?)'
    m = re.search(f'\\b(?:During|In|Within|Every|in|during) (\\d+(?:\\.\\d+)?) {U},? (?P<s>[A-Z][a-z]+|he|she) (?:can |could |will |is able to )?(?P<v>[a-z]+) (?P<n>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+)', s)
    mq = re.search(f'[Hh]ow many (?P<x>[a-z]+)\\b[^?]*?\\b(?:lasted|lasts|last|plays?|played|for|in) (?:for )?(?P<t>\\d+(?:\\.\\d+)?) {U}\\s*\\?', s)
    if m and mq and (_單(m.group('x')) == _單(mq.group('x'))) and (len(re.findall('\\d+(?:\\.\\d+)?', s)) == 3):
        a, b = (_三一時單(m.group(2)), _三一時單(mq.group(3)))
        if a and b:
            k = Fraction(mq.group('t')) * b / (Fraction(m.group(1)) * a)
            v = Fraction(m.group('n')) * k
            return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f"短句：每 {m.group(1)} {m.group(2)} → {m.group('n')} {m.group('x')}", f"短句：全程 {mq.group('t')} {mq.group(3)} ＝ {k} 段", f"所求：{m.group('n')} × {k} ＝ {v}", f'答：{v}']}
    mi = re.search(f'(?P<r>\\d+(?:\\.\\d+)?) (?P<u>[a-z]+) (?:per|a|an|each) {U} of [a-z]+ (?:flows?|pours?|runs?|comes?)', s)
    mc = re.search('\\bhold (?P<c>\\d+(?:\\.\\d+)?) (?P<u>[a-z]+)', s)
    ml = re.search(f'\\bleaks?(?: [a-z]+)? at (?:a rate of )?(?P<r>\\d+(?:\\.\\d+)?) (?P<u>[a-z]+) (?:per|a|an|each) {U}', s)
    if mi and mc and ml and re.search('[Hh]ow long\\b[^?]*\\bfill', s) and (len(re.findall('\\d+(?:\\.\\d+)?', s)) == 3) and (_單(mi.group('u')) == _單(mc.group('u')) == _單(ml.group('u'))) and (_三一時單(mi.group(3)) == _三一時單(ml.group(3))):
        net = Fraction(mi.group('r')) - Fraction(ml.group('r'))
        if net > 0:
            v = Fraction(mc.group('c')) / net
            return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f"短句：進 {mi.group('r')}／出 {ml.group('r')} {mi.group('u')} 每 {mi.group(3)} → 淨 {net}", f"短句：容量 {mc.group('c')}（empty 起點 0）", f"所求：時間 ＝ {mc.group('c')} ÷ {net} ＝ {v}", f'答：{v}']}
    mt = re.search('\\b(?:takes?|took|eats?|drinks?|uses?) (?P<n>\\d+) (?:[A-Za-z]+ ){0,3}?(?:that are|of|which are|weighing|with) (?P<m>\\d+(?:\\.\\d+)?) ?(?P<u>[a-z]+) each,? every (?P<p>\\d+) (?P<pu>hours?)', s)
    mq3 = re.search('[Hh]ow (?:many|much) (?P<u>[a-z]+) (?:does|did|will) (?:he|she|[A-Z][a-z]+) (?:take|eat|drink|use) (?:a|per|each|in a|in one) day\\b', s)
    if mt and mq3 and (mt.group('u') == mq3.group('u')) and (len(re.findall('\\d+(?:\\.\\d+)?', s)) == 3):
        次 = Fraction(24) / Fraction(mt.group('p'))
        v = Fraction(mt.group('n')) * Fraction(mt.group('m')) * 次
        return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f"短句：每次 {mt.group('n')} × {mt.group('m')} {mt.group('u')}", f"短句：每 {mt.group('p')} 小時一次 → 一天 24 ÷ {mt.group('p')} ＝ {次} 次", f"所求：{mt.group('n')} × {mt.group('m')} × {次} ＝ {v}", f'答：{v}']}
    return None

def _三一句們(q):
    try:
        s = re.sub('\\s+', ' ', EJ.數字詞(q)).strip()
    except Exception:
        return (None, [])
    s = re.sub('\\s+([.,?!])', '\\1', s)
    if re.search('(?i)\\bhundred\\b', q):
        s = re.sub('\\b(\\d+)00 (\\d{1,2})\\b', lambda m: str(int(m.group(1)) * 100 + int(m.group(2))), s)
    return (s, [x.strip() for x in 題文正規.切句(s, '舊') if x.strip()])

def _三一ok(v, 步):
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': 步 + [f'答：{v}']}

def _三一裝箱(q):
    if not 開('三一裝箱'):
        return None
    s, 句們 = _三一句們(q)
    if not 句們 or not 句們[-1].endswith('?'):
        return None
    nums = re.findall('\\d+(?:\\.\\d+)?', s)
    if len(nums) != 2:
        return None
    m = re.search('\\b[Ii]f (?:each|every) (?P<c>[a-z]+(?: [a-z]+)?) (?:of [a-z]+ )?(?:holds|has|can hold|can contain|contains|can carry|can seat|will hold|is to contain|can fit) (?P<k>\\d+) (?P<x>[a-z]+)', s)
    if not m:
        m = re.search('\\b[Ii]f (?:he|she|they|[A-Z][a-z]+) (?:wants?|wanted) to cut (?:the |it |them )?[a-z ]*?into pieces with each piece being (?P<k>\\d+) (?P<x>[a-z]+) long', s)
        if not m:
            return None
        C頭 = 'piece'
    else:
        C頭 = _單(m.group('c').split()[-1])
    K = Fraction(m.group('k'))
    其 = [x for x in re.finditer('\\d+(?:\\.\\d+)?', s) if x.start() != m.start('k')]
    if len(其) != 1:
        return None
    N = Fraction(其[0].group(0))
    if K <= 0 or N.denominator != 1 or K.denominator != 1:
        return None
    X頭 = _單(m.group('x'))
    if not re.search(f"\\b{int(N)} (?:[a-z]+ ){{0,2}}?{re.escape(m.group('x'))}\\b|\\b{int(N)} (?:[a-z]+ ){{0,2}}?{re.escape(X頭)}s?\\b", s):
        return None
    qq = 句們[-1]
    mq = re.search(f'[Hh]ow many (?P<full>full(?:[- ]sized)? )?(?P<c>[a-z]+)\\b', qq)
    if not mq or _單(mq.group('c')) != C頭:
        return None
    if mq.group('full'):
        v, 法 = (Fraction(int(N) // int(K)), '捨去（full）')
    elif re.search('\\b(?:need|needed|needs|required|must|should)\\b', qq):
        v, 法 = (Fraction(-(-int(N) // int(K))), '進位（need，最後一個不滿也要一個）')
    else:
        return None
    return _三一ok(v, [f"短句：總 {N} {m.group('x')}；每個 {C頭} 裝 {K}", f'所求：{N} ÷ {K} → {法} ＝ {v}'])

def _三一合計單價(q):
    if not 開('三一合計單價'):
        return None
    s, 句們 = _三一句們(q)
    if not 句們 or not 句們[-1].endswith('?'):
        return None
    m = re.search('\\b[Ii]f (?:each|every) (?P<i>[a-z]+) (?:was worth|is worth|were worth|cost|costs|was|is|gave|gives|earned|earns) (?P<k>\\d+(?:\\.\\d+)?) (?P<u>[a-z]+),', s)
    if not m:
        return None
    前 = s[:m.start()]
    if re.search('\\b(?:left|remaining|remained|still had|still has|over)\\b', 前):
        return None
    數們 = list(re.finditer('\\b(\\d+(?:\\.\\d+)?) (?P<w>[a-z]+)', 前))
    if len(數們) < 2 or len(re.findall('\\d+(?:\\.\\d+)?', 前)) != len(數們):
        return None
    I = _單(m.group('i'))
    for x in 數們:
        w = _單(x.group('w'))
        if not (w == I or (w == 'time' and I in ('ride', 'game', 'turn', 'visit', 'trip', 'round'))):
            return None
    qq = s[m.end():]
    U = m.group('u')
    if not re.search(f'\\b(?:how many {U}|how much money|what was (?:his|her|their) (?:final |total )?score|how many points)\\b', qq):
        return None
    if re.search('\\b(?:left|more|less|fewer|than|each|per|half|percent)\\b', qq):
        return None
    tot = sum((Fraction(x.group(1)) for x in 數們))
    v = Fraction(m.group('k')) * tot
    return _三一ok(v, [f'短句：件數 ＝ ' + ' ＋ '.join((x.group(1) for x in 數們)) + f' ＝ {tot}', f"短句：每 {I} {m.group('k')} {U}", f"所求：{m.group('k')} × {tot} ＝ {v}"])

def _三一年齡前後(q):
    if not 開('三一年齡前後'):
        return None
    s, 句們 = _三一句們(q)
    if not 句們:
        return None
    nums = re.findall('\\d+(?:\\.\\d+)?', s)
    名 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', s) if w.lower() not in ('if', 'how', 'in', 'what', 'when', 'the')}
    if len(名) > 1:
        return None
    m = re.search('\\b(?P<n>\\d+) years? ago,? (?:he|she|[A-Z][a-z]+) was (?P<a>\\d+)(?: years? old)?\\b', s)
    sign = 1
    if not m:
        m = re.search('\\b[Ii]n (?P<n>\\d+) years?,? (?:he|she|[A-Z][a-z]+) will be (?P<a>\\d+)(?: years? old)?\\b', s)
        sign = -1
    if not m:
        return None
    mq = re.search('[Hh]ow old (?:is|will) (?:he|she|[A-Z][a-z]+)(?: be)?(?P<t> now| in (?P<m>\\d+) years?)?\\s*\\?', s)
    if not mq or not mq.group('t'):
        return None
    if len(nums) != (3 if mq.group('m') else 2):
        return None
    now = Fraction(m.group('a')) + sign * Fraction(m.group('n'))
    v = now + (Fraction(mq.group('m')) if mq.group('m') else 0)
    if now <= 0:
        return None
    return _三一ok(v, [f"短句：{('過去' if sign > 0 else '將來')} {m.group('n')} 年時 {m.group('a')} 歲 → 現在 {now} 歲（每個人都加同樣的年數，）", f'所求：{v}'])

def _三一比例率(q):
    if not 開('三一比例率'):
        return None
    s, 句們 = _三一句們(q)
    if not 句們 or not 句們[-1].endswith('?'):
        return None
    m = re.search('\\b(?P<a>\\d+(?:\\.\\d+)?) (?P<u1>[a-z]+)(?: of [a-z]+)? (?:for|per) (?P<b>\\d+(?:\\.\\d+)?) (?P<u2>[a-z]+)', s)
    if m:
        mq = re.search(f"(?:what is the cost|how much (?:would|will|do|does|did) [^?]*cost|how many {m.group('u1')})[^?]*?\\bof (?P<c>\\d+(?:\\.\\d+)?) (?P<u2>[a-z]+)", s, re.I)
        if mq and _單(mq.group('u2')) == _單(m.group('u2')) and (len(re.findall('\\d+(?:\\.\\d+)?', s)) == 3):
            v = Fraction(m.group('a')) / Fraction(m.group('b')) * Fraction(mq.group('c'))
            return _三一ok(v, [f"短句：率 ＝ {m.group('a')} {m.group('u1')} ÷ {m.group('b')} {m.group('u2')}", f"所求：同率 × {mq.group('c')} ＝ {v}"])
    m = re.search('\\b[Ii]f (?:he|she|they|[A-Z][a-z]+) can (?P<v>[a-z]+) (?P<a>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+) (?:in|per|a|each) (?:a |one )?(?P<u>day|hour|minute|week)\\b', s)
    if m:
        mq = re.search(f"[Hh]ow many {m.group('x')} can (?:he|she|they|[A-Z][a-z]+) {m.group('v')} in (?:a|one) (?P<u>year|week|day|hour)\\b(?: \\((?:a|one) (?P=u) ?= ?(?P<k>\\d+) (?P<u0>[a-z]+)\\))?", s)
        if mq:
            if mq.group('k') and _單(mq.group('u0')) == m.group('u'):
                k = Fraction(mq.group('k'))
            else:
                a, b = (_三一時單(m.group('u')), _三一時單(mq.group('u')))
                if not a or not b or mq.group('u') in ('year', 'month'):
                    return None
                k = b / a
            v = Fraction(m.group('a')) * k
            return _三一ok(v, [f"短句：每 {m.group('u')} {m.group('a')} {m.group('x')}", f"短句：1 {mq.group('u')} ＝ {k} {m.group('u')}", f"所求：{m.group('a')} × {k} ＝ {v}"])
    return None

def _三一列舉取出(q):
    if not 開('三一列舉取出'):
        return None
    s, 句們 = _三一句們(q)
    if len(句們) not in (2, 3):
        return None
    m = None if len(句們) != 2 else re.search('\\b[Ii]f (?P<n>\\d+) (?P<x>[a-z]+(?: [a-z]+)?) (?:are|were) (?:taken out|removed|eaten|sold|used|given away)(?: of [a-z ]+)?, how many (?P<qx>[a-z]+(?: [a-z]+)?) (?:are|were) left\\b', 句們[1])
    if m and m.group('x') == m.group('qx'):
        X = m.group('x')
        項 = re.findall(f'\\b(\\d+) [a-z]+ {re.escape(X)}\\b', 句們[0])
        if len(項) < 2 or len(re.findall('\\d+', 句們[0])) != len(項):
            return None
        tot = sum((Fraction(x) for x in 項))
        v = tot - Fraction(m.group('n'))
        if v < 0:
            return None
        return _三一ok(v, [f'短句：全部 {X} ＝ ' + ' ＋ '.join(項) + f' ＝ {tot}', f"所求：{tot} − {m.group('n')} ＝ {v}"])
    s1 = ' '.join(句們[:-1])
    列 = re.search('(?P<l>\\d+ [a-z]+(?: [a-z]+)?(?:, \\d+ [a-z]+(?: [a-z]+)?)+,? and \\d+ [a-z]+(?: [a-z]+)?)', s1)
    if not 列 or len(句們) not in (2, 3):
        return None
    項 = re.findall('(\\d+) ([a-z]+(?: [a-z]+)?)', 列.group('l'))
    if len(re.findall('\\d+', s1)) != len(項) + 1 and len(re.findall('\\d+', s)) != len(項) + 1:
        return None
    mt = re.search('\\b(?P<n>\\d+) (?:of (?:the|them|these|those)(?: [a-z]+)?|[a-z]+(?: [a-z]+)?) (?:are|were|is|was) (?:pulled out|taken out|removed|carried over|given away|sold|eaten|used)\\b|\\b(?:removes|removed|takes out|took out|sells|sold|gives away|gave away|uses|used|eats|ate) (?P<n2>\\d+)(?: of (?:the|them|these|those))?(?: [a-z]+(?: [a-z]+)?)?\\b', s)
    if not mt:
        return None
    n = Fraction(mt.group('n') or mt.group('n2'))
    mq = re.search('[Hh]ow many (?P<qx>[a-z]+(?: [a-z]+)?) (?:remain|are left|were left|stay|are still|were still|are there still|is left)\\b', 句們[-1])
    if not mq:
        return None
    頭們 = {_單(w.split()[-1]) for _, w in 項}
    qh = _單(mq.group('qx').split()[-1])
    if not (qh in 頭們 and len(頭們) == 1 or qh in ('item', 'tool', 'animal', 'thing', 'object', 'piece', 'toy', 'pastry', 'supply')):
        return None
    tot = sum((Fraction(a) for a, _ in 項))
    v = tot - n
    if v < 0:
        return None
    return _三一ok(v, [f'短句：全部 ＝ ' + ' ＋ '.join((f'{a} {w}' for a, w in 項)) + f' ＝ {tot}', f'所求：{tot} − {n} ＝ {v}'])
_三一倍詞RE = re.compile('\\b(?:(?P<w>twice|thrice|half)|(?P<n>\\d+) times|(?P<a>\\d+)/(?P<b>\\d+) of)\\b')
_七五比較後RE = re.compile("\\s+(?:as|than|what|more|less|fewer|many|much|amount|number|size|of|his|her|their|its|my|our|your|[A-Z][a-z]+(?:’|')s|the(?! (?:next|following|same|first|second|last|previous|other) (?:day|days|week|weeks|month|months|year|years|morning|afternoon|evening|night|time|weekend)\\b)|th(?:at|is|ose|ese)(?! (?:day|days|week|weeks|month|months|year|years|morning|afternoon|evening|night|time|weekend)\\b)|(?!(?:after|over|under|together|per|ever|never|either|neither|other|later|earlier|summer|winter|dinner|supper|semester|quarter|september|october|november|december)\\b)[a-z]+er)\\b")

def _七五是次數(t):
    if os.environ.get('英文讀解_七五次數', '1') == '0':
        return False
    ms = list(_三一倍詞RE.finditer(t))
    if len(ms) != 1:
        return False
    m = ms[0]
    if not (m.group('n') or m.group('w') in ('twice', 'thrice')):
        return False
    return not _七五比較後RE.match(t[m.end():])

def _三一倍值(t):
    ms = list(_三一倍詞RE.finditer(t))
    if len(ms) != 1:
        return None
    m = ms[0]
    if m.group('w'):
        return {'twice': Fraction(2), 'thrice': Fraction(3), 'half': Fraction(1, 2)}[m.group('w')]
    if m.group('n'):
        return Fraction(m.group('n'))
    return Fraction(int(m.group('a')), int(m.group('b')))

def _三一倍鏈(q):
    if not 開('三一倍鏈'):
        return None
    s, 句們 = _三一句們(q)
    if len(句們) < 3 or len(句們) > 4:
        return None
    問 = 句們[-1]
    if '?' not in 問 or '%' in s or re.search('\\b(?:tall|taller|height|percent)\\b', s):
        return None
    if re.search('\\b(?:a|per|each|every) (?:day|week|month|year|hour|minute)\\b|\\bin a (?:day|week|month|year)\\b|\\b(?:daily|weekly|monthly|yearly)\\b', s):
        return None
    首數 = re.findall('\\d+(?:\\.\\d+)?', 句們[0])
    if len(首數) != 1 or _三一倍詞RE.search(句們[0]):
        return None
    if _三三開('三三倍鏈合計首') and re.search('(?i)\\b(?:in total|in all|together|altogether|combined|total of|between them)\\b|^\\s*together\\b', 句們[0]):
        return None
    if _三四開('三四倍鏈合主') and re.match('\\s*(?:[A-Z][a-z]+|[Hh]e|[Ss]he) and (?:[A-Z][a-z]+|his [a-z]+|her [a-z]+)\\b', 句們[0]):
        return None
    值們 = [Fraction(首數[0])]
    基 = 值們[0]
    步 = [f'短句：第一個量 ＝ {首數[0]}']
    for t in 句們[1:-1]:
        mn = re.search("\\b(?P<n>\\d+) [a-z]+ (?:did not|didn't|could not|couldn't) (?:show up|come|attend|turn up)\\b", t)
        if mn and (not _三一倍詞RE.search(t)):
            基 = 基 - Fraction(mn.group('n'))
            步.append(f"短句：沒來 {mn.group('n')} → 實際 {基}")
            continue
        if re.search('\\d', _三一倍詞RE.sub('', t)):
            return None
        if _七五是次數(t):
            return None
        k = _三一倍值(t)
        if k is None:
            return None
        基 = k * 基
        值們.append(基)
        步.append(f'短句：{k} × 前一個 ＝ {基}')
    if len(值們) < 2:
        return None
    q倍 = re.sub('\\b[Ii]f each [a-z]+ (?:has|had|contains|weighs) (?P<m>\\d+) [a-z]+,\\s*', '', 問)
    乘 = Fraction(1)
    me = re.search('\\b[Ii]f each [a-z]+ (?:has|had|contains|weighs) (?P<m>\\d+) [a-z]+,', 問)
    if me:
        乘 = Fraction(me.group('m'))
    if re.search('\\d', re.sub('\\bin \\d+ (?:months|years|weeks|days)\\b', '', q倍)) or _三一倍詞RE.search(q倍):
        return None
    前文 = ' '.join(句們[:-1])
    if any((w not in 前文 for w in re.findall('(?<!^)(?<![.?!] )\\b[A-Z][a-z]+', q倍))):
        return None
    if re.search('[Hh]ow many more\\b.*\\bthan\\b', q倍) and len(值們) == 2 and (乘 == 1):
        v = 值們[0] - 值們[1]
        if v < 0:
            v = -v
        return _三一ok(v, 步 + [f'所求：差 ＝ {v}'])
    if re.search('\\b(?:both|in 2 (?:months|years|weeks|days)|altogether|combined|together|in total|in all)\\b', q倍):
        v = sum(值們) * 乘
        return _三一ok(v, 步 + [f"所求：合計 ＝ {' ＋ '.join((str(x) for x in 值們))}" + (f'，× {乘}' if 乘 != 1 else '') + f' ＝ {v}'])
    末 = 句們[-2]
    鍵 = re.findall("\\b(?:[A-Z][a-z]+(?=(?:’|')s\\b)|this year|this month|this week|next year)", q倍)
    if 乘 == 1 and 鍵 and all((k.lower() in 末.lower() for k in 鍵)) and re.match('[Hh]ow (?:many|much|big|heavy)\\b', q倍) and (not re.search('\\b(?:more|left|than|each)\\b', q倍)):
        return _三一ok(值們[-1], 步 + [f'所求：最後一個 ＝ {值們[-1]}'])
    return None

def _三一週期同時(q):
    if not 開('三一週期同時'):
        return None
    s, 句們 = _三一句們(q)
    問 = 句們[-1]
    if not re.search('\\b(?:shortest|least|first|earliest|next|minimum)\\b.*\\b(?:at the same time|together|simultaneously)\\b', 問) or re.search('\\b(?:how many times|total|in all|altogether)\\b', 問, re.I):
        return None
    週 = re.findall('\\bevery (\\d+) (seconds?|minutes?|hours?|days?|weeks?)\\b', s)
    if len(週) < 2 or len({u.rstrip('s') for _, u in 週}) != 1:
        return None
    其他數 = re.findall('\\d+', re.sub('\\bevery \\d+ [a-z]+', '', s))
    if any((x != str(len(週)) for x in 其他數)):
        return None
    from math import gcd
    v = 1
    for n, _ in 週:
        v = v * int(n) // gcd(v, int(n))
    u = 週[0][1].rstrip('s') + ('s' if v != 1 else '')
    return _三一ok(Fraction(v), [f'短句：週期 ' + '、'.join((f'every {n} {x}' for n, x in 週)) + '，同時開始', f'所求：再一起＝最小公倍數 LCM(' + ', '.join((n for n, _ in 週)) + f') ＝ {v} {u}'])

def _三一每人一個(q):
    if not 開('三一每人一個'):
        return None
    s, 句們 = _三一句們(q)
    if len(句們) != 3:
        return None
    m = re.search('\\bhas (?P<n>\\d+)(?P<d> dozen)? (?P<x>[a-z]+)\\b', 句們[0])
    if not m or len(re.findall('\\d+', 句們[0])) != 1:
        return None
    X = _單(m.group('x'))
    m2 = re.fullmatch(f'(?P<a>\\d+) [a-z]+ and (?P<b>\\d+) [a-z]+ (?:buy|bought|take|took|get|got) (?:a|one) (?P<x>[a-z]+) each\\.', 句們[1])
    if not m2 or _單(m2.group('x')) != X:
        return None
    if not re.search(f"[Hh]ow many {re.escape(m.group('x'))}\\b.*\\b(?:still|left|remain)", 句們[2]):
        return None
    N = Fraction(m.group('n')) * (12 if m.group('d') else 1)
    v = N - Fraction(m2.group('a')) - Fraction(m2.group('b'))
    if v < 0:
        return None
    return _三一ok(v, [f"短句：原有 {N}；每人一個共 {m2.group('a')} ＋ {m2.group('b')}", f"所求：{N} − {Fraction(m2.group('a')) + Fraction(m2.group('b'))} ＝ {v}"])
觸發詞 = {'三十單帳': {剩, 剩現, 剩未}, '三十兩數差': {比差, 比多, 比少}, '三十同物合計': {總}, '三十兩數剩': {剩, 剩現}, '三一碼帳': {剩, 剩現, 碼有, 碼持, 'began?', 'started?'}, '三一需缺': {碼需}, '三一列項差': {比than}, '三一件酬': {碼每, 碼已, 碼否}, '三一前後差': {碼有, 碼持}, '三一分項加權': {'respectively'}, '三一率期': {碼時間}, '三一裝箱': {'if each', 'if every', 'pieces with each'}, '三一合計單價': {'if each', 'if every'}, '三一年齡前後': {'years ago', 'will be'}, '三一比例率': {' for ', ' per ', 'can '}, '三一列舉取出': {'taken out', 'removed', 'eaten', 'sold', 'used', 'given away', 'pulled out', 'carried over', 'removes', 'sells', 'takes out'}, '三一倍鏈': {'twice', 'thrice', 'half', ' times', '/'}, '三一每人一個': {' each'}, '三一時長合計': {'year', 'month', 'week', 'day', 'years', 'months', 'weeks', 'days'}, '三一週期同時': {'every'}, '二七食譜': {'calls for', 'called for', 'asks for', 'asked for', 'requires', 'required', 'require', 'needs', 'needed', 'need'}, '三二平分每': {碼每, ' one ', ' single ', ' a '}, '三二同物合計': {總, 'both'}, '三二部分求餘': {'some', 'certain', 'unclear', 'mystery', 'unknown', 'the rest'}, '三二比後合計': {比多, 比少}, '三二率和': {碼每, 'daily'}, '三二去向差': {比than}, '三二分組': {' of '}, '三二件價': {'cost', 'costs'}, '三三率和': {總}, '三三各天加總': {' days', ' nights'}, '三三每件坐': {碼每}, '三三總扣份': {總, 碼群}, '三三件屬乘': {' with '}, '三三每件合計': {碼每}, '三三缺量換單位': {'still'}, '三三連切': {' cut'}, '三三票價人': {' adult'}, '三三剩餘鏈': {'remaining', 'leftover', 'the rest'}, '三三裝盒停': {'each'}, '三三分數拿走': {'left', 'remaining'}, '三三段長': {'long'}, '三二百分補': {'%', 'percent'}, '三二件屬合計': {'riding', ' have '}, '三二百分反推': {'%', 'percent'}, '三二倍和齡': {'sum of'}, '三二均分鏈': {'same number', 'equally', 'evenly'}, '三二商餘': {' of ', 'each', 'into'}}
_三十實作 = 'Claude子代理-讀英文線第三十任'
_三一實作 = 'Claude子代理-讀英文線第三十一任'
_三二實作 = 'Claude子代理-讀英文線第三十二任'
族來源 = {'三十少向': {'誰': '讀英文線第三十任', '時間': '2026-12-03', '依據': '急件：主答欄 How many fewer marbles does Ben have? 答 85', '實作': _三十實作}, '三十比較向': {'誰': '讀英文線第三十任', '時間': '2026-12-03', '依據': '急件：_晉升收緊 加一條（問句比較詞、晉升族沒處理方向）', '實作': _三十實作}, '三十合計向': {'誰': '讀英文線第三十任', '時間': '2026-12-03', '依據': 'fewer 急件同類掃：NIM 主答欄 12 red cars／8 blue cars in all 答 12', '實作': _三十實作}, '三十職稱通用': {'誰': '讀英文線第三十任', '時間': '2026-12-03', '依據': '47 手拆 NIM 讀英文二六-施事-4（baker／bakery）', '實作': _三十實作}, '三十食譜寬': {'誰': '讀英文線第三十任', '時間': '2026-12-03', '依據': '47 手拆 NIM 讀英文二七-食譜-1（should／must add）', '實作': _三十實作}, '二七食譜': {'誰': '讀英文線第二十七任', '時間': '2026-12-03', '依據': '觸發詞由讀英文線第三十任補（ 詞碼觸發）', '實作': _三十實作}, '三十承諾型': {'誰': '讀英文線第三十任', '時間': '2026-12-03', '依據': '外池 4 題 _履行承諾 TypeError', '實作': _三十實作}, '三十族逾時': {'誰': '讀英文線第三十任', '時間': '2026-12-03', '依據': '插單 批37 慢段（每族 0.5 秒逾時）', '實作': _三十實作}, '三十wn預載': {'誰': '讀英文線第三十任', '時間': '2026-12-03', '依據': '批37 慢題 cProfile：WordNet map_wn 冷載入', '實作': _三十實作}, '三十單帳': {'誰': '使用者', '時間': '2026-12-03 23:12', '依據': ' 高層詞碼試做（剩下）＋47 手拆 NIM 讀英文二一-時用途-1（left un-V-ed）', '實作': _三十實作}, '三十兩數差': {'誰': '使用者', '時間': '2026-12-03 23:12', '依據': ' 高層詞碼試做（比較）', '實作': _三十實作}, '三十同物合計': {'誰': '使用者', '時間': '2026-12-03 23:12', '依據': ' 高層詞碼試做（總共）', '實作': _三十實作}, '三十兩數剩': {'誰': '讀英文線第三十任', '時間': '2026-12-03', '依據': '外池拒答 4 birds… 1 flies away. How many left（高層碼剩下族之二）', '實作': _三十實作}, '三十條件拆讀': {'誰': '讀英文線第三十任', '時間': '2026-12-04', '依據': '47 手拆 train-78、train-601（If S, 問句）', '實作': _三十實作}, '高層詞碼': {'誰': '使用者', '時間': '2026-12-03 23:12／23:16／23:19', '依據': ' 高層詞碼、23:16 整數陣列三區、23:19 角色碼某人ₖ', '實作': _三十實作}, '三一碼表': {'誰': '使用者', '時間': '2026-12-03 23:12～23:19', '依據': '高層詞碼.json 三一擴區（需／持／交出／帶來／額外／每／已／等分／否）＋職稱名詞當某人₁； 派工', '實作': _三一實作}, '三一碼帳': {'誰': '使用者', '時間': '2026-12-03 23:12', '依據': '高層碼推廣：NIM 讀英文 起點說法／施事 拒答 12 題（ 句序＝時序）', '實作': _三一實作}, '三一需缺': {'誰': '使用者', '時間': '2026-12-03 23:12', '依據': '高層碼推廣：NIM 讀英文 需主／需要 拒答 18 題', '實作': _三一實作}, '三一列項差': {'誰': '使用者', '時間': '2026-12-03 23:12', '依據': '高層碼推廣：NIM 讀英文 事實比-3 拒答 4 題', '實作': _三一實作}, '三一件酬': {'誰': '使用者', '時間': '2026-12-03 23:12', '依據': '高層碼推廣：NIM 讀英文 件酬 拒答 14 題', '實作': _三一實作}, '三一前後差': {'誰': '使用者', '時間': '2026-12-03 23:12', '依據': '高層碼推廣：NIM 讀英文 前後賺 拒答 8 題', '實作': _三一實作}, '三一分項加權': {'誰': '使用者', '時間': '2026-12-04 02:02／02:04', '依據': '使用者決定 12-04 02:02／02:04「, and」兩種切法＋respectively 配對＋difficult＝hard（train-896）', '實作': _三一實作}, '三一條件切句': {'誰': '使用者', '時間': '2026-12-04 01:56', '依據': ' 12-04 01:56（If 子句是事實、先解 and、看到 if 就切、calculate 指向問；train-321、train-5816）', '實作': _三一實作}, '三一大寫正規': {'誰': '使用者', '時間': '2026-12-04 01:37', '依據': ' 12-04 01:37（輸入標準化 train-1376；名字機率 his X 約 99% 不是人名；多詞名）', '實作': _三一實作}, '三一率期': {'誰': '使用者', '時間': '2026-12-04 01:21', '依據': '錯題公開區（ 建）train-2595／1985／2140 手拆；週＝7 天直接寫（）', '實作': _三一實作}, '三一裝箱': {'誰': '讀英文線第三十一任', '時間': '2026-12-04', '依據': '外池拒答下一批（asdiv-1545／1547／0463 手拆）；full＝捨去、need＝進位', '實作': _三一實作}, '三一合計單價': {'誰': '讀英文線第三十一任', '時間': '2026-12-04', '依據': '外池拒答下一批（asdiv-2209、mawps-oew8 手拆）', '實作': _三一實作}, '三一年齡前後': {'誰': '使用者', '時間': '2026-12-03 09:55', '依據': ' 年齡題用模擬時間點（每個人加同樣年數）；外池 asdiv-1398 手拆', '實作': _三一實作}, '三一比例率': {'誰': '讀英文線第三十一任', '時間': '2026-12-04', '依據': '外池拒答下一批（mawps-bB3n、asdiv-0460 手拆）；一年幾天沒說不猜', '實作': _三一實作}, '三一列舉取出': {'誰': '讀英文線第三十一任', '時間': '2026-12-04', '依據': '外池拒答下一批（asdiv-0687 手拆）＋NIM 讀英文二三-them同頭 換說法', '實作': _三一實作}, '三一倍鏈': {'誰': '讀英文線第三十一任', '時間': '2026-12-04', '依據': '錯題公開區 train-1663／2544／1535／622／2271 手拆', '實作': _三一實作}, '三一每人一個': {'誰': '讀英文線第三十一任', '時間': '2026-12-04', '依據': '錯題公開區 train-1527 手拆', '實作': _三一實作}, '三一時長合計': {'誰': '讀英文線第三十一任', '時間': '2026-12-04', '依據': ' 12-04 02:53 樣題 train-3308', '實作': _三一實作}, '三一週期同時': {'誰': '', '時間': '2026-12-04', '依據': '47 手拆 train-3484（週期同時＝LCM）', '實作': _三一實作}, '三一外人': {'誰': '', '時間': '2026-12-04', '依據': '急件 NIM 第五輪 二六-施事-5（shoppers purchased 答 142）', '實作': _三一實作}, '三一交換無向': {'誰': '', '時間': '2026-12-04', '依據': '急件 NIM 第五輪 二九-目標缺口-1（traded … with 方向不明要拒）', '實作': _三一實作}, '三一過去完成': {'誰': '使用者', '時間': '2026-12-04 01:37', '依據': ' 12-04 01:37（had been V-ed＝過去完成、the year before；train-1965）；碼 167／168 進 三一擴、碼帳回指', '實作': _三一實作}, '三一部分整體': {'誰': '使用者', '時間': '2026-12-04 01:37', '依據': " 12-04 01:37（A has 的 A 可以是組織；the store 指回 Mr Julien's store；train-1491）", '實作': _三一實作}, '三二碼表': {'誰': '使用者', '時間': '2026-12-04 01:05', '依據': '＋總指揮 #379 派工（碼表項帶 狀態／開關）', '實作': _三二實作}, '三二放入場': {'誰': '總指揮', '時間': '2026-12-04', '依據': 'NIM 讀英文二二-裡面指場 拒答（There are 42 marbles in a jar／does the box contain altogether）', '實作': _三二實作}, '三二單帳向': {'誰': '讀英文線第三十一任', '時間': '2026-12-04', '依據': '第三十一任交接 舊路既有錯：customers returned → −、manager took home → ＋', '實作': _三二實作}, '三二他人給': {'誰': '讀英文線第三十一任', '時間': '2026-12-04', '依據': '第三十一任交接 舊路既有錯：Her friend gave 8 to Tom 扣到 Mia', '實作': _三二實作}, '三二件非單位': {'誰': '讀英文線第三十一任', '時間': '2026-12-04', '依據': '第三十一任交接 舊路既有錯：bought 2 packs → 30；17 boxes of cards needs 45 cards → 28', '實作': _三二實作}, '三二平分每': {'誰': '總指揮', '時間': '2026-12-04', '依據': '#379 NIM 讀英文 分詞平分／均分 拒答', '實作': _三二實作}, '三二同物合計': {'誰': '總指揮', '時間': '2026-12-04', '依據': '#379 NIM 讀英文 時段活動分項／點名物干擾／時段帳 拒答', '實作': _三二實作}, '三二部分求餘': {'誰': '總指揮', '時間': '2026-12-04', '依據': '#379 NIM 讀英文 NIM反例-Noah／時段帳-2／餘段／括號名 拒答', '實作': _三二實作}, '三二比後合計': {'誰': '總指揮', '時間': '2026-12-04', '依據': '#379 NIM 讀英文 場同頭／同主比 拒答', '實作': _三二實作}, '三二率和': {'誰': '總指揮', '時間': '2026-12-04', '依據': '#379 NIM 讀英文 每天率和 拒答（ 頻率：問每期時期數是干擾）', '實作': _三二實作}, '三二去向差': {'誰': '總指揮', '時間': '2026-12-04', '依據': '#379 NIM 讀英文 去向比較 拒答', '實作': _三二實作}, '三二分組': {'誰': '總指揮', '時間': '2026-12-04', '依據': '#379 NIM 讀英文 分組 拒答', '實作': _三二實作}, '三二件價': {'誰': '總指揮', '時間': '2026-12-04', '依據': '#379 NIM 讀英文 件價 拒答', '實作': _三二實作}, '三二百分補': {'誰': '使用者', '時間': '2026-12-04 01:21', '依據': '錯題公開區 train-4586 手拆（A4 型號不是量）', '實作': _三二實作}, '三二件屬合計': {'誰': '使用者', '時間': '2026-12-04 01:21', '依據': '錯題公開區 train-3336 手拆', '實作': _三二實作}, '三二百分反推': {'誰': '使用者', '時間': '2026-12-04 01:21', '依據': '錯題公開區 train-1906 手拆', '實作': _三二實作}, '三二倍和齡': {'誰': '使用者', '時間': '2026-12-04 01:21', '依據': '錯題公開區 train-3476 手拆', '實作': _三二實作}, '三二商餘': {'誰': '視窗GPT', '時間': '2026-12-04 07:10', '依據': 'SLE_NN_Research_Exchange 商餘與分數所求十題（整除／取商／取餘／分數平分同一概念族）', '實作': _三二實作}, '三二大寫同詞': {'誰': '', '時間': '2026-12-04', '依據': '急件 批41 ac5f51fd 段 asdiv-2300（大寫窄後 Skittles 只轉第一個；If the X 誤當專名）', '實作': _三二實作}, '三二親屬地': {'誰': '', '時間': '2026-12-04', '依據': "急件 批41 asdiv-0951（Grandma's house 是地點，不是第二個人）", '實作': _三二實作}, '三二別物干擾': {'誰': '', '時間': '2026-12-04', '依據': '急件 批41 7490ade6 段 asdiv-2300（重讀答案只有別物干擾 11 erasers 可採用）', '實作': _三二實作}, '三二均分鏈': {'誰': '', '時間': '2026-12-04', '依據': '47 手拆 train-3156（單位鏈 ÷人×每件；His 打錯字只有 1 候選就綁、記性別不符； 代名詞往段首找）', '實作': _三二實作}, '三三商餘說法': {'誰': '視窗GPT', '時間': '2026-12-04 07:10', '依據': '商餘十題換說法（There are N X／packed in cartons of N／Each piece is 3/4 meter long／cuts it into／shares equally among）', '實作': 'Claude子代理-讀英文線第三十三任'}, '三三機構they': {'誰': '總指揮', '時間': '2026-12-04', '依據': 'mawps-R0Pu 近→拒（多詞名併一個後 they 對不到 company）', '實作': 'Claude子代理-讀英文線第三十三任'}, '三三晉升每': {'誰': '讀英文線第三十三任', '時間': '2026-12-04', '依據': '變形卡自測：put 4 stickers on every desk｜has 9 desks 主答欄晉升答 4（舊路錯）', '實作': 'Claude子代理-讀英文線第三十三任'}, '三三事件詞': {'誰': '', '時間': '2026-12-04', '依據': '#382 凍結題單 讀英文 2 錯（mawps-Idtri loses 70 加進合計 162；control-inventory gives 7 加進合計 38）', '實作': 'Claude子代理-讀英文線第三十三任'}, '三三兩物同式': {'誰': '', '時間': '2026-12-04', '依據': '使用者規則四 換所求卡 百分比其餘-3（兩物都掛在沒讀到的整體上，差答 0）', '實作': 'Claude子代理-讀英文線第三十三任'}, '三三具名末帳': {'誰': '電腦Codex', '時間': '2026-12-04', '依據': '#382 named-stock-total.patch（兩位具名人物現在合計＝兩個末帳相加；同一筆移轉守恆核對）；A1 四十九 轉交', '實作': '電腦Codex（讀英文線第三十三任 Edit 併入、改預設開）'}, '三三晉升起量': {'誰': '', '時間': '2026-12-04', '依據': 'A1 四十九 轉交「Nora 共送 Mia 幾顆」應 7（問事件量，沒用到的數都是起量）', '實作': 'Claude子代理-讀英文線第三十三任'}, '三三前端切': {'誰': '使用者', '時間': '2026-12-04 01:56／加派', '依據': '解題入口 8 題：and 串兩動作切句（主詞沿用）、Then／for the next N days', '實作': 'Claude子代理-讀英文線第三十三任'}, '三三剩餘鏈': {'誰': '使用者', '時間': '2026-12-04', '依據': '解題入口 第 1／4／6／7 題（the remaining／the rest／the leftover＝前一動作後剩下）', '實作': 'Claude子代理-讀英文線第三十三任'}, '三三段長': {'誰': '視窗GPT', '時間': '2026-12-04 11:10', '依據': '分數段長 Each piece is 3/4 of a meter long（完整段數 4、裁到不能再裁剩 1/2）', '實作': 'Claude子代理-讀英文線第三十三任'}, '三三分數拿走': {'誰': '使用者', '時間': '2026-12-04', '依據': '解題入口 A tank holds 120 liters（one-third ＋ 25 liters，舊答 95）', '實作': 'Claude子代理-讀英文線第三十三任'}, '三三倍鏈合計首': {'誰': '', '時間': '2026-12-04', '依據': '急件 Gina and Hank have 35 in total｜7 times → 三一倍鏈 答 210', '實作': 'Claude子代理-讀英文線第三十三任'}, '三三分數詞擋': {'誰': '', '時間': '2026-12-04', '依據': '急件 tank one-third 被 三十兩數剩 漏算答 95', '實作': 'Claude子代理-讀英文線第三十三任'}, '三三裝盒停': {'誰': '視窗GPT', '時間': '2026-12-04 09:10', '依據': '裝盒停止條件與餘量七題（as many as possible／exactly N then stops／zero／some 拒／minimum number ⌈⌉）', '實作': 'Claude子代理-讀英文線第三十三任'}, '三三預設零': {'誰': '', '時間': '2026-12-04', '依據': 'NIM 第七輪 主答欄錯 Maya 27／backpack 4（起點預設 0＋有沒用到的數仍晉升）', '實作': 'Claude子代理-讀英文線第三十三任'}, '三三否定量': {'誰': '', '時間': '2026-12-04', '依據': 'NIM 第七輪 主答欄錯 Bob attended 12 but missed 4 → 23', '實作': 'Claude子代理-讀英文線第三十三任'}, '三三地名': {'誰': '總指揮', '時間': '2026-12-04', '依據': '#379 NIM 讀英文二三-地名（arrived in Rome＝地名；Tokyo, Mike 逗號不併名）', '實作': 'Claude子代理-讀英文線第三十三任'}, **{f'三三{n}': {'誰': '總指揮', '時間': '2026-12-04', '依據': f'#379 NIM 讀英文 {d} 拒答改碼序列比對', '實作': 'Claude子代理-讀英文線第三十三任'} for n, d in (('同單位合計', '二三-地名'), ('率和', '二十-量in時長'), ('各天加總', '十九-各天加總'), ('每件坐', '二三-每件坐'), ('總扣份', '十九-總量扣一份'), ('件屬乘', '二九-件屬乘'), ('均分人', '二七-均分人'), ('每件合計', '二五-每件合計'), ('花費合計', '二九-花費合計'))}}

def 觸發(名, q):
    t = q.lower()
    碼 = None
    for w in 觸發詞.get(名, ()):
        if isinstance(w, int):
            碼 = 碼 if 碼 is not None else set(轉碼題(q).碼)
            if w in 碼:
                return True
        elif w in t if ' ' in w or not w.isalpha() else re.search(f'\\b{w}\\b', t):
            return True
    return False
_三二擋槽 = {'half', 'halves', 'percent', 'twice', 'thrice', 'double', 'triple', 'times', 'quarter', 'third', 'fraction', 'average', 'ratio', '%'}
_三二未知 = (('some',), ('certain', 'number'), ('unclear', 'number'), ('mystery', 'amount'), ('unknown', 'number'), ('some', 'additional'), ('some', 'extra'), ('some', 'more'))
_三二總槽 = {'total', 'altogether', 'whole', 'full-day', 'entire', 'combined'}

def _三二切(R):
    C, S = (R.碼, R.槽)
    if not len(C):
        return None
    n = max(R.句) + 1
    末 = [k for k in range(len(C)) if R.句[k] == n - 1]
    kq = next((k for k in 末 if C[k] == 碼問), None)
    if kq is None or (n < 2 and kq == 末[0]):
        return None
    問 = [k for k in 末 if k >= kq]
    事, cur, 前句 = ([], [], None)
    for k in range(len(C)):
        if k >= kq:
            break
        新主 = (是人碼(C[k]) or C[k] == 碼未綁) and cur and (C[cur[-1]] in _三一名) and (k + 1 < len(C)) and (R.句[k + 1] == R.句[k]) and (200 <= C[k + 1] < 300 or C[k + 1] in (碼有, 碼持, 碼過完))
        if 前句 is not None and R.句[k] != 前句 or C[k] == 碼連 or 新主 or (S[k] in ('if', 'after', 'once', 'when', 'before', 'bringing', 'making')):
            if cur:
                事.append(cur)
            cur = []
        前句 = R.句[k]
        if C[k] != 碼連 and S[k] not in ('if',):
            cur.append(k)
    if cur:
        事.append(cur)
    return (事, 問)

def _三二名(R, k):
    h, mods, 標, of = _三一名片(R, k)
    return (h, set(mods), 標 == '省', of)

def _三二動(R, cl, k):
    vs = [x for x in cl if x < k and (200 <= R.碼[x] < 300 or R.碼[x] in (碼有, 碼持, 碼過完))]
    return vs[-1] if vs else None

def _三二乾淨(R, ks, 放=()):
    C, S = (R.碼, R.槽)
    for k in ks:
        if S[k] in _三二擋槽 or (C[k] in (比多, 比少, 比than, 比差, 碼每, 碼等分, 剩, 剩未, 碼需, 碼倍增) and C[k] not in 放):
            return False
    return True

def _三二結果(v, 步):
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': 步 + [f'答：{v}']}

def _三二平分每(q):
    if not 開('三二平分每'):
        return None
    R = 轉碼題(q)
    切 = _三二切(R)
    if not 切 or _三一未綁人(R):
        return None
    事, 問 = 切
    C, S = (R.碼, R.槽)
    數們 = [k for cl in 事 for k in cl if C[k] == 碼數]
    if len(數們) != 2 or any((C[k] == 碼數 for k in 問)) or any((C[k] == 碼每 for cl in 事 for k in cl)):
        return None
    if not _三二乾淨(R, [k for cl in 事 for k in cl], 放=(碼等分,)) or any((S[k] in ('left', 'remain', 'remaining', 'rest', 'more') for cl in 事 for k in cl)):
        return None
    X, j = _三一問頭(R, 問)
    if not X:
        return None
    Xs = {_單(w) for w in X}
    名 = {k: _三二名(R, k) for k in 數們}
    物k = [k for k in 數們 if {名[k][0], 名[k][3], _單(S[k + 1]) if k + 1 < len(C) else None} & Xs]
    Xh = next(iter({名[物k[0]][0], 名[物k[0]][3], _單(S[物k[0] + 1])} & Xs)) if len(物k) == 1 else None
    if len(物k) != 1:
        return None
    件k = [k for k in 數們 if k != 物k[0]][0]
    Yh = 名[件k][0]
    if not Yh or Yh == Xh or 名[件k][3]:
        return None
    點 = False
    for t in range(j, len(問)):
        k = 問[t]
        if C[k] in _三一名 and _單(S[k]) == Yh:
            前 = [S[問[x]] for x in range(max(j, t - 2), t)]
            if any((w in ('each', 'every', 'per', 'one', 'single', 'a') for w in 前)) or (t and C[問[t - 1]] == 碼每):
                點 = True
    if not 點 or any((C[k] in (比多, 比少, 比than, 總, 剩, 剩現, 剩未) for k in 問)):
        return None
    N, K = (Fraction(S[物k[0]]), Fraction(S[件k]))
    if K <= 1 or N % K:
        return None
    v = N / K
    return _三二結果(v, [f'短句：量({Xh})＝{N}；份數({Yh})＝{K}（碼 {R.段(0, -1).顯()}）', f'所求：（碼 {R.段(-1).顯()}）每一個 {Yh} 的 {Xh} ＝ {N} ÷ {K} ＝ {v}'])

def _三二同物合計(q):
    if not 開('三二同物合計'):
        return None
    q, 待接期間 = _三九連字資訊(q)
    if 待接期間:
        return None
    R = 轉碼題(q)
    切 = _三二切(R)
    if not 切 or (_三一未綁人(R) and _三一人們(R)):
        return None
    事, 問 = 切
    C, S = (R.碼, R.槽)
    if not any((C[k] == 總 or S[k] == 'both' for k in 問)) or any((C[k] == 碼數 for k in 問)) or any((C[k] in (比多, 比少, 比than, 剩, 剩現, 剩未, 碼每) for k in 問)):
        return None
    全事 = [k for cl in 事 for k in cl]
    if not _三二乾淨(R, 全事, 放=(比多,)) or any((S[k] in _三一量擋 - {'all'} for k in 全事)):
        return None
    if any((C[k] == 碼否 or S[k] in ('up', 'down', 'missed', 'miss', 'back') for k in 全事)):
        return None
    if __import__('英文樣板_使用者規則一').人給人(q):
        return None
    if _三七開('三七同物否定') and any((S[k] in ('sat', 'skipped', 'skip', 'failed', 'though', 'although') for k in 全事)):
        return None
    時 = [S[k] for k in 全事 if C[k] == 碼時間]
    if len(時) != len(set(時)):
        return None
    X, j = _三一問頭(R, 問)
    if not X:
        return None
    Xh, Xm = (_單(X[-1]), {_單(w) for w in X[:-1]})
    限 = [S[k] for k in 問[j:] if C[k] in _三一名 and S[k] not in _三一非名 and (_單(S[k]) != Xh)]

    def _像(w, 詞們):
        return any((w == t or (len(w) >= 4 and len(t) >= 4 and (w[:4] == t[:4])) for t in 詞們))

    def _句有(k, cl=()):
        if len(限) > 1:
            return any((_像(w, [S[x] for x in cl]) for w in 限))
        詞們 = [S[x] for x in range(len(C)) if R.句[x] == R.句[k] and x < 問[0]]
        return all((_像(w, 詞們) for w in 限))
    同, 前名 = ([], None)
    for cl in 事:
        for k in cl:
            if C[k] != 碼數:
                continue
            if k + 1 < len(C) and C[k + 1] == 比多 and (not (k + 2 < len(C) and R.句[k + 2] == R.句[k] and (C[k + 2] in _三一名) and (S[k + 2] not in _三一非名))):
                h, m = 前名 if 前名 else (None, set())
            elif k + 1 < len(C) and C[k + 1] == 比多:
                h, m, _, _ = _三二名(R, k)
            else:
                h, m, 省, of = _三二名(R, k)
                if 省:
                    h, m = 前名 if 前名 else (None, set())
                if of:
                    return None
            if h is None:
                return None
            if k and C[k - 1] == 碼時間 and (R.句[k - 1] == R.句[k]) or (k + 1 < len(C) and C[k + 1] in (碼時間, 碼單位)):
                return None
            前名 = (h, m)
            if h == Xh and (Xm <= m or not Xm) and _句有(k, cl):
                同.append((k, cl))
    if 限 and _三七開('三七同物子句'):

        def _動受(k):
            return (S[k + 2], S[k + 3]) if k + 3 < len(C) and R.句[k + 3] == R.句[k] and (_單(S[k + 1]) == Xh) else None
        對動 = {_動受(k)[0] for k, _ in 同 if _動受(k) and any((_像(w, [_動受(k)[1]]) for w in 限))}
        同 = [(k, cl) for k, cl in 同 if not (_動受(k) and _動受(k)[0] in 對動 and (not any((_像(w, [_動受(k)[1]]) for w in 限))))]
    if len(同) < 2:
        return None
    動們 = set()
    for k, cl in 同:
        kv = _三二動(R, cl, k)
        if kv is None:
            後v = [x for x in cl if x > k and (200 <= C[x] < 300 or C[x] in (碼有, 碼持, 碼過完))]
            kv = 後v[0] if 後v else None
        if kv is None:
            continue
        if C[kv] in (碼有, 碼持):
            return None
        動們.add((C[kv], S[kv]) if C[kv] != 碼動 else (碼動, '動'))
    if len(動們) > 1 or not 動們:
        return None
    v = sum((Fraction(S[k]) for k, _ in 同))
    return _三二結果(v, [f"短句：同物 {' '.join(X)}：" + ' ＋ '.join((S[k] for k, _ in 同)) + f'（別物是干擾；碼 {R.段(0, -1).顯()}）', f'所求：（碼 {R.段(-1).顯()}）合計 ＝ {v}'])

def _三二部分求餘(q):
    if not 開('三二部分求餘'):
        return None
    R = 轉碼題(q)
    切 = _三二切(R)
    if not 切 or _三一未綁人(R):
        return None
    事, 問 = 切
    C, S = (R.碼, R.槽)
    if any((C[k] == 碼數 for k in 問)) or any((C[k] in (比多, 比少, 比than, 總) for k in 問)):
        return None
    全事 = [k for cl in 事 for k in cl]
    if not _三二乾淨(R, 全事, 放=(比多,)):
        return None
    未 = []
    for ci, cl in enumerate(事):
        ws = [S[k] for k in cl]
        for x in range(len(ws)):
            for pat in _三二未知:
                if tuple(ws[x:x + len(pat)]) == pat and (not (pat == ('some', 'more') and False)):
                    未.append(ci)
            if ws[x] == 'rest' and x and (ws[x - 1] == 'the'):
                未.append(ci)
    未 = sorted(set(未))
    if len(未) != 1:
        return None
    合 = []
    for ci, cl in enumerate(事):
        if ci == 未[0]:
            continue
        ns = [k for k in cl if C[k] == 碼數]
        if len(ns) == 1 and (any((C[k] == 總 or S[k] in _三二總槽 or S[k] == 'count' for k in cl)) or (any((C[k] == 剩現 for k in cl)) and any((C[k] in (碼有, 碼持) for k in cl))) or any((S[k] == 'reach' for k in cl))):
            合.append((ci, ns[0]))
    if len(合) != 1:
        return None
    ci合, kT = 合[0]
    X, j = _三一問頭(R, 問)
    if not X:
        return None
    Xh = _單(X[-1])
    hT, _, 省T, ofT = _三二名(R, kT)
    if (hT or ofT) and Xh not in (hT, ofT):
        return None
    未cl = list(事[未[0]])
    for cl in 事[未[0] + 1:]:
        if R.句[cl[0]] != R.句[未cl[0]] or any((C[k] == 碼數 for k in cl)):
            break
        未cl += cl
    問詞 = {S[k] for k in 問[j:] if C[k] in _三一名 or C[k] == 碼時間 or S[k] in ('early', 'before', 'after')} - {Xh, X[-1], 'the'}
    起點 = 未[0] == 0
    點 = bool(問詞 & {S[k] for k in 未cl}) or (起點 and ({'beginning', 'start', 'first'} & {S[k] for k in 問} or any((C[k] == 碼動 and S[k] == 'start' for k in 問)) or 'before' in {S[k] for k in 問}))
    if not 點:
        return None
    已, 步 = ([], [])
    分段, 跳 = ([], set())
    for ci, cl in enumerate(事):
        if ci in (未[0], ci合):
            continue
        for k in cl:
            if C[k] != 碼數 or k in 跳:
                continue
            if k + 1 < len(C) and C[k + 1] == 碼數 and ('--不要讀解_五七分數段' not in sys.argv):
                a, b = (Fraction(S[k]), Fraction(S[k + 1]))
                if not b or a >= b or (not re.search(f'(?<![\\d.]){S[k]}/{S[k + 1]}(?![\\d.])', q)):
                    return None
                後 = [S[x] for x in range(k + 2, min(k + 6, len(C)))]
                if not 後 or 後[0] != 'of' or Xh not in [_單(w) for w in 後[1:]]:
                    return None
                分段.append(a / b)
                跳.add(k + 1)
                continue
            h, m, 省, of = _三二名(R, k)
            if C[k + 1] == 比多 if k + 1 < len(C) else False:
                pass
            elif not 省 and Xh not in (h, of):
                return None
            if k + 1 < len(C) and C[k + 1] in (碼時間, 碼單位):
                return None
            kv = _三二動(R, cl, k)
            if 起點 and kv is not None:
                d = _三一類(C[kv], S[kv])
                受主 = any((是人碼(C[x]) for x in cl if kv < x < k))
                if not (d == '+' or (C[kv] == 碼給 and 受主)):
                    return None
            已.append(Fraction(S[k]))
    if 分段:
        已 += [Fraction(S[kT]) * f for f in 分段]
    if not 已:
        return None
    if not 起點:
        碼v = lambda x: (碼動, S[x]) if C[x] in (碼動, 碼過完) else (C[x], '')
        vs = {碼v(x) for ci, cl in enumerate(事) if ci != ci合 and any((C[y] == 碼數 for y in cl)) | (ci == 未[0]) for x in cl if (200 <= C[x] < 300 or C[x] == 碼過完) and C[x] != 碼持}
        vs2 = {碼v(x) for x in 事[ci合] if (200 <= C[x] < 300 or C[x] == 碼過完) and C[x] != 碼持 and (S[x] not in ('reach', 'count'))}
        if len(vs) > 1 or (vs2 and vs and (not vs2 <= vs)):
            return None
    T = Fraction(S[kT])
    v = T - sum(已)
    if v <= 0:
        return None
    return _三二結果(v, [f'短句：合計 T ＝ {T}；已知段 ' + ' ＋ '.join((str(x) for x in 已)) + f'；未知段 1 段（碼 {R.段(0, -1).顯()}）', f'所求：（碼 {R.段(-1).顯()}）未知段 ＝ T − Σ已知 ＝ {v}'])

def _三二比後合計(q):
    if not 開('三二比後合計'):
        return None
    R = 轉碼題(q)
    切 = _三二切(R)
    if not 切:
        return None
    事, 問 = 切
    C, S = (R.碼, R.槽)
    if not any((C[k] == 總 for k in 問)) or any((C[k] in (碼數, 比多, 比少, 比than, 剩, 剩現, 碼每) for k in 問)):
        return None
    全事 = [k for cl in 事 for k in cl]
    數們 = [k for k in 全事 if C[k] == 碼數]
    if len(數們) != 2 or not _三二乾淨(R, 全事, 放=(比多, 比少, 比than)) or any((S[k] in _三一量擋 - {'all'} for k in 全事)):
        return None
    k1, k2 = 數們
    if not (k2 + 1 < len(C) and C[k2 + 1] in (比多, 比少)) or C[k1 + 1] in (比多, 比少):
        return None
    th = [k for k in 全事 if C[k] == 比than]
    if len(th) != 1 or R.句[th[0]] != R.句[k2] or th[0] < k2:
        return None
    h1, m1, 省1, of1 = _三二名(R, k1)
    h2 = None
    x = k2 + 2
    詞2 = []
    while x < th[0] and C[x] in _三一名 and (S[x] not in _三一非名):
        詞2.append(S[x])
        x += 1
    h2 = _單(詞2[-1]) if 詞2 else h1
    if not h1 or of1 or 省1:
        return None
    後 = [S[k] for k in 全事 if k > th[0] and R.句[k] == R.句[th[0]] and (C[k] in _三一名)]
    A句 = {_單(S[k]) for k in 全事 if R.句[k] == R.句[k1] and C[k] in _三一名}
    if 後 and (not {_單(w) for w in 後} & ({h1} | m1 | A句)) and (not any((S[k] == 'own' for k in 全事 if k > th[0]))):
        return None
    人後 = {C[k] for k in 全事 if k > th[0] and R.句[k] == R.句[th[0]] and 是人碼(C[k])}
    if 人後 and _三六開('三六than第三人') and (not 人後 <= {C[k] for k in 全事 if R.句[k] == R.句[k1] and 是人碼(C[k])}):
        return None
    X, j = _三一問頭(R, 問)
    if not X:
        return None
    if {C[k] for k in 問 if 是人碼(C[k])} - {C[k] for k in 全事 if 是人碼(C[k])}:
        return None
    Xh = _單(X[-1])
    if not (Xh == h1 == h2 or (Xh != h1 and _是下位(h1, Xh) and _是下位(h2, Xh))):
        return None
    N, M = (Fraction(S[k1]), Fraction(S[k2]))
    加 = C[k2 + 1] == 比多
    if os.environ.get('英文讀解_六四', '1') != '0':
        後全 = [S[k].lower() for k in 全事 if k > th[0] and R.句[k] == R.句[th[0]]]
        if {'other', 'another'} & set(後全):
            子2 = next((cl for cl in 事 if k2 in cl), [])
            主2 = [S[k].lower() for k in 子2 if k < k2 and (C[k] in _三一名 or S[k].lower() in ('they', 'it', 'he', 'she', 'we'))]
            if not 主2:
                return None
            子1 = next((cl for cl in 事 if k1 in cl), [])
            A子 = {_單(S[k]) for k in 子1 if C[k] in _三一名}
            if 主2[0] in ('they', 'it', 'he', 'she', 'we') or {_單(w) for w in 主2} <= A子 | {h1}:
                加 = not 加
    B = N + M if 加 else N - M
    if B <= 0:
        return None
    v = N + B
    return _三二結果(v, [f"短句：A ＝ {N} {h1}；B ＝ {N} {('＋' if 加 else '−')} {M} ＝ {B} {h2}（碼 {R.段(0, -1).顯()}）", f'所求：（碼 {R.段(-1).顯()}）合計 ＝ A ＋ B ＝ {v}'])

def _三二率和(q):
    if not 開('三二率和'):
        return None
    R = 轉碼題(q)
    切 = _三二切(R)
    if not 切:
        return None
    事, 問 = 切
    C, S = (R.碼, R.槽)
    qp = [問[t + 1] for t in range(len(問) - 1) if C[問[t]] == 碼每 and C[問[t + 1]] == 碼時間]
    if len(qp) != 1 or any((C[k] in (碼數, 比多, 比少, 比than, 剩, 剩現) for k in 問)):
        return None
    期 = _單(S[qp[0]])
    全事 = [k for cl in 事 for k in cl]
    if any((S[k] in _三二擋槽 or C[k] in (比多, 比少, 比than, 碼等分, 剩, 剩未, 碼需) for k in 全事)):
        return None
    率, 期數 = ([], [])
    for k in 全事:
        if C[k] != 碼數:
            continue
        後 = [x for x in 全事 if x > k and R.句[x] == R.句[k]]
        if 後 and C[後[0]] == 碼時間 and S[後[0]].endswith('s') and k and (S[k - 1] in ('for', 'after')):
            期數.append(k)
            continue
        下 = next((x for x in 後 if C[x] == 碼數), None)
        段 = [x for x in 後 if 下 is None or x < 下]
        有率 = any((S[x] == 'daily' and 期 == 'day' for x in 段)) or any((C[x] == 碼每 and x + 1 < len(C) and (C[x + 1] == 碼時間) and (_單(S[x + 1]) == 期) for x in 段))
        if not 有率 and 下 is not None:
            段2 = [x for x in 後 if x > 下]
            有率 = any((C[x] == 碼每 and x + 1 < len(C) and (C[x + 1] == 碼時間) and (_單(S[x + 1]) == 期) for x in 段2)) and (not any((C[x] == 碼數 for x in 段2 if not S[x - 1] in ('for', 'after'))))
        if not 有率:
            return None
        率.append(k)
    if len(率) < 2 or len(期數) != 1:
        return None
    X, j = _三一問頭(R, 問)
    問名 = {_單(S[k]) for k in 問 if C[k] in _三一名 or C[k] == 碼時間} - {期}
    hs = []
    for k in 率:
        if not (k + 1 < len(C) and (C[k + 1] in _三一名 or C[k + 1] == 碼時間)):
            return None
        h = _單(S[k + 1])
        of = _單(S[k + 3]) if k + 3 < len(C) and S[k + 2] == 'of' and (C[k + 3] in _三一名) else None
        hs.append({h, of} - {None})
    if not X:
        return None
    Xh = _單(X[-1])
    if not (all((Xh in h for h in hs)) or (all((h & 問名 for h in hs)) and len({frozenset(h) for h in hs}) > 1) or (any((C[k] == 總 for k in 問)) and all((any((_是下位(x, Xh) for x in h)) for h in hs)))):
        return None
    v = sum((Fraction(S[k]) for k in 率))
    return _三二結果(v, [f'短句：每 {期} 的率：' + ' ＋ '.join((S[k] for k in 率)) + (f'；持續期數 {S[期數[0]]}（問每期，不用）' if 期數 else '') + f'（碼 {R.段(0, -1).顯()}）', f'所求：（碼 {R.段(-1).顯()}）每 {期} 合計 ＝ {v}'])

def _三二去向差(q):
    if not 開('三二去向差'):
        return None
    R = 轉碼題(q)
    切 = _三二切(R)
    if not 切:
        return None
    事, 問 = 切
    C, S = (R.碼, R.槽)
    if not any((C[k] == 比多 for k in 問)) or sum((C[k] == 比than for k in 問)) != 1 or any((C[k] == 碼數 for k in 問)):
        return None
    kth = next((k for k in 問 if C[k] == 比than))

    def 場(ks):
        ip = [x for x in ks if C[x] == 碼介 and S[x] in ('to', 'by', 'into', 'at', 'onto', 'toward', 'towards')]
        if not ip:
            return None
        w = [S[x] for x in ks if x > ip[-1] and C[x] in _三一名]
        return tuple(w) if w else None
    P1, P2 = (場([k for k in 問 if k < kth]), 場([k for k in 問 if k > kth]))
    if not P1 or not P2 or P1 == P2:
        return None
    n1, n2 = ([], [])
    for cl in 事:
        ns = [k for k in cl if C[k] == 碼數]
        if len(ns) != 1:
            continue
        p = 場(cl)
        if p == P1:
            n1.append(ns[0])
        elif p == P2:
            n2.append(ns[0])
    if len(n1) != 1 or len(n2) != 1:
        return None
    v1, v2 = (Fraction(S[n1[0]]), Fraction(S[n2[0]]))
    h1, h2 = (_三二名(R, n1[0])[0], _三二名(R, n2[0])[0])
    X, _ = _三一問頭(R, [k for k in 問 if C[k] != 比多])
    if h1 != h2 or not X or _單(X[-1]) != h1 or (v1 <= v2):
        return None
    v = v1 - v2
    return _三二結果(v, [f"短句：去 {' '.join(P1)} ＝ {v1}；去 {' '.join(P2)} ＝ {v2}（碼 {R.段(0, -1).顯()}）", f'所求：（碼 {R.段(-1).顯()}）多幾 ＝ {v1} − {v2} ＝ {v}'])

def _三二分組(q):
    if not 開('三二分組'):
        return None
    R = 轉碼題(q)
    切 = _三二切(R)
    if not 切:
        return None
    事, 問 = 切
    C, S = (R.碼, R.槽)
    全事 = [k for cl in 事 for k in cl]
    組 = [k for k in 全事 if C[k] == 碼數 and k >= 3 and (S[k - 1] == 'of') and (C[k - 2] in _三一名) and (S[k - 3] in ('into', 'in'))]
    if len(組) != 1 or any((C[k] == 碼數 for k in 問)):
        return None
    kg = 組[0]
    if not _三二乾淨(R, 全事, 放=(碼需,)) or any((S[k] in ('leftover', 'remaining', 'rest', 'left') for k in 全事)):
        return None
    Ch = _單(S[kg - 2])
    前 = [k for k in 全事 if k < kg - 3 and R.句[k] == R.句[kg] and (C[k] in _三一名) and (S[k] not in ('collection', 'set', 'pile', 'stack', 'bunch'))]
    if not 前:
        return None
    Xh = _單(S[前[-1]])
    X, _ = _三一問頭(R, 問)
    if not X or _單(X[-1]) != Ch:
        return None
    候 = [k for k in 全事 if C[k] == 碼數 and k != kg and (_三二名(R, k)[0] == Xh)]
    if len(候) != 1:
        return None
    M, N = (Fraction(S[候[0]]), Fraction(S[kg]))
    if N <= 1 or M % N:
        return None
    v = M / N
    return _三二結果(v, [f'短句：{Xh} ＝ {M}；每 {Ch} 裝 {N}（別物是干擾；碼 {R.段(0, -1).顯()}）', f'所求：（碼 {R.段(-1).顯()}）{Ch} 數 ＝ {M} ÷ {N} ＝ {v}'])

def _三二件價(q):
    if not 開('三二件價'):
        return None
    R = 轉碼題(q)
    C, S = (R.碼, R.槽)
    if not len(C) or not re.search('(?i)\\btotal (?:price|cost|amount)\\b|\\bhow much (?:money )?(?:did|does|will) [a-z ]+ (?:spend|pay)\\b', q):
        return None
    數們 = [k for k in range(len(C)) if C[k] == 碼數]
    if len(數們) != 2 or any((S[k] in _三二擋槽 or C[k] in (比多, 比少, 比than, 剩, 剩未, 碼等分) for k in range(len(C)))):
        return None
    價k = [k for k in 數們 if k >= 1 and (S[k - 1] in ('cost', 'costs') or (C[k - 1] == 碼用 and S[k - 1] == 'cost')) and (k + 1 < len(C)) and (S[k + 1] in ('dollars', 'dollar'))]
    if len(價k) != 1:
        return None
    kp = 價k[0]
    kn = [k for k in 數們 if k != kp][0]
    h, _, 省, of = _三二名(R, kn)
    if not h or of:
        return None
    主 = [S[x] for x in range(max(0, kp - 5), kp) if R.句[x] == R.句[kp]]
    if not (any((w in ('single', 'each', 'one', 'a', 'an') for w in 主)) and any((_單(w) == h for w in 主))) and (not ('each' in 主 and R.句[kn] == R.句[kp] and (kn < kp))):
        return None
    p, n = (Fraction(S[kp]), Fraction(S[kn]))
    v = p * n
    return _三二結果(v, [f'短句：單價 {h} ＝ {p} dollars；件數 ＝ {n}（碼 {R.顯()}）', f'所求：總價 ＝ {n} × {p} ＝ {v}'])

def _三二正規(q):
    if 開('三一條件切句'):
        try:
            q = _三一條件切句(q)
        except Exception:
            pass
    return re.sub('\\b[A-Z]\\d+\\b ?', '', q)

def _三二百分補(q):
    if not 開('三二百分補'):
        return None
    q2 = _三二正規(q)
    mp = re.findall('(\\d+(?:\\.\\d+)?)\\s*(?:%|percent\\b)', q2)
    if len(mp) != 1:
        return None
    R = 轉碼題(q2)
    切 = _三二切(R)
    if not 切:
        return None
    事, 問 = 切
    C, S = (R.碼, R.槽)
    數們 = [k for cl in 事 for k in cl if C[k] == 碼數]
    if len(數們) != 2 or any((C[k] == 碼數 for k in 問)):
        return None
    kP = [k for k in 數們 if S[k] == mp[0]]
    if len(kP) != 1:
        return None
    kN = [k for k in 數們 if k != kP[0]][0]
    cl = next((c for c in 事 if kP[0] in c))
    負詞 = {S[k] for c in 事 for k in c if R.句[c[0]] >= R.句[kP[0]]}
    負 = [w for w in 負詞 if re.fullmatch('(?:in|un)[a-z]{4,}', w)]
    if not (負 or any((C[k] == 碼否 for k in cl))):
        return None
    正 = {S[k] for k in 問}
    if not any((w[2:] in 正 for w in 負)) or any((w in 正 for w in 負)):
        return None
    N, P = (Fraction(S[kN]), Fraction(mp[0]))
    v = N * (1 - P / 100)
    if v != int(v):
        return None
    return _三二結果(v, [f"短句：全部 ＝ {N}；{P}% 是 {(負[0] if 負 else '否定')} 那一類（碼 {R.段(0, -1).顯()}）", f'所求：另一類 ＝ {N} × (1 − {P}%) ＝ {v}'])

def _三二件屬合計(q):
    if not 開('三二件屬合計'):
        return None
    R = 轉碼題(q)
    切 = _三二切(R)
    if not 切:
        return None
    事, 問 = 切
    C, S = (R.碼, R.槽)
    X, _ = _三一問頭(R, 問)
    if not X or any((C[k] == 碼數 for k in 問)):
        return None
    P = _單(X[-1])
    屬 = {}
    用 = []
    for cl in 事:
        ns = [k for k in cl if C[k] == 碼數]
        if len(ns) != 1:
            continue
        k = ns[0]
        if _三二名(R, k)[0] == P and k >= 2 and (C[k - 1] == 碼有) and (C[k - 2] in _三一名):
            屬[_單(S[k - 2])] = Fraction(S[k])
            用.append(k)
    if len(屬) < 1:
        return None
    項 = []
    for cl in 事:
        ns = [k for k in cl if C[k] == 碼數 and k not in 用]
        if not ns:
            continue
        if len(ns) != 1:
            return None
        k = ns[0]
        物 = [_單(S[x]) for x in cl if x > k and _單(S[x]) in 屬]
        if len(物) != 1 or not any((S[x] in ('riding', 'on', 'in', 'driving', 'pushing') for x in cl if x > k)):
            return None
        項.append((Fraction(S[k]), 物[0]))
    if not 項 or len(項) + len(用) != sum((1 for k in range(len(C)) if C[k] == 碼數)):
        return None
    v = sum((n * 屬[x] for n, x in 項))
    return _三二結果(v, ['短句：' + '；'.join((f'{x} 有 {a} {P}' for x, a in 屬.items())) + '｜' + '；'.join((f'{n} 個在 {x} 上' for n, x in 項)), '所求：Σ 件數 × 每件 ' + P + f" ＝ {' ＋ '.join((f'{n}×{屬[x]}' for n, x in 項))} ＝ {v}"])

def _三二百分反推(q):
    if not 開('三二百分反推'):
        return None
    m = re.search('(?i)\\b(?:the equivalent of )?(\\d+(?:\\.\\d+)?)\\s*(?:%|percent) of (?:her|his|their|the) (body weight|weight|salary|income|savings|height)\\b', q)
    if not m:
        return None
    nums = re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?(?![\\w.])', q)
    if len(nums) != 2:
        return None
    mq = re.search('(?i)\\b(?:is|was|are|equals) (\\d+(?:\\.\\d+)?) (pounds|kilograms|kg|dollars|liters|inches)\\b', q)
    if not mq:
        return None
    W = m.group(2).split()[-1]
    問 = re.split('[.?!]\\s', q.strip())[-1]
    if not (W == 'weight' and re.search('(?i)\\bhow much\\b.*\\bweigh\\b', 問) or re.search(f'(?i)\\bwhat is (?:her|his|their) {W}\\b', 問)):
        return None
    N, P = (Fraction(mq.group(1)), Fraction(m.group(1)))
    if P <= 0:
        return None
    v = N / (P / 100)
    return _三二結果(v, [f'短句：{m.group(0)} ＝ {N} {mq.group(2)}', f'所求：{W} ＝ {N} ÷ {P}% ＝ {v}'])

def _三二倍和齡(q):
    if not 開('三二倍和齡'):
        return None
    s = EJ.數字詞(q) if hasattr(EJ, '數字詞') else q
    m1 = re.search('(?i)\\b([A-Z][a-z]+) has (\\d+) (brothers|sisters|children|kids|cousins|friends|sons|daughters)\\b', s)
    m2 = re.search('(?i)\\b(?:her|his|their|the|these) (?:\\d+ )?(brothers|sisters|children|kids|cousins|friends|sons|daughters) (?:are|were) (?:all |each )?(\\d+) years? old\\b', s)
    m3 = re.search("(?i)\\b(?:is|was) (twice|thrice|\\d+ times) as old as the sum of (?:her|his|their|the) ((?:brother|sister|child|kid|cousin|friend|son|daughter)(?:s|ren)?)'?s? ages\\b", s)
    if not (m1 and m2 and m3) or _單(m1.group(3).lower()) != _單(m2.group(1).lower()):
        return None
    if _單(m3.group(2).lower()) != _單(m1.group(3).lower()):
        return None
    if len(re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?(?![\\w.])', s)) != 2 + (1 if m3.group(1)[0].isdigit() else 0):
        return None
    if not re.search(f'(?i)\\bhow old is {m1.group(1)}\\b', s):
        return None
    k = {'twice': 2, 'thrice': 3}.get(m3.group(1).lower()) or Fraction(m3.group(1).split()[0])
    N, A = (Fraction(m1.group(2)), Fraction(m2.group(2)))
    v = k * N * A
    return _三二結果(v, [f'短句：{m1.group(1)} 有 {N} 個 {m1.group(3)}，每個 {A} 歲；年齡和 ＝ {N}×{A} ＝ {N * A}', f'所求：{m1.group(1)} ＝ {k} × {N * A} ＝ {v}'])
_三二數RE = '(\\d+/\\d+|\\d+(?:\\.\\d+)?(?: \\d+/\\d+)?)'
_三二容器 = '(boxes|bags|packs|packages|cartons|crates|jars|baskets|bundles|groups|bunches|rows|teams|trays|tins|cases|sacks|bottles|pieces|strips|lengths|sections|segments|slices)'

def _三二分數(s):
    s = s.strip()
    if ' ' in s:
        a, b = s.split(' ', 1)
        return Fraction(a) + Fraction(b)
    return Fraction(s)

def _三二商餘(q):
    if not 開('三二商餘'):
        return None
    t = re.sub('\\s+', ' ', q).strip()
    句們 = 題文正規.切句(t, '舊')
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    問, 事 = (句們[-1], ' '.join(句們[:-1]))
    if re.findall('\\d', 問):
        return None
    if len(re.findall('\\d+/\\d+|\\d+(?:\\.\\d+)?', 事)) != 2:
        return None
    N = _三二數RE
    T, X, U = (None, None, None)
    m = re.search(f"(?i)\\b(?:has|had|have|bought|baked|made|collected|picked|got{('|owns|owned|gathered|keeps|kept' if _三四開('三四商餘說法') else '')}) {N} ([a-z]+)\\b", 事)
    if m and m.group(2).lower() not in ('meters', 'meter', 'feet', 'foot', 'inches', 'inch', 'yards', 'yard', 'cm', 'centimeters', 'kilograms', 'pounds'):
        T, X = (_三二分數(m.group(1)), _單(m.group(2).lower()))
    if T is None and _三三開('三三商餘說法'):
        m = re.search(f'(?i)\\bthere (?:are|were) {N} ([a-z]+)\\b', 事)
        if m and m.group(2).lower() not in ('meters', 'meter', 'feet', 'foot', 'inches', 'inch', 'yards', 'yard', 'cm', 'centimeters', 'kilograms', 'pounds'):
            T, X = (_三二分數(m.group(1)), _單(m.group(2).lower()))
    if T is None:
        m2 = re.search(f'(?i)\\b(?:a|an|the) ([a-z]+) (?:that |which )?(?:is|was) {N} ([a-z]+) long\\b', 事)
        if m2:
            X, T, U = (_單(m2.group(1).lower()), _三二分數(m2.group(2)), _單(m2.group(3).lower()))
        else:
            m3 = re.search(f'(?i)\\b(?:a|an) {N}-([a-z]+) ([a-z]+)\\b', 事)
            if m3:
                T, U, X = (_三二分數(m3.group(1)), _單(m3.group(2).lower()), _單(m3.group(3).lower()))
    if T is None or T <= 0:
        return None
    s, K, Cn = (None, None, None)
    m = re.search(f'(?i)\\binto {_三二容器} of {N}(?! ?[a-z]*/)(?: ([a-z]+))?\\b', 事)
    if not m and _三三開('三三商餘說法'):
        m = re.search(f'(?i)\\b(?:packed|put|placed|stored|sold|shipped) in {_三二容器} of {N}(?! ?[a-z]*/)(?: ([a-z]+))?\\b', 事)
    if m:
        Cn, s = (_單(m.group(1).lower()), _三二分數(m.group(2)))
        if m.group(3) and U and (_單(m.group(3).lower()) not in (U, 'each')):
            return None
    if s is None:
        m = re.search(f'(?i)\\beach ([a-z]+) (?:holds|contains|has|can hold|fits) {N}\\b', 事)
        if m:
            Cn, s = (_單(m.group(1).lower()), _三二分數(m.group(2)))
    if s is None:
        mp = re.search(f'(?i)\\binto {_三二容器} (?:that are|that is|which are|each) {N} ([a-z]+)(?: long)?\\b', 事)
        if mp:
            Cn, s = (_單(mp.group(1).lower()), _三二分數(mp.group(2)))
            if U and _單(mp.group(3).lower()) != U:
                return None
    if s is None and _三四開('三四商餘說法'):
        mp = re.search(f'(?i)\\b(?:into|onto|in|on) ([a-z]+s) (?:that|which) (?:can |could |will )?(?:hold|holds|fit|fits|take|takes) {N}(?: ([a-z]+))? each\\b', 事)
        if mp and (not mp.group(3) or _單(mp.group(3).lower()) in (X, U)):
            Cn, s = (_單(mp.group(1).lower()), _三二分數(mp.group(2)))
    if s is None and U and _三三開('三三商餘說法'):
        mp = re.search(f'(?i)\\beach (piece|strip|length|section|segment|slice|part) (?:is|will be|should be|must be|has to be) {N} ([a-z]+)(?: long)?\\b', 事)
        if mp and _單(mp.group(3).lower()) == U:
            Cn, s = (_單(mp.group(1).lower()), _三二分數(mp.group(2)))
    mk = re.search(f'(?i)\\b(?:cut|divided|split|shared) (?:it |them )?(?:equally |evenly )?into {N} (?:equal |same-size )?([a-z]+)\\b', 事)
    if not mk and _三三開('三三商餘說法'):
        mk = re.search(f'(?i)\\b(?:cuts|divides|splits|shares) (?:it |them )?(?:equally |evenly )?into {N} (?:equal |same-size )?([a-z]+)\\b', 事) or re.search(f'(?i)\\b(?:shares|shared|divides|divided|splits|split) (?:it |them )?(?:equally|evenly) (?:among|between) {N} ([a-z]+)\\b', 事)
    if mk and s is None:
        K, Cn = (_三二分數(mk.group(1)), _單(mk.group(2).lower()))
    if (s is None) == (K is None):
        return None
    ql = 問.lower()
    if K is not None:
        if not re.search(f'\\bhow (?:long|much [a-z]+) (?:is|was|will be) each {Cn}\\b|\\bhow long is each\\b|\\blength of each\\b', ql):
            mg = _三三開('三三商餘說法') and re.search(f'\\bhow much ([a-z]+) (?:does|will|did|would|can) each {Cn} (?:get|receive|have)\\b', ql)
            if not mg or _單(mg.group(1)) not in (X, U):
                return None
        v = T / K
        return _三二結果(v, [f"短句：總量 {T}{(' ' + U if U else '')}；平分 {K} 份（{Cn}）", f'所求：每份 ＝ {T} ÷ {K} ＝ {v}'])
    if s <= 0:
        return None
    商 = T // s
    if re.search('\\b(?:left|left over|leftover|remain|remaining|remains)\\b', ql):
        mq = re.search('\\bhow (?:many|much) ([a-z]+)', ql)
        if not mq or _單(mq.group(1)) not in (X, U):
            return None
        if not re.search('\\b(?:full|as many|as possible|as they can|as she can|as he can|complete)\\b', ql):
            return None
        v = T - 商 * s
        步 = f'所求：剩 ＝ {T} − ⌊{T} ÷ {s}⌋ × {s} ＝ {T} − {商}×{s} ＝ {v}'
    elif _三四開('三四商餘說法') and re.search("\\b(?:cannot|can't|can not|won't|will not|do not|don't|does not|doesn't) fit (?:on|in|into) (?:a |any )?(?:full|complete) ", ql):
        mq = re.search('\\bhow (?:many|much) ([a-z]+)', ql)
        if not mq or _單(mq.group(1)) not in (X, U):
            return None
        v = T - 商 * s
        步 = f'所求：放不進整頁的 ＝ {T} − ⌊{T} ÷ {s}⌋ × {s} ＝ {v}'
    else:
        mq = re.search('\\bhow many (?:full |complete |whole )?([a-z]+)', ql)
        if not mq or _單(mq.group(1)) != Cn:
            return None
        if re.search('\\bneed|needed|required|to (?:pack|hold|store|fit) all\\b', ql):
            v = -(-T // s)
            步 = f'所求：需要 ⌈{T} ÷ {s}⌉ ＝ {v}'
        elif re.search('\\b(?:full|complete|whole)\\b|\\bcan (?:he|she|they|it|you|[a-z]+) (?:fill|cut|make|get)\\b', ql):
            v = 商
            步 = f'所求：整件 ⌊{T} ÷ {s}⌋ ＝ {v}'
        else:
            return None
    return _三二結果(v, [f'短句：總量 {T} {U or X}；每 {Cn} {s}', 步])
_三二人詞 = {'people', 'person', 'persons', 'member', 'members', 'kid', 'kids', 'child', 'children', 'friend', 'friends', 'guest', 'guests', 'student', 'students'}

def _三二均分鏈(q):
    if not 開('三二均分鏈'):
        return None
    R = 轉碼題(q)
    切 = _三二切(R)
    if not 切:
        return None
    事, 問 = 切
    C, S = (R.碼, R.槽)
    if len(_三一人們(R)) > 1:
        return None
    全事 = [k for cl in 事 for k in cl]
    數們 = [k for k in 全事 if C[k] == 碼數]
    if len(數們) != 4 or any((C[k] == 碼數 for k in 問)):
        return None
    率 = {}
    for k in 數們:
        if k >= 3 and C[k - 1] in (碼持, 碼有) and (C[k - 2] in _三一名) and (C[k - 3] == 碼每):
            h, _, _, of = _三二名(R, k)
            if h:
                率[_單(S[k - 2])] = (Fraction(S[k]), of or h, k)
    if len(率) != 2:
        return None
    內 = [c for c, (_, x, _) in 率.items() if x in 率]
    if len(內) != 1:
        return None
    c1 = 內[0]
    r1, X, k1 = 率[c1]
    r2, Y, k2 = 率[X]
    其他 = [k for k in 數們 if k not in (k1, k2)]
    件 = [k for k in 其他 if _三二名(R, k)[0] == c1]
    人 = [k for k in 其他 if any((S[x] in _三二人詞 for x in range(k + 1, min(k + 3, len(C))) if R.句[x] == R.句[k]))]
    if len(件) != 1 or len(人) != 1:
        return None
    問詞 = [S[k] for k in 問]
    Xq, _ = _三一問頭(R, 問)
    if not Xq or (_單(Xq[-1]) not in (Y, _單(Y)) and Y not in [_單(w) for w in Xq]):
        return None
    if not (any((C[問[t]] == 碼每 and t + 1 < len(問) for t in range(len(問)))) and ('same' in 問詞 or 'equally' in 問詞 or 'evenly' in 問詞)):
        return None
    N, P = (Fraction(S[件[0]]), Fraction(S[人[0]]))
    總X = r1 * N
    if P <= 0 or 總X % P:
        return None
    v = 總X / P * r2
    通 = []
    名 = [S[k] for k in range(len(C)) if 是人碼(C[k])]
    if 名 and any((C[k] == 碼冠 and (S[k] == 'his' and 名[0] in _女名 or (S[k] == 'her' and 名[0] in _男名)) for k in 全事)):
        通 = ['【通報：性別不符】his／her 和唯一的人名性別對不上，照 往段首找只有 1 個候選 → 綁定']
    return _三二結果(v, [f'短句：{X} ＝ 每 {c1} {r1} × {N} {c1} ＝ {總X}；平分給 {P} 人 → 每人 {總X / P}；每 {X} {r2} {Y}（碼 {R.段(0, -1).顯()}）'] + 通 + [f'所求：（碼 {R.段(-1).顯()}）每人 {Y} ＝ {總X} ÷ {P} × {r2} ＝ {v}'])
_三三到詞 = {'arrived', 'arrive', 'arrives', 'arriving', 'landed', 'land', 'lands', 'landing', 'got', 'get', 'gets', 'went', 'go', 'goes', 'flew', 'fly', 'traveled', 'travelled', 'travel', 'moved', 'down', 'returned', 'trip', 'vacation', 'holiday'}

def _三三名(R, k):
    C, S = (R.碼, R.槽)
    名, j = ([], k + 1)
    while j < len(C) and C[j] in (碼物, 碼單位, 碼地) and (R.句[j] == R.句[k]):
        名.append(S[j])
        j += 1
    return (名, j)

def _三三開(名):
    return os.environ.get('英文讀解_三三無') != '1' and 開(名)

def _三三基(q):
    R = 轉碼題(q)
    切 = _三二切(R)
    if not 切:
        return None
    事, 問 = 切
    全事 = [k for cl in 事 for k in cl]
    return (R, 事, 問, [k for k in 全事 if R.碼[k] == 碼數])

def _三三率和(q):
    if not _三三開('三三率和'):
        return None
    b = _三三基(q)
    if not b:
        return None
    R, 事, 問, 數們 = b
    C, S = (R.碼, R.槽)
    對, 用 = ([], set())
    for k in 數們:
        名, j = _三三名(R, k)
        if 名 and j + 2 < len(C) and (S[j] == 'in') and (C[j + 1] == 碼數) and (C[j + 2] == 碼時間) and (k not in 用):
            對.append((Fraction(S[k]), _單(名[-1]), Fraction(S[j + 1]), _單(S[j + 2])))
            用 |= {k, j + 1}
    if len(對) < 2 or 用 != set(數們) or len({x for _, x, _, _ in 對}) != 1 or (len({u for _, _, _, u in 對}) != 1):
        return None
    if len({next((i for i, cl in enumerate(事) if k in cl)) for k in 數們 if k in 用}) < len(對):
        return None
    if not _三二乾淨(R, [k for cl in 事 for k in cl]):
        return None
    Q = [S[k] for k in 問]
    QC = [C[k] for k in 問]
    if any((C[k] == 碼數 and Fraction(S[k]) != len(對) for k in 問)):
        return None
    u = 對[0][3]
    末句 = max(R.句)
    if 總 not in QC and (not any((C[k] == 總 and R.句[k] == 末句 for k in range(len(C))))):
        return None
    一 = any((問[i] + 1 < len(C) and S[問[i]] in ('one', 'single', 'a', 'an') and (_單(S[問[i] + 1]) == u) for i in range(len(問)))) or any((QC[i] == 碼每 and i + 1 < len(問) and (_單(Q[i + 1]) == u) for i in range(len(問))))
    if not 一 or any((w in ('long', 'longer', 'more', 'less', 'faster', 'slower') for w in Q)):
        return None
    v = sum((n / t for n, _, t, _ in 對))
    return _三二結果(v, [f'短句：' + '；'.join((f'{n} {x} in {t} {u}' for n, x, t, _ in 對)) + f'（碼 {R.顯()}）', f'所求：每 1 {u} 合計 ＝ ' + ' + '.join((f'{n}÷{t}' for n, _, t, _ in 對)) + f' ＝ {v}'])
_三三星期 = {'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'}

def _三三各天加總(q):
    if not _三三開('三三各天加總'):
        return None
    b = _三三基(q)
    if not b:
        return None
    R, 事, 問, 數們 = b
    C, S = (R.碼, R.槽)
    if len(數們) < 2 or not _三二乾淨(R, [k for cl in 事 for k in cl] + 問):
        return None
    天 = []
    for k in 數們:
        cl = next((cl for cl in 事 if k in cl))
        if sum((C[x] == 碼數 for x in cl)) != 1:
            return None
        d = [S[x] for x in cl if C[x] == 碼時間 and S[x] in _三三星期 and (x > 0) and (S[x - 1] == 'on')]
        if len(d) != 1:
            return None
        天.append(d[0])
    if len(set(天)) != len(天):
        return None
    qn = [k for k in 問 if C[k] == 碼數]
    if len(問) < 2 or C[問[1]] != 碼量問 or len(qn) != 1 or (Fraction(S[qn[0]]) != len(數們)):
        return None
    k = qn[0]
    天名 = ('days', 'nights') if _三八開('三八各天夜') else ('days',)
    if not (k + 1 < len(C) and S[k + 1] in 天名 and (S[k - 1] in ('within', 'in', 'over', 'during', 'those', 'these', 'the'))):
        return None
    v = sum((Fraction(S[k]) for k in 數們))
    return _三二結果(v, [f'短句：' + '；'.join((f'{d}：{S[k]}' for d, k in zip(天, 數們))) + f'（碼 {R.顯()}）', f"所求：{len(數們)} 天合計 ＝ {' + '.join((S[k] for k in 數們))} ＝ {v}"])

def _三三每件坐(q):
    if not _三三開('三三每件坐'):
        return None
    b = _三三基(q)
    if not b:
        return None
    R, 事, 問, 數們 = b
    C, S = (R.碼, R.槽)
    if len(數們) != 2 or any((C[k] == 碼數 for k in 問)):
        return None
    if not _三二乾淨(R, [k for cl in 事 for k in cl], 放=(碼每,)) or not _三二乾淨(R, 問):
        return None
    甲 = [cl for cl in 事 if any((C[x] == 碼每 for x in cl))]
    if len(甲) != 1:
        return None
    甲 = 甲[0]
    ke = next((x for x in 甲 if C[x] == 碼每))
    j = ke + 1
    while j < len(C) and (S[j] == 'of' or C[j] == 碼冠):
        j += 1
    if j >= len(C) or C[j] not in (碼物, 碼地) or R.句[j] != R.句[ke]:
        return None
    if j + 1 < len(C) and C[j + 1] in (碼物, 碼地) and (R.句[j + 1] == R.句[j]):
        return None
    Cn = _單(S[j])
    n位 = [k for k in 數們 if k in 甲]
    m位 = [k for k in 數們 if k not in 甲]
    if len(n位) != 1 or len(m位) != 1:
        return None
    X名, _ = _三三名(R, n位[0])
    C名, _ = _三三名(R, m位[0])
    if not X名 or not C名 or _單(C名[-1]) != Cn or (_單(X名[-1]) == Cn):
        return None
    if any((C[x] == 碼每 for cl in 事 if m位[0] in cl for x in cl)):
        return None
    if len(問) < 3 or C[問[1]] != 碼量問:
        return None
    Q名 = []
    for k in 問[2:]:
        if C[k] not in (碼物, 碼地, 碼單位):
            break
        Q名.append(S[k])
    if not Q名 or _單(Q名[-1]) != _單(X名[-1]):
        return None
    n, m = (Fraction(S[n位[0]]), Fraction(S[m位[0]]))
    v = n * m
    return _三二結果(v, [f'短句：每 {Cn} {n} {X名[-1]}；{m} {C名[-1]}（碼 {R.顯()}）', f'所求：{n} × {m} ＝ {v}'])

def _三三總扣份(q):
    if not _三三開('三三總扣份'):
        return None
    b = _三三基(q)
    if not b:
        return None
    R, 事, 問, 數們 = b
    C, S = (R.碼, R.槽)
    人 = _三一人們(R)
    if len(人) != 2 or len(數們) != 2 or any((C[k] == 碼數 for k in 問)) or (總 in [C[k] for k in 問]):
        return None
    if not _三二乾淨(R, [k for cl in 事 for k in cl] + 問):
        return None
    T, P, A = (None, None, None)
    for k in 數們:
        cl = next((cl for cl in 事 if k in cl))
        cs = {C[x] for x in cl}
        if 總 in cs or 碼群 in cs:
            if T is not None or any((是人碼(c) for c in cs)):
                return None
            T = k
        else:
            a = {c for c in cs if 是人碼(c)}
            if len(a) != 1 or P is not None:
                return None
            P, A = (k, a.pop())
    if T is None or P is None:
        return None
    uT, _ = _三三名(R, T)
    uP, _ = _三三名(R, P)
    if not uT or not uP or _單(uT[0]) != _單(uP[0]):
        return None
    qp = {C[k] for k in 問 if 是人碼(C[k])}
    if qp != 人 - {A}:
        return None
    v = Fraction(S[T]) - Fraction(S[P])
    if v < 0:
        return None
    return _三二結果(v, [f'短句：兩人合計 {S[T]} {uT[0]}；其中一人 {S[P]} {uP[0]}（碼 {R.顯()}）', f'所求：另一人 ＝ {S[T]} − {S[P]} ＝ {v}'])

def _三三件屬乘(q):
    if not _三三開('三三件屬乘'):
        return None
    b = _三三基(q)
    if not b or '$' not in q:
        return None
    R, 事, 問, 數們 = b
    C, S = (R.碼, R.槽)
    if any((C[k] == 碼數 for k in 問)):
        return None
    組, 用 = ([], set())
    for k in 數們:
        名, j = _三三名(R, k)
        if k in 用 or not 名 or (not (j + 2 < len(C) and S[j] == 'with' and (C[j + 1] == 碼數))):
            continue
        名2, _ = _三三名(R, j + 1)
        if not 名2:
            continue
        組.append((Fraction(S[k]), _單(名[-1]), Fraction(S[j + 1]), _單(名2[-1])))
        用 |= {k, j + 1}
    if len(組) < 2 or len({c for _, c, _, _ in 組}) != 1 or len({p for _, _, _, p in 組}) != 1:
        return None
    P = 組[0][3]
    剩數 = [k for k in 數們 if k not in 用]
    if len(剩數) != 1:
        return None
    kp = 剩數[0]
    j = kp + 1
    while j < len(C) and R.句[j] == R.句[kp] and (C[j] in (碼介,)):
        j += 1
    if not (j + 1 < len(C) and C[j] == 碼每 and (_單(S[j + 1]) == P)):
        return None
    if not _三二乾淨(R, [k for cl in 事 for k in cl], 放=(碼每, 碼需)):
        return None
    Q = [S[k] for k in 問]
    if not (總 in [C[k] for k in 問] and any((w in ('cost', 'charge', 'price', 'amount') for w in Q)) or ('much' in Q and 'pay' in Q)):
        return None
    件 = sum((n * m for n, _, m, _ in 組))
    p = Fraction(S[kp])
    v = 件 * p
    return _三二結果(v, [f'短句：' + '；'.join((f'{n} {c} × {m} {P}' for n, c, m, _ in 組)) + f'；每 {P} ${p}（碼 {R.顯()}）', f'所求：{P} 數 ＝ {件}；總價 ＝ {件} × {p} ＝ {v}'])

def _三三每件合計(q):
    if not _三三開('三三每件合計'):
        return None
    b = _三三基(q)
    if not b:
        return None
    R, 事, 問, 數們 = b
    C, S = (R.碼, R.槽)
    if len(數們) < 3 or any((C[k] == 碼數 for k in 問)) or 比than in C or (len(_三一人們(R)) > 1):
        return None
    率 = [k for k in 數們 if k >= 3 and C[k - 1] in (碼持, 碼有) and (C[k - 3] == 碼每)]
    if len(率) != 1:
        return None
    kr = 率[0]
    Cn = _單(S[kr - 2])
    X名, _ = _三三名(R, kr)
    if not X名:
        return None
    件 = []
    for k in 數們:
        if k == kr:
            continue
        j = k + 1
        if j < len(C) and C[j] == 比多:
            j += 1
        if not (j < len(C) and C[j] in (碼物, 碼地) and (_單(S[j]) == Cn)):
            return None
        件.append(Fraction(S[k]))
    if not _三二乾淨(R, [k for cl in 事 for k in cl], 放=(碼每, 比多)) or not _三二乾淨(R, 問):
        return None
    if len(問) < 3 or C[問[1]] != 碼量問 or _單(S[問[2]]) != _單(X名[-1]) or (總 not in [C[k] for k in 問]):
        return None
    r = Fraction(S[kr])
    v = sum(件) * r
    return _三二結果(v, [f"短句：{' ＋ '.join((str(x) for x in 件))} {Cn}；每 {Cn} {r} {X名[-1]}（碼 {R.顯()}）", f"所求：({' + '.join((str(x) for x in 件))}) × {r} ＝ {v}"])
_三三換 = {('yard', 'foot'): 3, ('foot', 'inch'): 12, ('yard', 'inch'): 36, ('meter', 'centimeter'): 100, ('kilometer', 'meter'): 1000, ('cup', 'tablespoon'): 16, ('tablespoon', 'teaspoon'): 3, ('gallon', 'quart'): 4, ('quart', 'pint'): 2, ('pound', 'ounce'): 16, ('hour', 'minute'): 60, ('minute', 'second'): 60, ('dozen', 'piece'): 12}

def _三三單位(w):
    w = _單(w)
    return {'feet': 'foot', 'inches': 'inch', 'ft': 'foot', 'yd': 'yard'}.get(w, w)

def _三三缺量換單位(q):
    if not _三三開('三三缺量換單位'):
        return None
    t = re.sub('\\s+', ' ', q).strip()
    m1 = re.search('(?i)\\b(?:one|each|a|every|1) ([a-z]+(?: of [a-z]+)?) (?:requires|needs|takes|uses) (\\d+(?:\\.\\d+)?) ([a-z]+) of ([a-z]+)\\b', t)
    m2 = re.search('(?i)\\b(?:needs|wants|has|plans) to (?:make|sew|build|bake) (\\d+) ([a-z]+(?: of [a-z]+)?)\\b', t)
    m3 = re.search('(?i)\\b(?:has|had|bought|owns) (\\d+(?:\\.\\d+)?) ([a-z]+) of ([a-z]+)\\b', t)
    mq = re.search('(?i)\\bhow many ([a-z]+) of ([a-z]+) (?:does|do|will) [A-Za-z]+ (?:still )?need\\b', t)
    if not (m1 and m2 and m3 and mq) or len(re.findall('\\d+(?:\\.\\d+)?', t)) != 3 or 'still' not in t.lower():
        return None
    if _單(m1.group(1).split()[-1]) != _單(m2.group(2).split()[-1]) or {_單(m1.group(4)), _單(m3.group(3)), _單(mq.group(2))} != {_單(m1.group(4))}:
        return None
    U1, U2, UQ = (_三三單位(m1.group(3)), _三三單位(m3.group(2)), _三三單位(mq.group(1)))
    if UQ != U1:
        return None
    k = Fraction(1) if U2 == U1 else Fraction(_三三換.get((U2, U1), 0))
    if not k:
        return None
    r, n, h = (Fraction(m1.group(2)), Fraction(m2.group(1)), Fraction(m3.group(1)))
    v = r * n - h * k
    if v < 0:
        return None
    return _三二結果(v, [f'短句：每件 {r} {U1}；要 {n} 件；已有 {h} {U2}＝{h * k} {U1}（1 {U2}＝{k} {U1}）', f'所求：還要 ＝ {r}×{n} − {h * k} ＝ {v}'])
_三三份詞 = {'half': 2, 'halves': 2, 'thirds': 3, 'fourths': 4, 'quarters': 4, 'fifths': 5, 'sixths': 6, 'eighths': 8, 'tenths': 10}

def _三三連切(q):
    if not _三三開('三三連切'):
        return None
    t = re.sub('\\s+', ' ', q).strip()
    句們 = 題文正規.切句(t, '舊')
    if not 句們[-1].endswith('?') or not re.search('(?i)\\bhow long is (?:it|each piece|the piece|that piece)\\b', 句們[-1]):
        return None
    m0 = re.search('(?i)\\bhas (\\d+(?:\\.\\d+)?) ([a-z]+) of ([a-z]+)\\b', t)
    if not m0 or len(re.findall('\\d+(?:\\.\\d+)?', t)) != 1 + len(re.findall('(?i)into (\\d+) (?:equal )?pieces', t)):
        return None
    除 = []
    for m in re.finditer('(?i)\\bcuts? (?:the [a-z]+|it|them|one of [a-z ]+?) (?:in half|into (halves|thirds|fourths|quarters|fifths|sixths|eighths|tenths)|into (\\d+) (?:equal )?pieces)', t):
        除.append(Fraction(_三三份詞[m.group(1).lower()]) if m.group(1) else Fraction(m.group(2)) if m.group(2) else Fraction(2))
    if len(除) < 2 or re.search('(?i)\\b(?:together|total|all the pieces|how many)\\b', 句們[-1]):
        return None
    v = Fraction(m0.group(1))
    for d in 除:
        v /= d
    return _三二結果(v, [f'短句：起始 {m0.group(1)} {m0.group(2)}；依序切 ' + '、'.join((f'÷{d}' for d in 除)), f'所求：最後一段 ＝ {m0.group(1)} ÷ ' + ' ÷ '.join((str(d) for d in 除)) + f' ＝ {v}'])
_三三大人 = {'mom', 'dad', 'mother', 'father', 'grandma', 'grandpa', 'grandmother', 'grandfather', 'aunt', 'uncle'}
_三三小孩 = {'little sister', 'little sisters', 'little brother', 'little brothers', 'younger sister', 'younger sisters', 'younger brother', 'younger brothers', 'kid', 'kids', 'child', 'children', 'son', 'sons', 'daughter', 'daughters'}

def _三三票價人(q):
    if not _三三開('三三票價人'):
        return None
    t = re.sub('\\s+', ' ', q).strip()
    m = re.search('(?i)\\$(\\d+(?:\\.\\d+)?) for (?:each )?adults?,? and \\$(\\d+(?:\\.\\d+)?) for (?:each )?(?:children|child|kids?)\\b', t)
    if not m or not re.search('(?i)\\bhow much\\b.*\\btotal\\b|\\btotal cost\\b', t):
        return None
    mc = re.search('(?i)\\b(?:her|his|their) ((?:[a-z]+(?: [a-z]+)?, )+(?:and )?[a-z ]+?) (?:come|came|go|went|attend|attended)\\b', t)
    if not mc:
        return None
    大, 小 = (0, 0)
    for p in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+', mc.group(1).lower()):
        p = p.strip()
        n = 1
        mn = re.match('(one|two|three|four|five|six|seven|eight|nine|ten|\\d+) (.+)', p)
        if mn:
            n = int(mn.group(1)) if mn.group(1).isdigit() else ['one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'].index(mn.group(1)) + 1
            p = mn.group(2)
        if p in _三三大人:
            大 += n
        elif p in _三三小孩:
            小 += n
        else:
            return None
    if not 大 and (not 小):
        return None
    a, c = (Fraction(m.group(1)), Fraction(m.group(2)))
    v = 大 * a + 小 * c
    return _三二結果(v, [f'短句：大人 {大}（{a}）、小孩 {小}（{c}）：{mc.group(1)}', f'所求：{大}×{a} ＋ {小}×{c} ＝ {v}'])

def _三三動詞(w):
    wl = w.lower()
    if wl in ('is', 'are', 'was', 'were', 'has', 'have', 'had') or wl in _不規則過去:
        return True
    詞表 = _碼表()[0]
    c = 詞表.get(wl)
    if c is not None and (200 <= c < 300 or c in (碼有, 碼持)):
        return True
    if re.fullmatch('[a-z]+(?:es|s|ed)', wl) and len(wl) > 3:
        try:
            base = _lem(wl)
            return base != wl and bool(_WN.synsets(base, pos='v'))
        except Exception:
            return False
    return False

def _三三前端切(q):
    t = re.sub('\\s+', ' ', q).strip()
    句們 = 題文正規.切句(t, '舊')
    out = []
    for i, s in enumerate(句們):
        s = re.sub('^Then,? ([a-z])', lambda m: m.group(1).upper(), s)
        s = re.sub('\\bfor the next (\\d+)', 'for \\1', s)
        if i < len(句們) - 1 or not s.endswith('?'):
            m = re.match('^(?:(?:At|On|In|After|Before|During) [^,]+, )?((?:[Tt]he|[Aa]|[Aa]n) (?:[a-z]+ ){0,2}?[a-z]+(?= [a-z]+(?:s|ed)\\b)|[Hh]e|[Ss]he|[Tt]hey|[Ii]t|[A-Z][a-z]+(?: [A-Z][a-z]+)?) ', s)
            ma = re.search(',? and (?:then )?([a-z]+) (?=the |a |an |his |her |their |\\d)', s)
            if m and ma and (ma.start() > m.end()) and _三三動詞(ma.group(1)) and (not re.match('(?:split|share|divide)s?$|(?:shared|divided)$', ma.group(1))) and re.search('\\d|\\bthe (?:remaining|rest|leftover)\\b', s[ma.end():] + ' ' + s[:ma.start()]):
                主 = m.group(1)
                if 主.split()[0].lower() in ('a', 'an') and ' ' not in 主:
                    out.append(s)
                    continue
                if 主.split()[0].lower() in ('a', 'an'):
                    主 = 'The ' + 主.split(' ', 1)[1]
                前 = s[:ma.start()].rstrip(',') + '.'
                後 = 主[0].upper() + 主[1:] + ' ' + s[ma.start() + len(ma.group(0)) - len(ma.group(1)) - 1:].lstrip()
                out += [前, 後]
                continue
        out.append(s)
    return ' '.join(out)
_三三數詞 = '(\\d+(?:\\.\\d+)?)'

def _三三剩餘鏈(q):
    if not _三三開('三三剩餘鏈'):
        return None
    t = _三三前端切(q)
    句們 = 題文正規.切句(t, '舊')
    問, 事 = (句們[-1], 句們[:-1])
    if not 問.endswith('?') or len(事) < 2 or re.search('\\d', 問):
        return None
    N = _三三數詞
    存 = 錢 = None
    X = None
    成本 = 收 = Fraction(0)
    放 = 袋數 = None
    容器 = None
    用數 = 0
    for s in 事:
        sl = s.lower()
        n數 = len(re.findall('\\d+(?:\\.\\d+)?', s))
        m = re.search(f'\\b(?:works?|worked) .*?\\bfor {N} hours? (?:a|per|each) day,? {N} days? (?:a|per|each) week\\b', sl)
        if m and 錢 is None:
            錢 = ('時', Fraction(m.group(1)) * Fraction(m.group(2)))
            用數 += 2
            continue
        m = re.search(f'\\bearns? \\$?{N} (?:dollars? )?(?:per|an|a|each) hour\\b', sl)
        if m and 錢 and (錢[0] == '時'):
            錢 = ('錢', 錢[1] * Fraction(m.group(1)))
            用數 += 1
            continue
        m = re.search(f'\\bspends? \\$?{N}(?: dollars?)? on [a-z ]+?(?: to (?:make|bake) {N} ([a-z]+))?$', sl.rstrip('.'))
        if m:
            if m.group(2):
                if 存 is not None:
                    return None
                存, X = (Fraction(m.group(2)), _單(m.group(3)))
                成本 += Fraction(m.group(1))
                用數 += 2
            elif 錢 and 錢[0] == '錢':
                錢 = ('錢', 錢[1] - Fraction(m.group(1)))
                用數 += 1
            else:
                return None
            continue
        m = re.search(f'\\b(?:orders?|ordered|buys?|bought|has|had|gets?|got) {N} (boxes|bags|packs|crates|cartons|cases) of ([a-z]+)$', sl.rstrip('.'))
        if m and 存 is None:
            容器 = (Fraction(m.group(1)), _單(m.group(2)), _單(m.group(3)))
            用數 += 1
            continue
        m = re.search(f'^each ([a-z]+) (?:contains|holds|has) {N} ([a-z]+)$', sl.rstrip('.'))
        if m and 容器 and (_單(m.group(1)) == 容器[1]) and (_單(m.group(3)) == 容器[2]):
            存, X = (容器[0] * Fraction(m.group(2)), 容器[2])
            用數 += 1
            continue
        m = re.search(f'\\b(?:harvests?|harvested|picks?|picked|bakes?|baked|makes?|made|collects?|collected|has|had) {N} ([a-z]+)$', sl.rstrip('.'))
        if m and 存 is None:
            存, X = (Fraction(m.group(1)), _單(m.group(2)))
            用數 += 1
            continue
        if 存 is not None:
            m = re.search(f'\\bgives? {N} ([a-z]+) to each of the {N} [a-z]+$', sl.rstrip('.'))
            if m and _單(m.group(2)) == X:
                存 -= Fraction(m.group(1)) * Fraction(m.group(3))
                用數 += 2
                continue
            m = re.search(f'\\bsells? {N} ([a-z]+) (?:at|for) \\$?{N}(?: dollars?)? each$', sl.rstrip('.'))
            if m and _單(m.group(2)) == X:
                存 -= Fraction(m.group(1))
                收 += Fraction(m.group(1)) * Fraction(m.group(3))
                用數 += 2
                continue
            m = re.search(f'\\b(?:keeps?|kept|eats?|ate|uses?|used|gives? away|gave away) {N} ([a-z]+)\\b', sl)
            if m and _單(m.group(2)) == X and (n數 == 1):
                存 -= Fraction(m.group(1))
                用數 += 1
                continue
            m = re.search(f'\\b(?:packs?|puts?|places?) the (?:remaining|leftover|rest of the) ([a-z]+) into ([a-z]+) of {N}$', sl.rstrip('.'))
            if m and _單(m.group(1)) == X and (存 > 0):
                k = Fraction(m.group(3))
                if (存 / k).denominator != 1:
                    return None
                袋數, 容器 = (存 / k, _單(m.group(2)))
                存 = Fraction(0)
                用數 += 1
                continue
            m = re.search(f'\\bsells? each ([a-z]+) for \\$?{N}(?: dollars?)?$', sl.rstrip('.'))
            if m and 袋數 is not None and (_單(m.group(1)) == 容器):
                收 += 袋數 * Fraction(m.group(2))
                用數 += 1
                continue
            m = re.search(f'\\bsells? the remaining ([a-z]+) (?:at|for) \\$?{N}(?: dollars?)? each$', sl.rstrip('.'))
            if m and _單(m.group(1)) == X and (存 > 0):
                收 += 存 * Fraction(m.group(2))
                存 = Fraction(0)
                用數 += 1
                continue
            m = re.search('\\bputs? the (?:leftover|remaining|rest of the) ([a-z]+) (?:in|into) (?:the |a |an |his |her |their )?([a-z ]+)$', sl.rstrip('.'))
            if m and _單(m.group(1)) == X and (n數 == 0):
                放 = (存, m.group(2).strip())
                continue
        if 錢 and 錢[0] == '錢':
            m = re.search('\\bputs? the (?:rest|remainder) of (?:his|her|their) (?:earnings|money|pay|salary) (?:in|into) (?:the |a |his |her |their )?([a-z ]+)$', sl.rstrip('.'))
            if m and n數 == 0:
                放 = (錢[1], m.group(1).strip())
                continue
        return None
    if 用數 != len(re.findall('\\d+(?:\\.\\d+)?', ' '.join(事))):
        return None
    ql = 問.lower()
    if 放 is not None and re.search('\\bhow (?:many|much)(?: [a-z]+)? (?:go|goes|went|does [a-z ]+ put|did [a-z ]+ put|are put|is put) (?:in|into) (?:the |a |his |her |their )?' + re.escape(放[1]), ql):
        v, 說 = (放[0], f'放進 {放[1]} 的剩下量')
    elif 收 and re.search('\\bhow much money does [a-z ]+ make from selling\\b', ql) and (not 成本):
        v, 說 = (收, '賣得的錢')
    elif 收 and 成本 and re.search('\\b(?:total )?profit\\b', ql):
        v, 說 = (收 - 成本, '利潤＝收入 − 成本')
    else:
        return None
    if v < 0:
        return None
    return _三二結果(v, [f'短句：（前端切）{t[:200]}', f'所求：{說} ＝ {v}（收入 {收}、成本 {成本}）'])
_三三分數詞 = {'half': Fraction(1, 2), 'one-half': Fraction(1, 2), 'a half': Fraction(1, 2), 'one-third': Fraction(1, 3), 'a third': Fraction(1, 3), 'two-thirds': Fraction(2, 3), 'one-fourth': Fraction(1, 4), 'a quarter': Fraction(1, 4), 'one-quarter': Fraction(1, 4), 'a fourth': Fraction(1, 4), 'three-fourths': Fraction(3, 4), 'three-quarters': Fraction(3, 4), 'one-fifth': Fraction(1, 5), 'two-fifths': Fraction(2, 5), 'one-sixth': Fraction(1, 6), 'one-eighth': Fraction(1, 8), 'one-tenth': Fraction(1, 10)}
_連續長度單 = {'mm': 'millimeter', 'millimeter': 'millimeter', 'millimeters': 'millimeter', 'cm': 'centimeter', 'centimeter': 'centimeter', 'centimeters': 'centimeter', 'm': 'meter', 'meter': 'meter', 'meters': 'meter', 'inch': 'inch', 'inches': 'inch', 'foot': 'foot', 'feet': 'foot'}
_長度數 = '\\d+(?:\\.\\d+)?'
_長度起點 = re.compile(f'(?:an?|the) (?P<物>[a-z]+) (?:is|was) (?P<量>{_長度數}) (?P<單>[a-z]+) long\\.', re.I)
_長度定量移除 = re.compile(f'(?P<量>{_長度數}) (?P<單>[a-z]+) (?:are|is|were|was) (?:given away|cut off|removed|used up)', re.I)
_長度輸出精確 = re.compile('(?:give|state|report) (?:the|your) (?:exact )?(?:result|answer|value) without rounding\\.', re.I)

def _長度分量開():
    import 引擎請求開關
    return 引擎請求開關.取('英文讀解_三三連續分量') not in (False, '0', 'false')

def _長度分量扣除(q):
    from 分層.底層 import 世界
    句們 = 題文正規.切句(q, '舊')
    if len(句們) < 3:
        return None
    起點 = _長度起點.fullmatch(句們[0])
    if not 起點:
        return None
    物 = 起點['物'].lower()
    單 = _連續長度單.get(起點['單'].lower())
    if 單 is None:
        return None
    問位 = len(句們) - (2 if _長度輸出精確.fullmatch(句們[-1]) else 1)
    問 = re.fullmatch(f'(?:what is the (?:exact )?length,? in (?P<單>[a-z]+),? of the remaining {物}|how many (?P<另單>[a-z]+) of (?:the )?{物} (?:remain|are left))\\?', 句們[問位], re.I)
    if not 問 or _連續長度單.get((問['單'] or 問['另單']).lower()) != 單:
        return None
    分詞 = '|'.join((re.escape(f) for f in _三三分數詞))
    分數移除 = re.compile(f"(?P<分>{_長度數}\\s*(?:%|percent)|\\d+/\\d+|{分詞}) of (?P<基>what remains|what remained|what (?:is|was) left|the remaining {物}|(?:its|the {物}'s) original length) (?:is|was) (?:given away|cut off|removed|used(?: up| for (?:an? )?[a-z]+(?: [a-z]+)?)?)", re.I)
    事件 = []
    句址 = [q.find(句們[0])]
    if 句址[0] < 0:
        return None
    for 前, 句 in zip(句們, 句們[1:]):
        位 = q.find(句, 句址[-1] + len(前))
        if 位 < 0:
            return None
        句址.append(位)
    for 位, s in enumerate(句們[1:問位], 1):
        先後 = re.fullmatch('after (?P<先>[^,]+), (?P<後>[^,]+)\\.', s, re.I)
        if 先後:
            片們 = [(先後['先'], 先後.start('先')), (先後['後'], 先後.start('後'))]
        else:
            片 = re.fullmatch('(?:(?:then|next|after that),? )?(?P<段>[^,]+)\\.', s, re.I)
            if not 片:
                return None
            片們 = [(片['段'], 片.start('段'))]
        for 片, 偏 in 片們:
            m = _長度定量移除.fullmatch(片)
            if m:
                if _連續長度單.get(m['單'].lower()) != 單:
                    return None
                基, 量 = ('定量', Fraction(m['量']))
            else:
                m = 分數移除.fullmatch(片)
                if not m:
                    return None
                f = m['分'].lower().strip()
                try:
                    if f in _三三分數詞:
                        量 = _三三分數詞[f]
                    elif f.endswith(('%', 'percent')):
                        量 = Fraction(f.removesuffix('%').removesuffix('percent').strip()) / 100
                    else:
                        量 = Fraction(f)
                except (ValueError, ZeroDivisionError):
                    return None
                if not 0 <= 量 <= 1:
                    return None
                基 = '起點' if m['基'].lower().endswith('original length') else '事件前餘量'
            起 = 句址[位] + 偏
            事件.append((基, 量, 起, 起 + len(片)))
    if not any((基 != '定量' for 基, *_ in 事件)):
        return None
    帳 = 世界()
    初 = 帳.起(物, 單)
    帳.設(初, Fraction(起點['量']))
    步 = [f'原文[{句址[0]}:{句址[0] + len(句們[0])}]：期初長度', f"短句：{物} 的期初長度 ＝ {起點['量']} {單}"]
    try:
        for 基, 量, 低, 高 in 事件:
            前 = 帳.末(物, 單)
            基準 = 初 if 基 == '起點' else 前
            取 = 量 if 基 == '定量' else 帳.乘(基準, 量)
            後 = 帳.帳本(物, 單, -取)
            現在 = 帳.解(後)
            if 現在 is None or 現在 < 0:
                return None
            取量 = 取 if 基 == '定量' else 帳.解(取)
            描述 = f'{量} × {帳.解(基準)}（{基}）' if 基 != '定量' else str(量)
            步.append(f'原文[{低}:{高}]：移除事件')
            步.append(f'短句：拿走 {描述} ＝ {取量} {單}；{物} 剩 {帳.解(前)} − {取量} ＝ {現在} {單}')
    except ValueError:
        return None
    起 = 句址[問位]
    步.append(f'原文[{起}:{起 + len(句們[問位])}]：所求')
    步.append(f'所求：{物} 的最終長度 ＝ {現在} {單}')
    if 問位 < len(句們) - 1:
        起 = 句址[-1]
        步.append(f'原文[{起}:{起 + len(句們[-1])}]：按精確值輸出')
    return _三二結果(Fraction(現在), 步)

def _三三分數拿走(q):
    if not _三三開('三三分數拿走'):
        return None
    if _長度分量開():
        長度 = _長度分量扣除(q)
        if 長度 is not None:
            return 長度
    t = re.sub('\\s+', ' ', q).strip()
    句們 = 題文正規.切句(t, '舊')
    問, 事 = (句們[-1], 句們[:-1])
    if len(事) < 2 or not 問.endswith('?') or re.search('\\d', 問):
        return None
    m0 = re.fullmatch('(?:An?|The) [a-z]+ (?:holds|contains|has) (\\d+(?:\\.\\d+)?) ([a-z]+) of ([a-z]+)\\.', 事[0])
    if not m0:
        return None
    T, U, Y = (Fraction(m0.group(1)), _單(m0.group(2)), _單(m0.group(3)))
    mq = re.search(f'(?i)\\bhow many {re.escape(m0.group(2))}(?: of {re.escape(m0.group(3))})? (?:are|is|were|was) (?:left|remaining)\\b', 問)
    if not mq:
        return None
    剩 = T
    步 = []
    分詞 = '|'.join(sorted((re.escape(k) for k in _三三分數詞), key=len, reverse=True))
    for s in 事[1:]:
        sl = s.lower().rstrip('.')
        if not re.search('\\b(?:uses?|used|drinks?|drank|pours? out|poured out|spills?|spilled|gives? away|gave away|takes?|took)\\b', sl):
            return None
        項 = re.findall(f'\\b({分詞}) of (the remaining|what is left|what was left|the|it)(?: ([a-z]+))?|\\b(\\d+(?:\\.\\d+)?) ([a-z]+)\\b', sl)
        if not 項 or len(re.findall('\\d+(?:\\.\\d+)?', sl)) != sum((1 for x in 項 if x[3])):
            return None
        for f, base, obj, n, u in 項:
            if f:
                if base == 'the' and obj and (_單(obj) != Y):
                    return None
                基 = 剩 if base in ('the remaining', 'what is left', 'what was left') else T
                d = _三三分數詞[f] * 基
                步.append(f'{f} × {基} ＝ {d}')
            else:
                if _單(u) != U:
                    return None
                d = Fraction(n)
                步.append(f'{n} {U}')
            剩 -= d
    if 剩 < 0 or not 步:
        return None
    return _三二結果(剩, [f'短句：起點 {T} {U} of {Y}；拿走 ' + '、'.join(步), f'所求：剩 ＝ {剩}'])
_三三數字詞 = {'zero': 0, 'no': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}

def _三三裝盒停(q):
    if not _三三開('三三裝盒停'):
        return None
    t = re.sub('\\s+', ' ', q).strip()
    句們 = 題文正規.切句(t, '舊')
    問, 事 = (句們[-1], 句們[:-1])
    if not 問.endswith('?') or len(事) < 2:
        return None
    ma = re.fullmatch('(?:[A-Z][a-z]+|[Ss]he|[Hh]e|[Tt]hey) (?:packs|packed|puts|put|places|placed) all (\\d+) ([a-z]+) into (\\d+) ([a-z]+)\\.', 事[0])
    mb = re.fullmatch('(?i)each ([a-z]+) (?:holds|can hold|fits|can fit) (\\d+) ([a-z]+)\\.', 事[1])
    if ma and mb and (len(事) == 2) and (_單(ma.group(2)) == _單(mb.group(3))) and (_單(ma.group(4)) == _單(mb.group(1))) and (not re.search('\\d', 問.replace(ma.group(3), '', 1) if re.search(f'\\b{ma.group(3)} {ma.group(4)}\\b', 問) else 問)):
        T, X, k, C, s = (Fraction(ma.group(1)), _單(ma.group(2)), Fraction(ma.group(3)), _單(ma.group(4)), Fraction(mb.group(2)))
        if k * s < T:
            return {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': f'矛盾：{k} {C} 最多裝 {k * s}＜{T}', '過程': [f'短句：{T} {X} 全部裝進 {k} {C}；每 {C} 最多 {s}', f'【矛盾】{k}×{s}＝{k * s}＜{T}，裝不下 → 拒']}
        ql = 問.lower()
        if re.search(f'\\bhow many more ([a-z]+) (?:could|can|would) (?:the |these |those )?(?:{int(k)} )?([a-z]+) hold\\?', ql) and _單(re.search('\\bhow many more ([a-z]+)', ql).group(1)) == X:
            v = k * s - T
            return _三二結果(v, [f'短句：{T} {X} 全部裝進 {k} {C}；每 {C} 最多 {s}', f'所求：空位 ＝ {k}×{s} − {T} ＝ {v}'])
        mo = re.search('\\bhow many ([a-z]+) (?:are|were|is) (?:left|remaining) outside (?:the )?([a-z]+)\\?', ql)
        if mo and _單(mo.group(1)) == X and (_單(mo.group(2)) == C):
            return _三二結果(Fraction(0), [f'短句：{T} {X} 全部（all）裝進 {k} {C}；容量 {k * s} ≥ {T}', '所求：盒外剩 ＝ 0'])
        return None
    m1 = re.fullmatch('(?:[A-Z][a-z]+|[Ss]he|[Hh]e|[Tt]hey) (?:has|had|have|picked|collected|bought) (\\d+) ([a-z]+)\\.', 事[0])
    m2 = re.fullmatch('(?i)each ([a-z]+) (?:holds|can hold|fits|contains) (\\d+) ([a-z]+)\\.', 事[1])
    if not m1 or not m2 or _單(m1.group(2)) != _單(m2.group(3)):
        return None
    T, X, C, s = (Fraction(m1.group(1)), _單(m1.group(2)), _單(m2.group(1)), Fraction(m2.group(2)))
    if s <= 0:
        return None
    ql = 問.lower()
    if len(事) == 2:
        mmin = re.search('\\bminimum number of ([a-z]+) .*?\\b(?:hold|pack|store|fit) all (?:the )?(?:(\\d+) )?([a-z]+)\\b', ql)
        if not mmin or _單(mmin.group(1)) != C or _單(mmin.group(3)) != X or (mmin.group(2) and Fraction(mmin.group(2)) != T):
            return None
        v = -(-T // s)
        return _三二結果(v, [f'短句：{T} {X}；每 {C} {s}', f'所求：最少 {C} 數 ＝ ⌈{T} ÷ {s}⌉ ＝ {v}（最後一盒可不滿）'])
    if len(事) != 3 or re.search('\\d', 問):
        return None
    mq = re.search('\\bhow many ([a-z]+) (?:are|were|is) (?:left|remaining)(?: outside (?:the )?([a-z]+))?\\?', ql)
    if not mq and _三五開('三五裝盒說法'):
        mq = re.search('\\bhow many ([a-z]+) (?:are|were|is|remain) (?:still )?(?:unpacked|not packed|left over|left unpacked|not (?:in|inside) (?:a |the |any )?([a-z]+))\\?', ql)
    if not mq or _單(mq.group(1)) != X or (mq.group(2) and _單(mq.group(2)) != C):
        return None
    中 = 事[2].lower()
    m3 = re.search('\\bfills? (?:exactly |only )?([a-z0-9]+) (?:full )?([a-z]+)\\b', 中)
    if re.search('\\bfills? as many (?:full )?([a-z]+) as (?:possible|she can|he can|they can)\\b', 中):
        k = T // s
        步 = f'裝到不能再裝：⌊{T} ÷ {s}⌋＝{k} {C}'
    elif m3 and _單(m3.group(2)) == C and (m3.group(1) in ('some', 'several', 'few')):
        return None
    elif m3 and _單(m3.group(2)) == C and (m3.group(1).isdigit() or m3.group(1) in _三三數字詞):
        k = Fraction(m3.group(1)) if m3.group(1).isdigit() else Fraction(_三三數字詞[m3.group(1)])
        if k * s > T:
            return {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': f'矛盾：裝滿 {k} {C} 需 {k * s}＞{T}', '過程': [f'短句：{T} {X}；每 {C} {s}；明說裝滿 {k} {C}', f'【矛盾】裝滿 {k} {C} 需 {k}×{s}＝{k * s}＞{T} → 拒']}
        步 = f'明說裝 {k} {C}（之後停）'
    else:
        return None
    v = T - k * s
    return _三二結果(v, [f'短句：{T} {X}；每 {C} {s}；{步}', f'所求：盒外剩 ＝ {T} − {k}×{s} ＝ {v}'])

def _三三段長(q):
    if not _三三開('三三段長'):
        return None
    t = re.sub('\\s+', ' ', q).strip()
    句們 = 題文正規.切句(t, '舊')
    問, 事 = (句們[-1], 句們[:-1])
    if not 問.endswith('?') or len(事) not in (2, 3) or re.search('\\d', 問):
        return None
    m1 = re.fullmatch('(?:[A-Z][a-z]+|[Ss]he|[Hh]e|[Tt]hey) (?:has|had|have|bought|buys) (\\d+(?:\\.\\d+)?|\\d+/\\d+) ([a-z]+) of ([a-z]+)\\.', 事[0])
    m2 = re.fullmatch('(?i)each ([a-z]+) (?:is|must be|should be|will be) (\\d+/\\d+|\\d+(?:\\.\\d+)?|half|one-half) (?:of )?an? ([a-z]+) long\\.', 事[1]) or re.fullmatch('(?i)each ([a-z]+) (?:is|must be|should be|will be) (\\d+/\\d+|\\d+(?:\\.\\d+)?) ([a-z]+) long\\.', 事[1])
    if not m1 or not m2 or _單(m1.group(2)) != _單(m2.group(3)):
        return None
    L, U, Y, P = (Fraction(m1.group(1)), _單(m1.group(2)), _單(m1.group(3)), _單(m2.group(1)))
    d = Fraction(1, 2) if m2.group(2) in ('half', 'one-half') else Fraction(m2.group(2))
    if d <= 0:
        return None
    if len(事) == 3 and (not re.search(f'(?i)\\bcuts? as many (?:whole |full )?{re.escape(m2.group(1))}s? as (?:possible|she can|he can|they can)\\b', 事[2])):
        return None
    n = L // d
    ql = 問.lower()
    mw = re.search('\\bhow many (?:whole |full |complete )?([a-z]+) can (?:she|he|they|[a-z]+) cut\\b', ql)
    if mw and _單(mw.group(1)) == P:
        return _三三結果段(n, [f'短句：{L} {U} of {Y}；每 {P} {d} {U}', f'所求：完整 {P} ＝ ⌊{L} ÷ {d}⌋ ＝ {n}'])
    ml = re.search(f'\\bhow (?:many {re.escape(m1.group(2))}(?: of {re.escape(m1.group(3))})? (?:are|is|were|was)|much {re.escape(m1.group(3))} (?:is|was)) (?:left|remaining|left over)\\b', ql)
    if ml and len(事) == 3:
        v = L - n * d
        return _三三結果段(v, [f'短句：{L} {U} of {Y}；每 {P} {d} {U}；裁到不能再裁 ⌊{L} ÷ {d}⌋＝{n}', f'所求：剩 ＝ {L} − {n}×{d} ＝ {v}'])
    return None

def _三三結果段(v, 步):
    return _三二結果(v, 步)

def _三四開(名):
    return os.environ.get('英文讀解_三四無') != '1' and 開(名)
_三四參與動 = '(?:attend|attended|attends|go|went|goes|gone|watch|watched|watches|see|saw|sees|play|played|plays|visit|visited|visits|join|joined|joins|take|took|takes|do|did|does|complete|completed|completes|finish|finished|finishes)'
_三四缺席動 = "(?:missed|misses|skipped|skips|did not attend|didn't attend|did not go to|didn't go to|did not make it to|didn't make it to)"

def _三四否定略(q):
    if not _三四開('三四否定略'):
        return None
    t = re.sub('\\s+', ' ', q).strip()
    句們 = 題文正規.切句(t, '舊')
    問 = 句們[-1]
    if not 問.endswith('?') or re.search('\\d', 問):
        return None
    ql = 問.lower()
    if re.search('\\b(?:miss|missed|skip|skipped|were there|are there|was there|scheduled|held|offered|in all were)\\b', ql):
        return None
    if not re.search('\\b(?:did|does|do|has|have|had) (?:[A-Z][a-z]+|he|she|they|[a-z]+) (?:' + _三四參與動 + ')\\b|\\b(?:has|have|had) (?:[A-Z][a-z]+|he|she|they) (?:attended|gone to|watched|seen|played|visited|joined|taken|done|completed|finished)\\b', 問):
        return None
    略 = []

    def 換(m):
        略.append(m.group(0).strip(' ,'))
        return ''
    本 = re.sub(',? (?:but|and|yet|though|although he|although she) ' + _三四缺席動 + ' (?:\\d+|one|two|three|four|five|six|seven|eight|nine|ten)(?: of them| [a-z]+)?(?= ?[.,])', 換, ' '.join(句們[:-1]))
    if not 略 or len(略) > 2:
        return None
    r = 解(本 + ' ' + 問)
    if r.get('status') != 'ok' or r.get('推測'):
        return None
    return dict(r, 過程=[f"短句：（缺席不算參與）拿掉「{'」「'.join(略)}」→ 數標【未用：缺席】"] + list(r.get('過程', [])))
_三四時頭 = re.compile('^(?:(?:On|In|At|During|By|After|Before|Over|Later|Then|Afterward|Afterwards|Early|That|This|Next|Last|So far|A few|Throughout|When|Once)\\b[^,\\d]*,\\s*|(?:[Dd]uring|[Ii]n|[Oo]n|[Oo]ver|[Aa]t|[Bb]y) the (?:morning|afternoon|evening|weekend|day|night|week|month|summer|winter|spring|fall) |(?:[Aa]t|[Ii]n|[Oo]n) (?:school|home|work|church|camp|the [a-z]+(?: [a-z]+)?) (?=(?:he|she|they|it|[A-Z][a-z]*)\\b)|(?:[Ll]ater|[Tt]hen|[Aa]fterwards?|[Aa]lso|[Ee]arly|[Ff]inally|[Mm]eanwhile|[Nn]ext|[Ss]oon)\\s+)')
_三四名 = '[A-Z][a-zà-ÿ]+'
_三四起動 = '(?:had collected|has collected|had gathered|has gathered|has|had|have|owns|owned|stocked|stocks|contains|contained|holds|held|kept|counted|counts|collected|gathered|grew|grows|baked|bakes|made|makes|folded|picked|bought|received|caught|began (?:the [a-z]+ )?with|begins (?:the [a-z]+ )?with|started (?:(?:his|her|their|its|the) [a-z]+ )?with|starts (?:(?:his|her|their|its|the) [a-z]+ )?with)'
_三四出自 = {'give', 'hand', 'lend', 'share', 'sell', 'send', 'donate', 'transfer', 'ship', 'move', 'mail', 'lose', 'damage', 'break', 'eat', 'use', 'spend', 'throw', 'drop', 'spill', 'waste', 'deliver', 'remove', 'discard', 'return'}
_三四出外 = {'buy', 'purchase', 'take', 'borrow', 'grab', 'steal', 'eat', 'rent', 'check', 'dig', 'pick', 'carry', 'remove', 'use', 'collect', 'adopt'}
_三四入外 = {'drop', 'bring', 'deliver', 'mail', 'send', 'give', 'ship', 'add', 'donate', 'return', 'hand', 'unload', 'leave'}
_三四自入 = {'bake', 'make', 'buy', 'plant', 'receive', 'find', 'unpack', 'add', 'collect', 'gather', 'pick', 'get', 'grow', 'build', 'fold', 'draw', 'knit', 'sew', 'earn', 'win', 'catch', 'produce', 'brew', 'craft', 'restock', 'purchase', 'order', 'acquire', 'harvest', 'obtain'}
_三四被出 = {'sell', 'buy', 'purchase', 'borrow', 'eat', 'take', 'use', 'remove', 'steal', 'break', 'damage', 'lose', 'spoil', 'give', 'donate', 'check', 'throw', 'discard', 'crush', 'rent', 'adopt', 'pick', 'dig', 'catch'}
_三四被移 = {'move', 'send', 'ship', 'deliver', 'transfer', 'carry', 'truck', 'relocate'}
_三四自發出 = {'wilt', 'die', 'spoil', 'rot', 'melt', 'break', 'burst', 'pop', 'escape', 'leave', 'wither', 'fall', 'disappear', 'expire', 'hatch_no'}
_三四自發入 = {'arrive', 'join', 'hatch', 'sprout', 'bloom'}

def _三三被動收(L, r, 主人):
    if os.environ.get('讀英文三十三被動收') in ('0', 'false', 'False') or not re.search('\\bto (?:the )?' + re.escape(主人) + '\\b', r, re.I):
        return False
    import 事件框架
    return any((d.get('概念') == '移轉' and 'to 的受詞' in str((d.get('槽位對應') or {}).get('收方', '')) for d in 事件框架.動詞概念(L)[0]))

def _三四讀起(s):
    s = s.rstrip('.')
    s = _三四時頭.sub('', s)
    m = re.fullmatch('There (?:are|were|is|was) (?P<L>.+?) (?:sitting |resting |lying |standing |parked |stored |kept )?(?:in|on|inside|at) (?:a|an|the|her|his|their|its) (?P<loc>[a-z]+(?: [a-z]+)?)', s)
    if m:
        L = _三四列(m.group('L'))
        if not L:
            return None
        return (m.group('loc').split()[-1], m.group('loc').split()[-1], L, len(L))
    m = re.fullmatch('(?P<o>(?:(?:A|An|The) (?:[a-z]+ ){0,2}[a-z]+)|' + _三四名 + "(?:'s (?:[a-z]+ ){0,2}[a-z]+)?|(?:Farmer|Mr\\.|Mrs\\.|Ms\\.) " + _三四名 + ') (?P<v>' + _三四起動 + ') (?P<L>.+?)(?: (?:blooming|growing|sitting|resting|lying|standing|parked|stored|swimming|waiting|displayed|stacked|hanging|living))?(?: (?:on|in|inside|at) (?:its|her|his|their|the|a) (?P<loc>[a-z]+(?: [a-z]+)?))?(?: (?:at|in|on|during|this|for|last) [A-Za-z ]+)?', s)
    if not m:
        return None
    L = _三四列(m.group('L'))
    if not L:
        return None
    o = m.group('o')
    o頭 = re.sub("^.*'s ", '', o).split()[-1].lower() if "'s " in o else o.split()[-1].lower()
    if re.fullmatch('(?:Farmer|Mr\\.|Mrs\\.|Ms\\.) ' + _三四名, o):
        o頭 = o.split()[-1].lower()
    loc = m.group('loc').split()[-1] if m.group('loc') else None
    物主 = o.split("'s ")[0].lower() if "'s " in o else None
    return (o頭, loc, L, len(L), _lem(m.group('v').split()[-1]), bool(re.fullmatch(_三四名 + '|(?:Farmer|Mr\\.|Mrs\\.|Ms\\.) ' + _三四名, o)), 物主)

def _三四列(t):
    out = {}
    for p in re.split(',? and |, ', t):
        m = re.fullmatch("(\\d+(?:\\.\\d+)?) ((?:[a-z\\-']+ ){0,2}[a-z\\-']+)", p.strip())
        if not m:
            return None
        x = m.group(2)
        x = re.sub('^(?:potted|fresh|new) ', '', x) if x.split()[0] in ('potted',) else x
        out[x] = out.get(x, 0) + Fraction(m.group(1))
    return out

def _三四單帳流(q):
    if not _三四開('三四單帳流'):
        return None
    if 去處分處(q):
        return None
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    s = re.sub('\\s+', ' ', s).strip()
    句們 = [x.strip() for x in 題文正規.切句(s, '舊') if x.strip()]
    if len(句們) < 3 or not 句們[-1].endswith('?') or any(('?' in x for x in 句們[:-1])):
        return None
    問 = 句們[-1]
    if re.search('\\d', 問) or re.search('(?i)\\b(?:more|fewer|than|each|per|average|eaten|sold|bought|did .* (?:sell|buy|give|bake|build|draw|make)|traded|together|in all|before|at first|initially|originally|start|started|begin|began|beginning|ago|yesterday|last|after|if|would|should|could)\\b', 問):
        return None
    if _三七開('三七單帳流時點') and re.search('(?i)\\b(?:at|by) (?:noon|midday|lunch|lunchtime)\\b', 問) and any((re.search('(?i)\\b(?:before|after) (?:noon|midday|lunch)\\b|\\bin the (?:afternoon|evening)\\b', x) for x in 句們[:-1])):
        return None
    起 = _三四讀起(句們[0])
    if not 起:
        return None
    if len(起) == 4:
        主人, loc, 帳, n起 = 起
        起動, 人主, 物主 = (None, False, None)
    else:
        主人, loc, 帳, n起, 起動, 人主, 物主 = 起
    物們 = list(帳)

    def 頭們(y):
        ws = y.split()
        if 'of' in ws:
            i = ws.index('of')
            return {_單(ws[i - 1]), _單(ws[-1])} if i > 0 else {_單(ws[-1])}
        return {_單(ws[-1])}

    def 對物(x):
        if not x:
            return None
        x = re.sub('^(?:more|new|extra|additional|fresh|of the|of her|of his|of their|of its) ', '', x.strip())
        x = re.sub('^(?:more|new|extra|additional|fresh) ', '', x)
        if x in ('of them', 'of it', 'ones', 'new ones', 'more', ''):
            return '＊'
        xs = x.split()
        if 'of' in xs and (not any((x == y or xs[0] in y.split() for y in 物們))):
            return None
        if len(xs) >= 2 and _單(xs[-1]) in ('bulb', 'seed', 'seedling', 'sapling') and (len(物們) == 1) and (_單(xs[-2]) in 頭們(物們[0])):
            return 物們[0]
        候 = [y for y in 物們 if y == x or (_單(xs[-1]) in 頭們(y) and (len(xs) == 1 or x == y or set(xs[:-1]) <= set(y.split()[:-1]) or (len(物們) == 1)))]
        if len(候) == 1:
            return 候[0]
        return None
    角表 = _二六角色表()
    表 = _二八進出表()
    步 = [f'短句：起點 {主人}：' + '、'.join((f'{帳[x]} {x}' for x in 物們))]
    用 = n起
    前主, 前物 = (None, 物們[0] if len(物們) == 1 else None)
    子們 = []
    for t in 句們[1:-1]:
        t = t.rstrip('.')
        子們 += [c.strip() for c in re.split(', and (?:then |later |afterward |afterwards )?|,? and (?:then |later |afterward |afterwards )?(?=(?:[A-Za-z]+ ){0,4}?(?:\\d|[a-z]+ed\\b|took|gave|ate|sold|bought|brought|made|got|lost|found|sent|put|kept))|, then |, but then |; ', t) if c.strip()]
    for c in 子們:
        c1 = c
        for _ in range(3):
            c1 = _三四時頭.sub('', c1)
        c1 = re.sub('^(?:[Bb]ut|[Aa]nd|[Ss]o) (?:then )?', '', c1)
        c1 = re.sub(' (?:decided|chose|wanted|went on|managed|was able|were able) to ', ' ', c1)
        c1 = re.sub(' (?:accidentally|then|also|later|quickly|carefully|happily|finally|immediately|right away)\\b', '', c1)
        數 = re.findall('\\d+(?:\\.\\d+)?', c1)
        if not 數:
            cl = c1.lower()
            if re.search('\\b(?:as many|as much|twice|half|double|triple|times|some|several|all|few|dozens?|rest|remaining|them|it|the others?)\\b', cl) or any((re.search('\\b' + re.escape(_單(h)) + 's?\\b', cl) for y in 物們 for h in 頭們(y))):
                return None
            continue
        if len(數) != 1:
            return None
        n = Fraction(數[0])
        向, 物, 說 = (None, None, '')
        m = re.fullmatch("(?:the )?(?P<n>\\d+(?:\\.\\d+)?) (?:of (?:the|them|its|her|his) ?)?(?P<x>(?:[a-z\\-']+ ){0,2}?[a-z\\-']+)? ?(?:are|were|is|was|had been|have been|got|get) (?P<v>[a-z]+)(?P<p> up| off| out| away)?(?P<r>.*)", c1)
        if m:
            L = _lem(m.group('v'))
            r = m.group('r') or ''
            物 = 對物(m.group('x') or 'of them')
            if _三三被動收(L, r, 主人):
                向, 說 = (1, '被動收進')
            elif L in _三四被移 and re.search('\\bto (?:another|other|a nearby|a different|a neighbor|the neighbor|a [a-z]+|an [a-z]+|his|her|their)\\b', r) and (not (loc and re.search('\\b' + re.escape(loc), r))):
                向, 說 = (-1, '被移走')
            elif L in _三四被出 or ((m.group('p') or '').strip() in ('away', 'out') and L not in ('add',)):
                向, 說 = (-1, '被動出')
            elif L in ('add', 'put', 'place', 'return', 'bring', 'deliver') and re.search('\\b(?:to|into|onto|on|in) (?:the|its|her|his|their) (?:' + re.escape(loc or 主人) + '|' + re.escape(主人) + ')', r):
                向, 說 = (1, '被動入')
            else:
                return None
        elif re.search('\\b(?:more|fewer|less)\\b[^.]*\\bthan\\b', c1):
            return None
        else:
            m = re.fullmatch("(?P<n>\\d+(?:\\.\\d+)?) (?P<m>more |new |extra |additional )?(?P<x>(?:[a-z\\-']+ ){0,2}?[a-z\\-']+) (?P<v>[a-z]+)(?P<p> in| away| off| out| up)?(?P<r>.*)", c1)
            if m and _lem(m.group('v')) != m.group('v') or (m and m.group('v') in ('flew', 'ran', 'came', 'fell', 'left', 'grew', 'swam', 'rode', 'went')):
                L = _lem(m.group('v'))
                物 = 對物(m.group('x'))
                p = (m.group('p') or '').strip()
                if (p == 'in' or L in _三四自發入 or 'join' in (m.group('r') or '')) and p not in ('away', 'off', 'out'):
                    向, 說 = (1, '進來')
                elif L in _三四自發出 or p in ('away', 'off', 'out'):
                    向, 說 = (-1, '離開／壞掉')
                else:
                    return None
            else:
                m = re.fullmatch("(?:(?P<s>(?:(?:[Tt]he|[Aa]n?|[Hh]is|[Hh]er|[Tt]heir|[Ii]ts|[Ss]ome) )?(?:[a-z]+ ){0,2}?[a-z]+|[A-Z][a-zà-ÿ]+(?: [A-Z][a-z]+)?|[Hh]is [a-z]+ [A-Z][a-zà-ÿ]+|[Hh]er [a-z]+ [A-Z][a-zà-ÿ]+|[Hh]e|[Ss]he|[Tt]hey|[Ii]t) )?(?P<v>(?!(?:of|the|a|an|to|in|on)\\b)[a-z]+)(?P<p> up| off| out| away| in| back| down)?(?: (?P<io>him|her|them|[A-Z][a-z]+))? (?:(?:a|an) (?:fresh |new |second |another )?(?:batch|delivery|shipment|box|load|bag|crate) of |the |another )?(?P<n>\\d+(?:\\.\\d+)?)(?P<x>(?: [a-z\\-']+){0,3}?)(?P<r>(?: (?:to|into|onto|from|with|for|at|in|on|back|off|away|along|around|under|near|by|during|the|that|before|after|as)\\b.*)?)", c1)
                if not m:
                    return None
                主0 = (m.group('s') or '').strip()
                if not 主0:
                    主0 = 前主 or ''
                v = m.group('v')
                p = (m.group('p') or '').strip()
                r = m.group('r') or ''
                x = (m.group('x') or '').strip()
                if x == 'of' and re.match(' (?:the|her|his|their|its) [a-z]+', r):
                    x, r = ('of' + re.match(' (?:the|her|his|their|its) [a-z]+', r).group(0), r[re.match(' (?:the|her|his|their|its) [a-z]+', r).end():])
                mc = re.fullmatch('cause[sd]?', v) and re.match('(?P<x>.*?) to (?P<v2>[a-z]+)', (x + r).strip())
                if mc:
                    x, v, r = (mc.group('x'), mc.group('v2'), '')
                L = _lem(v)
                if r.startswith(' back') or p == 'back':
                    p = 'back'
                物 = 對物(x or 'of them')
                if 物 == '＊' and re.match('\\s*of them', r):
                    r = r.replace(' of them', '', 1)
                sl = 主0.lower()
                sh = _單(re.sub('^(?:the|a|an|his|her|their|its|some) ', '', sl).split()[-1]) if sl else ''
                自 = sl in ('he', 'she') and (人主 or 物主) or (物主 and sl == 物主) or (sl in ('it', 'they') and (not 人主)) or (sh == 主人) or (not 人主 and sh and _二六職稱(sh, '@' + 主人) and (not any((sh in 角表.get(k, ()) for k in ('買方', '供應', '外力'))))) or (not 人主 and sh in 角表.get('代理', ())) or (人主 and sl == 主人)
                角 = '自' if 自 else None
                if not 角 and sh:
                    for k in ('買方', '供應', '外力'):
                        if sh in 角表.get(k, ()) or sl in 角表.get(k, ()):
                            角 = k
                            break
                if not 角 and sh in ('shipment', 'delivery', 'truck', 'supplier', 'pal', 'courier', 'van', 'order', 'breeder', 'vendor', 'wholesaler', 'distributor', 'farmer', 'donor'):
                    角 = '供應'
                if not 角 and sh in ('outage', 'storm', 'flood', 'fire', 'wind', 'crew', 'dog', 'cat', 'squirrel', 'bird', 'mouse', 'raccoon', 'deer'):
                    角 = '外力' if sh != 'crew' else '旁人'
                if not 角 and sh and (re.match('[A-Z]', 主0.split()[-1]) or sh in ('friend', 'sister', 'brother', 'cousin', 'mother', 'father', 'mom', 'dad', 'neighbor', 'classmate', 'customer', 'visitor', 'teacher')):
                    角 = '旁人'
                if 角 != '自' and (not 人主) and (L in ('add', 'put', 'place', 'drop', 'pour', 'stack', 'load', 'bring')) and re.match('\\s*(?:to|into|in|inside) it\\b', r):
                    角 = '入場'
                if not 角:
                    return None
                往 = re.search('\\b(?:to|into|onto|on|in) (?:the|its|her|his|their|a|an) ([a-z]+(?: [a-z]+)?)', r)
                往場 = 往.group(1).split()[-1] if 往 else None
                if 角 == '自':
                    if L in ('trade', 'swap', 'exchange') and p not in ('away', 'off', 'out'):
                        return None
                    if 往場 and 往場 in (loc, 主人) and (L in ('put', 'place', 'add', 'drop', 'stack', 'pour', 'load', 'move', 'bring', 'return', 'carry', 'set', 'transfer')):
                        向 = 1
                    elif L in ('put', 'place', 'stack', 'load', 'move', 'set') and 往場 and (往場 not in (loc, 主人)):
                        向 = -1
                    elif L in _三四出自 or (p in ('away', 'out', 'off') and L not in ('pick', 'dig')) or _動類(v, p) == '-':
                        向 = -1 if p != 'back' else None
                    elif L in _三四自入 or L == 起動 or _動類(v, p) == '+':
                        向 = 1
                    if 向 == 1 and (x.startswith('of ') or (not x and re.match('\\s*of\\b', r))):
                        向 = None
                    if 向 == 1 and re.match('\\s*(?:to|for) (?!the (?:' + re.escape(loc or '#') + '|' + re.escape(主人) + '))(?!(?:add|put|place|stock|restock|fill|sell|display)\\b)', r) and (L not in ('add',)):
                        向 = None
                elif 角 == '入場':
                    向 = 1
                elif 角 in ('買方',):
                    向 = -1 if L in _三四出外 else 1 if L == 'return' else None
                elif 角 == '供應':
                    向 = 1 if L in _三四入外 or L in ('unpack', 'bring') else None
                elif 角 == '外力':
                    向 = -1 if L not in _三四入外 else None
                else:
                    給我 = m.group('io') in ('him', 'her') or (m.group('io') or '').lower() in (主人, 物主) or p == 'back' or re.search('\\b(?:to|for) (?:him|her)\\b', r) or (re.search('\\bto (\\S+)', r) and re.search('\\bto (\\S+)', r).group(1).lower() in (主人, 物主))
                    if L in _三四入外 and 給我:
                        向 = 1
                    elif L in _三四出外 and (not 給我):
                        向 = -1
                    elif L in ('put', 'drop', 'add', 'place', 'pour') and 往場 and (往場 in (loc, 主人)):
                        向 = 1
                    else:
                        向 = None
                if 角 in ('旁人', '自') and _三四開('三四移入帳'):
                    源 = re.search('\\b(?:off|from|out of) (?:the|a|an|her|his|their|its|one) ((?:[a-z\\-]+ ){0,2}[a-z\\-]+)', r)
                    入 = re.search('\\band (?:then )?(?:hangs?|hung|puts?|places?|placed|stacks?|stacked|sets?|adds?|added|loads?|loaded|moves?|moved|carries|carried|lays?|laid|arranges?|arranged|lines? up|lined up) (?:them|it|those|these)(?: all)? (?:on|onto|in|into|to|inside|on to) (?:the|its|her|his|their) ((?:[a-z\\-]+ ){0,2}[a-z\\-]+)', r)
                    if 源 and 入 and (源.start() < 入.start()) and (L in _三四出外 | {'pull', 'lift', 'unload', 'unpack'}):
                        源場, 入場 = (源.group(1).split()[-1], 入.group(1).split()[-1])
                        帳場 = {loc, 主人} - {None}
                        if 入場 in 帳場 and 源場 not in 帳場:
                            向 = 1
                        elif 源場 in 帳場 and 入場 not in 帳場:
                            向 = -1
                if 角 == '旁人' and 向 == -1:
                    源 = re.search('\\b(?:from|out of|off) (?:the |a |an |her |his |their |its )?([a-z\\-]+)', r, re.I)
                    if 源 and 源.group(1).lower() not in {x.lower() for x in (loc, 主人, 物主, 'him', 'her', 'them', 'it') if x}:
                        向 = None
                if 向 is None:
                    return None
                if os.environ.get('逐份受領舊帳守門', '1') != '0' and 逐份受領尾(r):
                    return None
                說 = f"{主0 or '（省略主詞）'}（{角}）{v}"
                前主 = 主0 if m.group('s') else 前主
        if 物 == '＊':
            物 = 前物 if 前物 else 物們[0] if len(物們) == 1 else None
        if 物 is None:
            return None
        前物 = 物
        帳[物] += 向 * n
        用 += 1
        步.append(f"短句：{說} {n} {物} → {('＋' if 向 > 0 else '−')}（{c}）")
    if 用 != len(re.findall('\\d+(?:\\.\\d+)?', ' '.join(句們[:-1]))) or len(步) < 2:
        return None
    ql = 問.lower()
    mq = re.search("\\b(?:how many|what is the (?:total )?number of|what number of) ((?:[a-z\\-']+ ){0,3}?[a-z\\-']+?) (?:does|do|did|are|is|were|was|remain|remained|remains|will|can|has|have|that|in|on|still)\\b", ql)
    if not mq:
        return None
    物 = 對物(mq.group(1))
    if 物 in (None, '＊') or ('altogether' in ql and len(物們) > 1):
        return None
    尾 = ql[mq.end(1):]
    if not re.search('\\b(?:have|has|keep|left|remain|remained|remaining|still|now|then|at closing|in (?:the|her|his|its|their) |on (?:the|her|his|its|their) )', 尾):
        return None
    for 名 in re.findall("\\b(?:in|on|at|inside) (?:the|her|his|its|their|[a-zà-ÿ]+'s) ([a-z]+(?: [a-z]+)?)", 尾):
        ws = set(名.split()) - {'now', 'then', 'today', 'left', 'still', 'altogether'}
        if not ws & {loc, 主人} and (not ws & {'end', 'day', 'morning', 'evening', 'afternoon', 'week', 'collection', 'album', 'closing'}):
            return None
    import 規則語言 as _規語
    for nm in re.findall('\\b(?:does|do|did|will|can|has|have) (?:the )?([a-zà-ÿ]+)(?: still| ' + _規語.編譯('時點·現在') + ')? (?:have|keep)\\b', 尾):
        if nm not in ('he', 'she', 'it', 'they', 主人, 物主) and nm != _單(主人):
            return None
        if 人主 and nm in ('it', 'they') or (not 人主 and (not 物主) and (nm in ('he', 'she'))):
            return None
    v = 帳[物]
    if v < 0:
        return None
    return _三二結果(v, 步 + [f'所求：{主人} 的 {物} 現在 ＝ {v}'])

def _三五開(名):
    return os.environ.get('英文讀解_三五無') != '1' and 開(名)
_三五子 = {**_數詞表.冠, **_數詞表.一到(9)}
_三五母 = {'half': 2, 'halve': 2, 'third': 3, 'fourth': 4, 'quarter': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10, 'twelfth': 12}
_三五分式 = '(?:(?:a|an|one|two|three|four|five|six|seven|eight|nine|\\d+)[- ])?(?:half|halves|thirds?|fourths?|quarters?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?|twelfths?)'

def _三五分數(s):
    s = s.strip().lower()
    m = re.fullmatch('(?:(a|an|one|two|three|four|five|six|seven|eight|nine|\\d+)[- ])?(half|halve|third|fourth|quarter|fifth|sixth|seventh|eighth|ninth|tenth|twelfth)s?', s)
    if not m:
        return None
    子 = m.group(1)
    if 子 is None and m.group(2) != 'half':
        return None
    n = 1 if 子 is None else int(子) if 子.isdigit() else _三五子[子]
    return Fraction(n, _三五母[m.group(2)])

def _三五句(q):
    s = EJ.數字詞(q).strip()
    return [x.strip() for x in 題文正規.切句(s, '舊') if x.strip()]

def _三五部件數(q):
    if not _三五開('三五部件數'):
        return None
    句們 = _三五句(q)
    if len(句們) < 2:
        return None
    問 = 句們[-1]
    mq = re.fullmatch('(?i)how many (?P<p>legs|wheels|tires|wings|feet|ears|arms)\\b(?P<r>[^?]*)\\?', 問)
    if not mq or re.search('\\d', 問):
        return None
    前 = ' '.join(句們[:-1])
    if len(re.findall('\\d+(?:\\.\\d+)?', 前)) != 1 or re.search('[$%]|\\d+(?:\\.\\d+)?\\s*(?:times|percent|more|fewer|less|each|per)\\b', 前):
        return None
    if re.search('\\b(?:he|she|his|her|him|I|we|our|my|you|your)\\b', 前, re.I) or any((x.lower() in _女名 or x.lower() in _男名 for x in re.findall('\\b[A-Z][a-z]+\\b', 前))):
        return None
    m = re.search('(\\d+) ([a-z]+)(?: ([a-z]+))?', 前)
    if not m:
        return None
    部 = mq.group('p').lower()
    候 = [x for x in (m.group(2), m.group(3)) if x]
    X = 值 = None
    for x in 候:
        r = _常識屬性(_單(x), 部)
        if r is not None:
            X, 值 = (_單(x), r)
            break
    if X is None:
        return None
    for nm in re.findall('\\b(?:does|do) (?:the |these |those )?([a-z]+) have\\b', mq.group('r').lower()):
        if nm not in ('they', 'we', 'you') and _單(nm) != X:
            return None
    n = Fraction(m.group(1))
    v = n * 值[0]
    return _三二結果(v, [f'短句：{n} 個 {X}（全題唯一的數）', f'【常識】每 1 {X} 有 {值[0]} 個 {部}（常識\\集合.py 屬性：{值[1]}）', f'所求：{n} × {值[0]} ＝ {v}'])
_三五介 = '(?:from|for|in|on|at|of)'

def _三五分項選(q):
    if not _三五開('三五分項選'):
        return None
    句們 = _三五句(q)
    if len(句們) < 2:
        return None
    問 = 句們[-1]
    前 = ' '.join(句們[:-1])
    項 = []
    for m in re.finditer('(\\d+) (?:more |extra |additional )?([a-z]+) (' + _三五介 + ') (?:the |a |an |his |her |their )?([A-Za-z][A-Za-z ]*?)(?=,|\\.| and |$)', 前):
        項.append((Fraction(m.group(1)), _單(m.group(2)), m.group(3), m.group(4).lower().split()))
    if len(項) < 2 or len(項) != len(re.findall('\\d+(?:\\.\\d+)?', 前)) or len({x[1] for x in 項}) != 1:
        return None
    X = 項[0][1]
    mq = re.fullmatch('(?i)how many ([a-z]+) (?:' + _三五介 + ' )?(?:the |an? )?([a-z][a-z ]*?) and (?:the |an? )?([a-z][a-z ]*?) (?:did|does|do|must|will|would) [^?]*\\?', 問)
    if not mq or _單(mq.group(1)) != X or re.search('\\d', 問):
        return None
    停 = {'the', 'a', 'an', 'his', 'her', 'their'}
    選 = []
    for ref in (mq.group(2), mq.group(3)):
        ws = set(ref.lower().split()) - 停
        對 = [i for i, x in enumerate(項) if ws and ws <= set(x[3])]
        if len(對) != 1 or 對[0] in 選:
            return None
        選.append(對[0])
    v = sum((項[i][0] for i in 選))
    return _三二結果(v, ['短句：' + '｜'.join((f"{n} {x} {p} {' '.join(c)}" for n, x, p, c in 項)), f'所求：點名 {mq.group(2)}＋{mq.group(3)} ＝ ' + '＋'.join((str(項[i][0]) for i in 選)) + f' ＝ {v}'])

def _三五泛稱合計(q):
    if not _三五開('三五泛稱合計'):
        return None
    句們 = _三五句(q)
    while len(句們) > 1 and (not re.search('\\d', 句們[0])):
        句們 = 句們[1:]
    句們 = re.split(', (?=how\\b)', 句們[0]) if len(句們) == 1 else 句們
    if len(句們) != 2:
        return None
    問 = 句們[-1]
    問l = 問.lower()
    mq = re.search('\\b(?:total number of|how many|how much|total|combined) (' + __import__('規則語言').編譯('組成·泛稱') + ')\\b', 問l)
    if not mq or not re.search('\\b(?:total|altogether|in all|all together|combined)\\b', 問l) or re.search('\\d', 問):
        return None
    前 = 句們[0]
    禁 = re.search('\\b(?:more|fewer|less|each|every|per|times|left|gave|lost|sold|ate|used|spent)\\b', 前, re.I)
    if re.search('[$%]', 前) or (禁 and _lem(禁.group(0).lower()) not in {_lem(w) for w in re.findall('[a-z]+', 問l)}):
        return None
    數 = re.findall('\\d+(?:\\.\\d+)?', 前)
    m = re.search('(\\d+ [a-z]+(?: [a-z]+){0,2}?)((?:(?:,| and|, and) \\d+ [a-z]+(?: [a-z]+){0,2}?)+)(?= (?:at|in|into|on|onto|to|for|before|after|by|during|from|with|this|last|today|yesterday)\\b|[.,]|$)', 前)
    if not m:
        return None
    段 = re.split(',? and |, ', m.group(1) + m.group(2))
    項 = [re.fullmatch('(\\d+) ([a-z]+(?: [a-z]+){0,2})', x.strip()) for x in 段]
    if any((x is None for x in 項)) or len(項) != len(數) or len(項) < 2:
        return None
    物 = [_單(x.group(2).split()[-1]) for x in 項]
    單 = {_單(x.group(2).split()[0]) if ' of ' in x.group(2) else None for x in 項}
    if len(set(物)) != len(物) or _單(mq.group(1)) in 物 or len(單) != 1:
        return None
    v = sum((Fraction(x.group(1)) for x in 項))
    return _三二結果(v, ['短句：' + '｜'.join((x.group(0) for x in 項)) + f'（{mq.group(1)} 是泛稱，涵蓋每一項）', '所求：' + '＋'.join((x.group(1) for x in 項)) + f' ＝ {v}'])

def _三五容斥分(q):
    if not _三五開('三五容斥分'):
        return None
    句們 = _三五句(q)
    if len(句們) < 2 or not re.search('\\bneither\\b', 句們[-1], re.I):
        return None
    前 = ' '.join(句們[:-1])
    整 = re.findall('(?<![\\w-])\\d+(?:\\.\\d+)?(?![\\w-])', 前)
    分 = [(_三五分數(m.group(0)), m.end()) for m in re.finditer('(?i)\\b' + _三五分式 + '\\b', 前)]
    if len(整) != 1 or len(分) != 3 or any((f is None for f, _ in 分)) or re.search('\\d', 句們[-1]) or ('%' in 前):
        return None
    if 'both' not in 前[分[2][1]:分[2][1] + 30].lower() or any(('both' in 前[e:e + 30].lower() for _, e in 分[:2])):
        return None
    N = Fraction(整[0])
    f1, f2, f3 = (f for f, _ in 分)
    v = N * (1 - f1 - f2 + f3)
    if v < 0 or v.denominator != 1 or f3 > min(f1, f2):
        return None
    return _三二結果(v, [f'短句：全體 {N}；A ＝ {f1}、B ＝ {f2}、兩者都 ＝ {f3}', f'所求：兩者都不 ＝ {N} × (1 − {f1} − {f2} ＋ {f3}) ＝ {v}'])
_三五時 = '(?:(?:before|after) (?:lunch|dinner|breakfast|school|work|class|practice|the party)|(?:in|during) the (?:morning|afternoon|evening)|on (?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday))'

def _三五時鍵(s):
    return re.sub('^(?:in|during|on) (?:the )?', '', s.lower().strip())

def _三五時段比(q):
    if not _三五開('三五時段比'):
        return None
    句們 = _三五句(q)
    if len(句們) < 3:
        return None
    問 = 句們[-1]
    mq = re.fullmatch('(?i)how many more (?P<x>[a-z]+) (?:did (?:[A-Z][a-z]+|he|she|they|the [a-z]+) (?P<v>[a-z]+)|were (?P<vp>[a-z]+)) (?P<p1>' + _三五時 + ') than (?:(?:in|on|during) )?(?:the )?(?P<p2>(?:(?:before|after) )?[a-z]+)\\s*\\?', 問)
    if not mq:
        return None
    k1 = _三五時鍵(mq.group('p1'))
    k2 = _三五時鍵(mq.group('p2'))
    if k1 == k2:
        return None
    X = _單(mq.group('x'))
    動 = _lem(mq.group('v') or mq.group('vp'))
    值 = {}
    for s in 句們[:-1]:
        sl = s.lower()
        數 = re.findall('(\\d+(?:\\.\\d+)?) ([a-z]+)', sl)
        if not 數:
            continue
        鍵 = [k for k in (k1, k2) if re.search('\\b' + re.escape(k) + '\\b', sl)]
        if len(鍵) != 1 or 鍵[0] in 值:
            return None
        if not any((_lem(t) == 動 for t in re.findall('[a-z]+', sl))):
            return None
        中 = [Fraction(n) for n, x in 數 if _單(x) == X]
        if len(中) != 1:
            return None
        值[鍵[0]] = 中[0]
    if set(值) != {k1, k2}:
        return None
    v = 值[k1] - 值[k2]
    if v < 0:
        return None
    return _三二結果(v, [f'短句：{k1} {X} ＝ {值[k1]}｜{k2} {X} ＝ {值[k2]}', f'所求：{值[k1]} − {值[k2]} ＝ {v}'])
_三五上午 = '(?:before noon|before lunch|in the morning|this morning)'
_三五下午 = '(?:after noon|after lunch|in the afternoon|this afternoon|in the evening|this evening)'
_三五不明 = '(?:that day|today|during the day|on that day)'

def _三五時點帳(q):
    if not _三五開('三五時點帳'):
        return None
    句們 = _三五句(q)
    if len(句們) < 3:
        return None
    if _三七開('三七時點前置'):
        新 = []
        for s in 句們[:-1]:
            s = re.sub('^(?:Earlier|Later|Then|Meanwhile), (?=[A-Za-z])', '', s)
            m = re.fullmatch('(At dawn|At sunrise|In the early morning|Before (?:noon|midday|lunch)|After (?:noon|midday|lunch)|In the morning|In the afternoon|In the evening|That day|During the day|[Bb]efore (?:noon|midday|lunch)|[Aa]fter (?:noon|midday|lunch)), (.+)\\.', s)
            if m:
                s = m.group(2)[0].upper() + m.group(2)[1:] + ' ' + m.group(1).lower() + '.'
            s = re.sub('\\b(before|after) midday\\b', '\\1 noon', s)
            s = re.sub('^([A-Z][a-z]+) starts the morning with (\\d+ [a-z]+)\\.$', '\\1 has \\2 at sunrise.', s)
            s = re.sub('^([A-Z][a-z]+) counts (\\d+ [a-z]+)', '\\1 has \\2', s)
            s = re.sub(' (?:in|on|at) (?:her|his|their|the) [a-z]+(?= (?:at dawn|at sunrise|in the early morning)\\.$)', '', s)
            s = re.sub('^(His|Her) ([a-z]+) (?:adds|added|puts|put) (\\d+ (?:more )?[a-z]+) (?:to|into|in) (?:his|her) [a-z]+', lambda m: f"{m.group(1)} {m.group(2)} gives {('him' if m.group(1) == 'His' else 'her')} {m.group(3)}", s)
            s = re.sub('^(She|He|[A-Z][a-z]+) (donates|donated) ', lambda m: m.group(1) + (' gives ' if m.group(2) == 'donates' else ' gave '), s)
            新.append(s)
        句們 = 新 + [re.sub(' at lunchtime\\?$', ' at noon?', 句們[-1])]
    問 = 句們[-1]
    m0 = re.fullmatch('([A-Z][a-z]+) (?:has|had|owns|owned|keeps|kept) (\\d+) ([a-z]+) (?:at sunrise|at dawn|in the early morning|at the start of the day)\\.', 句們[0])
    if not m0:
        return None
    S, N, X = (m0.group(1), Fraction(m0.group(2)), _單(m0.group(3)))
    mq = re.fullmatch(f'How many ([a-z]+) (?:does|did) (?:{S}|she|he) have (at noon|at midday|by noon|at sunset|at the end of the day|by the end of the day|by evening|at night)\\?', 問)
    if not mq or _單(mq.group(1)) != X:
        return None
    問時 = '中午' if re.search('noon|midday', mq.group(2)) else '晚'
    主 = f'(?:{S}|She|He)'
    Xp = f'(\\d+) (?:more )?([a-z]+)'
    時 = f'(?: ({_三五上午}|{_三五下午}|{_三五不明}))?'
    事 = []
    for s in 句們[1:-1]:
        if re.fullmatch(f'No other [a-z]+ (?:enter|leave|enter or leave|come or go|arrive or leave|are added or removed)(?: [a-z ]+)?\\.', s):
            if not re.search(f'\\bNo other {re.escape(s.split()[2])}', s) or _單(s.split()[2]) != X:
                return None
            continue
        m = re.fullmatch(f'{主} (?:gives|gave|sells|sold|loses|lost|gives away|gave away) {Xp}(?: to (?:her|his|a|the) [a-z]+| to [A-Z][a-z]+)?{時}\\.', s)
        號 = -1
        if not m:
            m = re.fullmatch(f'{主} (?:buys|bought|gets|got|receives|received|finds|found|collects|collected) {Xp}(?: from (?:her|his|a|the) [a-z]+| from [A-Z][a-z]+)?{時}\\.', s)
            號 = 1
        if not m:
            m = re.fullmatch(f'(?:(?:Her|His) [a-z]+|[A-Z][a-z]+) (?:gives|gave|brings|brought|sells|sold) (?:her|him|{S}) {Xp}{時}\\.', s)
            號 = 1
            if m and re.match(S + '\\b', s):
                return None
        if not m or _單(m.group(2)) != X:
            return None
        t = m.group(3) or ''
        段 = '上午' if re.fullmatch(_三五上午, t) else '下午' if re.fullmatch(_三五下午, t) else '不明'
        事.append((號 * Fraction(m.group(1)), 段, s))
    if not 事:
        return None
    步 = [f'短句：{S} 的 {X} 起點（sunrise）＝ {N}'] + [f"短句：{('＋' if d > 0 else '−')}{abs(d)}（{段}）：{s}" for d, 段, s in 事]
    if 問時 == '晚':
        v = N + sum((d for d, _, _ in 事))
        if v < 0:
            return None
        return _三二結果(v, 步 + [f'所求：sunset（所有事件之後）＝ {N} ' + ' '.join((f"{('＋' if d > 0 else '−')} {abs(d)}" for d, _, _ in 事)) + f' ＝ {v}'])
    確 = N + sum((d for d, 段, _ in 事 if 段 == '上午'))
    不明 = [d for d, 段, _ in 事 if 段 == '不明']
    if 不明:
        alts = sorted({確 + sum(c) for k in range(len(不明) + 1) for c in __import__('itertools').combinations(不明, k)})
        why = f"【時段不明】有事件只說 that day、沒說在中午前或後，at noon 的答案不唯一（可能 {'／'.join(map(str, alts))}）"
        return {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': why, '過程': 步 + [why], '通報': [why]}
    if 確 < 0:
        return None
    return _三二結果(確, 步 + [f'所求：at noon 只算上午的事件 ＝ {確}（下午的事件還沒發生）'])
_三五親 = '(?:sister|brother|mom|mother|dad|father|friend|son|daughter|wife|husband|cousin|grandma|grandmother|grandpa|grandfather|aunt|uncle|niece|nephew|neighbor|teacher|classmate|boss|kids|children|parents|family)s?'

def _三五為他人(q, r):
    if not _三五開('三五為他人') or r.get('status') != 'ok':
        return None
    句們 = _三五句(q)
    if len(句們) < 2:
        return None
    問 = 句們[-1].lower()
    mq = re.search('\\bhow many ([a-z]+)\\b.*\\b(?:does|do|did|will) ([a-z]+) (?:still )?(?:have|has|own|keep)\\b', 問)
    if not mq:
        return None
    X = _單(mq.group(1))
    for s in 句們[:-1]:
        for m in re.finditer('\\b(?:bought|buys|buy|purchased|got|gets|picked|picks|made|makes|baked|bakes|won|wins|ordered|orders) (\\d+(?:\\.\\d+)?) (?:more |extra |new )?([a-z]+) for (?:(?:his|her|their|my|a) ' + _三五親 + "|([A-Z][a-z]+))\\b(?!['’])", s):
            if _單(m.group(2)) != X:
                continue
            if m.group(3) and (m.group(3).lower() == mq.group(2) or m.group(3) in ('Christmas', 'Easter', 'Halloween', 'Thanksgiving')):
                continue
            v = r.get('value')
            n = Fraction(m.group(1))
            try:
                alt = Fraction(v) - n
            except Exception:
                alt = None
            why = f'【爭議】{m.group(0)}：東西是給別人的，算在買的人帳上 → {v}；算給出去 → {alt}（兩種讀法都合理，不硬選）'
            return {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': why, '過程': list(r.get('過程', [])) + [why + '（讀英文三五 為他人）'], '通報': [*(r.get('通報') or ()), why]}
    return None

def _三六開(名):
    return os.environ.get('英文讀解_三六無') != '1' and 開(名)

def _三六分句(q):
    s = EJ.數字詞(q).strip()
    s = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', s)
    s = re.sub('\\$(\\d+(?:\\.\\d+)?)', '\\1 dollars', s)
    return [x.strip() for x in 題文正規.切句(s, '舊') if x.strip()]
_三六淘汰 = 'smudged|discarded|defective|damaged|broken|blurry|torn|ruined|spoiled|rotten|faulty|cracked|unusable|thrown away|had (?:printing |some )?(?:errors|defects|mistakes)|came out (?:blurry|wrong|damaged|smudged)'

def _三六百分淘汰(q):
    if not _三六開('三六百分淘汰'):
        return None
    句們 = _三六分句(q)
    if len(句們) < 3 or not 句們[-1].endswith('?'):
        return None
    問 = 句們[-1].lower()
    前 = ' '.join(句們[:-1])
    mp = re.findall('(\\d+(?:\\.\\d+)?)\\s*(?:%|percent\\b)', 前)
    數 = re.findall('\\d+(?:\\.\\d+)?', (全 := ' '.join(句們)))
    if len(mp) != 1 or len(數) != 2 or re.search('\\d', 問):
        return None
    mN = re.search('\\b(\\d+(?:\\.\\d+)?) ([a-z]+)\\b', 句們[0])
    if not mN or mN.group(1) == mp[0]:
        return None
    X = _單(mN.group(2))
    m2 = re.search('\\b' + re.escape(mp[0]) + '\\s*(?:%|percent) of (?:the |them|those |these |her |his )?([a-z]*)', 前)
    if not m2 or (m2.group(1) and _單(m2.group(1)) != X):
        return None
    if not re.search('\\b(?:' + _三六淘汰 + ')\\b', 前[m2.start():], re.I):
        return None
    if not re.search('\\b(?:usable|still good|good to use|undamaged|intact|in good condition|could (?:still )?be used|can (?:still )?be used)\\b', 問) or re.search('\\b(?:' + _三六淘汰 + ')\\b', 問):
        return None
    if not any((_單(w) == X for w in re.findall('[a-z]+', 問))):
        return None
    N, P = (Fraction(mN.group(1)), Fraction(mp[0]))
    v = N * (1 - P / 100)
    if v.denominator != 1:
        return None
    return _三二結果(v, [f'短句：全部 {N} {X}；{P}% 是淘汰類（弄壞／作廢）', f'所求：還能用的 ＝ {N} × (1 − {P}%) ＝ {v}'])

def _三六多於反求(q):
    if not _三六開('三六多於反求'):
        return None
    句們 = _三六分句(q)
    if len(句們) != 3 or not 句們[-1].endswith('?'):
        return None
    if len(re.findall('\\d+(?:\\.\\d+)?', ' '.join(句們))) != 2 or re.search('\\d', 句們[2]):
        return None
    m1 = re.search('\\b(\\d+) (more|fewer|less) ([a-z]+) than ([a-z]+)\\b', 句們[0])
    m2 = re.fullmatch("(?i)if (?:there (?:are|were) |[a-z' ]+? (?:made|planted|baked|has|had|have|picked|grew|sold|bought) )(\\d+) ([a-z]+)(?: [a-z ]+)?\\.", 句們[1])
    mq = re.search('(?i)how many ([a-z]+)\\b', 句們[2])
    if not (m1 and m2 and mq):
        return None
    A, B = (_單(m1.group(3)), _單(m1.group(4)))
    if _單(m2.group(2)) != A or _單(mq.group(1)) != B or A == B:
        return None
    N, M = (Fraction(m1.group(1)), Fraction(m2.group(1)))
    v = M - N if m1.group(2) == 'more' else M + N
    if v < 0:
        return None
    return _三二結果(v, [f"短句：{A} ＝ {B} {('＋' if m1.group(2) == 'more' else '−')} {N}；{A} ＝ {M}", f"所求：{B} ＝ {M} {('−' if m1.group(2) == 'more' else '＋')} {N} ＝ {v}"])

def _三六缺錢(q):
    if not _三六開('三六缺錢'):
        return None
    句們 = _三六分句(q)
    if len(句們) != 3 or len(re.findall('\\d+(?:\\.\\d+)?', ' '.join(句們))) != 3:
        return None
    m1 = re.fullmatch('[A-Z][a-z]+ (?:needs to (?:buy|purchase|get)|wants to (?:buy|purchase|get)|plans to (?:buy|purchase|get)|is saving up for|is saving for) (\\d+) (?:new )?([a-z]+)\\.', 句們[0])
    m2 = re.fullmatch('(?:Each|One|A|An) ([a-z]+) costs (\\d+(?:\\.\\d+)?) dollars\\.', 句們[1])
    m3 = re.fullmatch('(?i)if (?:he|she|they|[a-z]+) already (?:has|have|saved|has saved) (\\d+(?:\\.\\d+)?) dollars, how much more money (?:does|do) (?:he|she|they|[a-z]+) need(?: to save)?\\?', 句們[2])
    if not (m1 and m2 and m3) or _單(m1.group(2)) != _單(m2.group(1)):
        return None
    人 = 句們[0].split()[0].lower()
    if any((w.lower() not in ('he', 'she', 'they', 人) for w in re.findall('(?i)\\b(?:if|does|do) ([a-z]+)\\b', 句們[2]))):
        return None
    N, P, M = (Fraction(m1.group(1)), Fraction(m2.group(2)), Fraction(m3.group(1)))
    v = N * P - M
    if v < 0:
        return None
    return _三二結果(v, [f'短句：要買 {N} {_單(m1.group(2))}，每個 {P} → 共 {N * P}', f'短句：已經有 {M}', f'所求：還差 {N * P} − {M} ＝ {v}'])
_三六時間尾 = re.compile('\\s+(?:(?:after|before|during) (?:class|school|lunch|dinner|breakfast|work|practice|the game|the party|recess)|in the (?:morning|afternoon|evening)|at (?:night|noon|lunch)|(?:this|last|next) (?:week|weekend|month|year|morning|afternoon|evening)|on (?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)|today|yesterday|later)(?=[.!])')

def _三六剝時間尾(q):
    句們 = 題文正規.切句(q.strip(), '舊')
    if len(句們) < 2 or re.search('\\b(?:before|after|during|morning|afternoon|evening|week|weekend|month|year|today|yesterday|monday|tuesday|wednesday|thursday|friday|saturday|sunday|class|school|lunch)\\b', 句們[-1], re.I):
        return q
    新 = [_三六時間尾.sub('', s) for s in 句們[:-1]]
    return ' '.join(新 + [句們[-1]])

def _三七開(名):
    return os.environ.get('英文讀解_三七無') != '1' and 開(名)

def _三七數們(s):
    return re.findall('\\d+(?:/\\d+)?(?:\\.\\d+)?', s)

def _三七整(v):
    return v is not None and v >= 0 and (v.denominator == 1)
_三七大名 = {'larger': 'L', 'greater': 'L', 'bigger': 'L', 'second': 'L', 'smaller': 'S', 'lesser': 'S', 'first': 'S'}

def _三七倍(w):
    w = w.lower().strip()
    m = re.fullmatch('(\\d+(?:\\.\\d+)?) times', w)
    if m:
        return Fraction(m.group(1))
    return {'twice': Fraction(2), 'double': Fraction(2), 'triple': Fraction(3), 'thrice': Fraction(3)}.get(w)

def _三七連續整數(q):
    if not _三七開('三七連續整數'):
        return None
    s = EJ.數字詞(q).strip()
    句們 = [x.strip() for x in 題文正規.切句(s, '舊') if x.strip()]
    if len(句們) != 3:
        return None
    m0 = re.search('(?i)\\b2 consecutive ((?:(?:positive|whole|natural|even|odd|non-negative) )*)(integers|numbers)\\b', 句們[0])
    if not m0 or len(_三七數們(句們[0])) != 1:
        return None
    修 = m0.group(1).lower().split()
    d = 2 if 'even' in 修 or 'odd' in 修 else 1
    if 'even' in 修 and 'odd' in 修:
        return None
    詞 = '(larger|greater|bigger|second|smaller|lesser|first)(?: one| integer| number)?'
    m1 = re.fullmatch('(?i)(?:the )?' + 詞 + ' (?:is|equals|is equal to) (?:(?P<n>\\d+) (?P<dir>less|more|fewer) than )?(?P<k>\\d+(?:\\.\\d+)? times|twice|double|triple|thrice)? ?(?:the )?' + 詞.replace('(larger', '(?P<b>larger') + '(?: (?P<pm>minus|plus) (?P<n2>\\d+))?\\.', 句們[1])
    if not m1:
        return None
    if not (m1.group('n') or m1.group('k') or m1.group('n2')) or (m1.group('n') and m1.group('n2')):
        return None
    A, B = (_三七大名[m1.group(1).lower()], _三七大名[m1.group('b').lower()])
    if A == B:
        return None
    K = _三七倍(m1.group('k')) if m1.group('k') else Fraction(1)
    off = Fraction(0)
    if m1.group('n'):
        off = Fraction(m1.group('n')) * (1 if m1.group('dir').lower() == 'more' else -1)
    if m1.group('n2'):
        off = Fraction(m1.group('n2')) * (1 if m1.group('pm').lower() == 'plus' else -1)
    用 = 1 + (1 if m1.group('k') and m1.group('k')[0].isdigit() else 0) + (1 if m1.group('n') or m1.group('n2') else 0)
    if len(_三七數們(' '.join(句們[:2]))) != 用 or K == 1 or re.search('\\d', re.sub('\\bthe 2 ', '', 句們[2])):
        return None
    mq = re.fullmatch("(?i)(?:what is|find|determine|which is|what's) the (?:(sum)|(product)|" + 詞 + ')(?: of (?:the )?(?:2 )?(?:integers|numbers|them))?[?.]', 句們[2])
    if not mq:
        return None
    a0 = d if A == 'L' else 0
    b0 = d if B == 'L' else 0
    x = (K * b0 + off - a0) / (1 - K)
    if x.denominator != 1:
        return None
    if ('positive' in 修 or 'natural' in 修) and x <= 0:
        return None
    if ('whole' in 修 or 'non-negative' in 修) and x < 0:
        return None
    if 'even' in 修 and x % 2 != 0 or ('odd' in 修 and x % 2 != 1):
        return None
    小, 大 = (x, x + d)
    if mq.group(1):
        v, 說 = (小 + 大, f'和 ＝ {小} ＋ {大}')
    elif mq.group(2):
        v, 說 = (小 * 大, f'積 ＝ {小} × {大}')
    else:
        v = 大 if _三七大名[mq.group(3).lower()] == 'L' else 小
        說 = '大的' if v == 大 else '小的'
    名 = {'L': '大', 'S': '小'}
    return _三二結果(v, [f"短句：連續{('偶數' if 'even' in 修 else '奇數' if 'odd' in 修 else '整數')}：大 ＝ 小 ＋ {d}", f"短句：{名[A]} ＝ {K} × {名[B]} {('＋' if off >= 0 else '−')} {abs(off)}", f'解：小 ＝ {小}、大 ＝ {大}', f'所求：{說} ＝ {v}'])

def _三七反求起始(q):
    if not _三七開('三七反求起始'):
        return None
    句們 = _三六分句(q)
    if len(句們) < 3 or not 句們[-1].endswith('?'):
        return None
    ql = 句們[-1].lower()
    if re.search('\\d', ql) or not re.search('\\b(?:how much|what amount|how many dollars|what sum)\\b', ql) or (not re.search('\\b' + 概念詞.正規('起點·問句', 位置='英文讀解.起點錢問') + '\\b', ql)):
        return None
    前 = ' '.join(句們[:-1])
    if re.search('%|\\b(?:half|third|quarter|fifth|percent|twice|times|each|per|apiece|earned|earns|received|receives|got|gets|found|finds|sold|sells|won|wins|saved|gave|gives|given|lent|borrowed|refund|refunded|paid back|returned|more|less)\\b', 前, re.I):
        return None
    花, 剩 = ([], None)
    for s in 句們[:-1]:
        錢 = re.findall('(\\d+(?:\\.\\d+)?) dollars?\\b', s)
        全數 = _三七數們(s)
        if len(錢) != len(全數):
            return None
        if not 全數:
            if re.search('(?i)\\b(?:certain|unknown|some) (?:sum|amount) of (?:money|cash)\\b|\\bsome (?:money|cash)\\b|\\bwent shopping\\b', s):
                continue
            return None
        if re.search('(?i)\\b(?:some|several|a few|part of|all of|most of|the rest)\\b', s):
            return None
        if re.search('(?i)\\b(?:left|remained|remaining|remains|still had|still has|still have)\\b', s):
            if 剩 is not None or len(錢) != 1:
                return None
            剩 = Fraction(錢[0])
            continue
        if re.search('(?i)\\b(?:bought|buys|spent|spends|paid|pays|cost|costs|purchased|purchases)\\b', s):
            花 += [Fraction(n) for n in 錢]
            continue
        return None
    if 剩 is None or not 花:
        return None
    v = 剩 + sum(花)
    return _三二結果(v, [f"短句：花掉 {' ＋ '.join((str(x) for x in 花))}", f'短句：最後剩 {剩}', f'所求：一開始 ＝ {剩} ＋ {sum(花)} ＝ {v}'])

def _三七容量分數(q):
    if not _三七開('三七容量分數'):
        return None
    句們 = _三六分句(q)
    if len(句們) < 2:
        return None
    全 = re.sub('\\b(?:the|these|those|both|its|all) 2 (?=[a-z])', 'the ', ' '.join(句們))
    fr = re.findall('\\b(\\d+)/(\\d+) of (?:its |the |their )?(?:seating |full |total |maximum )?capacity\\b', 全)
    數 = _三七數們(全)
    if len(fr) != 2 or len([x for x in 數 if '/' in x]) != 2 or len(數) != 3:
        return None
    mC = re.search('\\b(?:seats|can (?:hold|carry|seat|fit|take)|holds|has (?:seats|room|space) for|has a capacity of|carries up to) (\\d+) ([a-z]+)', 句們[0])
    if not mC:
        return None
    X = _單(mC.group(2))
    ql = 句們[-1].lower()
    if not re.search('\\b(?:combined|in total|total|altogether|in all|both)\\b', ql):
        return None
    mq = re.search('how many ([a-z]+)|total number of ([a-z]+)', ql)
    if not mq or _單(mq.group(1) or mq.group(2)) != X:
        return None
    C = Fraction(mC.group(1))
    段 = [C * Fraction(int(a), int(b)) for a, b in fr]
    if any((x.denominator != 1 for x in 段)):
        return None
    v = sum(段)
    return _三二結果(v, [f'短句：容量 {C} {X}', f'短句：兩趟 {fr[0][0]}/{fr[0][1]} × {C} ＝ {段[0]}、{fr[1][0]}/{fr[1][1]} × {C} ＝ {段[1]}', f'所求：合計 ＝ {v}'])

def _三七已會剩天(q):
    if not _三七開('三七已會剩天'):
        return None
    句們 = _三六分句(q)
    if len(句們) < 3 or not 句們[-1].endswith('?'):
        return None
    全 = ' '.join(句們)
    數 = _三七數們(全)
    mp = re.search('\\b(\\d+(?:\\.\\d+)?)\\s*(?:%|percent)', 全)
    md = re.search('\\b(?:in|over|within|with) (\\d+) days\\b|\\b(\\d+) days (?:left|remaining)\\b', 全)
    if len(數) != 3 or not mp or (not md):
        return None
    P句 = next((s for s in 句們 if mp.group(0) in s))
    if not re.search('(?i)\\b(?:already|familiar|knows|know)\\b', P句) or 'of' not in P句:
        return None
    if not re.search('(?i)\\b(?:the rest|remaining|the remainder|all the other|the other)\\b', 全):
        return None
    ql = 句們[-1].lower()
    if not re.search('\\bhow many\\b', ql) or not re.search('\\b(?:daily|per day|each day|a day|every day)\\b', ql):
        return None
    D = Fraction(md.group(1) or md.group(2))
    P = Fraction(mp.group(1))
    剩數 = [x for x in 數 if x not in (mp.group(1), md.group(1) or md.group(2))]
    if len(剩數) != 1:
        return None
    N = Fraction(剩數[0])
    v = N * (1 - P / 100) / D
    if not _三七整(v):
        return None
    return _三二結果(v, [f'短句：全部 {N}；已會 {P}% → 剩 {N * (1 - P / 100)}', f'所求：{D} 天平均 ＝ {N * (1 - P / 100)} ÷ {D} ＝ {v}'])

def _三七時換(n, u, 到):
    return Fraction(n) * 單位換算.倍(u, 到)

def _三七率目標剩(q):
    if not _三七開('三七率目標剩'):
        return None
    句們 = _三六分句(q)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    問句 = 句們[-1]
    i問 = 問句.lower().find('how many')
    if i問 < 0:
        return None
    前 = ' '.join(句們[:-1] + [問句[:i問]])
    句們 = 句們[:-1] + [問句[i問:]]
    人們 = set(re.findall('\\b[A-Z][a-z]+\\b', 前 + ' ' + 句們[-1])) - {'If', 'How', 'Every', 'Each', 'The', 'A', 'An', 'There', 'He', 'She', 'They', 'His', 'Her', 'It', 'Its', 'In', 'On', 'At', 'After', 'Before', 'Then', 'When', 'What', 'His', 'Their'}
    if len(人們) > 1:
        return None
    前 = re.sub('\\b(for|in|within|spends|spend|spent|exactly) (?:an|one) (hour|minute)\\b', '\\1 1 \\2', 前)
    mr = re.search('\\b(\\d+(?:\\.\\d+)?) ((?:[a-z]+ ){0,2}[a-z]+) (?:per|every|each|a|an) (minute|hour)\\b', 前) or re.search('\\b(?:Every|Each|every|each) (minute|hour), [^.]*?\\b(\\d+(?:\\.\\d+)?) ((?:[a-z]+ ){0,2}[a-z]+)', 前)
    if not mr:
        return None
    if mr.re.pattern.startswith('\\b(?:Every'):
        R, 率單 = (Fraction(mr.group(2)), mr.group(1))
        率數 = mr.group(2)
    else:
        R, 率單 = (Fraction(mr.group(1)), mr.group(3))
        率數 = mr.group(1)
    mt = [m for m in re.finditer('\\b(\\d+(?:\\.\\d+)?) (hours?|minutes?)\\b', 前)]
    if len(mt) != 1:
        return None
    H = _三七時換(mt[0].group(1), mt[0].group(2), 率單)
    數 = _三七數們(前)
    其他 = list(數)
    for x in (率數, mt[0].group(1)):
        if x in 其他:
            其他.remove(x)
    if len(其他) != 1 or len(數) != 3:
        return None
    T = Fraction(其他[0])
    ql = 句們[-1].lower()
    mq = re.search('how many ((?:[a-z]+ ){0,2}[a-z]+?) (?:does|do|will|did|must|are|is|would|remain|stay)\\b', ql)
    if not mq or not re.search('\\b(?:still|left|remain|remaining|owe|owes|unfinished|un[a-z]+ed)\\b', ql) or re.search('\\d', ql):
        return None
    mT = re.search('\\b' + re.escape(其他[0]) + '[ -]((?:[a-z]+ ){0,3})', 前 + ' ')
    if not mT or _單(mq.group(1).split()[-1]) not in [_單(w) for w in mT.group(1).split()]:
        return None
    率物 = (mr.group(3) if mr.re.pattern.startswith('\\b(?:Every') else mr.group(2)).split()[-1]
    if _單(率物) != _單(mq.group(1).split()[-1]):
        return None
    v = T - R * H
    if not _三七整(v):
        return None
    return _三二結果(v, [f'短句：每 {率單} {R} 個；做 {mt[0].group(1)} {mt[0].group(2)} ＝ {H} {率單} → {R * H}', f'短句：目標 {T}', f'所求：還剩 ＝ {T} − {R * H} ＝ {v}'])

def _三七舊換新(q):
    if not _三七開('三七舊換新'):
        return None
    句們 = _三六分句(q)
    if len(句們) < 3 or not 句們[-1].endswith('?'):
        return None
    全 = ' '.join(句們[:-1])
    mk = list(re.finditer('\\b(?:(\\d+(?:\\.\\d+)?) times|twice|double|triple|thrice)\\b', 全))
    if len(mk) != 1 or re.search('(?i)\\b(?:half|percent|discount)\\b|%', 全):
        return None
    K = _三七倍(mk[0].group(0))
    頭 = 全.rfind('.', 0, mk[0].start()) + 1
    尾 = 全.find('.', mk[0].end())
    尾 = len(全) if 尾 < 0 else 尾
    if not re.search('(?i)\\b(?:new|replacement|upgraded|newer)\\b', 全[頭:尾]) or not re.search('(?i)\\b(?:old|older|previous|former|earlier|original)\\b', 全[mk[0].end():尾]):
        return None
    rest = 全[:mk[0].start()] + 全[mk[0].end():]
    錢 = list(re.finditer('(\\d+(?:\\.\\d+)?) dollars?\\b', rest))
    if len(錢) != 2 or len(_三七數們(rest)) != 2:
        return None
    S = O = None
    前尾 = 0
    for m in 錢:
        境 = rest[前尾:m.start()].lower()
        前尾 = m.end()
        if re.search('\\b(?:still owes|owes|owed|unpaid balance|balance of|still needed to pay|still needs to pay|left to pay|remaining balance|still had to pay|still has to pay)\\b', 境):
            if O is not None:
                return None
            O = Fraction(m.group(1))
        elif re.search('\\b(?:sold|sells|traded in|traded|received|got|for selling|trade-in)\\b', 境):
            if S is not None:
                return None
            S = Fraction(m.group(1))
        else:
            return None
    if S is None or O is None:
        return None
    ql = 句們[-1].lower()
    if not re.search('\\b(?:price|cost|costs|cost of|worth|pay)\\b', ql) or not re.search('\\b(?:old|original|former|previous|earlier|older)\\b', ql) or re.search('\\bnew\\b', ql):
        return None
    v = (S + O) / K
    if v <= 0:
        return None
    return _三二結果(v, [f'短句：新 ＝ {K} × 舊', f'短句：舊的賣得 {S} 拿去付新的，還欠 {O} → 新 ＝ {S + O}', f'所求：舊 ＝ {S + O} ÷ {K} ＝ {v}'])

def _三七免費(q):
    if not _三七開('三七免費'):
        return None
    句們 = _三六分句(q)
    if not 句們[-1].endswith('?'):
        return None
    全 = ' '.join(句們[:-1])
    if len(_三七數們(' '.join(句們))) != 3 or re.search('(?i)\\b(?:discount|off|tax|tip|fee|percent|half)\\b|%', 全):
        return None
    mp = re.search('\\b(\\d+) ((?:[a-z]+ )?[a-z]+) (?:at|for) (\\d+(?:\\.\\d+)?) dollars (?:per [a-z]+|each|apiece|an? [a-z]+)\\b', 全)
    mf = re.search('\\b(\\d+) ((?:[a-z]+ )?[a-z]+) (?:are |is |come |comes |were |was )?(?:provided |given |included |thrown in )?(?:free(?: of (?:cost|charge))?|at no (?:extra )?(?:charge|cost)|for free)\\b', 全)
    if re.search('(?i)\\bcomplimentary\\b', 全):
        return None
    if not (mp and mf) or mp.start() == mf.start():
        return None
    ql = 句們[-1].lower()
    if not re.fullmatch('how much (?:money )?(?:does|did|will) [a-z]+ (?:pay|spend)(?: in total| altogether)?\\?|what is the total cost\\?', ql):
        return None
    v = Fraction(mp.group(1)) * Fraction(mp.group(3))
    return _三二結果(v, [f'短句：{mp.group(1)} × {mp.group(3)} ＝ {v}', f'短句：{mf.group(1)} {mf.group(2)} 不收錢（0 元）', f'所求：付 {v}'])

def _三七三點距離(q):
    if not _三七開('三七三點距離'):
        return None
    s = ' '.join(_三六分句(q))
    sl = s.lower()
    m0 = re.search('\\bpast 3 ([a-z]+)\\b', sl)
    m1 = re.search('the distance between the first ([a-z]+) and the second ([a-z]+) is (\\d+(?:\\.\\d+)?) (miles?|kilometers?|km|meters?|feet)\\b', sl)
    m2 = re.search('the distance between the second ([a-z]+) and the third ([a-z]+) is (\\d+(?:\\.\\d+)?)\\s*(?:%|percent) (longer|shorter) than the distance between the first 2 ([a-z]+)\\b', sl)
    m3 = re.search('the distance from (?:his|her|their|the|my) [a-z]+ to the first ([a-z]+) and (?:from )?the last ([a-z]+) to the [a-z]+ is the same, (\\d+(?:\\.\\d+)?) (miles?|kilometers?|km|meters?|feet)\\b', sl)
    if not (m0 and m1 and m2 and m3):
        return None
    X = _單(m0.group(1))
    if any((_單(w) != X for w in (m1.group(1), m1.group(2), m2.group(1), m2.group(2), m2.group(5), m3.group(1), m3.group(2)))) or _單(m1.group(4)) != _單(m3.group(4)):
        return None
    if len(_三七數們(s)) != 5 or not re.search('\\b(?:how long|how many (?:miles|kilometers|km|meters|feet)|how far|what is the (?:total )?distance)\\b', (句 := (sl.split('.')[-1] or sl))):
        return None
    a, p, d = (Fraction(m1.group(3)), Fraction(m2.group(3)), Fraction(m3.group(3)))
    b = a * (1 + p / 100) if m2.group(4) == 'longer' else a * (1 - p / 100)
    v = 2 * d + a + b
    return _三二結果(v, [f"短句：第一→第二 {a}；第二→第三 ＝ {a} × (1 {('＋' if m2.group(4) == 'longer' else '−')} {p}%) ＝ {b}", f'短句：起點→第一 ＝ 最後→終點 ＝ {d}', f'所求：全程 ＝ {d} ＋ {a} ＋ {b} ＋ {d} ＝ {v}'])

def _三七百分缺席(q):
    if not _三七開('三七百分缺席'):
        return None
    句們 = _三六分句(q)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    全 = ' '.join(句們)
    if len(_三七數們(全)) != 2:
        return None
    mp = re.search("\\b(\\d+(?:\\.\\d+)?)\\s*(?:%|percent) of (?:the |those |all )?(?:[a-z]+ ){0,2}?(?:will|might|may|would|could|are expected to|are likely to|usually)? ?(?:not (?:attend|show up|come|turn up)|n't (?:attend|show up|come)|be absent|be no-shows|cancel|miss (?:it|the [a-z]+))\\b", 全)
    if not mp:
        mp = re.search("\\b(\\d+(?:\\.\\d+)?)\\s*(?:%|percent) of (?:the |those |all )?(?:[a-z]+ ){0,2}?(?:won't|will not|might not|may not) (?:attend|show up|come|turn up)\\b", 全)
    if not mp:
        return None
    ns = [x for x in _三七數們(全) if x != mp.group(1)]
    if len(ns) != 1:
        return None
    ql = 句們[-1].lower()
    if re.search('\\b(?:not|absent|miss|cancel|no-show)\\b', ql) or not re.search('\\b(?:arrive|attend|show up|come|turn up|participants|attendees|guests|present)\\b', ql) or (not re.search('\\bhow many\\b|\\bnumber of\\b', ql)):
        return None
    N, P = (Fraction(ns[0]), Fraction(mp.group(1)))
    v = N * (1 - P / 100)
    if not _三七整(v):
        return None
    return _三二結果(v, [f'短句：{N}；預估 {P}% 不來', f'所求：會來 ＝ {N} × (1 − {P}%) ＝ {v}'])

def _三七加班(q):
    if not _三七開('三七加班'):
        return None
    句們 = _三六分句(q)
    if len(句們) < 2 or ('?' not in 句們[-1] and (not re.match('(?i)(?:if [^,]+, )?(?:calculate|find|determine|compute)\\b', 句們[-1]))):
        return None
    全 = ' '.join(句們)
    if len(_三七數們(全)) != 4:
        return None
    mB = re.search('(\\d+(?:\\.\\d+)?) dollars (?:for|per) (?:a |an |every |each )?(?:standard |normal |regular |full )?(?:week of (\\d+) hours|(\\d+)-hour (?:work )?week)', 全) or re.search('(\\d+(?:\\.\\d+)?) dollars (?:if|when) (?:he|she|they|[A-Z][a-z]+) works? (?:for )?()(\\d+) hours (?:a|per|each|every) (?:week|day)', 全)
    mr = re.search('(\\d+(?:\\.\\d+)?) dollars(?: extra| more)? (?:for|per) (?:each|every|an|any) (?:additional |extra |overtime )?hour(?: of overtime)?(?:[a-z ]*?\\b(?:beyond|over|past|after) that\\b| (?:he|she|they) (?:puts in|stays|works))?', 全)
    if not (mB and mr):
        return None
    if not re.search('\\b(?:additional|extra|overtime|beyond|plus)\\b', 全[mB.end():mr.end() + 40]):
        return None
    mH = [m for m in re.finditer('\\b(\\d+(?:\\.\\d+)?) hours\\b', 全[mr.end():])]
    if len(mH) != 1:
        return None
    B, H0, r, H = (Fraction(mB.group(1)), Fraction(mB.group(2) or mB.group(3)), Fraction(mr.group(1)), Fraction(mH[0].group(1)))
    ql = 句們[-1].lower()
    if not re.search('\\b(?:total pay|total earnings|earn|earned|earnings|paid|pay|income|salary)\\b', ql) or H < H0:
        return None
    v = B + (H - H0) * r
    return _三二結果(v, [f'短句：{H0} 小時內固定 {B}；超過的每小時 {r}', f'短句：做 {H} 小時 → 超過 {H - H0}', f'所求：{B} ＋ {H - H0} × {r} ＝ {v}'])

def _三七整箱(q):
    if not _三七開('三七整箱'):
        return None
    句們 = _三六分句(q)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    全 = ' '.join(句們)
    數 = _三七數們(全)
    ql = 句們[-1].lower()
    if len(數) == 3 and re.search('\\b(?:left|remain|remaining)\\b', ql):
        m0 = re.search('\\b(\\d+) ((?:[a-z]+ )?[a-z]+)\\.', 句們[0])
        m1 = re.fullmatch('(?:Each|Every|One|A|An) (?:[a-z]+ )?([a-z]+) (?:holds|fits|contains|can hold|can fit) (\\d+) ([a-z]+)\\.', 句們[1]) if len(句們) == 4 else None
        m2 = re.search('\\bfills (?:exactly |only )?(\\d+) (?:full )?([a-z]+)\\b', 句們[2]) if len(句們) == 4 else None
        mq2 = re.search('how many (?:[a-z]+ )?([a-z]+) are (?:left|remaining)\\b', ql)
        if m0 and m1 and m2 and mq2 and (_單(m1.group(3)) == _單(m0.group(2).split()[-1]) == _單(mq2.group(1))) and (_單(m2.group(2)) == _單(m1.group(1))):
            v = Fraction(m0.group(1)) - Fraction(m2.group(1)) * Fraction(m1.group(2))
            if v >= 0:
                return _三二結果(v, [f'短句：{m0.group(1)} 個；每個 {_單(m1.group(1))} 裝 {m1.group(2)}；裝滿 {m2.group(1)} 個', f'所求：剩 ＝ {m0.group(1)} − {m2.group(1)}×{m1.group(2)} ＝ {v}'])
        return None
    if len(數) != 2 or re.search('[./]', ''.join(數)):
        return None
    mN = re.search('\\b(\\d+) ([a-z]+)(?: ([a-z]+))?', 全)
    if not mN or mN.group(1) != 數[0]:
        return None
    N = int(數[0])
    X = _單(mN.group(2))
    X2 = _單(mN.group(3)) if mN.group(3) else None
    mk = re.search('\\b(?:every|each) ([a-z]+)(?: [a-z]+){0,3}? (?:fits|holds|contains)(?: exactly| only| up to)? (\\d+) ([a-z]+)\\b', 全[mN.end():]) or re.search('\\b([a-z]+) (?:that )?(?:each |)(?:fit|fits|hold|holds|holding|contain|contains)(?: exactly| only| up to)? (\\d+) ([a-z]+)\\b', 全[mN.end():])
    if mk and _單(mk.group(3)) == X2:
        X = X2
    mq = re.search('how many ([a-z]+) (?:will be|are|end up|can be|would be|will end up|get)(?: being)? (?:completely|entirely|totally|fully)? ?(?:full|filled)\\b', ql)
    if mk and mq:
        Y, k = (_單(mk.group(1)), int(mk.group(2)))
        if _單(mk.group(3)) != X or _單(mq.group(1)) != Y or k == 0:
            return None
        v = Fraction(N // k)
        return _三二結果(v, [f'短句：{N} {X}，每個 {Y} 裝 {k}', f'所求：裝滿的 {Y} ＝ ⌊{N} ÷ {k}⌋ ＝ {v}'])
    import 規則語言 as _規語
    mk = re.search('\\b(?:' + _規語.編譯('移轉·放入動詞') + '|' + _規語.編譯('均分·平分動詞') + ') (?:them|it|the [a-z]+) (?:equally|evenly) (?:in|into|among|between|on) (\\d+) (?:[a-z]+ )?([a-z]+)\\b', 全)
    mq = re.search("how many ([a-z]+) (?:will|would|do|does)(?: not|n't) fit(?: (?:evenly|equally)\\b| (?:in|into) (?:a|an|the) [a-z]+\\?)|how many ([a-z]+) (?:will be|are|would be) left over\\b", ql)
    if mk and mq and (_單(mq.group(1) or mq.group(2)) in (X, X2)):
        k = int(mk.group(1))
        if k == 0:
            return None
        v = Fraction(N % k)
        return _三二結果(v, [f'短句：{N} {X} 平均放進 {k} 個', f'所求：放不平均剩下 ＝ {N} mod {k} ＝ {v}'])
    return None

def _三七分組補(q):
    if not _三七開('三七分組補'):
        return None
    句們 = _三六分句(q)
    if len(句們) < 3 or not 句們[-1].endswith('?'):
        return None
    全 = ' '.join(句們[:-1])
    ql = 句們[-1].lower()
    mc = re.match('(?i)if (.+?), (how many .*)$', 句們[-1])
    if mc:
        全, ql = (f'{全} {mc.group(1)}.', mc.group(2).lower())
    mq = re.search('how many ([a-z]+) (?:were|was|are|is|went|got) (?:in|on|at|assigned to|placed on|placed in|put in|sent to|given to) the (fifth|last|remaining|final|sixth|fourth|third|other) ([a-z]+)', ql)
    if not mq:
        return None
    X, Y = (_單(mq.group(1)), _單(mq.group(3)))
    mG = re.search('\\b(?:into|onto|among|between|across|in) (\\d+) ((?:[a-z]+ ){0,2}[a-z]+)\\b', 全)
    if not mG or Y not in [_單(w) for w in mG.group(2).split()]:
        return None
    G = int(mG.group(1))
    mT = re.search('\\b(?:there (?:were|are) )?(\\d+) ([a-z]+) (?:in all|in total|altogether|total)\\b', 全, re.I) or re.search('\\b(\\d+) (?:total|in total) ([a-z]+)\\b', 全) or re.search('\\b(\\d+) (?:[a-z]+ ){0,2}?([a-z]+) (?:onto|into|among|between|across) ' + mG.group(1) + '\\b', 全)
    if not mT or _單(mT.group(2)) != X:
        return None
    數 = _三七數們(全)
    其他 = list(數)
    for x in (mG.group(1), mT.group(1)):
        其他.remove(x)
    if len(其他) != G - 1 or any(('/' in x or '.' in x for x in 其他)):
        return None
    for x in 其他:
        if not re.search('\\b' + x + '(?: ([a-z]+))?\\b', 全):
            return None
        m = re.search('\\b' + x + ' ([a-z]+)', 全[:mG.start()] + 全[mG.end():])
        if m and _單(m.group(1)) not in (X,) and (m.group(1) not in ('and',)):
            return None
    v = Fraction(mT.group(1)) - sum((Fraction(x) for x in 其他))
    if v < 0:
        return None
    return _三二結果(v, [f'短句：全部 {mT.group(1)} {X} 分成 {G} {Y}', f"短句：列出 {' ＋ '.join(其他)} ＝ {sum((Fraction(x) for x in 其他))}", f'所求：{mq.group(2)} {Y} ＝ {mT.group(1)} − {sum((Fraction(x) for x in 其他))} ＝ {v}'])

def _三七兩段賣利潤(q):
    if not _三七開('三七兩段賣利潤'):
        return None
    s = ' '.join(_三六分句(q))
    if len(_三七數們(s)) != 5:
        return None
    mC = re.search('\\b(?:pays|spends|spent|paid|uses|used) (\\d+(?:\\.\\d+)?) dollars (?:for|on) [a-z ]+? to (?:produce|make|create|build|bake|prepare|craft) (\\d+) (?:[a-z]+ )??([a-z]+)(?= of | for |\\.|,| and )', s)
    m1 = re.search('\\bsells (\\d+) (?:[a-z]+ )?([a-z]+) (?:at|for) (\\d+(?:\\.\\d+)?) dollars (?:apiece|each)\\b', s)
    m2 = re.search('\\bsells the (?:remaining|leftover|rest of the|other) (?:[a-z]+ )?(?:[a-z]+ )?(?:at|for) (\\d+(?:\\.\\d+)?) dollars (?:apiece|each)\\b|\\bsells the rest (?:at|for) (\\d+(?:\\.\\d+)?) dollars (?:apiece|each)\\b', s)
    if not (mC and m1 and m2) or not re.search('\\bprofit\\b', s.lower().split('.')[-1] if s.endswith('?') else ''):
        return None
    if _單(m1.group(2)) != _單(mC.group(3)):
        return None
    C, N, n1, p1 = (Fraction(mC.group(1)), Fraction(mC.group(2)), Fraction(m1.group(1)), Fraction(m1.group(3)))
    p2 = Fraction(m2.group(1) or m2.group(2))
    if n1 > N:
        return None
    v = n1 * p1 + (N - n1) * p2 - C
    return _三二結果(v, [f'短句：成本 {C}，做 {N} 個', f'短句：{n1} × {p1} ＝ {n1 * p1}；剩 {N - n1} × {p2} ＝ {(N - n1) * p2}', f'所求：利潤 ＝ {n1 * p1 + (N - n1) * p2} − {C} ＝ {v}'])
_三七量詞 = '(?:cups?|tablespoons?|teaspoons?|grams?|ounces?|pounds?|liters?|spoons?|scoops?|pints?|quarts?)'

def _三七食譜差(q):
    if not _三七開('三七食譜差'):
        return None
    句們 = _三六分句(q)
    if len(句們) < 3 or not 句們[-1].endswith('?'):
        return None
    全 = ' '.join(句們[:-1])
    mr = re.search('\\b(?:calls for|needs|requires|uses) (\\d+(?:\\.\\d+)?) (' + _三七量詞 + ') of ([a-z]+(?: [a-z]+)?) and (\\d+(?:\\.\\d+)?) (' + _三七量詞 + ') of ([a-z]+(?: [a-z]+)?)[.,]', 全)
    if not mr or _單(mr.group(2)) != _單(mr.group(5)):
        return None
    要 = {mr.group(3): Fraction(mr.group(1)), mr.group(6): Fraction(mr.group(4))}
    加 = {k: Fraction(0) for k in 要}
    用 = 2
    for m in re.finditer('\\balready (?:added|put in|poured in|mixed in|used|measured) (\\d+(?:\\.\\d+)?) (' + _三七量詞 + ') of ([a-z]+(?: [a-z]+)?)[.,]', 全):
        if m.group(3) not in 加 or _單(m.group(2)) != _單(mr.group(2)):
            return None
        加[m.group(3)] += Fraction(m.group(1))
        用 += 1
    if 用 == 2 or 用 != len(_三七數們(' '.join(句們))):
        return None
    mq = re.search('how many more ' + _三七量詞 + ' of ([a-z]+(?: [a-z]+)?) than (?:' + _三七量詞 + ' of )?([a-z]+(?: [a-z]+)?) (?:does|do|will|must|should)', 句們[-1].lower())
    if not mq or mq.group(1) not in 要 or mq.group(2) not in 要 or (mq.group(1) == mq.group(2)):
        return None
    a = 要[mq.group(1)] - 加[mq.group(1)]
    b = 要[mq.group(2)] - 加[mq.group(2)]
    v = a - b
    if a < 0 or b < 0 or v < 0:
        return None
    return _三二結果(v, [f'短句：{mq.group(1)} 還要 {要[mq.group(1)]} − {加[mq.group(1)]} ＝ {a}', f'短句：{mq.group(2)} 還要 {要[mq.group(2)]} − {加[mq.group(2)]} ＝ {b}', f'所求：{a} − {b} ＝ {v}'])

def _三七前後加(q):
    if not _三七開('三七前後加'):
        return None
    句們 = _三六分句(q)
    if len(句們) != 3 or not 句們[-1].endswith('?'):
        return None
    s0 = re.sub('^(?:\\d+|one|two|a few) (?:days?|weeks?|months?|years?) ago, |^(?:Last|Yesterday|This) [a-z]*,? ?', '', 句們[0])
    全 = ' '.join([s0] + 句們[1:])
    if len(_三七數們(全)) != 2:
        return None
    m1 = re.search('\\b(?:held|contained|had|holds|contains|has) (\\d+) ([a-z]+)\\.$', s0)
    m2 = re.search('\\b(?:added|put|placed|tossed|dropped) (?:some |more |the )?([a-z]+)\\b.*\\b(?:now (?:holds|contains|has|had|held|contained)|(?:holds|contains|has) (?:now|in total)) (\\d+) ([a-z]+)\\.$', 句們[1])
    if not (m1 and m2) or not _單(m1.group(2)) == _單(m2.group(1)) == _單(m2.group(3)):
        return None
    mq = re.search('how many ([a-z]+) did [a-z]+ (?:buy|bake|add|make|pick|put|get|bring|collect|place)', 句們[-1].lower())
    if not mq or _單(mq.group(1)) != _單(m1.group(2)):
        return None
    v = Fraction(m2.group(2)) - Fraction(m1.group(1))
    if v < 0:
        return None
    return _三二結果(v, [f'短句：之前 {m1.group(1)}；現在 {m2.group(2)}', f'所求：加進去的 ＝ {m2.group(2)} − {m1.group(1)} ＝ {v}'])

def _三七需缺(q):
    if not _三七開('三七需缺'):
        return None
    句們 = _三六分句(q)
    if len(句們) != 3 or not 句們[-1].endswith('?'):
        return None
    全 = ' '.join(句們)
    if len(_三七數們(全)) != 2:
        return None
    ql = 句們[-1].lower()
    m1 = re.search('\\b(?:has|had|have|contains) (\\d+(?:\\.\\d+)?) dollars\\b|\\b(\\d+(?:\\.\\d+)?) dollars (?:in (?:it|her|his|their) [a-z ]*?|saved)', 句們[0])
    m2 = re.search('\\b(?:wants|plans|hopes|needs|would like) to (?:buy|purchase|get) (?:a|an|the) [a-z ]+? (?:that|which) costs (\\d+(?:\\.\\d+)?) dollars\\b', 句們[1])
    if m1 and m2 and re.fullmatch('how much more money (?:does|do) [a-z]+ need(?: to save)?\\?', ql):
        N, C = (Fraction(m1.group(1) or m1.group(2)), Fraction(m2.group(1)))
        v = C - N
        if v < 0:
            return None
        return _三二結果(v, [f'短句：有 {N}；要買的 {C}', f'所求：還差 {C} − {N} ＝ {v}'])
    m1 = re.search('\\b(\\d+) ([a-z]+) (?:signed up|registered|waiting|in line|enrolled)\\b', 句們[0])
    m2 = re.search('\\bcan (?:only )?(?:accommodate|hold|seat|fit|take) (\\d+) ([a-z]+) at a time\\b', 句們[1])
    if m1 and m2 and (_單(m1.group(2)) == _單(m2.group(2))):
        mq = re.search('how many ([a-z]+) (?:will|would) (?:have to|need to) wait\\b', ql)
        if not mq or _單(mq.group(1)) != _單(m1.group(2)):
            return None
        v = Fraction(m1.group(1)) - Fraction(m2.group(1))
        if v < 0:
            return None
        return _三二結果(v, [f'短句：{m1.group(1)} 人；一次 {m2.group(1)}', f'所求：要等 ＝ {v}'])
    return None

def _三七屬性差(q):
    if not _三七開('三七屬性差'):
        return None
    句們 = _三六分句(q)
    if len(句們) != 3 or not 句們[-1].endswith('?'):
        return None
    值 = {}
    for s in 句們[:2]:
        m = re.fullmatch('(?:The|A) ([a-z]+(?: [a-z]+)?) (?:is|was) (?:traveling|travelling|moving|going|running|driving|flying|cruising) at (\\d+(?:\\.\\d+)?) ([a-z ]+?)\\.', s)
        if not m or m.group(1) in 值:
            return None
        值[m.group(1)] = (Fraction(m.group(2)), m.group(3))
    mq = re.fullmatch('how (?:much|many [a-z ]+?) (slower|faster) is the ([a-z]+(?: [a-z]+)?) than the ([a-z]+(?: [a-z]+)?)\\?', 句們[2].lower())
    if not mq or mq.group(2) not in 值 or mq.group(3) not in 值 or (值[mq.group(2)][1] != 值[mq.group(3)][1]):
        return None
    a, b = (值[mq.group(2)][0], 值[mq.group(3)][0])
    v = b - a if mq.group(1) == 'slower' else a - b
    if v <= 0:
        return None
    return _三二結果(v, [f'短句：{mq.group(2)} {a}、{mq.group(3)} {b}', f'所求：{mq.group(1)} ＝ {v}'])

def _三七容器分數用(q):
    if not _三七開('三七容器分數用'):
        return None
    句們 = _三六分句(q)
    if len(句們) != 3 or not 句們[-1].endswith('?'):
        return None
    m0 = re.fullmatch('(?:A|An|The) (?:[a-z]+ )?([a-z]+) (?:contains|has|holds|had|held|contained) (\\d+(?:\\.\\d+)?) ([a-z]+) of ([a-z]+)\\.', 句們[0])
    if not m0:
        return None
    C, T, U, X = (m0.group(1), Fraction(m0.group(2)), _單(m0.group(3)), m0.group(4))
    m1 = re.fullmatch('(?:A|An|The) [a-z]+ (?:consumes|uses|applies|takes|drains|removes|pours out|spends) (' + _三五分式 + ') of the ' + X + ' (?:for|to|on|into) (?:the )?[a-z ]+? and (\\d+(?:\\.\\d+)?) ([a-z]+) (?:for|to|on|into) (?:the )?[a-z ]+\\.', 句們[1])
    if not m1 or _單(m1.group(3)) != U:
        return None
    f = _三五分數(m1.group(1).replace('-', ' '))
    if f is None or len(_三七數們(' '.join(句們))) != 2:
        return None
    mq = re.search('how many ([a-z]+) of ' + X + ' (?:remain|are left|is left|are still) in the ' + C + '\\b', 句們[2].lower())
    if not mq or _單(mq.group(1)) != U:
        return None
    v = T - T * f - Fraction(m1.group(2))
    if v < 0:
        return None
    return _三二結果(v, [f'短句：{C} 有 {T} {U}', f'短句：用掉 {m1.group(1)} × {T} ＝ {T * f}，再用 {m1.group(2)}', f'所求：剩 ＝ {v}'])

def _三八開(名):
    return os.environ.get('英文讀解_三八無') != '1' and 開(名)
_三八期詞 = {'daily': 'day', 'nightly': 'night', 'weekly': 'week', 'monthly': 'month', 'hourly': 'hour', 'yearly': 'year', 'annually': 'year'}
_三八干擾 = '(?:aged|ages|ages of) \\d+ (?:to|through|and) \\d+|between \\d+ and \\d+ years old|\\d+ to \\d+ years old|\\d+-\\d+ years old'

def _三八期(w):
    w = w.lower().strip()
    if w in _三八期詞:
        return _三八期詞[w]
    m = re.fullmatch('(?:every|each|per|a|an|on every|on each) ([a-z]+)', w)
    return _單(m.group(1)) if m else None
_三八月 = '(?:January|February|March|April|May|June|July|August|September|October|November|December|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)'
_三八背景時 = re.compile(',?\\s+(?:so far(?: this (?:year|month|week|season|semester))?|by (?:the end of )?(?:' + _三八月 + '|the end of the (?:year|month|week|season))|this (?:season|semester|summer|winter|spring|fall|autumn))(?=[.!,])')
_三八量詞 = '\\b(?:half|all|rest|remaining|some|none|each|every|more|less|fewer|twice|double|triple|third|quarter|fourth|fifth|percent|dozen|pair|both|another|left|times)\\b'
_三八剝中 = []

def _三八剝背景(q):
    句們 = 題文正規.切句(q.strip(), '舊')
    if len(句們) < 2:
        return q
    if len(句們) >= 3 and (not re.search('\\d', EJ.數字詞(句們[0]))) and (not re.search(_三八量詞, 句們[0], re.I)) and re.match('(?:After|When|While|During|Upon|On|At|In)\\b.*\\b(?:went|goes|go|arrived|arrives|got|getting|visited|visiting|traveled|travelled)\\b', 句們[0]):
        句們 = 句們[1:]
    新 = [_三八背景時.sub('', s) for s in 句們[:-1]]
    return ' '.join(新 + [句們[-1]])

def _三八同動(sv, qv):
    根 = {qv}
    if qv.endswith('ied'):
        根.add(qv[:-3] + 'y')
    if qv.endswith('ed'):
        根 |= {qv[:-1], qv[:-2]}
        if len(qv) >= 5 and qv[-3] == qv[-4]:
            根.add(qv[:-3])
    for r in 根:
        if sv in (r, r + 's', r + 'es') or (r.endswith('y') and sv == r[:-1] + 'ies'):
            return True
    return False

def _三八期率乘(q):
    if not _三八開('三八期率乘'):
        return None
    句們 = _三六分句(q)
    if len(句們) != 2 or not 句們[1].endswith('?'):
        return None
    s0 = 句們[0]
    干 = re.findall(_三八干擾, s0)
    s0c = re.sub(_三八干擾, '§', s0)
    if len(_三七數們(s0c)) != 1 or len(_三七數們(句們[1])) != 1:
        return None
    if re.search('\\b(?:more|less|fewer|extra|except|half|twice|double|skips?|skipped|but|each of)\\b', (s0c + ' ' + 句們[1]).lower()):
        return None
    mq = re.fullmatch('how many ((?:[a-z]+ ){0,2}?[a-z]+) (?:does|did|will|can|could|would) ([a-z]+) (?:have )?([a-z]+)(?: in total| altogether| in all)? (?:in|over|during|after|within|across|for|in the next|over the next|over the course of) (\\d+) ([a-z]+)(?: in total| altogether| in all)?\\?', 句們[1].lower())
    if not mq:
        return None
    X, P, qv, M, qu = (mq.group(1), mq.group(2), mq.group(3), Fraction(mq.group(4)), mq.group(5))
    if not re.search(f'\\b{P}\\b', s0c.lower()):
        return None
    m = re.search(f'\\b([a-z]+) (\\d+) {re.escape(X)}\\b', s0c.lower())
    if not m:
        return None
    sv = m.group(1)
    if not _三八同動(sv, qv):
        return None
    後 = s0c.lower()[m.end():]
    mp = re.match(' (daily|nightly|weekly|monthly|hourly|yearly|annually|every day|each day|per day|a day|(?:every|each|per|on every|on each) [a-z]+)\\b', 後)
    mpre = re.match('(?:every|each|on every|on each) ([a-z]+),', s0c.lower())
    if bool(mp) == bool(mpre):
        return None
    期 = _三八期(mp.group(1)) if mp else _單(mpre.group(1))
    if 期 is None or 期 != _單(qu):
        return None
    N = Fraction(m.group(2))
    v = N * M
    步 = [f'短句：{P} 每 {期} {sv} {N} {X}', f'所求：{M} 個 {期} ＝ {N} × {M} ＝ {v}']
    if 干:
        步.insert(1, '【未用：干擾】' + '、'.join(干))
    return _三二結果(v, 步)
_三八動 = '(?:hiked|walked|rode|ran|drove|traveled|travelled|went|cycled|biked|swam|jogged|covered|sailed|flew|paddled|skated|moved|marched|rowed|climbed)'
_三八距單 = {'mile', 'kilometer', 'kilometre', 'km', 'meter', 'metre', 'block', 'foot', 'yard', 'lap'}

def _三八路程剩(q):
    if not _三八開('三八路程剩'):
        return None
    句們 = _三六分句(q)
    if len(句們) < 3 or not 句們[-1].endswith('?'):
        return None
    全 = ' '.join(句們)
    if re.search('\\b(?:back|returned|returns|return|turned around|backwards?|round trip|both ways)\\b', 全.lower()):
        return None
    s0 = 句們[0]
    if len(_三七數們(s0)) != 1:
        return None
    m0 = re.search('\\b(?:is|measures|must (?:travel|cover|go|drive|walk|ride)|has to (?:travel|cover|go)|needs to (?:travel|cover|go)) (\\d+(?:\\.\\d+)?) ([a-z]+)(?: long)?\\b', s0)
    if not m0 or not re.search('\\b(?:trail|path|road|route|track|trip|journey|way|distance|travel|cover|go|drive|walk|ride)\\b', s0) or (not re.search('\\b(?:to|from)\\b', s0[m0.start():] if 'travel' in m0.group(0) else s0)):
        return None
    U = _單(m0.group(2))
    if U not in _三八距單:
        return None
    L = Fraction(m0.group(1))
    名 = set()
    走 = []
    for s in 句們[1:-1]:
        n數 = len(_三七數們(s))
        ms = re.findall('\\b' + _三八動 + ' (?:another |an additional |a further )?(\\d+(?:\\.\\d+)?) (?:more |additional |further )?([a-z]+)(?: more| further)?\\b', s)
        if len(ms) != n數 or any((_單(u) != U for _, u in ms)):
            return None
        走 += [Fraction(a) for a, _ in ms]
        for w in re.findall('\\b[A-Z][a-z]+\\b', s):
            if w not in ('Then', 'After', 'She', 'He', 'They', 'It', 'The', 'A', 'An', 'Later', 'Next', 'Finally', 'First', 'Afterward', 'Afterwards'):
                名.add(w)
    if not 走 or len(名) > 1:
        return None
    ql = 句們[-1].lower()
    if re.search('\\d', ql):
        return None
    mq = re.match('how (?:much|many ([a-z]+)) (?:farther|further)\\b|how many ([a-z]+) (?:are left|remain|are remaining|is left|left)\\b|how far (?:is it|does [a-z ]+ still|still)\\b|how much (?:distance|of the [a-z]+) (?:is left|remains)\\b', ql)
    if not mq or not re.search('\\b(?:reach|reaches|until|before|to|arrive|arrives|get to|finish|end)\\b', ql[mq.end():] + ' ' + ql):
        return None
    qu = mq.group(1) or mq.group(2)
    if qu and _單(qu) != U:
        return None
    v = L - sum(走)
    if v < 0:
        return None
    return _三二結果(v, [f'短句：全程 {L} {U}', f"短句：已走 {' ＋ '.join((str(a) for a in 走))}", f'所求：還差 ＝ {L} − {sum(走)} ＝ {v}'])
_三八長單 = {'centimeter', 'meter', 'metre', 'millimeter', 'foot', 'inch', 'yard', 'mile', 'kilometer', 'cm', 'mm'}

def _三八等分長(q):
    if not _三八開('三八等分長'):
        return None
    句們 = _三六分句(q)
    if len(句們) < 2 or (not 句們[-1].endswith('?') and (not 句們[-1].lower().startswith(('find', 'determine', 'calculate')))):
        return None
    事 = ' '.join(句們[:-1])
    if len(_三七數們(事)) != 2 or re.search('\\d', 句們[-1]):
        return None
    ml = re.search('\\b(?:measuring|measures|that measures|which measures|that is|which is|is|of) (\\d+(?:\\.\\d+)?) ([a-z]+)(?: long| in length)?\\b', 事)
    if not ml or _單(ml.group(2)) not in _三八長單:
        return None
    md = re.search('\\b(?:divides?|divided|splits?|cuts?|trims?|trimmed|chops?|chopped|saws?|sawed|breaks?|separates?|separated|slices?|sliced)\\b[^.]*?\\binto (\\d+) (?:equal|equally sized|equal-length|same-length|identical|even) ([a-z]+)\\b', 事)
    if not md or md.start() < 0:
        return None
    ql = 句們[-1].lower()
    mq = re.fullmatch('(?:what is|find|determine|calculate) the length of (?:each|every|one) ([a-z]+)[?.]|how (?:many ([a-z]+) )?long (?:is|will|would) (?:each|every|one) ([a-z]+)(?: be)?\\?', ql)
    if not mq:
        return None
    片 = mq.group(1) or mq.group(3)
    if _單(片) != _單(md.group(2)) or (mq.group(2) and _單(mq.group(2)) != _單(ml.group(2))):
        return None
    L, K = (Fraction(ml.group(1)), Fraction(md.group(1)))
    if K <= 0:
        return None
    v = L / K
    return _三二結果(v, [f'短句：長 {L} {_單(ml.group(2))}', f'短句：分成 {K} 等份', f'所求：每份 ＝ {L} ÷ {K} ＝ {v}'])

def _三八最少容器(q):
    if not _三八開('三八最少容器'):
        return None
    句們 = _三六分句(q)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    事 = ' '.join(句們[:-1])
    if len(_三七數們(事)) != 2 or re.search('\\d', 句們[-1]):
        return None
    mt = re.search('\\b(?:has|had|have|collected|baked|made|picked|bought|gathered|harvested|owns|received|caught) (\\d+) ((?:[a-z]+ )?[a-z]+)\\.', 事)
    if not mt:
        return None
    T, X = (Fraction(mt.group(1)), _單(mt.group(2).split()[-1]))
    mc = re.search('\\b(?:in|into) ([a-z]+),? (?:each|every one|each one) (?:holding|holds|that holds|containing|contains|can hold|which can hold|fitting|fits) (\\d+)(?: ([a-z]+))?\\b', 事) or re.search('\\binto ([a-z]+) of (\\d+)(?: ([a-z]+))?(?: each)?\\b', 事) or re.search('\\b(?:Each|Every) ([a-z]+) (?:holds|can hold|fits|can fit|contains) (\\d+)(?: ([a-z]+))?\\b', 事)
    if not mc or (mc.group(3) and _單(mc.group(3)) != X):
        return None
    C, k = (_單(mc.group(1)), Fraction(mc.group(2)))
    mq = re.search('\\b(?:minimum|smallest|least|fewest) (?:number of )?([a-z]+)\\b', 句們[-1].lower())
    if not mq or _單(mq.group(1)) != C or k <= 0:
        return None
    v = Fraction(-(-T // k))
    return _三二結果(v, [f'短句：{T} {X}；每個 {C} 裝 {k}', f'所求：最少 {C} ＝ ⌈{T} ÷ {k}⌉ ＝ {v}'])

def _三八兩段率剩(q):
    if not _三八開('三八兩段率剩'):
        return None
    句們 = _三六分句(q)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    事 = ' '.join(句們[:-1])
    if re.search('\\b(?:except|skips?|skipped|but|twice|double|half|rest day|break|tore|lost|ruined)\\b', 事.lower()):
        return None
    mt = re.search('\\b(?:a|an|the) (\\d+)-([a-z]+) ([a-z]+)\\b', 事)
    if not mt:
        return None
    T, U = (Fraction(mt.group(1)), _單(mt.group(2)))
    段 = re.findall('\\b(\\d+) ([a-z]+) (daily|each day|every day|per day|a day|each hour|every hour|per hour|an hour|hourly|each week|per week|a week|weekly) for (?:the following |the next |another )?(\\d+)(?: more)? (days?|hours?|weeks?)\\b', 事)
    if not 段 or len(_三七數們(事)) != 1 + 2 * len(段):
        return None
    tot = Fraction(0)
    步 = [f'短句：總量 {T} {U}']
    for a, u, per, d, du in 段:
        if _單(u) != U or _三八期(per.replace('each ', 'every ').replace('an ', 'a ')) != _單(du):
            return None
        tot += Fraction(a) * Fraction(d)
        步.append(f'短句：每 {_單(du)} {a} × {d} ＝ {Fraction(a) * Fraction(d)}')
    ql = 句們[-1].lower()
    mq = re.match('how many ([a-z]+) (?:remain|are left|are remaining|does [a-z]+ still (?:need|have) to|do [a-z]+ still (?:need|have) to|are still|is [a-z]+ yet to|are yet to)\\b', ql)
    if not mq or _單(mq.group(1)) != U or re.search('\\d', ql):
        return None
    v = T - tot
    if v < 0:
        return None
    步.append(f'所求：剩 ＝ {T} − {tot} ＝ {v}')
    return _三二結果(v, 步)
_三八損 = '(?:killed|destroyed|ate|eaten|ruined|damaged|died|wilted|lost|broke|broken|washed away|knocked down|trampled|uprooted)'

def _三八期鏈(q):
    if not _三八開('三八期鏈'):
        return None
    句們 = _三六分句(q)
    if len(句們) < 4 or not 句們[-1].endswith('?'):
        return None
    mq = re.fullmatch('how many ([a-z]+(?: [a-z]+)?) (?:were|are|was|is|did [a-z]+ have|does [a-z]+ have) (?:in|on|at) (?:his|her|their|the) [a-z]+ (?:at the end|now|in the end|after the [a-z]+ [a-z]+)\\?', 句們[-1].lower()) or re.fullmatch('how many ([a-z]+(?: [a-z]+)?) (?:were|are|did [a-z]+ have|does [a-z]+ have) (?:at the end|now|in the end)\\?', 句們[-1].lower())
    if not mq:
        return None
    X = _單(mq.group(1).split()[-1])
    期 = '^(?:(?:During|In|By) )?(?:the )?(?:first|second|third|fourth|fifth|sixth|next|following|final|last|subsequent) (?:year|spring|summer|fall|autumn|winter|season|month|week|day)s?,?\\s+'
    帳 = None
    損 = None
    用 = 0
    步 = []
    for i, s in enumerate(句們[:-1]):
        t = s.rstrip('.')
        n數 = len(_三七數們(t))
        if i == 0 and n數 == 0 and re.search('\\b(?:planted|grew|grows|plants|raised|kept|keeps|has|had)\\b', t):
            continue
        t2 = re.sub(期, '', t, flags=re.I)
        t2 = re.sub('\\s+(?:in|during) the (?:first|second|third|fourth|fifth|next|following|final|last) (?:year|spring|summer|fall|autumn|winter|season|month|week|day)$', '', t2)
        t2 = re.sub('\\s+(?:in|on|at|to|into) (?:his|her|their|the) (?:[a-z]+ )?[a-z]+$', '', t2)
        物 = '(?:new |more |fresh |young )?(?:[a-z]+ )?([a-z]+)'
        m = re.fullmatch('(?:[A-Z][a-z]+(?: [A-Z][a-z]+)?|[Hh]e|[Ss]he|[Tt]hey) (?:planted|put|started with|had|bought|set out|placed) (\\d+) ' + 物, t2)
        if m and 帳 is None and (_單(m.group(2)) == X) and (n數 == 1):
            帳 = Fraction(m.group(1))
            用 += 1
            步.append(f'短句：起點 {帳} {X}')
            continue
        if 帳 is None:
            return None
        m = re.fullmatch('(?:[Hh]e|[Ss]he|[Tt]hey|[A-Z][a-z]+) (doubled|tripled|quadrupled) the number of (?:[a-z]+ )?([a-z]+)', t2)
        if m and _單(m.group(2)) == X and (n數 == 0):
            k = {'doubled': 2, 'tripled': 3, 'quadrupled': 4}[m.group(1)]
            帳 *= k
            步.append(f'短句：×{k} → {帳}')
            continue
        m = re.fullmatch('(?:an? |the |some )?(?:[a-z]+ ){0,2}?(?:[a-z]+) ' + _三八損 + ' (\\d+) of (?:the |her |his |their )?(?:[a-z]+ )?([a-z]+)', t2)
        if m and n數 == 1 and (_單(m.group(2)) == X or m.group(2) in ('trees', 'plants', 'flowers', 'them')):
            損 = Fraction(m.group(1))
            帳 -= 損
            用 += 1
            步.append(f'短句：損 {損} → {帳}')
            continue
        m = re.fullmatch('(?:[Hh]e|[Ss]he|[Tt]hey|[A-Z][a-z]+) (?:added|planted|put in|bought|set out) (\\d+(?:\\.\\d+)?) times as many ' + 物 + ' as (?:the [a-z]+ )?(?:had (?:been )?' + _三八損 + '|' + _三八損 + ')(?: (?:the|in the) (?:previous|prior|last) [a-z]+| the [a-z]+ before)?', t2)
        if m and 損 is not None and (n數 == 1):
            add = Fraction(m.group(1)) * 損
            帳 += add
            用 += 1
            步.append(f'短句：補 {m.group(1)} × {損} ＝ {add} → {帳}')
            continue
        m = re.fullmatch('(?:[Hh]e|[Ss]he|[Tt]hey|[A-Z][a-z]+) (?:added|planted|put in|bought|set out) (\\d+) (?:more |new |additional )+(?:[a-z]+ )?([a-z]+)', t2)
        if m and n數 == 1 and (_單(m.group(2)) == X):
            帳 += Fraction(m.group(1))
            用 += 1
            步.append(f'短句：補 {m.group(1)} → {帳}')
            continue
        return None
    if 帳 is None or 帳 < 0 or 用 != len(_三七數們(' '.join(句們[:-1]))):
        return None
    步.append(f'所求：最後 ＝ {帳}')
    return _三二結果(帳, 步)
_三八數詞 = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
_三八數詞.update({'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90})
_三八事件詞 = '\\b(?:gave|give|gives|giving|ate|eat|eating|eaten|sold|sell|selling|borrowed|borrow|got off|getting off|get off|spent|spend|lost|lose|used|use|bought|buying)\\b'

def _三八角色(t):
    t = t.lower()
    if re.search('\\b(?:left|after|still|remaining|remain|now)\\b', t):
        return '末'
    if re.search('\\b(?:before|in the beginning|at first|at the start|originally)\\b', t):
        return '起'
    if re.search(_三八事件詞, t):
        return '事'
    if re.search('\\b(?:cost|costs|price|priced)\\b', t):
        return '價'
    if re.search('\\b(?:had|has|have|won|money|there (?:are|were|is|was))\\b', t):
        return '起'
    return None

def _三八差問(q):
    if not _三八開('三八差問'):
        return None
    句們 = [re.sub('\\b[Tt]he 2\\b', 'the two', s) for s in _三六分句(q)]
    句們 = [re.sub('(?<![Tt]he )\\b(' + '|'.join(_三八數詞) + ')\\b(?!-)', lambda m: str(_三八數詞[m.group(1).lower()]), s, flags=re.I) for s in 句們]
    if len(句們) < 2 or not 句們[-1].rstrip().endswith('?'):
        return None
    全 = ' '.join(句們)
    ql = 句們[-1].lower()
    if re.search('\\b(?:height|weight|age|length|distance) difference\\b(?! between)', ql):
        量 = re.findall('\\b(\\d+(?:\\.\\d+)?) (ft|feet|foot|m|meters?|cm|centimeters?|inches|inch|yards?|miles?|km|kilometers?|pounds?|kg|kilograms?|grams?|years?)\\b', 全)
        if len(量) != 2 or _單(量[0][1]) != _單(量[1][1]):
            return None
        v = abs(Fraction(量[0][0]) - Fraction(量[1][0]))
        return _三二結果(v, [f'短句：{量[0][0]} {量[0][1]}｜{量[1][0]} {量[1][1]}', f'所求：差 ＝ |{量[0][0]} − {量[1][0]}| ＝ {v}'])
    數 = re.findall('\\d+(?:\\.\\d+)?', 全)
    if len(數) != 2:
        return None
    ql = 句們[-1].lower()
    片們 = [p for s in 句們 for p in re.split(',\\s*|\\s+and\\s+|;\\s*', s.rstrip('.?!')) if p]
    數片 = [(Fraction(re.search('\\d+(?:\\.\\d+)?', p).group(0)), p) for p in 片們 if len(re.findall('\\d+(?:\\.\\d+)?', p)) == 1]
    if len(數片) != 2:
        return None
    (a, pa), (b, pb) = 數片
    mu = [re.search('\\d+(?:\\.\\d+)? ([a-z]+)', p) for p in (pa, pb)]
    同單位 = all(mu) and (_單(mu[0].group(1)) == _單(mu[1].group(1)) or (pa.split()[-1].lower() == pb.split()[-1].lower() and pa.split()[-1].isalpha()))
    if re.search('\\b(?:height|weight|age|length|distance|price|cost|time|temperature) difference\\b(?! between)', ql) or re.search('\\bdifference between (?:of )?(?:the number of )?the (?:two|2)\\b', ql):
        if not 同單位:
            return None
        v = abs(a - b)
        return _三二結果(v, [f'短句：{pa}｜{pb}（同單位 {_單(mu[0].group(1))}）', f'所求：差 ＝ |{a} − {b}| ＝ {v}'])
    m = re.search('\\bdifference between (?:of )?(.+?) and (.+?)\\?$', ql)
    if not m:
        return None
    A, B = (m.group(1), m.group(2))
    rA, rB, ra, rb = (_三八角色(A), _三八角色(B), _三八角色(pa), _三八角色(pb))
    if rA and rB and (rA != rB) and ra and rb and (ra != rb) and ({rA, rB} == {ra, rb}):
        x, y = (a, b) if rA == ra else (b, a)
        v = abs(x - y)
        return _三二結果(v, [f'短句：{pa}（{ra}）｜{pb}（{rb}）', f'所求：{A.strip()}（{rA}）和 {B.strip()}（{rB}）的差 ＝ |{x} − {y}| ＝ {v}'])
    wa, wb = (A.split()[-1], B.split()[-1])
    ia = [i for i, p in enumerate((pa, pb)) if re.search(f'\\b{re.escape(wa)}\\b', p.lower())]
    ib = [i for i, p in enumerate((pa, pb)) if re.search(f'\\b{re.escape(wb)}\\b', p.lower())]
    if wa != wb and len(ia) == 1 and (len(ib) == 1) and (ia != ib) and (wa not in ('it', 'them', 'pies', 'eating', 'selling')):
        v = abs(a - b)
        return _三二結果(v, [f'短句：{pa}｜{pb}', f'所求：{wa} 和 {wb} 的差 ＝ |{a} − {b}| ＝ {v}'])
    return None
_三八非件 = {'dollar', 'cent', 'minute', 'hour', 'day', 'week', 'month', 'year', 'mile', 'meter', 'foot', 'inch', 'pound', 'gram', 'kilogram', 'liter', 'gallon', 'point', 'time', 'percent', 'degree', 'page', 'yard', 'ounce', 'cup'}

def _三八件數合計(q):
    if not _三八開('三八件數合計'):
        return None
    句們 = [re.sub('(?<![Tt]he )\\b(' + '|'.join(_三八數詞) + ')\\b(?!-)', lambda m: str(_三八數詞[m.group(1).lower()]), s, flags=re.I) for s in _三六分句(q)]
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    ql = 句們[-1].lower()
    mq = re.fullmatch('how many pieces of (?:[a-z]+ )?([a-z]+) (?:did|does|do) (?:[a-z]+ ){1,2}?(?:have|pick up|collect|find|get|gather|own)(?: total| altogether| in all| in total)?\\?', ql)
    if not mq or re.search('\\d', ql):
        return None
    事 = ' '.join(句們[:-1])
    if re.search('\\b(?:left|gave|give|ate|eat|sold|sell|lost|lose|spent|more|less|fewer|than|times|half|rest|remaining|per|dollars?|cents?)\\b|\\$', 事.lower()):
        return None
    數總 = len(_三七數們(事))
    mb = re.search('\\b(\\d+) (?:boxes|bags|crates|bins|packs|cartons|baskets|cases) of [a-z ]+? and inside each [a-z]+ there (?:were|was|are) (\\d+) ([a-z]+) and (\\d+) ([a-z]+)\\b', 事)
    if mb:
        if 數總 != 3 or re.search('\\beach\\b', 事.replace(mb.group(0), '')):
            return None
        N, a, b = (Fraction(mb.group(i)) for i in (1, 2, 4))
        v = N * (a + b)
        return _三二結果(v, [f'短句：{N} 箱，每箱 {a} {mb.group(3)} ＋ {b} {mb.group(5)}', f'所求：件數 ＝ {N} ×（{a} ＋ {b}）＝ {v}'])
    if re.search('\\beach\\b|\\bevery\\b', 事.lower()):
        return None
    項 = re.findall('\\b(\\d+) ((?:[a-z]+,? ){0,3}?[a-z]+?)(?= and\\b|,|\\.| on\\b| in\\b| at\\b| from\\b| for\\b)', 事)
    if len(項) != 數總 or 數總 < 2:
        return None
    for n, w in 項:
        頭 = w.split(' of ')[0].split()[-1].rstrip(',')
        if _單(頭) in _三八非件 or _單(w.split()[-1].rstrip(',')) in _三八非件:
            return None
    屬 = [_四一屬類(w.split()[-1].rstrip(','), mq.group(1)) for _, w in 項]
    if any((x is True for x in 屬)) and (not all((x is True for x in 屬))):
        if any((x is None for x in 屬)):
            return None
        留 = [(n, w) for (n, w), x in zip(項, 屬) if x]
        v = sum((Fraction(n) for n, _ in 留))
        return _三二結果(v, ['短句：' + '；'.join((f"{n} {w}{('' if x else '（不是 ' + mq.group(1) + '）')}" for (n, w), x in zip(項, 屬))), f"所求：pieces of {mq.group(1)}（只算屬於 {mq.group(1)} 的）＝ {' ＋ '.join((n for n, _ in 留))} ＝ {v}"])
    v = sum((Fraction(n) for n, _ in 項))
    return _三二結果(v, ['短句：' + '；'.join((f'{n} {w}' for n, w in 項)), f"所求：pieces of {mq.group(1)}（每件都算）＝ {' ＋ '.join((n for n, _ in 項))} ＝ {v}"])
_三八不規則 = {'buy': 'bought', 'catch': 'caught', 'find': 'found', 'make': 'made', 'take': 'took', 'see': 'saw', 'bring': 'brought', 'write': 'wrote', 'draw': 'drew', 'grow': 'grew', 'read': 'read', 'win': 'won', 'throw': 'threw', 'build': 'built', 'ride': 'rode', 'swim': 'swam', 'run': 'ran', 'sing': 'sang', 'drink': 'drank', 'fly': 'flew', 'keep': 'kept', 'send': 'sent', 'hold': 'held'}

def _三八省略合計(q):
    if not _三八開('三八省略合計'):
        return None
    句們 = [re.sub('(?<![Tt]he )\\b(' + '|'.join(_三八數詞) + ')\\b(?!-)', lambda m: str(_三八數詞[m.group(1).lower()]), s, flags=re.I) for s in _三六分句(q)]
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    ql = 句們[-1].lower()
    mq = re.fullmatch('how many ([a-z]+) did ([a-z]+) ([a-z]+)(?: total| in total| in all| altogether)?\\?', ql)
    if not mq or mq.group(3) in ('have', 'get', 'need', 'give', 'lose', 'sell', 'spend'):
        return None
    X = _單(mq.group(1))
    事 = ' '.join(句們[:-1])
    if re.search('\\b(?:left|gave|give|lost|lose|sold|sell|spent|more|less|fewer|than|times|half|rest|each|every|per|after|before|twice|double|some|dollars?|cents?)\\b|\\$', 事.lower()):
        return None
    名 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', 事) if w not in ('The', 'He', 'She', 'They', 'It', 'In', 'On', 'At', 'During', 'First', 'Then', 'Next', 'Last', 'A', 'An') and w not in ('January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday')}
    if len(名) > 1 or (名 and mq.group(2) not in ('he', 'she', 'they') and (mq.group(2) not in {w.lower() for w in 名})):
        return None
    數們 = list(re.finditer('\\b(\\d+) ', 事))
    if len(數們) < 2 or len(數們) != len(_三七數們(事)):
        return None
    帶 = 0
    V = mq.group(3)
    for m in 數們:
        後 = 事[m.end():]
        mp = re.match('(?:in|on|about|during|at|from|sitting|for|of)\\b', 後)
        if mp:
            continue
        mn = re.match('(?:[a-z]+ ){0,2}?([a-z]+)\\b', 後)
        if not mn or _單(mn.group(1)) != X:
            return None
        前 = re.search('([a-z]+) $', 事[:m.start()])
        if not 前 or not (前.group(1) == _三八不規則.get(V) or _三八同動(前.group(1), V) or _三八同動(V, 前.group(1).rstrip('d').rstrip('e') or 'x') or re.fullmatch(re.escape(V) + '(?:ed|d|s|es)|' + re.escape(V[:-1]) + 'ied|' + re.escape(V) + re.escape(V[-1]) + 'ed', 前.group(1))):
            return None
        帶 += 1
    if 帶 == 0:
        return None
    v = sum((Fraction(m.group(1)) for m in 數們))
    return _三二結果(v, [f'短句：{X}：' + '、'.join((m.group(1) for m in 數們)) + '（省略物名的也是 ' + X + '）', f'所求：合計 ＝ {v}'])

def _三八百分鏈(q):
    if not _三八開('三八百分鏈'):
        return None
    句們 = _三六分句(re.sub('\\b(Mr|Mrs|Ms|Dr|St)\\.', '\\1', q))
    if len(句們) < 3 or not 句們[-1].endswith('?'):
        return None
    全 = ' '.join(句們)
    mB = re.search('\\b(?:generates|generated|earns|earned|makes|made|receives|received|brings in|brought in|takes in|took in) (\\d+(?:\\.\\d+)?) dollars\\b', 句們[0])
    if not mB:
        return None
    B = Fraction(mB.group(1))
    mK = re.search('\\b(?:has|had|employs|employed) (\\d+) ([a-z]+)\\b', 句們[0])
    用 = 1 + (1 if mK else 0)
    帳 = B
    步 = [f'短句：起點 {B}']
    份 = None
    份名 = None
    段們 = [p for s in 句們[1:-1] for p in re.split(',\\s*(?:and\\s+)?(?:then\\s+)?|\\s+and then\\s+', s.rstrip('.')) if p]
    前句留 = False
    for p in 段們:
        pl = p.lower()
        if re.fullmatch('(?:from|out of|of) (?:the )?(?:money|amount|income|revenue|cash)? ?(?:left|remaining|that remains|that is left)(?: over)?', pl):
            前句留 = True
            continue
        if re.fullmatch('each (?:month|week|year|day)', pl):
            continue
        ms = list(re.finditer('(\\d+(?:\\.\\d+)?)(?:%| percent)', pl))
        if len(ms) != 1:
            return None
        P = Fraction(ms[0].group(1)) / 100
        後 = pl[ms[0].end():]
        mo = re.match(" of (?:the |his |her |its |their |what is |what's )?((?:subsequent |final |new )?(?:remaining amount|remainder|money left|amount left|rest|left|revenue|income|earnings|total|profits?))\\b", 後)
        if mo:
            基 = B if mo.group(1) in ('revenue', 'income', 'earnings', 'total', 'profit', 'profits') else 帳
        elif 前句留:
            基 = 帳
        else:
            return None
        前句留 = False
        量 = 基 * P
        mw = re.search('\\b(?:to|for|toward|towards|on) (?:the )?([a-z]+)(?: and [a-z]+)?$', pl)
        if re.search('\\b(?:allocates|allocated|assigns|assigned|gives|gave|devotes|devoted|puts|put)\\b', pl) and mw:
            份, 份名 = (量, _單(mw.group(1)))
            帳 -= 量
            步.append(f'短句：{ms[0].group(1)}% × {基} ＝ {量} → {份名}（所求那一份）；餘 {帳}')
        else:
            if 份 is not None:
                return None
            帳 -= 量
            步.append(f'短句：扣 {ms[0].group(1)}% × {基} ＝ {量} → 餘 {帳}')
        用 += 1
    ql = 句們[-1].lower()
    mq = re.fullmatch('if (?:those|the|these) ([a-z]+) (?:are|is) (?:shared|split|divided|distributed) (?:equally|evenly) (?:by|among|between) (?:the )?(\\d+) ([a-z]+), how much(?: money)? (?:does|will|would|did) each ([a-z]+) (?:get|receive|earn|make)\\?', ql)
    if mq and 份 is not None and (_單(mq.group(1)) == 份名) and (_單(mq.group(3)) == _單(mq.group(4))):
        K = Fraction(mq.group(2))
        if mK and (Fraction(mK.group(1)) != K or _單(mK.group(2)) != _單(mq.group(3))):
            return None
        用 += 1
        if 用 != len(_三七數們(全)) or K <= 0:
            return None
        v = 份 / K
        步.append(f'所求：{份名} {份} ÷ {K} ＝ {v}')
        return _三二結果(v, 步)
    return None

def _三九開(名):
    return os.environ.get('英文讀解_三九無') != '1' and 開(名)

def _三九數們(s):
    return re.findall('\\b\\d+(?:/\\d+)?(?:\\.\\d+)?\\b', s)

def _三九全(q):
    句們 = [re.sub('(?<![Tt]he )\\b(' + '|'.join(_三八數詞) + ')\\b(?!-)', lambda m: str(_三八數詞[m.group(1).lower()]), s, flags=re.I) for s in _三六分句(q)]
    return 句們

def _三九最少全滿(q):
    if not _三九開('三九最少全滿'):
        return None
    句們 = _三九全(q)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    全 = ' '.join(句們)
    ql = 句們[-1].lower()
    mq = re.search('\\b(?:least|fewest|smallest|minimum) (?:possible )?number of ([a-z]+)\\b.*\\bhow many (large|small|long|short|big) ([a-z]+) (?:should|will|would|must|can|could|do|does|did|are|is)\\b[^?]*\\?$', ql)
    if not mq or _單(mq.group(1)) != _單(mq.group(3)):
        return None
    X = _單(mq.group(3))
    事 = ' '.join(句們[:-1]).lower()
    if len(_三九數們(全)) != 3 or re.search('\\d', ql):
        return None

    def 件(詞):
        for m in re.finditer('\\b(?:' + 詞 + ')(?:r|er)? ([a-z]+)\\b', 事):
            if _單(m.group(1)) == X:
                n = re.match('[^.;]*?\\b(\\d+(?:\\.\\d+)?)\\b', 事[m.end():])
                return n.group(1) if n else None
        return None
    大, 小 = (件('large|long|big'), 件('small|short'))
    if not 大 or not 小 or '.' in 大 + 小:
        return None
    L, S = (int(大), int(小))
    剩數 = list(_三九數們(事))
    for v in (大, 小):
        if v in 剩數:
            剩數.remove(v)
    if len(剩數) != 1 or '.' in 剩數[0] or '/' in 剩數[0]:
        return None
    T = int(剩數[0])
    if not T > L > S > 0:
        return None
    for a in range(T // L, -1, -1):
        if (T - a * L) % S == 0:
            b = (T - a * L) // S
            break
    else:
        return None
    v = Fraction(a if mq.group(2) in ('large', 'long', 'big') else b)
    return _三二結果(v, [f'短句：總 {T}｜大 {X} 每個 {L}｜小 {X} 每個 {S}｜每個都裝滿、個數最少 → 大的盡量多', f'所求：大 {a} 個（{a}×{L} ＝ {a * L}）＋ 小 {b} 個（{T - a * L} ÷ {S}）；問 {mq.group(2)} → {v}'])
_三九比停 = {'he', 'she', 'they', 'it', 'had', 'has', 'have', 'was', 'were', 'is', 'are', 'the', 'a', 'an', 'of', 'her', 'his', 'their', 'its', 'sold', 'rented', 'still', 'number', 'that', 'in', 'on', 'at', 'to', 'for', 'and'}

def _三九幹(w):
    w = re.sub("'s$", '', w.lower()).strip('\'"')
    w = _單(w) if w.endswith('s') else w
    return re.sub('ed$', '', w) if len(w) > 4 else w

def _三九比詞(t):
    return {_三九幹(w) for w in re.findall("[a-z']+", t.lower()) if w.strip("'") and w.strip("'") not in _三九比停}

def _三九比數(q):
    if not _三九開('三九比數'):
        return None
    句們 = _三九全(q)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    全 = ' '.join(句們)
    mr = re.search('\\bratio of (?:the )?(?:number of )?(.+?) to (?:the )?(?:number of )?(.+?) (?:is|was|are|were) (\\d+) ?(?::|to) ?(\\d+)\\b', 全, flags=re.I)
    if not mr:
        return None
    A, B, p, r = (mr.group(1), mr.group(2), Fraction(mr.group(3)), Fraction(mr.group(4)))
    if p <= 0 or r <= 0:
        return None
    ra, rb = (_三九比詞(A), _三九比詞(B))
    獨a, 獨b = (ra - rb, rb - ra)
    if 'not' in rb and 'not' not in ra:
        獨b = {'not'}
    if not 獨a or not 獨b:
        return None
    餘 = 全[:mr.start()] + 全[mr.end():]
    if len(_三九數們(餘)) != 1:
        return None
    給句 = next((s for s in 句們 if _三九數們(s) and mr.group(0) not in s), None)
    if 給句 is None and mr.group(0) in 句們[-1]:
        給句 = re.sub('^[,\\s]+', '', 句們[-1].split(mr.group(0), 1)[1])
        句們 = 句們[:-1] + [給句]
    if 給句 is not None and 給句 == 句們[-1]:
        mi = re.fullmatch("(if [^,?]*\\d[^,?]*), ((?:how many|how much|how long|how tall|what is|what's)\\b[^?]*\\?)", 給句.strip(), flags=re.I)
        if not mi:
            return None
        給句, 句們 = (mi.group(1), 句們[:-1] + [mi.group(2)])
    if 給句 is None:
        return None
    N = Fraction(_三九數們(給句)[0])
    詞 = _三九比詞(給句)
    mn = re.search('\\b' + re.escape(_三九數們(給句)[0]) + "\\b\\s*((?:[A-Za-z'\\-]+\\s*){1,6})", 給句)
    後詞 = mn.group(1).split() if mn else []
    if not 後詞:
        return None
    單位 = {'minute', 'hour', 'second', 'day', 'week', 'month', 'year', 'inch', 'foot', 'yard', 'mile', 'meter', 'centimeter', 'cm', 'm', 'km', 'kg', 'kilogram', 'gram', 'g', 'pound', 'ounce', 'dollar', 'cent', 'liter', 'gallon', 'cup'}
    if _單(後詞[0].strip("'")) not in 單位 and (not _三九比詞(' '.join(後詞)) & (ra | rb)):
        return None
    if 開('比例給數看中心詞') and _單(後詞[0].strip("'")) not in 單位 and (not _三九比詞(後詞[0]) & (ra | rb)):
        return None
    ia, ib = (bool(詞 & 獨a), bool(詞 & 獨b))
    if ia == ib or (ia and 'not' in 詞):
        return None
    份給, 份他 = (p, r) if ia else (r, p)
    ql = 句們[-1].lower()
    if re.search('\\b(?:total|combined|altogether|in all|originally|at first|all together)\\b', ql):
        v = N * (p + r) / 份給
        說 = f'合計 ＝ {N} ×（{p} ＋ {r}）÷ {份給}'
    else:
        問後 = ql.split(mr.group(0).lower(), 1)[-1]
        mh = re.search("\\b(?:how many|how much|how long|how tall|how heavy|what is|what's|what was|find)\\b(.*)$", 問後)
        if not mh:
            return None
        問詞 = _三九比詞(mh.group(1))
        qa, qb = (bool((問詞 & 獨a) - 詞), bool((問詞 & 獨b) - 詞))
        if qa == qb or qa == ia:
            return None
        v = N * 份他 / 份給
        說 = f'另一邊 ＝ {N} × {份他} ÷ {份給}'
        if re.search('\\b(?:more|less|fewer|difference|than|longer|shorter|heavier|lighter)\\b', 問後):
            說 = f'差 ＝ |{N} × {份他} ÷ {份給} − {N}|'
            v = abs(v - N)
    if v.denominator != 1:
        return None
    return _三二結果(v, [f"短句：{給句.strip()}（{('A' if ia else 'B')}＝{N}）｜A＝{A.strip()}、B＝{B.strip()}，A:B ＝ {p}:{r}", f'所求：{說} ＝ {v}'])
_四十總詞 = re.compile('\\b(?:total|perimeter|altogether|in all|all together|combined|sum|original|whole|entire|long into|in total|completing|complete the)\\b')
_四十差詞 = re.compile('\\b(?:difference|(?:more|fewer|less) (?:[a-z]+ ){1,2}than|more than|less than|fewer than|longer than|shorter than|taller than|heavier than|older than|younger than|how many more|how much more)\\b')
_四十大詞 = re.compile('\\b(?:longer|longest|larger|largest|bigger|biggest|greater|greatest|taller|tallest|heavier|heaviest)\\b(?! than)')
_四十小詞 = re.compile('\\b(?:shorter|shortest|smaller|smallest|lesser|least|lighter|lightest)\\b(?! than)')
_四十量單位 = {'inch', 'foot', 'feet', 'yard', 'mile', 'meter', 'centimeter', 'cm', 'm', 'km', 'kg', 'gram', 'g', 'pound', 'ounce', 'ton', 'dollar', 'cent', 'minute', 'hour', 'second', 'day', 'week', 'month', 'year', 'liter', 'gallon', 'cup', 'quart', 'pint', 'ml', 'degree'}

def _四十比例分(q):
    if not _四十開('四十比例分') or 'ratio' not in q:
        return None
    句們 = _三九全(q)
    if len(句們) < 2:
        return None
    問 = 句們[-1]
    if not (問.endswith('?') or re.match('(?i)(?:find|calculate|determine)\\b', 問)):
        return None
    全 = ' '.join(句們)
    份們, 名們 = (None, None)
    m1 = re.search('\\b(?:in |are in |is in )?(?:the |a )?ratio (?:of )?(\\d+) ?: ?(\\d+)(?: ?: ?(\\d+))?\\b', 全)
    m2 = re.search('\\bratio of (?:the )?(?:number of )?(.+?) to (?:the )?(?:number of )?(.+?) (?:is|was|are|were) (\\d+) ?(?::|to) ?(\\d+)\\b', 全)
    if m1 and (not m2):
        份們 = [Fraction(x) for x in m1.groups() if x]
        比句 = next((s for s in 句們 if m1.group(0) in s))
        mn = re.search('\\b([A-Z][a-z]+) and ([A-Z][a-z]+)\\b', 比句[:比句.find(m1.group(0))])
        if mn and mn.group(1) not in ('The', 'A', 'An') and (len(份們) == 2):
            名們 = [{_三九幹(mn.group(1))}, {_三九幹(mn.group(2))}]
        比段 = m1.group(0)
    elif m2:
        份們 = [Fraction(m2.group(3)), Fraction(m2.group(4))]
        ra, rb = (_三九比詞(m2.group(1)), _三九比詞(m2.group(2)))
        if not ra - rb or not rb - ra:
            return None
        名們 = [ra - rb, rb - ra]
        比句 = next((s for s in 句們 if m2.group(0) in s))
        比段 = m2.group(0)
    else:
        return None
    if any((x <= 0 for x in 份們)):
        return None
    k = len(份們)
    餘句們 = []
    for s in 句們:
        t = s.replace(比段, ' ') if 比段 in s else s
        t = re.sub('\\b' + str(k) + ' (?:smaller |equal |different )?(?:pieces|parts|sides|groups|portions|shares|sections)\\b', ' ', t)
        t = re.sub('\\b[Ii]n 1 (?:day|week|month|year|hour|game|season)\\b', ' ', t)
        餘句們.append(t.strip(' ,') if 比段 in s else t)
    帶數 = [(i, t) for i, t in enumerate(餘句們) if _三九數們(t)]
    if len(帶數) != 1 or len(_三九數們(帶數[0][1])) != 1:
        return None
    i, 給段 = 帶數[0]
    N = Fraction(_三九數們(給段)[0])
    mw = re.search('\\b' + re.escape(_三九數們(給段)[0]) + '\\b((?: (?:more|fewer|less|extra))? ([A-Za-z]+))?', 給段)
    if mw and mw.group(2):
        w = mw.group(2).lower()
        比詞 = {_單(x) for x in re.findall('[a-z]+', 比句.lower())}
        if not 單位換算.單位(w) and _單(w) not in _四十量單位 and (_單(w) not in 比詞):
            return None
    問段 = 餘句們[-1]
    if i == len(句們) - 1:
        mi = re.search('\\b(if [^,?]*\\d[^,?]*), ((?:how many|how much|how long|what)\\b[^?]*\\?)\\s*$', 問段, flags=re.I)
        if not mi:
            return None
        給段, 問段 = (mi.group(1), mi.group(2))

    def 名份(t):
        if not 名們:
            return None
        詞 = _三九比詞(t)
        中 = [j for j, n in enumerate(名們) if n & 詞]
        if len(中) == 2 and (not 是問[0]):
            mw = re.search('\\b' + re.escape(_三九數們(給段)[0]) + ' ([a-z]+)', t)
            中 = [j for j in 中 if mw and _三九幹(mw.group(1)) in 名們[j]]
        return 中[0] if len(中) == 1 else None
    是問 = [False]

    def 分類(t, 問):
        是問[0] = 問
        tl = t.lower()
        if _四十差詞.search(tl):
            return '差'
        if not 問 and 名份(t) is not None:
            return 名份(t)
        if _四十總詞.search(tl) or (not 問 and i == 句們.index(比句) and re.search('\\b(?:long|into)\\b', tl)):
            return '總'
        if _四十大詞.search(tl) and (not _四十小詞.search(tl)):
            return '大'
        if _四十小詞.search(tl) and (not _四十大詞.search(tl)):
            return '小'
        if 名們:
            詞 = _三九比詞(t)
            中 = [j for j, n in enumerate(名們) if n & 詞]
            if len(中) == 1:
                return 中[0]
        return None
    給, 求 = (分類(給段, False), 分類(問段, True))
    if 給 is None or 求 is None or 給 == 求:
        return None

    def 份(c):
        return {'總': sum(份們), '大': max(份們), '小': min(份們)}.get(c, 份們[c] if isinstance(c, int) else None) if c != '差' else abs(份們[0] - 份們[1]) if k == 2 else None
    a, b = (份(給), 份(求))
    if not a or b is None or (給 in ('大', '小') and 份們.count(a) > 1) or (求 in ('大', '小') and 份們.count(b) > 1):
        return None
    v = N / a * b
    if v.denominator != 1 or v <= 0:
        return None
    名 = lambda c: {'總': '合計', '差': '差', '大': '最大份', '小': '最小份'}.get(c, f'第 {c + 1} 份' if isinstance(c, int) else '?')
    return _三二結果(v, [f"短句：比 {':'.join((str(x) for x in 份們))}｜給 {名(給)}＝{N}（{a} 份）→ 1 份 ＝ {N / a}", f'所求：{名(求)}（{b} 份）＝ {N / a} × {b} ＝ {v}'])

def _四一屬類(物, 類):
    try:
        cs = set(_WN.synsets(_單(類), 'n'))
        ss = _WN.synsets(_單(物), 'n')
    except Exception:
        return None
    if not ss or not cs:
        return None
    return any((cs & set(s.closure(lambda t: t.hypernyms() + t.instance_hypernyms())) for s in ss))
_四十合禁 = re.compile('\\b(?:more|less|fewer|than|left|remain(?:s|ed|ing)?|rest|difference|each|per|every|times|twice|half|double|triple|gave|give[sn]?|lost|lose[s]?|away|spent|spend[s]?|cost[s]?|used|use[s]?|only|before|after|change|needs?|needed|percent|rate|ago|older|younger|shared?|split|divided?|equally|instead|still|except|but|other|another|took out|sold out|broke|ate up|rows?|columns?|by|wide|long|area)\\b|%|\\?.*\\?')
_四十上位 = {'animals': {'cat', 'dog', 'cow', 'goat', 'horse', 'pig', 'sheep', 'chicken', 'duck', 'rabbit', 'hen', 'lamb', 'puppy', 'kitten'}, 'people': {'grown-up', 'adult', 'child', 'children', 'kid', 'man', 'men', 'woman', 'women', 'boy', 'girl', 'teacher', 'student', 'parent'}, 'fruits': {'apple', 'orange', 'banana', 'pear', 'peach', 'grape', 'plum', 'mango', 'lemon', 'cherry', 'cherrie', 'strawberry', 'strawberrie'}, 'students': {'boy', 'girl'}, 'children': {'boy', 'girl'}, 'kids': {'boy', 'girl'}}
_四十非名 = {'The', 'A', 'An', 'He', 'She', 'They', 'It', 'We', 'You', 'There', 'Last', 'Then', 'If', 'In', 'On', 'At', 'After', 'Before', 'When', 'During', 'This', 'That', 'His', 'Her', 'Their', 'Each', 'Every', 'How', 'What', 'Mr', 'Mrs', 'Ms', 'Dr', 'So', 'But', 'And', 'For', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'Still', 'Next', 'First', 'Later', 'Together', 'Recently'}
_四十動 = {'has', 'have', 'had', 'ate', 'eats', 'eat', 'sold', 'sells', 'sell', 'bought', 'buys', 'buy', 'gave', 'gives', 'took', 'takes', 'got', 'gets', 'made', 'makes', 'found', 'finds', 'lost', 'loses', 'picked', 'picks', 'used', 'uses', 'put', 'puts', 'sent', 'sends', 'drank', 'drinks', 'read', 'reads', 'won', 'wins', 'saw', 'sees', 'caught', 'catches', 'kept', 'keeps', 'scored', 'scores', 'collected', 'collects', 'baked', 'bakes'}
_四十省詞 = {"didn't", 'did', 'do', "don't", 'were', 'was', 'are', 'is', 'on', 'in', 'at', 'for', 'from', 'to', 'and', 'while', 'but', 'of', 'more'}
_四十合問 = re.compile('\\b(?:total|sum|in all|altogether|all together|combined|together|both|took part|in the survey|in all)\\b')

def _四十二數合計(q):
    if not _四十開('四十二數合計'):
        return None
    句們 = _三九全(q)
    mi = re.match('(?i)(if [^?]*?\\d[^?]*?), ((?:how many|how much|what)\\b[^?]*\\?)$', 句們[-1]) if 句們 else None
    if mi:
        句們 = 句們[:-1] + [mi.group(1) + '.', mi.group(2)]
    if len(句們) < 2:
        return None
    全 = ' '.join(句們)
    問 = 句們[-1].lower()
    查 = 全.lower()
    if _四十合問.search(問) and re.search('\\b(?:spend|spent|pay|paid|cost)\\b', 問):
        查 = re.sub('\\b(?:spend|spent|spends|pay|paid|pays|cost|costs)\\b', ' ', 查)
    if _四十合禁.search(查) or _三九數們(句們[-1]):
        return None
    數 = list(re.finditer('\\b\\d+(?:\\.\\d+)?\\b', 全))
    if len(數) != 2 or any(('/' in m.group(0) for m in 數)):
        return None
    a, b = 數
    問詞 = {_單(w) for w in re.findall('[a-z]+', 問)}

    def 物詞(m):
        前 = 全[:m.start()].rstrip()
        if 前.endswith('$') or re.match('\\s*(?:dollars?|cents?)\\b', 全[m.end():], re.I):
            return {'dollar', 'money', 'cent'}
        尾 = re.match("\\s*([A-Za-z\\-']+)(?:\\s+([A-Za-z\\-']+))?(?:\\s+([A-Za-z\\-']+))?", 全[m.end():])
        if not 尾 or 尾.group(1).lower() in _四十省詞:
            return None
        return {_單(w.lower()) for w in 尾.groups() if w and w.lower() not in _四十省詞 and (w.lower() not in _三九比停)}
    物a, 物b = (物詞(a), 物詞(b))
    if 物a is None:
        return None
    if _四十合問.search(問):
        if not 物a & 問詞 or (物b is not None and (not 物b & 問詞)):
            return None
    else:
        mq = re.search('\\bhow many ([a-z]+)\\b', 問)
        上 = _四十上位.get(mq.group(1)) if mq else None
        後物 = [(re.match(' ([a-z\\-]+)', 全[m.end():]) or [None, None])[1] for m in 數]
        if not (上 and None not in 後物 and (_單(後物[0]) != _單(後物[1])) and all((_單(w) in 上 for w in 後物)) and (not re.search('\\b' + mq.group(1) + '\\b', ' '.join(句們[:-1]).lower()))):
            return None
    中間 = 全[a.end():b.start()]
    前詞 = lambda m: (re.findall('[A-Za-z]+', 全[:m.start()])[-1:] or [''])[0].lower()
    if '.' not in 中間 and '?' not in 中間:
        if not re.search('\\b(?:and|while|whereas)\\b|,', 中間) or len(re.findall('[A-Za-z]+', 中間)) > 9:
            return None
        動 = [w.lower() for w in re.findall('[A-Za-z]+', 中間) if w.lower() in _四十動 or (w.lower().endswith('ed') and len(w) > 4)]
        if any((w != 前詞(a) for w in 動)):
            return None
    else:
        同 = {'has': 'have', 'had': 'have', 'have': 'have'}
        if 同.get(前詞(a), 前詞(a)) != 同.get(前詞(b), 前詞(b)) or 前詞(a) in ('', 'is', 'are', 'was', 'were'):
            return None
    人 = set(re.findall('\\b([A-Z][a-z]+)\\b', ' '.join(句們[:-1]))) - _四十非名
    問人 = set(re.findall('\\b([A-Z][a-z]+)\\b', 句們[-1][1:])) & 人
    if len(人) >= 2 and len(問人) == 1:
        return None
    import 英文讀解_A1九六 as _96
    if _96.擋並列(全, 句們[-1]):
        return None
    if __import__('英文樣板_A1三十一').修飾不合(句們[:-1], 句們[-1]):
        return None
    v = Fraction(a.group(0)) + Fraction(b.group(0))
    return _三二結果(v, [f'短句：並列兩個量 {a.group(0)}｜{b.group(0)}', f'所求：合計 ＝ {a.group(0)} ＋ {b.group(0)} ＝ {v}'])

def _四十平均(q):
    if not _四十開('四十平均'):
        return None
    句們 = _三九全(q)
    if len(句們) < 2:
        return None
    問 = 句們[-1].lower()
    if not re.search('\\b(?:mean|average)\\b', (全 := ' '.join(句們).lower())) or re.search('\\b(?:speed|rate|per|mph|an hour|each hour)\\b', 問):
        return None
    陳 = ' '.join(句們[:-1])
    陳 = re.sub('\\b(?:first|last|next|other|previous) \\d+\\b', ' ', 陳)
    mA = re.search('\\baverage (?:[a-z]+ ){0,2}(?:of )?(\\d+(?:\\.\\d+)?)\\b', 陳.lower())
    if mA:
        if not re.search('\\b(?:third|fourth|fifth|sixth|last|next|final|remaining)\\b', 問):
            return None
        A = Fraction(mA.group(1))
        其 = [m for m in re.finditer('\\b\\d+(?:\\.\\d+)?\\b', 陳.lower()) if m.start() != mA.start(1)]
        k = len(其)
        止, 退 = _四七零積木.平均止(陳)
        if 退:
            return None
        ks = [m for m in 其 if Fraction(m.group(0)) == k and re.match(_四七零積木.平均期數RE(止), 陳.lower()[m.end():])]
        if k < 2 or len(ks) != 1:
            return None
        已 = [Fraction(m.group(0)) for m in 其 if m is not ks[0]]
        v = k * A - sum(已)
        if v <= 0:
            return None
        return _三二結果(v, [f"短句：目標平均 {A}｜共 {k} 期｜已知 {' ＋ '.join((str(x) for x in 已))}", f'所求：{k} × {A} − {sum(已)} ＝ {v}'])
    if not re.search('\\b(?:what (?:is|was|are)|find|calculate)\\b[^?]*\\b(?:mean|average) of\\b', 問):
        return None
    if _三九數們(句們[-1]):
        return None
    數們 = re.findall('\\b\\d+(?:\\.\\d+)?\\b(?! ?/)', 陳)
    if len(數們) < 3:
        return None
    值 = [Fraction(x) for x in 數們]
    for n in sorted(set(值)):
        c = 值.count(n)
        if n == len(值) - c and re.search('\\b' + re.escape(str(n)) + ' (?:games|days|weeks|tests|students|people|classes|months|players|items|times|hours|years|rounds|matches|quizzes|nights|sessions|trips|kinds|types|flavors)\\b', 陳):
            值 = [x for x in 值 if x != n]
            break
    if len(值) < 3:
        return None
    v = sum(值) / len(值)
    捨 = re.search('\\b(?:round(?:ed)?|to) (?:it |your answer |the answer |the mean |the average )?(?:to )?the nearest (tenth|hundredth|whole number|whole|integer|one)\\b', 全) if _四一開('四一平均捨入') else None
    if 捨 and (v * 10).denominator != 1:
        位 = {'tenth': 1, 'hundredth': 2}.get(捨.group(1), 0)
        x = v * 10 ** 位
        r = Fraction(int(x + Fraction(1, 2)), 10 ** 位)
        return _三二結果(r, [f"短句：資料 {', '.join((str(x) for x in 值))}（{len(值)} 個）", f'所求：平均 ＝ {sum(值)} ÷ {len(值)} ＝ {v}，題目要 nearest {捨.group(1)} → {r}'])
    if (v * 10).denominator != 1:
        return None
    return _三二結果(v, [f"短句：資料 {', '.join((str(x) for x in 值))}（{len(值)} 個）", f'所求：平均 ＝ {sum(值)} ÷ {len(值)} ＝ {v}'])
_三九序數 = {'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10, 'eleventh': 11, 'twelfth': 12, 'fifteenth': 15, 'twentieth': 20}

def _三九週期同時(q):
    if not _三九開('三九週期同時'):
        return None
    句們 = _三九全(q)
    if len(句們) < 2:
        return None
    全 = ' '.join(句們)
    全 = re.sub('\\bevery (' + '|'.join(_三九序數) + ')\\b', lambda m: f'every {_三九序數[m.group(1).lower()]}th', 全, flags=re.I)
    ql = 句們[-1].lower()
    if not re.search('\\b(?:both|together|same time|again|simultaneously|at once)\\b', ql) or re.search('\\b(?:how many times|total|in all|altogether)\\b', ql):
        return None
    mq = re.search('\\b(?:how many|in how many|after how many|how long)(?: ([a-z]+))?\\b', ql)
    if not mq:
        return None
    週 = re.findall('\\bevery (\\d+)(?:st|nd|rd|th)? ([a-z]+)\\b', 全, flags=re.I)
    if len(週) < 2:
        return None
    單 = {_單(u) for _, u in 週}
    if len(單) != 1:
        return None
    u = 單.pop()
    if mq.group(1) and _單(mq.group(1)) != u and (not mq.group(1) == 'long'):
        return None
    其他 = _三九數們(re.sub('\\bevery \\d+(?:st|nd|rd|th)? [a-z]+|\\b\\d+ dollars? bills?\\b', ' ', 全, flags=re.I))
    if any((x not in (str(len(週)), '1') for x in 其他)):
        return None
    from math import gcd
    v = 1
    for n, _ in 週:
        if int(n) <= 0:
            return None
        v = v * int(n) // gcd(v, int(n))
    return _三二結果(Fraction(v), [f'短句：週期 ' + '、'.join((f'every {n} {x}' for n, x in 週)) + '，同一刻開始', f'所求：再同時＝LCM(' + ', '.join((n for n, _ in 週)) + f') ＝ {v} {u}'])
_三九補中 = []
_三九祈使 = {'find', 'calculate', 'compute', 'suppose', 'assume', 'let', 'note', 'determine', 'give', 'show', 'use', 'round', 'express', 'write', 'consider', 'imagine', 'remember', 'explain', 'estimate', 'solve', 'add', 'subtract', 'multiply', 'divide'}

def _三九三單動(w):
    w = w.lower()
    if not w.endswith('s') or w.endswith('ss') or len(w) < 4:
        return None
    for 原 in ([w[:-3] + 'y'] if w.endswith('ies') else []) + ([w[:-2]] if w.endswith('es') else []) + [w[:-1]]:
        L = _載('語法模組_語形還原', ('語形', '還原.py'))
        try:
            if L is not None and any((c[0] == 'v' and c[1] == 原 for c in L._候選(原))):
                return 原
        except Exception:
            pass
        if 原 in _三九常動:
            return 原
    return None
_三九常動 = {'pay', 'buy', 'give', 'sell', 'spend', 'get', 'take', 'make', 'put', 'keep', 'lose', 'find', 'eat', 'use', 'save', 'earn', 'add', 'receive', 'collect', 'pick', 'bake', 'plant', 'drive', 'walk', 'run', 'read', 'write', 'work', 'share', 'split', 'divide', 'pour', 'drain', 'fill', 'pack', 'set', 'need', 'want', 'have', 'owe', 'borrow', 'lend', 'return', 'trade', 'cut', 'throw', 'break', 'donate'}

def _三九補主詞(q):
    句們 = [x for x in 題文正規.切句(q.strip(), '舊') if x]
    if len(句們) < 2:
        return q
    out, 改 = ([], False)
    for i, s in enumerate(句們):
        m = re.match('([A-Z][a-z]+)\\s+(\\S+)', s)
        if i > 0 and m and (not s.rstrip().endswith('?')) and (m.group(1).lower() not in _三九祈使):
            原 = _三九三單動(m.group(1))
            後 = m.group(2).lower()
            後好 = re.match('(?:\\d|\\$|a$|an$|the$|with$|for$|to$|on$|in$|at$|from$|all$|some$|her$|his$|their$|it$|them$|each$|another$|one$|two$|three$|another$)', 後)
            ms = re.match('(?:([A-Z][a-z]+)|(He|She))\\b\\s+(\\w+)', 句們[i - 1])
            if 原 and 後好 and ms and (ms.group(1) not in ('The', 'A', 'An', 'There', 'This', 'That', 'It', 'Each', 'Every', 'If', 'When', 'After', 'Before', 'Then', 'In', 'On', 'At')) and (not 原 in _三九祈使):
                主 = ms.group(1) or ms.group(2)
                s = f'{主} {m.group(1).lower()}' + s[len(m.group(1)):]
                改 = True
        out.append(s)
    return ' '.join(out) if 改 else q
_三九硬幣 = {'penny': Fraction(1, 100), 'pennies': Fraction(1, 100), 'nickel': Fraction(5, 100), 'dime': Fraction(10, 100), 'quarter': Fraction(25, 100), 'half-dollar': Fraction(50, 100), 'half dollar': Fraction(50, 100)}

def _三九硬幣合計(q):
    if not _三九開('三九硬幣合計'):
        return None
    句們 = _三九全(q)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    ql = re.sub('\\s+\\?', '?', 句們[-1].lower())
    if not re.fullmatch('how much money (?:did|does|do|has|have) [a-z]+ (?:have|has|find|found|get|got|collect|collected|save|saved|earn|earned)(?: [a-z ]+)?\\?', ql) or re.search('\\b(?:left|more|each|now|spend|spent|than|after|before)\\b', ql):
        return None
    事 = ' '.join(句們[:-1])
    el = 事.lower()
    if re.search('\\b(?:spent|spend|gave|give|lost|lose|left|bought|buy|more|than|each|every|per|sold|cost|costs|paid|pay|\\$|dollars?|cents?|times|half of|twice)\\b', re.sub('\\bhalf[- ]dollars?\\b', '硬', el)):
        return None
    pat = '\\b(\\d+(?:\\.\\d+)? dozen|\\d+|a|an|one) (pennies|penny|nickels?|dimes?|quarters?|half[- ]dollars?)\\b'
    項 = re.findall(pat, el)
    if not 項 or len(_三九數們(re.sub(pat, ' ', el))) != 0:
        return None
    總 = Fraction(0)
    步 = []
    for n, c in 項:
        k = Fraction(1) if n in ('a', 'an', 'one') else Fraction(n.split()[0]) * 12 if 'dozen' in n else Fraction(n)
        c2 = 'pennies' if c == 'pennies' else re.sub('s$', '', c.replace('half dollar', 'half-dollar'))
        面 = _三九硬幣.get(c2)
        if 面 is None:
            return None
        總 += k * 面
        步.append(f'{k} {c2} × {面}')
    if len(項) == 1 and 'dozen' not in 項[0][0] and (項[0][0] in ('a', 'an', 'one')):
        return None
    return _三二結果(總, [f'短句：硬幣 ' + '、'.join((f'{n} {c}' for n, c in 項)), f'所求：錢（dollars）＝ ' + ' ＋ '.join(步) + f' ＝ {總}'])

def _拒後族串():
    return (_二五事實比, _二五每件合計, _二五分組, _二六需要, _二七數列, _二七食譜, _二七時段帳, _二七前後賺, _二七兩動比, _二七全程, _二七均分人, _二七括號名, _二八比較鏈, _二八前後未知, _二八分裝, _二八需有, _二八每件乘, _二九等分餘, _二九兩值差, _二九目標缺口, _二九花費合計, _二九每件乘二, _二九上位合計, _三十單帳, _三十兩數差, _三十同物合計, _三十兩數剩, _三一需缺, _三一列項差, _三一件酬, _三一前後差, _三一碼帳, _三一分項加權, _三一率期, _三一裝箱, _三一合計單價, _三一年齡前後, _三一比例率, _三一列舉取出, _三一倍鏈, _三一每人一個, _三一時長合計, _三一週期同時, _三二平分每, _三二同物合計, _三二部分求餘, _三二比後合計, _三二率和, _三二去向差, _三二分組, _三二件價, _三二百分補, _三二件屬合計, _三二百分反推, _三二倍和齡, _三二均分鏈, _三二商餘, _三三率和, _三三各天加總, _三三每件坐, _三三總扣份, _三三件屬乘, _三三每件合計, _三三缺量換單位, _三三連切, _三三票價人, _三三剩餘鏈, _三三裝盒停, _三三分數拿走, _三三段長, _三四否定略, _三四單帳流, _三五部件數, _三五分項選, _三五泛稱合計, _三五容斥分, _三五時段比, _三五時點帳, _三六百分淘汰, _三六多於反求, _三六缺錢, _三七連續整數, _三七反求起始, _三七容量分數, _三七已會剩天, _三七率目標剩, _三七舊換新, _三七免費, _三七三點距離, _三七百分缺席, _三七加班, _三七整箱, _三七分組補, _三七兩段賣利潤, _三七食譜差, _三七前後加, _三七需缺, _三七屬性差, _三七容器分數用, _三八期率乘, _三八路程剩, _三八等分長, _三八最少容器, _三八兩段率剩, _三八期鏈, _三八差問, _三八件數合計, _三八省略合計, _三八百分鏈, _三九最少全滿, _三九比數, _三九硬幣合計, _三九週期同時, _四十比例分, _四十平均, _四十二數合計, _四一圓屬性)
_族例外已記 = set()
_族限秒 = 0.5

def _族例外記(f, q, e, 類別='例外'):
    import json
    import time
    鍵 = (getattr(f, '__name__', str(f)), type(e).__name__, q[:80])
    if 鍵 in _族例外已記:
        return
    _族例外已記.add(鍵)
    try:
        tb = e.__traceback__
        while tb is not None and tb.tb_next is not None:
            tb = tb.tb_next
        行 = tb.tb_lineno if tb is not None else None
        with open(os.path.join(_HERE, '英文階梯', '族例外.jsonl'), 'a', encoding='utf-8') as fh:
            fh.write(json.dumps({'時間': time.strftime('%Y-%m-%d %H:%M:%S'), '族': 鍵[0], '類別': 類別, '例外': f'{type(e).__name__}: {e}', '行': 行, '題': q[:300]}, ensure_ascii=False) + '\n')
    except Exception:
        print(f'[族例外] {鍵[0]} {type(e).__name__}: {e}', file=sys.stderr)
_訂正中 = ContextVar('英文讀解訂正中', default=False)

def _四十開(名):
    return os.environ.get('英文讀解_四十無') != '1' and 開(名)
_四十千分RE = re.compile('(?<![\\d.,])(\\d{1,3}(?:,\\d{3})+)(?![\\d,])')

def _四十千分(q):
    if not _四十開('四十千分'):
        return q
    if ',' in q:
        q = _四十千分RE.sub(lambda m: m.group(1).replace(',', ''), q)
    return re.sub('\\bmL\\b', 'ml', q) if 'mL' in q else q
_四十倒入RE = re.compile('\\b(pour(?:s|ed)?) (\\d+(?:\\.\\d+)?) ([a-z]+)( of [a-z]+(?: [a-z]+)?)? (?:into|in) (?P<限定>a|an|his|her|their|its|the|another|one|each) (?P<容器>[a-z]+)\\b')
_四十倒出RE = re.compile('\\b(pour(?:s|ed)?) (\\d+(?:\\.\\d+)?) ([a-z]+)( of [a-z]+(?: [a-z]+)?)? out of (?:a|an|his|her|their|its|the) ([a-z]+)\\b')
_四十用 = {'pour': 'use', 'pours': 'uses', 'poured': 'used'}

def _四十換單位(q):
    if not _四十開('四十換單位'):
        return q
    句們 = 題文正規.切句(q.strip(), '舊')
    if len(句們) < 2:
        return q
    mq = re.search('\\bhow many ([a-z]+)\\b', 句們[-1].lower())
    if not mq or not 單位換算.單位(mq.group(1)):
        return q
    換 = [0]

    def f(m):
        u = m.group(2)
        倍 = 單位換算.倍(單位換算.數後單位(u), mq.group(1))
        if 倍 is None or u == mq.group(1):
            return m.group(0)
        v = Fraction(m.group(1).replace(',', '')) * 倍
        if (v * 1000).denominator != 1:
            return m.group(0)
        換[0] += 1
        s = str(v.numerator // v.denominator) if v.denominator == 1 else f'{float(v):g}'
        return f'{s} {mq.group(1)}'
    新 = [re.sub('\\b(\\d+(?:\\.\\d+)?) ?(L|[a-z]+)\\b', f, EJ.數字詞(s)) for s in 句們[:-1]]
    return ' '.join(新 + [句們[-1]]) if 換[0] else q

def _四十倒出(q, 核範圍=False):
    if 'pour' not in q:
        return (q, False)
    句們 = 題文正規.切句(q.strip(), '舊')
    新 = []
    範圍待定 = False
    for i, s in enumerate(句們):
        if i == len(句們) - 1:
            新.append(s)
            continue

        def f入(m):
            nonlocal 範圍待定
            if 核範圍 and m.group('限定') in {'his', 'her', 'their', 'its', 'another', 'one', 'each'}:
                範圍待定 = True
                return m.group(0)
            if m.group('限定') in {'his', 'her', 'their', 'its', 'another', 'one', 'each'} and _四十開('四十倒出收窄'):
                return m.group(0)
            y = m.group('容器')
            其他 = ' '.join(句們[:i] + 句們[i + 1:]) + ' ' + s[:m.start()] + ' ' + s[m.end():]
            if re.search('\\b' + re.escape(y) + 's?\\b', 其他, re.I):
                return m.group(0)
            return f"{_四十用[m.group(1)]} {m.group(2)} {m.group(3)}{m.group(4) or ''}"

        def f出(m):
            return f"{_四十用[m.group(1)]} {m.group(2)} {m.group(3)}{m.group(4) or ''}"
        s2 = _四十倒入RE.sub(f入, s)
        s2 = _四十倒出RE.sub(f出, s2)
        新.append(s2)
    return (' '.join(新), 範圍待定)

def _四一開(名):
    return os.environ.get('英文讀解_四一無') != '1' and 開(名)
_四一可負RE = re.compile('\\b(?:negative|below zero|minus|temperature|degrees?|deficit|loss|profit|net|elevation|sea level|overdrawn|debt|change in)\\b', re.I)

def _四一負守(q, r):
    if r.get('status') != 'ok' or not _四一開('四一負數守門'):
        return r
    try:
        v = Fraction(r['value'])
    except Exception:
        return r
    if v >= 0 or _四一可負RE.search(q) or re.search('(?<![\\w.])-\\d|\\ba number\\b|\\bthe number\\b', q):
        return r
    因 = '答案為負（題目沒說可以是負的；多半是缺量或方向讀錯）'
    return {'status': 'refuse', '路由': r.get('路由', '英文讀解'), 'value': None, '推測': False, '拒因': 因, '過程': [*[x for x in r.get('過程', []) if not str(x).startswith('答：')], f'沒答：{因}（原答 {v}）']}

def _四一條件事實(q):
    if not _四一開('四一條件事實') or not re.search('\\b[Ii]f\\b', q):
        return q
    句們 = 題文正規.切句(q.strip(), '舊')
    for _ in range(2):
        末 = 句們[-1]
        if not 末.rstrip().endswith('?'):
            break
        m = re.match('If (?P<c>[^?]+?),\\s*(?:then\\s+)?(?P<q>(?:[Hh]ow|[Ww]hat)\\b.*)$', 末) if _四一開('四一條件前置') else None
        if m:
            c, ask = (m.group('c'), m.group('q'))
        else:
            m = re.match('(?P<q>(?:How|What)\\b[^?]+?),? if (?P<c>[^?]+)\\?$', 末) if _四一開('四一條件後置') else None
            if not m:
                break
            c, ask = (m.group('c'), m.group('q') + '?')
        if re.search("\\b(?:[Ii]f|had not|hadn't|instead|would have|were to|was to)\\b", c):
            break
        if not re.search('\\d|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|hundred)\\b', c, re.I) or re.search('\\b(?:this|next|last) (?:year|season|month|week|semester|summer|winter)\\b|\\btoday\\b|\\btonight\\b', c, re.I) or re.search('\\b(?:a|per|each|every) (?:day|week|month|year)\\b', c, re.I) or re.search('\\bper [a-z]+|\\b(?:an|a) (?:hour|minute|mile|gallon|liter|second)\\b|\\bmph\\b', c, re.I):
            break
        if re.search('\\bhow (?:many|much) (?:more |fewer )?(?:miles|kilometers|km|feet|meters|yards)\\b|\\bhow far\\b', ask, re.I):
            break
        if re.search('\\bput(?:s)? \\d', c) and re.search('\\bleft\\b', ask):
            break
        子 = _三一切and(c)
        句們 = 句們[:-1] + [x[0].upper() + x[1:] + '.' for x in 子 if x] + [ask[0].upper() + ask[1:]]
    return ' '.join(句們)
_四一倒自RE = re.compile('\\b(pour(?:s|ed)?) (\\d+(?:\\.\\d+)?) ([a-z]+)( of [a-z]+)? from (?:the|her|his|their|its|a|an) ([a-z]+) (?:into|in) (?:the|her|his|their|its|a|an|another) [a-z]+\\b')
_四一倒中 = []

def _四一圓屬性(q):
    if not _四一開('四一圓屬性') or not re.search('\\b(?:diameter|radius)\\b', q):
        return None
    句們 = 題文正規.切句(EJ.數字詞(q).strip(), '舊')
    if len(句們) < 2:
        return None
    事 = []
    for s in 句們[:-1]:
        for m in re.finditer('\\b(?:the |a |an |his |her )?(?:(?:circular|round|old|big|small) )?([a-z]+) (?:has|had) a (diameter|radius) of (\\d+(?:\\.\\d+)?) ([a-z]+)\\b', s, re.I):
            事.append((_單(m.group(1).lower()), m.group(2).lower(), Fraction(m.group(3)), m.group(4)))
        for m in re.finditer('\\bthe (diameter|radius) of (?:the |a |his |her )?([a-z]+) is (\\d+(?:\\.\\d+)?) ([a-z]+)\\b', s, re.I):
            事.append((_單(m.group(2).lower()), m.group(1).lower(), Fraction(m.group(3)), m.group(4)))
        for m in re.finditer('\\b(?:round |circular )?([a-z]+) with a (diameter|radius) of (\\d+(?:\\.\\d+)?) ([a-z]+)\\b', s, re.I):
            事.append((_單(m.group(1).lower()), m.group(2).lower(), Fraction(m.group(3)), m.group(4)))
    事 = list(dict.fromkeys(事))
    if len(事) != 1:
        return None
    物, 屬, v, u = 事[0]
    if len(re.findall('\\d+(?:\\.\\d+)?', ' '.join(句們))) != 1:
        return None
    ql = 句們[-1].lower()
    m = re.fullmatch("what is (?:the |a |an )?([a-z]+)'s (radius|diameter|circumference)\\?", ql) or re.fullmatch('what is the (radius|diameter|circumference) of (?:the |a )?([a-z]+)\\?', ql)
    if not m:
        return None
    問物, 問屬 = (m.group(1), m.group(2)) if m.group(2) in ('radius', 'diameter', 'circumference') else (m.group(2), m.group(1))
    if _單(問物) != 物:
        return None
    d = v if 屬 == 'diameter' else 2 * v
    答 = {'radius': d / 2, 'diameter': d, 'circumference': Fraction(314, 100) * d}[問屬]
    return _三二結果(答, [f"短句：（物＝{物}，屬性＝{('直徑' if 屬 == 'diameter' else '半徑')}）＝ {v} {u}", f'所求：{物} 的 {問屬} ＝ ' + {'radius': f'{d} ÷ 2', 'diameter': f'{d}', 'circumference': f'3.14 × {d}'}[問屬] + f' ＝ {答}'])

def _四一倒自位置(q):
    if 'pour' not in q or not _四一開('四一倒自位置'):
        return q
    句們 = 題文正規.切句(q.strip(), '舊')
    ql = 句們[-1].lower()
    新 = []
    for s in 句們[:-1]:

        def f(m):
            y = _單(m.group(5))
            if not re.search('\\b(?:left|remaining|remains|remain) in (?:the|her|his|their|its) ' + re.escape(m.group(5)) + 's?\\b', ql) and (not re.search('\\bin (?:the|her|his|their|its) ' + re.escape(y) + ' (?:now|left)\\b', ql)):
                return m.group(0)
            return f"{_四十用[m.group(1)]} {m.group(2)} {m.group(3)}{m.group(4) or ''}"
        新.append(_四一倒自RE.sub(f, s))
    return ' '.join(新 + [句們[-1]])

def _四二開(名):
    return os.environ.get('英文讀解_四二無') != '1' and 開(名)
_四二剝中 = []
_子句解壓中 = []
_四二量詞 = _三八量詞[:-3] + '|double|triple|quadruple|equal|equally|same|per|only|except|extra|total|score|several|many|much|few)\\b'
_四二否定 = "\\b(?:will not|won't|would not|wouldn't|cannot|can't|could not|couldn't|did not|didn't|does not|doesn't|was not|wasn't|were not|weren't|is not able|unable)\\b"

def _四二名(s):
    t = re.sub('^[^,]{0,80},\\s*', '', s) if ',' in s[:82] else s
    m = re.match('([A-Z][a-z]+)\\b', t)
    if not m or m.group(1).lower() in _FN or m.group(1).lower() in _STOP:
        return None
    return m.group(1)

def _四二剝無數句(q):
    句們 = 題文正規.切句(q.strip(), '舊')
    if len(句們) < 3 or not 句們[-1].endswith('?'):
        return q
    有數句 = [bool(re.search('\\d', EJ.數字詞(s))) for s in 句們]
    if os.environ.get('殘句數詞回指守門', '1') != '0':
        有數句 = [本來有數 or bool(re.search('(?i)\\bone\\s+of\\b', s)) or any((re.match('(?i)\\s+of\\b', s[m.end():]) for m in EJ._RE數.finditer(s))) for s, 本來有數 in zip(句們, 有數句)]

    def 名詞們(s):
        return {_單(w) for w in re.findall('(?<![A-Za-z])[a-z]+', s) if w not in _FN and w not in _STOP and (len(w) > 2)}
    他物 = set()
    for i, s in enumerate(句們):
        if 有數句[i] or i == len(句們) - 1:
            他物 |= 名詞們(s)
    留, 剝名, 剝了 = ([], None, False)
    for i, s in enumerate(句們[:-1]):
        有數 = bool(有數句[i]) or bool(re.search('\\b(?:a|one) (?:dozen|pair|half|third|quarter)\\b', s, re.I))
        if 有數 or re.match('(?i)if\\b', s) or '?' in s:
            if 剝名:
                m = re.match('(He|She|They)\\b', s)
                if m:
                    if not re.search('\\b' + re.escape(剝名) + '\\b', 句們[-1]):
                        return q
                    s = 剝名 + s[m.end():]
            留.append(s)
            剝名 = None
            continue
        量 = [m for m in re.finditer(_四二量詞, s, re.I)]
        ok = True
        if os.environ.get('殘句量詞拒', '1') != '0' and re.search('(?i)\\b(?:half|halves|thirds?|quarters?|fourths?|fifths?|twice|double|triple|thrice|times as (?:many|much)|percent)\\b[^.?!]*?\\bof (?:them|it|those|these|his|her|their|the)\\b|%', s):
            ok = False
        for m in 量:
            後 = re.match('\\s+(?:the |of the |of |his |her |their )?([a-z]+)', s[m.end():])
            if not 後 or _單(後.group(1)) in 他物:
                ok = False
                break
        if ok and 名詞們(s) & 他物 and (not re.search(_四二否定, s, re.I)):
            ok = False
        if not ok:
            留.append(s)
            剝名 = None
            continue
        剝了 = True
        剝名 = _四二名(s) or 剝名
    if not 剝了 or not 留:
        return q
    return ' '.join(留 + [句們[-1]])
_四二容器 = '(?:box|boxes|bag|bags|jar|jars|basket|baskets|envelope|envelopes|drawer|drawers|bin|bins|case|cases|crate|crates|pile|piles|album|albums|folder|folders)'
_四二過去 = '(?:[a-z]+ed|bought|sold|made|found|lost|gave|took|ate|got|won|spent|paid|sent|brought|caught|threw)'

def _四二入口正規(q):
    if _四二開('四二帶分數'):

        def 帶(m):
            a, b, c = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
            if not 0 < b < c:
                return m.group(0)
            v = Fraction(a) + Fraction(b, c)
            d = v.denominator
            while d % 2 == 0:
                d //= 2
            while d % 5 == 0:
                d //= 5
            if d != 1:
                return f'{v.numerator}/{v.denominator}'
            return f'{float(v):.6f}'.rstrip('0').rstrip('.')
        q = re.sub('(?<![\\d/.,])(\\d+) (\\d+)/(\\d+)(?![\\d/])', 帶, q)
    if _四二開('四二共用數量'):
        q = re.sub('\\b(' + _四二過去 + ') and (' + _四二過去 + ') (\\d+(?:\\.\\d+)? [a-z]+)\\b', lambda m: f'{m.group(1)} {m.group(3)} and {m.group(2)} {m.group(3)}', q)
    if _四二開('四二放進容器'):
        句們 = 題文正規.切句(q.strip(), '舊')
        十七 = os.environ.get('讀英文十七放入正規', '1') not in ('0', 'false', 'False')
        問尾 = 句們[-1].split(',')[-1] if 句們 else ''
        if len(句們) >= 2 and (re.search('\\b(?:left|remaining|remain)\\b', 問尾, re.I) or (十七 and re.search('\\b(?:does|do|did) (?:[A-Z][a-z]+|he|she|they) (?:still )?have now\\b', 問尾, re.I))):
            動 = __import__('規則語言').編譯('移轉·放入動詞') if 十七 else '(?:put|puts|placed|places)'
            二三 = 十七 and os.environ.get('讀英文二十三放入定冠', '1') not in ('0', 'false', 'False') and re.search('\\b(?:does|do|did) (?:[A-Z][a-z]+|he|she|they) (?:still )?have now\\b', 問尾, re.I)
            冠 = '(?:one|a|an|another|the|his|her|their)' if 二三 else '(?:one|a|an|another)'
            物 = '(?: [a-z]+)?' if 二三 else ' [a-z]+'
            q = re.sub('\\b' + 動 + '( \\d+(?:\\.\\d+)?' + 物 + ') (?:in|into) ' + 冠 + ' ' + _四二容器 + '\\b', 'uses\\1', q)
    return q

def _四三開(名):
    return os.environ.get('英文讀解_四三無') != '1' and 開(名)

def _四三入口正規(q):
    if os.environ.get('英文讀解_四三無') == '1':
        return q
    if _四三開('四三自取'):
        m = re.match('\\s*([A-Z][a-z]+) had (\\d+(?:\\.\\d+)?|some) ([A-Za-z][a-z]*)\\. \\1 took (\\d+(?:\\.\\d+)?) from (?:him|her)\\.', q)
        if m and (not set(re.findall('\\b[A-Z][a-z]+\\b', q)) - {m.group(1), 'Now', 'How', 'What', m.group(3)}):
            q = re.sub(f'\\b{m.group(1)} took {re.escape(m.group(4))} from (?:him|her)\\.', f'{m.group(1)} lost {m.group(4)} {m.group(3)}.', q, 1)
    if _四三開('四三決定加入'):
        q = re.sub('\\b(\\d+(?:\\.\\d+)? [a-z]+) decided to join( in| them| us)?\\b', lambda m: f"{m.group(1)} joined{m.group(2) or ' in'}", q)
    if _四三開('四三包裝干擾') and (not re.search('\\b(?:package|packages|pack|packs)\\b', 題文正規.切句(q.strip(), '舊')[-1], re.I)):
        q = re.sub('(?:^|(?<=[.!?] ))Each [a-z]+ comes in a package of \\d+\\.\\s*', '', q)
    if _四三開('四三買走某人的'):
        q = re.sub("\\b([A-Z][a-z]+) bought (\\d+(?:\\.\\d+)?) of ([A-Z][a-z]+) ?'s ([a-zA-Z][a-zA-Z ]*?) ?\\.", lambda m: f'{m.group(3)} sold {m.group(2)} {m.group(4)} to {m.group(1)}.' if m.group(1) != m.group(3) else m.group(0), q)
        q = re.sub("\\b([A-Z][a-z]+) (?:took|stole) (\\d+(?:\\.\\d+)?) of ([A-Z][a-z]+) ?'s ([a-zA-Z][a-zA-Z ]*?) ?\\.", lambda m: f'{m.group(3)} lost {m.group(2)} {m.group(4)}.' if m.group(1) != m.group(3) else m.group(0), q)
    if _四三開('四三放進容器'):
        q = re.sub('\\b(put|puts|placed|places|packed|packs) (\\d+(?:\\.\\d+)?) of (?:those|these|the|her|his|their) ([a-z]+) (in|into) an empty (' + _四二容器 + ')\\b', '\\1 \\2 \\3 \\4 a \\5', q)
        q = re.sub('\\b(put|puts|placed|places|packed|packs) (\\d+(?:\\.\\d+)?) of (?:those|these|the|her|his|their) ([a-z]+) (in|into) (a|an|one) ', '\\1 \\2 \\3 \\4 \\5 ', q)
        q = re.sub('\\bHow many of the (?:collected|remaining|original) ([a-z]+)\\b', 'How many \\1', q)
        句們 = 題文正規.切句(q.strip(), '舊')
        if len(句們) >= 3 and re.search('\\b(?:have|has)\\b', 句們[-1]) and (not re.search('\\b(?:in|inside) (?:the|her|his|their) (?:wallet|pocket|purse)\\b', 句們[-1])):
            留 = [s for s in 句們[:-1] if not re.fullmatch('(?:[A-Z][a-z]+|He|She) (?:puts|put|placed|places) (?:those|these|the) (\\d+(?:\\.\\d+)?) [a-z]+ (?:in|into) (?:her|his|their) (?:wallet|pocket|purse)\\.', s)]
            if len(留) == len(句們) - 1 - 1:
                q = ' '.join(留 + [句們[-1]])
    if _四三開('四三給予句') and (not re.search('\\b(?:receive|received|get from|got from|gift|gifted|gifts|contribute|contributed|contributes)\\b', 題文正規.切句(q.strip(), '舊')[-1])):
        _給 = {'gifted': 'gave', 'gifts': 'gives', 'gift': 'give', 'contributed': 'gave', 'contributes': 'gives', 'contribute': 'give'}

        def _給換(m):
            v, rest = (m.group(1), m.group(2))
            if v.startswith('contribut') and (not re.search('\\bto (?:the |his |her |their |a |an )?[A-Za-z]', rest)):
                return m.group(0)
            return _給[v] + ' ' + rest
        q = re.sub('\\b(gifted|gifts|contributed|contributes) ((?:(?:him|her|them|[A-Z][a-z]+|(?:his|her|their) [a-z]+) )?(?:another |an additional |)\\d+(?:\\.\\d+)?(?: of (?:his|her|their|them))? [^.?!]*)', _給換, q)
    if _四三開('四三走速換時') and re.search('\\b[Hh]ow many (minutes|hours)\\b.*\\b(?:whole|total|in all|altogether)\\b', q):
        _ing = {'walks': 'walking', 'runs': 'running', 'swims': 'swimming', 'rides': 'riding', 'drives': 'driving', 'flies': 'flying', 'crawls': 'crawling'}

        def _時(m):
            t = Fraction(m.group(3)) / Fraction(m.group(5))
            if t.denominator != 1:
                return m.group(0)
            return f'{m.group(1)} spends {t} {m.group(6)}s {_ing[m.group(2)]}'
        q = re.sub('\\b(it|he|she|they) (walks|runs|swims|rides|drives|flies|crawls) (\\d+(?:\\.\\d+)?) ([a-z]+) at (\\d+(?:\\.\\d+)?) \\4 per (minute|hour)\\b', _時, q)
    if _四三開('四三形容並列'):
        q = re.sub('\\b(\\d+(?:\\.\\d+)?) ([a-z]+) and (\\d+(?:\\.\\d+)?) ([a-z]+) ([a-z]+s)\\b', lambda m: f'{m.group(1)} {m.group(2)} {m.group(5)} and {m.group(3)} {m.group(4)} {m.group(5)}' if m.group(2) in _四三對比詞 and m.group(4) in _四三對比詞 else m.group(0), q)
    if _四三開('四三並列加入'):
        q = re.sub('\\b(\\d+(?:\\.\\d+)?) more ([a-z]+) and (\\d+(?:\\.\\d+)?) more ([a-z]+) (joined|came to) (the [a-z]+|them)\\.', lambda m: f'{m.group(1)} more {m.group(2)} {m.group(5)} {m.group(6)}. {m.group(3)} more {m.group(4)} {m.group(5)} {m.group(6)}.', q)
    if _四三開('四三但句'):
        q = re.sub('\\s?, but ((?:the )?(?!he\\b|she\\b|they\\b|then\\b|it\\b|we\\b|i\\b)[a-z]+) ((?:[a-z]+ed|ate|took|stole|ruined) \\d)', lambda m: f'. {m.group(1)[0].upper() + m.group(1)[1:]} {m.group(2)}', q)
    if _四三開('四三鋸木'):
        m = re.match('\\s*An? [a-z]+ (?:bought|had|has|got) a piece of ([a-z]+) that (?:was|is) (\\d+(?:\\.\\d+)?) ([a-z]+) long ?\\. (?:Then )?(he|she|they) (?:sawed|sawn|cut|sawed off|cut off) (\\d+(?:\\.\\d+)?) \\3 off(?: the end)? ?\\. (How long is the piece of \\1 now ?\\?)\\s*$', q)
        if m:
            q = f'A {m.group(1)} is {m.group(2)} {m.group(3)} long. {m.group(4).capitalize()} cut off {m.group(5)} {m.group(3)}. How long is the {m.group(1)} now?'
    return q

def _四四開(名):
    return os.environ.get('英文讀解_四四無') != '1' and 開(名)

def _四五開(名):
    return os.environ.get('英文讀解_四五無') != '1' and 開(名)

def _四五動作不同(敘, 問):
    數們 = list(re.finditer('\\b\\d+(?:\\.\\d+)?\\b', 敘))
    if len(數們) != 2:
        return False
    動們 = []
    for m in 數們:
        前w = re.findall('[A-Za-z]+', 敘[max(0, m.start() - 30):m.start()])
        動們.append(_二五正(前w[-1]) if 前w else None)
    if not (動們[0] and 動們[1] and (動們[0] != 動們[1]) and _四五是動詞(動們[0]) and _四五是動詞(動們[1])):
        return False
    qw = {_二五正(t) for t in re.findall('[A-Za-z]+', 問)}
    return not (動們[0] in qw and 動們[1] in qw)
_四五持有 = {'have', 'has', 'had', 'own', 'hold', 'possess', 'contain', 'keep', 'be', 'is', 'are', 'was', 'were', 'get', 'got'}

def _四五是動詞(w):
    try:
        vs = _WN.synsets(w, 'v')
        ns = _WN.synsets(w, 'n')
    except Exception:
        return False
    if not vs or w in _四五持有:
        return False
    if ns and ns[0].lexname() in ('noun.time', 'noun.location', 'noun.person', 'noun.group'):
        return False
    return True
_四四主 = '(?:[A-Z][a-z]+(?: [A-Z][a-z]+)?|[Hh]e|[Ss]he|[Tt]hey|[Ww]e|I|[Tt]he [a-z]+(?: [a-z]+)?)'
_四四數 = '(?:\\d+(?:\\.\\d+)?|a|an|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty)'
_四四價 = '(?:for|at) \\$\\d+(?:\\.\\d+)?(?: each| apiece| a piece| per [a-z]+)'
_四四字數 = {**_數詞表.一到(12), 'fifteen': 15, 'twenty': 20, 'twenty-five': 25, 'thirty': 30, 'forty': 40, 'fifty': 50}
_倍差as數 = '(?:\\d+(?:\\.\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty)'
_倍差as介 = ('to', 'for', 'in', 'at', 'on', 'from', 'of', 'with')
_倍差asRE = re.compile('(?:^|(?<=[.!?] ))(?P<pre>(?!If |When |How |What )[A-Z][^.!?]*? )(?P<x>' + _倍差as數 + ') (?P<d>more|fewer|less) than (?P<k>(?:' + _倍差as數 + ') times|twice|double|triple|thrice|half) the number of (?P<A>[a-z][a-z \\-]*?) as (?:(?:it|he|she|they|we|[A-Z][a-z]+|the [a-z]+(?: [a-z]+)?) (?:did|does|do|had|has|have|was|were|is|are) )?(?P<B>[a-z][a-z \\-]*?)\\.')

def 倍差as開():
    if '--不要讀解_倍差as正規' in sys.argv:
        return False
    v = _請求.取('倍差as正規')
    return str(v) not in ('0', 'False', 'false')

def _倍差as正規(q):
    if not 倍差as開() or (' times the number of ' not in q and ' the number of ' not in q):
        return q

    def _換(m):
        A, B = (m.group('A').strip(), m.group('B').strip())
        字A, 字B = (A.split(), B.split())
        if 字B[0] in _倍差as介:
            段 = 字A
            for i, w in enumerate(字A):
                if w in _倍差as介:
                    段 = 字A[:i]
                    break
            前 = [w for w in 段 if w.endswith('s') and (not w.endswith('ss'))][:1] or 段[-1:]
            if not 前:
                return m.group(0)
            B = ' '.join(前 + 字B)
        if A == B:
            return m.group(0)
        現在 = bool(re.search('\\b(?:is|are|has|have|sells|makes|does)\\b', m.group('pre')))
        k = m.group('k')
        return f"The number of {A} {('is' if 現在 else 'was')} {m.group('x')} {m.group('d')} than {k} the number of {B}."
    return _倍差asRE.sub(_換, q)

def _四四入口正規(q):
    if os.environ.get('英文讀解_四四無') == '1':
        return q
    if _四四開('四四各價拆') and (not re.search('\\bfree\\b|\\bdiscount|\\b\\d+ of the\\b|\\bof them\\b', q)):

        def _拆(m):
            S = m.group('s')
            S2 = S[0].upper() + S[1:]
            return f"{m.group('s')} {m.group('v')} {m.group('a')}. {S2} {m.group('v')} {m.group('b')}{m.group('t')}"
        q = re.sub(f'\\b(?P<s>{_四四主}) (?P<v>bought|buys|purchased|purchases|ordered|orders|sold|sells) (?P<a>{_四四數} [a-z][a-z \\-]*? {_四四價}),? and (?P<b>{_四四數} [a-z][a-z \\-]*? {_四四價})(?P<t>(?=[.?!]))', _拆, q)
    if _四四開('四四百分漲'):
        句們 = 題文正規.切句(q.strip(), '舊')
        if len(句們) == 3:
            m1 = re.fullmatch("([A-Z][a-z]+'s|His|Her|Their|The) ((?:monthly |weekly |yearly |annual |daily )?(?:bill|rent|salary|price|wage|fee|allowance|cost))(?: is| was) \\$(\\d+(?:\\.\\d+)?)(?: (?:per|a|each) (?:month|week|year|day))?\\.", 句們[0])
            m2 = re.fullmatch('(?:His|Her|Their|The) (.+?) (?:was |has )?(increased|decreased|went up|went down|rose|dropped) by (\\d+|[a-z\\-]+)(?: percent|%)(?: (?:when|after|because) [^.]+)?\\.', 句們[1])
            m3 = re.fullmatch('How much (?:is|was|will be) (?:his|her|their|the) (?:total |new )?(.+?)(?: (?:now|working [a-z ]+|after that|then))?\\?', 句們[2])
            if m1 and m2 and m3 and (m2.group(1) == m1.group(2)) and (m3.group(1) == m1.group(2)):
                P = m2.group(3)
                P = str(_四四字數.get(P, P))
                if P.isdigit():
                    向 = 'increased' if m2.group(2) in ('increased', 'went up', 'rose') else 'decreased'
                    q = f'{m1.group(1)} {m1.group(2)} of ${m1.group(3)} was {向} by {P}%. What is the new {m1.group(2)}?'
    if _四四開('四四原量分數'):
        q = _四四原量(q)
    if _四四開('四四同分'):
        q = re.sub(',? scoring the same (?:for|in) each game\\b', '', q)
    if _四四開('四四被動問'):
        _mp = re.search('\\bHow many ([a-z][a-z ]*?) (?:were|was) [a-z]+ by [A-Z][a-z]+\\?\\s*$', q)
        _物 = _單(_mp.group(1).split()[-1]) if _mp else ''
        if _mp and (not any((not re.search('\\d', EJ.數字詞(s)) and (not re.search("\\bnot\\b|n't\\b", s)) and any((_單(t) == _物 for t in re.findall('[a-z]+', s.lower()))) for s in 題文正規.切句(q.strip(), '舊')[:-1]))):
            q = re.sub('\\bHow many ([a-z][a-z ]*?) (?:were|was) (sold|bought|made|baked|picked|collected|eaten|given away|found|caught|planted|grown|written|read|used) by ([A-Z][a-z]+)\\?\\s*$', lambda m: f"How many {m.group(1)} did {m.group(3)} {_lem(m.group(2).split()[0])}{(' away' if m.group(2).endswith(' away') else '')}?", q)
    if _四四開('四四找還'):
        m = re.match('\\s*([A-Z][a-z]+) was given (?:a )?\\$(\\d+(?:\\.\\d+)?)(?: bill)? by (her|his) (mother|father|mom|dad|parents|aunt|uncle|grandmother|grandfather) to buy [^.\\d]*\\.', q)
        if m:
            mq = re.search(f'How much (?:money|change) should {m.group(1)} (?:return|give back) to {m.group(3)} {m.group(4)}\\?\\s*$', q)
            if mq:
                q = f'{m.group(1)} had ${m.group(2)}.' + q[m.end():mq.start()] + f'How much money does {m.group(1)} have left?'
    if _四四開('四四層架'):
        q = re.sub('\\b(Every|Each) ([a-z]+) is fitted with (\\d+) ([a-z]+)\\b', 'Each \\2 contains \\3 \\4', q)
        q = re.sub('\\b(Each|Every) full ([a-z]+) (contains|holds|has)\\b', '\\1 \\2 \\3', q)
    if _四四開('四四走速'):
        qa = re.sub('\\b(\\d+(?:\\.\\d+)?) ([a-z]+)/(minute|hour)\\b', '\\1 \\2 per \\3', q)
        if not _四五開('四五走速收窄'):
            q = qa
        q2 = re.sub('\\b(?:Then |then )?[A-Z][a-z]+ (?:coaxes|gets|gently coaxes|leads|makes|lets) (?:the|her|his) [a-z]+ (?:to )?walk (\\d+(?:\\.\\d+)?) ([a-z]+) at a rate of (\\d+(?:\\.\\d+)?) \\2 per (minute|hour)\\b', 'Then it walks \\1 \\2 at \\3 \\2 per \\4', qa)
        if q2 != qa:
            q = re.sub('^\\s*[A-Z][a-z]+ (?:is|was) trying to [^.\\d]*\\.\\s*', '', q2)
    if _四四開('四四界限'):
        q = re.sub('\\bno (?:greater|larger|higher|bigger) than (?=\\$?\\d)', 'no more than ', q)
        q = re.sub('\\bmust be no more than (?=\\$?\\d)', 'must be at most ', q)
        q = re.sub('\\bno (?:smaller|less|fewer|lower) than (?=\\$?\\d)', 'at least ', q)
    return q
_四四分母 = {'half': 2, 'halves': 2, 'third': 3, 'quarter': 4, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10}
_四四分子 = {'one': 1, 'a': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5}
_四四原量RE = re.compile('\\b(?:(?P<w>(?:one|a|two|three|four|five) (?:halves|half|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?))|(?P<h>half)|(?P<f>\\d+/\\d+)|(?P<p>\\d+(?:\\.\\d+)?)(?:%| percent)) of (?:her|his|their|its|the) original (?:number|amount)(?: of (?P<x>[a-z]+))?\\b')

def _四四原量(q):

    def _原(m):
        if m.group('w'):
            子, 母 = m.group('w').split()
            fr = Fraction(_四四分子[子], _四四分母[母.rstrip('s') if 母 != 'halves' else 'halves'])
        elif m.group('h'):
            fr = Fraction(1, 2)
        elif m.group('f'):
            a, b = m.group('f').split('/')
            fr = Fraction(int(a), int(b))
        else:
            fr = Fraction(m.group('p')) / 100
        起們 = re.findall('\\b(?:starts with|started with|starts out with|started out with|has|had|have|owns|owned|collected|bought) (\\d+(?:\\.\\d+)?) ([a-z]+)\\b', q)
        if len(起們) != 1 or (m.group('x') and m.group('x') != 起們[0][1]):
            return m.group(0)
        v = Fraction(起們[0][0]) * fr
        if v.denominator != 1 or not 0 < fr <= 1:
            return m.group(0)
        return f'{v} {起們[0][1]}'
    return _四四原量RE.sub(_原, q)

def _四四未知守(q, r):
    if r.get('status') != 'ok' or not _四四開('四四未知守'):
        return r
    if _四四開('四四原量分數') and _四四原量RE.search(_四四原量(q)):
        拒因 = '「原本的量」那句算不出（起點不明或不整除），不能當背景略過'
        return dict(r, status='refuse', value=None, 拒因=拒因, 過程=[*r.get('過程', []), f'沒答：{拒因}（讀英文四四 原量守）'])
    if not re.search('\\b(?:an|some) unknown (?:number|amount|quantity) of\\b', q, re.I):
        return r
    if re.search('\\bunknown\\b', 題文正規.切句(q.strip(), '舊')[-1], re.I):
        return r
    拒因 = '題目明寫起點是未知數（an unknown number of …），不能當 0'
    return dict(r, status='refuse', value=None, 拒因=拒因, 過程=[*r.get('過程', []), f'沒答：{拒因}（讀英文四四 未知守）'])

def _四四幾何說法(q):
    if not re.search('\\b(?:perimeter|area|rectang\\w*|square|triangle|equilateral|fencing)\\b', q, re.I):
        return q
    q = re.sub('\\b(The|the) (perimeter|area|length|width|height) of (?:a|an|the) ((?:[a-z]+ ){0,3}?[a-z]+) (is|was|measures) (?=\\d)', lambda m: f"{m.group(1)} {m.group(3)} {('has' if m.group(4) != 'was' else 'had')} a {m.group(2)} of ", q)
    q = re.sub('\\bis of length (\\d+(?:\\.\\d+)?) ([a-z]+) and perimeter (\\d+(?:\\.\\d+)?) \\2\\b', 'has a length of \\1 \\2 and a perimeter of \\3 \\2', q)
    q = re.sub('\\b(its|the) (height|length|width) measures (?=\\d)', '\\1 \\2 is ', q)
    q = re.sub('^(?:[A-Z][a-z]+\\.? )?[A-Z][a-z]+ used (\\d+(?:\\.\\d+)?) ([a-z]+) of fencing to enclose a rectangular ([a-z]+)\\.', 'The rectangular \\3 has a perimeter of \\1 \\2.', q)
    q = re.sub('\\bA piece of ([a-z]+) was cut so its length was (\\d+(?:\\.\\d+)?) ([a-z]+) by (\\d+(?:\\.\\d+)?) \\3\\.', 'A piece of \\1 measures \\2 \\3 by \\4 \\3.', q)
    if re.search('\\brectang', q):
        q = re.sub('\\bOne side measures (\\d+(?:\\.\\d+)?) ([a-z]+)\\.', 'It is \\1 \\2 long.', q)
    m = re.match('\\s*[A-Z][a-z ]*? used [a-z]+ to form a rectangle\\.\\s*(.*?)How long was the (?:piece of )?[a-z]+\\?\\s*$', q)
    if m:
        q = m.group(1) + 'What is the perimeter of the rectangle?'
    return q
_四五數 = '\\d+(?:\\.\\d+)?'

def _四五長尾族(q):
    try:
        s = EJ.數字詞(q)
    except Exception:
        return None
    s = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', re.sub('\\s+', ' ', s)).strip()
    s = re.sub('\\$ (?=\\d)', '$', s)
    數們 = re.findall(_四五數, s)
    句們 = [x.strip() for x in 題文正規.切句(s, '舊') if x.strip()]
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    問 = 句們[-1]
    本 = ' '.join(句們[:-1])
    擋 = re.compile('\\b(?:more|less|fewer|than|left|remain\\w*|half|twice|times|percent|already|each with|another|other|extra|except|but)\\b|%', re.I)

    def 結(v, 名, *過程):
        return {'status': 'ok', '路由': '英文讀解', 'value': Fraction(v), '推測': False, '拒因': '', '過程': [*過程, f'答：{Fraction(v)}', f'（讀英文四五：{名}）']}

    def 整(a, b):
        a, b = (Fraction(a), Fraction(b))
        return a / b if b and (a / b).denominator == 1 else None
    if _四五開('四五每天平分') and len(數們) == 2 and re.search('\\b(?:per day|each day|a day|daily)\\?$', 問) and (not 擋.search(s)) and (not re.search('\\d', 問)):
        md = re.search(f'\\b({_四五數}) days\\b', 本)
        mt = [m for m in re.finditer(f'(\\$)?({_四五數})(?: ([a-z]+))?', 本) if not (md and m.start(2) == md.start(1))]
        mq = re.match('How (?:many ([a-z]+)|much(?: money)?) (?:did|does|do|will|would|can|could) ', 問)
        if md and len(mt) == 1 and mq:
            m = mt[0]
            X = m.group(3) or ''
            子 = next((x for x in re.split('(?<=[.!?,])\\s+|\\b(?:and|if)\\b', 本) if m.group(0) in x), '')
            錢 = bool(m.group(1)) or X in ('dollars', 'dollar', 'cents')
            對物 = mq.group(1) is None and 錢 or (mq.group(1) and X and (_單(mq.group(1)) == _單(X)))
            if 對物 and (not re.search('\\b(?:per|each|a|every) (?:day|week|hour)\\b|\\bdaily\\b', 子)):
                v = 整(m.group(2), md.group(1))
                if v is not None:
                    return 結(v, '四五每天平分', f"短句：總量＝{m.group(2)} {X or '$'}（{md.group(1)} 天）", f'所求：每天＝{m.group(2)} ÷ {md.group(1)}')
    if _四五開('四五撐幾天') and len(數們) == 2 and re.match('(?:If .*?, )?[Hh]ow many days\\b', 問) and (not 擋.search(s)):
        全 = 本 + ' ' + 問
        mk = re.search(f'\\b({_四五數})(?: ([a-z]+))?(?: [a-z]+){{0,3}}? (?:each|per|a|every) day\\b', 全)
        mt = re.search(f'\\b({_四五數}) ([a-z]+)\\b', 本)
        if mk and mt and (mt.group(1) != mk.group(1)) and (mk.group(2) in (None, 'each', 'per', 'a', 'every') or _單(mk.group(2)) == _單(mt.group(2))) and (not re.search('\\bdays?\\b', mt.group(0))):
            v = 整(mt.group(1), mk.group(1))
            if v is not None:
                return 結(v, '四五撐幾天', f'短句：總量＝{mt.group(1)} {mt.group(2)}', f'短句：每天用 {mk.group(1)}', f'所求：天數＝{mt.group(1)} ÷ {mk.group(1)}')
    if _四五開('四五除了幾個') and len(數們) == 3:
        mk = re.search(f'\\b[Ee]ach ([a-z]+)(?: [a-z]+){{0,4}}? (?:gives you|is worth|costs?|earns? you) (\\$)?({_四五數})(?: ([a-z]+))?', s)
        mt = re.search(f'\\b(?:has|had|have) ({_四五數}) ([a-z]+) total\\b', s)
        mn = re.search(f'\\ball but ({_四五數})(?: ([a-z]+)| of them)?\\b', s)
        if mk and mt and mn and (_單(mt.group(2)) == _單(mk.group(1))) and (not mn.group(2) or _單(mn.group(2)) == _單(mk.group(1))):
            單 = 'dollar' if mk.group(2) else _單(mk.group(4) or '')
            if 單 == 'dollar' and re.search('\\bhow much money\\b', 問, re.I) or (單 and re.search(f'\\bhow many {單}s?\\b', 問, re.I)):
                v = (Fraction(mt.group(1)) - Fraction(mn.group(1))) * Fraction(mk.group(3))
                if v > 0:
                    return 結(v, '四五除了幾個', f'短句：每個 {mk.group(1)} 值 {mk.group(3)}', f'短句：共 {mt.group(1)}，all but {mn.group(1)} → {Fraction(mt.group(1)) - Fraction(mn.group(1))} 個', f'所求：({mt.group(1)} − {mn.group(1)}) × {mk.group(3)}')
    if _四五開('四五一包買幾包') and len(數們) == 2 and (not 擋.search(s)):
        mk = re.search(f'\\b(?:one|each|a) ([a-z]+) costs? (?:\\$({_四五數})|({_四五數}) dollars)\\b', s)
        mt = re.search(f'\\bwith (?:\\$({_四五數})|({_四五數}) dollars)\\b', s)
        mq = re.search('\\bhow many ([a-z]+)\\b', s, re.I)
        if mk and mt and mq and (_單(mq.group(1)) == _單(mk.group(1))):
            v = 整(mt.group(1) or mt.group(2), mk.group(2) or mk.group(3))
            if v is not None:
                return 結(v, '四五一包買幾包', f'短句：每 {mk.group(1)} {mk.group(2) or mk.group(3)} 元', f'所求：{mt.group(1) or mt.group(2)} ÷ {mk.group(2) or mk.group(3)}')
    if _四五開('四五還差錢') and re.fullmatch('How much more money (?:does|do|did|will) ([A-Z][a-z]+|he|she|they) need\\?', 問):
        有 = re.findall(f'\\b(?:has|had|has saved|saved|had saved) \\$({_四五數})(?: so far)?[.,]', 本)
        誰 = 問.split(' does ')[-1].split(' do ')[-1].split()[0] if ' do' in 問 else ''
        買 = [m.group(2) for m in re.finditer(f'(?:^|(?<=[.!?] ))(He|She|They|[A-Z][a-z]+)(?: also)? wants? to buy (?:a|an|the) \\$({_四五數}) [A-Za-z]+(?: [A-Za-z]+)?[.,]', 本) if m.group(1) in ('He', 'She', 'They') or m.group(1) == 誰]
        if len(有) == 1 and 買 and (len(re.findall('\\$' + _四五數, 本)) == 1 + len(買)) and (len(數們) == 1 + len(買)) and (not 擋.search(本)):
            v = sum((Fraction(x) for x in 買)) - Fraction(有[0])
            if v > 0:
                return 結(v, '四五還差錢', f"短句：想買 {' ＋ '.join(買)}", f'短句：有 {有[0]}', f"所求：{' ＋ '.join(買)} − {有[0]}")
    if _四五開('四五地毯差') and len(數們) == 3 and re.search('\\bHow much more ([a-z]+) does (?:he|she|they|[A-Z][a-z]+) need to cover the (?:whole |entire )?(?:floor|room)\\?', 問):
        X = re.search('How much more ([a-z]+)', 問).group(1)
        mr = re.search(f'\\broom is ({_四五數}) ([a-z]+) long and ({_四五數}) \\2 wide\\b', 本)
        mc = re.search(f'\\b(?:already )?has ({_四五數}) square ([a-z]+) of {X}\\b', 本)
        if mr and mc and (_單(mc.group(2)) == _單(mr.group(2))) or (mr and mc and ({mc.group(2), mr.group(2)} <= {'feet', 'foot'})):
            v = Fraction(mr.group(1)) * Fraction(mr.group(3)) - Fraction(mc.group(1))
            if v > 0:
                return 結(v, '四五地毯差', f'短句：房間面積＝{mr.group(1)} × {mr.group(3)}', f'短句：已有 {mc.group(1)}', f'所求：{mr.group(1)}×{mr.group(3)} − {mc.group(1)}')
    if _四五開('四五路程速率') and len(數們) == 2 and re.fullmatch('How fast did ([A-Z][a-z]+|he|she) (?:go|travel|walk|run|drive|ride|sprint|stroll)\\?', 問):
        md = re.search(f'\\bIt is ({_四五數}) (miles|kilometers|km|meters|feet) from\\b', 本)
        mh = re.search(f'\\bIt took [A-Z][a-z]+ ({_四五數}) (hours|minutes) to get there\\b', 本)
        if md and mh:
            v = Fraction(md.group(1)) / Fraction(mh.group(1))
            return 結(v, '四五路程速率', f'短句：路程 {md.group(1)} {md.group(2)}', f'短句：時間 {mh.group(1)} {mh.group(2)}', f'所求：速率＝{md.group(1)} ÷ {mh.group(1)}')
    if _四五開('四五多出來') and len(數們) == 3:
        m = re.search(f'\\bordered ({_四五數}) ([a-z]+) ([a-z]+) and ({_四五數}) ([a-z]+) \\3\\b.*?\\bif only ({_四五數}) students wanted (?:fruit|one|an? \\3)\\b.*?\\bhow many extra\\b', s, re.I)
        if m:
            v = Fraction(m.group(1)) + Fraction(m.group(4)) - Fraction(m.group(6))
            if v >= 0:
                return 結(v, '四五多出來', f'短句：訂 {m.group(1)} ＋ {m.group(4)} {m.group(3)}', f'短句：每人一個，{m.group(6)} 人要', f'所求：{m.group(1)} ＋ {m.group(4)} − {m.group(6)}')
    if _四五開('四五兩段收入') and len(re.findall(_四五數, 本)) == 4:
        m = re.search(f'\\bmade ({_四五數}) dollars in the first ({_四五數}) days and ({_四五數}) dollars in the (?:remaining|next|last) ({_四五數}) days\\.', 本)
        if m and len(句們) == 2:
            if re.fullmatch('How much (?:money )?did (?:they|it) make in all\\?|How much (?:money )?did (?:they|it) make altogether\\?', 問):
                return 結(Fraction(m.group(1)) + Fraction(m.group(3)), '四五兩段收入', f'短句：前段 {m.group(1)}、後段 {m.group(3)}', f'所求：{m.group(1)} ＋ {m.group(3)}')
            mq = re.fullmatch('How much did they make per day in the (first|remaining|next|last) \\d+ days(?: at the carnival)?\\?', 問)
            if mq:
                a, n = (m.group(1), m.group(2)) if mq.group(1) == 'first' else (m.group(3), m.group(4))
                if f' {n} days' in 問:
                    v = Fraction(a) / Fraction(n)
                    return 結(v, '四五兩段收入', f'短句：該段 {a} 元、{n} 天', f'所求：{a} ÷ {n}')
    if _四五開('四五切塊反推') and len(數們) == 2:
        m = re.search(f'\\b[A-Z][a-z]+ had some ([A-Za-z]+)\\. (?:He|She) (?:cut|chopped|sliced) each ([A-Za-z]+) into ({_四五數}) (?:pieces|slices)\\. If in total ([A-Z][a-z]+) made ({_四五數}) \\2 (?:pieces|slices), then how many ([A-Za-z]+) did \\4 have\\?$', s)
        if m and _單(m.group(1).lower()) == _單(m.group(2).lower()) == _單(m.group(6).lower()):
            v = Fraction(m.group(5)) / Fraction(m.group(3))
            return 結(v, '四五切塊反推', f'短句：每個 {m.group(2)} 切 {m.group(3)} 塊', f'短句：共 {m.group(5)} 塊', f'所求：{m.group(5)} ÷ {m.group(3)}')
    return None
_四六數 = '\\d+(?:\\.\\d+)?'
_四六器 = '(?:box|basket|bag|drawer|jar|bin|envelope|chest|case|folder|album|crate|tin|bucket)'
_四六人 = '(?:[A-Z][a-z]+|[Hh]e|[Ss]he)'

def _四六開(名):
    return os.environ.get('英文讀解_四六無') != '1' and 開(名)
_四六鐘 = '(\\d{1,2}):(\\d{2}) ?([ap])\\.m\\.'

def _四六鐘點帳(q):
    if not re.search(_四六鐘, q):
        return None
    t = EJ.數字詞(re.sub('\\s+', ' ', q.strip()))
    句們 = [x.strip() for x in 題文正規.切句(t, '舊前瞻大寫') if x.strip()]
    if len(句們) < 3 or not 句們[-1].endswith('?'):
        return None
    N = _四六數

    def 分(h, m, ap):
        h = int(h) % 12 + (12 if ap == 'p' else 0)
        return h * 60 + int(m)
    起, 主, 物, 事, 界 = (None, None, None, [], {})
    for 句 in 句們[:-1]:
        if (m := re.fullmatch(f'At the start of the day, ([A-Z][a-z]+) had ({N}) ([a-z]+)\\.', 句)):
            if 起 is not None:
                return None
            主, 起, 物 = (m.group(1), Fraction(m.group(2)), _單(m.group(3)))
        elif (m := re.fullmatch(f'(?:Earlier, a|A)t {_四六鐘}, (she|he|[A-Z][a-z]+) (gave|sold|used|lost|got|received|bought) (?:([A-Z][a-z]+) )?({N}) ([a-z]+)(?: (?:to|from) ([A-Z][a-z]+))?\\.', 句)):
            if m.group(4)[0].isupper() and m.group(4) != 主 or _單(m.group(8)) != 物:
                return None
            號 = -1 if m.group(5) in ('gave', 'sold', 'used', 'lost') else 1
            事.append((分(m.group(1), m.group(2), m.group(3)), 號 * Fraction(m.group(7)), m.group(6) or m.group(9), m.group(5)))
        elif (m := re.fullmatch(f"(?:Her|His|[A-Z][a-z]+'s) ([a-z]+ )?(shift|class|break|lesson|meeting|practice) began at {_四六鐘}", 句)):
            界[(m.group(1) or '') + m.group(2)] = 分(m.group(3), m.group(4), m.group(5))
        else:
            return None
    if 起 is None or not 事:
        return None
    問 = 句們[-1]
    步 = [f'短句：日初 {主} 有 {起} {物}'] + [f"短句：{a // 60:02d}:{a % 60:02d} {('＋' if v > 0 else '−')}{abs(v)}（{w}；鐘點整個是時間）" for a, v, _, w in sorted(事)]
    if (m := re.fullmatch(f'How many ([a-z]+) did {主} have at the start of the day\\?', 問)):
        if _單(m.group(1)) == 物:
            return _四六結(起, '四六鐘點帳', *步, '所求：日初＝起點')
    if (m := re.fullmatch(f'How many ([a-z]+) did {主} have when (?:her|his) ([a-z]+ )?(shift|class|break|lesson|meeting|practice) began\\?', 問)):
        k = (m.group(2) or '') + m.group(3)
        if _單(m.group(1)) != 物 or k not in 界 or any((a == 界[k] for a, _, _, _ in 事)):
            return None
        v = 起 + sum((d for a, d, _, _ in 事 if a < 界[k]))
        return _四六結(v, '四六鐘點帳', *步, f'所求：{k} 開始（{界[k] // 60:02d}:{界[k] % 60:02d}）那一刻的帳＝起點＋之前的事件＝{v}')
    if (m := re.fullmatch(f'How many ([a-z]+) did {主} have immediately (before|after) (?:giving ([a-z]+ )?to|she gave|he gave) ([A-Z][a-z]+)(?: [a-z]+)?\\?', 問)):
        對 = [e for e in 事 if e[2] == m.group(4)]
        if _單(m.group(1)) != 物 or len(對) != 1:
            return None
        a0 = 對[0][0]
        v = 起 + sum((d for a, d, _, _ in 事 if (a < a0 if m.group(2) == 'before' else a <= a0)))
        return _四六結(v, '四六鐘點帳', *步, f"所求：給 {m.group(4)} 那一筆{('之前' if m.group(2) == 'before' else '之後')}＝{v}")
    return None

def _四六上位(w, x):
    if w == x:
        return True
    try:
        xs = set(_WN.synsets(x, 'n'))
        return any((s in xs or xs & set(s.closure(lambda t: t.hypernyms())) for s in _WN.synsets(w, 'n')))
    except Exception:
        return False

def _四六方向合(敘, 問):
    mq = re.search('\\b(more|fewer|less)\\b.*?\\b(?:does|did|do|will|can|could)\\s+([A-Z][a-z]+)\\b.*?\\bthan\\s+([A-Z][a-z]+)\\b', 問)
    if not mq or mq.group(2) == mq.group(3):
        return True
    敘 = EJ.數字詞(敘)

    def 數(名):
        ms = re.findall(f'\\b{名}\\b((?:(?![A-Z][a-z]+\\b)[^.!?\\d])*?)(\\d+(?:\\.\\d+)?)', 敘)
        return Fraction(ms[0][1]) if len(ms) == 1 else None
    a, b = (數(mq.group(2)), 數(mq.group(3)))
    if a is None or b is None or a == b:
        return True
    return (a > b) == (mq.group(1) == 'more')

def _四六結(v, 名, *過程):
    v = Fraction(v)
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [*過程, f'答：{v}', f'（讀英文四六：{名}）']}

def _四六句(q):
    s = EJ.數字詞(q)
    s = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', re.sub('\\s+', ' ', s)).strip()
    s = re.sub('\\$ (?=\\d)', '$', s)
    return (s, [x.strip() for x in 題文正規.切句(s, '舊') if x.strip()])

def _四六族(q):
    if os.environ.get('英文讀解_四六無') == '1':
        return None
    for f, 名 in ((_四六容器帳, '四六容器帳'), (_四六等差, '四六等差'), (_四六減半, '四六減半'), (_四六每份, '四六每份'), (_四六長尾族, None)):
        if 名 is None or _四六開(名):
            try:
                r = f(q)
            except (ValueError, ZeroDivisionError, KeyError, IndexError, TypeError, AttributeError):
                r = None
            if r:
                return r
    return None

def _四七開(名):
    return os.environ.get('英文讀解_四七無') != '1' and 開(名)

def _四七結(v, 名, *過程):
    v = Fraction(v)
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [*過程, f'答：{v}', f'（讀英文四七：{名}）']}

def _四七族安全(q):
    try:
        return _四七族(q)
    except (ValueError, ZeroDivisionError, KeyError, IndexError, TypeError, AttributeError):
        return None
_四七時 = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year'}

def _四七族(q):
    if os.environ.get('英文讀解_四七無') == '1':
        return None
    s, 句們 = _四六句(q)
    if len(句們) < 2 or (not 句們[-1].endswith('?') and (not re.search('\\b[Hh]ow (?:many|much|long)\\b[^.]*\\?$', s))):
        return None
    if '/' in s or '%' in s:
        return None
    N = _四六數
    全數 = re.findall(N, s)
    問 = 句們[-1]
    陳 = ' '.join(句們[:-1])
    mi = re.match('(?:[Ii]f|[Ww]hen) (.*?), ((?:about |approximately |roughly )?[Hh]ow\\b.*\\?)$', 問)
    if mi:
        陳, 問 = (陳 + ' ' + mi.group(1) + '.', mi.group(2))
    if re.search(f'\\d', 問):
        return None
    if _四七開('四七約略除') and len(全數) == 2 and ('$' not in s) and re.match('(?:[Aa]bout|[Aa]pproximately|[Rr]oughly) how many\\b', 問) and (not re.search('\\b(?:more|less|fewer|than|left|remain\\w*|times|twice|half|altogether|in all)\\b', 問)):
        t1, t2 = (Fraction(x) for x in 全數)
        mz = re.match('\\w+ how many ([a-z\\-]+)\\b', 問)
        Zq = _單(mz.group(1)) if mz else None
        mk = re.search(f'\\b({N})(?: [a-z]+)?(?: (?:in|on|for))? (?:each|per|every) ([a-z\\-]+)\\b', 陳)
        ms = re.search('\\bhow many ([a-z\\-]+) (?:should|would|does|did|will|can|could) each ([a-z\\-]+) (?:get|receive|have)\\b', 問)
        if mk and Zq and (_單(mk.group(2)) == Zq) and (not ms):
            K = Fraction(mk.group(1))
            T = t1 if K == t2 and mk.group(1) == 全數[1] else t2 if mk.group(1) == 全數[0] else None
            if T is not None and T > K > 0:
                v = (T / K + Fraction(1, 2)) // 1
                return _四七結(v, '四七約略除', f'短句：共 {T}', f'短句：每 {mk.group(2)} {K}', f'所求：約 {T}÷{K}＝{float(T / K):.3g} → 四捨五入 {v}')
        if ms:
            X, Z = (_單(ms.group(1)), _單(ms.group(2)))
            mT = [m for m in re.finditer(f'\\b({N}) ([a-z\\-]+)\\b', 陳) if _單(m.group(2)) == X]
            mN = [m for m in re.finditer(f'\\b({N}) ([a-z\\-]+)\\b', 陳) if _單(m.group(2)) == Z]
            if len(mT) == 1 and len(mN) == 1 and (X != Z):
                T, K = (Fraction(mT[0].group(1)), Fraction(mN[0].group(1)))
                if T > K > 0:
                    v = (T / K + Fraction(1, 2)) // 1
                    return _四七結(v, '四七約略除', f'短句：共 {T} {X}', f'短句：{K} 個 {Z}', f'所求：每 {Z} 約 {T}÷{K}＝{float(T / K):.3g} → 四捨五入 {v}')
    if _四七開('四七同率比例') and len(全數) == 3 and re.search('\\b(?:this|the) same rate\\b', s) and ('$' not in s):
        首 = 句們[0]
        對 = [(Fraction(m.group(1)), _單(m.group(2))) for m in re.finditer(f'\\b({N}) ([a-z]+)\\b', 首)]
        if len(對) == 2 and 對[0][1] != 對[1][1]:
            新 = [(Fraction(m.group(1)), _單(m.group(2))) for m in re.finditer(f'\\b({N}) ([a-z]+)\\b', s[len(首):])]
            if len(新) == 1:
                c, u = 新[0]
                配 = [i for i in (0, 1) if 對[i][1] == u]
                if len(配) == 1 and 對[配[0]][0] > 0:
                    i = 配[0]
                    a, ua = 對[i]
                    b, ub = 對[1 - i]
                    if re.match(f'[Hh]ow many {ub}s?\\b', 問) or (ub in _四七時 and re.match('[Hh]ow long\\b', 問)) or (re.match(f'[Hh]ow many [a-z]+s?\\b', 問) and _單(re.match('[Hh]ow many ([a-z]+)', 問).group(1)) == ub):
                        v = b * c / a
                        return _四七結(v, '四七同率比例', f'短句：{a} {ua} 對 {b} {ub}', f'短句：同率，{c} {ua}', f'所求：{b}×{c}÷{a}＝{v} {ub}')
    if _四七開('四七平均每段') and len(全數) == 2 and re.search('\\bthe same (?:number|amount) of\\b', s):
        mq = re.match('[Hh]ow many ([a-z]+) (?:did|does|do|will|would|should) (?:he|she|they|[A-Z][a-z]+) [a-z]+ (?:(?:every|each|per|a) ([a-z]+)|in each ([a-z]+))\\?$', 問)
        if mq:
            X, Z = (_單(mq.group(1)), _單(mq.group(2) or mq.group(3)))
            mT = [m for m in re.finditer(f'\\b({N}) ([a-z]+)\\b', 陳) if _單(m.group(2)) == X]
            mN = [m for m in re.finditer(f'\\b({N}) ([a-z]+)\\b', 陳) if _單(m.group(2)) == Z]
            if len(mT) == 1 and len(mN) == 1 and (X != Z) and re.search(f'\\bthe same (?:number|amount) of {mq.group(1)}\\b', s):
                T, K = (Fraction(mT[0].group(1)), Fraction(mN[0].group(1)))
                if K > 0 and (T / K).denominator == 1:
                    return _四七結(T / K, '四七平均每段', f'短句：共 {T} {X}', f'短句：{K} 個 {Z}，每個一樣多', f'所求：{T}÷{K}＝{T / K}')
    if _四七開('四七起終差') and len(全數) == 2:
        m1 = re.search(f'\\b(?:is|was) ({N}) ([a-z]+) (long|tall|high)\\b', 陳)
        m2 = re.search(f'\\b[Nn]ow\\b[^.]*?\\b(?:is|was) ({N}) ([a-z]+) (long|tall|high)\\b', 陳)
        if m1 and m2 and (m1.start() < m2.start()) and (m1.group(2) == m2.group(2)) and (m1.group(3) == m2.group(3)) and re.match("[Hh]ow much (?:[A-Za-z' ]+? )?(?:got |was |did (?:he|she|they|[A-Z][a-z]+) )?(?:cut off|cut|use|used|lose|lost|trim|trimmed|burn|burned|sharpen)\\?", 問):
            a, b = (Fraction(m1.group(1)), Fraction(m2.group(1)))
            if a > b:
                return _四七結(a - b, '四七起終差', f'短句：起 {a} {m1.group(2)}', f'短句：現在 {b} {m2.group(2)}', f'所求：少了 {a}−{b}＝{a - b}')
    if _四七開('四七列舉剩') and 3 <= len(全數) <= 4:
        首 = 句們[0]
        項 = [(Fraction(m.group(1)), m.group(2)) for m in re.finditer(f'\\b({N}) ((?:[a-z]+ ){{0,2}}?[a-z]+?)(?=,| and |\\.| in | at | on |$)', 首)]
        mr = re.search(f'\\b(?:picked|sold|bought|ate|lost|gave away|got rid of|were bought|are bought|were sold|are sold) ({N})(?: ([a-z ]+?))?(?:\\.|,| from| of them|$)', 陳[len(首):] if 陳.startswith(首) else 陳)
        mr = mr or re.search(f'\\b({N}) ([a-z ]+?) (?:are|were) (?:bought|sold|picked|eaten|taken|removed)\\b', 陳[len(首):] if 陳.startswith(首) else 陳)
        mq = re.match('[Hh]ow many ([a-z ]+?) (?:are|were|does (?:he|she|it|they) have|do they have|did (?:he|she|they) have|is) left\\?$', 問)
        if len(項) == len(全數) - 1 >= 2 and mr and mq:
            頭們 = {_單(x.split()[-1]) for _, x in 項}
            問頭 = {_單(w) for w in re.split(' and |, ', mq.group(1))}
            問頭 = {_單(x.split()[-1]) for x in 問頭}
            拿頭 = _單(mr.group(2).split()[-1]) if mr.group(2) else None
            if 問頭 == 頭們 and (拿頭 is None or 拿頭 in 頭們):
                總 = sum((n for n, _ in 項))
                k = Fraction(mr.group(1))
                if 拿頭 and len(頭們) > 1:
                    if k > sum((n for n, x in 項 if _單(x.split()[-1]) == 拿頭)):
                        return None
                if 0 < k <= 總:
                    return _四七結(總 - k, '四七列舉剩', '短句：起點 ' + '＋'.join((f'{n} {x}' for n, x in 項)) + f'＝{總}', f'短句：拿走 {k}', f'所求：剩 {總}−{k}＝{總 - k}')
    if _四七開('四七想再買') and len(全數) == 2:
        m1 = re.search(f'\\b([A-Z][a-z]+) (?:has|had) (?:an? [a-z ]+ with )?({N}) ([a-z]+)\\.', s)
        m2 = re.search(f'\\b(?:[Hh]e|[Ss]he|[A-Z][a-z]+) wants? to (?:buy|get|add) ({N}) more ([a-z]+)\\.', s)
        mq = re.match('How many ([a-z]+) would ([A-Z][a-z]+|he|she) have(?: then| in all| altogether)?\\?$', 問)
        if m1 and m2 and mq and (_單(m1.group(3)) == _單(m2.group(2)) == _單(mq.group(1))) and (mq.group(2) in (m1.group(1), 'he', 'she')) and (not re.search(f'\\b[A-Z][a-z]+\\b', s[m1.end():m2.start()].replace('She', '').replace('He', ''))):
            a, b = (Fraction(m1.group(2)), Fraction(m2.group(1)))
            return _四七結(a + b, '四七想再買', f'短句：{m1.group(1)} 有 {a} {m1.group(3)}', f'短句：想再買 {b}', f'所求：買了之後 {a}＋{b}＝{a + b}')
    if _四七開('四七全給') and len(全數) == 2:
        有 = re.findall(f'\\b([A-Z][a-z]+) has ({N}) ([a-z]+)\\.', s)
        mg = re.search('\\b([A-Z][a-z]+) gives all of (?:his|her|their) ([a-z]+) to ([A-Z][a-z]+)\\b', s)
        mq = re.match('how many ([a-z]+) will ([A-Z][a-z]+) have\\?$', 問, re.I)
        if len(有) == 2 and mg and mq and ({有[0][0], 有[1][0]} == {mg.group(1), mg.group(3)}) and (mq.group(2) == mg.group(3)) and (len({_單(有[0][2]), _單(有[1][2]), _單(mg.group(2)), _單(mq.group(1))}) == 1):
            v = Fraction(有[0][1]) + Fraction(有[1][1])
            return _四七結(v, '四七全給', f'短句：{有[0][0]} {有[0][1]}、{有[1][0]} {有[1][1]}', f'短句：{mg.group(1)} 全部給 {mg.group(3)}', f'所求：{mg.group(3)} 有 {v}')
    if _四七開('四七賣得均價') and len(全數) == 2:
        m = re.search(f'\\b(?:made|earned|got|collected) \\$({N}) (?:by|from) selling ({N}) ([a-z\\-]+)\\b', s)
        mq = re.match('(?:What is|What was|How much is|How much was) the (?:cost|price) of each ([a-z\\-]+)\\?$', 問)
        if m and mq and (_單(m.group(3)) == _單(mq.group(1))):
            T, n = (Fraction(m.group(1)), Fraction(m.group(2)))
            if n > 0:
                return _四七結(T / n, '四七賣得均價', f'短句：賣 {n} {m.group(3)} 得 {T}', f'所求：每件 {T}÷{n}＝{T / n}')
    if _四七開('四七找零') and len(全數) == 2:
        mc = re.search(f'\\b(?:would|will|did|does) cost ({N}) (cents|dollars)\\b', s)
        mp = re.search(f'\\bgave (?:the [a-z]+ |them |her |him )?({N}) (cents|dollars)\\b', s)
        mq = re.match('How much change did (?:[A-Z][a-z]+ ?){1,2} (?:get|receive)(?: back)?\\?$', 問)
        if mc and mp and mq and (mc.group(2) == mp.group(2)):
            a, b = (Fraction(mc.group(1)), Fraction(mp.group(1)))
            if b > a:
                return _四七結(b - a, '四七找零', f'短句：價 {a} {mc.group(2)}', f'短句：付 {b}', f'所求：找零 {b}−{a}＝{b - a}')
    if _四七開('四七次數合計') and 2 <= len(全數) <= 4:
        次 = re.findall(f'\\b({N}) times\\b(?! (?:as|more|less|than|the|bigger|larger|longer))', 陳)
        mq = re.match('How many times did (?:[A-Z][a-z]+|he|she) (?:play|go to the [a-z]+|visit [a-z ]+)(?: all together| altogether| in all| in total)?\\?$', 問)
        if mq and len(次) == len(全數) and (not re.search('\\b(?:each|every|per|more|than|twice|half|left)\\b', s)):
            if 'play' in 問 and (not re.search('\\bwon\\b', s)):
                return None
            v = sum((Fraction(x) for x in 次))
            return _四七結(v, '四七次數合計', '短句：' + '、'.join((f'{x} 次' for x in 次)), f'所求：共 {v} 次')
    return None

def _四六容器帳(q):
    s, 句們 = _四六句(q)
    if len(句們) < 3 or not 句們[-1].endswith('?') or (not re.search(f'\\b{_四六器}\\b', s)):
        return None
    帳, 知, 人們, 批 = ({}, set(), [], [None])
    物 = [None]
    前 = {'主': None, '收': None}
    過程 = []
    N = _四六數

    def 物對(w):
        x = _單(w)
        if 物[0] is None:
            物[0] = x
        if x != 物[0]:
            raise ValueError
        return x

    def 人(w, 指批=False):
        if w.lower() in ('he', 'she', 'him', 'her', 'his'):
            女 = w.lower() in ('she', 'her')
            候 = [p for p in 人們 if not (女 and p.lower() in _男名) and (not (not 女 and p.lower() in _女名))]
            if len(候) == 1:
                return 候[0]
            if 指批 and 批[0] and (批[0][0] in 候):
                return 批[0][0]
            raise ValueError
        if w not in 人們:
            人們.append(w)
        return w

    def 加(p, 位, 源, n):
        帳[p, 位, 源] = 帳.get((p, 位, 源), 0) + n
        if 帳[p, 位, 源] < 0:
            raise ValueError

    def 外源(p, 源=None):
        if 源 is not None:
            return 源
        們 = {ss for (pp, 位, ss), v in 帳.items() if pp == p and 位 == '外' and (v > 0)}
        if len(們) != 1:
            raise ValueError
        return next(iter(們))

    def 器(片, 主):
        m = re.fullmatch(f'(?:the|a) ({_四六器})', 片)
        if m:
            return '器:the'
        m = re.fullmatch(f"(his|her|[A-Z][a-z]+'s) ({_四六器})", 片)
        if not m:
            raise ValueError
        return '器:' + (主 if m.group(1) in ('his', 'her') else 人(m.group(1)[:-2]))

    def 放(p, n, 位, 源):
        加(p, '外', 源, -n)
        加(p, 位, 源, n)
    for 句 in 句們[:-1]:
        句 = 句.rstrip('.!')
        子們 = re.split(' and (?=(?:he|she|they) )', 句)
        for c in 子們:
            c = c[0].upper() + c[1:]
            m = None
            if (m := re.fullmatch(f'({_四六人}) (?:has|had|owns) ({N}) ([a-z]+)', c)):
                p = 人(m.group(1))
                物對(m.group(3))
                if (p, '外', '舊') in 帳 or p in 知:
                    raise ValueError
                加(p, '外', '舊', Fraction(m.group(2)))
                知.add(p)
                過程.append(f'短句：{p} 有 {m.group(2)} {物[0]}')
            elif (m := re.fullmatch(f'({_四六人}) (?:has|had) ({N}) ([a-z]+) outside (?:a|the) ({_四六器})', c)):
                p = 人(m.group(1))
                物對(m.group(3))
                if p in 知:
                    raise ValueError
                加(p, '外', '舊', Fraction(m.group(2)))
                知.add(p)
                過程.append(f'短句：{p} 在 {m.group(4)} 外有 {m.group(2)}')
            elif (m := (re.fullmatch(f'({_四六人}) (?:has|had) ({N}) ([a-z]+), ({N}) in (?:a|the) ({_四六器}) and the rest outside (?:it|the \\5)', c) or re.fullmatch(f"Of ([A-Z][a-z]+)'s ({N}) ([a-z]+), ({N}) are in (?:a|the) ({_四六器}) and the rest are outside (?:it|the \\5)", c))):
                p = 人(m.group(1))
                物對(m.group(3))
                T, K = (Fraction(m.group(2)), Fraction(m.group(4)))
                if K > T:
                    raise ValueError
                if p in 知:
                    if sum((v for (pp, _, _), v in 帳.items() if pp == p)) != T or 帳.get((p, '外', '舊')) != T:
                        raise ValueError
                    帳[p, '外', '舊'] = T - K
                else:
                    加(p, '外', '舊', T - K)
                    知.add(p)
                加(p, '器:the', '舊', K)
                過程.append(f'短句：{p} 共 {T}，{K} 在 {m.group(5)} 裡、{T - K} 在外')
            elif (m := re.fullmatch(f"({N}) of ([A-Z][a-z]+)'s ([a-z]+) are in (?:a|the) ({_四六器})", c)):
                p = 人(m.group(2))
                物對(m.group(3))
                if p not in 知:
                    raise ValueError
                放(p, Fraction(m.group(1)), '器:the', '舊')
                過程.append(f'短句：{p} 的 {物[0]} 裡有 {m.group(1)} 個在 {m.group(4)}（子集，總量不變）')
            elif (m := re.fullmatch(f"(?:A|The) ({_四六器}) contains ({N}) of ([A-Z][a-z]+)'s ({N}) ([a-z]+)", c)):
                p = 人(m.group(3))
                物對(m.group(5))
                T, K = (Fraction(m.group(4)), Fraction(m.group(2)))
                if p in 知 or K > T:
                    raise ValueError
                加(p, '外', '舊', T - K)
                加(p, '器:the', '舊', K)
                知.add(p)
                過程.append(f'短句：{p} 共 {T}，{K} 在 {m.group(1)} 裡（子集）')
            elif (m := re.fullmatch(f'The ({_四六器}) contains ({N}) more ([a-z]+) belonging to ([A-Z][a-z]+)', c)):
                p = 人(m.group(4))
                物對(m.group(3))
                if p not in 知:
                    raise ValueError
                加(p, '器:the', '舊', Fraction(m.group(2)))
                過程.append(f'短句：{m.group(1)} 裡另有 {p} 的 {m.group(2)}（more＝另外一批）')
            elif (m := (re.fullmatch(f'({_四六人}) gives ([A-Z][a-z]+) ({N}) (?:more )?([a-z]+)', c) or re.fullmatch(f'({_四六人}) gives ({N}) (?:more )?([a-z]+) to ([A-Z][a-z]+)', c))):
                if m.group(2)[0].isdigit():
                    g, r, n, x = (m.group(1), m.group(4), m.group(2), m.group(3))
                else:
                    g, r, n, x = (m.group(1), m.group(2), m.group(3), m.group(4))
                g = 人(g)
                r = 人(r)
                物對(x)
                n = Fraction(n)
                if g == r:
                    raise ValueError
                if g in 知:
                    加(g, '外', 外源(g), -n)
                加(r, '外', '自:' + g, n)
                批[0] = (r, '自:' + g, n)
                前.update(主=g, 收=r)
                過程.append(f'短句：{g} 給 {r} {n}（{r} 收到的這一批另記）')
                continue
            elif (m := (re.fullmatch(f'({_四六人}) moves ({N}) of the ([a-z]+) outside the ({_四六器}) into (?:it|the \\4)', c) or re.fullmatch(f'({_四六人}) moves ({N}) of (?:her|his) outside ([a-z]+) into the ({_四六器})', c) or re.fullmatch(f'({_四六人}) takes ({N}) of (?:her|his) ([a-z]+) from outside the ({_四六器}) and puts those same \\2 \\3 into the \\4', c))):
                p = 人(m.group(1))
                物對(m.group(3))
                放(p, Fraction(m.group(2)), '器:the', 外源(p))
                過程.append(f'短句：{p} 把外面的 {m.group(2)} 放進 {m.group(4)}（同一人內移位置，總量不變）')
            elif (m := re.fullmatch(f'({_四六人}) puts ({N}) of (?:her|his) old ([a-z]+) from outside the ({_四六器}) into the \\4', c)):
                p = 人(m.group(1))
                物對(m.group(3))
                放(p, Fraction(m.group(2)), '器:the', '舊')
                過程.append(f'短句：{p} 把原有（舊）的 {m.group(2)} 放進 {m.group(4)}')
            elif (m := re.fullmatch(f"({_四六人}) puts (?:(?:those|these|the same) ({N}) ([a-z]+)|the (?:same )?({N}) ([a-z]+) (?:that )?(?:([A-Z][a-z]+) gave (?:her|him)|(?:he|she) received)|them) into ((?:the|a|his|her|[A-Z][a-z]+'s) {_四六器})", c)):
                if not 批[0]:
                    raise ValueError
                p = 人(m.group(1), 指批=True)
                r, 源, n = 批[0]
                k = Fraction(m.group(2) or m.group(4) or n)
                if p != r or k != n or (m.group(6) and '自:' + m.group(6) != 源):
                    raise ValueError
                if m.group(3) or m.group(5):
                    物對(m.group(3) or m.group(5))
                放(p, k, 器(m.group(7), p), 源)
                過程.append(f'短句：{p} 把收到的那一批 {k}（{源}）放進 {m.group(7)}（同一批，不重加）')
            elif (m := re.fullmatch(f'({_四六人}) keeps all ({N}) of the ([a-z]+) ([A-Z][a-z]+) gave (?:her|him) outside the ({_四六器})', c)):
                p = 人(m.group(1))
                物對(m.group(3))
                if 帳.get((p, '外', '自:' + m.group(4))) != Fraction(m.group(2)):
                    raise ValueError
                過程.append(f'短句：核對 {m.group(4)} 給的 {m.group(2)} 都還在外面')
            else:
                return None
            前.update(主=m.group(1) if m.group(1)[0].isupper() and (not m.group(1)[0].isdigit()) else 前['主'], 收=None)
    if not 物[0]:
        return None
    問 = 句們[-1]
    X = '([a-z]+)'
    if (m := re.fullmatch(f"How many {X} are (?:now )?in (the|his|her|[A-Z][a-z]+'s) ({_四六器})(?: now)?\\?", 問)):
        物對(m.group(1))
        if m.group(2) in ('his', 'her'):
            return None
        位 = 器(f'{m.group(2)} {m.group(3)}', None)
        if not any((k[1] == 位 for k in 帳)):
            return None
        v = sum((v for (p, 位0, s0), v in 帳.items() if 位0 == 位))
        return _四六結(v, '四六容器帳', *過程, f'所求：{m.group(2)} {m.group(3)} 裡全部＝{v}')
    if (m := re.fullmatch(f'How many {X} (?:does|do) ([A-Z][a-z]+|he|she) have(?: in total| now| altogether| in all)?\\?', 問)):
        物對(m.group(1))
        p = 人(m.group(2))
        if p not in 知:
            return None
        v = sum((v for (pp, _, _), v in 帳.items() if pp == p))
        return _四六結(v, '四六容器帳', *過程, f'所求：{p} 全部（箱內＋箱外，放進箱子不改總量）＝{v}')
    if (m := re.fullmatch(f'How many {X} do ([A-Z][a-z]+) and ([A-Z][a-z]+) have(?: in total| now| altogether| in all)?\\?', 問)):
        物對(m.group(1))
        a, b = (人(m.group(2)), 人(m.group(3)))
        if a == b or a not in 知 or b not in 知:
            return None
        v = sum((v for (pp, _, _), v in 帳.items() if pp in (a, b)))
        return _四六結(v, '四六容器帳', *過程, f'所求：{a}＋{b} 全部＝{v}（兩人間移轉、放箱都不改合計）')
    if (m := re.fullmatch(f'How many of the {X} ([A-Z][a-z]+) gave ([A-Z][a-z]+) are (?:now )?in the ({_四六器})(?: now)?\\?', 問)):
        物對(m.group(1))
        源, p = ('自:' + m.group(2), m.group(3))
        if not any((k[0] == p and k[2] == 源 for k in 帳)):
            return None
        v = 帳.get((p, '器:the', 源), 0)
        return _四六結(v, '四六容器帳', *過程, f'所求：{m.group(2)} 給 {p} 的那一批在 {m.group(4)} 裡＝{v}')
    return None

def _四六等差(q):
    s, 句們 = _四六句(q)
    if len(句們) < 3:
        return None
    問, 陳 = (句們[-1], ' '.join(句們[:-1]))
    N = _四六數
    m1 = re.search(f'\\bThe first ([a-z]+)(?: of (?:a|an|the|her|his) [a-z]+(?: [a-z]+)?)? (?:has|had|contains|contained) ({N}) ([a-z]+)\\.', 陳)
    if m1:
        U, A, X = (m1.group(1), m1.group(2), m1.group(3))
    else:
        m1 = re.search(f'\\bfound ({N}) ([a-z]+) on the first ([a-z]+)\\b', 陳)
        if not m1:
            return None
        A, X, U = (m1.group(1), m1.group(2), m1.group(3))
    Us = U + 's'
    角色 = [A]
    範 = None
    md = re.search(f'\\bEach of the next ({N}) {Us} has ({N}) more {X} than the previous {U}\\b', 陳)
    if md:
        範, D = (Fraction(md.group(1)) + 1, md.group(2))
        角色 += [md.group(1), D]
    else:
        md = re.search(f'\\b[Ee]ach {U} after the first(?:, within those {N} {Us},)? has ({N}) more {X} than the (?:previous|preceding) {U}(?: immediately before it)?\\b', 陳) or re.search(f'\\bthe number of {X} on each {U} increased by ({N}) after every {U}\\b', 陳)
        if not md:
            return None
        D = md.group(1)
        角色.append(D)
    範們 = re.findall(f'\\b(?:the first|those) ({N}) {Us}\\b', 陳)
    for r in 範們:
        if 範 is not None and Fraction(r) != 範:
            return None
        範 = Fraction(r)
    角色 += 範們
    A, D = (Fraction(A), Fraction(D))
    if (m := re.fullmatch(f'How many {X} (?:are|were) on {U} ({N})\\?', 問)):
        K = Fraction(m.group(1))
        值, 式 = (A + (K - 1) * D, f'{A}＋({K}−1)×{D}')
        角色.append(m.group(1))
    elif (m := re.fullmatch(f'How many more {X} (?:are|were) on {U} ({N}) than on {U} ({N})\\?', 問)):
        K, J = (Fraction(m.group(1)), Fraction(m.group(2)))
        if K <= J:
            return None
        值, 式 = ((K - J) * D, f'({K}−{J})×{D}')
        角色 += [m.group(1), m.group(2)]
    elif (m := re.fullmatch(f'How many {X} (?:are|were) (?:on|in) the first ({N}) {Us}\\?', 問)):
        K = Fraction(m.group(1))
        值, 式 = (K * A + D * K * (K - 1) / 2, f'{K}×{A}＋{D}×{K}×({K}−1)÷2')
        角色.append(m.group(1))
    else:
        return None
    if K.denominator != 1 or K < 1 or (範 is not None and K > 範):
        return None
    if sorted(re.findall(N, s)) != sorted(角色):
        return None
    return _四六結(值, '四六等差', f'短句：第 1 {U} {A} {X}', f'短句：之後每 {U} 比前一 {U} 多 {D}' + (f'（範圍 {範} {Us}）' if 範 else ''), f'所求：{式}')

def _四六減半(q):
    s, 句們 = _四六句(q)
    if len(句們) < 3 or len(re.findall(_四六數, s)) not in (1, 2):
        return None
    問, 陳 = (句們[-1], ' '.join(句們[:-1]))
    N = _四六數
    動 = '(?:drinks|eats|uses|consumes|reads|spends|burns|smokes|watches)'
    mr = re.search(f'\\b(?:Right now, |Currently, |currently |now )?(?:[a-z]+ )?{動} ({N}) ([a-z]+)(?: of ([a-z]+))? (?:per|a|each|every|this) (week|day|month|year)\\b', 陳)
    if not mr:
        return None
    if not re.search('\\b(?:per|a|each|every) (?:week|day|month|year)\\b', mr.group(0)) and (not re.search('\\b[Nn]ext \\w+ (?:he|she|it|they|[A-Z][a-z]+) will\\b', 陳)):
        return None
    R, X, W = (Fraction(mr.group(1)), mr.group(2), mr.group(4))
    物 = f'(?:{X}|{mr.group(3)})' if mr.group(3) else X
    規 = re.search(f'\\bhalf as (?:many|much) {物}(?: per {W})? as (?:in|on) the preceding {W}\\b', 陳) or re.search(f'\\bcuts the number of {X} (?:he|she|it|they) [a-z]+ in half each {W}\\b', s) or re.search(f'\\b[Nn]ext {W} (?:he|she|it|they|[A-Z][a-z]+) will [a-z]+ half as many {X} as this {W}\\b', 陳)
    if not 規:
        return None
    if re.fullmatch(f'How many {X} will (?:he|she|it|they|[A-Z][a-z]+) [a-z]+ next {W}\\?', 問):
        return _四六結(R / 2, '四六減半', f'短句：現在每 {W} {R} {X}', f'短句：下一 {W} 減半', f'所求：{R}÷2')
    W形 = {'week': 'weekly', 'day': 'daily', 'month': 'monthly', 'year': 'yearly'}[W]
    mq = re.fullmatch(f'After how many {W形} reductions will (?:he|she|it|they|[A-Z][a-z]+|its consumption) (?:[a-z]+ )?(first be at most|be at most|be|[a-z]+) ({N})(?: [a-z]+)? {X} per {W}\\?', 問) or re.fullmatch(f'(?:If [^,]+, )?[Hh]ow many {W}s will it take (?:him|her|it|them) to (?:only )?([a-z]+) ({N}) {X} per {W}\\?', 問)
    if not mq:
        mq = re.fullmatch(f'After how many {W形} reductions will its consumption (first be at most) ({N}) [a-z]+ per {W}\\?', 問)
        if not mq:
            return None
    T = Fraction(mq.group(2))
    至多 = 'at most' in mq.group(1)
    t, r = (0, R)
    while (r > T if 至多 else r > T) and t < 60:
        r, t = (r / 2, t + 1)
    if t >= 60 or (not 至多 and r != T) or T <= 0:
        return None
    return _四六結(t, '四六減半', f'短句：現在每 {W} {R}', f'短句：每 {W} 變前一 {W} 的一半', f'所求：{R}' + '÷2' * t + f"＝{r}{('（第一次 ≤ ' + str(T) + '）' if 至多 else '')} → {t} 次")
_四六人群 = {'grandchildren': 'grandchild', 'grandkids': 'grandchild', 'children': 'child', 'kids': 'child', 'friends': 'friend', 'students': 'student', 'nieces': 'niece', 'nephews': 'nephew', 'cousins': 'cousin', 'sons': 'son', 'daughters': 'daughter'}

def _四六每份(q):
    s, 句們 = _四六句(q)
    if len(句們) < 3:
        return None
    s2 = re.sub(' and (puts|gives) ', '. She \\1 ', s)
    句們 = [x.strip() for x in 題文正規.切句(s2, '舊') if x.strip()]
    問, 陳 = (句們[-1], ' '.join(句們[:-1]))
    N = _四六數
    mg = re.search(f"\\b([A-Z][a-z]+) has ({N}) ({'|'.join(_四六人群)})\\.", 陳)
    if not mg:
        return None
    G, g = (mg.group(3), _四六人群[mg.group(3)])
    gs = '|'.join((x for k, v in _四六人群.items() if v == g for x in (k, k[:-1]))) + '|' + g
    mk = re.search(f'\\bbuys ({N}) ([a-z]+) (?:a|every|each|per) year for each (?:of (?:her|his) )?(?:{gs})\\b', 陳) or re.search(f'\\bbuys each (?:{gs}) ({N}) ([a-z]+) (?:a|every|each|per) year\\b', 陳)
    if not mk:
        return None
    n, k, X = (Fraction(mg.group(2)), Fraction(mk.group(1)), mk.group(2))
    Xs = _單(X)
    角色 = [mg.group(2), mk.group(1)]
    mm = re.search(f'\\bputs \\$({N}) in(?:to)? (?:each|every) (?:of (?:those|the) )?([a-z]+)\\b', 陳)
    mc = re.search(f'\\bEach ([a-z]+) costs \\$({N})\\b', 陳)
    if mm and _單(mm.group(2)) != Xs or (mc and _單(mc.group(1)) != Xs):
        return None
    張 = n * k
    步 = [f'短句：{mg.group(1)} 有 {n} 個 {g}', f'短句：每個 {g} 每年 {k} {X} → 每年 {n}×{k}＝{張} {X}']
    年 = '(?:each|a|every|per) year'
    if re.fullmatch(f'How many {X} does (?:she|he|[A-Z][a-z]+) buy {年}\\?', 問) and (not mm) and (not mc):
        v = 張
    elif mm and (not mc) and re.fullmatch(f'How much (?:money )?does (?:she|he|[A-Z][a-z]+) give(?: away)?(?: to (?:her |his )?(?:{gs}))?(?: in the {X})? {年}\\?', 問):
        v = 張 * Fraction(mm.group(1))
        角色.append(mm.group(1))
        步.append(f'所求：{張}×{mm.group(1)}')
    elif mm and mc and re.fullmatch(f'How much money does (?:she|he|[A-Z][a-z]+) spend in total on the {X} and the money (?:she|he) gives away {年}\\?', 問):
        v = 張 * (Fraction(mc.group(2)) + Fraction(mm.group(1)))
        角色 += [mm.group(1), mc.group(2)]
        步.append(f'所求：{張}×({mc.group(2)}＋{mm.group(1)})')
    else:
        return None
    if sorted(re.findall(N, s)) != sorted(角色):
        return None
    return _四六結(v, '四六每份', *步)
_四六可數禁 = re.compile('\\$|\\bcents?\\b|\\bdollars?\\b|%|\\b(?:left|remain\\w*|more|less|fewer|than|extra|over|rest|times|half|twice|per|minutes?|hours?|pounds?|grams?|kilograms?|liters?|gallons?|cups?|feet|inches|meters?|miles?|long|about|approximately)\\b')

def _四七可數物(X):
    try:
        from 常識 import 集合 as _S
        if _S.屬性(_頭(_物(X)), '可分').get('值') != '否':
            return False
    except Exception:
        return False
    try:
        from 吸收讀題.可分數量 import _可分詞
        if _可分詞(X):
            return False
    except Exception:
        pass
    return not re.search('\\b(?:water|juice|milk|soda|oil|sand|soup|tea|coffee|paint|gas|fuel)\\b', X)

def _四六長尾族(q):
    s, 句們 = _四六句(q)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    問, 陳 = (句們[-1], ' '.join(句們[:-1]))
    N = _四六數
    數們 = re.findall(N, s)
    if os.environ.get('英文讀解_四六平分捨去') != '0' and _四六開('四六平分捨去') and (len(數們) == 2) and re.search('\\b(?:equal|equally|evenly)\\b', s) and (not _四六可數禁.search(s)) and (not re.search('\\b[Ee]ach\\b', 陳)) and ('/' not in s):
        mq = re.search('\\b[Hh]ow many ([a-z]+)\\b.*?\\beach (?:of the )?([a-z\\-]+)\\b', 問)
        if mq:
            X, Z = (_單(mq.group(1)), _單(mq.group(2)))
            T = [m for m in re.finditer(f'\\b({N}) ([a-z\\-]+)\\b', 陳) if _單(m.group(2)) == X]
            G = [m for m in re.finditer(f'\\b({N}) (?:equal |large |small )?([a-z\\-]+)\\b', 陳) if _單(m.group(2)) == Z]
            if len(T) == 1 and len(G) == 1 and (T[0].start() != G[0].start()):
                t, g = (Fraction(T[0].group(1)), Fraction(G[0].group(1)))
                if t.denominator == g.denominator == 1 and 0 < g < t and (X != Z):
                    v = t // g
                    餘 = t - v * g
                    if 餘 and (not _四七可數物(X)):
                        return None
                    return _四六結(v, '四六平分捨去', f'短句：{t} 個 {X}', f'短句：平分成 {g} 份（{Z}）', f'所求：每 {Z} ＝ ⌊{t}÷{g}⌋＝{v}' + (f'【捨去餘數】餘 {餘}（不可分的可數物，分不完就捨去）' if 餘 else ''))
    if _四六開('四六需要進位') and len(數們) == 2 and (not re.search('\\$|%|\\bleft\\b|\\bmore\\b|\\bthan\\b', s)):
        mk = re.search(f'\\b(?:[Ee]ach|[Aa]|[Oo]ne) ([a-z\\-]+) can (?:take|hold|transport|carry|seat|fit|wash) ({N}) ([a-z]+)(?: of ([a-z]+))?(?: per [a-z]+)?\\.', 陳)
        if not mk and _四七開('四七進位兩字名'):
            mk = re.search(f'\\b(?:[Ee]ach|[Aa]|[Oo]ne) [a-z]+ ([a-z\\-]+) can (?:take|hold|transport|carry|seat|fit|wash) ({N}) ([a-z]+)(?: of ([a-z]+))?(?: per [a-z]+)?\\.', 陳)
        mq = re.search('\\b[Hh]ow many ([a-z\\-]+) (?:are needed|are required|will be needed|should be rented|do they need|would they need|will they need|are needed to [a-z ]+)\\?$', 問)
        if not mq and _四七開('四七進位兩字名'):
            mq = re.search('\\b[Hh]ow many [a-z]+ ([a-z\\-]+) (?:are needed|are required|will be needed|should be rented|do they need|would they need|will they need)\\?$', 問)
        if mk and mq and (_單(mq.group(1).split('-')[-1]) == _單(mk.group(1).split('-')[-1])):
            U = mk.group(3)
            mt = [m for m in re.finditer(f'\\b({N}) {U}\\b', s) if m.group(1) != mk.group(2) or s.count(mk.group(2)) == 2]
            mt = [m for m in mt if m.start() != mk.start(2)]
            if not mt and U in ('passengers', 'people', 'persons', 'riders') and _四七開('四七進位乘客'):
                mt = [m for m in re.finditer(f'\\b({N}) ([a-z]+)\\b', s) if m.start() != mk.start(2) and _是下位(_單(m.group(2)), 'person')]
            if len(mt) == 1:
                t, k = (Fraction(mt[0].group(1)), Fraction(mk.group(2)))
                if k > 0 and t > 0:
                    v = -(-t // k)
                    return _四六結(v, '四六需要進位', f'短句：每 {mk.group(1)} 可裝 {k} {U}', f'短句：共 {t} {U}', f'所求：⌈{t}÷{k}⌉＝{v}（不夠的也要一台）')
    if _四六開('四六裝箱') and len(數們) == 2:
        mt = re.search(f'\\bsold ({N}) boxes(?: of [A-Za-z\\-]+)?\\b', s)
        mq = re.search(f'\\b[Hh]ow many cases of ({N}) boxes (?:does|do|did|will) [A-Z][a-z]+ (?:need to deliver|pick ?up|pickup)(?: from the cookie mom)?\\?$', 問)
        if mt and mq:
            t, k = (Fraction(mt.group(1)), Fraction(mq.group(1)))
            if k > 0 and (t / k).denominator == 1:
                return _四六結(t / k, '四六裝箱', f'短句：賣 {t} 盒', f'所求：每箱 {k} 盒 → {t}÷{k}')
    m = re.search(f'\\b(?:If )?([A-Z][a-z]+) earns \\$({N}) every week during the ({N}) weeks of (?:a )?harvest(?: season)?\\.', s)
    if _四六開('四六週薪季') and m:
        A, W = (Fraction(m.group(2)), Fraction(m.group(3)))
        rest = s[m.end():]
        mo = re.search(f'\\bHe also earns \\$({N}) per week for working overtime\\. If he works overtime every week\\.', rest)
        mr = re.search(f'\\bIf he has to pay \\$({N}) rent every week\\.', rest)
        mx = re.search(f'\\bIf he has to pay \\$({N}) tax\\.', rest)
        有 = [x for x in (mo, mr, mx) if x]
        if len(數們) == 2 + len(有) + (1 if re.search(f'works for {N} harvest seasons', 問) else 0) and len(有) <= 1:
            步 = [f'短句：每週 {A}、共 {W} 週']
            if not 有 and (mk := re.fullmatch(f'How much money will he earn if he works for ({N}) harvest seasons\\?', 問)):
                return _四六結(A * W * Fraction(mk.group(1)), '四六週薪季', *步, f'所求：{A}×{W}×{mk.group(1)}')
            if mo and re.fullmatch('How much money does he earn during (?:the )?harvest season\\?', 問):
                return _四六結((A + Fraction(mo.group(1))) * W, '四六週薪季', *步, f'短句：加班每週 {mo.group(1)}（每週都加班）', f'所求：({A}＋{mo.group(1)})×{W}')
            if mr and re.fullmatch('How much money does he pay as rent during (?:the )?harvest season\\?', 問):
                return _四六結(Fraction(mr.group(1)) * W, '四六週薪季', *步, f'短句：每週房租 {mr.group(1)}', f'所求：房租 {mr.group(1)}×{W}【未用：週薪 {A} 是收入，問的是房租支出】')
            if mx and re.fullmatch('How much money will (?:he )?have at the end of (?:the )?harvest season\\?', 問):
                return _四六結(A * W - Fraction(mx.group(1)), '四六週薪季', *步, f'短句：繳稅 {mx.group(1)}', f'所求：{A}×{W}−{mx.group(1)}')
    if _四六開('四六兩人各帶') and len(數們) == 4:
        m = re.fullmatch(f'([A-Z][a-z]+) brought ({N}) ([a-z]+) and ({N}) ([a-z]+) while ([A-Z][a-z]+) brought ({N}) \\3 and ({N}) \\5(?: to the [a-z]+)?\\.', 陳)
        mq = re.fullmatch('How many ([a-z]+) did ([A-Z][a-z]+) and ([A-Z][a-z]+) (?:have|bring)(?: (?:in|to) the [a-z]+)?(?: in all| altogether| in total)?\\?', 問)
        if m and mq and ({mq.group(2), mq.group(3)} == {m.group(1), m.group(6)}) and (m.group(1) != m.group(6)) and (mq.group(1) in (m.group(3), m.group(5))):
            a, b = (m.group(2), m.group(7)) if mq.group(1) == m.group(3) else (m.group(4), m.group(8))
            return _四六結(Fraction(a) + Fraction(b), '四六兩人各帶', f'短句：{m.group(1)} 帶 {a}、{m.group(6)} 帶 {b} {mq.group(1)}', f'所求：{a}＋{b}【未用：另一物 {(m.group(3) if mq.group(1) == m.group(5) else m.group(5))} 不是問的物】')
    if _四六開('四六顏色挑加') and len(句們) == 2:
        m = re.fullmatch(f'({N}) ([a-z]+) ([a-z]+), ({N}) ([a-z]+) \\3 and ({N}) ([a-z]+) \\3 are in the ([a-z]+)\\.', 陳)
        mq = re.fullmatch('How many ([a-z]+) and ([a-z]+) ([a-z]+) are in the ([a-z]+)\\?', 問)
        if m and mq and (mq.group(3) == m.group(3)) and (mq.group(4) == m.group(8)):
            色 = {m.group(2): m.group(1), m.group(5): m.group(4), m.group(7): m.group(6)}
            if len(色) == 3 and mq.group(1) in 色 and (mq.group(2) in 色) and (mq.group(1) != mq.group(2)):
                a, b = (色[mq.group(1)], 色[mq.group(2)])
                return _四六結(Fraction(a) + Fraction(b), '四六顏色挑加', f'短句：{mq.group(1)} {a}、{mq.group(2)} {b}', f'所求：{a}＋{b}（第三色不問）')
    if _四六開('四六每人帶') and len(數們) == 2:
        m = re.search(f'\\blets each ([a-z]+) (?:take|bring|carry|check) ({N}) (?:pieces of |bags of )?([a-z]+)\\.', 陳)
        mq = re.fullmatch(f'If there (?:were|are|will be) ({N}) ([a-z]+)(?: [a-z]+)?, how many ([a-z]+) (?:could|can|will|would) they (?:take|bring|carry|check)\\?', 問)
        if m and mq and _四六上位(_單(m.group(1)), _單(mq.group(2))) and _四六上位(_單(mq.group(3)), _單(m.group(3))):
            v = Fraction(m.group(2)) * Fraction(mq.group(1))
            return _四六結(v, '四六每人帶', f'短句：每個 {m.group(1)} 可帶 {m.group(2)} {m.group(3)}', f'短句：{mq.group(1)} {mq.group(2)}（{mq.group(2)}⊇{m.group(1)}；{mq.group(3)}⊆{m.group(3)}，WordNet 上位）', f'所求：{m.group(2)}×{mq.group(1)}')
    if _四六開('四六列舉時段') and len(數們) == 3:
        m = re.search(f'\\b([A-Z][a-z]+|He|She) (served|poured) ({N}) of a ([a-z]+) of ([a-z]+) during the first ([a-z]+), ({N}) of a \\4 during the second, and ({N}) of a \\4 during the third\\.', 陳)
        mq = re.fullmatch('How many ([a-z]+) of ([a-z]+) did ([A-Z][a-z]+|he|she) (serve|pour) in all\\?', 問)
        if m and mq and (_單(mq.group(1)) == m.group(4)) and (mq.group(2) == m.group(5)):
            主 = m.group(1) if m.group(1)[0].isupper() and m.group(1) not in ('He', 'She') else None
            名們 = set(re.findall('\\b([A-Z][a-z]+) (?:staffed|served|poured|worked|ran)\\b', 陳))
            if (主 is None or 主 == mq.group(3)) and 名們 <= {mq.group(3)} and (len(名們) == 1):
                v = Fraction(m.group(3)) + Fraction(m.group(7)) + Fraction(m.group(8))
                return _四六結(v, '四六列舉時段', f'短句：{m.group(2)} 第一段 {m.group(3)}、第二段 {m.group(7)}、第三段 {m.group(8)} {m.group(4)} of {m.group(5)}', f'短句：問句 {mq.group(4)}＝{m.group(2)}（同人 {mq.group(3)}、同物 {m.group(4)} of {m.group(5)}，倒出／供應同一事件）', f'所求：{m.group(3)}＋{m.group(7)}＋{m.group(8)}')
    if _四六開('四六鐘點帳'):
        r = _四六鐘點帳(q)
        if r:
            return r
    if _四六開('四六指定段') and 2 <= len(數們) <= 4:
        mq = re.fullmatch('How many ([a-z]+) did ([A-Z][a-z]+|he|she) ([a-z]+) in the (first|second|third|fourth|last) ([a-z]+)\\?', 問)
        if mq:
            段 = list(re.finditer(f'\\b({N}) ([a-z]+) in the (first|second|third|fourth|last) ([a-z]+)\\b', 陳))
            主們 = set(re.findall('\\b([A-Z][a-z]+) (?:scored|got|earned|made|won|sold|read|ran|collected)\\b', 陳))
            if len(段) == len(數們) and all((m.group(2) == mq.group(1) and m.group(4) == mq.group(5) for m in 段)) and (len({m.group(3) for m in 段}) == len(段)) and (主們 <= {mq.group(2)}) and re.search(f'\\b{mq.group(3)}(?:d|ed)?\\b|\\b{_lem(mq.group(3))}', 陳):
                選 = [m for m in 段 if m.group(3) == mq.group(4)]
                if len(選) == 1 and len(主們) == 1:
                    return _四六結(選[0].group(1), '四六指定段', '短句：' + '；'.join((f'the {m.group(3)} {m.group(4)} {m.group(1)}' for m in 段)), f"所求：只問 the {mq.group(4)} {mq.group(5)} → {選[0].group(1)}【未用：其他段 {'、'.join((m.group(1) for m in 段 if m is not 選[0]))} 不是問的段】")
    if _四六開('四六上下午') and len(數們) == 4:
        m = re.fullmatch(f'([A-Z][a-z]+) received ({N}) ([a-z]+) and sent ({N}) ([a-z]+) in the morning\\. He then received ({N}) \\3 and sent ({N}) \\5 in the afternoon\\.', 陳)
        mq = re.fullmatch('How many ([a-z]+) did ([A-Z][a-z]+) (receive|send) in the day\\?', 問)
        if m and mq and (mq.group(2) == m.group(1)) and (m.group(3) != m.group(5)):
            if mq.group(3) == 'receive' and mq.group(1) == m.group(3):
                a, b = (m.group(2), m.group(6))
            elif mq.group(3) == 'send' and mq.group(1) == m.group(5):
                a, b = (m.group(4), m.group(7))
            else:
                return None
            return _四六結(Fraction(a) + Fraction(b), '四六上下午', f'短句：上午 {a}、下午 {b}（{mq.group(3)} {mq.group(1)}）', f'所求：{a}＋{b}')
    return None
_四五改中 = []
_五三同義中 = []
_五四問句中 = []
_五五上位中 = []
_五六合乘中 = []
_五七後備中 = []
_五八背景中 = []
_五九每份中 = []
_六一均分中 = []
_A1七七中 = []
_六二摘取中 = []
_六二群中 = []
_六三中 = []

def _派送(模組, q):
    if _請求.取('零件派送', '1') == '0':
        return True
    f = getattr(模組, '適用', None)
    if f is None:
        return True
    try:
        return bool(f(q))
    except Exception:
        return True

def _最外層解():
    f, k = (sys._getframe(1), 0)
    while f is not None:
        if f.f_code is 解.__code__:
            k += 1
        f = f.f_back
    return k <= 1
_四五ing = {'jogging': 'jogged', 'walking': 'walked', 'running': 'ran', 'swimming': 'swam', 'skipping': 'skipped', 'biking': 'biked', 'cycling': 'cycled', 'hiking': 'hiked', 'skating': 'skated', 'rowing': 'rowed', 'strolling': 'strolled', 'sprinting': 'sprinted'}

def _四五改寫(q):
    q0 = q
    物質 = re.findall('\\b\\d+(?:\\.\\d+)? ([a-z]+) of ([a-z]+)\\b', q)
    單們 = {u for u, _ in 物質}
    物們 = {x for _, x in 物質 if x not in ('the', 'it', 'them', 'his', 'her', 'their')}
    if len(物們) == 1 and len(單們) == 1:
        X, U = (next(iter(物們)), next(iter(單們)))
        q = re.sub(f', but ([a-z]+) (ate|used|drank|spilled|lost|sold) (\\d+(?:\\.\\d+)?) {U} of (?:it|the {X})\\.', lambda m: f'. {m.group(1).capitalize()} {m.group(2)} {m.group(3)} {U} of {X}.', q)
        q = re.sub(f'\\b(ate|used|drank|spilled|lost|sold) (\\d+(?:\\.\\d+)?) {U} of (?:it|the {X})\\b', f'\\1 \\2 {U} of {X}', q)
        q = re.sub(f'How much {X} (?:is left|remains|is remaining)\\s*\\?$', f'How many {U} of {X} are left?', q)
        q = re.sub(' for (?:a|the) [a-z]+ party\\b', '', q)
    m = re.search('\\b([A-Z][a-z]+) ([a-z]+ed) (\\d+(?:\\.\\d+)? [a-z]+) and then took a break by ([a-z]+ing) (\\d+(?:\\.\\d+)? [a-z]+) ?\\.', q)
    if m and m.group(4) in _四五ing:
        q = q[:m.start()] + f'{m.group(1)} {m.group(2)} {m.group(3)}. {m.group(1)} {_四五ing[m.group(4)]} {m.group(5)}.' + q[m.end():]
    q = re.sub('^A ship is filled with (\\d+ [a-z]+ of [a-z]+) ?\\.', 'A ship has \\1.', q)
    q = re.sub('\\bIt stops in (?:the )?[A-Z][a-z]+ ?, where sailors load (\\d+ [a-z]+ of [a-z]+) onboard ?\\.', 'Sailors load \\1 onto the ship.', q)
    return q if q != q0 else q0

def _四四結果(v, 名, *過程):
    return {'status': 'ok', '路由': '英文讀解', 'value': Fraction(v), '推測': False, '拒因': '', '過程': [*過程, f'答：{Fraction(v)}', f'（讀英文四四：{名}）']}

def _四四長尾族(q):
    句們 = 題文正規.切句(q.strip(), '舊')
    問 = 句們[-1] if 句們 else ''
    陳 = ' '.join(句們[:-1])
    if _四四開('四四分組大小'):
        mq = re.fullmatch('How big is each group(?: of ([a-z]+))?\\?', 問)
        if mq:
            組們 = re.findall("\\b(?:[Tt]he )?([a-z]+)(?: in [A-Z][a-z]+'s collection)? (?:are|is|were) organized into (\\d+) groups\\b(?! of size)", 陳)
            X = mq.group(1) or (組們[0][0] if len(組們) == 1 else None)
            G = [g for x, g in 組們 if x == X]
            A = re.findall(f'(?<![\\d.])(\\d+) {X}\\b', 陳) if X else []
            if X and len(G) == 1 and (len(A) == 1) and (int(G[0]) > 0) and (int(A[0]) % int(G[0]) == 0):
                return _四四結果(int(A[0]) // int(G[0]), '分組大小', f'短句：{X} 共 {A[0]}，分成 {G[0]} 組', f'所求：每組＝{A[0]}÷{G[0]}')
        mq = re.fullmatch('How many ([a-z]+) does (?:he|she|[A-Z][a-z]+) have(?: in (?:his|her) collection)?\\?', 問)
        if mq:
            m = re.search(f'\\b(?:the )?{mq.group(1)} (?:are|is) organized into (\\d+) groups of size (\\d+)\\b', 陳)
            if m and len(re.findall('\\d+', 陳)) == 2:
                return _四四結果(int(m.group(1)) * int(m.group(2)), '分組大小', f'短句：{m.group(1)} 組、每組 {m.group(2)}', f'所求：{m.group(1)}×{m.group(2)}')
    if _四四開('四四合重'):
        mT = re.search('\\b(?:If )?[Tt]ogether (?:they collected [a-z]+ that weighed|their ([a-z]+) weighed) (\\d+(?:\\.\\d+)?) pounds\\b', 陳)
        mq = re.fullmatch("How much did (his dad's|her mom's|[A-Za-z][a-z]+'s|his|her) ([a-z]+) weigh(?: now)?\\?", 問)
        if mT and mq:
            T = Fraction(mT.group(2))
            事 = re.findall("\\bOn the way back [A-Z][a-z]+(?: ?'s? dad)? (lost|found) (\\d+(?:\\.\\d+)?) (?:more )?pounds of [a-z]+\\.", 陳)
            知 = re.findall("\\b([A-Z][a-z]+(?: ?'s? dad)?'s|His dad's|Her mom's) [a-z]+ (?:now )?weighed (\\d+(?:\\.\\d+)?) pounds\\b", 陳)
            數 = re.findall('\\d+(?:\\.\\d+)?', 陳)
            if len(知) == 1 and len(數) == 2 + len(事) and (len(事) <= 1):
                誰知 = 知[0][0].lower().replace(' ', '')
                誰問 = mq.group(1).lower().replace(' ', '')
                知是爸 = 'dad' in 誰知 or 'mom' in 誰知
                問是爸 = 'dad' in 誰問 or 'mom' in 誰問
                if 知是爸 != 問是爸:
                    總 = T + sum((Fraction(n) if v == 'found' else -Fraction(n) for v, n in 事))
                    v = 總 - Fraction(知[0][1])
                    if v >= 0:
                        return _四四結果(v, '合重', f'短句：合計 {T}' + ''.join((f'；{v0} {n}' for v0, n in 事)) + f' → 現在合計 {總}', f'短句：{知[0][0]} {知[0][1]}', f'所求：另一人＝{總}−{知[0][1]}')
    if _四四開('四四滿車') and re.fullmatch('How many seats are (?:there )?(?:in|on) each (?:school )?bus\\?', 問) and re.search('\\bIf all (?:the )?(?:school )?buses are full\\.', 陳):
        mB = re.findall('\\b(\\d+) school buses\\b', 陳)
        mS = re.findall('\\b(?:a total of )?(\\d+) students\\b', 陳)
        if len(mB) == 1 and len(mS) == 1 and (int(mB[0]) > 0) and (int(mS[0]) % int(mB[0]) == 0) and (len(re.findall('\\d+', 陳)) == 2 + len(re.findall('\\b\\d+ classrooms\\b', 陳))):
            return _四四結果(int(mS[0]) // int(mB[0]), '滿車', f'短句：學生 {mS[0]}、校車 {mB[0]}（全坐滿）', f'所求：每車座位＝{mS[0]}÷{mB[0]}')
    if _四四開('四四方磚'):
        m = re.fullmatch("Each side of a square ((?:[a-z]+ ){0,2}[a-z]+) is (\\d+(?:\\.\\d+)?) ([a-z]+) long\\. What is the (?:\\1|[a-z]+)'s area\\?", q.strip())
        if m:
            s = Fraction(m.group(2))
            return _四四結果(s * s, '方磚', f'短句：正方形邊長 {s} {m.group(3)}', f'所求：面積＝{s}×{s}')
    return None

def _四四界限問(q):
    if not _四四開('四四界限問'):
        return None
    句們 = 題文正規.切句(q.strip(), '舊')
    if len(句們) != 2:
        return None
    m = re.fullmatch('The (?:number of ([a-z]+) in (?:a|an|each|every|one) ([a-z]+)|([a-z]+) size) must be (at most|at least) (\\d+(?:\\.\\d+)?)\\.', 句們[0])
    mq = re.fullmatch('What is the (maximum|largest|greatest|highest|minimum|smallest|least|lowest) (?:allowed|possible|permitted) (?:number of ([a-z]+) in (?:a|an|each|every|one) ([a-z]+)|([a-z]+) size)\\?', 句們[1])
    if not m or not mq:
        return None
    大 = mq.group(1) in ('maximum', 'largest', 'greatest', 'highest')
    if 大 != (m.group(4) == 'at most'):
        return None
    X, Y = (m.group(1), m.group(2)) if m.group(1) else (None, m.group(3))
    qX, qY = (mq.group(2), mq.group(3)) if mq.group(2) else (None, mq.group(4))
    if qY != Y or (qX is not None and qX != X):
        return None
    v = Fraction(m.group(5))
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f'短句：界限 {m.group(4)} {v}（{X or Y}／{Y}）', f'所求：{mq.group(1)} 允許＝界限 {v}', f'答：{v}', '（讀英文四四：界限問）']}

def _四二乾淨(r2):
    if r2.get('status') != 'ok' or r2.get('推測') or r2.get('value') is None or (r2['value'] < 0):
        return False
    程 = [str(x) for x in r2.get('過程', ())]
    if any(('主答欄晉升' in x or '【未用' in x or '【推測】' in x for x in 程)):
        return False
    樣 = [x for x in 程 if x.endswith('樣板）')]
    return not 樣 or 樣 == ['（使用者規則一：陳述十三族·十三正規重讀 樣板）']

def _規則族(函式, q):
    r = 函式(q)
    if r and _規事.啟用():
        _規事.記(函式.__name__, 函式, {'題': q}, {'英文讀解結果': str(r['value']) if r.get('value') is not None else None, '拒因': str(r.get('拒因', ''))})
    return r

def _規則守門(函式, q, r):
    if not _規事.啟用():
        return 函式(q, r)
    前狀態, 答 = (r.get('status'), r.get('value'))
    新 = 函式(q, r)
    if 前狀態 == 'ok' and 新.get('status') != 'ok':
        _規事.記(函式.__module__, 函式, {'答': str(答)}, {'英文讀解結果': None, '拒因': str(新.get('拒因', ''))}, ('英文讀解結果',))
    return 新
_格修中 = []

def _格式修復讀(q):
    import 英文讀解_格式修復 as _格修
    import 英文讀解_代指段 as _代
    q2, 修們 = _格修.修(q) if _格修.開() else (q, [])
    報 = _格修.通報行(修們)
    if _代.量綱開():
        try:
            q3, 綁, 綁報 = _代.量綱代指(q2)
        except Exception:
            q3, 綁, 綁報 = (q2, [], [])
        報 += 綁報
        修們 += [(b['句'], b['改寫成'], '量綱代指') for b in 綁 if b.get('改寫成')]
        q2 = q3
    if _代.趟數開():
        try:
            q3, 趟報 = _代.距離趟數(q2)
        except Exception:
            q3, 趟報 = (q2, [])
        if q3 != q2:
            報 += 趟報
            修們.append((q2[-120:], q3[-120:], '距離趟數'))
            q2 = q3
    if q2 == q:
        return None
    _格修中.append(1)
    try:
        r = _解主(q2)
        讀通 = r.get('status') == 'ok'
        if not 讀通:
            r = _解主(q)
    finally:
        _格修中.pop()
    _格修.記帳(q, 修們, 讀通, r.get('value') if 讀通 else None)
    尾 = [] if 讀通 else ['（格式修復：修後讀不通，照原題讀）']
    return dict(r, 通報=list(r.get('通報') or []) + 報 + 尾)
_引擎層 = []
_補物中 = []

def _剩無源47(q):
    if os.environ.get('讀英文四七剩餘', '1') == '0':
        return False
    句們 = 題文正規.切句(q.strip(), '舊')
    if len(句們) < 2:
        return False
    身 = ' '.join(句們[:-1])
    m = re.search("(?i)\\b(?:shares?|shared|divides?|divided|splits?|distributes?|distributed|gives? out|gave out|hands? out|handed out|packs?|packed|puts?)\\s+(?:all\\s+)?(?:the rest|the remaining|the remainder|what is left|what's left|the leftover)\\b", 身)
    if not m:
        return False
    import 思考迴圈_流水 as _流
    前 = 身[:m.start()]
    if re.search('(?i)\\b' + _流._出 + '\\b|\\b(?:half|third|quarter|fourth|percent)\\b|%|\\d+/\\d+', 前):
        return False
    if os.environ.get('讀英文四七剩餘_概念表', '1') != '0':
        try:
            import 概念詞 as _概詞
            if re.search('(?i)\\b' + _概詞.正規('移轉·失') + '\\b', 前):
                return False
        except Exception:
            pass
    return True
_題備忘 = {}

def 題備忘清():
    _題備忘.clear()
    _題代[0] += 1

def 解(q):
    if not _引擎層 or os.environ.get('英文讀解_題備忘') == '0':
        return _解總(q)
    try:
        鍵 = (q, len(_補物中), tuple(sys.argv), repr(sorted(_請求._選項.get().items())), tuple(sorted(os.environ.items())))
        hash(鍵)
    except Exception:
        return _解總(q)
    import copy
    舊 = _題備忘.get(鍵)
    if 舊 is not None:
        _末w[0] = 舊[1]
        return copy.deepcopy(舊[0])
    r = _解總(q)
    try:
        _題備忘[鍵] = (copy.deepcopy(r), _末w[0])
    except Exception:
        pass
    return r

def _解總(q):
    if 計畫逐份缺基數(q):
        因 = '計畫逐份移轉缺受領基數與完成證據，剩量未定'
        return {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': 因, '過程': [因]}
    外層 = not _補物中
    _補物中.append(1)
    try:
        r = _解入(q)
    finally:
        _補物中.pop()
    if isinstance(r, dict) and 外層:
        import 英文讀解_省略還原 as _省
        q2, 行 = _省.還原題(q) if _省.開() else (q, [])
        未補 = [x for x in 行 if x.startswith(('【還原·未補】', '【還原·拒】'))]
        if 未補:
            因 = '省略還原：' + 未補[0].split('】', 1)[1]
            r = {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': 因, '過程': [*行]}
        elif 行:
            _補物中.append(1)
            try:
                r2 = _解入(q2)
            finally:
                _補物中.pop()
            if r2.get('status') == 'ok' and r.get('status') != 'ok':
                r = dict(r2, 過程=[*行, *r2.get('過程', [])])
            elif r2.get('status') == 'ok' and r.get('value') != r2.get('value'):
                因 = f"省略還原對照：原文答 {r.get('value')}、補物後答 {r2.get('value')}，不一致"
                r = {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': 因, '過程': [因, *行]}
    if isinstance(r, dict) and 外層 and (r.get('status') != 'ok'):
        try:
            import 吸附借讀 as _借讀
            r = _借讀.讀解出口(q, r, 解)
        except Exception:
            pass
    if isinstance(r, dict) and 外層 and (r.get('status') == 'ok') and (os.environ.get('英文讀解_起始問未知變化', '1') != '0') and re.search('(?i)\\b(?:start(?:ed)? with|begin with|began with|at first|originally|initially|in the beginning|to begin with|at the start|before)\\b', (題文正規.切句(q.strip(), '舊') or [''])[-1]) and re.search('(?i)\\b(?:After|Once|When|Following)\\s+(?:[a-z]+\\s+)?[a-z]+(?:ing|ed)?\\s+(?:some|a few|several|many|a number of|part of|most of|half of|a lot of|a bunch of)\\b', q):
        因 = '問起始量，但中間的變化量沒說（some／several…），倒推不出'
        r = {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': 因, '過程': [因, *(r.get('過程') or [])], '確認缺量': True}
    if isinstance(r, dict) and 外層 and (r.get('status') == 'ok') and (os.environ.get('英文讀解_量沒說的變化', '1') != '0') and re.search('(?i)\\b(?:now|left|remain\\w*|still|at the end|in the end)\\b', (題文正規.切句(q.strip(), '舊') or [''])[-1]) and re.search('(?i)\\b(?:spend|spent|spends|use|used|uses|give|gave|gives|eat|ate|eats|lose|lost|loses|sell|sold|sells|donate|donated|donates|buy|bought|buys|get|got|gets|receive|received|receives|find|found|finds)\\s+(?:away\\s+)?(?:some|several|a few|part|most)\\b(?! of (?:the )?\\d)', q):
        因 = '問現在的量，但有一筆變化量沒說（some／several…），算不出'
        r = {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': 因, '過程': [因, *(r.get('過程') or [])], '確認缺量': True}
    if isinstance(r, dict) and 外層 and (r.get('status') == 'ok') and (os.environ.get('英文讀解_量沒說的變化', '1') != '0'):
        問0 = (題文正規.切句(q.strip(), '舊') or [''])[-1]
        m0 = re.search('(?i)\\b(spend|spent|spends|use|used|uses|give|gave|gives|eat|ate|eats|lose|lost|loses|sell|sold|sells|donate|donated|donates)\\s+(?:away\\s+)?(?:some|several|a few|part|most)\\b(?! of (?:the )?\\d)', q)
        if m0 and re.search('(?i)\\b(?:remaining|the rest|left|leftover|what (?:was|is) left)\\b', q[m0.end():]) and (not re.search(f'(?i)\\b{re.escape(m0.group(1)[:3])}', 問0)):
            因 = '前面有一筆用掉／給掉的量沒說（some…），後面拿剩下的來算 → 剩多少不知道'
            r = {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': 因, '過程': [因, *(r.get('過程') or [])], '確認缺量': True}
    if isinstance(r, dict) and 外層 and (r.get('status') == 'ok') and (os.environ.get('英文讀解_持有量沒說', '1') != '0'):
        問0 = (題文正規.切句(q.strip(), '舊') or [''])[-1]
        問0 = re.split('(?i),?\\s+(?:given that|knowing that|if|when|once|assuming|provided that)\\s+', 問0, maxsplit=1)[0]
        for m0 in re.finditer('\\b([A-Z][a-z]+)\\s+(?:has|had|have|owns|owned|starts with|started with|begins with|began with|keeps|kept|holds|held)\\s+(?:some|a few|several|many|a number of|a bunch of|a lot of|lots of)\\s+[a-z]+', q):
            if re.search('(?i)\\b(?:at first|originally|initially|to (?:begin|start) with|in the beginning|at the (?:start|beginning)|start\\w*|began|begin)\\b', 問0):
                break
            if not re.search('(?i)\\b(?:gives?|gave|giving|pass(?:es|ed)?|hands?|handed|slips?|slipped|lends?|lent|loses?|lost|sells?|sold|buys?|bought|eats?|ate|spends?|spent|takes?|took|receives?|received|gets?|got|finds?|found|wins?|won|donates?|donated|trades?|traded|uses?|used)\\b', q[m0.end():]):
                break
            if re.search(f'\\b{m0.group(1)}\\b', 問0):
                因 = f'{m0.group(1)} 的持有量沒說（{m0.group(0)}），問句又問到他 → 帳不知道'
                r = {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': 因, '過程': [因, *(r.get('過程') or [])], '確認缺量': True}
                break
    if isinstance(r, dict) and 外層 and (r.get('status') == 'ok') and (os.environ.get('英文讀解_錢有限小數', '1') != '0') and re.search('(?i)\\bhow much (?:money|did|does|do|will|would|is|was)\\b|\\bhow many (?:dollars|cents)\\b|\\b(?:cost|price|spend|earn|pay)\\b|\\$', (題文正規.切句(q.strip(), '舊') or [''])[-1]):
        try:
            v0 = Fraction(str(r.get('value')))
            d0 = v0.denominator
            for p0 in (2, 5):
                while d0 % p0 == 0:
                    d0 //= p0
            if d0 != 1:
                因 = f"錢算出無限小數 {r.get('value')}：題目給的量分不開"
                r = {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': 因, '過程': [因, *(r.get('過程') or [])]}
        except Exception:
            pass
    if isinstance(r, dict) and 外層 and (r.get('status') == 'ok') and (os.environ.get('英文讀解_可數非整數', '1') != '0'):
        m可 = re.search('(?i)\\bhow many ([a-z]+)\\b', (題文正規.切句(q.strip(), '舊') or [''])[-1])
        if m可:
            try:
                from 常識 import 常識預設 as _常
                標 = _常.名詞標(m可.group(1).lower()) or ''
                v0 = Fraction(str(r.get('value')))
                d0 = v0.denominator
                for p0 in (2, 5):
                    while d0 % p0 == 0:
                        d0 //= p0
                if '可數' in 標 and v0.denominator != 1 and ('不可分' in 標 or d0 != 1):
                    因 = f"可數的 {m可.group(1)} 算出非整數 {r.get('value')}：題目給的量分不開"
                    r = {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': 因, '過程': [因, *(r.get('過程') or [])]}
            except Exception:
                pass
    if isinstance(r, dict) and 外層 and (r.get('status') == 'ok') and (os.environ.get('英文讀解_每份已給', '1') != '0'):
        m每 = re.search('(?i)\\b(\\d+(?:\\.\\d+)?) ((?:[a-z]+ ){0,2}?[a-z]+) (?:in|on|into|onto|at|inside) each of (?:the |her |his |their )?(?:\\d+ )?((?:[a-z]+ ){0,2}[a-z]+)(?=[.,;]| and\\b| to\\b| for\\b)', q)
        問0 = (題文正規.切句(q.strip(), '舊') or [''])[-1]
        m問容 = re.search('(?i)\\b(?:in|on|at|inside) (each|every|one|a single|a|the|that|this) (?:[a-z-]+ ){0,3}?([a-z]+)(?=\\?| after| before| when| once| now| the\\b| that\\b)', 問0)
        if m每 and m問容:
            容 = m每.group(3).split()[-1].lower()
            w, 限 = (m問容.group(2).lower(), m問容.group(1).lower())
            單們 = {容, 容[:-1] if 容.endswith('s') else 容, 容[:-2] if 容.endswith('es') else 容, 容[:-3] + 'f' if 容.endswith('ves') else 容, 容[:-3] + 'y' if 容.endswith('ies') else 容}
            單一 = w in 單們 and w != 容 or (w == 容 and 限 in ('each', 'every', 'one', 'a single', 'a'))
            if 單一 and (not re.search('(?i)\\b(?:all|total|altogether|in all|combined|together)\\b', 問0)):
                try:
                    v0 = Fraction(str(r.get('value')))
                except Exception:
                    v0 = None
                if v0 is not None and v0 != Fraction(m每.group(1)):
                    因 = f"題身已說每個 {w} 裡 {m每.group(1)}，問單一個 {w} 卻算出 {r.get('value')}（把每份量當總量）"
                    r = {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': 因, '過程': [因, *(r.get('過程') or [])]}
        if m每 and r.get('status') == 'ok':
            容 = m每.group(3).split()[-1].lower()
            頭 = 容[:-2] if 容.endswith('es') and (not 容.endswith('ses')) else 容.rstrip('s')
            數字 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6}
            m子 = re.search(f'(?i)\\b(\\d+|one|two|three|four|five|six) of (?:the|these|those|her|his|their) (?:[a-z-]+ ){{0,2}}{re.escape(頭)}\\w*', 問0)
            if m子:
                k = int(數字.get(m子.group(1).lower(), m子.group(1)))
                k += len(re.findall(f'(?i)\\b(?:and|plus) (?:another|one more|a second|a third|one other) (?:[a-z-]+ ){{0,2}}{re.escape(頭)}\\w*', 問0))
                try:
                    v0 = Fraction(str(r.get('value')))
                except Exception:
                    v0 = None
                if v0 is not None and v0 != k * Fraction(m每.group(1)):
                    因 = f"題身已說每個 {頭} 裡 {m每.group(1)}，問其中 {k} 個 {頭} 卻算出 {r.get('value')}（子集合計只能是 {k}×{m每.group(1)}）"
                    r = {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': 因, '過程': [因, *(r.get('過程') or [])]}
    if isinstance(r, dict) and 外層 and (r.get('status') == 'ok') and _剩無源47(q):
        因 = '剩下的（the rest／remaining）指不到移出：前文沒有用掉／給出的事件，剩多少沒交代（讀英文四十七任）'
        r = {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': 因, '過程': [因, *(r.get('過程') or [])]}
    try:
        過 = r.get('過程') if isinstance(r, dict) else None
        if isinstance(過, list) and os.environ.get('英文讀解_未進帳') != '0' and (not any((str(x).startswith('【丟失·未進帳】問句') for x in 過))):
            問 = (題文正規.切句(q.strip(), '舊') or [''])[-1]
            新 = _問句新量(問, [str(x) for x in 過 if not str(x).startswith(('【', '沒答'))], q.strip()[:-len(問)] if q.strip().endswith(問) else '')
            if 新:
                r['過程'] = 過 + [f"【丟失·未進帳】問句（問句帶新量 {'、'.join(新)}）：{問.rstrip('?')}"]
    except Exception:
        pass
    return r
_問數詞 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12}
_問非名 = {'more', 'less', 'than', 'of', 'and', 'each', 'times', 'per', 'in', 'for', 'to', 'the', 'a', 'an', 'is', 'are', 'was', 'were'}

def _境(文, v):
    字 = re.findall('\\$?\\d+(?:\\.\\d+)?|[a-z]+', 文.lower().replace("'s", ''))
    值 = [str(_問數詞.get(w, w)).lstrip('$') for w in 字]
    return {w[:4] for i, x in enumerate(值) if x == v for w in 字[max(0, i - 3):i + 4] if len(w) >= 3 and w.isalpha() and (w not in _問非名) and (w not in _問數詞) and (w not in ('his', 'her', 'their', 'she', 'they', 'will', 'how', 'many', 'much', 'what'))}

def _回指同事件(前, v, 身):
    m = re.search('(?i)(?:^|,|\\b(?:after|when|once|since|before|if)\\b)\\s*((?:[a-z]+\\s+){1,5}?)(?:those|these|the same)\\s+$', 前)
    if not m:
        return False
    詞 = [w[:4] for w in m.group(1).lower().split() if w not in ('the', 'a', 'an', 'has', 'have', 'had', 'is', 'was', 'been', 'out', 'away', 'up', 'after', 'when', 'once', 'since', 'before', 'if')]
    if not 詞:
        return False
    for s in 題文正規.切句(身, '舊'):
        if re.search(f'(?<![\\w.]){re.escape(v)}(?![\\d.])', s):
            根們 = {w[:4] for w in re.findall('[a-z]+', s.lower())}
            if all((w in 根們 or w in ('he', 'she', 'they') for w in 詞)):
                return True
    return False

def _問句新量(問, 行們, 身=''):
    字 = re.findall('[a-z0-9$./]+', 問.lower())
    窗 = {' '.join(字[i:i + 4]) for i in range(max(0, len(字) - 3))}
    行們 = [x.lower() for x in 行們 if not (x.startswith('短句：承諾') or '只當背景' in x or '句面' in x or any((w in ' '.join(re.findall('[a-z0-9$./]+', x.lower())) for w in 窗)))]
    新 = []
    for m in re.finditer('(?i)(?<![\\w./])\\$?(\\d+(?:[./]\\d+)?|' + '|'.join(_問數詞) + '|one(?= (?:day|week|month|year|hour|minute)s?\\b))(?:[- ]([a-z]+))?', 問):
        n = m.group(1).lower()
        v = str(_問數詞.get(n, 1 if n == 'one' else n))
        w = (m.group(2) or '').lower()
        根 = re.sub('s$', '', w)[:4] if len(w) >= 3 and w not in _問非名 else ''
        境 = _境(問, v) - _境(身, v) if 身 and (not 根 or any((x.startswith(根) for x in _境(身, v)))) and re.search(f'(?<![\\w.]){re.escape(v)}(?![\\d.])', 身) else set()
        if _回指同事件(問[:m.start()], v, 身):
            continue
        if v not in 新 and 境 and (not any((re.search(f'(?<![\\w.]){re.escape(v)}(?![\\d.])', l) and any((x in l for x in 境)) for l in 行們))):
            新.append(v)
        elif v not in 新 and (not 境) and (not any((re.search(f'(?<![\\w.]){re.escape(v)}(?![\\d.])', l) and (not 根 or 根 in l) for l in 行們))):
            新.append(v)
    return 新
_所求空間 = re.compile('\\bhow (?:many|much)\\b[^,;?!]*?\\b(?:(?:are|were|is|was)\\s+(?:still\\s+)?|remains?\\s+)(?:on|at|in)\\s+the\\s+(?P<地>(?:(?:left|right|front|back|top|bottom|upper|lower|main|side)\\s+)?(?:tables?|shelves|shelf|rooms?|boxes?|baskets?|trays?|counters?))\\s*\\?\\s*$', re.I)

def _所求地點缺量(q):
    if not isinstance(q, str):
        return None
    句 = 題文正規.切句(q.strip(), '舊')
    if len(句) < 2 or not (m := _所求空間.fullmatch(句[-1].strip())):
        return None
    地 = ' '.join(m['地'].lower().split())
    身 = ' '.join(' '.join(句[:-1]).lower().split())
    if re.search(f'\\b{re.escape(地)}\\b', 身):
        return None
    return f'【缺量：地點】題身沒有交代 {地}，無法取該處的量'

def _解入(q):
    from 英文讀解_句面正規 import 問句重述歧義
    if (拒因 := (問句重述歧義(q) or _所求地點缺量(q))):
        return {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': 拒因, '過程': [拒因], '確認缺量': True}
    if _出處深[0] == 0 and (not _引擎層):
        q = __import__('英文讀解_不動帳').落地(q)[0]
        q = __import__('英文讀解_相對量').落地(q)[0]
        q = __import__('英文讀解_句面還原').前置(q)
    if _出處深[0] == 0 and 開('鬆讀') and (r概 := __import__('概念觸發').整題解(q)):
        return r概
    if _出處深[0] == 0 and (not _實現重讀中) and (not _格修中):
        _實 = __import__('英文讀解_實現性').正規(q)
        if _實:
            _實現重讀中.append(1)
            q實 = _實[0]
            if 開('鬆讀'):
                _拆層.未實現記(_實[1])
                q實 = __import__('關係網').留標記實現(q, _實) or q實
            try:
                r實 = 解(q實)
            finally:
                _實現重讀中.pop()
                _拆層.未實現記(None)
            if _規事.啟用():
                _規事.記('讀句實現性 未發生', 解, {'題': q}, {'新題': _實[0], '註': _實[1]})
            return dict(r實, 過程=[*_實[1], *r實.get('過程', [])])
    if _出處深[0] == 0 and (not _事正重讀中) and (not _格修中):
        _重 = __import__('英文讀解_事件句正規').重讀(q)
        if _重:
            _事正重讀中.append(1)
            try:
                r重 = 解(_重[0])
            finally:
                _事正重讀中.pop()
            return dict(r重, 過程=[*r重.get('過程', []), _重[1]])
    if _出處深[0] == 0 and (not _格修中):
        r修 = _格式修復讀(q)
        if r修 is not None:
            return r修
    if __import__('引擎請求開關').取('英文讀解_量測運算') not in (False, '0', 'false'):
        from 英文讀解_量測運算 import 解 as _量測運算
        量測答 = _量測運算(q)
        if 量測答 is not None:
            量測值, 量測步 = 量測答
            if 量測值 is None:
                return {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': 量測步[-1], '過程': 量測步, '量測所求無解': True}
            return _三二結果(量測值, 量測步)
    r = _解主(q)
    if r.get('所求組成矛盾') or r.get('確認缺量'):
        return r
    if r.get('status') == 'refuse' and __import__('引擎請求開關').取('英文讀解_有序區間') not in (False, '0', 'false'):
        from 英文讀解_有序區間 import 解 as _有序區間
        區間結果 = _有序區間(q)
        if 區間結果 is not None:
            區間值, 區間步 = 區間結果
            return _三二結果(區間值, [區間步])
    if r.get('status') == 'refuse' and __import__('引擎請求開關').取('英文讀解_群組投影') not in (False, '0', 'false'):
        from 英文讀解_群組投影 import 解 as _群組投影
        群組結果 = _群組投影(q)
        if 群組結果 is not None:
            群組值, 群組步 = 群組結果
            return _三二結果(群組值, 群組步)
    if r.get('status') == 'refuse' and __import__('引擎請求開關').取('英文讀解_事件時點') not in (False, '0', 'false'):
        from 英文讀解_事件時點 import 解 as _事件時點
        時點結果 = _事件時點(q)
        if 時點結果 is not None:
            時點值, 時點步 = 時點結果
            return _三二結果(時點值, 時點步)
    if r.get('status') == 'refuse' and __import__('引擎請求開關').取('英文讀解_分別投影') not in (False, '0', 'false'):
        from 英文讀解_分別投影 import 解 as _分別投影
        投影結果 = _分別投影(q)
        if 投影結果 is not None:
            投影值, 投影步 = 投影結果
            return _三二結果(投影值, 投影步)
    if r.get('status') == 'refuse' and __import__('引擎請求開關').取('英文讀解_單份指涉') not in (False, '0', 'false'):
        from 英文讀解_單份指涉 import 解 as _單份指涉
        單份結果 = _單份指涉(q)
        if 單份結果 is not None:
            單份值, 單份步 = 單份結果
            return _三二結果(單份值, 單份步)
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _句面還原中) and (not _格修中):
        import 英文讀解_句面還原 as _句面
        if _句面.開():
            for q面, 註面 in _句面.候選(q):
                _句面還原中.append(1)
                try:
                    r面 = 解(q面)
                finally:
                    _句面還原中.pop()
                if r面.get('status') == 'ok' and r面.get('value') is not None and (r面['value'] >= 0):
                    r = dict(r面, 過程=list(r面.get('過程', ())) + [f"（讀英文架構十一 句面還原：{'、'.join(註面)}｜{q面[:160]}）"])
                    if _規事.啟用():
                        _規事.記('讀句句面還原', 解, {'題': q}, {'新題': q面, '註': 註面})
                    break
    r.setdefault('讀法', '線性式' if '資訊句卡' in r or '資訊句卡錯' in r else '事件框架' if any((str(x).startswith('事件框架：') for x in r.get('過程') or ())) else (re.findall('（([^（）]+?) 樣板）', '\n'.join(map(str, r.get('過程') or ()))) or [re.split('[：｜]', str((r.get('過程') or ['?'])[0]))[0][:24]])[-1])
    return r
_事正重讀中 = []
_實現重讀中 = []
_句面還原中 = []

def _解主(q):
    if _出處深[0] == 0 and (not _拆解旗) and _拆層.開():
        r拆 = _拆層.兩讀(q, 解, _拆解旗)
        if r拆 is not None:
            return r拆
    _同量說 = []
    if _出處深[0] == 0 and '\n' in q and (os.environ.get('英文讀解_七四換行', '1') != '0'):
        q = re.sub('[ \\t]*(?:\\r?\\n[ \\t]*)+', lambda m: ' ', re.sub('(?<=[^\\s.?!:;])[ \\t]*(?:\\r?\\n[ \\t]*)+(?=\\S)', '. ', q.strip()))
    if _出處深[0] == 0:
        import 英文讀解_A1九一 as _A91
        q, _同量說 = _A91.前寫(q)
        _同量多指 = not _同量說 and _A91.多指(q)
    else:
        _同量多指 = False
    if _出處深[0] == 0:
        import 英文讀解_代指段 as _代
        if _代.讀前開():
            q, _ = _代.前處理(q)
    _出處深[0] += 1
    try:
        r = _四四未知守(q, _四一負守(q, _解本(q)))
        if r.get('所求組成矛盾') or r.get('確認缺量'):
            return r
        r = __import__('英文讀解_事件句正規').補註(q, r)
        if _出處深[0] == 1:
            import 英文讀解_四八守 as _四八守
            r = _規則守門(_四八守.守, q, r)
            import 英文讀解_四九守 as _四九守
            r = _規則守門(_四九守.守, q, r)
            import 英文讀解_五二守 as _五二守
            r = _規則守門(_五二守.守, q, r)
            import 英文讀解_A1七五 as _A75
            r = _A75.守(q, r)
    finally:
        _出處深[0] -= 1
    if _出處深[0] == 0 and '--不要讀解_數字出處' not in sys.argv:
        import 英文讀解_數字出處 as _出處
        import 英文讀解_四八守 as _四八守
        _開 = os.environ.get('數字出處守門') == '1' or '--要讀解_數字出處守門' in sys.argv or _四八守.出處開()
        _r前 = r
        r = _出處.守門(q, r, _開, EJ.數字詞, _出處擾動解 if _開 or os.environ.get('數字出處擾動') == '1' else None)
        r = _四八守.出處放行(q, _r前, r)
        if _r前.get('status') == 'ok' and r.get('status') != 'ok':
            if _規事.啟用():
                _規事.記('英文讀解_數字出處', _出處.守門, {'答': str(_r前.get('value'))}, {'英文讀解結果': None, '拒因': str(r.get('拒因', ''))}, ('英文讀解結果',))
    if _出處深[0] == 0 and _請求.取('雙解', '1') != '0':
        try:
            import 英文讀解_雙解 as _雙
            r = _雙.掛(q, r, EJ.數字詞, _出處擾動解)
        except Exception:
            pass
    if _出處深[0] == 0:
        import 英文讀解_比率表 as _比
        r = _比.掛(q, r)
    if _出處深[0] == 0:
        import 英文讀解_代指段 as _代
        r = _代.掛(q, r)
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _五三同義中):
        import 英文讀解_同義 as _同
        if _同.開():
            q53, _用53 = _同.改寫(q)
            if q53 != q:
                _五三同義中.append(1)
                try:
                    r53 = 解(q53)
                finally:
                    _五三同義中.pop()
                if r53.get('status') == 'ok' and (not r53.get('推測')) and (r53.get('value') is not None) and (r53['value'] >= 0) and (not any(('主答欄晉升' in str(x) or '【未用' in str(x) or '【推測】' in str(x) for x in r53.get('過程', ())))):
                    r = dict(r53, 過程=list(r53['過程']) + [f"（讀英文五三 同義改寫：{'、'.join(_用53)}｜{q53[:160]}）"])
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _五四問句中):
        import 英文讀解_問句 as _問54
        if _問54.開():
            r54 = _問54.部分(q)
            if r54 is None:
                q54, _用54 = _問54.改寫(q)
                if q54 != q:
                    _五四問句中.append(1)
                    try:
                        r54 = 解(q54)
                    finally:
                        _五四問句中.pop()
                    if not (r54.get('status') == 'ok' and (not r54.get('推測')) and (r54.get('value') is not None) and (r54['value'] > 0) and (not any(('主答欄晉升' in str(x) or '【未用' in str(x) or '【推測】' in str(x) for x in r54.get('過程', ()))))):
                        r54 = None
                    else:
                        r54 = dict(r54, 過程=list(r54['過程']) + [f"（讀英文五四 問句改寫：{'、'.join(_用54)}｜{q54[-160:]}）"])
                else:
                    r54 = None
            if r54 is not None:
                r = r54
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _五五上位中):
        import 英文讀解_上位 as _上55
        if _上55.開():
            q55, _說55, _全55 = _上55.改寫(q)
            if _說55:
                試們 = [q55] + ([_上55.補總(q55)] if _全55 and _上55.補總(q55) else [])
                for q55x in 試們:
                    _五五上位中.append(1)
                    try:
                        r55 = 解(q55x)
                    finally:
                        _五五上位中.pop()
                    if r55.get('status') == 'ok' and (not r55.get('推測')) and (r55.get('value') is not None) and (r55['value'] > 0) and (not any(('主答欄晉升' in str(x) or '【未用' in str(x) or '【推測】' in str(x) for x in r55.get('過程', ())))):
                        r = dict(r55, 過程=list(r55['過程']) + [f'（讀英文五五 上位詞改寫：{_說55}｜{q55x[-160:]}）'])
                        break
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _五六合乘中):
        import 英文讀解_合乘 as _合56
        if _合56.開() and _派送(_合56, q):
            _五六合乘中.append(1)
            try:
                r56 = _合56.解(q, 解)
            except Exception:
                r56 = None
            finally:
                _五六合乘中.pop()
            if r56 is not None:
                r = r56
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _五七後備中):
        import 英文讀解_後備吸收 as _後57
        if _後57.開() and _派送(_後57, q):
            _五七後備中.append(1)
            try:
                r57 = _後57.解(q, 解)
            except Exception:
                r57 = None
            finally:
                _五七後備中.pop()
            if r57 is not None:
                r = r57
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _五八背景中):
        import 英文讀解_背景 as _背58
        if _背58.開() and _派送(_背58, q):
            _五八背景中.append(1)
            try:
                r58 = _背58.解(q, 解)
            except Exception:
                r58 = None
            finally:
                _五八背景中.pop()
            if r58 is not None:
                r = r58
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _五九每份中):
        import 英文讀解_每份 as _每59
        if _每59.開() and _派送(_每59, q):
            _五九每份中.append(1)
            try:
                r59 = _每59.解(q, 解)
            except Exception:
                r59 = None
            finally:
                _五九每份中.pop()
            if r59 is not None:
                r = r59
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六一均分中):
        import 英文讀解_均分隱含 as _均61
        if _均61.開() and _派送(_均61, q):
            _六一均分中.append(1)
            try:
                r61 = _均61.解(q, 解)
            except Exception:
                r61 = None
            finally:
                _六一均分中.pop()
            if r61 is not None:
                r = r61
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _A1七七中):
        import 英文讀解_A1七七 as _A77
        if _A77.開() and _派送(_A77, q):
            _A1七七中.append(1)
            try:
                r77 = _A77.解(q, 解)
            except Exception:
                r77 = None
            finally:
                _A1七七中.pop()
            if r77 is not None:
                r = r77
    if _出處深[0] == 0 and r.get('status') != 'ok':
        import 英文讀解_A1七九 as _A79
        if _A79.開() and _派送(_A79, q):
            r79 = _A79.解(q)
            if r79 is not None:
                r = r79
    if _出處深[0] == 0 and r.get('status') != 'ok':
        import 英文讀解_名次 as _名次
        if _名次.開() and _派送(_名次, q):
            r名 = _名次.解(q)
            if r名 is not None:
                r = r名
    if _出處深[0] == 0 and r.get('status') != 'ok':
        import 英文讀解_A1八十 as _A80
        if _A80.開() and _派送(_A80, q):
            r80 = _A80.解(q, 解)
            if r80 is not None:
                r = r80
    if _出處深[0] == 0 and r.get('status') != 'ok':
        import 英文讀解_A1八一 as _A81
        if _A81.開() and _派送(_A81, q):
            r81 = _A81.解(q)
            if r81 is not None:
                r = r81
    if _出處深[0] == 0 and r.get('status') != 'ok':
        import 英文讀解_A1八二 as _A82
        if _A82.開() and _派送(_A82, q):
            r82 = _A82.解(q, 解)
            if r82 is not None:
                r = r82
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六二群中):
        import 英文讀解_正規化六二 as _正62
        if _正62.開() and _派送(_正62, q):
            _六二群中.append(1)
            try:
                r62g = _正62.解(q, 解)
            except Exception:
                r62g = None
            finally:
                _六二群中.pop()
            if r62g is not None:
                r = r62g
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_六三 as _零63
        if _零63.開() and _派送(_零63, q):
            _六三中.append(1)
            try:
                r63 = _零63.解(q, 解, r)
            except Exception:
                r63 = None
            finally:
                _六三中.pop()
            if r63 is not None:
                r = r63
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_六五 as _零65
        r65 = _零65.解(q) if _派送(_零65, q) else None
        if r65 is not None:
            r = r65
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_六六 as _零66
        r66 = _零66.解(q) if _派送(_零66, q) else None
        if r66 is not None:
            r = r66
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_A1八五 as _A85
        if _A85.開() and _派送(_A85, q):
            r85 = _A85.解(q, 解)
            if r85 is not None:
                r = r85
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_A1八七 as _A87
        if _A87.開() and _派送(_A87, q):
            r87 = _A87.解(q)
            if r87 is not None:
                r = r87
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_A1八八 as _A88
        if _A88.開() and _派送(_A88, q):
            r88 = _A88.解(q)
            if r88 is not None:
                r = r88
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_A1八九 as _A89
        if _A89.開() and _派送(_A89, q):
            r89 = _A89.解(q)
            if r89 is not None:
                r = r89
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_A1九十 as _A90
        if _A90.開() and _派送(_A90, q):
            r90 = _A90.解(q)
            if r90 is not None:
                r = r90
    if _出處深[0] == 0 and (not _六三中) and _最外層解():
        import 英文讀解_A1九一 as _A91b
        if _派送(_A91b, q):
            r91 = _A91b.解(q, 只同as=r.get('status') == 'ok')
            if r91 is not None:
                r = r91
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_A1九三 as _A93
        if _A93.開() and _派送(_A93, q):
            r93 = _A93.解(q)
            if r93 is not None:
                r = r93
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_A1九四 as _A94
        if _A94.開() and _派送(_A94, q):
            r94 = _A94.解(q)
            if r94 is not None:
                r = r94
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_A1九五 as _A95
        import 英文讀解_事件句正規 as _事正95
        q95 = _事正95._比較參照帶量(q) if _事正95._步開('比較參照帶量') else q
        if _A95.開() and _派送(_A95, q95):
            r95 = _A95.解(q95)
            if r95 is not None:
                r = r95
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_七一反推 as _反71
        if _反71.開() and _派送(_反71, q):
            r71 = _反71.解(q, 解)
            if r71 is not None:
                r = r71
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_七五合計 as _合75
        if _合75.開() and _派送(_合75, q):
            r75 = _合75.解(q, 解)
            if r75 is not None:
                r = r75
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_七二百分 as _百72
        if _百72.開() and _派送(_百72, q):
            r72 = _百72.解(q, 解)
            if r72 is not None:
                r = r72
    elif _出處深[0] == 0 and r.get('status') == 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_七二百分 as _百72
        if _百72.開():
            r72 = _百72.蓋(q, r, 解)
            if r72 is not None:
                r = r72
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_七六錢幣 as _幣76
        if (_幣76.開() or (_幣76.漏算開() and _幣76.漏算適用(q))) and _派送(_幣76, q):
            r76b = _幣76.解(q, 解)
            if r76b is not None:
                r = r76b
    elif _出處深[0] == 0 and r.get('status') == 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_七六錢幣 as _幣77
        if _幣77.蓋開() and _幣77.適用(q):
            r77 = _幣77.蓋(q, r, 解)
            if r77 is not None:
                r = r77
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_七六虛化 as _虛76
        if _虛76.開() and _派送(_虛76, q):
            r76 = _虛76.解(q, 解)
            if r76 is not None:
                r = r76
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_七六順位 as _序76
        if _序76.開() and _派送(_序76, q):
            r76c = _序76.解(q)
            if r76c is not None:
                r = r76c
    if _出處深[0] == 0 and (not _六三中) and _最外層解():
        import 英文讀解_七六順位 as _序39
        if (x39 := _序39.前後(q)) is not None and x39[0] is None:
            r = {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': x39[1], '過程': [*r.get('過程', ()), x39[1]]}
        elif x39 is not None and (not (r.get('status') == 'ok' and str(r.get('value')) == str(x39[0]))):
            r = _序39._收(*x39)
    if _出處深[0] == 0 and (not _六三中) and _最外層解():
        r換 = 單位換算.解(q, 解, r)
        if r換 is not None:
            r = r換
    if _出處深[0] == 0 and (not _六三中) and _最外層解():
        import 英文讀解_六三 as _零63
        if _零63.開() and _零63._子('計畫'):
            _六三中.append(1)
            try:
                r63p = _零63.計畫守(q, r, 解)
            except Exception:
                r63p = None
            finally:
                _六三中.pop()
            if r63p is not None:
                r = r63p
    if _出處深[0] == 0 and r.get('status') == 'ok' and (not _六二摘取中):
        import 英文讀解_摘取來源 as _摘62
        if _摘62.開():
            _六二摘取中.append(1)
            try:
                r62 = _摘62.守(q, r, 解)
            except Exception:
                r62 = None
            finally:
                _六二摘取中.pop()
            if r62 is not None:
                r = r62
    if _出處深[0] == 0 and r.get('status') == 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_六五 as _守65
        r = _守65.守(q, r)
    if _出處深[0] == 0 and r.get('status') == 'ok' and _最外層解():
        import 英文讀解_七二容器 as _容72
        r = _容72.守(q, r)
    if _同量多指 and r.get('status') == 'ok':
        r = {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': '同量指涉不唯一（A1九二 多指同量守門：the same amount／number 前文有多個候選量）', '過程': list(r.get('過程') or []) + ['（A1九二 多指同量守門：先行詞不唯一 → 拒）']}
    if _同量說 and isinstance(r.get('過程'), list):
        r = dict(r, 過程=[f"（A1九一 同量前寫：{'、'.join(_同量說)}）"] + r['過程'])
    if _出處深[0] == 0 and r.get('status') != 'ok' and (not _六三中) and _最外層解():
        import 英文讀解_時刻 as _時刻418
        if _時刻418.開() and _派送(_時刻418, q):
            r418 = _時刻418.解(q)
            if r418 is not None:
                r = r418
    return r

def _出處擾動解(q2):
    _出處深[0] += 1
    w0 = _末w[0]
    try:
        return _四一負守(q2, _解本(q2))
    finally:
        _出處深[0] -= 1
        _末w[0] = w0
_出處深 = [0]

def _解本(q):
    q = _四十千分(q)
    from 英文讀解_關係子集 import 關係子集
    if (相對 := 關係子集(q)):
        新題, 註 = 相對
        if 新題 is None and __import__('引擎請求開關').取('讀英文三十七子集範圍') not in (False, '0', 'false'):
            return {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': 註, '過程': [註], '確認缺量': True}
        if 新題 and __import__('引擎請求開關').取('讀英文_關係子集') not in (False, '0', 'false'):
            讀 = 解(新題)
            尾 = [f'（{註}｜{新題}）', *[f'【未用：子集】{x}' for x in re.findall('裡的 (\\d+)', 註)]]
            尾 += [f'【未用：別範圍】{x}' for x in re.findall('（(\\d+) 裡的 \\d+ 是別範圍）', 註)]
            直 = re.match('所求範圍＝(.+?)：只取那一範圍的 (\\d+)（', 註)
            if 讀.get('status') == 'ok' and (not 讀.get('推測')) and (not 直 or Fraction(str(讀.get('value'))) == int(直[2])):
                return dict(讀, 過程=[*讀.get('過程', ()), *尾])
            if 直 and 讀.get('status') != 'ok':
                return {'status': 'ok', '路由': '英文讀解', 'value': int(直[2]), '推測': False, '拒因': '', '過程': [f'所求（{直[1]}）＝ 題身同一施事明寫的 {直[2]}', *尾, f'答：{直[2]}']}
            if 直:
                return {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '確認缺量': True, '拒因': f"所求範圍：主讀法 {讀.get('value')} 跟事件事實 {直[2]} 不一致", '過程': [*讀.get('過程', ()), *尾]}
            if 註.startswith('關係子句是全體內的屬性'):
                if 讀.get('status') != 'ok':
                    return dict(讀, 確認缺量=True, 過程=[*讀.get('過程', ()), *尾])
                q = 新題
    q = __import__('英文讀解_倒裝').正規(q)
    q = __import__('英文讀解_句面還原').問時點已敘(q)
    if __import__('引擎請求開關').取('英文讀解_所求組成') not in (False, '0', 'false'):
        from 英文讀解_所求組成 import 解 as _組成所求, _和差矛盾
        依組成 = _組成所求(q, _單, _常識屬性)
        if 依組成 is not None:
            組成值, 組成步 = 依組成
            if 組成值 is None:
                return {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': 組成步[-1], '過程': 組成步, '所求組成矛盾': 組成步[-1] == _和差矛盾}
            return _三二結果(組成值, 組成步)
    q = __import__('英文讀解_放入正規').正規(q)
    q = _四二入口正規(q)
    q = _四四入口正規(q)
    q = _四三入口正規(q)
    import 英文讀解_事件句正規 as _事正
    q = _事正.正規(q)[0]
    q = __import__('英文讀解_帳鏈延伸').入口(q)
    _均 = _事正.均分(q)
    if _均:
        _r均 = _解本(_均[0])
        if _r均.get('status') == 'ok' and _r均.get('value') is not None:
            from fractions import Fraction as _F均
            try:
                _v均 = _F均(str(_r均['value'])) / _均[1]
            except (ValueError, ZeroDivisionError):
                _v均 = None
            if _v均 is not None:
                return dict(_r均, value=str(_v均), 過程=[*_r均.get('過程', []), _均[2], f"所求：總額 {_r均['value']} ÷ {_均[1]} 人 ＝ {_v均}"])
    q = _倍差as正規(q)
    q = _句成.連字號正規(q)[0]
    import 英文讀解_同義 as _同53
    if _同53.入口開() and _出處深[0] <= 1:
        q, _ = _同53.對齊(q)
    if not _子句解壓中 and re.search('\\b(?:to|from|into|onto) ', q):
        try:
            import 英文讀解_子句解壓 as _子解
            _q7, _報7 = _子解.生字流向(q) if _子解.生字流向開() else (q, [])
        except Exception:
            _q7, _報7 = (q, [])
        if _報7 and _報7[0].startswith('拒：'):
            return {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': '生字流向不明', '過程': [f'沒答：{_報7[0][2:]}（子句解壓線 生字結構流向）']}
        if _q7 != q:
            _子句解壓中.append(1)
            try:
                _r7 = 解(_q7)
            finally:
                _子句解壓中.pop()
            _行 = f"【推測：結構流向】{'；'.join(_報7)}（{_q7[:160]}）"
            return dict(_r7, 過程=list(_r7.get('過程', [])) + [_行], 推測=True if _r7.get('status') == 'ok' else _r7.get('推測', False))
    if not _訂正中.get() and '--不要讀解_訂正候選' not in sys.argv:
        try:
            if os.path.join(_HERE, '工具') not in sys.path:
                sys.path.append(os.path.join(_HERE, '工具'))
            import 訂正吸收 as _訂
            _q2, _用 = _訂.正規化(q)
        except Exception:
            _q2, _用 = (q, [])
        if _q2 != q:
            token = _訂正中.set(True)
            try:
                _r = 解(_q2)
            finally:
                _訂正中.reset(token)
            return dict(_r, 過程=list(_r.get('過程', [])) + [f"（訂正吸收：{'、'.join(_用)}）"])
    r = _解0(q)
    if r.pop('停止補讀', False):
        return r
    r = _四一負守(q, r)
    if r['status'] != 'ok':
        r4 = _規則族(_四四界限問, q) or _規則族(_四四長尾族, q) or (_規則族(_四五長尾族, q) if os.environ.get('英文讀解_四五無') != '1' else None) or _規則族(_四六族, q) or _規則族(_四七族安全, q)
        if r4:
            return r4
        if _四五開('四五改寫') and (not _四五改中):
            q5 = _四五改寫(q)
            if q5 != q:
                _四五改中.append(1)
                try:
                    r5 = 解(q5)
                finally:
                    _四五改中.pop()
                if r5['status'] == 'ok' and (not r5.get('推測')) and (r5.get('value') is not None) and (r5['value'] >= 0) and (not any(('主答欄晉升' in str(x) or '【未用' in str(x) or '【推測】' in str(x) for x in r5.get('過程', ())))):
                    return dict(r5, 過程=list(r5['過程']) + [f'（讀英文四五 改寫：{q5[:160]}）'])
    倒出改寫 = q
    if r['status'] != 'ok' and _四十開('四十倒出'):
        倒出改寫, 範圍待定 = _四十倒出(q, os.environ.get('英文讀解_四十倒入範圍') != '0')
        if 範圍待定:
            拒因 = '倒入容器的帳戶範圍或份數未確認'
            return dict(r, 拒因=拒因, 過程=[*r['過程'], f'沒答：{拒因}'])
    if r['status'] != 'ok' and _A28開('數列平均'):
        r2 = _A28平均列表(q)
        if r2:
            return r2
    if r['status'] != 'ok' and _A28開('提供式樣板'):
        q2 = _A28提供式正規(q)
        if q2:
            r2 = _解0(q2)
            if r2['status'] == 'ok':
                r = dict(r2, 過程=list(r2['過程']) + ['（A1二八：offer 樣板改寫成 gave 句重讀）'])
    if r['status'] != 'ok' and _三三開('三三前端切'):
        q2 = _三三前端切(q)
        if q2 != q:
            r2 = _解0(q2)
            if r2['status'] == 'ok' and (not r2.get('推測')):
                r = dict(r2, 過程=list(r2['過程']) + [f'（讀英文三三 前端切：{q2[:160]}）'])
    if r['status'] != 'ok' and _三六開('三六剝時間尾'):
        q2 = _三六剝時間尾(q)
        if q2 != q:
            r2 = _解0(q2)
            if r2['status'] == 'ok' and (not r2.get('推測')) and (not (_三七開('三七剝尾非負') and r2.get('value') is not None and (r2['value'] < 0))):
                r = dict(r2, 過程=list(r2['過程']) + [f'（讀英文三六 剝時間尾：{q2[:160]}）'])
    if r['status'] != 'ok' and 倒出改寫 != q:
        q2 = 倒出改寫
        if q2 != q:
            r2 = _解0(q2)
            if r2['status'] == 'ok' and (not r2.get('推測')) and (r2.get('value') is not None) and (r2['value'] >= 0):
                r = dict(r2, 過程=list(r2['過程']) + [f'（讀英文四十 倒出方向：{q2[:160]}）'])
    if r['status'] != 'ok' and 'pour' in q and (not _四一倒中):
        q2 = _四一倒自位置(q)
        if q2 != q:
            _四一倒中.append(1)
            try:
                r2 = 解(q2)
            finally:
                _四一倒中.pop()
            if r2['status'] == 'ok' and (not r2.get('推測')) and (r2.get('value') is not None) and (r2['value'] >= 0) and (not any(('主答欄晉升' in str(x) or '【未用' in str(x) or '【推測】' in str(x) for x in r2.get('過程', ())))):
                r = dict(r2, 過程=list(r2['過程']) + [f'（讀英文四一 倒水位置：從 Y 倒出、問 Y 剩下 → {q2[:160]}）'])
    if r['status'] != 'ok' and 'how many' in q.lower():
        q2 = _四十換單位(q)
        if q2 != q:
            r2 = _解0(q2)
            if r2['status'] == 'ok' and (not r2.get('推測')) and (r2.get('value') is not None) and (r2['value'] >= 0):
                r = dict(r2, 過程=list(r2['過程']) + [f'（讀英文四十 換單位：{q2[:160]}）'])
    if r['status'] != 'ok' and _A28開('包裝式樣板'):
        q2 = _A28包裝式正規(q)
        if q2:
            r2 = _解0(q2)
            if r2['status'] == 'ok':
                r = dict(r2, 過程=list(r2['過程']) + ['（A1二八：包裝式樣板改寫成 bought 句重讀）'])
    w = _末w[0]
    if w is not None and 六開('生字四類') and (len(getattr(w, '生字候', ()) or ()) == 1):
        r = _生字四類(q, r, next(iter(w.生字候)))
    if w is not None and 六開('生字四類') and (r['status'] != 'ok') and (r['拒因'] == '式子矛盾') and hasattr(w, '帳'):
        動們 = sorted({e['動'] for e in w.帳.事 if e['類'] == '+' and (not e['對方'])})
        if len(動們) == 1:
            _取自覆寫[動們[0]] = 1
            try:
                r2 = _解0(q)
            finally:
                _取自覆寫.clear()
            if r2['status'] == 'ok' and r2['value'] >= 0:
                r = r2
    if r['status'] != 'ok' and '--不要A1二九樣板' not in sys.argv:
        try:
            import 英文樣板_A1二九 as _A29
            _a = _A29.試(q)
        except Exception:
            _a = None
        if _a:
            r = dict(_a[1], 過程=list(_a[1]['過程']) + [f'（A1二九：{_a[0]} 樣板）'])
    if r['status'] != 'ok' and '--不要A1二九樣板' not in sys.argv and _四四開('四四幾何說法'):
        q2 = _四四幾何說法(q)
        if q2 != q:
            try:
                import 英文樣板_A1二九 as _A29
                _a = _A29.試(q2)
            except Exception:
                _a = None
            if _a and _a[0] == '面積周長':
                r = dict(_a[1], 過程=list(_a[1]['過程']) + [f'（讀英文四四 幾何說法：{q2[:160]}）', f'（A1二九：{_a[0]} 樣板）'])
    if r['status'] != 'ok' and '--不要A1三十樣板' not in sys.argv:
        try:
            import 英文樣板_A1三十 as _A30
            _a = _A30.試(q)
        except Exception:
            _a = None
        if _a:
            r = dict(_a[1], 過程=list(_a[1]['過程']) + [f'（A1三十：{_a[0]} 樣板）'])
    if r['status'] != 'ok' and '--不要A1三十一樣板' not in sys.argv:
        try:
            import 英文樣板_A1三十一 as _A31
            _a = _A31.試(q)
        except Exception:
            _a = None
        if _a:
            r = dict(_a[1], 過程=list(_a[1]['過程']) + [f'（A1三十一：{_a[0]} 樣板）'])
    if r['status'] != 'ok' and '--不要A1三十二樣板' not in sys.argv:
        try:
            import 英文樣板_A1三十二 as _A32
            _a = _A32.試(q)
        except Exception:
            _a = None
        if _a:
            r = dict(_a[1], 過程=list(_a[1]['過程']) + [f'（A1三十二：{_a[0]} 樣板）'])
    if r['status'] != 'ok' and '--不要A1三十三樣板' not in sys.argv:
        try:
            import 英文樣板_A1三十三 as _A33
            _a = _A33.試(q)
        except Exception:
            _a = None
        if _a:
            r = dict(_a[1], 過程=list(_a[1]['過程']) + [f'（A1三十三：{_a[0]} 樣板）'])
    if r['status'] != 'ok':
        r = __import__('事件框架').先(q, r)
    if r['status'] != 'ok' and '--不要使用者規則一樣板' not in sys.argv:
        try:
            import 英文樣板_使用者規則一 as _U1
            _a = _U1.試(q)
        except Exception:
            _a = None
        if _a:
            r = dict(_a[1], 過程=list(_a[1]['過程']) + [f'（使用者規則一：{_a[0]} 樣板）'])
    if r['status'] == 'refuse' and os.environ.get('繼承量綱') != '0' and ('--不要繼承量綱樣板' not in sys.argv):
        import 英文樣板_繼承量綱 as _繼承量綱
        _a = _繼承量綱.試(q)
        if _a:
            r = dict(_a[1], 過程=list(_a[1]['過程']) + [f'（繼承量綱：{_a[0]} 樣板）'])
    if r['status'] == 'ok' and '--不要A1四十二綁定' not in sys.argv and r.get('過程'):
        _m = re.search('（(A1[^：（）]*)：([^（）]*?) 樣板）', r['過程'][-1])
        if _m:
            try:
                import 英文樣板_A1四十二 as _A42
                _why = _A42.綁定核對(q, f'{_m.group(1)}:{_m.group(2)}')
            except Exception:
                _why = None
            if _why:
                r = {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': '綁定：' + _why, '過程': list(r['過程']) + [f'【綁定拒】{_why}（A1四十二 綁定核對）']}
    _生字覆寫.clear()
    if r['status'] != 'ok':
        r2 = None
        for _f in _拒後族串():
            _名 = getattr(_f, '__name__', '').lstrip('_')
            if _名 in 觸發詞 and (not 觸發(_名, q)) and (not (_名 == '三三分數拿走' and _長度分量開() and _長度起點.match(q))):
                continue
            _t0 = time.process_time()
            try:
                r2 = _f(q)
            except Exception as _e:
                _族例外記(_f, q, _e)
                r2 = None
            _秒 = time.process_time() - _t0
            if _秒 > _族限秒 and 開('三十族逾時') and ('--不要讀解_五九暖重試' not in sys.argv):
                _t0 = time.process_time()
                try:
                    r2 = _f(q)
                except Exception as _e:
                    _族例外記(_f, q, _e)
                    r2 = None
                _秒 = time.process_time() - _t0
            if _秒 > _族限秒 and 開('三十族逾時'):
                _族例外記(_f, q, TimeoutError(f'逾時 {_秒:.2f} 秒 > {_族限秒}'), 類別='逾時')
                r2 = None
            if r2:
                break
        if r2:
            r = r2
    if r['status'] != 'ok' and 開('三一大寫正規') and (not _三一正規中):
        q2, 報 = _三一大寫正規(q)
        if 開('三一條件切句'):
            q3 = _三一條件切句(q2)
            if q3 != q2:
                報 = '；'.join((x for x in (報, f'If／and 切句、calculate 轉問句：{q3}') if x))
                q2 = q3
            elif _四一開('四一條件事實'):
                q3 = _四一條件事實(q2)
                if q3 != q2:
                    報 = '；'.join((x for x in (報, f'If 條件改事實句（四一）：{q3}') if x))
                    q2 = q3
        if 開('三一年份範圍'):
            q4, 報4 = _三一背景數(q2)
            if q4 != q2:
                報 = '；'.join((x for x in (報, 報4) if x))
                q2 = q4
        if q2 != q:
            _三一正規中.append(1)
            try:
                r2 = 解(q2)
            finally:
                _三一正規中.pop()
            四一非整 = '（四一）' in 報 and r2['status'] == 'ok' and (r2.get('value') is not None) and (Fraction(r2['value']).denominator != 1) and re.search('\\bhow many\\b', q2.split('.')[-1], re.I)
            if r2['status'] == 'ok' and (not 四一非整) and (not any(('主答欄晉升' in x or '【未用' in x or '【推測】' in x for x in r2.get('過程', ()))) or _三二別物干擾(q2, r2)):
                return dict(r2, 過程=list(r2.get('過程', [])) + [f'（讀英文三十一 輸入標準化：{報}）'], 通報=[*(r2.get('通報') or ()), *[x for x in 報.split('；') if '不是人名' in x or '可能是年份' in x or '範圍' in x]])
    if r['status'] != 'ok' and _三八開('三八剝背景') and (not _三八剝中):
        q2 = _三八剝背景(q)
        if q2 != q:
            _三八剝中.append(1)
            try:
                r2 = 解(q2)
            finally:
                _三八剝中.pop()
            if r2['status'] == 'ok' and (not r2.get('推測')) and (r2.get('value') is not None) and (r2['value'] >= 0) and (not any(('主答欄晉升' in str(x) or '【未用' in str(x) or '【推測】' in str(x) or ('樣板）' in str(x)) for x in r2.get('過程', ())))):
                倍沒讀 = re.search('\\b\\d+(?:\\.\\d+)? times\\b|\\btwice\\b|\\bthrice\\b|\\bhalf\\b', EJ.數字詞(q2)) and (not any(('×' in str(x) or '*' in str(x) or '倍' in str(x) or ('÷' in str(x)) or ('/' in str(x)) for x in r2.get('過程', ()))))
                if not 倍沒讀:
                    return dict(r2, 過程=list(r2.get('過程', [])) + [f'（讀英文三八 剝背景：{q2[:160]}）'])
    if r['status'] != 'ok' and _三九開('三九補主詞') and (not _三九補中):
        q2 = _三九補主詞(q)
        if q2 != q:
            _三九補中.append(1)
            try:
                r2 = 解(q2)
            finally:
                _三九補中.pop()
            if r2['status'] == 'ok' and (not r2.get('推測')) and (r2.get('value') is not None) and (not any(('主答欄晉升' in str(x) or '【未用' in str(x) or '【推測】' in str(x) for x in r2.get('過程', ())))):
                return dict(r2, 過程=list(r2.get('過程', [])) + [f'（讀英文三九 補主詞：{q2[:160]}）'])
    if r['status'] != 'ok' and _四二開('四二剝無數句') and (not _四二剝中):
        q2 = _四二剝無數句(q)
        if q2 != q:
            _四二剝中.append(1)
            try:
                r2 = 解(q2)
            finally:
                _四二剝中.pop()
            if _四二乾淨(r2):
                return dict(r2, 過程=list(r2.get('過程', [])) + [f'（讀英文四二 剝無數句：{q2[:160]}）'])
    if r['status'] != 'ok' and (not _子句解壓中):
        try:
            import 英文讀解_子句解壓 as _子解
            q2, _子報 = _子解.改寫(q) if _子解.開() else (q, '')
            _生報 = []
            if q2 != q and _子解.生字流向開():
                q2, _生報 = _子解.生字流向(q2)
                if _生報 and _生報[0].startswith('拒：'):
                    q2 = q
        except Exception:
            q2 = q
        if q2 != q:
            _子句解壓中.append(1)
            try:
                r2 = 解(q2)
            finally:
                _子句解壓中.pop()
            if _子解.收(q2, r2, EJ.數字詞)[0]:
                r2 = dict(r2, 過程=list(r2.get('過程', [])) + [f'（子句解壓：{_子報}｜{q2[:200]}）'])
                if _生報:
                    r2 = dict(r2, 過程=r2['過程'] + [f"【推測：結構流向】{'；'.join(_生報)}"], 推測=True)
                return r2
    if r['status'] == 'ok' and _三五開('三五為他人'):
        r = _三五為他人(q, r) or r
    if any((x.startswith('【丟失】第 ') for x in r.get('過程', ()))) and 開('部分讀解'):
        try:
            from 英文讀解_部分通報 import 附記
            附記(r, 數詞=EJ._RE數, 詞們=_詞們, 名掃=_名掃, 載=_載)
        except Exception as exc:
            r['通報'] = [*(r.get('通報') or ()), f'【部分讀解診斷失敗】{type(exc).__name__}']
    return r
_搶答中 = [False]
_族模組 = []

def 族掃全(q):
    import importlib
    import pathlib
    if not _族模組:
        for p in sorted(pathlib.Path(__file__).parent.glob('英文樣板_*.py')):
            try:
                if '族們' in p.read_text(encoding='utf-8'):
                    M = importlib.import_module(p.stem)
                    if getattr(M, '族們', None):
                        _族模組.append((p.stem.replace('英文樣板_', ''), M))
            except Exception:
                continue
    out = []
    for 名, M in _族模組:
        for 族, f in M.族們:
            try:
                a = f(q)
            except Exception:
                a = None
            if isinstance(a, dict) and a.get('status') == 'ok' and (a.get('value') is not None):
                out.append((f'{名}:{族}', a['value']))
    return out

def _搶答們(q, r=None):
    if _搶答中[0]:
        return ([], None)
    _搶答中[0] = True
    w0 = _末w[0]
    答們 = []
    try:
        if r is None:
            r = 解(q)
        try:
            r0 = _解0(q)
            if r0.get('status') == 'ok' and r0.get('value') is not None:
                答們.append(('主程式', r0['value']))
        except Exception:
            pass
        答們 += 族掃全(q)
    finally:
        _搶答中[0] = False
        _末w[0] = w0
    return (答們, r.get('value') if r and r.get('status') == 'ok' else None)
_取自覆寫 = {}

def _解0(q):
    _生字覆寫.clear()
    for _ in range(4):
        try:
            if not _規事.啟用():
                return _解內(q)
            with _規事.收集(True) as 事件:
                r = _解內(q)
            _規事.接(事件)
            return r
        except _翻 as e:
            _生字覆寫[e.args[0]] = e.args[1]
    _生字覆寫.clear()
    return {'status': 'refuse', '路由': '英文讀解', '過程': [], '推測': False, '拒因': '生字方向翻來翻去'}
_末w = [None]
_四類 = (('給', '給'), ('取自', '拿'), ('失去', '失去'), ('得到', '得到'))

def _生字四類(q, r0, L):
    過 = {}
    for 名, 覆 in _四類:
        _生字覆寫.clear()
        _生字覆寫[L] = 覆
        try:
            r = _解內(q)
        except _翻:
            continue
        w = _末w[0]
        gs = [g for g in getattr(w, '生字', []) if g['動'] == L]
        if r['status'] == 'ok' and gs and (r['value'] >= 0) and all((g.get('a值') is None or g['a值'] > 0 for g in gs)) and (not any((x.startswith('【丟失】') for x in r['過程']))):
            過[名] = r
    _生字覆寫.clear()
    候名 = [x[0] for x in _四類]
    值們 = {r['value'] for r in 過.values()}
    if len(值們) == 1:
        名 = sorted(過)[0] if len(過) > 1 else next(iter(過))
        r = r0 if r0['status'] == 'ok' and r0['value'] in 值們 else 過[名]
        行 = f"【推測：生字四類】生字 {L} 候選 {'／'.join(候名)}，能過的：{'、'.join(過)}" + ('（只剩一類 → 採用）' if len(過) == 1 else '（各類答案相同）')
        r = dict(r, 過程=list(r['過程']) + [行], 推測=True)
        r['推測帳'] = list(r.get('推測帳', [])) + [dict(種類='生字四類', 候選=候名, 選=sorted(過), 行=行)]
        return r
    if len(值們) > 1:
        if r0['status'] == 'ok' and r0['value'] in 值們 and any(('【推測：結構＋上位詞】' in x for x in r0['過程'])):
            行 = f"【推測：生字四類】生字 {L} 能過的有 {'、'.join(過)}（答案不同），照結構＋上位詞一致的那個"
            r = dict(r0, 過程=list(r0['過程']) + [行], 推測=True)
            r['推測帳'] = list(r.get('推測帳', [])) + [dict(種類='生字四類', 候選=候名, 選=['結構＋上位詞'], 行=行)]
            return r
        return {'status': 'refuse', '路由': '英文讀解', '過程': list(r0['過程']) + [f"沒答：生字 {L} 四類候選有 {len(過)} 類能過且答案不同（{'、'.join(過)}）"], '推測': False, '拒因': f"生字 {L} 方向多解（{'、'.join(過)}）"}
    return r0

def _A28事件比較(w, 問, 丟):
    if not _A28開('事件比較問'):
        return False
    if any((not x.startswith('【未用') for x in 丟)):
        return False
    if not re.fullmatch('(?i)how many more [a-z ]+? than [a-z ]+? (?:did|does|do) [a-z]+ [a-z]+\\?', 問.strip()):
        return False
    return any((re.match('所求：(\\S+) (\\S+) 的 [^−]+ − \\1 \\2 的 ', x) for x in w.過程))
_十二晉升族 = (('晉升時點差', '所求：\\S+ 的 .+ 前後兩個時點的差（'), ('晉升事件差', '所求：(\\S+) (\\S+) 的 [^−]+ − \\1 \\2 的 '), ('晉升件數積', '所求：.+ 件數 × 每 \\S+ 的 '), ('晉升分組除', '所求：每 \\S+ 的 .+ = .+ ÷ '), ('晉升取邊界', '所求：能裝滿的 \\S+ 數＝最大的整數 t'))

def _十二捨去(w, 目, v, 問, 解):
    if not 十二開('捨去餘數') or not (isinstance(目, tuple) and 目[0] == '商'):
        return None
    if _倍問as開() and re.search('\\bhow many times as (?:many|much)\\b', 問, re.I):
        return None
    物 = None
    for x in reversed(w.過程):
        m = re.match('所求：每 \\S+ 的 (.+?) = ', x)
        if m:
            物 = m.group(1)
            break
    if 物 is None:
        m = re.search('\\bhow many ([a-z][a-z\\-]*)', 問, re.I)
        if m and m.group(1).lower() not in ('would', 'will', 'does', 'did', 'do', 'can', 'could', 'should', 'are', 'is', 'were', 'was'):
            物 = m.group(1)
    if 物 is None:
        return None
    try:
        from 常識 import 集合 as _S
        r = _S.屬性(_頭(_物(物)), '可分')
    except Exception:
        return None
    值0 = r.get('值')
    if 值0 == '是':
        return None
    if 值0 != '否' and (not re.search('\\bhow many\\b', 問, re.I)):
        return None
    整 = Fraction(v.numerator // v.denominator)
    try:
        a, b = (_求(目[1], 解), _求(目[2], 解))
        餘 = a - 整 * b
    except Exception:
        餘 = v - 整
    依 = r.get('句', '')
    if 值0 == '否':
        w.寫(f'【捨去餘數 {餘}】{物} 不可分（{依}），平分分不完就捨去：{v} → {整}')
    else:
        w.寫(f'【推測】【捨去餘數 {餘}】{物} 查不到可不可分（{依}），問句 how many 當可數物：{v} → {整}')
    return 整

def _十二晉升(w, 丟):
    if any((not x.startswith('【未用') for x in 丟)):
        return False
    for 名, 樣 in _十二晉升族:
        if 名 == '晉升分組除' and _三六開('三六分剩不晉升') and any((re.search('\\b(?:the rest|the remaining|the remainder|what was left|the leftovers?)\\b', x) for x in w.過程)):
            continue
        if 十二開(名) and any((re.match(樣, x) for x in w.過程)):
            w.寫(f'（主答欄晉升：{名[2:]}族只有【未用：干擾】，已驗錯 ≤ 救的 1/10）')
            return True
    return False
十三族們 = ('動詞比較', '晉升動詞加總', '晉升S的X', '省略ones', '上下車', '時段分帳', '需要已有', '全程剩下', '上位合計', '一盒的量', '時間片語while')

def 十三開(x):
    return 開('帳本') and 開(x) and (os.environ.get('英文讀解_十三任', '1') != '0')

def _十三量值(w, q):
    if len(q) == 1:
        (k, c), = q.items()
        if k != 1 and c == 1 and (k in w.字):
            return Fraction(w.字[k])
    return None

def _十三挑(w, 主, 篩, 尾):
    尾 = 尾.strip()
    if not 尾:
        return None
    m = re.fullmatch('(?:from|to) (?:his |her |their |the |a |an )?(?:best )?(?P<r>[a-z]+)', 尾)
    if m:
        R = m.group('r')
        選 = [e for e in 篩 if e.get('對方') == R]
        選 += [e for e in w.帳.事 if e['主'] == R and e.get('對方') == 主 and (e['類'] in ('-', '離')) and (e not in 選)]
        return 選 or None
    詞 = [x for x in 尾.split() if x not in ('a', 'an', 'the')]
    if not 詞:
        return None
    樣 = '(\\d+(?:\\.\\d+)?) (?:[a-z\\-]+ ){0,3}?' + ' '.join(('(?:(?:a|an|the) )?' + re.escape(x) for x in 詞)) + '\\b'
    文 = getattr(w, '十三全文', '')
    數們 = {Fraction(x) for x in re.findall(樣, 文)}
    if len(數們) != 1:
        return None
    選 = [e for e in 篩 if _十三量值(w, e['量']) in 數們]
    return 選 if len(選) == 1 else None

def _十三動詞比較(w, tl):
    B = w.帳
    m = re.fullmatch("how (?:many|much) more (?:(?P<x>[a-z][a-z\\- ]*?) )?(?:did|does|do|will) (?P<s>he|she|they|i|we|you|[A-Z][a-z]+) (?P<v1>[a-z]+)(?P<t1>(?: [a-z']+)*?) than (?:(?:those|that|what|the ones?) )?(?:(?:that|which) )?(?:(?P<s2>he|she|they|i|we|you|[A-Z][a-z]+) )?(?P<v2>[a-z]+)(?P<t2>(?: [a-z']+)*?)\\??", tl)
    if not m:
        return None
    主 = _主(w, m.group('s'))
    x = _物(m.group('x')) if m.group('x') else None
    if x in ('money',):
        x = 'dollar'

    def 同物(e):
        return x is None or e['物'] == x or _頭(e['物']) == _頭(x) or (x == 'dollar' and _頭(e['物']) in ('dollar', 'money'))
    L1 = _lem(m.group('v1'))
    篩1 = [e for e in B.事 if e['主'] == 主 and (_同動(e['動'], L1) or e['動'] == L1) and 同物(e)]
    v2 = m.group('v2')
    if v2 in ('did', 'does', 'do'):
        a = _十三挑(w, 主, 篩1, m.group('t1'))
        全 = 篩1 + [e for e in B.事 if e['主'] != 主 and e.get('對方') == 主 and 同物(e)]
        b = _十三挑(w, 主, 全, m.group('t2'))
        if a is None:
            a = _十三挑(w, 主, 全, m.group('t1'))
        說 = f"{m.group('v1')}{m.group('t1')} 對 {m.group('v1')}{m.group('t2')}"
    else:
        L2 = _lem(v2)
        a = 篩1 or None
        b = [e for e in B.事 if e['主'] == 主 and (_同動(e['動'], L2) or e['動'] == L2) and 同物(e)] or None
        說 = f'{L1} 對 {L2}'
    if not a or not b or any((e in b for e in a)):
        return None
    總a, 總b = ({}, {})
    for e in a:
        總a = 加(總a, e['量'])
    for e in b:
        總b = 加(總b, e['量'])
    w.寫(f"所求：動詞比較（{主}；{說}）：({' + '.join((_顯式(e['量'], w) for e in a))}) − ({' + '.join((_顯式(e['量'], w) for e in b))})")
    return 加(總a, 總b, -1)

def _三三起量晉升(w, 丟):
    if not _三三開('三三晉升起量') or not 丟 or any((not x.startswith('【未用') for x in 丟)):
        return False
    所 = [x for x in w.過程 if x.startswith('所求：')]
    if len(所) != 1 or not re.match('所求：動詞加總（[^）]*）：n\\d+\\(\\d+(?:\\.\\d+)?\\)$', 所[0]):
        return False
    沒用 = re.findall('【未用：干擾】數字 (\\d+(?:\\.\\d+)?)', '\n'.join(丟))
    起量 = {m.group(1) for x in w.過程 for m in [re.match('短句：\\S+ 有 [^：]+：s\\d+ = n\\d+\\((\\d+(?:\\.\\d+)?)\\)$', x)] if m}
    return bool(沒用) and all((v in 起量 for v in 沒用)) and (not _三三每件沒用(w, 丟))

def _三三每件沒用(w, 丟):
    if not _三三開('三三晉升每'):
        return False
    全 = getattr(w, '十三全文', '') or ''
    每名 = {_單(m.group(1)) for m in re.finditer('(?i)\\b(?:each|every|per)\\s+(?:of\\s+(?:his|her|their|the|its|my)\\s+)?([a-z]+)', 全)}
    if not 每名:
        return False
    問句 = 題文正規.切句(全.strip(), '舊無問號')[-1]
    問每 = {_單(m.group(1)) for m in re.finditer('(?i)\\b(?:each|every|per|a)\\s+([a-z]+)\\s*\\?', 問句)}
    for x in re.findall('【未用：干擾】數字 (\\d+(?:\\.\\d+)?)', '\n'.join(丟)):
        for m in re.finditer(f'(?<![\\d.]){re.escape(x)}\\s+([a-z]+)', 全):
            件 = _單(m.group(1))
            if re.match('\\s+(?:per|a|an|each|every)\\s+[a-z]+', 全[m.end():]):
                continue
            if 件 in 每名 and 件 not in 問每 and (len(re.findall(f'(?i)(?<![\\d.])\\d+(?:\\.\\d+)?\\s+{re.escape(m.group(1))}\\b', 全)) < 2):
                return True
    return False
_十三排 = re.compile('子集分割|（率 |平分給|【推測】|改寫|承諾|隱含變化|【缺常識】|【預設】|只當修飾|未知量 set|生字')

def _十三晉升(w, 丟):
    if any((not x.startswith('【未用') for x in 丟)):
        return False
    所 = [x for x in w.過程 if x.startswith('所求：')]
    if len(所) == 1 and 所[0].startswith('所求：上下車（got ') and (' − ' in 所[0]) and 十三開('上下車'):
        w.寫('（主答欄晉升：上下車相減族，上車數在式子裡抵銷，【未用】是代數抵銷）')
        return True
    if len(所) != 1 or any((_十三排.search(x) for x in w.過程)):
        return False
    if re.search('how (?:many|much) [a-z\\- ]+ and [a-z\\- ]+ (?:do|does|did|are|were|will)\\b', getattr(w, '問文', ''), re.I):
        return False
    if _三三起量晉升(w, 丟):
        w.寫('（主答欄晉升：動詞加總問事件量，沒用到的數都是起量（讀英文三三））')
        return True
    名 = None
    if 十三開('晉升動詞加總') and re.match('所求：(?:動詞(?:加總|比較)|\\S+ \\S+ 時段比較)', 所[0]):
        名 = '動詞加總'
        if _三三每件沒用(w, 丟):
            名 = None
    m = re.match('所求：(\\S+) 的 (.+)（(?:現在|起點)）$', 所[0])
    if 十三開('晉升S的X') and m and (m.group(1) != 'they') and (' of ' not in m.group(2)):
        頭 = _頭(m.group(2))
        沒用 = {Fraction(x) for x in re.findall('【未用：干擾】數字 (\\d+(?:\\.\\d+)?)', '\n'.join(丟))}
        if not any((_十三量值(w, e['量']) in 沒用 and (e['主'] == m.group(1) or 頭 in e['物'].split() or _頭(e['物']) == 頭) for e in w.帳.事)):
            名 = 'S 的 X'
    if 名:
        w.寫(f'（主答欄晉升：{名}族只有【未用：干擾】、過程乾淨，已驗錯 ≤ 救的 1/10）')
        return True
    return False
_十九排 = re.compile('子集分割|（率 |平分給|【推測】|改寫：|句面改寫|承諾|隱含變化|【缺常識】|只當修飾|未知量 set|生字|換算連結')
_二十序詞 = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10, 'last': 0}

def _二十核對數(w, 丟):
    if not 開('二十核對數'):
        return 丟
    主們 = {主 for 主, _ in _帳(w).帳}
    留 = []
    for x in 丟:
        m = re.match('【未用：干擾】數字 (\\d+) 沒被答案用到', x)
        核 = None
        if m:
            n = int(m.group(1))
            for y in w.過程:
                r = re.match('短句：每 1 (\\S+) 有 (\\d+) (\\S+)（率 ', y)
                if not r or int(r.group(2)) != n:
                    continue
                Y = r.group(3)
                序 = {_二十序詞[p.split()[0]] for p in 主們 if len(p.split()) == 2 and p.split()[1] == Y and (p.split()[0] in _二十序詞)}
                if 序 and 序 == set(range(1, n + 1)):
                    核 = f'【核對】數字 {n}＝{Y} 的件數（first～第 {n} 件都在帳上），只做核對'
                    break
        if 核:
            w.寫(核)
        else:
            留.append(x)
    return 留

def _二十同主事件沒用(w, 丟):
    if not 開('二十同主事件'):
        return False
    所 = []
    for x in w.過程:
        m = re.match('所求：(\\S+) 的 (.+?)（', x)
        if m:
            所.append((m.group(1), m.group(2).split()[0]))
    if not 所:
        return False
    別帳 = _去處別帳值(w)
    for v0 in re.findall('【未用：干擾】數字 (\\d+(?:\\.\\d+)?)', '\n'.join(丟)):
        if Fraction(v0) in 別帳:
            continue
        for x in w.過程:
            m = re.match('短句：(\\S+) .*?n\\d+\\(' + re.escape(v0) + '\\) (\\S+).*（[得失]）', x)
            if m and any((_單(m.group(2)) == _單(物) for 主, 物 in 所)):
                return True
            m2 = re.match('短句：(\\S+) .*?n\\d+\\(' + re.escape(v0) + '\\) (.+?)（[得失]）', x)
            if m2 and 開('二六事件沒進帳'):
                事物 = _二六形容.sub('', m2.group(2).strip()).split()
                for 主, 物 in 所:
                    if 主 != m2.group(1) or not 事物:
                        continue
                    a, b = (_單(物), _單(事物[-1]))
                    if _二六簡稱(a, b) or (a != b and _是下位(a, b)) or (len(事物) > 1 and a in {_單(t) for t in 事物[:-1]}):
                        return True
    return False

def _二十不答(w, v, 丟):
    if not 開('二十通報守'):
        return ''
    try:
        if Fraction(v) < 0:
            return '答案為負'
    except Exception:
        pass
    沒用 = {Fraction(x) for x in re.findall('【未用：干擾】數字 (\\d+(?:\\.\\d+)?)', '\n'.join(丟))}
    值們 = {Fraction(x) for x in getattr(w, '字', {}).values() if isinstance(x, (int, Fraction))}
    if 值們 and 值們 <= 沒用:
        return '答案沒用到題目裡任何一個數'
    for x in w.過程:
        m = re.match('短句：（子集分割）.* = (\\d+(?:\\.\\d+)?)$', x)
        if m and Fraction(m.group(1)) in 沒用:
            return '子集分割的數沒用到'
    if _二十同主事件沒用(w, 丟):
        return '沒用到的數是同單位的事件（記到別名物上），答案多半是起點值'
    全文 = getattr(w, '十三全文', '') or ''
    for v0 in re.findall('【未用：干擾】數字 (\\d+(?:\\.\\d+)?)', '\n'.join(丟)):
        for x in w.過程:
            m = re.match('短句：\\S+ 有 ([a-z]+(?: each)?)：.*n\\d+\\(' + re.escape(v0) + '\\)', x)
            if m and (m.group(1).endswith(' each') or re.search('\\b(?:each|every) ' + re.escape(_單(m.group(1))) + '\\b', 全文, re.I)):
                return '沒用到的數是「每個 Y」的件數，率沒讀成乘法'
    if re.search('how (?:many|much) [a-z\\- ]+ and [a-z\\- ]+ (?:do|does|did|are|were|will|would|is|was|have|has)\\b', getattr(w, '問文', ''), re.I) and (not any((x.startswith('所求：') and ' + ' in x for x in w.過程))):
        return '問句問兩樣合計，所求只有一樣'
    return ''

def _十九物相關(a, b):
    A, B = (set(a.split()), set(b.split()))
    return bool(A) and bool(B) and (A <= B or B <= A)

def _十九干擾物(w, 丟):
    所 = [x for x in w.過程 if x.startswith('所求：')]
    if not 所:
        return False
    所物 = []
    for x in 所:
        m = re.match('所求：(\\S+) 的 (.+)（(?:現在|起點)）$', x)
        if not m or m.group(1) == 'they':
            return False
        所物.append(m.group(2))
    if re.search('how (?:many|much) [a-z\\- ]+ and [a-z\\- ]+ (?:do|does|did|are|were|will|would)\\b', getattr(w, '問文', ''), re.I):
        return False
    沒用 = re.findall('【未用：干擾】數字 (\\d+(?:\\.\\d+)?)', '\n'.join(丟))
    if not 沒用 or len(沒用) != len(丟):
        return False
    for v in 沒用:
        物們 = []
        for x in w.過程:
            if not x.startswith('短句：') or not re.search('n\\d+\\(' + re.escape(v) + '\\)', x):
                continue
            m = re.search(' 有 (.+?)：', x) or re.search('n\\d+\\(' + re.escape(v) + '\\) (.+?)（[得失]）', x)
            if not m or not m.group(1).strip():
                return False
            物們.append(m.group(1).strip())
        if not 物們 or any((_十九物相關(o, p) for o in 物們 for p in 所物)):
            return False
    return True

def _二一S的X(w, 丟):
    if not 開('二一S的X'):
        return False
    所 = [x for x in w.過程 if x.startswith('所求：')]
    if len(所) != 1:
        return False
    m = re.match('所求：(\\S+) 的 (.+)（(?:現在|起點)）$', 所[0])
    if not m or m.group(1) == 'they':
        return False
    if re.search('how (?:many|much) [a-z\\- ]+ and [a-z\\- ]+ (?:do|does|did|are|were|will|would)\\b', getattr(w, '問文', ''), re.I):
        return False
    if _十九丟事件(丟):
        return False
    v = getattr(w, '_二一v', None)
    if v is not None and _二十不答(w, v, 丟):
        return False
    return True
_二三they唯一 = re.compile('【推測】(?:問句的 )?they ?[＝：] ?帳上(?:唯一|只有 .+ 一個主人)|【推測】@[a-z ]+ ＝ 前文沒寫名字的場所（帳上唯一的場）$|短句：（列量時尾：各段的時間片語只當修飾，量照列）$|短句：（句首狀語「[^」]*」只當場景／時間修飾）$')

def _二三點名物(w, 丟):
    if not 開('二三點名物'):
        return False
    if _十九丟事件(丟):
        return False
    v = getattr(w, '_二一v', None)
    if v is None or _二十不答(w, v, 丟):
        return False
    問 = getattr(w, '問文', '') or ''
    Q = set()
    for t in re.findall('[a-z]+', 問.lower()):
        Q.add(t)
        Q.add(_單(t))
    沒用 = {Fraction(x) for x in re.findall('【未用：干擾】數字 (\\d+(?:\\.\\d+)?)', '\n'.join(丟))}
    if not 沒用:
        return False

    def 物們(n):
        out = []
        for x in w.過程:
            if not x.startswith('短句：') or not re.search('n\\d+\\(' + re.escape(str(n)) + '\\)', x):
                continue
            m = re.search(' 有 (.+?)：', x) or re.search('n\\d+\\(' + re.escape(str(n)) + '\\) (.+?)（[得失]）', x)
            if not m or not m.group(1).strip():
                return None
            out.append(m.group(1).strip())
        return out or None
    用們 = {Fraction(x) for x in getattr(w, '字', {}).values() if isinstance(x, (int, Fraction))} - 沒用
    if not 用們:
        return False
    用物 = []
    for n in 用們:
        os_ = 物們(n)
        if not os_:
            return False
        for o in os_:
            if any((t not in Q for t in o.split() if t != 'of')):
                return False
            用物.append(o)
    for n in 沒用:
        os_ = 物們(n)
        if not os_:
            關 = [x for x in w.過程 if x.startswith('短句：') and re.search('[−+] ' + re.escape(str(n)) + '$', x)]
            if 關 and all(((m := re.match('短句：(\\S+) 的 .+ = 【\\S+】 [−+] ', x)) and m.group(1) not in Q for x in 關)) and (not any((re.search('n\\d+\\(' + re.escape(str(n)) + '\\)', x) for x in w.過程))):
                continue
            return False
        for o in os_:
            if all((t in Q for t in o.split() if t != 'of')):
                return False
            if any((_十九物相關(o, p) for p in 用物)):
                return False
    return True
_十九族們 = (('帳本干擾物', _十九干擾物), ('S 的 X（現在）', _二一S的X), ('點名物干擾', _二三點名物))
_二三容they族 = {'點名物干擾'}
_十九分母 = {'half': 2, 'halves': 2, 'third': 3, 'quarter': 4, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10}

def _十九分數(w, F):
    s = F.strip().lower()
    if s == 'half':
        return Fraction(1, 2)
    m = re.fullmatch('(one|a|\\d+)-([a-z]+?)s?', s)
    if not m or m.group(2) not in _十九分母:
        return None
    d = _十九分母[m.group(2)]
    if m.group(1) in ('one', 'a'):
        return Fraction(1, d)
    return ('名', 乘(_說數(w, m.group(1)), Fraction(1, d)))

def _十九帳():
    if not hasattr(_十九帳, '快'):
        import json
        try:
            _十九帳.快 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '英文階梯', '晉升族帳.json'), encoding='utf-8'))
        except Exception:
            _十九帳.快 = {}
    return _十九帳.快
_三十問比較 = re.compile('(?i)\\bhow (?:many|much) (?:more|fewer|less)\\b|\\bthan\\b')

def _晉升收緊(w, 丟, 族排=True, 容they=False):
    if _三九開('三九連字物'):
        全文9 = getattr(w, '十三全文', '') or ''
        mq9 = re.search('\\bhow many ([a-z]+)\\b', getattr(w, '問文', '') or '', flags=re.I)
        if 全文9 and mq9:
            for n in re.findall('【未用：干擾】數字 (\\d+(?:\\.\\d+)?)', '\n'.join(丟 or [])):
                for m in re.finditer(f'(?<![\\d.]){re.escape(n)} ([A-Za-z]+)-[A-Za-z]+\\b', 全文9):
                    if _單(m.group(1)) == _單(mq9.group(1)):
                        return f'沒用到的數 {n} 接連字物 {m.group(0)}（前半是所問的 {mq9.group(1)}），不是干擾'
    if _三八開('三八晉升轉手'):
        mP = re.search('\\b(?:does|did|do|will|would|can) ([A-Z][a-z]+) (?:have|own|get|keep|hold|end up)\\b', getattr(w, '問文', '') or '')
        全文 = getattr(w, '十三全文', '') or ''
        if mP and 全文:
            for n in re.findall('【未用：干擾】數字 (\\d+(?:\\.\\d+)?)', '\n'.join(丟 or [])):
                for 句 in 題文正規.切句(EJ.數字詞(全文), '舊'):
                    P0 = mP.group(1)
                    if re.search(f'(?<![\\d.]){re.escape(n)}(?![\\d.])', 句) and (not 句.rstrip().endswith('?')) and re.search(f'\\b(?:to|from) {P0}\\b|\\b(?:gives|gave|hands|handed|sends|sent|lends|lent|pays|paid) {P0}\\b', 句):
                        return f'沒用到的數 {n} 在提到 {mP.group(1)} 的句子裡（轉手事件），不是干擾'
            for 句 in 題文正規.切句(EJ.數字詞(全文), '舊'):
                if re.search(f'\\b{mP.group(1)} (?:has|had|have|owns|owned|got|collected) \\d+(?:\\.\\d+)? (?:fewer|more|less)\\b', 句) and ' than ' not in 句:
                    return f'{mP.group(1)} 的量是省略 than 的比較（相對量），不是絕對量'
    if 開('三十比較向') and _三十問比較.search(getattr(w, '問文', '') or '') and (not any((x.startswith('所求：') and re.search('−|差|比較', x) for x in w.過程))) and (sum((x.startswith('所求：') for x in w.過程)) < 2):
        return '問句有比較詞，晉升族沒處理比較方向'
    if 開('三十合計向'):
        所 = [x for x in w.過程 if x.startswith('所求：')]
        全文 = getattr(w, '十三全文', '') or ''
        問文 = getattr(w, '問文', '') or ''
        未用 = re.findall('【未用：干擾】數字 (\\d+(?:\\.\\d+)?)', '\n'.join(丟 or []))
        if len(所) == 1 and (not re.search('[+＋×*]', 所[0])) and 丟 and re.search('(?i)\\b(?:in all|in total|altogether|total|combined|together|both)\\b', 問文):
            mq = re.search('(?i)\\bhow (?:many|much) (?:[a-z-]+ ){0,3}?([a-z-]+) (?:are|is|were|was|do|does|did|have|has|had|will|can)\\b', 問文)
            頭 = _單(mq.group(1).lower()) if mq else None
            同頭 = bool(頭) and any((_單(t.lower()) == 頭 for v0 in 未用 for 段 in re.findall('(?i)(?<![\\d.])' + re.escape(v0) + '((?: [a-z-]+){1,3})', 全文) for t in 段.split()))
            if 同頭 or re.search('(?i)\\b(?:every|each|per)\\b', 全文):
                return '問句要合計，所求只有一樣'
        別帳 = _去處別帳值(w)
        for v0 in 未用:
            if Fraction(v0) in 別帳:
                continue
            if re.search('(?i)(?<![\\d.])' + re.escape(v0) + ' (?:more|extra|additional)(?=\\s*(?:[.,;!?]|$|(?:the|this|that|next|last|on|in|at|after|later|to|for|from|during)\\b))', 全文):
                return '沒用到的數是 N more（同物事件）'
    if 開('三二件非單位'):
        全文 = getattr(w, '十三全文', '') or ''
        mq = re.search('(?i)\\bhow (?:many|much) (?:[a-z-]+ ){0,3}?([a-z-]+) (?:are|is|were|was|do|does|did|have|has|had|will|can)\\b', getattr(w, '問文', '') or '')
        頭 = _單(mq.group(1).lower()) if mq else None
        for v0 in re.findall('【未用：干擾】數字 (\\d+(?:\\.\\d+)?)', '\n'.join(丟 or [])):
            for mc in re.finditer('(?i)(?<![\\d.])' + re.escape(v0) + ' ([a-z]+) of (?:(?:the|his|her|their) )?([a-z]+)', 全文):
                if 頭 and _單(mc.group(2).lower()) == 頭 and (_單(mc.group(1).lower()) != 頭) and (not re.search(f'(?i)\\b{re.escape(mc.group(1))}\\b', getattr(w, '問文', '') or '')):
                    return '沒用到的數是所求物的容器數（每件幾個沒給）'
    if _四四開('四四單價沒進帳'):
        所錢 = any((x.startswith('所求：') and re.search('dollar|cent|money|\\$', x) for x in w.過程))
        if 所錢:
            全10 = getattr(w, '十三全文', '') or ''
            程10 = '\n'.join((str(x) for x in w.過程))
            for v10 in re.findall('\\$(\\d+(?:\\.\\d+)?)|(?<![\\d.])(\\d+(?:\\.\\d+)?) (?:dollars?|cents?)\\b', 全10):
                v10 = v10[0] or v10[1]
                if not re.search(f'(?<![\\d.]){re.escape(v10)}(?![\\d])', 程10):
                    return f'價錢 {v10} 沒進帳（單價／價錢被讀丟）'
    if os.environ.get('英文讀解_七七錢幣漏算', '1') == '1':
        問11 = getattr(w, '問文', '') or ''
        if re.search('(?i)\\bhow much\\b|\\bhow many (?:cents|dollars)\\b|\\bin (?:cents|dollars)\\b', 問11) and (not re.search('(?i)\\bhow many (?:(?:more|fewer) )?(?:pennies|penny|nickels?|dimes?|quarters?|coins?)\\b', 問11)):
            全11 = EJ.數字詞(getattr(w, '十三全文', '') or '')
            for v11 in re.findall('【未用：干擾】數字 (\\d+(?:\\.\\d+)?)', '\n'.join(丟 or [])):
                m11 = re.search('(?i)(?<![\\d.$])' + re.escape(v11) + ' (?:(?:shiny|old|new|silver|gold|copper|state|more|extra) )?(pennies|penny|nickels?|dimes?|quarters?|half[- ]dollars?)\\b(?! of\\b)', 全11)
                if m11:
                    return f'沒用到的數 {v11} 是錢幣枚數（{m11.group(1)}），問的是錢 → 面額沒換算進帳'
    for x in w.過程:
        m = re.match('所求：\\S+ 的 (.+)（', x)
        if m and re.match('(?:each|every) ', m.group(1)) and 開('二十每物不晉升'):
            return '所求物是 each／every X'
    if 族排 and _二十同主事件沒用(w, 丟):
        return '沒用到的數是同單位的事件'
    if 族排 and any((_十九排.search(x) and (not (容they and _二三they唯一.match(x))) for x in w.過程)):
        return '過程不乾淨（_十九排）'
    if _三三每件沒用(w, 丟):
        return '沒用到的數是 each／every 的件數（讀英文三三）'
    if _三三預設零沒用(w, 丟):
        return '所求帳起點是預設 0、又有沒用到的數（讀英文三三）'
    return ''

def _三三預設零沒用(w, 丟):
    if not _三三開('三三預設零') or not 丟 or (not any((x.startswith('【未用') for x in 丟))):
        return False
    預 = [m for x in w.過程 for m in [re.match('【預設】(\\S+) 的 (.+?) 起點沒說，預設 0', x)] if m]
    if not 預:
        return False
    物們 = [({_單(t) for t in m.group(2).split()}, m.group(1).lstrip('@').lower()) for m in 預]
    求 = next((m for x in w.過程 for m in [re.match('所求：(\\S+) 的 ([a-z ]+?)（', x)] if m), None)
    if 求:
        求物 = {_單(t) for t in 求.group(2).split()}
        物們 = [(物, 主) for 物, 主 in 物們 if 物 == 求物] or 物們
    全 = getattr(w, '十三全文', '') or ''
    if not 求:
        問詞 = {_單(t) for t in re.findall('[a-z]+', 題文正規.切句(全.strip(), '舊無問號')[-1].lower())}
        物們 = [(物, 主) for 物, 主 in 物們 if 物 <= 問詞] or 物們
    for v in re.findall('【未用：干擾】數字 (\\d+(?:\\.\\d+)?)', '\n'.join(丟)):
        for m in re.finditer(f'(?<![\\d.]){re.escape(v)}((?: [A-Za-z-]+){{1,3}})', 全):
            詞 = [t.lower() for t in m.group(1).split()]
            句 = re.split('[.?!]\\s', 全[:m.start()])[-1].lower()
            if 詞[0] in ('more', 'extra', 'additional') or any((物 <= {_單(t) for t in 詞} and re.search(f"\\b{re.escape(主)}\\b(?!'s)", 句) for 物, 主 in 物們)):
                return True
    return False

def _十九候選(w, 丟):
    if not 開('十九晉升') or not 丟 or any((not x.startswith('【未用：干擾】') or '【通報：' in x for x in 丟)):
        return None
    if _三七開('三七率未用不晉升'):
        率們 = {m.group(1) for x in w.過程 for m in [re.match('短句：速率 (\\d+(?:\\.\\d+)?)\\b', str(x))] if m}
        if 率們 & set(re.findall('【未用：干擾】數字 (\\d+(?:\\.\\d+)?)', '\n'.join(丟))):
            return None
    收 = _晉升收緊(w, 丟)
    if 收 and (not 開('二三點名物') or _晉升收緊(w, 丟, 容they=True)):
        return None
    for 名, f in _十九族們:
        if 收 and 名 not in _二三容they族:
            continue
        try:
            if f(w, 丟):
                return 名
        except Exception:
            return None
    return None

def _十九晉升(w, 丟):
    名 = _十九候選(w, 丟)
    if not 名:
        return False
    d = _十九帳().get(名) or {}
    救, 錯 = (int(d.get('救', 0)), int(d.get('錯', 0)))
    少, 比, 模式 = _晉升門檻()
    if 救 >= 少 and 錯 <= 救 * 比:
        w.寫(f'（主答欄晉升：{名}族只有【未用：干擾】，通報欄實測 {救} 救／{錯} 錯，達「救 ≥ {少}、錯 ≤ 救×{比}」）')
        return True
    if 模式 == '通報' and 錯 <= 救 * 比:
        w.寫(f'（主答欄・通報：{名}族樣本少（{救} 救／{錯} 錯，未滿最少救 {少}），照答；答錯請回報，錯例會進族帳）')
        return True
    if 錯 > 救 * 比:
        w.寫(f"（晉升反饋：{名}族錯太多（{救} 救／{錯} 錯 > 救×{比}），留通報欄；錯例：{str(d.get('量', ''))[:160]}）")
    return False

def _晉升門檻():
    if not hasattr(_晉升門檻, '快'):
        import json
        try:
            d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '英文階梯', '晉升門檻.json'), encoding='utf-8'))
            _晉升門檻.快 = (int(d.get('最少救', 10)), float(d.get('錯救比上限', 0.1)), str(d.get('模式', '通報')))
        except Exception:
            _晉升門檻.快 = (10, 0.1, '通報')
    return _晉升門檻.快
_十三時段字 = '(?i:morning|afternoon|evening|night|day|monday|tuesday|wednesday|thursday|friday|saturday|sunday)'

def _十三量(w, n):
    if re.fullmatch('some(?: more)?', n):
        a = w.新('a')
        w.寫(f'短句：未知量 set {a}（{n}）')
        return 變(a)
    return _字(w, n)

def _十三上下車(w, t):
    if not 十三開('上下車'):
        return False
    B = _帳(w)
    m = re.fullmatch('(?:(?:At|On|In|After) (?:the |a )?[a-z][a-z ]*?,? )?(?P<n1>' + _NUM + '|some) (?:more )?(?P<x>[a-z][a-z\\-]*) got (?P<p1>on|off)(?: (?:the |a )?[a-z]+)?,? (?:while|and) (?P<n2>' + _NUM + '|some more|some) (?:more )?(?:(?P<x2>[a-z][a-z\\-]*) )?got (?P<p2>on|off)(?: (?:the |a )?[a-z]+)?', t)
    if m and m.group('p1') != m.group('p2') and (not m.group('x2') or _頭(_物(m.group('x2'))) == _頭(_物(m.group('x')))):
        物 = _物(m.group('x'))
        持 = sorted({k for k in B.帳 if k[1] == 物 or _頭(k[1]) == _頭(物)})
        if len(持) != 1:
            return False
        主, 帳物 = 持[0]
        for n, p in ((m.group('n1'), m.group('p1')), (m.group('n2'), m.group('p2'))):
            量 = _十三量(w, n)
            _事件(w, 主, 帳物, 'get ' + p, 量, '+' if p == 'on' else '-')
            B.事[-1]['十三向'] = p
        w.寫(f"短句：（上下車：{主} 的 {帳物} 上車 {(m.group('n1') if m.group('p1') == 'on' else m.group('n2'))}、下車 {(m.group('n2') if m.group('p2') == 'off' else m.group('n1'))}）")
        return True
    m = re.fullmatch('(?:Then|Now|After that|Finally),? there (?:were|are|was|is) (?P<n>' + _NUM + ') (?P<x>[a-z][a-z\\-]*)(?: altogether| in all| in total| left)? (?:on|in|at) (?:the |a )?(?P<loc>[a-z]+)(?: now)?', t)
    if m:
        物 = _物(m.group('x'))
        持 = sorted({k for k in B.帳 if (k[1] == 物 or _頭(k[1]) == _頭(物)) and any((e['主'] == k[0] for e in B.事))})
        if len(持) != 1 or not any((e.get('十三向') for e in B.事 if e['主'] == 持[0][0])):
            return False
        k = 持[0]
        式 = _字(w, m.group('n'))
        w.eqs.append(加(B.帳[k], 式, -1))
        w.寫(f'短句：（現在）{k[0]} 有 {k[1]}：帳 = {_顯式(式, w)}')
        return True
    return False

def _十三時段(w, t):
    if not 十三開('時段分帳'):
        return False
    項 = '(?:' + _NUM + '|some more|some)(?: more)?(?: [a-z][a-z\\-]*)? (?:in the|on) ' + _十三時段字
    m = re.fullmatch('(?:If )?' + _SUBJ + ' (?P<v>[a-z]+ed|got|sent|ate|made|sold|bought|took|gave|read|wrote|drew|caught|found|won)(?: [a-z]+){0,2}?(?: with)? (?P<r>' + 項 + '(?:,? (?:and )?' + 項 + ')+)', t)
    if not m or len(set(re.findall(_十三時段字, m.group('r')))) < 2:
        return False
    主 = _主(w, m.group('s'))
    物 = None
    for it in re.finditer('(?P<n>' + _NUM + '|some more|some)(?: more)?(?: (?P<x>[a-z][a-z\\-]*))? (?:in the|on) (?P<t>' + _十三時段字 + ')', m.group('r')):
        if it.group('x'):
            物 = _物(it.group('x'))
        if 物 is None:
            return False
        _事件(w, 主, 物, m.group('v'), _十三量(w, it.group('n')), '+' if _動類(m.group('v'), '') in ('+', '到') else '-' if _動類(m.group('v'), '') in ('-', '離') else '?')
        w.帳.事[-1]['十三時'] = it.group('t').lower()
    w.寫(f"短句：（時段分帳：{主} {m.group('v')} 每個時段各一筆）")
    return True

def _十三總數(w, t):
    if not 十三開('時段分帳'):
        return False
    m = re.fullmatch('(?:If )?' + _SUBJ + ' (?P<v>[a-z]+ed|got|sent|ate|made|sold|bought|took|gave|read|wrote|drew|caught|found|won) a total of (?P<n>' + _NUM + ') (?P<x>[a-z][a-z\\-]*)(?: in the ' + _十三時段字 + '| in all| altogether| that day| today)?', t)
    if not m:
        return False
    主 = _主(w, m.group('s'))
    w.十三總 = getattr(w, '十三總', []) + [(主, _lem(m.group('v')), _物(m.group('x')), _字(w, m.group('n')))]
    w.寫(f"短句：（總數：{主} {m.group('v')} 的 {m.group('x')} 全部加起來 = {m.group('n')}）")
    return True
_十三單位 = '(?:lbs?|pounds?|kg|kilograms?|grams?|ounces?|feet|foot|ft|meters?|metres?|miles?|km|kilometers?|inch(?:es)?|yards?|liters?|litres?|gallons?|cups?|dollars?|pieces?|units?)'

def _十三需要(w, t):
    if not 十三開('需要已有'):
        return False
    m = re.fullmatch('(?:If )?' + _SUBJ + ' (?:needs|need|requires|wants) (?P<n>' + _NUM + ') (?:(?P<u>' + _十三單位 + ') )?(?:of )?(?P<x>[a-z][a-z\\- ]*?),? and (?:he|she|they|it|[A-Z][a-z]+) (?:already )?(?:has|have|had|owns) (?:already )?(?P<m>' + _NUM + ')(?: (?P<u2>' + _十三單位 + '))?(?: of (?:it|them|[a-z][a-z\\- ]*))?(?: in (?:storage|stock|the [a-z]+|his [a-z]+|her [a-z]+)| already| left| now| saved)?', t)
    if not m or (m.group('u') or '')[:2] != (m.group('u2') or m.group('u') or '')[:2]:
        return False
    主 = _主(w, m.group('s'))
    物 = _物(m.group('x'))
    需, 有 = (_字(w, m.group('n')), _字(w, m.group('m')))
    w.十三需 = (主, 物, 需, 有)
    w.寫(f'短句：（需要）{主} 需要 {物} = {_顯式(需, w)}；（已有）{主} 有 {物} = {_顯式(有, w)}')
    return True

def _十三全程(w, t):
    if not 十三開('全程剩下'):
        return False
    m = re.fullmatch('(?:If )?(?:[Tt]he |[Aa] |[Aa]n )?(?P<x>[a-z][a-z ]*?) is (?P<n>' + _NUM + ') (?P<u>' + _十三單位 + ') (?:deep|long|high|tall|far|away|wide),? and (?:he|she|they|we|you|i|[A-Z][a-z]+) (?:is|are|am|was|were|has|have) (?:already )?(?:at|gone|walked|climbed|traveled|travelled|reached) (?P<m>' + _NUM + ') (?P<u2>' + _十三單位 + ')(?: [a-z ]+)?', t)
    if not m or m.group('u')[:2] != m.group('u2')[:2]:
        return False
    w.十三程 = (_物(m.group('x')), _字(w, m.group('n')), _字(w, m.group('m')))
    w.寫(f"短句：（全程）{m.group('x')} 全長 = {m.group('n')}；（目前位置）= {m.group('m')}")
    return True
_十三人詞 = {'pupil', 'student', 'child', 'kid', 'people', 'person', 'member', 'worker', 'player', 'camper', 'swimmer', 'runner', 'guest', 'visitor', 'passenger', 'teacher', 'employee'}
_十三性別 = {'boy', 'girl', 'man', 'woman', 'male', 'female', 'gentleman', 'lady'}

def _十三上位合(w, 物們, x):
    try:
        from 常識 import 集合 as _S
    except Exception:
        _S = None
    for o in 物們:
        h = _頭(o)
        if _頭(x) in _十三人詞 and h in _十三性別:
            continue
        try:
            if _S is not None and _S.屬於(h, _頭(x)).get('值') == 1:
                continue
        except Exception:
            pass
        return False
    return True

def 問十三先(w, q):
    t = q.strip().rstrip('?').strip()
    B = getattr(w, '帳', None)
    if B is None:
        B = _帳(w) if getattr(w, '十三需', None) or getattr(w, '十三程', None) else None
    if B is None:
        return None
    if 十三開('動詞比較') and re.match('how (?:many|much) more\\b.* than (?:those |that |what |the ones? )?(?:(?:that|which) )?(?:he|she|they|i|we|you|[A-Z][a-z]+ )?(?:he |she |they )?[a-z]+(?:ed)?\\b', t, re.I) and (getattr(w, '帳', None) is not None):
        tl = t[0].lower() + t[1:] + '?'
        r = _十三動詞比較(w, tl)
        if r is not None:
            return r
    m = re.fullmatch('How many (?P<more>more )?(?P<x>[a-z][a-z\\-]*) got (?P<p>on|off)(?: (?:the |a )?[a-z]+)?(?: at (?:the |a )?[a-z ]+?)?(?: than (?:those |the ones )?(?:that |who )?got (?P<p2>on|off)(?: (?:the |a )?[a-z]+)?)?', t)
    if m and 十三開('上下車'):
        事 = [e for e in B.事 if e.get('十三向')]
        if not 事 or bool(m.group('more')) != bool(m.group('p2')):
            return None
        a = [e for e in 事 if e['十三向'] == m.group('p')]
        總 = {}
        for e in a:
            總 = 加(總, e['量'])
        if m.group('p2'):
            for e in 事:
                if e['十三向'] == m.group('p2'):
                    總 = 加(總, e['量'], -1)
        w.寫(f"所求：上下車（got {m.group('p')}" + (f" − got {m.group('p2')}" if m.group('p2') else '') + '）')
        return 總
    m = re.fullmatch('How many (?P<x>[a-z][a-z\\-]*) did (?P<s>' + _NAME + '|he|she) (?P<v>[a-z]+) in the (?P<t>' + _十三時段字 + ')', t)
    if m and 十三開('時段分帳'):
        主 = _主(w, m.group('s'))
        物 = _物(m.group('x'))
        L = _lem(m.group('v'))
        for 主0, L0, 物0, n in getattr(w, '十三總', []):
            if 主0 == 主 and _同動(L0, L):
                全 = {}
                for e in B.事:
                    if e['主'] == 主 and _同動(e['動'], L) and (_頭(e['物']) == _頭(物0)):
                        全 = 加(全, e['量'])
                w.eqs.append(加(全, n, -1))
                w.寫(f'等式：（總數）{主} {L} 的 {物0} 全部 = {_顯式(n, w)}')
        if m.group('t') == 'day':
            return None
        選 = [e for e in B.事 if e['主'] == 主 and _同動(e['動'], L) and (_頭(e['物']) == _頭(物)) and (e.get('十三時') == m.group('t'))]
        if len(選) != 1:
            return None
        w.寫(f"所求：{主} 在 {m.group('t')} {L} 的 {物}（時段分帳）")
        return 選[0]['量']
    時們 = '(?:(?:in the|on) )?' + _十三時段字 + '(?:,? (?:and )?(?:(?:in the|on) )?' + _十三時段字 + ')*'
    m = re.fullmatch('How many more (?P<x>[a-z][a-z\\-]*) did (?P<s>' + _NAME + '|he|she) (?P<v>[a-z]+)(?: [a-z]+)?(?: with)? (?P<t1>' + 時們 + ') than (?P<t2>' + 時們 + ')', t)
    if m and 十三開('時段分帳') and any((e.get('十三時') for e in B.事)):
        主 = _主(w, m.group('s'))
        L = _lem(m.group('v'))
        組 = []
        for g in ('t1', 't2'):
            ts = {x.lower() for x in re.findall(_十三時段字, m.group(g))}
            選 = [e for e in B.事 if e['主'] == 主 and _同動(e['動'], L) and (e.get('十三時') in ts)]
            if len({e['十三時'] for e in 選}) != len(ts):
                return None
            組.append(選)
        總 = {}
        for e in 組[0]:
            總 = 加(總, e['量'])
        for e in 組[1]:
            總 = 加(總, e['量'], -1)
        w.寫(f"所求：{主} {L} 時段比較（{m.group('t1')}）−（{m.group('t2')}）")
        return 總
    需 = getattr(w, '十三需', None)
    m = re.fullmatch('how (?:much|many) (?:additional|more|extra|else)(?: (?P<x>[a-z][a-z\\- ]*?))? (?:does|do|did|will|would|should) (?:he|she|they|it|[A-Z][a-z]+) (?:still )?need(?: to (?:buy|get|order|make|find|collect|purchase|add))?', t, re.I)
    if 需 and m and (not m.group('x') or _頭(_物(m.group('x'))) == _頭(需[1]) or re.fullmatch(_十三單位, m.group('x'))):
        w.寫(f'所求：{需[0]} 還要的 {需[1]} = 需要 − 已有')
        return 加(需[2], 需[3], -1)
    程 = getattr(w, '十三程', None)
    if 程 and re.match('how (?:much|many [a-z]+) (?:farther|further|more|longer)\\b', t, re.I) and (not re.search('\\bthan\\b', t)):
        w.寫(f'所求：到 {程[0]} 盡頭還剩 = 全長 − 目前位置')
        return 加(程[1], 程[2], -1)
    m = re.fullmatch('how many (?P<x>[a-z][a-z\\-]*) (?:are|were) there(?: in (?:all|total)| altogether| together)?(?: in (?:the |a )?[a-z]+)?', t, re.I)
    if m and 十三開('上位合計'):
        x = _物(m.group('x'))
        主們 = {k[0] for k in B.帳}
        物們 = [k[1] for k in B.帳]
        if len(主們) == 1 and len(物們) >= 2 and all((_頭(o) != _頭(x) for o in 物們)) and _十三上位合(w, 物們, x):
            總 = {}
            for k in B.帳:
                總 = 加(總, B.帳[k])
            w.寫(f'所求：{x} 是上位詞 = ' + ' + '.join(物們) + f'（{next(iter(主們))} 的帳全部屬於 {x}）')
            return 總
    return None

def 讀十三後(w, t):
    if not 十三開('時間片語while'):
        return False
    t1 = re.sub('^(?:During|Throughout|Over|By the end of|At the end of) (?:the |a |that |this |his |her )?[a-z ]+?,? (?=(?:he|she|they|[A-Z][a-z]+) [a-z]+)', '', t)
    m = re.fullmatch('(?P<a>(?:[Hh]e|[Ss]he|[Tt]hey|[A-Z][a-z]+) [a-z]+ .+?),? (?:while' + ('|whereas' if 開('二三whereas') else '') + ') (?P<b>(?:he|she|they|[A-Z][a-z]+) [a-z]+ .+)', t1)
    if m:
        w.寫('短句：（while 連兩個動作 → 拆成兩句各讀）')
        b = m.group('b')
        return _讀一句(w, m.group('a')[0].upper() + m.group('a')[1:]) and _讀一句(w, b[0].upper() + b[1:])
    if t1 != t:
        w.寫('短句：（句首時間片語只當時點，去掉再讀）')
        return ('再讀', t1[0].upper() + t1[1:])
    return False

def 讀十三先(w, t):
    for f in (_十三上下車, _十三時段, _十三總數, _十三需要, _十三全程):
        r = f(w, t)
        if r:
            return r
    if 十三開('一盒的量'):
        m = re.fullmatch('(?P<h>.*\\b(?:got|gets|received|receives|bought|buys|was given|has|had|have)) (?:a|one|an) (?:box|bag|pack|packet|jar|carton|case|set|tub|bucket) of (?P<r>' + _NUM + ' [a-z].*)', t)
        if m:
            w.寫('短句：（a box of N X：盒子只是包裝，量記在物上）')
            return ('再讀', f"{m.group('h')} {m.group('r')}")
        m = re.fullmatch('(?P<h>.*?)\\b(?P<s>he|she|they|[A-Z][a-z]+) (?:had )?either (?P<v1>lost|given away|gave away|sold|eaten|used) or (?:given away|gave away|lost|sold|eaten|used) (?P<r>' + _NUM + ' of them.*)', t)
        if m:
            w.寫('短句：（either A or B：兩種都是失去，當成一個失去事件；前面的時間片語只當時點）')
            return ('再讀', f"{m.group('s')[0].upper() + m.group('s')[1:]} lost {m.group('r')}")
    if not 十三開('省略ones'):
        return False
    m = re.fullmatch('(?P<h>.*\\b)(?P<n>' + _NUM + ') (?:(?:new|more|other|old|extra|different|small|big|large) )?ones\\b(?P<r>.*)', t)
    if not m:
        return False
    前 = re.findall('\\b\\d+(?:\\.\\d+)? (?:[a-z\\-]+ )?([a-z\\-]+s)\\b', m.group('h'))
    物 = 前[-1] if 前 else _帳(w).末物
    if not 物 or 物.startswith('@'):
        return False
    w.寫(f"短句：（{m.group('n')} … ones 指回前面的物 {物}）")
    return ('再讀', f"{m.group('h')}{m.group('n')} {物}{m.group('r')}")

def _A29開(x):
    return f'--不要A1二九{x}' not in sys.argv

def _A28開(x):
    return f'--不要A1二八{x}' not in sys.argv
_無數移轉 = re.compile('(?i)\\b(?:gave|gives|give|sold|sells|sell|lost|loses|ate|eats|spent|spends|took|takes|threw|throws|donated|donates)\\b(?: (?:away|up|out|back))? (?:it|them|all|the rest|everything|those|these)\\b')

def _未進帳(w, i, t, 前字, 前過):
    if os.environ.get('英文讀解_未進帳') == '0':
        return
    新行 = [str(x) for x in w.過程[前過:]]

    def 數(s):
        return {Fraction(y.replace(',', '')) for y in re.findall('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?', s)}
    數們 = 數(t)
    if not 數們:
        return
    歪 = next((x for x in 新行 if re.match('^短句：@[^有]*\\b(?:twice|times|half|that number|than|more|fewer|and)\\b[^有]* 有 ', x)), None)
    if 歪:
        w.寫(f"【丟失·未進帳】第 {i} 句（讀歪：場所名吞了量或並列）：{t.rstrip('.')}")
        return
    字值 = set()
    for v in list((getattr(w, '字', {}) or {}).values())[前字:]:
        try:
            字值.add(Fraction(v))
        except (TypeError, ValueError):
            pass
    諾 = any((x.startswith('短句：承諾') for x in 新行))
    行數 = set()
    for x in 新行:
        if not (x.startswith('短句：承諾') or '只當背景' in x or x.startswith('【') or (t.rstrip('.') in x)):
            行數 |= 數(x)
    if 數們 & (字值 | 行數) and (not 諾):
        return
    因 = '承諾不進帳' if 諾 else '背景' if any(('只當背景' in x for x in 新行)) else '讀了但數字沒進帳'
    w.寫(f"【丟失·未進帳】第 {i} 句（{因}）：{t.rstrip('.')}")

def _讀第句(w, t):
    w.讀i = i = getattr(w, '讀i', 0) + 1
    受 = getattr(w, '讀受', {})
    w.受方剛出現 = i >= 2 and bool(受.get(i - 2))
    前字, 前過 = (len(getattr(w, '字', {}) or {}), len(w.過程))
    try:
        讀到 = _讀一句(w, t)
        因 = '沒有句型對上'
    except 拒 as e:
        if _守():
            raise
        讀到, 因 = (False, str(e))
    if not 讀到 and 五開('代名詞性別'):
        for m in re.finditer("(?<![A-Za-z])([A-Z][a-z]+)(?:'s)?\\b", t):
            if m.group(1).lower() in w.已見人:
                _提(w, m.group(1).lower())
    if not 讀到:
        import 英文讀解_A1七五 as _A75
        讀到 = _A75.補讀(w, t, _試讀)
    if 讀到 and 開('倍數片語漏讀') and re.search('(?i)\\b(?:twice|half|(?:two|three|four|five|six|seven|eight|nine|ten|\\d+) times) as (?:many|much)\\b', t):
        新行 = [str(x) for x in w.過程[前過:] if t.rstrip('.') not in str(x)]
        if not any((re.search('(?i)twice|times|half|倍|×|\\*\\s*\\d|\\d\\s*\\*', x) for x in 新行)):
            w.讀不出句 = getattr(w, '讀不出句', 0) + 1
            if _守():
                raise 拒(f'第 {i} 句只讀了一半（倍數片語沒進帳）：{t}')
            w.寫(f"【丟失】第 {i} 句只讀了一半（倍數片語沒進帳），裡面的數量沒進等式：{t.rstrip('.')}")
            return False
    if 讀到:
        try:
            _未進帳(w, i, t, 前字, 前過)
        except Exception:
            pass
        return True
    if _有數(t) or re.search('\\d', t):
        w.讀不出句 = getattr(w, '讀不出句', 0) + 1
        if _守():
            raise 拒(f'第 {i} 句讀不出（含數字／數量詞）：{t}')
        w.寫(f"【丟失】第 {i} 句讀不出（{因}），裡面的數量沒進等式：{t.rstrip('.')}")
        return False
    w.寫(f"短句：（第 {i} 句沒有數量，只當背景：{t.rstrip('.')}）")
    if _無數移轉.search(t) and os.environ.get('英文讀解_未進帳') != '0':
        w.寫(f"【丟失·未進帳】第 {i} 句（無數移轉當背景）：{t.rstrip('.')}")
    _記比較未知(w, t)
    return True

def _前切(q):
    s = _數of(EJ.數字詞(EJ.前處理(q)[0]))
    return (s, _切句(s))

def 開讀(q):
    末 = _末w[0]
    try:
        w = _解內(q, 只開=True)
    except (拒, _翻):
        w = None
    finally:
        _末w[0] = 末
    return w if isinstance(w, 世界) else None

def 讀一句(句, 世界_=None, 原句=True):
    if os.environ.get('讀一句入口') == '0':
        return (False, [], {})
    w = 世界_ if 世界_ is not None else 世界()
    k, n = (_快(w), len(w.過程))
    帳0 = dict(_帳(w).帳)
    try:
        句們 = _前切(句)[1] if 原句 else [句]
        讀到 = bool(句們) and all((_讀第句(w, t) for t in 句們))
    except (拒, _翻):
        讀到 = False
    if not 讀到:
        _還(w, k)
        return (False, [], {})
    帳1 = _帳(w).帳
    return (True, list(w.過程[n:]), {x: v for x, v in 帳1.items() if 帳0.get(x) is not v})

def 逐句可讀(q, 句們=None):
    _收編查[0] += 1
    try:
        with _規事.收集(False):
            w = 開讀(q)
            if w is not None and (句們 is None or len(w.讀句們) == len(句們)):
                return [讀一句(t, w, 原句=False)[0] for t in w.讀句們]
            w = w or 世界()
            return [讀一句(t, w)[0] for t in 句們 or ()] or [False]
    except Exception:
        return [False] * len(句們 or [0])
    finally:
        _收編查[0] -= 1

def _解內(q, 只開=False):
    out = {'status': 'refuse', '路由': '英文讀解', '過程': [], '推測': False, '拒因': ''}
    _末w[0] = None
    try:
        s, 句們 = _前切(q)
        w = 世界()
        _末w[0] = w
        if len(句們) == 1 and _A28開('單句條件問'):
            m28 = re.match('^(?P<h>.+),\\s*(?:then )?(?P<q>(?:[Hh]ow|[Ww]hat)\\b[^,]*\\?)$', 句們[0])
            if m28:
                h28 = re.sub('^If\\s+', '', m28.group('h').strip())
                句們 = [h28[:1].upper() + h28[1:] + '.', m28.group('q')[:1].upper() + m28.group('q')[1:]]
        if len(句們) < 2:
            raise 拒('沒有可讀的句子')
        *前, 問 = 句們
        if 開('二四問句空格'):
            問 = re.sub('\\s+\\?\\s*$', '?', 問)
        if 開('二五問時尾'):
            問 = re.sub(',?\\s+(?:at the end|in the end|by the end|at last)\\s*\\?$', '?', 問)
        if 開('二六問remain'):
            問 = re.sub('^(How many [a-z][a-z\\- ]*?) remains?\\b(?! (?:to|unsold|unpaid))', '\\1 are left', 問)
        if 開('二六問用途尾'):
            問 = re.sub('^How many ([a-z][a-z\\- ]*?) are left for (him|her|them) to [a-z]+\\s*\\?$', lambda m: f"How many {m.group(1)} does {dict(him='he', her='she', them='they')[m.group(2)]} have left?" if m.group(2) != 'them' else f'How many {m.group(1)} do they have left?', 問)
            問 = re.sub('\\b(left|have|has) for (?:(?:him|her|them|me|us|you) to [a-z]+|[a-z]+ing)\\s*\\?$', '\\1?', 問)
        if 開('二九祈使問') and (not 問.rstrip().endswith('?')):
            _mi = _二五帳樣('祈使問句').search(問.rstrip())
            if _mi:
                問 = 問[:_mi.start()] + ('What is ' if _mi.start() == 0 else 'what is ') + _mi.group('r') + '?'
        if 開('二九付款尾'):
            問 = _二五帳樣('問付款用途尾').sub('\\1?', 問)
        問句們 = [問]
        if not 問.rstrip().endswith('?'):
            raise 拒('最後一句不是問句')
        受, 主名 = _名掃(前 + [問])
        w.問文 = 問
        w.十三全文 = s
        w.已見人 |= 主名
        if 五開('代名詞性別'):
            _性掃(w, q, 前 + [問])
            if _十四開('代名詞鎖定'):
                _代名鎖掃(w, 前 + [問])
        w.讀句們, w.讀受, w.讀i = (list(前), 受, 0)
        if 只開:
            return w
        for t in 前:
            _讀第句(w, t)
        w.陳述讀完 = True
        問 = _履行承諾(w, 問.rstrip())
        if 十開('問句語序'):
            問 = _十問序(w, 問)
        目 = None
        qq = 問.rstrip()
        頭 = None
        import 所求 as _所求模
        if _所求模.共用():
            _前 = _所求模.前置條件(qq, 寬=六開('條件句'))
            mm = None
            if _前:
                頭, qq = _前
        else:
            mm = re.match('^(If [^,]+),\\s*(How .*|how .*)$', qq)
            if not mm and 六開('條件句'):
                mm = re.match('^(If .+?),\\s*(?:then )?((?:[Hh]ow|[Ww]hat|[Cc]alculate|[Ff]ind) [^,]*)$', qq)
        if mm:
            頭, qq = (mm.group(1), mm.group(2))
        if 頭:
            qq = qq[0].upper() + qq[1:]
            if 六開('條件句'):
                頭 = _條件正規(頭)
        if 十開('問句語序'):
            qq = _十問序(w, qq)
        原問 = 問.rstrip()
        w.在問句 = True
        try:
            目 = _試問(w, 原問)
        except 拒:
            if not 頭:
                raise
        if 目 is None and 頭:
            if not _讀一句(w, 頭) and (not _三十條件拆讀(w, 頭)) and (not _二二時尾狀態(w, 頭)):
                raise 拒(f'問句的條件讀不出：{頭}')
            目 = _試問(w, qq)
        if 目 is None and _所求模.共用() and _所求模.新開():
            if _所求模.雙所求(原問):
                raise 拒('問句讀不出所求：雙所求')
            _改 = _所求模.正規問(qq if 頭 else 原問, ' '.join(前))
            if _改:
                try:
                    目 = _試問(w, _改)
                except 拒:
                    目 = None
                if 目 is not None:
                    w.寫(f'讀英文七十 所求正規問：{_改}')
        if 目 is None:
            目 = _九問單位(w, qq if 頭 else 原問)
        if 目 is None and _搶救[0]:
            目 = _搶救所求(w, 原問)
        if 目 is None:
            丟句 = next((x for x in w.過程 if x.startswith('【丟失】第 ')), None)
            raise 拒(丟句[4:] if 丟句 else '問句讀不出所求')
        for _a, _b in zip(前, 前[1:]):
            _ma, _mb = (re.search('^(?P<h>.*?)\\s\\d[^ ]*\\s.*?\\b(?P<t>' + _時段詞 + ')\\s*[.!]?$', x, re.I) for x in (_a, _b))
            if _ma and _mb and (_ma.group('h').lower() == _mb.group('h').lower()) and (_ma.group('t').lower() != _mb.group('t').lower()):
                w.時段字 = getattr(w, '時段字', set()) | {_ma.group('t').lower(), _mb.group('t').lower()}
        時字 = getattr(w, '時段字', set())
        if 時字 and re.search('\\b(?:' + '|'.join(map(re.escape, sorted(時字))) + ')s?\\b', 原問, re.I):
            raise 拒(f"問句問某個時段（{'、'.join(sorted(時字))}），但讀句時已把時段合併")
        _換算連結式(w)
        字式 = [加(變(k), 常(x), -1) for k, x in w.字.items()]
        解 = _解交(w.eqs + 字式 + _積式(w, w.字), w.延後, 目)
        v = _求(目, 解)
        if v is None and 五開('起點預設') and getattr(w, '未起', None):
            for 變名, 主0, 物0 in w.未起:
                if 值(變(變名), 解) is not None:
                    continue
                if _比較未知(w, 主0, 物0):
                    w.寫(f'【起點有提、數值未知】{主0} 的 {物0}：{_比較未知(w, 主0, 物0)}（不是沒寫，不預設 0）')
                    continue
                if any(('成員帳合計' in x and re.search('〔人物集合 [^〕]*\\b' + re.escape(主0) + '\\b', x) for x in w.過程)):
                    w.寫(f'【起點有提、數值未知】{主0} 的 {物0}：集合合計只給總數（不是沒寫，不預設 0）')
                    continue
                w.eqs.append(變(變名))
                w.寫(f'【預設】{主0} 的 {物0} 起點沒說，預設 0：{變名} = 0')
                解 = _解交(w.eqs + 字式 + _積式(w, w.字), w.延後, 目)
                v = _求(目, 解)
                if v is not None:
                    break
        if v is not None and w.字 and 開('擾動驗'):
            _擾動驗(w, 目, v)
        丟 = [x for x in w.過程 if x.startswith(('【丟失】', '【未用'))]
        if v is not None and 丟:
            丟 = _二十核對數(w, 丟)
        if v is not None and 丟 and getattr(w, '四三容器', None):
            丟 = _四三容器核對(w, 丟)
        if v is not None and 丟 and (os.environ.get('英文讀解_四三無') != '1') and 開('四三異類核對'):
            丟 = _四三異類核對(w, 丟)
        if v is not None and 丟 and (os.environ.get('讀英文二十內部移轉', '1') != '0'):
            丟 = _二十內部移轉核對(w, 丟)
        w._二一v = v
        if v is not None and 丟 and _丟失通報開() and (_十九丟事件(丟) or _二十不答(w, v, 丟)):
            out['通報'] = 丟
            out['通報過程'] = list(w.過程) + ['通報答：（不答：' + (_十九丟事件(丟) or _二十不答(w, v, 丟)) + '）']
        elif v is not None and 丟 and _丟失通報開():
            out['通報答'] = v
            out['通報'] = 丟
            out['通報過程'] = list(w.過程) + [f'通報答：{v}']
            候 = _十九候選(w, 丟)
            if 候:
                out['晉升候選'] = 候
        收 = _晉升收緊(w, 丟, 族排=False) if v is not None and 丟 and 開('二一收緊統一') else ''
        if 收 and v is not None and _三三起量晉升(w, 丟):
            收 = ''
        if v is not None and 丟 and _丟失擋() and (收 or (not _A28事件比較(w, 原問, 丟) and (not _十二晉升(w, 丟)) and (not _十三晉升(w, 丟)) and (not _十五晉升(w, 丟)) and (not _十九晉升(w, 丟)))):
            import 英文讀解_交付分流 as _交分
            if _交分.可放行(丟):
                w.寫('（交付檢查：丟失全是擾動驗確認的干擾數 → 放行，只通報）')
            else:
                raise 拒('資訊丟失（交付檢查）：' + re.sub('^【[^】]*】', '', 丟[0])[:76])
        if getattr(w, '生字', None):
            _生字驗(w, 解)
        if v is not None and hasattr(w, '帳') and (v < 0):
            if _守():
                raise 拒('答案為負')
            w.寫('【提示】答案為負')
        if v is not None and hasattr(w, '帳') and (v.denominator != 1) and (not re.search('\\$|dollar|money|cost|price|pound|mile|hour|minute|inch|feet|foot|cup|liter|litre|gallon|gram|meter|acre|ounce|yard|ton|quart|pint', 原問, re.I)):
            if _守():
                raise 拒('件數不是整數（可能要無條件捨去／進位，句子沒說）')
            捨 = _十二捨去(w, 目, v, 原問, 解)
            if 捨 is not None:
                v = 捨
            else:
                w.寫('【推測】件數不是整數（句子沒說捨去或進位，猜照分數答）')
        out['過程'] = list(w.過程)
        if v is None:
            raise 拒('方程解不出所求（未知量不夠）' + _缺口(w, 目, 解))
        if not (w.推測 or True):
            pass
        if 開('鬆讀'):
            _拆層.網寫(w, 目)
        w.寫(f'答：{v}')
        out['推測帳'] = _推測帳(w)
        已批 = _已批()
        if 已批:
            for p in out['推測帳']:
                if p['種類'] in 已批 and p['行號'] is not None and w.過程[p['行號']].startswith('【推測'):
                    w.過程[p['行號']] = '【規則（推測轉正）' + w.過程[p['行號']][len('【推測'):]
        out.update(status='ok', value=v, 過程=list(w.過程), 推測=w.推測 or any(('【推測' in x for x in w.過程)))
        if _卡開():
            try:
                out['資訊句卡'] = _資訊句卡(w.eqs + 字式 + _積式(w, w.字), w.延後, 目, 解)
            except Exception as e:
                out['資訊句卡錯'] = f'{type(e).__name__}: {e}'
    except _放入量矛盾 as e:
        out.update(拒因=str(e), 停止補讀=True)
    except 拒 as e:
        out['拒因'] = str(e)
    except Exception as e:
        out['拒因'] = f'例外 {type(e).__name__}: {e}'
    if out['status'] != 'ok' and 'w' in locals():
        out['過程'] = list(w.過程) + [f"沒答：{out['拒因']}"]
        out['推測帳'] = _推測帳(w)
    return out

def _卡開():
    return '--不要讀解_資訊句卡' not in sys.argv and os.environ.get('英文讀解_資訊句卡') != '0'

def _卡數(c):
    c = Fraction(c)
    return str(c.numerator) if c.denominator == 1 else f'{c.numerator}/{c.denominator}'

def _卡式(e):
    項 = []
    for x, c in sorted(e.items(), key=lambda kv: (kv[0] == 1, str(kv[0]))):
        if x == 1:
            項.append(_卡數(c))
        else:
            x = _安名(x)
            項.append(x if c == 1 else {'概念': '乘', '參數': [_卡數(c), x]})
    if not 項:
        return '0'
    t = 項[0]
    for y in 項[1:]:
        t = {'概念': '加', '參數': [t, y]}
    return t

def 說卡(p):
    if isinstance(p, dict):
        return f"{p['概念']}（" + '，'.join((說卡(x) for x in p.get('參數', []))) + '）'
    return str(p)

def _資訊句卡(eqs, 延後, 目, 解):
    卡 = []
    全 = [e for e in eqs if any((x != 1 for x in e))]
    for x, y, 積 in 延後:
        ex, ey = (值(變(x), 解), 值(變(y), 解))
        if ex:
            全.append(加(變(y), 常(積 / ex), -1))
        elif ey:
            全.append(加(變(x), 常(積 / ey), -1))
    for e in 全:
        卡.append({'概念': '方程', '參數': [_卡式(e), '0'], '原文': '', '出處': '無'})
    if isinstance(目, dict):
        卡.append({'概念': '方程', '參數': [_卡式(加(變('所求'), 目, -1)), '0'], '原文': '', '出處': '無'})
        卡.append({'概念': '問題', '參數': [{'概念': '擁有', '參數': ['所求', '—', '？', '現在']}], '原文': '', '出處': '無'})
        return 卡
    因 = []
    式 = _卡所求(目, 解, 因) if _卡型開() else None
    if 式 is not None:
        卡.append({'概念': '方程', '參數': ['所求', 式], '原文': '', '出處': '無'})
        卡.append({'概念': '問題', '參數': [{'概念': '擁有', '參數': ['所求', '—', '？', '現在']}], '原文': '', '出處': '無'})
    else:
        型 = 目[0] if isinstance(目, tuple) else type(目).__name__
        卡.append({'概念': '未讀', '參數': ['「所求」', f'所求型 {型} ' + (因[0] if 因 else '還沒有卡的寫法')], '原文': '', '出處': '無'})
    return 卡

def _卡型開():
    return '--不要讀解_卡所求型' not in sys.argv and os.environ.get('英文讀解_卡所求型') != '0'
_卡算 = {'商': '除', '積': '乘', '減': '減'}

def _卡取整開():
    return '--不要讀解_卡取整' not in sys.argv and os.environ.get('英文讀解_卡取整') != '0'

def _卡所求(目, 解, 因):
    if isinstance(目, dict):
        return _卡式(目)
    if not isinstance(目, tuple) or not 目:
        因.append('不是式子')
        return None
    k = 目[0]
    if k in _卡算:
        a, b = (_卡所求(目[1], 解, 因), _卡所求(目[2], 解, 因))
        if a is None or b is None:
            return None
        return {'概念': _卡算[k], '參數': [a, b]}
    if k == '需補':
        va, vb = (_求(目[1], 解), _求(目[2], 解))
        if va is None or vb is None:
            因.append('所需或現有量算不出')
            return None
        return _卡所求(('減', 目[1], 目[2]), 解, 因) if va > vb else '0'
    if k == '差絕':
        va, vb = (_求(目[1], 解), _求(目[2], 解))
        a, b = (_卡所求(目[1], 解, 因), _卡所求(目[2], 解, 因))
        if None in (va, vb, a, b):
            因.append('差的兩邊算不出')
            return None
        return {'概念': '減', '參數': [a, b] if va >= vb else [b, a]}
    if k == '上整商':
        va, vb = (_求(目[1], 解), _求(目[2], 解))
        if va is None or not vb:
            因.append('商的兩邊算不出')
            return None
        a, b = (_卡所求(目[1], 解, 因), _卡所求(目[2], 解, 因))
        if (va / vb).denominator != 1:
            if not _卡取整開():
                因.append('要取整（除不盡向上取整），程式腦沒有取整概念')
                return None
            return None if a is None or b is None else {'概念': '取整', '參數': [{'概念': '除', '參數': [a, b]}, '小']}
        return None if a is None or b is None else {'概念': '除', '參數': [a, b]}
    if k == '界':
        _, c, kk, 向, 整, _說 = 目
        vc, vk = (_求(c, 解), _求(kk, 解))
        if vc is None or vk is None:
            因.append('不等式的常項／係數算不出')
            return None
        BD = _共用不等式()
        不合 = BD.方向合((vk > 0) - (vk < 0), 向) if BD is not None else '係數為 0' if vk == 0 else None
        if 不合:
            因.append(不合)
            return None
        要整 = 整 and (-vc / vk).denominator != 1
        if 要整 and (not _卡取整開()):
            因.append('要取整（邊界不是整數），程式腦沒有取整概念')
            return None
        a, b = (_卡所求(c, 解, 因), _卡所求(kk, 解, 因))
        if a is None or b is None:
            return None
        式 = {'概念': '除', '參數': [a, {'概念': '乘', '參數': ['-1', b]}]}
        return {'概念': '取整', '參數': [式, 向]} if 要整 else 式
    因.append('還沒有卡的寫法')
    return None

def _缺口(w, 目, 解):
    try:
        式們 = [目] if not isinstance(目, tuple) else [目[1], 目[2]]
        剩 = sorted({x for e in 式們 if isinstance(e, dict) for x in _代(e, 解) if x != 1})
        if not 剩:
            return ''
        名 = {}
        B = getattr(w, '帳', None)
        if B:
            for (主, 物), e in B.初.items():
                for x in e:
                    名.setdefault(x, f'{主} 的 {物} 起點')
        return '；缺：' + '、'.join((f"{x}（{名.get(x, '未知量')}）" for x in 剩[:4]))
    except Exception:
        return ''

def _名掃(句們):
    受, 主 = ({}, set())
    物字 = set()
    for t in 句們:
        for m in re.finditer('(?:\\d|\\bsome|\\beach|\\bevery|\\bthe|\\bmany|\\bmuch) ([A-Z][a-z]+)', t):
            物字.add(m.group(1).lower())
    for i, t in enumerate(句們):
        for m in re.finditer("(?<![A-Za-z])([A-Z][a-z]+)(?:'s)?\\b", t):
            x = m.group(1).lower()
            if x in _FN or x in 物字 or x in ('how', 'what', 'who', 'where', 'which'):
                continue
            if re.search('\\b(?:to|from|gave|give|gives|handed|told|asked|paid|pays)\\s+$', t[:m.start()]):
                受.setdefault(i, set()).add(x)
            else:
                主.add(x)
    return (受, 主)

def _積式(w, 字值):
    return [加(變(q), 乘(變(p), 字值[n]), -1) for q, n, p in getattr(w, '積', [])]

def _具名移轉抵銷(w, k, 目, 擾後):
    if not hasattr(w, '具名末帳') or w.字[k] <= 0:
        return False
    帳式, 物 = w.具名末帳
    事件們 = [e for e in w.帳.事 if e['量'].get(k)]
    if len(事件們) != 1:
        return False
    e = 事件們[0]
    甲, 乙 = (e['主'], e.get('對方'))
    if 甲 not in 帳式 or 乙 not in 帳式 or 甲 == 乙 or (e['類'] not in ('-', '離')) or (e['物'] != 物) or (e.get('帳物') != 物) or (e['量'] != 變(k)):
        return False
    原解 = _解交(w.eqs + [加(變(j), 常(x), -1) for j, x in w.字.items()] + _積式(w, w.字), w.延後, 目)
    前 = _求(e['前'], 原解)
    甲0, 乙0 = (_求(帳式[p], 原解) for p in (甲, 乙))
    甲1, 乙1 = (_求(帳式[p], 擾後) for p in (甲, 乙))
    if None in (前, 甲0, 乙0, 甲1, 乙1) or 前 < w.字[k]:
        return False
    if (甲1 - 甲0, 乙1 - 乙0) != (-Fraction(1, 7), Fraction(1, 7)):
        return False
    w.寫(f'【核對】{甲} → {乙} 的 {w.字[k]} {物} 等量扣帳與入帳；具名合計守恆')
    return True

def _依賴不達(w, k, 目):
    B, 字, 目變 = (getattr(w, '帳', None), set(w.字), [])
    if getattr(w, '延後', None) or B is None:
        return False
    式們 = [set(e) - {1} - 字 for e in w.eqs] + [{q, p} for q, _, p in getattr(w, '積', [])]

    def 閉(到):
        while any((s & 到 and (not s <= 到) for s in 式們)):
            到 |= set().union(*(s for s in 式們 if s & 到))
        return 到
    收 = lambda x: 目變.extend((y for y in x if y != 1)) if isinstance(x, dict) else [收(y) for y in x] if isinstance(x, (tuple, list)) else None
    收(目)
    甲, 乙 = (閉(set(目變) - 字), 閉(set().union(set(), *(set(e) - {1} - 字 for e in w.eqs if k in e))))
    主 = lambda 到: {k0[0] for k0 in set(B.初) | set(B.帳) if (set(B.初.get(k0, {})) | set(B.帳.get(k0, {}))) & 到}
    return bool(甲) and bool(乙) and (not 甲 & 乙) and (not 主(甲) & 主(乙))

def _擾動驗(w, 目, v):
    if isinstance(目, tuple) and 目[0] in ('上整商', '下整商', '末期', '餘'):
        目 = ('商', 目[1], 目[2])
        v = _求(目, _解交(w.eqs + [加(變(j), 常(x), -1) for j, x in w.字.items()] + _積式(w, w.字), w.延後, 目))
    if isinstance(目, tuple) and 目[0] == '界' and 目[4]:
        目 = 目[:4] + (False,) + 目[5:]
        v = _求(目, _解交(w.eqs + [加(變(j), 常(x), -1) for j, x in w.字.items()] + _積式(w, w.字), w.延後, 目))
    for k in list(w.字):
        if k in getattr(w, '承諾字', set()):
            w.寫(f'短句：（{w.字[k]} 是還沒履行的承諾／欠款，問現在時本來就用不到）')
            continue
        字式 = [加(變(j), 常(x + (Fraction(1, 7) if j == k else 0)), -1) for j, x in w.字.items()]
        try:
            擾後 = _解交(w.eqs + 字式 + _積式(w, {j: x + (Fraction(1, 7) if j == k else 0) for j, x in w.字.items()}), w.延後, 目)
            v2 = _求(目, 擾後)
        except 拒:
            continue
        if v2 == v:
            if _具名移轉抵銷(w, k, 目, 擾後):
                continue
            if _守():
                raise 拒(f'數字 {w.字[k]} 沒用到（擾動驗）')
            if _丟失通報開():
                別 = '；依賴圖：所在帳不流向所求' if _依賴不達(w, k, 目) else ''
                w.寫(f'【未用：干擾】數字 {w.字[k]} 沒被答案用到（擾動驗：改它答案不變{別}；通報、不擋）')
            else:
                w.寫(f'【丟失】數字 {w.字[k]} 沒被答案用到（擾動驗：改它答案不變）')

def _丟失通報開():
    return '--不要讀解_丟失通報' not in sys.argv and os.environ.get('英文讀解_丟失通報') != '0'

def _十九丟事件(丟):
    if not 開('十九丟事件'):
        return None
    for x in 丟:
        if x.startswith('【丟失】') and '讀不出' in x and ('數量沒進等式' in x):
            return '有事件句讀不出，數量沒進帳：' + x.split('：', 1)[-1][:60]
    return None

def _守():
    return os.environ.get('英文讀解_守門') == '1' or '--要讀解守門' in sys.argv

def _丟失擋():
    if _搶救[0]:
        return False
    return _守() or os.environ.get('英文讀解_守門', '丟失') == '丟失'
_已批快 = {}

def _已批():
    if '--不要推測轉正' in sys.argv:
        return set()
    p = os.path.join(_HERE, '英文階梯', '推測轉正_英文讀解.jsonl')
    try:
        t = os.path.getmtime(p)
    except OSError:
        return set()
    if _已批快.get('t') != t:
        批, 廢 = (set(), set())
        for ln in open(p, encoding='utf-8'):
            if ln.strip():
                x = __import__('json').loads(ln)
                (批 if x.get('類') == '已批' else 廢 if x.get('類') == '作廢' else set()).add(x.get('假設'))
        _已批快.update(t=t, v=批 - 廢)
    return _已批快['v']
_搶救 = [False]
_推種 = (('生字四類', '生字四類'), ('持續多久', '持續多久'), ('前文沒出現', '問句人名'), ('沒說來源', '得改取自'), ('結構＋上位詞', '結構＋上位詞'), ('【推測：結構】', '結構'), ('【推測：上位詞】', '上位詞'), ('代名詞', '代名詞'), ('they', '群組主詞'), ('we（', '群組主詞'), ('上位詞：', '上位詞合計'), ('補集', '補集'), ('非 ', '補集'), ('件數不是整數', '非整數'), ('雙賓＋more', '生字雙賓'), ('生字', '生字'), ('過去式重述', '時點'), ('【預設】', '預設'), ('【搶救】', '搶救'))

def _推測帳(w):
    out = []
    for i, x in enumerate(w.過程):
        if not (x.startswith('【推測') or x.startswith('【預設】') or x.startswith('【搶救】')):
            continue
        種 = next((k for s, k in _推種 if s in x), '其他')
        候 = 選 = None
        m = re.search('有 (\\d+) 個同性別人選，指回最近提到的 (\\S+)', x)
        if m:
            候, 選 = (f'{m.group(1)} 個同性別人選', m.group(2))
        m = re.search('→ (\\S+?)（', x)
        if 選 is None and m:
            選 = m.group(1)
        m = re.search('＝「(.)」', x)
        if 選 is None and m:
            選 = m.group(1)
        out.append(dict(行=x, 行號=i, 種類=種, 候選=候, 選=選))
    out += [dict(行=None, 行號=None, **d) for d in getattr(w, '推帳', [])]
    if _報欄開():
        for d in out:
            d.update(_報欄(d))
    return out
_缺口名 = {'代名詞': '指代不明', '群組主詞': '指代不明', '問句人名': '指代不明', '生字四類': '生字方向', '生字': '生字方向', '生字雙賓': '生字方向', '結構': '生字方向', '上位詞': '生字方向', '結構＋上位詞': '生字方向', '得改取自': '生字方向', '上位詞合計': '所求物沒有帳', '補集': '子集名沒說', '預設': '起點沒說', '非整數': '取整沒說', '時點': '時點不明', '持續多久': '所求讀不出', '搶救': '所求讀不出'}

def _報欄開():
    return '--不要讀解_推測報欄' not in sys.argv and os.environ.get('英文讀解_推測報欄') != '0'

def _報欄(d):
    種 = d.get('種類') or '其他'
    假 = 'H1 上位詞合計' if 種 == '上位詞合計' else 種
    return {'缺口': _缺口名.get(種, '其他'), '假設': 假, '條件': {'候選': d.get('候選'), '選': d.get('選')}, '來源': '英文讀解'}

def _九問單位(w, q):
    import 英文讀解_問句單位 as Q
    B = getattr(w, '帳', None)
    if not Q.開() or B is None or (not B.帳):
        return None
    m = re.search('(?i)\\bhow (?:many|much)(?: more| fewer| less)? (?P<x>[a-z][a-z\\- ]*?) (?=(?:do|does|did|will|would|could|can|should|are|were|is|was|have|has|had|in|on|at)\\b)', q)
    if not m:
        return None
    物們 = sorted({k[1] for k in B.帳 if k not in B.毒})
    x = _物(m.group('x'))
    if not x or x in 物們:
        return None
    y = Q.問句單位對齊(x, 物們)
    if not y or y == x:
        return None
    try:
        import 構詞 as _構
        yy = y if re.match('(?i)how much', q[m.start():]) else ' '.join(y.split()[:-1] + [_構.複數(y.split()[-1])])
    except Exception:
        yy = y + 's'
    q2 = q[:m.start('x')] + yy + q[m.end('x'):]
    try:
        目 = _試問(w, q2)
    except 拒:
        return None
    if 目 is not None:
        w.寫(f"【讀法：問句單位對齊 {m.group('x')} → {y}（帳上的物）；改寫問句：{q2}】")
    return 目

def _搶救所求(w, q):
    B = getattr(w, '帳', None)
    if B is None or not (B.帳 or B.事):
        return None
    tl = q.strip().rstrip('?').lower()
    硬 = 七開('搶救硬約束')
    if 硬 and re.search('\\b(?:more|fewer|less|than|difference|need|needs|each|per|average|percent|times|twice|half)\\b', tl):
        return None
    m = re.search('how (?:many|much)(?: more| fewer| less)? (?P<x>[a-z][a-z\\- ]*?) (?:do|does|did|will|would|could|can|should|are|were|is|was|have|has|had)\\b', tl)
    x = _物(m.group('x')) if m else None
    名 = [p for p in re.findall('\\b([a-z]+)\\b', tl) if p in {k[0] for k in B.帳}]
    合 = bool(re.search('\\b(?:in all|in total|altogether|together|combined|total)\\b', tl))
    ks = [k for k in B.帳 if k not in B.毒 and (x is None or k[1] == x or _頭(k[1]) == _頭(x))]
    while not ks and x and (' ' in x):
        x = x.rsplit(' ', 1)[0]
        ks = [k for k in B.帳 if k not in B.毒 and (k[1] == x or _頭(k[1]) == _頭(x))]
    if 名:
        ks2 = [k for k in ks if k[0] in 名]
        ks = ks2 or ks
    if ks:
        if 合 or (len(ks) > 1 and len({k[0] for k in ks}) > 1 and 合):
            總 = {}
            for k in ks:
                總 = 加(總, B.帳[k])
            w.寫(f'【搶救】所求讀不出，猜成同物各帳合計：' + '、'.join((f'{k[0]} 的 {k[1]}' for k in ks)))
            return 總
        k = ks[-1] if (B.末主, B.末物) not in ks else (B.末主, B.末物)
        w.寫(f'【搶救】所求讀不出，猜成 {k[0]} 的 {k[1]}（現在）')
        return B.帳[k]
    mv = re.search('\\b(?:did|does|do|will|would) (?:[a-z]+ )(?P<v>[a-z]+)\\b', tl)
    if mv:
        L = _lem(mv.group('v'))
        篩 = [e for e in B.事 if _同動(e['動'], L) or e['動'] == L]
        if 篩:
            總 = {}
            for e in 篩:
                總 = 加(總, e['量'])
            w.寫(f'【搶救】所求讀不出，猜成動詞 {L} 的量合計')
            return 總
    if B.末主 and (B.末主, B.末物) in B.帳:
        w.寫(f'【搶救】所求讀不出，猜成最後動到的帳 {B.末主} 的 {B.末物}')
        return B.帳[B.末主, B.末物]
    return None

def 搶救(q):
    r = 解(q)
    if r['status'] == 'ok':
        return None
    _搶救[0] = True
    try:
        r2 = _解0(q)
    finally:
        _搶救[0] = False
        _生字覆寫.clear()
    if r2['status'] == 'ok' and 七開('搶救硬約束') and any((x.startswith('【丟失】') for x in r2['過程'])):
        return {'status': 'refuse', '路由': '英文讀解', '過程': list(r2['過程']) + ['沒答：搶救硬約束：有數字沒進等式／沒被答案用到'], '推測': False, '拒因': '搶救硬約束：資訊丟失'}
    if r2['status'] == 'ok':
        r2['過程'] = list(r2['過程']) + ['【搶救】主答拒答（' + r['拒因'][:60] + '），這是搶救答']
    return r2

def 錯因分類(過程, 原題=None):
    因 = []
    s = '\n'.join(過程 or [])
    if '【搶救】所求讀不出' in s:
        因.append('所求讀不出（搶救猜）')
    if '【丟失】' in s:
        因.append('資訊丟失')
    if '【缺常識】' in s or '查不到' in s:
        因.append('缺常識')
    單源 = [x for x in 過程 or [] if '推測' in x and '【推測：結構＋上位詞】' not in x]
    if 單源:
        因.append('猜錯')
    return 因 or ['讀錯']

def _單位表():
    return None

def _三十wn預載():
    if '--不要讀解_三十wn預載' in sys.argv:
        return
    try:
        if not _有nltk:
            raise ImportError('nltk')
        from nltk.corpus.reader.wordnet import WordNetCorpusReader as _R
        原 = _R.map_wn
        _R.map_wn = lambda self, version='wordnet': None
        try:
            _WN.ensure_loaded()
        finally:
            _R.map_wn = 原
    except Exception:
        pass
    try:
        sys.path.insert(0, os.path.join(_HERE, '常識'))
        import 集合 as _集0
        for a, b in (('dog', 'animal'), ('sticker', 'item'), ('qzxw', 'thing')):
            _集0.屬於(a, b)
        _是下位('sticker', 'collection')
        _lem('traded')
        _單('stickers')
    except Exception:
        pass
_三十wn預載()
