# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
import 文法部件
from 基本.查 import 字的用處, 數是, 查行

def 裝的動詞():
    return _字()['裝']

@lru_cache(1)
def _字() -> dict:
    return json.loads((Path(__file__).resolve().parents[1] / '容量讀者.json').read_text(encoding='utf-8'))

@lru_cache(None)
def _進去(原形: str, 小字: tuple) -> bool:
    import 文法部件
    if 小字 and {'off', 'out', 'away'} & set(小字):
        return False
    if (向 := 文法部件.自己走(原形, 小字)[1]):
        return 向 == '進來'
    from 詞網帳 import wn
    return any((p.name() == 'enter.v.01' for x in wn.synsets(原形, 'v')[:3] for q in x.hypernym_paths() for p in q))

def _裝的(料: 查行, 號們: list) -> str:
    if len(號們) != 1 or 號們[0] not in 料.卡:
        return ''
    號 = 號們[0]
    if 料.是人(號) or (料.是代(號) and (not 料.卡[號]['線索'].startswith('東西'))) or 料.型別(號) in ('時間', '動物', '字') or 文法部件.是身體(料.卡[號]['原字'].split()[-1]):
        return ''
    數們 = 料.數.get(號, [])
    if any((n['值'] != '1' for n in 數們)) or 料.卡.get(號, {}).get('單複') == '多':
        return ''
    return 號

def _幾個(料: 查行, 頭: str):
    數們 = [n for n in 料.數.get(頭, []) if n['怎麼跟'] == '幾個']
    if len(數們) != 1 or not (數們[0]['值'] == 'x' or re.fullmatch('\\d+(?:[./]\\d+)?', 數們[0]['值'])) or 數是(數們[0], '一個') or (料.型別(頭) in ('時間', '錢')):
        return None
    裡 = 料.誰(頭, '內')
    if 料.型別(頭) == '度量':
        return (數們[0], 裡[0] if len(裡) == 1 else '空', 料.卡[頭].get('原形', 料.卡[頭]['原字']).lower())
    return (數們[0], 頭, '')

def _界(料: 查行, 數) -> set:
    return {d['哪種'] for d in 料.全部('用處') if d['位'] and 0 <= int(數['位']) - int(d['位']) - len(d['原字']) <= 1} - {'又一份', '比多少', '只有', '合起來'}

def _一件(料: 查行, 動: dict) -> list:
    號, 字 = (動['號'], 動['原形'].lower())
    if 料.誰(號, '每') or 料.誰(號, '比'):
        return []
    主, 受, 處 = (料.誰(號, '主'), 料.誰(號, '受'), 料.誰(號, '處'))
    能 = 動['情形'] in ('能', '不能')
    裝, 本來 = (字 in _字()['裝'], 字 in _字()['本來就是裝得下'])
    頭們, 箱, 依 = ([], '', 動['原字'])
    空間 = [x for x in 受 if 料.卡.get(x, {}).get('原形', '').lower() in _字()['空間'] and (not any((n['值'].isdigit() and (not 數是(n, '一個')) for n in 料.數.get(x, []))))]
    if len(空間) == 1 and 動['情形'] == '發生':
        頭們, 箱, 依 = (料.誰(空間[0], '內') + 料.誰(號, '為') + 料.誰(號, '到'), _裝的(料, 主), 料.字(空間[0]))
    elif (裝 or 本來) and any((料.數.get(x) for x in 受)):
        頭們 = 受
        箱 = _裝的(料, 處) if any((料.是人(x) or (料.是代(x) and (not 料.卡[x]['線索'].startswith('東西'))) for x in 主)) else _裝的(料, 主)
    elif 能 and (本來 or 字 in _字()['擺'] or 料.類.get(號) == '移動'):
        頭們, 箱 = (主, _裝的(料, 處))
    elif 能 and 料.類.get(號) == '放':
        頭們, 箱 = (受, _裝的(料, 處))
    出 = []
    for 頭 in 頭們:
        if not (件 := _幾個(料, 頭)):
            continue
        數, 物, 單位 = 件
        又 = any(('又一份' in 字的用處(m['修']) for m in 料.修.get(頭, []) + 料.修.get(物, [])))
        界 = _界(料, 數)
        又 = 又 and (not 界)
        if 又 and 動['情形'] == '能':
            進 = 裝 or 本來 or 字 in _字()['擺'] or (料.類.get(號) == '放' and bool(處)) or _進去(字, tuple((m['修'].lower() for m in 料.修.get(號, []) if m['修'])) or tuple((r['依據'].lower() for r in 料.角.get(號, []) if r['角色'] == '處')))
            if 進 and (箱 or (not 處 and (not (裝 and 主 and (頭 in 受))))):
                出.append(語.行('容量', 箱 or '空', '還能', 物, 數['值'], 單位, 數['位'], 依))
            continue
        if 又 or not 箱 or (料.類.get(號) in ('移動', '放') and 字 not in _字()['裝'] and (字 not in _字()['擺'])):
            continue
        if 動['情形'] == '能' and 界 <= {'最多'} or (動['情形'] == '不能' and 界 == {'不只'}) or (動['情形'] == '發生' and (空間 and 界 <= {'最多'} or (本來 and 裝 and (字 != 'fit') and (界 <= {'最多'})) or (裝 and 界 == {'最多'}))):
            出.append(語.行('容量', 箱, '上限', 物, 數['值'], 單位, 數['位'], 依))
        elif 字 in _字()['裝著'] and 動['情形'] == '發生' and (動['時態'] == '現在') and (not 界) and (not 處) and (not 料.誰(號, '到')) and (not 料.是代(箱)):
            出.append(語.行('容量', 箱, '也許滿', 物, 數['值'], 單位, 數['位'], 依))
    return 出

def 讀(行們: list) -> list:
    料 = 查行(行們)
    出 = [x for 動 in 料.動們 for x in _一件(料, 動)]
    同 = [(d['誰'], d['哪種'], 料.卡.get(d['物'], {}).get('原形', '')) for d in 語.取欄(出, '容量')]
    return 出 if len(set(同)) == len(同) else []
