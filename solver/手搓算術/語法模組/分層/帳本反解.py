# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 分層 import 正版卡翻譯 as T
from 分層 import 兩層組式 as Z
from 分層 import 帳 as 帳體
呼, _切, _印 = (T.呼, T._切, T._印)
_問 = 帳體.問號
_數 = T._值字
開始字, 結束字, 流向 = (帳體.開始字, 帳體.結束字, 帳體.流向)
from 說式 import 數 as _說數
_數值 = _說數.數值
_X = 'X'
import sys as _sys
給四格 = '--不要A2給四格' not in _sys.argv
事件未知接不上 = '--不要C漏移轉擋' not in _sys.argv
_給字 = {'give', 'gives', 'gave', 'lend', 'lends', 'lent', 'pass', 'passes', 'hand', 'hands', 'send', 'sends', 'sent', 'donate', 'donates', 'donated'}

def _一(a, b=F(0)):
    return 帳體.一次式(a, {_X: b})

def _係(v):
    return v.get(_X, F(0))

def _鍵(t):
    return (t.名,) + tuple((_印(a) for a in t if not (isinstance(a, 呼) or str(a).strip() in _問 or _數.match(str(a).strip()))))

def _值位(t):
    for i, a in enumerate(t):
        if isinstance(a, 呼) or str(a).strip() in _問 or _數.match(str(a).strip()):
            return i
    return None

class 拒(Exception):
    pass

