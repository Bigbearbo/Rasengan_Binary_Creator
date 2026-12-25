# -*- coding: utf-8 -*-
import collections
import copy
import itertools
import json
import os
import re
import sys
from fractions import Fraction as F
這裡 = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [這裡, os.path.join(這裡, '資訊句')]
import 取題
import 解析 as J
from 分層 import 帳 as 帳體, 量綱鏈 as L, 拆所求 as S, 方言 as 方
from 分層 import 正版卡翻譯 as T, 平均 as PJ, 問句合計 as QS, 兩層組式 as Z
from 分層 import 比例鏈 as BL
from 分層 import 反解一次 as RJ, 方程反推 as EQ
規則檔 = os.path.join(這裡, '螺旋規則.txt')
同格42檔 = os.path.join(這裡, '積木螺旋語_同格42.json')
掃檔 = os.path.join(這裡, '積木螺旋語_規則_掃.json')
結果檔 = os.path.join(這裡, '積木螺旋語_規則實驗.json')
問號 = ('?', '？')

class 拒(Exception):
    pass

def 正規尾(line):
    s = line.rstrip()
    s2 = re.sub('\\s*\\.?\\s*#?\\s*(常識|#\\d+)\\s*$', '', s)
    if s2 != s and (not re.search('[\\"」]\\s*$', s2)):
        return s2.rstrip('. ') + '. 出處（無）'
    return line

def 前處理(卡):
    原 = [l for l in 卡 if not l.lstrip().startswith('參考算法(')]
    尾 = [正規尾(l) for l in 原]
    ls = T.翻(list(尾))
    ls2, _, 狀 = S.拆卡(ls)
    主 = 卡列(方.讀卡([str(l) for l in 原]) if 狀 == '已是求什麼' else J.parse(ls2))
    帳, _, _ = S.拆卡(list(尾))
    try:
        主.原式 = 方.讀卡([str(l) for l in 原])
    except Exception:
        主.原式 = []
    主.帳 = list(帳)
    主.原行 = [str(l) for l in 原]
    return (主, 帳, 狀)

class 卡列(list):
    原式 = None
    帳 = None
    原行 = None

class 式:

    def __init__(self, 項, 右, 文, 實, 規則):
        self.項, self.右, self.文, self.實, self.規則 = (項, 右, 文, frozenset(實), 規則)

def 解(式們, 目標格, 值表):
    格們 = sorted({g for e in 式們 for g, _ in e.項}, key=lambda g: (isinstance(g, frozenset), repr(sorted(g) if isinstance(g, frozenset) else g)))
    if 目標格 not in 格們:
        return ('未定', None)
    n = len(格們)
    列 = []
    for e in 式們:
        row = [F(0)] * (n + 1)
        for g, f in e.項:
            row[格們.index(g)] += f(值表)
        row[n] = e.右(值表)
        列.append(row)
    主元 = 帳體.消去(列, n)
    for r in 列:
        if all((x == 0 for x in r[:n])) and r[n] != 0:
            return ('矛盾', None)
    c = 格們.index(目標格)
    if c not in 主元 or any((列[主元[c]][j] != 0 for j in range(n) if j != c)):
        return ('未定', None)
    return ('值', 列[主元[c]][n])

def _單(w):
    return Z.單數(str(w).strip().lower())

def 讀_量綱鏈(主):
    詞, 料 = (set(), {'qs': [], '目標': None, '可合': False, '拍': {}})
    asks = [p for p in 主 if p.get('概念') == '問題']
    if len(asks) != 1 or not asks[0].get('參數') or (not isinstance(asks[0]['參數'][0], dict)):
        詞.add('問題不是一個')
        return (詞, 料)
    if any((p.get('概念') in L.事件 for p in 主)):
        詞.add('事件')
        return (詞, 料)
    項綱 = None
    if getattr(L, '子類合計開', False):
        try:
            p3 = L.子類合計卡(copy.deepcopy(主))
        except Exception:
            p3 = None
        if p3 is not None:
            主, 項綱 = (p3, [])
    式內 = L._式內數(主) if L.式內數算寫了 else set()
    if L.字面式自算:
        式內 = set(式內) | L._式內數([p for p in 主 if p.get('概念') == '速率' and any((isinstance(q, dict) and L._字面式(q) is not None for q in p.get('參數', [])))])
    parsed, why = L.解推算(copy.deepcopy(主))
    if why:
        詞.add('推算解不出')
        return (詞, 料)
    式內 = set(式內) | {L._值(p['參數'][2]) for p in parsed if p.get('_併入')}
    ask = [p for p in parsed if p.get('概念') == '問題'][0]
    句 = str(ask.get('原文') or '')
    if L.所求句減字(句):
        詞.add('減字')
    品名 = S.品名們(parsed)
    目d, _ = L._綱(ask['參數'][0], 品名)
    if 項綱 is not None:
        目d = None
        for t in ask['參數'][0].get('參數', []):
            d, _ = L._綱(t, 品名) if isinstance(t, dict) else (None, None)
            項綱.append(frozenset(d.items()) if d else None)
        if None in 項綱 or len(set(項綱)) != len(項綱):
            詞.add('所求無單位')
            項綱 = None
    elif not 目d:
        詞.add('所求無單位')
    qs = L.量們(parsed, 品名) + L.常識量們(parsed)
    if len(qs) > 12:
        詞.add('事實太多')
    名內 = L.名內數(parsed) if hasattr(L, '名內數') else set()
    漏 = L.原文數(parsed) - {x['值'] for x in qs} - 式內 - 名內
    if hasattr(L, '分數抵'):
        漏 = L.分數抵(parsed, 漏, {x['值'] for x in qs})
    if 漏:
        詞.add('漏數')
        料['漏'] = sorted(漏)
    漏枚 = L.原文數(parsed) - {x['值'] for x in qs} - 式內 - 名內
    if getattr(L, '推算式內算寫了', False):
        漏枚 = 漏枚 - {x for p in parsed for x in p.get('_式內', ())}
    if hasattr(L, '分數抵'):
        漏枚 = L.分數抵(parsed, 漏枚, {x['值'] for x in qs})
    if 漏枚:
        詞.add('枚舉漏數')
        料['漏枚'] = sorted(漏枚)
    if len({q['名'] for q in qs}) != len(qs):
        詞.add('同份兩行')
    if L.沒用到有數事實(parsed, ('預設值',) if L.常識數當量 else ()):
        詞.add('有數事實沒用到')
    for k, q in enumerate(qs):
        q['fid'] = f"f{q['i'] + 1}"
        row = parsed[q['i']] if isinstance(q.get('i'), int) and q['i'] < len(parsed) else {}
        q['推算'] = '_式內' in row
        q['鍵'] = (row.get('概念'), *[str(x).strip().lower() for x in row.get('參數', [])[:2]])
        q['質'] = F(L.質[k % len(L.質)])
    料.update(qs=qs, 目標=frozenset(目d.items()) if 目d else None, 可合=bool(L.合字.search(句)), 拍={q['fid']: q['i'] + 1 for q in qs}, 問拍=parsed.index(ask) + 1, 所求=ask['參數'][0], 名={q['fid']: str(parsed[q['i']].get('參數', [''])[0]).lower() for q in qs}, 項綱=項綱)
    料['併入'] = {}
    if getattr(L, '推算引用併入', False) and 項綱 is None:
        try:
            p4 = L.推算引用併入卡(copy.deepcopy(主))
        except Exception:
            p4 = None
        if p4 is not None:
            f們 = {q['i']: q['fid'] for q in qs}
            for i, p in enumerate(p4):
                if not p.get('_併入') or i not in f們:
                    continue
                鍵 = (主[i].get('概念'), *map(str, 主[i].get('參數', [])[:2]))
                引 = {f們[j] for j, r in enumerate(主) if j in f們 and r.get('概念') in ('擁有', '速率') and (len(r.get('參數', [])) > 2) and isinstance(r['參數'][2], dict) and (鍵 in L._引用格(r['參數'][2]))}
                if 引:
                    料['併入'][f們[i]] = 引
    料['期差'] = None
    if hasattr(L, '期差'):
        try:
            p2 = L.期差(copy.deepcopy(parsed))
        except Exception:
            p2 = None
        if p2 is not None:
            ii = [i for i in range(len(parsed)) if p2[i].get('_併入') and (not parsed[i].get('_併入'))]
            f們 = {q['i']: q['fid'] for q in qs}
            if len(ii) == 2 and all((i in f們 for i in ii)):
                起字 = set(帳體.開始字) | {'起'}
                t0 = str(parsed[ii[0]]['參數'][3]).strip().lower()
                a, b = (ii[0], ii[1]) if t0 in 起字 else (ii[1], ii[0])
                料['期差'] = (f們[a], f們[b])
    return (詞, 料)

def 讀_平均(主):
    詞, 料 = (set(), {'行': [], '問': None})
    asks = [p for p in 主 if p.get('概念') == '問題']
    if len(asks) != 1 or not asks[0].get('參數') or (not isinstance(asks[0]['參數'][0], dict)):
        詞.add('問題不是一個')
        return (詞, 料)
    if any((p.get('概念') in L.事件 for p in 主)):
        詞.add('事件')
    q = asks[0]['參數'][0]
    句 = ' '.join(str(asks[0].get('原文') or '').lower().split())
    料['問平均'] = '平均' in QS.問句形狀(句)
    qa = q.get('參數', [])
    if any((isinstance(a, dict) for a in qa)):
        詞.add('所求有中間量')
    if q.get('概念') == '速率' and len(qa) == 4 and (str(qa[2]).strip() in 問號):
        料['問'] = (_單(qa[0]), _單(qa[1]), _單(qa[3]))
    行 = []
    for i, p in enumerate(主):
        c, a = (p.get('概念'), p.get('參數', []))
        if c in ('問題', '預設值'):
            continue
        if not any((isinstance(x, str) and L._值(x) is not None for x in a)):
            continue
        if any((isinstance(x, dict) for x in a)):
            詞.add('有中間量行')
        行.append({'fid': f'f{i + 1}', '拍': i + 1, '概念': c, '參': [_單(x) if isinstance(x, str) and L._值(x) is None else x for x in a], '值': next((L._值(x) for x in a[2:3] if isinstance(x, str)), None) if c in ('擁有', '速率') else None})
    料['行'] = 行
    料['問拍'] = 主.index(asks[0]) + 1
    if 料['問']:
        主人, X, Y = 料['問']
        if len([r for r in 行 if r['概念'] == '擁有' and r['參'][:2] == [主人, Y] and (r['值'] is not None)]) != 1:
            詞.add('個數不唯一')
        if len([r for r in 行 if r['概念'] == '擁有' and r['參'][:2] == [主人, X] and (r['值'] is not None)]) > 1:
            詞.add('主總不唯一')
    return (詞, 料)
_運算 = {'加': lambda a, b: a + b, '減': lambda a, b: a - b, '乘': lambda a, b: a * b, '除': lambda a, b: a / b}

def 讀_所求式(主):
    詞, 料 = (set(), {'行': [], '式': None})
    原 = getattr(主, '原式', None) or []
    asks = [p for p in 原 if p.get('概念') == '問題']
    if len(asks) != 1 or not asks[0].get('參數') or (not isinstance(asks[0]['參數'][0], dict)):
        詞.add('問題不是一個')
        return (詞, 料)
    if any((p.get('概念') in L.事件 for p in 原)):
        詞.add('事件')
    行 = []
    for i, p in enumerate(原):
        c, a = (p.get('概念'), p.get('參數', []))
        if c in ('問題', '預設值'):
            continue
        if any((isinstance(x, dict) for x in a)):
            詞.add('式行')
            continue
        v = L._值(a[2]) if len(a) > 2 and isinstance(a[2], str) else None
        if v is not None:
            行.append({'fid': f'f{i + 1}', '拍': i + 1, '概念': c, '鍵': (c, _單(a[0]), _單(a[1]), _單(a[3]) if c == '速率' and len(a) > 3 else None), '值': v})
    料['行'], 料['問拍'] = (行, 原.index(asks[0]) + 1)
    q = asks[0]['參數'][0]
    if q.get('概念') not in _運算:
        詞.add('所求不是式')
        return (詞, 料)

    def 樹(x):
        if isinstance(x, str):
            v = L._值(x)
            if v is None:
                raise 拒(x)
            return ('數', v)
        if x.get('概念') in _運算:
            a = x.get('參數', [])
            if len(a) < 2:
                raise 拒('運算少參數')
            return (x['概念'], [樹(y) for y in a])
        a = x.get('參數', [])
        c = x.get('概念')
        鍵 = (c, _單(a[0]) if a else None, _單(a[1]) if len(a) > 1 else None, _單(a[3]) if c == '速率' and len(a) > 3 else None)
        中 = [r for r in 行 if r['鍵'] == 鍵]
        if len(中) != 1:
            raise 拒(f'葉 {鍵} 對到 {len(中)} 行')
        return ('葉', 中[0]['fid'])
    try:
        料['式'] = 樹(q)
    except 拒:
        詞.add('葉找不到')
        return (詞, 料)

    def 有數(t):
        return t[0] == '數' or (t[0] in _運算 and any((有數(x) for x in t[1])))
    if not 有數(料['式']):
        詞.add('所求沒帶數')
    return (詞, 料)

def 讀_比例鏈(主):
    詞, 料 = (set(), {'行': [], '總': [], '鏈': []})
    try:
        原 = QS._行([str(l) for l in getattr(主, '帳', None) or []])
    except Exception:
        詞.add('問題不是一個')
        return (詞, 料)
    asks = [(i, t, 尾) for i, (t, 尾) in enumerate(原) if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][1]) != 1 or (not isinstance(asks[0][1][0], BL.呼)):
        詞.add('問題不是一個')
        return (詞, 料)
    qi, Qt, Q尾 = asks[0]
    Q = Qt[0]
    if Q.名 not in ('have', 'count', 'number') or len(Q) < 3 or isinstance(Q[0], BL.呼) or isinstance(Q[1], BL.呼) or (str(Q[2]).strip() not in 問號):
        詞.add('所求不是個數')
        return (詞, 料)
    句 = ' '.join(QS._句(Q尾).lower().split())
    問 = BL._問段(句)
    形 = QS.問句形狀(句)
    if 形 == ('否',) or re.search("\\bnot\\b|n't\\b", 問) or BL._非字.search(問):
        詞.add('問句是補集')
    elif 形 not in (('量',), ('合計',)):
        詞.add('問句不是量')
    if BL._禁字.search(句):
        詞.add('問句有補字')
    for i, (t, 尾) in enumerate(原):
        if t.名 in ('ask', '參考算法'):
            continue
        if t.名 in BL.事件:
            詞.add('事件')
            continue
        if any((isinstance(a, BL.呼) for a in t)):
            詞.add('有中間量行')
            continue
        if QS._常識(尾):
            continue
        fid, 拍 = (f'f{i + 1}', i + 1)
        if t.名 in BL.鏈名 and len(t) >= 3:
            v = str(t[2]).strip().lower()
            if v in ('rest', 'remaining', 'the rest', 'others'):
                料['鏈'].append({'fid': fid, '拍': 拍, 'g': BL._單(t[0]), 'f': BL._單(t[1]), 'r': 'rest'})
            elif Z.是數(t[2]):
                r = BL._比(t[2])
                if t.名 == 'percent' or str(t[2]).strip().endswith('%'):
                    r = r / 100
                if not 0 < r < 1:
                    詞.add('比例不在01')
                料['鏈'].append({'fid': fid, '拍': 拍, 'g': BL._單(t[0]), 'f': BL._單(t[1]), 'r': r})
                料['行'].append({'fid': fid, '拍': 拍, '值': r})
            else:
                詞.add('比例讀不懂')
        elif t.名 == 'rest' and len(t) == 2:
            料['鏈'].append({'fid': fid, '拍': 拍, 'g': BL._單(t[0]), 'f': BL._單(t[1]), 'r': 'rest'})
        elif t.名 == 'have' and len(t) >= 3 and Z.是數(t[2]):
            v = Z.數值(t[2])
            v = v if isinstance(v, F) else F(str(v))
            料['總'].append({'fid': fid, '拍': 拍, '值': v, '物': BL._單(t[1]), '主': BL._單(t[0])})
            料['行'].append({'fid': fid, '拍': 拍, '值': v})
        elif any((Z.是數(a) for a in t)):
            詞.add('有數行不是總數也不是比例')
    料['問'] = {'物': BL._單(Q[1]), '主': BL._單(Q[0]), '字': BL._字(問)}
    料['問拍'] = qi + 1
    return (詞, 料)
