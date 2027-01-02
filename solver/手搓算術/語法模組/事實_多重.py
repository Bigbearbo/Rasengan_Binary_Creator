# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 同名
import 詞形
from 事實種類 import 一種, 登記, 題目沒說
_數 = re.compile('\\d+(?:\\.\\d+|/\\d+)?')

def _狀態(f, 看) -> str:
    from 概念.重 import 字 as 重的字
    字 = {w for 格, _, 文 in 看.文們(f) if 格 in ('主', '量', '處') for w in 文.lower().split()} | {*看.叫(f[3]).lower().split()}
    return '空' if 字 & {*重的字('空的')} else '滿' if 字 & {*重的字('裝滿的')} else ''

def _單位(f, 看) -> str:
    import 每塊加起來
    名 = 看.叫(f[4]) if f[0] == '量' and f[4] in 看.提過 else str(f[6]).strip('"') if f[0] == '量值' and f[5] == '重' else ''
    return 詞形.單(名.lower()) if 名 and ' of ' not in 名 and 每塊加起來.是重量(名) else ''

def _問的是重(看) -> bool:
    import 螺旋語 as 語
    from 概念.重 import 字 as 重的字
    重 = {*重的字('動'), *重的字('名')}
    return any((詞形.動詞原形(w) in 重 or w in 重 for d in 語.取欄(看.帳.行們, '問法') for w in re.findall('[a-z]+', d['原問句'].lower())))

def _只說裡面的(要, 全, 看) -> bool:
    if 要[0] not in ('量', '量值') or 要[3] not in 看.提過 or (not _問的是重(看)):
        return False
    import 每塊加起來
    說 = [看.叫(g[單]).lower() for g in 全 for 誰, 單 in ((3, 4),) * (g[0] in ('量', '裝載')) + ((4, 5), (3, 5)) * (g[0] == '率') if g[誰] == 要[3] and g[單] in 看.提過] + ['重' for g in 全 if g[0] == '量值' and g[3] == 要[3] and (g[5] == '重')]
    重們 = [名 for 名 in 說 if 名 == '重' or 每塊加起來.是重量(名.partition(' of ')[0])]
    return bool(重們) and all((' of ' in 名 and 名.partition(' of ')[2] not in 看.叫(要[3]).lower() for 名 in 重們))

def _合起來(要, 全, 看) -> tuple | None:
    部 = next((x[1:] for x in 要 if isinstance(x, list) and x[:1] == ['部']), [])
    出 = []
    for 格 in 部:
        誰, _, 單 = str(格).split('@')[0].partition('.')
        們 = [g for g in 全 if g[0] == '量' and g[3:5] == [誰, 單] and _單位(g, 看)]
        堆 = [g for g in 們 if 看.角色(g) == '算的']
        if not (們 := (堆 or 們)):
            return None
        if len(們) != 1 or not _數.fullmatch(str(們[0][5])) or (not 堆 and any((g[0] == '量' and g[4] == 誰 and (str(g[5]) != '1') for g in 全))):
            return None
        出.append(f'({們[0][5]})')
    return (' + '.join(出), '') if len(出) > 1 else None

