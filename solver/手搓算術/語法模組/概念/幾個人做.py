# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 螺旋語 as 語
from 事實種類 import 分不清
from 整理_做多少工作 import 是每人
_數 = re.compile('\\d+(?:\\.\\d+)?(?:/\\d+)?')

def _每人們(事們, 要, 看) -> list:
    寫好 = [f for f in 事們 if f[0] == '做率' and 是每人(看.角色(f))]
    說了 = {g[4] for g in 看.同問 if g[0] == '量'} | ({要[4]} if 要 and 要[0] == '量' else set())
    return 寫好 or [f for f in 事們 if f[0] == '做率' and f[3] in 說了 and _數.fullmatch(str(f[7])) and (_多(f, f[3], 看) is False)]

def _多(f, 誰, 看):
    句 = int(str(f[1])[1:].split('.')[0])
    return next((x.多 for n, xs in 看.帳.提到們 if n == 句 for x in xs if x.號 == 誰), None)

def _原來的(f, 看) -> set:
    return {w for 格, _, 字 in 看.文們(f) if 格 == '依' for w in 字.split()}

def _問幾個(誰, 要, 看):
    們 = [g for g in 看.同問 if g[0] == '量' and g[4] == 誰 and _數.fullmatch(str(g[5]))]
    if len(們) == 1:
        原問 = ' '.join((d['原問句'] for d in 語.取欄([x for x in 看.帳.行們 if isinstance(x, str)], '問法')))
        if 原問 and str(們[0][5]) not in 原問 and any((f[0] == '移轉' and f[3] == '外' and (f[5] == 誰) for f in (看.換(g, 看.帳.填) for g in 看.帳.事實))):
            raise 分不清(f'後來的 {看.叫(誰)} 做多快，沒說')
        看.同問 = [g for g in 看.同問 if g is not 們[0]]
        return (F(str(們[0][5])), True)
    return (F(1), True) if _多(要, 誰, 看) is False else (None, False)

def _那件要多久(事們: list, 要: list, 看) -> tuple:
    from 事實_做量 import 是哪種單位
    if 要[0] != '做量' or str(要[6]) != 'x' or 是哪種單位(要[5]) != '時' or (看.原形(str(要[4])) != 'take') or 看.同問:
        return (事們, 要)
    做 = [f for f in 事們 if f[0] in ('做量', '做率')]
    末 = 做[-1] if 做 else None
    if not 末 or 末[0] != '做量' or '+' not in 末[3] or (是哪種單位(末[5]) == '時') or (not _數.fullmatch(str(末[6]))) or any((f is not 末 and str(f[1]).split('.')[0] == str(末[1]).split('.')[0] for f in 做)):
        return (事們, 要)
    新 = [*要[:3], 末[3], 末[4], *要[5:]]
    看.抄來源(要, 新, '做·合計')
    看.同問 = [末]
    return ([f for f in 事們 if f is not 末], 新)

def _另外說做多久(事們: list, 要: list, 看) -> tuple:
    import 時間速度讀者
    from 事實_做量 import 是哪種單位
    if 看.同問 or 要[0] not in ('量', '移轉', '做量') or str(要[-1]) != 'x' or (要[0] == '做量' and 是哪種單位(要[5]) == '時'):
        return (事們, 要)
    from 基本.查 import 動作類
    from 詞形 import 單
    物, 號 = (單(str(要[5] if 要[0] == '做量' else 看.叫(要[-2])).lower()), lambda f: str(f[1]).split('.')[0])
    快, 做的 = ({}, [f for f in 事們 if f[0] in ('做量', '做率')])
    for f in 做的:
        if 單(str(f[5]).lower()) == 物 and _數.fullmatch(str(f[-1])) and (f[0] == '做率' or any((g[0] == '做量' and 號(g) == 號(f) and (g[3] == f[3]) and (是哪種單位(g[5]) == '時') for g in 做的))):
            快.setdefault(f[3], []).append(f)
    說 = {看.原形(f[4]) for 們 in 快.values() for f in 們}
    久們 = [f for f in 做的 if f[0] == '做量' and 是哪種單位(f[5]) == '時' and (not any((號(g) == 號(f) and (g[0] == '做率' or 是哪種單位(g[5]) != '時') for g in 做的)))]
    if len(久們) != 1 or len(說) != 1 or any((len(x) > 1 for x in 快.values())) or any((f[0] not in ('做量', '做率', '做流') and (not (f[0] == '移轉' and str(f[6]).startswith('⟨'))) for f in 事們)):
        return (事們, 要)
    久, 動 = (久們[0], 說.pop())
    if '照平均' in 看.角色(久).split('·') or any((f[0] == '做率' and g[0] == '做量' and (號(g) == 號(f)) and (是哪種單位(g[5]) == '時') for f in 做的 for g in 做的)):
        return (事們, 要)
    誰們, 怎麼 = (set(久[3].split('+')), 看.原形(久[4]))
    if 誰們 != set(快) or not (怎麼 == 動 or (動作類(動) != '移動' and 時間速度讀者.是在做工([怎麼])) or (怎麼 == 'run' and (not any((看.帳.提過[x].類 == '人' for x in 誰們))))):
        return (事們, 要)
    問的 = {看.原形(w) for 格, _, w in 看.文們(要) if 格 in ('依', '動')} | {看.原形(x) for x in 看.角色(要).split('·')}
    if 動 not in 問的 or (要[0] == '移轉' and 要[4] not in (久[3], '那裡')) or (要[0] == '做量' and set(str(要[3]).split('+')) != 誰們):
        return (事們, 要)
    新 = ['做量', *要[1:3], 久[3], next(iter(快.values()))[0][4], next(iter(快.values()))[0][5], 'x']
    看.抄來源(要, 新, '做·合計' if len(誰們) > 1 else '做')
    看.同問 = [久]
    看.記下(f"{(看.叫(久[3]) if len(誰們) == 1 else '他們')} 做了 {久[6]} {久[5]}", '問的就是這段時間做的')
    return ([f for f in 事們 if f is not 久 and f[0] in ('做量', '做率')], 新)

