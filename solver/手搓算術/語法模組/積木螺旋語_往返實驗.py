# -*- coding: utf-8 -*-
import json
import os
import re
import 題文正規
import sys
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from 分層 import 守恆帳本 as 帳本積木
from 分層 import 帳 as 帳體
單位表 = {'個': ('個數', 1), 'dozen': ('個數', 12), 'liter': ('容量', 1), 'milliliter': ('容量', F(1, 1000)), 'kilogram': ('重量', 1), 'gram': ('重量', F(1, 1000)), 'dollar': ('錢', 1), 'cent': ('錢', F(1, 100))}
量綱預設物 = {'錢': 'money'}
代名詞 = {'she', 'he', 'She', 'He'}
時序字 = {'At first': ('錨', '起'), 'In the beginning': ('錨', '起'), 'Before that': ('錨', '前上'), 'After that': ('錨', '後上'), 'Now': ('錨', '末'), 'Then': ('接', None), 'Later': ('接', None)}
子句時序 = {'Before': '後句先', 'After': '前句先'}
卡頭 = {'狀態', '事件', '所求', '序'}
保留字 = 卡頭 | {'擁有', '移轉', '購買', '餘量', '起', '末', '前', '後'}
P = '(?P<{}>[A-Z][a-z]+|she|he)'
AMT = '(?P<amt>(?:\\d+|a|one)(?: (?!to\\b|from\\b)[a-z]+){1,3})'
說法表 = [('有', '狀態', '擁有', P.format('p') + ' (?:has|had|owns|owned) ' + AMT, {'主': 'p'}), ('給_to', '事件', '移轉', P.format('p') + ' (?:gives|gave|passes|passed|sends|sent) ' + AMT + ' to ' + P.format('q'), {'給': 'p', '收': 'q'}), ('給_雙賓', '事件', '移轉', P.format('p') + ' (?:gives|gave|hands|handed) ' + P.format('q') + ' ' + AMT, {'給': 'p', '收': 'q'}), ('收_from', '事件', '移轉', P.format('q') + ' (?:receives|received|gets|got) ' + AMT + ' from ' + P.format('p'), {'給': 'p', '收': 'q'}), ('買', '事件', '購買', P.format('p') + ' (?:buys|bought) ' + AMT, {'主': 'p'})]
問法表 = ['How (?:many|much) (?P<x>[a-z]+(?: of [a-z]+)?) (?:does|did|do) ' + P.format('p') + ' have(?P<rest>.*)', 'How (?:many|much) (?P<x>[a-z]+(?: of [a-z]+)?) (?:are|were|is|was) left with ' + P.format('p') + '(?P<rest>.*)']

class 拒(Exception):
    pass

def _單數(w):
    if w.endswith('ies'):
        return w[:-3] + 'y'
    if w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w

def _量(s):
    t = s.split()
    n = 1 if t[0] in ('a', 'one') else int(t[0])
    w = [_單數(x) for x in t[1:]]
    if len(w) >= 3 and w[1] == 'of':
        u, o = (w[0], w[2])
    elif len(w) == 2 and w[0] in 單位表:
        u, o = (w[0], w[1])
    elif len(w) == 1 and w[0] in 單位表:
        u, o = (w[0], 量綱預設物.get(單位表[w[0]][0]))
    elif len(w) == 1:
        u, o = ('個', w[0])
    else:
        raise 拒(f'量詞片語沒登記：{s}')
    if u not in 單位表:
        raise 拒(f'單位沒登記（fail-closed）：{u}')
    if o is not None and o in 保留字:
        raise 拒(f'物名撞保留字：{o}')
    return (n, u, o)

