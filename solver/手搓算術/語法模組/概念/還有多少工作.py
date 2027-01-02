# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
import re
_數 = re.compile('\\d+(?:\\.\\d+)?(?:/\\d+)?')

def 是工作(名: str) -> bool:
    from 讀者寫行 import 字表
    from 詞形 import 單
    return 單(str(名).lower().replace('·', ' ').split()[-1]) in {單(w) for w in 字表()['做完就少一件']['物']}

def _做完了(f, 物, 看) -> bool:
    from 基本.查 import 用處的字
    from 詞形 import 單
    from 讀者寫行 import 字表
    做完 = {*字表()['做完就少一件']['動'], *用處的字('做完')}
    原 = lambda w: 看.原形(str(w).strip('"').split('·')[0].split()[0].lower())
    if f[0] == '份' and len(f) == 7:
        return f[4] == 物 and 原(f[5]) in 做完 and bool(_數.fullmatch(str(f[6])))
    return f[0] == '做量' and 原(f[4]) in 做完 and bool(_數.fullmatch(str(f[6]))) and (單(str(f[5]).lower()) == 單(看.叫(物).lower()))

def 做完的(f, 提過: dict) -> bool:
    from 基本.查 import 用處的字
    from 詞形 import 動詞原形
    字 = str(f[5] if f[0] == '份' else f[4] if f[0] == '做量' else '').strip('"').split('·')[0].split(' ')[0].lower()
    物 = 提過[f[4]].字 if f[0] == '份' and f[4] in 提過 else str(f[5]) if f[0] == '做量' else ''
    if f[0] == '份' and 物 and (__import__('字義').變成別的表().get(物.lower().split()[-1]) == (動詞原形(字) or 字)):
        return True
    return bool(字 and 物) and (動詞原形(字) or 字) in 用處的字('做完') and 是工作(物)

def 做完的工時(事們: list, 要: list, 看):
    from 事實_做量 import 是哪種單位
    from 事實種類 import 分不清, 題目沒說
    from 基本.查 import 用處的字
    from 詞形 import 單
    做完 = {*用處的字('做完')} - {'do'}
    if 看.同問 or (要[0] == '鐘差' and str(要[-1]) != '-x') or (要[0] == '做量' and str(要[6]) != 'x') or (要[0] not in ('鐘差', '做量')):
        return None
    動 = next((w for 格, _, w in 看.文們(要) if 格 == '依' and 看.原形(w.lower()) in 做完), '')
    位 = str(要[-2] if 要[0] == '鐘差' else 要[5])
    if not 動 or 是哪種單位(位) != '時':
        return None
    久 = [f for f in 事們 if f[0] == '做量' and f[3] == '無' and (not str(f[1]).endswith('共')) and (是哪種單位(f[5]) == '時') and _數.fullmatch(str(f[6]))]
    一件 = [f for f in 事們 if len(久) == 1 and f[0] == '做量' and (f[3] == '無') and (str(f[6]) == '1') and (str(f[1]).split('.')[0] == str(久[0][1]).split('.')[0]) and (f[4] == 久[0][4]) and (f is not 久[0]) and 是工作(f[5])]
    if len(一件) != 1:
        return None
    物們 = [h for h in 看.提過 if 單(看.叫(h).lower()) == 單(str(一件[0][5]).lower())]
    完 = [f for f in 事們 if any((_做完了(f, h, 看) for h in 物們))]
    有 = [f for f in 事們 if f[0] == '量' and f[4] in 物們]
    乘好 = [f for f in 事們 if f[0] == '做量' and re.sub('整*共$', '', str(f[1])) in {g[1] for g in 久} and (f not in 久)]
    if [f for f in 事們 if f not in 完 and f not in 有 and (f not in 久) and (f not in 一件) and (f not in 乘好)] or len(完) > 1:
        return None
    誰 = 要[3] if 要[0] == '做量' else '無'
    if not 完 or (誰 != '無' and 完[0][0] == '做量' and (完[0][3] != 誰)):
        raise 分不清(題目沒說(f'做完幾件 {單(str(一件[0][5]))}，沒說'))
    f = 完[0]
    出, 新問 = (['做量', f'{f[1]}乘', 't0', 誰, 動, 久[0][5], str(F(str(f[6])) * F(str(久[0][6])))], ['做量', *要[1:3], 誰, 動, 位, 'x'])
    看.抄來源(久[0], 出, '做', '')
    看.抄來源(要, 新問, '做')
    看.記下(f'做完的 {f[6]} 件 × 一件 {久[0][6]} {久[0][5]} 是 {出[6]}', f'算進去 {f[1]} {久[0][1]}：只算做完的那幾件')
    看.弄完了 = {*getattr(看, '弄完了', ()), *(g[1] for g in 事們)}
    return ([出], 新問)

