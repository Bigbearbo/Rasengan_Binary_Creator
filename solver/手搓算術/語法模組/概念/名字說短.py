# -*- coding: utf-8 -*-
import re
import 數詞
import 螺旋語 as 語
_只是樣子 = {'新來的', '說形狀', '號碼會算的', '來回', '兩筆錢中間的小字'}

def _有意思(w: str) -> bool:
    from 基本.查 import 字的用處
    from 常識 import 兩半
    低 = w.lower()
    import 單位換算
    return not 低.isalpha() or bool(單位換算.單位(低)) or bool(字的用處(低) - _只是樣子) or (低 in 數詞.第幾) or bool(兩半.另一半(低)) or (低 in 兩半.好的字()) or (低 in 兩半.壞的字())

def _只多了好壞(多: set) -> bool:
    from 常識 import 兩半
    return all((w in 兩半.好的字() or w in 兩半.壞的字() or 兩半.另一半(w) or (w.startswith('un') and (w[2:] in 兩半.壞的字() or 兩半.另一半(w[2:]))) for w in 多))

def _幾處(句: str, 第: int) -> list:
    import 接基本行
    import 詞形
    行 = 接基本行.基本行(句)
    有數 = {n['跟'] for n in 語.取欄(行, '數') if n['原字'].lower() not in 數詞.冠 and n['值'][:1].isdigit()}
    問從 = min((int(n['位']) for n in 語.取欄(行, '數') if n['值'] == 'x' and n['位'].isdigit()), default=0 if 句.endswith('?') else len(句))
    出 = []
    for d in 語.取欄(行, '詞'):
        if not d['位'] or not d['原字'].isalpha():
            continue
        位 = 起 = int(d['位'])
        修 = sorted((int(m['位']) for m in 語.取欄(行, '修') if m['號'] == d['號'] and m['位'] and (int(m['位']) < 位)), reverse=True)
        修字 = {m['修'].lower() for m in 語.取欄(行, '修')}
        for p in 修:
            if all((w.isalpha() and (w.lower() in 修字 or '-' in 句[p:起]) for w in 句[p:起].replace('-', ' ').split())):
                起 = p
        出.append((詞形.幹(d['原字'].lower()) or d['原字'].lower(), 第, 起, 位, (*(['-'] if 句[起 - 1:起] == '-' else []), *句[起:位].lower().replace('-', ' ').split()), d['號'] in 有數, 位 >= 問從, d['型別'], d['原字'].lower()))
    return 出

def 照題(題: str) -> str:
    import 接基本行
    import 題文正規
    from 基本.查 import 字的用處, 用處的字
    from 常識 import 兩半
    from 概念.總共 import 是一種
    if not 題.isascii() or 接基本行.中文題(題):
        return 題
    句們 = 題文正規.切句(題)
    處 = [x for i, s in enumerate(句們) for x in _幾處(s, i)]
    拿 = []
    指 = 用處的字('又一份') | 用處的字('指前面那個')
    for 幹 in dict.fromkeys((x[0] for x in 處)):
        同 = [x for x in 處 if x[0] == 幹]
        全 = 同[0][4]
        if not 全 or len(同) < 2 or 同[0][7] in ('度量', '錢', '時間', '單位') or ('-' in 全) or bool(字的用處(幹) & {'一趟', '來回'}) or any((not _只多了好壞({*x[4]} - {*全} - 指) for x in 同)):
            continue
        if any((y[1] == x[1] and y[3] + len(y[8]) + 1 == x[2] for x in 同[1:] for y in 處 if y is not x)):
            continue
        if any((x[0] != 幹 and 是一種(x[0], 幹) is True for x in 處)):
            continue
        說 = _別處說到(同, 處, 句們)
        可 = {w for w in 全 if not _有意思(w) and w not in 說}
        if all((可 <= {*x[4]} for x in 同)) and (not any((x[5] for x in 同))):
            continue
        if not 可 or (可 != {*全} and (not all((w in 兩半.好的字() for w in {*全} - 可)))) or _換掉了(全, 幹):
            continue
        if any((x[6] and {*x[4]} & {*全} for x in 同)) and any((x[5] and (not x[4]) for x in 同)):
            continue
        拿 += [(x[1], x[2], x[3], [w for w in x[4] if w not in 可]) for x in 同 if {*x[4]} & 可]
    for i, 起, 位, 留 in sorted(拿, reverse=True):
        句 = 句們[i]
        前 = 句[:起]
        句 = 句[:位] + ''.join((f'{w} ' for w in 留)) + 句[位:]
        if 前.lower().endswith((' a ', ' an ')) or 前.lower() in ('a ', 'an '):
            前 = 前.rstrip().removesuffix('n') + ('n ' if 句[位].lower() in 'aeiou' else ' ')
        句們[i] = 前 + 句[位:]
    return ' '.join(句們) if 拿 else 題

def _別處說到(同: list, 處: list, 句們: list) -> set:
    塗 = [*句們]
    for _, i, 起, 位, *_ in sorted(同, key=lambda x: -x[2]):
        塗[i] = 塗[i][:起] + 塗[i][位:]
    是東西 = {x[8] for x in 處}
    return {w.lower() for w in re.findall('[A-Za-z]+', ' '.join(塗))} - 是東西

def _換掉了(全: tuple, 幹: str) -> bool:
    from 常識 import 集合
    return any((集合.換掉了嗎(w, 幹) is True for w in 全))
