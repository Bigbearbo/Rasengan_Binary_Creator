# -*- coding: utf-8 -*-
import collections
import contextlib
import importlib.util
import io
import json
import math
import os
import random
import re
import sys
from fractions import Fraction
這裡 = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.dirname(這裡)
清單檔 = os.path.join(這裡, '學過的詞_英.json')
結果檔 = os.path.join(這裡, '撐住測_英結果.json')
題目檔 = os.path.join(這裡, '撐住測_英題.jsonl')
人物 = [('Tom', 'he', 'him', 'his'), ('Amy', 'she', 'her', 'her'), ('Raj', 'he', 'him', 'his'), ('Lily', 'she', 'her', 'her'), ('Ben', 'he', 'him', 'his'), ('Mia', 'she', 'her', 'her')]
人名 = {p[0] for p in 人物}
代 = {p[0]: p for p in 人物}
sys.path.insert(0, MOD)
from 事實行說話 import 複數
一般物 = ['marble', 'sticker', 'zib', 'book', 'blick', 'wug']
買物 = ['apple', 'pencil', 'zib', 'cookie', 'blick', 'sticker']
錢物 = ['book', 'hat', 'zib', 'toy']
等價對 = [('cookie', 'cake'), ('zop', 'kib'), ('pencil', 'notebook'), ('apple', 'blick')]
裝物 = ['zib', 'apple', 'cookie', 'marble']
容器 = ['box', 'bag', 'jar']
時片 = ['', 'In the morning, ', 'After lunch, ']
數字字 = {2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six'}
詞表物鍵 = {'zib': 'zib（生造）', 'blick': 'blick（生造）', 'wug': 'wug（生造）', 'bus': 'bus/student', 'student': 'bus/student'}
軸種 = {'數': '數字', '人': '人物', '物': '物體', '說': '說法', '態': '說法', '找': '說法', '序': '句序', '時': '句首時間', '被': '被動', 'each': 'each寫法', '問': '問法'}
sys.path.insert(0, MOD)
from 事實行說話 import 說法表, 填, _P, 說, 複
from 事實行說話 import 渲 as _渲共用

def 螺旋(行):
    return '(' + ' '.join((str(x) for x in 行)) + ')'

def 算(行們):
    帳 = collections.defaultdict(Fraction)
    價, 群, 付, 找, 花, 件, 送, 容 = ({}, {}, {}, {}, collections.defaultdict(Fraction), {}, collections.defaultdict(Fraction), {})
    問 = None
    for 行 in sorted((r for r in 行們 if r[0] != '問'), key=lambda r: (r[1], 0 if r[0] in ('單價', '等價', '容量', '群') else 1)):
        種 = 行[0]
        if 種 == '量':
            帳[行[2], 行[3]] = Fraction(行[4])
        elif 種 == '移轉':
            _, t, 給, 收, 物, v = 行
            if 給 != '外':
                帳[給, 物] -= v
            if 收 != '外':
                帳[收, 物] += v
            if 物 == 'dollar' and 收 == '外':
                花[給] += v
            if 物 != 'dollar' and 收 != '外':
                送[給, 物] += v
        elif 種 == '單價':
            價[行[2]] = Fraction(行[3])
        elif 種 == '等價':
            價[行[2]] = 行[3] * 價[行[4]]
        elif 種 == '買':
            件[行[2], 行[3]] = 行[4]
        elif 種 == '付':
            付[行[2]] = Fraction(行[3])
        elif 種 == '找回':
            找[行[2]] = Fraction(行[3])
        elif 種 == '群':
            群[行[2], 行[3]] = 行[4]
        elif 種 == '每份給':
            _, t, 主, 元, 物, m = 行
            k = 群[主, 元]
            帳[主, 物] -= k * m
            送[主, 物] += k * m
        elif 種 == '容量':
            容[行[3]] = 行[4]
    for (主, 物), n in 件.items():
        if n == '?':
            總 = 付[主] - 找[主] if 主 in 找 else 花[主]
            件[主, 物] = 總 / 價[物]
            if 主 not in 找:
                continue
        else:
            帳[主, 物] += n
        花[主] += 件[主, 物] * 價[物]
    問 = next((r for r in 行們 if r[0] == '問'))
    種 = 問[1]
    if 種 == '持有':
        v = 帳[問[2], 問[3]]
    elif 種 == '合計':
        v = sum((val for (主, 物), val in 帳.items() if 物 == 問[2]))
    elif 種 == '花費':
        v = 花[問[2]]
    elif 種 == '找零':
        v = 付[問[2]] - 花[問[2]]
    elif 種 == '件數':
        v = 件[問[2], 問[3]]
    elif 種 == '送出':
        v = 送[問[2], 問[3]]
    elif 種 in ('最少份', '滿份', '餘'):
        T, c = (帳[問[2], 問[3]], 容[問[3]])
        v = {'最少份': math.ceil(T / c), '滿份': T // c, '餘': T % c}[種]
    else:
        return None
    v = Fraction(v)
    return int(v) if v.denominator == 1 else v

def 渲(句們, 問, P, Q, 時=0, 時句=0):
    return _渲共用(句們, 問, P, Q, 時, 時句, 人名=人名, 時片=時片)

def 單價合計(v, P, Q):
    n, p = [(4, 3), (6, 2), (7, 5), (12, 4)][v['數']]
    x = 買物[v['物']]
    態 = v['態']
    行 = [('單價', 0, x, p), ('買', 1, P, x, n), ('問', '花費', P)]
    句, 詞, 可換 = _說買(v, 行[1], 行[0], 態)
    if v['序'] and (not 可換):
        return None
    if v['序']:
        句 = 句[::-1]
    d = ('does', 'did')[態]
    問 = [f'How much {d} {{PN}} spend?', f'How much money {d} {{PN}} spend?', f'How much {d} {{PN}} pay?', f"How much {('do', 'did')[態]} the {複(x)} cost in total?", f'How much {d} {{P}} spend?'][v['問']]
    詞 += ['spend/spends/spent'] if 'spend' in 問 else ['pay/pays/paid'] if 'pay' in 問 else ['in total', 'cost/costs']
    return (行, 句, 問, 詞, x, next((i for i, s in enumerate(句) if 'bought' in s or 'buys' in s)))

def _說買(v, 買行, 價行, 態):
    _, t, P, x, n = 買行
    p = 價行[3]
    內 = 填(說法表['內價'][v['each']], p=p)
    模 = 說法表['買被' if v['被'] else '買'][0][態]
    s買 = 說(模, n=n, x=x, 內=內)
    詞 = ['buy/buys/bought'] + (['（被動 bought by）'] if v['被'] else [])
    if 內:
        return ([s買], 詞 + ['at/for $N each'] + (['cost/costs'] if v['each'] == 5 else []), False)
    return ([s買, 填(說法表['單價'][v['each']][0], x=x, p=p)], 詞 + ['cost/costs', 'each（單價）'], True)

def 找零(v, P, Q):
    n, p, B = [(6, 2, 20), (4, 3, 20), (3, 7, 50), (5, 8, 50)][v['數']]
    x = 買物[v['物']]
    態 = v['態']
    行 = [('單價', 0, x, p), ('買', 1, P, x, n), ('付', 1, P, B), ('問', '找零', P)]
    句, 詞, 可換 = _說買(v, 行[1], 行[0], 態)
    if v['說'] == 3:
        if v['被']:
            return None
        句[0] = 句[0][:-1] + 填(說法表['付併'][態], B=B) + '.'
        詞 += ['bill', 'pay/pays/paid']
    else:
        句 = 句 + [說(說法表['付'][v['說']][態], B=B)]
        詞 += [['bill', 'pay/pays/paid'], ['the cashier', 'bill'], ['pay/pays/paid']][v['說']]
    if v['序']:
        if not 可換:
            return None
        句 = [句[1], 句[0]] + 句[2:]
    d = ('does', 'did')[態]
    問 = [f'How much change {d} {{P}} get?', f'How much change {d} {{PN}} receive?', 'How much change will {P} get?'][v['問']]
    return (行, 句, 問, 詞 + ['change'], x, 0)

def 找零反推(v, P, Q):
    p, B, C = [(2, 20, 6), (3, 20, 5), (5, 50, 10), (4, 30, 2)][v['數']]
    x = 買物[v['物']]
    行 = [('單價', 0, x, p), ('買', 1, P, x, '?'), ('付', 1, P, B), ('找回', 1, P, C), ('問', '件數', P, x)]
    找 = 填(說法表['付找'][v['找']], C=C)
    說法 = v['說']
    if 說法 == 0:
        句 = [填(說法表['單價'][0][0], x=x, p=p), f'{{P}} paid ${B} and {找}.']
    elif 說法 == 1:
        句 = [f'{{P}} bought {複(x)} for ${p} each.', f'{{P}} paid ${B} and {找}.']
    else:
        句 = [f'{{P}} paid ${B} for some {複(x)} and {找}.', 填(說法表['單價'][0][0], x=x, p=p)]
    if v['序']:
        句 = 句[::-1]
    問 = [f'How many {複(x)} did {{P}} buy?', f'How many {複(x)} did {{PN}} buy?'][v['問']]
    詞 = ['pay/pays/paid', 'in change / back', 'buy/buys/bought', 'cost/costs' if 說法 != 1 else 'at/for $N each', 'each（單價）']
    if 'received' in 找:
        詞.append('receive/received')
    return (行, 句, 問, 詞, x, next((i for i, s in enumerate(句) if 'paid' in s)))

def 花費反推(v, P, Q):
    p, S = [(3, 12), (2, 14), (5, 35), (4, 36)][v['數']]
    x = 買物[v['物']]
    行 = [('單價', 0, x, p), ('移轉', 1, P, '外', 'dollar', S), ('買', 1, P, x, '?'), ('問', '件數', P, x)]
    態 = 1 - v['態']
    句 = [填(說法表['單價'][0][0], x=x, p=p), 說(說法表['花買'][0][態], S=S, x=x)]
    if v['序']:
        句 = 句[::-1]
    d = ('does', 'did')[態]
    問 = [f'How many {複(x)} {d} {{P}} buy?', f'How many {複(x)} {d} {{PN}} buy?', f'How many {複(x)} can {{P}} buy?'][v['問']]
    return (行, 句, 問, ['spend/spends/spent', 'cost/costs', 'each（單價）', 'buy/buys/bought'], x, 句.index(next((s for s in 句 if 'sp' in s))))

def 等價價(v, P, Q, 問找=False):
    a, b, p, k, B = [(4, 2, 2, 3, 50), (5, 2, 2, 3, 30), (3, 1, 3, 4, 30), (2, 3, 5, 2, 50)][v['數']]
    x, y = 等價對[v['物']]
    行 = [('單價', 0, x, p), ('等價', 0, y, k, x), ('買', 1, P, x, a), ('買', 1, P, y, b)]
    k字 = str(k) if v['each'] != 1 else 數字字[k]
    Y冠 = 'a' if v['each'] != 2 else 'each'
    態 = 1 - v['態']
    買 = [f'{{P}} buys {a} {複(x)} and {b} {複(y, b)}.', f'{{P}} bought {a} {複(x)} and {b} {複(y, b)}.'][態]
    等 = 填(說法表['等價'][0], Y冠=Y冠, y=y, k=k字, x=x)
    if v['說'] == 0:
        價 = [填(說法表['單價'][0][0], x=x, p=p)[:-1] + ' and ' + 等]
    else:
        價 = [填(說法表['單價'][0][0], x=x, p=p), 等[0].upper() + 等[1:]]
    句 = 價 + [買] if v['序'] else [買] + 價
    d = ('does', 'did')[態]
    if 問找:
        行 += [('付', 1, P, B), ('問', '找零', P)]
        句 = 句 + [說(說法表['付'][v['問'] % 2][1], B=B)]
        問 = [f'How much change {d} {{P}} get?', 'How much change will {P} get?'][v['問'] // 2 % 2]
        return (行, 句, 問, ['costs the same as', 'each（單價）', 'buy/buys/bought', 'change', 'bill'], x, 0)
    行 += [('問', '花費', P)]
    問 = [f'How much {d} {{P}} spend?', f'How much money {d} {{PN}} spend?', f'How much {d} {{PN}} spend in total?'][v['問']]
    return (行, 句, 問, ['costs the same as', 'each（單價）', 'buy/buys/bought', 'spend/spends/spent'], x, 0)

def 花錢剩(v, P, Q):
    M, s = [(50, 12), (40, 15), (25, 8), (100, 35)][v['數']]
    th = 錢物[v['物']]
    態 = 1 - v['態']
    if v['說'] == 3 and (not v['被']):
        行 = [('量', 0, P, 'dollar', M), ('移轉', 1, P, '外', 'dollar', s - 3), ('移轉', 2, P, '外', 'dollar', 3), ('問', '持有', P, 'dollar')]
    else:
        行 = [('量', 0, P, 'dollar', M), ('移轉', 1, P, '外', 'dollar', s), ('問', '持有', P, 'dollar')]
    起 = 說(說法表['量錢'][0][態], n=M)
    if v['被']:
        事 = 填(說法表['花被'][0][1], n=s, th=th)
        詞 = ['spend/spends/spent', '（被動 was spent）']
    else:
        事 = 說(說法表['花'][v['說']][態], n=s, th=th, a=s - 3, b=3)
        詞 = [['spend/spends/spent'], ['buy/buys/bought'], ['spend/spends/spent'], ['spend/spends/spent']][v['說']]
    問 = ['How much money does {P} have left?', 'How much money does {PN} have now?', 'How much money is left?'][v['問']]
    return (行, [起, 事], 問, 詞 + ['have/has/had', 'left（剩）' if 'left' in 問 else 'now'], th, 1)

def 移轉(v, P, Q):
    a, n, c = [(17, 5, 6), (23, 8, 4), (30, 12, 9), (14, 6, 11)][v['數']]
    x = 一般物[v['物']]
    態 = 1 - v['態']
    問種 = [('持有', P), ('持有', Q), ('持有', P), ('合計',)][v['問']]
    行 = [('量', 0, P, x, a), ('量', 0, Q, x, c), ('移轉', 1, P, Q, x, n), ('問',) + 問種[:1] + 問種[1:] + (x,)]
    if v['被']:
        事 = 說(說法表['給被'][0][態], n=n, x=x)
        詞 = ['were given … by（被動）']
    else:
        事 = 說(說法表['給'][v['說'] % 2][態], n=n, x=x)
        詞 = [['give/gives/gave … to'], ['give 人 N（雙賓）']][v['說'] % 2]
    問 = ['How many {xs} does {PN} have now?', 'How many {xs} does {Q} have now?', 'How many {xs} does {PN} have left?', 'How many {xs} do they have in total?'][v['問']].replace('{xs}', 複(x))
    if v['說'] == 2:
        起 = [說(說法表['量合'][0][0], n=a, c=c, x=x)]
    else:
        起 = [說(說法表['量'][0][0], n=a, x=x), f'{{Q}} has {c} {複(x)}.']
        if v['序']:
            起 = 起[::-1]
    詞 += ['have/has/had'] + (['now'] if 'now' in 問 else ['left（剩）'] if 'left' in 問 else ['in total'])
    return (行, 起 + [事], 問, 詞, x, len(起))

def 得到(v, P, Q):
    a, n, c = [(17, 5, 9), (23, 8, 10), (30, 12, 15), (14, 6, 11)][v['數']]
    x = 一般物[v['物']]
    態 = 1 - v['態']
    問Q = v['問'] == 2
    行 = [('量', 0, P, x, a)] + ([('量', 0, Q, x, c)] if 問Q else []) + [('移轉', 1, Q, P, x, n), ('問', '持有', Q if 問Q else P, x)]
    if v['被']:
        事 = 說(說法表['得被'][0][態], n=n, x=x)
        詞 = ['was given … by（被動）']
    else:
        事 = 說(說法表['得'][v['說']][態], n=n, x=x)
        詞 = [['get/gets/got … from', 'more'], ['receive/received'], ['get/gets/got … from'], ['give 人 N（雙賓）']][v['說']]
    起 = [說(說法表['量'][0][0], n=a, x=x)]
    問 = ['How many {xs} does {P} have now?', 'How many {xs} does {PN} have?', 'How many {xs} does {Q} have now?'][v['問']]
    if 問Q:
        事 = 事.replace('{P}', '{PN}', 1)
        起 = 起 + [f'{{Q}} has {c} {複(x)}.']
        if v['序']:
            起 = 起[::-1]
    elif v['序']:
        return None
    return (行, 起 + [事], 問.replace('{xs}', 複(x)), 詞 + ['have/has/had'] + (['now'] if 'now' in 問 else []), x, len(起))

def 分配(v, P, Q):
    k, m = [(5, 4), (3, 6), (4, 7), (6, 3)][v['數']]
    x = 一般物[v['物']]
    態 = 1 - v['態']
    e = v['each']
    元 = 'child' if e == 3 else 'friend'
    行 = [('群', 0, P, 元, k), ('每份給', 1, P, 元, x, m), ('問', '送出', P, x)]
    給 = 說(說法表['每份給'][e][態], m=m, x=x, k=k)
    if e == 5:
        句 = [給]
    else:
        句 = [說(說法表['群'][1 if e == 3 else 0], k=k), 給]
    d = ('does', 'did')[態]
    問 = [f'How many {複(x)} {d} {{P}} give away?', f'How many {複(x)} {d} {{P}} give in total?', f'How many {複(x)} {d} {{PN}} give away in total?'][v['問']]
    return (行, 句, 問, ['each（每元素分配）', 'give away' if 'away' in 問 else 'in total'], x, len(句) - 1)

def 分配剩(v, P, Q):
    k, m, a = [(5, 4, 30), (3, 6, 25), (4, 7, 40), (6, 3, 20)][v['數']]
    x = 一般物[v['物']]
    態 = 1 - v['態']
    行 = [('量', 0, P, x, a), ('群', 0, P, 'friend', k), ('每份給', 1, P, 'friend', x, m), ('問', '持有', P, x)]
    if v['each'] == 0:
        句 = [f'{{P}} has {a} {複(x)} and {k} friends.', 說(說法表['每份給'][0][態], m=m, x=x)]
    elif v['each'] == 1:
        句 = [說(說法表['量'][0][0], n=a, x=x), 說(說法表['群'][0], k=k), 說(說法表['每份給'][0][態], m=m, x=x)]
    else:
        句 = [說(說法表['量'][0][0], n=a, x=x), 說(說法表['每份給'][5][態], m=m, x=x, k=k)]
    問 = [f'How many {複(x)} does {{P}} have left?', f'How many {複(x)} does {{PN}} have now?'][v['問']]
    return (行, 句, 問, ['each（每元素分配）', 'have/has/had', 'left（剩）' if 'left' in 問 else 'now'], x, len(句) - 1)

def 整除(v, P, Q, 型):
    T, c = [(75, 20), (40, 6), (50, 8), (100, 12)][v['數']]
    人 = v['說'] != 3
    if 人:
        x, cn = (裝物[v['物']], 容器[v['each'] % 3])
        主 = P
        句 = [說(說法表['量'][0][0], n=T, x=x), 填(說法表['容量'][v['說']], cn=cn, c=c, xs=複(x))]
    else:
        x, cn, 主 = ('student', 'bus', '外')
        句 = [f'There are {T} students.', f'Each bus holds {c} students.']
    行 = [('量', 0, 主, x, T), ('容量', 0, cn, x, c), ('問', {'進': '最少份', '商': '滿份', '餘': '餘'}[型], 主, x)]
    if v['序']:
        句 = 句[::-1]
    cns, xs, q = (複(cn), 複(x), v['問'])
    if 型 == '進':
        問 = ([f'What is the least number of {cns} {{P}} needs?', f'How many {cns} does {{P}} need?', f'How many {cns} does {{PN}} need to pack all the {xs}?'] if 人 else [f'What is the least number of {cns} needed?', f'How many {cns} are needed?', f'How many {cns} are needed to carry all the {xs}?'])[q]
        詞 = ['least number'] if 'least' in 問 else ['need/needs']
    elif 型 == '商':
        問 = ([f'How many {cns} can {{P}} fill?', f'How many full {cns} can {{PN}} fill?'] if 人 else [f'How many {cns} can they fill?', f'How many full {cns} can they fill?'])[q % 2]
        詞 = ['fill/full']
    else:
        問 = [f'How many {xs} are left over?', f'How many {xs} will be left over?'][q % 2]
        詞 = ['left over']
    return (行, 句, 問, 詞 + ['hold/holds/can hold'] + (['have/has/had'] if 人 else []), x, 0, cn if cn == 'box' else None)

def 拒_付款不足(v, P, Q):
    n, p, B = [(12, 2, 20), (5, 7, 30), (9, 6, 50), (4, 8, 20)][v['數']]
    x = 買物[v['物']]
    行 = [('單價', 0, x, p), ('買', 1, P, x, n), ('付', 1, P, B), ('問', '找零', P)]
    句 = [f'{{P}} buys {n} {複(x)} at ${p} each.'] if v['說'] == 0 else [填(說法表['單價'][0][0], x=x, p=p), f'{{P}} buys {n} {複(x)}.']
    return (行, 句 + [說(說法表['付'][0][0], B=B)], 'How much change does {P} get?', ['change', 'bill', 'pay/pays/paid'], x, 0, None, '付款不足')

def 拒_少數(v, P, Q):
    n, p, B = [(4, 3, 20), (6, 2, 20), (3, 7, 50), (5, 8, 50)][v['數']]
    x = 買物[v['物']]
    s = v['說']
    if s == 0:
        return ([('單價', 0, x, None), ('買', 1, P, x, n), ('問', '花費', P)], [f'{{P}} buys {n} {複(x)}.'], 'How much does {PN} spend?', ['buy/buys/bought'], x, 0, None, '少一個數（沒單價）')
    if s == 1:
        return ([('單價', 0, x, p), ('買', 1, P, x, n), ('付', 1, P, None), ('問', '找零', P)], [填(說法表['單價'][0][0], x=x, p=p), f'{{P}} buys {n} {複(x)}.'], 'How much change does {P} get?', ['change'], x, 1, None, '少一個數（沒付款）')
    if s == 2:
        return ([('單價', 0, x, p), ('買', 1, P, x, '?'), ('付', 1, P, B), ('找回', 1, P, None), ('問', '件數', P, x)], [填(說法表['單價'][0][0], x=x, p=p), 說(說法表['付'][0][0], B=B)], f'How many {複(x)} did {{P}} buy?', ['bill'], x, 1, None, '少一個數（付鈔沒找零）')
    if s == 3:
        x2 = 裝物[v['物'] % len(裝物)]
        return ([('量', 0, P, x2, None), ('容量', 0, 'box', x2, n + 3), ('問', '最少份', P, x2)], [f'{{P}} packs {複(x2)} into boxes.', f'Each box holds {n + 3} {複(x2)}.'], 'How many boxes does {P} need?', ['hold/holds/can hold', 'need/needs'], x2, 1, None, '少一個數（整除沒總數）')
    x2 = 一般物[v['物'] % len(一般物)]
    return ([('量', 0, P, x2, None), ('移轉', 1, P, Q, x2, n), ('問', '持有', P, x2)], [說(說法表['給'][0][1], n=n, x=x2)], f'How many {複(x2)} does {{P}} have now?', ['give/gives/gave … to'], x2, 0, None, '少一個數（給出方起始沒說）')

def 拒_some(v, P, Q):
    a, n, p = [(17, 5, 3), (23, 8, 2), (30, 12, 5), (14, 6, 4)][v['數']]
    s = v['說']
    x, bx = (一般物[v['物']], 買物[v['物']])
    if s == 0:
        return ([('單價', 0, bx, p), ('買', 1, P, bx, None), ('問', '花費', P)], [f'{{P}} buys some {複(bx)}.', 填(說法表['單價'][0][0], x=bx, p=p)], 'How much does {PN} spend?', ['buy/buys/bought'], bx, 0, None, 'some（買的數沒說）')
    if s == 1:
        return ([('量', 0, P, 'dollar', a + 30), ('移轉', 1, P, '外', 'dollar', None), ('問', '持有', P, 'dollar')], [說(說法表['量錢'][0][1], n=a + 30), '{P} spent some money on a book.'], 'How much money does {P} have left?', ['spend/spends/spent'], 'book', 1, None, 'some（花的錢沒說）')
    if s == 2:
        return ([('量', 0, P, x, a), ('移轉', 1, P, Q, x, None), ('問', '持有', P, x)], [說(說法表['量'][0][0], n=a, x=x), f'{{P}} gave some {複(x)} to {{Q}}.'], f'How many {複(x)} does {{PN}} have now?', ['give/gives/gave … to'], x, 1, None, 'some（給的數沒說）')
    if s == 3:
        return ([('量', 0, P, x, a), ('移轉', 1, Q, P, x, None), ('問', '持有', P, x)], [說(說法表['量'][0][0], n=a, x=x), f'{{P}} got some more {複(x)} from {{Q}}.'], f'How many {複(x)} does {{PN}} have now?', ['get/gets/got … from', 'more'], x, 1, None, 'some（得到的數沒說）')
    return ([('量', 0, P, x, a + 10), ('群', 0, P, 'friend', None), ('每份給', 1, P, 'friend', x, n % 4 + 2), ('問', '持有', P, x)], [說(說法表['量'][0][0], n=a + 10, x=x), f'{{P}} gave {n % 4 + 2} {複(x)} to each of {{Pp}} friends.'], f'How many {複(x)} does {{PN}} have now?', ['each（每元素分配）'], x, 1, None, 'each of his friends（人數沒說）')
規格 = [('單價合計', '單價合計', 單價合計, {'數': 4, '人': 6, '物': 6, '態': 2, 'each': 6, '序': 2, '時': 3, '被': 2, '問': 5}, False), ('找零', '找零', 找零, {'數': 4, '人': 6, '物': 6, '態': 2, '說': 4, 'each': 6, '序': 2, '時': 3, '被': 2, '問': 3}, False), ('找零反推件數', '找零反推件數', 找零反推, {'數': 4, '人': 6, '物': 6, '說': 3, '找': 3, '序': 2, '時': 3, '問': 2}, False), ('花費反推件數', '花費反推件數', 花費反推, {'數': 4, '人': 6, '物': 6, '態': 2, '序': 2, '時': 3, '問': 3}, False), ('等價價（花費）', '等價價', 等價價, {'數': 4, '人': 6, '物': 4, '態': 2, '說': 2, 'each': 3, '序': 2, '時': 3, '問': 3}, False), ('等價價（找零）', '等價價', lambda v, P, Q: 等價價(v, P, Q, True), {'數': 4, '人': 6, '物': 4, '態': 2, '說': 2, 'each': 3, '序': 2, '時': 3, '問': 4}, False), ('花錢剩', '花錢剩', 花錢剩, {'數': 4, '人': 6, '物': 4, '態': 2, '說': 4, '時': 3, '被': 2, '問': 3}, False), ('所有權移轉', '所有權移轉', 移轉, {'數': 4, '人': 6, '物': 6, '態': 2, '說': 3, '序': 2, '時': 3, '被': 2, '問': 4}, False), ('得到', '得到', 得到, {'數': 4, '人': 6, '物': 6, '態': 2, '說': 4, '序': 2, '時': 3, '被': 2, '問': 3}, False), ('每元素分配（送出總數）', '每元素分配', 分配, {'數': 4, '人': 6, '物': 6, '態': 2, 'each': 6, '時': 3, '問': 3}, False), ('每元素分配（剩下）', '每元素分配', 分配剩, {'數': 4, '人': 6, '物': 6, '態': 2, 'each': 3, '時': 3, '問': 2}, False), ('整除（最少幾份）', '整除', lambda v, P, Q: 整除(v, P, Q, '進'), {'數': 4, '人': 6, '物': 4, '說': 4, 'each': 3, '序': 2, '時': 3, '問': 3}, False), ('整除（裝滿幾份）', '整除', lambda v, P, Q: 整除(v, P, Q, '商'), {'數': 4, '人': 6, '物': 4, '說': 4, 'each': 3, '序': 2, '時': 3, '問': 2}, False), ('整除（剩幾個）', '整除', lambda v, P, Q: 整除(v, P, Q, '餘'), {'數': 4, '人': 6, '物': 4, '說': 4, 'each': 3, '序': 2, '時': 3, '問': 2}, False), ('該拒：付款不足', '該拒', 拒_付款不足, {'數': 4, '人': 6, '物': 6, '說': 2, '時': 3}, True), ('該拒：少一個數', '該拒', 拒_少數, {'數': 4, '人': 6, '物': 6, '說': 5, '時': 3}, True), ('該拒：some／沒說人數', '該拒', 拒_some, {'數': 4, '人': 6, '物': 6, '說': 5, '時': 3}, True)]
組合數 = 10

def 安全算(行們):
    try:
        v = 算(行們)
    except (KeyError, TypeError, ZeroDivisionError, StopIteration):
        return None
    if v is None or v < 0:
        return None
    return v

def 做題(名, 概, f, v, 該拒):
    P = 人物[v['人']]
    Q = 人物[(v['人'] + 1) % len(人物)]
    d = f(v, P[0], Q[0])
    if d is None:
        return None
    行, 句, 問, 詞, 物, 時句 = d[:6]
    容 = d[6] if len(d) > 6 else None
    拒型 = d[7] if len(d) > 7 else None
    文 = 渲(句, 問, P, Q, v.get('時', 0), 時句)
    答 = 安全算(行)
    if not 該拒 and 答 is None:
        raise ValueError(f'事件模型算不出：{名} {v} {行}')
    if 該拒 and 答 is not None:
        raise ValueError(f'該拒題的事件模型卻算得出：{名} {v} {行} → {答}')
    詞 = list(dict.fromkeys(詞 + (['In the morning,（句首時間）'] if v.get('時') else [])))
    物們 = [詞表物鍵.get(物, 物)] + ([容] if 容 else [])
    return {'規格': 名, '概念': 概, '該拒': 該拒, '拒型': 拒型, '題目': 文, '標答': 答, '事實行': [螺旋(r) for r in 行], '_行': 行, '詞': 詞, '人物': [P[0]] + ([Q[0]] if Q[0] in 文 else []), '物體': 物們, '變化': dict(v)}

def 產題(序, 名, 概, f, 軸, 該拒):
    基 = {k: 0 for k in 軸}
    選們 = [('基準', dict(基))]
    for k, m in 軸.items():
        for i in range(1, min(m, 4)):
            s = dict(基)
            s[k] = i
            選們.append((f'換{軸種[k]}', s))
    rng = random.Random(1217 + 序)
    鍵們 = [k for k, m in 軸.items() if m > 1]
    for _ in range(組合數 if not 該拒 else 3):
        ks = rng.sample(鍵們, rng.choice([2, 3]))
        s = dict(基)
        for k in ks:
            s[k] = rng.randrange(1, 軸[k])
        選們.append(('組合（' + '＋'.join((軸種[k] for k in ks)) + '）', s))
    題, 見 = ([], set())
    for 種, s in 選們:
        t = 做題(名, 概, f, s, 該拒)
        if t is None or t['題目'] in 見:
            continue
        見.add(t['題目'])
        t['變化種類'] = 種
        題.append(t)
    return 題

def 全部題():
    全 = []
    for 序, (名, 概, f, 軸, 該拒) in enumerate(規格):
        全 += 產題(序, 名, 概, f, 軸, 該拒)
    return 全

def 可說空間():
    return {名: math.prod(軸.values()) for 名, _, _, 軸, _ in 規格}

def _單(w):
    w = w.lower().strip().strip('"')
    for 單, 多 in 複數.items():
        if w == 多:
            return 單
    if w in ('dollars', '$'):
        return 'dollar'
    return w[:-1] if w.endswith('s') and w[:-1] in 複數 else w

def 讀表行(表):
    名, 值表 = ({'外': '外'}, {})
    for m in re.finditer('(?m)^名 (\\S+) = ([^;\\n]+?)\\s*(?:;|$)', 表):
        名[m.group(1)] = _單(m.group(2))
    for m in re.finditer('(?m)^量 (\\S+) = (-?[\\d./]+)\\s*$', 表):
        值表[m.group(1)] = Fraction(m.group(2))
    分 = 100 if 值表.get('換') == 100 else 1

    def 值(s, 物):
        s = s.strip()
        mm = re.match('^\\S+?=(-?[\\d./]+)$', s)
        if mm:
            s = mm.group(1)
        try:
            v = Fraction(s)
        except ValueError:
            v = 值表.get(s)
        if v is not None and 物 == 'dollar' and (分 != 1):
            v = v / 分
        return v
    行們 = []
    for m in re.finditer('(?m)^t(\\d+)(?:\\.\\d+)? 量\\(([^,]+), ([^,]+), ([^)]+)\\)', 表):
        物 = 名.get(m.group(3).strip(), m.group(3).strip())
        行們.append(('量', int(m.group(1)), 名.get(m.group(2).strip(), m.group(2).strip().lower()), 物, 值(m.group(4), 物)))
    for m in re.finditer('(?m)^t(\\d+)(?:\\.\\d+)? (?:移轉|移動)\\(([^,]+?) -> ([^,]+), ([^,]+), ([^)]+)\\)', 表):
        物 = 名.get(m.group(4).strip(), m.group(4).strip())
        端 = lambda s: 名.get(s.strip().split('.')[0], s.strip().split('.')[0].lower())
        行們.append(('移轉', int(m.group(1)), 端(m.group(2)), 端(m.group(3)), 物, 值(m.group(5), 物)))
    數們 = set()
    for s in re.findall('(?<![\\w.])-?\\d+(?:\\.\\d+)?', 表):
        v = Fraction(s)
        數們 |= {v, v / 100}
    return (行們, 數們)

def _物同(讀, 原):
    if 讀 == 原:
        return '同'
    if 讀.endswith('y') and 原.endswith('ie') and (讀[:-1] == 原[:-2]):
        return '拼法'
    return '異'

def _誰同(讀, 原):
    return 讀 == 原 or (原 == '外' and 讀 == '全體')

def _期望核心(行們):
    出 = []
    for r in 行們:
        if r[0] == '量' and r[4] is not None:
            出.append(('量', r[1], r[2].lower(), r[3], Fraction(r[4])))
        elif r[0] in ('移轉', '移動') and r[5] is not None:
            出.append(('移轉', r[1], r[2].lower(), r[3].lower(), r[4], Fraction(r[5])))
        elif r[0] == '買' and r[4] not in ('?', None):
            出.append(('移轉', r[1], '外', r[2].lower(), r[3], Fraction(r[4])))
    return 出

def _包數(行們):
    出 = []
    for r in 行們:
        if r[0] in ('單價', '付', '找回', '容量') and r[-1] is not None:
            出.append((r[0], Fraction(r[-1])))
        elif r[0] == '等價':
            出.append(('等價', Fraction(r[3])))
        elif r[0] == '群':
            出.append(('群', Fraction(r[4])))
        elif r[0] == '每份給':
            出.append(('每份給', Fraction(r[5])))
    return 出

def 比對(原行, 表):
    讀行, 數們 = 讀表行(表 or '')
    差 = []
    拼 = {}
    for r in 讀行:
        物 = r[-2]
        for e in _期望核心(原行):
            if _物同(物, e[-2]) == '拼法':
                拼[物] = e[-2]
    if 拼:
        差.append('軟·物拼法 ' + '、'.join((f'{k}←{v}' for k, v in 拼.items())))
        讀行 = [r[:-2] + (拼.get(r[-2], r[-2]), r[-1]) for r in 讀行]
    for e in _期望核心(原行):
        同種 = [r for r in 讀行 if r[0] == e[0]]
        if e[0] == '量':
            候 = [r for r in 同種 if _誰同(r[2], e[2]) and r[3] == e[3]]
            if not 候:
                差.append(f'缺行 {螺旋(e)}（讀者 量：{[螺旋(r) for r in 同種][:3]}）')
                continue
            r = 候[0]
            if r[4] != e[4]:
                差.append(f'數 {螺旋(e)} 讀成 {r[4]}')
            if (r[1] == 0) != (e[1] == 0):
                差.append(f'時 {螺旋(e)} 讀成 t{r[1]}')
        else:
            候 = [r for r in 同種 if r[4] == e[4] and (r[2], r[3]) == (e[2], e[3])]
            if not 候:
                反 = [r for r in 同種 if r[4] == e[4] and (r[2], r[3]) == (e[3], e[2]) and (r[5] in (e[5], None))]
                錯人 = sorted([r for r in 同種 if r[4] == e[4]], key=lambda r: (r[5] != e[5], r[1] != e[1]))
                無帳 = {r[2].lower() for r in 原行 if r[0] == '量'}
                外端 = [r for r in 錯人 if all((讀 == 原 or (讀 == '外' and 原 not in 無帳) for 讀, 原 in ((r[2], e[2]), (r[3], e[3]))))]
                if 反:
                    差.append(f'誰（方向反）{螺旋(e)} 讀成 {螺旋(反[0])}')
                elif 外端:
                    差.append(f'誰·無帳端寫外 {螺旋(e)} 讀成 {螺旋(外端[0])}')
                elif 錯人:
                    差.append(f'誰 {螺旋(e)} 讀成 {螺旋(錯人[0])}')
                else:
                    物錯 = [r for r in 同種 if (r[2], r[3]) == (e[2], e[3])]
                    差.append(f'物 {螺旋(e)} 讀成 {螺旋(物錯[0])}' if 物錯 else f'缺行 {螺旋(e)}')
                continue
            r = sorted(候, key=lambda r: r[5] != e[5])[0]
            if r[5] is not None and r[5] != e[5]:
                差.append(f'數 {螺旋(e)} 讀成 {r[5]}')
            if r[1] == 0:
                差.append(f'時 {螺旋(e)} 讀成 t0（事件該在起始之後）')
    for 種, v in _包數(原行):
        if v not in 數們:
            差.append(f'數沒進表 {種} {v}')
    原物 = {r[3] for r in 原行 if r[0] in ('量', '單價', '買', '等價', '平分')} | {r[4] for r in 原行 if r[0] in ('移轉', '移動', '每份給')} | {r[2] for r in 原行 if r[0] == '單價'} | {r[4] for r in 原行 if r[0] == '等價'} | {r[3] for r in 原行 if r[0] == '群'} | {r[2] for r in 原行 if r[0] == '容量'} | {'dollar', 'friend', 'child'}
    for r in 讀行:
        if r[-1] is not None and r[-2] not in 原物:
            差.append(f'多出行 {螺旋(r)}（物 {r[-2]} 不在事件模型裡）')
    return 差

def _接讀者():
    sys.path.insert(0, MOD)
    os.chdir(MOD)
    os.environ.update({'結果沿用': '0', '引擎後備秒': '0', '指揮前置量測': '1'})
    import 指揮前置 as 指
    s = importlib.util.spec_from_file_location('跑檔', os.path.join(MOD, '工具', '跑檔.py'))
    跑 = importlib.util.module_from_spec(s)
    s.loader.exec_module(跑)
    return (指, 跑)

def 問讀者(指, 文):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            return 指.事實表答(文)
        except Exception as e:
            return {'判': '拒', '答': None, '因': f'【例外】{type(e).__name__}: {e}'[:200], '表': '', '類': '例外', '來源': ''}

def 判(t, 事, 跑):
    if t['該拒']:
        return '正確拒答' if 事['判'] != '答' else '錯'
    if 事['判'] == '答':
        if not 跑._同(事['答'], t['標答']):
            return '錯'
        return '對' if not [d for d in t['事實差'] if not d.startswith('軟·')] else '對·事實不一致'
    return '拒'
結果種 = ('對', '對·事實不一致', '拒', '錯', '正確拒答')

def 跑():
    指, 跑檔 = _接讀者()
    清 = json.load(open(清單檔, encoding='utf-8'))
    全 = 全部題()
    for t in 全:
        事 = 問讀者(指, t['題目'])
        t['事實表答'] = None if 事['答'] is None else str(事['答'])
        t['拒因'] = 事.get('因') or ''
        t['來源'] = 事.get('來源') or ''
        t['讀者表'] = 事.get('表') or ''
        t['事實差'] = 比對(t['_行'], t['讀者表']) if 事['判'] == '答' else []
        t['結果'] = 判(t, 事, 跑檔)
    with open(題目檔, 'w', encoding='utf-8', newline='') as f:
        for t in 全:
            f.write(json.dumps({k: v for k, v in t.items() if k != '_行'}, ensure_ascii=False, default=str) + '\n')
    計0 = lambda: dict({k: 0 for k in 結果種}, 題數=0)
    概念表, 種表, 拒型表 = (collections.OrderedDict(), collections.OrderedDict(), collections.OrderedDict())
    for t in 全:
        for 表, 鍵 in ((概念表, t['概念']), (種表, '組合' if t['變化種類'].startswith('組合') else t['變化種類'])):
            d = 表.setdefault(鍵, 計0())
            d[t['結果']] += 1
            d['題數'] += 1
        if t['該拒']:
            d = 拒型表.setdefault(t['拒型'], 計0())
            d[t['結果']] += 1
            d['題數'] += 1
    詞表 = collections.OrderedDict()
    for w in 清['詞']:
        詞, 類 = (w['詞'], w['類別'])
        鍵 = '人物' if 類 == '人物' else '物體' if 類 == '物體' else '詞'
        題們 = [t for t in 全 if 詞 in t[鍵] and (not t['該拒'])]
        計 = collections.Counter((t['結果'] for t in 題們))
        第一 = next((t for t in 題們 if t['結果'] != '對'), None)
        詞表[詞] = {'類別': 類, '概念': w['概念'], '撐住': f"{計['對']}/{len(題們)}", '計': dict(計), '第一個沒撐住': {'題目': 第一['題目'], '標答': 第一['標答'], '結果': 第一['結果'], '事實表答': 第一['事實表答'], '拒因': 第一['拒因'][:160], '事實差': 第一['事實差'][:3], '變化種類': 第一['變化種類']} if 第一 else None}
    錯們 = [{k: t[k] for k in ('規格', '變化種類', '題目', '標答', '事實表答', '來源', '拒因', '事實行', '讀者表')} for t in 全 if t['結果'] == '錯']
    差們 = [{k: t[k] for k in ('規格', '變化種類', '題目', '標答', '事實行', '事實差', '讀者表')} for t in 全 if t['結果'] == '對·事實不一致']
    差格 = collections.Counter((d.split(' ', 1)[0] for t in 全 for d in t['事實差']))
    總 = collections.Counter((t['結果'] for t in 全))
    結果 = {'題數': len(全), '可說空間（上限）': 可說空間(), '總計': dict(總), '概念': 概念表, '變化種類': 種表, '該拒分型': 拒型表, '事實差（按格）': dict(差格), '詞': 詞表, '錯': 錯們, '對·事實不一致': 差們}
    with open(結果檔, 'w', encoding='utf-8', newline='') as f:
        json.dump(結果, f, ensure_ascii=False, indent=1, default=str)
    return 結果

def 印(r):
    總 = r['總計']
    print(f"== 英文撐住測（說話器）共 {r['題數']} 題｜可說空間上限 {sum(r['可說空間（上限）'].values())}")
    print('   ' + '／'.join((f'{k} {總.get(k, 0)}' for k in 結果種)))
    for 標, 表 in (('分概念', r['概念']), ('分變化種類', r['變化種類']), ('該拒分型', r['該拒分型'])):
        print(f'-- {標}')
        for k, d in 表.items():
            print(f"  {k}：{d['題數']} 題｜" + ' '.join((f'{kk} {d[kk]}' for kk in 結果種 if d[kk])))
    print(f"-- 事實差（按格）：{r['事實差（按格）']}")
    print('-- 詞')
    for 詞, d in r['詞'].items():
        行 = f"  [{d['類別']}] {詞}：撐住 {d['撐住']} {d['計']}"
        if d['第一個沒撐住']:
            f = d['第一個沒撐住']
            行 += f"｜〔{f['變化種類']}〕{f['題目']} → {f['結果']} {f['事實表答'] or ''} {f['拒因'][:80]} {f['事實差'][:2]}"
        print(行)
    print('-- 錯（逐題）')
    for t in r['錯']:
        print(f"  〔{t['規格']}｜{t['變化種類']}〕{t['題目']}｜標 {t['標答']}｜事實表 {t['事實表答']}（{t['來源']}）{t['拒因'][:80]}")
        print('     原行 ' + ' '.join(t['事實行']))
        print('     讀者表 ' + ' ｜ '.join(t['讀者表'].splitlines()[-6:]))
    print('-- 對·事實不一致（前 15）')
    for t in r['對·事實不一致'][:15]:
        print(f"  〔{t['規格']}〕{t['題目']}｜{t['事實差'][:3]}")
小世界檔 = os.path.join(這裡, '撐住測_英_小世界.json')
數字英 = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five'}
轉手模板 = [('gave … to', '給方', '{G} gave {n} {xs} to {R}.'), ('gave 人 N', '給方', '{G} gave {R} {n} {xs}.'), ('were given to … by', '給方', '{n} {xs} {were} given to {R} by {G}.'), ('received … from', '收方', '{R} received {n} {xs} from {G}.'), ('got … from', '收方', '{R} got {n} {xs} from {G}.'), ('was given … by', '收方', '{R} was given {n} {xs} by {G}.')]
起始模板 = {'有數': '{P} has {n} {xs}.', '零': '{P} has no apples.'}

def _數字(n, 字):
    return 數字英[n] if 字 and n in 數字英 else str(n)

def 小世界題():
    A, B, x = ('Tom', 'Mia', 'apple')
    題, 事件們 = ([], [])
    for a in range(6):
        for b in range(6):
            for 向 in ((A, B), (B, A)):
                G, R = 向
                起 = {A: a, B: b}
                for n in range(1, 起[G] + 1):
                    事件 = (a, b, G, R, n)
                    事件們.append(事件)
                    行 = [('量', 0, A, x, a), ('量', 0, B, x, b), ('移轉', 1, G, R, x, n)]
                    for i, (模名, 視角, 模) in enumerate(轉手模板):
                        for 字 in (False, True):
                            問誰 = (G, R)[(i + 字 + n) % 2]
                            起句 = [(起始模板['零'] if 起[p] == 0 else 起始模板['有數']).format(P=p, n=_數字(起[p], 字), xs=複(x, 起[p])) for p in (A, B)]
                            句 = 模.format(G=G, R=R, n=_數字(n, 字), xs=複(x, n), were='was' if n == 1 else 'were')
                            句 = 句[0].upper() + 句[1:]
                            文 = ' '.join(起句 + [句, f'How many apples does {問誰} have now?'])
                            答 = 起[問誰] + (n if 問誰 == R else -n)
                            題.append({'事件': 事件, '模板': 模名, '視角': 視角, '數字寫法': '英文字' if 字 else '阿拉伯', '題目': 文, '標答': 答, '_行': 行 + [('問', '持有', 問誰, x)], '事實行': [螺旋(r) for r in 行]})
    return (題, 事件們)

def 跑小世界():
    指, 跑檔 = _接讀者()
    題, 事件們 = 小世界題()
    for t in 題:
        事 = 問讀者(指, t['題目'])
        t['事實表答'] = None if 事['答'] is None else str(事['答'])
        t['拒因'] = 事.get('因') or ''
        t['讀者表'] = 事.get('表') or ''
        if 事['判'] != '答':
            t['欄'] = '讀不回'
            t['事實差'] = []
        else:
            t['事實差'] = 比對(t['_行'], t['讀者表'])
            答對 = 跑檔._同(事['答'], t['標答'])
            t['欄'] = '讀回變了意思' if [d for d in t['事實差'] if not d.startswith('軟·')] or not 答對 else '讀回一致'
            t['答對'] = 答對
    說得出 = {t['事件'] for t in 題}
    說不出 = [e for e in 事件們 if e not in 說得出]
    欄 = collections.Counter((t['欄'] for t in 題))
    分模 = collections.OrderedDict()
    for t in 題:
        d = 分模.setdefault(f"{t['模板']}｜{t['數字寫法']}", collections.Counter())
        d[t['欄']] += 1
    事件欄 = collections.Counter()
    for e in 事件們:
        們 = [t for t in 題 if t['事件'] == e]
        事件欄['說不出' if not 們 else '全讀回一致' if all((t['欄'] == '讀回一致' for t in 們)) else '有變了意思' if any((t['欄'] == '讀回變了意思' for t in 們)) else '有讀不回'] += 1
    成對 = collections.Counter()
    for e in 事件們:
        們 = [t for t in 題 if t['事件'] == e and t['欄'] != '讀不回']
        向們 = set()
        for t in 們:
            讀行, _ = 讀表行(t['讀者表'])
            轉 = [(r[2], r[3]) for r in 讀行 if r[0] == '移轉']
            向們.add(tuple(轉))
        成對['同一筆' if len(向們) <= 1 else '不同'] += 1
    例 = {k: next(({kk: t[kk] for kk in ('題目', '標答', '事實表答', '拒因', '事實差', '事實行')} for t in 題 if t['欄'] == k), None) for k in ('讀不回', '讀回變了意思')}
    結果 = {'事件數': len(事件們), '句數': len(題), '說不出（事件）': len(說不出), '說不出例': 說不出[:5], '句三欄': dict(欄), '分模板': {k: dict(v) for k, v in 分模.items()}, '事件層': dict(事件欄), '成對（同事件各說法讀出同一方向）': dict(成對), '例': 例, '讀回變了意思（全部）': [{kk: t[kk] for kk in ('題目', '標答', '事實表答', '事實差')} for t in 題 if t['欄'] == '讀回變了意思'], '讀不回（前 30）': [{kk: t[kk] for kk in ('題目', '拒因')} for t in 題 if t['欄'] == '讀不回'][:30]}
    with open(小世界檔, 'w', encoding='utf-8', newline='') as f:
        json.dump(結果, f, ensure_ascii=False, indent=1, default=str)
    print(f"== 小世界：事件 {結果['事件數']}（說不出 {結果['說不出（事件）']}）｜句 {結果['句數']}｜三欄 {結果['句三欄']}")
    print(f"   事件層 {結果['事件層']}｜成對 {結果['成對（同事件各說法讀出同一方向）']}")
    for k, v in 結果['分模板'].items():
        print(f'   {k}：{v}')
    for k, t in 例.items():
        print(f'   例〔{k}〕{t}')
    拒因們 = collections.Counter((re.sub('：.*', '', t['拒因'])[:40] for t in 題 if t['欄'] == '讀不回'))
    print(f'   讀不回拒因：{拒因們.most_common(6)}')
    for t in 結果['讀回變了意思（全部）'][:20]:
        print(f'   變意：{t}')
骨架檔 = os.path.join(這裡, '撐住測_英_骨架.json')
骨架題檔 = os.path.join(這裡, '撐住測_英_骨架題.jsonl')
名池 = [('Tom', 'he'), ('Amy', 'she'), ('Raj', 'he'), ('Lily', 'she'), ('Ben', 'he'), ('Mia', 'she'), ('Zorp', 'he'), ('Kelda', 'she'), ('Vex', 'he'), ('Nima', 'she')]
生造名 = {'Zorp', 'Kelda', 'Vex', 'Nima'}
地池 = ['box', 'basket', 'drawer', 'jar', 'glorp', 'vorn']
物池 = ['marble', 'apple', 'sticker', 'pencil', 'zib', 'blick', 'dax', 'wug']
複數.update({'basket': 'baskets', 'drawer': 'drawers', 'glorp': 'glorps', 'vorn': 'vorns', 'dax': 'daxes'})
時首 = ['In the morning, ', 'After school, ', 'On Monday, ']
連接 = {'無': '', 'then': 'Then ', 'later': 'Later, ', 'after that': 'After that, '}

def 骨渲(句們, 問, 綁):
    A名, A代 = 綁['A']
    次 = [0]

    def 換(s):
        s = s.replace('{AN}', A名)
        while '{A}' in s:
            i = s.index('{A}')
            s = s[:i] + (A名 if 次[0] == 0 else A代) + s[i + 3:]
            次[0] += 1
        if A名 in s:
            次[0] = max(次[0], 1)
        for k in ('B', 'C'):
            if k in 綁:
                s = s.replace('{' + k + '}', 綁[k][0])
        s = s.replace('{L}', 'the ' + 綁.get('L', 'box')).replace('{Xs}', 複(綁['X'])).replace('{X}', 綁['X'])
        return s
    出 = [換(s) for s in 句們]
    出 = [s[0].upper() + s[1:] for s in 出]
    q = 換(問)
    return ' '.join(出 + [q[0].upper() + q[1:]])

def _時前(s, 片):
    if not 片:
        return s
    首 = s.split(' ', 1)[0]
    if not (首.startswith('{') or 首[:1].isdigit() or 首 in {n for n, _ in 名池}):
        s = s[0].lower() + s[1:]
    return 片 + s

def 骨架們():
    骨 = []

    def 加(名, 軸, f, 選們):
        for 選 in 選們:
            骨.append((名, dict(軸, **選.get('軸', {})), f, 選))

    def 給(r, 選):
        n, c = (r.randint(6, 20), r.randint(1, 15))
        m = r.randint(1, n - 1)
        行 = [('量', 0, 'A', 'X', n), ('量', 0, 'B', 'X', c), ('移轉', 1, 'A', 'B', 'X', m)]
        起 = [f'{{A}} has {n} {{Xs}}.', f'{{B}} has {c} {{Xs}}.']
        if 選.get('序'):
            起 = 起[::-1]
        事 = {'to': f'{{AN}} gave {m} {{Xs}} to {{B}}.', '雙賓': f'{{AN}} gave {{B}} {m} {{Xs}}.', '被動': f'{m} {{Xs}} were given to {{B}} by {{AN}}.', '介前': f'To {{B}}, {{AN}} gave {m} {{Xs}}.', '介中': f'{{AN}} gave to {{B}} {m} {{Xs}}.'}[選['說']]
        事 = _時前(事, 選.get('時首', ''))
        if 選.get('時尾'):
            事 = 事[:-1] + ' ' + 選['時尾'] + '.'
        問誰 = 選.get('問', 'A')
        問 = {'A': 'How many {Xs} does {AN} have now?', 'B': 'How many {Xs} does {B} have now?', '合': 'How many {Xs} do they have altogether?', 'A剩': 'How many {Xs} does {AN} have left?'}[問誰]
        行.append(('問', '合計', 'X') if 問誰 == '合' else ('問', '持有', 'B' if 問誰 == 'B' else 'A', 'X'))
        return (行, 起 + [事], 問)
    加('多人·給', {'集合': '多人', '動作': '給／收', '時間': '1 筆'}, 給, [{'說': 'to', '軸': {'句型': '基準'}}, {'說': '雙賓', '軸': {'句型': '雙賓'}}, {'說': '被動', '軸': {'句型': '被動'}}, {'說': '介前', '軸': {'句型': '介片語前置（To B, …）'}}, {'說': '介中', '軸': {'句型': '介片語居中（gave to B N X）'}}, {'說': 'to', '序': 1, '軸': {'句型': '句序'}}, {'說': 'to', '問': 'B', '軸': {'句型': '問法（問收方）'}}, {'說': 'to', '問': '合', '軸': {'句型': '問法（altogether）'}}, {'說': 'to', '問': 'A剩', '軸': {'句型': '問法（have left）'}}, {'說': 'to', '時首': 'In the morning, ', '軸': {'句型': '基準', '時間': '句首時間'}}, {'說': 'to', '時首': 'After school, ', '軸': {'句型': '基準', '時間': '句首時間'}}, {'說': 'to', '時尾': 'after school', '軸': {'句型': '介片語居尾（… after school）', '時間': '句尾時間'}}, {'說': '被動', '時首': 'On Monday, ', '軸': {'句型': '被動', '時間': '句首時間'}}])

    def 收(r, 選):
        n, m = (r.randint(3, 20), r.randint(1, 12))
        行 = [('量', 0, 'A', 'X', n), ('移轉', 1, 'B', 'A', 'X', m), ('問', '持有', 'A', 'X')]
        事 = {'got': f'{{A}} got {m} {{Xs}} from {{B}}.', 'more': f'{{A}} got {m} more {{Xs}} from {{B}}.', 'received': f'{{A}} received {m} {{Xs}} from {{B}}.', '被動': f'{{AN}} was given {m} {{Xs}} by {{B}}.', 'B給': f'{{B}} gave {{AN}} {m} {{Xs}}.'}[選['說']]
        return (行, [f'{{A}} has {n} {{Xs}}.', _時前(事, 選.get('時首', ''))], 'How many {Xs} does {AN} have now?')
    加('單人·收', {'集合': '單人', '動作': '給／收', '時間': '1 筆'}, 收, [{'說': 'got', '軸': {'句型': '基準'}}, {'說': 'more', '軸': {'句型': '基準（more）'}}, {'說': 'received', '軸': {'句型': '換動詞 received'}}, {'說': '被動', '軸': {'句型': '被動'}}, {'說': 'B給', '軸': {'句型': '換視角（B gave A）'}}, {'說': 'got', '時首': 'Later, ', '軸': {'句型': '基準', '時間': 'then／later'}}])

    def 買(r, 選):
        n, m, p = (r.randint(2, 15), r.randint(2, 9), r.randint(2, 6))
        if 選['說'] == '價':
            行 = [('單價', 0, 'X', p), ('買', 1, 'A', 'X', m), ('問', '花費', 'A')]
            return (行, [_時前(f'{{A}} bought {m} {{Xs}} at ${p} each.', 選.get('時首', ''))], 'How much did {AN} spend?')
        if 選['說'] == '價分':
            行 = [('單價', 0, 'X', p), ('買', 1, 'A', 'X', m), ('問', '花費', 'A')]
            句 = [f'Each {{X}} costs ${p}.', f'{{A}} bought {m} {{Xs}}.']
            return (行, 句[::-1] if 選.get('序') else 句, 'How much did {AN} spend?')
        行 = [('量', 0, 'A', 'X', n), ('買', 1, 'A', 'X', m), ('問', '持有', 'A', 'X')]
        事 = {'more': f'{{A}} bought {m} more {{Xs}}.', '被動': f'{m} more {{Xs}} were bought by {{AN}}.'}[選['說']]
        return (行, [f'{{A}} has {n} {{Xs}}.', _時前(事, 選.get('時首', ''))], 'How many {Xs} does {AN} have now?')
    加('單人·買', {'集合': '單人', '動作': '買／付', '時間': '1 筆'}, 買, [{'說': 'more', '軸': {'句型': '基準'}}, {'說': '被動', '軸': {'句型': '被動'}}, {'說': '價', '軸': {'句型': 'each 寫法（at $p each）'}}, {'說': '價分', '軸': {'句型': 'each 寫法（Each X costs）'}}, {'說': '價分', '序': 1, '軸': {'句型': '句序'}}, {'說': '價', '時首': 'On Monday, ', '軸': {'句型': 'each 寫法（at $p each）', '時間': '句首時間'}}])

    def 放(r, 選):
        n, m = (r.randint(6, 20), r.randint(2, 7))
        if 選['說'] == '人放':
            行 = [('量', 0, 'A', 'X', n), ('移動', 1, 'A', 'L', 'X', m), ('問', '持有', 'A', 'X')]
            return (行, [f'{{A}} has {n} {{Xs}}.', _時前(f'{{A}} put {m} {{Xs}} into {{L}}.', 選.get('時首', ''))], 'How many {Xs} does {AN} have now?')
        if 選['說'] in ('放進', '放進2', '放被'):
            行 = [('量', 0, 'L', 'X', n), ('移動', 1, 'A', 'L', 'X', m), ('問', '持有', 'L', 'X')]
            事 = {'放進': f'{{A}} put {m} {{Xs}} into {{L}}.', '放進2': f'{{A}} put {m} more {{Xs}} in {{L}}.', '放被': f'{m} more {{Xs}} were put into {{L}} by {{AN}}.'}[選['說']]
            起 = f'There are {n} {{Xs}} in {{L}}.' if not 選.get('起2') else f'{{L}} has {n} {{Xs}}.'
            return (行, [起, _時前(事, 選.get('時首', ''))], 'How many {Xs} are in {L} now?')
        行 = [('量', 0, 'L', 'X', n), ('移動', 1, 'L', 'A', 'X', m), ('問', '持有', 'L', 'X')]
        事 = {'拿出': f'{{A}} took {m} {{Xs}} out of {{L}}.', '拿出2': f'{{A}} took out {m} {{Xs}} from {{L}}.'}[選['說']]
        return (行, [f'There are {n} {{Xs}} in {{L}}.', _時前(事, 選.get('時首', ''))], 'How many {Xs} are left in {L}?')
    加('放進／拿出', {'集合': '單人', '動作': '放進／拿出', '時間': '1 筆'}, 放, [{'說': '人放', '軸': {'句型': '問人（放出去的人）'}}, {'說': '放進', '軸': {'句型': '基準'}}, {'說': '放進2', '軸': {'句型': '換介詞 in＋more'}}, {'說': '放進', '起2': 1, '軸': {'句型': '換起始說法（L has n X）'}}, {'說': '放被', '軸': {'句型': '被動'}}, {'說': '拿出', '軸': {'句型': '基準'}}, {'說': '拿出2', '軸': {'句型': '換說法（took out … from）'}}, {'說': '拿出', '時首': 'After school, ', '軸': {'句型': '基準', '時間': '句首時間'}}])

    def 平分(r, 選):
        k = r.randint(2, 6)
        each = r.randint(2, 7)
        n = k * each
        行 = [('量', 0, 'A', 'X', n), ('平分', 1, 'A', 'X', k), ('問', '每份', 'A', 'X')]
        if 選['說'] == '一句':
            return (行, [f'{{A}} shared {n} {{Xs}} equally among {k} friends.'], 'How many {Xs} did each friend get?')
        事 = {'shared': f'{{A}} shared them equally among {k} friends.', 'divided': f'{{A}} divided them equally among {{A的}} {k} friends.'}[選['說']]
        事 = 事.replace('{A的}', '{A所}')
        return (行, [f'{{A}} has {n} {{Xs}}.', 事], 'How many {Xs} did each friend get?')
    加('平分', {'集合': 'each', '動作': '平分', '時間': '1 筆'}, 平分, [{'說': 'shared', '軸': {'句型': '基準'}}, {'說': 'divided', '軸': {'句型': '換動詞 divided'}}, {'說': '一句', '軸': {'句型': '合成一句'}}])

    def 每(r, 選):
        k, m = (r.randint(2, 6), r.randint(2, 6))
        if 選['說'] == '剩':
            n = k * m + r.randint(1, 10)
            行 = [('量', 0, 'A', 'X', n), ('群', 0, 'A', 'friend', k), ('每份給', 1, 'A', 'friend', 'X', m), ('問', '持有', 'A', 'X')]
            return (行, [f'{{A}} has {n} {{Xs}} and {k} friends.', f'{{A}} gave {m} {{Xs}} to each friend.'], 'How many {Xs} does {AN} have left?')
        行 = [('群', 0, 'A', 'friend', k), ('每份給', 1, 'A', 'friend', 'X', m), ('問', '送出', 'A', 'X')]
        事 = {'to each': f'{{A}} gave {m} {{Xs}} to each friend.', 'each friend': f'{{A}} gave each friend {m} {{Xs}}.', 'each of his': f'{{A}} gave {m} {{Xs}} to each of {{A所}} {k} friends.'}[選['說']]
        句 = [事] if 選['說'] == 'each of his' else [f'{{A}} has {k} friends.', 事]
        return (行, 句, 'How many {Xs} did {AN} give away?')
    加('each 分配', {'集合': 'each', '動作': '給／收', '時間': '1 筆'}, 每, [{'說': 'to each', '軸': {'句型': '基準'}}, {'說': 'each friend', '軸': {'句型': 'each 寫法（each friend N X）'}}, {'說': 'each of his', '軸': {'句型': 'each 寫法（to each of his k friends）'}}, {'說': '剩', '軸': {'句型': '問法（有起始、問剩）'}}])

    def 其餘(r, 選):
        n, m = (r.randint(8, 20), r.randint(1, 7))
        if 選['說'] == 'kept':
            行 = [('量', 0, 'A', 'X', n), ('移轉', 1, 'A', 'B', 'X', m), ('問', '持有', 'A', 'X')]
            return (行, [f'{{A}} has {n} {{Xs}}.', f'{{A}} gave {m} {{Xs}} to {{B}} and kept the rest.'], 'How many {Xs} did {AN} keep?')
        行 = [('量', 0, 'A', 'X', n), ('移轉', 1, 'A', 'B', 'X', m), ('移轉', 1, 'A', 'C', 'X', n - m), ('問', '收到', 'C', 'X')]
        句 = [f'{{A}} has {n} {{Xs}}.', f'{{A}} gave {m} {{Xs}} to {{B}} and the rest to {{C}}.'] if 選['說'] == '一句' else [f'{{A}} has {n} {{Xs}}.', f'{{A}} gave {m} {{Xs}} to {{B}}.', 'Then {A} gave the rest to {C}.']
        return (行, 句, 'How many {Xs} did {C} get?')
    加('the rest', {'集合': 'the rest', '動作': '給／收', '時間': '1 筆'}, 其餘, [{'說': '一句', '軸': {'句型': '基準'}}, {'說': '兩句', '軸': {'句型': '拆兩句', '時間': '2 筆'}}, {'說': 'kept', '軸': {'句型': '換說法（kept the rest）'}}])

    def 子集(r, 選):
        n, m = (r.randint(8, 20), r.randint(1, 7))
        行 = [('量', 0, 'A', 'X', n), ('移轉', 1, 'A', 'B', 'X', m), ('問', '持有', 'A', 'X')]
        if 選['說'] == 'of them':
            return (行, [f'{{A}} has {n} {{Xs}}.', f'{{A}} gave {m} of them to {{B}}.'], 'How many {Xs} does {AN} have now?')
        return (行, [f'{{A}} has {n} {{Xs}}.', f'{m} of the {{Xs}} are red.', '{A} gave the red {Xs} to {B}.'], 'How many {Xs} does {AN} have now?')
    加('子集', {'集合': '子集', '動作': '給／收', '時間': '1 筆'}, 子集, [{'說': 'of them', '軸': {'句型': '基準（m of them）'}}, {'說': 'red', '軸': {'句型': '屬性子集（m of the X are red）'}}])

    def 多人集(r, 選):
        n, m = (r.randint(5, 20), r.randint(1, 4))
        行 = [('量', 0, 'A', 'X', n), ('量', 0, 'B', 'X', n), ('移轉', 1, 'A', 'B', 'X', m), ('問', '持有', 'B', 'X')]
        起 = {'each have': f'{{AN}} and {{B}} each have {n} {{Xs}}.', 'have each': f'{{AN}} and {{B}} have {n} {{Xs}} each.'}[選['說']]
        return (行, [起, f'{{AN}} gave {m} {{Xs}} to {{B}}.'], 'How many {Xs} does {B} have now?')
    加('多人集合', {'集合': '多人', '動作': '有', '時間': '1 筆'}, 多人集, [{'說': 'each have', '軸': {'句型': '基準'}}, {'說': 'have each', '軸': {'句型': 'each 位置（have n X each）'}}])

    def 連續(r, 選):
        k, 連 = (選['筆'], 選['連'])
        n = r.randint(15, 30)
        行 = [('量', 0, 'A', 'X', n)]
        句 = [f'{{A}} has {n} {{Xs}}.']
        帳 = n
        種們 = 選.get('種們') or [r.choice(['給', '收', '買', '放']) for _ in range(k)]
        for i, 種 in enumerate(種們):
            m = r.randint(2, 13)
            if 種 in ('給', '放') and 帳 - m < 0:
                種 = '收'
            t = i + 1
            if 種 == '給':
                行.append(('移轉', t, 'A', 'B', 'X', m))
                s = f'{{A}} gave {m} {{Xs}} to {{B}}.'
                帳 -= m
            elif 種 == '收':
                行.append(('移轉', t, 'C', 'A', 'X', m))
                s = f'{{A}} got {m} {{Xs}} from {{C}}.'
                帳 += m
            elif 種 == '買':
                行.append(('買', t, 'A', 'X', m))
                s = f'{{A}} bought {m} more {{Xs}}.'
                帳 += m
            else:
                行.append(('移動', t, 'A', 'L', 'X', m))
                s = f'{{A}} put {m} {{Xs}} into {{L}}.'
                帳 -= m
            if i > 0:
                s = 連接[連] + (s if 連接[連] == '' else s[0].lower() + s[1:] if not s.startswith('{') else s)
            句.append(s)
        行.append(('問', '持有', 'A', 'X'))
        return (行, 句, 'How many {Xs} does {AN} have now?')
    連選 = []
    for k in (1, 2, 3, 4):
        for 連 in ['無'] if k == 1 else ['無', 'then', 'later', 'after that']:
            連選.append({'筆': k, '連': 連, '軸': {'時間': f'{k} 筆' + ('' if 連 == '無' else f'＋{連}'), '句型': '基準'}})
    連選.append({'筆': 2, '連': 'later', '種們': ['給', '收'], '軸': {'時間': '2 筆＋later', '句型': '基準（給→收）'}})
    加('連續', {'集合': '多人', '動作': '混合（給／收／買／放進）'}, 連續, 連選)
    加('單人·有', {'集合': '單人', '動作': '有', '時間': '0 筆', '句型': '基準'}, lambda r, 選: ([('量', 0, 'A', 'X', (n := r.randint(2, 30))), ('問', '持有', 'A', 'X')], [f'{{A}} has {n} {{Xs}}.'], 'How many {Xs} does {AN} have?'), [{}])
    return 骨

def 算骨(行們):
    帳 = collections.defaultdict(Fraction)
    價, 群, 花, 送, 收 = ({}, {}, collections.defaultdict(Fraction), collections.defaultdict(Fraction), collections.defaultdict(Fraction))
    每份 = {}
    for r in sorted((r for r in 行們 if r[0] != '問'), key=lambda r: r[1]):
        種 = r[0]
        if 種 == '量':
            帳[r[2], r[3]] = Fraction(r[4])
        elif 種 in ('移轉', '移動'):
            _, t, 甲, 乙, 物, v = r
            帳[甲, 物] -= v
            帳[乙, 物] += v
            收[乙, 物] += v
        elif 種 == '單價':
            價[r[2]] = Fraction(r[3])
        elif 種 == '買':
            帳[r[2], r[3]] += r[4]
            if r[3] in 價:
                花[r[2]] += r[4] * 價[r[3]]
        elif 種 == '平分':
            每份[r[2], r[3]] = 帳[r[2], r[3]] / r[4]
        elif 種 == '群':
            群[r[2], r[3]] = r[4]
        elif 種 == '每份給':
            k = 群[r[2], r[3]]
            帳[r[2], r[4]] -= k * r[5]
            送[r[2], r[4]] += k * r[5]
    問 = next((r for r in 行們 if r[0] == '問'))
    v = {'持有': lambda: 帳[問[2], 問[3]], '合計': lambda: sum((x for (主, 物), x in 帳.items() if 物 == 問[2])), '花費': lambda: 花[問[2]], '送出': lambda: 送[問[2], 問[3]], '每份': lambda: 每份[問[2], 問[3]], '收到': lambda: 收[問[2], 問[3]]}[問[1]]()
    v = Fraction(v)
    return int(v) if v.denominator == 1 else v

def 骨實例(行們, 綁):
    換 = {'A': 綁['A'][0], 'B': 綁.get('B', ('B',))[0], 'C': 綁.get('C', ('C',))[0], 'L': 綁.get('L', 'L'), 'X': 綁['X']}
    return [tuple((換.get(x, x) if isinstance(x, str) else x for x in r)) for r in 行們]

def _數合規(句們, 免倍數=False):
    數 = [int(x) for s in 句們 for x in re.findall('(?<![\\w$])\\d+', s)] + [int(x) for s in 句們 for x in re.findall('\\$(\\d+)', s)]
    if any((x < 2 for x in 數)) or len(set(數)) != len(數):
        return False
    if not 免倍數:
        for a in 數:
            for b in 數:
                if a != b and a % b == 0:
                    return False
    return True

def _格問(代行):
    if any((r[0] == '平分' for r in 代行)):
        return []
    實體 = [r[2] for r in 代行 if r[0] == '量']
    出 = []
    for e in dict.fromkeys(實體):
        if e == 'L':
            出.append(('How many {Xs} are in {L} now?', ('問', '持有', 'L', 'X')))
        elif e in ('A', 'B', 'C'):
            出.append((f"How many {{Xs}} does {{{(e if e != 'A' else 'AN')}}} have now?", ('問', '持有', e, 'X')))
    return 出

def 骨架題(組數=3, 種子=1307):
    rng = random.Random(種子)
    題, 見 = ([], set())
    for 組號, (名, 軸, f, 選) in enumerate(骨架們()):
        人 = rng.sample(名池, 3)
        綁 = {'A': 人[0], 'B': 人[1], 'C': 人[2], 'L': rng.choice(地池), 'X': rng.choice(物池)}
        代 = {'he': 'his', 'she': 'her'}[綁['A'][1]]
        for 數組 in range(組數):
            for 試 in range(300):
                d = f(rng, 選)
                if d and _數合規(d[1], 免倍數=名 == '平分'):
                    break
            else:
                d = d
            代行, 句, 問 = d
            句 = [s.replace('{A所}', 代) for s in 句]
            問們 = [(問, next((r for r in 代行 if r[0] == '問')))]
            for q, 問行 in _格問(代行):
                if 問行 != 問們[0][1]:
                    問們.append((q, 問行))
            for 問句, 問行 in 問們:
                行2 = [r for r in 代行 if r[0] != '問'] + [問行]
                try:
                    標 = 算骨(行2)
                except (KeyError, ZeroDivisionError):
                    continue
                if 標 < 0:
                    continue
                文 = 骨渲(句, 問句, 綁)
                if 文 in 見:
                    continue
                見.add(文)
                實行 = 骨實例(行2, 綁)
                題.append({'組': 組號, '骨架': 名, '軸': 軸, '數組': 數組, '問格': 螺旋(問行), '數合規': _數合規(句, 名 == '平分'), '代數行': [螺旋(r) for r in 行2], '事實行': [螺旋(r) for r in 實行], '_行': 實行, '題目': 文, '標答': 標, '綁定': {k: v[0] if isinstance(v, tuple) else v for k, v in 綁.items()}, '生造': sorted({綁['A'][0], 綁['B'][0], 綁['C'][0], 綁['L'], 綁['X']} & (生造名 | {'glorp', 'vorn', 'zib', 'blick', 'dax', 'wug'}))})
    return 題

def 跑骨架():
    指, 跑檔 = _接讀者()
    題 = 骨架題()
    for t in 題:
        事 = 問讀者(指, t['題目'])
        t['事實表答'] = None if 事['答'] is None else str(事['答'])
        t['拒因'] = 事.get('因') or ''
        t['讀者表'] = 事.get('表') or ''
        if 事['判'] != '答':
            t['欄'], t['事實差'] = ('讀不回', [])
        else:
            t['事實差'] = 比對(t['_行'], t['讀者表'])
            硬 = [d for d in t['事實差'] if not d.startswith('軟·')]
            if not 跑檔._同(事['答'], t['標答']):
                t['欄'] = '錯（答錯數）'
            elif 硬:
                t['欄'] = '讀回變了意思'
            else:
                t['欄'] = '讀回一致'
        t['寬欄'] = t['欄'] if t['欄'] != '讀回變了意思' or [d for d in t['事實差'] if not d.startswith(('軟·', '誰·無帳端寫外'))] else '讀回一致'
    with open(骨架題檔, 'w', encoding='utf-8', newline='') as f:
        for t in 題:
            f.write(json.dumps({k: v for k, v in t.items() if k != '_行'}, ensure_ascii=False, default=str) + '\n')
    欄種 = ('讀回一致', '讀回變了意思', '讀不回', '錯（答錯數）')
    組們 = collections.OrderedDict()
    for t in 題:
        組們.setdefault(t['組'], []).append(t)
    組判 = {}
    for g, ts in 組們.items():
        欄們 = {t['欄'] for t in ts}
        組判[g] = next((k for k in ('錯（答錯數）', '讀回變了意思', '讀不回', '讀回一致') if k in 欄們))
    四軸 = collections.OrderedDict(((k, collections.OrderedDict()) for k in ('集合', '動作', '句型', '時間')))
    for g, ts in 組們.items():
        for 軸 in 四軸:
            d = 四軸[軸].setdefault(ts[0]['軸'].get(軸, '—'), collections.Counter())
            d[組判[g]] += 1
    組總 = collections.Counter(組判.values())
    寬判 = {g: next((k for k in ('錯（答錯數）', '讀回變了意思', '讀不回', '讀回一致') if k in {t['寬欄'] for t in ts})) for g, ts in 組們.items()}
    寬總 = collections.Counter(寬判.values())
    寬四軸 = collections.OrderedDict(((k, collections.OrderedDict()) for k in ('集合', '動作', '句型', '時間')))
    for g, ts in 組們.items():
        for 軸 in 寬四軸:
            d = 寬四軸[軸].setdefault(ts[0]['軸'].get(軸, '—'), collections.Counter())
            d[寬判[g]] += 1
    總 = collections.Counter((t['欄'] for t in 題))
    差格 = collections.Counter((d.split(' ', 1)[0] for t in 題 for d in t['事實差']))
    例 = {}
    for t in 題:
        k = (t['骨架'], t['軸'].get('句型'), t['軸'].get('時間'), t['欄'])
        if t['欄'] != '讀回一致' and k not in 例:
            例[k] = {kk: t[kk] for kk in ('題目', '代數行', '標答', '事實表答', '拒因', '事實差')}
            例[k]['拒因'] = 例[k]['拒因'][:120]
    結果 = {'題數': len(題), '組數': len(組們), '組判': dict(組總), '總計（句）': dict(總), '組明細': [{'骨架': ts[0]['骨架'], '軸': ts[0]['軸'], '判': 組判[g], '句': dict(collections.Counter((t['欄'] for t in ts)))} for g, ts in 組們.items()], '四軸（按組）': {k: {kk: dict(vv) for kk, vv in v.items()} for k, v in 四軸.items()}, '寬判（無帳端寫外不算變意）': {'組判': dict(寬總), '四軸': {k: {kk: dict(vv) for kk, vv in v.items()} for k, v in 寬四軸.items()}}, '事實差（按格）': dict(差格), '說不出': '0（每個骨架選項都有模板；the rest／子集／each of his 這些讀者讀不了的也照說）', '沒撐住例（每種一題）': [dict(骨架=k[0], 句型=k[1], 時間=k[2], 欄=k[3], **v) for k, v in 例.items()]}
    with open(骨架檔, 'w', encoding='utf-8', newline='') as f:
        json.dump(結果, f, ensure_ascii=False, indent=1, default=str)
    print(f'== 代數骨架：{len(組們)} 組（每組 3 組數字×輪問各格）共 {len(題)} 句')
    print('   按組：' + '／'.join((f'{k} {組總.get(k, 0)}' for k in 欄種)))
    print('   按句：' + '／'.join((f'{k} {總.get(k, 0)}' for k in 欄種)))
    print('   寬判按組（無帳端寫外不算變意）：' + '／'.join((f'{k} {寬總.get(k, 0)}' for k in 欄種)))
    for 軸, 表 in 四軸.items():
        print(f'-- 軸 {軸}（按組；嚴｜寬）')
        for k, d in 表.items():
            w = 寬四軸[軸][k]
            print(f'  {k}：{sum(d.values())} 組｜嚴 ' + ' '.join((f'{kk} {d[kk]}' for kk in 欄種 if d[kk])) + '｜寬 ' + ' '.join((f'{kk} {w[kk]}' for kk in 欄種 if w[kk])))
    print(f'-- 事實差（按格）{dict(差格)}')
    for k, v in 例.items():
        print(f"  〔{k[0]}｜{k[1]}｜{k[2]}｜{k[3]}〕{v['題目']}｜標 {v['標答']}｜讀 {v['事實表答']}｜{v['拒因'][:70]}｜{v['事實差'][:2]}")

def 驗詞():
    指, 跑檔 = _接讀者()
    清 = json.load(open(清單檔, encoding='utf-8'))
    for w in 清['詞'] + 清.get('候選但沒過', []):
        事 = 問讀者(指, w['驗句'])
        ok = 事['判'] == '答' and w.get('驗標') is not None and 跑檔._同(事['答'], w['驗標'])
        print(f"{('過' if ok else '沒過')}\t{w['詞']}\t答 {事['答']}／標 {w.get('驗標')}\t{(事.get('因') or '')[:90]}")
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '驗詞':
        驗詞()
    elif a and a[0] == '小世界':
        跑小世界()
    elif a and a[0] == '骨架':
        跑骨架()
    elif a and a[0] == '骨架產題':
        全 = 骨架題()
        print(len(全))
        for t in 全[::7]:
            print(f"  [{t['骨架']}｜{t['軸']}] {t['題目']} → {t['標答']}\n      代數 {' '.join(t['代數行'])}")
    elif a and a[0] == '產題':
        全 = 全部題()
        print(len(全), dict(collections.Counter((t['概念'] for t in 全))), '可說空間上限', sum(可說空間().values()))
        for t in 全[::max(1, len(全) // 30)]:
            print(f"  [{t['規格']}｜{t['變化種類']}] {t['題目']} → {t['標答']}\n      {' '.join(t['事實行'])}")
    else:
        印(跑())
