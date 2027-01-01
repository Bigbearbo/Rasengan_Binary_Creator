# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
from 基本 import 查
我 = '行成事實'
_頭 = ('for', 'in', 'over', 'during', 'within', 'throughout')

def 找(句: str) -> tuple:
    if not 句.isascii():
        return ()
    import 基本
    行 = 基本.讀(句)
    字們 = sorted({int(d['位']): d['原字'] for 種 in ('字', '詞', '動', '代') for d in 語.取欄(行, 種) if d['位']}.items())
    一樣, 多少, 時 = (查.用處的字('一模一樣') | {'equal'}, 查.用處的字('有多長的那個長'), 查.用處的字('沒寫多久的一段'))
    出 = []
    for i, (位, w) in enumerate(字們):
        後 = 字們[i + 1:]
        if w.lower() in 一樣 and 後:
            頭 = 句[:位].removesuffix('exact ').removesuffix('very ')
            介 = next((f'{h} {冠}' for h in _頭 for 冠 in ('the', *sorted(查.用處的字('一個'))) if 頭.lower() == f'{h} {冠} ' or 頭.lower().endswith(f' {h} {冠} ')), '')
            尾, 又 = (後[0], 後[1] if len(後) > 1 else (-1, ''))
            if 尾[1].lower() in 多少 | {'time'} and 句[尾[0] + len(尾[1]):又[0]] in (' of ', ' ') and (又[1].lower() in 時 or _是時間單位(又[1])):
                尾 = 又
            if not 介 or (尾[1].lower() not in 時 and (not _是時間單位(尾[1]))):
                continue
            起 = len(頭) - len(f'{介} ')
        elif w.lower() == 'long' and i and 句[:位].lower().endswith((' for just as ', ' for as ', ' for equally ')):
            起, 尾 = (句[:位].lower().rindex(' for ') + 1, (位, w))
        else:
            continue
        迄 = 尾[0] + len(尾[1])
        if 句[迄:].lower().startswith((' as ', ' that ', ' when ', ' while ')):
            return ()
        出.append((起, 迄))
    return 出[0] if len(出) == 1 else ()

def _是時間單位(字: str) -> bool:
    import 單位換算
    return bool(單位換算.倍(單位換算.數後單位(字), 'minute'))

def _多做一筆(行們: list, 起: int, 句: str, 迄: int) -> list:
    頭 = next((x for x in 行們 if x.startswith(('(做率 ', '(比做量 '))), None)
    if not 頭:
        return []
    m = re.match('\\((\\S+) (\\S+) (\\S+) ("[^"]*"|\\S+) (\\S+) ', 頭)
    if not m:
        return []
    源 = next((x for x in 行們 if x.startswith(f'(源 {m[2]} ')))
    號 = 1 + max((int(x.split()[1]) for x in 行們 if re.match('\\((?!源)\\S+ \\d+ ', x)))
    空 = 1 + max([0, *(int(d['代號'][1:]) for d in 語.取欄(行們, '空'))])
    主 = ' '.join(re.findall('\\(文 主@\\d+ "[^"]*"\\)', 源)[:1])
    動文 = next((x for x in re.findall('\\(文 依@\\d+ "[^"]*"\\)', 源) if x.endswith(f'"{m[5]}")')), '')
    if not 主 or not 動文:
        return []
    類 = re.match('\\(源 \\S+ \\S+ \\S+ (\\S+)', 源)[1].split('·')[0]
    return [f'(做量 {號} {m[3]} {m[4]} {m[5]} 空{空} 空{空 + 1})', f"(源 {號} {我} 本句 {(類 if 類 in ('走', '做') else '做')}·一樣久 _ {主} {動文})", 語.行('空', f'空{空}', '東西', f'{句[起:迄]}@{起}', 我), 語.行('空', f'空{空 + 1}', '數', f'{句[起:迄]}@{起}', 我)]

def 拿開(句: str) -> str:
    if not (段 := 找(句)):
        return 句
    短 = 句[:段[0]].rstrip(' ,') + 句[段[1]:] if 段[0] else 句[段[1]:].lstrip(' ,')
    return 短[:1].upper() + 短[1:]

def _只說做了(句: str, 起: int, 迄: int, 料, 造寫, 誰或什麼) -> list:
    if len(料.動) != 1:
        return []
    (號, 動), = 料.動.items()
    主 = [x for x in 料.誰(號, '主') if x in {**料.詞, **料.代}]
    裡 = lambda d: 起 <= int(d['位']) < 迄
    if len(主) != 1 or 動['情形'] != '發生' or any((n['值'] != '1' and (not 裡(n)) for n in 料.數)) or any((h != 主[0] and (not 裡(d)) for h, d in 料.詞.items())) or (料.類.get(號) in ('有', '是')):
        return []
    import 文法部件
    寫 = 造寫(料)
    位 = int(動['位'])
    寫.筆.寫('做量', 誰或什麼(寫, 主[0]), 動['原字'], 寫.筆.空('東西', 起, 句[起:迄]), 寫.筆.空('數', 起, 句[起:迄]), 角色=('走' if 文法部件.走動(動['原形']) else '做') + '·一樣久', 依=(寫.筆.名(位, 位 + len(動['原字'])),))
    寫.筆.用到('動作', 位, 位 + len(動['原字']))
    return 寫.筆.行們

def 讀(句: str, 讀一次, 造料, 造寫, 誰或什麼) -> list:
    if not (段 := 找(句)):
        return []
    from .行成事實_水流 import 搬回原句
    起, 迄 = 段
    用 = 語.行('用', '一樣久', f'{句[起:迄]}@{起}', 我)
    if (行們 := _只說做了(句, 起, 迄, 造料(句), 造寫, 誰或什麼)):
        return [*行們, 用]
    短 = 拿開(句)
    頭 = len(句[:起].rstrip(' ,')) if 起 else 0
    尾 = len(句) - len(句[迄:].lstrip(' ,')) if not 起 else 迄
    行們 = 讀一次(短)
    if not 行們 or 語.取欄(行們, '不懂'):
        return []
    行們 = [搬回原句(x, 頭, 尾, 句) for x in 行們]
    return [*行們, *多, 用] if (多 := _多做一筆(行們, 起, 句, 迄)) else []

def 拆(句: str) -> list:
    if not (段們 := 找(句)) or not 句.endswith('.') or 句.count(' and ') != 1 or (',' in 句) or (not 句.index(' and ') < 段們[0]):
        return []
    import 基本
    from 補省略 import 段
    行, 接 = (基本.讀(句), 句.index(' and '))
    動 = sorted((d for d in 語.取欄(行, '動') if d['位'] and d['情形'] == '發生'), key=lambda d: int(d['位']))
    if len(動) != 2 or not int(動[0]['位']) < 接 or 句[接 + 5:int(動[1]['位'])] not in ('', 'then '):
        return []
    主 = 句[:int(動[0]['位'])].rstrip()
    return [(段([(句[:接], 0), ('.', None)]), []), (段([(主 + ' ', 0), (句[int(動[1]['位']):], int(動[1]['位']))]), [('主', 主, 0)])] if 主 else []