_反解允許 = set(RJ.允許) | {'equation'}

def _格名反(kk):
    return f'{kk[0]}(' + ', '.join((str(x) for x in kk[2:] if str(x) not in ('?', '-', '—'))) + ')'

def _一次(x):
    if not isinstance(x, EQ.呼):
        if EQ.Z.是數(x):
            return 帳體.一次式(EQ.Z.數值(x))
        raise 拒('不是數也不是引用')
    位 = EQ._引用位(x)
    if 位 is not None:
        return 帳體.一次式(0, {_格名反(EQ._鍵(x, 位)): F(1)})
    if x.名 not in EQ._運算 or not len(x):
        raise 拒(f'不認得 {x.名}')
    vs = [_一次(a) for a in x]
    if x.名 == 'neg':
        return 帳體.倍(vs[0], F(-1))
    if x.名 == 'add':
        r = 帳體.一次式()
        for v in vs:
            r = 帳體.加(r, v)
        return r
    if x.名 == 'sub':
        r = vs[0]
        for v in vs[1:]:
            r = 帳體.加(r, v, -1)
        return r
    if x.名 == 'mul':
        r = 帳體.一次式(1)
        for v in vs:
            if not 帳體.是常數(r) and (not 帳體.是常數(v)):
                raise 拒('未知乘未知')
            r = 帳體.倍(r, v[None]) if 帳體.是常數(v) else 帳體.倍(v, r[None])
        return r
    r = vs[0]
    for v in vs[1:]:
        if not 帳體.是常數(v) or v[None] == 0:
            raise 拒('除以未知或 0')
        r = 帳體.倍(r, 1 / v[None])
    return r

def 讀_反解一次(主):
    詞, 料 = (set(), {'行': [], '定': [], '所求格': None})
    原 = getattr(主, '原行', None) or []
    行們 = RJ._讀(原)
    asks = [(i, t) for i, (_, t, _) in enumerate(行們) if t is not None and t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][1]) != 1:
        詞.add('問題不是一個')
        return (詞, 料)
    料['問拍'] = asks[0][0] + 1
    Q = asks[0][1][0]
    位 = EQ._引用位(Q)
    if 位 is None:
        詞.add('所求不是單格')
    else:
        料['所求格'] = _格名反(EQ._鍵(Q, 位))
    定義數 = collections.Counter()
    常數格 = collections.Counter()
    for i, (raw, t, 尾) in enumerate(行們):
        if t is None or t.名 in RJ._略:
            continue
        if t.名 not in _反解允許:
            詞.add('有別的行')
            continue
        fid, 拍 = (f'f{i + 1}', i + 1)
        m = re.search('"([^"]*)"', 尾)
        出 = m.group(1) if m else ''
        try:
            if t.名 == 'equation':
                if len(t) != 2:
                    詞.add('不是一次式')
                    continue
                d = 帳體.加(_一次(t[0]), _一次(t[1]), -1)
                for s in (t[0], t[1]):
                    if (p := EQ._引用位(s)) is not None:
                        定義數[_格名反(EQ._鍵(s, p))] += 1
                料['定'].append({'fid': fid, '拍': 拍, '種': '方程', '式': d, '原': raw[:len(raw) - len(尾)], '出': 出})
                料['行'].append({'fid': fid, '拍': 拍, '值': None})
                continue
            p = EQ._事實位(t)
            if p is not None:
                g = _格名反(EQ._鍵(t, p))
                定義數[g] += 1
                常數格[g] += 1
                料['行'].append({'fid': fid, '拍': 拍, '值': EQ.Z.數值(t[p]), '格': g, '原': raw[:len(raw) - len(尾)], '出': 出})
                continue
            p = EQ._式子行位(t)
            if p is not None:
                g = _格名反(EQ._鍵(t, p))
                定義數[g] += 1
                d = 帳體.加(帳體.一次式(0, {g: F(1)}), _一次(t[p]), -1)
                料['定'].append({'fid': fid, '拍': 拍, '種': '定義', '格': g, '式': d, '原': raw[:len(raw) - len(尾)], '出': 出})
                料['行'].append({'fid': fid, '拍': 拍, '值': None})
        except 拒:
            詞.add('不是一次式')
    if not any((v == 2 for v in 定義數.values())):
        詞.add('沒有同格兩筆定義')
    if any((v > 2 for v in 定義數.values())):
        詞.add('同格三筆以上')
    if any((v >= 2 for v in 常數格.values())):
        詞.add('同格兩筆都是常數')
    return (詞, 料)
讀卡表 = {'量綱鏈': 讀_量綱鏈, '平均': 讀_平均, '所求式': 讀_所求式, '比例鏈': 讀_比例鏈, '反解一次': 讀_反解一次}
卡詞表 = {'事件': ('量綱鏈 平均', '卡上有 變化／移轉／購買／賣出（帳本的事）'), '減字': ('量綱鏈', '所求句有 more／left／average…（量綱鏈.所求句減字）'), '所求無單位': ('量綱鏈', '所求量綱是空的'), '事實太多': ('量綱鏈', '量多於 12 個'), '問題不是一個': ('量綱鏈 平均', '問題行不是剛好一個 P(…)'), '推算解不出': ('量綱鏈', '值是式子的行，本體 解推算 解不出'), '漏數': ('量綱鏈', '原文有數沒寫成事實'), '所求不是式': ('所求式', '寫手原本的所求不是 加／減／乘／除 的式子'), '葉找不到': ('所求式', '所求式的葉子對不到唯一一行有字面數的事實'), '式行': ('所求式', '有值是式子的事實行（推算行）'), '所求沒帶數': ('所求式', '所求式裡沒有字面數（只有事實格），拆所求收成單位不掉資訊'), '同份兩行': ('量綱鏈', '同一份量寫了兩行（have＋方程改成的推算行；本體 枚舉合計 的跳過條件，train-1238）'), '枚舉漏數': ('量綱鏈', '同 漏數，但推算行式子裡的數算用到（每一份都進合計時才成立；本體 推算式內算寫了）'), '有數事實沒用到': ('量綱鏈', '有數的 subset／count… 行，量綱鏈不吃'), '所求有中間量': ('平均', '所求裡有式子'), '有中間量行': ('平均', '有數的行裡有式子'), '個數不唯一': ('平均', '主人的個數行 have(主, Y, N) 不是剛好一行'), '主總不唯一': ('平均', '主人的總量行寫了兩行'), '所求不是個數': ('比例鏈', '所求不是 have／count／number(主, 物, ?)'), '問句是補集': ('比例鏈', "問句問「不是 X 的」（not／n't／non-）——本體的補集延伸，不在這塊"), '問句不是量': ('比例鏈', '問句形狀不是單純的量或合計（差、剩、每、平均…）'), '問句有補字': ('比例鏈', '問句有 rest／left／percent／fraction／each… 這類字（本體 _禁字）'), '比例不在01': ('比例鏈', 'subset／percent 的比例不在 0～1 之間'), '比例讀不懂': ('比例鏈', 'subset 的比例不是數也不是 rest'), '有數行不是總數也不是比例': ('比例鏈', '卡上別的有數行（率總數延伸不在這塊）'), '所求不是單格': ('反解一次', '所求不是一格的引用 have(主, 物, ?)（並列合計／上位詞合計是本體的暫解延伸，不在這塊）'), '有別的行': ('反解一次', '卡上有 have／count／rate／equation 以外的行（事件、比例…）'), '不是一次式': ('反解一次', '式子有未知乘未知、除以未知，或讀不懂'), '沒有同格兩筆定義': ('反解一次', '沒有一格剛好寫兩筆定義（字面、式子、方程一邊）——正推就算得出來，不是反解'), '同格三筆以上': ('反解一次', '有一格寫了三筆以上定義（本體 改寫 拒）'), '同格兩筆都是常數': ('反解一次', '同一格兩筆都是字面數（本體 改寫 拒）')}
推得詞表 = {'滿鏈': '量綱鏈.交卷', '二段': '量綱鏈.分段', '三段': '量綱鏈.分段三', '主總': '平均.主總', '所求已推算': '量綱鏈.推算即所求', '枚舉': '量綱鏈.枚舉合計'}
句型表 = {'答': '(答 所求 值 依據 (規則 拍))', '缺': '(缺 什麼 格／物)：少一樣東西', '疑': '(疑 種類 句 候選…)：拿不準', '矛盾': '(矛盾 格 值 與 值)：同一格兩個值', '讓': '(讓 塊 先跑的塊 結果類)：控制層自己的句（選取順序）'}
句種類表 = {'缺': {'積木': '沒有積木寫這一格（沒亮到交卷）', '格': '帳本缺一格的值', '事實': '原文有、卡上沒寫成事實', '詞': '倉鼠：(缺 詞 述詞名)，詞表沒有這個述詞'}, '疑': {'範圍': '不是這塊的形狀，轉候選積木', '問法': '問句說法這塊不收', '歧義': '讀得到但不只一種讀法，交讀題器重讀', '沒用到': '有事實沒進答案（守門＝查錯，記帳）', '重複': '同一份寫了兩行', '答型': '答案不是要的型（非整數、負、除以 0）', '湊巧': '換數字後答案不定（選法湊巧）', '例外': '程式例外', '方式': '集合常識（b631341b）：(疑 方式 A B)，A 屬不屬於 B 要看方式'}}
答句形 = {'所求', '屬於', '腳數'}
卡詞回話 = {'事件': '(疑 範圍 {S} 候選 守恆帳本 帳本反解)', '減字': '(疑 問法 {S} 候選 差額 平均)', '所求無單位': '(疑 問法 {S} 候選 所求式)', '事實太多': '(疑 範圍 {S} 候選 全功能)', '問題不是一個': '(疑 問法 {S} 候選 多所求)', '推算解不出': '(缺 格 推算格)', '漏數': '(缺 事實 (數 {N}) {SN})', '所求不是式': '(疑 範圍 {S} 候選 量綱鏈 反解一次)', '葉找不到': '(缺 格 葉)', '式行': '(疑 範圍 {S} 候選 量綱鏈 反解一次)', '所求沒帶數': '(疑 範圍 {S} 候選 量綱鏈)', '同份兩行': '(疑 重複 {S} 候選 同份)', '枚舉漏數': '(缺 事實 (數 {N}) {SN})', '有數事實沒用到': '(疑 沒用到 {SU} 候選 {CU})', '所求有中間量': '(疑 範圍 {S} 候選 所求式 中間量展開)', '有中間量行': '(疑 範圍 {S} 候選 中間量展開)', '個數不唯一': '(疑 歧義 {S} 候選 個數行)', '主總不唯一': '(疑 重複 {S} 候選 主總)', '所求不是個數': '(疑 範圍 {S} 候選 量綱鏈)', '問句是補集': '(疑 範圍 {S} 候選 比例鏈補集)', '問句不是量': '(疑 問法 {S} 候選 差額 平均)', '問句有補字': '(疑 問法 {S} 候選 其餘)', '比例不在01': '(疑 答型 {S} 候選 比例)', '比例讀不懂': '(疑 歧義 {S} 候選 比例)', '有數行不是總數也不是比例': '(疑 範圍 {S} 候選 量綱鏈)', '所求不是單格': '(疑 範圍 {S} 候選 並列合計)', '有別的行': '(疑 範圍 {S} 候選 守恆帳本)', '不是一次式': '(疑 範圍 {S} 候選 全功能)', '沒有同格兩筆定義': '(疑 範圍 {S} 候選 量綱鏈)', '同格三筆以上': '(疑 重複 {S} 候選 同格)', '同格兩筆都是常數': '(疑 重複 {S} 候選 同格)'}

def _驗句(s):
    t = str(s).strip()
    w = t[1:-1].split() if t.startswith('(') and t.endswith(')') else []
    if not w or w[0] not in 句型表:
        raise 拒(f'回話句型沒登記：{s}')
    if w[0] == '答' and (len(w) < 2 or w[1] not in 答句形):
        raise 拒(f'回話「答」的句形沒登記：{s}')
    if w[0] in 句種類表 and (len(w) < 2 or w[1] not in 句種類表[w[0]]):
        raise 拒(f'回話「{w[0]}」的種類沒登記：{s}')
    return t

def _句(*字):
    return _驗句('(' + ' '.join((str(x) for x in 字)) + ')')
for _w in 卡詞表:
    if _w not in 卡詞回話:
        raise 拒(f'卡詞「{_w}」沒登記回話句（規格十八節）')
for _t in 卡詞回話.values():
    _驗句(_t)

def _拒(基, 回們, 註):
    回們 = [回們] if isinstance(回們, str) else [x for x in 回們 if x]
    for s in 回們:
        _驗句(s)
    return dict(基, status='拒', 回話=回們[0], 回話們=回們, reason=' '.join(回們), 註=註)

def _句號(p):
    n = p.get('句號') if isinstance(p, dict) else None
    return f'S{n}' if n not in (None, '') else 'S?'

def _問句(cx):
    for p in getattr(cx, '主', None) or []:
        if isinstance(p, dict) and p.get('概念') == '問題':
            return _句號(p)
    return 'S?'

def _fid句(cx, f):
    for q in cx.料.get('qs', []):
        if q.get('fid') == f and q.get('句') not in (None, ''):
            return f"S{q['句']}"
    for r in cx.料.get('行', []):
        if r.get('fid') == f and r.get('拍'):
            return f"L{r['拍']}"
    return 'S?'

def _卡式(x):
    if isinstance(x, dict):
        return f"{_概念英.get(x.get('概念'), x.get('概念'))}(" + ', '.join((_卡式(y) for y in x.get('參數', []))) + ')'
    if isinstance(x, list):
        return '[' + ', '.join(map(_卡式, x)) + ']'
    return '?' if str(x) in 問號 else _詞英.get(str(x), str(x))

def _所求名(cx):
    p = cx.料.get('所求')
    if not isinstance(p, dict):
        p = next((a['參數'][0] for a in getattr(cx, '主', None) or [] if isinstance(a, dict) and a.get('概念') == '問題' and a.get('參數') and isinstance(a['參數'][0], dict)), None)
    return _卡式(p) if isinstance(p, dict) else '所求格'

def _數句(cx, v):
    v = F(v)
    文們 = {str(v.numerator)} if v.denominator == 1 else {f'{v.numerator}/{v.denominator}', str(float(v)).lstrip('0')}
    for p in getattr(cx, '主', None) or []:
        原 = str(p.get('原文') or '') if isinstance(p, dict) else ''
        if any((re.search('(?<![\\d.])' + re.escape(t) + '(?![\\d.])', 原) for t in 文們)):
            return _句號(p)
    return 'S?'

def _沒用行(cx):
    for p in getattr(cx, '主', None) or []:
        if not isinstance(p, dict) or p.get('概念') in ('擁有', '速率', '單價', '問題', '預設值'):
            continue
        if any((isinstance(a, str) and L._值(a) is not None for a in p.get('參數', []))) or L.有個數(p):
            return (_句號(p), _概念英.get(p.get('概念'), p.get('概念')))
    return ('S?', 'count')

def _卡詞句(cx):
    out, S = ([], _問句(cx))
    for w in 卡詞表:
        if w not in cx.詞:
            continue
        t = 卡詞回話[w].replace('{S}', S)
        if '{N}' in t:
            漏 = cx.料.get('漏枚' if w == '枚舉漏數' else '漏') or []
            t = t.replace('{N}', _數(漏[0]) if 漏 else '?').replace('{SN}', _數句(cx, 漏[0]) if 漏 else 'S?')
        if '{SU}' in t:
            su, cu = _沒用行(cx)
            t = t.replace('{SU}', su).replace('{CU}', str(cu))
        out.append(t)
    return out

