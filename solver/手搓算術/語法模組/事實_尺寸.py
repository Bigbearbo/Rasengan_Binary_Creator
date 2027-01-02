# -*- coding: utf-8 -*-
from __future__ import annotations
import math
import re
import sys
from fractions import Fraction as F
import 因果模擬
import 尺寸句 as 法
import 數詞
import 文法部件
import 尺寸圖 as 圖
import 幾何排表 as 排表
import 螺旋語 as 語
import json
from functools import lru_cache
from pathlib import Path
from 概念 import 取整 as _取整
import 圍一圈問
import 比多大問
import 切成幾份
import 一塊地的兩格
import 形狀的邊
import 拼形狀
import 每塊加起來
from 基本 import 查
from 事實種類 import 一種, 分不清, 攤, 登記, 題目沒說
from 概念 import 相似形
_照形狀叫 = {*法.說尺寸的字('多邊'), *法.說尺寸的字('圓')}
_變 = ('長變', '寬變', '高變', '都變', '面積變', '體積變', '周長變')
_差 = ('面積差', '體積差', '周長差')
_哪種 = {*_差, *('形' + x for x in (*形狀的邊.形狀們, *(前 + w for w in _照形狀叫 for 前 in ('', 'regular_', 'equilateral_')))), '一條邊', '對應邊', '最長邊', '最短邊', '影長', '形長方', '形正方', '形正方體', '形箱', '不圍', '長', '寬', '高', '邊', '其他邊', '最後一邊', '每一邊', '周長', '面積', '剩面積', '底面積', '表面積', '沒蓋面積', '體積', '水深', '水量', '半徑', '直徑', '底', '圖長', '實長', '稜和', '環寬', '外長', '外寬', '外周長', '外面積', '幾分滿', '圍長', '缺口', '值', '空', '個數', '底周', '用量', '幾面', '塗面積', '圈數', '沿稜', '內環寬', *_變, '內長', '內寬', '內周長', '內面積', '股甲', '股乙', '斜邊', '上底', '下底', '腰', '對角甲', '對角乙', '大小'}
_份 = {'全部的', '剩下的'}
_裝 = {'水深', '水量', '體積', '幾分滿', '空'}
_線 = {'圖長', '實長'}
_地 = {'面積', '剩面積', '圍長'}

class 不接(Exception):
    pass
_自己 = {'尺寸', '佔', '圍', '切', '扣', '標號', '尺寸比', '尺寸合', '尺寸差'}

def _水(f, 看):
    return _幾桶水(看.叫(f[4])) if f[0] == '量' else ''

def _倒進的(要, 事們, 看):
    深 = [f for f in 事們 if f[0] == '尺寸' and f[4] == '水深']
    if 要[0] == '裝載' and 看.角色(要) == '也許滿' and (len(深) == 1):
        return ['尺寸', *要[1:3], 深[0][3], '水量', 單, 'x'] if (單 := _幾桶水(看.叫(要[4]))) else None
    if 要[0] != '移轉' or 要[3] != '外' or len(深) != 1 or any((f[0] != '尺寸' for f in 事們 if f[1] != 要[1])) or (not 看.動詞(要) in ('pour', 'add', 'put', 'use')):
        return None
    return ['尺寸', *要[1:3], 深[0][3], '水量', 單, 'x'] if (單 := _幾桶水(看.叫(要[5]))) else None

def _不圍的那邊(全: list, 看) -> list:
    出 = []
    for f in 全:
        if f[0] == '尺寸' and f[4] == '缺口' and (str(f[6]) == '0'):
            continue
        if f[0] != '尺寸' or f[4] != '不圍':
            出.append(f)
            continue
        if f[5] == '沒寫':
            if not any((g[0] == '尺寸' and g[4] == '不圍' and (g[5] != '沒寫') for g in 全)):
                raise 不接('說的是前面哪一邊，接不上')
            continue
        量 = [(g[4], g[5], F(g[6])) for g in 全 if g[0] == '尺寸' and g[4] in ('長', '寬', '邊') and re.fullmatch('\\d+(?:/\\d+)?', str(g[6]))]
        兩 = sorted((x for x in 量 if x[0] != '邊'), key=lambda x: x[2])
        if len({x[1:] for x in 量}) == 1 and (len(兩) == 2 or not 兩):
            選 = 量[0]
        elif len(兩) == 2 == len(量) and 兩[0][1] == 兩[1][1]:
            if f[5] == '邊':
                raise 不接(題目沒說('不用圍的是哪一邊，沒說'))
            選 = 兩[1] if f[5] == '長' else 兩[0]
        else:
            raise 不接('不用圍的那一邊有多長，還接不上')
        出 += [[*f[:4], '缺口', 選[1], str(選[2])]] * int(f[6])
    return sorted(出, key=lambda f: 1 if f[0] == '圍' else 2 if f[0] == '尺寸' and f[4] == '缺口' else 0)

def _還空著(要, 事們, 看):
    空間 = 要[0] == '量' and 要[4] in 看.提過 and (看.叫(要[4]).lower().split()[-2:] in (['of', 'space'], ['of', 'room']))
    if not 空間 and (要[0] != '裝載' or 看.角色(要).split('·')[0] not in ('還能裝', '空的')) or 要[3] not in 看.提過:
        return None
    量過 = {f[3] for f in 事們 if f[0] == '尺寸' and f[3] in 看.提過 and (_頭(看, f[3], f) == _頭(看, 要[3], 要))}
    if 要[3] not in 量過 and len(量過) != 1:
        return None
    要 = 要 if 要[3] in 量過 else [*要[:3], *量過, *要[4:]]
    原 = 看.叫(要[4]) if 空間 else next((字 for 格, _, 字 in 看.文們(要) if 格 == '物'), '')
    if not (單 := _幾桶水(原)):
        return None
    沒水 = not any((_水(f, 看) or (f[0] == '尺寸' and f[4] in ('水深', '水量', '幾分滿')) for f in 事們 if f[1] != 要[1]))
    還 = re.search('(?i)\\b(?:more|still|left|empty|remaining|additional|extra|now)\\b', _問的原句(看))
    return ['尺寸', *要[1:4], '體積' if 沒水 and (not 還) else '空', 單, 'x']

def _幾桶水(字: str) -> str:
    m = re.fullmatch('(?i)((?:cubic )?[a-z]+) of [a-z ]+', 字)
    if not m:
        return ''
    u = 法._記號(f'¿ {m[1]}')
    return m[1].replace(' ', '_') if len(u) == 1 and u[0][0] == '量' and u[0][2] and (u[0][2][3] == 3) else ''

def _倒幾桶(字: str) -> str:
    return _幾桶水(字) or '' if ' of ' in 字 else _幾桶水(f'{字} of water')

def _問多久(要) -> bool:
    return 要[0] == '做量' and 要[-1] == 'x' and ('時間' in 文法部件.型別(法._單數(str(要[5]).lower())))

def _問錢(要, 看) -> bool:
    return any((x in 看.提過 and 看.提過[x].類 == '錢' for x in 攤(要[3:])))

def _切的錢(要, 全, 看):
    切 = [f for f in 全 if f[0] == '切']
    價 = [f for f in 全 if f[0] == '率' and _問錢(f, 看) and (f[1].split('.')[0] != 要[1].split('.')[0])]
    底 = lambda f: f[7] if len(f) > 7 else f[4]
    if len(切) != 1 or len(價) != 1 or 要[0] != '率' or (not _問錢(要, 看)) or (切[0][4] not in 看.提過) or (底(價[0]) not in 看.提過) or (_頭(看, 底(價[0])) != _頭(看, 切[0][4])) or (要[4] != 底(價[0])) or (not re.fullmatch('\\d+(?:/\\d+)?', str(價[0][6]))):
        return None
    if any((f[0] not in ('尺寸', '切') and f is not 價[0] for f in 全)):
        return None
    幾塊 = F(str(_算(['尺寸', *要[1:3], 切[0][4], '個數', '沒寫', 'x'], [f for f in 全 if f is not 價[0]], 看)))
    if 幾塊.denominator != 1:
        raise 不接('用量：不是整數塊')
    return 幾塊 * F(str(價[0][6]))

def _率們(全, 看) -> list:
    import 圖量對接 as 接

    def 單(號):
        if 號 in 看.提過 and 看.提過[號].類 == '錢':
            return ('錢', 'dollar', 1)
        return 接._單位(re.sub('[·_]', ' ', 看.叫(號) if 號 in 看.提過 else 號).lower().split(' of ')[0])
    出 = []
    for f in 全:
        if f[0] == '率':
            上, 值, 底 = (f[5], f[6], f[4]) if len(f) == 7 else (f[5], f[6], f[7])
        elif f[0] == '做率':
            上, 底, 值 = (f[5], f[6], f[7])
        else:
            continue
        try:
            出.append((F(str(值)), 單(上), F(1), 單(底), f))
        except (接.不懂, ValueError):
            raise 不接('用量：這個率的單位接不上')
    return 出

def _是大小(u) -> bool:
    return u[0] == '長' or u[0] == '容'

def _有大小率(全, 看) -> bool:
    try:
        return any((_是大小(u) for r in _率們(全, 看) for u in (r[1], r[3])))
    except 不接:
        return False

