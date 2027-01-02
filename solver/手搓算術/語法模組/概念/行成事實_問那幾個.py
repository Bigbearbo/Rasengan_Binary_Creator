# -*- coding: utf-8 -*-
from __future__ import annotations
import 接基本行
import 螺旋語 as 語
from .行成事實_水流 import 搬回原句

def 讀(句: str, 讀一次) -> list:
    行 = list(接基本行.基本行(句))
    數, 動, 角, 詞 = (語.取欄(行, '數'), 語.取欄(行, '動'), 語.取欄(行, '角'), {d['號']: d for d in 語.取欄(行, '詞')})
    if len(數) != 2 or len(動) != 1 or sum((n['值'] == 'x' for n in 數)) != 1 or any((d['型別'] in ('時間', '錢', '度量') for d in 詞.values())):
        return []
    幾 = next((n for n in 數 if n['值'] != 'x'))
    主 = [r['誰'] for r in 角 if r['號'] == 動[0]['號'] and r['角色'] == '主']
    x跟 = next((n['跟'] for n in 數 if n['值'] == 'x'))
    if not 幾['值'].isdigit() or int(幾['值']) < 2 or 幾['怎麼跟'] != '幾個' or (主 != [幾['跟']]) or (幾['跟'] not in 詞) or (詞[幾['跟']]['單複'] != '多') or (not any((r['號'] == 動[0]['號'] and r['角色'] == '受' and (r['誰'] == x跟) for r in 角))) or (動[0]['原形'] in ('have', 'be')):
        return []
    頭 = int(幾['位'])
    尾 = 頭 + len(幾['原字']) + 1
    if 句[尾 - 1] != ' ' or int(詞[幾['跟']]['位']) < 尾:
        return []
    讀到 = 讀一次(句[:頭] + 句[尾:])
    if not 讀到 or 語.取欄(讀到, '不懂'):
        return []
    出 = [搬回原句(x, 頭, 尾, 句) for x in 讀到]
    號 = 1 + max((int(x[1:].split()[1]) for x in 讀到 if x.startswith('(')))
    空 = 1 + max([int(d['代號'][1:]) for d in 語.取欄(讀到, '空') if d['代號'][1:].isdigit()] or [0])
    名 = 詞[幾['跟']]
    return [*出, f'''(量 {號} 沒說 空{空} "{名['原字']}" {幾['值']})''', f'''(源 {號} 行成事實 本句 持有 _ (文 物@{名['位']} "{名['原字']}") (文 值@{頭} "{幾['原字']}"))''', f'空｜空{空}｜人｜｜行成事實']