def _矛盾或缺(r, 群, V):
    if r[0] == '矛盾':
        v1, v2 = _兩值(群, V)
        return _句('矛盾', '所求', v1, '與', v2)
    return _句('缺', '格', '自由格')

def _兩值(群, V):
    答 = [e for e in 群 if any((g == '所求' for g, _ in e.項))]
    其他 = [e for e in 群 if e not in 答]
    vs = []
    for e in 答:
        try:
            r = 解(其他 + [e], '所求', V)
        except ZeroDivisionError:
            continue
        if r[0] == '值' and r[1] not in vs:
            vs.append(r[1])
    vs = [_數(v) for v in vs[:2]]
    return vs + ['?'] * (2 - len(vs))

def _綁(b, k, v):
    if k in b:
        return b if b[k] == v else None
    b = dict(b)
    b[k] = v
    return b

def _q(料, fid):
    return next((q for q in 料['qs'] if q['fid'] == fid))

def m_量(cx, st, b, a):
    out = []
    for q in cx.料['qs']:
        nb = _綁(b, a[0], q['fid'])
        if nb is not None:
            out.append((nb, q['i'] + 1))
    return out

def m_同綱群(cx, st, b, a):
    群 = collections.defaultdict(list)
    for q in cx.料['qs']:
        群[q['量綱']].append(q)
    out = []
    for d, g in 群.items():
        if len(g) > 1 and len({q['主'] for q in g}) == len(g):
            nb = _綁(b, a[0], '合{' + '+'.join((q['fid'] for q in g)) + '}')
            if nb is not None:
                out.append((nb, max((q['i'] + 1 for q in g))))
    return out

def m_問句有合字(cx, st, b, a):
    return [(b, 0)] if cx.料['可合'] else []

def m_格(cx, st, b, a):
    return [(nb, st.格拍[c]) for c in list(st.格) if (nb := _綁(b, a[0], c)) is not None]

def m_量或合(cx, st, b, a):
    out = [(nb, q['i'] + 1) for q in cx.料['qs'] if (nb := _綁(b, a[0], q['fid'])) is not None]
    out += [(nb, st.合拍[g]) for g in list(st.合) + list(st.差) if (nb := _綁(b, a[0], g)) is not None]
    return out

def _底(cx, st, 因子):
    if 因子 in st.差:
        return set(st.差[因子])
    return set(st.合[因子]) if 因子 in st.合 else {因子}

def _主(cx, st, f):
    return set(_q(cx.料, st.差[f][0] if f in st.差 else f)['主'])

def m_不重疊(cx, st, b, a):
    c, q = (b[a[0]], b[a[1]])
    底c = set().union(*(_底(cx, st, f) for f, _ in c))
    if 底c & _底(cx, st, q):
        return []
    合們 = [f for f, _ in c if f in st.合] + ([q] if q in st.合 else [])
    if len(合們) > 1:
        return []
    if 合們:
        人 = {s for x in st.合[合們[0]] for s in _q(cx.料, x)['主']}
        單們 = [f for f, _ in c if f not in st.合] + ([q] if q not in st.合 else [])
        if any((_主(cx, st, f) & 人 for f in 單們)):
            return []
    return [(b, 0)]

def m_長度未滿(cx, st, b, a):
    return [(b, 0)] if len(b[a[0]]) < 5 else []

def _綱(cx, st, c):
    d = collections.Counter()
    for f, e in c:
        綱 = st.合綱[f] if f in st.合綱 else _q(cx.料, f)['量綱']
        for u, k in 綱:
            d[u] += k * e
    return frozenset(((u, k) for u, k in d.items() if k))

def m_綱等所求(cx, st, b, a):
    return [(b, cx.料['問拍'])] if cx.料['目標'] is not None and _綱(cx, st, b[a[0]]) == cx.料['目標'] else []

def _全(cx):
    return {q['fid'] for q in cx.料['qs']}

def m_用完(cx, st, b, a):
    底 = set().union(*(_底(cx, st, f) for f, _ in b[a[0]]))
    return [(b, 0)] if 底 == _全(cx) else []

def _含引用(cx, 底):
    return set(底) | {r for r, 引 in cx.料.get('併入', {}).items() if 引 & set(底)}

def m_用完含引用(cx, st, b, a):
    底 = set().union(*(_底(cx, st, f) for f, _ in b[a[0]]))
    return [(b, 0)] if _含引用(cx, 底) == _全(cx) else []

def m_子類項格們(cx, st, b, a):
    綱們 = cx.料.get('項綱')
    if not 綱們:
        return []
    全 = _全(cx)
    各 = []
    for t in 綱們:
        cs = [(c, frozenset().union(*(_底(cx, st, f) for f, _ in c))) for c in st.格 if not any((f in st.合 for f, _ in c)) and _綱(cx, st, c) == t]
        if not cs:
            return []
        各.append(cs)
    if sum(map(len, 各)) > 200:
        return []
    out = []
    for 組 in itertools.product(*各):
        if frozenset().union(*(x[1] for x in 組)) != 全:
            continue
        s = tuple((tuple(sorted(c)) for c, _ in 組))
        if (nb := _綁(b, a[0], s)) is not None:
            out.append((nb, max([st.格拍[c] for c, _ in 組] + [cx.料['問拍']])))
    return out

def m_至少兩項(cx, st, b, a):
    return [(b, 0)] if len(b[a[0]]) >= 2 else []

def m_段們(cx, st, b, a):
    k = int(a[0])
    if cx.料['目標'] is None:
        return []
    全 = _全(cx)
    段 = []
    for c in st.格:
        底 = set().union(*(_底(cx, st, f) for f, _ in c))
        if len(底) >= 2 and 底 <= 全 and (_綱(cx, st, c) == cx.料['目標']):
            段.append((c, frozenset(底)))
    out = []
    for 組 in itertools.combinations(段, k):
        ids = [x[1] for x in 組]
        if sum(map(len, ids)) == len(全) and frozenset().union(*ids) == 全:
            nb = b
            for v, (c, _) in zip(a[1:], 組):
                nb = _綁(nb, v, c)
            if nb is not None:
                out.append((nb, max([st.格拍[c] for c, _ in 組] + [cx.料['問拍']])))
    return out

def m_所求式(cx, st, b, a):
    return [(nb, cx.料['問拍'])] if cx.料.get('式') is not None and (nb := _綁(b, a[0], '所求式')) is not None else []

def m_推算格(cx, st, b, a):
    return [(nb, q['i'] + 1) for q in cx.料['qs'] if q.get('推算') and (nb := _綁(b, a[0], q['fid'])) is not None]

def m_是所求格(cx, st, b, a):
    p = cx.料.get('所求') or {}
    鍵 = (p.get('概念'), *[str(x).strip().lower() for x in p.get('參數', [])[:2]])
    return [(b, cx.料['問拍'])] if _q(cx.料, b[a[0]])['鍵'] == 鍵 else []

def m_其餘都推算(cx, st, b, a):
    return [(b, 0)] if all((q.get('推算') for q in cx.料['qs'] if q['fid'] != b[a[0]])) else []

def m_個數量(cx, st, b, a):
    out = []
    for q in cx.料['qs']:
        if not q['名'].startswith('擁有') or len(q['量綱']) != 1:
            continue
        (u, k), = q['量綱']
        v = q['值']
        if k == 1 and v.denominator == 1 and (2 <= v <= 9) and ((nb := _綁(b, a[0], q['fid'])) is not None):
            out.append((nb, q['i'] + 1))
    return out

def m_所求是全部(cx, st, b, a):
    p = cx.料.get('所求') or {}
    if p.get('概念') not in ('擁有', '速率') or any((isinstance(x, dict) for x in p.get('參數', []))):
        return []
    主 = str((p.get('參數') or [''])[0]).strip().lower()
    n = _q(cx.料, b[a[0]])
    if 主 in ('—', '-', '') or 主 in {s.lower() for s in n['主']}:
        return [(b, cx.料['問拍'])]
    return []

def m_各份(cx, st, b, a):
    n = _q(cx.料, b[a[0]])
    N = int(n['值'])
    (u, _), = n['量綱']
    字 = re.compile('\\b' + re.escape((str(u).lower().split() or [''])[-1].rstrip('s')))
    餘 = _全(cx) - {n['fid']}
    if not any((字.search(cx.料['名'][f]) for f in 餘)):
        return []
    if cx.料['目標'] is None:
        return []
    格們 = []
    for c in st.格:
        if any((f in st.合 for f, _ in c)):
            continue
        底 = set().union(*(_底(cx, st, f) for f, _ in c))
        if 底 <= 餘 and _綱(cx, st, c) == cx.料['目標']:
            格們.append((c, frozenset(底)))
    含 = collections.defaultdict(list)
    for c, 底 in 格們:
        for x in 底:
            含[x].append((c, 底))
    序 = sorted(餘)
    解們, 步 = ([], [0])

    def 找(已, 選):
        步[0] += 1
        if 步[0] > 20000 or len(解們) > 4:
            return
        剩 = [x for x in 序 if x not in 已]
        if not 剩:
            if len(選) == N:
                解們.append(tuple(sorted((tuple(sorted(c)) for c in 選))))
            return
        if len(選) >= N:
            return
        for c, 底 in 含[剩[0]]:
            if not 底 & 已:
                找(已 | 底, 選 + [c])
    找(frozenset(), [])
    out = []
    for s in dict.fromkeys(解們):
        if (nb := _綁(b, a[1], s)) is not None:
            out.append((nb, max((st.格拍[frozenset(c)] for c in s))))
    return out

def m_所求率(cx, st, b, a):
    if not cx.料.get('問'):
        return []
    nb = b
    for v, x in zip(a, cx.料['問']):
        nb = _綁(nb, v, x) if nb is not None else None
    return [(nb, cx.料['問拍'])] if nb is not None else []

def m_問平均(cx, st, b, a):
    return [(b, 0)] if cx.料.get('問平均') else []

def m_擁有(cx, st, b, a):
    out = []
    for r in cx.料['行']:
        if r['概念'] != '擁有' or len(r['參']) < 3 or r['值'] is None:
            continue
        nb = b
        for v, x in zip(a, [r['參'][0], r['參'][1], r['fid']]):
            nb = _綁(nb, v, x) if nb is not None else None
        if nb is not None:
            out.append((nb, r['拍']))
    return out

def m_速率(cx, st, b, a):
    out = []
    for r in cx.料['行']:
        if r['概念'] != '速率' or len(r['參']) != 4 or r['值'] is None:
            continue
        nb = b
        for v, x in zip(a, [r['參'][0], r['參'][1], r['fid'], r['參'][3]]):
            nb = _綁(nb, v, x) if nb is not None else None
        if nb is not None:
            out.append((nb, r['拍']))
    return out

def m_不是主(cx, st, b, a):
    return [(b, 0)] if b[a[0]] != b['?主'] else []

def m_沒有個數行(cx, st, b, a):
    m, X, Y = (b[a[0]], b['?X'], b['?Y'])
    行 = [r for r in cx.料['行'] if r['參'] and r['參'][0] == m]
    mx = [r for r in 行 if r['概念'] == '擁有' and r['參'][1] == X]
    mr = [r for r in 行 if r['概念'] == '速率' and len(r['參']) == 4 and (r['參'][1] == X) and (r['參'][3] == Y)]
    my = [r for r in 行 if r['概念'] == '擁有' and r['參'][1] == Y]
    return [(b, 0)] if len(mx) == 1 and (not mr) and (not my) else []

def m_群(cx, st, b, a):
    if not cx.料.get('問'):
        return []
    主人, X, Y = cx.料['問']
    N行 = [r for r in cx.料['行'] if r['概念'] == '擁有' and r['參'][:2] == [主人, Y]]
    if len(N行) != 1:
        return []
    成員 = {r['參'][0] for r in cx.料['行'] if r['參'] and r['參'][0] != 主人}
    if not 成員 or any((f'份{m}' not in st.單格 for m in 成員)):
        return []
    nb = _綁(_綁(_綁(b, '?X', X) or b, '?N', N行[0]['fid']) or b, '?成員', tuple(sorted(成員)))
    return [(nb, max([st.格拍.get(f'份{m}', 0) for m in 成員] + [cx.料['問拍']]))]

def _特(r):
    return f"{r['g']}⊃{r['f']}"

def _上層(cx, g):
    return [_特(r) for r in cx.料['鏈'] if r['g'] != g and BL._字(r['f']) and (BL._字(r['f']) <= BL._字(g))]

def _根們(cx):
    out = []
    for g in dict.fromkeys((r['g'] for r in cx.料['鏈'])):
        if not _上層(cx, g) and any((BL._族(g, t['物']) or BL._族(g, t['主']) for t in cx.料['總'])):
            out.append(g)
    return out

def m_總數(cx, st, b, a):
    return [(nb, t['拍']) for t in cx.料.get('總', []) if (nb := _綁(b, a[0], t['fid'])) is not None]

def m_根群(cx, st, b, a):
    t = next((x for x in cx.料['總'] if x['fid'] == b[a[1]]))
    out = []
    for g in _根們(cx):
        if (BL._族(g, t['物']) or BL._族(g, t['主'])) and (nb := _綁(b, a[0], g)) is not None:
            out.append((nb, min((r['拍'] for r in cx.料['鏈'] if r['g'] == g))))
    return out

def m_群格(cx, st, b, a):
    return [(nb, st.格拍[c]) for c in sorted(st.單格) if c.startswith('群{') and (nb := _綁(b, a[0], c[2:-1])) is not None]

def _子集(rest):

    def m(cx, st, b, a):
        return [(nb, r['拍']) for r in cx.料['鏈'] if r['g'] == b[a[1]] and (r['r'] == 'rest') == rest and ((nb := _綁(b, a[0], r['fid'])) is not None)]
    return m

def m_特格(cx, st, b, a):
    return [(nb, st.格拍[c]) for c in sorted(st.單格) if c.startswith('特{') and (nb := _綁(b, a[0], c[2:-1])) is not None]

def m_下層群(cx, st, b, a):
    s = b[a[1]]
    return [(nb, min((r['拍'] for r in cx.料['鏈'] if r['g'] == g))) for g in dict.fromkeys((r['g'] for r in cx.料['鏈'])) if s in _上層(cx, g) and (nb := _綁(b, a[0], g)) is not None]

def m_是目標(cx, st, b, a):
    s, 問 = (b[a[0]], cx.料['問'])
    特們 = {_特(r): r for r in cx.料['鏈']}
    直 = [k for k, r in 特們.items() if r['f'] in (問['物'], 問['主'])]
    if 直:
        return [(b, cx.料['問拍'])] if s in 直 else []
    根們 = _根們(cx)
    if not any((BL._族(問['物'], t['物']) for t in cx.料['總'])) and (not any((BL._族(問['物'], g) for g in 根們))):
        return []
    當父 = {p for g in dict.fromkeys((r['g'] for r in cx.料['鏈'])) for p in _上層(cx, g)}
    根字 = set().union(*(BL._字(g) for g in 根們), *(BL._字(t['物']) | BL._字(t['主']) for t in cx.料['總']))
    r = 特們.get(s)
    if r is None or s in 當父:
        return []
    剩 = BL._字(r['f']) - 根字
    return [(b, cx.料['問拍'])] if 剩 and 剩 <= 問['字'] else []

def m_期初期末(cx, st, b, a):
    p = cx.料.get('期差')
    if not p:
        return []
    nb = _綁(b, a[0], p[0])
    nb = _綁(nb, a[1], p[1]) if nb is not None else None
    return [(nb, max(_q(cx.料, p[0])['i'], _q(cx.料, p[1])['i']) + 1)] if nb is not None else []

