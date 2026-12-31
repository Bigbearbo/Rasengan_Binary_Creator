# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from pathlib import Path
import 單位換算
import 詞形
from 基本.查 import 動作類, 用處的字
from 移轉讀者 import 切詞
from 讀者寫行 import 一句
字表 = {k: frozenset(v) if isinstance(v, list) else v for k, v in json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8')).items()}

def _原(w) -> str:
    return 詞形.動詞原形(w.低) or w.低

def 讀(句: str) -> list:
    if not 句.isascii() or not 句.endswith('.'):
        return []
    筆 = 一句(句, '行成事實')
    字 = 切詞(筆)
    低 = [w.低 for w in 字]
    幾們 = [i for i, w in enumerate(字) if w.數 and w.數.值 not in (None,) and (i + 1 < len(字))]
    if len(幾們) != 1:
        return []
    i = 幾們[0]
    多 = 低[i + 1] in 字表['又']
    單 = i + 1 + 多
    if 單 >= len(字) or not (u := 單位換算.單位(單位換算.數後單位(低[單]))) or (not u.dim.startswith('長度')):
        return []
    前, 後 = (字[:i], 字[單 + 1:])
    後們 = 後
    if 前 and 前[0].低 in 字表['接著']:
        前 = 前[1:]
    小 = 0
    while 前 and 前[-1].低 in 字表['掉']:
        前, 小 = (前[:-1], 小 + 1)
    if len(前) < 2 or len(前) > 4 or any((not w.isalpha() for w in 前)):
        return []
    動 = 前[-1]
    剪, 用 = (_原(動) in 字表['剪'], _原(動) in 用處的字('切下來用掉'))
    if not (剪 or 用) or any((w.低 in 字表['不是真的做'] for w in 前[:-1])):
        return []
    if 後 and 後[0].低 in 字表['掉']:
        後 = 後[1:] if len(後) == 1 or 後[1].低 in 字表['從'] else 後
        小 += 1
    if any((w.低 in ('length', 'width', 'height') for w in 後)):
        return []
    那, 它 = (None, False)
    做什麼用 = next((k for k, w in enumerate(後) if w.低 in ('for', 'to') and k + 1 < len(後)), None)
    拿去 = False
    if 做什麼用 is not None:
        用途 = 後[做什麼用 + 1:]
        if any((w.數 and w.低 not in 字表['一個'] or w.低 in 字表['不是真的做'] for w in 用途)) or (用途[0].低 not in 字表['一個'] | 字表['冠'] and 後[做什麼用].低 == 'for') or (後[做什麼用].低 == 'to' and (動作類(用途[0].低) or '做出') == '做出' and (not (_原(動) in 字表['剪'] and any((w.低 in ('a', 'an') for w in 用途))))):
            return []
        後, 拿去 = (後[:做什麼用], True)
    if 後:
        k = 0
        while k < len(後) and 後[k].低 in 字表['從']:
            k += 1
        if k + 3 <= len(後) and 後[k].低 in 字表['冠'] and (後[k + 1].低 in 字表['頭尾']) and (後[k + 2].低 == 'of'):
            k += 3
        剩 = 後[k:]
        if not k or not 剩:
            return []
        if len(剩) == 1 and 剩[0].低 == 'it':
            它 = True
        elif 剪 and 剩[0].低 in 字表['冠'] and (2 <= len(剩) <= 4) and all((w.isalpha() and (not w.數) for w in 剩)) and (剩[-1].低 not in 字表['頭尾'] | 字表['從']):
            那 = 筆.名(剩[1].起, 剩[-1].止)
        elif 剪 and len(剩) == 2 and (剩[1].低 in 字表['頭尾']):
            那 = 筆.空('東西')
        else:
            return []
    elif 用 and (not (拿去 and 後們[做什麼用].低 == 'to')):
        return []
    單位 = 筆.名(字[單].起, 字[單].止)
    if 用:
        人 = [w for w in 前[:-1] if w.低 not in 字表['冠']]
        if len(人) != 1:
            return []
        誰 = 筆.空('人', 人[0].起, str(人[0])) if 人[0].低 in 字表['代'] else 筆.名(人[0].起, 人[0].止)
        筆.寫('移轉', 誰, '外', 單位, 字[i].數, 角色='用掉一段')
    else:
        筆.寫('升降', 那 or 筆.空('東西'), '無', '降', '差', 單位, 字[i].數, 角色='自己變')
    for w in 字:
        if w is not 字[i] and w is not 字[單]:
            筆.用到('剪掉一段', w.起, w.止)
    return 筆.行們
