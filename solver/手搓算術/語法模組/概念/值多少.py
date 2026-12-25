# -*- coding: utf-8 -*-
import json
from functools import lru_cache
from pathlib import Path
from 基本 import 查

@lru_cache(1)
def _值的字() -> frozenset:
    return frozenset(json.loads(Path(查.__file__).with_name('登記.json').read_text(encoding='utf-8'))['值多少的字'])

def _量詞(描述們: list, 物: str) -> str:
    from .行成事實 import _料
    for s in 描述們:
        料 = _料(s)
        for m in 料.修:
            if '量詞' in m.values() and 料.詞.get(m['號'], {}).get('原字') == 物:
                return m['修']
    return '個'

def 拆問(描述們: list, 問句: str):
    from .行成事實 import _料
    料 = _料(問句)
    字們 = {d[k].lower() for d in (*料.詞.values(), *料.字.values(), *料.動.values()) for k in ('原字', '原形') if d.get(k)}
    if not 字們 & _值的字() or len(料.數) != 1 or 料.數[0]['值'] != 'x':
        return None
    物們 = [d for d in 料.詞.values() if d['型別'] not in ('人', '一群人', '錢', '時間', '地方') and d['原形'] not in _值的字()]
    人們 = [d for d in 料.詞.values() if d['型別'] == '人']
    時們 = {d['原字'].lower() for d in 料.詞.values() if d['型別'] == '時間'} | {料.字[r['誰']]['原字'].lower() for r in 料.角 if r['角色'] == '時' and r['誰'] in 料.字}
    if len(物們) != 1 or 物們[0]['單複'] == '單' or len(人們) > 1 or 料.代 or 時們 - 查.用處的字('現在'):
        return None
    起, 迄 = 料.起迄(物們[0]['號'])
    物, 人 = (問句[起:迄], 人們[0]['原字'] if 人們 else '')
    if 問句.isascii():
        單 = 物[:物.rfind(物們[0]['原字'])] + 物們[0]['原形']
        return (f'How many {物} does {人} have now?' if 人 else f'How many {物} are there in total?', f'How much does each {單} cost?')
    量 = _量詞(描述們, 物們[0]['原字'])
    return (f'{人}現在有幾{量}{物}？' if 人 else f'一共有幾{量}{物}？', f'一{量}{物}多少元？')
