# -*- coding: utf-8 -*-
from __future__ import annotations
import itertools
import 螺旋語 as 語
from 讀者寫行 import 字表

def 找人(提到們: list, 不能是=()) -> list:
    出 = {}
    for 句號, 們 in 提到們:
        for x in 們:
            if x.類 in 語.版本表()['缺']['人'] and x.號 not in 不能是:
                出.setdefault(x.號, f'句{句號} 提到')
    return list(出.items())

def 找東西(有的: list, 提到們: list) -> list:
    出 = {}
    for 號, 事 in 有的:
        出.setdefault(號, f'{事} 有的')
    if not 出:
        for 句號, 們 in 提到們:
            for x in 們:
                if x.類 in 語.版本表()['缺']['東西']:
                    出.setdefault(x.號, f'句{句號} 提到')
    return list(出.items())

def 分類別(空: dict, 候選: list, 提過: dict) -> list:
    代 = 字表()['代名詞'].get(空['原字'].split('@')[0].lower(), {})
    if 代.get('好幾個') and 空['缺'] == '人':
        return []
    類們 = set(語.版本表()['缺'][空['缺']])
    候選 = [(h, 因) for h, 因 in 候選 if 提過[h].類 in (類們 & set(代['類']) if '類' in 代 else 類們)]
    if not (要 := 代.get('性別')):
        return 候選
    from 每句出事實 import _人性別
    別 = {h: _人性別(提過[h].字) for h, _ in 候選}
    return [(h, 因 + '、性別對得上') for h, 因 in 候選 if 別[h] == 要] or [(h, 因) for h, 因 in 候選 if 別[h] is None]

def 看問句(候選們: dict, 試) -> list:
    出 = []
    for 組 in itertools.product(*候選們.values()):
        選 = dict(zip(候選們, 組))
        if (果 := 試(選)) is not None:
            出.append((選, 果))
    return 出
