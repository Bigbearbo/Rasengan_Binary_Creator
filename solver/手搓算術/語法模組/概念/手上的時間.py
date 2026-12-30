# -*- coding: utf-8 -*-
import re
import 移轉字
import 詞形
from 事實種類 import 題目沒說

def _是手上的時間(句: str) -> bool:
    import 螺旋語 as 語
    import 基本
    from 基本.查 import 字的用處
    行們 = 基本.讀(句)
    動們, 角 = (語.取欄(行們, '動'), 語.取欄(行們, '角'))
    時們 = {d['號'] for d in 語.取欄(行們, '詞') if d['型別'] == '時間'}
    if len(動們) != 1 or not 移轉字.得失(動們[0]['原形']) or (not any((r['角色'] in ('受', '久') and r['誰'] in 時們 for r in 角))):
        return False
    又 = any((m['號'] in 時們 and '又一份' in 字的用處(m['修']) for m in 語.取欄(行們, '修')))
    return 又 or any((r['角色'] == '到' and r['號'] == 動們[0]['號'] for r in 角))

def 當東西(句: str) -> bool:
    return _是手上的時間(句)

def 還有幾個(要: list, 事們: list, 看):
    from 事實_做量 import 是哪種單位
    原 = lambda w: 看.原形(w.split()[0])
    if 要[0] != '做量' or str(要[6]) != 'x' or 原(要[4]) != 'have' or 看.同問 or (是哪種單位(要[5]) not in ('時', '長')):
        return None
    人, 種 = (要[3], 是哪種單位(要[5]))
    有, 變 = ([], [])
    for f in 事們:
        if f[0] == '做量' and f[3] == 人 and (是哪種單位(f[5]) == 種):
            向 = 移轉字.得失(原(f[4]))
            if 原(f[4]) == 'have':
                有.append(f)
            elif 向:
                變.append((f, '+' if 向 == '得' else '-', f[5], f[6]))
        elif f[0] == '移轉' and 人 in f[3:5] and (是哪種單位(看.叫(f[5])) == 種):
            變.append((f, '+' if f[4] == 人 else '-', 看.叫(f[5]), f[6]))
        elif f[0] == '量' and f[3] == 人 and (是哪種單位(看.叫(f[4]).split()[-1]) == 種):
            有.append([*f[:4], 'have', 看.叫(f[4]).split()[-1], *f[5:]])
    if not 變:
        return None
    if not 有:
        return (None, 題目沒說(f'{看.叫(人)} 本來有多少 {要[5]}，沒說'))
    前 = min((int(re.match('S(\\d+)', f[1])[1]) for f, *_ in 變))
    單們 = {是哪種單位(u, True) for u in [要[5], 有[0][5], *(u for _, _, u, _ in 變)]}
    if len(有) != 1 or int(re.match('S(\\d+)', 有[0][1])[1]) > 前 or len(單們) != 1 or (not all((re.fullmatch('[\\d./]+', str(n)) for n in [有[0][6], *(n for *_, n in 變)]))):
        return (None, f'{看.叫(人)} 的 {要[5]} 後來動過，算不清楚')
    return (' '.join([f'({有[0][6]})', *(f'{號} ({n})' for _, 號, _, n in 變)]), '')
_哪種 = re.compile('(?P<頭>\\b(?:\\d+|How many)(?: more)? (?P<單>[a-z]+)) (?:of (?P<甲>[a-z]+)(?: (?P<乙>[a-z]+))?|off\\b(?! (?:work|the)\\b))')

def _說哪種(m) -> str:
    import 文法部件
    if 文法部件.主型(詞形.單(m['單'])) != '時間':
        return None
    if not m['甲']:
        return 'off'
    if m['甲'] in ('that', 'this', 'the', 'his', 'her', 'their', 'its'):
        return ''
    return f"of {m['甲']}" if 文法部件.主型(m['甲']) == '時間' else f"of {m['甲']} {m['乙']}" if m['乙'] and 文法部件.主型(m['乙']) == '時間' else ''

def 照題(題: str) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    中 = [m for 句 in 句們 for m in _哪種.finditer(句) if _說哪種(m) is not None]
    種們 = {_說哪種(m) for m in 中} - {'off'}
    if not 中 or len(句們) < 2 or len(種們) > 1 or (not (種們 or re.search('\\b(?:has|have|had) \\d+ [a-z]+ off\\b', 句們[0]))) or ('' in 種們):
        return 題
    新 = ' '.join((_哪種.sub(lambda m: m[0] if _說哪種(m) is None else m['頭'] + m[0][len(f"{m['頭']} {_說哪種(m)}"):], re.sub('\\b(takes|took|take) (?=\\d+ [a-z]+ off\\b)', lambda m: {'takes': 'uses ', 'took': 'used ', 'take': 'use '}[m[1]], 句)) for 句 in 句們))
    return re.sub('\\b(How many [a-z]+) are left\\?$', lambda m: m[0] if not (誰 := re.match('([A-Z][a-z]+) (?:has|had)\\b', 新)) else f'{m[1]} does {誰[1]} have left?', 新)
