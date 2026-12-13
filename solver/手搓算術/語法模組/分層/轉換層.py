# -*- coding: utf-8 -*-
from __future__ import annotations
import re as _re
import sys as _sys
子集字面開 = '--不要A1二三子集字面' not in _sys.argv
方程參照建帳開 = '--不要A1二三方程參照建帳' not in _sys.argv
from fractions import Fraction as F
from .底層 import 世界, 式, 字面, 字面式
from . import 買賣層 as M
from . import 產出層 as P
from . import 比例層 as R
from . import 對應
M.錢 = 'usd'
未知 = ('？', '?')
空 = ('—', '-')

class 拒(Exception):
    pass
_別名 = {'seconds': 'second', 'sec': 'second', 'minutes': 'minute', 'min': 'minute', 'hours': 'hour', 'hr': 'hour', 'days': 'day', 'weeks': 'week', 'months': 'month', 'years': 'year', 'decades': 'decade', 'meters': 'meter', 'm': 'meter', 'cm': 'centimeter', 'centimeters': 'centimeter', 'mm': 'millimeter', 'millimeters': 'millimeter', 'km': 'kilometer', 'kilometers': 'kilometer', 'kg': 'kilogram', 'kilograms': 'kilogram', 'g': 'gram', 'grams': 'gram', 'liters': 'liter', 'l': 'liter', 'ml': 'milliliter', 'milliliters': 'milliliter', 'dollar': 'usd', 'dollars': 'usd', 'cents': 'cent', 'feet': 'foot', 'ft': 'foot', 'inches': 'inch', 'yards': 'yard', 'pounds': 'pound', 'lb': 'pound', 'ounces': 'ounce', 'oz': 'ounce'}
_基 = {'second': ('時', 1), 'minute': ('時', 60), 'hour': ('時', 3600), 'day': ('時', 86400), 'week': ('時', 604800), 'month': ('年', F(1, 12)), 'year': ('年', 1), 'decade': ('年', 10), 'millimeter': ('長', F(1, 1000)), 'centimeter': ('長', F(1, 100)), 'meter': ('長', 1), 'kilometer': ('長', 1000), 'inch': ('英長', 1), 'foot': ('英長', 12), 'yard': ('英長', 36), 'gram': ('重', 1), 'kilogram': ('重', 1000), 'ounce': ('英重', 1), 'pound': ('英重', 16), 'milliliter': ('容', 1), 'liter': ('容', 1000), 'cent': ('錢', 1), 'usd': ('錢', 100)}
_跨 = {('year', 'week'): 52, ('year', 'day'): 365, ('decade', 'week'): 520}

def 換算率(原, 目):
    a, b = (_別名.get(str(u).strip().lower(), str(u).strip().lower()) for u in (原, 目))
    if a == b:
        return 字面(1)
    if (a, b) in _跨:
        return 字面(_跨[a, b], str(_跨[a, b]))
    if (b, a) in _跨:
        return 字面(F(1, _跨[b, a]), 字面式(F(1, _跨[b, a])))
    if a in _基 and b in _基 and (_基[a][0] == _基[b][0]):
        r = F(_基[a][1]) / F(_基[b][1])
        return 字面(r, 字面式(r))
    r = _單位模組換算(a, b)
    if r is not None:
        return 字面(r, 字面式(r))
    raise 拒(f'換算表沒有：{原}→{目}')
_單位環境 = []

def _單位模組換算(a, b):
    if not _單位環境:
        try:
            from 單位 import 模組 as U
            _單位環境.append((U, U.UnitContext()))
        except Exception:
            _單位環境.append(None)
    if _單位環境[0] is None or not all((isinstance(x, str) and x.replace(' ', '').isalpha() and x.isascii() for x in (a, b))):
        return None
    U, ctx = _單位環境[0]
    try:
        return F(U.convert(1, a, b, ctx)['value'])
    except Exception:
        return None

def num(x):
    s = str(x).strip().replace(',', '')
    try:
        v = F(s[:-1]) / 100 if s.endswith('%') else F(s)
        if type(x) is not str and isinstance(x, str):
            from 說式 import 數 as _說
            return 字面(v, 字面式(v), getattr(_說.句數(x, v), '說', None))
        return 字面(v, 字面式(v))
    except (ValueError, ZeroDivisionError):
        raise 拒(f'不是數字：{x}')

def 概(x):
    return x.get('概念') if isinstance(x, dict) else None
