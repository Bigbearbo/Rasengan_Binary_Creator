# -*- coding: utf-8 -*-
import json
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語

@lru_cache(1)
def 表() -> dict:
    d = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
    群 = d['型別群']
    d['可'] = {類: {格: {x for w in 們.split() for x in 群.get(w, w).split()} for 格, 們 in v.items() if 格 != '要'} for 類, v in d['動作'].items()}
    return d

def 比(行們, 自己會=()) -> list:
    d, 出 = (表(), [])
    少 = d['可以少']
    型 = {x['號']: x['型別'] for x in 語.取欄(行們, '詞')}
    角 = {}
    for x in 語.取欄(行們, '角'):
        角.setdefault(x['號'], []).append((x['角色'], x['誰']))
    形容 = {x['號'] for x in 語.取欄(行們, '連') if x['怎麼連'] == '形容'}
    背景 = {h for x in 語.取欄(行們, '連') if x['怎麼連'] in ('早於', '晚於', '當時') for h in (x['號'], x['對誰'])}
    情 = {x['號']: x['情形'] for x in 語.取欄(行們, '動')}
    講過東西 = False
    for x in 語.取欄(行們, '動'):
        號 = x['號']
        類 = next((c['類'] for c in 語.取欄(行們, '類') if c['號'] == 號), '')
        格 = 角.get(號, [])
        有 = {c for c, _ in 格}
        for c, 誰 in 格:
            可 = d['可'].get(類, {}).get(c)
            if c == '主' and 號 in 自己會 and ('受' not in 有):
                continue
            甲 = '空' if 誰 == '空' else '代' if 誰.startswith('代') else 型.get(誰, '')
            if c in ('從', '到') and 甲 == '時間':
                continue
            if 可 is not None and 甲 and (甲 != '不明') and (甲 not in 可):
                出.append((號, c, f'{類}的「{c}」不會是{甲}'))
        for c in d['動作'].get(類, {}).get('要', '').split():
            if c not in 有 and 號 not in 形容 | 背景 and (情[號] not in 少['情形'].split()) and (not 有 & set(少['有這些角色就好'].split())) and (not 講過東西) and (類 not in 少['自己會發生的類'].split()):
                出.append((號, c, f'{類}少了「{c}」'))
        講過東西 = 講過東西 or '受' in 有
    return 出
