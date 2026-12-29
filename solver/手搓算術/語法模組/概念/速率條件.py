# -*- coding: utf-8 -*-
from fractions import Fraction
import re

def 讀一筆(句, 詞):
    from 兩個在動 import 數們 as 量們, 方向
    from 基本.查 import 用處的字
    from 概念.相隔 import 字
    字們 = 句.lower().strip(' .?!').split()
    集 = set(字們)
    if 集.intersection(詞['不確定']):
        return None
    數 = 量們(句)
    if len(數) == 1 and 數[0][3] == '時' and 集.intersection(字('碰面')):
        return ('耗時', 數[0], '')
    對 = [x for x in 數 if x[3] == '個' and x[2] in (1, 2)]
    另 = [x for x in 數 if x[3] != '個']
    if len(另) != 1 or len(對) > 1 or len(數) != len(另) + len(對):
        return None
    量, = 另
    if 量[2] <= 0:
        return None
    if 量[3] == '長' and 對 and (對[0][2] == 2) and 集.intersection(詞['間距']) and (方向(句) == '靠近'):
        return ('間距', 量, 對[0][4])
    if 量[3] != '速':
        return None
    加 = bool(集.intersection(詞['相加'])) and any((w.rstrip('s') in 用處的字('快慢的名字') for w in 集))
    減 = bool(集.intersection(詞['相差'])) or bool(集.intersection(詞['快'] + 詞['慢']) and 集.intersection(詞['比']))
    if 加 == 減 or (加 and 對 and (對[0][2] != 2)):
        return None
    return ('和' if 加 else '差', 量, 對[0][4] if 對 else '')

def 交(讀者, 句號, 句, 詞, 問型, 讀數, 建立, 原形):
    from 基本.查 import 用處的字
    句們 = [x.strip() for x in getattr(讀者, '句們', ())]
    if not 句們 or not 句們[-1].endswith('?'):
        return '不歸'
    問 = 句們[-1].lower().replace('?', ' ?')
    快慢 = [k for k in ('快', '慢') if set(問.split()) & set(詞[k])]
    if len(快慢) != 1 or not set(問.split()).intersection(詞['速率問']):
        return '不歸'
    依 = {}
    for 號, 文 in enumerate(句們[:-1]):
        行 = 讀一筆(文, 詞)
        if not 行 or 行[0] in 依:
            return '不歸'
        種, 量, 誰 = 行
        依[種] = (號, 量, 誰)
    if set(依) not in ({'和', '差'}, {'間距', '耗時', '差'}):
        return '不歸'
    單位 = 依['差'][1][4].lower()
    主 = 原形(依.get('和', 依.get('間距'))[2]) or 依['差'][2].lower()
    if not 主:
        return '不歸'
    for 文 in (問, 句們[依['差'][0]].lower()):
        字集 = set(re.findall('[a-z]+', 文))
        if 主 and 主 not in 字集 and (not 字集.intersection(詞['代稱'])):
            return '不歸'
    if 依['差'][2] and 主 and (主 != 依['差'][2].lower()):
        return '不歸'
    if '和' in 依 and (依['和'][1][4].lower() != 單位 or 依['差'][1][2] >= 依['和'][1][2]):
        return '不歸'
    if '間距' in 依:
        長, 時 = (依['間距'][1], 依['耗時'][1])
        if 單位.split()[:1] != [長[4].lower()] or len(單位.split()) != 3 or 單位.split()[1] not in 用處的字('每一個') or (單位.split()[2] != 時[4].lower().rstrip('s')) or (時[2] <= 0):
            return '不歸'
    if 單位 not in 問 and set(問.split()) & set(詞['單位']):
        return '不歸'
    問型 = {k: v for k, v in 問型.items() if k.startswith('問型_')}
    for k, 端 in (('快', '大數'), ('慢', '小數')):
        問型['問型_' + 端] = ['(?i)\\b' + re.escape(w) + '\\b' for w in 詞[k]]
    型, 量 = next(((k, v[1]) for k, v in 依.items() if v[0] == 句號), (None, None))
    if not 型:
        return '不歸'
    簿 = 讀者.簿
    數 = 讀數(句)
    當前 = [x for x in 數 if x[0] == 量[0]]
    if len(當前) != 1:
        return '不歸'
    for j, x in enumerate(數):
        if x[0] == 量[0]:
            continue
        if x[2] not in (1, 2):
            return '不歸'
        格 = 簿.新量名('同行數')
        簿.量名[格] = x[2]
        讀者.登記(句號, x, 格, '*', 主, '同行數', f'VS{句號}.{j}')
    import 子表
    表 = 子表.取(簿)

    def 送(型, 值, 數們):
        return 建立(讀者, 句號, 句, {'型': 型, 'gd': 值, '問型': 問型, '數們': 數們})
    if 型 == '差':
        return 送('diff_only_part', {'d_val': Fraction(量[2])}, 當前)
    if 型 == '間距':
        距 = 簿.新量名('相距')
        簿.量名[距] = Fraction(量[2])
        表.記('行程', ('相向', 主), '相距', 距, 句號)
        讀者.登記(句號, 當前[0], 距, '*', 量[4], '行程數', f'VS{句號}d')
        return None
    if 型 == '耗時':
        前 = 表.末('行程', ('相向', 主), '相距')
        if not 前:
            return '不歸'
        時 = 簿.新量名('相遇時')
        簿.量名[時] = Fraction(量[2])
        讀者.登記(句號, 當前[0], 時, '*', 量[4], '行程數', f'VS{句號}t')
    值 = Fraction(量[2]) if 型 == '和' else None
    if 依['差'][0] < 句號:
        兩個 = [表.末('二元聯立', ('兩數', 'main'), k) for k in ('x', 'y')]
        if not all(兩個):
            return '不歸'
        合 = 簿.新量名('兩數和')
        簿.量名[合] = 值
        簿.事實.append(('加總', f'VS{句號}s', 讀者.t, 合, [r['量號'] for r in 兩個]))
    else:
        if (因 := 送('sum_only_part', {'s_val': 值}, [])):
            return 因
        合 = 簿.事實[-1][3]
    if 型 == '和':
        讀者.登記(句號, 當前[0], 合, '*', 單位, '合速', f'VS{句號}s')
    else:
        簿.事實.append(('比較', f'VS{句號}m', 讀者.t, 前['量號'], 時, 簿.物號(依['間距'][1][4]), '倍', 合))
    return None
