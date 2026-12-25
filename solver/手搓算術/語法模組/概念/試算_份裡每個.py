# -*- coding: utf-8 -*-
from fractions import Fraction as F
import 螺旋語 as 語
from 概念 import 有一群
from 概念.群和份 import _不算樣, _剩, _整數, _根, _度量, _通稱, _鏈, _變動, 不懂, 不重疊, 份表, 看, 讀全
from 概念.試算_群和份 import 份數, 切好
_空話 = {'be', 'have', 'do', 'there', 'how', 'many', 'each', 'every', 'if', 'will', 'in', 'all', 'total', 'altogether'}

def _每句(料: 看):
    每位 = {d['位'] for d in 料.全部('用處', 哪種='每一個')}
    數們 = [n for n in 料.全部('數') if n['位'] not in 每位 and n['值'] != 'x']
    if not 數們 or any((not _整數(n['值']) or n['怎麼跟'] != '幾個' for n in 數們)):
        return None
    for v in 料.動們:
        a = v['號']
        if not {n['跟'] for n in 數們} <= set(料.誰(a, '受')):
            continue
        每後 = [r['誰'] for r in 料.全部('角', 號=a) if r['角色'] == '每']
        for x in 料.誰(a, '主'):
            if any((m['位'] in 每位 for m in 料.數.get(x, []))) and (not 每後) or (每後 and all((料.卡.get(g, {}).get('位') in 每位 for g in 每後)) and (not 料.數.get(x))):
                return (x, [(n['跟'], n) for n in 數們], v)
    return None

def _說的份(料: 看, x: str, v: dict, 行們) -> tuple:
    份, 整 = (份表(行們), 語.取欄(行們, '整')[0])
    if not 份:
        raise 不懂('沒有分成幾份')
    末句 = max((int(d['句']) for d in 語.取欄(行們, '份')))
    末 = [d['號'] for d in 語.取欄(行們, '份') if int(d['句']) == 末句]
    扣 = lambda g: (份[g][0], g) if '不' in 份[g][1] else (g, '')
    if x in 料.剩們:
        母 = 份[末[-1]][0]
        同 = [g for g in 份 if 份[g][0] == 母]
        if 份[末[-1]][2] == '其餘' or len(同) != 1:
            raise 不懂('each of the others 是哪些，看不出來')
        return (母, 末[-1])
    字 = (料.意(x) if x in 料.卡 else set()) | 料.從(next((m for m in 料.數.get(x, [])), {'位': '', '跟': x}))[1]
    for a in 料.事們(x):
        if (a, x) in 料.形容:
            字 |= 料.說(a, x)[0]
    字 = {_根(w) for w in 字} - {整['名']} - _通稱 - _剩 - {w for w in 字 if w.isdigit()}
    指 = 料.是代(x) or (any((d['怎麼'] == '前面的' and d['號'] == x for d in 料.全部('提到'))) and any((p['哪種'] == '指前面那個' for p in 料.全部('用處'))))
    if not 字:
        if 指:
            if len(末) != 1 or '不' in 份[末[0]][1]:
                raise 不懂('them／these 是哪一份，看不出來')
            return (末[0], '')
        if any((_根(v['原形']) in b for _, b, _ in 份.values())):
            raise 不懂('每一個是全部的，還是只有那一份的，看不出來')
        return ('群1', '')
    中 = [g for g in 份 if 字 <= set().union(*(份[h][1] for h in _鏈(g, 份))) and 字 & 份[g][1]]
    中 = [g for g in 中 if not any((h in 中 for h in _鏈(g, 份)[1:]))]
    if len(中) != 1:
        raise 不懂(f"{'、'.join(sorted(字))} 是哪一份，看不出來")
    if 份[中[0]][1] - 字 - {'不'} and 份[中[0]][1] - 字 - {'不'} & {_根(m['修']) for m in 料.全部('修')}:
        raise 不懂('那一份還有別的條件')
    return 扣(中[0])