def _用量(要, 全, 看):
    import 圖量對接 as 接
    import 螺旋語 as 語
    平的 = {_頭(看, f[3]) for f in 全 if f[0] == '尺寸' and f[3] in 看.提過 and (f[4] in ('長', '寬', '面積'))} - {_頭(看, f[3]) for f in 全 if f[0] == '尺寸' and f[3] in 看.提過 and (f[4] not in ('長', '寬', '面積'))}
    全 = [f for f in 全 if not (f[0] == '量' and f[3] in 看.提過 and (_頭(看, f[3]) in 平的) and (f[4] in 看.提過) and (f[4] not in 要))]
    率 = _率們(全, 看)
    if not any((_是大小(u) for r in 率 for u in (r[1], r[3]))) or any((f[0] in ('佔', '切', '扣') for f in 全)) or any((f[0] not in _自己 and (not any((f is r[4] or (f[0] in ('做流', '移轉') and r[4][0] == '做率' and (f[1].split('.')[0] == r[4][1].split('.')[0])) for r in 率))) for f in 全)):
        raise 不接('用量：沒有按大小算的率，或還有別的事')
    問 = ' '.join((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')))
    題 = ' '.join((x.lower() for x in 看.帳.行們[:next((i for i, x in enumerate(看.帳.行們) if x.startswith('問法')))]))
    略 = {*_用量略詞, *([要[5].lower()] if 要[0] in ('尺寸', '做量') else [])}
    字們 = [w.lower() for w in re.findall('[A-Za-z]{3,}', 問)]
    繞 = set(re.findall('[a-z]+', 題 + ' ' + 問.lower())) & {*法._詞['圍物'], 'fence', 'fencing', 'lap', 'around'} or any((g[0] == '圍' for g in 全))
    缺口 = [g for g in 全 if g[0] == '尺寸' and (g[4] == '缺口' or (g[4] in ('寬', '長') and g[3] in 看.提過 and 法.是缺口(_頭(看, g[3], g))))]
    塊們 = list(dict.fromkeys((g[3] for g in 全 if g[0] in ('尺寸', '尺寸比') and g[3] in 看.提過 and (g not in 缺口))))
    問集 = set(字們) | {法._單數(w) for w in 字們}
    大的, 小的 = (法.說多大的字(False), 法.說多大的字(True))
    多塊詞 = {'both', *大的, *小的} if len(塊們) >= 2 else set()
    if (缺 := [w for w in 字們 if w not in 略 | 多塊詞 and (法._單數(w) not in 法._詞['泛稱'] or 法._單數(w) == 'wall') and (法._單數(w)[:max(4, len(w) - 3)] not in 題)]):
        raise 不接(f"用量：問的「{'、'.join(缺)}」題目沒講過")
    缺 = 缺口
    指到 = [x for x in 塊們 if _頭(看, x) in 問集] or 塊們
    if len(指到) > 1:
        冠 = set(__import__('基本.查', fromlist=['用處的字']).用處的字('一個')) | {'the'}
        細 = [x for x in 指到 if set(_全名(看, x).split()) - 冠 <= 問集]
        if len(細) == 1:
            指到 = 細
    合模 = 'both' if 'both' in 字們 and len(指到) == 2 else 'max' if set(字們) & 大的 and len(指到) >= 2 else 'min' if set(字們) & 小的 and len(指到) >= 2 else ''
    if not 合模 and len(指到) != 1 or (_問多久(要) and _頭(看, 指到[0]) not in 問集):
        raise 不接('用量：是哪一塊')
    餘 = [g for g in 全 if g[0] in _自己]
    for 項 in 指到:
        if {g[4] for g in 餘 if g[0] == '尺寸' and g[3] == 項} & {'水深', '水量', '幾分滿'}:
            raise 不接('用量：裡面還裝著東西')

    def 單塊多大(目, 單):
        格 = {g[4] for g in 餘 if g[0] == '尺寸' and g[3] == 目}
        維 = 3 if 單[0] == '容' else 單[2]
        面 = [str(g[6]) for g in 餘 if g[0] == '尺寸' and g[4] == '幾面'] or (['6'] if re.search('(?i)\\b(?:all|six|6|entire|whole) (?:[a-z]+ )*(?:faces|surfaces?|outside|cube)\\b', 問) else [])
        正 = _頭(看, 目) == 'cube'
        if 維 == 2 and (正 or {'長', '寬', '高'} <= 格 or _頭(看, 目) in 法._詞['體']):
            不塗 = {w.lower() for g in 餘 if g[4] == '幾面' for 格名, _, w in 看.文們(g) if 格名 == '依'}
            if len(面) == 1 and 不塗 & {'top', 'bottom', 'base', 'lid'} and (not 正):
                return 拼形狀.幾面多大(目, 單[1], 餘, 看, sys.modules[__name__], int(面[0]), 不塗)
            if not 面 and '表面積' in 格:
                return F(_算(_當作問(目, '表面積', 'square_' + 單[1], 餘, 看), 餘, 看, True))
            if len(面) > 1 or (not 面 and (not 正)) or (面 and 面 != ['6'] and (not 正)):
                raise 不接('用量：是立體的，不知道貼哪幾面')
            餘面 = [g for g in 餘 if g[4] != '幾面']
            return F(_算(_當作問(目, '表面積', 'square_' + 單[1], 餘面, 看), 餘面, 看, True)) * int((面 or ['6'])[0]) / 6
        if 面:
            raise 不接('用量：說了貼幾面，這塊沒有好幾面')
        if 缺 and (維 != 1 or not 繞):
            raise 不接('用量：說了門多寬，問的不是圍一圈')
        if 缺:
            return F(_算(_當作問(目, '圍長', 單[1], 餘, 看), 餘, 看, True))
        if 維 == 1 and (not 繞) and (not 格 <= {'長', '實長'}):
            raise 不接('用量：按長度算，不知道是一邊還是一圈')
        性 = {1: '周長' if 繞 else '長', 2: '面積', 3: '體積'}[維]
        字 = {1: '', 2: 'square_', 3: 'cubic_'}[單[2]] + 單[1]
        return F(_算(_當作問(目, 性, 字, 餘, 看), 餘, 看, True))

    def 多大(_題, 單, _要):
        if not _是大小(單):
            raise 不接('用量：接不到大小')
        if not 合模:
            return 單塊多大(指到[0], 單)
        值們 = [單塊多大(x, 單) for x in 指到]
        if 合模 != 'both' and 值們.count(max(值們) if 合模 == 'max' else min(值們)) > 1:
            raise 不接('兩塊一樣大，分不出比較大的是哪一塊')
        return sum(值們) if 合模 == 'both' else max(值們) if 合模 == 'max' else min(值們)
    if 要[0] in ('率', '移轉') or 要[5] == 'dollars':
        單 = ('錢', 'dollar', 1)
    elif 要[5] == '沒寫':
        時 = [u for r in 率 for u in (r[1], r[3]) if u[0] == '時']
        if len(時) != 1:
            raise 不接('用量：答案用哪個單位沒說')
        單 = 時[0]
    else:
        單 = 接._單位(要[5].replace('_', ' '))
    try:
        得 = 接._求(單, 率, None, None, 多大)
    except 接.不懂 as e:
        raise 不接(f'用量：{e}')
    if 單[0] == '件' and 得.denominator != 1:
        raise 不接('用量：不是整數個')
    return 得
_用量略詞 = {'with', 'fill', 'how', 'much', 'many', 'long', 'what', 'cost', 'costs', 'total', 'the', 'will', 'would', 'did', 'does', 'his', 'her', 'its', 'their', 'pay', 'paid', 'spend', 'spent', 'for', 'entire', 'whole', 'dollars', 'money', 'she', 'they', 'take', 'all', 'was', 'are', 'needed', 'need', 'needs', 'one', 'lap', 'around', 'minutes', 'seconds', 'hours', 'cover', 'time', 'complete', 'full', 'put', 'once'}

def _塊(要, 事們, 看):
    物們 = [x for x in 攤(要[3:]) if x in 看.提過]
    return next((f for f in 事們 if f[0] == '切' and f[4] in 看.提過 and any((_頭(看, f[4]) == _頭(看, x) or _頭(看, x) == 'piece' or _全名(看, x).split(' of ')[0].split()[-1] in ('piece', 'pieces') for x in 物們))), None)

def _剩地(要, 看):
    return 要[0] == '量' and 要[4] in 看.提過 and (_頭(看, 要[4], 要) in ('area', 'space', 'land')) and ('剩下' in 看.帳.問法)
_格名 = {'尺寸': ('主',), '佔': ('整塊', '小塊'), '圍': ('物', '誰'), '扣': ('整塊', '小塊'), '切': ('整塊', '小塊'), '尺寸比': ('甲', '甲哪種', '乙'), '尺寸合': ('甲', '乙'), '尺寸差': ('甲', '乙')}

def _全名(看, 號, f=None):
    多邊們 = {g[3]: g[4][1:].replace('_', ' ') for g in 看.帳.事實 if g[0] == '尺寸' and g[4].startswith('形') and (g[4].split('_')[-1].lstrip('形') in _照形狀叫)}
    if 號 in 多邊們 and [w.split()[-1] for w in 多邊們.values()].count(多邊們[號].split()[-1]) == 1:
        return 多邊們[號]
    for g in ([f] if f else []) + 看.帳.事實:
        for 格, x in zip(_格名.get(g[0], ()), g[3:]):
            if x == 號 and (字 := next((w for 名, _, w in 看.文們(g) if 名 == 格), None)) and (字.lower() not in ('it', 'its', 'he', 'she', 'they')):
                return 字.lower()
    return 看.叫(號).lower()

def _頭(看, 號, f=None):
    return 法._單數(_全名(看, 號, f).split(' of ')[-1].split()[-1])

def _講過的(事們, 看):
    量過 = {f[3] for f in 事們 if f[0] == '尺寸'}
    事們 = [f for f in 事們 if not (f[0] == '佔' and f[5] == '整塊' and (f[3] in 看.提過) and (f[3] not in 量過) and (f[4] in 量過))]
    出, 小 = ({}, {_頭(看, f[4], f) for f in 事們 if f[0] in ('佔', '切') and f[4] in 看.提過})
    for f in 事們:
        for 號, 性 in [(f[3], f[4])] if f[0] == '尺寸' and f[4] not in ('環寬', '圍長', '缺口', '不圍', '圈數', '沿稜', '內環寬') else [(f[3], '面積')] if f[0] == '佔' else [(f[3], '高')] if f[0] == '量值' and f[5] == '高' else [(f[3], f[4]), (f[5], f[6])] if f[0] == '尺寸比' else []:
            if 號 in 看.提過:
                頭 = _頭(看, 號, f)
                舊 = 出.setdefault(頭, [號, 頭, f[1], set()])
                舊[2] = f[1]
                舊[3].add(性)
    return [x for x in 出.values() if x[1] not in 小]

def _候選(種, 事們, 看):
    們 = _講過的(事們, 看)
    if 種 == '線':
        return [x for x in 們 if x[3] & _線]
    們 = [x for x in 們 if not x[3] <= _線]
    體 = [x for x in 們 if x[1] in 法._詞['體'] or (x[1] in 法._圖形名 and 法._圖形名[x[1]] == '正方體')]
    if 種 == '裝':
        return 體 or [x for x in 們 if x[1] in ('pond', 'lake', 'pool', 'trough')]
    if 種 == '地':
        return [x for x in 們 if x not in 體 or x[1] in 法._詞['平的體']]
    if 種 == '多邊':
        return [x for x in 們 if x[1] in 法._詞['多邊']] or 們
    return 們
_變大小 = {'change.v.01', 'change.v.02', 'separate.v.01', 'separate.v.02', 'cut.v.01', 'remove.v.01', 'destroy.v.01', 'add.v.01'}

def 會改大小(動) -> bool:
    from 詞網帳 import wn
    import 補空格
    義 = [s for 字 in dict.fromkeys((補空格.動詞原形(動.lower()), 動.lower())) for s in wn.synsets(字, 'v')[:2]]
    if 義 and 義[0].lexname() == 'verb.creation' and (not _變大小 & {x.name() for p in 義[0].hypernym_paths() for x in p}):
        return False
    return not 義 or any((s.lexname() in ('verb.change', 'verb.weather') or _變大小 & {x.name() for p in s.hypernym_paths() for x in p} for s in 義))

class _有尺寸(一種):
    整句歸我 = 看同問 = True

    def 旁邊的人(self, 參, 代):
        return [] if 代 in 攤(參) else None

    def 可寫(self, 文們):
        from 基本.查 import 字的用處
        from 概念.邊變幾倍 import 幾倍
        import 詞形
        return {*(str(幾倍[原]) for 格, _, w in 文們 if 格 == '依' and (原 := (詞形.動詞原形(w.lower()) or w.lower())) in 幾倍), *_哪種, *_份, '整塊', '一部分', '沒寫', '圓周率', '地圖', '1', '另一個', '第1個', '第2個', *(w.replace(' ', '_') for 格, _, w in 文們 if 格 == '依'), *({'4', '5', '6'} if any((格 == '依' and ({'全部', '每一個'} & {*字的用處(w.lower())} or w.lower() in ('top', 'bottom', 'base', 'lid')) for 格, _, w in 文們)) else ())}

    def 入簿(self, 號, t, 參, 簿):
        pass

    def 不受影響(self, 要, 做們):
        格 = 要[4] if 要[0] == '尺寸' else 要[5] if 要[0] in ('尺寸合', '尺寸差') else ''
        return 格 in _哪種 - {*_差, '剩面積', '水深', '水量', '幾分滿', '圍長', '個數', '空', '值', '環寬', '缺口', '不圍', '圈數', '沿稜', '內環寬', *_變} and all((f[0] == '做' and (f[4] in ('is', 'are', 'was', 'were', 'has', 'have', 'had', '的') or not 會改大小(f[4])) for f in 做們))

    def 哪一類(self, 空, f):
        return '地'

    def 補(self, 空, f, 看):
        if 空['缺'] != '東西':
            return None
        if f[0] == '圍' and f[3] == 空['代號']:
            return ('外', '拿去圍的是哪一條，問剩多少的時候才看')
        句 = f[1].split('.')[0]
        if f[0] == '尺寸' and f[4] in ('剩面積', '塗面積') and (not 空['原字']):
            整 = {h[3] for h in (看.換(g, 看.帳.填) for g in 看.帳.事實) if h[0] == '佔' and h[5] == '整塊'}
            if len(整) == 1 and (那塊 := 整.pop()) in 看.提過:
                return {空['代號']: [(那塊, '挖掉一塊的就是它')]}
        候 = _候選(self.哪一類(空, f), [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[1].split('.')[0] != 句], 看)
        if f[0] == '尺寸' and 'x' in f and (f[4] in ('面積', '體積')) and (not 空['原字']) and (len(候) > 1) and ('合計' in 看.帳.問法):
            return ('外', '沒說哪一塊，問的是全部')
        候 = [x for x in 候 if not (f[0] == '佔' and f[5] == '整塊' and (x[0] == 看.換(f[4], 看.帳.填)))]
        if not 候:
            候 = _候選(self.哪一類(空, f), [g for g in 看.帳.事實 if g[1].split('.')[0] == 句 and int(g[1].split('.')[1]) < int(f[1].split('.')[1])], 看)
        if not 候 and f[0] == '佔' and (not 空['原字']) and ('x' not in f):
            return ('外', '沒有哪塊地可以佔，說的是它自己多大')
        if not 候 and (空['原字'].split('@')[0].lower() in ('it', 'its') or (f[0] == '尺寸' and f[4] == '邊' and (not 空['原字']))) and (len((只 := self.剛講的一件(int(句[1:]), 看))) == 1):
            return {空['代號']: [(只[0], '前一句只講了這一件有大小的東西')]}
        if not 候 and f[0] == '尺寸' and 空['原字']:
            候 = list(dict.fromkeys(((g[3], f'{g[1]} 講過它{g[5]}多少', g[1]) for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '量值' and g[5] == f[4] and (g[3] in 看.提過))))
            if len({x[0] for x in 候}) != 1:
                候 = []
        if not 候:
            return (None, f"{空['代號']} 補不上：{空['原字'] or '沒寫'}（前面沒有這種東西的尺寸）")
        if 空['原字'] and 'x' not in f:
            末 = max((int(x[2][1:].split('.')[0]) for x in 候))
            近 = [x for x in 候 if int(x[2][1:].split('.')[0]) == 末]
            候 = 近 if len(近) == 1 else 候
            if len(候) == 1:
                名們 = {tuple(_全名(看, g[3], g).split()) for g in 看.帳.事實 if g[0] == '尺寸' and g[3] in 看.提過 and (g[1].split('.')[0] != 句)}
                同種 = [n for n in 名們 if 法._單數(n[-1]) == 候[0][1] or (len(候[0][1]) == 1 and len(n[-1]) == 1)]
                if any((set(a) - set(b) and set(b) - set(a) for a in 同種 for b in 同種)):
                    return (None, f"{空['代號']} 補不上：{空['原字']}（同一種有好幾塊，沒說是哪一塊）")
        return {空['代號']: [(x[0], f'{x[2]} 講過它的尺寸') for x in 候]}

    @staticmethod
    def 剛講的一件(句號: int, 看) -> list:
        前 = [x for 號, 們 in 看.帳.提到們 if 號 == 句號 - 1 for x in 們]
        return list(dict.fromkeys((x.號 for x in 前 if x.類 not in ('人', '組織', '單位', '地方') and (not x.多) and (not 法.是圍物(x.字.lower().split()[-1])) and (法.單位單數(x.字.lower().split()[-1]) in 法._體面 | 法._圖形名.keys()))))

    def 變成(self, f, 看):
        if (整條 := _要剪的那條(f, 看)):
            return [整條]
        return [f] if 看.問 and f[0] == '尺寸' and (f[4] == '長') and ('+' in str(f[3])) and ('合計' in 看.帳.問法) else super().變成(f, 看)

    def 找(self, 要, 事們, 看):
        事們 = [f for f in 事們 if f[0] != '量' or 看.源們.get(f[1], ('',) * 3)[2] != '整理_水量']
        try:
            if (幾個 := _圍得幾個(要, 事們, 看)) is not None:
                return (str(幾個), '')
            if 要[0] == '尺寸' and 要[4] == '面積' and ('剩下' in 看.帳.問法) and (挖 := {f[3] for f in 事們 if f[0] == '佔' and f[5] == '整塊'}) and (要[3] in 挖 or (len(挖) == 1 and (not any((f[0] == '尺寸' and f[3] == 要[3] for f in 事們))))):
                要 = _當作問(要[3] if 要[3] in 挖 else min(挖), '剩面積', 要[5], 事們, 看)
            if (一共 := _新舊差(要, 事們, 看)) is not None or (一共 := _沿一邊幾塊(要, 事們, 看)) is not None or (一共 := _拼成方的(要, 事們, 看)) is not None or ((一共 := _拼起來多大(要, 事們, 看)) is not None) or ((一共 := _各塊加起來(要, 事們, 看)) is not None):
                return (str(一共), '')
            事們 = [f for f in 事們 if not (f[0] == '佔' and f[5] == '一部分')]
            if (幾張 := _貼滿幾張(要, 事們, 看)) is not None:
                return (str(幾張), '')
        except (不接, 排表.接不上, 法.不懂, 法.條件不夠) as e:
            return (None, 題目沒說(f'尺寸：{e}') if e.args and isinstance(e.args[0], 題目沒說) else f'尺寸：{e}')
        if (圍掉 := _圍掉的(要, 事們, 看)):
            try:
                return (str(_圍剩(要, 圍掉, 事們, 看)), '')
            except (不接, 排表.接不上, 法.不懂, 法.條件不夠) as e:
                return (None, 題目沒說(f'尺寸：{e}') if e.args and isinstance(e.args[0], 題目沒說) else f'尺寸：{e}')
        try:
            事們 = _水又倒進來(事們, 看)
        except 不接 as e:
            return (None, f'尺寸：{e}')
        if any((f[0] == '尺寸' and f[4] in _變 for f in 事們)):
            try:
                要, 事們 = _邊變了(要, 事們, 看)
            except 不接 as e:
                return (None, 題目沒說(f'尺寸：{e}') if e.args and isinstance(e.args[0], 題目沒說) else f'尺寸：{e}')
            if isinstance(要, F):
                return (str(要), '')
        要 = _塗的料(要, 事們, 看) or _扣掉門窗(要, 事們, 看) or _架子多長(要, 事們, 看) or 要
        if (車長 := __import__('整列通過').車多長(要, 事們, 看)) is not None:
            return (str(車長), '')
        if (變 := next((f for f in 事們 if f[0] == '做率' and (f[3] == 要[3] or str(f[3]).startswith('不明')) and (f[5].rstrip('s') == str(要[5]).rstrip('s'))), None)):
            return (None, f'尺寸：一直在變（{變[4]}），還不會算')
        事們 = [f for f in 事們 if not (f[0] == '尺寸' and str(f[4]).startswith('形'))]
        if not any((f[0] == '相似' for f in 事們)):
            事們 = [[*f[:4], '一條邊', *f[5:]] if f[0] == '尺寸' and f[4] == '對應邊' else f for f in 事們]
            要 = [*要[:4], '邊', *要[5:]] if 要[0] == '尺寸' and 要[4] == '對應邊' else 要
        if 要[0] == '尺寸' and 要[4] == '圍長' and (not any((f[0] == '圍' or (f[0] == '尺寸' and f[4] in ('圍長', '缺口', '圈數', '沿稜')) for f in 事們))) and any((f[0] == '尺寸比' and [要[3], '長'] in (f[3:5], f[5:7]) for f in 事們)):
            要 = [*要[:4], '長', *要[5:]]
        只說長 = {f[3] for f in 事們 if f[0] == '尺寸' and f[4] == '長' and (f[3] in 看.提過) and ('square' in _全名(看, f[3], f).split())} - {f[3] for f in 事們 if f[0] == '尺寸' and f[4] in ('寬', '高', '邊', '周長', '面積')}
        事們 = [[*f[:4], '邊', *f[5:]] if f[0] == '尺寸' and f[4] == '長' and (f[3] in 只說長) else f for f in 事們]
        if (鋪 := [f for f in 事們 if f[0] == '切' and 看.角色(f) == '鋪滿']) and '長' in (有格 := {f[4] for f in 事們 if f[0] == '尺寸' and f[3] == 鋪[0][3]}) and (not 有格 & {'寬', '邊', '面積', '周長'}):
            return (None, 題目沒說('要鋪的那塊有多寬，沒說'))
        門 = [f for f in 事們 if f[0] == '尺寸' and f[4] == '缺口']
        又說 = [f for i, f in enumerate(門) if any((g[3] == f[3] and str(g[6]) == str(f[6]) and (_單位(g[5])[1] == _單位(f[5])[1]) and (g[1].split('.')[0] != f[1].split('.')[0]) for g in 門[:i]))]
        事們 = [f for f in 事們 if not any((f is g for g in 又說))]
        要 = _指哪一塊(要, 事們, 看)
        try:
            事們 = _每邊都這樣(事們, 看)
        except 不接 as e:
            return (None, f'尺寸：{e}')
        try:
            得, 事們, 要 = 相似形.換(事們, 要, 看)
        except 分不清 as e:
            return (None, 題目沒說(f'相似：{e}') if isinstance(e.args[0], 題目沒說) else f'相似：{e}')
        if 得 is not None:
            return (str(得), '')
        if (比例 := {f[4]: f for f in 事們 if f[0] == '尺寸' and f[3] == '地圖'}):
            要, *事們 = (_圖上或實地(f, 比例) for f in [要, *事們])
        事們 = [['尺寸', *f[1:3], f[4], '面積', *f[5:]] if f[0] == '佔' and f[3] == '外' else f for f in 事們]
        量過 = {f[3] for f in 事們 if f[0] == '尺寸'} | {f[i] for f in 事們 if f[0] == '尺寸比' for i in (3, 5)}
        事們 = [f for f in 事們 if not (f[0] == '佔' and f[5] == '整塊' and (f[3] not in 量過) and (f[3] in 看.提過) and (f[4] == 要[3]))]
        if 要[0] == '尺寸' and 要[3] in 看.提過 and (_頭(看, 要[3], 要) in 法._詞['叫什麼都行']) and (not any((_頭(看, x) == _頭(看, 要[3], 要) for x in 量過 if x in 看.提過))) and (len((只 := {_頭(看, x) for x in 量過 if x in 看.提過})) == 1):
            要 = _當作問(next((x for x in 量過 if x in 看.提過)), *要[4:6], 事們, 看)
        if 要[0] == '尺寸' and any((格 == '主' and w.lower().startswith('other ') and (not 形狀的邊._是邊(w.split()[-1].lower())) and (w.split()[-1].lower() != 'side') for 格, _, w in 看.文們(要))) and (not any((f[0] == '尺寸比' or (f[0] == '份' and 'same' in str(f[5])) or (f[0] == '尺寸' and 'x' not in f and (f[3] == 要[3]) and {'second', 'other', 'another'} & {*看.叫(f[3]).lower().split()}) for f in [*事們, *看.帳.事實]))):
            return (None, 題目沒說('尺寸：另外那一個多大，沒說'))
        try:
            事們 = 每塊加起來.正方形的邊(事們, 看)
            if 要[0] == '尺寸' and 要[4] == '長' and (要[3] in 看.提過) and (看.叫(要[3]).lower().split()[-1] in ('side', 'edge')) and (not any((f[0] == '尺寸' and f[3] == 要[3] for f in 事們))) and (len((形 := {f[3] for f in 事們 if f[0] == '尺寸' and f[3] in 看.提過})) == 1):
                要 = _當作問(*形, '邊', 要[5], 事們, 看)
            if 要[0] == '尺寸' and 要[4] == '邊' and (要[3] in 看.提過) and (同形 := next((f for f in 事們 if f[0] == '尺寸' and f[3] == 要[3]), None)) and (_頭(看, 要[3], 同形) in 法.說尺寸的字('多邊')) and ({'regular', 'equilateral'} & {*_全名(看, 要[3], 同形).split()}):
                要 = [*要[:4], '每一邊', *要[5:]]
            if 要[0] == '尺寸' and 要[4] == '面積' and (要[3] in 看.提過) and (_頭(看, 要[3], 要) == 'face') and (not any((f[0] == '尺寸' and f[3] == 要[3] for f in 事們))):
                正 = {f[3] for f in 事們 if f[0] == '尺寸' and f[3] in 看.提過 and (_頭(看, f[3], f) == 'cube')}
                if len(正) == 1:
                    要 = _當作問(*正, '底面積', 要[5], 事們, 看)
                else:
                    用處字 = __import__('基本.查', fromlist=['用處的字']).用處的字
                    名集 = set(re.findall('[a-z]+', (_全名(看, 要[3], 要) + ' ' + _問的原句(看)).lower()))
                    大極, 小極 = (bool(名集 & 用處字('最大的數')), bool(名集 & 用處字('最小的數')))
                    if 大極 != 小極:
                        箱 = {f[3] for f in 事們 if f[0] == '尺寸' and f[3] in 看.提過 and ({'長', '寬', '高'} <= {g[4] for g in 事們 if g[0] == '尺寸' and g[3] == f[3]})}
                        if len(箱) == 1:
                            目 = next(iter(箱))
                            單 = 要[5].removeprefix('square_') if 要[5] != '沒寫' else next((f[5] for f in 事們 if f[0] == '尺寸' and f[3] == 目 and (f[4] in ('長', '寬', '高'))), '沒寫')
                            三 = [F(_算(_當作問(目, 格, 單, 事們, 看), 事們, 看)) for 格 in ('長', '寬', '高')]
                            面們 = [三[0] * 三[1], 三[0] * 三[2], 三[1] * 三[2]]
                            return (str(min(面們) if 小極 else max(面們)), '')
            if 要[0] == '尺寸' and 要[4] in ('面積', '體積', '周長') and (要[3] in 看.提過) and (not any((f[0] == '尺寸' and f[3] == 要[3] for f in 事們))):
                字集 = set(_全名(看, 要[3], 要).lower().split())
                大比, 小比 = (bool(字集 & 法.說多大的字(False)), bool(字集 & 法.說多大的字(True)))
                if 大比 != 小比:
                    同類 = list(dict.fromkeys((f[3] for f in 事們 if f[0] == '尺寸' and f[3] in 看.提過 and (_頭(看, f[3], f) == _頭(看, 要[3], 要)))))
                    if len(同類) >= 2:
                        值們 = [F(_算(_當作問(目, 要[4], 要[5], 事們, 看), 事們, 看)) for 目 in 同類]
                        if 值們.count(min(值們) if 小比 else max(值們)) > 1:
                            return (None, '兩塊一樣大，分不出比較大的是哪一塊')
                        return (str(min(值們) if 小比 else max(值們)), '')
            原來, (要, 事們) = (事們, 每塊加起來.寫成整塊(要, 事們, 看))
            if 事們 is not 原來 and len(事們) == 1 and (事們[0][3:5] == 要[3:5]):
                return (str(_直接(事們, 要, 要[4], 看)), '')
            if (們 := _好幾條(要, 事們, 看)) is not None:
                return 們
            得 = _算(要, 事們, 看)
            _舊路會看錯的(要, 事們, 看, 得)
            return (str(得), '')
        except (不接, 排表.接不上, 法.不懂, 法.條件不夠) as e:
            return (None, 題目沒說(f'尺寸：{e}') if e.args and isinstance(e.args[0], 題目沒說) else f'尺寸：{e}')

    def 換問句(self, 問句):
        return 換問句(問句)

    def 有得問(self, 行們):
        return any((re.match('\\((?:尺寸|尺寸比|佔|切) ', x) for x in 行們))

    def 算用到(self, 字, 問句, 要):
        if 要[4] in ('周長', '用量') and re.search(f'(?i)\\b{re.escape(字)} (?:full |complete )?(?:lap|trip)\\b', 問句):
            return 字.lower() == 'one'
        if '+' in str(要[3]) and 要[4] == '長' and re.search(f'(?i)\\b(?:the|his|her|their) {re.escape(字)} [a-z]+s\\b', 問句):
            import 數詞
            return 數詞.一到(12).get(字.lower()) == len(要[3].split('+'))
        if 要[4] == '沒蓋面積' and 字.lower() in ('four', '4'):
            return True
        if 字.lower() in ('1', 'one') and re.search(f'(?i)\\bfor {re.escape(字)} coat\\b', 問句):
            return True
        if 字.lower() == 'one' and 要[4] in ('面積', '底面積', '體積', '周長', '表面積', '長') and re.search('(?i)\\bof one [a-z]+(?: is\\b| in\\b|\\s*[?.])', 問句):
            return True
        if 要[4] in ('面積', '周長', '圍長') and re.search(f'(?i)\\b(?:all|the|of) (?:the )?{re.escape(字)} (?:[a-z]+ )*?[a-z]+s\\b', 問句):
            return True
        if 要[4] == '稜和' and 字.lower() in ('twelve', '12'):
            return True
        if 要[4] == '表面積' and 字.lower() in ('six', '6') and re.search('(?i)\\b(?:six|6) (?:outer |outside )?(?:faces|surfaces)\\b', 問句):
            return True
        if 切成幾份.說一塊(字, 問句):
            return True
        if 要[4] in ('圍長', '周長') and re.search(f'(?i)\\ball {re.escape(字)} sides\\b', 問句):
            return True
        return 要[4] == '邊' and bool(re.search(f'(?i)\\b{re.escape(字)} (?:edge|side)\\b', 問句)) and (字.lower() == 'one')

@登記
class 尺寸(_有尺寸):
    名 = '尺寸'

    def 接手(self, 要, 事們, 看):
        if 要[0] in _自己 or not any((f[0] in ('尺寸', '切') for f in 事們)):
            return False
        if _問多久(要) and (any((f[0] == '繞' for f in 看.帳.事實)) or any((f[0] == '做量' and 'x' not in f for f in 事們))):
            return False
        if any((f[0] == '尺寸' and f[4] == '幾面' for f in 事們)) and 要[0] in ('裝載', '移轉', '量', '做量') and (not any((f[0] == '率' for f in 事們))) and _貼的那張(要, 事們, 看):
            return True
        if any((看.角色(f) == '一個一個圍' for f in 事們 if f[0] == '圍')) and str(要[-1]) == 'x':
            return True
        if _圍掉的(要, 事們, 看):
            return True
        if _塗的料(要, 事們, 看) or _架子多長(要, 事們, 看):
            return True
        if _問多久(要) and any((f[0] == '做流' and f[6:8].count('外') == 1 for f in 事們)) and any((f[1].endswith('裝') and f[0] == '率' for f in 看.帳.事實)):
            return False
        if _問多久(要) and _有大小率(事們, 看):
            return True
        if 要[0] in ('率', '移轉') and _問錢(要, 看) and any((f[0] == '率' and _問錢(f, 看) for f in 事們)) and _有大小率(事們, 看):
            return True
        if 要[0] == '率' and any((f[0] == '切' for f in 事們)) and _問錢(要, 看) and any((f[0] == '率' and _問錢(f, 看) and (要[4] in f[4:]) for f in 事們)):
            return True
        if _還空著(要, 事們, 看):
            return not any((f[0] not in _自己 and (not _水(f, 看)) for f in 事們 if f[1] != 要[1]))
        if _塊(要, 事們, 看):
            return not any((f[0] not in _自己 and f[1] != 要[1] for f in 事們))
        if 要[0] == '裝載' and any((f[0] == '尺寸' and f[3] == 要[4] for f in 事們)) and (not any((f[0] in ('裝載', '切') for f in 事們))):
            return True
        if _倒進的(要, 事們, 看):
            return True
        if 要[0] != '量':
            return False
        if _剩地(要, 看):
            return any((f[0] == '佔' or (f[0] == '尺寸' and f[4] == '剩面積') for f in 事們))
        倒水 = lambda f: f[0] == '移轉' and f[5] in 看.提過 and _倒幾桶(看.叫(f[5])) and any((g[0] == '尺寸' and g[4] == '水深' for g in 事們))
        return bool(_水(要, 看)) and (not any((f[0] not in _自己 and (not _水(f, 看)) and (not 倒水(f)) for f in 事們))) and any((f[0] == '尺寸' and _頭(看, f[3]) == _頭(看, 要[3]) for f in 事們 if f[3] in 看.提過 and 要[3] in 看.提過))

    def 挑問的(self, 找們, 表上):
        載, 率 = ([f for f in 找們 if f[0] == 種] for 種 in ('裝載', '率'))
        if len(找們) != 2 or not (載 and 率) or 載[0][3] != 率[0][3] or any((f[0] != '尺寸' for f in 表上)):
            return None
        if len({f[3] for f in 表上}) != 1:
            return None
        有 = {f[4] for f in 表上}
        return 載 if '水深' in 有 and (not 有 & {'高', '體積'}) else 率 if 有 & {'高', '體積'} and (not 有 & {'水深', '水量', '幾分滿'}) else None

    def 自己數幾個(self, 要, 問法):
        return '合計' in 問法 and 要[4] in ('面積', '體積', '周長')

    def 沒算到(self, f, 要, 看):
        if f[4] == '剩面積' and any((o == f[3] for _, o in 看.帳格(要))):
            return f'{看.叫(f[3])} 剩幾成說了，還不會算'
        return None

    def 哪一類(self, 空, f):
        return '線' if f[4] in _線 else '裝' if f[4] in _裝 and (not 空['原字']) else '地' if f[4] in _地 and (not 空['原字']) else '多邊' if f[4] in ('其他邊', '最後一邊', '每一邊', '邊') else '都行'

@登記
class 佔(_有尺寸):
    名 = '佔'

@登記
class 尺寸比(_有尺寸):
    名 = '尺寸比'

    def 可寫(self, 文們):
        return super().可寫(文們) | {'0', '1', '沒寫', '兩個'} | {str(數詞.倍數詞[w]) for 格, _, w in 文們 if 格 == '依' and w in 數詞.倍數詞}

@登記
class 尺寸合(_有尺寸):
    名 = '尺寸合'

    def 可寫(self, 文們):
        return super().可寫(文們) | {'兩個'}

@登記
class 尺寸差(尺寸合):
    名 = '尺寸差'

@登記
class 圍(_有尺寸):
    名 = '圍'

@登記
class 扣(_有尺寸):
    名 = '扣'

@登記
class 切(_有尺寸):
    名 = '切'
    切開 = True

    def 可寫(self, 文們):
        return super().可寫(文們) | {'等分', '2'}

    def 接手(self, 要, 事們, 看):
        return _問一段(要, 事們, 看) is not None and any((f[0] == '尺寸' and f[4] == '長' for f in 事們)) or super().接手(要, 事們, 看)

    def 沒算到(self, f, 要, 看):
        return '切成幾份，問的不是多大，還不會記帳' if f[5] == '等分' and 要[0] not in _自己 and (not _問一段(要, [f], 看)) else None

    def 哪一類(self, 空, f):
        return '都行'

def _單位(字):
    if 字 == '沒寫':
        return ('', None)
    if not 字.isascii() and (正 := __import__('單位換算').單位(字)):
        字 = 正.english[0]
    u = 法._記號(f"¿ {字.replace('_', ' ')}")
    if len(u) != 1 or u[0][0] != '量' or (not u[0][2]):
        raise 不接(f'不是尺寸的單位：{字}')
    u = u[0][2]
    return (u[0] + ('' if u[3] == 1 or 'liter' in u[0] else f'^{u[3]}'), u)

def 單位倍(從: str, 到: str):
    try:
        (_, u), (_, v) = (_單位(從), _單位(到))
    except 不接:
        return None
    return F(u[1]) ** u[3] / F(v[1]) ** v[3] if u and v and (u[2] == v[2]) and (u[3] == v[3]) else None

class _換寫:

    def __init__(self, 看):
        self.看, self.見, self.單們, self.比單, self.有格, self.說形 = (看, set(), [], {}, {}, {})
        self.圓的 = {看.換(f, 看.帳.填)[3] for f in 看.帳.事實 if f[0] == '尺寸' and f[4] in ('半徑', '直徑')}
        for f in 看.帳.事實:
            if 'x' in f:
                continue
            if f[0] == '尺寸比':
                for 號, 性 in zip(*[iter(看.換(f, 看.帳.填)[3:7])] * 2):
                    self.有格.setdefault(號, set()).add(性)
            if f[0] == '尺寸':
                if f[4].startswith('形'):
                    if f[4].split('_')[-1].lstrip('形') not in _照形狀叫:
                        self.說形[看.換(f, 看.帳.填)[3]] = f[4][1:]
                    continue
                self.有格.setdefault(看.換(f, 看.帳.填)[3], set()).add('邊' if f[4] in ('一條邊', '對應邊') else f[4])

    def 名(self, 號, 性='', f=None):
        if 號 not in self.看.提過:
            raise 不接(f'{號} 沒補上')
        頭 = _頭(self.看, 號, f)
        if 性 in _線 and 頭 not in 法._詞['線']:
            頭 = '點'
        形 = next((法._詞['形容'][w] for w in _全名(self.看, 號, f).split() if 法._詞['形容'].get(w) and w != 頭), None)
        格 = self.有格.get(號, set())
        形 = 形狀的邊.是形狀(_全名(self.看, 號, f)) or 形
        if re.fullmatch('[a-z]', 頭):
            首 = _全名(self.看, 號, f).split()[0].lower()
            形 = 法._圖形名.get(首) or ('正方' if 格 == {'邊'} and 首 not in 法.說尺寸的字('多邊') else '長方' if 首 in 法._體面 and 首 not in 法._詞['體'] else None)
        if 形 in (None, '長方') and 頭 not in 法._體面 and (頭 not in 法._圖形名) and (len(格 & {'長', '寬', '高'}) > 1):
            形 = '箱' if {'長', '寬', '高'} <= 格 else '長方'
        if 頭 not in 法._圖形名 and 形 is None and (號 in self.圓的):
            形 = '圓'
        if 頭 not in 法._圖形名 and 形 in (None, '長方'):
            if '周長' in 格 and '高' not in 格 and 格 & {'長', '寬'}:
                形 = '片'
            elif 格 == {'邊'} and 形 is None and (頭 not in 法._詞['體'] or 頭 in 法.說尺寸的字('平的體')) and (頭 not in 法._詞['多邊']):
                形 = '正方'
        形 = {'長方': '片'}.get((說 := self.說形.get(號, 形)), 說) if 號 in self.說形 else 形
        舊 = 頭 in self.見 or (頭 == 'floor' and (not 格))
        self.這句.add(頭)
        return (f'''{('舊' if 舊 else '新')}"{頭}"''' + (f'：{形}' if 形 and (not 舊) else ''), 頭)

    def 說形了(self, 號):
        return any((g[0] == '尺寸' and g[4].startswith('形') and (self.看.換(g, self.看.帳.填)[3] == 號) for g in self.看.帳.事實))

    def 平放(self, 號, 性):
        格 = self.有格.get(號, set()) & {'長', '寬', '高'}
        if 性 == '高' and '高' in 格 and (len(格) == 2) and (_頭(self.看, 號) not in 法._詞['體']):
            return ({'長', '寬'} - 格).pop()
        return 性

    def 量(self, 單, 值):
        字, u = _單位(單)
        if u and 值 != 'x':
            self.單們.append(u)
        return 值 + 字

    def 句(self, 事們):
        出, self.這句, self.空行 = ([], set(), [])

        def 加(詞, *格):
            出.append(f"({詞} #{len(出) + 1} {' '.join(map(str, 格))})")
        比例 = {f[4]: f for f in 事們 if f[0] == '尺寸' and f[3] == '地圖'}
        if 比例:
            值 = {}
            for 哪, f in 比例.items():
                _, u = _單位(f[5])
                if u:
                    self.單們.append(u)
                    self.比單[哪] = u
                值[哪] = F(f[6]) * (u[1] ** u[3] if u else 1)
            加('率', '實長', '圖長', 值['實長'] / 值['圖長'])
        共, 數, 做過 = ({}, {}, set())
        for f in 事們:
            if f[0] == '尺寸':
                共[f[3], f[4]] = 共.get((f[3], f[4]), 0) + 1
        for f in 事們:
            種, 參 = (f[0], f[3:])
            if 種 == '尺寸' and 參[0] == '圓周率':
                加('量', '圓周率', '值', 參[3])
            elif 種 == '尺寸' and 參[0] != '地圖':
                self.一件尺寸(加, f, 共, 數, 事們)
            elif 種 == '佔':
                if (*參,) in 做過:
                    continue
                做過.add((*參,))
                件 = sum((g[0] == '佔' and g[3:] == 參 for g in 事們))
                整, (塊, 頭) = (self.名(參[0], f=f)[0], self.名(參[1], f=f))
                又 = ['同一筆'] if any((g[0] == '佔' and g[3:5] == 參[:2] and (g[5] not in _份) for g in 事們)) and 參[2] in _份 else []
                整 = re.sub('^新("[^"]*").*', '舊\\1', 整) if 又 else 整
                if any((g[0] == '佔' and g[3:5] == 參[:2] and (g[5] in _份) for g in 事們)) and 參[2] not in (*_份, '整塊'):
                    整 = '空同'
                    self.空行 = ['空｜空同｜整塊｜沒寫']
                if 參[2] == '整塊':
                    加('移轉', 整, 塊, '面積', '它的面積')
                elif 參[2] in _份:
                    加('取分', 整, f'"{頭}"', '面積', 參[3], *(['剩下'] if 參[2] == '剩下的' else []), *又)
                else:
                    加('移轉', 整, f'"{頭}"', '面積', self.量(參[2], 參[3]), *([f'×{件}'] if 件 > 1 else []))
            elif 種 == '尺寸比':
                加('比格', self.名(參[0], f=f)[0], self.平放(參[0], 參[1]), self.平放(參[2], 參[3]), 參[4], '0' if 參[5] == '0' else self.量(參[6], 參[5].removeprefix('-')), *(['負'] if 參[5].startswith('-') else []))
            elif 種 == '圍' and (not any((g[0] == '尺寸' and g[4] in ('環寬', '內環寬') and (g[3] == 參[0]) for g in 事們))):
                名, 頭 = self.名(參[1], f=f)
                加('圍', f'"{_頭(self.看, 參[0], f)}"', f'舊"{頭}"')
                if 名.startswith('新') and '：' in 名:
                    self.這句.discard(頭)
            elif 種 == '切':
                小 = _頭(self.看, 參[1], f)
                加('整除', self.名(參[0])[0], f'"{小}"', '立' if 小 in 法._詞['正方體'] else '平', self.量(參[2], 參[3]))
        self.見 |= self.這句
        return 出 + self.空行

    def 一件尺寸(self, 加, f, 共, 數, 事們):
        主, 性, 單, 值 = f[3:]
        性 = self.平放(主, 性)
        量 = self.量(單, 值)
        if 性 == '缺口':
            加('移轉', '"fence"', '外', '長', 量)
            return
        if 性 in ('環寬', '圍長'):
            誰 = next((g[4] for g in 事們 if g[0] == '圍' and g[3] == 主), None)
            整 = f'舊"{self.名(誰)[1]}"' if 誰 else '空圈'
            加('環' if 性 == '環寬' else '圍', f'"{_頭(self.看, 主)}"', 整, 量)
            return
        w, 頭 = self.名(主, 性, None if 性 == '個數' else f)
        k = 數[主, 性] = 數.get((主, 性), 0) + 1
        if 性 == '個數':
            加('量', f'舊"{頭}"', '個數', 值)
        elif 性 == '幾分滿':
            加('比較', w, '水量', '體積', '倍', 值)
        elif 性 == '剩面積':
            加('量', w, '面積', 量, '剩下')
        elif 性 == '邊' and 頭 in 法.說尺寸的字('多邊') and self.說形了(主) and ({'equilateral', 'regular'} & {*_全名(self.看, 主, f).split()} or {*法.說尺寸的字('哪幾邊的說法')['每'], *法.說尺寸的字('哪幾邊的說法')['全部']} & {字.lower() for _, _, 字 in self.看.文們(f)}):
            加('量', w, '每一邊', 量)
        elif 性 in ('其他邊', '最後一邊') or (性 == '邊' and 頭 in 法._詞['多邊']):
            加('量', w, f'{性}·{k}', 量, f'共{共[主, 性]}')
        elif 性 == '周長' and 頭 in 法._詞['多邊'] and {'equilateral', 'regular'} & {*_全名(self.看, 主, f).split()}:
            加('量', w, 性, 量, '每邊一樣')
        else:
            加('量', w, 性, 量)

def _圖上或實地(f, 比例: dict):
    if f[0] != '尺寸' or f[3] == '地圖' or f[4] not in ('長', *_線) or ('沒寫' in (f[5], *(g[5] for g in 比例.values()))):
        return f
    u, 圖, 實 = (_單位(x) for x in (f[5], *(比例[k][5] if k in 比例 else '' for k in ('圖長', '實長'))))
    if not all((u, 圖, 實)) or 圖[1] == 實[1] or u[1] not in (圖[1], 實[1]):
        return f
    return [*f[:4], '圖長' if u[1] == 圖[1] else '實長', *f[5:]]

def _有公式(f, 看):
    if f[0] != '尺寸' or f[4] not in ('長', '寬', '高') or f[3] not in 看.提過:
        return True
    頭 = _頭(看, f[3], f)
    if len({g[4] for g in 看.帳.事實 if g[0] in ('尺寸', '尺寸比') and 'x' not in g and (看.換(g, 看.帳.填)[3] in (f[3], '2', '兩個')) and (g[4] in ('長', '寬', '高'))}) > 1:
        return True
    if any((g[0] == '尺寸' and g[4].startswith('形') and (看.換(g, 看.帳.填)[3] == f[3]) for g in 看.帳.事實)):
        return True
    if any((g[0] == '尺寸比' and (g[4] == '大小' and f[3] in 看.換(g, 看.帳.填) or (g[4] in ('面積', '體積') and 看.換(g, 看.帳.填)[3] in (f[3], '2', '兩個'))) for g in 看.帳.事實)):
        return True
    return any((g[0] == '尺寸' and g[4] in ('底', '面積', '體積') and ('x' not in g) and (_頭(看, 看.換(g, 看.帳.填)[3], g) == _頭(看, f[3], f)) for g in 看.帳.事實 if 看.換(g, 看.帳.填)[3] in 看.提過)) or bool(形狀的邊.是形狀(_全名(看, f[3], f))) or 頭 in 法._體面 or (頭 in 法._圖形名) or (頭 in 法._詞['塊']) or any((法._詞['形容'].get(w) for w in _全名(看, f[3], f).split()[:-1]))

def _直接(事們, 要, 性, 看):
    中 = [f for f in 事們 if f[0] == '尺寸' and f[3] == 要[3] and (f[4] == 性)]
    if len(中) != 1:
        raise 不接(f'表上沒有這個{性}，或不只一個')
    (_, u), (_, v) = (_單位(中[0][5]), _單位(要[5]))
    v = v or u
    if not u or u[2] != v[2] or u[3] != v[3]:
        raise 不接('單位')
    return F(中[0][6]) * u[1] ** u[3] / v[1] ** v[3]

def _只留問的(要, 事, 看):
    全名們 = {}
    for f in 事:
        for 號 in f[3:5]:
            if 號 in 看.提過:
                全名們.setdefault(_頭(看, 號, f), set()).add(_修飾(看, 號, f))
    問 = {號: _頭(看, 號, 要) for 號 in 要[3:5] if 號 in 看.提過}
    for 頭, 們 in 全名們.items():
        各說的 = [{f[4] for f in 事 if f[0] == '尺寸' and f[3] in 看.提過 and (_頭(看, f[3], f) == 頭) and (bool(_修飾(看, f[3], f)) is 有)} for 有 in (False, True)]
        們 = 們 if 各說的[0] & 各說的[1] else 們 - {''} or {''}
        if len(們) < 2:
            if 頭 in 問.values() and (not _同一件(next((_修飾(看, 號, 要) for 號, h in 問.items() if h == 頭), ''), next(iter(們)), 事, 頭, 看)):
                raise 不接(f'沒說過這個 {頭} 多大')
            continue
        我 = next((_修飾(看, 號, 要) for 號, h in 問.items() if h == 頭), None)
        if 我 is None and 頭 not in 問.values():
            if any((f[0] in ('佔', '圍', '切') and any((號 in 看.提過 and _頭(看, 號, f) == 頭 for 號 in f[3:5])) for f in 事)):
                raise 不接(f'好幾個 {頭} 分不清')
            事 = [f for f in 事 if not (f[3] in 看.提過 and _頭(看, f[3], f) == 頭)]
            continue
        字 = lambda x: set((x or '').split())
        if 我 and 我 not in 們 and (len((近 := [x for x in 們 if x and (字(我) <= 字(x) or 字(x) <= 字(我))])) == 1):
            我 = 近[0]
        if 我 not in 們:
            同號 = {_修飾(看, f[3], f) for f in 事 if f[0] == '尺寸' and f[3] in 問}
            我 = 同號.pop() if 我 and len(同號) == 1 else None
        if 我 not in 們:
            raise 不接(f'好幾個 {頭}，不知道問哪一個')
        事 = [f for f in 事 if not any((號 in 看.提過 and _頭(看, 號, f) == 頭 and (_修飾(看, 號, f) != 我) for 號 in f[3:5]))]
    if 要[0] == '尺寸' and 要[4] in ('周長', '面積', '體積', '表面積') and ({f[0] for f in 事} == {'尺寸'}) and any((f[3] == 要[3] for f in 事)):
        事 = [f for f in 事 if f[3] == 要[3] or f[4] == '值']
    return 事

def _同一件(我, 他, 事, 頭, 看) -> bool:
    甲, 乙 = (set(我.split()) - {'remaining', 'total', 'whole', 'entire', 'same'}, set(他.split()))
    if 甲 <= 乙:
        return True
    誰 = {w[:-2] for w in 甲 - 乙 if w.endswith(("'s", '’s'))}
    if not 誰:
        return 乙 <= 甲 or (not any((w.endswith(("'s", '’s')) for w in 乙)) and (not 甲 & 乙) and (not 乙))
    句們 = {int(f[1][1:].split('.')[0]) for f in 事 if any((號 in 看.提過 and _頭(看, 號, f) == 頭 for 號 in f[3:6]))}
    return not any((w.endswith(("'s", '’s')) for w in 乙)) and all((any((號 in 句們 and any((x.字.lower() == w for x in 們)) for 號, 們 in 看.帳.提到們)) for w in 誰))

def _修飾(看, 號, f):
    return ' '.join(_全名(看, 號, f).split()[:-1])

def _小塊() -> set:
    return {法._單數(w) for w in 法._詞['小塊']} | {'brick', 'patch', 'slab', 'panel', 'paver', 'mat', 'slice', 'strip'}

@lru_cache(1)
def _鋪詞() -> dict:
    return json.loads(Path(__file__).with_name('尺寸圖.json').read_text(encoding='utf-8'))

def _鋪磚不切(看) -> bool:
    問, 表 = (_問的原句(看), _鋪詞())
    詞 = 表.get('鋪磚不切', {})
    if any((re.search('(?i)\\b' + re.escape(w) + '\\b', 問) for w in 詞.get('句', ()))):
        return True
    形 = '|'.join(map(re.escape, 詞.get('形', ())))
    修 = '|'.join(map(re.escape, 表.get('鋪磚修飾', ())))
    塊 = '|'.join(map(re.escape, sorted(_小塊() | set(表.get('小塊', ())), key=len, reverse=True)))
    if 形 and 塊 and re.search(f'(?i)\\b(?:{形})\\s+(?:(?:{修})\\s+)?(?:{塊})\\b', 問):
        return True
    怎 = _取整.看(問)
    有蓋 = any((re.search('(?i)\\b' + re.escape(w) + '\\b', 問) for w in 表.get('鋪磚蓋詞', ())))
    有放 = any((re.search('(?i)\\b' + re.escape(w) + '\\b', 問) for w in 詞.get('放得下', ())))
    return not 有蓋 and (怎 == '往下' or (有放 and 怎 != '往上'))

def _一個佔多長(要, 全, 看) -> tuple:
    import 每塊加起來
    頭 = _頭(看, 要[3], 要)
    尺 = [*(f for f in 全 if f[0] == '尺寸' and 'x' not in f), *(x for f in 全 if f[0] == '率' for x in 每塊加起來.說長度的率(f, 看))]
    塊, 餘 = ([f for f in 尺 if f[3] in 看.提過 and _頭(看, f[3]) == 頭], [f for f in 尺 if f[3] in 看.提過 and _頭(看, f[3]) != 頭])
    if len({(f[5], str(f[6])) for f in 塊}) != 1 or len({f[3] for f in 餘}) != 1 or 塊[0][4] not in ('長', '寬', '邊'):
        raise 不接(題目沒說(f'{看.叫(要[3])} 沿著放的那一邊多長，沒說清楚'))
    return ([['切', *塊[0][1:3], 餘[0][3], 塊[0][3], 塊[0][5], 塊[0][6]]], 餘)

def _沿一邊幾塊(要, 全, 看):
    if 要[0] != '尺寸' or 要[4] != '個數' or (not (沿 := re.search('(?i)\\balong (?:the|its|one) (?:(longer|long|shorter|short) (?:side|edge|wall)|(length|width))\\b', _問的原句(看)))):
        return None
    切 = [f for f in 全 if f[0] == '切' and f[5] != '等分']
    if not 切:
        切, 全 = _一個佔多長(要, 全, 看)
    if len(切) != 1 or not _單位(切[0][5])[1]:
        raise 不接('沿那一邊排幾塊，磚多大說不準')
    說了 = {f[3] for f in 全 if f[0] == '尺寸' and f[4] in ('長', '寬')}
    地 = min(說了) if len(說了) == 1 and (not any((f[0] == '尺寸' and f[3] == 切[0][3] for f in 全))) else 切[0][3]
    邊 = {f[4]: F(str(f[6])) * _單位(f[5])[1][1] for f in 全 if f[0] == '尺寸' and f[3] == 地 and (f[4] in ('長', '寬', '高'))}
    if len(邊) == 3:
        if _頭(看, 切[0][3], 切[0]) in 法.說尺寸的字('直立'):
            raise 不接(題目沒說('沿哪一面牆，沒說'))
        邊.pop('高')
    哪 = {'length': '長', 'width': '寬'}.get((沿[2] or '').lower()) or ('長' if {*邊} == {'長'} and 沿[1].lower().startswith('long') else None)
    if 哪 and 哪 not in 邊 or (not 哪 and len(邊) < 2):
        raise 不接(題目沒說('沿那一邊排幾塊，那一邊多長沒說'))
    這邊 = 邊[哪] if 哪 else max(邊.values()) if 沿[1].lower().startswith('long') else min(邊.values())
    return F(_取整.取(這邊 / (F(str(切[0][6])) * _單位(切[0][5])[1][1]), '往下'))

def _鋪幾塊(要, 全, 事, 看):
    件 = {}
    for f in 事:
        if f[0] != '尺寸' or f[3] not in 看.提過:
            raise 不接('沒有切')
        件.setdefault(f[3], {})[f[4]] = f
    頭 = _頭(看, 要[3], 要)

    def 是同磚(x):
        f = next(iter(件[x].values()))
        return _頭(看, x, f) == 頭 or bool(re.search(f'(?i)\\b{re.escape(頭)}s?\\b', _全名(看, x, f)))
    磚, 地 = ([x for x in 件 if 是同磚(x)], [x for x in 件 if not 是同磚(x)])
    if len(磚) != 1 or len(地) != 1 or 頭 not in _小塊():
        raise 不接('沒有切')
    磚, 地 = (磚[0], 地[0])
    if len(件[地]) == 1 and set(件[地]) <= {'長', '寬'} and set(件[磚]) - {'長', '寬'} and any((re.search(f'(?i)\\b{re.escape(w)}\\b', _問的原句(看)) for w in _鋪詞()['鋪磚蓋詞'])):
        raise 不接(題目沒說(f'{看.叫(地)} 只說了{next(iter(件[地]))}，另一邊沒說'))
    if not all((set(件[x]) <= {'長', '寬', '邊', '面積'} for x in (磚, 地))) or not all((_單位(f[5])[1] for x in (磚, 地) for f in 件[x].values())):
        raise 不接('不是一塊平的')

    def 邊們(x):
        出 = [F(f[6]) * _單位(f[5])[1][1] for k, f in 件[x].items() if k != '面積']
        return 出 * 2 if set(件[x]) - {'面積'} == {'邊'} else 出
    甲, 乙 = (邊們(地), 邊們(磚))
    不切 = _鋪磚不切(看)
    if 不切 and len(甲) == len(乙) == 2:
        if any((b <= 0 for b in 乙)) or any((a < 0 for a in 甲)):
            raise 不接('大小不能是零')
        return F(max((_取整.取(甲[0] / a, '往下') * _取整.取(甲[1] / b, '往下') for a, b in (乙, 乙[::-1]))))
    單 = 'square_' + re.sub('^square_', '', next(iter(件[磚].values()))[5])
    地多大, 磚多大 = (F(_算(['尺寸', *next(iter(件[x].values()))[1:3], x, '面積', 單, 'x'], 全, 看)) for x in (地, 磚))
    if 磚多大 <= 0 or 地多大 < 0:
        raise 不接('大小不能是零')
    return F(_取整.取(地多大 / 磚多大, '往下' if 不切 else '往上'))

def _另一段(要, 組, 全, 看):
    if len(組) != 1 or str(組[0][6]) != '2' or 要[3] not in 看.提過 or (要[3] == 組[0][3]) or any((f[0] not in ('尺寸', '尺寸比') and f is not 組[0] for f in 全)):
        return None
    整, 段 = 組[0][3:5]
    說過 = {h for f in 全 for h in ([f[3]] if f[0] == '尺寸' else [f[3], f[5]]) if h in 看.提過} - {整}
    if 要[3] in 說過 or len(說過) != 1 or {_頭(看, 要[3], 要), *(_頭(看, h) for h in 說過)} != {_頭(看, 段)}:
        return None
    自 = [f for f in 全 if f is not 組[0]]
    單 = 要[5] if 要[5] != '沒寫' else next((f[5] for f in 自 if f[0] == '尺寸' and f[3] == 整), '沒寫')
    餘 = F(str(_算(_當作問(整, '長', 單, 自, 看), 自, 看, True))) - F(str(_算(_當作問(*說過, '長', 單, 自, 看), 自, 看, True)))
    if 餘 <= 0:
        raise 不接('一段比整條還長')
    看.記下(f'剪成 2 段', f'算進去 {組[0][1]}：另一段就是剩下的')
    return 餘

def _拼成方的(要, 全, 看):
    組 = [f for f in 全 if f[0] == '佔' and f[5] == '一部分']
    if 要[0] != '尺寸' or 要[4] not in ('周長', '邊', '長', '寬') or 要[5] != '沒寫' or (len(組) != 1) or (要[3] not in 看.提過) or (not any((法.圖形是哪種(w) == '正方' for w in _全名(看, 要[3], 要).split()))):
        return None
    if 要[3] != 組[0][3]:
        if _頭(看, 要[3], 要) != _頭(看, 組[0][3]) or any((要[3] in f[3:6] for f in 全)) or _頭(看, 組[0][4]) == _頭(看, 組[0][3]):
            return None
        要 = _當作問(組[0][3], 要[4], 要[5], [['尺寸', *組[0][1:4]], *全], 看)
    if any((f[0] == '尺寸' and f[3] == 要[3] and (f[4] in ('邊', '長', '寬', '面積', '周長')) for f in 全)) or (多大 := _拼起來多大([*要[:4], '面積', '沒寫', 'x'], 全, 看)) is None:
        return None
    from math import isqrt
    上, 下 = (isqrt(n) for n in (F(多大).numerator, F(多大).denominator))
    if F(上, 下) ** 2 != F(多大):
        raise 不接(題目沒說('這幾塊拼不成剛好的正方形'))
    return F(上, 下) * (4 if 要[4] == '周長' else 1)

def _拼起來多大(要, 全, 看):
    if 要[0] != '尺寸' or 要[4] not in ('面積', '體積', '長'):
        return None
    組 = [f for f in 全 if f[0] == '佔' and f[5] == '一部分']
    整們, 量過 = ({f[3] for f in 組}, list(dict.fromkeys((f[3] for f in 全 if f[0] == '尺寸' and f[3] in 看.提過))))
    全 = [f for f in 全 if not (f[0] == '做' and (f[1].split('.')[0] in {g[1].split('.')[0] for g in 組} or not 會改大小(f[4])))]
    統稱 = 要[3] in 看.提過 and 要[3] not in 量過 and (len(整們) < 2) and bool({*查.用處的字('全部', '說加起來')} & {*_全名(看, 要[3], 要).split()} or (組 and (_頭(看, 要[3], 要) in 法.說尺寸的字('叫什麼都行') or _頭(看, 要[3], 要) in {_頭(看, h) for h in 整們 if h in 看.提過})))
    if 要[4] == '長' and (幾 := [f for f in 全 if f[0] == '率' and 每塊加起來.說長度的率(f, 看)]):
        寸們 = [每塊加起來.說長度的率(f, 看)[0] for f in 幾]
        for f, 寸 in zip(幾, 寸們):
            看.抄來源(f, 寸, 看.角色(f))
        全 = [*(f for f in 全 if not any((f is g for g in 幾))), *寸們]
        量過 = list(dict.fromkeys((f[3] for f in 全 if f[0] == '尺寸' and f[3] in 看.提過)))
    if 要[4] == '長' and (餘 := _另一段(要, 組, 全, 看)) is not None:
        return 餘
    if not (要[3] == '外' or 要[3] in 整們 or 統稱) or 要[3] in 量過:
        return None
    縫 = [f for f in 全 if f[0] == '尺寸' and f[4] == '缺口'] if 組 and 要[4] == '長' else []
    全, 量過 = ([f for f in 全 if f not in 縫], [h for h in 量過 if h not in {f[3] for f in 縫}])
    if (別的 := (next((f for f in 全 if f[0] not in ('尺寸', '量') and f not in 組), None) or next((f for f in 全 if f[0] == '尺寸' and f[3] not in 看.提過), None))):
        raise 不接(f'問一共多大，還說了別的（{別的[0]}），不知道要不要算進去')
    if (整 := [h for h in 量過 if h in 整們]):
        量過 = 整
    單 = 要[5] if 要[5] != '沒寫' else next(({'面積': 'square_', '體積': 'cubic_'}.get(要[4], '') + re.sub('^(?:square|cubic)_', '', f[5]) for f in 全 if f[0] == '尺寸' and f[3] in 量過 and (f[5] != '沒寫')), '沒寫')
    幾份 = {} if 整 or 組 else {h: 1 for h in 量過}
    if 組 and (not 整) and (sum((int(f[6]) for f in 組)) == len(量過)) and ({_頭(看, f[4]) for f in 組} == {_頭(看, h) for h in 量過}):
        幾份, 組 = ({h: 1 for h in 量過}, [])
    for f in [] if 整 or (幾份 and (not any((f[0] == '量' for f in 全)))) else [['量', *f[1:5], f[6]] for f in 組] or [f for f in 全 if f[0] == '量']:
        同 = [h for h in 量過 if f[4] in 看.提過 and _頭(看, h) == _頭(看, f[4])]
        中 = 同 if str(len(同)) == str(f[5]) else [h for h in 量過 if h == f[4]] or 同
        if not str(f[5]).isdigit() or len(中) not in (1, int(f[5])):
            raise 不接(題目沒說(f'有 {f[5]} 塊 {看.叫(f[4])}，說了多大的有 {len(中)} 塊'))
        if len(中) == 1 and int(f[5]) > 1 and (not any((格 == '依' and w.lower() in ('each', 'every', 'all', 'both') for g in 全 if g[0] == '尺寸' and g[3] == 中[0] for 格, _, w in 看.文們(g)))):
            raise 不接(題目沒說(f'有 {f[5]} 塊 {看.叫(f[4])}，只說了一塊多大'))
        幾份 |= {h: 1 if len(中) > 1 else int(f[5]) for h in 中}
        看.記下(f'{看.叫(f[4])} 有 {f[5]} 塊', f'算進去 {f[1]}：每一塊都加了')
    if any((len({str(f[6]) for f in 全 if f[0] == '尺寸' and f[3:5] == [h, 格]}) > 1 for h in 量過 for 格 in ('長', '寬', '邊'))):
        raise 不接('兩塊叫同一個名字，分不出哪個數是哪一塊的')
    if {*(幾份 or 量過)} != {*量過} or not 量過:
        raise 不接(題目沒說('有一塊不知道是不是裡面的'))
    if len(縫) > 1 or (縫 and 整):
        raise 不接('中間的縫有兩種，分不出')
    隔 = (sum(幾份.values()) - 1) * F(str(_直接([[*縫[0][:4], '長', *縫[0][5:]]], ['尺寸', *要[1:3], 縫[0][3], '長', 單, 'x'], '長', 看))) if 縫 else 0
    return 隔 + sum(((幾份 or {整[0]: 1})[h] * F(str(_算(_當作問(h, 要[4], 單, 自, 看), 自, 看, True))) for h in 量過 if (自 := [f for f in 全 if f[0] == '尺寸' and f[3] == h])))

def _各塊加起來(要, 全, 看):
    if 要[0] != '尺寸' or 要[4] not in ('面積', '周長', '體積') or 要[3] not in 看.提過 or ('合計' not in 看.帳.問法):
        return None
    from 詞形 import 單
    說 = [int(w) if w.isdigit() else 數詞.一到(12)[w.lower()] for 格, _, w in 看.文們(要) if 格 == '依' and (w.isdigit() or w.lower() in 數詞.一到(12))]
    頭 = _頭(看, 要[3], 要)
    們 = list(dict.fromkeys((f[3] for f in 全 if f[0] == '尺寸' and f[3] in 看.提過 and (f[3] != 要[3]) and (單(頭) in {單(w) for w in 看.叫(f[3]).lower().split()}))))
    if len(說) != 1 or len(們) != 說[0] or 說[0] < 3 or any((f[0] not in _自己 for f in 全)):
        return None
    return sum((F(str(_算(_當作問(x, 要[4], 要[5], [f for f in 全 if f[3] == x], 看), [f for f in 全 if f[3] == x], 看))) for x in 們))

def _有幾塊(要, 全, 看):
    if 要[0] != '尺寸' or 要[4] not in ('面積', '體積', '周長', '圍長') or 要[3] not in 看.提過:
        return None
    if (重 := next((格 for 格 in ('長', '寬', '高') if len({str(f[6]) for f in 全 if f[0] == '尺寸' and f[3:5] == [要[3], 格] and ('x' not in f)}) > 1), '')):
        raise 不接(f'有兩塊都叫 {看.叫(要[3])}，{重} 不一樣，不能當成一樣大')
    問的, 問 = (要[3], 要)
    if 要[4] == '圍長':
        圍 = [g for g in 看.帳.事實 if g[0] == '圍' and g[1].split('.')[0] == 要[1].split('.')[0]]
        if len(圍) != 1 or (問的 := 看.換(圍[0], 看.帳.填)[4]) not in 看.提過:
            return None
        問 = 圍[0]
    字 = _全名(看, 問的, 問).split()[-1]
    說 = [int(w) if w.isdigit() else 數詞.一到(12)[w.lower()] for 格, _, w in 看.文們(要) if 格 == '依' and (w.isdigit() or w.lower() in 數詞.一到(12))]
    if '合計' not in 看.帳.問法 and (字 == 法._單數(字) or (要[4] == '體積' and (not 說))):
        return None
    頭 = _頭(看, 問的, 問)
    中 = [f for f in 全 if f[0] not in _自己 and (not _水(f, 看)) and any((x in 看.提過 and _頭(看, x) == 頭 for x in 攤(f[3:])))]
    if not 中:
        if len((剪 := [f for f in 全 if f[0] == '佔' and f[5] == '整塊' and (f[4] in 看.提過) and (_頭(看, f[4]) == 頭) and re.fullmatch('\\d+', str(f[6])) and (int(f[6]) > 1)])) == 1:
            return (int(剪[0][6]), 剪[0])
        一樣 = any((w.lower() in ('each', 'every') for f in 看.帳.事實 if f[0] == '尺寸' and f[3] in 看.提過 and (_頭(看, f[3], f) == 頭) for 格, _, w in 看.文們(f) if 格 == '依'))
        一樣 = 一樣 or (len(說) == 1 and len({f[3] for f in 全 if f[0] == '尺寸' and f[3] in 看.提過}) == 1 and (not any((看.提過[f[3]].多 for f in 全 if f[0] == '尺寸' and f[3] in 看.提過))))
        if 一樣 and len(說) == 1 and ('合計' in 看.帳.問法):
            return (說[0], None)
        if '合計' in 看.帳.問法 and 要[4] != '圍長' and (字 != 法._單數(字)):
            raise 不接(f'{字} 有幾塊沒說')
        return None
    中 = [['量', *f[1:3], f[4], f[5], f[6]] if f[0] == '移轉' and f[3] == '外' else f for f in 中] if len(中) == 1 else 中
    if len(中) != 1 or 中[0][0] != '量' or (not re.fullmatch('\\d+', str(中[0][5]))) or (_頭(看, 中[0][4]) != 頭) or any((f[0] not in _自己 and f[1] != 中[0][1] for f in 全)):
        raise 不接(f'{頭} 有幾塊說不準')
    看.記下(f'{頭} 有 {中[0][5]} 塊', f'算進去 {中[0][1]}：每一塊都一樣大')
    if len(說) == 1 and 說[0] > int(中[0][5]):
        raise 不接(f'只有 {中[0][5]} 個 {頭}，問了 {說[0]} 個')
    return (說[0] if len(說) == 1 else int(中[0][5]), 中[0])

def _旁邊的事(要, 全, 看):
    自己 = {_頭(看, 號, f) for f in 全 if f[0] in _自己 for 號 in f[3:6] if 號 in 看.提過}
    每個 = any((w.lower() in ('each', 'every', 'one') for _, _, w in 看.文們(要)))
    for f in 全:
        if f[0] == '移轉' and f[5] in 看.提過 and 法.是缺口(_頭(看, f[5])):
            continue
        if f[0] in _自己 or _水(f, 看) or (f[0] == '移轉' and f[3] == '外' and (str(看.換(f, 看.帳.填)[6]) == '1')):
            continue
        if f[0] == '量' and str(f[5]) == '1' and any((g[0] == '尺寸' and g[3] == f[4] for g in 全)):
            continue
        if f[0] == '量' and f[4] in 看.提過 and re.fullmatch('\\d+', str(f[5])) and (int(f[5]) > 1) and (len({g[3] for g in 全 if g[0] in ('尺寸', '尺寸比') and g[3] in 看.提過 and (_頭(看, g[3], g) == _頭(看, f[4]))}) == int(f[5])):
            continue
        for 號 in (x for x in 攤(f[3:]) if x in 看.提過):
            字 = 看.叫(號)
            u = 法._記號(f'¿ {字.lower()}')
            if len(u) == 1 and u[0][0] == '量' and u[0][2] and any((號 == g for g in f[-2:-1])):
                raise 不接(f'還有別的事講到 {字}')
            if f[0] == '量' and 號 == f[3] and (號 != f[4]):
                continue
            if _頭(看, 號) in 自己 and (not 每個):
                raise 不接(f'{字} 還有別的事，不只是多大')

def _兩塊(要, 全, 看) -> tuple:
    if 要[4] != '兩個':
        們 = {號: _頭(看, 號, f) for f in 全 if f[0] == '尺寸' for 號 in (f[3],) if 號 in 看.提過}

        def 哪塊(號):
            同 = [h for h, 頭 in 們.items() if 頭 == _頭(看, 號, 要)]
            return 同[0] if 號 in 看.提過 and (看.提過[號].類 == '單位' or 號 not in 們) and (len(同) == 1) else 號
        甲, 乙 = (哪塊(要[3]), 哪塊(要[4]))
        if 甲 == 乙:
            raise 不接('兩個是同一個')
        return (甲, 乙)
    們 = list(dict.fromkeys((號 for f in 全 if f[0] in ('尺寸', '尺寸比') for 號 in ((f[3], f[5]) if f[0] == '尺寸比' else (f[3],)) if 號 in 看.提過)))
    if len(們) > 2:
        from 詞形 import 單
        問字 = {單(w) for w in re.findall('[a-z]+', _問的原句(看).lower())}
        們 = [h for h in 們 if {單(w) for w in 看.叫(h).lower().split() if len(w) > 1} & 問字]
    if len(們) != 2 or any((f[0] in ('佔', '切', '圍') for f in 全)):
        raise 不接('兩個是哪兩個')
    for f in (f for f in 全 if f[0] == '量' and str(f[5]) == '2' and (f[4] in 看.提過) and all((_頭(看, h) == _頭(看, f[4]) for h in 們))):
        看.記下(f'{看.叫(f[4])} 有 2 個', f'算進去 {f[1]}：說了多大的剛好就是這兩個')
    return tuple(們)

def _塗的料(要, 事們, 看):
    面 = [f for f in 事們 if f[0] == '尺寸' and f[4] == '幾面']
    if len(面) != 1 or 要[-1] != 'x':
        return None
    if 要[0] == '尺寸' and 要[4] == '面積' and (要[3] in 看.提過) and (_頭(看, 要[3], 要) not in 法.說尺寸的字('體')) and (not any((要[3] in f[3:6] or _頭(看, 要[3], 要) == _頭(看, f[3], f) for f in 事們 if f[0] in _自己 and f[3] in 看.提過))):
        單 = 要[5]
    elif 要[0] == '尺寸' and 要[4] == '面積' and (要[3] == 面[0][3]) and (_頭(看, 要[3], 要) in 法.說尺寸的字('體')):
        單 = 要[5]
    elif 要[0] == '移轉' and 要[5] in 看.提過 and ((字 := 看.叫(要[5]).lower().split())[0] == 'square') and (len(字) > 1) and (not any((要[5] in f[3:] for f in 事們))):
        單 = 'square_' + 法.單位單數(字[1])
    else:
        return None
    return ['尺寸', *要[1:3], 面[0][3], '塗面積', 單, 'x']

def _扣掉門窗(要, 事們, 看):
    from 基本.查 import 字的用處
    if 要[0] == '尺寸' and 要[4] == '塗面積' and (not any((f[0] == '尺寸' and f[4] == '幾面' for f in 事們))):
        要 = [*要[:4], '面積', *要[5:]]
        return _扣掉門窗(要, 事們, 看) or 要
    if 要[0] != '尺寸' or 要[4] != '面積' or 要[-1] != 'x' or (not any((re.match('(?i)(?:.*, )?how many square ', d['原問句']) for d in 語.取欄(看.帳.行們, '問法')))):
        return None
    洞 = [f for f in 事們 if f[0] == '佔' and f[3] == 要[3] and (f[5] == '整塊') and ('牆上的洞' in 字的用處(_頭(看, f[4], f)))]
    return [*要[:4], '剩面積', *要[5:]] if 洞 else None

def _架子多長(要, 事們, 看):
    架 = [f for f in 事們 if f[0] == '尺寸' and f[4] in ('沿稜', '圈數')]
    if len(架) != 1 or 要[0] not in ('移轉', '量') or 要[-1] != 'x' or (要[-2] not in 看.提過) or (架[0][3] not in 看.提過) or (_頭(看, 要[-2], 要) != _頭(看, 架[0][3])) or any((f[0] in ('移轉', '量') and 要[-2] in f[3:] for f in 事們)):
        return None
    return ['尺寸', *要[1:3], 架[0][3], '圍長', '沒寫', 'x']
_後來的 = {'new', 'larger', 'bigger', 'enlarged'}

def _新舊差(要, 事們: list, 看):
    if 要[0] != '尺寸' or 要[4] not in _差:
        return None
    格, 單 = (要[4][:-1], 要[5])

    def 方的(f):
        邊, 冪 = (F(str(f[6])) * _單位(f[5])[1][1], {'周長': 1, '面積': 2, '體積': 3}[格])
        return (邊 / (_單位(f[5])[1][1] if 單 == '沒寫' else _單位(單)[1][1])) ** 冪 * (4 if 格 == '周長' else 1)
    邊們 = [f for f in 事們 if f[0] == '尺寸' and f[4] == '邊']
    if len(邊們) == 2 and len({f[3] for f in 邊們} & {*看.提過}) == 1 and all((f in 邊們 or f[0] == '相似' or (f[0] == '尺寸' and str(f[4]).startswith('形')) for f in 事們)):
        from 概念.行成事實 import 說哪時候
        時 = [{說哪時候(字.split()) for _, _, 字 in 看.文們(f)} - {''} for f in 邊們]
        if '現' in 時[0] and '現' not in 時[1] or ('原' in 時[1] and '原' not in 時[0]):
            邊們.reverse()
        if (差 := (方的(邊們[1]) - 方的(邊們[0]))) <= 0:
            raise 不接('沒有變多')
        return 差
    比們 = [f for f in 事們 if f[0] == '尺寸比' and f[4] == f[6] == '邊']
    塊們 = list(dict.fromkeys((h for f in 事們 if f[0] in ('尺寸', '尺寸比') for h in ([f[3], f[5]] if f in 比們 else [f[3]]) if h in 看.提過)))
    from 概念.行成事實 import 說哪時候
    後 = [h for h in 塊們 if _後來的 & {*看.叫(h).lower().split()}] or [h for h in 塊們 if any((說哪時候(看.叫(x).split()) == '原' for x in 塊們 if x != h))]
    if len(塊們) != 2 or len(後) != 1 or len(比們) > 1 or any((f not in 比們 and (f[0] != '尺寸' or f[3] not in 塊們) for f in 事們)):
        return None

    def 多大(h):
        自 = [f for f in 事們 if f[3] == h and (not str(f[4]).startswith('形'))]
        if 比們:
            return F(str(_算(_當作問(h, 格, 單, 事們, 看), 事們, 看, True)))
        if [f[4] for f in 自] != ['邊']:
            return F(str(_算(_當作問(h, 格, 單, 自, 看), 自, 看, True)))
        return 方的(自[0])
    差 = 多大(後[0]) - 多大(next((h for h in 塊們 if h != 後[0])))
    if 差 <= 0:
        raise 不接('沒有變多')
    return 差

def _邊變了(要, 事們: list, 看) -> tuple:
    變 = [f for f in 事們 if f[0] == '尺寸' and f[4] in _變]
    餘 = [f for f in 事們 if f not in 變]
    倍 = {f[4][:-1]: F(str(f[6])) for f in 變}
    if len({f[3] for f in 變}) != 1 or len(倍) != len(變) or ('都' in 倍 and len(倍) > 1):
        raise 不接('哪一塊、哪一邊變了幾倍，說不準')
    塊 = 變[0][3]
    各 = [v for k, v in 倍.items() if k != '都']

    def 乘幾(格):
        if '都' in 倍:
            return 倍['都'] ** {'面積': 2, '體積': 3, '周長': 1}[格]
        if 格 == '周長':
            if len(各) == 2 and 各[0] == 各[1]:
                return 各[0]
            raise 不接('長和寬變的倍數不一樣，周長要知道原來多長')
        if 格 == '面積' and len([v for v in 各 if v != 1]) > 2:
            raise 不接('三個方向都變了，問的是哪一面不知道')
        出 = F(1)
        for v in 各:
            出 *= v
        return 出
    差格 = 要[4][:-1] if 要[0] == '尺寸' and 要[4] in _差 else ''
    if 要[0] == '尺寸' and 要[4] in _變:
        return (乘幾(要[4][:-1]), 事們)
    if 要[0] == '尺寸' and 要[3] not in {f[3] for f in 餘 if f[0] == '尺寸' and 'x' not in f}:
        要 = [要[0], next((f[1] for f in 餘 if f[3] == 塊), 要[1]), 要[2], 塊, *要[4:]]
    if re.search('(?i)\\b(?:original|originally|old|before)\\b', _問的原句(看)):
        return (要, 餘)
    新 = []
    for f in 餘:
        if f[0] == '尺寸' and f[3] == 塊 and (not str(f[4]).startswith('形')):
            if f[4] in ('長', '寬', '高'):
                k = 倍.get('都', 倍.get(f[4], F(1)))
            elif f[4] in ('面積', '體積', '周長'):
                k = 乘幾(f[4])
            elif f[4] == '邊' and '都' in 倍:
                k = 倍['都']
            else:
                raise 不接(f'變了幾倍，{f[4]} 會變多少還不會')
            f = [*f[:6], str(F(str(f[6])) * k)]
        新.append(f)
    if 差格:
        後, 前 = (F(str(_算(_當作問(塊, 差格, 要[5], x, 看), x, 看))) for x in (新, 餘))
        if 後 <= 前:
            raise 不接('沒有變多')
        return (後 - 前, 新)
    return (要, 新)

def _水又倒進來(事們: list, 看) -> list:
    水 = [f for f in 事們 if f[0] == '尺寸' and f[4] == '水量']
    一塊 = len({g[3] for g in 事們 if g[0] == '尺寸'}) == 1
    液 = lambda f: _倒幾桶(看.叫(f[5])) or (_幾桶水(看.叫(f[5]) + ' of water') if 一塊 else '')
    動 = [f for f in 事們 if f[0] == '移轉' and f[5] in 看.提過 and 液(f)]
    if not 動 or any(('x' in f for f in 動)):
        return 事們
    if not 水 and len((深 := [f for f in 事們 if f[0] == '尺寸' and f[4] == '水深' and ('x' not in f)])) == 1:
        餘 = [f for f in 事們 if f[0] == '尺寸']
        單 = 液(動[0])
        水 = [[*深[0][:4], '水量', 單, str(_算(_當作問(深[0][3], '水量', 單, 餘, 看), 餘, 看))]]
        事們 = [水[0] if f is 深[0] else f for f in 事們]
    裝的 = {f[3] for f in 事們 if f[0] == '尺寸' and f[3] in 看.提過}
    if not 水 and len(裝的) == 1 and all((f[3] == '外' and (f[4] not in 看.提過 or f[4].startswith('不明')) for f in 動)):
        動們 = 動
        動 = [[*f[:4], *裝的, *f[5:]] for f in 動們]
        事們 = [next((n for o, n in zip(動們, 動) if o is f), f) for f in 事們]
    if not 水 and len((裝們 := {f[4] for f in 動})) == 1 and any((f[0] == '尺寸' and f[3] in 裝們 for f in 事們)):
        水 = [['尺寸', *動[0][1:3], *裝們, '水量', 液(動[0]), '0']]
        事們 = [*事們, 水[0]]
    if not 水:
        return 事們
    if len(水) != 1 or any((法.單位單數(液(f)) != 法.單位單數(水[0][5]) or (f[3] == '外') == (f[4] == '外') or (not re.fullmatch('\\d+(?:[./]\\d+)?', str(f[6]))) for f in 動)):
        raise 不接('水倒進倒出，單位或方向說不準')
    現 = F(str(水[0][6])) + sum(((1 if f[3] == '外' else -1) * F(str(f[6])) for f in 動))
    if 現 < 0:
        raise 不接('倒出去的比原來還多')
    塊 = [f for f in 事們 if f[0] == '尺寸' and f[3] == 水[0][3] and (f is not 水[0])]
    if {'長', '寬', '高'} <= {f[4] for f in 塊} and 現 > F(str(_算(_當作問(水[0][3], '體積', 水[0][5], 塊, 看), 塊, 看))):
        raise 不接('倒太多，滿出來了')
    return [[*f[:6], str(現)] if f is 水[0] else f for f in 事們 if not any((f is g for g in 動))]

def _圍掉的(要, 事們, 看) -> list:
    if 要[0] != '量' or 要[-1] != 'x' or '剩下' not in 看.帳.問法 or (要[4] not in 看.提過):
        return []
    名 = 看.叫(要[4]).lower().split()
    if len(名) < 3 or 名[1] != 'of' or (not 法.是圍物(名[-1])) or (not _單位(名[0])[1]):
        return []
    return [f for f in 事們 if f[0] == '圍' or (f[0] == '尺寸' and f[4] in ('沿稜', '圈數'))]

def _長方形的一邊(事們, 看, 正) -> list:
    出 = list(事們)
    for 號 in dict.fromkeys((f[3] for f in 事們 if f[0] == '尺寸' and f[4] == '一條邊' and (not 正(f[3])))):
        邊們 = [f for f in 出 if f[0] == '尺寸' and f[3:5] == [號, '一條邊']]
        長寬 = {f[4]: str(f[6]) for f in 出 if f[0] == '尺寸' and f[3] == 號 and (f[4] in ('長', '寬'))}
        if len(長寬) == 2 and all((str(f[6]) in 長寬.values() for f in 邊們)):
            出 = [f for f in 出 if f not in 邊們]
        elif len(邊們) == 1 and 'x' not in map(str, 邊們[0]) and (len(長寬) < 2) and (號 in 看.提過) and any((法.圖形是哪種(w) == '長方' or w == 'rectangle' for w in _全名(看, 號).split())):
            出 = [[*f[:4], '寬' if '長' in 長寬 else '長', *f[5:]] if f is 邊們[0] else f for f in 出]
    return 出

def _每邊都這樣(事們, 看) -> list:
    if not any((f[0] == '尺寸' and f[4] == '一條邊' for f in 事們)):
        return 事們
    形 = {看.換(f, 看.帳.填)[3]: f[4] for f in 看.帳.事實 if f[0] == '尺寸' and f[4].startswith('形')}
    正 = lambda 號: 形.get(號, '') in ('形正方', '形正方體') or (號 in 看.提過 and any((w in 法.說尺寸的字('哪幾邊的說法')['每邊一樣'] or 法.圖形是哪種(w) in ('正方', '正方體') for w in [*_全名(看, 號).split(), *看.叫(號).lower().split()])))
    事們 = _長方形的一邊(事們, 看, 正)
    if (不知 := next((f for f in 事們 if f[0] == '尺寸' and f[4] == '一條邊' and (not 正(f[3]))), None)):
        raise 不接(f'{不知[3]} 有一邊是 {不知[6]}，沒說它四邊一樣長')
    多邊 = lambda 號: 號 in 看.提過 and _頭(看, 號) in 法.說尺寸的字('多邊') and (法.圖形是哪種(_頭(看, 號)) != '正方')
    return [[*f[:4], '每一邊' if 多邊(f[3]) else '邊', *f[5:]] if f[0] == '尺寸' and f[4] == '一條邊' else f for f in 事們]

def _圍剩(要, 圍掉, 事們, 看):
    事們 = _每邊都這樣(事們, 看)
    有 = [f for f in 事們 if f[0] not in _自己 and 要[4] in f[3:] and (f is not 要)]
    名 = 看.叫(要[4]).lower().split()
    if not 有:
        條 = [f for f in 事們 if f[0] == '尺寸' and f[4] == '長' and (f[3] in 看.提過) and (_頭(看, f[3], f) == 名[-1]) and (_單位(f[5])[1] == _單位(名[0])[1])]
        事們, 有 = ([f for f in 事們 if not any((f is g for g in 條))], [['量', *f[1:3], '', 要[4], f[6]] for f in 條])
    if len(有) != 1 or 有[0][0] != '量' or (not re.fullmatch('\\d+(?:[./]\\d+)?', str(有[0][5]))):
        raise 不接(f'{看.叫(要[4])} 本來有多少說不準')
    誰們 = {f[4] if f[0] == '圍' else f[3] for f in 圍掉 if f[0] == '圍' or f[4] == '沿稜' or (not any((g[0] == '圍' for g in 圍掉)))}
    if len(誰們) != 1:
        raise 不接('圍了好幾樣，用掉多少分不清')
    自己 = [f for f in 事們 if f[0] in _自己 and (not (f[0] == '尺寸' and f[4].startswith('形')))]
    誰 = 誰們.pop()
    if not any((誰 in f[3:6] for f in 自己 if f[0] != '圍')) and 誰 in 看.提過 and (len((同 := {f[3] for f in 自己 if f[0] == '尺寸' and f[3] in 看.提過 and (_頭(看, f[3], f) == _頭(看, 誰))})) == 1):
        誰 = 同.pop()
    if any((看.角色(f) == '一個一個圍' for f in 圍掉)):
        raise 不接('做了幾個沒說')
    if any((看.角色(f) == '圍到不夠' for f in 圍掉)):
        return F(str(有[0][5])) % F(str(_算(_當作問(誰, '圍長', 名[0], 自己, 看), 自己, 看)))
    用 = F(str(_算(_當作問(誰, '圍長', 名[0], 自己, 看), 自己, 看))) * max(1, sum((f[0] == '圍' for f in 圍掉)))
    if 用 > F(str(有[0][5])):
        raise 不接('不夠圍一圈')
    return F(str(有[0][5])) - 用

def _圍得幾個(要, 事們, 看):
    圍的 = [f for f in 事們 if f[0] == '圍' and 看.角色(f) in ('一個一個圍', '圍到不夠')]
    if len(圍的) != 1 or (要[0] not in ('量', '移轉', '裝載', '圍') and 要[4:5] != ['個數']) or (str(要[-1]) != 'x' and 要[0] != '圍') or (not any((x in 看.提過 and _頭(看, x) == _頭(看, 圍的[0][4]) for x in 攤(要[3:-1])))):
        return None
    事們 = [f for f in _每邊都這樣(事們, 看) if f not in 圍的]
    有 = [(看.叫(f[4]).lower().split()[0], f[5]) for f in 事們 if f[0] == '量' and f[4] in 看.提過 and (len((名 := 看.叫(f[4]).lower().split())) > 2) and (名[1] == 'of') and 法.是圍物(名[-1])]
    條 = [f for f in 事們 if f[0] == '尺寸' and f[4] == '長' and (f[3] in 看.提過) and 法.是圍物(_頭(看, f[3], f))]
    有 += [(f[5], f[6]) for f in 條]
    if len(有) != 1 or not re.fullmatch('\\d+(?:[./]\\d+)?', str(有[0][1])):
        raise 不接('本來有多長說不準')
    自己 = [f for f in 事們 if f[0] in _自己 and f not in 條 and (not (f[0] == '尺寸' and f[4].startswith('形')))]
    誰 = next((f[3] for f in 自己 if f[0] == '尺寸' and f[3] in 看.提過 and (_頭(看, f[3], f) == _頭(看, 圍的[0][4]))), 圍的[0][4])
    自己.append([*圍的[0][:4], 誰, *圍的[0][5:]])
    return F(str(有[0][1])) // F(str(_算(_當作問(誰, '圍長', 有[0][0], 自己, 看), 自己, 看)))

def _貼的那張(要, 事們, 看) -> bool:
    return any((f[0] == '尺寸' and f[4] in ('邊', '一條邊') and (f[3] in 看.提過) and any((x in 看.提過 and _頭(看, f[3], f) == _頭(看, x) for x in 攤(要[3:-1]))) for f in 事們))

def _貼滿幾張(要, 事們, 看):
    面 = [f for f in 事們 if f[0] == '尺寸' and f[4] == '幾面']
    物 = next((x for x in 攤(要[3:-1]) if x in 看.提過 and _頭(看, x) != _頭(看, 面[0][3])), None) if len(面) == 1 and 要[0] in ('裝載', '移轉', '量', '做量') and (str(要[-1]) == 'x') else None
    張 = [f for f in 事們 if f[0] == '尺寸' and f[4] in ('邊', '一條邊') and (f[3] in 看.提過) and 物 and (_頭(看, f[3], f) == _頭(看, 物))]
    if len(張) != 1 or any((f[0] == '率' for f in 事們)):
        return None
    if {f[4] for f in 事們 if f[0] == '尺寸' and f[3] == 張[0][3]} != {張[0][4]}:
        return None
    箱 = [f for f in 事們 if f[0] == '尺寸' and f[3] == 面[0][3]]
    單 = 張[0][5]
    邊 = F(str(張[0][6]))
    一邊 = lambda f: F(_直接([[*f[:4], '長', *f[5:]]], [*要[:3], f[3], '長', 單, 'x'], '長', 看))
    if any((一邊(f) % 邊 for f in 箱 if f[4] in ('長', '寬', '高', '邊'))):
        raise 不接('貼不整齊，要不要剪開沒說')
    return F(str(_算(_當作問(面[0][3], '塗面積', 'square_' + 單, 箱, 看), 箱, 看))) / 邊 ** 2

def _當作問(號, 性, 單, 全, 看):
    f = next((f for f in 全 if f[0] in ('尺寸', '尺寸比') and 號 in f[3:6]), None)
    if not f:
        raise 不接('沒說過多大')
    return ['尺寸', *f[1:3], 號, 性, 單, 'x']

def 面積多大(號: str, 要, 看) -> F:
    return 一格多大(號, '面積', 要[5], 看)

def 一格多大(號: str, 格: str, 單: str, 看) -> F:
    自 = [f for f in (看.換(g, 看.帳.填) for g in 看.帳.事實) if f[0] == '尺寸' and f[3] == 號 and ('x' not in map(str, f))]
    try:
        return F(str(_算(_當作問(號, 格, 單, 自, 看), 自, 看, True)))
    except (不接, 排表.接不上, 法.不懂, 法.條件不夠) as e:
        raise 分不清(f'尺寸：{e}') from e

def _合或差(要, 全, 看, 有號=False):
    甲, 乙 = _兩塊(要, 全, 看)
    單 = 要[6]
    if 單 == '沒寫':
        單們 = {re.sub('^(?:square|cubic)_', '', f[5]) for f in 全 if f[0] == '尺寸' and f[3] != '圓周率'}
        原 = {str(_單位(x)[1][:3]) for x in 單們}
        if len(原) != 1:
            raise 不接('答案用哪個單位沒說')
        單 = {'面積': 'square_', '體積': 'cubic_'}.get(要[5], '') + next(iter(單們))
    頭們 = {_頭(看, 號) for 號 in (甲, 乙)}
    餘 = [f for f in 全 if not (要[4] == '兩個' and f[0] == '量' and (str(f[5]) == '2') and (f[4] in 看.提過) and (_頭(看, f[4]) in 頭們))]

    def 多大(號):
        說的 = [f for f in 餘 if f[0] == '尺寸' and f[3:5] == [號, 要[5]]]
        問 = _當作問(號, 要[5], 單, 餘, 看)
        return F(_直接(說的, 問, 要[5], 看) if len(說的) == 1 and 單 != '沒寫' else _算(問, 餘, 看, True))
    a, b = (多大(甲), 多大(乙))
    if a != b:
        看.各份 = [*getattr(看, '各份', []), str(a), str(b)]
    向 = 比多大問.方向(next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), '')) if 要[0] == '尺寸差' and 要[4] != '兩個' else 0
    if 向 * (a - b) < 0:
        raise 不接('問的方向跟大小相反')
    return a + b if 要[0] == '尺寸合' else a - b if 有號 else abs(a - b)

