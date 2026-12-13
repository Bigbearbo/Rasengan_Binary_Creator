# -*- coding: utf-8 -*-
import os
import re
from fractions import Fraction
import 英文讀解_六三 as 六三
from 英文讀解_六三 import _數, _值, _數們, _單, 切句, _時刻式, _時刻, _寫時, _時長

def 開():
    return os.environ.get('英文讀解_六四', '1') != '0'

def _子(k):
    return 開() and os.environ.get(f'英文讀解_六四_{k}', '1') != '0'
_起動 = '(?:started|starts|start|began|begins|begin|opened|opens|open|kicked off|kicks off)'
_止動 = '(?:ended|ends|end|finished|finishes|finish|closed|closes|close|was over|is over|stopped|stops|stop|got out|gets out)'
_長動 = '(?:lasted|lasts|last|ran|runs|run|took|takes|take|went on|goes on|continued|continues|kept going)'
_代 = '(?:it|they|he|she)'

def _事名(片):
    片 = 片.strip().lower()
    if re.fullmatch(_代, 片):
        return '代'
    片 = re.sub('^(?:the|a|an|this|that|our|their|his|her|its)\\s+', '', 片)
    return 片 or None
_主 = '(?P<s>(?:[Tt]he |[Aa]n? |[Tt]his |[Tt]hat |[Oo]ur |[Tt]heir |[Hh]is |[Hh]er |[Ii]ts )?(?:[a-z]+ ){0,2}[a-z]+|It|They|He|She)'

def 時距讀(句們):
    資 = []
    前名 = None
    for s in 句們[:-1]:
        s0 = s.rstrip('.')
        for 子 in re.split(',? and (?=(?:' + _起動 + '|' + _止動 + '|' + _長動 + ')\\b)', s0):
            名 = None
            m = re.match('^' + _主 + ' (?P<v>' + _起動 + '|' + _止動 + ') (?:at|by) (?P<t>.+)$', 子)
            m2 = re.match('^' + _主 + ' (?P<v>' + _長動 + ')(?: for)? (?P<d>.+)$', 子)
            m3 = re.match('^(?P<v>' + _起動 + '|' + _止動 + ') (?:at|by) (?P<t>.+)$', 子)
            m4 = re.match('^(?P<v>' + _長動 + ')(?: for)? (?P<d>.+)$', 子)
            m5 = re.match('^(?:[A-Z][a-z]+|He|She|They) (?:kept|keeps) (?P<s>the [a-z]+(?: [a-z]+)?) going for (?P<d>.+)$', 子) or re.match('^(?:[A-Z][a-z]+|He|She|They) (?:spent|spends) (?P<d>.+?) on (?P<s>the [a-z]+(?: [a-z]+)?)$', 子)
            if m5:
                m2 = m5
            if m or m3:
                x = m or m3
                tm = list(_時刻式.finditer(x.group('t')))
                if len(tm) != 1 or x.group('t')[tm[0].end():].strip(' .') or tm[0].start() > 0:
                    return None
                名 = _事名(m.group('s')) if m else '承'
                種 = '起' if re.fullmatch(_起動, x.group('v')) else '止'
                值 = _時刻(tm[0])
            elif m2 or m4:
                x = m2 or m4
                d = _時長(x.group('d'))
                if d is None or _時刻式.search(x.group('d')) or re.sub('(?i)\\b(?:' + _數 + '|an?|half|and|hours?|minutes?)\\b', '', x.group('d')).strip(' .,'):
                    return None
                名 = _事名(m2.group('s')) if m2 else '承'
                種, 值 = ('長', d)
            else:
                if _數們(子) or _時刻式.search(子):
                    return None
                continue
            if 名 in ('代', '承'):
                if 前名 is None:
                    return None
                名 = 前名
            前名 = 名
            資.append((種, 名, 值))
    問 = 句們[-1]
    qm = re.match('^(?:When|What time|At what time) (?:did|does|will|would|do) ' + _主 + ' (?P<v>' + _起動 + '|' + _止動 + '|be over|be done|be finished)\\?$', 問)
    if not qm:
        qm = re.match('^(?:When|What time|At what time) (?:did|does|will|would|do) (?:[A-Z][a-z]+|he|she|they) (?P<v>' + _起動 + '|' + _止動 + ') (?P<s>the [a-z]+(?: [a-z]+)?)\\?$', 問)
    if not qm:
        return None
    名 = _事名(qm.group('s'))
    if 名 == '代':
        if 前名 is None:
            return None
        名 = 前名
    要 = '起' if re.fullmatch(_起動, qm.group('v')) else '止'
    return (資, (要, 名))