def _一件的幾分之幾(事們: list, 要: list, 看) -> list:
    from 事實_做量 import 是哪種單位
    if 要[0] != '做量' or str(要[6]) != 'x' or 要[5] != 'parts' or any((f[0] in ('做量', '做率') and f[5] == 要[5] for f in 事們)):
        return 要
    說到 = {x.字 for n, xs in 看.帳.提到們 if n == int(str(要[1])[1:].split('.')[0]) for x in xs}
    件 = {f[5] for f in 事們 if f[0] == '做量' and str(f[6]) == '1' and (是哪種單位(f[5]) != '時') and (f[5] in 說到) and (看.原形(str(要[4])) in (看.原形(str(f[4])), 'do'))}
    if len(件) != 1:
        return 要
    新 = [*要[:5], 件.pop(), *要[6:]]
    看.抄來源(要, 新, '·'.join(看.角色(要).split('·')))
    return 新

def _每個各(要, 表, 同問, 看):
    if 要[0] not in ('移轉', '做量', '量') or str(要[-1]) != 'x' or len(同問) != 1 or (同問[0][0] != '量') or (not _數.fullmatch(str(同問[0][5]))):
        return None
    群 = 同問[0][4]
    if 群 not in 要[3:6]:
        return None
    from 事實種類 import 攤
    每 = [f for f in 表 if f[0] == '移轉' and 群 in f[3:5] and ('每個' in 攤(f)) and (f[3:6] == 要[3:6]) or (f[0] == '率' and f[4] == 群 and (要[0] == '做量'))]
    每 = 每 or [f for f in 表 if f[0] == '率' and 同問[0][1] in f[7:] and (群 in f[7:])]
    每 = 每 or [f for f in 表 if f[0] == '率' and str(f[1]).endswith('每') and (f[7:8] == [群]) and any((g[0] == '移轉' and g[3:6] == 要[3:6] and (g[6] == f[3]) for g in 表))]
    return (每[0], 同問[0]) if len(每) == 1 else None

def 問那幾個(要, 表, 同問, 看) -> bool:
    return _每個各(要, 表, 同問, 看) is not None

def _換成那幾個(事們: list, 要: list, 看) -> tuple:
    if not (有 := _每個各(要, 事們, 看.同問, 看)):
        return (事們, 要)
    每, 問 = 有
    看.記下(f'每個 {看.叫(問[4])} 一樣', f'問的是 {問[5]} 個：乘上去')
    if 每[0] == '率' and str(每[1]).endswith('每'):
        看.同問 = []
        return ([[*f[:4], 問[5], *f[5:]] if f is 每 else f for f in 事們], 要)
    事們 = [f for f in 事們 if not (f[0] == '量' and f[4] == 問[4])]
    if 每[0] == '移轉':
        新 = [*[x for x in 每 if not (isinstance(x, list) and x[:2] == ['性質', '共幾個'])], ['性質', '共幾個', f'"{問[5]}"']]
        return ([新 if f is 每 else f for f in 事們], 要)
    看.同問 = []
    if 要[0] != '做量':
        return ([*事們, 問], 要)
    物 = 每[5]
    新問 = ['量', 要[1], 要[2], '那裡', 物, 'x']
    看.抄來源(要, 新問, '持有')
    __import__('事實_率').算過了(看, 每[1])
    裡 = ['量', f'{問[1]}裡0', 每[2], '那裡', 物, 每[3]]
    看.抄來源(問, 裡, '持有')
    return ([*事們, *([裡] if 問[1] in 每[7:] and (not any((f[0] == '量' and f[4] == 物 for f in 事們))) else [] if 問[1] in 每[7:] else [問])], 新問)

