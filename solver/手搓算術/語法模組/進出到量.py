# -*- coding: utf-8 -*-
import re
from fractions import Fraction
_液 = '(?:liters?|litres?|gallons?|milliliters?|ml|cups?|quarts?|pints?|cubic (?:feet|meters))'
_時 = '(minute|hour|second)s?'
_進 = re.compile('\\b(?:into|enters?|entered|entering|flows? in|pours? in|fills?|filling|sends?|pumps? in|comes? in|adds?|added)\\b', re.I)
_出 = re.compile('\\b(?:out|drains?|drained|draining|leaks?|leaked|leaking|empties|emptying|evaporates?|removes?|from the (?:tank|pool|tub|bucket|barrel))\\b', re.I)

def _F(s):
    return Fraction(s.replace(',', ''))

def _串(x):
    return str(x.numerator) if x.denominator == 1 else f'{x.numerator}/{x.denominator}'

def 事實表(q):
    t = re.sub('\\s+', ' ', q.strip())
    句 = re.split('(?<=[.?!])\\s+', t)
    if len(句) < 2 or not 句[-1].endswith('?'):
        return None
    本, 問 = (' '.join(句[:-1]), 句[-1])
    率們 = list(re.finditer('(\\d[\\d,.]*)\\s+(' + _液 + ')\\b([^.,;]{0,40}?)\\b(?:per|each|every|a|an)\\s+' + _時 + '\\b', 本, re.I))
    if len(率們) != 2:
        return None
    時單 = 率們[0].group(4).lower()
    U = 率們[0].group(2).lower().rstrip('s')
    if any((m.group(4).lower() != 時單 or m.group(2).lower().rstrip('s') != U for m in 率們)):
        return None
    行們, 說, 位 = ([], [], set())
    for i, m in enumerate(率們):
        a = max(本.rfind('.', 0, m.start()), 本.rfind(',', 0, m.start()), 本.rfind(' while ', 0, m.start()), 本.rfind(' and ', 0, m.start()))
        b = min([x for x in (本.find('.', m.end()), 本.find(',', m.end()), 本.find(' while ', m.end()), 本.find(' and ', m.end())) if x >= 0] or [len(本)])
        段 = 本[max(0, a):b]
        進, 出 = (bool(_進.search(段)), bool(_出.search(段)))
        if 'into' in 段.lower() and 出 and (not re.search('\\bout\\b|\\bdrain|\\bleak', 段, re.I)):
            出 = False
        if 進 == 出:
            return None
        r = _F(m.group(1))
        行們.append(f"t1 移轉({('外 -> 缸' if 進 else '缸 -> 外')}, 水, r{i}={_串(r)} * t)")
        說.append(f"{('進' if 進 else '出')} {_串(r)} {U}/{時單}")
        位.add(m.start(1))
    起們 = [m for m in re.finditer('(\\d[\\d,.]*)\\s+' + _液, 本, re.I) if m.start(1) not in 位]
    if len(起們) != 1:
        return None
    V = _F(起們[0].group(1))
    mq = re.search('\\bhow (?:many ' + _時 + '|long)\\b.*?\\b(?:holds?|reach(?:es)?|ha(?:ve|s)|contains?|be at|gets? to|fill(?:ed)? (?:up )?to)\\s+(\\d[\\d,.]*)\\s+(' + _液 + ')', 問, re.I)
    mv = re.search('\\bhow (?:much water|many ' + _液 + ')\\b.*?\\b(?:after|in) (\\d[\\d,.]*) ' + _時, 問, re.I)
    if mq and (not mq.group(1) or mq.group(1).lower() == 時單) and (mq.group(3).lower().rstrip('s') == U):
        尾 = [f't1 量(缸, 水, x2={_串(_F(mq.group(2)))})', '問 t']
        說.append(f'問 到 {mq.group(2)} {U} 要多久')
    elif mv and mv.group(2).lower() == 時單:
        尾 = [f't1 經過(0, 水)', '問 缸.水 @ t1']
        尾 = [f'量 t = {_串(_F(mv.group(1)))}'] + 尾[1:]
        說.append(f'問 {mv.group(1)} {時單} 後的量')
    else:
        return None
    表 = '\n'.join(['名 缸 = tank ; 容器', f'名 水 = {U} ; 可分', *([] if 尾[0].startswith('量 t') else ['量 t = ?']), *(尾[:1] if 尾[0].startswith('量 t') else []), f't0 量(缸, 水, x1={_串(V)})', *行們, *(尾[:-1] if not 尾[0].startswith('量 t') else []), 尾[-1]])
    return (表, f"起量 {_串(V)} {U}；{'、'.join(說)}")

def 解(q):
    r = 事實表(q)
    if not r:
        return None
    表, 說 = r
    import 因果模擬 as CS
    結 = CS.模擬(表)
    if len(結) != 1 or 結[0].get('判') != '答' or 結[0].get('值') is None:
        return None
    值 = Fraction(str(結[0]['值']))
    if 值 < 0:
        return None
    return {'值': 值, '過程': [f'短句：（進出到量·概念積木）{說}', '事實表（交 因果模擬 聯立）：' + '｜'.join(表.splitlines()[2:]), *[f'推導：{x}' for x in (結[0].get('鏈') or [])[:6]], f'答：{_串(值)}']}