def _外圍(要, 全, 看):
    環們 = [f for f in 全 if f[0] == '尺寸' and f[4] == '環寬']
    if len(環們) != 1:
        raise 不接('外面那一圈多寬，沒說或不只一個')
    環 = 環們[0]
    內 = {f[4] for f in 全 if f[0] == '圍' and f[3] == 環[3] and (f[4] in 看.提過)} or {f[3] for f in 全 if f[0] == '尺寸' and f is not 環 and (f[3] in 看.提過)}
    if len(內) != 1:
        raise 不接('那一圈圍著哪一塊，分不出')
    內 = 內.pop()
    if not any((f[0] == '尺寸' and f[3] == 內 for f in 全)):
        同 = {f[3] for f in 全 if f[0] == '尺寸' and f is not 環 and (f[3] in 看.提過) and (_頭(看, f[3], f) == _頭(看, 內))}
        內 = 同.pop() if len(同) == 1 else 內
    種, 剩 = (要[4][1:], [f for f in 全 if f is not 環 and f[0] != '圍'])
    單 = 要[5] if 要[5] != '沒寫' else {'面積': 'square_'}.get(種, '') + 環[5]
    if 種 == '面積':
        return _合或差(['尺寸合', *要[1:3], 內, 環[3], '面積', 單, 'x'], 全, 看)
    if _頭(看, 內) in 法.說尺寸的字('圓'):
        raise 不接('圓的外面那一圈，還不會')
    寬 = F(_直接([[*環[:4], '長', *環[5:]]], [*要[:3], 環[3], '長', 單, 'x'], '長', 看))
    底 = F(_算(_當作問(內, 種, 單, 剩, 看), 剩, 看, True))
    return 底 + 寬 * (8 if 種 == '周長' else 2)

