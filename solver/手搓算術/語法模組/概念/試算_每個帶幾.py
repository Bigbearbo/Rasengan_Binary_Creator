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
    if (名們 := {w.名 for w in s.詞們}) & 帶.用處的字('找回的錢') and 名們 & 帶.用處的字('錢的單位'):
        raise 帶.不懂('問的是找多少錢，不是哪一種有幾個')
    人名 = lambda x: {w.名 for w in x.詞們 if w.專 and (not w.多)}
    說數的 = set().union(*(人名(x) for x in 們 if any((w.幾 is not None for w in x.詞們))))
    if 說數的 and (名 := (人名(s) - 說數的)) and any((名 & 人名(x) for x in 們)):
        raise 帶.不懂(f"{'、'.join(sorted(名))} 的沒說幾個")
    種 = [d['名'] for d in 語.取欄(行們, '種')]
    部們 = {d['部'] for d in 語.取欄(行們, '帶')} | {d['部'] for d in 語.取欄(行們, '共')} - {'個'}
    要 = [w for w in s.詞們 if w.號 in s.問]
    是零件 = lambda w: w.名 in 部們 or any((帶._每件(k.split('_')[-1], w.名) for k in 種))
    裝的 = [b for 句 in 們 for _, b in 帶._配每(句)]
    if (挑 := next((w for w in 要 if w.修 and any((b.名 == w.名 for b in 裝的)) and any((b.名 == w.名 and (not w.修 <= b.修) for b in 裝的))), None)):
        raise 帶.不懂(f"問的只是 {' '.join(sorted(挑.修))} 的 {挑.名}")
    要 = [w if 是零件(w) else next((x for x in s.詞們 if w.號 in s.誰(x.號, '屬') and any((k.split('_')[-1] == x.名 for k in 種))), w) for w in 要]
    if (各 := _問好幾種(s, 要, 種)):
        return ('求' if s.有字 & 帶.用處的字('合起來', '全部') else '各求', '個', ' '.join(各)) if any((d['部'] != '個' for d in 語.取欄(行們, '共'))) else ('不懂', '每個帶幾', '沒有說一共帶幾', '')
    if {'more', 'than'} <= s.有字 and any((d['部'] != '個' for d in 語.取欄(行們, '共'))) and (not any((w.幾 is not None for w in s.詞們))):
        兩 = [k for w in sorted(s.詞們, key=lambda w: w.位) for k in 種 if k.split('_')[-1] == w.名 and set(k.split('_')[:-1]) <= w.修]
        if len(兩) == len(s.詞們) == 2 and 兩[0] != 兩[1]:
            return ('差', '個', *兩)
    if (比 := _多幾元(s, 要, 種, 部們, {d['誰們']: d['值'] for d in 語.取欄(行們, '共') if d['部'] == '個'})):
        return 比
    if len(要) != 1 or s.有字 & {'more', 'fewer', 'less', 'than', 'left', 'remain'} or any((w.幾 is not None for w in s.詞們)):
        raise 帶.不懂('不是問有幾個')
    w = 要[0]
    if any((v['情形'] == '沒做' for v in s.動們)):
        不是 = [k for k in 種 for x in s.詞們 if x is not w and k.split('_')[-1] == x.名 and (set(k.split('_')[:-1]) <= x.修)]
        if len(set(不是)) != 1 or not any((d['部'] != '個' for d in 語.取欄(行們, '共'))):
            raise 帶.不懂('問不是哪一種，沒讀懂')
        return ('求', '個', ' '.join((k for k in 種 if k not in 不是)))
    同修 = {帶._根(m) for x in s.詞們 if x.名 == w.名 for m in x.修}
    if 是零件(w) and len((同 := [k for k in 種 if k.split('_')[-1] in 同修])) == 1:
        return ('求', w.名, 同[0])
    if len((同 := [k for k in 種 if k.split('_')[-1] in w.修])) == 1:
        return ('求', '個', 同[0]) if any((d['部'] != '個' for d in 語.取欄(行們, '共'))) else ('不懂', '每個帶幾', '沒有說一共帶幾', '')
    中 = [k for k in 種 if k.split('_')[-1] == w.名]
    準 = [k for k in 中 if set(k.split('_')[:-1]) <= w.修 or len(中) == 1]
    if not 中 and (w.名 in 部們 or any((帶._每件(k.split('_')[-1], w.名) for k in 種))):
        誰 = [k for k in 種 for x in s.詞們 if x is not w and k.split('_')[-1] == x.名 and (set(k.split('_')[:-1]) <= x.修)]
        誰 = list(dict.fromkeys(誰))
        單的 = [k for k in 誰 for x in s.詞們 if x is not w and x.名 == k.split('_')[-1] and (not x.多)]
        if any((d['誰們'] in 單的 and d['部'] == '個' and (d['值'] != '1') for d in 語.取欄(行們, '共'))) and (not s.有字 & {'each', 'every'}):
            raise 帶.不懂(f'問的是一個 {單的[0]}，前面有好幾個')
        if any((帶._總稱(k.split('_')[-1], (j.split('_')[-1],)) for k in 誰 for j in 種 if j not in 誰 and j.split('_')[-1] != k.split('_')[-1])):
            誰 = 種
        return ('求', w.名, ' '.join(誰 or 種))
    if not any((d['部'] != '個' for d in 語.取欄(行們, '共'))):
        raise 帶.不懂('沒有說一共帶幾')
    if len(準) == 1:
        return ('求', '個', 準[0])
    if len(中) == len(種) and (not w.修) or (not 中 and 帶._總稱(w.名, tuple((k.split('_')[-1] for k in 種)))):
        return ('求', '個', ' '.join(種))
    raise 帶.不懂(f'問的 {w.名} 沒說過，或分不出是哪一種')