def m_公因段們(cx, st, b, a):
    if cx.料['目標'] is None:
        return []
    全, out = (_全(cx), [])
    for k in cx.料['qs']:
        餘 = 全 - {k['fid']}
        if len(餘) < 4:
            continue
        除 = getattr(L, '名單平分開', False) and k.get('名單人數') and (len(k['量綱']) == 1) and all((dict(cx.料['目標']).get(u) == -n for u, n in k['量綱']))
        for e in (1, -1) if 除 else (1,):
            d = collections.Counter(dict(cx.料['目標']))
            for u, n in k['量綱']:
                d[u] -= n * e
            目 = frozenset(((u, n) for u, n in d.items() if n))
            if not 目:
                continue
            段 = []
            for c in st.格:
                if any((f in st.合 or f in st.差 for f, _ in c)):
                    continue
                底 = set().union(*(_底(cx, st, f) for f, _ in c))
                if len(底) >= 2 and 底 <= 餘 and (_綱(cx, st, c) == 目):
                    段.append((c, frozenset(底)))
            for n段 in (2, 3):
                for 組 in itertools.combinations(段, n段):
                    ids = [x[1] for x in 組]
                    if sum(map(len, ids)) == len(餘) and frozenset().union(*ids) == 餘:
                        nb = b
                        for v, x in zip(a, (k['fid'], e, tuple(sorted((tuple(sorted(c)) for c, _ in 組))))):
                            nb = _綁(nb, v, x) if nb is not None else None
                        if nb is not None:
                            out.append((nb, max([st.格拍[c] for c, _ in 組] + [k['i'] + 1, cx.料['問拍']])))
    return out

def m_字面格(cx, st, b, a):
    return [(nb, r['拍']) for r in cx.料['行'] if r['值'] is not None and (nb := _綁(b, a[0], r['fid'])) is not None]

def m_式子格(cx, st, b, a):
    return [(nb, r['拍']) for r in cx.料['定'] if r['種'] == '定義' and (nb := _綁(b, a[0], r['fid'])) is not None]

def m_方程行(cx, st, b, a):
    return [(nb, r['拍']) for r in cx.料['定'] if r['種'] == '方程' and (nb := _綁(b, a[0], r['fid'])) is not None]

def m_所求格(cx, st, b, a):
    g = cx.料.get('所求格')
    return [(nb, cx.料['問拍'])] if g and (nb := _綁(b, a[0], g)) is not None else []
樣式詞表 = {'期初期末': (m_期初期末, '期差：同一格只有期初、期末兩筆字面數、沒事件（本體 量綱鏈.期差 判）', 3), '公因段們': (m_公因段們, '提公因數：拿掉一個共用量 k，其餘剛好分成 2～3 段、每段量綱＝所求÷k、用完（本體 量綱鏈.提公因數）', 3), '字面格': (m_字面格, '反解一次：有字面數的一格 have(主, 物, 數)', 1), '式子格': (m_式子格, '反解一次：值是式子的一格 have(主, 物, 式)＝這格的一筆定義', 5), '方程行': (m_方程行, '反解一次：equation(左, 右)＝兩邊相等（一邊是單格時算那格一筆定義）', 5), '所求格': (m_所求格, '反解一次：所求是一格的引用 have(主, 物, ?)', 2), '總數': (m_總數, '比例鏈：卡上有數的 have（常識行不算）＝一群東西的總數', 1), '根群': (m_根群, '比例鏈：接不到上一層特徵、跟總數的物或主人同族的群（hockey team ↔ team）', 3), '群格': (m_群格, '比例鏈：已寫出的群格', 3), '子集': (_子集(False), '比例鏈：subset／percent(群, 特徵, 比例)，比例是數', 3), '其餘子集': (_子集(True), '比例鏈：subset(群, 特徵, rest)／rest(群, 特徵)', 3), '特格': (m_特格, '比例鏈：已寫出的特徵格', 3), '下層群': (m_下層群, '比例鏈：群名含這個特徵的字（red jelly bean ⊇ red）＝下一層', 3), '是目標': (m_是目標, '比例鏈：問句點名的那個特徵（物／主就是它，或末端特徵扣掉根字後都在問句裡）', 2), '量': (m_量, '一個有字面數的量（本體 量綱鏈.量們＋常識量們）', 3), '同綱群': (m_同綱群, '量綱一樣、主人不同的兩個以上的量', 3), '問句有合字': (m_問句有合字, '所求句有 total／together／they…', 2), '格': (m_格, '已寫出的一格（鏈）', 3), '量或合': (m_量或合, '一個量或一個合計', 3), '不重疊': (m_不重疊, '量不重複、鏈裡最多一個合計、合計的人不再單獨出現', 3), '長度未滿': (m_長度未滿, '鏈少於 5 項', 3), '綱等所求': (m_綱等所求, '這格量綱＝所求量綱', 3), '用完': (m_用完, '這格用到全部的量', 3), '用完含引用': (m_用完含引用, '這格用到全部的量；被推算行引用的事實，鏈用到引用它的格就算用到（第七任，本體 推算引用併入卡 729a5dd4）', 3), '子類項格們': (m_子類項格們, '所求＝各子類相加：每一項挑一格量綱＝那一項的鏈，合起來用完全部量（第七任，本體 子類合計卡＋逐項合計 a52dc5e5）', 3), '至少兩項': (m_至少兩項, '這格至少乘了兩項', 3), '段們': (m_段們, 'k 段鏈：量綱都＝所求、互不重疊、合起來用完、每段 ≥2 個量', 3), '所求率': (m_所求率, '所求是 rate(主, X, ?, Y)', 2), '問平均': (m_問平均, '問句形狀有「平均」', 2), '擁有': (m_擁有, 'have(主, 物, 數)', 1), '速率': (m_速率, 'rate(主, X, 數, Y)', 3), '不是主': (m_不是主, '成員不是主人', 1), '沒有個數行': (m_沒有個數行, '成員只有一行 X（同 平均.py 成員一）', 1), '群': (m_群, '收集槽：每個成員都有份格才亮（全包）', 3), '推算格': (m_推算格, '值本來是式子、由本體 解推算 算出來的格（不是現成數）', 3), '是所求格': (m_是所求格, '這格的（概念、主人、物）就是所求那一格', 2), '其餘都推算': (m_其餘都推算, '其他的量也都是推算格（都被方程組吃掉了，沒有剩下沒用的字面數）', 3), '所求式': (m_所求式, '寫手原本的所求是式子，葉子都對到事實或字面數', 2), '個數量': (m_個數量, 'have(主, X, N)：量綱只有 X、N 是 2～9 的整數（枚舉合計的份數）', 1), '所求是全部': (m_所求是全部, '所求是一個量、主人是空的或個數行的主人（不是其中一份、不是式子）', 2), '各份': (m_各份, '收集槽 群(份, N, 全包)：其餘量剛好分成 N 格、量綱＝所求、用完', 3)}

def _格名(c):
    return '格{' + '·'.join((f + ('' if e == 1 else '^-1') for f, e in sorted(c))) + '}'

def _值函(cx, st, 因子):
    if 因子 in st.差:
        a, b = st.差[因子]
        return lambda V, a=a, b=b: V[a] - V[b]
    if 因子 in st.合:
        g = st.合[因子]
        return lambda V, g=g: sum((V[x] for x in g), F(0))
    return lambda V, f=因子: V[f]

def w_量(cx, st, b, 拍):
    q = b['?q']
    c = frozenset({(q, 1)})
    st.新格(c, 拍)
    st.寫(式([(c, lambda V: F(1))], lambda V, q=q: V[q], f"{_格名(c)} ＝ {_q(cx.料, q)['名']}（{_q(cx.料, q)['值']}）", {q}, '量綱鏈.量'))

def w_合(cx, st, b, 拍):
    g = b['?g']
    成 = g[2:-1].split('+')
    st.合[g] = 成
    st.合綱[g] = _q(cx.料, 成[0])['量綱']
    st.合拍[g] = 拍
    c = frozenset({(g, 1)})
    st.新格(c, 拍)
    st.寫(式([(c, lambda V: F(1))], lambda V, 成=成: sum((V[x] for x in 成), F(0)), f'{_格名(c)} ＝ ' + ' ＋ '.join(成), set(成), '量綱鏈.合'))

def w_乘(cx, st, b, 拍):
    c, q = (b['?c'], b['?q'])
    v = _值函(cx, st, q)
    for e in (1, -1):
        n = frozenset(set(c) | {(q, e)})
        if n in st.格:
            continue
        st.新格(n, 拍)
        st.寫(式([(n, lambda V: F(1)), (c, (lambda V, v=v: -v(V)) if e == 1 else lambda V, v=v: -1 / v(V))], lambda V: F(0), f"{_格名(n)} ＝ {q}{('' if e == 1 else '^-1')} × {_格名(c)}", _底(cx, st, q), '量綱鏈.乘'))

def w_交卷(cx, st, b, 拍):
    c = b['?c']
    st.寫(式([('所求', lambda V: F(1)), (c, lambda V: F(-1))], lambda V: F(0), f'所求 ＝ {_格名(c)}', set(), '量綱鏈.交卷'))
    st.推得.add('滿鏈')

def _w_分段(k):

    def w(cx, st, b, 拍):
        cs = [b[f'?c{i}'] for i in range(1, k + 1)]
        st.寫(式([('所求', lambda V: F(1))] + [(c, lambda V: F(-1)) for c in cs], lambda V: F(0), '所求 ＝ ' + ' ＋ '.join(map(_格名, cs)), set(), f"量綱鏈.分段{('三' if k == 3 else '')}"))
        st.推得.add('二段' if k == 2 else '三段')
    return w

def _式值(t, V):
    if t[0] == '數':
        return F(t[1])
    if t[0] == '葉':
        return F(V[t[1]])
    vs = [_式值(x, V) for x in t[1]]
    out = vs[0]
    for v in vs[1:]:
        out = _運算[t[0]](out, v)
    return out

def _式文(t):
    if t[0] == '數':
        return str(t[1])
    if t[0] == '葉':
        return t[1]
    return '(' + f" {dict(加='＋', 減='－', 乘='×', 除='÷')[t[0]]} ".join((_式文(x) for x in t[1])) + ')'

def _式葉(t):
    return {t[1]} if t[0] == '葉' else set() if t[0] == '數' else set().union(*(_式葉(x) for x in t[1]))

def w_所求式(cx, st, b, 拍):
    t = cx.料['式']
    st.寫(式([('所求', lambda V: F(1))], lambda V, t=t: _式值(t, V), f'所求 ＝ {_式文(t)}', _式葉(t), '所求式.照算'))

def w_推算即所求(cx, st, b, 拍):
    q = b['?q']
    c = frozenset({(q, 1)})
    st.寫(式([('所求', lambda V: F(1)), (c, lambda V: F(-1))], lambda V: F(0), f'所求 ＝ {_格名(c)}（推算格，不是現成數）', _全(cx), '量綱鏈.推算即所求'))
    st.推得.add('所求已推算')

def w_枚舉(cx, st, b, 拍):
    n, s = (b['?n'], b['?cs'])
    cs = [frozenset(c) for c in s]
    st.寫(式([('所求', lambda V: F(1))] + [(c, lambda V: F(-1)) for c in cs], lambda V: F(0), '所求 ＝ ' + ' ＋ '.join(map(_格名, cs)) + f'（{len(cs)} 份＝{n}）', {n}, '量綱鏈.枚舉合計'))
    st.推得.add('枚舉')

def w_子類(cx, st, b, 拍):
    cs = [frozenset(c) for c in b['?cs']]
    st.寫(式([('所求', lambda V: F(1))] + [(c, lambda V: F(-1)) for c in cs], lambda V: F(0), '所求 ＝ ' + ' ＋ '.join(map(_格名, cs)) + '（各子類相加）', set(), '量綱鏈.子類合計'))

def _v(cx, fid):
    return next((r['值'] for r in cx.料['行'] if r['fid'] == fid))

def w_平均個數(cx, st, b, 拍):
    X, N = (b['?X'], b['?N'])
    st.寫(式([('所求', lambda V: F(1)), (f'總{X}', lambda V, N=N: -1 / V[N])], lambda V: F(0), f'所求 ＝ 格{{總{X}}} ÷ {N}（{_v(cx, N)}）', {N}, '平均.個數'))

def w_平均主總(cx, st, b, 拍):
    X, v = (b['?X'], b['?v'])
    st.新單格(f'總{X}', 拍)
    st.寫(式([(f'總{X}', lambda V: F(1))], lambda V, v=v: V[v], f'格{{總{X}}} ＝ {v}（{_v(cx, v)}）', {v}, '平均.主總'))
    st.推得.add('主總')

def w_成員一(cx, st, b, 拍):
    m, v = (b['?m'], b['?v'])
    st.新單格(f'份{m}', 拍)
    st.寫(式([(f'份{m}', lambda V: F(1))], lambda V, v=v: V[v], f'格{{份{m}}} ＝ {v}（{_v(cx, v)}）', {v}, '平均.成員一'))
    st.寫(式([(f'佔{m}', lambda V: F(1))], lambda V: F(1), f'格{{佔{m}}} ＝ 1', set(), '平均.成員一'))

def w_成員率(cx, st, b, 拍):
    m, r, n = (b['?m'], b['?r'], b['?n'])
    st.新單格(f'份{m}', 拍)
    st.寫(式([(f'份{m}', lambda V: F(1)), (f'佔{m}', lambda V, r=r: -V[r])], lambda V: F(0), f'格{{份{m}}} ＝ {r}（{_v(cx, r)}） × 格{{佔{m}}}', {r}, '平均.成員率'))
    st.寫(式([(f'佔{m}', lambda V: F(1))], lambda V, n=n: V[n], f'格{{佔{m}}} ＝ {n}（{_v(cx, n)}）', {n}, '平均.成員率'))

def w_群合(cx, st, b, 拍):
    X, N, 成 = (b['?X'], b['?N'], b['?成員'])
    st.寫(式([(f'總{X}', lambda V: F(1))] + [(f'份{m}', lambda V: F(-1)) for m in 成], lambda V: F(0), f'格{{總{X}}} ＝ ' + ' ＋ '.join((f'格{{份{m}}}' for m in 成)), set(), '平均.群合'))
    st.寫(式([(f'佔{m}', lambda V: F(1)) for m in 成], lambda V, N=N: V[N], ' ＋ '.join((f'格{{佔{m}}}' for m in 成)) + f' ＝ {N}（{_v(cx, N)}）', {N}, '平均.群合'))

def _列(cx, fid):
    return next((r for r in cx.料['鏈'] if r['fid'] == fid))

def w_比根(cx, st, b, 拍):
    g, t = (b['?g'], b['?t'])
    c = f'群{{{g}}}'
    st.新單格(c, 拍)
    st.寫(式([(c, lambda V: F(1))], lambda V, t=t: V[t], f'{c} ＝ {t}（{_v(cx, t)}）', {t}, '比例鏈.根'))

def w_比子集(cx, st, b, 拍):
    r, g = (_列(cx, b['?r']), f"群{{{b['?g']}}}")
    c = f'特{{{_特(r)}}}'
    st.新單格(c, 拍)
    st.寫(式([(c, lambda V: F(1)), (g, lambda V, f=r['fid']: -V[f])], lambda V: F(0), f"{c} ＝ {r['fid']}（{r['r']}） × {g}", {r['fid']}, '比例鏈.子集'))

def w_比其餘(cx, st, b, 拍):
    r, g = (_列(cx, b['?r']), f"群{{{b['?g']}}}")
    c = f'特{{{_特(r)}}}'
    兄 = list(dict.fromkeys((f'特{{{_特(x)}}}' for x in cx.料['鏈'] if x['g'] == r['g'] and x['fid'] != r['fid'])))
    st.新單格(c, 拍)
    st.寫(式([(c, lambda V: F(1)), (g, lambda V: F(-1))] + [(x, lambda V: F(1)) for x in 兄], lambda V: F(0), f'{c} ＝ {g}' + ''.join((f' － {x}' for x in 兄)), set(), '比例鏈.其餘'))