def _內圈(要, 全, 看):
    環們 = [f for f in 全 if f[0] == '尺寸' and f[4] == '內環寬']
    if len(環們) != 1:
        raise 不接('裡面那一圈多寬，不只一個')
    環, 剩 = (環們[0], [f for f in 全 if f[0] == '尺寸' and f[4] != '內環寬'])
    塊們 = {f[3] for f in 剩 if f[3] in 看.提過 and f[3] != 環[3]}
    if len(塊們) != 1 or any((f[0] not in ('尺寸', '圍') for f in 全)):
        raise 不接('裡面那一圈鋪在哪一塊，分不出')
    塊, 種 = (塊們.pop(), 要[4].removeprefix('內').removeprefix('剩'))
    if 種 not in ('長', '寬', '周長', '面積'):
        raise 不接('裡面那一圈，問的還不會')
    同 = lambda a, b: a == b or (a in 看.提過 and _頭(看, a, 要) == _頭(看, b))
    if 同(要[3], 塊) and 要[4] == 種 and (not {'inner', 'inside'} & {*_全名(看, 要[3], 要).split()}):
        return F(_算(_當作問(塊, 種, 要[5], 剩, 看), 剩, 看, True))
    單 = 環[5]
    長, 寬邊 = (F(_算(_當作問(塊, x, 單, 剩, 看), 剩, 看, True)) for x in ('長', '寬'))
    環寬 = F(_直接([[*環[:4], '長', *環[5:]]], [*要[:3], 環[3], '長', 單, 'x'], '長', 看))
    內長, 內寬 = (長 - 2 * 環寬, 寬邊 - 2 * 環寬)
    if 內長 <= 0 or 內寬 <= 0:
        raise 不接('那一圈比整塊還寬')
    if 種 == '面積':
        值 = 長 * 寬邊 - 內長 * 內寬 if 同(要[3], 環[3]) and 要[4] == '面積' else 內長 * 內寬
    else:
        值 = {'長': 內長, '寬': 內寬, '周長': 2 * (內長 + 內寬)}[種]
    if 要[5] == '沒寫':
        return 值
    問, 尺 = (_單位(要[5])[1], _單位(單)[1])
    if 問[3] != (2 if 種 == '面積' else 1):
        raise 不接('問的單位跟問的東西對不上')
    return 值 * (F(尺[1]) / F(問[1])) ** 問[3]

