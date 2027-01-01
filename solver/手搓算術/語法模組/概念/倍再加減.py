# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from 基本.查 import 字的用處
from 數詞 import 倍數詞
_前面那個 = {'total', 'amount', 'number', 'distance', 'sum', 'score'}
句型字 = {*_前面那個, 'plus', 'minus'}
_先倍 = re.compile('(?:[BS](?:AY)?|AY)(?P<物>N?)(?:(?<=[BS])C(?:A(?P<乙四>N)V?)?|(?<=AY)A(?P<乙>N)V?|(?<=N)A(?P<乙二>N)V?|(?<=[BS]N)(?P<乙三>N)V)?(?P<向>[PM])D(?:U?(?P<單>N?))')
_先差 = re.compile('D(?P<單>N?)(?P<向>[UL])(?P<物>N?)TB?C')

def _串(行, 動, 往多) -> list | None:
    起, 出 = (行.動[動]['位'], [])
    數 = {d['位']: d for d in 行.數}
    量 = {位: 掛 for _, 位, 掛 in 行.量字}
    字 = [(行.字位[k], w.lower(), k) for k, w in 行.字.items()] + [(c['位'], c['原'], k) for k, c in 行.卡.items()]
    字 += [(v['位'], '', k) for k, v in 行.動.items() if k != 動] + [(p, d['字'].lower(), '') for p, d in 數.items() if p not in 行.字位.values()]
    for 位, w, k in sorted(字):
        if 位 <= 起:
            continue
        d = 數.get(位)
        if k in 行.動:
            種 = 'V'
        elif d and (d['種'] == '倍' or w in 倍數詞):
            種, k = ('B', d)
        elif d and '一個' in 字的用處(w):
            continue
        elif d:
            if 出 and 出[-1][0] == 'C' and (行.卡.get(d['掛'], {}).get('型') == '錢') and any((d['掛'] in 們 for 們 in 行.並列)):
                出.append(('P', ''))
            elif len(出) > 1 and [x for x, _ in 出[-2:]] == ['A', 'N'] and (後 := [w2 for 位2, w2, _ in sorted(字) if 位2 > 位][:1]) and 往多(後):
                出.append(('P', ''))
            種, k = ('D', d)
        elif k in 行.卡:
            種 = 'C' if w in _前面那個 else 'N'
        elif w in _前面那個:
            if 位 in 量 and 量[位] in 行.卡 and (行.卡[量[位]]['位'] > 位):
                continue
            種 = 'C'
        elif w in ('times', 'the', 'that', 'this', 'its', 'of'):
            continue
        elif len(w) == 1 and 出 and (出[-1][0] == 'N') and (行.卡[出[-1][1]]['位'] < 位 < 行.卡[出[-1][1]]['位'] + len(行.卡[出[-1][1]]['字'])):
            continue
        elif w in ('as', 'than'):
            種 = {'as': 'A', 'than': 'T'}[w]
        elif w in ('many', 'much'):
            種 = 'Y'
        elif w in ('did', 'does', 'do') and 出 and (出[-1][0] == 'N'):
            種 = 'V'
        elif w == 'same':
            種 = 'S'
        elif w in ('plus', 'minus'):
            種 = {'plus': 'P', 'minus': 'M'}[w]
        elif 往多([w]):
            種 = 'U' if 往多([w]) > 0 else 'L'
        elif any((w == 修 and a in 行.卡 for a, 修, _ in 行.修)):
            continue
        else:
            return None
        出.append((種, k))
    return 出

def 看(行, 動, 往多) -> tuple | None:
    if 行.動[動]['字'].lower() in ('is', 'are', 'was', 'were') or not 行.字:
        return None
    串 = _串(行, 動, 往多)
    if not 串:
        return None
    排 = ''.join((種 for 種, _ in 串))
    if not (m := (_先倍.fullmatch(排) or _先差.fullmatch(排))):
        return None
    格 = lambda 名: 串[m.start(名)][1] if 名 in m.re.groupindex and m[名] else None
    if 格('物') and 格('單') and (行.卡[格('物')]['原'] != 行.卡[格('單')]['原']):
        return None
    倍 = next((x for 種, x in 串 if 種 == 'B'), None)
    差 = next((x for 種, x in 串 if 種 == 'D'))
    return (格('乙') or 格('乙二') or 格('乙三') or 格('乙四'), 倍, 差, 1 if m['向'] in 'UP' else -1, 格('物') or 格('單'))