def 答(lines):
    樹 = []
    for l in lines:
        raw = l.strip()
        k = T.J._body_end(raw)
        t = _切(raw[:k])
        if isinstance(t, 呼):
            樹.append(_說數.標行(t, raw))
    asks = [t for t in 樹 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0]) != 1 or (not isinstance(asks[0][0], 呼)):
        return {'status': '拒', 'reason': '帳本反解：問題不是剛好一個量'}
    Q = asks[0][0]
    事實 = [t for t in 樹 if t.名 not in ('ask',)]
    表 = {}
    for t in 事實:
        if (i := _值位(t)) is not None:
            表.setdefault(_鍵(t), t)
    目鍵 = _鍵(Q)
    用到 = set()

    def 值(x, 深=0):
        if 深 > 30:
            raise 拒('引用太深')
        if not isinstance(x, 呼):
            s = str(x).strip()
            if s in _問:
                raise 拒('式子裡有空的未知')
            try:
                return _一(_數值(s))
            except (ValueError, ZeroDivisionError):
                raise 拒(f'不是數：{s}')
        n = x.名
        if n in ('add', 'sub', 'mul', 'div', 'neg'):
            v = [值(a, 深 + 1) for a in x]
            if n == 'neg':
                return _一(-v[0][None], -_係(v[0]))
            if n == 'add':
                return _一(sum((a[None] for a in v)), sum((_係(a) for a in v)))
            if n == 'sub':
                return _一(v[0][None] - sum((a[None] for a in v[1:])), _係(v[0]) - sum((_係(a) for a in v[1:])))
            if n == 'mul':
                a, b = (v[0][None], _係(v[0]))
                for w in v[1:]:
                    c, d = (w[None], _係(w))
                    if b and d:
                        raise 拒('未知乘未知')
                    a, b = (a * c, b * c if d == 0 else a * d)
                return _一(a, b)
            if n == 'div':
                a, b = (v[0][None], _係(v[0]))
                for w in v[1:]:
                    c, d = (w[None], _係(w))
                    if d or c == 0:
                        raise 拒('除以未知或 0')
                    a, b = (a / c, b / c)
                return _一(a, b)
        i = _值位(x)
        if i is None:
            raise 拒(f'式子裡的 {n} 沒有值欄')
        k = _鍵(x)
        if k == 目鍵:
            return _一(0, 1)
        if str(x[i]).strip() in _問:
            t = 表.get(k)
            if t is None:
                raise 拒(f'引用找不到：{k}')
            用到.add(id(t))
            if str(t[_值位(t)]).strip() in _問:
                raise 拒(f'引用的量也是未知：{k}')
            return 值(t[_值位(t)], 深 + 1)
        return 值(x[i], 深 + 1)

    def 帳號(t):
        n = t.名
        if n == 'have' and len(t) == 4 and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼)):
            時 = str(t[3]).strip().lower()
            if 時 in 開始字:
                return ((_印(t[0]), _印(t[1])), '開始', 1)
            if 時 in 結束字:
                return ((_印(t[0]), _印(t[1])), '結束', 1)
            return None
        if n == 'change' and len(t) == 3:
            return ((_印(t[0]), _印(t[1])), '流', 1)
        if n == 'transfer' and len(t) == 4:
            return [((_印(t[0]), _印(t[2])), '流', -1), ((_印(t[1]), _印(t[2])), '流', 1)]
        if 給四格 and n in _給字 and (len(t) == 4) and (_值位(t) == 3) and (not any((isinstance(a, 呼) for a in t[:3]))):
            return [((_印(t[0]), _印(t[2])), '流', -1), ((_印(t[1]), _印(t[2])), '流', 1)]
        if n in 流向 and len(t) in (3, 4) and (_值位(t) == 2) and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼)):
            return ((_印(t[0]), _印(t[1])), '流', 流向[n])
        return None

    def 格們(t):
        r = 帳號(t)
        return [] if r is None else r if isinstance(r, list) else [r]
    目格 = 格們(Q)
    if len(目格) != 1:
        return {'status': '拒', 'reason': '帳本反解：所求不是一本帳裡的一格'}
    帳 = 目格[0][0]
    try:
        左 = _一(0)
        有開始 = 有結束 = False
        有目 = False
        宣告 = {id(t) for t in 事實 if _值位(t) is not None and _鍵(t) == 目鍵 and (str(t[_值位(t)]).strip() in _問)}
        if any((_鍵(t) == 目鍵 and id(t) not in 宣告 for t in 事實 if _值位(t) is not None)):
            return {'status': '拒', 'reason': '帳本反解：所求那一格卡上已經有數'}
        for t in 事實:
            for 號, 種, 正 in 格們(t):
                if 號 != 帳:
                    continue
                用到.add(id(t))
                if id(t) in 宣告:
                    v = _一(0, 1)
                    有目 = True
                else:
                    v = 值(t[_值位(t)])
                if 種 == '開始':
                    有開始 = True
                    左 = _一(左[None] + v[None], _係(左) + _係(v))
                elif 種 == '結束':
                    有結束 = True
                    左 = _一(左[None] - v[None], _係(左) - _係(v))
                else:
                    左 = _一(左[None] + 正 * v[None], _係(左) + 正 * _係(v))
        if not 有目:
            號, 種, 正 = 目格[0]
            if 種 == '開始':
                有開始 = True
                左 = _一(左[None], _係(左) + 1)
            elif 種 == '結束':
                有結束 = True
                左 = _一(左[None], _係(左) - 1)
            else:
                左 = _一(左[None], _係(左) + 正)
        if not (有開始 and 有結束):
            return {'status': '拒', 'reason': '帳本反解：帳裡缺開始或結束'}
        a, b = (左[None], _係(左))
        if b == 0:
            return {'status': '拒', 'reason': '帳本反解：未知約掉了'}
        x = -a / b
    except 拒 as e:
        return {'status': '拒', 'reason': f'帳本反解：{e}'}
    for t in 事實:
        i = _值位(t)
        if i is not None and id(t) not in 用到 and (id(t) not in 宣告) and (str(t[i]).strip() not in _問):
            return {'status': '拒', 'reason': f'帳本反解：有事實沒用到（{t.名}）'}
        if 事件未知接不上 and i is not None and (id(t) not in 用到) and (id(t) not in 宣告) and (str(t[i]).strip() in _問) and (t.名 in 流向 or t.名 in ('transfer', 'change') or t.名 in _給字) and (帳 in {(_印(a), _印(b)) for a in list(t)[:2] for b in list(t)[1:3] if not isinstance(a, 呼) and (not isinstance(b, 呼))}):
            return {'status': '拒', 'reason': f'帳本反解：{t.名} 的量未知、沒記進帳（缺 格 {_印(t)}）'}
    if x <= 0:
        return {'status': '拒', 'reason': '帳本反解：答案不是正數'}
    字 = lambda z: str(z.numerator) if z.denominator == 1 else f'{z.numerator}/{z.denominator}'
    return _說數.交({'status': 'ok', 'value': 字(x), '帳': 帳}, None, x, 格式=字)