def _算得出(號, 全, 看) -> bool:
    格 = {f[4] for f in 全 if f[0] == '尺寸' and f[3] == 號}
    return len(格) >= 2 or (bool(格) and ('square' in _全名(看, 號).split() or bool(格 & {'邊', '每一邊', '半徑', '直徑'})))

def _舊路會看錯的(要, 全, 看, 得) -> None:
    if 要[0] != '尺寸':
        return
    出 = [str(F(str(得)) / 3)] if 要[3] in 看.提過 and _頭(看, 要[3], 要) == 'yard' else []
    if 要[4] in ('邊', '每一邊') and 'square' in _全名(看, 要[3], 要) + ' ' + ' '.join((_全名(看, f[3], f) for f in 全 if f[0] == '尺寸' and f[3] in 看.提過)):
        出.append(str(F(str(得)) * 4))
    if 要[4] == '面積' and len((圈 := [f for f in 全 if f[0] == '尺寸'])) == 1 and (圈[0][4] == '周長'):
        出.append(str(F(str(圈[0][-1])) ** 2))
    if 要[4] == '面積' and [f[4] for f in 全 if f[0] == '尺寸' and f[4] == '周長'] and (len((邊 := [f for f in 全 if f[0] == '尺寸' and f[4] in ('長', '寬')])) == 1):
        出.append(str(F(str(next((f[-1] for f in 全 if f[0] == '尺寸' and f[4] == '周長')))) / 2 * F(str(邊[0][-1]))))
    for f in [f for f in 全 if f[0] == '尺寸比' and f[3] == f[5] and (str(f[8]) not in ('0', ''))]:
        餘 = [g for g in 全 if g is not f]
        for 格 in (f[4], f[6]):
            if 格 == 要[4]:
                出.append(str(abs(F(str(f[8])))))
                continue
            try:
                出.append(str(_算(要, [*餘, ['尺寸', *f[1:4], 格, f[9], str(abs(F(str(f[8]))))]], 看)))
            except Exception:
                pass
    if (出 := [x for x in 出 if x != str(得)]):
        看.各份 = [*getattr(看, '各份', []), *出]

