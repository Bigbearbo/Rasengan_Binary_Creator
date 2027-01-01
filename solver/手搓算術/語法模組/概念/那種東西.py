# -*- coding: utf-8 -*-
import re
import 詞形
import 題文正規
_裡 = '(?:with|of|holding|containing|holds?|contains?|held|contained)'
_數 = '(?:\\d[\\d,.]*|[a-z]+)'
_不是樣子 = {'the', 'these', 'those', 'this', 'that', 'each', 'every', 'and', 'or', 'tens', 'in', 'of', 'which', 'more', 'no', 'only', 'any', 'all', 'some', 'both', 'another', 'first', 'last', 'next', 'same'}
_指 = re.compile(f'\\b(?P<前>{_裡} )?(?:(?P<數>{_數}) )?(?P<樣>[a-z]+(?:-[a-z]+)?) (?P<一>ones?)\\b(?! (?:digit|place|of (?:them|these|those)|by one|hundred|half|day|week|hour)\\b)(?P<後> {_裡}\\b)?')
_光的 = re.compile(f'\\b(?P<前>{_裡} )?(?P<數>\\d+)(?: more)? (?P<樣>)(?P<一>ones)\\b(?P<後> {_裡}\\b)?')
_位值 = re.compile('\\b(?:tens|hundreds|thousands|digits?|place value|number|sum)\\b', re.I)

def _東西們(句: str) -> list:
    import 接基本行
    import 螺旋語 as 語
    底 = 接基本行.基本行(句)
    角 = 語.取欄(底, '角')
    裝動 = {d['號'] for d in 語.取欄(底, '動') if re.fullmatch(_裡, d['原形'])}
    裝 = {d['號'] for d in 角 if d['角色'] in ('帶', '內')} | {d['誰'] for d in 角 if d['角色'] == '主' and d['號'] in 裝動 or (d['角色'] == '每' and re.match(_裡, d['依據']))}
    修, 出 = ({}, [])
    for d in 語.取欄(底, '修'):
        修.setdefault(d['號'], set()).add(d['修'].lower())
    for d in 語.取欄(底, '詞'):
        位 = int(d['位'] or -1)
        if 位 < 0 or d['型別'] in ('人', '錢', '時間', '度量', '單位', '數') or 句[位:位 + len(d['原字'])] != d['原字'] or (not d['原字'].islower()):
            continue
        頭 = 句[:位]
        裡 = bool(re.search(f'\\b{_裡} (?:{_數} )?(?:[a-z-]+ ){{0,2}}$', 頭))
        出.append((位, d['原字'], 修.get(d['號'], set()), 裡, d['號'] in 裝))
    return 出

def _挑(前們: list, m) -> str:
    from . import 語序放正
    樣, 裡, 帶 = (m['樣'], bool(m['前']) and m['數'] not in ('the', 'these', 'those', 'his', 'her', 'their'), bool(m['後']))
    們 = [x for x in 前們 if x[3] == 裡] if 裡 or 帶 else 前們
    if 帶 and (not 裡):
        們 = [x for x in 們 if x[4]]
    幹 = 語序放正.一個
    同樣 = [x for x in 們 if 樣 in x[2]]
    有樣 = [x for x in 們 if x[2]]
    候 = 們 if not 樣 else 同樣 or ([有樣[-1]] if 有樣 and (裡 or 帶) else 有樣) or 們
    種 = {幹(x[1]) for x in 候}
    多的 = [x for x in 們 if x[1] not in ('ones', 'others') and 幹(x[1]) != x[1]]
    if m['一'] == 'ones' and (len(種) > 1 or 種 & {'one', 'ones', 'other', 'others'}) and (len((剩 := {幹(x[1]) for x in 多的})) == 1):
        候, 種 = (多的, 剩)
    if len(種) != 1:
        return ''
    單 = 幹(候[-1][1])
    if m['一'] == 'one':
        return 單
    多 = next((x[1] for x in 候 if x[1] != 單), '')
    return 多 or 語序放正.多個(單)

def 換成名字(題: str) -> str:
    if not re.search('\\bones?\\b', 題) or not 題.isascii():
        return 題
    前們, 出 = ([], [])
    for 句 in 題文正規.切句(題):
        for _ in range(4):
            m = next((m for m in _指.finditer(句) if m['樣'] not in _不是樣子 and (_是樣子(m['樣']) or _夾在中間(m) or any((m['樣'] in x[2] for x in [*前們, *_東西們(句[:m.start('樣')] + 'things.')]))) and (m['一'] == 'ones' or m['數'] in ('a', 'an', 'the', '1', 'one', 'another') or m['數'] is None)), None)
            m = m or (None if _位值.search(題) else _光的.search(句))
            if not m:
                break
            名 = _挑([*前們, *[x for x in _東西們(句[:m.start('樣')] + 'things' + 句[m.end('一'):]) if x[0] < m.start('樣')]], m)
            if not 名:
                break
            if m['樣'] and (not _是樣子(m['樣'])):
                名 = 名.rpartition('qq')[2]
            句 = f"{句[:m.start('一')]}{名}{句[m.end('一'):]}"
        出.append(句)
        前們 += _東西們(句)
    return ' '.join(出) if 出 != 題文正規.切句(題) else 題

def _夾在中間(m) -> bool:
    import 數詞
    return m['一'] == 'ones' and bool(m['數']) and (m['數'][0].isdigit() or m['數'] in 數詞.整數詞() or m['數'] in ('many', 'some', 'several', 'few')) and (m['樣'] not in 數詞.整數詞())

def _是樣子(字: str) -> bool:
    import 數詞
    from 常識.集合 import 說樣子
    return 字 == 'other' or (字 not in 數詞.整數詞() and (not 字.endswith('ly')) and bool(說樣子(字)))