def 讀題(英文):
    句們 = [s.strip() for s in 題文正規.切句(英文.strip(), '舊無驚嘆') if s.strip()]
    標 = []
    上主 = [None]

    def 人(x):
        if x in 代名詞:
            if not 上主[0]:
                raise 拒('代名詞找不到人')
            return 上主[0]
        if x.lower() in 保留字:
            raise 拒(f'人名撞保留字：{x}')
        return x.lower()

    def 子句(s, 句號, 原文, 時序):
        s = s.strip().rstrip('.?')
        for 名, 類, 概念, rx, 槽 in 說法表:
            m = re.fullmatch(rx, s)
            if m:
                n, u, o = _量(m.group('amt'))
                參 = {k: 人(m.group(v)) for k, v in 槽.items()}
                上主[0] = 參.get('給', 參.get('主'))
                return {'句號': 句號, '原文': 原文, '段': s, '類': 類, '概念': 概念, '說法': 名, '參': 參, '量': [n, u, o], '時序': 時序}
        raise 拒(f'句型沒登記（fail-closed）：{s}')
    for i, 句 in enumerate(句們, 1):
        if 句.startswith('How'):
            for rx in 問法表:
                m = re.fullmatch(rx, 句.rstrip('?').strip())
                if m:
                    x = m.group('x').split()
                    o = _單數(x[-1])
                    if len(x) == 1 and o in 單位表:
                        o = 量綱預設物.get(單位表[o][0])
                    rest = m.group('rest').strip()
                    錨 = '前' if re.search('\\b(at first|in the beginning|before|originally|to begin with)\\b', rest) else '後'
                    參照 = None
                    mm = re.search('before (?:she |he )?(\\w+)', rest)
                    if mm:
                        參照 = mm.group(1)
                    標.append({'句號': i, '原文': 句, '類': '所求', '主': 人(m.group('p')), '物': o, '錨': 錨, '參照動詞': 參照})
                    break
            else:
                raise 拒(f'問句沒登記（fail-closed）：{句}')
            continue
        m = re.match('(Before|After) (.+?), (.+)$', 句)
        if m and m.group(2) != 'that':
            a = 子句(m.group(2), i, 句, None)
            b = 子句(m.group(3), i, 句, None)
            關 = 子句時序[m.group(1)]
            先, 後 = (b, a) if 關 == '後句先' else (a, b)
            先['時序'] = {'字': m.group(1), '先於': id(後)}
            標 += [a, b]
            for x in (a, b):
                x['子句字'] = m.group(1)
            continue
        時序 = None
        for 字, v in 時序字.items():
            if 句.startswith(字 + ',') or 句.startswith(字 + ' '):
                時序 = {'字': 字, '種': v}
                句 = 句[len(字):].lstrip(', ')
                break
        標.append(子句(句, i, 句們[i - 1], 時序))
    return 標

def 編卡(標):
    事件 = [x for x in 標 if x['類'] == '事件']
    邊 = set()
    for x in 事件:
        if x.get('時序') and '先於' in x['時序']:
            邊.add((id(x), x['時序']['先於']))
    for a, b in zip(事件, 事件[1:]):
        if a['句號'] != b['句號'] and (id(b), id(a)) not in 邊:
            for x in [e for e in 事件 if e['句號'] == a['句號']]:
                for y in [e for e in 事件 if e['句號'] == b['句號']]:
                    邊.add((id(x), id(y)))
    剩 = list(事件)
    序 = []
    while 剩:
        可 = [x for x in 剩 if not any((b == id(x) and a in {id(y) for y in 剩} for a, b in 邊))]
        if not 可:
            raise 拒('事件先後成環')
        序.append(可[0])
        剩.remove(可[0])
    for k, x in enumerate(序, 1):
        x['ID'] = f'e{k}'
    ID = {id(x): x['ID'] for x in 序}
    行 = []
    上事件 = [None]
    for x in 標:
        出處 = f"#{x['句號']}「{x['原文']}」"
        if x['類'] == '事件':
            上事件[0] = x['ID']
            n, u, o = x['量']
            if x['概念'] == '移轉':
                行.append({'頭': '事件', 'ID': x['ID'], '式': ['移轉', x['參']['給'], x['參']['收'], o, n, u], '出處': 出處})
            else:
                行.append({'頭': '事件', 'ID': x['ID'], '式': ['購買', x['參']['主'], o, n, u], '出處': 出處})
        elif x['類'] == '狀態':
            n, u, o = x['量']
            種 = (x.get('時序') or {}).get('種', ('錨', None))
            if 種[1] == '起' or (種[1] is None and 上事件[0] is None):
                錨 = ['起']
            elif 種[1] == '前上':
                錨 = ['前', 上事件[0]]
            elif 種[1] in ('後上', '末') and 上事件[0]:
                錨 = ['後', 上事件[0]] if 種[1] == '後上' else ['末']
            else:
                raise 拒(f"狀態時點不明：{x['原文']}")
            行.append({'頭': '狀態', '錨': 錨, '式': ['擁有', x['參']['主'], o, n, u], '出處': 出處})
        else:
            if x['錨'] == '前':
                ref = 序[0]['ID'] if 序 else None
                if x.get('參照動詞'):
                    for e in 序:
                        if re.match('(gave|give|hand|pass|sen)', x['參照動詞']) and e['概念'] == '移轉' or (re.match('(bought|buy)', x['參照動詞']) and e['概念'] == '購買'):
                            ref = e['ID']
                            break
                錨 = ['前', ref]
            else:
                錨 = ['後', 序[-1]['ID']] if 序 else ['末']
            行.append({'頭': '所求', '式': ['餘量', x['主'], x['物'], 錨], '出處': f"#{x['句號']}「{x['原文']}」"})
    for a, b in sorted(邊):
        行.append({'頭': '序', '式': [ID[a], '<', ID[b]], '出處': '（敘述順序或時序字）'})
    return 行