def _答(句們: list) -> tuple:
    料們 = [看(x, k) for k, x in enumerate(句們, 1)]
    問料 = 料們[-1]
    每們 = [(k, 料, m) for k, 料 in enumerate(料們) if (m := _每句(料))]
    if not 每們:
        return (None, '不歸它', [])
    行們 = 讀全([[] if any((k == i for i, _, _ in 每們)) else x for k, x in enumerate(句們[:-1])])
    if not 行們 or 語.取(行們, '不懂') or 語.取(行們, '空') or (not 語.取欄(行們, '整')[0]['值']):
        return (None, 行們[0] if 行們 else '不歸它', 行們)
    if any(('empty' in 樣 for _, 樣, _ in 份表(行們).values())):
        raise 不懂('有幾個是空的，每個不一樣')
    整名, 份, 算 = (語.取欄(行們, '整')[0]['名'], 份表(行們), 份數(行們)[0])
    問數 = [n for n in 問料.全部('數') if n['值'] == 'x']
    if len(問數) != 1 or 問數[0]['跟'] not in 問料.卡 or 問料.比多少():
        raise 不懂('問的不是一種東西有幾個')
    q = 問數[0]['跟']
    問動 = [v for v in 問料.動們 if v['號'] in 問料.事們(q)]
    if any((v['情形'] in ('沒做', '不能') for v in 問料.動們)):
        raise 不懂('問的是沒有的')
    出, 塊, 帶話 = (list(行們), [], set())
    for _, 料, (x, 帶們, v) in 每們:
        對 = [(y, n) for y, n in 帶們 if 料.名(y) == 問料.名(q) and 料.飾(y) == 問料.飾(q)]
        if len(對) != 1 or len({料.名(y) for y, _ in 帶們}) != len(帶們):
            raise 不懂(f"每個帶的是 {'、'.join((料.名(y) for y, _ in 帶們))}，問的是 {問料.名(q)}")
        y, n = 對[0]
        if 料.型別(y) in _度量 or 有一群.不剛好(料, n) or v['情形'] not in ('發生', '不知道') or 料.全部('沒讀'):
            raise 不懂('每個帶幾個，沒讀清楚')
        if 料.類.get(v['號']) in _變動 and (not any((_根(w['原形']) == _根(v['原形']) for w in 問動))):
            raise 不懂('帶的東西有進出，歸移轉')
        if (漏 := [m for m in 料.全部('修') if m['號'] == v['號']]):
            raise 不懂(f"每個帶幾個，還有 {漏[0]['修']}")
        母, 扣 = _說的份(料, x, v, 行們)
        if (裡 := [g for g in 份 if 母 in _鏈(g, 份)[1:] and g != 扣 and (母 != '群1') and (not (扣 and 份[g][2] == '其餘'))]):
            raise 不懂(f"那一份裡還有 {' '.join(sorted(份[裡[0]][1]))} 的，每個是不是都一樣，看不出來")
        塊.append((母, 扣, F(n['值']), v))
        帶話 |= 料.全字() | {_根(v['原形'])}
        出 += [語.行('帶', f"{母}{('裡不是' + 扣 if 扣 else '')}", 料.名(h), m['值'], '題目') for h, m in 帶們]
    if len(塊) > 1 and (len({(a, b) for a, b, *_ in 塊}) != len(塊) or any((b or a == '群1' or 份[a][0] != '群1' for a, b, *_ in 塊)) or (not 不重疊(行們))):
        raise 不懂('幾種「每個」說的份可能重疊')
    幾個 = lambda a, b: 算(a) - (算(b) if b else 0)
    人名 = {w for 料 in 料們[:-1] for d in 料.全部('詞') if 料.型別(d['號']) == '人' for w in 料.意(d['號'])}
    問字 = {_根(w) for w in 問料.全字()} - _不算樣 - _空話 - {問料.名(q), 整名} - 問料.飾(q)
    if 每們[-1][1] is 問料:
        問字 -= 帶話
    全樣 = set().union(*(b for _, b, _ in 份.values()))
    if (生 := (問字 - 帶話 - 全樣 - 人名 - _通稱)):
        raise 不懂(f"問句的 {'、'.join(sorted(生))} 沒說過")
    指份 = 問字 & 全樣 - {_根(v['原形']) for *_, v in 塊} - {問料.名(q)}
    if 問料.剩們 and (not (len(塊) == 1 and 塊[0][1])):
        raise 不懂('問的是其他的，每個帶幾個沒說')
    if 指份:
        中 = [g for g in 份 if 指份 <= set().union(*(份[h][1] for h in _鏈(g, 份))) and 指份 & 份[g][1]]
        中 = [g for g in 中 if not any((h in 中 for h in _鏈(g, 份)[1:]))]
        if len(中) != 1 or '不' in 份[中[0]][1]:
            raise 不懂('問的是哪一份的，看不出來')
        對 = [t for t in 塊 if t[:2] == (中[0], '')] or [t for t in 塊 if t[0] == '群1' and (not t[1])]
        if len(對) != 1:
            raise 不懂('問的那一份每個帶幾個，沒說')
        塊 = [(中[0], '', 對[0][2], 對[0][3])]
    elif sum((幾個(a, b) for a, b, *_ in 塊)) != 算('群1'):
        說動 = lambda a, b, v: any((_根(v['原形']) in 份[g][1] for g in (*_鏈(a, 份), *([b] if b else []))))
        代 = [h for w in 問動 for h in 問料.誰(w['號'], '主') if 問料.是代(h)]
        if not all((說動(a, b, v) for a, b, _, v in 塊)) and (not (len(塊) == 1 and (代 or (塊[0][1] and 問料.剩們)))):
            raise 不懂('別份的每個帶幾個，沒說')
    try:
        v = sum((幾個(a, b) * c for a, b, c, _ in 塊))
    except ValueError as e:
        return (None, str(e), 出)
    if any((幾個(a, b).denominator != 1 or 幾個(a, b) < 0 for a, b, *_ in 塊)):
        return (None, '那一份不是整數個', 出)
    return (str(v), '', 出)

def 答(題: str) -> tuple:
    import 基本
    句 = 切好(題)
    if len(句) < 2:
        return (None, '不是剛好一個問句在最後', [])
    try:
        return _答([基本.讀(x) for x in 句])
    except 不懂 as e:
        return (None, str(e), [語.行('不懂', '份裡每個', str(e), '')])
    except ValueError as e:
        return (None, str(e), [])