def 換(事們: list, 要: list, 看) -> tuple:
    if (完工 := 做完的工時(事們, 要, 看)) is not None:
        return 完工
    from 事實_做量 import 是哪種單位
    from 事實種類 import 分不清, 題目沒說
    from 詞形 import 單
    原要 = 要
    if 要[0] == '做量' and 要[3] == '無' and (str(要[6]) == 'x') and (看.原形(str(要[4])) == 'work') and (len(要) == 7) and (名 := [h for h in 看.提過 if 單(看.叫(h).lower().split(' of ')[0]) == 單(str(要[5]).lower())]):
        要 = ['量', *要[1:3], '那裡', 名[-1], 'x']
    if 要[0] != '量' or str(要[5]) != 'x' or len(要) > 6 or 看.同問 or (要[4] not in 看.提過):
        return (事們, 原要)
    有 = [f for f in 事們 if f[0] == '量' and f[4] in 看.提過 and _數.fullmatch(str(f[5]))]
    問工時 = 原要[0] == '做量' and 看.原形(str(原要[4])) == 'work' or (原要[0] == '量' and 看.叫(原要[4]).lower().endswith(' of work'))
    if not 有 and 問工時 and (len(事們) == 2) and all((f[0] == '做量' and f[3] == '無' for f in 事們)) and [f for f in 事們 if str(f[6]) == '1' and 是哪種單位(f[5]) != '時'] and [f for f in 事們 if 是哪種單位(f[5]) == '時']:
        raise 分不清(題目沒說('只說一件要多久，沒說有幾件'))
    if len(有) != 1:
        return (事們, 原要)
    件 = 有[0]
    完 = [f for f in 事們 if _做完了(f, 件[4], 看)]
    if (完 or not 問工時) and (not 是工作(看.叫(件[4]))):
        return (事們, 原要)
    久 = [f for f in 事們 if f[0] == '做量' and f[3] == '無' and (not str(f[1]).endswith('共')) and (是哪種單位(f[5]) == '時') and _數.fullmatch(str(f[6]))]
    一件 = [f for f in 事們 if f[0] == '做量' and f[3] == '無' and (單(str(f[5]).lower()) == 單(看.叫(件[4]).lower())) and (str(f[6]) == '1') and any((str(f[1]).split('.')[0] == str(g[1]).split('.')[0] and f[4] == g[4] for g in 久))]
    if 問工時 and len(久) == 1 and (not 一件) and [f for f in 事們 if f[0] == '做量' and str(f[6]) == '1' and (str(f[1]).split('.')[0] == str(久[0][1]).split('.')[0])]:
        raise 分不清(題目沒說(f'{看.叫(件[4])} 一件要多久，沒說'))
    乘好 = [f for f in 事們 if f[0] == '做量' and re.sub('整*共$', '', str(f[1])) in {g[1] for g in 久} and (f not in 久)]
    if [f for f in 事們 if f is not 件 and f not in 完 and (f not in 久) and (f not in 一件) and (f not in 乘好)] or len(完) > 1:
        return (事們, 原要)
    剩 = '剩下' in 看.問法
    if 要[4] == 件[4]:
        倍, 物 = (F(1), 件[4])
        if not 剩 or not 完:
            return (事們, 原要)
    elif 是哪種單位(看.叫(要[4]).lower().split(' of ')[0]) == '時' and len(久) == len(一件) == 1:
        位 = 是哪種單位(看.叫(要[4]).lower().split(' of ')[0], True)
        倍, 物 = (F(str(久[0][6])) * F(是哪種單位(久[0][5], True)[1]) / F(位[1]), 要[4])
        if 完 and (not 剩) and ('合計' in 看.問法):
            看.弄完了, 完 = ({*getattr(看, '弄完了', ()), *(f[1] for f in 完)}, [])
        elif 完 and (not 剩) and 問工時:
            raise 分不清('問的是全部幾小時，還是剩下的，沒說')
        elif 完 and (not 剩):
            return (事們, 原要)
    else:
        return (事們, 原要)
    依 = f' × {久[0][1]}' if 倍 != 1 else ''
    主 = 件[3]
    出 = [['量', f'{件[1]}乘', 't0', 主, 物, str(F(str(件[5])) * 倍)]]
    看.抄來源(件, 出[0], '持有')
    for f in 完:
        出.append(['移轉', f'{f[1]}乘', 't1', 主, '外', 物, str(F(str(f[6])) * 倍)])
        看.抄來源(f, 出[-1], 'finish', '')
        看.後來 = max(getattr(看, '後來', 0), 1)
    看.記下(f'{件[1]}{依} 有 {出[0][5]}' + ''.join((f'、{f[1]}{依} 做完 {g[6]}' for f, g in zip(完, 出[1:]))), '每件一樣久，做完的拿開')
    看.弄完了 = {*getattr(看, '弄完了', ()), *(f[1] for f in (*完, *久, *一件))}
    新問 = ['量', 要[1], 't1' if 完 else 't0', 主, 物, 'x']
    看.抄來源(要, 新問, '持有')
    return (出, 新問)