def _跟別塊比(要, 全, 看):
    中 = [f for f in 全 if f[0] == '尺寸比' and f[3] != f[5] and (要[3:5] == f[3:5] or 要[3:5] == f[5:7])]
    if not 中:
        return None
    if len((自己 := [f for f in 全 if f[0] == '尺寸' and f[3:5] == 要[3:5]])) == 1:
        return _直接(自己, 要, 要[4], 看)
    if len(中) > 1 or any((f[0] == '尺寸' and f[3:5] == 要[3:5] for f in 全)):
        raise 不接('比了不只一次')
    f = 中[0]
    餘 = [g for g in 全 if g is not f]
    倍, 差, 單 = (F(f[7]), F(f[8]), 要[5] if 要[5] != '沒寫' else f[9])
    if 差:
        (_, u), (_, v) = (_單位(f[9]), _單位(單))
        差 = 差 * u[1] ** u[3] / v[1] ** v[3]
    別 = f[5:7] if 要[3:5] == f[3:5] else f[3:5]
    說的 = [g for g in 餘 if g[0] == '尺寸' and g[3:5] == 別]
    維 = lambda 哪: {'面積': 2, '體積': 3}.get(哪, 1)
    if 維(f[4]) != 維(f[6]):
        if len(說的) != 1 or not re.fullmatch('\\d+(?:[./]\\d+)?', str(說的[0][6])):
            raise 不接('面積跟邊長比，那一個多大沒直接說')
        return F(str(說的[0][6]))
    問 = _當作問(*別, 單, 餘, 看)
    值 = F(_直接(說的, 問, 別[1], 看) if len(說的) == 1 and 單 != '沒寫' else _算(問, 餘, 看, True))
    出 = 倍 * 值 + 差 if 別 == f[5:7] else (值 - 差) / 倍
    if 出 <= 0:
        raise 不接('變成負的')
    return 出

def _要剪的那條(f, 看) -> list:
    import 換成問的單位
    if 看.問 or f[0] != '尺寸' or f[4] != '長' or (not re.fullmatch('\\d+(?:[./]\\d+)?', str(f[6]))) or (len([g for g in 看.帳.事實 if g[0] == '尺寸' and 'x' not in 攤(g)]) != 1):
        return []
    分的 = {g[4] for g in 看.帳.事實 if g[0] == '裝載' and 看.角色(g) == '全裝' and (g[4] in 看.提過)}
    倍 = 換成問的單位.倍(f[5].strip('"'), 看.叫(*分的)) if len(分的) == 1 else None
    if not 倍 or any((g[0] == '量' and g[4] in 分的 for g in 看.帳.事實)):
        return []
    出 = ['量', f'{f[1]}條', f[2], '那裡', *分的, str(F(str(f[6])) * 倍)]
    看.抄來源(f, 出, '持有')
    return 出

def _剪成幾段(要, 全, 看):
    中 = [f for f in 全 if f[0] == '切' and f[5] != '等分']
    if len(中) != 1 or _塊(要, 全, 看) is not 中[0]:
        return None
    長 = [f for f in 全 if f[0] == '尺寸' and f[3] == 中[0][3]]
    if [f[4] for f in 長] != ['長']:
        return None
    幾 = F(_算(_當作問(中[0][3], '長', 中[0][5], 長, 看), 長, 看)) / F(str(中[0][6]))
    if 幾.denominator != 1:
        raise 不接('剪不剛好，有剩下')
    return 幾

def _兩個一樣(要, 全, 看) -> list:
    if any((f[0] == '切' and f[3] == f[4] for f in 全)):
        全 = [f for f in 全 if f[0] != '尺寸比' or f[5] != '兩個']
    說過 = {g[4] for g in [*全, 要] if g[0] == '尺寸'}
    if '高' in 說過 and '長' not in 說過:
        全 = [[*f[:4], '高', f[5], '高', *f[7:]] if f[0] == '尺寸比' and f[4] == f[6] == '長' and str(f[8]).startswith('-') else f for f in 全]
    出 = []
    if any((f[0] == '尺寸比' and f[3] in 看.提過 and (f[3:5] == f[5:7]) for f in 全)):
        raise 不接('比的兩個分不開')
    for f in 全:
        if f[0] != '尺寸比' or (f[5] != '兩個' and f[4] != '大小') or 要[0] != '尺寸':
            出.append(f)
            continue
        們 = f[3:6:2]
        if f[5] == '兩個' and f[3] in 看.提過:
            別的 = {g[3]: _頭(看, g[3], g) == _頭(看, f[3], f) or _單字名(看, g, f) for g in 全 if g[0] == '尺寸' and g[3] != f[3] and (g[3] in 看.提過)}
            們 = [f[3], *([k for k, 同 in 別的.items() if 同] or 別的)]
            if len(們) != 2:
                raise 不接('跟哪一個一樣')
        elif f[5] == '兩個':
            頭 = _頭(看, 要[3], 要)
            們 = list(dict.fromkeys((g[3] for g in 全 if g[0] == '尺寸' and g[3] in 看.提過 and (_頭(看, g[3], g) == 頭) or (g[0] == '尺寸' and g[3] in 看.提過 and _單字名(看, g, 要)))))
            if len(們) != 2 or 要[3] not in 們:
                raise 不接('兩個是哪兩個')
        if 要[3] not in 們:
            continue
        那 = next((x for x in 們 if x != 要[3]))
        有 = {g[4] for g in 全 if g[0] == '尺寸' and g[3] == 要[3]}
        if f[4] != '大小' and f[4] in 有 and (要[3] != f[3]):
            出 = [g for g in 出 if g[0] != '尺寸' or g[3] != 那]
            全 = [g for g in 全 if g[0] != '尺寸' or g[3] != 那]
            continue
        出 += [[*f[:3], *們[:1], 性, 們[1], 性, *f[7:]] if f[3] in 看.提過 else [*f[:3], 要[3], 性, 那, 性, '1', '0', '沒寫'] for 性 in ([f[4]] if f[4] != '大小' else dict.fromkeys((g[4] for g in 全 if g[0] == '尺寸' and g[3] == 那))) if 性 not in 有]
    return 出

def _放在上面的(要, 全, 看) -> list:
    for f in [f for f in 全 if f[0] == '佔' and f[5] == '整塊']:
        小的 = [g for g in 全 if g[0] == '尺寸' and g[3] == f[4]]
        if not 小的 or any((g[1].split('.')[0] == f[1].split('.')[0] for g in 小的)):
            continue
        餘 = [g for g in 全 if g is not f]
        if 要[0] == '尺寸' and 要[4] != '剩面積':
            全 = 餘
            continue
        單 = next((g[5] if g[4] == '面積' else f'square_{g[5]}' for g in 小的 if g[5] != '沒寫'), '沒寫')
        全 = [*(g for g in 餘 if g not in 小的), [*f[:5], 單, str(_算(_當作問(f[4], '面積', 單, 小的, 看), 小的, 看))]]
    return 全

def _單字名(看, g, 要) -> bool:
    甲, 乙 = (_全名(看, g[3], g).split(), _全名(看, 要[3], 要).split())
    return len(甲) > 1 and len(甲[-1]) == 1 and (len(乙[-1]) == 1) and (甲[:-1] == 乙[:-1])

def _問的原句(看) -> str:
    return next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), '')

def _問一段(要, 事們, 看):
    單 = 看.提過.get(要[5]) if 要[0] == '率' and str(要[6]) == 'x' else None
    if 單 is None or 單.類 != '單位' or len([f for f in 事們 if f[0] == '切' and f[5] == '等分' and (f[4] == 要[4])]) != 1:
        return None
    return ['尺寸', *要[1:3], 要[4], '長', 單.字, 'x']

def _切成幾份(要, 全, 看):
    中 = [f for f in 全 if f[0] == '切' and f[5] == '等分']
    if not 中:
        return None
    f, 餘 = (中[0], [g for g in 全 if g not in 中])
    if len(中) > 1:
        raise 不接('切了不只一次')
    if 要[0] == '尺寸合' and 要[4] == '兩個' and (f[6] == '2') and (要[5] in ('面積', '體積')):
        return F(_算(_當作問(f[3], *要[5:7], 餘, 看), 餘, 看))
    要 = _問一段(要, 中, 看) or 要
    if 要[0] != '尺寸':
        raise 不接('切開以後問的不是一塊多大')
    if f[3] == f[4]:
        說的 = [g for g in 餘 if g[0] == '尺寸' and g[3] == f[3]]
        if 要[4] not in ('面積', '體積') and 看.角色(f) != '尺寸相比':
            raise 不接(f'切開以後每一塊的{要[4]}，要看從哪邊切')
        每 = {w.lower() for _, _, w in 看.文們(要)} | {*_全名(看, 要[3], 要).split()}
        if _頭(看, 要[3], 要) != _頭(看, f[3], f) or len(說的) != 1 or 說的[0][4] != 要[4]:
            raise 不接('只說了合起來多大，問的不是一個有多大')
        要 = [*要[:3], f[3], *要[4:]]
        if '合計' in 看.帳.問法:
            return _直接(說的, 要, 要[4], 看)
        if not 每 & {'each', 'every'} and (not any((格 == '依' for 格, _, _ in 看.文們(f)))) and (not any((g[0] == '尺寸比' for g in 看.帳.事實))) and (not re.search('(?i)\\b(?:each|every)\\b', _問的原句(看))):
            raise 不接('每一個是不是一樣大，沒說')
        return _直接(說的, 要, 要[4], 看) / int(f[6])
    頭, 每 = (_頭(看, 要[3], 要), {w.lower() for _, _, w in 看.文們(要)} | {*_全名(看, 要[3], 要).split()})
    是小 = 要[3] == f[4] != f[3] or (頭 in {_頭(看, f[4], f) if f[4] in 看.提過 else 'half', 'piece', 'part', 'section', 'half'} and (頭 != _頭(看, f[3]) or 每 & {'each', 'every', 'one', 'smaller', 'small', 'new'})) or (頭 != _頭(看, f[3]) and 法.圖形是哪種(頭) and bool(每 & {'each', 'every', 'one'}))
    只有長 = {g[4] for g in 餘 if g[0] == '尺寸' and g[3] == f[3]} == {'長'}
    方 = 法.圖形是哪種(頭) if 頭 == _頭(看, f[3]) else None
    if 是小 and 要[4] in ('邊', '周長') and (方 in ('正方', '正方體')) and ((段 := round(int(f[6]) ** (1 / (3 if 方 == '正方體' else 2)))) ** (3 if 方 == '正方體' else 2) == int(f[6])):
        from 基本.查 import 字的用處
        說 = {u for w in re.findall('[a-z]+', _問的原句(看).lower()) for u in 字的用處(w)}
        合 = 要[4] == '周長' and '每一個' not in 說 and ('合計' in 看.帳.問法 or bool({'說加起來', '合起來'} & 說))
        return F(_算(_當作問(f[3], *要[4:6], 餘, 看), 餘, 看)) / 段 * (int(f[6]) if 合 else 1)
    if 是小 and 要[4] not in ('面積', '體積') and (not (要[4] == '長' and 只有長)):
        raise 不接(f'切開以後每一塊的{要[4]}，要看從哪邊切')
    if not 是小 and (頭 != _頭(看, f[3]) or 只有長):
        raise 不接('問的不是切的那塊')
    return F(_算(_當作問(f[3], *要[4:6], 餘, 看), 餘, 看)) / (int(f[6]) if 是小 else 1)