def 卡文字(卡):

    def f(v):
        if isinstance(v, list):
            return '(' + ' '.join((f(z) for z in v)) + ')'
        return str(v)
    out = []
    for r in 卡:
        if r['頭'] == '事件':
            s = f"(事件 {r['ID']} {f(r['式'])})"
        elif r['頭'] == '狀態':
            s = f"(狀態 {f(r['錨'])} {f(r['式'])})"
        elif r['頭'] == '所求':
            s = f"(所求 {f(r['式'])})"
        else:
            s = f"(序 {' '.join(r['式'])})"
        out.append(s + '   ;; ' + r['出處'])
    return out

def 補物(卡):

    def 帳們(人):
        s = set()
        for r in 卡:
            f = r['式']
            if r['頭'] == '狀態' and f[1] == 人 and f[2]:
                s.add(f[2])
            if r['頭'] == '事件' and f[0] == '移轉' and (人 in f[1:3]) and f[3]:
                s.add(f[3])
            if r['頭'] in ('事件',) and f[0] == '購買' and (f[1] == 人) and f[2]:
                s.add(f[2])
        return s
    for r in 卡:
        f = r['式']
        位 = {'狀態': 2, '所求': 2}.get(r['頭'], 3 if f[0] == '移轉' else 2)
        if r['頭'] != '序' and f[位] is None:
            s = 帳們(f[1])
            if len(s) != 1:
                raise 拒(f'量詞片語沒寫物，{f[1]} 的帳不只一本（或沒有），不猜')
            f[位] = s.pop()
    for r in 卡:
        if r['頭'] == '狀態' and r['錨'][0] == '前':
            k = (r['式'][1], r['式'][2])
            碰 = sorted((int(e['ID'][1:]) for e in 卡 if e['頭'] == '事件' and (e['式'][0] == '移轉' and k[0] in e['式'][1:3] and (e['式'][3] == k[1]) or (e['式'][0] == '購買' and (e['式'][1], e['式'][2]) == k))))
            if 碰 and f'e{碰[0]}' == r['錨'][1]:
                r['錨'] = ['起']
    return 卡