預設開 = {'參照建帳': False, '隱含變化': False, '方程': False, '目標預設換算': False, '比例份': False, '字面算用到': False, '時點別名': False, '取整': False, '當名詞': False, '常識行': False, '字面數出處': False, '事實可不用': False, '未讀當名詞': False}
寬 = dict.fromkeys(預設開, True)
from . import 概念庫 as _庫
_現在別名 = tuple(_庫.說法('現在', 'en') + _庫.說法('現在', 'zh'))
_末別名 = ('end', 'the end', 'at the end', 'in the end', 'final', 'finally')
_起別名 = ('beginning', 'the beginning', 'at the beginning', 'initially', 'originally')
_別名.update({'秒': 'second', '秒鐘': 'second', '分': 'minute', '分鐘': 'minute', '小時': 'hour', '鐘頭': 'hour', '天': 'day', '日': 'day', '週': 'week', '周': 'week', '星期': 'week', '禮拜': 'week', '月': 'month', '個月': 'month', '年': 'year', '公釐': 'millimeter', '毫米': 'millimeter', '公分': 'centimeter', '厘米': 'centimeter', '公尺': 'meter', '米': 'meter', '公里': 'kilometer', '公克': 'gram', '克': 'gram', '公斤': 'kilogram', '毫升': 'milliliter', '公升': 'liter', '英尺': 'foot', '英寸': 'inch', '磅': 'pound'})