def 算(要, 事們, 看) -> tuple | None:
    全 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[1] != 要[1] and 'x' not in map(str, g)]
    if 要[0] == '加總' and 'x' in map(str, 要):
        return _合起來(要, 全, 看)
    if 要[0] == '率' and str(要[3]) == 'x' and (not any((g[0] == '量' and g[4] == 要[4] for g in 看.同問))):
        堆 = [g for g in 全 if g[0] == '量' and g[3:5] == 要[4:6] and (看.角色(g) == '算的')]
        for g in 全 if len(堆) == 1 else []:
            if g[0] == '量' and g[4] == 要[4] and str(g[5]).isdigit():
                看.記下(f'{看.叫(g[4])} 有 {g[5]} 個', f'算進去 {g[1]}：一個多重乘上去')
        return (str(堆[0][5]), '') if len(堆) == 1 else None
    if _只說裡面的(要, 全, 看):
        return (None, 題目沒說(f'{看.叫(要[3])} 自己多重，沒說'))
    if 要[0] == '率' and str(要[3]) == 'x' and (len((幾 := [g for g in 看.同問 if g[0] == '量' and g[4] == 要[4] and str(g[5]).isdigit()])) == 1):
        一 = [g for g in 全 if g[0] == '量' and g[3:5] == 要[4:6] and _數.fullmatch(str(g[5])) and any((格 == '主' and 詞形.單(文.lower()) == 文.lower() for 格, _, 文 in 看.文們(g)))]
        頭 = lambda o: 詞形.單(看.叫(o).lower().split()[-1]) if o in 看.提過 else ''
        各 = [g for g in 全 if g[0] == '量' and g[4] == 要[5] and (頭(g[3]) == 頭(要[4])) and ({*看.叫(要[4]).lower().split()[:-1]} <= {*看.叫(g[3]).lower().split()})]
        if len({g[3] for g in 各}) > 1:
            return (' + '.join((str(g[5]) for g in 各)), '') if len(各) == len({g[3] for g in 各}) == int(幾[0][5]) and all((_數.fullmatch(str(g[5])) for g in 各)) else (None, 題目沒說(f'每個 {頭(要[4])} 不一樣，{幾[0][5]} 個是哪幾個沒說'))
        別塊 = [g for g in 全 if g[0] == '量' and g[4] == 要[5] and (g[3] in 看.提過) and (g[3] != 要[4]) and 同名.都叫(看.叫(要[4]), 看.叫(g[3]))]
        if len(一) == 1 and (not 別塊) and (not any((g[0] == '率' and g[4] == 要[4] for g in 全))):
            return (f'{一[0][5]} * {幾[0][5]}', '')
    if 要[0] not in ('量', '量值') or 'x' not in map(str, 要) or 要[3] not in 看.提過 or (not (單 := _單位(要, 看))):
        return None
    if (堆 := [g for g in 全 if 看.角色(g) == '算的' and g[0] == '量' and (g[3] == 要[3]) and (_單位(g, 看) == 單)]):
        return (str(堆[0][5]), '')
    比 = {g[5] for g in 全 if g[0] == '比較' and 要[3] in g[3:5] and (g[5] in 看.提過) and (詞形.單(看.叫(g[5]).lower()) == 單)} if 要[0] == '量值' else set()
    if len(比) == 1 and {看.提過[要[3]].類} & {'容器', '物品', '人', '動物'}:
        return (f'{要[3]}.{min(比)}@{要[2]}', '')
    尾 = lambda o: 詞形.單(看.叫(o).lower().split()[-1]) if o in 看.提過 else ''
    放進 = [g for g in 全 if g[0] == '移轉' and 尾(g[4]) == 尾(要[3]) and (g[3] not in 看.提過) or (g[0] == '移轉' and 尾(g[4]) == 尾(要[3]) and (看.提過[g[3]].類 == '人'))]
    動過 = any((g[0] in ('移轉', '取分', '份') and g not in 放進 for g in 全)) or len({g[5] for g in 放進}) != len(放進)
    這種 = [g for g in 全 if _單位(g, 看) and 尾(g[3]) == 尾(要[3])]
    重們 = {}
    for g in 這種:
        重們.setdefault(_狀態(g, 看), []).append(g)
    問 = _狀態(要, 看)
    if not 問 and (not {'空', '滿'} & {*重們}):
        裝的 = [g for g in 全 if g[0] in ('量', '裝載') and g[3] == 要[3] and any((h[0] == '率' and h[4] == g[4] and (詞形.單(看.叫(h[5]).lower()) == 單) for h in 全 if h[0] != '率' or h[5] in 看.提過))]
        return (None, 題目沒說('缺｜空的還是滿的｜題目兩種都說了')) if 重們 and 裝的 else None
    值 = lambda g: str(g[5] if g[0] == '量' else g[7])
    if {_單位(g, 看) for g in 這種} - {單}:
        return (None, '單位不一樣，還不會換')
    if any((len({值(g) for g in 們}) > 1 or not _數.fullmatch(值(們[0])) for 們 in 重們.values())) or 動過:
        return (None, '箱子裡的東西動過，那時候多重還不會算')
    裡們 = [g for g in 全 if g[0] in ('量', '裝載') and 尾(g[3]) == 尾(要[3]) and (not _單位(g, 看))] + [['量', *g[1:3], g[4], g[5], g[6]] for g in 放進]
    一個 = {g[4]: g for g in 全 if g[0] == '率' and g[5] in 看.提過 and (詞形.單(看.叫(g[5]).lower()) == 單) and _數.fullmatch(str(g[6]))}
    沒放在哪 = [g for g in 全 if g[0] == '量' and g[3] == '那裡' and (g[4] in 一個)] if not 裡們 else []
    裡們 = 裡們 or 沒放在哪
    裡 = ' + '.join((f'{g[5]} * {一個[g[4]][6]}' for g in 裡們)) if 裡們 and all((g[4] in 一個 and str(g[5]).isdigit() for g in 裡們)) else ''
    限 = [g for g in 全 if g[0] == '率' and ['性質', '上限'] in g and (尾(g[3]) == 尾(要[3])) and str(g[6]).isdigit()]
    if 問 == '滿' and len(限) == 1 and (限[0][5] in 一個) and ({g[4] for g in 裡們} <= {限[0][5]}):
        裡 = f'{限[0][6]} * {一個[限[0][5]][6]}'
    直 = lambda 哪: 值(重們[哪][0]) if 哪 in 重們 else ''
    if 問 and 問 in 重們:
        return (直(問), '')
    if not 問:
        return (None, 題目沒說('缺｜空的還是滿的｜問的箱子是空的還是裝了東西的，沒說')) if 裡們 or len(重們) > 1 else None
    if 問 == '滿' and 裡 and (底 := (直('空') or 直(''))):
        return (f'{底} + {裡}', '')
    if 問 == '空' and 裡 and 直('滿'):
        return (f"{直('滿')} - ({裡})", '')
    return (None, 題目沒說('裡面裝了幾個、一個多重，沒說齊' if 重們 else '箱子自己多重，沒說'))

@登記
class 多重(一種):
    名 = '多重'

    def 接手(self, 要, 事們, 看):
        return 算(要, 事們, 看) is not None

    def 找(self, 要, 事們, 看):
        return 算(要, 事們, 看)
