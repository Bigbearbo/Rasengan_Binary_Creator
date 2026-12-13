# -*- coding: utf-8 -*-
import re
import sys as _sys
from fractions import Fraction as F
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 說式 import 數 as _說數
螺旋宣告 = {'名': '時段推算合計', '檔': '分層\\時段推算合計.py', '階': 4, '吃': ['擁有', '增加', '倍數', '速率'], '禁': ['減少', '移轉'], '寫': ['交卷'], '來源洞': ['train-772', 'train-325', 'train-652', 'train-1848', 'train-2138', '變形-a1十時2'], '前綴': '合計·時段·時段推算合計', '開關': '--不要A1時段推算合計', '算': ['份量算.合計', '份量算.差', '份量算.積', '份量算.除', {'式': 'Σ 各時段（推算行代回）[× 單價]'}], '守': ['家族＝同謂詞同主同物不同時段、至少一段是引用式', '所求寫到每一段，或 - ＋問句合計字', '有數行只有 家族／（錢）一筆 rate／段數行（N＝段數）', '問句 N 段＝段數', '問句沒有 left／now／remain'], '入口': '量_正版卡全部（鏈尾 合資剩錢平分 後）／時段推算合計.答', '註': 'A1 第十一任；主人併時段 分群①；倍數合計 是子集（暫並存）'}
開 = '--不要A1時段推算合計' not in _sys.argv
_錢 = {'dollar', '$', 'usd'}
_錢動 = {'earn', 'make', 'collect', 'raise'}
_時單位 = {'hour', 'day', 'week', 'month', 'year', 'minute'}
_合計字 = re.compile('\\b(total|in all|altogether|combined|both|over the|during the|in the (?:two|three|four|five|six|seven|\\d+) |for the (?:two|three|four|five|six|seven|\\d+) )')
_狀態字 = re.compile('\\b(left|now|remain|remaining|end|after|before)\\b')
_數字 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7}
_時段字 = re.compile('\\b(hour|day|week|month|year|minute|morning|afternoon|evening|night|today|yesterday|tomorrow|weekend|monday|tuesday|wednesday|thursday|friday|saturday|sunday|january|february|march|april|may|june|july|august|september|october|november|december|spring|summer|fall|autumn|winter|season|quarter|semester)s?\\b')
_N段 = re.compile('\\b(two|three|four|five|six|seven|\\d+)[ -](hour|day|week|month|year|minute)s?\\b')

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '時段推算合計：開關關'}
    return _答(lines) or {'status': '拒', 'reason': '時段推算合計：不適用'}

def _物(s):
    s = EQ._格(s)
    return s[:-1] if s.endswith('e') and len(s) > 3 else s

def _正規(s):
    return ' '.join(str(s).lower().split())

def _句(raw):
    m = re.search('"([^"]*)"', raw)
    return m.group(1).lower() if m else ''

def _引用(x):
    if isinstance(x, EQ.呼) and len(x) == 4 and (str(x[2]).strip() == '?') and all((EQ._平(a) for a in x)):
        return (x.名, EQ._格(x[0]), _物(x[1]), _正規(x[3]))
    return None

def _有引用(x):
    if _引用(x) is not None:
        return True
    return isinstance(x, EQ.呼) and any((_有引用(a) for a in x))

def _算(x, 家, 值, 走):
    if not isinstance(x, EQ.呼):
        if not Z.是數(x):
            return None
        return _說數.數值(x)
    r = _引用(x)
    if r is not None:
        if r[:3] != 家 or r[3] not in 值:
            return None
        return _段(r[3], 家, 值, 走)
    if x.名 not in ('add', 'sub', 'mul', 'div') or len(x) < 2:
        return None
    vs = [_算(a, 家, 值, 走) for a in x]
    if any((v is None for v in vs)):
        return None
    if x.名 == 'add':
        return 份量.合計(vs)[0]
    if x.名 == 'mul':
        return 份量.積(vs)[0]
    if len(vs) != 2:
        return None
    if x.名 == 'sub':
        return 份量.差(vs[0], vs[1])[0]
    if vs[1] == 0:
        return None
    return 份量.除(vs[0], vs[1])[0]