def _好幾條(要, 事們, 看):
    import 同名
    if '+' not in str(要[3]) and 要[3] not in 看.提過:
        return None
    底 = 同名.底名(看.叫(要[3].split('+')[0]))
    if '+' not in str(要[3]) and (not 看.提過[要[3]].多):
        量過 = {h for f in 事們 if f[0] == '尺寸' and f[3] in 看.提過 for h in [f[3]] if 同名.底名(看.叫(h)) == 底}
        另 = {h for h in 量過 if {*看.叫(h).lower().split()[:-1]} & {'another', 'other', *同名.第幾}}
        說了誰的 = bool(re.search(f"(?i)(?:'s|s') (?:[a-z]+ )*{re.escape(底.split()[-1])}\\b", _問的原句(看)))
        if len(量過) > 1 and 另 and (not 說了誰的) and (not _修飾(看, 要[3], 要)) and (not {'more', 'longer'} & {w.lower() for _, _, w in 看.文們(要)}):
            return (None, 題目沒說('尺寸：有好幾個，問的是哪一個沒說'))
        return None
    if 要[4] not in ('長', '高', '寬'):
        return None
    們 = 要[3].split('+') if '+' in 要[3] else [h for h, x in 看.提過.items() if 同名.底名(x.字) == 底]
    if 們 == [要[3]]:
        說過 = list(dict.fromkeys((h for f in 事們 if f[0] in ('尺寸', '尺寸比') for h in ((f[3], f[5]) if f[0] == '尺寸比' else (f[3],)) if h in 看.提過)))
        們 = 說過 if all((同名.底名(看.叫(h)).split()[-1] == 底 for h in 說過)) else 們
    長們 = {f[3]: f for f in 事們 if f[0] == '尺寸' and f[4] == 要[4] and (f[3] in 們)}
    if len(們) < 2:
        return None
    if '合計' not in 看.帳.問法 or 要[4] != '長':
        return (None, 題目沒說('尺寸：有好幾個，問的是哪一個沒說'))
    單位們 = {str(f[5]) for f in 長們.values()} | {str(f[9]) for f in 事們 if f[0] == '尺寸比' and len(f) > 9 and (str(f[8]) not in ('0', ''))}
    單 = 要[5] if 要[5] != '沒寫' else 單位們.pop() if len(單位們) == 1 else ''
    就是這幾條 = lambda f: any((同名.底名(看.叫(h) if h in 看.提過 else str(h).lower()).split()[-1] == 底.split()[-1] and str(n) == str(len(們)) for h, n in {'量': [f[4:6]], '移轉': [f[5:7]], '做量': [f[5:7]]}.get(f[0], [])))
    餘 = [f for f in 事們 if f[0] != '做' and (not 就是這幾條(f))]
    if 單 and any((f[0] == '尺寸比' for f in 餘)) and all((f[0] in ('尺寸', '尺寸比') and f[4] == '長' for f in 餘)):
        return (str(sum((F(_算(_當作問(h, '長', 單, 餘, 看), 餘, 看)) for h in 們))), '')
    if len(長們) != len(們) or len([f for f in 事們 if f[0] == '尺寸' and f[3] in 們]) != len(們) or any((f[0] != '尺寸' for f in 餘)) or (len({法._單數(str(f[5]).lower()) for f in [*長們.values(), 要]} - {'沒寫'}) != 1):
        return (None, '尺寸：不是每一條都說了多長，或單位不一樣，合起來多長還不會算')
    return (str(sum((F(str(f[6])) for f in 長們.values()))), '')

def 算多大(要, 全, 看):
    try:
        return F(str(_算(要, 全, 看, True)))
    except (不接, 排表.接不上, 法.不懂, 法.條件不夠, 分不清):
        return None

def _指哪一塊(要, 全, 看):
    if 要[0] != '尺寸' or 要[3] not in 看.提過 or any((要[3] in f[3:6] for f in 全 if f[0] in _自己)):
        return 要
    from 基本.查 import 字的用處
    字們 = _全名(看, 要[3], 要).split()
    塊們 = list(dict.fromkeys((h for f in 全 if f[0] in _自己 for h in f[3:6] if h in 看.提過)))
    新的 = [h for h in 塊們 if 'new' in 看.叫(h).lower().split()]
    舊的 = [h for h in 塊們 if h not in 新的]
    from 概念.行成事實 import 說哪時候
    同種 = len({_頭(看, h) for h in [要[3], *塊們]}) == 1
    中 = 新的 if 字們[-1] == 'new' else 舊的 if 新的 and (字們[-1] in ('original', 'old') or (同種 and 說哪時候(字們) == '原')) else 塊們 if 字們[0] in ('enclosed', 'fenced') and len(塊們) == 1 and any((法.是圍物(w) for w in 看.叫(塊們[0]).lower().split())) else []
    return _當作問(中[0], 要[4], 要[5], 全, 看) if len(中) == 1 else 要