def _時距(句們):
    x = 時距讀(句們)
    if not x:
        return None
    資, (要, 名) = x
    if not 資:
        return None
    同 = {種: [v for k, n, v in 資 if k == 種 and n == 名] for 種 in ('起', '止', '長')}
    別 = [(k, n) for k, n, v in 資 if n != 名]
    螺 = '；'.join((f'時段（{n}，—，{v}，minute）' if k == '長' else f"時點（{n}，{('開始' if k == '起' else '結束')}，{_寫時(*v)}）" for k, n, v in 資))
    if any((len(v) > 1 for v in 同.values())):
        return ('拒', f"{螺}：同一事件兩個{'／'.join((k for k, v in 同.items() if len(v) > 1))} → 拒")
    if 要 == '止' and 同['起'] and 同['長']:
        (t0, ap), d = (同['起'][0], 同['長'][0])
        if 別:
            return ('拒', f"{螺}：另有別的事件（{'、'.join((n for _, n in 別))}）的量，本條不收")
        return ('通報', _寫時(t0 + d, ap), f'{螺} → 問 {名} 結束＝起 {_寫時(t0, ap)}＋{d} 分＝{_寫時(t0 + d, ap)}')
    if 要 == '起' and 同['止'] and 同['長']:
        (t1, ap), d = (同['止'][0], 同['長'][0])
        if 別:
            return ('拒', f"{螺}：另有別的事件（{'、'.join((n for _, n in 別))}）的量，本條不收")
        return ('通報', _寫時(t1 - d, ap), f'{螺} → 問 {名} 開始＝止 {_寫時(t1, ap)}−{d} 分＝{_寫時(t1 - d, ap)}')
    return ('拒', f"{螺}：問 {名} 的{('結束' if 要 == '止' else '開始')}，但 {名} 的{('起點' if 要 == '止' else '終點')}或時長題目沒給（別的事件的時長不能借）→ 拒")
_錢 = '(?:\\$(?P<a>\\d[\\d,]*(?:\\.\\d+)?)|(?P<a2>' + _數 + ') dollars?)'
_X = '(?P<x>[a-z]+(?: [a-z]+)?)'

def _錢值(m):
    return _值(m.group('a') or m.group('a2'))

def _單價(句們):
    if len(句們) != 2:
        return None
    s, 問 = (句們[0].rstrip('.'), 句們[1])
    m = re.match('^(?:.+? )?(?:charges?|charged|costs?|sells? (?:it |them )?for|asks?|is|are|was) ' + _錢 + ' (?:per|for each|for every|for one|a|an|each) ' + _X + '$', s) or re.match('^(?:[Ee]ach|[Oo]ne|[Aa]n?|[Ee]very) ' + _X + ' (?:costs?|cost|is|sells for|is sold for|is priced at) ' + _錢 + '$', s) or re.match('^' + _X.replace('[a-z]', '[A-Za-z]', 1) + ' (?:cost|costs|are|sell for|are sold for|are priced at) ' + _錢 + ' each$', s)
    if not m:
        return None
    X = _單(m.group('x').split()[-1])
    qm = re.match('^How much (?:do|does|would|will|did) (?P<n>' + _數 + ') ' + _X + ' cost(?: in total| altogether| in all)?\\?$', 問) or re.match('^How much (?:does|would|will|did) it cost to buy (?P<n>' + _數 + ') ' + _X + '\\?$', 問) or re.match('^How much (?:will|would|does|did|do) (?:[A-Z][a-z]+|he|she|they|I|we|you) (?:pay|spend) (?:for|on) (?P<n>' + _數 + ') ' + _X + '\\?$', 問)
    if not qm or _單(qm.group('x').split()[-1]) != X:
        return None
    if len(_數們(s)) != 1 or len(_數們(問)) != 1:
        return None
    p, n = (_錢值(m), _值(qm.group('n')))
    return (p * n, f'單價（{X}，{p}，{X}）；問 {n} {X} → {n}×{p}＝{p * n}')

def _總額(句們):
    if len(句們) != 2:
        return None
    s, 問 = (句們[0].rstrip('.'), 句們[1])
    m = re.match('^(?P<n>' + _數 + ') ' + _X.replace('[a-z]', '[A-Za-z]', 1) + ' (?:cost|costs|cost me|were|are) ' + _錢 + ' (?:in total|altogether|in all|together|total)$', s, re.I)
    if not m:
        return None
    if not re.match('^(?:What|How much) (?:do|did|does|would) (?:they|the ' + re.escape(m.group('x').split()[-1]) + '|these|those) cost (?:altogether|in total|in all|together|all together)\\?$', 問):
        return None
    if _數們(問):
        return None
    T = _錢值(m)
    return (T, f"數量（{m.group('n')}，{m.group('x')}）；總額 {T} dollars（in total＝全部，不是單價，不乘件數）→ {T}")
_不規 = {'ran': 'run', 'swam': 'swim', 'rode': 'ride', 'drove': 'drive', 'ate': 'eat', 'wrote': 'write', 'drew': 'draw', 'spent': 'spend', 'paid': 'pay', 'bought': 'buy', 'sold': 'sell', 'made': 'make', 'took': 'take', 'gave': 'give', 'brought': 'bring', 'won': 'win', 'caught': 'catch', 'grew': 'grow', 'found': 'find', 'threw': 'throw', 'flew': 'fly', 'sang': 'sing', 'read': 'read', 'walked': 'walk', 'biked': 'bike', 'hiked': 'hike', 'jogged': 'jog', 'skated': 'skate', 'collected': 'collect', 'picked': 'pick', 'baked': 'bake'}

