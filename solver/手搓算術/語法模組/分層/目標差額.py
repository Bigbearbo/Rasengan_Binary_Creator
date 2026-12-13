# -*- coding: utf-8 -*-
import re
import sys as _sys
from fractions import Fraction as F
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 分層 import 詞形
from 分層.底層 import 世界
from 說式 import 數 as _說數
螺旋宣告 = {'名': '目標差額', '檔': '分層\\目標差額.py', '階': 3, '吃': ['擁有', '速率', '單價', '式加', '式減', '式除'], '禁': ['移轉', '增加', '減少', '方程'], '寫': ['交卷'], '來源洞': ['train-3745'], '前綴': '目標·目標差額', '開關': '--不要A3目標差額', '算': ['份量算.合計', '份量算.差', '份量算.除', '份量算.積', '底層.世界.取整', {'式': '⌈(T − Σ已有) ÷ 每段⌉'}], '守': ['目標剛好一筆（goal／have …goal／存錢買的 price）', '已有＝同單位的有數事實', '有數事實（常識除外）全部用到', '差 > 0', '問句段不是比較題'], '入口': '量_正版卡全部 鏈尾（容器取整 之後）', '註': 'A3 第二十二任；前瞻封存洞（commit 9cef0e2a 推）；範圍門檻類 LOGIC L18／L48～L51；目標需時 的兄弟（多 − 已有）；小積木'}
開 = '--不要A3目標差額' not in _sys.argv
同數開 = '--不要C二三同數目標' not in _sys.argv
_同數 = re.compile("\\bthe same (?:number|amount|count) of ([a-z][a-z .\\-]*?) as ([a-z][a-z' .\\-]*?)(?: (?:does|do|did|has|have|had|owns?))?(?: (now|currently|right now|today))?(?=[ ?,.]|$)", re.I)
_同數尾 = re.compile('\\b(?:if|when|assuming)\\b.*$|\\bat (?:the same |a |this )?rate of\\b.*$', re.I)
_問段 = re.compile('\\bhow (?:many|much|long)\\b.*$', re.I)
_比較字 = re.compile('\\b(than|left|remain\\w*|average|mean|percent|differ\\w*|fewer|less|twice|half|each|per|older|younger|faster|slower)\\b', re.I)
_存錢 = re.compile('\\b(save up|saving up|saving for|save for|wants? to buy|afford)\\b', re.I)
_錢 = {'usd', 'dollar', '$', 'money', 'cash'}
_幾個 = re.compile('\\bhow many ((?:[a-z.\\-]+ ){0,3}?[a-z.\\-]+?)(?= (?:of|does|do|did|will|would|should|can|could|must|are|is|was|were|need|needs|has|have|had|to|for|in|he|she|they|it|i|we|you|until|till|before|so|when)\\b|[?,.]|$)', re.I)
_空 = {'-', '—', '', 'each', 'per', 'a', 'one'}

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '目標差額：開關關'}
    try:
        return _答(lines) or {'status': '拒', 'reason': '目標差額：不適用'}
    except (ZeroDivisionError, ValueError, KeyError, TypeError, IndexError, AttributeError):
        return {'status': '拒', 'reason': '目標差額：不適用'}

def _位(s):
    s = str(s).strip().lower()
    s = re.split('\\s+of\\s+', s)[0]
    s = ' '.join((詞形.單數(x) for x in s.split()))
    return 'usd' if s in _錢 else s

def _同(a, b):
    if a == b:
        return True
    return bool(a and b) and (a.split()[-1] == b or b.split()[-1] == a)

def _讀(lines):
    行 = []
    for l in lines:
        raw = str(l).strip()
        if not raw:
            continue
        k = Z.T.J._body_end(raw)
        t = _說數.標行(EQ._切(raw[:k]), raw)
        if isinstance(t, EQ.呼):
            m = re.search('"([^"]*)"', raw[k:])
            行.append((t, raw[k:], m.group(1) if m else ''))
    return 行

def _有數(x):
    if isinstance(x, (EQ.呼, list)):
        return any((_有數(a) for a in x))
    return Z.是數(x)

def _量格(t, fp):
    if t.名 == 'price':
        return 'usd'
    return _位(t[fp - 1]) if fp >= 1 else None