def 卡守(卡):
    帳單位 = {}
    out = []

    def 定(主, 物, u):
        k = (主, 物)
        if k not in 帳單位:
            帳單位[k] = u
        u0 = 帳單位[k]
        if 單位表[u][0] != 單位表[u0][0]:
            raise 拒(f'錯單位：{主} 的 {物} 帳是 {u0}（{單位表[u0][0]}），這裡寫 {u}（{單位表[u][0]}）')
        return F(單位表[u][1]) / F(單位表[u0][1])
    for r in 卡:
        r = json.loads(json.dumps(r))
        if r['頭'] == '狀態':
            _, 主, 物, n, u = r['式']
            r['值'] = F(n) * 定(主, 物, u)
        elif r['頭'] == '事件' and r['式'][0] == '移轉':
            _, 給, 收, 物, n, u = r['式']
            r['值'] = F(n) * 定(給, 物, u)
            定(收, 物, u)
        elif r['頭'] == '事件':
            _, 主, 物, n, u = r['式']
            r['值'] = F(n) * 定(主, 物, u)
        out.append(r)
    return out

def 時脈帳(卡):
    事件 = sorted([r for r in 卡 if r['頭'] == '事件'], key=lambda r: int(r['ID'][1:]))
    已亮 = set()
    提交 = []
    進 = True
    while 進:
        進 = False
        for r in 事件:
            規則 = r['式'][0]
            if (規則, r['ID']) in 已亮:
                continue
            已亮.add((規則, r['ID']))
            if 規則 == '移轉':
                _, 給, 收, 物, *_ = r['式']
                提交.append((規則, r['ID'], {(給, 物): -r['值'], (收, 物): r['值']}))
            else:
                _, 主, 物, *_ = r['式']
                提交.append((規則, r['ID'], {(主, 物): r['值']}))
            進 = True
    鏈 = {}
    for 規則, eid, 腿 in 提交:
        for k in 腿:
            鏈.setdefault(k, []).append(eid)
    格名 = []

    def 格(k, 錨):
        n = (k, 錨)
        if n not in 格名:
            格名.append(n)
        return 格名.index(n)
    符號式 = []
    for 規則, eid, 腿 in 提交:
        for k, d in 腿.items():
            i = 鏈[k].index(eid)
            前 = ('起',) if i == 0 else ('後', 鏈[k][i - 1])
            符號式.append((格(k, ('後', eid)), 格(k, 前), d, f"{k[0]}.{k[1]}@後{eid} ＝ {k[0]}.{k[1]}@{('起' if i == 0 else '後' + 鏈[k][i - 1])} {('＋' if d > 0 else '－')} {abs(d)}"))
    已知 = []
    慣例 = []
    for r in 卡:
        if r['頭'] == '狀態':
            _, 主, 物, *_ = r['式']
            k = (主, 物)
            錨 = r['錨']
            if 錨[0] == '起' or (錨[0] == '前' and 鏈.get(k, [None])[0] == 錨[1]):
                a = ('起',)
            elif 錨[0] == '前':
                i = 鏈[k].index(錨[1])
                a = ('後', 鏈[k][i - 1])
            elif 錨[0] == '末':
                a = ('後', 鏈[k][-1]) if 鏈.get(k) else ('起',)
            else:
                a = ('後', 錨[1])
            已知.append((格(k, a), r['值']))
    有值 = {i for i, _ in 已知}
    for k, es in 鏈.items():
        g = 格(k, ('起',))
        if g not in 有值 and (not any((r['頭'] == '狀態' and (r['式'][1], r['式'][2]) == k for r in 卡))):
            首 = next((d for _, eid, 腿 in 提交 for kk, d in 腿.items() if kk == k))
            if 首 > 0:
                已知.append((g, F(0)))
                慣例.append(f'{k[0]}.{k[1]}@起＝0（收方期初沒提到）')
    n = len(格名)
    列 = []
    for 左, 右, c, _ in 符號式:
        row = [F(0)] * n + [F(c)]
        row[左] += 1
        row[右] -= 1
        列.append(row)
    for g, v in 已知:
        row = [F(0)] * n + [F(v)]
        row[g] = F(1)
        列.append(row)
    主元 = 帳體.消去(列, n)
    值 = {}
    for c, r in 主元.items():
        if all((列[r][j] == 0 for j in range(n) if j != c)):
            值[c] = 列[r][n]
    帳 = {f"{k[0]}.{k[1]}@{('起' if a == ('起',) else '後' + a[1])}": str(值[i]) if i in 值 else '符號未定' for i, (k, a) in enumerate(格名)}
    return {'亮': sorted((f'{a}:{b}' for a, b in 已亮)), '提交': [f'{a} {b} ' + '；'.join((f"{k[0]}.{k[1]} {('＋' if d > 0 else '－')}{abs(d)}" for k, d in 腿.items())) for a, b, 腿 in 提交], '符號式': [s[3] for s in 符號式], '慣例': 慣例, '帳': 帳, '_格名': 格名, '_值': 值, '_鏈': 鏈}

