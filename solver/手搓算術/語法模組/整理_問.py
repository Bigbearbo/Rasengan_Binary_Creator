# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語

def 支們() -> list:
    import 整理_分完
    import 整理_工錢
    import 整理_在哪裡
    import 整理_平分再付
    import 整理_買賣
    import 整理_隔
    import 整理_群和份
    import 整理_要幾個
    import 整理_某個數
    return [整理_工錢, 整理_群和份, 整理_平分再付, 整理_買賣, 整理_隔, 整理_分完, 整理_在哪裡, 整理_要幾個, 整理_某個數]

def _問行有錯(行, 已有, 問的基本行, 表):
    from 看表 import 拆
    import 交接
    if not isinstance(行, (list, tuple)):
        return '回的不是行列表'
    事, 源 = (set(), set())
    from 看表 import 指揮帳
    帳 = 指揮帳(表)
    時 = 交接.看到的時(問的基本行)
    for x in 行:
        if not isinstance(x, str) or not x.startswith('(') or (not x.endswith(')')):
            return '只能回問的事實和來源'
        try:
            f = 拆(x)
        except (ValueError, IndexError):
            return '回的事實行無法拆'
        if len(f) < 4 or not isinstance(f[0], str) or (not isinstance(f[1], str)) or (not re.fullmatch('S\\d+\\.[^\\s()]+', f[1])):
            return '問的事實號不對'
        號 = f[1]
        if 號 in 已有:
            return f'{號} 已是描述的事實或來源號'
        if f[0] == '源':
            if len(f) < 6 or 號 in 源:
                return f'{號} 的來源不完整或重複'
            源.add(號)
        else:
            if not 語.詞版(f[0]) or not isinstance(f[2], str) or (not re.fullmatch('t\\d+', f[2])):
                return f'{號} 不是已登記的事實或時點'
            if 號 in 事:
                return f'{號} 的事實寫了兩次'
            事.add(號)
            欄 = 語.版本表()['詞'][f[0]].get('參', [])
            性 = [v for v in f[3:] if isinstance(v, list) and v[:1] == ['性質']]
            參 = [v for v in f[3:] if not (isinstance(v, (list, tuple)) and v[:1] in (['性質'], ('性質',)))]
            if len(欄) != len(參) or any((not isinstance(v, str) for v in 參)):
                return '問行只收已登記的單層欄'
            所求 = [名 for 名, 值 in zip(欄, 參) if 值 in {'x', '-x'}]
            規 = 交接.直取(f[0], 所求[0]) if len(所求) == 1 else {}
            if not 規:
                return '所求必須在唯一開放的欄'
            if any((v[1] not in 規.get('可帶性質', ()) for v in 性)):
                return '這一欄不收這種性質'
            if f[0] == '份' and any(('非' in v[1:] for v in 性)) and __import__('整理_群和份').問的就是這份(x, list(問的基本行)):
                return '問的就是那一份，不是它以外的'
            if 規['看時候'] and 時 != {f[2]}:
                return '指揮必須選定唯一且一致的時點'
            if any((v not in 帳.提過 for 名, v in zip(欄, 參) if 名 in 規['實體'])):
                return '問的實體沒有在描述表登記'
    if 源 - 事:
        return '有來源找不到本次的事實'
    if len(事) != 1:
        return '只准一個要找的格'
    return ''

def _補來源(行: list, 名: str) -> list:
    有 = {x.split()[1] for x in 行 if x.startswith('(源 ')}
    出 = []
    for x in 行:
        出.append(x)
        if x.startswith('(') and (not x.startswith('(源 ')) and ((號 := x[1:].split()[1]) not in 有):
            出.append(f"(源 {號} {名} 句{號[1:].split('.')[0]} 問 _)")
    return 出

def _問的身份(行, 名):
    from 看表 import 拆
    正 = []
    for x in _補來源(行, 名):
        f = 拆(x, 留引=True)
        正.append(repr([f[0], f[1].split('.')[0], *f[3 if f[0] == '源' else 2:]]))
    return tuple(sorted(正))

def 讀(問的基本行: list, 行們: list) -> tuple:
    from 看表 import 事實們, 源們
    支 = 支們()
    if not 支:
        return ([], '', [])
    import 交接
    from 概念 import 字條
    全表 = 交接.投影(行們)
    已有 = {f[1] for f in 事實們(全表)} | set(源們(全表))
    表 = 交接.投影(交接.運算投影(行們))
    說們, 錯們 = ([], [])
    for m in 支:
        if getattr(m, '交接版', None) == 交接.版()['起']:
            try:
                行, _ = 字條.收發(lambda 回: m.讀(list(問的基本行), 交接.投影(行們, 新版=True), 回), lambda 條, 另表: 交接.回字條(條, 行們, 另表, m.__name__))
            except ValueError as e:
                錯們.append(f'{m.__name__}：{e}')
                continue
        else:
            行 = m.讀(list(問的基本行), list(表))
        if 行:
            選 = None
            if isinstance(行, (list, tuple)) and len(行) == 1 and isinstance(行[0], str) and (語.種類(行[0]) == '問格'):
                選 = 行[0]
                try:
                    if getattr(m, '交接版', None) != 交接.版()['起']:
                        raise ValueError('問格須登記交接版')
                    行 = 交接.問格成行(選, 行們, 問的基本行, m.__name__)
                except (ValueError, IndexError, KeyError) as e:
                    錯們.append(f'{m.__name__}：{e}')
                    continue
            if (因 := _問行有錯(行, 已有, 問的基本行, 表)):
                錯們.append(f'{m.__name__}：{因}')
            else:
                說們.append((m.__name__, 行, 選))
    if 錯們:
        return ([], '', 錯們)
    事實 = [_問的身份(行, 名) for 名, 行, _ in 說們]
    指向 = {(d['事實號'], d['欄']) for _, _, 選 in 說們 if 選 and (d := 語.拆(選)[1])}
    if len(set(事實)) != 1 or len(指向) > 1:
        return ([], '', [f"{名}：{' '.join(行)}" for 名, 行, _ in 說們])
    return ([*_補來源(說們[0][1], 說們[0][0]), *(選 for _, _, 選 in 說們 if 選)], '、'.join((名 for 名, _, _ in 說們)), [])