def _根(v):
    v = v.lower()
    if v in _不規:
        return _不規[v]
    if v.endswith('ied'):
        return v[:-3] + 'y'
    if v.endswith('ed'):
        return v[:-2] if v[:-2] + 'e' not in ('bike', 'hike', 'skate', 'bake') else v[:-1]
    if v.endswith('s') and (not v.endswith('ss')):
        return v[:-1]
    return v

def _子集(句們):
    問 = 句們[-1]
    qm = re.match('(?i)^how (?:many|much) (?P<u>[a-z]+ )?(?:did|do|have|had) (?:they|all of them|the [a-z]+) (?P<v>[a-z]+)(?: in total| altogether| in all| total)?\\?$', 問)
    if not qm or not re.search('(?i)\\b(?:in total|altogether|in all|total)\\b', 問):
        return None
    V = _根(qm.group('v'))
    U = _單(qm.group('u').strip()) if qm.group('u') else None
    N = E = None
    干擾 = []
    for i, s in enumerate(句們[:-1]):
        s0 = s.rstrip('.')
        m = re.match('(?i)^(?P<n>' + _數 + ') of them (?:joined|entered|took part in|signed up for|participated in|went to|attended) (?:the |a )?[a-z]+(?: [a-z]+)?$', s0)
        if m and N is None and (E is None):
            N = _值(m.group('n'))
            continue
        m = re.match('(?i)^each of them (?P<v>[a-z]+) (?P<a>' + _數 + ') (?P<u>[a-z]+)$', s0)
        if m and N is not None and (E is None):
            if _根(m.group('v')) != V or (U and _單(m.group('u')) != U):
                return None
            E = (_值(m.group('a')), _單(m.group('u')))
            continue
        m = re.match('(?i)^(?P<n>' + _數 + ') of them (?:also )?(?P<v>[a-z]+) (?P<a>' + _數 + ') (?P<u>[a-z]+)$', s0)
        if m and E is not None and (_根(m.group('v')) != V) and (_值(m.group('n')) <= N):
            干擾.append(f"{m.group('n')} of them {m.group('v')}（{_根(m.group('v'))}≠{V}）")
            continue
        return None
    if N is None or E is None or (not 干擾):
        return None
    v = N * E[0]
    return (v, f"數量（{N}，人）；每人 {V} {E[0]} {E[1]}；子集別動作（{'；'.join(干擾)}）不入帳 → {N}×{E[0]}＝{v}")

def 率展開(句們):
    if len(句們) < 3:
        return None
    m0 = re.match('^(?P<s>(?:Mrs|Mr|Ms|Dr) [A-Z][a-z]+|[A-Z][a-z]+|The [a-z]+(?: [a-z]+)?) (?P<h>has|had|have|bought|baked|ordered|made) (?P<n>' + _數 + ') (?P<x>[a-z]+)\\.?$', 句們[0])
    m1 = re.match('^(?:Each|Every) (?P<x>[a-z]+) (?:has|had|contains|contained|is cut into|was cut into|holds|held|comes with) (?P<m>' + _數 + ') (?P<u>[a-z]+)\\.?$', 句們[1])
    if not m0 or not m1 or _單(m0.group('x')) != _單(m1.group('x')) or (_單(m1.group('u')) == _單(m1.group('x'))):
        return None
    X, U = (_單(m0.group('x')), m1.group('u'))
    後 = 句們[2:]
    if not any((re.search('(?i)\\b' + re.escape(_單(U)) + 's?\\b', s) for s in 後)):
        return None
    if any((re.search('(?i)\\b' + re.escape(X) + '(?:s|es)?\\b(?! ' + re.escape(_單(U)) + ')', s) for s in 後)):
        return None
    n = _值(m0.group('n')) * _值(m1.group('m'))
    新後 = [re.sub('(?i)\\b(the|of) ' + re.escape(X) + ' (' + re.escape(_單(U)) + 's?)\\b', '\\1 \\2', s) for s in 後]
    新 = [f"{m0.group('s')} {m0.group('h')} {n} {U}."] + 新後
    return (新, f"擁有（{m0.group('s')}，{X}，{m0.group('n')}）×每組（{X}，{_單(U)}，{m1.group('m')}）→ 擁有（{m0.group('s')}，{_單(U)}，{n}）")
_算們 = (('單價', _單價), ('總額', _總額), ('子集', _子集))

def 算(句們):
    if not 開():
        return None
    for 名, f in _算們:
        if _子(名):
            x = f(句們)
            if x:
                return ('數', x[0], f'六四 {名}', x[1])
    if _子('時距'):
        x = _時距(句們)
        if x and x[0] == '通報':
            return ('通報', x[1], '六四 時距（五 時間概念）', x[2])
        if x:
            return ('拒', None, '六四 時距', x[1])
    return None

def 改寫(句們):
    if not _子('率展開'):
        return None
    x = 率展開(句們)
    if x:
        return (x[0], f'六四 率展開：{x[1]}')
    return None
if __name__ == '__main__':
    import sys
    for q in sys.argv[1:]:
        句 = 切句(q)
        print(時距讀(句), 算(句), 改寫(句))
