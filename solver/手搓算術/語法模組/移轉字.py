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
        if d.get('細類') in ('移轉·得', '移轉·失') and re.fullmatch('[a-z]+(?: [a-z]+)*', d.get('詞') or ''):
            加(d['詞'], d['細類'][-1])
    for w, 向 in 字['加動詞'].items():
        加(w, 向, True)
    for w in 字['看介詞']:
        加(w, '看介詞', True)
    return 出