def _算(要, 全, 看, 一塊=False):
    if (拼 := 拼形狀.算(要, 全, 看, sys.modules[__name__])) is not None:
        return 拼
    if 要[0] == '尺寸' and 要[4] in ('長', '寬', '高') and all((f[0] == '尺寸' and 'x' not in f for f in 全)) and (sum((f[3:5] == 要[3:5] for f in 全)) == 1):
        return _直接(全, 要, 要[4], 看)
    if 要[0] == '尺寸' and 要[4] not in ('用量', '塗面積', '個數'):
        全 = [f for f in 全 if not (f[0] == '尺寸' and f[4] == '幾面')]
    if 要[0] == '尺寸' and 要[4] in ('體積', '表面積', '稜和') and (要[3] in 看.提過) and (_頭(看, 要[3], 要) in 法._詞['尖的圓的']):
        raise 不接(f'{看.叫(要[3])} 的{要[4]}還不會算')
    if 要[0] == '尺寸' and 要[4] == '體積' and any((f[0] == '尺寸' and f[4] in ('高', '體積') for f in 全)) and any((_水(f, 看) or (f[0] == '尺寸' and f[4] in ('水深', '水量', '幾分滿')) for f in 全)) and re.search('(?i)\\bdo(?:es)? .+ hold\\b', next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), '')):
        raise 不接('現在裝了多少說了，hold 問的是現在有多少，還是最多裝多少，分不清')
    原問 = ' '.join((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')))
    if (得 := _切的錢(要, 全, 看)) is not None:
        return 得
    塊們 = [f for f in 全 if f[0] == '佔' and f[5] == '整塊' and str(f[6]).isdigit() and (int(f[6]) > 1)]
    if 要[0] == '尺寸' and 要[4] == '剩面積' and (len(塊們) == 1) and (塊們[0][3] == 要[3] or not any((f[0] == '尺寸' and f[3] == 要[3] for f in 全))) and (not any((f[0] == '佔' and f is not 塊們[0] for f in 全))):
        小塊 = [f for f in 全 if f[0] == '尺寸' and f[3] == 塊們[0][4]]
        餘 = [f for f in 全 if f is not 塊們[0] and f not in 小塊]
        單 = 要[5] if 要[5] != '沒寫' else next(('square_' + re.sub('^square_', '', f[5]) for f in 餘 if f[0] == '尺寸' and f[3] == 塊們[0][3] and (f[5] != '沒寫')), '沒寫')
        剩 = F(str(_算(_當作問(塊們[0][3], '面積', 單, 餘, 看), 餘, 看))) - int(塊們[0][6]) * F(str(_算(_當作問(塊們[0][4], '面積', 單, 小塊, 看), 小塊, 看)))
        if 剩 <= 0:
            raise 不接('扣掉的比整塊還大')
        return 剩
    if 塊們 and (not (要[3] in 看.提過 and '合計' in 看.帳.問法 and (_頭(看, 要[3], 要) == _頭(看, 塊們[0][4])))):
        raise 不接('扣掉好幾塊一樣的，這種問法還不會算')
    if 要[4:5] == ['六面']:
        要, 幾面 = ([*要[:4], '表面積', *要[5:]], [])
    else:
        幾面 = [f[-1] for f in 看.帳.事實 if f[0] == '量' and str(看.叫(f[-2])).lower().split()[-1:] in (['face'], ['faces'], ['surface'], ['surfaces'])]
    if 要[0] == '尺寸' and 要[4] == '表面積' and 幾面 and ({*map(str, 幾面)} != {'6'}):
        if len(幾面) == 1 and str(幾面[0]).isdigit() and (1 <= int(幾面[0]) < 6) and (要[3] in 看.提過) and (_頭(看, 要[3], 要) == 'cube'):
            return F(str(_算([*要[:4], '六面', *要[5:]], 全, 看))) * int(幾面[0]) / 6
        raise 不接(題目沒說(f'尺寸：盒子有六面，問的 {幾面[0]} 面是哪幾面沒說'))
    if 要[0] == '尺寸' and 要[4] == '體積' and any((f[0] == '尺寸' and f[4] in ('水深', '水量', '幾分滿') for f in 全)) and re.search('(?i)\\b(?:needed|need|take|takes|required|add|added)\\b.* to (?:completely )?fill\\b', 原問):
        要 = [*要[:4], '空', *要[5:]]
    if 要[0] == '尺寸' and 要[4] == '剩面積' and (要[3] in 看.提過) and (_頭(看, 要[3], 要) == 'floor') and (not any((f[0] == '尺寸' and f[3] == 要[3] for f in 全))):
        房 = {f[3] for f in 全 if f[0] == '尺寸' and f[3] in 看.提過 and (_頭(看, f[3], f) in 法._詞['有地板'])}
        要 = [*要[:3], *房, *要[4:]] if len(房) == 1 else 要
    if 要[0] == '尺寸' and 要[4] == '面積' and any((f[0] == '佔' and f[3] == 要[3] and (f[5] == '整塊') for f in 全)) and (_頭(看, 要[3], 要) == 'frame'):
        要 = [*要[:4], '剩面積', *要[5:]]
    if 要[0] == '尺寸' and 要[4] == '面積' and any((f[0] == '佔' and f[3] == 要[3] and (看.角色(f) == '挖掉') for f in 全)):
        raise 不接('挖掉一塊以後，問的是原來多大還是剩多大，分不清')
    if 要[0] == '尺寸' and 要[4] == '剩面積' and (len((挖 := [f for f in 全 if f[0] == '佔'])) == 1) and (挖[0][5] == '整塊') and all((x in 看.提過 for x in 挖[0][3:5])) and (_頭(看, 挖[0][3]) == _頭(看, 挖[0][4])) and (挖[0][3] != 挖[0][4]):
        大, 小 = (F(str(_算(_當作問(x, '面積', 要[5], 全, 看), [f for f in 全 if f[0] == '尺寸' and f[3] == x], 看, True))) for x in 挖[0][3:5])
        if 大 <= 小:
            raise 不接('挖掉的比整塊還大')
        return 大 - 小 * F(str(挖[0][-1]))
    if (架 := [f for f in 全 if f[0] == '尺寸' and f[4] == '沿稜']):
        全 = [f for f in 全 if f not in 架]
        if 要[0] == '尺寸' and 要[4] in ('圍長', '長') and (要[3] == 架[0][3] or (要[3] in 看.提過 and (_頭(看, 要[3], 要) == _頭(看, 架[0][3]) or (any((f[0] == '尺寸' and f[3] == 架[0][3] and (f[4] == '邊') for f in 全)) and 法.是圍物(_頭(看, 要[3], 要)))))):
            體 = {f[3] for f in 全 if f[0] == '尺寸' and f[3] in 看.提過 and (_頭(看, f[3], f) in 法.說尺寸的字('體') or 法.圖形是哪種(_頭(看, f[3], f)) == '正方體')}
            體 = 體 or {f[3] for f in 全 if f[0] == '尺寸' and f[3] in 看.提過 and (f[4] == '邊')}
            if len(架) != 1 or len(體) != 1:
                raise 不接('架子做成哪一個立體，分不出')
            return F(str(_算(_當作問(體.pop(), '稜和', 要[5], 全, 看), 全, 看, True)))
    if not (要[0] == '尺寸' and 要[4] == '圍長'):
        全 = [f for f in 全 if not (f[0] == '尺寸' and f[4] == '圈數')]
    if 要[0] == '尺寸' and 要[4] == '圍長' and (圈 := [f for f in 全 if f[0] == '尺寸' and f[4] == '圈數']):
        if len(圈) != 1:
            raise 不接('繞了兩種圈數，不知道問哪一種')
        return F(str(_算(要, [f for f in 全 if f is not 圈[0]], 看))) * F(str(圈[0][6]))
    if 要[0] == '尺寸' and 要[4] == '圍長':
        全 = [[*f[:4], '缺口', *f[5:]] if f[0] == '尺寸' and f[4] in ('寬', '長') and (f[3] in 看.提過) and 法.是缺口(_頭(看, f[3], f)) and (f[3] not in {g[4] for g in 全 if g[0] == '圍'}) else f for f in 全]
        全 = _不圍的那邊(全, 看)
    全 = _放在上面的(要, _兩個一樣(要, 全, 看), 看)
    if (空 := (_還空著(要, 全, 看) or _倒進的(要, 全, 看))):
        要, 全 = (空, [f for f in 全 if f[1] != 要[1]])
    if (v := _剪成幾段(要, 全, 看)) is not None or (v := _切成幾份(要, 全, 看)) is not None:
        return v
    if 要[0] == '尺寸比' and 要[3] == 要[5] and ('x' in (str(要[7]), str(要[8]))):
        單 = 要[9] if 要[9] != '沒寫' else next((re.sub('^(?:square|cubic)_', '', f[5]) for f in 全 if f[0] == '尺寸' and f[5] != '沒寫'), '沒寫')
        別的 = [f for f in 全 if f is not 要 and f[1] != 要[1]]
        甲, 乙 = (F(f[-1]) if len((說的 := [f for f in 別的 if f[0] == '尺寸' and f[3:5] == [要[3], 格] and (f[5] == 單)])) == 1 and (f := 說的[0]) else F(_算(['尺寸', *要[1:3], 要[3], 格, 單, 'x'], 別的, 看)) for 格 in (要[4], 要[6]))
        if str(要[7]) == 'x':
            if str(要[8]) != '0' or not 乙:
                raise 不接('幾倍再多多少，還不會')
            return 甲 / 乙
        if 甲 < 乙 and ' differ?' not in _問的原句(看):
            raise 不接('問的方向跟大小相反')
        return abs(甲 - 乙)
    if 要[0] == '尺寸比' and 要[3] != 要[5] and (str(要[7]) == 'x') and (str(要[8]) == '0'):
        單 = next((f[5] for f in 全 if f[0] == '尺寸' and f[3:5] == 要[3:5]), None)
        if 單 is None:
            raise 不接(f'沒說 {看.叫(要[3])} 多{要[4]}')
        前, 後 = (F(_算(['尺寸', *要[1:3], *格, 單, 'x'], [f for f in 全 if f is not 要], 看)) for 格 in (要[3:5], 要[5:7]))
        return 前 / 後
    if 要[0] == '佔' and 'x' in 要[5:] and (not any((f[0] == '佔' and f[4] == 要[4] for f in 全))):
        要 = ['尺寸', *要[1:3], 要[4], '面積', 要[5], 'x']
    if 要[0] == '尺寸' and 要[4] == '個數' and (要[3] in 看.提過) and (not any((f[0] == '切' for f in 全))) and any((f[0] == '率' and 要[3] in (f[4], *f[7:8]) and _有大小率([f], 看) for f in 全)):
        要 = [*要[:4], '用量', 法._單數(看.叫(要[3]).lower().split()[-1]), 'x']
    if 要[0] in ('率', '移轉') and _問錢(要, 看) or _問多久(要) or (要[0] == '尺寸' and 要[4] == '用量'):
        return _用量(要, 全, 看)
    if 要[0] in ('尺寸合', '尺寸差'):
        return _合或差(要, 全, 看)
    if 要[0] == '尺寸' and any((f[0] == '尺寸' and f[4] == '內環寬' for f in 全)):
        return _內圈(要, 全, 看)
    if 要[0] == '尺寸' and (要[4] == '面積' or 要[4][:1] == '外') and (not any((f[0] == '尺寸' and (f[3] == 要[3] or f[4] == '環寬') for f in 全))) and (要[3] in 看.提過) and any((f[0] == '圍' and f[3] in 看.提過 and (_頭(看, f[3], f) == _頭(看, 要[3], 要)) for f in 全)):
        raise 不接(題目沒說(f'{看.叫(要[3])} 多寬，沒說'))
    if 要[0] == '尺寸' and 要[4] in ('長', '寬', '周長', '面積') and (要[3] in 看.提過) and any((f[0] == '圍' for f in 全)) and (not any((要[3] in f[3:5] for f in 全))) and ({'larger', 'bigger', 'outer'} & {*_全名(看, 要[3], 要).split()}):
        要 = [*要[:4], '外' + 要[4], *要[5:]]
    if 要[0] == '尺寸' and 要[4] in ('外長', '外寬', '外周長', '外面積'):
        return _外圍(要, 全, 看)
    if 要[0] == '尺寸' and 要[4] == '剩面積' and (not any((f[0] == '佔' for f in 全))):
        扣 = [看.換(f, 看.帳.填) for f in 看.帳.事實 if f[0] == '扣' and f[1].split('.')[0] == 要[1].split('.')[0]]
        if len(扣) == 1 and any((f[0] == '尺寸' and f[3] == 扣[0][4] for f in 全)):
            單 = 要[5] if 要[5] != '沒寫' else '沒寫'
            剩 = _合或差(['尺寸差', *要[1:3], 要[3], 扣[0][4], '面積', 單, 'x'], 全, 看, 有號=True)
            if 剩 <= 0:
                raise 不接('扣掉的比整塊還大')
            return 剩
    if 要[0] == '尺寸' and 要[3] in 看.提過 and any((f[0] == '尺寸比' for f in 全)) and (not any((要[3] in f[3:6] for f in 全))):
        同 = {f[3] for f in 全 if f[0] in ('尺寸', '尺寸比') and f[3] in 看.提過 and (_頭(看, f[3], f) == _頭(看, 要[3], 要))}
        要 = [*要[:3], *同, *要[4:]] if len(同) == 1 else 要
    if 要[0] == '尺寸' and len((比 := [f for f in 全 if f[0] == '尺寸比' and f[3] != f[5]])) == 1 and (比[0][5] in 看.提過) and (要[3] in (比[0][3], 比[0][5])) and ({f[0] for f in 全} == {'尺寸', '尺寸比'}) and all((f[3] == 比[0][3] for f in 全)) and (not any((f[0] == '尺寸' and (f[3:5] == 要[3:5] or f[4] == 比[0][4]) for f in 全))) and (not _算得出(比[0][3], 全, 看)):
        raise 不接(題目沒說('拿來比的那一塊多大，沒說'))
    if 要[0] == '尺寸' and (v := _跟別塊比(要, 全, 看)) is not None:
        return v
    if 要[0] == '尺寸' and 要[4] in ('對角甲', '對角乙') and (not any((f[4] in ('對角甲', '對角乙', '面積') for f in 全 if f[0] == '尺寸'))):
        邊 = {f[4]: f for f in 全 if f[0] == '尺寸' and f[3] == 要[3] and (f[4] in ('長', '寬', '邊'))}
        兩 = [邊['長'], 邊['寬']] if {'長', '寬'} <= {*邊} else [邊['邊']] * 2 if '邊' in 邊 else None
        if 兩 and _頭(看, 要[3], 要) not in 法._詞['體']:
            問 = lambda f: _直接([f], [*要[:4], f[4], 要[5] if 要[5] != '沒寫' else 兩[0][5], 'x'], f[4], 看)
            方 = F(問(兩[0])) ** 2 + F(問(兩[1])) ** 2
            上, 下 = (math.isqrt(方.numerator), math.isqrt(方.denominator))
            if 上 * 上 != 方.numerator or 下 * 下 != 方.denominator:
                raise 不接(題目沒說('對角線開不盡，不是整數也不是分數'))
            return F(上, 下)
    if 要[0] == '尺寸' and (not any((f[0] == '尺寸' and f[3:5] == 要[3:5] for f in 全))) and (比們 := [f for f in 全 if f[0] == '尺寸比' and f[3] != f[5] and (f[3] == 要[3] or (f[5] == 要[3] and (not _算得出(要[3], 全, 看))))]):
        自己的 = [f for f in 全 if f[0] == '尺寸' and f[3] == 要[3]]
        for f in 比們:
            我, 他 = (3, 5) if f[3] == 要[3] else (5, 3)
            那塊 = [g for g in 全 if g[0] == '尺寸' and g[3] == f[他]]
            單 = next((re.sub('^(?:square|cubic)_', '', g[5]) for g in 那塊 if g[5] != '沒寫'), '沒寫')
            單 = f[9] if F(f[8]) else 單 if 單 == '沒寫' else {'面積': 'square_', '體積': 'cubic_'}.get(f[我 + 1], '') + 單
            if 我 == 5 and any((g[4] == f[6] for g in 自己的)):
                continue
            自己的.append(['尺寸', *f[1:3], *f[我:我 + 2], 單, str(_跟別塊比(['尺寸', *f[1:3], *f[我:我 + 2], 單, 'x'], [f, *那塊], 看))])
        全 = [*自己的, *(f for f in 全 if f[0] not in ('尺寸', '尺寸比'))]
        方 = lambda 號: 號 in 看.提過 and any((法.圖形是哪種(w) == '正方' for w in _全名(看, 號).split()))
        if [f[4] for f in 自己的] == ['邊'] and 要[4] in ('周長', '面積') and (要[5] == '沒寫') and (not 方(要[3])) and any((f[4] == f[6] == '邊' and 方(f[5]) for f in 比們)):
            return F(str(自己的[0][6])) * 4 if 要[4] == '周長' else F(str(自己的[0][6])) ** 2
    全 = [f for f in 全 if f[0] != '尺寸比' or f[3] == f[5]]
    if not 一塊 and (幾 := _有幾塊(要, 全, 看)):
        return 幾[0] * F(_算(要, [f for f in 全 if not 幾[1] or f[1] != 幾[1][1]], 看, True))
    if not _塊(要, 全, 看):
        _旁邊的事(要, 全, 看)
    事 = [['尺寸', *f[1:4], '水量', 水, f[5]] if (水 := _水(f, 看)) else f for f in 全 if f[0] in _自己 - {'標號'} or _水(f, 看)]
    if 要[0] == '裝載' and (not _塊(要, 事, 看)):
        要 = ['尺寸', *要[1:3], 要[4], '個數', '沒寫', 'x']
    if 要[0] == '尺寸' and 要[4] == '個數':
        if not (塊 := next((f for f in 事 if f[0] == '切' and _頭(看, 要[3], 要) in (_頭(看, f[4], f), 'piece')), None)):
            return _鋪幾塊(要, 全, 事, 看)
        要 = [*要[:3], 塊[4], *要[4:]]
    if 要[0] not in _自己 and (not _塊(要, 事, 看)) and _剩地(要, 看):
        地 = list(dict.fromkeys((f[3] for f in 事 if f[0] == '佔' or (f[0] == '尺寸' and f[4] == '剩面積'))))
        if len(地) != 1:
            raise 不接('剩下的是哪一塊地')
        要 = ['尺寸', *要[1:3], 地[0], '剩面積', '沒寫', 'x']
    if 要[0] not in _自己:
        要 = ['尺寸', *要[1:3], 塊[4], '個數', '沒寫', 'x'] if (塊 := _塊(要, 事, 看)) else ['尺寸', *要[1:4], '水量', _水(要, 看), 'x']
    if 要[0] == '尺寸' and 要[4] in ('表面積', '稜和') and any(({'open', 'lidless', 'topless'} & set(_全名(看, 號, f).split()) for f in 事 for 號 in f[3:4] if 號 in 看.提過)):
        raise 不接('沒有蓋子的，少一面')
    if 要[0] == '尺寸' and 要[4] == '長' and ('剩下' in 看.帳.問法) and (缺們 := [f for f in 事 if f[0] == '尺寸' and f[4] == '缺口']):
        長們 = [f for f in 事 if f[0] == '尺寸' and f[3:5] == [要[3], '長']]
        if len(長們) != 1 or len({_單位(f[5])[1] for f in (長們[0], *缺們)}) != 1 or (剩 := (F(str(長們[0][6])) - sum((F(str(f[6])) for f in 缺們)))) < 0:
            raise 不接('扣掉門以後剩多長，對不起來')
        return 剩
    if 要[0] == '尺寸' and 要[4] == '圍長' and (not any((f[0] == '圍' or (f[0] == '尺寸' and f[4] in ('圍長', '缺口')) for f in 事))) and any((f[0] == '尺寸' and f[3:5] == [要[3], '長'] for f in 事)):
        return _直接(事, 要, '長', 看)
    if not _有公式(要, 看):
        return _直接(事, 要, 要[4], 看)
    事 = [f for f in 事 if _有公式(f, 看)]
    事 = _只留問的(要, 事, 看)
    if any((f[0] == '切' and f[5] != '等分' for f in 事)):
        事 = sorted(事, key=lambda f: f[0] == '切')
    換, 前 = (_換寫(看), [])
    for f in 事:
        if f[0] == '尺寸' and 'x' not in f:
            換.有格.setdefault(f[3], set()).add(f[4])
    for 句 in dict.fromkeys((f[1].split('.')[0] for f in 事)):
        前 += 排表.排(換.句([f for f in 事 if f[1].split('.')[0] == 句]), 前)[0]
    單們 = list(換.單們)
    同句 = [看.換(f, 看.帳.填) for f in 看.帳.事實 if f[1].split('.')[0] == 要[1].split('.')[0] and f[1] != 要[1]]
    圍們 = [f for f in 同句 if f[0] == '圍'] if 要[0] == '尺寸' and 要[4] == '圍長' else []
    if 要[0] == '尺寸' and 要[4] == '圍長' and (not 圍們) and 圍一圈問.換(_問的原句(看)) and (len((塊們 := {f[3] for f in 事 if f[0] == '尺寸' and f[3] in 看.提過})) == 1):
        圍們 = [['圍', *要[1:4], *塊們]]
    新 = 排表.排(換.句([*圍們, 要]), 前)[0]
    if (扣們 := [f for f in 同句 if f[0] == '扣']):
        佔們 = {_頭(看, f[4], f) for f in 事 if f[0] == '佔'}
        if 佔們 != {_頭(看, f[4], f) for f in 扣們}:
            raise 不接('扣掉的跟佔地的對不起來')
    找 = [y for y in 新 if re.fullmatch('t\\d+ 量\\([^,]+, [^,]+, x\\)', y)]
    if len(找) != 1:
        raise 不接('問的那一格接不上')
    t, e, g = re.match('t(\\d+) 量\\(([^,]+), ([^,]+), x\\)', 找[0]).groups()
    r = 因果模擬.模擬('\n'.join([*前, *(y for y in 新 if y != 找[0]), f'問 {e}.{g}@t{t}']))[0]
    if r['判'] != '答' or F(r['值']) < 0 or (F(r['值']) == 0 and (not (要[4] == '圍長' and any((f[0] == '尺寸' and f[4] == '缺口' for f in 全))))):
        raise 不接(f"算不出：{r.get('拒因') or r['判']}")
    if g == '個數':
        return F(r['值'])
    維 = 1 if g.startswith('邊') else 圖._屬維.get(g, 1)
    _, u = _單位(要[5])
    if u is None:
        if g in 換.比單:
            單們 = [換.比單[g]]
        候 = {x[:3] for x in 單們 if x[3] == 維} or {x[:3] for x in 單們}
        if len(候) != 1:
            raise 不接('答案用哪個單位沒說')
        u = (*next(iter(候)), 維)
    if u[3] != 維:
        raise 不接('單位對不上')
    return F(r['值']) / u[1] ** u[3]

def _不寫幾個(誰: str) -> str:
    import 數詞
    return ' '.join((w for w in 誰.split() if w.lower() not in 數詞.一到(12)))

def _走那段路(問句: str) -> bool:
    from 基本.查 import 動作類, 字的用處
    m = re.search('(?i)\\btake to ([a-z]+) (\\d)?', 問句)
    return bool(m) and ('通過' in 字的用處(m[1].lower()) or (bool(m[2]) and 動作類(m[1].lower()) == '移動'))

def 換問句(問句: str) -> list:
    import 幾何寫行
    問句 = 幾何寫行.剩下的說法(問句)
    問句 = re.sub('(?i)\\bthe (?:total )?length of (?:the|its) (?:outer )?(?:boundary|outline)(?: of (the [a-z]+))?(?=[ ?])', lambda m: f'the perimeter of {m[1]}' if m[1] else 'its perimeter', 問句)
    if (m := re.fullmatch("(?i)how much (?:larger|bigger|greater) is the ([a-z]+)'s (area|perimeter|volume)( in [a-z ]+)?\\s*\\?", 問句.strip())):
        return [f"The difference in {m[2].lower()} between both things is x{(m[3] or '')[3:]}."]
    問句 = re.sub('(?i) for (?:1|one|a single) coat(?=\\?| of )', '', 問句)
    問句 = re.sub("(?i)\\b(area of )(?:his|her|their|[A-Z][a-z]+'s) (combined|whole|entire) ", '\\1the \\2 ', 問句)
    問句 = re.sub('(?i)\\b(area )of the [a-z]+(?: [a-z]+)? covered by (?=both |the two )', '\\1of ', 問句)
    問句 = re.sub('(?i)\\btheir total (area|perimeter|volume)', 'their combined \\1', 問句)
    問句 = re.sub('(?i)^(how many [a-z]+ of [a-z]+) (?:will|does|would|did) it take(?=\\s*\\?)', '\\1 are needed', 問句.strip())
    if (m := re.fullmatch('(?i)what (?:is the )?(?:total )?length of (?P<籬>[a-z]+)(?: in (?P<單>[a-z]+))? (?:is |are )?(?P<要>needed|required)(?P<尾> [^?]*?)??(?: in (?P<單2>[a-z]+))?\\s*\\?', 問句.strip())) and 法.是圍物(m['籬'].lower()):
        單 = m['單'] or m['單2']
        問句 = f"How {('many ' + 單 + ' of' if 單 else 'much')} {m['籬']} {('are' if 單 else 'is')} {m['要']}{m['尾'] or ''}?"
    多 = [f'{m[2]} is ¿ {m[1]}'] if (m := re.fullmatch('(?i)how (tall|long|high|wide) is ((?:the |his |her )?[a-z]+)\\s*\\?', 問句.strip())) else []
    if (m := re.match('(?i)how many (?:(?:small|such|square|equal|identical) )?([a-z]+)(?: of [a-z]+)? (?:are|can|will|does|did|do)\\b(?!.*\\b(?:in all|in total|altogether|together|left|now|before|already|have)\\b)', 問句.strip())) and (法._單數(m[1].lower()) in _小塊() or re.search('(?i)\\bcan be (?:made|cut)\\b', 問句)):
        多.append(f'it is cut into ¿ {m[1]}')
    elif not 多:
        表 = _鋪詞()
        修式, 塊集 = ('|'.join(map(re.escape, 表.get('鋪磚修飾', ()))), set(表.get('小塊', ())) | _小塊())
        if (m := re.match(f'(?i)how many (?:(?:{修式}) ){{0,2}}([a-z]+)(?: of [a-z]+)? (?:are|can|could|will|would|must|should|does|did|do|fit)\\b', 問句.strip())) and m[1].lower() in 塊集 and (not any((re.search('(?i)\\b' + re.escape(w) + '\\b', 問句) for w in 表.get('鋪磚禁詞', ())))):
            多.append(f'it is cut into ¿ {m[1]}')
    if (m := re.fullmatch('(?i)how many ([a-z]+) (long|wide|high|tall|deep) is ((?-i:[A-Z])[a-z]+ (?-i:[A-Z0-9]))\\s*\\?', 問句.strip())):
        多.append(f'{m[3]} is ¿ {m[1]} {m[2]}')
    if (兩格 := 一塊地的兩格.換成描述(問句)):
        多.append(兩格)
    if (m := re.fullmatch('(?i)(?:what is the length of|how long is) (?:one|a|each) (?:side|edge)( of [a-z ]+?)?( in [a-z]+)?\\s*\\?', 問句.strip())):
        多.append(f"the side{m[1]} is ¿{(m[2] or '')[3:]}" if m[1] else f"its side is ¿{(m[2] or '')[3:]}")
    if (m := re.fullmatch('(?i)what is the (?:sum|total length) of all (?:(?:four|three|five|six|its) )?sides( of [a-z ]+?)?( in [a-z]+)?\\s*\\?', 問句.strip())):
        多.append(f"the perimeter{m[1]} is ¿{(m[2] or '')[3:]}" if m[1] else f"its perimeter is ¿{(m[2] or '')[3:]}")
    if (m := re.fullmatch('(?i)what is the size of the (?:region|space|area) inside (.+?)( in [a-z ]+)?\\s*\\?', 問句.strip())):
        多.append(f"the area of {m[1]} is ¿{(m[2] or '')[3:]}")
    if (m := re.fullmatch('(?i)how many (square|cubic) ([a-z]+)(?: of [a-z]+)? (?:are|is|will be) needed (?:for|to cover) both ([a-z]+)\\s*\\?', 問句.strip())):
        多.append(f"the combined {('volume' if m[1].lower() == 'cubic' else 'area')} of both things is ¿ {m[1].lower()} {m[2].lower()}")
    if (m := re.fullmatch('(?i)how many (square|cubic) ([a-z]+)(?: of [a-z]+)? (?:are|is|will be) needed (?:for|to cover) (the [a-z]+ [a-z]+)\\s*\\?', 問句.strip())):
        多.append(f"the {('volume' if m[1].lower() == 'cubic' else 'area')} of {m[3]} is ¿ {m[1].lower()} {m[2].lower()}")
    if (m := re.fullmatch('(?i)what is (?:the (?:sum|total) of their|their (?:combined|total)) (area|perimeter|volume)s?( in [a-z ]+)?\\s*\\?', 問句.strip())):
        多.append(f"the combined {m[1].lower()} of both things is ¿{(m[2] or '')[3:]}")
        多.append(f"the total {m[1].lower()} of them is ¿{(m[2] or '')[3:]}")
    if (m := re.fullmatch('(?i)how (?:far|long) is (?:one|a|each) (?:full |complete )?(?:lap|trip) around (it|(?:the|his|her) [a-z ]+?)\\s*\\?', 問句.strip())):
        多.append('its perimeter is ¿' if m[1] == 'it' else f'the perimeter of {m[1]} is ¿')
    if (m := re.fullmatch('(?i)what (area|volume) (?:does|do|will) (.+?) (?:cover|occupy|take up|enclose)\\s*\\?', 問句.strip())):
        多.append(f'the {m[1].lower()} of {m[2]} is ¿')
    if (m := re.fullmatch('(?i)how many ([a-z]+) long is (?:each|one) (?:side|edge)( of [a-z ]+?)?\\s*\\?', 問句.strip())):
        多.append(f'the side{m[2]} is ¿ {m[1]}' if m[2] else f'its side is ¿ {m[1]}')
    if (m := re.fullmatch('(?i)how (?:much|many (square [a-z]+|[a-z]+ square)) (?:larger|bigger|smaller) is (.+?) than (.+?)( in [a-z ]+)?\\s*\\?', 問句.strip())):
        單 = m[1] or (m[4] or '')[4:]
        多.append(f"the difference in area between {m[2]} and {m[3]} is ¿{(' ' + 單 if 單 else '')}")
    if re.search('(?i)\\bhow much\\b.*\\b(?:costs?|pays?|paid|spends?|spent|charged?)\\b|\\bwhat (?:is|was|will be) the (?:[a-z]+ )*costs?\\b|\\bhow (?:much|many) (?:money|dollars)\\b', 問句) and (not re.search('(?i)\\b(?:each|per|more|less|left|change)\\b', 問句)):
        多.append('the amount for the whole thing is ¿ dollars')
    elif (m := re.match('(?i)how (?:many ([a-z]+)|(long)) (?:does|will|did|would) (?:it take\\b|(?:one|a) (?:full |complete )?lap\\b.*\\btake\\b)', 問句)) and (m[2] or '時間' in 文法部件.型別(法._單數(m[1].lower()))) and (not _走那段路(問句)):
        多.append('the amount for the whole thing is ¿' + (f' {m[1].lower()}' if m[1] else ''))
    elif (m := re.fullmatch('(?i)how many ([a-z]+)(?: of [a-z]+)? (?:(?:are|is|will be) needed to|(?:does|do|will|would) .+ need(?: to)?)\\b.*\\?', 問句.strip())) and m[1].lower() not in 法._詞['小塊']:
        多.append(f'the amount for the whole thing is ¿ {m[1].lower()}')
    if (m := re.fullmatch('(?i)how many ((?:cubic )?[a-z]+(?: of [a-z]+)?) do(?:es)? (.+?) (?:hold|contain)\\s*\\?', 問句.strip())):
        多.append(f'{m[2]} can hold ¿ {m[1]}')
    if (m := re.fullmatch('(?i)how many ((?:cubic )?[a-z]+) of ([a-z]+) (?:is|was) (?:that|this|it)\\s*\\?', 問句.strip())) and m[2].lower() in 法._詞['裝的']:
        多.append(f'the water in it is ¿ {m[1].lower()}')
    if (m := re.fullmatch('(?i)(?:how long|how many (?P<單>[a-z]+)(?: long)?) are (?P<誰>(?:the|his|her|their) (?:[a-z]+ )?[a-z]+s)(?: long)? (?:together|in total|in all|altogether|combined|all together|end to end)\\s*\\?', 問句.strip())):
        多.append(f"{_不寫幾個(m['誰'])} are ¿ {(m['單'] or '').lower()} long".replace('¿  ', '¿ '))
    elif (m := re.fullmatch('(?i)what is the (?:total|combined) length of (?P<誰>(?:the|his|her|their) (?:[a-z]+ )?[a-z]+s)(?: in (?P<單>[a-z]+))?\\s*\\?', 問句.strip())):
        多.append(f"{_不寫幾個(m['誰'])} are ¿ {(m['單'] or '').lower()} long".replace('¿  ', '¿ '))
    if (m := re.fullmatch('(?i)by (?:what|which) (?:factor|number|multiple) (?:does|will|do|is|has|did) (its|the|their) (area|volume|perimeter)( of [a-z ]+?)? (?:increased?|changed?|grow|grown|multiplied|get multiplied)\\s*\\?', 問句.strip())):
        多.append(f"{m[1]} {m[2]}{m[3] or ''} is multiplied by ¿")
    if (m := re.fullmatch('(?i)what is the capacity of (.+?) in ([a-z]+)\\s*\\?', 問句.strip())):
        多.append(f'{m[1]} can hold ¿ {m[2]}')
    多 = 圍一圈問.換(問句) or 多 + 比多大問.換(問句)
    問句, 多2 = 切成幾份.問一塊(問句)
    多 += 多2
    if any((s.startswith('its side is ') for s in 多)):
        多 = [s for s in 多 if not re.match('the length of (?:each|one) (?:side|edge) is ', s)]
    出 = []
    for s in dict.fromkeys(多 or 圖.挖空(問句)):
        s = re.sub('\\s+', ' ', s.replace('¿', ' x ')).strip().rstrip('.') + '.'
        if re.fullmatch('x (?:is|are|remains?)(?: left| remaining| left over| available| uncovered| not covered)?(?: for [a-z ]+)?\\.', s) and re.search('(?i)\\b(?:area|space|land)\\b', 問句):
            s = 'The remaining area is x.'
        出.append(s if s.startswith('x ') else s[0].upper() + s[1:])
    if (m := re.fullmatch('(?i)what is the (volume|area) in (cubic|square) ([a-z]+)\\s*\\?', 問句.strip())):
        出.append(f'Its {m[1].lower()} is x {m[2].lower()} {m[3].lower()}.')
    if (m := re.match('(?i)how many (cubic|square) ([a-z]+)\\b(?!.*\\b(?:left|remain\\w*|more|fewer|less|not|uncovered|each|every|per|empty|one)\\b)(?!.*\\b(?:is|are|was)\\b)', 問句.strip())) and (not 多):
        出.append(f"Its {('volume' if m[1].lower() == 'cubic' else 'area')} is x {m[1].lower()} {m[2].lower()}.")
    return 出