def _答(lines):
    行 = _讀(lines)
    asks = [(t, 尾, 句) for t, 尾, 句 in 行 if t.名 == 'ask']
    if len(asks) != 1 or not asks[0][2]:
        return None
    句 = asks[0][2]
    段m = _問段.search(句)
    if not 段m:
        return None
    同m = _同數.search(段m.group(0)) if 同數開 else None
    if 同m:
        段查 = _同數尾.sub('', 段m.group(0).replace(同m.group(0), ' '))
        if _比較字.search(段查) or re.search('\\bthan\\b', 段m.group(0), re.I):
            return None
    elif _比較字.search(段m.group(0)):
        return None
    段 = 段m.group(0)
    事 = []
    for t, 尾, s in 行:
        if t.名 in ('ask', '參考算法'):
            continue
        if t.名 in ('equation', 'count') or any((isinstance(a, list) for a in t)):
            return None
        if any((str(a).strip() in EQ._未知字 for a in t)):
            return None
        fp = EQ._事實位(t)
        if fp is None:
            if _有數(t):
                return None
            continue
        v = _說數.數值(t[fp])
        if v is None or v <= 0:
            return None
        事.append({'t': t, 'fp': fp, 'v': v if isinstance(v, F) else F(v), '常': '常識' in 尾 or '出處（無）' in 尾, '句': s})
    if not 事:
        return None
    用 = set()

    def 是目標行(x):
        t, fp = (x['t'], x['fp'])
        if t.名 == 'goal':
            return True
        return t.名 == 'have' and fp == 2 and (len(t) > 3) and (_位(t[3]) == 'goal')
    目們 = [x for x in 事 if 是目標行(x)]
    if len(目們) > 1:
        return None
    if 目們:
        g = 目們[0]
        t = g['t']
        I = _位(t[1]) if g['fp'] >= 2 else _位(t[1])
        用.add(id(g))
        換 = [x for x in 事 if id(x) not in 用 and (x['t'].名 == 'price' and _同(_位(x['t'][0]), I) or (x['t'].名 == 'rate' and x['fp'] == 2 and (len(x['t']) >= 4) and _同(_位(x['t'][3]), I)))]
        有同單位 = any((id(x) != id(g) and _量格(x['t'], x['fp']) == I for x in 事))
        if 換 and (not 有同單位):
            if len(換) != 1:
                return None
            c = 換[0]
            U = 'usd' if c['t'].名 == 'price' else _位(c['t'][1])
            T, T式 = 份量.積([g['v'], c['v']])
            用.add(id(c))
        else:
            U, T, T式 = (I, g['v'], EQ._分(g['v']))
    elif 同m:
        物, 誰 = (_位(同m.group(1)), 同m.group(2).strip().lower())
        候 = [x for x in 事 if x['t'].名 == 'have' and x['fp'] == 2 and (not x['常']) and (str(x['t'][0]).strip().lower() == 誰) and _同(_位(x['t'][1]), 物)]
        if len(候) != 1:
            return None
        g = 候[0]
        if 同m.group(3) and (not (len(g['t']) > 3 and str(g['t'][3]).strip().lower() in ('now', '-', '—', 'current', 'currently', 'today'))):
            return None
        U, T, T式 = (_位(g['t'][1]), g['v'], EQ._分(g['v']))
        用.add(id(g))
    else:
        存 = [x for x in 事 if x['t'].名 == 'price' and _存錢.search(x['句'])]
        if len(存) != 1:
            return None
        g = 存[0]
        U, T, T式 = ('usd', g['v'], EQ._分(g['v']))
        用.add(id(g))
    每 = None
    mm = _幾個.search(段)
    A = _位(mm.group(1)) if mm else None
    if A and (not _同(A, U)):
        候 = [x for x in 事 if id(x) not in 用 and (x['t'].名 == 'rate' and x['fp'] == 2 and (len(x['t']) >= 4) and (_位(x['t'][1]) == U) and _同(_位(x['t'][3]), A) or (x['t'].名 == 'price' and U == 'usd' and _同(_位(x['t'][0]), A)))]
        if len(候) != 1:
            return None
        每 = 候[0]
        用.add(id(每))
    已 = [x for x in 事 if id(x) not in 用 and (not x['常']) and (x['t'].名 != 'rate') and (_量格(x['t'], x['fp']) == U)]
    if not 已:
        return None
    for x in 已:
        用.add(id(x))
    if any((id(x) not in 用 for x in 事 if not x['常'])):
        return None
    if 同m and (not 目們):
        主們 = {str(x['t'][0]).strip().lower() for x in 已 + ([每] if 每 else [])}
        if len(主們) != 1 or 誰 in 主們 or 每 is None:
            return None
    H, H式 = 份量.合計([x['v'] for x in 已])
    R, _ = 份量.差(T, H)
    R式 = f'sub({T式}, {H式})'
    if R <= 0:
        return {'status': '拒', 'reason': '目標差額：已有 ≥ 目標（已達標）'}
    if 每 is None:
        if mm and (not _同(A, U)):
            return None
        if U != 'usd' and (not mm):
            return None
        return 份量.成((R, R式), 目標差額=f'{EQ._分(T)} − {EQ._分(H)} {U}')
    n, _ = 份量.除(R, 每['v'])
    式 = f"div({R式}, {EQ._分(每['v'])})"
    if n.denominator != 1 and 同m and (not 目們):
        return None
    if n.denominator != 1:
        n = _說數.取整(n, '進位')
        式 = f'ceil({式})'
    return 份量.成((n, 式), 目標差額=f"⌈({EQ._分(T)} − {EQ._分(H)}) ÷ {EQ._分(每['v'])}⌉ {A}")