def _段(T, 家, 值, 走):
    v = 值[T]
    if isinstance(v, F):
        return v
    if T in 走:
        return None
    走 = 走 | {T}
    r = _算(v, 家, 值, 走)
    if r is not None:
        值[T] = r
    return r

def _答(lines):
    行們 = [(i, _說數.標行(t, raw), raw) for i, t, raw in Z.讀行(lines)]
    asks = [(t, raw) for _, t, raw in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], EQ.呼)):
        return None
    Q, 句 = (asks[0][0][0], _句(asks[0][1]))
    if len(Q) != 4 or str(Q[2]).strip() != '?' or _狀態字.search(句):
        return None
    其他 = [t for _, t, _ in 行們 if t.名 not in ('ask', '參考算法')]
    家們 = {}
    for t in 其他:
        if len(t) != 4 or not all((EQ._平(t[i]) for i in (0, 1, 3))):
            continue
        v = t[2]
        if not (Z.是數(v) or (isinstance(v, EQ.呼) and _有引用(v))):
            continue
        家 = (t.名, EQ._格(t[0]), _物(t[1]))
        家們.setdefault(家, []).append(t)
    候 = [(家, ts) for 家, ts in 家們.items() if len(ts) >= 2 and any((isinstance(t[2], EQ.呼) for t in ts))]
    if len(候) != 1:
        return None
    家, ts = 候[0]
    V, 主, U = 家
    U說 = EQ._格(ts[0][1])
    值 = {}
    for t in ts:
        T = _正規(t[3])
        if T in ('-', '') or T in 值 or (not _時段字.search(T)):
            return None
        值[T] = _說數.數值(t[2]) if Z.是數(t[2]) else t[2]
    for T in list(值):
        if _段(T, 家, 值, frozenset()) is None:
            return None
    段們 = [值[T] for T in 值]
    if any((v <= 0 for v in 段們)) or any((Z.非整數不行(v, U) for v in 段們)):
        return None
    n = len(段們)
    Tq = _正規(Q[3])
    if Tq in ('-', ''):
        if not _合計字.search(句):
            return None
    elif not all((T in Tq for T in 值)):
        return None
    m = _N段.search(句)
    if m and (_數字.get(m.group(1)) or int(m.group(1))) != n:
        return None
    家行 = {id(t) for t in ts}
    餘 = [t for t in 其他 if id(t) not in 家行 and (EQ._事實位(t) is not None or EQ._式子行位(t) is not None)]
    段數行 = [t for t in 餘 if len(t) >= 3 and EQ._事實位(t) == 2 and (EQ._格(t[1]) in _時單位)]
    if any((Z.數值(t[2]) != n for t in 段數行)):
        return None
    餘 = [t for t in 餘 if t not in 段數行]
    主q = EQ._格(Q[0])
    合 = 份量.合計(段們)
    說 = ' + '.join((EQ._分(v) for v in 段們))
    if (Q.名 == V or Q.名 == 'have') and _物(Q[1]) == U and (主q in ('-', '所求', 主)):
        if 餘:
            return None
        return 份量.成(合, 時段推算合計=f'{說} {U說}')
    if Q.名 in _錢動 and EQ._格(Q[1]) in _錢 and (主q in ('-', '所求', 主)):
        率們 = [t for t in 餘 if t.名 in ('rate', 'price') and len(t) == 4 and (EQ._事實位(t) == 2) and (EQ._格(t[1]) in _錢) and (_物(t[3]) == U)]
        if len(率們) != 1 or len(餘) != 1:
            return None
        r = _說數.數值(率們[0][2])
        if r <= 0:
            return None
        return 份量.成(份量.積([合[0], r]), 時段推算合計=f'({說}) {U說} × {EQ._分(r)}')
    return None