def w_比接層(cx, st, b, 拍):
    g, s = (f"群{{{b['?g']}}}", f"特{{{b['?s']}}}")
    st.新單格(g, 拍)
    st.寫(式([(g, lambda V: F(1)), (s, lambda V: F(-1))], lambda V: F(0), f'{g} ＝ {s}', set(), '比例鏈.接層'))

def w_比交卷(cx, st, b, 拍):
    s = f"特{{{b['?s']}}}"
    st.寫(式([('所求', lambda V: F(1)), (s, lambda V: F(-1))], lambda V: F(0), f'所求 ＝ {s}', set(), '比例鏈.交卷'))

def w_期差(cx, st, b, 拍):
    a0, b0 = (b['?起'], b['?末'])
    g = f'差{{{a0}-{b0}}}'
    st.差[g] = (a0, b0)
    st.合綱[g] = _q(cx.料, a0)['量綱']
    st.合拍[g] = 拍
    c = frozenset({(g, 1)})
    st.新格(c, 拍)
    st.寫(式([(c, lambda V: F(1))], lambda V, a0=a0, b0=b0: V[a0] - V[b0], f'{_格名(c)} ＝ {a0} － {b0}（用掉的量＝期初－期末）', {a0, b0}, '量綱鏈.期差'))

def w_公因(cx, st, b, 拍):
    k, e, 段 = (b['?k'], b['?e'], b['?段'])
    cs = [frozenset(c) for c in 段]
    if e == 1:
        項 = [('所求', lambda V: F(1))] + [(c, lambda V, k=k: -V[k]) for c in cs]
    else:
        項 = [('所求', lambda V: F(1))] + [(c, lambda V, k=k: -1 / V[k]) for c in cs]
    st.寫(式(項, lambda V: F(0), f"所求 ＝ {k}{('' if e == 1 else '^-1')} × (" + ' ＋ '.join(map(_格名, cs)) + ')', {k}, '量綱鏈.提公因數'))

def _反式(d, fid, 文, 規則):
    項 = [(g, lambda V, x=x: x) for g, x in d.items() if g is not None and x != 0]
    return 式(項, lambda V, c=d.get(None, F(0)): -c, 文, {fid}, 規則)

def w_反字面(cx, st, b, 拍):
    r = next((x for x in cx.料['行'] if x['fid'] == b['?f']))
    st.新單格(r['格'], 拍)
    st.寫(式([(r['格'], lambda V: F(1))], lambda V, f=r['fid']: V[f], f"{r['格']} ＝ {r['fid']}（{_數(r['值'])}）", {r['fid']}, '反解一次.字面'))

def w_反定義(cx, st, b, 拍):
    r = next((x for x in cx.料['定'] if x['fid'] == b['?f']))
    st.新單格(r['格'], 拍)
    st.寫(_反式(r['式'], r['fid'], f"{r['原']}（{r['格']} 的一筆定義）", '反解一次.定義'))

def w_反方程(cx, st, b, 拍):
    r = next((x for x in cx.料['定'] if x['fid'] == b['?f']))
    st.寫(_反式(r['式'], r['fid'], f"{r['原']}（兩邊相等）", '反解一次.方程'))

def w_反交卷(cx, st, b, 拍):
    g = b['?g']
    st.寫(式([('所求', lambda V: F(1)), (g, lambda V: F(-1))], lambda V: F(0), f'所求 ＝ {g}', set(), '反解一次.交卷'))
寫式表 = {'格{差?起?末} ＝ 值?起 － 值?末': w_期差, '所求 ＝ 值?k^?e × Σ 格{?段}': w_公因, '格{?f} ＝ 字面?f': w_反字面, '格{左?f} ＝ 式?f': w_反定義, '式左?f ＝ 式右?f': w_反方程, '所求 ＝ 格{?g}': w_反交卷, '格{群?g} ＝ 值?t': w_比根, '格{特?r} ＝ 比?r × 格{群?g}': w_比子集, '格{特?r} ＝ 格{群?g} － Σ 格{同群其他特}': w_比其餘, '格{群?g} ＝ 格{特?s}': w_比接層, '所求 ＝ 格{特?s}': w_比交卷, '格{?q} ＝ 值?q': w_量, '格{合?g} ＝ Σ 值?g': w_合, '格{?c·?q^±1} ＝ 值?q^±1 × 格{?c}': w_乘, '所求 ＝ 格{?c}': w_交卷, '所求 ＝ 格{?c1} ＋ 格{?c2}': _w_分段(2), '所求 ＝ 格{?c1} ＋ 格{?c2} ＋ 格{?c3}': _w_分段(3), '所求 ＝ Σ 格{?cs}': w_枚舉, '所求 ＝ Σ 子類格{?cs}': w_子類, '所求 ＝ 推算格{?q}': w_推算即所求, '所求 ＝ 式?e': w_所求式, '所求 ＝ 格{總?X} ÷ ?N': w_平均個數, '格{總?X} ＝ ?v': w_平均主總, '格{份?m} ＝ ?v ； 格{佔?m} ＝ 1': w_成員一, '格{份?m} ＝ ?r × 格{佔?m} ； 格{佔?m} ＝ ?n': w_成員率, '格{總?X} ＝ Σ 格{份?m} ； Σ 格{佔?m} ＝ ?N': w_群合}
_規則式 = re.compile('^規則 (\\S+?)\\.(\\S+?)：當〈(.*?)〉而且沒有〈(.*?)〉→ 寫〈(.*)〉\\s*$')
_控制式 = re.compile('^控制 先 (\\S+) 讓 (\\S+)：當 (\\S+)〈(.*?)〉\\s*$')
結果類表 = {'答': '寫了所求、解出值、過守門', '沒寫所求': '沒有規則寫所求（這塊沒亮到交卷）', '解不出': '帳本未定（所求解不出）', '矛盾': '帳本矛盾（歧義／條件矛盾）', '守門': '解出了但被守門擋（漏數、非整數、湊巧…）'}

def 結果類(r):
    if r.get('status') == 'ok':
        return '答'
    h = str(r.get('回話') or '')
    if h.startswith('(缺 積木'):
        return '沒寫所求'
    if h.startswith('(缺 格 自由格'):
        return '解不出'
    if h.startswith('(矛盾'):
        return '矛盾'
    return '守門'

def 載入(檔=規則檔, 只塊=None):
    塊們, 規則們, 錯, 控制們 = ({}, [], [], [])
    for n, l in enumerate(open(檔, encoding='utf-8').read().splitlines(), 1):
        l = l.strip()
        if not l or l.startswith('#'):
            continue
        if l.startswith('塊 '):
            t = l.split()
            d = dict(zip(t[2::2], t[3::2]))
            塊們[t[1]] = {'前綴': d.get('前綴'), '階': d.get('階'), '用到': d.get('用到', '讀過的'), '吃': d['吃'].split(',') if '吃' in d else None, '禁訂': d['禁訂'].split(',') if '禁訂' in d else None}
            continue
        if l.startswith('控制 '):
            m = _控制式.match(l)
            if not m:
                錯.append(f'第 {n} 行：不是「控制 先 A 讓 B：當 A〈結果類…〉」')
                continue
            A, B, A2, 類 = m.groups()
            類們 = set(類.split())
            if A2 != A:
                錯.append(f'第 {n} 行：控制 的「當」要看先跑的那塊 {A}，寫成 {A2}')
            for w in 類們 - set(結果類表):
                錯.append(f'第 {n} 行：結果類「{w}」沒登記')
            for x in (A, B):
                if x not in 塊們:
                    錯.append(f'第 {n} 行：控制 用到的塊 {x} 沒有宣告')
            控制們.append({'先': A, '讓': B, '當': 類們, '原文': l})
            continue
        m = _規則式.match(l)
        if not m:
            錯.append(f'第 {n} 行：不是「規則 塊.名：當〈…〉而且沒有〈…〉→ 寫〈…〉」')
            continue
        塊, 名, 樣, 禁, 寫 = m.groups()
        if 只塊 and 塊 not in 只塊:
            continue
        項 = [x.split() for x in 樣.split(' 且 ')]
        for t in 項:
            if t[0] not in 樣式詞表:
                錯.append(f'第 {n} 行 {塊}.{名}：樣式詞「{t[0]}」沒登記')
        禁們 = 禁.split()
        for w in 禁們:
            if w not in 卡詞表 and w not in 推得詞表:
                錯.append(f'第 {n} 行 {塊}.{名}：禁止詞「{w}」沒登記')
        if 寫.strip() not in 寫式表:
            錯.append(f'第 {n} 行 {塊}.{名}：關係式「{寫.strip()}」沒登記')
        if 塊 not in 塊們:
            錯.append(f'第 {n} 行：塊 {塊} 沒有宣告（塊 行要寫在規則前面）')
        規則們.append({'塊': 塊, '名': f'{塊}.{名}', '樣': 項, '禁': set(禁們), '寫': 寫.strip(), '原文': l})
    if 錯:
        raise 拒('規則檔載入失敗（fail-closed）：' + '；'.join(錯))
    if 只塊:
        塊們 = {k: v for k, v in 塊們.items() if k in 只塊}
    for c in 控制們:
        if c['先'] in 塊們 and c['讓'] in 塊們:
            塊們[c['讓']].setdefault('讓', []).append(c)
    層 = {r['名']: 0 for r in 規則們}
    for _ in range(len(規則們)):
        for r in 規則們:
            for w in r['禁'] & set(推得詞表):
                src = 推得詞表[w]
                if src in 層:
                    層[r['名']] = max(層[r['名']], 層[src] + 1)
    for r in 規則們:
        r['層'] = 層[r['名']]
    return (塊們, 規則們)
_概念英 = dict(J.EN, subset='subset', percent='percent')
_詞英 = dict(J.EN_WORD)
_中文字 = re.compile('[㐀-鿿！-～]')
_規則英 = {'量綱鏈.子類合計': 'add up the named sub-kinds', '量綱鏈.期差': 'used amount = start - end', '量綱鏈.提公因數': 'common factor x (sum of segments)', '反解一次.字面': 'a number given in the text', '反解一次.定義': 'a cell defined by an expression', '反解一次.方程': 'both sides are equal', '反解一次.交卷': 'the asked cell is the answer', '量綱鏈.推算': 'solved from the equations', '量綱鏈.量': 'read a quantity', '量綱鏈.合': 'add a same-unit group', '量綱鏈.乘': 'multiply along the unit chain', '量綱鏈.交卷': 'the chain with the asked unit is the answer', '量綱鏈.分段': 'two segments add up', '量綱鏈.分段三': 'three segments add up', '量綱鏈.枚舉合計': 'sum the N parts', '量綱鏈.推算即所求': 'the solved cell is the answer', '所求式.照算': 'compute the asked expression', '平均.個數': 'average = total / count', '平均.主總': 'total is given', '平均.成員一': "one member's share", '平均.成員率': 'member share = rate x count', '平均.群合': 'all members add up to the total', '比例鏈.根': 'the whole group', '比例鏈.子集': 'part = fraction x group', '比例鏈.其餘': 'rest = group - other parts', '比例鏈.接層': 'the part is the next group', '比例鏈.交卷': 'the named part is the answer'}

def _英名(s):
    s = str(s)
    m = re.match('^(\\S+?)\\[(.*)\\]$', s)
    if m:
        s = f"{m.group(1)}({', '.join((x.strip().strip(chr(39)) for x in m.group(2).split(',')))})"
    m = re.match('^([^(\\s]+)\\((.*)\\)$', s)
    if m:
        s = f'{_概念英.get(m.group(1), m.group(1))}({m.group(2)})'
    for 中, 英 in _詞英.items():
        s = s.replace(中, 英)
    return s

def _中名(s):
    s = str(s)
    m = re.match('^([A-Za-z]+)\\((.*)\\)$', s)
    return f'{J.ZH.get(m.group(1), m.group(1))}({m.group(2)})' if m else s