def 所求格(卡, 時脈):
    q = next((r for r in 卡 if r['頭'] == '所求'))
    _, 主, 物, 錨 = q['式']
    k = (主, 物)
    es = 時脈['_鏈'].get(k, [])
    if 錨[0] == '前':
        i = es.index(錨[1]) if 錨[1] in es else 0
        a = ('起',) if i == 0 else ('後', es[i - 1])
    else:
        a = ('後', es[-1]) if es else ('起',)
    名 = f"{主}.{物}@{('起' if a == ('起',) else '後' + a[1])}"
    return (名, 時脈['帳'].get(名, '符號未定'))

def 方言卡(卡):
    out = []
    for r in 卡:
        if r['頭'] == '狀態':
            _, 主, 物, *_ = r['式']
            時 = {'起': 'start', '末': 'end'}.get(r['錨'][0]) or ('before ' if r['錨'][0] == '前' else 'after ') + r['錨'][1]
            out.append(f"have({主}, {物}, {r['值']}, {時}).")
    for r in sorted([r for r in 卡 if r['頭'] == '事件'], key=lambda r: int(r['ID'][1:])):
        if r['式'][0] == '移轉':
            _, 給, 收, 物, *_ = r['式']
            out.append(f"give({給}, {收}, {物}, {r['值']}, {r['ID']}).")
        else:
            _, 主, 物, *_ = r['式']
            out.append(f"buy({主}, {物}, {r['值']}, {r['ID']}).")
    q = next((r for r in 卡 if r['頭'] == '所求'))
    _, 主, 物, 錨 = q['式']
    時 = ('before ' if 錨[0] == '前' else 'after ') + 錨[1] if len(錨) > 1 and 錨[1] else 'end'
    out.append(f'ask(have({主}, {物}, ?, {時})).')
    return out

def 事件關係(卡):
    ev = sorted(((r['ID'], r['式'][0], tuple(r['式'][1:-2]), str(r['值'])) for r in 卡 if r['頭'] == '事件'))
    序 = sorted((tuple(r['式']) for r in 卡 if r['頭'] == '序'))
    st = sorted(((r['式'][1], r['式'][2], str(r['值']), json.dumps(r['錨'], ensure_ascii=False)) for r in 卡 if r['頭'] == '狀態'))
    q = [json.dumps(r['式'], ensure_ascii=False) for r in 卡 if r['頭'] == '所求']
    return json.dumps({'事件': ev, '序': 序, '狀態': st, '所求': q}, ensure_ascii=False)

def 跑一題(英文):
    r = {'英文': 英文}
    try:
        標 = 讀題(英文)
        卡 = 補物(編卡(標))
        r['題目卡'] = 卡文字(卡)
        卡 = 卡守(卡)
        時 = 時脈帳(卡)
        r['時脈'] = {k: v for k, v in 時.items() if not k.startswith('_')}
        r['所求格'], r['時脈答'] = 所求格(卡, 時)
        r['方言卡'] = 方言卡(卡)
        a = 帳本積木.答(r['方言卡'])
        r['守恆帳本'] = a.get('value') if a.get('status') == 'ok' else '拒：' + str(a.get('reason'))
        r['答'] = r['守恆帳本']
        r['事件關係'] = 事件關係(卡)
    except 拒 as e:
        r['答'] = '拒：' + str(e)
    return r
