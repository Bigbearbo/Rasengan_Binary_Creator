# -*- coding: utf-8 -*-
from __future__ import annotations
import re

def _表() -> dict:
    from 基本.中文.斷 import 表
    return 表['只有一堆']

def 往哪(塊們: list) -> str:
    from 基本.中文.斷 import 表
    字, 類 = (_表(), 表['動作'])
    if any((t.是('剩') for t in 塊們)):
        return '減' if re.search('剩下的.*(?:被|掉)', ''.join((t.字 for t in 塊們))) else '有'
    們 = [t.字 for t in 塊們 if t.類 & {'動', '方向'} and (not t.是('只數動作'))]
    文 = re.sub(f"(?:{'|'.join(字['減'])})的?(?:{'|'.join(字['路上'])})", '', ''.join((t.字 for t in 塊們)))
    if any((w in 文 for w in 字['給人'])) and any((x in 類['用錢換進來'].split() for x in 們)):
        return '?'
    if any((w in 文 for w in 字['減'] if not (w in 字['帶回'] and any((x in 類['用錢換進來'].split() or x in 類['拿到'].split() for x in 們))))) or (any((t.字 == '被' for t in 塊們)) and any((t.字 in 字['拿'] for t in 塊們))):
        return '減'
    if any((w in 文 for w in 字['加'])):
        return '加'
    向 = {'減' if any((w in 類[k].split() for k in ('用掉', '交出去', '用錢換出去'))) else '加' if any((w in 類[k].split() for k in ('拿到', '用錢換進來', '做出'))) else '' for w in 們 for k in 類 if w in 類[k].split()} - {''}
    if len(向) == 1:
        return 向.pop()
    return '?' if 向 else '有' if any((w in 類['有'].split() for w in 們)) else '?' if 們 else ''

def 整個名字(後: list) -> str:
    後 = 後[1:] if 後 and 後[0].是('的') else 後
    出 = ''
    for t in 後:
        if not t.是('名', '顏色樣子', '性質') and t.類 & {'動', '連詞', '方位', '時間詞', '介', '的', '剩', '方向', '情形'} or t.是('人名'):
            break
        出 += t.字
    return 出

def 同一種(甲: str, 乙: str) -> bool:
    from 基本.中文 import 詞庫
    去 = lambda w: w[:-1] if len(w) == 2 and w[1] == '子' and (w not in _表()['子不能去']) else w
    甲, 乙 = (去(甲), 去(乙))
    if not 甲 or not 乙 or 甲.endswith(乙) or 乙.endswith(甲):
        return True
    人 = lambda w: 詞庫.查(w)['型別'][:1] == ['人']
    return 人(甲) and 人(乙) or any((a in str(詞庫.查(b)) for a, b in ((甲, 乙), (乙, 甲))))

