# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 螺旋語 as 語
from 概念 import 每個帶幾 as 帶

def 問(問行: list, 行們: list, 行們們: list) -> tuple:
    try:
        return _問(帶.句(問行, 0), 行們, [帶.句(x, k) for k, x in enumerate(行們們, 1)])
    except 帶.不懂 as e:
        return ('不懂', '每個帶幾', str(e), '')

def _問(s, 行們, 們) -> str:
    人名 = lambda x: {w.名 for w in x.詞們 if w.專 and (not w.多)}
    說數的 = set().union(*(人名(x) for x in 們 if any((w.幾 is not None for w in x.詞們))))
    if 說數的 and (名 := (人名(s) - 說數的)) and any((名 & 人名(x) for x in 們)):
        raise 帶.不懂(f"{'、'.join(sorted(名))} 的沒說幾個")
    種 = [d['名'] for d in 語.取欄(行們, '種')]
    部們 = {d['部'] for d in 語.取欄(行們, '帶')} | {d['部'] for d in 語.取欄(行們, '共')} - {'個'}
    要 = [w for w in s.詞們 if w.號 in s.問]
    if len(要) != 1 or s.有字 & {'more', 'fewer', 'less', 'than', 'left', 'remain'} or any((w.幾 is not None for w in s.詞們)):
        raise 帶.不懂('不是問有幾個')
    w = 要[0]
    if len((同 := [k for k in 種 if k.split('_')[-1] in w.修])) == 1:
        return ('求', '個', 同[0]) if any((d['部'] != '個' for d in 語.取欄(行們, '共'))) else ('不懂', '每個帶幾', '沒有說一共帶幾', '')
    中 = [k for k in 種 if k.split('_')[-1] == w.名]
    準 = [k for k in 中 if set(k.split('_')[:-1]) <= w.修 or len(中) == 1]
    if not 中 and (w.名 in 部們 or any((帶._每件(k.split('_')[-1], w.名) for k in 種))):
        誰 = [k for k in 種 for x in s.詞們 if x is not w and k.split('_')[-1] == x.名 and (set(k.split('_')[:-1]) <= x.修)]
        誰 = list(dict.fromkeys(誰))
        if any((帶._總稱(k.split('_')[-1], (j.split('_')[-1],)) for k in 誰 for j in 種 if j not in 誰)):
            誰 = 種
        return ('求', w.名, ' '.join(誰 or 種))
    if not any((d['部'] != '個' for d in 語.取欄(行們, '共'))):
        raise 帶.不懂('沒有說一共帶幾')
    if len(準) == 1:
        return ('求', '個', 準[0])
    if len(中) == len(種) and (not w.修) or (not 中 and 帶._總稱(w.名, tuple((k.split('_')[-1] for k in 種)))):
        return ('求', '個', ' '.join(種))
    raise 帶.不懂(f'問的 {w.名} 沒說過，或分不出是哪一種')

def 答(題: str) -> tuple:
    import 題文正規
    句 = [x.strip() for x in 題文正規.切句(re.sub('\\b(Mr|Mrs|Ms|Dr)\\. ', '\\1 ', 題))]
    if not 句 or not 句[-1].endswith('?') or sum((x.endswith('?') for x in 句)) != 1:
        return (None, '不是剛好一個問句在最後', [])
    if (m := re.fullmatch('If (.+?), (how many .+\\?)', 句[-1])):
        句[-1:] = [m[1][0].upper() + m[1][1:] + '.', m[2][0].upper() + m[2][1:]]
    import 基本
    底 = [基本.讀(x) for x in 句]
    行們 = 帶.讀全(底[:-1])
    if not 行們:
        return (None, '不歸它', 行們)
    if 語.取(行們, '不懂'):
        return (None, 行們[0], 行們)
    問的 = 問(底[-1], 行們, 底[:-1])
    if 問的[0] == '不懂':
        return (None, '｜'.join(問的), 行們)
    種 = [d['名'].replace(' ', '_') for d in 語.取欄(行們, '種')]
    每 = {(d['誰'].replace(' ', '_'), d['部']): F(d['值']) for d in 語.取欄(行們, '帶')}

    def 係(部, 誰們):
        列 = [F(0)] * len(種)
        for k in 誰們:
            v = F(1) if 部 == '個' else 每.get((k, 部)) or 帶._每件(k.split('_')[-1], 部)
            if v is None:
                raise ValueError(f'一個 {k} 有幾個 {部}，不知道')
            列[種.index(k)] = v
        return 列
    try:
        式 = [係(d['部'], d['誰們'].split()) + [F(d['值'])] for d in 語.取欄(行們, '共')]
        d = {'部': 問的[1], '誰們': 問的[2]}
        標 = 係(d['部'], d['誰們'].split())
    except ValueError as e:
        return (None, str(e), 行們)
    列們, 主 = ([r[:] for r in 式], [])
    for c in range(len(種)):
        p = next((r for r in 列們 if r[c] and r not in [x for _, x in 主]), None)
        if p is None:
            continue
        p[:] = [x / p[c] for x in p]
        for r in 列們:
            if r is not p and r[c]:
                k = r[c]
                r[:] = [a - k * b for a, b in zip(r, p)]
        主.append((c, p))
    if any((not any(r[:-1]) and r[-1] for r in 列們)):
        return (None, '對不起來', 行們)
    v = F(0)
    for c, p in 主:
        k = 標[c]
        標 = [a - k * b for a, b in zip(標, p[:-1])]
        v += k * p[-1]
    if any(標):
        return (None, '還差一個條件', 行們)
    if any((sum((bool(x) for x in p[:-1])) == 1 and (p[-1] < 0 or p[-1].denominator != 1) for _, p in 主)) or v < 0:
        return (None, '算出來不是整數', 行們)
    return (str(v), '｜'.join(問的), 行們)