題組 = [{'名': 'A 蛋', '原': 'Mia has 10 eggs. Mia gives 3 eggs to Tom. How many eggs does Mia have now?', '換說法': ['Mia has 10 eggs. Tom receives 3 eggs from Mia. How many eggs are left with Mia?', 'At first, Mia had 10 eggs. She handed Tom 3 eggs. How many eggs does Mia have left?'], '倒敘': ['Mia gave 3 eggs to Tom. Before that, Mia had 10 eggs. How many eggs does Mia have now?'], '問前': 'Mia has 10 eggs. Mia gives 3 eggs to Tom. How many eggs did Mia have before she gave them away?', '錯單位': 'Mia has 10 eggs. Mia gives 3 liters of eggs to Tom. How many eggs does Mia have now?', '可換單位': ('Mia has 30 eggs. Mia gives 2 dozen eggs to Tom. How many eggs does Mia have now?', '6')}, {'名': 'B 果汁', '原': 'Ken has 8 liters of juice. Ken gives 3 liters of juice to Amy. How many liters of juice does Ken have now?', '換說法': ['Ken has 8 liters of juice. Amy gets 3 liters of juice from Ken. How much juice does Ken have now?'], '倒敘': ['Ken passed 3 liters of juice to Amy. Before that, Ken had 8 liters of juice. How much juice does Ken have now?'], '問前': 'Ken has 8 liters of juice. Ken gives 3 liters of juice to Amy. How much juice did Ken have at first?', '錯單位': 'Ken has 8 liters of juice. Ken gives 3 kilograms of juice to Amy. How much juice does Ken have now?', '可換單位': ('Ken has 8 liters of juice. Ken gives 3000 milliliters of juice to Amy. How much juice does Ken have now?', '5')}, {'名': 'C 錢', '原': 'Lily has 50 dollars. Lily gives 20 dollars to Sam. How many dollars does Lily have now?', '換說法': ['Lily has 50 dollars. Sam receives 20 dollars from Lily. How many dollars does Lily have left?'], '倒敘': ['Lily sent 20 dollars to Sam. Before that, Lily had 50 dollars. How many dollars does Lily have now?'], '問前': 'Lily has 50 dollars. Lily gives 20 dollars to Sam. How many dollars did Lily have before she gave them?', '錯單位': 'Lily has 50 dollars. Lily gives 20 kilograms to Sam. How many dollars does Lily have now?', '可換單位': ('Lily has 50 dollars. Lily gives 2000 cents to Sam. How many dollars does Lily have now?', '30')}, {'名': 'D 貼紙（問收方）', '原': 'Leo has 4 stickers. Nina has 12 stickers. Nina gives 5 stickers to Leo. How many stickers does Leo have now?', '換說法': ['Leo has 4 stickers. Nina has 12 stickers. Leo gets 5 stickers from Nina. How many stickers does Leo have now?'], '倒敘': ['Nina gave Leo 5 stickers. Before that, Leo had 4 stickers. Before that, Nina had 12 stickers. How many stickers does Leo have now?'], '問前': 'Leo has 4 stickers. Nina has 12 stickers. Nina gives 5 stickers to Leo. How many stickers did Leo have at first?', '錯單位': 'Leo has 4 stickers. Nina gives 5 grams of stickers to Leo. How many stickers does Leo have now?'}, {'名': 'E 彈珠', '原': 'Ben has 25 marbles. Ben gives 9 marbles to Zoe. How many marbles does Ben have now?', '換說法': ['Ben owns 25 marbles. Zoe received 9 marbles from Ben. How many marbles are left with Ben?'], '倒敘': ['Ben gave Zoe 9 marbles. Before that, he had 25 marbles. How many marbles does Ben have now?'], '問前': 'Ben has 25 marbles. Ben gives 9 marbles to Zoe. How many marbles did Ben have in the beginning?', '錯單位': 'Ben has 25 marbles. Ben gives 9 liters of marbles to Zoe. How many marbles does Ben have now?'}]
兩事件 = {'名': 'F 送→買', '原': 'Mia has 10 eggs. Mia gives Leo 3 eggs. Then she buys 2 eggs. How many eggs does Mia have now?', '倒敘': ['Mia has 10 eggs. Before Mia bought 2 eggs, she gave Leo 3 eggs. How many eggs does Mia have now?']}
符號占格 = 'Mia gave 3 eggs to Tom. Now she has 7 eggs. How many eggs did Mia have at first?'
擋下 = ['Mia has 10 eggs. Mia throws 3 eggs at Tom. How many eggs does Mia have now?']

