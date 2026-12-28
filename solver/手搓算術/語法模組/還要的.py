# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
import 數詞
import 詞形
import 題文正規

@lru_cache(1)
def _表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

@lru_cache(8)
def _式(格: str) -> tuple:
    表 = _表()
    數 = f'(?:\\d[\\d,]*(?:\\.\\d+)?|{數詞.串(數詞.整數詞())})'
    換 = {'{還要}': '|'.join(表['還要']), '{要}': '|'.join(表['要']), '{幾}': '(?P<單>[a-z]+)(?: of (?P<質>[a-z]+))?', '{目}': f'(?P<目>{數}[ -][a-z]+)', '{誰大}': '(?P<誰>(?:An?|The|His|Her) [a-z]+|He|She|It|They|[A-Z][a-z]+)', '{誰}': '(?:he|she|it|they|the [a-z]+|[A-Z][a-z]+)', '{數}': 數, '{單名}': '[a-z]+'}
    出 = []
    for s in 表[格]:
        for k, v in 換.items():
            s = s.replace(k, v)
        出.append(re.compile(s))
    return tuple(出)

def _全中(格: str, 句: str):
    return next((m for s in _式(格) if (m := s.fullmatch(句))), None)

def _同(甲: str, 乙: str) -> bool:
    return (詞形.幹(甲) or 甲) == (詞形.幹(乙) or 乙)

def 拆減(題: str) -> tuple:
    import 換成問的單位
    *身, 問 = 題文正規.切句(換成問的單位.寫全(題)) or ['']
    if len(身) < 2 or not (要 := _全中('問', 問.rstrip('?'))):
        return ()
    單, 目 = (要['單'], '')
    if 要['後']:
        if not (m := _全中('問的目', 要['後'])):
            return ()
        目 = m['目']
    有, 料 = (None, [])
    for 句 in 身:
        if (m := _全中('有', 句.rstrip('.'))) and _同(m['單'], 單):
            if 有:
                return ()
            有 = m
            尾 = m.groupdict().get('尾') or m.groupdict().get('尾先') or ''
            if 尾:
                if 目 or not (t := _全中('目標', 尾)):
                    return ()
                目 = t['目']
        elif not 目 and (t := _全中('目標', 句.rstrip('.'))):
            目 = t['目']
        else:
            料.append(句)
    if not 有 or not 目 or len([句 for 句 in 料 if re.search('\\d', 句) or 句]) != 1:
        return ()
    目 = 目.replace('-', ' ')
    質 = f" of {要['質']}" if 要['質'] else ''
    誰 = 有['誰']
    if 誰 in ('He', 'She', 'It', 'They'):
        誰 = next((f'The {m[1]}' if m[1] else m[2] for m in [re.match('(?:An?|The|One) ([a-z]+)\\b|([A-Z][a-z]+)\\b', 料[0])] if m), '') if 誰 == 'It' else next((m[1] for 句 in 身 if (m := re.match('((?!Each|One|The|An?\\b)[A-Z][a-z]+) ', 句)) and m[1] not in ('He', 'She', 'It', 'They')), '')
    if not 誰:
        return ()
    誰 = re.sub('^An? ', 'The ', 誰)
    每 = re.sub('^(?:One|An?) (?=[a-z]+ (?:needs|requires|takes|uses)\\b)', 'Each ', 料[0]) if (詞形.幹(目.split()[-1]) or '') in 料[0].split()[:3] else 料[0]
    return (f'{每} How many {單}{質} are needed for {目}?', f"{誰} has {有['量']} {單}. How many {單} does {re.sub('^The ', 'the ', 誰)} have?")