def _數(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'
要稿 = False

def 解題稿(塊, cx, 群, V):
    主 = getattr(cx, '主', None) or []
    實 = sorted(set().union(*(e.實 for e in 群)), key=lambda f: int(f[1:]) if f[1:].isdigit() else 0)
    已知, 名, 推算格, 依據 = ([], {}, {}, {})
    for f in 實:
        別 = chr(ord('A') + len(已知)) if len(已知) < 26 else f'K{len(已知)}'
        if 塊 == '量綱鏈':
            q = next((x for x in cx.料['qs'] if x['fid'] == f))
            中名, 出 = (q['名'], 主[q['i']].get('原文') if q['i'] < len(主) and isinstance(主[q['i']], dict) else '')
            if q.get('推算'):
                推算格[f] = q
                名[f] = _英名(q['名'])
                continue
        elif 塊 == '反解一次':
            r = next((x for x in cx.料['行'] if x['fid'] == f))
            if r['值'] is None:
                d = next((x for x in cx.料['定'] if x['fid'] == f))
                名[f] = f"L{r['拍']}"
                依據[f] = d
                continue
            中名, 出 = (r['格'], r['出'])
        else:
            r = next((x for x in cx.料['行'] if x['fid'] == f))
            n = r['拍'] - 1
            if 塊 == '比例鏈':
                k = next((x for x in cx.料['鏈'] if x['fid'] == f), None)
                t = next((x for x in cx.料['總'] if x['fid'] == f), None)
                中名 = f"subset['{k['g']}', '{k['f']}']" if k else f"擁有['{t['主']}', '{t['物']}']"
                帳 = getattr(主, '帳', None) or []
                出 = str(帳[n]) if n < len(帳) else ''
            elif 塊 == '所求式':
                中名 = f"{r['鍵'][0]}['{r['鍵'][1]}', '{r['鍵'][2]}']"
                原 = getattr(主, '原式', None) or []
                出 = 原[n].get('原文', '') if n < len(原) else ''
            else:
                中名 = f"{r['概念']}[{', '.join((repr(x) for x in r['參'][:2]))}]"
                出 = 主[n].get('原文', '') if n < len(主) and isinstance(主[n], dict) else ''
        名[f] = 別
        m = re.search('[\\"「](.*?)[\\"」]', str(出 or ''))
        出 = (m.group(1) if m else str(出 or ''))[:90]
        已知.append({'名': 別, '量': 中名, '值': _數(V[f]), '中': f'{別} ＝ {_中名(中名)} ＝ {_數(V[f])}\u3000出處「{出}」', '英': f'Known: {別} = {_英名(中名)} = {_數(V[f])}. Source: "{出}"'})
    方程句 = [str(p.get('句號') or i + 1) for i, p in enumerate(主) if isinstance(p, dict) and p.get('概念') != '問題' and (p.get('概念') == '方程' or any((isinstance(a, dict) for a in p.get('參數', []))))]
    推算量 = {}
    for f, q in 推算格.items():
        推算量[frozenset({(f, 1)})] = q
    格名 = {'所求': '所求'}

    def 格述(c):
        if isinstance(c, frozenset):
            s = ' × '.join((名.get(f, f) if e == 1 else f'1/{名.get(f, f)}' for f, e in sorted(c)))
            return (s, s.replace('×', '*'))
        s = str(c)
        for 前, 英 in (('群{', 'group '), ('特{', 'part '), ('總', 'total '), ('份', 'share of '), ('佔', 'count of ')):
            if s.startswith(前):
                return (s, 英 + s[len(前):].rstrip('}').replace('⊃', ' -> '))
        return (_中名(s), _英名(s))

    def 式文(e, 主格=None):
        項 = [(c, F(f(V))) for c, f in e.項]
        項 = [(c, k) for c, k in 項 if k != 0]
        右 = F(e.右(V))
        左 = next(((c, k) for c, k in 項 if c == 主格), 項[0] if 項 else None)
        if 左 is None:
            return (f'0 ＝ {_數(右)}', f'0 = {_數(右)}')
        c0, k0 = 左
        片 = []
        if 右 != 0:
            片.append(_數(右 / k0))
        for c, k in 項:
            if c == c0:
                continue
            係 = -k / k0
            片.append(('' if 係 == 1 else f'{_數(係)} × ') + 格名[c] if 係 > 0 else (f'－ {_數(-係)} × ' if 係 != -1 else '－ ') + 格名[c])
        右文 = ' ＋ '.join(片).replace('＋ －', '－') or '0'
        return (f'{格名[c0]} ＝ {右文}', f"{格名[c0]} = {右文.replace('＋', '+').replace('－', '-').replace('×', '*')}".replace('所求', 'answer'))
    知, 序, 待 = (set(), [], [])
    for e in sorted(群, key=lambda e: (getattr(e, '拍', 0), e.提交)):
        待.append(e)
        while True:
            進 = False
            for x in list(待):
                未 = [c for c, f in x.項 if F(f(V)) != 0 and c not in 知]
                if len(未) > 1:
                    continue
                待.remove(x)
                if not 未:
                    序.append((x, None, '驗算'))
                else:
                    主格 = 未[0]
                    正 = x.項[0][0] == 主格 and x.提交 == e.提交 and ('推算即所求' not in x.規則)
                    if x.規則 == '量綱鏈.量' and 主格 in 推算量:
                        正 = False
                    序.append((x, 主格, '正推' if 正 else '反推'))
                    知.add(主格)
                進 = True
            if not 進:
                break
    要格, 要步 = ({'所求'}, set())
    for j in range(len(序) - 1, -1, -1):
        x, 主格, _ = 序[j]
        if 主格 is not None and 主格 in 要格:
            要步.add(j)
            要格 |= {c for c, f in x.項 if F(f(V)) != 0}
    for j in [j for j in range(len(序)) if j in 要步] + [j for j in range(len(序)) if j not in 要步]:
        for c, f in 序[j][0].項:
            if c not in 格名 and F(f(V)) != 0:
                格名[c] = f'X{len(格名)}'
    for x in 待:
        for c, _ in x.項:
            格名.setdefault(c, f'X{len(格名)}')
    向英表 = {'正推': 'forward', '反推': 'backward', '驗算': 'check'}

    def 一步(x, 主格, 向):
        中, 英 = 式文(x, 主格)
        拍 = getattr(x, '拍', 0)
        用 = '、'.join((名[f] for f in sorted(x.實) if f in 名 and f not in 依據 and (f not in 推算格)))
        尾中 = f'\u3000用到 {用}' if 用 else ''
        尾英 = f". Uses {用.replace('、', ', ')}" if 用 else ''
        for f in sorted(x.實):
            if f in 依據:
                尾中 += f"\u3000依據 {名[f]}：{依據[f]['原']}"
                尾英 += f". From {名[f]}: {依據[f]['原']}"
        規英 = _規則英.get(x.規則, x.規則)
        if x.規則 == '量綱鏈.量' and 主格 in 推算量:
            q = 推算量[主格]
            中 = f"{格名[主格]} ＝ {_數(q['值'])}（{_中名(q['名'])}，本體 解推算 用卡上的式子行／方程行一起解）"
            英 = f"{格名[主格]} = {_數(q['值'])} ({_英名(q['名'])}, solved together from the expression / equation lines)"
            尾中 = f"\u3000用到方程：第 {'、'.join(方程句)} 句" if 方程句 else ''
            尾英 = f". Uses the equations in sentence {', '.join(方程句)}" if 方程句 else ''
            規英 = _規則英['量綱鏈.推算']
        return {'拍': 拍, '規則': x.規則, '向': 向, '中': f'第{拍}拍 {x.規則}（{向}）：{中}{尾中}', '英': f'Beat {拍}, {規英} ({向英表[向]}): {英}{尾英}'}
    步 = [一步(*序[j]) for j in range(len(序)) if j in 要步]
    沒用 = []
    for j in range(len(序)):
        if j in 要步:
            continue
        s, 主格 = (一步(*序[j]), 序[j][1])
        if 主格 is not None and 主格 != '所求':
            中, 英 = 格述(主格)
            s['中'] += f'（{格名[主格]}＝{中}，沒進答案）'
            s['英'] += f' ({格名[主格]} = {英}, not used by the answer)'
        沒用.append(s)
    沒用 += [{'拍': getattr(x, '拍', 0), '規則': x.規則, '向': '留符號', '中': f"第{getattr(x, '拍', 0)}拍 {x.規則}（留符號，沒解到）：{式文(x)[0]}", '英': f"Beat {getattr(x, '拍', 0)}, {_規則英.get(x.規則, x.規則)} (kept as a symbol, not solved): {式文(x)[1]}"} for x in 待]
    要變 = [c for c in 格名 if c != '所求' and any((c in {d for d, _ in 序[j][0].項} for j in 要步))]
    變數 = []
    for c in 要變:
        中, 英 = 格述(c)
        變數.append({'名': 格名[c], '中': f'{格名[c]}：{中}（未知）', '英': f'Unknown: {格名[c]} = {英}'})
    稿 = {'已知': 已知, '變數': 變數, '問題': {'中': '問題：' + ('、'.join((s['中'].split('：', 1)[1] for s in 步 if s['中'].split('：', 1)[1].startswith('所求'))) or '（沒有規則寫所求）'), '英': 'Question: ' + ('; '.join((s['英'].split(': ', 1)[1].replace('所求', 'answer') for s in 步 if s['英'].split(': ', 1)[1].startswith('answer'))) or '(no rule wrote the answer)')}, '步驟': 步}
    if 沒用:
        稿['試過沒用'] = 沒用
    髒 = [x['英'] for 段 in ('已知', '變數', '步驟', '試過沒用') for x in 稿.get(段, [])] + [稿['問題']['英']]
    if (髒 := [s for s in 髒 if _中文字.search(s)]):
        稿['英文欄有中文'] = 髒
    return 稿

class 狀態:

    def __init__(self):
        self.格, self.格拍, self.單格 = (set(), {}, set())
        self.合, self.合綱, self.合拍 = ({}, {}, {})
        self.差 = {}
        self.式們, self.推得, self.亮 = ([], set(), {})
        self.提交號 = 0

    def 新格(self, c, 拍):
        self.格.add(c)
        self.格拍[c] = 拍

    def 新單格(self, c, 拍):
        self.單格.add(c)
        self.格拍[c] = 拍

    def 寫(self, e):
        e.提交 = self.提交號
        e.拍 = getattr(self, '當拍', 0)
        self.式們.append(e)

class 卡境:

    def __init__(self, 料, 詞):
        self.料, self.詞 = (料, 詞)

def _比對(cx, st, 項):
    bs = [({}, 0)]
    for t in 項:
        f = 樣式詞表[t[0]][0]
        nbs = []
        for b, 拍 in bs:
            for nb, p in f(cx, st, b, t[1:]):
                nbs.append((nb, max(拍, p)))
        bs = nbs
        if not bs:
            break
    return bs

def _事件ID(b):

    def 凍(v):
        return tuple(sorted(v)) if isinstance(v, frozenset) else v
    return tuple(sorted(((k, repr(凍(v))) for k, v in b.items())))

def 跑塊(塊, 設, 規則們, 主):
    詞, 料 = 讀卡表[塊](主)
    cx, st = (卡境(料, 詞), 狀態())
    cx.主 = 主
    rs = [r for r in 規則們 if r['塊'] == 塊]
    拍們 = sorted({q['i'] + 1 for q in 料.get('qs', [])} | {r['拍'] for r in 料.get('行', [])} | ({料['問拍']} if 料.get('問拍') else set())) or [1]
    for 層 in sorted({r['層'] for r in rs}):
        for t in 拍們:
            while True:
                新 = False
                for r in rs:
                    if r['層'] != 層 or r['禁'] & (詞 | st.推得):
                        continue
                    for b, 拍 in _比對(cx, st, r['樣']):
                        if 拍 > t:
                            continue
                        k = (r['名'], _事件ID(b))
                        if k in st.亮:
                            continue
                        st.亮[k] = t
                        st.提交號 += 1
                        st.當拍 = t
                        寫式表[r['寫']](cx, st, b, t)
                        新 = True
                        if len(st.格) > 30000:
                            return _拒({'亮': [], '式': []}, _句('疑', '範圍', _問句(cx), '候選', '格太多'), f'{塊}：格太多')
                if not 新:
                    break
    return 收尾(塊, 設, cx, st)

def 收尾(塊, 設, cx, st):
    亮 = sorted(((t, n) for (n, _), t in st.亮.items()), key=lambda x: x[0])
    亮計 = collections.Counter((f'{n}@拍{t}' for t, n in 亮))
    基 = {'亮': [f'{k}×{v}' if v > 1 else k for k, v in 亮計.items()], '卡詞': sorted(cx.詞)}
    答們 = [e for e in st.式們 if any((g == '所求' for g, _ in e.項))]
    if not 答們:
        return _拒(dict(基, 式=[]), [_句('缺', '積木', _所求名(cx))] + _卡詞句(cx), f'{塊}：沒有規則寫所求' + (f"（卡詞 {'、'.join(sorted(cx.詞))}）" if cx.詞 else ''))
    鄰 = collections.defaultdict(set)
    同筆 = collections.defaultdict(set)
    for i, e in enumerate(st.式們):
        同筆[e.提交].add(i)
        for g, _ in e.項:
            鄰[g].add(i)
    看, 用, 待 = ({'所求'}, set(), ['所求'])
    while 待:
        g = 待.pop()
        for i0 in list(鄰[g]):
            for i in 同筆[st.式們[i0].提交]:
                if i not in 用:
                    用.add(i)
                    for h, _ in st.式們[i].項:
                        if h not in 看:
                            看.add(h)
                            待.append(h)
    群 = [st.式們[i] for i in sorted(用)]
    實 = set().union(*(e.實 for e in 群))
    基['式'] = [e.文 for e in 群][:40]
    基['用'] = sorted(_含引用(cx, 實) if 塊 == '量綱鏈' else 實)
    if 要稿:
        V稿 = {q['fid']: q['值'] for q in cx.料['qs']} if 塊 == '量綱鏈' else {r['fid']: r['值'] for r in cx.料['行'] if r['值'] is not None}
        try:
            基['稿'] = 解題稿(塊, cx, 群, V稿)
        except Exception as e:
            基['稿'] = {'錯': f'{type(e).__name__}: {e}'}
    if 塊 == '量綱鏈':
        V = {q['fid']: q['值'] for q in cx.料['qs']}
        讀過 = {f for (n, eid), _ in st.亮.items() if n == '量綱鏈.量' for k, f in eid if k == '?q'}
        讀過 = {f.strip("'") for f in 讀過}
        實 = _含引用(cx, 實)
        if 設['用到'] == '讀過的' and 讀過 - 實:
            沒 = sorted(讀過 - 實)
            return _拒(基, _句('疑', '沒用到', _fid句(cx, 沒[0]), '候選', *沒[:3]), f'{塊}：讀進來的數沒用到（{沒[:3]}）')
        r = 解(群, '所求', V)
        if r[0] != '值':
            return _拒(基, _矛盾或缺(r, 群, V), f"{塊}：帳本{r[0]}（{('歧義：兩條鏈值不同' if r[0] == '矛盾' else '所求解不出')}）")
        r2 = 解(群, '所求', {q['fid']: q['質'] for q in cx.料['qs']})
        if r2[0] != '值':
            return _拒(基, _句('疑', '湊巧', _問句(cx), '候選', '所求'), f'{塊}：換數字後帳本{r2[0]}（湊巧）')
        v = r[1]
        if v < 0 or v.denominator != 1:
            return _拒(基, _句('疑', '答型', _問句(cx), '候選', _數(v)), f'{塊}：非整數或負（{v}）')
        return dict(基, status='ok', value=str(v), 積木='規則·量綱鏈')
    V = {r['fid']: r['值'] for r in cx.料['行'] if r['值'] is not None}
    數行 = {r['fid'] for r in cx.料['行']}

    def 沒用(註):
        沒 = sorted(數行 - 實)
        return _拒(基, _句('疑', '沒用到', _fid句(cx, 沒[0]), '候選', *沒[:3]), f'{塊}：{註}（{沒[:3]}）')
    if 塊 == '所求式':
        if 設['用到'] == '全部數行' and 數行 - 實:
            return 沒用('有數的行沒用到')
        try:
            r = 解(群, '所求', V)
        except ZeroDivisionError:
            return _拒(基, _句('疑', '答型', _問句(cx), '候選', '除以0'), f'{塊}：除以 0')
        if r[0] != '值':
            return _拒(基, _矛盾或缺(r, 群, V), f'{塊}：帳本{r[0]}')
        v = r[1]
        if v < 0 or v.denominator != 1:
            return _拒(基, _句('疑', '答型', _問句(cx), '候選', _數(v)), f'{塊}：非整數或負（{v}）')
        return dict(基, status='ok', value=str(v), 積木='規則·所求式')
    if 塊 == '反解一次':
        if 數行 - 實:
            return 沒用('有行沒用到')
        r = 解(群, '所求', V)
        if r[0] != '值':
            return _拒(基, _矛盾或缺(r, 群, V), f"{塊}：帳本{r[0]}（{('方程互相矛盾' if r[0] == '矛盾' else '解不唯一')}）")
        v = r[1]
        if v < 0 or v.denominator != 1:
            return _拒(基, _句('疑', '答型', _問句(cx), '候選', _數(v)), f'{塊}：非整數或負（{v}）')
        return dict(基, status='ok', value=str(v), 積木='規則·反解一次')
    if 塊 == '比例鏈':
        if 數行 - 實:
            return 沒用('有數的行沒用到')
        r = 解(群, '所求', V)
        if r[0] != '值':
            return _拒(基, _矛盾或缺(r, 群, V), f"{塊}：帳本{r[0]}（{('兩條路值不同' if r[0] == '矛盾' else '所求解不出')}）")
        v = r[1]
        if v <= 0 or v.denominator != 1:
            return _拒(基, _句('疑', '答型', _問句(cx), '候選', _數(v)), f'{塊}：數出來的個數不是正整數（{v}）')
        return dict(基, status='ok', value=str(v), 積木='規則·比例鏈')
    if 設['用到'] == '全部數行' and 數行 - 實:
        return 沒用('有數的行沒用到')
    r = 解(群, '所求', V)
    if r[0] != '值':
        return _拒(基, _矛盾或缺(r, 群, V), f"{塊}：帳本{r[0]}（{('成員個數加起來不等於 N' if r[0] == '矛盾' else '所求解不出')}）")
    v = r[1]
    if v <= 0:
        return _拒(基, _句('疑', '答型', _問句(cx), '候選', _數(v)), f'{塊}：平均不是正數')
    s = str(v.numerator) if v.denominator == 1 else str(float(v)) if (v * 10 ** 6).denominator == 1 else f'{v.numerator}/{v.denominator}'
    return dict(基, status='ok', value=s, 積木='規則·平均')

def 規則答(主, 塊們, 規則們, 訂閱=None):
    各 = {}
    for 塊, 設 in 塊們.items():
        try:
            給 = _訂閱(主, 訂閱[塊]) if 訂閱 is not None and 塊 in 訂閱 else copy.deepcopy(主)
            各[塊] = 跑塊(塊, 設, 規則們, 給)
            各[塊]['拿到'] = _行數(塊, 給)
        except Exception as e:
            各[塊] = _拒({'亮': [], '式': []}, _句('疑', '例外', 'S?', type(e).__name__), f'{塊}：執行例外 {type(e).__name__}: {str(e)[:60]}')
    for 塊, 設 in 塊們.items():
        for c in 設.get('讓', []):
            類 = 結果類(各.get(c['先'], {}))
            if 各[塊].get('status') == 'ok' and 類 not in c['當']:
                各[塊] = _拒(dict(各[塊], 原答=各[塊].get('value'), value=None), _句('讓', 塊, c['先'], 類), f"{塊}：選取順序（{c['先']} 先，結果＝{類}，不讓 {塊}）")
    ok = [(b, r) for b, r in 各.items() if r.get('status') == 'ok']
    if len({r['value'] for _, r in ok}) > 1:
        v1, v2 = sorted({r['value'] for _, r in ok})[:2]
        return (_拒({}, _句('矛盾', '所求', v1, '與', v2), '兩塊答案不同'), 各)
    if ok:
        return (ok[0][1], 各)
    主句 = list(dict.fromkeys((r.get('回話') for r in 各.values() if r.get('回話'))))
    return (dict(_拒({}, 主句 or [_句('缺', '積木', '所求格')], '；'.join((str(r.get('註', '')) for r in 各.values()))), 各回話={b: r.get('回話') for b, r in 各.items()}), 各)

def _同(a, b):
    try:
        return F(str(a)) == F(str(b))
    except (ValueError, ZeroDivisionError):
        return False

def _py(主, 帳):
    try:
        a = L.答(copy.deepcopy(主))
    except Exception as e:
        a = {'status': '拒', 'reason': f'例外 {type(e).__name__}'}
    try:
        b = PJ.答(list(帳))
    except Exception as e:
        b = {'status': '拒', 'reason': f'例外 {type(e).__name__}'}
    try:
        c = BL.答(list(帳))
    except Exception as e:
        c = {'status': '拒', 'reason': f'例外 {type(e).__name__}'}
    return {'量綱鏈': {k: a.get(k) for k in ('status', 'value', 'reason')}, '平均': {k: b.get(k) for k in ('status', 'value', 'reason')}, '比例鏈': {k: c.get(k) for k in ('status', 'value', 'reason')}}

def 跑一卡(卡, 塊們, 規則們):
    主, 帳, 狀 = 前處理(卡)
    if 狀 == '拆不了':
        return (_拒({}, _句('疑', '歧義', 'S?', '候選', '讀題器'), '拆不了（主鏈另報）'), {}, _py(主, 帳), 狀)
    總, 各 = 規則答(主, 塊們, 規則們)
    return (總, 各, _py(主, 帳), 狀)

def cmd_一題(a):
    塊們, 規則們 = 載入()
    d = 取題.取(a[0], 標答=True)
    卡 = d['卡']
    if len(a) > 1 and a[1].startswith('--卡檔='):
        卡 = next((json.loads(l)['卡'] for l in open(a[1].split('=', 1)[1], encoding='utf-8') if json.loads(l)['題號'] == a[0]))
    總, 各, py, 狀 = 跑一卡(卡, 塊們, 規則們)
    print('卡：')
    for l in 卡:
        if not l.lstrip().startswith('參考算法('):
            print('  ', l)
    for 塊, r in 各.items():
        print(f"[{塊}] {r.get('status')} {r.get('value') or r.get('reason')}")
        print('   亮：', '、'.join(r.get('亮', [])[:20]))
        for s in r.get('式', [])[:12]:
            print('   式：', s)
    print('規則版：', 總.get('value') or 總.get('reason'), '｜Python 直呼：', {k: v.get('value') or v.get('reason') for k, v in py.items()}, '｜標答：', d.get('標答'))

def cmd_掃(a):
    塊們, 規則們 = 載入()
    同格 = [x['題'] for x in json.load(open(同格42檔, encoding='utf-8'))['題']]
    out, 範圍 = ({}, [])
    for d in 取題.開發題(標答=True):
        k = d['題號']
        try:
            總, 各, py, 狀 = 跑一卡(d['卡'], 塊們, 規則們)
        except Exception as e:
            總, 各, py, 狀 = (_拒({}, _句('疑', '例外', 'S?', type(e).__name__), f'前處理例外 {type(e).__name__}'), {}, {}, None)
        觸 = [b for b in ('量綱鏈', '平均') if py.get(b, {}).get('status') == 'ok' or 各.get(b, {}).get('status') == 'ok' or 各.get(b, {}).get('原答')]
        觸 += [b for b in ('反解一次',) if 各.get(b, {}).get('status') == 'ok' or 各.get(b, {}).get('原答')]
        out[k] = {'規則': {x: 總.get(x) for x in ('status', 'value', 'reason', '積木', '註')}, '各塊': {b: {x: r.get(x) for x in ('status', 'value', 'reason', '回話', '回話們', '註', '亮')} for b, r in 各.items()}, 'py': py, '觸發': 觸, '同格42': k in 同格, '標': d.get('標答'), '拆卡': 狀}
        if 觸 or k in 同格:
            範圍.append(k)
    json.dump({'收據': 收據(), '範圍': 範圍, '逐題': out}, open(掃檔, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('開發卡', len(out), '範圍', len(範圍), '（觸發', sum((1 for v in out.values() if v['觸發'])), '＋同格42 去重）')
    print('--只題=' + ','.join(範圍))

def _git(*a):
    import subprocess
    try:
        return subprocess.run(['git', *a], cwd=這裡, capture_output=True, text=True, encoding='utf-8').stdout.strip()
    except Exception:
        return ''

def 收據():
    import datetime
    return {'時間': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), 'HEAD': _git('rev-parse', '--short', 'HEAD'), '規則檔SHA': _git('hash-object', 規則檔), '執行器SHA': _git('hash-object', os.path.abspath(__file__)), '量綱鏈SHA': _git('hash-object', os.path.join(這裡, '分層', '量綱鏈.py'))}

def _主鏈表(檔):
    d = json.load(open(檔, encoding='utf-8'))['結果']
    欄 = [k for k in d if '拆不了另報' not in k][-1]
    return (d[欄]['逐題（不含批次2）'], 欄)

def cmd_比對(a):
    主檔 = next((x.split('=', 1)[1] for x in a if x.startswith('--主鏈=')))
    掃 = json.load(open(掃檔, encoding='utf-8'))
    主, 欄 = _主鏈表(主檔)
    類 = collections.defaultdict(list)
    for k in 掃['範圍']:
        x, m = (掃['逐題'][k], 主.get(k))
        if m is None:
            類['主鏈沒跑到'].append(k)
            continue
        r = x['規則']
        規答, 主答 = (r.get('status') == 'ok', m['判'] in ('對', '錯'))
        if 規答 and 主答:
            c = '一致' if _同(r['value'], m['值']) else '兩邊答案不同'
        elif not 規答 and (not 主答):
            c = '一致'
        elif 規答:
            c = '規則版多答對' if _同(r['value'], x['標']) else '規則版多答錯'
        else:
            c = '規則版少答'
        類[c].append(k)
    逐 = {k: {'規則': 掃['逐題'][k]['規則'], '主鏈': 主.get(k), 'py': 掃['逐題'][k]['py'], '觸發': 掃['逐題'][k]['觸發'], '同格42': 掃['逐題'][k]['同格42'], '標': 掃['逐題'][k]['標']} for k in 掃['範圍']}
    分 = {}
    for 名, 篩 in (('全部', lambda k: True), ('觸發', lambda k: 逐[k]['觸發']), ('同格42', lambda k: 逐[k]['同格42'])):
        分[名] = {c: len([k for k in v if 篩(k)]) for c, v in 類.items()}
    規答們 = [k for k in 逐 if 逐[k]['規則'].get('status') == 'ok']
    規錯 = [k for k in 規答們 if not _同(逐[k]['規則'].get('value'), 逐[k]['標'])]
    主判 = collections.Counter(((逐[k]['主鏈'] or {}).get('判', '沒跑到') for k in 逐))
    對標答 = {'規則版': {'有答': len(規答們), '對': len(規答們) - len(規錯), '有答但不對': 規錯}, '主鏈': dict(主判), '範圍': len(逐)}
    res = {'說明': '規則版（螺旋規則.txt＋積木螺旋語_規則.py）vs 主鏈（量_正版卡全部 --只問未知 --方言 --只題）逐題；範圍＝兩塊會觸發的開發卡（規則版或 Python 直呼答了）＋同格42', '收據': {'比對': 收據(), '掃': 掃.get('收據')}, '主鏈檔': os.path.basename(主檔), '主鏈欄': 欄, '四數': 分, '對標答': 對標答, '各類題號': dict(類), '逐題': 逐}
    old = json.load(open(結果檔, encoding='utf-8')) if os.path.exists(結果檔) else {}
    old.update(res)
    json.dump(old, open(結果檔, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for 名, v in 分.items():
        print(名, v)
    for c, ks in 類.items():
        print(c, len(ks), ks[:12])
    print('對標答：', json.dumps(對標答, ensure_ascii=False))
    print('收據：', json.dumps(res['收據']['比對'], ensure_ascii=False))

def _結果簽(r):
    return (r.get('status'), r.get('value'))

def cmd_擴充驗收(a):

    def 開(s):
        檔, _, 塊 = s.rpartition(':')
        if not 檔 or '\\' in 塊 or '/' in 塊:
            檔, 塊 = (s, '')
        檔 = 檔 if os.path.isabs(檔) else os.path.join(這裡, 檔)
        return 載入(檔, set(塊.split(',')) if 塊 else None)
    舊s = next((x.split('=', 1)[1] for x in a if x.startswith('舊=')))
    新s = next((x.split('=', 1)[1] for x in a if x.startswith('新=')))
    舊塊, 舊規 = 開(舊s)
    新塊, 新規 = 開(新s)
    舊名 = {r['名']: r['原文'] for r in 舊規}
    新增 = [r['名'] for r in 新規 if r['名'] not in 舊名 or 舊名[r['名']] != r['原文']]
    刪 = [n for n in 舊名 if n not in {r['名'] for r in 新規}]

    def 詞(規):
        return ({t[0] for r in 規 for t in r['樣']}, {w for r in 規 for w in r['禁']}, {r['寫'] for r in 規})
    舊詞, 新詞 = (詞(舊規), 詞(新規))
    新詞們 = {'樣式詞': sorted(新詞[0] - 舊詞[0]), '禁止詞': sorted(新詞[1] - 舊詞[1]), '關係式': sorted(新詞[2] - 舊詞[2])}
    亮過 = collections.Counter()
    變, 漏, 不變, 舊亮變 = ([], [], 0, [])
    判變 = collections.Counter()
    for d in 取題.開發題(標答=True):
        k = d['題號']
        try:
            主, 帳, 狀 = 前處理(d['卡'])
        except Exception:
            continue
        if 狀 == '拆不了':
            continue
        o, oe = 規則答(主, 舊塊, 舊規)
        n, ne = 規則答(主, 新塊, 新規)
        新亮 = {x.split('@')[0] for r in ne.values() for x in r.get('亮', []) if x.split('@')[0] in 新增}
        for x in 新亮:
            亮過[x] += 1
        if _結果簽(o) != _結果簽(n):

            def 判(r):
                return '拒' if r.get('status') != 'ok' else '對' if _同(r['value'], d.get('標答')) else '錯'
            判變[f'{判(o)}→{判(n)}'] += 1
            變.append(k)
            if not 新亮:
                漏.append(k)
        elif not 新亮:
            不變 += 1
            舊亮o = {b: r.get('亮') for b, r in oe.items()}
            舊亮n = {b: r.get('亮') for b, r in ne.items() if b in oe}
            if 舊亮o != 舊亮n:
                舊亮變.append(k)
    沒亮 = [n for n in 新增 if 亮過[n] == 0]
    res = {'舊': 舊s, '新': 新s, '新增或改的規則': 新增, '刪掉的規則': 刪, '新詞': 新詞們, '①新詞能用': {'過': not 沒亮, '每條新規則亮過幾張卡': dict(亮過), '沒亮過': 沒亮}, '②上層文法限定範圍': {'過': not 漏, '答案有變的卡': len(變), '有變卻沒新規則亮（外漏）': 漏[:20], '變化': dict(判變)}, '③舊卡不變': {'過': not 舊亮變, '沒新規則亮的卡': 不變, '舊規則亮法變了': 舊亮變[:20]}, '淨效益': {'對→錯': 判變.get('對→錯', 0), '對→拒': 判變.get('對→拒', 0), '拒→對': 判變.get('拒→對', 0), '拒→錯': 判變.get('拒→錯', 0)}}
    old = json.load(open(結果檔, encoding='utf-8')) if os.path.exists(結果檔) else {}
    old['擴充驗收'] = res
    json.dump(old, open(結果檔, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != '新詞'}, ensure_ascii=False, indent=1))
    print('新詞：', json.dumps(新詞們, ensure_ascii=False))
    return 0 if not 沒亮 and (not 漏) and (not 舊亮變) and (not 判變.get('對→錯')) and (not 判變.get('對→拒')) else 1
變形題 = [{'塊': '平均', '原題': 'train-2135', '換': {'12': '15', '14.7': '13.2', '9.3': '10.8'}, '答': '13.5', '算': '(2×15 + 13.2 + 10.8) ÷ 4 = 54 ÷ 4 = 13.5'}, {'塊': '量綱鏈', '原題': 'train-5657', '換': {'4': '5'}, '答': '104', '算': '520 週 × 每週 1/5 隻 = 104'}, {'塊': '量綱鏈', '原題': 'train-1399', '換': {'7': '9'}, '答': '34', '算': 'shortest＝9＋3＝12、austin＝12－4＝8、highest＝4×8＋2＝34'}, {'塊': '量綱鏈', '原題': 'train-1399', '換': {'2': '3'}, '答': '27', '算': 'shortest＝10、austin＝6、highest＝4×6＋3＝27'}, {'塊': '量綱鏈', '原題': 'train-797', '換': {'1.5': '2', '2.5': '3'}, '答': '13', '算': '第一隻 2、第二隻 2×2＝4、第三隻 4＋3＝7，合計 13'}, {'塊': '所求式', '原題': 'train-4635', '換': {'15': '20'}, '答': '26', '算': '20 包 × 每包 1 支紅＋3×2＝26'}, {'塊': '比例鏈', '原題': 'train-2257', '換': {'4000': '2000', '4,000': '2,000', '3/4': '1/2'}, '答': '250', '算': '2000 × 1/2（紅）× 1/4（椰子口味）＝ 250'}, {'塊': '比例鏈', '原題': 'train-1649', '換': {'500': '800'}, '答': '40', '算': '800 × 20/100 × 1/4 ＝ 40'}, {'塊': '量綱鏈', '原題': 'train-86', '換': {'0.25': '0.5'}, '答': '3', '算': '(2 − 0.5) ÷ 0.5 ＝ 3（期差）'}, {'塊': '量綱鏈', '原題': 'train-745', '換': {'500': '300'}, '答': '1200', '算': '300 × (2×1 ＋ 4×0.5) ＝ 1200（提公因數）'}, {'塊': '量綱鏈', '原題': 'train-900', '換': {'40': '50'}, '答': '4000', '算': '(2×30 ＋ 1×20) × 50 ＝ 4000（提公因數）'}, {'塊': '反解一次', '原題': 'train-2709', '換': {'20': '15'}, '答': '90', '算': 'a ＝ 2×15 ＝ 30；a ＝ c/3 → c ＝ 90'}, {'塊': '量綱鏈', '原題': 'train-293', '換': {'6': '10', '3': '2', '5': '4'}, '答': '70', '算': '10×2 ＋ 10×4 ＋ 10 ＝ 70'}, {'塊': '量綱鏈', '原題': 'train-904', '換': {'16': '8'}, '答': '4', '算': '2×1/4 ＝ 1/2 杯；1/2×8÷1 ＝ 4'}, {'塊': '量綱鏈', '原題': 'train-1843', '換': {'20': '30', '300': '450'}, '答': '30', '算': '30×1/2 ＝ 15；450÷15 ＝ 30'}]

def cmd_變形(a):
    塊們, 規則們 = 載入()
    掃 = json.load(open(掃檔, encoding='utf-8')) if os.path.exists(掃檔) else {'逐題': {}}
    題們 = list(變形題)
    if not any((x['塊'] == '量綱鏈' for x in 題們)):
        題們.append(_量綱鏈變形(掃))
    out = []
    for v in 題們:
        if v is None:
            continue
        d = 取題.取(v['原題'])
        卡 = []
        for l in d['卡']:
            if l.lstrip().startswith('參考算法('):
                continue
            for 舊, 新 in v['換'].items():
                l = re.sub('(?<![\\d.])' + re.escape(舊) + '(?![\\d.])', 新, l)
            卡.append(l)
        總, 各, py, 狀 = 跑一卡(卡, 塊們, 規則們)
        r = {'塊': v['塊'], '原題': v['原題'], '換': v['換'], '應答': v['答'], '算': v['算'], '卡': 卡, '規則版': 總.get('value') or 總.get('reason'), 'Python直呼': py.get(v['塊'], {}).get('value') or py.get(v['塊'], {}).get('reason') or '（沒有 Python 本體）', '亮': 各.get(v['塊'], {}).get('亮'), '式': 各.get(v['塊'], {}).get('式', [])[:8], '規則版對': _同(總.get('value'), v['答']), 'Python對': _同(py.get(v['塊'], {}).get('value'), v['答'])}
        out.append(r)
        print(json.dumps({k: r[k] for k in ('塊', '原題', '換', '應答', '規則版', 'Python直呼', '規則版對', 'Python對')}, ensure_ascii=False))
    with open(os.path.join(這裡, '積木螺旋語_變形卡.jsonl'), 'w', encoding='utf-8') as f:
        for r in out:
            f.write(json.dumps({'題號': r['原題'], '卡': r['卡']}, ensure_ascii=False) + '\n')
    old = json.load(open(結果檔, encoding='utf-8')) if os.path.exists(結果檔) else {}
    old['變形題'] = out
    json.dump(old, open(結果檔, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def _量綱鏈變形(掃):
    for k in ('train-5657',):
        d = 取題.取(k)
        return {'塊': '量綱鏈', '原題': k, '換': {'4': '5'}, '答': '104', '算': '520 週 × 每週 1/5 隻 = 104'} if d else None
    return None
落後帳檔 = os.path.join(這裡, '積木螺旋語_落後帳.jsonl')
_本體 = {'量綱鏈': (L, '分層/量綱鏈.py'), '平均': (PJ, '分層/平均.py'), '比例鏈': (BL, '分層/比例鏈.py')}

def _py一塊(塊, 主, 帳):
    try:
        return L.答(copy.deepcopy(主)) if 塊 == '量綱鏈' else PJ.答(list(帳)) if 塊 == '平均' else BL.答(list(帳))
    except Exception as e:
        return {'status': '拒', 'reason': f'例外 {type(e).__name__}'}

def _引入commit(旗, 檔):
    out = _git('log', '-S', f'{旗} =', '--reverse', '--format=%h %ad %s', '--date=format:%m-%d %H:%M', '--', 檔)
    return out.splitlines()[0][:110] if out else ''

def 落後分類(卡, 標, 塊們, 規則們):
    主, 帳, 狀 = 前處理(卡)
    if 狀 == '拆不了':
        return {'類': '觸發範圍', '因': '拆不了（主鏈另報）'}
    總, 各 = 規則答(主, 塊們, 規則們)
    if 總.get('status') == 'ok':
        各 = {}
    錯答 = []
    for 塊, (mod, 檔) in _本體.items():
        r = _py一塊(塊, 主, 帳)
        if r.get('status') != 'ok':
            continue
        if not _同(r.get('value'), 標):
            錯答.append(f"{塊}={r.get('value')}")
            continue
        旗們 = []
        for 旗 in [k for k, v in vars(mod).items() if v is True and (not k.startswith('_'))]:
            setattr(mod, 旗, False)
            try:
                r2 = _py一塊(塊, 主, 帳)
            finally:
                setattr(mod, 旗, True)
            if not (r2.get('status') == 'ok' and _同(r2.get('value'), 標)):
                旗們.append(旗)
        元凶 = {旗: _引入commit(旗, 檔) for 旗 in 旗們}
        最新 = max(元凶.values(), key=lambda c: c.split()[1:3] if c else [], default='')
        out = {'類': '規則還沒搬', '塊': 塊, '本體答': r.get('value'), '開關': 旗們, 'commit': 元凶, '拉開的commit': 最新, '已補上': 總.get('status') == 'ok', '規則版現在': 總.get('value') or 總.get('reason', '')[:60]}
        if not 旗們:
            上次 = _git('log', '-1', '--format=%h', '--', 規則檔)
            out['候選commit'] = _git('log', '--format=%h %s', f'{上次}..HEAD', '--', 檔).splitlines()[:8]
        return out
    擋 = [r.get('reason') for r in 各.values() if str(r.get('回話', '')).startswith('(讓')]
    if 錯答 or 擋:
        return {'類': '刻意守門', '因': '本體答錯 ' + '、'.join(錯答) if 錯答 else 擋[0], '已補上': 總.get('status') == 'ok'}
    return {'類': '觸發範圍', '因': '規則管的本體（量綱鏈／平均／比例鏈）也不答，主鏈由別的積木答', '已補上': 總.get('status') == 'ok', '規則版現在': 總.get('value') if 總.get('status') == 'ok' else None}

def cmd_落後(a):
    塊們, 規則們 = 載入()
    基 = json.load(open(結果檔, encoding='utf-8'))
    逐 = 基.get('逐題', {})
    題們 = list(基.get('各類題號', {}).get('規則版少答', []))
    if '--全' in a:
        for d in 取題.開發題():
            if d['題號'] not in 題們:
                題們.append(d['題號'])
    分, 細 = (collections.defaultdict(list), {})
    for k in 題們:
        d = 取題.取(k, 標答=True)
        try:
            r = 落後分類(d['卡'], d.get('標答'), 塊們, 規則們)
        except Exception as e:
            r = {'類': '觸發範圍', '因': f'例外 {type(e).__name__}'}
        r['主鏈判'] = (逐.get(k, {}).get('主鏈') or {}).get('判')
        if '--全' in a and k not in 基.get('各類題號', {}).get('規則版少答', []) and (r['類'] != '規則還沒搬'):
            continue
        分[r['類']].append(k)
        細[k] = r
    依commit = collections.defaultdict(list)
    for k in 分.get('規則還沒搬', []):
        c = 細[k].get('拉開的commit') or ''
        依commit[c.split()[0] if c else '沒有開關對得上'].append(k)
    行 = {'收據': 收據(), '基準': {'主鏈檔': 基.get('主鏈檔'), '比對收據': (基.get('收據') or {}).get('比對')}, '基準少答': len(基.get('各類題號', {}).get('規則版少答', [])), '全掃': '--全' in a, '三類': {c: len(v) for c, v in 分.items()}, '規則還沒搬_依commit': dict(依commit), '各類題號': dict(分)}
    補 = [k for k in 細 if 細[k].get('已補上')]
    行['現在已補上'] = 補
    基['落後檢查'] = dict(行, 逐題=細)
    json.dump(基, open(結果檔, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with open(落後帳檔, 'a', encoding='utf-8') as f:
        f.write(json.dumps(行, ensure_ascii=False) + '\n')
    摘 = f"規則落後檢查 {行['收據']['HEAD']}：" + '、'.join((f'{c} {len(v)}' for c, v in 分.items())) + (f"（現在規則版已答 {len(補)}：{'、'.join(補[:8])}）" if 補 else '') + ('；落後依 commit ' + '、'.join((f'{c}:{len(v)}' for c, v in 依commit.items())) if 依commit else '；沒有落後')
    print(摘)
    for k, r in 細.items():
        print(' ', k, r['類'], r.get('塊', ''), r.get('開關', ''), list((r.get('commit') or {}).values())[:2] or r.get('因', ''))
    return 0

def cmd_解題稿(a):
    global 要稿
    要稿 = True
    塊們, 規則們 = 載入()
    out = {}
    for k in a:
        d = 取題.取(k, 標答=True)
        總, 各, py, 狀 = 跑一卡(d['卡'], 塊們, 規則們)
        用塊 = (總.get('積木') or '').replace('規則·', '') or next((b for b, r in 各.items() if r.get('稿')), None)
        稿 = dict(各.get(用塊, {}).get('稿') or {'錯': '沒有塊寫出式子'})
        稿['答案'] = {'中': f"答案：{總.get('value')}（{用塊} 塊）" if 總.get('status') == 'ok' else f"答案：拒（{總.get('reason')}）", '英': f"Answer: {總.get('value')}" if 總.get('status') == 'ok' else 'Answer: refused'}
        稿['塊'], 稿['標答'] = (用塊, d.get('標答'))
        out[k] = 稿
        print(f"===== {k}（{用塊} 塊；標答 {d.get('標答')}）=====")
        if '錯' in 稿:
            print('  ', 稿['錯'])
        for 段 in ('已知', '變數', '問題', '步驟', '答案', '試過沒用'):
            v = 稿.get(段)
            if v is None:
                continue
            print(f'【{段}】')
            for x in v if isinstance(v, list) else [v]:
                print('  中｜', x['中'])
                print('  英｜', x['英'])
        if 稿.get('英文欄有中文'):
            print('  ！警告：英文欄有中文（設計擋錯；補 _規則英 或 解析.EN）：', 稿['英文欄有中文'][:3])
    old = json.load(open(結果檔, encoding='utf-8')) if os.path.exists(結果檔) else {}
    old['解題稿'] = out
    json.dump(old, open(結果檔, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
派送檔 = os.path.join(這裡, '積木螺旋語_派送.json')
_概念詞 = {'變化': {'增加', '減少'}, '子集比例': {'子集'}, '預設值': {'式常'}}
_概念快取 = {}
_讀哪份 = {'所求式': '原式', '比例鏈': '帳', '反解一次': '原行'}

def _行詞(l):
    if isinstance(l, dict):
        c = l.get('概念')
    else:
        l = str(l)
        if l not in _概念快取:
            m = re.match('\\s*([A-Za-z_]+)\\(', l)
            c = None
            if m:
                try:
                    r = 方.讀卡([l])
                    c = r[0].get('概念') if r else None
                except Exception:
                    c = None
                c = c or J.ZH.get(m.group(1), m.group(1))
            _概念快取[l] = c
        c = _概念快取[l]
    return (c, _概念詞.get(c, {c}))

def _收(l, 詞們):
    c, ws = _行詞(l)
    return c == '問題' or bool(ws & 詞們)

def _訂閱(主, 詞們):
    新 = 卡列([copy.deepcopy(p) for p in 主 if _收(p, 詞們)])
    新.原式 = [copy.deepcopy(p) for p in 主.原式 or [] if _收(p, 詞們)]
    新.帳 = [l for l in 主.帳 or [] if _收(l, 詞們)]
    新.原行 = [l for l in 主.原行 or [] if _收(l, 詞們)]
    return 新

def _行數(塊, 主):
    k = _讀哪份.get(塊)
    return sum((1 for l in (getattr(主, k) if k else 主) or [] if _行詞(l)[0] != '問題'))

def 訂閱表(塊們, 加禁=False):
    宣 = {x['名']: x for x in json.load(open(os.path.join(這裡, '螺旋宣告.json'), encoding='utf-8'))['宣告']}
    out, 來源 = ({}, {})
    for 塊, 設 in 塊們.items():
        吃, 禁, src = (設.get('吃'), 設.get('禁訂') or [], '螺旋規則.txt')
        if 吃 is None:
            x = 宣.get(塊) or next((v for k, v in 宣.items() if k.startswith(塊 + '（')), None)
            吃, 禁, src = (x.get('吃') or [], x.get('禁') or [], '螺旋宣告:' + x['名']) if x else ([], [], '沒有宣告')
        out[塊] = {w.split('（')[0] for w in 吃} | ({w.split('（')[0] for w in 禁} if 加禁 else set())
        來源[塊] = src
    return (out, 來源)

def cmd_派送(a):
    塊們, 規則們 = 載入()
    範圍 = json.load(open(掃檔, encoding='utf-8'))['範圍']
    for x in a:
        if x.startswith('--只題='):
            範圍 = x.split('=', 1)[1].split(',')
    臂 = {'吃': 訂閱表(塊們)[0], '吃加禁': 訂閱表(塊們, True)[0]}
    計 = {b: collections.Counter() for b in 塊們}
    變 = {k: [] for k in 臂}
    逐, 例 = ({}, [])
    for k in 範圍:
        d = 取題.取(k, 標答=True)
        try:
            主, _, 狀 = 前處理(d['卡'])
        except Exception:
            continue
        if 狀 == '拆不了':
            continue
        總, 各 = 規則答(主, 塊們, 規則們)
        for b, r in 各.items():
            拿, 用 = (r.get('拿到', 0), len(r.get('用') or []) if r.get('status') == 'ok' else 0)
            計[b].update({'卡': 1, '拿到': 拿, '用到': 用})
            if r.get('status') == 'ok':
                計[b].update({'答': 1, '答時拿到': 拿})
                例.append({'題': k, '塊': b, '拿到': 拿, '用到': 用, '差': 拿 - 用})
        原 = 總.get('value') if 總.get('status') == 'ok' else None
        rec = {'原': 原 or 總.get('回話'), '標': d.get('標答')}
        for 名, 表 in 臂.items():
            總2, 各2 = 規則答(主, 塊們, 規則們, 訂閱=表)
            新 = 總2.get('value') if 總2.get('status') == 'ok' else None
            rec[名] = 新 or 總2.get('回話')
            for b, r in 各2.items():
                計[b][名 + '拿到'] += r.get('拿到', 0)
            if 新 != 原:
                類 = '拒→答' if 原 is None else '答→拒' if 新 is None else '答案變'
                變[名].append({'題': k, '類': 類, '原': 原 or 總.get('回話'), '新': 新 or 總2.get('回話'), '標': d.get('標答'), '新對標答': 新 is not None and _同(新, d.get('標答')), '原對標答': 原 is not None and _同(原, d.get('標答')), '原答的塊': [b for b, r in 各.items() if r.get('status') == 'ok'], '新答的塊': [b for b, r in 各2.items() if r.get('status') == 'ok'], '新各塊回話': {b: r.get('回話') for b, r in 各2.items() if r.get('status') != 'ok' and r.get('回話') != 各.get(b, {}).get('回話')}})
        逐[k] = rec
    塊表 = sorted(({'塊': b, **dict(c), '差距': c['拿到'] - c['用到'], '答時差距': c['答時拿到'] - c['用到']} for b, c in 計.items()), key=lambda x: -x['差距'])
    摘 = {名: collections.Counter((x['類'] + ('（新對）' if x['新對標答'] else '（新不對）' if x['新'] and x['類'] != '答→拒' else '') for x in v)) for 名, v in 變.items()}
    out = {'收據': 收據(), '張數': len(逐), '訂閱詞': {k: {b: sorted(s) for b, s in v.items()} for k, v in 臂.items()}, '訂閱來源': 訂閱表(塊們)[1], '每塊': 塊表, '差距最大前5（單題單塊，答出來的）': sorted(例, key=lambda x: -x['差'])[:5], '訂閱變化摘要': {k: dict(v) for k, v in 摘.items()}, '訂閱變化': 變, '逐題': 逐}
    json.dump(out, open(派送檔, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('張數', len(逐))
    for x in 塊表:
        print(f"  {x['塊']}: 卡 {x['卡']}、拿到 {x['拿到']}、答 {x.get('答', 0)} 張用到 {x['用到']}（答時拿到 {x.get('答時拿到', 0)}）、差距 {x['差距']}；訂閱後拿到 吃 {x.get('吃拿到', 0)}／吃加禁 {x.get('吃加禁拿到', 0)}")
    print('  差距最大前5（單題單塊）：', out['差距最大前5（單題單塊，答出來的）'])
    for 名, v in 變.items():
        print(f'  訂閱={名}：變 {len(v)} 張 {dict(摘[名])}')
        for x in v[:12]:
            print('    ', x['題'], x['類'], x['原'], '→', x['新'], '標', x['標'])

def main(a):
    命 = {'一題': cmd_一題, '掃': cmd_掃, '比對': cmd_比對, '擴充驗收': cmd_擴充驗收, '變形': cmd_變形, '解題稿': cmd_解題稿, '落後': cmd_落後, '派送': cmd_派送}
    if not a or a[0] not in 命:
        print(__doc__)
        return 2
    if a[0] in ('掃', '擴充驗收', '落後', '派送'):
        sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[2] / '團隊系統'))
        from 排程守門 import 守門
        守門('積木螺旋語_規則', a[0], mb=600, 分=10)
        a = [x for x in a if x not in ('--不排程', '--不等')]
    return 命[a[0]](a[1:]) or 0
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