def 主():
    結果 = {'題組': [], '檢查': []}

    def 查(名, ok, 說):
        結果['檢查'].append({'項': 名, '過': bool(ok), '說': 說})
    for g in 題組 + [兩事件]:
        rr = {'名': g['名'], '原': 跑一題(g['原']), '換說法': [跑一題(s) for s in g.get('換說法', [])], '倒敘': [跑一題(s) for s in g.get('倒敘', [])]}
        原 = rr['原']
        for k in ('換說法', '倒敘'):
            for x in rr[k]:
                查(f"{g['名']} {k}同關係同答", x.get('事件關係') == 原.get('事件關係') and x['答'] == 原['答'] and (not str(原['答']).startswith('拒')), f"{x['英文']} → {x['答']}（原 {原['答']}）")
        if '問前' in g:
            rr['問前'] = 跑一題(g['問前'])
            查(f"{g['名']} 問前／問後不同帳格", rr['問前'].get('所求格') != 原.get('所求格') and rr['問前']['答'] != 原['答'], f"前 {rr['問前'].get('所求格')}＝{rr['問前']['答']}；後 {原.get('所求格')}＝{原['答']}")
        if '錯單位' in g:
            rr['錯單位'] = 跑一題(g['錯單位'])
            查(f"{g['名']} 錯單位要擋", str(rr['錯單位']['答']).startswith('拒：錯單位'), rr['錯單位']['答'])
        if '可換單位' in g:
            s, 期 = g['可換單位']
            rr['可換單位'] = 跑一題(s)
            查(f"{g['名']} 可換單位不誤擋", rr['可換單位']['答'] == 期, f"{s} → {rr['可換單位']['答']}（期 {期}）")
        for x in [原] + rr['換說法'] + rr['倒敘'] + [rr.get('問前')] if True else []:
            if x and '所求格' in x and (not str(x['答']).startswith('拒')):
                查(f"{g['名']} 時脈帳＝守恆帳本", x['時脈答'] == x['答'], f"{x['英文'][:40]}… 時脈 {x['時脈答']}／帳本 {x['答']}")
        結果['題組'].append(rr)
    f = 結果['題組'][-1]['倒敘'][0]
    查('F 倒敘排出送→買', any(('(事件 e1 (移轉 mia leo egg 3 個))' in l for l in f.get('題目卡', []))) and any(('(事件 e2 (購買 mia egg 2 個))' in l for l in f.get('題目卡', []))), '\n'.join(f.get('題目卡', [])))
    s = 跑一題(符號占格)
    結果['符號占格'] = s
    查('符號占格：期初未知先留符號、反解出 10', s['答'] == '10' and s.get('時脈答') == '10', f"{s.get('時脈', {}).get('符號式')} → {s['答']}")
    for t in 擋下:
        x = 跑一題(t)
        結果.setdefault('擋下', []).append(x)
        查('沒登記的句型 fail-closed', str(x['答']).startswith('拒：句型沒登記'), x['答'])
    過 = sum((c['過'] for c in 結果['檢查']))
    結果['摘要'] = f"{過}/{len(結果['檢查'])} 過"
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '積木螺旋語_往返實驗.json')
    with open(p, 'w', encoding='utf-8') as fh:
        json.dump(結果, fh, ensure_ascii=False, indent=1, default=str)
    print(結果['摘要'])
    for c in 結果['檢查']:
        if not c['過']:
            print('  ✗', c['項'], '｜', c['說'])
    return 結果
if __name__ == '__main__':
    主()