class 轉:

    def __init__(self, 比例份=False, 開=None):
        self.開 = dict(預設開, **開 or {})
        self.比例份開 = 比例份 or self.開['比例份']
        self.w = 世界()
        self.動過 = set()
        self.用到 = set()
        self.目標 = {}
        self.延後 = []
        self.延後末 = []
        self.明起 = set()
        self.可建 = False
        self.當前帳 = None

    @staticmethod
    def 時(p, k):
        t = p[k] if len(p) > k else '—'
        return None if t in 空 or t == '現在' else t

    @staticmethod
    def 拆分母(分母):
        import re
        m = re.fullmatch('(\\d[\\d,]*(?:\\.\\d+)?)\\s+(.+)', str(分母).strip())
        return (m.group(2), num(m.group(1))) if m else (分母, None)

    def 率(self, 主體, 分母, 分子, 建=False):
        分母 = self.拆分母(分母)[0]
        t = getattr(self.w, '每組表', {})
        for k in ([f'{主體}:{分母}'] if 主體 not in 空 else []) + [分母]:
            if (k, 分子) in t:
                return t[k, 分子]
        if not 建:
            同 = [v for (c, x), v in t.items() if x == 分子 and c.split(':')[-1] == 分母]
            if len(同) == 1:
                return 同[0]
            raise 拒(f'沒有這個率：{分子}／{分母}')
        return P.組量(self.w, 分母 if 主體 in 空 else f'{主體}:{分母}', 分子)

    def 時名(self, t):
        if t in 空 or t in ('起', '現在'):
            return t
        if self.開['時點別名'] and str(t).strip().lower() in _末別名:
            return '末'
        if self.開['時點別名'] and str(t).strip().lower() in _起別名:
            return '起'
        if self.開['時點別名'] and str(t).strip().lower() in _現在別名:
            return '現在'
        return t

    def 花錢沒接(self, o):
        for s in getattr(self, '事實行', []):
            p = s.get('參數') or []
            if s.get('概念') == '問題' or not p:
                continue
            if str(p[0]) == '名值' and len(p) > 1:
                片 = str(p[1]).lower().split('·')
                if len(片) >= 2 and 片[1] == str(o).lower() and (片[0] in ('buy', 'pay', 'spend', 'cost')):
                    return True
                continue
            if str(p[0]).lower() != str(o).lower():
                continue
            if _re.search('\\b(buy|buys|bought|pay|pays|paid|spend|spends|spent|cost|costs)\\b', str(s.get('原文', '')).lower()):
                return True
        return False

    def E(self, x, 率可=False):
        w, c = (self.w, 概(x))
        if c is None:
            if x in 未知 or x in 空:
                raise 拒('式子裡有未知或空')
            return 式.常(num(x))
        p = x['參數']
        if (r := 對應.問('所求', self, c, p, 率可)) is not None:
            return r
        if c in ('擁有', '指代'):
            o, i, v, t = (p + ['—'])[:4] if c == '擁有' else (p[0], p[1], '？', (p + ['—'])[2])
            t = self.時名(t)
            if t == '末' and v in 未知 and ((o, i) in w.階段):
                return w.末(o, i)
            if t == '末':
                t = '現在'
            if v not in 未知:
                return self.E(v)
            if self.開['時點別名'] and t not in 空 and (t not in ('起', '現在')) and ((o, f'{i}＠{t}') in w.階段 or (self.可建 and 方程參照建帳開)):
                return w.量(o, f'{i}＠{t}')
            if (o, i) not in w.階段 and (not self.開['參照建帳']):
                raise 拒(f'沒有這個帳：{o}／{i}')
            if t == '起':
                return w.起(o, i)
            try:
                if getattr(self, '所求中', False) and t == '現在' and ((o, i) in self.明起) and ((o, i) not in self.動過) and ((o, i, '現在') not in self.用到) and self.花錢沒接(o):
                    raise 拒(f'問現在、帳上只有起始、中間沒有事件：{o}／{i}')
                return w.量(o, i) if t in ('現在',) + 空 else w.量(o, i, t)
            except ValueError as e:
                raise 拒(str(e))
        if c in ('加', '減', '乘', '除'):
            if len(p) < 2 or (c == '除' and len(p) != 2):
                raise 拒(f'{c} 的參數個數不對：{len(p)}')
            可 = c in ('乘', '除') or 率可
            xs = [self.E(q, 率可=可) for q in p]
            r = xs[0]
            for y in xs[1:]:
                r = {'加': lambda: r + y, '減': lambda: r - y, '乘': lambda: w.乘(r, y), '除': lambda: w.除(r, y)}[c]()
            return r
        if c == '負':
            return -self.E(p[0], 率可=率可)
        if c == '換算' and len(p) == 3:
            if not self.開['目標預設換算']:
                raise 拒('式子不支援：換算')
            return w.乘(self.E(p[0], 率可=率可), 換算率(p[1], p[2]))
        if c == '個數' and len(p) == 1 and isinstance(p[0], list) and (len(set(map(str, p[0]))) == len(p[0]) >= 1) and self.開['目標預設換算']:
            from .底層 import _說一
            一 = _說一()
            return 式.常(字面(len(p[0]), str(len(p[0])), None if 一 is None else ('加',) + (一,) * len(p[0]) if len(p[0]) > 1 else 一))
        if c == '遺失' and len(p) >= 2 and self.開['時點別名'] and ((p[0], p[1]) in w.階段):
            return w.差(w.起(p[0], p[1]), w.量(p[0], p[1]))
        if c == '目標' and len(p) == 3 and (p[2] in 未知) and ((p[0], p[1]) in self.目標):
            return self.目標[p[0], p[1]]
        raise 拒(f'式子不支援：{c}')

    def 部分帳(self, 整體, 部分, 物):
        w = self.w
        甲, 乙 = ((部分, 物) in w.階段, (整體, 部分) in w.階段 and 整體 not in 未知)
        if 甲 == 乙:
            raise 拒(f'部分的帳不明：{部分}／{物}')
        return w.量(部分, 物) if 甲 else w.量(整體, 部分)

    def 收尾(self):
        w = self.w
        for s in self.延後:
            整, 部, 物 = s['參數']
            if 整 in 未知:
                continue
            if (整, 物) not in w.階段:
                raise 拒(f'沒有整體的帳：{整}／{物}')
            R.部分整體(w, w.量(整, 物), [self.部分帳(整, x, 物) for x in 部])

    def 事實(self, s):
        w, c, p = (self.w, 概(s), s['參數'])
        self.當前帳 = (p[0], p[1]) if c == '變化' and len(p) >= 2 else (p[0], p[2]) if c == '移轉' and len(p) >= 3 else None
        if 對應.問('事實', self, s):
            return
        if c == '擁有':
            o, i, v, t = (p + ['—'])[:4]
            t = self.時名(t)
            for 名 in (o,):
                if not s.get('方言量') and len(str(名).split()) >= 2 and any((q in str(名).lower().split() for q in ('pair', 'pairs', 'dozen', 'dozens', 'couple'))):
                    raise 拒(f'主體帶量詞、沒換算：{名}')
            if t == '末':
                if v in 未知:
                    w.量(o, i)
                    return
                self.延後末.append(s)
                return
            if self.開['時點別名'] and t not in 空 and (t not in ('起', '現在')):
                if v not in 未知:
                    w.設(w.量(o, f'{i}＠{t}'), self.E(v))
                else:
                    w.量(o, f'{i}＠{t}')
                return
            if v in 未知:
                w.量(o, i)
                return
            val = self.E(v)
            if t == '起' or (t in 空 and (o, i) not in self.動過):
                if (o, i, '起') in self.用到:
                    raise 拒(f'同帳兩個起始：{o}／{i}')
                self.用到.add((o, i, '起'))
                if t == '起':
                    self.明起.add((o, i))
                w.設(w.起(o, i), val)
            elif t == '現在':
                if self.開['隱含變化'] and (o, i, '起') in self.用到 and ((o, i) not in self.動過):
                    if not 對應.問('隱含變化', self, o, i):
                        w.帳本(o, i, w.未知數(f'隱含變化.{o}.{i}'))
                    self.動過.add((o, i))
                w.設(w.末(o, i) if s.get('期末') else w.量(o, i), val)
            else:
                raise 拒(f'擁有 時點不明：{t}')
        elif c == '變化':
            o, i, v = p[:3]
            if v in 未知:
                raise 拒('變化量未知')
            w.帳本(o, i, self.E(v), self.時(p, 3))
            self.動過.add((o, i))
        elif c == '移轉':
            a, b, i, v = p[:4]
            if v in 未知:
                raise 拒('移轉量未知')
            q = self.E(v)
            t = self.時(p, 4)
            w.帳本(a, i, -q, t)
            w.帳本(b, i, q, t)
            self.動過 |= {(a, i), (b, i)}
        elif c == '方程' and len(p) == 2 and self.開['方程']:
            self.可建 = True
            try:
                w.設(self.E(p[0], 率可=True), self.E(p[1], 率可=True))
            finally:
                self.可建 = False
        elif c in ('目標', '預設值', '換算') and (not self.開['目標預設換算']):
            raise 拒(f'轉換層未涵蓋：{c}')
        elif c == '目標' and len(p) == 3:
            if p[2] not in 未知:
                self.目標[p[0], p[1]] = self.E(p[2])
        elif c == '預設值':
            pass
        elif c == '換算' and len(p) == 3:
            換算率(p[1], p[2])
        else:
            raise 拒(f'轉換層未涵蓋：{c}')
