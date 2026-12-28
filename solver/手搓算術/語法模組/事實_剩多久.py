# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 單位換算
from 事實種類 import 一種, 登記, 題目沒說
_塊 = ('整', '過', '剩')

def _問哪塊(要, 看):
    依 = [w.lower() for 格, _, w in (看.文們(要) if 要[1] in 看.源們 else ()) if 格 == '依']
    if 要[0] == '鐘差' and str(要[7]) in ('x', '-x') and (要[4] in ('起', '止')) and (要[5] == '外'):
        return ('過' if 要[4] == '起' else '剩', 要[6].strip('"'), ('', 要[3]))
    if 要[0] == '量' and str(要[5]) == 'x' and ('剩下' in 看.問法) and (要[4] in 看.提過):
        單, _, 哪件 = 看.叫(要[4]).lower().partition(' of ')
        return ('剩', 單, (哪件 or ' '.join(依), ''))
    from 時間速度讀者 import 端, 說多久
    if 要[0] == '刻差' and 要[3] == '無' and ((要[5], 要[6]) == ('現', '外')) and any((端(看.原形(w)) == '起' for w in 依)):
        return ('過', 要[7].strip('"'), ('', 要[4]))
    if 要[0] != '做量' or str(要[6]) != 'x':
        return None
    動 = 看.原形(要[4])
    人 = 要[3] in 看.提過 and 看.提過[要[3]].類 in ('人', '組織', '動物') or '+' in 要[3]
    if '剩下' in 看.問法 or 端(動) == '止' or {'more', 'longer'} & {*依}:
        return ('剩', 要[5], ('', '' if 人 else 要[3]))
    return ('整', 要[5], ('', 要[3])) if 說多久(動) and (not 人) else None

def _收(要, 看):
    if not (問 := _問哪塊(要, 看)):
        return None
    from 時間速度讀者 import 端, 說多久
    端問 = 要[0] == '做量' and 端(看.原形(要[4])) == '止'
    哪塊, 單, (字, 號) = 問
    if not 單位換算.倍(單, 'minute'):
        return None
    有, 件, 誰們 = ({k: [] for k in _塊}, {號} - {'', '無'}, set())
    等 = 0
    for f in (看.換(f, 看.帳.填) for f in 看.帳.事實 if f[1] != 要[1] and f[0] != '早於'):
        if f[0] == '做' and any((g[0] == '做量' and g[1].split('.')[0] == f[1].split('.')[0] for g in 看.帳.事實)):
            continue
        多, 位 = (f[6], f[5]) if f[0] == '做量' else (str(f[7]).lstrip('-'), f[6].strip('"')) if f[0] == '鐘差' and f[4] in ('起', '止') and (f[5] == '外') else ('', '')
        倍 = 單位換算.倍(str(位), 單) if re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', str(多)) else None
        if not 倍 or (f[0] == '鐘差' and f[4] == '止' and str(f[7]).startswith('-')):
            return None
        值 = F(str(多)) * F(倍)
        if f[0] == '鐘差' and f[4] == '起' and (not str(f[7]).startswith('-')):
            等 += 值
            件 |= {f[3]}
            continue
        if f[0] == '鐘差':
            有['過' if f[4] == '起' else '剩'].append(值)
            件 |= {f[3]} - {'無'}
            continue
        if f[3] not in 看.提過:
            return None
        動 = 看.原形(f[4])
        if 看.提過[f[3]].類 in ('人', '動物') or (看.提過[f[3]].類 == '組織' and 動 not in ('last', 'run', *_排定())) or '·事' in 看.角色(f):
            有['過'].append(值)
            誰們.add(f[3])
        else:
            有['整' if 說多久(動) or 動 in ('run', *_排定()) else '過'].append(值)
            件.add(f[3])
    if 等 and 哪塊 == '剩' and 端問 and (not 有['過']) and (not 有['剩']) and (len(有['整']) == 1) and (len(件) == 1):
        return ('整', {'整': [], '過': [等], '剩': 有['整']})
    if 哪塊 == '整' and len(有['整']) == 1 and (len(件) == 1) and (not (等 or 有['過'] or 有['剩'])):
        return ('剩', {**有, '過': []})
    if 等 or len(件) > 1 or len(誰們) > 1 or 有[哪塊] or any((not 有[k] for k in _塊 if k != 哪塊)) or any((len(有[k]) > 1 for k in ('整', '剩'))) or (len(有['過']) > 1 and (not 誰們)):
        return None
    同字 = {*字.split()} & {*(看.叫(next(iter(件))).lower().split() if 件 else ())}
    return (哪塊, 有) if not 字 or 同字 or 字.split()[0] in ('the', 'it', 'that') else None

def _排定() -> set:
    from 概念.時刻和編號 import 字們
    return 字們('排定的動作')

@登記
class 剩多久(一種):
    名 = '剩多久'

    def 接手(self, 要, 事們, 看):
        return _收(要, 看) is not None

    def 找(self, 要, 事們, 看):
        哪塊, 有 = _收(要, 看)
        加 = [f'({x})' for k in _塊 if k != 哪塊 for x in 有[k]]
        if 哪塊 != '整' and sum(有['過'] + 有['剩']) > 有['整'][0]:
            return (None, 題目沒說('過的比整件事還久'))
        return ((' + ' if 哪塊 == '整' else ' - ').join(加), '')
    也問 = ('鐘差',)

    def 有得問(self, 行們):
        import 看表
        return any((f[0] == '鐘差' and f[4] == '止' for f in 看表.事實們(行們)))

    def 換問句(self, 問句):
        問 = 問句.strip().rstrip('?')
        單 = '(?P<單>minutes|hours|days|weeks)'
        m = re.fullmatch(f'(?i)how long (?:has|have) (?P<誰>it|the [a-z ]+?) been [a-z]+ing(?: on)? in {單}', 問) or re.fullmatch(f'(?i)how many {單} (?:has|have) (?P<誰>it|the [a-z ]+?) been [a-z]+ing(?: on)?', 問)
        return [f"x {m['單'].lower()}{('' if m['誰'].lower() == 'it' else ' of ' + m['誰'])} have passed."] if m else []