def _多幾元(s, 要: list, 種: list, 部們: set, 有幾: dict):
    if not {'more', 'than'} <= s.有字 or len(要) != 1 or 要[0].名 not in 部們 or s.有字 & 帶.用處的字('每一個'):
        return None
    中 = [(k, w.幾) for w in sorted(s.詞們, key=lambda w: w.位) if w is not 要[0] for k in 種 if k.split('_')[-1] == w.名 and set(k.split('_')[:-1]) <= w.修]
    return ('差', 要[0].名, 中[0][0], 中[1][0]) if len(中) == 2 and 中[0][0] != 中[1][0] and all((n is not None and str(n) == 有幾.get(k) for k, n in 中)) else None

def _後來進出(底: list) -> str:
    有過 = set()
    for 行 in 底:
        名 = {d['號']: 帶._根(d['原形']) for d in 語.取欄(行, '詞') if d['型別'] != '錢'}
        類, 有數 = ({d['號']: d['類'] for d in 語.取欄(行, '類')}, {d['跟'] for d in 語.取欄(行, '數')})
        受 = [(類.get(d['號'], ''), d['誰']) for d in 語.取欄(行, '角') if d['角色'] == '受' and d['誰'] in 名 and (d['誰'] in 有數)]
        每 = any((d['角色'] == '每' for d in 語.取欄(行, '角'))) or any((d['哪種'] == '每一個' for d in 語.取欄(行, '用處')))
        if (中 := [名[h] for c, h in 受 if c in ('交出去', '用掉', '放', '用錢換出去', '移動', '拿到') and 名[h] in 有過 and (not 每)]):
            return 中[0]
        有過 |= {名[h] for c, h in 受 if c in ('有', '是')}
    return ''

def _問好幾種(s, 要: list, 種: list) -> list:
    if s.有字 & {'more', 'fewer', 'less', 'than', 'left', 'remain'} or any((w.幾 is not None for w in s.詞們)):
        return []
    if 'each' in s.有字 and all((w.名 in ('kind', 'type', 'sort') for w in 要)) and (not {w.名 for w in s.詞們} - {'kind', 'type', 'sort'} - {k.split('_')[-1] for k in 種}):
        return 種
    問到 = sorted({w.位: w for v in 要 for w in [v, *s.並(v)]}.values(), key=lambda w: w.位)
    中 = [next((k for k in 種 if k.split('_')[-1] == w.名 and set(k.split('_')[:-1]) <= w.修), None) for w in 問到]
    return 中 if len(中) > 1 and None not in 中 and (len(set(中)) == len(中)) else []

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
    if any((d['依據'] == '題目' for d in 語.取欄(行們, '帶'))) and (後 := _後來進出(底[:-1])):
        return (None, f'{後} 後來有進出，歸集合帳', 行們)
    from .行成事實 import _時候的話
    if (起 := next((話 for 話, 時 in _時候的話.items() if 時 == '起初' and 話 in 句[-1].lower()), '')):
        return (None, f'問的是 {起}，要往回算', 行們)
    行們 += [語.行('空', d['原字'], '數', '題目說不知道', '每個帶幾') for 行 in 底[:-1] for d in 語.取欄(行, '字') if d['原字'] == 'unknown']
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
        標們 = [[a - b for a, b in zip(係(問的[1], [問的[2]]), 係(問的[1], [問的[3]]))]] if 問的[0] == '差' else [係(問的[1], [k]) for k in 問的[2].split()] if 問的[0] == '各求' else [係(問的[1], 問的[2].split())]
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
    得 = []
    for 標 in 標們:
        v = F(0)
        for c, p in 主:
            k = 標[c]
            標 = [a - k * b for a, b in zip(標, p[:-1])]
            v += k * p[-1]
        if any(標):
            return (None, '還差一個條件', 行們)
        if any((sum((bool(x) for x in p[:-1])) == 1 and (p[-1] < 0 or p[-1].denominator != 1) for _, p in 主)) or v < 0:
            return (None, '算出來不是整數', 行們)
        得.append(str(v))
    return (', '.join(得), '｜'.join(問的), 行們)
