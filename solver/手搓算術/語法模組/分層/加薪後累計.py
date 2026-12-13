# -*- coding: utf-8 -*-
import re
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 說式 import 數 as _說數
螺旋宣告 = {'名': '加薪後累計', '檔': '分層\\加薪後累計.py', '階': 3, '吃': ['速率', '百分比', '擁有', '式乘'], '禁': ['移轉', '子集'], '寫': ['交卷'], '來源洞': ['train-480'], '前綴': '分段·加薪·加薪後累計', '開關': '--不要C加薪後累計', '算': ['份量算.積', '份量算.合計', {'式': 's×m×k ＋ s×(1+p/100)×m×(N−k)'}], '守': ['所求 ask(have／earn(主或-, 錢字, ?))＋句 total', 'rate(主, X, s, 期) 剛好一筆', 'change_percent(主, X, p, after k year) 剛好一筆', 'have(主, year, N) 剛好一筆、N>k', '其他有數行只准常識 year→期'], '入口': '量_正版卡全部（鏈尾 百分比增幅 後）／加薪後累計.答', '註': 'C 第十八任；前瞻封存洞；小積木，四則交 份量算；暫解（一次加薪）'}
開 = '--不要C加薪後累計' not in _sys.argv
_錢字 = {'usd', 'dollar', 'money', 'salary', 'earning', 'income', 'pay', 'wage'}
_期數 = {'month': 12, 'week': 52, 'year': 1}
_累計 = re.compile('\\btotal\\b|\\baltogether\\b|\\bin all\\b|\\bin total\\b', re.I)
_數字 = {'a': 1, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5}
_後k年 = re.compile('^after\\s+(?:the\\s+first\\s+)?(a|one|two|three|four|five|\\d+)\\s+years?$')

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '加薪後累計：開關關'}
    return _答(lines) or {'status': '拒', 'reason': '加薪後累計：不適用'}

def _正(s):
    return ' '.join(str(s).lower().split())

def _數(x):
    if isinstance(x, EQ.呼):
        return None
    try:
        return _說數.數值(x)
    except Exception:
        return None

def _k(標):
    m = _後k年.match(_正(標))
    if not m:
        return None
    w = m.group(1)
    return int(w) if w.isdigit() else _數字[w]

def _答(lines):
    讀 = [(i, _說數.標行(t, raw), raw) for i, t, raw in Z.讀行(lines)]
    asks = [(t, raw) for _, t, raw in 讀 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], EQ.呼)):
        return None
    Q, 句 = (asks[0][0][0], asks[0][1])
    if Q.名 not in ('have', 'earn') or len(Q) < 3 or str(Q[2]).strip() not in ('?', '？'):
        return None
    if _正(EQ._格(Q[1])) not in _錢字 or not _累計.search(句):
        return None
    問主 = _正(EQ._格(Q[0]))
    行們 = [t for _, t, _ in 讀 if t.名 not in ('ask', '參考算法')]
    薪們 = [t for t in 行們 if t.名 == 'rate' and len(t) == 4 and (_正(EQ._格(t[3])) in _期數) and (_數(t[2]) is not None)]
    if len(薪們) != 1:
        return None
    薪 = 薪們[0]
    主, X, s, 期 = (_正(EQ._格(薪[0])), _正(EQ._格(薪[1])), _數(薪[2]), _正(EQ._格(薪[3])))
    if 問主 not in ('-', 主) or s <= 0:
        return None
    m = _期數[期]
    m說 = _說數.換算常數('year', 期, m) if 期 != 'year' else m
    加們 = [t for t in 行們 if t.名 == 'change_percent']
    if len(加們) != 1 or len(加們[0]) != 4:
        return None
    加 = 加們[0]
    p, k = (_數(加[2]), _k(EQ._格(加[3])))
    if _正(EQ._格(加[0])) != 主 or _正(EQ._格(加[1])) != X or p is None or (p <= 0) or (k is None):
        return None
    年們 = [t for t in 行們 if t.名 == 'have' and len(t) >= 3 and (_正(EQ._格(t[0])) == 主) and (_正(EQ._格(t[1])) in ('year', 'years'))]
    if len(年們) != 1:
        return None
    N = _數(年們[0][2])
    if N is None or N <= k or N.denominator != 1:
        return None
    已用 = {id(薪), id(加), id(年們[0])}
    for t in 行們:
        if id(t) in 已用:
            continue
        if t.名 == 'have' and len(t) >= 3 and (_正(EQ._格(t[0])) == 'year') and (_正(EQ._格(t[1])) == 期) and (_數(t[2]) == m):
            continue
        if EQ._事實位(t) is not None or EQ._式子行位(t) is not None or any((isinstance(a, EQ.呼) for a in t)):
            return None
    前, _ = 份量.積([s, m說, k])
    新 = 份量.積([s, 1 + p / 100])[0]
    後, _ = 份量.積([新, m說, N - k])
    總, _ = 份量.合計([前, 後])
    if 總 <= 0:
        return None
    m式 = '' if m == 1 else f', {m}'
    式 = f'add(mul({EQ._分(s)}{m式}, {EQ._分(k)}), mul({EQ._分(s)}, add(1, div({EQ._分(p)}, 100)){m式}, sub({EQ._分(N)}, {EQ._分(k)})))'
    return 份量.成((總, 式), 加薪後累計=f'前 {EQ._分(k)} 年 {EQ._分(s)}/{期}、之後加 {EQ._分(p)}%，共 {EQ._分(N)} 年')
