# -*- coding: utf-8 -*-
from __future__ import annotations
import 詞形
_助 = {'am': 'is', 'are': 'is', 'were': 'was', 'have': 'has', 'do': 'does', "don't": "doesn't", "haven't": "hasn't", "aren't": "isn't", "weren't": "wasn't"}
_縮 = {"'m": ' is', "'re": ' is', "'ve": ' has', "'ll": ' will'}
_他們 = {'we': 'they', 'our': 'their', 'us': 'them', 'ours': 'theirs'}

def _行(句: str) -> tuple:
    import 基本
    import 螺旋語 as 語
    行 = 基本.讀(句)
    return tuple((語.取欄(行, k) for k in ('代', '動', '角', '詞')))

def _三(w: str) -> str:
    r = 詞形.動詞還原(w.lower())
    return _助.get(w.lower()) or (詞形.動詞變化(r[0])['三'] if r and r[0] == w.lower() else w)

def _字們(句: str) -> list:
    出, 位 = ([], 0)
    for w in 句.split():
        位 = 句.index(w, 位)
        出.append((位, w.strip(',.?!;')))
        位 += len(w)
    return 出

def _一句(句: str, 誰: str, 我: str) -> str:
    代們, 動們, 角們, _ = _行(句)
    字, 換 = (_字們(句), {})
    位在 = {p: i for i, (p, _) in enumerate(字)}
    我們 = {d['號']: int(d['位']) for d in 代們 if d['線索'].split()[0] == 誰 and '多' not in d['線索'].split()}
    的 = {d['誰'] for d in 角們 if d['角色'] == '屬'}
    for d in 代們:
        if d['號'] in 我們:
            換[int(d['位'])] = (len(d['原字']), 我 + ("'s" if d['號'] in 的 else ''))
        elif d['線索'].split()[0] == '說話的人' and d['原字'].lower() in _他們:
            新 = _他們[d['原字'].lower()]
            換[int(d['位'])] = (len(d['原字']), 新.capitalize() if d['原字'][0].isupper() else 新)
    for 號, 位 in 我們.items():
        i = 位在.get(位)
        if i is None or 號 in 的:
            continue
        if (縮 := next((k for k in _縮 if 字[i][1].endswith(k)), '')):
            換[位] = (len(字[i][1]), 我 + _縮[縮])
            continue
        做 = [d for d in 動們 if d['位'].isdigit() and [x['誰'] for x in 角們 if x['號'] == d['號'] and x['角色'] == '主'] == [號]]
        if i and 字[i - 1][1].lower() in _助 and (做 or i + 1 == len(字)):
            p, w = 字[i - 1]
            換[p] = (len(w), _助[w.lower()].capitalize() if w[0].isupper() else _助[w.lower()])
            continue
        if not 做 and i + 1 < len(字) and (字[i + 1][1].lower() in _助) and i and any((x['誰'] == 號 and x['角色'] == '比' for x in 角們)):
            p, w = 字[i + 1]
            換[p] = (len(w), _助[w.lower()])
        for d in 做:
            中 = [(p, w) for p, w in 字[i + 1:] if p < int(d['位'])]
            助 = [(p, w) for p, w in 中 if w.lower() in _助]
            if 助:
                p, w = 助[0]
                換[p] = (len(w), _助[w.lower()])
            elif d['情形'] == '發生' and d['時態'] == '現在' and (i == 0 or 字[i - 1][1].lower() not in ('did', 'had')) and (not any((w.lower() in ('did', 'had', "didn't") for _, w in 中))):
                換[int(d['位'])] = (len(d['原字']), _三(d['原字']))
    for 位 in sorted(換, reverse=True):
        長, 新 = 換[位]
        句 = 句[:位] + 新 + 句[位 + 長:]
    return 句

def _我們(句們: list, 群: str) -> list:
    出, 說過 = ([], False)
    for 句 in 句們:
        代們, _, 角們, 詞們 = _行(句)
        組 = {d['號'] for d in 詞們 if d['型別'] == '一群人'}
        for d in sorted((d for d in 代們 if d['原字'].lower() in _他們), key=lambda d: -int(d['位'])):
            位, 字, 大 = (int(d['位']), d['原字'], d['原字'][0].isupper())
            頭一個 = not 說過 and 位 == min((int(x['位']) for x in 代們 if x['原字'].lower() in _他們))
            if 頭一個 and any((x['誰'] == d['號'] and x['角色'] == '屬' for x in 角們)):
                if not any((x['誰'] == d['號'] and x['角色'] == '屬' and (x['號'] in 組) for x in 角們)):
                    return 句們
                新 = 'the'
            else:
                新 = 群 if 頭一個 else _他們[字.lower()]
            句 = 句[:位] + (新[0].upper() if 大 else 新[0].lower()) + 新[1:] + 句[位 + len(字):]
        說過 = 說過 or any((d['原字'].lower() in _他們 for d in 代們))
        出.append(句)
    return 出

def 照題(題: str) -> str:
    import 接基本行
    import 題文正規
    from 讀者寫行 import 字表
    if '"' in 題 or '“' in 題 or 接基本行.中文題(題):
        return 題
    *身, 問 = 題文正規.切句(題)

    def 有(句們, 誰):
        return any((d['線索'].split()[0] == 誰 and '多' not in d['線索'].split() for s in 句們 for d in _行(s)[0]))
    我說, 你說 = (有(身, '說話的人'), 有(身, '聽的人'))
    if not 我說 and (not 你說) and any((d['原字'].lower() in ('we', 'us') for s in 身 for d in _行(s)[0])) and any((x['型別'] == '人' for s in 身 for x in _行(s)[3])):
        return ' '.join(_我們([*身, 問], 字表()['沒有名字的叫']['他們']))
    if 我說 == 你說 or (我說 and 有([問], '聽的人')):
        return 題
    if 你說:
        行們 = [_行(s) for s in 身]
        if not any((d['型別'] in ('人', '一群人') for r in 行們 for d in r[3])) and (not any((x['角色'] == '屬' and x['誰'] in {d['號'] for d in r[0] if d['線索'].split()[0] == '聽的人'} for r in 行們 for x in r[2]))):
            return 題
    叫 = 字表()['沒有名字的叫']
    我 = next((x for x in (叫['m'], *叫['備用']) if x not in {w for _, w in _字們(題.replace("'s", ''))}), '')
    return ' '.join((_一句(s, '說話的人' if 我說 else '聽的人', 我) for s in (*身, 問))) if 我 else 題