def _一起做同一件(事們: list, 要: list, 看) -> None:
    件 = [g for g in 看.同問 if g[0] == '做量' and g[3] == 要[3] and ('整件' in 看.角色(g).split('·'))]
    if 要[0] != '做量' or '+' not in str(要[3]) or (not 件) or ('合計' in 看.角色(要).split('·')):
        return
    各 = [f for f in 事們 if f[0] == '做量' and f[3] in 要[3].split('+') and (f[5] == 件[0][5])]
    if {f[3] for f in 各} != set(要[3].split('+')):
        return
    if 看.原形(str(件[0][4])) in ('read', 'watch', 'learn', 'study', 'memorize'):
        raise 分不清('是一起做，還是每個人都做一遍，沒說')
    看.抄來源(要, 要, 看.角色(要) + '·合計')

def 換人數(事們: list, 要: list, 看) -> tuple:
    事們, 要 = _換成那幾個(事們, 要, 看)
    事們, 要 = _另外說做多久(*_那件要多久(事們, 要, 看), 看)
    要 = _一件的幾分之幾(事們, 要, 看)
    _一起做同一件(事們, 要, 看)
    每 = _每人們(事們, 要, 看)
    if not 每:
        return (事們, 要)
    if (問 := _問幾人(要, 事們, 看)):
        return ([f for f in 事們 if (f[0] != '量' or f[4] != 要[4]) and f[1] not in _原來的(問[0], 看)], 要)
    淨 = [f for f in 事們 if f not in 每 or not 是每人(看.角色(f))]
    這 = [f for f in 每 if f[3] == 要[3]] if 要[0] in ('做量', '做率') else []
    if len(這) != 1:
        return (淨, 要)
    筆 = 這[0]
    幾個, 說了 = _問幾個(筆[3], 要, 看)
    原 = _原來的(筆, 看)
    人們 = [g for g in 事們 if g[0] == '量' and g[4] == 筆[3]]
    if not 說了 or any((g[1] in 原 and F(str(g[5])) == 幾個 for g in 人們)):
        if len(人們) > 1 or any((g[0] == '移轉' and g[5] == 筆[3] for g in 事們)):
            raise 分不清(f'{看.叫(筆[3])} 後來不是原來那幾個，問的是幾個人做沒說')
        return (淨, 要)
    一起 = ['做率', f'{筆[1]}一起', *筆[2:7], str(F(str(筆[7])) * 幾個)]
    看.抄來源(筆, 一起, '做')
    看.記下(f'一個 {看.叫(筆[3])} 每 {筆[6]} {筆[7]} {筆[5]}', f'問的是 {幾個} 個：乘上去')
    看.__dict__.setdefault('乘過幾隻', {})[一起[1]] = 筆[3]
    return ([*(f for f in 淨 if f is not 筆 and f[1] not in 原 or f[0] == '量'), 一起], 要)

def _問幾人(要, 事們, 看, 同問=None):
    from 事實_做量 import 是哪種單位
    if 要[0] != '量' or str(要[5]) != 'x':
        return None
    同問 = 看.同問 if 同問 is None else 同問
    每 = [f for f in _每人們(事們, 要, 看) if f[3] == 要[4]]
    時 = [g for g in 同問 if g[0] == '做量' and g[3] == 要[4] and (是哪種單位(g[5]) == '時')]
    件 = [g for g in 同問 if g[0] == '做量' and g[3] == 要[4] and (是哪種單位(g[5]) != '時')]
    if len(每) != 1 or len(時) != 1 or len(件) != 1 or (len(同問) != 2) or (是哪種單位(件[0][5]) != 是哪種單位(每[0][5])):
        return None
    return (每[0], 件[0], 時[0])

def 問幾人(要, 事們, 看, 同問=None) -> bool:
    return _問幾人(要, 事們, 看, 同問) is not None

def 要幾人(要, 事們, 看) -> tuple:
    from 事實_做量 import 是哪種單位
    筆, 件, 時 = _問幾人(要, 事們, 看)
    倍 = F(是哪種單位(時[5], True)[1]) / F(是哪種單位(筆[6], True)[1])
    人 = F(str(件[6])) / (F(str(筆[7])) * F(str(時[6])) * 倍)
    式 = f'{件[6]} / ({筆[7]} * ({時[6]}) * ({倍}))'
    return (f'{式} + {-人 % 1}' if 人.denominator > 1 else 式, '')
