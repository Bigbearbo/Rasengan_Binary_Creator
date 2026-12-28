# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
import 詞形
字 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
_得失 = Path(__file__).resolve().parent / '英文階梯' / '概念表_分' / '移轉_得失.jsonl'

@lru_cache(1)
def 動詞表() -> dict:
    出 = {}

    def 加(原, 向, 蓋=False):
        頭, _, 尾 = 原.partition(' ')
        for x in {頭, *詞形.動詞變化(頭).values()}:
            if 蓋 or f'{x} {尾}'.strip() not in 出:
                出[f'{x} {尾}'.strip()] = (原, 向)
    for l in _得失.read_text(encoding='utf-8').splitlines():
        d = json.loads(l) if l.strip() else {}
        if d.get('詞') in 字['拿原來的去做'] and d['詞'] != 'cook':
            continue
        if d.get('細類') in ('移轉·得', '移轉·失') and re.fullmatch('[a-z]+(?: [a-z]+)*', d.get('詞') or ''):
            加(d['詞'], d['細類'][-1])
    for w, 向 in 字['加動詞'].items():
        加(w, 向, True)
    for w in 字['看介詞']:
        加(w, '看介詞', True)
    return 出

def 得失(詞: str) -> str:
    原, 向 = 動詞表().get(詞.lower(), ('', ''))
    return 字['看介詞'].get(原, {}).get('', '') if 向 == '看介詞' else 向

@lru_cache(None)
def 地方字(類: str) -> frozenset:
    行 = (json.loads(l) for l in _得失.read_text(encoding='utf-8').splitlines() if l.strip())
    return frozenset((d['詞'] for d in 行 if d.get('細類') == f'地方·{類}'))

def 用過還在(名: str, 別的=()) -> bool:
    from 大類小類 import _是一種
    if ' of ' in (名 := 名.lower()) or not 名:
        return False
    頭 = 名.split()[-1]
    頭, 表 = (詞形.幹(頭) or 頭, 字['用過還在'])
    return 頭 not in 表['除了'] and (not any((x.lower().startswith(頭 + ' of ') for x in 別的))) and (頭 in 表['還有'] or any((_是一種(頭, 大) for 大 in 表['是一種'])))