def 照中文(題: str) -> str:
    from 基本.中文 import 斷, 詞庫
    字 = _表()
    段們 = [x.strip() for x in re.split('[，。；！？]', 題) if x.strip()]
    看 = re.sub('一共|總共', '', 題) if any((w in 題 for w in 字['一些'])) or '現在' in 段們[-1] else 題
    if not 3 <= len(段們) <= 7 or any((w in 看 for w in 字['不算'])) or re.search('\\d[./%]\\d|第 ?\\d', 題):
        return 題
    出, 主人, 單位, 東西, 全名, 沒說 = ([], None, set(), set(), [], 0)
    for i, 段 in enumerate(段們):
        塊們, 問 = (斷.切(段), i == len(段們) - 1)
        數 = [(k, t) for k, t in enumerate(塊們) if t.字.isdigit() or t.字 in 字['一些'] or (問 and t.是('問'))]
        if len(數) != 1 or any((t.是('顏色樣子') and t.字 != '長' for t in 塊們)):
            return 題
        k, t = 數[0]
        後 = 塊們[k + 1:]
        if 後 and 後[0].是('量詞'):
            單位.add('個' if 後[0].字 in 字['數人'] else 後[0].字)
            後 = 後[1:]
        elif t.字 not in 字['一些']:
            return 題
        物 = next((x for x in 後 if x.是('名')), None)
        if 物 is not None and (not (後[0].是('的') or 後[0] is 物)):
            物 = None
        if 物 is not None:
            東西.add('人' if 詞庫.查(物.字)['型別'][:1] == ['人'] else 物.字[-1])
        全名.append(整個名字(後))
        if not all((同一種(全名[-1], w) for w in 全名)):
            return 題
        前 = [x for x in 塊們[:k] if x.是('人名', '名', '代') and x is not 物]
        給 = next((塊們[j + 1] for j, x in enumerate(塊們[:-1]) if x.字 in 字['給'] and 塊們[j + 1].是('人名', '名', '代')), None)
        前 = [x for x in 前 if x is not 給 and (not (塊們.index(x) and 塊們[塊們.index(x) - 1].字 in 字['被']))]
        人們 = [x.字 for x in 前 if x.是('人名') or 詞庫.查(x.字)['型別'][:1] == ['人']]
        if len(人們) > 1 and any((x.是('並列') for x in 塊們)):
            return 題
        誰 = 人們[-1] if 人們 else 前[-1].字 if 前 else ''
        地 = [x.字 for x in 前 if x.字 not in 人們]
        進出 = [塊們[j + 1].字 for j in range(len(塊們) - 1) if 塊們[j].字 in 字['進出哪裡'] and 塊們[j + 1].是('名') and (塊們[j + 1] is not 物) and (塊們[j + 1].字[-1] not in '門口')]
        這裡 = [w for w in 進出 if i and w[-1] in {x[-1] for x in 主人們}]
        if i and 進出 and (not 這裡):
            return 題
        往 = 往哪(塊們)
        往 = '有' if i == 0 and 往 in ('', '?') and any((w in 段 for w in 字['原來'])) else 往
        往 = '有' if i == 0 and 往 in ('', '?') and ('長' in 段) and (後 is not None) and any((u in 段 for u in ('公分', '公尺'))) else 往
        if 往 in ('', '?'):
            return 題
        做的 = {x.字 for x in 塊們 if x.字 in 斷.表['動作']['做出'].split()}
        if i and 往 == '加' and 做的 and (not 做的 <= 先做):
            return 題
        先做 = 做的 if i == 0 else 先做
        if i == 0:
            先減 = 往 == '減' and (人們 or (誰 and 誰 in 段們[-1])) and (t.字 not in 字['一些']) and any((w in 段們[-1] for w in 字['原來']))
            if 往 == '減' and (not 先減) and (給 is not None) and (t.字 not in 字['一些']) and (not (誰 and 誰 in ''.join(段們[1:]))) and re.match(f'{給.字}|[他她牠]', 段們[1]):
                誰, 往, 人們 = (給.字, '有', [給.字])
            if 往 == '減' and (not 先減) or not 誰 or any((w in 段 for w in 字['現在'])):
                return 題
            if 先減:
                出.append(('有', '一些'))
                沒說 += 1
            主人, 往 = (誰, '減' if 先減 else '有')
            主人們 = {誰, *地[-1:], *([] if any((x.是('的') for x in 塊們[:k])) else 人們)}
            是地方 = 詞庫.查(誰)['型別'][:1] in (['容器'], ['地方'], ['家具'], ['店'])
        自己 = not 誰 or 誰 in 主人們 or (誰 not in 人們 and any((誰 in w for w in 主人們))) or any((誰[-1:] == w[-1:] and 詞庫.查(w)['型別'][:1] != ['人'] for w in 主人們))
        if 給 is not None and i and (往 == '減') and (給.字 in 字['代']) and (誰 in 主人們):
            return 題
        if 給 is not None and 往 == '減' and (給.字 in 主人們 or (i and 給.字 in 字['代'] and 誰)):
            往 = '加'
        elif 往 == '有' and i and (not 人們) and any((x.是('剩') for x in 塊們)):
            pass
        elif 往 in ('加', '有') and (not 自己) and (not (往 == '加' and (any((w in 段 for w in 字['放進'])) or (是地方 and '又' in 段)))):
            return 題
        if 問:
            原 = any((w in 段 for w in 字['原來']))
            if 往 in ('加', '減') and (not 沒說) and (len(出) == 2) and (出[1][0] == '剩') and ((int(出[0][1]) > int(出[1][1])) == (往 == '減')):
                出.insert(1, (往, '一些'))
                沒說 = 1
            if not 自己 and (not (往 != '有' and 誰 in ''.join(段們[:-1]))) and (not (往 == '有' and (not 人們) and any((x.是('剩') for x in 塊們)))) or (往 != '有' and (原 or not 沒說)):
                return 題
            if 原 != (出[0][1] == '一些') or (往 == '有' and (not 原) and (沒說 or 出[-1][0] == '剩')):
                return 題
            出.append(('問原來' if 原 else '問剩' if 往 == '有' else '問' + 往, ''))
        else:
            if i and any((w in 段 for w in 字['原來'])) or (出 and 出[-1][0] == '剩'):
                return 題
            沒說 += t.字 in 字['一些']
            出.append((往 if not i or 往 != '有' else '剩', '一些' if t.字 in 字['一些'] else t.字))
    if 沒說 > 1 or len(單位) != 1 or len(東西) > 1 or (沒說 != any((a == '剩' for a, _ in 出))) or (出[-1][0][1:] in ('加', '減') and (not any((a == 出[-1][0][1:] and b == '一些' for a, b in 出)))):
        return 題
    說, 開 = (字['說'], [])
    for j, (往, 幾) in enumerate(出):
        顆 = 幾 if 幾 == '一些' else f' {幾} 顆'
        開.append(說['開頭'].format(顆 + '糖') if j == 0 else 說[往].format(顆))
    return '，'.join(開)
