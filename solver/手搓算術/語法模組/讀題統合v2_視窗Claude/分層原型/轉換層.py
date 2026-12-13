# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
from 底層 import 世界, 式
import 買賣層 as M
import 產出層 as P
M.錢 = 'usd'
未知 = ('？', '?')
空 = ('—', '-')

class 拒(Exception):
    pass

def num(x):
    s = str(x).strip().replace(',', '')
    try:
        return F(s[:-1]) / 100 if s.endswith('%') else F(s)
    except (ValueError, ZeroDivisionError):
        raise 拒(f'不是數字：{x}')

def 概(x):
    return x.get('概念') if isinstance(x, dict) else None

class 轉:

    def __init__(self):
        self.w = 世界()
        self.動過 = set()
        self.用到 = set()

    @staticmethod
    def 時(p, k):
        t = p[k] if len(p) > k else '—'
        return None if t in 空 or t == '現在' else t

    def 率(self, 主體, 分母, 分子, 建=False):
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

    def E(self, x):
        w, c = (self.w, 概(x))
        if c is None:
            if x in 未知 or x in 空:
                raise 拒('式子裡有未知或空')
            return 式.常(num(x))
        p = x['參數']
        if c in ('擁有', '指代'):
            o, i, v, t = (p + ['—'])[:4] if c == '擁有' else (p[0], p[1], '？', (p + ['—'])[2])
            if v not in 未知:
                return self.E(v)
            if (o, i) not in w.階段:
                raise 拒(f'沒有這個帳：{o}／{i}')
            if t == '起':
                return w.起(o, i)
            try:
                return w.量(o, i) if t in ('現在',) + 空 else w.量(o, i, t)
            except ValueError as e:
                raise 拒(str(e))
        if c == '速率':
            o, a, v, b = p if len(p) == 4 else ['—'] + p
            return self.率(o, b, a) if v in 未知 else self.E(v)
        if c in ('每組', '分配'):
            return self.率('—', p[0], p[1]) if p[2] in 未知 else self.E(p[2])
        if c == '單價':
            if p[1] not in 未知:
                return self.E(p[1])
            if not any((k[0] == p[0] for k in M._帳(w)['價'])):
                raise 拒(f'沒有這個單價：{p[0]}')
            return M.價(w, p[0])
        if c == '成本':
            hit = [m for a, i, _, m in M._帳(w)['買'] if a == p[0] and i == p[1]]
            if not hit:
                raise 拒(f'沒有這筆成本：{p[0]}／{p[1]}')
            return w.和(hit)
        if c in ('加', '減', '乘', '除'):
            a, b = (self.E(p[0]), self.E(p[1]))
            return {'加': lambda: a + b, '減': lambda: a - b, '乘': lambda: w.乘(a, b), '除': lambda: w.除(a, b)}[c]()
        if c == '負':
            return -self.E(p[0])
        raise 拒(f'式子不支援：{c}')

    def 事實(self, s):
        w, c, p = (self.w, 概(s), s['參數'])
        if c == '擁有':
            o, i, v, t = (p + ['—'])[:4]
            if v in 未知:
                w.量(o, i)
                return
            val = self.E(v)
            if t == '起' or (t in 空 and (o, i) not in self.動過):
                if (o, i, '起') in self.用到:
                    raise 拒(f'同帳兩個起始：{o}／{i}')
                self.用到.add((o, i, '起'))
                w.設(w.起(o, i), val)
            elif t == '現在':
                w.設(w.量(o, i), val)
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
        elif c == '成本':
            o, i, v = p[:3]
            M.花費(w, o, i, None if v in 未知 else self.E(v))
            self.動過.add((o, M.錢))
        elif c in ('購買', '賣出'):
            o, i, n, pr = p[:4]
            n = None if n in 未知 else self.E(n)
            if 概(pr) in ('單價', '速率') or (概(pr) is None and pr not in 未知 and (pr not in 空)):
                try:
                    pr = self.E(pr)
                except 拒:
                    pr = None
            else:
                pr = None
            if c == '購買':
                M.購買(w, o, i, w.未知數('買量') if n is None else n, pr)
            else:
                M.賣出(w, o, i, n, pr)
            self.動過 |= {(o, i), (o, M.錢)}
        elif c == '單價':
            if p[1] in 未知:
                return
            M.單價(w, p[0], self.E(p[1]))
        elif c == '速率':
            o, a, v, b = p if len(p) == 4 else ['—'] + p
            if v not in 未知:
                w.設(self.率(o, b, a, 建=True), self.E(v))
        elif c in ('每組', '分配'):
            if p[2] not in 未知:
                w.設(self.率('—', p[0], p[1], 建=True), self.E(p[2]))
        elif c in ('比較差', '比較倍') and len(p) == 4:
            t, b, i, v = p
            if v in 未知:
                w.量(t, i)
                w.量(b, i)
                return
            w.設(w.量(t, i), w.量(b, i) + self.E(v) if c == '比較差' else w.乘(self.E(v), w.量(b, i)))
        else:
            raise 拒(f'轉換層未涵蓋：{c}')

def 答(parsed, 守門=True):
    t = 轉()
    try:
        asks = [s for s in parsed if 概(s) == '問題']
        if len({str(a['參數']) for a in asks}) != 1:
            raise 拒('問題不是剛好一個')
        足跡 = []
        for s in parsed:
            if 概(s) == '未讀':
                raise 拒('有未讀句')
            if 概(s) != '問題':
                a, b = (len(t.w.方程), len(t.w.乘積))
                try:
                    t.事實(s)
                except ValueError as e:
                    raise 拒(str(e))
                vs = {k for e in t.w.方程[a:] for k in e if k} | {k for tr in t.w.乘積[b:] for e in tr for k in e if k}
                if vs:
                    足跡.append((s, vs))
        try:
            目標 = t.E(asks[0]['參數'][0])
        except ValueError as e:
            raise 拒(str(e))
        if 守門:
            連 = {k for k in 目標 if k}
            組 = [{k for k in e if k} for e in t.w.方程] + [{k for e in tr for k in e if k} for tr in t.w.乘積]
            動 = True
            while 動:
                動 = False
                for g in 組:
                    if g & 連 and (not g <= 連):
                        連 |= g
                        動 = True
            沒用 = [x for x, vs in 足跡 if not vs & 連]
            if 沒用:
                raise 拒(f'有事實沒用到：{概(沒用[0])}')
        try:
            v = t.w.解(目標)
        except ValueError as e:
            raise 拒(str(e))
        if v is None:
            raise 拒('解不出（資料不足）')
        if v < 0:
            raise 拒('答案為負')
        if 守門 and v.denominator != 1:
            raise 拒('非整數答案')
        import collections
        return {'status': 'ok', 'value': str(v), 'reason': '', '概念呼叫': dict(collections.Counter((a for a, _ in t.w.紀錄)))}
    except 拒 as e:
        return {'status': '拒', 'value': None, 'reason': str(e)}
    except (KeyError, IndexError, TypeError, ZeroDivisionError) as e:
        return {'status': '拒', 'value': None, 'reason': f'格式例外：{type(e).__name__}'}