_時間 = ('second', 'minute', 'hour', 'day', 'week', 'month', 'year', 'decade')
_字面換算 = {('除', 60): {'minute': 'hour', 'second': 'minute'}, ('乘', 60): {'hour': 'minute', 'minute': 'second'}, ('除', 7): {'day': 'week'}, ('乘', 7): {'week': 'day'}, ('除', 12): {'month': 'year'}, ('乘', 12): {'year': 'month'}, ('除', 24): {'hour': 'day'}, ('乘', 24): {'day': 'hour'}, ('乘', 52): {'year': 'week'}, ('除', 52): {'week': 'year'}}

def _單位名(u):
    u = str(u).strip().lower()
    u = _別名.get(u, u)
    return u[:-1] if u.endswith('s') and u[:-1] in _時間 else u

def 單位(x):
    from collections import Counter
    c = 概(x)
    if c is None:
        return (Counter(), Counter()) if x not in 未知 and x not in 空 else None
    p = x['參數']

    def 約(n, d):
        共 = n & d
        return (n - 共, d - 共)
    try:
        if c in ('擁有', '指代'):
            return (Counter([_單位名(p[1])]), Counter())
        if c == '速率':
            o, a, v, b = p if len(p) == 4 else ['—'] + p
            return (Counter([_單位名(a)]), Counter([_單位名(轉.拆分母(b)[0])]))
        if c in ('每組', '分配'):
            return (Counter([_單位名(p[1])]), Counter([_單位名(p[0])]))
        if c == '換算':
            u = 單位(p[0])
            if u is None:
                return None
            a_, b_ = (_單位名(p[1]), _單位名(p[2]))
            n, d = (Counter(u[0]), Counter(u[1]))
            for 邊 in (n, d):
                if 邊[a_]:
                    邊[b_] += 邊[a_]
                    del 邊[a_]
            return (n, d)
        if c == '負':
            return 單位(p[0])
        if c in ('加', '減'):
            us = [單位(q) for q in p]
            有 = [u for u in us if u is not None and (u[0] or u[1])]
            return 有[0] if 有 and all((u == 有[0] for u in 有)) and (None not in us) else None
        if c in ('乘', '除'):
            us = [單位(q) for q in p]
            if None in us:
                return None
            n, d = (Counter(us[0][0]), Counter(us[0][1]))
            for q, u in zip(p[1:], us[1:]):
                if c == '乘':
                    n, d = (n + u[0], d + u[1])
                else:
                    n, d = (n + u[1], d + u[0])
                if 概(q) is None:
                    try:
                        表 = _字面換算.get((c, int(num(q))), {}) if num(q).denominator == 1 else {}
                    except 拒:
                        表 = {}
                    for 原, 目 in 表.items():
                        if n[原] == 1 and sum((n[t] for t in _時間)) == 1:
                            del n[原]
                            n[目] += 1
                            break
            return 約(n, d)
    except (IndexError, TypeError, KeyError):
        return None
    return None

def 時間單位守門(ask):
    import json as _j, re as _r
    q = (ask.get('原文') or '').lower()
    時 = '|'.join(_時間)
    m = _r.search('how (?:many|long in) (?:more |fewer |full |whole |total )?(' + 時 + ')s?\\b', q)
    per = _r.search('\\b(?:per|an|each|every) (' + 時 + ')\\b', q) if _r.search('\\b(?:speed|rate|average|per)\\b', q) else None
    u = 單位(ask['參數'][0])
    if u is not None:
        分子時 = [t for t in u[0] if t in _時間]
        分母時 = [t for t in u[1] if t in _時間]
        if m and len(分子時) == 1 and (not 分母時) and (sum(u[0].values()) == 1) and (分子時[0] != m.group(1)):
            return f'所求時間單位對不上：問 {m.group(1)}，式子算出來是 {分子時[0]}'
        if per and (not m) and (len(分母時) == 1) and (分母時[0] != per.group(1)):
            return f'所求時間單位對不上：問每 {per.group(1)}，式子算出來是每 {分母時[0]}'
        return None
    if not m:
        return None
    問 = m.group(1)
    字 = set(_r.findall('[a-z]+', _j.dumps(ask['參數'], ensure_ascii=False).lower()))
    有 = {t for t in _時間 if t in 字 or t + 's' in 字}
    return f'所求時間單位對不上：問 {問}，式子裡是 {sorted(有)}' if 有 and 問 not in 有 else None
