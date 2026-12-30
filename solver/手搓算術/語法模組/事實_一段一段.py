# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F

def _數(v):
    return F(str(v)) if re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', str(v)) else None

def _第幾段(f, 看) -> bool:
    import 數詞
    return any((格 == '值' and w.lower() in 數詞.第幾 for 格, _, w in 看.文們(f)))

def _說了先後(看) -> bool:
    from 基本.查 import 字的用處
    return any(('接著那段' in 字的用處(w.lower()) for x in 看.帳.行們 if x.startswith('句｜') for w in re.findall('=時間=([a-z]+) [a-z]+', x)))

def 算(要, 事們, 看) -> tuple | None:
    from 事實_做量 import 單位 as _單位, 每幾 as _每幾
    from 事實種類 import 題目沒說
    時們 = [f for f in 看.同問 if f[0] == '做量' and _單位(f[5])[0] == '時' and (_數(f[6]) is not None)]
    if 要[0] != '做量' or str(要[6]) != 'x' or _單位(要[5])[0] == '時' or (len(時們) != len(看.同問)) or (len(時們) > 1) or (not 時們 and (not _說了先後(看) or 看.哪天(要))):
        return None
    問久 = _數(時們[0][6]) * _單位(時們[0][5])[1] if 時們 else None
    我的 = [f for f in 事們 if f[0] in ('做量', '做率') and f[3] == 要[3] and (看.原形(str(f[4])) == 看.原形(str(要[4])))]
    段們: dict = {}
    for f in 我的:
        段們.setdefault(f[1].split('.')[0], []).append(f)
    第幾 = any((f[0] == '做量' and _單位(f[5])[0] == '時' and _第幾段(f, 看) for f in 我的))
    說的久 = sum((_數(f[6]) * _單位(f[5])[1] for f in 我的 if f[0] == '做量' and _單位(f[5])[0] == '時' and (_數(f[6]) is not None)))
    if 問久 is not None and 說的久 and (說的久 != 問久) and any((g[0] == '移轉' and g[4] == 要[3] and (看.原形(看.動詞(g)) == 看.原形(str(要[4]))) for g in 事們 if not g[1].endswith('流'))):
        return (None, 題目沒說('前面那些做了多久，對不上問的時間'))
    if len(段們) < 2:
        return (None, 題目沒說('只說了第一段多少，後面做多快沒說')) if 問久 is not None and 第幾 and (not any((f[0] == '做率' for f in 我的))) and any((_數(f[6]) is not None and _數(f[6]) * _單位(f[5])[1] != 問久 for f in 我的 if f[0] == '做量' and _單位(f[5])[0] == '時')) else None
    式們, 共久 = ([], F(0))
    for 段 in 段們.values():
        久 = [_數(f[6]) * _單位(f[5])[1] for f in 段 if f[0] == '做量' and _單位(f[5])[0] == '時' and (_數(f[6]) is not None)]
        多 = [f for f in 段 if f[0] == '做量' and _單位(f[5])[0] != '時']
        率 = [f for f in 段 if f[0] == '做率']
        if len(多) + len(率) != 1 or (len(久) != 1 and (率 or 問久 is not None or 久)):
            return None
        g = (多 + 率)[0]
        值 = _數(g[-1] if not isinstance(g[-1], list) else g[7] if g[0] == '做率' else g[6])
        倍 = F(_單位(g[5])[1]) / F(_單位(要[5])[1]) if _單位(g[5])[0] == _單位(要[5])[0] else None
        if 值 is None or 倍 is None:
            return None
        共久 += sum(久)
        式們.append(f'({值 * 倍})' if 多 else f'({值 * 倍}) * ({久[0] / (_單位(g[6])[1] * _每幾(g))})')
    return (' + '.join(式們), '') if 問久 in (None, 共久) else None

def 問做了幾個(問行們: list, 事實們: list, 提過: dict, 填: dict) -> list:
    import 螺旋語 as 語
    import 詞形
    幹 = lambda w: 詞形.幹(w.lower().split()[-1].split('·')[-1]) or w.lower()
    原形 = lambda w: 詞形.動詞原形(w.lower()) or w.lower()
    問字 = {原形(w) for d in 語.取欄(問行們, '問法') for w in re.findall('[A-Za-z]+', d['原問句'])}
    們 = [f for f in 事實們 if f[0] in ('移轉', '裝載') and f[-1] == 'x']
    if len(們) != 1 or (們[0][0] == '移轉' and 們[0][3] != '外'):
        return 問行們
    問 = 們[0]
    誰, 物 = (問[4], 問[5]) if 問[0] == '移轉' else (問[3], 問[4])
    誰 = 填.get(誰, 誰)
    物 = 填.get(物, 物)
    if 物 not in 提過 or any((f[0] in ('移轉', '量', '取分', '裝載', '做流') and 物 in f[3:7] and (f is not 問) for f in 事實們)):
        return 問行們
    率們 = [f for f in 事實們 if f[0] == '做率' and f[3] in 誰.split('+') and (原形(f[4]) in 問字) and (幹(f[5]) == 幹(提過[物].字))]
    if {f[3] for f in 率們} != {*誰.split('+')} or not any((f[0] == '做量' and {*誰.split('+')} & {*f[3].split('+')} for f in 事實們)):
        return 問行們
    出 = []
    for x in 問行們:
        if x.startswith(f'({問[0]} {問[1]} '):
            格 = x[1:-1].split(' ')
            x = '(' + ' '.join(['做量', 格[1], 格[2], 格[4] if 問[0] == '移轉' else 格[3], 率們[0][4], 率們[0][5], 'x']) + ')'
        elif x.startswith(f'(源 {問[1]} '):
            格 = x.split(' ')
            格[4] = '做·合計' if '+' in 誰 else '做'
            x = ' '.join(格).replace('(文 處@', '(文 主@').replace('(文 去@', '(文 主@').replace('(文 物@', '(文 依@')
        出.append(x)
    return 出

def 都記成多了幾個(行們: list, 事實們: list, 提過: dict, 填: dict) -> list:
    import 詞形
    幹 = lambda w: 詞形.幹(w.lower().strip('"')) or w.lower().strip('"')
    流們 = {(填.get(f[3], f[3]), 幹(提過[f[5]].字), '升' if f[7] == f[3] or 填.get(f[7]) == f[3] else '降'): f for f in 事實們 if f[0] == '做流' and f[5] in 提過 and ('外' in f[6:8])}
    換們 = {}
    for f in 事實們:
        if f[0] == '升降' and f[4] == '無' and (f[6] == '差') and (流 := 流們.get((填.get(f[3], f[3]), 幹(str(f[7])), f[5]))):
            換們[f[1]] = (f, 流)
    if not 換們:
        return 行們
    出 = []
    for x in 行們:
        格 = x.split(' ')
        if len(格) > 1 and 格[1] in 換們:
            f, 流 = 換們[格[1]]
            if x.startswith('(升降 '):
                兩頭 = ['外', 格[3]] if f[5] == '升' else [格[3], '外']
                x = '(' + ' '.join(['移轉', 格[1], 格[2], *兩頭, 流[5], str(f[8])]) + ')'
            elif x.startswith('(源 '):
                格[4] = 詞形.動詞原形(流[4].lower()) or 流[4]
                x = ' '.join(格).replace('(文 量@', '(文 去@' if f[5] == '升' else '(文 來@').replace('(文 單位@', '(文 物@')
        出.append(x)
    return 出