import sys as _sys
補集問守 = '--不要A3二九補集問' not in _sys.argv

def 補集問(ask, parsed):
    import json as _j, re as _r
    q = (ask.get('原文') or '').lower().replace('’', "'")
    段 = q[max(q.rfind('how '), q.rfind('what '), 0):]
    ws = _r.findall("(?:\\b(?:is|are|was|were) not|\\b(?:isn't|aren't|wasn't|weren't)|\\bother than|\\bexcept)\\s+(?:a |an |the |any )?([a-z]+)", 段)
    if not ws:
        return None

    def 字們(x):
        return {w.rstrip('s') for w in _r.findall('[a-z]+', _j.dumps(x, ensure_ascii=False).lower())}
    問字 = 字們(ask['參數'])
    事字 = set()
    for s in parsed:
        if 概(s) not in ('問題', '未讀'):
            事字 |= 字們([y for y in s.get('參數', []) if isinstance(y, str)])
    for w in ws:
        w2 = w.rstrip('s')
        if len(w2) >= 3 and w2 in 事字 and (w2 not in 問字):
            return f'問句問補集（not {w}），所求卡是整體那本帳'
    return None

def _字面們(x, out=None):
    out = [] if out is None else out
    if isinstance(x, dict):
        for q in x.get('參數', []):
            _字面們(q, out)
    elif isinstance(x, list):
        for q in x:
            _字面們(q, out)
    elif x not in 未知 and x not in 空:
        try:
            out.append(F(num(x)))
        except 拒:
            pass
    return out

def _是數(x):
    try:
        F(str(x).replace(',', ''))
        return True
    except (ValueError, ZeroDivisionError):
        return False

def 常識行(parsed):
    import re
    try:
        import 解析 as J
    except ImportError:
        return parsed
    out = []
    for s in parsed:
        p = s.get('參數') or ['']
        m = re.fullmatch('\\s*(.+?\\.)\\s*#?\\s*常識\\s*', str(p[0])) if 概(s) == '未讀' else None
        if m:
            try:
                新 = [x for x in J.parse([m.group(1) + ' "常識" #0']) if 概(x) != '未讀']
            except Exception:
                新 = []
            if len(新) == 1:
                out.append(dict(新[0], 原文='', 句號=s.get('句號'), 出處='常識', 已確認=True))
                continue
        out.append(s)
    return out
_常用數 = {0, 1, 2, 7, 10, 12, 24, 52, 60, 100, 365, 1000}
_舊分數詞 = {'third': '3', 'fourth': '4', 'quarter': '4', 'fifth': '5', 'sixth': '6', 'eighth': '8', 'tenth': '10'}

def _分數詞換數(題文):
    import re
    import sys
    表 = _舊分數詞
    if '--不要A2共用分數詞' not in sys.argv:
        try:
            import 共用前處理 as _共
        except ImportError:
            import importlib.util
            from pathlib import Path
            _sp = importlib.util.spec_from_file_location('共用前處理', Path(__file__).resolve().parent.parent / '共用前處理.py')
            _共 = importlib.util.module_from_spec(_sp)
            _sp.loader.exec_module(_共)
            sys.modules.setdefault('共用前處理', _共)
        表 = {w: str(n) for w, n in _共.分母.items() if not w.startswith('hal')}
    pat = '\\b(' + '|'.join(sorted(表, key=len, reverse=True)) + ')s?\\b'
    return re.sub(pat, lambda m: 表[m.group(1).lower()], 題文, flags=re.I)

def 自算數守門(parsed, 題文=None):
    from .原句 import 找數
    import re
    if not 題文:
        return None
    文 = _分數詞換數(題文)
    常 = set()

    def 收(x, 出):
        if isinstance(x, dict):
            for y in x.get('參數', []):
                收(y, 出)
        elif isinstance(x, (list, tuple)):
            for y in x:
                收(y, 出)
        elif isinstance(x, str):
            for y in x.strip().lstrip('+-').rstrip('%').split('/'):
                if re.fullmatch('\\d[\\d,]*(?:\\.\\d+)?', y):
                    出.add(y.replace(',', ''))
    for s in parsed:
        if s.get('出處') == '常識' or 概(s) in ('預設值', '常識'):
            收(s.get('參數', []), 常)
    for s in parsed:
        if 概(s) in ('問題', '方程'):
            數們 = set()
            收(s.get('參數', []), 數們)
            for v in sorted(數們):
                if float(v) in _常用數 or v in 常 or 找數(文, v):
                    continue
                return f'式子裡的數 {v} 題目裡找不到（自己先算過了？）'
    return None
位置說明開 = '--不要守bug修位置說明' not in __import__('sys').argv

def _沒用位置(x):
    n = x.get('句號')
    if n is not None or not 位置說明開:
        return f'第 {n} 句'
    原 = str(x.get('原文') or '').strip()
    return f'原文「{原[:40]}」' if 原 else f"沒有句號，行＝{str(x.get('參數'))[:40]}"
未用通報開 = '--不要A1二七未用通報' not in _sys.argv
未用進主答開 = '--不要A1二七未用進主答' not in _sys.argv
未用進主答族 = {'容量上限'}
通報錄 = []

def _未用族(x):
    原 = str(x.get('原文') or '') if isinstance(x, dict) else ''
    if _re.search('\\b(?:could|can|will|would|may)\\s+(?:only\\s+)?(?:seat|hold|fit|carry|accommodate|sleep)\\b|\\bcapacity\\b|\\bat most\\b|\\bmaximum\\b|\\bup to\\b', 原, _re.I):
        return '容量上限'
    return 概(x) + '·其他'
中間值可分數 = True

def 答(parsed, 守門=True, 比例份=False, 開=None, 行守門=None, 題文=None):
    t = 轉(比例份=比例份, 開=開)
    if t.開['常識行']:
        parsed = 常識行(parsed)
    try:
        asks = [s for s in parsed if 概(s) == '問題']
        if len({str(a['參數']) for a in asks}) != 1:
            raise 拒('問題不是剛好一個')
        if 守門 and (g := 時間單位守門(asks[0])):
            raise 拒(g)
        if 守門 and 補集問守 and (g := 補集問(asks[0], parsed)):
            raise 拒(g)
        if 守門 and t.開.get('字面數出處') and (g := 自算數守門(parsed, 題文)):
            raise 拒(g)
        t.事實行 = parsed
        足跡 = []
        不知道 = []
        名詞行 = []
        for s in parsed:
            if 概(s) == '未讀':
                if s.get('可略') and t.開.get('未讀當名詞'):
                    不知道.append({'句號': s.get('句號'), '行': str(s['參數'][0])[:120], '為什麼': str(s['參數'][1] if len(s['參數']) > 1 else '')[:80]})
                    continue
                raise 拒('有未讀句')
            if 概(s) != '問題':
                if 行守門 is not None and s.get('出處') != '常識' and (why := 行守門(s)):
                    raise 拒(f"出處守門（第 {s.get('句號')} 句）：{why}")
                a, b = (len(t.w.方程), len(t.w.乘積))
                try:
                    t.事實(s)
                except (ValueError, 拒) as e:
                    if t.開['當名詞'] and str(e).startswith(('轉換層未涵蓋', '式子不支援')):
                        del t.w.方程[a:], t.w.乘積[b:]
                        名詞行.append((s, str(e)))
                        continue
                    raise 拒(str(e))
                vs = {k for e in t.w.方程[a:] for k in e if k} | {k for tr in t.w.乘積[b:] for e in tr for k in e if k}
                if vs:
                    足跡.append((s, vs))
        for s in list(t.延後末):
            a, b = (len(t.w.方程), len(t.w.乘積))
            s2 = dict(s, 參數=list(s['參數'][:3]) + ['現在'] + list(s['參數'][4:]), 期末=True)
            try:
                t.事實(s2)
            except (ValueError, 拒) as e:
                raise 拒(str(e))
            vs = {k for e in t.w.方程[a:] for k in e if k} | {k for tr in t.w.乘積[b:] for e in tr for k in e if k}
            if vs:
                足跡.append((s, vs))
        t.延後末 = []
        for s in list(t.延後):
            a, b = (len(t.w.方程), len(t.w.乘積))
            t.延後 = [s]
            try:
                t.收尾()
            except ValueError as e:
                raise 拒(str(e))
            vs = {k for e in t.w.方程[a:] for k in e if k}
            if vs:
                足跡.append((s, vs))
        t.延後 = []
        try:
            t.所求中 = True
            目標 = t.E(asks[0]['參數'][0], 率可=概(asks[0]['參數'][0]) in ('速率', '每組', '分配', '單價'))
        except ValueError as e:
            raise 拒(str(e))
        finally:
            t.所求中 = False
        for f in 對應.點['收尾']:
            f(t)
        連 = {k for k in 目標 if k}
        組 = [{k for k in e if k} for e in t.w.方程] + [{k for e in tr for k in e if k} for tr in t.w.乘積]
        動 = True
        while 動:
            動 = False
            for g in 組:
                if g & 連 and (not g <= 連):
                    連 |= g
                    動 = True
        if 名詞行:
            連名 = set()
            for (o, i), vs in t.w.階段.items():
                if any((set((k for k in v if k)) & 連 for v in vs)):
                    連名 |= {str(o).lower(), str(i).split('｜')[0].split('＠')[0].lower()}
            for (容, 分子), v in getattr(t.w, '每組表', {}).items():
                if set((k for k in v if k)) & 連:
                    連名 |= {x.lower() for x in str(容).split(':') if x} | {str(分子).lower()}

            def 名(x):
                if isinstance(x, dict):
                    return set().union(*[名(q) for q in x.get('參數', [])]) if x.get('參數') else set()
                if isinstance(x, list):
                    return set().union(*[名(q) for q in x]) if x else set()
                return {str(x).lower()} if isinstance(x, str) and x not in 未知 and (x not in 空) and (not _是數(x)) else set()
            for s, why in 名詞行:
                if 名(s) & 連名 - {'現在', '起'}:
                    raise 拒(why)
        r = t.w.解詳(目標)
        if r['狀態'] != '唯一':
            raise 拒('解不出（資料不足）' if r['狀態'] == '欠定' else f"{r['狀態']}：{r['原因']}")
        v = r['值']
        式字 = []
        for tk in (r.get('式') or '').split():
            try:
                式字.append(F(tk))
            except ValueError:
                pass

        def 字面都在式裡(x):
            ls = _字面們(x)
            return bool(ls) and all((l in 式字 or (abs(l).numerator in 式字 and abs(l).denominator in 式字) for l in ls))
        沒用 = [x for x, vs in 足跡 if not vs & 連]
        if t.開['字面算用到']:

            def _子集名值行(x):
                if not 子集字面開:
                    return False
                q = x.get('參數', []) if isinstance(x, dict) else []
                return len(q) >= 2 and str(q[0]) == '名值' and str(q[1]).startswith('subset·')
            沒用 = [x for x in 沒用 if _子集名值行(x) or not 字面都在式裡(x)]
        通報未用 = None
        if 守門 and 沒用 and (not t.開.get('事實可不用')):
            _msg = f'有事實沒用到：{概(沒用[0])}（{_沒用位置(沒用[0])}）'
            if 未用進主答開 and _未用族(沒用[0]) in 未用進主答族:
                沒用 = []
            elif 未用通報開 and asks[0].get('出處') != '量綱鏈推算':
                通報未用 = _msg
            else:
                raise 拒(_msg)
        if v < 0:
            raise 拒('答案為負')
        式 = r.get('式')
        if t.開['取整'] and v.denominator != 1:
            import re as _r
            全文 = ' '.join(dict.fromkeys((str(s.get('原文') or '') for s in parsed))).lower()
            if _r.search('\\bround(?:ed|ing)?\\b|to the nearest', 全文):
                v = 字面((v.numerator * 2 + v.denominator) // (2 * v.denominator))
                式 = f'四捨五入 {式}' if 式 else None
        整法 = asks[0].get('取整')
        if 整法 and v.denominator != 1:
            n = v.numerator // v.denominator
            v = 字面(n if 整法 == '下' else n + 1 if 整法 == '上' else (v.numerator * 2 + v.denominator) // (2 * v.denominator))
            式 = f"{ {'下': '無條件捨去', '上': '無條件進位'}.get(整法, '四捨五入')} {式}" if 式 else None
        if 守門 and v.denominator != 1 and (not (中間值可分數 and asks[0].get('出處') == '量綱鏈推算')):
            raise 拒('非整數答案')
        import collections
        行 = sorted({x.get('句號') for x, vs in 足跡 if vs & 連 and isinstance(x.get('句號'), int)} | {a.get('句號') for a in asks if isinstance(a.get('句號'), int)})
        呼 = collections.Counter((誰 for 誰, _ in t.w.紀錄 if 誰 != '（直接）'))
        行 = sorted(set(行) | {x.get('句號') for x, vs in 足跡 if not vs & 連 and isinstance(x.get('句號'), int)})
        from 說式 import 數 as _說
        _res = _說.交字({'status': 'ok', 'value': str(F(v)), 'reason': '', '式': 式, '用了行': 行, '不知道': 不知道, '暫定': parsed[0].get('方言暫定') or [] if parsed and isinstance(parsed[0], dict) else [], '待決乘積': r.get('待決乘積', 0), '概念呼叫': dict(呼), '概念': sorted({概(x) for x, _ in 足跡}), '當名詞': [(s.get('句號'), why) for s, why in 名詞行], '沒用行': [(x.get('句號'), sorted(_平字(x))) for x in 沒用], '沒用概念': [(x.get('句號'), 概(x), str(x.get('原文') or '')[:60]) for x in 沒用], '當名詞帶數': [(s.get('句號'), why, [str(v) for v in _字面們(s)]) for s, why in 名詞行 if _字面們(s)], '沒用備忘': [(種, str(鍵)[:60], 句號) for 種, 鍵, 句號 in t.w.沒用到的備忘()]}, v, 跑VM=asks[0].get('出處') != '量綱鏈推算')
        if 通報未用:
            _報 = {'status': '拒', 'value': None, 'reason': 通報未用, '通報答': str(F(v)), '通報': [f'【未用：干擾】{概(沒用[0])}（{_沒用位置(沒用[0])}）'], '通報族': _未用族(沒用[0]), '式': 式}
            通報錄.append(_報)
            return _報
        return _res
    except 拒 as e:
        return {'status': '拒', 'value': None, 'reason': str(e)}
    except (KeyError, IndexError, TypeError, ZeroDivisionError) as e:
        return {'status': '拒', 'value': None, 'reason': f'格式例外：{type(e).__name__}'}

def 算式(s):
    tok = s.split()

    def 讀(i):
        t = tok[i]
        if t == '四捨五入':
            v, j = 讀(i + 1)
            return (F((v.numerator * 2 + v.denominator) // (2 * v.denominator)), j)
        if t == '負號':
            v, j = 讀(i + 1)
            return (-v, j)
        if t in ('加', '減', '乘', '除'):
            a, j = 讀(i + 1)
            b, k = 讀(j)
            return ({'加': a + b, '減': a - b, '乘': a * b}[t] if t != '除' else a / b, k)
        return (F(t), i + 1)
    v, j = 讀(0)
    if j != len(tok):
        raise ValueError('式沒讀完')
    return v

def 腦行守門(B, parsed, 精簡=True):
    texts = list(dict.fromkeys((s.get('原文') for s in parsed if s.get('原文') and s.get('出處') != '無')))
    allow = set()
    for t in texts:
        allow |= B.allowed_numbers(t)
    全文 = ' '.join(texts)

    def 有除(x):
        if isinstance(x, dict):
            return x.get('概念') == '除' or any((有除(q) for q in x.get('參數', [])))
        return isinstance(x, list) and any((有除(q) for q in x))
    全字面 = set()
    for s in parsed:
        全字面 |= set(_字面們(s))

    def 丟掉的分母數(s, 整題=False):
        import re as _r
        p = s.get('參數', [])
        den = p[3] if 概(s) == '速率' and len(p) == 4 else p[2] if 概(s) == '速率' and len(p) == 3 else p[0] if 概(s) in ('每組', '分配') else None
        src = s.get('原文')
        if not isinstance(den, str) or den in 空 or (not src):
            return None
        den = 轉.拆分母(den)[0]
        text = _r.sub('(?<=\\d)\\s*/\\s*(?=[a-z])', ' per ', src.lower())
        toks = _r.findall('\\$?\\d[\\d,]*(?:\\.\\d+)?|[a-z]+', text.replace('-', ' '))
        Ms = []
        for i, w_ in enumerate(toks):
            if B.unit_match(w_, den):
                pw = toks[i - 1] if i else ''
                n = None
                if _r.match('^\\$?\\d', pw):
                    n = F(pw.lstrip('$').replace(',', ''))
                elif pw in B.WORDNUM and pw not in ('a', 'an', 'once', 'single'):
                    n = F(B.WORDNUM[pw])
                Ms.append(n)
        if not Ms and (not 整題):
            return 丟掉的分母數(dict(s, 原文=全文), 整題=True)
        if Ms and all((n is not None and n != 1 for n in Ms)):
            for n in Ms:
                if n not in 全字面:
                    return n
        return None

    def f(s):
        why = B.provenance_check(s, allow, 全文)
        if why and (精簡 or why.startswith('速率分母不是每 1')):
            why = None
        if not why and 概(s) in ('速率', '每組', '分配'):
            m = 丟掉的分母數(s)
            why = f'速率分母的數被讀丟：原文每 {m} 個，卡上沒有 {m}' if m is not None else None
        if False:
            why = None
        if not why and 概(s) in ('變化', '移轉'):
            p = B.periodic_once(s)
            why = f'週期事件只算一次：原文「{p}」' if p else None
        return why
    return f

def 疊(*守門們):
    gs = [g for g in 守門們 if g is not None]

    def f(s):
        for g in gs:
            why = g(s)
            if why:
                return why
        return None
    return f if gs else None
對應.載入()
預設開.update({k: v for k, v in 對應.開關.items() if k not in 預設開})
寬.update(dict.fromkeys(對應.開關, True))
from . import 開關表 as _開關表
寬.clear()
寬.update({k: False for k in 預設開})
寬.update({k: v for k, v in _開關表.檔('寬').items() if k in 預設開})
全功能 = {k: False for k in 預設開}
全功能.update({k: v for k, v in _開關表.檔('全功能').items() if k in 預設開})

def _平字(x):
    出 = set()

    def 走(z):
        if isinstance(z, dict):
            for y in z.get('參數', []) or []:
                走(y)
        elif isinstance(z, list):
            for y in z:
                走(y)
        elif isinstance(z, str):
            出.add(z.strip().lower())
    走(x)
    return 出

def 層守門(parsed):
    g = 疊(*[f(parsed) for f in 對應.點['守門']])
    return None if g is None else lambda s: None if s.get('已確認') else g(s)

def __getattr__(名):
    for f in 對應.點['守門']:
        if f.__name__ == 名:
            return f
    raise AttributeError(名)
